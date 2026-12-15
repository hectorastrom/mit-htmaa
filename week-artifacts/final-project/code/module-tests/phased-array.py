import array
import math
import time

import rp2
import uctypes
from machine import PWM, Pin, mem32

# ---------------------------------------------------------------------------
# Channel map (unchanged)
#   ch 0..10 : IN1 = GP(2*ch), IN2 = GP(2*ch + 1)
#   ch 11    : IN1 = GP22,     IN2 = GP26
# SM0 drives GP0..GP22 (word bits 0..22), SM1 drives GP26 (word bit 0).
# ---------------------------------------------------------------------------
CARRIER = 40_000
S = 32  # PIO ticks per carrier period (phase resolution = 360/S deg)
HALF = S // 2
CYC_PER_TICK = 3  # pull + mov + jmp
SM_FREQ = CARRIER * S * CYC_PER_TICK
N_OUT = 23
N_CH = 12
GATE_PIN = 27  # any free GPIO; PWM here gates the carrier at audio rate

# Array geometry / steering
PITCH_M = 0.005  # element pitch in metres  (<-- set to your real pitch)
V_SOUND = 343.0
ANGLE_SIGN = -1  # set to -1 if ch 0 is on your right instead of your left
THETA_MAX = 40  # degrees, sweep is -THETA_MAX .. +THETA_MAX
THETA_STEP = 2  # degrees per update
DWELL_MS = 80  # time per angle

# Audio gating
NOTE_HZ = 200

# PIO0 registers / DMA
PIO0_BASE = 0x5020_0000
PIO0_CTRL = PIO0_BASE + 0x00
PIO0_TXF0 = PIO0_BASE + 0x10
RING_BYTES = S * 4
RING_BITS = 7


# ---------------------------------------------------------------------------
# PIO: identical timing in both programs so they stay in lock-step.
#   gate high : pull a word from the DMA-fed FIFO, put it on the pins (3 cyc)
#   gate low  : brake (all pins high), FIFO untouched                (3 cyc)
# ---------------------------------------------------------------------------
@rp2.asm_pio(
    out_init=(rp2.PIO.OUT_LOW,) * N_OUT,
    out_shiftdir=rp2.PIO.SHIFT_RIGHT,
)
def steer_main():
    label("top")
    wrap_target()
    jmp(pin, "go")
    mov(pins, invert(null))  # BRAKE
    jmp("top")
    label("go")
    pull()
    mov(pins, osr)
    wrap()


@rp2.asm_pio(
    out_init=rp2.PIO.OUT_LOW,
    out_shiftdir=rp2.PIO.SHIFT_RIGHT,
)
def steer_ch11_in2():
    label("top")
    wrap_target()
    jmp(pin, "go")
    mov(pins, invert(null))  # BRAKE
    jmp("top")
    label("go")
    pull()
    mov(pins, osr)
    wrap()


gate = PWM(Pin(GATE_PIN), freq=NOTE_HZ, duty_u16=0)  # off until start

sm0 = rp2.StateMachine(
    0,
    steer_main,
    freq=SM_FREQ,
    out_base=Pin(0),
    jmp_pin=Pin(GATE_PIN),
)
sm1 = rp2.StateMachine(
    1,
    steer_ch11_in2,
    freq=SM_FREQ,
    out_base=Pin(26),
    jmp_pin=Pin(GATE_PIN),
)


# ---------------------------------------------------------------------------
# Ring-aligned tables the DMA loops over forever
# ---------------------------------------------------------------------------
def aligned_table(n_words):
    raw = array.array("I", [0] * (2 * n_words))
    addr = uctypes.addressof(raw)
    off = ((-addr) & (RING_BYTES - 1)) // 4
    return raw, memoryview(raw)[off : off + n_words], addr + 4 * off


raw0, tab0, addr0 = aligned_table(S)
raw1, tab1, addr1 = aligned_table(S)


def set_angle(theta_deg):
    """Rewrite both tables for a new beam angle (live; DMA keeps looping)."""
    dt = PITCH_M * math.sin(math.radians(ANGLE_SIGN * theta_deg)) / V_SOUND
    # Linear time delay across the array, folded into one carrier period.
    delay = [round(-c * dt * CARRIER * S) % S for c in range(N_CH)]
    for k in range(S):
        w0 = 0
        hi = False
        for c in range(N_CH):
            hi = ((k - delay[c]) % S) < HALF  # 50% square wave, delayed
            if c < N_CH - 1:
                w0 |= (1 << (2 * c)) if hi else (2 << (2 * c))  # IN1=hi, IN2=~hi
            elif hi:
                w0 |= 1 << 22  # ch 11 IN1 = GP22
        tab0[k] = w0
        tab1[k] = 0 if hi else 1  # ch 11 IN2 = ~hi -> GP26


def start_dma(sm_id, addr):
    d = rp2.DMA()
    d.config(
        read=addr,
        write=PIO0_TXF0 + 4 * sm_id,
        count=0x7FFF_FFFF,  # ~28 min at 1.28 M words/s, then re-run start()
        ctrl=d.pack_ctrl(
            size=2,
            inc_read=True,
            inc_write=False,
            ring_size=RING_BITS,
            ring_sel=0,  # wrap the read address
            treq_sel=sm_id,  # PIO0 TX DREQ n == SM n
        ),
        trigger=True,
    )
    return d


dmas = []


def start():
    global dmas
    stop()
    set_angle(0)
    for sm in (sm0, sm1):
        sm.restart()
    dmas = [start_dma(0, addr0), start_dma(1, addr1)]
    while sm0.tx_fifo() < 4 or sm1.tx_fifo() < 4:  # both FIFOs primed
        pass
    gate.duty_u16(32768)
    # Enable SM0+SM1 and restart their clock dividers in ONE write so the two
    # state machines are cycle-aligned.
    mem32[PIO0_CTRL] = 0b0011 | (0b0011 << 8)


def stop():
    mem32[PIO0_CTRL] = 0
    for d in dmas:
        d.active(0)
    gate.duty_u16(0)
    sm0.exec("mov(pins, null)")
    sm1.exec("mov(pins, null)")  # all bridges coast


try:
    start()
    angles = list(range(-THETA_MAX, THETA_MAX + 1, THETA_STEP))
    print("Sweeping L->R then R->L")
    while True:
        for th in angles + angles[-2:0:-1]:  # L->R, then R->L
            set_angle(th)
            time.sleep_ms(DWELL_MS)
except KeyboardInterrupt:
    pass
finally:
    stop()
