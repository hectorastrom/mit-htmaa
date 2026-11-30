---
title: Week 12
post-created: 2026-11-30
post-updated: 2026-11-30
source: 
---
{{hide}}
![Description of final result](final-result)
{{end hide}}

The goal of this week was to design a *new* user interface to one of our input/output
devices. In addition, which will also be folded into part of the final project
work period, we are asked to design and build a wired/wireless network. 

{{hide}}
### Peer highlights
This section is meant to highlight some of the projects from this week that
other students in the class made that I found to be *astonishing*. 

1. 

## Learnings
{{end hide}}

---

# Planning
I could think of countless possible user interfaces we could build for this
week. Probably the most helpful one, which will also pair with my development of
the source board, would be a user interface to direct the beam. I've already
talked about how I would do this at length in the [source
board](final-project/source-board.md) page, settling on an LCD touchscreen as
the interface to steer in the X and Z axis.

Making our priority this week the development of this interface will also allow
us to work on the overall PCB for the source board, including power management.

Networking comes naturally with this source board as well, as we need to
design our bespoke communication protocol using the `SYNC` and `CMD` signals.
The generation of these signals is an art in signal processing for our parametric
speaker; while the interpretation of these is a low-latency, low-level
programming exercise on the module Picos. 

Other user interfaces I could think of being useful to program would be one to
directly send the audio, to upload and configure what audio should be there, and
to do the steering or phase shifting of a module directly with some Pico program
that we can run using commands from some HTML web server or other nice rendered
application. These would go directly onto the Pico, which will allow us to debug
using our week 9 board instead of waiting for the final project module to arrive
or to produce the source board itself. 

**Weighing between these options**
The downside with building stuff for the source board, like the LCD touchscreen
interface, is that I don't actually have a final module yet. Actually, I could
definitely use my week 9 board as a final module since it uses the same
microcontroller — so this isn't a true downside.

The downside with building a direct, nice web interface to my week 9 board
is that the source board is something I still need to make for my final project,
so it's intelligent to double-dip. 

Seems like the best option here is to work on the source board hardware
interface and, if time permits, to have that drive the outputs of the week 9 board.
---

# Creating the Source Board
## Design Overview
To reiterate, the source board uses a [touchscreen](#touchscreens) to steer XZ,
a [USB-C PD trigger](#sourcing-power) to power our boards, and an ESP32-S3 as
the microcontroller brains. To read about why, visit [the final project page](final-project/source-board.md)
describing it.  

I want to make PCB design for this as quick as possible to focus my effort on
the coding and integration fo the user interface. 

All the parts I'm using are non-standard this week. The USB-C PD trigger and
buck boost off
Amazon (only information they give you is to sell you the thing) and a
touchscreen that I can't find the datasheet for. 

The touchscreen that Anthony
had on hand was this `2.4" TFT SPI 240X320 V1.3`. 

![](touchscreen.png)

Here's the [closest
datasheet](https://www.lcdwiki.com/2.4inch_SPI_Module_ILI9341_SKU:MSP2402) I
could find for this device. It's called the LCDWiki MSP2402. I'm *pretty* sure
this is right, but you can never be certain when it's just a part found lying
around the lab. Sadly, I didn't find any footprint for this I could use in
KiCad, so I'll have to make all my footprints from scratch.

The part came with this
[schematic](https://www.lcdwiki.com/res/MSP2402/MSP2401_Size.pdf) on dimensions
which I gave to Claude to try and build a footprint out of. I've manually made
other footprints — for our transducers and jumpers — so I wanted to see if
Claude could automate this process.

And at first pass, Claude did a **remarkably good job**. It took the document
with the dimensions, created an SVG first with those dimensions, writes a Python
script to write to a file using open source KiCad library formats, and exports
them as downloadable symbol and footprint. 

{{group w=1 | Claude generated symbol and footprint for the MSP2402}}
![](msp2402-symbol.png)
![](msp2402-footprint.png)
{{end group}}

I don't yet know if this is *accurate*, but it looks right. To test accuracy, I
will print this (and other unique footprints) on a piece of 1:1 paper and
observing how the parts align. The other thing I will do now is use the Place >
Dimension tool (can also use CMD + Shift + M, but those are only temporary
measurements) in KiCad to measure critical dimensions that I can compare with
calipers to the real thing. The most critical dimensions are:
1. The header pitch
1. The gap from left headers to right holes

{{group w=1 | Verifying Claude's footprint with calipers. The pin to hole dim
matches to 0.05in (error in where my calipers can sit and how accurately I
eyeballed the KiCad center of pins) and the header pitch is exactly 2.54. It did
a great job!}}
![](pin-to-hole-dim.png)
![](kicad-dims.png)
{{end group}}

Since it did such a good job on this first module, I asked it to do the same for
the buck and USB-C PD trigger. I provided it images from the Amazon listing or
reviews that showed overall dimensions of the module, and asked it to produce
the symbol and footprint. 

{{group w=1/2 | Photos I gave Claude of buck and trigger to make footprints
with}}
![](buck-dims.png)
![](pd-dims.png)
{{end group}}

In the process of doing this, it actually makes figures like this to infer
dimensions of pads from a couple known ones:

![Claude uses plots + a couple known dimensions to infer pad sizes on buck and
USB-C trigger](claude-dimension-inference.png)

I am so impressed right now...

And look at the final result:
![Generated footprints for buck and trigger](buck-and-trigger-footprints.png)

So happy this footprint generation took <1hr instead of the 2+ it would have
taken to do by hand. And most of that time was just verifying the outputs of
Claude for myself (*we're building our trust*). 





---

# Part 2

--- 

# Other work
## Website improvements

## Final project updates

---

# Artifacts