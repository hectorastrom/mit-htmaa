---
title: Week 3 - Embedded Programming
post-created: 2026-09-23
post-updated: 2026-09-28
source: https://academy.cba.mit.edu/classes/embedded_programming/index.html
---

# Tasks
- Read datasheet for microcontroller
- write and test a program for an embedded system
    - we're given a little QPAD to for some input ideas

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
1. Spectrogram visualizer (MacBook Mic -> USB -> RP2040 -> FFT -> OLED)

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
endeavor to explain *what* PlatformIO is and why it is necessary. PlatformIO is
a general build and dependency manager for embedded programming. Rather than
locking us into one development environment per chip family, PlatformIO seeks to
work across all programmable embedded devices through a modular `platform.ini`
file. This special file tells PlatformIO which board, framework (code that talks
to the hardware, e.g. [pico-sdk](https://github.com/raspberrypi/pico-sdk)), and libraries
we're using, in addition to how to upload code and debug. It then gathers these
scripts and tools into `~/.platformio` and runs the complete pipeline with its
`pio` [CLI](https://en.wikipedia.org/wiki/Command-line_interface). 

The RP2040 (and most microcontrollers) come with three types of memory:
1. ROM: non-volatile, read-only memory set by physical wiring of the chip at the factory, containing our
   **bootrom** (see below)
2. Flash: Non-volatile, read/write memory, but writeable through a special
   procedure. Programs are stored here
    1. Can only be erased in blocks of >4 KB, and write in pages of 256 bytes.
    1. While flash is programmed it cannot execute code, so writing code must
       live in ROM
3. SRAM: Volatile, read/write memory. Stack and heap live here. 


TODO: this description is wrong rn
I write C or C++ code, which a compiler (`arm-none-eabi-gcc`/`g++`) turns into `.s` assembly then `.o` machine code files. `.o` means
"relocatable object file", and is the machine code for a single `.c` file with a
reference to what it needs from other files. A "linker" is a program responsible
for putting that machine code at the right place in memory, setting up the
stack, and loading a bootup script at the top of flash. The linker turns the
`.o` into an `.elf` file, standing for *Executable and Linkable Format*, which is
just the machine code with the write addresses in memory resolved. We must then
pass the `.elf` to a separate chip called a flasher. Flash, unlike RAM, is not
writeable. Thus, we either require that the microprocessor we're given has a
**bootrom** permanently burned into flash, or a hardware debug port (like JTAG)
that can read program memory from two pins. The RP2040 has a USB bootrom, so
programs can be uploaded over USB and written to RAM to run.

*[Conversation
link](https://claude.ai/share/0a25f9d6-0b7b-42a7-9a3a-6f0273ecbc3e) where I got
this straight.*

#### PlatformIO Setup
I had previously used a Seeed Studio board, so I updated my `pio` packages
```bash
pio pkg uninstall -g -p "SeeedStudio"
pio pkg install -g -p "SeeedStudio=https://github.com/Seeed-Studio/platform-seeedboards.git" --force
```




## Test Programs
### RP2040

### OLED

### QPAD

## Main Program: WHAT?
TODO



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