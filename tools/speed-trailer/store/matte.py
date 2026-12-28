#!/usr/bin/env python3
"""Cuts out what a shot with hide = "matte:..." has filmed: every picture was drawn twice, on white and on black, so how much of the ground shows through is known exactly.
  matte.py <clip> [from second] [seconds]     writes deliverables/trailer-055/art/<clip>/000.png ...: premultiplied RGBA, 60 pictures a second, the whole picture at 1080 x 608"""
import os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image
OUT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", "deliverables", "trailer-055"))
W, H = 1920, 1080


def main(clip, start=0.0, seconds=99.0):
    w, h = 1080, 608
    os.makedirs(f"{OUT}/art/{clip}", exist_ok=True)
    pool = ThreadPoolExecutor(6)
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", f"{OUT}/clips/{clip}.mp4", "-vf", f"scale={w}:{h}:flags=area", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE, bufsize=w * h * 3)
    got, k = 0, 0
    while True:
        a, b = p.stdout.read(w * h * 3), p.stdout.read(w * h * 3)
        if len(b) < w * h * 3:
            break
        t = k / 60
        k += 1
        if t < start or t >= start + seconds:
            continue
        white, black = [np.frombuffer(x, np.uint8).reshape(h, w, 3).astype(np.float32) for x in (a, b)]
        alpha = np.clip(1 - (white - black).mean(2) / 255, 0, 1)
        alpha[alpha < .02] = 0
        im = np.dstack([black * (alpha > 0)[..., None], alpha * 255]).astype(np.uint8)
        pool.submit(Image.fromarray(im).save, f"{OUT}/art/{clip}/{got:03d}.png", compress_level=1)
        got += 1
    pool.shutdown()
    print(clip, got, "pictures")


if __name__ == "__main__":
    main(sys.argv[1], *map(float, sys.argv[2:]))
