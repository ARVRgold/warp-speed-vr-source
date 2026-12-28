"""pitkit_paint - the print shop of THE PIT. Surfaces are white paper with black ink, so every room can give them its own color; the pictures
(posters, murals, cartons, cutouts) carry their colors. Same brush as the third coat of the indoor maps (coat_ink), all shapes our own.
A picture is f(b, w, h[, q]): b a canvas of w x h cells, y up; one cell is an eighth of its sheet."""
import hashlib
import inspect
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "speed-maps"))
import coat_ink as ink  # noqa: E402
import coat_sticker as st  # noqa: E402
import coat_sticker_art as pics  # noqa: E402
from coat_ink import BLACK, BONE, Ink, oval, smooth  # noqa: E402
from coat_sticker_art import R, frame, pic, smile, heart  # noqa: E402
from roomkit import tg  # noqa: E402

MUSTARD, MOSS, RUST, HOT, SODIUM, NAVY, PLUM, SEA, PAPER, CARD = "#e2a21c", "#6f8a2f", "#b8492a", "#ff3d94", "#ffb23a", "#1d1a3c", "#4a2a5e", "#1fa79a", "#fff6e2", "#d79a52"
# what things are made of: name -> (color, face style of the skin)
STUFF = {"wood": ("#b87a42", "wood"), "ply": ("#d8a867", "wood"), "black": ("#37314a", "plain"), "white": ("#efe6d2", "plain"), "steel": ("#98a6b4", "plain"), "iron": ("#5f6376", "plain"), "brass": ("#e6b02e", "plain"), "rust": ("#b5532a", "plain"), "tin": ("#b3ab96", "plain"),
         "red": ("#d8402e", "plain"), "mustard": (MUSTARD, "plain"), "moss": (MOSS, "plain"), "pink": (HOT, "plain"), "sea": (SEA, "plain"), "plum": ("#6b3f86", "plain"), "card": (CARD, "plain"), "leather": ("#8a4a34", "soft"), "cloth": ("#c9b48e", "soft"), "velvet": ("#a3243c", "soft"), "rubber": ("#2b2734", "plain")}


class Frames(object):
    """Ink frames for the faces of things (the skin of coat_sticker, without its house)."""
    def __init__(self):
        self.skin = st.Skin(); self.p = st.Press.__new__(st.Press); self.p.skin = self.skin

    def skinned(self, mesh, style="plain", R_=np.eye(3), k=1.0):
        return self.p.skinned(mesh, style, R_, k)


# =============================================================================================== surfaces that repeat
def g(v):
    return (v, v, v)


class Tile(Ink):
    """A canvas whose right edge continues on its left and whose top continues at its bottom."""
    def __init__(self, size, px, back=(0.86, 0.86, 0.86), seed=0):
        super().__init__(size, size, back, size=(px, px), ss=2, seed=seed); self.busy = False; self.line = 0.022

    def _round(self, pts, pad, f):
        p = np.asarray(pts, float); lo, hi = p.min(0) - pad, p.max(0) + pad; s = self.R.bit_generator.state; self.busy = True
        for dx in (-self.w, 0, self.w):
            for dy in (-self.h, 0, self.h):
                if hi[0] + dx > 0 and lo[0] + dx < self.w and hi[1] + dy > 0 and lo[1] + dy < self.h:
                    self.R.bit_generator.state = s; f(p + [dx, dy])
        self.busy = False

    def fill(self, pts, color, line=None, ink=BLACK, shade=None, wob=0.35):
        if self.busy:
            return super().fill(pts, color, line, ink, shade, wob)
        self._round(pts, 0.08, lambda q: super(Tile, self).fill(q, color, line, ink, shade, wob))

    def stroke(self, pts, width, color=BLACK, wob=0.35, taper=False):
        if self.busy:
            return super().stroke(pts, width, color, wob, taper)
        self._round(pts, 0.05, lambda q: super(Tile, self).stroke(q, width, color, wob, taper))

    def dotted(self, tone, color, n=36):
        """Halftone that repeats with the tile: n dots along a diagonal."""
        self.dots(tone, color, self.w / (n * math.sqrt(2)) * 1.0, 45.0)

    def wave(self, seed, k=3):
        """A soft field that repeats, 0..1."""
        r = np.random.default_rng(seed); q = [(int(r.integers(-k, k + 1)), int(r.integers(1, k + 1)), r.uniform(0, 6.3), r.uniform(0.4, 1)) for _ in range(5)]; s = sum(c for *_, c in q); f = 2 * math.pi / self.w
        return lambda x, y: 0.5 + 0.5 * sum(c * np.sin((a * x + b * y) * f + p) for a, b, p, c in q) / s * 1.7


def quad(x0, y0, x1, y1, r, j=0.012, cut=0.0):
    """A hand-drawn rectangle."""
    e = r.uniform(-j, j, 8); return [(x0 + e[0] + cut, y0 + e[1]), (x1 + e[2] - cut, y0 + e[3]), (x1 + e[4], y0 + cut + e[3]), (x1 + e[4], y1 + e[5] - cut), (x1 + e[4] - cut, y1 + e[5]), (x0 + e[6] + cut, y1 + e[7]), (x0 + e[6], y1 + e[7] - cut), (x0 + e[0], y0 + e[1] + cut)] if cut else [(x0 + e[0], y0 + e[1]), (x1 + e[2], y0 + e[3]), (x1 + e[4], y1 + e[5]), (x0 + e[6], y1 + e[7])]


def brick(px):
    b = Tile(2.5, px, BLACK, 3); r = np.random.default_rng(3); H = 0.25
    for j in range(10):
        for i in range(5):
            x = i * 0.5 + (0.25 if j % 2 else 0.0); y = j * H; v = float(r.choice([0.74, 0.82, 0.88, 0.94], p=[0.18, 0.3, 0.32, 0.2])); q = quad(x + 0.014, y + 0.013, x + 0.486, y + H - 0.013, r, 0.008, 0.016)
            b.fill(q, g(v), 0)
            if r.random() < 0.30:                                            # a dent, a chip, a crack
                cx, cy = x + r.uniform(0.1, 0.4), y + r.uniform(0.07, 0.18); b.stroke([(cx - 0.05, cy + 0.03), (cx, cy), (cx + 0.02, cy - 0.04), (cx + 0.07, cy - 0.05)], [0.012, 0.005], BLACK, 0.2)
            if r.random() < 0.35:
                b.stroke([(x + 0.05, y + H - 0.045), (x + r.uniform(0.15, 0.3), y + H - 0.045)], 0.012, g(1.0), 0.2)
            if r.random() < 0.16:
                c = x + (0.03 if r.random() < 0.5 else 0.47); s = 1 if c < x + 0.25 else -1; b.fill([(c - s * 0.03, y), (c + s * 0.09, y), (c + s * 0.03, y + 0.05), (c + s * 0.05, y + 0.10), (c - s * 0.03, y + 0.12)], BLACK, 0)
    f = b.wave(4); b.dotted(lambda x, y: np.clip(f(x, y) * 1.5 - 0.82, 0, 0.62), g(0.42), 56); return b


def tin(px):
    """Riveted sheets, 1.25 m, with dents and a slip of light."""
    b = Tile(2.5, px, BLACK, 5); r = np.random.default_rng(5)
    for j in range(2):
        for i in range(2):
            x, y = i * 1.25, j * 1.25; b.fill(quad(x + 0.012, y + 0.012, x + 1.238, y + 1.238, r, 0.006, 0.03), g((0.84, 0.90)[(i + j) % 2]), 0); [b.disc(x + u, y + v, 0.020, g(1.0), 0.010) for u, v in ((0.08, 0.08), (1.17, 0.08), (0.08, 1.17), (1.17, 1.17), (0.625, 0.08), (0.625, 1.17), (0.08, 0.625), (1.17, 0.625))]
            b.stroke([(x + 0.17, y + 1.08), (x + r.uniform(0.45, 0.8), y + 1.08)], 0.026, g(1.0), 0.2); b.stroke([(x + 0.95, y + 0.17), (x + 1.08, y + 0.17), (x + 1.08, y + 0.40)], 0.016, g(0.45), 0.3)
            if (i + j) % 2:
                cx, cy = x + r.uniform(0.4, 0.8), y + r.uniform(0.4, 0.8); b.stroke(oval(cx, cy, 0.17, 0.11, 20, 20, 170, 400), [0.006, 0.020, 0.006], BLACK, 0.2); b.stroke(oval(cx, cy, 0.09, 0.055, 20, 14, 190, 370), [0.004, 0.012, 0.004], g(0.4), 0.2)
    f = b.wave(9); b.dotted(lambda x, y: np.clip(f(x, y) * 1.4 - 0.92, 0, 0.5), g(0.64), 50); return b


def concrete(px):
    """A floor somebody poured in a hurry: long cracks, stains, a few pebbles."""
    b = Tile(5.0, px, g(0.88), 7); r = np.random.default_rng(7); f, h = b.wave(3, 2), b.wave(11, 3); b.dotted(lambda x, y: np.clip(f(x, y) * 1.7 - 0.95, 0, 0.7), g(0.62), 60); b.dotted(lambda x, y: np.clip(h(x, y) * 1.7 - 1.18, 0, 0.6), g(0.45), 60)
    for x in (0.0, 2.5):                                                     # joints
        b.stroke([(x, -0.1), (x + 0.01, 1.3), (x, 2.6), (x + 0.015, 3.9), (x, 5.1)], 0.026, BLACK, 0.3); b.stroke([(-0.1, x), (1.2, x + 0.012), (2.6, x), (3.8, x + 0.01), (5.1, x)], 0.026, BLACK, 0.3)
    for _ in range(9):
        p = r.uniform(0, 5, 2); a = r.uniform(0, 6.3); q = [p]
        for _s in range(int(r.integers(4, 8))):
            a += r.uniform(-0.7, 0.7); q.append(q[-1] + 0.17 * np.array([math.cos(a), math.sin(a)]))
        b.stroke(q, [0.022, 0.014, 0.005], BLACK, 0.3); k = len(q) // 2; b.stroke([q[k], q[k] + 0.13 * np.array([math.cos(a + 1.3), math.sin(a + 1.3)]), q[k] + 0.22 * np.array([math.cos(a + 0.9), math.sin(a + 0.9)])], [0.012, 0.004], BLACK, 0.2)
    for _ in range(26):
        x, y = r.uniform(0, 5, 2); b.fill(oval(x, y, r.uniform(0.014, 0.034), r.uniform(0.010, 0.022), r.uniform(0, 90), 10), g(0.7), 0.009)
    for _ in range(5):
        x, y = r.uniform(0, 5, 2); b.stroke(oval(x, y, 0.20, 0.17, 0, 24, r.uniform(0, 180), 330 + r.uniform(0, 100)), [0.004, 0.018, 0.010, 0.003], g(0.5), 0.4)
    return b


def checker(px):
    """Steel floor plate: short thick strokes, turned by turns."""
    b = Tile(1.25, px, g(0.84), 9); n = 10; s = 1.25 / n; f = b.wave(2, 2); b.dotted(lambda x, y: np.clip(f(x, y) * 1.4 - 0.8, 0, 0.55), g(0.55), 30)
    for i in range(n):
        for j in range(n):
            x, y = (i + 0.5) * s, (j + 0.5) * s; a = math.radians(45 if (i + j) % 2 else -45); d = np.array([math.cos(a), math.sin(a)]) * s * 0.36; b.stroke([np.array([x, y]) - d, np.array([x, y]) + d], 0.034, BLACK, 0.05); b.stroke([np.array([x, y]) - d * 0.8, np.array([x, y]) + d * 0.8], 0.016, g(1.0), 0.05)
    b.stroke([(0, -0.1), (0, 1.4)], 0.02, BLACK, 0.05); b.stroke([(-0.1, 0), (1.4, 0)], 0.02, BLACK, 0.05); return b


def planks(px):
    b = Tile(2.5, px, BLACK, 13); r = np.random.default_rng(13)
    for i in range(10):
        x = i * 0.25; cut = r.uniform(0.2, 2.3); v = float(r.choice([0.76, 0.84, 0.92])); b.fill([(x + 0.011, -0.1), (x + 0.239, -0.1), (x + 0.239, 2.6), (x + 0.011, 2.6)], g(v), 0); b.stroke([(x, cut), (x + 0.25, cut)], 0.018, BLACK, 0.1); [b.disc(x + u, cut + e, 0.011, BLACK, 0) for u in (0.05, 0.20) for e in (-0.05, 0.05)]
        for _ in range(3):
            y0 = r.uniform(0, 2.5); x0 = x + r.uniform(0.05, 0.2); b.stroke([(x0, y0), (x0 + r.uniform(-0.02, 0.02), y0 + 0.35), (x0 + r.uniform(-0.01, 0.01), y0 + 0.8)], [0.003, 0.011, 0.003], g(0.34), 0.2)
        if i % 3 == 1:
            y0 = r.uniform(0.3, 2.2); b.disc(x + 0.125, y0, 0.045, g(0.5), 0.014, ry=0.075); b.disc(x + 0.125, y0, 0.014, BLACK, 0, ry=0.03)
    return b


def tiles(px):
    """Washroom tiles that lost a few of their friends."""
    b = Tile(2.5, px, BLACK, 17); r = np.random.default_rng(17); n = 10; s = 2.5 / n
    for i in range(n):
        for j in range(n):
            u = r.random(); x, y = i * s, j * s
            if u < 0.04:
                b.fill(quad(x + 0.01, y + 0.01, x + s - 0.01, y + s - 0.01, r, 0.004), g(0.34), 0); b.stroke([(x + 0.05, y + 0.06), (x + 0.19, y + 0.05)], 0.008, g(0.2)); continue
            b.fill(quad(x + 0.009, y + 0.009, x + s - 0.009, y + s - 0.009, r, 0.004, 0.012), g(0.94 if (i + j) % 2 else 0.86), 0); b.stroke([(x + 0.045, y + s - 0.05), (x + 0.045, y + s - 0.11)], 0.012, g(1.0), 0); b.stroke([(x + 0.045, y + s - 0.045), (x + 0.11, y + s - 0.045)], 0.012, g(1.0), 0)
            if u > 0.93:
                b.stroke([(x + 0.02, y + 0.15), (x + 0.10, y + 0.12), (x + 0.13, y + 0.05), (x + 0.22, y + 0.02)], [0.010, 0.004], BLACK, 0.2)
    f = b.wave(6); b.dotted(lambda x, y: np.clip(f(x, y) * 1.4 - 0.86, 0, 0.55), g(0.55), 56); return b


def bags(px):
    """A heap seen from the side: bags, shirts, sleeves, socks, one glove that waves."""
    b = Tile(2.5, px, g(0.5), 19); r = np.random.default_rng(19); b.line = 0.026; n = 7
    spots = [((i + 0.5 * (j % 2) + r.uniform(-0.2, 0.2)) * 2.5 / n, (j + r.uniform(-0.2, 0.2)) * 2.5 / n) for j in range(n, 0, -1) for i in range(n)]
    for k, (x, y) in enumerate(spots):
        kind = r.integers(0, 6); v = float(r.choice([0.70, 0.80, 0.90, 0.98])); t = r.uniform(-50, 50); c, s = math.cos(math.radians(t)), math.sin(math.radians(t)); T = lambda q: [(x + u * c - w * s, y + u * s + w * c) for u, w in q]                # noqa: E731
        if kind <= 1:                                                        # a tied bag
            p = [(0.25 * math.cos(a) * r.uniform(0.9, 1.1), 0.22 * math.sin(a) * r.uniform(0.9, 1.1)) for a in np.linspace(0, 6.28, 9)[:-1]]; b.fill(smooth(T(p), 6), g(v), shade=(g(v * 0.62), -55, 0.45, 0.044)); [b.stroke(T([(0.02 * i, 0.19), (0.07 * i, 0.08), (0.10 * i, -0.02)]), [0.016, 0.004], BLACK) for i in (-1.4, 0.3, 1.5)]; b.fill(T([(-0.03, 0.20), (-0.09, 0.31), (0.0, 0.27), (0.08, 0.32), (0.04, 0.20)]), g(v), 0.02)
        elif kind == 2:                                                      # a sock
            b.fill(smooth(T([(-0.07, 0.24), (0.07, 0.24), (0.07, 0.0), (0.20, -0.09), (0.18, -0.20), (0.0, -0.18), (-0.08, -0.05)]), 6), g(v)); [b.stroke(T([(-0.07, q), (0.07, q)]), 0.024, BLACK, 0.1) for q in (0.17, 0.10, 0.03)]
        elif kind == 3:                                                      # a sleeve
            b.fill(smooth(T([(-0.30, 0.10), (0.05, 0.13), (0.30, 0.02), (0.27, -0.13), (0.0, -0.05), (-0.28, -0.08)]), 6), g(v), shade=(g(v * 0.62), -70, 0.4, 0.044)); [b.stroke(T([(-0.20 + 0.12 * i, -0.02), (-0.14 + 0.12 * i, 0.06)]), [0.014, 0.004], BLACK) for i in range(3)]
        elif kind == 4:                                                      # a case
            b.fill(T([(-0.24, -0.16), (0.24, -0.16), (0.24, 0.16), (-0.24, 0.16)]), g(v), 0.03); b.stroke(T([(-0.24, 0.02), (0.24, 0.02)]), 0.018, BLACK, 0.1); b.stroke(T([(-0.07, 0.16), (-0.06, 0.23), (0.06, 0.23), (0.07, 0.16)]), 0.026, BLACK, 0.1); [b.fill(T([(q - 0.03, -0.03), (q + 0.03, -0.03), (q + 0.03, 0.06), (q - 0.03, 0.06)]), g(1.0), 0.014) for q in (-0.13, 0.13)]
        else:                                                                # a hat
            b.disc(x, y - 0.03, 0.25, g(v * 0.9), ry=0.09, turn=t); b.fill(smooth(T([(-0.14, 0.0), (-0.12, 0.18), (0.0, 0.14), (0.12, 0.18), (0.14, 0.0), (0.0, -0.04)]), 5), g(v)); b.stroke(T([(-0.135, 0.035), (0.0, 0.0), (0.135, 0.035)]), 0.04, BLACK, 0.1)
    return b


def cartons(px):
    """A wall of boxes, stacked by somebody who wanted to go home."""
    b = Tile(2.5, px, BLACK, 23); r = np.random.default_rng(23); y = 0.0; b.line = 0.024
    for h in (0.55, 0.40, 0.62, 0.45, 0.48):
        x = r.uniform(0, 0.4); x1 = x + 2.5
        while x < x1 - 1e-6:
            w = min(float(r.choice([0.38, 0.5, 0.62, 0.78])), x1 - x); w = x1 - x if x1 - x - w < 0.30 else w; v = float(r.choice([0.74, 0.82, 0.90, 0.97])); t = h - r.choice([0.0, 0.0, 0.05, 0.09]); b.fill(quad(x + 0.012, y + 0.012, x + w - 0.012, y + t - 0.012, r, 0.008), g(v), 0.018); m = x + w / 2; k = r.integers(0, 5)
            b.fill([(m - 0.05, y + 0.02), (m + 0.05, y + 0.02), (m + 0.05, y + t - 0.02), (m - 0.05, y + t - 0.02)] if k % 2 else [(x + 0.02, y + t * 0.62), (x + w - 0.02, y + t * 0.62), (x + w - 0.02, y + t * 0.80), (x + 0.02, y + t * 0.80)], g(v * 0.86), 0.010, wob=0.1)
            if k == 0:                                                       # this way up
                q = x + w * 0.2; b.fill([(q, y + 0.30), (q + 0.08, y + 0.20), (q + 0.035, y + 0.20), (q + 0.035, y + 0.07), (q - 0.035, y + 0.07), (q - 0.035, y + 0.20), (q - 0.08, y + 0.20)], BLACK, 0)
            elif k == 1:                                                     # it looks back
                q = x + w * 0.72; b.fill([(q - 0.10, y + 0.12), (q + 0.10, y + 0.12), (q + 0.10, y + 0.22), (q - 0.10, y + 0.22)], BLACK, 0); [b.disc(q + e, y + 0.17, 0.024, g(1.0), 0) for e in (-0.045, 0.045)]; [b.disc(q + e, y + 0.17, 0.010, BLACK, 0) for e in (-0.04, 0.05)]
            elif k == 2:
                b.stroke([(x + 0.07, y + 0.08), (x + 0.20, y + 0.08)], 0.02, BLACK, 0.1); b.stroke([(x + 0.07, y + 0.13), (x + 0.16, y + 0.13)], 0.02, BLACK, 0.1)
            b.stroke([(x + w - 0.04, y + 0.05), (x + w - 0.04, y + t - 0.08)], 0.018, g(v * 0.6), 0.3); x += w
        y += h
    f = b.wave(8); b.dotted(lambda x, y: np.clip(f(x, y) * 1.4 - 0.88, 0, 0.5), g(0.45), 56); return b


def lockers(px):
    """Five doors, two meters high; above them a dusty shelf."""
    b = Tile(2.5, px, BLACK, 29); r = np.random.default_rng(29); b.line = 0.02
    b.fill([(-0.1, 2.02), (2.6, 2.02), (2.6, 2.49), (-0.1, 2.49)], g(0.62), 0); [b.stroke([(x, 2.12), (x + 0.32, 2.12)], 0.02, BLACK, 0.2) for x in (0.1, 0.75, 1.5, 2.0)]; b.dotted(lambda x, y: np.where(y > 2.02, 0.35, 0), g(0.4), 56)
    for i in range(5):
        x = i * 0.5; v = (0.92, 0.84, 0.92, 0.78, 0.88)[i]; b.fill(quad(x + 0.012, 0.09, x + 0.488, 1.99, r, 0.004, 0.02), g(v), 0); b.stroke([(x + 0.06, 1.92), (x + 0.06, 1.30)], 0.014, g(1.0), 0.2)
        for y in (1.80, 1.73, 1.66):
            b.stroke([(x + 0.13, y), (x + 0.37, y)], 0.026, BLACK, 0.05)
        for y in (0.32, 0.25):
            b.stroke([(x + 0.13, y), (x + 0.37, y)], 0.026, BLACK, 0.05)
        b.fill([(x + 0.40, 0.98), (x + 0.45, 0.98), (x + 0.45, 1.14), (x + 0.40, 1.14)], g(0.55), 0.014); b.fill([(x + 0.17, 1.44), (x + 0.33, 1.44), (x + 0.33, 1.54), (x + 0.17, 1.54)], g(1.0), 0.012); b.stroke([(x + 0.46, 0.13), (x + 0.46, 0.8)], 0.012, g(0.5), 0.2)
        if i == 3:
            b.stroke(oval(x + 0.24, 0.75, 0.10, 0.13, 0, 18, 150, 380), [0.004, 0.018, 0.004], BLACK, 0.2)
    return b


def slats(px):
    """Roller shutter: ribs, one bent."""
    b = Tile(1.25, px, g(0.9), 31); n = 10; s = 1.25 / n
    for j in range(n):
        y = j * s; b.fill([(-0.1, y), (1.4, y), (1.4, y + s * 0.42), (-0.1, y + s * 0.42)], g(0.62), 0); b.stroke([(-0.1, y), (0.4, y + 0.004), (0.9, y - 0.003), (1.4, y)], 0.017, BLACK, 0.2); b.stroke([(0.05 + 0.07 * (j % 3), y + s * 0.74), (0.55 + 0.1 * (j % 4), y + s * 0.74)], 0.014, g(1.0), 0.2)
    return b


SURFACES = {"brick": (brick, 2.5, 1024), "tin": (tin, 2.5, 1024), "concrete": (concrete, 5.0, 1024), "checker": (checker, 1.25, 512), "planks": (planks, 2.5, 512), "tiles": (tiles, 2.5, 512), "bags": (bags, 2.5, 1024), "cartons": (cartons, 2.5, 1024), "lockers": (lockers, 2.5, 1024), "slats": (slats, 1.25, 256)}


# =============================================================================================== pictures
def hand(b, x, y, r, turn=0.0, flip=1, c="#f6b98a", cuff=HOT, line=0.035):
    """A fist that holds something: thumb across, cuff behind."""
    a = math.radians(turn); T = lambda q: [(x + r * (u * flip * math.cos(a) - v * math.sin(a)), y + r * (u * flip * math.sin(a) + v * math.cos(a))) for u, v in q]                                                                   # noqa: E731
    b.fill(T([(-0.55, -0.9), (0.55, -0.9), (0.62, -1.9), (-0.62, -1.9)]), cuff, line); b.fill(smooth(T([(-0.8, -0.8), (0.75, -0.85), (0.95, 0.1), (0.7, 0.75), (-0.7, 0.75), (-0.95, 0.0)]), 5), c, line)
    [b.stroke(T([(q, 0.7), (q * 1.05, 0.15)]), line * 0.8, BLACK, 0.1) for q in (-0.35, 0.05, 0.42)]; b.fill(smooth(T([(-0.95, -0.35), (-0.3, -0.05), (0.35, -0.1), (0.4, -0.42), (-0.2, -0.5), (-0.8, -0.75)]), 5), c, line)


def umbrella(b, x, y, r, c, d, turn=0.0, line=0.04, sad=0.5, face=True, n=5, grip=True):
    """An open umbrella with a mood: sad 0 = proud, 1 = the saddest."""
    a = math.radians(turn); T = lambda q: [(x + u * math.cos(a) - v * math.sin(a), y + u * math.sin(a) + v * math.cos(a)) for u, v in q]                                                                                                  # noqa: E731
    if grip:
        b.stroke(T([(0, 0), (0, -1.0 * r)]), line * 2.6, BLACK, 0.05); b.stroke(T([(0, 0), (0, -1.0 * r)]), line * 1.0, BONE, 0.05); b.stroke(T([(0, -0.98 * r), (0.02 * r, -1.2 * r), (0.16 * r, -1.26 * r), (0.27 * r, -1.1 * r)]), line * 2.6, BLACK, 0.05); b.stroke(T([(0, -0.98 * r), (0.02 * r, -1.2 * r), (0.16 * r, -1.26 * r), (0.27 * r, -1.1 * r)]), line * 1.0, BONE, 0.05)
    h = r * (0.95 - 0.35 * sad); t = np.linspace(math.pi, 0, 24); top = [(r * math.cos(q), h * math.sin(q)) for q in t]; low = []
    for i in range(n):
        x1 = r - 2 * r * i / n; x0 = r - 2 * r * (i + 1) / n; low += [(x1 + (x0 - x1) * q, 0.13 * r * math.sin(math.pi * q)) for q in (0.0, 0.25, 0.5, 0.75)]
    out = T(top + low); b.fill(out, c, line); keep = b.clip; b.clip = b.mask(out)
    for i in range(0, n, 2):
        x0, x1 = -r + 2 * r * i / n, -r + 2 * r * (i + 1) / n; b.fill(T([(x0, -0.1 * r), (x1, -0.1 * r), (x1 * 0.45, h * 0.86), (0, h), (x0 * 0.45, h * 0.86)]), d, line * 0.7)
    b.clip = keep; b.stroke(out + out[:1], line * 1.2, BLACK, 0.2); b.stroke(T([(0, h), (0, h * 1.18)]), line * 1.6, BLACK, 0.05)
    if face:
        for s in (-1, 1):
            ex, ey = T([(s * 0.26 * r, h * 0.42)])[0]; b.eye(ex, ey, 0.15 * r, iris=BLACK, look=(0, -0.8 * sad), lid=0.15 + 0.3 * sad, lidc=c, line=line * 0.7)
        m = T([(-0.17 * r, h * 0.13 - 0.03 * r), (0, h * 0.13 + (0.08 * sad - 0.05 * (1 - sad)) * r), (0.17 * r, h * 0.13 - 0.03 * r)]); b.stroke(smooth(m, 6, False), line * 1.1, BLACK, 0.1)
        for i in range(int(round(sad * 5))):
            q = T([((-0.27 if i % 2 else 0.27) * r, h * 0.20 - (0.12 + 0.20 * i) * r)])[0]; b.disc(*q, 0.05 * r, "#8fd6ff", line * 0.5, ry=0.08 * r)


def glove(b, x, y, r, c, turn=0.0, line=0.035, cuff=BONE, fingers=(1, 1, 1, 1)):
    a = math.radians(turn); T = lambda q: [(x + r * (u * math.cos(a) - v * math.sin(a)), y + r * (u * math.sin(a) + v * math.cos(a))) for u, v in q]                                                                                        # noqa: E731
    for i, f in enumerate(fingers):
        u = -0.45 + 0.30 * i; b.limb(T([(u * 0.8, 0.0), (u * 1.05, 0.55 + 0.35 * f), (u * 1.25, 0.62 + (0.62 if i in (1, 2) else 0.45) * f)]), [0.32 * r, 0.28 * r, 0.24 * r], c, line)
    b.limb(T([(0.35, -0.35), (0.72, -0.05), (0.92, 0.25)]), [0.34 * r, 0.30 * r, 0.24 * r], c, line); b.fill(smooth(T([(-0.62, -0.6), (0.5, -0.6), (0.62, 0.1), (0.5, 0.42), (-0.55, 0.42), (-0.68, 0.0)]), 5), c, 0); b.stroke(T([(-0.64, 0.25), (-0.68, -0.1), (-0.62, -0.6)]), line, BLACK, 0.1); b.fill(T([(-0.66, -0.95), (0.56, -0.95), (0.54, -0.58), (-0.64, -0.58)]), cuff, line)


def sock(b, x, y, r, c, d, turn=0.0, line=0.035, face=False, flip=1):
    a = math.radians(turn); T = lambda q: [(x + r * (u * flip * math.cos(a) - v * math.sin(a)), y + r * (u * flip * math.sin(a) + v * math.cos(a))) for u, v in q]                                                                           # noqa: E731
    o = smooth(T([(-0.30, 1.0), (0.30, 1.0), (0.30, -0.15), (0.85, -0.45), (0.80, -0.95), (0.0, -0.95), (-0.32, -0.45)]), 6); b.fill(o, c, line); keep = b.clip; b.clip = b.mask(o)
    [b.fill(T([(-0.5, q), (0.5, q), (0.5, q - 0.19), (-0.5, q - 0.19)]), d, line * 0.7) for q in (0.62, 0.22, -0.18)]; b.fill(T([(0.45, -0.2), (1.1, -0.5), (1.0, -1.1), (0.55, -1.1)]), d, line * 0.7); b.clip = keep; b.stroke(np.concatenate([o, o[:1]]), line, BLACK, 0.2); b.fill(T([(-0.36, 0.86), (0.36, 0.86), (0.36, 1.08), (-0.36, 1.08)]), BONE, line)
    if face:
        [b.disc(*T([(s * 0.14 - 0.02, 0.46)])[0], 0.13 * r, BONE, line * 0.8) for s in (-1, 1)]; [b.disc(*T([(s * 0.14 - 0.02, 0.46)])[0], 0.04 * r, BLACK, 0) for s in (-1, 1)]


def curtain_back(b, w, h, c, d, n=14):
    b.fill(R(-1, -1, w + 1, h + 1), c, 0); b.rays(w / 2, h * 0.45, n, 0.0, 9, d, 2, 0.5)


@pic("poster_brolly")
def _poster_brolly(b, w, h):
    """Hold it out: open. What flies at you bounces."""
    curtain_back(b, w, h, "#ffd24a", "#f7b52e"); [b.disc(0.22 + 0.10 * i % 0.3, y, 0.075, BLACK, 0) for i, y in enumerate((1.62, 1.28, 0.92))]; [b.stroke([(0.02, y), (0.16, y)], 0.045, BLACK, 0.1) for y in (1.62, 1.28, 0.92)]
    b.disc(0.60, 1.74, 0.07, BLACK, 0); b.stroke([(0.42, 1.92), (0.54, 1.80)], 0.045, BLACK, 0.1); umbrella(b, 0.92, 1.10, 0.62, HOT, PAPER, 90, 0.045, 0.0, True); hand(b, 1.34, 1.10, 0.16, -60, 1, cuff=SEA); hand(b, 1.70, 1.02, 0.16, 15, -1, cuff=SEA)
    b.fill([(1.05, 0.14), (1.05, 0.34), (0.62, 0.34), (0.62, 0.46), (0.34, 0.24), (0.62, 0.02), (0.62, 0.14)], BLACK, 0); b.fill([(1.0, 0.18), (1.0, 0.30), (0.58, 0.30), (0.58, 0.37), (0.41, 0.24), (0.58, 0.11), (0.58, 0.18)], PAPER, 0); frame(b, w, h, 0.06)


@pic("poster_axe")
def _poster_axe(b, w, h):
    """Both hands on the neck, down it goes, the floor rings."""
    curtain_back(b, w, h, "#ff5d8f", "#f23c78"); [b.stroke(oval(0.62, 0.32, q, q * 0.32, 0, 40, 0, 360), 0.05, BLACK, 0.2) for q in (0.34, 0.52)]; [b.stroke(oval(0.62, 0.32, q, q * 0.32, 0, 40, 0, 360), 0.022, "#ffe14a", 0) for q in (0.34, 0.52)]
    t = math.radians(52); d = np.array([math.cos(t), math.sin(t)]); n = np.array([-d[1], d[0]]); o = np.array([0.64, 0.42]); P = lambda u, v: o + d * u + n * v                                                                             # noqa: E731
    b.fill([P(0.36, 0.05), P(1.36, 0.045), P(1.36, -0.045), P(0.36, -0.05)], "#c98a4a", 0.035); b.fill([P(1.34, 0.06), P(1.60, 0.10), P(1.64, -0.04), P(1.34, -0.06)], BLACK, 0.03)
    b.fill(smooth([P(-0.10, 0.0), P(-0.04, 0.24), P(0.16, 0.26), P(0.26, 0.15), P(0.42, 0.24), P(0.40, 0.06), P(0.38, -0.08), P(0.50, -0.26), P(0.26, -0.17), P(0.12, -0.27), P(-0.06, -0.22)], 6), "#ffe14a", 0.045); b.eye(*P(0.10, 0.0), 0.085, iris=HOT, line=0.025)
    hand(b, *P(0.98, 0), 0.17, -38, 1, cuff=NAVY); hand(b, *P(1.24, 0), 0.17, -38, 1, cuff=NAVY); b.stroke(smooth([(0.30, 1.78), (0.16, 1.40), (0.28, 1.02)], 8, False), [0.02, 0.10], BLACK, 0.1); b.fill([(0.12, 1.06), (0.44, 1.08), (0.38, 0.76)], BLACK, 0); [b.stroke([(0.62 + 0.5 * math.cos(a), 0.34 + 0.24 * math.sin(a)), (0.62 + 0.62 * math.cos(a), 0.34 + 0.34 * math.sin(a))], 0.04, BLACK, 0.1) for a in (0.2, -0.3, 2.9, 3.5)]; frame(b, w, h, 0.06)


@pic("poster_shirtgun")
def _poster_shirtgun(b, w, h):
    """One hand on the grip, the other pumps, a shirt flies and wraps up a foe."""
    curtain_back(b, w, h, "#56d6c4", "#35bfae"); t = math.radians(18); d = np.array([math.cos(t), math.sin(t)]); n = np.array([-d[1], d[0]]); o = np.array([0.22, 0.62]); P = lambda u, v: o + d * u + n * v                                   # noqa: E731
    b.fill([P(0, -0.16), P(0.86, -0.16), P(0.86, 0.16), P(0, 0.16)], MUSTARD, 0.045); b.fill([P(0.84, -0.21), P(1.0, -0.21), P(1.0, 0.21), P(0.84, 0.21)], RUST, 0.045); b.fill([P(0.10, 0.16), P(0.52, 0.16), P(0.46, 0.34), P(0.16, 0.34)], HOT, 0.04); b.stroke([P(0.12, 0.02), P(0.7, 0.02)], 0.03, PAPER, 0.1); hand(b, *P(0.14, -0.26), 0.16, 10, 1, cuff=NAVY); hand(b, *P(0.60, -0.24), 0.16, 12, -1, cuff=NAVY)
    b.stroke([P(0.42, -0.62), P(0.82, -0.62)], 0.04, BLACK, 0.1); [b.fill([P(q, -0.62), P(q - s * 0.10, -0.55), P(q - s * 0.10, -0.69)], BLACK, 0) for q, s in ((0.36, -1), (0.88, 1))]
    c = np.array([1.52, 1.42]); b.fill([c + q for q in ((-0.16, 0.30), (-0.38, 0.18), (-0.30, 0.0), (-0.19, 0.06), (-0.22, -0.30), (0.20, -0.32), (0.19, 0.04), (0.32, -0.04), (0.38, 0.14), (0.15, 0.30), (0.0, 0.22))], PAPER, 0.045); heart(b, 1.51, 1.38, 0.13, HOT, 0.03); [b.stroke([P(1.04 + 0.0, v), P(1.26, v * 1.2)], [0.05, 0.015], BLACK, 0.1) for v in (-0.13, 0.0, 0.13)]; frame(b, w, h, 0.06)


@pic("umbrellas")
def _umbrellas(b, w, h):
    """The lost umbrellas of this house, sorted by sadness. A mural, 4 x 2."""
    b.fill(R(-1, -1, w + 1, h + 1), "#f0b93a", 0); b.dots(lambda x, y: np.clip(x / w * 1.0 - 0.25, 0, 0.75), "#c27a24", 0.075); b.fill(R(-1, -1, w + 1, 0.30), "#3f2f52", 0.05); q = (0.0, 0.25, 0.5, 0.75, 1.0); c = ((HOT, PAPER), (SEA, "#ffe08a"), (RUST, "#ffb23a"), ("#6f58c9", "#c3b3ff"), ("#3b5fa8", "#8fb4e8"))
    for i, s in enumerate(q):
        x = 0.46 + 0.77 * i; r = 0.40 - 0.035 * i; umbrella(b, x, 1.10 - 0.10 * s - 0.0, r, *c[i], (-3, 4, -5, 8, -22)[i], 0.035, s)
    b.disc(3.52, 0.22, 0.30, "#8fd6ff", 0.035, ry=0.07); [b.stroke([(3.2 + 0.16 * i, 1.95), (3.14 + 0.16 * i, 1.72)], 0.03, "#8fd6ff", 0.1) for i in range(5)]; frame(b, w, h, 0.05)


@pic("gloves")
def _gloves(b, w, h):
    """A wall of single gloves; each one waves at the other it lost."""
    b.fill(R(-1, -1, w + 1, h + 1), "#5d7a34", 0); b.dots(lambda x, y: np.clip(1.1 - y / h * 1.3, 0, 0.8), "#36501f", 0.08); r = np.random.default_rng(4); cols = (HOT, MUSTARD, SEA, RUST, "#7a5bd0", "#f2efe2", "#e3542f", "#4a8fe0", "#ffb9d2", "#b8d94a")
    for j in range(2):
        b.stroke([(0, 1.86 - 0.95 * j), (w * 0.5, 1.80 - 0.95 * j), (w, 1.86 - 0.95 * j)], 0.03, BLACK, 0.1)
        for i in range(7):
            x = 0.32 + 0.56 * i + (0.05 if j else 0); y = 1.36 - 0.93 * j; f = [(1, 1, 1, 1), (0.1, 1, 0.1, 1), (0.1, 1, 1, 0.1), (1, 1, 1, 1)][int(r.integers(0, 4))]; glove(b, x, y, 0.215, cols[(i * 3 + j * 5) % 10], r.uniform(-16, 16), 0.026, cols[(i * 7 + j + 1) % 10], f); b.fill(R(x - 0.05, y - 0.36, x + 0.05, y - 0.14), BONE, 0.018)
    frame(b, w, h, 0.05)


@pic("shrine")
def _shrine(b, w, h):
    """The saint of odd socks, with rays."""
    curtain_back(b, w, h, "#7a2f9a", "#99429f", 16); b.disc(1.0, 1.12, 0.66, "#ffcf3a", 0.05); b.disc(1.0, 1.12, 0.55, "#ffe9a0", 0.03); sock(b, 0.94, 1.10, 0.48, HOT, PAPER, 0, 0.045, True); [sock(b, x, 0.36, 0.20, c, d, t, 0.03, False, f) for x, c, d, t, f in ((0.30, SEA, "#ffe08a", 12, 1), (0.72, MUSTARD, RUST, -8, 1), (1.28, "#4a8fe0", PAPER, 8, -1), (1.70, RUST, "#ffb23a", -12, -1))]
    [b.disc(x, 1.66, 0.05, HOT, 0.02) for x in (0.18, 1.82)]; frame(b, w, h, 0.06)


@pic("mama")
def _mama(b, w, h):
    """Somebody drew what lives at the end of the corridor: a van with claws and four eyes on stalks."""
    b.fill(R(-1, -1, w + 1, h + 1), "#ef4a86", 0); b.dots(lambda x, y: np.clip(1.2 - y / h * 1.5, 0, 0.8), "#a81f5c", 0.08); b.fill(smooth(np.repeat(np.array(R(0.42, 0.52, 1.58, 1.12)), 1, 0), 2), "#f3b43c", 0.06); b.fill(R(0.52, 0.80, 0.90, 1.04), NAVY, 0.035); b.fill(R(1.02, 0.80, 1.44, 1.04), NAVY, 0.035); [b.disc(x, 0.52, 0.15, BLACK, 0) for x in (0.70, 1.30)]; [b.disc(x, 0.52, 0.06, BONE, 0) for x in (0.70, 1.30)]
    for i, (x, y) in enumerate(((0.62, 1.62), (0.88, 1.76), (1.14, 1.76), (1.40, 1.62))):
        b.stroke([(0.8 + 0.13 * i, 1.10), (x, y)], 0.055, BLACK, 0.1); b.eye(x, y, 0.12, iris=("#ffe14a", "#b8f04a")[i % 2], look=(0, -0.5), lid=0.2, lidc="#6b3f86", line=0.03)
    for s in (-1, 1):
        b.limb([(1 + s * 0.55, 0.75), (1 + s * 0.80, 0.95), (1 + s * 0.74, 1.22)], [0.13, 0.12, 0.10], "#6b3f86", 0.04); c = 1 + s * 0.74; b.fill([(c - 0.17, 1.20), (c - 0.20, 1.50), (c - 0.02, 1.36), (c + 0.14, 1.54), (c + 0.17, 1.22)], "#6b3f86", 0.045)
    [b.limb([(x, 0.42), (x + s * 0.10, 0.22), (x + s * 0.18, 0.12)], [0.09, 0.08, 0.05], "#6b3f86", 0.03) for x, s in ((0.50, -1), (0.92, -1), (1.10, 1), (1.52, 1))]; frame(b, w, h, 0.05)


@pic("shelfstuff")
def _shelfstuff(b, w, h, q=0):
    """Two boards of a lost property shelf, 2 x 1."""
    r = np.random.default_rng(80 + q); b.fill(R(-1, -1, w + 1, h + 1), "#33263f", 0); cols = [HOT, MUSTARD, SEA, RUST, "#7a5bd0", "#e8dcc0", CARD, MOSS]
    for y0 in (0.06, 0.55):
        x = 0.08
        while x < w - 0.2:
            k = int(r.integers(0, 6)); c = cols[int(r.integers(0, 8))]; v = r.uniform(0.18, 0.30); u = r.uniform(0.26, 0.38); u = min(u, w - 0.06 - x)
            if k <= 1:
                b.fill(R(x, y0, x + u, y0 + v), c, 0.026); b.stroke([(x, y0 + v * 0.6), (x + u, y0 + v * 0.6)], 0.018, BLACK, 0)
            elif k == 2:
                b.disc(x + u / 2, y0 + 0.15, 0.14, c, 0.026); b.eye(x + u / 2, y0 + 0.17, 0.06, line=0.016)
            elif k == 3:
                b.fill(smooth([(x, y0), (x + u, y0), (x + u * 0.85, y0 + v), (x + u * 0.5, y0 + v * 1.15), (x + u * 0.1, y0 + v * 0.9)], 5), c, 0.026)
            elif k == 4:
                b.fill(R(x + u * 0.25, y0, x + u * 0.75, y0 + 0.32), c, 0.026); b.fill(R(x + u * 0.35, y0 + 0.30, x + u * 0.65, y0 + 0.37), BONE, 0.02)
            else:
                b.disc(x + u / 2, y0 + 0.05, u / 2, c, 0.024, ry=0.05); b.fill(smooth([(x + u * 0.22, y0 + 0.06), (x + u * 0.78, y0 + 0.06), (x + u * 0.7, y0 + 0.24), (x + u * 0.3, y0 + 0.24)], 4), c, 0.024)
            x += u + 0.02
        b.fill(R(-1, y0 - 0.075, w + 1, y0), "#c9854a", 0.022)
    b.dots(lambda x, y: 0.35 * ((y % 0.49) > 0.36), BLACK, 0.05)


@pic("suitcase")
def _suitcase(b, w, h, q):
    c, d, s = ((RUST, "#7c2a18", MUSTARD), (SEA, "#0f6a66", HOT), (MUSTARD, "#a8690f", RUST), ("#5b4a9e", "#33245f", "#ffb23a"), ("#8a5a34", "#543218", SEA))[q % 5]; b.fill(R(-1, -1, 2, 2), c, 0); b.dots(lambda x, y: np.clip((x + 1 - y - 0.9) / 1.0, 0, 0.8), d, 0.07); [b.fill(R(x - 0.055, -1, x + 0.055, 2), d, 0.03) for x in (0.24, 0.76)]; b.stroke([(0, 0.62), (1, 0.62)], 0.04, BLACK, 0)
    [b.fill(R(x - 0.065, 0.54, x + 0.065, 0.70), "#ffe08a", 0.026) for x in (0.24, 0.76)]
    if q % 5 == 0:
        b.eye(0.5, 0.32, 0.12, iris=SEA, lid=0.3, lidc=c, line=0.03)
    elif q % 5 == 1:
        heart(b, 0.5, 0.33, 0.13, s, 0.03)
    elif q % 5 == 2:
        b.disc(0.5, 0.32, 0.13, s, 0.03); b.disc(0.5, 0.32, 0.05, BONE, 0.02)
    elif q % 5 == 3:
        b.fill([(0.5, 0.48), (0.55, 0.36), (0.66, 0.34), (0.57, 0.27), (0.60, 0.15), (0.5, 0.22), (0.40, 0.15), (0.43, 0.27), (0.34, 0.34), (0.45, 0.36)], s, 0.028)
    else:
        b.fill([(0.38, 0.20), (0.62, 0.20), (0.62, 0.42), (0.38, 0.42)], BONE, 0.028); smile(b, 0.5, 0.33, 0.07, 0.025)
    frame(b, w, h, 0.05)


@pic("tourcase")
def _tourcase(b, w, h, q):
    """The flight case of a band nobody remembers, 2 x 1."""
    c, d, e = ((NAVY, "#0c0a1c", HOT), ("#7a2436", "#4a1020", MUSTARD), ("#2f5a3a", "#173a22", "#ffb9d2"))[q % 3]; b.fill(R(-1, -1, w + 1, h + 1), c, 0); b.dots(lambda x, y: np.clip((x / w + 1 - y - 0.9) / 1.0, 0, 0.8), d, 0.075)
    for q_ in (R(0, 0, w, 0.10), R(0, 0.90, w, 1.0), R(0, 0, 0.10, 1), R(w - 0.10, 0, w, 1), R(0, 0.58, w, 0.66)):
        b.fill(q_, "#c9cdd6", 0.022)
    for x, y in ((0.06, 0.06), (w - 0.06, 0.06), (0.06, 0.94), (w - 0.06, 0.94)):
        b.disc(x, y, 0.13, "#e9edf5", 0.03)
    [b.fill(R(x - 0.09, 0.53, x + 0.09, 0.71), "#e9edf5", 0.026) for x in (0.5, 1.5)]
    if q % 3 == 0:                                                           # a bat with headphones
        b.fill([(0.55, 0.30), (0.72, 0.46), (0.84, 0.36), (0.93, 0.48), (1.07, 0.48), (1.16, 0.36), (1.28, 0.46), (1.45, 0.30), (1.22, 0.27), (1.0, 0.14), (0.78, 0.27)], e, 0.03); [b.disc(1 + s * 0.06, 0.36, 0.03, BONE, 0.012) for s in (-1, 1)]
    elif q % 3 == 1:                                                         # three teeth and a crown
        b.fill([(0.68, 0.18), (1.32, 0.18), (1.40, 0.48), (1.18, 0.34), (1.0, 0.50), (0.82, 0.34), (0.60, 0.48)], e, 0.032); [b.disc(x, 0.26, 0.03, BLACK, 0) for x in (0.86, 1.0, 1.14)]
    else:                                                                    # a crying onion
        b.fill(smooth([(1.0, 0.52), (1.06, 0.40), (1.22, 0.30), (1.14, 0.15), (0.86, 0.15), (0.78, 0.30), (0.94, 0.40)], 5), e, 0.03); [b.eye(1 + s * 0.08, 0.28, 0.045, iris=BLACK, line=0.014) for s in (-1, 1)]
    frame(b, w, h, 0.04)


@pic("box")
def _box(b, w, h, q):
    c, d = ((CARD, "#a86a2c"), ("#c98a5a", "#8f5530"), ("#e2b878", "#b9843f"))[q % 3]; b.fill(R(-1, -1, 2, 2), c, 0); b.dots(lambda x, y: np.clip((x + 1 - y - 0.95) / 1.0, 0, 0.8), d, 0.07)
    if q % 3 == 0:
        b.fill(R(0.42, -1, 0.58, 2), "#ecc98e", 0.024); b.fill([(0.22, 0.50), (0.35, 0.34), (0.27, 0.34), (0.27, 0.14), (0.17, 0.14), (0.17, 0.34), (0.09, 0.34)], BLACK, 0)
    elif q % 3 == 1:
        b.fill(R(-1, 0.62, 2, 0.78), "#ecc98e", 0.024); b.fill(R(0.52, 0.20, 0.86, 0.42), BLACK, 0); [b.disc(x, 0.31, 0.055, BONE, 0) for x in (0.61, 0.77)]; [b.disc(x, 0.31, 0.022, BLACK, 0) for x in (0.62, 0.78)]
    else:
        b.fill(R(0.42, -1, 0.58, 2), "#c98a5a", 0.024); b.fill(R(0.62, 0.56, 0.90, 0.82), PAPER, 0.022); [b.stroke([(0.67, y), (0.85, y)], 0.018, BLACK, 0.1) for y in (0.63, 0.69, 0.75)]; b.stroke([(0.10, 0.12), (0.20, 0.20), (0.30, 0.12)], 0.03, BLACK, 0.1)
    frame(b, w, h, 0.045)


@pic("radio")
def _radio(b, w, h):
    """A walkie-talkie that has seen things."""
    b.fill(R(-1, -1, 2, 2), "#3a3550", 0); b.fill(R(0.14, 0.46, 0.86, 0.90), "#ffb23a", 0.035); [b.stroke([(0.22, y), (0.78, y)], 0.035, BLACK, 0) for y in (0.56, 0.66, 0.76)]; b.disc(0.30, 0.24, 0.10, HOT, 0.03); b.disc(0.62, 0.24, 0.13, BONE, 0.03); b.stroke([(0.62, 0.24), (0.70, 0.32)], 0.035, BLACK, 0); frame(b, w, h, 0.05)


@pic("fan")
def _fan(b, w, h):
    """A big slow fan behind a guard."""
    b.fill(R(-1, -1, 2, 2), "#8d8577", 0); b.disc(0.5, 0.5, 0.43, "#17121f", 0.04)
    for i in range(5):
        a = i * 2 * math.pi / 5; b.fill([(0.5 + r * math.cos(a + t), 0.5 + r * math.sin(a + t)) for r, t in ((0.06, 0), (0.36, -0.10), (0.39, 0.34), (0.22, 0.42))], "#b9ae98", 0.022)
    b.disc(0.5, 0.5, 0.09, RUST, 0.03); [b.stroke(oval(0.5, 0.5, q, None, 0, 40, 0, 360), 0.018, BLACK, 0) for q in (0.22, 0.34)]; [b.disc(x, y, 0.035, BONE, 0.016) for x in (0.09, 0.91) for y in (0.09, 0.91)]; frame(b, w, h, 0.04)


@pic("grille")
def _grille(b, w, h):
    """A vent: slats with dark between them."""
    b.fill(R(-1, -1, w + 1, h + 1), "#120d18", 0)
    for i in range(5):
        y = 0.13 + 0.17 * i; b.fill([(0.08, y), (0.92, y), (0.92, y + 0.075), (0.08, y + 0.075)], "#b9b09b", 0.018)
    [b.fill(q, "#cfc6b0", 0.024) for q in (R(-0.1, -0.1, 0.09, 1.1), R(0.91, -0.1, 1.1, 1.1), R(-0.1, -0.1, 1.1, 0.09), R(-0.1, 0.91, 1.1, 1.1))]; [b.disc(x, y, 0.025, BLACK, 0) for x in (0.045, 0.955) for y in (0.045, 0.955)]


@pic("canopy")
def _canopy(b, w, h, q):
    """The top of an open umbrella: eight fields."""
    c, d = ((HOT, PAPER), (SEA, "#ffe08a"), (RUST, MUSTARD))[q % 3]; b.fill(R(-1, -1, 2, 2), c, 0)
    for i in range(8):
        a0, a1 = i * math.pi / 4, (i + 1) * math.pi / 4
        if i % 2:
            b.fill([(0.5, 0.5), (0.5 + 0.8 * math.cos(a0), 0.5 + 0.8 * math.sin(a0)), (0.5 + 0.8 * math.cos(a1), 0.5 + 0.8 * math.sin(a1))], d, 0)
        b.stroke([(0.5, 0.5), (0.5 + 0.8 * math.cos(a0), 0.5 + 0.8 * math.sin(a0))], 0.028, BLACK, 0.1)
    b.disc(0.5, 0.5, 0.05, BLACK, 0); b.stroke(oval(0.5, 0.5, 0.48, None, 0, 60, 0, 360), 0.05, BLACK, 0.1)


@pic("desk")
def _desk(b, w, h):
    """The control desk of the sorting hall, 2 x 1: levers, lamps, two gauges that frown."""
    b.fill(R(-1, -1, w + 1, h + 1), "#5f7a6a", 0); b.dots(lambda x, y: np.clip((x / w + 1 - y - 0.9) / 1.0, 0, 0.8), "#34493d", 0.075); [b.disc(x, 0.68, 0.20, BONE, 0.035) for x in (0.34, 0.86)]; [b.stroke([(x, 0.68), (x + s * 0.12, 0.76)], 0.03, BLACK, 0) for x, s in ((0.34, 1), (0.86, -1))]; [b.stroke([(x - 0.12, 0.80 + s * 0.03), (x + 0.12, 0.80 - s * 0.03)], 0.035, BLACK, 0.1) for x, s in ((0.34, -1), (0.86, 1))]
    b.teeth([(0.92, 0.36), (0.28, 0.36)], 6, 0.10, BONE, 1, 0.02, False); [b.disc(1.22 + 0.17 * i, 0.80, 0.055, c, 0.022) for i, c in enumerate((HOT, "#ffe14a", "#8ef04a", HOT))]; [(b.fill(R(1.20 + 0.20 * i, 0.14, 1.27 + 0.20 * i, 0.60), BLACK, 0), b.disc(1.235 + 0.20 * i, 0.22 + 0.10 * ((i * 2) % 4), 0.065, (MUSTARD, RUST, BONE, SEA)[i], 0.024)) for i in range(4)]; frame(b, w, h, 0.045)


@pic("bill")
def _bill(b, w, h, q):
    """A torn tour poster: a face, no word."""
    c, d = ((HOT, "#ffd24a"), ("#35bfae", PAPER), ("#ffb23a", RUST), ("#7a5bd0", "#ffb9d2"))[q % 4]; curtain_back(b, w, h, c, d, 12)
    if q % 4 == 0:
        b.fill(smooth([(0.5, 0.82), (0.76, 0.66), (0.74, 0.30), (0.5, 0.16), (0.26, 0.30), (0.24, 0.66)], 5), BONE, 0.035); [b.eye(0.5 + s * 0.12, 0.54, 0.075, iris=SEA, line=0.02) for s in (-1, 1)]; b.fill(oval(0.5, 0.32, 0.12, 0.07), BLACK, 0.02); b.fill([(0.42, 0.33), (0.58, 0.33), (0.55, 0.27), (0.45, 0.27)], HOT, 0); [b.stroke([(0.26 + 0.12 * i, 0.72), (0.22 + 0.14 * i, 0.92)], [0.06, 0.02], BLACK, 0.1) for i in range(5)]
    elif q % 4 == 1:
        sock(b, 0.46, 0.52, 0.34, RUST, "#ffe08a", 0, 0.035, True)
    elif q % 4 == 2:
        umbrella(b, 0.5, 0.52, 0.32, "#7a5bd0", "#ffb9d2", 8, 0.03, 0.3)
    else:
        glove(b, 0.48, 0.48, 0.30, "#ffe14a", 6, 0.03, HOT, (1, 0.1, 0.1, 1))
    b.fill([(0.80, -0.1), (1.1, -0.1), (1.1, 0.20), (0.92, 0.12)], BLACK, 0); b.stroke([(0.80, 0.0), (0.92, 0.12), (1.0, 0.2)], 0.02, PAPER, 0.3); frame(b, w, h, 0.04)


@pic("tag")
def _tag(b, w, h):
    """A paper label on a string: a number nobody can read."""
    b.fill([(0.2, 0.1), (0.8, 0.1), (0.8, 0.7), (0.62, 0.92), (0.38, 0.92), (0.2, 0.7)], PAPER, 0.045); b.disc(0.5, 0.78, 0.06, BLACK, 0); [b.stroke([(0.30, y), (0.70, y + 0.02)], 0.035, BLACK, 0.3) for y in (0.26, 0.40, 0.54)]


# ---- cutouts (graffiti and things on walls)
@pic("g_crown")
def _g_crown(b, w, h):
    """Hot pink: a crown on a loudspeaker, 2 x 2."""
    b.disc(1.0, 0.72, 0.56, HOT, 0.07); b.disc(1.0, 0.72, 0.36, BLACK, 0); b.disc(1.0, 0.72, 0.27, HOT, 0); b.disc(1.0, 0.72, 0.12, BLACK, 0); b.fill([(0.42, 1.30), (0.34, 1.78), (0.68, 1.52), (1.0, 1.90), (1.32, 1.52), (1.66, 1.78), (1.58, 1.30)], HOT, 0.07); [b.stroke([(x, 0.20), (x, y)], [0.10, 0.05], HOT, 0.2) for x, y in ((0.72, 0.02), (1.30, 0.05))]


@pic("g_eyes")
def _g_eyes(b, w, h):
    """Two eyes that look at the way out, 2 x 1."""
    for x in (0.58, 1.42):
        b.fill(smooth([(x - 0.44, 0.45), (x, 0.88), (x + 0.44, 0.52), (x, 0.16)], 6), HOT, 0.06); b.disc(x + 0.12, 0.52, 0.17, BLACK, 0); b.disc(x + 0.18, 0.58, 0.05, HOT, 0)


@pic("g_mouth")
def _g_mouth(b, w, h):
    """A singing mouth with a tongue, 2 x 2."""
    o = smooth([(0.14, 1.12), (0.55, 1.62), (1.0, 1.44), (1.45, 1.62), (1.86, 1.12), (1.62, 0.46), (1.0, 0.18), (0.38, 0.46)], 8); b.fill(o, HOT, 0.07); i = smooth([(0.40, 1.08), (1.0, 1.20), (1.60, 1.08), (1.40, 0.62), (1.0, 0.44), (0.60, 0.62)], 8); b.fill(i, BLACK, 0.03); b.teeth([(1.50, 1.12), (1.0, 1.20), (0.50, 1.12)], 6, 0.17, HOT, 1, 0.0, False); b.disc(1.0, 0.62, 0.27, HOT, 0, ry=0.13)


@pic("g_bolt")
def _g_bolt(b, w, h):
    b.fill([(0.62, 1.94), (0.14, 0.94), (0.46, 0.98), (0.28, 0.08), (0.88, 1.18), (0.54, 1.14), (0.88, 1.88)], HOT, 0.07)


@pic("g_arrow")
def _g_arrow(b, w, h):
    """This way, 2 x 1 (points right)."""
    b.fill([(0.06, 0.36), (0.5, 0.40), (1.1, 0.34), (1.08, 0.08), (1.92, 0.52), (1.14, 0.94), (1.12, 0.68), (0.5, 0.70), (0.10, 0.66)], HOT, 0.06); [b.disc(x, 0.52, 0.055, BLACK, 0) for x in (1.28, 1.48)]


@pic("g_hand")
def _g_hand(b, w, h):
    glove(b, 0.46, 0.44, 0.40, HOT, 4, 0.05, HOT, (1, 0.1, 0.1, 1))


@pic("g_note")
def _g_note(b, w, h):
    b.disc(0.30, 0.22, 0.17, HOT, 0.045, ry=0.13, turn=20); b.disc(0.76, 0.32, 0.17, HOT, 0.045, ry=0.13, turn=20); b.fill([(0.40, 0.25), (0.46, 0.25), (0.46, 0.78), (0.86, 0.88), (0.86, 0.36), (0.92, 0.36), (0.92, 0.97), (0.40, 0.88)], HOT, 0.03)


@pic("c_glove")
def _c_glove(b, w, h, q):
    glove(b, 0.46, 0.42, 0.37, (MUSTARD, SEA, RUST, "#7a5bd0")[q % 4], (-8, 6, 12, -4)[q % 4], 0.045, (HOT, PAPER, MOSS, MUSTARD)[q % 4], ((1, 1, 1, 1), (1, 1, 1, 0.1), (1, 1, 1, 0.2), (0.1, 1, 1, 0.1))[q % 4])


@pic("c_sock")
def _c_sock(b, w, h, q):
    c = ((HOT, PAPER), (SEA, "#ffe08a"), (MUSTARD, RUST), ("#7a5bd0", "#ffb9d2"))[q % 4]; sock(b, 0.40 if q % 2 == 0 else 0.60, 0.50, 0.44, *c, 0, 0.045, q == 0, 1 if q % 2 == 0 else -1)


@pic("c_eyes")
def _c_eyes(b, w, h):
    """Somebody in the dark, 1 x 1."""
    [b.eye(0.28 + 0.44 * i, 0.5, 0.19, iris="#ffe14a", look=(0.2, 0), lid=0.2, lidc=BLACK, line=0.03) for i in range(2)]


@pic("c_cobweb")
def _c_cobweb(b, w, h):
    for i in range(5):
        a = math.radians(-90 + 22.5 * i); b.stroke([(0.02, 0.98), (0.02 + 0.95 * math.cos(a), 0.98 + 0.95 * math.sin(a))], 0.035, BONE, 0.1)
    for q in (0.30, 0.55, 0.82):
        p = [(0.02 + q * (1 - 0.12 * (i % 2)) * math.cos(math.radians(-90 + 11.25 * i)), 0.98 + q * (1 - 0.12 * (i % 2)) * math.sin(math.radians(-90 + 11.25 * i))) for i in range(9)]; b.stroke(p, 0.03, BONE, 0.1)


@pic("c_puddle")
def _c_puddle(b, w, h):
    """Water on the floor, 2 x 2."""
    b.fill(smooth([(0.2, 0.9), (0.45, 1.6), (1.0, 1.5), (1.5, 1.8), (1.86, 1.2), (1.5, 0.7), (1.6, 0.3), (0.9, 0.35), (0.5, 0.2)], 8), "#3d4a63", 0.04, shade=("#25304a", -70, 0.6, 0.08)); b.stroke([(0.55, 1.20), (0.75, 1.32), (1.0, 1.30)], 0.05, "#a9c4e8", 0.2); b.stroke([(1.2, 0.62), (1.4, 0.58)], 0.04, "#a9c4e8", 0.2)


@pic("c_stripes")
def _c_stripes(b, w, h):
    """Warning stripes that chipped off here and there, 2 x 1."""
    for i in range(6):
        x = -0.1 + 0.36 * i; b.fill([(x, 0.12), (x + 0.18, 0.12), (x + 0.42, 0.88), (x + 0.24, 0.88)], "#ffcf2e", 0.03)


@pic("c_oil")
def _c_oil(b, w, h):
    b.fill(smooth([(0.15, 0.5), (0.3, 0.82), (0.62, 0.75), (0.88, 0.6), (0.8, 0.28), (0.5, 0.2), (0.3, 0.3)], 6), "#1a1522", 0); [b.disc(x, y, r, "#1a1522", 0) for x, y, r in ((0.12, 0.2, 0.05), (0.92, 0.86, 0.04), (0.72, 0.08, 0.03))]


PROPS = {"umbrellas": (0, 0, 4, 2), "gloves": (4, 0, 4, 2), "shrine": (0, 2, 2, 2), "poster_brolly": (2, 2, 2, 2), "poster_axe": (4, 2, 2, 2), "poster_shirtgun": (6, 2, 2, 2), "mama": (0, 4, 2, 2), "amp4": (2, 4, 2, 2), "shelfstuff:0": (4, 4, 2, 1), "shelfstuff:1": (4, 5, 2, 1), "tourcase:0": (6, 4, 2, 1), "tourcase:1": (6, 5, 2, 1),
         "tourcase:2": (0, 6, 2, 1), "desk": (0, 7, 2, 1), **{"suitcase:%d" % i: (2 + i, 6, 1, 1) for i in range(5)}, "radio": (7, 6, 1, 1), **{"box:%d" % i: (2 + i, 7, 1, 1) for i in range(3)}, "fan": (5, 7, 1, 1), "grille": (6, 7, 1, 1), "kick": (7, 7, 1, 1)}
MORE = {"bill:0": (0, 0, 1, 1), "bill:1": (1, 0, 1, 1), "bill:2": (2, 0, 1, 1), "bill:3": (3, 0, 1, 1), "canopy:0": (4, 0, 1, 1), "canopy:1": (5, 0, 1, 1), "canopy:2": (6, 0, 1, 1), "washer": (7, 0, 1, 1), "amphead": (0, 1, 2, 1), "clock": (2, 1, 1, 1), "gauges": (3, 1, 1, 1), "rug": (4, 1, 2, 2), "tv": (6, 1, 1, 1), "record": (7, 1, 1, 1), "locker": (0, 2, 1, 2), "door2": (1, 2, 1, 2),
        "steeldoor": (2, 2, 1, 2), "pianokeys": (4, 3, 2, 1), "phone": (3, 2, 1, 1), "drawer:0": (3, 3, 1, 1), "case:0": (6, 2, 1, 1), "case:1": (7, 2, 1, 1), "case:2": (6, 3, 1, 1), "hazard": (7, 3, 1, 1), "rows": 4}
DECALS = {"g_crown": (0, 0, 2, 2), "g_mouth": (2, 0, 2, 2), "c_puddle": (4, 0, 2, 2), "g_bolt": (6, 0, 1, 2), "g_hand": (7, 0, 1, 1), "g_note": (7, 1, 1, 1), "g_eyes": (0, 2, 2, 1), "g_arrow": (2, 2, 2, 1), "c_stripes": (4, 2, 2, 1), "c_eyes": (6, 2, 1, 1), "c_cobweb": (7, 2, 1, 1), **{"c_glove:%d" % i: (i, 3, 1, 1) for i in range(4)}, **{"c_sock:%d" % i: (4 + i, 3, 1, 1) for i in range(4)}, "c_oil": (0, 4, 1, 1), "tag": (1, 4, 1, 1), "splat:0": (2, 4, 1, 1), "splat:3": (3, 4, 1, 1), "arrow": (4, 4, 1, 1), "skull": (5, 4, 1, 1), "boots": (6, 4, 1, 1), "cards": (7, 4, 1, 1), "drips:0": (0, 5, 2, 2), "shards": (2, 5, 2, 2), "rows": 8}


def out(a, al=None):
    return dict(albedo=a, height=np.full(a.shape[:2], 0.5), rough=np.full(a.shape[:2], 0.85), metal=np.zeros(a.shape[:2]), ao=np.ones(a.shape[:2]), alpha=np.ones(a.shape[:2]) if al is None else al)


def rev(*fs):
    return hashlib.sha1("".join(inspect.getsource(f) for f in fs).encode()).hexdigest()[:10]


def materials(k, surfaces=None, props=None, decals=None, size=2048, extra=None):
    """Everything a floor needs. surfaces: names from SURFACES; props, decals: layouts of the picture sheets; extra: more surfaces name -> (painter, meters, pixels)."""
    base = rev(ink, st) ; all_ = dict(SURFACES, **(extra or {}))
    for n in surfaces or list(SURFACES):
        f, m, px = all_[n]; tg.GENERATORS["pit_" + n] = lambda size=px, seed=0, f=f, **_: out(f(size).array(0.0)); k.material(n, "pit_" + n, m, px, dict(rev=rev(f, Tile, quad) + base))
    tg.GENERATORS["pit_skin"] = lambda size=1024, seed=0, **_: out(k.frames.skin.paint()); k.material("trim", "pit_skin", 1.0, 1024, dict(rev=base)); k.material("cloth", "pit_skin", 1.0, 1024, dict(rev=base), cull="off", transparency="cutout", alpha_cutoff=0.5)
    src = rev(ink, pics) + rev(sys.modules[__name__]); k.cells_ = {}
    for key, lay, px, kw in (("props", props or PROPS, size, {}), ("props2", MORE, 1024, {}), ("decal", decals or DECALS, 1024, dict(transparency="cutout", alpha_cutoff=0.5))):
        q = "pit_" + key; f = pics.cutouts if key == "decal" else pics.sheet; tg.GENERATORS[q] = lambda size=px, seed=0, f=f, lay=lay, **_: out(*f(lay, size)); k.material(key, q, 1.0, px, dict(rev=src, layout={a: list(c) if isinstance(c, tuple) else c for a, c in lay.items()}), **kw); c = pics.cells(lay, px)
        if key == "decal":
            k.decals = c
        else:
            k.cells_.update(c); k.sheet_of.update({n: key for n in c})
    k.material("glow", None, unshaded=True, cull="off", transparency="cutout", alpha_cutoff=0.5); k.material("beam", None, unshaded=True, cull="off", transparency="blend"); k.material("dark", None, unshaded=True, tint=(0.05, 0.035, 0.07, 1))
