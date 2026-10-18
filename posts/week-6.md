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
    1. Either add kapton beneath, or just solder them slightly offset from the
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

{{group "w=1/2" | Preparation. I had three files for the milling software for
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

## PCB Post-Processing
Deburring, dusting, checking traces.

---

# Attaching the Components

## Collecting the Components
While the PCB was being milled, I took the chance to find all the components
from the lab that I'd be soldering. 

In KiCad Schematic Editor, we can export the required components to a CSV using
*Tools > Bulk Edit Symbol Fields*. This yielded the following parts list, which
I gathered from around the lab.

{{group w=1 | Parts list from KiCad and their physical instantiations. Some
errors to note in this photo: I'm missing the ultrasonic transmitters (they're at home), the capacitors are
1uF instead of the 0.1uF I intended to grab, and I could only find the RP2350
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

In our KiCad schematic, we use `D0-D7` to control the speakers with differential
pairs, and the `3V3` pin for motor driver reference voltage. These pins
TODO: is this a problem?

--- 

# Testing the Board

--- 

# Other work
## Website improvements

## Final project updates

---

---

# Artifacts