#!/usr/bin/env python3
"""THE HULL, second coat: the pictures. OVERSPRAY (what lay on the concrete while the ship was sprayed left its bare outline), TIDE (the sea
painted back on the dock walls), LEAF (the vault: worn gold leaf over red lead lacquer). All drawn here, no outside pictures, no letters.

  python3 coat_hull_art.py <folder>   writes the sheets as pictures to look at"""
import math
import os
import sys

import numpy as np
from PIL import Image, ImageFilter

import coatkit_b as ck
from coatkit_b import Brush, mf, nz, rgb, smooth

RED, SEA, BONE, INK, GOLD, DEEP, LEAD, PALE = "#cf3a1c", "#23a78c", "#f1e6c8", "#12201f", "#e8ad45", "#0d4a47", "#8e2413", "#8fd0ba"
COLS, ROWS, SHEET = 4, 2, (2048, 1024)             # 512 px squares; wide pictures take two of them
CELLS = dict(angler=(0, 0, 2, 1), mermaid=(2, 0, 1, 1), gear=(3, 0, 1, 1), wave=(0, 1, 2, 1), moray=(2, 1, 2, 1))      # column, row, columns, rows


def blur(a, px):
    return np.asarray(Image.fromarray(np.uint8(np.clip(a, 0, 1) * 255)).filter(ImageFilter.GaussianBlur(px)), float) / 255.0


def noise(w, h, f, seed, octaves=4):
    y, x = np.mgrid[0:h, 0:w]; return nz.fbm2(x / 512.0 * f, y / 512.0 * f, octaves, seed=seed)


def rot(pts, a, c=(0, 0), s=1.0):
    q, k = math.cos(a), math.sin(a); return [(c[0] + s * (x * q - y * k), c[1] + s * (x * k + y * q)) for x, y in pts]


class Mask(Brush):
    """White is where something lay. Coordinates are squares of 512 px: x runs 0..1 (or 0..2 on a wide sheet), y runs 0..1 downward."""
    def __init__(self, w, h):
        super().__init__(w, h, "#000000"); self.u = w / h

    def P(self, pts):
        return [(float(x) * self.h, float(y) * self.h) for x, y in pts]

    def poly(self, pts, on=1):
        self.d.polygon(self.P(pts), fill=(255,) * 3 if on else (0,) * 3)

    def line(self, pts, w=0.01, on=1):
        q = self.P(pts); r = w * self.h / 2; c = (255,) * 3 if on else (0,) * 3; self.d.line(q, fill=c, width=max(1, int(2 * r)), joint="curve")
        for x, y in (q[0], q[-1]):
            self.d.ellipse([x - r, y - r, x + r, y + r], fill=c)

    def disc(self, x, y, r, on=1, ry=None):
        X, Y = x * self.h, y * self.h; R, S = r * self.h, (ry or r) * self.h; self.d.ellipse([X - R, Y - S, X + R, Y + S], fill=(255,) * 3 if on else (0,) * 3)

    def taper(self, pts, w0, w1, on=1):
        """A limb that gets thinner."""
        p = np.array(pts, float); t = np.gradient(p, axis=0); t /= np.maximum(np.linalg.norm(t, axis=1, keepdims=True), 1e-9); n = np.stack([-t[:, 1], t[:, 0]], 1); w = np.linspace(w0, w1, len(p))[:, None] / 2; self.poly(np.concatenate([p + n * w, (p - n * w)[::-1]]), on)

    def array(self):
        return super().array()[..., 0]


def curve(pts, n=12):
    p = np.asarray(pts, float); q = np.concatenate([[2 * p[0] - p[1]], p, [2 * p[-1] - p[-2]]]); out = []
    for i in range(1, len(q) - 2):
        a, b, c, d = q[i - 1], q[i], q[i + 1], q[i + 2]
        out += [0.5 * (2 * b + (c - a) * s + (2 * a - 5 * b + 4 * c - d) * s * s + (3 * b - a - 3 * c + d) * s ** 3) for s in np.linspace(0, 1, n, endpoint=False)]
    return np.array(out + [q[-2]])


# ================================================================================================= overspray
def overspray(m, second, colors, seed, reach=0.055, gain=2.3, puffs=(), dust="#e2d8b4"):
    """The cloud of paint around a thing: full right at its edge, grains further out. The thing itself is chalk pale (or tar), worn thin. Returns color, alpha."""
    S = m.array(); h, w = S.shape; k = h
    near = blur(S, reach * k); far = blur(S, reach * 2.4 * k); y, x = np.mgrid[0:h, 0:w] / float(h)
    dens = np.clip(near * gain, 0, 1.3) * 0.75 + far * 0.75
    for (px, py, r, a) in puffs:
        dens = dens + a * np.exp(-((x - px) ** 2 + (y - py) ** 2) / (r * r))
    edge = np.minimum(np.minimum(x, w / h - x), np.minimum(y, 1 - y)); dens *= smooth(0.0, 0.07, edge)           # no straight cut at the border of the sheet
    g = np.random.default_rng(seed).random((h, w)); g2 = np.asarray(Image.fromarray(np.uint8(np.random.default_rng(seed + 1).random((h // 2, w // 2)) * 255)).resize((w, h), Image.BICUBIC), float) / 255.0
    grain = 0.45 * g + 0.55 * g2; n = noise(w, h, 5, seed + 2)
    cloud = (dens * (1 + 0.5 * n) > 0.22 + 0.62 * grain) & (S < 0.5)
    c0, c1, c2 = (rgb(c) for c in colors); T = second.array(); t2 = blur(T, 0.012 * k); mist = t2 > 0.15 + 0.7 * grain
    mix = smooth(-0.12, 0.12, noise(w, h, 1.6, seed + 4, 2) + 0.16 * (g2 - 0.5))[..., None]; col = c0 * (1 - mix) + c1 * mix; col = col * (0.86 + 0.26 * np.clip(dens, 0, 1.2) / 1.2 + 0.12 * n)[..., None]
    fill = (S >= 0.5) & (n + 0.25 * (g2 - 0.5) > -0.34); col = np.where((S >= 0.5)[..., None], rgb(dust) * (0.90 + 0.22 * n + 0.10 * (g - 0.5))[..., None], col); rim = (S >= 0.5) & (blur(S, 0.006 * k) < 0.80); col[rim] *= 0.45
    a = np.where(cloud | fill, 1.0, 0.0); inner = (S >= 0.5) & mist; a = np.maximum(a, inner); col = np.where(inner[..., None], c2 * (0.92 + 0.14 * n)[..., None], col)
    wipe = noise(w, h, 7, seed + 6); a *= wipe > -0.40                                                             # boots and tires took some of it away
    return np.clip(col, 0, 1), a


def angler(w, h):
    """The anglerfish: 28 m of it. Its lure hangs out over its own teeth."""
    m, q = Mask(w, h), Mask(w, h)
    body = [(0.55, 0.50), (0.66, 0.27), (0.92, 0.17), (1.20, 0.19), (1.38, 0.29), (1.47, 0.41), (1.30, 0.47), (1.22, 0.55), (1.30, 0.64), (1.50, 0.70), (1.46, 0.82), (1.24, 0.89), (0.92, 0.86), (0.66, 0.74)]
    m.poly(m.round(body, 10)); m.poly([(0.62, 0.52), (0.40, 0.42), (0.17, 0.22), (0.27, 0.50), (0.14, 0.80), (0.40, 0.64)]); m.poly(m.round([(0.74, 0.26), (0.72, 0.10), (0.88, 0.07), (1.02, 0.18)], 6)); m.poly(m.round([(0.80, 0.82), (0.70, 0.94), (0.88, 0.95), (1.00, 0.86)], 6))
    for k in range(5):                                                                              # fin rays
        a = 0.75 + 0.065 * k; m.taper([(a, 0.22), (a - 0.06, 0.055 + 0.012 * k)], 0.022, 0.006); m.taper([(0.45, 0.46 + 0.035 * k), (0.12, 0.18 + 0.165 * k)], 0.03, 0.006)
    mouth = [(1.50, 0.44), (1.34, 0.48), (1.12, 0.56), (1.33, 0.63), (1.54, 0.69), (1.44, 0.56)]; m.poly(m.round(mouth, 8), 0)
    for k in range(8):                                                                              # teeth, longer than they need to be
        x = 1.17 + 0.042 * k; top = 0.545 - 0.018 * k; m.poly([(x, top - 0.02), (x + 0.034, top - 0.034), (x + 0.012, top + 0.045 + 0.055 * (k % 2) + 0.004 * k)]); low = 0.585 + 0.016 * k; m.poly([(x + 0.012, low + 0.018), (x + 0.046, low + 0.034), (x + 0.02, low - 0.035 - 0.05 * ((k + 1) % 2))])
    stalk = curve([(1.12, 0.20), (1.20, 0.07), (1.42, 0.05), (1.62, 0.12), (1.70, 0.27)]); m.taper(stalk, 0.034, 0.016); m.disc(1.71, 0.33, 0.062)
    for k in range(10):
        a = 2 * math.pi * k / 10; m.taper([(1.71 + 0.085 * math.cos(a), 0.33 + 0.085 * math.sin(a)), (1.71 + (0.125 + 0.03 * (k % 2)) * math.cos(a), 0.33 + (0.125 + 0.03 * (k % 2)) * math.sin(a))], 0.016, 0.004)
    q.disc(1.71, 0.33, 0.036); q.disc(1.18, 0.33, 0.098); q.disc(1.18, 0.33, 0.070, 0); q.disc(1.200, 0.338, 0.040)
    for j in range(4):                                                                              # scales on the belly, the side you stand on
        for k in range(9):
            x, y = 0.66 + 0.068 * k + 0.034 * (j % 2), 0.70 + 0.050 * j
            if ((x - 0.95) / 0.34) ** 2 + ((y - 0.72) / 0.155) ** 2 < 1:
                q.line([(x + 0.030 * math.cos(b), y + 0.034 * math.sin(b)) for b in np.linspace(0.25, math.pi - 0.25, 7)], 0.011)
    q.line(curve([(1.10, 0.66), (1.02, 0.52), (1.06, 0.38)], 6), 0.018)
    for k in range(6):                                                                              # ribs and spine show through
        x = 0.70 + 0.068 * k; q.taper(curve([(x, 0.50), (x + 0.035, 0.36), (x + 0.012, 0.27)], 6), 0.018, 0.005); q.taper(curve([(x, 0.52), (x + 0.035, 0.66), (x + 0.012, 0.77)], 6), 0.018, 0.005)
    q.taper([(0.44, 0.51), (1.10, 0.51)], 0.012, 0.034)
    for k in range(3):
        q.line(curve([(1.06 + 0.05 * k, 0.70), (1.10 + 0.05 * k, 0.75), (1.08 + 0.05 * k, 0.81)], 5), 0.010)
    return overspray(m, q, (RED, "#b02a14", SEA), 11, 0.066, puffs=((0.30, 0.30, 0.16, 0.35), (1.62, 0.80, 0.2, 0.4)))


def skull(m, q, x, y, s, a=0.0):
    g = lambda P: rot(P, a, (x, y), s)  # noqa: E731
    m.poly(g(m.round([(-0.50, -0.05), (-0.42, -0.44), (0, -0.60), (0.42, -0.44), (0.50, -0.05), (0.34, 0.20), (0.28, 0.46), (0, 0.52), (-0.28, 0.46), (-0.34, 0.20)], 6)))
    for sg in (-1, 1):
        q.poly(g(q.round([(sg * 0.22 + p, 0.0 + v) for p, v in ((-0.13, 0.02), (0, -0.14), (0.14, 0), (0, 0.13))], 5)))
    q.poly(g([(0, 0.10), (-0.07, 0.24), (0.07, 0.24)])); q.line(g([(-0.24, 0.34), (0.24, 0.34)]), 0.045 * s)
    for k in range(4):
        q.line(g([(-0.18 + 0.12 * k, 0.27), (-0.18 + 0.12 * k, 0.42)]), 0.03 * s)


def mermaid(w, h):
    """What is left of the mermaid: a skull, ribs, two arms with a wrench, and a long fishbone tail curled right round."""
    m, q = Mask(w, h), Mask(w, h); C = (0.52, 0.52)
    a = np.radians(np.linspace(-108, -108 + 292, 60)); R = np.linspace(0.335, 0.27, 60); sp = np.stack([C[0] + R * np.cos(a), C[1] + R * np.sin(a)], 1); m.taper(sp, 0.036, 0.014)
    for k in range(26):                                                                             # ribs first, then fish bones
        i = 3 + 2 * k; p = sp[i]; d = (sp[i] - np.array(C)) / np.linalg.norm(sp[i] - np.array(C)); t = np.array([-d[1], d[0]]); L = (0.125 if k < 6 else 0.105 - 0.0032 * k)
        for sg in (-1, 1):
            e = p + d * sg * L * (0.8 if sg < 0 else 1.0) + t * (0.055 if k >= 6 else 0.03); m.taper(curve([p, p + d * sg * L * 0.55 + t * 0.005, e], 5), 0.021 if k < 6 else 0.017, 0.005)
    e = sp[-1]; t = sp[-1] - sp[-4]; t /= np.linalg.norm(t); n = np.array([-t[1], t[0]])
    for sg in (-1, 1):                                                                              # tail fin
        m.poly([e - t * 0.02, e + n * sg * 0.06 + t * 0.05, e + n * sg * 0.17 + t * 0.10, e + n * sg * 0.07 + t * 0.085, e + t * 0.05])
    s0 = sp[0]; skull(m, q, s0[0] - 0.115, s0[1] - 0.005, 0.20, math.radians(-78))
    m.taper(curve([sp[4] + [0.0, 0.04], (0.50, 0.38), (0.42, 0.45)], 6), 0.024, 0.018); m.taper(curve([sp[4] + [0, 0.05], (0.62, 0.40), (0.57, 0.50)], 6), 0.024, 0.018)                                   # arms
    M = [(-0.24, -0.024), (0.16, -0.024), (0.18, -0.06), (0.27, -0.07), (0.24, -0.025), (0.24, 0.025), (0.27, 0.07), (0.18, 0.06), (0.16, 0.024), (-0.24, 0.024)]; m.poly(rot(M, math.radians(32), (0.49, 0.50), 0.95)); m.disc(0.49 - 0.23 * math.cos(0.56), 0.50 - 0.23 * math.sin(0.56), 0.050); m.disc(0.49 - 0.23 * math.cos(0.56), 0.50 - 0.23 * math.sin(0.56), 0.022, 0)
    for k in range(5):
        for (hx, hy) in ((0.42, 0.455), (0.565, 0.515)):
            b = math.radians(40 + 26 * k); m.taper([(hx, hy), (hx + 0.05 * math.cos(b), hy + 0.05 * math.sin(b))], 0.012, 0.005)
    return overspray(m, q, (SEA, "#157a6b", RED), 23, 0.058)


def gear(w, h):
    """The things every yard loses: a screw, an anchor, wrenches, hooks, nuts, one glove."""
    m, q = Mask(w, h), Mask(w, h)
    for k in range(4):                                                                              # the screw of a tug: four swept blades
        a = math.pi * k / 2 + 0.35; m.poly(m.round(rot([(0.020, -0.030), (0.085, -0.050), (0.165, -0.115), (0.235, -0.120), (0.262, -0.060), (0.235, 0.020), (0.150, 0.040), (0.050, 0.030)], a, (0.36, 0.38)), 6)); q.line(rot([(0.07, 0.0), (0.15, -0.03), (0.215, -0.055)], a, (0.36, 0.38)), 0.008)
    m.disc(0.36, 0.38, 0.058); q.disc(0.36, 0.38, 0.030)
    A = lambda P: rot(P, math.radians(24), (0.74, 0.62), 1.0)  # noqa: E731
    m.taper(A([(0, -0.24), (0, 0.23)]), 0.034, 0.044); m.taper(A([(-0.11, -0.15), (0.11, -0.15)]), 0.03, 0.03); m.line(A(curve([(-0.17, 0.08), (-0.11, 0.20), (0, 0.24), (0.11, 0.20), (0.17, 0.08)], 8)), 0.040)
    for sg in (-1, 1):
        m.poly(A([(sg * 0.17, 0.02), (sg * 0.225, 0.11), (sg * 0.115, 0.12)]))
    c = A([(0, -0.27)])[0]; m.disc(*c, 0.046); m.disc(*c, 0.022, 0)
    W = [(-0.20, -0.017), (0.13, -0.017), (0.15, -0.050), (0.225, -0.055), (0.195, -0.018), (0.195, 0.018), (0.225, 0.055), (0.15, 0.050), (0.13, 0.017), (-0.20, 0.017)]; m.poly(rot(W, math.radians(-14), (0.30, 0.80))); m.poly(rot(W, math.radians(74), (0.90, 0.25), 0.72))
    for (x, y, r) in ((0.66, 0.16, 0.040), (0.13, 0.66, 0.034), (0.56, 0.90, 0.030)):                # nuts
        m.poly([(x + r * math.cos(b), y + r * math.sin(b)) for b in np.arange(6) * math.pi / 3 + x * 9]); m.disc(x, y, r * 0.48, 0)
    m.line(curve([(0.10, 0.12), (0.10, 0.20), (0.17, 0.235), (0.215, 0.18), (0.185, 0.13)], 8), 0.024); m.disc(0.10, 0.10, 0.028); m.disc(0.10, 0.10, 0.012, 0)                               # a hook
    return overspray(m, q, ("#ffffff", "#e4e0d6", "#ffffff"), 37, 0.050, dust="#14181a")                              # white: it takes the color of the tin


# ================================================================================================= the tide on the walls
def crest(x, k=0):
    return 0.40 + 0.055 * np.sin(2 * np.pi * (x + 0.07)) + 0.030 * np.sin(4 * np.pi * x + 1.0 + k)


def claw(b, x, y, s, col, ink):
    """A finger of foam."""
    P = [(0, 0.10), (-0.03, -0.02), (0.00, -0.12), (0.08, -0.18), (0.16, -0.15), (0.19, -0.07), (0.15, -0.02), (0.13, -0.08), (0.08, -0.10), (0.05, -0.05), (0.07, 0.03), (0.12, 0.10)]; b.poly(b.round([(x + s * p, y + s * v) for p, v in P], 6), col, ink, 0.004)


class Wide(Brush):
    """Colors on a wide sheet, x 0..2, y 0..1 downward."""
    def P(self, pts):
        return [(float(x) * self.h, float(y) * self.h) for x, y in pts]

    def poly(self, pts, fill, ink=None, w=0.008):
        q = self.P(pts); self.d.polygon(q, fill=self.col(fill))
        if ink is not None:
            self.d.line(q + q[:2], fill=self.col(ink), width=max(1, int(w * self.h)), joint="curve")

    def line(self, pts, fill, w=0.01):
        q = self.P(pts); r = w * self.h / 2; self.d.line(q, fill=self.col(fill), width=max(1, int(2 * r)), joint="curve")
        for x, y in (q[0], q[-1]):
            self.d.ellipse([x - r, y - r, x + r, y + r], fill=self.col(fill))

    def disc(self, x, y, r, fill, ink=None, w=0.006, ry=None):
        X, Y, R, S = x * self.h, y * self.h, r * self.h, (ry or r) * self.h
        self.d.ellipse([X - R, Y - S, X + R, Y + S], fill=self.col(fill), outline=None if ink is None else self.col(ink), width=max(1, int(w * self.h)))


def sea(w, h, head):
    """One bay of the tide, 21 m wide. The body of the moray comes in at the left edge where the last bay let it go."""
    b = Wide(w, h, "#b5391c"); X = np.linspace(-0.02, 2.02, 160)
    for k in range(5):                                                                              # old tide marks: rust above the water
        y = 0.05 + 0.062 * k + 0.012 * np.sin(np.pi * X * 2 + k); b.line(np.stack([X, y], 1), ("#8e2413", "#e46a34", "#7a1d10", "#d9552a", "#8e2413")[k], 0.012 + 0.004 * (k % 2))
    for (c, dy, x0) in (("#0a3432", -0.055, 0.0), (DEEP, 0.0, 0.0), ("#15706a", 0.12, 0.35), ("#23a78c", 0.27, 0.1), ("#15706a", 0.40, 0.6), (DEEP, 0.50, 0.2)):
        y = crest(X / 1.0 * 0.5 * 2 + x0) + dy; b.poly(list(zip(X, y)) + [(2.02, 1.02), (-0.02, 1.02)], c)
        if dy > 0:
            b.line(np.stack([X, y], 1), BONE if dy in (0.27,) else PALE, 0.010)
    for x in np.arange(0.02, 2.0, 0.25):                                                            # foam that grabs for the rust
        y = float(crest(np.array(x))); claw(b, x, y - 0.03, 0.62 + 0.2 * math.sin(9 * x), BONE, INK)
    y = crest(X); b.line(np.stack([X, y - 0.004], 1), INK, 0.040); b.line(np.stack([X, y], 1), BONE, 0.030)
    end = 1.18 if head else 2.03; x = np.linspace(-0.03, end, 90); mid = 0.655 + 0.085 * np.sin(np.pi * x); th = 0.108 + 0.010 * np.sin(3 * np.pi * x)              # the moray
    up, lo = np.stack([x, mid - th], 1), np.stack([x, mid + th], 1); saw = [(xx, mm - tt - (0.060 if i % 4 < 2 else 0.028)) for i, (xx, mm, tt) in enumerate(zip(x, mid, th))]
    b.poly(saw + list(up[::-1]), SEA, INK, 0.008); b.poly(list(up) + list(lo[::-1]), RED, INK, 0.014); b.poly(list(np.stack([x, mid + th * 0.45], 1)) + list(np.stack([x, mid + th * 0.93], 1)[::-1]), "#f0a35c")
    r = np.random.default_rng(5)
    for i in range(2, 88, 5):
        for q in (-0.55, -0.12):
            b.disc(x[i] + r.uniform(-0.008, 0.008) + (0.02 if q > -0.3 else 0), mid[i] + q * th[i], r.uniform(0.016, 0.030), BONE, INK, 0.005)
    for i in range(4, 88, 3):
        b.line([(x[i], mid[i] + th[i] * 0.50), (x[i] - 0.008, mid[i] + th[i] * 0.90)], "#a33a18", 0.007)
    if head:
        hx, hy = 1.16, float(mid[-1]); g = lambda P: [(hx + p, hy + v) for p, v in P]  # noqa: E731
        b.poly(b.round(g([(-0.10, -0.13), (0.10, -0.20), (0.34, -0.22), (0.55, -0.15), (0.70, -0.075), (0.60, -0.035), (0.36, -0.040), (0.16, 0.02), (0.30, 0.10), (0.52, 0.155), (0.60, 0.215), (0.40, 0.255), (0.12, 0.205), (-0.10, 0.12)]), 8), RED, INK, 0.014)
        b.poly(b.round(g([(0.14, 0.015), (0.36, -0.045), (0.62, -0.040), (0.50, 0.06), (0.54, 0.165), (0.30, 0.105)]), 8), "#3a0d10", INK, 0.010)
        for k in range(9):
            t = k / 8; b.poly(g([(0.27 + 0.33 * t, -0.036), (0.305 + 0.33 * t, -0.040), (0.285 + 0.33 * t, 0.030 + 0.035 * (k % 2))]), BONE, INK, 0.004); b.poly(g([(0.24 + 0.27 * t, 0.085 + 0.07 * t), (0.275 + 0.27 * t, 0.095 + 0.07 * t), (0.262 + 0.27 * t, 0.030 + 0.07 * t - 0.025 * (k % 2))]), BONE, INK, 0.004)
        b.disc(hx + 0.30, hy - 0.135, 0.052, BONE, INK, 0.010); b.disc(hx + 0.312, hy - 0.130, 0.024, INK); b.disc(hx + 0.305, hy - 0.140, 0.008, BONE); b.line(g([(0.22, -0.205), (0.38, -0.185)]), INK, 0.016)
        for (p, v, q) in ((0.10, -0.12, 0.022), (0.05, -0.05, 0.026), (0.02, 0.06, 0.02), (0.18, -0.16, 0.016), (0.48, -0.115, 0.014)):
            b.disc(hx + p, hy + v, q, BONE, INK, 0.005)
        fx, fy = 1.86, 0.60; F = lambda P: [(fx + p, fy + v) for p, v in P]  # noqa: E731  a fish that is bones already and still in a hurry
        b.line(F([(-0.10, 0), (0.05, 0)]), BONE, 0.012); b.poly(F([(0.04, -0.045), (0.12, 0), (0.04, 0.045)]), BONE, INK, 0.006); b.disc(fx + 0.065, fy - 0.008, 0.010, INK); b.poly(F([(-0.09, 0), (-0.15, -0.05), (-0.13, 0), (-0.15, 0.05)]), BONE, INK, 0.005)
        for k in range(4):
            b.line(F([(-0.07 + 0.03 * k, -0.035), (-0.06 + 0.03 * k, 0.035)]), BONE, 0.008)
    r = np.random.default_rng(9)
    for k in range(26):                                                                             # bubbles
        px, py = r.uniform(0, 2), r.uniform(0.82, 0.98); b.disc(px, py, r.uniform(0.006, 0.016), PALE)
    a = b.array(); H, W_ = a.shape[:2]; y, x = np.mgrid[0:H, 0:W_] / float(H); s = 0.030                # halftone in the red sky
    q0, q1 = (x * 0.866 + y * 0.5) / s, (-x * 0.5 + y * 0.866) / s; d = np.hypot(q0 - np.round(q0), q1 - np.round(q1)); dot = (d < 0.62 * np.sqrt(np.clip((0.36 - y) / 0.36, 0, 1))) & (y < crest(x) - 0.06); a[dot] = a[dot] * 0.62
    n1, n2 = noise(W_, H, 9, 41 + head), noise(W_, H, 34, 47 + head); jx, jy = np.abs((x * 2) % 1 - 0.5), np.abs((y * 4) % 1 - 0.5); a *= (1 - 0.35 * (smooth(0.485, 0.497, jx) + smooth(0.475, 0.494, jy)).clip(0, 1))[..., None] * (1 + 0.16 * n1 + 0.10 * n2)[..., None]
    run = noise(W_, H, 1, 3); run = nz.fbm2(x * 40, y * 1.6, 3, seed=52 + head); a *= (1 - 0.30 * smooth(0.12, 0.5, run) * smooth(0.0, 0.5, y))[..., None]                          # runs
    alpha = np.where(n1 + 0.55 * n2 > 0.40 - 0.10 * smooth(0.8, 1.0, y), 0.0, 1.0)                     # flakes off to the bare wall
    return np.clip(a, 0, 1), alpha


def sheet(size=0, seed=0, rev="", **_):
    W, H = SHEET; out, al = np.zeros((H, W, 3)), np.zeros((H, W)); pics = dict(angler=angler, mermaid=mermaid, gear=gear, wave=lambda w, h: sea(w, h, 0), moray=lambda w, h: sea(w, h, 1))
    for k, (c, r, cw, ch) in CELLS.items():
        a, m = pics[k](cw * 512, ch * 512); y, x = r * 512, c * 512; out[y:y + ch * 512, x:x + cw * 512] = a; al[y:y + ch * 512, x:x + cw * 512] = m
    for px in (3, 9):                                                                               # color runs on under the bare parts, so that no edge shows a dark seam
        w = blur(al, px); f = np.stack([blur(out[..., k] * al, px) for k in range(3)], -1) / np.maximum(w, 1e-3)[..., None]; hole = (al < 0.5) & (w > 0.02); out[hole] = f[hole]
    one = np.ones((H, W)); return dict(albedo=np.clip(out, 0, 1), height=one * 0.5, rough=one * 0.8, metal=one * 0, ao=one, alpha=al)


def uv(name, u, v, inset=0.003):
    """u right, v up, 0..1 in a picture -> sheet coordinates."""
    c, r, cw, ch = CELLS[name]; u = inset + np.asarray(u, float) * (1 - 2 * inset); v = inset + np.asarray(v, float) * (1 - 2 * inset); return np.stack([(c + u * cw) / COLS, 1 - (r + (1 - v) * ch) / ROWS], -1)


# ================================================================================================= gold leaf on red lead
def leaf(size=0, seed=0, rev="", **_):
    """Left half: one 8 m panel of the strong room, a moray round a keyhole scratched through the leaf. Right half: plain leaf for frames and rivets."""
    n = 512; y, x = (np.mgrid[0:n, 0:2 * n] + 0.5) / n; w = 0.05 * nz.fbm2(x * 6, y * 6, 3, seed=4); v = 0.05 * nz.fbm2(x * 6, y * 6, 3, seed=5); c = 6; X, Y = np.floor(x * c + w).astype(int), np.floor(y * c + v).astype(int); fx, fy = (x * c + w) % 1, (y * c + v) % 1
    tone = nz.rand01(X, Y, seed=3); hue = nz.rand01(X, Y, seed=8)[..., None]; grain = nz.fbm2(x * 60, y * 18, 3, seed=7)
    gold = (rgb("#f6c763") * (1 - hue) + rgb("#dd8f36") * hue) * (0.86 + 0.22 * tone + 0.10 * grain)[..., None]; j = np.minimum(np.minimum(fx, 1 - fx), np.minimum(fy, 1 - fy)); gold[j < 0.028] *= 0.70; over = (j < 0.075) & (j >= 0.028); gold[over] *= 1.10
    lac = rgb("#a32614") * (0.86 + 0.20 * nz.fbm2(x * 3, y * 3, 4, seed=11) + 0.06 * grain)[..., None]
    m = Mask(2 * n, n); C = (0.5, 0.52)                                                              # scratched through to the lacquer: 1 is a scratch
    for k in range(28):
        a = 2 * math.pi * k / 28; m.taper([(C[0] + 0.375 * math.cos(a), C[1] + 0.355 * math.sin(a)), (C[0] + (0.47 if k % 2 else 0.43) * math.cos(a), C[1] + (0.44 if k % 2 else 0.405) * math.sin(a))], 0.018, 0.004)
    a = np.radians(np.linspace(-58, 262, 80)); R = 0.265; sp = np.stack([C[0] + R * np.cos(a), C[1] + R * np.sin(a)], 1); m.taper(sp, 0.130, 0.030); body = Mask(2 * n, n); body.taper(sp, 0.104, 0.014); hx, hy = sp[0]
    ha = math.radians(212); H = [(-0.05, -0.07), (0.07, -0.095), (0.20, -0.045), (0.10, -0.010), (0.19, 0.045), (0.08, 0.085), (-0.05, 0.065)]; m.poly(m.round(rot(H, ha, (hx, hy), 1.45), 6)); body.poly(body.round(rot(H, ha, (hx, hy), 1.22), 6)); ink = Mask(2 * n, n)
    for i in range(4, 78, 4):
        p, d = sp[i], (sp[i] - np.array(C)) / R; t = 0.050 * (1 - i / 95); ink.line([p - d * t, p + d * t], 0.007)
    e = rot([(0.055, -0.045)], ha, (hx, hy), 1.0)[0]; ink.disc(*e, 0.019); m.disc(C[0], C[1] - 0.045, 0.072); m.poly([(C[0] - 0.030, C[1] - 0.01), (C[0] + 0.030, C[1] - 0.01), (C[0] + 0.062, C[1] + 0.135), (C[0] - 0.062, C[1] + 0.135)])
    for yy in (0.035, 0.955):                                                                       # rope along the top and the bottom
        m.line([(0, yy), (1, yy)], 0.052); body.line([(0, yy), (1, yy)], 0.034)
        for k in range(22):
            ink.line([(k / 21 - 0.012, yy + 0.017), (k / 21 + 0.012, yy - 0.017)], 0.007)
    s = m.array(); s = np.where(body.array() > 0.5, 0.0, s); s = np.maximum(s, ink.array()); s[:, n:] = 0
    tear = nz.fbm2(x * 7, y * 7, 5, seed=21) + 0.25 * nz.fbm2(x * 40, y * 40, 2, seed=22) + 0.10 * (0.5 - j) + 0.10 * smooth(0.7, 1.0, y); bare = np.maximum(smooth(0.30, 0.335, tear), s)[..., None]
    a = gold * (1 - bare) + lac * bare; edge = np.clip(1 - np.abs(tear - 0.30) / 0.02, 0, 1)[..., None] * (1 - s[..., None]); a = a * (1 - 0.30 * edge)
    run = smooth(0.20, 0.5, nz.fbm2(x * 26, y * 1.3, 3, seed=31)) * smooth(0.0, 0.7, y); a = a * (1 - 0.30 * run)[..., None] + rgb("#1d6f60") * (0.16 * run)[..., None]              # green tears, it is a dock
    one = np.ones((n, 2 * n)); b = bare[..., 0]; return dict(albedo=np.clip(a, 0, 1), height=one * 0.5, rough=0.40 * (1 - b) + 0.24 * b, metal=0.34 * (1 - b), ao=one, alpha=one)


# ================================================================================================= the ground they lie on
def slab(size=1024, seed=33, rev="", **_):
    """Quay and dock floor, 12 m a tile: poured slabs, some of them painted once and walked bare again, tar in the joints, hair cracks."""
    n = 1024; y, x = (np.mgrid[0:n, 0:n] + 0.5) / n; r = np.floor(y * 3).astype(int); k = np.array([3, 2, 3])[r]; u = x * k + 0.31 * r; iu = np.floor(u).astype(int) % k; fu, fv = u % 1, (y * 3) % 1; e = np.minimum(np.minimum(fu, 1 - fu) / k, np.minimum(fv, 1 - fv) / 3)
    tone = nz.rand01(iu, r, seed=36); f = nz.tile_fbm(n, 44, 3, 0.5, 33, 0.0); m = nz.tile_fbm(n, 4, 5, 0.55, 34, 0.5); v = 0.52 * (0.90 + 0.22 * (tone - 0.5) + 0.26 * m + 0.10 * f); a = np.dstack([v, v * 0.985, v * 0.94])
    paint = {(1, 0): "#b8452a", (0, 2): "#2a8574", (2, 1): "#c9bb94", (2, 0): "#2f6f68"}; w = nz.tile_fbm(n, 9, 5, 0.6, 38, 0.6)
    for (rr, ii), c in paint.items():
        s = (r == rr) & (iu == ii) & (e > 0.012); cover = smooth(0.10, -0.06, w + 0.35 * smooth(0.10, 0.0, e) - 0.10) * s * 0.78; a = a * (1 - cover[..., None]) + rgb(c) * (0.80 + 0.30 * m + 0.14 * f)[..., None] * cover[..., None]
    a *= (1 - 0.72 * smooth(0.0048, 0.0026, e))[..., None]; lip = smooth(0.012, 0.006, e) * (1 - smooth(0.0048, 0.0026, e)); a *= (1 + 0.16 * lip)[..., None]
    rg = np.random.default_rng(38); d = np.full(x.shape, 9.0)
    for q in range(4):
        p, t = rg.random(2), rg.uniform(0, 6.28)
        for i in range(9):
            t += rg.uniform(-0.4, 0.4); o = p + 0.028 * np.array([math.cos(t), math.sin(t)]); dx, dy = (x - p[0] + 0.5) % 1 - 0.5, (y - p[1] + 0.5) % 1 - 0.5; g = o - p; z = np.clip((dx * g[0] + dy * g[1]) / (g @ g), 0, 1); d = np.minimum(d, np.hypot(dx - z * g[0], dy - z * g[1]) + 0.0009 * i / 9); p = o
    a *= (1 - 0.55 * smooth(0.0016, 0.0004, d))[..., None]; oil = smooth(0.16, 0.30, nz.tile_fbm(n, 5, 5, 0.55, 40, 0.5)); a *= (1 - 0.42 * oil)[..., None]
    one = np.ones((n, n)); return dict(albedo=np.clip(a, 0, 1), height=one * 0.5, rough=one * 0.8, metal=one * 0, ao=one, alpha=one)


def plates(n, cells, seed):
    """Cracked paint: which plate a point lies on, how far it is from the plate's edge (0..), and the slope of that edge. Tiles."""
    r = np.random.default_rng(seed); J = r.uniform(0.08, 0.92, (cells, cells, 2)); y, x = (np.mgrid[0:n, 0:n] + 0.5) / n * cells; w = 0.10 * nz.tile_fbm(n, cells, 3, 0.5, seed + 1, 0.0); X, Y = x + w, y + 0.8 * w; i, j = np.floor(X).astype(int), np.floor(Y).astype(int)
    D, K, V = [], [], []
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            p = J[(j + b) % cells, (i + a) % cells]; dx, dy = i + a + p[..., 0] - X, j + b + p[..., 1] - Y; D.append(np.hypot(dx, dy)); K.append(((j + b) % cells) * cells + (i + a) % cells); V.append(np.stack([dx, dy], -1))
    D, K, V = np.array(D), np.array(K), np.array(V); o = np.argsort(D, 0)[:2]; pick = lambda A, q: np.take_along_axis(A, o[q][None] if A.ndim == 3 else o[q][None, ..., None], 0)[0]  # noqa: E731
    v0, v1 = pick(V, 0), pick(V, 1); d = v1 - v0; L = np.maximum(np.linalg.norm(d, axis=-1), 1e-6); e = ((v0 + v1) / 2 * d).sum(-1) / L; return pick(K, 0), pick(K, 1), e, d / L[..., None], J


def flakes(size=512, seed=35, rev="", **_):
    """The yards, 14 m a tile: sixty coats of bottom paint that crack and come off in plates: red lead over sea green over bone over black earth."""
    n = 512; cells = 17; k0, k1, e, d, J = plates(n, cells, 61); f = nz.tile_fbm(n, 40, 3, 0.5, 51, 0.0); q = nz.tile_fbm(n, 6, 4, 0.55, 53, 0.4); field = nz.tile_fbm(n, 3, 4, 0.55, 52, 0.4) + 0.35 * nz.tile_fbm(n, 9, 2, 0.5, 57, 0.0); lift = np.random.default_rng(62).uniform(-0.11, 0.11, cells * cells)
    jy, jx = np.mgrid[0:cells, 0:cells]; cx, cy = ((jx + J[..., 0]) / cells * n).astype(int) % n, ((jy + J[..., 1]) / cells * n).astype(int) % n; h = (field[cy, cx].ravel() + lift); s = np.sort(h); cut = [s[int(len(s) * v)] for v in (0.34, 0.47, 0.72)]; lev = np.digitize(h, cut)          # 0 earth, 1 bone, 2 green, 3 red
    pal = np.array([rgb(c) for c in ("#35322c", "#cfc19a", "#1f8574", "#bb3a1e")]); tone = np.random.default_rng(63).uniform(0.80, 1.14, cells * cells); a = pal[lev[k0]] * (tone[k0] * (1 + 0.16 * q + 0.14 * f))[..., None]; l0, l1 = lev[k0], lev[k1]
    crack = smooth(0.030, 0.014, e); a *= (1 - 0.70 * crack * (l0 > 0) - 0.15 * crack * (l0 == 0))[..., None]; lit = (d[..., 0] * -0.6 + d[..., 1] * -0.8); up = (l0 > l1) & (e > 0.024) & (e < 0.085); a[up] = a[up] * 0.35 + rgb("#eadfba") * 0.65 * (0.75 + 0.35 * lit[up])[..., None]                 # broken edges show the coats below
    shade = (l0 < l1) * smooth(0.16, 0.02, e) * np.clip(0.55 - 0.5 * lit, 0, 1); a *= (1 - 0.6 * shade)[..., None]; y, x = (np.mgrid[0:n, 0:n] + 0.5) / n; tr = np.zeros((n, n)); w = 0.03 * nz.tile_fbm(n, 2, 3, 0.5, 54, 0.0)
    for c in (0.20, 0.33, 0.70, 0.83):
        g = np.abs(((x + w - c + 0.5) % 1) - 0.5); tr = np.maximum(tr, smooth(0.030, 0.022, g) * (0.45 + 0.55 * (((y * 40) + np.abs(g) * 60) % 1 > 0.45)))
    a *= (1 - 0.34 * tr)[..., None]; one = np.ones((n, n)); return dict(albedo=np.clip(a, 0, 1), height=one * 0.5, rough=one * 0.85, metal=one * 0, ao=one, alpha=one)


if __name__ == "__main__":
    to = sys.argv[1]; os.makedirs(to, exist_ok=True); s = sheet(); a = s["alpha"][..., None]; Image.fromarray(np.uint8((s["albedo"] * a + 0.46 * (1 - a)) * 255)).save(os.path.join(to, "hull_sheet.png"))
    for name, fn in (("leaf", leaf), ("slab", slab), ("flakes", flakes)):
        Image.fromarray(np.uint8(fn()["albedo"] * 255)).save(os.path.join(to, "hull_%s.png" % name))
