"""Painted pictures for GHOST TRAIN, all drawn here from polygons: peeling boards, giant fairground faces, the ride's scenes, the sky.
Zine rules: ink outline, few flat colors, halftone dots, paint that has come off. No words anywhere."""
import hashlib
import inspect
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from mapforge import noise as nz, texgen as tg

INK, BONE, GREEN, RED, VIOLET, WARM, TEAL, GOLD = "#0c0e13", "#e8dfc6", "#9fe52c", "#c02a1f", "#7a4fd6", "#ffbf62", "#1f6f6c", "#ffc229"


def rev():
    """Changes when any picture below changes, so the texture cache cannot serve an old one."""
    return hashlib.sha1(inspect.getsource(sys.modules[__name__]).encode()).hexdigest()[:10]


def _c(h, k=1.0):
    return tuple(int(min(255, 255 * v * k)) for v in tg.rgb(h))


class Sheet(object):
    """A drawing surface in units of 0..1 of its own width, drawn at three times the size."""

    def __init__(self, w, h, bg, ss=3):
        self.w, self.h, self.k = w, h, ss * w; self.im = Image.new("RGB", (w * ss, h * ss), _c(bg)); self.d = ImageDraw.Draw(self.im)

    def pts(self, p):
        return [(float(x) * self.k, float(y) * self.k) for x, y in p]

    def poly(self, p, fill, line=None, width=0.012):
        q = self.pts(p); self.d.polygon(q, fill=_c(fill))
        if line:
            self.d.line(q + q[:2], fill=_c(line), width=int(width * self.k), joint="curve")

    def oval(self, x, y, rx, ry, fill, line=None, width=0.012, turn=0.0):
        a = np.linspace(0, 2 * math.pi, 48, endpoint=False); c, s = math.cos(turn), math.sin(turn); u, v = np.cos(a) * rx, np.sin(a) * ry
        self.poly(np.stack([x + u * c - v * s, y + u * s + v * c], 1), fill, line, width)

    def line(self, p, fill, width):
        q = self.pts(p); self.d.line(q, fill=_c(fill), width=max(1, int(width * self.k)), joint="curve"); r = width * self.k / 2
        for x, y in (q[0], q[-1]):
            self.d.ellipse([x - r, y - r, x + r, y + r], fill=_c(fill))

    def dots(self, x0, y0, x1, y1, fill, pitch=0.02, r0=0.0, r1=0.5, axis="y", mask=None):
        """Halftone: dots that grow from r0 to r1 (in pitches) along the axis, staggered like newsprint."""
        rows = int((y1 - y0) / pitch) + 1
        for j in range(rows):
            y = y0 + (j + 0.5) * pitch
            for i in range(int((x1 - x0) / pitch) + 1):
                x = x0 + (i + 0.5 * (j % 2)) * pitch; u = (y - y0) / max(y1 - y0, 1e-6) if axis == "y" else (x - x0) / max(x1 - x0, 1e-6); r = pitch * (r0 + (r1 - r0) * u)
                if r > pitch * 0.06 and (mask is None or mask(x, y)):
                    self.d.ellipse([(x - r) * self.k, (y - r) * self.k, (x + r) * self.k, (y + r) * self.k], fill=_c(fill))

    def done(self):
        return np.asarray(self.im.resize((self.w, self.h), Image.LANCZOS), float) / 255.0


def wear(a, seed, amount=0.5, under="#2b2823"):
    """Flaking: paint comes off in curled islands that follow the boards, with a pale lip on one side, plus drips of rust."""
    h, w = a.shape[:2]; n = max(h, w); f = nz.tile_fbm(n, 5, 6, seed=seed, warp=0.8)[:h, :w] * 0.5 + 0.5; g = nz.tile_fbm(n, 22, 3, seed=seed + 5)[:h, :w] * 0.5 + 0.5; v = f * 0.7 + g * 0.3
    k = np.quantile(v, 1 - 0.34 * amount); off = tg.smooth(k, k + 0.02, v)[..., None]; lip = (tg.smooth(k - 0.035, k - 0.01, np.roll(v, 2, 0)) * (1 - off[..., 0]))[..., None]
    grime = 0.72 + 0.28 * np.clip(nz.tile_fbm(n, 3, 5, seed=seed + 9)[:h, :w] * 1.4 + 0.75, 0, 1)[..., None]; board = tg.rgb(under) * (0.7 + 0.7 * g[..., None])
    return np.clip((a * grime * (1 + 0.25 * lip)) * (1 - off) + board * off, 0, 1)


# ------------------------------------------------------------------------------------------------ boards everything is made of
def peel_boards(size=512, rev="", boards=8):
    """White-painted boards for every color of the fair: ink seams, a halftone shadow down one side of each board, paint that has come off in curls with an ink edge."""
    X, Y = nz.grid(size); c = X * boards; i = np.floor(c).astype(int); u = c - i; tone = 0.88 + 0.16 * nz.rand01(i, np.zeros_like(i), seed=3); a = np.ones((size, size, 3)) * tone[..., None]; q = 72
    g = np.hypot((X * q + 0.5 * (np.floor(Y * q) % 2)) % 1 - 0.5, (Y * q) % 1 - 0.5); a = np.where((g < 0.46 * tg.smooth(0.35, 0.95, u))[..., None], a * 0.66, a)
    f = nz.tile_fbm(size, 5, 5, seed=21, warp=0.8) * 0.5 + 0.5; k = np.quantile(f, 0.84); off = tg.smooth(k, k + 0.012, f)[..., None]; lip = tg.smooth(0.016, 0.004, np.abs(f - k))[..., None]; a = a * (1 - off) + (np.ones(3) * 0.40 * tone[..., None]) * off
    seam = tg.smooth(0.06, 0.035, np.minimum(u, 1 - u)); nail = np.zeros((size, size))
    for y in (0.12, 0.62):
        nail = np.maximum(nail, tg.smooth(0.0085, 0.006, np.hypot((u - 0.5) / boards, Y - y)))
    ink = np.maximum(np.maximum(seam, nail), lip[..., 0] * 0.8)[..., None]; a = a * (1 - ink * 0.88)
    return tg.out(a, tone - ink[..., 0], 0.8 * np.ones((size, size)))


def _cells(size, n, m, seed, jit=0.42):
    """Shells on a loose lattice that repeats: for every pixel the distance to its own center, to the edge with the neighbor (both in cells) and a number of its own."""
    r = np.random.default_rng(seed); J = r.uniform(-jit, jit, (m, n, 2)); X, Y = nz.grid(size); x, y = X * n, Y * m; i, j = np.floor(x).astype(int), np.floor(y).astype(int); f1 = np.full(X.shape, 9.0); f2 = f1.copy(); who = np.zeros(X.shape, int)
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            q = J[(j + b) % m, (i + a) % n]; d = np.hypot(x - (i + a + 0.5 + q[..., 0]), y - (j + b + 0.5 + q[..., 1])); k = d < f1; f2 = np.where(k, f1, np.minimum(f2, d)); f1 = np.where(k, d, f1); who = np.where(k, ((j + b) % m) * n + (i + a) % n, who)
    return f1, f2 - f1, who


def barnacles(size=512, rev=""):
    """Printed shells: every one a ring with a black mouth, in the colors of old rides, on weed green."""
    f, e, who = _cells(size, 7, 7, 6); r = np.random.default_rng(9); pal = np.array([tg.rgb(c) for c in ("#e8dcb8", "#e8dcb8", "#3f9a86", "#c8584a", "#8f7ac8", "#2a5a4c", "#2a5a4c", "#b8c86a")])[r.integers(0, 8, 49)][who]; big = r.uniform(0.34, 0.50, 49)[who]
    a = np.ones((size, size, 3)) * tg.rgb("#1f4a40"); X, Y = nz.grid(size); d = np.hypot((X * 64 + 0.5 * (np.floor(Y * 64) % 2)) % 1 - 0.5, (Y * 64) % 1 - 0.5); a = np.where((d < 0.30)[..., None], tg.rgb("#2f6a58"), a)
    k = tg.smooth(0.02, -0.02, f - big)[..., None]; a = a * (1 - k) + pal * k; shade = tg.smooth(0.55, 0.95, f / big)[..., None] * 0.35 * k; a = a * (1 - shade)
    ink = np.maximum(tg.smooth(0.045, 0.02, np.abs(f - big)), tg.smooth(0.15, 0.11, f))[..., None]; rib = (tg.smooth(0.05, 0.02, np.abs(f - big * 0.62)) * 0.5)[..., None] * k; a = a * (1 - np.maximum(ink, rib)) + tg.rgb(INK) * np.maximum(ink, rib)
    return tg.out(a, k[..., 0] - ink[..., 0], 0.9 * np.ones((size, size)))


def deck_print(size=1024, rev="", rows=8):
    """The pier's boards: old harlequin diamonds and stars painted right across them, the ink of every seam, nails, and here and there a knot that looks up."""
    X, Y = nz.grid(size); y = Y * rows; j = np.floor(y).astype(int); v = y - j; off = nz.rand01(j, j * 0, seed=4); x = (X + off) * 2; i = np.floor(x).astype(int); u = x - i; tone = 0.80 + 0.26 * nz.rand01(j, i % 2, seed=6)
    P, Q = (X * 2) % 1, (Y * 2) % 1; dia = np.abs(P - 0.5) + np.abs(Q - 0.5); star = dia < 0.13; wood = tg.rgb("#a98a62"); A = np.ones((size, size, 3)) * wood
    odd = ((np.floor(X * 2) + np.floor(Y * 2)) % 2)[..., None]; A = np.where((dia < 0.47)[..., None], tg.rgb("#8a4038") * odd + tg.rgb("#2f6e68") * (1 - odd), A); A = np.where((np.abs(dia - 0.40) < 0.012)[..., None], tg.rgb("#e8d4a4"), A); A = np.where(star[..., None], tg.rgb("#e8d4a4"), A)
    n = nz.tile_fbm(size, 7, 5, seed=31, warp=0.6) * 0.5 + 0.5; worn = tg.smooth(0.52, 0.56, n * 0.75 + 0.25 * nz.rand01(j, i % 2, seed=9))[..., None]; A = A * (1 - worn) + wood * worn; A = A * tone[..., None]
    grain = nz.tile_fbm(size, 3, 5, seed=12); gr = tg.smooth(0.10, 0.02, np.abs(((v * 3.2 + 1.3 * grain + 0.8 * nz.tile_fbm(size, 2, 2, seed=2)) % 1) - 0.5) - 0.0); A *= (1 - 0.22 * gr)[..., None]
    A *= (1 - 0.30 * tg.smooth(0.55, 1.0, v))[..., None]; seam = np.maximum(tg.smooth(0.075, 0.04, np.minimum(v, 1 - v)), tg.smooth(0.010, 0.005, np.minimum(u, 1 - u) * 1.0)); nail = np.zeros_like(v)
    for q in (0.03, 0.97):
        for w in (0.28, 0.72):
            nail = np.maximum(nail, tg.smooth(0.0085, 0.006, np.hypot((u - q) / 2, (v - w) / rows)))
    ink = np.maximum(seam, nail)
    for a, b in ((0.13, 1.5 / rows), (0.62, 4.5 / rows), (0.36, 6.5 / rows)):
        dx = (X - a + 0.5) % 1 - 0.5; dy = (Y - b + 0.5) % 1 - 0.5; q = np.hypot(dx * 0.72, dy); A = np.where((q < 0.030)[..., None], tg.rgb("#e8d4a4"), A); A = np.where((np.hypot(dx - 0.004, dy) < 0.015)[..., None], tg.rgb("#b8d850"), A)
        ink = np.maximum(ink, np.maximum(tg.smooth(0.0045, 0.0025, np.abs(q - 0.030)), tg.smooth(0.009, 0.007, np.hypot(dx - 0.004, dy))))
    A = A * (1 - ink[..., None]) + tg.rgb("#1c1418") * ink[..., None]; return tg.out(A, tone - seam, 0.85 * np.ones((size, size)))


def flat_paint(size=256, rev=""):
    n = tg.n01(size, 5, 5, 2); g = tg.n01(size, 40, 2, 3); return tg.out(np.ones((size, size, 3)) * (0.86 + 0.14 * n + 0.05 * (g - 0.5))[..., None], n, 0.9 * np.ones((size, size)))


def night_sea(size=1024, rev="", cols=4):
    """A stage sea: rows of painted paper fans, one behind the other, each with foam on its lip; here and there an eye."""
    X, Y = nz.grid(size); wx, wy = 0.012 * np.sin(2 * math.pi * (Y * 2 + 0.3)) + 0.02 * nz.tile_fbm(size, 3, 3, seed=5), 0.014 * np.sin(2 * math.pi * (X * 1 + 0.1)) + 0.02 * nz.tile_fbm(size, 3, 3, seed=6); x, y = (X + wx) * cols, (Y + wy) * cols * 3.0
    best = np.full(X.shape, -1); D = np.zeros(X.shape); CX = np.zeros(X.shape); CY = np.zeros(X.shape); rows = cols * 3; ID = np.zeros(X.shape, int); done = np.zeros(X.shape, bool); j0 = np.floor(y).astype(int)
    for d in (2, 1, 0, -1):                                                  # nearest row first: rows stand 1/3 of a fan apart, y runs down the picture
        j = j0 + d; o = 0.5 * (j % 2); i = np.floor(x - o).astype(int); dx = x - o - i - 0.5; dy = (j - y) / 3.0; r = np.hypot(dx, dy) * 2; hit = (~done) & (dy >= -0.0) & (r < 1.0); D = np.where(hit, r, D); CX = np.where(hit, dx, CX); CY = np.where(hit, dy, CY); ID = np.where(hit, (j % rows) * cols + i % cols, ID); done |= hit
    rr = np.random.default_rng(8); kind = rr.integers(0, 5, rows * cols)[ID]; tone = rr.uniform(0.82, 1.18, rows * cols)[ID]; a = tg.rgb("#0e3a42") * np.ones((size, size, 3)); c1 = np.array([tg.rgb(c) for c in ("#14505a", "#14505a", "#1a5f5c", "#183f5c", "#2a3a62")])[kind]; c2 = np.array([tg.rgb(c) for c in ("#1f7a7c", "#23868a", "#2a927e", "#2a6a8a", "#4a5a94")])[kind]
    a = np.where((D < 0.90)[..., None], c1, tg.rgb("#cfe8d0") * 0.92); a = np.where(((D < 0.74) & (D > 0.58))[..., None], c2, a); a = np.where(((D < 0.42) & (D > 0.26))[..., None], c2, a); q = 88; g = np.hypot((X * q + 0.5 * (np.floor(Y * q) % 2)) % 1 - 0.5, (Y * q) % 1 - 0.5); a = np.where(((g < 0.40 * tg.smooth(0.15, 0.9, D)) & (D < 0.58))[..., None], a * 0.55 + c2 * 0.35, a)
    nick = np.sin(np.arctan2(CX, CY + 1e-6) * 17 + ID * 2.0) > 0.72; a = np.where(((D > 0.90) & nick)[..., None], c1, a); a = a * tone[..., None]; ink = np.maximum(tg.smooth(0.035, 0.018, np.abs(D - 0.985)), tg.smooth(0.030, 0.014, np.abs(D - 0.895)))
    eye = np.isin(ID, (5, 19, 30, 43)) & (D < 0.40); a = np.where(eye[..., None], tg.rgb("#e8f0c8"), a); a = np.where((eye & (np.hypot(CX * 2 - 0.05, CY * 2 - 0.16) < 0.17))[..., None], tg.rgb("#b8d850"), a); ink = np.maximum(ink, (np.isin(ID, (5, 19, 30, 43)) & ((np.abs(D - 0.40) < 0.03) | (np.hypot(CX * 2 - 0.05, CY * 2 - 0.16) < 0.08))) * 1.0)
    a = a * (1 - ink[..., None]) + tg.rgb("#061820") * ink[..., None]; return tg.out(np.clip(a, 0, 1), 1 - D * 0.6, 0.34 * np.ones((size, size)))


def mirror_glass(size=512, rev=""):
    """What a hall of mirrors shows: bulbs and candy stripes running away into the glass, bent."""
    X, Y = nz.grid(size); w = X + 0.035 * np.sin(Y * 2 * math.pi * 2) + 0.02 * np.sin(Y * 2 * math.pi * 5 + 1); a = tg.ramp(np.abs(((w * 2) % 1) * 2 - 1), [(0, "#cfe8ee"), (0.25, "#5f8fa8"), (0.6, "#1c2f4a"), (1, "#0d1422")])
    for k in range(5):                                                       # frames inside frames
        q = 0.45 * 0.62 ** k; d = np.maximum(np.abs(((w * 2) % 1) - 0.5) * 1.0, np.abs(Y - 0.5)); e = 1 - tg.smooth(0.0, 0.012 + 0.01 / (k + 1), np.abs(d - q)); col = tg.rgb((RED, BONE, VIOLET, WARM, GREEN)[k]); a = a * (1 - e[..., None]) + col * e[..., None]
    gl = tg.smooth(0.93, 1.0, np.sin((X + Y * 0.6) * 2 * math.pi * 2) * 0.5 + 0.5)[..., None]; a = a * (1 - 0.5 * gl) + 0.5 * gl; crack = tg._cracks(size, 5, 5, 0.006)[..., None]
    return tg.out(a * (1 - 0.6 * crack), a.mean(2), 0.2 * np.ones((size, size)))


# ------------------------------------------------------------------------------------------------ the painters' faces
def _eye(s, x, y, rx, ry, turn, iris=RED, look=(0, 0.1)):
    s.oval(x, y, rx * 1.28, ry * 1.32, INK, turn=turn); s.oval(x, y, rx, ry, BONE, turn=turn); r = min(rx, ry) * 0.62; s.oval(x + look[0] * rx, y + look[1] * ry, r, r, iris, INK, 0.008); s.oval(x + look[0] * rx, y + look[1] * ry, r * 0.45, r * 0.45, INK); s.oval(x + look[0] * rx - r * 0.4, y + look[1] * ry - r * 0.45, r * 0.2, r * 0.2, "#ffffff")


def _grin(s, x, y, w, h, bow, n=9, gum=RED, teeth=BONE, sharp=False):
    """A mouth from corner to corner: bow > 0 smiles. Teeth meet along the middle."""
    u = np.linspace(-1, 1, 25); mid = y - bow * u ** 2; lip = h * np.sqrt(np.clip(1 - np.abs(u) ** 2.6, 0, 1)); up, dn = np.stack([x + u * w, mid - lip * 0.75], 1), np.stack([x + u * w, mid + lip], 1)
    s.poly(np.concatenate([up, dn[::-1]]), INK, INK, 0.03); q = 0.86; s.poly(np.concatenate([np.stack([x + u * w * 0.96, mid - lip * 0.75 * q], 1), np.stack([x + u * w * 0.96, mid + lip * q], 1)[::-1]]), gum)
    f = lambda v: np.interp(v, u, mid)  # noqa: E731
    g = lambda v: np.interp(v, u, lip)  # noqa: E731
    for k in range(n):
        a, b = -0.93 + 1.86 * k / n + 0.012, -0.93 + 1.86 * (k + 1) / n - 0.012; m = (a + b) / 2
        for sg, top in ((-1, 0.75), (1, 1.0)):
            root = sg * q * top; tip = sg * (0.12 if not sharp else 0.0); s.poly([(x + a * w, f(a) + g(a) * root), (x + b * w, f(b) + g(b) * root)] + ([(x + m * w, f(m) + g(m) * tip * 0.4)] if sharp else [(x + (b - 0.01) * w, f(b) + g(b) * tip), (x + (a + 0.01) * w, f(a) + g(a) * tip)]), teeth, INK, 0.006)


def _burst(s, x, y, r, a, b, n=18):
    for k in range(n):
        q0, q1 = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n; s.poly([(x, y), (x + r * math.cos(q0), y + r * math.sin(q0)), (x + r * math.cos(q1), y + r * math.sin(q1))], a if k % 2 else b)


def face_moon(n):
    s = Sheet(n, n, TEAL); _burst(s, 0.5, 0.5, 1.0, "#154a4c", TEAL, 20); s.oval(0.5, 0.5, 0.44, 0.44, INK); s.oval(0.5, 0.5, 0.42, 0.42, BONE); inside = lambda x, y: (x - 0.5) ** 2 + (y - 0.5) ** 2 < 0.41 ** 2  # noqa: E731
    s.dots(0.5, 0.08, 0.94, 0.94, "#8a836c", 0.026, 0.0, 0.62, "x", inside); _eye(s, 0.34, 0.38, 0.09, 0.075, -0.2, VIOLET, (0.25, 0.15)); _eye(s, 0.66, 0.38, 0.09, 0.075, 0.2, VIOLET, (-0.25, 0.15))
    s.line([(0.21, 0.30), (0.33, 0.25), (0.44, 0.31)], INK, 0.03); s.line([(0.79, 0.30), (0.67, 0.25), (0.56, 0.31)], INK, 0.03); s.poly([(0.5, 0.44), (0.56, 0.56), (0.46, 0.55)], "#c9bd9c", INK, 0.012); _grin(s, 0.5, 0.72, 0.29, 0.11, 0.12, 10)
    return s.done()


def face_cat(n):
    s = Sheet(n, n, INK); s.dots(0, 0, 1, 1, "#3a2a6c", 0.03, 0.1, 0.5); s.poly([(0.10, 0.02), (0.44, 0.24), (0.16, 0.46)], GREEN, INK, 0.03); s.poly([(0.90, 0.02), (0.56, 0.24), (0.84, 0.46)], GREEN, INK, 0.03); s.poly([(0.17, 0.12), (0.34, 0.25), (0.20, 0.35)], INK); s.poly([(0.83, 0.12), (0.66, 0.25), (0.80, 0.35)], INK)
    s.oval(0.5, 0.58, 0.41, 0.40, GREEN, INK, 0.03); s.dots(0.08, 0.3, 0.92, 0.98, "#356010", 0.026, 0.0, 0.62, "y", lambda x, y: ((x - 0.5) / 0.40) ** 2 + ((y - 0.58) / 0.39) ** 2 < 1)
    _eye(s, 0.33, 0.47, 0.105, 0.07, 0.42, WARM, (0.2, 0)); _eye(s, 0.67, 0.47, 0.105, 0.07, -0.42, WARM, (-0.2, 0)); s.poly([(0.44, 0.58), (0.56, 0.58), (0.5, 0.65)], INK); _grin(s, 0.5, 0.80, 0.33, 0.12, 0.09, 8, sharp=True)
    return s.done()


def face_clown(n):
    s = Sheet(n, n, "#7c1a16"); _burst(s, 0.5, 0.55, 1.0, RED, "#7c1a16", 16)
    for sx in (-1, 1):
        for k, (x, y, r) in enumerate(((0.36, 0.30, 0.15), (0.43, 0.46, 0.13), (0.33, 0.16, 0.12))):
            s.oval(0.5 + sx * x, y + 0.05, r, r, INK); s.oval(0.5 + sx * x, y + 0.05, r - 0.022, r - 0.022, VIOLET)
    s.oval(0.5, 0.44, 0.33, 0.36, BONE, INK, 0.028); s.poly([(0.27, 0.60), (0.73, 0.60), (0.68, 0.90), (0.32, 0.90)], BONE, INK, 0.028); s.oval(0.5, 0.50, 0.31, 0.32, BONE); s.dots(0.5, 0.1, 0.84, 0.88, "#8f8570", 0.025, 0.0, 0.6, "x", lambda x, y: ((x - 0.5) / 0.31) ** 2 + ((y - 0.48) / 0.36) ** 2 < 1)
    for sx in (-1, 1):
        s.oval(0.5 + sx * 0.145, 0.40, 0.10, 0.115, INK); s.oval(0.5 + sx * 0.145, 0.42, 0.033, 0.033, GREEN); s.poly([(0.5 + sx * 0.145 - 0.03, 0.26), (0.5 + sx * 0.145 + 0.03, 0.26), (0.5 + sx * 0.145, 0.12)], RED, INK, 0.01)
    s.oval(0.5, 0.56, 0.07, 0.07, RED, INK, 0.018); s.oval(0.475, 0.535, 0.018, 0.018, "#ffd0c0"); _grin(s, 0.5, 0.76, 0.24, 0.09, 0.05, 8, INK)
    return s.done()


def face_squid(n):
    s = Sheet(n, n, "#1a1430"); s.dots(0, 0, 1, 1, "#2c5a60", 0.034, 0.5, 0.05)
    for k in range(8):
        x = 0.14 + 0.103 * k; y = np.linspace(0.62, 1.0, 12); p = np.stack([x + 0.05 * np.sin(y * 17 + k * 1.7) + (x - 0.5) * (y - 0.6) * 0.8, y], 1); s.line(p, INK, 0.085); s.line(p, VIOLET, 0.055)
    s.oval(0.5, 0.42, 0.37, 0.34, VIOLET, INK, 0.03); s.dots(0.12, 0.3, 0.88, 0.78, "#38207c", 0.026, 0.0, 0.6, "y", lambda x, y: ((x - 0.5) / 0.36) ** 2 + ((y - 0.42) / 0.33) ** 2 < 1)
    s.poly([(0.26, 0.14), (0.74, 0.14), (0.74, 0.19), (0.26, 0.19)], INK); s.poly([(0.34, 0.0), (0.66, 0.0), (0.66, 0.15), (0.34, 0.15)], INK); s.poly([(0.34, 0.10), (0.66, 0.10), (0.66, 0.135), (0.34, 0.135)], RED)
    _eye(s, 0.34, 0.40, 0.10, 0.10, 0, GREEN, (0.3, 0.2)); _eye(s, 0.66, 0.36, 0.13, 0.13, 0, GREEN, (-0.3, 0.2)); _grin(s, 0.5, 0.61, 0.20, 0.06, 0.05, 7)
    return s.done()


def _halftone(n, a=BONE, b=INK):
    s = Sheet(n, n, a); s.dots(-0.05, 0, 1.05, 1, b, 0.0625, 0.05, 0.62); return s.done()


def _pod(n, k):
    base = (VIOLET, "#d8472a", "#2f8f86", VIOLET)[k]; s = Sheet(n, n, base); s.dots(0, 0.3, 1, 1, INK, 0.05, 0.0, 0.5)
    if k % 2:
        s.oval(0.31, 0.38, 0.13, 0.16, INK); s.oval(0.69, 0.38, 0.13, 0.16, INK); s.oval(0.33, 0.40, 0.05, 0.05, WARM); s.oval(0.67, 0.40, 0.05, 0.05, WARM); s.oval(0.5, 0.74, 0.15, 0.17, INK); s.oval(0.5, 0.82, 0.09, 0.07, RED)
    else:
        _eye(s, 0.31, 0.37, 0.12, 0.10, 0.35, RED); _eye(s, 0.69, 0.37, 0.12, 0.10, -0.35, RED); _grin(s, 0.5, 0.74, 0.34, 0.14, 0.11, 7, sharp=k == 2)
    return s.done()


def _stall(w, h, k):
    """A stall's back wall: shelves of prizes, or a target board, or ducks in a row."""
    s = Sheet(w, h, (("#5a1c1a", "#17424a", "#3a2a62", "#4a3418")[k])); H = h / w
    for i in range(0, 12, 2):
        s.poly([(i / 12, 0), ((i + 1) / 12, 0), ((i + 1) / 12, H), (i / 12, H)], (RED, TEAL, VIOLET, "#7a5a20")[k])
    if k == 0:
        for i in range(3):
            x = 0.19 + 0.31 * i
            for r, c in ((0.135, INK), (0.12, BONE), (0.085, RED), (0.05, BONE), (0.022, INK)):
                s.oval(x, H * 0.52, r, r, c)
    elif k == 1:
        for i in range(5):
            x = 0.12 + 0.19 * i; y = H * (0.60 + 0.06 * (i % 2)); s.oval(x, y, 0.075, 0.05, GOLD, INK, 0.008); s.oval(x + 0.055, y - 0.06, 0.036, 0.036, GOLD, INK, 0.008); s.poly([(x + 0.085, y - 0.065), (x + 0.12, y - 0.05), (x + 0.085, y - 0.04)], RED); s.oval(x + 0.062, y - 0.068, 0.009, 0.009, INK)
        s.poly([(0, H * 0.78), (1, H * 0.78), (1, H), (0, H)], "#0f2f3a")
    elif k == 2:
        for j in range(2):
            s.poly([(0, H * (0.46 + 0.42 * j)), (1, H * (0.46 + 0.42 * j)), (1, H * (0.52 + 0.42 * j)), (0, H * (0.52 + 0.42 * j))], INK)
            for i in range(7):
                x = 0.08 + 0.14 * i; y = H * (0.30 + 0.42 * j); c = (BONE, GREEN, RED, "#e8a0b0")[(i + 2 * j) % 4]; s.oval(x, y, 0.045, 0.055, c, INK, 0.007); s.oval(x - 0.016, y - 0.01, 0.009, 0.012, INK); s.oval(x + 0.016, y - 0.01, 0.009, 0.012, INK); s.oval(x, y + 0.022, 0.012, 0.009, INK)
    else:
        for i in range(9):
            for j in range(3):
                s.oval(0.06 + 0.11 * i + 0.055 * (j % 2), H * (0.24 + 0.26 * j), 0.034, 0.034, (RED, BONE, GREEN, WARM, VIOLET)[(i * 2 + j) % 5], INK, 0.007)
    return s.done()


def _jelly(n):
    """A jellyfish that has died and does not mind: bell, two holes, ribbons. Black all round, so it can be cut out."""
    s = Sheet(n, n, INK)
    for k in range(7):
        y = np.linspace(0.42, 0.97 - 0.10 * abs(k - 3) / 3, 16); x = 0.20 + 0.10 * k + 0.035 * np.sin(y * 15 + k * 1.9); s.line(list(zip(x, y)), (BONE, "#7af0d8", BONE)[k % 3], 0.036)
    a = np.linspace(math.pi, 2 * math.pi, 24); s.poly([(0.5 + 0.40 * math.cos(q), 0.44 + 0.38 * math.sin(q)) for q in a] + [(0.90 - 0.08 * q, 0.50 if q % 2 else 0.43) for q in range(11)], BONE, INK, 0.02); s.dots(0.55, 0.10, 0.9, 0.46, "#5fc8b8", 0.036, 0.05, 0.6, "x", lambda x, y: ((x - 0.5) / 0.38) ** 2 + ((y - 0.44) / 0.36) ** 2 < 1)
    for q in (-1, 1):
        s.oval(0.5 + q * 0.14, 0.29, 0.065, 0.09, INK, turn=q * 0.25)
    s.oval(0.5, 0.41, 0.045, 0.03, INK); return s.done()


def painted(size=2048, rev=""):
    """The picture atlas, in 32 x 32 units: four faces of 12, four pod faces, four stall backs, halftone, stripes."""
    u = size // 32; A = np.zeros((size, size, 3)) + tg.rgb(INK)

    def put(x, y, im, seed, amount=0.5):
        h, w = im.shape[:2]; A[y * u:y * u + h, x * u:x * u + w] = wear(im, seed, amount)
    for k, f in enumerate((face_moon, face_cat, face_clown, face_squid)):
        put((0, 12, 0, 12)[k], (0, 0, 12, 12)[k], f(12 * u), 31 + k, 0.36)
    for k in range(4):
        put(24, 8 * k, _pod(8 * u, k), 41 + k, 0.2)
    for k in range(3):
        put(8 * k, 24, _stall(8 * u, 4 * u, k), 51 + k, 0.4)
    put(0, 28, _halftone(4 * u), 61, 0.0); s = Sheet(8 * u, 4 * u, BONE)
    for i in range(0, 8, 2):
        s.poly([(i / 8, 0), ((i + 1) / 8, 0), ((i + 1) / 8, 1), (i / 8, 1)], RED)
    put(4, 28, s.done(), 62, 0.45); put(12, 28, _stall(8 * u, 4 * u, 3), 63, 0.4)
    put(20, 28, _jelly(4 * u), 64, 0.0)
    return tg.out(A, A.mean(2), 0.85 * np.ones((size, size)))


PM = 60.0                                                                     # metres the whole atlas stands for (its tile), so distance picks sensible mip levels


def cell(name):
    """(u0, v0, u1, v1) of a picture in the atlas; v runs up."""
    k = dict(moon=(0, 0, 12, 12), cat=(12, 0, 24, 12), clown=(0, 12, 12, 24), squid=(12, 12, 24, 24), pod0=(24, 0, 32, 8), pod1=(24, 8, 32, 16), pod2=(24, 16, 32, 24), pod3=(24, 24, 32, 32), stall0=(0, 24, 8, 28), stall1=(8, 24, 16, 28), stall2=(16, 24, 24, 28), stall3=(12, 28, 20, 32), jelly=(20, 28, 24, 32), dots=(0, 28, 4, 32), stripes=(4, 28, 12, 32))[name]; e = 0.06
    return tuple(q * PM for q in ((k[0] + e) / 32, 1 - (k[3] - e) / 32, (k[2] - e) / 32, 1 - (k[1] + e) / 32))


# ------------------------------------------------------------------------------------------------ the scenes inside the ride (four rows of 4 : 1)
def _spook(s, x, y, r, c=BONE, mouth=True):
    a = np.linspace(math.pi, 2 * math.pi, 14); hem = [(x + r * (1 - 2 * k / 8), y + r * (1.7 if k % 2 else 1.35)) for k in range(9)]; s.poly(list(zip(x + r * np.cos(a), y + r * np.sin(a))) + hem, c, INK, 0.004); s.oval(x - r * 0.35, y - r * 0.1, r * 0.17, r * 0.27, INK); s.oval(x + r * 0.35, y - r * 0.1, r * 0.17, r * 0.27, INK)
    if mouth:
        s.oval(x, y + r * 0.55, r * 0.2, r * 0.32, INK)


def _skel(s, x, y, k, c, lean=0.0, guitar=None):
    """A skeleton of height about 1.9 k standing on y, playing something."""
    P = lambda a, b: (x + (a + lean * b) * k, y - b * k)  # noqa: E731
    for a in (-1, 1):
        s.line([P(a * 0.08, 0.75), P(a * 0.22, 0.4), P(a * 0.2, 0.02), P(a * 0.32, 0.0)], c, 0.05 * k)
    s.line([P(0, 0.75), P(0, 1.45)], c, 0.05 * k)
    for j in range(4):
        q = 1.02 + 0.12 * j; w = 0.17 + 0.03 * j; s.line([P(-w, q - 0.05), P(0, q), P(w, q - 0.05)], c, 0.035 * k)
    s.line([P(-0.12, 0.76), P(0.12, 0.76)], c, 0.09 * k); s.oval(*P(0, 1.68), 0.17 * k, 0.19 * k, c); s.poly([P(-0.1, 1.56), P(0.1, 1.56), P(0.08, 1.43), P(-0.08, 1.43)], c); s.oval(*P(-0.07, 1.69), 0.045 * k, 0.055 * k, INK); s.oval(*P(0.07, 1.69), 0.045 * k, 0.055 * k, INK); s.line([P(-0.07, 1.5), P(0.07, 1.5)], INK, 0.015 * k)
    if guitar:
        s.poly([P(-0.35, 0.72), P(-0.1, 0.70), P(0.02, 0.84), P(0.0, 1.06), P(-0.14, 1.12), P(-0.38, 1.02), P(-0.30, 0.88)], guitar, INK, 0.004); s.line([P(-0.08, 0.95), P(0.72, 1.32)], INK, 0.05 * k); s.line([P(-0.08, 0.95), P(0.72, 1.32)], c, 0.025 * k); s.line([P(-0.24, 1.38), P(-0.42, 1.08), P(-0.16, 0.92)], c, 0.04 * k); s.line([P(0.24, 1.38), P(0.52, 1.14), P(0.46, 1.2)], c, 0.04 * k)
    else:
        s.line([P(-0.24, 1.38), P(-0.5, 1.55), P(-0.42, 1.9)], c, 0.04 * k); s.line([P(0.24, 1.38), P(0.5, 1.55), P(0.42, 1.9)], c, 0.04 * k)


def ride_scenes(size=1024, rev=""):
    w, h = size, size // 4; rng = np.random.default_rng(12); rows = []
    s = Sheet(w, h, "#1b1038"); s.dots(0, 0, 1, 0.25, "#47309a", 0.0125, 0.55, 0.05); s.oval(0.74, 0.08, 0.055, 0.055, WARM); s.dots(0.68, 0.02, 0.8, 0.14, "#c87a28", 0.008, 0, 0.6, "x", lambda x, y: (x - 0.74) ** 2 + (y - 0.08) ** 2 < 0.053 ** 2)          # the churchyard
    x = np.linspace(0, 1, 60); s.poly([(0, 0.25)] + list(zip(x, 0.185 + 0.02 * np.sin(x * 17) + 0.012 * np.sin(x * 41))) + [(1, 0.25)], "#0f2a1a")
    for k in range(13):
        q = 0.03 + k * 0.076 + rng.uniform(-0.01, 0.01); r = rng.uniform(0.012, 0.018); y = 0.20 + rng.uniform(0, 0.02); a = np.linspace(math.pi, 2 * math.pi, 9); le = rng.uniform(-0.25, 0.25); s.poly([(q + r * math.cos(v) + le * 0.04, y - 0.035 + r * math.sin(v)) for v in a] + [(q + r, y + 0.02), (q - r, y + 0.02)], "#8f9a86", INK, 0.004)
    for q, y, r in ((0.12, 0.09, 0.034), (0.33, 0.12, 0.028), (0.52, 0.075, 0.042), (0.90, 0.11, 0.032)):
        _spook(s, q, y, r)
    for q, y in ((0.22, 0.05), (0.43, 0.04), (0.64, 0.05), (0.83, 0.045)):
        s.poly([(q, y + 0.008), (q + 0.012, y - 0.008), (q + 0.022, y), (q + 0.034, y - 0.004), (q + 0.022, y + 0.012), (q + 0.010, y + 0.008), (q, y + 0.016), (q - 0.010, y + 0.008), (q - 0.022, y + 0.012), (q - 0.034, y - 0.004), (q - 0.022, y), (q - 0.012, y - 0.008)], INK)
    rows.append(s.done()); s = Sheet(w, h, "#062b33"); s.dots(0, 0, 1, 0.25, "#0f6470", 0.0125, 0.6, 0.1)                                                  # the deep
    s.poly([(0.60, 0.20), (0.64, 0.10), (0.88, 0.13), (0.92, 0.20)], INK); s.line([(0.70, 0.12), (0.68, 0.02)], INK, 0.008); s.line([(0.79, 0.125), (0.80, 0.035)], INK, 0.008); s.poly([(0.68, 0.03), (0.735, 0.085), (0.695, 0.10)], "#6d2018"); s.poly([(0.80, 0.045), (0.85, 0.095), (0.80, 0.11)], "#6d2018")
    for k in range(7):
        y = np.linspace(0.26, rng.uniform(0.03, 0.09), 26); b = 0.05 + 0.085 * k; q = b + 0.028 * np.sin(y * 34 + k * 1.3) * (1.2 - y * 3)
        for col, wd in ((INK, 1.45), (GREEN, 1.0)):
            for i in range(25):
                s.line([(q[i], y[i]), (q[i + 1], y[i + 1])], col, wd * (0.022 * (1 - i / 27)))
        for i in range(1, 24, 2):
            s.oval(q[i] + 0.004, y[i], 0.0032 * (1.3 - i / 25), 0.0032 * (1.3 - i / 25), "#2f5a10")
    for q, y in ((0.70, 0.225), (0.93, 0.07), (0.56, 0.05)):
        s.line([(q - 0.03, y), (q + 0.02, y)], BONE, 0.004); s.poly([(q + 0.02, y - 0.012), (q + 0.045, y), (q + 0.02, y + 0.012)], BONE); s.oval(q + 0.028, y - 0.003, 0.003, 0.003, INK); s.poly([(q - 0.03, y), (q - 0.045, y - 0.012), (q - 0.045, y + 0.012)], BONE)
        for i in range(4):
            s.line([(q - 0.02 + i * 0.01, y - 0.009), (q - 0.02 + i * 0.01, y + 0.009)], BONE, 0.003)
    rows.append(s.done()); s = Sheet(w, h, "#120a14"); s.dots(0, 0, 1, 0.25, "#4a1440", 0.0125, 0.05, 0.6)                                                  # the wood that looks back
    def tree(x0, y0, a, L, wd, dep):
        x1, y1 = x0 + L * math.cos(a), y0 - L * math.sin(a); s.line([(x0, y0), (x1, y1)], "#c9bfa6" if dep > 1 else "#8f8670", wd)
        if dep:
            for q in (-1, 1):
                tree(x1, y1, a + q * rng.uniform(0.3, 0.75), L * rng.uniform(0.6, 0.78), wd * 0.6, dep - 1)
    for k in range(8):
        tree(0.05 + 0.128 * k + rng.uniform(-0.02, 0.02), 0.26, math.pi / 2 + rng.uniform(-0.15, 0.15), 0.075, 0.013, 4)
    for k in range(16):
        q, y, r = 0.03 + 0.0625 * k + rng.uniform(-0.01, 0.01), rng.uniform(0.05, 0.2), rng.uniform(0.007, 0.014); c = (WARM, GREEN, "#ff5a2a")[k % 3]
        for a in (-1, 1):
            s.oval(q + a * r * 1.25, y, r, r * 0.8, c, INK, 0.003, turn=a * -0.4); s.oval(q + a * r * 1.1, y, r * 0.25, r * 0.6, INK)
    rows.append(s.done()); s = Sheet(w, h, "#7a1a14"); _burst(s, 0.5, 0.30, 0.8, "#d8472a", "#7a1a14", 44); s.oval(0.5, 0.30, 0.16, 0.16, WARM); s.dots(0.32, 0.14, 0.68, 0.25, "#d8472a", 0.011, 0, 0.6, "y", lambda x, y: (x - 0.5) ** 2 + (y - 0.3) ** 2 < 0.158 ** 2)       # the band
    x = np.linspace(0, 1, 90); s.poly([(0, 0.25)] + list(zip(x, 0.205 - 0.014 * np.abs(np.sin(x * 29)))) + [(1, 0.25)], TEAL, BONE, 0.005)
    for q, k, g, le in ((0.14, 0.105, GREEN, 0.1), (0.36, 0.115, VIOLET, -0.12), (0.645, 0.115, BONE, 0.12), (0.87, 0.105, GREEN, -0.1)):
        s.poly([(q - 0.075, 0.222), (q + 0.085, 0.206), (q + 0.075, 0.222), (q - 0.06, 0.234)], BONE, INK, 0.004); _skel(s, q, 0.216, k, INK, le); _skel(s, q - 0.002, 0.214, k, "#fff4d8", le, g)
    s.oval(0.5, 0.185, 0.030, 0.030, INK); s.oval(0.5, 0.185, 0.026, 0.026, BONE); s.oval(0.46, 0.165, 0.016, 0.012, RED, INK, 0.003); s.oval(0.54, 0.165, 0.016, 0.012, RED, INK, 0.003); _skel(s, 0.5, 0.19, 0.085, "#fff4d8", 0)
    rows.append(s.done()); A = np.concatenate([wear(r, 71 + k, 0.14) for k, r in enumerate(rows)])
    return tg.out(A, A.mean(2), 0.85 * np.ones((size, size)))


# ------------------------------------------------------------------------------------------------ things with holes: railing, bunting, net
def holes(size=512, rev=""):
    """Upper half: a railing that repeats sideways. Lower half: bunting on a string."""
    n = size; X, Y = nz.grid(n); a = np.zeros((n, n)); c = np.zeros((n, n, 3)) + tg.rgb("#8f8a78"); y = Y * 2; up = y < 1
    u = (X * 4) % 1; bars = (np.abs(y - 0.08) < 0.05) | (np.abs(y - 0.90) < 0.045) | (np.abs(u - 0.5) < 0.035) | (np.abs(np.abs(u - 0.5) - (y - 0.1) * 0.5) < 0.026) | (np.abs(np.abs(u - 0.5) - (0.9 - y) * 0.5) < 0.026); a[up & bars] = 1
    y = Y * 2 - 1; k = np.floor(X * 8).astype(int); u = X * 8 - k; tri = (~up) & (y > 0.08) & (np.abs(u - 0.5) < 0.42 * (1 - (y - 0.08) / 0.8)); cord = (~up) & (np.abs(y - 0.06) < 0.045); a[tri | cord] = 1
    for i, h in enumerate((RED, BONE, GREEN, VIOLET, WARM, BONE, RED, TEAL)):
        c[tri & (k == i)] = tg.rgb(h)
    c = c * (0.6 + 0.4 * tg.n01(n, 6, 4, 3))[..., None]
    return tg.out(c, a, 0.8 * np.ones((n, n)), alpha=a)


# ------------------------------------------------------------------------------------------------ the sky
def ghost_train(moon_az, K=2):
    """The clouds, drawn flat in degrees: a steam engine with a skull for a face and eleven wagons that ride right round the horizon toward the moon. Returns masks (paper, shade, ink, light) of the panorama."""
    W, H = 2048 * K, 1024 * K; g = W / 360.0; L = {k: Image.new("L", (W, H), 0) for k in ("paper", "shade", "ink", "light")}; D = {k: ImageDraw.Draw(v) for k, v in L.items()}; rng = np.random.default_rng(14)

    def P(p):
        return [((x % 360 if False else x) * g, (90 - y) * g) for x, y in p]

    def poly(k, p, v=255):
        for o in (-360, 0, 360):
            D[k].polygon(P([(x + o, y) for x, y in p]), fill=v)

    def disc(k, x, y, r, v=255, sq=1.0):
        poly(k, [(x + r * math.cos(a), y + sq * r * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 40, endpoint=False)], v)

    def stroke(p, w, k="ink", v=255):
        for o in (-360, 0, 360):
            D[k].line(P([(x + o, y) for x, y in p]), fill=v, width=max(1, int(w * g)), joint="curve")

    def puff(circles, lift=0.30, w=0.34):
        """A body of cloud: its circles once in ink, a little larger, then in paper, then the shaded part below."""
        for x, y, r in circles:
            disc("ink", x, y, r + w)
        for x, y, r in circles:
            disc("ink", x, y, r, 0); disc("paper", x, y, r); disc("light", x, y, r, 0)
        for x, y, r in circles:
            disc("shade", x, y, r)
        for x, y, r in circles:
            disc("shade", x - r * 0.10, y + r * lift, r * 0.96, 0)

    def ghost(x, y, r):
        """A passenger in a window: a round head and two holes."""
        poly("light", [(x + r * 0.8 * math.cos(a), y + r * 0.2 + r * 0.8 * math.sin(a)) for a in np.linspace(0, math.pi, 14)] + [(x - r * 0.8, y - r), (x - r * 0.4, y - r * 0.7), (x, y - r), (x + r * 0.4, y - r * 0.7), (x + r * 0.8, y - r)], 200)
        for q in (-1, 1):
            disc("light", x + q * r * 0.32, y + r * 0.35, r * 0.20, 0, 1.4)
        disc("light", x, y - r * 0.22, r * 0.17, 0, 1.3)

    y0 = 9.5; x = moon_az - 360 + 19.0                                       # the engine's nose, a little to the right of the moon; it drives to the left
    for k in range(9):                                                       # its smoke streams back over the wagons, and thins
        q = x + 10 + 7.5 * k; r = 3.4 - 0.22 * k; puff([(q + rng.uniform(-1, 1), 27.5 + 1.1 * k ** 0.8 + rng.uniform(-0.7, 0.7), r), (q + 2.6, 28.4 + 1.1 * k ** 0.8, r * 0.7), (q - 2.4, 27.2 + 1.1 * k ** 0.8, r * 0.6)])
        if k in (1, 4):
            for e in (-1, 1):
                disc("ink", q + e * r * 0.36, 28.0 + 1.1 * k ** 0.8, r * 0.18, sq=1.5)
            disc("ink", q, 26.6 + 1.1 * k ** 0.8, r * 0.16, sq=1.3)
    puff([(x + 7.2, 23.0, 2.4), (x + 6.6, 21, 1.7)]); b = [(x + 3 + 2.6 * i, y0 + 6.6 + 0.5 * math.sin(i * 1.7), 5.0) for i in range(8)]; puff(b); puff([(x + 22, y0 + 7.5, 5.4), (x + 26, y0 + 7.5, 5.4), (x + 22, y0 + 12.5, 4.4), (x + 26, y0 + 12.5, 4.4)])
    poly("light", [(x + 20.4, y0 + 10), (x + 27.4, y0 + 10), (x + 27.4, y0 + 15), (x + 20.4, y0 + 15)], 255); ghost(x + 23.9, y0 + 12.3, 2.3); puff([(x + 1.2, y0 + 7.0, 5.6)], 0.2)
    for q in (-1, 1):                                                        # the skull that is its face
        disc("ink", x + 0.2 + q * 2.1, y0 + 8.4, 1.55, sq=1.15); disc("light", x + 0.2 + q * 2.1 - 0.2, y0 + 8.4, 0.62)
    poly("ink", [(x + 0.2, y0 + 6.7), (x - 0.7, y0 + 5.2), (x + 1.1, y0 + 5.2)])
    for q in range(5):
        stroke([(x - 2.4 + 1.3 * q, y0 + 4.6), (x - 2.4 + 1.3 * q, y0 + 2.4)], 0.28)
    stroke([(x - 3.4, y0 + 3.5), (x + 4.0, y0 + 3.5)], 0.28)
    for q, r in ((8.0, 2.5), (14.0, 2.5), (20.5, 3.1), (26.5, 3.1)):
        puff([(x + q, y0 + 1.0, r)], 0.2); disc("ink", x + q, y0 + 1.0, r * 0.62); disc("paper", x + q, y0 + 1.0, r * 0.62); disc("ink", x + q, y0 + 1.0, r * 0.42, 0); disc("ink", x + q, y0 + 1.0, r * 0.2)
    stroke([(x + 8, y0 + 1.0), (x + 26.5, y0 + 1.0)], 0.55)
    end = x + 32.5; n = 11; step = (360 - 19.0 - 32.5 - 24.0) / n
    for k in range(n):                                                       # the wagons
        a = end + step * k; w = step - 3.2; hgt = (8.6, 6.4, 9.4, 7.4)[k % 4]; stroke([(a - 3.4, y0 + 2.8), (a + 1, y0 + 2.8)], 0.5); m = int(w / 2.4)
        top = [(a + 1.8 + (w - 3.6) * i / m, y0 + 2.0 + hgt - 1.2 + 0.7 * math.sin(i * 2.1 + k), 2.3) for i in range(m + 1)]; low = [(a + 1.8 + (w - 3.6) * i / m, y0 + 3.4, 2.5) for i in range(m + 1)]; mid = [(a + 1.8 + (w - 3.6) * i / m, y0 + 2.6 + hgt / 2, 2.6) for i in range(m + 1)]; puff(top + mid + low)
        for q in range(4):
            c = a + 1.4 + (w - 2.8) * (q + 0.5) / 4; e = (w - 2.8) / 4 * 0.36; v0, v1 = y0 + hgt * 0.42, y0 + hgt * 0.42 + 3.7; box = [(c - e, v0), (c + e, v0), (c + e, v1 - 0.8), (c + e * 0.5, v1), (c - e * 0.5, v1), (c - e, v1 - 0.8)]
            poly("ink", [(c + (px - c) * 1.22, (v0 + v1) / 2 + (py - (v0 + v1) / 2) * 1.16) for px, py in box]); poly("light", box, 255 if (k * 4 + q) % 3 else 60)
            if (k * 4 + q) % 3 or q == 1:
                ghost(c, v0 + 1.45, e * 0.86)
        for q in (0.2, 0.8):
            puff([(a + w * q, y0 + 1.0, 2.0)], 0.2); disc("ink", a + w * q, y0 + 1.0, 0.7)
    out = {}
    for k, im in L.items():
        out[k] = np.asarray(im.resize((W // K, H // K), Image.LANCZOS), float)[..., None] / 255.0
    return out


def night(path, moon_az, moon_el, zenith, horizon, nadir, glow, moon="#f6eecb", radius=9.0, dots="#0b2a34", midnight=False):
    """2048 x 1024 panorama: printed moon, halftone light round it, torn clouds, paper specks for stars."""
    W, H = 2048, 1024; az = (np.arange(W) + 0.5) / W * 360; el = 90 - (np.arange(H) + 0.5) / H * 180; A, E = np.meshgrid(az, el); a, e = np.radians(A), np.radians(E); D = np.stack([np.sin(a) * np.cos(e), np.sin(e), np.cos(a) * np.cos(e)], 2)
    ma, me = math.radians(moon_az), math.radians(moon_el); M = np.array([math.sin(ma) * math.cos(me), math.sin(me), math.cos(ma) * math.cos(me)]); far = np.degrees(np.arccos(np.clip(D @ M, -1, 1))); z, hz, nd, gl = (tg.rgb(q) for q in (zenith, horizon, nadir, glow))
    up = tg.smooth(0, 42, E)[..., None] ** 0.8; C = np.where(E[..., None] >= 0, hz * (1 - up) + z * up, hz + (nd - hz) * tg.smooth(0, 14, -E)[..., None]); near = np.exp(-(far / 26) ** 1.3); C = C + gl * near[..., None] * 0.75
    rows, cols = 172, 360                                                    # dots on a staggered lattice of about one degree, bigger away from the moon
    r = E * 172 / 180; j = np.floor(r); q = A * np.maximum(np.cos(np.radians(E)), 0.2) * 0.98 + 0.5 * (j % 2); du, dv = q - np.floor(q) - 0.5, r - j - 0.5; size = np.clip(0.52 * tg.smooth(radius + 1, 46, far) * (1 - 0.35 * tg.smooth(46, 90, far)), 0, 0.5) * (E > 0) * np.clip(E / 8, 0, 1)
    k = tg.smooth(0.0, 0.10, size - np.hypot(du, dv))[..., None] * 0.62; C = C * (1 - k) + (tg.rgb(dots) * 0.5 + z * 0.5) * k
    rng = np.random.default_rng(5)
    for _ in range(760):
        x, y, b = rng.integers(0, W), int(H / 2 - 30 - 470 * rng.random() ** 1.2), rng.uniform(0.25, 0.9)
        if far[y, x] > radius + 6:
            C[y:y + (2 if b > 0.8 else 1), x:x + (2 if b > 0.6 else 1)] += np.array([0.8, 0.95, 0.85]) * b * 0.7
    rx = (np.degrees(np.arctan2(D @ np.array([math.cos(ma), 0, -math.sin(ma)]), D @ M))) / radius; ry = (E - moon_el) / radius; disc = tg.smooth(1.0, 0.965, np.hypot(rx, ry))[..., None]; m = np.ones((H, W, 3)) * tg.rgb(moon); n = nz.tile_fbm(H, 34, 4, seed=4); n = np.concatenate([n, n], 1)
    shade = 1 - 0.10 * tg.smooth(0.0, 0.35, n) - 0.16 * tg.smooth(0.2, 1.0, rx * 0.8 - ry * 0.5)
    for sx in (-1, 1):                                                       # two seas for eyes, leaning in, and a long crooked rift of a smile
        u_, v_ = rx - sx * 0.36, ry - 0.20; shade -= 0.34 * tg.smooth(1.15, 0.75, np.hypot((u_ * 0.92 + sx * v_ * 0.38) / 0.27, (v_ * 0.92 - sx * u_ * 0.38) / 0.15) + 0.35 * n)
    shade -= 0.34 * tg.smooth(0.17, 0.07, np.abs(ry + 0.52 - 0.42 * (rx + 0.08) ** 2 - 0.10 * rx) * (1 + 0.5 * np.abs(rx)) + 0.10 * n) * tg.smooth(0.74, 0.60, np.abs(rx)); C = C * (1 - disc) + m * np.clip(shade, 0, 1)[..., None] * disc
    for el0, th, sd, dk in ((3.0, 1.2, 3, 0.55), (44, 2.4, 23, 0.55), (58, 2.0, 13, 0.62)):      # torn paper clouds, low and high
        n = nz.fbm2(np.cos(a) * 3.1 + sd, np.sin(a) * 3.1 + E * 0.05, 5, seed=sd); edge = th * 5.0 * n - th * 0.1 - np.abs(E - el0 - 1.6 * np.sin(a * 3 + sd)); c = tg.smooth(0.0, 0.10, edge)[..., None] * 0.95; C = C * (1 - c) + (z * dk + hz * 0.45) * c; e = (tg.smooth(0.22, 0.0, np.abs(edge)) * 0.8)[..., None]; C = C * (1 - e) + z * 0.55 * e
    G = ghost_train(moon_az); warm = tg.rgb("#a8ff7a" if midnight else "#ffb85a"); body = np.clip(hz * 1.15 + gl * 0.42, 0, 1) * (1 + 0.45 * near[..., None]); C = C * (1 - G["paper"]) + body * G["paper"]; dot = tg.smooth(0.42, 0.34, np.hypot((A * 2.2 + 0.5 * (np.floor(E * 2.2) % 2)) % 1 - 0.5, (E * 2.2) % 1 - 0.5))[..., None]
    sh = G["shade"] * G["paper"]; C = C * (1 - sh) + (body * 0.60 * dot + body * 0.78 * (1 - dot)) * sh; C = C * (1 - G["ink"]) + z * 0.75 * G["ink"]; C = C * (1 - G["light"]) + warm * G["light"]
    Image.fromarray((np.clip(C, 0, 1) * 255 + 0.5).astype(np.uint8)).save(path); return path


if __name__ == "__main__":
    out = sys.argv[1]
    for f, n in ((painted, 2048), (ride_scenes, 1024), (peel_boards, 512), (barnacles, 512), (mirror_glass, 512), (night_sea, 512), (holes, 512)):
        d = f(n); Image.fromarray((d["albedo"] * 255).astype(np.uint8)).save(os.path.join(out, f.__name__ + ".png"))
    night(os.path.join(out, "night.png"), 347, 12.5, "#04111a", "#1d5152", "#0b2a2e", "#5fa090")
