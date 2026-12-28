#!/usr/bin/env python3
"""Warp Speed 0.2.0 CALLIOPE (gl40), the break-action grenade launcher: its five sounds.

Same approach, helpers and loudness as build_v020_gun_audio.py (imported): original deterministic numpy synthesis, no
samples, recordings or library material, dedicated CC0; each cue seeded from "v020gun:gl40/<file>", so a re-run reproduces
every file byte for byte; low-passed at <= 5.5 kHz, DC-free, click-free edges; levelled to a momentary-max target (BS.1770,
400 ms) next to its nearest existing cue.

  gl40-shot-0.wav        deep hollow thump: a slow muzzle pop, a 78 -> 30 Hz punch, a tube "thoonk" (resonant 40 mm bore,
                         pitch falling), the round's air leaving, a dark outdoor tail. Target M-max -15.0 (PALLBEARER/HEADSTONE).
  gl40-break_open-0.wav  heavy break-open: latch lever click, hinge groan, the barrel dropping onto its stop with a low clunk,
                         the spent case lifting. Target -21.0 (PALLBEARER pump cue).
  gl40-bolt-0.wav        snap-shut (the "bolt" cue the hands play when the action closes): short swing scrape, a heavy steel
                         snap, the latch clicking home. Target -21.0.
  gl40-bounce-0.wav      the bounce: a dull clank of a heavy steel canister on the ground, a low thud and some grit.
                         Target -17.0 (a 3D world voice, 40 m range).
  gl40-burst-0.wav       the burst: the frag-blast recipe with a deeper sub punch for the heavier 40 mm charge.
                         Target -12.2 (frag_blast-0.wav).

Run:  python3 tools/speed-audio/build_v020_gl40_audio.py [--out DIR]
Writes Assets/StreamingAssets/PlayableR23/HandsWeapons/audio/gl40-*.wav (48 kHz mono PCM16) and new .meta files, and
build_v020_gl40_audio_report.json next to this script. audio.json's gl40 rows are added by hand (campaign/speed/weapons/gl40).
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import build_v020_gun_audio as G  # noqa: E402
import measure as M  # noqa: E402

SR = G.SR
OUT_REL = "HandsWeapons/audio"


def r_of(name: str) -> np.random.Generator:
    return G.rng("gl40/" + name)


def shot(name: str) -> np.ndarray:
    dur = 2.4
    P = dict(blast=(2.4, 0.55), thump=(78, 30, 0.12, 1.7), body=(90, 1700, 0.07, 0.8),
             res=[(190, 7, 3.0), (430, 5, 3.5), (760, 3, 3.0)], mech=[(0.004, 900, 0.18, "steel")], drive=2.5,
             tail=(1.8, -12, 0.7, [(0.1, 0.4), (0.25, 0.3), (0.5, 0.2)]), cut=dur, frames=int(dur * SR))
    base = G.gunshot("gl40/" + name, P)
    r = r_of(name + "/hollow")
    t = G.tv(0.5)
    # the bore: a resonant tube "thoonk", pitch falling as the round leaves (hollow, not a crack)
    f = 150 + 70 * np.exp(-t / 0.03)
    ph = 2 * np.pi * np.cumsum(f) / SR
    tube = (np.sin(ph) + 0.45 * np.sin(2.02 * ph) + 0.2 * np.sin(3.1 * ph)) * np.exp(-t / 0.075) * np.clip(t / 0.002, 0, 1)
    air = G.bp(r.normal(0, 1, len(t)), 180, 1400) * np.exp(-t / 0.04) * np.clip(t / 0.004, 0, 1)
    layer = np.zeros(len(base))
    G.place(layer, G.norm(np.tanh(1.5 * tube)), 0.002, 1.0)
    G.place(layer, G.norm(air), 0.006, 0.35)
    x = base / max(float(np.max(np.abs(base))), 1e-12) + 0.55 * layer
    x = G.finish(x, 5000, 28)
    return G.edge(x, 0.3, None, 0.4)


def mclick(r, *a, **k):
    return G.click(r, *a, strike_lvl=0.9, **k)


HEAVY = [(1.0, 1.0, 0.014), (1.59, 0.7, 0.01), (2.14, 0.5, 0.008), (2.65, 0.35, 0.006), (3.24, 0.25, 0.004)]


def break_open(name: str) -> np.ndarray:
    r = r_of(name)
    out = np.zeros(int(0.62 * SR))
    G.place(out, G.norm(mclick(r, 1500, 0.06, G.MSTEEL, 0.7)), 0.01, 0.55)                 # latch lever
    G.place(out, G.scrape(r, 0.2, 180, 1600, 500, 260, 0.9), 0.05, 0.4)                     # hinge groan
    G.place(out, G.norm(mclick(r, 620, 0.25, HEAVY, 1.6)), 0.24, 1.0)                       # barrel onto its stop
    G.place(out, G.norm(G.thump(170, 60, 0.035)), 0.24, 0.75)
    G.place(out, G.norm(mclick(r, 2100, 0.05, G.MPOLY)), 0.33, 0.2)                         # case lifts on the extractor
    x = G.fuzz(G.norm(out), 0.8, 0.05)
    x = G.finish(x, 4800, 55)
    return G.edge(x, 0.3, None, 0.03)


def snap_shut(name: str) -> np.ndarray:
    r = r_of(name)
    out = np.zeros(int(0.42 * SR))
    G.place(out, G.scrape(r, 0.07, 250, 2200, 450, 900), 0.01, 0.3)                         # barrel swings up
    G.place(out, G.norm(mclick(r, 980, 0.25, HEAVY, 1.8)), 0.08, 1.0)                       # steel snap
    G.place(out, G.norm(G.thump(190, 70, 0.03)), 0.08, 0.65)
    G.place(out, G.norm(mclick(r, 1850, 0.07, G.MSTEEL, 0.8)), 0.098, 0.45)                 # latch home
    x = G.fuzz(G.norm(out), 0.9, 0.05)
    x = G.finish(x, 5000, 55)
    return G.edge(x, 0.3, None, 0.03)


def bounce(name: str) -> np.ndarray:
    r = r_of(name)
    dur = 0.55
    out = np.zeros(int(dur * SR))
    can = [(1.0, 1.0, 0.045), (1.47, 0.6, 0.03), (2.09, 0.45, 0.02), (2.81, 0.25, 0.012)]   # thick canister, damped
    G.place(out, G.norm(G.lp(G.modal(r, 380, can, 0.35, strike_lvl=0.6), 2600, 3)), 0.0, 1.0)
    G.place(out, G.norm(G.thump(150, 62, 0.03)), 0.0, 0.8)
    t = G.tv(0.05)
    G.place(out, G.norm(G.bp(r.normal(0, 1, len(t)), 200, 1800) * np.exp(-t / 0.012)), 0.0, 0.35)   # ground grit
    x = G.finish(G.norm(out), 2800, 40)
    return G.edge(x, 0.3, None, 0.06)


def burst(name: str) -> np.ndarray:
    frames = int(3.0 * SR)
    base = G.grenade_cue("frag_blast", "gl40/" + name, frames)
    sub = np.zeros(frames)
    G.place(sub, G.norm(G.thump(95, 26, 0.3)), 0.0, 1.0)
    x = G.norm(base) + 0.5 * np.tanh(1.3 * sub) / math.tanh(1.3)
    x = G.finish(G.norm(x), 5200, 26)
    return G.edge(x, 0.3, None, 0.45)


CUES = [("gl40-shot-0.wav", shot, -15.0), ("gl40-break_open-0.wav", break_open, -21.0), ("gl40-bolt-0.wav", snap_shut, -21.0),
        ("gl40-bounce-0.wav", bounce, -17.0), ("gl40-burst-0.wav", burst, -12.2)]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=None, help="write under DIR/HandsWeapons/audio instead of the project (preview)")
    a = ap.parse_args()
    base = Path(a.out) if a.out else G.SA
    report = {"tool": "tools/speed-audio/build_v020_gl40_audio.py", "sr": SR, "files": []}
    for fname, fn, target in CUES:
        x = G.level(fn(fname), target)
        path = base / OUT_REL / fname
        G.write_wav(path, x, SR, None if a.out else "gl40/" + fname)
        pad = np.concatenate([x, np.zeros(int(0.4 * SR))])
        spec = np.abs(np.fft.rfft(x)) ** 2
        f = np.fft.rfftfreq(len(x), 1 / SR)
        row = dict(file=f"{OUT_REL}/{fname}", seconds=round(len(x) / SR, 3), target_mmax=target,
                   mmax=round(M.momentary_max(pad, SR), 2), lufs_i=round(M.integrated_lufs(pad, SR), 2),
                   peak_dbfs=round(M.peak_dbfs(x), 2), above_6k_pct=round(100 * spec[f > 6000].sum() / spec.sum(), 3))
        report["files"].append(row)
        print(f"  {row['file']:40s} {row['seconds']:6.3f}s peak {row['peak_dbfs']:6.2f} M {row['mmax']:6.1f} "
              f"(t {target:6.1f}) I {row['lufs_i']:6.1f} >6k {row['above_6k_pct']:.3f}%")
    if not a.out:
        (HERE / "build_v020_gl40_audio_report.json").write_text(json.dumps(report, indent=1, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
