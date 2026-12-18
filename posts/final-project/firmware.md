---
title: Final Project - Firmware
post-created: 2026-12-12
post-updated: 2026-12-18
---
> Lost? See the [root](final-project/index.md) page for an overview of how everything fits together.

# Firmware
This section describes the firmware that control both the source board and
modules.

> Regrettably, the firmware was one of the final pieces I left to work on for the
> final project, given that it relied on functional electronics. Therefore, all
> lines of code are written by Claude Opus 5.5, driven to obscurity by the
> tendency of LLMs to "*cross all t's and dot all i's*".
> 
> As a consequence, the final firmware devolved into an, in my opinion,
> inelegant solution to a simple problem that solved for too many features all
> at once. If I were given a chance to redo this project, **I would spend at least
> $5\times$ as much time on the firmware as I did here.** This would come at the
> cost of having only a single module built and a simpler enclosure. 

# The Transducer Signal
Before writing any code, it's good to know what we want our signal to look like. 

> Check out [this signal notebook](ROOT/code/signals/signal.ipynb) for detailed
> information about the signal we send to our H-bridges. 

As an overview, our
signal is an amplitude modulated 40kHz carrier wave. Amplitude modulation is
done by inserting a braking period between a HIGH and LOW period of a square
wave, forming a **staircase** wave. The duty cycle $D$ controls the length of
this brake period, which controls the overall volume of the sound emit since
mechanical waves in air are only produced in the HIGH and LOW regions. 

High is at +20V (+ leg of
transducer is 20V, - leg is 0V), blank is 0V / BRAKE mode on H-bridge, low is
-20V (+ leg of transducer is 0V, - leg is 20V). That's 40Vpp overall. 

Using a three-level signal instead of a variable positive pulse (like a standard PWM) gives us a non-biased output (zero average voltage, so
no small hiss). 

The duty cycle varies the fraction of the signal that is blanked. We enter a
blank state by driving both IN1/IN2=HI on the TB67 H-bridges. Duty cycle $D$ can range
from 0 to just below 1 (at least 2/40,000 bits non-zero, so that a START and END can
be detected). 

Drag the slider to change $D$ and watch the staircase change:

<iframe
  src="../week-artifacts/final-project/code/signals/staircase.html"
  title="Interactive staircase wave"
  loading="lazy"
  style="width:100%;height:410px;border:0">
</iframe>

The amplitude of our 40kHz sound wave with a braking period $D$ is
$$\frac{4V}{\pi}\sin\left(\frac{\pi D}{2}\right).$$

Since we know the mapping from duty cycle to amplitude, we can obtain the
inverse mapping to determine what our duty cycle should be at every given moment
to attain a desired amplitude $a$. 

Normalize $a$ to $\left[0, 1\right]$ where 1 is the full-drive value of $4V /
\pi$. Then solve for $D$:

$$
\begin{align}
a &= {\sin\left(\frac{\pi D}{2}\right)} \ \text{(normalized)}\\ 
D &= \frac{2}{\pi} \arcsin(a)
\end{align}
$$

Here's a toy example from that notebook converting a "sound" (5 frequencies at
various amplitudes) into the duty cycles of the staircase at each timestep.

![Sound to duty cycle using our arcsin relation](sound-to-duty-cycle.png)

For the best sounding parametric speakers, we don't just compute $D$ directly
from the amplitude of the sound itself. Air demodulates ultrasound nonlinearly.
In the far field, the audible pressure along the beam's centerline is
proportional to the second time derivative of the squared ultrasonic envelope
([Pompei](https://dspace.mit.edu/entities/publication/86e68c9c-9436-4183-84c9-f968cd13b104)
21):

$$
p_2(x,0,t) \propto
\frac{d^2}{dt^2}\left[E^2\!\left(t-\frac{x}{c_0}\right)\right].
$$

Here, $E(t)$ is the amplitude envelope of the transmitted wave
$E(t)\sin(\omega_c t)$, and $x/c_0$ is the travel time to a listener
at distance $x$ down the beam.

To reproduce a desired audio signal $a(t)$, we reverse those operations.
We integrate $a(t)$ twice, scale it by a modulation factor $m$, add a
constant offset to keep the term in parentheses nonnegative, and take the square root:

$$
E(t) = \left(1 + m \iint a(t)\,dt\,dt\right)^{1/2}.
$$

We then use this envelope to compute the PWM duty cycle $D$.
This is called **square-root amplitude modulation** (SRAM).

![SRAM preprocessing stages: this produces a faithful reconstruction of the
sound, at the cost of a biased output (always 1/2 power even when
quiet)](sram.png)

If we inspect what the FFT of this transducer output really looks like, it's not
exactly what we were hoping for:

![FFT of demodulated envelope after quantization compared to the real sound and
ideal envelope with no quantization](sram-fft.png)

Unfortunately, the demodulated signal from our quantized $D$ bears **weak
resemblance** to our input signal. This effect is **all from quantization
error**, originating from our inability to represent a continuous amplitude with
a quantized duration of duty cycle $D$. In each 25µs period, we only have $N$
samples to write all high, 0, and low signals to the `SYNC` pin. Higher $N$ mean
$D$ more faithfully decodes into the true amplitude $a(t)$, but $N$ is limited
by everything:
1. The PIO clock on each downstream Pico
1. The number of instructions (cycles) it takes to write to read an amplitude
   and write to a pin
1. The speed we can read from our SD card with SPI
1. The edge sampling requirements on each downstream module
1. The H-bridge $t_\text{cd}$ and $t_\text{pd}$

![FFT of demodulated envelope at various N](sram-fft-varying-N.png)

---

# Source Board

The source board stores sound and accepts control over XZ steering. It must then
transmit commands that contain the information needed for modules to replay that
sound in the correct direction.

## Music Preprocessing
Music is stored on a 8GB microSD card inserted into the Sense module on the XIAO
ESP32-S3. Music is preprocessed to minimize distortion when played over
ultrasound. The preprocessing sequence is:

1. **Resample** to mono, 40kHz (one sample per carrier period)
1. **Bandpass** 300-5000Hz, so the double integral in SRAM doesn't explode.
1. **Square-root amplitude modulation** (SRAM) ($m = 0.9$)
1. **Pre-equalization** to up-weight high frequencies (that would otherwise be
   attenuated by the narrow transducer bandwidth)
1. **Fade in/out** to avoid sudden clicks
1. **Quantization-aware noise shaping** onto the 64 duty levels, pushing
   quantization noise out of the audio band

One byte per 25µs period is written to a `.bin` file on a microSD card for the
ESP32 to read from during playback.

This runs offline with
[music_to_bin.py](ROOT/code/array-tests/music_to_bin.py). The motivation for this process
was discovered in [signals.ipynb](ROOT/code/signals/signals.ipynb).

---

# Modules

Modules compute phase shift — both linear (X) and quadratic (Z) —, shape the
staircase wave, and output drive/brake signals to all the channels. Modules are
flashed in firmware with their physical identity, e.g. "You are the module on
the left, so you have channels 0-11". 

## The H-Bridge Signal


## Testing Sound Over Ultrasound
As the first test to make sure my speakers are working, I run a script called
[all-12-tone.py](ROOT/code/module-tests/all-12-tone.py). This
script is the sanity check that we can demodulate ultrasound into something
audible, and serves as the foundational recipe that all more complicated modules
are built-off of.
{{hide}}
This script was written by Claude Opus 5.5, but we'll understand it together
here. 

```python
import rp2
from machine import Pin
import time

# ---------------------------------------------------------------------------
# Channel map
#   ch 0..10 : IN1 = GP(2*ch), IN2 = GP(2*ch + 1)
#   ch 11    : IN1 = GP22,     IN2 = GP26   (GP23-25 are the CYW43 radio on the
#                                             Pico W, so we can't run PIO out
#                                             pins contiguously up to GP26)
#
# Trick: GP0..GP22 (23 pins) are the PIO "out" pins -> mov(pins, ...).
#        GP26 is a PIO "side-set" pin, so it toggles for free in the same state
#        machine and stays cycle-locked with GP22 (ch 11's IN1).
# ---------------------------------------------------------------------------
CARRIER = 40_000
SM_FREQ = 4 * CARRIER  # 160 kHz -> 4 PIO cycles per carrier period
N_OUT = 23  # GP0..GP22
N_CH = 12
IN2_PIN = 26  # side-set pin = IN2 of channel 11
OVERHEAD = 5  # fixed PIO cycles per audio period (see program)

# Test settings
NOTE_HZ = 880  # audio-rate gating frequency (A5)
NOTE_MS = 400  # "note on" time per channel
SILENCE_MS = 300  # silence between channels
SIMULTANEOUS = False  # True -> fire all 12 channels together instead


@rp2.asm_pio(
    out_init=(rp2.PIO.OUT_LOW,) * N_OUT,
    set_init=rp2.PIO.OUT_LOW,
    sideset_init=rp2.PIO.OUT_LOW,
    out_shiftdir=rp2.PIO.SHIFT_RIGHT,
)
def gated_carrier():
    # .side(x) drives GP26 (IN2 of ch 11) with zero extra cycles.
    # Cycle counts are identical to the 6-pair version (OVERHEAD = 5).
    wrap_target()
    pull(noblock).side(1)  # new note if queued, else OSR = X
    mov(x, osr).side(1)  # remember current note
    out(y, 16).side(1)  # y = carrier periods to drive - 1
    label("drive")
    mov(pins, isr).side(0)[1]  # half A: 2 cycles
    mov(pins, invert(isr)).side(1)  # half B: mov + jmp = 2 cycles
    jmp(y_dec, "drive").side(1)
    out(y, 16).side(1)  # y = brake cycles - 1
    mov(pins, invert(null)).side(1)  # IN1 = IN2 = H everywhere -> BRAKE
    label("brake")
    jmp(y_dec, "brake").side(1)
    wrap()


sm = rp2.StateMachine(
    0,
    gated_carrier,
    freq=SM_FREQ,
    out_base=Pin(0),
    set_base=Pin(IN2_PIN),
    sideset_base=Pin(IN2_PIN),
)

led = Pin("LED", Pin.OUT)


def note_word(freq):
    """Pack (drive periods, brake cycles) for one audio period at ~50% duty."""
    period = round(SM_FREQ / freq)  # PIO cycles per audio period
    n = max(1, round(period / 8))  # carrier periods driven (half the period)
    m = period - OVERHEAD - 4 * n  # remaining cycles spent braking
    return ((m - 1) << 16) | (n - 1)


def pattern_for(channels):
    """ISR pattern: IN1 bit high in half A for each active channel.

    IN1 of channel c is always GP(2c) -- including ch 11 (GP22) -- so the
    pattern is just 1 << 2c. IN2 of ch 11 (GP26) is low in half A for both
    active and inactive channels, so it needs no pattern bit (side-set).
    Inactive channels see 00 / 11 (coast / brake): no net drive -> silent.
    """
    p = 0
    for c in channels:
        p |= 1 << (2 * c)
    return p


def stop():
    sm.active(0)
    sm.exec("mov(pins, null)")  # GP0..GP22 low
    sm.exec("set(pins, 0)")  # GP26 low -> every bridge coasts/standby


def play(channels, freq, ms):
    sm.active(0)
    sm.restart()  # known state; clears ISR, jumps to program start
    sm.put(pattern_for(channels))  # load carrier pattern into ISR
    sm.exec("pull()")
    sm.exec("mov(isr, osr)")
    sm.put(note_word(freq))  # first thing the program pulls
    led.on()
    sm.active(1)
    time.sleep_ms(ms)
    stop()
    led.off()


try:
    stop()
    print(
        "Channel test: %d Hz note then silence, %s"
        % (NOTE_HZ, "all 12 together" if SIMULTANEOUS else "one channel at a time")
    )
    while True:
        if SIMULTANEOUS:
            play(range(N_CH), NOTE_HZ, NOTE_MS)
            time.sleep_ms(SILENCE_MS)
        else:
            for ch in range(N_CH):
                print("ch", ch)
                play([ch], NOTE_HZ, NOTE_MS)
                time.sleep_ms(SILENCE_MS)
        time.sleep_ms(1000)
except KeyboardInterrupt:
    pass
finally:
    stop()
    led.off()
```
{{end hide}}
The script plays a 880Hz (arbitrary selection) tone over 40kHz ultrasound by
toggling the transmitters on/off at 880Hz. This toggling is the same as
amplitude modulating with a 880Hz square wave, which is the method we discussed
at length [above](#source-board).

![Top: 40kHz wave; middle: 880Hz wave; bottom: their product and what our script
writes to each H-bridge](880hz_am_plot.png)

Because this is a square wave, it's pretty likely the demodulation produces
harmonics. 

{{hide}}
We're going to decompose this script **section-by-section** until it's clear. 

### Constants
```python
CARRIER = 40_000
SM_FREQ = 4 * CARRIER  # 160 kHz -> 4 PIO cycles per carrier period
N_OUT = 23  # GP0..GP22
N_CH = 12
IN2_PIN = 26  # side-set pin = IN2 of channel 11
OVERHEAD = 5  # fixed PIO cycles per audio period (see program)

# Test settings
NOTE_HZ = 880  # audio-rate gating frequency (A5)
NOTE_MS = 400  # "note on" time per channel
SILENCE_MS = 300  # silence between channels
SIMULTANEOUS = False  # True -> fire all 12 channels together instead
```

The first section just builds constants for later use. These constants are
defined according to our module schematic and settings for how we want our test
to run.

Each H-bridge needs two logic inputs. Channels 0 through 10 use consecutive
pairs from GP0/GP1 to GP20/GP21. Channel 11 uses GP22 for IN1 and GP26 for IN2.
A special **side-set** command is used to control GP26 without adding another
cycle of latency. 

### PIO Program
This is the section we care to best understand. 

```python
@rp2.asm_pio(
    out_init=(rp2.PIO.OUT_LOW,) * N_OUT,
    set_init=rp2.PIO.OUT_LOW,
    sideset_init=rp2.PIO.OUT_LOW,
    out_shiftdir=rp2.PIO.SHIFT_RIGHT,
)
def gated_carrier():
    # .side(x) drives GP26 (IN2 of ch 11) with zero extra cycles.
    # Cycle counts are identical to the 6-pair version (OVERHEAD = 5).
    wrap_target()
```
First we assemble the program and configure pin groups. 

1. `out_init`: configures 23 pins as initially low
1. `set_init`: configures pin in `SET` group (GP26) as initially low (used in
   `set(pins, 0)` command in `stop()`)
1. `sideset_init`: configures pin in `SIDESET` group (GP26) as initially low
   (used in `mov(pins, isr).side(0)[1]`)
1. `out_shiftdir`: configures `out(y, 16)` to grab the rightmost 16 bits in the
   output shift register `OSR` and copy them into register `Y`, then shifts
   `OSR` right by 16
1. `wrap_target()` marks where the hardware will automatically jump back to
   after the instruction just before `wrap()`. This takes 0 cycles.

#### Generate a single 40kHz burst

```python
    pull(noblock).side(1)  # new note if queued, else OSR = X
    mov(x, osr).side(1)  # remember current note
    out(y, 16).side(1)  # y = carrier periods to drive - 1
```

{{end hide}}





---


TODO: add phased array offsets when it's done

---

# Artifacts

{{downloads}}
[signal.ipynb](ROOT/code/signals/signal.ipynb)
[all-12-tone.py](ROOT/code/module-tests/all-12-tone.py)
{{end downloads}}

---
[Back to final project home](final-project/index.md)
