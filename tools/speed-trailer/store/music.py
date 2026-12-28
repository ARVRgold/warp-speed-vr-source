#!/usr/bin/env python3
"""The song of the film about THE PIT: TAKE IT BACK, the crawl's own (160 bpm: a beat is .375 s = 22.5 frames), rearranged by whole bars from its four stems.
The film gets the song back stem by stem, as the players do: drums on floor 1, bass on floor 2, guitar and voice on floor 3.

  bed(total) returns the stereo bed at 48 kHz. Where what plays is said in edit.py.          music.py <out.wav>: writes it and prints the loudness of each bar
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

ENCORE = ROOT + "/Assets/StreamingAssets/PlayableR23/Soundscape/Encore/"
RACE_STEMS = ("base", "drive", "lead")
CONGA = 160 / 132               # a beat of CONGA LINE (132 bpm) is so many beats of the film: the races are cut on its own beats
KNIGHT = 160 / 150

# film beat, song, song bar it starts on, how many of its own beats, gain of its stems (TAKE IT BACK: drums / bass / guitar / voice; the races' songs: base / drive / lead)
# filled in by edit.py, which knows where every part begins
PLAN = []
END_BEAT = 0                            # one last hit; it rings under the end card
quiet = []                              # (from, to, dB): beats of the film with less music, or none (-99)
LIFT = []                               # (from, to, dB): beats with more of it
TAILS = []                              # (beat, dB): the last chord of the song, ringing out
SONGS = {"back": (160, [SONG + n + ".ogg" for n in STEMS]), "conga": (132, [ENCORE + "conga_line/" + n + ".ogg" for n in RACE_STEMS]), "knight": (150, [ENCORE + "knight_shift/" + n + ".ogg" for n in RACE_STEMS]), "sunken": (138, [ENCORE + "sunken_cost/" + n + ".ogg" for n in RACE_STEMS])}


def smooth(n):
    return np.sin(np.linspace(0, np.pi / 2, n)) ** 2


def far(x):
    """The song down the hole: no top, no bottom, and it goes away."""
    y = sosfilt(butter(2, [180, 700], "band", fs=SR, output="sos"), x, axis=0)
    n = len(y)
    return (y * np.linspace(1.5, .35, n)[:, None]).astype(np.float32)


def bed(want):
    total = want
    out = np.zeros((total, 2), np.float32)
    loaded = {}
    for beat, song, first, count, *gains in PLAN:
        bpm, files = SONGS[song]
        if song not in loaded:
            loaded[song] = [sf.read(f, dtype="float32", always_2d=True)[0] for f in files]
        own = SR * 60 / bpm                     # samples of one beat of that song
        n = round(count * own)
        lo = round(first * 4 * own) - FADE
        piece = np.zeros((n + 2 * FADE, 2), np.float32)
        for x, g in zip(loaded[song], gains):
            if g:
                a, b = max(0, lo), min(len(x), lo + len(piece))
                piece[a - lo:b - lo] += x[a:b] * g
        up = smooth(FADE)
        piece[:FADE] *= up[:, None]
        piece[-FADE:] *= up[::-1, None]
        start = round(beat * BEAT) - FADE
        a, b = max(0, start), min(total, start + len(piece))
        if b > a:
            out[a:b] += piece[a - start:b - start]
    env = np.ones(total, np.float32)
    n = int(.025 * SR)
    for a, b, db in quiet:
        a, b = int(a * BEAT), int(b * BEAT)
        g = 0 if db <= -90 else 10 ** (db / 20)
        env[a:b] = np.minimum(env[a:b], g)
        ramp = 1 - (1 - g) * smooth(n)
        env[max(0, a - n):a] = np.minimum(env[max(0, a - n):a], ramp[-min(n, a):] if a else 1)
        k = n // 5                              # back at once, on the beat
        env[b - k:b] = np.maximum(env[b - k:b], 1 - (1 - g) * smooth(k)[::-1])
    for a, b, db in LIFT:
        a, b, k = int(a * BEAT), int(b * BEAT), 4 * n
        g = np.zeros(total, np.float32)
        g[a:b] = 1
        g[max(0, a - k):a] = smooth(k)[-min(k, a):] if a else 1
        g[b:b + k] = smooth(k)[::-1][:len(g[b:b + k])]
        env *= 10 ** (db * g / 20)
    out *= env[:, None]
    x = sf.read(SONG + "end.ogg", dtype="float32", always_2d=True)[0]
    for beat, db in TAILS:                  # its last chord falls on 5.25 s
        a, tail = round(beat * BEAT) - 240, x[int(5.245 * SR):]
        b = min(total, a + len(tail))
        out[a:b] += tail[:b - a] * 10 ** (db / 20)
    a = round(END_BEAT * BEAT)
    b = min(total, a + len(x))
    if b > a and END_BEAT:
        tail = x[:b - a].copy()
        n = min(len(tail), int(.45 * SR))
        tail[-n:] *= smooth(n)[::-1, None]
        out[a:b] += tail
    return out


if __name__ == "__main__":
    import edit
    total = round(sum(s["beats"] for s in edit.EDIT) * BEAT)
    import music as m               # the plan lives in the module edit.py has filled, not in this one
    x = m.bed(total)
    if len(sys.argv) > 1:
        sf.write(sys.argv[1], x, SR, subtype="FLOAT")
    for i in range(total // BAR + 1):
        b = x[i * BAR:(i + 1) * BAR]
        print(i * 4, f"{i * 1.5:5.1f} s", f"{20 * np.log10(np.sqrt((b ** 2).mean()) + 1e-9):6.1f} dB", "peak", f"{np.abs(b).max():.2f}")
