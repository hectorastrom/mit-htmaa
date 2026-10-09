---
title: Final Project - Sound Laser
post-created: 2026-09-26
post-updated: 2026-09-27
---
## Description
For my HTMAA final project, I will be building a "sound laser," capable
of tracking indivduals and directing a beam of sound to only one person out of
two separated by <1m. There are two main parts to this project:

1. Steerable acoustic phase array
2. Computer vision 3D tracking system

## Planning
This section describes how I will use each week of the curriculum as a time to
make progress toward this final project. 

1. **Week 1** (planning): complete before idea
1. **Week 2** (laser cut): complete before idea
1. **Week 3** (embedded): side quest
1. **Week 4** (3D scan + printing): side quest - learn 3D print and CAD better
1. **Week 5** (electronics design): design PCB for all ultrasound transmitters
1. **Week 6** (electronics production, PCB mill): print PCB for hex ultrasound
   transmitters
1. **Week 7** (CNC): sound laser hexagonal housing 
1. **Week 8** (input devices): camera localization/tracking system
1. **Week 9** (output devices): motor tracking from camera tracking; drive all speakers
1. **Week 10** (wildcard week, molding/casting): 
1. **Week 11** (mechanical, machine design): tracking mechanism, machine tilt
1. **Week 12** (networking, communications): wireless microphone / RC controller to
   steer? 
1. **Week 13** (system integration)

## Week-by-week Progress
### Week 1
Ideate heavily. Settle on sound laser as a my 10th idea. 

### Week 2
Finished before my idea. CAD skills will definitely be transferrable.

### Week 3
Didn't see any great way to turn this embedded week into progress toward my
final project. Hence, I spent a good bit of time on the low-level processes:
understanding the tool chain and limits of my processor. There will certainly be
a big embedded component to my final project, but it will mainly come in week 9
when we control output devices.

### Week 4
This week's challenge was to make something that cannot be made subtractively.
The hexagonal housing for the sound laser can just as well be made on the CNC as
the 3D printer, given we have a small enough bit for the metal pin holes on the
hexagon. Thus, I will save the manufacturing of that part for week 7. 

This week I did do substantial research toward the final project electronics,
including ordering the parts (mainly the ultrasonic transmitters) so that they arrive in time.

### Week 5
Ordered the parts!
![Order with the transmitters](transmitter-order.png "w=1/2")

The datasheet I found on an[ Ali Express
page](https://www.aliexpress.us/item/3256805461011910.html?src=google&src=google&albch=shopping&acnt=708-803-3821&isdl=y&slnk=&plac=&mtctp=&albbt=Google_7_shopping&aff_platform=google&aff_short_key=UneMJZVf&albagn=888888&ds_e_adid=&ds_e_matchtype=&ds_e_device=c&ds_e_network=x&ds_e_product_group_id=&ds_e_product_id=en3256805461011910&ds_e_product_merchant_id=5491425619&ds_e_product_country=US&ds_e_product_language=en&ds_e_product_channel=online&ds_e_product_store_id=&ds_url_v=2&albcp=19558607238&albag=&isSmbAutoCall=false&needSmbHouyi=false&gad_campaignid=19566915268&gbraid=0AAAAAD6I-hFIErgRPKLcN0i_C4SK-3mKJ&gatewayAdapt=glo2usa)
with the same part (but much more expensive!)
![Ostensible data sheet of transmitters](data-sheet "fit")

Important details in this data sheet is the center frequency of 40kHz (good
sweet spot of precision and power in air) and the size (10mm can be tightly packed).

## Background
The goal is to build a device capable of steering an acoustic beam toward a
single person that a person standing next to them cannot hear. The content of
that beam should be legible, either emitting some recognizable music or even
spoken words that can be understood. 

In order to do this, we need some way to direct sound more precisely, and for
that we'll rely on the principles of **constructive and destructive
interference**. Sound, a mechanical wave propagating through a physical medium,
composes additively. That is, two "pure tones" (waves of a single frequency) of
the same frequency driven at the *same phase* (no start offset) will add together
into a wave of the same frequency but *double* the amplitude: this is called
constructive interference. On the other hand,
two matched frequency pure tones offset by $180\deg$ or $\pi$ radians will 
perfectly cancel each other out into a zero amplitude wave: called destructive
interference.

A single speaker typically produces sound in the <20kHz range, emitted radially
out from the source. TODO: resume

Human hearing ranges from 20-20000 kHz, so
an initial idea might be to design a 

 Destructive interference occurs when
$d\sin(\theta) = \lambda$ 

Why 40kHz transmitters specifically? Why not higher? lower? is there a physics
reason or a practicality reason (e.g. what people make?)

- Human speech ranges from 50-8000Hz

- Non-linear acoustics

A *transducer* is simply a device that converts one type of energy into another
(e.g. electricity to mechanical vibrations on a piezoelectric). So an ultrasonic
transducer is a general term. What we need for this project are specifically
ultrasonic **transmitters**. 

### Relationship to other coursework
Optics calculations in 6.2540, a Nanofabrication class I'm taking this semester,
inspired the idea for a phased array. Spectroscropy, photolithography, and
almost everything nano revolves around exploiting critical distances of
constructive / destructive interference, which is one of the core principles of
this prospective project.

Lab 3 in 6.2050, MIT's FPGA course, revolved around SPI, UART, and processing
audio input from a microphone. 

## Resources
### Inspiration
1. [Cornell 2012 Phased Array Speaker System](https://people.ece.cornell.edu/land/courses/ece4760/FinalProjects/s2012/tcj26_ecs227/tcj26_ecs227/index.html)
1. [MidJourney full body scanner](https://www.midjourney.com/medical/blogpost)
1. [Sound laser](https://www.youtube.com/watch?v=Z8Ur3uuD610)

### Technical
1. [Explanation of ultrasonic speaker
   arrays](https://www.youtube.com/watch?v=0NwX8F1YZIc&t=2s) (parametric
   speakers)
1. [Nonlinear accoustics](https://en.wikipedia.org/wiki/Nonlinear_acoustics)
1. [Parametric speakers](https://en.wikipedia.org/wiki/Parametric_array)


### Materials
1. Murata 40kHz Transducer
   ([digikey](https://www.digikey.com/en/products/detail/murata-electronics/MA40S4S/4358147?gad_campaignid=20509818233&gbraid=0AAAAADrbLlhKIFV4ZGpINwhg-st1rm6Iw))
   = $6.12/unit
1. MANORISHI 10mm 40kHz transmitter
   ([Alibaba](https://www.alibaba.com/product-detail/MANORSHI-10mm-40kHz-Ultrasonic-Sensor-Transmitter_60757880811.html))
   - $0.60/unit (order min unknown)
1. 


