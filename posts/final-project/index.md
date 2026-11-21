---
title: Final Project - Sound Laser Planning
post-created: 2026-09-26
post-updated: 2026-11-19
---
# Overview

![Abstract system diagram, depicting the links from UI -> source board ->
modules](system-diagram.png)
## Description
For my HTMAA final project, I will be building a "sound laser," capable
of tracking individuals and directing a beam of sound to only one person out of
two separated by <50cm. There are two main parts to this project:

1. Steerable acoustic phase array
2. 2D steering interface

> **NOTE**: This is the final project tracking page. This is *not* a completed
> final project, and is continuously a work in progress. Check back over the
> semester to see how the page fleshes out.

## Planning
This section describes how I will use each week of the curriculum as a time to
make progress toward this final project. 

1. **Week 1** (planning): complete before idea
1. **Week 2** (laser cut): complete before idea
1. **Week 3** (embedded): side quest
1. **Week 4** (3D scan + printing): side quest - learn 3D print and CAD better
1. **Week 5** (electronics design): design PCB for all ultrasound transmitters
1. **Week 6** (electronics production, PCB mill): print PCB for hex ultrasound
   transmitters
1. **Week 7** (CNC): side quest: wood not useful to us
1. **Week 8** (input devices): camera localization/tracking system
1. **Week 9** (output devices): driving speakers; math
1. **Week 10** (mechanical, machine design): side quest - pancake printer
1. **Week 11** (wildcard week, molding/casting): XTool laser, PCB iteration, and
   learning the pick & place machine
1. **Week 12** (networking, communications): syncing multiple modular units
1. **Week 13** (system integration): finishing the project

## Week-by-week Progress
### Week 1
Ideate heavily. Settle on sound laser as my 10th idea. 

### Week 2
Finished before my idea. CAD skills will definitely be transferable.

### Week 3
Didn't see any great way to turn this embedded week into progress toward my
final project. Hence, I spent a good bit of time on the low-level processes:
understanding the tool chain and limits of my processor. There will certainly be
a big embedded component to my final project, but it will mainly come in week 9
when we control output devices.

### Week 4
This week's challenge was to make something that cannot be made subtractively.
The hexagonal housing for the sound laser can just as well be made on the CNC as
the 3D printer, given we have a small enough bit for the metal pin holes on the
hexagon. Thus, I will save the manufacturing of that part for week 7. 

This week I did do substantial research toward the final project electronics,
including ordering the parts (mainly the ultrasonic transmitters) so that they arrive in time.

### Week 5
Ordered 140 transmitters, and 5 receivers!

![Order with the transmitters](transmitter-order.png "w=1/2")

I found these transmitters on
[Alibaba](https://www.alibaba.com/product-detail/40KHZ-25khz-16mm-12mm-10mm-Ultrasonic_1601126592898.html).
I selected them for their low price, small size, and decent bandwidth.

![Transmitter data sheet](D40P10-datasheet "w=1")

Important details in this data sheet are the center frequency of 40kHz (good
sweet spot of precision and power in air), the size (10mm can be tightly packed)
and the bandwidth of `-6dB` (about `25%` acoustic power) at `2kHz` range, which
isn't great but the best of the options I found. 

Since this week was also PCB design, I designed a simple circuit to drive two of
these transmitters into an array of receivers. 

### Week 6
Fabricated a 4x16mm transducer test board. 

The 10mm transducers also arrived (ahead of schedule!). These are *much* smaller
than the `16mm` diameter ones from before, which simultaneously makes for a much
**denser** array, but also a much more **difficult** PCB to fit everything into. 

![Old 16mm transducers compared to the new 10mm ones!](10mm-vs-16mm)

Just playing around with them, here's a 19-transducer hexagon, which I think
might make for a good size for a single modular unit.

![19 10mm transducers in a hexagonal bundle](10mm-19-hexagon)

Designing a board for this, where multiple modular units can be placed without
gap between them, will be a major challenge (if not impossible with our PCB
design constraints).

Thinking about this project as assembling multiple modular units is a way to
spiral develop this project. This way, if all goes to shit and I only end up
with one 19-unit hexagon, then that's still a useable device and demo. And if
all goes according to plan, then I can assemble 7 of these together (one on each
face of the inner one), then we arrive
at an almost-packed hexagonal bundle of 133 units. 

> Even with this design, however, we only have the options of one or seven
> 19-unit bundles, as anything between them becomes asymmetric leading to bad
> sound lobes. So maybe 19 isn't the best size either. 

Another discussion I've had with EDS staff is designing this as a longer, 1D
shape. After all, a fair assumption we can make for our device is that user's ears
will be roughly coplanar. Therefore, we care more about our resolution
horizontally than vertically for a good demo. We definitely don't need to move
as much vertically as horizontally, so that usage desire *should* be reflected
in our design. 

### Week 7
I didn't work on my final project beyond doing some planning with Ben (TA)
during office hours. Here was some great advice he offered on final project
design: 
- Put transducers on a separate board with header pins that links transducer daughter board to control mother board
- Easiest way to solder in transducers is to just put them upside-down and apply
  solder to pad / pin sticking up from backside
    - This is *so* much simpler than the ideas I had in week 6
- Fine to order 2-sided boards off JLCPCB for final project - minimum 5
- On one vs. many MCUs:
    - Argument **for** MCU per board is to create modular, standalone units,
      that can also sync to a main system
    - Argument against multiple MCUs is complication and cost (need to device
      protocol to sync them all)
    - If we were to go single MCU route, we'd need a shift register or [pin
      expander](https://www.adafruit.com/product/5346?gad_campaignid=23986111167&gbraid=0AAAAADx9JvRPE1rEERu982J3lC-48eUM3)
      of some kind to time-share PWM generation across many units
- Really leaning toward planar array geometry rather than 2D array for more
  precision on that axis
  
### Week 8
Early development for camera tracking system. By the end we had face tracking
using an ESP-S3 Sense with a camera module. However, the face tracking
happened on the laptop end, using OpenCV with a powerful processor.

I don't think it'll be impossible to do face tracking on the ESP-S3 alone, but
it may be more trouble than it's worth. After all, face tracking is very
imperfect horizontally and depth estimation is done with heuristics, like
inter-eye distance. Thus, relying on the camera to do the steering may not be
effective. 

Another design for beam steering is then perhaps a touch screen, or capacitive
touch pad. Since we can only steer horizontally, and focus in depth, this is a
native 2D interface for our control system. The 3D printed base / housing needs
to support vertical tilt for mechanical leveling to the head plane. Perhaps we
put this on a servo, but a mechanical fixture I'm also happy with.  

![The three axes of steering. By adjusting phase, we have full control of the X
and Z ](steering-axes.png)

We control x (horizontal) steering through a linear phase delay between
consecutive transducers. We control z (depth) focusing through a quadratic
phase shift, which bends a closing arc to the center by starting the exterior
transducers earlier than the interior ones. 

![The two types of steering: horizontal and depth](steering-arrays.png)

For more ideas on UI, see [this page](ui.md).

### Week 9

I made a (baby) module of our final board! 
{{group w=1}}
![](week-9-board-front)
![](week-9-board-back)
{{end group}}

This module features 6 transducers, driven independently. The effective
horizontal pitch of these interlaced transducers is `5mm`, close to the
$\lambda/2$ optimum of `4.3mm`. 

We were able to demonstrate high beam directivity by "listening" with a 40kHz
receiver on a scope. We even played some sound over the speakers, demonstrating
the core principle of [non-linear
acoustics](https://en.wikipedia.org/wiki/Nonlinear_acoustics) for our first
time! 

This board will serve as a fruitful starting point for the final board. In the
final board, we may separate the functions of control and transmission into two
vertically stacked boards — a design I discussed in detail at the planning phase
of [week 9](week-9.md). The primary purpose for this is to increase board space,
enabling a larger grid of transducers per module. 

### Week 10
I found no time for final project work during the group project week. I had too
much fun working with the group that I wanted to use it as a week to concentrate
fully on something other than the final project.

# Design Overview
The system is a **source board** plus one or more identical **modules**.

- **Source board**: joystick + OLED for steering, and the power conversion (PD
  or barrel jack to `VM` and `5V`). It generates the shared sync line and the
  steering command.
- **Module**: two boards stacked on standoffs and linked by headers.
    - *Control board*: a Pico W, flashed with the module's identity.
    - *Transmitter board*: H-bridges and the transducers. Each module is 5 rows
      (sharing a signal) x 10 channel columns.

Modules chain to each other, and the first one connects to the source, with five
lines: `VM`, `5V`, `GND`, `CMD`, `SYNC`.

- **`SYNC`** is a 40kHz square wave. The **audio is encoded in its duty cycle**,
  so one line carries both the carrier timing and the sound.
- **`CMD`** carries the steering target (x, z) and global state. The source
  broadcasts one target. It doesn't send anything per module.

**Syncing** works by treating `SYNC` as a clock to re-trigger from, not
something to phase-lock to. On each cycle, a Pico PIO state machine measures the
incoming pulse width, then replays it on each channel with that channel's delay.
Because it re-syncs every cycle, there is no drift to correct, and the added
cycle of latency is identical on every module. A module's identity gives the
position of each of its transducers, and from that and the target in `CMD` it
computes its own delays: linear across columns for horizontal steering, and
quadratic for depth focus.

# Tasks Remaining
1. Python wave simulation software
1. Max power drive test (find how hard the transducers can be driven continuously)
1. Double-board stack test (header / standoff fit and Pico clearance)
1. Final module design (5 rows x 10 channel columns per module, two modules)
1. Power conversion design (on the source board)
1. Sync + `CMD` test between Picos, and the protocol between source and modules
1. Final modules fabricated and assembled (about a day each)
1. Driving firmware for arbitrary sounds (PIO sync, audio in duty cycle)
1. 2D control [UI](ui.md) and source board
    1. Display for where we're directing beam
1. 3D printed enclosure
1. Non-linear audio pre-processing to improve quality

## Timeline
I'm trying to make tasks week-relevant. I also want to respect that I have
final projects for two other classes due on the 10th, so I know that leading up to the 10th I will be
incredibly busy with those. 
| Task | Due Date | Designated Week|
| ------------- | ----- | ---- |
| Python wave simulation | Nov 21 | Wildcard |
| --Max power drive test (baby board)-- | Nov 22 | Wildcard |
| Final module parameters (rows & channels) | Nov 23 | Wildcard |
| --Double-board stack test-- | Nov 24 | Wildcard |
| Final module design v1 | Nov 25 | Wildcard |
| 2D control UI decided | Nov 27 | Networking |
| Sync + CMD test between Picos, source <-> module protocol | Nov 28 | Networking |
| Final module design v2 + power conversion design | Nov 29 | Networking |
| 2D control UI board made | Dec 1 | Networking |
| Module firmware (knows its transducer count) | Dec 1 | Networking |
| Module 1 fabricated and assembled | Dec 6 | System integration |
| Driving firmware for arbitrary sounds | Dec 9 | Project Development |
| Source board with power conversion | Dec 9 | Project Development |
| Module 2 fabricated and assembled | Dec 12 | Project Development |
| 3D printed enclosure | Dec 12 | Project Development |
| Non-linear audio preprocessing | Dec 12 | Project Development |
| Integration, demos, presentation | Dec 15 | Project Development |

---

# Demo Ideas
- Mosquito buzzing ear-to-ear
- Long distance
- Reflections
- [Cymatics](https://en.wikipedia.org/wiki/Cymatics): Baby powder to see sound
  waves midair
- Sweeping a sound across a semi-circle of people, and having people raise their
  hand when they can hear it 

---

{{dropdown Relationship to other coursework}}
Optics calculations in 6.2540, a Nanofabrication class I'm taking this semester,
inspired the idea for a phased array. Spectroscopy, photolithography, and
almost everything nano revolves around exploiting critical distances of
constructive / destructive interference, which is one of the core principles of
this prospective project.

Lab 3 in 6.2050, MIT's FPGA course, revolved around SPI, UART, and processing
audio input from a microphone. 
{{end dropdown}}
