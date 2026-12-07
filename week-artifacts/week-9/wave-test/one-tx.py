# Flash with mpremote
# Info:
# - Upload a file to the board: mpremote cp main.py :
# - Upload a whole folder: mpremote cp -r my_folder/ : (runs main.py)
# - Run a local script without saving it to flash: mpremote run one-tx.py

import rp2
from machine import Pin
import time

FREQ = 40_000      # Hz
ON_MS = 10000
OFF_MS = 1000
BLINK_MS = 100     # LED toggle interval while on


# decorator to compile function body into PIO assembly code
@rp2.asm_pio(set_init=(rp2.PIO.OUT_LOW,) * 4)  # GP0..GP3
def diff_square():
    # Each Python method gets assembled into one assembly instruction
    wrap_target()
    set(pins, 0b0101)  # GP0, GP2 high; GP1, GP3 low
    set(pins, 0b1010)  # GP0, GP2 low;  GP1, GP3 high
    wrap()

# Initialize new state machine 0 (0-7 available), have it run the diff_square
# routine, and since it's two instructinos we run at a 2*40KHz clock. Pin root
# reference (for the set commands) is 0, so LSB is pin 0
sm = rp2.StateMachine(0, diff_square, freq=2 * FREQ, set_base=Pin(0))
led = Pin("LED", Pin.OUT)

def stop():
    sm.active(0)
    sm.exec("set(pins, 0)")   # force both outputs low

try:
    print("Starting 10s/1s ON/OFF square wave")
    while True:
        # ON: 40 kHz differential + blink
        sm.active(1) # SM runs in parallel to CPU code
        t0 = time.ticks_ms()
        while time.ticks_diff(time.ticks_ms(), t0) < ON_MS:
            led.toggle()
            time.sleep_ms(BLINK_MS)

        # OFF: all pins low, LED off
        stop()
        led.off()
        time.sleep_ms(OFF_MS)
except KeyboardInterrupt:
    stop()
    led.off()
