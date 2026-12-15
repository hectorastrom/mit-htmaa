"""Two-module, 24-channel steering driven by the source board (XIAO ESP32-S3 touchscreen).

Same array pipeline as array24_hann.py, but neither Pico leads any more: the source board
generates SYNC + CMD (code/source-board firmware, I2S: WS = SYNC on D1, data = CMD on D0) and BOTH
modules run the follower here. Everything the UI controls travels in the CMD stream:
  * steering angle        -> the angle byte in gate-on periods
  * tone                  -> how the source alternates gate-on / gate-off periods
  * volume + apodization  -> the volume code in gate-off periods (see protocol below)
so the Picos need no extra pins, no wifi and no config. If the source stops sending SYNC,
the modules coast.

!! Never run array24.py / array24_hann.py main() on a module while the source board is
!! plugged in: both would drive GP27/GP28 against each other.

Deploy (same file on both boards, each one headless from main.py):
    SECONDARY (global ch 0..11):  mpremote cp array24_ui.py : + cp secondary_ui_boot.py :main.py
    MAIN      (global ch 12..23): mpremote cp array24_ui.py : + cp main_ui_boot.py :main.py
    Debug either one from the REPL: >>> import array24_ui; array24_ui.follow(12)

Link protocol (one packet per 25 us carrier period):
    SYNC  40 kHz square, 50 % duty, rising edge every 25 us exactly (3200 sysclk @ 128 MHz).
    CMD   8 bits, MSB first, 3.125 us each; bit 7 starts on the SYNC rising edge.
          Value = steering angle in degrees, int8 two's complement (-90..90).
          0x61..0x70 = brake for that period AND "pulse width w = 1..16, flat (no taper)";
          0x81..0x90 = brake for that period AND "pulse width w = 1..16, hann taper";
          the source sends one of these in every gate-off period, so modules learn both.
          0x80 (-128) and anything else outside +-90 = brake for that period.
    The CMD received in period n is played in period n+1 on both modules, so latency is
    exactly one period.

Hardware pipeline per module (no CPU involvement once started):
    PIO0 SM1 "decoder": waits for the SYNC edge, samples the 8 CMD bits and pushes
        the address of that byte's table: TABLE_BASE | (byte << 7).
    DMA "ctl":  pops that address and writes it to DMA "data"'s READ_ADDR_TRIG.
    DMA "data": streams the 32-word table (one word per 1/32 carrier period) into
        SM0, then chains back to "ctl" for the next period.
    PIO0 SM0 "output": waits for the SYNC edge, then puts one word on GP0..GP26 every
        100 sysclk (32 ticks per period).
Source board (not this file): loops a buffer of one CMD byte per period over I2S,
    alternating half-tone-periods at the angle and braked (volume code) -> audio gate.

Volume: each bridge drives IN1 for w ticks, brakes, drives IN2 for w ticks, brakes
(w = 16 is the old full square wave). The pulses stay centred in each half-cycle, so the
phase doesn't change. The 40 kHz fundamental scales as sin(pi*w/32), and volume % is that
carrier amplitude. Audible (demodulated) level scales roughly with its square.
"""

import gc
import math
import time

import machine
import rp2
import uctypes
from machine import Pin, mem32

# ---------------------------------------------------------------------------
# Timing
# ---------------------------------------------------------------------------
SYS_HZ = 128_000_000  # 128 MHz = 40 kHz * 32 * 100 -> integer dividers everywhere
CARRIER = 40_000
S = 32  # output ticks per carrier period (phase resolution 11.25 deg)
HALF = S // 2
LINK_HZ = CARRIER * 128  # decoder SM clock: 128 cycles/period, 16 per CMD bit
assert SYS_HZ == CARRIER * S * 100  # output program is hand-timed for 100 cycles/tick

# ---------------------------------------------------------------------------
# Pins / channels
#   ch 0..10 : IN1 = GP(2*ch), IN2 = GP(2*ch + 1)
#   ch 11    : IN1 = GP22,     IN2 = GP26
#   GP23..25 belong to the Pico W radio (GP23 = WL_ON). They sit inside SM0's 27-pin
#   OUT range, but their pin function is never switched to PIO0, so PIO never drives
#   them. Only GP0..22 go through MicroPython's pin init; GP26 is added by hand.
# ---------------------------------------------------------------------------
N_CH = 12
N_OUT = 27  # GP0..GP26 (OUT range of SM0)
N_OUT_INIT = 23  # GP0..GP22 initialised by MicroPython
SYNC_PIN = 28  # literal 28 also appears inside the PIO programs below
CMD_PIN = 27  # literal 27 is the in_base / out_base below

IN1_BIT = [1 << (2 * c) for c in range(11)] + [1 << 22]
IN2_BIT = [1 << (2 * c + 1) for c in range(11)] + [1 << 26]
BRAKE_WORD = sum(IN1_BIT) + sum(IN2_BIT)  # every bridge input high

# ---------------------------------------------------------------------------
# Geometry / steering
# ---------------------------------------------------------------------------
PITCH_M = 0.005  # channel (column) pitch
SEAM_EXTRA_M = 0.0  # extra gap between SECONDARY ch11 and MAIN ch0, if any
V_SOUND = 343.0
ANGLE_SIGN = 1  # -1 flips which way +theta goes
ANGLE_LIMIT = 90

# Audio gate (compile-time): 200 Hz -> 100 periods on, 100 periods braked
# (the audio gate / tone now comes from the source board)
BRAKE_CODE = 0x80

# Volume (% of full 40 kHz carrier amplitude), realised as pulse width w in 1..16 ticks
DEFAULT_VOLUME = 20
VOL_CODE_BASE = 0x60  # CMD 0x60 + w (0x61..0x70) = brake + "pulse width is w", flat
APOD_CODE_BASE = 0x80  # CMD 0x80 + w (0x81..0x90) = brake + "pulse width is w", hann
# (both ranges sit outside +-90 deg, so their tables are plain brake tables)


def vol_code(w, apod):
    return (APOD_CODE_BASE if apod else VOL_CODE_BASE) + w


def parse_vol_code(c):
    """-> (w, apod) if c is a volume code, else None"""
    if VOL_CODE_BASE < c <= VOL_CODE_BASE + HALF:
        return c - VOL_CODE_BASE, False
    if APOD_CODE_BASE < c <= APOD_CODE_BASE + HALF:
        return c - APOD_CODE_BASE, True
    return None


# ---------------------------------------------------------------------------
# RP2040 registers
# ---------------------------------------------------------------------------
PIO0_BASE = 0x5020_0000
PIO0_CTRL = PIO0_BASE + 0x000
PIO0_TXF = PIO0_BASE + 0x010  # + 4 * sm
PIO0_RXF = PIO0_BASE + 0x020  # + 4 * sm
PIO0_SM_ADDR = PIO0_BASE + 0x0D4  # + 0x18 * sm
PIO0_SM_PINCTRL = PIO0_BASE + 0x0DC  # + 0x18 * sm
GPIO_FUNC_PIO0 = 6
DMA_BASE = 0x5000_0000
DMA_CH_STRIDE = 0x40
DMA_READ_ADDR = 0x00
DMA_AL3_READ_ADDR_TRIG = 0x3C
DMA_ABORT = DMA_BASE + 0x444
IO_BANK0 = 0x4001_4000  # GPIOn_CTRL at + 8n + 4
PADS_BANK0 = 0x4001_C000  # GPIOn pad at + 4 + 4n
DREQ_PIO0_TX = 0  # + sm
DREQ_PIO0_RX = 4  # + sm
TREQ_UNPACED = 0x3F

OUT_SM, DEC_SM, LEAD_SM = 0, 1, 2

TABLE_BYTES = 4 * S  # 128 B per table
TABLES_BYTES = 256 * TABLE_BYTES  # one table per CMD byte = 32 KB, 32 KB aligned


# ---------------------------------------------------------------------------
# PIO programs (followers only; the source board leads). Module constants are not
# visible inside asm_pio bodies, so pin numbers are literals.
# ---------------------------------------------------------------------------
@rp2.asm_pio(out_init=(rp2.PIO.OUT_LOW,) * N_OUT_INIT)
def output_prog():
    # @128 MHz. Edge -> first word after 3 cycles, then one word every 100 cycles.
    label("top")
    wait(0, gpio, 28)
    wait(1, gpio, 28)  # SYNC rising edge
    set(x, 31)
    label("tick")
    pull()  # 1
    mov(pins, osr)  # 1
    jmp(not_x, "top")  # 1   (after 32nd word: back to waiting, ~94 cycles early)
    nop()[31]  # 32
    nop()[31]  # 32
    nop()[31]  # 32
    jmp(x_dec, "tick")  # 1   = 100 cycles per tick


@rp2.asm_pio(in_shiftdir=rp2.PIO.SHIFT_LEFT)
def decoder_prog():
    # @5.12 MHz (128 cycles/period, 16 per bit). Y = TABLE_BASE >> 15 (set at start).
    # Pushes (Y << 15) | (byte << 7) = address of that byte's table.
    wrap_target()
    wait(0, gpio, 28)
    wait(1, gpio, 28)  # c0: SYNC rising edge
    in_(y, 17)  # c1
    set(x, 7)[4]  # c2..c6
    label("bit")
    in_(pins, 1)  # sample at c7, 23, ..., 119 (~mid-bit), MSB first
    jmp(not_x, "done")
    nop()[12]
    jmp(x_dec, "bit")  # 16 cycles per bit
    label("done")
    in_(null, 7)
    push(noblock)  # c122, ready for next edge at c124 (edge at c128)
    wrap()


# ---------------------------------------------------------------------------
# Tables
# ---------------------------------------------------------------------------
_keep = []  # keeps DMA'd buffers alive


def alloc_tables():
    gc.collect()
    try:
        raw = bytearray(2 * TABLES_BYTES)  # 64 KB, to find a 32 KB-aligned window
    except MemoryError:
        raise MemoryError("need 64 KB free for the tables; Ctrl-D soft reset and retry")
    _keep.append(raw)
    a = uctypes.addressof(raw)
    return (a + TABLES_BYTES - 1) & ~(TABLES_BYTES - 1)


def channel_x(g):
    return g * PITCH_M + (SEAM_EXTRA_M if g >= N_CH else 0.0)


def delays(theta, offset):
    """Per-channel delay in ticks for this module (offset = global index of its ch0).
    Channels further toward +x fire later -> beam tilts toward +x for +theta."""
    k = math.sin(math.radians(ANGLE_SIGN * theta)) / V_SOUND * CARRIER * S
    return [round(channel_x(offset + c) * k) % S for c in range(N_CH)]


def vol_to_width(vol):
    """Volume % (carrier amplitude) -> pulse width in ticks, 1..HALF."""
    v = max(0.0, min(1.0, vol / 100))
    return max(1, min(HALF, round(S / math.pi * math.asin(v))))


def width_to_vol(w):
    return 100 * math.sin(math.pi * w / S)


DEFAULT_APOD = True
_N_GLOBAL = 2 * N_CH
# symmetric hann over the 24 global channels (== np.hanning(24)), peak normalised to 1
_hann = [0.5 - 0.5 * math.cos(2 * math.pi * g / (_N_GLOBAL - 1)) for g in range(_N_GLOBAL)]
HANN = [h / max(_hann) for h in _hann]
FLAT = [1.0] * _N_GLOBAL


def channel_widths(offset, w, apod):
    """Per-channel pulse width (0..HALF) for this module: peak width w scaled by the hann
    weight in carrier amplitude (or not, if apod is off). 0 = never driven (edge channels)."""
    win = HANN if apod else FLAT
    peak = math.sin(math.pi * w / S)
    return [
        round(S / math.pi * math.asin(min(1.0, peak * win[offset + c]))) for c in range(N_CH)
    ]


def build_tables(base, offset, w, apod, angles_only=False):
    """w = peak pulse width in ticks per half-cycle (HALF = full square wave).
    angles_only skips the brake tables (they never change), for faster rebuilds."""
    ws = channel_widths(offset, w, apod)
    starts = [(HALF - wc) // 2 for wc in ws]  # centre each pulse in its half-cycle
    both = [IN1_BIT[c] | IN2_BIT[c] for c in range(N_CH)]
    for b in range(256):
        a = b - 256 if b & 0x80 else b
        addr = base + b * TABLE_BYTES
        if -ANGLE_LIMIT <= a <= ANGLE_LIMIT:
            d = delays(a, offset)
            for k in range(S):
                word = 0
                for c in range(N_CH):
                    t = (k - d[c] - starts[c]) % S
                    if t < ws[c]:
                        word |= IN1_BIT[c]
                    elif HALF <= t < HALF + ws[c]:
                        word |= IN2_BIT[c]
                    else:
                        word |= both[c]  # brake between pulses
                mem32[addr + 4 * k] = word
        elif not angles_only:
            for k in range(S):
                mem32[addr + 4 * k] = BRAKE_WORD


# ---------------------------------------------------------------------------
# Setup helpers
# ---------------------------------------------------------------------------
def _dma_reg(d, off):
    return DMA_BASE + DMA_CH_STRIDE * d.channel + off


def setup_follower(base):
    """Output SM + CMD decoder SM + the two DMA channels. Not started yet."""
    # MicroPython sets up GP0..22 only. Then widen the OUT range to 27 pins and hand
    # GP26 (ch11 IN2) to PIO0 ourselves. GP23..25 keep their radio function, so the
    # PIO0 output/pindir bits for them go nowhere.
    sm_out = rp2.StateMachine(OUT_SM, output_prog, freq=SYS_HZ, out_base=Pin(0))
    pc = PIO0_SM_PINCTRL + 0x18 * OUT_SM
    mem32[pc] = (mem32[pc] & ~(0x3F << 20)) | (N_OUT << 20)  # OUT_COUNT = 27
    sm_out.exec("mov(pins, null)")  # GP26 starts low
    sm_out.exec("mov(pindirs, invert(null))")  # outputs (inside PIO0 only)
    pad = PADS_BANK0 + 4 + 4 * 26
    mem32[pad] = (mem32[pad] | (1 << 6)) & ~(1 << 7)  # input enable on, output disable off
    mem32[IO_BANK0 + 8 * 26 + 4] = GPIO_FUNC_PIO0  # GP26 -> PIO0

    sm_dec = rp2.StateMachine(DEC_SM, decoder_prog, freq=LINK_HZ, in_base=Pin(CMD_PIN))
    sm_dec.put(base >> 15)
    sm_dec.exec("pull()")
    sm_dec.exec("mov(y, osr)")

    d_data = rp2.DMA()
    d_ctl = rp2.DMA()
    d_ctl.config(
        read=PIO0_RXF + 4 * DEC_SM,
        write=_dma_reg(d_data, DMA_AL3_READ_ADDR_TRIG),
        count=1,
        ctrl=d_ctl.pack_ctrl(
            size=2,
            inc_read=False,
            inc_write=False,
            high_pri=True,
            treq_sel=DREQ_PIO0_RX + DEC_SM,
            chain_to=d_ctl.channel,  # no chain; it triggers d_data by writing its register
        ),
    )
    d_data.config(
        read=base + BRAKE_CODE * TABLE_BYTES,  # first period after start: brake
        write=PIO0_TXF + 4 * OUT_SM,
        count=S,
        ctrl=d_data.pack_ctrl(
            size=2,
            inc_read=True,
            inc_write=False,
            high_pri=True,
            treq_sel=DREQ_PIO0_TX + OUT_SM,
            chain_to=d_ctl.channel,
        ),
        trigger=True,  # pre-fills SM0's FIFO; SM0 is still disabled
    )
    return sm_out, d_data, d_ctl


def start_followers():
    m = (1 << OUT_SM) | (1 << DEC_SM)
    mem32[PIO0_CTRL] = m | (m << 8)  # enable + clock-divider restart together


def out_sm_running():
    """False if SM0 is parked on the SYNC wait (no SYNC edges arriving)."""
    reg = PIO0_SM_ADDR + 0x18 * OUT_SM
    first = mem32[reg]
    for _ in range(40):  # ~150 us of samples, i.e. several carrier periods
        if mem32[reg] != first:
            return True
    return False


def shutdown(sm_out, dmas):
    mem32[PIO0_CTRL] = 0
    for d in dmas:
        d.active(0)
    mask = 0
    for d in dmas:
        mask |= 1 << d.channel
    mem32[DMA_ABORT] = mask
    while mem32[DMA_ABORT] & mask:
        pass
    sm_out.exec("mov(pins, null)")  # all bridges coast
    for d in dmas:
        d.close()


def common_init():
    machine.freq(SYS_HZ)
    rp2.PIO(0).remove_program()


def phase_line(theta):
    d = delays(theta, 0) + delays(theta, N_CH)
    return " ".join("%3d" % round(x * 360 / S) for x in d)




# ---------------------------------------------------------------------------
# Follower (both modules)
# ---------------------------------------------------------------------------
def follow(offset, vol=DEFAULT_VOLUME, apod=DEFAULT_APOD):
    """Run one module as a follower of the source board. offset = global index of this
    module's ch0: 0 for SECONDARY, N_CH (12) for MAIN."""
    common_init()
    Pin(SYNC_PIN, Pin.IN, Pin.PULL_DOWN)  # the source board drives these, never us
    Pin(CMD_PIN, Pin.IN, Pin.PULL_DOWN)
    base = alloc_tables()
    cur = (vol_to_width(vol), apod)  # until the source tells us otherwise
    print("building tables (global ch %d..%d) ..." % (offset, offset + N_CH - 1))
    build_tables(base, offset, cur[0], cur[1])
    sm_out, d_data, d_ctl = setup_follower(base)
    data_read = _dma_reg(d_data, DMA_READ_ADDR)

    def current_code():
        # READ_ADDR points at the next word; -4 lands inside the table being played.
        # ~40 samples span a few periods, all inside one gate half (>= 0.5 ms at 1 kHz).
        c = BRAKE_CODE
        for _ in range(40):
            c = ((mem32[data_read] - 4 - base) >> 7) & 0xFF
            if c != BRAKE_CODE:
                return c
        return c

    try:
        start_followers()
        print("waiting for SYNC on GP28 ... (Ctrl-C to stop)")
        locked = False
        last = None
        while True:
            if out_sm_running():
                if not locked:
                    print("SYNC locked")
                    locked = True
                c = current_code()
                v = parse_vol_code(c)
                if v is not None:
                    if v != cur:
                        cur = v
                        t0 = time.ticks_ms()
                        build_tables(base, offset, v[0], v[1], angles_only=True)
                        print("volume -> %.0f%% (pulse %d/%d), %s, rebuilt in %d ms" % (
                            width_to_vol(v[0]), v[0], HALF, "hann" if v[1] else "flat",
                            time.ticks_diff(time.ticks_ms(), t0)))
                elif c != BRAKE_CODE and c != last:
                    th = c - 256 if c & 0x80 else c
                    if -ANGLE_LIMIT <= th <= ANGLE_LIMIT:
                        print("following theta = %+d deg" % th)
                        last = c
            elif locked:
                sm_out.exec("mov(pins, null)")  # SYNC gone: coast the bridges
                print("SYNC lost - coasting")
                locked = False
                last = None
            time.sleep_ms(100)
    except KeyboardInterrupt:
        pass
    finally:
        shutdown(sm_out, [d_data, d_ctl])
        print("stopped")


def secondary(**kw):
    follow(0, **kw)


def main(**kw):
    follow(N_CH, **kw)
