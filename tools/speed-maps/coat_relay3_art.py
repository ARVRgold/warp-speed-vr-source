#!/usr/bin/env python3
"""RELAY, third coat: the pictures. LONG WAVE: a storm cut in wood. Waves, slate, dazzle paint, one sheet of cut-outs, a printed sky. All drawn here, no letters.

  python3 coat_relay3_art.py <folder>   writes them as pictures to look at"""
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

import coatkit_c as ck  # noqa: F401  (puts mapforge on the path)
from mapforge import noise as nz, texgen as tg

INK, BONE, GOLD, VIOLET, LILAC, RED, PLUM = "#0f0a1e", "#efe4cc", "#ffc921", "#4a30a8", "#9a7cf0", "#e2402a", "#2a1650"
SHEET = (1024, 512); WAVE = (0, 0, 1024, 160); FACES = [(256 * k, 160, 256, 256) for k in range(3)]; FACETS = [(768 + 128 * (k % 2), 160 + 128 * (k // 2), 128, 128) for k in range(4)]; LATTICE = (0, 420, 512, 88)


def rgb(c):
    return np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)], float) / 255 if isinstance(c, str) else np.asarray(c, float)


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def mix(a, b, k):
    k = np.asarray(k)[..., None] if np.ndim(k) == 2 else k; return a * (1 - k) + np.asarray(b, float) * k


def lines(size, seed, f=(6, 40), o=3):
    X, Y = nz.grid(size); return nz.fbm2(X * f[0], Y * f[1], o, seed=seed, period=f[0]) * 0.5 + 0.5


# ================================================================================================= tiles
def sea(size=1024, rev="", **_):
    """Four rows of waves that come toward whoever looks up the picture: ink trough, violet face cut with long strokes, a torn bone crest that grabs forward."""
    W, H = size, size // 2; n = 4; ss = 2; x = (np.arange(W * ss) + 0.5) / (W * ss); y = 1 - (np.arange(H * ss) + 0.5) / (H * ss); r = np.random.default_rng(6); two = 2 * math.pi; img = np.ones((H * ss, W * ss, 3)) * rgb(INK); X, Y = np.meshgrid(x, y)
    per = lambda k, amp: sum(a * np.sin(two * (f * x + p)) for f, a, p in zip((1, 2, 3, 5), amp * np.array([0.5, 0.6, 0.35, 0.2]), r.random(4)))  # noqa: E731

    def comb(x_, m, seed, sharp=1.0):                                        # claws: leaning teeth of uneven width that repeat with the tile
        q = np.random.default_rng(seed); e = np.cumsum(q.uniform(0.5, 1.6, m)); e = np.concatenate([[0], e / e[-1]]); k = np.clip(np.searchsorted(e, x_ % 1, side="right") - 1, 0, m - 1); t = (x_ % 1 - e[k]) / (e[k + 1] - e[k]); h = q.uniform(0.35, 1.0, m)[k]; return h * np.where(t < 0.72, (t / 0.72) ** 1.7, ((1 - t) / 0.28) ** sharp)
    for k in range(n + 1, -2, -1):                                           # far rows first, each covers the foot of the one behind
        j = k % n; rs = np.random.default_rng(40 + j); amp = 0.048; crest = (k + 0.86) / n + sum(a * np.sin(two * (f * x + p)) for f, a, p in zip((1, 2, 3, 5), amp * np.array([0.55, 0.60, 0.35, 0.18]), rs.random(4))); full = 0.5 + 0.5 * np.sin(two * (rs.integers(1, 3) * x + rs.random())) + 0.35 * np.sin(two * (3 * x + rs.random())); full = np.clip(full, 0.0, 1.2)
        C = crest[None]; d = C - Y; body = d > 0; img[body] = rgb("#1a1244")
        for (o0, th, col, f, wob) in ((0.050, 0.016, "#3b2b90", 1.0, 0.010), (0.086, 0.020, "#4a35ac", 0.8, 0.013), (0.128, 0.016, "#332578", 0.6, 0.016), (0.166, 0.010, "#2a1e66", 0.4, 0.018)):      # long strokes that follow the crest and run out
            wv = wob * np.sin(two * (4 * x + rs.random())) + 0.5 * wob * np.sin(two * (7 * x + rs.random())); t = th * np.clip(np.sin(two * (2 * x + rs.random())) * 0.9 + 0.55 + 0.5 * np.sin(two * (5 * x + rs.random())), 0, 1.3) * (0.5 + 0.6 * f); q = np.abs(d - (o0 + wv)[None]) < (t / 2)[None]; img[q & body] = rgb(col)
        foam = (0.016 + 0.066 * full * (0.30 + 1.05 * comb(x, 15, 70 + j)) * smooth(0.18, 0.55, full))[None]; ink = body & (d < foam + 0.011); img[ink] = rgb(INK); cap = (d > 0.004) & (d < foam); img[cap] = rgb(BONE); low = cap & (d > foam * 0.55) & (full[None] > 0.45); img[low] = rgb("#b9a8ee")
        edge = np.abs(d) <= 0.0045; img[edge] = rgb(INK)
        for _ in range(9):                                                   # drops thrown off
            u, s = rs.random(), rs.uniform(0.0025, 0.0065); i = int(u * len(x)); v = crest[i] + rs.uniform(0.012, 0.034)
            if full[i] > 0.55:
                for w in (-1, 0, 1):
                    img[((X - u + w) * 2) ** 2 + (Y - v) ** 2 < s * s] = rgb(BONE)
    a = img.reshape(H, ss, W, ss, 3).mean((1, 3)); return tg.out(a, None, 0.9)


def slate(size=512, rev="", **_):
    """Cliff cut in wood, 16 m a tile: beds of flat tone, black splits that swell and run out, short gouges that hang from every split, dots in the shade. The vertex color paints it."""
    X, Y = nz.grid(size); w = 0.045 * nz.tile_fbm(size, 2, 4, seed=2) + 0.012 * nz.tile_fbm(size, 7, 3, seed=12); y = (Y + w) % 1; r = np.random.default_rng(21); e = np.cumsum(r.uniform(0.5, 1.7, 8)); e = np.concatenate([[0], e / e[-1]]); k = np.clip(np.searchsorted(e, y, side="right") - 1, 0, 7); hgt = e[k + 1] - e[k]; t = (y - e[k]) / hgt; n = tg.n01(size, 3, 4, 6, warp=0.7); face = nz.rand01(k, seed=4)
    v = 0.30 + 0.11 * np.floor(face * 3) / 2 + 0.07 * (n > 0.55) - 0.05 * (n < 0.38); m = 34; cx = X * m + 1.2 * nz.tile_fbm(size, 5, 2, seed=8); ci = np.floor(cx).astype(int) % m; L = nz.rand01(ci, k, seed=9); on = nz.rand01(ci, k, seed=10) > 0.42; gouge = (np.abs(cx % 1 - 0.5) < 0.34 * (1 - t * hgt / np.maximum(0.095 * L, 1e-3))) & on & (t < 0.095 * L / hgt); v = np.where(gouge, v * 0.42, v)
    th = 0.0075 + 0.010 * np.clip(nz.tile_fbm(size, 4, 3, seed=15) * 1.4 + 0.3, 0, 1); d = np.minimum(t, 1 - t) * hgt; v = np.where(d < th, 0.055, v); lip = (t * hgt > th) & (t * hgt < th + 0.011) & (n > 0.44); v = np.where(lip, 0.66, v)
    cr = nz.tile_ridged(size, 4, 3, seed=9); v = np.where((cr > 0.94) & (tg.n01(size, 4, 3, 10) > 0.5), 0.07, v); a = np.dstack([v * 1.0, v * 0.97, v * 1.08]); return tg.out(a, None, 0.85)


def dazzle(size=512, rev="", **_):
    """Dazzle paint as old ships wore it, 10 m a tile, four fields that break against each other: ink, bone, violet and one stroke of gold."""
    ss = 3; S = size * ss; im = Image.new("RGB", (S, S), BONE); d = ImageDraw.Draw(im); q = lambda P: [(S * a, S * b) for a, b in P]  # noqa: E731

    def field(clip, ang, wid, cols, off=0.0):
        m = Image.new("L", (S, S), 0); ImageDraw.Draw(m).polygon(q(clip), fill=255); f = Image.new("RGB", (S, S), cols[0]); g = ImageDraw.Draw(f); c, s = math.cos(ang), math.sin(ang); t = -2.0 + off; k = 0
        while t < 2.0:
            w = wid[k % len(wid)]; P = [(c * t - s * -3, s * t + c * -3), (c * (t + w) - s * -3, s * (t + w) + c * -3), (c * (t + w) - s * 3, s * (t + w) + c * 3), (c * t - s * 3, s * t + c * 3)]; g.polygon(q(P), fill=cols[k % len(cols)]); t += w; k += 1
        im.paste(f, (0, 0), m); d.line(q(list(clip) + [clip[0]]), fill=INK, width=int(S * 0.012))
    field([(0, 0), (0.56, 0), (0.42, 0.50), (0, 0.50)], math.atan2(1, 1), (0.0884, 0.0884), (INK, BONE)); field([(0.56, 0), (1, 0), (1, 0.50), (0.42, 0.50)], math.atan2(-1, 2), (0.10, 0.06, 0.05, 0.07), (VIOLET, INK, BONE, INK))
    field([(0, 0.50), (0.42, 0.50), (0.60, 1.0), (0, 1.0)], math.atan2(-1, 2), (0.09, 0.07), (BONE, VIOLET)); field([(0.42, 0.50), (1, 0.50), (1, 1), (0.60, 1)], math.atan2(1, 1), (0.10, 0.06, 0.06, 0.07), (INK, BONE, INK, GOLD))
    a = np.asarray(im.resize((size, size), Image.LANCZOS), float) / 255; X, Y = nz.grid(size); g = 40; u, v = (X + Y) * g, (X - Y) * g; n = tg.n01(size, 4, 4, 5); dot = np.hypot(u % 1 - 0.5, v % 1 - 0.5) < 0.55 * np.sqrt(np.clip((n - 0.45) * 1.6, 0, 0.6)); a = np.where(dot[..., None], a * 0.74, a); chip = smooth(0.66, 0.68, tg.n01(size, 9, 5, 7, warp=0.5)); a = mix(a, [0.50, 0.46, 0.52], chip * 0.8); return tg.out(a, None, 0.8)


# ================================================================================================= the sheet of cut-outs
class Cut(object):
    """Pictures with a hole round them: whatever is drawn is there, the rest is not. Units: x 0..1 across, y 0..h/w down."""
    def __init__(self, w, h, ss=4):
        self.w, self.h, self.ss, self.S = w, h, ss, w * ss; self.im = Image.new("RGB", (w * ss, h * ss), INK); self.al = Image.new("L", self.im.size, 0); self.d, self.m = ImageDraw.Draw(self.im), ImageDraw.Draw(self.al)

    def poly(self, P, c, o=0.0):
        q = [(self.S * a, self.S * b) for a, b in P]
        if o:
            w = max(1, int(self.S * o)); L = q + [q[0], q[1]]
            for D, k in ((self.d, INK), (self.m, 255)):
                D.line(L, fill=k, width=w * 2, joint="curve")
        self.d.polygon(q, fill=c); self.m.polygon(q, fill=255)

    def line(self, P, c, o):
        q = [(self.S * a, self.S * b) for a, b in P]; w = max(1, int(self.S * o)); r = w / 2
        for D, k in ((self.d, c), (self.m, 255)):
            D.line(q, fill=k, width=w, joint="curve")
            for a, b in (q[0], q[-1]):
                D.ellipse([a - r, b - r, a + r, b + r], fill=k)

    def oval(self, x, y, rx, ry, c, o=0.0, rot=0.0, a0=0.0, a1=360.0, n=36):
        t = np.radians(np.linspace(a0, a1, n + 1)[:-1] if a1 - a0 >= 360 else np.linspace(a0, a1, n)); k, s = math.cos(math.radians(rot)), math.sin(math.radians(rot)); self.poly([(x + rx * math.cos(a) * k - ry * math.sin(a) * s, y + rx * math.cos(a) * s + ry * math.sin(a) * k) for a in t], c, o)

    def out(self):
        b = np.asarray(self.im.resize((self.w, self.h), Image.LANCZOS), float) / 255; a = np.asarray(self.al.resize((self.w, self.h), Image.LANCZOS), float) / 255; return np.dstack([b, a])


def curve(P, n=6):
    """A smooth line through the points (Catmull-Rom)."""
    P = np.asarray(P, float); Q = np.concatenate([[2 * P[0] - P[1]], P, [2 * P[-1] - P[-2]]]); out = []
    for i in range(1, len(Q) - 2):
        for s in np.arange(n) / n:
            a, b, c, d = Q[i - 1:i + 3]; out.append(0.5 * (2 * b + (c - a) * s + (2 * a - 5 * b + 4 * c - d) * s * s + (3 * b - a - 3 * c + d) * s ** 3))
    return np.array(out + [P[-1]])


def swell_card():
    """A stage wave, 6.4 wide and 1 high, that stands up out of the sea: five breakers that curl to the left, the biggest in the middle."""
    c = Cut(1024, 160, 3); H = 160 / 1024; r = np.random.default_rng(3)
    face = curve([(0.0, -0.04), (0.16, 0.05), (0.28, 0.20), (0.335, 0.40), (0.32, 0.56), (0.25, 0.66), (0.17, 0.665), (0.115, 0.60), (0.10, 0.50)]); back = curve([(0.10, 0.50), (0.055, 0.62), (0.07, 0.77), (0.15, 0.90), (0.28, 0.985), (0.42, 0.97), (0.55, 0.83), (0.68, 0.60), (0.82, 0.33), (0.92, 0.12), (1.0, -0.04)])

    def breaker(x0, wd, h):
        at = lambda P: [(x0 + wd * a, H * (1 - 0.95 * h * b)) for a, b in P]; c.poly(at(np.concatenate([face, back[1:]])), "#21164f", 0.0030)  # noqa: E731
        for (s, col, o) in ((0.16, "#5b44c8", 0.0060), (0.33, "#3b2b90", 0.0070), (0.52, "#4a35ac", 0.0050), (0.72, "#33257c", 0.0055)):      # strokes that climb the face and lean over with it
            q = np.array([(0.10 + 0.88 * s, 0.0), (0.27 + 0.62 * s, 0.17 - 0.06 * s), (0.375 + 0.36 * s, 0.40 - 0.10 * s), (0.385 + 0.20 * s, 0.60 - 0.12 * s), (0.34 + 0.12 * s, 0.735 - 0.10 * s)]); c.line(at(curve(q)), col, o * (0.5 + 0.6 * h))
        n = 9; k = np.linspace(0, len(back) * 0.70, n).astype(int); T = []                                # the bone cap: outer edge of the lip, and claws on its inside
        for a, b in zip(k[:-1], k[1:]):
            m = back[(a + b) // 2]; ctr = np.array([0.36, 0.42]); g = (ctr - m) / np.linalg.norm(ctr - m); d = 0.13 + 0.10 * r.random() + 0.05 * math.sin(math.pi * a / k[-1]); T += [back[a] + (ctr - back[a]) * 0.17, m + g * d + np.array([-0.035, -0.015])]
        c.poly(at(np.concatenate([back[:k[-1] + 1], np.array(T)[::-1]])), BONE, 0.0024)
        for _ in range(4):
            a = r.uniform(-0.02, 0.10); s = r.uniform(0.0022, 0.0042) * (0.6 + 0.5 * h); c.oval(x0 + wd * a, H * (1 - 0.95 * h * r.uniform(0.18, 0.44)), s, s, BONE, 0.0018)
    c.poly([(-0.01, H * 0.93), (1.01, H * 0.93), (1.01, H * 1.1), (-0.01, H * 1.1)], "#21164f", 0.003)
    for (x0, wd, h) in ((0.82, 0.175, 0.62), (0.625, 0.215, 0.80), (0.01, 0.170, 0.56), (0.165, 0.215, 0.80), (0.365, 0.275, 1.0)):
        breaker(x0, wd, h)
    return c.out()


def stone_face(k):
    """Somebody has painted the boulders. Three tempers."""
    c = Cut(256, 256, 4)
    if k == 0:                                                               # the one who is always angry
        for q in (-1, 1):
            c.oval(0.5 + q * 0.20, 0.36, 0.155, 0.150, GOLD, 0.022); c.oval(0.5 + q * 0.15, 0.39, 0.055, 0.065, INK); c.oval(0.5 + q * 0.165, 0.365, 0.018, 0.018, BONE); c.poly([(0.5 + q * 0.04, 0.33), (0.5 + q * 0.42, 0.10), (0.5 + q * 0.40, 0.20), (0.5 + q * 0.06, 0.40)], INK)
        c.poly([(0.12, 0.64), (0.30, 0.60), (0.70, 0.60), (0.88, 0.64), (0.80, 0.86), (0.60, 0.92), (0.40, 0.92), (0.20, 0.86)], RED, 0.022)
        for j in range(6):
            x = 0.17 + 0.112 * j; c.poly([(x, 0.625), (x + 0.10, 0.625), (x + 0.05, 0.78 if j % 2 else 0.74)], BONE, 0.008)
        for j in range(5):
            x = 0.24 + 0.108 * j; c.poly([(x, 0.895), (x + 0.092, 0.895), (x + 0.046, 0.79)], BONE, 0.008)
    elif k == 1:                                                             # one eye, and a tongue out
        c.oval(0.5, 0.36, 0.30, 0.25, BONE, 0.024); c.oval(0.5, 0.38, 0.150, 0.155, "#8a5cff", 0.014); c.oval(0.5, 0.38, 0.070, 0.095, INK); c.oval(0.45, 0.32, 0.030, 0.030, BONE)
        for j in range(5):
            a = math.radians(-150 + 30 * j); c.line([(0.5 + 0.32 * math.cos(a), 0.36 + 0.27 * math.sin(a)), (0.5 + 0.43 * math.cos(a), 0.36 + 0.38 * math.sin(a))], INK, 0.030)
        c.poly([(0.20, 0.70), (0.80, 0.66), (0.72, 0.82), (0.28, 0.83)], INK, 0.016); c.poly([(0.44, 0.74), (0.66, 0.73), (0.67, 0.92), (0.61, 0.98), (0.51, 0.98), (0.45, 0.92)], "#ff3f86", 0.014); c.line([(0.555, 0.78), (0.56, 0.91)], INK, 0.012)
        for j in range(2):
            c.poly([(0.27 + 0.10 * j, 0.71), (0.36 + 0.10 * j, 0.705), (0.315 + 0.10 * j, 0.78)], BONE, 0.006)
    else:                                                                    # asleep with earphones on
        for q in (-1, 1):
            c.oval(0.5 + q * 0.20, 0.42, 0.13, 0.10, LILAC, 0.022, a0=0, a1=180); c.line([(0.5 + q * 0.34, 0.42), (0.5 + q * 0.06, 0.42)], INK, 0.030)
            for j in (-1, 0, 1):
                c.line([(0.5 + q * 0.20 + 0.07 * j, 0.52), (0.5 + q * 0.20 + 0.095 * j, 0.58)], INK, 0.018)
        t = np.radians(np.linspace(200, 340, 24)); c.line([(0.5 + 0.43 * math.cos(a), 0.42 + 0.36 * math.sin(a)) for a in t], INK, 0.066); c.line([(0.5 + 0.43 * math.cos(a), 0.42 + 0.36 * math.sin(a)) for a in t], RED, 0.034)
        for q in (-1, 1):
            c.oval(0.5 + q * 0.415, 0.43, 0.075, 0.13, RED, 0.022)
        c.oval(0.50, 0.76, 0.085, 0.095, INK, 0.012); c.oval(0.50, 0.81, 0.05, 0.035, "#ff3f86"); c.oval(0.66, 0.70, 0.045, 0.045, "#bfe8ff", 0.012)
    return c.out()


def facet(k):
    """A piece of a cut stone whose k first sides (the lower, the left, the right one) are edges of the cut: black line, short gouges. Its three corners are the corners of the stone's triangle."""
    c = Cut(128, 128, 4); c.poly([(-0.1, -0.1), (1.1, -0.1), (1.1, 1.1), (-0.1, 1.1)], "#8f86ac"); r = np.random.default_rng(k); T = np.array([(0.5, 0.06), (0.05, 0.94), (0.95, 0.94)])
    if k:
        for j in range(5):                                                   # gouges run in from the lower edge
            x = 0.24 + 0.13 * j + r.uniform(-0.03, 0.03); h = r.uniform(0.08, 0.30) * (1 - 0.9 * abs(x - 0.5)); lean = 0.10 * (0.5 - x); c.poly([(x - 0.020, 0.93), (x + 0.024, 0.93), (x + lean, 0.93 - h)], INK)
        c.line([T[1], T[2]], INK, 0.085)
    if k > 1:
        c.line([T[0], T[1]], INK, 0.085)
    if k > 2:
        c.line([T[0], T[2]], INK, 0.085)
    return c.out()


def lattice():
    """Two fields of a mast lying on its side: red and white legs, crossed braces."""
    c = Cut(512, 88, 4); h = 88 / 512
    for k in range(4):
        col = (RED, RED, BONE, BONE)[k]; a, b = k / 4, (k + 1) / 4; c.line([(a, 0.026), (b, h - 0.026)], col, 0.026); c.line([(a, h - 0.026), (b, 0.026)], col, 0.026); c.line([(a + 0.004, 0.02), (a + 0.004, h - 0.02)], col, 0.016)
        for y in (0.021, h - 0.021):
            c.poly([(a - 0.01, y - 0.021), (b + 0.01, y - 0.021), (b + 0.01, y + 0.021), (a - 0.01, y + 0.021)], col)
    return c.out()


def sheet(size=1024, rev="", **_):
    W, H = SHEET; a = np.zeros((H, W, 4)); put = lambda q, p: a.__setitem__((slice(q[1], q[1] + q[3]), slice(q[0], q[0] + q[2])), p)  # noqa: E731
    put(WAVE, swell_card())
    for k in range(3):
        put(FACES[k], stone_face(k))
    for k in range(4):
        put(FACETS[k], facet(k))
    put(LATTICE, lattice()); empty = a[..., 3] < 0.02; a[empty, :3] = rgb(INK); d = tg.out(a[..., :3], None, 0.8); d["alpha"] = a[..., 3]; return d


def uv(cell, a, b, inset=1.5):
    """Place in the sheet: a right, b up, both 0..1."""
    x, y, w, h = cell; W, H = SHEET; a, b = np.clip(a, 0, 1), np.clip(b, 0, 1); return np.stack([(x + inset + a * (w - 2 * inset)) / W, 1 - (y + h - inset - b * (h - 2 * inset)) / H], -1)


# ================================================================================================= the sky
def off_band(az, band):
    return np.abs((az - band + 180) % 360 - 180)


def far_sea(off):
    """What the sea looks like at the horizon, `off` degrees from the break: the sky just under the line has the same color."""
    k = np.exp(-(np.asarray(off, float)[..., None] / 40.0) ** 2); return rgb("#1d1546") * (1 - k) + np.array([0.46, 0.30, 0.14]) * k


def soften(a, k=(0.06, 0.24, 0.40, 0.24, 0.06)):
    """A breath of blur: the headset stretches this picture, and hard steps would look knitted."""
    for ax in (1, 0):
        for step in (1, 2):
            b = np.zeros_like(a)
            for i, w in zip(range(-2, 3), k):
                q = np.roll(a, i * step, ax)
                if ax == 0 and i:
                    q[:i * step] = a[:1] if i > 0 else q[:i * step]
                    q[i * step:] = a[-1:] if i < 0 else q[i * step:]
                b += np.float32(w) * q
            a = b
    return a


def sky(path, band, W=2048, H=1024):
    """The storm as a print. Bands of cut paper, each with a black edge, a lit lip and dots in its shade, lie over each other from the horizon up; in the south-south-west they are lifted and the gold shows."""
    ss = 3; w, h = W * ss, H * ss // 2; az = (np.arange(w) + 0.5) / w * 360; el = 90 - (np.arange(h) + 0.5) / h * 90; A, E = np.meshgrid(az.astype(np.float32), el.astype(np.float32)); off = off_band(az, band); side, wide = np.exp(-(off / 58.0) ** 2), np.exp(-(off / 95.0) ** 2); px = 360 / w
    # behind everything: the break, four flat inks; away from it a strip of plum
    img = np.ones((h, w, 3), np.float32) * rgb("#4a3480").astype(np.float32); img[E < 1.5] = rgb("#6a4a8e"); sg = (az - band + 180) % 360 - 180; X = sg[None] * np.ones((h, 1)); r = np.random.default_rng(11)
    wob = 1 + 0.10 * np.sin(np.radians(A * 9)) + 0.07 * np.sin(np.radians(A * 23 + E * 60)) + 0.05 * np.sin(E * 3.1 + A * 0.7)
    for (rx, ry, c) in ((86, 21.0, "#7a2c5c"), (75, 18.0, "#c23c34"), (64, 14.6, "#f0761f"), (52, 10.6, "#ffa81e"), (40, 6.8, "#ffd034"), (25, 3.4, "#ffeeb0")):
        img[(X / (rx * wob)) ** 2 + (E / (ry * wob)) ** 2 < 1] = rgb(c)
    for _ in range(30):                                                      # slivers of cloud in the break
        c, y, L, t = r.normal(0, 36), r.uniform(1.4, 11.0), r.uniform(7, 24), r.uniform(0.25, 0.8); x = (sg - c + 180) % 360 - 180; b = np.clip(1 - np.abs(x) / L, 0, 1); lo, hi = y - t * b ** 0.6 * (0.7 + 0.3 * np.sin(x * 1.1)), y + 0.7 * t * b ** 0.7; img[(E > lo[None]) & (E < hi[None]) & (b > 0)[None]] = rgb("#3a1c55" if _ % 3 else "#7a2c4c")

    def edge(base, lift, bulge, width, seed):
        """The lower edge of one band: bellies of uneven width that hang down, straight cuts between a few points each."""
        q = np.random.default_rng(seed); z = q.uniform(0, 360); kn = [z]
        while kn[-1] < z + 360 - width * 0.7:
            kn.append(kn[-1] + q.uniform(0.55, 1.55) * width)
        kn[-1] = z + 360; X, Y = [], []
        for a, b in zip(kn[:-1], kn[1:]):
            d = q.uniform(0.5, 1.0) * bulge * min(1.4, (b - a) / width); m = 11; T = np.sort(np.concatenate([[0.0, 0.035, 0.965], (np.arange(1, m) + q.uniform(-0.2, 0.2, m - 1)) / m])); sk = q.uniform(0.7, 1.45); two = q.random() > 0.45; cut = q.uniform(0.35, 0.65)
            for t in T:                                                      # a fat belly, sometimes two in one, cut with a knife: short straight pieces
                u = t ** sk; v = np.sqrt(max(0.0, 1 - (2 * u - 1) ** 2)) ** 0.9 * (1 - (0.42 * math.exp(-((t - cut) / 0.055) ** 2) if two else 0)); X.append(a + (b - a) * t); Y.append(-d * v)
        X, Y = np.array(X), np.array(Y); o = np.argsort(X); X, Y = X[o], Y[o]; X = np.concatenate([X - 360, X, X + 360]); Y = np.tile(Y, 3); slow = 1.6 * np.sin(np.radians(az * 2 + seed * 50)) + 1.2 * np.sin(np.radians(az * 5 + seed * 91)); return base + lift * side + slow * min(1.0, base / 14) + np.interp(az, X, Y)
    BANDS = [(4.8, 14.5, 3.2, 10, "#3f2c86", 3), (12.0, 11.5, 5.0, 16, "#2a1c62", 4), (21.5, 6.5, 6.8, 23, "#4b369c", 5), (33.0, 4.0, 8.6, 32, "#241858", 6), (47.5, 1.5, 10.5, 46, "#382778", 7), (64.0, 0.0, 11.0, 72, "#1d1348", 8)]; low = None
    for n, (base, lift, bulge, width, col, seed) in enumerate(BANDS):
        e = edge(base, lift, bulge, width, seed); e = np.maximum(e, 0.9 if n == 0 else low + 1.6); low = e; d = E - e[None]; c = rgb(col); up = d > 0; img[up] = c; warm = (side * np.exp(-base / 26.0))[None]; k = 1 / np.cos(np.radians(np.clip(base, 0, 70)))
        shade = up & (d < bulge * 1.25); g = 1.75; u, v = (A / k + E) / g * 0.7071, (A / k - E) / g * 0.7071; rad = 0.60 * np.sqrt(np.clip(0.62 * (1 - d / (bulge * 1.25)), 0, 1)); dot = shade & (np.hypot(u - np.floor(u) - 0.5, v - np.floor(v) - 0.5) < rad); img[dot] = c * 0.60                       # dots, dense at the rim
        q = np.random.default_rng(seed + 30)
        for j in range(3):                                                   # long cuts inside the band that follow its edge and run out
            o0 = bulge * (0.55 + 0.62 * j); t = (0.36 - 0.07 * j) * (1 + base / 40) * np.clip(np.sin(np.radians(az * q.integers(4, 8) + q.uniform(0, 360))) * 1.2 + 0.25 + 0.6 * np.sin(np.radians(az * q.integers(11, 19) + q.uniform(0, 360))), 0, 1.3); m = np.abs(d - (o0 + 0.5 * np.sin(np.radians(az * 13 + j * 70)))[None]) < t[None]; img[m] = np.clip(c * (1.62 - 0.07 * n) + 0.03, 0, 1)
        lip = (d > 0.42 * k ** 0.5) & (d < ((0.42 + 0.50 * np.clip(0.75 + 0.6 * np.sin(np.radians(az * 9 + seed * 37)), 0.15, 1.3)) * k ** 0.5)[None]); lit = np.ones((h, w, 1)) * rgb("#9d86ee") * (0.95 - 0.055 * n) * (1 - warm[..., None]) + rgb("#ffcf52") * warm[..., None]; img[lip] = lit[lip]
        img[np.abs(d) < 0.36 * k ** 0.5] = rgb("#0b0718")
        if n == 0:                                                           # rain under the lowest band, away from the break: cut strokes that lean with the wind
            lean = az[None] + 0.75 * E; f = lean / 2.6; i = np.floor(f).astype(int); on = nz.rand01(i, seed=77) > 0.45; top = e[None] - 0.4; m = (~up) & (E > 0.25) & (E < top) & on & (np.abs(f - i - 0.5) < 0.10) & (off > 78)[None]; img[m] = rgb("#a78ff0") * 0.85
    up_ = soften(img).reshape(H // 2, ss, W, ss, 3).mean((1, 3)); a2 = (np.arange(W) + 0.5) / W * 360; e2 = -(np.arange(H // 2) + 0.5) / (H // 2) * 90; low = far_sea(off_band(a2, band))[None] * (0.35 + 0.65 * smooth(-40, -8, e2))[:, None, None]
    out = np.concatenate([up_, np.broadcast_to(low, (H // 2, W, 3))]); Image.fromarray((np.clip(out, 0, 1) * 255 + 0.5).astype(np.uint8)).save(path, quality=94, subsampling=0)


if __name__ == "__main__":
    f = sys.argv[1]; os.makedirs(f, exist_ok=True); only = sys.argv[2:]
    for n, g in (("sea", sea), ("slate", slate), ("dazzle", dazzle), ("sheet", sheet)):
        if only and n not in only:
            continue
        d = g(); a = d["albedo"]
        if "alpha" in d:
            a = a * d["alpha"][..., None] + np.array([1.0, 0.0, 1.0]) * (1 - d["alpha"][..., None])
        Image.fromarray(np.uint8(np.clip(a, 0, 1) * 255)).save(os.path.join(f, n + ".png")); print(n, a.shape, np.round(d["albedo"].mean((0, 1)), 3))
    if not only or "sky" in only:
        sky(os.path.join(f, "sky.jpg"), 206.0)
