---
title: Final Project - Physical Design
post-created: 2026-10-19
post-updated: 2026-12-18
---
> Lost? See the [root](final-project/index.md) page for an overview of how everything fits together.

# Design
This page concerns the physical design of the phased array. In particular, I'll
document the design and creation of the enclosure, and comment on the overall UX
choices involved. 

![The overall enclosure fastens modules to a tilting base, with four angle
settings for tilt (10°, 20°, 30°, 42°). On the back the source board is mounted
for control on the other side.](big-picture.png)

# Enclosure Overview
The boards themselves are designed with incredibly densely packed phased array
channels. We select the densest possible arrangement, achieving a 5mm horizontal
pitch against the 4.3mm ideal at 40kHz. 

The enclosure, like the modules, should be modular, enabling neighboring modules
to connect without interfering with the sound beam. That means two modules must
print "edge" enclosures, while the remaining modules become "center" enclosures
without sidewalls. 

The enclosure is basically just a negative of the source board + modules. It
must include:
1. An opening for the transducers
1. Protective walls around all other areas
1. Mounting holes lifted to each corner of the module boards
1. Display (source board) mounted centrally on the opposite face of the
   enclosure
1. An adjustable kickstand to angle it at different angles

## Measurements
We began by collecting measurements of all the relevant dimensions of our source
board and modules. This was done through a combination of physical calipers
(error-prone, but also less idealized and therefore more realistic) and Fusion
measurements on a `.STEP` export from KiCad. 

The measurements resulted in the following mock module.

{{fusion
https://mymit81.autodesk360.com/shares/public/SH3a9e9QT2649a137be28ce8816ae1c88307?mode=embed}}

## Kickstand
This [universal
kickstand](https://makerworld.com/en/models/2275495-universal-adjustable-kickstand#profileId-2481034)
served as inspiration for the kickstand we'll use for adjustable Y on our array.
It could be placed on any height surface, so we need a way to angle the beam.

To build a kickstand we need two hinge, a beam, and a slotted track with
degrees of adjustment. Think of the design of a sun chair.

![Sun chair with adjustable levels](sun-chair.png)

## Vibe-CAD
Something I've yet to do in this class is *vibe-CAD*, and I feel like now (with
a single day remaining to complete this project) is the best time to try. It'd
be most honest to call this a **crutch**, with secondarily fulfillment of my
curiosity.

We commit early on to a design that combines 2D acrylic cuts (for speed and
because it's pretty) with 3D printed spacers, for more complex geometry: namely
the hinges, slotted tracks, heat-set insert holders, and interior brackets to
connect acrylic pieces at 90 degrees. 

Since I've used them before, I'm comfortable with heat-set inserts as a design
principle. In designing our boards, we added M2 (3 on source board) and M3 (4 on
each module) mounting holes, which we design around for screw holes. 

The design is split across an initial prototype by Claude Sonnet 5.5 ([chat](https://claude.ai/share/e2a61f14-f4c6-4e1f-8faa-62a34065a3e3))with many
refinements and feedback to ChatGPT Astra 6.3 ([chat](https://chatgpt.com/s/cx_6b20747c83c081919e36c4743fdf5b3b)). 

The process was as so:
1. I described the goal of the design and high level vision
1. I provided CAD mocks of my boards with relevant measurements, + additional
   measurements in text (as needed)
1. I inspected the generated design, and provided feedback
1. I asked for test files (for laser kerf + heat-set inserts), produced these,
   and reported back how it went for final measurements
1. I laser cut the provided `.dxf`s and printed the provided `.stl`s. 

The great part of this vibe-CAD process is that these models are so happy to
generate 3D viewers for them. With these, we can view a complete exploded view
of the model. Check it out:

<iframe
  src="../week-artifacts/final-project/cad/array-enclosure/index.html"
  title="Interactive array enclosure"
  loading="lazy"
  style="width:100%;height:600px;border:0">
</iframe>

## Fabrication
### Laser Cutter
Brings me back to [week 1](week-1.md), but this time we're laser cutting out of
acrylic. There was no difference to this process aside from selecting the right
material. I was economic with my material use by grabbing scrap material and
aligning cuts precisely around them. 

![Laser cut components out of .16" black acrylic](laser-cut.png)

### 3D printing
There was around 4 hours of 3D printing to do as well. For this I used PETG,
mainly because it was already loaded into the printers, and it's also **more**
impact resistant and **less** brittle than PLA, which works well for clamps that
have some compliance. 

While the LLMs recommended 40% infill (more durable, going to be better for
inserts), I went with 15% for speed. I have found 15% to be more than durable enough in
all my experience printing. 

## Assembly
In addition to designing everything, ChatGPT provided us with some beautiful
assembly instructions at [ASSEMBLY.md](ROOT/cad/array-enclosure/ASSEMBLY.md)

Here's the brief, but human version.

![Parts after printing and cutting](start-parts.png)

We begin by adding heat set inserts into each of the 3D printed parts. There are
38 total M3 inserts. All I had access to were very short `3mm` inserts, so the
holes are slightly tighter at the top for 3mm with a cavity beneath for molten
plastic to eject into and minimally interfere with the screw that will
eventually pass through.

![All parts with heat set inserts applied](heatset-inserts.png)

Screwing into any part can be firm to begin with, as we push that bit of molten
plastic that has again hardened out from the path of the screw.

![See the bit of molten plastic we have to screw through at the bottom, and a
screw that's already done it at the top](molten-plastic.png)

The first step is to assemble the base, with two hinges and two level stands.
The screws pass through the acrylic and lock against the threads in the inserts. 

![Assembled base](base.png)

I build the back plate of the assembly that holds the modules. This part holds
the source board with a 3D printed part that turns a M3 connection to the M2
connection of the three holes on the source board. I got daring in the design of
the source board by thinking that M2 would be fine to use since it made the
profile of the board significantly smaller, but this added additional difficulty
of not having any inserts available for M2. 

To solve this, we use the threads on the metal M2 screw itself to drill through
the plastic. The holes that we printed were too tight for this, so we use a
`1.60mm` drill bit to tap wider holes for the M2 nuts.

![Tapping the M2 holes](m2-tap.png)

That fixed the problem, so we mounted the board.

![Finished back plate](mounted-source-board.png)

With the back plate complete, we attached the side acrylic panels, and top and
bottom brackets.

Finally, we placed the modules inside. We had to glue small spacers in each
corner so that the modules were level with the front plane of the assembly.
I must have messed up the M3 mounting hole placement in my mock CAD of the
modules, since these holed spacers blocked the path from screw -> bracket. In
any case, a small plastic clamp at the top and bottom held the modules firmly
in place.

![Mounting the modules in the enclosure. They're fastened here by the clamping
force of the top and bottom clamps](modules-in-enclosure.png)

Because I forgot to cut holes at the top bracket for the microUSB connection to
the Picos, I used the ultrasonic knife to cut holes.

![Back of the assembled enclosure](back-enclosure.png)

A day later we revised this assembly by printing brackets with dedicated holes
for the Pico microUSBs, and a wider clamp to more firmly secure the modules. 

![Bracket v2, with holes at the top for the Picos and wider clamp](improved-bracket.png)

# BOM

| Component | Quantity | Price / Unit | Total Price |
|---|---:|---:|---:|
| [Clear cast acrylic, 12 × 24 in, nominal 3/16 in](https://llpierce.com/0-177-3-16-inch-x-12-x-24-cast-acrylic-sheet-clear/) | 1 sheet | $15.19 | $15.19 |
| [PETG filament, 1.75 mm](https://store.tecbears.com/products/tecbears-petg-3d-printing-filament-1-75mm-1kg-spool2-2-lbs) | 190 g | $17.99 / kg | $3.42 |
| [M3 brass heat-set insert, 3 mm long](https://cnckitchenus.store/products/heat-set-insert-m3-x-3-short-version-100-pieces) | 38 | $10.90 / 100 | $4.14 |
| [M3 × 10 mm button-head screw, acrylic panels](https://boltsandnuts.com/products/m3-0-5x10-stainless-a2-70-button-head-socket-cap-screws) | 30 | $0.07 | $2.10 |
| [M3 × 12 mm button-head screw, clamp caps](https://boltsandnuts.com/products/m3-0-5x12-stainless-a2-70-button-head-socket-cap-screws) | 8 | $0.07 | $0.56 |
| [M3 × 20 mm button-head screw, pivots and track locks](https://boltsandnuts.com/products/m3-0-5x20-stainless-a2-70-button-head-socket-cap-screws) | 6 | $0.10 | $0.60 |
| [M3 nylon-insert locknut](https://boltsandnuts.com/products/m3-0-5-a2-70-stainless-steel-nylon-insert-hex-jam-nuts-copy) | 6 | $0.10 | $0.60 |
| [M2 × 6 mm self-tapping screw, controller tray](https://business.walmart.com/ip/100pcs-M2-x-6mm-Stainless-Steel-Pan-Round-Head-Self-Tapping-Screws/685660932) | 3 | $9.99 / 100 | $0.30 |
| **Estimated parts total per enclosure** | | | **$26.91** |

---
# Appendix

## 3D Mocks

### Ultrasonic Transmitter Model
{{group w=1/2 | Ultrasonic transmitter (10mm) dimensions}}
![Ultrasonic transmitter (10mm) dimensions](transmitter-dimensions.png)
![](transmitter-dims-cad.png)
{{end group}}

![Complete transmitter can](transmitter-cad-model.png)


---

# Artifacts

{{downloads}}
[ASSEMBLY.md (array enclosure)](ROOT/cad/array-enclosure/ASSEMBLY.md)
{{end downloads}}

---
[Back to final project home](final-project/index.md)
