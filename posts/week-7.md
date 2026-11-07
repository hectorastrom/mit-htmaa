---
title: Week 7 - Make Something Big
post-created: 2026-10-23
post-updated: 2026-10-28
source: https://academy.cba.mit.edu/classes/computer_machining/index.html
---
{{group w=1 | My OSB coffee table}}
![](final-result-1.jpeg "fill")
![](final-result-2.jpeg "fill")
{{end group}}

The goal of this week was to make something big on the CNC machine. I rarely
make big things, so I was quite intimidated this assignment. It ended up being
my favorite creation yet. 

{{hide}}
### Peer highlights
This section is meant to highlight some of the projects from this week that
other students in the class made that I found to be *astonishing*. 

1. 
{{end hide}}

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
[plates](https://eng.libretexts.org/Bookshelves/Mechanical_Engineering/Structural_Mechanics),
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

Both options will leave some non-uniformity in the surface of my tabletop. Since
the dogbones are so easy to add with the plugin, I opted for them. This
[fablab](https://fablab.ruc.dk/more-elegant-cnc-dogbones/) article also notes
that dogbones can be made significantly less noticeable by adding `0.3mm` corner
interference. I'll opt for this configuration, also to make the tabletop
sturdier on the supports. This may result in a fair bit of sanding and
hammering, but the table should be sturdier and prettier.{{later Oct 26 | I
ended up reverting the corner interference when I later changed the supports to
use normal force instead of just friction, for ease of assembly.}}

![](dogbone-configuration.png)

### Second level
I mirrored the top face over the center of legs. Now it's looking more like a table.

![](bottom-face.png)

One big surprise is that the maximum height for the legs that still felt visually
proportional was `12in`, which is a *very short* table. The top face is about
`40in` across the top face, which is near the limit we can make on a single `48"
x 48"` sheet (though not completely at the limit). 

I returned to the original sketch and enlarged the table slightly, to occupy
nearly all of the `48"` sheet. Here's how the table looks now, with `24"` legs.

![24" legs and a wider tabletop](widened-top.png)

{{hide}}
![Played around with alternative shapes for the legs, like this violin-like
shape, but didn't like it](violin-center.png "w=1/4")
{{end hide}}

I added some additional supports beneath the base plate so the table isn't just
sitting on the ground. These five are each `1.5"` long, and required additional
dogboning. I also assigned a pine material to all bodies.

![](baby-legs.png)

I'll be honest: *I don't love it*. I guess this is what the process of improving
my design abilities *feels* like. That said, I'm more interested in improving my
machining knowledge and exposure to each stage of the process from design ->
build. Thus, we'll move on to the next stage: CAM.

![](pre-cam-result.png)

## Redoing all my slots
A huge piece of feedback I got from both Ben and Anthony (TAs) is that the
press/friction fit with the tighter dogbone *probably* won't be structurally
sound to hold my table up. Thus, I might consider adding a support that extrudes
out wider below the top board so that there is normal force with each support in
addition to the friction fit. I'll show what I mean:

![](new-slot-supports.png)

I also need to add some tolerance to the cutouts so that it's not such a tight
squeeze with each of my 15 legs. So I added a baby "slack" inset of `0.008in`
(determined with caliper on group tolerances cutout) to make that less of a
tight fit.

![](slack-inset.png)

I then copied the exact path pattern parameters I used for cutting a wider frame
on the inset extrusion.

I only extruded each of these features by `material_thickness`, so that I can
extrude a wider rectangle (the normal supports) beneath the top panel. I started
a sketch on the bottom face of the top panel, then created a rectangle centered
at the same point as the previous but with `1.25x` the dimensions all around.

![Sketch to be extruded into wider base](1-25x-rectangle.png)

I then extruded this wider rectangle to the table height.

![](wider-slot-extrusion.png)

I will use the same Path pattern to repeat these, then use the combine tool to
merge the top and bottoms of each. 

Actually: even better, I just went back and made the thin top -> thick middle ->
thin bottom legs a component, then used the Path Pattern on that entire
combination. 

![Path pattern with the complete leg component](leg-path-pattern.png)

And after *much* more work than expected, here is the new CAD:
![V2 table, now with legs that actually support!](table-v2.png)

This post is not written perfectly chronologically. I did a lot of the
[CAM](#cam) stuff just below *before* redoing my CAD with these good supports.
However, the steps remain the same. So while I won't update the images below, I
will redo the CAM exactly as described for this assembly.

Don't forget to dogbone!
![Dogbones applied to slot inserts and ALL legs, which now have internal
corners.](last-dogbones.png "w=1/2")

**Fusion model** *(click to view)*:
{{fusion https://mymit81.autodesk360.com/shares/public/SH28cd1QT2badd0ea72b39af92a87c5326fa?mode=embed}}

---
# CAM
To start this process, I watched Anthony's [CAM
tutorial](https://vimeo.com/1127704858?share=copy&fl=sv&fe=ci).{{later Oct 27 |
I went through most of this CAM process on a previous design with the
friction-supported slots, so the images below look slightly different from the
same steps in my final design.}}

### Arrangement
1. Turn all bodies into components
2. Swap from Design > Manufacture mode
3. Setup > Create New Manufacturing Model (creates a one-way link from design to
   manufacture but not backwards)
4. Right click on model and edit it
5. Create a new `48"x48"` rectangle sketch to the side
6. Modify > Arrange, then place all parts onto two sheets

![All my parts arranged onto two 48"x48" OSB sheets](arrange-done.png)

### CAM Setup
1. Finish manufacturing model
2. Visit Milling tab
3. Create new setup
4. Adjust axes of setup so Z is pointed up
![Select Orientation as Z axis/plane & X axis, then select top face of part as
normal](z-axis "w=1/2")
5. Adjust Stock to be a fixed size box of size 48x48x7/16
6. Adjust orientation again to set origin at corner of stock: positive X to
   right, positive Y to back of machine, and positive Z up
7. Set Stock Point to a Box Point at a top corner of our stock where axes are
   correct
![](correct-box-point.png "w=1/2")

### Tool Paths
1. Create a new 2D Contour to edit
2. Create a new tool for this 3/8" setup
![](3-8in-tool-setup.png "w=1/2")
3. Select the bottom faces in the Geometry tab
4. Add tabs around our cuts
![](tabs.png)
5. Add a `-0.03"` offset to the Bottom Height in the heights tab
6. Leave the rest of the settings as is, and hit Ok
![](big-leadin.png "w=1/2")

Green is what material is left behind. We notice that our dogbones are missing.
This is because the Lead in length, a bit of an additional *swoop* that the
endmill does before each edge, is too big to fit in these `7/16"` slots. 

7. Adjusting lead-in from `0.37" -> 0.0175"` resolved the cuts

Now we want to do a second pass with the finer, `1/4"` endmill. This will cut
out the dogbone slots.

1. Duplicate the previous 2D Contour
2. Change the tool to a `1/4"` endmill, 10,000 RPM, 90 in/min feedrate
3. In Geometry, disable the tabs (don't have to cut those out again) and **add
   Rest Machining** to `3/8"`, telling the CAM that this is a pass after
   previous machining with a `3/8"` tool.
4. Go to Passes tab and add multiple passes, each of height `0.25"`, since this
   is a weaker tool

### Verification
1. Add tabs around areas of aggressive paths
1. Check Simulated path
1. Post process with the Avid CNC machine selected (the one in the shop)
1. Export GCode to USB

{{group w=1 | My two toolpaths}}
![](cam-1.png)
![](cam-2.png)
{{end group}}

> The final CAM, if you visit my file, ended up very **hacky**. I was running into
> challenges aligning the faces of the legs, whereby the wider part of the leg
> would be larger than `material_thickness` in width, which isn't possible since
> we're cutting everything out of one sheet of wood. Thus, in the stock
> definition dialogue, I would run into the warning that part of our design was
> taller than the stock. To *ignore* this, I just fixed a single leg to be a
> uniform thickness, duplicated it to the number of legs I want + a couple
> spares, and arranged those so the flat face was face-down on the stock (having
> a taller part than the stock doesn't actually affect the final part, since
> it'll just get cropped to the height in reality). I also forgot to arrange the
> small legs, so those were printed separately.


---

# Milling
In addition to helping me with CAM, Anthony walked me through the complete
milling process. It can be summarized into the following steps:
1. Load a `4ft x 4ft` plywood board onto the bed
1. Use a nail gun with plastic nails (strong compression strength, very weak
   shear strength) to secure sheet (around 7x7 over the full sheet)
1. Enable mill, jog it to the bottom left corner of the bed (the location where
   +X is right, +Y is in, and +Z is up)
1. Ensure the right endmill is attached (start with `3/8"`), or swap it
    1. Swap: first detach bristle guard, use two wrenches to unscrew old endmill,
       then use two wrenches to screw in new one
![OSB sheet on CNC](cnc-with-sheet.jpeg)

1. Use the electronic Auto Z Touch Plate
    1. Initially center the X, Y, and Z
    1. For endmill swap mid-job, only Z needs to be updated
1. Load GCode of my cut
1. Enable Relay 1 (separate power for vacuum)
1. Lower feed rate to 25% (of max) for start of cut, then raise when things look good
![Software that drives the CNC](cnc-software.jpeg)
1. "Cycle Start GCode" to start cut
1. Listen for the start that cutting sounds normal, observe that we cut through
   board (but not more)
1. Monitor the complete job (takes <10m)
![Milling the legs](https://drive.google.com/file/d/18itfMvM9MCL4HmOyDJi0qRKaXj_lresc/view?usp=drive_link)

1. Midway: swap the bit from `3/8"` to `1/4"`
1. Update tool in tool change tab from 1->2
1. Start second cut
![Milling the base](https://drive.google.com/file/d/1v-5SCw81rLIAHXuQvpA4beMntTEsNEUv/view?usp=drive_link)

Our jobs required two sheets, so midway through we removed the old sheet (with a
mix of a crowbar and hammer), vacuumed, and attached the second one. We remove
tabs with a tool similar to those that are used to cut off casts, which is very
quick.

For small pieces it's
important to be delicate to not break them when removing, so the hammer + wood
block is preferred. Extra plastic screws are easily
sheered off if you rub them around.

Here are the legs after the job was complete, tabs still in place (since it'll
be easiest to band-saw those off later).

![Legs of the table!](legs-cut-out.jpeg)

I removed the tabs between the legs using the bandsaw, which was easy and very
satisfying.

![](bandsaw.jpeg)

Now onto assembly!

---

# Assembly
## Post-processing
Post processing involved removing extra tabs, sanding the edges, and sanding the
surface. I also discovered midway through that I had forgot to mill the tiny
legs, so Anthony was kind enough to add those into Xiaozao's job.

![Little legs, milled separately and sanded by hand](little-legs.jpeg)

Sanding was done with a [disc
sander](https://www.homedepot.com/p/DEWALT-3-Amp-Corded-5-in-Random-Orbital-Hook-and-Loop-Sander-DWE6421K/206036887?source=shoppingads&locale=en-US&fp=ggl),
which was fast. I sanded each face of my parts. I also sanded along the edges,
using the sander to remove excess material left over from tabs or a shallow
mill. You can always sand longer to get an even smoother finish, but I sanded to
the point where the probability of getting a splinter by dragging your hand across the
board dropped from `80%` to `10%`. 

![Before and after of sanding. Left is the unsanded bottom face, while right is
the sanded top face. Note the excess material around the sides of the unsanded
face](before-after-sand.jpeg)

## Building
Building worked really well, as the slots were near *perfect* cut so that you
needed a good amount of force to insert them (implying a tight and durable fit)
but not so much that any additional sanding had to be done. I did break one leg
in the process of trying to insert it, but thankfully milled a couple extras to
prepare for that event.

I did one last round of sanding along the top face of the table, partially to
resolve rough patches
I had initially missed, but mainly to better blend the legs and table surface to a
uniform height.

![Sanding the face to level the leg inserts](sanding-2.jpeg)

And here's the final result, which you've already seen above:

![](final-result-1.jpeg)

--- 
# Reflections
This week was very enjoyable, and I was pleasantly surprised at the ease of
assembly of the final table. I found much of the processing, like sanding or the
bandsaw, to be meditative work. It's just a table, and OSB isn't exactly the
prettiest thing, but I love it more than the results of any previous week
because it *works*. I definitely intend to do more wood working in the future.

## Learnings
- Leave slack room around slots (around `0.008"` on our mill with OSB)
- Use Path Pattern tool in Fusion on as late of a feature as possible, rather
  than copying multiple identical Path Patterns for each feature.
- CAM can be hacked
- Design slots that are supported by compression force, not just friction
- Make supports on each axis of movement uniform

## Future
To improve the durability of the table, I want to apply wood glue at each joint
to fasten them more firmly. I would also like to apply an oil based primer
all over, especially the edges, then an oil based polyurethane as a protective
film around. 

---


# Other work
## Final project updates
I have not done any more labor toward my final project beyond planning. On
Monday I met with Ben (TA) to just get his two-cents on the project, and he gave
some good advice around how to easily solder transducers and how to make my
final PCBs less error prone with the use of daughter boards. 
