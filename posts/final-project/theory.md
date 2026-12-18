---
title: Final Project - Theory
post-created: 2026-10-11
post-updated: 2026-12-18
---
> Lost? See the [root](final-project/index.md) page for an overview of how everything fits together.

Can I play a song for you without the person standing next to you hearing it?

There are two problems to solve here. How do we steer a narrow beam of
ultrasound towards you (**phased arrays**), and how do we get you to hear
it (**non-linear acoustics**)?

> Before reading further, I **really** recommend [this YouTube
> video](https://www.youtube.com/watch?v=0NwX8F1YZIc&t=2s) for a gentle
> introduction into how this is possible.

# Phased Arrays
## Waves
Say I play a 1kHz tone on a speaker. The cone moves back and forth 1000
times a second, alternately compressing and rarefying the air in front of it.
The air molecules just oscillate about their positions. What I end up hearing is
the oscillatory pressure disturbance. 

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
For now let's assume sound waves add linearly. We'll come back to why I say
*for now*. That is, two identical "pure tones" (waves of a single frequency) driven at the *same phase* (no start offset) will sum
into a wave of the same frequency but *double* the amplitude: this is called
**constructive interference**. On the other hand,
two identical tones offset by $180^\circ$ or $\pi$ radians will
perfectly cancel each other out into a zero amplitude wave: called **destructive
interference**.

![Interference of two 1D waves: notice that the resulting wave (bottom) is
simply the sum of the two source waves.](1d-wave-interference.gif "fill")

Put two speakers side-by-side, playing the same tone in phase. If I stand
equidistant from the two, I hear constructive interference. What if I take a
step to the right?

All that matters is the **difference in distance** from each speaker to my ear.
If one wave travels an extra $\lambda/2$, its peaks arrive with the other's
troughs. If it travels an extra $\lambda$, we're back to constructive
interference! This repeats for every additional wavelength.

![Interference of two 2D point sources: red are regions of high power,
blue regions of low power](wave-interference)

> More amazing visuals of this using water droplets
> [here](https://youtu.be/vtPPAnvJS6c?si=yetVAMcas1arcRD0&t=163). Interactive
> animation of 2D interference
> [here](http://zonalandeducation.com/mstm/physics/waves/interference/twoSource/TwoSourceInterference1.html).

## Phased Arrays

A [phased array](https://en.wikipedia.org/wiki/Phased_array) repeatedly applies this simple wave interference principle across many more
elements, controlling the phase (*read*: time lag) of each element to translate the
position of constructive interference. By controlling **when** an element fires,
we shift the position in space where waves from two sources will meet,
interfere, and focus. 

![Phased array directing a wavefront by controlling the phase of each antenna
source. Notice how the bottom source emits its wave first, followed by the 2nd
to the bottom... all the way to the top. This firing order is what angles our wavefront.](phased-array-animation)

[Starlink](https://youtu.be/qs2QcycggWU?si=4aYaz2lPTGD15vss) does this with
radio waves to track a satellite from a stationary dish. We want to do the
same thing with sound.

## Why can't we just use a bunch of normal speakers?

We can! The problem is how big we'd have to make the array.

Say we fire all our speakers simultaneously. Far away, directly in front of
the array, all the waves arrive approximately in phase. Now walk in an arc
around the array by an angle $\theta$. How far do we have to walk before
the sound cancels out?

Here's a neat way to think about it. Split our array of 24 columns into two
halves. Pair column 1 with 13, 2 with 14, etc. Each pair is separated by
6cm, or half our **aperture** $D$. Looking at the array from an angle, the
wave from one column in each pair travels an extra $\frac{D}{2}\sin\theta$.

As soon as this is half a wavelength, **every column has a partner that
cancels it out**. For equal amplitudes, our first null is at

$$
\frac{D}{2}\sin\theta = \frac{\lambda}{2}
\quad\Rightarrow\quad
\sin\theta = \frac{\lambda}{D}.
$$

This is the angle from the center of the beam to the first null on *one*
side. Let's say we want that angle to be $4^\circ$. How wide an array do we
need? Using $\lambda = c/f$ and $c = 343$m/s,

| Frequency | Wavelength | Aperture |
|---|---|---|
| 20Hz | 17.15m | 246m |
| 1kHz | 34.3cm | 4.92m |
| 20kHz | 17.15mm | 24.6cm |
| 40kHz | 8.58mm | 12.3cm |

So to play a 1kHz tone I'd need a speaker wider than my room. At 40kHz I
can hold it in one hand. Of course, now I can't hear it. We'll get to that!

## Steering and focusing

Adjacent columns are separated by a **pitch** $d$. To steer towards the
right, the column on the right has a shorter distance to travel, so we fire
it *later*. By how much?

$$
\Delta t = \frac{d\sin\theta}{c}
$$

For $d=5$mm and $\theta=30^\circ$, that's 2.5mm less to travel, or 7.29µs.
We delay the second column by 7.29µs, the third by 14.58µs, etc. This is our
**linear phase shift**.

What if I want the waves to meet 30cm in front of the array? Even looking
straight ahead, the outermost columns now have appreciably further to travel
than the center ones. For a target $(x,z)$ and column at $(x_i,0)$ we just
compute each distance and give the furthest column a head start.

$$
r_i = \sqrt{(x-x_i)^2 + z^2}, \qquad
t_i = \frac{\max_j r_j-r_i}{c}
$$

Add the travel time $r_i/c$ back to $t_i$ and you get the same arrival time
for every column. For $x=0$ and $|x_i|\ll z$, $r_i \approx z+x_i^2/(2z)$.
That's where the **quadratic** phase shift I refer to elsewhere comes from.
[Our code](ROOT/code/final-array/modules/array24_ui.py) uses the full square
root, wraps delays around the 25µs carrier period and rounds to the nearest
of 32 ticks. So what we're lining up is the phase of the 40kHz wave.

## Array Design Parameters

There's a catch to using such a short wavelength. Say I buy a bunch of
10mm diameter 40kHz transducers and pack them as tightly as I can in a row.
Even firing them all simultaneously, at $\sin\theta = 8.575/10$ the path
difference between **adjacent** transducers is a full wavelength. They all
add constructively again! We get two extra beams at approximately $\pm59^\circ$.

These copies of our main beam are called **grating lobes**. If we steer to
$\theta_0$, they appear wherever

$$
d(\sin\theta-\sin\theta_0)=m\lambda,\qquad m=\pm1,\pm2,\ldots
$$

The usual [half-wavelength pitch rule](https://www.analog.com/en/resources/analog-dialogue/articles/phased-array-antenna-patterns-part1.html)
lets us steer across essentially the entire forward half-plane. For us
that's 4.29mm. How do you fit a 10mm transducer every 4.29mm?

I got close by [staggering the rows](modules.md) to get a horizontal pitch
of 5mm. Plugging that back in, the first grating lobe enters at the opposite
horizon when we steer past $\sin^{-1}(8.575/5-1) \approx 46^\circ$.

## Interference Simulation

Try changing the pitch from 5mm to 10mm. Grating lobes appear earlier! 

Now go back to 5mm and steer to 50°, and you'll see the grating lobe of our
array appear. 

<iframe
  src="week-artifacts/final-project/code/simulation/beam.html"
  title="40kHz far-field array pattern"
  loading="lazy"
  style="width:100%;height:420px;border:0">
</iframe>

The smaller peaks between nulls are **side lobes**. Try checking the apodization
box. This turns down the columns towards either end of the array
(multiplying amplitudes by a Hann window). The side lobes shrink, but so does our effective aperture,
widening the main beam. It gives no improvement to grating lobes, though.

This plot adds up ideal 40kHz point sources in the far field, normalized to
the peak for each setting. It doesn't tell us how loud the music is. For a
2D view of the waves converging at a point, see my
[interference notebook](ROOT/code/simulation/interference.ipynb).

For more intuition on phased arrays, I really recommend watching [this
video](https://youtu.be/z4uxC7ISd-c?si=4aICyzPVT6IA5nVu&t=145) from 2:25-5:00.

---

# Non-linear Acoustics

## How do we hear ultrasound?

The short answer is **we don't**. Say we transmit two tones, 40kHz and 41kHz.
Their difference is 1kHz. But take the FFT of that sum and you'll still only see
two peaks, both well outside our hearing range. So **where does the 1kHz
peak come from?**

Remember our assumption that sound waves add linearly? Turns out that at high enough
pressures we start to notice that compressions travel slightly faster than
rarefactions. The waveform distorts as it propagates through air. One
consequence is that **the two waves mix**.

To see why this matters, take our sum and square it. The cross term is

$$
2\cos(2\pi f_1t)\cos(2\pi f_2t)
= \cos(2\pi(f_1-f_2)t)+\cos(2\pi(f_1+f_2)t).
$$

There's our 1kHz! Air along the ultrasonic beam acts like a long row of
little 1kHz sources. The ultrasound reaches each successive source just in
time for its contribution to add in phase going forward. This is how we
get a directional audible beam out of a 12cm speaker.

[Westervelt described the parametric array in 1963](https://www.cambridge.org/core/journals/apsipa-transactions-on-signal-and-information-processing/article/an-overview-of-directivity-control-methods-of-the-parametric-array-loudspeaker/FDFEF2B8D06BB8475B8CFECF34C54582).
Berktay extended the analysis to a modulated carrier. Much of my signal
processing comes from [Joseph Pompei's work here at MIT](https://dspace.mit.edu/entities/publication/86e68c9c-9436-4183-84c9-f968cd13b104).

## What if we want to play music?

We vary the amplitude $E(t)$ of the 40kHz carrier. In Berktay's far-field
approximation, ignoring the travel time, the audible pressure along the
center of the beam is proportional to

$$
p_\text{audio}(t) \propto \frac{d^2}{dt^2} E^2(t).
$$

Suppose we just set $E(t)=1+m\cos(\omega t)$ to play a single note.
Squaring gives us

$$
E^2(t)=1+\frac{m^2}{2}+2m\cos(\omega t)+\frac{m^2}{2}\cos(2\omega t).
$$

We've accidentally played a note an octave higher too. Worse, differentiating
twice multiplies the amplitude of that second harmonic by $(2\omega)^2$
versus $\omega^2$ for the first. At $m=1$ the two come out with equal pressure amplitudes in this model.

So we work backwards. Integrate the music twice, scale and offset the result
to keep it positive, then take its square root. See the
[firmware page](firmware.md#the-transducer-signal) for how we turn this
envelope into pulses and what happens when we quantize them.

## Why 40kHz specifically?

Mostly practicality. I could buy [10mm transmitters](modules.md#bom)
resonant at 40kHz for about 27 cents apiece. Going higher would narrow the beam
but make the pitch problem worse. Going lower would widen the beam and
leave less room for the lower sideband. E.g. modulating a 40kHz carrier
with a 5kHz tone gives us sidebands at 35 and 45kHz. We'd like the
transducers to reproduce both, which is asking a lot of a resonant device.

---

# How Theory Shapes Our Design

Putting two [modules](modules.md) side-by-side doubles our aperture, roughly
halving the angle to the first null straight ahead. Putting five transducers
in each column lets us move more air with the same 24 H-bridges, at the cost
of independent vertical steering.

I could hear music and steer the beam, but I never mapped the pressure
field. In particular, I wouldn't take the $4^\circ$ calculation above as
evidence that the person sitting next to you can't hear your music.
To more formally test this, I'd like to sweep a 40kHz receiver and a microphone across the same arc and
compare the two plots to the simulation.

---
[Back to final project home](final-project/index.md)
