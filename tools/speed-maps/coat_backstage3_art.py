#!/usr/bin/env python3
"""BACKSTAGE, behind the stage: INSIDE THE ANIMAL. One page of prints (2048 x 2048), drawn with the brushes of coat_ink.py, in meters, as you stand in front.

  west corridor  the gullet: lime rings, and the hall's tongue on the floor (follow the tongue: it comes out of the hall)
  dressing rooms seven stars and their mirrors, which stare back (the vampire's is empty); racks of costumes with somebody in them
  passage        the tonsils warm up their voices
  workshop       the guts, orange; on the big flats the animal's spare parts: ear, nose, foot, mouth
  trap room      the stomach: acid up to here, and what the last band left in it
  fly tower      ribs and a spine sixty meters high; the heart listens to music
  everywhere     dinner walks to the mouth by itself: the black ribbon on the wall shows the way to the hall. Road cases bite.

No letters, no numbers.   python3 coat_backstage3_art.py <file.jpg>"""
import functools
import math
import sys

import numpy as np
from PIL import Image

from coat_ink import Ink, Sheet, jag, oval, smooth

INK, BONE = "#120a1c", "#fff0cc"; LIME, MOSS, FERN, NIGHT = "#b9e23c", "#5f9e2e", "#2c5c2a", "#1d3420"; PINK, HOT, WINE = "#ff79ae", "#e02c70", "#7c1440"
ORANGE, RUST, AMBER, COCOA = "#ff932e", "#c04a1a", "#ffc940", "#5c2414"; TEAL, SEA, MINT = "#2bb39c", "#0f5f5c", "#a8f0d4"; VIOLET, PLUM, LILAC = "#6b4be4", "#2d1b62", "#c9b4ff"; RED, MAROON, ACID, SKY, GOLD = "#e63c30", "#5e1022", "#cdf53a", "#4ab8f4", "#e8a62c"


def turns(b, fn):
    """Draws three times so that what leaves on one side comes in on the other."""
    for dx in (-b.w, 0.0, b.w):
        fn(dx)


def shine(b, pts, w=0.07, c="#ffffff"):
    b.stroke(pts, [w, w * 0.4], c, 0.2)


def grin(b, x, y, w, h, n=6, gum=HOT, back=INK, tooth=BONE, gold=None, line=0.05, drop=0.0):
    """An open mouth: (x, y) the middle of its upper lip, corners up."""
    u = np.linspace(-1, 1, 21); up = np.stack([x + w / 2 * u, y + h * 0.22 * u ** 2], 1); lo = np.stack([x + w / 2 * u[::-1], y + h * 0.22 * u[::-1] ** 2 - h * (1 - u[::-1] ** 2) ** 0.6 - drop], 1); m = np.concatenate([up, lo]); b.fill(m, back, line); keep = b.clip; b.clip = b.mask(m)
    b.disc(x, y - h * 1.05, w * 0.27, gum, 0, ry=h * 0.42)
    for i in range(n):
        a, c = np.interp([(i + 0.04) / n * 2 - 1, (i + 0.96) / n * 2 - 1], u, up[:, 1]); p, q = x + w / 2 * ((i + 0.04) / n * 2 - 1), x + w / 2 * ((i + 0.96) / n * 2 - 1); b.fill([(p, a + 0.02), (q, c + 0.02), ((p + q) / 2 + 0.02, (a + c) / 2 - h * (0.42 if i % 2 else 0.30))], gold if gold and i == n - 2 else tooth, line * 0.6)
    b.clip = keep; b.stroke(np.concatenate([m, m[:1]]), line)


def star(b, x, y, r, c, line=0.04, n=5, turn=90, q=0.45):
    a = np.radians(turn) + np.arange(2 * n) * math.pi / n; k = np.where(np.arange(2 * n) % 2, r * q, r); b.fill(np.stack([x + k * np.cos(a), y + k * np.sin(a)], 1), c, line)


# ================================================================================================= walls
def fold(b):
    """The gullet: rings all the way down, wet below."""
    n = 4; W = b.w / n; y = np.linspace(-0.3, b.h + 0.3, 60)

    def one(dx):
        for k in range(n):
            x = dx + (k + 0.5) * W; f = lambda s, k=k: 0.10 * np.sin(y * 1.1 + 2.1 * k + s) + 0.05 * np.sin(y * 2.7 + k)                                       # noqa: E731
            L, R = x - W * 0.44 + f(0), x + W * 0.44 + f(1.2); q = np.concatenate([np.stack([L, y], 1), np.stack([R, y], 1)[::-1]]); b.fill(q, LIME if k % 2 else "#9ccc34", 0.11, INK, shade=(MOSS, 0, 0.62, 0.17))
            b.stroke(np.stack([L + 0.24, y], 1)[4:-4], 0.07, "#e8ff9c", 0.5)
    b.fill([(-1, -1), (b.w + 1, -1), (b.w + 1, b.h + 1), (-1, b.h + 1)], FERN, 0); turns(b, one); b.dots(lambda X, Y: np.clip(1.05 - Y / 3.2, 0, 1), FERN, 0.17); b.dots(lambda X, Y: np.clip((Y - b.h + 1.6) / 1.6, 0, 1) * 0.7, MOSS, 0.17)


def guts(b):
    """The workshop hangs its cables somewhere else: these are the guts."""
    rows = 8; H = b.h / rows
    for j in range(rows):
        y0 = (rows - 1 - j + 0.5) * H; c, d = ((ORANGE, RUST), ("#ffae4a", "#d2601e"))[j % 2]; ph = j * 1.9; x = np.linspace(-1.2, b.w + 1.2, 130); w = 2 * math.pi / b.w; mid = y0 + 0.20 * np.sin(2 * w * x + ph) + 0.09 * np.sin(3 * w * x + 2 * ph); r = H * 0.56 + 0.05 * np.sin(5 * w * x + ph)
        b.fill(np.concatenate([np.stack([x, mid + r], 1), np.stack([x, mid - r], 1)[::-1]]), c, 0.11, INK, shade=(d, -90, 0.55, 0.16)); b.stroke(np.stack([x, mid + r * 0.52], 1), 0.07, "#ffe2a0", 0.6)
        for k in range(-1, 9):                                               # creases
            cx = (k + 0.5 * (j % 2) + 0.2) * b.w / 8 * 1.0; i = int(np.argmin(abs(x - cx))); b.stroke(smooth([(cx, mid[i] + r[i] * 0.98), (cx + 0.16, mid[i] + r[i] * 0.45), (cx + 0.10, mid[i] - r[i] * (0.1 if k % 2 else 0.5))], 6, False), [0.09, 0.03], INK)
    b.dots(lambda X, Y: np.clip(1.0 - Y / 3.0, 0, 1), COCOA, 0.17)


def gum(b):
    """Along the ceiling: a gum with milk teeth."""
    b.fill([(-1, 0.45), (b.w + 1, 0.45), (b.w + 1, 2), (-1, 2)], HOT, 0); b.dots(lambda X, Y: np.clip((Y - 0.45) / 0.55, 0, 1) * 0.9, WINE, 0.13); n = 9

    def one(dx):
        for i in range(n):
            x = dx + (i + 0.5) * b.w / n; w = b.w / n * 0.45; h = (0.05, 0.16, 0.08)[i % 3]; b.fill(smooth([(x - w, 0.60), (x - w * 0.95, 0.24), (x - w * 0.3, h), (x + w * 0.4, h + 0.03), (x + w * 0.96, 0.25), (x + w, 0.60), (x, 0.74)], 7), GOLD if i == 4 else BONE, 0.05)
    turns(b, one)


def _legs(b, x, y, k, shoe, s=0.0):
    """Two running legs under a body whose belly is at (x, y)."""
    for a, q in ((-1, 0.55), (1, 0.75)):
        p = [(x + a * 0.13 * k, y), (x + a * (0.24 + 0.1 * (a > 0)) * k, y - 0.17 * k), (x + (a * 0.36 - (0.12 if a < 0 else -0.05)) * k, y - (0.24 if a < 0 else 0.33) * k)]; b.stroke(p, 0.055 * k, BONE, 0); fx, fy = p[-1]; b.fill([(fx - 0.08 * k, fy + 0.05 * k), (fx + 0.07 * k, fy + 0.06 * k), (fx + 0.22 * k, fy - 0.03 * k), (fx + 0.21 * k, fy - 0.09 * k), (fx - 0.09 * k, fy - 0.08 * k)], shoe, 0.03)


def _face(b, x, y, k, look=(0.8, 0.0)):
    for q in (-0.085, 0.085):
        b.eye(x + q * k, y, 0.075 * k, INK, look, 0.0, "#ffffff", line=0.018 * k)
    b.fill(np.concatenate([oval(x + 0.03 * k, y - 0.13 * k, 0.10 * k, 0.07 * k, a0=180, a1=360, n=12)]), WINE, 0.02 * k)


def _ribbon(b, who):
    b.fill([(-1, -1), (b.w + 1, -1), (b.w + 1, 3), (-1, 3)], INK, 0)
    for y in (0.07, b.h - 0.07):
        b.stroke([(-0.2, y), (b.w + 0.2, y)], 0.05, AMBER, 0.3)
    for i, f in enumerate(who):
        f(b, (i + 0.5) * b.w / len(who), 0.62 + 0.05 * (i % 2)); q = (i + 0.02) * b.w / len(who); b.fill([(q - 0.10, 0.98), (q + 0.14, 0.80), (q - 0.10, 0.62), (q - 0.02, 0.80)], PINK, 0)


def _dog(b, x, y):
    _legs(b, x, y, 1.0, SKY); b.fill(smooth([(x - 0.52, y + 0.20), (x - 0.40, y - 0.04), (x + 0.36, y - 0.02), (x + 0.50, y + 0.22), (x + 0.36, y + 0.46), (x - 0.38, y + 0.44)], 7), AMBER, 0.045, shade=(ORANGE, -90, 0.5, 0.07)); b.limb([(x - 0.56, y + 0.30), (x, y + 0.25), (x + 0.58, y + 0.34)], [0.24, 0.26, 0.24], RED, 0.045); b.stroke(smooth([(x - 0.50, y + 0.32), (x - 0.34, y + 0.38), (x - 0.18, y + 0.26), (x - 0.02, y + 0.36)], 6, False), 0.05, AMBER, 0); _face(b, x + 0.30, y + 0.40, 1.0)


def _burger(b, x, y):
    _legs(b, x, y, 1.0, PINK); b.fill(smooth([(x - 0.44, y), (x + 0.44, y), (x + 0.46, y + 0.14), (x - 0.46, y + 0.14)], 5), ORANGE, 0.045); b.fill([(x - 0.50, y + 0.13), (x + 0.50, y + 0.13), (x + 0.48, y + 0.25), (x - 0.48, y + 0.25)], "#7a3420", 0.04); b.fill([(x - 0.52, y + 0.33)] + [(x - 0.52 + 0.13 * k, y + (0.20 if k % 2 else 0.29)) for k in range(9)] + [(x + 0.52, y + 0.33)], LIME, 0.035)
    b.fill(np.concatenate([oval(x, y + 0.33, 0.50, 0.44, a0=0, a1=180, n=20)]), ORANGE, 0.045, shade=(RUST, -20, 0.4, 0.07)); _face(b, x + 0.16, y + 0.55, 1.05)
    for k in range(5):
        b.disc(x - 0.32 + 0.09 * k, y + 0.50 + 0.10 * (k % 3), 0.022, BONE, 0)


def _leg(b, x, y):
    _legs(b, x, y, 1.0, LIME); b.limb([(x - 0.05, y + 0.45), (x - 0.12, y + 0.80)], [0.10, 0.08], BONE, 0.04); b.disc(x - 0.17, y + 0.85, 0.07, BONE, 0.035); b.disc(x - 0.07, y + 0.88, 0.07, BONE, 0.035); b.fill(smooth([(x - 0.34, y + 0.12), (x, y - 0.06), (x + 0.36, y + 0.12), (x + 0.26, y + 0.42), (x + 0.02, y + 0.62), (x - 0.20, y + 0.46)], 8), "#d8742a", 0.045, shade=("#94401a", -60, 0.5, 0.07)); _face(b, x + 0.08, y + 0.28, 1.05)


def _cone(b, x, y):
    _legs(b, x, y, 1.0, HOT); b.fill([(x - 0.05, y - 0.05), (x + 0.07, y - 0.05), (x + 0.27, y + 0.42), (x - 0.25, y + 0.42)], AMBER, 0.045); [b.stroke([(x - 0.2 + 0.13 * k, y + 0.40), (x + 0.0 + 0.05 * k, y)], 0.022, RUST, 0) for k in range(3)]
    b.fill(smooth([(x - 0.34, y + 0.42), (x - 0.30, y + 0.72), (x, y + 0.92), (x + 0.32, y + 0.72), (x + 0.35, y + 0.42), (x + 0.18, y + 0.34), (x + 0.05, y + 0.43), (x - 0.14, y + 0.30)], 7), PINK, 0.045, shade=(HOT, -50, 0.45, 0.07)); b.disc(x + 0.02, y + 0.94, 0.08, RED, 0.035); _face(b, x + 0.07, y + 0.64, 1.0)


def _cake(b, x, y):
    _legs(b, x, y, 1.0, VIOLET); b.fill([(x - 0.44, y), (x + 0.40, y), (x + 0.40, y + 0.48), (x - 0.44, y + 0.48)], BONE, 0.045); b.fill([(x - 0.44, y + 0.18), (x + 0.40, y + 0.18), (x + 0.40, y + 0.27), (x - 0.44, y + 0.27)], HOT, 0); b.fill([(x - 0.46, y + 0.62), (x + 0.42, y + 0.62)] + [(x + 0.42 - 0.11 * k, y + (0.36 if k % 2 else 0.47)) for k in range(9)], SKY, 0.045); b.fill([(x - 0.05, y + 0.62), (x + 0.05, y + 0.62), (x + 0.05, y + 0.82), (x - 0.05, y + 0.82)], AMBER, 0.03); b.fill(smooth([(x, y + 0.80), (x + 0.06, y + 0.88), (x, y + 0.99), (x - 0.05, y + 0.88)], 5), ORANGE, 0.025); _face(b, x + 0.16, y + 0.34, 1.05)


def _fish(b, x, y):
    _legs(b, x, y, 1.0, AMBER); b.fill([(x - 0.42, y + 0.24), (x - 0.66, y + 0.50), (x - 0.62, y + 0.02)], TEAL, 0.045); b.fill(smooth([(x - 0.46, y + 0.24), (x - 0.1, y + 0.54), (x + 0.34, y + 0.46), (x + 0.52, y + 0.22), (x + 0.3, y + 0.0), (x - 0.1, y - 0.04)], 8), TEAL, 0.045, shade=(SEA, -90, 0.5, 0.07)); [b.stroke(oval(x - 0.22 + 0.15 * k, y + 0.24, 0.08, 0.13, a0=-80, a1=80), 0.025, INK, 0) for k in range(2)]; _face(b, x + 0.28, y + 0.30, 1.05)


def _popcorn(b, x, y):
    _legs(b, x, y, 1.0, RED); b.fill([(x - 0.26, y - 0.02), (x + 0.26, y - 0.02), (x + 0.36, y + 0.50), (x - 0.36, y + 0.50)], BONE, 0.045); [b.fill([(x + a * 0.26, y), (x + (a + 0.36) * 0.26, y), (x + (a + 0.36) * 0.36, y + 0.48), (x + a * 0.36, y + 0.48)], RED, 0) for a in (-0.95, -0.2, 0.55)]
    for k, (a, c) in enumerate(((-0.28, 0.56), (-0.08, 0.60), (0.14, 0.58), (0.30, 0.54), (-0.18, 0.74), (0.04, 0.78), (0.22, 0.72), (0.02, 0.93))):
        b.disc(x + a, y + c, 0.115, AMBER if k % 3 == 0 else "#ffffff", 0.035)
    _face(b, x + 0.06, y + 0.32, 1.05)


def _carrot(b, x, y):
    _legs(b, x, y, 1.0, SKY); [b.fill(smooth([(x + 0.02, y + 0.62), (x + a, y + 0.98), (x + a * 0.4 + 0.08, y + 0.72)], 6), LIME, 0.035) for a in (-0.25, 0.05, 0.32)]; b.fill(smooth([(x - 0.06, y - 0.08), (x + 0.08, y - 0.06), (x + 0.26, y + 0.40), (x + 0.20, y + 0.64), (x - 0.14, y + 0.66), (x - 0.24, y + 0.42)], 8), ORANGE, 0.045, shade=(RUST, 0, 0.45, 0.07)); _face(b, x + 0.05, y + 0.46, 1.0)


def _donut(b, x, y):
    _legs(b, x, y, 1.0, LIME); b.disc(x, y + 0.40, 0.42, AMBER, 0.045); b.fill(smooth([(x + (0.37 + 0.03 * math.cos(5 * a)) * math.cos(a), y + 0.42 + (0.36 + 0.03 * math.cos(5 * a)) * math.sin(a)) for a in np.arange(12) * math.pi / 6], 5), PINK, 0.035); b.disc(x, y + 0.40, 0.12, INK, 0.035)
    for k in range(9):
        a = 2 * math.pi * k / 9; b.stroke([(x + 0.26 * math.cos(a), y + 0.41 + 0.26 * math.sin(a)), (x + 0.31 * math.cos(a + 0.25), y + 0.41 + 0.31 * math.sin(a + 0.25))], 0.035, (SKY, BONE, ACID)[k % 3], 0)
    _face(b, x + 0.10, y + 0.63, 0.95)


def ribbon_a(b):
    _ribbon(b, (_dog, _burger, _leg, _cone, _fish))


def ribbon_b(b):
    _ribbon(b, (_popcorn, _cake, _carrot, _donut))


def choir(b):
    """The tonsils warm up. The small one is always too high."""
    b.fill([(-1, -1), (b.w + 1, -1), (b.w + 1, b.h + 1), (-1, b.h + 1)], "#8cc030", 0); b.dots(lambda X, Y: np.clip(1 - Y / 2.6, 0, 1), FERN, 0.16)

    def one(dx):
        for x, L, w, c, m in ((1.05, 3.0, 0.78, PINK, 0.34), (3.15, 3.9, 0.98, "#ff5f92", 0.52), (5.35, 2.7, 0.70, "#ffa0c4", 0.26)):
            x += dx; y = b.h - L; g = smooth([(x - w * 0.35, b.h + 0.6), (x - w * 0.42, y + 1.7), (x - w, y + 0.75), (x - w * 0.75, y + 0.05), (x, y - 0.18), (x + w * 0.75, y + 0.05), (x + w, y + 0.75), (x + w * 0.42, y + 1.7), (x + w * 0.35, b.h + 0.6)], 8)
            for r in (0.35, 0.65):
                b.stroke(oval(x, y + 0.35, w + r, a0=205, a1=335), 0.07, "#d8f58a", 0.3)
            b.fill(g, c, 0.10, INK, shade=(HOT, -20, 0.42, 0.14)); b.disc(x, y + 0.35, m, INK, 0.07, ry=m * 1.15); b.disc(x, y + 0.35 - m * 0.55, m * 0.6, RED, 0, ry=m * 0.45); b.teeth([(x - m * 0.7, y + 0.35 + m * 0.82), (x + m * 0.7, y + 0.35 + m * 0.82)], 3, m * 0.35, BONE, -1, 0.03)
            for s in (-1, 1):
                b.stroke(oval(x + s * w * 0.42, y + 1.02, w * 0.20, a0=20, a1=160), 0.075, INK, 0.1); b.stroke([(x + s * w * 0.18, y + 1.42), (x + s * w * 0.62, y + 1.52 + 0.1 * (s > 0))], 0.08, INK, 0.2)
    turns(b, one)


def stomach(b):
    """The folds of a stomach that has seen a lot."""
    b.fill([(-1, -1), (b.w + 1, -1), (b.w + 1, b.h + 1), (-1, b.h + 1)], MAROON, 0); x = np.linspace(-0.5, b.w + 0.5, 90); w = 2 * math.pi / b.w; n = 9; H = b.h / n
    for j in range(n):
        y = (n - j - 0.5) * H + 0.17 * np.sin(2 * w * x + 1.7 * j) + 0.10 * np.sin(3 * w * x + 2.9 * j); r = H * (0.36 + 0.07 * np.sin(4 * w * x + j)); b.fill(np.concatenate([np.stack([x, y + r], 1), np.stack([x, y - r], 1)[::-1]]), (RED, "#c62c34")[j % 2], 0.09, INK, shade=("#8c1828", -90, 0.6, 0.15)); b.stroke(np.stack([x, y + r * 0.42], 1), 0.06, "#ff8a70", 0.7)


def acid(b):
    """High tide in the stomach. The last band played well, but it did not agree with the house."""
    stomach(b); x = np.linspace(-0.4, b.w + 0.4, 100); w = 2 * math.pi / b.w; y = 1.22 + 0.10 * np.sin(4 * w * x) + 0.05 * np.sin(7 * w * x + 1)
    # hat, guitar, trumpet and shoe, half under
    b.fill(smooth([(0.45, 1.45), (0.62, 2.12), (1.05, 2.30), (1.48, 2.12), (1.62, 1.45)], 8), INK, 0.06, shade=(PLUM, 180, 0.5, 0.08)); b.fill(smooth([(0.10, 1.42), (1.0, 1.22), (2.0, 1.45), (1.9, 1.62), (1.0, 1.44), (0.2, 1.60)], 7), INK, 0.05); b.stroke([(0.52, 1.66), (1.05, 1.56), (1.58, 1.68)], 0.13, HOT, 0.1); b.eye(0.85, 1.92, 0.12, ACID, (0.3, -0.4), 0.3, lidc=INK); b.eye(1.22, 1.92, 0.12, ACID, (0.3, -0.4), 0.3, lidc=INK)
    b.limb([(3.05, 1.35), (3.85, 2.45)], [0.17, 0.15], COCOA, 0.05); b.fill([(3.78, 2.32), (4.02, 2.62), (3.80, 2.66), (3.62, 2.44)], RED, 0.05); b.fill(smooth([(2.25, 0.4), (2.2, 1.1), (2.6, 1.35), (2.75, 1.75), (3.2, 1.72), (3.42, 1.25), (3.2, 0.95), (3.35, 0.4)], 8), ORANGE, 0.07, shade=(RUST, -40, 0.4, 0.09)); b.disc(2.88, 1.18, 0.22, INK, 0.05)
    for k in range(5):
        b.disc(2.18 + 0.05 * k, 1.42 - 0.23 * k, 0.17, "#c62c34", 0.05)                                                                                             # bitten
    b.limb([(4.55, 1.95), (5.65, 1.72)], [0.10, 0.13], AMBER, 0.05); b.fill(smooth([(5.55, 1.90), (5.95, 1.95), (6.38, 2.28), (6.30, 1.55), (6.0, 1.22), (5.60, 1.55)], 6), AMBER, 0.06, shade=(GOLD, -90, 0.5, 0.08)); [b.limb([(4.95 + 0.18 * k, 1.82 - 0.03 * k), (4.95 + 0.18 * k, 2.12 - 0.03 * k)], [0.07, 0.07], AMBER, 0.035) for k in range(3)]; b.stroke(smooth([(4.8, 1.85), (4.9, 1.45), (5.45, 1.35), (5.55, 1.72)], 7, False), 0.11, AMBER, 0)
    b.fill(smooth([(6.75, 2.15), (7.05, 2.20), (7.18, 1.75), (7.72, 1.52), (7.75, 1.22), (6.70, 1.20)], 6), SKY, 0.06, shade=(VIOLET, -50, 0.4, 0.08)); b.fill([(6.66, 1.10), (7.80, 1.10), (7.80, 1.28), (6.66, 1.28)], BONE, 0.045); [b.stroke([(7.05 + 0.15 * k, 1.86 - 0.12 * k), (7.24 + 0.15 * k, 1.96 - 0.12 * k)], 0.045, BONE, 0) for k in range(3)]
    q = np.concatenate([np.stack([x, y], 1), [[b.w + 1, -1], [-1, -1]]]); b.fill(q, "#a4d62a", 0.08, INK, shade=("#3f7a1c", -90, 0.75, 0.14)); b.stroke(np.stack([x, y - 0.13], 1), 0.08, "#f0ff9c", 0.5); r = np.random.default_rng(5)
    for k in range(22):
        X, Y, R = r.uniform(0.2, b.w - 0.2), r.uniform(0.12, 1.12), r.uniform(0.04, 0.15); b.disc(X, Y, R, "#d9ff6a", 0.035)
    for X, Y in ((2.1, 0.55), (4.3, 0.62), (6.4, 0.45)):                      # bones of the support act
        b.limb([(X - 0.3, Y - 0.08), (X + 0.3, Y + 0.08)], [0.10, 0.10], BONE, 0.04); [b.disc(X + a * 0.34, Y + a * 0.09 + c * 0.07, 0.085, BONE, 0.035) for a in (-1, 1) for c in (-1, 1)]


def molars(b):
    """The back teeth, from inside. One is gold, one has a tenant."""
    b.fill([(-1, -1), (b.w + 1, -1), (b.w + 1, 4), (-1, 4)], SEA, 0); b.dots(lambda X, Y: np.clip((Y - 1.7) / 0.8, 0, 1) * 0.55, TEAL, 0.13); n = 3; W = b.w / n

    def one(dx):
        for k in range(n):
            x = dx + (k + 0.5) * W; w = W * 0.47; c, d = ((BONE, "#cdb890"), (GOLD, "#a8701c"), ("#f4e4c0", "#c8b088"))[k]; b.fill(smooth([(x - w * 0.86, 0.2), (x - w, 1.1), (x - w * 0.82, 1.72), (x - w * 0.42, 1.92), (x - w * 0.10, 1.70), (x + w * 0.2, 1.94), (x + w * 0.60, 1.88), (x + w * 0.98, 1.55), (x + w, 1.0), (x + w * 0.84, 0.2)], 7), c, 0.08, INK, shade=(d, -30, 0.45, 0.12)); shine(b, [(x - w * 0.62, 1.42), (x - w * 0.70, 0.92)], 0.09)
            if k == 2:
                b.fill(smooth([(x + 0.02, 1.28), (x + 0.36, 1.34), (x + 0.42, 0.98), (x + 0.12, 0.88)], 7), INK, 0.05); [b.disc(x + 0.16 + 0.13 * q, 1.12, 0.05, ACID, 0) for q in (0, 1)]
        g = [(dx - 0.01, -0.3)]
        for k in range(n):
            g += [(dx + (k + 0.02) * W, 0.62), (dx + (k + 0.25) * W, 0.36), (dx + (k + 0.5) * W, 0.28), (dx + (k + 0.75) * W, 0.36), (dx + (k + 0.98) * W, 0.62)]
        b.fill(g + [(dx + b.w + 0.01, -0.3)], PINK, 0.07, INK, shade=(HOT, -90, 0.7, 0.12))
    turns(b, one)


def palate(b):
    """The roof of the mouth: calm ridges."""
    b.fill([(-1, -1), (b.w + 1, -1), (b.w + 1, 4), (-1, 4)], TEAL, 0); x = np.linspace(-0.3, b.w + 0.3, 70); w = 2 * math.pi / b.w
    for j in range(-1, 5):
        y = (j + 0.5) * b.h / 4 + 0.10 * np.sin(w * x) + 0.05 * np.sin(2 * w * x + 1); b.fill(np.concatenate([np.stack([x, y], 1), np.stack([x, y - 0.26 - 0.05 * np.sin(3 * w * x)], 1)[::-1]]), "#1a8f80", 0); b.stroke(np.stack([x, y], 1), 0.06, SEA, 0.5); b.stroke(np.stack([x, y + 0.10], 1), 0.04, "#6fe0c4", 0.8)


def _flesh(b):
    b.fill([(-1, -1), (b.w + 1, -1), (b.w + 1, b.h + 1), (-1, b.h + 1)], "#4a34b4", 0); n = int(round(b.w / 0.75))
    for k in range(-3, n + 3):
        x = k * b.w / n; b.stroke([(x, -0.2), (x + b.w / n * 1.0, b.h + 0.2)], 0.09, "#3a2798", 0.4)


def rib(b):
    """One rib, and what lies between it and the next."""
    _flesh(b); u = np.linspace(-0.03, 1.03, 40); y = 2.89 + 0.62 * np.sin(math.pi * u) ** 1.0; r = 0.66 + 0.10 * np.cos(4 * math.pi * u) * 0.5; x = u * b.w; b.fill(np.stack([np.r_[x, x[::-1]], np.r_[y - r - 0.55, (y - r)[::-1]]], 1), "#2a1a78", 0)
    b.fill(np.concatenate([np.stack([x, y + r], 1), np.stack([x, y - r], 1)[::-1]]), "#e4d6ff", 0.13, INK, shade=("#9a80e0", -90, 0.55, 0.17)); b.stroke(np.stack([x, y + r * 0.52], 1)[3:-3], 0.10, "#ffffff", 0.6)


def vertebra(b):
    """The spine: sixty meters of it."""
    _flesh(b); c = b.w / 2; b.fill(smooth([(c - 1.05, -0.45), (c + 1.05, -0.45), (c + 1.15, 0.30), (c - 1.15, 0.30)], 7), PINK, 0.12, INK, shade=(HOT, -90, 0.5, 0.15)); b.fill(smooth([(c - 1.05, 5.33), (c + 1.05, 5.33), (c + 1.15, 6.08), (c - 1.15, 6.08)], 7), PINK, 0.12, INK, shade=(HOT, -90, 0.5, 0.15))
    for s in (-1, 1):
        b.fill([(c + s * 0.9, 3.75), (c + s * 1.7, 3.62), (c + s * 4, 3.60), (c + s * 4, 2.18), (c + s * 1.7, 2.12), (c + s * 0.9, 1.9)], "#e4d6ff", 0.13, INK, shade=("#9a80e0", -90, 0.55, 0.17))
    b.fill(smooth([(c - 1.35, 0.55), (c - 1.02, 2.8), (c - 1.45, 5.0), (c, 5.35), (c + 1.45, 5.0), (c + 1.02, 2.8), (c + 1.35, 0.55), (c, 0.30)], 9), "#f4eaff", 0.13, INK, shade=("#9a80e0", -60, 0.45, 0.17)); b.disc(c, 3.9, 0.34, "#2a1a78", 0.08, ry=0.46)
    b.fill([(c - 0.36, 2.9), (c + 0.36, 2.9), (c + 0.24, 1.3), (c, 0.75), (c - 0.24, 1.3)], "#e4d6ff", 0.10); shine(b, [(c - 0.95, 4.55), (c - 0.75, 3.6)], 0.13)


def brick(b):
    """White for a tint: what is left of the theater between the organs."""
    n = 8; H = b.h / n; b.fill([(-1, -1), (9, -1), (9, 9), (-1, 9)], INK, 0); r = np.random.default_rng(4)
    for j in range(n):
        for i in range(-1, 4):
            W = b.w / 3; x = (i + 0.5 * (j % 2)) * W; t = np.random.default_rng((i % 3) * 17 + j).uniform(0.62, 0.98); g = "#%02x%02x%02x" % ((int(255 * t),) * 3); b.fill([(x + 0.05, j * H + 0.05), (x + W - 0.05, j * H + 0.04), (x + W - 0.05, (j + 1) * H - 0.05), (x + 0.05, (j + 1) * H - 0.04)], g, 0)
    b.dots(lambda X, Y: 0.16 + 0 * X, "#8a8a8a", 0.10); del r


# ================================================================================================= the seven dressing rooms: 3.7 x 3.7 m of paper
def _bg(b, c):
    b.fill([(-1, -1), (b.w + 1, -1), (b.w + 1, b.h + 1), (-1, b.h + 1)], c, 0)


def _all(b, fn):
    for dx in (-b.w, 0, b.w):
        for dy in (-b.h, 0, b.h):
            fn(dx, dy)


def p_diva(b):
    _bg(b, "#d8344a"); n = 3; W = b.w / n
    _all(b, lambda dx, dy: [(b.fill([(dx + (i + 0.5) * W, dy + j * W), (dx + (i + 0.94) * W, dy + (j + 0.5) * W), (dx + (i + 0.5) * W, dy + (j + 1) * W), (dx + (i + 0.06) * W, dy + (j + 0.5) * W)], BONE if (i + j) % 2 else "#ff8a9c", 0.06), b.disc(dx + i * W, dy + j * W, 0.09, AMBER, 0.04)) for i in range(n) for j in range(n)])


def p_yeti(b):
    _bg(b, "#f0b43c"); r = np.random.default_rng(3); S = [(r.uniform(0, b.w), r.uniform(0, b.h), r.uniform(0.18, 0.32), r.uniform(0, 180)) for _ in range(30)]; keep = []
    for s in S:
        if all(min(abs(s[0] - q[0]), b.w - abs(s[0] - q[0])) ** 2 + min(abs(s[1] - q[1]), b.h - abs(s[1] - q[1])) ** 2 > 0.42 for q in keep):
            keep.append(s)
    _all(b, lambda dx, dy: [(b.disc(x + dx, y + dy, q * 0.75, "#c8701c", 0, ry=q * 0.6, turn=t), [b.stroke(oval(x + dx, y + dy, q, q * 0.82, t, a0=a, a1=a + 85), 0.13, INK, 0.5) for a in (0, 125, 245)]) for x, y, q, t in keep])


def p_magic(b):
    _bg(b, "#2b4ec8"); b.dots(lambda X, Y: 0.22 + 0 * X, "#1e3798", 0.12)
    _all(b, lambda dx, dy: (star(b, dx + 0.9, dy + 0.95, 0.52, AMBER, 0.07), star(b, dx + 2.75, dy + 2.8, 0.52, AMBER, 0.07, turn=60), b.fill(np.concatenate([oval(dx + 2.75, dy + 0.95, 0.48, a0=60, a1=300, n=20), oval(dx + 3.02, dy + 0.95, 0.36, a0=290, a1=70, n=14)]), BONE, 0.06), star(b, dx + 0.9, dy + 2.8, 0.30, SKY, 0.05, 4, 90, 0.3), [b.disc(dx + x, dy + y, 0.05, BONE, 0) for x, y in ((1.8, 0.3), (0.2, 1.9), (1.8, 1.9), (3.5, 1.9), (1.85, 3.3))]))


def p_clown(b):
    _bg(b, BONE); n = 4; W = b.w / n
    for k in range(n):
        b.fill([(k * W, -1), ((k + 0.5) * W, -1), ((k + 0.5) * W, 9), (k * W, 9)], "#ff5a9e", 0); [b.stroke([(x * W, -0.2), (x * W, b.h + 0.2)], 0.06, INK, 0.3) for x in (k, k + 0.5)]
    _all(b, lambda dx, dy: [b.disc(dx + (k + 0.25) * W, dy + (0.45 + 0.93 * j + 0.46 * (k % 2)) % b.h, 0.17, (AMBER, SKY)[(j + k) % 2], 0.05) for k in range(n) for j in range(4)])


def p_dark(b):
    """Room five. The bulb is broken, they say."""
    _bg(b, "#1c1236")
    _all(b, lambda dx, dy: [[b.eye(dx + x + s * q * 0.62, dy + y, q * 0.5, c, (0.2, 0.0), l, "#8f7fc8", lidc="#1c1236", line=0.03) for s in (-1, 1)] for x, y, q, c, l in ((0.75, 0.8, 0.40, HOT, 0.3), (2.6, 0.55, 0.26, ACID, 0.0), (1.75, 1.75, 0.52, AMBER, 0.42), (0.55, 2.55, 0.28, SKY, 0.2), (2.95, 2.75, 0.42, HOT, 0.45), (1.55, 3.25, 0.22, ACID, 0.1))])


def p_snake(b):
    _bg(b, INK); n = 4; W = b.w / n
    for j in range(2 * n, -2, -1):
        for i in range(-1, n + 1):
            x, y = (i + 0.5 + 0.5 * (j % 2)) * W, j * b.h / (2 * n); b.fill(np.concatenate([oval(x, y + 0.42, W * 0.49, 0.42, a0=180, a1=360, n=16)]), ("#20a06a", "#48c878", "#128054")[(2 * (i % n) + j % (2 * n)) % 3], 0.055); shine(b, [(x - W * 0.22, y + 0.30), (x - W * 0.10, y + 0.14)], 0.05, "#b8ffc8")


def p_vamp(b):
    _bg(b, "#58123a")

    def one(dx, dy):
        for x, y, k, c in ((0.95, 0.95, 1.0, HOT), (2.8, 2.8, 1.0, HOT), (2.8, 0.95, 0.62, "#ff86a4"), (0.95, 2.8, 0.62, "#ff86a4")):
            x += dx; y += dy; b.fill(smooth([(x, y - 0.62 * k), (x - 0.62 * k, y + 0.12 * k), (x - 0.42 * k, y + 0.56 * k), (x, y + 0.34 * k), (x + 0.42 * k, y + 0.56 * k), (x + 0.62 * k, y + 0.12 * k)], 7), c, 0.06, INK, shade=(WINE, -40, 0.4, 0.09)); [b.disc(x + s * 0.13 * k, y + 0.06 * k, 0.065 * k, INK, 0) for s in (-1, 1)]; b.stroke([(x + 0.13 * k, y + 0.02), (x + 0.13 * k, y - 0.32 * k)], [0.05 * k, 0.03 * k], RED, 0)
    _all(b, one)


# ================================================================================================= mirrors, 3.4 x 2.2 m
def _glass(b, c, d):
    _bg(b, c); b.dots(lambda X, Y: np.clip(1 - Y / 1.6, 0, 1) * 0.8, d, 0.075)


def _frame(b, c=GOLD):
    w, h = b.w, b.h; [b.fill(q, "#ffffff", 0) for q in ([(0.35, h), (0.62, h), (0.12, h - 0.95), (0.12, h - 0.52)], [(w - 0.75, 0), (w - 0.62, 0), (w - 0.1, 0.92), (w - 0.1, 0.70)])]
    for q in ([(0, 0), (w, 0), (w, 0.10), (0, 0.10)], [(0, h - 0.10), (w, h - 0.10), (w, h), (0, h)], [(0, 0), (0.10, 0), (0.10, h), (0, h)], [(w - 0.10, 0), (w, 0), (w, h), (w - 0.10, h)]):
        b.fill(q, c, 0)
    b.stroke([(0.11, 0.11), (w - 0.11, 0.11), (w - 0.11, h - 0.11), (0.11, h - 0.11), (0.11, 0.11)], 0.035)


def m_diva(b):
    """The diva has been ready for sixty years."""
    _glass(b, "#8fe0d8", "#4aa8b0"); x = 1.7
    b.fill(jag(smooth([(0.35, 0.2), (0.75, 0.75), (1.7, 0.55), (2.65, 0.75), (3.05, 0.2), (2.6, -0.3), (0.8, -0.3)], 8), 0.10, 0.10, 3), HOT, 0.05, INK, shade=(WINE, -90, 0.6, 0.07)); b.fill(smooth([(0.95, 1.25), (0.85, 1.75), (1.25, 2.12), (1.75, 2.16), (2.3, 2.05), (2.6, 1.65), (2.45, 1.2), (2.6, 0.95), (0.8, 0.95)], 8), AMBER, 0.055, INK, shade=(ORANGE, -30, 0.5, 0.07)); [b.stroke(oval(1.15 + 0.38 * k, 1.80, 0.17, a0=0, a1=300), 0.045, RUST, 0.2) for k in range(4)]
    b.fill(smooth([(x - 0.52, 1.35), (x - 0.42, 1.72), (x, 1.84), (x + 0.42, 1.72), (x + 0.52, 1.35), (x + 0.36, 1.02), (x + 0.28, 0.66), (x - 0.28, 0.66), (x - 0.36, 1.02)], 8), BONE, 0.055)
    for s in (-1, 1):
        b.disc(x + s * 0.23, 1.36, 0.165, INK, 0.03, ry=0.18); b.eye(x + s * 0.23, 1.35, 0.105, SKY, (0.0, 0.0), 0.28, lidc=VIOLET); [b.stroke([(x + s * 0.23 + 0.15 * math.cos(a), 1.40 + 0.16 * math.sin(a)), (x + s * 0.23 + 0.29 * math.cos(a), 1.40 + 0.30 * math.sin(a))], [0.04, 0.015], INK, 0) for a in np.radians((35, 65, 95, 125, 150))]; b.disc(x + s * 0.40, 1.10, 0.075, PINK, 0)
    b.fill([(x, 1.22), (x - 0.06, 1.09), (x + 0.06, 1.09)], INK, 0); b.fill(smooth([(x - 0.27, 0.90), (x - 0.10, 0.99), (x, 0.95), (x + 0.10, 0.99), (x + 0.27, 0.90), (x, 0.74)], 7), RED, 0.04); [b.stroke([(x + q, 0.94), (x + q, 0.80)], 0.025, INK, 0) for q in (-0.12, -0.04, 0.04, 0.12)]
    b.limb([(2.95, 0.10), (2.75, 0.62), (2.22, 0.86)], [0.14, 0.12, 0.09], BONE, 0.045); b.fill([(2.24, 0.98), (2.10, 0.80), (1.96, 0.88), (2.08, 1.02)], GOLD, 0.035); b.fill([(2.09, 1.01), (1.98, 0.89), (1.86, 0.94)], RED, 0.03); [b.limb([(2.24, 0.88), (2.12 - 0.03 * k, 0.74 + 0.07 * k)], [0.06, 0.05], BONE, 0.03) for k in range(3)]; b.disc(1.18, 0.98, 0.08, SKY, 0.035); b.disc(2.22, 1.16, 0.0001, SKY, 0); _frame(b)


def m_yeti(b):
    """The yeti washes on tour days only."""
    _glass(b, "#ffc4d8", "#f07ca4"); x = 1.7; b.fill(jag(smooth([(0.55, -0.2), (0.62, 0.7), (0.92, 1.45), (1.35, 1.86), (2.05, 1.86), (2.48, 1.45), (2.78, 0.7), (2.85, -0.2)], 8), 0.16, 0.13, 5), "#f4f0ff", 0.05, INK, shade=("#a89ae0", -90, 0.6, 0.07))
    for q, y in ((-0.62, 1.62), (-0.32, 1.88), (0.0, 1.96), (0.32, 1.88), (0.62, 1.62)):
        b.fill(oval(x + q, y, 0.17, 0.10, -q * 60), HOT, 0.045); [b.stroke([(x + q + e - 0.03, y - 0.08), (x + q + e + 0.03, y + 0.08)], 0.022, INK, 0) for e in (-0.08, 0, 0.08)]
    b.fill(smooth([(x - 0.55, 1.22), (x - 0.3, 1.48), (x, 1.38), (x + 0.3, 1.48), (x + 0.55, 1.22), (x + 0.42, 0.68), (x, 0.52), (x - 0.42, 0.68)], 8), "#7cc8f0", 0.05, INK, shade=("#4088c8", -90, 0.5, 0.07)); [b.eye(x + s * 0.23, 1.20, 0.19, ORANGE, (s * -0.15, 0.0), 0.0) for s in (-1, 1)]; b.fill(oval(x, 0.98, 0.13, 0.08), INK, 0)
    grin(b, x, 0.86, 0.72, 0.24, 6, line=0.04); b.limb([(x + 0.12, 0.76), (2.75, 0.62)], [0.07, 0.08], LIME, 0.035); b.fill([(x - 0.02, 0.70), (x + 0.26, 0.68), (x + 0.26, 0.80), (x - 0.02, 0.82)], "#ffffff", 0.03); [b.disc(x - 0.20 + 0.12 * k, 0.66 - 0.05 * (k % 2), 0.075, "#ffffff", 0.03) for k in range(5)]; b.fill(jag(oval(2.80, 0.58, 0.20, 0.17), 0.07, 0.09, 8), "#f4f0ff", 0.045); _frame(b, "#7cc8f0")


def m_magic(b):
    """The magician can see through your trick. He has to: it is the only eye."""
    _glass(b, "#ffd76a", "#f09a30"); x = 1.7; b.fill(smooth([(0.75, -0.2), (0.95, 0.35), (1.45, 0.55), (1.95, 0.55), (2.45, 0.35), (2.65, -0.2)], 7), INK, 0.05); b.fill([(1.45, 0.42), (1.68, 0.30), (1.45, 0.16)], HOT, 0.035); b.fill([(1.95, 0.42), (1.72, 0.30), (1.95, 0.16)], HOT, 0.035)
    b.fill(smooth([(x - 0.62, 1.05), (x - 0.48, 1.50), (x, 1.62), (x + 0.48, 1.50), (x + 0.62, 1.05), (x + 0.42, 0.58), (x, 0.42), (x - 0.42, 0.58)], 8), "#a06ae8", 0.055, INK, shade=(VIOLET, -60, 0.45, 0.07)); [b.fill(oval(x + s * 0.64, 1.02, 0.12, 0.19, s * -15), "#a06ae8", 0.05) for s in (-1, 1)]
    b.fill([(x - 0.60, 1.52), (x + 0.60, 1.52), (x + 0.52, 2.35), (x - 0.52, 2.35)], INK, 0.04); b.fill([(x - 0.59, 1.60), (x + 0.59, 1.60), (x + 0.58, 1.76), (x - 0.58, 1.76)], HOT, 0); b.limb([(x - 0.92, 1.56), (x, 1.47), (x + 0.92, 1.56)], [0.11, 0.13, 0.11], INK, 0)
    b.eye(x, 1.10, 0.33, "#38d08a", (0.0, 0.0), 0.0, line=0.05); b.stroke(oval(x, 1.10, 0.385), 0.05, GOLD, 0); b.stroke(smooth([(x + 0.38, 1.0), (x + 0.72, 0.62), (x + 0.62, 0.15)], 6, False), 0.03, GOLD, 0)
    for s in (-1, 1):
        b.fill(smooth([(x + s * 0.02, 0.72), (x + s * 0.28, 0.76), (x + s * 0.58, 0.66), (x + s * 0.80, 0.86), (x + s * 0.60, 0.54), (x + s * 0.25, 0.58)], 7), INK, 0)
    b.fill(oval(x, 0.60, 0.16, 0.05, a0=180, a1=360), WINE, 0.03); b.fill(smooth([(0.52, 0.42), (0.40, 0.82), (0.62, 0.86), (0.72, 0.50)], 6), "#ffffff", 0.04); b.fill(smooth([(0.72, 0.46), (0.86, 0.88), (1.04, 0.80), (0.92, 0.42)], 6), "#ffffff", 0.04); b.disc(0.72, 0.26, 0.25, "#ffffff", 0.045); [b.disc(0.72 + s * 0.09, 0.30, 0.035, HOT, 0) for s in (-1, 1)]; _frame(b, HOT)


def m_clown(b):
    """The clown, before the show. After it he is not hungry any more."""
    _glass(b, "#c8f07a", "#7cc040"); x = 1.7; b.fill(np.concatenate([[(x + (0.95 if k % 2 else 0.72) * math.cos(a), 0.30 + (0.42 if k % 2 else 0.30) * math.sin(a)) for k, a in enumerate(np.arange(26) * math.pi / 13)]]), BONE, 0.05); b.fill(smooth([(x - 0.12, 1.86), (x + 0.16, 2.3), (x + 0.24, 1.80)], 6), "#5a88b8", 0.05)
    b.fill(smooth([(x - 0.66, 0.72), (x - 0.56, 1.40), (x, 1.92), (x + 0.56, 1.40), (x + 0.66, 0.72), (x + 0.40, 0.34), (x - 0.40, 0.34)], 9), "#78a8d8", 0.055, INK, shade=("#3c6a9c", -90, 0.45, 0.07)); b.fill(smooth([(x - 0.56, 0.86), (x, 1.10), (x + 0.56, 0.86), (x + 0.40, 0.40), (x - 0.40, 0.40)], 8), BONE, 0.03)
    for s in (-1, 1):
        b.fill([(x + s * 0.27, 1.62), (x + s * 0.14, 1.34), (x + s * 0.27, 1.02), (x + s * 0.40, 1.34)], HOT, 0.035); b.eye(x + s * 0.27, 1.33, 0.115, INK, (0.0, 0.0), 0.0); b.fill(jag(smooth([(x + s * 0.55, 1.28), (x + s * 0.92, 1.58), (x + s * 1.05, 1.22), (x + s * 0.90, 0.92), (x + s * 0.60, 0.98)], 6), 0.07, 0.09, 4), ORANGE, 0.045)
    b.disc(x, 1.16, 0.135, RED, 0.045); shine(b, [(x - 0.06, 1.22), (x - 0.02, 1.25)], 0.05); grin(b, x, 0.90, 1.02, 0.40, 9, line=0.045, gold=GOLD); b.fill([(x - 0.24, 1.90), (x + 0.02, 1.98), (x - 0.22, 2.16)], AMBER, 0.04); _frame(b, RED)


def m_dark(b):
    """Nobody uses room five."""
    _bg(b, "#0e0820"); b.dots(lambda X, Y: np.clip(0.8 - np.hypot(X - 1.7, Y - 1.1) / 1.5, 0, 1), "#2c1a5a", 0.075)
    for s in (-1, 1):
        b.eye(1.7 + s * 0.52, 1.28, 0.36, ACID, (0.0, 0.0), 0.16, "#fff8d8", True, lidc="#0e0820", line=0.05)
    u = np.linspace(-1, 1, 24); m = np.concatenate([np.stack([1.7 + 1.15 * u, 0.56 + 0.30 * u ** 2], 1), np.stack([1.7 + 1.15 * u[::-1], 0.56 + 0.30 * u[::-1] ** 2 - 0.26 * (1 - u[::-1] ** 2) ** 0.5], 1)]); b.fill(m, "#fff8d8", 0.05); [b.stroke([(1.7 + 1.15 * q, 0.62 + 0.30 * q * q), (1.7 + 1.10 * q, 0.24 + 0.30 * q * q)], 0.03, INK, 0) for q in np.linspace(-0.85, 0.85, 13)]; _frame(b, VIOLET)


def m_gorgon(b):
    """A bad hair day. Do not look into the mirror (too late)."""
    _glass(b, "#ff9a7a", "#e0503c"); x = 1.7
    for k, (pts, c) in enumerate((([(1.35, 1.5), (0.95, 1.72), (0.72, 1.42), (0.42, 1.62)], "#2c9c58"), ([(1.45, 1.6), (1.30, 1.95), (0.98, 1.92), (0.80, 2.02)], "#58c468"), ([(1.7, 1.62), (1.62, 1.96), (1.85, 1.98), (1.95, 2.08)], "#2c9c58"), ([(1.95, 1.6), (2.18, 1.90), (2.45, 1.76), (2.62, 1.98)], "#58c468"), ([(2.05, 1.5), (2.45, 1.55), (2.62, 1.30), (2.92, 1.46)], "#2c9c58"), ([(1.32, 1.35), (0.98, 1.22), (0.78, 0.95), (0.48, 1.08)], "#58c468"), ([(2.08, 1.35), (2.38, 1.12), (2.62, 0.92), (2.88, 1.02)], "#58c468"))):
        b.limb(pts, [0.19, 0.17, 0.14, 0.17], c, 0.045); hx, hy = pts[-1]; s = 1 if hx > x else -1; b.eye(hx - 0.02 * s, hy + 0.03, 0.05, AMBER, (0.3 * s, -0.2), 0.0, slit=True, line=0.015); b.stroke([(hx + s * 0.08, hy - 0.03), (hx + s * 0.19, hy - 0.06)], 0.022, RED, 0)
    b.fill(smooth([(1.15, -0.2), (1.35, 0.35), (1.5, 0.6), (1.9, 0.6), (2.05, 0.35), (2.25, -0.2)], 7), "#8ad890", 0.05); b.fill(smooth([(x - 0.48, 1.20), (x - 0.36, 1.58), (x, 1.68), (x + 0.36, 1.58), (x + 0.48, 1.20), (x + 0.30, 0.70), (x, 0.50), (x - 0.30, 0.70)], 8), "#8ad890", 0.055, INK, shade=("#3c9c5c", -50, 0.4, 0.07))
    for s in (-1, 1):
        b.eye(x + s * 0.21, 1.20, 0.145, HOT, (0.0, 0.0), 0.12, lidc=VIOLET, slit=True); b.stroke([(x + s * 0.06, 1.38), (x + s * 0.38, 1.47)], 0.055, INK, 0.1); b.disc(x + s * 0.44, 0.92, 0.07, GOLD, 0.03)
    b.stroke([(x - 0.03, 1.05), (x + 0.05, 0.95), (x - 0.04, 0.93)], 0.03, INK, 0); b.fill(smooth([(x - 0.17, 0.78), (x - 0.06, 0.85), (x + 0.06, 0.85), (x + 0.17, 0.78), (x, 0.69)], 6), WINE, 0.035); b.fill([(x - 0.07, 0.77), (x - 0.02, 0.77), (x - 0.045, 0.68)], BONE, 0.015)
    b.fill([(0.35, 0.30), (0.98, 0.42), (1.02, 0.72), (0.38, 0.72)], SKY, 0.045); b.fill([(0.50, 0.32), (0.68, 0.34), (0.62, 0.0), (0.46, 0.0)], SKY, 0.045); [b.stroke([(1.06, 0.50 + 0.09 * k), (1.24, 0.60 + 0.11 * k)], 0.03, BONE, 0) for k in range(3)]; _frame(b, "#58c468")


def m_vamp(b):
    """Two hours in front of the mirror every night, and still not sure whether the tie is straight."""
    _bg(b, "#7a1c4c"); b.dots(lambda X, Y: 0.25 + 0 * X, "#58123a", 0.10); [b.fill(smooth([(x, y - 0.13), (x - 0.13, y + 0.03), (x - 0.08, y + 0.12), (x, y + 0.07), (x + 0.08, y + 0.12), (x + 0.13, y + 0.03)], 5), HOT, 0.02) for x in np.arange(0.35, 3.3, 0.55) for y in (0.45, 1.05, 1.65)]
    x = 1.7; b.fill(smooth([(0.55, -0.3), (0.80, 0.42), (1.18, 0.98), (1.42, 0.62), (1.7, 0.40), (1.98, 0.62), (2.22, 0.98), (2.60, 0.42), (2.85, -0.3)], 8), INK, 0.05); b.fill([(1.18, 0.96), (1.44, 0.60), (1.60, -0.1), (1.05, -0.1)], RED, 0.04); b.fill([(2.22, 0.96), (1.96, 0.60), (1.80, -0.1), (2.35, -0.1)], RED, 0.04); b.fill([(1.45, 0.60), (1.95, 0.60), (1.82, -0.1), (1.58, -0.1)], "#ffffff", 0.035)
    b.fill([(1.70, 0.52), (1.38, 0.70), (1.38, 0.34)], INK, 0.03, BONE); b.fill([(1.70, 0.52), (2.02, 0.70), (2.02, 0.34)], INK, 0.03, BONE); b.disc(1.70, 0.52, 0.07, HOT, 0.03)
    b.stroke(oval(x, 1.36, 0.40, 0.50), 0.02, "#c0608c", 0); b.fill([(1.98, 1.82), (2.52, 2.02), (2.56, 1.92), (2.02, 1.72)], SKY, 0.04); [b.stroke([(2.02 + 0.09 * k, 1.74 + 0.034 * k), (1.99 + 0.09 * k, 1.60 + 0.034 * k)], 0.03, SKY, 0) for k in range(5)]
    b.limb([(1.62, 1.12), (0.95, 0.98)], [0.07, 0.08], ACID, 0.035); b.fill([(1.52, 1.12), (1.74, 1.16), (1.72, 1.26), (1.50, 1.22)], "#ffffff", 0.03); [b.fill([(1.62 + q, 1.10), (1.70 + q, 1.10), (1.66 + q, 0.93)], "#ffffff", 0.025) for q in (0.02, 0.16)]; [b.disc(1.50 + 0.1 * k, 1.05 - 0.03 * (k % 2), 0.05, "#ffffff", 0.02) for k in range(3)]; _frame(b)


# ================================================================================================= costumes, 3.9 x 2.1 m
def _hang(b, x, c, sh, hem, w=0.62, top=1.80, line=0.05, arm=True):
    """A coat on a hanger; returns nothing, draws collar to hem."""
    b.stroke([(x, 2.02), (x, top + 0.06)], 0.03, INK, 0); b.fill([(x - w * 0.30, top), (x + w * 0.30, top), (x + w * 0.56, top - 0.18), (x + w * 0.46, 0.95), (x + w * 0.60, hem), (x - w * 0.60, hem), (x - w * 0.46, 0.95), (x - w * 0.56, top - 0.18)], c, line, INK, shade=(sh, -30, 0.45, 0.07))


def _peek(b, x, y, c=ACID, r=0.075, look=(0, 0)):
    b.fill(oval(x, y, r * 2.6, r * 1.9), INK, 0); [b.eye(x + s * r * 1.15, y, r, c, look, 0.0, "#ffffff", line=0.018) for s in (-1, 1)]


def rack_a(b):
    """Somebody is still in there."""
    _bg(b, "#1c0f2c"); b.dots(lambda X, Y: np.clip(1 - Y / 1.2, 0, 1) * 0.6, "#3a1c50", 0.08); _hang(b, 0.42, RED, WINE, 0.30); [b.disc(0.42, 1.45 - 0.22 * k, 0.045, GOLD, 0.02) for k in range(4)]; b.fill([(0.24, 1.80), (0.60, 1.80), (0.42, 1.50)], BONE, 0.03)
    _hang(b, 1.06, "#ffffff", "#b0b0d0", 0.22); [b.fill([(0.74, y), (1.38, y), (1.38, y + 0.13), (0.74, y + 0.13)], INK, 0) for y in np.arange(0.32, 1.75, 0.27)]; _peek(b, 0.75, 1.62, ACID, 0.07, (0.2, 0))
    b.fill(jag(smooth([(1.45, 1.75), (1.72, 1.92), (2.18, 1.92), (2.45, 1.75), (2.52, 0.9), (2.60, 0.12), (1.30, 0.12), (1.38, 0.9)], 7), 0.10, 0.11, 7), "#a8602a", 0.05, INK, shade=(COCOA, -60, 0.5, 0.07)); [b.eye(1.95 + s * 0.20, 1.34, 0.17, AMBER, (0, 0), 0.0) for s in (-1, 1)]; grin(b, 1.95, 1.02, 0.70, 0.26, 7, line=0.04)                                   # the fur has a face
    _hang(b, 2.92, PINK, HOT, 0.95, 0.5); b.fill([(2.92 + (0.62 if k % 2 else 0.50) * math.cos(a), 0.86 + (0.30 if k % 2 else 0.22) * math.sin(a)) for k, a in enumerate(np.arange(28) * math.pi / 14)], "#ffb0d0", 0.045)
    _hang(b, 3.52, INK, PLUM, 0.20, 0.5); b.stroke([(3.52, 1.66), (3.52, 0.75)], 0.05, BONE, 0); [b.stroke(oval(3.52, 1.46 - 0.17 * k, 0.17, 0.08, a0=200, a1=340), 0.045, BONE, 0) for k in range(4)]; _peek(b, 3.24, 1.36, AMBER, 0.065, (-0.2, 0)); b.stroke([(0, 2.02), (3.9, 2.02)], 0.09, "#c8c0d8", 0.1)


def rack_b(b):
    """Wardrobe: it fits, it follows you, it wants you back."""
    _bg(b, "#1c0f2c"); b.dots(lambda X, Y: np.clip(1 - Y / 1.2, 0, 1) * 0.6, "#3a1c50", 0.08); _hang(b, 0.45, VIOLET, PLUM, 0.16, 0.7); [star(b, 0.45 + a, y, 0.09, AMBER, 0.02) for a, y in ((-0.15, 1.35), (0.14, 1.1), (-0.12, 0.8), (0.16, 0.5))]
    _hang(b, 1.15, AMBER, ORANGE, 0.30, 0.7); [b.disc(1.15 + a, y, 0.085, (HOT, SKY, "#38c070")[k % 3], 0.02) for k, (a, y) in enumerate(((-0.18, 1.5), (0.16, 1.38), (-0.06, 1.12), (0.2, 0.92), (-0.2, 0.75), (0.08, 0.55)))]; b.fill([(1.15 + (0.36 if k % 2 else 0.24) * math.cos(a), 1.80 + (0.13 if k % 2 else 0.08) * math.sin(a)) for k, a in enumerate(np.arange(20) * math.pi / 10)], BONE, 0.03)
    _peek(b, 1.62, 1.18, HOT, 0.09); _hang(b, 2.08, TEAL, SEA, 0.14, 0.66); [b.stroke(oval(1.86 + 0.15 * (k % 4), 1.55 - 0.16 * (k // 4) - 0.05 * (k % 2), 0.075, a0=190, a1=350), 0.03, INK, 0) for k in range(28)]
    _hang(b, 2.75, "#e8e0f0", LILAC, 0.36, 0.66); b.fill([(2.60, 1.80), (2.90, 1.80), (2.75, 1.05)], RED, 0.03); _peek(b, 2.75, 1.93, SKY, 0.07)
    b.fill(smooth([(3.18, 1.82), (3.62, 1.82), (3.80, 1.30), (3.74, 0.25), (3.10, 0.25), (3.05, 1.30)], 6), "#58b848", 0.05, INK, shade=("#2c7030", -40, 0.5, 0.07)); [b.fill([(3.80, y), (3.92, y + 0.09), (3.80, y + 0.18)], AMBER, 0.025) for y in (0.5, 0.78, 1.06)]; b.eye(3.43, 1.42, 0.18, RED, (0, 0), 0.25, slit=True, lidc="#58b848"); b.teeth([(3.16, 1.02), (3.43, 0.95), (3.70, 1.02)], 5, 0.13, BONE, -1, 0.025); b.stroke([(3.16, 1.02), (3.43, 0.95), (3.70, 1.02)], 0.04, INK, 0); b.stroke([(0, 2.02), (3.9, 2.02)], 0.09, "#c8c0d8", 0.1)


# ================================================================================================= spare parts, 5 x 7 m
def _canvas(b, c, d):
    _bg(b, c); b.dots(lambda X, Y: np.clip(1 - Y / 3.2, 0, 1) * 0.85, d, 0.16)


def _stretch(b, c="#c88a4a"):
    w, h = b.w, b.h; [b.fill(q, c, 0) for q in ([(0, 0), (w, 0), (w, 0.20), (0, 0.20)], [(0, h - 0.20), (w, h - 0.20), (w, h), (0, h)], [(0, 0), (0.20, 0), (0.20, h), (0, h)], [(w - 0.20, 0), (w, 0), (w, h), (w - 0.20, h)])]; b.stroke([(0.22, 0.22), (w - 0.22, 0.22), (w - 0.22, h - 0.22), (0.22, h - 0.22), (0.22, 0.22)], 0.07)


def _dashed(b, pts, k=1.06):
    """Cut here."""
    p = np.asarray(pts, float); c = p.mean(0); q = c + (p - c) * k; q = np.concatenate([q, q[:1]]); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; n = int(s[-1] / 0.42)
    for i in range(n):
        t = np.linspace(i * 0.42, i * 0.42 + 0.24, 4); b.stroke(np.stack([np.interp(t, s, q[:, 0]), np.interp(t, s, q[:, 1])], 1), 0.075, BONE, 0)


def ear(b):
    """Spare part: hears everything, forgives nothing."""
    _canvas(b, "#1fb0a8", "#0f6a74"); o = smooth([(1.55, 1.3), (1.35, 2.6), (0.95, 4.0), (1.25, 5.5), (2.5, 6.2), (3.75, 5.7), (4.15, 4.4), (3.65, 3.1), (3.05, 2.2), (2.75, 1.2), (2.1, 0.75)], 9); _dashed(b, o, 1.09); b.fill(o, "#ffa27a", 0.13, INK, shade=("#e0603c", -30, 0.42, 0.17)); b.fill(smooth([(1.95, 3.0), (1.6, 4.2), (1.85, 5.2), (2.6, 5.55), (3.4, 5.05), (3.5, 4.3), (3.0, 4.6), (2.55, 4.5), (2.5, 3.9), (2.75, 3.3), (2.4, 2.7)], 8), "#c84a3a", 0.11, INK, shade=(WINE, -90, 0.5, 0.15)); b.fill(smooth([(2.2, 3.35), (2.1, 3.95), (2.45, 4.15), (2.55, 3.5)], 7), INK, 0)
    b.stroke(oval(2.05, 0.95, 0.42), 0.16, GOLD, 0); b.fill([(1.75, 0.62), (2.35, 0.62), (2.05, 0.30)], HOT, 0.06); [b.stroke([(2.35 + 0.17 * k, 3.75 + 0.1 * k), (2.75 + 0.25 * k, 3.62 + 0.42 * k)], [0.06, 0.03], INK, 0) for k in range(3)]; b.limb([(3.45, 5.45), (3.95, 5.95)], [0.09, 0.09], BONE, 0.05); b.disc(3.98, 5.98, 0.17, RED, 0.06); _stretch(b)


def nose(b):
    """Spare part: runs."""
    _canvas(b, "#3a62e0", "#1f2f90"); o = smooth([(2.0, 6.0), (1.85, 4.4), (1.05, 3.0), (0.85, 2.1), (1.55, 1.65), (2.5, 1.55), (3.45, 1.65), (4.15, 2.1), (3.95, 3.0), (3.15, 4.4), (3.0, 6.0)], 9); _dashed(b, o, 1.09); b.fill(o, "#f8c84a", 0.13, INK, shade=(ORANGE, -40, 0.45, 0.17))
    for s in (-1, 1):
        b.fill(oval(2.5 + s * 0.78, 2.12, 0.42, 0.27, s * 14), INK, 0); [b.stroke([(2.5 + s * (0.60 + 0.16 * k), 2.02), (2.5 + s * (0.52 + 0.24 * k), 1.45 - 0.1 * (k % 2))], [0.06, 0.03], INK, 0) for k in range(3)]
    b.stroke(oval(2.5, 1.55, 0.40, a0=150, a1=390), 0.15, "#e8e0f0", 0); b.fill(smooth([(3.42, 1.72), (3.20, 1.0), (3.45, 0.62), (3.72, 1.0)], 7), "#7ce07a", 0.07); shine(b, [(3.38, 1.05), (3.36, 0.85)], 0.07); b.disc(1.55, 3.0, 0.20, RED, 0.06); shine(b, [(2.25, 5.3), (2.15, 4.2)], 0.14); b.fill([(2.0, 5.95), (3.0, 5.95), (3.0, 6.05), (2.0, 6.05)], INK, 0); [b.stroke([(2.1 + 0.2 * k, 5.80), (2.1 + 0.2 * k, 6.20)], 0.06, INK, 0) for k in range(5)]; _stretch(b)


def foot(b):
    """Spare part: left. There is only a left."""
    _canvas(b, "#f0508c", "#a81e60"); o = smooth([(1.4, 1.0), (1.05, 2.2), (1.35, 3.4), (1.05, 4.4), (1.55, 5.1), (2.7, 5.3), (3.65, 5.0), (3.85, 4.1), (3.45, 3.0), (3.55, 1.9), (3.1, 0.95), (2.2, 0.65)], 9); _dashed(b, o, 1.13); b.fill(o, "#8ad86a", 0.13, INK, shade=("#3c9a4a", -20, 0.42, 0.17))
    for k, (x, y, r) in enumerate(((1.45, 5.45, 0.50), (2.20, 5.72, 0.36), (2.80, 5.68, 0.33), (3.33, 5.46, 0.30), (3.76, 5.10, 0.27))):
        b.disc(x, y, r, "#8ad86a", 0.11, ry=r * 1.12); b.fill(oval(x, y + r * 0.35, r * 0.55, r * 0.5), (HOT, AMBER)[k % 2], 0.05)
    b.fill(smooth([(1.6, 4.2), (2.4, 4.6), (3.3, 4.2), (3.1, 3.6), (2.0, 3.5)], 8), "#c4f4a0", 0); b.disc(2.3, 1.55, 0.55, "#c4f4a0", 0); b.fill([(1.55, 2.62), (3.05, 3.02), (2.95, 3.36), (1.45, 2.96)], BONE, 0.06); b.fill([(2.05, 2.78), (2.50, 2.90), (2.42, 3.20), (1.97, 3.08)], "#e8b080", 0.04); b.fill([(3.3, 1.6), (4.3, 1.75), (4.3, 1.55), (3.3, 1.45)], "#c8c8d8", 0.05); b.disc(4.34, 1.64, 0.13, "#c8c8d8", 0.05); _stretch(b)


def mouth(b):
    """Spare part: do not test with the finger."""
    _canvas(b, "#ffd23c", "#e0801c"); u = np.linspace(-1, 1, 30); up = 5.3 + 0.55 * np.cos(u * 4.2) * (1 - u ** 2) + 0.0; o = np.concatenate([np.stack([2.5 + 2.0 * u, 3.9 + (up - 3.9) * (1 - u ** 2) ** 0.5], 1), np.stack([2.5 + 2.0 * u[::-1], 3.9 - 2.4 * (1 - u[::-1] ** 2) ** 0.6], 1)]); _dashed(b, o, 1.09); b.fill(o, "#e22844", 0.13, INK, shade=(WINE, -90, 0.45, 0.17))
    i = np.concatenate([np.stack([2.5 + 1.62 * u, 3.95 + 0.72 * (1 - u ** 2) ** 0.6], 1), np.stack([2.5 + 1.62 * u[::-1], 3.95 - 1.72 * (1 - u[::-1] ** 2) ** 0.6], 1)]); b.fill(i, INK, 0.09); keep = b.clip; b.clip = b.mask(i); b.disc(2.5, 2.35, 1.0, PINK, 0.09, ry=0.85); b.stroke([(2.5, 3.0), (2.5, 2.3)], 0.08, HOT, 0.2)
    for k in range(6):
        x = 1.15 + 0.54 * k; b.fill([(x - 0.24, 4.9), (x + 0.24, 4.9), (x + 0.20, 4.0 - 0.1 * (k % 2)), (x, 3.72 - 0.16 * (k % 2)), (x - 0.20, 4.0 - 0.1 * (k % 2))], GOLD if k == 4 else BONE, 0.07); b.fill([(x - 0.22, 1.9), (x + 0.24, 1.9), (x + 0.02, 2.72 + 0.12 * (k % 2))], BONE, 0.07) if k % 2 == 0 else None
    b.clip = keep; shine(b, [(1.2, 4.75), (1.75, 5.12)], 0.14); shine(b, [(3.0, 5.2), (3.4, 5.05)], 0.12); _stretch(b)


# ================================================================================================= road cases, amplifiers, the sofa
def _case(b, c, d, latch, n, gold=None, tongue=False):
    """A road case is a mouth with handles: the lid is the upper jaw, the catches are its eyes."""
    w, h = b.w, b.h; _bg(b, c); b.dots(lambda X, Y: np.clip(1 - Y / (h * 0.55), 0, 1) * 0.85, d, 0.10); y = h * 0.60; g = h * 0.13; b.fill([(-1, y - g), (w + 1, y - g), (w + 1, y + g), (-1, y + g)], INK, 0)
    for k in range(n):
        x0, x1 = 0.12 + (w - 0.24) * k / n, 0.12 + (w - 0.24) * (k + 1) / n; m = (x0 + x1) / 2; b.fill([(x0 + 0.01, y + g), (x1 - 0.01, y + g), (m, y - g * 0.55)], gold if gold and k == n // 3 else BONE, 0.03)
        if k < n - 1:
            b.fill([(m + 0.02, y - g), (m + (w - 0.24) / n - 0.02, y - g), (x1, y + g * 0.35)], "#e8d6a8", 0.03)
    for s in (-1, 1):
        x = w / 2 + s * w * 0.22; b.fill([(x - h * 0.13, y + g * 0.6), (x + h * 0.13, y + g * 0.6), (x + h * 0.13, y + g + h * 0.21), (x - h * 0.13, y + g + h * 0.21)], "#c9ccd8", 0.035); b.eye(x, y + g + h * 0.10, h * 0.085, latch, (0, -0.2), 0.12, lidc="#c9ccd8")
    e = 0.055 if h < 1 else 0.09
    for q in ([(0, 0), (w, 0), (w, e), (0, e)], [(0, h - e), (w, h - e), (w, h), (0, h)], [(0, 0), (e, 0), (e, h), (0, h)], [(w - e, 0), (w, 0), (w, h), (w - e, h)]):
        b.fill(q, "#b8bccc", 0)
    b.stroke([(e, e), (w - e, e), (w - e, h - e), (e, h - e), (e, e)], 0.03)
    for x in (0, w):
        for z in (0, h):
            b.disc(x, z, e * 2.6, "#e4e8f4", 0.035)


def low_a(b):
    _case(b, "#5a2c9c", PLUM, ACID, 14, GOLD)


def low_b(b):
    _case(b, "#c02858", WINE, AMBER, 12, GOLD)


def case_a(b):
    _case(b, "#188f8c", SEA, AMBER, 8, GOLD); b.stroke(oval(1.3, 0.34, 0.30, 0.16, a0=0, a1=180), 0.08, INK, 0)


def case_b(b):
    _case(b, "#e0762a", COCOA, SKY, 7); b.fill([(1.05, 0.22), (1.75, 0.28), (1.72, 0.56), (1.02, 0.50)], BONE, 0.03); b.disc(1.38, 0.39, 0.10, HOT, 0.025)


def case_c(b):
    _case(b, "#6a3cc0", PLUM, ACID, 9, GOLD); star(b, 1.95, 0.42, 0.24, AMBER, 0.04)


def case_top(b):
    """Lid from above: calm, because things lie on it."""
    w = b.w; _bg(b, "#efe2c6"); b.dots(lambda X, Y: 0.10 + 0 * X, "#d2c09a", 0.12); b.stroke([(0.10, 0.10), (w - 0.10, 0.10), (w - 0.10, w - 0.10), (0.10, w - 0.10), (0.10, 0.10)], 0.09, "#8f7cc0", 0.1); b.stroke([(0.02, 0.02), (w - 0.02, 0.02), (w - 0.02, w - 0.02), (0.02, w - 0.02), (0.02, 0.02)], 0.06); [b.disc(x, y, 0.20, "#c9ccd8", 0.04) for x in (0, w) for y in (0, w)]


def _amp(b, c, d, wide):
    """Two loudspeakers, wide open."""
    w, h = b.w, b.h; _bg(b, c); b.fill([(0.12, 0.10), (w - 0.12, 0.10), (w - 0.12, h - 0.10), (0.12, h - 0.10)], d, 0.045); b.dots(lambda X, Y: 0.25 + 0 * X, INK, 0.07)
    for k, x in enumerate((0.72, w - 0.72)):
        r = 0.54; b.disc(x, h / 2, r, "#d8d0e8", 0.05); m = r * (0.86 if (k + wide) % 2 else 0.80); b.disc(x, h / 2, m, INK, 0.03); b.disc(x, h / 2 - m * 0.55, m * 0.52, HOT, 0.03, ry=m * 0.36); a = np.linspace(0, 2 * math.pi, 40); n = 11 if k == wide else 9
        for q in range(n):
            t0, t1 = 2 * math.pi * (q + 0.05) / n, 2 * math.pi * (q + 0.95) / n; tm = (t0 + t1) / 2; b.fill([(x + m * math.cos(t0), h / 2 + m * math.sin(t0)), (x + m * math.cos(tm), h / 2 + m * math.sin(tm)), (x + m * math.cos(t1), h / 2 + m * math.sin(t1)), (x + m * 0.55 * math.cos(tm), h / 2 + m * 0.55 * math.sin(tm))], GOLD if q == 3 and k else BONE, 0.025)
        del a
    b.fill([(0, h - 0.10), (w, h - 0.10), (w, h), (0, h)], GOLD, 0); b.fill([(0, 0), (w, 0), (w, 0.10), (0, 0.10)], GOLD, 0)


def amp_a(b):
    _amp(b, INK, "#3a2a6c", 0)


def amp_b(b):
    _amp(b, INK, "#7c1c4c", 1)


def sofa(b):
    """Take a seat (it does)."""
    w, h = b.w, b.h; _bg(b, "#1f8f88"); b.dots(lambda X, Y: np.clip(1 - Y / 0.8, 0, 1) * 0.8, SEA, 0.08); u = np.linspace(-1, 1, 40); m = 0.62
    b.fill(np.concatenate([np.stack([w / 2 + 2.45 * u, m + (0.68 - 0.16 * np.exp(-(u / 0.12) ** 2)) * (1 - u ** 2) ** 0.5 * (0.86 + 0.14 * np.cos(u * 5))], 1), np.stack([w / 2 + 2.45 * u[::-1], m - 0.56 * (1 - u[::-1] ** 2) ** 0.55], 1)]), RED, 0.07, INK, shade=(WINE, -90, 0.5, 0.09)); b.fill(np.concatenate([np.stack([w / 2 + 2.0 * u, m + 0.24 * (1 - u ** 2)], 1), np.stack([w / 2 + 2.0 * u[::-1], m - 0.20 * (1 - u[::-1] ** 2)], 1)]), INK, 0.05)
    for k in range(13):
        q = -1.62 + 0.27 * k; t = m + 0.24 * (1 - (q / 2.0) ** 2); b.fill([(w / 2 + q - 0.12, t), (w / 2 + q + 0.12, t), (w / 2 + q, t - 0.25)], GOLD if k == 9 else BONE, 0.03)
    shine(b, [(1.2, 1.05), (1.95, 1.18)], 0.07); shine(b, [(1.6, 0.22), (2.6, 0.14)], 0.06, "#ff8a90")


# ================================================================================================= floors, seen from above
def tongue(b, floor=None):
    """Six meters wide: the way to the hall is soft."""
    (floor or _wet1)(b); y = np.linspace(-0.4, b.h + 0.4, 50); k = 2 * math.pi / b.h; c = b.w / 2; L, R = c - 2.45 + 0.13 * np.sin(k * y), c + 2.45 + 0.13 * np.sin(k * y + 1.3); b.fill(np.concatenate([np.stack([L, y], 1), np.stack([R, y], 1)[::-1]]), "#f0588e", 0.15, INK, shade=(HOT, 0, 0.35, 0.16)); b.stroke(np.stack([L + 0.34, y], 1), 0.10, "#ffa8c8", 0.6); b.stroke(np.stack([c + 0.07 * np.sin(2 * k * y), y], 1), 0.15, "#a81e58", 0.4)
    r = np.random.default_rng(9)
    for i in range(26):
        x, z = c + r.choice([-1, 1]) * r.uniform(0.45, 2.0), r.uniform(0, b.h); [b.disc(x, z + d, 0.12, "#ff9cc2", 0) for d in (-b.h, 0, b.h)]


def _wetfloor(b, seed):
    """Calm: dark cells with a lighter rim."""
    r = np.random.default_rng(seed); n, m = max(2, int(round(b.w / 1.6))), max(2, int(round(b.h / 1.7)))
    for i in range(n):
        for j in range(m):
            x, y = (i + 0.5) * b.w / n, (j + 0.5) * b.h / m; b.fill(smooth([(x + (0.40 + r.uniform(-0.05, 0.05)) * b.w / n * 1.12 * math.cos(a), y + (0.40 + r.uniform(-0.05, 0.05)) * b.h / m * 1.12 * math.sin(a)) for a in np.arange(8) * math.pi / 4 + 0.3], 5), "#38703a", 0.05, NIGHT)


def _wet1(b):
    _bg(b, FERN); _wetfloor(b, 1)


def _shop(b):
    _planks(b, ("#8a4826", "#9c5630", "#7c3e20"), COCOA, max(3, int(round(b.w / 0.64))), 4)


def fork(b, floor=None):
    """Where the tongue comes out of the hall and turns both ways. The hall is on the right."""
    (floor or _wet1)(b); c = 3.0; y0 = b.h / 2; o = [(c - 2.45, -0.4), (c - 2.45, b.h + 0.4), (c + 2.45, b.h + 0.4)] + list(smooth([(c + 2.45, b.h - 0.9), (c + 2.75, y0 + 3.55), (c + 4.0, y0 + 3.0), (c + 6.4, y0 + 2.75)], 8, False)) + list(smooth([(c + 6.4, y0 - 2.75), (c + 4.0, y0 - 3.0), (c + 2.75, y0 - 3.55), (c + 2.45, 0.9)], 8, False)) + [(c + 2.45, -0.4)]
    b.fill(o, "#f0588e", 0.15, INK); b.stroke([(c - 2.10, -0.2), (c - 2.10, b.h + 0.2)], 0.10, "#ffa8c8", 0.6)
    for s in (-1, 1):
        b.stroke(smooth([(c, y0 + s * (b.h / 2 + 0.2)), (c + 0.02, y0 + s * 2.6), (c + 0.9, y0 + s * 0.75), (c + 2.6, y0 + s * 0.12), (c + 6.4, y0)], 9, False), 0.15, "#a81e58", 0.4)
    r = np.random.default_rng(4)
    for i in range(46):
        x, z = r.uniform(c - 1.9, b.w - 0.1), r.uniform(0.2, b.h - 0.2)
        if abs(x - c) > 0.4 and (x < c + 1.9 or abs(z - y0) < 2.2) and not (x > c + 0.5 and abs(z - y0) < 0.45):
            b.disc(x, z, 0.12, "#ff9cc2", 0)
    for k in range(3):                                                       # and three teeth that point the way
        x = c + 2.7 + 1.1 * k; b.fill([(x, y0 + 0.95), (x + 0.85, y0), (x, y0 - 0.95), (x + 0.28, y0)], BONE, 0.09)


def tip(b, floor=None):
    """The end of the tongue, tip up."""
    (floor or _wet1)(b); c = b.w / 2; b.fill(smooth([(c - 2.45, -0.8), (c - 2.35, 0.9), (c - 1.4, 2.6), (c, 3.1), (c + 1.4, 2.6), (c + 2.35, 0.9), (c + 2.45, -0.8)], 9), "#f0588e", 0.15, INK, shade=(HOT, 0, 0.35, 0.16)); b.stroke([(c, -0.2), (c, 1.9)], [0.15, 0.05], "#a81e58", 0.4); [b.disc(c + x, y, 0.12, "#ff9cc2", 0) for x, y in ((-1.4, 0.5), (-0.8, 1.4), (0.9, 0.7), (1.4, 1.3), (0.5, 2.2), (-0.6, 2.4), (-1.6, 1.2))]


def tongue_e(b):
    tongue(b, _shop)


def fork_e(b):
    fork(b, _shop)


def tip_e(b):
    tip(b, _shop)


def wet(b):
    _bg(b, FERN); _wetfloor(b, 5)


def _planks(b, cols, line, n, seed, nails=True):
    r = np.random.default_rng(seed); W = b.w / n
    for k in range(n):
        x = k * W; b.fill([(x, -1), (x + W, -1), (x + W, 9), (x, 9)], cols[(k * 2 + seed) % len(cols)], 0); q = r.uniform(0.2, 0.8) * W; y = np.linspace(-0.1, b.h + 0.1, 14); b.stroke(np.stack([x + q + 0.05 * np.sin(y * 2 * math.pi / b.h + k), y], 1), 0.03, line, 0.6)
        e = r.uniform(0.2, b.h - 0.2); b.stroke([(x, e), (x + W, e)], 0.05); [b.disc(x + a * W, e + s * 0.14, 0.035, INK, 0) for a in (0.25, 0.75) for s in (-1, 1)] if nails else None
    [b.stroke([(k * W, -0.1), (k * W, b.h + 0.1)], 0.06, INK, 0.2) for k in range(n + 1)]


def shop_a(b):
    _planks(b, ("#8a4826", "#9c5630", "#7c3e20"), COCOA, 5, 1)


def shop_b(b):
    """Somebody dropped the blue."""
    _planks(b, ("#8a4826", "#9c5630", "#7c3e20"), COCOA, 5, 2); b.fill(smooth([(1.0, 0.8), (0.75, 1.7), (1.35, 2.35), (2.2, 2.1), (2.55, 1.3), (1.9, 0.75)], 7), SKY, 0.06); [b.disc(x, y, r, SKY, 0.04) for x, y, r in ((2.75, 2.3, 0.13), (0.5, 2.5, 0.10), (2.7, 0.6, 0.09))]; shine(b, [(1.2, 1.8), (1.5, 2.05)], 0.08)


def shop_c(b):
    """Four paws walked through the yellow."""
    _planks(b, ("#8a4826", "#9c5630", "#7c3e20"), COCOA, 5, 3)
    for x, y, t in ((0.8, 0.7, 20), (1.7, 1.5, 25), (1.5, 2.6, 15), (2.6, 2.9, 30)):
        a = math.radians(t); T = lambda u, v, x=x, y=y, a=a: (x + u * math.cos(a) + v * math.sin(a), y - u * math.sin(a) + v * math.cos(a)); b.fill(oval(*T(0, 0), 0.24, 0.19, -t), AMBER, 0.045); [b.disc(*T(-0.22 + 0.147 * k, 0.27 - 0.05 * (k in (0, 3))), 0.075, AMBER, 0.03) for k in range(4)]        # noqa: E731


def _belly(b, seed):
    _bg(b, "#6a1624"); r = np.random.default_rng(seed)
    for j in range(5):
        x = np.linspace(-0.2, b.w + 0.2, 30); y = (j + 0.5) * b.h / 5 + 0.10 * np.sin(2 * math.pi * x / b.w + j); b.fill(np.concatenate([np.stack([x, y + 0.20], 1), np.stack([x, y - 0.20], 1)[::-1]]), "#8c2230", 0.045, "#3c0a18")
    del r


def belly_a(b):
    _belly(b, 1)


def belly_b(b):
    """A puddle of the good stuff."""
    _belly(b, 2); b.fill(smooth([(0.7, 0.9), (0.6, 1.9), (1.4, 2.5), (2.3, 2.2), (2.5, 1.3), (1.8, 0.7)], 8), "#a4d62a", 0.07, INK, shade=("#5c9a20", -90, 0.5, 0.11)); [b.disc(x, y, r, "#d9ff6a", 0.035) for x, y, r in ((1.2, 1.8, 0.15), (1.8, 1.4, 0.10), (2.75, 2.5, 0.11), (0.4, 0.5, 0.09))]


def belly_c(b):
    """A plectrum, a drumstick, a fish."""
    _belly(b, 3); b.limb([(0.5, 0.6), (1.7, 1.2)], [0.13, 0.08], AMBER, 0.045); b.disc(1.74, 1.22, 0.09, AMBER, 0.04); b.fill(smooth([(2.2, 2.5), (2.75, 2.45), (2.45, 1.95)], 7), SKY, 0.05); b.stroke([(0.7, 2.35), (1.6, 2.15)], 0.06, BONE, 0); [b.stroke([(0.85 + 0.18 * k, 2.52 - 0.04 * k), (0.92 + 0.18 * k, 2.08 - 0.04 * k)], 0.045, BONE, 0) for k in range(4)]; b.fill([(1.55, 2.32), (1.95, 2.08), (1.55, 1.98)], BONE, 0.04); b.fill([(0.72, 2.35), (0.45, 2.60), (0.50, 2.15)], BONE, 0.04)


def bite(b):
    """The foyer's floor: black and white tiles that bite each other."""
    n = 2; W = b.w / n
    for j in range(n):
        for i in range(n):
            x, y = i * W, j * W; c, d = (("#f4ecd8", "#241a30"), ("#241a30", "#f4ecd8"))[(i + j) % 2]; b.fill([(x, y), (x + W, y), (x + W, y + W), (x, y + W)], c, 0)
            for k in range(3):
                a0, a1 = x + W * (k + 0.16) / 3, x + W * (k + 0.84) / 3; b.fill([(a0, y), (a1, y), ((a0 + a1) / 2, y + W * 0.27)], d, 0)
            star(b, x + W / 2, y + W * 0.60, W * 0.24, "#ff6a4a" if c != "#241a30" else "#f4ecd8", 0.045)
    b.dots(lambda X, Y: 0.06 + 0 * X, "#8a7a9c", 0.13)


def keys(b):
    """Catwalks are laid with ribs; walk fast and it is a tune."""
    n = 6; H = b.h / n; _bg(b, INK)
    for k in range(n):
        y = (k + 0.5) * H; c, d = (("#efe4ff", "#a08ae0"), ("#c8b0ff", "#7c60d0"))[k % 2]; b.fill([(-0.2, y - H * 0.42), (b.w + 0.2, y - H * 0.40), (b.w + 0.2, y + H * 0.42), (-0.2, y + H * 0.40)], c, 0.04, INK, shade=(d, -90, 0.5, 0.09)); [b.disc(x, y, 0.07, "#4a34b4", 0.03) for x in (0.45, b.w - 0.45)]


def heart(b):
    """The heart of the house. It only beats to what it likes."""
    _bg(b, "#4a34b4"); b.rays(5.75, 5.4, 26, 3.6, 5.7, "#5c44cc", 3, 0.5)
    for q, w, c in (([(5.0, 7.6), (4.7, 9.3), (3.3, 9.9), (2.5, 9.0)], 1.35, "#e84a58"), ([(6.3, 7.6), (6.5, 9.6), (7.7, 10.4), (8.9, 9.7)], 1.45, "#6c8cf0"), ([(7.4, 7.2), (8.6, 8.0), (9.9, 7.7)], 1.15, "#e84a58")):
        b.limb(q, [w, w * 0.95, w * 0.85, w * 0.95][:len(q)], c, 0.20, ink=INK, shade=(WINE if c != "#6c8cf0" else "#2c3ca8", -60, 0.45, 0.22)); e, p = np.array(q[-1]), np.array(q[-2]); d = (e - p) / np.linalg.norm(e - p); b.fill(oval(*(e + d * w * 0.42), w * 0.26, w * 0.48, math.degrees(math.atan2(d[1], d[0]))), INK, 0.12)
    o = smooth([(5.7, 1.0), (3.6, 2.4), (2.3, 4.6), (2.6, 6.8), (4.1, 7.9), (5.7, 7.3), (7.4, 7.9), (8.9, 6.7), (8.9, 4.6), (7.7, 2.5)], 10); b.fill(o, "#f0385c", 0.22, INK, shade=(WINE, -50, 0.48, 0.24)); b.stroke(smooth([(6.9, 7.4), (6.4, 5.9), (6.9, 4.9), (6.5, 3.6)], 8, False), [0.24, 0.08], "#6c8cf0", 0.4); b.stroke(smooth([(6.5, 5.9), (7.6, 5.4), (7.9, 4.5)], 8, False), [0.16, 0.06], "#6c8cf0", 0.4)
    for s in (-1, 1):                                                        # eyes shut, headphones on
        b.stroke(oval(5.5 + s * 1.25, 5.35, 0.62, a0=195, a1=345), 0.17, INK, 0.1); [b.stroke([(5.5 + s * 1.25 + 0.60 * math.cos(a), 5.35 + 0.60 * math.sin(a)), (5.5 + s * 1.25 + 0.88 * math.cos(a), 5.35 + 0.88 * math.sin(a))], [0.10, 0.05], INK, 0) for a in np.radians((215, 245, 275, 305))]
        b.fill(smooth([(5.6 + s * 3.0, 6.7), (5.6 + s * 3.85, 6.5), (5.6 + s * 4.05, 5.2), (5.6 + s * 3.7, 4.1), (5.6 + s * 2.9, 4.1), (5.6 + s * 2.7, 5.4)], 8), AMBER, 0.18, INK, shade=(ORANGE, -60, 0.5, 0.2)); b.disc(5.6 + s * 3.45, 5.35, 0.42, INK, 0.08)
    b.stroke(oval(5.6, 5.9, 3.75, 3.0, a0=18, a1=162), 0.55, INK, 0); b.stroke(oval(5.6, 5.9, 3.75, 3.0, a0=18, a1=162), 0.30, AMBER, 0); grin(b, 5.5, 4.05, 1.9, 0.8, 6, line=0.12, gold=GOLD); [b.disc(5.5 + s * 1.95, 4.35, 0.36, "#ff86a4", 0) for s in (-1, 1)]
    b.fill([(3.2, 3.05), (4.7, 2.05), (5.0, 2.50), (3.5, 3.50)], BONE, 0.10); b.fill([(3.80, 2.88), (4.2, 2.60), (4.42, 2.92), (4.02, 3.20)], "#e8b080", 0.06)
    for x, y, t in ((1.3, 7.7, 10), (1.0, 3.4, -12), (10.2, 3.2, 14), (10.3, 6.0, -8)):      # notes
        a = math.radians(t); b.disc(x, y, 0.40, ACID, 0.10, ry=0.30, turn=20 + t); b.stroke([(x + 0.36, y + 0.08), (x + 0.36 - 1.5 * math.sin(a), y + 1.5 * math.cos(a))], 0.13, INK, 0); b.stroke([(x + 0.36 - 1.5 * math.sin(a), y + 1.5 * math.cos(a)), (x + 0.95 - 1.5 * math.sin(a), y + 1.12)], [0.24, 0.08], INK, 0)


def roof_w(b):
    """Rings over your head."""
    _bg(b, FERN); n = 2; H = b.h / n; x = np.linspace(-0.2, b.w + 0.2, 40)
    for j in range(-1, n + 1):
        y = (j + 0.5) * H + 0.08 * np.sin(2 * math.pi * x / b.w + j % n); b.fill(np.concatenate([np.stack([x, y + H * 0.42], 1), np.stack([x, y - H * 0.42], 1)[::-1]]), ("#8cbc30", "#7aa82a")[j % 2], 0.10, INK, shade=(MOSS, -90, 0.5, 0.16)); b.stroke(np.stack([x, y + H * 0.2], 1), 0.06, "#c8ec5c", 0.6)


def roof_e(b):
    _bg(b, COCOA); n = 2; H = b.h / n; x = np.linspace(-0.2, b.w + 0.2, 40)
    for j in range(-1, n + 1):
        y = (j + 0.5) * H + 0.12 * np.sin(4 * math.pi * x / b.w + 2 * (j % n)); b.fill(np.concatenate([np.stack([x, y + H * 0.42], 1), np.stack([x, y - H * 0.42], 1)[::-1]]), ("#d8782a", "#c2641f")[j % 2], 0.10, INK, shade=("#8c3c16", -90, 0.5, 0.16)); b.stroke(np.stack([x, y + H * 0.2], 1), 0.06, "#ffbe60", 0.6)


def ball(b):
    """White of an eye, with too little sleep."""
    _bg(b, "#fff6e0"); r = np.random.default_rng(6)
    for k in range(9):
        x = (k + 0.5) * b.w / 9; b.stroke(smooth([(x, 0), (x + r.uniform(-0.1, 0.1), 0.22), (x + r.uniform(-0.12, 0.12), 0.45)], 5, False), [0.045, 0.012], RED, 0.3); b.stroke(smooth([(x + 0.1, 1.0), (x + 0.1 + r.uniform(-0.1, 0.1), 0.80), (x + 0.1, 0.62)], 5, False), [0.045, 0.012], RED, 0.3)


def skin(b):
    _bg(b, "#ff9e7c"); b.dots(lambda X, Y: np.clip(1 - Y / 1.4, 0, 1) * 0.7, "#d85c3c", 0.10)


def _flat(c, b):
    _bg(b, c)


# name: width m, height m, picture, paper, pixels a meter
W_ = {"fold": (6.6, 9.4, fold, FERN, 40), "guts": (6.6, 9.4, guts, COCOA, 40), "gum": (6.6, 1.0, gum, INK, 44), "ribbon_a": (8.0, 1.6, ribbon_a, INK, 86), "ribbon_b": (6.4, 1.6, ribbon_b, INK, 86), "choir": (6.6, 5.4, choir, MOSS, 44), "stomach": (5.4, 6.8, stomach, MAROON, 42),
      "acid": (8.0, 2.67, acid, MAROON, 62), "molars": (5.0, 2.5, molars, SEA, 56), "palate": (5.0, 2.5, palate, TEAL, 40), "rib": (12.0, 5.78, rib, PLUM, 36), "vertebra": (5.33, 5.78, vertebra, PLUM, 42), "brick": (3.0, 3.0, brick, INK, 48), "heart": (11.5, 11.5, heart, PLUM, 34),
      "roof_w": (6.4, 3.4, roof_w, FERN, 34), "roof_e": (6.4, 3.4, roof_e, COCOA, 34)}
W_.update({"p%d" % k: (3.7, 3.7, f, BONE, 40) for k, f in enumerate((p_diva, p_yeti, p_magic, p_clown, p_dark, p_snake, p_vamp))}); W_.update({"m%d" % k: (3.4, 2.2, f, BONE, 98) for k, f in enumerate((m_diva, m_yeti, m_magic, m_clown, m_dark, m_gorgon, m_vamp))})
W_.update(rack_a=(3.9, 2.1, rack_a, INK, 100), rack_b=(3.9, 2.1, rack_b, INK, 100), ear=(5.0, 7.0, ear, TEAL, 51), nose=(5.0, 7.0, nose, SKY, 51), foot=(5.0, 7.0, foot, PINK, 51), mouth=(5.0, 7.0, mouth, AMBER, 51), low_a=(2.7, 0.54, low_a, PLUM, 116), low_b=(2.7, 0.54, low_b, PLUM, 116), case_a=(2.6, 2.0, case_a, TEAL, 74), case_b=(2.6, 2.0, case_b, ORANGE, 74),
          case_c=(2.6, 2.0, case_c, VIOLET, 74), case_top=(2.5, 2.5, case_top, BONE, 52), amp_a=(2.6, 1.5, amp_a, INK, 96), amp_b=(2.6, 1.5, amp_b, INK, 96), sofa=(5.2, 1.45, sofa, TEAL, 78), tongue=(6.0, 6.75, tongue, FERN, 40), fork=(9.0, 10.1, fork, FERN, 34), tip=(6.0, 3.4, tip, FERN, 40), tongue_e=(6.0, 6.75, tongue_e, COCOA, 40), fork_e=(9.0, 10.1, fork_e, COCOA, 34), tip_e=(6.0, 3.4, tip_e, COCOA, 40), wet=(3.2, 3.4, wet, FERN, 44), shop_a=(3.2, 3.4, shop_a, COCOA, 44),
          shop_b=(3.2, 3.4, shop_b, COCOA, 44), shop_c=(3.2, 3.4, shop_c, COCOA, 44), belly_a=(3.1, 3.1, belly_a, MAROON, 44), belly_b=(3.1, 3.1, belly_b, MAROON, 44), belly_c=(3.1, 3.1, belly_c, MAROON, 44), bite=(3.3, 3.3, bite, BONE, 60), keys=(4.0, 4.0, keys, INK, 44), ball=(2.0, 1.0, ball, BONE, 64), skin=(1.6, 1.6, skin, BONE, 48))
W_.update({"c_" + n: (0.5, 0.5, functools.partial(_flat, c), c, 24) for n, c in dict(ink=INK, bone=BONE, white="#ffffff", pink=PINK, hot=HOT, lime=LIME, orange=ORANGE, red=RED, wood="#8a4826", dark="#241832", gold=GOLD).items()})
SHEET = Sheet([("page", 2048, 2048)], W_, pad=4)


def uv(n, u, v):
    return SHEET.uv(n, np.asarray(u, float), np.asarray(v, float))


def page(workers=5):
    return SHEET.paint("page", workers)


if __name__ == "__main__":
    a = page(); Image.fromarray((np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8)).save(sys.argv[1], quality=92); print("page used", SHEET.used, "of 2048 rows; %d pictures; ink %.2f Mpx" % (len(W_), sum(q[3] * q[4] for q in SHEET.at.values()) / 1e6))
