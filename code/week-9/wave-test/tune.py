import rp2
from machine import Pin
import time

CARRIER  = 40_000
SM_FREQ  = 4 * CARRIER         # 160 kHz -> 4 PIO cycles per carrier period
N_PINS   = 12                  # GP0..GP11 = 6 differential pairs
PATTERN  = 0b0101_0101_0101    # even GPs high, odd GPs low
OVERHEAD = 5                   # fixed PIO cycles per audio period (see program)

@rp2.asm_pio(out_init=(rp2.PIO.OUT_LOW,) * N_PINS,
             out_shiftdir=rp2.PIO.SHIFT_RIGHT)
def gated_carrier():
    wrap_target()
    pull(noblock)                # new note if queued, else OSR = X (repeat last note)
    mov(x, osr)                  # remember current note
    out(y, 16)                   # y = carrier periods to drive - 1
    label("drive")
    mov(pins, isr)           [1] # half A: 2 cycles
    mov(pins, invert(isr))       # half B: mov + jmp = 2 cycles
    jmp(y_dec, "drive")
    out(y, 16)                   # y = brake cycles - 1
    mov(pins, invert(null))      # IN1 = IN2 = H on every bridge -> BRAKE
    label("brake")
    jmp(y_dec, "brake")          # 1 cycle per count -> fine pitch resolution
    wrap()

sm = rp2.StateMachine(0, gated_carrier, freq=SM_FREQ, out_base=Pin(0))

# Stash the 12-bit carrier pattern in ISR (the program never touches ISR otherwise)
sm.put(PATTERN)
sm.exec("pull()")
sm.exec("mov(isr, osr)")

led = Pin("LED", Pin.OUT)

def note_word(freq):
    """Pack (drive periods, brake cycles) for one audio period at ~50% duty."""
    period = round(SM_FREQ / freq)       # PIO cycles per audio period
    n = max(1, round(period / 8))        # carrier periods driven (half the period)
    m = period - OVERHEAD - 4 * n        # remaining cycles spent braking
    return ((m - 1) << 16) | (n - 1)

def stop():
    sm.active(0)
    sm.exec("mov(pins, null)")           # coast -> bridges drop to standby

def play(freq, ms, gap_ms=30):
    if freq:
        sm.put(note_word(freq))
        sm.active(1)
        led.on()
    time.sleep_ms(ms - gap_ms)
    stop()                               # short gap so repeated notes articulate
    led.off()
    time.sleep_ms(gap_ms)

# Ode to Joy (opening phrase)
NOTE = {"C5": 523, "D5": 587, "E5": 659, "F5": 698, "G5": 784, "R": 0}
BEAT_MS = 300
TUNE = [
    ("E5", 1), ("E5", 1), ("F5", 1), ("G5", 1),
    ("G5", 1), ("F5", 1), ("E5", 1), ("D5", 1),
    ("C5", 1), ("C5", 1), ("D5", 1), ("E5", 1),
    ("E5", 1.5), ("D5", 0.5), ("D5", 2),
]

try:
    print("Playing tune on GP0-GP11")
    while True:
        for name, beats in TUNE:
            play(NOTE[name], int(beats * BEAT_MS))
        time.sleep_ms(1000)
except KeyboardInterrupt:
    stop()
    led.off()