#!/usr/bin/env python3
"""Spectral audit for the wave-2D audio polish: before (backup) vs after for every modified cue."""
import math
import sys
import wave
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
SA = ROOT / "Assets/StreamingAssets/PlayableR23"
BK = ROOT / ".audio-backup-wave2d/Assets/StreamingAssets/PlayableR23"
sys.path.insert(0, str(Path(__file__).resolve().parent))
import polish_speed_sfx as P  # noqa: E402

LOOPS = {"SpeedAudio/fpv_buzz.wav", "Expansion/Audio/smoke/hiss-loop.wav", "Expansion/Audio/vehicle/skid.wav"}
FILES = (["MenuAudio/isolated_menu_click_00.wav", "MenuAudio/isolated_menu_hover_00.wav",
          "HandsWeapons/revive-charge.wav", "HandsWeapons/revive-ready.wav", "HandsWeapons/revive-discharge.wav"]
         + [f"SpeedAudio/{n}.wav" for n, _ in P.SPEED_SFX] + ["Expansion/Audio/flash/ring.wav"] + [row[0] for row in P.TAME])


def stats(p):
    with wave.open(str(p)) as w:
        sr, ch, n = w.getframerate(), w.getnchannels(), w.getnframes()
        x = np.frombuffer(w.readframes(n), "<i2").astype(float) / 32768
    x = x.reshape(-1, ch)
    m = x.mean(1)
    S = np.abs(np.fft.rfft(m * np.hanning(len(m)))) ** 2
    f = np.fft.rfftfreq(len(m), 1 / sr)
    tot = S.sum() + 1e-20
    pk = np.abs(x).max()
    return dict(sr=sr, ch=ch, n=n, pk=20 * math.log10(max(pk, 1e-9)), cen=(f * S).sum() / tot,
                hf35=10 * math.log10(S[f > 3500].sum() / tot + 1e-12), hf4=10 * math.log10(S[f > 4000].sum() / tot + 1e-12),
                step=float(np.abs(np.diff(m)).max() / max(pk, 1e-9)), edge=float(max(abs(m[0]), abs(m[-1]))),
                seam=float(abs(m[0] - m[-1])), p999=float(np.percentile(np.abs(np.diff(m)), 99.9)),
                finite=bool(np.all(np.isfinite(x))))


bad = []
print(f"{'file':44s} {'fmt':>12s} {'dur':>6s} | {'peak dB':>8s} | {'centroid Hz':>16s} | {'>4 kHz dB (before->after)':>26s} | edge/seam  ok")
for rel in FILES:
    a, b = stats(BK / rel), stats(SA / rel)
    loop = rel in LOOPS
    # one-shots must start/end at ~0; loops must have a seam no worse than the original's (or an ordinary sample step)
    edge_ok = (b["seam"] <= max(1.5 * b["p999"], a["seam"])) if loop else b["edge"] < 0.01
    ok = (a["sr"], a["ch"]) == (b["sr"], b["ch"]) and b["finite"] and b["pk"] <= -1.5 and edge_ok
    if rel.startswith(("HandsWeapons/revive", "SpeedAudio", "Expansion", "HandsWeapons/katana", "HandsWeapons/blade", "HandsWeapons/knife")):
        ok &= a["n"] == b["n"] or rel.startswith("MenuAudio")
    if rel == "SpeedAudio/fpv_buzz.wav":
        ok &= b["n"] == 96000
    if not ok:
        bad.append(rel)
    print(f"{rel:44s} {b['ch']}ch {b['sr']:5d} {b['n'] / b['sr']:6.3f} | {b['pk']:8.1f} | {a['cen']:6.0f} -> {b['cen']:6.0f} | "
          f"{a['hf4']:9.1f} -> {b['hf4']:7.1f}      | {(str(round(b['seam'], 4)) + ' (loop)') if loop else round(b['edge'], 4)} {'ok' if ok else 'FAIL'}")
print("AUDIT", "PASSED" if not bad else f"FAILED: {bad}")
sys.exit(1 if bad else 0)
