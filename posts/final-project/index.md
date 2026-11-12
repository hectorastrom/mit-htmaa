---
title: Final Project - Sound Laser Planning
post-created: 2026-09-26
post-updated: 2026-11-12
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
1. **Week 10** (wildcard week, molding/casting): XTool laser, 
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
Ordered 140 transmitters, and 5 receivers!

![Order with the transmitters](transmitter-order.png "w=1/2")

I found these transmitters on
[Alibaba](https://www.alibaba.com/product-detail/40KHZ-25khz-16mm-12mm-10mm-Ultrasonic_1601126592898.html).
I selected them for their low price, small size, and decent bandwidth.

![Transmitter data sheet](D40P10-datasheet "w=1")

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
  
### Week 8
Early development for camera tracking system. By the end we had face tracking
using an ESP-S3 Sense with a camera module. However, the face tracking
happened on the laptop end, using OpenCV with a powerful processor.

I don't think it'll be impossible to do face tracking on the ESP-S3 alone, but
it may be more trouble than it's worth. After all, face tracking is very
imperfect horizontally and depth estimation is done with heuristics, like
inter-eye distance. Thus, relying on the camera to do the steering may not be
effective. 

Another design for beam steering is then perhaps a touch screen, or capacitive
touch pad. Since we can only steer horizontally, and focus in depth, this is a
native 2D interface for our control system. The 3D printed base / housing needs
to support vertical tilt for mechanical leveling to the head plane. Perhaps we
put this on a servo, but a mechanical fixture I'm also happy with.  

![The three axes of steering. By adjusting phase, we have full control of the X
and Z ](steering-axes.png)

We control x (horizontal) steering through a linear phase delay between
consecutive transducers. We control z (depth) focusing through a quadratic
phase shift, which bends a closing arc to the center by starting the exterior
transducers earlier than the interior ones. 

![The two types of steering: horizontal and depth](steering-arrays.png)

For more ideas on UI, see ![this page](ui.md).

### Week 9



---
# Theory

The goal is to build a device capable of steering an acoustic beam toward a
single person that a person standing next to them cannot hear. The content of
that beam should be legible, either emitting some recognizable music or even
spoken words that can be understood. 

## Wave Interference
In order to do this, we need some way to direct sound more precisely, and for
that we'll rely on the principles of **constructive and destructive
interference**. Sound, a mechanical wave propagating through a physical medium,
composes additively. That is, two "pure tones" (waves of a single frequency) of
the same frequency driven at the *same phase* (no start offset) will add together
into a wave of the same frequency but *double* the amplitude: this is called
**constructive interference**. On the other hand,
two matched frequency pure tones offset by $180^\circ$ or $\pi$ radians will 
perfectly cancel each other out into a zero amplitude wave: called **destructive
interference**.

A single speaker typically produces sound in the <20kHz range, emitted radially
out from the source. Put two speakers side-by-side, and their individual waves
will constructively interfere at locations where the time to reach a point is equal for the waves from both
speakers. This creates **nodes** and **anti-nodes**, regions of zero and maximal
power, respectively (read that again: *nodes* are points of zero power, whilst
*anti*-nodes are points of high amplitude, fluctuating with the wave from high to low power).

![Wave interference between two point sources. Red are regions of high power,
blue are regions of low power](wave-interference)

*More amazing visuals of this using water droplets
[here](https://youtu.be/vtPPAnvJS6c?si=yetVAMcas1arcRD0&t=163).*

There are four knobs we can turn to achieve our desired **interference pattern**,
which can be broken into wave properties and emitter geometry:

**Wave properties**

1. Frequency $f$ of each wave
2. Phase $\phi$ of each wave

**Emitter geometry**

1. Relative position of sources
2. Number of sources

More information: [2D wave interference interactive
animation](http://zonalandeducation.com/mstm/physics/waves/interference/twoSource/TwoSourceInterference1.html)

## Phased Arrays

A [phased array](https://en.wikipedia.org/wiki/Phased_array) is the application of this simple principle to its extreme,
arranging highly dense transmitters of EM waves (though all waves work) and carefully offsetting each
wave's phase to direct a beam with extremely high precision. For example, [SpaceX's
Starlink](https://youtu.be/qs2QcycggWU?si=4aYaz2lPTGD15vss)
builds some of the best phased arrays in the world, enabling the Earth dish to
aim at a Satellite whizzing past it at 7.6km/s. 

![Phased array directing a wavefront by controlling the phase of each antenna
source. Notice how the bottom source emits its wave first, followed by the 2nd
to the bottom... all the way to the top](phased-array-animation)

For this project, we'll be building an **acoustic** phased array. This is a
phased array that produces waves in the human audible range of
20Hz-20kHz. An initial idea we might have, then, is to arrange a series of
speakers into a phased grid. This, however, would not work due to something
known as the [diffraction
limit](https://en.wikipedia.org/wiki/Diffraction-limited_system) of our system. 

The wavelength $\lambda$ of a wave is set by its frequency and speed through the
simple relationship $c = f \times \lambda$, where $c$ is speed and $f$ is frequency. Sound
waves travel through the air at `343m/s` at `20°C` (faster at higher temps). At
20kHz, this makes the wave $\lambda = \frac{c}{f} = 0.01715m = 17mm$. This isn't
*terrible*. We could plausibly 

TODO: math

For more intuition on this, I recommend watching [this
video](https://youtu.be/z4uxC7ISd-c?si=4aICyzPVT6IA5nVu&t=145) from `2:25-5:00`.

## Parametric Speakers
But, it turns out, there's a *crazy* solution to this diffraction limit problem.
We know that higher frequency sound creates a tighter beam of focus. Thus, we
might consider raising our source frequency to above 20kHz. But then how will we
hear it? As it turns out, if we raise the power of our wave high enough, air
itself will actually start to *break apart*, distorting our sound to reveal the
amplitude modulated wave beneath.
This is the core principle behind [nonlinear
acoustics](https://en.wikipedia.org/wiki/Nonlinear_acoustics), enabling the
creation of tightly steerable [parametric
speakers](https://en.wikipedia.org/wiki/Parametric_array). 

TODO: what's different about ours?


MORE THINGS TO CLARIFY: 

Why 40kHz transmitters specifically? Why not higher? lower? is there a physics
reason or a practicality reason (e.g. what people make?)

- Human speech ranges from 50-8000Hz

## Circuit for an Ultrasonic Transmitter
### Precedent: non-phased array
Precedent from [this video](https://youtu.be/aBdVfUnS-pM?si=PuFrVHyFNDxLE1dQ&t=79)
![Circuit from video. Uses NE555 timer to produce a constant 40kHz square wave,
frequency-modulated by the low-passed audio-in. The L293DNE (4 half-H-bridges)
drives the speaker with high power (12V), while the LM7805 converts 12V -> 5V
for logic parts](pcb-precedent.png)

One viewer commented that 12V was very quiet, and that 24-30V faired much
better. 

### Phased array
**Parts**
- Ultrasonic transmitters
- H-bridge to drive high voltage
    - One per transmitter
    - Ceramic / transmitter + multiple bulk caps to stabilize voltage changes
- Variable PSU or high power battery pack + boost converter (if we want it portable)
- RP2040 / MCU (RP2040 has advantages of PIO pins for extremely fast square
  waves)
- 74HC595 shift registers (8 channels each) to control multiple transmitters per
  MCU pin

A *transducer* is simply a device that converts one type of energy into another
(e.g. electricity to mechanical vibrations on a piezoelectric). So an ultrasonic
transducer is a general term. What we need for this project are specifically
ultrasonic **transmitters**. 

In order to audio modulate across all 121 elements, we could either
amplitude modulate each input (hard) or modulate a shared VM rail (easy). So the
36V regulator output is driven by the audio envelope. Phase shifting is done per
channel using PIO pins and shift registers. 

---
# Design

## 3D Mock

### Ultrasonic Transmitter Model
{{group w=1/2 | Ultrasonic transmitter (10mm) dimensions}}
![Ultrasonic transmitter (10mm) dimensions](transmitter-dimensions.png)
![](transmitter-dims-cad.png)
{{end group}}

![Complete transmitter can](transmitter-cad-model.png)

### Triangular Lattice
In 2D Cartesian Space, there are three possible [regular
tilings](https://en.wikipedia.org/wiki/Euclidean_tilings_by_convex_regular_polygons#Regular_tilings),
a repeated tiling of one regular face without gaps. 

![The three regular shapes that form regular tilings, sized to the 10mm
transmitter](regular-tiling-shapes.png "fit")

A very efficient way to pack many transducers into a small space is with a
hexagonal bundle. This is highly space efficient and places transmitter point
sources as close as possible to each other, with 3-fold symmetry that balances
transmission lobes. 

TODO: don't really know why hexagons are the best

[Hexagon bundles](https://leancrew.com/all-this/2017/01/hexagonal-bundle-math/) (one hexagon packed with many uniform smaller hexagons) can fit
$3n(n-1)+1$ hexagons, where $n$ is the number of hexagons along the outer edge.
So total counts for some common sizes are:

| $n$ | bundle size |
|---|---|
| 2 | 7 |
| 3 | 19 |
| 4 | 37 |
| 5 | 61 |
| 6 | 91 |
| 7 | 127 |
| 8 | 169 |

For a parametric speaker, bigger is better. We get proportionally more gains at
lower $n$ increases than later ones, since transmitter count grows $\approx n^2$ while spatial resolution grows like ??? (TODO: IS THIS TRUE?)

A reasonable, but still very large, size I could build is 127. This felt
like a strong performing size without too much excess economic or monotonous
burden. 

To design this in Fusion 360, I used this [honeycomb
tutorial](https://www.youtube.com/watch?v=CxAtffOpu34). We use the
`Circumscribed Polygon` tool to leave `10mm` space for our transmitters and
create a hexagonal shell. Then, we use the `Rectangular Pattern` tool, projected
symmetrically out across an orthogonal set of hexagon normals.

![7-wide hexagonal pattern](hexagonal-pattern)

A $9$ symmetric quantity ($4$ hexagons out each direction from center) produces $n=(9-1)/2 + 1$ hexagons along each face. To
reach $n=7$, we thus need $7=(x-1)/2 \to x=15$. The distance must be scaled to
$\texttt{tx\_rad} * (x-1)$, discounting the center hexagon.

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

# Resources
### Inspiration
1. [Blog: Cornell 2012 Phased Array Speaker System](https://people.ece.cornell.edu/land/courses/ece4760/FinalProjects/s2012/tcj26_ecs227/tcj26_ecs227/index.html)
1. [Blog: MidJourney full body scanner](https://www.midjourney.com/medical/blogpost)
1. [Video: Sound laser](https://www.youtube.com/watch?v=Z8Ur3uuD610)

### Technical
1. [Video: Explanation of ultrasonic speaker
   arrays](https://www.youtube.com/watch?v=0NwX8F1YZIc&t=2s) (parametric
   speakers)
1. [Wikipedia: Nonlinear acoustics](https://en.wikipedia.org/wiki/Nonlinear_acoustics)
1. [Wikipedia: Parametric speakers](https://en.wikipedia.org/wiki/Parametric_array)
1. [Wikipedia: Sound from Ultrasound](https://en.wikipedia.org/wiki/Sound_from_ultrasound)
1. [Paper: Open source paper with
   implementation](https://ieeexplore.ieee.org/document/8094247)
    1. [GitHub](https://github.com/asiermarzo/Ultraino)
    1. [Assembly video](https://www.youtube.com/watch?v=h0Mh0bIv9Fk)
1. [Video: Hackaday 30m
   presentation](https://www.youtube.com/watch?v=ytBmoL2wZLw)
1. [Video: DIY audio laser with good explanations](https://www.youtube.com/watch?v=9hD5FPVSsV0&t=22s)
1. [Paper: Practical Guide to Ultrasound Beam
   Forming](https://www.mdpi.com/2076-3417/8/9/1544)
1. [Video: Circuit
   design](https://youtu.be/aBdVfUnS-pM?si=PuFrVHyFNDxLE1dQ&t=79)
1. [Thesis: Pompei parametric speaker work
   (2002)](https://dspace.mit.edu/entities/publication/86e68c9c-9436-4183-84c9-f968cd13b104)


### History
1. [Article: NYT on Dr. Pompei (MIT) revitalizing the parametric speaker](https://www.nytimes.com/2001/05/15/science/an-audio-spotlight-creates-a-personal-wall-of-sound.html)

### Precedents
1. [Blog: Hackaday project attempting
   this](https://hackaday.io/project/159467-open-source-ultrasonic-phased-array) 
1. [Ultrasonic sound gun](https://www.youtube.com/watch?v=TQOabMOMGoE)
All of these use mechanical steering to direct sound, but we want to do this
with phase shifts...

### Tools
1. [Phased array
   visualizer](https://jasondurbin.github.io/PhasedArrayVisualizer/)

### Fun
1. [Linus Tech Tips Commercial Ultrasonic Speaker
   Review](https://www.youtube.com/watch?v=Fbphhg9ArXw)

### Materials
1. D40P10 40kHz, 10mm ultrasonic transducer (BoYuan Tech, Alibaba) = $0.45 * 145
1. [DRV8251ADDAR](https://www.digikey.com/en/products/detail/texas-instruments/DRV8251ADDAR/16182453)
   or
   [TB67H451AFNG](https://www.digikey.com/en/products/detail/toshiba-semiconductor-and-storage/TB67H451AFNG-EL/16572546)
   H-bridge drivers - $1.69 * 61 
1. [XIAO RP2040](https://www.seeedstudio.com/XIAO-RP2040-v1-0-p-5026.html) - $4
   × 1


TODO: more to parse
1. https://www.youtube.com/watch?v=Be5woNXoiBs
1. [hackaday linked above](https://hackaday.io/project/159467-open-source-ultrasonic-phased-array)