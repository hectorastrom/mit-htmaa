---
title: Final Project - Sound Laser Planning
post-created: 2026-09-26
post-updated: 2026-11-03
---
# Overview

![Example of what one 19-unit ultrasonic phased array might look like](10mm-19-hexagon)

## Description
For my HTMAA final project, I will be building a "sound laser," capable
of tracking individuals and directing a beam of sound to only one person out of
two separated by <1m. There are two main parts to this project:

1. Steerable acoustic phase array
2. 3D tracking system

![7-wide hexagonal bundle: each will contain a ultrasonic transmitter to make up
the phased array](hexagonal-pattern)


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
1. **Week 10** (wildcard week, molding/casting): 
1. **Week 11** (mechanical, machine design): group project side quest
1. **Week 12** (networking, communications): syncing multiple modular units
1. **Week 13** (system integration)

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
Ordered the parts!

![Order with the transmitters](transmitter-order.png "w=1/4")

I found these transmitters on
[Alibaba](https://www.alibaba.com/product-detail/40KHZ-25khz-16mm-12mm-10mm-Ultrasonic_1601126592898.html).
I selected them for their low price, small size, and decent bandwidth.

![Transmitter data sheet](D40P10-datasheet "fit" "w=1/4")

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

---
# Demo Ideas
- Mosquito buzzing ear-to-ear
- Long distance
- Reflections
- [Cymatics](https://en.wikipedia.org/wiki/Cymatics): Baby powder to see sound waves midair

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
