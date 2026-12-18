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

## CMD and SYNC Packets

How do we keep all 24 channels in sync if half of them are on a different Pico?

The ESP32 broadcasts a 40kHz square wave (`SYNC`) to all modules. At each rising
edge we start sending one byte on `CMD`, most significant bit first.

- For **tones**, we send the steering angle while driving the transducers, and
  alternate between sending volume (including apodization) and focal depth while
  braking. How often we toggle between driving and braking determines the pitch.
- For **music**, we use 6 bits for amplitude, leaving just 2 bits for steering
  (-20°, 0°, 20°, 40°).

> Why only a byte? I was in a rush to get the firmware working and played it
> safe. I never tested how many bits I could reliably send in 25µs, how finely
> I could divide up that period on the Pico, or how many amplitude levels I
> could use. If I had another week, I'd start by widening `CMD`. Even one more
> bit would let us steer to 8 angles while playing music.

We use the word select and data pins of the ESP32's I2S peripheral as `SYNC`
and `CMD`, respectively. Here's the setup in
[source.hpp](ROOT/code/final-array/source-board/include/source.hpp):

```cpp
  i2s_std_config_t std = {
    .clk_cfg = I2S_STD_CLK_DEFAULT_CONFIG(CARRIER),
    .slot_cfg = I2S_STD_MSB_SLOT_DEFAULT_CONFIG(I2S_DATA_BIT_WIDTH_16BIT, I2S_SLOT_MODE_STEREO),
    .gpio_cfg = {
      .mclk = I2S_GPIO_UNUSED,
      .bclk = I2S_GPIO_UNUSED,
      .ws = (gpio_num_t)PIN_SYNC,
      .dout = (gpio_num_t)PIN_CMD,
      .din = I2S_GPIO_UNUSED,
      .invert_flags = {false, false, false},
    },
  };
  std.slot_cfg.ws_pol = true;             // SYNC high during the first (left) slot = bits 7..4
  ESP_ERROR_CHECK(i2s_channel_init_std_mode(tx, &std));
```

There's one catch. We've configured I2S to send 16 bits each for the left and
right speakers, so we have 32 bits to fill with our 8. We just repeat each bit
4 times so it lasts 25µs / 8 = 3.125µs.

```cpp
uint16_t spread(uint8_t nib) {            // 4 bits -> 16 bits, each bit 4 times, MSB first
  uint16_t out = 0;
  for (int i = 3; i >= 0; i--) out = (out << 4) | (((nib >> i) & 1) ? 0xF : 0x0);
  return out;
}

inline void put(uint16_t* buf, int i, uint8_t code) {
  buf[2 * i] = spread(code >> 4);
  buf[2 * i + 1] = spread(code & 0xF);
}
```

---

# Modules

Modules compute phase shift — both linear (X) and quadratic (Z) —, shape the
staircase wave, and output drive/brake signals to all the channels. Modules are
flashed in firmware with their physical identity, e.g. "You are the module on
the left, so you have channels 0-11". 

### Testing Sound Over Ultrasound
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

## Overview
We have 25µs to read a byte, compute 12 phase shifts and write a staircase
wave to each of 12 H-bridges. Luckily there are only $2^8 = 256$ possible
bytes, so we can do all the math ahead of time.

We divide each period into 32 **ticks**. At boot,
[array24_ui.py](ROOT/code/final-array/modules/array24_ui.py) builds a look-up
table with one row per possible `CMD` byte. Each row contains 32 words, each
telling us which pins should be HIGH at that tick, phase shifts included.
That's $256 \times 32 \times 4$ bytes = 32kB per Pico.

Every additional bit we could extend `CMD` would double the number of rows in
our table. If we also went from 32 to 64 ticks, we'd halve our smallest phase
shift from 11.25° to 5.625°, but now our table would take up 128kB per Pico.

## PIOs and DMAs
How do we play sound without involving the CPU?

1. At the rising edge of `SYNC`, one PIO state machine (`decoder_prog`) starts
   reading `CMD` one bit at a time and computes the address of its row.
1. One DMA (direct memory access) channel passes this address to a second DMA
   channel, which feeds the 32 words to the other PIO state machine.
1. At the **next** rising edge of `SYNC`, this state machine (`output_prog`)
   starts writing to all 12 H-bridges simultaneously, one word every 100 clock
   cycles (one tick).

So while we're playing one byte we're already reading the next. Both modules
are exactly one period (25µs) behind the source board.

### Reading CMD
Each row is 32 words $\times$ 4 bytes = 128 bytes long. So to get the address
of our row we just append 7 zeros to the end of `CMD` (multiply by $2^7$)
and prepend the upper 17 bits of the table's starting address, stored in `Y`.

```python
@rp2.asm_pio(in_shiftdir=rp2.PIO.SHIFT_LEFT)
def decoder_prog():
    # @5.12 mhz (128 cycles/period, 16 per bit). y = table_base >> 15 (set at start).
    # pushes (y << 15) | (byte << 7) = address of that byte's table.
    wrap_target()
    wait(0, gpio, 28)
    wait(1, gpio, 28)  # c0: sync rising edge
    in_(y, 17)  # c1
    set(x, 7)[4]  # c2..c6
    label("bit")
    in_(pins, 1)  # sample at c7, 23, ..., 119 (~mid-bit), msb first
    jmp(not_x, "done")
    nop()[12]
    jmp(x_dec, "bit")  # 16 cycles per bit
    label("done")
    in_(null, 7)
    push(noblock)  # c122, ready for next edge at c124 (edge at c128)
    wrap()
```

### Writing to the H-bridges
Each `nop()[31]` takes 1 cycle to do nothing and waits another 31 cycles.
Three of these give us 96 cycles. Add the `pull`, `mov` and two jumps and
we have exactly 100 cycles between writes.

```python
@rp2.asm_pio(out_init=(rp2.PIO.OUT_LOW,) * N_OUT_INIT)
def output_prog():
    # @128 mhz. edge -> first word after 3 cycles, then one word every 100 cycles.
    label("top")
    wait(0, gpio, 28)
    wait(1, gpio, 28)  # sync rising edge
    set(x, 31)
    label("tick")
    pull()  # 1
    mov(pins, osr)  # 1
    jmp(not_x, "top")  # 1   (after 32nd word: back to waiting, ~94 cycles early)
    nop()[31]  # 32
    nop()[31]  # 32
    nop()[31]  # 32
    jmp(x_dec, "tick")  # 1   = 100 cycles per tick
```

## Summing DAC
If we only use pulse widths of 0-15 ticks for music, how did we get 64
amplitude levels?

Say we drive 12 channels for 4 ticks and the other 12 for 5 ticks per half
period. The waves add in phase **at the target**, giving us an amplitude halfway
between the two (so effectively 4.5 ticks) at that target. We can think of the array itself acting as a **digital-to-analog converter** (DAC).

[dac_levels.py](ROOT/code/final-array/modules/dac_levels.py) adds a tick to
one channel at a time, spreading the extra ticks across the array. Of the
$24 \times 15 + 1 = 361$ possible settings in this sequence (24 channels, 15
steps, +1 for all off), we pick 64 roughly
evenly spaced in $E^2$, since that's what the air demodulates.

Why 64? That's just what fits in the 6 bits we left for amplitude. We could
also spend that extra bit on `CMD` to get 128 levels and keep the same 4
steering angles. I'd expect less quantization noise, but I never tested how
much better the music would actually sound.

---

# Artifacts

{{downloads}}
[final-array](https://forge.cba.mit.edu/863.26/hector.astrom/src/branch/main/week-artifacts/final-project/code/final-array)
[signal.ipynb](ROOT/code/signals/signal.ipynb)
[all-12-tone.py](ROOT/code/module-tests/all-12-tone.py)
{{end downloads}}

---
[Back to final project home](final-project/index.md)
