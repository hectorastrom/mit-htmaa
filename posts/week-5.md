---
title: Week 5 - PCB Design
post-created: 2026-10-11
post-updated: 2026-10-14
source: https://academy.cba.mit.edu/classes/electronics_design/index.html
---
![Final result: a 4-source linear ultrasonic phased array. Each 40kHz
transmitter is driven by a motor driver at 12V. The XIAO produces differential
square waves to feed to each input of the driver, doubling the effective
Vpp.](linear-phased-array-final.svg)

# Overview
The goal of this week was to design a PCB around a microcontroller. This could
be toward your final project (like my result below), or standalone.

Coming in with electronics, but no PCB-design experience, I was excited to
learn KiCad and begin assembling the atomic circuit that will drive each
ultrasonic transmitter for my [final project](final-project.md).

{{hide}}
### Peer highlights
This section is meant to highlight some of the projects from this week that
other students in the class made that I found to be *astonishing*. 
1. 
{{end hide}}

## Learnings
- PCB design is iterative
- You must be very persistent: it's a puzzle, and there *is* a solution
- Excalidrawing a block diagram beforehand is a good first step

---

# Planning

## Requirements / Constraints
1. Use KiCad to design an embedded microcontroller system using parts from the
   [inventory](https://inventory.fabcloud.io/)
2. Check your PCB's design rules for fabrication
    1. PCBs are fabricated on a mill with a `0.4mm` precision, so smallest distance
       between traces must exceed `0.4mm`
    1. Traces should be kept to above `0.4mm` as well, not because they can't be
       thinner (the bit can cut around traces) but because they'd be too fragile. At
       minimum keep `>0.25mm`
    1. Holes must be at least `0.8mm`, but vias come in two sizes of `0.83mm`
       and `1.5mm`

## Ideas
While the space of possibilities is infinite, it'd be a good idea to design a
circuit toward my final project for this week. My final project will require
driving over one hundred 40kHz ultrasonic transmitters at 120dB+. To test what
is needed to drive just one of these, I think a good plan for this week would be
to attain a functional microcontroller circuit driving a pair of ultrasonic
transmitters. It should be a simple circuit, and allow me to gain some
confidence in KiCad.

We'll design this board with concern for scalability, for when we'll eventually
need to drive one hundred transmitters at once. 

> Possible ideas to save for later
> 
> - Something with
>   [RFID](https://www.amazon.com/HiLetgo-3pcs-RFID-Kit-Raspberry/dp/B07VLDSYRW/)
>   (noticed we had a stock)


---


# Learning KiCad
As a first step for this week, I completed the Getting Started tutorial in
KiCad. 
{{group w=1 | Tutorial PCB: a battery powered LED!}}
![](tutorial-pcb "fit")
![](3d-tutorial-pcb.png)
{{end group}}

{{dropdown Below are the notes I took for the tutorial}}
### Schematic

- `A` for adding new components
- `P`  for power components
    - need to use `PWR_FLAG` to indicate that a power flag like Vcc or GND is DRIVEN by some source, like a battery
- `L` for labels - connect these directly to items or wires
- `M` to move a component without its wires attached
- always check **Electrical Rules Checker** before sending to PCB editor
- trackpad works great (I set our mouse settings to Trackpad Defaults)

### PCB Editor

- Syncing between schematic and PCB is done *manually* when the engineer wants to
    - use `F8` to do this quickly
- Board outline is drawn on `Edge.Cuts` layer
    - draw this with a coarse grid (e.g. 1mm)
    - just require that outline is a closed shape, but not anything else about its geometry
- ‘ratsnest’ are the thin lines connecting footprints to other footprints
- `F` flips a piece to the other side of a PCB
- All PCB layers are viewed from the front side of the board, so back layer components are upside down and mirrored
- A **net** in KiCad is a region of equal potential
- There's a small status bar at the bottom: when unrouted = 0 you’re done routing!
- Drew a filled zone with GND all along the back of the board
    - This connects to GND through thin tracks called “thermal reliefs” which makes it easier to solder
    - Making the whole back GND makes it easier to mill & reduces noise
- `D` to drag footprints with wires attached
- Guide: Zones must be manually filled `B` after DRCs or footprints being moved
    - Out of date in the tutorial, but a new feature in KiCad, is the “Refill all zones before performing DRC”, which handles this automatically
- There's an awesome 3d Viewer!
- Press `U` several times to expand the selection beyond wires to their adjacent
  wires,  components, etc.

{{end dropdown}}
---

# Preparing the Circuit

## Circuit Design
I want to design a circuit that can drive a series of 6-10 ultrasonic transmitters
in a passive linear [phased array](https://en.wikipedia.org/wiki/Phased_array).
This will teach me about necessary electronic principles in preparation for my
[final project](final-project.md). 

One resource I found early on when trying to do this was [a
video](https://www.youtube.com/watch/?v=z4uxC7ISd-c) building a sonar scanner
(phased array with a receiver). Notably, bitluni, the creator of the video, also
included a link to his [8-unit phased
array](https://aisler.net/h8lw7e-bitluni/archive/array8integrated) (create an
account to download the PCB). It looked like this when I imported it into KiCad:

![bitluni ultrasonic phased array (not mine)](bitluni-array "fit")

### H-bridges
This array notably drove each transmitter with a
[TC78H621FNG](https://www.mouser.com/en/ProductDetail/Toshiba/TC78H621FNGEL?qs=MLItCLRbWsx0NkUdPMzKsw%3D%3D&gad_campaignid=22029640942&gbraid=0AAAAADn_wf14kbLDWkagQZ8sR8bLJcgLB),
a dual-bridge motor driver up to `18V`. Power on each transmitter scales with the
square of voltage, so there's a lot to gain by driving them at high voltage. So
we need something to kick up the voltage from digital (3.3V) to something as
close to the `Vpp` tolerance of my transmitters: one part that can do this
quickly (works with PWMs) is known as an H-bridge driver IC. These ICs toggle between `0V` and `V_supply`, and must be
supplied with the high end voltage from some external source. For now, and
perhaps for my final project, I will use a variable power supply (fixed) to
power the H-bridges. 

> **Alternative choices to H-bridges**
> 
> H-bridges are a canonical choice to drive piezeoelectric transducers at high
> voltage because they can pump strong current into a capacitive load (our
> speaker), and do so quickly to follow a high $f$ square wave. This was used by
> [TinyLev](https://pubs.aip.org/aip/rsi/article/88/8/085105/962938/TinyLev-A-multi-emitter-single-axis-acoustic)
> and the PCB above, which are two predicates for my final project. 
>
> However, we don't *have* to use H-bridges. We have little need for the high
> current they supply, and for many applications don't need the complete range
> of voltage they can tolerate. We could use:
> 1. MOSFET gate drivers
>    ([example](https://www.microchip.com/en-us/product/tc4427)) - less
>    overkill, but lower voltage <18V
> 2. Passive voltage gain, like a step-up transformer or tuned series inductor -
>    hard to tune

At the moment, I only have access to these
[HiLetgo](https://www.amazon.com/dp/B00M2GHG66) 16mm 40kHz transmitters I found
on Amazon, though a larger shipment of 140 D40P10 10mm transmitters are on their
way for my final project. They should operate pretty much the same way, with
different transmission characteristics and package sizes. These HiLetgo transducers are TCT40-16R/T type, for which I
found this
[datasheet](https://docs.sparkfun.com/SparkFun_Ultrasonic_Distance_Sensor-Qwiic/assets/component_documentation/TCT40-16-T-R.pdf)
listing a `80Vpp` range. --To be safe, I plan to drive them `+/- 36V =72Vpp`.--
{{later Oct 12 | `72Vpp` would have been a TERRIBLE idea. The 80Vpp spec is for
a 2% duty cycle burst, not a continuous wave like we'd be driving. For that, we
should go toward a much more conservative estimate of `24-48Vpp`, starting with
`24Vpp`}} 

In the lab inventory I found we have 100
[DRV8251ADDAR](https://www.digikey.com/en/products/detail/texas-instruments/DRV8251ADDAR/16182453),
which is a 48-V 3.5A H-Bridge IC
([datasheet](https://www.ti.com/lit/ds/symlink/drv8251a.pdf?ts=1647896037237)).
These are pretty pricey, though, at $1.69 / piece. A substantially cheaper
choice at $0.66 per unit are the 50
[TB67H451AFNG](https://www.digikey.com/en/products/detail/toshiba-semiconductor-and-storage/TB67H451AFNG-EL/16572546)
50V H-bridges in stock. Another bonus of the TB67's are that Neil created a
[demo
PCB](https://academy.cba.mit.edu/classes/output_devices/H-bridge/hello.TB67H451.RP2040.png)
with them for the Output Devices week.  

![Neil's TB67 demo PCB](neil-demo-TB67)

> It's important that with whatever driver we choose that we remain consistent
> so that $t_{pd}$ is equal across all transducers. 

 My current plan to assemble `127` of these for my final project array seems questionable... But for now, these will
work great!

![TB67H451AFNG Pinout](TB67H451AFNG.png)

Each TB67 is 8-pin, with two input signals (40kHz waves, phase shifted) and
outputs, up to 50V, typically 24V. The DRV8251ADDAR (another motor driver)
datasheet recommend placing a `0.1uF` ceramic capacitor (recommended X5R and X7R
types) between power and ground per H-bridge, there to supply the fast current
spikes on rising edges. Alongside one ceramic per H-bridge, we also require one
or more **bulk capacitors**. 

![Recommended external components for H-bridge](DRV-external "fit")

I had never heard of a bulk capacitor before, but it turns out to be
indispensable in motor drive systems. More bulk capacitance is better, though
more expensive. The bulk capacitor is there to source current when voltage
changes quickly in a system with high load. The power supply is unable to source
this current quickly enough due to small parasitic inductance in the wires.

![Bulk capacitance diagram from DRV8251A datasheet](bulk-capacitance.png "fit")

In the bitluni design, he used a `100uF` capacitor shared for the four
H-bridges. 

{{dropdown More on why `100uF` is a reasonable choice}}
 
In reality, this value should
be determined experimentally by measuring current sourced from each transmitter
at the operating voltage. Multiplying $IV$ gives our power. Then applying the
relationship $C = \frac{Q}{V}$, understanding that the time to rise $\Delta t$ of our square wave
is tens to hundreds of `ns`, gives us $C = \frac{I \cdot \Delta t}{\Delta V}$,
where $\Delta V$ is the voltage droop tolerated on the rail. 

Back of the napkin: using the values of `48Vpp` drive, `2nF` capacitance per
transducer, `100ns` rising edge time (estimated by Claude), we obtain `144nC`
$Q$ per transmitter and a worst case (bulk load, if they're all rising
together) of `127 * 144nC = 18uC`. If we keep the rail droop under `0.5V`, then
that gives us `36uF`, which is safe to round up to `100uF` (typical). 
{{end dropdown}}

### On voltage
One question is what voltage we should drive the H-bridges, and consequently the
transmitters, at. There are two competing interests that should determine this:
1. Volume / intensity desires
2. Heat / power concerns

Sound pressure level (SPL), AKA volume, grows according to the formula: 
$$20\log\frac{p}{p_{ref}}$$

Here, $p$ (confusingly) is *pressure*, not power, which is proportional to
voltage. Thus, SPL grows logarithmically with voltage, meaning we can get steady
(albeit *diminishing*) audible gains by increasing drive voltage.

| Supply voltage | dB gained per extra volt |
|---|---|
| 6 V | ~1.4 dB |
| 12 V | ~0.7 dB |
| 24 V | ~0.36 dB |

The other competing consideration is that of heat and power. Power into the
circuit grows quadratically with $V$, meaning so does heat. The D40P10 transmitters, which we'll use for our final project, are officially
rated for `80Vpp`. Initially, I took that as a green light to build a circuit that
operates close to, if not at, `80Vpp`. However, these transmitters can only
actually **touch** `80Vpp` with a `2%` duty cycle wave: beyond that and they're
fried. Continuous drive of `80Vpp` would almost certainly fry, if not melt, the
transmitters. 

Our H-bridges also have a voltage rating. The TB67 is rated for `50V`, but is
also an extreme upper bound. Regular operating is set to `24V`. In any case, we
can double the peak-to-peak voltage to the transmitter by "using the full-bridge
differentially":

![We can double the peak-to-peak voltage across the transmitter by using the OUT1/2 as
separate references to the legs and inverting the timing when they're
HIGH. This is called a "full-bridge" H-bridge.](double-vpp-hbridge)

| IN1 | IN2 | OUT1 | OUT2 | Across transducer (OUT1 − OUT2) |
|---|---|---|---|---|
| H | L | 12 V | 0 V | +12 V |
| L | H | 0 V | 12 V | −12 V |

For this first circuit, we'll drive within the very safe (for both transmitter
and H-bridge) range of `24Vpp`. This should lead to no heating or overload
problems. If it becomes interesting later on, we can push up to `48Vpp`, likely
without many problems (at `24V` regular operation fo TB67, and still under
`80Vpp` maximum of D40P10). 

{{hide}}
## Theory
TODO: 
- what is a transmitter? 
- how can it be modelled?
- how does an H-bridge work? 
    - inside: 4 switches
{{end hide}}

## Sketch
![Circuit: single 40kHz transmitter driven by H-bridge. H-bridge is conceptually
4 switches, depending on the polarity of the incoming wave at IN1 and IN2.](single-tx-circuit)

Here's a demonstration of the full-bridge in action:
{{group | Full-bridge configuration cycles between `+12V` and `-12V` across the
transmitter}}
![](p12v-full-bridge)
![](n12v-full-bridge)
{{end group}}

Let's now expand this to eight transmitters, forming a linear phased array
arrangement. This can be done with just 4 dual half-bridges, with each OUT devoted to
a single transmitter. This would drive each transmitter at `0-VM V`, instead of
the doubled peak-to-peak range a full-bridge allows - which would be fine for
testing. However, the **TB67** cannot do this! The **TB67** must be
used as a full bridge, as `OUT1` is only HIGH when `IN1 = H` and `IN2 = L`
— there's no state where both outputs are HIGH.

![Original design to drive eight transmitters: will NOT(!!) work with the TB67,
which must be used as a full-bridge. Thus, we are limited to four
transmitters, or eight H-bridges](half-bridge-sketch.png)

Since I'm not trying to build the best phased array possible (yet), I'll
simplify it to just four transmitters.

![Page 6 of Toshiba datasheet: TB67H451AFNG truth table](driver-truth-table.png)

We'll be driving a 40kHz square wave into `IN1`, call it `SQ` and `~SQ` into
`IN2`. The inversion will happen in software, which can add some delay (ns).
Inspecting the truth table, we see that this isn't really a problem, though.
Ideally, at all points `IN2 = ~IN1`, so we're `HL` or `LH`. But at times, when
`IN1` changes before `IN2`, we could be `HH` or `LL`. At these moments of
`IN1=IN2`, our outputs are either Hi-Z (effective 0V) or `LL` (effective 0V).
For something ranging from `+VM` to `-VM`, these act as half-steps down, which
has the overall effect of slowing or wave down. 


![Linear phased array test board: to be turned into a PCB. Optional 10Ohm
resistors are added after OUT1 to limit current at edge spikes, though in a good
PWM the spike is only a few nanoseconds so it's likely unnecessary](schematic-excalidraw.png)

Later on, I might consider using logic inverters (e.g. [74LVC1G14GW](https://www.digikey.com/en/products/detail/nexperia-usa-inc/74LVC1G14GW-125/946657)) instead of software-inverted
signals to cut my GPIO usage in half. 

{{dropdown Aside: component package type}}
Components come in two main types:
1. Surface mount (SMT)
2. Through-hole (THT)

THT components are easy to solder, while SMT *can* be very hard. There are many
subtypes within surface mount components, characterized by their style. A
non-exhaustive list of styles include gull-wing leads, J-leads, leadless pads on
bottom, and ball grid. As we're selecting components, we should look for ones
with gull-wing leads—the style with the legs bending outward and down—which are easy to solder.
{{end dropdown}}


---
# Schematic Creation
Enough planning an research, it's time to dive into KiCad!

The first thing to check is that we have all the symbols we'll need for the
schematic. 

{{group | Symbols for driver and RP2040}}
![](driver-symbol)
![](XIAO-symbol)
{{end group}}

The [fab library](https://gitlab.fabcloud.org/pub/libraries/electronics) had what we needed for the XIAO and drivers, but we're missing
any symbol or footprint for the TCT40-16-T/R transmitters we'll be using for
this project. In class we were recommended to check
[snapeda.com](https://www.snapeda.com/) for parts, but they [only had](https://www.snapeda.com/search/?q=TCT40-16T/R&search-type=parts) the
datasheet for them. So we're going to have to design our own symbol and
footprint. 

### Symbol creation 
I started by creating a new global symbol library to add my transmitters to.
Symbols are visuals for circuit diagrams and electrical connections.
In the symbol editor, I hit `Cmd + N` to create a new symbol, named it
`TCT40-16T`. The value is just the name (value is just a label shown on the schematic, e.g. resistor
size), and linked to the
[datasheet](https://www.snapeda.com/parts/TCT40-16T/R/SparkFun/datasheet/). For
the visuals, I just copied the symbol of a generic "Speaker" from the [fablab library](https://gitlab.fabcloud.org/pub/libraries/electronics). 

We'll later link to the footprint we design using the `footprint` field, and we
could specify fabrication details by linking to a part number, manufacturer, and
distributor (will omit those for now, since I'm building this). 
![TCT40 symbol](TCT40-symbol)

### Footprint creation

Footprints are made in the footprint editor. We want our footprints to match the
physical dimensions of our TCT40-16's, which are through-hole components 16mm in diameter with 10mm
pins sticking through. 

![TCT40-16 dimensions](tct-dims)

![Creating an electrical pad for pin 1. We make the pad diameter 1mm wider than
the pin itself for ease of soldering.](pad-creation)

As stated in [our constraints](#requirements--constraints), holes should be kept
to either `0.83mm` or `1.5mm` in size, so we choose `1.5mm` for these.

I added the following objects to the footprint:
1. `F.Cu` - 2x `2mm` pads
2. `F.Silkscreen` - `8mm` radius circle, centered at `(0,0)`
3. `F.Fab` - `8mm` radius circle, centered at `(0,0)`, for cutting out
4. `F.Courtyard` - `8.25` radius circle, to prevent overlap with a little margin
   (for placement checks)

![TCT40-16T footprint](tct-footprint)

`${REFERENCE}` is a text variable (software label) that changes to the actual symbol reference it
refers to (e.g. `LS1` for loudspeaker component 1). `REF**` is the same, but
printed on the silkscreen. 

Later in the schematic editor I linked the footprint to the symbol. First I
pressed `E` to open properties, then I pressed "Edit Library Symbol" to open the
symbol editor. Finally, I adjusted the footprint property to reference the
footprint we just built.

![Updating TCT footprint reference](tct-footprint-ref.png)

## Full Schematic
With all symbols + footprints complete, let's begin creating our schematic.

### Components and sheets
The first thing I did was just to lay out all the components (-capacitors):
![Components laid out on schematic](comps-on-schematic.png)

I could begin wiring things together now (still not quite sure how I'll set up
references to power), but my good friend (and great EE) James recommended that I
use something called *sheets* to organize repeated functional blocks ([guide](https://docs.kicad.org/7.0/en/eeschema/eeschema.html#hierarchical-schematics)). This
appeals to my object-oriented programming brain, because it makes our design
modular. Instead of copying the same wiring to each TB67 + TCT40, I can design a
sheet that encapsulates that logic. 

Sheet creation:
1. I pressed `S` to create a new sheet called "driver-speaker"
1. In that sheet, I copied the TB67 and TCT40 components
1. I pressed `H` to add a "Hierarchical Label", one of the three label types in
   KiCad
    1. Hierarchical Labels make connections across a hierarchy of sheets
    1. These are separate from Local Labels (within-sheet) or Global Labels
       (across all sheets)

Sheet instances become new pages, but are automatically synced across instances.

### Wiring

Wiring in a schematic is done with wires or labels. Giving two pins the same
label has the same effect as creating a wire in between them. For most
connections I'll use wires (explicit, easy to see), while for connections that
are widely shared (e.g. PWR and GND) I'll use labels. Label names are case sensitive Just press `L` to add a
label.  

**TB67**:
- `RS` enables current control. If we don't want current control (we don't),
  `RS` should be tied to GND
- `PAD` is an extra pin in the symbol that doesn't exist in the datasheet. I
  understand it as the physical pad we'll see in the footprint, so I'll just tie
  to GND (but no: I don't really know what it is)

**Caps**
For this project, voltage will be `+-12V`, with the final project potentially
reaching `+-24V`. These capacitors should be rated for this voltage. 
- For the bypass / decoupling caps, we have 500
  [C3216X7R2A104K160AA](https://www.digikey.com/en/products/detail/tdk-corporation/C3216X7R2A104K160AA/513967)'s
  in stock, which are `0.1uF` 1206 caps, tolerating up to 100V
- For the bulk cap, we had a bunch of these 100uF
  [EEE-FN1E101UL](https://www.digikey.com/en/products/detail/panasonic-electronic-components/EEE-FN1E101UL/12459663) electrolytic's
  in stock. 
    - These have a V-chip package, so the pads are on the underside. To solder
      we'll tin underneath then place the part on top.

!["driver-speaker" sheet wiring](driver-speaker-sheet-wires)

With the sheet complete, we'll wire up four of these units to each of the
digital IOs of our RP2040. 

> **On the RP2040**
> 
> While it seems like I've already committed to the RP2040, that's definitely
> not the case. I'm open to using any microcontroller (or multiple) for the
> final project. It's just that for this week-long project I've already worked
> with the RP2040 for the [embedded week](week-3.md), and I know it'll work.

Done! Or... not. After running the ERC, we found nearly 20 errors 😵‍💫
{{group | Schematic with errors + ERC results}}
![alt text](error-schematic)
![alt text](erc-results-1)
{{end group}}

Nothing to do but to take these one by one.

## ERC Cleanup

![Reminder about XIAO RP2040's pinout](rp2040-pinout.png "w=1/2")

| Error #'s | Error | Fix |
|----|------------------|-------------------|
|1-8|`Pin_X` not connected | Turns out that all pins need connections, even if you're not using them (like the 3.3V power on the XIAO). To fix this, we use `Q` to add "No Connect Flags" at all the empty pins. We're leaving `SW-` pins unconnected, as those are used for Serial Wire Debugging (with e.g. a J-Link) and flashing over USB instead, which also gives `5V` power. |
| 9-12 | Duplicate items (e.g. `C1` and `PWR`) | Forgot to re-annotate after duplicating symbols, so multiple symbols shared the same reference. Running Tools > Annotate Schematic (Entire Schematic, Reset existing annotations) > Annotate re-annotated everything. See the full report [here](ROOT/reannotate-report.txt). |
| 13 | Power pin not driven by any output power pins| Was using `GND` on driver-speaker sheet, but `PWR-GND` (fablab library version) on main sheet. This means *the XIAO and driver were on different grounds*, which would have been a big issue. To fix: edit all symbols using Find & Replace to turn `GND` -> `PWR-GND` |
| Warning | Don't know what library 'PCM_fab' is | I imported the fablab footprint library nickname as 'fab', but all fablab symbol expect a reference to a footprint library nicknamed 'PCM_fab'. So in Manage Footprint Libraries I just renamed the footprint library 'fab'->'PCM_fab' |

{{group | No ERC errors! }}
![](no-errors.png)
![](final-schematic.png)
![](wow-cat)
{{end group}}

---
# PCB Layout

Time to lay this out as a PCB. Four important constraints to bear in mind:
1. PCB mill cuts boards that are `4in x 5in` copper-FR4-copper
1. Boards *can* be double sided, but it's a pain: best to keep single sided
1. Mill bit is `0.4mm`, and trace width should generally keep above `0.4mm`
1. Holes come in two sizes: `0.83mm` and `1.5mm`

With those design constraints in mind, we can set these up in KiCad with File >
Board Setup > Design Rules. {{later | I actually want to play on the safe side and make traces a bit wider,
so I later raised the minimum track width to `0.4mm`. I also had to update the
track width in the Net Class settings from the default `0.25mm`}}

![Design Constraints](design-constraints.png)


![Net class settings](net-classes.png)

Starting to route:

![Ratsnest](ratsnest.png)

Forgot a 0 Ohm current-limiting resistor (can change to 10+ Ohm later, just to
leave room) in front of transmitter
![0-10 Ohm resistor for later flexibility](extra-resistor "w=1/2")

I also totally forgot to add a header to actually *supply* the `VM` (`12V`)
power from, so I added a THT `2.54mm` male pin header
![Pin header for power](header.png)

I moved places around until the matched how I saw this circuit looking
conceptually in my head. The ratsnest is *better*, but it's still *kinda
tangled*. I have never done this before, so I'm curious what will happen when I
just start routing wires: is there a single-layer solution here? 

> 1. Uninformed Optimism

![Disentangled, unrouted board](disentangled.png)

## Iteration Cycles

Another problem with the schematic: I set VREF as 5V on the H-bridges, thinking
that the GPIO pins operated at the same voltage as the XIAO USB voltage.
However, the GPIO pins operate at 3.3V! Thankfully, the XIAO exposes a 3.3V connection that
we can pull out to use as `VREF`. This kills two birds with one stone, since I
have no idea how we'd get the 5V from USB out of the XIAO if that's what we had
to use. 

![3.3V pulled from XIAO to VREF on TB67s](3p3V "w=1/2")

One more thing: the `3V3` pin on the `XIAO` symbol was designated as a "Power Input"
pin, meaning KiCad expects that XIAO is *sourcing* `3.3V` from elsewhere. This
is *not* correct. The [XIAO RP2040
schematic](https://files.seeedstudio.com/wiki/XIAO-RP2040/res/Seeed-Studio-XIAO-RP2040-v1.3.pdf)
and [XIAO SOM package
datasheet](https://files.seeedstudio.com/wiki/XIAO/Seeed-Studio-XIAO-Series-SOM-Datasheet.pdf)
show this not to be the case. This figure on page 26 of the XIAO SOM datasheet
shows a [XC6206](https://product.torexsemi.com/system/files/series/xc6206.pdf)
sitting between the `5V` USB and `3.3V` pin. The XC6206's job is to be a
controllable voltage regulator, outputting anything from `1.2V-5.0V` in `0.1V`
increments. In this case, we know that output to be `3.3V`. One
[forum](https://forum.seeedstudio.com/t/xiao-esp32c3-powering-with-3-3v-pin/276886)
discussed using this `3V3` pin as an input, but this is a special configuration. 

![XIAO outputs (not inputs!!) 3.3V on its 3.3V pin. In specific configurations (e.g. no other
power), it can output 3.3V, but this is atypical.](xiao-3v3-output.png)

This disagrees with the symbol pin assignment we were given in the fablab
libraries, and should be corrected. 

![Must change XIAO symbol so that 3V3 is a Power Output pin for this to be a
driven net](XIAO-power-input). 

I don't see a clear solution to wiring this board, but *maybe* with enough 0 Ohm
resistors jumping over traces, it might just be possible to do this...{{later | No... there's no way}}

> 2. Informed Pessimism

![The easy routing done](easy-routing.png)

I no longer believe this is possible with just 1 layer. Neil *did* say that
two-sided is fine, I just know I'm making my life harder next week when I
actually have to *make* this thing. Easy to play around now in KiCad when I have
no intuition for how difficult this thing will be to solder. 

> 3. Valley of Despair

... but I have to try a little longer. I haven't even employed my 0 Ohm jumpers
yet, which however "hacky" they feel will be *much* easier than cutting vias or
dealing with a 2 layer mill job. Just watch how [this
pro](https://www.youtube.com/watch?v=2MVelC0jOSw) does it... there's a lot to 2
layer boards. 

One big change that will help this routing is flipping the order of the
transducers so that U1 + LS1 (first pair driver + speaker) is at the
bottom—where D0 and D1 GPIOs are—and U4 + LS4 are at the top.

> Tidiness in KiCad: I feel like there are a lot of operations that can
> introduce small sloppy errors, like teeny floating traces I forgot to delete
> or relative spacing differences between a repeating module (like my U + LS
> pair here). I wonder what ways professionals mitigate these tiny errors?

![Testing a single 0 Ohm jumper: it looks like we can cross two 0.4 spaced
traces, which is really good](jumper.png "w=1/2")

*a little while later...*

This is turning out to be a lesson in persistence: you just *gotta want it* and
all the sudden the solution is revealing itself, from feeling completely
hopeless a couple hours ago.

![Traces can always take the long-way-round, too](long-way-round "w=1/2")

> 4. Informed Optimism

I'm noticing that a lot of tidying can be done ex post facto. This certainly is
an iterative process.

*TIP: if you click a pin in the schematic it zooms to it in the layout,
and vice-versa*

Here was my first instance of using a jumper: I needed a way to connect
`PWR_GND` and `GND` on the XIAO, but both the internal path (traveling under the
XIAO) and the external path (going around the XIAO) were blocked. Thus, we
needed a jumper from 13-15
{{group | Pins 13 and 15 needed to connect, but there was no way to bring a trace
between them. Left = schematic. Right = layout}}
![](jumper-1-schematic)
![](jumper-1.png)
{{end group}}

This works because a 0 Ohm resistor acts just like a wire, but has some
insulated space in the middle that can span a trace without touching it. 

I need to connect the remaining grounds. One issue is that KiCad treats
resistors as building new nets, because it doesn't *actually know* that the
resistor is 0 Ohm. Therefore, the `PWR_GND` and `GND` I just connected are
considered separate nets, and KiCad won't suggest us to build traces from
`PWR_GND` on each driver to the more-accessible `GND` pad we just jumped to.

![Remaining pads to connect: all the GNDs need to be tied together, so I'll need
three more jumpers](gnd-net)

The solution is to tell KiCad that the jumper is part of the same net by
**setting both sides of the resistor to PWR_GND** in the schematic. 

{{group | Before and after: telling KiCad that this is a jumper part of the same
net, not a resistor}}
![](jumper-1-schematic)
![](jumper-1-fixed-schematic)
{{end group}}

Now everything appears as part of the same net :D

![Shared net between PWR_GND and GND](shared-net-gnd.png)

*TIP: `Cmd + 4` in schematic editor does the same thing as `U` in layout editor,
expanding a selection to all its connections*

Just have to add some more jumpers between each drivers `GND` pad and `PWR_GND` connection.

![Jumpers for drivers](driver-jumpers.png)

Since we have four copies of this sheet, this created 4 new jumpers for our
layout. I only expect to need three.

![Getting much closer: GND jumpers complete for drivers](gnd-jumpers-done.png)


I forgot about `VM` power to all the drivers, so we need another set of 4
jumpers to make this happen. There should be a jumper connection between driver
`VM` -> `PWR_VM`

![Need VM jumpers](vm-jumper-problem.png)

I repeated the same schematic change as for the GND jumpers, but this time on
`VM` in the sheet. 

![](vm-jumper-schematic "w=1/2")

Schematic done.{{later | Look closely at the above photo: I thought I tied both ends to `VM`,
but the green square on the wire indicates a dangling connection, so I forget to
link the two together! Make sure we get green circles next time.}}

*TIP: don't rename silk screen references until the end, because changing the
reference (which I thought was just a visible label) breaks the link to the
underlying schematic component when you try to Update PCB From Schematic*

![New set of jumpers to connect VM->PWR_VM across drivers. Turns out the 0-10
Ohm optional resistors (there to limit current spikes on the transducers and drivers, a small
problem) became indispensable in this design, since it gave me little "tunnels"
to cut through with my traces where I would otherwise need more jumpers](vm_jumpers)

> **NOTE:** Had to ensure Zone > Remove Islands was set to "Area Limit" (`10mm^2`) instead
> of "Everywhere" so that zone filled in correctly. 

## DRC

Things are ostensibly routed. At the status at the bottom it says "Unrouted:
10", so I'm definitely missing something. I figured I'd use the DRC as a tool to
reveal what those are.

![DRC results after initial routing - not awesome](drc-results-1)

Our first DRC results were not kind to us. We know that these are solvable
constraints, however, and we'll take them one by one.

There's also an "Unconnected Items" tab that reveals what's left to connect.

The biggest problem was a min separation violation. Our min separation is
necessarily `0.4mm`, since any two pieces of copper must be separated by at
least the size of the mill bit. I got 8 min separation violations: one each time
a R1206 tries to jump over 2 `0.4mm` traces side-by-side. While there are bigger
resistor sizes, such as R2010, the lab only stocks those at 0.25 Ohm (not 0 Ohm)
which changes our circuit dynamics. The only solution, it seems, is to force
each jumper to cross at most one trace, by doubling our jumper count... I don't
look forward to this. 

...next day

I see the fix...

![If I move each of these jumpers from the two wire sections to the single wire
sections BEHIND each transmitter, it's possible we could solve a lot of these
without any additional jumpers](clearance-fix)

We cannot, however, place resistors UNDER the transmitters, since those are
physical parts. This would be caught by the "Courtyards Overlap" DRC.

![Rerouting VM jumpers complete](reroute-vm-jumpers)

We have more separation violations for the `GND->PWR_GND` jumpers as well, which
try to span two traces (the differential pair signals out of the XIAO). 

![More separation violations](gnd-separation-violation)

I don't see a clever way to go "around the back" anywhere here to avoid using
two sets of resistors. God... if only we had wider resistors. 

I take that back! What if we ran across the central `PWR_GND` `9` pad, then
jumped over that single `3.3V` trace for each of them 

{{group w=1/2 | All set with separation violations!}}
![](done-separation-violation)
![](mischevious)
{{end group}}

Since we previously put both sides of a `PWR_VM` jumper to `PWR_VM` in the
schematic, KiCad expects us to make that connection explicit. But the *whole
reason* we added that jumper was so that we could bridge `PWR_VM` across
`PWR_GND` which got in the way! So I have no way to bring `PWR_VM` source to the
other side as well, otherwise I would have done that from the start

![KiCad complains of a "Missing Connection" between PWR_VM on two sides of a 0
Ohm jumper](broken-net-jumper.png)

This is a problem stemming from KiCad not understanding that *this resistor
doesn't change the net*. It doesn't know that this resistor is 0 Ohm, so it
expects explicit connections to the same net on both sides. This has worked for
other jumpers because we have a net originating from two opposite sides of the
board and bridging together, but it won't work here.

One solution is to build a custom footprint called
R_1206_Jumper that adds an explicit jumper pad group to tie pads 1 and 2
together. Then we can manually replace all jumpers with this new footprint in
the PCB editor. 

We'll try this now. 

![Making a new footprint called R_1206_Jumper. Started by duplicating R_1206. Set explicit jumper between pads
1 and 2 in the Footprint Properties > Jumpers](jumper-footprint.png)

I then updated all footprints in my PCB editor by value = 0. One disadvantage of
editing solely the footprints, and not the underlying symbol, is that each time
I try to "Update PCB from Schematic" it'll try to replace those symbols. To
resolve this, we Find and Replace on `Value = 0` in the schematic to the new
jumper footprints. {{later Oct 14 | Later on I found that PCM_fab library
actually had a component called `Jumper_1206` made, so I updated the schematic
and layout references to that one instead.}}{{later Oct 14 | NVM: I reverted
that. The `Jumper_1206` fablab-provided footprint didn't add the jumper group,
so our missing connection errors returned. I fixed this by adding the jumper
group to that one as well, but also by reverting back to the `R_1206_Jumper`:
the one I made}}
![Updating all R_1206 footprints to new jumper](updating-all-jumpers.png)

Beautiful! That brought all Unconnected Items to 0: so it was just that my
jumpers had ostensibly different nets on either side, when in reality we knew we
were using them as jumpers.

> 5. Success and Fulfillment


| Error | Fix |
|------------------|-------------------|
| Missing Connections |  Add connections... |
| Min separation violation | `1206` resistors, which are `0.12in` long, cannot span two `0.4mm` traces separated by `0.4mm` without their copper pads being `<0.4mm` to the traces, which violates a design constraint. Above, we found clever paths that only jumped a single wire. |
| Unconnected items | Created a new `R_1206_Jumper` component with jumper group on pad pins, then replaced all 0 Ohm `R_1206` footprints with these |

## Finishing touches
0 errors, but 22 warnings remain. These warnings concern unconnected traces and
clipped text. 

| Warning | Fix |
| Track has unconnected end | These happened mainly along the long traces running behind the transmitters. Some of these could be solved by inspecting with `U` where the connections end, then just redrawing the trace. However, a lot just remained even though traces were visibly connected? |
| Isolated copper fill | No idea what causes this - **unresolved** |
| Silkscreen clearance | Manually drag around silkscreen until they're not under traces |

Warnings are... warnings. So I left most of them be for now. I want to complete
this design. Final touch I'll add are some mounting holes around the exterior.
We've already got the `GND` zone throughout.

![M3 mounting holes. I used the "Draw Orthogonal Dimensions" tool to match the
distance from each hole to the edges, on a `0.5mm` coarse grid](m3-holes)

I rounded up the `Edge.Cuts` rectangle size to a clean `80mm x 80mm`, then
rounded each corner with a `2mm` filet.  

## Conclusion
And that's it!!! I'm sure there will be plenty more to iterate on this board.
After all, I've yet to write any software, measure the ICs current and power
demands, think through the phased array math, mill and see where failure modes
lie, tried to solder more than 1 of these `R_1206`'s, etc. This won't be the
last time I see this board.

{{group w=1 | Completed PCB design!}}
![](2d-complete.png)
![](3d-complete.png)
{{end group}}

This was at least 25 hours of work... but it was a ton of fun!

---

# Other work
## Website improvements
- Added vim-like search utilities, as I was frustrated coding in vim then having
  to navigate my page with the mouse
- Added auto unit conversion tooltips; like this: `10in`

## Final project updates
- All ultrasonic transmitters are ordered (the most specialized part), slated to
  arrive by November 20th. 
- More theory added on the physics principles underlying the project
- CAD: 3D model of ultrasonic transmitters
- CAD: 2D hexagonal bundle 
- This week's work will also massively contribute

---

# Artifacts

{{downloads}}
[KiCad project (zip)](ROOT/kicad.zip)
[reannotate-report.txt](ROOT/reannotate-report.txt)
{{end downloads}}
