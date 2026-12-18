---
title: Week 3 - Embedded Programming
post-created: 2026-09-23
post-updated: 2026-10-01
source: https://academy.cba.mit.edu/classes/embedded_programming/index.html
---
![300 individually simulated particles bouncing against walls of the OLED display with adjustable gravity](https://drive.google.com/file/d/1weGNeW4OLa5V2mPltYRcxxlufTUMxxkP/view?usp=drive_link)

# Overview
The goal of this week was to program something on a microcontroller. We were
asked to read a datasheet to understand a microcontroller as well. For my
project, I settled on the early forms of a fluid simulator running on the XIAO
RP2040 and OLED. 

A substantial portion of this blog is devoted to explaining the
internals of an embedded toolchain and how code is flashed to the chip. 

### Peer highlights
This section is meant to highlight some of the projects from this week that
other students in the class made that I found to be *astonishing*. 

1. [Michal Varsanyi](https://pub.cba.mit.edu/863.26/michal.varsanyi/weeks/week03.html): MNIST on the
   XIAO!
2. [Siddharth
   Kulkarni](https://pub.cba.mit.edu/863.26/siddharth.kulkarni/index.html):
   `week2.md`: a growing smiley face with *lots* of OLED and float math
   optimization {{later Oct 1 | This also made me realize that float math is
   super slow on the RP2040, so we could greatly optimize our sim by using a
   similar method of purely-integer scaling.}}
3. [Ellen Pan](https://pub.cba.mit.edu/863.26/ellen.pan/week3.html): ray-traced,
   DOOM-like video game

## Learnings
- Allow more time to work
- Coding in C++ is actually pretty fun!
---

# Planning
## Research
**Materials**
1. [Seeed Studio XIAO
   RP2040](https://www.seeedstudio.com/XIAO-RP2040-v1-0-p-5026.html)
    1. [RP2040 Chipset](https://www.raspberrypi.com/documentation/microcontrollers/microcontroller-chips.html#rp2040)
    1. Program in C, MicroPython
    1. 3-color user LED
    1. 264KB SRAM    
    1. 2MB Flash
    1. I2C x1, UART x1, SPI x1
    1. Does *not* have:
        1. Wireless
        1. Accelerometer
    1. [Wiki](https://wiki.seeedstudio.com/XIAO-RP2040/#resources),
       [datasheet](https://files.seeedstudio.com/wiki/XIAO-RP2040/res/rp2040_datasheet.pdf),
       [schematic](https://files.seeedstudio.com/wiki/XIAO-RP2040/res/Seeed-Studio-XIAO-RP2040-v1.3.pdf), 
       
{{group w=1 | Overview of XIAO RP2040 + pinout}}
![](XIAO-overview)
![](xiao-pinout)
{{end group}}

2. [QPAD](https://forge.cba.mit.edu/quentin.bolsee/qpad-xiao)
    1. Six capactive touch sensors
{{group w=1 | QPAD. (left) exterior (right) circuit}}
![](qpad-solder)
![](qpad-circuit "fit")
{{end group}}

```
P03: touch pad 0
P04: touch pad 1
P02: touch pad 2
P27: touch pad 3
P01: touch pad 4
P26: touch pad 5
P06: display SDA
P07: display SCL
```

3. [OLED](https://www.amazon.com/Self-Luminous-Display-Compatible-Arduino-Raspberry/dp/B09JWN8K99/)
    1. *Probably* the
       [SSD1306](https://academy.cba.mit.edu/classes/output_devices/OLED/SSD1306.pdf)
       linked in HTMAA output devices?
    1. 128x64
    1. I2C comms
    1. Examples at "OLED" on [output
       devices](https://academy.cba.mit.edu/classes/output_devices/index.html)

![SSD1306 Block Diagram](SSD1306-block) 

## Brainstorming ideas
Most cool things (wearables, IoT) involve wireless, and usually motion sensors.
We don't have either of those, which narrows the space of my ideas. Another
desire would be to make this work relevant to my [final
project](weekly.html?post=final-project). Given that the final project involves
controlling output devices (ultrasonic transmitters), it seems hard to do with
just the "brain". One way we could be *clever* about this is to spend this week
doing the **math** for the final project, and culminating it in a neat visual on
the OLED!

**Novel**
1. [Dance Dance
   Revolution](https://en.wikipedia.org/wiki/Dance_Dance_Revolution) on QPAD
1. Dungeon crawler game
1. 3D graphics renderer (have always wanted to make one of these)

**Final Project Related**
1. Wave / diffraction simulator
    1. 4 buttons control position of source
    2. Q0 controls type of source (collimated, point source)
    3. Q1 spawns source in scene with various structures to defract & reflect
       against 
1. Spectrogram visualizer (MacBook Mic -> USB -> RP2040 -> FFT -> OLED){{later
   Sep 29 | I realize I don't want to add additional dependencies to my MacBook
   in case the in-class show&tell provides just standard USB power. Cooler to
   have a standalone program on the device.}}

That's enough brainstorming for now... let's get on to flashing some code so we
ground ourselves in how hard this'll be. 

---
# Work Notes
## Preparation
Soldering the QPAD was not a big problem. I followed the very well-documented
[guide](https://pub.cba.mit.edu/quentin.bolsee/qpad-page/soldering/) prepared by Quentin, and was all set in ~25 mins. 

Originally I was unable to view the [QPAD
docs](https://forge.cba.mit.edu/quentin.bolsee/qpad-xiao) due to an
[issue](https://github.com/go-gitea/gitea/issues/35690) in ForgeJo. However,
Niel recommended the workaround to view in a private browser, which worked perfectly!

### Toolchain
I like to work in VSCode, and have done a fair bit of embedded programming
before in classes (6.1903, 6.191, 6.3100, 6.115, 6.205) and independent projects ([Lucid](https://hectorastrom.com/projects/lucid),
[Flopper](https://hectorastrom.com/projects/flopper)). Thus, I've been through the struggle of setting up a dev environment
enough times so it's *relatively* seamless at this point. Although
Arduino often works better out of the box, I **hate** that you're limited to one file scope at a time. Thus,
I like to struggle through [PlatformIO](https://platformio.org/) until things
work. Thankfully, [seeed
studio](https://wiki.seeedstudio.com/xiao_rp2040_with_platform_io/) had a guide
for this!

Before walking through my installation process for PlatformIO, I'd like to
endeavor to **explain *what* PlatformIO is and why it is necessary**. PlatformIO is
a general build and dependency manager for embedded programming. Rather than
locking us into one development environment per chip family, PlatformIO seeks to
work across all programmable embedded devices through a modular `platform.ini`
file. This special file tells PlatformIO which board, framework (code that talks
to the hardware, e.g. [pico-sdk](https://github.com/raspberrypi/pico-sdk)), and libraries
we're using, in addition to how to upload code and debug. It then gathers these
scripts and tools into `~/.platformio` and runs the complete pipeline with its
`pio` [CLI](https://en.wikipedia.org/wiki/Command-line_interface). This lets me
work in VSCode, using the same workflow, for every MCU! 

Let's walk through that chain from `C` code written --> program uploaded on MCU,
starting with an explanation of MCU memory.

The RP2040 (and most microcontrollers) come with four types of memory:

0. **Registers** (inside each of the 2 Cortex-M0+ cores): 16 registers used for
   internal computation.
1. **ROM** (16KB, on-chip): non-volatile, read-only memory set by physical wiring of the chip at the factory, containing our
   bootrom (see below)
2. **SRAM** (264KB, on-chip): Volatile, read/write memory. Stack and heap live here. 
3. **Flash** (2MB on Seeed XIAO, off-chip): Non-volatile, read/write memory. Writeable through a special
   procedure. Programs are stored here and executed from it.
    1. Flash is erased in blocks of >4 KB, and programmed in pages of 256 bytes.
    1. While flash is programmed it cannot execute code, so writing code must
    live in ROM or SRAM.


I write C or C++ code, which a compiler (`arm-none-eabi-gcc`/`g++`) turns into
`.s` assembly then `.o` "relocatable object files": the machine code for one
`.c` source file, plus a list of symbols it needs from other files. All `.o`
files are 
then passed to the "linker", a program responsible
for placing each section of machine code at an address specificed in the linker
script (code in flash, variables in RAM). The linker transforms the
`.o` into an `.elf` file, standing for "Executable and Linkable Format", which is
just the machine code with the write addresses in memory resolved. `objcopy` or
`picotool` are two pieces of software that turn the `.elf` into the
`.hex/.bin/.uf2` to be flashed.

To flash the program, we need a separate program called the "flasher" (e.g. `picotool`). Flash is
writeable, but not like RAM. It must be deleted in large blocks and written in
smaller pages. This is orchestrated by code run outside of the flash. On our
RP2040, that code is usually the `bootrom` burned into the ROM at the factory.
Since board designers pick the flash seperate from the chip, the ROM can't know
what type of flash it's writing to, so it defers the actual details of writing
to flash to a 2nd, 256-byte program at the top of flash called `boot2`. `boot2`
makes writing to flash much quicker, and concludes the process of uploading our
code. 

*[Conversation
link](https://claude.ai/share/0a25f9d6-0b7b-42a7-9a3a-6f0273ecbc3e) where I got
this straight.*

#### PlatformIO Setup
[Guide](https://wiki.seeedstudio.com/xiao_rp2040_with_platform_io/)

I had previously used a Seeed Studio board, so I updated my `pio` packages
```bash
pio pkg uninstall -g -p "SeeedStudio"
pio pkg install -g -p "SeeedStudio=https://github.com/Seeed-Studio/platform-seeedboards.git" --force
```

Then I proceeded to create a new project in PlatformIO, only to run into an
issue immediately (*we haven't even tried uploading code yet!*)

![PlatformIO complaining on project creation](pio-error "w=1/2")

This error popped up because I have a default configuration in my `.git` config
to always substitute `https://github.com/` urls with `git@github.com` SSH links.
For some reason these SSH links were being blocked when `pio` tried to use them
to download the necessary packages from GitHub.

Spoke with Claude, who recommended running the following in the partially
initialized `pio` project
```bash
GIT_CONFIG_GLOBAL=/dev/null pio run
```
This resumes the setup while temporarily voiding my Git config, enabling us to
download the public repos without conflicting with my Git config. 

At the end of setup we saw another error:
```bash
Linking .pio/build/seeed-xiao-rp2040/firmware.elf
/Users/hectorastrom/.platformio/packages/toolchain-rp2040-earlephilhower/bin/../lib/gcc/arm-none-eabi/14.2.0/../../../../arm-none-eabi/bin/ld: .pio/build/seeed-xiao-rp2040/libFrameworkArduino.a(main.cpp.o): in function `main':
main.cpp:(.text.startup.main+0xde): undefined reference to `setup'
/Users/hectorastrom/.platformio/packages/toolchain-rp2040-earlephilhower/bin/../lib/gcc/arm-none-eabi/14.2.0/../../../../arm-none-eabi/bin/ld: main.cpp:(.text.startup.main+0xe2): undefined reference to `loop'
collect2: error: ld returned 1 exit status
*** [.pio/build/seeed-xiao-rp2040/firmware.elf] Error 1
```

This is the linker from before complaining that our `main.cpp` script (which we
hadn't yet created!) was missing our `setup()` and `loop()` functions, which
must always be present. Perhaps running `pio run` was the step beyond what we
should have done to continue setup, causing it to complain that we're missing a
script (no boilerplate was created for us). In any case, this was easily solved
by creating a simple `main.cpp` to blink an LED.

```C
#include <Arduino.h>

void setup() {
  pinMode(LED_BUILTIN, OUTPUT);
}

void loop() {
  digitalWrite(LED_BUILTIN, HIGH);
  delay(500);
  digitalWrite(LED_BUILTIN, LOW);
  delay(500);
}
```

![XIAO RP2040 board with LEDs labelled](rp2040-schematic)

This starter code given in the guide simply blinks the RGB LED in the top right, specifically on
the red channel. This is not totally what I expected (why would `LED_BUILTIN`
just point to GPIO17?), but was enough
proof-of-life for me to believe that flashing is working fine! Jump to [test
programs](#test-programs) to see me test some more complicated code using the full
force of the QPAD.

One note about the above program is the inclusion of the `<Arduino.h>` header.
This might seem peculiar at first given we're programming a chip made by
Raspberry Pi, not Arduino. The thing to note, as Neil said in class, is that
Arduino is *many things*, and one of them is a standard API for basic functions
(like blinking an LED, or accessing pins). Each chip family gets their own
implementation of the Arduino core API. In particular, we are grabbing
[arduino-pico](https://github.com/earlephilhower/arduino-pico), which was one of
the dependencies in our setup process. 

![Structure of the PlatformIO Project. This `platform.ini` file is
all we need to build this project, with a canonical directory structure to go
around it. On first build all the necessary dependencies for the XIAO RP2040
will be fetched](pio-directories.png "fit")

#### `pio` CLI Reference
```bash
pio run                  # build only
pio run -t upload        # build (if needed), then flash
pio run -t clean         # delete build artifacts
pio run -t upload -t monitor   # flash, then open serial monitor
pio device monitor       # serial monitor on its own
```

We can separate code files (to keep many test files within one project) using
*environments* added to `platformio.ini`
```
[env:seeed-xiao-rp2040]
platform = SeeedStudio
board = seeed-xiao-rp2040
framework = arduino
build_src_filter = +<main.cpp>

[env:blink-RP2040]
extends = env:seeed-xiao-rp2040
build_src_filter = +<blink-RP2040.cpp>

... etc
```

Then upload with `pio run -e blink-RP2040 -t upload`

---

## 1. Reading a datasheet
One big task of this week was to read a datasheet. I chose to read sections of the 646 page RP2040 datasheet, which Niel extoled as
a pleasure to read.  

## Test Programs
I want to code in C++, since I have much more experience in Python (though never
MicroPython, so I am slightly intrigued). 

### RP2040
[blink-RP2040.cpp](https://forge.cba.mit.edu/quentin.bolsee/qpad-xiao/src/branch/main/code/Arduino/blink_RP2040/blink_RP2040.ino)
    - Blinks green only on the top RBG LED. Works great. 

### OLED
[test_display.cpp](https://forge.cba.mit.edu/quentin.bolsee/qpad-xiao/src/branch/main/code/Arduino/test_display_RP2040/test_display_RP2040.ino#)
    - Worked once additional libraries were installed.

The previous code had an additional dependency, which reminded me that
dependencies must be added explicitly in our `.ini`:
```
lib_deps =
    adafruit/Adafruit SSD1306@^2.5.7
    adafruit/Adafruit GFX Library@^1.11.9
```
All libraries can be found in the [PlatformIO
Registry](https://registry.platformio.org/search). These are installed on next
build. 

![Isn't that just lovely 😊](hello-world)

### QPAD
[test_touch.cpp](https://forge.cba.mit.edu/quentin.bolsee/qpad-xiao/src/branch/main/code/Arduino/test_touch_RP2040/test_touch_RP2040.ino#)
    - Works well, except for `Q0`, which is being flakey.

It seems worthwhile to dig into how this code to detect touches works.
Capacitive touch pads work by detecting a difference in voltage rise time when
not being touched (very low capacitance, just through board and wires) and when
being touched (much higher capacitance through your body).  

When rise time is beyond a certain threshold, we say that the sensor is being
touched. This `THRESHOLD` is likely chosen empirically, since it'd be difficult
to exactly know our capacitance, the duration of each `for` iteration, the
internal pull-up value, etc. — but it's all physics, and we definitely could
compute the *exact* right threshold!

Touches are detected in this loop, which runs continuously in `setup()`:
```C
#define THRESHOLD 6
int touch_pins[N_TOUCH] = {3, 4, 2, 27, 1, 26};
int touch_values[N_TOUCH] = {0, 0, 0, 0, 0, 0};
bool pin_touched[N_TOUCH] = {false, false, false, false, false, false};

void update_touch() {
  int t; // hold time
  int t_max = 200; // max hold time
  int p; // temp variable for pin number through our 6 touch pins

    // Loop through all pins
    for (int i = 0; i < N_TOUCH; i++) {
        p = touch_pins[i];

        pinMode(p, OUTPUT); // set pin as an output
        digitalWriteFast(p, LOW); // faster pin write
        delayMicroseconds(25); // discharge pin to 0V

        pinMode(p, INPUT_PULLUP); // release pin from LOW to start charging through pull up
        
        // measure time to rise
        t = 0;
        while (!digitalReadFast(p) && t < t_max) {
            // Keep accumulating t while pin is low until t_max
            t++;
        }
        touch_values[i] = t;

        // if rise time on pin was > THRESHOLD (chosen empirically), call that a touch
        pin_touched[i] = touch_values[i] > THRESHOLD;
    }
}
```
---

Cool! So I'm pretty confident my hardware works. Now it's time to make something
original with the ~day I left for myself to do this (procrastination...). 

## 2. Main Program: Fluid Simulation
One idea that was not part of my [brainstorming](#brainstorming-ideas) is a
fluid simulation. A while back I saw this [fluid simulation
pendant](https://mitxela.com/projects/fluid-pendant), which I just thought was
so cool! Although we don't an onboard accelerometer, I figure I can use the QPAD
D-Pad as an interface to rotate gravity. 
![Inspiration - fluid sim pendant](pendant "w=1/2")

![Fluid simulation controls using D-Pad](fluid-sim-controls "w=1/2 fit")

There are three things I *have no clue* how to do (yet):
1. Control each individual pixel on the SSD1306 128x64 OLED display (easy)
2. Simulate a single particle under a changing frame of gravity (medium) 
3. Simulate *many* (max of 8192!) particles interacting with each other, with collision boxes
   all computed efficiently (hard)

*[Public chat](https://claude.ai/share/99fa8dec-133a-4a66-91db-8c53a0f2ca67) where I brainstorm solutions to these*

### 1. Controlling an individual pixel on the OLED
The SSD1306 is controlled through the `Adafruit_SSD1306`
[library](https://registry.platformio.org/libraries/adafruit/Adafruit%20SSD1306)
and the `Adafruit_GFX`
[library](https://registry.platformio.org/libraries/adafruit/Adafruit%20GFX%20Library),
which is a dependency of `SSD1306`. The `GFX` library adds extra utilities for
drawing graphics, which I don't expect to use. 

Displaying individual pixels turned out to be easy. Aside from setup boilerplate
for the OLED, the main method is `display.drawPixel(x, y, color)`. "Drawing"
writes to the screen buffer, while `display.display()` actually writes to the
screen. Full code is
[here](ROOT/fluid-sim/src/display-pixel.cpp). 
```C
// ...
Adafruit_SSD1306 display(SCREEN_WIDTH, SCREEN_HEIGHT, &Wire, -1, 1700000UL, 1700000UL);

// ...
void loop() {
    // Common to draw in the loop, which runs as fast as the processor can
    display.clearDisplay();
    loadPixel(5, 5);
    loadPixel(5, 63);
    loadPixel(50, 20);
    display.display(); // must be called after loading
}

void loadPixel(int x, int y) {
    display.drawPixel(x, y, SSD1306_WHITE);
}
```

The SSD1306 communicates with our RP2040 over I2C. In "Fast mode", this rate is
400kHz for the display, which can be set using the `Wire.setClock()` function.
We need to write `128 * 64 bits = 1024 bytes` each frame, with additional
bytes for control and peripheral address. Each byte is transferred over 9 `SCL`
clocks, at `2.5` us per clock (1/400kHz). This puts us at `~23.1` ms per frame or a
theoretical maximum of `43` fps over I2C to this display. So this is the target
we cannot exceed.

### 2. Simulate a single particle under gravity
Now for the physics. 

One tempting option is the use the [Adafruit
Pixeldust](https://github.com/adafruit/adafruit_pixeldust) library which, to my
surprise, exists to solve precisely the issue I'm here to solve. It implements
the
crude multi-particle collision simulation that we seek to build here. 

While I reserve my right to use this as an option if all goes south, I want to
first attempt and intellectually engage with the task of building this myself.

#### Planning the implementation
To simulate just one particle, we'll need to keep track of its position,
velocity, and acceleration constant. Each frame the velocity is increased by
acceleration unless the direction of acceleration is blocked by an obstacle (the
bounds of the screen). Then, the pixel is translated by its resultant velocity each
frame. 

We'd like movements to be precise; thus, we'll need the ability to track floats.
RP2040 has a floating point library baked into the ROM. Information about this
could be found on page 120 of the
[datasheet](https://files.seeedstudio.com/wiki/XIAO-RP2040/res/rp2040_datasheet.pdf).

> **Aside: back of the napkin cycle math**
>
> One interesting thing this datasheet tells us from pg 121-124 is the **average
> cycles** per floating point operation. Notably, float additions, subtractions
> and division are ~71-74 cycles, multiplications are 58 cycles, and float
> comparisons are 25 cycles. Our RP2040
> clock runs at 133MHz. 
> 
> Some basic math to see if this is possible at the frame
> rate we want, with no optimizations considered and ignoring collisions for
> now: if we were trying to simulate ~2000 independent particles (1/4 of the
> OLED covered), computing 2 additions (velocity += acceleration; position +=
> velocity) and 4 comparisons (position against all walls), that would cost
> `2000*(2*71 + 4*25)=484000 cycles` which on our 133MHz clock takes
> about `3.6ms`. At that cost (assuming there were no cycles anywhere else) we'd
> be able to run at `~275` FPS. While this is very crude, this gives me some
> assurance that **the bottleneck is in the SSD1306's refresh rate**, not the
> RP2040's computation.


Floating point ops are implemented in the Pico SDK (`pico-float`:
[link](https://pip-assets.raspberrypi.com/categories/609-microcontroller-boards/documents/RP-009085-KB-4-raspberry-pi-pico-c-sdk.pdf#group_pico_float)).
These are evoked automatically to substitute any `math.h` ops to be optimized on
the RP2040. Since `math.h` is included with `Arduino.h`, we're all set to just
write as we normally would in Python, or something.

One important note: floats must be declared explicitly like `0.5f` rather than
`0.5`, which would become a double. It's much more optimized this way. 

For later
on when we're changing the angle of gravity (and will need the horizontal and
vertical components from sin and cos) we'll use `sinf` and `cosf` included as
part of `math.h`.

#### Code implementation
This type of code I have memory of writing earlier in my game development days.
The core idea is simple: maintain state variables for the `ACCEL`, `vel`, `pos`,
and `state` of the single particle, where `state` is an `enum` indicating
whether the particle is colliding with a wall. `ACCEL` is a constant I define to
be `9.8`, which has a real life meaning, but hardly any meaning when the refresh
rate of my `loop()` method is unknown (I suppose it *could* be computed), the
screen is so small, and I have additional control variables like `DT` which are
tuned independently to make timesteps relatively small. 

Each iteration of `loop()` simply calls the 4 methods of
`update_state/vel/pos()`{{later Sep 30 | Realize now that state should be
updated **last**, otherwise collisions are lagging one timestep. Still looked
fine for a single particle.}} and `loadPixel()`. State variables are kept global,
hence the methods are void and require no inputs. 

```C
void loop() {
    display.clearDisplay();
    update_state();
    update_vel();
    update_pos();
    int x = static_cast<int>(pos[0]);
    int y = static_cast<int>(pos[1]);
    loadPixel(x, y);
    display.display(); // must be called after loading
    delay(1); // ms (reduce refresh rate)
}
```

The full code can be found [here](ROOT/fluid-sim/src/single-particle-fall.cpp). 

![](https://drive.google.com/file/d/1wXK0EQ5bEYo_wcpedbahRdm9Xeq-JJBG/view)


### 3. Simulate many particles
It seems like real fluid simulations (surprise surprise!) use complicated
algorithms like [SPH](https://arxiv.org/html/2403.11156v1). 

For our purposes, we'll simply model many particles without collisions for now.
I know: I really wanted collisions, too. But I unfortunately ran out of time
before the presentations, so I figured it's better to have many particles
anyway.

The full code can be found [here](ROOT/fluid-sim/src/multi-particle-gravity.cpp). 

This time, the main loop acted on a `Particle` object, of which I have a list
with all the particles.
```C
void loop() {
    display.clearDisplay();
    for (int i = 0; i < particle_count; i++) {
        Particle &p = particles[i];
        update_vel(p);
        update_pos(p);
        loadPixel(p.x, p.y);
    }
    display.display(); // must be called after loading
}
```
At initialization, we set the particle x position at `i % 127` for all the
particles and the y at a random value from `0-31` (so if there are `127*3`
particles then we'd have three in a column). To obtain the random value, we use
the built-in `RP2040` random number generator. Read about it
[here](https://arduino-pico.readthedocs.io/en/latest/rp2040.html#uint32-t-rp2040-hwrand32). 
```C
std::mt19937 gen(rp2040.hwrand32());
```

Each particle is updated according to a velocity update and position update. An
improvement from last time is that state is updated in the `update_pos()`
method, with a helper called `bounce()` that handles bouncing. 

```C
// apply acceleration (gravity) to velocity
void update_vel(Particle &p) {
    p.vx += ACCEL[0] * DT;
    p.vy += ACCEL[1] * DT;
}

// integrate position, then resolve any wall collisions
void update_pos(Particle &p) {
    p.x += p.vx * DT;
    p.y += p.vy * DT;
    bounce(p.x, p.vx, BOUNDS[0], BOUNDS[1], p.collide_horiz);
    bounce(p.y, p.vy, BOUNDS[2], BOUNDS[3], p.collide_vert);
}

// if pos left [lo, hi], reflect it back across the wall and reverse + damp vel.
// the overshoot is damped too, since it's distance traveled after the bounce
void bounce(float &pos, float &vel, float lo, float hi, bool &collided) {
    collided = false;
    if (pos < lo) {
        // only apply bounce on the distance it OVERTRAVELLED past the floor
        pos = lo + (lo - pos) * DAMP_COEFF;
        vel = -vel * DAMP_COEFF;
        collided = true;
    } else if (pos > hi) {
        pos = hi - (pos - hi) * DAMP_COEFF;
        vel = -vel * DAMP_COEFF;
        collided = true;
    }
}
```

Velocity updates are trivial. Position updates are just an discrete-time
integration (summation) of velocity, with an additional function called
`bounce()` to handle edge effects of colliding with walls. When colliding with a
wall, we compute how much farther the particle *would have* traveled past the
wall, then reflect that distance back *away* from the wall by a certain damp
coefficient. 

See this demo video for the bouncing effect!

![The demo from the top!](https://drive.google.com/file/d/1GsEl5f26EmOXRnad3ndABbgKXlaS5Tgg/view)

### 3.1. Changing gravity with DPAD
Now I wanted to add DPAD controls for gravity. I made the DPAD left/right
adjust the horizontal gravity continuously, and the DPAD up/down adjusts the
vertical gravity. 

We started from the same capacitive discharge method as the DPAD control example
used. Then we had a simple `switch(case)` statement to adjust gravity
continuously depending on the button pressed.

The full code is [here](ROOT/fluid-sim/src/multi-particle-dpad-gravity.cpp).

![300 particles with gravity!](https://drive.google.com/file/d/1weGNeW4OLa5V2mPltYRcxxlufTUMxxkP/view?usp=drive_link)


### 3.2. Adding collisions
Ran out of time! For a future project...


---
# Other work
A lot of this week was actually spent continuing to develop my website, so it
becomes a platform where I can freely compose my ideas not try to jam them into
constraints of HTML. The new features added to the website were:
1. Inline revisions{{later Sep 28 | I found last week that I would constantly be *wrong* in my assumptions of
       how to do something, and only be able to correct them later. I wanted a
       good syntax to do this that felt natural to me and the reader.}}
2. On-theme images (polariods + tape: all randomized in style)
3. Table of Contents, per-post (right side)
4. Weekly list of posts (left side)
5. `Code` syntax highlighting + boxing
6. Optimizations (image preloads, marked library local copy, pre-fretching `md`
   files)

## Using Javascript libraries locally
This section has more detailed notes on how exactly we set up code syntax
highlighting to work with our `marked` library — the library I currently use to
convert my weekly posts, writtin in `markdown`, into `HTML`.

The process of downloading a local copy of `marked`, which was optimization step
6 above, was very similar.

### 1. Download `marked-highlight` and `highlight-js` languages

```bash
# build a spot to download the library to
mkdir -p assets/js/vendor/hljs/languages assets/css/vendor

# use curl --silent --fail --output to quietly and safely download marked-highlight (code highlight support in marked) library to folder
curl -sfo assets/js/vendor/marked-highlight.js https://cdn.jsdelivr.net/npm/marked-highlight@2.2.4/src/index.js

# use curl to download highlight.js, the set of syntax highlighting rules we'll need to source to marked-highlight
curl -sfo assets/js/vendor/hljs/core.js https://cdn.jsdelivr.net/npm/@highlightjs/cdn-assets@11.12.0/es/core.min.js

# download C++, Python, JS, and Bash language support specifically
# full list here: https://highlightjs.org/download
for l in cpp python javascript bash; do curl -sfo assets/js/vendor/hljs/languages/$l.js https://cdn.jsdelivr.net/npm/@highlightjs/cdn-assets@11.12.0/es/languages/$l.min.js; done

# download GitHub color theme
curl -sfo assets/css/vendor/hljs-github.css https://cdn.jsdelivr.net/npm/@highlightjs/cdn-assets@11.12.0/styles/github.min.css
```

### 2. Connect libraries to `marked` in `render.js`
```js
// Core JS libraries
import { markedHighlight } from "./vendor/marked-highlight.js";
import hljs from "./vendor/hljs/core.js";
// Import specific languages
import cpp from "./vendor/hljs/languages/cpp.js";
import python from "./vendor/hljs/languages/python.js";
import javascript from "./vendor/hljs/languages/javascript.js";
import bash from "./vendor/hljs/languages/bash.js";

// Syntax highlighting for ```lang code blocks
Object.entries({ cpp, python, javascript, bash }).forEach(([name, lang]) =>
  hljs.registerLanguage(name, lang),
);
hljs.registerAliases(["arduino", "c", "ino"], { languageName: "cpp" });
// add markedHighlight to marked core
marked.use(
  markedHighlight({
    langPrefix: "hljs language-",
    highlight: (code, lang) =>
      hljs.getLanguage(lang) ? hljs.highlight(code, { language: lang }).value : code,
  }),
);
```

### 3. Preload libraries in `weekly.html` template
In `head.script`:
```html
<link rel="stylesheet" href="assets/css/vendor/hljs-github.css">
<link rel="modulepreload" href="assets/js/vendor/marked-highlight.js">
<link rel="modulepreload" href="assets/js/vendor/hljs/core.js">
```

### 4. Styling in styles.css
```css
/* Code blocks are the <pre> tag (AKA pre-formatted text) */
pre {
    background: #fbfaf3;
    border: 1px solid #ddd;
    border-radius: 6px;
    padding: 0.9rem 1rem;
    overflow-x: auto;
    /* long lines scroll instead of widening the page on mobile */
    line-height: 1.45;
}
```

---

# Artifacts

{{downloads}}
[display-pixel.cpp](ROOT/fluid-sim/src/display-pixel.cpp)
[single-particle-fall.cpp](ROOT/fluid-sim/src/single-particle-fall.cpp)
[multi-particle-gravity.cpp](ROOT/fluid-sim/src/multi-particle-gravity.cpp)
[multi-particle-dpad-gravity.cpp](ROOT/fluid-sim/src/multi-particle-dpad-gravity.cpp)
{{end downloads}}
