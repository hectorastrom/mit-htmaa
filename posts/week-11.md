---
title: Week 11: Wildcard Week
post-created: 2026-11-19
post-updated: 2026-11-23
source: https://academy.cba.mit.edu/classes/wildcard/index.html
---
{{hide}}
![Description of final result](final-result)
{{end hide}}

The goal of this week was to design and produce something with a new machine,
define a new assignment for ourselves *with* that machine, and complete that
assignment. 

{{hide}}
### Peer highlights
This section is meant to highlight some of the projects from this week that
other students in the class made that I found to be *astonishing*. 

1. 
{{end hide}}

## Learnings

---

# Planning

---

# Pick and Place Training

The pick and place training was very fast and straightforward. Frankly, I didn't
do much wildcard work in wildcard week, and instead took the time to develop my
final project. I maintain this is a better use of my time than doing more
trainings on machines I don't hope to use for my final project. 

Don't get me wrong: there was a lot of cool things to do this week! Multi-axis
machining, water jets, engraving 3D images into acrylic, embroidery... All are
things that may come up in the future of my career in building, but in every
case it feels like I'd *want the proper training again* to use it. These are big
machines that should be respected, and so spending a couple hours with them this
week toward some product that won't be used in my final project didn't seem like
the best use of my time. 

With that caveat all aside, I will describe my training on the pick and place
machine led by Dimitar. He helpfully prepared a [usage
guide](https://pub.cba.mit.edu/dimitar.dimitrov/home/misc/_pnp/index.html) that
we followed during the hour long training. 

![Pick and place doing it's thing: placing a 1 accelerometer and 1
cap](https://drive.google.com/file/d/1jxzHTV_0KceTEsJksadMWjnAGBWQGK7M/view?usp=drive_link) 

## The Machine
We were trained on the [LumenPnP V3](https://www.opulo.io/), an **open-source**
(that should scare you) pick and place machine. This device, as the name would
suggest, is built to pick up tiny SMD components with small vacuum tips and
exactly position them on your board. It does **not** (unlike nicer pick and
place machines) dispense solder paste, so this is something you apply
beforehand. 

The docs are found [here](https://docs.opulo.io/openpnp/v4/ftp/).

In our testing, the machine was configured for strip / tray feeding, where we
manually slide one part of the tape into a slot on the machine bed, tell it
where to find it and the spacing between consecutive components, so that the
machine can automatically go find the right component. It also supports tape
feeders, where we place the complete roll of tape at the front of the machine
and it'll automatically roll as we collect more components. We'll definitely
need these if we want to place more than 5-10 components, because the strip
simply can't expose that many at once. 

![Our test board mounted on the bed of the pick and place](board-mounted.png)

Pick and place machines work optically, with two very high quality cameras. One
camera is the end effector, and is used for collecting all positions: the board
corners, the components, and the points where they will be placed. The second
camera is used after pick and before the place. The machine moves the end
effector centered over the second camera, located in the bed itself, to view the
orientation of the component it just picked it. It can then draw an outline
around the component its holding, determine its rotation and offset from center,
and adjust accordingly in its place. As simple as these machines may seem in
operation, they are awesome in design!

> I also gained so much more respect for any precise XY machine after machine
> week, where our CoreXY gantry wobbled and stalled all over the place (granted,
> we were moving a very top heavy load). 

## The Process
![Software interface of the LumenPnP](pnp-software.png)

The software was a bit clunky for what its meant to do. In sum, we use the
software to home the machine, locate the edges or alignment markers of our board
(called *fiducials*), specify the source trays for each component, and start the
process. As mentioned earlier, we mount the trays of our components on the board
itself with little 3D printed holders. We register the location of these holders
in the software, then link components from the `positions.csv` file (more on
this file below). We then register at least three known locations on the board (three
points gives location and orientation) with their position on the bed using the
camera and manual movement. Then the rest is automatic and placed. 

### Getting Our Component Positions

The `positions.csv` file needed for any pick and place (including when sent to a
board house) can be generated in KiCad. Here's the process:
1. Set the Drill/Place File Origin
    1. All positions will be defined relative to this point, so it **must be
       identifiable on our board** because we'll have to find it on the PNP
    1. That means it should be some corner (typically bottom left) or a marker
       on the board
1. File -> Fabrication Outputs -> Component Placement (.pos, .gbr)
1. Set the options according to your board house. Here's a good start:
    1. Format: CSV
    1. Units: Millimeters
    1. Files: "Single file for board" 
    1. Include only SMD footprints: **on**
    1. Exclude all footprints with the Do Not Populate flag: on, if you use DNP.
    1. Use drill/place file origin: **on**
1. Generate Position File

These settings should be adjusted for the board house you're ordering from. For
example, JLCPCB lists their file format [here](https://jlcpcb.com/help/article/pick-place-file-for-pcb-assembly).

Here's a table (made from the CSV) of what the actual content of one of these
files looks like. I generated this automatically using the "Fabrication Toolkit" library
JLCPCB recommends for KiCad exports. 

| Designator | Mid X | Mid Y | Rotation | Layer |
|---|---|---|---|---|
| C2 | 112.25 | -115.5 | 90.0 | top |
| C3 | 154.595 | -122.0 | 180.0 | top |
| C4 | 145.75 | -122.0 | 180.0 | top |
| C5 | 138.905 | -121.9 | 180.0 | top |
| C6 | 132.405 | -121.65 | 180.0 | top |
| C7 | 126.25 | -122.25 | 180.0 | top |
| C8 | 120.0 | -122.25 | 180.0 | top |
| D1 | 153.5 | -168.25 | 270.0 | top |
| J1 | 160.0 | -125.38 | 0.0 | top |
| J2 | 112.5 | -135.54 | 180.0 | top |
| LS10 | 130.0 | -105.339746 | 90.0 | bottom |
| LS5 | 155.0 | -114.0 | 90.0 | bottom |
| LS6 | 145.0 | -114.0 | 90.0 | bottom |
| LS7 | 135.0 | -114.0 | 90.0 | bottom |
| LS8 | 150.0 | -105.339746 | 90.0 | bottom |
| LS9 | 140.0 | -105.339746 | 90.0 | bottom |
| M1 | 131.95 | -152.11 | 270.0 | top |
| U10 | 119.75 | -128.25 | 90.0 | top |
| U5 | 153.595 | -128.0 | 90.0 | top |
| U6 | 145.5 | -127.75 | 90.0 | top |
| U7 | 138.655 | -127.9 | 90.0 | top |
| U8 | 132.405 | -128.15 | 90.0 | top |
| U9 | 126.155 | -128.1 | 90.0 | top |

This comes from my week 9 board. I didn't take much care to set the origin on
this board, so X and Y's are kinda random. 

## The Board
We tested on some old boards that Quentin had made. These were built with a
single 1206 cap, a **very small** [LSM6DSV16XTR](https://www.digikey.com/en/products/detail/stmicroelectronics/LSM6DSV16XTR/16841485?gad_campaignid=17922795960&gbraid=0AAAAADrbLlh5wpSdB-5TFkj-cjFW-yZQz) accelerometer, and a XIAO. We don't place the
XIAO because it's too heavy for the machine, so we just tested with the cap and
accelerometer. 

The first step, since our pnp doesn't apply solder paste, is to apply solder
paste ourselves. These boards were made in a board house, so we can request (for
very cheap) a solder mask to be sent with them. 

> Aside: I have wanted to try the DIY
> solder mask that Neil suggests by using a cut up soda can, but have yet to get a
> chance. In all likelihood I will be ordering my final boards from JLCPCB, so I
> suppose I don't need to ever try this. But I feel this strong pull toward
> making **more automated DIY PCB fabrication**, and this would definitely be
> part of that effort. 

![The blank boards and their solder mask](board-and-mask.png)

Applying the solder mask was surprisingly tricky since the accelerometer pads
were so tiny. I found that spreading the paste like butter, but with additional
downward press to push the paste through the holes aggressively, was a good
strategy. We used an old credit card to do this. 

After placing the components, we threw the board in a literal toaster oven at
425° to reflow, and tada!

![The fruits of our labor: Quentin's board with the two pnp components placed on
top and reflowed](finished-board.png)

## The Limitations
Dimitar was, on the net, pretty negative about the LumenPnP. In particular, he
thought it was bad because:

1. Setup took 15 hours (a lengthy process)
1. The software is highly manual and error-prone
1. Rehoming the machine is very aggressive, and will knock small components out
   of their open tape containers
1. It doesn't dispense solder paste
1. Positioning is done with a D-pad set of buttons, not a continuous joystick
1. Tape-feeder setup, part of any respectable pick and place, is complicated and
   not worth the hassle to him yet (I would need this for my 20+ components of
   one type)
1. Vacuum, in his testing, was too weak for heavy components (like a XIAO)

But for picking a thing and placing it, it works great!

## Should I Use This in My Final Project?
Here's the question: now that I've been trained, and have access to this
machine, is it worth to use for my final project?

For my final project, I'm effectively making a larger version of my [output devices](week-9.md) board,
which requires 1 H-bridge + 1 1206 cap per channel. In the final design I'll
have 20-30 channels. That means 20-30 H-bridges, and 20-30 caps. So 40-60 small
items to carefully place and reflow. Is that hard to do by hand? Not *really*.
I estimate it would take around an hour to get everything placed, and I'd have
to be very careful not to bump into them as I bring it to a hotplate. If I order
from JLCPCB, then the solder mask comes essentially for free, and renders
paste application (a feature this pnp lacks) a non-issue. So actually, all the
time of assembly goes in careful placement of these 40-60 components. In which
case, the answer actually feels like **yes**, this would be worth it. 

There are two main caveats to this yes that I'll mention now. 
1. Setup for a new design seems pretty time-consuming, as Dimitar did a lot of
   work ahead of time so that our training was smooth
2. The trays currently configured for feeding are not long, maybe `5"`. That's
   about half the length of the tape strip with all my H-bridges, so we'll need
   to program in some manual stop halfway to readjust it, or get those tape
   feeders setup

But all-in-all, I could see this pnp being a useful machine for me. My final
board isn't crazy, but this thing is highly precise once everything is setup.
And I like the idea of my board assembly being so automated: it makes me feel
futuristic. So yes: **I'll revisit this machine in a couple weeks when I assemble
my final board**

---
# Pick and Place Assignment
In addition to *learning* a new machine, I need to do something with it. So
here's the assignment I've set for myself:

**Use the pick and place machine to fill a board with more than 20 components.
You must design the board and it must be interactive.**

Constraints set. So here's my idea: a grid of LEDs that fill up with the
proximity of my hand. We already have the device for this: ultrasonic TX and RX.
These are exactly what's used for sonar: one TX transmitter sends out a pulse,
and the RX transmitter measures how long it takes to come back. Also, grids are a natural fit for
something that can explode our component count (and thus mandate the PNP), since $N^2$ is a big number,
always. 

> Aside: other ideas
> 
> Another idea for the input of the LEDs was a microphone controlled module. The
> grid, each element of which would need to be individually controlled, would
> then be able to represent a coarse FFT of the incoming sound. We could e.g.
> bin from 0-200Hz, 200-400Hz, ... 800-1000Hz on the 5 columns, and show their
> relative amplitudes. I think this would be neat to do cause you'd see the
> signal progress. However for complexity reasons, and because I think
> ultrasound is so sick, I opted for a proximity sensor board. 

![Overview of my PNP-suitable board](proximator-9000.png)

### Charlieplexing
> **Note:** This can be largely ignored: I ended up vastly simplifying the
> design and code by just using solid rows of LEDs that fill, which is the only
> resolution of proximity I could report with a single TX/RX pair, anyway. 

To have full control of the LEDs, we could address them with $N+1$ wires using a technique known as
[Charlieplexing](https://academy.cba.mit.edu/classes/output_devices/array/Charlieplexing.pdf), which Neil previously demonstrated in class. In fact, Neil
already shared a board that does most of this for us:

![Neil's charlieplexed board design](neils-charlieplexed-board.png)

TODO: add link to project in week11/neil folder

--All I have to do now is modify this board to the components I have, add a
microphone module, fabricate, pnp, and edit the code. So: *just about everything
else!* And since I've prioritized final project work this week, I'll be doing
this over the course of a single day.--{{later Nov 23 | Actually I'm not going
with Charlieplexing at all, so Neil's board is nothing but a seed for this idea}}

Charlieplexing is an  elegant solution to the individual control element control
problem. But now that I'm describing this, I realize I *don't actually need
individual element control*. I needed it for a mic FFT idea I had earlier, but
since I've pivoted to a proximity sensor we just need to represent a single
dimension of value: the distance from object to board. Thus, I will simplify the
whole board design.


## Components

I found this set of [very small SMD RGD
LEDs](https://www.mouser.com/en/ProductDetail/Cree-LED/CLV1A-FKB-CK1VW1DE1BB7C3C3?qs=7D1LtPJG0i2cnTtfEdN8RA%3D%3D&gad_campaignid=22329777553&gbraid=0AAAAADn_wf3u6znJZqtUFwV2fMXTlD9a3)
in EDS ([datasheet](https://www.mouser.com/datasheet/3/1324/1/HB_CLV1A_FKB.pdf)). These would be a massive pain to mount ourselves, but with the pnp this
could be quite quick. 

Nevermind, those RGB LEDs would be a terrible choice for **getting this done**.
That's because they're *so* different from the LEDs Neil used in his example
board. Neil used these [B1911 red
LEDs](https://www.digikey.com/en/products/detail/harvatek-corporation/B1911USD-20D000114U1930/15519991),
with only two pins and a 0603 package. I couldn't find any 0603 single-color
LEDs (single color is great cause it's just two pins) in EDS, but I did find
the 

[Dialight
598-8230-107F](https://www.digikey.com/en/products/detail/dialight/5988230107F/1291283),
a 1206 orange LED. It's got the same pin mapping and effectively the same power
requirements as the B1911's. So while the RGB LEDs would have required a
complete redesign of the pins (and possibly take prohibitively many pins), this
just requires a footprint update and re-spacing of everything. Not awesome, but
not bad. 

I *could* ask around if anyone has the 0603 LEDs (afterall, Neil did), but don't
think it's worth my effort. And if I did, then I probably wouldn't have enough
board design practice, anyway. So alas: here we go. 

## Board Layout

---

# Final Project Work

## Understanding Theory
A large chunk of my weekend (most of Saturday) was spent better understanding
the theory of my device. 

## Source Board Design

## Small Tests

### Max Voltage to Transducers


### Inter-Module Connection Headers and Transducer Spacing
I rely on my modules being connected

---
# Final Project Feedback
I got lots of feedback on my final project this week as I begin to focus all my
energy toward it. We have three weeks left, so all the things I've meant to
leave flexible up to this point (i.e. the exact array config, the sound source,
whether to keep transmitter and control board separate, power management, and
steering interface) need to be decided upon ASAP.

The feedback came from a progress review with Anthony and a fortunate meeting
with [Joe Pompei](https://www.media.mit.edu/people/pompei/overview/), founder of
Holosonics and pioneer in non-linear acoustics. Joe's
[dissertation](https://dspace.mit.edu/entities/publication/86e68c9c-9436-4183-84c9-f968cd13b104)
has been immensely valuable to form the theory of this project, so I was
grateful to receive more personalized feedback on my work from him. 

### Anthony's Feedback
Let's start with the progress review with Anthony. In the meeting we went over
my system diagram, timeline, and brainstormed some solutions for problems I'm
undecided on. Here are the biggest takeaways:
1. We are more than allowed to order boards from a board house, which eliminates
   the time and variability that comes from making my own (fairly large) boards
    1. I've found the board fabrication process to be one of the most fun parts
       of the class, actually, since it's the most complete immersion with your
       system you could have (you're literally putting on every single part).
       However, week 6 will show you how much variability there is in this
       process and given that I probably won't be making many boards by hand in
       my greater career I think it's actually a good choice to practice
       ordering from a fab house
    1. Ordered boards can be arbitrarily big, so we can combine transducers and
       control all-in-one
    1. I still want to make some board by hand again, so I'll do that for the
       source board
1. Add greater explanation on final project system design (particularly signals)
    1. I found myself doing a lot of system explanation to Anthony that wasn't
       obvious from my website, meaning that I should go back and fill in that
       complete information. In particular, Anthony wanted to know more about
       the structure of the signals that modules communicate with 
1. Given that the phased array is *built* for aiming from a fixed location,
   mobile power management is not a priority: go with a fixed PSU
   1. Fixed PSU can either be a USB-C PD supply + trigger board (max 20V input)
      or some DC 12V supply with a boost converter to bring up to 24V  
1. Touchscreen LCD might be the easiest approach to 2D, but decoupling display from
   control improves our steering resolution
    1. Anthony has several cheap touchscreens
       ([1](https://www.sparkfun.com/color-320x240-touchscreen-2-8-inch-ili9341-controller.html?gad_campaignid=17479024039&gbraid=0AAAAADsj4EQ6Yv7Y0X-OOvDo33ENT49kr)),
       which couple the "how do I steer" with the "where am I steering"
       information. This is a simple solution
    1. One advantage of a joystick + separate OLED is that focus location and
       display of that location could be separated. There's a chance that the
       touchscreen is too coarse of a grid to get the steering resolution we'd
       like, thought I honestly think the risk of this is small
1. Demo is sweeping a wave across a semi-circle of spectators and having them
   raise their hand when they can hear it

### Joe's Feedback
It was a very fun experience to look around his office and get to demo the best
of this tech. It works great. I would love to see his tech in phased array form,
which is what I'm building now. 

1. H-bridges work great! But they're expensive: consider just using amplifiers
   (e.g. a transistor or op amp) to go higher voltage
   1. For 6 transducers at 25V (50Vpp) I measured a 60mA draw -- is 10mA for a
      single transducer enough to justify an H-bridge
1. Consider inductors to impedance match (absorbs the "shock back" from the
   transducers, which can be modelled as capacitors returning some energy into
   the H-bridge)
1. Consider how you're changing the duty cycle of the wave (what resolution of
   audio can you obtain?)
    1. The obvious answer is that the source board carries a variable duty-cycle
      PWM which can be easily computed on any CPU
    1. What's still not obvious is if my plan of having PIOs detect the rising
       edge of that `SYNC` signal, measuring the duty cycle, then propagating
       that + phase shifts to each of the 10 channels it controls -- all in
       under 25us -- will work?
1. Affirmation: definitely interlace the transducers to halve the effective
   horizontal pitch

He also showed me an alternative ultrasonic transducer called an [electrostatic
transducer](https://www.senscomp.com/product/pid-604142-series-600-instrument-grade-ultrasonic-transducer/).
I'm using piezoelectric transducers: I drive current into piezoelectric
crystals tuned to resonate at 40kHz, which then move a cone-shaped diaphragm to
push volumes of air. These are, apparently, terribly impedance matched to air.
What this means is that a lot of the signal reflects, leading to lower intensity
transmission and worse power efficiency. Electrostatic transducers greatly
improve upon this. These are constructed by surrounding a membrane, a metallized polymer
film (like Kapton), with two electrodes. The top electrode is perforated to
control air flow which tunes damping. A large DC voltage of 100V-300V is applied
across the electrodes, which primes the membrane. Then a smaller AC voltage at
our oscillation frequency oscillates the membrane to move air. While these are
really well impedance-matched to air, they're actually limited by the breakdown
voltage of air between the electrodes (the point where air conducts and we see
sparks). 

Electrostatic transducers were actually first made for polaroids to range-detect
for auto-focusing. So cool! You can think of them as the macro versions of [CMUT
transducers](https://pmc.ncbi.nlm.nih.gov/articles/PMC3158704/), which are the
nano-fabricated evolution of ultrasound technology (enabling *much* denser
phased arrays!). Butterfly and Versonics are two big companies that manufacture
these. I've known about these much longer as ultrasound is highly relevant in
BCI for neuromodulation. 

### Pick & Place
In addition, this week's exposure to the pick & place machine opened up
automated part placement as a possibility for my boards as well. I'll be placing
~20 H-bridges and caps, so we're at the borderline of it being a worthwhile time
investment to automate this process. In reality I'd probably spend less time
just soldering myself, but just the knowledge of it being automated could be
a satisfying return on investment. 

---

---

# Artifacts