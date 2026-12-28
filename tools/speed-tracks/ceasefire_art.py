"""Painted pictures for CEASEFIRE, all drawn here: the crowd, tanks with faces, the band, bills, balloons, camouflage in silly colors, the sky.
House rules: ink outline, few flat colors, wear. No words, no numbers, no flags, uniforms or emblems. White flags are underpants."""
import hashlib
import inspect
import math
import multiprocessing
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

from star_jar_art import Sheet, _col, _lay, _screen, _steps, arc, bleed, spiky, teeth  # noqa: F401
from mapforge import noise as nz, texgen as tg

INK, CREAM, TOMATO, CORAL, MUSTARD, OLIVE, KHAKI, MINT, TEAL, PINE, NAVY, FLAMINGO, AQUA, PLUM = (
    "#17121f", "#fff0cf", "#f2402e", "#ff8061", "#ffb51f", "#8f9c38", "#cdb671", "#86e8c6", "#13988c", "#0c4a50", "#26306e", "#ff9fb8", "#2fd0e6", "#5c2450")
PM, SIZE = 100.0, 2048
TWO = 2 * math.pi


def rev(fn):
    """Changes when a picture's code changes, so the texture cache cannot serve an old one."""
    src = open(__file__).read(); mark = "# what the front " + "is made of"
    return hashlib.sha1((src.split(mark)[0] if fn is pictures else inspect.getsource(fn)).encode()).hexdigest()[:10]


def ell(s, x, y, rx, ry, fill, w=0.02, turn=0.0):
    s.oval(x, y, rx, ry, fill, INK, w, turn=turn)


def googly(s, x, y, r, look=(0.0, 0.0), lid=None, ink=0.10, iris=None):
    """A glued-on eye: white disc, big loose pupil. lid: (color, how far shut 0..1)."""
    s.oval(x, y, r, r, INK); s.oval(x, y, r * (1 - ink * 1.6), r * (1 - ink * 1.6), CREAM); px, py = x + look[0] * r * 0.42, y + look[1] * r * 0.42
    if iris:
        s.oval(px, py, r * 0.58, r * 0.58, iris)
    s.oval(px, py, r * 0.42, r * 0.42, INK); s.oval(px - r * 0.14, py - r * 0.16, r * 0.13, r * 0.13, CREAM)
    if lid:
        col, k = lid; q = np.radians(np.linspace(180, 360, 30)); yy = y - r + 2 * r * k; p = [(x + r * 0.98 * math.cos(a), y + r * 0.98 * math.sin(a)) for a in q if y + r * 0.98 * math.sin(a) <= yy]
        if len(p) > 2:
            s.poly(p, col, None); s.line([p[0], p[-1]], INK, r * 0.07)
        s.line(arc(x, y, r * 0.93, r * 0.93, 0, 360, 60), INK, r * ink * 0.75)


def grin(s, x, y, w, h, n, col=CREAM, back=PLUM, tongue=None, ink=0.012, gap=-1):
    """An open laugh: half moon, a row of big upper teeth, one may be missing, a tongue."""
    top = arc(x, y, w / 2, h * 0.10, 180, 360, 24)[::-1]; bot = arc(x, y, w / 2, h, 0, 180, 40); s.poly(np.concatenate([arc(x, y, w / 2, h, 0, 180, 40), [(x - w / 2, y)]]), back, INK, ink * 2)
    if tongue:
        s.poly(np.concatenate([arc(x, y + h * 0.86, w * 0.26, h * 0.34, 180, 360, 24), arc(x, y, w * 0.47, h * 0.93, 55, 125, 24)]), tongue)
    for k in range(n):
        if k == gap:
            continue
        a, b = x - w * 0.45 + w * 0.90 * k / n, x - w * 0.45 + w * 0.90 * (k + 1) / n; m = ((a + b) / 2 - x) / (w / 2); d = h * 0.42 * math.sqrt(max(0.05, 1 - m * m)) + h * 0.05; s.poly([(a, y), (b, y), (b, y + d), (a, y + d)], col, INK, ink * 0.9)
    s.line([(x - w / 2, y), (x + w / 2, y)], INK, ink); del top, bot


def flower(s, x, y, r, petals, heart, n=8, turn=0.0, ink=0.012):
    for k in range(n):
        q = turn + TWO * k / n; s.oval(x + r * 0.62 * math.cos(q), y + r * 0.62 * math.sin(q), r * 0.40, r * 0.24, petals, INK, ink, turn=q)
    s.oval(x, y, r * 0.30, r * 0.30, heart, INK, ink)


def guitar(s, x, y, k, col, turn=0.0, ink=0.010):
    """A small electric guitar round (x, y), k = body length."""
    c, n = math.cos(turn), math.sin(turn); at = lambda p: [(x + (a * c - b * n) * k, y + (a * n + b * c) * k) for a, b in p]  # noqa: E731
    s.line(at([(0.2, 0), (1.45, 0)]), INK, 0.10 * k); s.line(at([(0.2, 0), (1.42, 0)]), KHAKI, 0.055 * k); s.poly(at([(1.36, -0.13), (1.72, -0.16), (1.66, 0.12), (1.36, 0.12)]), col, INK, ink * 1.4)
    s.poly(at([(0.52, -0.22), (0.30, -0.12), (0.05, -0.24), (-0.32, -0.34), (-0.48, -0.10), (-0.44, 0.20), (-0.22, 0.36), (0.06, 0.24), (0.30, 0.14), (0.58, 0.28), (0.44, 0.0)]), col, INK, ink * 2); s.poly(at([(-0.18, -0.10), (0.16, -0.10), (0.16, 0.10), (-0.18, 0.10)]), INK)


HAIR = (TOMATO, MUSTARD, AQUA, CREAM, TEAL, FLAMINGO)
SKIN = (MINT, KHAKI, CORAL, FLAMINGO, "#b7a3e8", "#f0d9a8")


def fan(s, x, y, r, i, g, up=True):
    """One guest: a round head, a hairdo, a shout, an arm with something in it."""
    skin, hair = SKIN[i % 6], HAIR[(i * 5 + 2) % 6]; ink = r * 0.11; body = (NAVY, PLUM, TEAL, TOMATO, OLIVE)[i % 5]
    s.poly([(x - r * 1.35, y + r * 4), (x - r * 1.15, y + r * 1.25), (x - r * 0.4, y + r * 0.8), (x + r * 0.4, y + r * 0.8), (x + r * 1.15, y + r * 1.25), (x + r * 1.35, y + r * 4)], body, INK, ink * 1.8); kind = g.integers(6); sg = 1 if g.random() < 0.5 else -1
    if up:
        hx, hy = x + sg * r * 1.55, y - r * g.uniform(1.2, 2.0); s.line([(x + sg * r * 1.0, y + r * 1.5), (hx, hy)], INK, r * 0.36); s.line([(x + sg * r * 1.0, y + r * 1.5), (hx, hy)], skin, r * 0.22)
        if kind == 0:
            guitar(s, hx, hy - r * 0.1, r * 1.5, hair, -1.2 * sg if sg > 0 else -1.9, r * 0.05)
        elif kind == 1:
            flower(s, hx, hy - r * 0.6, r * 0.95, CREAM, MUSTARD, 7, 0.2, r * 0.06)
        elif kind == 2:
            s.line([(hx, hy + r * 0.3), (hx, hy - r * 1.7)], INK, r * 0.10); s.poly([(hx, hy - r * 1.7), (hx + sg * r * 1.7, hy - r * 1.6), (hx + sg * r * 1.6, hy - r * 1.0), (hx + sg * r * 1.05, hy - r * 0.55), (hx + sg * r * 0.85, hy - r * 0.95), (hx + sg * r * 0.6, hy - r * 0.55), (hx, hy - r * 1.0)], CREAM, INK, r * 0.12)
        else:
            s.oval(hx, hy, r * 0.42, r * 0.42, skin, INK, ink * 1.2)
    s.oval(x, y, r, r * 1.05, skin, INK, ink * 2)
    if i % 4 == 0:
        for j in range(5):
            q = math.radians(-150 + 30 * j); s.poly([(x + r * 0.95 * math.cos(q - 0.22), y + r * 0.95 * math.sin(q - 0.22)), (x + r * 0.95 * math.cos(q + 0.22), y + r * 0.95 * math.sin(q + 0.22)), (x + r * 1.8 * math.cos(q), y + r * 1.9 * math.sin(q))], hair, INK, ink)
    elif i % 4 == 1:
        for j in range(6):
            q = math.radians(-172 + 33 * j); s.oval(x + r * 0.92 * math.cos(q), y + r * 0.92 * math.sin(q), r * 0.42, r * 0.42, hair, INK, ink)
    elif i % 4 == 2:
        s.poly(np.concatenate([arc(x, y - r * 0.35, r * 1.02, r * 0.95, 180, 360, 20)]), "#b9c0c8", INK, ink * 1.4); [s.oval(x + dx * r, y - r * 0.75, r * 0.08, r * 0.08, INK) for dx in (-0.5, -0.17, 0.17, 0.5)]
    else:
        s.poly([(x - r * 0.8, y - r * 0.62), (x + r * 0.8, y - r * 0.62), (x + r * 0.15, y - r * 2.1)], hair, INK, ink * 1.4); s.oval(x + r * 0.15, y - r * 2.1, r * 0.22, r * 0.22, CREAM, INK, ink)
    for e in (-1, 1):
        s.oval(x + e * r * 0.38, y - r * 0.12, r * 0.24, r * 0.28, CREAM, INK, ink * 0.8); s.oval(x + e * r * 0.38 + r * 0.05, y - r * 0.10, r * 0.10, r * 0.12, INK)
    s.poly(np.concatenate([arc(x, y + r * 0.32, r * 0.46, r * 0.46, 0, 180, 14)]), PLUM, INK, ink); s.box(x - r * 0.32, y + r * 0.32, r * 0.64, r * 0.13, 0.0, CREAM)


# ------------------------------------------------------------------------------------------------ the picture sheet
def crowd(w, h):
    """The guests, two rows behind a wall of sandbags."""
    s = Sheet(w, h, ss=2); H = h / w; g = np.random.default_rng(4)
    for row, (y0, r, n) in enumerate(((0.50, 0.0125, 25), (0.66, 0.0150, 21))):
        for k in range(n):
            fan(s, (k + 0.5 * row + 0.25 + g.uniform(-0.1, 0.1)) / n, H * y0 + g.uniform(-0.006, 0.006), r, int(g.integers(60)), g)
    for row in range(2):
        for k in range(23):
            x = (k + 0.5 * (row % 2)) / 22; s.box(x - 0.0235, H * (0.80 + row * 0.095), 0.047, H * 0.115, 0.010, KHAKI if (k * 3 + row) % 5 else FLAMINGO, INK, 0.0030); s.line([(x - 0.008, H * (0.835 + row * 0.095)), (x + 0.010, H * (0.838 + row * 0.095))], INK, 0.0009)
    return s.done()


def tankface(w, h, k):
    """The front of a tank that has not been told it is a tank."""
    s = Sheet(w, h); H = h / w; col = (CORAL, MUSTARD, MINT)[k]
    for sg in (-1, 1):
        googly(s, 0.5 + sg * 0.215, H * 0.33, 0.128, (-sg * 0.5 if k == 1 else 0.4, 0.3), (col, (0.18, 0.05, 0.42)[k])); s.line([(0.5 + sg * 0.34, H * (0.02 if k != 1 else 0.10)), (0.5 + sg * 0.11, H * (0.08 if k != 1 else 0.02))], INK, 0.020, 0.012)
    grin(s, 0.5, H * 0.60, 0.62, H * 0.34, 7, CREAM, PLUM, TOMATO if k != 2 else FLAMINGO, 0.011, 2 if k == 0 else 4 if k == 2 else -1)
    for sg in (-1, 1):
        s.oval(0.5 + sg * 0.39, H * 0.66, 0.055, 0.040, FLAMINGO if k != 0 else TOMATO)
    return s.done()


def missile(w, h):
    """It was going somewhere once. Now it holds a balloon and sleeps."""
    s = Sheet(w, h); H = h / w
    for sg in (-1, 1):
        s.line(arc(0.5 + sg * 0.21, H * 0.38, 0.11, 0.075, 5, 175), INK, 0.020); s.oval(0.5 + sg * 0.33, H * 0.57, 0.085, 0.055, CORAL)
        for j in (-1, 0, 1):
            s.line([(0.5 + sg * 0.21 + j * 0.07, H * 0.38 + 0.070 - 0.02 * abs(j)), (0.5 + sg * 0.21 + j * 0.10, H * 0.38 + 0.125 - 0.03 * abs(j))], INK, 0.009)
    s.poly(np.concatenate([arc(0.5, H * 0.60, 0.17, 0.15, 0, 180), [(0.33, H * 0.60)]]), PLUM, INK, 0.028); s.poly([(0.52, H * 0.66), (0.62, H * 0.64), (0.63, H * 0.86), (0.575, H * 0.90), (0.52, H * 0.86)], TOMATO, INK, 0.020); s.line([(0.575, H * 0.70), (0.578, H * 0.82)], PLUM, 0.007)
    return s.done()


def whale(w, h, k):
    """The face of a barrage balloon that floats asleep."""
    s = Sheet(w, h); H = h / w
    for sg in (-1, 1):
        if k == 0:
            s.line(arc(0.5 + sg * 0.27, H * 0.33, 0.10, 0.065, 10, 170), INK, 0.016)
        else:
            googly(s, 0.5 + sg * 0.27, H * 0.34, 0.105, (0, 0.5), ((AQUA, CORAL)[k - 1], 0.55))
        s.oval(0.5 + sg * 0.36, H * 0.58, 0.07, 0.045, TOMATO)
    x = np.linspace(-0.27, 0.27, 40); s.line(np.stack([0.5 + x, H * 0.60 + 0.10 * (1 - (x / 0.27) ** 2)], 1), INK, 0.017)
    if k == 0:
        s.oval(0.64, H * 0.72, 0.085, 0.085, CREAM, INK, 0.018); s.line(arc(0.64, H * 0.72, 0.055, 0.055, 190, 260), AQUA, 0.010)
    else:
        for j in range(5):
            s.poly([(0.36 + j * 0.056, H * 0.62 + 0.090), (0.40 + j * 0.056, H * 0.62 + 0.090), (0.38 + j * 0.056, H * 0.62 + 0.045)], CREAM, INK, 0.010)
    s.line([(0.5 - 0.10, H * 0.10), (0.5 + 0.02, H * 0.06)], CREAM, 0.012); return s.done()


def tailface(w, h):
    """The laughing back door of the bomber: the hole is the mouth (center 0.5, 0.60, radius 0.30)."""
    s = Sheet(w, h, ss=2); H = h / w; cx, cy, R = 0.5, 0.60, 0.300
    s.oval(cx, 0.53, 0.485, 0.475, INK); s.oval(cx, 0.53, 0.462, 0.452, CORAL)
    for k in range(26):
        q = k * 2.39996; r = 0.45 * math.sqrt((k + 0.5) / 26); x, y = cx + r * math.cos(q), 0.53 + r * math.sin(q)
        if math.hypot(x - cx, y - cy) > R + 0.05:
            s.oval(x, y, 0.030, 0.030, CREAM)
    for sg in (-1, 1):
        googly(s, cx + sg * 0.165, 0.205, 0.135, (sg * 0.35, 0.55), None, 0.09, AQUA); s.line(arc(cx + sg * 0.175, 0.070, 0.12, 0.05, 200, 340), INK, 0.020)
        s.oval(cx + sg * 0.395, 0.46, 0.055, 0.045, TOMATO)
    s.oval(cx, cy, R + 0.036, R + 0.036, INK); s.oval(cx, cy, R + 0.020, R + 0.020, TOMATO); s.oval(cx, cy, R - 0.010, R - 0.010, INK)
    a = np.asarray(s.im).copy(); yy, xx = np.mgrid[0:a.shape[0], 0:a.shape[1]] / float(s.k); a[np.hypot(xx - cx, yy - cy) < R - 0.026] = 0; s.im = Image.fromarray(a); return s.done()


def poster(w, h, k):
    """Bills on the wall. Pictures only."""
    s = Sheet(w, h, (CREAM, MINT, MUSTARD, CORAL)[k]); H = h / w
    if k == 0:                                                               # a knotted barrel with a daisy in it
        s.dots(0, 0, 1, H, FLAMINGO, 0.055, 0.0, 0.66); a = np.linspace(0, 1, 80); x = 0.5 + 0.30 * np.sin(a * TWO * 1.0) * np.sin(math.pi * a); y = H * 0.92 - a * H * 0.62; s.line(np.stack([x, y], 1), INK, 0.080); s.line(np.stack([x, y], 1), OLIVE, 0.054); s.line([(0.40, H * 0.60), (0.62, H * 0.55)], INK, 0.080); s.line([(0.41, H * 0.60), (0.61, H * 0.55)], OLIVE, 0.054); flower(s, 0.5, H * 0.24, 0.26, CREAM, MUSTARD, 9, 0.1, 0.022)
    elif k == 1:                                                             # a pineapple grenade in a glass
        s.dots(0, 0, 1, H, TEAL, 0.055, 0.66, 0.0); s.poly([(0.10, H * 0.38), (0.90, H * 0.38), (0.54, H * 0.70), (0.54, H * 0.90), (0.74, H * 0.95), (0.26, H * 0.95), (0.46, H * 0.90), (0.46, H * 0.70)], "#d8fbff", INK, 0.034); s.oval(0.46, H * 0.40, 0.17, 0.20, MUSTARD, INK, 0.030)
        for j in range(-2, 3):
            s.line([(0.46 + j * 0.07 - 0.07, H * 0.40 + 0.13), (0.46 + j * 0.07 + 0.07, H * 0.40 - 0.13)], INK, 0.006)
        for j in range(5):
            q = math.radians(-140 + j * 25); s.poly([(0.42, H * 0.27), (0.50, H * 0.27), (0.46 + 0.17 * math.cos(q), H * 0.25 + 0.20 * math.sin(q))], TEAL, INK, 0.014)
        s.line([(0.62, H * 0.62), (0.80, H * 0.18)], INK, 0.012); s.poly(np.concatenate([arc(0.80, H * 0.20, 0.17, 0.12, 180, 360, 16)]), TOMATO, INK, 0.024)
    elif k == 2:                                                             # a boot that kicks a guitar solo
        for j in range(12):
            q0, q1 = TWO * j / 12, TWO * (j + 0.5) / 12; s.poly([(0.5, H * 0.5), (0.5 + 1.3 * math.cos(q0), H * 0.5 + 1.3 * math.sin(q0)), (0.5 + 1.3 * math.cos(q1), H * 0.5 + 1.3 * math.sin(q1))], CORAL)
        s.poly([(0.26, H * 0.16), (0.60, H * 0.16), (0.60, H * 0.50), (0.88, H * 0.60), (0.92, H * 0.72), (0.24, H * 0.72)], NAVY, INK, 0.036); s.box(0.21, H * 0.71, 0.73, 0.09, 0.03, CREAM, INK, 0.030); [s.line([(0.42, H * (0.24 + j * 0.075)), (0.62, H * (0.22 + j * 0.075))], CREAM, 0.012) for j in range(4)]; flower(s, 0.43, H * 0.10, 0.17, CREAM, TOMATO, 8, 0.0, 0.018)
    else:                                                                    # two tanks in love
        s.dots(0, 0, 1, H, TOMATO, 0.055, 0.0, 0.62)
        for sg in (-1, 1):
            x = 0.5 + sg * 0.25; s.box(x - 0.21, H * 0.62, 0.42, 0.17, 0.08, NAVY, INK, 0.028); [s.oval(x + j * 0.12, H * 0.62 + 0.085, 0.045, 0.045, CREAM, INK, 0.016) for j in (-1, 0, 1)]; s.box(x - 0.15, H * 0.50, 0.30, 0.17, 0.05, (OLIVE, MINT)[sg > 0], INK, 0.028); s.line([(x, H * 0.50), (x + sg * 0.05, H * 0.36), (0.5 + sg * 0.03, H * 0.27)], INK, 0.040); s.line([(x, H * 0.50), (x + sg * 0.05, H * 0.36), (0.5 + sg * 0.03, H * 0.27)], (OLIVE, MINT)[sg > 0], 0.024); s.oval(x, H * 0.555, 0.035, 0.035, CREAM, INK, 0.012); s.oval(x - sg * 0.012, H * 0.555, 0.015, 0.015, INK)
        s.poly([(0.5, H * 0.25), (0.35, H * 0.14), (0.37, H * 0.05), (0.45, H * 0.04), (0.5, H * 0.09), (0.55, H * 0.04), (0.63, H * 0.05), (0.65, H * 0.14)], CREAM, INK, 0.026)
    s.box(0, 0, 1, H, 0.0, None, INK, 0.030); return s.done()


def bandit(w, h, k):
    """The marching band, twenty meters tall: a drummer, a trumpet, a tuba. Skeletons and proud of it."""
    s = Sheet(w, h); H = h / w; col = (TOMATO, MUSTARD, AQUA)[k]; cx = 0.46
    for sg in (-1, 1):
        s.line([(cx + sg * 0.09, H * 0.70), (cx + sg * 0.16, H * 0.84), (cx + sg * 0.11, H * 0.95)], INK, 0.045); s.line([(cx + sg * 0.09, H * 0.70), (cx + sg * 0.16, H * 0.84), (cx + sg * 0.11, H * 0.95)], CREAM, 0.022); s.box(cx + sg * 0.11 - 0.09, H * 0.935, 0.20, 0.075, 0.03, INK)
    s.poly([(cx - 0.17, H * 0.40), (cx + 0.17, H * 0.40), (cx + 0.12, H * 0.72), (cx - 0.12, H * 0.72)], PLUM, INK, 0.028); [s.line([(cx - 0.12, H * (0.45 + 0.055 * j)), (cx + 0.12, H * (0.45 + 0.055 * j))], CREAM, 0.011) for j in range(4)]
    s.oval(cx, H * 0.255, 0.165, 0.150, CREAM, INK, 0.030); s.box(cx - 0.095, H * 0.30, 0.19, 0.095, 0.03, CREAM, INK, 0.024)
    for sg in (-1, 1):
        s.oval(cx + sg * 0.070, H * 0.255, 0.046, 0.054, INK); s.oval(cx + sg * 0.066, H * 0.262, 0.016, 0.018, col)
    s.poly([(cx, H * 0.285), (cx + 0.018, H * 0.31), (cx - 0.018, H * 0.31)], INK); [s.line([(cx - 0.06 + j * 0.04, H * 0.325), (cx - 0.06 + j * 0.04, H * 0.365)], INK, 0.006) for j in range(4)]
    s.poly([(cx - 0.155, H * 0.165), (cx + 0.155, H * 0.165), (cx + 0.18, H * 0.045), (cx - 0.18, H * 0.045)], col, INK, 0.030); s.line([(cx, H * 0.05), (cx + 0.02, H * 0.0)], INK, 0.030); flower(s, cx, H * 0.105, 0.085, CREAM, INK, 7, 0.2, 0.012)
    if k == 0:
        ell(s, cx, H * 0.60, 0.33, 0.33 * 0.86, CREAM, 0.034); s.oval(cx, H * 0.60, 0.25, 0.21, TOMATO, INK, 0.020); s.poly(spiky(cx, H * 0.60, 0.08, 0.17, 9), MUSTARD, INK, 0.016)
        for sg in (-1, 1):
            s.line([(cx + sg * 0.17, H * 0.43), (cx + sg * 0.40, H * 0.36)], INK, 0.040); s.line([(cx + sg * 0.17, H * 0.43), (cx + sg * 0.40, H * 0.36)], CREAM, 0.018); s.line([(cx + sg * 0.42, H * 0.28), (cx + sg * 0.30, H * 0.52)], INK, 0.017); s.oval(cx + sg * 0.29, H * 0.53, 0.055, 0.055, CORAL, INK, 0.018)
    elif k == 1:
        s.line([(cx + 0.05, H * 0.345), (0.80, H * 0.275)], INK, 0.042); s.line([(cx + 0.05, H * 0.345), (0.80, H * 0.275)], MUSTARD, 0.022); s.poly([(0.78, H * 0.255), (0.97, H * 0.165), (0.99, H * 0.345), (0.80, H * 0.295)], MUSTARD, INK, 0.026); s.box(cx + 0.11, H * 0.30, 0.17, 0.10, 0.045, None, INK, 0.022)
        s.line([(cx - 0.17, H * 0.43), (cx - 0.24, H * 0.52), (cx + 0.10, H * 0.40)], INK, 0.040); s.line([(cx - 0.17, H * 0.43), (cx - 0.24, H * 0.52), (cx + 0.10, H * 0.40)], CREAM, 0.018); s.line([(cx + 0.17, H * 0.43), (cx + 0.28, H * 0.40), (cx + 0.24, H * 0.33)], INK, 0.040); s.line([(cx + 0.17, H * 0.43), (cx + 0.28, H * 0.40), (cx + 0.24, H * 0.33)], CREAM, 0.018)
    else:
        q = np.radians(np.linspace(60, 400, 50)); p = np.stack([cx + 0.02 + 0.27 * np.cos(q), H * 0.56 + 0.30 * np.sin(q)], 1); s.line(p, INK, 0.066); s.line(p, MUSTARD, 0.042); s.line([(cx + 0.24, H * 0.50), (cx + 0.31, H * 0.24)], INK, 0.066); s.line([(cx + 0.24, H * 0.50), (cx + 0.31, H * 0.24)], MUSTARD, 0.042); ell(s, cx + 0.32, H * 0.16, 0.20, 0.145, MUSTARD, 0.032, -0.2); s.oval(cx + 0.32, H * 0.16, 0.135, 0.090, PLUM, turn=-0.2); flower(s, cx + 0.33, H * 0.13, 0.09, CREAM, TOMATO, 7, 0, 0.012)
    return s.done()


def boot(w, h):
    """The shoe tongue sticks out, of course. Seen from the front."""
    s = Sheet(w, h); H = h / w
    for sg in (-1, 1):
        googly(s, 0.5 + sg * 0.20, H * 0.30, 0.150, (-sg * 0.2, 0.1), (NAVY, 0.25))
    grin(s, 0.5, H * 0.56, 0.70, H * 0.26, 6, CREAM, INK, TOMATO, 0.013, 4); return s.done()


def jet(w, h):
    """The eye and the bridle of a jet that thinks it is a horse."""
    s = Sheet(w, h); googly(s, 0.40, 0.42, 0.27, (-0.5, 0.1), None, 0.10, MUSTARD); s.line([(0.12, 0.78), (0.90, 0.62)], INK, 0.045); s.line([(0.12, 0.78), (0.90, 0.62)], MUSTARD, 0.022); s.oval(0.86, 0.63, 0.09, 0.09, MUSTARD, INK, 0.034)
    for j in range(3):
        s.line([(0.52 + j * 0.10, 0.16 + 0.05 * j), (0.66 + j * 0.11, 0.04 + 0.05 * j)], INK, 0.020, 0.010)
    return s.done()


def cup(w, h, k):
    """Faces on the tea cups: two old rivals."""
    s = Sheet(w, h); H = h / w
    for sg in (-1, 1):
        if k == 0:
            s.line(arc(0.5 + sg * 0.17, H * 0.36, 0.085, 0.10, 190, 350), INK, 0.020)
        else:
            googly(s, 0.5 + sg * 0.17, H * 0.32, 0.105, (sg * 0.5, 0)); s.line([(0.5 + sg * 0.29, H * 0.10), (0.5 + sg * 0.09, H * 0.05)], INK, 0.018)
    s.poly([(0.5, H * 0.55), (0.60, H * 0.48), (0.74, H * 0.52), (0.88, H * 0.44), (0.80, H * 0.66), (0.62, H * 0.68), (0.5, H * 0.61), (0.38, H * 0.68), (0.20, H * 0.66), (0.12, H * 0.44), (0.26, H * 0.52), (0.40, H * 0.48)], TOMATO if k else INK, INK, 0.016); s.poly(np.concatenate([arc(0.5, H * 0.72, 0.11, 0.09, 0, 180), [(0.39, H * 0.72)]]), PLUM, INK, 0.020); return s.done()


def smiley(w, h, k):
    """Sea mines, drum heads, hubs."""
    s = Sheet(w, h); s.oval(0.5, 0.5, 0.49, 0.49, INK); s.oval(0.5, 0.5, 0.45, 0.45, (MUSTARD, MINT)[k])
    for sg in (-1, 1):
        googly(s, 0.5 + sg * 0.17, 0.38, 0.125, (sg * 0.45, -0.3) if k else (0.3, 0.3))
    grin(s, 0.5, 0.56, 0.56, 0.27, 6, CREAM, PLUM, TOMATO, 0.014, 3 if k else -1); return s.done()


def doveye(w, h):
    s = Sheet(w, h); s.oval(0.5, 0.5, 0.495, 0.495, INK); s.oval(0.5, 0.5, 0.455, 0.455, MUSTARD); s.oval(0.5, 0.5, 0.375, 0.375, INK); s.oval(0.5, 0.5, 0.345, 0.345, CREAM); s.oval(0.56, 0.56, 0.17, 0.17, INK); s.oval(0.50, 0.49, 0.055, 0.055, CREAM)
    for k in range(12):
        q = TWO * k / 12; s.oval(0.5 + 0.415 * math.cos(q), 0.5 + 0.415 * math.sin(q), 0.018, 0.018, INK)
    return s.done()


def mural(w, h, k):
    """What the crowd painted on the wall before they started on it with hammers."""
    s = Sheet(w, h, ss=2); H = h / w; r = np.random.default_rng(30 + k)
    if k == 0:                                                               # an ape who bites a rocket like a banana
        s.oval(0.5, H * 0.52, 0.40, H * 0.47, INK); s.oval(0.5, H * 0.52, 0.382, H * 0.445, NAVY)
        for sg in (-1, 1):
            s.oval(0.5 + sg * 0.375, H * 0.50, 0.075, 0.095, NAVY, INK, 0.018); s.oval(0.5 + sg * 0.375, H * 0.50, 0.040, 0.056, CORAL)
        s.oval(0.5 - 0.115, H * 0.37, 0.145, 0.125, CORAL); s.oval(0.5 + 0.115, H * 0.37, 0.145, 0.125, CORAL); s.oval(0.5, H * 0.68, 0.26, H * 0.25, CORAL, INK, 0.012)
        for sg in (-1, 1):
            googly(s, 0.5 + sg * 0.105, H * 0.36, 0.078, (-sg * 0.2, 0.5), (CORAL, 0.22))
        s.oval(0.475, H * 0.545, 0.012, 0.018, INK); s.oval(0.525, H * 0.545, 0.012, 0.018, INK); grin(s, 0.5, H * 0.63, 0.36, H * 0.22, 8, CREAM, PLUM, TOMATO, 0.008)
        s.poly([(0.10, H * 0.86), (0.60, H * 0.70), (0.66, H * 0.72), (0.66, H * 0.80), (0.62, H * 0.84), (0.13, H * 0.98)], TOMATO, INK, 0.020); s.poly([(0.20, H * 0.835), (0.26, H * 0.815), (0.30, H * 0.925), (0.23, H * 0.945)], CREAM)
    else:                                                                    # a bomb that blows bubble gum
        s.poly(spiky(0.42, H * 0.54, 0.30, 0.41, 17, 0.1), MUSTARD, INK, 0.018); s.oval(0.42, H * 0.56, 0.255, 0.255, NAVY, INK, 0.022); s.line([(0.30, H * 0.36), (0.25, H * 0.56)], AQUA, 0.014, 0.008); s.box(0.36, H * 0.13, 0.12, 0.075, 0.01, PLUM, INK, 0.018); s.line([(0.42, H * 0.14), (0.47, H * 0.05), (0.56, H * 0.06)], INK, 0.012); flower(s, 0.585, H * 0.075, 0.058, CREAM, TOMATO, 8, 0, 0.010)
        for sg in (-1, 1):
            googly(s, 0.42 + sg * 0.095, H * 0.46, 0.080, (0.5, 0.2), (NAVY, 0.30))
        s.oval(0.655, H * 0.66, 0.175, 0.175, FLAMINGO, INK, 0.020); s.line(arc(0.655, H * 0.66, 0.125, 0.125, 200, 265), CREAM, 0.014)
    for _ in range(26):
        x, y = r.uniform(0.02, 0.98), r.uniform(0.04, 0.96) * H; s.oval(x, y, *(np.array([1, 1]) * r.uniform(0.004, 0.011)), (TOMATO, MUSTARD, AQUA, CREAM)[r.integers(4)])
    return s.done()


def board(w, h, k):
    """The big boards of the war room. Somebody has been playing."""
    s = Sheet(w, h, NAVY); H = h / w
    if k == 0:                                                               # snakes and ladders
        for i in range(8):
            for j in range(5):
                if (i + j) % 2:
                    s.box(0.04 + i * 0.115, H * (0.05 + j * 0.18), 0.115, H * 0.18, 0, TEAL)
        for a, b in (((0.20, 0.84), (0.32, 0.30)), ((0.70, 0.90), (0.62, 0.50))):
            d = np.array([0.028, 0.008]); p, q = np.array([a[0], a[1] * H]), np.array([b[0], b[1] * H]); s.line([p - d, q - d], MUSTARD, 0.007); s.line([p + d, q + d], MUSTARD, 0.007); [s.line([p + (q - p) * u - d, p + (q - p) * u + d], MUSTARD, 0.006) for u in np.linspace(0.1, 0.9, 7)]
        u = np.linspace(0, 1, 70); p = np.stack([0.45 + 0.40 * u, H * (0.80 - 0.62 * u) + 0.045 * np.sin(u * 14)], 1); s.line(p, INK, 0.028); s.line(p, TOMATO, 0.019); s.oval(0.86, H * 0.17, 0.045, 0.034, TOMATO, INK, 0.012); s.oval(0.875, H * 0.145, 0.009, 0.009, CREAM)
    elif k == 1:                                                             # noughts and crosses, a draw
        for q in (1 / 3, 2 / 3):
            s.line([(0.5 - 0.30 + 0.60 * q, H * 0.08), (0.5 - 0.30 + 0.60 * q, H * 0.92)], CREAM, 0.012); s.line([(0.20, H * (0.05 + 0.90 * q)), (0.80, H * (0.05 + 0.90 * q))], CREAM, 0.012)
        for i, c in enumerate("xoxxoooxx"):
            x, y = 0.5 + (i % 3 - 1) * 0.20, H * (0.5 + (i // 3 - 1) * 0.30)
            if c == "o":
                s.line(arc(x, y, 0.055, 0.055, 0, 360, 50), AQUA, 0.013)
            else:
                [s.line([(x - 0.05, y - sg * 0.05), (x + 0.05, y + sg * 0.05)], TOMATO, 0.013) for sg in (-1, 1)]
    else:                                                                    # all arrows meet at the ice cream van
        for i in range(9):
            q = TWO * i / 9 + 0.2; a = np.array([0.5 + 0.44 * math.cos(q), H * 0.5 + 0.28 * math.sin(q)]); b = np.array([0.5 + 0.21 * math.cos(q + 0.25), H * 0.5 + 0.16 * math.sin(q + 0.25)]); d = (b - a) / np.linalg.norm(b - a); n = np.array([-d[1], d[0]]); c = (TOMATO, AQUA, MUSTARD)[i % 3]; s.line([a, b], c, 0.011); s.poly([b + d * 0.045, b + n * 0.032, b - n * 0.032], c)
        s.poly([(0.41, H * 0.47), (0.59, H * 0.47), (0.50, H * 0.80)], KHAKI, INK, 0.020); [s.oval(0.5 + dx, H * 0.40 + dy, 0.070, 0.062, c, INK, 0.018) for dx, dy, c in ((-0.050, 0.012, FLAMINGO), (0.050, 0.012, MINT), (0, -0.055, CREAM))]; s.oval(0.5, H * 0.21, 0.020, 0.020, TOMATO, INK, 0.010)
    s.box(0, 0, 1, H, 0, None, CREAM, 0.022); return s.done()


def pants(w, h):
    """The white flag of every side."""
    s = Sheet(w, h); s.poly([(0.05, 0.14), (0.95, 0.10), (0.97, 0.38), (0.90, 0.78), (0.60, 0.84), (0.52, 0.52), (0.44, 0.86), (0.12, 0.82), (0.03, 0.40)], CREAM, INK, 0.040); s.line([(0.06, 0.25), (0.94, 0.21)], TOMATO, 0.018)
    for x, y in ((0.25, 0.42), (0.70, 0.38), (0.22, 0.66), (0.78, 0.62), (0.47, 0.40)):
        s.poly([(x, y + 0.06), (x - 0.06, y), (x - 0.045, y - 0.045), (x, y - 0.015), (x + 0.045, y - 0.045), (x + 0.06, y)], TOMATO)
    return s.done()


def sock(w, h):
    s = Sheet(w, h); H = h / w; s.poly([(0.22, 0.05), (0.72, 0.05), (0.74, H * 0.58), (0.92, H * 0.74), (0.88, H * 0.92), (0.60, H * 0.96), (0.24, H * 0.74)], CREAM, INK, 0.070); [s.line([(0.25, H * y), (0.72, H * y)], TEAL, 0.040) for y in (0.14, 0.26, 0.38)]; s.poly([(0.88, H * 0.76), (0.86, H * 0.90), (0.68, H * 0.93), (0.66, H * 0.84)], TOMATO); return s.done()


def poppies(w, h):
    """A clump of poppies."""
    s = Sheet(w, h); H = h / w; r = np.random.default_rng(5); P = [(0.18, 0.40), (0.40, 0.17), (0.62, 0.36), (0.84, 0.22), (0.30, 0.66), (0.74, 0.62), (0.52, 0.62)]
    for x, y in P:
        p = [(x, y * H), (x + 0.03 * math.sin(9 * x), H * (y + 1) / 2), (0.5 + (x - 0.5) * 0.55, H)]; s.line(p, INK, 0.018); s.line(p, TEAL, 0.009)
    for j in range(7):
        x = 0.14 + j * 0.12; s.poly([(x - 0.035, H), (x + 0.035, H), (x + r.uniform(-0.09, 0.09), H * r.uniform(0.66, 0.80))], TEAL, INK, 0.012)
    for x, y in P:
        for q in (0.3, 1.9, 3.4, 5.0):
            s.oval(x + 0.060 * math.cos(q), y * H + 0.050 * math.sin(q), 0.078, 0.066, TOMATO, INK, 0.018, turn=q)
        s.oval(x, y * H, 0.034, 0.030, INK); s.oval(x - 0.01, y * H - 0.01, 0.010, 0.010, MUSTARD)
    return s.done()


def daisies(w, h):
    s = Sheet(w, h); H = h / w; P = [(0.26, 0.24), (0.72, 0.18), (0.50, 0.52), (0.86, 0.56), (0.14, 0.60)]
    for x, y in P:
        p = [(x, y * H), (0.5 + (x - 0.5) * 0.6, H)]; s.line(p, INK, 0.018); s.line(p, TEAL, 0.009)
    for i, (x, y) in enumerate(P):
        flower(s, x, y * H, 0.17, CREAM, (MUSTARD, CORAL)[i % 2], 9, 0.3 * i, 0.012)
    return s.done()


def flamingo(w, h):
    """An inflatable, the size of a bus."""
    s = Sheet(w, h); H = h / w; ell(s, 0.54, H * 0.80, 0.42, 0.155, FLAMINGO, 0.034); ell(s, 0.56, H * 0.76, 0.24, 0.070, PLUM, 0.022); p = [(0.30, H * 0.74), (0.14, H * 0.52), (0.28, H * 0.34), (0.36, H * 0.20)]; q = np.linspace(0, 1, 40); b = lambda u: (1 - u) ** 3 * np.array(p[0]) + 3 * u * (1 - u) ** 2 * np.array(p[1]) * [0.4, 1] + 3 * u * u * (1 - u) * np.array(p[2]) * [1.6, 1] + u ** 3 * np.array(p[3]); c = np.array([b(u) for u in q]); s.line(c, INK, 0.095); s.line(c, FLAMINGO, 0.068)  # noqa: E731
    ell(s, 0.35, H * 0.19, 0.115, 0.100, FLAMINGO, 0.030); s.poly([(0.27, H * 0.15), (0.10, H * 0.24), (0.17, H * 0.33), (0.29, H * 0.23)], CREAM, INK, 0.026); s.poly([(0.135, H * 0.225), (0.10, H * 0.24), (0.17, H * 0.33), (0.20, H * 0.295)], INK); s.box(0.27, H * 0.125, 0.19, 0.065, 0.03, INK); s.line([(0.31, H * 0.16), (0.34, H * 0.135)], CREAM, 0.008); s.poly([(0.80, H * 0.72), (0.98, H * 0.52), (0.95, H * 0.76)], CORAL, INK, 0.028); return s.done()


def duck(w, h):
    s = Sheet(w, h); H = h / w; s.poly(np.concatenate([arc(0.54, H * 0.66, 0.40, 0.27, 0, 180, 30), [(0.14, H * 0.62), (0.34, H * 0.55), (0.70, H * 0.58), (0.98, H * 0.42)]]), MUSTARD, INK, 0.036); ell(s, 0.33, H * 0.33, 0.215, 0.205, MUSTARD, 0.036); s.poly([(0.17, H * 0.32), (0.00, H * 0.36), (0.02, H * 0.44), (0.20, H * 0.45)], TOMATO, INK, 0.028); googly(s, 0.34, H * 0.27, 0.080, (-0.4, 0)); s.line(arc(0.64, H * 0.66, 0.15, 0.10, 20, 200), INK, 0.014); return s.done()


def bunting(w, h):
    """Pennants on a string, some of them socks."""
    s = Sheet(w, h, ss=2); H = h / w; n = 22; C = (TOMATO, CREAM, MUSTARD, AQUA, FLAMINGO, CREAM, TEAL); s.line([(0, H * 0.10), (1, H * 0.10)], INK, 0.0028)
    for k in range(n):
        x = (k + 0.5) / n; s.poly([(x - 0.017, H * 0.08), (x + 0.017, H * 0.08), (x + 0.002, H * 0.92)], C[k % 7], INK, 0.0042)
    return s.done()


def wire(w, h):
    """Barbed wire that somebody has knitted flowers into."""
    s = Sheet(w, h, ss=2); H = h / w
    for f, p in ((9, 0.0), (9, math.pi)):
        x = np.linspace(0, 1, 260); s.line(np.stack([x, H * (0.50 + 0.24 * np.sin(x * TWO * f + p))], 1), NAVY, 0.0030)
    for k in range(18):
        x = (k + 0.5) / 18; y = H * (0.50 + 0.10 * math.sin(x * TWO * 9))
        [s.line([(x - 0.006, y - sg * 0.010), (x + 0.006, y + sg * 0.010)], NAVY, 0.0018) for sg in (-1, 1)] if k % 2 else flower(s, x, y, 0.024, (CREAM, FLAMINGO, MUSTARD)[k // 2 % 3], TOMATO, 7, 0.3 * k, 0.0026)
    return s.done()


def arrow(w, h):
    """This way: a fat hand-painted arrow with a wobble."""
    s = Sheet(w, h); H = h / w; s.box(0.01, 0.01, 0.98, H - 0.02, 0.05, CREAM, INK, 0.028)
    for k in range(3):
        x = 0.09 + k * 0.29; s.poly([(x, 0.13 * H), (x + 0.13, 0.15 * H), (x + 0.27, H * 0.51), (x + 0.11, 0.87 * H), (x - 0.01, 0.85 * H), (x + 0.12, H * 0.50)], (TOMATO, TEAL, TOMATO)[k], INK, 0.018)
    return s.done()


def tread(w, h):
    """Tank track, laid out flat: links with rubber teeth."""
    s = Sheet(w, h, INK, ss=2); H = h / w; n = 16
    for k in range(n):
        x = k / n; s.box(x + 0.0035, H * 0.09, 1 / n - 0.007, H * 0.82, 0.004, "#7d8290" if k % 2 else "#969ba8"); s.box(x + 0.012, H * 0.22, 1 / n - 0.024, H * 0.20, 0.003, "#4a4c5c"); s.box(x + 0.012, H * 0.58, 1 / n - 0.024, H * 0.20, 0.003, "#4a4c5c")
    return s.done()


def wheel(w, h):
    s = Sheet(w, h); s.oval(0.5, 0.5, 0.495, 0.495, INK); s.oval(0.5, 0.5, 0.40, 0.40, MUSTARD); s.oval(0.5, 0.5, 0.30, 0.30, INK); s.oval(0.5, 0.5, 0.265, 0.265, CREAM); [s.oval(0.5 + 0.18 * math.cos(TWO * k / 6), 0.5 + 0.18 * math.sin(TWO * k / 6), 0.038, 0.038, INK) for k in range(6)]; s.oval(0.5, 0.5, 0.085, 0.085, TOMATO, INK, 0.030); return s.done()


def bubble(w, h):
    """One fat soda bubble: ink ring, a shine, a small one beside it."""
    s = Sheet(w, h); s.oval(0.44, 0.56, 0.42, 0.42, INK); s.oval(0.44, 0.56, 0.355, 0.355, "#ffd98f"); s.oval(0.47, 0.60, 0.27, 0.27, "#ffc05a"); s.poly(arc(0.44, 0.56, 0.27, 0.27, 190, 262, 20).tolist() + arc(0.44, 0.56, 0.17, 0.17, 190, 262, 20)[::-1].tolist(), "#fffaf0"); s.oval(0.85, 0.16, 0.13, 0.13, INK); s.oval(0.85, 0.16, 0.085, 0.085, "#ffe6b0"); return s.done()


def bricks(w, h):
    """The torn edge of the wall: rods, crumbs, dust."""
    s = Sheet(w, h); H = h / w; r = np.random.default_rng(9); q = np.linspace(0, TWO, 41)[:-1]; R0 = 0.335 + 0.0 * q; R1 = 0.425 + 0.055 * r.uniform(-1, 1, 40); inner = np.stack([0.5 + R0 * np.cos(q), 0.5 + R0 * np.sin(q)], 1)
    for k in range(18):
        a = TWO * (k + r.uniform(-0.2, 0.2)) / 18; s.line([(0.5 + 0.44 * math.cos(a), 0.5 + 0.44 * math.sin(a)), (0.5 + 0.34 * math.cos(a + 0.03), 0.5 + 0.34 * math.sin(a + 0.03)), (0.5 + 0.30 * math.cos(a + 0.10), 0.5 + 0.30 * math.sin(a + 0.10))], TOMATO, 0.006)
    s.poly(np.stack([0.5 + (R1 + 0.030) * np.cos(q), 0.5 + (R1 + 0.030) * np.sin(q)], 1), INK); s.poly(np.stack([0.5 + R1 * np.cos(q), 0.5 + R1 * np.sin(q)], 1), "#d8c3b4")
    for k in range(40):
        a = q[k]; s.poly([(0.5 + 0.345 * math.cos(a), 0.5 + 0.345 * math.sin(a)), (0.5 + 0.345 * math.cos(a + 0.14), 0.5 + 0.345 * math.sin(a + 0.14)), (0.5 + 0.40 * math.cos(a + 0.12), 0.5 + 0.40 * math.sin(a + 0.12)), (0.5 + 0.39 * math.cos(a), 0.5 + 0.39 * math.sin(a))], ("#a8887c", "#c9a693", "#8a6c68")[k % 3], INK, 0.006)
    s.poly(inner + r.uniform(-0.012, 0.012, inner.shape), INK); a = np.asarray(s.im).copy(); yy, xx = np.mgrid[0:a.shape[0], 0:a.shape[1]] / float(s.k); a[np.hypot(xx - 0.5, yy - 0.5) < 0.318] = 0; s.im = Image.fromarray(a); return s.done()


CELLS = [("crowd", 1500, 230), ("tankface0", 320, 180), ("tankface1", 320, 180), ("tankface2", 320, 180), ("missile", 256, 256), ("whale0", 256, 200), ("whale1", 256, 200), ("whale2", 256, 200), ("tailface", 580, 580), ("poster0", 230, 316), ("poster1", 230, 316), ("poster2", 230, 316), ("poster3", 230, 316),
         ("bandit0", 270, 386), ("bandit1", 270, 386), ("bandit2", 270, 386), ("boot", 240, 200), ("jet", 160, 160), ("cup0", 240, 180), ("cup1", 240, 180), ("smiley0", 200, 200), ("smiley1", 200, 200), ("doveye", 240, 240), ("mural0", 520, 408), ("mural1", 520, 408), ("board0", 320, 210), ("board1", 320, 210), ("board2", 320, 210),
         ("pants", 180, 170), ("sock", 90, 150), ("poppies", 230, 230), ("daisies", 200, 200), ("flamingo", 220, 240), ("duck", 200, 180), ("bunting", 1000, 76), ("wire", 1000, 90), ("arrow", 360, 180), ("tread", 768, 64), ("wheel", 128, 128), ("bricks", 340, 340), ("bubble", 128, 128)]


def _pack():
    """Tallest first, each at the highest free place, 6 px between neighbors."""
    at, top = {}, np.full(SIZE, 3)
    for name, w, h in sorted(CELLS, key=lambda c: (-c[2], -c[1])):
        y, x = min((int(top[x:x + w + 6].max()), x) for x in range(3, SIZE - w - 2, 4))
        if y + h + 3 > SIZE:
            raise SystemExit("the picture sheet is full at %s (y %d)" % (name, y))
        at[name] = (x, y, w, h); top[x:x + w + 6] = y + h + 6
    return at


AT = _pack()
AT["paint"] = (141, 1703, 164, 164)                                          # the plain paint, two tiles wide, in a gap the packing left: moving parts take it from here
assert all(x + w <= 141 or x >= 305 or y + h <= 1703 or y >= 1867 for n, (x, y, w, h) in AT.items() if n != "paint")


def cell(name, inset=1.0):
    """(u0, v0, u1, v1) of a picture, v up, times PM."""
    x, y, w, h = AT[name]; return ((x + inset) / SIZE * PM, (1 - (y + h - inset) / SIZE) * PM, (x + w - inset) / SIZE * PM, (1 - (y + inset) / SIZE) * PM)


def _one(name):
    w, h = AT[name][2:]; f = globals()[name.rstrip("0123456789")]
    return name, f(w, h, int(name[-1])) if name[-1].isdigit() else f(w, h)


def paint(w, h):
    a = np.tile(flat_paint(w // 2)["albedo"], (2, 2, 1)); return np.dstack([a, np.ones(a.shape[:2])])


def pictures(size=SIZE, rev=""):
    a = np.zeros((SIZE, SIZE, 4))
    with multiprocessing.get_context("fork").Pool(6) as pool:
        for name, q in pool.imap_unordered(_one, list(AT)):
            x, y, w, h = AT[name]; a[y:y + h, x:x + w] = q
    a = bleed(a); return tg.out(a[..., :3], None, 0.9, alpha=a[..., 3])


# ------------------------------------------------------------------------------------------------
# what the front is made of
def _blobs(size, f, seeds, cut, warp=0.9):
    """Camouflage: which color lies on top (0, 1, 2, ...) and how near the edge of a patch is."""
    lay = np.zeros((size, size), int); edge = np.full((size, size), 9.0)
    for i, (sd, c) in enumerate(zip(seeds, cut)):
        n = tg.n01(size, f, 3, sd, warp=warp); d = n - c; lay = np.where(d > 0, i + 1, lay); edge = np.minimum(np.where(d > 0, 9.0, edge), np.abs(d))
    return lay, edge


def camo(size=1024, rev=""):
    """Camouflage in one hue, 26 m a tile: tinted by the vertex color it becomes pink, mint or mustard. Ink round every patch, chipped at the edges."""
    lay, e = _blobs(size, 3, (3, 14, 25), (0.52, 0.60, 0.67)); val = np.array([0.98, 0.78, 0.60, 1.14])[lay]; n = tg.n01(size, 14, 4, 6); a = np.ones((size, size, 3)) * (val * (0.95 + 0.08 * n))[..., None]; a = _lay(a, tg.smooth(0.013, 0.008, e), INK); chip = tg.n01(size, 26, 3, 8); a = _lay(a, 0.75 * tg.smooth(0.735, 0.75, chip), "#5a5a68"); return tg.out(np.clip(a, 0, 1), None, 0.9)


def plate(size=1024, rev=""):
    """Armor, 16 m a tile: big plates in rows, weld seams, rivets, scratches. Neutral, tinted by the vertex color."""
    X, Y = nz.grid(size); R, C = 4, 3; r = np.floor(Y * R).astype(int); x = X * C + 0.5 * (r % 2); c = np.floor(x).astype(int) % C; u, v = x - np.floor(x), Y * R - r; e = np.minimum(np.minimum(u, 1 - u) / C, np.minimum(v, 1 - v) / R); n = tg.n01(size, 5, 5, 11, warp=0.6); tone = nz.rand01(r, c, seed=2)
    val = 0.86 + 0.13 * tone + 0.08 * (n - 0.5); a = np.ones((size, size, 3)) * val[..., None]; a = _lay(a, tg.smooth(0.0085, 0.0055, e), INK); a = _lay(a, 0.55 * (tg.smooth(0.011, 0.012, e) * tg.smooth(0.020, 0.017, e) * (v > 0.5)), "#ffffff")
    ru, rv = (u * 7) % 1, (v * 4) % 1; near = (e > 0.018) & (e < 0.040); rivet = np.hypot((ru - 0.5) / 7 / C, (np.minimum(v, 1 - v) / R - 0.030)); rivet2 = np.hypot((rv - 0.5) / 4 / R, (np.minimum(u, 1 - u) / C - 0.030)); d = np.minimum(rivet, rivet2); a = _lay(a, near * tg.smooth(0.0078, 0.0060, d), INK); a = _lay(a, near * tg.smooth(0.0048, 0.0034, d), "#f4f4f4")
    g = tg.n01(size, 18, 4, 13); a = _lay(a, 0.55 * tg.smooth(0.70, 0.715, 0.55 * n + 0.45 * g), "#5a3a34"); return tg.out(np.clip(a, 0, 1), None, 0.9)


def flat_paint(size=256, rev=""):
    n = tg.n01(size, 5, 5, 2); g = tg.n01(size, 40, 2, 3); return tg.out(np.ones((size, size, 3)) * (0.86 + 0.14 * n + 0.05 * (g - 0.5))[..., None], None, 0.9)


def meadow(size=1024, rev=""):
    """No man's land gone to seed, 90 m a tile: camouflage in green, mint and pine, poppies and daisies on it."""
    X, Y = nz.grid(size); lay, e = _blobs(size, 4, (41, 52, 63), (0.50, 0.59, 0.67), 1.0); cols = np.stack([_col(q) for q in ("#1a9c86", "#127a76", "#4cc49a", "#0f6066")]); a = cols[lay]; n = tg.n01(size, 9, 4, 44); a = a * (0.92 + 0.16 * n)[..., None]; a = _lay(a, tg.smooth(0.008, 0.005, e), "#0c5058")
    blade = (np.sin(TWO * (X * 90 + 0.6 * np.sin(TWO * Y * 7))) > 0.72) & (((Y * 60 + 0.5 * (np.floor(X * 90) % 2)) % 1) < 0.45) & (tg.n01(size, 6, 3, 45) > 0.54); a = _lay(a, 0.6 * blade, "#8ff0c0")
    for f, col, heart, r0, sd, keep in ((17, TOMATO, INK, 0.0135, 5, 0.42), (23, CREAM, MUSTARD, 0.0085, 6, 0.30)):
        i, j = np.floor(X * f).astype(int), np.floor(Y * f).astype(int); ox, oy = nz.rand01(i % f, j % f, seed=sd) * 0.5 + 0.25, nz.rand01(i % f, j % f, seed=sd + 9) * 0.5 + 0.25; on = (nz.rand01(i % f, j % f, seed=sd + 3) < keep) & (tg.n01(size, 3, 3, sd + 60) > 0.46); d = np.hypot(X * f - i - ox, Y * f - j - oy) / f; q = np.arctan2(Y * f - j - oy, X * f - i - ox); rr = r0 * (0.86 + 0.20 * np.cos(q * (4 if col == TOMATO else 7))); a = _lay(a, on * (d < rr + 0.0028), "#0a2a38"); a = _lay(a, on * (d < rr), col); a = _lay(a, on * (d < r0 * 0.32), heart)
    return tg.out(np.clip(a, 0, 1), None, 0.9)


def mud(size=1024, rev=""):
    """The parade ground, 60 m a tile: old mud baked to clay, tank tracks in it, a week of confetti on it."""
    X, Y = nz.grid(size); n = tg.n01(size, 4, 6, 71, warp=0.9); m = tg.n01(size, 22, 3, 72); val = 0.7 * n + 0.3 * m; stops = np.stack([_col(q) for q in ("#8a4a4e", "#a9605a", "#c67d68", "#dd9a7c")]); k = (val > 0.40).astype(int) + (val > 0.51) + (val > 0.62); a = stops[k]
    for x0, w0 in ((0.22, 0.040), (0.36, 0.040), (0.71, 0.040), (0.85, 0.040)):
        d = np.abs((X - x0 - 0.018 * np.sin(TWO * Y) + 0.5) % 1 - 0.5); a = _lay(a, 0.75 * (d < w0) * (((Y * 26) % 1) < 0.52), "#6a3444"); a = _lay(a, 0.8 * (np.abs(d - w0) < 0.0035), "#4a2238")
    f1, f2, cid = nz.tile_worley(size, 9, 74); a = _lay(a, 0.65 * tg.smooth(0.018, 0.009, f2 - f1) * tg.smooth(0.50, 0.58, tg.n01(size, 3, 3, 75)), "#4a2238")
    for f, sd in ((40, 1), (52, 2), (61, 3)):
        i, j = np.floor(X * f).astype(int) % f, np.floor(Y * f).astype(int) % f; q = nz.rand01(i, j, seed=sd) * math.pi; u, v = X * f % 1 - 0.5, Y * f % 1 - 0.5; p, s_ = u * np.cos(q) + v * np.sin(q), -u * np.sin(q) + v * np.cos(q); on = (np.abs(p) < 0.26) & (np.abs(s_) < 0.13) & (nz.rand01(i, j, seed=sd + 20) < 0.36); c = (nz.rand01(i, j, seed=sd + 40) * 5).astype(int); a = np.where(on[..., None], np.stack([_col(z) for z in (CREAM, MUSTARD, AQUA, TOMATO, MINT)])[np.clip(c, 0, 4)], a)
    return tg.out(np.clip(a, 0, 1), None, 0.9)


def concrete(size=1024, rev=""):
    """The wall and the bunkers, 36 m a tile: shutter boards, patches, bullet pocks with plasters stuck on them, tags as plain scribbles."""
    X, Y = nz.grid(size); n = tg.n01(size, 4, 6, 81, warp=0.7); m = tg.n01(size, 18, 4, 82); b = np.floor(Y * 18).astype(int); val = _steps(0.6 * n + 0.2 * m + 0.2 * nz.rand01(b, b * 0, seed=3), (0.38, 0.50, 0.62), (0.66, 0.76, 0.85, 0.94)); a = np.dstack([val * 1.00, val * 0.95, val * 0.93]); a = _lay(a, 0.30 * (np.abs((Y * 18) % 1 - 0.5) > 0.47), "#5a4858"); col = X * 4 + 0.5 * (np.floor(Y * 3) % 2); seam = np.minimum(np.abs(Y * 3 - np.round(Y * 3)) / 3, np.abs(col - np.round(col)) / 4); a = _lay(a, 0.85 * tg.smooth(0.0045, 0.0028, seam), INK)
    s = Sheet(size, size, ss=2); r = np.random.default_rng(12)
    for _ in range(9):                                                       # scribbles
        x, y, c = r.uniform(0.12, 0.88), r.uniform(0.12, 0.88), (TOMATO, TEAL, NAVY, MUSTARD)[r.integers(4)]; k = r.integers(4); q = np.linspace(0, 1, 50)
        if k == 0:
            s.line(np.stack([x + (q - 0.5) * 0.15, y + 0.020 * np.sin(q * 28)], 1), c, 0.0048)
        elif k == 1:
            s.line(np.stack([x + 0.045 * q * np.cos(q * 16), y + 0.045 * q * np.sin(q * 16)], 1), c, 0.0045)
        elif k == 2:
            s.line([(x, y + 0.045), (x - 0.045, y), (x - 0.030, y - 0.030), (x, y - 0.008), (x + 0.030, y - 0.030), (x + 0.045, y), (x, y + 0.045)], c, 0.0050)
        else:
            s.line(arc(x, y, 0.040, 0.040, 0, 360), c, 0.0048); [s.oval(x + sg * 0.014, y - 0.010, 0.0045, 0.007, c) for sg in (-1, 1)]; s.line(arc(x, y + 0.004, 0.022, 0.018, 15, 165), c, 0.0040)
    for _ in range(12):                                                      # pocks, half of them with a plaster
        x, y = r.uniform(0.05, 0.95), r.uniform(0.05, 0.95); s.poly(spiky(x, y, 0.008, 0.015, 7, r.uniform(0, 1)), "#6a5a66"); s.oval(x, y, 0.006, 0.006, INK)
        if r.random() < 0.5:
            [s.poly([(x + math.cos(q) * u - math.sin(q) * v, y + math.sin(q) * u + math.cos(q) * v) for u, v in ((-0.030, -0.009), (0.030, -0.009), (0.030, 0.009), (-0.030, 0.009))], "#f2b48c", INK, 0.0032) for q in (0.7, 2.3)]
    f = s.done(); k = f[..., 3:4]; a = a * (1 - k) + f[..., :3] * k; crack = tg.smooth(0.950, 0.975, nz.tile_ridged(size, 4, 5, seed=85)) * tg.smooth(0.50, 0.62, tg.n01(size, 3, 3, 86)); a = _lay(a, 0.9 * crack, INK); return tg.out(np.clip(a, 0, 1), None, 0.9)


def balls(size=1024, rev=""):
    """A ball pit, 18 m a tile."""
    X, Y = nz.grid(size); f = 9; a = np.ones((size, size, 3)) * _col("#1a1440"); cols = np.stack([_col(q) for q in (TOMATO, MUSTARD, AQUA, CREAM, FLAMINGO, TEAL)])
    for lay, (ox, oy, r) in enumerate(((0.0, 0.0, 0.60), (0.5, 0.5, 0.56), (0.5, 0.0, 0.46), (0.0, 0.5, 0.46))):
        i, j = np.floor(X * f + ox).astype(int), np.floor(Y * f + oy).astype(int); jx, jy = (nz.rand01(i % f, j % f, seed=lay) - 0.5) * 0.26, (nz.rand01(i % f, j % f, seed=lay + 7) - 0.5) * 0.26; u, v = X * f + ox - i - 0.5 - jx, Y * f + oy - j - 0.5 - jy; d = np.hypot(u, v); q = r * 0.80; c = cols[(nz.rand01(i % f, j % f, seed=lay + 30) * 6).astype(int) % 6]; shade = 1 - 0.32 * tg.smooth(0.05, 0.5, (u * 0.5 + v * -0.9)); shade = np.where(u * 0.6 - v * 0.8 > 0.18, 0.72, 1.0)
        a = _lay(a, d < q, INK); a = np.where((d < q * 0.89)[..., None], c * shade[..., None], a); a = _lay(a, np.hypot(u + q * 0.33, v - q * 0.38) < q * 0.17, "#ffffff")
    return tg.out(np.clip(a, 0, 1), None, 0.9)


def disco(size=512, rev=""):
    """The dance floor, 12 m a tile: lit squares."""
    X, Y = nz.grid(size); f = 6; i, j = np.floor(X * f).astype(int), np.floor(Y * f).astype(int); u, v = X * f - i, Y * f - j; e = np.minimum(np.minimum(u, 1 - u), np.minimum(v, 1 - v)); cols = np.stack([_col(q) for q in (TOMATO, "#19e0d0", MUSTARD, "#3a4ad8", FLAMINGO, "#7a2ab0")]); a = cols[((i * 2 + j * 3 + (nz.rand01(i, j, seed=4) * 3).astype(int)) % 6)]; d = np.hypot(u - 0.5, v - 0.5); a = _lay(a, 0.55 * tg.smooth(0.30, 0.10, d), "#fffbe0"); a = _lay(a, e < 0.055, INK); return tg.out(np.clip(a, 0, 1), None, 0.9)


def mirror(size=512, rev=""):
    """The skin of a mirror ball, 8 m a tile: small glass squares that each saw something else."""
    X, Y = nz.grid(size); f = 14; i, j = np.floor(X * f).astype(int), np.floor(Y * f).astype(int); u, v = X * f - i, Y * f - j; e = np.minimum(np.minimum(u, 1 - u), np.minimum(v, 1 - v)); cols = np.stack([_col(q) for q in ("#f4fbff", "#bfe9f4", "#7fb7dc", "#4a5fae", "#ff9fb8", "#26306e", "#ffe08a", "#dff6ff")]); a = cols[(nz.rand01(i, j, seed=8) * 8).astype(int) % 8]; a = _lay(a, (u + v < 0.62) & (e > 0.08), "#ffffff") * 0.35 + a * 0.65; a = _lay(a, e < 0.075, "#1a1a3a"); return tg.out(np.clip(a, 0, 1), None, 0.9)


def quilt(size=1024, rev=""):
    """Mattress ticking, 16 m a tile: stripes, stuffed squares, buttons, a stitch that came loose. Neutral, tinted by the vertex color."""
    X, Y = nz.grid(size); f = 4; u, v = (X * f) % 1, (Y * f) % 1; e = np.minimum(np.minimum(u, 1 - u), np.minimum(v, 1 - v)); n = tg.n01(size, 5, 4, 91, warp=0.5); val = 0.78 + 0.24 * tg.smooth(0.02, 0.30, e) + 0.05 * (n - 0.5); a = np.ones((size, size, 3)) * val[..., None]; st = (X * f * 6) % 1; a = _lay(a, 0.80 * ((st > 0.30) & (st < 0.52)), "#7a94b8"); a = _lay(a, 0.80 * ((st > 0.62) & (st < 0.68)), "#7a94b8")
    dash = (((u if False else X * f * 9) % 1) < 0.62) & (np.minimum(v, 1 - v) < 0.020) | (((Y * f * 9) % 1) < 0.62) & (np.minimum(u, 1 - u) < 0.020); a = _lay(a, dash, INK); d = np.hypot(np.minimum(u, 1 - u), np.minimum(v, 1 - v)); a = _lay(a, d < 0.085, INK); a = _lay(a, d < 0.058, CREAM); a = _lay(a, 0.55 * tg.smooth(0.72, 0.74, tg.n01(size, 7, 4, 92)), "#c9a58a"); return tg.out(np.clip(a, 0, 1), None, 0.9)


def scrap(size=1024, rev=""):
    """What the dove is made of, 32 m a tile: white sheet metal of forty different wrecks, patched, riveted, rust at the seams."""
    X, Y = nz.grid(size); f1, f2, cid = nz.tile_worley(size, 7, 101); n = tg.n01(size, 5, 5, 102, warp=0.6); tone = nz.rand01(cid, seed=1); val = 0.80 + 0.18 * tone + 0.06 * (n - 0.5); a = np.dstack([val, val * 0.985, val * 0.95]); hue = nz.rand01(cid, seed=5)
    for lo, hi, col in ((0.00, 0.055, MINT), (0.055, 0.11, FLAMINGO), (0.11, 0.15, MUSTARD), (0.15, 0.20, "#b8c4d4")):
        a = np.where(((hue >= lo) & (hue < hi))[..., None], _col(col) * (0.86 + 0.14 * n[..., None]), a)
    e = f2 - f1; a = _lay(a, 0.60 * tg.smooth(0.075, 0.055, e) * tg.smooth(0.50, 0.60, tg.n01(size, 14, 3, 103)), "#c4693a"); a = _lay(a, tg.smooth(0.020, 0.012, e), INK); ang = (np.arctan2(Y - 0.5, X - 0.5) * 0 + X * 40 + Y * 40) % 1; a = _lay(a, (np.abs(e - 0.052) < 0.010) * (np.abs(ang - 0.5) < 0.20) * 1.0, "#5a5468"); weep = nz.fbm2(X * 30, Y * 3, 3, seed=104, period=3) * 0.5 + 0.5; a = _lay(a, 0.30 * tg.smooth(0.62, 0.72, weep) * tg.smooth(0.45, 0.65, n), "#b8703a"); return tg.out(np.clip(a, 0, 1), None, 0.9)


def water(size=512, rev=""):
    """Pool water, 26 m a tile: flat aqua, white nets of light, ink where it is deep."""
    n = nz.tile_ridged(size, 5, 2, seed=111); m = tg.n01(size, 3, 4, 112, warp=0.8); a = np.where((m > 0.52)[..., None], _col("#1fb6d8"), _col("#38d6e8")); a = _lay(a, 0.9 * tg.smooth(0.86, 0.90, n), "#e8ffff"); a = _lay(a, 0.6 * tg.smooth(0.68, 0.70, m), "#1580b8"); return tg.out(np.clip(a, 0, 1), None, 0.9)


# ------------------------------------------------------------------------------------------------ the sky
def sky(path, W=2048, H=1024):
    """Column 0 looks north, a quarter further is east. Flamingo pink over cream, mint paper clouds, and what the display teams wrote with their smoke: a heart, a daisy, a face, loops."""
    az = (np.arange(W) + 0.5) / W * 360; el = 90 - (np.arange(H) + 0.5) / H * 180; A, E = np.meshgrid(az, el); up = np.clip(E / 80, 0, 1); C = _col("#fff1cf") * (1 - tg.smooth(0.0, 0.16, up))[..., None] + _col("#ffc2b0") * tg.smooth(0.0, 0.16, up)[..., None]
    for a, b, c in ((0.14, 0.36, "#ff9fae"), (0.36, 0.95, "#f5688f")):
        k = tg.smooth(a, b, up)[..., None]; C = C * (1 - k) + _col(c) * k
    a_, e_ = np.radians(A), np.radians(E); D = np.stack([np.sin(a_) * np.cos(e_), np.sin(e_), np.cos(a_) * np.cos(e_)], 2)
    weave = np.sin(TWO * (A / 1.5)) * np.sin(TWO * (E / 1.5)); C = _lay(C, 0.16 * tg.smooth(0.55, 0.75, weave) * tg.smooth(10, 40, E), "#fff1cf")           # a coarse print over the paper
    k2 = 2; w2, h2 = W * k2, H * k2; px = lambda az_, el_: ((az_ % 360) / 360 * w2, (90 - el_) / 180 * h2); per = w2 / 360  # noqa: E731
    air = Image.new("RGBA", (w2, h2), (0, 0, 0, 0)); c8 = lambda q: tuple(int(255 * v) for v in tg.rgb(q)[:3]) + (255,)  # noqa: E731

    def stroke(P, col, r, edge=0.55):
        """A smoke trail: fat dots along a line of (azimuth, elevation), ink first."""
        P = np.asarray(P, float); seg = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0) * [np.cos(np.radians(P[:, 1].mean())), 1], axis=1))]); m = max(2, int(seg[-1] / (r * 0.45))); u = np.linspace(0, seg[-1], m); q = np.stack([np.interp(u, seg, P[:, 0]), np.interp(u, seg, P[:, 1])], 1); g = np.random.default_rng(int(abs(P).sum()) % 1000); rr = r * g.uniform(0.82, 1.18, m); d = ImageDraw.Draw(air)
        for grow, c in ((edge, INK), (0, col)):
            for (x, y), s_ in zip(q, rr):
                X_, Y_ = px(x, y); s__ = (s_ + grow) * per; sx = s__ / max(0.2, math.cos(math.radians(y)))
                for sh in (-w2, 0, w2):
                    d.ellipse([X_ + sh - sx, Y_ - s__, X_ + sh + sx, Y_ + s__], fill=c8(c))

    fit = lambda P, ca, ce, sz: [(ca + x * sz / math.cos(math.radians(ce)), ce + y * sz) for x, y in P]  # noqa: E731
    q = np.linspace(0, TWO, 90); heart = np.stack([0.95 * np.sin(q) ** 3, (13 * np.cos(q) - 5 * np.cos(2 * q) - 2 * np.cos(3 * q) - np.cos(4 * q)) / 16], 1)
    stroke(fit(heart, 36, 40, 13), CREAM, 1.15); stroke([(36 - 30, 24), (20, 30), (34, 38), (47, 47), (68, 53)], TOMATO, 1.0); stroke([(68, 53), (63, 54.5)], TOMATO, 1.0); stroke([(68, 53), (66, 49.5)], TOMATO, 1.0)
    dz = [((0.55 + 0.45 * abs(math.cos(4 * a))) * math.cos(a), (0.55 + 0.45 * abs(math.cos(4 * a))) * math.sin(a)) for a in np.linspace(0, TWO, 200)]; stroke(fit(dz, 205, 41, 14), CREAM, 1.1); stroke(fit([(0.26 * math.cos(a), 0.26 * math.sin(a)) for a in q], 205, 41, 14), MUSTARD, 1.5); stroke([(207, 26), (212, 17), (222, 11)], TEAL, 0.95)
    stroke(fit([(math.cos(a), math.sin(a)) for a in q], 300, 38, 13), MUSTARD, 1.1); [stroke(fit([(sg * 0.36, 0.40), (sg * 0.36, 0.12)], 300, 38, 13), MUSTARD, 1.0) for sg in (-1, 1)]; stroke(fit([(0.62 * math.cos(a), 0.62 * math.sin(a)) for a in np.radians(np.linspace(200, 340, 40))], 300, 38, 13), MUSTARD, 1.0)
    u = np.linspace(0, 1, 160); stroke(np.stack([95 + 62 * u - 7 * np.sin(u * TWO * 3), 33 + 10 * u + 6.5 * np.cos(u * TWO * 3)], 1), CREAM, 0.85); stroke(np.stack([99 + 62 * u - 7 * np.sin(u * TWO * 3 + 0.2), 29.5 + 10 * u + 6.5 * np.cos(u * TWO * 3 + 0.2)], 1), AQUA, 0.70)
    rg = np.random.default_rng(8)
    for ca, ce, wd in ((14, 9, 46), (72, 14, 36), (128, 8, 50), (176, 15, 34), (238, 10, 50), (268, 21, 28), (330, 9, 46), (150, 53, 30), (255, 57, 30), (340, 60, 26)):       # cut-out clouds: heaps of balls on a flat base
        im = Image.new("RGBA", (w2, h2), (0, 0, 0, 0)); d = ImageDraw.Draw(im); n = int(wd / 7) + 1; sq = 1 / max(0.35, math.cos(math.radians(ce))); heads = [(ca + wd * ((i + 0.5) / n - 0.5) * sq, 0.0, wd * (0.085 + 0.085 * math.sin(math.pi * (i + 0.5) / n)) * rg.uniform(0.85, 1.25)) for i in range(n)]; heads += [(ca + wd * ((i + 1.0) / n - 0.5) * sq * 0.8, wd * 0.10, wd * (0.07 + 0.07 * math.sin(math.pi * (i + 1) / n)) * rg.uniform(0.85, 1.2)) for i in range(1, n - 2)]
        for grow, col, dx, dy in ((0.70, INK, 0, 0), (0.0, "#dcfcec", 0, 0), (-1, "#9defd2", 0.5, -1.0), (-2, "#5fd6b6", 0.8, -2.0)):
            for shift in (-360, 0, 360):
                for x, up_, r_ in heads:
                    q_ = r_ + grow if grow >= 0 else r_ * (0.80 if grow == -1 else 0.50); X_ = (x + dx + shift) / 360 * w2; Y_ = px(0, ce + up_ + dy)[1]; d.ellipse([X_ - q_ * per * sq, Y_ - q_ * per, X_ + q_ * per * sq, Y_ + q_ * per], fill=c8(col))
        base = int(px(0, ce - wd * 0.035)[1]); a_im = np.asarray(im).copy(); cut = a_im[base - int(0.75 * per):base, :, 3] > 0; a_im[base:] = 0; a_im[base - int(0.75 * per):base][cut] = c8(INK); im = Image.fromarray(a_im); air.alpha_composite(im)
    f = np.asarray(air.resize((W, H), Image.LANCZOS), float) / 255; k = f[..., 3:4]; C = C * (1 - k) + f[..., :3] * k
    n1 = nz.fbm3(D[..., 0] * 2.2 + 3, D[..., 1] * 0, D[..., 2] * 2.2, 4, seed=23); n2 = nz.fbm3(D[..., 0] * 4.5 + 9, D[..., 1] * 0, D[..., 2] * 4.5, 4, seed=29); h1, h2_ = 3.6 + 5.5 * n1, 1.7 + 3.2 * n2                                   # hills: far ones plum, near ones teal, ink between
    for h, col in ((h1, "#c8689a"), (h2_, "#157f86")):
        C = _lay(C, tg.smooth(-0.35, -0.15, h - E), INK); C = _lay(C, tg.smooth(-0.05, 0.15, h - E), col)
    hz = tg.smooth(0.15, -0.6, E)[..., None]; C = C * (1 - hz) + _col("#157f76") * hz
    os.makedirs(os.path.dirname(path), exist_ok=True); Image.fromarray((np.clip(C, 0, 1) * 255 + 0.5).astype(np.uint8)).save(path); return path


def _albedo(name):
    return globals()[name]()["albedo"]


if __name__ == "__main__":                                                  # python3 ceasefire_art.py <folder> [pics] [sky] [stuff]: look at the sheets
    out = sys.argv[1]; os.makedirs(out, exist_ok=True); want = sys.argv[2:] or ["pics", "sky", "stuff"]; im = lambda q, n: Image.fromarray((np.clip(q, 0, 1) * 255).astype(np.uint8)).save(os.path.join(out, n))  # noqa: E731
    if "sky" in want:
        sky(os.path.join(out, "sky.png"))
    if "pics" in want:
        a = pictures(); bg = np.array([0.45, 0.50, 0.55]); k = a["alpha"][..., None]; im(a["albedo"] * k + bg * (1 - k), "pictures.png")
    if "stuff" in want:
        FN = (camo, plate, meadow, mud, concrete, balls, quilt, scrap, disco, mirror, water)
        with multiprocessing.get_context("fork").Pool(6) as pool:
            q = pool.map(_albedo, [f.__name__ for f in FN])
        row = lambda *i: np.concatenate([q[j] for j in i], 1); im(np.concatenate([row(0, 1, 2, 3), row(4, 5, 6, 7), np.concatenate([row(8, 9, 10), np.zeros((512, 2560, 3))], 1)]), "stuff.png")  # noqa: E731
