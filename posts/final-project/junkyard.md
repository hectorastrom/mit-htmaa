# Currently the junkyard for things I wrote but think would distract

# Module Circuit - Appendix
## Precedents
### Non-phased Array
Precedent from [this video](https://youtu.be/aBdVfUnS-pM?si=PuFrVHyFNDxLE1dQ&t=79)
![Circuit from video. Uses NE555 timer to produce a constant 40kHz square wave,
frequency-modulated by the low-passed audio-in. The L293DNE (4 half-H-bridges)
drives the speaker with high power (12V), while the LM7805 converts 12V -> 5V
for logic parts](pcb-precedent.png)

One viewer commented that 12V was very quiet, and that 24-30V faired much
better. 

### BGA Serial->Parallel Driver
There exist devices, like the [HV583](https://www.microchip.com/en-us/product/hv583), which are design for high-voltage, many
output (up to 128) individual control. This ball-grid-array mounted component is
four 32-bit shift registers, enabling individual output loading for 128 devices.
What a phenomenal device, is what I first thought. I found this device through
[awesome prior work](https://hackaday.io/project/159467-open-source-ultrasonic-phased-array) on a 16x16 ultrasonic phased array. 

![Connecting to the HV583 is non-trivial. It would require custom PCBs to mount,
then careful soldering to pull the outputs from](connecting-to-HV583.png)

To be honest, I didn't know about this device until week 10, at which point I've
already thought about and designed modules that can be linked up to control up
arbitrarily many rows of 10 transducers each. This was my solution to the
problem of individual control of many transducers, and requires 10 H-bridges per
module. But this chip was something I hadn't even considered, and blew my mind
when I saw.

So does that mean we should use it? Well it seems like the answer is, no. Lucy's
work on the [hackaday
page](https://hackaday.io/project/159467-open-source-ultrasonic-phased-array)
showed that thermals were the primary constraint to this part, reaching temps
exceeding 100C when driving 15Vpp to just 32 transducers. Our design now enables
48Vpp for 90+ transducers, with no thermal issues. Our design *does* require far
more components, GPIOs and networking, but that is also part of the fun of this.
That said, finding this prior work opened my eyes to the fact that we have not
yet adequately explored the space of possible chips we could use. Control of
many components at high voltage at high frequencies probably isn't *that*
obscure of a problem, with many solutions out there. I will remain open to them.  

---

# Design - Old Hexagonal Design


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