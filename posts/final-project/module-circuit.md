---
title: Final Project - Module Circuit
post-created: 2026-10-31
post-updated: 2026-11-30
---
# Circuit for an Ultrasonic Phased Array Module
This page describes the circuit theory, parts, and design for the ultrasonic
phased array module. As a reminder, the overall system is a composition of a
source board and one or more modules. The source module is responsible for power
and signal processing, while the modules drive transmitters and compute phase
shifts. 

## Objective
Each module needs logic to **compute phase shifts** and **drive transducers**.

### Computing Phase Shifts
Phase shifts will always be computed by a fast microcontroller, but the selection of
development board is a bit more nuanced. The RP series processors are a great
choice for our board as they each sport PIOs, which are fast co-processors for
small state machines to run alongside the main processor. These PIOs can be
programmed minimally in assembly so that their sole job is the observe the shape
of the incoming `SYNC` signal, load each pin with a phase delayed HI/LO, then
write to all of them at once. This occurs once every 25µs. 

We select the [Pico
W](https://www.digikey.com/en/products/detail/raspberry-pi/SC0918/16608263)
(alternatives: [Pico
2](https://www.digikey.com/en/products/detail/raspberry-pi/SC1631/24627136?gad_campaignid=20243136172&gbraid=0AAAAADrbLlgwGOzfhL_zNBXobdQ0R5amK),
[Pico 2
W](https://www.digikey.com/en/products/detail/raspberry-pi/SC1634/26241087?gad_campaignid=20243136172&gbraid=0AAAAADrbLlgwGOzfhL_zNBXobdQ0R5amK))
as our development board for its high GPIO count. There are 26 GPIOs on board, 2
of which we reserve for `SYNC` and `CMD` control signals, and 24 of which we can
devote to channels. 

To double our peak-to-peak voltage, we drive complementary PWMs to H-bridge
inputs, so we need two pins. This limits our maximum independent channel count
per board to 12 channels. 

### Driving Transducers
Parametric speakers win their directivity from massive counts of identical
speaker elements. In our case, we need a way to drive 60 elements per module. We
divide these elements into 5 rows of 12 independently phased channels. The
volume of these elements scales quadratically with their drive voltage, so the
purpose of our electrical components is to sustain high voltage drive. 

We drive each transducer with a 40kHz wave. This can either be a sinusoid (what
the actual motion of the piezo element looks like) **or** a square wave. The
reason a square wave also works is that the mechanical intertia + capacitive
charge/discharge of the transducer acts as a low pass on the square wave. A
square wave is just a sum of 40kHz harmonics, and the transducer naturally
filters away the higher order harmonics. 

My immediate instinct would be to produce the high-V drive signal with an **op
amp** configured like a non-inverting amplifier. A 10MHz **GBW** op amp could
have its gain raised up to 250x on a 40kHz signal. This amplifier could be fed a
software PWM wave with nothing but a 5V source and a couple resistors. 

Another choice is an **H-bridge**. H-bridges are circuits built
to allow high voltage current flow in two directions, mainly to turn a motor both ways. 
They excel at high voltage, high current drive to a load. The current
demand of our transducers is small (~10mA in my measurements) so current is not
a top priority. These H-bridges are used to absorbing the non-trivial back-load
that comes from a load. In motors that's the inductance of the motor as it
changes directions, while in transducers its the discharging of the `2.4nf` cap
they act like at each edge. Two other things that come for free on the H-bridge:
double Vpp from the supply voltage by feeding opposite logical inputs to the
`IN` pins; and, if using our
[TB67](https://toshiba.semicon-storage.com/info/TB67H451FNG_datasheet_en_20201126.pdf?did=68598&prodName=TB67H451FNG),
tri-state BRAKE mode that can cut the period short if we send LOW to both `IN` pins. 

So how did I choose between these two options? In reality, **I went with the
H-bridges because they were simple, required no additional configuration, and
were available in lab.** Both of these options would work, but in [electronics design](week-5.md) I was
more comfortable using a motor driver since I knew it could reach my targeted
voltage range and powerfully drive the transducers if they turned out to become
a big current sink.

Op amps are much harder to find. We need an op amp with 24+ V supply voltage
max, 400+ kHz GBW, and fast slew rate. Lots of op amps satisfy the first two
requirements, but only this
[OPA547FKTWT](https://www.digikey.com/en/products/detail/texas-instruments/OPA547FKTWT/634625?s=N4IgjCBcoGwJxVAYygMwIYBsDOBTANCAPZQDaIALAAxwDMdIAuoQA4AuUIAymwE4CWAOwDmIAL6EArGAjQQKSBhwFiZEACYYAdklwtTVh0jc+Q0RJAxJADkTy0WPIRKRy1KgAIA1gAkAXiCEYB4Asv6BIJKh4cwg7JwAqoL8bADyqCG46NgArry44oSaYFR2CkpOqq4aMB4AahEwng2EFBT1EdQdhLS1LSC0Uf206t0DzQZxRiBJKemZ2XkFFgC06mVQfDkqLuSSTGIW69VgALYAFn4eRCwe6KcsB0A)
*sorta* satisfies all three. This op amp has the fastest slew rate I could find
of 6V/µs. That means a 24V swing would take 4µs, which is a non-trivial fraction
of the 25µs period of the signal. Not to mention that this part currently sells
for $21 a pop (crazy). 

So that's ***really*** the main advantage of H-bridges that I didn't mention:
their switching speed. The [TB67H451AFNG](https://toshiba.semicon-storage.com/info/TB67H451FNG_datasheet_en_20201126.pdf?did=68598&prodName=TB67H451FNG) switches each output in 60 ns rising and
80 ns falling, typical. That's due to the 4 MOSFET design inside that enables
switching to be near instantaneous. 

In sum: we use one TB67H451AFNG H-bridge per transducer channel to drive the load of 5+
transducers at 48Vpp. We support these bridges with a bypass cap and bulk cap. 

## Parts

- [D40P10](https://www.alibaba.com/product-detail/40KHZ-25khz-16mm-12mm-10mm-Ultrasonic_1601126592898.html)
  — 40 kHz ultrasonic transmitters.
- [TB67H451FNG](https://www.digikey.com/en/products/detail/toshiba-semiconductor-and-storage/TB67H451FNG-EL/11568781)
  — H-bridge that drives a column of transducers. We control `IN1` and `IN2`
  independently so we can drive both high to enter brake mode.
  [toshiba.semicon-storage.com](https://toshiba.semicon-storage.com/info/TB67H451FNG_datasheet_en_20201126.pdf?did=68598\&prodName=TB67H451FNG\&)
- [Raspberry Pi Pico
  W](https://www.digikey.com/en/products/detail/raspberry-pi/SC0918/16608263) —
  Socket-mounted controller with enough GPIO to drive the H-bridge inputs
  directly. We use a single PIO state machine to update the pins within
  each 25 µs carrier cycle.
- [TDK
  C3216X7R1H105K160AB](https://www.digikey.com/en/products/detail/tdk-corporation/C3216X7R1H105K160AB/569049)
  — 1 µF bypass cap in a 1206 package to source an H-bridges local charge when it switches its column of transducers.
- [Panasonic
  EEE-FTH101XAP](https://www.digikey.co.uk/en/products/detail/panasonic-industry/EEE-FTH101XAP/2652055)
  — 100 µF 50 V bulk cap on VM as the overall charge reservoir, for when multiple
  H-bridges switch at once.
- [Comchip
  CDBM1100-G](https://www.digikey.com/en/products/detail/comchip-technology/CDBM1100-G/2021250)
  — Mini-SMA Schottky diode that prevents backfeeding when USB and source-board
  power are both connected.
- [Six-pin socket header](https://www.lcsc.com/product-detail/C46061770.html) —
  Right-angle SMD socket with 2.54 mm pitch. It brings power and control signals
  into the left side of the module.
- [Six-pin pin
  header](https://www.digikey.com/en/products/detail/sullins-connector-solutions/GEC06SBSN-M89/862277)
  — Right-angle SMD pin header with 2.54 mm pitch. It passes power and control
  signals to the next module on the right. All six pins are used, including two
  grounds.

### VM supply and modulation

VM is the H-bridge supply rail. On the bench, we feed it from a fixed or
adjustable power supply. In deployment, a separate source board generates the
variable-duty-cycle VM signal. Each module takes VM in through the left socket,
uses it to drive its own columns, and passes it through the right header so we
can daisy-chain more modules.


# BOM
*Prices below are public supplier prices in USD for the parts used per module.
We paid less by ordering in bulk and getting discounts through MIT. The header
links are retail examples for pricing the strips we cut to length in the lab.*

| Component | Quantity | Price / Unit | Total Price |
|---|---:|---:|---:|
| [D40P10 ultrasonic transmitter](https://www.alibaba.com/product-detail/40KHZ-25khz-16mm-12mm-10mm-Ultrasonic_1601126592898.html) | 60 | $0.2693 | $16.16 |
| [TB67H451FNG H-bridge](https://www.digikey.com/en/products/detail/toshiba-semiconductor-and-storage/TB67H451FNG-EL/11568781) | 12 | $1.027 | $12.32 |
| [Raspberry Pi Pico W](https://www.digikey.com/en/products/detail/raspberry-pi/SC0918/16608263) | 1 | $7.65 | $7.65 |
| [TDK 1 µF bypass cap](https://www.digikey.com/en/products/detail/tdk-corporation/C3216X7R1H105K160AB/569049) | 12 | $0.199 | $2.39 |
| [Panasonic 100 µF bulk cap](https://www.digikey.com/en/products/detail/panasonic-electronic-components/EEE-FN1E101UL/12459663) | 1 | $0.70 | $0.70 |
| [CDBM1100-G Schottky diode](https://www.digikey.com/en/products/detail/comchip-technology/CDBM1100-G/2021250) | 1 | $0.65 | $0.65 |
| [Six-pin right-angle socket header](https://www.lcsc.com/product-detail/C46061770.html) | 1 | $0.2192 | $0.22 |
| [Six-pin right-angle pin header](https://www.digikey.com/en/products/detail/sullins-connector-solutions/GEC06SBSN-M89/862277) | 1 | $0.98 | $0.98 |
| **Estimated parts total per module** | | | **$41.07** |

## Design

> More on this in the Design page, which needs to be updated to reflect the new
> linear array design over the hexagonal bundle we were originally planning.

One long array, multiple rows. Number of rows controls vertical directivity,
while number of columns controls horizontal directivity. All transducers in a
shared column can be driven with the same signal (same H-bridge). Columns /
independently phased channels are updated at the same cadence by
pre-loading them with a PIO each 25µs cycle then writing the bits simultaneously. 

---
# KiCad Design
## Schematic
![Final module schematic: each speaker + driver sheet is an H-bridge and 5
transducers.](module-schematic.png)

For the schematic design, we borrow from our [output devices](week-9.md) board,
where you can read more about the decisions that shaped the board.

![Inside a speaker driver sheet: each row shares the same signal to reduce the
total number of H-bridges used. This allows for horizontal, but not vertical,
steering](speaker-driver-sheet-schematic.png)

Changes from the week 9 board to the final project is mainly just an increase in
transducer count. We want from 6 (week 9) $\to$ 60 (final) transducers. This OOM
increase in transducer count, however, came at the cost of only 6 more
H-bridges. This is because we're opting to drive **each column of transducers
with the same signal**. 

The arrangement of the transducers on the final board is 5 rows $\times$ 12
columns, where each column is an independent channel = its own H-bridge = its
own pair of differential GPIO signals. These transducers are tightly interlaced
to make the effective pitch between independent transducer outputs to be `5mm`,
even though each transducer can is `10mm`. This is good because it shifts
grating lobes away to a much larger steering angle (45°). 

Two other small changes:
1. Bypass caps raised from `0.1uF` to `1uF`, as higher ~`2.4nF * 5 = 12nF`
   transducer capacitance is being charged simultaneously on one line, causing
   larger VM sag at high voltage
1. Additional `GND` added on inter-module headers to shrink current loop on fast
   40kHz `SYNC` line (probably overkill)

## Board Layout
For simplicity, robustness, ease of design, and a little bit of curiosity, the
**final module boards will be fabricated by KiCad**. I will still do assembly,
perhaps with a PnP machine we learned to use in [wildcard week](week-11.md).
This liberates our design rules compared to previous weeks to enable much
smaller traces, closer trace-to-trace spacing, and easy soldering with a solder
mask and stencil. 

The [JLCPCB capabilities page](https://jlcpcb.com/capabilities/pcb-capabilities) guides us toward the following design constraints,
increased to be a little more conservative:

![Design Constraints when ordering from JLCPCB](jlcpcb-ddrc.png)

I synthesize these constraints into the following net class rules:
![Net class rules for JLCPCB](jlcpcb-net-class.png)

Importing from schematic, here are all the components each module will contain:
![Unrouted footprints](unplaced-module-footprints.png)

Hallelujah Claude! Dreading the prospect of manually moving all cans into
place, I asked Claude if they had any ideas for a more efficient way to do this.
The answer was a resounding yes. KiCad supports Python scripting using their own
library called `pcbnew`. Footprints can be referenced by their reference and
sheet, then moved into place with a class method. 

```python
for c, u in enumerate(COLS):
    br = ref[u]; s = sheet(br)
    grp  = [fp for fp in fps if sheet(fp) == s]
    cans = sorted([fp for fp in grp if fp.GetReference().startswith("LS")],
                  key=lambda fp: fp.GetPosition().y)
    caps = [fp for fp in grp if fp.GetReference().startswith("C")]
    assert len(cans) == 5, (u, [f.GetReference() for f in cans])

    x  = X0 + PITCH_X*c
    y0 = Y0 + ROW_H*(c % 2)
    for k, fp in enumerate(cans):
        fp.SetPosition(mm(x, y0 + CAN_DY*k))
        fp.SetOrientationDegrees(CAN_ROT)

    by = STRIP_Y + BR_DY*(c % 2)
    br.SetPosition(mm(x, by))
    for cap in caps:
        cap.SetPosition(mm(x, by + CAP_DY))
```

![A single Claude-generated Python script moved all transducers into the
interlaced pattern we'd decided upon](script-placed-cans.png)

The script is available for reuse
[here](/ROOT/kicad/final-module/place-cans.py). 

![Pre-routed components in correct positions. I will move the front-side Pico
over the H-bridges when routing is done; just right now it's easier to see
things if I don't do that. ](all-module-parts-post-script.png)

I went through multiple more iterations on this placing script, balancing
concerns like cap orientation relative to the H-bridges, row counts, and
H-bridge positioning relative to the pins they're connected to on the Pico.

![This is hairy... Despite working with the luxuries of thin traces, two layers,
and infinite vias I'm finding the organization of this layout to be challenging.
There doesn't immediately feel like there exists a symmetric
solution?](hairy-module-traces.png)

Just like good hardware has made software developers lazy, good constraints has
made my layouts lazy.

![Using three vias to route a couple cm](using-three-vias.png)

But in the end, all was routed and all design rules "whack-a-moled" away. I
can't say the final circuit design is the most elegant, but it *should be*
functional, and well within the means of JLCPCB to manufacture. 

{{group w=1 | 3D Renders of Final Board}}
![](3d-module-front.png)
![](3d-module-back.png)
{{end group}}

{{group w=1 | SVGs of Final Board; Front, Back}}
![](final-module-F_Cu.svg)
![](final-module-B_Cu.svg)
{{end group}}

---
# Appendix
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
