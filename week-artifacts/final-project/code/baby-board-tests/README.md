# Baby Board Tests

Using my week-9 board with 6 transducers to run some tests. Namely:
1. Max Vpp transmitters can tolerate
1. Range of sound that can be heard
1. Audio preprocessing stages to improve non-linear acoustics

## Constant tone
Driving 25V for 10m on 6 transducers, at tone frequency of 233Hz. 
Power draw: 0.05-0.06A
H-bridge temp: Warm to hot, but can definitely hold finger on it
Transducer temp: Warm

Up to 14.0m I'm not seeing a further temperature rise. 

Conclusion: safe to drive at 50Vpp for as long as we want.

Not considered: duty cycle of this 233Hz wave (was this a generous frequency,
and higher frequency would be a much longer duty cycle)

## Max Vpp
Have gone to 25V (50Vpp) max for a constant tone only once

