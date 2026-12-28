#!/usr/bin/env python3
"""The song of the trailer: GHOST TRAIN, the game's own (150 bpm: a beat is .4 s = 24 frames), rearranged by whole bars from its three stems.

  bars(...) returns the stereo bed at 48 kHz.          music.py <out.wav>: writes it and prints the loudness of each bar
"""
import os, sys
import numpy as np
import soundfile as sf

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
SONG = ROOT + "/Assets/StreamingAssets/PlayableR23/Soundscape/Encore/ghost_train/"
SR, BPM = 48000, 150
BEAT = SR * 60 // BPM            # 19200 samples
BAR = 4 * BEAT
FADE = int(.012 * SR)

# song bar it starts on, how many bars, gain of base / drive / lead
PLAN = [
    (60, 4, 1.0, 1.0, 1.0),      # 0-3    build: snare roll, then stops
    (16, 8, 1.0, 1.0, 1.0),      # 4-11   the hook, wild: RACE
    (24, 8, 1.0, 1.0, 1.0),      # 12-19  chorus: FIGHT
    (56, 4, 1.0, 1.0, 1.0),      # 20-23  half-time break: the street at home
    (36, 4, 1.0, 1.0, 1.0),      # 24-27  the tunnel: the night
    (62, 2, 1.0, 1.0, 1.0),      # 28-29  build again: the boss
    (48, 5, 1.0, 1.0, 1.0),      # 30-34  last chorus: everything
    (56, 1, 1.0, 1.0, 1.0),      # 35     one last hit; it rings under the logo
]


def stems():
    return [sf.read(SONG + n + ".ogg", dtype="float32", always_2d=True)[0] for n in ("base", "drive", "lead")]


def bed(total):
    s = stems()
    out = np.zeros((total, 2), np.float32)
    at = 0
    for k, (first, count, *gains) in enumerate(PLAN):
        a, n = first * BAR, count * BAR
        piece = np.zeros((n + 2 * FADE, 2), np.float32)
        for x, g in zip(s, gains):
            lo, hi = a - FADE, a + n + FADE
            seg = np.zeros((n + 2 * FADE, 2), np.float32)
            L, R = max(0, lo), min(len(x), hi)
            seg[L - lo:R - lo] = x[L:R]
            piece += seg * g
        up = np.sin(np.linspace(0, np.pi / 2, 2 * FADE)) ** 2
        if k:
            piece[:2 * FADE] *= up[:, None]
        else:
            piece[:FADE] = 0
        piece[-2 * FADE:] *= up[::-1, None]
        # keep the grid: the piece is laid down so that its bar line falls on ours
        start = at - FADE
        lo, hi = max(0, start), min(total, start + len(piece))
        if hi <= lo:
            break
        out[lo:hi] += piece[lo - start:hi - start]
        at += n
    return out


if __name__ == "__main__":
    x = bed(int(60 * SR))
    sf.write(sys.argv[1], x, SR, subtype="FLOAT")
    for i in range(0, 38):
        b = x[i * BAR:(i + 1) * BAR]
        if len(b):
            print(i, f"{i * 1.6:5.1f} s", f"{20 * np.log10(np.sqrt((b ** 2).mean()) + 1e-9):6.1f} dB", "peak", f"{np.abs(b).max():.2f}")
