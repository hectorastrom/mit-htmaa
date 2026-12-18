---
title: Final Project - Integration
post-created: 2026-12-13
post-updated: 2026-12-13
---
> Lost? See the [root](final-project/index.md) page for an overview of how everything fits together.

# Overview

This page documents the integration of the source board with the modules,
electrically.

## Hot Plugging
I shorted the ESP32-S3 (I *think*) by hot plugging my source board into the module
(connecting the two together with headers when 20V was engaged in the USB-C PD).
Probing with multimeter revealed a short between 3V3 and GND after that. 

This also (or perhaps this was the cause) shorted GP27 and GP28 on the Pico W on
the module to GND. 

I had to replace both the ESP32 and the Pico W. This'll be my third Pico W and
second ESP32 to for the final project. 

Once replaced, I `pio run` reuploaded the [complete-ui](/ARTIFACTS/week-12/UI/firmware/complete-ui/src/main.cpp) program to the ESP, which worked,
and `mpremote` flashed the [blink](ROOT/code/module-tests/blink.py), then [all-12-tone](ROOT/code/module-tests/all-12-tone.py) program to the new Pico W. 

Module 2 has all channels functioning, while channel 7 and 9 (zero indexed) on
module one are dead. I suspect dead H-bridges. 

## Touchscreen doesn't work with module connected
With the module connected to the source board the touchscreen bizarrely stops
working. With individual jumpers, I narrowed the root cause of this to be the
`CMD` connection (all other connections leave touch screen working). 

I'm running the [all-12-tone.py](ROOT/code/module-tests/all-12-tone.py) program
to test, but not seeing any signal output on the CMD rail from this program.

When I touch the display CMD does update. This is the effect of the complete-ui 
program which is supposed to transmit the position on the touchscreen over CMD.
So that's working as expected.

I was really confused at this point what was going wrong. As a sort-of last
resort, I cleaned the header and around the header on the source board with IPA.
Replugging the module and source board together, this fixed it!


## Burning an H-bridge

Not 10 minutes after my demo to the whole, while standing silent in BRAKE mode
on all H-bridges, my board began smoking! Anthony who was close quickly
unplugged it, and I came back to find my channel 10 H-bridge completely burnt
up!

![Melted H-bridge; probably what started smoking](burnt-bridge.png)

As we mentioned earlier, channel 8 and 10 (1-indexed) were dead on this board.
So it's possible that we just got lucky to elude a most severe short on channel
10 up to this point. I don't yet know the extent of this damage (I mean: smoke
is *really* bad!). But in any case, it's a good excuse to replace both these
H-bridges, and try again!

I desoldered the bridge at U14 (CH10) and U12 (CH8).

I attached the two new bridges with paste, and added a small bridge between VM
on the previously-burnt bridge and the VM part of its bypass cap, since the pad
beneath VM had burned the trace clean off.

I tested the new array with my
[all-12-tone.py](ROOT/code/module-tests/all-12-tone.py) program, and detected
**all 12 channels** properly functioning.

I am not confident enough to reattach this to the board and try again. 

---

# Artifacts

{{downloads}}
[blink.py](ROOT/code/module-tests/blink.py)
[all-12-tone.py](ROOT/code/module-tests/all-12-tone.py)
{{end downloads}}
