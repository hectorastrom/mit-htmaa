---
title: Final Project - Theory
post-created: 2026-10-11
post-updated: 2026-11-21
---
> Lost? See the [root](final-project/index.md) page for an overview of how everything fits together.

The goal is to build a device capable of steering an audible sound beam toward a
single person so narrow that the person standing next to them cannot hear it.
The content of that beam is arbitrary: it could be pure tones, music, or speech. 

To understand how this is possible, there are two main branches of theory we must
educate ourselves upon. The first is that of **phased arrays**, and the second is
that of **non-linear acoustics**. 

I've structured this section on theory as follows:
1. Introduction to waves and interference
2. Defining a phased array: the combination of interference with computed
   phase delays
3. Discussion of the design parameters in our phased array
4. Overview of non-linear acoustics
5. Math of non-linear acoustics and some history
6. Connecting theory and our final design 

# Phased Arrays
## Waves
The world is waves. All of Earth's energy comes from the
electromagnetic waves emit from the Sun, primarily from blackbody radiation.
Those waves make the 8 light minute journey to us, becoming the food for all life,
and sustaining the ecological pyramid that keeps us alive. These waves we, or
the Earth, capture and convert to other energy sources (think: coal, oil, solar, hydropower). And sometimes we use
that captured energy to re-emit other waves, like light (like LEDs) or
sound. True, sound is just another wave traveling through a physical
medium. 

![Sound is a mechanical wave: collisions of air molecules with their neighbors
to transmit information](sound-mechanical-wave.gif)

We model a wave as a time and space-dependent sinusoid:
$$
\Phi \left(x , t\right) = A \sin \left(k x - \omega t + \phi_{0}\right)
$$

$k=\frac{2\pi}{\lambda}$ is known as the wavenumber, and $\omega=2\pi f$ is the
angular frequency. The wavelength $\lambda$ is defined as $\frac{c}{f}$, where
$c$ is the speed of the wave in whatever medium it propagates through (e.g. $3 \times 10^8$m/s for
light waves). The remaining terms should be self-explanatory. 

For
mathematical convenience, you might sometimes see waves defined as a complex exponential:
$$
\tilde{\Phi} \left(x , t\right) = \tilde{A} e^{i \left(k x - \omega t\right)}
$$

The physical wave is thus the imaginary component of the complex exponential
wave equation. 

## Wave Interference
All waves compose linearly, including sound. That is, two identical "pure tones" (waves of a single frequency) driven at the *same phase* (no start offset) will sum
into a wave of the same frequency but *double* the amplitude: this is called
**constructive interference**. On the other hand,
two matched frequency pure tones offset by $180^\circ$ or $\pi$ radians will 
perfectly cancel each other out into a zero amplitude wave: called **destructive
interference**.

![Interference of two 1D waves: notice that the resulting wave (bottom) is
simply the sum of the two source waves.](1d-wave-interference.gif "fill")

Interference happens in all dimensions. Since any slice of space (e.g. one
position where a person is standing) is a 2D plane,
I will mostly analyze waves in 2D. A loudspeaker produces sound in the <20kHz range, emitted radially
out from the source. Put two speakers side-by-side, and their individual waves
will constructively interfere at points where the time for both wave to reach
a point $p$ is equivalent. This creates **nodes** and **anti-nodes**, regions of zero and maximal
amplitude, respectively.

![Interference of two 2D point sources: red are regions of high power,
blue regions of low power](wave-interference)

> More amazing visuals of this using water droplets
> [here](https://youtu.be/vtPPAnvJS6c?si=yetVAMcas1arcRD0&t=163). Interactive
> animation of 2D interference
> [here](http://zonalandeducation.com/mstm/physics/waves/interference/twoSource/TwoSourceInterference1.html).

## Interference Simulation



## Phased Arrays

A [phased array](https://en.wikipedia.org/wiki/Phased_array) repeatedly applies this simple wave interference principle across many more
elements, controlling the phase (*read*: time lag) of each element to translate the
position of constructive interference. By controlling **when** an element fires,
we shift the position in space where waves from two sources will meet,
interfere, and focus. 

![Phased array directing a wavefront by controlling the phase of each antenna
source. Notice how the bottom source emits its wave first, followed by the 2nd
to the bottom... all the way to the top. This firing order is what angles our wavefront.](phased-array-animation)

Phased arrays have mostly been developed in the context of wireless
communication, with dense arrays antennas built direct a beam with extremely
high precision. For example, [SpaceX's
Starlink](https://youtu.be/qs2QcycggWU?si=4aYaz2lPTGD15vss) builds some of the
best phased arrays in the world, enabling the Earth dish to aim at an Satellite
whizzing by at 7.6km/s. But phased arrays can be built for any type of wave,
provided you get your design parameters correct. 

For this project, we'll be building an **acoustic** phased array. This is a
phased array that produces waves in the human audible range of
20Hz-20kHz. An initial idea we might have, then, is to arrange a series of
speakers into a phased grid. This, however, would not work due to something
known as the [diffraction
limit](https://en.wikipedia.org/wiki/Diffraction-limited_system) of our system.
Let's talk this through for audible sound:

The wavelength $\lambda$ of a wave is set by its frequency and speed through the
simple relationship $c = f \times \lambda$, where $c$ is speed and $f$ is frequency. Sound
waves travel through the air at `343m/s` at `20°C` (faster at higher temps). At
20kHz, the wavelength is $\lambda = \frac{c}{f} = 0.01715m = 17$mm, and at 20Hz
it's $17$m. A source of size $D$ has a beam-width of approximately $\theta =
\frac{\lambda}{D}$, so to get a directional 20Hz beam we'd need 

TODO: I don't understand the relationship between directionality, aperture and
wavelength. 

In order to avoid the production of **grating lobes** — unwanted copies of the
main lobe in directions other than the axis of steering — we must pack our
transducers to a pitch of $d \leq \lambda/2$. 

TODO: seems like this grating lobe problem is a bigger one for ultrasonic
speakers than audible ones since the wavelength is so much smaller, so this is a
weird way to motivate the development of an ultrasonic array. The real reason
for it has to do with aperture vs. wavelength and that explanation is
underdeveloped. Perhaps we introduce grating lobes later?

For more intuition on phased arrays, I recommend watching [this
video](https://youtu.be/z4uxC7ISd-c?si=4aICyzPVT6IA5nVu&t=145) from `2:25-5:00`.

## Array Design Parameters
There are four knobs *we* can turn to achieve our desired **interference pattern**,
which can be broken into wave properties and emitter geometry:

**Wave properties**

1. Frequency $f$ of each wave
2. Phase $\phi$ of each wave

**Emitter geometry**

1. Relative position of sources
2. Number of sources 

$f$ controls the size of our array. We can change the time that a wave source arrives at a point $p$ by varying its
phase $\phi$ (time-delay). The position of source affects their interference
pattern (really: the time for waves to reach the same point in space). The
number of sources affects the directivity of our beam, as each incremental element adds another
interference constraint (another wave to arrive at the same point at the same
time), thus shrinking the space where all waves construct / destruct.


---

# Non-linear Acoustics

## Intuition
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

## Math

## Attenuation
[ISO standards](https://www.iso.org/standard/17426.html) report a 1.32dB/m
attenuation in sound pressure level (volume) of 40kHz ultrasound in air. Thus
over a distance of 4m we'd expect the volume to fall by about 1/2.

---

# How Theory Shapes Our Design





---
[Back to final project home](final-project/index.md)
