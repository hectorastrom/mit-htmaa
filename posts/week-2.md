---
title: Week 2 - Laser Cutting
post-created: 2026-09-16
post-updated: 2026-09-28
source: https://academy.cba.mit.edu/classes/project_management/index.html, https://academy.cba.mit.edu/classes/computer_cutting/index.html
---
![Laser cut Swedish Log Cabin made of cardboard and hot glue](house-demo-2)

# Overview
The purpose of this week was to familiarize us with the laser cutter as a tool
in the shop. This allows us to produce 3D structures out of 2D sheets, using
a variety of joints as the interlocking mechanism to retain structure. For
simplicity, we work entirely with cardboard. 

## Learnings
- Leave space for kerf in joints
- Reference *all* dimensions to core parameters
- Make test pieces *early* before fabricating the whole design

---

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

Here's the kind of design we're going for:
![A Swedish Log Cabin](log_cabin.png)

Cozy, and simple to CAD.

I began by sketching the design on paper
![First pass at the vision I had. No dimensions or consideration to joints yet](hand-sketch.jpg)

Time to CAD!

---
# CAD

I am a novice at CAD, but really enjoy it. The process of learning new tools
peacefully and gradually is a satisfying process, and very easy to see my
growth. I found my brain initially struggled to think in 3D, but it became
better each time I revisted the design.

A house is nothing more than a box, with a couple cutouts, and an angled roof on
top. The chimney we'll worry about later. 

Following Alfonso's [puzzle-making
tutorial](https://www.youtube.com/watch?v=tYXRD0z2omE), I began by extruding a
rectangle forming the overall shape of the house.

I focused on keeping all dimensions of the cabin — namely `length`, `width`,
`height`, `thickness`, `roof_overhang`, `roof_height`, `chimney_height` and `kerf` — entirely
parametric. That way I can revisit this design and start again later.{{later Sep 23 | I
realize that I generally just made features (like windows, finger joints) in
independent dimensions rather than referencing them back to some parameter. This
totally defeats the parametric design I was originally going for, and is a
lesson for future self!}} `kerf` was
determined
[experimentally](https://docs.google.com/spreadsheets/d/1uxNzOrX9DovzRW4d9qUCys2yD4NYQKLavowXuafdq2M/edit?gid=0#gid=0)
by some other students in EECS.

On each face of the rectangle, I offset inward
by `thickness-kerf` (cumulatively `offset`) and extruded inward by `offset`.{{later Sep 23 | This doesn't work, since we're not cutting the inside of the
offset applied inwardly on each shape, we're cutting on the outside and using
the offset as a guideline for how big to make the snap-fit connections. So
moving forward I'll just offset by thickness on the sketches, and have redefined
length to `6in-2*kerf` and similarly for the other dimensions.}}

![Cube with front panel complete](box-with-face)

While I was originally planning on using chamfer joints, finger joints were much
easier for me to conceptualize. These were made by extending a rectangular
pattern of rectangles in a non-precise way, until it looked approximately right.{{later Sep 23 | I failed to account
for kerf in these finger cuts, which made the joints loose. Note to future self!}}

![Walls of cabin complete!](cabin-walls)

There were a couple options to add a roof, which I discussed with Liam in EDS.
One benefit of using cardboard, which I'm leaning into, is its light weight and
adherance to glue. So rather than complicate the fastening mechanism of the roof
to the house, I plan to simply glue together the top halves of the roof to the
triangle supports, and keep that as a detachable component so I can place a
light inside.

One interesting challenge was carving out space for the chimney from the roof.
Since the chimney was a later component, I couldn't edit the roof sketch by
projecting the image of the chimney. Instead, I used the `Combine > Cut`
operation on the components to carve out the part the chimney intersected the
roof.{{later Sep 23 | Once again I should have accounted for kerf here by making the
chimney width `kerf` bigger than I make the chimney, which would have made it
much easier to slot in.}}

![Carving out the chimeny](chimney)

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

![Using the arrange tool.](arrange)

The arrange tool lets us flatten our components onto a plane. We access it in
the "Manufacturing" mode of Fusion, after building a "Manufacturing model" of
our house. 

## Final CAD
Here's the completed CAD model:
{{fusion https://mymit81.autodesk360.com/shares/public/SH28cd1QT2badd0ea72b14af3bf3141eac8d}}
---
# Laser Cutting
## Settings and Setup
Got some tips from fellow students in EDS. Power 100%, speed 14% seemed to work
well for others, however I started at Power 100%, speed 18% and that cut through
perfectly. So I avoided raising the power any further.

Importing DXF from Fusion -> Inkscape should works fine to
preserve dimensions as long as you use the 'Manual' option. Remember to change the stroke to hairline, color to
red, and corners to be sharp instead of blunted/chamfered. Then level the Z, and
print!

## Result

![Laser cut complete! Used some tape to hold down the bowing cardboard](laser-cut-result)

## Assembly
The joints I opted for—fingers, with no offset for kerf{{later Sep 23 | which I
only realize now!}}—failed to form any structural rigidity. For this first iteration, I had to rely
heavily on a glue gun to put the parts together. 

{{group w=1 | Joints were too lose to hold themselves up, but glue saved the
day.}}
![](bad-joints)
![](glueing-together)
{{end group}}

To improve the joints in the future, I'd expand them by kerf on the extrusions,
knowing that that amount will be cut out by the cutter so the slots are tight.
Using chamfer would have improved ease of assembly, but not rigidity: so those
wouldn't help. Something like a snap-fit *would*, but those are complex.

## Final Pictures
![Final result](house-demo)

---
# Vinyl Cutter
I used the vinyl cutter to pimp out my apartment more. I wanted some wall art,
and for some reason an enderman felt like a classy touch to cut out of vinyl.

![Vinyl design of the enderman; built by tracing an enderman image in
Illustrator.](enderman "w=1/2 fit")

We used the [modsproject](https://modsproject.org) software for the Roland
GX/GS-24 Relative to turn out png (created in Illustrator) into a path for the
knife to trace. 

![New friend on the door!](enderman-wall "w=1/2")

---
# Bonus: HackMIT Socky!

This weekend I also participated in HackMIT 2026, collaborating with my brother
and two friends to design Socky: a living sock puppet, designed for personalized
education in elementary schools.

![Socky!](socky "w=1")

Socky was made of three high power servos (drawing up to 2.5A each at stall)
custom laser-cut parts (cut in Metropolis over the weekend), and an Arduino Uno
Q as the brain. Movements were orchestrated through LLM tool calls by
GPT-Live, a real-time conversational model with separate branches for "thinking"
and "speaking". The commands generated by the LLM were sent over USB Serial as
motor commands, executed by the Arduino. The integration of the LLM made Socky
feel like a real-time conversational partner with frontier
intelligence, and not just a cheap animatronic. 

{{group w=1 | CAD design for Socky, made to be 2D for laser cutting out of plywood (left); Socky's endoskeleton (middle); the rat's nest of wires that lived in Socky's base (right)}}
![](socky-cad "fit")
![](socky-servos)
![](socky-wires)
{{end group}}

I intentionally tried to work on all parts of the project. I started by co-designing
the CAD model, fabricated it, then helped with firmware both on motor control
and driving custom OLED eye displays. I finished off by integrating all the
pieces into a React app and C++ firmware. LLMs were great coding partners in this 24h hackathon. Code is
[here](https://github.com/albertastrom/sock-puppet). 
