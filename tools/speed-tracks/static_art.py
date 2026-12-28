"""Painted pictures for STATIC, all drawn here: slate cliffs, wind-combed moor, ink clouds, storm sea, the radio skull and its friends, the sky.
Zine rules: ink outline, few flat colors, halftone dots, worn paint. No words, no numbers, no logos."""
import hashlib
import inspect
import math
import multiprocessing
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

from mapforge import noise as nz, texgen as tg

INK, BONE, YELLOW, VIOLET, LILAC, RED, SLATE, STRIKE, PLANKTON, AMBER = "#0d0b16", "#ece3cb", "#ffd92e", "#7a4fe0", "#b9a6ff", "#ff3d2e", "#2b2742", "#f3f0ff", "#38ffd0", "#ffb45a"
PM, SIZE = 100.0, 2048                                                       # atlas pictures carry UVs times PM with tile = PM: the preview then picks the right mip


def rev(fn):
    """Changes when this picture's code changes, so the texture cache cannot serve an old one (and keeps the others)."""
    src = open(__file__).read(); mark = "# what the headland " + "is made of"; return hashlib.sha1((src.split(mark)[0] if fn is pictures else inspect.getsource(fn)).encode()).hexdigest()[:10]


def _c(h, k=1.0, a=255):
    return tuple(int(min(255, 255 * v * k)) for v in tg.rgb(h)[:3]) + (a,)


class Sheet(object):
    """A see-through sheet. Units: x 0..1 across, y 0..h/w down. Drawn at `ss` times the size."""

    def __init__(self, w, h, bg=None, ss=3):
        self.w, self.h, self.k, self.H = w, h, ss * w, h / w; self.im = Image.new("RGBA", (w * ss, h * ss), _c(bg) if bg else (0, 0, 0, 0)); self.d = ImageDraw.Draw(self.im)

    def pts(self, p):
        return [(float(x) * self.k, float(y) * self.k) for x, y in p]

    def poly(self, p, fill, line=None, width=0.012):
        q = self.pts(p)
        if fill:
            self.d.polygon(q, fill=_c(fill) if fill != "cut" else (0, 0, 0, 0))
        if line:
            self.d.line(q + q[:2], fill=_c(line), width=int(width * self.k), joint="curve")

    def oval(self, x, y, rx, ry, fill, line=None, width=0.012, turn=0.0, a0=0, a1=360, n=64):
        a = np.radians(np.linspace(a0, a1, n, endpoint=a1 - a0 < 360)); c, s = math.cos(turn), math.sin(turn); u, v = np.cos(a) * rx, np.sin(a) * ry; self.poly(np.stack([x + u * c - v * s, y + u * s + v * c], 1), fill, line, width)

    def line(self, p, fill, width, w1=None):
        """A brush stroke with round ends that can taper."""
        p = np.asarray(p, float); d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]); n = max(2, int(d[-1] / 0.004)); u = np.linspace(0, d[-1], n); x, y = np.interp(u, d, p[:, 0]), np.interp(u, d, p[:, 1]); w = np.linspace(width, width if w1 is None else w1, n) * self.k / 2; f = _c(fill) if fill != "cut" else (0, 0, 0, 0)
        for a, b, r in zip(x * self.k, y * self.k, w):
            self.d.ellipse([a - r, b - r, a + r, b + r], fill=f)

    def box(self, x, y, w, h, r, fill, line=None, width=0.012):
        q = [v * self.k for v in (x, y, x + w, y + h)]; self.d.rounded_rectangle(q, r * self.k, fill=_c(fill) if fill else None, outline=_c(line) if line else None, width=int(width * self.k))

    def dots(self, x0, y0, x1, y1, fill, pitch=0.02, r0=0.0, r1=0.5, axis="y", mask=None, on=False):
        """Halftone: dots that grow from r0 to r1 (in pitches) along the axis. on: only where there is paint already."""
        f = _c(fill) if fill != "cut" else (0, 0, 0, 0); under = np.asarray(self.im)[..., 3] > 0 if on else None
        for j in range(int((y1 - y0) / pitch) + 1):
            y = y0 + (j + 0.5) * pitch
            for i in range(int((x1 - x0) / pitch) + 1):
                x = x0 + (i + 0.5 * (j % 2)) * pitch; u = (y - y0) / max(y1 - y0, 1e-6) if axis == "y" else (x - x0) / max(x1 - x0, 1e-6); r = pitch * (r0 + (r1 - r0) * min(max(u, 0), 1))
                if r < pitch * 0.06 or (mask is not None and not mask(x, y)) or (on and not under[min(int(y * self.k), under.shape[0] - 1), min(int(x * self.k), under.shape[1] - 1)]):
                    continue
                self.d.ellipse([(x - r) * self.k, (y - r) * self.k, (x + r) * self.k, (y + r) * self.k], fill=f)

    def done(self):
        a = np.asarray(self.im.resize((self.w, self.h), Image.LANCZOS), float) / 255.0; return a


def bleed(a):
    """Colors run on under the see-through parts, so the edges carry no dark fringe."""
    c, w = a[..., :3] * a[..., 3:4], a[..., 3:4].copy(); out, have = a[..., :3].copy(), (a[..., 3:4] > 0.02).astype(float); lv = [(c, w)]
    while min(lv[-1][0].shape[:2]) > 2:
        c, w = lv[-1]; lv.append(tuple((q[::2, ::2] + q[1::2, ::2] + q[::2, 1::2] + q[1::2, 1::2]) / 4 for q in (c, w)))
    c, w = lv[-1]
    for c1, w1 in lv[-2::-1]:
        c = c1 + c.repeat(2, 0).repeat(2, 1) * (1 - np.minimum(w1 * 4, 1)); w = w1 + w.repeat(2, 0).repeat(2, 1) * (1 - np.minimum(w1 * 4, 1))
    fill = c / np.maximum(w, 1e-5); r = a.copy(); r[..., :3] = out * have + fill * (1 - have); return r


def worn(a, seed, amount=0.3):
    """Paint that has seen many winters: thin scratches and flakes, no holes."""
    h, w = a.shape[:2]; n = max(h, w); n = 2 ** int(math.ceil(math.log2(n))); f = nz.tile_fbm(n, 6, 5, seed=seed, warp=0.8)[:h, :w] * 0.5 + 0.5; g = nz.tile_fbm(n, 30, 3, seed=seed + 1)[:h, :w] * 0.5 + 0.5; v = 0.65 * f + 0.35 * g; k = np.quantile(v, 1 - 0.22 * amount)
    off = tg.smooth(k, k + 0.02, v)[..., None]; r = a.copy(); r[..., :3] = a[..., :3] * (0.82 + 0.24 * f[..., None]) * (1 - 0.55 * off) + tg.rgb("#4a4456")[:3] * 0.55 * off; return r


BOLT = np.array([(0.52, 0.0), (0.16, 0.54), (0.44, 0.50), (0.26, 1.0), (0.84, 0.36), (0.54, 0.40), (0.80, 0.0)])


def bolt(s, x, y, w, h, fill, line=INK, width=0.02, turn=0.0):
    q = (BOLT - 0.5) * [w, h]; c, n = math.cos(turn), math.sin(turn); q = np.stack([x + q[:, 0] * c - q[:, 1] * n, y + q[:, 0] * n + q[:, 1] * c], 1); s.poly(q, fill, line, width)


def burst(s, x, y, r, a, b, n=18, turn=0.0):
    for k in range(n):
        q0, q1 = turn + 2 * math.pi * k / n, turn + 2 * math.pi * (k + 1) / n; s.poly([(x, y), (x + r * math.cos(q0), y + r * math.sin(q0)), (x + r * math.cos(q1), y + r * math.sin(q1))], a if k % 2 else b)


def radio_skull(w, h):
    """The station's face: an old portable radio whose dials are eyes and whose speaker is a grin."""
    s = Sheet(w, h); H = h / w
    for sx, tip in ((-1, (0.10, 0.03)), (1, (0.90, 0.03))):                  # aerial horns
        s.line([(0.5 + sx * 0.24, 0.20), tip], INK, 0.050); s.line([(0.5 + sx * 0.24, 0.20), tip], BONE, 0.022); s.oval(*tip, 0.030, 0.030, RED, INK, 0.012)
    s.box(0.06, 0.16, 0.88, H - 0.19, 0.13, BONE, INK, 0.034); s.dots(0.52, 0.18, 0.92, H - 0.05, "#a598c8", 0.024, 0.0, 0.62, "x", lambda x, y: 0.095 < x < 0.905 and 0.20 < y < H - 0.075)
    for sx, turn, iris in ((-1, -0.5, YELLOW), (1, 0.75, YELLOW)):
        x, y = 0.5 + sx * 0.205, 0.345; s.oval(x, y, 0.150, 0.150, INK); s.oval(x, y, 0.118, 0.118, iris)
        for k in range(12):
            q = 2 * math.pi * k / 12; s.line([(x + 0.090 * math.cos(q), y + 0.090 * math.sin(q)), (x + 0.108 * math.cos(q), y + 0.108 * math.sin(q))], INK, 0.010)
        s.oval(x, y, 0.040, 0.040, INK); s.line([(x, y), (x + 0.085 * math.sin(turn), y - 0.085 * math.cos(turn))], RED, 0.020)
    s.line([(0.145, 0.225), (0.41, 0.265)], INK, 0.034); s.line([(0.855, 0.225), (0.59, 0.265)], INK, 0.034); s.poly([(0.5, 0.42), (0.545, 0.50), (0.455, 0.50)], INK)
    y0, y1 = 0.555, H - 0.095; s.box(0.155, y0, 0.69, y1 - y0, 0.05, INK)
    for k in range(9):
        x = 0.183 + 0.0725 * k; m = (y0 + y1) / 2 + (0.010 if k % 2 else -0.006); s.box(x, y0 + 0.022, 0.056, m - y0 - 0.030, 0.012, BONE); s.box(x, m + 0.010, 0.056, y1 - m - 0.032, 0.012, BONE)
    return worn(s.done(), 3, 0.4)


def dish_face(w, h, k):
    """What the pirates painted on their dishes."""
    s = Sheet(w, h); s.oval(0.5, 0.5, 0.495, 0.495, INK); r = 0.475
    if k == 0:                                                               # a spiral that sends
        s.oval(0.5, 0.5, r, r, BONE); a = np.linspace(0.3, 3.2 * 2 * math.pi, 420); q = r * (a / a[-1]) ** 0.9
        for i in range(len(a) - 1):
            wd = 0.012 + 0.048 * i / len(a); s.line([(0.5 + q[i] * math.cos(a[i]) * 0.93, 0.5 + q[i] * math.sin(a[i]) * 0.93), (0.5 + q[i + 1] * math.cos(a[i + 1]) * 0.93, 0.5 + q[i + 1] * math.sin(a[i + 1]) * 0.93)], VIOLET, wd)
        s.oval(0.5, 0.5, 0.075, 0.075, RED, INK, 0.014)
    elif k == 1:                                                             # sun rays and a bolt
        for i in range(22):
            q0, q1 = 2 * math.pi * i / 22, 2 * math.pi * (i + 1) / 22; s.poly([(0.5, 0.5), (0.5 + r * math.cos(q0), 0.5 + r * math.sin(q0)), (0.5 + r * math.cos(q1), 0.5 + r * math.sin(q1))], YELLOW if i % 2 else INK)
        s.oval(0.5, 0.5, 0.27, 0.27, BONE, INK, 0.02); bolt(s, 0.5, 0.5, 0.32, 0.48, RED, INK, 0.018)
    else:                                                                    # an eye that has not slept
        s.oval(0.5, 0.5, r, r, "#cfc4f2"); s.dots(0, 0, 1, 1, VIOLET, 0.034, 0.05, 0.56, "y", lambda x, y: (x - 0.5) ** 2 + (y - 0.5) ** 2 < 0.45 ** 2)
        a = np.linspace(0, math.pi, 30); lid = np.concatenate([np.stack([0.5 - 0.41 * np.cos(a), 0.5 - 0.25 * np.sin(a)], 1), np.stack([0.5 + 0.41 * np.cos(a), 0.5 + 0.25 * np.sin(a)], 1)]); s.poly(lid, BONE, INK, 0.026); s.oval(0.5, 0.5, 0.185, 0.185, RED, INK, 0.018); s.oval(0.5, 0.5, 0.085, 0.085, INK); s.oval(0.45, 0.44, 0.03, 0.03, STRIKE)
        for q in np.linspace(-0.9, 0.9, 7):
            s.line([(0.5 + 0.40 * math.sin(q), 0.5 - 0.265 * math.cos(q * 1.1)), (0.5 + 0.50 * math.sin(q) * 0.93, 0.5 - 0.365 * math.cos(q * 1.1))], INK, 0.022, 0.008)
    return worn(s.done(), 11 + k, 0.45)


def window(w, h, k):
    """A lit relay hut window and who sits up all night behind it."""
    s = Sheet(w, h, AMBER); H = h / w; s.dots(0, 0, 1, H, "#ff8a2e", 0.05, 0.05, 0.60)
    if k == 0:                                                               # the one who talks all night
        s.poly([(0.20, H), (0.27, 0.70 * H), (0.42, 0.60 * H), (0.64, 0.60 * H), (0.78, 0.72 * H), (0.84, H)], INK); s.oval(0.53, 0.42 * H, 0.145, 0.18, INK); s.oval(0.53, 0.40 * H, 0.21, 0.23, None, INK, 0.04, a0=180, a1=360); s.oval(0.34, 0.44 * H, 0.05, 0.085, RED, INK, 0.014); s.oval(0.72, 0.44 * H, 0.05, 0.085, RED, INK, 0.014)
        s.line([(0.04, 0.96 * H), (0.12, 0.60 * H), (0.30, 0.54 * H)], INK, 0.03); s.oval(0.335, 0.54 * H, 0.055, 0.045, INK)
    elif k == 1:                                                             # tape machine, turning
        s.box(0.08, 0.16 * H, 0.84, 0.74 * H, 0.04, INK)
        for x in (0.31, 0.69):
            s.oval(x, 0.44 * H, 0.17, 0.17, BONE); s.oval(x, 0.44 * H, 0.05, 0.05, INK)
            for q in range(3):
                a = 2.1 * q + x; s.oval(x + 0.10 * math.cos(a), 0.44 * H + 0.10 * math.sin(a), 0.036, 0.036, INK)
        s.box(0.2, 0.72 * H, 0.24, 0.08, 0.01, RED); s.box(0.56, 0.72 * H, 0.24, 0.08, 0.01, YELLOW)
    elif k == 2:                                                             # a cat, a plant, a mug
        s.poly([(0.0, H), (0.0, 0.84 * H), (1, 0.84 * H), (1, H)], INK); s.oval(0.36, 0.70 * H, 0.15, 0.17, INK); s.oval(0.36, 0.44 * H, 0.115, 0.10, INK); s.poly([(0.25, 0.42 * H), (0.265, 0.25 * H), (0.35, 0.36 * H)], INK); s.poly([(0.47, 0.42 * H), (0.455, 0.25 * H), (0.37, 0.36 * H)], INK); s.line([(0.48, 0.82 * H), (0.62, 0.74 * H), (0.60, 0.60 * H)], INK, 0.045)
        s.oval(0.32, 0.44 * H, 0.022, 0.026, YELLOW); s.oval(0.40, 0.44 * H, 0.022, 0.026, YELLOW)
        for q in np.linspace(-0.8, 0.8, 5):
            s.line([(0.80, 0.84 * H), (0.80 + 0.13 * math.sin(q), 0.84 * H - 0.36 * math.cos(q))], INK, 0.05, 0.012)
    else:                                                                    # two at the desk, one with a guitar
        for x, r in ((0.30, 0.12), (0.70, 0.11)):
            s.poly([(x - 0.20, H), (x - 0.13, 0.62 * H), (x + 0.13, 0.62 * H), (x + 0.20, H)], INK); s.oval(x, 0.46 * H, r, r * 1.2, INK)
        for q in np.linspace(-0.6, 0.6, 5):
            s.line([(0.70, 0.40 * H), (0.70 + 0.12 * math.sin(q), 0.40 * H - 0.21 * math.cos(q))], INK, 0.045, 0.01)
        s.line([(0.16, 0.90 * H), (0.62, 0.66 * H)], RED, 0.05)
    s.line([(0.5, 0), (0.5, H)], INK, 0.03); s.line([(0, 0.5 * H), (1, 0.5 * H)], INK, 0.03); s.box(0, 0, 1, H, 0.0, None, INK, 0.05); return s.done()


def poster(w, h, k):
    H = h / w; s = Sheet(w, h, (YELLOW, VIOLET, BONE, RED)[k])
    if k == 0:
        burst(s, 0.5, 0.56 * H, 1.2, YELLOW, "#f09a1c", 24); bolt(s, 0.5, 0.54 * H, 0.60, 0.92 * H, INK, None)
    elif k == 1:
        s.dots(0, 0, 1, H, INK, 0.055, 0.05, 0.6); s.poly([(0.42, H), (0.485, 0.30 * H), (0.515, 0.30 * H), (0.58, H)], BONE, INK, 0.02)
        for r in (0.13, 0.24, 0.35):
            for a in (180, 0):
                s.oval(0.5, 0.27 * H, r, r, None, YELLOW, 0.045, a0=a - 42, a1=a + 42)
        s.oval(0.5, 0.27 * H, 0.05, 0.05, RED, INK, 0.018)
    elif k == 2:
        s.dots(0, 0, 1, H, LILAC, 0.06, 0.6, 0.05); s.oval(0.5, 0.42 * H, 0.31, 0.30, INK); s.poly([(0.32, 0.55 * H), (0.68, 0.55 * H), (0.63, 0.78 * H), (0.37, 0.78 * H)], INK); s.oval(0.385, 0.42 * H, 0.085, 0.10, YELLOW); s.oval(0.615, 0.42 * H, 0.085, 0.10, YELLOW); s.oval(0.16, 0.44 * H, 0.09, 0.15, RED, INK, 0.02); s.oval(0.84, 0.44 * H, 0.09, 0.15, RED, INK, 0.02); s.oval(0.5, 0.42 * H, 0.38, 0.42, None, RED, 0.055, a0=195, a1=345)
        for q in range(4):
            s.line([(0.41 + 0.06 * q, 0.62 * H), (0.41 + 0.06 * q, 0.75 * H)], BONE, 0.022)
    else:
        for q in range(9):
            a = np.linspace(0, 1.35 * math.pi, 40); r = 0.92 - 0.10 * q; s.line(np.stack([0.30 + r * 0.72 * np.cos(math.pi * 0.95 + a) + 0.22, 0.62 * H + r * 0.72 * np.sin(math.pi * 0.95 + a)], 1), (INK, BONE)[q % 2], 0.085, 0.03)
        s.oval(0.62, 0.62 * H, 0.10, 0.10, YELLOW, INK, 0.02)
    s.box(0, 0, 1, H, 0.0, None, BONE if k != 2 else INK, 0.05); return worn(s.done(), 21 + k, 0.5)


def flag(w, h):
    """Black flag, torn at the end: the radio skull's bones are two bolts."""
    s = Sheet(w, h); H = h / w; r = np.random.default_rng(4); end = [(0.93 + 0.07 * (i % 2) - r.uniform(0, 0.05), H * i / 10) for i in range(11)]; s.poly([(0, 0)] + end + [(0, H)], INK, BONE, 0.012)
    bolt(s, 0.46, 0.5 * H, 0.26, H * 1.05, YELLOW, None, turn=0.85); bolt(s, 0.46, 0.5 * H, 0.26, H * 1.05, YELLOW, None, turn=-0.85); s.oval(0.46, 0.45 * H, 0.155, 0.15, BONE, INK, 0.02); s.poly([(0.375, 0.55 * H), (0.545, 0.55 * H), (0.525, 0.78 * H), (0.395, 0.78 * H)], BONE, INK, 0.014); s.oval(0.40, 0.46 * H, 0.043, 0.05, INK); s.oval(0.52, 0.46 * H, 0.043, 0.05, INK)
    for q in range(3):
        s.line([(0.43 + 0.03 * q, 0.64 * H), (0.43 + 0.03 * q, 0.75 * H)], INK, 0.009)
    return worn(s.done(), 31, 0.4)


def bow_face(w, h):
    """Shark grin for the bow of the relay ship: nose to the right."""
    s = Sheet(w, h); H = h / w; x = np.linspace(0.05, 0.97, 30); top = 0.60 * H - 0.32 * H * ((x - 0.05) / 0.92) ** 1.5; low = 0.74 * H + 0.20 * H * np.sin((x - 0.05) / 0.92 * math.pi) - 0.38 * H * ((x - 0.05) / 0.92) ** 1.7
    s.poly(np.concatenate([np.stack([x, top], 1), np.stack([x, low], 1)[::-1]]), RED, INK, 0.022); f = lambda v, y: np.interp(v, x, y)  # noqa: E731
    for k in range(12):
        a, b = 0.09 + 0.070 * k, 0.09 + 0.070 * (k + 1); m = (a + b) / 2; d = f(m, low) - f(m, top); s.poly([(a, f(a, top)), (b, f(b, top)), (m, f(m, top) + 0.56 * d)], BONE, INK, 0.007); s.poly([(a + 0.035, f(a + 0.035, low)), (b + 0.02, f(b + 0.02, low)), (m + 0.03, f(m + 0.03, low) - 0.46 * d)], BONE, INK, 0.007)
    s.oval(0.60, 0.17 * H, 0.105, 0.125, INK, turn=-0.25); s.oval(0.605, 0.175 * H, 0.080, 0.095, YELLOW, turn=-0.25); s.oval(0.635, 0.19 * H, 0.030, 0.060, INK, turn=-0.25); s.line([(0.46, 0.0), (0.72, 0.12 * H)], INK, 0.040, 0.02)
    for q in range(3):
        s.line([(0.02, (0.20 + 0.12 * q) * H), (0.24 - 0.03 * q, (0.22 + 0.11 * q) * H)], INK, 0.03, 0.006)
    return worn(s.done(), 41, 0.5)


def dial(w, h):
    """The long tuning scale over the studio window: ticks and a red needle, no figures."""
    s = Sheet(w, h, "#2a1a10"); H = h / w; s.box(0.006, 0.006, 0.988, H - 0.012, 0.02, AMBER, INK, 0.010); s.dots(0.01, 0.01, 0.99, H - 0.01, "#ff8a2e", 0.018, 0.0, 0.5)
    for k in range(41):
        x = 0.04 + 0.023 * k; s.line([(x, 0.18 * H), (x, (0.58 if k % 5 == 0 else 0.38) * H)], INK, 0.0060 if k % 5 == 0 else 0.004)
    s.line([(0.03, 0.72 * H), (0.97, 0.72 * H)], INK, 0.005); s.poly([(0.612, 0.05 * H), (0.628, 0.05 * H), (0.624, 0.95 * H), (0.616, 0.95 * H)], RED, INK, 0.003); return s.done()


def speaker(w, h):
    s = Sheet(w, h, INK); s.box(0.02, 0.02, 0.96, 0.96, 0.08, "#342c50", INK, 0.02)
    for r, c in ((0.44, INK), (0.41, "#58498a"), (0.33, INK), (0.31, "#3a3160"), (0.15, INK), (0.13, YELLOW)):
        s.oval(0.5, 0.5, r, r, c)
    s.dots(0.18, 0.18, 0.82, 0.82, INK, 0.05, 0.4, 0.05, "x", lambda x, y: 0.15 ** 2 < (x - 0.5) ** 2 + (y - 0.5) ** 2 < 0.30 ** 2)
    for a in (45, 135, 225, 315):
        s.oval(0.5 + 0.56 * math.cos(math.radians(a)) * 0.98, 0.5 + 0.56 * math.sin(math.radians(a)) * 0.98 * 0.98, 0.022, 0.022, BONE)
    return s.done()


def tree(w, h):
    """A thorn tree that has only ever known one wind."""
    s = Sheet(w, h); H = h / w; r = np.random.default_rng(6)

    def go(x, y, a, L, wd, n):
        p = [(x, y)]
        for _ in range(4):
            a += (0.10 - a) * 0.16; x += L / 4 * math.cos(a); y -= L / 4 * math.sin(a); p.append((x, y))
        s.line(p, INK, wd, wd * 0.62)
        if n:
            for q in range(3 if n > 2 else 2):
                go(x, y, a + r.uniform(-0.62, 0.70), L * r.uniform(0.62, 0.84), wd * 0.60, n - 1)
    go(0.16, H, 1.45, 0.34, 0.060, 5); return s.done()


def tuft(w, h):
    s = Sheet(w, h); H = h / w; r = np.random.default_rng(8)
    for k in range(46):
        x = r.uniform(0.10, 0.62); L = r.uniform(0.35, 0.95) * H; b = r.uniform(0.15, 0.55); y = np.linspace(0, 1, 7); s.line(np.stack([x + b * y ** 1.8 * 0.55, H - L * y], 1), ("#6a6440", "#8f8a55", "#3d3a34", "#b5ad6a")[k % 4], 0.022, 0.004)
    return s.done()


def foam(w, h):
    """Lace of foam that a wave leaves: dense along the top edge, torn below."""
    y, x = np.mgrid[0:h, 0:w] / h; n = 512; a = nz.tile_worley(n, 14, 5)[0]; b = tg.n01(n, 4, 4, 9, warp=0.9); a = np.tile(a, (1, w // n + 1))[:h, :w] if h <= n else a; b = np.tile(b, (1, w // n + 1))[:h, :w]; hole = tg.smooth(0.30, 0.42, a + 0.30 * (b - 0.5) - 0.45 * (y - 0.32)); edge = tg.smooth(1.0, 0.84, y + 0.35 * (b - 0.5)) * tg.smooth(0.0, 0.05, y + 0.12 * (b - 0.4)); x = x * h / w; edge = edge * tg.smooth(0, 0.03, x) * tg.smooth(1, 0.97, x)
    lace = np.clip(1 - hole + tg.smooth(0.34, 0.16, y + 0.2 * (b - 0.5)), 0, 1) * edge; r = np.ones((h, w, 4)); r[..., :3] = tg.rgb("#dcd6f0")[:3] * (0.82 + 0.25 * b[..., None]); r[..., 3] = lace; return r


def rail(w, h):
    s = Sheet(w, h); H = h / w
    for k in range(5):
        s.poly([(0.004 + 0.246 * k, 0), (0.014 + 0.246 * k, 0), (0.014 + 0.246 * k, H), (0.004 + 0.246 * k, H)], BONE)
    for y in (0.05, 0.36, 0.67):
        s.poly([(0, y * H), (1, y * H), (1, (y + 0.10) * H), (0, (y + 0.10) * H)], BONE)
    return s.done()


def stripes(w, h):
    s = Sheet(w, h, YELLOW); H = h / w
    for k in range(-1, 9):
        s.poly([(k * 0.25, H), (k * 0.25 + 0.125, H), (k * 0.25 + 0.125 + H, 0), (k * 0.25 + H, 0)], INK)
    return worn(s.done(), 51, 0.6)


def waves(w, h):
    """The sign of the station: a red dot and what it sends."""
    s = Sheet(w, h, INK); s.oval(0.5, 0.5, 0.47, 0.47, INK, BONE, 0.03)
    for r in (0.14, 0.25, 0.36):
        for a in (0, 180):
            s.oval(0.5, 0.5, r, r, None, YELLOW, 0.05, a0=a - 48, a1=a + 48)
    s.oval(0.5, 0.5, 0.07, 0.07, RED); s.poly([(0.475, 0.58), (0.525, 0.58), (0.57, 0.93), (0.43, 0.93)], BONE); return s.done()


def door(w, h):
    s = Sheet(w, h, "#5a2b2e"); H = h / w
    for k in range(5):
        s.line([(0.1 + 0.2 * k, 0), (0.1 + 0.2 * k, H)], INK, 0.02)
    s.box(0, 0, 1, H, 0, None, INK, 0.07); bolt(s, 0.5, 0.36 * H, 0.5, 0.42 * H, YELLOW, INK, 0.03); s.oval(0.82, 0.55 * H, 0.05, 0.05, BONE, INK, 0.02); return worn(s.done(), 61, 0.6)


def smooth(p, n=12):
    """A soft curve through the given points."""
    p = np.asarray(p, float); q = np.concatenate([[2 * p[0] - p[1]], p, [2 * p[-1] - p[-2]]]); u = np.arange(n)[:, None] / n; out = [0.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u ** 2 + (3 * b - a - 3 * c + d) * u ** 3) for a, b, c, d in zip(q[:-3], q[1:-2], q[2:-1], q[3:])]; return np.concatenate(out + [p[-1:]])


def breaker(w, h):
    """A great wave cut like a wood block: it rises on the left and grabs to the right with claws of foam."""
    s = Sheet(w, h); H = h / w; r = np.random.default_rng(8); back = smooth(np.array([(0.03, 1.0), (0.05, 0.80), (0.10, 0.57), (0.21, 0.34), (0.38, 0.17), (0.58, 0.09), (0.77, 0.12), (0.90, 0.235)]) * [1, H], 14); face = smooth(np.array([(0.84, 1.0), (0.735, 0.88), (0.655, 0.72), (0.615, 0.56), (0.625, 0.42), (0.69, 0.315), (0.79, 0.255), (0.90, 0.235)]) * [1, H], 14)
    s.poly(np.concatenate([back, face[::-1]]), "#33289a", INK, 0.03)
    for k, u in enumerate(np.linspace(0.10, 0.90, 9)):                       # the water runs up its back in stripes
        q = back + (face - back) * u; n = int(len(q) * (0.93 - 0.30 * abs(u - 0.5))); a = int(n * r.uniform(0.0, 0.18)); s.line(q[a:n], ("#7f63f0", "#17104a", "#a894ff")[k % 3], (0.034, 0.026, 0.018)[k % 3], 0.006)
    s.dots(0.0, 0.5 * H, 0.9, H, INK, 0.022, 0.0, 0.40, on=True)
    m = len(back); cap = back[int(m * 0.40):]; inn = cap + np.stack([np.linspace(0.02, 0.0, len(cap)), np.linspace(0.035, 0.02, len(cap))], 1) * [1, H] + (face[int(m * 0.40):] - cap) * (0.10 + 0.12 * np.sin(np.linspace(0, 14, len(cap))) ** 2)[:, None]; s.poly(np.concatenate([cap, inn[::-1]]), BONE, INK, 0.012)
    for k, u in enumerate(np.linspace(0.45, 1.0, 13)):                       # knuckles of foam along the crest
        x, y = back[min(int(u * m), m - 1)]; q = 0.030 + 0.016 * r.random(); s.oval(x - 0.004, y + 0.006, q, q, BONE, INK, 0.010)
    for k, u in enumerate(np.linspace(0.45, 1.0, 13)):
        x, y = back[min(int(u * m), m - 1)]; s.oval(x + 0.004, y + 0.016, 0.026, 0.024, BONE)
    for k, (u, ln, a) in enumerate(((1.0, 0.150, 1.35), (0.985, 0.120, 0.75), (0.95, 0.135, 1.75), (0.90, 0.120, 1.95), (0.85, 0.105, 2.05), (0.79, 0.095, 2.0), (0.73, 0.085, 1.9))):      # claws
        x, y = face[min(int(u * m), m - 1)]; y -= 0.02 * H; c = np.array([(x, y), (x + 0.55 * ln * math.cos(a), y + 0.55 * ln * math.sin(a)), (x + ln * math.cos(a + 0.35), y + ln * math.sin(a + 0.35)), (x + 0.95 * ln * math.cos(a + 0.75), y + 1.02 * ln * math.sin(a + 0.75))]); c = smooth(c, 8); s.line(c, INK, 0.066, 0.016); s.line(c, BONE, 0.046, 0.005)
        for e in (-0.5, 0.45):
            j = c[len(c) // 2]; d = np.array([j, j + ln * 0.42 * np.array([math.cos(a + e + 0.3), math.sin(a + e + 0.3)])]); s.line(d, INK, 0.036, 0.012); s.line(d, BONE, 0.020, 0.004)
    for k in range(26):                                                      # spray
        x, y, q = r.uniform(0.55, 0.99), r.uniform(0.0, 0.20) * H, r.uniform(0.006, 0.016)
        if y < 0.07 * H + 0.35 * max(x - 0.72, 0) * H:
            s.oval(x, y, q + 0.007, q + 0.007, INK); s.oval(x, y, q, q, BONE)
    for k in range(9):                                                       # torn foam at the foot
        x = 0.05 + 0.095 * k; q = r.uniform(0.035, 0.06); s.oval(x, H * 0.985, q, q * 0.8, BONE, INK, 0.010)
    return worn(s.done(), 71, 0.25)


CELLS = [("breaker", 640, 860), ("skull", 640, 560), ("bow", 860, 470), ("dish0", 420, 420), ("dish1", 420, 420), ("dish2", 420, 420), ("flag", 400, 270), ("dial", 900, 130), ("speaker", 220, 220), ("tree", 420, 330), ("tuft", 220, 130), ("foam", 1024, 210), ("rail", 512, 100), ("stripes", 512, 64), ("waves", 260, 260), ("door", 130, 240)] + \
    [("win%d" % k, 240, 220) for k in range(4)] + [("post%d" % k, 210, 290) for k in range(4)]


def _pack():
    """Tallest first, each at the highest free place, 6 px between neighbors."""
    at, top = {}, np.full(SIZE, 3)
    for name, w, h in sorted(CELLS, key=lambda c: (-c[2], -c[1])):
        best = min((int(top[x:x + w + 6].max()), x) for x in range(3, SIZE - w - 2, 4)); y, x = best
        if y + h + 3 > SIZE:
            raise SystemExit("the picture sheet is full at %s (y %d)" % (name, y))
        at[name] = (x, y, w, h); top[x:x + w + 6] = y + h + 6
    return at


AT = _pack()


def cell(name, inset=1.0):
    """(u0, v0, u1, v1) of a picture, v up, times PM."""
    x, y, w, h = AT[name]; return ((x + inset) / SIZE * PM, (1 - (y + h - inset) / SIZE) * PM, (x + w - inset) / SIZE * PM, (1 - (y + inset) / SIZE) * PM)


DRAW = dict(breaker=breaker, skull=radio_skull, bow=bow_face, flag=flag, dial=dial, speaker=speaker, tree=tree, tuft=tuft, foam=foam, rail=rail, stripes=stripes, waves=waves, door=door)


def _one(name):
    w, h = AT[name][2:]
    return name, DRAW[name](w, h) if name in DRAW else dict(dish=dish_face, win=window, post=poster)[name[:-1]](w, h, int(name[-1]))


def pictures(size=SIZE, rev=""):
    a = np.zeros((SIZE, SIZE, 4))
    with multiprocessing.get_context("fork").Pool(6) as pool:
        for name, q in pool.imap_unordered(_one, list(AT)):
            x, y, w, h = AT[name]; a[y:y + h, x:x + w] = q
    a = bleed(a); return tg.out(a[..., :3], None, 0.9, alpha=a[..., 3])


# ------------------------------------------------------------------------------------------------
# what the headland is made of
def _steps(v, cuts, tones, soft=0.012):
    """Flat printed tones: v is cut at `cuts`, with a thin soft edge."""
    r = np.full(v.shape, float(tones[0]))
    for c, a in zip(cuts, tones[1:]):
        r = r + (a - r) * tg.smooth(c - soft, c + soft, v)
    return r


def _screen(size, n, dark):
    """A halftone screen turned by 45 degrees: 1 where there is ink. dark = how much ink, 0 to 1."""
    X, Y = nz.grid(size); u, v = (X + Y) * n, (X - Y) * n; d = np.hypot(u - np.floor(u) - 0.5, v - np.floor(v) - 0.5); r = 0.62 * np.sqrt(np.clip(dark, 0, 1)); return tg.smooth(0.05, -0.05, d - r)


def slate(size=1024, rev=""):
    """Broken slate, 30 m a tile, cut like a wood block: slanting beds, flat tones, black splits, white chips, dots in the shade."""
    X, Y = nz.grid(size); w = 0.075 * nz.tile_fbm(size, 2, 5, seed=2) + 0.020 * nz.tile_fbm(size, 9, 5, seed=12); q = (Y + X + w) % 1; r = np.random.default_rng(5); e = np.concatenate([[0], np.cumsum(r.uniform(0.25, 2.0, 15))]); e = e / e[-1]; k = np.clip(np.searchsorted(e, q, side="right") - 1, 0, 14); t = (q - e[k]) / (e[k + 1] - e[k])
    f1, f2, cid = nz.tile_worley(size, 7, 6); n = tg.n01(size, 6, 5, 6, warp=0.9); f = tg.n01(size, 40, 3, 7); face = nz.rand01(k, seed=4); chip = nz.rand01(cid, k, seed=9)
    v = _steps(0.36 * face + 0.30 * chip + 0.46 * n, (0.40, 0.54, 0.68), (0.25, 0.37, 0.50, 0.66)); v = v * (0.93 + 0.14 * f); bed = tg.smooth(0.10, 0.04, t) * tg.smooth(0.30, 0.42, n); split = tg.smooth(0.055, 0.02, f2 - f1) * tg.smooth(0.52, 0.60, tg.n01(size, 5, 4, 15)); gap = np.maximum(bed, split); lip = tg.smooth(0.84, 0.92, t) * tg.smooth(0.46, 0.60, n)
    crack = tg.smooth(0.92, 0.97, nz.tile_ridged(size, 5, 4, seed=9)) * tg.smooth(0.42, 0.55, tg.n01(size, 4, 3, 10)); ink = _screen(size, 48, np.clip((0.42 - v) * 2.4, 0, 0.8)); v = v * (1 - 0.34 * ink); v = v * (1 - 0.78 * np.maximum(gap, crack)) + 0.24 * lip * (1 - gap)
    a = np.dstack([v * 0.97, v * 0.95, v * 1.12]); li = tg.smooth(0.66, 0.70, tg.n01(size, 14, 4, 13, warp=0.4)) * tg.smooth(0.5, 0.62, tg.n01(size, 3, 3, 14)); return tg.out(tg.mix(a, np.ones_like(a) * [0.66, 0.58, 0.34], li * 0.55), 0.5 * v - 0.4 * gap, 0.7, 0, 1 - 0.4 * gap)


def _cuts(size, n, seed, wide, fill=0.8, u0=(0.10, 0.38), taper=1.15):
    """Long strokes of the gouge along x, in n rows, that swell early and run out in a point. 1 where the wood is cut away."""
    q = np.random.default_rng(seed); out = np.zeros((size, size)); x_ = (np.arange(size) + 0.5) / size; wob = 0.5 / n * nz.tile_fbm(size, 3, 3, seed=seed + 1); h_ = int(1.6 * size / n)
    for k in range(n):
        c = (k + 0.5) / n + 0.3 / n * q.uniform(-1, 1); rows = np.arange(int(c * size) - h_, int(c * size) + h_ + 1); y = (rows + 0.5) / size; r = rows % size; x = q.random(); end = x + 1
        while x < end - 0.04:
            L = min(q.uniform(*u0), end - x); t = ((x_ - x) % 1) / L; h = wide * q.uniform(0.45, 1.0)
            if q.random() < fill:
                w = np.where(t < 1, h * np.minimum(np.clip(t / 0.22, 0, 1) ** 0.8, np.clip((1 - t) / 0.78, 0, 1) ** taper), -1.0); d = ((y - c)[:, None] + wob[r]) * n + 0.35 * (t - 0.5)[None] * q.uniform(-1, 1); out[r] = np.maximum(out[r], np.where(t < 1, tg.smooth(0.05, -0.05, np.abs(d) - w), 0))
            x += L * q.uniform(0.70, 1.0)
    return out


def moor(size=1024, rev=""):
    """Combed grass in two inks, 48 m a tile: x runs along the comb, y across it. One broad gold swath, one broad violet one, a narrow pair; each keeps the strokes of the gouge in the other's ink."""
    X, Y = nz.grid(size); w = 0.010 * nz.tile_fbm(size, 3, 4, seed=1) + 0.004 * nz.tile_fbm(size, 11, 2, seed=2); y = (Y + w) % 1; teeth = 0.007 * np.abs((X * 34 + 2 * nz.tile_fbm(size, 5, 2, seed=5)) % 1 - 0.5) * 2; e = np.array([0.0, 0.34, 0.39, 0.45, 0.50, 0.90, 1.0]); k = np.clip(np.searchsorted(e, (y + teeth) % 1, side="right") - 1, 0, 5)
    gold = np.isin(k, (0, 2, 5)); G, V = np.array([0.86, 0.62, 0.20]), np.array([0.30, 0.20, 0.52]); ink = np.array([0.10, 0.06, 0.19]); a = np.where(gold[..., None], G, V); c1, c2 = _cuts(size, 40, 3, 0.30), _cuts(size, 27, 8, 0.26, fill=0.7)
    a = np.where(gold[..., None], a * (1 - c1[..., None]) + np.array([0.52, 0.30, 0.24]) * c1[..., None], a * (1 - c2[..., None]) + np.array([0.52, 0.38, 0.80]) * c2[..., None]); hi = _cuts(size, 23, 12, 0.13, fill=0.45); a = np.where(gold[..., None], a * (1 - hi[..., None]) + np.array([1.0, 0.86, 0.46]) * hi[..., None], a)
    d = np.min([np.abs((y + teeth - q + 0.5) % 1 - 0.5) for q in e[:-1]], 0); line = tg.smooth(0.0062, 0.0042, d); a = a * (1 - line[..., None]) + ink * line[..., None]; shade = _screen(size, 72, np.where(gold, 0, 0.42 * tg.smooth(0.20, 0.0, (y - 0.50) % 1))); return tg.out(a * (1 - 0.35 * shade[..., None]), None, 0.9)


def cloud(size=1024, rev=""):
    """Storm cloud cut out of paper, 260 m a tile: rows of fat bellies that hang over each other, black edge, pale lip, dots in the shade. Light gray, the vertex color paints it."""
    x = (np.arange(size) + 0.5) / size; Y = x[:, None]; a = np.full((size, size), 0.80); N = 5; two = 2 * math.pi
    for k in range(N + 2, -3, -1):                                           # the row on top is drawn last
        q = np.random.default_rng(80 + k % N); m = int(q.integers(4, 6)); kn = np.cumsum(q.uniform(0.6, 1.6, m)); kn = np.concatenate([[0], kn / kn[-1]]); KX, KY = [], []
        for i in range(m):                                                   # one belly: short straight cuts, sometimes a notch that makes two of it
            wd = kn[i + 1] - kn[i]; g = np.sort(np.concatenate([[0.0, 0.04], (np.arange(1, 9) + q.uniform(-0.25, 0.25, 8)) / 9, [0.96]])); sk = q.uniform(0.75, 1.35); dep = np.clip(0.42 * wd, 0.05, 0.13) * q.uniform(0.75, 1.15); dip = q.uniform(0.3, 0.7) if q.random() > 0.4 else 9.0; KX += list(kn[i] + wd * g); KY += list(dep * np.sqrt(np.clip(1 - (2 * g ** sk - 1) ** 2, 0, 1)) * (1 - 0.34 * np.exp(-((g - dip) / 0.08) ** 2)))
        s = q.random(); e = (k + 0.45) / N - 0.055 + np.interp((x + s) % 1, KX + [1.0], KY + [0.0]) + 0.014 * np.sin(two * (x * 2 + q.random())); d = e[None] - Y; up = d > 0; tone = (1.02, 0.70, 0.90, 0.60, 0.80)[k % N]; ink = _screen(size, 40, np.clip(0.55 * (1 - d / 0.095), 0, 0.55)); v = np.full((size, size), tone) * (1 - 0.24 * ink)
        for j, (o, h) in enumerate(((0.045, 0.0062), (0.085, 0.0044))):      # long cuts that follow the edge and run out
            run = np.clip(np.sin(two * (x * q.integers(2, 5) + q.random())) * 1.1 - 0.1 + 0.4 * np.sin(two * (x * 7 + q.random())), 0, 1.1); v = np.where(np.abs(d - (o + 0.006 * np.sin(two * (x * 5 + j * 0.3)))[None]) < (h * run)[None], 1.10, v)
        v = np.where((d > 0.0080) & (d < (0.0185 + 0.0060 * np.sin(two * (x * 7 + q.random())))[None]), 1.31, v); v = np.where(d < 0.0090, 0.05, v); a = np.where(up, v, a)
    a = a * 0.76; soft = (a + np.roll(a, 1, 0) + np.roll(a, 1, 1) + np.roll(a, (1, 1), (0, 1))) / 4; return tg.out(np.dstack([soft * 0.99, soft * 0.95, soft * 1.05]), None, 0.95)


def curl(size=512, rev=""):
    """One round cloud belly as a comic draws it: an ink curl that winds out from the pole. Across = round the pole, down = from the pole (0) to its opposite (1).
    Black line that swells and thins, pale lip outside it, dots that thicken in the shade under the next turn. Light gray, the vertex color paints it."""
    two = 2 * math.pi; x = (np.arange(size) + 0.5) / size; X, Y = np.meshgrid(x, x); wob = 0.10 * np.sin(two * (X * 2 + 0.2)) + 0.07 * np.sin(two * (X * 3 + 0.6)) + 0.03 * np.sin(two * (X * 7 + 0.1)); N = 3.6; ph = Y * N - X + wob * np.clip(Y * 2.4 - 0.1, 0, 1); c = ph % 1; turn = np.floor(ph)
    shade = np.clip((c - 0.50) / 0.50, 0, 1) ** 1.4; v = np.full((size, size), 0.79) - 0.05 * np.clip((c - 0.30) / 0.7, 0, 1); K = 44; gx = X * K; row = np.floor(Y * 26); gy = Y * 26 - row; dx = (gx + 0.5 * (row % 2)) % 1 - 0.5; dy = gy - 0.5
    stretch = np.clip(np.sin(math.pi * Y), 0.25, 1); dot = np.hypot(dx * stretch, dy * 0.95); v = np.where((dot < 0.52 * shade) & (Y > 0.10), 0.56, v)
    thick = (0.085 + 0.055 * np.sin(two * (X * 1 + 0.15)) + 0.02 * np.sin(two * (X * 5 + 0.4))) * np.clip(0.35 + Y * 3.2, 0, 1); lip = thick + 0.085 + 0.045 * np.sin(two * (X * 2 + 0.7)); v = np.where((c > thick) & (c < lip), 1.0, v)
    for o, h, q in ((0.34, 0.017, 3), (0.44, 0.012, 4)):                     # short cuts that follow the curl
        run = np.clip(np.sin(two * (X * q + 0.31 * turn + o)) * 1.3 - 0.35, 0, 1); v = np.where((np.abs(c - o) < h * run) & (Y > 0.12), 0.40, v)
    v = np.where(c < thick, 0.05, v); v = np.where(Y < 0.024 + 0.006 * np.sin(two * (X + 0.3)), 0.05, v); a = np.dstack([v * 0.99, v * 0.95, np.minimum(v * 1.05, 1)]); return tg.out(a, None, 0.95)


def storm_sea(size=1024, rev=""):
    """Black water in a gale, 64 m a tile: long steep crests, ink stripes in their backs, torn foam."""
    X, Y = nz.grid(size); w1 = nz.tile_fbm(size, 3, 4, seed=31); w2 = nz.tile_fbm(size, 8, 3, seed=32); ph = Y * 7 + 0.85 * w1 + 0.30 * w2; c = ph % 1; n = tg.n01(size, 5, 4, 33, warp=0.6); f = tg.n01(size, 26, 3, 34)
    back = tg.smooth(0.0, 0.80, c); v = _steps(back * 0.8 + n * 0.3, (0.30, 0.55, 0.82), (0.055, 0.105, 0.165, 0.25), 0.03); line = tg.smooth(0.10, 0.05, np.abs((c * 5 + 0.35 * f) % 1 - 0.5)) * tg.smooth(0.35, 0.6, c) * tg.smooth(0.42, 0.55, n); v = v * (1 - 0.45 * line)
    cap = tg.smooth(0.84, 0.90, c + 0.10 * (f - 0.5)) * tg.smooth(0.50, 0.60, tg.n01(size, 6, 3, 35)); rag = tg.smooth(0.70, 0.76, tg.n01(size, 9, 5, 36, warp=0.9)) * tg.smooth(0.45, 0.6, f) * tg.smooth(0.55, 0.65, n); k = np.clip(np.maximum(cap, rag * 0.8), 0, 1); a = np.dstack([v * 0.86, v * 0.92, v * 1.45]); return tg.out(tg.mix(a, np.ones_like(a) * [0.72, 0.69, 0.86], k * 0.92), None, 0.3)


def paint_iron(size=512, rev=""):
    """Mast steel, 5 m a tile: thick old paint, chips with rust round them, runs. Neutral, tinted by the vertex color."""
    n = tg.n01(size, 5, 5, 41, warp=0.6); g = tg.n01(size, 24, 4, 42); run = nz.fbm2(nz.grid(size)[0] * 40, nz.grid(size)[1] * 3, 3, seed=43, period=3) * 0.5 + 0.5; v = 0.86 + 0.12 * n + 0.06 * (g - 0.5); a = np.ones((size, size, 3)) * v[..., None]; q = 0.62 * n + 0.38 * g; chip = tg.smooth(0.665, 0.685, q); halo = tg.smooth(0.60, 0.67, q) * (1 - chip)
    a = a * (1 - 0.35 * halo[..., None] * [0.4, 0.8, 1.0]) * (1 - 0.18 * tg.smooth(0.55, 0.75, run)[..., None]); return tg.out(tg.mix(a, np.ones_like(a) * [0.30, 0.17, 0.15], chip), v - 0.4 * chip, 0.7)


def stones(size=512, rev=""):
    """Sea wall: big worn blocks in courses, 10 m a tile."""
    X, Y = nz.grid(size); w = nz.tile_fbm(size, 6, 4, seed=51) * 0.012; r = np.floor((Y + w) * 5); x = (X + 0.5 * (r % 2) / 4 + w) % 1; c = np.floor(x * 4); u, v_ = x * 4 - c, (Y + w) * 5 - r; e = np.minimum(np.minimum(u, 1 - u) * 2.5, np.minimum(v_, 1 - v_) * 2.0); gap = tg.smooth(0.14, 0.05, e); lip = tg.smooth(0.14, 0.22, e) * tg.smooth(0.34, 0.24, e) * (v_ > 0.5); n = tg.n01(size, 8, 5, 52); tone = nz.rand01(r.astype(int) % 5, c.astype(int), seed=53)
    v = _steps(0.5 * tone + 0.5 * n, (0.36, 0.54, 0.70), (0.40, 0.52, 0.62, 0.74)) * (1 - 0.75 * gap) + 0.12 * lip; ink = _screen(size, 32, np.clip((0.56 - v) * 1.4, 0, 0.6)); v = v * (1 - 0.25 * ink); return tg.out(np.dstack([v, v * 0.97, v * 1.06]), v, 0.8)


def tin(size=512, rev=""):
    """Corrugated sheet, 4 m a tile, neutral, with rust at the seams."""
    X, Y = nz.grid(size); c = 0.5 + 0.5 * np.sin(X * 2 * math.pi * 14); n = tg.n01(size, 4, 5, 61, warp=0.5); seam = tg.smooth(0.03, 0.012, np.abs((Y * 2) % 1 - 0.5)); v = 0.42 + 0.52 * c + 0.12 * (n - 0.5); a = np.ones((size, size, 3)) * v[..., None]; ru = np.clip(tg.smooth(0.60, 0.66, n) + 0.8 * seam, 0, 1) * 0.8; return tg.out(tg.mix(a, a * [0.72, 0.40, 0.30], ru), c, 0.8)


def flat_paint(size=256, rev=""):
    n = tg.n01(size, 5, 5, 2); g = tg.n01(size, 40, 2, 3); return tg.out(np.ones((size, size, 3)) * (0.84 + 0.16 * n + 0.06 * (g - 0.5))[..., None], None, 0.9)


# ------------------------------------------------------------------------------------------------ the biggest sky in the game
def sky(path, band_az, moon_az, moon_el, moon_r=8.6, storm=False, W=2048, H=1024):
    """Column 0 looks north (+z), a quarter further is east. Low down: the torn yellow band and banks of cloud. Higher up (seen from above the cloud deck only): night,
    stars like the snow of a dead channel, and the moon with the station's rings running out from it."""
    az = (np.arange(W) + 0.5) / W * 360; el = 90 - (np.arange(H) + 0.5) / H * 180; A, E = np.meshgrid(az, el); a, e = np.radians(A), np.radians(E); D = np.stack([np.sin(a) * np.cos(e), np.sin(e), np.cos(a) * np.cos(e)], 2); c = lambda h: tg.rgb(h)[:3]  # noqa: E731
    ma, me = math.radians(moon_az), math.radians(moon_el); M = np.array([math.sin(ma) * math.cos(me), math.sin(me), math.cos(ma) * math.cos(me)]); far = np.degrees(np.arccos(np.clip(D @ M, -1, 1)))
    z0, z1, z2 = ("#04060f", "#0c1a36", "#173a52") if storm else ("#0a0720", "#241a58", "#4a3590"); up = np.clip(E / 60, 0, 1)[..., None]; C = c(z1) * (1 - tg.smooth(0, 1, up)) + c(z0) * tg.smooth(0, 1, up); low = tg.smooth(26, 2, E)[..., None]; C = C * (1 - 0.8 * low) + c(z2) * 0.8 * low; glow = np.exp(-(far / 24.0) ** 1.2)[..., None]; C = C + c("#8fb4d8" if storm else "#8a78e0") * glow * 0.60
    r = np.random.default_rng(7)                                             # stars: static on a dead channel, thicker in one torn stripe
    stripe = np.exp(-((D @ np.array([0.50, 0.62, 0.60])) / 0.20) ** 2)
    for _ in range(5200):
        x, y, b = r.integers(0, W), int(H / 2 - 40 - 440 * r.random() ** 0.9), r.random()
        if far[y, x] > moon_r + 3 and (b > 0.72 or r.random() < 0.10 + 0.9 * stripe[y, x]):
            C[y:y + 1 + (b > 0.93), x:x + r.integers(1, 5)] += np.array([0.85, 0.80, 1.0]) * (0.18 + 0.75 * b ** 3)
    ring = np.zeros((H, W))                                                  # the station's rings: halftone arcs, thinner and fainter further out
    j = np.floor(far * 1.0); u = np.arctan2(D @ np.array([0, 1.0, 0]) - M[1] * (D @ M), D @ np.array([math.cos(ma), 0, -math.sin(ma)])); q = u / (2 * math.pi) * np.maximum(np.round(2 * math.pi * np.sin(np.radians(np.maximum(j + 0.5, 1))) * 57.3), 6); dd = np.hypot(q - np.floor(q) - 0.5, far - j - 0.5)
    for k, rr in enumerate((13, 19, 26, 34, 43, 53)):
        on = np.abs(j - rr) < 1.4; ring = np.maximum(ring, on * tg.smooth(0.05, -0.05, dd - (0.40 - 0.045 * k)) * (0.85 - 0.12 * k))
    C = C + (c("#9fe8ff" if storm else "#ffe58a") - C) * (ring * tg.smooth(9, 14, E))[..., None] * 0.62
    rx = np.degrees(np.arctan2(D @ np.array([math.cos(ma), 0, -math.sin(ma)]), D @ M)) / moon_r; ry = (E - moon_el) / moon_r; rho = np.hypot(rx, ry); disc = tg.smooth(1.0, 0.97, rho)[..., None]; n = nz.fbm2(rx * 2.2 + 9, ry * 2.2 + 4, 5, seed=8); sea_ = tg.smooth(0.02, 0.10, n + 0.10 * rx); m = np.ones((H, W, 3)) * c("#d8f4ff" if storm else "#fff3cf"); m = m * (1 - 0.17 * sea_)[..., None]
    for cx, cy, cr in ((-0.35, 0.35, 0.16), (0.42, -0.30, 0.20), (0.10, 0.62, 0.09), (-0.50, -0.38, 0.12), (0.62, 0.30, 0.10), (-0.05, -0.68, 0.08)):
        d = np.hypot(rx - cx, ry - cy) / cr; m = m * (1 - 0.20 * tg.smooth(1.0, 0.85, d) + 0.16 * tg.smooth(0.12, 0.04, np.abs(d - 1.0)))[..., None]
    px = 26.0; uu, vv = (rx + ry) * px / 2, (rx - ry) * px / 2; dt = np.hypot(uu - np.floor(uu) - 0.5, vv - np.floor(vv) - 0.5); shade = tg.smooth(0.05, -0.05, dt - 0.62 * np.sqrt(np.clip((rx * 0.75 - ry * 0.65 - 0.05) * 0.75, 0, 0.75))); m = m * (1 - 0.30 * shade)[..., None]; C = C * (1 - disc) + m * disc
    # low down: banks of cloud all round, torn open to yellow in one place
    off = np.abs((A - band_az + 180) % 360 - 180); side = np.exp(-(off / 52.0) ** 2); n1 = nz.fbm3(D[..., 0] * 2.2 + 5, D[..., 1] * 9, D[..., 2] * 2.2, 5, seed=13); n2 = nz.fbm3(D[..., 0] * 7 + 1, D[..., 1] * 30, D[..., 2] * 7, 5, seed=14); bank = 6.6 + 7.5 * n1 + 3.0 * n2 + 5.0 * side; lid = tg.smooth(-0.5, 0.5, bank - E)[..., None]
    bk = c("#0f1c2e" if storm else "#2a2148"); bl = c("#1f3c50" if storm else "#4b3a7c"); t = _steps(np.clip(0.5 + 1.4 * n2 + 0.8 * n1, 0, 1), (0.35, 0.55, 0.75), (0.0, 0.35, 0.7, 1.0), 0.03)[..., None]; C = C * (1 - lid) + (bk * (1 - 0.6 * t) + bl * 0.6 * t) * lid; edge = np.exp(-((bank - E) / 0.5) ** 2)[..., None] * tg.smooth(80, 20, far)[..., None]; ink_ = tg.smooth(0.42, 0.30, np.abs(bank - E - 0.75))[..., None] * tg.smooth(-2, 1, E)[..., None]; C = C + c("#c8bcff") * edge * 0.45; C = C * (1 - ink_) + c("#0b1420" if storm else "#120b28") * ink_
    if not storm:
        tear = 12.5 * side - 2.6 + 6.0 * n1 * side + 3.6 * n2; gap = (tg.smooth(-0.4, 0.4, tear - E) * tg.smooth(0.10, 0.22, side))[..., None]; q = np.clip(E / 13.0, 0, 1)[..., None]; y = c("#ffe45a") * (1 - tg.smooth(0.0, 0.40, q)) + c("#ff9d2a") * tg.smooth(0.0, 0.40, q); y = y * (1 - tg.smooth(0.42, 1.0, q)) + c("#b8406a") * tg.smooth(0.42, 1.0, q); st = nz.fbm3(D[..., 0] * 4, D[..., 1] * 70, D[..., 2] * 4, 4, seed=15); st = tg.smooth(0.10, 0.16, st) * tg.smooth(0.6, 2.5, E)
        rows = 180 / 0.62; rr = E / 180 * rows; jj = np.floor(rr); cc = A / 0.62 + 0.5 * (jj % 2); dots = tg.smooth(0.06, -0.06, np.hypot(cc - np.floor(cc) - 0.5, rr - jj - 0.5) - 0.58 * np.clip(E / 13.0, 0, 1) ** 0.7); y = y * (1 - 0.45 * st[..., None]) * (1 - 0.26 * dots[..., None]); C = C * (1 - gap) + y * gap; rim = np.exp(-((tear - E) / 0.45) ** 2) * tg.smooth(0.12, 0.4, side); C = C + (rim * (E > 0))[..., None] * c("#ffcf60") * 0.5; ink_ = (tg.smooth(0.42, 0.30, np.abs(tear - E + 0.95)) * tg.smooth(0.10, 0.2, side) * (E > 0))[..., None]; C = C * (1 - ink_) + c("#120b28") * ink_
    else:                                                                    # full storm: one pale green slit is all that is left of the day
        tear = 4.2 * side - 1.2 + 2.2 * n1 * side + 2.4 * n2; gap = (tg.smooth(-0.3, 0.3, tear - E) * tg.smooth(0.10, 0.25, side))[..., None]; C = C * (1 - gap) + c("#5fd0c0") * (0.55 + 0.4 * side[..., None]) * gap
    lean = A + 0.55 * E; bnd = nz.fbm3(np.sin(np.radians(lean)) * 7, np.cos(np.radians(lean)) * 7, lean * 0 + 2.2, 4, seed=21); fine = nz.fbm3(np.sin(np.radians(lean)) * 110, np.cos(np.radians(lean)) * 110, lean * 0, 2, seed=23); rain = tg.smooth(0.02, 0.26, bnd) * tg.smooth(11, 3, E) * tg.smooth(-1.5, 0.5, E) * tg.smooth(30, 80, off); C = C * (1 - 0.45 * rain[..., None]) + (c("#2a4058" if storm else "#5a4c86") * (0.8 + 0.8 * fine[..., None])) * 0.45 * rain[..., None]
    fogc = c("#13263a" if storm else "#352b56"); hz = tg.smooth(-0.1, -0.9, E)[..., None]; C = C * (1 - hz) + fogc * hz; os.makedirs(os.path.dirname(path), exist_ok=True); Image.fromarray((np.clip(C, 0, 1) * 255 + 0.5).astype(np.uint8)).save(path); return path


if __name__ == "__main__":                                                  # python3 static_art.py <folder>: look at the sheets
    out = sys.argv[1]; os.makedirs(out, exist_ok=True); im = lambda q, n: Image.fromarray((np.clip(q, 0, 1) * 255).astype(np.uint8)).save(os.path.join(out, n))  # noqa: E731
    if "sky" in sys.argv or len(sys.argv) == 2:
        sky(os.path.join(out, "sky.png"), 342, 148, 17.5); sky(os.path.join(out, "sky-storm.png"), 342, 148, 17.5, storm=True)
    if "pics" in sys.argv or len(sys.argv) == 2:
        a = pictures(); bg = np.array([0.36, 0.33, 0.45]); k = a["alpha"][..., None]; im(a["albedo"] * k + bg * (1 - k), "pictures.png")
    if "stuff" in sys.argv or len(sys.argv) == 2:
        im(np.concatenate([np.concatenate([slate()["albedo"], moor()["albedo"], cloud()["albedo"]], 1), np.concatenate([storm_sea()["albedo"], np.concatenate([np.concatenate([paint_iron()["albedo"], stones()["albedo"]], 1), np.concatenate([tin()["albedo"], tin()["albedo"]], 1)]), np.zeros((1024, 1024, 3))], 1)]), "stuff.png")
