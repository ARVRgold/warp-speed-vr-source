"""build_floor7_paint - the print shop of floor 7, DEAD ON TOUR: lawns, cobbles, a hotel that has seen better centuries, ice, a sewer, the inside of an ear;
gravestones, shop fronts, fans. Surfaces are white paper with black ink (the room gives the color), pictures carry their colors, no letters, no digits."""
import inspect
import math
import sys

import numpy as np

import pitkit_paint as pp
from pitkit_paint import BLACK, BONE, HOT, PAPER, Tile, frame, g, hand, heart, oval, pic, pics, quad, rev, smile, smooth, tg, R, ink  # noqa: F401

ORANGE, MOSS, PLUM, GLOW, MINT, WINE, NIGHT, AMBER, ICE, SKIN = "#ff8a2a", "#7a9a3a", "#6a3a8a", "#7dff3a", "#7fe0b8", "#a3243c", "#1a1440", "#ffc04a", "#bfeaff", "#a8c878"


# =============================================================================================== surfaces that repeat
def grass(px):
    """A lawn nobody mows: tufts in rows that the wind combed, clover, a bone."""
    b = Tile(2.5, px, g(0.80), 61); r = np.random.default_rng(61); f, h = b.wave(3), b.wave(17); b.dotted(lambda x, y: np.clip(f(x, y) * 1.6 - 0.8, 0, 0.7), g(0.60), 46); b.dotted(lambda x, y: np.clip(h(x, y) * 1.6 - 0.95, 0, 0.6), g(0.98), 38)
    for k in range(120):
        x, y = r.uniform(0, 2.5, 2); s = r.uniform(0.045, 0.10); v = float(r.choice([0.40, 0.52, 0.98, 1.0])); [b.stroke([(x + q * 0.018, y), (x + q * 0.034 + 0.01, y + s * 0.6), (x + q * 0.06 + 0.03, y + s)], [0.016, 0.010, 0.003], g(v), 0.2) for q in (-1, 0, 1)]
    for _ in range(9):
        x, y = r.uniform(0, 2.5, 2); [b.disc(x + 0.030 * math.cos(a), y + 0.030 * math.sin(a), 0.026, g(1.0), 0.008) for a in (0.5, 2.6, 4.7)]
    return b


def cobble(px):
    """Round stones in arcs, polished by a hundred years of shuffling."""
    b = Tile(2.5, px, g(0.30), 62); r = np.random.default_rng(62); n = 9; s = 2.5 / n
    for j in range(n):
        for i in range(n):
            x, y = (i + 0.5 * (j % 2) + 0.5) * s, (j + 0.5) * s; v = float(r.choice([0.70, 0.80, 0.88, 0.96])); q = [(x + s * r.uniform(0.43, 0.50) * math.copysign(abs(math.cos(a)) ** 0.66, math.cos(a)), y + s * r.uniform(0.42, 0.49) * math.copysign(abs(math.sin(a)) ** 0.66, math.sin(a))) for a in np.linspace(0, 6.283, 9)[:-1]]; b.fill(smooth(q, 4), g(v), 0.010, shade=(g(v * 0.70), -65, 0.45, 0.036)); b.stroke([(x - s * 0.24, y + s * 0.26), (x + s * 0.06, y + s * 0.32)], [0.004, 0.020, 0.004], g(1.0), 0.2)
    f = b.wave(6); b.dotted(lambda x, y: np.clip(f(x, y) * 1.5 - 0.9, 0, 0.55), g(0.45), 50); return b


def panel(px):
    """Dark wood in frames, 1.25 m high, one coffin shape in every second field."""
    b = Tile(1.25, px, BLACK, 63)
    for i in range(2):
        x = i * 0.625; b.fill([(x + 0.010, 0.0), (x + 0.615, 0.0), (x + 0.615, 1.25), (x + 0.010, 1.25)], g(0.80), 0); b.stroke([(x + 0.03, 0.10), (x + 0.595, 0.10)], 0.020, BLACK, 0.05); b.stroke([(x + 0.03, 1.13), (x + 0.595, 1.13)], 0.020, BLACK, 0.05); b.stroke([(x + 0.03, 1.165), (x + 0.595, 1.165)], 0.016, g(1.0), 0.05)
        q = [(x + 0.10, 0.20), (x + 0.525, 0.20), (x + 0.525, 1.03), (x + 0.10, 1.03)] if i == 0 else [(x + 0.19, 0.20), (x + 0.435, 0.20), (x + 0.525, 0.76), (x + 0.41, 1.03), (x + 0.215, 1.03), (x + 0.10, 0.76)]
        b.fill(q, g(0.66), 0.018); c = np.mean(q, 0); b.fill([tuple(c + (np.array(p) - c) * 0.80) for p in q], g(0.90), 0.010); b.stroke([tuple(c + (np.array(p) - c) * 0.72) for p in (q[-1], q[0])], [0.004, 0.014, 0.004], g(1.0), 0.1)
    return b


def damask(px):
    """Wallpaper: stripes, and a lily that looks back at you."""
    b = Tile(1.25, px, g(0.90), 64)
    for i in range(2):
        x = i * 0.625; b.fill([(x, -0.1), (x + 0.3125, -0.1), (x + 0.3125, 1.4), (x, 1.4)], g(0.80), 0); [b.stroke([(x + e, -0.1), (x + e, 1.4)], 0.010, g(0.55), 0.05) for e in (0.0, 0.3125)]
    for x, y in ((0.156, 0.30), (0.781, 0.92), (0.469, 0.92), (1.094, 0.30)):
        t = 0.62 if x in (0.156, 0.781) else 0.70; T = lambda q, m=1: [(x + m * u * 0.105, y + v * 0.13) for u, v in q]                     # noqa: E731,B023
        [b.fill(smooth(T([(0.0, -0.4), (0.7, -0.2), (1.1, 0.5), (0.7, 1.1), (0.75, 0.5), (0.2, 0.1)], m), 5), g(t), 0) for m in (1, -1)]; b.fill(smooth(T([(0, 1.7), (0.42, 0.9), (0.2, 0.1), (-0.2, 0.1), (-0.42, 0.9)]), 5), g(t), 0); b.fill(smooth(T([(0, -1.5), (0.3, -0.9), (0, -0.4), (-0.3, -0.9)]), 5), g(t), 0); [b.disc(x + m * 0.052, y + 0.055, 0.020, g(1.0), 0.006) for m in (1, -1)]; [b.disc(x + m * 0.050, y + 0.052, 0.008, BLACK, 0) for m in (1, -1)]
    return b


def carpet(px):
    """Hotel carpet: crossed bones in lozenges."""
    b = Tile(1.25, px, g(0.72), 65); s = 1.25 / 4
    for i in range(4):
        for j in range(4):
            x, y = (i + 0.5) * s, (j + 0.5) * s; odd = (i + j) % 2; b.fill([(x - s * 0.48, y), (x, y - s * 0.48), (x + s * 0.48, y), (x, y + s * 0.48)], g(0.96 if odd else 0.52), 0.010); b.fill([(x - s * 0.36, y), (x, y - s * 0.36), (x + s * 0.36, y), (x, y + s * 0.36)], g(0.80 if odd else 0.66), 0.006)
            if odd:
                for m in (1, -1):
                    d = np.array([m, 1.0]) * 0.036; b.stroke([(x - d[0], y - d[1]), (x + d[0], y + d[1])], 0.016, BLACK, 0.05); [b.disc(x + e * d[0] * 1.15 + q[0], y + e * d[1] * 1.15 + q[1], 0.010, BLACK, 0) for e in (1, -1) for q in ((0.007 * m, -0.007), (-0.007 * m, 0.007))]
            else:
                b.disc(x, y, 0.022, g(1.0), 0.006)
    return b


def coffer(px):
    """A ceiling of deep square boxes with a rosette in each."""
    b = Tile(2.5, px, g(0.90), 66)
    for i in range(2):
        for j in range(2):
            x, y = i * 1.25 + 0.625, j * 1.25 + 0.625
            for q, v in ((0.52, 0.55), (0.44, 0.78), (0.36, 0.62), (0.30, 0.86)):
                b.fill([(x - q, y - q), (x + q, y - q), (x + q, y + q), (x - q, y + q)], g(v), 0.016)
            b.fill([(x - 0.44, y + 0.44), (x + 0.44, y + 0.44), (x + 0.36, y + 0.36), (x - 0.36, y + 0.36)], g(0.42), 0.010); [b.fill(smooth([(x, y), (x + 0.20 * math.cos(a - 0.3), y + 0.20 * math.sin(a - 0.3)), (x + 0.24 * math.cos(a), y + 0.24 * math.sin(a)), (x + 0.20 * math.cos(a + 0.3), y + 0.20 * math.sin(a + 0.3))], 4), g(1.0), 0.012) for a in np.arange(8) * math.pi / 4]; b.disc(x, y, 0.07, g(0.7), 0.012)
    return b


def ice(px):
    """Ice with the loops of a thousand skates and something that lies below."""
    b = Tile(5.0, px, g(0.93), 67); r = np.random.default_rng(67); f, h = b.wave(5), b.wave(12); b.dotted(lambda x, y: np.clip(f(x, y) * 1.6 - 0.86, 0, 0.6), g(0.74), 60); b.dotted(lambda x, y: np.clip(h(x, y) * 1.6 - 0.95, 0, 0.7), g(1.0), 44)
    for _ in range(26):
        x, y = r.uniform(0, 5, 2); a0 = r.uniform(0, 360); q = r.uniform(0.35, 1.2); p = oval(x, y, q, q * r.uniform(0.5, 1), r.uniform(0, 90), 26, a0, a0 + r.uniform(80, 260)); b.stroke(p, [0.003, 0.014, 0.010, 0.003], g(float(r.choice([0.56, 0.62, 1.0]))), 0.2); b.stroke([(u + 0.05, v + 0.03) for u, v in p[2:-4]], [0.002, 0.008, 0.002], g(1.0), 0.2)
    for x, y in ((1.2, 3.6), (3.7, 1.3)):                                    # a crack
        for a in (0.4, 2.3, 4.0):
            d = np.array([math.cos(a), math.sin(a)]); n = np.array([-d[1], d[0]]); b.stroke([(x, y), tuple(np.array([x, y]) + d * 0.28 + n * 0.06), tuple(np.array([x, y]) + d * 0.55 - n * 0.03), tuple(np.array([x, y]) + d * 0.80 + n * 0.05)], [0.020, 0.012, 0.004], g(0.42), 0.2)
    return b


def checks(px):
    """The floor of a salon: black and white, one corner missing."""
    b = Tile(1.25, px, BLACK, 68); s = 1.25 / 2; r = np.random.default_rng(68)
    for i in range(2):
        for j in range(2):
            w = (i + j) % 2; b.fill(quad(i * s + 0.008, j * s + 0.008, i * s + s - 0.008, j * s + s - 0.008, r, 0.003, 0.02), g(0.97 if w else 0.34), 0); b.stroke([(i * s + 0.07, j * s + s - 0.07), (i * s + 0.26, j * s + s - 0.07)], [0.004, 0.018, 0.004], g(1.0 if w else 0.55), 0.1)
    b.stroke([(0.72, 0.05), (0.80, 0.16), (0.78, 0.24), (0.90, 0.36)], [0.012, 0.008, 0.003], BLACK, 0.2); return b


def plaster(px):
    """Old plaster: big calm patches, a few cracks, one place where the bricks show."""
    b = Tile(5.0, px, g(0.92), 69); r = np.random.default_rng(69); f = b.wave(4); b.dotted(lambda x, y: np.clip(f(x, y) * 1.6 - 0.9, 0, 0.55), g(0.70), 56)
    for _ in range(7):
        p = r.uniform(0, 5, 2); a = r.uniform(0, 6.3); q = [p]
        for _s in range(5):
            a += r.uniform(-0.8, 0.8); q.append(q[-1] + 0.20 * np.array([math.cos(a), math.sin(a)]))
        b.stroke(q, [0.018, 0.010, 0.003], g(0.35), 0.3)
    for x, y in ((1.3, 1.5), (3.8, 3.9)):
        b.fill(smooth([(x - 0.42, y - 0.18), (x + 0.10, y - 0.30), (x + 0.46, y - 0.10), (x + 0.36, y + 0.24), (x - 0.12, y + 0.30), (x - 0.46, y + 0.12)], 5), g(0.45), 0.020); [b.fill(quad(x + u, y + v, x + u + 0.24, y + v + 0.10, r, 0.006), g(0.80), 0.010) for u, v in ((-0.34, -0.08), (-0.06, -0.08), (0.20, -0.08), (-0.20, 0.05), (0.08, 0.05), (-0.06, -0.21))]
    return b


def sewer(px):
    """Long bricks of a vault, wet, with slime between them."""
    b = Tile(2.5, px, g(0.26), 70); r = np.random.default_rng(70); H = 2.5 / 8
    for j in range(8):
        for i in range(4):
            x = i * 0.625 + (0.3125 if j % 2 else 0); y = j * H; v = float(r.choice([0.72, 0.82, 0.90, 0.97])); b.fill(quad(x + 0.016, y + 0.014, x + 0.609, y + H - 0.014, r, 0.010, 0.05), g(v), 0.012, shade=(g(v * 0.70), -80, 0.42, 0.034)); b.stroke([(x + 0.08, y + H - 0.065), (x + r.uniform(0.24, 0.45), y + H - 0.060)], [0.004, 0.020, 0.004], g(1.0), 0.2)
            if r.random() < 0.4:
                u = x + r.uniform(0.1, 0.5); L = r.uniform(0.10, 0.26); b.fill(smooth([(u - 0.05, y + 0.02), (u + 0.05, y + 0.02), (u + 0.025, y - L * 0.6), (u, y - L), (u - 0.025, y - L * 0.6)], 5), g(0.50), 0.010); b.disc(u - 0.006, y - L * 0.72, 0.008, g(1.0), 0)
    return b


def flesh(px):
    """Skin from the inside: soft folds that run along, fine veins, a hair here and there."""
    b = Tile(5.0, px, g(0.95), 71); r = np.random.default_rng(71); f, h = b.wave(2), b.wave(14); b.dotted(lambda x, y: np.clip(f(x, y) * 1.6 - 0.8, 0, 0.6), g(0.78), 54)
    for j in range(7):
        y0 = (j + 0.5) * 5 / 7; p = [(x, y0 + 0.16 * math.sin(2 * math.pi * x / 5 + j) + 0.07 * math.sin(2 * math.pi * x / 5 * 3 + 2 * j)) for x in np.linspace(0, 5, 40)]; a = int(r.integers(4, 14)); q = p[a:a + int(r.integers(16, 24))]; b.stroke(q, [0.004, 0.044, 0.030, 0.004], g(0.62), 0.3); b.stroke([(x, y + 0.055) for x, y in q[2:-2]], [0.004, 0.030, 0.004], g(1.0), 0.3)
    for _ in range(9):
        p = r.uniform(0, 5, 2); a = r.uniform(0, 6.3); q = [p]
        for _s in range(6):
            a += r.uniform(-0.7, 0.7); q.append(q[-1] + 0.16 * np.array([math.cos(a), math.sin(a)]))
        b.stroke(q, [0.014, 0.008, 0.003], g(0.70), 0.4)
    return b


def pitch(px):
    """A stadium lawn, mown in stripes of 2.5 m, with the prints of a thousand little socks."""
    b = Tile(5.0, px, g(0.94), 72); r = np.random.default_rng(72); b.fill([(-0.1, 0), (5.1, 0), (5.1, 2.5), (-0.1, 2.5)], g(0.78), 0); f = b.wave(4); b.dotted(lambda x, y: np.clip(f(x, y) * 0.9 - 0.62, 0, 0.22), g(0.74), 60)
    for _ in range(420):
        x, y = r.uniform(0, 5, 2); s = r.uniform(0.05, 0.12); b.stroke([(x, y), (x + (0.03 if y < 2.5 else -0.03), y + s)], [0.016, 0.003], g(float(r.choice([0.55, 0.62, 1.0]))), 0.2)
    return b


def shingle(px):
    """Roof: scales in rows, some gone, some crooked."""
    b = Tile(2.5, px, g(0.22), 73); r = np.random.default_rng(73); n = 8; s = 2.5 / n
    for j in range(n, -1, -1):
        for i in range(n):
            x, y = (i + 0.5 * (j % 2) + 0.5) * s, (j % n) * s if j < n else 2.5; v = float(r.choice([0.62, 0.74, 0.84, 0.94])) if j < n else 0.8; t = r.uniform(-0.02, 0.02); b.fill([(x - s * 0.47, y + s * 1.05), (x - s * 0.47 + t, y + s * 0.12), (x - s * 0.24 + t, y - s * 0.06), (x + s * 0.24 + t, y - s * 0.06), (x + s * 0.47 + t, y + s * 0.12), (x + s * 0.47, y + s * 1.05)], g(v), 0.014, shade=(g(v * 0.7), 90, 0.4, 0.04))
    return b


# =============================================================================================== pictures
SHIRTS = ("#ff6a3a", "#8a4ac0", "#2a9a8a", "#ffc04a", "#e0407a", "#4a6ad0"); SKINS = ("#a8c878", "#8ab8a0", "#c8b0d8", "#d8c878", "#90b8d0"); HAIR = ("#3a2050", "#a3243c", "#1f4a5a", "#e8743c", "#5a3a2a", "#f4ead8")


def head(b, x, y, r, q, ear=True, wake=False, tilt=0.0, flat=False):
    """A fan's head: felt with seams, two buttons that do not match, a mouth sewn on in a hurry. ear: the worm glows in it."""
    g_ = np.random.default_rng(q * 7 + 3); c = SKINS[q % 5]; hc = HAIR[(q * 5 + 1) % 6]; a = math.radians(tilt); T = lambda pts: [(x + r * (u * math.cos(a) - v * math.sin(a)), y + r * (u * math.sin(a) + v * math.cos(a))) for u, v in pts]; L = r * 0.10                                                         # noqa: E731
    e = 1 if q % 2 else -1; [b.fill(smooth(T([(m * 0.82, 0.22), (m * 1.22, 0.36), (m * 1.26, -0.06), (m * 0.86, -0.26)]), 5), c, L) for m in (1, -1)]
    if q % 6 in (0, 3):                                                      # hair behind
        b.fill(smooth(T([(-1.05, -0.5), (-1.1, 0.5), (-0.6, 1.15), (0.0, 1.2), (0.6, 1.15), (1.1, 0.5), (1.05, -0.5), (0.0, -0.2)]), 5), hc, L)
    b.fill(smooth(T([(-0.86, 0.1), (-0.74, 0.72), (-0.2, 1.0), (0.36, 0.96), (0.80, 0.62), (0.88, 0.0), (0.66, -0.66), (0.1, -0.98), (-0.5, -0.86), (-0.80, -0.42)]), 6), c, L, shade=(tuple(np.array(pp.pics.R and rgb_(c)) * 0.72), -60 + tilt, 0.42, r * 0.10))
    p = T([(0.10, 0.95), (0.84, 0.50), (0.60, 0.05), (0.06, 0.34)]); b.fill(p, SKINS[(q + 2) % 5], L * 0.7); [b.stroke([p_ + np.array([math.cos(t), math.sin(t)]) * r * 0.10, p_ - np.array([math.cos(t), math.sin(t)]) * r * 0.10], L * 0.55, BLACK, 0.1) for p_, t in [(np.array(p[2]) * (1 - w) + np.array(p[3]) * w, a + 1.0) for w in (0.2, 0.5, 0.8)]]
    if ear:
        ex, ey = T([(e * 1.08, 0.10)])[0]; b.disc(ex, ey, r * 0.30, "#d8ff9a", 0); b.disc(ex, ey, r * 0.22, GLOW, L * 0.6)
    (x0, y0), (x1, y1) = T([(-0.36, 0.18), (0.36, 0.22)]); r0, r1 = (0.25, 0.17) if q % 2 else (0.18, 0.26)
    for u, v, w, cc in ((x0, y0, r0, "#fff6e2"), (x1, y1, r1, "#ffe08a")):
        if wake:
            b.disc(u, v, w * r * 1.15, "#ffffff", L * 0.8); b.disc(u, v + 0.04 * r, w * r * 0.55, BLACK, 0); b.disc(u - 0.06 * r, v + 0.10 * r, w * r * 0.18, "#ffffff", 0)
        else:
            b.disc(u, v, w * r, cc, L * 0.8); [b.stroke([(u - w * r * 0.5 * m, v - w * r * 0.5), (u + w * r * 0.5 * m, v + w * r * 0.5)], L * 0.6, BLACK, 0.05) for m in (1, -1)]
    if wake:
        b.fill(smooth(T([(-0.42, -0.28), (0.0, -0.36), (0.42, -0.26), (0.26, -0.66), (0.0, -0.74), (-0.26, -0.66)]), 5), "#5a1a3a", L * 0.8); b.fill(T([(-0.30, -0.33), (0.30, -0.32), (0.26, -0.43), (-0.26, -0.44)]), "#ffffff", 0)
    elif flat:                                                               # nose and mouth squashed on the glass
        b.disc(*T([(0.0, -0.08)])[0], r * 0.20, "#f0e0c0", L * 0.7, ry=r * 0.15); b.disc(*T([(0.02, -0.48)])[0], r * 0.34, "#5a1a3a", L * 0.8, ry=r * 0.20); b.disc(*T([(0.10, -0.52)])[0], r * 0.17, "#ff7a9a", L * 0.5, ry=r * 0.10)
    else:
        m = T([(-0.50, -0.42), (-0.2, -0.50 - 0.1 * (q % 3)), (0.2, -0.46), (0.52, -0.34 - 0.1 * (q % 2))]); b.stroke(m, L * 1.1, BLACK, 0.2); [b.stroke([np.array(p_) + [0, r * 0.11], np.array(p_) - [0, r * 0.11]], L * 0.7, BLACK, 0.1) for p_ in (m[1], m[2], (np.array(m[1]) + m[2]) / 2)]
    k = q % 6                                                                # what grows or sits on top
    if k == 1:
        [b.fill(T([(u - 0.14, 0.80), (u + 0.06 * (u > 0) - 0.02, 1.42 - 0.3 * abs(u)), (u + 0.14, 0.80)]), hc, L * 0.7) for u in (-0.45, -0.15, 0.15, 0.45)]
    elif k == 2:
        b.fill(smooth(T([(-1.02, 0.62), (0.0, 0.84), (1.02, 0.62), (0.0, 0.48)]), 5), hc, L * 0.8); b.fill(T([(-0.56, 0.74), (-0.60, 1.42), (0.60, 1.42), (0.56, 0.74)]), hc, L * 0.8); b.fill(T([(-0.57, 0.78), (-0.58, 0.96), (0.58, 0.96), (0.57, 0.78)]), ORANGE, L * 0.5)
    elif k == 4:
        b.fill(smooth(T([(-0.84, 0.44), (-0.70, 0.98), (0.0, 1.24), (0.70, 0.98), (0.84, 0.44), (0.4, 0.70), (0.0, 0.62), (-0.4, 0.70)]), 5), hc, L * 0.8)
    elif k == 5:
        b.stroke(T([(0.0, 0.92), (0.04, 1.30), (0.22, 1.40)]), L * 1.4, hc, 0.1); b.disc(*T([(0.30, 1.42)])[0], r * 0.13, "#ff7ac0", L * 0.6)


def rgb_(c):
    from pitkit import rgb
    return rgb(c)


def fan_(b, x, y, s, q, ear=True, wake=False, up=None):
    """A whole fan, s high, feet at y: tour shirt, arms up or out, a foam finger now and then."""
    u = s / 1.75; L = 0.030 * u; c = SHIRTS[(q * 5 + 2) % 6]; k = SKINS[q % 5]; up = q % 3 if up is None else up; tr = ("#3a2f6a", "#4a3a4a", "#2a4a5a")[q % 3]
    [b.limb([(x + m * 0.11 * u, y + 0.72 * u), (x + m * 0.13 * u, y + 0.35 * u), (x + m * 0.14 * u, y + 0.03 * u)], [0.17 * u, 0.15 * u, 0.15 * u], tr, L) for m in (1, -1)]
    b.fill(smooth([(x - 0.25 * u, y + 0.66 * u), (x + 0.25 * u, y + 0.66 * u), (x + 0.27 * u, y + 1.0 * u), (x + 0.21 * u, y + 1.24 * u), (x - 0.21 * u, y + 1.24 * u), (x - 0.27 * u, y + 1.0 * u)], 4), c, L, shade=(tuple(np.array(rgb_(c)) * 0.66), -70, 0.4, 0.05 * u))
    b.disc(x, y + 0.98 * u, 0.085 * u, "#ffe9b8", L * 0.7); b.disc(x, y + 0.98 * u, 0.050 * u, HOT, 0); [b.disc(x + m * 0.018 * u, y + 0.99 * u, 0.011 * u, BLACK, 0) for m in (1, -1)]
    for m in (1, -1):
        hi = up == 0 or (up == 1 and m == 1); e = [(x + m * 0.23 * u, y + 1.16 * u), (x + m * (0.42 if hi else 0.40) * u, y + (1.30 if hi else 1.02) * u), (x + m * (0.38 if hi else 0.52) * u, y + (1.66 if hi else 1.12) * u)]; b.limb(e, [0.13 * u, 0.11 * u, 0.10 * u], k, L); b.limb(e[:2], [0.15 * u, 0.14 * u], c, L)
        if hi and q % 4 == 1 and m == 1:                                     # foam finger
            px, py = e[2]; b.fill(smooth([(px - 0.16 * u, py - 0.08 * u), (px + 0.17 * u, py - 0.08 * u), (px + 0.20 * u, py + 0.14 * u), (px + 0.36 * u, py + 0.24 * u), (px + 0.30 * u, py + 0.33 * u), (px + 0.14 * u, py + 0.27 * u), (px + 0.01 * u, py + 0.28 * u), (px + 0.0 * u, py + 0.62 * u), (px - 0.17 * u, py + 0.62 * u), (px - 0.19 * u, py + 0.14 * u)], 4), "#ffd21e", L); [b.stroke([(px + (0.02 + 0.055 * j) * u, py + 0.08 * u), (px + (0.02 + 0.055 * j) * u, py + 0.24 * u)], L * 0.6, BLACK, 0.1) for j in range(3)]
        else:
            b.disc(e[2][0], e[2][1] + 0.03 * u, 0.075 * u, k, L)
    head(b, x + (0.03 if q % 2 else -0.03) * u, y + 1.44 * u, 0.215 * u, q, ear, wake, (-14, 8, 0, 12, -6)[q % 5])


@pic("crowd")
def _crowd(b, w, h, q):
    """A row of the crowd: q 0 under the spell, 1 awake."""
    n = 17
    for i in range(n):
        fan_(b, (i + 0.5) * w / n + 0.05 * math.sin(3 * i), -0.30 + 0.08 * (i % 3 == 0), 0.92 + 0.05 * (i % 2), i * 7 + q * 3 + 1, ear=q == 0, wake=q == 1, up=0 if q == 1 or i % 4 else None)


@pic("press")
def _press(b, w, h, q):
    """The crowd flat against a shop window: faces, palms, one tongue."""
    n = 4; r = 0.33
    for i in range(n + 1):
        fan_(b, i * w / n, 0.02, 1.80, i * 3 + q * 7 + 2, up=0)
    for i in range(n):
        x = (i + 0.5) * w / n; y = 0.86 + 0.14 * ((i + q) % 2); c = SKINS[(i * 2 + q) % 5]; sc = SHIRTS[(i + q) % 6]; b.fill(smooth([(x - 0.36, -0.1), (x + 0.36, -0.1), (x + 0.34, y - 0.34), (x - 0.34, y - 0.34)], 4), sc, 0.026); head(b, x, y, r * 0.98, i * 2 + q, tilt=(-10, 9, -4, 14)[(i + q) % 4], flat=True)
        for m in (1, -1):
            px, py = x + m * 0.40, y - 0.16 + 0.28 * ((i + (m > 0)) % 2); b.fill(smooth([(px - 0.10, py - 0.11), (px + 0.10, py - 0.11), (px + 0.11, py + 0.06), (px - 0.11, py + 0.06)], 4), c, 0.02); [b.limb([(px + u, py + 0.03), (px + u * 1.5, py + 0.19)], [0.055, 0.05], c, 0.016) for u in (-0.085, -0.03, 0.03, 0.085)]; b.disc(px, py - 0.02, 0.055, "#fff0d8", 0)


@pic("moon")
def _moon(b, w, h):
    """The moon has headphones on and does not want to be disturbed."""
    x, y, r = w / 2, h / 2 - 0.06, 0.70; b.disc(x, y, r, "#fff2c4", 0.03, shade=("#e8c890", -50, 0.42, 0.055)); [b.disc(x + u * r, y + v * r, q * r, "#ecd59a", 0.012, ry=q * r * 0.85) for u, v, q in ((-0.58, 0.40, 0.14), (0.52, 0.52, 0.10), (0.60, -0.42, 0.16), (-0.30, -0.70, 0.10), (0.05, 0.72, 0.09), (-0.70, -0.20, 0.07))]
    [b.stroke(oval(x + m * 0.27, y + 0.10, 0.15, 0.09, 0, 14, 185, 355), 0.036, BLACK, 0.1) for m in (1, -1)]; b.stroke(oval(x, y - 0.12, 0.26, 0.18, 0, 16, 205, 335), 0.036, BLACK, 0.1); [b.disc(x + m * 0.42, y - 0.12, 0.08, "#ffb48a", 0) for m in (1, -1)]
    b.stroke(oval(x, y, r * 1.07, None, 0, 40, 8, 172), 0.10, BLACK, 0.05); b.stroke(oval(x, y, r * 1.07, None, 0, 40, 8, 172), 0.05, "#ff5fa8", 0.05); [b.fill(smooth([(x + m * r * 0.92, y - 0.20), (x + m * r * 1.18, y - 0.18), (x + m * r * 1.20, y + 0.20), (x + m * r * 0.92, y + 0.22)], 4), "#ff5fa8", 0.03) for m in (1, -1)]


@pic("tomb")
def _tomb(b, w, h, q):
    """What is chiseled into a stone: no names, only what they liked."""
    b.fill(R(-1, -1, w + 1, h + 1), "#b8b4d0", 0); b.dots(lambda x, y: np.clip(0.75 - y, 0, 0.55), "#8a84ac", 0.045); b.stroke([(0.08, 0.06), (0.08, 0.94)], 0.012, "#dcd8ee", 0.2); D = "#3a3058"; x, y = 0.5, 0.56
    if q == 0:                                                               # a skull with headphones
        b.fill(smooth([(x - 0.22, y + 0.02), (x - 0.18, y + 0.22), (x, y + 0.28), (x + 0.18, y + 0.22), (x + 0.22, y + 0.02), (x + 0.12, y - 0.10), (x + 0.10, y - 0.22), (x - 0.10, y - 0.22), (x - 0.12, y - 0.10)], 5), "#efeaf8", 0.022); [b.disc(x + m * 0.09, y + 0.04, 0.055, D, 0) for m in (1, -1)]; [b.stroke([(x + u, y - 0.21), (x + u, y - 0.13)], 0.012, D, 0) for u in (-0.05, 0, 0.05)]; b.stroke(oval(x, y + 0.03, 0.26, 0.28, 0, 24, 0, 180), 0.03, D, 0.1); [b.disc(x + m * 0.25, y + 0.02, 0.06, "#ff8a2a", 0.018, ry=0.09) for m in (1, -1)]
    elif q == 1:                                                             # a hand that knows how to rock: thumb up
        b.fill(smooth([(x - 0.14, y - 0.22), (x + 0.18, y - 0.22), (x + 0.20, y + 0.06), (x - 0.12, y + 0.06)], 4), "#efeaf8", 0.022); b.fill(smooth([(x - 0.12, y - 0.02), (x - 0.10, y + 0.28), (x + 0.02, y + 0.30), (x + 0.04, y + 0.04)], 5), "#efeaf8", 0.022); [b.stroke([(x + 0.02, y + v), (x + 0.19, y + v)], 0.014, D, 0.1) for v in (0.0, -0.08, -0.15)]
    elif q == 2:                                                             # asleep
        [b.stroke(oval(x + m * 0.14, y + 0.06, 0.08, 0.05, 0, 12, 185, 355), 0.026, D, 0.1) for m in (1, -1)]; b.stroke(oval(x, y - 0.08, 0.10, 0.06, 0, 12, 200, 340), 0.026, D, 0.1); [b.disc(x + 0.20 + i * 0.07, y + 0.16 + i * 0.09, 0.022 + 0.014 * i, "#efeaf8", 0.012) for i in range(3)]
    elif q == 3:
        heart(b, x, y, 0.22, "#d85a8a", 0.022); b.stroke([(x + 0.02, y + 0.16), (x - 0.05, y + 0.06), (x + 0.05, y - 0.02), (x - 0.02, y - 0.18)], 0.022, D, 0.1)
    elif q == 4:                                                             # a note
        b.disc(x - 0.11, y - 0.14, 0.085, D, 0, ry=0.065, turn=20); b.disc(x + 0.15, y - 0.10, 0.085, D, 0, ry=0.065, turn=20); b.stroke([(x - 0.035, y - 0.13), (x - 0.035, y + 0.22)], 0.030, D, 0); b.stroke([(x + 0.225, y - 0.09), (x + 0.225, y + 0.26)], 0.030, D, 0); b.fill([(x - 0.05, y + 0.14), (x + 0.24, y + 0.18), (x + 0.24, y + 0.28), (x - 0.05, y + 0.24)], D, 0)
    elif q == 5:                                                             # a cat
        b.fill(smooth([(x - 0.18, y - 0.16), (x + 0.18, y - 0.16), (x + 0.22, y + 0.06), (x + 0.12, y + 0.14), (x - 0.12, y + 0.14), (x - 0.22, y + 0.06)], 5), "#efeaf8", 0.022); [b.fill([(x + m * 0.19, y + 0.05), (x + m * 0.20, y + 0.28), (x + m * 0.05, y + 0.14)], "#efeaf8", 0.022) for m in (1, -1)]; [b.disc(x + m * 0.08, y + 0.01, 0.035, D, 0, ry=0.05) for m in (1, -1)]; b.disc(x, y - 0.06, 0.02, "#ff7ab0", 0); [b.stroke([(x + m * 0.07, y - 0.06), (x + m * 0.27, y - 0.03 - 0.05 * j)], 0.012, D, 0.1) for m in (1, -1) for j in (0, 1)]
    elif q == 6:                                                             # a cake: every year
        b.fill([(x - 0.22, y - 0.18), (x + 0.22, y - 0.18), (x + 0.22, y + 0.02), (x - 0.22, y + 0.02)], "#efeaf8", 0.022); b.stroke(smooth([(x - 0.22, y - 0.02), (x - 0.12, y - 0.10), (x, y - 0.03), (x + 0.12, y - 0.10), (x + 0.22, y - 0.02)], 5, False), 0.026, "#ff8a2a", 0.1); [(b.stroke([(x + u, y + 0.02), (x + u, y + 0.14)], 0.026, D, 0), b.disc(x + u, y + 0.18, 0.024, "#ffc04a", 0.010, ry=0.04)) for u in (-0.13, 0, 0.13)]
    else:                                                                    # a guitar pick
        b.fill(smooth([(x - 0.20, y + 0.16), (x, y + 0.20), (x + 0.20, y + 0.16), (x + 0.12, y - 0.10), (x, y - 0.24), (x - 0.12, y - 0.10)], 6), "#ffc04a", 0.024); heart(b, x, y + 0.02, 0.09, "#d85a8a", 0.014)
    [b.stroke([(0.2 + 0.1 * i, 0.16 - 0.05 * (i % 2)), (0.27 + 0.1 * i, 0.16 - 0.05 * (i % 2))], 0.016, "#6a6490", 0.3) for i in range(6)]


def shopback(b, w, h, wall, floor, light="#fff0b0"):
    b.fill(R(-1, -1, w + 1, h + 1), wall, 0); b.dots(lambda x, y: np.clip(0.9 - np.hypot(x - w / 2, (y - h) * 0.9) / 1.5, 0, 0.9) * 0.8, light, 0.05); b.fill(R(-1, -1, w + 1, 0.34), floor, 0.02); [b.stroke([(x, 0.34), (x + (x - w / 2) * 0.35, -0.1)], 0.012, BLACK, 0.1) for x in np.arange(0.1, w, 0.3)]
    b.stroke([(w / 2, h), (w / 2, h - 0.14)], 0.02, BLACK, 0); b.fill([(w / 2 - 0.20, h - 0.28), (w / 2 + 0.20, h - 0.28), (w / 2 + 0.07, h - 0.13), (w / 2 - 0.07, h - 0.13)], "#3a2f5a", 0.02); b.disc(w / 2, h - 0.29, 0.07, "#ffffff", 0)


@pic("shop")
def _shop(b, w, h, q):
    """Shop windows of the main street and what they sell to the dead."""
    if q == 0:                                                               # beds for the long sleep
        shopback(b, w, h, "#ff9a3a", "#a03a5a")
        for i, (c, y) in enumerate((("#7a3ab0", 0.24), ("#2a9a8a", 0.18), ("#e0407a", 0.24))):
            x = 0.42 + i * 0.58; o = [(x - 0.12, y), (x + 0.12, y), (x + 0.23, y + 0.92), (x + 0.12, y + 1.22), (x - 0.12, y + 1.22), (x - 0.23, y + 0.92)]; b.fill(o, c, 0.035); m = np.mean(o, 0); b.fill([tuple(m + (np.array(p) - m) * 0.74) for p in o], "#ffe9c8", 0.018); head(b, x, y + 0.86, 0.13, i * 3 + 1, ear=False) if i != 1 else b.disc(x, y + 0.86, 0.13, "#fff6e2", 0.02, ry=0.08); heart(b, x, y + 0.36, 0.06, ORANGE, 0.012)
    elif q == 1:                                                             # hats
        shopback(b, w, h, "#3ab0a0", "#5a3a8a")
        for i, (x, y) in enumerate(((0.36, 0.72), (1.0, 0.98), (1.64, 0.72), (0.66, 0.42), (1.34, 0.42))):
            b.stroke([(x, y - 0.12), (x, 0.18)], 0.045, BLACK, 0); b.disc(x, y, 0.15, "#fff6e2", 0.025, ry=0.17); [b.disc(x + m * 0.055, y - 0.01, 0.038, BLACK, 0) for m in (1, -1)]; [b.stroke([(x + u, y - 0.14), (x + u, y - 0.09)], 0.010, BLACK, 0) for u in (-0.03, 0, 0.03)]; c = SHIRTS[i]
            b.disc(x, y + 0.12, 0.24, c, 0.022, ry=0.06); b.fill([(x - 0.13, y + 0.13), (x - 0.12, y + 0.36), (x + 0.12, y + 0.36), (x + 0.13, y + 0.13)] if i % 2 else smooth([(x - 0.14, y + 0.13), (x - 0.10, y + 0.31), (x, y + 0.26), (x + 0.10, y + 0.31), (x + 0.14, y + 0.13)], 5), c, 0.022)
    elif q == 2:                                                             # the bakery bites back
        shopback(b, w, h, "#ffb84a", "#c05a3a")
        for j, y in enumerate((0.32, 0.92)):
            b.fill(R(0.08, y - 0.06, w - 0.08, y), "#8a4a3a", 0.02)
            for i in range(3):
                x = 0.38 + i * 0.62
                if (i + j) % 3 == 0:
                    b.fill(R(x - 0.20, y, x + 0.20, y + 0.24), "#ff7ab0", 0.022); b.stroke(smooth([(x - 0.20, y + 0.18), (x - 0.1, y + 0.10), (x, y + 0.18), (x + 0.1, y + 0.10), (x + 0.20, y + 0.18)], 5, False), 0.03, "#fff6e2", 0.1); [b.stroke([(x + u, y + 0.24), (x + u, y + 0.36)], 0.03, "#fff6e2", 0) for u in (-0.1, 0.1)]; [b.disc(x + u, y + 0.39, 0.02, ORANGE, 0.008, ry=0.035) for u in (-0.1, 0.1)]
                elif (i + j) % 3 == 1:
                    b.fill(smooth([(x - 0.25, y), (x + 0.25, y), (x + 0.24, y + 0.22), (x, y + 0.32), (x - 0.24, y + 0.22)], 5), "#d8803a", 0.022); b.fill([(x - 0.18, y + 0.15), (x + 0.18, y + 0.15), (x + 0.14, y + 0.05), (x - 0.14, y + 0.05)], BLACK, 0); [b.fill([(x + u, y + 0.15), (x + u + 0.06, y + 0.15), (x + u + 0.03, y + 0.09)], "#fff6e2", 0) for u in np.arange(-0.17, 0.12, 0.07)]; [b.disc(x + m * 0.08, y + 0.22, 0.03, "#fff6e2", 0.012) for m in (1, -1)]
                else:
                    [(b.stroke([(x - 0.18, y + 0.06 + v), (x + 0.18, y + 0.06 + v)], 0.07, BLACK, 0), b.stroke([(x - 0.18, y + 0.06 + v), (x + 0.18, y + 0.06 + v)], 0.045, "#fff6e2", 0), [b.disc(x + m * 0.19, y + 0.06 + v + e, 0.035, "#fff6e2", 0.012) for m in (1, -1) for e in (0.025, -0.025)]) for v in (0, 0.13)]
    elif q == 3:                                                             # records
        shopback(b, w, h, "#8a5ad8", "#2a2a6a", "#ffd0f0"); [(b.disc(x, y, 0.21, "#1c1838", 0.02), [b.stroke(oval(x, y, r, None, 0, 24, a, a + 90), 0.008, "#6a62a0", 0) for r, a in ((0.17, 20), (0.14, 200), (0.11, 100))], b.disc(x, y, 0.075, SHIRTS[i % 6], 0.012), b.disc(x, y, 0.014, BLACK, 0)) for i, (x, y) in enumerate(((0.32, 1.22), (0.82, 1.34), (1.66, 1.20), (0.30, 0.70), (1.70, 0.68)))]
        b.fill(R(0.74, 0.20, 1.26, 0.42), "#b8743c", 0.024); b.stroke([(1.0, 0.42), (0.98, 0.62)], 0.04, BLACK, 0); b.fill(smooth([(0.96, 0.60), (0.72, 1.04), (1.0, 1.16), (1.30, 1.02), (1.04, 0.60)], 5), "#ffc04a", 0.028); b.disc(1.01, 1.02, 0.26, "#a05a1a", 0.022, ry=0.11)
    elif q == 4:                                                             # flowers that saw better days
        shopback(b, w, h, "#7ad08a", "#3a6a5a")
        for i in range(5):
            x = 0.34 + i * 0.35; y = 0.24 + 0.06 * (i % 2); b.fill([(x - 0.12, y + 0.24), (x + 0.12, y + 0.24), (x + 0.08, y), (x - 0.08, y)], ORANGE, 0.022); d = (-1, 1)[i % 2]; b.stroke([(x, y + 0.24), (x + 0.02 * d, y + 0.62), (x + 0.10 * d, y + 0.80), (x + 0.20 * d, y + 0.74)], 0.032, "#2a6a3a", 0.1); c = SHIRTS[(i * 2) % 6]; X, Y = x + 0.21 * d, y + 0.68; [b.disc(X + 0.075 * math.cos(a), Y + 0.075 * math.sin(a), 0.055, c, 0.014) for a in np.arange(6) * math.pi / 3]; b.disc(X, Y, 0.052, "#ffe08a", 0.012); [b.disc(X + m * 0.018, Y + 0.01, 0.008, BLACK, 0) for m in (1, -1)]
    elif q == 5:                                                             # dolls
        shopback(b, w, h, "#f07ab0", "#7a2a6a")
        for i in range(4):
            x = 0.30 + i * 0.47; y = 0.26 + 0.42 * (i % 2); c = SHIRTS[(i * 2 + 1) % 6]; b.fill(R(x - 0.20, y - 0.05, x + 0.20, y), "#6a2a5a", 0.016); b.fill([(x - 0.17, y), (x + 0.17, y), (x + 0.07, y + 0.34), (x - 0.07, y + 0.34)], c, 0.022); [b.limb([(x + m * 0.07, y + 0.30), (x + m * 0.20, y + 0.20)], [0.05, 0.045], "#ffe0c8", 0.014) for m in (1, -1)]; b.disc(x, y + 0.47, 0.15, "#ffe0c8", 0.022); [b.disc(x + m * 0.06, y + 0.48, 0.042, BLACK, 0) for m in (1, -1)]; [b.stroke([(x + m * 0.06 - 0.02, y + 0.46), (x + m * 0.06 + 0.02, y + 0.50)], 0.010, "#ffffff", 0) for m in (1, -1)]; b.stroke([(x - 0.06, y + 0.385), (x + 0.06, y + 0.385)], 0.012, BLACK, 0); [b.stroke([(x + u, y + 0.365), (x + u, y + 0.405)], 0.010, BLACK, 0) for u in (-0.04, 0, 0.04)]; [b.fill(smooth([(x + m * 0.10, y + 0.60), (x + m * 0.24, y + 0.66), (x + m * 0.22, y + 0.50)], 4), HAIR[i], 0.018) for m in (1, -1)]
    elif q == 6:                                                             # skates and socks
        shopback(b, w, h, "#4a9ae0", "#3a3a8a")
        for i, (x, y) in enumerate(((0.45, 0.26), (1.45, 0.26), (0.95, 0.92))):
            c = ("#ff6a3a", "#ffc04a", "#e0407a")[i]; b.fill(smooth([(x - 0.24, y + 0.14), (x + 0.30, y + 0.14), (x + 0.30, y + 0.26), (x + 0.06, y + 0.34), (x + 0.03, y + 0.58), (x - 0.22, y + 0.58)], 4), c, 0.026); [b.stroke([(x - 0.02, y + v), (x + 0.08, y + v - 0.02)], 0.016, "#ffffff", 0) for v in (0.32, 0.40, 0.48)]; [b.stroke([(x + u, y + 0.14), (x + u, y + 0.06)], 0.026, BLACK, 0) for u in (-0.15, 0.18)]; b.stroke([(x - 0.26, y + 0.05), (x + 0.32, y + 0.05), (x + 0.36, y + 0.09)], 0.028, "#e8f4ff", 0.05)
        b.stroke([(0.1, 1.62), (1.0, 1.52), (1.9, 1.62)], 0.014, BLACK, 0.1); [b.fill(smooth([(x - 0.05, 1.56), (x + 0.05, 1.56), (x + 0.05, 1.34), (x + 0.13, 1.28), (x + 0.02, 1.24), (x - 0.05, 1.32)], 4), SHIRTS[i], 0.016) for i, x in enumerate((0.3, 0.6, 1.4, 1.7))]
    else:                                                                    # the diner
        shopback(b, w, h, "#ff7a4a", "#8a2a4a"); b.fill(R(0.0, 0.0, w, 0.62), "#e8f0e0", 0.03); b.fill(R(0.0, 0.56, w, 0.68), "#e0407a", 0.026); [fan_(b, x, 0.02 - 0.55, 1.75, i * 2 + 5, up=2) for i, x in enumerate((0.42, 1.0, 1.58))]; b.fill(R(0.0, 0.0, w, 0.50), "#d8e8e0", 0.03); [b.fill(R(x, 0.06, x + 0.02, 0.44), "#8aa8a8", 0) for x in np.arange(0.12, w, 0.24)]; [b.fill([(x - 0.07, 0.50), (x + 0.07, 0.50), (x + 0.09, 0.66), (x - 0.09, 0.66)], "#ffffff", 0.016) for x in (0.70, 1.30)]
    frame(b, w, h, 0.05, "#2a1a3a"); b.stroke([(w * 0.12, h * 0.86), (w * 0.30, h * 0.95)], 0.03, "#ffffff", 0.1); b.stroke([(w * 0.10, h * 0.72), (w * 0.40, h * 0.90)], 0.016, "#ffffff", 0.1)


@pic("win")
def _win(b, w, h, q):
    """A lit window of an old house, seen from the street."""
    c = ("#ffc25a", "#ff9a4a", "#ffd88a", "#ff7a8a", "#ffb84a", "#9ae8c8", "#ffe09a", "#ffa85a")[q]; b.fill(R(-1, -1, 2, 2), c, 0); b.dots(lambda x, y: np.clip(1 - np.hypot(x - 0.5, y - 0.75) / 0.7, 0, 0.8), "#fff6d0", 0.045); D = "#3a1f4a"
    if q in (0, 4):
        [b.fill(smooth([(m0, 1.0), (m0 + s_ * 0.34, 1.0), (m0 + s_ * 0.20, 0.5), (m0 + s_ * 0.10, 0.0), (m0, 0.0)], 4), ("#d8405a", "#7a4ab0")[q // 4], 0.02) for m0, s_ in ((0.04, 1), (0.96, -1))]
    if q == 1:
        head(b, 0.5, 0.34, 0.22, 3); b.fill(R(-1, -1, 2, 0.10), D, 0)
    elif q == 2:
        b.fill([(0.30, 0.0), (0.70, 0.0), (0.62, 0.26), (0.38, 0.26)], D, 0); b.disc(0.5, 0.36, 0.13, D, 0); [b.fill([(0.5 + m * 0.13, 0.36), (0.5 + m * 0.13, 0.56), (0.5 + m * 0.02, 0.46)], D, 0) for m in (1, -1)]; b.stroke([(0.70, 0.04), (0.84, 0.10), (0.80, 0.26)], 0.05, D, 0)
    elif q == 3:
        b.stroke([(0.5, 1), (0.5, 0.80)], 0.02, D, 0); b.fill([(0.32, 0.62), (0.68, 0.62), (0.58, 0.82), (0.42, 0.82)], D, 0)
    elif q == 5:
        [b.fill([(x - 0.07, 0.0), (x + 0.07, 0.0), (x + 0.05, 0.22 + 0.1 * (i % 2)), (x - 0.05, 0.22 + 0.1 * (i % 2))], D, 0) for i, x in enumerate((0.25, 0.45, 0.65, 0.80))]
    elif q == 6:
        fan_(b, 0.42, -0.28, 1.08, 8, up=1)
    elif q == 7:
        [b.fill(R(0.0, y, 1.0, y + 0.035), "#c0603a", 0) for y in np.arange(0.36, 1.0, 0.085)]
    b.fill(R(0.47, 0, 0.53, 1), D, 0); b.fill(R(0, 0.55, 1, 0.61), D, 0); frame(b, w, h, 0.055, D)


@pic("poster")
def _poster(b, w, h, q):
    """The tour, as the dead see it."""
    c, d = (("#ff8a2a", "#ffd86a"), ("#6a3a9a", "#c08aff"), ("#1f8a80", "#8af0d0"), ("#d8305a", "#ff9ab0"))[q]; b.fill(R(-1, -1, 3, 3), c, 0); b.rays(w / 2, h * 0.56, 12, 0.0, 9.0, d, q, 0.5)
    if q == 0:                                                               # the worm with his crown
        t = np.linspace(0, 1, 30); P = [(0.5 + 0.30 * math.sin(7 * u) * (1 - 0.4 * u), 0.14 + 1.20 * u) for u in t]; b.stroke(P, [0.30, 0.26, 0.24], BLACK, 0.05); b.stroke(P, [0.25, 0.21, 0.19], "#ff7ab8", 0.05); [b.stroke([np.array(P[i]) + [-0.09, 0.02], np.array(P[i]) + [0.09, 0.0]], 0.014, "#a03a7a", 0.1) for i in range(2, 26, 3)]; x, y = P[-1]; b.disc(x, y + 0.06, 0.19, "#ff7ab8", 0.03); [b.disc(x + m * 0.07, y + 0.10, 0.045, "#ffffff", 0.014) for m in (1, -1)]; [b.disc(x + m * 0.07, y + 0.10, 0.018, BLACK, 0) for m in (1, -1)]; smile(b, x, y + 0.03, 0.08, 0.02); b.stroke(oval(x, y + 0.08, 0.23, None, 0, 24, 0, 180), 0.04, "#2a1a4a", 0.05); [b.disc(x + m * 0.22, y + 0.06, 0.06, "#ffd21e", 0.018, ry=0.09) for m in (1, -1)]
    elif q == 1:
        [fan_(b, 0.5 + (i - 1) * 0.30, 0.10 + 0.06 * (i % 2), 1.20, i * 4 + 1, up=0) for i in range(3)]; b.fill(R(-1, -1, 3, 0.12), "#2a1a4a", 0)
    elif q == 2:                                                             # a guitar in a grave
        b.fill(smooth([(0.12, 0.10), (0.88, 0.10), (0.84, 0.30), (0.5, 0.38), (0.16, 0.30)], 5), "#3a6a3a", 0.024); b.stroke([(0.5, 0.30), (0.5, 1.30)], 0.11, BLACK, 0); b.stroke([(0.5, 0.30), (0.5, 1.30)], 0.075, "#8a4a2a", 0); b.fill(smooth([(0.40, 1.26), (0.60, 1.26), (0.66, 1.52), (0.34, 1.52)], 4), "#ffd21e", 0.024); [b.disc(0.5 + m * 0.17, 1.33 + 0.07 * j, 0.024, "#ffffff", 0.010) for m in (1, -1) for j in range(3)]; b.fill(smooth([(0.24, 0.30), (0.76, 0.30), (0.72, 0.62), (0.5, 0.56), (0.28, 0.62)], 5), "#ff5fa8", 0.026)
    else:
        b.fill(smooth([(0.24, 0.16), (0.76, 0.16), (0.80, 0.60), (0.66, 0.80), (0.34, 0.80), (0.20, 0.60)], 5), "#efeaf8", 0.026); [b.limb([(x, 0.70), (x + 0.03 * (i - 1.5), 1.32 - 0.10 * abs(i - 1.2))], [0.12, 0.10], "#efeaf8", 0.022) for i, x in enumerate((0.30, 0.44, 0.57, 0.70)) if i in (0, 3)]; [b.limb([(x, 0.70), (x, 0.90), (x + 0.02, 0.74)], [0.12, 0.12, 0.10], "#efeaf8", 0.022) for x in (0.44, 0.57)]; b.limb([(0.76, 0.40), (0.60, 0.56), (0.42, 0.60)], [0.12, 0.12, 0.10], "#efeaf8", 0.022)
    frame(b, w, h, 0.04, "#fff6e2"); frame(b, w, h, 0.018)


@pic("coffin")
def _coffin(b, w, h):
    b.fill(R(-1, -1, 3, 3), "#a0522d", 0); [b.stroke([(x, -0.1), (x + 0.02, h * 0.5), (x, h + 0.1)], 0.014, "#5a2a2a", 0.2) for x in (0.22, 0.42, 0.62, 0.82)]; b.dots(lambda x, y: np.clip(0.5 - y * 0.4, 0, 0.5), "#6a3228", 0.045); b.fill(R(0.32, h * 0.56, 0.68, h * 0.74), "#ffc04a", 0.022); smile(b, 0.5, h * 0.66, 0.08, 0.022); [b.disc(0.5 + m * 0.06, h * 0.68, 0.018, BLACK, 0) for m in (1, -1)]; [b.disc(x, y, 0.030, "#ffc04a", 0.012) for x in (0.12, 0.88) for y in (0.14, h * 0.5, h - 0.14)]


@pic("door7")
def _door7(b, w, h, q):
    c = ("#7a3a8a", "#2a7a78", "#c0503a")[q]; b.fill(R(-1, -1, 3, 3), c, 0); D = tuple(np.array(rgb_(c)) * 0.62); [b.fill(R(x, y, x + 0.32, y + z), D, 0.018) for x in (0.12, 0.56) for y, z in ((0.14, 0.62), (0.90, 0.40))]; b.fill(R(0.14, 1.42, 0.86, 1.86), "#ffc25a" if q != 1 else "#1f3a5a", 0.02); [b.stroke([(0.5, 1.42), (0.5 + 0.36 * math.cos(a), 1.42 + 0.44 * math.sin(a))], 0.02, BLACK, 0) for a in (0.5, 1.05, 1.57, 2.1, 2.64)]; b.disc(0.86, 0.84, 0.045, "#ffd21e", 0.016); b.disc(0.5, 1.24, 0.05, "#d8b04a", 0.014); b.stroke(oval(0.5, 1.17, 0.06, None, 0, 14), 0.02, "#d8b04a", 0); frame(b, w, h, 0.035)


@pic("lift")
def _lift(b, w, h):
    b.fill(R(-1, -1, 3, 3), "#d8a040", 0); b.dots(lambda x, y: np.clip(0.6 - y * 0.4, 0, 0.5), "#8a5a2a", 0.045); [b.fill(smooth([(0.5 + m * 0.06, 0.12), (0.5 + m * 0.40, 0.12), (0.5 + m * 0.40, 1.78), (0.5 + m * 0.06, 1.78)], 1), "#f0c060", 0.02) for m in (1, -1)]; [b.stroke([(0.5 + m * 0.23, 0.2 + 0.2 * i), (0.5 + m * 0.23 + 0.12, 0.3 + 0.2 * i), (0.5 + m * 0.23, 0.4 + 0.2 * i), (0.5 + m * 0.23 - 0.12, 0.3 + 0.2 * i), (0.5 + m * 0.23, 0.2 + 0.2 * i)], 0.018, "#8a4a2a", 0) for m in (1, -1) for i in range(7)]; b.stroke([(0.5, 0), (0.5, 2)], 0.03, BLACK, 0); frame(b, w, h, 0.035)


@pic("bus")
def _bus(b, w, h):
    """The side of the van: a worm hunt, painted by somebody who was in a hurry."""
    b.fill(R(-1, -1, 9, 9), "#2ab0a0", 0); b.fill(R(-1, -1, 9, 0.52), "#ff6a3a", 0.02); b.fill(smooth([(-0.2, 0.52), (0.6, 0.94), (1.1, 0.62), (1.8, 1.14), (2.3, 0.70), (3.0, 1.06), (3.4, 0.66), (4.2, 0.80), (4.2, 0.4), (-0.2, 0.4)], 5), "#ffc04a", 0.026); b.fill(smooth([(-0.2, 0.48), (0.6, 0.74), (1.1, 0.52), (1.8, 0.86), (2.3, 0.54), (3.0, 0.80), (3.4, 0.52), (4.2, 0.60), (4.2, 0.3), (-0.2, 0.3)], 5), "#ff6a3a", 0)
    b.disc(3.2, 1.36, 0.34, "#fff2c4", 0.026); [b.stroke(oval(3.2 + m * 0.12, 1.40, 0.06, 0.04, 0, 10, 185, 355), 0.02, BLACK, 0) for m in (1, -1)]; b.fill(smooth([(0.40, 1.02), (0.92, 0.96), (1.30, 1.10), (1.24, 1.36), (0.92, 1.30), (0.44, 1.46), (0.28, 1.24)], 5), "#ff5fa8", 0.03); b.stroke([(1.24, 1.22), (2.26, 1.40)], 0.10, BLACK, 0); b.stroke([(1.24, 1.22), (2.26, 1.40)], 0.065, "#8a4a2a", 0); b.fill([(2.22, 1.32), (2.50, 1.34), (2.52, 1.52), (2.20, 1.48)], "#ffd21e", 0.022); [b.stroke([(0.62, 1.16 + v), (2.24, 1.38 + v)], 0.008, "#ffffff", 0) for v in (0.03, 0, -0.03)]; [b.stroke([(x, 1.68), (x + 0.3, 1.70)], 0.024, "#ffffff", 0.1) for x in (0.4, 1.5, 2.4)]


@pic("bottles")
def _bottles(b, w, h):
    """A salon shelf: tinctures, wigs, a jar that looks back."""
    b.fill(R(-1, -1, 3, 3), "#5ac8b0", 0); r = np.random.default_rng(5)
    for j in range(3):
        y = 0.10 + 0.64 * j; b.fill(R(-1, y - 0.07, 3, y), "#fff0f6", 0.02); x = 0.10
        while x < w - 0.2:
            k = int(r.integers(0, 5)); c = SHIRTS[int(r.integers(0, 6))]
            if k == 4 and x < w - 0.45:
                b.disc(x + 0.17, y + 0.20, 0.13, "#ffe0c8", 0.018, ry=0.18); b.fill(smooth([(x - 0.02, y + 0.06), (x, y + 0.38), (x + 0.17, y + 0.52), (x + 0.34, y + 0.38), (x + 0.36, y + 0.06), (x + 0.27, y + 0.10), (x + 0.26, y + 0.30), (x + 0.08, y + 0.30), (x + 0.07, y + 0.10)], 4), c, 0.02); x += 0.42; continue
            hh = float(r.uniform(0.24, 0.44)); ww = float(r.uniform(0.09, 0.14)); b.fill(R(x, y, x + ww, y + hh), c, 0.018); b.fill(R(x + ww * 0.25, y + hh, x + ww * 0.75, y + hh + 0.08), "#fff6e2", 0.014); b.fill(R(x + 0.02, y + hh * 0.3, x + ww - 0.02, y + hh * 0.6), "#fff6e2", 0.008); k == 0 and b.disc(x + ww / 2, y + hh * 0.45, 0.026, BLACK, 0); x += ww + 0.05
    frame(b, w, h, 0.03)


@pic("hairdo")
def _hairdo(b, w, h):
    """Styles on offer."""
    b.fill(R(-1, -1, 3, 3), "#ffe0ee", 0)
    for i in range(4):
        x, y = 0.5 + (i % 2), 0.42 + (i // 2); b.fill(R(i % 2 + 0.05, i // 2 + 0.05, i % 2 + 0.95, i // 2 + 0.95), SHIRTS[(i * 2 + 1) % 6], 0.018); c = HAIR[(i * 2) % 6]
        b.fill(smooth([(x - 0.30, y - 0.20), (x - 0.34, y + 0.22), (x - 0.10, y + 0.46), (x + 0.10, y + 0.46), (x + 0.34, y + 0.22), (x + 0.30, y - 0.20)], 5) if i == 0 else smooth([(x - 0.20, y + 0.02), (x - 0.24, y + 0.30), (x - 0.14, y + 0.52), (x + 0.14, y + 0.52), (x + 0.24, y + 0.30), (x + 0.20, y + 0.02)], 5) if i == 2 else [(x + 0.40 * math.cos(a) * (1 if j % 2 else 0.6), y + 0.08 + 0.40 * math.sin(a) * (1 if j % 2 else 0.6)) for j, a in enumerate(np.linspace(-0.6, 3.74, 17 if i == 1 else 9))], c, 0.022); b.disc(x, y, 0.19, SKINS[i], 0.022, ry=0.23); [b.disc(x + m * 0.07, y + 0.03, 0.035, "#ffffff", 0.012) for m in (1, -1)]; [b.disc(x + m * 0.07, y + 0.03, 0.012, BLACK, 0) for m in (1, -1)]; b.stroke([(x - 0.07, y - 0.10), (x + 0.07, y - 0.09)], 0.022, "#c03a6a", 0.1)


@pic("banner")
def _banner(b, w, h):
    """The tour banner: one long worm."""
    b.fill(R(-1, -1, 9, 9), "#3a1f6a", 0); b.dots(lambda x, y: np.clip(0.8 - y, 0, 0.7), "#6a3aa0", 0.05); P = [(0.2 + 3.3 * u, 0.46 + 0.22 * math.sin(11 * u)) for u in np.linspace(0, 1, 50)]; b.stroke(P, 0.34, BLACK, 0.05); b.stroke(P, 0.28, "#ff7ab8", 0.05); [b.stroke([np.array(P[i]) + [0.0, 0.12], np.array(P[i]) - [0.0, 0.12]], 0.018, "#a03a7a", 0.1) for i in range(2, 46, 3)]; x, y = P[-1]; b.disc(x, y + 0.04, 0.22, "#ff7ab8", 0.03); [b.disc(x + m * 0.08, y + 0.09, 0.055, "#ffffff", 0.016) for m in (1, -1)]; [b.disc(x + m * 0.08 + 0.01, y + 0.09, 0.022, BLACK, 0) for m in (1, -1)]; smile(b, x, y + 0.0, 0.10, 0.024); b.stroke(oval(x, y + 0.07, 0.26, None, 0, 24, 0, 180), 0.045, "#ffd21e", 0.05); [b.disc(x + m * 0.25, y + 0.03, 0.06, "#ffd21e", 0.018, ry=0.10) for m in (1, -1)]; frame(b, w, h, 0.03, "#ffd21e")


@pic("ticketwall")
def _ticketwall(b, w, h):
    b.fill(R(-1, -1, 9, 9), "#d8305a", 0); b.rays(w / 2, h / 2, 16, 0, 9, "#ff7a6a", 3, 0.5); b.fill(smooth([(0.35, 0.22), (1.65, 0.22), (1.65, 0.40), (1.56, 0.50), (1.65, 0.60), (1.65, 0.78), (0.35, 0.78), (0.35, 0.60), (0.44, 0.50), (0.35, 0.40)], 1), "#ffe9b8", 0.03); [b.stroke([(1.30, y), (1.30, y + 0.05)], 0.02, BLACK, 0) for y in np.arange(0.26, 0.76, 0.10)]; head(b, 0.82, 0.50, 0.17, 7, ear=False); heart(b, 1.48, 0.50, 0.08, HOT, 0.014); frame(b, w, h, 0.03)


@pic("worm")
def _worm(b, w, h):
    """Sprayed on a wall: he was here."""
    P = [(0.9 + 0.62 * math.cos(a) * (0.35 + a / 9), 0.92 + 0.62 * math.sin(a) * (0.35 + a / 9)) for a in np.linspace(0, 6.6, 50)]; b.stroke(P, [0.10, 0.22, 0.24], "#ff5fa8", 0.15); [b.stroke([np.array(P[i]) + 0.09 * np.array([math.cos(t), math.sin(t)]), np.array(P[i]) - 0.09 * np.array([math.cos(t), math.sin(t)])], 0.024, "#8a2a7a", 0.2) for i, t in ((i, 6.6 * i / 50) for i in range(6, 46, 5))]; x, y = P[-1]; b.disc(x, y, 0.19, "#ff5fa8", 0); [b.disc(x + m * 0.07, y + 0.05, 0.05, "#fff6e2", 0) for m in (1, -1)]; [b.disc(x + m * 0.07, y + 0.05, 0.02, BLACK, 0) for m in (1, -1)]; smile(b, x, y - 0.02, 0.09, 0.022)


@pic("handmark")
def _handmark(b, w, h):
    c = "#7dff3a"; b.disc(0.48, 0.34, 0.17, c, 0, ry=0.19); [b.stroke([(0.48 + u * 0.8, 0.42), (0.48 + u * 1.5, 0.82 - abs(u) * 0.5)], [0.10, 0.085], c, 0.15) for u in (-0.15, -0.05, 0.05, 0.15)]; b.stroke([(0.60, 0.28), (0.82, 0.42)], 0.09, c, 0.1)


@pic("cobweb")
def _cobweb(b, w, h):
    c = "#e8e0ff"; [b.stroke([(0.02, 0.98), (0.02 + 0.94 * math.cos(a), 0.98 + 0.94 * math.sin(a))], 0.016, c, 0.1) for a in (-0.06, -0.42, -0.80, -1.18, -1.51)]; A = (-0.06, -0.42, -0.80, -1.18, -1.51)
    for r in (0.24, 0.44, 0.64, 0.84):
        [b.stroke([(0.02 + r * math.cos(p), 0.98 + r * math.sin(p)), (0.02 + r * 0.88 * math.cos((p + q) / 2), 0.98 + r * 0.88 * math.sin((p + q) / 2)), (0.02 + r * math.cos(q), 0.98 + r * math.sin(q))], 0.013, c, 0.1) for p, q in zip(A[:-1], A[1:])]


@pic("rot")
def _rot(b, w, h):
    """Moss that runs down from an edge."""
    r = np.random.default_rng(4); b.fill(smooth([(-0.05, h), (w + 0.05, h)] + [(w - (i + 0.5) * w / 12, h - r.uniform(0.18, 0.75) * (1 if i % 2 else 0.4)) for i in range(12)], 4), "#6a9a4a", 0); [b.disc(r.uniform(0.1, w - 0.1), h - r.uniform(0.05, 0.25), r.uniform(0.02, 0.05), "#a8d06a", 0) for _ in range(14)]


@pic("crack7")
def _crack7(b, w, h):
    for a in (0.2, 1.3, 2.3, 3.5, 4.6, 5.5):
        d = np.array([math.cos(a), math.sin(a) * 0.55]); n = np.array([-d[1], d[0]]); b.stroke([np.array([w / 2, h / 2]) + d * q + n * e for q, e in ((0, 0), (0.25, 0.06), (0.45, -0.05), (0.75, 0.05))], [0.05, 0.026, 0.008], "#2a1f4a", 0.2)


@pic("puddle7")
def _puddle7(b, w, h):
    b.fill(smooth([(0.10, 0.44), (0.42, 0.80), (0.95, 0.72), (1.45, 0.90), (1.88, 0.55), (1.62, 0.22), (1.05, 0.28), (0.52, 0.10)], 6), "#2f5a90", 0); b.fill(smooth([(0.40, 0.46), (0.62, 0.62), (0.98, 0.56), (0.80, 0.42)], 5), "#ffe9a8", 0); b.stroke([(1.18, 0.66), (1.55, 0.70)], 0.05, "#8ac8e0", 0.2); b.stroke([(1.10, 0.40), (1.50, 0.42)], 0.03, "#8ac8e0", 0.2)


SURFACES = {"grass": (grass, 2.5, 1024), "cobble": (cobble, 2.5, 512), "panel": (panel, 1.25, 512), "damask": (damask, 1.25, 512), "carpet": (carpet, 1.25, 512), "coffer": (coffer, 2.5, 256), "ice": (ice, 5.0, 512), "checks": (checks, 1.25, 256), "plaster": (plaster, 5.0, 512), "sewer": (sewer, 2.5, 512),
            "flesh": (flesh, 5.0, 512), "pitch": (pitch, 5.0, 512), "shingle": (shingle, 2.5, 512), "boards": (pp.planks, 2.5, 512)}
SHINE = ()
PROPS = {**{"tomb:%d" % i: (i, 0, 1, 1) for i in range(8)}, **{"poster:%d" % i: (i, 1, 1, 2) for i in range(4)}, "coffin": (4, 1, 1, 2), "door7:0": (5, 1, 1, 2), "door7:1": (6, 1, 1, 2), "door7:2": (7, 1, 1, 2), "bus": (0, 3, 4, 2), "bottles": (4, 3, 2, 2), "hairdo": (6, 3, 2, 2),
         "banner": (0, 5, 4, 1), "ticketwall": (4, 5, 2, 1), "tourcase:0": (6, 5, 2, 1), "lift": (0, 6, 1, 2), "suitcase:0": (1, 6, 1, 1), "suitcase:1": (2, 6, 1, 1), "box:0": (1, 7, 1, 1), "box:1": (2, 7, 1, 1), "grille": (3, 6, 1, 1), "radio": (3, 7, 1, 1), "tourcase:1": (4, 6, 2, 1), "fan": (6, 6, 1, 1)}
SCREEN = {**{"shop:%d" % i: (i % 4 * 2, i // 4 * 2, 2, 2) for i in range(8)}, **{"win:%d" % i: (i, 4, 1, 1) for i in range(8)}, "rows": 5}
CUT = {"crowd:0": (0, 0, 8, 1), "crowd:1": (0, 1, 8, 1), "press:0": (0, 2, 3, 2), "press:1": (3, 2, 3, 2), "moon": (6, 2, 2, 2), "rows": 4}
DECALS = {"worm": (0, 0, 2, 2), "handmark": (2, 0, 1, 1), "cobweb": (3, 0, 1, 1), "crack7": (2, 1, 2, 1), "rot": (4, 0, 2, 1), "puddle7": (4, 1, 2, 1), "drips:0": (6, 0, 2, 2), "rows": 2}


def materials(k, surfaces):
    """surfaces: names from SURFACES or from pitkit_paint.SURFACES. Picture sheets: props (lit), screen (shine), cut (cut out, shine), decal (lit, cut out)."""
    me = sys.modules[__name__]; base = rev(ink, pp.st); all_ = dict(pp.SURFACES, **SURFACES); out = pp.out
    for n in surfaces:
        f, m, px = all_[n]; tg.GENERATORS["pit_" + n] = lambda size=px, seed=0, f=f, **_: out(f(size).array(0.0)); k.material(n, "pit_" + n, m, px, dict(rev=rev(f, Tile, quad) + base), **(dict(unshaded=True) if n in SHINE else {}))
    tg.GENERATORS["pit_skin"] = lambda size=1024, seed=0, **_: out(k.frames.skin.paint()); k.material("trim", "pit_skin", 1.0, 1024, dict(rev=base)); k.material("cloth", "pit_skin", 1.0, 1024, dict(rev=base), cull="off", transparency="cutout", alpha_cutoff=0.5)
    src = rev(ink, pics) + rev(pp) + rev(*[f for n, f in inspect.getmembers(me, inspect.isfunction) if f.__module__ == __name__ and n not in ("materials", *SURFACES)]); k.cells_ = {}; cut = dict(transparency="cutout", alpha_cutoff=0.5)
    for key, lay, px, kw in (("props", PROPS, 2048, {}), ("screen", SCREEN, 2048, dict(unshaded=True)), ("cut", CUT, 2048, dict(unshaded=True, cull="off", **cut)), ("decal", DECALS, 1024, cut)):
        if not lay:
            continue
        q = "pit7_" + key; f = pics.cutouts if key in ("decal", "cut") else pics.sheet; tg.GENERATORS[q] = lambda size=px, seed=0, f=f, lay=lay, **_: out(*f(lay, size)); k.material(key, q, 1.0, px, dict(rev=src, layout={a: list(c) if isinstance(c, tuple) else c for a, c in lay.items()}), **kw); c = pics.cells(lay, px)
        if key == "decal":
            k.decals = c
        else:
            k.cells_.update(c); k.sheet_of.update({n: key for n in c})
    if "decal" not in k.mat:
        k.material("decal", None)
    k.material("glow", None, unshaded=True, cull="off", transparency="cutout", alpha_cutoff=0.5); k.material("beam", None, unshaded=True, cull="off", transparency="blend"); k.material("dark", None, unshaded=True, tint=(0.05, 0.035, 0.07, 1)); k.unlit |= {"screen", "cut", "dark", *SHINE}


def _one(job):
    kind, key, w, h, px = job; return pics._draw(key, w, h, px, "#9a88c8") if kind != "surf" else SURFACES[key][0](px).array(0.0)


if __name__ == "__main__":                                                   # look at the sheets, small and quick, four at a time: build_floor7_paint.py <folder> [props screen cut decal surf] [name ...]
    from multiprocessing import Pool
    from PIL import Image
    to = sys.argv[1]; big = lambda a: Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)); want = sys.argv[2:]                                   # noqa: E731
    with Pool(4) as pool:
        for sheet_, lay, px in (("props", PROPS, 170), ("screen", SCREEN, 170), ("cut", CUT, 190), ("decal", DECALS, 170)):
            if sheet_ in want or not want:
                rows = lay.get("rows", 8); J = [(sheet_, k, v[2], v[3], px) for k, v in lay.items() if k != "rows"]; W = Image.new("RGB", (8 * px, rows * px)); [W.paste(big(a), (lay[j[1]][0] * px, lay[j[1]][1] * px)) for j, a in zip(J, pool.map(_one, J, 1))]; W.save("%s/%s.png" % (to, sheet_))
        if "surf" in want:
            J = [("surf", n, 0, 0, 300) for n in SURFACES]; W = Image.new("RGB", (5 * 306, 3 * 306)); [W.paste(big(a).resize((300, 300)), (i % 5 * 306, i // 5 * 306)) for i, a in enumerate(pool.map(_one, J, 1))]; W.save(to + "/surf.png")
