"""Printed pictures for the inside of BACKSTAGE: THE HOUSE IS HUNGRY. Flat inks, ink edges, halftone shade; no words, no numbers."""
import math

import numpy as np
from PIL import Image, ImageDraw

from mapforge import noise as nz, texgen as tg

INK, BONE = "#120a1c", "#f6e6c4"
SS = 3


def _rgb(c, k=1.0):
    return tuple(int(min(255, 255 * v * k)) for v in tg.rgb(c))


class Page(object):
    """A drawing board in meters that repeats: whatever leaves on one side comes back on the other. y runs up."""

    def __init__(self, w, h, px, bg):
        self.w, self.h, self.k = w, h, px * SS / float(w); self.im = Image.new("RGB", (px * SS, int(round(px * SS * h / w))), _rgb(bg)); self.d = ImageDraw.Draw(self.im); self.px = px

    def poly(self, p, c, line=0.0, ink=INK):
        p = np.asarray(p, float); lo, hi = p.min(0) - line, p.max(0) + line
        for ox in ([0] + ([self.w] if lo[0] < 0 else []) + ([-self.w] if hi[0] > self.w else [])):
            for oy in ([0] + ([self.h] if lo[1] < 0 else []) + ([-self.h] if hi[1] > self.h else [])):
                q = [((x + ox) * self.k, (self.h - y - oy) * self.k) for x, y in p]
                if c is not None:
                    self.d.polygon(q, fill=_rgb(c))
                if line:
                    self.d.line(q + q[:2], fill=_rgb(ink), width=max(1, int(line * self.k)), joint="curve")

    def oval(self, x, y, rx, ry, c, line=0.0, turn=0.0, n=40, ink=INK):
        a = np.linspace(0, 2 * math.pi, n, endpoint=False); u, v = rx * np.cos(a), ry * np.sin(a); s, q = math.sin(turn), math.cos(turn); self.poly(np.stack([x + u * q - v * s, y + u * s + v * q], 1), c, line, ink)

    def stroke(self, p, c, w):
        p = np.asarray(p, float)
        for a, b in zip(p[:-1], p[1:]):
            d = (b - a) / max(np.linalg.norm(b - a), 1e-9); n = np.array([-d[1], d[0]]) * w / 2; self.poly([a + n, b + n, b - n, a - n], c); self.oval(b[0], b[1], w / 2, w / 2, c, n=10)

    def dots(self, box, c, pitch, r0, r1, axis=1, mask=None):
        """Halftone: rows of dots that grow from r0 to r1 (in pitches) along the axis."""
        x0, y0, x1, y1 = box
        for j in range(int(math.ceil((y1 - y0) / pitch))):
            y = y0 + (j + 0.5) * pitch
            for i in range(int(math.ceil((x1 - x0) / pitch))):
                x = x0 + (i + 0.5 * (j % 2) + 0.25) * pitch; u = (y - y0) / (y1 - y0) if axis else (x - x0) / (x1 - x0); r = pitch * (r0 + (r1 - r0) * u)
                if r > 0.08 * pitch and (mask is None or mask(x, y)):
                    self.d.ellipse([(x - r) * self.k, (self.h - y - r) * self.k, (x + r) * self.k, (self.h - y + r) * self.k], fill=_rgb(c))

    def done(self):
        return np.asarray(self.im.resize((self.px, int(round(self.px * self.h / self.w))), Image.LANCZOS), float) / 255.0


def _out(a, rough=0.88):
    return tg.out(np.clip(a, 0, 1), None, rough * np.ones(a.shape[:2]))


# ------------------------------------------------------------------------------------------------ the hall's wallpaper
def wall(size=1024, rev="", **_):
    """Twelve meters square: flock paper of big drops. In every drop something looks at you or smiles."""
    T = 12.0; g = Page(T, T, size, "#33264f"); g.dots((0, 0, T, T), "#281c42", 0.24, 0.30, 0.30)

    def drop(cx, cy, w, h, n=22):
        t = np.linspace(0, 1, n); x = w * np.sin(math.pi * t) ** 0.85 * (0.62 + 0.38 * np.sin(math.pi * t)); y = (t - 0.5) * 2 * h; return np.concatenate([np.stack([cx + x, cy + y], 1), np.stack([cx - x[::-1], cy + y[::-1]], 1)])
    for i, (cx, cy) in enumerate(((3, 3), (9, 3), (3, 9), (9, 9), (0, 0), (6, 0), (0, 6), (6, 6))):
        g.poly(drop(cx, cy, 2.72, 3.0), "#8a4468", 0.16); g.poly(drop(cx, cy, 2.28, 2.5), "#1d1434" if i % 2 else "#46336e", 0.10); k = (0, 1, 2, 3, 1, 0, 3, 2)[i]
        inside = lambda x, y, cx=cx, cy=cy: abs(x - cx) < 1.9 * max(0.0, 1 - ((y - cy) / 2.3) ** 2) ** 0.8                                                     # noqa: E731
        if cx and cy:
            g.dots((cx - 2.2, cy - 2.4, cx + 2.2, cy - 0.2), "#110b22" if i % 2 else "#2e2150", 0.20, 0.56, 0.0, 1, inside)
        if k == 0:                                                           # an eye with lashes
            for a in np.radians(np.arange(25, 160, 22)):
                g.poly([(cx + 1.0 * math.cos(a - 0.09), cy + 0.72 * math.sin(a - 0.09)), (cx + 1.75 * math.cos(a), cy + 1.45 * math.sin(a)), (cx + 1.0 * math.cos(a + 0.09), cy + 0.72 * math.sin(a + 0.09))], "#b98a44", 0.05)
            u = np.linspace(-1, 1, 20); g.poly(np.concatenate([np.stack([cx + 1.35 * u, cy + 0.85 * (1 - u * u)], 1), np.stack([cx + 1.35 * u[::-1], cy - 0.75 * (1 - u[::-1] ** 2)], 1)]), "#cdbb9c", 0.11); g.oval(cx, cy + 0.03, 0.55, 0.58, "#a0603a", 0.08); g.oval(cx, cy + 0.03, 0.24, 0.40, INK); g.oval(cx + 0.18, cy + 0.27, 0.11, 0.11, "#e8dcc4")
        elif k == 1:                                                         # a mouth
            u = np.linspace(-1, 1, 24); up = 0.55 * (1 - u ** 2) ** 0.7 * (1 - 0.25 * np.exp(-(u / 0.16) ** 2)); lo = -1.0 * (1 - u ** 2) ** 0.8; g.poly(np.concatenate([np.stack([cx + 1.5 * u, cy + up], 1), np.stack([cx + 1.5 * u[::-1], cy + lo[::-1]], 1)]), "#96303f", 0.12)
            v = u * 0.8; g.poly(np.concatenate([np.stack([cx + 1.5 * v, cy + 0.10 + 0.10 * (1 - u ** 2)], 1), np.stack([cx + 1.5 * v[::-1], cy + 0.10 - 0.72 * (1 - u[::-1] ** 2)], 1)]), INK)
            for q in np.arange(-0.9, 0.95, 0.36):
                g.poly([(cx + q - 0.16, cy + 0.17), (cx + q + 0.16, cy + 0.17), (cx + q, cy - 0.26)], "#cdbb9c")
        elif k == 2:                                                         # a bat
            p = [(0, 0.55), (0.18, 0.80), (0.28, 0.45), (0.75, 0.75), (1.62, 0.70), (1.35, 0.05), (1.10, 0.18), (0.85, -0.30), (0.58, -0.05), (0.30, -0.55), (0, -0.85)]; g.poly([(cx + x, cy + y) for x, y in p] + [(cx - x, cy + y) for x, y in p[::-1]], "#b98a44", 0.09)
            for q in (-1, 1):
                g.oval(cx + q * 0.12, cy + 0.30, 0.07, 0.10, INK)
        else:                                                                # a skull
            g.oval(cx, cy + 0.25, 1.05, 0.98, "#cdbb9c", 0.11); g.poly([(cx - 0.62, cy - 0.45), (cx + 0.62, cy - 0.45), (cx + 0.52, cy - 1.15), (cx - 0.52, cy - 1.15)], "#cdbb9c", 0.11); g.poly([(cx - 0.60, cy - 0.30), (cx + 0.60, cy - 0.30), (cx + 0.55, cy - 0.70), (cx - 0.55, cy - 0.70)], "#cdbb9c")
            for q in (-1, 1):
                g.oval(cx + q * 0.42, cy + 0.20, 0.30, 0.36, INK, turn=q * 0.3); g.oval(cx + q * 0.42, cy + 0.16, 0.09, 0.09, "#b04a6a")
            g.poly([(cx, cy - 0.10), (cx - 0.13, cy - 0.38), (cx + 0.13, cy - 0.38)], INK)
            for q in np.arange(-0.36, 0.40, 0.24):
                g.stroke([(cx + q, cy - 0.66), (cx + q, cy - 1.10)], INK, 0.06)
    for cx, cy in ((6, 3), (0, 3), (3, 0), (9, 0), (3, 6), (9, 6), (0, 9), (6, 9)):      # a stud where four drops meet
        g.oval(cx, cy, 0.34, 0.34, "#b98a44", 0.09); g.oval(cx, cy, 0.12, 0.12, INK)
    return _out(g.done())


def plaster(size=1024, rev="", **_):
    """Eight meters of circus wall in one color, the tint decides which: wide stripes with a cut edge, a chain of diamonds in every other one, dots for shade, a few claw marks."""
    T = 8.0; g = Page(T, T, size, "#f2f2f2"); y = np.linspace(-0.5, T + 0.5, 74); edge = lambda k: k * 1.0 + 0.055 * np.sin(2 * math.pi * y / T * 3 + k * 2.1) + 0.035 * np.sin(2 * math.pi * y / T * 7 + k)                                     # noqa: E731
    for k in range(0, 8, 2):
        a, b = edge(k), edge(k + 1); g.poly(np.concatenate([np.stack([a, y], 1), np.stack([b, y], 1)[::-1]]), "#8c8c8c"); g.dots((k + 0.06, 0, k + 0.50, T), "#5c5c5c", 0.105, 0.52, 0.0, 0); g.dots((k + 1.52, 0, k + 1.96, T), "#a8a8a8", 0.105, 0.0, 0.50, 0)
        for j in range(8):
            c = j + 0.5; g.poly([(k + 0.5, c - 0.40), (k + 0.74, c), (k + 0.5, c + 0.40), (k + 0.26, c)], "#e4e4e4", 0.045); g.oval(k + 0.5, c, 0.075, 0.10, INK)
        for q in (a, b):
            g.stroke(np.stack([q, y], 1), INK, 0.06)
    r = np.random.default_rng(6)
    for x, y0 in ((1.55, 1.8), (5.45, 5.9), (3.5, 7.0)):                     # three claws at a time
        for q in range(3):
            a = 0.42; p0 = np.array([x + 0.20 * q - 0.2, y0 + 0.10 * q]); d = np.array([math.sin(a), math.cos(a)]); n = np.array([d[1], -d[0]]); L = r.uniform(0.55, 0.85); g.poly([p0 - d * L / 2, p0 + n * 0.05, p0 + d * L / 2, p0 - n * 0.03], INK)
    return _out(g.done())


def jaws(size=512, rev="", **_):
    """4.2 m square, for the balconies and the arch: gum above, teeth hanging down, ink between them, a red lip on top."""
    T = 4.2; g = Page(T, T, size, INK); g.poly([(-1, 1.38), (T + 1, 1.38), (T + 1, 2.62), (-1, 2.62)], "#c23c68"); g.poly([(-1, 2.62), (T + 1, 2.62), (T + 1, T), (-1, T)], "#9c1834"); W = T / 4
    for i in range(4):
        c = (i + 0.5) * W; u = np.linspace(-1, 1, 14); w = (0.49, 0.44, 0.49, 0.40)[i] * W; low = (0.10, 0.34, 0.06, 0.24)[i]; g.poly([(c + w * v, low + 0.34 * abs(v) ** 3) for v in u] + [(c + w * 0.94, 1.25), (c + w * 0.55, 1.68), (c, 1.80), (c - w * 0.55, 1.68), (c - w * 0.94, 1.25)], (BONE, "#ffeebd", BONE, "#e8b83a")[i], 0.075)
        g.dots((c + w * 0.2, low + 0.12, c + w * 0.92, 1.35), "#d8b98a", 0.105, 0.05, 0.42, 0, lambda x, y, c=c, w=w, low=low: abs(x - c) < w * 0.90 and y > low + 0.10 + 0.34 * abs((x - c) / w) ** 3); g.stroke([(c - w * 0.62, 1.95), (c - w * 0.2, 2.10), (c + w * 0.35, 2.06)], "#e88aa6", 0.07)
    g.dots((0, 2.12, T, 2.62), "#8c1c48", 0.13, 0.05, 0.58); g.stroke([(-1, 2.62), (T + 1, 2.62)], INK, 0.09); g.stroke([(-1, 3.1), (T + 1, 3.1)], "#e0526a", 0.10); return _out(g.done(), 0.6)


def brick(size=512, rev="", **_):
    """Printed bricks, white for a tint: ink joints, a few dark ones, a few with halftone."""
    X, Y = nz.grid(size); R, Cn = 14, 6; y = Y * R; j = np.floor(y).astype(int); v = y - j; x = X * Cn + 0.5 * (j % 2); i = np.floor(x).astype(int) % Cn; u = x - np.floor(x); t = nz.rand01(i, j, seed=4); a = np.where(t < 0.16, 0.52, np.where(t < 0.30, 1.12, 0.84 + 0.14 * t))
    q = 60; d = np.hypot((X * q + 0.5 * (np.floor(Y * q) % 2)) % 1 - 0.5, (Y * q) % 1 - 0.5); a = np.where((d < 0.44 * (1 - v) * 1.1) & (t > 0.55), a * 0.62, a); e = np.minimum(np.minimum(u, 1 - u) * (R / Cn), np.minimum(v, 1 - v)); a = np.where(e < 0.085, 0.10, a); return _out(np.repeat(a[..., None], 3, 2) * 0.88)


def boards(size=1024, rev="", **_):
    """The stage: eight planks to four meters, black seams and nails, claw marks and the ghost of old paint: targets the tint colors."""
    n = 8; X, Y = nz.grid(size); x = X * n; i = np.floor(x).astype(int); u = x - i; off = nz.rand01(i, i * 0, seed=3); y = (Y + off) % 1; tone = 0.78 + 0.26 * nz.rand01(i, np.floor(y * 2).astype(int), seed=5); a = np.ones((size, size, 3)) * tone[..., None]; g = nz.tile_fbm(size, 3, 4, seed=9)
    a *= (1 - 0.28 * tg.smooth(0.10, 0.03, np.abs(((u * 3 + 1.1 * g + Y * 0) % 1) - 0.5)))[..., None]; q = 80; d = np.hypot((X * q + 0.5 * (np.floor(Y * q) % 2)) % 1 - 0.5, (Y * q) % 1 - 0.5); a = np.where(((d < 0.46 * tg.smooth(0.45, 1.0, u)))[..., None], a * 0.64, a)
    r = np.hypot((X - 0.5 + 0.5) % 1 - 0.5, (Y - 0.5 + 0.5) % 1 - 0.5); worn = nz.tile_fbm(size, 6, 4, seed=21, warp=0.5) > 0.02; ring = ((r > 0.30) & (r < 0.36)) | ((r > 0.17) & (r < 0.23)) | (r < 0.07); a = np.where((ring & worn)[..., None], np.array([1.10, 0.72, 0.42]), a)
    end = np.minimum((y * 2) % 1, 1 - (y * 2) % 1) / 2; ink = np.maximum(tg.smooth(0.055, 0.03, np.minimum(u, 1 - u)), tg.smooth(0.006, 0.0035, end)); nail = np.zeros_like(ink)
    for w in (0.26, 0.74):
        nail = np.maximum(nail, tg.smooth(0.0075, 0.005, np.hypot((u - w) / n, end - 0.022)))
    ink = np.maximum(ink, nail)[..., None]; return _out(a * (1 - 0.93 * ink) * 0.92)


def wood(size=512, rev="", **_):
    """Beams: a woodcut, long flames of grain."""
    X, Y = nz.grid(size); g = nz.tile_fbm(size, 3, 4, seed=7, warp=0.4); w = np.abs(((X * 7 + 0.9 * g + 0.22 * np.sin(Y * 2 * math.pi * 2 + 3 * g)) % 1) - 0.5); a = np.where(w < 0.11, 0.16, np.where(w < 0.20, 0.62, 1.0)); return _out(np.repeat(a[..., None], 3, 2) * 0.95)


def velvet(size=512, rev="", **_):
    """Curtain cloth as a print: pointed licks of light down every fold."""
    X, Y = nz.grid(size); u = (X * 3) % 1; k = np.floor(X * 3).astype(int); tip = 0.16 * (1 + np.sin(2 * math.pi * (Y * 2 + nz.rand01(k, k * 0, seed=2)))) ; a = np.where(np.abs(u - 0.5) < tip, 1.10, 0.74); q = 60; d = np.hypot((X * q + 0.5 * (np.floor(Y * q) % 2)) % 1 - 0.5, (Y * q) % 1 - 0.5)
    a = np.where(d < 0.50 * tg.smooth(0.30, 0.0, np.minimum(u, 1 - u)), 0.42, a); a = np.where(np.minimum(u, 1 - u) < 0.035, 0.12, a); return _out(np.repeat(a[..., None], 3, 2) * 0.92)


def gilt(size=512, rev="", **_):
    """Brass as paper cuts: scales with an ink edge, a highlight and a dotted shade, and a row of diamonds between them."""
    T = 2.4; g = Page(T, T, size, "#8a5a1c"); n = 4; W = T / n
    for j in range(6, -2, -1):
        for i in range(-1, n + 1):
            c = (i + 0.5 + 0.5 * (j % 2)) * W; y = j * T / 6 + 0.16; a = np.linspace(0, math.pi, 16); p = [(c + W * 0.52 * math.cos(q), y - 0.44 * math.sin(q) * 1.05) for q in a]; g.poly(p, ("#ffd98a", "#f2b84a", "#ffc86a")[(i * 2 + j) % 3], 0.045); g.oval(c, y - 0.20, 0.075, 0.12, "#a8541c"); g.stroke([(c - W * 0.30, y - 0.10), (c - W * 0.20, y - 0.26)], "#fff2c8", 0.04)
    return _out(g.done(), 0.5)


def marble(size=1024, rev="", **_):
    """The foyer's floor: eight meters of black and white teeth that bite each other, with stars of the tint."""
    T = 7.5; n = 6; W = T / n; g = Page(T, T, size, "#f4ecd8")
    for j in range(n):
        for i in range(n):
            x, y = i * W, j * W
            if (i + j) % 2:
                g.poly([(x, y), (x + W, y), (x + W, y + W), (x, y + W)], "#241a30"); g.dots((x + 0.08, y + 0.08, x + W - 0.05, y + W * 0.55), "#4a3a5c", 0.14, 0.44, 0.0)
            for k in range(3):                                               # teeth on two sides of every tile
                a = x + W * (k + 0.18) / 3; b = x + W * (k + 0.82) / 3; g.poly([(a, y), (b, y), ((a + b) / 2, y + W * 0.26)], "#f4ecd8" if (i + j) % 2 else "#241a30")
            if (i * 3 + j) % 6 == 1:
                p = [(x + W / 2 + (0.30 if k % 2 else 0.13) * W * math.cos(math.pi * k / 5 + 0.3), y + W * 0.58 + (0.30 if k % 2 else 0.13) * W * math.sin(math.pi * k / 5 + 0.3)) for k in range(10)]; g.poly(p, "#ff6a4a", 0.05)
    return _out(g.done(), 0.5)


def lino(size=512, rev="", **_):
    """Corridor floor: one color, slanting tongues and dots."""
    T = 4.8; g = Page(T, T, size, "#e8e8e8"); n = 4; W = T / n
    for j in range(n):
        for i in range(n):
            x, y = i * W, j * W; g.poly([(x, y), (x + W, y), (x, y + W)] if (i + j) % 2 else [(x, y), (x + W, y), (x + W, y + W)], "#5a5a5a"); g.oval(x + W / 2, y + W / 2, W * 0.20, W * 0.20, "#ffffff", 0.05); g.oval(x + W / 2, y + W / 2, W * 0.07, W * 0.07, INK)
        g.stroke([(-1, j * W), (T + 1, j * W)], INK, 0.045); g.stroke([(j * W, -1), (j * W, T + 1)], INK, 0.045)
    return _out(g.done(), 0.6)


def iron(size=512, rev="", **_):
    """Painted metal: flat, a dotted shade, rivets, and chips with an ink edge."""
    X, Y = nz.grid(size); f = nz.tile_fbm(size, 5, 4, seed=13, warp=0.6) * 0.5 + 0.5; t = np.quantile(f, 0.86); gy, gx = np.gradient(f); e = np.abs(f - t) / np.maximum(np.hypot(gx, gy), 1e-6); a = np.where(f > t, 0.46, 0.94); q = 56; d = np.hypot((X * q + 0.5 * (np.floor(Y * q) % 2)) % 1 - 0.5, (Y * q) % 1 - 0.5); a = np.where((d < 0.46 * (1 - (Y * 2) % 1)) & (f <= t), a * 0.70, a); a = np.where(e < 2.6, 0.12, a)
    r = np.hypot((X * 4) % 1 - 0.5, (Y * 2) % 1 - 0.90 + 0.0) ; rr = np.hypot(((X * 4) % 1 - 0.5) / 4, ((Y * 2) % 1 - 0.92) / 2); a = np.where(rr < 0.016, 1.05, a); a = np.where(np.abs(rr - 0.017) < 0.004, 0.12, a); return _out(np.repeat(a[..., None], 3, 2), 0.7)


# ------------------------------------------------------------------------------------------------ seats and those who sit in them: 4 x 4 cells of 1 x 1 m
CW = 4


def seats(size=1024, rev="", **_):
    """Row 0 and 1: eight backs, each a face for the one who sits behind. Row 2: four fronts. Row 3: six paper guests need more room, they take half cells."""
    g = Page(4.0, 4.0, size, INK); cols = ("#c8243f", "#c84a80", "#6a3ab8", "#d06a1c", "#8a3a9c", "#b81e38", "#c08a22", "#5a34a8")

    def teeth(x0, x1, y, h, n, c=BONE, up=False):
        for k in range(n):
            a, b = x0 + (x1 - x0) * k / n, x0 + (x1 - x0) * (k + 1) / n; g.poly([(a, y), (b, y), ((a + b) / 2, y + (h if up else -h))], c)
    for k in range(8):                                                       # x: cell width = seat width, y 0..1 = foot to top
        x, y = k % 4, 3 - k // 4; c = cols[k]; g.poly([(x + 0.02, y + 0.02), (x + 0.98, y + 0.02), (x + 0.98, y + 0.98), (x + 0.02, y + 0.98)], c); g.dots((x + 0.03, y + 0.03, x + 0.97, y + 0.50), INK, 0.052, 0.50, 0.0); m = x + 0.5
        if k % 4 == 0:                                                       # wide awake, wide mouth
            for q in (-1, 1):
                g.oval(m + q * 0.22, y + 0.74, 0.17, 0.17, BONE, 0.03); g.oval(m + q * 0.18, y + 0.72, 0.065, 0.08, INK)
            g.poly([(x + 0.10, y + 0.48), (x + 0.90, y + 0.48), (x + 0.78, y + 0.20), (x + 0.22, y + 0.20)], INK); teeth(x + 0.13, x + 0.87, y + 0.48, 0.13, 6); teeth(x + 0.24, x + 0.76, y + 0.20, 0.10, 5, up=True)
        elif k % 4 == 1:                                                     # one eye
            g.oval(m, y + 0.64, 0.31, 0.24, BONE, 0.035); g.oval(m, y + 0.62, 0.13, 0.15, "#e0a83a" if k < 4 else "#e02848", 0.02); g.oval(m, y + 0.62, 0.055, 0.10, INK); g.poly([(m - 0.36, y + 0.72), (m + 0.36, y + 0.72), (m + 0.28, y + 0.90), (m - 0.28, y + 0.90)], c); g.stroke([(m - 0.36, y + 0.73), (m, y + 0.755), (m + 0.36, y + 0.73)], INK, 0.035); g.stroke([(m - 0.30, y + 0.24), (m - 0.10, y + 0.17), (m + 0.12, y + 0.18), (m + 0.30, y + 0.28)], INK, 0.04); teeth(m - 0.12, m + 0.10, y + 0.19, 0.09, 2)
        elif k % 4 == 2:                                                     # a skull printed on the cloth
            g.oval(m, y + 0.62, 0.32, 0.28, BONE, 0.03); g.poly([(m - 0.19, y + 0.44), (m + 0.19, y + 0.44), (m + 0.16, y + 0.20), (m - 0.16, y + 0.20)], BONE, 0.03); g.poly([(m - 0.18, y + 0.50), (m + 0.18, y + 0.50), (m + 0.17, y + 0.36), (m - 0.17, y + 0.36)], BONE)
            for q in (-1, 1):
                g.oval(m + q * 0.13, y + 0.60, 0.085, 0.10, INK, turn=q * 0.3)
            g.poly([(m, y + 0.52), (m - 0.04, y + 0.44), (m + 0.04, y + 0.44)], INK)
            for q in (-0.10, -0.03, 0.04, 0.11):
                g.stroke([(m + q, y + 0.36), (m + q, y + 0.22)], INK, 0.018)
        else:                                                                # asleep, tongue out
            for q in (-1, 1):
                g.stroke([(m + q * 0.36, y + 0.70), (m + q * 0.22, y + 0.63), (m + q * 0.08, y + 0.70)], INK, 0.04)
            g.stroke([(m - 0.28, y + 0.44), (m, y + 0.38), (m + 0.28, y + 0.44)], INK, 0.045); g.poly([(m - 0.02, y + 0.40), (m + 0.20, y + 0.42), (m + 0.19, y + 0.16), (m + 0.10, y + 0.09), (m + 0.01, y + 0.16)], "#ff9ab8" if k == 3 else "#e02848", 0.028)
    for k in range(4):                                                       # fronts: lip 0-.23, cushion .23-.62, back .62-1
        x, y = k, 1; c = ("#c8243f", "#6a3ab8", "#c84a80", "#d06a1c")[k]; g.poly([(x + 0.02, y + 0.02), (x + 0.98, y + 0.02), (x + 0.98, y + 0.98), (x + 0.02, y + 0.98)], c); g.poly([(x + 0.02, y + 0.02), (x + 0.98, y + 0.02), (x + 0.98, y + 0.23), (x + 0.02, y + 0.23)], INK); teeth(x + 0.04, x + 0.96, y + 0.23, 0.16, 6); g.poly([(x + 0.08, y + 0.27), (x + 0.92, y + 0.27), (x + 0.84, y + 0.60), (x + 0.16, y + 0.60)], ("#f0788e", "#a884e0", "#f0a0c0", "#f0a868")[k], 0.03); g.stroke([(x + 0.5, y + 0.30), (x + 0.5, y + 0.52)], INK, 0.025); g.stroke([(x + 0.02, y + 0.63), (x + 0.98, y + 0.63)], INK, 0.045); g.dots((x + 0.04, y + 0.66, x + 0.96, y + 0.96), INK, 0.052, 0.42, 0.05)
    for k in range(4):                                                       # the guests
        x, y = k, 0; m = x + 0.5; bg = ("#19c7b4", "#ffb52e", "#ff5a9a", "#c8d82a")[k]; g.poly([(x, y), (x + 1, y), (x + 1, y + 1), (x, y + 1)], INK)
        if k == 0:                                                           # a skull in a party hat
            g.poly([(m - 0.26, y + 0.62), (m + 0.26, y + 0.62), (m + 0.05, y + 0.98)], "#ff5a9a", 0.02); g.poly([(m - 0.16, y + 0.72), (m + 0.17, y + 0.74), (m + 0.12, y + 0.82), (m - 0.09, y + 0.80)], "#ffe04a"); g.oval(m, y + 0.45, 0.33, 0.27, BONE, 0.02); g.poly([(m - 0.20, y + 0.30), (m + 0.20, y + 0.30), (m + 0.17, y + 0.08), (m - 0.17, y + 0.08)], BONE)
            for q in (-1, 1):
                g.oval(m + q * 0.14, y + 0.44, 0.09, 0.10, INK, turn=q * 0.3)
            g.poly([(m, y + 0.35), (m - 0.04, y + 0.27), (m + 0.04, y + 0.27)], INK)
            for q in (-0.11, -0.037, 0.037, 0.11):
                g.stroke([(m + q, y + 0.21), (m + q, y + 0.10)], INK, 0.018)
        elif k == 1:                                                         # a bed-sheet ghost that screams along
            a = np.linspace(0, math.pi, 18); g.poly([(m + 0.36 * math.cos(q), y + 0.58 + 0.36 * math.sin(q)) for q in a] + [(m - 0.40, y + 0.06), (m - 0.25, y + 0.14), (m - 0.10, y + 0.05), (m + 0.08, y + 0.14), (m + 0.24, y + 0.05), (m + 0.40, y + 0.10)], "#dff6ff"); g.dots((m + 0.02, y + 0.12, m + 0.36, y + 0.86), "#7ab8d8", 0.05, 0.0, 0.46, 0, lambda u, v, m=m, y=y: (u - m) ** 2 + max(0, v - y - 0.58) ** 2 < 0.115); g.oval(m, y + 0.38, 0.11, 0.16, INK)
            for q in (-1, 1):
                g.oval(m + q * 0.15, y + 0.68, 0.06, 0.09, INK)
        elif k == 2:                                                         # a fan with a mohawk and one long tongue
            for q in range(5):
                b = m - 0.26 + 0.13 * q; g.poly([(b - 0.08, y + 0.66), (b + 0.08, y + 0.66), (b + (q - 2) * 0.05, y + 0.99 - 0.05 * abs(q - 2))], "#c8f03a")
            g.oval(m, y + 0.45, 0.34, 0.30, "#ff8a5a"); g.poly([(m - 0.34, y + 0.16), (m + 0.34, y + 0.16), (m + 0.42, y + 0.02), (m - 0.42, y + 0.02)], "#8a3fe0"); g.poly([(m - 0.34, y + 0.58), (m + 0.34, y + 0.58), (m + 0.30, y + 0.44), (m + 0.06, y + 0.44), (m, y + 0.52), (m - 0.06, y + 0.44), (m - 0.30, y + 0.44)], INK); g.poly([(m - 0.20, y + 0.34), (m + 0.20, y + 0.34), (m + 0.14, y + 0.24), (m - 0.14, y + 0.24)], INK); teeth(m - 0.18, m + 0.18, y + 0.34, 0.05, 4); g.poly([(m - 0.07, y + 0.27), (m + 0.07, y + 0.27), (m + 0.06, y + 0.10), (m, y + 0.06), (m - 0.06, y + 0.10)], "#ff3a6a")
        else:                                                                # one eye on a neck of vertebrae
            for q in range(5):
                g.oval(m, y + 0.07 + 0.075 * q, 0.13 - 0.008 * q, 0.034, BONE)
            g.oval(m, y + 0.66, 0.34, 0.31, "#f8f4e0"); g.dots((m - 0.3, y + 0.38, m + 0.3, y + 0.62), "#e07a8a", 0.05, 0.42, 0.0, 1, lambda u, v, m=m, y=y: ((u - m) / 0.32) ** 2 + ((v - y - 0.66) / 0.29) ** 2 < 1); g.oval(m, y + 0.68, 0.16, 0.17, "#ff8a1e", 0.02); g.oval(m, y + 0.68, 0.07, 0.10, INK); g.oval(m + 0.06, y + 0.76, 0.03, 0.03, "#ffffff")
    return _out(g.done(), 0.8)


GUEST = {0: [(0.12, 0.45), (0.22, 0.62), (0.52, 1.0), (0.60, 0.98), (0.78, 0.62), (0.88, 0.45), (0.82, 0.26), (0.70, 0.04), (0.30, 0.04), (0.18, 0.26)], 1: [(0.08, 0.02), (0.12, 0.60), (0.24, 0.86), (0.50, 0.97), (0.76, 0.86), (0.88, 0.60), (0.92, 0.02)], 2: [(0.05, 0.0), (0.14, 0.36), (0.06, 0.88), (0.50, 1.0), (0.94, 0.88), (0.86, 0.36), (0.95, 0.0)], 3: [(0.36, 0.0), (0.34, 0.33), (0.13, 0.62), (0.24, 0.90), (0.50, 0.99), (0.76, 0.90), (0.87, 0.62), (0.66, 0.33), (0.64, 0.0)]}

if __name__ == "__main__":
    import sys
    im = []
    for f in (wall, plaster, jaws, seats, brick, boards, wood, velvet, gilt, marble, lino, iron):
        im.append(Image.fromarray((np.clip(f()["albedo"], 0, 1) * 255).astype(np.uint8)).resize((560, 560), Image.LANCZOS))
    s = Image.new("RGB", (4 * 570, 3 * 570))
    for k, q in enumerate(im):
        s.paste(q, (570 * (k % 4), 570 * (k // 4)))
    s.save(sys.argv[1], quality=88)
