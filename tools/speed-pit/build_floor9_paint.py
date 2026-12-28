"""build_floor9_paint - the print shop of floor 9, BLOCK PARTY: wet asphalt, house fronts, a thousand windows and who lives behind them, signs without words.
Same brush as pitkit_paint: surfaces are white paper with black ink (the room gives the color), pictures carry their colors, no letters, no digits."""
import inspect
import math
import sys

import numpy as np

import pitkit_paint as pp
import build_floor4_paint as p4
from pitkit_paint import BLACK, BONE, HOT, PAPER, Tile, frame, g, hand, heart, oval, pic, pics, quad, rev, smooth, tg, R, ink  # noqa: F401

GRAB, WEAK, NIGHT, PETROL, PLUM, MINT, PINK, ORANGE, GOLD = "#ffd21e", "#ff3d94", "#15122c", "#123a52", "#3a1f56", "#7dffd0", "#ff5fae", "#ff9a3a", "#ffc23a"


# =============================================================================================== surfaces that repeat
def asphalt(px):
    """Wet asphalt: big soft shapes, tar seams, small stones that catch light. 5 m."""
    b = Tile(5.0, px, g(0.72), 91); r = np.random.default_rng(91); f = b.wave(4); b.dotted(lambda x, y: np.clip(f(x, y) - 0.40, 0, 0.8), g(0.50), 90)
    for _ in range(5):
        x, y, a = r.uniform(0, 5), r.uniform(0, 5), r.uniform(0, 6.3); P = [(x, y)]
        for _ in range(7):
            a += r.uniform(-0.6, 0.6); x += 0.36 * math.cos(a); y += 0.36 * math.sin(a); P.append((x, y))
        b.stroke(P, [0.012, 0.05, 0.05, 0.03, 0.05, 0.045, 0.03, 0.01], g(0.30), 0.3)
    [b.stroke([(x - q, y), (x, y + 0.012), (x + q, y)], [0.004, 0.018, 0.004], g(0.98), 0.3) for x, y, q in zip(r.uniform(0, 5, 34), r.uniform(0, 5, 34), r.uniform(0.05, 0.22, 34))]; b.fill(quad(3.2, 0.8, 4.3, 1.7, r, 0.04), g(0.56), 0.03); [b.disc(x, y, q, g(0.92), 0) for x, y, q in zip(r.uniform(0, 5, 70), r.uniform(0, 5, 70), r.uniform(0.010, 0.022, 70))]; return b


def front(px):
    """Plaster and brick of old town houses: courses, a string course, soot. 3.2 m = one floor. Windows are put on it as pictures."""
    b = Tile(3.2, px, g(0.86), 92); r = np.random.default_rng(92); n = 16; h = 3.2 / n
    for j in range(n):
        y = j * h; m = 8; w = 3.2 / m; o = w / 2 * (j % 2)
        for i in range(m):
            if r.random() < 0.34:
                b.fill(R(o + i * w + 0.012, y + 0.010, o + (i + 1) * w - 0.012, y + h - 0.010), g(r.uniform(0.70, 0.98)), 0)
            if r.random() < 0.46:
                b.stroke([(o + i * w, y + 0.01), (o + i * w, y + h - 0.01)], 0.012, g(0.34), 0.2)
        r.random() < 0.8 and b.stroke([(r.uniform(-0.2, 1.0), y), (r.uniform(1.6, 3.3), y)], 0.012, g(0.34), 0.2)
    b.fill(R(-0.1, 0.0, 3.3, 0.22), g(0.98), 0.024); b.fill(R(-0.1, 0.22, 3.3, 0.30), g(0.48), 0); f = b.wave(8); b.dotted(lambda x, y: np.clip(f(x, y) - 0.50, 0, 0.6), g(0.50), 56); return b


def pave(px):
    """Sidewalk slabs, 1.25 m, wet at their edges."""
    b = Tile(2.5, px, g(0.86), 93); r = np.random.default_rng(93)
    for i in range(2):
        for j in range(2):
            b.fill(quad(i * 1.25 + 0.02, j * 1.25 + 0.02, i * 1.25 + 1.23, j * 1.25 + 1.23, r, 0.008), g((0.92, 0.80, 0.84, 0.95)[i * 2 + j]), 0.026)
    f = b.wave(5); b.dotted(lambda x, y: np.clip(f(x, y) - 0.48, 0, 0.6), g(0.56), 48); [b.stroke([(x, y), (x + 0.12, y + 0.10), (x + 0.16, y + 0.28)], [0.006, 0.02, 0.004], g(0.36), 0.4) for x, y in r.uniform(0.1, 2.2, (5, 2))]; return b


LIT = ("#ffd98a", "#ffb35a", "#ff8f5a", "#fff0c0", "#ff86b8", "#8fe8e0")


def blocks(px, awake=False):
    """House fronts from far away, 16 m: ten thousand warm windows. Shines by itself."""
    b = Tile(16.0, px, "#1c1a4a", 94); r = np.random.default_rng(94); n = 8; s = 2.0
    for i in range(n):
        for j in range(n):
            x, y = i * s, j * s; b.fill(R(x + 0.02, y, x + s - 0.02, y + s), (("#5a2f7a", "#4e2a72", "#663482") if awake else ("#1f1c52", "#1a1846", "#231d58"))[(i * 3 + j) % 3], 0); u = r.random() * (0.68 if awake else 1.0); k = 0 if u < 0.30 else 1 if u < 0.46 else 2 if u < 0.54 else 3 if u < 0.60 else 4 if u < 0.64 else 5 if u < 0.68 else None; c = LIT[k] if k is not None else ("#2c2a68", "#13123a")[int(r.random() < 0.5)]
            b.fill(R(x + 0.42, y + 0.42, x + 1.58, y + 1.60), c, 0.10)
            if k is not None:
                w = r.random(); (b.fill(R(x + 0.42, y + 0.42, x + 1.58, y + 0.80), "#a8502a", 0) if w < 0.35 else b.fill(R(x + 0.42, y + 1.10, x + 1.58, y + 1.60), "#e8843a", 0) if w < 0.5 else None); b.stroke([(x + 1.0, y + 0.42), (x + 1.0, y + 1.60)], 0.09, BLACK, 0)
                if w > 0.86:
                    b.disc(x + 0.72, y + 1.06, 0.20, BLACK, 0); b.fill(R(x + 0.48, y + 0.42, x + 0.96, y + 0.92), BLACK, 0)
    [b.stroke([(-1, v), (17, v)], 0.16, "#0e0c2c", 0.1) for v in (0.0, 8.0)]; return b


def blocks2(px):
    """The same town with every light on."""
    return blocks(px, True)


SURFACES = {"asphalt": (asphalt, 5.0, 1024), "front": (front, 3.2, 1024), "pave": (pave, 2.5, 512), "blocks": (blocks, 16.0, 1024), "blocks2": (blocks2, 16.0, 512), "tar": (p4.tar, 2.5, 512), "corru": (p4.corru, 1.25, 512), "deck": (p4.deck, 2.5, 512), "brick": (pp.brick, 2.5, 512), "tin": (pp.tin, 2.5, 512)}
GLOWS = ("blocks", "blocks2")


# =============================================================================================== windows of the town, 1 x 1.2, shining: who is still awake
def pane(b, w, h, back, curtain=None, sash=True):
    """The frame of a window; what is painted before it is called lies behind the glass."""
    c = curtain
    if c:
        for s in (-1, 1):
            x = w / 2 + s * w / 2; b.fill(smooth([(x, h + 0.1), (x - s * 0.30 * w, h + 0.1), (x - s * 0.22 * w, h * 0.55), (x - s * 0.13 * w, h * 0.30), (x - s * 0.20 * w, -0.1), (x, -0.1)], 5), c, 0.022); [b.stroke([(x - s * w * q, h), (x - s * w * q * 0.7, h * 0.35), (x - s * w * q * 0.9, 0)], 0.012, BLACK, 0.2) for q in (0.08, 0.16)]
    if sash:
        b.stroke([(-0.1, h * 0.52), (w + 0.1, h * 0.52)], 0.050, "#2a1c3a", 0); b.stroke([(w / 2, h * 0.52), (w / 2, h + 0.1)], 0.030, "#2a1c3a", 0)
    frame(b, w, h, 0.085)


def lit_room(b, w, h, c, d):
    b.fill(R(-1, -1, w + 1, h + 1), c, 0); b.dots(lambda x, y: np.clip(1.0 - y / h * 1.3, 0, 0.8), d, 0.055); b.disc(w * 0.72, h * 0.92, 0.09, "#fff8dc", 0.012); b.fill([(w * 0.60, h * 0.92), (w * 0.84, h * 0.92), (w * 0.78, h * 1.02), (w * 0.66, h * 1.02)], "#ff6a4a", 0.014)


def head(b, x, y, r, c=BLACK, hair=None):
    b.disc(x, y, r, c, 0); hair and b.fill(oval(x, y + r * 0.35, r * 1.12, r * 0.8, 0, 16, 0, 180), hair, 0)


def body(b, x, y, w, t, c=BLACK):
    b.fill(smooth([(x - w, y - 0.1), (x - w * 0.95, t - 0.10), (x - w * 0.5, t), (x + w * 0.5, t), (x + w * 0.95, t - 0.10), (x + w, y - 0.1)], 5), c, 0)


W_, H_ = 1.0, 1.2
SHADOW = "#3a1838"


@pic("win")
def _win(b, w, h, q=0):
    """Thirty two windows. The first twenty are lit, then curtains, then the dark ones."""
    r = np.random.default_rng(300 + q); hue = [("#ffd98a", "#f0a050"), ("#ffc070", "#e88040"), ("#ff9f86", "#e0607a"), ("#ffe9b0", "#f0b868"), ("#ffb0cf", "#e070b0"), ("#a8f0e0", "#50b8c0")][(q * 5 + q // 6) % 6]
    if q < 20:
        lit_room(b, w, h, *hue)
    s = SHADOW
    if q == 0:                                                               # a cat on the sill, and its plant
        b.fill(smooth([(0.22, 0.05), (0.20, 0.34), (0.32, 0.50), (0.46, 0.34), (0.50, 0.05)], 6), s, 0); b.disc(0.33, 0.56, 0.11, s, 0); [b.fill([(0.33 + e * 0.03, 0.62), (0.33 + e * 0.10, 0.75), (0.33 + e * 0.11, 0.58)], s, 0) for e in (-1, 1)]; b.stroke([(0.48, 0.10), (0.62, 0.12), (0.64, 0.30)], 0.05, s, 0.2); [b.disc(0.33 + e * 0.045, 0.57, 0.018, "#fff06a", 0) for e in (-1, 1)]; b.fill([(0.72, 0.05), (0.90, 0.05), (0.94, 0.24), (0.68, 0.24)], "#d8502e", 0.015); [b.stroke([(0.81, 0.24), (0.81 + e, 0.42), (0.81 + e * 1.7, 0.50)], [0.05, 0.05, 0.01], "#2f8a5a", 0) for e in (-0.10, 0.0, 0.09)]
    elif q == 1:                                                             # two who dance
        for x, e, c in ((0.36, 1, s), (0.62, -1, "#7a2050")):
            head(b, x, 0.80, 0.085, c); body(b, x, 0, 0.10, 0.70, c); b.stroke([(x, 0.62), (x + e * 0.13, 0.70), (0.49, 0.86)], 0.05, c, 0.1); b.stroke([(x, 0.12), (x - e * 0.10, -0.05)], 0.07, c, 0)
        [b.stroke([(x, y), (x + 0.02, y + 0.12)], 0.022, s, 0) or b.disc(x - 0.02, y, 0.03, s, 0) for x, y in ((0.14, 0.86), (0.86, 0.60))]
    elif q == 2:                                                             # somebody plays the trombone at night
        head(b, 0.30, 0.66, 0.10, s); body(b, 0.28, 0, 0.17, 0.56, s); b.stroke([(0.38, 0.62), (0.80, 0.70)], 0.035, "#c07a10", 0); b.stroke([(0.38, 0.55), (0.72, 0.62)], 0.028, "#c07a10", 0); b.fill([(0.74, 0.62), (0.94, 0.56), (0.92, 0.88), (0.76, 0.74)], "#ffb52a", 0.016); b.stroke([(0.24, 0.45), (0.44, 0.40), (0.56, 0.58)], 0.06, s, 0.1)
    elif q == 3:                                                             # the last one at his desk, head on the table
        b.fill(R(0.05, 0.05, 0.95, 0.34), "#7a3a2a", 0.018); b.disc(0.40, 0.42, 0.10, s, 0); b.fill(smooth([(0.42, 0.36), (0.62, 0.52), (0.86, 0.36)], 5), s, 0); b.stroke([(0.18, 0.34), (0.16, 0.60), (0.28, 0.70)], 0.03, s, 0); b.fill([(0.20, 0.62), (0.40, 0.64), (0.32, 0.78)], "#3fb0a0", 0.014); [b.stroke([(0.44 + 0.10 * i, 0.60 + 0.12 * i), (0.52 + 0.10 * i, 0.60 + 0.12 * i), (0.44 + 0.10 * i, 0.70 + 0.12 * i), (0.52 + 0.10 * i, 0.70 + 0.12 * i)], 0.018, s, 0) for i in range(3)]
    elif q == 4:                                                             # a fish tank as big as the room
        b.fill(R(-1, -1, w + 1, 0.86), "#2fb8d0", 0); b.stroke([(-0.1, 0.86), (0.3, 0.88), (0.7, 0.85), (1.1, 0.87)], 0.03, PAPER, 0.1); [b.fill(smooth([(x - 0.12 * e, y), (x, y + 0.09), (x + 0.12 * e, y), (x, y - 0.09)], 5), c, 0.012) or b.fill([(x - 0.10 * e, y), (x - 0.20 * e, y + 0.08), (x - 0.20 * e, y - 0.08)], c, 0.012) or b.disc(x + 0.05 * e, y + 0.02, 0.016, BLACK, 0) for x, y, e, c in ((0.36, 0.60, 1, "#ff8a2a"), (0.66, 0.36, -1, "#ff5fae"), (0.30, 0.22, 1, "#ffe14a"))]; [b.stroke([(x, -0.05), (x + 0.04, 0.12), (x - 0.02, 0.26)], 0.04, "#1a7a5a", 0.2) for x in (0.14, 0.86)]
    elif q == 5:                                                             # television blue and a round head in front of it
        b.fill(R(-1, -1, w + 1, h + 1), "#33489a", 0); b.fill(R(0.30, 0.34, 0.90, 0.80), "#b8f0ff", 0.03); [b.stroke([(0.34, y), (0.86, y + 0.01)], 0.02, "#6ab0e0", 0.1) for y in (0.44, 0.56, 0.68)]; b.disc(0.36, 0.26, 0.17, BLACK, 0); body(b, 0.36, -0.3, 0.26, 0.14)
    elif q == 6:                                                             # ironing, with a hat on
        head(b, 0.38, 0.78, 0.09, s); b.fill([(0.24, 0.85), (0.52, 0.85), (0.46, 0.88), (0.45, 1.0), (0.31, 1.0), (0.30, 0.88)], s, 0); body(b, 0.38, 0, 0.13, 0.68, s); b.fill(R(0.10, 0.38, 0.92, 0.43), PAPER, 0.014); b.fill([(0.60, 0.43), (0.80, 0.43), (0.78, 0.52), (0.66, 0.54)], "#5a8ae0", 0.014); b.stroke([(0.44, 0.58), (0.58, 0.54), (0.70, 0.54)], 0.05, s, 0)
    elif q == 7:                                                             # a monstera that has taken over
        for x, y, a, z in ((0.30, 0.50, 40, 0.24), (0.66, 0.62, -30, 0.26), (0.48, 0.86, 5, 0.22), (0.80, 0.28, -60, 0.20), (0.18, 0.22, 60, 0.20)):
            c_, s_ = math.cos(math.radians(a)), math.sin(math.radians(a)); T = lambda u, v: (x + z * (u * c_ - v * s_), y + z * (u * s_ + v * c_)); b.stroke([(0.5, -0.05), T(0, -0.6)], 0.022, "#1f6a4a", 0.2); b.fill(smooth([T(0, -0.8), T(-0.8, -0.2), T(-0.6, 0.6), T(0, 1.0), T(0.6, 0.6), T(0.8, -0.2)], 5), "#2f8a5a", 0.014); [b.stroke([T(0, v), T(e * 0.75, v + 0.25)], 0.022, hue[0], 0) for v in (-0.2, 0.25) for e in (-1, 1)]                                        # noqa: B023,E731
    elif q == 8:                                                             # a party that is too full
        for i in range(6):
            x = 0.08 + 0.17 * i; y = 0.40 + 0.12 * (i % 3); c = (s, "#5a2060", "#8a2a50")[i % 3]; head(b, x, y + 0.12, 0.075, c); body(b, x, 0, 0.09, y, c); b.stroke([(x + 0.05, y - 0.05), (x + 0.10, y + 0.22), (x + 0.07, y + 0.36)], 0.035, c, 0.2)
        b.disc(0.5, 1.02, 0.11, "#e8f8ff", 0.014); [b.stroke([(0.5, 1.02), (0.5 + 0.8 * math.cos(a), 1.02 + 0.8 * math.sin(a))], 0.012, PAPER, 0) for a in (3.6, 4.1, 5.3, 5.8)]
    elif q == 9:                                                             # chess against a dog
        b.fill(R(0.36, 0.30, 0.64, 0.35), "#7a3a2a", 0.012); b.stroke([(0.5, 0.3), (0.5, 0)], 0.05, "#7a3a2a", 0); [b.fill([(x - 0.02, 0.35), (x + 0.02, 0.35), (x, 0.44)], c, 0) for x, c in ((0.42, s), (0.48, PAPER), (0.56, s))]; head(b, 0.18, 0.64, 0.10, s); body(b, 0.16, 0, 0.14, 0.54, s); b.fill(smooth([(0.74, 0.10), (0.72, 0.50), (0.82, 0.62), (0.96, 0.46), (0.98, 0.10)], 5), "#7a4a20", 0); b.fill(smooth([(0.62, 0.60), (0.76, 0.76), (0.92, 0.70), (0.90, 0.56), (0.74, 0.54)], 5), "#7a4a20", 0); b.fill([(0.86, 0.74), (0.98, 0.70), (0.96, 0.50)], "#4a2a18", 0)
    elif q == 10:                                                            # a bathtub with a duck
        b.fill(smooth([(0.06, 0.42), (0.12, 0.06), (0.88, 0.06), (0.94, 0.42)], 5), PAPER, 0.022); [b.disc(x, 0.44 + 0.02 * (i % 2), 0.09, "#e8fbff", 0.008) for i, x in enumerate(np.arange(0.16, 0.9, 0.11))]; head(b, 0.26, 0.66, 0.11, "#ffb890", "#5a2a20"); b.disc(0.66, 0.60, 0.07, GRAB, 0.012); b.fill(oval(0.70, 0.50, 0.13, 0.07), GRAB, 0.012); b.fill([(0.58, 0.60), (0.52, 0.58), (0.59, 0.56)], ORANGE, 0)
    elif q == 11:                                                            # weights: somebody who cannot sleep
        head(b, 0.5, 0.66, 0.10, s); body(b, 0.5, 0, 0.17, 0.56, s); [b.stroke([(0.5 + e * 0.14, 0.50), (0.5 + e * 0.28, 0.66), (0.5 + e * 0.26, 0.92)], 0.07, s, 0.1) for e in (-1, 1)]; b.stroke([(0.02, 0.94), (0.98, 0.94)], 0.035, BLACK, 0); [b.fill(R(x - 0.05, 0.80, x + 0.05, 1.08), "#2a50a0", 0.014) for x in (0.12, 0.88)]
    elif q == 12:                                                            # soup: steam, spoon, chef
        head(b, 0.42, 0.68, 0.10, s); b.fill(smooth([(0.30, 0.76), (0.28, 0.98), (0.42, 1.04), (0.56, 0.98), (0.54, 0.76)], 4), PAPER, 0.014); body(b, 0.40, 0, 0.16, 0.58, s); b.fill(R(0.50, 0.12, 0.92, 0.40), "#b83a2a", 0.018); [b.stroke([(x, 0.46), (x + 0.05, 0.58), (x - 0.02, 0.70), (x + 0.03, 0.84)], [0.03, 0.04, 0.03, 0.005], PAPER, 0.2) for x in (0.62, 0.78)]
    elif q == 13:                                                            # a double bass and the one who hugs it
        b.fill(smooth([(0.44, 0.06), (0.34, 0.22), (0.44, 0.36), (0.38, 0.52), (0.52, 0.62), (0.66, 0.52), (0.60, 0.36), (0.70, 0.22), (0.60, 0.06)], 6), "#c0601a", 0.018); b.stroke([(0.52, 0.30), (0.52, 1.02)], 0.04, "#5a2a14", 0); head(b, 0.28, 0.84, 0.10, s); body(b, 0.24, 0, 0.13, 0.72, s); b.stroke([(0.30, 0.66), (0.44, 0.76), (0.53, 0.84)], 0.05, s, 0.1); b.stroke([(0.26, 0.50), (0.44, 0.34), (0.54, 0.30)], 0.05, s, 0.1)
    elif q == 14:                                                            # reading in a big chair
        b.fill(smooth([(0.20, 0.0), (0.14, 0.62), (0.34, 0.80), (0.58, 0.62), (0.60, 0.30), (0.86, 0.30), (0.88, 0.0)], 5), "#2f8a8a", 0.018); head(b, 0.46, 0.62, 0.09, s); b.fill(smooth([(0.40, 0.10), (0.40, 0.50), (0.56, 0.48), (0.80, 0.34), (0.82, 0.16)], 5), s, 0); b.fill([(0.58, 0.46), (0.70, 0.52), (0.72, 0.72), (0.60, 0.66)], "#ff5fae", 0.014)
    elif q == 15:                                                            # balloons and nobody
        [b.stroke([(x, y), (0.5, 0.05)], 0.010, s, 0.2) or b.disc(x, y + 0.08, 0.13, c, 0.016, ry=0.15) for x, y, c in ((0.28, 0.62, "#ff5f7a"), (0.52, 0.80, "#4fd0e0"), (0.74, 0.58, "#ffe14a"), (0.46, 0.50, "#a070ff"))]
    elif q == 16:                                                            # yoga, upside down
        head(b, 0.5, 0.14, 0.09, s); b.fill(smooth([(0.38, 0.24), (0.40, 0.56), (0.50, 0.62), (0.60, 0.56), (0.62, 0.24)], 5), s, 0); b.stroke([(0.48, 0.56), (0.46, 0.86), (0.36, 1.06)], 0.08, s, 0.1); b.stroke([(0.53, 0.56), (0.58, 0.84), (0.70, 1.02)], 0.08, s, 0.1); [b.stroke([(0.5 + e * 0.10, 0.28), (0.5 + e * 0.22, 0.16), (0.5 + e * 0.20, 0.03)], 0.05, s, 0.1) for e in (-1, 1)]
    elif q == 17:                                                            # an old couple with drums made of pots
        [head(b, x, 0.62, 0.09, s, "#e8e0f0") or body(b, x, 0, 0.13, 0.52, s) for x in (0.26, 0.74)]; [b.fill(R(x - 0.11, 0.16, x + 0.11, 0.32), c, 0.014) for x, c in ((0.28, "#c8c4e0"), (0.72, "#e8a03a"))]; [b.stroke([(x, 0.44), (x + e * 0.12, 0.60), (x + e * 0.02, 0.76)], 0.030, s, 0) for x, e in ((0.34, 1), (0.66, -1))]
    elif q == 18:                                                            # laundry day inside
        b.stroke([(-0.1, 0.96), (0.5, 0.88), (1.1, 0.96)], 0.018, s, 0); [b.fill([(x - 0.10, 0.90), (x + 0.10, 0.90), (x + 0.13, y), (x - 0.13, y)], c, 0.014) for x, y, c in ((0.20, 0.52, "#ff5f7a"), (0.50, 0.40, PAPER), (0.80, 0.56, "#5a8ae0"))]
    elif q == 19:                                                            # one who looks out and sees you
        b.disc(0.5, 0.56, 0.26, "#ffb890", 0.022); b.fill(oval(0.5, 0.66, 0.29, 0.24, 0, 20, 0, 180), "#4a2a6a", 0.018); [b.disc(0.5 + e * 0.10, 0.56, 0.065, PAPER, 0.014) or b.disc(0.5 + e * 0.10, 0.55, 0.028, BLACK, 0) for e in (-1, 1)]; b.disc(0.5, 0.40, 0.05, "#7a1a2a", 0.012); body(b, 0.5, -0.2, 0.34, 0.26, "#3fb0a0")
    elif q < 24:                                                             # curtains drawn, light behind them
        c, d = (("#ff9a5a", "#d8603a"), ("#ff7aa0", "#c84a80"), ("#ffd070", "#e0983a"), ("#7ad8c8", "#3a9aa0"))[q - 20]; b.fill(R(-1, -1, w + 1, h + 1), c, 0); [b.fill(smooth([(x, -0.1), (x + 0.03, h / 2), (x, h + 0.1), (x + 0.06, h + 0.1), (x + 0.08, h / 2), (x + 0.06, -0.1)], 4), d, 0) for x in np.arange(0.05, 1.0, 0.16)]; b.dots(lambda x, y: np.clip(0.8 - y / h * 1.2, 0, 0.7), d, 0.05)
        if q == 21:                                                          # and a shadow on them
            head(b, 0.46, 0.70, 0.11, "#8a2050"); body(b, 0.46, 0, 0.17, 0.58, "#8a2050")
    else:                                                                    # dark glass: a piece of sky, a neighbor's lamp in it
        c = ("#26346e", "#1f2a5e", "#2e2a6a", "#22406e")[q % 4]; b.fill(R(-1, -1, w + 1, h + 1), c, 0); b.fill([(-0.1, 0.30), (1.1, 0.95), (1.1, 1.3), (-0.1, 0.72)], "#3a4a90", 0); e = ("#ff8a5a", "#7de8d8", "#ff7ab8", "#ffd98a")[q % 4]; [b.fill(R(x, y, x + 0.05, y + 0.07), e, 0) for x, y in ((0.70, 0.22), (0.80, 0.30))]
        if q in (26, 29):                                                    # somebody asleep behind the blinds
            [b.stroke([(-0.1, y), (1.1, y + r.uniform(-0.01, 0.01))], 0.045, "#48589e", 0.1) for y in np.arange(0.1, 1.2, 0.12)]
    pane(b, w, h, None, ("#c8403a", None, "#4a3a9a", None, None, "#23206a", None, None)[q % 8] if q < 20 else None, sash=q not in (4, 19))


# =============================================================================================== signs and pictures of the city, shining
@pic("sg")
def _sg(b, w, h, q=0):
    """Shop signs, 2 x 1: a picture says what they sell."""
    c, d = (("#e8344a", "#b01a3a"), ("#1f9a9a", "#127078"), ("#5a34b8", "#3f2290"), ("#f08a1a", "#c05a10"), ("#e83a8a", "#b01a68"), ("#1a5ac0", "#123f90"), ("#ffd23a", "#e8a81a"), ("#2a9a5a", "#157040"))[q]; b.fill(R(-1, -1, w + 1, h + 1), c, 0); b.rays(w / 2, h / 2, 16, 0.0, 4.0, d)
    if q == 0:                                                               # noodles
        b.fill(smooth([(0.50, 0.52), (0.62, 0.16), (1.38, 0.16), (1.50, 0.52)], 5), PAPER, 0.04); b.fill(oval(1.0, 0.54, 0.50, 0.12), "#ffb53a", 0.03); [b.stroke([(0.66 + 0.13 * i, 0.56), (0.70 + 0.13 * i, 0.48), (0.62 + 0.13 * i, 0.42)], 0.05, "#fff0b0", 0.2) for i in range(6)]; b.stroke([(0.90, 0.50), (1.62, 0.96)], 0.05, "#7a3a1a", 0); b.stroke([(1.02, 0.50), (1.76, 0.88)], 0.05, "#7a3a1a", 0)
    elif q == 1:                                                             # a fish that sings
        b.fill(smooth([(0.42, 0.50), (0.80, 0.82), (1.30, 0.70), (1.50, 0.50), (1.30, 0.30), (0.80, 0.18)], 7), ORANGE, 0.04); b.fill([(1.42, 0.50), (1.76, 0.82), (1.70, 0.50), (1.76, 0.18)], ORANGE, 0.04); b.disc(0.72, 0.58, 0.09, PAPER, 0.025); b.disc(0.70, 0.58, 0.04, BLACK, 0); b.disc(0.47, 0.46, 0.06, "#7a1a2a", 0.02); [b.stroke([(x, 0.30), (x + 0.09, 0.50), (x, 0.70)], 0.03, "#c05a10", 0) for x in (1.0, 1.18)]
    elif q == 2:                                                             # a tooth with a crown
        b.fill(smooth([(0.72, 0.74), (0.66, 0.46), (0.80, 0.12), (0.94, 0.34), (1.06, 0.34), (1.20, 0.12), (1.34, 0.46), (1.28, 0.74), (1.0, 0.68)], 6), PAPER, 0.04); b.fill([(0.76, 0.74), (0.72, 0.96), (0.88, 0.86), (1.0, 0.98), (1.12, 0.86), (1.28, 0.96), (1.24, 0.74)], GRAB, 0.035); [b.disc(1 + e * 0.12, 0.54, 0.035, BLACK, 0) for e in (-1, 1)]; b.stroke([(0.90, 0.44), (1.0, 0.40), (1.10, 0.44)], 0.03, BLACK, 0.1)
    elif q == 3:                                                             # shoes that walk alone
        for x, y, a in ((0.36, 0.22, 0.2), (1.06, 0.40, -0.15)):
            T = lambda u, v: (x + u * math.cos(a) - v * math.sin(a), y + u * math.sin(a) + v * math.cos(a)); b.fill(smooth([T(0, 0), T(0, 0.34), T(0.18, 0.36), T(0.30, 0.20), T(0.56, 0.12), T(0.58, 0)], 5), "#5a34b8", 0.035); b.fill([T(-0.02, -0.07), T(0.60, -0.07), T(0.60, 0.02), T(-0.02, 0.02)], PAPER, 0.03); [b.stroke([T(0.20 + 0.08 * i, 0.30 - 0.06 * i), T(0.28 + 0.08 * i, 0.34 - 0.06 * i)], 0.035, PAPER, 0) for i in range(3)]                          # noqa: B023,E731
    elif q == 4:                                                             # lips and a record
        b.disc(1.0, 0.5, 0.42, BLACK, 0); [b.stroke(np.concatenate([oval(1, 0.5, z), oval(1, 0.5, z)[:1]]), 0.012, "#5a5470", 0) for z in (0.24, 0.30, 0.36)]; b.fill(smooth([(0.74, 0.52), (0.90, 0.64), (1.0, 0.58), (1.10, 0.64), (1.26, 0.52), (1.0, 0.36)], 5), "#ff4a5a", 0.03); b.stroke([(0.74, 0.52), (1.0, 0.50), (1.26, 0.52)], 0.025, BLACK, 0.1)
    elif q == 5:                                                             # a moon in a cup
        b.fill([(0.62, 0.62), (0.72, 0.14), (1.22, 0.14), (1.32, 0.62)], PAPER, 0.04); b.stroke(oval(1.34, 0.42, 0.14, 0.13, 0, 14, -80, 90), 0.05, PAPER, 0); b.fill(smooth([(0.86, 0.60), (0.80, 0.80), (0.94, 0.96), (0.92, 0.82), (1.02, 0.68), (1.12, 0.64)], 5), GRAB, 0.03); [b.disc(x, y, 0.02, PAPER, 0) for x, y in ((0.4, 0.8), (1.6, 0.76), (0.3, 0.3), (1.7, 0.24))]
    elif q == 6:                                                             # scissors: hair
        [b.stroke([(0.60, 0.5 + e * 0.22), (1.62, 0.5 - e * 0.20)], [0.09, 0.05, 0.02], "#5a34b8", 0) or b.stroke(np.concatenate([oval(0.48, 0.5 + e * 0.27, 0.13), oval(0.48, 0.5 + e * 0.27, 0.13)[:1]]), 0.06, "#e8344a", 0) for e in (-1, 1)]; b.disc(1.02, 0.5, 0.04, BLACK, 0); b.fill(smooth([(1.40, 0.36), (1.60, 0.42), (1.78, 0.36), (1.70, 0.62), (1.50, 0.66)], 5), "#5a2a1a", 0.03)
    else:                                                                    # a cactus with a trumpet
        b.fill(smooth([(0.80, 0.10), (0.78, 0.70), (0.92, 0.84), (1.06, 0.70), (1.04, 0.10)], 6), "#8fe07a", 0.035); [b.stroke([(0.92, 0.36 + 0.1 * (e > 0)), (0.92 + e * 0.26, 0.40 + 0.1 * (e > 0)), (0.92 + e * 0.26, 0.66 + 0.1 * (e > 0))], 0.12, "#8fe07a", 0) for e in (-1, 1)]; b.stroke([(1.20, 0.80), (1.52, 0.86)], 0.05, GRAB, 0); b.fill([(1.48, 0.80), (1.74, 0.70), (1.74, 1.02), (1.48, 0.92)], GRAB, 0.03); [b.disc(0.92 + e * 0.06, 0.62, 0.022, BLACK, 0) for e in (-1, 1)]
    frame(b, w, h, 0.05); [b.disc(x, y, 0.028, "#fff6d0", 0.008) for x in np.linspace(0.08, w - 0.08, 11) for y in (0.06, h - 0.06)]


@pic("bb_conga")
def _bb_conga(b, w, h):
    """A billboard, 4 x 2: two big paws on a drum, the whole town jumps."""
    b.fill(R(-1, -1, w + 1, h + 1), "#ff8a3a", 0); b.rays(2.0, 0.9, 22, 0.0, 9.0, "#ff6a2a"); b.fill([(1.20, 0.0), (1.34, 1.10), (2.66, 1.10), (2.80, 0.0)], "#c8344a", 0.05); [b.stroke([(1.24 + 0.22 * i, 0.04), (1.38 + 0.20 * i, 1.06)], 0.035, GRAB, 0) for i in range(8)]; b.fill(oval(2.0, 1.10, 0.68, 0.16), "#fff0d0", 0.05)
    for s in (-1, 1):
        x = 2 + s * 0.46; b.stroke([(2 + s * 2.2, 2.2), (2 + s * 1.2, 1.9), (x + s * 0.20, 1.42)], 0.50, BLACK, 0); b.stroke([(2 + s * 2.2, 2.2), (2 + s * 1.2, 1.9), (x + s * 0.20, 1.42)], 0.42, "#4a3a9a", 0); [b.stroke([(x + s * 0.16 + 0.13 * i, 1.38), (x + 0.15 * i - s * 0.04, 1.16)], 0.17, BLACK, 0) or b.stroke([(x + s * 0.16 + 0.13 * i, 1.38), (x + 0.15 * i - s * 0.04, 1.16)], 0.11, "#d890a0", 0) for i in (-1, 0, 1)]
    [b.stroke([(2 + s * q, 1.24), (2 + s * (q + 0.24), 1.34)], [0.07, 0.02], PAPER, 0.1) for s in (-1, 1) for q in (0.86, 1.2)]; r = np.random.default_rng(3); [b.fill(R(x, 0.02 + z, x + 0.26, 0.28 + z + t), "#2a1c5a", 0.03) or b.disc(x + 0.13, 0.20 + z, 0.03, GOLD, 0) for x, z, t in [(0.10 + 0.30 * i, r.uniform(0.02, 0.16), r.uniform(0.0, 0.3)) for i in (0, 1, 2, 9, 10, 11)]]; p4.worn(b, w, h, 11)


class Half(object):
    """A brush at half its size: a big picture on a small cell."""
    def __init__(self, b, q=0.5):
        self.b, self.q, self.R = b, q, b.R

    def fill(self, P, c, line=0.02, shade=None, **kw):
        self.b.fill(np.asarray(P, float) * self.q, c, line * self.q, **(dict(shade=(shade[0], shade[1], shade[2], shade[3] * self.q)) if shade else {}), **kw)

    def stroke(self, P, w, c, wob=0.0):
        self.b.stroke(np.asarray(P, float) * self.q, np.asarray(w, float) * self.q if not np.isscalar(w) else w * self.q, c, wob)

    def disc(self, x, y, r, c, line=0.02, ry=None, **kw):
        self.b.disc(x * self.q, y * self.q, r * self.q, c, line * self.q, **({} if ry is None else dict(ry=ry * self.q)), **kw)

    def rays(self, x, y, n, a, r, c):
        self.b.rays(x * self.q, y * self.q, n, a, r, c)

    def eye(self, x, y, r, *a, **kw):
        self.b.eye(x * self.q, y * self.q, r * self.q, *a, **kw)


def small(f):
    """Painted for 4 x 2, printed on 2 x 1."""
    def g_(b, w, h):
        f(Half(b), 4.0, 2.0) if w < 3 else f(b, w, h)
    return g_


@pic("ad_cat9")
def _ad_cat9(b, w, h):
    small(p4._ad_cat)(b, w, h)


@pic("bb_hush")
@small
def _bb_hush(b, w, h):
    """DEAD AIR's poster, 4 x 2: a metronome with a lock on it."""
    b.fill(R(-1, -1, w + 1, h + 1), "#2a8a9a", 0); b.rays(2.0, 0.3, 18, 0.0, 9.0, "#1f7486"); b.fill([(1.40, 0.10), (1.78, 1.86), (2.22, 1.86), (2.60, 0.10)], "#e8a03a", 0.06, shade=("#b8601a", 0, 0.5, 0.06)); b.fill([(1.62, 0.44), (1.84, 1.70), (2.16, 1.70), (2.38, 0.44)], "#4a2414", 0.04); b.stroke([(2.0, 0.44), (2.44, 1.74)], 0.06, PAPER, 0); b.fill(quad(2.18, 1.14, 2.42, 1.36, b.R, 0.01), "#ff4a6a", 0.03)
    [b.stroke([(1.30, 1.02), (2.0, 0.90), (2.70, 1.06)], q, c, 0.1) for q, c in ((0.16, BLACK), (0.10, "#c8d0e8"))]; [b.stroke([(1.30, 0.62), (2.0, 0.78), (2.70, 0.60)], q, c, 0.1) for q, c in ((0.16, BLACK), (0.10, "#c8d0e8"))]; b.fill(quad(1.80, 0.62, 2.20, 0.98, b.R, 0.015), "#ff4a6a", 0.045); b.stroke(oval(2.0, 0.98, 0.13, 0.16, 0, 14, 0, 180), 0.06, PAPER, 0); b.disc(2.0, 0.82, 0.045, BLACK, 0); [b.eye(x, y, 0.17, "#ff4a6a", (0.2, -0.4), 0.35, lidc="#1f5a6a") for x, y in ((0.55, 1.30), (0.95, 1.30), (3.05, 1.30), (3.45, 1.30))]; p4.worn(b, w, h, 12)


@pic("bb_train")
@small
def _bb_train(b, w, h):
    """4 x 2: the night train is a harmonica."""
    b.fill(R(-1, -1, w + 1, h + 1), "#4a2a9a", 0); b.rays(3.6, 1.0, 20, 0.0, 9.0, "#3d2188"); b.fill(smooth([(0.30, 0.56), (0.26, 1.30), (0.70, 1.48), (3.30, 1.48), (3.74, 1.14), (3.70, 0.56)], 5), "#ff5a7a", 0.06, shade=("#b82a5a", 270, 0.4, 0.06)); [b.fill(R(0.52 + 0.30 * i, 0.94, 0.74 + 0.30 * i, 1.22), "#ffe9a0", 0.03) for i in range(9)]; b.fill(R(0.30, 0.66, 3.70, 0.76), PAPER, 0.02); [b.disc(x, 0.50, 0.14, "#2a2440", 0.035) for x in (0.8, 1.3, 2.7, 3.2)]; b.fill([(3.70, 0.9), (4.2, 0.6), (4.2, 1.4), (3.72, 1.1)], "#fff6c0", 0); [b.stroke([(x, 1.62), (x + 0.2, 1.72), (x + 0.4, 1.62), (x + 0.6, 1.72)], 0.05, PAPER, 0.1) for x in (0.5, 1.6)]; p4.worn(b, w, h, 13)


@pic("neonwall")
def _neonwall(b, w, h):
    """A dance studio seen through a wide window, 2 x 1: legs, a barre, mirrors."""
    b.fill(R(-1, -1, w + 1, h + 1), "#ff9ac8", 0); b.fill(R(-1, -1, w + 1, 0.22), "#c0508a", 0); [b.stroke([(x, 0.22), (x, 1.1)], 0.02, "#e070a8", 0) for x in np.arange(0.25, 2, 0.35)]; b.stroke([(-0.1, 0.44), (2.1, 0.44)], 0.03, "#7a3a2a", 0)
    for i, x in enumerate((0.36, 0.86, 1.36, 1.80)):
        c = ("#4a2060", "#7a2050", "#2a3a80", "#5a1a3a")[i]; head(b, x, 0.78, 0.065, c); body(b, x, 0.36, 0.055, 0.70, c); b.stroke([(x, 0.40), (x - 0.03, 0.10)], 0.045, c, 0); b.stroke([(x, 0.40), (x + 0.20, 0.48 + 0.05 * i)], 0.040, c, 0); b.stroke([(x, 0.62), (x + 0.10, 0.80), (x + 0.02, 0.94)], 0.03, c, 0.2)
    frame(b, w, h, 0.05)


# =============================================================================================== pictures in the light of the room
@pic("door9")
def _door9(b, w, h, q=0):
    """House doors, 1 x 2."""
    c, d = (("#c8402e", "#8a2030"), ("#2a8a8a", "#125a68"), ("#7a4ab8", "#4a2a88"))[q]; b.fill(R(-1, -1, w + 1, h + 1), c, 0); [b.fill(quad(x, y, x + 0.32, y + t, b.R, 0.008), d, 0.024) for x in (0.14, 0.54) for y, t in ((0.18, 0.62), (0.92, 0.40))]; b.fill(oval(0.5, 1.42, 0.36, 0.40, 0, 18, 0, 180), "#ffd98a", 0.028); [b.stroke([(0.5, 1.42), (0.5 + 0.4 * math.cos(a), 1.42 + 0.44 * math.sin(a))], 0.022, BLACK, 0) for a in (0.8, 1.57, 2.34)]; b.disc(0.86, 0.90, 0.045, GOLD, 0.016); frame(b, w, h, 0.04)


@pic("shutter9")
def _shutter9(b, w, h):
    """A roller shutter somebody painted a face on. 2 x 2."""
    b.fill(R(-1, -1, w + 1, h + 1), "#8a94b8", 0); [b.stroke([(-0.1, y), (2.1, y)], 0.022, "#4a5078", 0.1) for y in np.arange(0.1, 2, 0.125)]; b.fill(oval(1.0, 0.98, 0.78, 0.70), "#ff5fae", 0.05); [b.disc(1 + s * 0.30, 1.16, 0.20, PAPER, 0.035) or b.disc(1 + s * 0.26, 1.12, 0.08, BLACK, 0) for s in (-1, 1)]; b.fill(smooth([(0.50, 0.80), (1.0, 0.72), (1.5, 0.80), (1.0, 0.36)], 6), "#5a0f30", 0.04); [b.fill(R(0.66 + 0.17 * i, 0.66, 0.80 + 0.17 * i, 0.78), PAPER, 0.018) for i in range(4)]; frame(b, w, h, 0.04)


@pic("washer9")
def _washer9(b, w, h, q=0):
    """The front of a dryer, 1 x 1: a round window, laundry going round."""
    b.fill(R(-1, -1, w + 1, h + 1), ("#f4f0ff", "#ffd8e8")[q], 0); b.fill(R(0.06, 0.82, 0.94, 0.94), "#7de0d0", 0.018); [b.disc(x, 0.88, 0.032, c, 0.010) for x, c in ((0.16, WEAK), (0.28, GRAB), (0.40, "#5a8ae0"))]; b.disc(0.5, 0.42, 0.36, "#8a84b0", 0.030); b.disc(0.5, 0.42, 0.29, "#1c2a5a", 0.020)
    for i, c in enumerate(("#ff5f7a", "#ffd21e", "#4fd0e0", PAPER)):
        a = i * math.pi / 2 + 0.5 + q; b.fill(smooth([(0.5 + 0.10 * math.cos(a), 0.42 + 0.10 * math.sin(a)), (0.5 + 0.26 * math.cos(a - 0.3), 0.42 + 0.26 * math.sin(a - 0.3)), (0.5 + 0.27 * math.cos(a + 0.6), 0.42 + 0.27 * math.sin(a + 0.6)), (0.5 + 0.12 * math.cos(a + 1.0), 0.42 + 0.12 * math.sin(a + 1.0))], 5), c, 0.014)
    b.stroke(oval(0.42, 0.52, 0.12, 0.10, 30, 10, 90, 180), 0.03, PAPER, 0); frame(b, w, h, 0.03)


@pic("seat9")
def _seat9(b, w, h):
    """The cloth of train seats, 2 x 1: a pattern that hides everything."""
    b.fill(R(-1, -1, w + 1, h + 1), "#e8453a", 0); r = np.random.default_rng(5); [b.fill(quad(x, y, x + 0.13, y + 0.06, r, 0.01), c, 0) for x, y, c in zip(r.uniform(0, 1.9, 46), r.uniform(0, 0.95, 46), [("#ffb52a", "#8a1a3a", "#ff8a6a")[i % 3] for i in range(46)])]; [b.stroke([(x, -0.1), (x, 1.1)], 0.03, "#7a1430", 0) for x in (0.0, 0.5, 1.0, 1.5, 2.0)]; b.stroke([(-0.1, 0.06), (2.1, 0.06)], 0.05, "#7a1430", 0)


@pic("plan9")
def _plan9(b, w, h):
    """The map of the lines, 2 x 1: a saxophone if you look twice."""
    b.fill(R(-1, -1, w + 1, h + 1), PAPER, 0); [b.stroke(smooth(P, 8, False), 0.045, c, 0) for P, c in (([(0.2, 0.86), (0.8, 0.80), (1.0, 0.30), (1.3, 0.16), (1.6, 0.34), (1.62, 0.66)], "#e8344a"), ([(0.1, 0.30), (0.6, 0.36), (1.1, 0.62), (1.9, 0.60)], "#2a8ad0"), ([(0.4, 0.10), (0.6, 0.55), (1.2, 0.86), (1.8, 0.88)], "#2aa06a"), ([(0.1, 0.62), (0.9, 0.52), (1.5, 0.12), (1.9, 0.14)], "#f0a01a"))]; [b.disc(x, y, 0.032, PAPER, 0.014) for x, y in ((0.2, 0.86), (0.6, 0.36), (0.93, 0.52), (1.1, 0.62), (1.6, 0.34), (1.62, 0.66), (1.3, 0.16), (1.8, 0.88), (0.6, 0.55))]; frame(b, w, h, 0.035)


@pic("notice9")
def _notice9(b, w, h, q=0):
    """Notices without words, 1 x 1: no drumming, mind the gator, lost cat (it is watching you)."""
    b.fill(R(-1, -1, w + 1, h + 1), (PAPER, GRAB, "#ffd8e8")[q], 0)
    if q == 0:
        b.fill(R(0.32, 0.26, 0.68, 0.52), "#5a8ae0", 0.03); b.fill(oval(0.5, 0.52, 0.18, 0.06), "#fff0d0", 0.02); [b.stroke([(0.5 + s * 0.30, 0.80), (0.5 + s * 0.05, 0.56)], 0.03, BLACK, 0) for s in (-1, 1)]; b.stroke(np.concatenate([oval(0.5, 0.5, 0.40), oval(0.5, 0.5, 0.40)[:1]]), 0.07, "#e8344a", 0); b.stroke([(0.22, 0.78), (0.78, 0.22)], 0.07, "#e8344a", 0)
    elif q == 1:
        b.fill([(0.5, 0.94), (0.96, 0.10), (0.04, 0.10)], BLACK, 0.03); b.fill([(0.5, 0.82), (0.86, 0.16), (0.14, 0.16)], GRAB, 0); b.fill(smooth([(0.28, 0.24), (0.34, 0.40), (0.72, 0.36), (0.74, 0.24)], 4), BLACK, 0); [b.fill([(0.40 + 0.08 * i, 0.38), (0.44 + 0.08 * i, 0.46), (0.48 + 0.08 * i, 0.38)], BLACK, 0) for i in range(4)]
    else:
        b.disc(0.5, 0.48, 0.24, "#ff9a3a", 0.03); [b.fill([(0.5 + s * 0.10, 0.66), (0.5 + s * 0.24, 0.86), (0.5 + s * 0.24, 0.54)], "#ff9a3a", 0.025) for s in (-1, 1)]; [b.disc(0.5 + s * 0.09, 0.52, 0.045, "#d8ff6a", 0.014) or b.stroke([(0.5 + s * 0.09, 0.49), (0.5 + s * 0.09, 0.55)], 0.016, BLACK, 0) for s in (-1, 1)]; [b.stroke([(0.16 + 0.14 * i, 0.02), (0.16 + 0.14 * i, 0.16)], 0.016, BLACK, 0) for i in range(6)]
    frame(b, w, h, 0.03)


# =============================================================================================== backdrops, cut out, shining
@pic("sky9")
def _sky9(b, w, h):
    """The town from far away, 8 x 2, goes on forever: slim towers that lean, windows, a bridge."""
    r = np.random.default_rng(29)
    for lay, (c, lo, hi, share) in enumerate((("#4a3a8e", 0.95, 1.90, 0.26), ("#2f2a74", 0.55, 1.45, 0.42), ("#1d1b52", 0.22, 0.90, 0.50))):
        x = 0.0
        while x < w - 0.05:
            d = min(r.uniform(0.18, 0.44), w - x); d = w - x if w - x - d < 0.16 else d; t = r.uniform(lo, hi); e = r.uniform(-0.05, 0.05); u = r.random(); b.fill([(x + 0.005, -0.1), (x + e, t), (x + d + e, t), (x + d - 0.005, -0.1)], c, 0.016, ink="#120f3a")
            if u < 0.24:
                b.fill([(x + e + d * 0.2, t), (x + e + d / 2, t + 0.14), (x + e + d * 0.8, t)], c, 0.014, ink="#120f3a"); b.stroke([(x + e + d / 2, t + 0.12), (x + e + d / 2, min(t + 0.30, 1.98))], 0.016, "#120f3a", 0); b.disc(x + e + d / 2, min(t + 0.28, 1.95), 0.020, WEAK, 0)
            elif u < 0.40:
                b.fill([(x + e + d * 0.3, t), (x + e + d * 0.7, t), (x + e + d * 0.7, t + 0.10), (x + e + d * 0.5, t + 0.16), (x + e + d * 0.3, t + 0.10)], "#120f3a", 0)
            nx = max(int(d / 0.070), 1); s = d / nx
            for i in range(nx):
                for y in np.arange(0.05, t - 0.07, 0.092):
                    if r.random() < share:
                        k = e * y / t; b.fill(R(x + k + i * s + s * 0.24, y, x + k + i * s + s * 0.76, y + 0.050), ("#ffd98a", "#ffb35a", "#ff8f5a", "#8fe8e0", "#ff86b8")[int(r.choice(5, p=(0.42, 0.26, 0.14, 0.10, 0.08)))], 0)
            x += d


# =============================================================================================== decals
@pic("c_zebra")
def _c_zebra(b, w, h):
    """Stripes to walk on, 4 x 1: worn by a million feet."""
    [b.fill(quad(0.22 + 1.0 * i, 0.04, 0.78 + 1.0 * i, 0.96, b.R, 0.02), "#f4ecff", 0) for i in range(4)]


@pic("c_lane")
def _c_lane(b, w, h):
    """A dash of the lane, 1 x 1 (used long and thin)."""
    b.fill(quad(0.30, 0.04, 0.70, 0.96, b.R, 0.02), "#fff0d0", 0)


@pic("c_manhole")
def _c_manhole(b, w, h):
    """An iron lid, 1 x 1: a drum skin with bolts."""
    b.disc(0.5, 0.5, 0.46, "#6a7098", 0.035); b.disc(0.5, 0.5, 0.37, "#565c86", 0.02); [b.stroke([(0.5 + 0.10 * math.cos(a), 0.5 + 0.10 * math.sin(a)), (0.5 + 0.34 * math.cos(a), 0.5 + 0.34 * math.sin(a))], 0.035, "#343862", 0) for a in np.arange(10) * math.pi / 5]; [b.disc(0.5 + 0.415 * math.cos(a), 0.5 + 0.415 * math.sin(a), 0.022, "#c8cce8", 0) for a in np.arange(12) * math.pi / 6]


@pic("c_drops")
def _c_drops(b, w, h):
    """Confetti nobody swept up, 1 x 1."""
    r = np.random.default_rng(8); [b.fill(quad(x, y, x + 0.07, y + 0.035, r, 0.012), ("#ff5fae", "#ffd21e", "#7dffd0", "#ff9a3a", "#a070ff")[i % 5], 0) for i, (x, y) in enumerate(r.uniform(0.04, 0.9, (26, 2)))]


@pic("cloth")
def _cloth(b, w, h, q=0):
    """Laundry on a line, 1 x 1, hangs from the upper edge."""
    c = ("#ff5f7a", "#fff0e0", "#4fc0d8", "#ffd23a", "#a070ff", "#7ae0a0")[q]
    if q in (0, 3):                                                          # a shirt
        b.fill([(0.28, 0.98), (0.04, 0.72), (0.18, 0.58), (0.28, 0.68), (0.26, 0.06), (0.74, 0.06), (0.72, 0.68), (0.82, 0.58), (0.96, 0.72), (0.72, 0.98), (0.58, 0.98), (0.5, 0.90), (0.42, 0.98)], c, 0.03); [b.disc(0.5, 0.2 + 0.18 * i, 0.022, BLACK, 0) for i in range(4)]
    elif q == 1:                                                             # a sheet with a patch
        b.fill(smooth([(0.02, 0.98), (0.98, 0.98), (0.96, 0.10), (0.7, 0.04), (0.4, 0.12), (0.04, 0.06)], 3), c, 0.028); b.fill(quad(0.56, 0.30, 0.78, 0.52, b.R, 0.02), "#ff9ac0", 0.018); [b.stroke([(x, 0.94), (x + 0.02, 0.2)], 0.012, "#c8b8d8", 0.2) for x in (0.24, 0.5, 0.8)]
    elif q == 2:                                                             # long johns
        b.fill([(0.26, 0.98), (0.74, 0.98), (0.78, 0.04), (0.58, 0.04), (0.5, 0.58), (0.42, 0.04), (0.22, 0.04)], c, 0.03); b.fill(R(0.26, 0.88, 0.74, 0.98), PAPER, 0.02)
    elif q == 4:                                                             # a dress
        b.fill(smooth([(0.36, 0.98), (0.34, 0.60), (0.10, 0.06), (0.90, 0.06), (0.66, 0.60), (0.64, 0.98), (0.5, 0.86)], 4), c, 0.03); [b.disc(x, y, 0.045, "#ffe9a0", 0) for x, y in ((0.36, 0.24), (0.62, 0.20), (0.50, 0.40), (0.46, 0.60))]
    else:                                                                    # two socks that do not match
        [b.fill([(x, 0.98), (x + 0.20, 0.98), (x + 0.20, 0.42), (x + 0.38, 0.26), (x + 0.30, 0.10), (x + 0.06, 0.14), (x, 0.36)], k, 0.028) for x, k in ((0.08, c), (0.54, "#ff8a3a"))]


SCREEN = {**{"win:%d" % i: (i % 8, i // 8, 1, 1) for i in range(32)}, "sg:0": (0, 4, 2, 1), "sg:1": (2, 4, 2, 1), "sg:2": (4, 4, 2, 1), "sg:3": (6, 4, 2, 1), "sg:4": (0, 5, 2, 1), "sg:5": (2, 5, 2, 1), "sg:6": (4, 5, 2, 1), "sg:7": (6, 5, 2, 1), "bb_conga": (0, 6, 4, 2), "bb_hush": (4, 6, 2, 1), "bb_train": (6, 6, 2, 1), "neonwall": (4, 7, 2, 1), "ad_cat9": (6, 7, 2, 1)}
PROPS = {"tank": (0, 0, 4, 2), "shutter9": (4, 0, 2, 2), "cone": (6, 0, 2, 2), "door9:0": (0, 2, 1, 2), "door9:1": (1, 2, 1, 2), "door9:2": (2, 2, 1, 2), "washer9:0": (3, 2, 1, 1), "washer9:1": (3, 3, 1, 1), "meter:0": (4, 2, 2, 1), "seat9": (6, 2, 2, 1), "plan9": (4, 3, 2, 1), "tourcase:0": (6, 3, 2, 1), "tourcase:1": "tourcase:0", "tourcase:2": "tourcase:0", "notice9:0": (0, 4, 1, 1), "notice9:1": (1, 4, 1, 1), "notice9:2": (2, 4, 1, 1), "grille": (3, 4, 1, 1), "fan": (4, 4, 1, 1), "vent4": (5, 4, 1, 1), **{"box:%d" % i: (i, 5, 1, 1) for i in range(3)}, **{"suitcase:%d" % i: (3 + i, 5, 1, 1) for i in range(3)}, "suitcase:3": "suitcase:0", "suitcase:4": "suitcase:1", "canopy:0": (6, 4, 1, 1), "canopy:1": (7, 4, 1, 1), "canopy:2": "canopy:0", "radio": (6, 5, 1, 1), "loft": (0, 6, 2, 2), "coats": (2, 6, 4, 2), "shelfstuff:0": (6, 6, 2, 1), "shelfstuff:1": (6, 7, 2, 1)}
CUT = {"sky9": (0, 0, 8, 2), "bank:0": (0, 2, 8, 2), "moon": (0, 4, 2, 2), "crowd:0": (2, 4, 2, 1), "crowd:1": (2, 5, 2, 1), "birds": (4, 4, 1, 1), "balloon": (5, 4, 1, 1), "puff:0": (6, 4, 2, 1), "puff:1": (6, 5, 2, 1), "rows": 6}
DECALS = {"c_zebra": (0, 0, 4, 1), "c_wet": (4, 0, 2, 1), "c_stripes": (6, 0, 2, 1), "c_manhole": (0, 1, 1, 1), "c_lane": (1, 1, 1, 1), "c_drops": (2, 1, 1, 1), "c_chev": (4, 1, 2, 1), "c_oil": (6, 1, 1, 1), "c_bird": (7, 1, 1, 1), "c_ring": (0, 2, 2, 2), "g_crown": (2, 2, 2, 2), "g_mouth": (4, 2, 2, 2), "g_bolt": (6, 2, 1, 2), "g_hand": (7, 2, 1, 1), "g_note": (7, 3, 1, 1), "g_eyes": (0, 4, 2, 1), "g_arrow": (2, 4, 2, 1), "tag": (4, 4, 1, 1), "splat:0": (5, 4, 1, 1), "drips:0": (6, 4, 2, 2), "c_eyes": (3, 1, 1, 1), **{"cloth:%d" % i: (i, 5, 1, 1) for i in range(6)}, "rows": 6}


def materials(k, surfaces):
    """Four picture sheets: props (lit), screen (windows and signs, shine), cut (backdrops, shine, cut out), decal (lit, cut out)."""
    me = sys.modules[__name__]; base = rev(ink, pp.st, blocks); all_ = dict(pp.SURFACES, **SURFACES); out = pp.out
    for n in surfaces:
        f, m, px = all_[n]; tg.GENERATORS["pit_" + n] = lambda size=px, seed=0, f=f, **_: out(f(size).array(0.0)); k.material(n, "pit_" + n, m, px, dict(rev=rev(f, Tile, quad) + base), **(dict(unshaded=True) if n in GLOWS else {}))
    tg.GENERATORS["pit_skin"] = lambda size=1024, seed=0, **_: out(k.frames.skin.paint()); k.material("trim", "pit_skin", 1.0, 1024, dict(rev=base)); k.material("cloth", "pit_skin", 1.0, 1024, dict(rev=base), cull="off", transparency="cutout", alpha_cutoff=0.5)
    fs = [f for n, f in inspect.getmembers(me, inspect.isfunction) if f.__module__ == __name__ and n not in ("materials", *[q[0].__name__ for q in SURFACES.values()])]; src = rev(ink, pics) + rev(pp) + rev(p4) + rev(*fs); k.cells_ = {}; cut = dict(transparency="cutout", alpha_cutoff=0.5)
    for key, lay, px, kw in (("props", PROPS, 2048, {}), ("screen", SCREEN, 2048, dict(unshaded=True)), ("cut", CUT, 1024, dict(unshaded=True, cull="off", **cut)), ("decal", DECALS, 1024, cut)):
        q = "pit9_" + key; f = pics.cutouts if key in ("decal", "cut") else pics.sheet; tg.GENERATORS[q] = lambda size=px, seed=0, f=f, lay=lay, **_: out(*f(lay, size)); k.material(key, q, 1.0, px, dict(rev=src, layout={a: list(c) if isinstance(c, tuple) else c for a, c in lay.items()}), **kw); c = pics.cells(lay, px)
        if key == "decal":
            k.decals = c
        else:
            k.cells_.update(c); k.sheet_of.update({n: key for n in c})
    k.material("glow", None, unshaded=True, cull="off", transparency="cutout", alpha_cutoff=0.5); k.material("beam", None, unshaded=True, cull="off", transparency="blend"); k.material("dark", None, unshaded=True, tint=(0.05, 0.035, 0.07, 1)); k.unlit |= {"screen", "cut", "dark", *GLOWS}


if __name__ == "__main__":                                                   # look at the sheets: build_floor9_paint.py <folder> [props screen cut decal surf]
    from PIL import Image
    to = sys.argv[1]; big = lambda a: Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))                                                        # noqa: E731
    for key, lay, px, f in (("props", PROPS, 1024, pics.sheet), ("screen", SCREEN, 1536, pics.sheet), ("cut", CUT, 1024, pics.cutouts), ("decal", DECALS, 1024, pics.cutouts)):
        if len(sys.argv) < 3 or key in sys.argv[2:]:
            o = f(lay, px); a = o[0] if len(o) == 1 else o[0] * o[1][..., None] + np.array([0.25, 0.22, 0.45]) * (1 - o[1][..., None]); big(a).save("%s/%s.png" % (to, key))
    if len(sys.argv) < 3 or "surf" in sys.argv[2:]:
        Image.fromarray(np.concatenate([np.asarray(big(f(512).array(0.0))) for f, _, _ in SURFACES.values()], 1)).save(to + "/surf.png")
