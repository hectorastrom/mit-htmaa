"""Two-module, 24-channel steering that plays a song clip (array24.py + SRAM audio from flash).

The song is precomputed on the laptop by music_to_bin.py (same chain as signals/signal.ipynb:
band-limit 300-5000 Hz -> SRAM envelope -> pre-eq -> noise-shaped quantizer) into song.bin:
one 4-bit pulse width per 25 us carrier period, two per byte (20 kB/s, ~40 s max in the
Pico W's 848 KB filesystem). MAIN streams it from flash to the link, both modules play it.

Wiring: SYNC = GP28, CMD = GP27 (MAIN drives, SECONDARY listens), common GND.
Global channel order, left -> right: SECONDARY ch0..11, MAIN ch0..11  (= global 0..23).
+theta steers toward MAIN's side (flip ANGLE_SIGN if it goes the wrong way).

Same file on both boards. SECONDARY runs headless from main.py (see secondary_music_boot.py):
    1. laptop:     uv run music_to_bin.py ../../../../assets/music/world_hold_on.mp3
    2. SECONDARY:  mpremote cp array24_music.py : + cp secondary_music_boot.py :main.py
                   then unplug USB; it boots from source-board power and waits for SYNC.
    3. MAIN:       mpremote cp array24_music.py : + cp song.bin :song.bin + repl
                   >>> import array24_music; array24_music.main()
       (later runs: just `mpremote repl`; song.bin stays in flash)

Link protocol: same SYNC/CMD timing as array24.py (8-bit CMD per period, played one
period later on both modules). Only the CMD meaning changes:
    CMD = (slot << 4) | k
        k    = pulse width in ticks, 0..15 (0 = brake). carrier amplitude = sin(pi k / 32).
               This changes every period: it IS the audio envelope.
        slot = steering angle index into ANGLES (0..14); slot 15 = reserved (always brake).
So every table is (angle, width): 16 x 16 = 256 tables, the same 32 KB as array24.py.
Steering is limited to the ANGLES grid (6 deg steps, +-42 deg), the price of carrying
4 bits of audio in every CMD byte.

MAIN data path (CPU only refills a buffer every few ms):
    flash song.bin --(python, unpack nibbles, OR in slot)--> 8 KB ring in RAM
    --(DMA, 8-bit, ring-wrapping, paced by SM2's TX DREQ)--> leader SM2 -> CMD pin.
    An 8-bit write to the PIO TX FIFO is replicated into all 4 byte lanes, so the leader's
    "top byte of OSR" is the code byte, unchanged leader program.
    Steering rewrites the slot nibble of everything already queued, so it acts within ~2 ms.
    Volume remaps k through a LUT on its way into the ring (~150 ms latency). Turning the
    volume down merges quantizer levels, so it undoes some of the noise shaping.

The REPL here is a hand-rolled line reader (select.poll on stdin) so the buffer keeps
being refilled while you type. Backspace works, arrow keys don't.
"""

import gc
import math
import select
import sys
import time

import machine
import micropython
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
# Pins / channels (same as array24.py)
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
ANGLE_STEP = 6
ANGLES = list(range(-7 * ANGLE_STEP, 7 * ANGLE_STEP + 1, ANGLE_STEP))  # 15 slots, -42..42
assert len(ANGLES) == 15
SLOT_0 = ANGLES.index(0)

# ---------------------------------------------------------------------------
# Audio stream
# ---------------------------------------------------------------------------
K_MAX = 15  # widest pulse a nibble can carry (k = 16 would add only 0.5 % amplitude)
BRAKE_CODE = 0x00  # any code with k = 0 brakes
SONG_FILE = "song.bin"
RING = 8192  # periods (= bytes) in the DMA ring, 205 ms
RING_BITS = 13
CHUNK = 1024  # periods per refill (512 bytes of file)
AHEAD = 6144  # keep this many periods queued (~150 ms of slack for gc/prints)
MARGIN = 128  # don't touch the next ~3 ms in front of the DMA when rewriting
LOOP_GAP = 20_000  # periods of silence between repeats (0.5 s)
assert 1 << RING_BITS == RING and RING % CHUNK == 0 and AHEAD + CHUNK <= RING - MARGIN

# Sweep defaults (MAIN CLI)
SWEEP_MAX = 30
SWEEP_DWELL_MS = 300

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

OUT_SM, DEC_SM, LEAD_SM = 0, 1, 2

TABLE_BYTES = 4 * S  # 128 B per table
TABLES_BYTES = 256 * TABLE_BYTES  # one table per CMD byte = 32 KB, 32 KB aligned


# ---------------------------------------------------------------------------
# PIO programs (unchanged from array24.py)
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
    """32 KB-aligned table block, plus an 8 KB-aligned ring carved from the alignment slack
    (64 KB raw - 32 KB tables leaves 32 KB, one side of which always holds 8 KB aligned)."""
    # a previous run in this session (e.g. secondary() from main.py, then Ctrl-C) still holds
    # its 64 KB here. its finally already stopped the DMAs, so it's safe to drop.
    _keep.clear()
    gc.collect()
    try:
        raw = bytearray(2 * TABLES_BYTES)
    except MemoryError:
        raise MemoryError("need 64 KB free for the tables; Ctrl-D soft reset and retry")
    _keep.append(raw)
    a = uctypes.addressof(raw)
    base = (a + TABLES_BYTES - 1) & ~(TABLES_BYTES - 1)
    ring = (a + RING - 1) & ~(RING - 1)
    if ring + RING > base:  # not enough room before the tables: use the space after
        ring = base + TABLES_BYTES
    assert ring + RING <= a + 2 * TABLES_BYTES
    return base, ring


def channel_x(g):
    return g * PITCH_M + (SEAM_EXTRA_M if g >= N_CH else 0.0)


def delays(theta, offset):
    """Per-channel delay in ticks for this module (offset = global index of its ch0).
    Channels further toward +x fire later -> beam tilts toward +x for +theta."""
    k = math.sin(math.radians(ANGLE_SIGN * theta)) / V_SOUND * CARRIER * S
    return [round(channel_x(offset + c) * k) % S for c in range(N_CH)]


def width_to_vol(w):
    return 100 * math.sin(math.pi * w / S)


def build_tables(base, offset):
    """Table for code (slot << 4) | k: angle ANGLES[slot], pulse width k (0 = brake)."""
    both = [IN1_BIT[c] | IN2_BIT[c] for c in range(N_CH)]
    for b in range(256):
        slot, w = b >> 4, b & 15
        addr = base + b * TABLE_BYTES
        if slot >= len(ANGLES) or w == 0:
            for k in range(S):
                mem32[addr + 4 * k] = BRAKE_WORD
            continue
        d = delays(ANGLES[slot], offset)
        start = (HALF - w) // 2  # centre each pulse in its half-cycle (same for every channel)
        for k in range(S):
            word = 0
            for c in range(N_CH):
                t = (k - d[c] - start) % S
                if t < w:
                    word |= IN1_BIT[c]
                elif HALF <= t < HALF + w:
                    word |= IN2_BIT[c]
                else:
                    word |= both[c]  # brake between pulses
            mem32[addr + 4 * k] = word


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


def setup_leader(ring):
    """Leader SM fed one byte per period by a DMA that loops over the 8 KB ring forever."""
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

    _fill(ring, 0, RING, 0, BRAKE_CODE)
    d_stream = rp2.DMA()
    d_stream.config(
        read=ring,
        write=PIO0_TXF + 4 * LEAD_SM,  # byte write -> replicated to all lanes -> top byte
        count=0x3FFF_FFFF,  # ~7.4 h at 40 kHz, then it stops (re-run main())
        ctrl=d_stream.pack_ctrl(
            size=0,
            inc_read=True,
            inc_write=False,
            ring_sel=False,  # wrap the read address
            ring_size=RING_BITS,
            treq_sel=DREQ_PIO0_TX + LEAD_SM,
            chain_to=d_stream.channel,
        ),
        trigger=True,
    )
    return sm_lead, d_stream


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
# Ring helpers (viper: these touch up to 8 K bytes per call)
# ---------------------------------------------------------------------------
@micropython.viper
def _unpack(ring: int, pos: int, src: int, n: int, hi: int, lut: int):
    """n packed file bytes -> 2n ring bytes at pos (wrapping): hi | lut[nibble]."""
    r = ptr8(ring)
    s = ptr8(src)
    t = ptr8(lut)
    for i in range(n):
        b = s[i]
        r[pos & 8191] = hi | t[b >> 4]
        r[(pos + 1) & 8191] = hi | t[b & 15]
        pos += 2


@micropython.viper
def _fill(ring: int, pos: int, n: int, keep: int, val: int):
    """ring[pos .. pos+n) (wrapping) = (old & keep) | val."""
    r = ptr8(ring)
    for i in range(n):
        j = (pos + i) & 8191
        r[j] = (r[j] & keep) | val


class Player:
    """Keeps the DMA ring topped up from song.bin. Call pump() at least every ~100 ms."""

    def __init__(self, ring, d_stream, path):
        self.ring = ring
        self.read_reg = _dma_reg(d_stream, DMA_READ_ADDR)
        self.f = open(path, "rb")
        self.f.seek(0, 2)
        self.n_periods = 2 * self.f.tell()
        self.f.seek(0)
        self.fbuf = bytearray(CHUNK // 2)
        self.fbuf_addr = uctypes.addressof(self.fbuf)
        self.lut = bytearray(range(16))
        self.lut_addr = uctypes.addressof(self.lut)
        self.slot = SLOT_0
        self.on = True
        self.loop = True
        self.gap = 0  # silent periods still to emit before the next repeat
        self.wpos = self.rpos() + MARGIN

    def rpos(self):
        return (mem32[self.read_reg] - self.ring) & (RING - 1)

    def ahead(self):
        return (self.wpos - self.rpos()) & (RING - 1)

    def position_s(self):
        return (2 * self.f.tell() - self.ahead()) / CARRIER

    def pump(self):
        while self.ahead() < AHEAD:
            hi = self.slot << 4
            n = 0
            if self.on and self.gap == 0:
                n = self.f.readinto(self.fbuf)
                _unpack(self.ring, self.wpos, self.fbuf_addr, n, hi, self.lut_addr)
                if n < len(self.fbuf):  # end of clip
                    self.gap = LOOP_GAP if self.loop else -1
                    self.f.seek(0)
            elif self.gap > 0:
                self.gap = max(0, self.gap - (CHUNK - 2 * n))
            _fill(self.ring, self.wpos + 2 * n, CHUNK - 2 * n, 0, hi | BRAKE_CODE)
            self.wpos = (self.wpos + CHUNK) & (RING - 1)

    def flush(self):
        """Drop what's queued so the next pump() takes effect within ~3 ms."""
        self.wpos = (self.rpos() + MARGIN) & (RING - 1)
        self.pump()

    def set_slot(self, slot):
        self.slot = slot
        p = (self.rpos() + MARGIN) & (RING - 1)
        _fill(self.ring, p, (self.wpos - p) & (RING - 1), 0x0F, slot << 4)  # retag queue

    def set_volume(self, vol):
        """Scale carrier amplitude by vol %: k -> width with sin(pi w/S) ~= v sin(pi k/S)."""
        v = max(0.0, min(1.0, vol / 100))
        for k in range(16):
            w = round(S / math.pi * math.asin(v * math.sin(math.pi * k / S)))
            self.lut[k] = 0 if k == 0 else max(1, w)

    def restart(self):
        self.f.seek(0)
        self.gap = 0
        self.flush()

    def close(self):
        _fill(self.ring, 0, RING, 0, BRAKE_CODE)
        self.f.close()


# ---------------------------------------------------------------------------
# MAIN
# ---------------------------------------------------------------------------
HELP = """commands:
  <deg>          steer (snaps to the %d deg grid, %+d..%+d)
  sweep [max [ms]]  step through the grid -max..+max and back (default %d deg, %d ms/step); Ctrl-C returns here
  vol <pct>      scale carrier amplitude 1..100 %% (below 100 adds quantization noise)
  off / on       brake everything / resume where it was
  restart        play from the beginning
  loop           toggle looping (0.5 s gap between repeats)
  q              quit (Ctrl-C at the prompt also quits)""" % (
    ANGLE_STEP,
    ANGLES[0],
    ANGLES[-1],
    SWEEP_MAX,
    SWEEP_DWELL_MS,
)


def nearest_slot(theta):
    return min(range(len(ANGLES)), key=lambda s: abs(ANGLES[s] - theta))


def main(path=SONG_FILE):
    common_init()
    try:
        open(path).close()
    except OSError:
        print("no %s on the board: uv run music_to_bin.py <song>; mpremote cp song.bin :" % path)
        return
    base, ring = alloc_tables()
    print("building tables ...")
    t0 = time.ticks_ms()
    build_tables(base, N_CH)  # MAIN = global channels 12..23
    print("  %d ms" % time.ticks_diff(time.ticks_ms(), t0))
    sm_out, d_data, d_ctl = setup_follower(base)
    sm_lead, d_stream = setup_leader(ring)
    dmas = [d_stream, d_data, d_ctl]
    pl = Player(ring, d_stream, path)
    vol = [100.0]

    poller = select.poll()
    poller.register(sys.stdin, select.POLLIN)

    def wait_ms(ms):
        t = time.ticks_ms()
        while time.ticks_diff(time.ticks_ms(), t) < ms:
            pl.pump()
            time.sleep_ms(5)

    def read_line(prompt):
        sys.stdout.write(prompt)
        buf = []
        while True:
            pl.pump()
            if not poller.poll(5):
                continue
            ch = sys.stdin.read(1)
            if ch in "\r\n":
                if buf:
                    sys.stdout.write("\r\n")
                    return "".join(buf)
            elif ch in "\x08\x7f":
                if buf:
                    buf.pop()
                    sys.stdout.write("\b \b")
            elif ch >= " ":
                buf.append(ch)
                sys.stdout.write(ch)

    def report():
        th = ANGLES[pl.slot]
        print(
            "theta = %+d deg (slot %d)  vol %.0f%%  %s  %.1f / %.1f s%s"
            % (
                th,
                pl.slot,
                vol[0],
                "playing" if pl.on else "[OFF]",
                pl.position_s() % (pl.n_periods / CARRIER),
                pl.n_periods / CARRIER,
                "  loop" if pl.loop else "",
            )
        )
        print("  phase deg, SEC ch0..11 | MAIN ch0..11:")
        print("  " + phase_line(th))

    try:
        pl.pump()
        start_followers()
        start_leader()
        time.sleep_ms(5)
        if out_sm_running():
            print("SYNC running on GP28, CMD on GP27; playing %s (%d KB)" % (path, pl.n_periods // 2048))
        else:
            print("WARNING: MAIN's own output SM isn't seeing SYNC on GP28")
        report()
        print(HELP)
        while True:
            line = read_line("music> ").strip().lower()
            if line in ("q", "quit", "exit"):
                break
            if line.startswith("vol"):
                try:
                    vol[0] = max(1.0, min(100.0, float(line.split()[1])))
                except (IndexError, ValueError):
                    print("usage: vol <percent>")
                    continue
                pl.set_volume(vol[0])
                report()
                continue
            if line in ("off", "on"):
                pl.on = line == "on"
                pl.flush()
                report()
                continue
            if line == "restart":
                pl.on = True
                pl.restart()
                report()
                continue
            if line == "loop":
                pl.loop = not pl.loop
                if pl.loop and pl.gap < 0:
                    pl.gap = 0  # finished a one-shot play: start again
                report()
                continue
            if line.startswith("sweep"):
                parts = line.split()
                lim, dwell = SWEEP_MAX, SWEEP_DWELL_MS
                try:
                    if len(parts) > 1:
                        lim = abs(int(parts[1]))
                    if len(parts) > 2:
                        dwell = max(1, int(parts[2]))
                except ValueError:
                    print("usage: sweep [max_deg [dwell_ms]]")
                    continue
                slots = [s for s in range(len(ANGLES)) if abs(ANGLES[s]) <= lim] or [SLOT_0]
                seq = slots + slots[-2:0:-1]
                print("sweeping %+d..%+d deg in %d deg steps, %d ms each, Ctrl-C to stop" % (ANGLES[slots[0]], ANGLES[slots[-1]], ANGLE_STEP, dwell))
                try:
                    while True:
                        for s in seq:
                            pl.set_slot(s)
                            wait_ms(dwell)
                except KeyboardInterrupt:
                    pass
                report()
                continue
            try:
                th = float(line)
            except ValueError:
                print(HELP)
                continue
            pl.set_slot(nearest_slot(th))
            report()
    except KeyboardInterrupt:
        pass
    finally:
        # brake both modules for a few ms before SYNC stops, then shut down.
        pl.close()
        time.sleep_ms(10)
        shutdown(sm_out, dmas)
        Pin(SYNC_PIN, Pin.OUT, value=0)
        Pin(CMD_PIN, Pin.OUT, value=0)
        print("stopped (SECONDARY will coast once it sees SYNC stop)")


# ---------------------------------------------------------------------------
# SECONDARY
# ---------------------------------------------------------------------------
def secondary():
    common_init()
    Pin(SYNC_PIN, Pin.IN, Pin.PULL_DOWN)  # never drive the link lines on this board
    Pin(CMD_PIN, Pin.IN, Pin.PULL_DOWN)
    base, _ = alloc_tables()
    print("building tables ...")
    build_tables(base, 0)  # SECONDARY = global channels 0..11
    sm_out, d_data, d_ctl = setup_follower(base)
    data_read = _dma_reg(d_data, DMA_READ_ADDR)

    def current_slot():
        # READ_ADDR points at the next word; -4 lands inside the table being played.
        # only codes with k > 0 carry a meaningful slot.
        for _ in range(40):
            c = ((mem32[data_read] - 4 - base) >> 7) & 0xFF
            if c & 15:
                return c >> 4
        return None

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
                s = current_slot()
                if s is not None and s < len(ANGLES) and s != last:
                    print("following theta = %+d deg" % ANGLES[s])
                    last = s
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
