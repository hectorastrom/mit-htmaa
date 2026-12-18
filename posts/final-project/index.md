---
title: Final Project - Sound Laser Planning
post-created: 2026-09-26
post-updated: 2026-12-18
---

# Map

Wondering where to look first? Here's a map! Hover over each section for links
to the relevant pages. 
{{start HTML}}
<div class="treasure-map">
<img src="assets/img/final-project/index/treasure-map.webp" onerror="this.onerror=null;this.src='posts/final-project/treasure-map.png'" alt="Treasure map of the project">
<div class="spot" style="left:35%;top:68%;width:27%;height:30%"><span class="spot-cap"><b>Circuit Island</b>The source board and module circuits.<a href="weekly.html?post=final-project/source-board">Source board</a><a href="weekly.html?post=final-project/modules">Module design</a><a href="weekly.html?post=final-project/integration">Integration</a></span></div>
<div class="spot" style="left:4.5%;top:67%;width:26%;height:25%"><span class="spot-cap"><b>Theory Ville</b>Phased arrays, interference, and non-linear acoustics.<a href="weekly.html?post=final-project/theory">Theory</a></span></div>
<div class="spot" style="left:67%;top:14%;width:27%;height:35%"><span class="spot-cap"><b>CAD Clipper</b>Enclosure and mechanical design.<a href="weekly.html?post=final-project/design">Design</a></span></div>
<div class="spot" style="left:68%;top:70%;width:28.5%;height:26%"><span class="spot-cap"><b>Firmware Wrecks</b>Pico PIO syncing, delay math, and the code that drives it.<a href="weekly.html?post=final-project/firmware">Firmware</a></span></div>
<div class="spot" style="left:5%;top:18%;width:24%;height:27%"><span class="spot-cap"><b>Progress Cove</b>Week-by-week progress log.<a href="weekly.html?post=final-project/progress">Progress log</a></span></div>
</div>
{{end HTML}}

---

# Overview

![Abstract system diagram, depicting the links from UI -> source board ->
modules](system-diagram.png)

## Description
For my HTMAA final project, I will be building a "sound laser," capable
of tracking individuals and directing a beam of sound to only one person out of
two separated by <50cm. There are two main parts to this project:

1. An acoustic phase array (*the hard part*)
2. An interface for 2D steering

## System Overview
The system is a **source board** plus one or more identical **modules**.

- **Source board**: LCD touchscreen for steering and the power conversion (PD
  or barrel jack to `VM` and `5V`). Also generates the shared `SYNC` line and the
  steering command.
- **Module**: drives and assigns phase shifts to transducers. Composed of a Pico
  W (lots of GPIOs) flashed with the module's identity, 12 H-bridges and 60 transducers. Each module is 5 rows
      x 12 channel columns.

{{group w=1 | Source board next to a single module (3D render)}}
![](source-board-face)
![](3d-module-back)
{{end group}}

Modules chain to each other, and the first one connects to the source, with five
lines: `VM`, `5V`, `GND`, `CMD`, `SYNC`.

- **`SYNC`** is a 40kHz square wave. The **audio is encoded in its duty cycle**,
  so one line carries both the carrier timing (the "beat of the drum") and the sound.
- **`CMD`** carries the steering target (x, z), as well as syncing metadata. The source
  broadcasts one target at a regular cadence. This information is shared across modules.

**Syncing** works by treating `SYNC` as a clock to re-trigger from, not
something to phase-lock to. On each cycle, a Pico PIO state machine measures the
incoming pulse width, then replays it on each transducer channel with *that*
channel's phase delay.
Because it re-syncs every cycle, there is no drift to correct, and the added
cycle of latency is identical on every module. A module's identity gives the
position of each of its transducers, and from that and the target in `CMD` it
computes its own delays: linear across columns for horizontal steering, and
quadratic for depth focus in the near-field.

![Overview of the SYNC and CMD signals](sync-cmd-overview.png)

A `.wav` file is just a sample of a sound's amplitude at each moment, implicitly
encoding the frequency of the sound. The 40kHz carrier signal we drive each
transmitter with can be thought of a sampling process, emitting discrete samples
of sound at each 25µs interval. To encode amplitude, we vary the duty cycle of this 40kHz
signal. 

![The duty cycle of a PWM is the digital equivalent to the amplitude of an analog
signal.](am-sync-signal.png)

Small caveat: because we're replaying sound over ultrasound, operating inside the domain
of non-linear acoustics, we don't directly map `.wav` amplitude -> PWM duty
cycle (there is additional equalization and a square root), however the
utility of duty cycle variation still stands.  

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
    However ultrasonic phased arrays are used commercially, often with
    nanofabricated CMUT transducers or small diced piezo dies, for medical
    imaging and brain computer interfaces.
- **What sources did you use?**
  - A complete list of my references and similar work can be found in [the
    references page](references.md)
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
    ~$50, the source board costs $35, and the enclosure costs $25. In total, the
    final systems cost **~$160**. 
- **What parts and systems were made?**
  - All boards were designed by myself, and the source PCB was fabricated in
    EDS out of a single piece of FR1-Cu stock. The module PCBs were made by
    JLCPCB. All components used are stock and widely available, just assembled
    in interesting ways.
- **What tools and processes were used?**
  - Milling for creating boards, soldering + reflow for mounting components,
    laser cutting acrylic for the enclosure design, 3D printing for the
    adjustable stand on the enclosure, and embedded programming of each device.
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

---