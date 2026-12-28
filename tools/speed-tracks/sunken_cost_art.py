"""Painted pictures for SUNKEN COST, all drawn here: the audience of the sea, a drowned liner's posters and windows, tape, corals that are loudspeakers, cutlery that swims.
House rules: ink outline, few flat colors, wear. No words, no numbers, no logos."""
import hashlib
import inspect
import math
import multiprocessing
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

from star_jar_art import Sheet, arc, bleed, spiky
from mapforge import noise as nz, texgen as tg

INK, CREAM, PINK, ROSE, LEMON, BRASS, GOLD, RED, WINE, CORAL, VIOLET, NAVY, DEEP, TEAL, AQUA, MINT, SAND, PLUM = (
    "#0e1020", "#fff0cf", "#ff3f9e", "#ff96c4", "#f6f05a", "#e2a035", "#ffc23a", "#da2a3c", "#5e1030", "#ff7d58", "#6d45d8", "#1a2c78", "#0a3a58", "#129a9c", "#45e2e4", "#86ecca", "#ecd39c", "#3a1850")
PM, SIZE, TWO = 100.0, 2048, 2 * math.pi


def rev(fn):
    """Changes when a picture's code changes, so the texture cache cannot serve an old one."""
    src = open(__file__).read(); mark = "# what the sea " + "is made of"
    return hashlib.sha1((src.split(mark)[0] if fn is pictures else inspect.getsource(fn)).encode()).hexdigest()[:10]


def _col(h):
    return np.asarray(tg.rgb(h)[:3], float)


def _lay(a, k, h):
    k = np.asarray(k, float)[..., None]; return a * (1 - k) + (_col(h) if isinstance(h, str) else h) * k


# ------------------------------------------------------------------------------------------------ strokes
def stroke(s, p, col, w, ink=0.012, w1=None):
    """A colored brush line with an ink rim."""
    s.line(p, INK, w + ink, None if w1 is None else w1 + ink); s.line(p, col, w, w1)


def eye(s, x, y, r, look=(0.0, 0.0), lid=None, iris=None, white=CREAM):
    """A comic eye. lid = (color, how far shut 0..1)."""
    s.oval(x, y, r, r, INK); s.oval(x, y, r * 0.86, r * 0.86, white); px, py = x + look[0] * r * 0.38, y + look[1] * r * 0.38
    if iris:
        s.oval(px, py, r * 0.56, r * 0.56, iris)
    s.oval(px, py, r * 0.36, r * 0.36, INK); s.oval(px - r * 0.16, py - r * 0.18, r * 0.13, r * 0.13, "#ffffff")
    if lid:
        col, k = lid; yy = y - r + 2 * r * k; q = np.radians(np.linspace(180, 360, 40)); p = [(x + r * 0.98 * math.cos(a), y + r * 0.98 * math.sin(a)) for a in q if y + r * 0.98 * math.sin(a) <= yy] if k <= 0.5 else [(x + r * 0.98 * math.cos(a), y + r * 0.98 * math.sin(a)) for a in np.radians(np.linspace(180 - math.degrees(math.asin(2 * k - 1)), 360 + math.degrees(math.asin(2 * k - 1)), 40))]
        if len(p) > 2:
            s.poly(p, col, None); s.line([p[0], p[-1]], INK, r * 0.07)
        s.line(arc(x, y, r * 0.93, r * 0.93, 0, 360, 60), INK, r * 0.07)


def grin(s, x, y, w, h, n, col=CREAM, back=PLUM, tongue=None, ink=0.012, gap=-1):
    s.poly(np.concatenate([arc(x, y, w / 2, h, 0, 180, 40), [(x - w / 2, y)]]), back, INK, ink * 2)
    if tongue:
        s.poly(np.concatenate([arc(x, y + h * 0.86, w * 0.26, h * 0.34, 180, 360, 24), arc(x, y, w * 0.47, h * 0.93, 55, 125, 24)]), tongue)
    for k in range(n):
        if k == gap:
            continue
        a, b = x - w * 0.45 + w * 0.90 * k / n, x - w * 0.45 + w * 0.90 * (k + 1) / n; m = ((a + b) / 2 - x) / (w / 2); d = h * 0.42 * math.sqrt(max(0.05, 1 - m * m)) + h * 0.05; s.poly([(a, y), (b, y), (b, y + d), (a, y + d)], col, INK, ink * 0.9)
    s.line([(x - w / 2, y), (x + w / 2, y)], INK, ink)


# ------------------------------------------------------------------------------------------------ the audience
SKIN = (CORAL, ROSE, MINT, "#b79bf0", LEMON, "#7fc4f4", "#ffb45e")


def guest(s, x, y, r, i, g):
    """One guest of the sea: fish, octopus, crab, puffer, shrimp or diver, arms up."""
    c, c2 = SKIN[i % 7], SKIN[(i * 3 + 2) % 7]; ink = r * 0.12; kind = i % 6; sg = 1 if g.random() < 0.5 else -1
    if g.random() < 0.75:                                                    # an arm with something in it
        hx, hy = x + sg * r * 1.5, y - r * g.uniform(1.3, 2.1); stroke(s, [(x + sg * r * 0.8, y + r * 1.4), (x + sg * r * 1.6, y + r * 0.4), (hx, hy)], c, r * 0.16, ink); k = g.integers(4)
        if k == 0:
            s.poly([(hx - r * 0.16, hy), (hx + r * 0.16, hy), (hx + r * 0.12, hy - r * 0.9), (hx - r * 0.12, hy - r * 0.9)], RED, INK, ink * 1.4); s.poly([(hx - r * 0.20, hy - r * 0.95), (hx + r * 0.20, hy - r * 0.95), (hx, hy - r * 1.9)], LEMON, INK, ink * 1.2)      # a lighter that burns under water
        elif k == 1:
            s.poly([(hx, hy - r * 0.1), (hx - r * 0.7, hy - r * 0.9), (hx - r * 0.35, hy - r * 1.35), (hx, hy - r * 1.0), (hx + r * 0.35, hy - r * 1.35), (hx + r * 0.7, hy - r * 0.9)], PINK, INK, ink * 1.6)
        elif k == 2:
            s.line([(hx, hy), (hx + sg * r * 0.3, hy - r * 1.6)], INK, ink * 0.9); s.poly([(hx + sg * r * 0.3, hy - r * 1.6), (hx + sg * r * 1.5, hy - r * 1.3), (hx + sg * r * 0.2, hy - r * 0.8)], c2, INK, ink * 1.4)
        else:
            [s.line([(hx, hy), (hx + q * r * 0.35, hy - r * 0.55)], INK, ink) for q in (-1, 0, 1)]; s.oval(hx, hy, r * 0.28, r * 0.28, c, INK, ink)
    if kind == 0:                                                            # octopus
        [stroke(s, [(x + q * r * 0.5, y + r * 0.8), (x + q * r * 0.95, y + r * 2.0), (x + q * r * 0.8, y + r * 3.4)], c, r * 0.17, ink) for q in (-1.3, -0.5, 0.4, 1.2)]; s.poly(np.concatenate([arc(x, y - r * 0.1, r * 1.05, r * 1.25, 180, 360, 24), [(x + r * 0.9, y + r * 1.0), (x - r * 0.9, y + r * 1.0)]]), c, INK, ink * 2)
    elif kind == 1:                                                          # fish, upright, with fins for ears
        s.poly([(x - r * 0.9, y + r * 0.6), (x - r * 1.1, y + r * 4), (x + r * 1.1, y + r * 4), (x + r * 0.9, y + r * 0.6)], c2, INK, ink * 2); [s.poly([(x + q * r * 0.8, y - r * 0.2), (x + q * r * 1.9, y - r * 0.8), (x + q * r * 1.7, y + r * 0.7)], c2, INK, ink * 1.6) for q in (-1, 1)]; s.oval(x, y, r, r * 1.15, c, INK, ink * 2); s.poly([(x - r * 0.5, y - r * 0.95), (x, y - r * 2.0), (x + r * 0.5, y - r * 0.95)], c2, INK, ink * 1.6)
    elif kind == 2:                                                          # crab, wide
        s.poly([(x - r * 1.0, y + r * 0.8), (x - r * 1.2, y + r * 4), (x + r * 1.2, y + r * 4), (x + r * 1.0, y + r * 0.8)], NAVY, INK, ink * 2); s.oval(x, y + r * 0.2, r * 1.35, r * 0.85, RED if i % 2 else CORAL, INK, ink * 2)
    elif kind == 3:                                                          # puffer with a mohawk
        s.poly([(x - r * 0.9, y + r * 0.8), (x - r * 1.1, y + r * 4), (x + r * 1.1, y + r * 4), (x + r * 0.9, y + r * 0.8)], VIOLET, INK, ink * 2); [s.poly([(x + (q - 0.16) * r, y - r * 0.9), (x + (q + 0.16) * r, y - r * 0.9), (x + q * 1.4 * r, y - r * (2.1 - abs(q)))], LEMON if i % 2 else PINK, INK, ink) for q in (-0.5, -0.2, 0.1, 0.4)]; s.oval(x, y, r * 1.12, r * 1.05, c, INK, ink * 2)
    elif kind == 4:                                                          # shrimp with feelers
        s.poly([(x - r * 0.8, y + r * 0.6), (x - r * 1.0, y + r * 4), (x + r * 1.0, y + r * 4), (x + r * 0.8, y + r * 0.6)], CORAL, INK, ink * 2); [s.line([(x + r * (-0.6 + q * 0.02), y + r * (1.4 + q * 0.7)), (x + r * 0.7, y + r * (1.5 + q * 0.7))], INK, ink * 0.7) for q in range(3)]; [s.line([(x + q * r * 0.4, y - r * 0.8), (x + q * r * 1.1, y - r * 2.0), (x + q * r * 1.9, y - r * 1.9)], INK, ink * 0.6) for q in (-1, 1)]; s.oval(x, y, r * 0.85, r * 1.15, "#ffa184", INK, ink * 2)
    else:                                                                    # old diving helmet
        s.poly([(x - r * 1.0, y + r * 0.8), (x - r * 1.3, y + r * 4), (x + r * 1.3, y + r * 4), (x + r * 1.0, y + r * 0.8)], SAND, INK, ink * 2); s.oval(x, y, r * 1.15, r * 1.15, BRASS, INK, ink * 2); s.oval(x, y, r * 0.78, r * 0.72, DEEP, INK, ink * 1.4)
    dy = -0.75 if kind == 2 else -0.05
    if kind == 2:
        [s.line([(x + q * r * 0.4, y - r * 0.3), (x + q * r * 0.4, y - r * 0.8)], INK, ink * 0.8) for q in (-1, 1)]
    for q in (-1, 1):
        s.oval(x + q * r * 0.38, y + dy * r, r * 0.30, r * 0.32, CREAM, INK, ink * 0.8); s.oval(x + q * r * 0.38 + r * 0.06, y + dy * r + r * 0.03, r * 0.12, r * 0.14, INK)
    if kind != 5:
        s.poly(arc(x, y + r * 0.42, r * 0.42, r * 0.40, 0, 180, 14), PLUM, INK, ink); s.box(x - r * 0.28, y + r * 0.42, r * 0.56, r * 0.12, 0.0, CREAM)


def fans(w, h):
    """Three rows of guests behind a rail of rope and shells."""
    s = Sheet(w, h, ss=2); H = h / w; g = np.random.default_rng(11); order = g.permutation(200)
    for row, (y0, r, n) in enumerate(((0.36, 0.0118, 24), (0.52, 0.0136, 21), (0.70, 0.0155, 19))):
        for k in range(n):
            guest(s, (k + 0.5 * (row % 2) + 0.25 + g.uniform(-0.12, 0.12)) / n, H * y0 + g.uniform(-0.005, 0.005), r, int(order[(row * 40 + k) % 200]), g)
    s.box(-0.02, H * 0.885, 1.04, H * 0.14, 0, WINE, INK, 0.0035)
    for k in range(34):
        x = (k + 0.5) / 34; c = (BRASS, CREAM, ROSE)[k % 3]; s.poly(np.concatenate([arc(x, H * 0.985, 0.0125, 0.0165, 180, 360, 14)]), c, INK, 0.0030); [s.line([(x, H * 0.982), (x + 0.009 * math.sin(q), H * 0.982 - 0.013 * math.cos(q))], INK, 0.0007) for q in (-0.6, 0, 0.6)]
    return s.done()


# ------------------------------------------------------------------------------------------------ on the sand
def eyes(w, h, k):
    """A pair of eyes for anything that needs a face: awake, sleepy, cross, in love."""
    s = Sheet(w, h); H = h / w; lid = [None, (VIOLET, 0.52), (RED, 0.30), (PINK, 0.20)][k]
    for sg in (-1, 1):
        eye(s, 0.5 + sg * 0.25, H * 0.55, 0.205, ((0.35, 0.35), (0.1, 0.5), (-sg * 0.7, 0.4), (sg * 0.1, -0.4))[k], lid, (AQUA, GOLD, LEMON, "#7fe0ff")[k])
        if k == 2:
            s.line([(0.5 + sg * 0.46, H * 0.10), (0.5 + sg * 0.08, H * 0.36)], INK, 0.036, 0.020)
        elif k != 1:
            s.line(arc(0.5 + sg * 0.25, H * 0.34, 0.19, 0.14, 215, 325), INK, 0.022)
        if k == 3:
            [s.line([(0.5 + sg * (0.25 + 0.20 * math.cos(q)), H * 0.55 - 0.20 * math.sin(q)), (0.5 + sg * (0.25 + 0.28 * math.cos(q)), H * 0.55 - 0.27 * math.sin(q))], INK, 0.016, 0.006) for q in (0.3, 0.7, 1.1)]
    return s.done()


def keys(w, h):
    """Piano keys, some of them gone. They make good teeth."""
    s = Sheet(w, h, INK, ss=2); H = h / w; n = 42; g = np.random.default_rng(3)
    for k in range(n):
        if g.random() < 0.07:
            continue
        s.box((k + 0.06) / n, H * (0.05 + 0.04 * g.random()), 0.88 / n, H * 0.88, 0.002, (CREAM, "#f3dcae", "#e8cf9f")[g.integers(3)])
    for k in range(n):
        if k % 7 not in (2, 6):
            s.box((k + 0.70) / n, 0, 0.58 / n, H * 0.58, 0.0015, INK); s.line([((k + 0.86) / n, H * 0.08), ((k + 0.86) / n, H * 0.46)], "#4a4a6a", 0.0007)
    return s.done()


def cassette(w, h, k):
    """The front of a cassette: label, screws, ink. The middle is window: geometry cuts it out or shows the reels."""
    c, c2, c3 = ((PINK, LEMON, NAVY), (CORAL, MINT, "#2b1a55"), (GOLD, AQUA, WINE))[k]; s = Sheet(w, h, ss=2); H = h / w
    s.box(0.006, 0.006, 0.988, H - 0.012, 0.030, c3, INK, 0.014); s.box(0.045, H * 0.065, 0.91, H * 0.70, 0.022, CREAM, INK, 0.010); s.poly([(0.05, H * 0.50), (0.95, H * 0.44), (0.95, H * 0.60), (0.05, H * 0.66)], c); s.poly([(0.05, H * 0.66), (0.95, H * 0.60), (0.95, H * 0.72), (0.05, H * 0.745)], c2); s.dots(0.075, H * 0.46, 0.925, H * 0.60, CREAM, 0.018, 0.0, 0.42)
    x = np.linspace(0.10, 0.90, 60); s.line(np.stack([x, H * 0.155 + 0.012 * np.sin(x * 62) * np.sin(x * 9)], 1), INK, 0.0042); s.box(0.045, H * 0.065, 0.91, H * 0.70, 0.022, None, INK, 0.010)
    s.poly([(0.20, H * 0.985), (0.25, H * 0.80), (0.75, H * 0.80), (0.80, H * 0.985)], "#4b4a80" if k != 2 else "#8a2a50", INK, 0.012); [s.oval(x_, H * y_, 0.014, 0.014, BRASS, INK, 0.008) for x_ in (0.032, 0.968) for y_ in (0.05, 0.95)]; [s.oval(x_, H * 0.89, 0.018, 0.018, INK) for x_ in (0.33, 0.44, 0.56, 0.67)]
    for q in ((0.72, 0.18, 0.95, 0.30), (0.08, 0.70, 0.16, 0.95)):
        s.line([(q[0], H * q[1]), (q[2], H * q[3])], CREAM, 0.004, 0.001)
    s.box(0.205, H * 0.235, 0.59, H * 0.40, 0.035, "#1d2140", INK, 0.014)
    if k:                                                                    # the small ones keep their reels
        [reel_on(s, 0.5 + sg * 0.185, H * 0.435, 0.105, TWO * 0.03 * sg) for sg in (-1, 1)]
    return s.done()


def reel_on(s, x, y, r, turn=0.0):
    s.oval(x, y, r, r, "#5b3420", INK, r * 0.09); [s.line(arc(x, y, r * q, r * q, a, a + 60), "#a8683c", r * 0.02) for q, a in ((0.88, 200), (0.80, 30), (0.70, 230), (0.64, 60))]; s.oval(x, y, r * 0.52, r * 0.52, CREAM, INK, r * 0.10)
    for j in range(6):
        q = turn + TWO * j / 6; s.poly([(x + r * (0.46 * math.cos(q + e)), y + r * 0.46 * math.sin(q + e)) for e in (-0.22, 0.22)] + [(x + r * 0.24 * math.cos(q + 0.16), y + r * 0.24 * math.sin(q + 0.16)), (x + r * 0.24 * math.cos(q - 0.16), y + r * 0.24 * math.sin(q - 0.16))], INK)


def reel(w, h):
    s = Sheet(w, h); reel_on(s, 0.5, 0.5, 0.465); return s.done()


def woofer(w, h, k):
    """A loudspeaker cone. 0: neutral, to be tinted; 1: the hot one."""
    s = Sheet(w, h); a = ("#f4f4f4", "#c9c9d2", "#ffffff") if k == 0 else (PINK, "#c01a70", LEMON); s.oval(0.5, 0.5, 0.49, 0.49, INK); s.oval(0.5, 0.5, 0.455, 0.455, a[1]); s.oval(0.5, 0.5, 0.40, 0.40, INK)
    for r, c in ((0.385, a[0]), (0.300, a[1]), (0.275, a[0]), (0.205, a[1])):
        s.oval(0.5, 0.5, r, r, c)
    [s.line([(0.5 + 0.17 * math.cos(q), 0.5 + 0.17 * math.sin(q)), (0.5 + 0.37 * math.cos(q), 0.5 + 0.37 * math.sin(q))], INK, 0.0045) for q in np.arange(16) * TWO / 16]; s.oval(0.5, 0.5, 0.165, 0.165, INK); s.oval(0.5, 0.5, 0.140, 0.140, a[2]); s.oval(0.455, 0.45, 0.035, 0.030, CREAM); [s.oval(0.5 + 0.43 * math.cos(q), 0.5 + 0.43 * math.sin(q), 0.018, 0.018, INK) for q in (np.arange(8) + 0.5) * TWO / 8]
    return s.done()


def weeds(w, h, k):
    """Clumps for the sand: 0 anemones made of microphone foam, 1 coral fans that are lyres, 2 tall weed with bulbs."""
    s = Sheet(w, h); H = h / w; g = np.random.default_rng(20 + k)
    if k == 0:
        for x, y, r, c in ((0.24, 0.36, 0.115, PINK), (0.52, 0.18, 0.130, LEMON), (0.78, 0.40, 0.110, AQUA), (0.40, 0.58, 0.095, CORAL), (0.66, 0.66, 0.085, ROSE)):
            stroke(s, [(x, y * H), (0.5 + (x - 0.5) * 0.9, H * 0.8), (0.5 + (x - 0.5) * 0.55, H)], VIOLET, 0.020, 0.014); s.oval(x, y * H, r, r, c, INK, 0.030)
            for a in np.linspace(-0.7, 0.7, 5):
                s.line([(x + r * a, y * H - r * 0.80 * math.sqrt(1 - a * a)), (x + r * a, y * H + r * 0.80 * math.sqrt(1 - a * a))], INK, 0.0035); s.line([(x - r * 0.80 * math.sqrt(1 - a * a), y * H + r * a), (x + r * 0.80 * math.sqrt(1 - a * a), y * H + r * a)], INK, 0.0035)
            s.oval(x - r * 0.4, y * H - r * 0.45, r * 0.18, r * 0.13, CREAM)
    elif k == 1:
        for x, sc, c in ((0.30, 0.80, CORAL), (0.70, 1.0, PINK)):
            for sg in (-1, 1):
                p = [(x, H), (x + sg * 0.04, H * (1 - 0.35 * sc)), (x + sg * 0.20 * sc, H * (1 - 0.60 * sc)), (x + sg * 0.12 * sc, H * (1 - 0.88 * sc))]; q = np.linspace(0, 1, 30)[:, None]; P = [np.array(v) for v in p]; c_ = (1 - q) ** 3 * P[0] + 3 * q * (1 - q) ** 2 * P[1] + 3 * q * q * (1 - q) * P[2] + q ** 3 * P[3]; stroke(s, c_, c, 0.030, 0.014, 0.018); s.oval(*c_[-1], 0.036, 0.036, LEMON, INK, 0.020)
            s.line([(x - 0.15 * sc, H * (1 - 0.74 * sc)), (x + 0.15 * sc, H * (1 - 0.74 * sc))], INK, 0.018); [s.line([(x + e * 0.030, H * (1 - 0.73 * sc)), (x + e * 0.012, H * (1 - 0.22 * sc))], CREAM, 0.0045) for e in range(-3, 4)]
    else:
        for j in range(8):
            x = 0.14 + j * 0.105; top = H * g.uniform(0.04, 0.40); u = np.linspace(0, 1, 40); p = np.stack([x + (0.5 - x) * 0.25 * (1 - u) + 0.045 * np.sin(u * 7 + j), H - (H - top) * u], 1); c = (TEAL, "#1fb58a", "#0f7f86")[j % 3]; stroke(s, p, c, 0.022, 0.012, 0.010); [s.oval(p[i][0] + (0.032 if (i // 6) % 2 else -0.032), p[i][1], 0.024, 0.017, (LEMON, MINT)[j % 2], INK, 0.012) for i in range(8, 38, 6)]
    return s.done()


def star(w, h):
    """A starfish cut from a guitar pick."""
    s = Sheet(w, h); q = np.linspace(0, TWO, 101)[:-1]; r = 0.33 + 0.13 * np.cos(5 * q); s.poly(np.stack([0.5 + r * np.sin(q), 0.53 - r * np.cos(q)], 1), CORAL, INK, 0.060); [s.oval(0.5 + 0.30 * math.sin(a), 0.53 - 0.30 * math.cos(a), 0.028, 0.028, LEMON) for a in np.arange(5) * TWO / 5]
    for sg in (-1, 1):
        s.oval(0.5 + sg * 0.09, 0.48, 0.055, 0.065, CREAM, INK, 0.018); s.oval(0.5 + sg * 0.08, 0.49, 0.022, 0.028, INK)
    s.poly(arc(0.5, 0.58, 0.085, 0.075, 0, 180, 14), PLUM, INK, 0.018); return s.done()


def crab(w, h):
    """The crab at the decks: headphones, two claws up."""
    s = Sheet(w, h); H = h / w; [stroke(s, [(0.5 + sg * 0.20, H * 0.66), (0.5 + sg * (0.34 + 0.03 * j), H * (0.66 + 0.07 * j)), (0.5 + sg * (0.33 + 0.05 * j), H * 0.97)], CORAL, 0.014, 0.012) for sg in (-1, 1) for j in range(3)]
    for sg in (-1, 1):
        stroke(s, [(0.5 + sg * 0.22, H * 0.60), (0.5 + sg * 0.40, H * 0.52), (0.5 + sg * 0.38, H * 0.34)], CORAL, 0.022, 0.012); s.poly(np.concatenate([arc(0.5 + sg * 0.38, H * 0.20, 0.092, 0.115, -60, 240, 30), [(0.5 + sg * 0.38, H * 0.20)]]), RED, INK, 0.026)
    s.oval(0.5, H * 0.66, 0.26, H * 0.24, RED, INK, 0.030); s.dots(0.26, H * 0.66, 0.74, H * 0.90, WINE, 0.030, 0.0, 0.45)
    for sg in (-1, 1):
        s.line([(0.5 + sg * 0.09, H * 0.46), (0.5 + sg * 0.09, H * 0.34)], INK, 0.013); eye(s, 0.5 + sg * 0.095, H * 0.28, 0.070, (sg * 0.4, 0.3), (RED, 0.35))
    s.line(arc(0.5, H * 0.34, 0.20, 0.21, 180, 360), INK, 0.020); [s.box(0.5 + sg * 0.205 - 0.035, H * 0.30, 0.07, 0.115, 0.03, LEMON, INK, 0.020) for sg in (-1, 1)]; grin(s, 0.5, H * 0.64, 0.24, H * 0.15, 6, CREAM, PLUM, None, 0.008); return s.done()


def snail(w, h):
    """A snail whose house is a gramophone."""
    s = Sheet(w, h); H = h / w; s.poly([(0.05, H * 0.95), (0.12, H * 0.78), (0.60, H * 0.80), (0.70, H * 0.50), (0.84, H * 0.50), (0.90, H * 0.62), (0.84, H * 0.95)], MINT, INK, 0.030)
    for dx in (0.0, 0.10):
        s.line([(0.75 + dx, H * 0.52), (0.77 + dx, H * 0.34)], INK, 0.016); eye(s, 0.775 + dx, H * 0.30, 0.050, (0.4, 0.2), (MINT, 0.3))
    s.line(arc(0.80, H * 0.66, 0.05, 0.03, 10, 170), INK, 0.010); s.box(0.16, H * 0.62, 0.42, H * 0.20, 0.02, "#8a4a2a", INK, 0.026); s.box(0.20, H * 0.66, 0.34, H * 0.05, 0.01, BRASS); stroke(s, [(0.36, H * 0.62), (0.34, H * 0.46), (0.42, H * 0.36)], BRASS, 0.024, 0.014)
    for a, r in ((0, 0.215), (1, 0.165), (2, 0.10)):
        s.oval(0.36, H * 0.29, r, r * 0.98, (GOLD, BRASS, INK)[a], INK, 0.024)
    [s.line([(0.36 + 0.11 * math.cos(q), H * 0.29 + 0.11 * math.sin(q)), (0.36 + 0.20 * math.cos(q), H * 0.29 + 0.20 * math.sin(q))], INK, 0.007) for q in np.arange(10) * TWO / 10]; return s.done()


def turtle(w, h):
    """A turtle whose shell is a snare drum."""
    s = Sheet(w, h); H = h / w
    for p in ([(0.18, 0.60), (0.02, 0.86), (0.20, 0.82), (0.32, 0.68)], [(0.62, 0.66), (0.60, 0.96), (0.74, 0.92), (0.78, 0.66)]):
        s.poly([(a, H * b) for a, b in p], TEAL, INK, 0.024)
    s.poly([(0.74, H * 0.50), (0.84, H * 0.22), (0.96, H * 0.26), (0.98, H * 0.44), (0.88, H * 0.62), (0.76, H * 0.66)], TEAL, INK, 0.026); eye(s, 0.885, H * 0.34, 0.046, (0.4, 0.1), (TEAL, 0.4)); s.line([(0.88, H * 0.50), (0.96, H * 0.47)], INK, 0.010)
    s.poly([(0.10, H * 0.34), (0.78, H * 0.34), (0.78, H * 0.66), (0.10, H * 0.66)], RED, INK, 0.026); s.oval(0.44, H * 0.34, 0.345, H * 0.17, CREAM, INK, 0.026); [s.line([(0.10 + 0.113 * j, H * (0.42 if j % 2 else 0.66)), (0.10 + 0.113 * (j + 1), H * (0.66 if j % 2 else 0.42))], CREAM, 0.010) for j in range(6)]; s.line([(0.10, H * 0.66), (0.78, H * 0.66)], GOLD, 0.020)
    [s.line([(0.30 + 0.1 * sg, H * 0.02), (0.40 + 0.06 * sg, H * 0.30)], INK, 0.018) for sg in (-1, 1)]; [s.line([(0.30 + 0.1 * sg, H * 0.03), (0.40 + 0.06 * sg, H * 0.29)], SAND, 0.009) for sg in (-1, 1)]; return s.done()


def seahorse(w, h):
    """A seahorse with a pompadour, shredding."""
    s = Sheet(w, h); H = h / w; u = np.linspace(0, 1, 60); p = np.stack([0.50 + 0.17 * np.sin(u * 5.2 + 0.4) * (1 - 0.2 * u), H * (0.24 + 0.52 * u)], 1); q = np.radians(np.linspace(0, 520, 60)); tail = np.stack([p[-1][0] - 0.11 * (1 - np.linspace(0, 0.85, 60)) * np.cos(q) + 0.11, p[-1][1] + 0.12 * (1 - np.linspace(0, 0.85, 60)) * np.sin(q) * 1.0], 1)
    s.line(p, INK, 0.165, 0.085); s.line(tail, INK, 0.080, 0.030); s.line(p, GOLD, 0.140, 0.062); s.line(tail, GOLD, 0.057, 0.014); [s.line([(p[i][0] - 0.11 * (1 - i / 90), p[i][1]), (p[i][0] + 0.11 * (1 - i / 90), p[i][1] + 0.012)], BRASS, 0.008) for i in range(8, 58, 6)]
    s.oval(0.50, H * 0.16, 0.185, 0.165, GOLD, INK, 0.034); s.poly([(0.36, H * 0.135), (0.04, H * 0.165), (0.05, H * 0.205), (0.38, H * 0.215)], GOLD, INK, 0.030); eye(s, 0.46, H * 0.135, 0.075, (-0.4, 0.1), (GOLD, 0.35)); s.poly([(0.30, H * 0.10), (0.36, H * 0.02), (0.60, H * 0.005), (0.78, H * 0.06), (0.74, H * 0.13), (0.62, H * 0.085), (0.48, H * 0.075)], INK); s.line([(0.42, H * 0.045), (0.62, H * 0.030)], VIOLET, 0.012)
    s.line([(0.36, H * 0.50), (0.96, H * 0.31)], INK, 0.036); s.line([(0.36, H * 0.50), (0.95, H * 0.313)], SAND, 0.020); s.poly([(0.06, H * 0.50), (0.20, H * 0.46), (0.30, H * 0.48), (0.42, H * 0.44), (0.50, H * 0.48), (0.42, H * 0.53), (0.40, H * 0.58), (0.24, H * 0.60), (0.10, H * 0.58)], RED, INK, 0.032); s.poly([(0.92, H * 0.28), (1.0, H * 0.27), (1.0, H * 0.325), (0.94, H * 0.335)], RED, INK, 0.020); return s.done()


def note(w, h, k):
    """Small fish in the shape of notes."""
    s = Sheet(w, h); H = h / w; c = (LEMON, PINK, AQUA)[k]; s.poly([(0.70, H * 0.55), (0.98, H * 0.28), (0.93, H * 0.58), (0.99, H * 0.86)], c, INK, 0.050); s.oval(0.42, H * 0.58, 0.37, H * 0.33, c, INK, 0.060); s.line([(0.62, H * 0.42), (0.62, H * 0.05), (0.86, H * 0.14)], INK, 0.034); eye(s, 0.27, H * 0.50, 0.095, (-0.4, 0)); s.line(arc(0.17, H * 0.70, 0.10, 0.07, 10, 120), INK, 0.022); [s.line(arc(0.46 + 0.10 * j, H * 0.58, 0.06, 0.13, -60, 60), INK, 0.014) for j in range(2)]; return s.done()


def ray(w, h):
    """A manta seen from below, with a smile."""
    s = Sheet(w, h); H = h / w; s.line([(0.5, H * 0.8), (0.53, H * 1.0)], INK, 0.012); s.poly([(0.5, H * 0.10), (0.60, H * 0.20), (0.80, H * 0.22), (0.995, H * 0.52), (0.78, H * 0.56), (0.60, H * 0.84), (0.5, H * 0.92), (0.40, H * 0.84), (0.22, H * 0.56), (0.005, H * 0.52), (0.20, H * 0.22), (0.40, H * 0.20)], "#2d68b8", INK, 0.020); s.poly([(0.5, H * 0.20), (0.62, H * 0.36), (0.60, H * 0.62), (0.5, H * 0.76), (0.40, H * 0.62), (0.38, H * 0.36)], "#bfe2f4")
    s.line(arc(0.5, H * 0.34, 0.055, 0.045, 10, 170), INK, 0.010); [s.oval(0.5 + sg * 0.05, H * 0.27, 0.011, 0.013, INK) for sg in (-1, 1)]; [s.line([(0.5 + sg * 0.035, H * (0.50 + 0.05 * j)), (0.5 + sg * 0.075, H * (0.48 + 0.05 * j))], "#6a9ac8", 0.006) for sg in (-1, 1) for j in range(4)]; return s.done()


def piggy(w, h):
    """The face of a piggy bank that went down with the money."""
    s = Sheet(w, h); H = h / w
    for sg in (-1, 1):
        eye(s, 0.5 + sg * 0.27, H * 0.30, 0.125, (sg * 0.2, 0.6), (ROSE, 0.45), None); s.line([(0.5 + sg * 0.38, H * 0.02), (0.5 + sg * 0.16, H * 0.08)], INK, 0.022, 0.012)
    s.oval(0.5, H * 0.58, 0.215, 0.165, "#ff6fae", INK, 0.034); [s.oval(0.5 + sg * 0.085, H * 0.58, 0.040, 0.066, WINE, INK, 0.014) for sg in (-1, 1)]; s.line(arc(0.5, H * 1.03, 0.16, 0.10, 200, 340), INK, 0.020); s.poly([(0.80, H * 0.52), (0.74, H * 0.66), (0.80, H * 0.76), (0.86, H * 0.66)], AQUA, INK, 0.016); return s.done()


def coin(w, h):
    s = Sheet(w, h); s.oval(0.5, 0.5, 0.49, 0.49, INK); s.oval(0.5, 0.5, 0.44, 0.44, GOLD); s.oval(0.5, 0.5, 0.34, 0.34, BRASS, INK, 0.03); s.poly(np.concatenate([arc(0.5, 0.60, 0.22, 0.26, 200, 340, 20), [(0.5, 0.74)]]), LEMON, INK, 0.03); [s.line([(0.5, 0.72), (0.5 + 0.17 * math.sin(q), 0.72 - 0.34 * math.cos(q))], INK, 0.012) for q in (-0.8, -0.4, 0, 0.4, 0.8)]; return s.done()


# ------------------------------------------------------------------------------------------------ the ship
def porthole(w, h, k):
    """Brass and rivets; behind the glass the party goes on."""
    s = Sheet(w, h); s.oval(0.5, 0.5, 0.49, 0.49, INK); s.oval(0.5, 0.5, 0.455, 0.455, BRASS); [s.oval(0.5 + 0.40 * math.cos(q), 0.5 + 0.40 * math.sin(q), 0.026, 0.026, INK) for q in np.arange(10) * TWO / 10]; s.oval(0.5, 0.5, 0.345, 0.345, INK); s.oval(0.5, 0.5, 0.315, 0.315, ("#ffd76a", "#ff9a4a", "#8ff2ff")[k])
    if k == 0:
        s.poly(np.concatenate([arc(0.47, 0.60, 0.16, 0.20, 180, 360, 20), [(0.66, 0.80), (0.28, 0.80)]]), WINE); [s.oval(0.42 + 0.12 * j, 0.56, 0.030, 0.036, CREAM) for j in range(2)]
    elif k == 1:
        s.poly([(0.30, 0.78), (0.38, 0.48), (0.50, 0.40), (0.62, 0.48), (0.70, 0.78)], PLUM); s.line([(0.62, 0.50), (0.74, 0.30)], PLUM, 0.030)
    a = np.asarray(s.im).copy(); s.line([(0.32, 0.42), (0.44, 0.27)], "#ffffff", 0.018); s.line([(0.36, 0.48), (0.42, 0.40)], "#ffffff", 0.010); del a; return s.done()


def poster(w, h, k):
    """Acts of the last season, framed in gold."""
    s = Sheet(w, h, BRASS); H = h / w; s.box(0.0, 0.0, 1.0, H, 0, None, INK, 0.022); s.box(0.075, 0.075, 0.85, H - 0.15, 0, (VIOLET, "#0f7a80", "#d8641f", NAVY)[k], INK, 0.020); c2 = ("#8a66ee", "#1a9c9c", "#f08a34", "#2a44a0")[k]; cx, cy = 0.5, H * 0.52
    for j in range(14):
        q0, q1 = TWO * j / 14, TWO * (j + 0.5) / 14; P = []
        for q in np.linspace(q0, q1, 5):
            r = min(0.40 / max(abs(math.cos(q)), 1e-3), (H / 2 - 0.10) / max(abs(math.sin(q)), 1e-3)); P.append((cx + r * math.cos(q), min(max(cy + r * math.sin(q), 0.095), H - 0.095)))
        s.poly([(cx, cy)] + P, c2)
    if k == 0:                                                               # the squid who sings
        for j, x in enumerate(np.linspace(0.24, 0.76, 6)):
            stroke(s, [(0.5 + (x - 0.5) * 0.4, H * 0.62), (x, H * 0.76), (x + 0.03 * (-1) ** j, H * 0.90)], ROSE, 0.018, 0.012)
        s.poly([(0.5, H * 0.11), (0.72, H * 0.36), (0.70, H * 0.62), (0.30, H * 0.62), (0.28, H * 0.36)], ROSE, INK, 0.030); [eye(s, 0.5 + sg * 0.11, H * 0.44, 0.080, (0, 0.3), (PINK, 0.5)) for sg in (-1, 1)]; s.oval(0.5, H * 0.56, 0.045, 0.060, PLUM, INK, 0.018); [s.oval(0.5 + 0.20 * math.cos(q), H * 0.615 + 0.05 * math.sin(q), 0.020, 0.020, CREAM, INK, 0.010) for q in np.linspace(0.2, math.pi - 0.2, 7)]
    elif k == 1:                                                             # the lobster who drums
        s.poly([(0.36, H * 0.42), (0.64, H * 0.42), (0.68, H * 0.90), (0.32, H * 0.90)], RED, INK, 0.030); [s.line(arc(0.5, H * (0.56 + 0.10 * j), 0.15, 0.03, 10, 170), INK, 0.010) for j in range(4)]; s.oval(0.5, H * 0.36, 0.15, 0.15, RED, INK, 0.030); s.box(0.36, H * 0.325, 0.28, 0.075, 0.02, INK)
        for sg in (-1, 1):
            stroke(s, [(0.5 + sg * 0.14, H * 0.48), (0.5 + sg * 0.28, H * 0.42), (0.5 + sg * 0.27, H * 0.30)], RED, 0.020, 0.012); s.poly(np.concatenate([arc(0.5 + sg * 0.27, H * 0.24, 0.085, 0.105, -50, 230, 24), [(0.5 + sg * 0.27, H * 0.24)]]), RED, INK, 0.024); s.line([(0.5 + sg * 0.36, H * 0.10), (0.5 + sg * 0.20, H * 0.30)], SAND, 0.012); s.line([(0.5 + sg * 0.05, H * 0.26), (0.5 + sg * 0.12, H * 0.10)], INK, 0.008)
    elif k == 2:                                                             # the walrus with the tuba
        s.poly([(0.22, H * 0.90), (0.26, H * 0.44), (0.42, H * 0.26), (0.62, H * 0.26), (0.76, H * 0.44), (0.80, H * 0.90)], "#7a4a3a", INK, 0.030); [eye(s, 0.52 + sg * 0.10, H * 0.38, 0.055, (sg * 0.3, 0.2), ("#7a4a3a", 0.3)) for sg in (-1, 1)]; [s.oval(0.52 + sg * 0.09, H * 0.50, 0.11, 0.075, SAND, INK, 0.022) for sg in (-1, 1)]; [s.poly([(0.52 + sg * 0.07, H * 0.54), (0.52 + sg * 0.13, H * 0.54), (0.52 + sg * 0.10, H * 0.70)], CREAM, INK, 0.018) for sg in (-1, 1)]; s.line(arc(0.40, H * 0.72, 0.15, 0.13, 40, 330), INK, 0.052); s.line(arc(0.40, H * 0.72, 0.15, 0.13, 40, 330), GOLD, 0.034); s.oval(0.24, H * 0.24, 0.14, 0.11, GOLD, INK, 0.028); s.oval(0.24, H * 0.24, 0.085, 0.062, PLUM)
    else:                                                                    # the anchor that got tattooed with a heart
        s.line([(0.5, H * 0.24), (0.5, H * 0.80)], INK, 0.062); s.line(arc(0.5, H * 0.60, 0.26, 0.28, 10, 170), INK, 0.062); s.line([(0.34, H * 0.34), (0.66, H * 0.34)], INK, 0.050); s.line(arc(0.5, H * 0.19, 0.06, 0.06, 0, 360), INK, 0.036); s.line([(0.5, H * 0.24), (0.5, H * 0.80)], AQUA, 0.036); s.line(arc(0.5, H * 0.60, 0.26, 0.28, 10, 170), AQUA, 0.036); s.line([(0.34, H * 0.34), (0.66, H * 0.34)], AQUA, 0.028); s.poly([(0.5, H * 0.66), (0.33, H * 0.52), (0.36, H * 0.42), (0.45, H * 0.42), (0.5, H * 0.47), (0.55, H * 0.42), (0.64, H * 0.42), (0.67, H * 0.52)], PINK, INK, 0.028)
    return s.done()


def portrait(w, h):
    """The agent himself, in oil, over the stairs."""
    s = Sheet(w, h, BRASS, ss=2); H = h / w; s.box(0, 0, 1, H, 0, None, INK, 0.016); [s.oval(x, y, 0.030, 0.030, GOLD, INK, 0.010) for x in np.linspace(0.045, 0.955, 9) for y in (0.045, H - 0.045)]; [s.oval(x, y, 0.030, 0.030, GOLD, INK, 0.010) for x in (0.045, 0.955) for y in np.linspace(0.13, H - 0.13, 9)]; s.box(0.09, 0.09, 0.82, H - 0.18, 0, "#24124a", INK, 0.014); s.oval(0.5, H * 0.46, 0.36, 0.42, "#3b1f74")
    s.poly([(0.095, H - 0.095), (0.16, H * 0.74), (0.36, H * 0.66), (0.64, H * 0.66), (0.84, H * 0.74), (0.905, H - 0.095)], NAVY, INK, 0.016); [s.line([(0.16 + 0.10 * j, H - 0.10), (0.24 + 0.075 * j, H * 0.72)], "#7f8fe0", 0.0025) for j in range(8)]; s.poly([(0.40, H * 0.68), (0.60, H * 0.68), (0.5, H * 0.86)], CREAM, INK, 0.010); s.poly([(0.47, H * 0.72), (0.53, H * 0.72), (0.56, H * 0.88), (0.5, H * 0.91), (0.44, H * 0.88)], PINK, INK, 0.010)
    s.poly([(0.18, H * 0.56), (0.20, H * 0.36), (0.34, H * 0.24), (0.66, H * 0.24), (0.80, H * 0.36), (0.82, H * 0.56), (0.68, H * 0.72), (0.32, H * 0.72)], TEAL, INK, 0.018); s.poly([(0.24, H * 0.32), (0.26, H * 0.20), (0.40, H * 0.155), (0.62, H * 0.165), (0.76, H * 0.25), (0.75, H * 0.32), (0.60, H * 0.265), (0.42, H * 0.27)], "#9a5a26", INK, 0.014)
    [eye(s, 0.5 + sg * 0.145, H * 0.40, 0.085, (0.2, 0.2), (VIOLET, 0.42), GOLD) for sg in (-1, 1)]; [s.line([(0.5 + sg * 0.25, H * (0.29 if sg < 0 else 0.31)), (0.5 + sg * 0.07, H * 0.325)], LEMON, 0.020) for sg in (-1, 1)]
    s.poly([(0.20, H * 0.53), (0.5, H * 0.50), (0.80, H * 0.53), (0.72, H * 0.65), (0.5, H * 0.68), (0.28, H * 0.65)], PINK, INK, 0.016); s.poly([(0.25, H * 0.55), (0.5, H * 0.53), (0.75, H * 0.55), (0.68, H * 0.62), (0.5, H * 0.645), (0.32, H * 0.62)], PLUM, INK, 0.008); [s.poly([(x - 0.022, H * 0.545), (x + 0.022, H * 0.545), (x, H * 0.61)], GOLD, INK, 0.007) for x in np.linspace(0.30, 0.70, 7)]; [s.poly([(x - 0.020, H * 0.632), (x + 0.020, H * 0.632), (x, H * 0.575)], GOLD, INK, 0.007) for x in np.linspace(0.36, 0.64, 5)]
    stroke(s, [(0.70, H * 0.60), (0.88, H * 0.635)], "#7a4022", 0.018, 0.008); s.oval(0.885, H * 0.636, 0.020, 0.020, CORAL, INK, 0.006); return s.done()


def bones(w, h, k):
    """The ship's orchestra. They never stopped playing: a fiddler, a sax, a double bass."""
    s = Sheet(w, h); H = h / w; cx = 0.46
    for sg in (-1, 1):
        p = [(cx + sg * 0.08, H * 0.70), (cx + sg * 0.13, H * 0.84), (cx + sg * 0.10, H * 0.95)]; s.line(p, INK, 0.044); s.line(p, INK if False else NAVY, 0.026); s.box(cx + sg * 0.11 - 0.08, H * 0.935, 0.18, 0.07, 0.03, INK)
    s.poly([(cx - 0.20, H * 0.40), (cx + 0.20, H * 0.40), (cx + 0.15, H * 0.66), (cx + 0.24, H * 0.82), (cx + 0.04, H * 0.72), (cx - 0.04, H * 0.72), (cx - 0.24, H * 0.82), (cx - 0.15, H * 0.66)], NAVY, INK, 0.030); s.poly([(cx - 0.085, H * 0.40), (cx + 0.085, H * 0.40), (cx, H * 0.62)], CREAM, INK, 0.018); s.poly([(cx - 0.085, H * 0.40), (cx, H * 0.425), (cx + 0.085, H * 0.40), (cx + 0.085, H * 0.45), (cx, H * 0.425), (cx - 0.085, H * 0.45)], (PINK, LEMON, AQUA)[k], INK, 0.014); [s.oval(cx, H * (0.49 + 0.045 * j), 0.012, 0.012, INK) for j in range(3)]
    s.oval(cx, H * 0.255, 0.165, 0.150, CREAM, INK, 0.030); s.box(cx - 0.095, H * 0.30, 0.19, 0.095, 0.03, CREAM, INK, 0.024)
    for sg in (-1, 1):
        s.oval(cx + sg * 0.070, H * 0.255, 0.048, 0.056, INK); s.oval(cx + sg * 0.066, H * 0.262, 0.017, 0.019, (PINK, LEMON, AQUA)[k])
    s.poly([(cx, H * 0.285), (cx + 0.018, H * 0.31), (cx - 0.018, H * 0.31)], INK); [s.line([(cx - 0.06 + j * 0.04, H * 0.325), (cx - 0.06 + j * 0.04, H * 0.365)], INK, 0.006) for j in range(4)]
    s.box(cx - 0.125, H * 0.045, 0.25, H * 0.105, 0.01, INK); s.line([(cx - 0.20, H * 0.155), (cx + 0.20, H * 0.155)], INK, 0.024); s.line([(cx - 0.12, H * 0.130), (cx + 0.12, H * 0.130)], (PINK, LEMON, AQUA)[k], 0.018); arm = lambda p: (s.line(p, INK, 0.040), s.line(p, NAVY, 0.022))  # noqa: E731
    if k == 0:
        s.poly([(0.52, H * 0.36), (0.62, H * 0.30), (0.72, H * 0.34), (0.86, H * 0.30), (0.92, H * 0.37), (0.84, H * 0.44), (0.70, H * 0.43), (0.60, H * 0.47)], CORAL, INK, 0.026); s.line([(0.62, H * 0.385), (0.99, H * 0.30)], INK, 0.014); s.line([(0.50, H * 0.14), (0.98, H * 0.50)], INK, 0.020); s.line([(0.51, H * 0.146), (0.97, H * 0.493)], CREAM, 0.009); arm([(cx + 0.17, H * 0.43), (0.76, H * 0.56), (0.88, H * 0.44)]); arm([(cx - 0.17, H * 0.43), (0.18, H * 0.50), (0.34, H * 0.36)])
    elif k == 1:
        p = [(cx + 0.04, H * 0.36), (0.60, H * 0.44), (0.62, H * 0.66), (0.74, H * 0.76), (0.86, H * 0.68), (0.88, H * 0.54)]; s.line(p, INK, 0.040, 0.085); s.line(p, GOLD, 0.020, 0.062); s.oval(0.88, H * 0.52, 0.11, 0.055, GOLD, INK, 0.026); s.oval(0.88, H * 0.52, 0.07, 0.030, PLUM); [s.oval(0.615, H * (0.48 + 0.05 * j), 0.024, 0.024, CREAM, INK, 0.012) for j in range(4)]; arm([(cx + 0.17, H * 0.43), (0.76, H * 0.48), (0.64, H * 0.52)]); arm([(cx - 0.17, H * 0.43), (0.24, H * 0.60), (0.56, H * 0.62)])
    else:
        s.line([(0.78, H * 0.10), (0.80, H * 0.60)], INK, 0.034); s.line([(0.78, H * 0.10), (0.80, H * 0.60)], SAND, 0.016); s.poly([(0.68, H * 0.46), (0.92, H * 0.46), (0.94, H * 0.56), (0.88, H * 0.64), (0.99, H * 0.76), (0.94, H * 0.94), (0.64, H * 0.94), (0.60, H * 0.76), (0.70, H * 0.64), (0.64, H * 0.56)], "#a8542a", INK, 0.028); [s.line([(0.775 + 0.018 * j, H * 0.14), (0.78 + 0.022 * j, H * 0.88)], CREAM, 0.004) for j in range(3)]; s.oval(0.78, H * 0.085, 0.06, 0.05, "#a8542a", INK, 0.022); arm([(cx + 0.17, H * 0.43), (0.64, H * 0.36), (0.77, H * 0.24)]); arm([(cx - 0.17, H * 0.43), (0.26, H * 0.62), (0.74, H * 0.68)])
    return s.done()


def glass(w, h, k):
    """Tall windows of colored glass: 0 the whale, 1 the octopus with four guitars, 2 shells and waves."""
    s = Sheet(w, h, ss=2); H = h / w; frame = np.concatenate([arc(0.5, 0.5, 0.485, 0.485, 180, 360, 40), [(0.985, H - 0.015), (0.015, H - 0.015)]]); s.poly(frame, INK); inner = np.concatenate([arc(0.5, 0.5, 0.435, 0.435, 180, 360, 40), [(0.935, H - 0.065), (0.065, H - 0.065)]]); s.poly(inner, ("#1f78c8", "#0f8a8f", "#2a4ab8")[k]); mask = np.asarray(s.im).copy()
    for j in range(9):                                                       # bands of water
        y = H * (0.10 + 0.105 * j); x = np.linspace(0, 1, 40); s.poly(np.concatenate([np.stack([x, y + 0.035 * np.sin(x * 9 + j * 1.7)], 1), np.stack([x[::-1], y + 0.115 + 0.035 * np.sin(x[::-1] * 9 + j * 1.7)], 1)]), (("#3aa2ea", "#8fd8ff", "#1f5fc0"), ("#1fb0a8", "#8ff0d8", "#0a6a78"), ("#4a7af0", "#b0c8ff", "#5a3ad0"))[k][j % 3], INK, 0.014)
    s.oval(0.5, H * 0.24, 0.20, 0.20, LEMON, INK, 0.028); [s.line([(0.5 + 0.23 * math.cos(q), H * 0.24 + 0.23 * math.sin(q)), (0.5 + 0.40 * math.cos(q), H * 0.24 + 0.40 * math.sin(q))], GOLD, 0.014) for q in np.arange(12) * TWO / 12]
    if k == 0:
        s.poly([(0.10, H * 0.56), (0.20, H * 0.46), (0.52, H * 0.43), (0.78, H * 0.50), (0.90, H * 0.42), (0.94, H * 0.52), (0.82, H * 0.60), (0.55, H * 0.68), (0.22, H * 0.67)], "#2f5fe0", INK, 0.028); s.poly([(0.10, H * 0.57), (0.40, H * 0.60), (0.55, H * 0.68), (0.22, H * 0.67)], CREAM, INK, 0.014); eye(s, 0.30, H * 0.54, 0.050, (0, 0.2), ("#2f5fe0", 0.3), GOLD); s.poly([(0.44, H * 0.62), (0.60, H * 0.76), (0.50, H * 0.78), (0.38, H * 0.64)], NAVY, INK, 0.016)
    elif k == 1:
        for j in range(8):
            q = math.pi * (j + 0.5) / 8; stroke(s, [(0.5 + 0.10 * math.cos(q), H * 0.58), (0.5 + 0.34 * math.cos(q), H * (0.62 + 0.10 * math.sin(q))), (0.5 + 0.38 * math.cos(q + 0.2), H * (0.68 + 0.16 * math.sin(q)))], PINK, 0.030, 0.014, 0.014)
        s.oval(0.5, H * 0.48, 0.20, 0.23, PINK, INK, 0.028); [eye(s, 0.5 + sg * 0.085, H * 0.50, 0.062, (sg * 0.3, 0.2), (PINK, 0.3)) for sg in (-1, 1)]
    else:
        for y, c in ((0.52, CORAL), (0.68, ROSE), (0.84, GOLD)):
            for x in (0.22, 0.5, 0.78):
                s.poly(np.concatenate([arc(x, H * y, 0.13, 0.15, 180, 360, 20), [(x, H * y + 0.07)]]), c, INK, 0.020); [s.line([(x, H * y + 0.05), (x + 0.10 * math.sin(q), H * y - 0.11 * math.cos(q))], INK, 0.006) for q in (-0.8, -0.3, 0.3, 0.8)]
    im = np.asarray(s.im).copy(); out = mask[..., 3] == 0; im[out] = 0; s.im = Image.fromarray(im); s.d = ImageDraw.Draw(s.im); s.line(np.concatenate([frame, frame[:1]]), INK, 0.018); s.line(np.concatenate([arc(0.5, 0.5, 0.452, 0.452, 180, 360, 40), [(0.952, H - 0.048), (0.048, H - 0.048), (0.048, 0.5)]]), BRASS, 0.017); s.line([(0.5, 0.04), (0.5, H - 0.05)], INK, 0.010); [s.line([(0.06, H * y), (0.94, H * y)], INK, 0.010) for y in (0.36, 0.62)]; return s.done()


def drape(w, h):
    """Red velvet with a gold fringe, gathered to one side."""
    s = Sheet(w, h, ss=2); H = h / w; n = 7
    for k in range(n):
        x0, x1 = k / n, (k + 1) / n; b = lambda x: H * (0.97 - 0.30 * x ** 1.6)  # noqa: E731
        s.poly([(x0, 0), (x1, 0), (x1 * 0.80, b(x1)), (x0 * 0.80, b(x0))], RED if k % 2 else "#b01c30", INK, 0.010); s.poly([(x0 + 0.02, 0), (x0 + 0.05, 0), (x0 * 0.8 + 0.035, b(x0) - 0.03), (x0 * 0.8 + 0.02, b(x0) - 0.03)], "#ff6a70")
    x = np.linspace(0, 1, 40); s.line(np.stack([x * 0.80, H * (0.955 - 0.30 * x ** 1.6)], 1), INK, 0.030); s.line(np.stack([x * 0.80, H * (0.955 - 0.30 * x ** 1.6)], 1), GOLD, 0.017); s.box(0, 0, 1, 0.06, 0, GOLD, INK, 0.014); return s.done()


def trim(w, h):
    """A band of gold shells and rope for every edge on board."""
    s = Sheet(w, h, WINE, ss=2); H = h / w; n = 22
    for k in range(n):
        x = (k + 0.5) / n; s.poly(np.concatenate([arc(x, H * 0.78, 0.0195, H * 0.62, 180, 360, 16)]), GOLD if k % 2 else BRASS, INK, 0.0035); [s.line([(x, H * 0.76), (x + 0.0135 * math.sin(q), H * 0.76 - H * 0.52 * math.cos(q))], INK, 0.0009) for q in (-0.7, 0, 0.7)]
    s.box(0, H * 0.80, 1, H * 0.20, 0, GOLD, INK, 0.0030); [s.line([(k / 70, H * 0.98), ((k + 0.7) / 70, H * 0.82)], INK, 0.0009) for k in range(70)]; s.line([(0, H * 0.03), (1, H * 0.03)], INK, 0.0025); return s.done()


# ------------------------------------------------------------------------------------------------ inside him
def bar(w, h):
    """The bar at the back of his belly. Everything is off."""
    s = Sheet(w, h, "#2a0f3e", ss=2); H = h / w; g = np.random.default_rng(6); s.box(0, 0, 1, H, 0, None, INK, 0.012)
    for y in (0.36, 0.68):
        s.box(0.02, H * y, 0.96, H * 0.05, 0, "#8a4a2a", INK, 0.006)
        for k in range(15):
            x = 0.045 + k * 0.064; c = (PINK, LEMON, AQUA, CORAL, MINT, VIOLET)[g.integers(6)]; b = H * y; hh = H * g.uniform(0.17, 0.27); s.poly([(x - 0.020, b), (x - 0.020, b - hh * 0.62), (x - 0.007, b - hh * 0.75), (x - 0.007, b - hh), (x + 0.007, b - hh), (x + 0.007, b - hh * 0.75), (x + 0.020, b - hh * 0.62), (x + 0.020, b)], c, INK, 0.0055); s.box(x - 0.015, b - hh * 0.48, 0.030, hh * 0.24, 0.002, CREAM, INK, 0.002); s.line([(x - 0.012, b - hh * 0.55), (x - 0.012, b - hh * 0.08)], "#ffffff", 0.0016)
    s.box(0, H * 0.80, 1, H * 0.20, 0, WINE, INK, 0.008); [s.poly([(k / 14 + 0.01, H * 0.84), ((k + 1) / 14 - 0.01, H * 0.84), ((k + 0.5) / 14, H * 0.96)], GOLD, INK, 0.003) for k in range(14)]; return s.done()


def bus(w, h):
    """The front of a tour bus that took a wrong turn."""
    s = Sheet(w, h); H = h / w; s.poly([(0.04, H * 0.97), (0.03, H * 0.20), (0.10, H * 0.05), (0.90, H * 0.05), (0.97, H * 0.20), (0.96, H * 0.97)], GOLD, INK, 0.030); s.poly([(0.035, H * 0.62), (0.965, H * 0.62), (0.96, H * 0.97), (0.04, H * 0.97)], RED, INK, 0.018); s.poly([(0.09, H * 0.56), (0.11, H * 0.16), (0.89, H * 0.16), (0.91, H * 0.56)], "#1d5a78", INK, 0.026); s.poly([(0.09, H * 0.56), (0.10, H * 0.40), (0.50, H * 0.46), (0.90, H * 0.36), (0.91, H * 0.56)], "#6fd04a"); s.line([(0.5, H * 0.16), (0.5, H * 0.56)], INK, 0.014)
    for sg in (-1, 1):
        eye(s, 0.5 + sg * 0.32, H * 0.745, 0.095, (-sg * 0.2, 0.5), (RED, 0.40), LEMON); s.poly([(0.5 + sg * 0.12, H * 0.20), (0.5 + sg * 0.30, H * 0.20), (0.5 + sg * 0.18, H * 0.36)], "#9adcf0")
    grin(s, 0.5, H * 0.80, 0.36, H * 0.14, 8, "#dfe6f0", INK, None, 0.010, 3); return s.done()


def radio(w, h):
    """The pirate station: a skull fish at the microphone, one eye patched, headphones on."""
    s = Sheet(w, h); H = h / w; s.poly([(0.14, H * 0.98), (0.20, H * 0.62), (0.80, H * 0.62), (0.86, H * 0.98)], WINE, INK, 0.030); s.oval(0.50, H * 0.36, 0.33, 0.33, CREAM, INK, 0.036); s.poly([(0.32, H * 0.52), (0.68, H * 0.52), (0.64, H * 0.70), (0.36, H * 0.70)], CREAM, INK, 0.030); [s.line([(0.38 + 0.06 * j, H * 0.58), (0.38 + 0.06 * j, H * 0.69)], INK, 0.010) for j in range(5)]
    s.oval(0.36, H * 0.37, 0.095, 0.105, INK); s.oval(0.37, H * 0.38, 0.034, 0.038, PINK); s.oval(0.64, H * 0.37, 0.10, 0.11, INK); s.line([(0.20, H * 0.24), (0.86, H * 0.44)], INK, 0.018); s.poly([(0.5, H * 0.44), (0.535, H * 0.49), (0.465, H * 0.49)], INK); s.poly([(0.16, H * 0.24), (0.30, H * 0.06), (0.70, H * 0.06), (0.84, H * 0.24), (0.5, H * 0.17)], RED, INK, 0.030); [s.oval(0.34 + 0.11 * j, H * 0.125, 0.022, 0.022, CREAM) for j in range(4)]
    s.line(arc(0.5, H * 0.34, 0.39, 0.38, 190, 350), INK, 0.026); [s.box(0.5 + sg * 0.39 - 0.060, H * 0.31, 0.12, 0.20, 0.05, LEMON, INK, 0.028) for sg in (-1, 1)]; stroke(s, [(0.90, H * 0.98), (0.88, H * 0.74), (0.68, H * 0.66)], "#9aa0b8", 0.016, 0.012); s.oval(0.62, H * 0.655, 0.070, 0.055, GOLD, INK, 0.024, turn=0.4); return s.done()


def neon(w, h, k):
    """Bent tubes: a fish that is only bones, a glass, a heart with an anchor, a guitar."""
    s = Sheet(w, h, ss=3); P = {0: ([[(0.10, 0.52), (0.72, 0.52)], [(0.72, 0.52), (0.95, 0.30)], [(0.72, 0.52), (0.95, 0.74)], [(0.30, 0.34), (0.34, 0.70)], [(0.43, 0.32), (0.47, 0.72)], [(0.56, 0.36), (0.59, 0.68)]], AQUA), 1: ([[(0.14, 0.20), (0.86, 0.20), (0.50, 0.56), (0.14, 0.20)], [(0.50, 0.56), (0.50, 0.86)], [(0.30, 0.88), (0.70, 0.88)], [(0.62, 0.34), (0.84, 0.06)]], LEMON), 2: ([[(0.5, 0.90), (0.12, 0.48), (0.10, 0.28), (0.22, 0.16), (0.38, 0.16), (0.5, 0.30), (0.62, 0.16), (0.78, 0.16), (0.90, 0.28), (0.88, 0.48), (0.5, 0.90)]], PINK), 3: ([[(0.44, 0.56), (0.92, 0.10)], [(0.10, 0.62), (0.22, 0.48), (0.34, 0.54), (0.46, 0.42), (0.58, 0.54), (0.46, 0.66), (0.52, 0.78), (0.36, 0.92), (0.16, 0.86), (0.10, 0.62)]], CORAL)}[k]
    extra = {0: [(arc(0.17, 0.50, 0.13, 0.17, 0, 360), PINK)], 1: [(arc(0.40, 0.33, 0.06, 0.06, 0, 360), PINK)], 2: [([(0.5, 0.34), (0.5, 0.72)], AQUA), (arc(0.5, 0.56, 0.15, 0.15, 20, 160), AQUA)], 3: [(arc(0.33, 0.70, 0.07, 0.07, 0, 360), AQUA)]}[k]
    for w_, f in ((0.052, 0), (0.030, 1), (0.012, 2)):
        for p, c in [(q, P[1]) for q in P[0]] + extra:
            s.line(p, (INK, c, "#ffffff")[f], w_)
    return s.done()


# ------------------------------------------------------------------------------------------------ the storm in the drawer
def forkfish(w, h, k):
    """Cutlery that has turned into fish: fork, spoon, knife. Heads up."""
    s = Sheet(w, h); H = h / w; st, sh = "#dfe9f5", "#8fa6c4"
    if k == 0:
        s.poly([(0.36, H * 0.42), (0.64, H * 0.42), (0.60, H * 0.80), (0.92, H * 0.98), (0.5, H * 0.92), (0.08, H * 0.98), (0.40, H * 0.80)], st, INK, 0.080); [s.poly([(x - 0.085, H * 0.30), (x - 0.065, H * 0.015), (x + 0.065, H * 0.015), (x + 0.085, H * 0.30)], st, INK, 0.075) for x in (0.13, 0.375, 0.625, 0.87)]; s.poly(np.concatenate([[(0.03, H * 0.22), (0.97, H * 0.22)], arc(0.5, H * 0.32, 0.47, H * 0.14, 0, 180, 24)]), st, INK, 0.080); s.poly([(0.10, H * 0.24), (0.90, H * 0.24), (0.90, H * 0.30), (0.10, H * 0.30)], st)
        [eye(s, 0.5 + sg * 0.20, H * 0.315, 0.150, (sg * 0.2, -0.4)) for sg in (-1, 1)]; s.line(arc(0.5, H * 0.385, 0.16, 0.10, 15, 165), INK, 0.040)
    elif k == 1:
        s.poly([(0.38, H * 0.36), (0.62, H * 0.36), (0.60, H * 0.80), (0.92, H * 0.98), (0.5, H * 0.92), (0.08, H * 0.98), (0.40, H * 0.80)], st, INK, 0.080); s.oval(0.5, H * 0.215, 0.44, H * 0.205, st, INK, 0.090); s.oval(0.54, H * 0.225, 0.32, H * 0.150, sh); [eye(s, 0.5 + sg * 0.17, H * 0.17, 0.145, (sg * 0.3, 0.2), (PINK, 0.35)) for sg in (-1, 1)]; s.oval(0.5, H * 0.285, 0.10, 0.085, PLUM, INK, 0.045)
    else:
        s.poly([(0.22, H * 0.50), (0.18, H * 0.12), (0.50, H * 0.01), (0.80, H * 0.10), (0.78, H * 0.50)], st, INK, 0.100); s.line([(0.68, H * 0.12), (0.66, H * 0.46)], sh, 0.050); s.poly([(0.28, H * 0.50), (0.72, H * 0.50), (0.66, H * 0.82), (0.95, H * 0.98), (0.5, H * 0.92), (0.05, H * 0.98), (0.34, H * 0.82)], RED, INK, 0.090); eye(s, 0.42, H * 0.20, 0.180, (-0.3, 0.1), (st, 0.3)); s.line([(0.24, H * 0.31), (0.60, H * 0.29)], INK, 0.045)
    return s.done()


def dish(w, h):
    """A dinner plate, blue pattern, somebody has finished the fish."""
    s = Sheet(w, h); s.oval(0.5, 0.5, 0.49, 0.49, INK); s.oval(0.5, 0.5, 0.465, 0.465, CREAM); s.line(arc(0.5, 0.5, 0.41, 0.41, 0, 360, 90), "#2a5ad0", 0.012); [s.poly(np.concatenate([arc(0.5 + 0.375 * math.cos(q), 0.5 + 0.375 * math.sin(q), 0.034, 0.034, 0, 360, 14)]), "#2a5ad0") for q in np.arange(18) * TWO / 18]; s.oval(0.5, 0.5, 0.31, 0.31, "#f3dfb4", INK, 0.012); s.line([(0.28, 0.5), (0.66, 0.5)], INK, 0.014); [s.line([(0.36 + 0.07 * j, 0.42 - 0.02 * (j == 1)), (0.38 + 0.07 * j, 0.58 + 0.02 * (j == 1))], INK, 0.011) for j in range(4)]; s.poly([(0.66, 0.5), (0.76, 0.40), (0.76, 0.60)], INK); s.oval(0.27, 0.5, 0.055, 0.065, CREAM, INK, 0.02); s.oval(0.26, 0.485, 0.014, 0.014, INK); return s.done()


def bubble(w, h):
    s = Sheet(w, h); s.line(arc(0.44, 0.56, 0.38, 0.38, 0, 360, 90), INK, 0.034); s.line(arc(0.44, 0.56, 0.355, 0.355, 0, 360, 90), "#bff6ff", 0.016); s.line(arc(0.44, 0.56, 0.24, 0.24, 195, 260), "#ffffff", 0.030); s.oval(0.60, 0.72, 0.035, 0.035, "#ffffff"); s.line(arc(0.86, 0.15, 0.10, 0.10, 0, 360, 50), INK, 0.026); s.line(arc(0.86, 0.15, 0.10, 0.10, 0, 360, 50), "#bff6ff", 0.012); return s.done()


def arrow(w, h):
    """This way: three fish that swim in a hurry."""
    s = Sheet(w, h); H = h / w; s.box(0.01, 0.01, 0.98, H - 0.02, 0.06, "#7a4026", INK, 0.028); s.line([(0.05, H * 0.16), (0.95, H * 0.13)], "#a8683c", 0.008); s.line([(0.05, H * 0.88), (0.95, H * 0.90)], "#a8683c", 0.008)
    for k in range(3):
        x = 0.10 + k * 0.285; c = (LEMON, CREAM, LEMON)[k]; s.poly([(x - 0.02, H * 0.22), (x + 0.10, H * 0.36), (x + 0.15, H * 0.17), (x + 0.27, H * 0.50), (x + 0.15, H * 0.83), (x + 0.10, H * 0.64), (x - 0.02, H * 0.78), (x + 0.045, H * 0.50)], c, INK, 0.022); s.oval(x + 0.185, H * 0.44, 0.018, 0.018, INK)
    return s.done()


CELLS = [("fans", 1420, 250), ("eyes0", 256, 136), ("eyes1", 256, 136), ("eyes2", 256, 136), ("eyes3", 256, 136), ("keys", 1024, 84), ("cassette0", 620, 390), ("cassette1", 330, 208), ("cassette2", 330, 208), ("reel", 200, 200), ("woofer0", 220, 220), ("woofer1", 220, 220), ("weeds0", 270, 270), ("weeds1", 270, 270), ("weeds2", 250, 330), ("star", 130, 130), ("crab", 260, 190), ("snail", 220, 180), ("turtle", 240, 160), ("seahorse", 200, 330), ("note0", 120, 96), ("note1", 120, 96), ("note2", 120, 96), ("ray", 330, 180), ("piggy", 270, 220), ("coin", 120, 120),
         ("porthole0", 170, 170), ("porthole1", 170, 170), ("porthole2", 170, 170), ("poster0", 200, 280), ("poster1", 200, 280), ("poster2", 200, 280), ("poster3", 200, 280), ("portrait", 330, 400), ("bones0", 250, 380), ("bones1", 250, 380), ("bones2", 250, 380), ("glass0", 200, 390), ("glass1", 200, 390), ("glass2", 200, 390), ("drape", 300, 330), ("trim", 800, 64), ("bar", 420, 210), ("bus", 300, 250), ("radio", 250, 310), ("neon0", 190, 190), ("neon1", 190, 190), ("neon2", 190, 190), ("neon3", 190, 190),
         ("forkfish0", 84, 300), ("forkfish1", 84, 300), ("forkfish2", 70, 300), ("dish", 220, 220), ("bubble", 120, 120), ("arrow", 330, 165), ("paint", 164, 164)]


def _pack():
    at, top = {}, np.full(SIZE, 3)
    for name, w, h in sorted(CELLS, key=lambda c: (-c[2], -c[1])):
        y, x = min((int(top[x:x + w + 6].max()), x) for x in range(3, SIZE - w - 2, 4))
        if y + h + 3 > SIZE:
            raise SystemExit("the picture sheet is full at %s (y %d)" % (name, y))
        at[name] = (x, y, w, h); top[x:x + w + 6] = y + h + 6
    return at


AT = _pack()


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
    with multiprocessing.get_context("fork").Pool(4) as pool:
        for name, q in pool.imap_unordered(_one, list(AT)):
            x, y, w, h = AT[name]; a[y:y + h, x:x + w] = q
    a = bleed(a); return tg.out(a[..., :3], None, 0.9, alpha=a[..., 3])


# ------------------------------------------------------------------------------------------------
# what the sea is made of
def flat_paint(size=256, rev=""):
    n = tg.n01(size, 5, 5, 2); g = tg.n01(size, 40, 2, 3); return tg.out(np.ones((size, size, 3)) * (0.86 + 0.14 * n + 0.05 * (g - 0.5))[..., None], None, 0.9)


def cast(size=2048, rev=""):
    """The skins of the game's own creatures (campaign/speed/v055/tracks/sunken-cost/cast/cast.py packed them)."""
    a = np.asarray(Image.open("/home/you/ashfall/campaign/speed/v055/tracks/sunken-cost/cast/cast.png").convert("RGB"), float) / 255.0; return tg.out(a, None, 0.9)


def sand(size=1024, rev=""):
    """The sea bed, 64 m a tile: ripples as brush strokes, nets of light, shells and picks."""
    X, Y = nz.grid(size); n = tg.n01(size, 3, 5, 31, warp=0.8); m = tg.n01(size, 12, 3, 32); lay = (n > 0.47).astype(int) + (n > 0.60); a = np.stack([_col(q) for q in ("#b79a72", "#cdb286", "#e0c89c")])[lay]; a = a * (0.95 + 0.08 * m)[..., None]
    w = Y * 26 + 1.1 * np.sin(TWO * (X * 2 + 0.3 * np.sin(TWO * Y))) + 1.5 * (tg.n01(size, 4, 3, 33) - 0.5) * 2; q = np.abs((w % 1) - 0.5); on = tg.smooth(0.42, 0.50, tg.n01(size, 7, 3, 34)); a = _lay(a, 0.75 * on * tg.smooth(0.085, 0.055, q), "#b08a5a"); a = _lay(a, 0.6 * on * tg.smooth(0.045, 0.03, np.abs(q - 0.13)), "#fff3cf")
    net = nz.tile_ridged(size, 6, 2, seed=35); a = _lay(a, 0.85 * tg.smooth(0.835, 0.865, net), "#fffbe4"); a = _lay(a, 0.35 * tg.smooth(0.76, 0.80, net), "#fff3c8")
    for f, cols, r0, sd, keep in ((14, (CORAL, PINK, LEMON), 0.0100, 5, 0.26), (22, (CREAM, "#b88a5a", "#8fd8d0"), 0.0062, 6, 0.36)):
        i, j = np.floor(X * f).astype(int) % f, np.floor(Y * f).astype(int) % f; ox, oy = nz.rand01(i, j, seed=sd) * 0.5 + 0.25, nz.rand01(i, j, seed=sd + 9) * 0.5 + 0.25; on = nz.rand01(i, j, seed=sd + 3) < keep; u, v = X * f % 1 - ox, Y * f % 1 - oy; d = np.hypot(u, v) / f; th = np.arctan2(v, u) + 6 * nz.rand01(i, j, seed=sd + 5); rr = r0 * (0.80 + (0.30 * np.cos(5 * th) if f == 14 else 0.14 * np.cos(2 * th))); a = _lay(a, on * (d < rr + 0.0022), INK); c = np.stack([_col(z) for z in cols])[(nz.rand01(i, j, seed=sd + 7) * 3).astype(int) % 3]; k = (on & (d < rr))[..., None]; a = np.where(k, c, a)
    return tg.out(np.clip(a, 0, 1), None, 0.9)


def rock(size=512, rev=""):
    """Cliffs of basalt, 84 m a tile: tall columns with a lit and a dark flank, ink between them, a slanting break here and there. Neutral, tinted by the vertex color."""
    X, Y = nz.grid(size); C = 9; wx = 0.010 * np.sin(TWO * (Y * 2 + 0.3 * np.sin(TWO * X))) + 0.006 * np.sin(TWO * (Y * 3 + X)); x = (X + wx) * C; i = np.floor(x).astype(int); u = x - i; k = i % C; n = tg.n01(size, 9, 4, 41); R = 2
    off = nz.rand01(k, seed=11); y = Y * R + off + 0.16 * (u - 0.5) * np.where(k % 2, 1, -1); j = np.floor(y).astype(int); v = y - j; jj = j % R; tone = nz.rand01(k, jj, seed=5); val = 0.50 + 0.24 * tone + 0.10 * (n - 0.5); e1, e2 = 0.26 + 0.05 * np.sin(TWO * (Y * 2 + k / 5.0)), 0.72 + 0.05 * np.sin(TWO * (Y * 3 + k / 3.0)); val = np.where(u < e1, val + 0.20, val); val = np.where(u > e2, val - 0.20, val); val = val * (0.86 + 0.24 * v); a = np.dstack([val * 0.93, val * 0.98, val * 1.07])
    hatch = (((X * 40 + Y * 40) % 1) < 0.26) & (u > e2 - 0.16) & (u < e2) & (tg.n01(size, 5, 3, 42) > 0.50); a = _lay(a, 0.45 * hatch, "#2a3050"); e = np.minimum(u, 1 - u); w = 0.040 + 0.050 * nz.rand01(k, seed=7) + 0.05 * tg.n01(size, 6, 3, 44); a = _lay(a, tg.smooth(w, w * 0.7, e), INK); brk = (tg.n01(size, 7, 3, 45) > 0.40) | (u < 0.45); a = _lay(a, brk * tg.smooth(0.016, 0.009, np.minimum(v, 1 - v)), INK)
    chip = np.hypot((u - 0.5) * 1.0, (v - 0.35 - 0.4 * tone) * 5.0) - 0.16 * tone - 0.05 * n; a = _lay(a, 0.75 * tg.smooth(0.05, 0.0, np.abs(chip) * 2.2) * (tone > 0.45) * (v < 0.9), INK); return tg.out(np.clip(a, 0, 1), None, 0.9)


def hull(size=512, rev=""):
    """Ship's plates, 22 m a tile: riveted rows, rust that wept, barnacles. Neutral, tinted by the vertex color."""
    X, Y = nz.grid(size); R, C = 5, 3; r = np.floor(Y * R).astype(int); x = X * C + 0.5 * (r % 2) * 0 + (r % 3) / 3.0; c = np.floor(x).astype(int) % C; u, v = x - np.floor(x), Y * R - r; e = np.minimum(np.minimum(u, 1 - u) / C, np.minimum(v, 1 - v) / R); n = tg.n01(size, 4, 5, 51, warp=0.7); tone = nz.rand01(r, c, seed=2); val = 0.84 + 0.14 * tone + 0.08 * (n - 0.5); a = np.ones((size, size, 3)) * val[..., None]
    a = _lay(a, tg.smooth(0.0050, 0.0030, e), INK); a = _lay(a, 0.6 * tg.smooth(0.012, 0.014, e) * tg.smooth(0.024, 0.020, e) * (v > 0.5), "#ffffff"); ru = (u * 8) % 1; near = (np.minimum(v, 1 - v) / R > 0.018) & (np.minimum(v, 1 - v) / R < 0.044); d = np.hypot((ru - 0.5) / 8 / C, np.minimum(v, 1 - v) / R - 0.031); a = _lay(a, 0.8 * near * tg.smooth(0.0060, 0.0045, d), "#3a3f60")
    weep = nz.fbm2(X * 22, Y * 2, 3, seed=54, period=2) * 0.5 + 0.5; a = _lay(a, 0.75 * tg.smooth(0.60, 0.63, 0.6 * weep + 0.4 * n) * tg.smooth(0.30, 0.55, n), "#c05a30"); a = _lay(a, 0.8 * tg.smooth(0.665, 0.685, 0.6 * weep + 0.4 * n) * tg.smooth(0.30, 0.55, n), "#7a2f28")
    f1, f2, cid = nz.tile_worley(size, 26, 55); on = tg.n01(size, 3, 4, 56) > 0.62; a = _lay(a, on * (f1 < 0.42), INK); a = _lay(a, on * (f1 < 0.32), "#d8efe6"); a = _lay(a, on * (f1 < 0.11), INK); return tg.out(np.clip(a, 0, 1), None, 0.9)


def damask(size=512, rev=""):
    """Wallpaper of the grand saloon, 10 m a tile: gold shells and waves on red velvet."""
    X, Y = nz.grid(size); a = np.ones((size, size, 3)) * _col("#b81f38"); a = a * (0.94 + 0.10 * tg.n01(size, 30, 2, 61))[..., None]; a = _lay(a, 0.9 * (((X * 8) % 1) < 0.5), "#a01830"); s = Sheet(size, size, ss=2); g = lambda x, y, k: [(x + dx, y + dy, k) for dx in (-1, 0, 1) for dy in (-1, 0, 1)]  # noqa: E731
    for x0, y0, k0 in ((0.25, 0.25, 0), (0.75, 0.75, 0), (0.75, 0.25, 1), (0.25, 0.75, 1)):
        for x, y, k in g(x0, y0, k0):
            if not (-0.3 < x < 1.3 and -0.3 < y < 1.3):
                continue
            if k == 0:
                s.poly(np.concatenate([arc(x, y + 0.02, 0.135, 0.150, 190, 350, 24), [(x + 0.03, y + 0.11), (x - 0.03, y + 0.11)]]), GOLD, WINE, 0.012); [s.line([(x, y + 0.10), (x + 0.115 * math.sin(q), y + 0.015 - 0.115 * math.cos(q))], WINE, 0.0040) for q in (-1.0, -0.5, 0, 0.5, 1.0)]; s.oval(x, y + 0.125, 0.030, 0.020, BRASS, WINE, 0.008)
            else:
                for sg in (-1, 1):
                    q = np.radians(np.linspace(-90, 330, 40)); rr = np.linspace(0.105, 0.018, 40); s.line(np.stack([x + sg * (0.075 + rr * np.cos(q) * 0.7), y + rr * np.sin(q)], 1), BRASS, 0.010, 0.005)
                s.poly([(x, y - 0.13), (x + 0.028, y), (x, y + 0.13), (x - 0.028, y)], GOLD, WINE, 0.008)
    f = s.done(); k = f[..., 3:4]; a = a * (1 - k) + f[..., :3] * k; return tg.out(np.clip(a, 0, 1), None, 0.9)


def parquet(size=512, rev=""):
    """The dance floor of the liner, 20 m a tile: checks of honey and mahogany, laid in stripes, waxed for a hundred years."""
    X, Y = nz.grid(size); f = 4; i, j = np.floor(X * f).astype(int), np.floor(Y * f).astype(int); u, v = X * f - i, Y * f - j; odd = (i + j) % 2; p = np.where(odd == 0, u, v); b = np.floor(p * 5).astype(int); a = np.where((odd == 0)[..., None], _col("#e2a052"), _col("#8f4524")); a = a * (0.88 + 0.20 * nz.rand01(i, j, b, seed=3))[..., None]; grain = nz.fbm2(np.where(odd == 0, X * 90, X * 9), np.where(odd == 0, Y * 9, Y * 90), 2, seed=71, period=9); a = a * (1 + 0.10 * grain)[..., None]
    a = _lay(a, 0.75 * (np.abs(p * 5 % 1 - 0.5) > 0.462), "#4a1f1a"); e = np.minimum(np.minimum(u, 1 - u), np.minimum(v, 1 - v)); a = _lay(a, e < 0.020, INK); d = np.abs(u - 0.5) + np.abs(v - 0.5); a = _lay(a, (d < 0.17), INK); a = _lay(a, (d < 0.14), GOLD); a = _lay(a, d < 0.065, RED); return tg.out(np.clip(a, 0, 1), None, 0.9)


def planks(size=512, rev=""):
    """Boards, 12 m a tile: deck, pier, crates, piano sides. Neutral warm, tinted by the vertex color."""
    X, Y = nz.grid(size); R = 7; r = np.floor(Y * R).astype(int); v = Y * R - r; x = X * 2 + nz.rand01(r, seed=1); c = np.floor(x).astype(int) % 2; u = x - np.floor(x); g = nz.fbm2(X * 6, Y * 70, 3, seed=81, period=2); val = 0.80 + 0.17 * nz.rand01(r, c, seed=2) + 0.10 * g; a = np.dstack([val, val * 0.93, val * 0.84]); a = _lay(a, 0.5 * tg.smooth(0.18, 0.26, g), "#6a4030"); e = np.minimum(np.minimum(v, 1 - v) / R, np.minimum(u, 1 - u) / 2); a = _lay(a, tg.smooth(0.0075, 0.0045, e), INK); d = np.hypot((np.minimum(u, 1 - u) / 2 - 0.022), (np.abs(v - 0.5) - 0.24) / R); a = _lay(a, d < 0.0065, INK); return tg.out(np.clip(a, 0, 1), None, 0.9)


def tape(size=256, rev=""):
    """Cassette tape, 8 m a tile, one ribbon wide: near black brown, a wide wet shine that wanders, ink at both edges (y runs across)."""
    X, Y = nz.grid(size); a = np.ones((size, size, 3)) * _col("#54291f"); w = Y + 0.13 * np.sin(TWO * X) + 0.05 * np.sin(TWO * 2 * X); a = _lay(a, tg.smooth(0.17, 0.155, np.abs(w - 0.40)), "#8a4526"); a = _lay(a, tg.smooth(0.085, 0.070, np.abs(w - 0.42)), "#e08a3c"); a = _lay(a, tg.smooth(0.022, 0.012, np.abs(w - 0.45)), "#ffe9b8"); a = _lay(a, tg.smooth(0.035, 0.022, np.abs(w - 0.80)), "#8a4526"); a = _lay(a, tg.smooth(0.095, 0.075, np.minimum(Y, 1 - Y)), INK); return tg.out(np.clip(a, 0, 1), None, 0.9)


def flesh(size=512, rev=""):
    """The inside of a talent agent, 26 m a tile: folds, veins, halftone."""
    X, Y = nz.grid(size); n = tg.n01(size, 3, 4, 91, warp=0.9); w = Y * 5 + 0.40 * np.sin(TWO * (X * 2 + 0.2 * np.sin(TWO * Y))) + 0.5 * (n - 0.5); q = w % 1; a = np.ones((size, size, 3)) * _col("#e0407e"); a = _lay(a, tg.smooth(0.44, 0.48, q), "#c22a6c"); a = _lay(a, tg.smooth(0.74, 0.78, q), "#9a1c5c"); a = _lay(a, tg.smooth(0.05, 0.03, np.abs(q - 0.18)), "#ff8cb4"); a = _lay(a, tg.smooth(0.045, 0.028, np.minimum(q, 1 - q)), "#3a0c34")
    f = 34; u, v = (X + Y) * f, (X - Y) * f; d = np.hypot(u % 1 - 0.5, v % 1 - 0.5); a = _lay(a, 0.6 * (d < 0.40 * np.clip((q - 0.40) * 3.4, 0, 1) * (q < 0.74)), "#7a1450"); ve = nz.tile_ridged(size, 3, 3, seed=92); a = _lay(a, 0.9 * tg.smooth(0.925, 0.945, ve), "#4a2ab8"); return tg.out(np.clip(a, 0, 1), None, 0.9)


def disco(size=512, rev=""):
    """The dance floor, 24 m a tile: four by four lit squares. Shifted by half a tile every square changes color: that is how it blinks."""
    X, Y = nz.grid(size); f = 4; i, j = np.floor(X * f).astype(int) % f, np.floor(Y * f).astype(int) % f; u, v = X * f % 1, Y * f % 1; e = np.minimum(np.minimum(u, 1 - u), np.minimum(v, 1 - v)); cols = np.stack([_col(q) for q in (PINK, "#2a1a6a", LEMON, "#1a2a80", AQUA, "#3a1a70", CORAL, "#241a5e")]); pick = np.array([[0, 5, 2, 7], [3, 4, 1, 6], [1, 6, 3, 4], [2, 7, 0, 5]]); a = cols[pick[i, j]]; lit = (pick[i, j] % 2 == 0); d = np.hypot(u - 0.5, v - 0.5); a = _lay(a, 0.75 * lit * tg.smooth(0.34, 0.08, d), "#fffbe0"); a = _lay(a, 0.35 * ~lit * tg.smooth(0.34, 0.08, d), "#6a5ae0"); a = _lay(a, e < 0.050, INK); return tg.out(np.clip(a, 0, 1), None, 0.9)


def coral(size=512, rev=""):
    """The skin of corals, 9 m a tile: rings and dots in rows. Neutral, tinted by the vertex color."""
    X, Y = nz.grid(size); f = 9; j = np.floor(Y * f).astype(int); x = X * f + 0.5 * (j % 2) if False else X * f; i = np.floor(x).astype(int); jx, jy = 0.22 * (nz.rand01(i % f, j % f, seed=1) - 0.5), 0.22 * (nz.rand01(i % f, j % f, seed=2) - 0.5); d = np.hypot(x - i - 0.5 - jx, Y * f - j - 0.5 - jy); r = 0.26 + 0.14 * nz.rand01(i % f, j % f, seed=3); n = tg.n01(size, 4, 4, 95); a = np.ones((size, size, 3)) * (0.78 + 0.14 * n)[..., None]; a = _lay(a, d < r + 0.05, INK); a = _lay(a, d < r, "#ffffff"); a = _lay(a, d < r * 0.52, INK); a = _lay(a, d < r * 0.36, "#9a9ab0"); return tg.out(np.clip(a, 0, 1), None, 0.9)


def mirror(size=256, rev=""):
    """The skin of a pearl that is a mirror ball, 8 m a tile."""
    X, Y = nz.grid(size); f = 10; i, j = np.floor(X * f).astype(int), np.floor(Y * f).astype(int); u, v = X * f - i, Y * f - j; e = np.minimum(np.minimum(u, 1 - u), np.minimum(v, 1 - v)); cols = np.stack([_col(q) for q in ("#fff6fb", "#ffd0e8", "#c9b8ff", "#8fd8ff", "#ffffff", "#6d6ad8", "#fff0b0", "#bff4ee")]); a = cols[(nz.rand01(i, j, seed=8) * 8).astype(int) % 8]; a = _lay(a, 0.6 * ((u + v < 0.62) & (e > 0.08)), "#ffffff"); a = _lay(a, e < 0.080, "#2a2458"); return tg.out(np.clip(a, 0, 1), None, 0.9)


def coffer(size=256, rev=""):
    """The ceiling of the ballroom, 9 m a tile: gold coffers, a shell in each."""
    X, Y = nz.grid(size); f = 2; i, j = np.floor(X * f).astype(int), np.floor(Y * f).astype(int); u, v = X * f - i - 0.5, Y * f - j - 0.5; m = np.maximum(np.abs(u), np.abs(v)); a = np.ones((size, size, 3)) * _col("#e8a83c"); a = _lay(a, m < 0.42, INK); a = _lay(a, m < 0.39, "#b86a24"); a = _lay(a, (m < 0.39) & (v > np.abs(u)), "#ffd77a"); a = _lay(a, m < 0.31, INK); a = _lay(a, m < 0.285, ("#8f1c34")); d, th = np.hypot(u, v + 0.10), np.arctan2(u, v + 0.10); fan_ = (d < 0.28) & (np.abs(th) < 1.1) & (v > -0.12); a = _lay(a, fan_, "#ffd77a"); a = _lay(a, fan_ & (np.abs(((th * 3.2) % 1) - 0.5) > 0.40), INK); return tg.out(np.clip(a, 0, 1), None, 0.9)


# ------------------------------------------------------------------------------------------------ the water above and all round
def sky(path, W=2048, H=1024):
    """Column 0 looks north, a quarter further is east. The surface of the sea seen from below: a bright window round the zenith, shafts of light, boats with their feet in the water,
    shoals, far reefs like stacks of amplifiers."""
    az = (np.arange(W) + 0.5) / W * 360; el = 90 - (np.arange(H) + 0.5) / H * 180; A, E = np.meshgrid(az, el); a_, e_ = np.radians(A), np.radians(E); D = np.stack([np.sin(a_) * np.cos(e_), np.sin(e_), np.cos(a_) * np.cos(e_)], 2)
    C = np.ones((H, W, 3)) * _col("#0a4468")
    for lo, hi, col in ((-8, 2, "#0b5278"), (0, 12, "#0e6c8e"), (9, 26, "#1290a8"), (22, 44, "#1fb6c0"), (40, 62, "#58dcd6")):
        C = _lay(C, tg.smooth(lo, hi, E), col)
    sx, sz = math.sin(math.radians(215)), math.cos(math.radians(215)); P = D[..., [0, 2]] / np.maximum(D[..., 1:2], 0.08)          # a flat ceiling of water, seen from below
    n = nz.fbm2(P[..., 0] * 1.5 + 3, P[..., 1] * 1.5, 3, seed=7); rip = 1 - np.abs(nz.fbm2(P[..., 0] * 3.2 + 0.8 * n, P[..., 1] * 3.2 + 0.8 * n + 9, 2, seed=8)) * 2.4; band = tg.smooth(30, 52, E); C = _lay(C, 0.85 * band * tg.smooth(0.72, 0.80, rip), "#c8fff0"); C = _lay(C, 0.5 * tg.smooth(20, 40, E) * tg.smooth(0.50, 0.54, rip), "#2cc4c8")
    s0 = np.array([sx * math.cos(math.radians(62)), math.sin(math.radians(62)), sz * math.cos(math.radians(62))]); sd = np.degrees(np.arccos(np.clip(D @ s0, -1, 1))); wob = 1.6 * np.sin(np.arctan2(D[..., 0] - s0[0], D[..., 2] - s0[2]) * 9); C = _lay(C, 0.75 * tg.smooth(23, 20, sd + wob), "#b8fff0"); C = _lay(C, tg.smooth(13.5, 11.5, sd + wob * 0.6), "#fffbe0")
    e1 = np.cross(s0, [0, 1, 0]); e1 /= np.linalg.norm(e1); e2 = np.cross(s0, e1); ph = np.degrees(np.arctan2(D @ e1, D @ e2)); g = np.random.default_rng(5); fall = tg.smooth(-6, 26, E) * tg.smooth(96, 60, sd) * tg.smooth(18, 26, sd)          # shafts fan out from the sun
    for q in np.linspace(-180, 180, 27)[:-1]:
        q = q + g.uniform(-4, 4); wd = g.uniform(1.0, 3.2); dq = np.abs((ph - q + 180) % 360 - 180); C = _lay(C, 0.26 * fall * tg.smooth(wd, wd * 0.8, dq), "#d8fff0")
    k2 = 2; w2, h2 = W * k2, H * k2; per = w2 / 360; air = Image.new("RGBA", (w2, h2), (0, 0, 0, 0)); d = ImageDraw.Draw(air); c8 = lambda q, a=255: tuple(int(255 * z) for z in tg.rgb(q)[:3]) + (a,)  # noqa: E731

    def shape(P, col, ca, ce, sz_, ink=0.45, turn=0.0):
        """A cut-out at azimuth ca, elevation ce; P in units of sz_ degrees, y up."""
        c, n_ = math.cos(turn), math.sin(turn); P = np.asarray(P, float) @ np.array([[c, n_], [-n_, c]]); k = 1 / math.cos(math.radians(min(ce, 72)))
        for sh in (-360, 0, 360):
            q = [((ca + sh + x * sz_ * k) * per, (90 - ce - y * sz_) * w2 / 360) for x, y in P]
            if ink:
                d.line(q + q[:2], fill=c8(INK), width=int(ink * 2 * per), joint="curve")
            if col:
                d.polygon(q, fill=c8(col))
    boat = [(-1.0, 0.0), (-0.86, 0.26), (-0.3, 0.40), (0.55, 0.38), (1.0, 0.12), (1.05, 0.0), (0.7, -0.16), (0.1, -0.24), (-0.7, -0.18)]
    for ca, ce, sz_, col, tn in ((28, 47, 9, RED, 0.2), (118, 52, 8, "#2a5ad0", -0.3), (262, 44, 10, GOLD, 0.1), (330, 56, 7, "#7a3ad0", 0.5)):      # hulls from below, ripples round them, somebody's legs
        shape([(1.45 * x, 1.7 * y + 0.1) for x, y in boat], "#d8fff4", ca, ce, sz_, 0, tn); shape(boat, col, ca, ce, sz_, 0.42, tn); shape([(-0.8, 0.06), (0.9, 0.10), (0.9, 0.02), (-0.8, -0.03)], CREAM, ca, ce, sz_, 0.15, tn)
        for x in (-0.25, 0.05):
            shape([(x, -0.20), (x + 0.10, -0.20), (x + 0.10, -0.66), (x + 0.26, -0.74), (x + 0.02, -0.76)], ROSE, ca, ce, sz_, 0.25)
    for ca, ce, n_, sd_, col in ((70, 20, 34, 1, "#0a3f60"), (195, 26, 40, 2, "#0d5876"), (300, 17, 34, 3, "#0a3f60"), (150, 13, 22, 4, LEMON)):      # shoals
        r = np.random.default_rng(sd_); u = r.uniform(-1, 1, n_)
        for x in u:
            shape([(-0.9, 0), (-0.2, 0.42), (0.6, 0.05), (1.0, 0.36), (0.9, 0), (1.0, -0.36), (0.6, -0.05), (-0.2, -0.42)], col, ca + 13 * x, ce + 5.0 * math.sin(2.6 * x + 1) + r.uniform(-1.6, 1.6), r.uniform(0.7, 1.3), 0, 0.5 * math.cos(2.6 * x + 1))
    f = np.asarray(air.resize((W, H), Image.LANCZOS), float) / 255; k = f[..., 3:4]; C = C * (1 - k) + f[..., :3] * k
    def ridge(seed, base, amp, step):  # noqa: E306                          # reefs that look like stacks of amplifiers and weed
        r = np.random.default_rng(seed); n_ = int(360 / step); hh = base + amp * r.random(n_) ** 2.2; i = (A / 360 * n_).astype(int) % n_; round_ = 0.6 * np.cos(((A / 360 * n_) % 1 - 0.5) * math.pi) ** 0.5; soft = base * 0.6 + amp * 0.45 * (1 + np.sin(a_ * 3 + seed) * np.sin(a_ * 7 + 2 * seed)); return np.where(r.random(n_)[i] < 0.45, hh[i], soft + round_)
    for sd_, base, amp, step, col, rim in ((3, 4.0, 10.0, 3.6, "#0d5f80", "#1b86a0"), (8, 2.0, 6.5, 2.4, "#0a4a6c", "#0f6a88")):
        h = ridge(sd_, base, amp, step); C = _lay(C, tg.smooth(-0.1, 0.1, h - E), rim); C = _lay(C, tg.smooth(0.35, 0.55, h - E), col)
    hz = tg.smooth(0.8, -1.5, E); C = _lay(C, hz, "#0a4468"); C = _lay(C, tg.smooth(-10, -50, E), "#062a4a")
    os.makedirs(os.path.dirname(path), exist_ok=True); Image.fromarray((np.clip(C, 0, 1) * 255 + 0.5).astype(np.uint8)).save(path); return path


TILES = ("sand", "rock", "hull", "damask", "parquet", "planks", "tape", "flesh", "disco", "coral", "mirror", "coffer")


def _albedo(name):
    a = globals()[name]()["albedo"]; return np.kron(a, np.ones((512 // a.shape[0], 512 // a.shape[0], 1))) if a.shape[0] < 512 else a[:512, :512] if False else a[::a.shape[0] // 512, ::a.shape[0] // 512]


if __name__ == "__main__":                                                  # python3 sunken_cost_art.py <folder> [pics] [sky] [stuff]: look at the sheets
    out = sys.argv[1]; os.makedirs(out, exist_ok=True); want = sys.argv[2:] or ["pics", "sky", "stuff"]; im = lambda q, n: Image.fromarray((np.clip(q, 0, 1) * 255).astype(np.uint8)).save(os.path.join(out, n))  # noqa: E731
    if "sky" in want:
        sky(os.path.join(out, "sky.png"))
    if "pics" in want:
        a = pictures(); bg = np.array([0.30, 0.52, 0.60]); k = a["alpha"][..., None]; im(a["albedo"] * k + bg * (1 - k), "pictures.png")
    if "stuff" in want:
        with multiprocessing.get_context("fork").Pool(4) as pool:
            q = pool.map(_albedo, TILES)
        im(np.concatenate([np.concatenate(q[i:i + 4], 1) for i in (0, 4, 8)]), "stuff.png")
