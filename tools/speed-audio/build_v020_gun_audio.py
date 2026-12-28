#!/usr/bin/env python3
"""Warp Speed 0.2.0: original gun, melee and grenade sounds (replaces every Population: One / unknown-provenance cue)
and a shot of its own for each new 0.2.0 gun.

Brief: campaign/speed/v020/audio/guns/BRIEF.md; inventory and provenance: campaign/speed/v020/audio/guns/INVENTORY.md.

Everything here is original deterministic numpy synthesis (no samples, recordings or library material), dedicated CC0
like the rest of tools/speed-audio. Each cue's random source is seeded from "v020gun:<file name>", so a re-run
reproduces every file byte for byte.

Replaced files keep their name, sample rate, channel count and frame count, so no code or manifest change is needed.
New files (HandsWeapons/audio/<id>-shot-0.wav, pump12-bolt-0.wav, lever-bolt-0.wav) are registered in audio.json by
hand (exact-byte edits, see the campaign LOG).

Recipes
  shot:      supersonic crack (rifles), muzzle blast (Friedlander-shaped noise pop), pitch-dropping thump (weight),
             band-passed body noise shaped by the gun's resonances, mechanical clacks (action cycling), an asymmetric
             fuzz on the dry hit (punk grit), then an outdoor tail (diffuse decay + discrete slaps). Automatic guns
             fade to digital silence before their voice is reused (R23Audio: 16 rotating voices, hard Stop()).
  mechanics: modal steel/polymer clicks, spring and rail scrapes, cloth rustle; weight sets pitch and decay.
  melee:     swept band-pass whooshes, inharmonic steel rings, thuds; katana shield is a slow eerie drone.
  grenades:  throw whoosh + spoon flick, frag blast (sub kick, fuzzed noise, debris), zone bloom/arm, shield pulse.
Every cue is low-passed at <= 5.5 kHz (nothing harsh on Quest speakers), DC-free, faded in over 0.3 ms and out to 0.

Run (writes the wavs + .meta for new files, and build_v020_gun_audio_report.json next to this script):
  python3 tools/speed-audio/build_v020_gun_audio.py [--only shots,mech,melee,grenades,new] [--out DIR] [--list]
--out DIR writes into DIR (same relative paths) instead of the project, for previews.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import sys
import wave
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SA = ROOT / "Assets/StreamingAssets/PlayableR23"
sys.path.insert(0, str(HERE))
import measure as M  # noqa: E402

SR = 48000
TAG = "tools/speed-audio/build_v020_gun_audio.py"


# ------------------------------------------------------------------------------------------------ basics
def rng(name: str) -> np.random.Generator:
    return np.random.default_rng(seed_of(name))


def seed_of(name: str) -> int:
    return int.from_bytes(hashlib.sha256(("v020gun:" + name).encode()).digest()[:8], "little")


def tv(d: float) -> np.ndarray:
    return np.arange(int(round(d * SR))) / SR


def place(buf: np.ndarray, sig: np.ndarray, at: float, gain: float = 1.0) -> None:
    i = int(round(at * SR))
    if i >= len(buf) or i < 0:
        return
    n = min(len(sig), len(buf) - i)
    buf[i:i + n] += gain * sig[:n]


def fftf(x: np.ndarray, fn) -> np.ndarray:
    n = len(x)
    m = 1 << int(math.ceil(math.log2(max(2, n * 2))))
    f = np.fft.rfftfreq(m, 1.0 / SR)
    return np.fft.irfft(np.fft.rfft(x, m) * fn(f), m)[:n]


def lp(x, fc, order=4):
    return fftf(x, lambda f: 1.0 / np.sqrt(1.0 + (f / fc) ** (2 * order)))


def hp(x, fc, order=2):
    return fftf(x, lambda f: 1.0 / np.sqrt(1.0 + (fc / np.maximum(f, 1e-3)) ** (2 * order)))


def bp(x, lo, hi, order=2):
    return hp(lp(x, hi, order), lo, order)


def peq(x, fc, gain_db, q):
    g = 10 ** (gain_db / 20) - 1
    return fftf(x, lambda f: 1 + g / (1 + ((f - fc) / (fc / q / 2)) ** 2))


def norm(x: np.ndarray) -> np.ndarray:
    return x / max(float(np.max(np.abs(x))), 1e-12)


def fuzz(x: np.ndarray, drive: float, bias: float = 0.15) -> np.ndarray:
    """Asymmetric two-stage fuzz (even + odd harmonics), DC removed, unity-ish level."""
    if drive <= 0:
        return x
    y = np.tanh(drive * (x + bias)) - math.tanh(drive * bias)
    y = np.tanh(1.6 * y)
    y = y - np.mean(y)
    return y * (np.max(np.abs(x)) / max(np.max(np.abs(y)), 1e-12))


def sweep_bp(x: np.ndarray, f: np.ndarray, q: float) -> np.ndarray:
    """Time-varying band-pass (Chamberlin SVF), cutoff per sample."""
    y = np.zeros_like(x)
    low = band = 0.0
    damp = 1.0 / q
    fc = 2.0 * np.sin(np.pi * np.minimum(f, SR * 0.18) / SR)
    for i in range(len(x)):
        high = x[i] - low - damp * band
        band += fc[i] * high
        low += fc[i] * band
        y[i] = band
    return y


def modal(r, f0: float, modes, dur: float, detune: float = 0.02, strike_lvl: float = 0.35, fmax: float = 1e9) -> np.ndarray:
    """Struck object: sum of decaying partials (ratio, amp, tau), struck by a short noise burst."""
    t = tv(dur)
    y = np.zeros(len(t))
    for ratio, a, tau in modes:
        f = f0 * ratio * (1 + r.uniform(-detune, detune))
        if f > min(SR * 0.45, fmax):
            continue
        y += a * np.sin(2 * np.pi * f * t + r.uniform(0, 2 * np.pi)) * np.exp(-t / tau)
    strike = lp(r.normal(0, 1, len(t)), 5000, 2) * np.exp(-t / 0.0012)
    y = y + strike_lvl * norm(strike) * np.max(np.abs(y))
    y[: min(len(y), 8)] *= np.linspace(0, 1, min(len(y), 8))
    nf = len(y) // 5
    y[-nf:] *= np.cos(0.5 * np.pi * np.linspace(0, 1, nf)) ** 2   # no truncation step at the window end
    return y


STEEL = [(1.0, 1.0, 0.05), (1.59, 0.7, 0.04), (2.14, 0.55, 0.03), (2.65, 0.4, 0.025), (3.24, 0.3, 0.02), (4.18, 0.18, 0.012)]
POLY = [(1.0, 1.0, 0.018), (1.73, 0.6, 0.012), (2.6, 0.35, 0.008), (3.9, 0.2, 0.005)]
WOOD = [(1.0, 1.0, 0.03), (2.62, 0.55, 0.02), (4.1, 0.3, 0.012), (5.9, 0.16, 0.008)]
BLADE = [(1.0, 1.0, 0.9), (2.76, 0.6, 0.7), (5.4, 0.4, 0.45), (8.93, 0.25, 0.3), (13.3, 0.12, 0.2)]


def click(r, f0: float, dur=0.06, modes=STEEL, decay_scale=1.0, strike_lvl=0.35, fmax=1e9) -> np.ndarray:
    return modal(r, f0, [(a, b, c * decay_scale) for a, b, c in modes], dur, strike_lvl=strike_lvl, fmax=fmax)


# gun mechanics: short, dry clacks (parts are clamped in a receiver: they knock, they do not ring)
MSTEEL = [(1.0, 1.0, 0.008), (1.59, 0.7, 0.006), (2.14, 0.55, 0.0045), (2.65, 0.4, 0.0035), (3.24, 0.3, 0.003), (4.18, 0.18, 0.002)]
MPOLY = [(1.0, 1.0, 0.006), (1.73, 0.6, 0.004), (2.6, 0.35, 0.003), (3.9, 0.2, 0.002)]


def scrape(r, dur: float, lo: float, hi: float, f_from: float, f_to: float, grain: float = 0.6) -> np.ndarray:
    """Rail / spring scrape: noise through a moving band, with rough granular amplitude."""
    t = tv(dur)
    n = r.normal(0, 1, len(t))
    f = f_from * (f_to / f_from) ** (t / max(dur, 1e-6))
    y = sweep_bp(bp(n, lo, hi), f, 3.0)
    rough = 1 + grain * lp(r.normal(0, 1, len(t)), 60, 2) / 0.05
    env = np.sin(np.pi * np.clip(t / dur, 0, 1)) ** 0.7
    return norm(y * np.clip(rough, 0.1, 3) * env)


def friedlander_noise(r, blast_ms: float, dur: float) -> np.ndarray:
    """Muzzle blast: an overpressure pop (positive spike then suction) plus noise under the same envelope."""
    t = tv(dur)
    T = blast_ms / 1000.0
    pulse = (1 - t / T) * np.exp(-1.6 * t / T)
    pulse[t > 10 * T] *= np.exp(-(t[t > 10 * T] - 10 * T) / (3 * T))
    env = np.exp(-t / (T * 6)) + 0.25 * np.exp(-t / (T * 25))
    nz = r.normal(0, 1, len(t)) * env
    return norm(lp(pulse, 2500, 2)) * 0.9 + norm(nz) * 0.8


def thump(f_hi: float, f_lo: float, decay: float) -> np.ndarray:
    t = tv(decay * 6)
    f = f_lo + (f_hi - f_lo) * np.exp(-t / 0.022)
    ph = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(ph) * np.exp(-t / decay) * np.clip(t / 0.0008, 0, 1)


def nwave(width_ms: float) -> np.ndarray:
    """Supersonic crack: a short N-shaped pressure wave (band-limited later)."""
    n = max(4, int(width_ms / 1000 * SR))
    return np.concatenate([np.linspace(1, -1, n), np.zeros(4)])


def tail_ir(r, length: float, darkness: float, slaps) -> np.ndarray:
    """Outdoor tail: diffuse noise decay (highs die first) + discrete slaps (darker with delay)."""
    t = tv(length)
    tau = length / 6.9
    lo = lp(r.normal(0, 1, len(t)), 700 * darkness, 2) * np.exp(-t / tau)
    mid = bp(r.normal(0, 1, len(t)), 700 * darkness, 2600 * darkness, 2) * np.exp(-t / (tau * 0.55))
    hi = bp(r.normal(0, 1, len(t)), 2600 * darkness, 5000, 2) * np.exp(-t / (tau * 0.25))
    ir = norm(lo) + 0.6 * norm(mid) + 0.25 * norm(hi)
    onset = np.clip((t - 0.006) / 0.02, 0, 1)
    ir *= onset
    for ts, g in slaps:
        k = lp(r.normal(0, 1, int(0.012 * SR)) * np.hanning(int(0.012 * SR)), 4000 / (1 + 6 * ts), 2)
        place(ir, norm(k), ts * r.uniform(0.92, 1.08), g * 3.0)
    nt = len(ir) // 4
    ir[-nt:] *= np.cos(0.5 * np.pi * np.linspace(0, 1, nt)) ** 2   # taper: no truncation step at the IR end
    return ir / math.sqrt(float(np.sum(ir ** 2)) + 1e-12)


def conv(x: np.ndarray, ir: np.ndarray) -> np.ndarray:
    n = len(x) + len(ir) - 1
    m = 1 << int(math.ceil(math.log2(n)))
    return np.fft.irfft(np.fft.rfft(x, m) * np.fft.rfft(ir, m), m)[:n]


def edge(x: np.ndarray, fade_in_ms: float = 0.3, end_at: float | None = None, fade_out: float = 0.01) -> np.ndarray:
    """Click-free edges: short fade-in; cosine fade to exact zero ending at end_at (s) or at the file end."""
    x = x.copy()
    ni = max(2, int(fade_in_ms / 1000 * SR))
    x[:ni] *= np.linspace(0, 1, ni) ** 2
    end = len(x) if end_at is None else min(len(x), int(end_at * SR))
    nf = max(2, int(fade_out * SR))
    s = max(0, end - nf)
    x[s:end] *= np.cos(0.5 * np.pi * np.linspace(0, 1, end - s)) ** 2
    x[end:] = 0
    return x


def finish(x: np.ndarray, lp_hz: float = 5200, hp_hz: float = 32) -> np.ndarray:
    x = x - np.mean(x)
    x = lp(x, lp_hz, 4)
    x = hp(x, hp_hz, 2)
    return x


def level(x: np.ndarray, target_mmax: float, ceil_db: float = -1.5) -> np.ndarray:
    """Momentary max (400 ms, BS.1770) to target; peaks over ceil_db soft-clipped (more grit), not scaled down."""
    c = 10 ** (ceil_db / 20)
    pad = lambda y: np.concatenate([y, np.zeros(int(0.4 * SR))])  # noqa: E731
    g = 10 ** ((target_mmax - M.momentary_max(pad(x), SR)) / 20)
    y = x
    for _ in range(10):
        y = lp(c * np.tanh(g * x / c), 5400, 8)   # the clip's new harmonics stay below ~6 kHz
        y *= min(1.0, 10 ** (-1.0 / 20) / max(float(np.max(np.abs(y))), 1e-12))   # filter ringing: hard cap -1 dBFS
        err = target_mmax - M.momentary_max(pad(y), SR)
        if abs(err) < 0.05:
            break
        g *= 10 ** (min(err, 4.0) / 20)
    return y


# ------------------------------------------------------------------------------------------------ shots
# Field meaning (all optional except blast/thump/body):
#   crack: N-wave level (supersonic rifles), crack_ms: its width
#   blast: (ms, level)  muzzle blast pop;  blast2: (delay ms, level) second port blast (muzzle brake / double barrel)
#   thump: (f_hi, f_lo, decay s, level)  pitch-dropping low punch (weight)
#   body: (lo, hi, decay s, level)  band-passed noise body;  res: [(Hz, dB, Q)] gun voice
#   mech: [(t, Hz, level, material)] action clacks;  extra: name of a character layer
#   drive: fuzz;  tail: (length s, level dB re dry, darkness, slaps [(t, g)])
#   cut: s at which the cue is silent (automatics: before the 16-voice reuse);  mmax: target momentary max LUFS
SHOTS = {
    # ---- replaced (B2) -------------------------------------------------------------------------------------
    "audio/px4-shot-0.wav": dict(cls="pistol 9mm, semi 4.8/s", blast=(0.5, 1.0), thump=(185, 70, 0.03, 0.6),
                                 body=(350, 4500, 0.025, 0.8), res=[(1200, 5, 1.2), (2600, 4, 2.0)],
                                 mech=[(0.022, 2500, 0.35, "steel")], drive=3.0,
                                 tail=(1.1, -14, 1.0, [(0.09, 0.3), (0.21, 0.2)]), cut=2.0, mmax=-20.0),
    "audio/magnum-shot-0.wav": dict(cls="revolver .357, 3/s", blast=(1.2, 1.0), thump=(150, 50, 0.06, 1.0),
                                    body=(250, 4000, 0.05, 0.9), res=[(800, 5, 1.0), (1900, 4, 1.5)],
                                    mech=[(0.004, 3100, 0.18, "ring")], drive=4.5,
                                    tail=(1.8, -11, 0.9, [(0.08, 0.4), (0.19, 0.3), (0.37, 0.2)]), cut=3.0, mmax=-14.4),
    "dual-matadors-shot-0.wav": dict(cls="sawn-off shotgun pair, 3.1/s", blast=(1.8, 1.0), blast2=(3.0, 0.6),
                                     thump=(110, 42, 0.09, 1.2), body=(180, 3800, 0.07, 1.0),
                                     res=[(500, 4, 1.0), (1100, 4, 1.2)], drive=6.0,
                                     tail=(1.6, -10, 0.85, [(0.07, 0.4), (0.17, 0.3), (0.33, 0.2)]), cut=3.0, mmax=-18.0),
    "dt11-recoil-0631-shot.wav": dict(cls="over-under shotgun, 5/s", blast=(1.6, 1.0), thump=(100, 40, 0.1, 1.3),
                                      body=(200, 4200, 0.075, 1.0), res=[(620, 4, 1.0), (1350, 4, 1.2)],
                                      mech=[(0.05, 1500, 0.15, "steel")], drive=5.0,
                                      tail=(2.0, -10, 0.85, [(0.075, 0.45), (0.2, 0.3), (0.42, 0.25), (0.7, 0.15)]),
                                      cut=3.2, mmax=-17.9),
    "audio/ump-shot-0.wav": dict(cls="SMG .45, auto 14/s", blast=(0.7, 1.0), thump=(150, 60, 0.035, 0.9),
                                 body=(300, 4000, 0.03, 0.9), res=[(700, 5, 1.0), (1700, 3, 1.5)],
                                 mech=[(0.012, 1900, 0.4, "steel")], drive=4.0,
                                 tail=(0.55, -15, 0.9, [(0.08, 0.3)]), cut=0.9, mmax=-15.5),
    "audio/mp9-shot-0.wav": dict(cls="SMG 9mm, auto 12.5/s", blast=(0.45, 1.0), thump=(190, 80, 0.022, 0.6),
                                 body=(450, 5000, 0.02, 0.9), res=[(1500, 5, 1.5), (3100, 3, 2.0)],
                                 mech=[(0.01, 2800, 0.35, "poly")], drive=3.5,
                                 tail=(0.5, -16, 1.0, [(0.07, 0.25)]), cut=1.0, mmax=-18.0),
    "audio/p90-shot-0.wav": dict(cls="PDW 5.7mm, auto 15/s", crack=0.35, crack_ms=0.25, blast=(0.45, 1.0),
                                 thump=(210, 90, 0.02, 0.55), body=(600, 5200, 0.018, 0.9),
                                 res=[(2000, 5, 1.5), (3600, 3, 2.0)], mech=[(0.009, 3300, 0.3, "poly")], drive=3.0,
                                 tail=(0.45, -17, 1.1, [(0.06, 0.25)]), cut=0.85, mmax=-13.9),
    "audio/mp5-shot-0.wav": dict(cls="SMG 9mm roller, auto 13/s", blast=(0.5, 1.0), thump=(170, 72, 0.026, 0.7),
                                 body=(400, 4600, 0.022, 0.9), res=[(1100, 5, 1.2), (2400, 4, 1.6)],
                                 mech=[(0.011, 2300, 0.4, "steel"), (0.03, 1700, 0.15, "steel")], drive=3.2,
                                 tail=(0.5, -16, 1.0, [(0.075, 0.25)]), cut=0.95, mmax=-16.7),
    "audio/cx4-shot-0.wav": dict(cls="carbine 9mm, 6/s", crack=0.15, blast=(0.6, 1.0), thump=(160, 64, 0.035, 0.8),
                                 body=(350, 4500, 0.03, 0.9), res=[(900, 4, 1.2), (2000, 4, 1.4)],
                                 mech=[(0.016, 2100, 0.35, "poly")], drive=3.5,
                                 tail=(1.0, -13, 0.95, [(0.08, 0.3), (0.2, 0.2)]), cut=2.0, mmax=-19.7),
    "dual-uzis-shot-0.wav": dict(cls="open-bolt 9mm pair, auto 13/s each", blast=(0.45, 1.0),
                                 thump=(175, 70, 0.025, 0.65), body=(420, 4300, 0.02, 0.9),
                                 res=[(800, 4, 1.0), (1900, 5, 1.3)],
                                 mech=[(0.0, 1500, 0.45, "steel"), (0.02, 2600, 0.25, "steel")], drive=4.5,
                                 tail=(0.35, -17, 0.95, [(0.06, 0.2)]), cut=0.55, mmax=-18.7),
    # ---- new 0.2.0 guns --------------------------------------------------------------------------------------
    "audio/drum45-shot-0.wav": dict(cls="BONESAW drum SMG .45, auto 10/s", len=1.4, blast=(0.8, 1.0),
                                    thump=(135, 52, 0.045, 1.1), body=(260, 3800, 0.035, 0.9),
                                    res=[(600, 5, 1.0), (1400, 4, 1.3)],
                                    mech=[(0.014, 1600, 0.4, "steel"), (0.04, 900, 0.25, "drum")], extra="saw",
                                    drive=5.5, tail=(0.6, -14, 0.85, [(0.08, 0.3)]), cut=1.3, mmax=-16.0),
    "audio/vec-shot-0.wav": dict(cls="SKITTER compact SMG, auto 20/s", len=0.75, blast=(0.35, 1.0),
                                 thump=(230, 110, 0.014, 0.45), body=(700, 5200, 0.012, 0.9),
                                 res=[(1800, 6, 2.0), (3300, 4, 2.5)], mech=[(0.006, 3800, 0.3, "poly")],
                                 extra="skitter", drive=3.0, tail=(0.28, -19, 1.1, []), cut=0.7, mmax=-18.5),
    "audio/hand50-shot-0.wav": dict(cls="HEADSTONE .50 pistol, 2.2/s", len=2.4, blast=(1.4, 1.0),
                                    thump=(120, 44, 0.08, 1.3), body=(220, 3600, 0.06, 0.9),
                                    res=[(520, 5, 1.0), (1250, 4, 1.2)], mech=[(0.03, 1800, 0.45, "steel")],
                                    extra="grave", drive=6.0,
                                    tail=(1.5, -11, 0.85, [(0.08, 0.4), (0.2, 0.3), (0.4, 0.2)]), cut=2.4, mmax=-15.0),
    "audio/amr50-shot-0.wav": dict(cls="WRECKER anti-materiel rifle, 1.2/s", len=3.8, crack=1.0, crack_ms=0.6,
                                   blast=(2.2, 1.0), blast2=(2.5, 0.7), thump=(95, 34, 0.14, 1.5),
                                   body=(160, 3200, 0.1, 1.0), res=[(380, 5, 1.0), (900, 4, 1.2)], drive=6.5,
                                   tail=(3.0, -8, 0.8, [(0.1, 0.5), (0.24, 0.4), (0.5, 0.3), (0.9, 0.22), (1.5, 0.15)]),
                                   cut=3.8, mmax=-15.5),
    "audio/hyper2-shot-0.wav": dict(cls="DOUBLETAP burst rifle, 2 rounds 33 ms apart", len=1.1, crack=0.8,
                                    crack_ms=0.3, blast=(0.3, 1.0), thump=(210, 90, 0.007, 0.7),
                                    body=(500, 5200, 0.0055, 0.9), res=[(1300, 5, 1.4), (2800, 4, 2.0)], drive=3.0,
                                    tail=(0.6, -25, 0.8, [(0.09, 0.2)]), cut=1.1, mmax=-18.0),
    "audio/pump12-shot-0.wav": dict(cls="PALLBEARER pump shotgun, 1.6/s", len=2.6, blast=(1.7, 1.0),
                                    thump=(105, 38, 0.11, 1.4), body=(190, 3600, 0.08, 1.0),
                                    res=[(480, 5, 1.0), (1150, 4, 1.2)], extra="toll", drive=5.5,
                                    tail=(2.2, -9.5, 0.8, [(0.09, 0.45), (0.23, 0.35), (0.48, 0.25), (0.85, 0.15)]),
                                    cut=2.6, mmax=-15.0),
    "audio/drum12-shot-0.wav": dict(cls="MOSHPIT drum auto shotgun, 5/s", len=2.2, blast=(1.4, 1.0),
                                    thump=(120, 45, 0.07, 1.2), body=(220, 4000, 0.05, 1.0),
                                    res=[(560, 5, 1.0), (1300, 5, 1.2)], mech=[(0.03, 1700, 0.4, "steel")],
                                    extra="snare", drive=7.0,
                                    tail=(1.0, -12, 0.85, [(0.08, 0.35), (0.2, 0.25)]), cut=2.2, mmax=-16.0),
    "audio/lever-shot-0.wav": dict(cls="HANGMAN lever rifle, 2.5/s", len=2.4, crack=0.6, crack_ms=0.4,
                                   blast=(0.9, 1.0), thump=(150, 55, 0.05, 1.0), body=(280, 4200, 0.045, 0.9),
                                   res=[(750, 4, 1.0), (1800, 4, 1.3)], mech=[(0.006, 230, 0.35, "wood")],
                                   extra="creak", drive=4.5,
                                   tail=(1.8, -11, 0.85, [(0.09, 0.4), (0.22, 0.3), (0.45, 0.2)]), cut=2.4, mmax=-16.5),
}
NEW_SHOTS = [k for k in SHOTS if any(g in k for g in ("drum45", "vec-", "hand50", "amr50", "hyper2", "pump12", "drum12", "lever"))]


def character(kind: str, r, dur: float) -> tuple[np.ndarray, float]:
    """Per-gun identity layers (returned with their level)."""
    t = tv(dur)
    if kind == "saw":       # BONESAW: a short fuzzed sawtooth rasp (bone saw), 95 Hz falling
        f = 95 * (1 + 0.25 * np.exp(-t / 0.02))
        ph = np.cumsum(f) / SR
        saw = 2 * (ph % 1.0) - 1
        y = fuzz(saw * np.exp(-t / 0.045), 4.0)
        return lp(y, 2600, 2), 0.45
    if kind == "skitter":   # SKITTER: two tiny ticks after the shot, like claws (bolt chatter)
        y = np.zeros(len(t))
        place(y, click(r, 3100, 0.02, POLY), 0.013, 1.0)
        place(y, click(r, 2600, 0.02, POLY), 0.024, 0.7)
        return y, 0.25
    if kind == "grave":     # HEADSTONE: a low cracked stone/bell knell under the boom
        modes = [(1.0, 1.0, 0.35), (2.32, 0.6, 0.22), (2.97, 0.45, 0.18), (4.13, 0.25, 0.12)]
        return modal(r, 176, modes, dur), 0.22
    if kind == "toll":      # PALLBEARER: a distant funeral toll in the tail (low, inharmonic, dark)
        y = np.zeros(len(t))
        modes = [(1.0, 1.0, 0.9), (2.0, 0.35, 0.6), (2.4, 0.5, 0.5), (3.0, 0.25, 0.4), (4.07, 0.15, 0.3)]
        place(y, lp(modal(r, 98, modes, dur), 1800, 2), 0.06, 1.0)
        return y, 0.16
    if kind == "snare":     # MOSHPIT: a punk snare crack on every shot
        tt = tv(0.2)
        body = (np.sin(2 * np.pi * 200 * tt) + 0.45 * np.sin(2 * np.pi * 336 * tt)) * np.exp(-tt / 0.04)
        wires = norm(bp(r.normal(0, 1, len(tt)), 1400, 5000)) * np.exp(-tt / 0.07)
        y = np.zeros(len(t))
        place(y, np.tanh(2.0 * (0.75 * body + 0.85 * wires)), 0.004, 1.0)
        return y, 0.38
    if kind == "creak":     # HANGMAN: a short rope/wood creak in the tail
        y = np.zeros(len(t))
        tt = tv(0.22)
        f = 310 * (1 + 0.12 * np.sin(2 * np.pi * 7 * tt))
        ph = np.cumsum(f) / SR
        pulses = (np.sin(2 * np.pi * ph) > 0.92).astype(float)
        cr = bp(pulses * np.hanning(len(tt)), 300, 2400, 2)
        place(y, norm(cr), 0.17, 1.0)
        return y, 0.1
    if kind == "drum":
        return np.zeros(len(t)), 0.0
    raise KeyError(kind)


def gunshot(name: str, P: dict) -> np.ndarray:
    r = rng(name)
    dry_len = 1.0
    n = int(dry_len * SR)
    hit = np.zeros(n)      # blast + body + crack: fuzzed (grit)
    low = np.zeros(n)      # thump: lightly saturated so it keeps its shape (weight without square-wave buzz)
    top = np.zeros(n)      # transient pop + mechanics: added after the fuzz so the attack stays sharp
    if P.get("crack"):
        c = np.concatenate([nwave(P.get("crack_ms", 0.4)), np.zeros(int(0.004 * SR))])
        burst = bp(r.normal(0, 1, int(0.004 * SR)), 1800, 5200) * np.exp(-tv(0.004) / 0.0008)
        place(top, norm(lp(c, 5200, 2)), 0.0, 0.7 * P["crack"])
        place(hit, norm(burst), 0.0, 0.4 * P["crack"])
    ms, bl = P["blast"]
    blast = bp(friedlander_noise(r, ms, 0.25), 120, 5200, 2)
    t0 = 0.0005 if P.get("crack") else 0.0
    place(hit, norm(blast), t0, bl)
    T = ms / 1000
    tp = tv(0.03)
    pop = (1 - tp / T) * np.exp(-1.6 * tp / T)
    place(top, norm(lp(pop, 3200, 2)), t0, 0.55 * bl)
    if P.get("blast2"):
        d, g = P["blast2"]
        place(hit, norm(bp(friedlander_noise(r, ms * 0.8, 0.2), 150, 4800)), t0 + d / 1000, g)
        place(top, norm(lp(pop, 3200, 2)), t0 + d / 1000, 0.4 * g)
    fh, fl, dec, ta = P["thump"]
    place(low, thump(fh, fl, dec), 0.0, 1.0)
    lo, hi, bd, bl2 = P["body"]
    tb = tv(min(bd * 7, dry_len))
    body = bp(r.normal(0, 1, len(tb)), lo, hi, 2) * (np.exp(-tb / bd) * np.clip(tb / 0.0006, 0, 1))
    for f, g, q in P.get("res", []):
        body = peq(body, f, g, q)
    place(hit, norm(body), 0.0003, bl2)
    for (tm, f, g, mat) in P.get("mech", []):
        modes = {"steel": STEEL, "poly": POLY, "wood": WOOD, "ring": [(1.0, 1, 0.12), (2.7, 0.4, 0.08)],
                 "drum": [(1.0, 1, 0.03), (1.5, 0.7, 0.02), (2.2, 0.4, 0.015)]}[mat]
        place(top, norm(click(r, f, 0.12, modes, 0.45 if mat in ("steel", "poly") else 1.0)), tm, 0.6 * g)
    if P.get("extra"):
        ch, g = character(P["extra"], r, dry_len)
        if g > 0:
            place(top if P["extra"] in ("skitter", "grave", "toll", "creak") else hit, norm(ch), 0.0, g)
    # punk grit on the hit; the thump only gently saturated; mid growl the Quest speakers carry
    pk = max(np.max(np.abs(hit)), 1e-12)
    x = fuzz(hit / pk, P["drive"]) + ta * np.tanh(1.4 * low) / math.tanh(1.4) + top
    x = peq(x, 700, 2.5, 1.0)
    x[-int(0.1 * SR):] *= np.cos(0.5 * np.pi * np.linspace(0, 1, int(0.1 * SR))) ** 2
    # outdoor tail
    tl, tdb, dark, slaps = P["tail"]
    ir = tail_ir(r, tl, dark, slaps)
    wet = conv(x, ir)
    n_total = P["frames"]
    out = np.zeros(n_total)
    place(out, x, 0.0)
    wet = wet / max(np.sqrt(np.mean(wet[: int(0.3 * SR)] ** 2)), 1e-12) * np.sqrt(np.mean(x[: int(0.05 * SR)] ** 2))
    place(out, wet * 10 ** (tdb / 20), 0.0)
    out = finish(out, 5200)
    out = edge(out, 0.3, end_at=min(P["cut"], n_total / SR), fade_out=min(0.35, P["cut"] * 0.3))
    return out


# ------------------------------------------------------------------------------------------------ mechanics
# weight 0 (light polymer) .. 1 (heavy steel);  f = base click pitch
GUNMECH = {
    "generic": dict(w=0.5, f=1900), "awp": dict(w=0.85, f=1500), "m1014": dict(w=0.7, f=1650), "m60": dict(w=1.0, f=1250),
    "s85": dict(w=0.8, f=1550), "dt11": dict(w=0.75, f=1400), "spr": dict(w=0.6, f=1800), "matadors": dict(w=0.65, f=1600),
    "akm": dict(w=0.7, f=1700), "cx4": dict(w=0.4, f=2200), "fal": dict(w=0.75, f=1600), "uzis": dict(w=0.45, f=2000),
    "pump12": dict(w=0.85, f=1350), "lever": dict(w=0.7, f=1500),
}


def mech_cue(kind: str, gun: str, take: int, dur: float, name: str) -> np.ndarray:
    r = rng(name)
    mclick = lambda *a, **k: click(*a, strike_lvl=0.9, **k)  # noqa: E731
    g = GUNMECH[gun]
    w, f0 = g["w"], g["f"] * (1 + 0.04 * take)
    ds = 0.8 + 0.7 * w
    out = np.zeros(int(round(dur * SR)))
    if kind == "dry":           # sear click + hammer/striker fall on an empty chamber
        place(out, norm(mclick(r, f0 * 1.25, 0.05, MSTEEL, 0.5)), 0.004, 0.5)
        place(out, norm(mclick(r, f0 * (0.95 + 0.1 * take), 0.09, MSTEEL, ds)), 0.022 + 0.006 * take, 1.0)
        place(out, norm(thump(260, 120, 0.012)), 0.022 + 0.006 * take, 0.35 * w)
    elif kind == "bolt":        # charge: unlock click, spring rasp back, slam home (heavy guns ring longer)
        place(out, norm(mclick(r, f0 * 1.1, 0.05, MSTEEL, 0.6)), 0.01, 0.45)
        t_slam = min(0.24 + 0.1 * w + 0.02 * take, dur - 0.11)   # short files (fal 0.3 s): compress, keep the slam
        place(out, scrape(r, min(0.13 + 0.05 * w, t_slam - 0.08), 600, 4200, 1300, 2800), 0.03, 0.4)
        place(out, norm(mclick(r, f0 * 0.85, 0.25, MSTEEL, ds * 1.6)), t_slam, 1.0)
        place(out, norm(thump(200, 80, 0.02 + 0.02 * w)), t_slam, 0.6 * w)
        place(out, scrape(r, 0.06, 900, 3500, 2600, 1500), t_slam - 0.05, 0.3)
    elif kind == "mag_eject":   # release button, magazine slides out, hand catches it
        place(out, norm(mclick(r, f0 * 1.4, 0.04, MPOLY)), 0.01, 0.4)
        place(out, scrape(r, 0.16, 400, 3200, 1800, 900), 0.04, 0.55)
        place(out, norm(mclick(r, f0 * 0.7, 0.12, MPOLY, 1.5)), 0.2 + 0.03 * take, 0.6)
        place(out, norm(lp(r.normal(0, 1, int(0.06 * SR)), 900, 2) * np.exp(-tv(0.06) / 0.015)), 0.21, 0.4)
    elif kind == "mag_insert":  # slide in, latch clack, small rattle settle
        place(out, scrape(r, 0.12, 500, 3600, 900, 2000), 0.02, 0.45)
        t_l = 0.15 + 0.02 * take
        place(out, norm(mclick(r, f0 * 0.95, 0.2, MSTEEL, ds)), t_l, 1.0)
        place(out, norm(thump(180, 90, 0.018)), t_l, 0.45 * w + 0.2)
        place(out, norm(mclick(r, f0 * 1.6, 0.05, MPOLY)), t_l + 0.045, 0.25)
    elif kind == "pouch":       # webbing rustle + velcro rip + magazine rattle
        t = tv(0.32)
        rustle = bp(r.normal(0, 1, len(t)), 500, 3200) * np.clip(lp(r.normal(0, 1, len(t)), 30, 2) * 12 + 0.6, 0, 2)
        place(out, norm(rustle * np.sin(np.pi * t / 0.32)), 0.02, 0.4)
        n_rip = int(0.11 * SR)
        rip = bp(r.normal(0, 1, n_rip), 900, 4200) * (r.random(n_rip) < 0.04) * 1.0
        rip = lp(rip, 3800, 2) * np.hanning(n_rip)
        place(out, norm(rip), 0.08, 0.55)
        for k in range(3):
            place(out, norm(mclick(r, f0 * (1.2 + 0.2 * k), 0.04, MPOLY)), 0.3 + 0.045 * k + r.uniform(0, 0.01), 0.35 - 0.08 * k)
    elif kind == "open":        # cover / action unlatch and swing open
        place(out, norm(mclick(r, f0 * 1.15, 0.05, MSTEEL, 0.6)), 0.01, 0.6)
        place(out, scrape(r, 0.18, 300, 2400, 700, 400, 0.9), 0.05, 0.35)
        place(out, norm(mclick(r, f0 * 0.6, 0.2, MSTEEL, ds)), 0.24, 0.7)
    elif kind == "close":       # cover / action slammed shut
        place(out, scrape(r, 0.08, 400, 2800, 500, 900), 0.02, 0.3)
        place(out, norm(mclick(r, f0 * 0.8, 0.25, MSTEEL, ds * 1.5)), 0.1, 1.0)
        place(out, norm(thump(170, 70, 0.03)), 0.1, 0.7 * w)
    elif kind == "insert":      # shell pushed into a chamber / tube
        place(out, scrape(r, 0.07, 500, 3000, 800, 1400), 0.02, 0.4)
        place(out, norm(mclick(r, f0 * 0.75, 0.12, MPOLY, 1.3)), 0.09, 0.8)
        place(out, norm(mclick(r, f0 * 1.3, 0.06, MSTEEL, 0.6)), 0.105, 0.35)
    elif kind == "pump":        # PALLBEARER fore-end: chk (back, ejection) ... chk (forward, lock)
        place(out, norm(mclick(r, f0 * 1.05, 0.1, MSTEEL, 0.8)), 0.01, 0.75)
        place(out, scrape(r, 0.1, 400, 2800, 1100, 700, 0.8), 0.02, 0.45)
        place(out, norm(mclick(r, 720, 0.18, [(1.0, 1, 0.012), (1.9, 0.5, 0.008), (2.7, 0.3, 0.005)])), 0.07, 0.25)  # hull
        place(out, scrape(r, 0.09, 400, 2800, 700, 1200, 0.8), 0.17, 0.4)
        place(out, norm(mclick(r, f0 * 0.8, 0.25, MSTEEL, ds * 1.5)), 0.27, 1.0)
        place(out, norm(thump(180, 75, 0.03)), 0.27, 0.55)
    elif kind == "levercycle":  # HANGMAN: lever down (unlock, case flick), lever up (lock), wooden knock
        place(out, norm(mclick(r, f0 * 1.1, 0.08, MSTEEL, 0.7)), 0.01, 0.7)
        place(out, scrape(r, 0.08, 500, 3200, 1300, 800), 0.02, 0.4)
        place(out, norm(mclick(r, 2300, 0.06, [(1.0, 1, 0.008), (2.3, 0.4, 0.005)])), 0.1, 0.25)   # case flick
        place(out, scrape(r, 0.07, 500, 3200, 800, 1300), 0.16, 0.4)
        place(out, norm(mclick(r, f0 * 0.85, 0.2, MSTEEL, ds * 1.3)), 0.24, 1.0)
        place(out, norm(mclick(r, 240, 0.08, WOOD)), 0.245, 0.45)
    else:
        raise KeyError(kind)
    x = fuzz(norm(out), 0.8, 0.05)   # a touch of grit
    x = finish(x, 5000, 60)
    return edge(x, 0.3, None, 0.02)


# file -> (kind, gun, take); target M-max = old file's (from the inventory scan), new files listed with targets
MECH = {
    "audio/generic-bolt-0.wav": ("bolt", "generic", 0), "awp-source-bolt-0.wav": ("bolt", "awp", 0),
    "dt11-close-0.wav": ("close", "dt11", 0), "m1014-audio-bolt-0.wav": ("bolt", "m1014", 0),
    "m60-source-bolt-0.wav": ("bolt", "m60", 0), "m60-source-close-0.wav": ("close", "m60", 0),
    "s85-audio-bolt-0.wav": ("bolt", "s85", 0),
    "audio/generic-dry-0.wav": ("dry", "generic", 0), "audio/generic-dry-1.wav": ("dry", "generic", 1),
    "awp-source-dry-0.wav": ("dry", "awp", 0), "awp-source-dry-1.wav": ("dry", "awp", 1),
    "m1014-audio-dry-0.wav": ("dry", "m1014", 0), "m1014-audio-dry-1.wav": ("dry", "m1014", 1),
    "m60-source-dry-0.wav": ("dry", "m60", 0), "m60-source-dry-1.wav": ("dry", "m60", 1),
    "audio/generic-mag_eject-0.wav": ("mag_eject", "generic", 0), "audio/spr-mag_eject-0.wav": ("mag_eject", "spr", 0),
    "awp-source-mag_eject-0.wav": ("mag_eject", "awp", 0), "dt11-open-0.wav": ("open", "dt11", 0),
    "m1014-audio-mag_eject-0.wav": ("mag_eject", "m1014", 0), "m60-source-mag_eject-0.wav": ("mag_eject", "m60", 0),
    "m60-source-open-0.wav": ("open", "m60", 0),
    "audio/generic-mag_insert-0.wav": ("mag_insert", "generic", 0), "awp-source-mag_insert-0.wav": ("mag_insert", "awp", 0),
    "dt11-insert-0.wav": ("insert", "dt11", 0), "dual-matadors-mag_insert-0.wav": ("insert", "matadors", 0),
    "m1014-audio-mag_insert-0.wav": ("insert", "m1014", 0), "m60-source-mag_insert-0.wav": ("mag_insert", "m60", 0),
    "s85-audio-mag_insert-0.wav": ("mag_insert", "s85", 0),
    "audio/generic-pouch-0.wav": ("pouch", "generic", 0), "awp-source-pouch-0.wav": ("pouch", "awp", 0),
    "m1014-audio-pouch-0.wav": ("pouch", "m1014", 0), "m60-source-pouch-0.wav": ("pouch", "m60", 0),
    "s85-audio-pouch-0.wav": ("pouch", "s85", 0),
    "audio/akm-bolt-0.wav": ("bolt", "akm", 0), "audio/akm-bolt-1.wav": ("bolt", "akm", 1),
    "audio/akm-mag_insert-0.wav": ("mag_insert", "akm", 0), "audio/akm-mag_insert-1.wav": ("mag_insert", "akm", 1),
    "audio/spr-bolt-0.wav": ("bolt", "spr", 0), "audio/spr-mag_insert-0.wav": ("mag_insert", "spr", 0),
    "audio/cx4-bolt-0.wav": ("bolt", "cx4", 0), "audio/cx4-mag_insert-0.wav": ("mag_insert", "cx4", 0),
    "fal-audio-bolt-0.wav": ("bolt", "fal", 0), "fal-audio-mag_insert-0.wav": ("mag_insert", "fal", 0),
    "dual-uzis-mag_insert-0.wav": ("mag_insert", "uzis", 0), "dual-uzis-mag_insert-1.wav": ("mag_insert", "uzis", 1),
}
NEW_MECH = {"audio/pump12-bolt-0.wav": ("pump", "pump12", 0, 0.55, -21.0),
            "audio/lever-bolt-0.wav": ("levercycle", "lever", 0, 0.45, -22.0)}


# ------------------------------------------------------------------------------------------------ melee
def whoosh(r, dur: float, f_from: float, f_to: float, peak_at: float, q: float, weight: float) -> np.ndarray:
    t = tv(dur)
    a = np.clip(t / (dur * peak_at), 0, 1) ** 2
    d = np.exp(-np.maximum(t - dur * peak_at, 0) / (dur * (1 - peak_at) * 0.35))
    env = a * d
    f = f_from + (f_to - f_from) * np.sin(0.5 * np.pi * np.clip(t / dur, 0, 1))
    n = r.normal(0, 1, len(t))
    y = sweep_bp(n, f, q) * env
    if weight > 0:  # heavy blades push air: a low rumble component
        y = norm(y) + weight * norm(lp(n, 260, 2) * env)
    return norm(y)


def blade_ring(r, f0: float, dur: float, scrape_s: float = 0.0, decay: float = 0.3) -> np.ndarray:
    y = modal(r, f0, [(a, b, c * decay) for a, b, c in BLADE], dur, 0.004, strike_lvl=0.6, fmax=4800)
    if scrape_s > 0:
        s = scrape(r, scrape_s, 1500, 5000, 2200, 4200)
        y = norm(y)
        place(y, s, 0.0, 0.5)
    return norm(y)


def melee_cue(key: str, name: str, frames: int) -> np.ndarray:
    r = rng(name)
    dur = frames / SR
    out = np.zeros(frames)
    if key == "knife-swing":
        place(out, whoosh(r, dur, 700, 2600, 0.25, 2.5, 0.0), 0.0, 1.0)
    elif key == "blade-swing":
        place(out, whoosh(r, dur, 450, 1900, 0.28, 2.0, 0.5), 0.0, 1.0)
    elif key == "swish-light":
        place(out, whoosh(r, dur, 800, 2800, 0.4, 2.8, 0.0), 0.0, 1.0)
    elif key == "swish-heavy":
        place(out, whoosh(r, dur, 380, 1600, 0.5, 1.8, 0.7), 0.0, 1.0)
    elif key == "R26SwordWhoosh":
        place(out, whoosh(r, dur, 600, 2200, 0.45, 2.2, 0.35), 0.0, 1.0)
    elif key == "katana-raise":   # draw/raise: blade scrape into a ringing steel "shing", tamed below 5 kHz
        place(out, scrape(r, 0.12, 1200, 4800, 1600, 3600), 0.0, 0.6)
        place(out, blade_ring(r, 430, dur - 0.08, decay=0.3), 0.08, 1.0)
        place(out, norm(thump(220, 110, 0.03)), 0.08, 0.3)
    elif key == "katana-shield":  # shield hum: eerie low drone, slow beating fifth + tritone shimmer
        t = tv(dur)
        drone = (np.sin(2 * np.pi * 55 * t) + 0.6 * np.sin(2 * np.pi * 82.6 * t + 1) + 0.5 * np.sin(2 * np.pi * 110.4 * t)
                 + 0.25 * np.sin(2 * np.pi * 155.6 * t + 2))
        drone *= 1 + 0.25 * np.sin(2 * np.pi * 0.37 * t)
        sh = bp(r.normal(0, 1, len(t)), 600, 2200) * (0.5 + 0.5 * np.sin(2 * np.pi * 3.1 * t) ** 2)
        y = fuzz(norm(drone), 2.2, 0.1) + 0.18 * norm(sh)
        y = peq(y, 330, 4, 1.0)
        y[: int(0.03 * SR)] *= np.linspace(0, 1, int(0.03 * SR))
        place(out, norm(y), 0.0, 1.0)
        out = edge(out, 30, None, 0.4)
    elif key == "clash":          # two blades meet: hard strike + two detuned inharmonic rings
        place(out, norm(r.normal(0, 1, int(0.01 * SR)) * np.exp(-tv(0.01) / 0.002)), 0.0, 0.6)
        place(out, blade_ring(r, 610, dur, decay=0.25), 0.0, 1.0)
        place(out, blade_ring(r, 655, dur, decay=0.2), 0.002, 0.8)
        place(out, norm(thump(240, 120, 0.04)), 0.0, 0.35)
    elif key == "parry":          # deflect: quick bright ring + short swish away
        place(out, blade_ring(r, 760, dur, 0.05, decay=0.12), 0.0, 1.0)
        place(out, whoosh(r, 0.18, 1800, 700, 0.3, 2.5, 0.0), 0.04, 0.45)
    elif key == "flesh-hit":      # dull meaty thud + wet low-passed squelch
        place(out, norm(thump(140, 55, 0.05)), 0.0, 1.0)
        t = tv(0.2)
        sq = sweep_bp(r.normal(0, 1, len(t)), 1400 * np.exp(-t / 0.05) + 250, 3.0) * np.exp(-t / 0.05)
        place(out, norm(sq), 0.004, 0.55)
    elif key == "block":          # blade stopped by a guard: dull steel thunk, short
        place(out, norm(click(r, 340, 0.25, STEEL, 1.0)), 0.0, 1.0)
        place(out, norm(thump(190, 80, 0.04)), 0.0, 0.6)
    else:
        raise KeyError(key)
    x = fuzz(norm(out), 1.4, 0.08)
    x = finish(x, 5000 if key != "katana-shield" else 3500, 60 if key != "katana-shield" else 40)
    if key != "katana-shield":
        x = edge(x, 0.3, None, 0.02)
    return x


MELEE = {"knife-swing.wav": "knife-swing", "blade-swing.wav": "blade-swing", "katana-raise.wav": "katana-raise",
         "katana-shield.wav": "katana-shield"}
EXP_MELEE = ["swish-light", "swish-heavy", "R26SwordWhoosh", "clash", "parry", "flesh-hit", "block"]


# ------------------------------------------------------------------------------------------------ grenades / wand
def grenade_cue(key: str, name: str, frames: int) -> np.ndarray:
    r = rng(name)
    dur = frames / SR
    out = np.zeros(frames)
    if key == "grenade_throw":     # arm whoosh + spoon flicks off with a small spring ping
        place(out, whoosh(r, 0.24, 350, 1500, 0.5, 2.0, 0.4), 0.05, 1.0)
        place(out, norm(click(r, 1900, 0.12, [(1.0, 1, 0.04), (2.4, 0.5, 0.025)], fmax=4800)), 0.11, 0.5)
        out = fuzz(norm(out), 1.2, 0.05)
    elif key == "frag_blast":      # punk frag: sub kick + fuzzed blast noise + bass stab + debris + rumble tail
        t = tv(dur)
        sub = thump(120, 34, 0.22)
        place(out, norm(sub), 0.0, 1.0)
        nz = r.normal(0, 1, len(t)) * (np.exp(-t / 0.05) + 0.3 * np.exp(-t / 0.35))
        place(out, norm(fuzz(norm(bp(nz, 90, 4500, 2)), 5.0)), 0.0, 0.85)
        f = 55 * (1 + 0.08 * np.exp(-t / 0.015))
        ph = np.cumsum(f) / SR
        stab = (0.6 * (2 * (ph % 1) - 1) + 0.8 * np.sin(2 * np.pi * ph)) * np.exp(-t / 0.18)
        place(out, norm(lp(fuzz(stab, 7.0), 2200, 3)), 0.002, 0.5)
        deb = np.zeros(len(t))
        for _ in range(55):
            tm = 0.08 + r.exponential(0.35)
            if tm < dur - 0.1:
                place(deb, norm(click(r, r.uniform(700, 2600), 0.05, [(1, 1, 0.01), (2.3, 0.5, 0.007)])), tm,
                      r.uniform(0.2, 1.0) * math.exp(-tm / 0.45))
        place(out, norm(deb), 0.0, 0.28)
        rum = lp(r.normal(0, 1, len(t)), 180, 2) * np.exp(-t / 0.45) * np.clip(t / 0.05, 0, 1)
        place(out, norm(rum), 0.0, 0.5)
        ir = tail_ir(r, 2.4, 0.8, [(0.12, 0.4), (0.3, 0.3), (0.65, 0.2)])
        wet = conv(out, ir)[:frames]
        out = out + 0.22 * wet * (np.max(np.abs(out)) / max(np.max(np.abs(wet)), 1e-9))
    elif key == "zone_bloom":      # zone grenade opens: reverse swell into a gas "fwoomp" + eerie tritone haze
        t = tv(dur)
        place(out, norm(thump(140, 45, 0.18)), 0.0, 1.0)
        gas = bp(r.normal(0, 1, len(t)), 250, 3000) * (np.exp(-t / 0.12) + 0.35 * np.exp(-t / 0.5)) * np.clip(t / 0.004, 0, 1)
        place(out, norm(fuzz(norm(gas), 2.5)), 0.0, 0.7)
        sw = whoosh(r, 0.6, 1800, 300, 0.15, 1.6, 0.4)   # the cloud rolls outward, falling
        place(out, sw, 0.02, 0.45)
        haze = np.sin(2 * np.pi * 146.8 * t) + 0.7 * np.sin(2 * np.pi * 207.7 * t + 1) + 0.4 * np.sin(2 * np.pi * 293.7 * t)
        haze *= np.clip(t / 0.25, 0, 1) * np.exp(-t / 0.55) * (1 + 0.3 * np.sin(2 * np.pi * 5 * t))
        place(out, norm(fuzz(haze, 2.0)), 0.0, 0.35)
    elif key == "zone_arm":        # lands and arms: clack, then a rising pulsed whine that locks with a click
        t = tv(dur)
        place(out, norm(click(r, 1500, 0.2, STEEL)), 0.0, 0.8)
        f = 180 * 2 ** (2.2 * np.clip(t / (dur * 0.9), 0, 1))
        ph = np.cumsum(f) / SR
        wh = np.sin(2 * np.pi * ph) + 0.5 * np.sin(4 * np.pi * ph) + 0.25 * np.sin(6 * np.pi * ph)
        rate = 4 + 10 * np.clip(t / dur, 0, 1) ** 1.5
        puls = 0.55 + 0.45 * np.sign(np.sin(2 * np.pi * np.cumsum(rate) / SR))
        puls = lp(puls, 120, 1)
        env = np.clip((t - 0.05) / 0.2, 0, 1) * np.clip((dur - 0.05 - t) / 0.08, 0, 1)
        place(out, norm(fuzz(wh * puls * env, 2.5)), 0.0, 0.8)
        place(out, norm(click(r, 1900, 0.1, STEEL)), dur * 0.93, 0.6)
    elif key == "shield-pulse":    # shield grenade pulse: deep "thoom" + chorused filtered swell
        t = tv(dur)
        place(out, norm(thump(160, 48, 0.16)), 0.0, 1.0)
        pad = (np.sin(2 * np.pi * 98 * t) + np.sin(2 * np.pi * 98.9 * t) + 0.6 * np.sin(2 * np.pi * 147 * t))
        pad *= np.exp(-t / 0.25) * np.clip(t / 0.03, 0, 1)
        place(out, norm(fuzz(pad, 1.8)), 0.0, 0.5)
        sw = sweep_bp(r.normal(0, 1, len(t)), 2400 * np.exp(-t / 0.15) + 300, 4.0) * np.exp(-t / 0.2)
        place(out, norm(sw), 0.0, 0.3)
    elif key == "wand-cast":       # spooky zap: falling FM shriek kept under 4.5 kHz, crackle, low whomp
        t = tv(dur)
        fc = 1800 * np.exp(-t / 0.12) + 280
        mod = np.sin(2 * np.pi * np.cumsum(fc * 0.51) / SR) * 2.5
        zap = np.sin(2 * np.pi * np.cumsum(fc) / SR + mod) * np.exp(-t / 0.13) * np.clip(t / 0.003, 0, 1)
        place(out, norm(lp(zap, 4500, 3)), 0.0, 0.8)
        cr = (r.random(len(t)) < 0.01) * r.normal(0, 1, len(t)) * np.exp(-t / 0.08)
        place(out, norm(bp(cr, 800, 4500)), 0.0, 0.35)
        place(out, norm(thump(170, 60, 0.05)), 0.0, 0.6)
        out = fuzz(norm(out), 2.0, 0.1)
    else:
        raise KeyError(key)
    x = finish(norm(out), 5200, 30)
    return edge(x, 0.3, None, min(0.6, 0.15 * dur))


GRENADES = {"Explosives/grenade_throw-0.wav": "grenade_throw", "Explosives/frag_blast-0.wav": "frag_blast",
            "Explosives/zone_bloom-0.wav": "zone_bloom", "Explosives/zone_arm-0.wav": "zone_arm",
            "Explosives/shield-pulse.wav": "shield-pulse", "HandsWeapons/audio/wand-cast.wav": "wand-cast"}


# ------------------------------------------------------------------------------------------------ io
def read_info(path: Path) -> tuple[int, int, int, float]:
    with wave.open(str(path)) as w:
        n, sr, ch = w.getnframes(), w.getframerate(), w.getnchannels()
        x = np.frombuffer(w.readframes(n), "<i2").astype(float).reshape(-1, ch).mean(1) / 32768
    return n, sr, ch, M.momentary_max(np.concatenate([x, np.zeros(int(0.4 * sr))]), sr)


def write_wav(path: Path, x: np.ndarray, sr: int, new_meta_key: str | None = None) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    pcm = np.round(np.clip(x, -1, 1) * 32767).astype("<i2")
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(pcm.tobytes())
    meta = Path(str(path) + ".meta")
    if new_meta_key and not meta.exists():
        guid = hashlib.md5(("speed:v020gun:" + new_meta_key).encode()).hexdigest()
        meta.write_text(f"fileFormatVersion: 2\nguid: {guid}\n")


def render_at(sr: int, fn, *a):
    """Render a recipe at sample rate sr (recipes read the module SR)."""
    global SR
    old = SR
    SR = sr
    try:
        return fn(*a)
    finally:
        SR = old


def jobs(only: set[str]):
    """Yield (group, rel path under PlayableR23, renderer()->x, sr, frames, target_mmax, note, new, seed key)."""
    base = json.load(open(HERE / "build_v020_gun_audio_targets.json"))  # old frames/sr/M-max, frozen from the first scan
    def old(rel):
        b = base[rel]
        return b["frames"], b["sr"], b["mmax"]
    if "shots" in only:
        for rel, P in SHOTS.items():
            if rel in NEW_SHOTS:
                continue
            fr, sr, _ = old("HandsWeapons/" + rel)
            P2 = dict(P, frames=fr)
            yield ("shots", "HandsWeapons/" + rel, (lambda P2=P2, rel=rel: gunshot(rel, P2)), sr, fr, P["mmax"], P["cls"], False, rel)
    if "mech" in only:
        for rel, (kind, gun, take) in MECH.items():
            fr, sr, mm = old("HandsWeapons/" + rel)
            yield ("mech", "HandsWeapons/" + rel,
                   (lambda kind=kind, gun=gun, take=take, fr=fr, sr=sr, rel=rel: mech_cue(kind, gun, take, fr / sr, rel)),
                   sr, fr, mm, f"{kind}, {gun}" + (f", take {take}" if take else ""), False, rel)
    if "melee" in only:
        for rel, key in MELEE.items():
            fr, sr, mm = old("HandsWeapons/" + rel)
            yield ("melee", "HandsWeapons/" + rel, (lambda key=key, rel=rel, fr=fr: melee_cue(key, rel, fr)), sr, fr, mm, key, False, rel)
        for key in EXP_MELEE:
            rel = f"Expansion/Audio/melee/{key}.wav"
            fr, sr, mm = old(rel)
            yield ("melee", rel, (lambda key=key, rel=rel, fr=fr: melee_cue(key, rel, fr)), sr, fr, mm, key, False, rel)
    if "grenades" in only:
        for rel, key in GRENADES.items():
            fr, sr, mm = old(rel)
            yield ("grenades", rel, (lambda key=key, rel=rel, fr=fr: grenade_cue(key, rel, fr)), sr, fr, mm, key, False, rel)
    if "new" in only:
        for rel in NEW_SHOTS:
            P = SHOTS[rel]
            fr = int(round(P["len"] * 48000))
            P2 = dict(P, frames=fr)
            yield ("new", "HandsWeapons/" + rel, (lambda P2=P2, rel=rel: gunshot(rel, P2)), 48000, fr, P["mmax"], P["cls"], True, rel)
        for rel, (kind, gun, take, dur, mm) in NEW_MECH.items():
            fr = int(round(dur * 48000))
            yield ("new", "HandsWeapons/" + rel,
                   (lambda kind=kind, gun=gun, take=take, dur=dur, rel=rel: mech_cue(kind, gun, take, dur, rel)),
                   48000, fr, mm, f"{kind}, {gun}", True, rel)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", default="shots,mech,melee,grenades,new")
    ap.add_argument("--out", default=None)
    ap.add_argument("--match", default=None, help="substring filter on the relative path")
    ap.add_argument("--list", action="store_true")
    a = ap.parse_args()
    only = set(a.only.split(","))
    out_root = Path(a.out) if a.out else SA
    report_path = HERE / "build_v020_gun_audio_report.json"
    report = json.loads(report_path.read_text()) if report_path.exists() and not a.out else {}
    for group, rel, fn, sr, frames, target, note, new, key in jobs(only):
        if a.match and a.match not in rel:
            continue
        if a.list:
            print(group, rel, sr, frames, target, note)
            continue
        x = render_at(sr, fn)
        assert len(x) == frames, (rel, len(x), frames)
        x = render_at(sr, level, x, target)
        x = render_at(sr, edge, x, 0.3, None, 0.002)   # guarantee exact-zero ends after the soft clip
        write_wav(out_root / rel, x, sr, rel if (new and not a.out) else None)
        pad = np.concatenate([x, np.zeros(int(0.4 * sr))])
        spec = np.abs(np.fft.rfft(x)) ** 2
        f = np.fft.rfftfreq(len(x), 1 / sr)
        row = dict(group=group, note=note, sr=sr, frames=frames, seconds=round(frames / sr, 3), seed_key=key, seed=seed_of(key),
                   target_mmax=target, mmax=round(M.momentary_max(pad, sr), 2), lufs_i=round(M.integrated_lufs(pad, sr), 2),
                   peak_dbfs=round(M.peak_dbfs(x), 2), above_6k_pct=round(100 * spec[f > 6000].sum() / spec.sum(), 3),
                   sha256=hashlib.sha256((out_root / rel).read_bytes()).hexdigest(), new=new)
        report[rel] = row
        print(f"  {rel:48s} {row['seconds']:6.3f}s {sr}Hz peak {row['peak_dbfs']:6.2f} M {row['mmax']:6.1f} "
              f"(t {target:6.1f}) I {row['lufs_i']:6.1f} >6k {row['above_6k_pct']:.3f}%  {note}")
    if not a.list and not a.out:
        report_path.write_text(json.dumps(report, indent=1, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
