---
title: Week 11
post-created: 2026-11-19
post-updated: 2026-11-19
source: https://academy.cba.mit.edu/classes/wildcard/index.html
---
{{hide}}
![Description of final result](final-result)
{{end hide}}

The goal of this week was to...

{{hide}}
### Peer highlights
This section is meant to highlight some of the projects from this week that
other students in the class made that I found to be *astonishing*. 

1. 
{{end hide}}

## Learnings

---

# Planning

---

# Part 1

---

# Part 2

--- 

# Other work
## Website improvements

## Final project updates
I got lots of feedback on my final project this week as I begin to focus all my
energy toward it. We have three weeks left, so all the things I've meant to
leave flexible up to this point (i.e. the exact array config, the sound source,
whether to keep transmitter and control board separate, power management, and
steering interface) need to be decided upon ASAP.

The feedback came from a progress review with Anthony and a fortunate meeting
with [Joe Pompei](https://www.media.mit.edu/people/pompei/overview/), founder of
Holosonics and pioneer in non-linear acoustics. Joe's
[dissertation](https://dspace.mit.edu/entities/publication/86e68c9c-9436-4183-84c9-f968cd13b104)
has been immensely valuable to form the theory of this project, so I was
grateful to receive more personalized feedback on my work from him. 

### Anthony's Feedback
Let's start with the progress review with Anthony. In the meeting we went over
my system diagram, timeline, and brainstormed some solutions for problems I'm
undecided on. Here are the biggest takeaways:
1. We are more than allowed to order boards from a board house, which eliminates
   the time and variability that comes from making my own (fairly large) boards
    1. I've found the board fabrication process to be one of the most fun parts
       of the class, actually, since it's the most complete immersion with your
       system you could have (you're literally putting on every single part).
       However, week 6 will show you how much variability there is in this
       process and given that I probably won't be making many boards by hand in
       my greater career I think it's actually a good choice to practice
       ordering from a fab house
    1. Ordered boards can be arbitrarily big, so we can combine transducers and
       control all-in-one
    1. I still want to make some board by hand again, so I'll do that for the
       source board
1. Add greater explanation on final project system design (particularly signals)
    1. I found myself doing a lot of system explanation to Anthony that wasn't
       obvious from my website, meaning that I should go back and fill in that
       complete information. In particular, Anthony wanted to know more about
       the structure of the signals that modules communicate with 
1. Given that the phased array is *built* for aiming from a fixed location,
   mobile power management is not a priority: go with a fixed PSU
   1. Fixed PSU can either be a USB-C PD supply + trigger board (max 20V input)
      or some DC 12V supply with a boost converter to bring up to 24V  
1. Touchscreen LCD might be the easiest approach to 2D, but decoupling display from
   control improves our steering resolution
    1. Anthony has several cheap touchscreens
       ([1](https://www.sparkfun.com/color-320x240-touchscreen-2-8-inch-ili9341-controller.html?gad_campaignid=17479024039&gbraid=0AAAAADsj4EQ6Yv7Y0X-OOvDo33ENT49kr)),
       which couple the "how do I steer" with the "where am I steering"
       information. This is a simple solution
    1. One advantage of a joystick + separate OLED is that focus location and
       display of that location could be separated. There's a chance that the
       touchscreen is too coarse of a grid to get the steering resolution we'd
       like, thought I honestly think the risk of this is small
1. Demo is sweeping a wave across a semi-circle of spectators and having them
   raise their hand when they can hear it

### Joe's Feedback
It was a very fun experience to look around his office and get to demo the best
of this tech. It works great. I would love to see his tech in phased array form,
which is what I'm building now. 

1. H-bridges work great! But they're expensive: consider just using amplifiers
   (e.g. a transistor or op amp) to go higher voltage
   1. For 6 transducers at 25V (50Vpp) I measured a 60mA draw -- is 10mA for a
      single transducer enough to justify an H-bridge
1. Consider inductors to impedance match (absorbs the "shock back" from the
   transducers, which can be modelled as capacitors returning some energy into
   the H-bridge)
1. Consider how you're changing the duty cycle of the wave (what resolution of
   audio can you obtain?)
    1. The obvious answer is that the source board carries a variable duty-cycle
      PWM which can be easily computed on any CPU
    1. What's still not obvious is if my plan of having PIOs detect the rising
       edge of that `SYNC` signal, measuring the duty cycle, then propagating
       that + phase shifts to each of the 10 channels it controls -- all in
       under 25us -- will work?
1. Affirmation: definitely interlace the transducers to halve the effective
   horizontal pitch

He also showed me an alternative ultrasonic transducer called an [electrostatic
transducer](https://www.senscomp.com/product/pid-604142-series-600-instrument-grade-ultrasonic-transducer/).
I'm using piezoelectric transducers: I drive current into piezoelectric
crystals tuned to resonate at 40kHz, which then move a cone-shaped diaphragm to
push volumes of air. These are, apparently, terribly impedance matched to air.
What this means is that a lot of the signal reflects, leading to lower intensity
transmission and worse power efficiency. Electrostatic transducers greatly
improve upon this. These are constructed by surrounding a membrane, a metallized polymer
film (like Kapton), with two electrodes. The top electrode is perforated to
control air flow which tunes damping. A large DC voltage of 100V-300V is applied
across the electrodes, which primes the membrane. Then a smaller AC voltage at
our oscillation frequency oscillates the membrane to move air. While these are
really well impedance-matched to air, they're actually limited by the breakdown
voltage of air between the electrodes (the point where air conducts and we see
sparks). 

Electrostatic transducers were actually first made for polaroids to range-detect
for auto-focusing. So cool! You can think of them as the macro versions of [CMUT
transducers](https://pmc.ncbi.nlm.nih.gov/articles/PMC3158704/), which are the
nano-fabricated evolution of ultrasound technology (enabling *much* denser
phased arrays!). Butterfly and Versonics are two big companies that manufacture
these. I've known about these much longer as ultrasound is highly relevant in
BCI for neuromodulation. 

### Pick & Place
In addition, this week's exposure to the pick & place machine opened up
automated part placement as a possibility for my boards as well. I'll be placing
~20 H-bridges and caps, so we're at the borderline of it being a worthwhile time
investment to automate this process. In reality I'd probably spend less time
just soldering myself, but just the knowledge of it being automated could be
a satisfying return on investment. 

---

---

# Artifacts