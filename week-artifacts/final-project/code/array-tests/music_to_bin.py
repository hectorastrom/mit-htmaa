# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "scipy", "soundfile"]
# ///
"""convert a song clip into song.bin for array24_dac.py / array24_music.py (chain from signals/signal.ipynb).

    uv run music_to_bin.py ../../../../assets/music/world_hold_on.mp3 --start 30 --len 15
    mpremote cp song.bin :song.bin

chain, one value per 25 us carrier period (fs = 40 kHz):
    mono -> 40 kHz -> bandpass 300-5000 Hz -> SRAM envelope (double integral, sqrt)
    -> pre-eq for the transducer resonator -> fade in/out
    -> noise-shaped quantizer on E^2 (the levels the hardware can make)

two formats (--format):
    dac6 (default, for array24_dac.py): 64 levels from dac_levels.py (every channel its own
        width, the beam sums them). 6 bits, 4 periods packed into 3 bytes big-endian
        -> 30 kB per second of audio.
    nibble (for array24_music.py): one width k = 0..15 for all channels, E = sin(pi k / 32).
        4 bits, 2 periods per byte, high nibble first -> 20 kB per second.
    u8 (for the source board's sd card, array24_ui.py): the same 64 dac6 levels, one byte per
        period (0..63), unpacked so the esp32 can stream it straight into CMD -> 40 kB per second.
        a whole song (--len longer than the track just stops at its end), ~8-12 MB:
        uv run music_to_bin.py ../../../../assets/music/world_hold_on.mp3 --format u8 \
            --start 0 --len 600 --max-kb 30000 -o bins/sd/World_Hold_On.bin
        the source board lists every .bin in the card's root and shows the file name with
        '_' -> ' ' ("World Hold On"), so name the output the way it should appear. bins/sd/
        holds only these, so `cp bins/sd/*.bin /Volumes/<card>/` (other .bins would show up too).

flash budget: the pico w micropython build has an 848 KB littlefs filesystem. code takes
~32 KB, so ~816 KB is left = ~27 s (dac6) / ~40 s (nibble). default keeps it < 0.5 MB.
"""

import argparse
import math
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy import signal as sps
from scipy.linalg import solve_toeplitz

FS = 40_000  # one sample per carrier period
S = 32  # output ticks per carrier period (array24 S)
# set by use_format(): level index -> on-beam carrier amplitude
LEVELS_E = LEVELS_E2 = None
K_MAX = None
BYTES_PER_S = {"dac6": FS * 3 // 4, "nibble": FS // 2, "u8": FS}


def use_format(fmt):
    global LEVELS_E, LEVELS_E2, K_MAX
    if fmt in ("dac6", "u8"):
        import dac_levels  # same file the board runs

        LEVELS_E = np.array(dac_levels.LEVEL_E)
    else:
        LEVELS_E = np.sin(np.pi * np.arange(16) / S)  # k -> carrier amplitude
    LEVELS_E2 = LEVELS_E**2
    K_MAX = len(LEVELS_E) - 1


def pack(k, fmt):
    k = np.asarray(k, np.uint32)
    if fmt == "u8":
        return k.astype(np.uint8).tobytes()
    if fmt == "nibble":
        k = np.append(k, np.zeros(len(k) % 2, np.uint32))
        return ((k[0::2] << 4) | k[1::2]).astype(np.uint8).tobytes()
    k = np.append(k, np.zeros(-len(k) % 4, np.uint32))
    w = (k[0::4] << 18) | (k[1::4] << 12) | (k[2::4] << 6) | k[3::4]  # 24 bits per 4 periods
    return np.stack([w >> 16, (w >> 8) & 255, w & 255], axis=1).astype(np.uint8).tobytes()
FS_BYTES_PICO_W = 848 * 1024
CODE_RESERVE_BYTES = 32 * 1024


# ---- notebook chain (same functions, trimmed) ----
def sram_envelope(a, m, f_lo):
    # double integral in the frequency domain, sub-f_lo dropped, then sqrt with offset
    A = np.fft.rfft(a)
    f = np.fft.rfftfreq(len(a), 1 / FS)
    II = np.zeros_like(A)
    keep = f > f_lo
    II[keep] = -A[keep] / (2 * np.pi * f[keep]) ** 2
    ii = np.fft.irfft(II, len(a))
    ii /= np.max(np.abs(ii))
    return np.sqrt((1 + m * ii) / (1 + m))


def envelope_channel(E, f0):
    # transducer resonator seen by the envelope: one-pole lowpass at f0 = fc / 2Q
    alpha = np.exp(-2 * np.pi * f0 / FS)
    b, a = [1 - alpha], [1, -alpha]
    y, _ = sps.lfilter(b, a, E, zi=sps.lfilter_zi(b, a) * E[0])
    return y


def pre_equalize(E, f0, max_boost_db):
    # inverse of the one-pole (E + tau dE/dt), boost capped, then rescaled to <= 1
    f = np.fft.rfftfreq(len(E), 1 / FS)
    G = 1 + 1j * f / f0
    G *= np.minimum(1, 10 ** (max_boost_db / 20) / np.abs(G))
    Ep = np.fft.irfft(np.fft.rfft(E) * G, len(E))
    return np.clip(Ep / max(Ep.max(), 1), 0, 1)


def air_demod(E):
    e2 = E**2
    out = np.zeros_like(e2)
    out[1:-1] = (e2[2:] - 2 * e2[1:-1] + e2[:-2]) * FS**2
    return out


def design_ntf(a, order, free_db, win_db, f_lo, f_hi):
    # |NTF|^2 ~ S_music / |1-z^-1|^4 in band, "free" outside; min-phase fit via levinson
    f, Sxx = sps.welch(a, fs=FS, nperseg=2048)
    W = np.maximum(2 - 2 * np.cos(2 * np.pi * f / FS), 1e-12)
    T = Sxx / W**2
    inb = (f >= f_lo) & (f <= f_hi)
    peak = T[inb].max()
    T[inb] = np.maximum(T[inb], peak * 10 ** (-win_db / 10))
    T[~inb] = peak * 10 ** (free_db / 10)
    R = np.fft.irfft(1 / T)
    return solve_toeplitz(R[:order], -R[1 : order + 1])


def shape_quantize(x, b):
    # error feedback on E^2 -> level indices k. y = x + NTF * e
    mids = (LEVELS_E2[1:] + LEVELS_E2[:-1]) / 2
    gap = np.max(np.diff(LEVELS_E2))
    b = np.asarray(b, float)
    e_hist = np.zeros(len(b))
    k_out = np.empty(len(x), np.uint8)
    for i, xi in enumerate(x):
        v = xi + b @ e_hist
        k = np.searchsorted(mids, v)
        e_hist[1:] = e_hist[:-1]
        e_hist[0] = np.clip(LEVELS_E2[k] - v, -gap, gap)  # clamp so overload can't run away
        k_out[i] = k
    return k_out


def snr_hiss_db(y, ref, f_lo, f_hi):
    # in-band snr, and hiss = quantization error above the band (up to 16 kHz) vs in-band signal
    f, Pr = sps.welch(ref[100:-100], fs=FS, nperseg=4096)
    _, Pe = sps.welch((y - ref)[100:-100], fs=FS, nperseg=4096)
    inb, above = (f >= f_lo) & (f < f_hi), (f >= f_hi) & (f < 16e3)
    sig = Pr[inb].sum()
    return 10 * np.log10(sig / Pe[inb].sum()), 10 * np.log10(Pe[above].sum() / sig)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("audio", type=Path, nargs="?", help="song (not needed with --tone or --const)")
    ap.add_argument("-o", "--out", type=Path, default=Path(__file__).with_name("song.bin"))
    ap.add_argument("--start", type=float, default=30.0, help="clip start (s)")
    ap.add_argument("--len", type=float, default=15.0, help="clip length (s); 30 kB/s dac6, 20 kB/s nibble")
    ap.add_argument("--format", choices=("dac6", "nibble", "u8"), default="dac6")
    ap.add_argument("--f-lo", type=float, default=300.0)
    ap.add_argument("--f-hi", type=float, default=5000.0)
    ap.add_argument("--m", type=float, default=0.9, help="SRAM modulation depth")
    ap.add_argument("--q", type=float, default=10.0, help="transducer Q for pre-eq (0 = no pre-eq)")
    ap.add_argument("--peak", type=float, default=1.0, help="max carrier amplitude 0..1 (loudness/heat)")
    ap.add_argument("--fade-ms", type=float, default=40.0)
    ap.add_argument("--max-kb", type=float, default=500.0, help="refuse to write more than this")
    ap.add_argument("--preview", type=Path, help="write a wav of the modelled demodulated audio")
    # debug modes (a/b listening tests)
    ap.add_argument("--plain", action="store_true", help="plain rounding instead of noise shaping")
    ap.add_argument("--tone", type=float, help="replace the song with a sine at this freq (Hz)")
    ap.add_argument("--const", type=int, help="constant level for --len s: no audio at all")
    args = ap.parse_args()
    use_format(args.format)

    n_bytes = math.ceil(args.len * BYTES_PER_S[args.format])
    if n_bytes > args.max_kb * 1024:
        ap.error(f"{args.len} s = {n_bytes / 1024:.0f} KB > --max-kb {args.max_kb:.0f}")

    if args.const is not None:  # steady carrier: anything audible is not the audio path
        k = np.full(int(args.len * FS), np.clip(args.const, 0, K_MAX), np.uint8)
        args.out.write_bytes(pack(k, args.format))
        print(f"wrote {args.out}: constant level {k[0]} (E={LEVELS_E[k[0]]:.2f}) for {len(k) / FS:.1f} s")
        return

    # ---- load, mono, 40 kHz, clip ----
    if args.tone:
        clip = np.sin(2 * np.pi * args.tone * np.arange(int(args.len * FS)) / FS)
    else:
        raw, sr = sf.read(args.audio, always_2d=True)
        mono = raw.mean(axis=1)
        g = math.gcd(FS, sr)
        mono = sps.resample_poly(mono, FS // g, sr // g)  # lowpasses at 20 kHz first
        i0 = int(args.start * FS)
        clip = mono[i0 : i0 + int(args.len * FS)]
    if len(clip) < FS // 10:
        ap.error("clip is empty, check --start / --len against the track length")

    # ---- band-limit + SRAM + pre-eq + fade ----
    sos = sps.butter(6, [args.f_lo, args.f_hi], "bp", fs=FS, output="sos")
    bl = sps.sosfiltfilt(sos, clip)
    bl /= np.max(np.abs(bl))
    E = sram_envelope(bl, args.m, args.f_lo)
    f0 = FS / (2 * args.q) if args.q > 0 else None
    if f0:
        E = pre_equalize(E, f0, max_boost_db=12)
    E *= min(1.0, args.peak) * LEVELS_E[-1]  # top of the reachable range
    nf = int(args.fade_ms * 1e-3 * FS)
    fade = 0.5 - 0.5 * np.cos(np.pi * np.arange(nf) / nf)
    E[:nf] *= fade
    E[-nf:] *= fade[::-1]

    chain = (lambda x: envelope_channel(x, f0)) if f0 else (lambda x: x)
    ref_full = air_demod(chain(E))

    if args.plain:  # nearest level in E^2, no feedback
        k = np.searchsorted((LEVELS_E2[1:] + LEVELS_E2[:-1]) / 2, E**2).astype(np.uint8)
    else:
        best = pick_ntf(E, bl, chain, args)
        print(f"using ntf {best[2]}, quantizing {len(E) / FS:.1f} s ...")
        k = shape_quantize(E**2, best[1])
    finish(k, E, chain, ref_full, args)


def pick_ntf(E, bl, chain, args):
    # pick the noise-shaping filter on a short excerpt (python loop is slow)
    ex = slice(len(E) // 2 - FS, len(E) // 2 + FS) if len(E) > 3 * FS else slice(None)
    best = None
    # free_db = how much louder the noise may be outside the band. gentle values cost ~nothing
    # in-band and cut the hiss, so pick by (snr - hiss), not snr alone
    for order, free_db, win_db in ((32, 10, 40), (32, 5, 40), (32, 0, 40), (32, -5, 40), (16, 0, 40)):
        b = design_ntf(bl, order, free_db, win_db, args.f_lo, args.f_hi)
        k = shape_quantize(E[ex] ** 2, b)
        railed = np.mean((k == 0) | (k == K_MAX))
        snr, hiss = snr_hiss_db(air_demod(chain(LEVELS_E[k])), air_demod(chain(E[ex])), args.f_lo, args.f_hi)
        print(f"  ntf {order:2d}/{free_db}/{win_db}: in-band snr {snr:6.1f} dB, hiss {hiss:+5.1f} dB, railed {100 * railed:4.1f}%")
        if railed < 0.01 and (best is None or snr - hiss > best[0]):
            best = (snr - hiss, b, (order, free_db, win_db))
    if best is None:
        raise SystemExit("every NTF overloads the quantizer; try a lower --peak")
    return best


def finish(k, E, chain, ref_full, args):
    out = air_demod(chain(LEVELS_E[k]))
    snr, hiss = snr_hiss_db(out, ref_full, args.f_lo, args.f_hi)

    packed = pack(k, args.format)
    args.out.write_bytes(packed)

    free = FS_BYTES_PICO_W - CODE_RESERVE_BYTES
    print(f"wrote {args.out} : {len(packed) / 1024:.0f} KB, {len(k) / FS:.1f} s, in-band snr {snr:.1f} dB, hiss {hiss:+.1f} dB")
    print(f"pico w fs {FS_BYTES_PICO_W // 1024} KB, ~{free // 1024} KB for audio = {free / BYTES_PER_S[args.format]:.0f} s max ({args.format})")
    print(f"mean carrier amplitude {LEVELS_E[k].mean():.2f}, {len(LEVELS_E)} levels ({args.format}), {100 * np.mean(k == K_MAX):.2f}% at the top")

    if args.preview:
        y = sps.sosfiltfilt(sps.butter(2, 100, "hp", fs=FS, output="sos"), out)
        sf.write(args.preview, (0.9 * y / np.max(np.abs(y))).astype(np.float32), FS)
        print(f"preview (modelled air demod) -> {args.preview}")


if __name__ == "__main__":
    main()
