#!/usr/bin/env python3
"""SPEED / Warp Speed Wave 7 (stream A, author playtest 1 items 2, 3, 4, 6): original synthesized cues.

Everything here is original deterministic synthesis (numpy only), dedicated CC0 like the rest of tools/speed-audio.
No samples, no recordings, no third-party material.

Outputs (48 kHz mono PCM16 unless noted):
  SpeedAudio/kill_confirm_{0..3}.wav          normal kill: distorted power-chord stab + kick/snare, choked ending
  SpeedAudio/kill_confirm_head_{0,1}.wav      headshot: higher stab + whammy-dive squeal
  SpeedAudio/kill_confirm_close_{0,1}.wav     close / melee-range kill: low palm-muted chug-chug-HIT + crunch
  SpeedAudio/kill_confirm_streak_{0,1}.wav    3rd-4th kill without dying: gallop triplet up to the hit
  SpeedAudio/kill_confirm_rampage_{0,1}.wav   5+ kills: short spooky punk riff ending on a flat-five, choked
  SpeedAudio/boost_remote_{0..2}.wav          someone else hits a boost: swept "zzhwOOM" + zap, heard in 3-D
  TraversalAudio/Wave7/remote_wind_00.wav     6 s seamless wind-rush loop for remote fliers (pitch rides speed)
  TraversalAudio/Wave7/ricochet_{00..03}.wav  incoming-fire impact near you: thwack (+ ricochet whine on 2)
  Construction/Audio/build_place_t{0,1,2}_{floor,wall,small}_{0..2}.wav
                                              build place variants: tier 0 scrap plank, tier 1 sheet steel,
                                              tier 2 heavy plate; floor / wall / small piece; 3 takes each
Run:  python3 tools/speed-audio/build_wave7_audio.py   (writes files + .meta + a JSON report next to this script)
Every clip is checked: peak <= -1.5 dBFS, no clipping, energy above 4 kHz reported (house rule: tame highs).
"""
from __future__ import annotations

import hashlib
import json
import math
import sys
import uuid
import wave
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SA = ROOT / "Assets/StreamingAssets/PlayableR23"
SR = 48000
sys.path.insert(0, str(HERE))
import measure as M  # noqa: E402

REPORT: dict = {}


# ----------------------------------------------------------------------------------------------- basics
def rng(name: str) -> np.random.Generator:
    return np.random.default_rng(int.from_bytes(hashlib.sha256(("wave7:" + name).encode()).digest()[:8], "little"))


def tv(dur: float) -> np.ndarray:
    return np.arange(int(round(dur * SR))) / SR


def place(buf: np.ndarray, sig: np.ndarray, at_s: float, gain: float = 1.0) -> None:
    i = int(round(at_s * SR))
    if i >= len(buf):
        return
    n = min(len(sig), len(buf) - i)
    buf[i:i + n] += gain * sig[:n]


def fft_filter(x: np.ndarray, fn) -> np.ndarray:
    n = len(x)
    m = 1 << int(math.ceil(math.log2(max(2, n * 2))))
    f = np.fft.rfftfreq(m, 1.0 / SR)
    return np.fft.irfft(np.fft.rfft(x, m) * fn(f), m)[:n]


def lowpass(x, fc, order=4):
    return fft_filter(x, lambda f: 1.0 / np.sqrt(1.0 + (f / fc) ** (2 * order)))


def highpass(x, fc, order=2):
    return fft_filter(x, lambda f: 1.0 / np.sqrt(1.0 + (fc / np.maximum(f, 1e-3)) ** (2 * order)))


def bandpass(x, lo, hi, order=2):
    return highpass(lowpass(x, hi, order), lo, order)


def peak_eq(fc, gain_db, q):
    def fn(f):
        g = 10 ** (gain_db / 20) - 1
        return 1 + g / (1 + ((f - fc) / (fc / q / 2)) ** 2)
    return fn


def svf_sweep(x: np.ndarray, freq: np.ndarray, q: float) -> np.ndarray:
    """Time-varying state-variable band-pass (Chamberlin), freq per sample."""
    y = np.zeros_like(x)
    low = band = 0.0
    damp = 1.0 / q
    for i in range(len(x)):
        f = 2.0 * math.sin(math.pi * min(freq[i], SR * 0.2) / SR)
        high = x[i] - low - damp * band
        band += f * high
        low += f * band
        y[i] = band
    return y


def env_ad(t, attack, decay):
    a = np.clip(t / max(attack, 1e-5), 0, 1)
    return a * np.exp(-np.maximum(t - attack, 0) / decay)


def finish(x: np.ndarray, peak_db: float = -1.6, lp: float = 4300.0, fade_ms: float = 6.0) -> np.ndarray:
    """Tame highs, remove DC, short fade at the end, peak-normalise."""
    x = x - np.mean(x)
    x = lowpass(x, lp, 3)
    x = highpass(x, 28, 2)
    n = int(fade_ms * SR / 1000)
    if n > 1:
        x[-n:] *= np.linspace(1, 0, n) ** 2
    x[:16] *= np.linspace(0, 1, 16)
    pk = float(np.max(np.abs(x)))
    return x * (10 ** (peak_db / 20) / max(pk, 1e-9))


def write_wav(path: Path, x: np.ndarray, sr: int = SR, channels: int = 1) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    pcm = np.round(np.clip(x, -1, 1) * 32767).astype("<i2")
    with wave.open(str(path), "wb") as w:
        w.setnchannels(channels)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(pcm.tobytes())
    meta = Path(str(path) + ".meta")
    if not meta.exists():
        guid = uuid.uuid5(uuid.NAMESPACE_URL, "speed:wave7:audio:" + str(path.relative_to(ROOT))).hex
        meta.write_text(f"fileFormatVersion: 2\nguid: {guid}\nDefaultImporter:\n  externalObjects: {{}}\n"
                        "  userData: \n  assetBundleName: \n  assetBundleVariant: \n")


def stats(x: np.ndarray, sr: int = SR) -> dict:
    spec = np.abs(np.fft.rfft(x)) ** 2
    f = np.fft.rfftfreq(len(x), 1 / sr)
    tot = max(spec.sum(), 1e-20)
    return {"seconds": round(len(x) / sr, 3), "peak_dbfs": round(20 * math.log10(max(np.max(np.abs(x)), 1e-9)), 2),
            "momentary_max_lufs": round(M.momentary_max(x, sr), 1) if len(x) > 0.4 * sr else None,
            "speaker_momentary_max_lufs": round(M.speaker_momentary_max(x, sr), 1) if len(x) > 0.4 * sr else None,
            "above_4k_pct": round(100 * spec[f > 4000].sum() / tot, 2),
            "below_250_pct": round(100 * spec[f < 250].sum() / tot, 1),
            "centroid_hz": round(float((spec * f).sum() / tot))}


def save(rel: str, x: np.ndarray, note: str) -> None:
    path = SA / rel
    write_wav(path, x)
    s = stats(x)
    s["feel"] = note
    REPORT[rel] = s
    assert s["peak_dbfs"] <= -1.45, (rel, s)
    print(f"  {rel:52s} {s['seconds']:5.2f}s peak {s['peak_dbfs']:6.2f} Mmax {s['momentary_max_lufs']} spk {s['speaker_momentary_max_lufs']} >4k {s['above_4k_pct']:5.2f}%")


# ----------------------------------------------------------------------------------------------- instruments
def ks_string(f0: float, dur: float, r: np.random.Generator, damp: float = 0.9985, mute: float = 0.0) -> np.ndarray:
    """Karplus-Strong plucked string with fractional-delay tuning; mute 0..1 = palm mute."""
    n = int(dur * SR)
    period = SR / f0
    N = int(period)
    frac = period - N
    buf = r.uniform(-1, 1, N + 2)
    # pluck near the bridge: brighter; palm mute: darker excitation
    k = 2 + int(mute * 6)
    for _ in range(k):
        buf = 0.5 * (buf + np.roll(buf, 1))
    out = np.empty(n)
    loss = damp - 0.02 * mute
    blend = 0.5 + 0.35 * mute  # stronger averaging = faster HF loss when muted
    idx = 0
    prev = 0.0
    L = len(buf)
    for i in range(n):
        a = buf[idx]
        b = buf[(idx + 1) % L]
        s = (1 - frac) * a + frac * b
        out[i] = s
        nv = loss * (blend * s + (1 - blend) * prev)
        prev = s
        buf[idx] = nv
        idx = (idx + 1) % N
    return out


def amp_cab(x: np.ndarray, drive: float = 9.0, bias: float = 0.12) -> np.ndarray:
    """Punk amp: tighten, asymmetric drive, 4x12-ish cabinet (no fizz above ~4 kHz)."""
    x = highpass(x, 110, 2)
    x = fft_filter(x, peak_eq(900, 6, 1.0))
    y = np.tanh(drive * (x + bias)) - math.tanh(drive * bias)
    y = np.tanh(1.6 * y)
    y = highpass(y, 85, 2)
    y = fft_filter(y, peak_eq(1500, 4, 1.2))
    y = fft_filter(y, peak_eq(420, -3.5, 1.4))
    y = fft_filter(y, peak_eq(110, 3, 1.0))
    return lowpass(y, 3500, 4)


def power_chord(root: float, dur: float, r, mute=0.0, octave=True, fifth=True, choke: float | None = None) -> np.ndarray:
    x = ks_string(root, dur, r, mute=mute)
    if fifth:
        x += 0.9 * ks_string(root * 1.4983, dur, r, mute=mute)
    if octave:
        x += 0.7 * ks_string(root * 2.0, dur, r, mute=mute)
    x /= max(np.max(np.abs(x)), 1e-9)
    if choke is not None and choke < dur:
        t = tv(dur)
        x *= np.where(t < choke, 1.0, np.exp(-(t - choke) / 0.012))
    return x


def guitar(events, dur: float, r, drive=9.0) -> np.ndarray:
    """events: (time, root_hz, mute, ring_s, kind) ; two slightly detuned takes summed (double-tracked) through the amp."""
    out = np.zeros(int(dur * SR))
    for take, det in ((0, 1.0), (1, 1.0035)):
        dry = np.zeros_like(out)
        for (t0, root, mute, ring, kind) in events:
            ch = power_chord(root * det, ring + 0.02, r, mute=mute, octave=kind != "single", fifth=kind != "single",
                             choke=ring)
            place(dry, ch * (0.75 if mute > 0.5 else 1.0), t0 + take * 0.006)
        out += amp_cab(dry, drive)
    return out / 2


def kick(r, f_hi=160.0, f_lo=58.0, decay=0.085, click=0.6) -> np.ndarray:
    t = tv(decay * 5)
    f = f_lo + (f_hi - f_lo) * np.exp(-t / 0.035)
    ph = 2 * math.pi * np.cumsum(f) / SR
    body = np.sin(ph) * np.exp(-t / decay)
    cl = bandpass(r.normal(0, 1, len(t)), 1200, 3200) * np.exp(-t / 0.004) * click
    return np.tanh(1.8 * (body + cl))


def snare(r, tone=190.0, decay=0.13) -> np.ndarray:
    t = tv(decay * 4)
    body = (np.sin(2 * math.pi * tone * t) + 0.5 * np.sin(2 * math.pi * tone * 1.72 * t)) * np.exp(-t / 0.06)
    nz = bandpass(r.normal(0, 1, len(t)), 900, 4000) * np.exp(-t / decay)
    return np.tanh(1.5 * (0.7 * body + 0.9 * nz / max(np.max(np.abs(nz)), 1e-9)))


def room(x: np.ndarray, r, length=0.22, wet=0.16) -> np.ndarray:
    t = tv(length)
    ir = r.normal(0, 1, len(t)) * np.exp(-t / (length / 5))
    ir = lowpass(ir, 2600, 2)
    ir /= np.sqrt(np.sum(ir ** 2))
    conv = np.convolve(x, ir)[:len(x)]
    return x + wet * conv * (np.max(np.abs(x)) / max(np.max(np.abs(conv)), 1e-9)) * 0.6


# ----------------------------------------------------------------------------------------------- kill confirm
E2, F2, G2, A2, Bb2, B2, C3, D3, D2 = 82.41, 87.31, 98.0, 110.0, 116.54, 123.47, 130.81, 146.83, 73.42


def kill_stab(name, figure, dur, extra=None, drums=None, drive=9.0):
    r = rng(name)
    g = guitar(figure, dur, r, drive)
    mix = 0.78 * g / max(np.max(np.abs(g)), 1e-9)
    for (t0, what, gain) in (drums or []):
        place(mix, kick(r) * 0.8 if what == "k" else snare(r), t0, gain)
    if extra is not None:
        mix += extra(r, dur)
    mix = room(mix, r, 0.18, 0.12)
    mix = highpass(mix, 45, 2)  # no sub the Quest cannot play; keeps headroom for the stab
    mix = np.tanh(1.25 * mix / max(np.max(np.abs(mix)), 1e-9))  # bus glue
    return finish(mix, -1.6)


def squeal(r, dur, t0=0.07, f_from=1450.0, f_to=640.0, length=0.26, gain=0.32):
    """Whammy-dive pinch harmonic through the same amp (stays below ~1.6 kHz fundamental)."""
    out = np.zeros(int(dur * SR))
    t = tv(length)
    f = f_to + (f_from - f_to) * np.exp(-t / (length / 2.6)) + 9 * np.sin(2 * math.pi * 7.5 * t)
    ph = 2 * math.pi * np.cumsum(f) / SR
    s = (np.sin(ph) + 0.35 * np.sin(2 * ph)) * env_ad(t, 0.006, length / 2.2)
    s = amp_cab(0.6 * s, 6.0, 0.05)
    place(out, s / max(np.max(np.abs(s)), 1e-9) * gain, t0)
    return out


def crunch(r, dur, t0=0.0, gain=0.35):
    out = np.zeros(int(dur * SR))
    t = tv(0.16)
    c = bandpass(r.normal(0, 1, len(t)), 260, 1400) * np.exp(-t / 0.045)
    c += 0.6 * np.sin(2 * math.pi * 95 * t) * np.exp(-t / 0.05)
    place(out, np.tanh(2.5 * c / np.max(np.abs(c))) * gain, t0)
    return out


def build_kill_confirms():
    print("== kill confirm (SpeedAudio)")
    # (time s, root Hz, mute 0..1, ring s, kind)
    normals = [
        ([(0.0, E2, 0.9, 0.07, "chord"), (0.11, E2, 0.0, 0.34, "chord")], [(0.11, "k", 1.0), (0.11, "s", 0.55)],
         "chug-HIT on low E: the default kill. Tight, two strokes, cut dead like a band stop."),
        ([(0.0, G2, 0.0, 0.36, "chord")], [(0.0, "k", 1.0), (0.0, "s", 0.6)],
         "one fat open G5 hit with kick+snare, choked at 0.36 s. Shortest, most 'punch'."),
        ([(0.0, A2, 0.9, 0.06, "chord"), (0.075, A2, 0.9, 0.06, "chord"), (0.15, A2, 0.0, 0.32, "chord")],
         [(0.15, "k", 1.0), (0.15, "s", 0.6)], "chug-chug-HIT on A: a little more swagger."),
        ([(0.0, C3, 0.0, 0.1, "chord"), (0.12, B2, 0.0, 0.3, "chord")], [(0.0, "k", 0.8), (0.12, "k", 1.0), (0.12, "s", 0.6)],
         "C5 -> B5 half-step drop: slightly sinister, still a confirm."),
    ]
    for i, (fig, dr, note) in enumerate(normals):
        save(f"SpeedAudio/kill_confirm_{i}.wav", kill_stab(f"kc{i}", fig, 0.62, drums=dr), note)
    heads = [
        ([(0.0, B2, 0.0, 0.34, "chord")], 1450, 640, "B5 hit + whammy-dive squeal: 'that one popped'. Higher than the normal kill."),
        ([(0.0, D3, 0.0, 0.32, "chord")], 1300, 560, "D5 hit + longer dive squeal; the alternate headshot."),
    ]
    for i, (fig, f_from, f_to, note) in enumerate(heads):
        x = kill_stab(f"kh{i}", fig, 0.7, extra=lambda r, d, a=f_from, b=f_to: squeal(r, d, 0.06, a, b),
                      drums=[(0.0, "k", 1.0), (0.0, "s", 0.7)])
        save(f"SpeedAudio/kill_confirm_head_{i}.wav", x, note)
    closes = [
        ([(0.0, D2, 1.0, 0.06, "chord"), (0.085, D2, 1.0, 0.06, "chord"), (0.17, D2, 0.0, 0.32, "chord")],
         "low D chug-chug-HIT with a bone crunch on the hit: up-close / melee-range kill. Heaviest."),
        ([(0.0, E2, 1.0, 0.07, "chord"), (0.17, E2, 0.0, 0.3, "chord")], "low E chug ... HIT with crunch: alternate close kill."),
    ]
    for i, (fig, note) in enumerate(closes):
        hit = fig[-1][0]
        x = kill_stab(f"kx{i}", fig, 0.62, extra=lambda r, d, h=hit: crunch(r, d, h, 0.4),
                      drums=[(hit, "k", 1.0), (hit + 0.004, "k", 0.6), (hit, "s", 0.5)], drive=11.0)
        save(f"SpeedAudio/kill_confirm_close_{i}.wav", x, note)
    streaks = [
        ([(0.0, E2, 0.8, 0.05, "chord"), (0.07, E2, 0.8, 0.05, "chord"), (0.14, G2, 0.0, 0.1, "chord"), (0.26, A2, 0.0, 0.34, "chord")],
         [(0.14, "k", .8), (0.26, "k", 1.0), (0.26, "s", .7)], "gallop E-E-G then A5 hit: you are on a run (3rd and 4th kill)."),
        ([(0.0, G2, 0.8, 0.05, "chord"), (0.07, G2, 0.8, 0.05, "chord"), (0.14, A2, 0.0, 0.1, "chord"), (0.26, C3, 0.0, 0.34, "chord")],
         [(0.14, "k", .8), (0.26, "k", 1.0), (0.26, "s", .7)], "gallop G-G-A then C5 hit: alternate streak."),
    ]
    for i, (fig, dr, note) in enumerate(streaks):
        save(f"SpeedAudio/kill_confirm_streak_{i}.wav", kill_stab(f"ks{i}", fig, 0.78, drums=dr), note)
    rampages = [
        ([(0.0, E2, 0.0, 0.11, "chord"), (0.13, G2, 0.0, 0.11, "chord"), (0.26, A2, 0.0, 0.11, "chord"),
          (0.39, Bb2, 0.0, 0.42, "chord")], [(0.0, "k", .8), (0.13, "k", .8), (0.26, "k", .8), (0.39, "k", 1.0), (0.39, "s", .8)],
         "E-G-A then a flat-five Bb5 held and choked: the spooky 'rampage' riff (5+ kills)."),
        ([(0.0, A2, 0.0, 0.11, "chord"), (0.13, C3, 0.0, 0.11, "chord"), (0.26, D3, 0.0, 0.11, "chord"),
          (0.39, E2 * 2 * 0.94387, 0.0, 0.42, "chord")], [(0.0, "k", .8), (0.13, "k", .8), (0.26, "k", .8), (0.39, "k", 1.0), (0.39, "s", .8)],
         "A-C-D then Eb5 (flat five again), choked: alternate rampage."),
    ]
    for i, (fig, dr, note) in enumerate(rampages):
        x = kill_stab(f"kr{i}", fig, 0.95, extra=lambda r, d: squeal(r, d, 0.42, 1250, 520, 0.4, 0.22), drums=dr)
        save(f"SpeedAudio/kill_confirm_rampage_{i}.wav", x, note)


# ----------------------------------------------------------------------------------------------- remote boost
def build_boost_remote():
    print("== someone else's boost (SpeedAudio)")
    specs = [(300, 2300, 120, 480, "rising swept whoosh + electric zap; someone just hit a pad/ring near you"),
             (240, 1900, 100, 400, "lower, heavier variant of the remote boost whoosh"),
             (360, 2600, 140, 560, "brighter variant (still under 4 kHz)")]
    for i, (lo, hi, z0, z1, note) in enumerate(specs):
        r = rng(f"br{i}")
        dur = 0.72
        t = tv(dur)
        sweep = lo + (hi - lo) * (np.clip(t / 0.34, 0, 1) ** 1.4)
        sweep = np.where(t > 0.34, hi * np.exp(-(t - 0.34) / 0.6), sweep)
        nz = svf_sweep(r.normal(0, 1, len(t)), sweep, 3.0)
        nz *= env_ad(t, 0.22, 0.2)
        zf = z0 + (z1 - z0) * np.clip(t / 0.3, 0, 1)
        ph = 2 * math.pi * np.cumsum(zf) / SR
        saw = 2 * ((ph / (2 * math.pi)) % 1.0) - 1
        zap = lowpass(np.tanh(3 * saw), 2400, 2) * env_ad(t, 0.18, 0.12) * 0.5
        sub = np.sin(2 * math.pi * 62 * t) * env_ad(t, 0.24, 0.16) * 0.6
        crackle = np.zeros_like(t)
        for k in range(10):
            at = 0.12 + r.uniform(0, 0.3)
            tt = tv(0.01)
            place(crackle, bandpass(r.normal(0, 1, len(tt)), 900, 3000) * np.exp(-tt / 0.002), at, r.uniform(0.2, 0.5))
        x = nz / max(np.max(np.abs(nz)), 1e-9) + zap + sub + crackle
        save(f"SpeedAudio/boost_remote_{i}.wav", finish(np.tanh(1.4 * x), -1.8, 3800), note)


# ----------------------------------------------------------------------------------------------- remote wind loop
def build_remote_wind():
    print("== remote wind rush loop (TraversalAudio/Wave7)")
    r = rng("wind")
    dur = 6.0
    n = int(dur * SR)
    f = np.fft.rfftfreq(n, 1 / SR)

    def layer(lo, hi, tilt, res=None, q=4.0, g=0.0):
        ph = r.uniform(0, 2 * math.pi, len(f))
        mag = np.clip(r.normal(1, 0.25, len(f)), 0.1, 2.5)
        mag *= (np.maximum(f, 20) / 200.0) ** (tilt / 6.02)
        band = 1 / np.sqrt(1 + (lo / np.maximum(f, 1)) ** 4) / np.sqrt(1 + (f / hi) ** 8)
        mag *= band
        if res:
            mag *= 1 + g / (1 + ((f - res) / (res / q / 2)) ** 2)
        mag[0] = 0
        y = np.fft.irfft(mag * np.exp(1j * ph), n)
        return y / np.std(y)
    roar = layer(55, 260, -3, 110, 2.0, 1.5)
    rush = layer(180, 2600, -4.5, 720, 3.0, 2.5)
    whistle = layer(500, 1600, -2, 980, 9.0, 5.0)
    t = np.arange(n) / SR
    # periodic modulators (integer cycles over the loop -> seamless)
    m1 = 0.5 + 0.5 * np.sin(2 * math.pi * 2 * t / dur + 0.7)
    m2 = 0.5 + 0.5 * np.sin(2 * math.pi * 5 * t / dur + 2.1)
    m3 = 0.5 + 0.5 * np.sin(2 * math.pi * 3 * t / dur)
    x = 0.55 * roar * (0.7 + 0.3 * m3) + 1.0 * rush * (0.6 + 0.4 * m1) + 0.22 * whistle * m2 * m1
    fr = np.fft.rfftfreq(n, 1 / SR)
    x = np.fft.irfft(np.fft.rfft(x) / np.sqrt(1 + (fr / 3000) ** 8), n)  # circular (no padding): keeps the loop seamless
    x /= np.max(np.abs(x))
    x *= 10 ** (-3.0 / 20)
    rel = "TraversalAudio/Wave7/remote_wind_00.wav"
    write_wav(SA / rel, x)
    s = stats(x)
    # seam check: first/last sample continuity
    s["seam_jump"] = round(float(abs(x[0] - x[-1])), 4)
    s["feel"] = ("rush of air from someone flying past: low roar + broadband rush + faint whistle, slow movement; "
                 "the game raises its pitch and level with the flier's speed")
    REPORT[rel] = s
    print(f"  {rel:52s} {s['seconds']:5.2f}s peak {s['peak_dbfs']:6.2f} Mmax {s['momentary_max_lufs']} >4k {s['above_4k_pct']:5.2f}% seam {s['seam_jump']}")


# ----------------------------------------------------------------------------------------------- ricochet
def build_ricochets():
    print("== incoming impact ricochets (TraversalAudio/Wave7)")
    for i in range(4):
        r = rng(f"ric{i}")
        dur = 0.55 if i < 2 else 0.32
        t = tv(dur)
        x = np.zeros(len(t))
        tt = tv(0.12)
        thwack = bandpass(r.normal(0, 1, len(tt)), 500 + 150 * i, 3400) * np.exp(-tt / (0.018 + 0.004 * i))
        thud = np.sin(2 * math.pi * (110 + 20 * i) * tt) * np.exp(-tt / 0.035)
        place(x, np.tanh(2 * (thwack / np.max(np.abs(thwack)) + 0.8 * thud)), 0.0, 0.9)
        # debris: a few small grains
        for k in range(5 + i):
            at = r.uniform(0.02, 0.16)
            g = tv(0.015)
            place(x, bandpass(r.normal(0, 1, len(g)), 700, 2800) * np.exp(-g / 0.003), at, r.uniform(0.08, 0.25))
        note = "dirt/concrete thwack with debris: fire landing on your cover"
        if i < 2:
            # the classic ricochet whine: a descending tone with flutter, kept under ~2.8 kHz
            wt = tv(0.42)
            f0, f1 = (2100, 820) if i == 0 else (1850, 700)
            fr = f1 + (f0 - f1) * np.exp(-wt / 0.16) + 30 * np.sin(2 * math.pi * 23 * wt)
            ph = 2 * math.pi * np.cumsum(fr) / SR
            whine = np.sin(ph) * env_ad(wt, 0.012, 0.13)  # pure tone: no harmonic above ~2.1 kHz
            whine += 0.25 * bandpass(r.normal(0, 1, len(wt)), 900, 2400) * env_ad(wt, 0.01, 0.07)
            place(x, whine / np.max(np.abs(whine)), 0.018, 0.42)
            note = "thwack + descending ricochet whine: a round skipping off metal near you"
        save(f"TraversalAudio/Wave7/ricochet_{i:02d}.wav", finish(x, -1.8, 3900, 10), note)


# ----------------------------------------------------------------------------------------------- build place
WOOD = [(1.0, 1.0, 0.06), (2.62, 0.55, 0.04), (4.1, 0.3, 0.025), (5.9, 0.16, 0.018)]
STEEL = [(1.0, 1.0, 0.22), (1.59, 0.7, 0.18), (2.14, 0.55, 0.14), (2.65, 0.4, 0.11), (3.24, 0.3, 0.08), (4.18, 0.18, 0.05)]
PLATE = [(1.0, 1.0, 0.36), (1.47, 0.75, 0.3), (2.09, 0.5, 0.22), (2.76, 0.35, 0.15), (3.51, 0.2, 0.09)]


def modal(t, f0, modes, r, detune=0.03):
    y = np.zeros_like(t)
    for ratio, amp, tau in modes:
        f = f0 * ratio * (1 + r.uniform(-detune, detune))
        if f > 3600:
            continue
        y += amp * np.sin(2 * math.pi * f * t + r.uniform(0, 6.28)) * np.exp(-t / tau)
    return y


def nailgun(r, at, dur):
    out = np.zeros(int(dur * SR))
    tt = tv(0.07)
    clack = bandpass(r.normal(0, 1, len(tt)), 900, 3200) * np.exp(-tt / 0.006)
    hiss = bandpass(r.normal(0, 1, len(tt)), 1200, 3400) * env_ad(tt, 0.004, 0.03) * 0.35
    place(out, (clack + hiss) / max(np.max(np.abs(clack)), 1e-9), at, 0.45)
    return out


def rattle(r, at, dur, count=7):
    out = np.zeros(int(dur * SR))
    for k in range(count):
        g = tv(0.02)
        f = r.uniform(1100, 2600)
        grain = np.sin(2 * math.pi * f * g) * np.exp(-g / 0.004) + 0.4 * bandpass(r.normal(0, 1, len(g)), 900, 3000) * np.exp(-g / 0.002)
        place(out, grain, at + r.uniform(0, 0.14) * (k / count + 0.2), r.uniform(0.08, 0.22))
    return out


def build_place_variants():
    print("== build place variants (Construction/Audio)")
    sizes = {"floor": 0.9, "wall": 1.0, "small": 0.78}  # piece size: bigger = lower (small = half wall / window / doorway)
    tiers = {0: ("plank", WOOD, 205.0), 1: ("steel", STEEL, 260.0), 2: ("plate", PLATE, 92.0)}
    rows = []
    for tier, (mat, modes, base) in tiers.items():
        for size, scale in sizes.items():
            for take in range(3):
                name = f"build_place_t{tier}_{size}_{take}"
                r = rng(name)
                dur = {0: 0.55, 1: 0.8, 2: 0.95}[tier]
                t = tv(dur)
                f0 = base / scale * (1 + r.uniform(-0.06, 0.06))  # bigger piece = lower
                body = modal(t, f0, modes, r)
                if tier == 0:
                    # woody: bandlimited knock + low thump of the panel slapping into place
                    knock = lowpass(r.normal(0, 1, len(t)), 1800, 2) * np.exp(-t / 0.012)
                    thump = np.sin(2 * math.pi * (70 / scale) * t) * np.exp(-t / 0.07)
                    x = 0.8 * body + 0.5 * knock / np.max(np.abs(knock)) + 0.7 * thump
                    x += nailgun(r, 0.07 + r.uniform(0, 0.03), dur)
                    if take == 2:
                        x += nailgun(r, 0.16 + r.uniform(0, 0.03), dur) * 0.8
                    note = "scrap plank slapped in + nail-gun clack(s)"
                elif tier == 1:
                    hit = bandpass(r.normal(0, 1, len(t)), 300, 3000) * np.exp(-t / 0.01)
                    thump = np.sin(2 * math.pi * (85 / scale) * t) * np.exp(-t / 0.06)
                    x = 0.75 * body + 0.45 * hit / np.max(np.abs(hit)) + 0.6 * thump
                    # sheet wobble: slow amplitude modulation of the ring
                    x *= 1 + 0.25 * np.sin(2 * math.pi * (7 + r.uniform(-1, 1)) * t) * np.exp(-t / 0.3)
                    x += rattle(r, 0.03, dur, 4) * 0.6
                    note = "sheet steel clang with a wobble, tamed ring"
                else:
                    slam = lowpass(r.normal(0, 1, len(t)), 1600, 2) * np.exp(-t / 0.02)
                    sub = np.sin(2 * math.pi * (52 / scale) * t) * np.exp(-t / 0.12)
                    # struck-edge clank in the 500-1500 Hz band so the plate still reads on small head-strap speakers
                    clank = modal(t, (560 + r.uniform(-40, 40)) / scale, [(1.0, 1.0, 0.09), (1.73, 0.6, 0.06), (2.41, 0.35, 0.04)], r)
                    x = 0.75 * body + 0.5 * slam / np.max(np.abs(slam)) + 0.42 * sub + 0.85 * clank / np.max(np.abs(clank))
                    x += rattle(r, 0.05, dur, 8)
                    note = "heavy plate slam: deep body, sub thump, struck-edge clank, rivet rattle"
                x = np.tanh(1.3 * x / np.max(np.abs(x)))
                x = room(x, r, 0.25, 0.1)
                rel = f"Construction/Audio/{name}.wav"
                y = finish(x, -3.0, 3600, 12)
                # level by what a Quest's small speakers reproduce (250 Hz high-pass), capped full-range
                target = {0: -21.0, 1: -20.3, 2: -19.5}[tier] - 0.6 * take
                y *= 10 ** ((target - M.speaker_momentary_max(y, SR)) / 20)
                full = M.momentary_max(y, SR)
                if full > -14.5:
                    y *= 10 ** ((-14.5 - full) / 20)
                pk = float(np.max(np.abs(y)))
                if pk > 10 ** (-1.6 / 20):
                    y *= 10 ** (-1.6 / 20) / pk
                save(rel, y, f"tier {tier} {mat}, {size} piece, take {take}: {note}")
                rows.append({"kind": f"build_place_t{tier}_{size}", "file": f"{name}.wav",
                             "source": "generated: tools/speed-audio/build_wave7_audio.py (SPEED Wave 7, CC0)"})
    return rows


def update_construction_manifest(rows):
    p = SA / "Construction/Audio/audio.json"
    man = json.loads(p.read_text())
    man["cues"] = [c for c in man["cues"] if not c["kind"].startswith("build_place_t")]
    for row in rows:
        row = dict(row)
        row["sha256"] = hashlib.sha256((SA / "Construction/Audio" / row["file"]).read_bytes()).hexdigest()
        man["cues"].append(row)
    p.write_text(json.dumps(man, indent=2) + "\n")
    print(f"  Construction/Audio/audio.json: {len(man['cues'])} cues")


def write_wave7_traversal_manifest():
    p = SA / "TraversalAudio/Wave7/audio.json"
    cues = [{"kind": "remote_wind", "files": ["remote_wind_00.wav"]},
            {"kind": "ricochet", "files": [f"ricochet_{i:02d}.wav" for i in range(4)]}]
    p.write_text(json.dumps({"cues": cues}, indent=2) + "\n")
    meta = Path(str(p) + ".meta")
    if not meta.exists():
        guid = uuid.uuid5(uuid.NAMESPACE_URL, "speed:wave7:audio:" + str(p.relative_to(ROOT))).hex
        meta.write_text(f"fileFormatVersion: 2\nguid: {guid}\nTextScriptImporter:\n  externalObjects: {{}}\n"
                        "  userData: \n  assetBundleName: \n  assetBundleVariant: \n")
    folder = SA / "TraversalAudio/Wave7"
    fm = Path(str(folder) + ".meta")
    if not fm.exists():
        guid = uuid.uuid5(uuid.NAMESPACE_URL, "speed:wave7:audio:" + str(folder.relative_to(ROOT)) + "/").hex
        fm.write_text(f"fileFormatVersion: 2\nguid: {guid}\nfolderAsset: yes\nDefaultImporter:\n  externalObjects: {{}}\n"
                      "  userData: \n  assetBundleName: \n  assetBundleVariant: \n")
    (folder / "ATTRIBUTION.txt").write_text(
        "SPEED / Warp Speed Wave 7: remote_wind_00.wav and ricochet_00..03.wav are original deterministic synthesis by\n"
        "tools/speed-audio/build_wave7_audio.py, dedicated CC0 1.0. No samples or third-party audio.\n")


def main():
    build_kill_confirms()
    build_boost_remote()
    build_remote_wind()
    build_ricochets()
    write_wave7_traversal_manifest()
    rows = build_place_variants()
    update_construction_manifest(rows)
    out = HERE / "wave7_audio_report.json"
    out.write_text(json.dumps(REPORT, indent=2) + "\n")
    worst = max(v["above_4k_pct"] for v in REPORT.values())
    print(f"report: {out}  ({len(REPORT)} clips, worst >4 kHz share {worst:.2f}%)")


if __name__ == "__main__":
    main()
