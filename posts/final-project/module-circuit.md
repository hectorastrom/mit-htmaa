---
title: Final Project - Module Circuit
post-created: 2026-10-31
post-updated: 2026-11-23
---
# Circuit for an Ultrasonic Phased Array
## Precedent: non-phased array
Precedent from [this video](https://youtu.be/aBdVfUnS-pM?si=PuFrVHyFNDxLE1dQ&t=79)
![Circuit from video. Uses NE555 timer to produce a constant 40kHz square wave,
frequency-modulated by the low-passed audio-in. The L293DNE (4 half-H-bridges)
drives the speaker with high power (12V), while the LM7805 converts 12V -> 5V
for logic parts](pcb-precedent.png)

One viewer commented that 12V was very quiet, and that 24-30V faired much
better. 

## Precedent: BGA Serial->Parallel Driver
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

## Parts
- [D40P10](https://www.alibaba.com/product-detail/40KHZ-25khz-16mm-12mm-10mm-Ultrasonic_1601126592898.html)
  40kHz transmitters
- [74HC595D](https://www.digikey.com/en/products/detail/nexperia-usa-inc/74HC595D-118/763087)
shift registers 
    - (D package preferred for soldering)
- [74LVC1G14GW](https://www.digikey.com/en/products/detail/nexperia-usa-inc/74LVC1G14GW-125/946657)
logic inverter
- [TB67H451AFNG](https://www.digikey.com/en/products/detail/toshiba-semiconductor-and-storage/TB67H451AFNG-EL/16572546)
H-bridge to drive transmitters
- RP2350 XIAO (12 PIO state machines)
- Caps
    - [C3216X7R2A104K160AA](https://www.digikey.com/en/products/detail/tdk-corporation/C3216X7R2A104K160AA/513967)
    0.1uF bypass caps (1206, 100V), one per H-bridge
    - [EEE-FN1E101UL](https://www.digikey.com/en/products/detail/panasonic-electronic-components/EEE-FN1E101UL/12459663)
    100uF bulk cap
- VM (motor voltage) Amplitude Modulation
    - THT 2.54mm male pin header for VM supply
    - 2-3Ah 5S (18-21V) or 6S (22-25V) battery (for portability)
    - Using the "brake" mode (HI-HI) on the H-bridge IN1 and IN2

Audio is output over USB-C from iPhone, though VM power has to come from a
separate power source (such as a fixed PSU or 5S/6S battery).

## Design

> More on this in the Design page, which needs to be updated to reflect the new
> linear array design over the hexagonal bundle we were originally planning.

One long array, multiple rows. Number of rows controls vertical directivity,
while number of columns controls horizontal directivity. All transducers in a
shared column can be driven with the same signal (same H-bridge). Columns /
independently phased channels (IPCs) are updated at the same cadence from
multiple shift registers. 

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


