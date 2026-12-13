---
title: Final Project - Sound Laser Planning
post-created: 2026-09-26
post-updated: 2026-12-12
---
> **NOTE**: This is the final project tracking page. This is *not* a completed
> final project, and is continuously a work in progress. Check back over the
> semester to see how the page fleshes out.

# Overview

![Abstract system diagram, depicting the links from UI -> source board ->
modules](system-diagram.png)

## Map

Wondering where to look first? Here's a map! Hover over each section for links
to the relevant pages. 
{{start HTML}}
<div class="treasure-map">
<img src="assets/img/final-project/treasure-map.webp" onerror="this.onerror=null;this.src='posts/final-project/treasure-map.png'" alt="Treasure map of the project">
<div class="spot" style="left:35%;top:68%;width:27%;height:30%"><span class="spot-cap"><b>Circuit Island</b>The source board and module circuits.<a href="weekly.html?post=final-project/source-board">Source board</a><a href="weekly.html?post=final-project/modules">Module design</a></span></div>
<div class="spot" style="left:4.5%;top:67%;width:26%;height:25%"><span class="spot-cap"><b>Theory Ville</b>Phased arrays, interference, and non-linear acoustics.<a href="weekly.html?post=final-project/theory">Theory</a></span></div>
<div class="spot" style="left:67%;top:14%;width:27%;height:35%"><span class="spot-cap"><b>CAD Clipper</b>Enclosure and mechanical design.<a href="weekly.html?post=final-project/design">Design</a></span></div>
<div class="spot" style="left:68%;top:70%;width:28.5%;height:26%"><span class="spot-cap"><b>Firmware Wrecks</b>Pico PIO syncing, delay math, and the code that drives it.<a href="weekly.html?post=final-project/firmware">Firmware</a></span></div>
<div class="spot" style="left:5%;top:18%;width:24%;height:27%"><span class="spot-cap"><b>Progress Cove</b>Week-by-week progress log.<a href="weekly.html?post=final-project/progress">Progress log</a></span></div>
</div>
{{end HTML}}

If you want to learn about the circuits inside the phased array, read about the
[module](final-project/modules) and [source board](final-project/source-board)
inside. 

## Description
For my HTMAA final project, I will be building a "sound laser," capable
of tracking individuals and directing a beam of sound to only one person out of
two separated by <50cm. There are two main parts to this project:

1. An acoustic phase array (*the hard part*)
2. An interface for 2D steering

## System Overview
The system is a **source board** plus one or more identical **modules**.

- **Source board**: joystick + OLED for steering, and the power conversion (PD
  or barrel jack to `VM` and `5V`). It generates the shared sync line and the
  steering command.
- **Module**: two boards stacked on standoffs and linked by headers.
    - *Control board*: a Pico W, flashed with the module's identity.
    - *Transmitter board*: H-bridges and the transducers. Each module is 5 rows
      (sharing a signal) x 10 channel columns.

![A module is a control board driving the H-bridges and transducers on a
transmitter board](module-system-design.png)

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

# Demo Ideas
- Mosquito buzzing ear-to-ear
- Long distance
- Reflections
- [Cymatics](https://en.wikipedia.org/wiki/Cymatics): Baby powder to see sound
  waves midair
- Sweeping a sound across a semi-circle of people, and having people raise their
  hand when they can hear it 
