---
title: Final Project - Source Board
post-created: 2026-11-12
post-updated: 2026-12-12
---
> See the [project map](final-project/index.md#map) to see how it all comes together.

# Overview
This page describes the **source** board that controls high level instructions
and behavior of the sound laser. The source board consists of:

1. User interface to steer acoustic beam
1. Utilities to record and store sound
1. SYNC/CMD signal generation for modules
1. Power management

On this page, we consider different approaches to each of these problems. As
we'll come to decide when thinking about audio input, I fix the XIAO ESP32-S3 Sense as the
MCU of the source board the source board. The remaining components are designed
around the capabilities of the ESP32-S3. 

If you don't care to hear my thoughts about tradeoffs, then just read the
sections of the final design: we use a [touchscreen](#touchscreens) to steer XZ, an [adjustable stand](#adjustable-stand)
to angle Y, and a [USB-C PD trigger](#sourcing-power) to power our boards. 


![From week 12: the steering UI running on the touchscreen of the source board](https://drive.google.com/file/d/1ZDPAGut1p4tgyMtx_nZP_nYuQI7x4pWJ/view?usp=drive_link)

---

# Building the Source Board

For complete documentation on my process building the source board, visit the
[week 12 page](week-12.md).

---


# Steering UI
![The steering axes of our array](steering-axes.png)

For the steering UI, we decided to use an [LCD touchscreen](#touchscreens). The
following is some insight into the thought process that got us there. 

## XZ Steering
The section concerns user interfaces to input the XZ target position of the
beam. X and Z can both be steered with phase shifts on our array. 

### Camera Tracking
Week 8 showed us that using the ESP32-S3 camera is no fun. It's possible to get
the live feed displayed over WiFi, where laptop processing (OpenCV) can be done
to do face tracking. We could then, in theory, stream the 2D positional
information back over WiFi to the ESP32. There are two reasons I don't like this
setup:

1. WiFi dependency -- ideally our phased array can be used without WiFi
   (especially the oh-so-special 2.4GHz connection the ESP requires)
1. Off-board compute -- we're delegating a core feature of our device to a
   massive alternative system, so the phased array function depends on another
   device being properly configured

There is still some hope that face tracking could be done on the ESP32-S3, as
there are precedents for this using the
[esp-dl](https://github.com/espressif/esp-dl/tree/master/models/human_face_detect)
library. So why do I still not want to do face tracking on-device, which was my
original plan for this project:
1. No native depth -- depth relies on heuristics in the video, like inter-eye
   spacing, possibly producing an incorrectly biased Z target
1. Noisy tracking -- even with OpenCV on laptop, with me sitting <0.5m from the
   camera, the face bounding box jumped around like crazy. So chances that a
   less-performant model, updating at a lower frequency, for a person farther
   away, will perform well are **slim**. 
    1. New X estimates redirect the beam, so you could literally hear the beam
       jittering around you. 

In sum, I'm partial to methods that rely on human steering and fix our beam
(position doesn't change without an input to do so). Humans are good are
learning new tools, so I have complete faith in us to become skillful at
accurate beam steering, provided the interface is expressive and intuitive
enough. 

### Capacitive Touch Sensing

Precedent: [Tangara music
player](https://www.crowdsupply.com/cool-tech-zone/tangara). 

![Tangara 2D touch pad](tangara-touch-pad.png)

Three electrodes arranged in a circle evenly gives you capacitance measures for
two electrodes at any point of contact. At the edges of each electrode signal
strength is 0, and in the middle it's at its maximum. Simplest localization is
linear interpolation between strengths of contact on two electrodes.

This gives you rotary motion, like an iPod touch wheel, but it does **not** give
you 2D position (I don't know how far *in* your finger is on the wheel). If we
wanted to do steering with a touch pad, we'd need a full 2D pad.

You can buy these, like [this
one](https://www.microchip.com/en-us/development-tool/AC164161), for relatively
cheap. But hooking this up to a board will take a lot of pins. Not sure if this
is the killer feature we should spend time on. 

### Joysticks
Joysticks are a simple solution to 2D steering. We could then render the
position as a sphere on an [OLED](https://www.amazon.com/Self-Luminous-Display-Compatible-Arduino-Raspberry/dp/B09JWN8K99/) display, helping users understand where in space
they're directing the beam to. 

Joysticks are cheap, and seem relatively simple to wire. Here's an [analog
joystick](https://www.adafruit.com/product/2765), and here's one with a [breakout
board](https://www.adafruit.com/product/512). All of the microcontrollers we've
used in this class have exposed analog pins, so we don't even have to bother
with a ADC. 

A nice thing about joystick + OLED is that it decouples the steering granularity
from the display granularity. The SSD1306 OLEDs we'd likely use are only 128x64
displays, which limits us to 128 horizontal bins and 64 depth bins. If we wanted
to steer over a range X range of 60°, then each pixel represents ~0.5°, which is
well below the actual phase granularity of our array. If we want to control to
depth of 3m, then each depth step would be nearly 5cm — honestly, that's
acceptable, but I'm just laying this all out as a thing to consider. Thankfully
with this design the joystick can move in continuous steps, with the
display updating only when we've crossed a certain threshold of movement. 

### Touchscreens
There are many cheap touchscreens that solve the problem of input + feedback all
at once. They're also fairly high resolution, with this [SparkFun
touchscreen](https://www.digikey.com/en/products/detail/sparkfun-electronics/COM-28379/26523955?gad_campaignid=20228387720&gbraid=0AAAAADrbLlitNq-CGGAaMwvlmIldelJmA) 
boasting a respectable 320 x 240 pixel display. 

I can't tell if the SparkFun touchscreen is resistive or capacitive. If it's
resistive it could be quite frustrating to use. 

A big consideration is the pin use of these touchscreens. The touchscreen has
(at minimum) 3
SPI pins, 2 CS# pins (for screen and touch, separately), and a pin for touch
sensing. On the XIAO ESP32-S3
we have 11 available GPIOs (D0-D10). On the expansion board, the microphone uses internal pins, but the
SD card is wired to the same SPI pins as the GPIOs (SCK=D8, MISO=D9, MOSI=D10). We'll
control SPI comms (shared by screen, touch, and mic) with separate CS# lines to
each device. 

Despite taking a lot of pins, it seems fairly likely that we'll have enough pins
for everything we need. Taking into consideration the flexibility of this
approach and the minimization of separate components (since someone has already
done the work to combine components for us), **I choose a touchscreen as the UI
for XZ steering on my final source board.**

![Example UI for the touchscreen. Information about active steering is
displayed for each possible location on the screen.](touchscreen-ui.png)

## Y adjustments
Our array shares phase within columns, so we cannot steer vertically. However, we still have a vertically directed beam (created by stacking multiple
rows of transducers). So we need some mechanism to control the tilt of the array
to position it to the right height of the user (their ears). I intend to make
this mechanical, as an electrical solution is overcomplicating things for our
needs

### Adjustable Stand
A simple solution to multi-axis Z is something like an adjustable stand like one
used on the back of a Nintendo Switch. One good design for this I found was this
[laptop stand.](https://www.reddit.com/r/3Dprinting/comments/1bfdhn5/designed_and_printed_an_adjustable_computer_stand/)

![A simple stand solution we could prop the phased array up with to various
angles](laptop-stand-example.png "w=1/2")

And here's a [GrabCAD
model](https://grabcad.com/library/adjustable-mobile-phone-stand-1) for a phone
stand using the same idea. 

The basic premise is that we need a set of fixed grooves that a support, free to
rotate on a hinge, can lock itself into. I don't totally know how to 3D print
joints, but perhaps it's just a semi-compliant fork-like mechanism we can squeeze and let
expand inside a joint hole, so that the restoration force of the material is
what keeps it in the joint. I think this would be fun to design and highly
functional. 

### Ball and Detent
Here's a more fancy idea using a mechanism. We want a stiff rotary mechanism: something we can turn and have it hold in
place. A little Googling led me to believe a ball and detent mechanism is the
right solution for this. I know little about mechanisms, but would be very
pleased to have something like this in my final design to angle the whole array. 

I found [this video](https://www.youtube.com/watch?v=qUkXTm1FJAw) very helpful
in learning about the ball and detent. And here's a [CAD model](https://grabcad.com/library/rotating-knob-1) I found showcasing
the inside of the mechanism.

![Inside the ball and detent mechanism: a spring loaded steel ball tries to stay
in its groove with a resistance proportional to the spring strength.](ball-and-detent.png)

The ball and detent is usually designed with a spring and metal ball. This lets
us finely tune the stiffness of the joint. It can probably also be made with 3D
printed flexures only, though I doubt those would hold. 

---

# Audio Input
The [XIAO ESP32-S3
Sense](https://wiki.seeedstudio.com/xiao_esp32s3_getting_started/), which we
worked with during [week 8](week-8.md), has *everything* we could ask for with
respect to sound:
1. A microphone
1. 8MB Flash (91s of 44.1kHz 16-bit sound)
1. [microSD](https://wiki.seeedstudio.com/xiao_esp32s3_sense_filesystem/) card slot (GBs unlocked!)
1. WiFi (possibly streaming from phone, as an alternative interface for control
   signals or audio inputs)

It's really the perfect brains for the source board. 

For the final demo, I intend to will have filled an SD card with a variety of
sample sounds (perhaps controllable on the same LCD display used for XZ steering
as a menu). I will also have a "free speaking" mode where I can talk into the
mic and replay that over the array. These come for free with the ESP32-S3 Sense.

---
# Signal Generation
Signal generation is simple. There are two signals the source board needs to
produce: `CMD`, which comes automatically from our steering UI, and `SYNC`,
which we produce from the audio input. Both are generated from GPIOs on the
ESP32-S3. 

The `CMD` signal is the `(x,z)` location we're aiming toward. This is repeatedly
broadcast, with additional syncing bits, over the `CMD` header pin. Each module
repeatedly reads this value and recomputes the phase offsets whenever it
changes. 

The `SYNC` signal is the variable duty-cycle 40kHz PWM that syncs all modules
together. The duty cycle is determined by the content of the audio, so
pre-processing will be done on the source board to convert an audio stream into
the correct `SYNC` signal.

---

# Power Management
The most important function of the source board is to provide power to
our modules. Power is split into `5V` logic (for powering MCUs, like the Pico and
ESP-32-S3) and `VM` logic, for driving H-bridges at high voltage.

Initially I was interested in making this a battery powered device, so that it
can be "standalone," in some sense. I later de-prioritized this given that one of
the main reasons to build a *phased* array in the first place (as opposed to a
mechanically steered one array) is because it **we do't need to move it**. So why
would I need it to be battery powered?

## Power Estimates
Cool: so no battery power. Now the question is what power I need for my device? 
The transducers are rated for 80Vpp at 1% duty cycle, and the TB67
H-bridges. We want to stay safely below these limits while going as high as we can to get
maximal power and volume on this array. I tested the [week 9](week-9.md) board
at 25V input (50Vpp on transducers) for 15 mins and found warm, but not hot
transducers and H-bridges. So I am confident **25V is a safe voltage** for our
device. I tested this using a fixed PSU, which read a `0.06A` draw for the
6-element board. Thus, I estimate at 25V that **each transducer + H-bridge draws around 10mA**.
Under this estimate, we can compute the overall power requirements of our
(conservatively) 120 element final design:

$$
P_\text{VM} = 120 \times (\texttt{VM }\text{V} \times 10\text{mA})
$$

I leave $\texttt{VM}$ as a free variable as some voltages are easier to reach than
others.

What about the other devices? We've decided that our boards (source + modules) will also have at least two Pico
W's, an ESP32-S3, and an LCD touchscreen. The Picos sip up to 70mA each (WiFI
active), and ESP32-S3 on the source board 240mA if we're using WiFi. The
touchscreen is unknown but probably pretty negligible (estimate 0.5W). All these devices are
powered at `5V`, produced by a buck converter that will bring down our `VM`
source (more on this later). Buck converters are not lossless in their power
conversion, so a reasonable estimate seems to be 10% power lost to heat in
conversion. With this we can compute our logic power draw:

$$
\begin{align}
P_{5\text{V}} &= 5\,\text{V} \times (70\,\text{mA} + 240\,\text{mA}) +
P_{\text{LCD}} = 1.55\,\text{W} + 0.5\,\text{W} = 2.05\,\text{W} \\

P_\text{logic} &= P_{5\text{V}} / 0.90 \approx 2.3 \text{W} \\

P_\text{total} &= P_\text{logic} + P_\text{VM}
\end{align} 
$$

In the next section I discuss options for sourcing this power, which decide our
`VM` practically. From there we can compute the estimate the actual power
consumption in W. 

## Sourcing Power
Power can be sourced in so many different ways. The ways I'm most used to are:
1. Benchtop variable PSU
1. Barrel jack
1. USB-C PD

The benchtop PSU is by far the most natural solution, since it's what I use to
quickly test my device anyway. I haven't tested the full range of the PSU, but
I expect it to reach between 0-30V and 0-3A safely. This means we can kick the
decision of what `VM` to use even further down the line, and will have no
worries about power. But it's bulky, overkill, and inelegant. I obviously cannot
use a benchtop PSU for my final device.

A barrel jack is just a port, but it's common to see these powering motorized
devices. I have full faith that we could find a barrel jack PSU with high enough
voltage and power, but it is just inferior to the last option: USB-C PD.

USB-C PD really showed its worth in [machine week](week-10.md) when we used it
to incrementally raise the voltage to the steppers to see if it would resolve
stalling. Pairing a USB-C PD capable source with a small trigger/decoy board
that does the USB negotiation for up to 20V is a straightforward way to get
power. USB-C is so ubiquitous, can be straightforwardly paired with
battery packs, and will be useful for my future projects. The one downside of
USB-C PD is that its max voltage is 20V, which is short of the 25V I know we can
safely provide to the transmitters. Alas, I think it will be enough. Thus, **I
choose USB-C PD as the power source for the phased array**. 

## Components
With USB-C PD as a locked design decision, let's order our components. Since 20V
is the upper bound voltage, we compute our total power as:

$$
\begin{align}
P_\text{VM} &= 120 \times (20\text{V} \times 10\text{mA}) = 24\text{W} \\
P_\text{logic} &\approx 2.3 \text{W} \\ 

P_\text{total} &= P_\text{logic} + P_\text{VM} \approx 26.3 \text{W}
\end{align} 
$$

The components we need are:
1. An SMD USB-C PD trigger that can be placed on our PCB
1. A 45W+ (safe margins) USB-C PSU 
1. A buck converter rated for 20V -> 5V
1. Schottky diode to enable concurrent laptop and external power

The USB-C PD trigger boards were easy to find on Amazon. [These $2 boards](https://www.amazon.com/gp/product/B0CPDRY45Q?smid=A6DS8EPUNWIZT) look easy to
mount and adjust the voltage on, and arrive in a day. 

![Dimensions of USB-C PD trigger board, measured by some kind Amazon reviewer on
a Keyence IM-8000 optical measurement tool](usbc-pd-trigger-dimensions.jpg "w=1/2")

[This tiny $16 Anker
charger](https://www.amazon.com/gp/product/B0H7C6M5R6?smid=A294P4X9EWVXLJ)
supports up to 65W. It claims its outputs are 5V⎓3A / 9V⎓3A / 15V⎓3A / 20V⎓3.25A
(65W Max). We won't need more than 1.5A ever, so this is a perfect item for us
(and is good to have even after the class!)

For the buck converter I'll ask Anthony what we have available. This
[TPS543021DRLR](https://www.digikey.com/en/products/detail/texas-instruments/TPS543021DRLR/28738761?s=N4IgTCBcDaICoAUDKBWALAZgAwgLoF8g)
4.5-28V buck converter seems like a good option, though. 

Okay I'm back: turns out Anthony only has linear regulators like the 7805 for
me, or very large, very high power bucks. I just want something small that I can
mount on a board and dissipate the ~0.5W that it takes to go from `x -> 2W` at
90% efficiency. Because I care about shipping times, I returned to Amazon. I
found this simple $8 [pack of six 5-30V -> 5V buck converters](https://www.amazon.com/Converter-Voltage-Regulator-MP1584EN-Adjustable/dp/B0GHRPDKHW?sr=8-4) that look super
easy to mount on a board. 

![Dimensions of 5V buck](5v-buck-dims.png "w=1/2")

> Note: Buck vs. boost vs. buck boost
> 
> I got these terms confused often, but the difference is very simple: a buck
> converter *bucks* the voltage down to a lower level. A boost converter
> *boosts* it up. And a buck boost is capable of doing both. 

Finally, --the lab has many SMD Schottky diodes I can use. Here's
[one](https://www.digikey.com/en/products/detail/comchip-technology/CDBM1100-G/2021250)
I planned to
use in week 9.-- {{later Dec 12 |
Actually, EDS had **no** SMD Schottkys. I opt for
[1N4001](https://www.digikey.com/en/products/detail/diotec-semiconductor/1N4001/13164614?gad_campaignid=20228387720&gbraid=0AAAAADrbLljQPdUa07-HfRpiuzUARbFNd)
thru-hole diodes, soldered onto the surface, in the module and source board.}}

---

# BOM
*Parts used on the source board, exported from the KiCad schematic. Prices are
single-unit DigiKey prices (SparkFun for the touchscreen, Amazon for the PD
trigger and buck).*

| Component | Ref | Quantity | Price / Unit | Total Price |
|---|---|---:|---:|---:|
| [XIAO ESP32-S3 Sense](https://www.digikey.com/en/products/detail/seeed-technology-co-ltd/113991114/19285530) | U1 | 1 | $13.90 | $13.90 |
| [320x240 SPI TFT touchscreen (ILI9341)](https://www.sparkfun.com/color-320x240-touchscreen-2-8-inch-ili9341-controller.html) | DS1 | 1 | $16.00 | $16.00 |
| HW-398 USB-C PD trigger board | PS2 | 1 | ~$2 | ~$2 |
| [MP1584EN mini buck converter (5V)](https://www.monolithicpower.com/en/documents/download/product/236/MP1584.pdf) | PS1 | 1 | ~$1.33 ($8 / 6) | ~$1.33 |
| [1N4001 diode](https://www.digikey.com/en/products/detail/diotec-semiconductor/1N4001/13164614) | D3 | 1 | $0.14 | $0.14 |
| [Panasonic EEE-FN1E101UL 100 µF bulk cap](https://api.pim.na.industrial.panasonic.com/file_stream/main/fileversion/19782) | C1 | 1 | $0.70 | $0.70 |
| [1206 LED](https://www.digikey.com/en/products/detail/dialight/5988230107F/1291283) | D1, D2 | 2 | $0.36 | $0.72 |
| 1 kΩ resistor, 1206 | R1 | 1 | $0.10 | $0.10 |
| [10 kΩ resistor, 1206](https://www.digikey.com/en/products/detail/yageo/RC1206FR-0710KL/728483) | R2, R3 | 2 | $0.11 | $0.22 |
| [1206 jumper (0 Ω)](https://www.digikey.com/en/products/detail/yageo/RC1206JR-070RL/729184) | JP1, JP2, JP3 | 3 | $0.10 | $0.30 |
| [Six-pin right-angle SMD socket header](https://gct.co/files/specs/2.54mm-socket-spec.pdf) | J1 | 1 | $0.2192 | $0.22 |
| **Estimated parts total** | | | | **$35.63** |

---
[Back to final project home](final-project/index.md)
