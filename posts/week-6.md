---
title: Week 6
post-created: 2026-10-18
post-updated: 2026-10-18
source: https://academy.cba.mit.edu/classes/electronics_production/index.html
---
{{hide}}
![Description of final result](final-result)
{{end hide}}

# Overview
The goal of this week was to fabricate the PCBs we designed [last
week](week-5.md). For us, that was a linear phased array using four `16mm` 40kHz
speakers, each being powered by a motor driver for high voltage.  

{{hide}}
### Peer highlights
This section is meant to highlight some of the projects from this week that
other students in the class made that I found to be *astonishing*. 

1. 

## Learnings

## Remaining todo

{{end hide}}
---

# Planning
I'm largely locked in to the work I did last week with respect to the function
and design of the board. However, a few critical changes needed to be made to
the PCB layout before starting fabrication. 

## Anthony Design Review
*"Measure twice, cut once."* 

Before milling my board, I figured it would be wise
to have Anthony, the EECS section TA, give feedback on my PCB layout. The
feedback was largely positive. One change to the board, and two notes for when I
fabricate this:

### Board changes
One problem Anthony cautioned was the difficulty of inserting the USB-C cable,
which powers the XIAO, into the middle of the board. The thickness of the cable
against the height of the XIAO will likely make insertion into the XIAO
difficult, given that it's current centered on the board. That's why you always
see XIAOs facing out on a board, so it's easy to plug into. 

![The bottom of the board would block the USB-C port](usb-c)

Two solutions:
1. Shave the cable so it's thinner (not preferred)
2. Add an edge cut to make a slot where that cable will insert

I far prefer option 2, and it's absolutely possible given nothing is occupying
that region beneath the XIAO currently (aside from one extra resistor, an
artifact of needing 1 fewer jumpers than the # of synced sheets in my
schematic).     

To do this, I used the line tool in `Edge.Cuts` layer to draw a custom shape
leaving the region below the XIAO empty. I added `2mm` filets around the corners
and a `0.5mm` chamfer at the cut corner. The board measures `80mm` on the long
edges. 

![Leaving space for the XIAO USB-C plug](custom-cut)

### Fabrication tips
A couple other important notes from the design review:
1. The `TB67` motor drivers have a ground pad (for heat dissipation) beneath the
   ICs, so that will require solder paste + heat gun
1. The ultrasonic transmitters have an aluminum case, which will conduct and
   short the traces beneath if not properly insulated
    1. Either add Kapton beneath, or just solder them slightly offset from the
       board

## Learning the Mill
The other part of preparation was the machine shop training on the PCB mill.

{{dropdown Notes from the machine shop training}}
**In KiCad**
- Plot to gerber files
- Front copper and edge cuts; paste and silkscreen doesn’t matter 
- Generate drill files as well

**Using the mill**
- Power button on back
- Home it first
- Separate gerber files for top, bottom, holes, etc 
- If 1/32 doesn’t show display the traces as red (meaning "can't cut") it’s
  fine, and preferred, to use it for the whole job
- Otherwise, will use multiple tools if needed on parts where you need
- Endmill names listed on computer label
    - There are only two tools: 1/32 and 1/64
- Board is super capable of double sided board; but 2 side takes longer so prefer 1
- Center at 3,3 instead of 0,0 for tolerance
- Use double sided tape on the entirety of back without overlap, and make sure tape doesn't
  spill over
- Optional clear nail polish when you're DONE 
- Red crosshair is where bit is above plate

**Change the endmill**
- Small wrench shaft, big wrench nut
- Apply side pressure on endmill as you unscrew so it doesn’t fall when unscrewed
- Push wrench hands together to loosen
- Hold shaft stable and twist to screw/unscrew
- Pre-hardcoded thickness of material Cu-FR1-Cu+tape board
- Tool swapping done manually in two stages, and must be leveled between each one 
- Turn off when machine not in use (sound)
- Hole size recommendations matched to two rivet sizes in stock

**Finishing touches**
- Use loading button to move tray to front
- Vacuum dust board
- Use spackle knife to deburr and just smack dust off against table

**Electronics**
- Electronics at the back
- Microcontrollers in blue unlabeled drawer in electronics room 
{{end dropdown}}

---

# Milling the PCB
I started by generating my `.gbr` files for the top `F.Cu` and `Edge.Cuts`
layers and `.drl` files for the surrounding holes. 

![Exporting to Gerber](exporting-gbr)

I prepped the board with tape, then uploaded the files to the Bantam software.

{{group w=1/2 | Preparation. I had three files for the milling software for
the traces, holes, and edge outline.}}
![](prep-tape)
![](bantam-files)
{{end group}}

Upon uploading the files, we check what we can do with the larger `1/32in`
endmill first. The more we can do with this bit, the faster the mill will
overall be.

![1/32, which requires a min separation of 0.8mm in KiCad, could not mill
anything but our edge cuts](too-wide-bit)

Given that we sized our constraints for `0.4mm` trace separation, the `1/32in`
endmill wasn't useful for anything except the outline. 

Changing the bit, we see that all the traces can be milled
![Millable traces (grey=good) on the 1/64in endmill](cut-path-setup)

I got the job started, which was estimated to take `1h20m` -- pretty long!

While the job was going, I went to [collect my
components](#collecting-the-components). 

After completing the main traces, we swapped to the `1/32in` endmill to finish
cutting out the edge. Before doing that, though, because the cuts looked pretty
shallow I did a quick continuity test to see that `PWR` pads were not connected
to the main `GND` pad, and that copper islands from the in-fill were connected
to nothing. All seemed good with the multimeter, so I continued. 

![Board before cutting the edge outline (used 1/64in
endmill)](intermediate-board)

The outline was cut out within 10 minutes.

![Board mill complete, with components to be soldered](board-cut-complete)

**I just realized something terrible**. Looking at this now, the holes didn't
get drilled through! We successfully outlined all the traces, but holes for
through hole components like the header pins and transmitters failed to cut.
I'll have to redo this...

> Next day...

The cause of this error was the use of the `-NPTH.drl` file instead of the
`-PTH.drl`. Yesterday, I milled the board using the NPTH, which failed to cut
out the drill holes. NPTH are for holes without copper on the sides (like drill
holes), while PTH are for holes with copper around (like my vias). Confusingly,
neither the vias nor the drill holes were cut. When selecting the `-PTH.drl`
file, it looks like both will be cut. Perhaps I mis-specified my drill hole in
software. 

{{group w=1/2 | Left: holes with NPTH selected. Middle: holes
with PTH selected. Right: select the PTH file!}}
![](holes-npth)
![](holes-pth)
![](use-pth)
{{end group}}

Two things I could have done, that wouldn't have involved re-milling the whole
board
1. Noticed this before I take the board out of the mill, and just select the
   correct `.drl` file to cut only the holes with the board still aligned
2. Manually drilled the holes using a small drill bit

Since we're too far past 1., I took the opportunity to learn 2. 

Anthony showed me to a baby drill press EDS carries, capable of easily and
simply drilling out the M3 and `1.5mm` pin holes

{{group | Baby drill press, with all the holes manually done on the failed board}}
![](baby-drill-press)
![](holes-manually-drilled)
{{end group}}

With the re-done mill job complete, I now have two copies of the same board.

![Board on the left is the original, with hand-drilled holes. Board on the right
is much cleaner, using the correct `.drl` file to properly drill the holes using
the mill](side-by-side)


## PCB Post-Processing
Following the mill, we deburr by dragging the spackle knife over the surface of
the board. Finally, we knock the board a few times against a table to remove the
dust. Care must now be taken to verify the electrical connections. 


---

# Attaching the Components

## Collecting the Components
While the PCB was being milled, I took the chance to find all the components
from the lab that I'd be soldering. 

In KiCad Schematic Editor, we can export the required components to a CSV using
*Tools > Bulk Edit Symbol Fields*. This yielded the following parts list, which
I gathered from around the lab.

{{group w=1 | Parts list from KiCad and their physical instantiations. Some
errors to note in this photo: I'm missing the ultrasonic transmitters (they're
at home) and I could only find the RP2350
instead of the intended RP2040 (a
more capable board, actually)}}
![](parts-list-csv)
![](annotated-parts)
{{end group}}

The XIAO RP2350 that I grabbed seems to share the same pinout as the RP2040,
with a more powerful RP2350 microprocessor. 

{{group w=1 | RP2040 vs. RP2350 pinout}}
![](XIAO_RP2040_front_pinout)
![](XIAO_RP2350_front_pinout)
{{end group}}

**It makes sense to swap to the RP2350 from the RP2040.**
In our KiCad schematic, we use `D0-D7` to control the speakers with differential
pairs, and the `3V3` pin for motor driver reference voltage. While the physical
location of these pins is unchanged between the two boards, the software
reference to `D3` changes from `GPIO29` on the RP2040 to `GPIO5` on the RP2350.
This is a software change to software I haven't written yet, so it shouldn't be
a problem. The Arduino package we'll use to program also automatically remaps
references to the `D` pins, so we won't have to think about this. 

## 3D Viewer
To make soldering easier, I wanted to prepare my KiCad 3D Viewer first, which
started blank with just the traces. One-by-one I linked each footprint in the
Footprint Editor to
whatever 3D model I could find in the fab library we downloaded last week. I then
used *Tool > Update Footprints from Library* in the layout editor to sync all
the 3D models to the footprints. 

![Resistor footprints added for 1206 resistors](R1206-3d-models.png)

Most parts had models, but I used the `Seeed_XIAO-nRF52840_Sense.step` for
the `XIAO RP2350` footprint, and the
`MotorDriver_HalfBridge_Texas-DRV8251ADDAR.step` model for the
[TB67](https://www.digikey.com/en/products/detail/toshiba-semiconductor-and-storage/TB67H451AFNG-EL/16572546)
drivers, which share the same 8-pin HSOIC package with an exposed thermal pad
beneath. I found this [TCT40
transmitter](https://grabcad.com/library/ultrasonic-speaker-tct40-16t-1/files)
model on GrabCad as well!

![All components with models](3d-model.png)

> NOTE: I'm still using the RP2040 footprint, which later turns out to be a
> fatal flaw. I knew the pins on the two were the same, but the pins on the
> underside were NOT. Thus, I later had to desolder and insulate the back of the
> XIAO RP2350 to prevent these underside pins (particularly 3V3) from shorting. 

## A Day of Soldering
From 1PM - 6PM I just soldered. Soldered and soldered. I tried all kinds of
solder: the iron, heat gun, and thermal paste. I enjoyed using the thermal paste
the most, but recognize the importance of the iron as well. I almost entirely
stared down the barrel of a microscope, inspecting bridges and fine copper hairs
in my traces.

![The tools of the trade: a multimeter, soldering iron, solder, tweezers, microscope,
solder wick, and KiCad](workflow)

First thing I did was inspect the board under the microscope. The board came out
clean, though I did drag the tweezers through each trace to remove frayed copper
string, just to be sure. I probed all over the board with the multimeter to
ensure GND was shared where I expected.

Next, I soldered on some of my R1206 jumpers. This was challenging, and was done
by "wetting" one pad of the R1206 beforehand, then grabbing them with tweezers
and laying them on the wetted pad such that one side would fasten. Then, the
other side could *"easily"* be attached.

You can see I had problems with even this.

![R1206 jumper, shorting the trace it was meant to jump across! I had to
painstakingly remove this resistor to inspect beneath it, which I did by melting
one side, shifting it, then using mechanical strain to break the other side. The
leftover solder I cleaned up by melting the solder (at which point the intermetallic bonds
reformed between the solder and copper) and scraping with
tweezers](R1206-short)

These first set of resistors I all attached one-by-one by hand. I got better at
it, though I'm far from "hearing the music" with the iron. 

![Most of my R1206's hand-soldered on](several-hand-soldered-jumpers.jpeg)

It's at this point I thought I should attach the XIAO, to get it looking like a
*real* circuit board. However, this was definitely done prematurely. I had
immense difficulty both with the soldering of, and later **removal** of, the XIAO to my
board. The 0.4mm trace width and marginally larger pad size was a nice
design choice for *[week 5 Hector](week-5.md)* that *week 6 Hector* did not
appreciate.

I did all the pins around the XIAO by hand, anchoring one corner first. 

![Accidentally bridged two pins of the XIAO, which I cleaned up with wick later
on. Believe it or not, these two pins are electrically isolated!](bad-xiao-solder.jpeg "w=1/2")

Once everything was said-and-done, Fan (TA) asked the innocent question "Oh, I
see you used the RP2040 footprint in KiCad but have soldered on the RP2350. Are
you sure the undersides are the same?" This was a disastrous realization... 

![RP-2040 (KiCad) underside vs. RP2350 underside. Note that the RP2350 has a 3V3
pin on the back, which -- without any modifications to my PCB -- would connect
to the GND plate beneath the XIAO and short my 3V3 H-bridge
reference.](rp-2350-back)

Desoldering the XIAO was a process. With 14 pins soldered, we needed to
uniformly heat both sides. Fan and I played around with this for a while,
finding that `180C` on the hotplate and `330C` on the heat gun was a successful
configuration. The process of heating broke everything off the XIAO long
before the XIAO actually fell off my board. As a result, I got to see the internals of the
XIAO RP2350, which was also pretty cool!

{{group w=1/2 | Desoldering the XIAO RP2350 from my board caused the USB-C port,
label, and packaging to break off, revealing the MCU inside!}}
![](desolder-xiao)
![](rp2350-internals)
{{end group}}

Finally! Got it off, with lots of solder residue left on the board. I should be
able to solder on top of it, though.

To prevent this catastrophe from happening again, I added a couple layers of
Kapton (heat resistant insulant) to the underside RP2350. The only thing we had
in the KiCad layout for this was a trace to GND, which is already covered with a
perimeter pin. I *should* cut out a little hole for the GND, but it's not
strictly necessary.

![Kapton on the XIAO underside](kapton-below-xiao "w=1/2")

It was at this point that I figured I ought to take a break from hand-soldering
and attach my H-bridges. These have a heat-dissipation GND pad at the center,
which **require** solder paste to attach (since you can't solder beneath). So
it's time to move to solder paste!

![TB67H451FNG motor driver with solder paste around it](solder-paste)

This was a joy to apply. Once you put it under heat, you watch the greyish
solder paste transform into shiny solder that shrinks around the pins and copper
traces. It's not fool-proof (as we'll see later), but it's a lot faster and
easier for components with small, or many, pins. 

After seeing it work for one H-bridge, I figured I could repeat this for the
remaining components.

![Solder paste to attach remaining components: H-bridges, caps, and more
jumpers](mega-solder-paste)

This looks good! But this processes' high *speed* directly correlates with its high *error rate*,
since multiple sources of error are introduced simultaneously without the regular
multimeter probing in-between.

So what errors did accumulate? 

Most pins were ostensibly well-isolated, aside from one short I saw at the top
H-bridge. Since there is solder paste beneath that could bridge everything
together, I saw no option but to remove the H-bridge and try again. This was a
messy process, since wick is *not as good as I hoped* at cleaning up solder.

![Shorted h-bridge removed with a heat gun, leaving lots of
residue](h-bridge-removed)

I reattached this by:
1. Wicking the pins so they're slightly lower profile
2. Adding small dabs of fresh solder paste to each pin
3. Solder one pin so it's stable
4. Use the heat gun to melt the pins back on

This *should* have worked, but pin 7 (GND) and pin 6 (resistor
input) **remained shorted**. So I'll have to retry. 

This was the progress I could make today (Monday). There are still some major
outstanding issues:
1. 3V3 is shorted to GND throughout the board. Unclear what the source of this
   is
2. Pin 6 and Pin 7 of top h-bridge are shorted
3. XIAO and transmitters remain unsoldered

--- 

# Testing the Board

--- 

# Other work
## Website improvements

## Final project updates

---

---

# Artifacts