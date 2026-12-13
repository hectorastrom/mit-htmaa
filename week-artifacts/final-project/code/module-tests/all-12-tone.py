import rp2
from machine import Pin
import time

# ---------------------------------------------------------------------------
# Channel map
#   ch 0..10 : IN1 = GP(2*ch), IN2 = GP(2*ch + 1)
#   ch 11    : IN1 = GP22,     IN2 = GP26   (GP23-25 are the CYW43 radio on the
#                                             Pico W, so we can't run PIO out
#                                             pins contiguously up to GP26)
#
# Trick: GP0..GP22 (23 pins) are the PIO "out" pins -> mov(pins, ...).
#        GP26 is a PIO "side-set" pin, so it toggles for free in the same state
#        machine and stays cycle-locked with GP22 (ch 11's IN1).
# ---------------------------------------------------------------------------
CARRIER = 40_000
SM_FREQ = 4 * CARRIER  # 160 kHz -> 4 PIO cycles per carrier period
N_OUT = 23  # GP0..GP22
N_CH = 12
IN2_PIN = 26  # side-set pin = IN2 of channel 11
OVERHEAD = 5  # fixed PIO cycles per audio period (see program)

# Test settings
NOTE_HZ = 880  # audio-rate gating frequency (A5)
NOTE_MS = 400  # "note on" time per channel
SILENCE_MS = 300  # silence between channels
SIMULTANEOUS = False  # True -> fire all 12 channels together instead


@rp2.asm_pio(
    out_init=(rp2.PIO.OUT_LOW,) * N_OUT,
    set_init=rp2.PIO.OUT_LOW,
    sideset_init=rp2.PIO.OUT_LOW,
    out_shiftdir=rp2.PIO.SHIFT_RIGHT,
)
def gated_carrier():
    # .side(x) drives GP26 (IN2 of ch 11) with zero extra cycles.
    # Cycle counts are identical to the 6-pair version (OVERHEAD = 5).
    wrap_target()
    pull(noblock).side(1)  # new note if queued, else OSR = X
    mov(x, osr).side(1)  # remember current note
    out(y, 16).side(1)  # y = carrier periods to drive - 1
    label("drive")
    mov(pins, isr).side(0)[1]  # half A: 2 cycles
    mov(pins, invert(isr)).side(1)  # half B: mov + jmp = 2 cycles
    jmp(y_dec, "drive").side(1)
    out(y, 16).side(1)  # y = brake cycles - 1
    mov(pins, invert(null)).side(1)  # IN1 = IN2 = H everywhere -> BRAKE
    label("brake")
    jmp(y_dec, "brake").side(1)
    wrap()


sm = rp2.StateMachine(
    0,
    gated_carrier,
    freq=SM_FREQ,
    out_base=Pin(0),
    set_base=Pin(IN2_PIN),
    sideset_base=Pin(IN2_PIN),
)

led = Pin("LED", Pin.OUT)


def note_word(freq):
    """Pack (drive periods, brake cycles) for one audio period at ~50% duty."""
    period = round(SM_FREQ / freq)  # PIO cycles per audio period
    n = max(1, round(period / 8))  # carrier periods driven (half the period)
    m = period - OVERHEAD - 4 * n  # remaining cycles spent braking
    return ((m - 1) << 16) | (n - 1)


def pattern_for(channels):
    """ISR pattern: IN1 bit high in half A for each active channel.

    IN1 of channel c is always GP(2c) -- including ch 11 (GP22) -- so the
    pattern is just 1 << 2c. IN2 of ch 11 (GP26) is low in half A for both
    active and inactive channels, so it needs no pattern bit (side-set).
    Inactive channels see 00 / 11 (coast / brake): no net drive -> silent.
    """
    p = 0
    for c in channels:
        p |= 1 << (2 * c)
    return p


def stop():
    sm.active(0)
    sm.exec("mov(pins, null)")  # GP0..GP22 low
    sm.exec("set(pins, 0)")  # GP26 low -> every bridge coasts/standby


def play(channels, freq, ms):
    sm.active(0)
    sm.restart()  # known state; clears ISR, jumps to program start
    sm.put(pattern_for(channels))  # load carrier pattern into ISR
    sm.exec("pull()")
    sm.exec("mov(isr, osr)")
    sm.put(note_word(freq))  # first thing the program pulls
    led.on()
    sm.active(1)
    time.sleep_ms(ms)
    stop()
    led.off()


try:
    stop()
    print(
        "Channel test: %d Hz note then silence, %s"
        % (NOTE_HZ, "all 12 together" if SIMULTANEOUS else "one channel at a time")
    )
    while True:
        if SIMULTANEOUS:
            play(range(N_CH), NOTE_HZ, NOTE_MS)
            time.sleep_ms(SILENCE_MS)
        else:
            for ch in range(N_CH):
                print("ch", ch)
                play([ch], NOTE_HZ, NOTE_MS)
                time.sleep_ms(SILENCE_MS)
        time.sleep_ms(1000)
except KeyboardInterrupt:
    pass
finally:
    stop()
    led.off()
