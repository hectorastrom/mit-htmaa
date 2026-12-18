---
title: Week 12 - UI
post-created: 2026-11-30
post-updated: 2026-11-30
source: 
---
![The steering UI running on the touchscreen of the source board](https://drive.google.com/file/d/1ZDPAGut1p4tgyMtx_nZP_nYuQI7x4pWJ/view?usp=drive_link)

The goal of this week was to design a *new* user interface to one of our input/output
devices. In addition, which will also be folded into part of the final project
work period, we are asked to design and build a wired/wireless network. 

{{hide}}
### Peer highlights
This section is meant to highlight some of the projects from this week that
other students in the class made that I found to be *astonishing*. 

1. 

## Learnings
{{end hide}}

---

# Planning
I could think of countless possible user interfaces we could build for this
week. Probably the most helpful one, which will also pair with my development of
the source board, would be a user interface to direct the beam. I've already
talked about how I would do this at length in the [source
board](final-project/source-board.md) page, settling on an LCD touchscreen as
the interface to steer in the X and Z axis.

Making our priority this week the development of this interface will also allow
us to work on the overall PCB for the source board, including power management.

Networking comes naturally with this source board as well, as we need to
design our bespoke communication protocol using the `SYNC` and `CMD` signals.
The generation of these signals is an art in signal processing for our parametric
speaker; while the interpretation of these is a low-latency, low-level
programming exercise on the module Picos. 

Other user interfaces I could think of being useful to program would be one to
directly send the audio, to upload and configure what audio should be there, and
to do the steering or phase shifting of a module directly with some Pico program
that we can run using commands from some HTML web server or other nice rendered
application. These would go directly onto the Pico, which will allow us to debug
using our week 9 board instead of waiting for the final project module to arrive
or to produce the source board itself. 

**Weighing between these options**
The downside with building stuff for the source board, like the LCD touchscreen
interface, is that I don't actually have a final module yet. Actually, I could
definitely use my week 9 board as a final module since it uses the same
microcontroller — so this isn't a true downside.

The downside with building a direct, nice web interface to my week 9 board
is that the source board is something I still need to make for my final project,
so it's intelligent to double-dip. 

Seems like the best option here is to work on the source board hardware
interface and, if time permits, to have that drive the outputs of the week 9 board.

---

# Creating the Source Board
## Design Overview
To reiterate, the source board uses a [touchscreen](#touchscreens) to steer XZ,
a [USB-C PD trigger](#sourcing-power) to power our boards, and an ESP32-S3 as
the microcontroller brains. To read about why, visit [the final project page](final-project/source-board.md)
describing it.  

I want to make PCB design for this as quick as possible to focus my effort on
the coding and integration fo the user interface. 

## KiCad Symbols and Footprints
All the parts I'm using are non-standard this week. The USB-C PD trigger and
buck boost off
Amazon (only information they give you is to sell you the thing) and a
touchscreen that I can't find the datasheet for. 

The touchscreen that Anthony
had on hand was this `2.4" TFT SPI 240X320 V1.3`. 

![](touchscreen.png)

Here's the [closest
product
information](https://www.lcdwiki.com/2.4inch_SPI_Module_ILI9341_SKU:MSP2402),
including datasheets, I
could find for this device. It's called the LCDWiki MSP2402. I'm *pretty* sure
this is right, but you can never be certain when it's just a part found lying
around the lab. Sadly, I didn't find any footprint for this I could use in
KiCad, so I'll have to make all my footprints from scratch.

The part came with this
[schematic](https://www.lcdwiki.com/res/MSP2402/MSP2401_Size.pdf) on dimensions
which I gave to Claude to try and build a footprint out of. I've manually made
other footprints — for our transducers and jumpers — so I wanted to see if
Claude could automate this process.

And at first pass, Claude did a **remarkably good job**. It took the document
with the dimensions, created an SVG first with those dimensions, writes a Python
script to write to a file using open source KiCad library formats, and exports
them as downloadable symbol and footprint. 

{{group w=1 | Claude generated symbol and footprint for the MSP2402}}
![](msp2402-symbol.png)
![](msp2402-footprint.png)
{{end group}}

I don't yet know if this is *accurate*, but it looks right. To test accuracy, I
will print this (and other unique footprints) on a piece of 1:1 paper and
observing how the parts align. The other thing I will do now is use the Place >
Dimension tool (can also use CMD + Shift + M, but those are only temporary
measurements) in KiCad to measure critical dimensions that I can compare with
calipers to the real thing. The most critical dimensions are:
1. The header pitch
1. The gap from left headers to right holes

{{group w=1 | Verifying Claude's footprint with calipers. The pin to hole dim
matches to 0.05in (error in where my calipers can sit and how accurately I
eyeballed the KiCad center of pins) and the header pitch is exactly 2.54. It did
a great job!}}
![](pin-to-hole-dim.png)
![](kicad-dims.png)
{{end group}}

Since it did such a good job on this first module, I asked it to do the same for
the buck and USB-C PD trigger. I provided it images from the Amazon listing or
reviews that showed overall dimensions of the module, and asked it to produce
the symbol and footprint. 

{{group w=1/2 | Photos I gave Claude of buck and trigger to make footprints
with}}
![](buck-dims.png)
![](pd-dims.png)
{{end group}}

In the process of doing this, it actually makes figures like this to infer
dimensions of pads from a couple known ones:

![Claude uses plots + a couple known dimensions to infer pad sizes on buck and
USB-C trigger](claude-dimension-inference.png)

I am so impressed right now...

And look at the final result:
![Generated footprints for buck and trigger](buck-and-trigger-footprints.png)

So happy this footprint generation took <1hr instead of the 2+ it would have
taken to do by hand. And most of that time was just verifying the outputs of
Claude for myself (*we're building our trust*). 

Another small footprint adjustment I made was to the fab library
`Module_XIAO_Generic_SocketSMD`. I modified the courtyard to protect only around
the socket locations instead of all around the XIAO. This makes routing easier
since I'll want to solder jumpers under the XIAO.{{later Dec 1 | I wrestled with the right symbol + footprint combination for the
ESP32-S3 for a while. In routing, I found that I wanted to put jumpers under the
XIAO to keep everything compact. So I needed to swap from an SMD symbol to a DIP
one. That meant the symbol had to lose all connections to the pads underneath
(which I didn't want to use, anyway) which I did by duplicating the symbol and
deleting those pins. Then I needed a footprint to match. I made a DIP footprint
with through holes that would have worked, but the easiest option is to just use
these alternating SMD sockets again to put the XIAO into. So that's what I ended
up with in the end. Actually, I went back on this again... Thru hole will be
easiest to align so I'll just stick with that and mill on a two-sided copper board.}}

![](xiao-courtyard.png "w=1/2")

## KiCad Schematic
The schematic consists of the following components:
**Control and Communication**
1. XIAO ESP32-S3
1. 6-pin outgoing header

**Power**
1. USB-C Trigger (up to 20V)
1. Buck converter (down to 5V)
1. Schottky between VBUS and buck output
1. Bulk cap
1. Power indicator LEDs

**UI**
1. MSP2402 LCD Touchscreen

I've never seen this before, but Seeed has this nice [interactive pinout
explorer](https://www.seeedstudio.com/xiao-series-page/playground/pinout/?board=s3)
that was helpful in wiring the XIAO.

As I was designing the layout I arranged the XIAO upside down, so that pins went
GPIO 0-6 up on the right and 7-10 down on the left. We reserve D8-D10 to be to
be SCK, MISO, MOSI since that's how they're suggested on the XIAO (though an
internal GPIO matrix on the XIAO means any pins can be remapped to these in
software). Outside of those three, we have complete freedom with the GPIO
arrangement for the remaining display pads + `SYNC` + `CMD`. We should assign
these pins such that physically low (high Y) pins on the upside-down XIAO map to
physically low pins on the right-side-up display. That **minimizes trace crossing**
to make routing easiest. 

We share the XIAO SPI pins between the display chip and touch chip, and select
between them using the $\overline{CS}$ pins

| SPI role | Display (ILI9341) | Touch (XPT2046) | XIAO pin |
|---|---|---|---|
| Clock | SCK (pin 7) | T_CLK (pin 10) | **D8**, shared |
| Data, XIAO → chip | SDI(MOSI) (pin 6) | T_DIN (pin 12) | **D10**, shared |
| Data, chip → XIAO | SDO(MISO) (pin 9), **not needed** | T_DO (pin 13) | **D9**, touch only |
| Chip-select | $\overline{CS}$ (pin 3) | $\overline{T\_CS}$ (pin 11) | **D6** / **D4**, separate |

Each chip also has one extra pin that isn't part of SPI:
- **Display:** DC (pin 5) on **D5**. Tells the display whether the incoming bytes are a command or pixel data.
- **Touch:** $\overline{T\_IRQ}$ (pin 14) on **D3**. A held "touched" signal so we don't
  that we can just watch instead of constantly polling. We ask for position
  after seeing $\overline{T\_IRQ}$ go low.

Here is the final organized schematic:
{{group w=1 | Final Schematic. Left to right: touchscreen UI; XIAO + header
control; trigger + buck + cap power}}
![](scheme-UI.png)
![](scheme-control.png)
![](scheme-power.png)
{{end group}}

One small note for the ERC: the symbol for the buck and trigger outputs were
designated as **Power Output**, meaning no `PWR_FLAG` component was needed
(which normally designated the source of power on a passive pin). 

## KiCad Layout

A lot of care was taken in the schematic pin mapping between the XIAO and
display to make routing as easy as possible. In the end, I was able to complete
the 8 connections between the two using just a single jumper for D10. D10 is the
MOSI output to both display and touch chips, so it appeared in two separate
places. Therefore, the jumper was unavoidable. 

I am very pleased with this routing job.

![Optimal routing between touchscreen and XIAO, using only one jumper (under the
footprint of the display) for a shared pin D10.](xiao-touchscreen-routing.png)

Since that jumper goes underneath the display (which is slightly elevated
sitting on headers), I manually ignore the DRC error it raises. 

I added mounting holes (three M2 this time, to keep things relatively compact)
and ground pour as always. I was pretty nonchalant about ground connections,
since I figured the ground pour would fill everything in. But this led to some
electrically isolated islands that I needed two additional jumpers to bridge. 

![Isolated islands of GND. Only the bottom center where all the traces light up
has a true GND](gnd-isolated.png)

Adding those, fileting edges, and cleaning up tracks (using Tools > Cleanup
Tracks and Vias) and I arrive at this final result:

{{group w=1 | SVG and 3D render of final source board}}
![Board SVG](touchscreen-F_Cu.svg)
![](3d-board.png)
{{end group}}

## Milling
Milling came out extraordinarily clean this time around. Fernando had identified
which endmills were newest and freshest, and it led to a board with basically no
cleanup except a couple bridges on square pads. Shout out to whoever switched
the endmill size midway (probably Fernando or Anthony) so I came back after
dinner to a complete board.  

![](clean-board.png)

These days, I use combined PTH and NTPH drill files to avoid having to think
about it. 

## Assembly
As a special treat for this week, I actually recorded a timelapse of the whole
assembly process. It took 2 hours start-to-finish, which is a really good pace
IMO. Contrast that to [electronics production week](week-6.md) where I took
nearly 20 hours for a board that didn't work!

![Timelapse of board
assembly](https://drive.google.com/file/d/1bvzGD1JqAsQHLvlql2GGqdFvi_RdszA2/view?usp=drive_link)

I took these notes while working, since I couldn't take pictures during the
timelapse. 
> - Measure 0.6V drop across 1N4001 Schottky
> - Plugging in the USB-C trigger with no higher voltage setting bridges just
>   measured between 0.9-5V cycles in steps of 1V very fast when MacBook powered
>   it
>     - Is this the negotiation process deciding what voltage to source? And if
>       there's no current load on the voltage does it decide it should lower it? 
>     - I mean, there is *some* current with just a potential moving through the
>       un-powered circuits on the board
> - Interesting to solder on the trigger: required tinning pad below then pressing
>   from above so solder wicks up through tiny holes in otherwise insulated pad of
>   trigger
>     - Then once it came from below we could add more solder on top that got
>       sucked down through the holes onto the copper
> - Very interesting: when we attached the 20V LED (output of the trigger) without
>   bridging the 20V we get **blinking**: that's the voltage cycling that we
>   observed earlier on the multimeter so it's going from a high enough voltage to
>   light (5V) to something below `V_f = 2.3V` so it turns off


Before the timelapse, I soldered on the headers for the touchscreen, matching the
heights of the male left side with the female right side.

![Attaching the touchscreen](lcd-headers.png)

Here was the board after assembly (touchscreen not attached)
![Everything attached, but untested beyond multimeter probing](assembled-board-1.png)

### Powering Things Up

**Mac Power**
When I plugged the trigger into my Mac, I saw blinking on the LEDs and display.
At first I thought this was some buggy negotiation from my Mac since it wasn't
sure what the load was, but I later realized this was a mis-soldered buck. 

![Blinking LEDs and LCD with Mac power](https://drive.google.com/file/d/1RgfVK9VwVxOFx1yLOSbRRENB2JzJlX1h/view?usp=drive_link)

When I used Mac power with a USB-C voltmeter intermediate, I saw 0V. So there
wasn't consistent enough power to even get a reading. 

**Wall Power** 
A couple weeks ago, I purchased a 45W USB-C PD wall brick from Anker to power this board with. When
plugging into the wall, I measured the trigger pulling 9V. This seemed to be its
default state out-of-box. We want to eventually raise this to 20V, but I was
more comfortable with 9V for now, anyway. 

![Trigger demands 9V from wall power](9v-draw.png)

Seeing this work fine from wall power, I came to realize something with my 5V
line must be broking. Probing at the terminals of the buck, I didn't get any
consistent conductivity reading between the terminal and copper/pad beneath.
When powered on, I was not seeing the 9V across the top terminal nor 5V across
the bottom terminal that we'd expect.

This was due to a faulty solder bridge underneath the buck. The buck came with
four pads, each with a little `~0.8mm` hole to stick a header through. The
footprint Claude had made for the buck included these header holes on the board,
clearly indicating that we should use a header to bridge between board and buck.
I ignored this initially, soldering the buck directly to the board by tinning
the board, applying pressure with the iron tip on the buck terminal from above,
and hoping that the solder beneath + heated terminal would force the solder up
the hole in the terminal to make the connection. It turns out **this did not
work**. 

In turn, Anthony suggested I add the headers to make that connection robust. So
I did, putting the buck on these risers with very robust electrical connection.

![Using headers to mount the buck](buck-on-headers.png)

With this, our 5V LED was finally lit consistently, as well as the display. 

Final step: raise the 9V request to 20V. This is managed by small resistors on
the trigger board, indicating to the chip that we want a certain voltage. All
that has to be done is to bridge the connection to the chip with whatever
resistor we want. 

So I simply pushed the iron against the 20V bridge and added some solder
to complete the connection. But when I measured again with the voltmeter, **I was
still seeing 9V**. What gives? 

If we look closely, it seems like some gunk, or maybe a small 0603
resistor/cap/something, found its way at the 12V bridge.

![I made the 20V bridge, but looking closely we can also see a 12V bridge from before](trigger-resistors.png)

First of all, it was confusing to me that we wouldn't have been reading 12V
before if this connection is clearly made. In any case, I felt that 12V bridge
should be removed in case it was preventing the 20V negotiation from going
through (by acting as a set of parallel resistors to lower overall resistance). 

I was able to successfully remove the 12V bridge with some tweezers, and we were
finally seeing 20V!

{{group w=1 | Removing the 12V bridge gave us 20V}}
![](12V-bridge-removed.png)
![](20v-reading.png)
{{end group}}

That night, I went home a happy lad. I went from unfinished schematic to
completely assembled board in the period of ~5 hours of work, which is
tremendous growth from the start of the semester. 

### Oops
Just one last thing, though... In my excitement that night, I plugged the board
in one more time. This time, though, I was less careful with the connection
and all the sudden: CRACK — the whole trigger came off. Oops...

![The trigger broke off when I was trying to plug it in.](trigger-broke-off.png)

To be honest, I should have seen this coming. As the image shows, the trigger
was only fastened by two solder pads, each of which were ones that I could only
weakly bond with the iron being pressed from above. The source of force is the
USB-C connection, and so anytime I plug in the cable I form a lever directly
lifting against these two pads. It was only a matter of time until this broke,
so I'm glad it happened that night. I'm always very positive of failures like
this, since they're the exact learning signal I'm taking this class for.

### Fixing the Trigger
The next morning, I reattached the trigger by adding a couple jumpers to the
nets it bridged. 

![The left 20V pad is the copper pad that broke off with the
trigger.](broken-pad-layout.png)

Since it was an intersection pad, I needed two jumpers: one to the buck and one
that goes down the line to the 6 pin header. I also had to cut off fraying
copper traces from the now-delaminated copper, which could be the cause of later
shorts. 

![Jumpers to mend the broken 20V connection. I just used simple wire for this,
trimmed to be as small as possible](20v-jumpers.png)

The secure everything after, Anthony gave the great suggestion of hot glue. Why
had I not thought of this before! Hot glue literally seems like the perfect tool
in board development, since it can freely spit out this durable, adhesive
insulator anywhere we want. 

![I added hot glue to secure the trigger base (to prevent it from being a
lever), to insulate exposed 20V regions, and to isolate frayed copper traces
that I'd worry would short down the line.](hot-glue-top.png)

I also added hot glue on all the small header pins sticking out the bottom of
the board, as they could mean shorting 20V and GND if I ever placed this board
down on a conductor.

![Hot glue to insulate bottom exposed pins](hot-glue-bottom.png)

And we got it!

![Repaired board is now pulling 20V, lighting up both the 20V and 5V LED](fixed-board.png)

---

# Programming the UI
## Python
I wanted to start programming the UI in Python land, to get the overall flow of
the UI settled before I debug it in firmware. 

I see there to be four main views in our UI: 
1. A steering page
1. An audio page
1. A settings page
1. A home page, to access the other pages

All pages (aside from home) link back to the home page. The functions of each
page should be pretty self-explanatory. The steering page lets users touch to
steer the direction of the beam. The audio page controls what audio we're
playing over the speaker — is it a pure tone, microphone, or pre-music? The
settings page I'm leaving pretty general for now, but I imagine having toggles
like "Loop Audio?", "Volume Control" (relative fraction of braking on
H-bridges), and other things that may come up.

![Example of the Steering UI I envisioned](example-steering-ui.png)

I gave Claude what I just told you, alongside additional information about icons
and the image above, and it one-shot my vision precisely. I asked Claude to
write this in `pygame` on a 240x320 display. I used `pygame` since it offers
interactivity and display natively. This isn't anything that was suggesting in
class, just a library I've used and liked before. 

Here's a video of me touring the mock UI:
![Touring the pygame
UI](https://drive.google.com/file/d/1Izx_7RWpFgW25z20yljfYnUn-I2VQCB4/view?usp=drive_link)

The UX philosophy is **simple** and **intuitive**. I'm not the first to preach
these values, nor do I think I've executed on them to perfection here. But the
reality is that the phased array is pretty simple, so I want the UI to reflect
the same simplicity of functions. Everything is made large so it can be readable
on the small display. 

## Firmware
### Debugging the Display
Earlier, we identified ILI9341 as the touchscreen display chip and XPT2046 as the touch
detection chip. Googling revealed
[LovyanGFX](https://github.com/lovyan03/LovyanGFX) as a good Arduino display
library to use with the ESP32. This library looks to be actively maintained (2k
commits, with last PR 4 days ago) and supports our chipsets. So let's try it!

Just as if I was finding some good example code (back in the days of
StackOverflow), I asked Claude to make some boilerplate to debug our display. 

Even though I could (after resetting bootloader) flash to the XIAO, and light up
the display, the XIAO wasn't able to write to the display. Is this a code
problem, or a hardware problem? I was worried it was hardware, since the library
(and Claude) is pretty robust. So I looked around and noticed I had **forgot to
add the 10k resistor between 3V3 and RESET**. 

![I forgot to solder on this resistor to reset](reset-resistor.png)

RESET on the touchscreen is active-low, so if we don't source 3V3 power to it
the display will be stuck in reset mode. The resistor is non-essential, but
gives flexibility later on to e.g. add a button in between just by creating a
discontinuity in that trace. It's there to keep current small and show the 3V3. 

Another important discovery is that **I can only flash the XIAO when the PD trigger
is unplugged.** With both the buck and my Mac connected, the Mac never detects the
board. My best guess is a 5V conflict: both supplies end up on the same 5V rail, and
the Mac shuts off its USB port when it sees power pushed back into it, which kills
the data connection too. We have a Schottky to prevent flow from Mac 5V -> buck
5V, but it lets the buck 5V -> Mac and relies on the Mac to shut down that port
since it notices the power coming in. Unplugging the trigger while flashing
solves this.{{later Dec 2 | Curiously, though, plugging in Mac first, flashing,
*then* plugging in PD power keeps the XIAO in a state where it can be flashed.
So maybe it's just the order that matters if I want to flash}}

With that resistor in place, the display and code worked!

![Working display, showing a debug program. Look on the left for the extra
resistor
I soldered
on](https://drive.google.com/file/d/153ThAsGERoupLhMrnZhDzF9TFDRUXH7Y/view?usp=drive_link)

The code is short enough to include in full here:
```C
#include <LovyanGFX.hpp>

// Tell LovyanGFX what hardware we have: an ILI9341 panel on an SPI bus.
class LGFX : public lgfx::LGFX_Device
{
    lgfx::Panel_ILI9341 panel;
    lgfx::Bus_SPI bus;

public:
    LGFX()
    {
        auto b = bus.config();
        b.spi_host = SPI2_HOST;  // the ESP32-S3's general-purpose SPI peripheral
        b.freq_write = 10000000; // 10 MHz while debugging (was 40 MHz)
        b.pin_sclk = D8;         // LCD SCK
        b.pin_mosi = D10;        // LCD SDI (MOSI)
        b.pin_miso = D9;         // shared MISO: only the touch chip's T_DO is wired here
        b.pin_dc = D5;           // LCD DC/RS
        bus.config(b);
        panel.setBus(&bus);

        auto p = panel.config();
        p.pin_cs = D6;  // LCD CS
        p.pin_rst = -1; // RESET is tied high with a 10k pull-up, no GPIO
        panel.config(p);

        setPanel(&panel);
    }
};

LGFX lcd;

// DEBUG build: the LED + serial prove the code is running; the screen should cycle colors.
void setup()
{
    Serial.begin(115200);
    pinMode(LED_BUILTIN, OUTPUT); // XIAO's orange user LED (GPIO21, on when LOW)
    delay(1000);                  // give the display (and serial monitor) time to come up
    lcd.init();
    lcd.setRotation(1);
    lcd.setTextColor(TFT_WHITE);
    lcd.setTextSize(3);
    lcd.setTextDatum(textdatum_t::middle_center);
}

void loop()
{
    static int n = 0;
    static const uint16_t colors[] = {TFT_RED, TFT_GREEN, TFT_BLUE};

    lcd.fillScreen(colors[n % 3]);
    lcd.drawNumber(n, lcd.width() / 2, lcd.height() / 2);
    digitalWrite(LED_BUILTIN, n % 2);
    Serial.printf("loop %d: fill sent\n", n);
    n++;
    delay(1000);
}
```
Most of the code is initialization, mapping the pins in our layout to the
functional parameters of the library, and denoting which chipset is in use. This code streams over serial a counter that
ticks up each second. The serial is there to check that the code even flashed.
We then initialize some parameters of the LCD, and go to the main loop.

The main loop simply cycles between three library-defined colors each second,
and flashes on the LED. It writes to the center of the display some text using a
very specific `drawNumber` method. I haven't looked inside the library
internals, as I'm trying to get the full GUI working before class!

### Touch Detection
The next thing I wanted to see is if we could detect touches. The library also
supports touch detection, so the next scripts looks pretty familiar. Changes are
in `setup()`, `loop()`, and `LGFX()` init.

```C
// Now initializing the touchscreen
// in public LGFX {
        // ...
        auto t = touch.config();
        t.spi_host = SPI2_HOST; // same SPI bus as the display...
        t.bus_shared = true;    // ...so LovyanGFX takes turns between the two chips
        t.freq = 1000000;       // XPT2046 is slow: 1 MHz
        t.pin_sclk = D8;
        t.pin_mosi = D10;
        t.pin_miso = D9;
        t.pin_cs = D4;  // T_CS
        t.pin_int = D3; // T_IRQ (goes low while touched)
        // Raw ADC readings at the screen edges (calibration). Typical for these panels;
        // if touches land mirrored, swap a min/max pair; if axes are swapped, change offset_rotation.
        t.x_min = 300;
        t.x_max = 3900;
        t.y_min = 200;
        t.y_max = 3700;
        // 0-7 orientations that we have to find out by touching and moving and seeing how dot shifts
        t.offset_rotation = 5; 
        touch.config(t);
        panel.setTouch(&touch);
        // ...
// }
void setup()
{
    delay(200); // let the display power up before we talk to it
    lcd.init();
    lcd.setRotation(1); // landscape: 320 wide x 240 tall
    lcd.fillScreen(TFT_BLACK);
    drawHello();
}

void loop()
{
    static int32_t px = -1, py = -1; // previous touch, so we can erase it
    int32_t x, y;

    if (lcd.getTouch(&x, &y) && (x != px || y != py))
    { // x, y already in screen pixels
        if (px >= 0)
            lcd.fillRect(px - 62, py - 8, 124, 38, TFT_BLACK); // erase old circle + label
        drawHello();                                           // in case the erase clipped it

        // draw a circle + coordinates wherever we touch
        lcd.fillCircle(x, y, 6, TFT_RED);

        char label[16];
        snprintf(label, sizeof(label), "(%d, %d)", (int)x, (int)y);
        lcd.setTextSize(2);
        lcd.setTextDatum(textdatum_t::top_center); // (x, y) = top middle of the text
        lcd.drawString(label, x, y + 10);

        px = x;
        py = y;
    }
}
```
![Functional
touchscreen](https://drive.google.com/file/d/1frV0pRE6YJfiv97wi-mir-oqli34SyAx/view?usp=drive_link)

### Steering UI
Piece by piece, we're going to rebuild the `pygame` mock. The most important page
is the steering page. 

Claude was able to, with context of the `pygame` app and these now functioning
pieces, complete this in a single prompt.

![The steering UI on the touchscreen: the most important UI piece of our phased array](https://drive.google.com/file/d/1ZDPAGut1p4tgyMtx_nZP_nYuQI7x4pWJ/view?usp=drive_link)

--- 

# Networking
I didn't get to this part this week, but will involve the generation of the
variable duty cycle 40kHz wave over `SYNC` and the transmission of steering
location over `CMD`. This will come very shortly for the final project. 

---

# Other work

## Final project updates
This was work directly for the source board of my final project. UI and
Networking were apt topics for this week since that's all the source board is
about. To my credit, I did plan for these to overlap, and I'm very pleased at
the progress we made. I can now use this source board and our week 9 baby-board
to test the complete system!

---

# Artifacts

{{downloads}}
[Display debug firmware (folder)](https://forge.cba.mit.edu/863.26/hector.astrom/src/branch/main/week-artifacts/week-12/UI/firmware/display)
[Display debug firmware: main.cpp](https://forge.cba.mit.edu/863.26/hector.astrom/src/branch/main/week-artifacts/week-12/UI/firmware/display/src/main.cpp)
[Touch debug firmware (folder)](https://forge.cba.mit.edu/863.26/hector.astrom/src/branch/main/week-artifacts/week-12/UI/firmware/touch)
[Touch debug firmware: main.cpp](https://forge.cba.mit.edu/863.26/hector.astrom/src/branch/main/week-artifacts/week-12/UI/firmware/touch/src/main.cpp)
[Steering UI firmware (folder)](https://forge.cba.mit.edu/863.26/hector.astrom/src/branch/main/week-artifacts/week-12/UI/firmware/steering-page)
[Steering UI firmware: main.cpp](https://forge.cba.mit.edu/863.26/hector.astrom/src/branch/main/week-artifacts/week-12/UI/firmware/steering-page/src/main.cpp)
[pygame UI mock: beam_ui.py](https://forge.cba.mit.edu/863.26/hector.astrom/src/branch/main/week-artifacts/week-12/UI/beam_ui.py)
[Source board KiCad (folder)](https://forge.cba.mit.edu/863.26/hector.astrom/src/branch/main/week-artifacts/week-12/touchscreen)
{{end downloads}}
