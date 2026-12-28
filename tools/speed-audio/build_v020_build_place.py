#!/usr/bin/env python3
"""Warp Speed 0.2.0 (author playtest b3, item 13): punchier build-placement sound.

The author: "Can you make the builds sound cooler? ... more distortion, mix some distortion and drum sounds. The crash
when you break them is fine. It's just the sound when you make a build."

Replaces Construction/Audio/build_place_t{0,1,2}_{floor,wall,small}_{0..2}.wav (27 clips; same names, same manifest
kinds, so R23ConstructionAudio's tier/size pick, no-repeat take choice and +-5 % pitch jitter keep working).
build_break_*.wav (the crash) is not touched.

Each clip is a short punk "hit", 0.30 s so six placements a second stay distinct:
  * drum: punchy kick (pitch drop) + a snare crack, a tom, or a flammed snare (one per take = round robin);
  * a distorted bass stab (saw + sub through an asymmetric fuzz and a small cab), choked so it does not smear;
  * a short fuzzed noise burst for grit;
  * a quiet, very short tick of the old material (plank knock / steel clank / plate clank) so tiers still read.
Tier sets the weight (0 plank: tight, higher; 1 steel: snare-forward; 2 plate: deepest kick and floor tom),
size sets the pitch (floor lowest, small highest). Takes change drum voicing, bass note and drive.

Original deterministic numpy synthesis, dedicated CC0. No samples.
Run:  python3 tools/speed-audio/build_v020_build_place.py   (writes the 27 wavs, refreshes their sha256 in audio.json,
      and writes build_v020_build_place_report.json next to this script)
"""
from __future__ import annotations

import hashlib
import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import build_wave7_audio as W  # noqa: E402  (filters, kick/snare/room/modal recipes, write_wav)
import measure as M  # noqa: E402

SR = W.SR
SA = W.SA
DUR = 0.30
TAG = "generated: tools/speed-audio/build_v020_build_place.py (Warp Speed 0.2.0, CC0)"


def rng(name: str) -> np.random.Generator:
    return np.random.default_rng(int.from_bytes(hashlib.sha256(("v020place:" + name).encode()).digest()[:8], "little"))


def tv(d: float) -> np.ndarray:
    return W.tv(d)


def fuzz(x: np.ndarray, drive: float, bias: float = 0.18) -> np.ndarray:
    """Asymmetric two-stage fuzz (even + odd harmonics), DC removed."""
    y = np.tanh(drive * (x + bias)) - math.tanh(drive * bias)
    y = np.tanh(1.8 * y)
    return y - np.mean(y)


def kick(r, f_hi: float, f_lo: float, decay: float, click: float) -> np.ndarray:
    t = tv(decay * 4.5)
    f = f_lo + (f_hi - f_lo) * np.exp(-t / 0.028)
    ph = 2 * math.pi * np.cumsum(f) / SR
    body = np.sin(ph) * np.exp(-t / decay)
    beater = W.bandpass(r.normal(0, 1, len(t)), 1500, 4500) * np.exp(-t / 0.0035)
    beater /= max(np.max(np.abs(beater)), 1e-9)
    return np.tanh(2.4 * (body + click * beater))


def snare(r, tone: float, decay: float, crack: float = 1.0) -> np.ndarray:
    t = tv(decay * 3.5)
    body = (np.sin(2 * math.pi * tone * t) + 0.45 * np.sin(2 * math.pi * tone * 1.68 * t)) * np.exp(-t / 0.045)
    wires = W.bandpass(r.normal(0, 1, len(t)), 1400, 6500) * np.exp(-t / decay)
    wires /= max(np.max(np.abs(wires)), 1e-9)
    stick = W.bandpass(r.normal(0, 1, len(t)), 2500, 6000) * np.exp(-t / 0.0025)
    stick /= max(np.max(np.abs(stick)), 1e-9)
    return np.tanh(2.0 * (0.75 * body + 0.85 * wires + 0.6 * crack * stick))


def tom(r, f0: float, decay: float) -> np.ndarray:
    t = tv(decay * 4)
    f = f0 * (1 + 0.35 * np.exp(-t / 0.03))
    ph = 2 * math.pi * np.cumsum(f) / SR
    body = (np.sin(ph) + 0.3 * np.sin(1.5 * ph)) * np.exp(-t / decay)
    stick = W.bandpass(r.normal(0, 1, len(t)), 1800, 5000) * np.exp(-t / 0.003)
    stick /= max(np.max(np.abs(stick)), 1e-9)
    return np.tanh(2.2 * (body + 0.45 * stick))


def bass_stab(r, f0: float, length: float, drive: float) -> np.ndarray:
    """Picked bass note with a fast pitch 'dip-in', fuzz, small cab; choked at `length`."""
    t = tv(length + 0.03)
    f = f0 * (1 + 0.06 * np.exp(-t / 0.012))
    ph = 2 * math.pi * np.cumsum(f) / SR
    saw = 2 * ((ph / (2 * math.pi)) % 1.0) - 1
    sub = np.sin(ph)
    env = np.clip(t / 0.002, 0, 1) * np.exp(-t / (length * 0.9))
    env *= np.where(t < length, 1.0, np.exp(-(t - length) / 0.008))
    x = (0.55 * saw + 0.8 * sub) * env
    y = fuzz(W.highpass(x, 45, 2), drive)
    y = W.fft_filter(y, W.peak_eq(700, 4.0, 1.0))   # growl the Quest speakers can carry
    y = W.fft_filter(y, W.peak_eq(110, 3.0, 0.9))
    y = W.lowpass(y, 3000, 4)                       # cab: no fizz
    return y * env.max()


def grit(r, length: float, lo: float, hi: float, drive: float) -> np.ndarray:
    t = tv(length)
    n = W.bandpass(r.normal(0, 1, len(t)), lo, hi) * np.exp(-t / (length / 4))
    return fuzz(n / max(np.max(np.abs(n)), 1e-9), drive, 0.1)


def material_tick(r, tier: int, scale: float) -> np.ndarray:
    t = tv(0.12)
    modes = {0: W.WOOD, 1: W.STEEL, 2: W.PLATE}[tier]
    base = {0: 205.0, 1: 260.0, 2: 560.0}[tier] / scale
    m = W.modal(t, base, [(ra, a, min(tau, 0.035)) for ra, a, tau in modes], r)
    return m / max(np.max(np.abs(m)), 1e-9)


# per tier: (kick hi, kick lo, kick decay, bass root Hz, drive, bus drive)
TIERS = {
    0: dict(name="plank", k_hi=190.0, k_lo=72.0, k_dec=0.045, root=98.0, drive=7.0, bus=1.5, tick=0.22),   # G2
    1: dict(name="steel", k_hi=200.0, k_lo=62.0, k_dec=0.052, root=82.41, drive=9.0, bus=1.7, tick=0.20),  # E2
    2: dict(name="plate", k_hi=170.0, k_lo=50.0, k_dec=0.065, root=73.42, drive=11.0, bus=1.9, tick=0.18),  # D2
}
SIZES = {"floor": 0.9, "wall": 1.0, "small": 1.12}   # multiplies pitch: floor lowest, small highest
# take = round robin: drum voicing + bass interval (semitones from the tier root)
TAKES = [
    dict(drum="snare", semi=0, flam=False),
    dict(drum="tom", semi=-2, flam=False),
    dict(drum="snare", semi=3, flam=True),
]


def make(tier: int, size: str, take: int) -> tuple[np.ndarray, str]:
    name = f"build_place_t{tier}_{size}_{take}"
    r = rng(name)
    T, K = TIERS[tier], TAKES[take]
    sc = SIZES[size]
    out = np.zeros(int(DUR * SR))
    # kick on 0
    W.place(out, kick(r, T["k_hi"] * sc, T["k_lo"] * sc, T["k_dec"], click=0.55), 0.0, 1.0)
    # backbeat voice right on top (a punk "kick + snare together" hit); tier 1 is snare-forward, tier 2 tom-heavy
    sn_gain = {0: 0.55, 1: 0.8, 2: 0.6}[tier]
    if K["drum"] == "snare":
        W.place(out, snare(r, (215 if tier < 2 else 180) * sc, 0.07 + 0.015 * tier), 0.004, sn_gain)
        if K["flam"]:
            W.place(out, snare(r, (225 if tier < 2 else 190) * sc, 0.05), 0.018, sn_gain * 0.45)  # drag: quiet second stroke
    else:
        f_tom = {0: 150.0, 1: 120.0, 2: 92.0}[tier] * sc
        W.place(out, tom(r, f_tom, 0.07 + 0.02 * tier), 0.003, 0.75)
        W.place(out, snare(r, 220 * sc, 0.05, crack=1.3), 0.003, sn_gain * 0.85)
    # distorted bass stab under it
    f_bass = T["root"] * sc * 2 ** (K["semi"] / 12)
    b = bass_stab(r, f_bass, 0.085 + 0.02 * tier, T["drive"] + r.uniform(-1, 1))
    W.place(out, b / max(np.max(np.abs(b)), 1e-9), 0.002, 0.75)
    # grit burst + old material identity, both quiet
    W.place(out, grit(r, 0.05, 300, 2400, 6.0), 0.0, 0.32)
    W.place(out, material_tick(r, tier, sc), 0.001, T["tick"])
    # bus: glue drive, tiny room, tame top, hard choke at the end
    x = out / max(np.max(np.abs(out)), 1e-9)
    x = np.tanh(T["bus"] * x)
    x = W.room(x, r, 0.12, 0.08)
    x = W.highpass(x, 40, 2)
    x = W.lowpass(x, 4800, 4)
    t = tv(DUR)
    x *= 0.4 + 0.6 * np.exp(-t / 0.055)   # punch: the hit, then a fast drop so bursts stay separate
    x *= np.where(t < DUR - 0.08, 1.0, np.cos(0.5 * math.pi * np.clip((t - (DUR - 0.08)) / 0.08, 0, 1)) ** 2)
    x[:16] *= np.linspace(0, 1, 16)
    note = f"tier {tier} {T['name']}, {size}, take {take}: kick + {K['drum']}{' flam' if K['flam'] else ''} + fuzz bass {f_bass:.0f} Hz + grit"
    return x, note


def padded(x: np.ndarray) -> np.ndarray:
    return np.concatenate([x, np.zeros(int(0.1 * SR))])  # momentary loudness needs >= 0.4 s


def level(x: np.ndarray, tier: int, take: int) -> np.ndarray:
    """Speaker-weighted momentary max to target (about the old t1 placement level, ~1.5 dB under the break crash).
    Peaks over -1.6 dBFS are soft-clipped (extra fuzz on the kick spike) rather than scaled down, so the gain is
    found iteratively; full-range momentary max is capped at -14.5 LUFS (the wave 7 house cap)."""
    target = {0: -21.0, 1: -20.6, 2: -20.2}[tier] - 0.4 * take
    c = 10 ** (-1.6 / 20)
    g = 10 ** ((target - M.speaker_momentary_max(padded(x), SR)) / 20)
    for _ in range(6):
        y = c * np.tanh(g * x / c)
        err = target - M.speaker_momentary_max(padded(y), SR)
        full = M.momentary_max(padded(y), SR)
        if full > -14.5:
            err = min(err, -14.5 - full)
        if abs(err) < 0.1:
            break
        g *= 10 ** (min(err, 3.0) / 20)
    return c * np.tanh(g * x / c)


def main() -> None:
    rows, report = [], []
    folder = SA / "Construction/Audio"
    for tier in (0, 1, 2):
        for size in ("floor", "wall", "small"):
            for take in range(3):
                x, note = make(tier, size, take)
                x = level(x, tier, take)
                name = f"build_place_t{tier}_{size}_{take}"
                path = folder / f"{name}.wav"
                W.write_wav(path, x)
                rows.append((f"build_place_t{tier}_{size}", f"{name}.wav", hashlib.sha256(path.read_bytes()).hexdigest()))
                report.append({"file": f"{name}.wav", "note": note, "seconds": round(len(x) / SR, 3),
                               "peak_dbfs": round(M.peak_dbfs(x), 2),
                               "momentary_max": round(M.momentary_max(padded(x), SR), 1),
                               "speaker_momentary_max": round(M.speaker_momentary_max(padded(x), SR), 1)})
                print(f"  {name:28s} {report[-1]['peak_dbfs']:6.2f} dBFS  Mmax {report[-1]['momentary_max']:6.1f}  "
                      f"spk {report[-1]['speaker_momentary_max']:6.1f}  {note}")
    p = folder / "audio.json"
    man = json.loads(p.read_text())
    by_file = {f: (k, h) for k, f, h in rows}
    n = 0
    for c in man["cues"]:
        if c["file"] in by_file:
            c["kind"], c["sha256"] = by_file[c["file"]]
            c["source"] = TAG
            n += 1
    assert n == 27, n
    p.write_text(json.dumps(man, indent=2) + "\n")
    (HERE / "build_v020_build_place_report.json").write_text(json.dumps(report, indent=2) + "\n")
    print(f"audio.json: {n} placement cues refreshed")


if __name__ == "__main__":
    main()
