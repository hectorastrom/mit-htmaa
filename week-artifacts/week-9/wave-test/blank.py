# Upload with mpremote run blank.py
import rp2
from machine import Pin
import time

print("No music.")
print("Just blinking 1s on 1s off")
led = Pin("LED", Pin.OUT)
while True:
    print("On")
    led.on()
    time.sleep_ms(1000)
    print("Off")
    led.off()
    time.sleep_ms(1000)