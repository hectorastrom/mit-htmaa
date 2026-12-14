---
title: Final Project - Physical Design
post-created: 2026-10-19
post-updated: 2026-12-13
---
> See the [project map](final-project/index.md#map) to see how it all comes together.

# Design
This page concerns the physical design of the phased array. In particular, I'll
document the design and creation of the enclosure, and comment on the overall UX
choices involved. 

## Enclosure
To start, each module is designed with incredibly densely packed phased array
channels. We select the densest possible arrangement, achieving a 5mm horizontal
pitch against the 4.3mm ideal at 40kHz. 

The enclosure, like the modules, should be modular, enabling neighboring modules
to connect without interfering with the sound beam. That means two modules must
print "edge" enclosures, while the remaining modules become "center" enclosures
without sidewalls. 

The enclosure is basically just a negative of the source board + modules. It
must include:
1. An opening for the transducers
1. Protective walls around all other areas
1. Mounting holes lifted to each corner of the module boards
1. Display (source board) mounted centrally on the opposite face of the enclosure
### 

## 3D Mocks

### Ultrasonic Transmitter Model
{{group w=1/2 | Ultrasonic transmitter (10mm) dimensions}}
![Ultrasonic transmitter (10mm) dimensions](transmitter-dimensions.png)
![](transmitter-dims-cad.png)
{{end group}}

![Complete transmitter can](transmitter-cad-model.png)


---
[Back to final project home](final-project/index.md)
