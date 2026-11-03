---
title: Final Project - Circuit
post-created: 2026-10-31
post-updated: 2026-11-03
---
# Circuit for an Ultrasonic Phased Array
## Precedent: non-phased array
Precedent from [this video](https://youtu.be/aBdVfUnS-pM?si=PuFrVHyFNDxLE1dQ&t=79)
![Circuit from video. Uses NE555 timer to produce a constant 40kHz square wave,
frequency-modulated by the low-passed audio-in. The L293DNE (4 half-H-bridges)
drives the speaker with high power (12V), while the LM7805 converts 12V -> 5V
for logic parts](pcb-precedent.png)

One viewer commented that 12V was very quiet, and that 24-30V faired much
better. 

## Parts
- [D40P10](https://www.alibaba.com/product-detail/40KHZ-25khz-16mm-12mm-10mm-Ultrasonic_1601126592898.html)
  40kHz transmitters
- [74HC595D](https://www.digikey.com/en/products/detail/nexperia-usa-inc/74HC595D-118/763087)
shift registers 
    - (D package preferred for soldering)
- [74LVC1G14GW](https://www.digikey.com/en/products/detail/nexperia-usa-inc/74LVC1G14GW-125/946657)
logic inverter
- [TB67H451AFNG](https://www.digikey.com/en/products/detail/toshiba-semiconductor-and-storage/TB67H451AFNG-EL/16572546)
H-bridge to drive transmitters
- RP2350 XIAO (12 PIO state machines)
- Caps
    - [C3216X7R2A104K160AA](https://www.digikey.com/en/products/detail/tdk-corporation/C3216X7R2A104K160AA/513967)
    0.1uF bypass caps (1206, 100V), one per H-bridge
    - [EEE-FN1E101UL](https://www.digikey.com/en/products/detail/panasonic-electronic-components/EEE-FN1E101UL/12459663)
    100uF bulk cap
- VM (motor voltage) Amplitude Modulation
    - THT 2.54mm male pin header for VM supply
    - 2-3Ah 5S (18-21V) or 6S (22-25V) battery (for portability)
    - Using the "brake" mode (HI-HI) on the H-bridge IN1 and IN2

Audio is output over USB-C from iPhone, though VM power has to come from a
separate power source (such as a fixed PSU or 5S/6S battery).

## Design

> More on this in the Design page, which needs to be updated to reflect the new
> linear array design over the hexagonal bundle we were originally planning.

One long array, multiple rows. Number of rows controls vertical directivity,
while number of columns controls horizontal directivity. All transducers in a
shared column can be driven with the same signal (same H-bridge). Columns /
independently phased channels (IPCs) are updated at the same cadence from
multiple shift registers. 