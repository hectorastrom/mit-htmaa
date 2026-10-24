---
title: Week 7
post-created: 2026-10-23
post-updated: 2026-10-23
source: 
---
{{hide}}
![Description of final result](final-result)
{{end hide}}

# Overview
The goal of this week was to...

{{hide}}
### Peer highlights
This section is meant to highlight some of the projects from this week that
other students in the class made that I found to be *astonishing*. 

1. 
{{end hide}}

## Learnings

## Remaining todo

---

# Planning
## Constraints
- 2D milling
- [OSB](https://en.wikipedia.org/wiki/Oriented_strand_board)
- 1 or 2 `4' x 4' x 7/16"` sheets available
- 2 endmills:
    - `3/8"` 2-flute flat endmill (12,000 RPM, 120 in/min, full depth)
    - `1/4"` 2-flute flat endmill (12,000 RPM, 100 in/min, `0.25"` cut depth)
**Suggestions** (from Anthony)
- Keep features `>1in`
- Dogbone parts ([plugin](https://ekinssolutions.com/product/nifty-dogbones-f360/))



## Brainstorming
### Inspiration
I ended up spending a lot of time on this brainstorming. I have little
experience with large machining and wood-working, and my CAD skills are peaking
in this class. So rationally, I should limit the scope of this project to
something simple. Unfortunately, I can't shake the feeling that I'm thinking too
small after looking at prior year works. These are often dynamic and combine cool
movements or joints, or have intricate design. 

Ideas:
- Michaelangeo statue
  ([CAD](https://sketchfab.com/3d-models/david-statue-michelangelo-3d-print-8de0c271551c4ad3ad4fb14373e25f84))
- Marble bust
  ([CAD](https://sketchfab.com/3d-models/marble-bust-543f15fd467b4d0ca28d2e40a0ba0ad1))
- Statues passing through each other ([Ali and Nino](https://en.wikipedia.org/wiki/Ali_and_Nino_(sculpture)))
- Rainbow Brachiosaurus
  ([CAD](https://sketchfab.com/3d-models/brachiosaurus-altithorax-c987f8cbfb7a4657af49eaa0998addec))

Prior year inspiration:
- [Strandbeest-esque
  thing](https://fab.cba.mit.edu/classes/863.24/people/AlexStewart/week10/week10.html)
- [Ryan's Coffee Table](https://fab.cba.mit.edu/classes/863.25/people/RyanHoffman/week6.html)
- [Rocking
  chair](https://fab.cba.mit.edu/classes/863.24/people/YutianHe/1106.html)
- [Tetris](https://fab.cba.mit.edu/classes/863.24/people/JdDHagood/post/week10/)
- [Simple
  table](https://fab.cba.mit.edu/classes/863.24/people/ChiunLee/week10.html)
- [Strange opening
  machine](https://fab.cba.mit.edu/classes/863.24/people/BrianHuang/week09.html)
- [Spice
  cabinet](https://fab.cba.mit.edu/classes/863.24/people/NinaMasuelli/week10.html)
  (good use of dogbone slots)
- [Criss-cross anywhere](https://fab.cba.mit.edu/classes/863.24/people/AhzinNam/Project10/index.html)

The best use of my effort is probably in making something I'll actually use. As
it turns out, my new(-ish) apartment *could* use a coffee table in the main
living space. So that's what I went with.

{{collage | Coffee table inspiration}}
![I like the slot in the middle here](tbl-1.png)
![Rounded legs are nice](tbl-2.png)
![Many supports with a hidden interior I think would work well!](tbl-3.png)
![Longer table breadth than legs is satisfying](tbl-4.png)
![Round supports](tbl-5.png)
![Well, this would be easy!](tbl-6.png)
![Multiple levels!](tbl-7.png)
![amorphous shape](tbl-8.png)
![Sleek; you think OSB got that?](tbl-9.png)
![Simple, tractable, reminds me of 3](image.png)
{{end collage}}

### Sketches
![Multiple levels, with many dog-bone slotted (slightly inset) around the
table](levels-sketch.png)

I made more sketches to play around, but this type of design seemed
pareto-optimal on the variables of tractability and aesthetics.

---

# Design
I've decided I want to build a coffee table with an amorphous (I like to say
"*amoeba-like*") surface, a dense packing of vertical supports beneath, and a
mirrored lowered for extra storage. A small opening in the supports gives
access to this lower level. The lower level keeps a separate set of short legs
to hold the entire contraption up. These short legs are double-layered, and
inset so the table looks like it's floating.

This design is most similar to this table from above:
![Design from above, most similar to what I want to build](tbl-3)

## Table slots
After drawing a spine and extruding it to make the top face, I needed a way to figure out how to
make evenly spaced slots, inset from the perimeter, forming the top layer
of support inserts. To do this, I extruded a cut feature from the top face using
a rectangle drawn along an inset sketch of the spline. 

![Inset sketch](inset-spline-sketch.png)

We can then repeat this *feature* (not body, since it's a cut) along the inset
spline using the **Pattern on Path** feature, configured to match the path
direction orientation and to be evenly spaced using "Extent".
![Repeating the slot cuts along the interior perimeter of the top
face](pattern-on-path.png)

I'm sure some course 2's could do the right calculations for this, but I can
only make educated guesses. The tabletop is around `700in^2` surface area, at
`7/16"` OSB. The OSB has a density of `37-44lbs/ft^3`, so the tabletop itself is
around `7lbs`. Just supporting this would be trivial, but it'd be best to design
for something that can ideally support up to one person's weight, so around
`200lb`. The two places I could see this failing are (1) in the buckling of each
`7/16"` leg and (2) by the sag of the tabletop in the center.

**(1):** To compute the buckling load, I stumbled upon Euler's (*this guy again*)
buckling formula for a slender column

$$P_{c r} = \frac{\pi^{2} E I}{\left(\right. K L \left.\right)^{2}}$$

$I$ is the moment of inertia, so for a slender column $I = wt^3 / 12$. 

$$P_{c r} = \frac{\pi^{2} E wt^3}{12 \left(\right.K L \left.\right)^{2}}$$

{{dropdown Variable reference}}
- $P_{cr}$: critical buckling load, the compressive force at which the column suddenly bows sideways.
- $E$: Young's modulus, the material's stiffness (is about $1.4 \times 10^6$ psi
  for pine, commonly used in OSB).
- $I$: second moment of area of the cross-section, which measures how well its shape resists bending.
- $w$: width of the cross-section, the long dimension.
- $t$: thickness of the cross-section, the thin dimension. It is cubed because bending stiffness scales with depth cubed.
- $L$: actual unsupported length of the column.
- $K$: effective length factor, set by the end conditions. 
  - Pinned-pinned: $K = 1$
  - Fixed-pinned: $K \approx 0.7$
  - Fixed-fixed: $K = 0.5$ — this is our situation
  - Fixed-free (cantilever): $K = 2$
{{end dropdown}}

Our material ($E$), thickness ($t$), and effective length factor ($K$) are all
fixed. We can only vary $w$ and $L$ to optimize our design for most load.
$$P_{c r} = \frac{E wt^3}{\left(\right.K L \left.\right)^{2}}$$

An aesthetic choice for $w$ is `w=2in`, while I want this table to be around `L=3ft`
tall. Under these values, $P_{cr}=595\texttt{lbs}$, which is well above the
desired max load of `200lbs`. So with just a single leg, this compression
problem would be *basically* solved, as far as I can tell. So for leg count,
I'll optimize for aesthetics and ease of construction. 

{{group w=1/2 | Comparing aesthetics of different support counts. From left to
right: 10, 15, 20}}
![](10-supports.png)
![](15-supports.png)
![](20-supports.png)
{{end group}}

While 15 looks the best, I know each additional support will only bring me more
pain. I've decided my compromise will be 15 supports, with three suppressed to
provide an opening to the lower level of the table.

![](12-supports.png)

**(2):** Sag in center

Short answer: let's just hope nobody sits in the center. There are stress
formulas for
[plates](https://eng.libretexts.org/Bookshelves/Mechanical_Engineering/Structural_Mechanics_,
(Wierzbicki)/03%3A_Development_of_Constitutive_Equations_of_Continuum%2C_Beams_and_Plates/3.07%3A_Stress_Formula_for_Plates),
but intuitively we can see that a `~20in` gap across the center between supports
on a `7/16"` OSB isn't going to tolerate heavy strain. Knowing, however, that
our beams our sound, we can simply add a center spine support, which should be
sufficient to compensate. I didn't want to write out the equations for this one,
as I think there are too many assumptions at play with our *creative* shape for
it to be very meaningful.

![Adding one support in the center to protect from sag](center-support.png "w=1/2")

### Slot rounding
Another important consideration when CNCing is that the endmill cannot make sharp
corners in all directions. Rounding of right angles automatically happens at all
inside corners of a part, when a turn is surrounded by material on both sides.
These are rounded to the radius of the endmill (e.g. `0.125in` for a `0.25in`
endmill). 

![When CNCing, the endmill naturally leaves rounded corners at 90 degree angles
cut into a sheet](90-deg.png)

There are two solutions to this problem:
1. Intentionally rounding edges of the part that *slots in*
2. Adding dogbones
   ([tutorial](https://www.youtube.com/watch?v=fj4lZdQKQ4w&t=38s))

While dogbones have been recommended for this week, there's no way to make them
invisible when the slot interface is facing up toward the tabletop. 


---

# Milling

--- 

# Other work
## Website improvements

## Final project updates

---

---

# Artifacts
