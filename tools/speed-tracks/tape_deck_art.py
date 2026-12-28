"""Painted pictures for TAPE DECK, all drawn here: thirteen record covers, the woodblock desk, the night window, the machine room, faces.
Every picture is printed like a cheap record sleeve: flat colors on one plate, ink on another that sits a little beside it, halftone dots.
No words, no letters, no numbers, no logos, no real bands.
    python3 tape_deck_art.py <folder> [name ...]        look at the sheets"""
import hashlib
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

KIT = "/home/you/ashfall/tools/mapforge"
if KIT not in sys.path:
    sys.path.insert(0, KIT)
from mapforge import noise as nz, texgen as tg  # noqa: E402

INK, CREAM, PINK, YELLOW, TEAL, RED, COBALT, ORANGE, MINT, VIOLET = "#140d1c", "#f6ead0", "#ff2b88", "#ffc91c", "#16b3a4", "#ee3b28", "#3b63f0", "#ff7d22", "#9ff0c8", "#7a3fe0"
PM = 100.0                                                                   # atlas pictures carry UVs times PM with tile = PM
two = 2 * math.pi


def rev():
    """Changes when this file changes, so the texture cache cannot serve an old picture."""
    return hashlib.sha1(open(__file__).read().encode()).hexdigest()[:10]


def _rgb(h, k=1.0):
    return tuple(int(min(255, 255 * v * k)) for v in (tg.rgb(h) if isinstance(h, str) else h)[:3])


def curve(p, n=10, closed=True):
    """A smooth line through the points."""
    p = np.asarray(p, float); k = len(p); out = []
    for i in range(k if closed else k - 1):
        a, b, c, d = (p[(i + j) % k] if closed else p[min(max(i + j, 0), k - 1)] for j in (-1, 0, 1, 2)); u = np.arange(n)[:, None] / n
        out.append(0.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u ** 2 + (3 * b - a - 3 * c + d) * u ** 3))
    return np.concatenate(out + ([] if closed else [p[-1:]]))


def ell(x, y, rx, ry=None, turn=0.0, a0=0.0, a1=360.0, n=56):
    ry = rx if ry is None else ry; a = np.radians(np.linspace(a0, a1, n, endpoint=a1 - a0 < 359.9)); c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn)); u, v = np.cos(a) * rx, np.sin(a) * ry
    return np.stack([x + u * c - v * s, y + u * s + v * c], 1)


def turned(p, x, y, deg=0.0, k=1.0, flip=False):
    p = np.asarray(p, float) * [-k if flip else k, k]; c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg)); return np.stack([x + p[:, 0] * c - p[:, 1] * s, y + p[:, 0] * s + p[:, 1] * c], 1)


class Sheet(object):
    """Two printing plates. Units: x 0..1 across, y 0..h/w down. Anything painted in INK goes on the ink plate, which prints last and a little beside the colors."""

    def __init__(self, w, h, bg, ss=2):
        self.w, self.h, self.ss, self.k, self.H = w, h, ss, ss * w, h / w; self.c = Image.new("RGB", (w * ss, h * ss), _rgb(bg)); self.i = Image.new("L", (w * ss, h * ss), 0); self.dc, self.di = ImageDraw.Draw(self.c), ImageDraw.Draw(self.i)

    def _q(self, p):
        return [(float(x) * self.k, float(y) * self.k) for x, y in p]

    def fill(self, p, color, line=0.0, vary=0.35):
        q = self._q(p)
        if color == INK:
            self.di.polygon(q, fill=255)
        elif color:
            self.dc.polygon(q, fill=_rgb(color)); self.di.polygon(q, fill=0)
        if line:
            self.stroke(np.concatenate([p, p[:2]]), line, INK, vary)

    def stroke(self, p, w, color=INK, vary=0.35, ends=False):
        """A pen line: thicker on one slant than on the other; ends=True lets it run out to a point at both ends."""
        p = np.asarray(p, float); d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]); n = max(2, int(d[-1] / max(min(0.004, w * 0.22), 0.35 / self.k))); u = np.linspace(0, d[-1], n); x, y = np.interp(u, d, p[:, 0]), np.interp(u, d, p[:, 1])
        a = np.arctan2(np.gradient(y), np.gradient(x)); r = w / 2 * (1 + vary * np.cos(2 * (a - 0.9))); r = r * (0.12 + 0.88 * np.sin(np.clip(u / max(d[-1], 1e-9), 0, 1) * math.pi) ** 0.6) if ends else r; r = np.maximum(r * self.k, 0.6)
        for a_, b_, c_ in zip(x * self.k, y * self.k, r):
            e = [a_ - c_, b_ - c_, a_ + c_, b_ + c_]
            if color == INK:
                self.di.ellipse(e, fill=255)
            else:
                self.dc.ellipse(e, fill=_rgb(color)); self.di.ellipse(e, fill=0)

    def ring(self, x, y, r, w, color=INK, ry=None):
        q = ell(x, y, r, ry, n=90); self.stroke(np.concatenate([q, q[:3]]), w, color, 0)

    def dots(self, p, color, grow, pitch=0.018, turn=28.0, over_ink=False):
        """Halftone inside the outline p (None = everywhere). grow: f(x, y) gives how full the dots are there, 0 to 1."""
        W, H = self.c.size; m = Image.new("L", (W, H), 255 if p is None else 0)
        if p is not None:
            ImageDraw.Draw(m).polygon(self._q(p), fill=255)
        x0, y0, x1, y1 = (0, 0, W, H) if p is None else m.getbbox() or (0, 0, 1, 1); X, Y = np.meshgrid((np.arange(x0, x1) + 0.5) / self.k, (np.arange(y0, y1) + 0.5) / self.k); c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn)); u, v = (X * c + Y * s) / pitch, (-X * s + Y * c) / pitch
        r = 0.72 * np.sqrt(np.clip(grow(X, Y), 0, 1)); on = (np.hypot(u - np.floor(u) - 0.5, v - np.floor(v) - 0.5) < r) & (np.asarray(m.crop((x0, y0, x1, y1))) > 0); box = Image.fromarray((on * 255).astype(np.uint8))
        if color == INK:
            self.i.paste(255, (x0, y0), box)
        else:
            self.c.paste(_rgb(color), (x0, y0), box)
            if over_ink:
                self.i.paste(0, (x0, y0), box)

    def rays(self, x, y, n, color, r=2.0, a0=0.0, r0=0.0):
        for k in range(n):
            a, b = a0 + two * k / n, a0 + two * (k + 0.5) / n; self.fill([(x + r0 * math.cos(a), y + r0 * math.sin(a)), (x + r * math.cos(a), y + r * math.sin(a)), (x + r * math.cos(b), y + r * math.sin(b)), (x + r0 * math.cos(b), y + r0 * math.sin(b))], color)

    def frame(self, w=0.022):
        for p in ([(0, 0), (1, 0), (1, w), (0, w)], [(0, self.H - w), (1, self.H - w), (1, self.H), (0, self.H)], [(0, 0), (w, 0), (w, self.H), (0, self.H)], [(1 - w, 0), (1, 0), (1, self.H), (1 - w, self.H)]):
            self.fill(p, INK)

    def done(self, seed=0, slip=(0.0045, 0.003), wear=0.5, grain=0.035):
        """Pulls the print: colors slip beside the ink, the ink breaks up where the paper is rough."""
        c = np.asarray(self.c, np.float32) / 255.0; i = np.asarray(self.i, np.float32) / 255.0; c = np.roll(c, (int(slip[1] * self.k), int(slip[0] * self.k)), (0, 1)); n = max(c.shape[:2]); s = self.ss
        small = lambda a: a.reshape(self.h, s, self.w, s, -1).mean((1, 3))  # noqa: E731
        c, i = small(c), small(i[..., None])[..., 0]; n = max(self.w, self.h); f = nz.tile_fbm(n, 5, 4, seed=seed)[:self.h, :self.w]; g = nz.tile_fbm(n, max(8, n // 7), 2, seed=seed + 1)[:self.h, :self.w]
        i = i * (1 - wear * tg.smooth(0.30, 0.46, 0.55 * f + 0.62 * g)); c = c * (1 + grain * g[..., None]); chip = tg.smooth(0.50, 0.58, 0.45 * f + 0.75 * g)[..., None] * 0.5 * wear; c = c * (1 - chip) + np.array(tg.rgb(CREAM))[:3] * chip
        return np.clip(c * (1 - i[..., None]) + np.array(tg.rgb(INK))[:3] * i[..., None], 0, 1)


# ================================================================================================ parts of faces
def eye(s, x, y, r, iris=VIOLET, look=(0.0, 0.0), white=CREAM, line=None, lid=0.0, slit=False, veins=0, tilt=0.0):
    """A round eye. look: where the pupil sits, -1..1. lid: how far a heavy lid hangs down, 0..1, tilt: its slope."""
    w = r * 0.14 if line is None else line; s.fill(ell(x, y, r), white, w); rng = np.random.default_rng(int(x * 991 + y * 7919))
    for k in range(veins):
        a = two * (k + rng.uniform(-0.2, 0.2)) / veins; p = [(x + math.cos(a + q) * r * u, y + math.sin(a + q) * r * u) for u, q in ((0.94, 0), (0.80, 0.10), (0.68, -0.06), (0.58, 0.05))]; s.stroke(p, r * 0.045, RED, 0)
    s.dots(ell(x, y, r * 0.95), "#c9a98a", lambda X, Y: ((Y - y) / r - 0.35) * 1.1, r * 0.17); ix, iy = x + look[0] * r * 0.42, y + look[1] * r * 0.42; s.fill(ell(ix, iy, r * 0.52), iris, w * 0.8)
    s.fill(ell(ix, iy, r * (0.10 if slit else 0.27), r * (0.42 if slit else 0.27)), INK); s.fill(ell(ix - r * 0.20, iy - r * 0.22, r * 0.12), "#ffffff")
    if lid:
        a = np.linspace(math.pi, two, 24); top = np.stack([x + np.cos(a) * r * 1.04, y + np.sin(a) * r * 1.04], 1); yy = y - r + 2 * r * lid; low = [(x + r * 1.0, yy + tilt * r), (x - r * 1.0, yy - tilt * r)]; low = [(px, min(max(py, y - r), y + r)) for px, py in low]; s.fill(np.concatenate([top, low]), INK)


def teeth(s, up, low, n, color=CREAM, w=0.008, long=0.55, rng=None, both=True):
    """Pointed teeth between two curves (same number of points), from above and from below."""
    up, low = np.asarray(up, float), np.asarray(low, float); at = lambda q, u: np.array([np.interp(u * (len(q) - 1), np.arange(len(q)), q[:, j]) for j in (0, 1)]); rng = rng or np.random.default_rng(5)  # noqa: E731
    for a, b in ((up, low), (low, up)) if both else ((up, low),):
        for k in range(n):
            u0, u1 = k / n, (k + 1) / n; p, q = at(a, u0), at(a, u1); m = (u0 + u1) / 2 + rng.uniform(-0.12, 0.12) / n; t_ = at(a, m) + (at(b, m) - at(a, m)) * long * rng.uniform(0.7, 1.1); s.fill(np.array([p, t_, q]), color, w)


def bolt(x, y, k, turn=0.0, flip=False):
    return turned(np.array([(0.12, -1.0), (-0.52, 0.10), (-0.10, 0.06), (-0.30, 1.0), (0.56, -0.20), (0.10, -0.14), (0.46, -1.0)]), x, y, turn, k, flip)


def star(x, y, r0, r1, n, turn=0.0):
    a = np.arange(2 * n) * math.pi / n + math.radians(turn) - math.pi / 2; r = np.where(np.arange(2 * n) % 2 == 0, r0, r1); return np.stack([x + r * np.cos(a), y + r * np.sin(a)], 1)


def bat(x, y, k, turn=0.0):
    half = [(0, -0.16), (0.10, -0.34), (0.16, -0.14), (0.42, -0.46), (1.0, -0.30), (0.80, 0.02), (0.60, -0.02), (0.46, 0.22), (0.26, 0.08), (0.12, 0.30), (0, 0.42)]; return turned(np.array(half + [(-a, b) for a, b in half[-2:0:-1]]), x, y, turn, k)


def ghost(x, y, k, lean=0.0, legs=4):
    a = np.linspace(math.pi, two, 14); top = np.stack([np.cos(a) * 0.62, -0.35 + np.sin(a) * 0.65], 1); n = legs * 2; hem = [(0.70 - 1.40 * j / n, 0.95 if j % 2 == 0 else 0.68) for j in range(n + 1)]; p = np.concatenate([top, [(0.66, 0.2)], hem, [(-0.66, 0.2)]]); p[:, 0] += lean * (p[:, 1] - 0.3) * -0.5; return turned(p, x, y, 0, k)


# ================================================================================================ the covers (each 1 x 1)
def cyclops(s):
    s.rays(0.5, 0.60, 13, "#0c6f72"); s.dots(None, "#0a4f5c", lambda X, Y: (Y - 0.45) * 1.1, 0.022)
    for q in (-1, 1):                                                        # arms and horns
        s.fill(curve([(0.5 + q * 0.30, 0.60), (0.5 + q * 0.43, 0.44), (0.5 + q * 0.38, 0.22), (0.5 + q * 0.45, 0.14), (0.5 + q * 0.47, 0.24), (0.5 + q * 0.52, 0.46), (0.5 + q * 0.40, 0.76)], 8), "#b4e03a", 0.016); s.fill(curve([(0.5 + q * 0.12, 0.22), (0.5 + q * 0.27, 0.06), (0.5 + q * 0.23, 0.26)], 8), CREAM, 0.014)
    body = curve([(0.5, 0.13), (0.70, 0.18), (0.81, 0.38), (0.83, 0.62), (0.90, 0.88), (0.84, 1.06), (0.16, 1.06), (0.10, 0.88), (0.17, 0.62), (0.19, 0.38), (0.30, 0.18)], 10); s.fill(body, "#b4e03a", 0.020); s.dots(body, "#5da524", lambda X, Y: (np.hypot(X - 0.42, Y - 0.40) - 0.28) * 2.0, 0.020)
    eye(s, 0.5, 0.36, 0.185, PINK, (0.15, 0.2), veins=9); s.stroke(curve([(0.27, 0.19), (0.5, 0.105), (0.73, 0.19)], 10, False), 0.040, INK, 0.2, True); up = curve([(0.20, 0.66), (0.36, 0.63), (0.5, 0.67), (0.64, 0.63), (0.80, 0.66)], 8, False); low = curve([(0.20, 0.68), (0.34, 0.88), (0.5, 0.92), (0.66, 0.88), (0.80, 0.68)], 8, False)
    s.fill(np.concatenate([up, low[::-1]]), "#8c1440", 0.018); s.fill(curve([(0.38, 0.88), (0.5, 0.78), (0.62, 0.88), (0.5, 0.915)], 8), PINK, 0.010); teeth(s, up, low, 9, CREAM, 0.008, 0.42)
    for x, y, r in ((0.27, 0.50, 0.022), (0.75, 0.52, 0.028), (0.70, 0.58, 0.016), (0.30, 0.57, 0.014)):
        s.fill(ell(x, y, r), "#5da524", 0.006)


def bolt_eye(s):
    s.dots(None, ORANGE, lambda X, Y: 1.15 - np.hypot(X - 0.5, Y - 0.5) * 0.4 - (1 - np.abs(X - Y)) * 0.55, 0.030, 45); s.rays(0.5, 0.5, 9, "#ffe27a", 1.2, 0.2, 0.30)
    b = bolt(0.5, 0.5, 0.50); s.fill(b + [0.030, 0.030], INK); s.fill(b, VIOLET, 0.024); s.dots(b, "#40189a", lambda X, Y: (Y - 0.30) * 0.9 + (X - 0.5) * 1.4, 0.018); s.stroke([(0.515, 0.06), (0.31, 0.475)], 0.016, "#c79cff", 0, True); eye(s, 0.49, 0.49, 0.125, YELLOW, (-0.1, 0.1), slit=True, veins=6)
    for x, y, k, a in ((0.14, 0.22, 0.10, 30), (0.87, 0.80, 0.11, 25), (0.86, 0.24, 0.075, -20), (0.13, 0.80, 0.08, -15)):
        s.fill(bolt(x, y, k, a), CREAM, 0.012)


def moon(s):
    s.dots(None, "#5a2a9e", lambda X, Y: 0.25 + 0.9 * Y, 0.026); rng = np.random.default_rng(3)
    for _ in range(26):
        s.fill(star(rng.uniform(0.03, 0.97), rng.uniform(0.03, 0.6), rng.uniform(0.006, 0.018), 0.004, 4), CREAM)
    m = ell(0.56, 0.38, 0.31); s.fill(ell(0.56, 0.38, 0.36), "#8a4fe0"); s.fill(m, "#ffe9a8", 0.020); s.dots(m, "#d99a3a", lambda X, Y: (np.hypot(X - 0.47, Y - 0.29) - 0.24) * 2.6, 0.018)
    for x, y, r in ((0.40, 0.24, 0.030), (0.73, 0.24, 0.022), (0.76, 0.48, 0.034), (0.66, 0.14, 0.020)):
        s.fill(ell(x, y, r, r * 0.8), "#d99a3a", 0.007)
    for q, x in ((-1, 0.46), (1, 0.65)):
        s.fill(curve([(x - 0.065, 0.36 - q * 0.030), (x, 0.31), (x + 0.065, 0.36 + q * 0.030), (x, 0.405)], 8), CREAM, 0.012); s.fill(ell(x - 0.01, 0.365, 0.020), INK); s.stroke([(x - q * 0.075, 0.325), (x + q * 0.075, 0.275)][::1], 0.022, INK, 0.2)
    up = curve([(0.40, 0.50), (0.56, 0.535), (0.73, 0.48)], 9, False); low = curve([(0.40, 0.50), (0.57, 0.625), (0.73, 0.48)], 9, False); s.fill(np.concatenate([up, low[::-1]]), CREAM, 0.012)
    for u in range(3, 17, 2):
        s.stroke([up[u], low[u]], 0.007, INK, 0)
    s.fill([(0, 0.76), (0.18, 0.67), (0.34, 0.74), (0.55, 0.66), (0.78, 0.75), (1, 0.68), (1, 1), (0, 1)], TEAL, 0.014); s.dots([(0, 0.70), (1, 0.64), (1, 1), (0, 1)], "#0b5a5e", lambda X, Y: (Y - 0.68) * 3.0, 0.018); s.fill([(0, 0.90), (0.20, 0.82), (0.5, 0.92), (0.8, 0.83), (1, 0.89), (1, 1), (0, 1)], INK)
    for x, y, k in ((0.17, 0.20, 0.11), (0.27, 0.52, 0.075), (0.90, 0.60, 0.085)):
        s.fill(bat(x, y, k, 8), INK)
    s.stroke([(0.10, 0.90), (0.115, 0.70), (0.10, 0.60)], 0.026, INK, 0.2)
    for a, b in (((0.112, 0.74), (0.20, 0.62)), ((0.112, 0.70), (0.03, 0.60)), ((0.17, 0.66), (0.23, 0.655)), ((0.06, 0.635), (0.05, 0.56))):
        s.stroke([a, b], 0.014, INK, 0.2)


def mouth(s):
    s.dots(None, "#c4126a", lambda X, Y: np.hypot(X - 0.5, Y - 0.5) * 1.3 - 0.25, 0.024); out = curve([(0.05, 0.50), (0.24, 0.22), (0.42, 0.13), (0.5, 0.18), (0.58, 0.13), (0.76, 0.22), (0.95, 0.50), (0.78, 0.78), (0.5, 0.89), (0.22, 0.78)], 12); s.fill(out, RED, 0.024); s.dots(out, "#8f1226", lambda X, Y: (Y - 0.55) * 2.0, 0.018)
    inn = curve([(0.13, 0.50), (0.30, 0.31), (0.5, 0.28), (0.70, 0.31), (0.87, 0.50), (0.70, 0.70), (0.5, 0.76), (0.30, 0.70)], 12); s.fill(inn, "#4a0a2c", 0.018); up = curve([(0.13, 0.50), (0.30, 0.31), (0.5, 0.28), (0.70, 0.31), (0.87, 0.50)], 10, False); low = curve([(0.13, 0.50), (0.30, 0.70), (0.5, 0.76), (0.70, 0.70), (0.87, 0.50)], 10, False)
    s.fill(curve([(0.28, 0.66), (0.36, 0.52), (0.5, 0.50), (0.64, 0.52), (0.72, 0.66), (0.60, 0.97), (0.5, 1.02), (0.40, 0.97)], 10), PINK, 0.018); s.stroke([(0.5, 0.56), (0.505, 0.86)], 0.012, "#a80f52", 0, True)
    s.fill(ell(0.5, 0.72, 0.105, 0.085), INK); s.ring(0.5, 0.72, 0.080, 0.006, "#6a4a90", 0.062); s.fill(ell(0.5, 0.72, 0.038, 0.030), YELLOW, 0.006); teeth(s, up, low, 9, CREAM, 0.010, 0.36, both=False)
    for x in (0.20, 0.80):
        teeth(s, np.array([(x - 0.05, 0.60), (x + 0.05, 0.62)]) if x < 0.5 else np.array([(x - 0.05, 0.62), (x + 0.05, 0.60)]), np.array([(x - 0.05, 0.44), (x + 0.05, 0.44)]), 2, CREAM, 0.009, 0.7, both=False)
    s.stroke(curve([(0.20, 0.33), (0.34, 0.21), (0.42, 0.19)], 8, False), 0.022, "#ffb0a0", 0, True)
    for x, y0, ln in ((0.17, 0.72, 0.13), (0.86, 0.68, 0.18), (0.30, 0.82, 0.10)):
        s.fill(curve([(x - 0.018, y0), (x + 0.018, y0), (x + 0.022, y0 + ln), (x, y0 + ln + 0.028), (x - 0.022, y0 + ln)], 6), RED, 0.009)


def horns(s):
    s.rays(0.5, 0.60, 14, CREAM); s.dots(None, "#e2451a", lambda X, Y: np.hypot(X - 0.5, Y - 0.6) * 1.0 - 0.32, 0.024); b = "#fff6dc"
    s.fill(curve([(0.31, 0.60), (0.36, 0.52), (0.52, 0.49), (0.68, 0.54), (0.70, 0.70), (0.62, 0.86), (0.40, 0.86), (0.32, 0.74)], 10), b, 0.020)

    def finger(ps, w):                                                       # bones: a shaft with two knobs per piece
        for p, q in zip(ps[:-1], ps[1:]):
            p, q = np.array(p), np.array(q); d = (q - p) / np.linalg.norm(q - p); n = np.array([-d[1], d[0]])
            for ex in (0.011, 0.0):
                c = INK if ex else b; s.stroke([p, q], w * 0.62 + ex * 2, c, 0)
                for e in (p, q):
                    s.fill(ell(*(e + n * w * 0.24), w * 0.40 + ex), c); s.fill(ell(*(e - n * w * 0.24), w * 0.40 + ex), c)
    finger([(0.35, 0.52), (0.325, 0.36), (0.31, 0.22), (0.30, 0.10)], 0.072); finger([(0.67, 0.55), (0.71, 0.40), (0.735, 0.28), (0.75, 0.18)], 0.062); finger([(0.46, 0.50), (0.45, 0.39), (0.47, 0.55), (0.48, 0.62)], 0.066); finger([(0.57, 0.51), (0.58, 0.41), (0.575, 0.56), (0.57, 0.63)], 0.064); finger([(0.30, 0.70), (0.38, 0.655), (0.50, 0.68), (0.58, 0.68)], 0.068)
    s.dots(ell(0.52, 0.72, 0.16), "#c9a24a", lambda X, Y: (Y - 0.62) * 2.2, 0.016); s.fill([(0.30, 0.86), (0.74, 0.86), (0.78, 1.02), (0.26, 1.02)], INK)
    for k in range(5):
        x = 0.34 + 0.088 * k; s.fill([(x - 0.036, 0.90), (x, 0.80), (x + 0.036, 0.90)], "#c9d4e0", 0.010); s.fill(ell(x, 0.945, 0.022), PINK, 0.006)
    for x, y, k, a in ((0.14, 0.34, 0.12, 20), (0.87, 0.52, 0.11, -15)):
        s.fill(bolt(x, y, k, a), YELLOW, 0.012)


def punk(s):
    s.dots(None, "#4fb894", lambda X, Y: 0.95 - np.hypot(X - 0.5, Y - 0.5) * 1.5, 0.026)
    for k in range(7):                                                       # the hair
        a = math.radians(-150 + 20 * k); q = 0.5 + 0.26 * math.cos(a), 0.47 + 0.24 * math.sin(a); e = 0.5 + (0.44 + 0.06 * (k % 2)) * math.cos(a), 0.47 + (0.42 + 0.03 * (k % 2)) * math.sin(a); n = np.array([-math.sin(a), math.cos(a)]) * 0.062; s.fill(np.array([np.array(q) - n, e, np.array(q) + n]), PINK, 0.016)
    head = curve([(0.5, 0.20), (0.70, 0.25), (0.80, 0.42), (0.77, 0.58), (0.68, 0.66), (0.66, 0.82), (0.60, 0.90), (0.40, 0.90), (0.34, 0.82), (0.32, 0.66), (0.23, 0.58), (0.20, 0.42), (0.30, 0.25)], 10); s.fill(head, CREAM, 0.022); s.dots(head, "#c79a5a", lambda X, Y: (np.hypot(X - 0.42, Y - 0.40) - 0.24) * 2.2, 0.018)
    s.fill(ell(0.375, 0.49, 0.095, 0.105, 8), INK); s.fill(ell(0.625, 0.49, 0.095, 0.105, -8), INK); s.fill(ell(0.385, 0.50, 0.030), YELLOW); s.fill(ell(0.615, 0.50, 0.030), YELLOW); s.fill([(0.5, 0.58), (0.455, 0.67), (0.5, 0.645), (0.545, 0.67)], INK); s.fill([(0.37, 0.735), (0.63, 0.735), (0.61, 0.83), (0.39, 0.83)], CREAM, 0.012)
    for x in (0.42, 0.465, 0.51, 0.555, 0.60):
        s.stroke([(x, 0.735), (x, 0.83)], 0.009, INK, 0)
    s.stroke([(0.38, 0.782), (0.62, 0.782)], 0.009, INK, 0); s.stroke([(0.60, 0.24), (0.565, 0.31), (0.61, 0.345), (0.585, 0.385)], 0.012, INK, 0.3, True); s.stroke([(0.70, 0.655), (0.86, 0.72)], 0.016, "#d8dfe8", 0); s.ring(0.70, 0.655, 0.024, 0.010); s.stroke([(0.72, 0.625), (0.88, 0.69)], 0.012, INK, 0); s.fill(ell(0.875, 0.705, 0.032), YELLOW, 0.010)
    for x, y, k in ((0.12, 0.82, 0.075), (0.88, 0.88, 0.055), (0.10, 0.60, 0.045)):
        s.fill(star(x, y, k, k * 0.42, 5, 10), YELLOW, 0.010)


def coil(s):
    s.dots(None, "#a01818", lambda X, Y: 0.75 - np.hypot(X - 0.5, Y - 0.5) * 0.9, 0.024); a = np.linspace(0.6, 3.35 * two, 520); r = 0.035 + 0.0218 * a; P = np.stack([0.5 + r * np.cos(a), 0.5 + r * np.sin(a)], 1); W = 0.052 + 0.0022 * a
    for color, ex in ((INK, 0.022), (YELLOW, 0.0)):
        for k in range(0, len(P) - 1):
            s.stroke(P[k:k + 2], W[k] + ex, color, 0)
    for k in range(6, len(P) - 26, 14):                                      # ink bands across its back
        n = P[k + 1] - P[k]; n = np.array([-n[1], n[0]]) / np.linalg.norm(n); s.fill(np.array([P[k] - n * W[k] * 0.5, P[k + 6] - n * W[k] * 0.5, P[k + 4] + n * W[k] * 0.1, P[k + 2] + n * W[k] * 0.1]), INK)
        s.fill(ell(*(P[k + 10] + n * W[k] * 0.18), 0.010), ORANGE)
    e = P[-1]; h = turned(np.array([(-0.10, -0.06), (0.02, -0.105), (0.14, -0.07), (0.19, 0.0), (0.14, 0.07), (0.02, 0.105), (-0.10, 0.06)]), e[0] - 0.04, e[1] - 0.02, math.degrees(math.atan2(*(P[-1] - P[-8])[::-1])), 1.0); h = curve(h, 8); s.fill(h, YELLOW, 0.020); c = h.mean(0); d = (P[-1] - P[-8]) / np.linalg.norm(P[-1] - P[-8]); n = np.array([-d[1], d[0]])
    for q in (-1, 1):
        eye(s, *(c + d * 0.02 + n * q * 0.055), 0.036, RED, (0.3 * d[0], 0.3 * d[1]), slit=True)
    t0 = c + d * 0.135; s.stroke([t0, t0 + d * 0.06], 0.013, PINK, 0); s.stroke([t0 + d * 0.055, t0 + d * 0.10 + n * 0.03], 0.010, PINK, 0); s.stroke([t0 + d * 0.055, t0 + d * 0.10 - n * 0.03], 0.010, PINK, 0)


def spooks(s):
    s.dots(None, "#3a1a8a", lambda X, Y: 0.2 + Y * 0.9, 0.028); s.fill(ell(0.74, 0.22, 0.15), YELLOW, 0.014); s.dots(ell(0.74, 0.22, 0.15), ORANGE, lambda X, Y: (np.hypot(X - 0.69, Y - 0.17) - 0.08) * 5, 0.016)
    for x, y, k, col, sh, le, m in ((0.76, 0.62, 0.27, MINT, "#48b088", -0.5, 0), (0.24, 0.56, 0.25, "#ff9ac4", "#d83a84", 0.5, 1), (0.50, 0.66, 0.36, CREAM, "#c9b08a", 0.0, 2)):
        g = ghost(x, y, k, le); s.fill(g, col, 0.018); s.dots(g, sh, lambda X, Y, x=x, y=y, k=k: (Y - y) / k * 0.8 - 0.05 + (X - x) / k * 0.25, 0.018); dx = le * 0.35 * k
        for q in (-1, 1):
            s.fill(ell(x + dx + q * 0.26 * k, y - 0.40 * k, 0.115 * k, 0.19 * k, q * 8), INK); s.fill(ell(x + dx + q * 0.26 * k - 0.03 * k, y - 0.47 * k, 0.035 * k), "#ffffff")
        if m == 2:
            up = curve([(x - 0.34 * k, y - 0.05 * k), (x, y + 0.02 * k), (x + 0.34 * k, y - 0.05 * k)], 8, False); low = curve([(x - 0.34 * k, y - 0.05 * k), (x, y + 0.36 * k), (x + 0.34 * k, y - 0.05 * k)], 8, False); s.fill(np.concatenate([up, low[::-1]]), INK); teeth(s, up, low, 7, CREAM, 0.004, 0.4)
        else:
            s.fill(ell(x + dx, y - 0.02 * k, 0.13 * k, 0.19 * k), INK)


def spider(s):
    s.dots(None, "#f09a10", lambda X, Y: np.hypot(X - 0.5, Y - 0.42) * 1.2 - 0.20, 0.024); c = np.array([0.5, 0.36]); A = np.radians(np.arange(12) * 30 + 8)
    for a in A:
        s.stroke([c, c + 1.2 * np.array([math.cos(a), math.sin(a)])], 0.007, INK, 0)
    for r in (0.16, 0.26, 0.37, 0.49, 0.62, 0.76):
        for a, b in zip(A, np.roll(A, -1)):
            b = b if b > a else b + two; p, q = c + r * np.array([math.cos(a), math.sin(a)]), c + r * np.array([math.cos(b), math.sin(b)]); s.stroke(curve([p, (p + q) / 2 * 0.90 + c * 0.10, q], 5, False), 0.006, INK, 0)
    for q in (-1, 1):
        for k, (ex, ey, kx, ky) in enumerate(((0.30, -0.26, 0.20, -0.32), (0.43, -0.08, 0.27, -0.22), (0.44, 0.22, 0.30, -0.06), (0.30, 0.40, 0.27, 0.10))):
            s.stroke([(0.5 + q * 0.08, 0.56 + 0.02 * k), (0.5 + q * kx, 0.52 + ky), (0.5 + q * ex, 0.52 + ey)], 0.030, INK, 0.2); s.stroke([(0.5 + q * (kx - 0.01), 0.52 + ky + 0.01), (0.5 + q * ex * 0.95, 0.52 + ey * 0.92)], 0.010, PINK, 0, True)
    b = ell(0.5, 0.60, 0.215, 0.235); s.fill(b, "#3a1a5e", 0.022); s.dots(b, "#7a3fc0", lambda X, Y: 0.8 - np.hypot(X - 0.42, Y - 0.50) * 4.2, 0.017); s.fill(curve([(0.42, 0.72), (0.5, 0.78), (0.58, 0.72), (0.515, 0.66), (0.57, 0.60), (0.43, 0.60), (0.485, 0.66)], 5), RED, 0.012)
    for x, y, r in ((0.43, 0.48, 0.060), (0.57, 0.48, 0.060), (0.355, 0.545, 0.030), (0.645, 0.545, 0.030), (0.50, 0.395, 0.026)):
        eye(s, x, y, r, RED, (0, 0.3))
    for q in (-1, 1):
        s.fill([(0.5 + q * 0.03, 0.555), (0.5 + q * 0.085, 0.55), (0.5 + q * 0.05, 0.625)], CREAM, 0.008)


def wings(s):
    s.dots(None, "#1c2fa0", lambda X, Y: np.abs(X - 0.5) * 1.2 + (0.5 - Y) * 0.6, 0.024)
    for k, (x, h) in enumerate(((0.22, 0.20), (0.33, 0.33), (0.44, 0.40), (0.56, 0.42), (0.67, 0.31), (0.78, 0.22))):
        for color, q in ((RED, 1.0), (YELLOW, 0.55)):
            s.fill(curve([(x - 0.085 * q, 1.02), (x - 0.10 * q, 1 - h * 0.45 * q), (x - 0.01, 1 - h * q), (x + 0.03 * q, 1 - h * 0.62 * q), (x + 0.10 * q, 1 - h * 0.40 * q), (x + 0.085 * q, 1.02)], 8), color, 0.014 if q == 1 else 0)
    for q in (-1, 1):
        w = [(0.5 + q * 0.16, 0.36), (0.5 + q * 0.26, 0.15), (0.5 + q * 0.47, 0.08), (0.5 + q * 0.46, 0.26), (0.5 + q * 0.49, 0.44), (0.5 + q * 0.39, 0.44), (0.5 + q * 0.37, 0.58), (0.5 + q * 0.28, 0.54), (0.5 + q * 0.18, 0.60)]; s.fill(np.array(w), CREAM, 0.018); s.dots(np.array(w), "#b9a0e8", lambda X, Y: (Y - 0.22) * 2.0, 0.018)
        for e in ((0.44, 0.13), (0.45, 0.40), (0.35, 0.53)):
            s.stroke([(0.5 + q * 0.16, 0.40), (0.5 + q * e[0], e[1])], 0.010, INK, 0.2)
    eye(s, 0.5, 0.45, 0.235, TEAL, (0.0, 0.1), veins=12); s.stroke(curve([(0.27, 0.27), (0.5, 0.17), (0.73, 0.27)], 8, False), 0.045, INK, 0.2, True)


def cat_cover(s):
    s.rays(0.5, 0.55, 11, "#ffb03a", 1.3, 0.14); s.dots(None, "#d84a10", lambda X, Y: np.hypot(X - 0.5, Y - 0.5) * 1.1 - 0.28, 0.022); fur = "#251536"
    head = np.array([(0.12, 0.02), (0.36, 0.22), (0.5, 0.19), (0.64, 0.22), (0.88, 0.02), (0.90, 0.40), (0.94, 0.58), (0.84, 0.60), (0.86, 0.74), (0.72, 0.76), (0.66, 0.90), (0.5, 0.84), (0.34, 0.90), (0.28, 0.76), (0.14, 0.74), (0.16, 0.60), (0.06, 0.58), (0.10, 0.40)]); s.fill(head, fur, 0.018); s.dots(head, "#6a3aa8", lambda X, Y: 0.55 - np.hypot(X - 0.40, Y - 0.34) * 2.4, 0.020)
    for q in (-1, 1):
        s.fill([(0.5 + q * 0.34, 0.10), (0.5 + q * 0.20, 0.23), (0.5 + q * 0.355, 0.30)], PINK); x = 0.5 + q * 0.20; e = curve([(x - 0.135, 0.47 - q * 0.055), (x, 0.36), (x + 0.135, 0.47 + q * 0.055), (x, 0.555)], 9); s.fill(e, YELLOW, 0.014); s.dots(e, ORANGE, lambda X, Y: (Y - 0.45) * 6, 0.014); s.fill(ell(x, 0.46, 0.026, 0.085), INK)
        for k in range(3):
            s.stroke([(0.5 + q * 0.13, 0.665 + 0.022 * k), (0.5 + q * 0.46, 0.62 + 0.065 * k)], 0.010, CREAM, 0, True)
    s.fill(curve([(0.455, 0.60), (0.545, 0.60), (0.5, 0.645)], 6), PINK, 0.008); up = curve([(0.33, 0.68), (0.42, 0.715), (0.5, 0.67), (0.58, 0.715), (0.67, 0.68)], 7, False); low = curve([(0.33, 0.68), (0.41, 0.78), (0.5, 0.80), (0.59, 0.78), (0.67, 0.68)], 7, False); s.fill(np.concatenate([up, low[::-1]]), RED, 0.012); teeth(s, up, low, 7, CREAM, 0.006, 0.6)


def heart(s):
    s.dots(None, "#ff9a8a", lambda X, Y: 0.85 - np.hypot(X - 0.5, Y - 0.5) * 1.2, 0.030)
    for x, h in ((0.36, 0.24), (0.45, 0.32), (0.55, 0.34), (0.64, 0.23)):
        s.fill(curve([(x - 0.055, 0.30), (x - 0.06, 0.30 - h * 0.45), (x + 0.005, 0.32 - h), (x + 0.035, 0.30 - h * 0.45), (x + 0.055, 0.30)], 8), ORANGE, 0.012); s.fill(curve([(x - 0.028, 0.30), (x - 0.02, 0.30 - h * 0.3), (x + 0.008, 0.30 - h * 0.58), (x + 0.028, 0.30)], 8), YELLOW)
    a = np.linspace(0, two, 90, endpoint=False); h_ = np.stack([0.5 + 0.0245 * 16 * np.sin(a) ** 3, 0.555 - 0.0245 * (13 * np.cos(a) - 5 * np.cos(2 * a) - 2 * np.cos(3 * a) - np.cos(4 * a))], 1); s.fill(h_, PINK, 0.024); s.dots(h_, "#a80e58", lambda X, Y: (X - 0.40) * 1.4 + (Y - 0.45) * 1.2, 0.018); s.stroke(curve([(0.20, 0.44), (0.24, 0.34), (0.32, 0.30)], 8, False), 0.024, "#ffd0e4", 0, True)
    z = [(0.52, 0.34), (0.46, 0.46), (0.55, 0.55), (0.47, 0.66), (0.52, 0.76), (0.50, 0.90)]; s.stroke(z, 0.030, INK, 0.2)
    for p, q in zip(z[:-1], z[1:]):
        m = (np.array(p) + q) / 2; s.stroke([m + [-0.055, -0.018], m + [0.055, 0.018]], 0.012, CREAM, 0)
    for q in (-1, 1):
        x = 0.5 + q * 0.19; s.stroke([(x - 0.055, 0.45), (x + 0.055, 0.56)], 0.026, INK, 0.2); s.stroke([(x + 0.055, 0.45), (x - 0.055, 0.56)], 0.026, INK, 0.2)
    for x, y in ((0.30, 0.66), (0.74, 0.68), (0.15, 0.80)):
        s.fill(curve([(x, y - 0.06), (x + 0.034, y + 0.02), (x, y + 0.055), (x - 0.034, y + 0.02)], 6), TEAL, 0.010)


def pinkface(s):
    """The screaming pink one: you meet it all lap long."""
    s.dots(None, "#d0106a", lambda X, Y: np.hypot(X - 0.5, Y - 0.5) * 1.5 - 0.45, 0.022); sp = [math.radians(-132 + k * 10.5) for k in range(9)]; ring = []
    for a in [math.radians(k * 6.0) for k in range(60)]:
        d = min(abs((a - b + math.pi) % two - math.pi) for b in sp)
        if d > 0.10:
            ring.append((a % two, 0.405))
    for b in sp:
        ring += [((b - 0.08) % two, 0.405), (b % two, 0.485), ((b + 0.08) % two, 0.405)]
    o = np.array([(0.5 + r * math.cos(a), 0.5 + r * math.sin(a)) for a, r in sorted(ring)]); s.fill(o, INK, 0.01); f = ell(0.5, 0.5, 0.362); s.fill(f, "#ff3f96"); s.dots(f, "#b80a5a", lambda X, Y: (np.hypot(X - 0.42, Y - 0.40) - 0.25) * 2.4, 0.019); s.stroke(ell(0.5, 0.5, 0.325, None, 0, 195, 250), 0.026, "#ffc4de", 0, True)
    for q in (-1, 1):
        x, y, L = 0.5 + q * 0.155, 0.385, 0.075
        for d in (1, -1):
            s.stroke([(x - L, y - L * d), (x + L, y + L * d)], 0.050, INK, 0.15)
        s.stroke([(x - L * 0.8, y - L * 0.8), (x + L * 0.8, y + L * 0.8)], 0.010, CREAM, 0, True)
    z = [(0.5 + 0.052 * k, 0.665 - 0.052 * (k % 2) + 0.010 * abs(k)) for k in range(-5, 6)]; s.stroke(z, 0.062, INK, 0.1); s.stroke(z, 0.018, CREAM, 0)
    for x, ln in ((0.225, 0.13), (0.70, 0.20), (0.76, 0.10)):
        y = 0.5 + math.sqrt(max(0.385 ** 2 - (x - 0.5) ** 2, 0)); s.fill(curve([(x - 0.020, y - 0.02), (x + 0.020, y - 0.02), (x + 0.018, y + ln * 0.6), (x, y + ln), (x - 0.018, y + ln * 0.6)], 6), INK)


COVERS = dict(cyclops=(cyclops, "#17a7a0"), bolt_eye=(bolt_eye, YELLOW), moon=(moon, "#33166e"), mouth=(mouth, PINK), horns=(horns, ORANGE), punk=(punk, MINT), coil=(coil, RED), spooks=(spooks, VIOLET), spider=(spider, YELLOW), wings=(wings, COBALT), cat=(cat_cover, ORANGE), heart=(heart, CREAM), pinkface=(pinkface, PINK))
SETS = (("cyclops", "bolt_eye", "moon", "mouth"), ("horns", "punk", "coil", "spooks"), ("spider", "wings", "cat", "heart"))


def cover(name, size):
    f, bg = COVERS[name]; s = Sheet(size, size, bg); f(s); s.frame(); return s.done(sum(map(ord, name)))


def sleeves(size=1024, rev="", part=0):
    """Four covers on one page."""
    a = np.zeros((size, size, 3)); h = size // 2
    for k, n in enumerate(SETS[part]):
        a[(k // 2) * h:(k // 2 + 1) * h, (k % 2) * h:(k % 2 + 1) * h] = cover(n, h)
    return tg.out(a, None, 0.9)


# ================================================================================================ the page of small pictures
CELLS = dict(pinkface=(0, 0, 512, 512), meter=(512, 0, 1024, 400), st_bolt=(512, 400, 624, 512), st_skull=(624, 400, 736, 512), st_eye=(736, 400, 848, 512), st_star=(848, 400, 960, 512), screw=(960, 400, 1024, 464), knot=(960, 464, 1024, 512),
             label=(0, 512, 256, 768), single=(256, 512, 512, 768), fan=(512, 512, 768, 768), eyeball=(768, 512, 1024, 768), eyeball2=(0, 768, 256, 1024), deckbadge=(256, 768, 512, 1024), st_heart=(512, 768, 640, 896), st_ghost=(640, 768, 768, 896), st_cat=(512, 896, 640, 1024), st_moon=(640, 896, 768, 1024), knob=(768, 768, 1024, 1024))


def cell(name, pad=2.0):
    """UV box of a picture on its page: (u0, v0, u1, v1), times PM."""
    x0, y0, x1, y1 = CELLS[name] if name in CELLS else BIG[name] if name in BIG else next(((k % 2) * 512, (k // 2) * 512, (k % 2 + 1) * 512, (k // 2 + 1) * 512) for q in SETS for k, n in enumerate(q) if n == name)
    return ((x0 + pad) / 1024 * PM, (1 - (y1 - pad) / 1024) * PM, (x1 - pad) / 1024 * PM, (1 - (y0 + pad) / 1024) * PM)


def meter(w, h):
    """The front of a meter, 91 x 71 meters: two eyes under a brow of tick marks. The opening (27 m round, its middle 13 m below the plate's) is the mouth."""
    s = Sheet(w, h, "#ffd884"); m = 1 / 91.0; X = lambda x: 0.5 + x * m; Y = lambda y: s.H / 2 - (y - 9) * m; s.dots(None, "#f0993a", lambda X_, Y_: (Y_ - 0.30) * 1.6 + np.abs(X_ - 0.5) * 0.7 - 0.12, 0.018)  # noqa: E731
    a = np.radians(np.linspace(50, 74, 12)); R0, R1 = 55, 63; s.fill([(X(R0 * math.cos(q)), Y(-22 + R0 * math.sin(q))) for q in a] + [(X(R1 * math.cos(q)), Y(-22 + R1 * math.sin(q))) for q in a[::-1]], RED)
    s.stroke([(X(R0 * math.cos(q)), Y(-22 + R0 * math.sin(q))) for q in np.radians(np.linspace(50, 132, 40))], 0.011, INK, 0)
    for j, q in enumerate(np.radians(np.linspace(50, 132, 13))):
        s.stroke([(X(R0 * math.cos(q)), Y(-22 + R0 * math.sin(q))), (X((64 if j % 3 == 0 else 60) * math.cos(q)), Y(-22 + (64 if j % 3 == 0 else 60) * math.sin(q)))], 0.016 if j % 3 == 0 else 0.009, INK, 0)
    for q in (-1, 1):
        x, y = X(q * 32.5), Y(25); eye(s, x, y, 9.8 * m, PINK if q > 0 else TEAL, (-q * 0.45, 0.40), veins=8); s.fill(np.array([(X(q * 20.0), Y(28.0)), (X(q * 43.5), Y(38.5)), (X(q * 43.5), Y(42.5)), (X(q * 20.5), Y(35.5))]), INK)
    b = [(X(27 * math.cos(q)), Y(27 * math.sin(q) - 4)) for q in np.radians(np.linspace(-40, 220, 40))]; g = [(X(33.5 * math.cos(q)), Y(33.5 * math.sin(q) - 4)) for q in np.radians(np.linspace(-32, 212, 40))]; s.fill(np.array(g + [(X(-28), Y(-24)), (X(28), Y(-24))]), "#b8143c", 0.014); s.dots(np.array(g), "#6a0a2c", lambda X_, Y_: (Y_ - 0.35) * 2.2, 0.014)
    for k in range(13):                                                      # teeth all round the opening
        q0, q1 = math.radians(-24 + 228 / 13 * k), math.radians(-24 + 228 / 13 * (k + 1)); f = lambda r, q: (X(r * math.cos(q)), Y(r * math.sin(q) - 4)); s.fill(np.array([f(32.5, q0), f(32.5, q1), f(25.5, q1 - 0.03), f(25.5, q0 + 0.03)]), CREAM, 0.009)  # noqa: E731
    s.fill(np.array(b), "#1c1026"); s.frame(0.012); return s.done(41)


def label(w, h):
    """The middle of the big record: a one-eyed sun."""
    s = Sheet(w, h, PINK); s.rays(0.5, 0.5, 12, YELLOW, 0.8, 0.1); s.ring(0.5, 0.5, 0.482, 0.030); s.fill(star(0.5, 0.5, 0.40, 0.29, 14), ORANGE, 0.014); s.fill(ell(0.5, 0.5, 0.275), CREAM, 0.016); s.dots(ell(0.5, 0.5, 0.27), "#e0a050", lambda X, Y: np.hypot(X - 0.45, Y - 0.45) * 4 - 0.45, 0.022)
    eye(s, 0.5, 0.40, 0.115, TEAL, (0, 0), veins=0); up = curve([(0.31, 0.56), (0.5, 0.60), (0.69, 0.56)], 8, False); low = curve([(0.31, 0.56), (0.5, 0.74), (0.69, 0.56)], 8, False); s.fill(np.concatenate([up, low[::-1]]), "#7a1030", 0.012); teeth(s, up, low, 7, CREAM, 0.007, 0.45); return s.done(42)


def single(w, h):
    """The paper ring of a single: its hole is a mouth full of teeth."""
    s = Sheet(w, h, YELLOW); s.dots(None, ORANGE, lambda X, Y: np.hypot(X - 0.5, Y - 0.5) * 2.4 - 0.62, 0.026); s.ring(0.5, 0.5, 0.475, 0.034); s.fill(ell(0.5, 0.5, 0.325), RED, 0.018)
    for k in range(14):
        a, b = two * k / 14, two * (k + 1) / 14; s.fill(np.array([(0.5 + 0.325 * math.cos(a), 0.5 + 0.325 * math.sin(a)), (0.5 + 0.325 * math.cos(b), 0.5 + 0.325 * math.sin(b)), (0.5 + 0.235 * math.cos((a + b) / 2), 0.5 + 0.235 * math.sin((a + b) / 2))]), CREAM, 0.010)
    for x in (0.27, 0.73):
        eye(s, x, 0.165, 0.080, PINK, (0.0, 0.5), lid=0.24, tilt=0.35 if x < 0.5 else -0.35)
    return s.done(43)


def fan(w, h):
    """The square frame round the fan: danger stripes, four screws, teeth round the hole."""
    s = Sheet(w, h, YELLOW)
    for k in range(-12, 24):
        x = k / 9.0; s.fill([(x, 0), (x + 0.055, 0), (x + 1.055, 1), (x + 1.0, 1)], INK)
    s.fill(ell(0.5, 0.5, 0.468), INK); s.fill(ell(0.5, 0.5, 0.450), PINK); s.dots(ell(0.5, 0.5, 0.45), "#a80e58", lambda X, Y: (Y - 0.35) * 1.4, 0.022)
    for k in range(16):
        a, b = two * k / 16, two * (k + 1) / 16; s.fill(np.array([(0.5 + 0.45 * math.cos(a), 0.5 + 0.45 * math.sin(a)), (0.5 + 0.45 * math.cos(b), 0.5 + 0.45 * math.sin(b)), (0.5 + 0.372 * math.cos((a + b) / 2), 0.5 + 0.372 * math.sin((a + b) / 2))]), CREAM, 0.009)
    for x, y in ((0.075, 0.075), (0.925, 0.075), (0.075, 0.925), (0.925, 0.925)):
        s.fill(ell(x, y, 0.050), CREAM, 0.014); s.stroke([(x - 0.03, y - 0.02), (x + 0.03, y + 0.02)], 0.014, INK, 0)
    return s.done(44)


def eyeball(w, h, iris=TEAL, bg="#5a2ab0"):
    s = Sheet(w, h, bg); s.fill(ell(0.5, 0.5, 0.49), INK); eye(s, 0.5, 0.5, 0.445, iris, (0, 0.12), veins=14, line=0.03); return s.done(45)


def screw(w, h):
    s = Sheet(w, h, "#cfd6e4", 4); s.fill(ell(0.5, 0.5, 0.5), "#e8ecf4", 0.10); s.dots(ell(0.5, 0.5, 0.45), "#8a92b0", lambda X, Y: (Y - 0.4) * 1.8, 0.10); s.stroke([(0.24, 0.30), (0.76, 0.70)], 0.13, INK, 0); s.stroke([(0.72, 0.26), (0.28, 0.74)], 0.13, INK, 0); return s.done(46, wear=0.1)


def knob(w, h):
    """The front of a knob, seen square on: a spiral that ends in a red mark."""
    s = Sheet(w, h, INK); s.fill(ell(0.5, 0.5, 0.485), CREAM, 0.024); s.dots(ell(0.5, 0.5, 0.47), "#d0a878", lambda X, Y: (X + Y - 0.85) * 1.1, 0.026); a = np.linspace(0, 3.2 * two, 260); r = 0.02 + 0.0165 * a; s.stroke(np.stack([0.5 + r * np.cos(a), 0.5 + r * np.sin(a)], 1), 0.022, INK, 0.3); s.fill([(0.455, 0.03), (0.545, 0.03), (0.53, 0.30), (0.47, 0.30)], RED, 0.014); return s.done(47)


def deckbadge(w, h):
    """A plate on the back of the speaker: a bat with a bolt."""
    s = Sheet(w, h, TEAL); s.dots(None, "#0a5a60", lambda X, Y: np.hypot(X - 0.5, Y - 0.5) * 1.6 - 0.3, 0.026); s.fill(star(0.5, 0.5, 0.47, 0.33, 12), YELLOW, 0.018); s.fill(bat(0.5, 0.50, 0.40), "#2a1540", 0.012); s.fill(ell(0.445, 0.485, 0.026), YELLOW); s.fill(ell(0.555, 0.485, 0.026), YELLOW); s.fill(bolt(0.5, 0.70, 0.14, 10), RED, 0.012); s.frame(0.03); return s.done(48)


def sticker(name, w):
    """Die-cut stickers with a cream rim (the round shape is cut by the mesh)."""
    s = Sheet(w, w, CREAM, 4); e = ell(0.5, 0.5, 0.42); bg = dict(bolt=YELLOW, skull=TEAL, eye=RED, star=VIOLET, heart=MINT, ghost=ORANGE, cat=PINK, moon=COBALT)[name]; s.ring(0.5, 0.5, 0.485, 0.022); s.fill(e, bg, 0.030)
    s.dots(e, INK, lambda X, Y: (Y - 0.55) * 1.0, 0.045)
    if name == "bolt":
        s.fill(bolt(0.5, 0.5, 0.36, 8), CREAM, 0.034)
    elif name == "skull":
        s.fill(curve([(0.5, 0.20), (0.74, 0.30), (0.72, 0.56), (0.62, 0.62), (0.60, 0.76), (0.40, 0.76), (0.38, 0.62), (0.28, 0.56), (0.26, 0.30)], 8), CREAM, 0.034); s.fill(ell(0.40, 0.45, 0.075, 0.085), INK); s.fill(ell(0.60, 0.45, 0.075, 0.085), INK); s.fill([(0.5, 0.53), (0.46, 0.60), (0.54, 0.60)], INK)
        for x in (0.46, 0.54):
            s.stroke([(x, 0.66), (x, 0.76)], 0.022, INK, 0)
    elif name == "eye":
        eye(s, 0.5, 0.5, 0.29, TEAL, (0.1, 0.1), veins=7)
    elif name == "star":
        s.fill(star(0.5, 0.52, 0.36, 0.15, 5), YELLOW, 0.034); s.fill(ell(0.45, 0.50, 0.026, 0.045), INK); s.fill(ell(0.55, 0.50, 0.026, 0.045), INK); s.stroke(curve([(0.42, 0.59), (0.5, 0.64), (0.58, 0.59)], 6, False), 0.022, INK, 0)
    elif name == "heart":
        a = np.linspace(0, two, 60, endpoint=False); s.fill(np.stack([0.5 + 0.0185 * 16 * np.sin(a) ** 3, 0.49 - 0.0185 * (13 * np.cos(a) - 5 * np.cos(2 * a) - 2 * np.cos(3 * a) - np.cos(4 * a))], 1), RED, 0.034); s.stroke([(0.52, 0.34), (0.45, 0.46), (0.55, 0.55), (0.48, 0.68)], 0.034, INK, 0)
    elif name == "ghost":
        s.fill(ghost(0.5, 0.52, 0.33), CREAM, 0.034); s.fill(ell(0.43, 0.40, 0.040, 0.062), INK); s.fill(ell(0.57, 0.40, 0.040, 0.062), INK); s.fill(ell(0.5, 0.54, 0.045, 0.062), INK)
    elif name == "cat":
        s.fill([(0.24, 0.20), (0.40, 0.33), (0.60, 0.33), (0.76, 0.20), (0.78, 0.56), (0.62, 0.74), (0.38, 0.74), (0.22, 0.56)], "#2a1540", 0.02); s.fill(ell(0.385, 0.50, 0.080, 0.062, 14), YELLOW); s.fill(ell(0.615, 0.50, 0.080, 0.062, -14), YELLOW); s.fill(ell(0.385, 0.50, 0.018, 0.055), INK); s.fill(ell(0.615, 0.50, 0.018, 0.055), INK); s.fill([(0.46, 0.60), (0.54, 0.60), (0.5, 0.65)], PINK)
    elif name == "moon":
        s.fill(ell(0.5, 0.5, 0.29), YELLOW, 0.034); s.fill(ell(0.62, 0.44, 0.235), bg, 0.030); s.fill(ell(0.62, 0.44, 0.22), bg); s.fill(star(0.66, 0.42, 0.12, 0.05, 5), CREAM, 0.020)
    return s.done(50 + len(name), slip=(0.012, 0.008), wear=0.3)


def small_pictures(size=1024, rev=""):
    a = np.zeros((size, size, 3)) + np.array(tg.rgb(INK))[:3]
    for n, (x0, y0, x1, y1) in CELLS.items():
        w, h = x1 - x0, y1 - y0; q = cover("pinkface", w) if n == "pinkface" else meter(w, h) if n == "meter" else label(w, h) if n == "label" else single(w, h) if n == "single" else fan(w, h) if n == "fan" else eyeball(w, h) if n == "eyeball" else eyeball(w, h, PINK) if n == "eyeball2" else screw(w, h) if n == "screw" else knob(w, h) if n == "knob" else deckbadge(w, h) if n == "deckbadge" else sticker(n[3:], w) if n.startswith("st_") else None
        if q is not None:
            a[y0:y1, x0:x1] = q
    return tg.out(a, None, 0.9)


# ================================================================================================ the page of big pictures: the street outside, the cassette's label, its grin
BIG = dict(window=(0, 0, 1024, 430), tape=(0, 430, 1024, 874), grin=(0, 874, 536, 1024), gauge=(536, 874, 1024, 1024))
WIN = (-760.0, -20.0, 1130.0, 773.7)                                         # what the window picture covers, in meters: x0, y0, x1, y1
MOON = (110.0, 452.0, 132.0)                                                 # the moon in it


def window(w, h):
    """The street at night: the glow of the moon behind the roofs, bats, a hundred lit windows. x runs against the picture (the pilots look south)."""
    s = Sheet(w, h, "#2a50c8"); k = 1 / (WIN[2] - WIN[0]); X = lambda x: (WIN[2] - x) * k; Y = lambda y: (WIN[3] - y) * k; rng = np.random.default_rng(12); s.fill([(0, 0), (1, 0), (1, 0.16), (0, 0.16)], "#1b2f94"); s.dots([(0, 0), (1, 0), (1, 0.30), (0, 0.30)], "#1b2f94", lambda X_, Y_: 1.15 - (Y_ - 0.09) * 5.4, 0.0085)  # noqa: E731
    s.dots([(0, 0.2), (1, 0.2), (1, s.H), (0, s.H)], "#7a6cf0", lambda X_, Y_: (Y_ - 0.22) * 4.6, 0.0085, 45)
    for _ in range(70):
        s.fill(star(rng.uniform(0, 1), rng.uniform(0, 0.24), rng.uniform(0.002, 0.006), 0.0012, 4), CREAM)
    mx, my, mr = X(MOON[0]), Y(MOON[1]), MOON[2] * k; s.rays(mx, my, 16, "#3a66e4", 0.24, 0.1, mr * 1.1); s.fill(ell(mx, my, mr * 1.22), "#6f8cff")      # only its glow: the moon itself hangs in front (shop)
    for x, y, r, c in ((700, 560, 95, "#4a6cf0"), (900, 470, 80, "#4a6cf0"), (330, 610, 90, "#4a6cf0"), (-260, 520, 100, "#4a6cf0"), (-520, 600, 90, "#4a6cf0")):       # clouds: scallops with an ink edge
        n = 5; P = []
        for j in range(n):
            a = np.linspace(math.pi, two, 9); P += [(X(x) + ((j - (n - 1) / 2) * 0.80 + 0.46 * math.cos(q)) * r * k, Y(y) + (0.62 * math.sin(q) - 0.25 * math.sin(math.pi * (j + 0.5) / n)) * r * k) for q in a]
        s.fill(np.array(P + [(P[-1][0], Y(y) + 0.10 * r * k), (P[0][0], Y(y) + 0.10 * r * k)]), c, 0.0042); s.dots(np.array(P), "#9db4ff", lambda X_, Y_, y=y, r=r: 0.7 - (Y_ - Y(y) + 0.8 * r * k) / (r * k) * 0.9, 0.0065)
    x = WIN[0]; far = []
    while x < WIN[2]:                                                        # far roofs
        b = rng.uniform(60, 130); y = rng.uniform(150, 250); far.append((x, b, y)); q = rng.integers(3); roof = [(x, y), (x + b * 0.5, y + b * 0.45), (x + b, y)] if q == 0 else [(x, y), (x, y + 18), (x + b * 0.3, y + 18), (x + b * 0.3, y), (x + b, y)] if q == 1 else [(x, y), (x + b, y + 26), (x + b, y)]; s.fill([(X(p), Y(v)) for p, v in [(x, -20)] + roof + [(x + b, -20)]], "#4a3aa8", 0.004); x += b
    x = WIN[0] - 30
    while x < WIN[2]:                                                        # near roofs with lit windows, chimneys, aerials, one water tower
        b = rng.uniform(110, 210); y = rng.uniform(84, 170); q = rng.integers(3); c = ("#241a5e", "#2e1c66", "#1c2260")[rng.integers(3)]; roof = [(x, y), (x + b * 0.5, y + b * 0.40), (x + b, y)] if q == 0 else [(x, y), (x, y + 14), (x + b, y + 14), (x + b, y)]; s.fill([(X(p), Y(v)) for p, v in [(x, -20)] + roof + [(x + b, -20)]], c, 0.0055); cx = x + b * 0.72; s.fill([(X(cx), Y(y)), (X(cx), Y(y + 50)), (X(cx + 18), Y(y + 50)), (X(cx + 18), Y(y))], c, 0.004)
        for i in range(int(b // 34)):
            for j in range(int((y - 20) // 40)):
                wx, wy = x + 12 + i * 34, y - 34 - j * 40; r = rng.random(); lit = (YELLOW, YELLOW, "#ff8a3a", PINK, "#40e0ff")[rng.integers(5)] if r < 0.42 else "#120c3a"; s.fill([(X(wx), Y(wy)), (X(wx + 18), Y(wy)), (X(wx + 18), Y(wy + 24)), (X(wx), Y(wy + 24))], lit, 0.0026)
                if r < 0.10:                                                 # somebody is home
                    s.fill(ell(X(wx + 9), Y(wy + 9), 5 * k, 6 * k), INK)
                elif r < 0.42:
                    s.stroke([(X(wx + 9), Y(wy)), (X(wx + 9), Y(wy + 24))], 0.0016, INK, 0)
        if q == 1:
            ax = x + b * 0.3; s.stroke([(X(ax), Y(y + 14)), (X(ax), Y(y + 86))], 0.0030, INK, 0)
            for u in (56, 68, 80):
                s.stroke([(X(ax - 16), Y(y + u)), (X(ax + 16), Y(y + u))], 0.0022, INK, 0)
        x += b
    for x, y, z in ((300, 420, 34), (-90, 560, 26), (250, 520, 22), (-170, 380, 24), (820, 330, 30), (610, 430, 24)):
        s.fill(bat(X(x), Y(y), z * k, 10), INK)
    return s.done(60, slip=(0.0012, 0.0010), wear=0.25)


def tape(w, h):
    """The cassette's label, 318 x 138 meters: the two hubs are the eyes of a face that has seen every party."""
    s = Sheet(w, h, PINK); m = 1 / 318.0; X = lambda x: 0.5 + x * m; Y = lambda y: s.H / 2 - (y - 20) * m; s.dots(None, "#c80f66", lambda X_, Y_: (Y_ - 0.16) * 1.9, 0.0115)  # noqa: E731
    s.fill([(0, 0), (1, 0), (1, Y(66)), (0, Y(66))], CREAM); s.dots([(0, 0), (1, 0), (1, Y(66)), (0, Y(66))], "#f0b888", lambda X_, Y_: (Y_ - 0.02) * 9 - 0.1, 0.0090); s.fill([(0, Y(68)), (1, Y(68)), (1, Y(62)), (0, Y(62))], INK)
    x = np.linspace(-146, 60, 90); s.stroke(np.stack([X(x), Y(77 + 5 * np.sin(x * 0.21) + 3 * np.sin(x * 0.53))], 1), 0.0095, INK, 0.4); s.fill(bolt(X(92), Y(77), 0.028, 12), RED, 0.005); s.fill(star(X(118), Y(77), 0.028, 0.012, 5), COBALT, 0.005); s.fill(bat(X(144), Y(77), 0.032), INK)
    for y0, y1, c in ((-31, -37, YELLOW), (-38, -44, ORANGE), (-45, -50, VIOLET)):
        s.fill([(0, Y(y0)), (1, Y(y0)), (1, Y(y1)), (0, Y(y1))], c); s.stroke([(0, Y(y0)), (1, Y(y0))], 0.0045, INK, 0)
    for q in (-1, 1):                                                        # the eyes round the hubs
        x, y = X(q * 75), Y(0); s.fill(ell(x, y, 45 * m, 40 * m), CREAM, 0.010); s.dots(ell(x, y, 45 * m, 40 * m), "#d8a070", lambda X_, Y_, y=y: (Y_ - y) / (40 * m) * 1.1 - 0.35, 0.0085); rng = np.random.default_rng(7)
        for k in range(15):
            a = two * (k + rng.uniform(-0.2, 0.2)) / 15; s.stroke([(x + 44 * m * math.cos(a), y + 39 * m * math.sin(a)), (x + 38 * m * math.cos(a + 0.08), y + 34 * m * math.sin(a + 0.08)), (x + 33 * m * math.cos(a - 0.04), y + 31 * m * math.sin(a - 0.04))], 0.0030, RED, 0)
        s.fill(ell(x, y, 30.5 * m), YELLOW if q < 0 else "#40e0d0", 0.009)
        lid = np.concatenate([ell(x, y, 47 * m, 42 * m, 0, 180, 360, 30), [(X(q * 75 + 47), Y(17 + q * 7)), (X(q * 75 - 47), Y(17 - q * 7))]]); s.fill(lid, "#c80f66", 0.009)
        for k in range(6):
            a = math.radians(205 + 26 * k); s.stroke([(x + 46 * m * math.cos(a), y + 41 * m * math.sin(a)), (x + 57 * m * math.cos(a), y + 53 * m * math.sin(a))], 0.012, INK, 0, True)
    s.stroke(curve([(X(-128), Y(-26)), (X(-104), Y(-36)), (X(-78), Y(-37))], 8, False), 0.006, INK, 0, True); s.frame(0.007); return s.done(61, slip=(0.0022, 0.0016), wear=0.35)


def grin(w, h):
    """The thick foot of the cassette, 236 x 66 meters: a mouth."""
    s = Sheet(w, h, "#7a1034"); s.dots(None, "#3a0620", lambda X, Y: (0.5 - np.abs(Y / s.H - 0.5)) * 1.6, 0.018); up = np.array([(0.02, 0.015), (0.35, 0.05), (0.5, 0.03), (0.65, 0.05), (0.98, 0.015)]); low = np.array([(0.02, s.H - 0.015), (0.35, s.H - 0.03), (0.5, s.H - 0.04), (0.65, s.H - 0.03), (0.98, s.H - 0.015)]); teeth(s, curve(up, 8, False), curve(low, 8, False), 11, CREAM, 0.0085, 0.50, np.random.default_rng(4)); s.frame(0.010); return s.done(62, wear=0.3)


def gauge(w, h):
    """The tuning window of the amplifier, tiled along it: tick marks, and what you can tune in to."""
    s = Sheet(w, h, "#ffd65a"); s.dots(None, "#ff9a2a", lambda X, Y: (Y / s.H - 0.35) * 0.9, 0.016); s.fill([(0, 0), (1, 0), (1, 0.020), (0, 0.020)], INK); s.fill([(0, s.H - 0.020), (1, s.H - 0.020), (1, s.H), (0, s.H)], INK)
    for k in range(20):
        x = (k + 0.5) / 20; s.stroke([(x, s.H - 0.02), (x, s.H - (0.12 if k % 5 == 2 else 0.075))], 0.010 if k % 5 == 2 else 0.006, INK, 0)
    s.fill(bat(0.125, 0.10, 0.075), INK); s.fill(bolt(0.375, 0.10, 0.075, 10), RED, 0.009); eye(s, 0.625, 0.10, 0.056, TEAL); s.fill(star(0.875, 0.10, 0.070, 0.030, 5), COBALT, 0.009); return s.done(63, wear=0.2)


def big_pictures(size=1024, rev=""):
    a = np.zeros((size, size, 3))
    for n, f in (("window", window), ("tape", tape), ("grin", grin), ("gauge", gauge)):
        x0, y0, x1, y1 = BIG[n]; a[y0:y1, x0:x1] = f(x1 - x0, y1 - y0)
    return tg.out(a, None, 0.9)


# ================================================================================================ long strips: they run on sideways for ever
BANDS = dict(road=(0, 512), wound=(512, 640), checker=(640, 704), danger=(704, 768), fangs=(768, 832), beads=(832, 896), bricks=(896, 1024))


def band(name, pad=1.5):
    """v range of a strip, times PM."""
    y0, y1 = BANDS[name]; return (1 - (y1 - pad) / 1024) * PM, (1 - (y0 + pad) / 1024) * PM


def strips(size=1024, rev=""):
    """The tape road (27 m wide, 54 m long), wound tape, and trims. All of them meet themselves at the ends."""
    A = np.zeros((size, size, 3)); s = Sheet(size, 512, "#8a3f2c"); H = 0.5; rng = np.random.default_rng(21); X, Y = np.meshgrid((np.arange(size * 2) + 0.5) / (size * 2), (np.arange(1024) + 0.5) / (size * 2)); v = Y / H

    def wave(y, amp, k, ph):                                                 # a line along the tape that closes on itself
        x = np.linspace(-0.02, 1.02, 80); return np.stack([x, y + amp * np.sin(two * (k * x + ph)) + amp * 0.4 * np.sin(two * (2 * k * x + 2.3 * ph))], 1)
    for y0, y1, c in ((0.045, 0.075, "#a9552f"), (0.115, 0.135, "#c06a38"), (0.175, 0.20, "#5e2430"), (0.30, 0.325, "#5e2430"), (0.365, 0.385, "#c06a38"), (0.425, 0.455, "#a9552f")):
        p, q = wave(y0, 0.004, 1, y0 * 9), wave(y1, 0.004, 1, y0 * 9 + 0.07); s.fill(np.concatenate([p, q[::-1]]), c)
    for y, w_, k in ((0.088, 0.0045, 1), (0.152, 0.007, 1), (0.21, 0.0035, 2), (0.292, 0.0035, 2), (0.35, 0.007, 1), (0.412, 0.0045, 1)):
        s.stroke(wave(y, 0.0035, k, y * 7), w_, INK, 0)
    for q in range(16):                                                      # the shine of the tape: broken cream strokes, all in the direction you fly
        x, y, ln = rng.uniform(0, 1), rng.uniform(0.05, 0.45), rng.uniform(0.07, 0.20)
        for d in (-1, 0, 1):
            s.stroke([(x + d, y), (x + d + ln, y + 0.002)], 0.006, "#ffcf9a", 0, True)
    s.dots(None, "#5e2430", lambda X_, Y_: (np.abs(Y_ / H - 0.5) - 0.24) * 1.6, 0.0135)
    for k in range(4):                                                       # chevrons that point the way (u grows forward)
        x = 0.06 + k * 0.25; P = np.array([(x, 0.135), (x + 0.045, 0.135), (x + 0.135, 0.25), (x + 0.045, 0.365), (x, 0.365), (x + 0.090, 0.25)])
        for d in (-1, 0, 1):
            s.fill(P + [d, 0], YELLOW if k % 2 == 0 else "#ff9a2a", 0.0090)
    for sg in (0, 1):                                                        # ragged edges: ink teeth on hot pink
        e = 0.0 if sg == 0 else H; f = 1 if sg == 0 else -1; s.fill([(0, e), (1, e), (1, e + f * 0.034), (0, e + f * 0.034)], PINK); s.stroke([(0, e + f * 0.036), (1, e + f * 0.036)], 0.008, INK, 0)
        for k in range(26):
            x = k / 26; s.fill([(x, e), (x + 1 / 26, e), (x + 0.5 / 26, e + f * 0.024)], INK)
    A[0:512] = s.done(70, slip=(0.0, 0.0015), wear=0.3, grain=0.0)
    s = Sheet(size, 128, "#7a3a34")                                          # wound tape: a hundred layers and a shine across them
    for k in range(18):
        y = (k + 0.5) / 18 * 0.125; s.stroke([(0, y), (1, y)], 0.0022 + 0.0016 * (k % 3), INK if k % 3 == 0 else "#c0683c", 0)
    for x in (0.12, 0.37, 0.62, 0.87):
        s.dots([(x - 0.06, 0), (x + 0.02, 0), (x + 0.06, 0.125), (x - 0.02, 0.125)], "#ffd8a8", lambda X_, Y_, x=x: 0.8 - np.abs(X_ - x - (Y_ - 0.0625) * 0.32) * 26, 0.0095)
    A[512:640] = s.done(71, wear=0.2, grain=0.0); s = Sheet(size, 64, CREAM)
    for k in range(32):
        s.fill([(k / 32, 0 if k % 2 else 0.03125), ((k + 1) / 32, 0 if k % 2 else 0.03125), ((k + 1) / 32, 0.03125 if k % 2 else 0.0625), (k / 32, 0.03125 if k % 2 else 0.0625)], INK)
    A[640:704] = s.done(72, wear=0.4, grain=0.0); s = Sheet(size, 64, YELLOW)
    for k in range(-2, 17):
        s.fill([(k / 16, 0), ((k + 0.5) / 16, 0), ((k + 1.5) / 16, 0.0625), ((k + 1.0) / 16, 0.0625)], INK)
    s.stroke([(0, 0.002), (1, 0.002)], 0.007, INK, 0); s.stroke([(0, 0.0605), (1, 0.0605)], 0.007, INK, 0); A[704:768] = s.done(73, wear=0.4, grain=0.0); s = Sheet(size, 64, INK)
    for k in range(20):
        s.fill([(k / 20 + 0.002, 0.004), ((k + 1) / 20 - 0.002, 0.004), ((k + 0.5) / 20, 0.056)], CREAM); s.dots([(k / 20 + 0.002, 0.004), ((k + 1) / 20 - 0.002, 0.004), ((k + 0.5) / 20, 0.056)], "#d8903a", lambda X_, Y_: 0.7 - Y_ * 20, 0.0080)
    A[768:832] = s.done(74, wear=0.2, grain=0.0); s = Sheet(size, 64, TEAL); s.stroke([(0, 0.004), (1, 0.004)], 0.008, INK, 0); s.stroke([(0, 0.0585), (1, 0.0585)], 0.008, INK, 0)
    for k in range(16):
        s.fill(ell((k + 0.5) / 16, 0.031, 0.019), (PINK, YELLOW, CREAM, ORANGE)[k % 4], 0.0055); s.fill(ell((k + 0.5) / 16, 0.031, 0.006), INK)
    A[832:896] = s.done(75, wear=0.2, grain=0.0); s = Sheet(size, 128, "#5a3aa8"); s.dots(None, "#3a1f80", lambda X_, Y_: (Y_ - 0.02) * 9, 0.0100)     # riveted plate for edges and frames
    for k in range(8):
        s.stroke([(k / 8, 0), (k / 8, 0.125)], 0.0065, INK, 0); s.fill(ell(k / 8 + 0.018, 0.022, 0.0075), CREAM, 0.003); s.fill(ell(k / 8 + 0.107, 0.103, 0.0075), CREAM, 0.003)
    s.stroke([(0, 0.003), (1, 0.003)], 0.008, INK, 0); s.stroke([(0, 0.122), (1, 0.122)], 0.008, INK, 0); A[896:1024] = s.done(76, wear=0.3, grain=0.0)
    return tg.out(A, None, 0.9)


# ================================================================================================ patterns that tile both ways
def _halftone(X, Y, n, fill, turn=1):
    """Dots on a slanted grid that still closes at the edges: n cells across."""
    u, v = (X + Y * turn) * n, (Y - X * turn) * n; return np.hypot(u - np.floor(u) - 0.5, v - np.floor(v) - 0.5) < 0.72 * np.sqrt(np.clip(fill, 0, 1))


def _lay(a, color, mask):
    m = np.asarray(mask, float)[..., None]; return a * (1 - m) + np.array(tg.rgb(color))[:3] * m


def _half(a):
    n = a.shape[0] // 2; return a.reshape(n, 2, n, 2, 3).mean((1, 3))


def _wrap(d):
    return (d + 0.5) % 1 - 0.5


def desk(size=1024, rev="", boards=4):
    """The counter as a woodblock print: the grain is cut in ink and runs round the knots, some of the knots look back; old rings of cups, scratches."""
    size = size * 2; X, Y = nz.grid(size); r = np.random.default_rng(6); b = np.floor(Y * boards).astype(int); v = Y * boards - b; f = v * 5.5 + b * 3.7; wob = 0
    for k, m, amp in ((1, 0, 0.55), (2, 1, 0.30), (3, -1, 0.20), (5, 2, 0.10), (1, 2, 0.22)):
        ph = r.uniform(0, two, boards)[b]; f = f + amp * np.sin(two * (k * X + m * Y) + ph)
    knots = [(0.17, 0.5 / 4, 1), (0.66, 0.45 / 4, 0), (0.41, 1.52 / 4, 0), (0.88, 1.5 / 4, 1), (0.10, 2.5 / 4, 0), (0.56, 2.5 / 4, 1), (0.31, 3.5 / 4, 0), (0.79, 3.48 / 4, 0)]; D = np.full(X.shape, 9.0)
    for x, y, kind in knots:
        dx, dy = _wrap(X - x), _wrap(Y - y); d = np.hypot(dx * 0.42, dy) * boards; near = np.abs(dy) * boards < 0.62; k = np.where(near, np.exp(-(d / 0.36) ** 3), 0); f = f * (1 - k) + k * (f[int(y * size), int(x * size)] + 0.5 + 7.0 * d); D = np.minimum(D, d)
    tone = nz.rand01(b, b * 0, seed=5); A = np.ones((size, size, 3)) * np.array(tg.rgb("#e8953a"))[:3]; A = np.where((tone > 0.5)[..., None], np.array(tg.rgb("#d87a2c"))[:3], A); c = f % 1; n = nz.tile_fbm(size, 9, 3, seed=8); g = np.floor(f).astype(int)
    A = _lay(A, "#a84a1e", (c > 0.55) & (nz.rand01(g, b, seed=9) > 0.35)); A = _lay(A, "#ffc268", (c > 0.18) & (c < 0.30) & (nz.rand01(g, b, seed=4) > 0.45) & (n > -0.12)); A = _lay(A, "#8a3420", _halftone(X, Y, 44, (v - 0.60) * 1.6))
    slope = np.hypot(np.gradient(f, axis=0), np.gradient(f, axis=1)) * 2 + 1e-5; far = np.minimum(c, 1 - c) / slope; w = (1.2 + 2.6 * nz.rand01(g, b, seed=3)) * (0.7 + 1.0 * np.clip(n + 0.35, 0, 1.1)); ink = tg.smooth(w + 0.7, w - 0.3, far) * (nz.rand01(g, b, seed=2) > 0.10)      # far: pixels from the line
    e = np.minimum(v, 1 - v); ink = np.maximum(ink, tg.smooth(0.030, 0.018, e)); joint = r.uniform(0.1, 0.9, boards)[b]; ink = np.maximum(ink, tg.smooth(0.0036, 0.0022, np.abs(_wrap(X - joint))))
    for x, y, rr, ph in ((0.70, 0.36, 0.105, 0.4), (0.30, 0.66, 0.085, 2.0), (0.62, 0.40, 0.080, 4.0)):                # cups stood here
        dx, dy = _wrap(X - x), _wrap(Y - y); q = np.hypot(dx, dy); a = np.arctan2(dy, dx); wd = 0.0075 + 0.0045 * np.sin(a * 2 + ph) + 0.0025 * np.sin(a * 5); A = _lay(A, "#7a2c2c", (np.abs(q - rr) < wd) & (n * 0.6 + np.sin(a * 3 + ph) * 0.25 < 0.24))
    for x, y, kind in knots:
        dx, dy = _wrap(X - x), _wrap(Y - y)
        if kind:                                                             # an eye: almond, iris, a slit of light
            u, q = dx / 0.062, dy / 0.034; lid = np.abs(q) - (1 - np.clip(np.abs(u), 0, 1) ** 1.8); inside = lid < 0; A = _lay(A, CREAM, inside); ir = np.hypot(dx - 0.006, dy + 0.002); A = _lay(A, (TEAL, PINK, VIOLET)[int(x * 10) % 3], inside & (ir < 0.024)); ink = np.where(inside, 0, ink); ink = np.maximum(ink, (np.abs(lid) < 0.22) & (np.abs(u) < 1.12)); ink = np.maximum(ink, inside & ((ir < 0.0105) | (np.abs(ir - 0.024) < 0.0026))); A = _lay(A, "#ffffff", np.hypot(dx + 0.002, dy + 0.010) < 0.0042); ink = np.where(np.hypot(dx + 0.002, dy + 0.010) < 0.0042, 0, ink)
        else:
            q = np.hypot(dx * 0.62, dy); ink = np.maximum(ink, tg.smooth(0.0135, 0.011, q))
    for _ in range(26):                                                      # scratches: a pale line with an ink one beside it
        x, y, a, ln = r.uniform(0, 1), r.uniform(0, 1), r.uniform(-0.5, 0.5) + (math.pi / 2 if r.random() < 0.3 else 0), r.uniform(0.03, 0.12); dx, dy = _wrap(X - x), _wrap(Y - y); u, q = dx * math.cos(a) + dy * math.sin(a), -dx * math.sin(a) + dy * math.cos(a); on = np.abs(u) < ln / 2; A = _lay(A, "#ffd9a0", on & (np.abs(q) < 0.0014)); ink = np.where(on & (np.abs(q) < 0.0014), 0, ink); ink = np.maximum(ink, on & (np.abs(q - 0.0026) < 0.0011))
    ink = ink * (1 - 0.35 * tg.smooth(0.25, 0.5, n)); A = _lay(A, "#2a1024", ink); return tg.out(_half(A), None, 0.9)


def shelf(size=1024, rev=""):
    """Two shelves of records, seen from the far side of the shop: a wall of spines with ink between them. Something lives behind them."""
    s = Sheet(size, size, "#1a1030"); rng = np.random.default_rng(13); pal = [CREAM, YELLOW, TEAL, RED, COBALT, ORANGE, MINT, VIOLET, PINK, "#d9b98a", "#2f8a65", "#c43a6a", "#4a52c8", "#8a3ac0"]; H = 0.5
    for row in range(2):
        y1 = (row + 1) * H - 0.045; x = 0.004; top = row * H + 0.022; last = None
        while x < 0.985:
            w = float(rng.uniform(0.016, 0.040)); w = min(w, 0.998 - x)
            if rng.random() < 0.035 and x < 0.90:                            # a gap: two eyes in the dark
                q = 0.036; cy = y1 - rng.uniform(0.06, 0.20)
                for e in (0.32, 0.72):
                    s.fill(ell(x + q * e, cy, 0.0062, 0.0085), YELLOW); s.fill(ell(x + q * e, cy, 0.0018, 0.0062), INK)
                x += q; continue
            y0 = top + float(rng.uniform(0, 0.055)); c = pal[rng.integers(len(pal))]
            while c == last:
                c = pal[rng.integers(len(pal))]
            last = c; d = pal[rng.integers(len(pal))]; d = CREAM if d == c else d; P = [(x, y0), (x + w, y0), (x + w, y1), (x, y1)]; s.fill(P, c); kind = rng.integers(7); my = y0 + (y1 - y0) * rng.uniform(0.25, 0.6)
            if kind == 0:
                for j in range(3):
                    yy = my + 0.022 * j; s.fill([(x, yy), (x + w, yy), (x + w, yy + 0.010), (x, yy + 0.010)], d)
            elif kind == 1:
                n = int((y1 - y0) / 0.022)
                for j in range(n):
                    yy = y0 + j * 0.022; s.fill([(x, yy), (x + w, yy + 0.011), (x, yy + 0.022)], d)
            elif kind == 2:
                s.fill(ell(x + w / 2, my, w * 0.36), d); s.fill(ell(x + w / 2, my, w * 0.14), INK)
            elif kind == 3:
                s.fill([(x, y0), (x + w, y0), (x + w, y0 + 0.07), (x, y0 + 0.07)], d); s.fill([(x, y1 - 0.05), (x + w, y1 - 0.05), (x + w, y1), (x, y1)], d)
            elif kind == 4:
                s.fill(bolt(x + w / 2, my, w * 0.95), d)
            s.dots(P, INK, lambda X_, Y_, y1=y1, x=x, w=w: (Y_ - y1 + 0.13) * 3.2 + (X_ - x) / w * 0.18, 0.0090); s.stroke([(x + w, y0), (x + w, y1)], 0.0072, INK, 0); s.stroke([(x, y0), (x + w, y0)], 0.0060, INK, 0); x += w
        s.fill([(0, y1), (1, y1), (1, y1 + 0.045), (0, y1 + 0.045)], "#d87a34"); s.dots([(0, y1), (1, y1), (1, y1 + 0.045), (0, y1 + 0.045)], "#8a3420", lambda X_, Y_, y1=y1: (Y_ - y1) * 22 - 0.1, 0.0100); s.stroke([(0, y1 + 0.001), (1, y1 + 0.001)], 0.008, INK, 0); s.stroke([(0, y1 + 0.044), (1, y1 + 0.044)], 0.008, INK, 0)
        for x in (0.125, 0.375, 0.625, 0.875):
            s.fill(ell(x, y1 + 0.022, 0.006), INK)
    return tg.out(s.done(80, slip=(0.0015, 0.001), wear=0.25, grain=0.0), None, 0.9)


def grooves(size=1024, rev=""):
    """A record, unrolled: u runs round it, v from the middle out. Printed like a picture disc: two rings of flames that lick outward, stars between them, and the grooves in thin lines."""
    size = size * 2; X, Y = nz.grid(size); v = 1 - Y; n = nz.tile_fbm(size, 5, 4, seed=5); A = np.ones((size, size, 3)) * np.array(tg.rgb("#2a2070"))[:3]; A = _lay(A, "#1c1450", _halftone(X, Y, 36, 0.50 + 0.5 * np.sin(two * (v * 2 + 0.2))))
    for base, cs, sh in ((0.17, ("#6a34d8", "#a070ff", "#e0c8ff"), 0.0), (0.67, ("#2458e8", "#4f96ff", "#b8e0ff"), 0.5)):
        H = _wrap(v - base) + 0.10                                           # height above the foot of the flames
        for k, (c, hh, w_) in enumerate(zip(cs, (0.27, 0.185, 0.095), (0.46, 0.33, 0.17))):
            f = np.full(X.shape, 9.0)
            for x0, tall, lean in ((0.09, 1.0, 0.16), (0.27, 0.66, 0.12), (0.43, 0.92, 0.18), (0.60, 0.58, 0.10), (0.76, 1.0, 0.15), (0.93, 0.70, 0.12)):
                h = hh * tall; q = np.clip(H / h, 0, 1); mid = x0 + lean * h * 3.0 * q ** 2 + 0.012 * np.sin(H * 60); half = 0.118 * w_ / 0.46 * (1 - q) ** 0.75 * (1 + 0.5 * q); f = np.minimum(f, np.where(H < h, np.abs(_wrap(X - mid)) - half, 9.0))
            low = 0.012 * np.sin(two * X * 5) + 0.014 * k; f = np.maximum(f, low - H); A = _lay(A, INK, f < 0.0065) if k == 0 else A; A = _lay(A, c, f < 0); A = _lay(A, cs[k - 1], (f < 0) & _halftone(X, Y, 48, 1.0 - (H - low) / hh * 2.4)) if k else A
    for x, y, rr, c in ((0.18, 0.455, 0.036, PINK), (0.52, 0.440, 0.026, YELLOW), (0.83, 0.460, 0.032, "#40e0d0"), (0.35, 0.955, 0.028, YELLOW), (0.68, 0.945, 0.036, PINK), (0.02, 0.950, 0.024, "#40e0d0")):
        dx, dy = _wrap(X - x), _wrap(v - y); a = (np.arctan2(dx, dy) / two * 5 + 0.5) % 1 - 0.5; q = np.hypot(dx, dy); r5 = rr * 0.40 / np.maximum(0.40 * np.cos(a * two / 5) + 1.02 * np.abs(np.sin(a * two / 5)), 1e-6); A = _lay(A, INK, q < r5 + 0.008); A = _lay(A, c, q < r5)
    g = v * 60; line = np.abs(g % 1 - 0.5) * 2; k = nz.rand01(np.floor(g).astype(int), seed=7); cut = line > 0.84 - 0.10 * k; A = A * (1 - 0.62 * (cut & (n < 0.45)))[..., None]; hi = (line < 0.16) & (k > 0.45) & (np.sin(two * (X * 2 + k * 3)) > 0.15); A = A * (1 - hi[..., None] * 0.35) + hi[..., None] * 0.35 * np.array([0.72, 0.78, 1.0])
    for y in (0.02, 0.52):
        A = _lay(A, INK, np.abs(_wrap(v - y)) < 0.0065)
    return tg.out(_half(A), None, 0.9)


def works(size=1024, rev=""):
    """The walls of the machine room: a print of gears, pipes and bolts in two dark tones with pale lines, so that everything in front of it stands out."""
    s = Sheet(size, size, "#4a2a9a"); rng = np.random.default_rng(17); s.dots(None, "#371c7c", lambda X, Y: 0.55 + 0.45 * np.sin(two * (X + 0.1)) * np.sin(two * Y), 1 / 48.0, 45)

    def each(x, y, r, f):                                                    # draws it again beyond the edges, so the picture tiles
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                if -r < x + dx < 1 + r and -r < y + dy < 1 + r:
                    f(x + dx, y + dy)

    def gear(x, y, r, n, c, c2, face=False):
        a = np.arange(4 * n) * two / (4 * n); q = np.where((np.arange(4 * n) // 2) % 2 == 0, r, r * 0.86); s.fill(np.stack([x + q * np.cos(a), y + q * np.sin(a)], 1), c, 0.0075); s.fill(ell(x, y, r * 0.66), c2, 0.006)
        if face:
            for e in (-1, 1):
                s.fill(ell(x + e * r * 0.25, y - r * 0.12, r * 0.17), CREAM, 0.005); s.fill(ell(x + e * r * 0.25, y - r * 0.08, r * 0.07), INK)
            s.stroke(curve([(x - r * 0.32, y + r * 0.26), (x, y + r * 0.40), (x + r * 0.32, y + r * 0.26)], 6, False), 0.009, INK, 0.2)
        else:
            for k in range(5):
                b = two * k / 5 + 0.3; s.stroke([(x + r * 0.18 * math.cos(b), y + r * 0.18 * math.sin(b)), (x + r * 0.70 * math.cos(b), y + r * 0.70 * math.sin(b))], r * 0.16, INK, 0); s.stroke([(x + r * 0.15 * math.cos(b), y + r * 0.15 * math.sin(b)), (x + r * 0.72 * math.cos(b), y + r * 0.72 * math.sin(b))], r * 0.10, c, 0)
            s.fill(ell(x, y, r * 0.20), c, 0.006); s.fill(ell(x, y, r * 0.07), INK)
    for y, w_, c in ((0.055, 0.050, "#6a3ac8"), (0.52, 0.042, "#2a5ab8")):   # pipes
        s.stroke([(-0.1, y), (1.1, y)], w_ + 0.016, INK, 0); s.stroke([(-0.1, y), (1.1, y)], w_, c, 0); s.stroke([(-0.1, y - w_ * 0.24), (1.1, y - w_ * 0.24)], w_ * 0.16, "#b8a4ff", 0)
        for x in (0.10, 0.60):
            s.fill([(x, y - w_ * 0.78), (x + 0.045, y - w_ * 0.78), (x + 0.045, y + w_ * 0.78), (x, y + w_ * 0.78)], "#8a5ae0", 0.007)
    for x, w_, c in ((0.36, 0.042, "#2a5ab8"),):
        s.stroke([(x, -0.1), (x, 1.1)], w_ + 0.016, INK, 0); s.stroke([(x, -0.1), (x, 1.1)], w_, c, 0); s.stroke([(x - w_ * 0.24, -0.1), (x - w_ * 0.24, 1.1)], w_ * 0.16, "#9ac0ff", 0)
    for x, y, r, n, c, c2, f in ((0.17, 0.29, 0.155, 14, "#7a4ae0", "#3a1f80", True), (0.68, 0.28, 0.185, 16, "#2f62d8", "#23307c", False), (0.92, 0.74, 0.150, 13, "#7a4ae0", "#3a1f80", False), (0.56, 0.76, 0.125, 12, "#1f8fa0", "#164a6a", True), (0.20, 0.80, 0.165, 14, "#2f62d8", "#23307c", False)):
        each(x, y, r, lambda u, v, r=r, n=n, c=c, c2=c2, f=f: gear(u, v, r, n, c, c2, f))
    for x, y in ((0.47, 0.13), (0.47, 0.42), (0.03, 0.62), (0.40, 0.62), (0.74, 0.60), (0.40, 0.95), (0.72, 0.95), (0.03, 0.48)):
        s.fill(ell(x, y, 0.014), CREAM, 0.007); s.stroke([(x - 0.008, y - 0.005), (x + 0.008, y + 0.005)], 0.005, INK, 0)
    return tg.out(s.done(90, slip=(0.002, 0.0015), wear=0.25, grain=0.0), None, 0.9)


def paint(size=512, rev=""):
    """White paint for every color of the shop: halftone in clouds, knocks and scuffs with an ink edge."""
    X, Y = nz.grid(size); f = nz.tile_fbm(size, 3, 4, seed=31); g = nz.tile_fbm(size, 11, 4, seed=32, warp=0.5); A = np.ones((size, size, 3)) * 0.97; A = np.where(_halftone(X, Y, 26, (f + 0.05) * 1.1)[..., None], A * 0.80, A); chip = tg.smooth(0.44, 0.46, g); rim = tg.smooth(0.035, 0.015, np.abs(g - 0.45)); A = A * (1 - 0.42 * chip[..., None]); return tg.out(A * (1 - 0.60 * rim[..., None]), None, 0.9)


def weave(size=512, rev=""):
    """Speaker cloth: a net of little diamonds with a bat in the middle of every ninth."""
    X, Y = nz.grid(size); n = 9; u, v = (X + Y) * n, (X - Y) * n; a, b = u - np.floor(u) - 0.5, v - np.floor(v) - 0.5; e = 0.5 - np.maximum(np.abs(a), np.abs(b)); i, j = np.floor(u).astype(int), np.floor(v).astype(int); A = np.ones((size, size, 3)) * 0.95; A = np.where((((i + j) % 2) == 0)[..., None], A * 0.78, A); d = np.hypot(a, b); A = np.where(((d < 0.16) & ((i * 2 + j) % 3 == 0))[..., None], 0.30, A); ink = tg.smooth(0.075, 0.045, e); return tg.out(A * (1 - 0.86 * ink[..., None]), None, 0.9)


# ================================================================================================ the rest of the room, all round
def room(path, eye, W=2048, H=1024):
    """Ceiling, upper walls and the floor below the counter, as the pilots see them from the middle of the shop: flat tones, ink, dots."""
    lo, hi = np.meshgrid((np.arange(W) + 0.5) / W * two, (0.5 - (np.arange(H) + 0.5) / H) * math.pi); d = np.stack([np.sin(lo) * np.cos(hi), np.sin(hi), np.cos(lo) * np.cos(hi)], 2); box = np.array([[-1000, 1400], [-420, 800], [-760, 1150]], float); k = np.where(d > 0, (box[:, 1] - eye) / np.maximum(d, 1e-9), (box[:, 0] - eye) / np.minimum(d, -1e-9)); w = k.argmin(2); P = eye + d * k.min(2)[..., None]; x, y, z = P[..., 0], P[..., 1], P[..., 2]
    c = lambda q: np.array(tg.rgb(q))[:3]; C = np.zeros((H, W, 3)) + c("#1d1a5c")  # noqa: E731
    dot = lambda u, v, p, f: np.hypot(((u + v) / p) % 1 - 0.5, ((u - v) / p) % 1 - 0.5) < 0.72 * np.sqrt(np.clip(f, 0, 1))  # noqa: E731
    wall = w != 1; a = np.where(w == 0, z, x); st = np.floor(a / 90).astype(int); C = np.where((wall & (st % 2 == 0))[..., None], c("#2a2478"), C)                # striped wallpaper with bats' eyes
    mx, my = (a % 90) - 45, (y % 110) - 55; C = np.where((wall & (np.abs(mx) / 26 + np.abs(my) / 40 < 1))[..., None], c("#4a34a8"), C); C = np.where((wall & (np.abs(np.abs(mx) / 26 + np.abs(my) / 40 - 1) < 0.10))[..., None], c("#0e0a24"), C); C = np.where((wall & (np.hypot(mx, my) < 9))[..., None], c("#c8a83a"), C); C = np.where((wall & (np.hypot(mx * 2.4, my) < 7))[..., None], c("#0e0a24"), C)
    C = np.where((wall & dot(a, y, 26, (y - 430) / 420))[..., None], c("#120e34"), C); up = (w == 1) & (d[..., 1] > 0); beam = np.abs((x + 1000) % 300 - 150); C = np.where(up[..., None], c("#151238"), C); C = np.where((up & dot(x, z, 40, 0.45))[..., None], c("#231e58"), C); C = np.where((up & (beam < 40))[..., None], c("#3a2a80"), C); C = np.where((up & (np.abs(beam - 40) < 6))[..., None], c("#0a0718"), C)
    dn = (w == 1) & (d[..., 1] < 0); tile = (np.floor(x / 110) + np.floor(z / 110)) % 2 == 0; C = np.where(dn[..., None], np.where(tile[..., None], c("#2a2070"), c("#120e34")), C); C = np.where((dn & dot(x, z, 24, 0.35))[..., None], c("#1a1448"), C); C = np.where((wall & (np.abs(y - 780) < 14))[..., None], c("#0a0718"), C)
    im = Image.fromarray((np.clip(C, 0, 1) * 255).astype(np.uint8)); im.save(path, quality=90); return path


GENS = dict(sleeves0=lambda: sleeves(part=0), sleeves1=lambda: sleeves(part=1), sleeves2=lambda: sleeves(part=2), small_pictures=small_pictures, big_pictures=big_pictures, strips=strips, desk=desk, shelf=shelf, grooves=grooves, works=works, paint=paint, weave=weave)

if __name__ == "__main__":
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    for n in sys.argv[2:] or GENS:
        Image.fromarray((np.clip(GENS[n]()["albedo"], 0, 1) * 255).astype(np.uint8)).save(os.path.join(out, n + ".png")); print(n)
