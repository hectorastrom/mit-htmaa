---
title: Week 2 - Laser Cutting
post-created: 2026-09-16
post-updated: 2026-09-20
---

Week 2: [(1)](https://academy.cba.mit.edu/classes/project_management/index.html), [(2)](https://academy.cba.mit.edu/classes/computer_cutting/index.html)

# Overview

# Planning

## Laser Cutter

Inspired by the castle shown in lecture, I wanted to build something with
snappable components. I also wanted something pretty, or with some cool
structure. The ideas I had left were

1. [Swedish log cabin](https://en.wikipedia.org/wiki/Lower_Swedish_Cabin)
2. Mini cardboard sail boat
3. Artwork split into puzzle pieces for his roommates' doors

One constraint for these designs is that it should be made of **cardboard**,
accounting for the kerf of the beam/blade.

## Log Cabin Design

![A Swedish Log Cabin](log_cabin.jpeg)

### Sketches

TODO: Insert images of log cabin dimensions, CAD

First I sketched out the design on paper.

### CAD

Following Alfonso's [puzzle-making
tutorial](https://www.youtube.com/watch?v=tYXRD0z2omE), I began by extruding a
rectangle forming the overall shape of the house.

I focused on keeping all dimensions of the cabin — namely `length`, `width`,
`height`, `thickness`, `roof_slope`, `roof_angle`, and `kerf` — entirely
parametric. That way I can revisit this design and start again later. `kerf` was
found
[experimentally](https://docs.google.com/spreadsheets/d/1uxNzOrX9DovzRW4d9qUCys2yD4NYQKLavowXuafdq2M/edit?gid=0#gid=0)
by some other students in EECS.

On each face of the rectangle, I offset inward
by `thickness-kerf` (cumulatively `offset`) and extruded inward by `offset`.

Edit: *realize this doesn't work, since we're not cutting the inside of the
offset applied inwardly on each shape, we're cutting on the outside and using
the offset as a guideline for how big to make the snap-fit connections. So
moving forward I'll just offset by thickness on the sketches, and have redefined
length to `6in-2*kerf` and similarly for the other dimensions.*

![Cube with front panel complete](box-with-face.png)

--For a good blend of assembly ease and structral integrity I opted for [chamfer
joints](https://academy.cba.mit.edu/classes/computer_cutting/joints.png)
wherever possible. This decision was made after playing around with a couple
small pieces with press-fit, chamfer or snap-fit joints, and finding chamfer
strong enough and easiest to use.--

While I was originally planning on using chamfer joints, I found for these large
pieces that finger joints were the easiest to design in CAD.

Before we complete the whole thing, let's practice laser cutting!

![Walls of cabin complete!](cabin-walls.png)

There were a couple options to add a roof, which I discussed with Liam in EDS.
One benefit of using cardboard, which I'm leaning into, is its light weight and
adherance to glue. So rather than complicate the fastening mechanism of the roof
to the house, I plan to simply glue together the top halves of the roof to the
triangle supports, and keep that as a detachable component. 

One interesting detail was carving out space for the chimney from the roof.
Since the chimney was a later component, I couldn't edit the roof sketch by
projecting the image of the chimney. Instead, I used the `Combine > Cut`
operation on the components to carve out the part the chimney intersected the
roof.

![Carving out the chimeny](chimney.png)

Note that I also played around with chamfered finger mounts for the chimney.
Those were tricky to visualize since for the second chamfer you needed a chamfer
applied to the extruded component itself, along the extrusion axis (of length
thickness) since that's what would mesh against the other chamfer. Instead of
worrying about that, I had half the faces chamfered and half just press-fit, in
some much simpler, hybrid design. Cardboard is quite plyable, afterall, and I
don't worry about pushing the pieces together. 

I also cut out little slots near the base of the chimney for light to shine
through. 

To turn the wall components into objects we can laser cut, we'll use the
`arrange` tool, demonstrated in recitation. 

![Using the arrange tool.](arrange.png)

The arrange tool lets us flatten our components onto a plane. We access it in
the "Manufacturing" mode of Fusion, after building a "Manufacturing model" of
our house. 


# Laser Cutting Cabin
## Settings and Setup
Got some tips from fellow students in EDS. Power 100%, speed 14% seemed to work
well for others. Importing DXF from Fusion -> Inkscape should work fine to
preserve dimensions, just remember to change the stroke to hairline, color to
red, and corners to be sharp instead of blunted/chamfered. Then level, and
print!

## Result

## Assembly
The joints I opted for -- fingers, with no offset for kerf (I realize now!)
failed to form any structural rigidity. For this first iteration, I had to rely
heavily on the glue gun (*my old friend*) to put the parts together. 

To improve the joints in the future, I'd expand them by kerf on the extrusions,
knowing that that amount will be cut out by the cutter so the slots are tight.
Using chamfer would have improved ease of assembly, but not rigidity: so those
wouldn't help. Something like a snap-fit *would*, but those are complex.

# Vinyl Cutter
I used the vinyl cutter to pimp out my apartment more. I've been meaning to add
a sign to my door that says "DUNGEON," as I self-elected myself to take the room
with *no windows* (at a handsomely reduced rate). So to prepare incoming guests
to the drab feel that my room projects, I built this sign.

![Dungeon sign file](dungeon.png)

We used the [modsproject](https://modsproject.org) software for the Roland
GX/GS-24 Relative to turn out png (created in Illustrator) into a path for the
knife to trace. 

# Bonus: Socky!

This weekend I also participated in HackMIT 2026, collaborating with my brother
and two friends to design Socky: a living sock puppet, designed for personalized
education in elementary schools.

![Socky!](socky.png "w=1/2")
