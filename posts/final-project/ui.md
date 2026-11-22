---
title: Final Project - User Interface
post-created: 2026-11-12
post-updated: 2026-11-21
---

# Overview
This page considers different interfaces of controlling our sound laser. It's broken
down into XZ steering (horizontal and depth), natively possible with our phased
array, then Y adjustments. 

![The steering axes of our array](steering-axes.png)

# XZ Steering
The section concerns user interfaces to input the XZ target position of the
beam. X and Z can both be steered with phase shifts on our array. 

## Camera Tracking
Week 8 showed us that using the ESP-S3 camera is no fun. It's possible to get
the live feed displayed over WiFi, where laptop processing (OpenCV) can be done
to do face tracking. We could then, in theory, stream the 2D positional
information back over WiFi to the ESP32. There are two reasons I don't like this
setup:

1. WiFi dependency -- ideally our phased array can be used without WiFi
   (especially the oh-so-special 2.4GHz connection the ESP requires)
1. Off-board compute -- we're delegating a core feature of our device to a
   massive alternative system, so the phased array function depends on another
   device being properly configured

There is still some hope that face tracking could be done on the ESP32-S3, as
there are precedents for this using the
[esp-dl](https://github.com/espressif/esp-dl/tree/master/models/human_face_detect)
library. So why do I still not want to do face tracking on-device, which was my
original plan for this project:
1. No native depth -- depth relies on heuristics in the video, like inter-eye
   spacing, possibly producing an incorrectly biased Z target
1. Noisy tracking -- even with OpenCV on laptop, with me sitting <0.5m from the
   camera, the face bounding box jumped around like crazy. So chances that a
   less-performant model, updating at a lower frequency, for a person farther
   away, will perform well are **slim**. 
    1. New X estimates redirect the beam, so you could literally hear the beam
       jittering around you. 

In sum, I'm partial to methods that rely on human steering and fix our beam
(position doesn't change without an input to do so). Humans are good are
learning new tools, so I have complete faith in us to become skillful at
accurate beam steering, provided the interface is expressive and intuitive
enough. 

## Capacitive Touch Sensing
Precedent: [Tangara music
player](https://www.crowdsupply.com/cool-tech-zone/tangara). 

![Tangara 2D touch pad](tangara-touch-pad.png)

Three electrodes
arranged in a circle evenly gives you capacitance measures for two electrodes at any point of
contact. At the edges of each electrode signal strength is 0, and in the middle
it's at its maximum. Simplest localization is linear interpolation between strengths of
contact on two electrodes.

This gives you rotary motion, like an iPod touch wheel, but it does **not** give
you 2D position (I don't know how far *in* your finger is on the wheel). If we
wanted to do steering with a touch pad, we'd need a full 2D pad.

You can buy these, like [this one](https://www.microchip.com/en-us/development-tool/AC164161), for relatively cheap. But hooking this up to a
board will take a lot of pins. Not sure if this is the killer feature we should
spend time on. 

## Joysticks
Joysticks are a simple solution to 2D steering. We could then render the position as a sphere on an OLED display,
helping users understand where in space they're directing the beam to. 

Joysticks are cheap, and seem relatively simple to wire. Here's an [analog
joystick](https://www.adafruit.com/product/2765), and here's one with a [breakout
board](https://www.adafruit.com/product/512). All of the microcontrollers we've
used in this class have exposed analog pins, so we don't even have to bother
with a ADC. 

I'm quite partial to this solution. 

# Y adjustments
Our array shares phase within columns, so we cannot steer vertically. However, we still have a vertically directed beam (created by stacking multiple
rows of transducers). So we need some mechanism to control the tilt of the array
to position it to the right height of the user (their ears). This will be mainly
mechanical, with an optional electrical solution as well. 

## Mechanical
Look into:
- Ratchet
- Ball and detent

## Electrical
Servo to hold position and steer it with potentiometer or some other dial. 

# Audio Input
The [XIAO ESP32-S3
Sense](https://wiki.seeedstudio.com/xiao_esp32s3_getting_started/), which we
worked with during [week 8](week-8.md), has *everything* we could ask for with
respect to sound:
1. A microphone
1. 8MB Flash (91s of 44.1kHz 16-bit sound)
1. [microSD](https://wiki.seeedstudio.com/xiao_esp32s3_sense_filesystem/) card slot (GBs unlocked!)
1. WiFi (possibly streaming from phone, as an alternative interface for control
   signals or audio inputs)

It's really the perfect brains for the source board. 