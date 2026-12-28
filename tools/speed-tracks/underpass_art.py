"""Painted pictures for UNDERPASS, all drawn here from polygons: fluorescent creatures on black brick, rooms behind the wall, the train, the sky.
Rules: big flat shapes in five loud paints, ink inside them, halftone where the spray thins out, drips. No words, no numbers, no logos."""
import hashlib
import inspect
import math
import multiprocessing
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

from mapforge import noise as nz, texgen as tg

INK, BONE, PINK, ACID, MINT, ORANGE, COBALT, VIOLET = "#0b0d12", "#f4ecd4", "#ff2a7a", "#dcff28", "#2cffb0", "#ff7a16", "#2f62ff", "#9b48ff"
SODIUM = "#ff9a3c"
PM = 100.0                                                                   # atlas pictures carry UVs times PM with tile = PM: the preview then picks the right mip


def rev(fn):
    """Changes when this picture's code changes, so the texture cache cannot serve an old one (and keeps the others)."""
    src = open(__file__).read(); mark = "# what the drains " + "are made of"; return hashlib.sha1((src.split(mark)[0] if fn in (pictures, eel_body) else inspect.getsource(fn)).encode()).hexdigest()[:10]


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

    def dots(self, x0, y0, x1, y1, fill, pitch=0.02, r0=0.0, r1=0.5, axis="y", mask=None, on=False):
        """Halftone: dots that grow from r0 to r1 (in pitches) along the axis. on: only where there is paint already."""
        under = np.asarray(self.im)[..., 3] > 0 if on else None; f = _c(fill) if fill != "cut" else (0, 0, 0, 0)
        for j in range(int((y1 - y0) / pitch) + 1):
            y = y0 + (j + 0.5) * pitch
            for i in range(int((x1 - x0) / pitch) + 1):
                x = x0 + (i + 0.5 * (j % 2)) * pitch; u = (y - y0) / max(y1 - y0, 1e-6) if axis == "y" else (x - x0) / max(x1 - x0, 1e-6); r = pitch * (r0 + (r1 - r0) * min(max(u, 0), 1))
                if r > pitch * 0.08 and (mask is None or mask(x, y)) and (under is None or all(0 <= int(b * self.k) < under.shape[0] and 0 <= int(a * self.k) < under.shape[1] and under[int(b * self.k), int(a * self.k)] for a, b in ((x - r, y), (x + r, y), (x, y + r)))):
                    self.d.ellipse([(x - r) * self.k, (y - r) * self.k, (x + r) * self.k, (y + r) * self.k], fill=f)

    def drips(self, rng, pts, fill, w=0.008, lo=0.03, hi=0.12):
        for x, y in pts:
            n = rng.uniform(lo, hi); self.line([(x, y), (x, y + n)], fill, w * rng.uniform(0.7, 1.3), w * 0.6); r = w * 0.75 * self.k; self.d.ellipse([x * self.k - r, (y + n) * self.k - r, x * self.k + r, (y + n) * self.k + r * 1.4], fill=_c(fill))

    def done(self, seed=None, wobble=2.0, worn=0.06):
        """RGBA floats at final size. seed: a hand-painted edge and small bare patches."""
        a = np.asarray(self.im.resize((self.w, self.h), Image.LANCZOS), float) / 255.0
        if seed is None:
            return a
        n = max(self.w, self.h); f = (nz.tile_fbm(n, 24, 3, seed=seed) * wobble * 2)[:self.h, :self.w]; g = (nz.tile_fbm(n, 24, 3, seed=seed + 1) * wobble * 2)[:self.h, :self.w]; Y, X = np.mgrid[0:self.h, 0:self.w]; a = a[np.clip((Y + f).round().astype(int), 0, self.h - 1), np.clip((X + g).round().astype(int), 0, self.w - 1)]
        q = nz.tile_fbm(n, 30, 3, seed=seed + 2)[:self.h, :self.w]; k = np.quantile(q, 1 - worn) if worn > 0 else 9; a[..., 3] *= q < k; t = 0.90 + 0.16 * np.clip(nz.tile_fbm(n, 6, 5, seed=seed + 3)[:self.h, :self.w] + 0.5, 0, 1); a[..., :3] = np.clip(a[..., :3] * t[..., None], 0, 1)
        return a


def bleed(a):
    """Colors spread under the see-through part, so mip levels do not pull black into the edges."""
    c, m = a[..., :3] * (a[..., 3:] > 0.5), (a[..., 3] > 0.5).astype(float); out, w = c.copy(), m.copy()

    def box(q, r):
        for ax in (0, 1):
            k = np.cumsum(np.concatenate([np.zeros_like(np.take(q, [0], ax)), np.repeat(np.take(q, [0], ax), r, ax), q, np.repeat(np.take(q, [-1], ax), r, ax)], ax), ax, dtype=float); n = k.shape[ax]; q = (np.take(k, np.arange(2 * r + 1, n), ax) - np.take(k, np.arange(0, n - 2 * r - 1), ax)) / (2 * r + 1)
        return q
    for r in (2, 6, 18, 50):
        cb, mb = box(c, r), box(m, r); g = (w < 0.5) & (mb > 0.004); out[g] = cb[g] / mb[g][:, None]; w[g] = 1
    r = a.copy(); r[..., :3] = np.clip(out, 0, 1); return r


# ------------------------------------------------------------------------------------------------ creatures
def eyespot(s, x, y, r, rings, turn=0.0, squash=1.0):
    for k, c in rings:
        s.oval(x, y, r * k, r * k * squash, c, turn=turn)


def moth(w, h):
    """Half a moth, body on the left edge. x = 0..0.80 of tan(angle) sideways, y = +0.13 (top) .. -0.45 (bottom) up and down: see the cistern."""
    s = Sheet(w, h, ss=3); X = lambda u: u / 0.80; Y = lambda v: (0.13 - v) / 0.80; P = lambda q: [(X(u), Y(v)) for u, v in q]; rng = np.random.default_rng(4)  # noqa: E731
    fore = [(0.010, -0.045), (0.05, -0.012), (0.12, 0.012), (0.24, 0.040), (0.40, 0.070), (0.56, 0.095), (0.70, 0.105), (0.765, 0.085), (0.775, 0.035), (0.745, -0.02), (0.72, -0.05), (0.735, -0.095), (0.69, -0.13), (0.68, -0.175), (0.62, -0.195), (0.585, -0.23), (0.52, -0.225), (0.46, -0.235), (0.38, -0.21), (0.28, -0.165), (0.16, -0.105), (0.06, -0.075), (0.012, -0.070)]
    hind = [(0.012, -0.066), (0.07, -0.082), (0.16, -0.118), (0.26, -0.172), (0.37, -0.225), (0.45, -0.262), (0.47, -0.30), (0.43, -0.325), (0.44, -0.365), (0.385, -0.375), (0.36, -0.415), (0.30, -0.400), (0.25, -0.425), (0.20, -0.380), (0.14, -0.330), (0.09, -0.250), (0.05, -0.175), (0.020, -0.120)]
    grow = lambda q, k, c: [(c[0] + (u - c[0]) * k, c[1] + (v - c[1]) * k) for u, v in q]  # noqa: E731
    s.poly(P(hind), VIOLET); s.poly(P(grow(hind, 0.86, (0.10, -0.17))), INK); s.poly(P(grow(hind, 0.80, (0.10, -0.17))), PINK)
    inside = lambda q: (lambda im: (lambda x, y: 0 <= int(x * 400) < 400 and 0 <= int(y * 400) < im.shape[0] and im[int(y * 400), int(x * 400)] > 0))(_mask(P(q)))  # noqa: E731
    s.dots(X(0), Y(-0.05), X(0.5), Y(-0.43), VIOLET, 0.017, 0.0, 0.62, "y", inside(grow(hind, 0.79, (0.10, -0.17))))
    s.poly(P(fore), ORANGE); s.poly(P(grow(fore, 0.90, (0.12, -0.03))), INK); s.poly(P(grow(fore, 0.86, (0.12, -0.03))), ACID); s.dots(X(0.02), Y(0.11), X(0.75), Y(-0.24), ORANGE, 0.019, 0.0, 0.66, "x", inside(grow(fore, 0.855, (0.12, -0.03))))
    for a, b, c in (((0.02, -0.045), (0.30, 0.020), (0.66, 0.075)), ((0.02, -0.052), (0.30, -0.030), (0.70, 0.000)), ((0.02, -0.058), (0.30, -0.085), (0.65, -0.110)), ((0.02, -0.064), (0.25, -0.115), (0.52, -0.195))):
        u = np.linspace(0, 1, 20)[:, None]; q = (1 - u) ** 2 * np.array(a) + 2 * u * (1 - u) * np.array(b) + u ** 2 * np.array(c); s.line(P(q), INK, 0.006, 0.013)
    for a, b, c in (((0.03, -0.085), (0.18, -0.16), (0.40, -0.31)), ((0.03, -0.095), (0.13, -0.21), (0.31, -0.375)), ((0.03, -0.105), (0.08, -0.22), (0.20, -0.355))):
        u = np.linspace(0, 1, 20)[:, None]; q = (1 - u) ** 2 * np.array(a) + 2 * u * (1 - u) * np.array(b) + u ** 2 * np.array(c); s.line(P(q), INK, 0.005, 0.011)
    eyespot(s, X(0.445), Y(-0.070), 0.150, ((1.0, INK), (0.90, MINT), (0.70, INK), (0.62, PINK), (0.40, INK), (0.20, BONE))); s.oval(X(0.445) - 0.03, Y(-0.070) - 0.035, 0.020, 0.020, BONE)
    eyespot(s, X(0.265), Y(-0.262), 0.098, ((1.0, INK), (0.88, MINT), (0.64, INK), (0.54, ACID), (0.30, INK)))
    for k in range(9):                                                       # lashes round the big eye
        q = math.radians(-160 + 40 * k); s.line([(X(0.445) + 0.160 * math.cos(q), Y(-0.07) + 0.160 * math.sin(q)), (X(0.445) + 0.205 * math.cos(q), Y(-0.07) + 0.205 * math.sin(q))], INK, 0.016, 0.004)
    body = [(0, 0.012), (0.018, 0.006), (0.026, -0.010), (0.020, -0.028), (0.026, -0.045), (0.027, -0.066), (0.021, -0.095), (0.012, -0.150), (0.004, -0.190), (0, -0.195)]
    s.poly(P(body), BONE)
    for v in np.arange(-0.060, -0.185, -0.017):
        s.line(P([(0, v), (0.024 * (1 + v * 3.2), v + 0.006)]), INK, 0.007)
    s.oval(X(0.013), Y(-0.004), 0.013, 0.011, PINK); u = np.linspace(0, 1, 24); q = np.stack([0.008 + 0.085 * u ** 1.4, 0.010 + 0.060 * u ** 0.7], 1); s.line(P(q), BONE, 0.008, 0.004)
    for a, b in zip(q[3::2], q[4::2]):
        s.line(P([a, (a[0] + 0.016, a[1] - 0.012)]), BONE, 0.005, 0.002)
    s.drips(rng, [(X(u), Y(v)) for u, v in ((0.585, -0.22), (0.52, -0.22), (0.68, -0.165), (0.735, -0.09), (0.44, -0.36), (0.36, -0.40), (0.30, -0.395), (0.25, -0.415), (0.63, -0.19))], ORANGE, 0.008, 0.02, 0.07)
    return s.done(11, 1.6, 0.03)


def _mask(p, n=400, h=420):
    im = Image.new("L", (n, h)); ImageDraw.Draw(im).polygon([(x * n, y * n) for x, y in p], fill=255); return np.asarray(im)


def eye(w, h):
    """Half of the eye round the mouth of the drain. The drain (radius 13 m) is its pupil, at the middle of the left edge. Cell: 44 m wide, 56 m high, the middle of the pupil 34 m below its top."""
    s = Sheet(w, h, ss=3); m = 1 / 44.0; cy = 34.0 * m; rng = np.random.default_rng(5); f = lambda q: [(x * m, cy - y * m) for x, y in q]  # noqa: E731
    lid = lambda k, top: [(43 * k * math.sin(q), (23 if top else -18) * k * math.cos(q) ** 0.8) for q in np.linspace(0, math.pi / 2, 24)]  # noqa: E731
    s.poly(f(lid(1.0, True) + lid(1.0, False)[::-1]), PINK); s.poly(f(lid(0.90, True) + lid(0.90, False)[::-1]), INK); s.poly(f(lid(0.85, True) + lid(0.85, False)[::-1]), BONE); s.dots(0.30, cy - 0.5, 0.86, cy + 0.5, PINK, 0.022, 0.0, 0.55, "x", (lambda im: lambda x, y: 0 <= y < 1.25 and im[int(y * 400), min(399, int(x * 400))] > 0)(_mask(f(lid(0.84, True) + lid(0.84, False)[::-1]), 400, 510)))
    for k, c in ((20.4, INK), (19.4, MINT), (15.2, INK), (14.6, ORANGE)):
        s.oval(0, cy, k * m, k * m, c)
    for k in range(40):
        q = math.radians(-88 + k * 4.5); s.line([(15.6 * m * math.cos(q), cy + 15.6 * m * math.sin(q)), ((17.8 + (k % 3) * 0.7) * m * math.cos(q), cy + (17.8 + (k % 3) * 0.7) * m * math.sin(q))], INK, 0.010, 0.004)
    for q in (lid(0.95, True), lid(0.95, False)):
        s.line(f(q), PINK, 0.050); s.line(f([(x * 0.93, y * 0.93) for x, y in q]), INK, 0.022)
    s.oval(0, cy, 13.2 * m, 13.2 * m, "cut")
    for x, y, a, b, r in ((27, 5, 34, 9, 0.010), (26, -3, 33.5, -4, 0.010), (25, -9, 31, -12, 0.009), (28, 9, 33, 14, 0.008)):
        s.line(f([(x, y), ((x + a) / 2, (y + b) / 2 + 1.2), (a, b)]), PINK, r, 0.004)
    for k, q in enumerate(np.linspace(0.02, 1.32, 7)):                         # lashes: flat pointed strokes
        x, y = 43 * math.sin(q), 23 * math.cos(q) ** 0.8; n = np.array([math.sin(q) * 0.5, math.cos(q)]); tan = np.array([n[1], -n[0]]); L_ = (10, 10.5, 11, 10.5, 9, 6, 4)[k]; a, b = np.array([x, y]) - tan * 1.9 - n * 0.5, np.array([x, y]) + tan * 1.9 - n * 0.5; tip = np.array([x, y]) + n * L_ + tan * L_ * 0.35; s.poly(f([a, b, tip]), ACID)
    s.drips(rng, f([(4, -17), (10, -16.5), (16, -16), (22, -14), (29, -12), (36, -8)]), PINK, 0.016, 0.06, 0.10)
    return s.done(21, 1.6, 0.04)


def hand(w, h):
    """A climbing hand, painted near white so its tint decides the color; an eye in its palm."""
    s = Sheet(w, h); rng = np.random.default_rng(6)
    for x, y, a, b, r in ((0.27, 0.60, 0.12, 0.17, 0.115), (0.42, 0.55, 0.37, 0.09, 0.12), (0.59, 0.55, 0.64, 0.10, 0.12), (0.73, 0.62, 0.89, 0.24, 0.11)):
        s.line([(x, y), ((x + a) / 2 + (a - x) * 0.05, (y + b) / 2), (a, b)], BONE, r, r * 0.92); s.oval(a, b, r * 0.36, r * 0.42, INK); s.oval(a, b + 0.006, r * 0.24, r * 0.29, BONE)
        for q in (0.35, 0.62):
            s.line([(x + (a - x) * q - r * 0.36, y + (b - y) * q), (x + (a - x) * q + r * 0.36, y + (b - y) * q + 0.004)], INK, 0.012)
    s.line([(0.30, 0.78), (0.10, 0.62)], BONE, 0.12, 0.10); s.oval(0.5, 0.70, 0.27, 0.23, BONE); s.poly([(0.33, 0.80), (0.67, 0.80), (0.71, 1.0), (0.29, 1.0)], BONE)
    s.oval(0.5, 0.69, 0.185, 0.125, INK); s.oval(0.5, 0.69, 0.165, 0.105, BONE); s.oval(0.5, 0.69, 0.088, 0.088, INK); s.oval(0.47, 0.66, 0.026, 0.026, BONE); s.dots(0.28, 0.86, 0.72, 1.0, INK, 0.028, 0.0, 0.5, on=True); s.drips(rng, [(0.12, 0.66), (0.24, 0.80)], BONE, 0.018, 0.06, 0.15)
    return s.done(31, 1.4, 0.05)


def crab(w, h):
    """Half a crab, body on the left edge, claw raised: it sits over the way out of the sluice hall."""
    s = Sheet(w, h); arm = [(0.24, 0.60), (0.46, 0.66), (0.62, 0.52), (0.60, 0.36)]
    for k, (a, b, c) in enumerate((((0.20, 0.72), (0.46, 0.76), (0.60, 0.97)), ((0.16, 0.77), (0.36, 0.84), (0.43, 0.99)), ((0.24, 0.66), (0.60, 0.70), (0.80, 0.93)))):
        s.line([a, b], ORANGE, 0.060, 0.050); s.line([b, c], ORANGE, 0.048, 0.010); s.oval(*b, 0.018, 0.018, INK)
    s.line(arm, ORANGE, 0.085, 0.075); s.line(arm[1:3], INK, 0.012)
    s.poly([(0.52, 0.40), (0.46, 0.24), (0.50, 0.08), (0.60, 0.00), (0.585, 0.13), (0.62, 0.21), (0.66, 0.24)], PINK); s.poly([(0.60, 0.42), (0.74, 0.38), (0.84, 0.24), (0.82, 0.06), (0.75, 0.13), (0.70, 0.20), (0.60, 0.27)], PINK)
    for x, y in ((0.592, 0.12), (0.625, 0.205), (0.70, 0.195), (0.757, 0.13)):
        s.oval(x, y, 0.018, 0.018, BONE)
    s.dots(0.46, 0.05, 0.84, 0.42, INK, 0.028, 0.0, 0.40, "y", lambda x, y: y > 0.22, on=True)
    s.oval(0.0, 0.66, 0.33, 0.175, INK); s.oval(0.0, 0.65, 0.31, 0.155, ORANGE); s.dots(0, 0.58, 0.31, 0.82, PINK, 0.030, 0.0, 0.62, "y", lambda x, y: (x / 0.30) ** 2 + ((y - 0.65) / 0.145) ** 2 < 1)
    s.line([(0.11, 0.56), (0.13, 0.40)], ORANGE, 0.030); s.oval(0.135, 0.36, 0.070, 0.070, INK); s.oval(0.135, 0.36, 0.060, 0.060, ACID); s.oval(0.125, 0.37, 0.028, 0.036, INK); u = np.linspace(0, 1, 9); z = [(0.24 * a, 0.70 + (0.022 if k % 2 else -0.012)) for k, a in enumerate(u)]; s.line(z, INK, 0.016)
    return s.done(41, 1.4, 0.05)


def eel_head(w, h):
    """The eel's head, looking right (the way you fly); the neck leaves on the left at y 0.2 to 0.8 of the height."""
    s = Sheet(w, h); H = s.H; P = lambda q: [(x, y * H) for x, y in q]  # noqa: E731
    s.poly(P([(0.0, 0.20), (0.20, 0.13), (0.45, 0.08), (0.70, 0.14), (0.88, 0.27), (0.99, 0.42), (0.80, 0.47), (0.55, 0.52), (0.62, 0.60), (0.84, 0.66), (0.93, 0.72), (0.80, 0.86), (0.55, 0.93), (0.30, 0.90), (0.0, 0.80)]), MINT)
    s.poly(P([(0.99, 0.42), (0.80, 0.47), (0.52, 0.51), (0.45, 0.56), (0.60, 0.62), (0.84, 0.66), (0.93, 0.72), (0.90, 0.58)]), INK)
    for k in range(6):
        x = 0.56 + 0.068 * k; y0, y1 = 0.515 - 0.013 * k, 0.612 + 0.014 * k; s.poly(P([(x - 0.026, y0), (x + 0.026, y0 - 0.010), (x + 0.004, y0 + 0.085)]), BONE); s.poly(P([(x - 0.012, y1 + 0.006), (x + 0.036, y1 + 0.014), (x + 0.014, y1 - 0.07)]), BONE)
    s.oval(0.60, 0.28 * H, 0.095, 0.082, INK); s.oval(0.60, 0.28 * H, 0.078, 0.066, ACID); s.oval(0.625, 0.285 * H, 0.030, 0.048, INK); s.oval(0.60, 0.25 * H, 0.012, 0.012, BONE); s.line(P([(0.47, 0.15), (0.60, 0.13), (0.72, 0.21)]), INK, 0.022, 0.012)
    s.dots(0.0, 0.62 * H, 0.52, 0.90 * H, INK, 0.030, 0.0, 0.52, "y", on=True)
    for x in (0.12, 0.22, 0.32):
        s.line(P([(x, 0.32), (x + 0.03, 0.47), (x, 0.62)]), INK, 0.016)
    s.poly(P([(0.05, 0.20), (0.12, 0.0), (0.20, 0.10), (0.28, 0.0), (0.33, 0.08), (0.42, 0.01), (0.45, 0.10), (0.2, 0.15)]), PINK)
    return s.done(51, 1.2, 0.03)


def eel_body(size=512, rev=""):
    """One length of the eel, repeats along x. Whole tile height = its width with fins."""
    s = Sheet(size, size, ss=2)
    for k in range(-1, 9):
        x = k / 8; s.poly([(x, 0.20), (x + 0.035, 0.03), (x + 0.125, 0.20)], PINK)
    s.poly([(-0.1, 0.17), (1.1, 0.17), (1.1, 0.83), (-0.1, 0.83)], MINT); s.poly([(-0.1, 0.17), (1.1, 0.17), (1.1, 0.205), (-0.1, 0.205)], INK); s.poly([(-0.1, 0.795), (1.1, 0.795), (1.1, 0.83), (-0.1, 0.83)], INK); s.poly([(-0.1, 0.83), (1.1, 0.83), (1.1, 0.90), (-0.1, 0.90)], ACID)
    for k in range(-1, 5):                                                   # arrow-shaped markings: they point the way you fly
        x = k / 4; s.poly([(x, 0.27), (x + 0.075, 0.27), (x + 0.175, 0.50), (x + 0.075, 0.73), (x, 0.73), (x + 0.10, 0.50)], INK); s.oval(x + 0.205, 0.33, 0.020, 0.020, ACID); s.oval(x + 0.205, 0.67, 0.020, 0.020, ACID)
    a = s.done(None); a = bleed(a); return tg.out(a[..., :3], None, 0.9, alpha=a[..., 3])


def punk(w, h, kind):
    """One of the band, as a black cut-out with a fluorescent rim. kind: 0 guitar, 1 bass, 2 drums (seen behind a kit)."""
    s = Sheet(w, h); H = s.H; col = (PINK, MINT, ACID)[kind]; k = 0.030

    def fig(c, g):
        if kind < 2:
            sx = 1 if kind == 0 else -1; X = lambda x: 0.5 + (x - 0.5) * sx  # noqa: E731
            s.line([(X(0.46), 0.92), (X(0.30), 1.28), (X(0.24), H - 0.06)], c, 0.13 + g, 0.09 + g); s.line([(X(0.54), 0.92), (X(0.72), 1.25), (X(0.76), H - 0.06)], c, 0.13 + g, 0.09 + g); s.line([(X(0.24), H - 0.05), (X(0.14), H - 0.045)], c, 0.09 + g); s.line([(X(0.76), H - 0.05), (X(0.88), H - 0.045)], c, 0.09 + g)
            s.line([(X(0.5), 0.92), (X(0.52), 0.55)], c, 0.20 + g, 0.24 + g); s.oval(X(0.53), 0.33, 0.105 + g / 2, 0.125 + g / 2, c)
            for q in range(5):
                a = math.radians(-150 + 30 * q); b = np.array([X(0.53) + 0.09 * math.cos(a), 0.31 + 0.09 * math.sin(a)]); e = b + 0.17 * np.array([math.cos(a), math.sin(a)]); s.line([b, e], c, 0.055 + g, 0.006 + g * 0.8)
            s.line([(X(0.44), 0.55), (X(0.22), 0.72), (X(0.40), 0.86)], c, 0.075 + g, 0.06 + g); s.line([(X(0.62), 0.55), (X(0.84), 0.62), (X(0.90), 0.50)], c, 0.075 + g, 0.055 + g)
            s.poly([(X(0.24), 0.80), (X(0.40), 0.72), (X(0.54), 0.78), (X(0.52), 0.98), (X(0.36), 1.03), (X(0.22), 0.96)], c, c, g + 0.02); s.line([(X(0.46), 0.84), (X(0.98), 0.45)], c, 0.045 + g, 0.045 + g); s.line([(X(0.95), 0.47), (X(1.0), 0.42)], c, 0.08 + g)
        else:
            s.line([(0.5, 0.95), (0.5, 0.52)], c, 0.24 + g, 0.24 + g); s.oval(0.5, 0.33, 0.105 + g / 2, 0.12 + g / 2, c)
            for q in range(7):
                a = math.radians(-170 + 26 * q); b = np.array([0.5 + 0.09 * math.cos(a), 0.30 + 0.09 * math.sin(a)]); e = b + 0.13 * np.array([math.cos(a), math.sin(a)]); s.line([b, e], c, 0.05 + g, 0.006 + g * 0.8)
            s.line([(0.40, 0.55), (0.18, 0.50), (0.12, 0.30)], c, 0.07 + g, 0.055 + g); s.line([(0.12, 0.30), (0.24, 0.06)], c, 0.022 + g); s.line([(0.60, 0.55), (0.82, 0.62), (0.78, 0.80)], c, 0.07 + g, 0.055 + g); s.line([(0.78, 0.80), (0.60, 0.98)], c, 0.022 + g)
            s.oval(0.5, 1.28, 0.26 + g / 2, 0.26 + g / 2, c); s.oval(0.17, 1.10, 0.13 + g / 2, 0.10 + g / 2, c); s.oval(0.83, 1.12, 0.13 + g / 2, 0.10 + g / 2, c); s.line([(0.02, 0.84), (0.28, 0.80)], c, 0.03 + g); s.line([(0.72, 0.72), (0.98, 0.78)], c, 0.03 + g)
            for a, b in (((0.15, 0.82), (0.12, H - 0.04)), ((0.86, 0.75), (0.90, H - 0.04)), ((0.17, 1.15), (0.17, H - 0.04)), ((0.83, 1.15), (0.83, H - 0.04))):
                s.line([a, b], c, 0.02 + g)
    fig(col, k * 1.7); fig(INK, 0.0)
    if kind == 2:
        s.oval(0.5, 1.28, 0.205, 0.205, PINK); s.oval(0.5, 1.28, 0.165, 0.165, INK); s.line([(0.42, 1.20), (0.58, 1.36)], PINK, 0.03); s.line([(0.58, 1.20), (0.42, 1.36)], PINK, 0.03)
    s.line([(0.455 if kind != 1 else 0.42, 0.33), (0.60 if kind != 1 else 0.55, 0.33)], col, 0.022)
    return s.done(61 + kind, 0.8, 0.0)


def rat(w, h, kind):
    """One of the rat band, marching to the right: 0 big drum, 1 trumpet, 2 guitar, 3 banner, 4 cymbals. Fluorescent coat, ink line, pale belly."""
    s = Sheet(w, h); H = s.H; col, coat = ((PINK, ACID), (MINT, PINK), (ORANGE, COBALT), (ACID, VIOLET), ("#8a6aff", ORANGE))[kind]; g = 0.034; R = lambda p: [(x, y * H) for x, y in p]  # noqa: E731

    def body(o, c, belly, vest, skin):
        s.line(R([(0.30, 0.74), (0.12, 0.80), (0.05, 0.66), (0.10, 0.52), (0.04, 0.42)]), skin, 0.040 + o, 0.012 + o)                                                            # tail
        s.line(R([(0.44, 0.74), (0.34, 0.84), (0.40, 0.95)]), c, 0.12 + o, 0.07 + o); s.line(R([(0.40, 0.955), (0.50, 0.955)]), c, 0.065 + o); s.line(R([(0.52, 0.74), (0.66, 0.82), (0.62, 0.93)]), c, 0.12 + o, 0.07 + o); s.line(R([(0.62, 0.93), (0.73, 0.925)]), c, 0.065 + o)
        s.line(R([(0.46, 0.72), (0.52, 0.46)]), c, 0.30 + o, 0.22 + o); s.line(R([(0.49, 0.66), (0.545, 0.48)]), vest, 0.24 + o * 0.2, 0.18 + o * 0.2)
        s.oval(0.43, 0.215 * H, 0.085 + o / 2, 0.095 + o / 2, c); s.oval(0.60, 0.185 * H, 0.080 + o / 2, 0.090 + o / 2, c); s.oval(0.55, 0.315 * H, 0.135 + o / 2, 0.125 + o / 2, c); s.poly(R([(0.52, 0.24), (0.88, 0.345), (0.90, 0.375), (0.60, 0.41), (0.46, 0.38)]), c, c if o else None, max(o, 0.001))
    body(g * 2, INK, INK, INK, INK); body(0.0, col, BONE, coat, "#ff9ab0"); s.oval(0.43, 0.215 * H, 0.048, 0.056, "#ff9ab0"); s.oval(0.60, 0.185 * H, 0.045, 0.052, "#ff9ab0")
    s.oval(0.90, 0.355 * H, 0.032, 0.030, INK); s.oval(0.655, 0.285 * H, 0.052, 0.052, INK); s.oval(0.655, 0.285 * H, 0.040, 0.040, "#fff8d0"); s.oval(0.668, 0.288 * H, 0.017, 0.022, INK); s.line(R([(0.58, 0.235), (0.72, 0.262)]), INK, 0.026)
    s.poly(R([(0.76, 0.385), (0.80, 0.380), (0.785, 0.425)]), BONE, INK, 0.010); s.poly(R([(0.715, 0.390), (0.755, 0.385), (0.740, 0.425)]), BONE, INK, 0.010)
    for q in (-0.035, 0.0, 0.035):
        s.line(R([(0.80, 0.352), (0.97, 0.34 + q * 1.6)]), INK, 0.008, 0.004)
    for q in range(4):                                                       # a crest
        a = math.radians(-165 + 32 * q); s.line([(0.52 + 0.10 * math.cos(a), 0.27 * H + 0.10 * math.sin(a)), (0.50 + 0.25 * math.cos(a), 0.27 * H + 0.25 * math.sin(a))], INK, 0.075, 0.02); s.line([(0.52 + 0.10 * math.cos(a), 0.27 * H + 0.10 * math.sin(a)), (0.50 + 0.225 * math.cos(a), 0.27 * H + 0.225 * math.sin(a))], coat, 0.042, 0.006)
    arm = lambda p: (s.line(R(p), INK, 0.105, 0.085), s.line(R(p), col, 0.066, 0.048))  # noqa: E731
    if kind == 0:
        s.oval(0.73, 0.60 * H, 0.215, 0.215, INK); s.oval(0.73, 0.60 * H, 0.185, 0.185, ACID); s.oval(0.73, 0.60 * H, 0.150, 0.150, BONE); s.poly(R([(0.70, 0.52), (0.79, 0.52), (0.745, 0.59), (0.80, 0.59), (0.69, 0.69), (0.72, 0.61), (0.66, 0.61)]), PINK, INK, 0.012); arm([(0.52, 0.50), (0.60, 0.56), (0.66, 0.48)]); s.line(R([(0.66, 0.48), (0.80, 0.42)]), INK, 0.026); s.oval(0.81, 0.415 * H, 0.032, 0.032, BONE, INK, 0.014)
    elif kind == 1:
        arm([(0.52, 0.50), (0.68, 0.56), (0.78, 0.44)]); q = R([(0.78, 0.40), (0.84, 0.395), (0.98, 0.30), (0.995, 0.47), (0.84, 0.43), (0.78, 0.425)]); s.poly(q, ACID, INK, 0.022)
        for a, b in (((0.985, 0.24), (0.93, 0.19)), ((0.95, 0.27), (0.87, 0.23))):
            s.line(R([a, b]), INK, 0.020)
    elif kind == 2:
        s.line(R([(0.40, 0.68), (0.94, 0.50)]), INK, 0.060); s.line(R([(0.42, 0.673), (0.93, 0.503)]), BONE, 0.028); s.poly(R([(0.30, 0.60), (0.44, 0.60), (0.50, 0.66), (0.62, 0.60), (0.60, 0.72), (0.48, 0.80), (0.42, 0.74), (0.28, 0.77)]), PINK, INK, 0.024); arm([(0.50, 0.50), (0.40, 0.60), (0.50, 0.68)]); arm([(0.58, 0.50), (0.74, 0.62), (0.82, 0.55)])
    elif kind == 3:
        s.line(R([(0.72, 0.86), (0.74, 0.03)]), INK, 0.046); s.line(R([(0.72, 0.85), (0.74, 0.035)]), BONE, 0.020); s.poly(R([(0.74, 0.03), (0.30, 0.02), (0.36, 0.08), (0.28, 0.15), (0.735, 0.17)]), PINK, INK, 0.022); s.oval(0.53, 0.095 * H, 0.070, 0.062, INK); s.oval(0.505, 0.088 * H, 0.017, 0.020, PINK); s.oval(0.555, 0.088 * H, 0.017, 0.020, PINK); arm([(0.54, 0.50), (0.66, 0.60), (0.72, 0.52)])
    else:
        for y, q in ((0.44, -0.35), (0.60, 0.30)):
            s.oval(0.80, y * H, 0.17, 0.045, "#ffd83a", INK, 0.022, q); s.oval(0.80, y * H, 0.04, 0.018, INK, None, 0, q)
        arm([(0.54, 0.50), (0.66, 0.54), (0.78, 0.45)]); arm([(0.52, 0.54), (0.64, 0.64), (0.78, 0.61)])
    s.dots(0.30, 0.55 * H, 0.60, 0.98 * H, INK, 0.026, 0.0, 0.40, "y", on=True); return s.done(131 + kind, 0.6, 0.02)


def hmouth(w, h, kind=0):
    """The door of a house that has a face: a grin half full of flood water, or a row of gold teeth."""
    s = Sheet(w, h); H = s.H; q = np.linspace(0, math.pi, 30); out = [(0.5 - 0.49 * math.cos(a), 0.04 * H + (0.92 * H * math.sin(a) ** 0.7 if kind == 0 else 0.90 * H * math.sin(a) ** 0.35)) for a in q]; s.poly(out, "#3a0c22", INK, 0.034)
    s.poly([(0.5 - 0.24 * math.cos(a), 0.92 * H - 0.36 * H * math.sin(a)) for a in q], PINK); up = 8
    for k in range(up):
        x = 0.07 + 0.86 * k / up; c = "#ffd23a" if (k + kind) % 4 == 2 else BONE; s.poly([(x, 0.05 * H), (x + 0.86 / up, 0.05 * H), (x + 0.80 / up, (0.34 + 0.08 * (k % 2)) * H), (x + 0.06 / up, (0.36 + 0.06 * (k % 3)) * H)], c, INK, 0.013)
    s.line([(0.02, 0.05 * H), (0.98, 0.05 * H)], INK, 0.040); return s.done(None)


def heye(w, h, kind=0):
    """A window that looks back: round frame, heavy lid."""
    s = Sheet(w, h); H = s.H; c = (ACID, "#ff9a3c")[kind]; s.oval(0.5, 0.52 * H, 0.48, 0.46 * H, INK); s.oval(0.5, 0.52 * H, 0.42, 0.40 * H, "#fff4d0"); s.oval(0.56, 0.56 * H, 0.25, 0.25 * H, c, INK, 0.03); s.oval(0.57, 0.57 * H, 0.11, 0.14 * H, INK); s.oval(0.50, 0.48 * H, 0.045, 0.045 * H, "#ffffff")
    a = np.linspace(math.pi, 2 * math.pi, 24); s.poly([(0.5 + 0.47 * math.cos(b), 0.52 * H + 0.45 * H * math.sin(b)) for b in a] + [(0.97, 0.44 * H), (0.03, 0.30 * H)], "#c8508a" if kind else "#4fb0a4", INK, 0.035); return s.done(None)


def fish(w, h, col, eyecol):
    """A flat fish mask for the station wall, swims to the right."""
    s = Sheet(w, h); H = s.H; P = lambda q: [(x, y * H) for x, y in q]  # noqa: E731
    s.poly(P([(0.02, 0.12), (0.22, 0.40), (0.42, 0.10), (0.70, 0.06), (0.98, 0.50), (0.70, 0.94), (0.42, 0.90), (0.22, 0.60), (0.02, 0.88), (0.10, 0.50)]), col); s.dots(0.2, 0.1 * H, 0.62, 0.9 * H, INK, 0.036, 0.55, 0.0, "x", lambda x, y: abs(y / H - 0.5) < 0.06 + (x - 0.2) * 1.0 and abs(y / H - 0.5) < 0.36)
    s.oval(0.74, 0.40 * H, 0.085, 0.085, INK); s.oval(0.74, 0.40 * H, 0.066, 0.066, eyecol); s.oval(0.755, 0.40 * H, 0.030, 0.030, INK); s.line(P([(0.95, 0.56), (0.86, 0.66), (0.72, 0.66)]), INK, 0.024)
    for k in range(4):
        s.poly(P([(0.74 + 0.05 * k, 0.655), (0.78 + 0.05 * k, 0.655), (0.76 + 0.05 * k, 0.56)]), BONE)
    return s.done(71, 1.0, 0.04)


# ------------------------------------------------------------------------------------------------ who lives here
def room(w, h, kind):
    """A lit room seen through a hole in the wall: one-point perspective, two or three things in it, somebody's silhouette."""
    wall, floor, lampc = (("#c86a2a", "#5a2c18", "#ffd890"), ("#2c8a78", "#153a3a", "#c8ffe0"), ("#a83a6a", "#431a34", "#ffc0d0"), ("#b8862a", "#4c3214", "#fff0a8"))[kind]; s = Sheet(w, h, "#120d10"); H = s.H; x0, x1, y0, y1 = 0.20, 0.80, 0.18 * H, 0.70 * H
    s.poly([(0, 0), (1, 0), (x1, y0), (x0, y0)], "#2a1a16"); s.poly([(0, H), (1, H), (x1, y1), (x0, y1)], floor); s.poly([(0, 0), (x0, y0), (x0, y1), (0, H)], wall); s.poly([(1, 0), (x1, y0), (x1, y1), (1, H)], wall); s.poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], wall)
    s.dots(0, 0, 0.20, H, "#120d10", 0.030, 0.7, 0.0, "x"); s.dots(0.80, 0, 1, H, "#120d10", 0.030, 0.0, 0.7, "x"); s.line([(0.5, 0), (0.5, 0.15 * H)], INK, 0.010); s.oval(0.5, 0.20 * H, 0.055, 0.045, lampc); s.dots(0.30, 0.18 * H, 0.70, 0.55 * H, lampc, 0.030, 0.42, 0.0)
    if kind == 0:                                                            # a kitchen: shelf, stove, somebody stirring
        s.poly([(0.22, 0.34 * H), (0.42, 0.34 * H), (0.42, 0.37 * H), (0.22, 0.37 * H)], INK)
        for x, c in ((0.25, PINK), (0.30, MINT), (0.35, BONE), (0.395, ACID)):
            s.poly([(x - 0.018, 0.24 * H), (x + 0.018, 0.24 * H), (x + 0.018, 0.34 * H), (x - 0.018, 0.34 * H)], c)
        s.poly([(0.56, 0.52 * H), (0.80, 0.52 * H), (0.84, 0.78 * H), (0.56, 0.78 * H)], INK); s.oval(0.66, 0.49 * H, 0.05, 0.03, "#d8d0c0"); _sitter(s, 0.48, 0.80 * H, 0.42 * H, stand=True)
    elif kind == 1:                                                          # a bed and a wall of tapes
        for j in range(3):
            for i in range(9):
                s.poly([(0.24 + i * 0.058, (0.24 + j * 0.11) * H), (0.285 + i * 0.058, (0.24 + j * 0.11) * H), (0.285 + i * 0.058, (0.32 + j * 0.11) * H), (0.24 + i * 0.058, (0.32 + j * 0.11) * H)], (PINK, ACID, BONE, ORANGE, INK, COBALT)[(i * 5 + j * 2) % 6])
        s.poly([(0.10, 0.72 * H), (0.70, 0.72 * H), (0.78, 0.92 * H), (0.06, 0.92 * H)], "#e8dcc0"); s.poly([(0.30, 0.70 * H), (0.70, 0.72 * H), (0.78, 0.92 * H), (0.30, 0.92 * H)], PINK); _sitter(s, 0.62, 0.80 * H, 0.38 * H)
    elif kind == 2:                                                          # the paint shop
        for i, c in enumerate((ACID, MINT, ORANGE, PINK, BONE, COBALT)):
            x = 0.22 + i * 0.10; s.poly([(x, 0.74 * H), (x + 0.075, 0.74 * H), (x + 0.075, 0.90 * H), (x, 0.90 * H)], c); s.oval(x + 0.0375, 0.74 * H, 0.0375, 0.014, INK)
        s.poly([(0.52, 0.26 * H), (0.76, 0.26 * H), (0.76, 0.60 * H), (0.52, 0.60 * H)], BONE); s.oval(0.64, 0.43 * H, 0.08, 0.07, PINK); s.oval(0.64, 0.43 * H, 0.035, 0.035, INK); _sitter(s, 0.38, 0.76 * H, 0.44 * H, stand=True)
    else:                                                                    # the practice room: amplifiers and one guitar
        for x, y, q in ((0.24, 0.42, 0.17), (0.24, 0.57, 0.17), (0.60, 0.40, 0.18), (0.60, 0.56, 0.18)):
            s.poly([(x, y * H), (x + q, y * H), (x + q, (y + 0.145) * H), (x, (y + 0.145) * H)], INK); s.oval(x + q / 2, (y + 0.075) * H, 0.045, 0.045, "#4a4038"); s.oval(x + q / 2, (y + 0.075) * H, 0.018, 0.018, INK)
        _sitter(s, 0.5, 0.86 * H, 0.46 * H, stand=True); s.line([(0.44, 0.60 * H), (0.62, 0.46 * H)], PINK, 0.022); s.oval(0.44, 0.61 * H, 0.05, 0.035, PINK)
    s.poly([(0, 0), (1, 0), (1, H), (0, H)], None, INK, 0.05)
    return s.done(None)


def _sitter(s, x, y, h, stand=False):
    s.line([(x, y), (x, y - h * 0.62)], INK, h * 0.26, h * 0.30); s.oval(x, y - h * 0.82, h * 0.14, h * 0.17, INK)
    for q in range(5):
        a = math.radians(-150 + 30 * q); s.line([(x + 0.12 * h * math.cos(a), y - h * 0.86 + 0.12 * h * math.sin(a)), (x + 0.30 * h * math.cos(a), y - h * 0.86 + 0.30 * h * math.sin(a))], INK, h * 0.07, h * 0.015)


def poster(w, h, kind):
    """Gig posters without a single letter."""
    bg, a, b = ((PINK, INK, ACID), (ACID, INK, COBALT), (BONE, INK, PINK), (MINT, INK, ORANGE))[kind]; s = Sheet(w, h, bg); H = s.H
    if kind == 0:
        for k in range(12):
            q = 2 * math.pi * k / 12; s.poly([(0.5, 0.6), (0.5 + 1.4 * math.cos(q), 0.6 + 1.4 * math.sin(q)), (0.5 + 1.4 * math.cos(q + 0.26), 0.6 + 1.4 * math.sin(q + 0.26))], b)
        s.oval(0.5, 0.6, 0.30, 0.30, a); s.oval(0.5, 0.6, 0.12, 0.12, bg)
    elif kind == 1:
        s.poly([(0.15, 0.95), (0.40, 0.20), (0.48, 0.62), (0.85, 0.30), (0.60, 1.12), (0.52, 0.74)], a); s.dots(0, 0.9 * H, 1, H, b, 0.07, 0.1, 0.6)
    elif kind == 2:
        s.oval(0.5, 0.58, 0.34, 0.40, a); s.oval(0.36, 0.52, 0.09, 0.11, bg); s.oval(0.64, 0.52, 0.09, 0.11, bg); s.poly([(0.44, 0.74), (0.56, 0.74), (0.5, 0.64)], bg); [s.line([(x, 0.82), (x, 0.96)], bg, 0.03) for x in (0.38, 0.46, 0.54, 0.62)]; s.poly([(0, 1.18), (1, 1.10), (1, H), (0, H)], b)
    else:
        for k in range(6):
            s.poly([(0, 0.1 + 0.24 * k), (1, 0.24 * k - 0.1), (1, 0.24 * k + 0.02), (0, 0.22 + 0.24 * k)], a if k % 2 else b)
    s.poly([(0, 0), (1, 0), (1, H), (0, H)], None, BONE, 0.05)
    for k, y in enumerate((0.09, 0.16)):                                     # bars where words would be, kept as bars on purpose
        s.line([(0.14, y * H), (0.86 - 0.2 * k, y * H)], a, 0.055 - 0.02 * k)
    return s.done(81 + kind, 0.8, 0.05)


def train_face(w, h):
    """The front of the train from the poster: black, two cyan windows, two round yellow lamps, bone bumper."""
    s = Sheet(w, h); s.poly([(0.05, 0.16), (0.14, 0.05), (0.30, 0.01), (0.70, 0.01), (0.86, 0.05), (0.95, 0.16), (0.97, 0.99), (0.03, 0.99)], INK, BONE, 0.016)
    for a, b in ((0.11, 0.475), (0.525, 0.89)):
        s.poly([(a, 0.17), (b, 0.17), (b, 0.44), (a, 0.44)], "#38dcff"); s.poly([(a + 0.04, 0.17), (a + 0.13, 0.17), (a + 0.05, 0.44), (a, 0.44), (a, 0.30)], "#c8f6ff")
    s.poly([(0.05, 0.50), (0.95, 0.50), (0.95, 0.535), (0.05, 0.535)], PINK)
    for x in (0.23, 0.77):
        s.oval(x, 0.68, 0.135, 0.135, BONE); s.oval(x, 0.68, 0.112, 0.112, "#ffc21e"); s.oval(x, 0.68, 0.060, 0.060, "#fff6c8")
    u = np.linspace(0.36, 0.64, 9); s.line([(x, 0.70 + (0.030 if k % 2 else -0.018)) for k, x in enumerate(u)], BONE, 0.020); s.poly([(0.02, 0.86), (0.98, 0.86), (1.0, 0.99), (0.0, 0.99)], BONE)
    for k in range(7):
        s.poly([(0.05 + 0.14 * k, 0.86), (0.11 + 0.14 * k, 0.86), (0.06 + 0.14 * k, 0.99), (0.0 + 0.14 * k, 0.99)], INK)
    return s.done(None)


def train_side(w, h):
    """One car from the side: lit windows, a painted fish skeleton running through under them."""
    s = Sheet(w, h, "#15161c"); H = s.H
    for k in range(7):
        x = 0.03 + 0.138 * k; s.poly([(x, 0.16 * H), (x + 0.105, 0.16 * H), (x + 0.105, 0.50 * H), (x, 0.50 * H)], ("#38dcff", "#38dcff", "#ffd27a", "#38dcff", "#0d2a34", "#ffd27a", "#38dcff")[k])
        if k in (2, 5):
            s.oval(x + 0.05, 0.38 * H, 0.020, 0.024, INK); s.poly([(x + 0.02, 0.50 * H), (x + 0.03, 0.44 * H), (x + 0.07, 0.44 * H), (x + 0.08, 0.50 * H)], INK)
    s.poly([(0, 0.57 * H), (1, 0.57 * H), (1, 0.61 * H), (0, 0.61 * H)], PINK); s.line([(0.08, 0.80 * H), (0.88, 0.80 * H)], ACID, 0.012)
    for k in range(14):
        x = 0.14 + 0.05 * k; q = 0.045 * math.sin(math.pi * (k + 1) / 16) + 0.012; s.line([(x + 0.02, 0.80 * H - q), (x, 0.80 * H), (x + 0.02, 0.80 * H + q)], ACID, 0.010)
    s.poly([(0.03, 0.68 * H), (0.10, 0.80 * H), (0.03, 0.92 * H)], ACID); s.oval(0.91, 0.80 * H, 0.045, 0.040, ACID); s.oval(0.92, 0.78 * H, 0.012, 0.012, INK); s.poly([(0, 0), (1, 0), (1, 0.06 * H), (0, 0.06 * H)], "#3a3c46")
    return s.done(None)


def leaf(w, h):
    """The face of a sluice gate, from the poster: black planks with light coming through, slanted bone blocks along the bottom edge."""
    s = Sheet(w, h, "#17181d"); H = s.H
    for k in range(8):
        x = k / 8; s.poly([(x + 0.012, 0), (x + 0.113, 0), (x + 0.113, H), (x + 0.012, H)], ("#22242b", "#1d1f25", "#262830")[k % 3])
    for k in range(1, 8):
        x = k / 8; j = 0.004 * np.sin(np.arange(12) * 2.1 + k); s.line([(x + a, y) for a, y in zip(j, np.linspace(0, 0.80 * H, 12))], "#35e6ff", 0.012, 0.007)
    for y in (0.20, 0.52):
        s.poly([(0, y * H), (1, y * H), (1, (y + 0.07) * H), (0, (y + 0.07) * H)], "#3a3d48")
        for k in range(16):
            s.oval(0.03 + k / 16, (y + 0.035) * H, 0.009, 0.009, "#8b8f9c")
    s.poly([(0, 0.82 * H), (1, 0.82 * H), (1, H), (0, H)], INK)
    for k in range(-1, 9):
        x = k / 8; s.poly([(x + 0.05, 0.855 * H), (x + 0.115, 0.855 * H), (x + 0.075, 0.965 * H), (x + 0.010, 0.965 * H)], ORANGE if k % 2 else BONE)
    return s.done(None)


def clock(w, h):
    """The station clock: bars for hours, hands stopped, cracked glass."""
    s = Sheet(w, h); s.oval(0.5, 0.5, 0.495, 0.495, INK); s.oval(0.5, 0.5, 0.44, 0.44, BONE)
    for k in range(12):
        q = k * math.pi / 6; r = 0.30 if k % 3 == 0 else 0.35; s.line([(0.5 + r * math.cos(q), 0.5 + r * math.sin(q)), (0.5 + 0.40 * math.cos(q), 0.5 + 0.40 * math.sin(q))], INK, 0.045 if k % 3 == 0 else 0.022)
    s.line([(0.5, 0.5), (0.34, 0.30)], INK, 0.05, 0.03); s.line([(0.5, 0.5), (0.72, 0.24)], INK, 0.032, 0.016); s.line([(0.5, 0.5), (0.56, 0.82)], PINK, 0.012); s.oval(0.5, 0.5, 0.045, 0.045, PINK)
    for a, b, c in (((0.78, 0.86), (0.66, 0.66), (0.70, 0.50)), ((0.66, 0.66), (0.48, 0.70), (0.40, 0.84)), ((0.66, 0.66), (0.90, 0.60), (0.93, 0.62))):
        s.line([a, b, c], "#6a6250", 0.008, 0.004)
    return s.done(None)


def window(w, h, kind):
    """A window in a drowned house, lit: curtain, plant, cat, or only the light."""
    col = (SODIUM, "#ffd27a", MINT, "#ff8a5a")[kind]; s = Sheet(w, h, col); H = s.H; s.dots(0, 0, 1, H, "#ffffff", 0.09, 0.42, 0.0)
    if kind == 0:
        s.poly([(0, 0), (0.42, 0), (0.24, 0.55 * H), (0.20, H), (0, H)], "#7a2a1e"); s.poly([(1, 0), (0.70, 0), (0.84, 0.55 * H), (0.86, H), (1, H)], "#7a2a1e")
    elif kind == 1:
        _sitter(s, 0.5, H, 0.80 * H)
    elif kind == 2:
        s.poly([(0.30, H), (0.70, H), (0.66, 0.78 * H), (0.34, 0.78 * H)], INK); [s.line([(0.5, 0.78 * H), (0.5 + 0.3 * math.sin(q), 0.78 * H - 0.55 * math.cos(q))], INK, 0.05, 0.02) for q in (-1.0, -0.5, 0, 0.5, 1.0)]
    else:
        s.oval(0.5, 0.86 * H, 0.22, 0.20, INK); s.oval(0.62, 0.64 * H, 0.13, 0.12, INK); s.poly([(0.51, 0.60 * H), (0.53, 0.46 * H), (0.61, 0.55 * H)], INK); s.poly([(0.73, 0.60 * H), (0.72, 0.46 * H), (0.64, 0.55 * H)], INK)
    s.line([(0.5, 0), (0.5, H)], INK, 0.05); s.line([(0, 0.42 * H), (1, 0.42 * H)], INK, 0.05); s.poly([(0, 0), (1, 0), (1, H), (0, H)], None, INK, 0.12)
    return s.done(None)


# ------------------------------------------------------------------------------------------------ one sheet for all of them
CELLS = [("moth", 1024, 742), ("body", 624, 312), ("eye", 672, 856), ("hand", 400, 400), ("crab", 512, 512), ("eelhead", 512, 340), ("punk0", 224, 392), ("punk1", 224, 392), ("punk2", 224, 392), ("room0", 320, 240), ("room1", 320, 240), ("room2", 320, 240), ("room3", 320, 240),
         ("fish0", 384, 200), ("fish1", 384, 200), ("face", 320, 320), ("side", 640, 176), ("leaf", 448, 336), ("clock", 224, 224), ("post0", 128, 176), ("post1", 128, 176), ("post2", 128, 176), ("post3", 128, 176), ("win0", 104, 136), ("win1", 104, 136), ("win2", 104, 136), ("win3", 104, 136),
         ("rat0", 192, 240), ("rat1", 192, 240), ("rat2", 192, 240), ("rat3", 192, 240), ("rat4", 192, 240), ("hmouth0", 192, 96), ("hmouth1", 192, 96), ("heye0", 88, 88), ("heye1", 88, 88)]
SIZE = 2048


def _pack():
    """Tallest first, each at the highest free place, 6 px between neighbors; when that does not fit, the order is shuffled a little until it does."""
    r = np.random.default_rng(7)
    for go in range(400):
        at, top = {}, np.full(SIZE, 3)
        for name, w, h in sorted(CELLS, key=lambda c: (-(c[2] + (r.uniform(-90, 90) if go else 0)), -c[1])):
            best = min((int(top[x:x + w + 6].max()), x) for x in range(3, SIZE - w - 2, 8 if go else 4)); y, x = best
            if y + h + 3 > SIZE:
                break
            at[name] = (x, y, w, h); top[x:x + w + 6] = y + h + 6
        if len(at) == len(CELLS):
            return at
    raise SystemExit("the picture sheet is full")


AT = _pack()


def cell(name, inset=1.0):
    """(u0, v0, u1, v1) of a picture, v up, times PM."""
    x, y, w, h = AT[name]; return ((x + inset) / SIZE * PM, (1 - (y + h - inset) / SIZE) * PM, (x + w - inset) / SIZE * PM, (1 - (y + inset) / SIZE) * PM)


BODY = (0.16, 0.15, 624 / (742 / 1024 * 312 / 0.16))                                # the middle of the moth again, twice as sharp and lying on its side: x to 0.16, y from 0.15 down over 0.44


def moth_body(w, h):
    W = int(round(h / BODY[0])); H = int(round(W * 742 / 1024)); y = int(round(BODY[1] * H)); return moth(W, H)[y:y + w, :h].transpose(1, 0, 2)


DRAW = dict(moth=moth, body=moth_body, eye=eye, hand=hand, crab=crab, eelhead=eel_head, face=train_face, side=train_side, leaf=leaf, clock=clock)


def _one(name):
    w, h = AT[name][2:]; k = int(name[-1]) if name[-1].isdigit() else 0
    return name, DRAW[name](w, h) if name in DRAW else fish(w, h, (PINK, COBALT)[k], (ACID, ORANGE)[k]) if name[:4] == "fish" else dict(punk=punk, room=room, post=poster, win=window, rat=rat, hmouth=hmouth, heye=heye)[name[:-1]](w, h, k)


def pictures(size=SIZE, rev=""):
    a = np.zeros((SIZE, SIZE, 4))
    with multiprocessing.get_context("fork").Pool(6) as pool:
        for name, q in pool.imap_unordered(_one, list(AT)):
            x, y, w, h = AT[name]; a[y:y + h, x:x + w] = q
    a = bleed(a); return tg.out(a[..., :3], None, 0.9, alpha=a[..., 3])


# ------------------------------------------------------------------------------------------------
# what the drains are made of
def _print(size, ss, bg):
    """A picture that repeats: (image, draw function that draws a shape in every neighbor it reaches)."""
    n = size * ss; im = Image.new("RGB", (n, n), _c(bg)[:3]); d = ImageDraw.Draw(im)

    def poly(p, col):
        x, y = [q[0] for q in p], [q[1] for q in p]
        for sx in (-1, 0, 1):
            for sy in (-1, 0, 1):
                if max(x) + sx > 0 and min(x) + sx < 1 and max(y) + sy > 0 and min(y) + sy < 1:
                    d.polygon([((a + sx) * n, (b + sy) * n) for a, b in p], fill=_c(col)[:3])
    return im, poly


def _blob(x, y, r, n=24, seed=0, wob=0.16, sq=1.0, turn=0.0):
    q = np.arange(n) * 2 * math.pi / n; p = np.random.default_rng(seed).uniform(0, 6.3, 3); k = r * (1 + wob * np.sin(2 * q + p[0]) + 0.6 * wob * np.sin(3 * q + p[1]) + 0.4 * wob * np.sin(5 * q + p[2])); a, b = k * np.cos(q), k * np.sin(q) * sq; return [(x + u * math.cos(turn) - v * math.sin(turn), y + u * math.sin(turn) + v * math.cos(turn)) for u, v in zip(a, b)]


def _dots(a, size, n, amount, ink):
    """Halftone over a finished picture: amount 0..1 where the dots grow."""
    X, Y = nz.grid(size); u, v = (X + Y) * n, (X - Y) * n; d = np.hypot(u - np.floor(u) - 0.5, v - np.floor(v) - 0.5); k = tg.smooth(0.06, -0.06, d - 0.60 * np.sqrt(np.clip(amount, 0, 1)))[..., None]; return a * (1 - k) + tg.rgb(ink)[:3] * k


def _finish(im, size):
    return np.asarray(im.resize((size, size), Image.LANCZOS), float) / 255


def wet_brick(size=1024, rev="", rows=16, cols=8):
    """Brick as a print, 8 m a tile: a net of pale bricks laid through dark ones, a painted brick in every mesh, ink joints, one wet edge cut into each, slime that hangs from the joints."""
    im, poly = _print(size, 2, "#17101c"); r = np.random.default_rng(3); dark, pale = ("#7d4a4e", "#8c5650", "#6c4256", "#7a5046"), ("#cf9a6c", "#dcae7c"); jx, jy = 0.0052, 0.0052
    for j in range(rows):
        for i in range(cols):
            x2, w, h = 2 * i + j % 2, 1 / cols, 1 / rows; net = (x2 + j) % 16 == 0 or (x2 - j) % 16 == 0; mid = abs((x2 + 8) % 16 - 8) + abs(j - 8) <= 2 or abs(x2 - 8) + min(j, 16 - j) <= 2; c = ("#2fa596" if j in range(4, 13) else "#d8487e") if mid else pale[r.integers(2)] if net else dark[r.integers(4)]
            x0, y0 = i * w + 0.5 * w * (j % 2) + jx, j * h + jy; x1, y1 = x0 + w - 2 * jx, y0 + h - 2 * jy; q = r.uniform(-0.003, 0.003, 8); poly([(x0 + q[0], y0 + q[1]), (x1 + q[2], y0 + q[3]), (x1 + q[4], y1 + q[5]), (x0 + q[6], y1 + q[7])], c)
            a, b = np.sort(r.uniform(0.06, 0.94, 2)); hi = tg.rgb(c)[:3]
            if b - a > 0.25:
                poly([(x0 + a * w, y0 + 0.006), (x0 + b * w * 0.94, y0 + 0.006), (x0 + b * w * 0.90, y0 + 0.0115), (x0 + (a + 0.03) * w, y0 + 0.0105)], "#%02x%02x%02x" % tuple(int(255 * min(1, v * 1.25 + 0.16)) for v in hi))
            if r.random() < 0.16:                                            # a corner knocked off
                poly([(x1 + 0.002, y1 + 0.002), (x1 - 0.022, y1 + 0.002), (x1 + 0.002, y1 - 0.018)], "#17101c")
    for k in range(13):                                                      # slime
        x, y, w = r.uniform(), r.integers(0, rows) / rows, r.uniform(0.03, 0.075); n = 7; low = [(x + w * (u - 0.5), y + (0.012 + r.uniform(0.0, 0.055) * (0 < e < n - 1))) for e, u in enumerate(np.linspace(0, 1, n))]
        for g, c in ((0.0045, "#17101c"), (0.0, "#3f9a7c")):
            p = [(x - w * 0.5 - g, y - g)]
            for a, b in low:
                p += [(a - 0.0042 - g, b - 0.010), (a - 0.0032 - g, b + g * 1.3), (a + 0.0032 + g, b + g * 1.3), (a + 0.0042 + g, b - 0.010)]
            poly(p + [(x + w * 0.5 + g, y - g)], c)
    a = _finish(im, size); f = tg.n01(size, 3, 4, 5); a = _dots(a, size, 48, 0.46 * tg.smooth(0.52, 0.82, f), "#2a1630"); m = (a.max(2) < 0.16).astype(float); return tg.out(np.clip(a * (0.92 + 0.14 * tg.n01(size, 5, 4, 6))[..., None], 0, 1), (1 - m) * 0.7, 0.6)


def slab(size=512, rev=""):
    """Poured concrete as a print, 9 m a tile: boards in three pale tones with ink seams, stains that run down in flat tongues, cracks, dots in the shade."""
    im, poly = _print(size, 3, "#d8cfc0"); r = np.random.default_rng(21); n = 6
    for j in range(n):
        poly([(-0.01, j / n), (1.01, j / n), (1.01, (j + 1) / n), (-0.01, (j + 1) / n)], ("#d9d0c2", "#c8bcb0", "#e4dccd", "#cfc4ba")[(j * 3 + 1) % 4])
    for x, y, w, h in ((0.12, 1 / 6, 0.07, 0.36), (0.40, 0.5, 0.10, 0.30), (0.66, 0.0, 0.06, 0.42), (0.88, 2 / 3, 0.08, 0.27)):
        poly([(x - w / 2, y), (x + w / 2, y), (x + w * 0.42, y + h * 0.5), (x + w * 0.16, y + h * 0.62), (x + w * 0.10, y + h), (x - w * 0.08, y + h * 0.72), (x - w * 0.30, y + h * 0.84), (x - w * 0.42, y + h * 0.4)], "#a5929a")
    for j in range(n):
        q = np.linspace(0, 1, 14); o = 0.0022 + 0.0022 * r.random(14); o[-1] = o[0]; poly([(a, j / n - b) for a, b in zip(q, o)] + [(a, j / n + b) for a, b in zip(q[::-1], o[::-1])], "#2b1f2e")
        for x in r.uniform(0, 1, 2):
            poly(_blob(x, (j + 0.18) / n, 0.007, 10, 1, 0.0), "#2b1f2e")
    for k in range(6):
        p = np.array([r.uniform(), r.uniform()]); a = r.uniform(0, 6.3); w = 0.0055
        for _ in range(6):
            a += r.uniform(-0.8, 0.8); e = p + 0.05 * np.array([math.cos(a), math.sin(a)]); o = np.array([-math.sin(a), math.cos(a)]); w2 = w * 0.72; poly([tuple(p - o * w), tuple(e - o * w2), tuple(e + o * w2), tuple(p + o * w)], "#2b1f2e"); p, w = e, w2
    a = _finish(im, size); a = _dots(a, size, 40, 0.40 * tg.smooth(0.55, 0.85, tg.n01(size, 3, 3, 24)), "#8a7480"); return tg.out(np.clip(a, 0, 1), a.mean(2), 0.9)


def front(size=1024, rev=""):
    """House fronts, four windows across and four floors up (one tile). Pale plaster that takes the tint, ink frames, shutters, boards, eyes behind the glass, washing, a pipe."""
    n = size * 2; im = Image.new("RGB", (n, n), _c("#e9e0d0")[:3]); d = ImageDraw.Draw(im); r = np.random.default_rng(8); ink = "#1a1222"

    def poly(p, c, i=0, j=0):                                                # x 0..1 across a bay, y 0..1 down a floor; what leaves the picture comes back on the other side
        for sx in (-4, 0, 4):
            for sy in (-4, 0, 4):
                q = [((i + sx + a) / 4 * n, (j + sy + b) / 4 * n) for a, b in p]
                if max(e[0] for e in q) > 0 and min(e[0] for e in q) < n and max(e[1] for e in q) > 0 and min(e[1] for e in q) < n:
                    d.polygon(q, fill=_c(c)[:3])
    box = lambda x0, y0, x1, y1, c, i, j: poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], c, i, j)  # noqa: E731
    for k, (x, y, q) in enumerate(((0.9, 0.7, 0.55), (2.6, 1.9, 0.62), (3.4, 3.4, 0.50), (1.2, 3.0, 0.48))):                       # plaster that fell off: brick below
        poly(_blob(x, y, q + 0.03, 26, 60 + k, 0.24), ink); poly(_blob(x, y, q, 26, 60 + k, 0.24), "#a8584a")
        for v in np.arange(y - q, y + q, 0.09):
            for u in np.arange(x - q, x + q, 0.20):
                u_ = u + 0.10 * (int(round(v / 0.09)) % 2)
                if math.hypot(u_ - x, v - y) < q * 0.70:
                    box(u_, v, u_ + 0.165, v + 0.062, ("#c8785a", "#b8644e", "#d89068")[r.integers(3)], 0, 0)
    for j in range(4):
        box(0, 0.965, 4, 1.0, ink, 0, j); box(0, 0.93, 4, 0.965, "#fff6e2", 0, j); box(0, 0.918, 4, 0.93, ink, 0, j)
        if j % 2 == 0:
            for u in np.arange(0, 4, 0.125):
                box(u, 0.0, u + 0.06, 0.045, ink, 0, j)
    glass = "#33264e"
    for j in range(4):
        for i in range(4):
            k = (i * 5 + j * 3) % 8; x0, x1, y0, y1 = 0.24, 0.76, 0.17, 0.83; box(x0 - 0.05, y0 - 0.05, x1 + 0.05, y1 + 0.05, ink, i, j); box(x0 - 0.018, y0 - 0.018, x1 + 0.018, y1 + 0.018, "#fff6e2", i, j); box(x0, y0, x1, y1, ink, i, j); box(x0 + 0.02, y0 + 0.02, x1 - 0.02, y1 - 0.02, glass, i, j)
            poly([(x0 + 0.02, y0 + 0.34), (x0 + 0.36, y0 + 0.02), (x0 + 0.46, y0 + 0.02), (x0 + 0.02, y0 + 0.44)], "#6a58a0", i, j); poly([(x0 + 0.02, y0 + 0.50), (x0 + 0.49, y0 + 0.08), (x0 + 0.49, y0 + 0.13), (x0 + 0.02, y0 + 0.55)], "#6a58a0", i, j)
            if k in (0, 5):                                                  # shutters
                for a, b in ((0.04, 0.24), (0.76, 0.96)):
                    box(a - 0.01, y0 - 0.03, b + 0.01, y1 + 0.03, ink, i, j); box(a + 0.01, y0 - 0.01, b - 0.01, y1 + 0.01, "#4fb0a4" if k else "#e8708a", i, j)
                    for v in np.arange(y0 + 0.04, y1 - 0.02, 0.075):
                        box(a + 0.035, v, b - 0.035, v + 0.026, ink, i, j)
            elif k == 1:                                                     # boards
                for v, q in ((0.24, 0.07), (0.46, -0.06), (0.66, 0.05)):
                    for g, c in ((0.014, ink), (0.0, "#d8a868")):
                        poly([(0.15 - g, v + q - g), (0.85 + g, v - q - g), (0.85 + g, v - q + 0.12 + g), (0.15 - g, v + q + 0.12 + g)], c, i, j)
            elif k == 2:                                                     # somebody is awake
                for u in (0.42, 0.58):
                    poly(_blob(u, 0.52, 0.062, 14, 1, 0.0, 1.1), "#ffe05a", i, j); poly(_blob(u + 0.012, 0.53, 0.024, 8, 1, 0.0, 1.4), ink, i, j)
                poly([(0.34, 0.42), (0.48, 0.47), (0.48, 0.50), (0.34, 0.46)], ink, i, j); poly([(0.66, 0.42), (0.52, 0.47), (0.52, 0.50), (0.66, 0.46)], ink, i, j)
            elif k in (3, 6):                                                # a box of weeds
                for u in np.linspace(0.24, 0.76, 9):
                    q = r.uniform(-0.05, 0.05); h = r.uniform(0.12, 0.30); poly([(u - 0.028, 0.86), (u + 0.028, 0.86), (u + q, 0.86 - h)], ink, i, j); poly([(u - 0.017, 0.86), (u + 0.017, 0.86), (u + q, 0.88 - h)], "#58b078", i, j)
                box(0.18, 0.80, 0.82, 0.915, ink, i, j); box(0.20, 0.82, 0.80, 0.90, "#e07a48", i, j)
            else:
                box(0.485, y0, 0.515, y1, ink, i, j); box(x0, 0.44, x1, 0.47, ink, i, j)
            if k not in (1, 2, 3, 6):
                box(0.485, y0, 0.515, y1, ink, i, j)
    for x, w, c in ((0.0, 0.05, "#7a8a98"),):                                 # the rain pipe
        box(x - w - 0.02, 0, x + w + 0.02, 4, ink, 0, 0); box(x - w, 0, x + w, 4, c, 0, 0); box(x - w * 0.6, 0, x - w * 0.2, 4, "#c8d8e0", 0, 0)
        for j in range(4):
            box(x - w - 0.05, j + 0.30, x + w + 0.05, j + 0.36, ink, 0, 0)
    for (a, b, y), cs in (((1.02, 2.98, 1.04), ("#f4ecd4", "#e8508a", "#4fb0a4", "#f2b63a")), ((2.1, 4.1, 3.02), ("#f2b63a", "#f4ecd4", "#7a68c8"))):      # washing between the floors
        q = np.linspace(a, b, 15); c = y + 0.10 * (1 - ((q - (a + b) / 2) / ((b - a) / 2)) ** 2); poly([(u, v - 0.008) for u, v in zip(q, c)] + [(u, v + 0.008) for u, v in zip(q[::-1], c[::-1])], ink)
        for m, col in enumerate(cs):
            u = a + (m + 0.6) / (len(cs) + 0.2) * (b - a); v = np.interp(u, q, c)
            for g, c_ in ((0.018, ink), (0.0, col)):
                if m % 2:
                    poly([(u - 0.13 - g, v - g), (u + 0.13 + g, v - g), (u + 0.13 + g, v + 0.34 + g), (u + 0.02 + g, v + 0.34 + g), (u, v + 0.14 + g), (u - 0.02 - g, v + 0.34 + g), (u - 0.13 - g, v + 0.34 + g)], c_)
                else:
                    poly([(u - 0.20 - g, v - g), (u + 0.20 + g, v - g), (u + 0.20 + g, v + 0.13 + g), (u + 0.11 + g, v + 0.13 + g), (u + 0.11 + g, v + 0.34 + g), (u - 0.11 - g, v + 0.34 + g), (u - 0.11 - g, v + 0.13 + g), (u - 0.20 - g, v + 0.13 + g)], c_)
    a = _finish(im, size); a = _dots(a, size, 52, 0.42 * tg.smooth(0.50, 0.82, tg.n01(size, 3, 3, 9)), "#6a4a68"); return tg.out(np.clip(a, 0, 1), None, 0.9)


def tiles(size=512, rev=""):
    """Station tiles: cream, glazed, chipped, brown water marks. Tinted per band."""
    a = np.array(tg.tiles(size, 31, "#e8e2d0", "#4a4640", 8, 0.05, 0.10)["albedo"]); m = tg.smooth(0.55, 0.8, tg.n01(size, 3, 5, 32)); a = a * (1 - 0.45 * m[..., None]) + 0.45 * m[..., None] * tg.rgb("#5a4a34")[:3] * a; i, j = np.meshgrid(np.arange(size) * 8 // size, np.arange(size) * 8 // size); lost = nz.rand01(i, j, seed=8) > 0.93; a[lost] = a[lost] * 0.16 + 0.04
    Y, X = np.mgrid[0:size, 0:size] / size; c = (X * 8) % 1; d = (Y * 8) % 1; gl = tg.smooth(0.12, 0.05, np.abs(c - 0.25)) * tg.smooth(0.30, 0.2, np.abs(d - 0.35)); a = a + 0.25 * gl[..., None] * ~lost[..., None]
    return tg.out(np.clip(a, 0, 1), None, 0.4)


def flat_paint(size=256, rev=""):
    n = tg.n01(size, 5, 5, 2); g = tg.n01(size, 40, 2, 3); return tg.out(np.ones((size, size, 3)) * (0.84 + 0.16 * n + 0.06 * (g - 0.5))[..., None], None, 0.9)


def black_water(size=1024, rev=""):
    """The flood as a print, 26 m a tile: long crests with a gouged belly on deep green, oil rainbows, a bright lip."""
    im, poly = _print(size, 2, "#123038"); r = np.random.default_rng(41); rows = 13
    for j in range(rows):
        x = r.uniform(); end = x + 1
        while x < end - 0.05:
            L = min(r.uniform(0.10, 0.34), end - x - 0.02); y = (j + 0.5) / rows + r.uniform(-0.012, 0.012); u = np.linspace(0, 1, 15); lift = 0.020 * np.sin(u * 5 + j) + 0.010 * np.sin(u * 11 + j * 2); f = np.minimum(u / 0.3, (1 - u) / 0.7).clip(0, 1) ** 0.8; t = r.uniform(0.012, 0.022); up = [(x + a * L, y + b - 0.5 * t * c) for a, b, c in zip(u, lift, f)]; m = max(3, int(L * 60)); low = [(x + a * L, y + np.interp(a, u, lift) + np.interp(a, u, f) * t * (0.15 if e % 2 else 0.85)) for e, a in enumerate(np.linspace(1, 0, 2 * m))]
            poly(up + low, ("#1f5a62", "#2a7274", "#1f5a62", "#2c4f78")[r.integers(4)])
            if L > 0.17:
                poly([(a, b - 0.0042) for a, b in up] + [(a, b - 0.0042 - 0.0044 * c) for (a, b), c in zip(up[::-1], f[::-1])], "#8ed8c4")
            x += L + r.uniform(0.02, 0.07)
    for k, (x, y, q) in enumerate(((0.24, 0.30, 0.055), (0.74, 0.72, 0.070), (0.62, 0.14, 0.035))):
        for m, c in enumerate(("#0d1018", "#5a2a9c", "#d8307e", "#ff8a24", "#ffd640", "#2fd0b4", "#123038")):
            poly(_blob(x, y, q * (1 - 0.14 * m), 30, 70 + k, 0.24, 0.5), c)
    return tg.out(np.clip(_finish(im, size), 0, 1), None, 0.3)


def holes(size=512, rev=""):
    """Four strips, bottom to top, each a quarter of the tile: grate bars, railing, chain-link, ladder. Tile = 8 m, so a strip is 2 m high."""
    im = Image.new("L", (size * 2, size * 2), 0); d = ImageDraw.Draw(im); k = size * 2; q = k // 4
    for i in range(16):                                                      # grate: bars every half meter
        x = int((i + 0.5) * k / 16); d.rectangle([x - 11, 3 * q, x + 11, k], fill=255)
    d.rectangle([0, 3 * q, k, 3 * q + 22], fill=255); d.rectangle([0, k - 22, k, k], fill=255); d.rectangle([0, 3 * q + q // 2 - 9, k, 3 * q + q // 2 + 9], fill=255)
    for i in range(4):                                                       # railing: posts every two meters, two rails
        x = int((i + 0.5) * k / 4); d.rectangle([x - 10, 2 * q + 10, x + 10, 3 * q - 1], fill=255)
    for y in (2 * q + 10, 2 * q + q // 2):
        d.rectangle([0, y, k, y + 18], fill=255)
    for i in range(-8, 24):                                                  # chain-link
        x = i * k // 16; d.line([(x, q), (x + q, 2 * q)], fill=255, width=11); d.line([(x + q, q), (x, 2 * q)], fill=255, width=11)
    for i in range(16):                                                      # ladder, lying along x
        x = int((i + 0.5) * k / 16); d.rectangle([x - 9, 40, x + 9, q - 40], fill=255)
    d.rectangle([0, 24, k, 52], fill=255); d.rectangle([0, q - 52, k, q - 24], fill=255); a = np.asarray(im.resize((size, size), Image.LANCZOS), float) / 255
    c = np.ones((size, size, 3)) * (0.75 + 0.25 * tg.n01(size, 12, 3, 5))[..., None]; return tg.out(c, None, 0.9, alpha=a)


STRIP = dict(grate=0, rail=1, link=2, ladder=3)


# ------------------------------------------------------------------------------------------------ the only sky
def sky(path, W=2048, H=1024):
    """Low cloud lit from below by the city's sodium lamps, torn open to mint; drowned towers along the horizon. Column 0 looks north (+z), a quarter further is east."""
    n = 2048; f = nz.tile_fbm(n, 4, 6, seed=61, warp=0.9)[:H] * 0.5 + 0.5; g = nz.tile_fbm(n, 9, 5, seed=62, warp=0.6)[:H] * 0.5 + 0.5; el = (0.5 - (np.arange(H) + 0.5) / H) * 180; e = np.clip(el / 90, 0, 1)[:, None]
    base = tg.ramp(np.clip(np.repeat(e, W, 1) ** 0.62 + 0.10 * (f - 0.5), 0, 1), [(0.0, "#ff8a2e"), (0.10, "#e2552a"), (0.24, "#8a2c3a"), (0.46, "#3a1c3c"), (0.75, "#150f24"), (1.0, "#0a0a16")])
    base = np.round(base * 11) / 11 * 0.7 + base * 0.3; v_ = 0.65 * f + 0.35 * g; c = tg.smooth(0.572, 0.580, v_); lit = np.clip(1.15 - np.repeat(e, W, 1) * 2.2, 0, 1)[..., None]; cloud = tg.rgb("#2a1420")[:3] * (1 - lit) + tg.rgb("#c4502a")[:3] * lit; a = base * (1 - 0.62 * c[..., None]) + cloud * 0.62 * c[..., None]; edge = tg.smooth(0.010, 0.006, np.abs(v_ - 0.576)) * tg.smooth(2, 8, el)[:, None]; a = a * (1 - 0.75 * edge[..., None]); belly = tg.smooth(0.590, 0.594, v_) * tg.smooth(0.606, 0.602, v_) * lit[..., 0]; a = a * (1 - 0.6 * belly[..., None]) + tg.rgb("#ff9a4a")[:3] * 0.6 * belly[..., None]
    rv = (nz.tile_fbm(n, 3, 5, seed=66, warp=1.0)[:H] * 0.5 + 0.5) - 0.30 * (1 - tg.smooth(5, 16, el)[:, None] * tg.smooth(60, 34, el)[:, None])
    for lim, col in ((0.690, "#120a18"), (0.700, "#1f6a6c"), (0.735, "#37b894"), (0.775, "#a8f0c8")):                                                           # the tear in the clouds: flat rings of mint inside a black edge
        m = tg.smooth(lim - 0.0015, lim + 0.0015, rv)[..., None]; a = a * (1 - m) + tg.rgb(col)[:3] * m
    im = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).resize((W * 2, H * 2), Image.BICUBIC); d = ImageDraw.Draw(im); w2, h2 = W * 2, H * 2; rng = np.random.default_rng(67); px = w2 / 360.0
    for j in range(64):                                                      # halftone: the sky is a print
        y = 0.5 - (4 + j * 0.75) / 180
        for i in range(480):
            u = (i + 0.5 * (j % 2)) / 480; k = 0.5 + 0.5 * math.sin(u * 2 * math.pi * 2 + 1.0); r = 0.42 * 0.75 * px * max(0, k - 0.35) * (1 - j / 64)
            if r > 1.0:
                q = im.getpixel((int(u * w2) % w2, int(y * h2))); d.ellipse([u * w2 - r, y * h2 - r, u * w2 + r, y * h2 + r], fill=tuple(int(v * 0.62) for v in q))
    for far, col, lo, hi, cnt in ((1, "#7a3026", 3, 11, 110), (0, "#1c1018", 1.5, 8, 80)):
        for _ in range(cnt):
            az, ww, hh = rng.uniform(0, 360), rng.uniform(1.2, 4.4), rng.uniform(lo, hi); x0, x1, y0 = az * px, (az + ww) * px, h2 / 2 - hh * h2 / 180; tilt = rng.uniform(-0.05, 0.05) * hh * h2 / 180
            for sh in (0, -w2):
                d.polygon([(x0 + sh, h2 / 2 + 40), (x0 + tilt + sh, y0), (x1 + tilt + sh, y0 + rng.uniform(0, 14)), (x1 + sh, h2 / 2 + 40)], fill=_c(col)[:3])
            if not far:
                for _k in range(int(hh * ww * 0.7)):
                    x, y = rng.uniform(x0 + 6, max(x0 + 7, x1 - 14)), rng.uniform(y0 + 10, h2 / 2 - 6); d.rectangle([x, y, x + 6, y + 8], fill=_c((SODIUM, SODIUM, MINT, "#ffe0a0")[rng.integers(4)])[:3])
    d.rectangle([0, h2 // 2 + 4, w2, h2], fill=_c("#140d14")[:3]); im = im.resize((W, H), Image.LANCZOS); os.makedirs(os.path.dirname(path), exist_ok=True); im.save(path)


if __name__ == "__main__":                                                  # python3 underpass_art.py <folder>: look at the sheets
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    a = pictures(); bg = np.array([0.16, 0.14, 0.15]); k = a["alpha"][..., None]; Image.fromarray(((a["albedo"] * k + bg * (1 - k)) * 255).astype(np.uint8)).save(os.path.join(out, "pictures.png"))
    b = eel_body(); k = b["alpha"][..., None]; rows = [np.concatenate([b["albedo"] * k + bg * (1 - k)] + [f(512)["albedo"] for f in (slab, tiles, black_water)], 1), np.concatenate([wet_brick(1024)["albedo"], np.concatenate([np.repeat(holes()["alpha"][..., None], 3, 2)] * 2, 1)[:, :1024].repeat(2, 0)[:1024]], 1)]; Image.fromarray((np.clip(np.concatenate(rows), 0, 1) * 255).astype(np.uint8)).save(os.path.join(out, "stuff.png"))
    sky(os.path.join(out, "sky.png"))
