---
title: Final Project - Ultrasonic Phased Array
post-created: 2026-09-26
post-updated: 2026-12-18
---
![The Ultrasonic Phased Array](summary_slide.png "raw")

![Demo video](https://youtu.be/9r7gAwZ0clE)

# Overview

My HTMAA final project is an 12cm aperture ultrasonic phased array: a highly directional
speaker that can be electronically steered to play any sound over demodulated
40kHz ultrasound.

I now will break down how this all works, with links to other pages to learn more.

## System Overview
The system is a **source board** plus one or more identical **modules**.

- **Source board**: LCD touchscreen for steering and the power conversion (PD
  or barrel jack to `VM` and `5V`). Generates the clock line `SYNC` and data line `CMD`.
- **Module**: drives and assigns phase shifts to transducers. Composed of a Pico
 dev board, 12 H-bridges and 60 transducers. Each module is arranged into 5 rows
 x 12 channel columns. 

{{group w=1 | Source board next to a single module (3D render)}}
![](source-board-face)
![](assembled-module.png)
{{end group}}

Modules chain to each other, and the first one connects to the source, with six
lines: `VM` (20V), `GND`, `5V`, `CMD`, `GND`, and `SYNC`.

![Two modules connected by their six pin headers](connected-modules.png).

> The only limitation on the number of modules that can be chained is **power**
> and **noise**. Each module empirically draws ~7.5W, so the supply must be sized
> to power $N$ modules. Additionally, since modules are daisy-chained, there is a single path from 20V
> back to GND which passes through all modules. Thus, as modules further from
> the source board source power to drive their transducers, that can affect all
> other modules in the chain. This is largely mitigated by the use of short-term
> supply components in the form of bypass and bulk capacitors, but an overall
> better design is a **mecca** ground loop, where modules have their own 20V and GND
> connection back to source board. 

About the communication lines:
- **`SYNC`** is a 40kHz square wave used to synchronize periods across modules.
  It's a clock line: the "*beat of the drum*".
- **`CMD`** carries the steering target (x, z) and audio content shared in a
  single byte frame broadcast once per period. The first bit (MSB) starts at the
 rising edge of `SYNC`. This information is shared across modules.

The device is controlled with an LCD touchscreen with three menus: steering,
music, and settings. It takes a single USB-C cable to be powered, using a 30W brick. 

I'll now overview each part of the fabrication process of the array.

---
# Physical Design
> For more information on the enclosure, read [the design page](design.md).

The final assembled array is built of two modules and one source board. These
are mounted onto a 3D printed and laser cut enclosure. The enclosure is built
for the function of holding the modules in place, fixing the source board to the
opposite face so it can be controlled with a user away from the line-of-sight of
the beam, and an adjustable kickstand for usage at different heights. 

![Modules are held in place by clips fastened by M3 screws](module-clips.png)

![The source board is mounted on the back with M3 screws to the main ](source-board-mount.png)

![Adjustable kickstand, with four angles: 10°, 20°, 30°, 42°](adjustable-kickstand.png)

The enclosure is designed to hold just two modules, though could be trivially
widened along a single axis to hold more modules. 

---

# Electronics
> For more information on the electronics, read [the module](modules.md), 
> [week 12](week-12.md), and [source board pages](source-board.md).

## Source Board

The source board contains a LCD touchscreen, USB-C PD trigger to negotiate up to
20 V, a buck converter for a 5V rail for digital logic, an ESP32-S3 for control,
and a 6-pin header to connect to the first module in the chain.

![Assembled source board at the main menu page](source-board-face)

## Modules

Modules are designed as 12 channel phased array boards. The phased array is
functional with a single module, but **all characteristics of the phased array
(directivity, volume) are improved with the connection of more modules.** 

![Taking two modules out of the
enclosure](https://drive.google.com/file/d/1OkOXUsdHkZVk5pA6Ky_AAQkJ-yzZbjKB/view?usp=drive_link)

One column is five 10 mm transducers. This column is driven by one
[TB67H451FNG](https://www.digikey.com/en/products/detail/toshiba-semiconductor-and-storage/TB67H451FNG-EL/11568781)
H-bridge with a "staircase" signal: a square wave with an adjustable BRAKE
period in the middle. Bridges are driven by two separate GPIO pins which run
differentially except when in a BRAKE state. Each leg swings between 0V and
20V, and the transducer is connected between the two legs, so it sees the
*difference* between them:

| State | + leg | - leg | Voltage across transducer |
|---|---|---|---|
| High | 20 V | 0 V | +20 V |
| Brake | 0 V | 0 V | 0 V |
| Low | 0 V | 20 V | -20 V |

The transducer sees a +-20V differential swing, which makes 40Vpp overall across
each transducer.

We make great use of the PIOs on each Pico, which are fast co-processors on the
RP2040 MPU that can be programmed in assembly for insanely fast functions. In
particular, one PIO state machine is used to read the byte sent each period by
`CMD` (containing information about steering angle and sound content) and fetch
the correct phase delays across the entire array, while the other PIO state
machine writes those phase delays to each H-bridge GPIO. Whenever the sound
source, steering direction, volume, or settings are changed on the touchscreen,
the look-up table read by the `CMD` fetch PIO is rebuilt in <3s. 

---

# Firmware
> For more information on the firmware, read [the firmware page](firmware.md).

There are two separate sets of firmware: C++ on the ESP32-S3 (source board) and
MicroPython on each module's Pico. The source board is the leader and the modules
are headless followers, so everything the UI controls travels down `CMD`.

## Source Board

The source board is a PlatformIO project. [main.cpp](ROOT/final-array/source-board/src/main.cpp)
sets up the display and touch with the open-source
[LovyanGFX](https://github.com/lovyan03/LovyanGFX) library, then hands off to two
util files:

- [ui.hpp](ROOT/final-array/source-board/include/ui.hpp) draws the three menus and
  reads touch. A control never talks to the modules directly: it edits a shared
  `want` struct (angle, depth, volume, apodization, audio source) and calls
  `sourceChanged()`.
- [source.hpp](ROOT/final-array/source-board/include/source.hpp) turns `want` into
  `SYNC` and `CMD`. Both lines come out of the ESP32's **I2S peripheral** at a 40kHz
  sample rate: the word-select pin is `SYNC`, and the data pin is `CMD`, with each
  bit repeated four times so one byte lasts 3.125 µs. A task on the second core keeps
  the DMA (direct memory access) fed, so the CPU doesn't have to directly write
  the signal.
  
> Limiting the `CMD` signal to a byte is not necessary, but was a design decision
> made early to make transmission simple, robust, and reduce the size of
> constructed phase delay tables. If I had even one more week to work on this, the
> first thing I would do is expand the size of the `CMD` byte. 

In tone mode, the stream is a loop of periods carrying the steering angle (gate on)
alternating with brake periods carrying the volume and depth codes (gate off), which
is also how a tone gets its pitch. In music mode, the song is read in blocks from the
microSD card into a ring buffer, and each byte (one of 64 amplitude levels plus one of
just four steering angles) is sent as that period's `CMD`. Songs are preprocessed on a
laptop by [music_to_bin.py](ROOT/final-array/modules/music_to_bin.py), using the
amplitude levels from [dac_levels.py](ROOT/final-array/modules/dac_levels.py),
written as FAT32 `.bin` files in the card's root. Switching between tone and
music is announced with a marker byte so the modules know to rebuild.

## Modules

Both modules run the same
[array24_ui.py](ROOT/final-array/modules/array24_ui.py), and a tiny boot file
([left](ROOT/final-array/modules/left_boot.py) /
[right](ROOT/final-array/modules/right_boot.py)) only tells each one which global
channels (0..11 or 12..23) it owns. 

Each 25µs period is split into 32 **ticks**, defining the resolution at which we
can change the signal at each bridge. Raising the number of ticks will greatly
improve array performance at the cost of more memory. 

At boot, the Pico precomputes a table of 32 output
words for **every possible `CMD` byte** ($2^8$ total): the delay of each channel for that steering
angle (and focal depth), and when each H-bridge pin goes high, brakes, or goes
low. The overall size of this table is $32 \text{words} \times 4 \text{B}
\times 2^8 \text{rows} = 32 \text{kB}$
After that, no CPU is involved in playing sound: 

1. One PIO state machine waits for the `SYNC` rising edge, samples the 8 `CMD` bits, and
   pushes the address of that byte's table.
2. A DMA channel hands that address to a second DMA channel, which streams the 32
   words into a second PIO state machine.
3. That state machine writes one word to the H-bridge pins every 1/32 of a carrier
   period (a phase resolution of 11.25°), restarting at the next `SYNC` edge.

The command received in period $n$ plays in period $n+1$, so the latency is exactly 25 µs.
The CPU only watches which table is being played to pick up volume, depth, and mode
changes, and rebuilds the tables when they change. If `SYNC` disappears, (e.g.
if an upstream module disconnects) then the bridges are not driven. 

---

# Usage

The device is controlled with an LCD touchscreen with three menus: steering,
music, and settings. 

![UI
walkthrough](https://drive.google.com/file/d/1OKwMvKYXiXSzcMXr5f-dxN7hxXQIDsqf/view?usp=drive_link)

The steering page supports steering in the horizontal (X) axis and depth (Z)
axis. Horizontal steering is facilitated by linear phase delays across the
array, while depth steering is facilitated by quadratic phase factor to form a
hyperbolic phase delay across the channels. 

A five minute `.bin` music clip takes about 11.6 MB of storage, meaning we could store
approximately 700 five minute songs on the source board with an 8 GB microSD
card.

The settings page controls volume and toggles **apodization**, a reweighting of
the power outputs of channels to drastically reduce side lobes at the cost of a
wider main lobe. 

---

# FAQ
- **What does it do?**
  - The sound laser steers a tight ultrasonic beam to the direction specified
    on a touchscreen. This ultrasonic beam uses Square Root Amplitude Modulation
    preprocessing to replay arbitrary, audible sounds.
- **Who's done what beforehand?**
  - Joseph Pompei out of the media lab is a pioneer of non-linear acoustics,
    and synthesized vast theory surrounding parameteric speakers (speakers that
    operate in ultrasonic frequencies) as well as ultrasonic phased arrays.
    The main precedent for a constructed ultrasonic phased array resembling the
    design of my own is [Lucy
    Fauth](https://hackaday.io/project/159467-open-source-ultrasonic-phased-array).
    Ultrasonic phased arrays are also used commercially in medical
    imaging and brain computer interfaces, often with
    nanofabricated CMUT transducers or small diced piezo dies.
- **What sources did you use?**
  - A complete list of my references and similar work can be found in [the
    references page](references.md).
- **What did you design?**
  - I designed a modular ultrasonic phased array, consisting of a source board —
    a touchscreen UI for steering the beam and memory for storing and
    replaying audible sounds — and one or more modules — boards to compute phase
    shifts and drive each transducer. I also designed the enclosure. Everything
    was assembled by hand.
- **What materials and components were used?**
  - Complete BOMs can be found in [the module page](modules.md#bom), [the source
    board page](source-board.md#bom), and the [physical design page](design.md#bom)
- **Where did they come from?**
  - Materials were available in the MIT EECS EDS (Electronic Design Studio) or
    otherwise ordered from digikey and Alibaba. Notably, the transducers
    were ordered in bulk from Alibaba, and the module PCBs were fabricated by
    JLCPCB.
- **How much did they cost?**
  - Please refer to the BOM of each system. To summarize, each module costs
    $50, the source board costs $35, and the enclosure costs $25. In total, the
    final built array cost **~$160**. 
- **What parts and systems were made?**
  - All boards were designed by myself, and the source PCB was fabricated in
    EDS out of a single piece of FR1-Cu stock. The module PCBs were made by
    JLCPCB. All components used are stock and widely available, just assembled
    in interesting ways.
- **What tools and processes were used?**
  - Milling for creating boards, soldering + reflow for mounting components,
    laser cutting and 3D printing for the enclosure, and embedded programming of each device.
- **What questions were answered?**
  - What is the quality of sound that can be played over ultrasound using
    off-the-shelf 10mm transducers? How precise can an ultrasound beam become
    from 24 independent channels, placed at a 5mm pitch, stacked into 5 rows?
    Can a phased array be controlled entirely using $4 microcontrollers, or do
    the speed requirements demand an FPGA?
- **What worked? What didn't?**
    - **WORKED**: Tones and complete music played using ultrasound, rudimentary steering using
      electronic phase delays, focused column of sound felt when physically moved, functional and
     intuitive UI.
    - **DIDN'T WORK**: Precise and predictable electronic steering to a target, low
      distortion music playback.
- **How was it evaluated?**
    - Audibly, using both microphones and human feedback. For **steering**, I would ask peers to
      stand at various distances from the array (0.5-3m) and ask them to show
      with their hands where they detect the beam of sound traveling. I would
      compare this against where I expect. For **audio**, I would compare the
      quality of the sound from my MacBook speakers (expected) against that of
      the phased array. Thus, all evaluation of performance was subjective. 
    - If I had more time, I would build a small evaluation board consisting of a
      microcontroller, accelerometer, and 40kHz receiver which could be dragged
      around in the field of the phased array. This would generate a precise
      plot of 2D position in space against amplitude of sound to get a clear
      view of the directivity of the speaker.
- **What are the implications?**
  - First ever reproducible and modular design of a phased array that anyone
    with maker shop access can build. Contrast to prior designs which require
    specialized components (custom transducers, [high voltage
    BGAs](https://www.microchip.com/en-us/product/hv583)), knowledge (FPGA
    programming) or processes (micro soldering).
