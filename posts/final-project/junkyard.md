# Currently the junkyard for things I wrote but think would distract

# Module Circuit - Appendix
## Precedents
### Non-phased Array
Precedent from [this video](https://youtu.be/aBdVfUnS-pM?si=PuFrVHyFNDxLE1dQ&t=79)
![Circuit from video. Uses NE555 timer to produce a constant 40kHz square wave,
frequency-modulated by the low-passed audio-in. The L293DNE (4 half-H-bridges)
drives the speaker with high power (12V), while the LM7805 converts 12V -> 5V
for logic parts](pcb-precedent.png)

One viewer commented that 12V was very quiet, and that 24-30V faired much
better. 

### BGA Serial->Parallel Driver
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
