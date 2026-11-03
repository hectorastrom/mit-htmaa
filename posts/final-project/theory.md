---
title: Final Project - Theory
post-created: 2026-10-11
post-updated: 2026-11-03
---
# Theory

The goal is to build a device capable of steering an acoustic beam toward a
single person that a person standing next to them cannot hear. The content of
that beam should be legible, either emitting some recognizable music or even
spoken words that can be understood. 

## Wave Interference
In order to do this, we need some way to direct sound more precisely, and for
that we'll rely on the principles of **constructive and destructive
interference**. Sound, a mechanical wave propagating through a physical medium,
composes additively. That is, two "pure tones" (waves of a single frequency) of
the same frequency driven at the *same phase* (no start offset) will add together
into a wave of the same frequency but *double* the amplitude: this is called
**constructive interference**. On the other hand,
two matched frequency pure tones offset by $180^\circ$ or $\pi$ radians will 
perfectly cancel each other out into a zero amplitude wave: called **destructive
interference**.

A single speaker typically produces sound in the <20kHz range, emitted radially
out from the source. Put two speakers side-by-side, and their individual waves
will constructively interfere at locations where the time to reach a point is equal for the waves from both
speakers. This creates **nodes** and **anti-nodes**, regions of zero and maximal
power, respectively (read that again: *nodes* are points of zero power, whilst
*anti*-nodes are points of high amplitude, fluctuating with the wave from high to low power).

![Wave interference between two point sources. Red are regions of high power,
blue are regions of low power](wave-interference)

*More amazing visuals of this using water droplets
[here](https://youtu.be/vtPPAnvJS6c?si=yetVAMcas1arcRD0&t=163).*

There are four knobs we can turn to achieve our desired **interference pattern**,
which can be broken into wave properties and emitter geometry:

**Wave properties**

1. Frequency $f$ of each wave
2. Phase $\phi$ of each wave

**Emitter geometry**

1. Relative position of sources
2. Number of sources

More information: [2D wave interference interactive
animation](http://zonalandeducation.com/mstm/physics/waves/interference/twoSource/TwoSourceInterference1.html)

## Phased Arrays

A [phased array](https://en.wikipedia.org/wiki/Phased_array) is the application of this simple principle to its extreme,
arranging highly dense transmitters of EM waves (though all waves work) and carefully offsetting each
wave's phase to direct a beam with extremely high precision. For example, [SpaceX's
Starlink](https://youtu.be/qs2QcycggWU?si=4aYaz2lPTGD15vss)
builds some of the best phased arrays in the world, enabling the Earth dish to
aim at a Satellite whizzing past it at 7.6km/s. 

![Phased array directing a wavefront by controlling the phase of each antenna
source. Notice how the bottom source emits its wave first, followed by the 2nd
to the bottom... all the way to the top](phased-array-animation)

For this project, we'll be building an **acoustic** phased array. This is a
phased array that produces waves in the human audible range of
20Hz-20kHz. An initial idea we might have, then, is to arrange a series of
speakers into a phased grid. This, however, would not work due to something
known as the [diffraction
limit](https://en.wikipedia.org/wiki/Diffraction-limited_system) of our system. 

The wavelength $\lambda$ of a wave is set by its frequency and speed through the
simple relationship $c = f \times \lambda$, where $c$ is speed and $f$ is frequency. Sound
waves travel through the air at `343m/s` at `20°C` (faster at higher temps). At
20kHz, this makes the wave $\lambda = \frac{c}{f} = 0.01715m = 17mm$. This isn't
*terrible*. We could plausibly 

TODO: math

For more intuition on this, I recommend watching [this
video](https://youtu.be/z4uxC7ISd-c?si=4aICyzPVT6IA5nVu&t=145) from `2:25-5:00`.

## Parametric Speakers
But, it turns out, there's a *crazy* solution to this diffraction limit problem.
We know that higher frequency sound creates a tighter beam of focus. Thus, we
might consider raising our source frequency to above 20kHz. But then how will we
hear it? As it turns out, if we raise the power of our wave high enough, air
itself will actually start to *break apart*, distorting our sound to reveal the
amplitude modulated wave beneath.
This is the core principle behind [nonlinear
acoustics](https://en.wikipedia.org/wiki/Nonlinear_acoustics), enabling the
creation of tightly steerable [parametric
speakers](https://en.wikipedia.org/wiki/Parametric_array). 

TODO: what's different about ours?


MORE THINGS TO CLARIFY: 

Why 40kHz transmitters specifically? Why not higher? lower? is there a physics
reason or a practicality reason (e.g. what people make?)

- Human speech ranges from 50-8000Hz



---
