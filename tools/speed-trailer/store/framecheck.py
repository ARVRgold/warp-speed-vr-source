#!/usr/bin/env python3
"""framecheck.py <film> [edit module]: goes through ALL frames of a film.
dark   luma falls by more than 60 % for 1 to 6 frames and comes back, away from a cut
black  more than 35 % of the picture is black (luma under 16 of 255)
flat   more than 35 % of the picture is one dark even area in a piece (something stands in front of the lens)
plain  more than 60 % of the picture has one and the same color, whatever it is
jump   one to three frames that are quite unlike the frames before AND after, which are alike (something slipped through the picture)
Prints every place with its time; exit 1 when there is one."""
import importlib, subprocess, sys
import numpy as np
from scipy import ndimage
W, H = 480, 270
film = sys.argv[1]
cuts = []
if len(sys.argv) > 2:
    m = importlib.import_module(sys.argv[2]); cuts = [round(b * m.B * 60) if hasattr(m, "B") else round(b * .375 * 60) for b in m.cut_beats()]
raw = subprocess.Popen(["ffmpeg", "-v", "error", "-i", film, "-vf", f"scale={W}:{H}:flags=area,format=rgb24", "-f", "rawvideo", "-"], stdout=subprocess.PIPE)
luma, black, flat, plain, small = [], [], [], [], []
while True:
    b = raw.stdout.read(W * H * 3)
    if len(b) < W * H * 3: break
    p = np.frombuffer(b, np.uint8).reshape(H, W, 3).astype(np.float32); y = p @ np.array([.2126, .7152, .0722], np.float32)
    luma.append(y.mean()); black.append((y < 16).mean())
    dark = ndimage.binary_opening(y < 34, iterations=2)
    if dark.mean() > .3:
        n, k = ndimage.label(dark); flat.append(np.bincount(n.ravel())[1:].max() / y.size if k else 0)
    else: flat.append(0)
    q = p[::5, ::5].reshape(-1, 3); plain.append((np.abs(q - np.median(q, 0)).max(1) < 14).mean())
    small.append(p[::15, ::15].copy())
luma, black, flat, plain, small = map(np.array, (luma, black, flat, plain, small)); N = len(luma)
def t(f): return f"0:{f / 60:05.2f} (frame {f})"
def runs(on):
    e = np.flatnonzero(np.diff(np.r_[0, on.astype(int), 0])); return list(zip(e[::2], e[1::2]))
diff = lambda a, b: np.abs(small[a] - small[b]).mean()
if not cuts: cuts = [i for i in range(1, N) if diff(i, i - 1) > 28 and diff(min(N - 1, i + 3), max(0, i - 4)) > 28]
near = lambda f: any(abs(f - c) <= 1 for c in cuts)
bad = 0
for f in range(1, N - 1):
    for n in range(1, 7):
        if f + n >= N: break
        ref = min(luma[f - 1], luma[f + n])
        if luma[f:f + n].max() < .4 * ref and not near(f) and not near(f + n): print("dark ", t(f), n, "frames, luma", round(float(luma[f:f + n].min())), "between", round(float(luma[f - 1])), "and", round(float(luma[f + n]))); bad += 1; break
for name, v in (("black", black), ("flat ", flat), ("plain", plain)):
    for a, b in runs(v > (.6 if name == "plain" else .35)): print(name, t(a), b - a, f"frames, up to {100 * v[a:b].max():.0f} %"); bad += 1
last = -9
for f in range(1, N - 3):
    if f <= last: continue
    for n in (1, 2, 3):
        if f + n >= N or near(f) or near(f + n): continue
        out = min(diff(f, f - 1), diff(f + n - 1, f + n)); back = diff(f - 1, f + n)
        if out > 24 and out > 2.6 * back: print("jump ", t(f), n, f"frames, {out:.0f} against {back:.0f}"); bad += 1; last = f + n; break
print(f"{N} frames, {len(cuts)} cuts, luma {luma.min():.0f} to {luma.max():.0f}, {bad} places")
sys.exit(1 if bad else 0)
