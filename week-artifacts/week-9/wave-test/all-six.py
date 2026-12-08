"""
Blasts a 50% duty cycle 40kHz wave synced across all transducers, so this is
inaudible. 
"""


import rp2
from machine import Pin
import time

FREQ = 40_000      # Hz
ON_MS = 10000
OFF_MS = 1000
BLINK_MS = 100     # LED toggle interval while on

N_PINS = 12                 # GP0..GP11
PATTERN = 0b0101_0101_0101  # even GPs high, odd GPs low -> 6 differential pairs

# Two instructions per period -> clock the SM at 2*FREQ
@rp2.asm_pio(out_init=(rp2.PIO.OUT_LOW,) * N_PINS)
def diff_square():
    wrap_target()
    mov(pins, x)            # GP0,2,4,.. high; GP1,3,5,.. low
    mov(pins, invert(x))    # flipped
    wrap()

sm = rp2.StateMachine(0, diff_square, freq=2 * FREQ, out_base=Pin(0))

# Load the pattern into X once (it persists across start/stop)
sm.put(PATTERN)
sm.exec("pull()")
sm.exec("mov(x, osr)")

led = Pin("LED", Pin.OUT)

def stop():
    sm.active(0)
    sm.exec("mov(pins, null)")   # force all 12 outputs low

try:
    print("Starting 10s/1s ON/OFF square wave on GP0-GP11")
    while True:
        sm.active(1)
        t0 = time.ticks_ms()
        while time.ticks_diff(time.ticks_ms(), t0) < ON_MS:
            led.toggle()
            time.sleep_ms(BLINK_MS)

        stop()
        led.off()
        time.sleep_ms(OFF_MS)
except KeyboardInterrupt:
    stop()
    led.off()