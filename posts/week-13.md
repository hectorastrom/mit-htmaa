---
title: Week 13 - System Integration
post-created: 2026-12-06
post-updated: 2026-12-18
source: https://academy.cba.mit.edu/classes/system_integration/index.html
---

![Finalized enclosure containing modules and source board](enclosure-front.png)

The goal of this week was to work on system integration for our final projects.
To me, that meant writing code to generate the `SYNC` and `CMD` signals from the
source board -> the baby board ([week 9](week-9.md)), building an enclosure, and updating my final project documentation to be more
chronological and up-to-date.

{{hide}}
### Peer highlights
This section is meant to highlight some of the projects from this week that
other students in the class made that I found to be *astonishing*. 

1. 

## Learnings
{{end hide}}

---

# Source Board Signals
## Connecting Source Board to Baby Board
While waiting for my final modules to arrive, I still want to do some work on
the firmware driving my board. As described in my [final project
page](final-project/index.md), the source board build [last week](week-12.md)
generates the `SYNC` (beat of the drum) and `CMD` (steering direction) signals
for all the downstream modules to consume. These are passed over 2.54mm headers
that put each module flush against each other. At the moment, the [final
modules](final-project/module-circuit.md) have not arrived (expecting them by
Monday 12/7), so we can't directly program them. However, the [week
9](week-9.md) baby board is downsized replica of the final module, using the
same Pico W processor and H-bridge driving circuitry. Thus, we should be able to
debug most of our firmware using this board. 

One problem is that I modified the header pin ordering for the final module by
adding an additional GND between `SYNC` and `CMD`.

{{group w=1 | Source board output (left) vs. baby board socket input}}
![](source-board-output.png)
![](baby-board-input.png)
{{end group}}

> Note: the pin 3 "net" baby board input is a pre-Schottky 5V. Actually
> remembering now that I forgot to solder this Schottky... Doing that first with
> a 1N4001 since that's all we have in stock.

To correct this, I used headers male -> female headers to reorder things. I
didn't connect the second GND between `SYNC` and `CMD`. 

![](female-header-connection.png)


### Investigation: Power Draw
With this board now connected, I tested flashing `tune.py` from week 9 — the
Python script that played Ode to Joy over the ultrasonic array — to the Pico W
now powered by the 20V source board. It sounded great, and I was pleased to see
that my wire count dropped from 2 to 1 and no longer depended on a variable
power supply.

I used a multifunction USB intermediate tester (which I'll just call the USB
intermediate from heron) to confirm a 20V supply and measure power draw on this.
While the variable PSU measured 0.06A on the baby board at 24V a few weeks ago,
I was reading 0.08A while the tune was playing and 0.04A while off here. So I
suppose this is just sampling at higher frequency than the PSU was. That puts my
power draw at 1.6-1.8W while the tune is playing, and 0.8W when not. 

Thus, our updated estimates for power draw of the modules is $1.8 \text{W} / 6 =
0.3 \text{W}$ per H-bridge + transducer. Putting five in a column will probably
not quite 5x this since we still only use one H-bridge, but we're considering
worst case across the board here. Thus, when we scale to 120 transducers (24
independently steerable channels / H-bridges), we expect to see $~36\text{W}$
drawn with music. 

I also ran the `all-six.py` program which just pumps a 50% duty cycle ultrasonic
wave across all six channels (no amplitude modulation that results in sound).
Given that this is higher duty cycle and a held note, we should expect to see
higher wattage. And indeed, the power draw with this program is `2.2W`
continuous. To hold this continuously across 120, we should expect to see $120
\times (2.2\text{W} / 6) = 44 \text{W}$.

I only bought a `45W` brick for this project, though if power becomes a limiting
constraint I can also upgrade to my `96W` laptop charger. It's likely that the
`20V` trigger will ask for the full `5A` capability of USB-PD, but for that
we'll need a specialized E-Marker cable built for the current. By default, `60W`
should be easy to obtain with the standard `3A` output. We'll address this later
if it becomes a problem.

## Signals Overview
The `SYNC` signal is the beat of the drum that all modules sync to. The source
board makes this signal from a combination of three parameters:
1. The carrier frequency (constant 40kHz)
1. The amplitude of the sound at each timestep
1. The overall volume control 

The complicated one is the amplitude of the sound. 

I worked on a notebook called
[signals.ipynb](ARTIFACTS/final-project/code/signals/signal.ipynb) that demonstrated
the structure of the `SYNC` signal. In the end, I realized that *because* the
ESP32-S3 doesn't have any PIOs, it does **not** make sense to generate the
`SYNC` signal separately there and then force downstream PIOs to read and
re-write it. Better to do is to send the content of the data we hope to stream
over the H-bridges (e.g. the byte of sound amplitude of the music at that
moment) and to have the Pico's build the actual moment-to-moment staircase wave. 

> I was unable to write more about the signal design of our final project.
> Descriptions of the signals can be found at the [firmware page](final-project/firmware.md) of my final project.

---

# Connecting Source Board and Module
> Complete documentation of this integration process can be found at the
> [integration page](final-project/integration.md) of my final project.

Electrical integration of the source board and modules proved more challenging
that expected. There were multiple shorts — one from a multimeter probe bridging
20V and GND and one from hot-plugging the two boards together. These shorts were
fixed by replacing the microcontrollers which were fried in the process. All
other components survived. 

---

# Enclosure Design

> This work was completed after this week, but is relevant to document here. The
> complete documentation can be found at the [physical design
> page](final-project/design.md) of my final project.

For the enclosure, I wanted something that could simply hold the modules
together, place the source board accessibly on the opposite face so that the
array could be steered from behind, and feature an adjustable angle alignment so
the Y range could be changed.

The process of creating this involved gathering measurements of all relevant
features of my two boards, brainstorming a kickstand design, and then using LLMs
(GPT 6.3 Astra) to complete the CADs. While I have done all the CAD myself in
prior weeks, the rushed timeline on this final project pushed me to use AI,
which worked very well.

Here's a picture of the final result:
{{group w=1 | The complete assembled enclosure}}
![](enclosure-front.png)
![](enclosure-back.png)
{{end group}}

---

# Other work
## Final project updates
**Documentation**: I updated my final project documentation to be easier to navigate. Last
week in random review, I noticed that Neil had considerable difficulty tracking
what had and hadn't been done with my project thus far, all because the final
project tracking is split into multiple disconnected pages without information
linking them to each other. The fact that I needed to be his sherpa in
understanding my work made me realize that my final project tracking pages need
desperately to be updated. In particular, I want to:
1. Add pictures of final boards build, source board in week 12 and final module
   in the subpage, to the main page of the final project
1. Add a TOC or "map" that guides the reader to what subpages might be of
   interest to them if they want to learn more about different parts of the
   project.
1. Update subpages, like the source board page, to reflect updated decisions
   from newer weeks
1. Cutting detail in my tracking page to be a single paragraph + image of what I
   got done each week for final project. Some weeks will not have anything.
    1. [Alexandre](https://pub.cba.mit.edu/863.26/alexandre.bismuth/index.html#final-project)
       has a great final project progress page to take inspiration from 
1. Remove note-to-self details I generated in my research, like the appendix in module circuit design page,
   which are currently distractors not clearly labelled as "NOT WHAT I DID" 

---

# Artifacts

{{downloads}}
[signal.ipynb (SYNC signal structure)](ARTIFACTS/final-project/code/signals/signal.ipynb)
{{end downloads}}
