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
better because we wants the ultrasonic cans to be packed as tight as possible,
to limit side lobe production. Ideally, we'd pack them to $d \leq \lambda / 2 \approx
4.3mm$ to minimize grating lobes, but we're already past that (we have a minimum
spacing of `5mm` due to our transducer size) so we're trying to damage control.

Here's the overview:

![The NEW two board design](two-board-drawing.png)

As you can see, a single module is comprised of one control board and one
transmitter board. Multiple modules can be chained together using shared SYNC
and power signals. There are a few free design parameters here, but right now
one module will drive 20-40 transducers each. Let's look into each of these
pieces separately, since we'll need to KiCad them shortly.

### The Control Board
The control board is the brain of a module. It's comprised of:
1. 1 [Pico
   W](https://pip-assets.raspberrypi.com/categories/686-raspberry-pi-pico-w/documents/RP-008312-DS-2-pico-w-datasheet.pdf)
1. 2x10 array of female headers 
1. 1x2 array of female power headers
1. 1x3 female sync + power header
1. 1x3 male sync + power header
1. (IF MAIN BOARD): 1x2 main power header


### The Transmitter Board
The transmitter board contains all transducers, caps, and H-bridges. It's
comprised of:
1. $N\times10$ 10mm 40kHz transducers
1. 10 TB67H451AFNG H-bridges
1. $N\times10$ bypass capacitors
1. 1 bulk capacitor
1. 2x10 array of male headers
1. 1x2 array of power headers

Where $N$ is the number of rows we select for each transmitter board.
Transducers are arranged into rows, with each **column** sharing the same drive
signal. More rows = more vertical directivity, but I don't care for steering on
the vertical axis (a departure from my original hexagonal design which features
2D beam forming). However, I do care that we're tight enough vertically that we
roughly span a head's height, avoiding someone sitting down being able to hear a
the same beam of a standing person. What we *do* care about is horizontal
directivity (along the plane of a person's ears) which is decided by the number
of columns.

For this board, I'm planning to make $N=1$ for simplicity and conservation of
material. In the final project, a realistic scaling is $N\in \{2, 3, 4\}$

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