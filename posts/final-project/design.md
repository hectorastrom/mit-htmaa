---
title: Final Project - Physical Design
post-created: 2026-10-19
post-updated: 2026-11-03
---
> See the [project map](final-project/index.md#map) to see how it all comes together.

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

---
[Back to final project home](final-project/index.md)
