---
title: Week 9 - Output Devices
post-created: 2026-10-05
post-updated: 2026-10-05
source: https://academy.cba.mit.edu/classes/output_devices/index.html
---
# Overview

![Playing a little tune through the properties of non-linear acoustics](https://drive.google.com/file/d/1J3COkij2fkRj281uvxbTjRwjHFHnqR6Y/view?usp=drive_link)

The goal of this week was to build a device with a microcontroller that drives
some output device. I used this week to make direct progress toward my final
project. First I ideate ideas for an improved phased array board. Next I design a
simpler 2-layer version that I can produce this week. Finally, I fabricate, assemble, and
test the board. 

{{group w=1 | Front and back of finished board}}
![](front-soldered.jpeg)
![](back-soldered.jpeg)
{{end group}}

{{hide}}
### Peer highlights
This section is meant to highlight some of the projects from this week that
other students in the class made that I found to be *astonishing*. 

1. 
{{end hide}}

## Learnings
1. Check "Unconnected Items" in the PCB editor for missing connections
1. Two layer boards are not hard! And much easier to design
1. Leaded solder works so much better than unleaded (it's worth it)
1. Pico W's are programmed in a mix of Python and assembly (for the PIOs)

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
1. 3x 2x5 (30-pin) pin female header to the transmitter board (20 drive signals on GP0–19 + (VREF/5V, GND)+ (VM, GND))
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
1. 3x 2x5 (30-pin) male header to the control board (20 drive signals + (VREF/5V, GND) + (VM, GND))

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

### Headers and Sockets
I had to think a lot about connectors for this design. These are weirdly
confusing to me, even though they really just break into:
1. SMD or THT
1. Male (header) or female (socket)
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


## Later: Is This Better?
It's been a day since I came up with this design and wrote about it *at length*,
but at this point I'm wondering what it even buys me. I just made the module
interlocking diagrams, where I drew the driving logic as simply being beneath
all the transmitters. That way, horizontal extent builds right, and vertical
extend (rows) build up. **There's nothing stopping us from using that space
beneath the transmitters**. So then I wonder: why can't I just put the Pico's
there and be done with it? 

And more and more this turns out to be really valid. I thought I was being *so*
clever with my z-layered design, but aside from board space (we are limited to
`70mm x 100mm` stock) there's *no advantage* to this multi-level design with a
single row (which is what I'll do this week). And with these new sober eyes, it feels like a lot more work to correctly align the two
separate KiCad boards vertical headers, make standoffs, and solder all the
headers. It's much easier if the mill can handle all my wiring with traces.

The Pico is `51mm x 21mm`. Each row of transducers (interlaced) is `18.66mm`
tall. So at three rows and a pico, that's `21mm + 3*18.66mm = 77mm` tall.
Horizontally, though, the Pico still needs to fit. At 5 transducers, we'd have a
`50mm` board extend, with a `51mm` Pico (god damn that extra mm). We'll still
need inter-module headers, but those *could* go below the Pico at 16mm in
length. With no gaps for traces, that's `93mm` vertically, which is about the
max extent you could hope to mill safely in a `100mm` stock. So 3 rows is really
pushing it, and traces would almost certainly bring us over the edge. 

That being said, with one row that I'll test this week, it's a **no-brainer** to
put this all onto one board. **The dual design may return for my final project,
but for this week I will be combining the control and transmitter boards into
one.**

So much for that master plan...

---

# PCB Design
In spite of everything I wrote above about the two separated boards, I will be
building a flattened module for this week which contains **both the control and
transmit boards**. That means that this board will contain the Pico + module
syncing pins, and the transmitters + drivers all-in-one. 

To make this board faster to build, I will be limiting the transducer count to a
single row of 6 (2 half-rows of 3). 

## KiCad Tips
I collect my tips here while I work, so I can refer back.
**Schematic Editor**
1. "`" to highlight all items in a net

**PCB Editor**
1. `K` to toggle partially transparent "Sketch Tracks"
1. Use custom grids for accurate placement, moving Grid Origin accordingly
1. Change net appearance in right panel by layers > Nets and toggle "All" visible
1. `L` locks something (don't accidentally do this! It highlights pink)
1. Shift click shape 1, shape 2, then right click > Shape Modification >
   Subtract Polygons lets us easily cutout a USB-C port from an larger frame
1. Edit > Set Track and Via Properties > Select > Set to net class / custom rule
   values lets us bulk resync our via (or trace) dimensions to netclass defaults
1. `F` to "attempt auto route" — good for drawing straight line traces or first
   pass for single traces

## Schematic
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

Finally, I'll make one pin a square so we can be consistent about the 
orientation of the transducers (which are polarized). 

Tada!

![Completed footprint for the D40P10 transducers](d40p10-footprint.png)

### Power Protection
Building for the future, I want to enable our modules to be powered by an
external 24V. That external 24V will get buck converted to 5V, so that the Pico
can be powered by the battery alone (no USB / computer required). That said, we
must protect both the power conversion logic (buck) and USB power (my Mac) from
backflow current in the event that both are plugged in (which is a feature I
want available). To do so, we make use of Schottky diodes, like
[these](https://www.digikey.com/en/products/detail/comchip-technology/CDBM1100-G/2021250).
These are diodes with low forward voltage drop (faithful to incoming voltage)
and fast switching time (which doesn't matter here, but is characteristic of
Schottkys). 

I add a single Schottky at the socket input of external 5V. There's another
Schottky internal to the Pico W from VBUS (USB power source) to VSYS. The Pico W
then uses whatever's at VSYS to power its 3V3 signals, which is the actual
voltage we use for VREF for each H-bridge. To reiterate: 5V is not used
anywhere, but is convenient to externally power the Pico W with because that's
what USB uses. Here's what I wrote on my schematic to explain this wiring:

> ~5.0V comes into socket from external buck, and we protect backflow into it with
> a Schottky diode. That then becomes our V_sys, which can power our Pico alone.
> If we had USB plugged in, then V_bus is ~5.0V, which Pico has internally
> wired to V_sys with another diode that prevents V_sys from flowing back to V_bus
> (in the case that V_sys was externally powered), protecting our USB.
> Either way, V_sys sits at ~4.7V (5.0V minus one Schottky drop).

### Transducer + Driver Sheet
Following my week 5 design, I separated the speaker and driver into its own
sheet, which all remain synced if I want to add more modules. These are simple
and I don't expect to change this for the final project, except to add more
speakers for a single H-bridge signal (more rows).

![Sheet for a single transmitter. Note that I later wire the PAD to GND to help
with layout](transmitter-sheet.png)

### Complete Schematic
The final schematic feels very similar to my week 5 board, with a swap of the
MCU breakout board from XIAO -> Pico W, and the addition of the inter-module
headers which supply high power. 
![Completed schematic](complete-schematic.png)

## Layout
### Testing Transmitter Packing
Before laying everything out, I wanted to check how well we can thread between
these transducers with the H-bridges. Unfortunately the H-bridges are too big to
go between transducers (they measure `6mm` in height and `8mm` in length), but
we can still thread the traces up and "under" the transmitters since **the
transmitters are on the other side of the board**

![Separation of H-bridge zone and transmitter zone](transmitter-packing-test.png)

### Design Rules
I'm reusing the design rules from week 8, which define generous clearances to
make milling fast. If I can't get it done with these design rules (setting
`0.8mm` clearance whereever possible) then I'll decrease clearance padding.

![Copying design rules from last week, with generous clearance](import-design-reules.png)

Okay haha, immediately I couldn't wire to my H-bridges from the Pico. So I had
to lower clearance from `0.8mm` trace-to-trace to `0.4mm`. This is still totally
fine to mill, it's just going to take a little longer. Where I can still get
massive savings over my week 6 attempt is by setting ground pour clearance to
`0.8mm` so that room between traces and ground pour can be cut with a `1/32"`
endmill (failing to do this adds *so* much time!)

### H-bridge pattern
Really struggling to see how I can repeatedly do this H-bridge wiring, given
that I need GND, IN1 and IN2 on one side, as well as 3V3. A 1206 jumper can only
span 2 traces, so I'd need at least 2 jumpers to get across... The challenge is
that 3V3 will appear on the same side of the H-bridge each time, and I can't
string it through the H-bridge. It's actually *really* hard to describe what the
problem is, so I figure I'll just get back to trying to fix it. I'll know what I mean.
![This 3V3 jumper can't span three traces](3v3-jumper.png)

One thing I wasn't utilizing was the pad under the H-bridge (heat sink) as GND.
Updating the schematic so that the PAD is used as GND let's us thread GND the
whole way through. That'll help me a ton because I now don't need the third GND
trace alongside IN1 and IN2 each time I hook up to an H-bridge from the Pico W.
We can just have a string of GND between all the H-bridges which I then connect
to a single source GND later at the end of the pattern.

![Making use of the PAD as GND](gnd-pad.png)

### Packing the Cans
I defined a custom grid of `(x,y) = (5mm, 8.6603mm)` which matches the spacing
of interlaced `10mm` cans. I used Place > Grid Origin to put the grid origin at
the center of the first can that I placed. Then I could just drag cans so they
were *just* touching at one point, which is the tightest configuration we can
do. All the other grid shapes left some overlap, so this custom grid was
necessary.

In doing this I also realized I somehow made the can footprint diameter `8mm`
instead of `10mm` (actually: `9.9mm` diameter with a `10mm` courtyard), so I
corrected that. 

![Perfectly packed cans on a custom grid](packed-cans.png)

### Can Routing Attempt 1
After laying out all the cans, here's one way I thought to route them. 

{{group w=1 | Partially complete routing. Big problem: no VM power!}}
![](partial-routing-v1.png)
![](zoom-in-can-route.png)
{{end group}}

With the use of 6 jumpers (1 per can) we've got 3V3 to all of them. But *we're
still missing VM power!* 

I see a clear way to do it, just by adding 6 more jumpers — but I dread
soldering these jumpers so I'm *tryinnng* to think through something better. 

![VM net is colored in blue, which I need to connect](vm-net.png)

I gave the VM net a blue appearance, which makes this oversight obvious.
However, I think I can still thread traces between most of these transducers and
make it happen. We won't get out of this without at least a few jumpers, though. 

...

Well, here it is...

![VM wired, with four additional jumpers](vm-done.png)

Four jumpers were used, added floating in the schematic.

![Adding four jumpers for V ](four-jumpers.png "w=1/2")

This routing seems almost abominable. And I *really* want to spend the time to
improve it and clean it up. But I think more important is making a board and
soldering some stuff on it. 

I'm concerned that we *can* get this done, but that it will not scale as nicely
as I thought it would. Leaves a lot of room for error. 

### Major Problems
![A layout I thought would work, however messy it looked](broken-layout.png)

I thought I was done — uh oh...

![Clearance violations everywhere!](drc-errors.png)

I jumped 2 `0.4mm` traces all over the place, **completely ignoring** what I
found out four weeks ago.

![A younger, smarter me](r1206-jumper-warning.png)

This feels like it puts be back to the drawing board, literally. 

## Going Double Sided
Fan (TA) recommended that instead of trying to do this all with jumpers, that I
try to make a double sided board. My hate for jumpers far outweighs my fear of a
more complicated design, so I was eager to try.

I created a copy of my board, deleted all jumpers, and got to routing with vias.
Routing with vias is a pleasure compared to 1D design. It's TBD how annoying the
rivets will be to hammer in and solder, but at the moment I'm very pro-2D. 

![Double-sided version, using vias everywhere I used a jumper](2d-module-cropped.svg)

I'll be using `0.6mm` internal diameter rivets available in EDS. For this, Fan
recommended a `36mil` hole. I made a generously sized `1.6mm` via so that the
annular width (width of the copper that we can solder to) was large. Here are my
updated design rules and defaults:
{{group w=1 | Via design rules and defaults}}
![](via-constraints.png)
![](via-defaults.png)
{{end group}}

I had some DRC complaints about clearance between vias and traces, as well as
ground fill (which is set to a `0.8mm` clearance) not being able to fully fill
in some pads of the Pico W. I fixed the via clearnaces, and largely ignored the
ground fill complaints (though I was able to fix most of them by adding
additional traces).

--- 

# Fabrication
## Milling
This time we were milling a two-sided board. First, Jesse found some double
sided Cu-Fr1-Cu boards that we can use as stock. Fan and I then mounted the
mounting bracket helps us do alignment for two-sided boards. The Bantam Tools
GUI has an option to probe this bracket, dragging a flat `1/8"` endmill
(literally an endmill inserted upside down) to make lateral contact with many
parts of this bracket. 

It complained a couple times that the bracket was an unknown size, but on the
third retry it worked.

I uploaded all four of my files:
1. F.Cu
2. B.Cu (NEW!)
3. PTH.drl
4. Edge.Cuts

Remember to always load the `1/64"` endmill first, since that's what the mill
will want to use. Otherwise we'd be cutting out the outline which would dislodge
our board and lead to worse cuts. So just save time by loading this first (this
is a real note to self). 

I deselected the Outline for the F.Cu cuts, since we only need to cut that once
and we want to cut it when the board is finished. Holes and traces remain,
though we'll deselect holes for the second layer. 

{{group w=1/2 | Front and back of the board}}
![](mill-front.png)
![](mill-back.png)
{{end group}}

### Result

{{group w=1/2 | Milled front and back. Notice the via hole misalignment relative
to their pads on the back side.}}
![](board-front.jpeg)
![](board-back.jpeg)
{{end group}}

The top of the board was relatively rough, as it seems my `1/32"` was a bit
worn. I was initially worried that it'd be such a pain to clean up, and was
considering redoing it all together, but I figured I'd proceed anyway. This
seems to have been the right choice.

![](rough-top.jpeg)

One **mistake** I made in milling this two sided board was aligning *both* sides
to the bottom left of the bracket. The software expects us to flip the stock
such that the back side aligns with the bottom right bracket. Thankfully, the
difference between the left and right bracket and the length of the board is
small enough that my rivets were still successful (just barely didn't spill over
to the trace next to it). 

Cleanup was relatively simple: deburr, sever a few extra traces with tweezers,
and run everything once over in a microscope. 

### Rivets
New to this board are the use of rivets, which form the copper bridge in our via
to connect the top and bottom layers. Rivets are "mushroomed" on one side to
stay in place, and we manually mushroom the other side to lock it in place
between the two faces of the board. 

These were extremely simple to use:
1. Insert into hole with the pre-mushroomed side on the whatever side you think
   needs better tolerance (my back, since my via holes were misaligned)
1. Flip the board, ensuring the rivet doesn't fall out
1. Use a hammer and two metal rods to mushroom the other side of the via
1. Later: solder the via on both sides (fine if solder goes in the hole) to
   complete the electrical connection

![One rivet inserted into a via (top)](one-via.jpeg)

You can bang these out in one go by putting all the rivets in place, flipping,
then hammering them one-after-another. 

I accidentally inserted a rivet into a pin hole for one of my transducers. I was
able to remove this by cutting one side of the mushroom with an ultrasonic
knife, then using tweezers to pop it out. 

![Removing a misplaced rivet](removing-rivet.jpeg)

## Soldering
### Board Overview!
{{group w=1 | Board front and back in KiCad}}
![](3d-model-1.png)
[](3d-model-2.png)
{{end group}}

Here are all the parts I'll need collected:
![Unsoldered components](parts.jpeg)

### Solder Paste
I've decided that the best way to build a board like this, with my many
H-bridges, is solder paste. This was something I learned quickly in week 6 when
I tried soldering everything by hand. So let's get to it!

{{group w=1 | Solder paste applied for my H-bridges; all H-bridges complete!}}
![](solder-paste-h-bridge.jpeg)
![](h-bridges-done.jpeg)
{{end group}}

The main parts paste was useful for are the H-bridges (narrow pin pitch), and caps
(small, easy to push around with iron). The rest of the components I
hand-soldered. 

> While I was doing the transducers, I thought for a moment that, because this was
> a double-sided board, I could be clever and have the transducers face the same
> side as the rest of the logic (wouldn't that be nice! it's all in one place). That is, because the double-sided board exposed
> copper pads on the back, I could solder to that instead!
> 
> Problem is, those pads on the back are just floating. They aren't connected to
> the H-bridge OUTs driving them, so soldering these fails to complete the
> electrical circuit. Here's a photo of me unsoldering one transducer I
> accidentally did this for.

![Removing a transducer I soldered right-side-up](unsolder-tx.jpeg "w=1/2")

Here are the finished results (sans headers, which I did later, and Schottky,
which this version doesn't need)
{{group w=1 | Front and backs soldered}}
![](front-soldered.jpeg)
![](back-soldered.jpeg)
{{end group}}

---

# Coding

Pico W's are programmed in MicroPython. We can also use C++, but Python is the
simplest to set up and the simplest to program, as I have much more experience
in Python than C. 

We prep the Pico by uploading the MicroPython `.uf2` firmware ([link](https://micropython.org/download/RPI_PICO_W/)) to the mounted
disk that the Pico shows up as. Then, we can use the [MicroPico
extension](https://marketplace.visualstudio.com/items?itemName=paulober.pico-w-go)
to flash py programs in one step. I also used `mpremote` which is a cli tool to
do the same thing.

The Pico thus far has been a much more enjoyable experience to program than the XIAOs.

Claude stubbed a program to generate a 40kHz wave along two GPIOs: 0 and 1 which
drive the first transducer. It works by running a 2-cycle assembly routine on a
PIO that simply toggles the values of each pin differentially. This produces a
differential pair of 40kHz signals. To ensure that a complete period happens
at a frequency of 40kHz, we change the clock of the PIO to 2x40kHz, so both
instructions can be run within the 1/40kHz window.

**Abbreviated code**
```python
import rp2
from machine import Pin
import time

FREQ = 40_000      # Hz
ON_MS = 10000
OFF_MS = 1000
BLINK_MS = 100     # LED toggle interval while on

# decorator to compile function body into PIO assembly code
@rp2.asm_pio(set_init=(rp2.PIO.OUT_LOW,) * 2)  # GP0..GP1
def diff_square():
    # Each Python method gets assembled into one assembly instruction
    wrap_target()
    set(pins, 0b01)  # GP0 high; GP1 low
    set(pins, 0b10)  # GP0 low;  GP1 high
    wrap()

# Initialize new state machine 0 (0-7 available), have it run the diff_square
# routine, and since it's two instructinos we run at a 2*40KHz clock. Pin root
# reference (for the set commands) is 0, so LSB is pin 0
sm = rp2.StateMachine(0, diff_square, freq=2 * FREQ, set_base=Pin(0))
led = Pin("LED", Pin.OUT)

try:
    print("Starting 10s/1s ON/OFF square wave")
    while True:
        # ON: 40 kHz differential
        sm.active(1) # SM runs in parallel to CPU code
        t0 = time.ticks_ms()

        # OFF: all pins low
        stop_sm()
        time.sleep_ms(OFF_MS)
except KeyboardInterrupt:
    stop_sm()
    led.off()
```

Using 12V was nerve-wracking, and I find it especially dumb that we placed VM
right next to GND on the socket, making it quite easy to short with my electrode
tips when I was probing around them (yes, I did this). 

NOTE: multimeter will say PWR_VM and GND are shorted for 1/2 second, just
because there's a 100uF bulk cap that gets charged up in that period. After that
it will report no short, which is what we want.

Somehow I left VM to the first transducer (GP0 and GP1) unconnected? And KiCad
didn't even complain? 

![I forgot to connect PWR_VM to the VM pin on the first
H-bridge](vm-unconnected.png)

Oh never mind: it definitely did:
![KiCad throws an Unconnected Items error in a separate tab in the
DRC](vm-error.png)

To much habitual ignoring of errors, like thermal relief connections from the
ground pour being partially incomplete. But this one mattered!

Okay: so that's one transducer down. We can totally solder some magnet wire to
hack this together, but for now I just want to see something work, so I'll move
to trying GP2 and GP3 to control transducer 2.

```python
# Increasing count to four pins
@rp2.asm_pio(set_init=(rp2.PIO.OUT_LOW,) * 4)  # GP0..GP3
def diff_square():
    wrap_target()
    set(pins, 0b0101)  # GP0, GP2 high; GP1, GP3 low
    set(pins, 0b1010)  # GP0, GP2 low;  GP1, GP3 high
    wrap()
```

And it worked!! Hallelujah: the first functioning circuit I've built this class. 

I quickly made the repair to the circuit board by bridging the VM connection,
and that now made the first transducer work as well.

![Bridging the missing VM trace with a piece of wire](vm-bridge.png)

I made a slight modification to the script to drive all six speakers at once. To
test that we were actually getting signal out of these transducer I:
1. Probed their pins with the scope, both at the IN1, IN2 and OUT1, OUT2
1. Could hear it on my AirPods (the noise cancellation is sensitive to high
   ultrasound!)
1. Hooked a receiver transducer from the same brand to the scope to watch the
   signal intensity change as I steered the beam toward it

!["Hearing" in ultrasound using a 40kHz receiver hooked up to a scope](https://drive.google.com/file/d/1g2urjAWqYSadkTrbkjl5zP7WZHs9nHAJ/view?usp=drive_link)

And for a final test, I wanted to see if this principle of non-linear acoustics
(which I'm basing my whole project upon) really held up. While I intend to
properly write this code myself, Claude is a helpful sanity-checker that can often
one-shot little experiments like this. So I had Claude write a version of our
program to send variable pulse widths over the same 40kHz signal, inducing
braking in our H-bridge (from HI-HI IN1-IN2 pairs) that results in an AM signal
(since the duty cycle of a pulse wave is the digital approximation to an analog
amplitude).

And the result was quite astonishing:

![Playing a little tune through the properties of non-linear acoustics](https://drive.google.com/file/d/1J3COkij2fkRj281uvxbTjRwjHFHnqR6Y/view?usp=drive_link)

I'm so pleased with this result. The sound was clear (it sounds distorted on
video due to mic sensitivity to ultrasound, but in person it's very clean), but
it wasn't very directed. It was certainly more directed than a traditional
speaker, but a far cry from a "sound laser". This directivity will come from
more scaling (from 6 elements to 90-120!).

This week I design and fabricated a functional board, code that works, and a
live demonstration of my projects most vital component (sound from ultrasound). I'm excited to scale
this all up, understand and design the physics, and write the phase steering and
AM code myself for my final project. Onward!

---

# Other work

## Final project updates
- Final board design thought out, will probably be double sided

---

# Artifacts

{{downloads}}
[flattened-module KiCad (folder)](https://forge.cba.mit.edu/863.26/hector.astrom/src/branch/main/week-artifacts/week-9/flattened-module)
[2d-module KiCad (folder)](https://forge.cba.mit.edu/863.26/hector.astrom/src/branch/main/week-artifacts/week-9/2d-module)
[tx-board KiCad (folder)](https://forge.cba.mit.edu/863.26/hector.astrom/src/branch/main/week-artifacts/week-9/tx-board)
[2d-module fabrication cuts (folder)](https://forge.cba.mit.edu/863.26/hector.astrom/src/branch/main/week-artifacts/week-9/cuts/2d-module)
[wave-test scripts (folder)](https://forge.cba.mit.edu/863.26/hector.astrom/src/branch/main/week-artifacts/week-9/wave-test)
[10mm-can.step](https://forge.cba.mit.edu/863.26/hector.astrom/src/branch/main/week-artifacts/week-9/10mm-can.step)
{{end downloads}}
