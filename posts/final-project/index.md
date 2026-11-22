---
title: Final Project - Sound Laser Planning
post-created: 2026-09-26
post-updated: 2026-11-19
---
> **NOTE**: This is the final project tracking page. This is *not* a completed
> final project, and is continuously a work in progress. Check back over the
> semester to see how the page fleshes out.

# Overview

![Abstract system diagram, depicting the links from UI -> source board ->
modules](system-diagram.png)

## Description
For my HTMAA final project, I will be building a "sound laser," capable
of tracking individuals and directing a beam of sound to only one person out of
two separated by <50cm. There are two main parts to this project:

1. An acoustic phase array (*the hard part*)
2. An interface for 2D steering

![A module is a control board driving the H-bridges and transducers on a
transmitter board](module-system-design.png)


---

# Demo Ideas
- Mosquito buzzing ear-to-ear
- Long distance
- Reflections
- [Cymatics](https://en.wikipedia.org/wiki/Cymatics): Baby powder to see sound
  waves midair
- Sweeping a sound across a semi-circle of people, and having people raise their
  hand when they can hear it 

---

{{dropdown Relationship to other coursework}}
Optics calculations in 6.2540, a Nanofabrication class I'm taking this semester,
inspired the idea for a phased array. Spectroscopy, photolithography, and
almost everything nano revolves around exploiting critical distances of
constructive / destructive interference, which is one of the core principles of
this prospective project.

Lab 3 in 6.2050, MIT's FPGA course, revolved around SPI, UART, and processing
audio input from a microphone. 
{{end dropdown}}
