"""build_floor5_paint - the print shop of floor 5, DEEP CUTS: rock, sand, the inside of a drowned ship and of a fish, tape and coral, and the sea behind windows.
Same brush as pitkit_paint: surfaces are white paper with black ink (the room gives the color), pictures carry their colors, no letters, no digits."""
import inspect
import math
import sys

import numpy as np

import pitkit_paint as pp
from pitkit_paint import BLACK, BONE, HOT, PAPER, Tile, frame, g, hand, heart, oval, pic, pics, quad, rev, smooth, tg, R, ink  # noqa: F401

GOLD, TURQ, VIOLET, PINK, LIME, DEEP, NIGHT, WINE = "#ffc23a", "#25d8d0", "#9a6aff", "#ff5fb0", "#b8f04a", "#0c3a7a", "#120f30", "#a3243c"


# =============================================================================================== surfaces that repeat
def rock(px):
    """Cliff: big chips of stone, a crack with branches between them, small steps like worn stairs."""
    b = Tile(5.0, px, g(0.62), 81); r = np.random.default_rng(81); pts = [(x + r.uniform(-0.42, 0.42), y + r.uniform(-0.42, 0.42)) for x in np.arange(0.62, 5, 1.25) for y in np.arange(0.62, 5, 1.25)]
    for k, (x, y) in enumerate(pts):
        n = int(r.integers(5, 8)); a0 = r.uniform(0, 6.3); q = [(x + r.uniform(0.62, 0.98) * math.cos(a0 + 6.283 * i / n), y + r.uniform(0.52, 0.80) * math.sin(a0 + 6.283 * i / n)) for i in range(n)]; v = float(r.choice([0.74, 0.86, 0.94, 1.0])); b.fill(q, g(v), 0.026, shade=(g(v * 0.66), -65, 0.45, 0.055)); c = np.mean(q, 0)
        i = int(np.argmax([p[1] for p in q])); e = np.array(q[i]) * 0.86 + c * 0.14; f = np.array(q[(i + 1) % n]) * 0.84 + c * 0.16; b.stroke([e, f], [0.030, 0.008], g(1.0), 0.3)
        if k % 2 == 0:
            p = [np.array(q[0]), c + r.uniform(-0.1, 0.1, 2), c + r.uniform(-0.25, 0.25, 2)]; b.stroke(p, [0.030, 0.014, 0.004], BLACK, 0.4)
        if k % 3 == 0:
            [b.stroke([(c[0] - 0.22 + 0.05 * j, c[1] - 0.10 - 0.09 * j), (c[0] + 0.16 - 0.03 * j, c[1] - 0.13 - 0.09 * j)], [0.006, 0.016, 0.004], g(0.35), 0.3) for j in range(3)]
    f = b.wave(5); b.dotted(lambda x, y: np.clip(f(x, y) * 1.5 - 0.85, 0, 0.55), g(0.52), 60); return b


def sand(px):
    """Ripples that a slow sea drew, a few pebbles, a guitar pick somebody lost."""
    b = Tile(2.5, px, g(0.95), 82); r = np.random.default_rng(82); f = b.wave(4); b.dotted(lambda x, y: np.clip(f(x, y) * 1.3 - 0.62, 0, 0.6), g(0.74), 52)
    for j in range(8):
        y = (j + 0.5) * 2.5 / 8; p = [(x, y + 0.055 * math.sin(2 * math.pi * x / 2.5 * 2 + j * 1.3) + 0.03 * math.sin(2 * math.pi * x / 2.5 * 3 + j)) for x in np.linspace(0, 2.5, 26)]; cut = int(r.integers(3, 20)); b.stroke(p[:cut], [0.004, 0.030, 0.018, 0.004], g(0.50), 0.4); b.stroke([(u, v + 0.035) for u, v in p[:cut]], [0.004, 0.022, 0.004], g(1.0), 0.3); b.stroke(p[cut + 2:], [0.004, 0.024, 0.030, 0.004], g(0.56), 0.4)
    for _ in range(12):
        x, y = r.uniform(0, 2.5, 2); b.fill(oval(x, y, r.uniform(0.018, 0.045), r.uniform(0.012, 0.028), r.uniform(0, 90), 10), g(float(r.choice([0.6, 0.8, 1.0]))), 0.010)
    b.fill(smooth([(1.72, 1.02), (1.86, 1.06), (1.90, 0.94), (1.80, 0.84), (1.70, 0.92)], 5), g(1.0), 0.018); return b


def quay(px):
    """Big harbor stones with weed in the joints."""
    b = Tile(2.5, px, BLACK, 83); r = np.random.default_rng(83)
    for j in range(5):
        x = 0.4 * (j % 2)
        for w in (0.9, 0.7, 0.9):
            y = j * 0.5; v = float(r.choice([0.76, 0.86, 0.95])); b.fill(quad(x + 0.018, y + 0.018, x + w - 0.018, y + 0.482, r, 0.014, 0.04), g(v), 0, shade=(g(v * 0.7), -70, 0.4, 0.05)); b.stroke([(x + 0.10, y + 0.42), (x + w * 0.6, y + 0.425)], 0.018, g(1.0), 0.3)
            if r.random() < 0.5:
                b.stroke([(x + w * 0.7, y + 0.48), (x + w * 0.62, y + 0.32), (x + w * 0.70, y + 0.22), (x + w * 0.6, y + 0.12)], [0.02, 0.012, 0.004], BLACK, 0.4)
            [b.stroke([(x + u, y + 0.02), (x + u + r.uniform(-0.03, 0.03), y - r.uniform(0.08, 0.2))], [0.03, 0.006], g(0.42), 0.3) for u in r.uniform(0.1, w - 0.1, 2)]; x += w
    return b


def carpet(px):
    """Ship's carpet, 1.25 m: waves and shells."""
    b = Tile(1.25, px, g(0.72), 84); s = 1.25 / 4
    for j in range(8, 0, -1):
        for i in range(4):
            x, y = (i + 0.5 * (j % 2)) * s, (j % 8) * s / 2 if j < 8 else 1.25
            for q, v in ((0.155, 1.0), (0.118, 0.62), (0.080, 1.0), (0.042, 0.50)):
                b.fill(oval(x + s / 2, y + 0.02, q, q, 0, 22, 0, 180), g(v), 0.007)
    f = b.wave(3); b.dotted(lambda x, y: np.clip(f(x, y) * 1.4 - 0.9, 0, 0.5), g(0.45), 40); return b


def parquet(px):
    """Herringbone, waxed for a hundred years and wet for fifty."""
    b = Tile(2.5, px, BLACK, 85); r = np.random.default_rng(85); L, W = 0.625, 0.15625
    for i in range(-1, 9):
        for j in range(-1, 17):
            x, y = i * 2 * W * 2 + (j % 4) * W, j * W; v = float(r.choice([0.74, 0.84, 0.93, 1.0]))
            if (i * 4 + j) % 2 is None:
                continue
            b.fill([(x + 0.006, y + 0.006), (x + L - 0.006, y + 0.006), (x + L - 0.006, y + W - 0.006), (x + 0.006, y + W - 0.006)], g(v), 0); b.stroke([(x + 0.06, y + W * 0.4), (x + L * 0.7, y + W * 0.45)], [0.003, 0.009, 0.003], g(v * 0.6), 0.3)
    f = b.wave(6); b.dotted(lambda x, y: np.clip(f(x, y) * 1.5 - 0.95, 0, 0.6), g(0.5), 50); return b


def coffer(px):
    """The ceiling of a ballroom: deep square fields with a rosette, gilded edges (2.5 m)."""
    b = Tile(2.5, px, g(0.92), 86); r = np.random.default_rng(86); s = 1.25
    for i in range(2):
        for j in range(2):
            x, y = i * s, j * s; b.fill(R(x + 0.09, y + 0.09, x + s - 0.09, y + s - 0.09), g(0.70), 0.026); b.fill(R(x + 0.17, y + 0.17, x + s - 0.17, y + s - 0.17), g(0.86), 0.020); b.fill([(x + 0.09, y + s - 0.09), (x + s - 0.09, y + s - 0.09), (x + s - 0.17, y + s - 0.17), (x + 0.17, y + s - 0.17)], g(0.48), 0.012); c = (x + s / 2, y + s / 2)
            for a in range(8):
                t = a * math.pi / 4; b.fill(oval(c[0] + 0.17 * math.cos(t), c[1] + 0.17 * math.sin(t), 0.12, 0.062, math.degrees(t), 14), g(1.0), 0.014)
            b.disc(*c, 0.085, g(0.8), 0.016); b.disc(*c, 0.034, BLACK, 0)
            for u, v in ((0, 0), (s / 2, 0), (0, s / 2)):
                b.disc(x + u, y + v, 0.036, g(1.0), 0.012)
    [b.stroke([(x, y), (x + r.uniform(-0.2, 0.2), y - 0.25), (x + r.uniform(-0.3, 0.3), y - 0.5)], [0.02, 0.012, 0.004], BLACK, 0.4) for x, y in ((0.4, 1.9), (1.8, 0.9))]; return b


def damask(px):
    """Ballroom and corridor wallpaper, 1.25 m: waves in rows with an anchor and a treble curl by turns."""
    b = Tile(1.25, px, g(0.90), 87); s = 0.625
    for j in range(4):
        y = j * 0.3125; b.stroke([(x, y + 0.035 * math.sin(2 * math.pi * x / 0.3125)) for x in np.linspace(-0.05, 1.30, 45)], 0.020, g(0.62), 0.1)
    for i in range(2):
        for j in range(2):
            x, y = i * s + s / 2, j * s + s / 4 + 0.03
            if (i + j) % 2:
                b.stroke([(x, y + 0.10), (x, y - 0.09)], 0.024, g(0.40), 0.1); b.stroke(oval(x, y - 0.01, 0.075, 0.085, 0, 14, 200, 340), 0.022, g(0.40), 0.1); b.disc(x, y + 0.115, 0.022, g(0.9), 0.012); b.stroke([(x - 0.05, y + 0.06), (x + 0.05, y + 0.06)], 0.018, g(0.40), 0.1)
            else:
                b.stroke(smooth([(x + 0.03, y - 0.10), (x - 0.05, y - 0.05), (x + 0.05, y + 0.0), (x - 0.03, y + 0.09), (x + 0.035, y + 0.11), (x, y - 0.06)], 8), 0.018, g(0.40), 0.1)
    f = b.wave(2); b.dotted(lambda x, y: np.clip(f(x, y) * 1.4 - 0.85, 0, 0.5), g(0.6), 34); return b


def flesh(px):
    """The inside of a fish: folds, veins, small round glands."""
    b = Tile(2.5, px, g(0.86), 88); r = np.random.default_rng(88)
    for j in range(5):
        y0 = j * 0.5; p = [(x, y0 + 0.10 * math.sin(2 * math.pi * x / 2.5 + j) + 0.05 * math.sin(2 * math.pi * x / 2.5 * 3 + 2 * j)) for x in np.linspace(-0.1, 2.6, 28)]; b.fill(p + [(u, v - 0.20) for u, v in p[::-1]], g(0.70 + 0.06 * (j % 3)), 0); b.stroke(p, [0.03, 0.05, 0.03], g(0.40), 0.3); b.stroke([(u, v + 0.045) for u, v in p], [0.014, 0.034, 0.014], g(1.0), 0.3)
    for _ in range(4):
        p = [r.uniform(0, 2.5, 2)]; a = r.uniform(0, 6.3)
        for _s in range(7):
            a += r.uniform(-0.6, 0.6); p.append(p[-1] + 0.16 * np.array([math.cos(a), math.sin(a)]))
        b.stroke(p, [0.036, 0.024, 0.008], g(0.30), 0.3); q = p[3]; b.stroke([q, q + 0.15 * np.array([math.cos(a + 1.2), math.sin(a + 1.2)]), q + 0.28 * np.array([math.cos(a + 0.8), math.sin(a + 0.8)])], [0.022, 0.005], g(0.30), 0.3)
    [b.disc(x, y, q, g(0.98), 0.014, shade=(g(0.7), -60, 0.5, 0.03)) for (x, y), q in zip(r.uniform(0, 2.5, (16, 2)), r.uniform(0.02, 0.05, 16))]; return b


def canopy(px):
    """The roof of the tape forest seen from below: brown tape in tangles, holes full of moonlight. Shines by itself. One swims right under it: 3 m a tile, ink round every band."""
    b = Tile(3.0, px, "#d8f0a0", 89); r = np.random.default_rng(89); f = b.wave(7, 2); b.dotted(lambda x, y: np.clip(f(x, y) * 1.8 - 0.35, 0, 1), "#8fc06a", 30)
    for c, hi, w, n in (("#5a6a2c", "#7c8c40", 0.20, 17), ("#4a3a1c", "#6a5630", 0.15, 19), ("#6e4a1e", "#a87838", 0.12, 19), ("#2c2412", "#4c4024", 0.13, 12), ("#8a6426", "#d09c48", 0.075, 16)):
        for _ in range(n):
            x, y = r.uniform(0, 3, 2); a = r.uniform(0, 6.3); p = [(x, y)]
            for _s in range(11):
                a += r.uniform(-0.55, 0.55); p.append((p[-1][0] + 0.13 * math.cos(a), p[-1][1] + 0.13 * math.sin(a)))
            b.stroke(p, [w * 0.7 + 0.022, w + 0.022, w + 0.022, w * 0.5 + 0.022], "#171309", 0.3); b.stroke(p, [w * 0.7, w, w, w * 0.5], c, 0.3); b.stroke([(u + w * 0.20, v + w * 0.20) for u, v in p[2:-2]], [0.004, w * 0.16, w * 0.16, 0.004], hi, 0.3)
    return b


# =============================================================================================== pictures (one cell of a sheet = 1 x 1)
star = pics.star


def bg(b, c):
    b.fill(R(-1, -1, b.w + 1, b.h + 1), c, 0)


def fish(b, x, y, r, c=GOLD, turn=0.0, flip=1, eye=True, line=0.02, stripes=0):
    """A small fish, nose to the right (flip -1: to the left)."""
    a = math.radians(turn); T = lambda q: [(x + r * (u * flip * math.cos(a) - v * math.sin(a)), y + r * (u * flip * math.sin(a) + v * math.cos(a))) for u, v in q]                                                   # noqa: E731
    b.fill(T([(-0.72, 0.0), (-1.35, 0.52), (-1.18, 0.0), (-1.35, -0.52)]), c, line); b.fill(T([(-0.3, 0.38), (0.05, 0.86), (0.35, 0.40)]), c, line); q = T(smooth([(1.0, 0.02), (0.45, 0.46), (-0.35, 0.42), (-0.85, 0.0), (-0.35, -0.42), (0.45, -0.44)], 6)); b.fill(q, c, line)
    for i in range(stripes):
        b.stroke(T([(0.25 - 0.38 * i, 0.38), (0.18 - 0.38 * i, 0.0), (0.25 - 0.38 * i, -0.38)]), 0.10 * r, BONE, 0.1)
    if eye:
        e = T([(0.55, 0.12)])[0]; b.disc(*e, 0.16 * r, BONE, line * 0.6); b.disc(*e, 0.07 * r, BLACK, 0)


@pic("cone")
def _cone(b, w, h):
    """The cone of a loudspeaker, seen from the front; the room colors it."""
    bg(b, g(0.52)); [b.disc(1, 1, r, g(v), l) for r, v, l in ((0.97, 0.80, 0.04), (0.86, 0.30, 0.03), (0.76, 0.92, 0.03), (0.60, 0.80, 0.02), (0.44, 0.92, 0.018), (0.26, 0.45, 0.03), (0.20, 1.0, 0.0))]
    [b.disc(1 + 0.915 * math.cos(a), 1 + 0.915 * math.sin(a), 0.035, BLACK, 0) for a in np.arange(8) * math.pi / 4]; [b.stroke([(1 + 0.30 * math.cos(a), 1 + 0.30 * math.sin(a)), (1 + 0.70 * math.cos(a), 1 + 0.70 * math.sin(a))], [0.022, 0.006], g(0.55), 0.2) for a in np.arange(28) * math.pi / 14]; b.disc(0.93, 1.07, 0.06, g(1.0), 0)


@pic("cassette")
def _cassette(b, w, h, q=0):
    """A cassette with a hand painted label; somebody drew a wave on it."""
    c, d = (("#f0503c", "#ffd070"), ("#25a8a0", "#ffe0b0"), ("#7a4ad0", "#ffb0d8"))[q % 3]; bg(b, "#2c2438"); b.fill(R(0.05, 0.05, 1.95, 0.95), "#4a3f5c", 0.03); b.fill(R(0.20, 0.30, 1.80, 0.88), BONE, 0.025); b.fill(R(0.20, 0.30, 1.80, 0.42), c, 0); b.fill(R(0.20, 0.42, 1.80, 0.50), d, 0)
    b.fill(R(0.52, 0.40, 1.48, 0.66), BLACK, 0.02); [b.disc(x, 0.53, 0.105, BONE, 0.02) or [b.stroke([(x, 0.53), (x + 0.09 * math.cos(a), 0.53 + 0.09 * math.sin(a))], 0.022, BLACK, 0) for a in np.arange(6) * math.pi / 3] for x in (0.70, 1.30)]; b.fill(oval(0.86, 0.53, 0.10, 0.11), "#6a3f1e", 0.01)
    b.stroke([(0.30 + 0.1 * i, 0.77 + 0.045 * math.sin(i * 1.5)) for i in range(15)], 0.022, BLACK, 0.4); b.fill([(0.40, 0.05), (1.60, 0.05), (1.48, 0.25), (0.52, 0.25)], "#3a3149", 0.02); [b.disc(x, 0.14, 0.035, BLACK, 0) for x in (0.65, 0.9, 1.1, 1.35)]; [b.disc(x, y, 0.03, g(0.7), 0.01) for x in (0.12, 1.88) for y in (0.13, 0.87)]


@pic("keys")
def _keys(b, w, h):
    """Piano keys, three of them gone."""
    bg(b, BONE); [b.stroke([(i * 0.2, 0), (i * 0.2, 1)], 0.022, BLACK, 0) for i in range(11)]; [b.fill(R(i * 0.2 + 0.01, -0.1, i * 0.2 + 0.19, 1.1), "#3a2c22", 0.01) for i in (3, 8)]; [b.fill(R(i * 0.2 - 0.06, 0.40, i * 0.2 + 0.06, 1.1), BLACK, 0) or b.stroke([(i * 0.2 - 0.03, 0.46), (i * 0.2 - 0.03, 0.95)], 0.012, g(0.5), 0) for i in (1, 2, 4, 5, 6, 8, 9)]


@pic("mixer")
def _mixer(b, w, h):
    """Knobs and sliders of the station."""
    bg(b, "#24243c")
    for i in range(8):
        x = 0.14 + 0.246 * i; b.stroke([(x, 0.12), (x, 0.52)], 0.030, BLACK, 0); y = 0.18 + 0.28 * abs(math.sin(i * 1.7)); b.fill(R(x - 0.06, y - 0.03, x + 0.06, y + 0.05), BONE, 0.014); b.disc(x, 0.66, 0.055, (TURQ, PINK, GOLD, LIME)[i % 4], 0.014); b.disc(x, 0.84, 0.055, g(0.75), 0.014); b.stroke([(x, 0.84), (x + 0.04 * math.cos(i), 0.84 + 0.04 * math.sin(i))], 0.014, BLACK, 0)
    frame(b, w, h, 0.03)


@pic("reel")
def _reel(b, w, h):
    """A reel of tape."""
    bg(b, g(0.45)); b.disc(0.5, 0.5, 0.48, "#d8dce8", 0.03); b.disc(0.5, 0.5, 0.38, "#6a3f1e", 0.02); [b.stroke(oval(0.5, 0.5, r, None, 0, 40, 0, 360), 0.008, "#9a6a34", 0) for r in (0.24, 0.29, 0.34)]; b.disc(0.5, 0.5, 0.18, "#d8dce8", 0.02); [b.disc(0.5 + 0.30 * math.cos(a), 0.5 + 0.30 * math.sin(a), 0.085, "#2c2438", 0.02) for a in (0.5, 2.6, 4.7)]; b.disc(0.5, 0.5, 0.05, BLACK, 0)


@pic("gauge")
def _gauge(b, w, h):
    """A boiler gauge far in the red."""
    bg(b, "#8a5a3a"); b.disc(0.5, 0.5, 0.46, GOLD, 0.03); b.disc(0.5, 0.5, 0.37, BONE, 0.02); q = oval(0.5, 0.5, 0.33, None, 0, 14, -50, 40); b.fill(list(map(tuple, q)) + [tuple(p) for p in oval(0.5, 0.5, 0.22, None, 0, 14, 40, -50)], "#e8402a", 0); [b.stroke([(0.5 + 0.27 * math.cos(a), 0.5 + 0.27 * math.sin(a)), (0.5 + 0.34 * math.cos(a), 0.5 + 0.34 * math.sin(a))], 0.018, BLACK, 0) for a in np.radians(np.arange(-40, 230, 30))]
    b.stroke([(0.44, 0.52), (0.76, 0.40)], [0.05, 0.012], BLACK, 0.1); b.disc(0.5, 0.5, 0.05, BLACK, 0)


@pic("coil")
def _coil(b, w, h):
    """Brain coral out of coiled telephone cable."""
    bg(b, g(0.55)); r = np.random.default_rng(5)
    for j in range(6):
        y = 0.08 + j * 0.17; p = [(x, y + 0.055 * math.sin(x * 9 + j * 2.1) + 0.03 * math.sin(x * 21 + j)) for x in np.linspace(-0.05, 1.05, 40)]; b.stroke(p, 0.125, BLACK, 0.1); b.stroke(p, 0.095, g(0.95), 0.1)
        for i in range(0, 39, 1):
            u, v = p[i]; b.stroke([(u - 0.010, v - 0.045), (u + 0.012, v + 0.045)], 0.009, BLACK, 0)
    del r


@pic("foam")
def _foam(b, w, h):
    """The foam ball of a microphone: holes and light."""
    bg(b, g(0.90)); r = np.random.default_rng(8); [b.disc(x + r.uniform(-0.02, 0.02) + (0.045 if j % 2 else 0), y + r.uniform(-0.02, 0.02), r.uniform(0.016, 0.030), g(0.50), 0) for x in np.arange(0.04, 1, 0.09) for j, y in enumerate(np.arange(0.04, 1, 0.085))]


@pic("drumhead")
def _drumhead(b, w, h):
    """The front of a bass drum: an anchor painted on it, a hole kicked in."""
    bg(b, "#a02848"); b.disc(0.5, 0.5, 0.47, GOLD, 0.03); b.disc(0.5, 0.5, 0.41, BONE, 0.02); b.stroke([(0.5, 0.74), (0.5, 0.28)], 0.05, "#2a6a9a", 0.1); b.stroke([(0.38, 0.62), (0.62, 0.62)], 0.045, "#2a6a9a", 0.1); b.stroke(smooth([(0.28, 0.42), (0.36, 0.29), (0.5, 0.25), (0.64, 0.29), (0.72, 0.42)], 6, False), 0.05, "#2a6a9a", 0.1); b.stroke(oval(0.5, 0.78, 0.05, None, 0, 16, 0, 360), 0.03, "#2a6a9a", 0); b.fill([(0.70, 0.60), (0.80, 0.66), (0.78, 0.55), (0.84, 0.48), (0.72, 0.50)], BLACK, 0)


def gold_frame(b, w, h, c="#e0a83a"):
    for q, col in ((0.0, c), (0.10, "#8a5a1e"), (0.13, None)):
        if col:
            [b.fill(p, col, 0) for p in (R(-1, -1, w + 1, q + 0.10), R(-1, h - q - 0.10, w + 1, h + 1), R(-1, -1, q + 0.10, h + 1), R(w - q - 0.10, -1, w + 1, h + 1))] if q == 0 else [b.stroke(p, 0.022, BLACK, 0) for p in ([(0.10, 0.10), (w - 0.10, 0.10), (w - 0.10, h - 0.10), (0.10, h - 0.10), (0.10, 0.10)],)]
    [b.disc(x, y, 0.085, "#ffd878", 0.02) for x in (0.08, w - 0.08) for y in (0.08, h - 0.08)]; [b.disc(x, y, 0.045, "#ffd878", 0.014) for x in np.linspace(0.36, w - 0.36, 5) for y in (0.045, h - 0.045)]


def _star0(b, w, h):
    """The clients of the agency: a squid with pearls who sings high."""
    bg(b, "#3a2a6a"); b.rays(1, 1.1, 16, 0.2, 2.0, "#4a3a88", 2, 0.5); [b.stroke(smooth([(1 + 0.12 * (i - 3), 0.72), (1 + 0.26 * (i - 3), 0.40), (1 + 0.20 * (i - 3) + 0.08 * (-1) ** i, 0.12)], 6, False), [0.13, 0.05], BLACK, 0.1) or b.stroke(smooth([(1 + 0.12 * (i - 3), 0.72), (1 + 0.26 * (i - 3), 0.40), (1 + 0.20 * (i - 3) + 0.08 * (-1) ** i, 0.12)], 6, False), [0.09, 0.025], "#ff7a9a", 0.1) for i in range(7)]
    b.fill(smooth([(0.62, 0.72), (0.56, 1.15), (0.78, 1.55), (1.0, 1.84), (1.22, 1.55), (1.44, 1.15), (1.38, 0.72)], 6), "#ff7a9a", 0.04, shade=("#c8406a", -60, 0.4)); [b.eye(x, 1.10, 0.15, iris="#7a4ad0", look=(0, 0.4), lid=0.4, lidc="#ffb0c0") for x in (0.80, 1.20)]; b.disc(1.0, 0.82, 0.10, BLACK, 0.02, ry=0.12); [b.disc(1 + 0.36 * math.cos(a), 0.80 + 0.20 * math.sin(a), 0.045, BONE, 0.014) for a in np.linspace(math.pi, 2 * math.pi, 9)]; gold_frame(b, w, h)


def _star1(b, w, h):
    """A lobster with sunglasses and two drumsticks."""
    bg(b, "#1f5a6a"); b.rays(1, 0.9, 14, 0.2, 2.0, "#2a7080", 3, 0.5); b.fill(smooth([(0.66, 0.14), (0.62, 0.90), (0.80, 1.36), (1.20, 1.36), (1.38, 0.90), (1.34, 0.14)], 6), "#f0503c", 0.04, shade=("#a82a2a", -60, 0.4)); [b.stroke(smooth([(0.66, y), (1.0, y - 0.08), (1.34, y)], 5, False), 0.022, BLACK, 0.1) for y in (0.35, 0.58, 0.80)]
    for s in (-1, 1):
        b.stroke([(1 + s * 0.34, 0.86), (1 + s * 0.62, 1.10)], 0.10, BLACK, 0.1); b.stroke([(1 + s * 0.40, 1.02), (1 + s * 0.74, 1.72)], 0.05, BLACK, 0); b.stroke([(1 + s * 0.40, 1.02), (1 + s * 0.74, 1.72)], 0.028, "#e8c088", 0); b.fill(smooth([(1 + s * 0.46, 1.08), (1 + s * 0.46, 1.42), (1 + s * 0.66, 1.52), (1 + s * 0.64, 1.30), (1 + s * 0.80, 1.44), (1 + s * 0.82, 1.14)], 5), "#f0503c", 0.03); b.stroke(smooth([(1 + s * 0.10, 1.34), (1 + s * 0.24, 1.62), (1 + s * 0.16, 1.86)], 5, False), 0.022, BLACK, 0.2)
    b.fill(R(0.70, 1.02, 0.97, 1.18), BLACK, 0); b.fill(R(1.03, 1.02, 1.30, 1.18), BLACK, 0); b.stroke([(0.68, 1.17), (1.32, 1.17)], 0.03, BLACK, 0); [b.stroke([(x, 1.06), (x + 0.07, 1.15)], 0.018, "#8fd6ff", 0) for x in (0.76, 1.09)]; gold_frame(b, w, h)


def _star2(b, w, h):
    """A sea horse with a quiff and a tiny guitar."""
    bg(b, "#c8602a"); b.rays(1, 1.0, 18, 0.2, 2.0, "#e07a34", 4, 0.5); p = smooth([(1.02, 1.18), (1.22, 0.86), (1.10, 0.52), (0.86, 0.34), (0.90, 0.16), (1.06, 0.22)], 6, False); b.stroke(p, [0.40, 0.40, 0.30, 0.18, 0.12, 0.06], BLACK, 0.05); b.stroke(p, [0.33, 0.33, 0.23, 0.12, 0.07, 0.03], "#ffd04a", 0.05); b.fill(smooth([(0.90, 1.12), (0.86, 1.42), (1.10, 1.56), (1.28, 1.36), (1.22, 1.12)], 6), "#ffd04a", 0.035); b.fill([(0.92, 1.24), (0.44, 1.18), (0.44, 1.30), (0.90, 1.40)], "#ffd04a", 0.035)
    b.fill(smooth([(0.84, 1.48), (0.66, 1.72), (0.98, 1.80), (1.36, 1.62), (1.30, 1.40)], 6), BLACK, 0); b.stroke(smooth([(0.80, 1.66), (1.0, 1.70), (1.2, 1.60)], 5, False), 0.02, "#6a7ac0", 0); b.eye(1.0, 1.36, 0.11, iris="#2a6a4a", look=(-0.4, 0)); b.fill(smooth([(1.02, 0.80), (0.86, 0.68), (0.94, 0.50), (1.22, 0.52), (1.34, 0.72), (1.20, 0.84)], 5), "#2a8ad0", 0.03); b.stroke([(1.10, 0.68), (1.68, 1.02)], 0.07, BLACK, 0); b.stroke([(1.10, 0.68), (1.66, 1.01)], 0.035, "#c89a5a", 0); b.disc(1.08, 0.67, 0.07, BLACK, 0); gold_frame(b, w, h)


def _star3(b, w, h):
    """The agent himself: teeth, a cigar, a golden microphone over his forehead."""
    bg(b, "#0f2030"); b.rays(1.0, 1.5, 20, 0.15, 2.4, "#1a3448", 6, 0.5); b.fill(smooth([(0.30, 0.30), (0.26, 0.95), (0.55, 1.36), (1.05, 1.44), (1.55, 1.25), (1.78, 0.80), (1.70, 0.28)], 7), "#4a4468", 0.04, shade=("#28243c", -60, 0.5)); [b.stroke([(x, 0.2), (x + 0.10, 1.3 - abs(x - 1) * 0.5)], 0.012, "#8a84b0", 0.2) for x in np.arange(0.44, 1.7, 0.16)]
    q = smooth([(0.42, 0.66), (0.75, 0.40), (1.15, 0.38), (1.58, 0.70), (1.15, 0.78), (0.75, 0.80)], 6); b.fill(q, "#5a1428", 0.035); b.teeth([(0.44, 0.70), (0.80, 0.82), (1.16, 0.80), (1.56, 0.72)], 9, 0.17, "#ffd45a", side=-1, line=0.02); b.teeth([(0.48, 0.60), (0.78, 0.42), (1.14, 0.40), (1.52, 0.64)], 8, 0.13, BONE, side=1, line=0.02); [b.eye(x, 1.08, r_, iris="#ffe04a", look=(0.3, -0.2), slit=True, lid=0.35, lidc="#4a4468") for x, r_ in ((0.80, 0.13), (1.22, 0.16))]
    b.stroke(smooth([(1.0, 1.40), (1.05, 1.72), (1.40, 1.72)], 6, False), 0.045, BLACK, 0.1); b.disc(1.48, 1.62, 0.20, "#fff0a0", 0); b.disc(1.48, 1.62, 0.13, GOLD, 0.025); [b.stroke([(1.38, y), (1.58, y)], 0.010, "#8a5a1e", 0) for y in (1.58, 1.62, 1.66)]; b.stroke([(1.44, 0.58), (1.76, 0.46)], 0.10, BLACK, 0); b.stroke([(1.44, 0.58), (1.72, 0.475)], 0.065, "#8a5a34", 0); b.disc(1.76, 0.46, 0.05, "#ff6a2a", 0.015); gold_frame(b, w, h)


@pic("mural")
def _mural(b, w, h):
    """The contract: a very big fin signs, a very small lawyer fish smiles, the agent's tooth shines. Carved in black tile."""
    bg(b, "#15182c"); b.rays(2.0, 0.6, 30, 0.3, 4.0, "#1f2546", 5, 0.5); b.fill(smooth([(-0.2, 0.2), (0.1, 1.35), (0.8, 1.72), (1.55, 1.40), (1.80, 0.80), (1.3, 0.30), (0.4, 0.05)], 7), "#4a6ac8", 0.045, shade=("#2a3a88", -60, 0.4)); [b.stroke(smooth([(0.0, y), (0.6, y - 0.10), (1.2, y + 0.05)], 5, False), 0.022, "#2a3a88", 0.2) for y in (0.38, 0.52, 0.66)]; b.eye(1.22, 1.06, 0.13, iris="#7ad0ff", look=(0.4, -0.6), lid=0.45, lidc="#4a6ac8"); b.fill(smooth([(1.3, 0.62), (1.75, 0.92), (2.10, 0.86), (2.02, 0.66), (1.6, 0.44)], 6), "#5a7ad8", 0.035)
    b.fill([(1.72, 0.40), (2.72, 0.40), (2.60, 0.62), (1.92, 0.62)], BONE, 0.03); [b.stroke([(2.0, y), (2.52, y)], 0.014, "#8a8498", 0.3) for y in (0.46, 0.52)]; b.stroke([(2.06, 0.58), (2.22, 0.96)], 0.05, GOLD, 0); b.fill(smooth([(2.75, 0.20), (2.66, 0.95), (2.95, 1.42), (3.5, 1.48), (3.95, 1.1), (4.1, 0.2)], 7), "#4a4468", 0.045, shade=("#28243c", -60, 0.5)); b.teeth([(2.78, 0.70), (3.05, 0.92), (3.50, 0.88), (3.85, 0.72)], 8, 0.17, "#ffd45a", side=-1, line=0.02); b.eye(3.12, 1.16, 0.13, iris="#ffe04a", look=(-0.5, -0.4), slit=True, lid=0.35, lidc="#4a4468"); b.eye(3.48, 1.18, 0.11, iris="#ffe04a", look=(-0.5, -0.4), slit=True, lid=0.35, lidc="#4a4468")
    b.stroke(smooth([(3.2, 1.45), (3.0, 1.80), (2.5, 1.72)], 6, False), 0.04, BLACK, 0.1); b.disc(2.42, 1.62, 0.20, "#fff0a0", 0); b.disc(2.42, 1.62, 0.12, GOLD, 0.02); fish(b, 2.30, 1.18, 0.17, "#ff7a9a", 0, -1); frame(b, w, h, 0.05, "#c8d0e8")


@pic("bus")
def _bus(b, w, h):
    """The side of a tour bus that was swallowed: windows, a stripe, stickers."""
    bg(b, "#e8b02e"); b.fill(R(-1, -1, 5, 0.62), "#d8402e", 0); b.stroke([(-1, 0.62), (5, 0.62)], 0.05, BONE, 0); b.stroke([(-1, 0.55), (5, 0.55)], 0.03, BLACK, 0)
    for i in range(4):
        x = 0.14 + i * 0.96; b.fill(R(x, 0.92, x + 0.82, 1.66), "#143a44", 0.045); b.fill([(x + 0.06, 0.95), (x + 0.30, 0.95), (x + 0.58, 1.63), (x + 0.34, 1.63)], "#2a6a70", 0); b.fill([(x, 0.92), (x + 0.82, 0.92), (x + 0.82, 1.02), (x + 0.5, 1.10), (x, 1.00)], "#8ae04a", 0.015)
    star(b, 0.55, 0.33, 0.17, TURQ); heart(b, 1.45, 0.30, 0.13, PINK); fish(b, 2.5, 0.32, 0.17, BONE); [b.stroke([(x, 1.75), (x + 0.02, 1.75 - q)], [0.05, 0.01], "#8a5a1e", 0.3) for x, q in ((0.3, 0.3), (1.9, 0.5), (3.1, 0.35))]; [b.disc(x, 1.86, 0.03, BLACK, 0) for x in np.arange(0.15, 4, 0.3)]


@pic("jukebox")
def _jukebox(b, w, h):
    """A drowned jukebox: the bubbles still run, fish live behind the glass."""
    bg(b, "#4a1a3a"); q = [(0.10, 0.0), (0.10, 1.2)] + list(map(tuple, oval(1, 1.2, 0.90, 0.72, 0, 24, 180, 0))) + [(1.90, 0.0)]; b.fill(q, "#ff8a3a", 0.04); q = [(0.28, 0.0), (0.28, 1.2)] + list(map(tuple, oval(1, 1.2, 0.72, 0.56, 0, 24, 180, 0))) + [(1.72, 0.0)]; b.fill(q, "#ffd45a", 0.03); q = [(0.42, 0.72), (0.42, 1.2)] + list(map(tuple, oval(1, 1.2, 0.58, 0.44, 0, 24, 180, 0))) + [(1.58, 0.72)]; b.fill(q, "#1a7a8a", 0.03)
    fish(b, 0.86, 1.28, 0.16, "#ff6a5a", 8, 1, stripes=2); fish(b, 1.22, 1.02, 0.13, LIME, -6, -1); [b.disc(x, y, r, "#a0f0f0", 0.01) for x, y, r in ((0.58, 0.9, 0.04), (0.64, 1.12, 0.03), (1.42, 1.32, 0.04), (1.36, 0.86, 0.03))]; [b.fill(R(0.46 + 0.19 * i, 0.50, 0.60 + 0.19 * i, 0.64), (PINK, TURQ, BONE)[i % 3], 0.015) for i in range(6)]
    [b.stroke([(x, 0.08), (x, 0.42)], 0.035, "#8a3a1a", 0) for x in np.arange(0.46, 1.6, 0.12)]; [b.disc(x, y, 0.045, "#fff6c8", 0.012) for x in (0.19, 1.81) for y in np.arange(0.12, 1.3, 0.2)]


def _ph0(b, w, h, q=0):
    """A round brass window with the sea of the day behind it."""
    bg(b, "#6a4a24"); b.disc(1, 1, 0.97, "#e8b04a", 0.04); b.disc(1, 1, 0.78, "#0f4a72" if q else "#1a7a9a", 0.05); keep = b.clip; b.clip = b.mask(oval(1, 1, 0.76)); b.fill(R(0, 1.0, 2, 2), "#2a9ab0" if not q else "#1a5a88", 0); b.fill(R(0, 1.4, 2, 2), "#5ad0c8" if not q else "#2a7aa0", 0); b.fill(smooth([(0.1, 0.1), (0.3, 0.62), (0.8, 0.48), (1.3, 0.64), (1.9, 0.40), (1.9, 0.0)], 5), "#0c3450", 0)
    (fish(b, 0.85, 1.18, 0.20, "#ffd45a", 5, 1, stripes=2), fish(b, 1.28, 0.86, 0.13, "#ff8a6a", -4, 1)) if not q else (b.eye(1.02, 1.0, 0.42, iris="#ffe04a", slit=True, look=(0.2, 0), ball="#c8b46a"), b.fill(smooth([(0.2, 1.7), (0.5, 1.30), (1.1, 1.22), (1.7, 1.45), (1.8, 1.9)], 5), "#1a2438", 0.03)); b.clip = keep; [b.stroke([(0.55, 1.25), (0.85, 1.55)], 0.05, "#c8fff4", 0)]
    [b.disc(1 + 0.875 * math.cos(a), 1 + 0.875 * math.sin(a), 0.055, "#8a5a1e", 0.018) for a in np.arange(8) * math.pi / 4 + 0.39]



@pic("tv")
def _tv(b, w, h):
    """A screen of the station: the agent's grin on a test picture."""
    bg(b, "#0a1a3a"); [b.fill(R(0.25 * i, 0, 0.25 * i + 0.26, 1), c, 0) for i, c in enumerate(("#d8e8ff", "#7ad8ff", "#5af0c0", "#b8a0ff", "#ff7ab8", "#ff9a6a", "#5a7aff", "#2a3a7a"))]; b.fill(smooth([(0.34, 0.60), (0.7, 0.30), (1.3, 0.30), (1.66, 0.60), (1.2, 0.68), (0.8, 0.68)], 6), "#1a0a20", 0.03); b.teeth([(0.36, 0.62), (0.8, 0.70), (1.2, 0.70), (1.64, 0.62)], 11, 0.15, "#ffd45a", side=-1, line=0.016); b.teeth([(0.44, 0.50), (0.74, 0.32), (1.26, 0.32), (1.56, 0.50)], 9, 0.11, BONE, side=1, line=0.016); [b.stroke([(0, y), (2, y)], 0.010, "#0a1a3a", 0) for y in np.arange(0.05, 1, 0.09)]; frame(b, w, h, 0.05)


@pic("scope")
def _scope(b, w, h):
    """The lowest note in the world, on a green screen: a slow big wave."""
    bg(b, "#06281e"); [b.stroke([(x, 0), (x, 1)], 0.008, "#0f5a40", 0) for x in np.arange(0.2, 2, 0.2)]; [b.stroke([(0, y), (2, y)], 0.008, "#0f5a40", 0) for y in np.arange(0.2, 1, 0.2)]; p = [(x, 0.5 + 0.32 * math.sin(x * 4.2) * (1 - 0.25 * math.cos(x * 9))) for x in np.linspace(-0.05, 2.05, 50)]; b.stroke(p, 0.09, "#1a9a60", 0); b.stroke(p, 0.035, "#b8ffc8", 0); frame(b, w, h, 0.05, "#c8d0e8")


@pic("martini")
def _martini(b, w, h):
    """The neon sign of the club: a glass, and a fish that dives into it."""
    bg(b, "#1a0a24"); n = lambda p, c, k=0.07: (b.stroke(p, k * 2.4, rgb_mix(c, 0.35), 0), b.stroke(p, k, c, 0), b.stroke(p, k * 0.35, "#fff4f8", 0))                                          # noqa: E731
    n([(0.35, 1.30), (1.0, 0.62), (1.65, 1.30), (0.35, 1.30)], TURQ); n([(1.0, 0.62), (1.0, 0.18)], TURQ); n([(0.62, 0.16), (1.38, 0.16)], TURQ); n(smooth([(0.70, 1.06), (0.9, 1.12), (1.1, 1.04), (1.30, 1.08)], 5, False), LIME, 0.05); n(smooth([(1.30, 1.42), (1.16, 1.60), (1.24, 1.80), (1.46, 1.74), (1.46, 1.54)], 5), PINK, 0.05); n([(1.36, 1.80), (1.30, 1.93), (1.52, 1.90), (1.42, 1.78)], PINK, 0.04)


def rgb_mix(c, k):
    from roomkit import rgb
    return tuple(rgb(c) * k + np.array([0.10, 0.04, 0.14]) * (1 - k))


@pic("stain")
def _stain(b, w, h):
    """A thin place in the skin of the fish: veins like lead, the sea shines through in colors like a church window."""
    bg(b, "#5a1430"); r = np.random.default_rng(12); C = ("#2ad0c8", "#3a8af0", "#9affc0", "#ffd45a", "#ff7ab0", "#7a5af0", "#48e0f0"); cx, cy = 1.0, 2.0
    for j, (r0, r1, n) in enumerate(((0.0, 0.55, 6), (0.55, 1.10, 9), (1.10, 1.66, 13), (1.66, 2.3, 16))):
        for i in range(n):
            a0, a1 = 2 * math.pi * (i + 0.5 * (j % 2)) / n, 2 * math.pi * (i + 1 + 0.5 * (j % 2)) / n; T = lambda q, a: (cx + 0.46 * q * math.cos(a) * (1 + 0.05 * math.sin(3 * a)), cy + 0.86 * q * math.sin(a)); b.fill([T(r0, a0), T(r1, a0), T(r1, (a0 + a1) / 2), T(r1, a1), T(r0, a1)], C[int(r.integers(0, 7))], 0.075, "#6a1a38")                                  # noqa: E731
    b.fill(list(map(tuple, oval(cx, cy, 1.9, 3.0, 0, 50, 0, 360))) + list(map(tuple, oval(cx, cy, 0.90, 1.88, 0, 50, 360, 0))), "#a83a5a", 0); b.stroke(oval(cx, cy, 0.90, 1.88, 0, 60, 0, 360), 0.09, "#6a1a38", 0.3); fish(b, 1.05, 2.05, 0.34, "#ffffff", 12, 1, line=0.05)


def _weed0(b, w, h, seed=3, c="#0f5a7a", d="#1a7a98"):
    """A far forest of tape and sea fans, cut out."""
    r = np.random.default_rng(seed); b.fill([(-0.1, -0.1), (-0.1, 0.12)] + [(x, 0.14 + 0.05 * math.sin(x * 3 + seed)) for x in np.linspace(0, w, 20)] + [(w + 0.1, -0.1)], c, 0)
    for i in range(34):
        x = r.uniform(0.05, w - 0.05); H = r.uniform(0.6, 1.0) * h * (0.35 + 0.6 * abs(math.sin(x * 1.1 + seed))); p = smooth([(x, 0), (x + r.uniform(-0.12, 0.12), H * 0.35), (x + r.uniform(-0.16, 0.16), H * 0.7), (x + r.uniform(-0.22, 0.22), H)], 6, False); b.stroke(p, [0.05, 0.10, 0.075, 0.02], (c, d)[i % 2], 0.4)
    for x in (0.9, 3.3, 5.6, 7.1):
        q = r.uniform(0.35, 0.55); b.stroke([(x, 0), (x, 0.3)], 0.06, c, 0.1); [b.stroke([(x, 0.25), (x + q * math.cos(a), 0.25 + q * math.sin(a))], [0.045, 0.02], c, 0.3) or b.disc(x + q * math.cos(a), 0.25 + q * math.sin(a), 0.07, d, 0) for a in np.linspace(0.35, 2.8, 7)]


def _weed1(b, w, h):
    _weed0(b, w, h, 9, "#0a3a5e", "#0f4a72")


@pic("shoal")
def _shoal(b, w, h):
    """A shoal far away, cut out: silver backs, all one way."""
    r = np.random.default_rng(4)
    for i in range(58):
        x = r.uniform(0.15, w - 0.15); y = 0.5 + r.normal() * 0.20 * math.sin(math.pi * x / w) ** 0.6; b.fill(smooth([(x + 0.075, y), (x, y + 0.030), (x - 0.06, y), (x, y - 0.030)], 4), ("#9ae8f0", "#c8fff0", "#5ab8d0")[i % 3], 0); b.fill([(x - 0.05, y), (x - 0.095, y + 0.035), (x - 0.095, y - 0.035)], ("#9ae8f0", "#c8fff0", "#5ab8d0")[i % 3], 0)


@pic("crowd")
def _crowd(b, w, h):
    """People at the rail in the morning, arms up, seen against the sun, cut out."""
    r = np.random.default_rng(6); C = ("#3a2a5a", "#5a2a5a", "#2a3a6a", "#6a3050", "#2a4a5a")
    for row in range(2):
        for i in range(15):
            x = 0.12 + i * (w - 0.24) / 14 + r.uniform(-0.05, 0.05); H = (0.34 if row else 0.52) + r.uniform(-0.05, 0.05); c = C[int(r.integers(0, 5))]; b.disc(x, H, 0.085, c, 0.016); b.fill(smooth([(x - 0.16, -0.1), (x - 0.15, H - 0.18), (x, H - 0.08), (x + 0.15, H - 0.18), (x + 0.16, -0.1)], 4), c, 0.016)
            for s in (-1, 1):
                up = r.random() < 0.62; e = (x + s * r.uniform(0.16, 0.26), H + r.uniform(0.18, 0.42)) if up else (x + s * 0.24, H - 0.40); b.stroke([(x + s * 0.12, H - 0.18), ((x + e[0]) / 2 + s * 0.08, (H + e[1]) / 2 - 0.02), e], [0.065, 0.055, 0.045], c, 0.1); up and r.random() < 0.3 and heart(b, e[0], e[1] + 0.10, 0.08, "#ffb0c0", 0.01)


@pic("manta")
def _manta(b, w, h):
    """A manta like a big hat, far away, cut out."""
    b.fill(smooth([(0.05, 0.42), (0.6, 0.66), (0.9, 0.84), (1.1, 0.84), (1.4, 0.66), (1.95, 0.42), (1.4, 0.40), (1.05, 0.20), (0.95, 0.20), (0.6, 0.40)], 6), "#2a6a98", 0); b.stroke([(1.0, 0.22), (1.05, 0.02)], [0.04, 0.012], "#2a6a98", 0.2); b.fill(smooth([(0.5, 0.52), (0.9, 0.72), (1.1, 0.72), (1.5, 0.52), (1.0, 0.44)], 6), "#3a86b0", 0)


@pic("barnacles")
def _barnacles(b, w, h):
    r = np.random.default_rng(3); p = sorted([(1 + r.normal() * 0.38, 1 + r.normal() * 0.34, r.uniform(0.06, 0.15)) for _ in range(26)], key=lambda q: -q[1])
    [b.disc(x, y, q, ("#e8dcc0", "#c8c0a8", "#a8b0a0")[i % 3], 0.025) or b.disc(x, y + q * 0.1, q * 0.45, "#3a3448", 0.012) for i, (x, y, q) in enumerate(p) if q < x < 2 - q and q < y < 2 - q]


@pic("moss")
def _moss(b, w, h):
    """Weed that hangs over an edge."""
    r = np.random.default_rng(7); b.fill(smooth([(0.02, 0.98), (0.03, 0.80), (0.5, 0.74), (1.0, 0.80), (1.5, 0.74), (1.97, 0.80), (1.98, 0.98)], 5), "#4a8a4a", 0); [b.stroke(smooth([(x, 0.90), (x + r.uniform(-0.06, 0.06), 0.6), (x + r.uniform(-0.1, 0.1), 0.9 - q)], 5, False), [0.07, 0.05, 0.012], ("#4a8a4a", "#6aa84a", "#2f6a4a")[i % 3], 0.3) for i, (x, q) in enumerate(zip(np.linspace(0.08, 1.92, 22), r.uniform(0.25, 0.85, 22)))]


@pic("follow")
def _follow(b, w, h):
    """The way on, sprayed on the wall by somebody friendly: a yellow fish and three bubbles."""
    fish(b, 1.05, 0.5, 0.44, "#ffd21e", 0, 1, line=0.045); b.stroke(smooth([(1.30, 0.34), (1.18, 0.26), (1.04, 0.32)], 5, False), 0.03, BLACK, 0.1); [b.disc(1.62 + 0.13 * i, 0.60 + 0.10 * i, 0.05 - 0.01 * i, "#ffd21e", 0.014) for i in range(3)]


@pic("crack")
def _crack(b, w, h):
    r = np.random.default_rng(9)
    for a in np.arange(7) * 0.9:
        p = [(1.0, 0.5)]
        for i in range(5):
            a += r.uniform(-0.5, 0.5); p.append((p[-1][0] + 0.17 * math.cos(a), p[-1][1] + 0.085 * math.sin(a)))
        b.stroke(p, [0.045, 0.03, 0.008], "#1a1424", 0.3)


@pic("ringmark")
def _ringmark(b, w, h):
    """Wet rings of glasses."""
    [b.stroke(oval(x, y, q, None, 0, 40, 0, a), 0.05, "#5a2440", 0.2) for x, y, q, a in ((0.42, 0.55, 0.28, 330), (0.66, 0.40, 0.24, 290))]


pic("client")(lambda b, w, h, q=0: (_star0, _star1, _star2, _star3)[q](b, w, h)); pic("porthole")(lambda b, w, h, q=0: _ph0(b, w, h, q)); pic("weed")(lambda b, w, h, q=0: (_weed0, _weed1)[q](b, w, h))


SURFACES = {"rock": (rock, 5.0, 1024), "sand": (sand, 2.5, 512), "quay": (quay, 2.5, 512), "carpet": (carpet, 1.25, 512), "parquet": (parquet, 2.5, 512), "coffer": (coffer, 2.5, 512), "damask": (damask, 1.25, 512), "flesh": (flesh, 2.5, 512), "canopy": (canopy, 3.0, 1024),
            "tin": (pp.tin, 2.5, 1024), "tiles": (pp.tiles, 2.5, 512), "planks": (pp.planks, 2.5, 1024)}
SHINE = ("canopy",)
PROPS = {"cone": (0, 0, 2, 2), "jukebox": (2, 0, 2, 2), "cassette:0": (4, 0, 2, 1), "cassette:1": (4, 1, 2, 1), "cassette:2": (6, 0, 2, 1), "keys": (6, 1, 2, 1), "client:0": (0, 2, 2, 2), "client:1": (2, 2, 2, 2), "client:2": (4, 2, 2, 2), "client:3": (6, 2, 2, 2), "mixer": (0, 4, 2, 1), "reel": (2, 4, 1, 1), "gauge": (3, 4, 1, 1), "coil": (4, 4, 1, 1), "foam": (5, 4, 1, 1), "drumhead": (6, 4, 1, 1), "fan": (7, 4, 1, 1),
         "suitcase:0": (0, 5, 1, 1), "suitcase:1": (1, 5, 1, 1), "box:0": (2, 5, 1, 1), "box:1": (3, 5, 1, 1), "grille": (4, 5, 1, 1), "radio": (5, 5, 1, 1), "tourcase:0": (6, 5, 2, 1), "mural": (0, 6, 4, 2), "bus": (4, 6, 4, 2)}
SCREEN = {"porthole:0": (0, 0, 2, 2), "porthole:1": (2, 0, 2, 2), "stain": (4, 0, 2, 4), "martini": (6, 0, 2, 2), "tv": (0, 2, 2, 1), "scope": (2, 2, 2, 1), "rows": 4}
CUT = {"weed:0": (0, 0, 8, 2), "weed:1": (0, 2, 8, 2), "shoal": (0, 4, 4, 1), "crowd": (4, 4, 4, 1), "manta": (0, 5, 2, 1), "rows": 6}
DECALS = {"barnacles": (0, 0, 2, 2), "moss": (2, 0, 2, 1), "follow": (2, 1, 2, 1), "crack": (4, 0, 2, 1), "ringmark": (4, 1, 1, 1), "g_note": (5, 1, 1, 1), "drips:0": (6, 0, 2, 2), "rows": 2}


def materials(k, surfaces):
    """surfaces: names from SURFACES or from pitkit_paint.SURFACES. Picture sheets: props (lit), screen (shine), cut (backdrops, shine, cut out), decal (lit, cut out)."""
    me = sys.modules[__name__]; base = rev(ink, pp.st); all_ = dict(pp.SURFACES, **SURFACES); out = pp.out
    for n in surfaces:
        f, m, px = all_[n]; tg.GENERATORS["pit_" + n] = lambda size=px, seed=0, f=f, **_: out(f(size).array(0.0)); k.material(n, "pit_" + n, m, px, dict(rev=rev(f, Tile, quad) + base), **(dict(unshaded=True) if n in SHINE else {}))
    tg.GENERATORS["pit_skin"] = lambda size=1024, seed=0, **_: out(k.frames.skin.paint()); k.material("trim", "pit_skin", 1.0, 1024, dict(rev=base)); k.material("cloth", "pit_skin", 1.0, 1024, dict(rev=base), cull="off", transparency="cutout", alpha_cutoff=0.5)
    src = rev(ink, pics) + rev(pp) + rev(*[f for n, f in inspect.getmembers(me, inspect.isfunction) if f.__module__ == __name__ and n not in ("materials", *SURFACES)]); k.cells_ = {}; cut = dict(transparency="cutout", alpha_cutoff=0.5)
    for key, lay, px, kw in (("props", PROPS, 2048, {}), ("screen", SCREEN, 1024, dict(unshaded=True)), ("cut", CUT, 2048, dict(unshaded=True, cull="off", **cut)), ("decal", DECALS, 1024, cut)):
        if not lay:
            continue
        q = "pit5_" + key; f = pics.cutouts if key in ("decal", "cut") else pics.sheet; tg.GENERATORS[q] = lambda size=px, seed=0, f=f, lay=lay, **_: out(*f(lay, size)); k.material(key, q, 1.0, px, dict(rev=src, layout={a: list(c) if isinstance(c, tuple) else c for a, c in lay.items()}), **kw); c = pics.cells(lay, px)
        if key == "decal":
            k.decals = c
        else:
            k.cells_.update(c); k.sheet_of.update({n: key for n in c})
    if "decal" not in k.mat:                                                 # the first gray version has no pictures yet
        k.material("decal", None)
    k.material("glow", None, unshaded=True, cull="off", transparency="cutout", alpha_cutoff=0.5); k.material("beam", None, unshaded=True, cull="off", transparency="blend"); k.material("dark", None, unshaded=True, tint=(0.05, 0.035, 0.07, 1)); k.unlit |= {"screen", "cut", "dark", *SHINE}


if __name__ == "__main__":                                                   # look at the sheets: build_floor5_paint.py <folder> [props screen cut decal surf]
    from PIL import Image
    to = sys.argv[1]; big = lambda a: Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))                                                        # noqa: E731
    for key, lay, px, f in (("props", PROPS, 1536, pics.sheet), ("screen", SCREEN, 1024, pics.sheet), ("cut", CUT, 1536, pics.cutouts), ("decal", DECALS, 1024, pics.cutouts)):
        if lay and (len(sys.argv) < 3 or key in sys.argv[2:]):
            o = f(lay, px); a = o[0] if len(o) == 1 else o[0] * o[1][..., None] + np.array([0.55, 0.45, 0.75]) * (1 - o[1][..., None]); big(a).save("%s/%s.png" % (to, key))
    if len(sys.argv) < 3 or "surf" in sys.argv[2:]:
        S = [np.asarray(big(f(400).array(0.0))) for f, _, _ in SURFACES.values()]; S += [S[0] * 0] * (-len(S) % 4); Image.fromarray(np.concatenate([np.concatenate(S[i:i + 4], 1) for i in range(0, len(S), 4)], 0)).save(to + "/surf.png")
