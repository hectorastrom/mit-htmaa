---
title: Week 11: Wildcard Week
post-created: 2026-11-19
post-updated: 2026-11-30
source: https://academy.cba.mit.edu/classes/wildcard/index.html
---
![The PROXIMATOR9000: a simple board to detect object proximity with,
deliberately, a LOT of parts](3d-board.png)

The goal of this week was to design and produce something with a new machine,
define a new assignment for ourselves *with* that machine, and complete that
assignment. 

{{hide}}
### Peer highlights
This section is meant to highlight some of the projects from this week that
other students in the class made that I found to be *astonishing*. 

1. 

## Learnings
{{end hide}}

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

[Neil's charlieplexed board (folder)](https://forge.cba.mit.edu/863.26/hector.astrom/src/branch/main/week-artifacts/week-11/neil)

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

### LEDs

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

Page 14 of the [selector guide](https://s3-us-west-2.amazonaws.com/catsy.557/DIA_Selector_Guide_SMD_060820.pdf) states that these Dialight LEDs have a $V_f$
(voltage drop) of 2.1-2.4V at a test current of 20mA. I found the
Absolute Maximum Ratings in a separate datasheet for the 598 model (0603
variant)
[here](https://www.mouser.com/pdfDocs/Dialight_CBI_data_598-0603_Apr2018.pdf).

{{group w=1 | 598-8230-107F Orange LED Datasheet}}
![](dialight-forward-current.png)
![](dialight-datasheet.png)
{{end group}}

We'll wire a row of 5 LEDs in parallel (so they each get a `3V3` drop). Each
GPIO on the RP2350 has a configurable drive strength of 2 mA, 4 mA, 8 mA, or 12
mA, with 4mA as the reset value. So we'll be sharing the 12mA available on each
pin across the five LEDs, for roughly 2.4mA per. 

In MicroPython, we up the drive strength like so:
```python
from machine import Pin
p = Pin(15, Pin.OUT, drive=Pin.DRIVE_3)   # DRIVE_0=2mA, 1=4mA, 2=8mA, 3=12mA
```

The LEDs report a 30mA absolute max $I_f$ at a consistent $\approx 2.3\text{V}$ drop.
The XIAO GPIOs operate at 3.3V, meaning that we need a $3.3 - 2.3 = 1\text{V}$
drop across our current limiting resistor. So if we target a voltage drop of
2.4mA, a $R=500\Omega$ value seems like a good choice. These are readily
stocked in the lab; in fact, Neil used the same $R=499\Omega$ resistors in his
design. 

### Ultrasound
The sonar system consists of one TX transducer and one RX transducer. We will
not use an external H-bridge or driver IC in this project. Instead, the TX
transducer will be driven differentially by two complementary PWM signals on two
GPIO pins. With a 3.3 V supply, this gives a peak-to-peak drive of 6.6 V across
the transducer.

I already tested that a 6.6V signal will be enough, by driving a 5V (generous
low bound) sinusoid into one transmitter and seeing if there was anything
measurable on the receiver end. This is all done on a scope: 

![Seeing if I could drive transducers with just a 5V signal and read anything
meaningful on
the receiver](https://drive.google.com/file/d/1ThKyYV8pp6hq9PKDKXilM-wUVt0Alx9p/view?usp=drive_link)

The RX transducer is a bit more complicated. For one: it's analog. We need to
read the voltage changes at its `+` terminal faster than they come in. Since
these cans resonate at 40kHz, that means our min $f_s = 2 \times 40\text{kHz}$
but a more idealistic value for a clearer picture of the signal is something like
$f_s = 200\text{kHz}$. But these voltage fluctuations are ***tiny***. We are
reading the *reflected energy* of an already small wave.

![Basic principles of sonar, demonstrated on a scope. As our hand nears the TX
transducer, the sound reflects off my palm and returns to the RX transducer.
This sound wave vibrates the piezoelectric in RX, producing a voltage we can
measure. So distance -> voltage: that's a sensor!](https://drive.google.com/file/d/1jSZVVKARKFN39BQTz0suq1NZjVuxJXiW/view?usp=drive_link)

Moreover, the voltage fluctuations are centered at 0V, but our ADC can only
sample at 0V+. The XIAO analog pins have a 0V-3.3V range, sample 12 bit values,
and therefore have a step size of approximately 0.806 mV
([source](https://pico.implrust.com/adc/in-rp2350.html)). The scope sonar
testing is noisy, but at 1cm away I see about 1V, open air ~300-400mV, 8cm about
500mV, 4cm about 800mV. 

That was me just playing around, but the transmitter
positions are not exact, fluctuations are noisy, and spikes can be seen when I
move my hand far / away. And perhaps most importantly, this is measuring a
continuous drive signal rather than the short ~8 cycle pulses we'll be sending
with our sonar, which will limit the intensity of the overall wave and thus
lower the voltage. We'll **want to amplify the receiver output**. 

### Op Amps
The [fablab
inventory](https://inventory.fabcloud.io/) lists the
[AD8605](https://www.digikey.com/en/products/detail/analog-devices-inc/AD8605ARTZ-REEL7/654064)
as an op-amp fab labs have available. I couldn't find these in a cursory search
around EDS, but trust that between EDS and CBA these exist somewhere, so I'll
proceed with it for now.{{later Nov 24 | Yep! Turns out CBA had these by the dozen}}

This op amp I choose for its high gain-bandwidth product (GBW). I didn't know
this before, but the gain an op amp can produce is dependent on the frequency of
the signal. DC can be amplified by 1,000,000x, but 1MHz by *much, much less*. So
op amp datasheets report a **bandwidth**. So we can compute the max possible
gain for an oscillatory signal by using 40kHz as the factor. 

The AD8605 reports a bandwidth of 10MHz, meaning $G_\text{max} =
\frac{10\text{MHz}}{40\text{kHz}} = 250$

It's kinda *unknown* what gain I'll really end up needing for ~50cm - 0cm
proximity detection (10cm per level). The noisy scope tests showed ~500mVpp
fluctuations in one setting, then when adding a divider between the two sources
(is that more or less realistic to how the board will be?) it dropped to around
100mVpp fluctuation. 

To plan for this, I'll configure my amplifier to be variable by using a 10k pot.
The fab lab library lists this [10k SMD
pot](https://www.ttelectronics.com/TTElectronics/media/ProductFiles/Trimmers/Datasheets/23.pdf),
so I'll add that to my schematic. 

**Building an amplifier circuit** 
Had to jog my memory from 6.115 here, but here's the circuit for a non-inverting
amplifier:

![Non-inverting amplifier circuit. Gain = 1 + R_f/R_g](non-inverting-amp.png)

If we set $R_g$ as a fixed 10k, then our min gain is 2 if $R_f$ (pot) is
$10,000\Omega$, and saturated to the max of 250 at $0\Omega$. That's too aggressive a range. I
expect **we'll need between 5-50 gain**. So let's make fix these two conditions:
1. Pot = 0: gain = 1
1. Pot = 10,000: gain = 50

$1 + 10000 / R_g = 50 \to R_g \approx 204 \Omega$

That's two 100 Ohm resistors in series. 

So: $R_f = (0, 10\text{k}\Omega)$, $R_g = 100\Omega + 100\Omega$.

Ideally we'd have the output be biased so we can see negative swings, but for
simplicity we're just going to look at the (now fairly large) positive swings.
This should definitely suffice for proximity measurement.

We'll also add something called a "*bleed resistor*" to `IN+`. `IN+` to an op
amp is like the gate of a transistor, which is very high impedance and allows
essentially no current flow. Similarly, our transducer is literally a cap which just
gets charged and sets at some arbitrary charge (an electrode, PZT, electrode sandwich). Therefore, `IN+` has no DC
connection to anything and will just float around depending on the charge on the
cap. We need to give some place for spare charges to **bleed** off to, so that's
what this low current resistor will do. 

All set and all wired up: I'll walk you through the schematic next.

## Schematic

{{group w=1 | Complete schematic. On the left is our XIAO, grid of LEDs
(sheets), and TX transducer. In the middle is a look inside one of the LED row
sheets. On the right is the amplifier logic for the RX transducer}}
![](schematic-left.png)
![](schematic-middle.png)
![](schematic-right.png)
{{end group}}

This turned out to be a more complicated board than I was hoping for. Turns out
sonar isn't as free as I thought it'd be, given I'm the *ultrasound guy*. But at
least we're still in the world of software where modifications could be made
very quickly. 

The circuit is as described in previous sections. I add NCs with `Q` on a lot of the XIAO pins
that are unused. Some pin assignments may be updated as I go to routing, to make
things more convenient. 

**Changes Made To Schematic During Layout**
- Remove D6 row of LEDs — the R + LED stacks were really tall and 5 rows felt
  excessive
- Add a jumper to `IN-` (didn't see a way to route around)
- Add a jumper to `GND` which was isolated around the TX transducer

## Layout
![The ratsnest of components: check back soon!](unrouted-parts.png)

### Correcting R - LED group orientations

Here's some documentation of a hack I was using to arrange the resistor and LED
groups correctly. 

![Starting orientation: arranged vertically, with LED GND (middle left) facing R
net (middle right)](start-group-o.png)

![Rotate -90 degrees to arrange horizontally](rotate-90-deg.png)

![Flip resistors so nets face inward: notice now the ratnest is maximally
tangled](flip-rs.png)

We need a way to unwind the ratsnest. Unlike in the schematic editor, there's no
nice `X` (mirror horizontally) keybind. But the trick to do this is to, after
the flip, reset their orientations to -90. This swaps the components, for some
reason. 

![Swap orientation to 90 degrees, and the components will exchange
themselves](swap-orientation.png)

### Arranging the Rows

Vertically stacked, the rows take a lot of vertical space!

![Rows stacked vertically reach nearly 80mm from XIAO to top](vertical-rows.png)

But I played around with a lot of other *wacky* arrangements (e.g. dividing the
resistors on the side), but the only arrangement that respects the 1:1 mapping
between the resistors and LEDs is the vertical one. No other arrangement seemed
more elegant on a one-sided board.

As a compromise, I reduced our total row count $5\to4$.

### Final Result
Just wired up the remaining components, which required 2 additional jumpers with
the tight pitch of the op amp. And voila:

![Board SVG](proximator9000.svg "rot=-90")

![Board in 3D viewer](3d-board.png)

## Fabrication
Here's where I will disappoint those of you who have stuck with me thus far: I
sadly won't get a chance to fabricate the board this week. **Obviously**, we
designed this board ***to be fabricated***: what's the use in this, otherwise
simple, design if we won't get to employ the powers of the pick & place to have
it built? My dear reader, I share your pain.

Here's the situation that inhibits me from having this board fabricated, today.
That's not to say that I won't return after Thanksgiving break to finish the
job. 

So it goes: the LumenPnP belongs to the CBA shop, a lab which I do not have
access to. Ordinarily, I would just ask someone there to tap me in and work.
Frankly, though, I didn't decide to do an independent project for this week
until yesterday evening. So I tried to coordinate to have some time on the
machine this afternoon, but unfortunately Dimitar — who I asked to help with
both access and usage — had to head home. 

Tomorrow are presentations for this week, and I won't have any PnP filled board
to present. I can certainly still mill the board and try fabricating a copper
mask — to be used at a later date — but there's no pick and place I can use yet. 

It's a shame, because I feel we've been doing a better job of completing
assignments: going the full way with them. **Two halves do not make a whole**,
and this week I will not be whole...

> Note: I added fiducials as alignment markers, which we'll eventually want for
> PnP. KiCad has standard footprints for this, I used `Fiducial_1mm_Mask2mm`,
> and they can be placed arbitrarily since position is saved. We need three
> points for position and rotation, so we only need two fiducials + corner. 

Here's the positions file we'll hand to the LumenPnP next week: [proximator9000-all-pos.csv](ROOT/proximator9000/proximator9000-all-pos.csv).

### Milling
I could still mill the board. 

Since transducers are going to be on the copper side of our board, and I want to
use the cheaper single-sided copper stock, I'll need rivets to bridge the
electrical connection (we can't solder underneath the transducer, but we *can*
solder on the other side of it)

I found these `1mm` inner diameter rivets that fit the transducers. They measure
`1.41mm` outer diameter and `2.25mm` flared mushroom head. So I need the hole size to
be around `0.15mm` larger than the outer diameter, and the pad size around
`0.25mm` larger than the flared head. 

![Editing the layout footprints of the transducers to fit rivets. Prior values
(no rivets, just transducer legs) were 0.83mm hole + 1.6mm
pad](rivet-hole-kicad.png)

Since I have both plated (transducer holes) and non-plated (mounting holes) thru
holes, I checked "PTH and NPTH In A Single File" when exporting drill holes.
This is required since the Bantam PCB mill only accepts one drill file at a time
(and I don't want to run two separate jobs).

I also forgot to set clearance to `0.8mm` on the ground pad, so I updated that
(cutting mill time from 1hr -> 30min, and also fixing some bridges that I would
have had to manually cut).

![Milled board with rivets inserted, ready to have components placed on top](milled-board.jpeg)

## Code
We can still think through the code to start toward making this device
functional. It won't work until we can tune the specific gain and pulse
parameters, but the principle can be here. 

## Enclosure
I want to build a simple case for this that occludes all electronics except the
transducers and LEDs. The board should be screw mounted into it so everything is
rigid. 

I added M3 mounting holes in all corners of my board. These had to be set to
`MountingHole:MountingHole_3.2mm_M3` to avoid the addition of a pad (causing
annular width checks in DRC to fail).

![Swapping the mounting hole footprints from the fablab library one to the KiCad
library version without pads](mounting-hole-footprint.png)

I added these slots in the middle of the board where 3D printed standoffs +
additional screw holes for the top face can be mounted. That way Those standoffs
have a place to rise up. 

![Slot cutouts for enclosure standoffs](slots.png)

The board can easily be exported as a `.STEP` file, which we can open in
Fusion360.

![](board-in-fusion.png)

This was too extensive of a part. I re-export, this time ticking Fuse parts and
Export Only Selected Components.

![](minimal-export-options.png "w=1/2")

I used the design with all the components to do some measuring, such as the
USB-C distance to the edge of the board. That measured at `12.5mm nearest` +
`9mm` extent. 

I also had to determine the size of the LED grid for the top face cutout, so I
used my digital caliper to obtain these dimensions:
| What to What | Distance (mm) |
| ---------------------- | ---------- |
| LED bottom to LED top (vertical) | 48.642 |
| LED left to LED right (horizontal) | 14.50 |
| LED bottom to bottom edge board | 29.957 |
| LED top to top edge board (redundant) | 4.769 |
| LED left to left edge board | 9.765 | 

I added `5.7mm` deep heat set insert holes, which should work for the standard
sizes of `4mm`. I used M3 insert holes to mount the board (`4mm` holes, ~`0.4mm`
smaller than insert size) and M2 holes for the face plate mount (`3mm` holes).

I'm not sure what got over me, but I felt very determined to finish this
enclosure before the night was over. You could call this project a failure
because we didn't get to do the pick in place in time, but as far as software
goes we have finished the job!

![The simple box holding our board I spent over an hour designing](the-box.png)

{{fusion
https://mymit81.autodesk360.com/shares/public/SH3a9e9QT2649a137be28731f826c0906283}}

![The final printed case. Everything is unnecessarily thin (this printed in
under an hour), and the small text was forced to print on the bed directly, which led
to low quality text](printed-case.png)

---

# Final Project Work

## Understanding Theory
A large chunk of my weekend (most of Saturday) was spent better understanding
the theory of my device. 

## Source Board Design
We spent lots of time documenting design decisions for our source board. In
particular, we chose to have the source board powered by USB-C PD, negotiated
with a decoy board up to 20V. We choose to steer and visualize the beam heading
with an all-in-one LCD touchscreen. Finally, we use a buck converter to drop the
20V incoming voltage to a 5V supply that can power the Picos on the module. 

## Small Tests

### Max Voltage to Transducers
The transducers allow up to `80Vpp`, but only for a 2% duty cycle burst. I
wanted to know what continuous drive my week 9 board could deliver, so I drove
25V (50Vpp) across 6 transducers at a constant 233Hz tone for 14 minutes. Power
draw stayed at 50-60mA, about 10mA per transducer. The H-bridge ran warm to hot,
but I could hold a finger on it, and the transducers only got warm. I saw no
further temperature rise through minute 14. Conclusion: 50Vpp is safe to hold
continuously. I haven't tested higher frequencies, which would raise the duty
cycle of the wave.

### Inter-Module Connection Headers and Transducer Spacing
I rely on my modules being connected through an incoming socket + outgoing
header arrangement. In week 9 I never got to test how multiple boards stacked
using this header system (i.e. if they were *really* flush with each other), so
I made a baby board to test this out. This board design can be found [here](https://forge.cba.mit.edu/863.26/hector.astrom/src/branch/main/week-artifacts/final-project/kicad/inter-module-link-test)

{{group w=1 | Attaching two soldered mock modules to measure the gap between
them}}
![](two-soldered-connection-modules)
![](flat-view-headers.jpeg)
{{end group}}

Placing the header and socket right at the edge in my KiCad schematic, we still
see a substantial gap between the boards. The fault with this gap becomes
apparent when we attach the transducers, which now reveal a seam in their
otherwise dense arrangement.

![Placing connectors on the edge left a seam between
transducers](transducer-seam.jpeg)

The brute force solution of snipping the headers helped a little, but revealed
substantial socket overhang despite placing the socket at ostensibly the edge of
the board in KiCad. That's because I actually *didn't* place it at the edge in
KiCad, nor was I so particular about the positioning when soldering. Those two
sources of error compounded into some irreducible separation. 

{{group w=1 | Even snipping the headers didn't totally fix the problem due to
remaining socket overhang, introduced by sloppy KiCad placement and careless
soldering}}
![](snipped-headers.jpeg)
![](socket-overhang.jpeg)
![](kicad-socket-overhang.png)
{{end group}}

With calipers, I measured the extra space of the headers to be about `1.43mm`. 
![Extra length of sockets at 1.43mm](socket-extra-length.png)
In my final module design, I'll inset the headers by this amount and ensure
proper placement of my connectors both in KiCad and while soldering. 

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

# Artifacts

{{downloads}}
[PROXIMATOR9000 KiCad (folder)](https://forge.cba.mit.edu/863.26/hector.astrom/src/branch/main/week-artifacts/week-11/proximator9000)
[proximator9000-all-pos.csv (pick and place positions)](https://forge.cba.mit.edu/863.26/hector.astrom/src/branch/main/week-artifacts/week-11/proximator9000/proximator9000-all-pos.csv)
[Neil's charlieplexed board (folder)](https://forge.cba.mit.edu/863.26/hector.astrom/src/branch/main/week-artifacts/week-11/neil)
[inter-module-link-test KiCad (folder)](https://forge.cba.mit.edu/863.26/hector.astrom/src/branch/main/week-artifacts/final-project/kicad/inter-module-link-test)
[transmitter-board KiCad (folder)](https://forge.cba.mit.edu/863.26/hector.astrom/src/branch/main/week-artifacts/final-project/kicad/transmitter-board)
[baby-board-tests scripts (folder)](https://forge.cba.mit.edu/863.26/hector.astrom/src/branch/main/week-artifacts/final-project/code/baby-board-tests)
[interference simulation notebook](https://forge.cba.mit.edu/863.26/hector.astrom/src/branch/main/week-artifacts/final-project/code/simulation/interference.ipynb)
{{end downloads}}
