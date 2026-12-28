#!/usr/bin/env python3
"""SPEED Wave 3C: give the two punk-rock jingles a decisive ending instead of a fade-out.

    Branding/startup-sting.wav                              2.600 s = 124 800 frames, stereo 48 kHz
    UI/Resources/R26MatchStart.wav                          3.200 s = 153 600 frames, stereo 48 kHz
                                                            4 drumstick clicks at 0.00 0.24 0.48 0.72 s, riff
                                                            downbeat at exactly sample 46 080 (0.96000 s)

The riff body is the same real CC0 punk recording ("Flesh and Blood") the jingles always used. It is read from
Soundscape/combat.wav (stable source, never modified here) starting at frame RIFF_START, where both old jingles
were verified to match it (normalised cross-correlation 0.93 / 0.92). Instead of fading that riff out, the riff
is cut on one of its own hits and a tight "button" is slammed on top: a drop-tuned Eb power-chord stab
(double-tracked amp through a cabinet roll-off), kick, snare and a dark crash. The chord rings for roughly
0.45 s through a natural amp-style decay, then drops to clean digital silence.

Deterministic (fixed seeds), numpy only. Usage:
    python3 tools/speed-audio/fix_punk_jingles.py [--out-dir DIR]     # default: write over the shipped files
"""
from __future__ import annotations

import argparse
import math
import wave
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
SR = 48000
COMBAT = ROOT / "Assets/StreamingAssets/PlayableR23/Soundscape/combat.wav"
STING = ROOT / "Assets/StreamingAssets/PlayableR23/Branding/startup-sting.wav"
MATCH = ROOT / "Assets/Ashfall/Integration/Playable/UI/Resources/R26MatchStart.wav"

RIFF_START = 1_164_960          # frame in combat.wav where the old jingles' riff begins (24.270 s)
STING_FRAMES, MATCH_FRAMES = 124_800, 153_600
DOWNBEAT = 46_080               # R26MatchStart riff downbeat (0.96000 s), checked by verify_speed_assets.py
STING_BUTTON_S = 1.94           # final button of the startup sting (a hit the source riff itself plays at 1.94 s)
MATCH_BUTTON_S = 2.50           # final button of the match-start cue (source riff hit at 1.54 s -> 0.96 + 1.54)
PEAK_DBFS = -2.0
RIFF_RMS_DBFS = -15.0           # riff level inside the jingle before limiting + final normalisation
LIMIT_CEILING = 0.55            # soft-limiter knee (linear) applied to the whole mix before the final peak normalisation

# Eb power chord, drop-tuned: Eb2 Bb2 Eb3 Bb3 (Hz)
CHORD = (77.78, 116.54, 155.56, 233.08)


# ------------------------------------------------------------------------------------------------ io
def read_wav(path: Path) -> np.ndarray:
    with wave.open(str(path), "rb") as w:
        assert w.getsampwidth() == 2 and w.getframerate() == SR
        ch = w.getnchannels()
        x = np.frombuffer(w.readframes(w.getnframes()), "<i2").reshape(-1, ch).astype(np.float64) / 32768.0
    return x if ch == 2 else np.repeat(x, 2, axis=1)


def write_wav(path: Path, x: np.ndarray) -> None:
    pcm = np.round(np.clip(x, -1.0, 1.0) * 32767.0).astype("<i2")
    with wave.open(str(path), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())


# ------------------------------------------------------------------------------------------------ dsp helpers
def smoothstep(a: float, b: float, x: np.ndarray) -> np.ndarray:
    t = np.clip((x - a) / (b - a), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def fft_filter(x: np.ndarray, response) -> np.ndarray:
    """Zero-phase magnitude filter: response(freq_hz) -> gain array."""
    n = len(x)
    spec = np.fft.rfft(x, 2 * n)
    f = np.fft.rfftfreq(2 * n, 1.0 / SR)
    return np.fft.irfft(spec * response(f), 2 * n)[:n]


def db(v: float) -> float:
    return 20.0 * math.log10(max(v, 1e-12))


def lin(d: float) -> float:
    return 10.0 ** (d / 20.0)


# ------------------------------------------------------------------------------------------------ button instruments
def guitar_stab(n: int, seed: int) -> np.ndarray:
    """Double-tracked distorted Eb power chord, stereo (n, 2), starting at sample 0, ringing out to silence."""
    rng = np.random.default_rng(seed)
    t = np.arange(n) / SR
    out = np.zeros((n, 2))
    for side, (cents, strum) in enumerate(((-7.0, 0.0), (+6.0, 0.0011))):  # two takes: L slightly flat, R sharp
        sig = np.zeros(n)
        for k, f0 in enumerate(CHORD):
            f = f0 * 2.0 ** ((cents + rng.uniform(-1.5, 1.5)) / 1200.0)
            ts = t - strum * (k / 3.0) - rng.uniform(0.0, 0.0006)
            ph = rng.uniform(0, 2 * math.pi)
            nh = int(5200.0 / f)
            for h in range(1, nh + 1):
                sig += np.where(ts >= 0, np.sin(2 * math.pi * f * h * np.maximum(ts, 0) + ph * h) / h ** 0.9, 0.0) \
                       / (1.0 + 0.35 * k)
        # amp-style envelope BEFORE the distortion: gain (and so grit) relaxes as the note dies away
        env = np.minimum(t / 0.0015, 1.0) * np.exp(-t / 0.20)
        sig *= env
        sig = fft_filter(sig, lambda f: (f / 110.0) ** 2 / (1.0 + (f / 110.0) ** 2) ** 1.0)  # pre-HP, tighten lows
        sig = np.tanh(7.5 * sig / np.max(np.abs(sig)) + 0.12) - np.tanh(0.12)               # asymmetric tube-ish clip
        out[:, side] = sig
    # cabinet: low cut ~85 Hz, steep high roll-off ~3.4 kHz, mild 1.6 kHz bite
    cab = lambda f: ((f / 85.0) ** 2 / (1.0 + (f / 85.0) ** 2)) / np.sqrt(1.0 + (f / 3400.0) ** 6) \
        * (1.0 + 0.35 * np.exp(-((np.log2(np.maximum(f, 1.0) / 1600.0)) ** 2) / 0.5))
    out = np.stack([fft_filter(out[:, 0], cab), fft_filter(out[:, 1], cab)], 1)
    # clean ring-out: natural decay, then a smooth gate that lands on true silence by ~0.58 s
    gate = 1.0 - smoothstep(0.30, 0.58, t)
    out *= gate[:, None]
    return out / np.max(np.abs(out))


def kick(n: int) -> np.ndarray:
    t = np.arange(n) / SR
    tau = 0.022
    phase = 2 * math.pi * (46.0 * t + (135.0 - 46.0) * tau * (1.0 - np.exp(-t / tau)))
    body = np.sin(phase) * np.minimum(t / 0.0008, 1.0) * np.exp(-t / 0.13)
    rng = np.random.default_rng(11)
    click = fft_filter(rng.normal(0, 1, n), lambda f: 1.0 / np.sqrt(1.0 + (f / 3200.0) ** 4)) * np.exp(-t / 0.003)
    k = body + 0.25 * click / np.max(np.abs(click))
    return k / np.max(np.abs(k))


def snare(n: int) -> np.ndarray:
    t = np.arange(n) / SR
    rng = np.random.default_rng(23)
    noise = fft_filter(rng.normal(0, 1, n), lambda f: (f / 900.0) ** 2 / (1.0 + (f / 900.0) ** 2) / np.sqrt(1.0 + (f / 4200.0) ** 4))
    tone = np.sin(2 * math.pi * 188.0 * t * (1.0 + 0.5 * np.exp(-t / 0.012))) * np.exp(-t / 0.055)
    s = 0.85 * noise / np.max(np.abs(noise)) * np.exp(-t / 0.095) + 0.55 * tone
    return s / np.max(np.abs(s))


def crash(n: int, seed: int) -> np.ndarray:
    """Dark crash (stereo): band-limited noise, no shriek above ~5 kHz."""
    t = np.arange(n) / SR
    rng = np.random.default_rng(seed)
    out = np.zeros((n, 2))
    for ch in range(2):
        z = fft_filter(rng.normal(0, 1, n), lambda f: (f / 1100.0) ** 1.5 / (1.0 + (f / 1100.0) ** 1.5) / np.sqrt(1.0 + (f / 4300.0) ** 6))
        out[:, ch] = z / np.max(np.abs(z))
    env = (0.55 * np.exp(-t / 0.07) + 0.45 * np.exp(-t / 0.30)) * (1.0 - smoothstep(0.45, 0.65, t))
    return out * env[:, None]


def button(n: int, level: float = 1.0) -> np.ndarray:
    """The full final hit starting at sample 0 of an n-sample buffer."""
    g = guitar_stab(n, 7)
    k = kick(n)[:, None]
    s = snare(n)[:, None]
    c = crash(n, 5)
    mix = 0.95 * g + 0.62 * k + 0.50 * s + 0.26 * c
    return mix * level


def downbeat_accent(n: int) -> np.ndarray:
    """Short kick + crash that makes the match-start riff downbeat land (first sample is non-zero by construction)."""
    c = crash(n, 9)
    c *= 1.0 - smoothstep(0.12, 0.30, np.arange(n) / SR)[:, None]
    return 0.55 * kick(n)[:, None] + 0.20 * c


# ------------------------------------------------------------------------------------------------ riff
def riff_slice(src: np.ndarray, length: int, cut: int, gain: float, fade_in: int) -> np.ndarray:
    """Real riff, `length` frames; hard-cut after `cut` frames with a 4 ms release so the button replaces it."""
    r = src[RIFF_START:RIFF_START + length].copy() * gain
    r[cut:] = 0.0
    rel = int(0.004 * SR)
    r[cut - rel:cut] *= np.linspace(1.0, 0.0, rel)[:, None]
    if fade_in:
        r[:fade_in] *= np.linspace(0.0, 1.0, fade_in)[:, None]
    return r


def riff_gain(src: np.ndarray, seconds: float) -> float:
    seg = src[RIFF_START:RIFF_START + int(seconds * SR)]
    return lin(RIFF_RMS_DBFS) / math.sqrt(float(np.mean(seg ** 2)))


def soft_limit(x: np.ndarray) -> np.ndarray:
    """Transparent tanh limiter so the riff keeps its loudness next to the drum + chord button."""
    return LIMIT_CEILING * np.tanh(x / LIMIT_CEILING)


def normalise(x: np.ndarray) -> np.ndarray:
    return x * (lin(PEAK_DBFS) / float(np.max(np.abs(x))))


# ------------------------------------------------------------------------------------------------ jingles
def build_sting(src: np.ndarray, gain: float) -> np.ndarray:
    tb = int(round(STING_BUTTON_S * SR))
    x = np.zeros((STING_FRAMES, 2))
    x += riff_slice(src, STING_FRAMES, tb - int(0.003 * SR) + 1, gain, int(0.004 * SR))[:STING_FRAMES]
    x[tb - int(0.003 * SR):] += button(STING_FRAMES - (tb - int(0.003 * SR)), 1.0)
    return finish(x, tb)


def build_match(src: np.ndarray, gain: float) -> np.ndarray:
    x = np.zeros((MATCH_FRAMES, 2))
    rng = np.random.default_rng(777)
    for click_s in (0.00, 0.24, 0.48, 0.72):                    # four drumstick clicks (same recipe as the original)
        c0 = int(round(click_s * SR))
        clen = int(0.028 * SR)
        t = np.arange(clen) / SR
        stick = (np.sin(2 * math.pi * 1650.0 * t) * 0.55 + np.sin(2 * math.pi * 2940.0 * t) * 0.35
                 + rng.normal(0.0, 0.25, clen)) * np.exp(-t / 0.0045)
        x[c0:c0 + clen] += (stick * 0.65)[:, None]
    tb = int(round(MATCH_BUTTON_S * SR))
    rem = MATCH_FRAMES - DOWNBEAT
    cut = tb - 3 * SR // 1000 - DOWNBEAT
    riff = riff_slice(src, rem, cut + 1, gain, 0)
    x[DOWNBEAT:] += riff
    x[DOWNBEAT:DOWNBEAT + 14400] += downbeat_accent(14400)
    x[tb - int(0.003 * SR):] += button(MATCH_FRAMES - (tb - int(0.003 * SR)), 1.0)
    return finish(x, tb, clicks_scale=True)


def finish(x: np.ndarray, tb: int, clicks_scale: bool = False) -> np.ndarray:
    x = normalise(soft_limit(x))
    x[-int(0.06 * SR):] = 0.0                                   # last 60 ms: exact digital silence (gate is already ~0)
    return x


# ------------------------------------------------------------------------------------------------ report
def report(name: str, x: np.ndarray, tb: int) -> None:
    pk = float(np.max(np.abs(x)))
    n = len(x)
    pre = x[tb - int(0.5 * SR):tb - int(0.01 * SR)]
    hit = x[tb:tb + int(0.25 * SR)]
    tail = x[tb + int(0.25 * SR):tb + int(0.45 * SR)]
    sil = x[-int(0.06 * SR):]
    f = np.fft.rfftfreq(len(x[tb:]), 1.0 / SR)
    sp = np.abs(np.fft.rfft(x[tb:, 0])) ** 2
    hf = float(sp[f > 4000.0].sum() / sp.sum())
    last = np.where(np.max(np.abs(x), axis=1) > 3.0 / 32768.0)[0][-1]
    print(f"{name}: {n} frames ({n / SR:.3f} s), peak {db(pk):.2f} dBFS, finite={np.isfinite(x).all()}, "
          f"clipped samples={(np.abs(x) >= 0.9999).sum()}")
    print(f"   riff rms before button {db(math.sqrt(np.mean(pre ** 2))):.1f} dB | button first 250 ms rms "
          f"{db(math.sqrt(np.mean(hit ** 2))):.1f} dB | ring 250-450 ms rms {db(math.sqrt(np.mean(tail ** 2))):.1f} dB")
    print(f"   energy above 4 kHz after the hit: {100 * hf:.2f} %  | last audible sample {last / SR:.3f} s "
          f"(ring-out {(last - tb) / SR:.3f} s) | final 60 ms max |x| = {float(np.max(np.abs(sil))):.0f}")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out-dir", default="", help="write both wavs here instead of over the shipped files")
    a = ap.parse_args()
    src = read_wav(COMBAT)
    gain = riff_gain(src, 1.9)
    sting = build_sting(src, gain)
    match = build_match(src, gain)
    report("startup-sting", sting, int(round(STING_BUTTON_S * SR)))
    report("R26MatchStart", match, int(round(MATCH_BUTTON_S * SR)))
    if a.out_dir:
        out = Path(a.out_dir)
        out.mkdir(parents=True, exist_ok=True)
        write_wav(out / "startup-sting.wav", sting)
        write_wav(out / "R26MatchStart.wav", match)
    else:
        write_wav(STING, sting)
        write_wav(MATCH, match)
    print("written to", a.out_dir or "shipped locations")


if __name__ == "__main__":
    main()
