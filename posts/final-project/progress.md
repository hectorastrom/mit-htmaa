---
title: Final Project - Week-by-Week Progress
post-created: 2026-09-26
post-updated: 2026-12-12
---
> Lost? See the [root](final-project/index.md) page for an overview of how everything fits together.

## Week-by-week Progress

### Week 1
Ideated heavily and settled on the sound laser — a phased array of ultrasonic
transducers that makes audio audible only where it is aimed — as my 10th idea.

![First sketch of the sound laser](w1-laser-sketch "w=1/2")

*Full details in [Week 1](week-1.md).*

### Week 5
Ordered 140 ultrasonic transmitters and 5 receivers, chosen for low price,
small size and decent bandwidth around the 40kHz sweet spot for air. I also
designed a simple circuit to drive two of them into a receiver array.

![The transmitter order](transmitter-order "w=1/2")

*Full details in [Week 5](week-5.md).*

### Week 6
The 10mm transducers arrived early and are far smaller than the 16mm test
ones, making for a denser array but a harder PCB. I fabricated a 4x16mm test
board and found that a 19-transducer hexagon makes a good modular unit, which
led to spiral-developing the project as modular units that tile together.

![19 10mm transducers in a hexagonal bundle](10mm-19-hexagon "w=1/2")

*Full details in [Week 6](week-6.md).*

### Week 8
Early camera-tracking work: face tracking worked using an ESP32-S3 Sense, but
ran on the laptop. The overall experience and result was poor, so I moved
toward a 2D touch interface for steering input, where horizontal steering is a linear phase
delay across transducers and depth focus is a quadratic one.

![The steering axes](steering-axes "w=1/2")

*Full details in [Week 8](week-8.md).*

### Week 9
Built a "baby" module of the final board with 6 independently driven
transducers at a 5mm effective pitch, close to the 4.3mm half-wavelength
optimum. Listening with a 40kHz receiver on a scope showed strong beam
directivity, and we played audio through it, demonstrating non-linear
acoustics for the first time.

{{group w=1}}
![](week-9-board-front)
![](week-9-board-back)
{{end group}}

*Full details in [Week 9](week-9.md).*

### Week 11
Used wildcard week to train on the pick and place machine and designed a
charlieplexed proximity sensor board with ultrasound, LEDs and an op amp. The
real goal was deciding whether the machine suits my final board, which needs
an H-bridge and capacitor per channel; I've concluded it won't be worth it for
what I'm building.

![The PROXIMATOR9000](w11-proximator-9000 "w=1/2")

*Full details in [Week 11](week-11.md).*

### Week 12
Designed, milled and assembled the source board, with a touchscreen for beam
steering and a USB-C PD buck for power. We prototyped the four-page steering UI
in pygame then ported it over to C++ to run on the ESP32-S3.

![The repaired source board pulling 20V](w12-fixed-board "w=1/2")

*Full details in [Week 12](week-12.md).*

### Week 13
Connected the source board to the week 9 baby board, investigated power draw,
and worked through the `SYNC` and `CMD` signals between them. I also began
the enclosure design and reorganized this documentation.

![Connecting the source board and baby board](w13-connection "w=1/2")

*More details in [Week 13](week-13.md).*

---
[Back to final project home](final-project/index.md)
