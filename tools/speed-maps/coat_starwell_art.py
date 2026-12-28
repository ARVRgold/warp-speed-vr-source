"""Painted things for STARWELL's second coat: an aurora hung like stage curtains over fresh snow, the mural atlas (2 x 4 cells),
the pictures sprayed and trodden into the snow (cutouts), the snow itself and the star-chart paving."""
import math

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import coatkit_c as ck
from coatkit_c import Brush, Sky, rgb, smooth, weather
from mapforge import noise as nz

INK, PLUM, VIOLET, LILAC, SNOW, LIME, GREEN, PINE, ORANGE, AMBER, BONE = "#120b30", "#2b1a6b", "#5a45d8", "#b3b4ff", "#f3f5ff", "#a4ff3d", "#22d973", "#0e6b5c", "#ff6a1c", "#ffb42e", "#fff0cf"
MOON = (142.0, 33.0)


# ================================================================================================= sky
def _curtain(s, az0, az1, hem, H, seed, shades, keep=None):
    """One hanging sheet of light: a bright hem that wanders, long rays above it, darker pleats like stage cloth. hem and H take turns (0..1) along the sheet."""
    r = np.random.default_rng(seed); az = s.az[0]; span = az1 - az0; t = ((az - az0) % 360) / span; on = t <= 1; t = np.clip(t, 0, 1); d = t * span; end = smooth(0, 0.10, t) * smooth(1, 0.90, t)
    k = np.arange(0, span + 6, 1.6); ray = np.interp(d, k, r.uniform(0.62, 1.12, len(k))) * (0.86 + 0.14 * np.sin(d * 0.9 + r.uniform(0, 6))); f = r.uniform(0, 6.28, 4); fold = np.sin(d / 5.2 + 1.7 * np.sin(d / 17.0 + f[0]) + f[1]) + 0.45 * np.sin(d / 2.3 + f[2])
    low = hem(t); high = np.maximum(H(t) * ray * end, 0.02); v = (s.el - low[None]) / high[None]; on = on[None] & (v > 0) & (v < 1.3) & (end[None] > 0.01); back = np.broadcast_to((fold < -0.45)[None], v.shape); gone = 1.0 if keep is None else keep
    band = np.searchsorted([0.045, 0.19, 0.46], np.clip(v, 0, 1.3)); solid = on & (v < 0.52); dots = s.halftone(np.where(on & ~solid, np.clip(1.30 - 1.12 * v, 0, 1), 0) * 0.92 * gone, 1.15) * on
    for side in (0, 1):
        for b, col in enumerate(shades[side]):
            m = (band == b) & (back == bool(side)); s.paint(col, (m & solid) * gone); s.paint(col, m * dots)
    s.paint(INK, (np.broadcast_to((end > 0.05)[None], v.shape) & (s.el < low[None]) & (s.el > low[None] - 0.55)) * 0.7 * gone * (((s.az - az0) % 360) <= span))


def _strokes(s, az, el, size, turn, lines, color, w=0.16, dots=(), dot=0.42):
    """Line drawing on the sky. Coordinates are -1..1, y up; size in degrees."""
    d = s.dir(az, el); right = ck.unit(np.cross([0, 1.0, 0], d)); up = np.cross(d, right); c, q = math.cos(math.radians(turn)), math.sin(math.radians(turn)); f = s.x * d[0] + s.y * d[1] + s.z * d[2]; near = f > math.cos(math.radians(size * 1.7))
    I = np.flatnonzero(near.reshape(-1)); g = lambda A: A.reshape(-1)[I]; k = 57.29578 / np.maximum(g(f), 0.2); X, Y = (g(s.x) * right[0] + g(s.y) * right[1] + g(s.z) * right[2]) * k, (g(s.x) * up[0] + g(s.y) * up[1] + g(s.z) * up[2]) * k; X, Y = X * c + Y * q, Y * c - X * q
    best = np.full(len(I), 1e9)
    for L in lines:
        P = np.asarray(L, float) * size
        for a, b in zip(P[:-1], P[1:]):
            e = b - a; m = np.clip(((X - a[0]) * e[0] + (Y - a[1]) * e[1]) / max(e @ e, 1e-9), 0, 1); best = np.minimum(best, np.hypot(X - a[0] - m * e[0], Y - a[1] - m * e[1]))
    M = np.zeros(s.x.size); M[I] = np.clip((w - best) / 0.10 + 0.5, 0, 1); s.paint(color, M.reshape(s.x.shape) * 0.92)
    for j, p in enumerate(dots):
        p = np.asarray(p, float) * size; R = dot * (1.7 if j % 3 == 0 else 1.0); u, v = np.abs(X - p[0]), np.abs(Y - p[1]); M = np.zeros(s.x.size); star = np.clip((R * 1.9 - (np.sqrt(u) + np.sqrt(v)) ** 2) / 0.12 + 0.5, 0, 1); M[I] = np.maximum(star, np.clip((R * 0.55 - np.hypot(u, v)) / 0.1 + 0.5, 0, 1)); s.paint(SNOW, M.reshape(s.x.shape))


def paint_sky(path):
    """Violet ink overhead, three folds of acid-green light, star signs joined up like bad tattoos, and a moon that something has bitten."""
    s = Sky(); e = s.el
    s.c = s.ramp([(-90, "#241a58"), (-8, "#3a2a86"), (0, "#6a4fd0"), (5, "#5a40bd"), (13, "#3b2793"), (24, "#23156a"), (42, "#170d4a"), (90, "#0f0834")])
    s.paint("#8f77ee", 0.75 * s.halftone(smooth(15, 0, e) * smooth(-3, 1, e) * 0.85, 1.5)); milky = s.fbm(6, 1.1, 1.0, 4); belt = np.exp(-((s.x * 0.5 + s.y * 0.62 - s.z * 0.6) / 0.24) ** 2); s.paint("#4a35b4", 0.8 * s.halftone(np.clip(belt * (0.7 + 0.8 * milky), 0, 1) * smooth(12, 30, e) * 0.62, 1.3))
    r = np.random.default_rng(3); n = 1500; az, el = r.uniform(0, 360, n), np.degrees(np.arcsin(r.uniform(0.08, 0.995, n))); size = r.choice([0, 1, 2], n, p=[.74, .21, .05])
    for a, b, z in zip(az, el, size):
        i, j = int((90 - b) / 180 * s.H), int(a / 360 * s.W); m = max(1, int(round((z + 1) / max(math.cos(math.radians(b)), 0.25)))); s.c[max(i - z // 2, 0):i + 1 + z // 2, np.arange(j, j + m) % s.W] = rgb(SNOW if z else "#b9a8ff")
    # star signs: a rat in boots, a fish that has been eaten, a hand, a cat with three eyes, a kettle, a boot, a snail
    T = "#cfc6ff"
    _strokes(s, 95, 60, 13, -8, [[(-1, -.1), (-.55, .42), (.15, .5), (.62, .22), (1, -.02), (.55, -.28), (-.2, -.3), (-1, -.1)], [(-1, -.1), (-1.35, .32), (-1.15, .8), (-1.5, 1)], [(.35, .42), (.32, .72), (.6, .6), (.62, .22)], [(-.45, -.28), (-.5, -.72), (-.2, -.72)], [(.35, -.28), (.32, -.72), (.62, -.72)]], T, dots=[(-1, -.1), (-.55, .42), (1, -.02), (.35, .42), (-.5, -.72), (.32, -.72), (-1.5, 1)])
    _strokes(s, 215, 58, 12, 12, [[(-1, 0), (.7, 0)], [(-.55, .4), (-.45, 0), (-.55, -.4)], [(-.15, .5), (-.05, 0), (-.15, -.5)], [(.25, .4), (.35, 0), (.25, -.4)], [(-1, 0), (-1.35, .38), (-1.35, -.38), (-1, 0)], [(.7, .38), (1.15, 0), (.7, -.38), (.55, 0), (.7, .38)]], T, dots=[(-1, 0), (.7, .38), (1.15, 0), (-.05, 0), (-1.35, .38), (-1.35, -.38)])
    _strokes(s, 330, 62, 12, -10, [[(-.8, .3), (-.75, .95), (-.35, .55), (.35, .55), (.75, .95), (.8, .3), (.55, -.45), (0, -.7), (-.55, -.45), (-.8, .3)], [(-.12, -.18), (.12, -.18), (0, -.32), (-.12, -.18)], [(0, -.32), (-.25, -.48)], [(0, -.32), (.25, -.48)], [(-.35, -.2), (-1.15, -.05)], [(.35, -.2), (1.15, -.05)]], T, dots=[(-.36, .12), (.36, .12), (0, .32), (-.75, .95), (.75, .95), (0, -.7)])
    _strokes(s, 20, 52, 11, 6, [[(-.6, -1), (-.62, -.2), (-.95, .15), (-.8, .35), (-.42, .1), (-.45, .95), (-.2, .98), (-.14, .28), (.05, .3), (.12, 1.0), (.36, .98), (.33, .25), (.5, .22), (.62, .7), (.82, .62), (.72, -.1), (.5, -.5), (.5, -1)], [(-.2, -.3), (.05, -.12), (.3, -.3), (.05, -.45), (-.2, -.3)]], T, dots=[(-.6, -1), (-.95, .15), (-.45, .95), (.12, 1.0), (.62, .7), (.5, -1), (.05, -.29)])
    _strokes(s, 270, 50, 11, 0, [[(-.8, -.7), (-.8, .9), (-.05, .9), (-.05, .05), (.5, -.1), (.95, -.35), (.95, -.7), (-.8, -.7)], [(-.05, .6), (-.35, .5)], [(-.05, .35), (-.35, .25)], [(-1.0, -.78), (1.1, -.78)]], T, dots=[(-.8, -.7), (-.8, .9), (-.05, .9), (.95, -.35), (1.1, -.78)])
    # the moon, bitten
    g = s.angle(*MOON); d = s.dir(*MOON); right = ck.unit(np.cross([0, 1.0, 0], d)); up = np.cross(d, right); X, Y = (s.x * right[0] + s.y * right[1] + s.z * right[2]) * 57.3, (s.x * up[0] + s.y * up[1] + s.z * up[2]) * 57.3; front = g < 40; R = 5.2
    bite = np.full_like(g, 1e9)
    for q in range(6):
        a = math.radians(-6 + 21 * q); bite = np.minimum(bite, np.hypot(X - 1.05 * R * math.cos(math.radians(46)) - 0.62 * R * math.cos(a + 2.35), Y - 1.05 * R * math.sin(math.radians(46)) - 0.62 * R * math.sin(a + 2.35)) - 0.21 * R)
    bite = np.minimum(bite, np.hypot(X - 1.05 * R * 0.695, Y - 1.05 * R * 0.72) - 0.60 * R); body = np.clip((R - g) / 0.12 + 0.5, 0, 1) * np.clip(bite / 0.12 + 0.5, 0, 1) * front
    s.paint("#a08cff", 0.9 * s.halftone(smooth(20, 6, g) * 0.75, 1.1)); s.paint(INK, np.clip((R + 0.45 - g) / 0.12 + 0.5, 0, 1) * np.clip((bite + 0.45) / 0.12 + 0.5, 0, 1) * front); s.paint(BONE, body)
    for x, y, q in ((-2.2, 1.6, 0.95), (-0.4, -2.2, 1.25), (-3.0, -1.5, 0.6), (1.6, -1.0, 0.55), (-0.6, 0.6, 0.5)):
        s.paint("#d9bd92", body * np.clip((q - np.hypot(X - x, Y - y)) / 0.1 + 0.5, 0, 1))
    s.paint("#c9a982", body * s.halftone(smooth(-1.0, -5.0, X * 0.7 + Y * 0.7) * 0.8, 0.62))
    for x, y, q in ((4.2, 6.4, 0.5), (6.3, 4.6, 0.36), (5.4, 7.6, 0.24), (7.4, 6.4, 0.2)):         # crumbs
        s.paint(BONE, np.clip((q - np.hypot(X - x, Y - y)) / 0.1 + 0.5, 0, 1) * front)
    clear = 1 - np.clip((9.5 - s.angle(*MOON)) / 0.2 + 0.5, 0, 1); w = lambda *q: lambda t: q[0] + sum(a * np.sin(2 * np.pi * (f * t + p)) for a, f, p in zip(q[1::3], q[2::3], q[3::3]))  # noqa: E731
    front_, pleat_ = ("#f6ffc8", LIME, "#3ff07a", "#1fb86c"), ("#d9ff86", "#4fe070", "#1da263", "#14705a"); dim, dimmer = ("#8fe08a", "#1f9f6a", "#157a62", "#175a62"), ("#5fbf80", "#177a5e", "#125e5a", "#184a5c")
    _curtain(s, 205, 480, w(33, 5, 1.6, .1, 2, 4.3, .4), w(21, 6, 2.2, .3), 5, (dim, dimmer), clear); _curtain(s, 255, 452, w(17.5, 5.5, 1.35, .30, 1.6, 3.9, .1), w(35, 8, 1.9, .55), 11, (front_, pleat_), clear); _curtain(s, 98, 268, w(12.5, 3.6, 1.2, .62, 1.3, 3.4, .2), w(20, 6, 1.0, .72), 23, (front_, pleat_), clear)
    a = np.radians(s.az)                                                                       # cut paper mountains with snow on them
    for amp, base, col, cap, seed in ((4.2, 3.4, "#4b38a8", "#a99cff", 3), (3.0, 0.8, "#2a1c74", "#d8d8ff", 9)):
        p = np.random.default_rng(seed).uniform(0, 6.28, 6); saw = lambda u: np.abs(u / math.pi % 2 - 1)  # noqa: E731
        ridge = base + amp * (sum(saw(a * k + q) * w for k, q, w in zip((4, 9, 17, 31), p, (0.55, 0.34, 0.2, 0.1))) - 0.25); s.paint(INK, np.clip((ridge + 0.22 - e) / 0.12 + 0.5, 0, 1)); m = np.clip((ridge - e) / 0.12 + 0.5, 0, 1); s.paint(col, m); snow = ridge - e - (0.55 + 0.55 * saw(a * 67 + p[4]) + 0.4 * saw(a * 41 + p[5])) * smooth(base - 0.6, base + amp * 0.7, ridge) * 1.3; s.paint(cap, m * np.clip(-snow / 0.1 + 0.5, 0, 1)); s.paint(cap, m * s.halftone(smooth(2.2, 0.0, snow) * 0.5, 0.7))
    s.paint("#3a2a86", smooth(-1.5, -5.0, e)); s.save(path, 0.005)


# ================================================================================================= small helpers (y counted in widths: 0..0.5)
def q(pts):
    return [(x, y * 2) for x, y in pts]


def rays(b, cx, cy, n, a, c, r=1.4, phase=0.0):
    for k in range(n):
        t0, t1 = 2 * math.pi * (k + phase) / n, 2 * math.pi * (k + phase + 0.5) / n; b.poly(q([(cx, cy), (cx + r * math.cos(t0), cy + r * math.sin(t0)), (cx + r * math.cos(t1), cy + r * math.sin(t1))]), a if k % 2 else c)


def disc(b, x, y, r, fill, ink=None, w=0.006, ry=None):
    b.disc(x, y * 2, r, fill, ink, w, ry)


def bone(b, p0, p1, r, fill=BONE, ink=INK, w=0.008):
    p0, p1 = np.array(p0), np.array(p1); d = (p1 - p0) / np.linalg.norm(p1 - p0); n = np.array([-d[1], d[0]])
    for grow, c in ((w, ink), (0, fill)):
        for p, s_ in ((p0, -1), (p1, 1)):
            for e in (-1, 1):
                disc(b, *(p + n * e * r * 0.62 + d * s_ * r * 0.2), r * 0.72 + grow, c)
        a = r * 0.42 + grow; b.poly(q([p0 + n * a, p1 + n * a, p1 - n * a, p0 - n * a]), c)


def bolt(b, x, y, s, fill, ink=INK, flip=1):
    z = [(0.02, -0.20), (0.075, -0.20), (0.03, -0.03), (0.075, -0.03), (-0.045, 0.21), (-0.01, 0.045), (-0.055, 0.045)]; b.poly(q([(x + flip * u * s, y + v * s) for u, v in z]), fill, ink, 0.009)


def stars(b, seed, n, color, lo=0.002, hi=0.005):
    r = np.random.default_rng(seed)
    for _ in range(n):
        disc(b, r.uniform(0, 1), r.uniform(0, 0.5), r.uniform(lo, hi), color)


# ================================================================================================= murals
def m_comet(w, h):
    """A skull that is also a comet and is enjoying it."""
    b = Brush(w, h, PLUM); stars(b, 4, 80, LILAC); b.dots(lambda x, y: 0.55 * smooth(0.45, 1.0, y), VIOLET, 0.02)
    for k, (c, dy, r) in enumerate(((GREEN, 0.0, 0.215), (LIME, 0.012, 0.165), (SNOW, 0.02, 0.115), (ORANGE, 0.026, 0.07))):
        n = 7; top = [(0.30 + 0.115 * j + 0.03 * (j % 2), 0.26 - r + dy - 0.045 * j * (1 - k * 0.12) + (0.045 if j % 2 else 0)) for j in range(n)]; bot = [(0.30 + 0.115 * j + 0.03 * (j % 2), 0.26 + r + dy - 0.025 * j * (1 - k * 0.2) - (0.040 if j % 2 else 0)) for j in range(n)]; tip = [(1.05, 0.26 - r * 0.3 - 0.16), (1.05, 0.26 + r * 0.5 - 0.07)]
        b.poly(q(top + tip + bot[::-1]), c, INK, 0.007)
    b.poly(b.round(q([(0.075, 0.23), (0.11, 0.10), (0.23, 0.045), (0.36, 0.085), (0.42, 0.20), (0.385, 0.32), (0.33, 0.37), (0.31, 0.44), (0.19, 0.455), (0.14, 0.41), (0.13, 0.35), (0.085, 0.31)])), BONE, INK, 0.013); b.dots(lambda x, y: 0.8 * smooth(0.24, 0.42, x) * (((x - 0.25) / 0.165) ** 2 + ((y / 2 - 0.245) / 0.18) ** 2 < 1), "#e0bd8c", 0.013, (0.05, 0.1, 0.43, 0.9))
    disc(b, 0.17, 0.225, 0.052, INK, None, 0, 0.060); disc(b, 0.305, 0.215, 0.050, INK, None, 0, 0.058); disc(b, 0.16, 0.235, 0.022, ORANGE); disc(b, 0.294, 0.225, 0.021, ORANGE); disc(b, 0.155, 0.23, 0.008, SNOW); disc(b, 0.289, 0.220, 0.008, SNOW); b.poly(q([(0.232, 0.275), (0.255, 0.325), (0.21, 0.325)]), INK)
    b.poly(q([(0.145, 0.355), (0.335, 0.345), (0.312, 0.425), (0.175, 0.435)]), INK)
    for k in range(5):
        x = 0.155 + 0.034 * k; b.poly(q([(x, 0.358), (x + 0.028, 0.357), (x + 0.027, 0.388), (x + 0.002, 0.389)]), SNOW); b.poly(q([(x + 0.012, 0.397), (x + 0.037, 0.395), (x + 0.034, 0.424), (x + 0.014, 0.426)]), SNOW if k != 2 else AMBER)
    return b


def m_horns(w, h):
    """A mitten that has found its music."""
    b = Brush(w, h, "#dfe3ff"); rays(b, 0.5, 0.30, 17, "#dfe3ff", LILAC); b.dots(lambda x, y: 0.7 * smooth(0.22, 0.5, abs(x - 0.5)), VIOLET, 0.019)
    b.poly(b.round(q([(0.385, 0.52), (0.375, 0.36), (0.345, 0.26), (0.36, 0.13), (0.375, 0.045), (0.415, 0.022), (0.45, 0.05), (0.452, 0.15), (0.47, 0.185), (0.53, 0.185), (0.548, 0.15), (0.55, 0.05), (0.585, 0.022), (0.625, 0.045), (0.64, 0.13), (0.655, 0.26), (0.625, 0.36), (0.615, 0.52)])), ORANGE, INK, 0.013); b.poly(b.round(q([(0.36, 0.30), (0.30, 0.245), (0.285, 0.19), (0.32, 0.165), (0.37, 0.205), (0.46, 0.235), (0.545, 0.245), (0.555, 0.30), (0.50, 0.325), (0.42, 0.325)])), "#ff8a42", INK, 0.011)
    for x0 in (0.475, 0.535):
        b.poly(b.round(q([(x0 - 0.026, 0.195), (x0, 0.178), (x0 + 0.026, 0.195), (x0 + 0.024, 0.255), (x0 - 0.024, 0.255)])), "#ff8a42", INK, 0.008)
    for j, c in enumerate((SNOW, INK, LIME, INK, SNOW)):
        y = 0.385 + 0.023 * j; b.poly(q([(0.36, y), (0.64, y), (0.64, y + 0.0235), (0.36, y + 0.0235)]), c)
    for k in range(9):
        x = 0.362 + 0.031 * k; b.poly(q([(x, 0.4995), (x + 0.0155, 0.408), (x + 0.031, 0.4995)]), ORANGE)
    b.line(q([(0.36, 0.383), (0.64, 0.383)]), INK, 0.009); b.dots(lambda x, y: 0.55 * (abs(x - 0.6) < 0.028) * (0.08 < y < 0.72), "#d84a10", 0.012, (0.56, 0.05, 0.64, 0.74)); bolt(b, 0.17, 0.24, 1.0, LIME); bolt(b, 0.83, 0.24, 1.0, LIME, INK, -1)
    for x, y, s_ in ((0.055, 0.12, 0.030), (0.95, 0.10, 0.028), (0.06, 0.40, 0.024), (0.94, 0.41, 0.030), (0.285, 0.08, 0.022), (0.71, 0.07, 0.022)):
        b.poly(q([(x + (s_ if k % 2 == 0 else s_ * 0.42) * math.sin(math.pi * k / 5), y - (s_ if k % 2 == 0 else s_ * 0.42) * math.cos(math.pi * k / 5)) for k in range(10)]), ORANGE, INK, 0.005)
    return b


def eye(b, x, y, r, iris, look=(0, 0), lid=None):
    disc(b, x, y, r, SNOW, INK, r * 0.12)
    for k in range(5):
        a = 2.2 + k * 0.45; b.line(q([(x + r * 0.9 * math.cos(a), y + r * 0.9 * math.sin(a)), (x + r * 0.70 * math.cos(a + 0.2), y + r * 0.70 * math.sin(a + 0.2)), (x + r * 0.56 * math.cos(a), y + r * 0.56 * math.sin(a))]), ORANGE, max(0.003, r * 0.05))
    u, v = x + look[0] * r * 0.32, y + look[1] * r * 0.32; disc(b, u, v, r * 0.52, iris, INK, r * 0.07); disc(b, u, v, r * 0.25, INK); disc(b, u - r * 0.17, v - r * 0.18, r * 0.11, SNOW)
    if lid is not None:
        t = np.linspace(math.pi, 2 * math.pi, 16); b.poly(q([(x + r * 1.02 * math.cos(a), y + r * 1.02 * math.sin(a)) for a in t] + [(x + r * 0.9, y - r * 0.18), (x, y - r * 0.34), (x - r * 0.9, y - r * 0.18)]), lid, INK, r * 0.10)


def m_orbit(w, h):
    """Eyeballs on their orbits. The sun is a drain."""
    b = Brush(w, h, VIOLET); b.dots(lambda x, y: 0.75 * smooth(0.15, 0.62, math.hypot(x - 0.5, (y - 0.5) * 0.5) * 1.3), PLUM, 0.021); stars(b, 9, 60, LILAC)
    for rx, ry in ((0.20, 0.075), (0.33, 0.135), (0.47, 0.20)):
        t = np.linspace(0, 2 * math.pi, 70); b.line(q([(0.5 + rx * math.cos(a), 0.25 + ry * math.sin(a)) for a in t]), INK, 0.013); b.line(q([(0.5 + rx * math.cos(a), 0.25 + ry * math.sin(a)) for a in t]), LILAC, 0.005)
    b.poly(q([(0.5 + (0.135 if k % 2 else 0.098) * math.sin(math.pi * k / 11), 0.25 - (0.135 if k % 2 else 0.098) * math.cos(math.pi * k / 11)) for k in range(22)]), ORANGE, INK, 0.010); disc(b, 0.5, 0.25, 0.082, AMBER, INK, 0.008)
    for s_ in (-1, 1):
        disc(b, 0.5 + s_ * 0.030, 0.235, 0.014, INK); b.line(q([(0.5 + s_ * 0.052, 0.208), (0.5 + s_ * 0.016, 0.220)]), INK, 0.008)
    b.line(q([(0.462, 0.281), (0.475, 0.270), (0.488, 0.283), (0.50, 0.270), (0.513, 0.283), (0.526, 0.270), (0.539, 0.281)]), INK, 0.008)
    eye(b, 0.155, 0.155, 0.074, GREEN, (0.6, 0.4), LIME); eye(b, 0.79, 0.375, 0.086, ORANGE, (-0.7, -0.4), LILAC); eye(b, 0.375, 0.375, 0.040, VIOLET, (0.5, -0.6)); eye(b, 0.655, 0.165, 0.034, GREEN, (-0.5, 0.6), ORANGE)
    disc(b, 0.88, 0.115, 0.050, LIME, INK, 0.008); t = np.linspace(-0.35, math.pi + 0.35, 24); ring = [(0.88 + 0.098 * math.cos(a), 0.115 + 0.030 * math.sin(a) - 0.02 * math.cos(a)) for a in t]; b.line(q(ring), INK, 0.021); b.line(q(ring), SNOW, 0.011); bone(b, (0.06, 0.405), (0.20, 0.445), 0.026)
    return b


def m_snowman(w, h):
    """The snowman has had a long night."""
    b = Brush(w, h, GREEN); rays(b, 0.40, 0.28, 19, GREEN, "#1cbc66"); b.dots(lambda x, y: 0.7 * smooth(0.55, 1.0, x), LIME, 0.021)
    for k in range(9):
        a = math.radians(-54 + 13.5 * k); r1 = 0.30 + 0.05 * (k % 2); x0, y0 = 0.38 + 0.155 * math.sin(a), 0.26 - 0.155 * math.cos(a); x1, y1 = 0.38 + r1 * math.sin(a), 0.26 - r1 * math.cos(a) * 0.86; b.line(q([(x0, y0), (x1, y1)]), INK, 0.017); b.line(q([(x0 * 0.45 + x1 * 0.55, y0 * 0.45 + y1 * 0.55), (x1 + 0.035, y1 + 0.022)]), INK, 0.009)
    b.poly(b.round(q([(0.19, 0.27), (0.22, 0.14), (0.34, 0.075), (0.48, 0.10), (0.57, 0.21), (0.565, 0.34), (0.51, 0.43), (0.50, 0.52), (0.26, 0.52), (0.245, 0.43)])), SNOW, INK, 0.014); b.dots(lambda x, y: 0.75 * smooth(0.40, 0.56, x) * (((x - 0.38) / 0.185) ** 2 + ((y / 2 - 0.27) / 0.19) ** 2 < 1), LILAC, 0.015, (0.18, 0.14, 0.58, 0.94))
    disc(b, 0.30, 0.215, 0.036, INK); disc(b, 0.44, 0.205, 0.030, INK); disc(b, 0.292, 0.205, 0.010, LIME); disc(b, 0.434, 0.197, 0.009, LIME); b.line(q([(0.255, 0.155), (0.335, 0.175)]), INK, 0.013); b.line(q([(0.41, 0.165), (0.475, 0.140)]), INK, 0.013)
    b.poly(q([(0.355, 0.238), (0.90, 0.255), (0.355, 0.300)]), ORANGE, INK, 0.012)
    for k in range(6):
        x = 0.415 + 0.07 * k; b.line(q([(x, 0.247 + 0.003 * k), (x - 0.008, 0.268)]), "#c4430c", 0.007)
    for k in range(8):
        x = 0.245 + 0.036 * k; y = 0.365 + 0.028 * math.sin(math.pi * k / 7); b.poly(b.round(q([(x, y - 0.014), (x + 0.015, y - 0.004), (x + 0.010, y + 0.015), (x - 0.011, y + 0.013), (x - 0.015, y - 0.004)])), INK)
    b.poly(q([(0.225, 0.435), (0.525, 0.425), (0.545, 0.475), (0.21, 0.485)]), ORANGE, INK, 0.010); b.poly(q([(0.47, 0.455), (0.57, 0.445), (0.62, 0.52), (0.50, 0.52)]), ORANGE, INK, 0.010)
    for k in range(6):
        x = 0.245 + 0.05 * k; b.line(q([(x, 0.437), (x - 0.004, 0.480)]), AMBER, 0.010)
    for x, y, L in ((0.75, 0.09, 0.05), (0.86, 0.38, 0.06), (0.70, 0.42, 0.04), (0.93, 0.15, 0.035), (0.09, 0.11, 0.045), (0.08, 0.37, 0.05)):
        for a in (0, 60, 120):
            u, v = L * math.cos(math.radians(a)), L * math.sin(math.radians(a)); b.line(q([(x - u, y - v), (x + u, y + v)]), SNOW, 0.010)
    return b


def m_mammoth(w, h):
    """Kept in ice since the first encore. It can still see you."""
    b = Brush(w, h, "#8f9bff"); b.dots(lambda x, y: 0.55 * smooth(0.0, 0.8, y), VIOLET, 0.02); b.poly(q([(0.05, 0.075), (0.86, 0.045), (0.955, 0.10), (0.945, 0.45), (0.83, 0.47), (0.06, 0.465)]), "#bfd2ff", INK, 0.012); b.poly(q([(0.86, 0.045), (0.955, 0.10), (0.945, 0.45), (0.83, 0.47)]), "#93a8f5", INK, 0.008)
    b.poly(b.round(q([(0.14, 0.44), (0.12, 0.30), (0.17, 0.19), (0.30, 0.135), (0.40, 0.155), (0.47, 0.085), (0.56, 0.075), (0.635, 0.12), (0.665, 0.20), (0.70, 0.31), (0.745, 0.375), (0.79, 0.36), (0.79, 0.395), (0.74, 0.425), (0.68, 0.40), (0.625, 0.32), (0.585, 0.315), (0.575, 0.44), (0.49, 0.44), (0.48, 0.35), (0.30, 0.355), (0.285, 0.44)])), PLUM, INK, 0.010)
    for k in range(22):                                                                        # shaggy
        x = 0.15 + 0.0205 * k; y = 0.335 + 0.02 * math.sin(k * 1.9); b.poly(q([(x - 0.017, y - 0.03), (x + 0.017, y - 0.03), (x + 0.004, y + 0.055)]), "#3c2788", INK, 0.003)
    b.poly(b.round(q([(0.47, 0.17), (0.515, 0.145), (0.545, 0.19), (0.535, 0.265), (0.49, 0.28), (0.46, 0.23)])), "#3c2788", INK, 0.007); eye(b, 0.60, 0.175, 0.040, LIME, (0.5, 0.3))
    for o, c in ((0.030, INK), (0.018, BONE)):
        b.line(q([(0.635, 0.275), (0.655, 0.36), (0.72, 0.43), (0.80, 0.415), (0.835, 0.33)]), c, o)
    for k in range(6):
        a = math.radians(-52 + 20 * k); b.poly(q([(0.53 + 0.055 * math.sin(a) - 0.017, 0.10 - 0.02 * math.cos(a)), (0.53 + 0.11 * math.sin(a), 0.082 - 0.085 * math.cos(a)), (0.53 + 0.055 * math.sin(a) + 0.017, 0.10 - 0.02 * math.cos(a))]), ORANGE, INK, 0.006)
    for p in ([(0.09, 0.12), (0.17, 0.10), (0.11, 0.21)], [(0.72, 0.09), (0.80, 0.085), (0.77, 0.18)], [(0.33, 0.40), (0.42, 0.39), (0.36, 0.445)]):
        b.poly(q(p), "#e6eeff")
    for p in ([(0.10, 0.30), (0.17, 0.26), (0.15, 0.17)], [(0.80, 0.22), (0.75, 0.27), (0.82, 0.31), (0.78, 0.36)], [(0.40, 0.08), (0.44, 0.12), (0.41, 0.16)]):
        b.line(q(p), SNOW, 0.006)
    return b


KNIT = {"skull": ["..#####..", ".#######.", "##..#..##", "##..#..##", ".###.###.", "..#####..", "..#.#.#.."], "bolt": ["...##", "..##.", ".##..", "#####", "..##.", ".##..", ".#..."], "flake": ["#..#..#", ".#.#.#.", "..###..", "#######", "..###..", ".#.#.#.", "#..#..#"]}


def knit(cols=96, rows=48):
    """A sweater pattern as color indices."""
    g = np.zeros((rows, cols), int); zig = lambda y, c, p=8: [g.__setitem__((y + min(x % p, p - x % p), x), c) for x in range(cols)]  # noqa: E731

    def row(y, name, c, step, off=0):
        P = KNIT[name]
        for x0 in range(off, cols, step):
            for j, line in enumerate(P):
                for i, ch in enumerate(line):
                    if ch == "#":
                        g[y + j, (x0 + i) % cols] = c
    g[0:2] = 2; zig(3, 1); zig(4, 1); row(11, "skull", 1, 16, 3); row(11, "flake", 3, 16, 13 + 0) if False else None
    g[20:22] = 2; g[22, ::2] = 2; row(25, "bolt", 3, 8, 1); g[33, 1::2] = 2; g[34:36] = 2; row(38, "flake", 1, 12, 2); g[46:48] = 2
    for x in range(13, cols, 16):
        g[14:16, x:x + 2] = 3
    return g


def m_knit(w, h):
    """Grandmother's sweater, for people who bite."""
    g = np.tile(knit(), (1, 1)); rows, cols = g.shape; pal = np.array([rgb("#37228c"), rgb(SNOW), rgb(ORANGE), rgb(LIME)]); y, x = np.mgrid[0:h, 0:w]; u, v = x / w * cols, y / h * rows; fx = np.abs(u - np.floor(u) - 0.5) * 2; v2 = v + 0.42 * (1 - fx); j = np.floor(v2).astype(int) % rows; i = np.floor(u).astype(int) % cols
    fy = v2 - np.floor(v2); shade = 0.78 + 0.28 * np.sin(np.pi * fy) ** 0.7; shade = shade * (0.80 + 0.20 * smooth(0.0, 0.22, np.minimum(fx, 1 - fx * 0.98) + 0.05)); return np.clip(pal[g[j, i]] * shade[..., None], 0, 1)


def m_flakes(w, h):
    """Snowflakes, made of what was left."""
    b = Brush(w, h, "#2f1f7c"); b.dots(lambda x, y: 0.65 * smooth(0.1, 1.0, y), VIOLET, 0.021)
    for k, (x, y, r) in enumerate(((0.17, 0.25, 0.150), (0.5, 0.25, 0.165), (0.83, 0.25, 0.150))):
        for a in range(6):
            t = math.radians(60 * a + 15 * k); d = np.array([math.cos(t), math.sin(t)]); bone(b, np.array([x, y]) + d * r * 0.22, np.array([x, y]) + d * r, 0.024, BONE if k != 1 else ORANGE); n = np.array([-d[1], d[0]])
            for e in (-1, 1):
                p = np.array([x, y]) + d * r * 0.60; b.line(q([p, p + (d * 0.6 + n * e * 0.8) * r * 0.30]), INK, 0.014); b.line(q([p, p + (d * 0.6 + n * e * 0.8) * r * 0.30]), (LIME, SNOW, LIME)[k], 0.007)
        disc(b, x, y, r * 0.27, (LIME, SNOW, LIME)[k], INK, 0.008)
        for e in (-1, 1):
            disc(b, x + e * r * 0.10, y - r * 0.04, r * 0.055, INK)
        b.line(q([(x - r * 0.10, y + r * 0.11), (x + r * 0.10, y + r * 0.11)]), INK, 0.006)
    for x, y in ((0.335, 0.08), (0.335, 0.42), (0.665, 0.08), (0.665, 0.42), (0.03, 0.06), (0.97, 0.44), (0.03, 0.44), (0.97, 0.06)):
        b.poly(q([(x, y - 0.032), (x + 0.010, y - 0.010), (x + 0.032, y), (x + 0.010, y + 0.010), (x, y + 0.032), (x - 0.010, y + 0.010), (x - 0.032, y), (x - 0.010, y - 0.010)]), LILAC)
    return b


CELLS = [(m_comet, lambda a: weather(a, 41, "block", "#6d6aa8", 0.30)), (m_horns, lambda a: weather(a, 42, "block", "#6d6aa8", 0.30)), (m_orbit, lambda a: weather(a, 43, "block", "#6d6aa8", 0.30)), (m_snowman, lambda a: weather(a, 44, "block", "#6d6aa8", 0.30)),
         (m_mammoth, lambda a: weather(a, 45, "block", "#6d6aa8", 0.30)), (m_knit, None), (m_flakes, lambda a: weather(a, 47, "sheet", "#4a4590", 0.22)), (m_knit, lambda a: weather(a[:, ::-1], 48, "none", "#6d6aa8", 0.22))]


def mural_material(mf):
    rev = ck.atlas_texture("sw_murals", CELLS, 2, 4, (2048, 2048), open(__file__).read())
    return mf.Material("coat_mural_stone", gen="sw_murals", params=dict(rev=rev), tile=1.0, size=2048, roughness=1.0, metallic=0.0, normal=0.0)


# ================================================================================================= pictures in the snow (cut out)
class Cut(Brush):
    """A brush that also remembers where it painted."""
    def __init__(self, w, h, ss=2):
        Brush.__init__(self, w, h, "#7f86d8", ss); self.a = Image.new("L", (self.w, self.h), 0); self.m = ImageDraw.Draw(self.a)

    def poly(self, pts, fill, ink=None, w=0.006):
        Brush.poly(self, pts, fill, ink, w); p = self.P(pts); self.m.polygon(p, fill=255)
        if ink is not None:
            self.m.line(p + p[:2], fill=255, width=max(1, int(w * self.w)), joint="curve")

    def line(self, pts, fill, w=0.01):
        Brush.line(self, pts, fill, w); p = self.P(pts); r = w * self.w / 2; self.m.line(p, fill=255, width=max(1, int(2 * r)), joint="curve")
        for x, y in (p[0], p[-1]):
            self.m.ellipse([x - r, y - r, x + r, y + r], fill=255)

    def disc(self, x, y, r, fill, ink=None, w=0.006, ry=None):
        Brush.disc(self, x, y, r, fill, ink, w, ry); X, Y, R, S = x * self.w, y * self.h, r * self.w, (ry or r) * self.w; self.m.ellipse([X - R, Y - S, X + R, Y + S], fill=255)

    def rgba(self):
        z = (self.w // self.ss, self.h // self.ss); return np.dstack([np.asarray(self.im.resize(z, Image.LANCZOS), float), np.asarray(self.a.resize(z, Image.LANCZOS), float)]) / 255.0


def spatter(b, cx, cy, r0, r1, n, colors, seed):
    r = np.random.default_rng(seed)
    for k in range(n):
        a, d = r.uniform(0, 6.28), r0 + (r1 - r0) * r.random() ** 1.6; x, y, s_ = cx + d * math.cos(a), cy + d * 0.8 * math.sin(a), r.uniform(0.003, 0.013) * (1.3 - (d - r0) / (r1 - r0))
        if 0.02 < x < 0.98 and 0.02 < y < 0.48:
            disc(b, x, y, s_, colors[k % len(colors)])


def c_galaxy(w, h):
    """A spiral sprayed by someone running in circles."""
    b = Cut(w, h)
    for arm, (c0, c1) in enumerate(((ORANGE, AMBER), (VIOLET, LILAC), (ORANGE, AMBER), (VIOLET, LILAC))):
        t = np.linspace(0.12, 1, 60); a = arm * math.pi / 2 + 3.9 * t; P = [(0.5 + 0.46 * u * math.cos(z), 0.25 + 0.215 * u * math.sin(z)) for u, z in zip(t, a)]
        for wd, c in ((0.062, c0), (0.022, c1)):
            for k in range(0, 56, 3):
                b.line(q(P[k:k + 5]), c, wd * (0.45 + 0.75 * math.sin(math.pi * min(1, t[k] * 1.02)) ** 0.8))
    disc(b, 0.5, 0.25, 0.066, LIME, INK, 0.012); eye(b, 0.5, 0.25, 0.046, GREEN, (0, -0.3)); spatter(b, 0.5, 0.25, 0.12, 0.47, 90, (ORANGE, VIOLET, INK, LIME), 5); return b


def c_skull(w, h):
    b = Cut(w, h)
    for e in (-1, 1):                                                                         # crossed skis
        p0, p1 = (0.5 - e * 0.40, 0.45), (0.5 + e * 0.36, 0.07); tip = (0.5 + e * 0.42, 0.075)
        for wd, c in ((0.052, INK), (0.034, ORANGE if e > 0 else LIME)):
            b.line(q([p0, p1, tip]), c, wd)
        b.line(q([(0.5 - e * 0.17, 0.335), (0.5 - e * 0.09, 0.295)]), INK, 0.05)
    b.poly(b.round(q([(0.36, 0.20), (0.40, 0.085), (0.5, 0.045), (0.60, 0.085), (0.64, 0.20), (0.62, 0.30), (0.575, 0.335), (0.57, 0.42), (0.43, 0.42), (0.425, 0.335), (0.38, 0.30)])), BONE, INK, 0.016); disc(b, 0.445, 0.215, 0.042, INK, None, 0, 0.05); disc(b, 0.555, 0.215, 0.042, INK, None, 0, 0.05); disc(b, 0.445, 0.225, 0.014, LIME); disc(b, 0.555, 0.225, 0.014, LIME); b.poly(q([(0.5, 0.265), (0.516, 0.30), (0.484, 0.30)]), INK)
    for k in range(5):
        b.line(q([(0.45 + 0.025 * k, 0.345), (0.45 + 0.025 * k, 0.405)]), INK, 0.007)
    for k in range(5):
        a = math.radians(-46 + 23 * k); b.poly(q([(0.5 + 0.11 * math.sin(a) - 0.02, 0.095 - 0.02 * math.cos(a)), (0.5 + 0.17 * math.sin(a), 0.115 - 0.115 * math.cos(a)), (0.5 + 0.11 * math.sin(a) + 0.02, 0.095 - 0.02 * math.cos(a))]), VIOLET, INK, 0.008)
    return b


SH, SD = "#787de0", "#4d48b8"                                                                   # shadow in a dent, and its deep edge


DEEP, MIDB = "#251a86", "#5a57dc"


def c_devil(w, h):
    """Snow angel, other department."""
    b = Cut(w, h); body = [(0.42, 0.25), (0.405, 0.16), (0.44, 0.10), (0.5, 0.085), (0.56, 0.10), (0.595, 0.16), (0.58, 0.25), (0.63, 0.36), (0.655, 0.455), (0.565, 0.47), (0.5, 0.39), (0.435, 0.47), (0.345, 0.455), (0.37, 0.36)]
    for c, k in ((DEEP, 1.0), (MIDB, 0.90)):
        for e in (-1, 1):
            n = 6; fan = [(0.5 + e * 0.05, 0.17)] + [(0.5 + e * k * (0.44 - 0.030 * abs(j - 2.2)) * math.cos(math.radians(-32 + 17 * j)), 0.225 + k * (0.36 - 0.02 * j) * math.sin(math.radians(-32 + 17 * j))) for j in range(n)] + [(0.5 + e * 0.07, 0.31)]; out = [fan[0]]
            for p0, p1 in zip(fan[1:-1], fan[2:]):
                out += [p0, ((p0[0] + p1[0]) / 2 * 0.93 + 0.5 * 0.07, (p0[1] + p1[1]) / 2 * 0.95 + 0.0125)]
            b.poly(q(out + [fan[-1]]), c)
        b.poly(b.round(q([(0.5 + (x - 0.5) * k, 0.27 + (y - 0.27) * k) for x, y in body])), c)
        for e in (-1, 1):
            b.poly(q([(0.5 + e * 0.028, 0.105), (0.5 + e * 0.062 * k, 0.018 + 0.01 * (1 - k)), (0.5 + e * 0.082, 0.112)]), DEEP if c == DEEP else ORANGE)
    tail = [(0.56, 0.42), (0.66, 0.47), (0.76, 0.42), (0.80, 0.36)]; b.line(b.round(q(tail))[:42], DEEP, 0.034); b.poly(q([(0.80, 0.28), (0.862, 0.392), (0.748, 0.400)]), DEEP); b.line(b.round(q(tail))[:42], ORANGE, 0.016); b.poly(q([(0.80, 0.31), (0.838, 0.375), (0.773, 0.382)]), ORANGE); b.line(q([(0.462, 0.148), (0.488, 0.170)]), LIME, 0.018); b.line(q([(0.538, 0.148), (0.512, 0.170)]), LIME, 0.018); return b


def c_foot(w, h):
    """One footprint. The heel is at the left."""
    b = Cut(w, h); sole = [(0.04, 0.25), (0.07, 0.15), (0.17, 0.11), (0.33, 0.135), (0.48, 0.085), (0.62, 0.075), (0.70, 0.13), (0.715, 0.25), (0.69, 0.36), (0.60, 0.42), (0.47, 0.405), (0.32, 0.375), (0.17, 0.395), (0.07, 0.35)]
    toes = [(0.80, 0.095, 0.062), (0.845, 0.19, 0.056), (0.845, 0.278, 0.050), (0.82, 0.355, 0.044), (0.775, 0.42, 0.038)]
    for c, k, o in ((SD, 1.0, 0.0), (SH, 0.90, 0.010), ("#7a7cdb", 0.66, 0.02)):
        b.poly(b.round(q([(0.40 + (x - 0.40) * k, 0.25 + (y - 0.25) * k + o) for x, y in sole])), c)
        for x, y, r in toes:
            disc(b, x, y + o * 0.6, r * k, c, None, 0, r * 0.86 * k)
    for x, y, r in toes:                                                                        # claws
        b.poly(q([(x + r * 0.95, y - 0.016), (x + r * 1.0 + 0.052, y + 0.004), (x + r * 0.95, y + 0.020)]), SD)
    return b


def c_tracks(w, h):
    """Two skis, one mistake."""
    b = Cut(w, h); t = np.linspace(0, 1, 90)
    for o in (-0.017, 0.017):
        a = np.linspace(-math.pi / 2, 1.5 * math.pi, 50); loop = [(0.56 + (0.125 + o) * math.cos(z), 0.235 + (0.125 + o) * math.sin(z)) for z in a[::-1]]; P = [(x, 0.36 + o + 0.05 * math.sin(3 * x)) for x in np.linspace(0.01, 0.5, 20)] + [(0.56 + (0.125 + o) * math.cos(z), 0.235 + (0.125 + o) * math.sin(z)) for z in np.linspace(math.pi / 2, -math.pi * 1.35, 44)] + [(x, 0.30 + o - 0.14 * (x - 0.45)) for x in np.linspace(0.74, 0.985, 8)]; b.line(q(P), SD, 0.013); b.line(q([(x, y + 0.002) for x, y in P]), SH, 0.006)
    for k in range(13):                                                                       # and a bird that saw it
        x, y = 0.06 + 0.072 * k, 0.095 + 0.045 * math.sin(k * 0.7) + 0.012 * (k % 2)
        for a in (-0.55, 0, 0.55):
            b.line(q([(x, y), (x + 0.028 * math.cos(a), y + 0.028 * math.sin(a))]), SD, 0.007)
        b.line(q([(x, y), (x - 0.015, y)]), SD, 0.006)
    return b


def c_grin(w, h):
    """A sprayed grin with too many teeth."""
    b = Cut(w, h); t = np.linspace(0, 1, 26); top = [(0.03 + 0.94 * u, 0.13 + 0.15 * math.sin(math.pi * u)) for u in t]; bot = [(0.03 + 0.94 * u, 0.13 + 0.345 * math.sin(math.pi * u)) for u in t]; b.poly(q(top + bot[::-1]), INK, ORANGE, 0.024)
    for k in range(11):
        u0, u1 = 0.07 + 0.079 * k, 0.07 + 0.079 * (k + 1) - 0.010; f = lambda u, m: (0.03 + 0.94 * u, 0.13 + m * math.sin(math.pi * u)); um = (u0 + u1) / 2  # noqa: E731,B023
        b.poly(q([f(u0, 0.165), f(u1, 0.165), f(um, 0.235)] if k % 3 else [f(u0, 0.165), f(u1, 0.165), f(u1, 0.225), f(u0, 0.225)]), SNOW if k != 7 else AMBER); b.poly(q([f(u0 + 0.03, 0.33), f(u1 + 0.02, 0.33), f(um + 0.028, 0.262)]), SNOW)
    b.poly(b.round(q([(0.40, 0.44), (0.44, 0.385), (0.52, 0.38), (0.58, 0.42), (0.585, 0.475), (0.42, 0.478)])), LIME, INK, 0.010); b.line(q([(0.50, 0.40), (0.505, 0.47)]), GREEN, 0.012); b.dots(lambda x, y: 0.0, INK, 0.1)
    for x, L in ((0.12, 0.10), (0.27, 0.05), (0.70, 0.07), (0.86, 0.12)):
        y = 0.13 + 0.345 * math.sin(math.pi * (x - 0.03) / 0.94); b.line(q([(x, y), (x, min(y + L, 0.485))]), ORANGE, 0.013)
    for e in (-1, 1):
        x = 0.5 + e * 0.20; b.line(q([(x - 0.05, 0.03), (x + 0.05, 0.12)]), VIOLET, 0.028); b.line(q([(x - 0.05, 0.12), (x + 0.05, 0.03)]), VIOLET, 0.028)
    return b


def c_splash(w, h):
    """A paint tin that did not make it."""
    b = Cut(w, h); r = np.random.default_rng(8)
    for (cx, cy, R, c, c2, sd) in ((0.34, 0.27, 0.20, LIME, GREEN, 2), (0.67, 0.22, 0.165, ORANGE, AMBER, 5)):
        g = np.random.default_rng(sd); n = 19; P = []
        for k in range(n):
            a = 2 * math.pi * k / n; m = R * (1.0 if k % 2 else 0.56) * g.uniform(0.75, 1.12); P.append((cx + 1.25 * m * math.cos(a), cy + 0.98 * m * math.sin(a)))
        b.poly(b.round(q(P)), c); b.poly(b.round(q([(cx + (x - cx) * 0.55, cy + (y - cy) * 0.55) for x, y in P])), c2); spatter(b, cx, cy, R * 0.9, R * 1.5, 26, (c, c2), sd)
    return b


DECALS = [c_galaxy, c_skull, c_devil, c_foot, c_tracks, c_grin, c_splash, c_galaxy]


def _decals(size=1024, seed=0, rev="", **_):
    out = np.zeros((size, size, 4)); cw, ch = size // 2, size // 4
    for k, fn in enumerate(DECALS):
        a = fn(cw, ch).rgba(); m = nz.fbm2(np.arange(cw)[None] / 26.0 + 9 * k, np.arange(ch)[:, None] / 26.0, 4, seed=k); a[..., 3] *= 1.0 if k in (2, 3, 4) else (m > -0.42); a[[0, -1]] = a[[0, -1]] * [1, 1, 1, 0]; a[:, [0, -1]] = a[:, [0, -1]] * [1, 1, 1, 0]; r, c = divmod(k, 2); out[r * ch:(r + 1) * ch, c * cw:(c + 1) * cw] = a
    one = np.ones((size, size)); return dict(albedo=out[..., :3], height=one * 0.5, rough=one * 0.8, metal=one * 0, ao=one, alpha=out[..., 3])


def decal_material(mf):
    from mapforge import texgen as tg
    tg.GENERATORS["sw_decals"] = _decals
    return mf.Material("coat_snowart_soil", gen="sw_decals", params=dict(rev=ck.source_hash(_decals, Cut, *DECALS)), tile=1.0, size=1024, roughness=0.9, metallic=0.0, normal=0.0, transparency="cutout", alpha_cutoff=0.45, cull="off")


# ================================================================================================= snow and paving
def _snow(size=1024, seed=0, rev="", **_):
    """Wind-combed snow, 16 m: printed drifts, a few trails of small feet."""
    y, x = np.mgrid[0:size, 0:size] / size; w = nz.tile_fbm(size, 3, 4, seed=4); f = nz.tile_fbm(size, 12, 4, seed=9); ph = 2 * np.pi * (2 * x + 5 * y) + 5.5 * w; comb = 0.5 + 0.5 * np.sin(ph); crest = smooth(0.62, 0.95, comb) * smooth(-0.25, 0.25, w + 0.4 * f)
    n = 128; row = np.floor(y * n); u = x * n + 0.5 * (row % 2); dot = np.hypot(u - np.floor(u) - 0.5, y * n - row - 0.5); tone = np.clip(smooth(0.45, -0.35, np.sin(ph)) * 0.42 * smooth(-0.5, 0.35, w), 0, 1); mark = np.clip((np.sqrt(tone) * 0.70 - dot) / 0.14 + 0.5, 0, 1) * (tone > 0.01)
    a = np.empty((size, size, 3)); a[:] = rgb("#dfe3fb"); a = a * (1 - crest[..., None]) + rgb("#f7f8ff") * crest[..., None]; a = a * (1 - 0.55 * mark[..., None]) + rgb("#aeb0ee") * 0.55 * mark[..., None]
    im = Image.new("L", (size * 2, size * 2), 0); d = ImageDraw.Draw(im); S = size * 2; r = np.random.default_rng(6)
    for path, step, kind in (((lambda t: (0.10 + 0.13 * math.sin(2 * math.pi * t), t)), 46, "boot"), ((lambda t: (t, 0.62 + 0.08 * math.sin(2 * math.pi * t + 1.0))), 74, "bird"), ((lambda t: (0.55 + t + 0.05 * math.sin(4 * math.pi * t), 0.30 + t + 0.07 * math.sin(2 * math.pi * t + 0.6))), 54, "paw")):
        for k in range(step):
            t = k / step; X, Y = path(t); X2, Y2 = path(t + 0.004); a_ = math.atan2(Y2 - Y, X2 - X); side = 1 if k % 2 else -1; wide = 0.011 if kind == "boot" else 0.005; X, Y = X - math.sin(a_) * side * wide + r.normal(0, 0.0016), Y + math.cos(a_) * side * wide + r.normal(0, 0.0016)
            if kind != "boot" and (k // 7) % 4 == 3:                                          # it jumped, or the wind was quicker
                continue
            for ox in (-1, 0, 1):
                for oy in (-1, 0, 1):
                    cx, cy = ((X % 1) + ox) * S, ((Y % 1) + oy) * S
                    if not (-60 < cx < S + 60 and -60 < cy < S + 60):
                        continue
                    R = lambda u, v: (cx + S * (u * math.cos(a_) - v * math.sin(a_)), cy + S * (u * math.sin(a_) + v * math.cos(a_)))  # noqa: E731,B023
                    if kind == "boot":
                        d.polygon([R(*p) for p in ((0.012, -0.0045), (0.012, 0.0045), (0.001, 0.0052), (0.001, -0.0052))], fill=210); d.polygon([R(*p) for p in ((-0.002, -0.0042), (-0.002, 0.0042), (-0.009, 0.0038), (-0.009, -0.0038))], fill=210)
                    elif kind == "bird":
                        for v in (-0.55, 0, 0.55):
                            d.line([R(0, 0), R(0.0085 * math.cos(v), 0.0085 * math.sin(v))], fill=190, width=5)
                    else:
                        c = R(0, 0); z = 0.0042 * S; d.ellipse([c[0] - z, c[1] - z, c[0] + z, c[1] + z], fill=200)
                        for v in (-0.7, 0, 0.7):
                            c = R(0.0068 * math.cos(v), 0.0068 * math.sin(v)); z = 0.0018 * S; d.ellipse([c[0] - z, c[1] - z, c[0] + z, c[1] + z], fill=200)
    feet = np.asarray(im.resize((size, size), Image.LANCZOS), float) / 255; a = a * (1 - feet[..., None]) + rgb("#8186dc") * feet[..., None]; a = a * (1 + 0.035 * f[..., None]); height = np.clip(0.5 + 0.16 * comb + 0.10 * f - 0.25 * feet, 0, 1); one = np.ones((size, size)); return dict(albedo=np.clip(a * 0.93, 0, 1), height=height, rough=one * 0.78, metal=one * 0, ao=one, alpha=one)


def snow_material(mf):
    """Keeps the old ground's name: footsteps and impacts stay what they were."""
    from mapforge import texgen as tg
    tg.GENERATORS["sw_snow"] = _snow
    return mf.Material("basalt_stone_ground", gen="sw_snow", params=dict(rev=ck.source_hash(_snow)), tile=16.0, mapping="uv", size=1024, roughness=0.85, metallic=0.0, normal=0.30, bump=0.35)


def _paving(size=1024, seed=0, rev="", **_):
    """12 m of midnight flags, six by six, every third one a page of somebody's star chart. Snow in the joints."""
    r = np.random.default_rng(11); b = Brush(size, size, "#c9cdf6"); n = 6; k = 1.0 / n; g = 0.0042; plain = ("#47399f", "#4f42ad", "#413396", "#5548b4", "#3b2e8c", "#4a3da6"); height = np.zeros((size, size)); s = size / n; O, L, W, V, I = "#f0651e", "#7fe03a", "#d8dbfb", "#8f86f0", "#20124f"
    spots = {(0, 0): "moon", (2, 0): "ring", (4, 1): "eye", (1, 2): "comet", (3, 2): "check", (5, 3): "moon2", (0, 4): "bolt", (2, 4): "orbit", (4, 4): "star", (1, 5): "check", (3, 5): "eye", (5, 5): "comet", (5, 0): "star", (2, 2): "dots", (4, 3): "ring"}
    for i in range(n):
        for j in range(n):
            x, y = i * k + g, j * k + g; w = k - 2 * g; q_ = lambda a, c: (x + a * w, y + c * w); D = lambda a, c, R, col, ink=None: b.disc(*q_(a, c), R * w, col, ink, 0.003)  # noqa: E731,B023
            height[int(j * s + 4):int((j + 1) * s - 4), int(i * s + 4):int((i + 1) * s - 4)] = 0.6 + r.uniform(-0.05, 0.05); h = spots.get((i, j)); base = I if h in ("moon", "eye", "orbit", "star") else O if h in ("bolt", "moon2") else plain[int(r.integers(len(plain)))]
            b.poly([q_(0.03, 0), q_(0.97, 0), q_(1, 0.03), q_(1, 0.97), q_(0.97, 1), q_(0.03, 1), q_(0, 0.97), q_(0, 0.03)], base); R_ = lambda pts: [q_(*p) for p in pts]  # noqa: E731
            if h == "moon":
                D(0.5, 0.5, 0.36, W); D(0.64, 0.40, 0.30, base); D(0.38, 0.62, 0.05, V); D(0.30, 0.48, 0.035, V)
            elif h == "moon2":
                D(0.5, 0.5, 0.34, I); D(0.5, 0.5, 0.27, W); D(0.42, 0.45, 0.05, I); D(0.60, 0.45, 0.05, I); b.line(R_([(0.38, 0.60), (0.46, 0.57), (0.54, 0.61), (0.62, 0.57)]), I, 0.03 * w)
            elif h == "ring":
                D(0.5, 0.5, 0.24, O, I); t = np.linspace(-0.3, math.pi + 0.3, 22); b.line([q_(0.5 + 0.44 * math.cos(a), 0.5 + 0.13 * math.sin(a) - 0.12 * math.cos(a)) for a in t], W, 0.055 * w)
            elif h == "eye":
                b.poly(b.round(R_([(0.05, 0.5), (0.5, 0.18), (0.95, 0.5), (0.5, 0.82)])), W, I, 0.003); D(0.5, 0.5, 0.19, L); D(0.5, 0.5, 0.09, I); D(0.44, 0.44, 0.035, W)
            elif h == "comet":
                for m, c in ((0.0, W), (0.10, V), (0.18, L)):
                    b.poly(R_([(0.96, 0.05), (0.18 + m * 0.6, 0.56 + m * 0.5), (0.40 + m * 0.3, 0.80 - m * 0.4)]), c)
                D(0.28, 0.71, 0.17, O, I)
            elif h == "check":
                for u in range(4):
                    for v in range(4):
                        if (u + v) % 2:
                            b.poly(R_([(u / 4, v / 4), ((u + 1) / 4, v / 4), ((u + 1) / 4, (v + 1) / 4), (u / 4, (v + 1) / 4)]), W if (i + j) % 2 else O)
            elif h == "bolt":
                b.poly(R_([(0.62, 0.06), (0.22, 0.56), (0.46, 0.56), (0.36, 0.94), (0.80, 0.40), (0.54, 0.40)]), W, I, 0.003)
            elif h == "orbit":
                for R in (0.42, 0.30, 0.18):
                    b.disc(*q_(0.5, 0.5), R * w, V if R != 0.30 else W); b.disc(*q_(0.5, 0.5), (R - 0.028) * w, base)
                D(0.5, 0.5, 0.08, O); D(0.92, 0.5, 0.055, L); D(0.35, 0.24, 0.05, W); D(0.58, 0.66, 0.04, O)
            elif h == "star":
                b.poly([q_(0.5 + (0.46 if z % 2 == 0 else 0.13) * math.sin(math.pi * z / 8), 0.5 - (0.46 if z % 2 == 0 else 0.13) * math.cos(math.pi * z / 8)) for z in range(16)], L if (i + j) % 2 else O)
            elif h == "dots":
                for u in range(5):
                    for v in range(5):
                        D(0.12 + u * 0.19, 0.12 + v * 0.19, 0.018 + 0.013 * (u + v) * 0.9, V)
            else:
                if r.random() < 0.5:
                    a = r.uniform(0.1, 0.9, 2); b.line([q_(a[0], 0)] + [q_(a[0] + (a[1] - a[0]) * z + r.uniform(-0.06, 0.06), z) for z in (0.25, 0.5, 0.75)] + [q_(a[1], 1)], I, 0.002)
                for _z in range(int(r.integers(2, 6))):
                    D(r.uniform(0.1, 0.9), r.uniform(0.1, 0.9), r.uniform(0.012, 0.028), W if r.random() < 0.7 else O)
    a = b.array(); m = nz.tile_fbm(size, 5, 5, seed=21); drift = smooth(0.52, 0.60, m + 0.10 * nz.tile_fbm(size, 40, 3, seed=5)); a = a * (1 - drift[..., None]) + rgb("#e3e6fb") * drift[..., None]; a = a * (1 + 0.05 * nz.tile_fbm(size, 9, 4, seed=8))[..., None]
    height = np.asarray(Image.fromarray((height * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.6)), float) / 255 + 0.25 * drift; one = np.ones((size, size)); return dict(albedo=np.clip(a, 0, 1), height=np.clip(height, 0, 1), rough=0.55 + 0.35 * drift, metal=one * 0, ao=one, alpha=one)


def paving_material(mf, name):
    from mapforge import texgen as tg
    tg.GENERATORS["sw_paving"] = _paving
    return mf.Material(name, gen="sw_paving", params=dict(rev=ck.source_hash(_paving)), tile=12.0, mapping="uv", size=1024, roughness=0.95, metallic=0.0, normal=0.30, bump=0.4)


if __name__ == "__main__":
    import sys
    out = sys.argv[1]; what = sys.argv[2:] or ["sky", "murals", "decals", "snow", "paving"]
    if "sky" in what:
        paint_sky(out + "/sky.jpg")
    if "murals" in what:
        cells = [f(1024, 512) for f, _ in CELLS]; cells = [(p(c.array() if isinstance(c, Brush) else c) if p else (c.array() if isinstance(c, Brush) else c)) for c, (_, p) in zip(cells, CELLS)]
        Image.fromarray((np.concatenate([np.concatenate(cells[k:k + 2], 1) for k in (0, 2, 4, 6)]) * 255).astype(np.uint8)).save(out + "/murals.jpg", quality=92)
    if "decals" in what:
        d = _decals(); a = d["alpha"][..., None]; Image.fromarray(((d["albedo"] * a + rgb("#e8ebff") * (1 - a)) * 255).astype(np.uint8)).save(out + "/decals.png")
    for n_, f_ in (("snow", _snow), ("paving", _paving)):
        if n_ in what:
            Image.fromarray((f_()["albedo"] * 255).astype(np.uint8)).save(out + "/%s.jpg" % n_, quality=92)
