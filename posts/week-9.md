---
title: Week 9 - Output Devices
post-created: 2026-10-05
post-updated: 2026-10-05
source: https://academy.cba.mit.edu/classes/output_devices/index.html
---
{{hide}}
![Description of final result](final-result)
{{end hide}}

The goal of this week was to...

{{hide}}
### Peer highlights
This section is meant to highlight some of the projects from this week that
other students in the class made that I found to be *astonishing*. 

1. 
{{end hide}}

## Learnings

---

# Planning
My goal for this week is:
1. Be more effective with my time, by doing less planning (the thing I'm doing
   *right now*)
1. Get a functioning, modular linear phased array with my 10mm transducers

My stretch goals are:
1. Get a **larger** functioning linear phased array by using PIOs and shift
   registers
1. Enable VM rail amplitude modulation to play sounds over the speakers
1. Create a solder mask on a laser cutter to make electronics fabrication easier

I will primarily building off the work from week [5](week-5.md) and
[6](week-6.md)


## Problems with Week 6 Board
As a reminder, here is the phased array circuit board we had at the end of week
6: 
![](end-week-6.svg)

This board consists of:
1. Four 16mm 40kHz transducers
1. One XIAO RP2040 
1. One 100uF bulk cap

Problems with this board:
1. XIAO RP2350 > RP2040, so we must update this footprint
1. To avoid breaking more XIAOs: use header pins
1. Use smaller 10mm transducers
1. Solder transducers on other side of board, so components can be placed within
   the footprint of the transducers
1. Be more economical with space, so multiple of these boards can be vertically
   stacked with minimal distance between transducer rows
1. Configure `0.8mm` clearance on ground pad to maximize `1/32in` bit usage

![Problems with the old board](week-6-problems)

On this same board, we can use the `F` hotkey to flip the transducers on the
other side. Although KiCad wasn't complaining before about parts being within
the courtyard of the transducers, now it is extra explicit that we're soldering
on the other side.
![Just put the transducers on the other side to get more space and make
soldering easier](flipped-transduscers.png)

The new design I want should contain longer linear regions. I want to design for
modularity such that the horizontal extent of the phased array can easily be
extended. And I want to minimize the number of MCUs I place on my board. 

## The New Board Design
The new board is actually *two* new boards! I want to separate concerns of
"control" and "transmission". My phased array quality will be primarily
constrained by four things:
1. The gap between transducers / transducer pitch
1. The number of transducer elements
1. The phase resolution which I can control the transducers
1. The power I can output to each transducer (absolute max `80Vpp` for a 2% duty
   cycle burst)

2 and 4 are largely fixed: we only purchased 140 transducer elements for our
final project (tens of which I expect to *lose* in the process of iteration),
and we don't want to go above `24V` for safety and power constraints.

That leaves our job this week—and for the rest of the semester—to optimize 1
and 3. So let me explain how I think this new board design will help.

This board is better due to its choice of breakout board and utilization of 3D
space. In past boards, we've been relying on the XIAOs. These boards are good,
but above all else are limited in their GPIOs. Simply by grabbing a different
board — the Pico W — we're lifting our GPIO count from 9->26. That makes driving
multiple transducers easier and faster, since we're not relying on time-sharing
that might come from a shift-register (one design I was considering used a PIO +
shift register to drive 8 pins with one GPIO, if everything were fast enough).

The second improvement is the separation of the transmission from the control,
by creating a transmission board that sits ABOVE the control board. This is
better it enables tighter packing of the ultrasonic cans, limiting the
production of [grating lobes](https://en.wikipedia.org/wiki/Grating_lobes).

Here's the overview:

![The NEW two board design](two-board-drawing.png)

As you can see, a single module is comprised of one control board and one
transmitter board. Multiple modules can be chained together using shared SYNC
and power signals. There are a few free design parameters here, but right now
one module will drive 20-40 transducers each. Let's look into each of these
pieces separately, since we'll need to KiCad them shortly.

### The Control (+ Source) Board
The **control** board is the brain of a module. Every control board is identical.
One board, designated the *main* board, will be the root receiver of external
power and CMD / steering signals from a "**source**" board. It's comprised of:
1. 1 [Pico
   W](https://pip-assets.raspberrypi.com/categories/686-raspberry-pi-pico-w/documents/RP-008312-DS-2-pico-w-datasheet.pdf),
   surface-mounted by its castellated pads, USB facing a board edge
1. 3x 2x4 (24-pin) pin female header to the transmitter board (20 drive signals on GP0–19 + (VREF/5V, GND)+ (VM, GND))
1. 1x5 female bus header (left): VM, GND, 5V, SYNC, CMD
1. 1x5 male bus header (right): VM, GND, 5V, SYNC, CMD
1. 2x 100 Ω series resistors (safety): GP26 → SYNC, GP21 (UART1 RX) → CMD
1. 1 Schottky diode from bus 5V → VSYS
    1. Lets bus 5V and USB 5V coexist, so my laptop can be plugged in 
1. (OPTIONAL) resistor divider for board identity on one GPIO

Note that we will want to design a separate power management board to deliver
24V, 5V, and SYNC signals to the main board. This "**source**"
board will also contain the ESP32-S3 camera, collecting face tracking
information to send steering signals to the modules (through the duty cycle of
the SYNC line).

I know little about power management, and will save the construction of the
source board for a later week (this week we'll just use a fixed PSU + USB). All
I know is that we want to take in up to 24V, convert that to 5V so we don't need
additional USB power, and add protection from shorts and backflow. 
Some early research suggests that this **source** board must contain:
1. Keyed main power connector (VM + GND), fuse, and reverse-polarity diode
1. VM → 5V buck converter feeding the bus 5V line
1. ESP32-S3 + Camera
    1. Audio transmitted over Bluetooth or WiFi (e.g. from phone) to ESP
1. (OPTIONAL) Power indicator LED
1. (OPTIONAL) Power switch

To reiterate: this week I will build the control board, but not the source
board. Since the SYNC command won't be coming externally, we'll generate it from
this single small module we're building. 

### The Transmitter Board
The transmitter board contains all transducers, caps, and H-bridges. It's
milled to exactly 100 mm long (on our `70mmx100m` Cu-FR1 stock) so the 10 mm
column pitch is continuous across modules. It's comprised of:
1. $10R$ 10mm 40kHz transducers
1. 10 TB67H451AFNG H-bridges (RS tied to GND, exposed pad to GND pour)
1. 10 0.1 µF 50 V bypass capacitors, one at each H-bridge VM pin
1. 1 low-profile bulk capacitor (47–100 µF, >=35 V)
1. 3x 2x4 (24-pin) male header to the control board (20 drive signals + (VREF/5V, GND) + (VM, GND))

Where $R$ is the number of rows of transducers we select for each transmitter board.
Each **column** shares the same drive
signal. Higher $R$ = greater vertical directivity, but I don't care for steering on
the vertical axis (a departure from my original hexagonal design which features
2D beam forming). However, I do care that we're tight enough vertically that we
roughly span a head's height, avoiding someone sitting down being able to hear
the same beam of a standing person. What we *do* care about is *horizontal
directivity* (along the plane of a person's ears) which is decided by the number
of columns. 

To eliminate [grating lobes](https://en.wikipedia.org/wiki/Grating_lobes), we'd
need to pack these cans so that the separation between the cans $d<\lambda/2 =
4.3\text{mm}, \lambda = 8.6\text{mm}$. Packing them side by side, we'd achieve a
pitch of `10mm`, which is quite far from this ideal. However, we can interlace
the transducers to get an effective pitch of `5mm`! Each transducer must still
be controlled separately. This is a core tradeoff between **horizontal extent**
(controls beam width of sound) and **grating lobe offset**. A $1\times10$ can
packing arrangement (per row) would yield a tighter overall horizontal
directivity, while a $2\times5$ arrangement yields a farther grating lobe.
My goal is to make sound directive enough that one person standing 1/3m away
from another person, 3-5m from this device, would not be able to hear sound
beamed at another person. More directed than that, and we'd just get beams so
directed that it'd be single-ear, and exacerbate errors in my tracking system. 

![Interlacing our cans drops our effective pitch from 10mm ->
5mm](can-packing.png)

Problem is, naively repeating the pattern across separate modules will leave `5mm`
gaps in every other half-row.

![Naive interlocking will leave 5mm gaps](naive-interlocking.png)

To mitigate this, we can inset the board `2.5mm` from each transducer edge,
which will let board contact fill the space between the transducers.

![A smarter interlocking mechanism centers the two half rows such that each has
a 2.5mm overhang on one side](smart-interlocking.png)

For this board, I'm planning to make $R=1$ for simplicity and conservation of
material. In the final project, a realistic scaling is $R\in \{2, 3, 4\}$ and
up to 3 modules (at max 120 transmitters)

### Headers
I had to think a lot about headers for this design. Headers are weirdly
confusing to me, even though they really just break into:
1. SMD or THT
1. Male or female
1. Vertical or horizontal
1. Pitch (default `0.1in = 2.54mm`)
1. Count

Trying to align my desires with the stock of the lab, I guess, was the confusing
part. EDS contains some set parts, while the fablab KiCad library
represents a different set. There's usually a lot of overlap, but sometimes EDS
has something (for example, SMD horizontal female headers) that the fablab
library doesn't. 

The best headers I found for the job in the lab were:
1. 2x5 Male Vertical SMD for transmitter board-to-board connection
1. 1x30+ Female Vertical THT for control board-to-board connection 
    1. Use rivets + solder them side by side; THT lets us do this without any
       gap between
1. 1x20+ Male Horizontal SMD for control board module-module connect
1. 1x6 Female Horizontal SMD for control board module-module connect
![Selecting the right headers from the lab](headers.png)


---

# PCB Design
## Transducer Daughter Board
### D40P10 Footprint Creation
I need a new footprint for the 10mm transducers, which maintain these
dimensions:
![](d40p10-dims.png)

I'll start by copying the footprint we made in week 5 for the TCT40 16mm
transducer, and resize things appropriately. As I mentioned in week 5, our mill
can only make holes at `0.83mm` or `1.5mm` in diameter. The legs are `0.64mm` in
diameter, so I'll size down to the `0.83mm` holes. As mentioned in week 6, the
small pad diameter around the hole made soldering very difficult, and resulting
in me tearing up a trace. So this time around, I'll make this pad generously
larger. I'll set it to `1.6mm` so it's at least twice as big as the hole. 

![Configuring hole and pad sizes for 10mm transducer](d40p10-pad.png "w=1/2")

Another thing I'll do is shrink the courtyard to just `0.05mm` past the can
radius, so these cans can be *very* tightly packed. 

Tada!

![Completed footprint for the D40P10 transducers](d40p10-footprint.png)

###


---

# Part 2

--- 

# Other work
## Website improvements

## Final project updates

---

---

# Artifacts