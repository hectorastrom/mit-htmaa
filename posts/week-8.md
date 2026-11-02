---
title: Week 8
post-created: 2026-10-31
post-updated: 2026-10-31
source: 
---
{{hide}}
![Description of final result](final-result)
{{end hide}}

The goal of this week was to create an embedded project using a microcontroller
and a sensor. This is back in territory I am comfortable with. Excited to see
how learnings from past weeks will help me here. 

{{hide}}
### Peer highlights
This section is meant to highlight some of the projects from this week that
other students in the class made that I found to be *astonishing*. 

1. 
{{end hide}}

## Learnings

---

# Planning
One desire for my final project is the ability to track a person to direct the
beam toward them. I also want a GUI to orchestrate path planning, such as a
back-and-forth sweep, for routines to demonstrate the phased array directivity. 

There are so many cool devices we could possibly work with, from vector magnetic
sensors (IMUs), capacitive touch and proximity sensors, and biosignal sensors
(PPG). This is the type of work you could spend all 12 weeks of the class doing,
and still have barely scratched the surface on what to try.

## Camera vs. ToF
My vision for this device is a cyclops with an "eyeball" that follows a person
around. This eyeball will be the main sensing unit, which could either be a
camera (the
[OV5640](https://www.digikey.com/en/products/detail/seeed-technology-co-ltd/114993115/21277047)
with an ESP32-Sense) or an array ToF sensor (like this 
[VL53L5CXV0GC](https://www.digikey.com/en/products/detail/stmicroelectronics/VL53L5CXV0GC-1/14552424)).
The camera I **know** will work, but in some regards feels like a *brute-force*
solution since I don't necessarily need all that information. The ToF array will
be more of an experiment to get working, as its FOV is up to 65° so it will
require panning over a space to get the nearest object and track to that. ToF
will not be able to handle multi-subject tracking, tracking of a person not
closest in frame, nor a native GUI for path planning. So while the ToF feels
more "purpose-built" and "minimal", I expect I'll have a less enjoyable time —
and less performant device — by using it. 

In addition to positional tracking, I also need information about range for beam
forming. This can be obtained, with no additional hardware, using an occasional
ultrasound ping. After all, one of the core uses of ultrasound T/R is proximity
detection. So at the start of tracking phase we can direct the beam X/Z toward
the person, then estimate Y (depth) using the ultrasound ping. Thereafter, we
keep a running estimate of depth based on person scale in frame, until a new
person is to be found. An easier alternative is to use priors over size, such as
average human height or inter-pupillary distance, as a grounding value for depth
from camera alone. In this build, this is what I'll use. 

Choosing to use the ESP32-Sense is a binding decision for the final project.
Either the ESP32 will usurp the RP2350 as the main control unit (for generating
phase-delayed PWMs for each transducer) or we will need to build an SPI link between
the information in the ESP32 (like person location and updates required to each
phased array) and the MCU driving the transducers.

I haven't sufficiently confronted this decision of microcontrollers, so I ought
to take this time now to compare the specs of the devices I have available. 

## Comparing Microcontrollers for Final Project
I asked Claude to compile information about each possible microcontroller Neil
has spoke about in class. In particular, we want our microcontroller to be high
clock rate (for 40kHz square wave generation across multiple time-shared
transducers), many pins, available breakout board, and an extra niceties.
Processing power does not matter for anything except the tracking system, which
I'm growing convinced should be separated from the phased array controller so
function is isolated. 

| Chip (dev board) | Core | Clock | Standout for this job |
|---|---|---|---|
| RP2040 (XIAO RP2040) | 2× Cortex-M0+ | 133 MHz | 8 PIO state machines |
| RP2350 (XIAO RP2350, Pico 2) | 2× M33 | 150 MHz | 12 PIO state machines |
| ESP32-S3 (XIAO ESP32S3 Sense) | 2× Xtensa LX7 | 240 MHz | LCD_CAM and I2S parallel output, camera |
| ESP32 classic | 2× LX6 | 240 MHz | I2S parallel output |
| ESP8266 | 1× Xtensa | 80 MHz (160 overclocked) | little |
| nRF52840 (XIAO nRF52840) | M4F | 64 MHz | PWM-with-DMA, but only 4 channels |
| SAMD11C | M0+ | 48 MHz | timers, very few pins |
| ATtiny (1-series) | AVR | 20 MHz | tiny and cheap |

The RP2350, with its 12 PIO state machines (ultra-fast, assembly-programmable,
memory-less coprocessors), is the compelling choice for the phased array
controller. The XIAO breakout board for the RP2350 has 11 digital output pins,
so we can use 11/12 of our PIOs. Each one of these PIOs can be hooked up to a
shift register, like this
[74LVC595AD](https://www.digikey.com/en/products/detail/nexperia-usa-inc/74LVC595AD-118/1692642)
which operates at 3.3V and effectively splits 1 GPIO pin into 8, so we can
control 4 (if we drive IN1 and IN2 manually) or 8 (if we use logic inverters).
There's a timing question here, which I should take the time to address.

### Transducer Timing
Each transducer is driven by a 40KHz carrier wave. That wave has a period $T$,
with $360\deg =2\pi$ of phase shift within that period. Each period is $25\mu
s$, so one degree of precision within that period is $25 \mu s / 360\deg =
69.4ns$ per degree. 

The frequency we need our shift register (and MCU) to operate depends on the
resolution of phase shift we want — the number of bins a square wave could fall
into. We communicate with the shift register over SPI. 

TODO: 

## Enclosure Design

TODO: 

---

# PCB Design
Since this project called for the XIAO ESP32-S3, I needed to add some more XIAO
symbols and footprints to KiCad. I followed this [FabLab
guide](https://fabacademy.org/2026/labs/zoi/xiaolibfix.html). I followed the [XIAO ESP32-S3
documentation](https://wiki.seeedstudio.com/xiao_esp32s3_getting_started/) in
setting up the board. The ESP32-S3 connects to a separate "Sense" board,
containing a mic, camera, and MicroSD. I didn't need to add a separate
symbol/footprint for this since it mounts the ESP32-S3 directly using a very
dense connector at the bottom of the board.



---

# Coding

--- 

# Enclosure design

---

# Other work
## Website improvements

## Final project updates

---

---

# Artifacts