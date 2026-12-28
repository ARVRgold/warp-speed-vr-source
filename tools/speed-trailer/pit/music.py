#!/usr/bin/env python3
"""The song of the film about THE PIT: TAKE IT BACK, the crawl's own (160 bpm: a beat is .375 s = 22.5 frames), rearranged by whole bars from its four stems.
The film gets the song back stem by stem, as the players do: drums on floor 1, bass on floor 2, guitar and voice on floor 3.

  bed(total) returns the stereo bed at 48 kHz.          music.py <out.wav>: writes it and prints the loudness of each bar
"""
import os, sys
import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
SONG = ROOT + "/Assets/StreamingAssets/PlayableR23/Pit/Music/take-it-back/"
SR = 48000
BEAT = 18000
BAR = 4 * BEAT
FADE = int(.008 * SR)
STEMS = ("drums", "bass", "guitar", "voice")

# film bar, song bar it starts on, how many bars, gain of drums / bass / guitar / voice
PLAN = [
    (0, 0, 2, .8, .8, .8, .8),          # far away, falling: see `far`
    (4, 24, 8, 1.45, 0, 0, 1.25),       # floor 1: drums; the gang shouts on film bar 7
    (12, 28, 8, 1.2, 1.3, 0, 1.2),      # floor 2: drums and bass; the gang shouts on film bar 19
    (20, 60, 8, 1.1, 1.1, 1.1, 1.1),    # floor 3: the bridge; two beats of nothing first, see `quiet`
    (28, 70, 6, 1, 1, 1, 1),            # everything else: the build, and the shout with the band gone
    (34, 76, 4, 1, 1, 1, 1),            # friends: the last chorus
]
END_BAR = 38                            # one last hit; it rings under the end card
quiet = [(80, 82)]                      # beats of the film with no music at all


def smooth(n):
    return np.sin(np.linspace(0, np.pi / 2, n)) ** 2


def far(x):
    """The song down the hole: no top, no bottom, and it goes away."""
    y = sosfilt(butter(2, [180, 700], "band", fs=SR, output="sos"), x, axis=0)
    n = len(y)
    return (y * np.linspace(1.5, .35, n)[:, None]).astype(np.float32)


def bed(want):
    total = max(want, 42 * BAR)
    s = [sf.read(SONG + n + ".ogg", dtype="float32", always_2d=True)[0] for n in STEMS]
    out = np.zeros((total, 2), np.float32)
    for bar, first, count, *gains in PLAN:
        n = count * BAR
        lo = first * BAR - FADE
        piece = np.zeros((n + 2 * FADE, 2), np.float32)
        for x, g in zip(s, gains):
            if g:
                a, b = max(0, lo), min(len(x), lo + len(piece))
                piece[a - lo:b - lo] += x[a:b] * g
        if bar == 0:
            piece = far(piece)
        up = smooth(FADE)
        piece[:FADE] *= up[:, None]
        piece[-FADE:] *= up[::-1, None]
        start = bar * BAR - FADE
        a, b = max(0, start), min(total, start + len(piece))
        if b > a:
            out[a:b] += piece[a - start:b - start]
    for a, b in quiet:
        a, b = int(a * BEAT), int(b * BEAT)
        n = int(.03 * SR)
        out[a:b - n // 4] = 0
        out[a - n:a] *= smooth(n)[::-1, None]
    x = sf.read(SONG + "end.ogg", dtype="float32", always_2d=True)[0]
    a = END_BAR * BAR
    b = min(total, a + len(x))
    if b > a:
        tail = x[:b - a].copy()
        n = min(len(tail), int(1.6 * SR))
        tail[-n:] *= smooth(n)[::-1, None]
        out[a:b] += tail
    return out[:want]


if __name__ == "__main__":
    x = bed(42 * BAR)
    if len(sys.argv) > 1:
        sf.write(sys.argv[1], x, SR, subtype="FLOAT")
    for i in range(42):
        b = x[i * BAR:(i + 1) * BAR]
        print(i, f"{i * 1.5:5.1f} s", f"{20 * np.log10(np.sqrt((b ** 2).mean()) + 1e-9):6.1f} dB", "peak", f"{np.abs(b).max():.2f}")
