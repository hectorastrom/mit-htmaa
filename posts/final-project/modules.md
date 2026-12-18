---
title: Final Project - Modules
post-created: 2026-10-31
post-updated: 2026-12-18
---
> Lost? See the [root](final-project/index.md) page for an overview of how everything fits together.

# Ultrasonic Phased Array Module
This page describes the circuit theory, parts, and design for the ultrasonic
phased array **module**. As a reminder, the overall system is a composition of a
source board and one or more modules. The source module is responsible for power
and signal processing, while *the modules drive transmitters and compute phase shifts.*

{{group w=1 | 3D Renders of Final Board}}
![](3d-module-front.png)
![](3d-module-back.png)
{{end group}}

![Bare module boards, fabricated by JLCPCB](module-bare-board.png)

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
adjustable power supply. In deployment, the H-bridges are driven with a 
variable-duty-cycle VM signal. Each module takes VM in through the left socket,
uses it to drive its own columns, and passes it through the right header so we
can daisy-chain more modules.


## Design

We design our array to one long horizontal (column-length) array with multiple
rows. The number of rows controls vertical directivity, while number of columns
controls horizontal directivity. All transducers in a shared column can be
driven with the same signal (same H-bridge). Columns / independently phased
channels are updated at the same cadence by pre-loading them with a PIO each
25µs cycle then writing the bits simultaneously. 

> More on this in the [Design](final-project/design.md) page


## BOM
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
| PCB | 1 | $40 / 5 | $8 |
| **Estimated parts total per module** | | | **$49.07** |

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
[here](ROOT/kicad/final-module/place-cans.py). 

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

The final design files were exported using the [Fabrication
Toolkit](https://github.com/bennymeg/Fabrication-Toolkit), sent to Anthony for
review, then ordered on JLCPCB. 

---

# Assembly
A couple weeks later (Dec 13) and it's time to assemble. 

I'll admit that I was nervous to even start assembling and debugging these
boards, given that my whole final project hinges on their working. But, my hand
was forced when I realized that I had only two days left to build the whole
final project, with nothing but the source board complete and module PCBs
manufactured. I'm never one to be so careless with planning, but was totally
caught off-guard when I realized I had 48 hours to do this project instead of
the better part of a week.

The step that needed to be completed first was the mounting of the H-bridges and
caps, small components that'll need paste and hot air to be attached. While I
had once dreamed of using a pick-and-place machine + stencil for this operation,
it ended up being myself and a very unsteady hand.

I began by meticulously dabbing paste in the required areas, then carefully
descending the components into their places

{{group w=1/2 | Applying solder paste and placing the components on top}}
![](module-pasting)
![](module-parts-on-paste)
{{end group}}

We reflowed this paste at 310°C with low speed on the air. It took about 30s for
the first H-bridge + caps to reflow, and each subsequent one took only a couple
seconds as the board got up to heat. 

![Reflowing the
bridges](https://drive.google.com/file/d/1Ye_6e50e_25aDxunohbISmgIsNyIO6Hc/view?usp=drive_link)

The next step was to solder on at least 12 transducers. I ended up doing more as
it's easier to do things in bulk, and I hope I won't regret it in case I fry
this board (foreshadowing?). 

I used another of my PCBs as a back plate to support the transducers as I turned
the board to solder the back. 

{{group w=1/2 | Using another PCB as the back plate so transducers don't fall
out when I flip them over (left). Soldering the transducer legs.}}
![](board-back-plate.HEIC)
![](solder-transducer.HEIC)
{{end group}}

With those complete, I added the bulk cap, a trimmed 1N4001 diode, and the
header legs for my Pico W. 

I checked electric connections with the following procedure:
1. Probe for any VM + GND shorts
1. Probe for any GND -> all other legs (that are not GND) shorts 
1. Probe for any VM -> all other legs (that are not VM) shorts
1. Probe for shorts on adjacent leg pairs

With these stages completing inspection, I felt relatively confident to bring
this board to debugging. 

In total, (mostly complete) **assembly of this first board took 2.25 hours.** Little
tricks, like using the board as a back plate, or 

I'll return to solder the remaining transducers if things go well in the next
step. 

---
# Debugging

Debugging is another scary part of it all, since this is the part where things **don't
work**. The first thing I did was just to plug the Pico in and flash the [uf2
firmware](https://micropython.org/download/RPI_PICO_W/). I flashed my [`blank.py`](ARTIFACTS/week-9/wave-test/blank.py)
blinking light program from week 9, and was very jolly to see the light, indeed,
blink. 

![Blinking light
program](https://drive.google.com/file/d/1K8Ghm9Mnx-SSUr12puyfXGsTAqPD0hQy/view?usp=drive_link)

The next step, a big step, was to plug in my source board to supply 20V to the
module. The test here is whether anything explodes when 20V comes rushing in. If
things are going as planned, we want to hear or see **anything**.

Thankfully, that too *did not explode*. 

![Nothing exploded when we supplied 20V from the source
board](https://drive.google.com/file/d/1pV_SyqvVA6kAXF9pIAPShCWN2bpQQ86u/view?usp=drive_link)

Phew... Next step is to see if these transducers can do anything. For that, I
had Claude extend the [program from week-9](ARTIFACTS/week-9/wave-test/tune.py) that played a tune to just play a
single note across each channel individually. The program can be found
[here](ROOT/code/module-tests/all-12-tone.py). We flashed this program with
`mpremote run all-12-tone.py`. 

Even when just plugged into MicroUSB power (5V) on the Pico W, we were hearing faint
buzzing independently per channel. So it seemed like each channel was working,
but I'm very confused why we'd *hear **anything*** with only 3V3 power engaged
when VM is what powers all H-bridges? The best hypothesis is back-powering from
the VREF pin on the bridges which somehow supplies charge to the floating VM rail.

I then plugged in the source board to bring us up to 20V power to the bridges.
And when I did so I observed something **very strange**. When I power with 20V,
channel 7 plays louder than the past 7 channels, then 8 plays even louder, than 9 a
little quieter, and quieter yet until 11. It's like there's this **bump** in volume starting at
channel 7. It's **super** bizarre. 

I probed around for power, first measuring that we were indeed getting `19.8V`
to VM against GND, and `4.9V` to Schottky entrance. That dropped to `4.1V` at
VSYS, which should still be fine for the Pico W (it can power itself anywhere
from 1.8V -> 5.5V on VSYS). Strangely, I only measured `0.9V` at the `3V3` pin,
which meant something was wrong. I ignored this for now.

Trying to debug the abnormal channel 7 (or rather, abnormal channel 1-6 + 8-11)
behavior, I probed the voltage across the bypass caps next to each bridge. The
point of doing so was to see that each bridge was indeed getting the full `20V`,
since we knew that channel 7 must be. Everything seemed good, aside from U14
(CH10) seeing around 0V (short?). I kept going around to each bridge, until
suddenly **sparks flew**. I had shorted VM and GND at the cap next to channel 8.
Right after this shorted, I watched the USB intermediate restart, and bug out
requesting only 3V. I tried to unplug everything as quick as I could, but it was
at least 5 seconds until I got the main power out to the source board. 

I then did the even dumber thing of immediately plugging things back in,
figuring that "once the sparks were gone all should be good". Of course, sparks
like that can fry many components or even melt together traces, so this was not
a good idea. In doing this I realized I could not longer see the Pico W as a
board to flash in `mpremote`. Conclusion: the Pico W got totally fried. 

So I went ahead and replaced it, paying my respects to the brave astronaut who dared
go through round 1 debugging. 

It's unclear exactly what I should do next, considering how many things could
have been killed from that short, but I plan to go through the following
debugging checklist:
1. Inspect KiCad for problems with my layout that could have caused this

All without Pico plugged in:
1. Verify there are no shorts between 3V3, VSYS, VM, or GND by measuring the
   resistance between each pair
1. Inject current-limited (maybe 100mA) 1V to 3V3 net (VREF) and see if any
   bridges get hot
1. With board again plugged in, measure VM directly on the H-bridge. Use the GND
   pin opposite the VM pin to minimize the chance of shorts between probe tips

**KiCad**
The KiCad inspection did bear some fruit. In particular, it looks like U14
(CH10) which didn't show 20V across the cap has a faulty connection to it. This
passes design checks, but could be disconnected internally.

![Fragile connection between U14 bridge and its bypass
cap](u14-disconnected-to-cap.png)

Not having a bypass cap won't kill a board, as there are more caps around to
source, but it's a shame to see. 

**Electrical Probing**
No shorts between my power sources. I **honestly think** the biggest problem
with my previous tests was that the **Pico wasn't fully plugged in**. I didn't
realize the magnitude of force needed to push these headers together, so it's
very possible the Pico was just resting on top of the metal contacts leading to
unstable contacts.

I read about 50 Ohm resistance between all VM and GND pairs directly on the
bridge.

Hooking this up to a PSU, I limited to 9V and 5mA to begin with. It only pulled
2V and no current when I engaged the PSU, but this was just because the current
limit was too low for it to ask for anything. When I raised the current limit
past 30mA, I started to hear sound again. I brought this up all the way to 15V
35mA, where I heard clear sounds from most channels. This time around, I heard
something from all channels, with 4 being a little quiet and **7 and 9 making no
noise at all**. This makes me suspect that I fried 7 and 9 in the short. There
is no straightforward way to replace these bridges, as hot air to remove might
damage / remove neighboring components. Though it might not, as well. I'll leave
it as an option to replace these two, but with the majority fo the channels
working I figure I should cut my losses and proceed with this board. I'll make
another module before demo day that might have all functioning channels as well.

---
For documentation on the programming of the modules, visit [the firmware section](final-project/firmware.md).


---

# Artifacts

{{downloads}}
[place-cans.py](ROOT/kicad/final-module/place-cans.py)
[all-12-tone.py](ROOT/code/module-tests/all-12-tone.py)
[blank.py](ARTIFACTS/week-9/wave-test/blank.py)
[tune.py](ARTIFACTS/week-9/wave-test/tune.py)
{{end downloads}}

---

[Back to final project home](final-project/index.md)
