"""build_floor6_paint - the print shop of floor 6, SPACE BAR: a bar from a 1970s idea of the future. Orange, cream and brown plastic, shag carpet, chrome, a planet with grooves.
Same brush as pitkit_paint: surfaces are white paper with black ink (the room gives the color), pictures carry their colors, no letters, no digits."""
import inspect
import math
import sys

import numpy as np

import pitkit_paint as pp
from pitkit_paint import BLACK, BONE, HOT, PAPER, Tile, frame, g, hand, heart, oval, pic, pics, quad, rev, smooth, tg, R, ink  # noqa: F401

ORANGE, CREAM, BROWN, AMBER, RUST, TEAL, PLUM, NIGHT = "#f07a28", "#fff0d2", "#5a2f22", "#ffb03a", "#b8452a", "#2fb8a8", "#6a2a5a", "#0b0818"

def lighten(c, k):
    from roomkit import rgb
    return tuple(np.clip(rgb(c) * (1 - k) + k, 0, 1))


def dim(c, k):
    from roomkit import rgb
    return tuple(rgb(c) * k)


def bg(b, c):
    b.fill(R(-1, -1, b.w + 1, b.h + 1), c, 0)


def rr(x0, y0, x1, y1, r, n=6):
    """A rectangle with round corners: the shape of this floor."""
    return [(cx + r * math.cos(t), cy + r * math.sin(t)) for cx, cy, a in ((x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180), (x1 - r, y0 + r, 270)) for t in np.radians(np.linspace(a, a + 90, n))]


# =============================================================================================== surfaces that repeat
def panel(px):
    """Molded plastic, 1.25 m a field: a rounded cushion with a rounded dimple, a slip of light on its shoulder."""
    b = Tile(2.5, px, g(0.50), 61); r = np.random.default_rng(61)
    for i in range(2):
        for j in range(2):
            x, y = i * 1.25, j * 1.25; b.fill(rr(x + 0.03, y + 0.03, x + 1.22, y + 1.22, 0.20), g(0.90), 0.024, shade=(g(0.66), -60, 0.34, 0.05)); b.fill(rr(x + 0.24, y + 0.24, x + 1.01, y + 1.01, 0.26), g(0.74), 0.018); b.fill(rr(x + 0.275, y + 0.24, x + 1.01, y + 0.975, 0.25), g(0.97), 0)
            b.stroke([(x + 0.22, y + 1.145), (x + 0.75, y + 1.15)], [0.012, 0.034, 0.008], g(1.0), 0.2); b.stroke([(x + 0.115, y + 1.02), (x + 0.11, y + 0.62)], [0.010, 0.026, 0.006], g(1.0), 0.2); [b.disc(x + u, y + v, 0.020, g(0.45), 0) for u, v in ((0.115, 0.115), (1.135, 0.115), (1.135, 1.135))]
    f = b.wave(9); b.dotted(lambda x, y: np.clip(f(x, y) * 1.4 - 0.98, 0, 0.45), g(0.70), 50); del r; return b


def loops(px):
    """Wallpaper of the seventies, 1.25 m: ovals in ovals, a flower where four meet."""
    b = Tile(1.25, px, g(0.98), 62); s = 0.625
    for i in range(2):
        for j in range(2):
            x, y = (i + 0.5) * s, (j + 0.5) * s; odd = (i + j) % 2
            for q, v in ((0.295, 0.62), (0.235, 0.96), (0.175, 0.50 if odd else 0.74), (0.105, 0.98), (0.050, 0.45)):
                b.fill(oval(x, y, q, q * 1.02, 0, 40), g(v), 0.008)
            b.disc(x + s / 2, y + s / 2, 0.085, g(0.55), 0.008); [b.fill(oval(x + s / 2 + 0.05 * math.cos(a), y + s / 2 + 0.05 * math.sin(a), 0.042, 0.026, math.degrees(a), 12), g(0.92), 0.006) for a in np.arange(4) * math.pi / 2 + math.pi / 4]
    return b


def shag(px):
    """A carpet as deep as a hand: tufts that lie every which way."""
    b = Tile(1.25, px, g(0.52), 63); r = np.random.default_rng(63)
    for q in range(520):
        x, y = r.uniform(0, 1.25, 2); a = r.normal(-1.3, 0.7); L = r.uniform(0.07, 0.15); v = float(r.choice([0.68, 0.80, 0.92, 1.0])); p = [(x, y), (x + L * 0.5 * math.cos(a) + 0.012, y + L * 0.5 * math.sin(a)), (x + L * math.cos(a + 0.3), y + L * math.sin(a + 0.3))]; b.stroke(p, [0.030, 0.034, 0.010], g(0.28 if q % 3 == 0 else 0.44), 0.2); b.stroke([(u - 0.004, w + 0.006) for u, w in p], [0.018, 0.022, 0.004], g(v), 0.2)
    return b


def hull(px):
    """The skin of the ship, 5 m: long painted plates in a running bond, rivets, a patch, a small vent, scratches of old stones."""
    b = Tile(5.0, px, BLACK, 64); r = np.random.default_rng(64)
    for j in range(4):
        y = j * 1.25; x = (0.0, 1.1, 0.45, 1.6)[j]
        for w in (2.0, 1.4, 1.6):
            v = float(r.choice([0.86, 0.92, 0.98])); b.fill(rr(x + 0.018, y + 0.018, x + w - 0.018, y + 1.232, 0.09, 3), g(v), 0, shade=(g(v * 0.80), -75, 0.22, 0.05)); b.stroke([(x + 0.14, y + 1.16), (x + w * r.uniform(0.35, 0.7), y + 1.165)], [0.008, 0.026, 0.006], g(1.0), 0.2); [b.disc(x + u, y + t, 0.018, g(0.55), 0) for u in np.arange(0.12, w, 0.35) for t in (0.09,)]
            if r.random() < 0.40:
                b.fill(rr(x + 0.35, y + 0.40, x + 0.95, y + 0.85, 0.12), g(0.72), 0.018); [b.stroke([(x + 0.43, y + 0.50 + 0.09 * q), (x + 0.87, y + 0.50 + 0.09 * q)], 0.026, BLACK, 0.1) for q in range(4)]
            if r.random() < 0.45:
                cx, cy = x + r.uniform(0.5, w - 0.4), y + r.uniform(0.3, 0.9); b.stroke([(cx, cy), (cx + 0.18, cy - 0.10), (cx + 0.42, cy - 0.16)], [0.004, 0.018, 0.004], g(0.45), 0.3); b.disc(cx, cy, 0.04, g(0.5), 0.012)
            x += w
    return b


def dance(px):
    """Floor of the bar: round corner stones in two tones with a star in every fourth."""
    b = Tile(2.5, px, g(0.42), 65); s = 0.625
    for i in range(4):
        for j in range(4):
            x, y = i * s, j * s; v = (0.98, 0.70)[(i + j) % 2]; b.fill(rr(x + 0.014, y + 0.014, x + s - 0.014, y + s - 0.014, 0.10, 4), g(v), 0.010); b.stroke([(x + 0.10, y + s - 0.075), (x + 0.36, y + s - 0.07)], [0.004, 0.018, 0.004], g(1.0), 0.2)
            if i % 2 == 0 and j % 2 == 0:
                c = (x + s / 2, y + s / 2); b.fill([(c[0] + q * math.sin(a), c[1] + q * math.cos(a)) for a, q in zip(np.arange(16) * math.pi / 8, [0.21, 0.07, 0.13, 0.07] * 4)], g(0.55), 0.010); b.disc(*c, 0.035, g(1.0), 0)
    f = b.wave(4); b.dotted(lambda x, y: np.clip(f(x, y) * 1.4 - 0.95, 0, 0.5), g(0.55), 50); return b


def leaf(px):
    """The floor of the greenhouse: big leaves that fell on one another."""
    b = Tile(2.5, px, g(0.36), 66); r = np.random.default_rng(66)
    for q in range(150):
        x, y = r.uniform(0, 2.5, 2); a = r.uniform(0, 6.28); L = r.uniform(0.28, 0.52); d, e = np.array([math.cos(a), math.sin(a)]), np.array([-math.sin(a), math.cos(a)]); c = np.array([x, y]); v = float(r.choice([0.62, 0.76, 0.88, 1.0])); w = L * r.uniform(0.20, 0.30); p = [c + d * L * t + e * w * math.sin(math.pi * t) ** 0.8 for t in np.linspace(0, 1, 9)] + [c + d * L * t - e * w * math.sin(math.pi * t) ** 0.8 for t in np.linspace(1, 0, 9)]; b.fill(p, g(v), 0.012, shade=(g(v * 0.7), -60, 0.4, 0.04)); b.stroke([c, c + d * L * 0.92], [0.016, 0.005], g(0.35), 0.2); [b.stroke([c + d * L * t, c + d * L * (t + 0.12) + e * s * w * 0.75], [0.008, 0.003], g(0.42), 0.2) for t in (0.25, 0.45, 0.65) for s in (-1, 1)]
    return b


def gown(px):
    """Dressing room: small four pointed stars and dots between slim stripes."""
    b = Tile(1.25, px, g(0.94), 67)
    for i in range(5):
        x = i * 0.25; b.stroke([(x, -0.1), (x, 1.35)], 0.030, g(0.72), 0.05); b.stroke([(x + 0.03, -0.1), (x + 0.03, 1.35)], 0.008, g(0.60), 0.05)
        for j in range(5):
            y = j * 0.25 + 0.125 * (i % 2); c = (x + 0.14, y + 0.06)
            if (i + j) % 2:
                b.fill([(c[0] + q * math.sin(a), c[1] + q * math.cos(a)) for a, q in zip(np.arange(8) * math.pi / 4, [0.075, 0.022] * 4)], g(0.52), 0.006)
            else:
                b.disc(*c, 0.018, g(0.60), 0.005)
    return b


# =============================================================================================== the planet: a record as big as a world
def planet(size):
    """Bands of storm with grooves like vinyl, a glint that runs across them, storms that are records themselves; day and night."""
    from mapforge import noise as nz
    from roomkit import rgb
    n = size; a = (np.arange(n) + 0.5) / n * 2 - 1; X, Y = np.meshgrid(a, -a); q = 0.985; X, Y = X / q, Y / q; rr_ = np.hypot(X, Y); Z = np.sqrt(np.clip(1 - rr_ ** 2, 0, 1)); t = math.radians(-24.0); inc = math.asin(0.27)
    U, V = X * math.cos(t) + Y * math.sin(t), -X * math.sin(t) + Y * math.cos(t); ax = V * math.cos(inc) + Z * math.sin(inc); fz = Z * math.cos(inc) - V * math.sin(inc); lat = np.degrees(np.arcsin(np.clip(ax, -1, 1))); lon = np.degrees(np.arctan2(U, fz)); L = np.radians(lon)
    f3 = lambda s, k, o=3: nz.fbm3(np.cos(L) * k + s, lat * k / 18.0 + 3.1 * s, np.sin(L) * k - s, o, seed=int(s) + 3)                                            # noqa: E731
    wob = 2.6 * f3(3, 2.2) + 1.3 * f3(9, 6.0, 2); y = lat + wob * np.cos(np.radians(lat)); y2 = lat + 0.16 * wob; storm = np.zeros((n, n), bool); edges = [-90, -66, -52, -41, -33, -22, -14, -5, 3, 13, 20, 31, 42, 51, 64, 91]; cols = ["#6a2a5a", "#8a3a4a", "#c85a2c", "#f0a04a", "#fbe0b0", "#e8783a", "#f7c070", "#b8452a", "#f59a40", "#fff0cc", "#e0703a", "#f3b860", "#a83a3a", "#7a2f5a", "#4a2050"]; C = np.zeros((n, n, 3)); i = np.clip(np.searchsorted(edges, y) - 1, 0, 14); C = np.array([rgb(c) for c in cols])[i]
    # storms: records in the clouds
    ink_ = np.zeros((n, n)); spots = [(-28, -18, 17, 9.5, "#fff0cc", "#2fb8a8"), (24, 9, 11, 6.0, "#ffd890", "#c83a6a"), (6, 37, 9, 4.6, "#ffe8c0", "#f07a28"), (-52, 26, 8, 4.8, "#ffd0a0", "#8a4ad0"), (44, -29, 9, 4.8, "#ffc880", "#2f8ab8"), (-6, -47, 8, 3.6, "#f0a060", "#ffe0a0")]
    for lo, la, w, h, c, lab in spots:
        d = np.hypot((lon - lo) / w, (y2 - la) / h) + 0.015 * f3(17 + w, 5.0, 2); th = np.arctan2((y2 - la) / h, (lon - lo) / w); m = d < 1; storm |= d < 1.03; C[m] = rgb(c); g_ = 0.5 + 0.5 * np.sin((d * 9.0 + th / (2 * math.pi)) * 2 * math.pi); C[m & (g_ < 0.34) & (d > 0.36)] = rgb(c) * 0.62; C[(d < 0.36)] = rgb(lab); C[(d < 0.09)] = rgb("#1a0c20"); ink_ = np.maximum(ink_, ((np.abs(d - 1) < 0.045) | (np.abs(d - 0.36) < 0.03)) * 1.0); s = (d > 1) & (d < 1.5) & (np.sin((d * 7 - th / math.pi) * math.pi * 2) > 0.55); C[s] = C[s] * 0.80
    # grooves and the edges of the bands
    gr = 0.5 + 0.5 * np.sin(np.radians(y2) * 2 * math.pi * 34); fine = smooth_(0.62, 0.95, gr); C *= (1 - 0.17 * fine * ~storm)[..., None]; e = np.min([np.abs(y - q_) for q_ in edges[1:-1]], 0); ink_ = np.maximum(ink_, ((e < 0.42 + 0.35 * f3(5, 9.0, 2)) & ~storm) * 0.75)
    glint = np.clip(np.cos(np.radians(lon + 34 + 0.25 * y)), 0, 1) ** 26 * (0.55 + 0.45 * gr) + 0.45 * np.clip(np.cos(np.radians(lon - 22 + 0.2 * y)), 0, 1) ** 60; C = C + (rgb("#fff4dc") - C) * np.clip(glint * 0.62, 0, 0.75)[..., None]; C = C * (1 - ink_[..., None] * 0.80) + np.array([0.07, 0.03, 0.10]) * ink_[..., None] * 0.80
    # day and night, dots between them, a line of air
    li = np.array([-0.66, 0.44, 0.61]); li /= np.linalg.norm(li); s = X * li[0] + Y * li[1] + Z * li[2]; p = n / 150.0; gx, gy = np.meshgrid(np.arange(n), np.arange(n)); c45 = math.cos(0.7); s45 = math.sin(0.7); u, v = (gx * c45 + gy * s45) / p, (gy * c45 - gx * s45) / p; dot = np.hypot(u % 1 - 0.5, v % 1 - 0.5) * 1.75; night = np.array([0.13, 0.07, 0.24]); k = smooth_(0.30, -0.12, s); dark = (k > np.clip(dot, 0.04, 0.96)); C = np.where(dark[..., None], C * 0.20 + night * 0.72, C * (0.86 + 0.22 * np.clip(s, 0, 1))[..., None]); air = smooth_(0.955, 0.985, rr_) * smooth_(-0.15, 0.35, s); C = C + (rgb("#ffe6c0") - C) * (0.85 * air)[..., None]
    rim = smooth_(0.990, 0.996, rr_) * (1 - smooth_(0.0, 0.5, s) * 0.8); C = C * (1 - rim[..., None]) + np.array([0.05, 0.03, 0.09]) * rim[..., None]; return np.clip(C, 0, 1), (rr_ < 1.0).astype(float)


def smooth_(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


# =============================================================================================== pictures: her, the bar, the machines
def lady(b, x, y, r, mood=0, hair=("#ff8a2a", "#ffd23a"), skin="#fff0b0"):
    """SUPER NOVA from the neck up: a round star of a face, hair that burns, lashes like rays, a very small crown."""
    G = np.random.default_rng(int(mood * 7 + 3)); lift = (0.0, 0.15, -0.1, 0.25)[mood % 4]
    for q, c in ((1.95, hair[0]), (1.60, hair[1]), (1.30, "#fff0a0")):
        n = 15; p = []
        for i in range(n):
            a = 2 * math.pi * i / n + 0.2; a2 = a + math.pi / n; up = 1 + 0.38 * max(0, math.sin(a)); p += [(x + r * q * up * G.uniform(0.92, 1.08) * math.cos(a + lift), y + r * q * up * math.sin(a + lift)), (x + r * q * 0.74 * math.cos(a2), y + r * q * 0.74 * math.sin(a2))]
        b.fill(smooth(p, 3), c, 0.02)
    b.disc(x, y, r, skin, 0.03, shade=("#ffb060", -50, 0.35, 0.05)); s = 0.40 * r
    for e in (-1, 1):
        ex, ey = x + e * s, y + 0.16 * r
        if mood == 1:
            b.stroke(oval(ex, ey, 0.22 * r, None, 0, 10, 200, 340), 0.07 * r, BLACK, 0.1)
        else:
            b.fill(oval(ex, ey, 0.21 * r, 0.24 * r, 0, 20), BONE, 0.016); b.disc(ex + 0.05 * r * (1 if mood != 2 else -1), ey - 0.02 * r, 0.12 * r, "#c83a6a", 0.01); b.disc(ex + 0.05 * r * (1 if mood != 2 else -1), ey - 0.02 * r, 0.06 * r, BLACK, 0); b.fill(oval(ex, ey + 0.10 * r, 0.24 * r, 0.17 * r, 0, 12, 0, 180), "#e0487a", 0.012)
        [b.stroke([(ex + 0.20 * r * math.cos(a), ey + 0.14 * r + 0.16 * r * math.sin(a)), (ex + 0.36 * r * math.cos(a), ey + 0.12 * r + 0.34 * r * math.sin(a))], [0.045 * r, 0.012 * r], BLACK, 0.1) for a in np.radians([30, 60, 90, 120, 150] if e > 0 else [150, 120, 90, 60, 30])]; b.disc(x + e * 0.56 * r, y - 0.20 * r, 0.13 * r, "#ff9a70", 0)
    b.disc(x + 0.30 * r, y - 0.34 * r, 0.035 * r, BLACK, 0)
    if mood == 3:
        b.fill(oval(x, y - 0.42 * r, 0.26 * r, 0.32 * r, 0, 20), "#5a1030", 0.025); b.fill(oval(x, y - 0.60 * r, 0.16 * r, 0.10 * r, 0, 14), "#ff6a8a", 0)
    else:
        b.fill(smooth([(x - 0.30 * r, y - 0.38 * r), (x - 0.10 * r, y - 0.29 * r), (x, y - 0.33 * r), (x + 0.10 * r, y - 0.29 * r), (x + 0.30 * r, y - 0.38 * r), (x, y - 0.56 * r)], 5), "#e0305a", 0.022); b.stroke([(x - 0.27 * r, y - 0.385 * r), (x, y - 0.41 * r), (x + 0.27 * r, y - 0.385 * r)], 0.02 * r, BLACK, 0.1)
    c = y + 0.98 * r; b.fill([(x - 0.34 * r, c - 0.06 * r), (x - 0.40 * r, c + 0.34 * r), (x - 0.16 * r, c + 0.14 * r), (x, c + 0.46 * r), (x + 0.16 * r, c + 0.14 * r), (x + 0.40 * r, c + 0.34 * r), (x + 0.34 * r, c - 0.06 * r)], "#ffcf3a", 0.022); [b.disc(x + u * r, c + 0.05 * r, 0.05 * r, "#ff4a8a", 0.01) for u in (-0.2, 0, 0.2)]


def gold(b, w, h, c="#e8a830"):
    [b.stroke([p, q], 0.17, BLACK, 0.05) or b.stroke([p, q], 0.115, c, 0.05) for p, q in (((0, 0.04), (w, 0.04)), ((w - 0.04, 0), (w - 0.04, h)), ((w, h - 0.04), (0, h - 0.04)), ((0.04, h), (0.04, 0)))]; [b.disc(x, y, 0.10, "#ffd860", 0.02) for x in (0.06, w - 0.06) for y in (0.06, h - 0.06)]


def rays(b, w, h, x, y, cs, n=16, t0=0.0):
    for i in range(n):
        a, e = t0 + 2 * math.pi * i / n, t0 + 2 * math.pi * (i + 1) / n; b.fill([(x, y), (x + 5 * math.cos(a), y + 5 * math.sin(a)), (x + 5 * math.cos(e), y + 5 * math.sin(e))], cs[i % len(cs)], 0)


@pic("nova")
def _nova(b, w, h, q=0):
    """Four of her hundred portraits: the diva, the sleeper, the thinker, the singer."""
    rays(b, w, h, 1, 0.9, (("#c83a5a", "#e05a5a"), ("#3a2a6a", "#4a3a8a"), ("#2a8a80", "#3aa898"), ("#e07a28", "#f09a3a"))[q], 18, 0.1)
    if q == 1:
        b.disc(1.55, 1.55, 0.22, "#fff0c0", 0.02); b.disc(1.64, 1.60, 0.19, "#4a3a8a", 0)
    lady(b, 1.0, 0.86, 0.42, q)
    if q == 2:                                                               # a hand under the chin
        b.fill(smooth([(0.86, 0.0), (0.90, 0.34), (0.98, 0.44), (1.10, 0.40), (1.16, 0.0)], 4), "#fff0b0", 0.02)
    if q == 3:
        b.stroke([(1.0, 0.0), (1.0, 0.34)], 0.06, BLACK, 0); b.disc(1.0, 0.42, 0.11, "#c8d0e0", 0.02); [b.stroke([(1.0 - 0.09, 0.36 + 0.05 * i), (1.09, 0.36 + 0.05 * i)], 0.01, BLACK, 0) for i in range(3)]
    gold(b, w, h)


@pic("shelf6")
def _shelf6(b, w, h, q=0):
    """Two boards of the bar: bottles of every shape, glasses upside down, somebody who lives in one of them."""
    bg(b, "#4a1f2a"); G = np.random.default_rng(60 + q); C = ("#ff7a2a", "#ffc03a", "#2fc8b8", "#ff5a8a", "#b8e04a", "#8a6af0", "#fff0c8", "#e0402a")
    for row in range(2):
        y = 0.06 + row; b.fill(R(-0.1, y - 0.10, w + 0.1, y), "#f0a850", 0.016); b.fill(R(-0.1, y, w + 0.1, y + 0.86), "#5e2832", 0); [b.disc(G.uniform(0, w), y + G.uniform(0.3, 0.8), 0.015, "#ffd890", 0) for _ in range(9)]; x = 0.08
        while x < w - 0.18:
            k, c = int(G.integers(0, 6)), C[int(G.integers(0, 8))]; W, H = G.uniform(0.17, 0.27), G.uniform(0.44, 0.76); m = x + W / 2; d = dim(c, 0.62)
            if k <= 1:
                p = [(x, y), (x, y + H * 0.55), (m - 0.035, y + H * 0.72), (m - 0.035, y + H), (m + 0.035, y + H), (m + 0.035, y + H * 0.72), (x + W, y + H * 0.55), (x + W, y)]
            elif k == 2:
                p = list(oval(m, y + W * 0.52, W * 0.52, None, 0, 18, 110, 430)) + [(m + 0.03, y + H * 0.85), (m - 0.03, y + H * 0.85)]
            elif k == 3:
                p = [(m - W * 0.5, y), (m - W * 0.18, y + H * 0.78), (m + W * 0.18, y + H * 0.78), (m + W * 0.5, y)]
            elif k == 4:
                p = [(m - 0.07, y), (m - 0.02, y + 0.03), (m - 0.02, y + 0.20), (m - W * 0.5, y + 0.44), (m + W * 0.5, y + 0.44), (m + 0.02, y + 0.20), (m + 0.02, y + 0.03), (m + 0.07, y)]; c = "#cfe8f0"
            else:
                p = [(m - 0.05, y), (m - W * 0.4, y + H * 0.2), (m - W * 0.4, y + H * 0.4), (m - 0.05, y + H * 0.5), (m - W * 0.3, y + H * 0.6), (m - 0.04, y + H * 0.8), (m + 0.04, y + H * 0.8), (m + W * 0.3, y + H * 0.6), (m + 0.05, y + H * 0.5), (m + W * 0.4, y + H * 0.4), (m + W * 0.4, y + H * 0.2), (m + 0.05, y)]
            b.fill(p, c, 0.016, shade=(d, -20, 0.4, 0.035)); b.stroke([(m - W * 0.22, y + 0.07), (m - W * 0.22, y + H * 0.36)], [0.022, 0.008], lighten(c, 0.65), 0.1)
            if k <= 1:
                b.fill(R(x + 0.02, y + H * 0.16, x + W - 0.02, y + H * 0.40), BONE, 0.008); b.disc(m, y + H * 0.28, 0.04, (d, "#e0402a", "#2f8ab8")[int(G.integers(0, 3))], 0.006); b.fill(R(m - 0.042, y + H * 0.93, m + 0.042, y + H + 0.02), "#e8b040", 0.008)
            if k == 2 and G.random() < 0.8:
                [b.disc(m + e * 0.045, y + W * 0.6, 0.032, BONE, 0.008) or b.disc(m + e * 0.045 + 0.008, y + W * 0.6, 0.014, BLACK, 0) for e in (-1, 1)]; b.stroke(oval(m, y + W * 0.48, 0.05, None, 0, 8, 200, 340), 0.012, BLACK, 0)
            x += W + G.uniform(0.015, 0.05)


@pic("jukebox6")
def _jukebox6(b, w, h):
    """The jukebox of the bar: an arch of light, a window with a record, a mouth for coins."""
    bg(b, "#4a2030"); b.fill([(0.08, 0.0)] + [(1 - 0.92 * math.cos(t), 1.05 + 0.90 * math.sin(t)) for t in np.linspace(0, math.pi, 24)] + [(1.92, 0.0)], "#e8602a", 0.03); [b.stroke([(1 - q * math.cos(t), 1.05 + q * 0.97 * math.sin(t)) for t in np.linspace(-0.25, math.pi + 0.25, 28)], 0.075, c, 0) for q, c in ((0.82, "#ffd860"), (0.72, "#ff8ab0"), (0.62, "#58e0d0"))]
    b.fill([(0.46, 0.92)] + [(1 - 0.54 * math.cos(t), 1.05 + 0.52 * math.sin(t)) for t in np.linspace(0, math.pi, 20)] + [(1.54, 0.92)], "#1c1030", 0.025); b.disc(1.0, 1.18, 0.33, "#2c2438", 0.015); [b.stroke(oval(1, 1.18, q, None, 0, 40), 0.007, "#6a5a86", 0) for q in (0.17, 0.21, 0.25, 0.29)]; b.disc(1, 1.18, 0.115, "#ffb03a", 0.012); b.disc(1, 1.18, 0.022, BLACK, 0); b.stroke([(1.42, 1.44), (1.34, 1.20), (1.18, 1.10)], [0.03, 0.022], "#d8e0f0", 0)
    b.fill(rr(0.26, 0.60, 1.74, 0.84, 0.07), "#fff0d2", 0.02); [b.fill(rr(0.32 + 0.175 * i, 0.645, 0.45 + 0.175 * i, 0.795, 0.03), ("#ff5a4a", "#ffc03a", "#2fc8b8", "#ff8ab0")[i % 4], 0.010) for i in range(8)]; b.fill(rr(0.30, 0.10, 1.70, 0.52, 0.10), "#7a2f22", 0.022); [b.stroke([(0.38 + 0.082 * i, 0.15), (0.38 + 0.082 * i, 0.47)], 0.030, "#ffb850", 0) for i in range(16)]; b.fill(oval(1.0, 0.31, 0.17, 0.10, 0, 20), "#ffd860", 0.016); b.fill(R(0.92, 0.295, 1.08, 0.325), BLACK, 0)


@pic("dials")
def _dials(b, w, h, q=0):
    """A panel of a ship built by people who liked knobs."""
    c = ("#f07a28", "#fff0d2", "#7a3f2a")[q % 3]; bg(b, c); G = np.random.default_rng(80 + q); b.fill(rr(0.05, 0.05, w - 0.05, h - 0.05, 0.10), dim(c, 0.82), 0.02); K = ("#ff4a3a", "#ffc83a", "#3ad0c0", "#fff6e0")
    b.disc(0.34, 0.60, 0.23, BONE, 0.02); b.stroke(oval(0.34, 0.60, 0.17, None, 0, 14, 20, 160), 0.022, "#e0402a", 0); b.stroke([(0.34, 0.60), (0.34 + 0.15 * math.cos(1.1 + q), 0.60 + 0.15 * math.sin(1.1 + q))], [0.03, 0.01], BLACK, 0); b.disc(0.34, 0.60, 0.035, BLACK, 0)
    for i in range(4):
        x = 0.76 + 0.22 * i; b.disc(x, 0.74, 0.080, "#3a2030", 0.014); b.stroke([(x, 0.74), (x + 0.06 * math.cos(i * 1.3 + q), 0.74 + 0.06 * math.sin(i * 1.3 + q))], 0.020, BONE, 0); b.fill(rr(x - 0.065, 0.44, x + 0.065, 0.56, 0.03), K[(i + q) % 4], 0.012); b.stroke([(x, 0.12), (x, 0.34)], 0.026, BLACK, 0); y = 0.14 + 0.16 * G.random(); b.fill(rr(x - 0.05, y, x + 0.05, y + 0.06, 0.02), BONE, 0.010)
    b.fill(rr(1.62, 0.14, 1.90, 0.86, 0.06), "#1c2a30", 0.018); [b.fill(R(1.66, 0.19 + 0.10 * i, 1.66 + 0.20 * G.uniform(0.3, 1), 0.25 + 0.10 * i), K[2] if i < 4 else K[0], 0) for i in range(6)]; b.fill(rr(0.12, 0.14, 0.58, 0.30, 0.05), "#ffb03a", 0.014); [b.disc(0.20 + 0.10 * i, 0.22, 0.026, BLACK, 0) for i in range(4)]


@pic("sunburst")
def _sunburst(b, w, h):
    """The mural of the bar: a sun that sinks into hills of orange sound, a small ship above."""
    bg(b, "#5a1f3a"); cs = ("#8a2f3a", "#b8452a", "#e0702a", "#f59a3a", "#ffc860", "#fff0c0")
    for i, c in enumerate(cs):
        b.disc(2.6, 0.75, 2.1 - 0.33 * i, c, 0.02)
    for j, (c, y0, a, f, p) in enumerate((("#c8502a", 0.92, 0.18, 2.1, 0.0), ("#8a3038", 0.68, 0.22, 1.7, 1.7), ("#f0a040", 0.46, 0.14, 2.6, 3.1), ("#5a2040", 0.26, 0.12, 2.0, 0.6))):
        q = [(x, y0 + a * math.sin(f * x + p) + 0.05 * math.sin(3.1 * f * x)) for x in np.linspace(-0.1, 4.1, 50)]; b.fill(q + [(4.2, -0.2), (-0.2, -0.2)], c, 0.024); [b.stroke([(x, y - 0.07 * k) for x, y in q], 0.012, lighten(c, 0.28), 0.1) for k in (1, 2)]
    b.fill(smooth([(0.55, 1.36), (0.95, 1.58), (1.42, 1.62), (1.62, 1.50), (1.30, 1.36), (0.90, 1.28)], 6), BONE, 0.024); b.fill([(0.62, 1.38), (0.40, 1.70), (0.78, 1.50)], "#ff7a2a", 0.02); [b.disc(1.0 + 0.17 * i, 1.48, 0.05, "#2fb8a8", 0.012) for i in range(3)]; [b.disc(x, y, r, "#fff0c0", 0) for x, y, r in ((0.2, 1.8, 0.03), (1.9, 1.85, 0.02), (3.7, 1.7, 0.03), (0.3, 1.1, 0.02), (3.9, 1.2, 0.02), (2.2, 1.9, 0.025))]


@pic("vinyl6")
def _vinyl6(b, w, h, q=0):
    c = ("#ff7a2a", "#2fc8b8", "#ff5a8a", "#ffc83a")[q % 4]; bg(b, "#2c2438"); b.disc(0.5, 0.5, 0.49, "#241c30", 0.0); [b.stroke(oval(0.5, 0.5, r, None, 0, 48), 0.009, "#54466e", 0) for r in np.arange(0.22, 0.47, 0.035)]; [b.fill([(0.5 + 0.21 * math.cos(a), 0.5 + 0.21 * math.sin(a)), (0.5 + 0.46 * math.cos(a), 0.5 + 0.46 * math.sin(a)), (0.5 + 0.46 * math.cos(a + 0.25), 0.5 + 0.46 * math.sin(a + 0.25))], "#8a7ab0", 0) for a in (0.7, 3.84)]; b.disc(0.5, 0.5, 0.18, c, 0.014); b.stroke(oval(0.5, 0.5, 0.12, None, 0, 30), 0.016, lighten(c, 0.5), 0); b.disc(0.5, 0.5, 0.03, BLACK, 0)


@pic("cushion")
def _cushion(b, w, h):
    bg(b, g(0.82)); [b.stroke([(0.5, 0.5), (0.5 + 0.6 * math.cos(a), 0.5 + 0.6 * math.sin(a))], [0.012, 0.05], g(0.55), 0.2) for a in np.arange(8) * math.pi / 4 + 0.2]; [b.stroke(oval(0.5 + 0.30 * math.cos(a), 0.5 + 0.30 * math.sin(a), 0.10, None, 0, 10, 60, 170), 0.03, g(1.0), 0.1) for a in np.arange(8) * math.pi / 4 + 0.6]; b.disc(0.5, 0.5, 0.075, g(0.6), 0.016)


@pic("rack6")
def _rack6(b, w, h):
    """An amplifier of the hull crew: four cones, a row of knobs, tape over a hole."""
    bg(b, "#e8d8b8"); b.fill(rr(0.05, 0.05, 1.95, 1.95, 0.10), "#c8743c", 0.03); b.fill(rr(0.14, 0.14, 1.86, 1.52, 0.08), "#5a2f28", 0.022); [b.disc(x, y, 0.31, "#2c2030", 0.02) or b.disc(x, y, 0.24, "#fff0d2", 0.014) or b.disc(x, y, 0.17, "#8a5a48", 0.012) or b.disc(x, y, 0.08, "#ffb03a", 0.012) for x in (0.55, 1.45) for y in (0.49, 1.16)]; [b.disc(0.30 + 0.23 * i, 1.72, 0.075, ("#fff0d2", "#ffc83a")[i % 2], 0.014) or b.stroke([(0.30 + 0.23 * i, 1.72), (0.30 + 0.23 * i + 0.05 * math.cos(i), 1.72 + 0.05 * math.sin(i))], 0.018, BLACK, 0) for i in range(7)]


@pic("lava")
def _lava(b, w, h, q=0):
    """The glass of a lava lamp, lit from below."""
    a, c, d = (("#ff5a1a", "#ffb03a", "#fff0a0"), ("#c82a7a", "#ff6aa8", "#ffd0e0"), ("#128a80", "#3ae0c0", "#d8fff0"))[q % 3]; bg(b, a); G = np.random.default_rng(q + 5); b.fill(R(-0.1, -0.1, 1.1, 0.35), lighten(a, 0.18), 0)
    for x, y, r in ((0.5, 0.12, 0.42), (0.34, 0.62, 0.17), (0.62, 0.92, 0.23), (0.40, 1.28, 0.15), (0.64, 1.56, 0.12), (0.45, 1.86, 0.20)):
        r *= G.uniform(0.9, 1.15); b.fill(oval(x, y, r, r * G.uniform(1.0, 1.3), 0, 24), c, 0); b.fill(oval(x - r * 0.15, y - r * 0.1, r * 0.55, r * 0.6, 0, 18), d, 0)


@pic("windows6")
def _windows6(b, w, h):
    """A house of the city below: rows of lit windows, some curtains, one party."""
    bg(b, "#7a4a5a"); G = np.random.default_rng(9)
    for i in range(8):
        for j in range(8):
            c = ("#ffe8a0", "#ffd070", "#5a3448", "#ffb070", "#5a3448", "#fff4d0")[int(G.integers(0, 6))]; x, y = 0.03 + i * 0.25, 0.03 + j * 0.25; b.fill(rr(x, y, x + 0.19, y + 0.19, 0.05, 3), c, 0.010)


@pic("cloud6")
def _cloud6(b, w, h, q=0):
    """A bank of cloud cut out of paper."""
    p = [(0.05, 0.12)] + [t for x, y, r in ((0.35, 0.34, 0.24), (0.85, 0.56, 0.33), (1.50, 0.66, 0.40 if q else 0.30), (2.20, 0.55, 0.33), (2.85, 0.42, 0.28), (3.45, 0.28, 0.22)) for t in oval(x, y, r, r * 0.92, 0, 12, 165, 15)] + [(3.92, 0.12)]; b.fill(p, "#fff6ea", 0); b.fill([(x, y * 0.72 + 0.02) for x, y in p], "#ffe0c8", 0); b.fill([(0.1 + (x - 0.05) * 0.95, y * 0.40 + 0.04) for x, y in p], "#f0bcb0", 0)


@pic("skyline6")
def _skyline6(b, w, h):
    """The far edge of the city: water towers, domes, chimneys, all in one tone."""
    G = np.random.default_rng(12); x = 0.0
    while x < 8:
        W, H = G.uniform(0.22, 0.6), G.uniform(0.25, 0.75); k = int(G.integers(0, 5)); c = "#c87a78"; p = [(x, -0.1), (x, H), (x + W, H), (x + W, -0.1)]
        if k == 1:
            p = [(x, -0.1), (x, H * 0.7)] + [(x + W / 2 - W / 2 * math.cos(t), H * 0.7 + W / 2 * math.sin(t)) for t in np.linspace(0, math.pi, 10)] + [(x + W, H * 0.7), (x + W, -0.1)]
        elif k == 2:
            p = [(x, -0.1), (x, H), (x + W / 2, H + 0.18), (x + W, H), (x + W, -0.1)]
        b.fill(p, c, 0); [b.fill(R(x + 0.06 + 0.1 * i, 0.10 + 0.13 * j, x + 0.11 + 0.1 * i, 0.17 + 0.13 * j), "#ffd898", 0) for i in range(int(W / 0.12)) for j in range(int(H / 0.15)) if G.random() < 0.5]; x += W * G.uniform(0.8, 1.05)


@pic("tag6")
def _tag6(b, w, h, q=0):
    """Stickers of the regulars: a ringed face, a bolt, a rocket, a note with legs."""
    x, y = 0.5, 0.5
    if q == 0:
        b.fill(oval(x, y, 0.47, 0.13, 18, 30), "#ffc83a", 0.03); b.disc(x, y, 0.27, "#ff7a4a", 0.03); [b.disc(x + e * 0.09, y + 0.05, 0.05, BONE, 0.014) or b.disc(x + e * 0.09, y + 0.05, 0.02, BLACK, 0) for e in (-1, 1)]; b.stroke(oval(x, y - 0.02, 0.11, None, 0, 10, 200, 340), 0.03, BLACK, 0); b.stroke(oval(x, y, 0.42, 0.10, 18, 20, 190, 350), 0.05, "#ffe08a", 0)
    elif q == 1:
        b.fill([(0.56, 0.96), (0.20, 0.46), (0.46, 0.48), (0.36, 0.06), (0.80, 0.60), (0.54, 0.58)], "#ffe03a", 0.035)
    elif q == 2:
        b.fill(smooth([(0.5, 0.97), (0.72, 0.62), (0.68, 0.26), (0.32, 0.26), (0.28, 0.62)], 5), BONE, 0.03); b.disc(0.5, 0.62, 0.10, "#2fc8b8", 0.02); [b.fill([(0.5 + e * 0.17, 0.46), (0.5 + e * 0.36, 0.18), (0.5 + e * 0.15, 0.26)], "#ff5a3a", 0.025) for e in (-1, 1)]; b.fill([(0.40, 0.25), (0.5, 0.02), (0.60, 0.25)], "#ffc03a", 0.02)
    else:
        b.stroke([(0.62, 0.30), (0.62, 0.90), (0.88, 0.78)], 0.09, "#ff5a8a", 0); b.disc(0.47, 0.32, 0.17, "#ff5a8a", 0.03); [b.stroke([(0.42 + 0.12 * i, 0.18), (0.38 + 0.14 * i, 0.03), (0.46 + 0.14 * i, 0.03)], 0.035, BLACK, 0) for i in (0, 1)]; [b.disc(0.42 + 0.10 * i, 0.35, 0.035, BONE, 0.01) for i in (0, 1)]


@pic("arrow6")
def _arrow6(b, w, h):
    """The way: a yellow arrow with round ends."""
    b.stroke([(0.15, 0.5), (1.55, 0.5)], 0.30, BLACK, 0); b.stroke([(1.20, 0.86), (1.75, 0.5), (1.20, 0.14)], 0.30, BLACK, 0); b.stroke([(0.16, 0.5), (1.55, 0.5)], 0.20, "#ffd21e", 0); b.stroke([(1.20, 0.85), (1.73, 0.5), (1.20, 0.15)], 0.20, "#ffd21e", 0)


@pic("crack6")
def _crack6(b, w, h):
    """Glass that gave up: a star of cracks."""
    G = np.random.default_rng(4); c = (1.0, 1.0)
    for i in range(13):
        a = 2 * math.pi * i / 13 + G.uniform(-0.15, 0.15); p = [c]; r = 0.0
        while r < 0.95:
            r += G.uniform(0.14, 0.26); a += G.uniform(-0.16, 0.16); p.append((1 + r * math.cos(a), 1 + r * math.sin(a)))
        b.stroke(p, [0.05, 0.028, 0.012], "#dfe8ff", 0.2)
    [b.stroke([(1 + q * math.cos(t) * G.uniform(0.94, 1.06), 1 + q * math.sin(t) * G.uniform(0.94, 1.06)) for t in np.linspace(s, s + 1.9, 7)], 0.022, "#dfe8ff", 0.2) for q, s in ((0.22, 0.3), (0.40, 2.6), (0.60, 4.4), (0.42, 5.4), (0.75, 1.2))]


import build_floor5_paint as p5  # noqa: E402,F401   (cones, reels, gauges, cassettes, the mixer: painted there)

SURFACES = {"panel": (panel, 2.5, 1024), "loops": (loops, 1.25, 512), "shag": (shag, 1.25, 512), "hull": (hull, 5.0, 1024), "dance": (dance, 2.5, 512), "leaf": (leaf, 2.5, 512), "gown": (gown, 1.25, 512), "tin": (pp.tin, 2.5, 512), "planks": (pp.planks, 2.5, 512), "checker": (pp.checker, 1.25, 512)}
SHINE = ()
PROPS = {"sunburst": (0, 0, 4, 2), "nova:0": (4, 0, 2, 2), "nova:1": (6, 0, 2, 2), "nova:2": (0, 2, 2, 2), "nova:3": (2, 2, 2, 2), "shelf6:0": (4, 2, 2, 2), "shelf6:1": (6, 2, 2, 2), "jukebox6": (0, 4, 2, 2), "cone": (2, 4, 2, 2), "rack6": (4, 4, 2, 2), "dials:0": (6, 4, 2, 1), "dials:1": (6, 5, 2, 1),
         "vinyl6:0": (0, 6, 1, 1), "vinyl6:1": (1, 6, 1, 1), "vinyl6:2": (2, 6, 1, 1), "vinyl6:3": (3, 6, 1, 1), "cushion": (4, 6, 1, 1), "reel": (5, 6, 1, 1), "dials:2": (6, 6, 2, 1), "gauge": (0, 7, 1, 1), "fan": (1, 7, 1, 1), "grille": (2, 7, 1, 1), "drumhead": (3, 7, 1, 1), "cassette:0": (4, 7, 2, 1), "tourcase:0": (6, 7, 2, 1)}
SCREEN = {"lava:0": (0, 0, 1, 2), "lava:1": (1, 0, 1, 2), "lava:2": (2, 0, 1, 2), "scope": (3, 0, 2, 1), "tv": (3, 1, 2, 1), "windows6": (5, 0, 2, 2), "rows": 2}
CUT = {"cloud6:0": (0, 0, 4, 1), "cloud6:1": (4, 0, 4, 1), "skyline6": (0, 1, 8, 1), "rows": 2}
DECALS = {"tag6:0": (0, 0, 1, 1), "tag6:1": (1, 0, 1, 1), "tag6:2": (0, 1, 1, 1), "tag6:3": (1, 1, 1, 1), "arrow6": (2, 0, 2, 1), "g_note": (2, 1, 1, 1), "crack6": (4, 0, 2, 2), "rows": 2}


def materials(k, surfaces):
    """surfaces: names from SURFACES or from pitkit_paint.SURFACES. Sheets: props (lit), screen (shine), cut (shine, cut out), decal (lit, cut out), sky (the planet, shine, cut out)."""
    me = sys.modules[__name__]; base = rev(ink, pp.st); all_ = dict(pp.SURFACES, **SURFACES); out = pp.out
    for n in surfaces:
        f, m, px = all_[n]; tg.GENERATORS["pit_" + n] = lambda size=px, seed=0, f=f, **_: out(f(size).array(0.0)); k.material(n, "pit_" + n, m, px, dict(rev=rev(f, Tile, quad) + base), **(dict(unshaded=True) if n in SHINE else {}))
    tg.GENERATORS["pit_skin"] = lambda size=1024, seed=0, **_: out(k.frames.skin.paint()); k.material("trim", "pit_skin", 1.0, 1024, dict(rev=base)); k.material("cloth", "pit_skin", 1.0, 1024, dict(rev=base), cull="off", transparency="cutout", alpha_cutoff=0.5)
    src = rev(ink, pics) + rev(pp) + rev(*[f for n, f in inspect.getmembers(me, inspect.isfunction) if f.__module__ == __name__ and n not in ("materials", *SURFACES)]); k.cells_ = {}; cut = dict(transparency="cutout", alpha_cutoff=0.5)
    for key, lay, px, kw in (("props", PROPS, 2048, {}), ("screen", SCREEN, 1024, dict(unshaded=True)), ("cut", CUT, 1024, dict(unshaded=True, cull="off", **cut)), ("decal", DECALS, 1024, cut)):
        if not lay:
            continue
        q = "pit6_" + key; f = pics.cutouts if key in ("decal", "cut", "sky") else pics.sheet; tg.GENERATORS[q] = lambda size=px, seed=0, f=f, lay=lay, **_: out(*f(lay, size)); k.material(key, q, 1.0, px, dict(rev=src, layout={a: list(c) if isinstance(c, tuple) else c for a, c in lay.items()}), **kw); c = pics.cells(lay, px)
        if key == "decal":
            k.decals = c
        else:
            k.cells_.update(c); k.sheet_of.update({n: key for n in c})
    tg.GENERATORS["pit6_sky"] = lambda size=2048, seed=0, **_: out(planet(size)[0]); k.material("sky", "pit6_sky", 1.0, 2048, dict(rev=rev(planet) + "round"), unshaded=True); k.cells_["planet"] = (0.0, 0.0, 1.0, 1.0); k.sheet_of["planet"] = "sky"
    for q in ("tourcase:1", "tourcase:2"):
        k.cells_[q], k.sheet_of[q] = k.cells_["tourcase:0"], "props"
    if "decal" not in k.mat:
        k.material("decal", None)
    k.material("glow", None, unshaded=True, cull="off", transparency="cutout", alpha_cutoff=0.5); k.material("beam", None, unshaded=True, cull="off", transparency="blend"); k.material("dark", None, unshaded=True, tint=(0.05, 0.035, 0.07, 1)); k.unlit |= {"screen", "cut", "sky", "dark", *SHINE}


if __name__ == "__main__":                                                   # look at the sheets: build_floor6_paint.py <folder> [props screen cut decal sky surf]
    from PIL import Image
    to = sys.argv[1]; big = lambda a: Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))                                                        # noqa: E731
    for key, lay, px, f in (("props", PROPS, 1536, pics.sheet), ("screen", SCREEN, 1024, pics.sheet), ("cut", CUT, 1024, pics.cutouts), ("decal", DECALS, 1024, pics.cutouts)):
        if lay and (len(sys.argv) < 3 or key in sys.argv[2:]):
            o = f(lay, px); a = o[0] if len(o) == 1 else o[0] * o[1][..., None] + np.array([0.12, 0.10, 0.20]) * (1 - o[1][..., None]); big(a).save("%s/%s.png" % (to, key))
    if len(sys.argv) < 3 or "sky" in sys.argv[2:]:
        a, al = planet(1024); big(a * al[..., None]).save(to + "/sky.png")
    if len(sys.argv) < 3 or "surf" in sys.argv[2:]:
        S = [np.asarray(big(f(400).array(0.0))) for f, _, _ in SURFACES.values()]; S += [S[0] * 0] * (-len(S) % 4); Image.fromarray(np.concatenate([np.concatenate(S[i:i + 4], 1) for i in range(0, len(S), 4)], 0)).save(to + "/surf.png")
