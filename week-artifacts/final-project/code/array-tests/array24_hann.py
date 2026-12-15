"""Two-module, 24-channel steering with Hann apodization (array24.py + amplitude taper).

Each channel's drive amplitude is scaled by a Hann window across all 24 global channels
(same as np.hanning in simulation/interference.ipynb), which kills the side lobes at the
cost of a ~1.4x wider main lobe. Amplitude is set per channel through the bridge pulse
width (carrier amplitude = sin(pi*w/32)); the edge channels get w = 0 (always braked).
The link only carries the peak width, both modules derive their per-channel widths from it.
Set APODIZE = False for the flat array. Use `import array24_hann`.

Two-module, 24-channel steering. MAIN generates SYNC + CMD; both modules follow CMD.

Wiring: SYNC = GP28, CMD = GP27 (MAIN drives, SECONDARY listens), common GND.
Global channel order, left -> right: SECONDARY ch0..11, MAIN ch0..11  (= global 0..23).
+theta steers toward MAIN's side (flip ANGLE_SIGN if it goes the wrong way).

Same file on both boards. SECONDARY runs headless from main.py (see secondary_boot.py):
    SECONDARY (once):  mpremote cp array24_hann.py : + cp secondary_boot.py :main.py
                       then unplug USB; it boots from source-board power and waits for SYNC.
    MAIN (each run):   mpremote cp array24_hann.py : + repl
                       >>> import array24_hann; array24_hann.main()       # or main(vol=40)

Link protocol (one packet per 25 us carrier period):
    SYNC  40 kHz square, 50 % duty, rising edge every 25 us exactly (3200 sysclk @ 128 MHz).
    CMD   8 bits, MSB first, 3.125 us each; bit 7 starts on the SYNC rising edge.
          Value = steering angle in degrees, int8 two's complement (-90..90).
          0x61..0x70 = brake for that period AND "volume = pulse width 1..16 ticks";
          MAIN sends this in every gate-off period, so SECONDARY learns the volume.
          0x80 (-128) and anything else outside +-90 = brake for that period.
    The CMD received in period n is played in period n+1 on BOTH modules (MAIN loops
    its own CMD back through the same decoder), so latency is exactly one period.

Hardware pipeline per module (no CPU involvement once started):
    PIO0 SM1 "decoder": waits for the SYNC edge, samples the 8 CMD bits and pushes
        the address of that byte's table: TABLE_BASE | (byte << 7).
    DMA "ctl":  pops that address and writes it to DMA "data"'s READ_ADDR_TRIG.
    DMA "data": streams the 32-word table (one word per 1/32 carrier period) into
        SM0, then chains back to "ctl" for the next period.
    PIO0 SM0 "output": waits for the SYNC edge, then puts one word on GP0..GP26 every
        100 sysclk (32 ticks per period).
MAIN only:
    PIO0 SM2 "leader": generates SYNC + CMD from one word per period.
    DMA "gate" + "reload": loop a 200-word buffer into the leader: 100 periods at the
        angle, 100 periods of brake (volume code) -> 200 Hz audio gate, fixed at compile time.

Volume: each bridge drives IN1 for w ticks, brakes, drives IN2 for w ticks, brakes
(w = 16 is the old full square wave). The pulses stay centred in each half-cycle, so the
phase doesn't change. The 40 kHz fundamental scales as sin(pi*w/32), and volume % is that
carrier amplitude. Audible (demodulated) level scales roughly with its square.
"""

import array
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
LINK_HZ = CARRIER * 128  # leader/decoder SM clock: 128 cycles/period, 16 per CMD bit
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
NOTE_HZ = 200
GATE_PERIODS = CARRIER // NOTE_HZ
assert CARRIER % NOTE_HZ == 0 and GATE_PERIODS % 2 == 0
BRAKE_CODE = 0x80

# Volume (% of full 40 kHz carrier amplitude), realised as pulse width w in 1..16 ticks
DEFAULT_VOLUME = 20
VOL_CODE_BASE = 0x60  # CMD 0x60 + w (0x61..0x70) = brake + "pulse width is w"

# Sweep defaults (MAIN CLI)
SWEEP_MAX = 40
SWEEP_STEP = 2
DWELL_MS = 80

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
# PIO programs (31 of 32 instruction slots on MAIN). Module constants are not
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


@rp2.asm_pio(
    out_init=rp2.PIO.OUT_LOW,
    sideset_init=rp2.PIO.OUT_LOW,
    out_shiftdir=rp2.PIO.SHIFT_LEFT,
)
def leader_prog():
    # @5.12 MHz. OUT = CMD (GP27), side-set = SYNC (GP28). OSR holds byte << 24.
    # 16 cycles per bit, SYNC high for bits 7..4, low for bits 3..0: 128 cycles = 25 us.
    wrap_target()
    out(pins, 1).side(1)[14]  # bit 7, SYNC rises
    set(y, 2).side(1)
    label("hi")
    out(pins, 1).side(1)[14]  # bits 6, 5, 4
    jmp(y_dec, "hi").side(1)
    out(pins, 1).side(0)[14]  # bit 3, SYNC falls
    set(y, 1).side(0)
    label("lo")
    out(pins, 1).side(0)[14]  # bits 2, 1
    jmp(y_dec, "lo").side(0)
    out(pins, 1).side(0)[13]  # bit 0
    pull(noblock).side(0)  # next period's byte (or repeat X if FIFO empty)
    mov(x, osr).side(0)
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


APODIZE = True
_N_GLOBAL = 2 * N_CH
# symmetric hann over the 24 global channels (== np.hanning(24)), peak normalised to 1
_hann = [0.5 - 0.5 * math.cos(2 * math.pi * g / (_N_GLOBAL - 1)) for g in range(_N_GLOBAL)]
HANN = [h / max(_hann) for h in _hann] if APODIZE else [1.0] * _N_GLOBAL


def channel_widths(offset, w):
    """Per-channel pulse width (0..HALF) for this module: peak width w scaled by the hann
    weight in carrier amplitude. 0 = never driven (edge channels)."""
    peak = math.sin(math.pi * w / S)
    return [
        round(S / math.pi * math.asin(min(1.0, peak * HANN[offset + c]))) for c in range(N_CH)
    ]


def build_tables(base, offset, w):
    """w = peak pulse width in ticks per half-cycle (HALF = full square wave)."""
    ws = channel_widths(offset, w)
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
        else:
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


def setup_leader():
    sm_lead = rp2.StateMachine(
        LEAD_SM,
        leader_prog,
        freq=LINK_HZ,
        out_base=Pin(CMD_PIN),
        sideset_base=Pin(SYNC_PIN),
    )
    sm_lead.put(BRAKE_CODE << 24)
    sm_lead.exec("pull()")
    sm_lead.exec("mov(x, osr)")

    gate = array.array("I", [BRAKE_CODE << 24] * GATE_PERIODS)
    gate_ptr = array.array("I", [uctypes.addressof(gate)])
    _keep.extend((gate, gate_ptr))

    d_gate = rp2.DMA()
    d_reload = rp2.DMA()
    d_reload.config(
        read=uctypes.addressof(gate_ptr),
        write=_dma_reg(d_gate, DMA_AL3_READ_ADDR_TRIG),
        count=1,
        ctrl=d_reload.pack_ctrl(
            size=2,
            inc_read=False,
            inc_write=False,
            treq_sel=TREQ_UNPACED,
            chain_to=d_reload.channel,
        ),
    )
    d_gate.config(
        read=uctypes.addressof(gate),
        write=PIO0_TXF + 4 * LEAD_SM,
        count=GATE_PERIODS,
        ctrl=d_gate.pack_ctrl(
            size=2,
            inc_read=True,
            inc_write=False,
            treq_sel=DREQ_PIO0_TX + LEAD_SM,
            chain_to=d_reload.channel,
        ),
        trigger=True,
    )
    return sm_lead, gate, d_gate, d_reload


def start_followers():
    m = (1 << OUT_SM) | (1 << DEC_SM)
    mem32[PIO0_CTRL] = m | (m << 8)  # enable + clock-divider restart together


def start_leader():
    m = (1 << OUT_SM) | (1 << DEC_SM) | (1 << LEAD_SM)
    mem32[PIO0_CTRL] = m | ((1 << LEAD_SM) << 8)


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
# MAIN
# ---------------------------------------------------------------------------
HELP = """commands:
  <deg>          steer to that angle (integer degrees, -90..90)
  sweep [max [step [ms]]]  sweep -max..+max and back (default max %d); Ctrl-C returns here
  vol <pct>      carrier amplitude 1..100 %% (shorter drive pulses); SECONDARY follows
  off / on       brake everything / resume
  q              quit (Ctrl-C at the prompt also quits)""" % SWEEP_MAX


def main(vol=DEFAULT_VOLUME):
    common_init()
    base = alloc_tables()
    state = {"theta": 0, "on": True, "w": vol_to_width(vol)}
    print("building tables ...")
    build_tables(base, N_CH, state["w"])  # MAIN = global channels 12..23
    sm_out, d_data, d_ctl = setup_follower(base)
    sm_lead, gate, d_gate, d_reload = setup_leader()
    dmas = [d_gate, d_reload, d_data, d_ctl]

    half = GATE_PERIODS // 2

    def apply():
        off = (VOL_CODE_BASE + state["w"]) << 24  # brake + volume info
        on = ((state["theta"] & 0xFF) << 24) if state["on"] else off
        for i in range(half):
            gate[i] = on
        for i in range(half, GATE_PERIODS):  # gate-off half: brake, carries volume
            gate[i] = off

    def set_theta(th):
        state["theta"] = max(-ANGLE_LIMIT, min(ANGLE_LIMIT, th))
        apply()

    def report():
        th = state["theta"]
        print(
            "theta = %+d deg  (CMD 0x%02x)  vol %.0f%% (pulse %d/%d ticks)%s"
            % (th, th & 0xFF, width_to_vol(state["w"]), state["w"], HALF, "" if state["on"] else "  [OFF]")
        )
        print("  phase deg, SEC ch0..11 | MAIN ch0..11:")
        print("  " + phase_line(th))

    try:
        start_followers()
        start_leader()
        set_theta(0)
        time.sleep_ms(5)
        if out_sm_running():
            print("SYNC running on GP28, CMD on GP27; %d Hz gate" % NOTE_HZ)
        else:
            print("WARNING: MAIN's own output SM isn't seeing SYNC on GP28")
        report()
        print(HELP)
        while True:
            line = input("main> ").strip().lower()
            if not line:
                continue
            if line in ("q", "quit", "exit"):
                break
            if line.startswith("vol"):
                try:
                    w = vol_to_width(float(line.split()[1]))
                except (IndexError, ValueError):
                    print("usage: vol <percent>")
                    continue
                state["w"] = w
                apply()  # tell SECONDARY first, then rebuild our own tables
                t0 = time.ticks_ms()
                build_tables(base, N_CH, w)
                print("rebuilt in %d ms" % time.ticks_diff(time.ticks_ms(), t0))
                report()
                continue
            if line == "off":
                state["on"] = False
                apply()
                report()
                continue
            if line == "on":
                state["on"] = True
                apply()
                report()
                continue
            if line.startswith("sweep"):
                parts = line.split()
                lim, step, dwell = SWEEP_MAX, SWEEP_STEP, DWELL_MS
                try:
                    if len(parts) > 1:
                        lim = min(ANGLE_LIMIT, abs(int(parts[1])))
                    if len(parts) > 2:
                        step = max(1, int(parts[2]))
                    if len(parts) > 3:
                        dwell = max(1, int(parts[3]))
                except ValueError:
                    print("usage: sweep [max_deg [step_deg [dwell_ms]]]")
                    continue
                angles = list(range(-lim, lim + 1, step))
                seq = angles + angles[-2:0:-1]
                print("sweeping +-%d deg, step %d deg, dwell %d ms (SEC side -> MAIN side), Ctrl-C to stop" % (lim, step, dwell))
                try:
                    while True:
                        for th in seq:
                            set_theta(th)
                            time.sleep_ms(dwell)
                except KeyboardInterrupt:
                    pass
                report()
                continue
            try:
                th = round(float(line))
            except ValueError:
                print(HELP)
                continue
            set_theta(th)
            report()
    except KeyboardInterrupt:
        pass
    finally:
        # Brake both modules for a few ms before SYNC stops, then shut down.
        for i in range(GATE_PERIODS):
            gate[i] = BRAKE_CODE << 24
        time.sleep_ms(10)
        shutdown(sm_out, dmas)
        Pin(SYNC_PIN, Pin.OUT, value=0)
        Pin(CMD_PIN, Pin.OUT, value=0)
        print("stopped (SECONDARY will coast once it sees SYNC stop)")


# ---------------------------------------------------------------------------
# SECONDARY
# ---------------------------------------------------------------------------
def secondary(vol=DEFAULT_VOLUME):
    common_init()
    Pin(SYNC_PIN, Pin.IN, Pin.PULL_DOWN)  # never drive the link lines on this board
    Pin(CMD_PIN, Pin.IN, Pin.PULL_DOWN)
    base = alloc_tables()
    w_cur = vol_to_width(vol)  # until MAIN tells us otherwise
    print("building tables ...")
    build_tables(base, 0, w_cur)  # SECONDARY = global channels 0..11
    sm_out, d_data, d_ctl = setup_follower(base)
    data_read = _dma_reg(d_data, DMA_READ_ADDR)

    def current_code():
        # READ_ADDR points at the next word; -4 lands inside the table being played.
        # ~40 samples span a few periods, all inside one 2.5 ms gate half.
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
                if VOL_CODE_BASE < c <= VOL_CODE_BASE + HALF:
                    w = c - VOL_CODE_BASE
                    if w != w_cur:
                        w_cur = w
                        build_tables(base, 0, w)
                        print("volume -> %.0f%% (pulse %d/%d)" % (width_to_vol(w), w, HALF))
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
