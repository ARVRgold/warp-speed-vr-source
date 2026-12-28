#!/usr/bin/env python3
"""Looks for flashing in a film: the WCAG 2.3.1 rule (a flash = a pair of opposing changes of relative luminance of 10 % or more where the darker
picture is below .80, in the mean of a quarter of the picture; not more than three in any second).          flash.py <film.mp4>"""
import subprocess, sys
import numpy as np

W, H = 64, 36
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", sys.argv[1], "-vf", f"scale={W}:{H}:flags=area", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
x = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3).astype(np.float32) / 255
x = np.where(x <= .04045, x / 12.92, ((x + .055) / 1.055) ** 2.4)
y = x @ np.array([.2126, .7152, .0722], np.float32)
# the mean over every field of a quarter of the picture (half as wide, half as high): what moves inside it evens out, what flashes does not
y = np.stack([y[:, j:j + H // 2, i:i + W // 2].mean((1, 2)) for j in range(0, H // 2 + 1, 3) for i in range(0, W // 2 + 1, 4)], 1)
n, cells = y.shape
# for each cell: the frames where its brightness has turned by 10 % since the last turning point
ext, way = y[0].copy(), np.zeros(cells, np.int8)
turns = np.zeros((n, cells), np.int8)
for f in range(1, n):
    d = y[f] - ext
    dark = np.minimum(y[f], ext) < .8
    up, down = (d >= .1) & dark & (way <= 0), (d <= -.1) & dark & (way >= 0)
    turns[f][up], turns[f][down] = 1, -1
    way[up], way[down] = 1, -1
    go = up | down | ((way > 0) & (y[f] > ext)) | ((way < 0) & (y[f] < ext))
    ext[go] = y[f][go]
total = np.cumsum(np.vstack([np.zeros((1, cells), int), np.abs(turns).astype(int)]), 0)
most = np.array([(total[min(n, f + 60)] - total[f]).max() / 2 for f in range(n)])  # flashes in the second that starts here
bad = np.flatnonzero(most > 3)
print(f"{n} frames; at most {most.max():.1f} flashes in one second (from {most.argmax() / 60:.2f} s; limit 3)", f"TOO FAST from {', '.join(sorted(set(f'{b / 60:.1f}' for b in bad))[:12])} s" if len(bad) else "ok")
sys.exit(bool(len(bad)))
