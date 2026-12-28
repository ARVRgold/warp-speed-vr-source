"""build_after_party_paint - the print shop of THE AFTERPARTY: the inside of a jukebox (sleeves, speaker cloth, bubble tubes, a diner floor), its coins, buttons and labels,
six posters for the line-ups and the twelve stickers (the same drawings hang on the walls and lie on the bar). Same brush as pitkit_paint; only the line-up posters have words.
    python3 build_after_party_paint.py /tmp/x [names]      a look at everything"""
import inspect
import math
import sys

import numpy as np

import build_floor3_paint as f3
import pitkit_paint as pp
from pitkit_paint import BLACK, BONE, HOT, PAPER, Tile, frame, g, glove, hand, heart, oval, pic, pics, quad, rev, smooth, tg, R, ink  # noqa: F401
from build_floor3_paint import rec

AMBER, CYAN, UV, NIGHT, ACID, WINE = "#ffab2e", "#3fd8ff", "#7a4dff", "#1c1626", "#b8f03a", "#8a1f4a"


# =============================================================================================== surfaces that repeat
def chess(px):
    """A diner floor: squares of 0.625 m by turns, waxed, a few heel marks."""
    b = Tile(2.5, px, g(0.30), 101); r = np.random.default_rng(101); s = 0.625
    for i in range(4):
        for j in range(4):
            x, y = i * s, j * s; dark = (i + j) % 2; b.fill(quad(x + 0.010, y + 0.010, x + s - 0.010, y + s - 0.010, r, 0.002, 0.012), g(0.34 if dark else 0.97), 0); q = (i * 3 + j * 5) % 4
            if q < 2:                                                        # the shine lies in every square the same way
                u = 0.10 + 0.12 * q; b.fill([(x + u, y + 0.05), (x + u + 0.09, y + 0.05), (x + u + 0.27, y + s - 0.05), (x + u + 0.18, y + s - 0.05)], g(0.46 if dark else 1.0), 0); b.fill([(x + u + 0.13, y + 0.05), (x + u + 0.15, y + 0.05), (x + u + 0.33, y + s - 0.05), (x + u + 0.31, y + s - 0.05)], g(0.46 if dark else 1.0), 0)
    for x, y, a in ((0.4, 1.9, 0.5), (1.7, 0.7, 2.2), (2.2, 2.1, 1.1)):
        b.stroke([(x, y), (x + 0.16 * math.cos(a), y + 0.16 * math.sin(a))], [0.004, 0.018, 0.004], g(0.55), 0.2)
    return b


def sleeves(px):
    """The magazine of the jukebox: record sleeves on edge, shelf over shelf; here and there one is pulled out and shows its black disc."""
    b = Tile(2.5, px, BLACK, 103); r = np.random.default_rng(103); H = 1.25; hue = [np.array(ink.Ink.col(c)) if hasattr(ink.Ink, "col") else None for c in ("#ff7ab8", "#ffc466", "#8fdcf4", "#b79cff", "#fff0d8", "#ff8f7a", "#e2d6f4", "#c8b0dc")]; dim = lambda c, k: tuple(float(v) * k for v in c)                                       # noqa: E731
    for j in range(2):
        y = j * H; b.fill(R(-0.1, y, 2.6, y + 0.085), g(0.62), 0.012); b.stroke([(-0.1, y + 0.060), (2.6, y + 0.060)], 0.012, g(0.95), 0); x = 0.0
        while x < 2.5 - 1e-6:
            w = min(float(r.choice([0.045, 0.055, 0.07, 0.09])), 2.5 - x); w = 2.5 - x if 2.5 - x - w < 0.04 else w; h = float(r.choice([0.98, 1.02, 1.06])); v = float(r.choice([0.62, 0.74, 0.86, 1.0])); c = hue[int(r.integers(0, 8))]; out = r.random() < 0.05 and w > 0.05
            if out:
                b.disc(x + w / 2, y + 0.10 + h * 0.52, 0.30, g(0.20), 0.010, ry=0.44); b.stroke(oval(x + w / 2, y + 0.10 + h * 0.52, 0.22, 0.33, 0, 30, 30, 120), 0.012, g(0.7), 0)
            b.fill([(x + 0.004, y + 0.090), (x + w - 0.004, y + 0.090), (x + w - 0.004, y + 0.09 + h), (x + 0.004, y + 0.09 + h)], dim(c, v), 0.006); b.fill(R(x + 0.006, y + 0.09 + h * 0.70, x + w - 0.006, y + 0.09 + h * 0.78), dim(c, v * 0.5), 0); x += w
            if w > 0.06:
                b.disc(x - w / 2, y + 0.09 + h * 0.30, w * 0.24, (0.16, 0.12, 0.20), 0)
    b.dotted(lambda x, y: np.clip(0.55 - np.mod(y, H) * 0.9, 0, 0.5) * 0 + np.clip(np.mod(y, H) * 1.6 - 1.45, 0, 0.6), BLACK, 60); return b


def weave(px):
    """Speaker cloth: a basket of thick threads, and gold wire through it."""
    b = Tile(1.25, px, BLACK, 107); n = 10; s = 1.25 / n
    for i in range(n):
        for j in range(n):
            x, y = i * s, j * s; up = (i + j) % 2; c = g(0.92 if (i * 7 + j * 3) % 5 else 0.76)
            b.fill(quad(x + (0.022 if up else 0.004), y + (0.004 if up else 0.022), x + s - (0.022 if up else 0.004), y + s - (0.004 if up else 0.022), np.random.default_rng(i * 31 + j), 0.001, 0.012), c, 0); q = [(x + s * 0.36, y + 0.014), (x + s * 0.36, y + s - 0.014)] if up else [(x + 0.014, y + s * 0.62), (x + s - 0.014, y + s * 0.62)]; b.stroke(q, 0.012, g(1.0), 0)
    return b


def tubes(px):
    """A lit glass tube with bubbles, for the columns (it shines by itself, the room gives the color)."""
    b = Tile(1.25, px, g(0.50), 109); r = np.random.default_rng(109); b.dotted(lambda x, y: 0.25 + 0.22 * np.sin(y * 2 * math.pi / 1.25), g(0.66), 34)
    for i in range(46):
        x, y, q = r.uniform(0, 1.25), r.uniform(0, 1.25), float(r.choice([0.018, 0.026, 0.040, 0.058, 0.080])); b.disc(x, y, q, g(0.86), 0); b.disc(x + q * 0.10, y - q * 0.14, q * 0.74, g(0.60), 0); b.disc(x - q * 0.34, y + q * 0.36, q * 0.24, g(1.0), 0)
    return b


def flutes(px):
    """Chrome in folds: the trim of a jukebox. Every fold has a black valley, a grey flank and a white edge."""
    b = Tile(1.25, px, BLACK, 113); n = 8; s = 1.25 / n
    for i in range(n):
        x = i * s; b.fill(R(x + 0.010, -0.1, x + s - 0.010, 1.35), g(0.62), 0); b.fill(R(x + 0.030, -0.1, x + 0.074, 1.35), g(1.0), 0); b.fill(R(x + s - 0.045, -0.1, x + s - 0.024, 1.35), g(0.80), 0)
    b.dotted(lambda x, y: 0.30 + 0.30 * np.sin(y * 2 * math.pi / 1.25 + 1.0), g(0.48), 44); return b


SURFACES = {"chess": (chess, 2.5, 1024), "sleeves": (sleeves, 2.5, 1024), "weave": (weave, 1.25, 512), "tubes": (tubes, 1.25, 512), "flutes": (flutes, 1.25, 256)}


# =============================================================================================== small drawings everything shares
def star(b, x, y, r, c, line=0.03, n=5, q=0.45, turn=90.0):
    b.fill([(x + r * k * math.cos(math.radians(turn + 180.0 * i / n)), y + r * k * math.sin(math.radians(turn + 180.0 * i / n))) for i in range(2 * n) for k in [1.0 if i % 2 == 0 else q]], c, line)


def note(b, x, y, r, c, line=0.03):
    P = lambda q: [(x + u * r, y + v * r) for u, v in q]                                                                              # noqa: E731
    b.fill(P([(-0.52, -0.55), (-0.30, -0.55), (-0.30, 0.50), (0.62, 0.72), (0.62, -0.35), (0.84, -0.35), (0.84, 1.02), (-0.52, 0.70)]), c, line); b.disc(x - 0.62 * r, y - 0.62 * r, 0.36 * r, c, line, ry=0.28 * r); b.disc(x + 0.52 * r, y - 0.42 * r, 0.36 * r, c, line, ry=0.28 * r)


def bolt(b, x, y, r, c, line=0.03):
    b.fill([(x + u * r, y + v * r) for u, v in ((0.28, 1.0), (-0.56, -0.12), (-0.08, -0.08), (-0.30, -1.0), (0.58, 0.20), (0.08, 0.16), (0.52, 1.0))], c, line)


def hearty(b, x, y, r, c, line=0.03):
    t = np.linspace(0, 2 * math.pi, 40)[:-1]; b.fill([(x + r * 0.062 * 16 * math.sin(a) ** 3, y + r * 0.066 * (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)) + r * 0.10) for a in t], c, line)


def cutout(b, w, h, back, ring=PAPER):
    """The shape of a sticker: a round corner square with a white rim."""
    k = min(w, h) * 0.5; x, y = w / 2, h / 2; o = lambda r: [(x + r * np.sign(math.cos(a)) * abs(math.cos(a)) ** 0.55, y + r * np.sign(math.sin(a)) * abs(math.sin(a)) ** 0.55) for a in np.linspace(0, 2 * math.pi, 41)[:-1]]      # noqa: E731
    b.fill(o(k * 0.97), BLACK, 0); b.fill(o(k * 0.93), ring, 0); b.fill(o(k * 0.80), back, 0); return k * 0.80, o(k * 0.80)


# =============================================================================================== the twelve stickers
BACK = ("#3fd8ff", "#ffd21f", "#ff2f92", "#b8f03a", "#ff8a3a", "#ffd21f", "#7a4dff", "#ff2f92", "#3fd8ff", "#ff5a3c", "#ffab2e", "#7a4dff")


@pic("sticker")
def sticker(b, w, h, q=0):
    """0 spikes, 1 louder, 2 encore, 3 double time, 4 deep pockets, 5 hot hands, 6 thick skin, 7 second soda, 8 sharp, 9 tight, 10 lucky, 11 crowd pleaser."""
    k, o = cutout(b, w, h, BACK[q]); x, y = w / 2, h / 2; P = lambda s: [(x + u * k, y + v * k) for u, v in s]; L = 0.055 * k * 2 * 0.5; keep = b.clip; b.clip = b.mask(o); f = np.random.default_rng(q)                                                                  # noqa: E731
    dark = "#%02x%02x%02x" % tuple(int(int(BACK[q][i:i + 2], 16) * 0.78) for i in (1, 3, 5)); b.rays(x, y, 9, 0.0, 3, dark, 2, 0.5); b.clip = keep
    if q == 0:                                                               # a wristband that bites
        for i in range(5):
            u = -0.60 + 0.30 * i; b.fill(P([(u - 0.13, 0.16), (u + 0.13, 0.16), (u * 1.16, 0.74)]), "#e8ecff", L); b.fill(P([(u - 0.13, -0.16), (u + 0.13, -0.16), (u * 1.16, -0.74)]), "#b9c2e4", L)
        b.fill(smooth(P([(-0.86, 0.20), (-0.4, 0.26), (0.4, 0.26), (0.86, 0.20), (0.90, -0.18), (0.4, -0.26), (-0.4, -0.26), (-0.90, -0.18)]), 5), "#2c2136", L); [b.disc(*P([(u, 0.0)])[0], 0.085 * k, AMBER, L * 0.8) for u in (-0.60, -0.30, 0.0, 0.30, 0.60)]
    elif q == 1:                                                             # a speaker that shouts
        b.fill(P([(-0.74, -0.30), (-0.40, -0.30), (0.02, -0.66), (0.02, 0.66), (-0.40, 0.30), (-0.74, 0.30)]), "#2c2136", L); b.fill(P([(-0.62, -0.18), (-0.44, -0.18), (-0.44, 0.18), (-0.62, 0.18)]), HOT, 0); [b.stroke(oval(x + 0.04 * k, y, r * k, r * 1.1 * k, 0, 40, -46, 46), 0.13 * k, BLACK, 0.1) or b.stroke(oval(x + 0.04 * k, y, r * k, r * 1.1 * k, 0, 40, -44, 44), 0.07 * k, c, 0.1) for r, c in ((0.28, PAPER), (0.52, HOT), (0.76, PAPER))]
    elif q == 2:                                                             # a heart that gets up again
        hearty(b, x, y - 0.02 * k, 0.86 * k, "#ffe9f2", L); bolt(b, x, y + 0.02 * k, 0.46 * k, HOT, L * 0.8); [b.stroke(P([(s * 0.52, 0.50), (s * 0.66, 0.70)]), 0.07 * k, BLACK, 0.1) for s in (-1, 1)]
    elif q == 3:                                                             # a sneaker in a hurry
        [b.stroke(P([(-0.92, v), (-0.52 + 0.10 * i, v)]), 0.085 * k, BLACK, 0.1) for i, v in enumerate((-0.10, 0.12, 0.34))]; b.fill(smooth(P([(-0.44, 0.50), (-0.02, 0.44), (0.08, 0.14), (0.62, -0.04), (0.84, -0.20), (0.82, -0.36), (-0.46, -0.36), (-0.50, 0.0)]), 5), HOT, L); b.fill(smooth(P([(-0.54, -0.32), (0.86, -0.30), (0.90, -0.46), (0.76, -0.56), (-0.46, -0.56), (-0.58, -0.46)]), 5), PAPER, L); [b.stroke(P([(0.02 + 0.16 * i, 0.24 - 0.10 * i), (0.14 + 0.16 * i, 0.36 - 0.10 * i)]), 0.055 * k, PAPER, 0) for i in range(3)]; bolt(b, x - 0.20 * k, y + 0.04 * k, 0.24 * k, "#ffd21f", L * 0.7)
    elif q == 4:                                                             # a pocket full of rounds
        [b.fill(P([(u - 0.12, 0.0), (u - 0.12, 0.42 + e), (u, 0.72 + e), (u + 0.12, 0.42 + e), (u + 0.12, 0.0)]), c, L) for u, e, c in ((-0.36, -0.04, "#ffd21f"), (0.0, 0.08, PAPER), (0.36, -0.02, "#ffd21f"))]; b.fill(smooth(P([(-0.70, 0.22), (0.70, 0.22), (0.66, -0.44), (0.0, -0.80), (-0.66, -0.44)]), 4), "#2f4fd0", L); b.stroke(P([(-0.62, 0.06), (0.62, 0.06)]), 0.035 * k, "#ffd21f", 0.3); [b.disc(*P([(s * 0.52, -0.10)])[0], 0.06 * k, "#ffd21f", L * 0.6) for s in (-1, 1)]; b.stroke(P([(-0.26, -0.30), (0.0, -0.46), (0.26, -0.30)]), 0.055 * k, BLACK, 0.1)
    elif q == 5:                                                             # a fist on fire
        b.fill(smooth(P([(-0.66, -0.36), (-0.74, 0.16), (-0.46, 0.10), (-0.40, 0.72), (-0.10, 0.40), (0.10, 0.86), (0.30, 0.36), (0.56, 0.66), (0.72, 0.0), (0.62, -0.40)]), 5), "#ff5a1e", L); hand(b, x, y - 0.14 * k, 0.44 * k, 0, 1, cuff="#2c2136", line=L)
    elif q == 6:                                                             # a shield of plasters
        b.fill(smooth(P([(-0.66, 0.56), (0.0, 0.76), (0.66, 0.56), (0.60, -0.16), (0.0, -0.78), (-0.60, -0.16)]), 4), "#c8c2e8", L)
        for s in (-1, 1):
            c, n = math.cos(math.radians(40 * s)), math.sin(math.radians(40 * s)); T = lambda z: P([(u * c - v * n, u * n + v * c + 0.04) for u, v in z]); b.fill(smooth(T([(-0.66, -0.15), (0.66, -0.15), (0.74, 0.0), (0.66, 0.15), (-0.66, 0.15), (-0.74, 0.0)]), 4), "#f0b890", L); b.fill(T([(-0.18, -0.13), (0.18, -0.13), (0.18, 0.13), (-0.18, 0.13)]), "#ffe0c0", 0)                       # noqa: E731,B023
        [b.disc(*P([(u, v + 0.04)])[0], 0.035 * k, "#b8785a", 0) for u in (-0.08, 0.08) for v in (-0.06, 0.06)]
    elif q == 7:                                                             # two cans
        for u, c, t in ((0.24, CYAN, -10), (-0.24, "#ffd21f", 8)):
            a, n = math.cos(math.radians(t)), math.sin(math.radians(t)); T = lambda z: P([(u + p * a - v * n, p * n + v * a - 0.02) for p, v in z]); b.fill(T([(-0.27, -0.58), (0.27, -0.58), (0.31, -0.48), (0.31, 0.44), (0.25, 0.58), (-0.25, 0.58), (-0.31, 0.44), (-0.31, -0.48)]), c, L); b.fill(T([(-0.29, 0.44), (0.29, 0.44), (0.24, 0.56), (-0.24, 0.56)]), "#e8ecff", 0); bolt(b, *T([(0, -0.06)])[0], 0.27 * k, PAPER, L * 0.7)         # noqa: E731,B023
        [b.disc(*P([z])[0], r * k, PAPER, L * 0.7) for z, r in (((-0.30, 0.74), 0.09), ((-0.08, 0.82), 0.06), ((0.36, 0.70), 0.07))]
    elif q == 8:                                                             # a saw with a grin
        n = 12; b.fill([(x + r * k * math.cos(a), y + r * k * math.sin(a)) for i in range(n) for r, a in ((0.80, 2 * math.pi * i / n), (0.58, 2 * math.pi * (i + 0.12) / n))], "#e8ecff", L); b.disc(x, y, 0.46 * k, "#b9c2e4", L * 0.7); [b.disc(*P([(s * 0.17, 0.12)])[0], 0.085 * k, BLACK, 0) for s in (-1, 1)]; b.fill(smooth(P([(-0.28, -0.06), (0.28, -0.06), (0.18, -0.27), (-0.18, -0.27)]), 5), BLACK, 0); [b.fill(P([(u, -0.07), (u + 0.11, -0.07), (u + 0.055, -0.17)]), PAPER, 0) for u in (-0.22, -0.11, 0.0, 0.11)]
    elif q == 9:                                                             # three holes, one place
        [b.disc(x, y, r * k, c, L * 0.8) for r, c in ((0.78, PAPER), (0.56, "#2f4fd0"), (0.34, PAPER))]; [b.disc(*P([z])[0], 0.115 * k, BLACK, 0) for z in ((0.0, 0.10), (-0.10, -0.07), (0.11, -0.06))]; [b.stroke(P([(u, v), (u * 1.35, v * 1.35)]), 0.03 * k, BLACK, 0.2) for u, v in ((0.0, 0.30), (-0.30, -0.12), (0.30, -0.14))]
    elif q == 10:                                                            # a clover that winks
        for i in range(4):
            a = math.radians(45 + 90 * i); b.disc(x + 0.36 * k * math.cos(a), y + 0.08 * k + 0.36 * k * math.sin(a), 0.33 * k, "#3fae4a", L)
        b.disc(x, y + 0.08 * k, 0.30 * k, "#3fae4a", 0); b.stroke(P([(0.02, -0.26), (0.10, -0.56), (0.30, -0.78)]), 0.13 * k, BLACK, 0.1); b.stroke(P([(0.02, -0.26), (0.10, -0.56), (0.28, -0.74)]), 0.07 * k, "#3fae4a", 0.1); b.disc(*P([(-0.18, 0.16)])[0], 0.09 * k, BLACK, 0); b.stroke(P([(0.08, 0.14), (0.20, 0.20), (0.32, 0.14)]), 0.055 * k, BLACK, 0); b.stroke(smooth(P([(-0.20, -0.08), (0.04, -0.18), (0.28, -0.04)]), 5, False), 0.055 * k, BLACK, 0)
    else:                                                                    # hands that clap
        for s in (-1, 1):
            c, n = math.cos(math.radians(16 * s)), math.sin(math.radians(16 * s)); T = lambda z: P([(s * 0.10 + s * (u * c * 1.0) + v * -n * 1.0, u * n * s * 0 + v * c - 0.10) for u, v in z]); b.fill(T([(0.04, -0.70), (0.46, -0.70), (0.44, -0.42), (0.06, -0.42)]), "#2c2136", L); b.fill(smooth(T([(0.02, -0.44), (0.44, -0.44), (0.52, -0.04), (0.46, 0.44), (0.34, 0.62), (0.22, 0.70), (0.08, 0.66), (0.0, 0.40)]), 5), ("#f6b98a", "#ffd0a0")[s > 0], L); [b.stroke(T([(u, 0.60 - 0.3 * abs(u - 0.2)), (u - 0.02, 0.22)]), 0.032 * k, BLACK, 0.1) for u in (0.15, 0.29)]                                    # noqa: E731,B023
        [b.stroke(P([(u, v), (u * 1.22, v + 0.17)]), 0.075 * k, BLACK, 0.1) for u, v in ((-0.44, 0.60), (0.0, 0.66), (0.44, 0.60))]


# =============================================================================================== pictures of the jukebox
@pic("coin")
def _coin(b, w, h, q=0):
    """What this place runs on: a coin with a fist or a heart, 2 x 2, filled to the edge (it becomes a round card)."""
    c, d = (("#e6a92e", "#ffd86a"), ("#c9c2dc", "#f1edff"))[q % 2]; b.fill(R(-1, -1, w + 1, h + 1), c, 0); b.disc(w / 2, h / 2, w * 0.49, c, 0.05); [b.stroke([(w / 2 + w * r0 * math.cos(a), h / 2 + w * r0 * math.sin(a)), (w / 2 + w * 0.485 * math.cos(a), h / 2 + w * 0.485 * math.sin(a))], 0.028, BLACK, 0) for a in np.arange(36) * math.pi / 18 for r0 in [0.445]]; b.disc(w / 2, h / 2, w * 0.40, d, 0.045)
    b.fill([(w * 0.20, h * 0.62), (w * 0.62, h * 0.86), (w * 0.80, h * 0.80), (w * 0.24, h * 0.46)], "#ffffff" if q % 2 else "#fff0b0", 0)
    if q % 2 == 0:
        hand(b, w / 2, h * 0.56, w * 0.17, 0, 1, c=c, cuff="#a86a1c", line=0.045); [b.stroke([(w / 2 + u * w, h * 0.76 + v * h), (w / 2 + u * 1.3 * w, h * 0.81 + v * h * 1.2)], 0.05, BLACK, 0.1) for u, v in ((-0.16, 0.0), (0.0, 0.035), (0.16, 0.0))]
    else:
        hearty(b, w / 2, h / 2, w * 0.25, "#8f88b8", 0.045); bolt(b, w / 2, h / 2, w * 0.13, d, 0.03)


@pic("label")
def _label(b, w, h, q=0):
    """The middle of a five meter record, 2 x 2."""
    c, d, e = ((HOT, "#ffd0e6", AMBER), (AMBER, "#fff0c0", HOT), (CYAN, "#e0fbff", UV), (UV, "#d8c8ff", ACID))[q % 4]; b.fill(R(-1, -1, w + 1, h + 1), c, 0); x, y, r = w / 2, h / 2, w / 2; b.disc(x, y, r * 0.98, c, 0.04); keep = b.clip; b.clip = b.mask(oval(x, y, r * 0.93, r * 0.93)); b.fill(R(-1, -1, w + 1, y - r * 0.12), d, 0)
    for i in range(7):
        b.fill([(x, y - r * 0.12), (x + 3 * math.cos(math.radians(180 * i / 7 + 6)), y - r * 0.12 + 3 * math.sin(math.radians(180 * i / 7 + 6))), (x + 3 * math.cos(math.radians(180 * i / 7 + 18)), y - r * 0.12 + 3 * math.sin(math.radians(180 * i / 7 + 18)))], e, 0)
    b.clip = keep; b.stroke(oval(x, y, r * 0.93, r * 0.93, 0, 50, 0, 360), 0.035, BLACK, 0); [f(b, x + u * r, y + v * r, r * 0.20, BLACK, 0) for f, u, v in ((note, -0.5, -0.45), (bolt, 0.0, -0.58), (hearty, 0.5, -0.45))]; b.disc(x, y, r * 0.10, BLACK, 0)


@pic("keys")
def _keys(b, w, h, q=0):
    """A row of selection buttons, 4 x 1: chrome bed, lit caps, a sign on each."""
    b.fill(R(-1, -1, w + 1, h + 1), "#8f88a8", 0); b.fill(R(-1, h * 0.86, w + 1, h + 1), "#f1edff", 0); b.fill(R(-1, -1, w + 1, h * 0.10), "#4a4468", 0); hue = ("#ff5aa8", "#ffc04a", "#fff0c8", "#7ae4ff", "#ff5aa8", "#ffc04a"); n = 6
    for i in range(n):
        x = (i + 0.5) * w / n; c = hue[(i * 5 + q * 2) % 6]; o = [(x + 0.27 * u, h * 0.48 + 0.34 * v) for u, v in ((-1, -0.8), (-0.8, -1), (0.8, -1), (1, -0.8), (1, 0.8), (0.8, 1), (-0.8, 1), (-1, 0.8))]; b.fill([(p, v - 0.05) for p, v in o], BLACK, 0.02); b.fill(o, c, 0.035); b.fill([(x - 0.18, h * 0.68), (x + 0.10, h * 0.68), (x + 0.04, h * 0.75), (x - 0.18, h * 0.75)], "#ffffff", 0); s = (i * 7 + q * 3) % 6; y = h * 0.44
        if s == 0:
            note(b, x, y, 0.15, BLACK, 0)
        elif s == 1:
            bolt(b, x, y, 0.21, BLACK, 0)
        elif s == 2:
            hearty(b, x, y, 0.19, BLACK, 0)
        elif s == 3:
            star(b, x, y, 0.20, BLACK, 0)
        elif s == 4:
            b.disc(x, y, 0.19, BLACK, 0); b.disc(x, y, 0.07, c, 0)
        else:
            b.fill([(x - 0.17, y + 0.10), (x + 0.17, y + 0.10), (x, y - 0.20)], BLACK, 0)
    [b.disc(p, h * 0.94, 0.03, BLACK, 0) for p in (0.08, w - 0.08)]


@pic("titles")
def _titles(b, w, h, q=0):
    """The list of songs: paper strips behind glass, a red head, two scribbled lines, a button beside each. 2 x 2."""
    b.fill(R(-1, -1, w + 1, h + 1), "#3a1f4a", 0); r = np.random.default_rng(300 + q)
    for i in range(2):
        for j in range(5):
            x, y = 0.08 + i * w / 2, 0.08 + j * (h - 0.10) / 5; W, H = w / 2 - 0.12, (h - 0.10) / 5 - 0.06; b.fill(quad(x, y, x + W, y + H, r, 0.004), PAPER, 0.018); c = (HOT, "#d8402e", "#2f9ad0")[int(r.integers(0, 3))]; b.fill(R(x + 0.02, y + H * 0.40, x + W - 0.02, y + H * 0.60), c, 0)
            for v in (0.22, 0.78):
                a = x + 0.12; e = x + W - 0.10 - r.uniform(0, 0.22); n = max(4, int((e - a) / 0.05)); b.stroke([(a + (e - a) * t / n, y + H * v + (0.018 if t % 2 else -0.018) * r.uniform(0.5, 1.2)) for t in range(n + 1)], 0.018, "#2c2136", 0)
            b.disc(x + 0.06, y + H * 0.78, 0.025, c, 0)
    frame(b, w, h, 0.05)


@pic("mirror")
def _mirror(b, w, h, q=0):
    """The back of the bar: a mirror with a skyline of bottles in front, 4 x 2."""
    b.fill(R(-1, -1, w + 1, h + 1), "#6a2a5a", 0); b.rays(w / 2, h * 0.1, 9, 0.0, 9, "#8a3a6a", 2, 0.5); [b.disc(x, y, z, c, 0) for x, y, z, c in ((0.7, 1.6, 0.16, "#ffd86a"), (1.9, 1.75, 0.10, "#ffd86a"), (3.2, 1.6, 0.18, "#ffd86a"))]; r = np.random.default_rng(77 + q); hue = ("#ffab2e", "#ff5aa8", "#3fd8ff", "#b8f03a", "#ff6a3a", "#fff0c8", "#a878ff")
    for y0, s in ((1.02, 0.78), (0.10, 0.94)):
        b.fill(R(-1, y0 - 0.09, w + 1, y0), "#d8904a", 0.025); x = 0.14
        while x < w - 0.14:
            z = s * float(r.uniform(0.85, 1.08)); wd = float(r.choice([0.09, 0.11, 0.14])) ; c = hue[int(r.integers(0, 7))]; t = int(r.integers(0, 3)); H = 0.80 * z; P = lambda a: [(x + u * wd, y0 + v * H) for u, v in a]                                                    # noqa: E731,B023
            o = (P([(-1, 0), (1, 0), (1, 0.55), (0.35, 0.72), (0.35, 0.96), (-0.35, 0.96), (-0.35, 0.72), (-1, 0.55)]), smooth(P([(-0.9, 0), (0.9, 0), (1.25, 0.25), (0.4, 0.55), (0.3, 0.95), (-0.3, 0.95), (-0.4, 0.55), (-1.25, 0.25)]), 4), P([(-1, 0), (1, 0), (0.75, 0.70), (0.45, 0.78), (0.45, 0.92), (-0.45, 0.92), (-0.45, 0.78), (-0.75, 0.70)]))[t]
            b.fill(o, c, 0.024); b.fill(P([(-0.7, 0.18), (0.7, 0.18), (0.7, 0.42), (-0.7, 0.42)]), PAPER, 0.012); b.fill(P([(-0.45, 0.93), (0.45, 0.93), (0.45, 1.05), (-0.45, 1.05)]), "#2c2136", 0); b.stroke(P([(-0.66, 0.08), (-0.66, 0.52)]), 0.018, "#ffffff", 0); (bolt if t == 0 else hearty if t == 1 else star)(b, x, y0 + 0.30 * H, wd * 0.42, (HOT, UV, "#2c2136")[t], 0); x += wd * 2.5 + 0.02
    frame(b, w, h, 0.07, "#ffcf6a")


@pic("burst")
def _burst(b, w, h):
    """The face of the loudspeaker: a sun of chrome over gold cloth, 2 x 2 (round card)."""
    b.fill(R(-1, -1, w + 1, h + 1), "#5a1f3a", 0); [b.disc(w / 2, h / 2, w * r, c, 0.02) for r, c in ((0.49, "#e6b02e"), (0.45, "#5a1f3a"), (0.40, "#7a2a4a"), (0.32, "#5a1f3a"), (0.25, "#7a2a4a"))]
    for i in range(12):
        a = 2 * math.pi * i / 12; r1 = 0.44 if i % 2 == 0 else 0.33; b.fill([(w / 2 + w * r * math.cos(a + d), h / 2 + w * r * math.sin(a + d)) for r, d in ((0.12, -0.22), (r1, 0.0), (0.12, 0.22))], ("#fff0c8", "#ffc04a")[i % 2], 0.028)
    b.disc(w / 2, h / 2, w * 0.15, HOT, 0.04); b.disc(w / 2 - 0.08, h / 2 + 0.09, w * 0.045, "#ffd0e6", 0)


@pic("cocktail")
def _cocktail(b, w, h):
    """A glass with an olive that has seen a lot. 2 x 2, for the wall by the bar."""
    f3.rays(b, w, h, "#ffab2e", "#ff8a1e"); P = lambda q: [(1.0 + u, 1.0 + v) for u, v in q]; b.fill(P([(-0.62, 0.52), (0.62, 0.52), (0.05, -0.16), (0.05, -0.62), (0.32, -0.74), (-0.32, -0.74), (-0.05, -0.62), (-0.05, -0.16)]), "#e8fbff", 0.05); b.fill(P([(-0.50, 0.38), (0.50, 0.38), (0.0, -0.18)]), HOT, 0.03); b.stroke(P([(-0.28, 0.20), (0.62, 0.86)]), 0.05, BLACK, 0.1); b.disc(1.02, 1.30, 0.17, "#8fbf2f", 0.04); b.disc(1.06, 1.33, 0.07, PAPER, 0.02); b.disc(1.08, 1.33, 0.032, BLACK, 0); [b.disc(x, y, r, PAPER, 0.02) for x, y, r in ((0.62, 1.70, 0.07), (0.86, 1.80, 0.045), (1.30, 1.72, 0.055))]; frame(b, w, h, 0.06)


@pic("dancers")
def _dancers(b, w, h):
    """Everybody came: a sock, an egg, a dog in a bun and a suitcase, arms up under a mirror ball. 4 x 2."""
    b.fill(R(-1, -1, w + 1, h + 1), "#5a2fd0", 0); b.rays(w / 2, h * 1.05, 16, 0.0, 9, "#7a4dff", 2, 0.5); b.disc(w / 2, h * 0.93, 0.30, "#e8ecff", 0.035); [b.stroke([(w / 2 - 0.3, h * 0.93 + v), (w / 2 + 0.3, h * 0.93 + v)], 0.016, "#8f88b8", 0) for v in (-0.14, 0.0)]; [b.stroke([(w / 2 + u, h * 0.6), (w / 2 + u, h + 1)], 0.016, "#8f88b8", 0) for u in (-0.14, 0.0, 0.14)]
    b.fill(R(-1, -1, w + 1, 0.22), "#2c1f5a", 0); eyes = lambda x, y, s=1.0: [b.disc(x + e * 0.09 * s, y, 0.075 * s, PAPER, 0.02) or b.disc(x + e * 0.09 * s + 0.015, y - 0.01, 0.032 * s, BLACK, 0) for e in (-1, 1)]; grin = lambda x, y, s=1.0: b.fill(smooth([(x - 0.13 * s, y), (x + 0.13 * s, y + 0.02), (x + 0.05 * s, y - 0.12 * s), (x - 0.06 * s, y - 0.11 * s)], 5), BLACK, 0)                                                             # noqa: E731
    arm = lambda p, c: b.limb(p, [0.09, 0.075, 0.06], c, 0.028)                                                                                                                                   # noqa: E731
    arm([(0.42, 0.72), (0.16, 0.96), (0.24, 1.34)], "#ff5a3c"); arm([(0.84, 0.72), (1.06, 1.02), (0.92, 1.42)], "#ff5a3c"); b.fill(smooth([(0.42, 0.16), (0.90, 0.10), (1.02, 0.28), (0.84, 0.44), (0.86, 1.12), (0.40, 1.14), (0.38, 0.44)], 5), "#ff5a3c", 0.035); [b.fill(R(0.40, y, 0.86, y + 0.09), PAPER, 0) for y in (0.86, 1.02)]; eyes(0.63, 0.74); grin(0.62, 0.60)
    arm([(1.24, 0.62), (1.10, 0.92), (1.26, 1.20)], PAPER); arm([(1.76, 0.60), (1.94, 0.84), (1.86, 1.16)], PAPER); b.fill(smooth([(1.10, 0.30), (1.30, 0.16), (1.52, 0.22), (1.80, 0.12), (1.96, 0.36), (1.84, 0.66), (1.62, 0.92), (1.34, 0.86), (1.12, 0.62)], 6), PAPER, 0.035); b.disc(1.52, 0.56, 0.24, "#ffc62a", 0.03); eyes(1.52, 0.60, 0.8); grin(1.52, 0.48, 0.8)
    arm([(2.16, 0.70), (2.02, 1.00), (2.18, 1.36)], "#d8702e"); arm([(2.70, 0.70), (2.86, 1.02), (2.72, 1.40)], "#d8702e"); b.fill(smooth([(2.12, 0.20), (2.76, 0.20), (2.84, 0.62), (2.72, 1.06), (2.16, 1.06), (2.04, 0.62)], 6), "#e8b060", 0.035); b.fill(smooth([(2.28, 0.14), (2.60, 0.14), (2.64, 0.70), (2.58, 1.26), (2.30, 1.26), (2.24, 0.70)], 6), "#d8402e", 0.03); b.stroke([(2.34, 0.24), (2.54, 0.36), (2.34, 0.46), (2.54, 0.56)], 0.05, "#ffd21f", 0); eyes(2.44, 1.02, 0.85); grin(2.44, 0.86, 0.85)
    arm([(3.06, 0.62), (2.96, 0.94), (3.10, 1.22)], "#2c2136"); arm([(3.80, 0.62), (3.92, 0.94), (3.78, 1.24)], "#2c2136"); b.stroke([(3.30, 0.90), (3.30, 1.06), (3.58, 1.06), (3.58, 0.90)], 0.07, BLACK, 0); b.fill(quad(3.02, 0.14, 3.86, 0.92, np.random.default_rng(4), 0.01, 0.06), "#1fa79a", 0.035); [b.fill(R(x, 0.14, x + 0.09, 0.92), "#e6b02e", 0.015) for x in (3.14, 3.66)]; eyes(3.44, 0.66); grin(3.44, 0.50); frame(b, w, h, 0.05)


@pic("g_mirrorball")
def _g_mirrorball(b, w, h):
    """Sprayed: a mirror ball with a grin, 2 x 2."""
    b.disc(1.0, 0.92, 0.70, CYAN, 0); b.stroke([(1.0, 1.6), (1.0, 2.0)], 0.06, CYAN, 0.1); keep = b.clip; b.clip = b.mask(oval(1.0, 0.92, 0.70, 0.70)); [b.stroke([(0.2, y), (1.8, y)], 0.035, "#14081c", 0) for y in (0.50, 0.92 - 0.10, 1.20, 1.44)]; [b.stroke(oval(1.0, 0.92, r, 0.70, 0, 40, 0, 360), 0.035, "#14081c", 0) for r in (0.22, 0.50)]; b.clip = keep
    [b.disc(1.0 + s * 0.24, 1.10, 0.14, PAPER, 0) or b.disc(1.0 + s * 0.24 + 0.03, 1.08, 0.06, "#14081c", 0) for s in (-1, 1)]; b.fill(smooth([(0.56, 0.78), (1.0, 0.70), (1.44, 0.78), (1.22, 0.44), (0.78, 0.44)], 6), "#14081c", 0); [b.fill([(0.68 + 0.16 * i, 0.74), (0.82 + 0.16 * i, 0.73), (0.75 + 0.16 * i, 0.61)], PAPER, 0) for i in range(4)]; [b.stroke([(x, y), (x + u, y + v)], [0.07, 0.02], HOT, 0.1) for x, y, u, v in ((0.22, 1.30, -0.18, 0.12), (0.30, 1.56, -0.12, 0.18), (1.78, 1.30, 0.18, 0.12), (1.70, 1.56, 0.12, 0.18))]


@pic("g_heart")
def _g_heart(b, w, h):
    """A heart somebody nailed to the wall with a drumstick, 1 x 1."""
    hearty(b, 0.5, 0.46, 0.44, HOT, 0); b.stroke([(0.10, 0.20), (0.90, 0.80)], 0.05, PAPER, 0); b.disc(0.92, 0.82, 0.05, PAPER, 0)


# =============================================================================================== six posters, the only words in the house
ALPHA = {"A": "0,0 .5,1 1,0|.2,.4 .8,.4", "B": "0,0 0,1 .7,1 .9,.8 .7,.52 0,.52|.7,.52 1,.28 .75,0 0,0", "C": "1,.8 .7,1 .3,1 0,.7 0,.3 .3,0 .7,0 1,.2", "D": "0,0 0,1 .6,1 1,.7 1,.3 .6,0 0,0", "E": "1,1 0,1 0,0 1,0|0,.52 .75,.52", "F": "1,1 0,1 0,0|0,.52 .75,.52", "G": "1,.8 .7,1 .3,1 0,.7 0,.3 .3,0 .7,0 1,.2 1,.48 .6,.48", "H": "0,0 0,1|1,0 1,1|0,.5 1,.5", "I": ".5,0 .5,1", "J": ".1,.2 .35,0 .65,0 .85,.25 .85,1", "K": "0,0 0,1|1,1 0,.45|.35,.62 1,0", "L": "0,1 0,0 .9,0", "M": "0,0 .08,1 .5,.35 .92,1 1,0",
         "N": "0,0 0,1 1,0 1,1", "O": ".3,0 0,.3 0,.7 .3,1 .7,1 1,.7 1,.3 .7,0 .3,0", "P": "0,0 0,1 .7,1 1,.8 1,.62 .7,.42 0,.42", "R": "0,0 0,1 .7,1 1,.8 1,.62 .7,.45 0,.45|.45,.45 1,0", "S": "1,.82 .7,1 .3,1 0,.78 .15,.56 .85,.44 1,.22 .7,0 .3,0 0,.18", "T": "0,1 1,1|.5,1 .5,0", "U": "0,1 0,.25 .3,0 .7,0 1,.25 1,1", "V": "0,1 .5,0 1,1", "Y": "0,1 .5,.5 1,1|.5,.5 .5,0", " ": ""}


def word(b, x, y, H, text, c, back=BLACK, fat=0.24, wide=0.62, lean=0.0, wob=0.02, seed=1):
    """Letters of thick strokes, our own, a little drunk. x, y: middle of the line's bottom."""
    r = np.random.default_rng(seed); W = [H * (0.36 if c_ == " " else 0.22 if c_ == "I" else wide) for c_ in text]; gap = H * (fat + 0.08); total = sum(W) + gap * (len(text) - 1); u = x - total / 2; lines = []
    for c_, w in zip(text, W):
        dy, a = r.uniform(-wob, wob) * H * 2, r.uniform(-wob, wob) * 2.2
        for s in ALPHA[c_].split("|"):
            if s:
                p = np.array([[float(v) for v in q.split(",")] for q in s.split()]) * [w, H]; p = (p - [w / 2, H / 2]) @ np.array([[math.cos(a), math.sin(a)], [-math.sin(a), math.cos(a)]]) + [w / 2, H / 2]; p[:, 0] += p[:, 1] * lean; lines.append(p + [u, y + dy])
        u += w + gap
    for k, col, d in ((fat * 1.95, back, (0.05, -0.05)), (fat * 1.75, back, (0, 0)), (fat, c, (0, 0))):
        for p in lines:
            b.stroke([(v[0] + d[0] * H, v[1] + d[1] * H) for v in p], k * H, col, 0)


def width(text, H, fat=0.24, wide=0.62):
    return sum(H * (0.36 if c == " " else 0.22 if c == "I" else wide) for c in text) + H * (fat + 0.08) * (len(text) - 1)


def fit(text, room, most):
    H = most
    while width(text, H) > room and H > 0.05:
        H *= 0.96
    return H


POSTERS = (("KITCHEN", "PUNKS", "#ff8a1e", "#ffab2e", PAPER, HOT), ("BAD", "LUGGAGE", "#1fa79a", "#2fc0b0", PAPER, "#ffd21f"), ("COLD", "CUTS", "#3f8af0", "#5aa4ff", PAPER, "#aef2ff"), ("OFFICE", "PARTY", "#5a5a78", "#6e6e90", PAPER, ACID), ("LOST", "TOYS", "#b03fd0", "#c85ae4", "#ffd21f", PAPER), ("HEAVY", "ROTATION", "#c81f3a", "#e0304a", "#ffd21f", PAPER))


@pic("bill6")
def bill6(b, w, h, q=0):
    """Tonight's band. 4 x 6 (w x h), one motif, two words."""
    u, v, c, d, e, f = POSTERS[q]; b.fill(R(-1, -1, w + 1, h + 1), c, 0); b.rays(w / 2, h * 0.52, 12, 0.0, 12, d, 2, 0.5); b.dots(lambda x, y: np.clip(0.55 - y / h * 1.3, 0, 0.5), "#%02x%02x%02x" % tuple(int(int(c[i:i + 2], 16) * 0.66) for i in (1, 3, 5)), 0.10); x, y = w / 2, h * 0.50; L = 0.07; P = lambda z, s=1.0: [(x + p * s, y + o * s) for p, o in z]                                                                                    # noqa: E731
    if q == 0:                                                               # a pan with a mohawk of flames and a safety pin
        b.fill(smooth(P([(-1.0, 0.5), (-1.05, 1.0), (-0.75, 0.85), (-0.60, 1.55), (-0.25, 1.0), (0.0, 1.8), (0.25, 1.0), (0.60, 1.5), (0.75, 0.85), (1.05, 1.0), (1.0, 0.5)]), 5), "#ff3a1e", L); b.disc(x, y - 0.05, 1.20, "#2c2136", L, ry=0.95); b.disc(x, y - 0.02, 0.98, "#4a3f5a", 0, ry=0.76); b.limb(P([(1.1, -0.3), (1.6, -0.75), (1.75, -1.1)]), [0.26, 0.24, 0.24], "#8a4a2a", L)
    elif q == 1:                                                             # a suitcase that eats a sock
        b.stroke(P([(-0.45, 0.95), (-0.40, 1.35), (0.40, 1.35), (0.45, 0.95)]), 0.20, BLACK, 0); b.fill(quad(x - 1.45, y - 0.95, x + 1.45, y + 1.0, np.random.default_rng(5), 0.03, 0.12), "#b8492a", L); [b.fill(R(x + s - 0.13, y - 0.95, x + s + 0.13, y + 1.0), "#ffd21f", L * 0.6) for s in (-1.05, 1.05)]
    elif q == 2:                                                             # an ice cube with a cleaver in its head
        y -= 0.42
        b.fill(P([(-1.1, -0.85), (0.75, -0.95), (0.85, 0.75), (-1.05, 0.85)]), "#c8f4ff", L); b.fill(P([(0.75, -0.95), (1.25, -0.55), (1.30, 1.05), (0.85, 0.75)]), "#7ac8f0", L); b.fill(P([(-1.05, 0.85), (0.85, 0.75), (1.30, 1.05), (-0.55, 1.15)]), "#f0fdff", L); b.limb(P([(0.55, 1.42), (1.45, 1.72)]), [0.24, 0.24], "#8a4a2a", L); b.fill(P([(-0.62, 1.02), (0.42, 0.72), (0.70, 1.62), (-0.36, 1.86)]), "#e8ecff", L); b.disc(x - 0.10, y + 1.62, 0.09, BLACK, 0); b.stroke(P([(-0.50, 1.10), (0.36, 0.86)]), 0.05, "#9aa4d0", 0)
    elif q == 3:                                                             # a tie, a cup, a very bad smile
        b.fill(smooth(P([(-1.2, -1.2), (-1.0, -0.35), (0.0, -0.1), (1.0, -0.35), (1.2, -1.2)]), 5), "#2c2136", L); b.fill(P([(-0.28, -0.12), (0.28, -0.12), (0.12, -0.42), (0.26, -1.1), (0.0, -1.3), (-0.26, -1.1), (-0.12, -0.42)]), ACID, L * 0.8); b.fill(smooth(P([(-0.82, 0.0), (-0.88, 0.9), (-0.5, 1.45), (0.5, 1.45), (0.88, 0.9), (0.82, 0.0), (0.4, -0.25), (-0.4, -0.25)]), 5), "#f0b890", L); b.fill(P([(-0.95, 1.05), (0.95, 1.05), (0.70, 1.75), (0.0, 2.15), (-0.70, 1.75)]), HOT, L); [b.disc(x + s, y + z, 0.10, "#ffd21f", 0) for s, z in ((-0.45, 1.3), (0.0, 1.5), (0.45, 1.3))]
    elif q == 4:                                                             # a bear with a button
        [b.disc(x + s * 0.80, y + 0.95, 0.40, "#d8904a", L) for s in (-1, 1)]; b.disc(x, y + 0.05, 1.15, "#d8904a", L, ry=1.05); b.disc(x, y - 0.38, 0.52, "#f0c88a", L * 0.8, ry=0.40); b.fill(smooth(P([(-0.16, -0.12), (0.16, -0.12), (0.0, -0.30)]), 4), BLACK, 0)
    else:                                                                    # a record that got heavy
        rec(b, x, y + 0.1, 1.35, "#ffd21f", L); [b.stroke(P([(s * 1.45, 0.7), (s * 1.75, 0.95)]), 0.10, BLACK, 0.1) for s in (-1, 1)]
    if q in (0, 1, 2, 3, 4):                                                 # they all look at you
        ey, es, gy = ((0.12, 0.27, -0.42), (0.38, 0.27, -0.30), (0.22, 0.27, -0.35), (0.62, 0.22, 0.12), (0.36, 0.20, -0.52))[q]
        for s in (-1, 1):
            if q == 4 and s > 0:
                b.disc(x + 0.42, y + ey, 0.22, "#3fd8ff", L * 0.7); [b.disc(x + 0.42 + i, y + ey + j, 0.045, BLACK, 0) for i in (-0.07, 0.07) for j in (-0.07, 0.07)]; continue
            b.disc(x + s * 0.40, y + ey, es, PAPER, L * 0.7); b.disc(x + s * 0.40 + 0.05, y + ey - 0.03, es * 0.42, BLACK, 0); b.stroke(P([(s * 0.12, ey + es * 0.85), (s * 0.72, ey + es * 1.35)]), 0.10, BLACK, 0)
        m = 0.62 if q != 4 else 0.24; b.fill(smooth(P([(-m, gy + 0.10), (0, gy), (m, gy + 0.10), (m * 0.65, gy - 0.34), (-m * 0.65, gy - 0.34)]), 6), BLACK, 0)
        if q != 4:
            n = 6; [b.fill(P([(-m * 0.8 + 1.6 * m * i / n, gy + 0.035), (-m * 0.8 + 1.6 * m * (i + 0.86) / n, gy + 0.035), (-m * 0.8 + 1.6 * m * (i + 0.43) / n, gy - 0.16)]), PAPER, 0) for i in range(n)]
    else:
        [b.disc(x + s * 0.30, y + 0.28, 0.17, PAPER, L * 0.6) or b.disc(x + s * 0.30 + 0.03, y + 0.26, 0.07, BLACK, 0) for s in (-1, 1)]; b.fill(smooth(P([(-0.30, -0.04), (0.30, -0.04), (0.18, -0.24), (-0.18, -0.24)]), 5), BLACK, 0)
    H = fit(u, w - 0.8, 0.92); word(b, w / 2, h - 0.42 - H, H, u, e, seed=q + 3); H2 = fit(v, w - 0.8, 0.92); word(b, w / 2, 0.42, H2, v, f, seed=q + 9); frame(b, w, h, 0.10)


# =============================================================================================== sheets
PROPS = {"mirror": (0, 0, 4, 2), "dancers": (4, 0, 4, 2), "coin:0": (0, 2, 2, 2), "coin:1": (2, 2, 2, 2), "titles:0": (4, 2, 2, 2), "titles:1": (6, 2, 2, 2), "burst": (0, 4, 2, 2), "cocktail": (2, 4, 2, 2), "label:0": (4, 4, 2, 2), "keys:0": (0, 6, 4, 1), "keys:1": (0, 7, 4, 1), "tourcase:0": (6, 4, 2, 1), "tourcase:1": (6, 5, 2, 1), "poster_records": (4, 6, 2, 2), "poster_micdrop": (6, 6, 2, 2)}
DECALS = {"g_shout": (0, 0, 2, 2), "g_mirrorball": (2, 0, 2, 2), "g_crown": (4, 0, 2, 2), "g_guitar": (6, 0, 1, 2), "g_bolt": (7, 0, 1, 2), **{"sticker:%d" % i: (i % 8, 2 + i // 8, 1, 1) for i in range(12)}, "g_heart": (4, 3, 1, 1), "g_note": (5, 3, 1, 1), "g_hand": (6, 3, 1, 1), "splat:0": (7, 3, 1, 1), "g_eyes": (0, 4, 2, 1), "g_arrow": (2, 4, 2, 1), "g_wave": (4, 4, 2, 1), "c_scuff": (6, 4, 2, 1), "c_crack:0": (0, 5, 2, 2), "c_crack:1": (0, 7, 1, 1), "drips:0": (2, 5, 2, 2), "shards": (4, 5, 2, 2), "c_oil": (6, 5, 1, 1), "splat:3": (7, 5, 1, 1), "c_burn": (6, 6, 2, 2)}


def materials(k, surfaces):
    """surfaces: names from here, from floor 3 or from the kit. Two picture sheets: props (lit, 2048), decal (cutouts, 1024)."""
    me = sys.modules[__name__]; base = rev(ink, pp.st); all_ = dict(pp.SURFACES, **f3.SURFACES, **SURFACES); out = pp.out
    for n in surfaces:
        f, m, px = all_[n]; tg.GENERATORS["pit_" + n] = lambda size=px, seed=0, f=f, **_: out(f(size).array(0.0)); k.material(n, "pit_" + n, m, px, dict(rev=rev(f, Tile, quad) + base), **(dict(unshaded=True) if n == "tubes" else dict(name="concrete_chess") if n == "chess" else {}))   # the floor is stone: its own collider, or the gallery would hide it from the foes
    tg.GENERATORS["pit_skin"] = lambda size=1024, seed=0, **_: out(k.frames.skin.paint()); k.material("trim", "pit_skin", 1.0, 1024, dict(rev=base)); k.material("cloth", "pit_skin", 1.0, 1024, dict(rev=base), cull="off", transparency="cutout", alpha_cutoff=0.5)
    src = rev(ink, pics) + rev(pp) + rev(f3) + rev(*[f for n, f in inspect.getmembers(me, inspect.isfunction) if f.__module__ == __name__ and n not in ("materials", "bill6", "word", "fit", "width")]); k.cells_ = {}
    for key, lay, px, kw in (("props", PROPS, 2048, {}), ("decal", DECALS, 1024, dict(transparency="cutout", alpha_cutoff=0.5))):
        q = "pit4_" + key; f = pics.cutouts if key == "decal" else pics.sheet; tg.GENERATORS[q] = lambda size=px, seed=0, f=f, lay=lay, **_: out(*f(lay, size)); k.material(key, q, 1.0, px, dict(rev=src, layout={a: list(c) for a, c in lay.items()}), **kw); c = pics.cells(lay, px)
        if key == "decal":
            k.decals = c
        else:
            k.cells_.update(c); k.sheet_of.update({n: key for n in c})
    k.material("glow", None, unshaded=True, cull="off", transparency="cutout", alpha_cutoff=0.5); k.material("beam", None, unshaded=True, cull="off", transparency="blend"); k.material("dark", None, unshaded=True, tint=(0.05, 0.035, 0.07, 1)); k.unlit |= {"tubes", "dark"}


if __name__ == "__main__":
    from PIL import Image
    d = sys.argv[1]; only = sys.argv[2:]
    for n, (f, m, px) in SURFACES.items():
        if not only or n in only:
            a = (np.clip(f(px).array(0.0), 0, 1) * 255).astype(np.uint8); Image.fromarray(np.tile(a, (2, 2, 1)) if px < 1024 else a).save("%s/s_%s.png" % (d, n))
    for n, lay, px in (("props", PROPS, 2048), ("decal", DECALS, 1024)):
        if not only or n in only:
            q = pics.cutouts(lay, px) if n == "decal" else pics.sheet(lay, px); a = q[0] if n != "decal" else q[0] * q[1][..., None] + 0.55 * (1 - q[1][..., None]); Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).save("%s/p_%s.png" % (d, n))
    if not only or "bill6" in only:
        lay = {"bill6:%d" % i: (i * 4 % 12, i // 3 * 6, 4, 6) for i in range(6)}; print("posters: see props/party.py")
