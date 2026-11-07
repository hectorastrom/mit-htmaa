---
title: Week 6 - PCB Fabrication
post-created: 2026-10-18
post-updated: 2026-10-21
source: https://academy.cba.mit.edu/classes/electronics_production/index.html
---
!["Complete" linear ultrasonic phased array PCB, designed last week. Read below
to see why this board isn't really complete.](final-result-broken "fit")

# Overview
The goal of this week was to fabricate the PCBs we designed [last
week](week-5.md). For us, that was a linear phased array using four `16mm` 40kHz
speakers, each being powered by a motor driver for high voltage.  

{{hide}}
### Peer highlights
This section is meant to highlight some of the projects from this week that
other students in the class made that I found to be *astonishing*. 

1. 

## Learnings

## Remaining todo

{{end hide}}
---

# Planning
I'm largely locked in to the work I did last week with respect to the function
and design of the board. However, a few critical changes needed to be made to
the PCB layout before starting fabrication. 

## Anthony Design Review
*"Measure twice, cut once."* 

Before milling my board, I figured it would be wise
to have Anthony, the EECS section TA, give feedback on my PCB layout. The
feedback was largely positive. One change to the board, and two notes for when I
fabricate this:

### Board changes
One problem Anthony cautioned was the difficulty of inserting the USB-C cable,
which powers the XIAO, into the middle of the board. The thickness of the cable
against the height of the XIAO will likely make insertion into the XIAO
difficult, given that it's current centered on the board. That's why you always
see XIAOs facing out on a board, so it's easy to plug into. 

![The bottom of the board would block the USB-C port](usb-c)

Two solutions:
1. Shave the cable so it's thinner (not preferred)
2. Add an edge cut to make a slot where that cable will insert

I far prefer option 2, and it's absolutely possible given nothing is occupying
that region beneath the XIAO currently (aside from one extra resistor, an
artifact of needing 1 fewer jumpers than the # of synced sheets in my
schematic).     

To do this, I used the line tool in `Edge.Cuts` layer to draw a custom shape
leaving the region below the XIAO empty. I added `2mm` filets around the corners
and a `0.5mm` chamfer at the cut corner. The board measures `80mm` on the long
edges. 

![Leaving space for the XIAO USB-C plug](custom-cut)

### Fabrication tips
A couple other important notes from the design review:
1. The `TB67` motor drivers have a ground pad (for heat dissipation) beneath the
   ICs, so that will require solder paste + heat gun
1. The ultrasonic transmitters have an aluminum case, which will conduct and
   short the traces beneath if not properly insulated
    1. Either add Kapton beneath, or just solder them slightly offset from the
       board

## Learning the Mill
The other part of preparation was the machine shop training on the PCB mill.

{{dropdown Notes from the machine shop training}}
**In KiCad**
- Plot to gerber files
- Front copper and edge cuts; paste and silkscreen doesn’t matter 
- Generate drill files as well

**Using the mill**
- Power button on back
- Home it first
- Separate gerber files for top, bottom, holes, etc 
- If 1/32 doesn’t show display the traces as red (meaning "can't cut") it’s
  fine, and preferred, to use it for the whole job
- Otherwise, will use multiple tools if needed on parts where you need
- Endmill names listed on computer label
    - There are only two tools: 1/32 and 1/64
- Board is super capable of double sided board; but 2 side takes longer so prefer 1
- Center at 3,3 instead of 0,0 for tolerance
- Use double sided tape on the entirety of back without overlap, and make sure tape doesn't
  spill over
- Optional clear nail polish when you're DONE 
- Red crosshair is where bit is above plate

**Change the endmill**
- Small wrench shaft, big wrench nut
- Apply side pressure on endmill as you unscrew so it doesn’t fall when unscrewed
- Push wrench hands together to loosen
- Hold shaft stable and twist to screw/unscrew
- Pre-hardcoded thickness of material Cu-FR1-Cu+tape board
- Tool swapping done manually in two stages, and must be leveled between each one 
- Turn off when machine not in use (sound)
- Hole size recommendations matched to two rivet sizes in stock

**Finishing touches**
- Use loading button to move tray to front
- Vacuum dust board
- Use spackle knife to deburr and just smack dust off against table

**Electronics**
- Electronics at the back
- Microcontrollers in blue unlabeled drawer in electronics room 
{{end dropdown}}

---

# Milling the PCB
I started by generating my `.gbr` files for the top `F.Cu` and `Edge.Cuts`
layers and `.drl` files for the surrounding holes. 

![Exporting to Gerber](exporting-gbr)

I prepped the board with tape, then uploaded the files to the Bantam software.

{{group w=1/2 | Preparation. I had three files for the milling software for
the traces, holes, and edge outline.}}
![](prep-tape)
![](bantam-files)
{{end group}}

Upon uploading the files, we check what we can do with the larger `1/32in`
endmill first. The more we can do with this bit, the faster the mill will
overall be.

![1/32, which requires a min separation of 0.8mm in KiCad, could not mill
anything but our edge cuts](too-wide-bit)

Given that we sized our constraints for `0.4mm` trace separation, the `1/32in`
endmill wasn't useful for anything except the outline. 

Changing the bit, we see that all the traces can be milled
![Millable traces (grey=good) on the 1/64in endmill](cut-path-setup)

I got the job started, which was estimated to take `1h20m` -- pretty long!

While the job was going, I went to [collect my
components](#collecting-the-components). 

After completing the main traces, we swapped to the `1/32in` endmill to finish
cutting out the edge. Before doing that, though, because the cuts looked pretty
shallow I did a quick continuity test to see that `PWR` pads were not connected
to the main `GND` pad, and that copper islands from the in-fill were connected
to nothing. All seemed good with the multimeter, so I continued. 

![Board before cutting the edge outline (used 1/64in
endmill)](intermediate-board)

The outline was cut out within 10 minutes.

![Board mill complete, with components to be soldered](board-cut-complete)

**I just realized something terrible**. Looking at this now, the holes didn't
get drilled through! We successfully outlined all the traces, but holes for
through hole components like the header pins and transmitters failed to cut.
I'll have to redo this...

> Next day...

The cause of this error was the use of the `-NPTH.drl` file instead of the
`-PTH.drl`. Yesterday, I milled the board using the NPTH, which failed to cut
out the drill holes. NPTH are for holes without copper on the sides (like drill
holes), while PTH are for holes with copper around (like my vias). Confusingly,
neither the vias nor the drill holes were cut. When selecting the `-PTH.drl`
file, it looks like both will be cut. Perhaps I mis-specified my drill hole in
software. 

{{group w=1/2 | Left: holes with NPTH selected. Middle: holes

with PTH selected. Right: select the PTH file!}}
![](holes-npth)
![](holes-pth)
![](use-pth)
{{end group}}

Two things I could have done, that wouldn't have involved re-milling the whole
board
1. Noticed this before I take the board out of the mill, and just select the
   correct `.drl` file to cut only the holes with the board still aligned
2. Manually drilled the holes using a small drill bit

Since we're too far past 1., I took the opportunity to learn 2. 

Anthony showed me to a baby drill press EDS carries, capable of easily and
simply drilling out the M3 and `1.5mm` pin holes

{{group | Baby drill press, with all the holes manually done on the failed board}}
![](baby-drill-press)
![](holes-manually-drilled)
{{end group}}

With the re-done mill job complete, I now have two copies of the same board.

![Board on the left is the original, with hand-drilled holes. Board on the right
is much cleaner, using the correct `.drl` file to properly drill the holes using
the mill](side-by-side)


## PCB Post-Processing
Following the mill, we deburr by dragging the spackle knife over the surface of
the board. Finally, we knock the board a few times against a table to remove the
dust. Care must now be taken to verify the electrical connections. 


---

# Attaching the Components

## Collecting the Components
While the PCB was being milled, I took the chance to find all the components
from the lab that I'd be soldering. 

In KiCad Schematic Editor, we can export the required components to a CSV using
*Tools > Bulk Edit Symbol Fields*. This yielded the following parts list, which
I gathered from around the lab.

{{group w=1 | Parts list from KiCad and their physical instantiations. Some
errors to note in this photo: I'm missing the ultrasonic transmitters (they're
at home) and I could only find the RP2350
instead of the intended RP2040 (a
more capable board, actually)}}
![](parts-list-csv)
![](annotated-parts)
{{end group}}

The XIAO RP2350 that I grabbed seems to share the same pinout as the RP2040,
with a more powerful RP2350 microprocessor. 

{{group w=1 | RP2040 vs. RP2350 pinout}}
![](XIAO_RP2040_front_pinout)
![](XIAO_RP2350_front_pinout)
{{end group}}

**It makes sense to swap to the RP2350 from the RP2040.**
In our KiCad schematic, we use `D0-D7` to control the speakers with differential
pairs, and the `3V3` pin for motor driver reference voltage. While the physical
location of these pins is unchanged between the two boards, the software
reference to `D3` changes from `GPIO29` on the RP2040 to `GPIO5` on the RP2350.
This is a software change to software I haven't written yet, so it shouldn't be
a problem. The Arduino package we'll use to program also automatically remaps
references to the `D` pins, so we won't have to think about this. 

## 3D Viewer
To make soldering easier, I wanted to prepare my KiCad 3D Viewer first, which
started blank with just the traces. One-by-one I linked each footprint in the
Footprint Editor to
whatever 3D model I could find in the fab library we downloaded last week. I then
used *Tool > Update Footprints from Library* in the layout editor to sync all
the 3D models to the footprints. 

![Resistor footprints added for 1206 resistors](R1206-3d-models.png)

Most parts had models, but I used the `Seeed_XIAO-nRF52840_Sense.step` for
the `XIAO RP2350` footprint, and the
`MotorDriver_HalfBridge_Texas-DRV8251ADDAR.step` model for the
[TB67](https://www.digikey.com/en/products/detail/toshiba-semiconductor-and-storage/TB67H451AFNG-EL/16572546)
drivers, which share the same 8-pin HSOIC package with an exposed thermal pad
beneath. I found this [TCT40
transmitter](https://grabcad.com/library/ultrasonic-speaker-tct40-16t-1/files)
model on GrabCad as well!

![All components with models](3d-model.png)

> NOTE: I'm still using the RP2040 footprint, which later turns out to be a
> fatal flaw. I knew the pins on the two were the same, but the pins on the
> underside were NOT. Thus, I later had to desolder and insulate the back of the
> XIAO RP2350 to prevent these underside pins (particularly 3V3) from shorting. 

## Soldering
Today from 1PM - 6PM I just soldered. Soldered and soldered. I tried all kinds of
solder: the iron, heat gun, and thermal paste. I enjoyed using the thermal paste
the most, but recognize the importance of the iron as well. I almost entirely
stared down the barrel of a microscope, inspecting bridges and fine copper hairs
in my traces.

![The tools of the trade: a multimeter, soldering iron, solder, tweezers, microscope,
solder wick, and KiCad](workflow)

First thing I did was inspect the board under the microscope. The board came out
clean, though I did drag the tweezers through each trace to remove frayed copper
string, just to be sure. I probed all over the board with the multimeter to
ensure GND was shared where I expected.

### R1206's

Next, I soldered on some of my R1206 jumpers. This was challenging, and was done
by "wetting" one pad of the R1206 beforehand, then grabbing them with tweezers
and laying them on the wetted pad such that one side would fasten. Then, the
other side could *"easily"* be attached.

You can see I had problems with even this.

![R1206 jumper, shorting the trace it was meant to jump across! I had to
painstakingly remove this resistor to inspect beneath it, which I did by melting
one side, shifting it, then using mechanical strain to break the other side. The
leftover solder I cleaned up by melting the solder (at which point the intermetallic bonds
reformed between the solder and copper) and scraping with
tweezers](R1206-short)

These first set of resistors I all attached one-by-one by hand. I got better at
it, though I'm far from "hearing the music" with the iron. 

![Most of my R1206's hand-soldered on](several-hand-soldered-jumpers.jpeg)

### Trying the XIAO
It's at this point I thought I should attach the XIAO, to get it looking like a
*real* circuit board. However, this was definitely done prematurely. I had
immense difficulty both with the soldering of, and later **removal** of, the XIAO to my
board. The 0.4mm trace width and marginally larger pad size was a nice
design choice for *[week 5 Hector](week-5.md)* that *week 6 Hector* did not
appreciate.

I did all the pins around the XIAO by hand, anchoring one corner first. 

![Accidentally bridged two pins of the XIAO, which I cleaned up with wick later
on. Believe it or not, these two pins are electrically isolated!](bad-xiao-solder.jpeg "w=1/2")

Once everything was said-and-done, Fan (TA) asked the innocent question "Oh, I
see you used the RP2040 footprint in KiCad but have soldered on the RP2350. Are
you sure the undersides are the same?" Remember up above when I compared the
RP2350 and RP2040 pinout, claiming that I can swap between the two without any
consequences? Well that turned out to be **false**. This was a **disastrous** realization... 

![RP-2040 (KiCad) underside vs. RP2350 underside. Note that the RP2350 has a 3V3
pin on the back, which -- without any modifications to my PCB -- would connect
to the GND plate beneath the XIAO and short my 3V3 H-bridge
reference.](rp-2350-back)

Desoldering the XIAO was a process. With 14 pins soldered, we needed to
uniformly heat both sides. Fan and I played around with this for a while,
finding that `180C` on the hotplate and `330C` on the heat gun was a successful
configuration. The process of heating broke everything off the XIAO long
before the XIAO actually fell off my board. As a result, I got to see the internals of the
XIAO RP2350, which was also pretty cool!

{{group w=1/2 | Desoldering the XIAO RP2350 from my board caused the USB-C port,
label, and packaging to break off, revealing the MCU inside!}}
![](desolder-xiao)
![](rp2350-internals)
{{end group}}

Finally! Got it off, with lots of solder residue left on the board. I should be
able to solder on top of it, though.

To prevent this catastrophe from happening again, I added a couple layers of
Kapton (heat resistant insulant) to the underside RP2350. The only thing we had
in the KiCad layout for this was a trace to GND, which is already covered with a
perimeter pin. I *should* cut out a little hole for the GND, but it's not
strictly necessary.

![Kapton on the XIAO underside](kapton-below-xiao "w=1/2")

### Solder paste: H-bridges + more

It was at this point that I figured I ought to take a break from hand-soldering
and attach my H-bridges. These have a heat-dissipation GND pad at the center,
which **require** solder paste to attach (since you can't solder beneath). So
it's time to move to solder paste!

![TB67H451FNG motor driver with solder paste around it](solder-paste)

This was a joy to apply. Once you put it under heat, you watch the greyish
solder paste transform into shiny solder that shrinks around the pins and copper
traces. It's not fool-proof (as we'll see later), but it's a lot faster and
easier for components with small, or many, pins. 

After seeing it work for one H-bridge, I figured I could repeat this for the
remaining components.

![Solder paste to attach remaining components: H-bridges, caps, and more
jumpers](mega-solder-paste)

This looks good! But this processes' high *speed* directly correlates with its high *error rate*,
since multiple sources of error are introduced simultaneously without the regular
multimeter probing in-between.

So what errors did accumulate? 

Most pins were ostensibly well-isolated, aside from one short I saw at the top
H-bridge. Since there is solder paste beneath that could bridge everything
together, I saw no option but to remove the H-bridge and try again. This was a
messy process, since wick is *not as good as I hoped* at cleaning up solder.

![Shorted h-bridge removed with a heat gun, leaving lots of
residue](h-bridge-removed)

I reattached this by:
1. Wicking the pins so they're slightly lower profile
2. Adding small dabs of fresh solder paste to each pin
3. Solder one pin so it's stable
4. Use the heat gun to melt the pins back on

This *should* have worked, but pin 7 (GND) and pin 6 (resistor
input) **remained shorted**. So I'll have to retry. 

This was the progress I could make today (Monday). There are still some major
outstanding issues:
1. 3V3 is shorted to GND throughout the board. Unclear what the source of this
   is
2. Pin 6 and Pin 7 of top h-bridge are shorted
3. XIAO and transmitters remain unsoldered

### Fixing issues

> Next day

Great news! I had Anthony take a look at the board, he scraped a little copper
through the traces and beneath a jumper that might have been shorting `3V3` and
`GND` and now both problems 2 from yesterday is gone.

Problem 1, a bigger problem, remains, but Anthony pointed at one of my jumpers
crossing `3V3` to bridge two GND sections are a primary suspect. I desoldered
the jumper, cleaned up the XIAO pins with some wick (something I was intended to
do later, anyway, and figured it can't hurt this problem) and voila! The `3V3`
and `GND` short is gone. Scared I'll breathe and it'll happen again. 

![Cleaned up XIAO pads with the jumper above it removed](day-3-cleanup-xiao)

And it happened again... another round of scraping around the board: a search
which yielded a surprising amount of copper threads (dangers of the wick) and
rolled up cuttings hanging around. For now it's resolved again. In the interest
of time, I intend to finish this board knowing that this problem is slightly
unstable...

Soldered on the XIAO, very messily. It was hard to push the iron against the
XIAO perimeter and pad simultaneously, with enough room for the solder to flow
into. 

I also think the heat gun has irreparably damaged part of my board, as regions
of the GND pad (literally mm's apart) are not very conductive. This could also
be some charging through the bulk cap, since it sometimes just takes a few
seconds for me to hear the beep.

An outstanding problem is a short between pin 6 of XIAO (in 2 of U3 H-bridge)
and GND. Left unfixed, this will at best halve the power of the U3 transducer. I
couldn't see any obvious cause of this short.

{{group w=1/2 | Pin 6 XIAO and GND short left unfixed, shown in layout and
physically (not visible physically)}}
![](xiao-6-short "w=1/2")
![](xiao-physical-short.jpeg)
{{end group}}

> **TIP:** I debugged a lot of things just by placing one multimeter probe on GND and dragging the other
> across the legs of an IC.

The last components are the header pins and transducers. 

### Transducers

These transducers turned out to be some of the trickest part of the whole
process, and I don't think I'll end up getting them successfully soldered on in
time.

The first step was to insulate the bottoms of each transducer, which
unfortunately come in aluminum (conductive) cans. Since I do route traces
beneath the transducers, we need to insulate the bottoms to prevent them from
shorting those traces. *Thankfully my final project 10mm transducers have a,
mostly, plastic base*. 

I did this by putting a layer of kapton on the bottom. I cut out a tiny square,
placed it on my board over the pin holes, then used the transducer to pierce
holes in the kapton. I then moved the kapton from the board to the bottom of
each of the four transducers.

{{group w=1 | Applying Kapton to all the transducers. Method (left) and result (right)}}
![](kapton-application.jpeg)
![](kapton-transmitters.jpeg)
{{end group}}

The next challenge was finding a way to solder the transmitters to the PCB. I
can't access beneath the transducers, and I figured I could find something to
prop up the PCB, leaning the pins in at an angle where they'd get stuck, then
solder beneath. I did not find anything good to do this. 

![I planned to insert each transmitter with the pin surrounded by a black ring
to the top power. Not sure if this is HIGH (datasheet says nothing), but so long
as we're consistent it's fine. Also notice how TEENY TINY the pad around the leg
hole is!](inserting-transmitter.jpeg "fill")

I tried with my first transducer, but the copper pad we were soldering too way
just **too tiny** for the solder to want to gravitate toward it. I got solder
also on the ground pad, so I wanted to make sure the leg pad and GND weren't
shorted. So I decided to lift out the transducer. But that's when I realized
that we **did** get some solder on the leg pad, which caused the trace to *rip
out* when I moved the transducer.

{{group w=1 | Removing a partially-soldered transducer leg caused the trace to
rip out of the PCB 😱}}
![](broken-trace-1.jpeg "fill")
![](broken-trace-2.jpeg "fill")
{{end group}}

This is an unresolved catastrophe. I can always grab a small amount of magnet
wire and DIY a trace to repair this. For this week, though, I am out of time to
make any serious reparations. This revealed a critical process that I need to
streamline, given that I'll have to attach *many many* more of these transducers
later on. 

#### Fault Analysis / For Next Time

Some ideas for how to mount these transducers:
1. Print a 3D mount / stick legs into styrofoam a known amount
![Proposed mounting plate, sized to my transmitter leg depth and PCB
thickness to standardize my depth. Still need iron
underneath](can-mounting-plate-idea)

2. Use sticky putty to temporarily fasten pins, solder beneath, then remove putty
![Putty can be used to, non-deterministically — but efficiently! — fasten the
pins](putty-risers-idea)

3. Smear the legs with solder paste, stuff in hole, then use a heat gun from
   below to solidify
    1. Not too confident this will work since board base is FR1 (very heat
       insulative)
![alt text](heat-gun-idea.png)

4. In [this video](https://youtu.be/z4uxC7ISd-c?si=jo_MrxWbmI2TU1QW&t=581)
   (which inspired my PCB design last week) he simply propped the board upside
   down and soldered the transmitters *because he had metal-plated vias*. 
   1. Thus, one option for us is using vias with `1.5mm` [rivets](https://fab.cba.mit.edu/classes/863.16/doc/tutorials/PCB_Rivets/)
![Video building ultrasonic scanner uses vias to attach
legs](video-attachment.png)

5. Confining my transmitters to a small, double-sided
   [protoboard](https://www.amazon.com/dp/B0C3YYG6CV?lv=shuf&channelId=500&plpRedirect=mhFallback)
   and extending my PCB with it

I think 4 will work best, but it's most out-of-distribution for me (we didn't
try rivets). 1 and 2 seem tedious, lossy, but fool-proof. 3 might work and be
super simple, though I don't have strong reason to believe we could uniformly
heat the solder paste and have it climb back through the hole to the small
copper pad on the board.

Irrespective of *all* of these ideas, I must **make the pad size larger** for the
transducer pins in KiCad, so they're less fragile and the solder has more copper
to bind to. 

---

Here's what the board *would* look like with all the cans inserted. I won't have
time to solder them today. Perhaps we'll save testing for the Output Devices week.

![The board "complete": cans are not soldered in, we have at least one short on
XIAO pins, and no code is written to test if any of this even works. But it took
a lot to even get to this point!](fake-done-board "fill")

--- 

# Testing the Board

While I did lots of periodic multimeter probing to verify net separation, I did
not get a chance to test this board for its actual functionality. In fact, I
would bet that I'm quite a long way (~10hrs) away from doing so, as I continue
to debug the short in the XIAO, good methods to mount these transducers, good
methods to read from the transducers (verify it's working), and writing the code
to do all of this. And, as a good engineer would be, I'm pretty doubtful
about my board *not* having several more design issues, such as some wrong pin
assignment on an H-bridge or a fundamental misconception in how to drive these
speakers. 

We'll 100% pick this work back up in input / output devices weeks, as we write
good code to drive a phased array.

---

# Reflections / Learnings
## PCB Design + Planning
- Don't go smaller than `0.4mm` traces - I can't solder below that
- Use a large clearance (`0.8mm`) on the copper pad so mill can use `1/32in` bit
  (faster!)
- Add larger pads around the transducer legs for solder ease + copper-solder
  wetting affinity
- Try to keep traces away from transducer bottoms, but not end of world if
  they're there
- Select 3D models beforehand, as they make soldering quick
- Check footprint, especially what's beneath component, against physical parts
  in stock (RP2350 vs. RP2040)
- Place XIAO USB-C facing out
- Use transmitter cans with plastic case or insulative bottoms

## Milling
- As much as possible keep clearances (e.g. trace to trace, trace to copper pad)
  `>0.8mm` so the `1/32in` tool can be used for everything
- **Always** select both the `1/32in` and `1/64in` tool, else the `1/64in` tool
  will painfully cut the edge, risking damage
- Use `-PTH.drl` files for the drill holes: inspect that the drill holes appear
  like they'll be cut out beforehand
- Mill **spare boards**, which is cheap to do (with better margins, this could have
  been a `20m` mill job not a `1h` one)
- Hand drill holes you might have missed

## Soldering
- If you're doing more than one component: **use solder paste**
    - It's so much quicker, less error prone, and neater overall 
- Solder wick works if you give it some flux beforehand
- `300C` heat gun + `180C` hot plate for melting solder
- Design a mount for the transmitter insertion
- Wick sheds miniscule copper hairs
- Leave jumpers off until end for fewer places where you can short (better to
  check ICs first)
- Phone flashlight behind or microscope are two debugging techniques
- Use Kapton where ever insulation is needed

## Verification
- Multimeter probe 1 to GND, probe 2 dragged along pins of ICs
- Periodically, and frequently, check electrical connections
    - **Do not** add more components if something is already shorted:
      complicates your sources of error
- Drag tweezers through traces to remove copper dust / hairs

Maybe order a PCB? This process was so much more error-prone than expected

--- 

# Other work
## Website improvements
- Quality of life improvements for writing these blogs, including a script to
  transport images pasted in to their correct `asset/` directory

## Final project updates
- 10mm transducers arrived
- Learned that PCB design is hard
- Strongly leaning toward a more linear design, which is better for modularity
  (hexagons don't symmetrically compose), ease of PCB design (top and bottom
  room above transducers), and horizontal resolution (the axis that matters)
- Still untested, but may be worthwhile to use a dual H-bridge to save on number
  of H-bridges, as I don't think we'll need that high power

---

# Artifacts

{{downloads}}
[F_Cu.gbr](ROOT/linear-phased-array-F_Cu.gbr)
[Edge_Cuts.gbr](ROOT/linear-phased-array-Edge_Cuts.gbr)
[PTH.drl](ROOT/linear-phased-array-PTH.drl)
{{end downloads}}
