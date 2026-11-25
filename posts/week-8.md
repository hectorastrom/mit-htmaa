---
title: Week 8 - Input Devices
post-created: 2026-10-31
post-updated: 2026-11-04
source: https://academy.cba.mit.edu/classes/input_devices/index.html
---
![Cyclops to follow you around and his accompanying brain](final-result)

The goal of this week was to create an embedded project using a microcontroller
and a sensor. This is back in territory I am comfortable with. Excited to see
how learnings from past weeks will help me here. 

{{hide}}
### Peer highlights
This section is meant to highlight some of the projects from this week that
other students in the class made that I found to be *astonishing*. 

1. 
{{end hide}}

## Learnings

---

# Planning
One desire for my final project is the ability to track a person to direct the
beam toward them. I also want a GUI to orchestrate path planning, such as a
back-and-forth sweep, for routines to demonstrate the phased array directivity. 

There are so many cool devices we could possibly work with, from vector magnetic
sensors (IMUs), capacitive touch and proximity sensors, and biosignal sensors
(PPG). This is the type of work you could spend all 12 weeks of the class doing,
and still have barely scratched the surface on what to try.

## Camera vs. ToF
My vision for this device is a cyclops with an "eyeball" that follows a person
around. This eyeball will be the main sensing unit, which could either be a
camera (the
[OV5640](https://www.digikey.com/en/products/detail/seeed-technology-co-ltd/114993115/21277047)
with an ESP32-Sense) or an array ToF sensor (like this 
[VL53L5CXV0GC](https://www.digikey.com/en/products/detail/stmicroelectronics/VL53L5CXV0GC-1/14552424)).
The camera I **know** will work, but in some regards feels like a *brute-force*
solution since I don't necessarily need all that information. The ToF array will
be more of an experiment to get working, as its FOV is up to 65° so it will
require panning over a space to get the nearest object and track to that. ToF
will not be able to handle multi-subject tracking, tracking of a person not
closest in frame, nor a native GUI for path planning. So while the ToF feels
more "purpose-built" and "minimal", I expect I'll have a less enjoyable time —
and less performant device — by using it. 

In addition to positional tracking, I also need information about range for beam
forming. This can be obtained, with no additional hardware, using an occasional
ultrasound ping. After all, one of the core uses of ultrasound T/R is proximity
detection. So at the start of tracking phase we can direct the beam X/Z toward
the person, then estimate Y (depth) using the ultrasound ping. Thereafter, we
keep a running estimate of depth based on person scale in frame, until a new
person is to be found. An easier alternative is to use priors over size, such as
average human height or inter-pupillary distance, as a grounding value for depth
from camera alone. In this build, this is what I'll use. 

Choosing to use the ESP32-Sense is a binding decision for the final project.
Either the ESP32 will usurp the RP2350 as the main control unit (for generating
phase-delayed PWMs for each transducer) or we will need to build an SPI link between
the information in the ESP32 (like person location and updates required to each
phased array) and the MCU driving the transducers.

I haven't sufficiently confronted this decision of microcontrollers, so I ought
to take this time now to compare the specs of the devices I have available. 

## Comparing Microcontrollers for Final Project
I asked Claude to compile information about each possible microcontroller Neil
has spoke about in class. In particular, we want our microcontroller to be high
clock rate (for 40kHz square wave generation across multiple time-shared
transducers), many pins, available breakout board, and an extra niceties.
Processing power does not matter for anything except the tracking system, which
I'm growing convinced should be separated from the phased array controller so
function is isolated. 

| Chip (dev board) | Core | Clock | Standout for this job |
|---|---|---|---|
| RP2040 (XIAO RP2040) | 2× Cortex-M0+ | 133 MHz | 8 PIO state machines |
| RP2350 (XIAO RP2350, Pico 2) | 2× M33 | 150 MHz | 12 PIO state machines |
| ESP32-S3 (XIAO ESP32S3 Sense) | 2× Xtensa LX7 | 240 MHz | LCD_CAM and I2S parallel output, camera |
| ESP32 classic | 2× LX6 | 240 MHz | I2S parallel output |
| ESP8266 | 1× Xtensa | 80 MHz (160 overclocked) | little |
| nRF52840 (XIAO nRF52840) | M4F | 64 MHz | PWM-with-DMA, but only 4 channels |
| SAMD11C | M0+ | 48 MHz | timers, very few pins |
| ATtiny (1-series) | AVR | 20 MHz | tiny and cheap |

The RP2350, with its 12 PIO state machines (ultra-fast, assembly-programmable,
memory-less coprocessors), is the compelling choice for the phased array
controller. The XIAO breakout board for the RP2350 has 11 digital output pins,
so we can use 11/12 of our PIOs. Each one of these PIOs can be hooked up to a
shift register, like this
[74LVC595AD](https://www.digikey.com/en/products/detail/nexperia-usa-inc/74LVC595AD-118/1692642)
which operates at 3.3V and effectively splits 1 GPIO pin into 8, so we can
control 4 (if we drive IN1 and IN2 manually) or 8 (if we use logic inverters).
There's a timing question here, which I should take the time to address.

### Transducer Timing
Each transducer is driven by a 40KHz carrier wave. That wave has a period $T$,
with $360\deg =2\pi$ of phase shift within that period. Each period is $25\mu
s$, so one degree of precision within that period is $25 \mu s / 360\deg =
69.4ns$ per degree. 

The frequency we need our shift register (and MCU) to operate depends on the
resolution of phase shift we want — the number of bins a square wave could fall
into. We communicate with the shift register over SPI. 

TODO: 

---

# PCB Design
Since this project called for the XIAO ESP32-S3, I needed to add some more XIAO
symbols and footprints to KiCad. I followed this [FabLab
guide](https://fabacademy.org/2026/labs/zoi/xiaolibfix.html). I followed the [XIAO ESP32-S3
documentation](https://wiki.seeedstudio.com/xiao_esp32s3_getting_started/) in
setting up the board. The ESP32-S3 connects to a separate "Sense" board,
containing a mic, camera, and MicroSD. I didn't need to add a separate
symbol/footprint for this since it mounts the ESP32-S3 directly using a very
dense connector at the bottom of the board.

{{group w=1 | XIAO ESP-S3 and Sense module pinouts}}
![](esp32-s3-pinout.png)
![](sense-pinout.png)
{{end group}}

Aside from controlling a camera module, we want this board to drive a servo. A
small servo is easy to drive, requiring 3 pins: 
1. 5V power (red)
2. GND (brown)
3. Signal line (3.3V GPIO) (yellow)

In addition, it's good if we add a 100uF bulk cap from 5V to GND. 

I found this
[MG90S](https://www.electronicoscaldas.com/datasheet/MG90S_Tower-Pro.pdf) in
EDS, which I'll use. Using a servo limits us to 180° of rotation, but avoids
having to use an H-bridge and (more annoyingly) external power source. This
whole device should work from a standard USB port. 

So this PCB is dead simple: 
1. ESP32-S3
2. 3 pin header to plug motor onto
3. 100uF bulk cap
4. On/off button ([link](https://www.digikey.com/en/products/detail/aratas-formerly-omron-components/B3SN-3112P/27856))

I have to suppress the voice in my head that says "simple is lame," in favor of
something that'll actually work (unlike my ambitious [week 6 board](week-6.md)). 

## Schematic

![Completed schematic](completed-schematic.png)

The schematic consists of the XIAO wired `D0` to the signal pin on the servo (header) and
`D1` to the button that will toggle power. We also connect `5V` power (sourced
from USB-C connection) to the header. I add no-connections almost everywhere,
including the internally-jumped GND pins in the XIAO.

The ERC passed on the first try.

All of KiCad was much easier this time around, due to the fact that the board is
OOMs simpler and I have done things at least once this time. I always think of
skill acquisition / mastery as a process of diminishing returns. Your knowledge
is this rough landscape of hills and valleys, and practice is like a high grit
sand paper (the size of the world) rubbing across it. On a first pass, most of
those mountains will drop to 1/4 of their size, and everything will look much
flatter. Subsequent passes won't do as much, so it's *really* important you do
those first five passes or so to consider something settled. For PCB design,
this was pass two. So it was definitely still unnatural, but I was no longer
flying in the dark. Turns out my notes from [week-5](week-5.md) were actually
super helpful!

## Layout

Referring to my notes from week 5, the first thing we should always do before
laying out the PCB is to define our design rules. Otherwise, we'll work against
ourselves by drawing traces too small or tightly packed. For this time around, I
had the joy of designing a small board, so I figured I'd make it as quick to
manufacture as possible. One big learning from [week 6](week-6.md) was that we can
*dramatically* reduce milling time by setting all clearances (e.g. trace to
trace separation, and trace to copper GND zone clearance) to `0.8mm`, so that
the `1/32in` endmill can fit between them. We want to maximize the amount of
work that this big and fast endmill does. We'll still need the `1/64in` endmill
for the (mostly unused) XIAO pins, which are tightly packed. 

I referred to week-6's design rules, but updated the clearance to `0.8mm` where
I could.

{{group w=1 | Design rules of our Bantam mill, with clearances increased to
0.8mm for the 1/32 endmill}}
![](constraints.png)
![](netclass-rules.png)
![](copper-zone-rules.png)
{{end group}}

This layout was easy to configure, and required zero jumpers and only 1 layer.
It's something we'd usually breadboard, but in the spirit of reproducibility and
building something for a single function, it's a good idea to make a PCB. 
![](completed-layout.png)

The only weird thing I had to do to pass the DRC was add a custom
clearance exception for the XIAO. This was done using a Custom Rule, which
Claude generated for me.

![](custom-design-exception.png "w=1/2")

It's pasted here:
```
(version 1)
(rule "XIAO pad clearance"
  (constraint clearance (min 0.4mm))
  (condition "A.memberOfFootprint('U1') && B.memberOfFootprint('U1')"))
```

This simply defines a rule with a name, sets a constraint on the clearance to be
below the `0.8mm` we've defined globally, but high enough so it fits the XIAO
spacing, and then applies that conditionally to any footprints named `U1` on
both layers (both layers is unnecessary).

## Milling
After gently reminding myself how to use the Bantam mill (by reading my previous
week's work!) I got the job setup. In fact, it's going in the background while
I'm writing this!

As a reminder: 
1. Turn on the machine
2. Load a Copper-FR1 sheet, if one isn't already there (previous students had
   left one for me this time :D)
3. Insert the `1/64in` endmill if needed for the job (you'll know because regions
   that can't be milled will appear red)
4. Upload the `F.Cu`, `Edge.Cuts` and `-PTH.drl` files to the job
5. Mill only your job
6. Swap the tool to the `1/32in` endmill halfway
7. Vacuum, then carefully remove your board

![My job loaded next to those of other students](mill-jobs.heic)

Milling took less than 15 minutes and worked flawlessly.
![](mill-done.png)

![All my parts collected, ready for soldering](all-parts-for-pcb.png)

## Soldering
First step was to add missing 3D models to help guide me

![Adding a 3D model for my button component](button-3d-model.png)

Here's our board!

![Complete 3D model for soldering guide](pcb-3d.png)

I immediately made some errors when soldering. First, I shorted `GND` and `D1`
by attaching the button on at a 90 degree angle (internally it bridges two pins
on each side). The other error I made was (probably) soldering the cap too far
left (on the ground pad) such that the long pin that runs under the cap that I
soldered to `5V` also was in contact with the ground pad.

So it's back to the heat gun, which totally destroys the board. Even with this
simple board, I manage to decimate it. 

![](heat-gun-board.png)

Realistically, I don't even *need* to attach the switch NOR the capacitor. The
bulk cap is good to have around, and probably will make the servo work better.
The switch, however, was a total needless complexity I added because I thought
it'd be nice to have something that I can toggle with. The whole while I knew
that unplugging the USB-C was probably the easier and better solution
(especially given that the board will be *fully encased* at deployment and the
button will therefore be inaccessible). I have only a few more hours to work on
this before presentations tomorrow, so I am going to skip soldering the button,
try again with the cap, and solder the XIAO. 

This post is not written totally chronologically. Much of the soldering and
electronics was done concurrently with the CAD. And now, while I'm back at home
and can't solder, I intend to code the camera for facial detection (honestly probably the **most important**
part of this week anyway). 

### Problems
We already discussed the problem of soldering the switch backward and shorting
under the cap. We removed those components with the heat gun. That wasn't all,
though. Having now decided that I don't *need* the bypass cap or switch, I just
wanted to solder the XIAO on (header pins already connected). I soldered only
the 4 pins I needed for the XIAO:
1. 5V
1. GND
1. D0
1. D1

I then tried to plug it into my computer to flash some code I had wrote last
night. But the XIAO wasn't being detected as a USB device. The USB by the RST
pin was just flashing red. So there was a suite
of possible problems: my first hypothesis was that, by not insulating the back
of the XIAO, I was grounding an `EN` pin on the backside of the XIAO against
`GND`. It's *pretty unlikely* that this would happen, given that we **did** mill
out pads for the back pins to isolate them. But the red flashing had me
convinced. Right as I was about to heat gun melt the whole thing, I figured I
should ask Anthony. He thought the culprit was more likely that I *had my servo
wiring backwards*. 🤦‍♂️. It's quite embarrassing missing something so in your
face. While I was designing my PCB, the header of course doesn't care whether
it's pin ordering matches that of the Servo, which turns out to be
Signal-5V-GND. I did the opposite: Signal-GND-5V. So we fixed this with some
jumpers that swapped the ordering, flashed the code, and saw it *kinda* working? 

![Glitchy servo, but at least it
moves](https://drive.google.com/file/d/1vkL75Gx9WLjofKYgZ1ULlMI1NbtIO-Ss/view?usp=drive_link)

Why's it jittering so much? And why does the USB connection request keep
flashing on my Mac screen? Something is not right. 

Two problems could remain: one is the lack of bypass cap. Surely my computer
would provide a stable enough current for a free-spinning servo (no load) moving
slowly, right? Well, maybe not. The other problem was that my XIAO kept suddenly
disconnecting, until one minute the servo just stopped and the XIAO died. Hmmmm.
Perhaps the original cable flip, or the imbalanced servo load, had just fried
the XIAO. That's what Anthony suggested, at least, and I was inclined to believe
him. 

That meant replacing our XIAO. Since I only soldered 4 pins, 2 on each side, we
could use two soldering irons and a tweezer lifting on the XIAO to remove it. 

![Back and ground zero?](unsoldered-xiao.png)

And just to be safe, let's re-add the bypass cap so there's no funny business
around. 

Plugging this new XIAO in, our Mac detects it! And when I flashed the code to
control the servo, we saw success!

![Working servo, now with a bypass cap, correcting wiring, and new XIAO](https://drive.google.com/file/d/1nyv1egMkmwyARmUtjnsNciidfYbGsjLn/view?usp=drive_link)

> I went ahead and flipped the header error in my KiCad file, so someone else
> can use these files later. 

---

# Coding
## Setup
Here is the PIO configuration
```
[env:seeed_xiao_esp32s3]
platform = espressif32
board = seeed_xiao_esp32s3
framework = espidf
```
{{later Nov 4 | Because I later wanted to use the Arduino built-in libraries for
the camera, I ended up abandoning platformio in favor of the Arduino IDE for
this week. There was enough setup even there, that I just didn't want to be bothered.}}

We select the `espidf` framework ([info](https://github.com/espressif/esp-idf)) to give us access to the
[esp-dl](https://github.com/espressif/esp-dl/tree/master) library. This library
contains small models, such as for person-detection, that we can run on the ESP.
They're extra optimized: models come INT8 quantized, dual-core is supported for
Conv2D, automatic usage of the ESP's LUT8's where possible (v fast look-up-tables, like our
FPGAs are made of), and intelligent memory allocation to get as close to chip as
possible (most important). While there's nothing stopping us from writing our
own for-loops with a model we train on my MacBook and weights we quantize with
another script (as I know Neil would appreciate), this method will be both much
faster (which *really* matters for me this week) performant. 

> Very strangely, the XIAO ESP32-S3 with the camera (sense) board attached was
> getting *very hot* to the touch plugged in to USB-C, even before I had flashed
> something on to it. This is *not* a XIAO I have soldered onto one of my shotty
> PCBs and thus shorted something — this is straight out of the factory lying on a
> table! 
> 
> This only happens when the camera module is attached. I'll give it the benefit
> of the doubt and say that there might be some *hefty* program left in the
> Flash there that we have to overwrite, which is causing it to heat up. If this
> issue persists after flashing our own code, then I may have to swap out the
> module. 
> 
> Actually, this seems like a known problem which can be [ameliorated in
> software](https://wiki.seeedstudio.com/xiao_esp32s3_camera_usage/#ov5640-heat-optimization) 

The models we eventually want to use are the [human face detection
models](https://github.com/espressif/esp-dl/tree/master/models/human_face_detect),
which run at ~40ms inference (~25Hz). This is plenty fast for what I need. 

But before we use those models, I want to try the simplest program I can so we
can *spiral develop.*

## Testing the Camera

The [XIAO ESP32-S3
page](https://wiki.seeedstudio.com/xiao_esp32s3_getting_started/) contains the
instructions and sample code to initiate the camera. The web streaming program
page is
[here](https://wiki.seeedstudio.com/xiao_esp32s3_camera_usage/#project-ii-video-streaming). 

The **Video Streaming** section had sample Arduino code to stream video over
WiFi to a local IP on your Wifi. It's unfortunately all in Arduino (no espidf
version), which I thought didn't support face detection. But I just kept
scrolling in the guide and found that the libraries used have some built-in face
detection. I don't love the interface it's done through, which seems to obscure
the underlying methods that run it. It also runs over web-server, which limits
viewing to my iPhone (more on that later) and is super laggy. I would rather
this run over USB. It also meant I had to develop in the Arduino IDE, so all
that talk in the previous section about `platformio` can safely be ignored.

All those complaints aside, getting streaming working *just using the Arduino
example code Seeed Studio made* was an onerous task. It took several hours, with
the following *orchestra* of debugging steps that made it happen:

**Debugging the CameraWebServer Example Code**
1. Missing ESP32-S3 boards > Find and download from Espressif
1. Configure Board correctly in Tools:
    1. Board: XIAO_ESP32S3
    1. PSRAM: OPI PSRAM. This is where Camera buffers go, so it's **very important**
    1. Partition scheme: Maximum APP
    1. USB CDC On Boot: Enabled (for serial to write to the right place)
![](board-tools-settings.png "w=1/2")

1. select the right camera in `board_config.h`
1. Use iPhone hotspot (permission block on home and school WiFi)
1. Rename iPhone to lowercase so hotspot only has ASCII chars (no spaces, no ')
1. View webserver from iPhone not Mac on hotspot (traffic ig isn't forwarded?)
1. Upload file in bootloader mode (holding down B on XIAO, plug in cable, then
   release after 1s)
1. Manual reset upon upload
1. Wifi connecting..... so I toggled hotspot on>off>on which got it connecting
   instantly

Alllllllllll of that, to produce this image which will surely go down in
history:
![One of the first frames I could download from the camera](success-camera.jpg)

Reflecting here: it's honestly **crazy** how hard it is to make something like
this work, even in 2026. In my FPGA class, we've been given lots of supporting
code (which we've written parts of) to interface with a OV5640 camera and upload
it over HDMI to a screen. This was a massive process, but that's at least *to be
expected* when all the logic is being configured bespoke for the task, from
scratch. ESP is this giant development environment with so much open-source
work, that I figured getting a camera set up and streaming over USB would be a
`git clone` and `upload`. Even when I *didn't write any code*, merely using the
hardware a device shipped with was so difficult. I guess this is why I've stuck
with ML and cushy computers for this long.

## Driving a Servo
While the servo posed lots of electronic issues, the code for it was
straightforward. One Google search, enhanced by Gemini, for a "Arudino IDE code
for driving a Servo with an ESP32" gave me the code here
[main.ino](/ROOT/ServoTest/main.ino). This code selects the D0 pin on the XIAO
as the servo pin, then uses the [ESP32Servo
library](https://madhephaestus.github.io/ESP32Servo/classESP32PWM.html) to
produce a PWM that drives a servo from 0-180° and back, infinitely. 

## Camera over USB
Since I was **super short** on time, I tasked Claude with generating code that
will send the camera feed over USB, rather than WiFi (which was being so flakey
and annoying). This has the added advantage that we can now use our MacBook's
processor for OpenCV (face detection) and just stream back the servo commands to
the XIAO. 

Claude, the man, one-shot this. There are no additional dependencies. In my
limited inspection, I understand it removed the Wifi and HTTP dependencies of
the CameraWebServer app, streams each frame + magic marker over USB as
individual bits. 

Check it working!
![Working stream to my Mac over USB from ESP32-S3](https://drive.google.com/file/d/1_-Qmj3ovqwtMKKlNreThtmToAaHEjGav/view?usp=drive_link)

## Face Tracking
We can now do face tracking within OpenCV Python, run on my mac from the stream
produced by the XIAO.

![Function facetracking using OpenCV Python from the ESP32-S3 Camera
stream](https://drive.google.com/file/d/182E0zmCDM1ToCiBB49Ah-fvQ22kpKu0L/view?usp=drive_link)

{{hide}}
## Control Loop

I didn't have time to complete this, but here's how I would create the control
loop to have the cyclops follow the person.

We want to keep the cyclops camera centered on the person, with a single axis of
rotation, limited to 180 degrees. The difference between the bounding box center
horizontally and the center of the frame is the error signal (`error`) that drives our
control loop. We want to drive this error to zero. This is a classical control
problem, and can be solved in a variety of ways. 

For example, we could have a basic proportional (P) controller, where the output (`out`)
is an amplified reverse error signal: `out = -K_p * error` (the negative is **very
important** here). My bet is that this would work for our cyclops, but the
movement isn't great (overshoots, will oscillate and never settle).

A better control (there's levels to this) is a PD controller, which
stands for "proportional-difference". This adds a difference term, which
measures, per time-step, the difference between the previous error
(`prev_error`) and the
current. A higher current error than previous indicates we're overshooting, so
we want to move back. We can package this controller as:
```python
def PD(K_p, K_i, )
proportional_term = -K_p * error
```
{{end hide}}

--- 

# Enclosure design
## Enclosure Design
I sketched these designs up at the start of the project, which it's now my turn
to CAD.

{{group w=1 | Hand drawn design}}
![](sketch-design-overview.png)
![](sketch-base-plate.png)
![](sketch-cyclops-top.png)
{{end group}}

## Measurements
The servo measures `12.32mm x 22.87mm x 32.87mm` with my caliper. The top gear
is `4.8mm`. On one `12mm` end,
there's a cutout for the three parallel cables that needs to be accounted for.
From the bottom to the top of the tabs for screw holes is `20.95mm`. These
tabs are `2.54mm` thick. So from the bottom to the screw hole tabs is `18.41mm`. 

Camera is `5.56mm` deep (around `3.52mm` excluding backplate) and `6.96mm`
diameter at widest circle. 

The PCB is `27mm x 44mm`.

I turned these measurements and my freely chosen design lengths into a set of
user parameters for Fusion.

![](user-params-fusion.png)

## Press-Fitting the Servo
We want the servo to turn a load reliably. So I need a way to fasten my servo to
the rest of the enclosure. The servo is fitted with a `4.8mm` gear on top, with
an M2 screw hole in the middle. My idea for how to attach the servo to the load
is to make a slightly-too-small hole for the gear, press the gear hard into it
so the metal threads make their own slots, then add an M2 screw so it doesn't
move vertically. I printed some test pieces for this.

![Trying different press-hole sizes](45-to-465mm-holes.png)

To attach these, I have to press with quite a lot of force. It leaves little
plastic cutouts where the gears go.

![](gear-indent.png)

> Side note: I love this process of rapid prototyping with a 3D printer. Just
> have an idea for a mount and test it in 2s!

We should not go any less than `4.65mm`.

![Even 4.65mm was a tight fit, so we'll call it
there!](trying-on-gear-mounts.png)

## Base
The base is the part that holds the servo, fixed in a tight container, and
attached to a freely-spinning top plate. This freely spinning top plate is
surrounded by a cylinder of walls, and supported vertically around the edges (so
there isn't any roll). These are printed separately. The base will then be
fastened (in a way I haven't yet thought through) to the top "bullet-shaped"
cyclops body. Fixing these could maybe be done with pins and pin holes or clamps around
the outside.

![](base-plate-cad.png)

{{later Nov 3 | I printed this base plate out, but realized later that I should inset the
pin cylinders slightly (they were previously *right* up to the edge) so the
cyclops can tuck them inside without being cut right at the edge. So I inset by
`1mm` and reprint this spinning plate.}}

{{later Nov 3 | I also realized I shouldn't put a pin on the flat top of the
circle, since that pin will be much farther from the circular edge than any of
the other pins. I had to redo the Path Pattern that generated the pins to avoid
this region}}

![](avoiding-flat-region-path-pattern.png "w=1/2")

{{later Nov 3 | Also realized I should really move that slot for the wires in
more so it's actually inside the cyclops}}

![](moving-in-wire-slot.png "w=1/2")

{{later Nov 3 | Also also realized I didn't leave room for the servo wires to
stick out on one side, so I added a cutout}}

![](servo-wire-cutout.png "w=1/2")

## Cyclops

To make the cyclops "bullet" head shape, I intend to revolve a spine following a
curve to the center of the base plate, configured to the height of `4"` total
(arbitrary). 

![Designing a side profile spline of the cyclops body](pre-revolution-spine.png)

A first pass at this made a *very* sharp bullet, that didn't quite match the
body I was imagining. 

![](sharp-bullet.png)

There's no way to filet the top (Fusion doesn't recognize clear edges to this
geometry), so I need to modify the side profile sketch until this looks right. I
just dragged up the spline so the flattening happens much later.

![A friendly curve](cyclops-body-revolve.png)

Into this I need to cut a slot for the camera, as well as some mechanism inside
to fasten the PCB with. I also want to emboss icons for the eyebrow and mouth. I
had Claude generate an SVG from the mouth and eyebrow drawing so that I could
insert it as a logo in Fusion, and it did a good job!

{{group w=1/2 | Cyclops mouth and eyebrow SVGs generated by Claude}}
![](cyclops_mouth.svg)
![](cyclops_eyebrows.svg)
{{end group}}

I project a tangent plane to the face of the cyclops body, add the SVGs on a
sketch on that plane, then use the Create > Emboss tool to bring them out a
couple mm from the body.

![Just look at that mean mug...](cyclops-face.png)

The camera cutout is `0.05mm` smaller than the widest portion of it. I'm hoping
the PLA will have some compliance that'll let me push it into that tight hole,
but `0.05` on plastic against fragile plastic might be a bit ambitious. 

Quick check: 3D printer should still be able to manufacture all of this without
support because angles are shallow, things happen circularly so we can bridge
if there's ever anything too steep. Added some filets to eyebrows and mouth so
those angles are also less steep.

Before printing all 3.5 hour parts, I would like to test the camera and servo insertion at
a couple different sizes to make sure that's all sound. 

![](camera-mount-test-pieces.png)

The largest camera mount (`0.05mm` ABOVE the measured `6.96mm` camera width)
turned out to be a nice, tight snap-fit. I'm glad I printed many versions! The
servo mount worked, though printing it made me realize I should leave more room
on the length so that the complete servo with its wires sticking out can be
stuck in for the first time without damaging the wires as much.

![](test-piece-selections.png)

Completed Fusion model (*click to view*):

{{fusion https://mymit81.autodesk360.com/shares/public/SH28cd1QT2badd0ea72b843a763eeb845c9a?mode=embed}}

## Prints and Problems
![](prints-complete-1.png)

The prints came out with three big problems:
1. The camera doesn't fit in the eyeball, since the reach of the camera wire is
   too small such that the board / XIAO block it
![Observe that the camera doesn't go past the board, so how would we insert it
into the tight hole we cut into the Cyclops?](camera-reach.png)
2. The servo is misaligned, because the center of the servo base **is not**
   actually where the servo gear is centered
3. (small) I left no space for the USB-C cable to exit the body

1 was "solved" with an ultrasonic knife to the face. This left a bigger slot
where I could (in theory — I didn't have time) just tape the board so that the
camera peaks out. 

![](Ultrasonic-face.png)

2 was solved by measuring that offset, and reprinting the base (actually got the
measurements right first try!!!!)

3 is solved by not putting the body all the way down on the support pins, to
leave a little room for the cable to exit. 

---

# Result / Reflections
I won't have time to write this fully now, but I was unable to finish what I set
out to do. Many components are there: I have a fully working enclosure, PCB,
code to drive a motor, and code to track a face. But it's not integrated, and
integration is not to be understated. So I wouldn't claim I was exactly *close*
to being done.

This week had a lot a lot a lot of problem. Each one was solved by the end, but
the frequency at which they came up was too much to finish. Setting up a camera
was a surprisingly inelegant process, so I'm not even sure I want to include
this in my final project. More reflections on learnings to come...

TODO: 

---

# Other work
## Website improvements
- Fix unit conversion to detect fractions like `1/32in` and `1 1/8in`
- Break final project planning page into sub links
- Turn link highlighting for posts (links to `.md` files within other md files,
  or links to posts on main page) into a block highlight (e.g. [week-1](week-1.md))

## Final project updates
More considerations toward the circuit design (especially with regards to shift
registers and time sharing of a PIO). This week was also progress
toward the tracking portion of my final project. 

---

# Artifacts

{{downloads}}
[ServoTest.ino](ROOT/ServoTest/main.ino)
[CameraUSBStream (folder)](https://forge.cba.mit.edu/863.26/hector.astrom/src/branch/main/week-artifacts/week-8/CameraUSBStream)
[CameraWebServerFixed (folder)](https://forge.cba.mit.edu/863.26/hector.astrom/src/branch/main/week-artifacts/week-8/CameraWebServerFixed)
[face-tracking firmware (folder)](https://forge.cba.mit.edu/863.26/hector.astrom/src/branch/main/week-artifacts/week-8/platformio/face-tracking)
[esp-camera KiCad (folder)](https://forge.cba.mit.edu/863.26/hector.astrom/src/branch/main/week-artifacts/week-8/esp-camera)
{{end downloads}}
