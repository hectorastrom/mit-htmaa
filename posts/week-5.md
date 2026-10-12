---
title: Week 5
post-created: 10-11-2026
post-updated: 10-11-2026
source: https://academy.cba.mit.edu/classes/electronics_design/index.html
---
# Overview
The goal of this week was to design a PCB around a microcontroller. This could
be toward your final project (like my result below), or standalone.

Coming in with electronics, but no PCB-design, experience, I was excited to
learn KiCad and begin assembling the atomic circuit that will drive each
ultrasonic transmitter for me [final project](final-project.md)

## Result
Image of result...

### Peer highlights
This section is meant to highlight some of the projects from this week that
other students in the class made that I found to be *astonishing*. 

1. 

## Learnings

## Remaining todo

---

# Planning

## Requirements
1. Use KiCad to design an embedded microcontroller system using parts from the
   [inventory](https://inventory.fabcloud.io/)
2. Check your PCB's design rules for fabrication
    1. PCBs are fabricated on a mill with a `0.4mm` precision, so smallest distance
       between traces must exceed `0.4mm`
    1. Traces should be kept to above `0.4mm` as well, not because they can't be
       thinner (bit can cut around traces) but because they'd be too fragile. At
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

# Preparing the Circuit

## Learning KiCad
As a first step for this week, I completed the Getting Started tutorial in
KiCad. 
{{group w=1 | Tutorial PCB: a battery powered LED!}}
![tutorial-pcb](tutorial-pcb "fit")
![alt text](3d-tutorial-pcb.png)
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

## Circuit Design
I want to design a circuit that can drive a series of 6-10 ultrasonic transmitters
in a passive linear [phased array](https://en.wikipedia.org/wiki/Phased_array).
This will teach me about necessary electronic principles in preparation for my
[final project](final-project.md). 

One resource I found early on when trying to do this was [a
video](https://www.youtube.com/watch?v=z4uxC7ISd-c) building a sonar scanner
(phased array with a receiver). Notably, bitluni, the creator of the video, also
included a link to his [8-unit phased
array](https://aisler.net/h8lw7e-bitluni/archive/array8integrated) (create an
account to download the PCB). It looked like this when I imported it into KiCad:

![bitluni ultrasonic phased array (not mine)](bitluni-array "fit")

This array notably drove each transmitters with a
[TC78H621FNG](https://www.mouser.com/en/ProductDetail/Toshiba/TC78H621FNGEL?qs=MLItCLRbWsx0NkUdPMzKsw%3D%3D&gad_campaignid=22029640942&gbraid=0AAAAADn_wf14kbLDWkagQZ8sR8bLJcgLB),
a dual-bridge motor driver up to `18V`. Power on each transmitter scales with the
square of voltage, so there's a lot to gain by driving them at high voltage. So
we need something to kick up the voltage from digital (3.3V) to something as
close to the `Vpp` tolerance of my transmitters: that part is known as a
H-bridge driver IC. These ICs toggle between `0V` and `V_supply`, and must be
supplied with the high end voltage from some external source. For now, and
perhaps for my final project, I will use a variable power supply (fixed) to
power the H-bridges. 

At the moment, I only have access to these
[HiLetgo](https://www.amazon.com/dp/B00M2GHG66) 16mm 40kHz transmitters I found
on Amazon, though a larger shipment of 140 D40P10 10mm transmitters are on their
way for my final project. They should operate pretty much the same way, with
different transmission characteristics and package sizes. These HiLetgo transducers are TCT40-16R/T type, for which I
found this
[datasheet](https://docs.sparkfun.com/SparkFun_Ultrasonic_Distance_Sensor-Qwiic/assets/component_documentation/TCT40-16-T-R.pdf)
listing a `80Vpp` range. To be safe, I plan to drive them `+/- 36V = 72Vpp`. 

In the lab inventory I found we have 100
[DRV8251ADDAR](https://www.digikey.com/en/products/detail/texas-instruments/DRV8251ADDAR/16182453),
which is a 48-V 3.5A H-Bridge IC
([datasheet](https://www.ti.com/lit/ds/symlink/drv8251a.pdf?ts=1647896037237)).
These are pretty pricey, though, at $1.69 / piece. My current plan to assemble
`121/2` of these for my final project array seems questionable... But for now, these will
work great!

> **Other possible choices:**
> 
> We need high voltage H-bridges, and there are multiple choices in the fab lab
> inventory. There are also 50
> [TB67H451AFNG](https://www.digikey.com/en/products/detail/toshiba-semiconductor-and-storage/TB67H451AFNG-EL/16572546)
> 50V H-bridges. Neil also prepared a
> [hello.TB67H451.RP2040](https://academy.cba.mit.edu/classes/output_devices/H-bridge/hello.TB67H451.RP2040)
> board in the Output Devices week around this driver.
> 
>  Whatever the driver we choose, it's important we select all the
> same driver to keep a consistent $t_{pd}$ across all transmitters.

![DRV8251A Pinout](DRV8251A)

Each DRV is 8-pin, with two inputs signals (40kHz waves, phase shifted) and
outputs, up to 45V. They recommend placing a `0.1uF` ceramic capacitor
(recommended X5R and X7R types) between
power and ground per H-bridge, there to supply the fast current spikes on rising
edges. Alongside one ceramic per H-bridge, we also require one or more **bulk capacitors**. 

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

Back of the napkin: using the values of `72Vpp` drive, `2nF` capacitance per
transducer, `100ns` rising edge time (estimated by Claude), we obtain 144nC
$Q$ per transmitter and a worst case (bulk load, if they're all rising
together) of `121 * 144nC = 17uC`. If we keep the rail droop under `0.5V`, then
that gives us `35uF`, which is safe to round up to `100uF` (typical). 
{{end dropdown}}

TODO: we're actually driving each transducer at 72Vpp with one lead of H-bridge
connected to itself, so it goes -36 to +36. Check chat. 


### Theory
TODO: 
- what is a transmitter? 
- how can it be modelled?
- how does an H-bridge work? 

### Sketch


---
# Schematic Creation

---
# PCB Layout

## On Fabrication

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
- The work above will be big ^^

---

---

# Artifacts
Accumulate download links to all files here...
