"""build_floor9_sky - what lies behind the rooms of BLOCK PARTY: a violet and petrol night, the far town, KING CONGA between the towers,
and the strips that race by: 60 m of town for the night train, 60 m of house front with lit rooms for the window cleaner's lift."""
import math

import numpy as np

import build_floor4_sky as heaven
import build_floor9_parts as pt
from build_floor9_parts import CREAM, GOLD, GRAB, MINT, ORANGE, PINK, RED, SKYB, UP3, VIOLET, WEAK, fan
from pitkit import mf, octa, rgb, rod, unit  # noqa: F401

NIGHT = ((-90, "#241a5a"), (-30, "#33227a"), (-9, "#7a3a9e"), (-1, "#ff9a80"), (3.5, "#f56a8e"), (8, "#c44c9c"), (14, "#8a42aa"), (22, "#5a3caa"), (32, "#383a9c"), (45, "#24448e"), (62, "#1c4a86"), (90, None))
PARTY = ((-90, "#6a2a7a"), (-30, "#8a348a"), (-9, "#ff8a5a"), (-1, "#ffe69a"), (4, "#ffcb72"), (9, "#ffa866"), (16, "#ff8478"), (25, "#e0629c"), (36, "#9c58c0"), (50, "#6058c0"), (66, "#3f68b8"), (90, None))
MOON_AZ = 335.0
TINTS = ((1.0, 0.92, 1.05), (0.80, 1.05, 1.25), (1.18, 0.86, 1.0), (0.95, 0.90, 1.25), (0.84, 1.12, 1.10))


def base(k, c, R=165.0, bands=NIGHT, moon=(MOON_AZ, 27.0, 30.0), low=-34.0, h=46.0, far=(0.80, 0.66, 1.0), near=(1, 1, 1), turn=0.0, stars=70):
    """Sky, stars, moon and two rows of the far town round an eye at c."""
    c = np.asarray(c, float); heaven.dome(k, c, R, bands); stars and heaven.stars(k, c, R - 6, stars, 24.0, 9)
    if moon:
        heaven.facing(k, "moon", c, moon[0], moon[1], R - 10, moon[2], moon[2]); p = c + (R - 9) * heaven.dirs(np.array(moon[0]), np.array(moon[1])); k.halo(p, moon[2] * 1.05, "#ffd8b0", 0.20, unit(c - p))
    heaven.ring(k, "sky9", c, R - 18, c[1] + low + 8, h, 6, far, turn); heaven.ring(k, "sky9", c, R - 32, c[1] + low, h * 0.78, 5, near, turn + 23)


def keep(k, key, more=()):
    """What towers must leave free: this room, its neighbors, and more boxes (x0, z0, x1, z1)."""
    out = [tuple(more_) for more_ in more]
    for q in {key} | {s for s in k.rooms[key].see if s[0] != "s"}:
        r = k.rooms[q]; out.append((r.lo[0], r.lo[1], r.hi[0], r.hi[1]))
    return out


def town(k, key, c, y0, hs, R0=0.0, R1=110.0, pitch=17.0, more=(), gap=2.0, seed=0, size=(9.0, 13.5), tall=0.22, extra=26.0, dim=0.45, hats=True, lean=0.05, tint=(1, 1, 1), mat="blocks", pick=None, grow=0.0):
    """Towers on a grid all round, darker with distance; nothing stands in a room. hs: (low, high) of their tops above y0. pick(angle): only these; grow: a little bigger (a lit shell over a dark house)."""
    F = keep(k, key, more); n = int(R1 / pitch) + 1; got = 0; tint = np.array(tint, float)
    for i in range(-n, n + 1):
        for j in range(-n, n + 1):
            g = np.random.default_rng(4000 + seed * 977 + i * 131 + j * 17); x, z = c[0] + pitch * i + g.uniform(-2, 2), c[2] + pitch * j + g.uniform(-2, 2); w, d = g.uniform(*size, 2); D = math.hypot(x - c[0], z - c[2])
            if not R0 <= D <= R1 or (pick and not pick(math.degrees(math.atan2(x - c[0], z - c[2])) % 360)) or any(x + w / 2 > a - gap and x - w / 2 < e + gap and z + d / 2 > b - gap and z - d / 2 < f + gap for a, b, e, f in F):
                continue
            top = y0 + g.uniform(*hs) + (g.uniform(0.4, 1.0) * extra if g.random() < tall else 0); f = float(np.clip((D - 30) / 90, 0, 1)); t = np.array(TINTS[int(g.integers(0, 5))]) * (1 - dim * f * np.array([0.7, 1.0, 0.35])); q = lean * (top - y0) / max(D, 1.0) * -1
            pt.tower(k, x, z, float(w) + grow, float(d) + grow, y0, float(top) + grow, t * tint, 0.0, ((x - c[0]) * q, (z - c[2]) * q), int(g.integers(0, 99)), hat=(None, "tank", "spire", "mast", "tank")[int(g.integers(0, 5))] if hats and D < 90 else None, mat=mat); got += 1
    return got


def street(k, x0, z0, x1, z1, y, color="#2a2a72", lines=True, along="z", n=5, seed=0):
    """A street that goes on beyond the room: wet, with the lights of the houses in it."""
    k.glow(fan([(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], UP3), color); g = np.random.default_rng(seed)
    for i in range(n):
        x, z = g.uniform(x0 + 1.5, x1 - 1.5), g.uniform(z0 + 2, z1 - 2); pt.soft(k, x, z, 0 if along == "z" else 90, g.uniform(8, 16), g.uniform(1.2, 2.4), (ORANGE, PINK, GOLD, MINT, VIOLET)[i % 5], 0.5, y + 0.05)
    if lines:
        L = (z1 - z0) if along == "z" else (x1 - x0); m = (x0 + x1) / 2 if along == "z" else (z0 + z1) / 2
        for q in np.arange(2.0, L - 2, 6.0):
            k.glow(fan([(m - 0.12, y + 0.04, z0 + q), (m + 0.12, y + 0.04, z0 + q), (m + 0.12, y + 0.04, z0 + q + 2.4), (m - 0.12, y + 0.04, z0 + q + 2.4)] if along == "z" else [(x0 + q, y + 0.04, m - 0.12), (x0 + q, y + 0.04, m + 0.12), (x0 + q + 2.4, y + 0.04, m + 0.12), (x0 + q + 2.4, y + 0.04, m - 0.12)], UP3), "#c8b8f0")


def light_row(k, a, b, n, color="#ffb45a", y=5.4, size=0.24):
    """Street lamps far away: points of light on thin posts."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    for i in range(n):
        p = a + (b - a) * (i + 0.5) / n; k.glow(rod(p, p + [0, y, 0], 0.06), "#1b1a4a"); k.glow(octa(p + [0, y, 0], size), "#ffe8b8", 1.2); k.halo(p + [0, y, 0], 1.3, color, 0.35, (0, 0, 1))


def search(k, p, aim, r0=0.5, r1=6.0, color="#ffd8f0", a=0.20):
    k.light_beam(p, aim, r0, r1, color, a, 0.0, 2)


# =============================================================================================== paper people: flat figures in clean colors, crisp from any distance
def _b(*P):
    return [tuple(q) for q in P]


def _oval(x, y, rx, ry=None, n=10):
    ry = rx if ry is None else ry; t = np.arange(n) * 2 * math.pi / n; return [(x + rx * math.cos(a), y + ry * math.sin(a)) for a in t]


SKIN = ("#ffb890", "#c87a58", "#8a4a3a", "#f0c8a0", "#7ac8b0", "#d8a0e0")
FOLK = {  # name: pieces (outline, color key) in a field 1 high: s skin, a and b clothes, h hair, else a color
    "stand": [(_b((-0.07, 0), (0.07, 0), (0.08, 0.42), (-0.08, 0.42)), "b"), (_b((-0.13, 0.38), (0.13, 0.38), (0.11, 0.76), (-0.11, 0.76)), "a"), (_oval(0, 0.88, 0.095), "s"), (_b((-0.11, 0.88), (0.11, 0.88), (0.08, 1.0), (-0.08, 1.0)), "h")],
    "dance": [(_b((-0.02, 0.40), (0.08, 0.42), (0.20, 0.02), (0.11, 0.0)), "b"), (_b((-0.10, 0.42), (0.0, 0.40), (-0.12, 0.20), (-0.24, 0.10), (-0.28, 0.17), (-0.18, 0.24)), "b"), (_b((-0.12, 0.38), (0.11, 0.38), (0.13, 0.74), (-0.09, 0.76)), "a"), (_b((0.10, 0.74), (0.13, 0.66), (0.30, 0.90), (0.25, 0.95)), "s"), (_b((-0.09, 0.76), (-0.11, 0.67), (-0.30, 0.60), (-0.32, 0.66)), "s"), (_oval(0.04, 0.88, 0.095), "s"), (_b((-0.07, 0.90), (0.15, 0.88), (0.12, 1.0), (-0.03, 1.01)), "h")],
    "sit": [(_b((-0.20, 0.0), (0.26, 0.0), (0.26, 0.10), (-0.10, 0.26), (-0.20, 0.26)), "b"), (_b((-0.22, 0.22), (0.02, 0.22), (0.0, 0.58), (-0.20, 0.58)), "a"), (_b((-0.02, 0.50), (0.16, 0.34), (0.20, 0.40), (0.0, 0.58)), "s"), (_oval(-0.09, 0.70, 0.095), "s"), (_b((-0.20, 0.70), (0.02, 0.72), (-0.01, 0.82), (-0.17, 0.82)), "h")],
    "horn": [(_b((-0.07, 0), (0.07, 0), (0.09, 0.42), (-0.09, 0.42)), "b"), (_b((-0.13, 0.38), (0.12, 0.38), (0.10, 0.75), (-0.12, 0.75)), "a"), (_b((0.06, 0.70), (0.08, 0.62), (0.24, 0.76), (0.20, 0.82)), "s"), (_oval(0, 0.87, 0.095), "s"), (_b((0.08, 0.83), (0.30, 0.80), (0.44, 0.70), (0.44, 1.0), (0.30, 0.88), (0.08, 0.87)), GOLD), (_b((-0.11, 0.88), (0.08, 0.92), (0.05, 1.0), (-0.09, 1.0)), "h")],
    "robe": [(_b((-0.20, 0), (0.20, 0), (0.10, 0.76), (-0.10, 0.76)), "a"), (_b((0.06, 0.70), (0.10, 0.60), (0.26, 0.56), (0.26, 0.62)), "s"), (_oval(0, 0.87, 0.10), "s"), (_oval(0, 0.99, 0.085, 0.07, 8), "h")],
    "cat": [(_b((-0.16, 0), (0.14, 0), (0.12, 0.34), (0.02, 0.48), (-0.08, 0.40)), "a"), (_oval(0.03, 0.56, 0.12, 0.11), "a"), (_b((-0.07, 0.60), (-0.05, 0.76), (0.02, 0.65)), "a"), (_b((0.06, 0.65), (0.13, 0.76), (0.13, 0.60)), "a"), (_b((-0.14, 0.02), (-0.34, 0.06), (-0.36, 0.30), (-0.30, 0.30), (-0.28, 0.12), (-0.14, 0.10)), "a"), (_oval(-0.01, 0.57, 0.022, n=5), GRAB), (_oval(0.08, 0.57, 0.022, n=5), GRAB)],
    "plant": [(_b((-0.13, 0), (0.13, 0), (0.17, 0.26), (-0.17, 0.26)), "a"), (_b((-0.02, 0.26), (0.02, 0.26), (0.10, 0.70), (0.0, 1.0), (-0.10, 0.70)), "#2f9a6a"), (_b((-0.02, 0.26), (-0.30, 0.50), (-0.42, 0.78), (-0.16, 0.60)), "#3ab87a"), (_b((0.02, 0.26), (0.30, 0.46), (0.44, 0.74), (0.16, 0.58)), "#278a5c")],
    "lamp": [(_b((-0.02, 0), (0.02, 0), (0.02, 0.76), (-0.02, 0.76)), "#4a2a4a"), (_b((-0.10, 0), (0.10, 0), (0.10, 0.03), (-0.10, 0.03)), "#4a2a4a"), (_b((-0.17, 0.72), (0.17, 0.72), (0.09, 1.0), (-0.09, 1.0)), "#fff4c0")],
    "table": [(_b((-0.5, 0.52), (0.5, 0.52), (0.5, 0.60), (-0.5, 0.60)), "a"), (_b((-0.42, 0), (-0.36, 0), (-0.36, 0.52), (-0.42, 0.52)), "a"), (_b((0.36, 0), (0.42, 0), (0.42, 0.52), (0.36, 0.52)), "a")],
    "sofa": [(_b((-0.6, 0.08), (0.6, 0.08), (0.6, 0.36), (-0.6, 0.36)), "a"), (_b((-0.52, 0.34), (0.52, 0.34), (0.48, 0.66), (-0.48, 0.66)), "b"), (_b((-0.66, 0.06), (-0.5, 0.06), (-0.5, 0.50), (-0.66, 0.50)), "a"), (_b((0.5, 0.06), (0.66, 0.06), (0.66, 0.50), (0.5, 0.50)), "a")],
    "tub": [(_b((-0.55, 0.36), (-0.44, 0.04), (0.44, 0.04), (0.55, 0.36)), CREAM), (_oval(-0.24, 0.40, 0.14, 0.09, 8), "#e8fbff"), (_oval(0.02, 0.42, 0.16, 0.10, 8), "#c8f0ff"), (_oval(0.28, 0.40, 0.14, 0.09, 8), "#e8fbff"), (_oval(-0.30, 0.60, 0.095), "s"), (_b((-0.41, 0.61), (-0.19, 0.62), (-0.23, 0.72), (-0.37, 0.72)), "h")],
    "bed": [(_b((-0.6, 0.0), (0.6, 0.0), (0.6, 0.22), (-0.6, 0.22)), "b"), (_b((-0.64, 0), (-0.58, 0), (-0.58, 0.56), (-0.64, 0.56)), "b"), (_b((-0.34, 0.22), (0.6, 0.22), (0.56, 0.42), (0.1, 0.50), (-0.3, 0.38)), "a"), (_oval(-0.44, 0.32, 0.10), "s"), (_b((-0.55, 0.34), (-0.34, 0.36), (-0.38, 0.45), (-0.50, 0.44)), "h")],
    "drums": [(_b((-0.34, 0), (0.0, 0), (0.02, 0.32), (-0.36, 0.32)), "a"), (_b((-0.38, 0.30), (0.04, 0.30), (0.04, 0.36), (-0.38, 0.36)), CREAM), (_b((0.12, 0.02), (0.42, 0.02), (0.44, 0.26), (0.10, 0.26)), "b"), (_b((0.08, 0.24), (0.46, 0.24), (0.46, 0.30), (0.08, 0.30)), CREAM), (_b((0.44, 0.60), (0.70, 0.66), (0.70, 0.69), (0.44, 0.64)), GOLD), (_b((0.55, 0), (0.58, 0), (0.58, 0.64), (0.55, 0.64)), "#4a2a4a")],
    "frame": [(_b((-0.4, 0), (0.4, 0), (0.4, 0.6), (-0.4, 0.6)), "a"), (_b((-0.32, 0.08), (0.32, 0.08), (0.32, 0.52), (-0.32, 0.52)), "b"), (_oval(0.02, 0.30, 0.13), "s")],
    "fridge": [(_b((-0.22, 0), (0.22, 0), (0.22, 1.0), (-0.22, 1.0)), "a"), (_b((-0.22, 0.60), (0.22, 0.60), (0.22, 0.63), (-0.22, 0.63)), "#3a2a5a"), (_b((0.12, 0.68), (0.16, 0.68), (0.16, 0.86), (0.12, 0.86)), "#3a2a5a"), (_b((0.12, 0.36), (0.16, 0.36), (0.16, 0.54), (0.12, 0.54)), "#3a2a5a")],
    "ball": [(_oval(0, 0.5, 0.5, n=12), "a")]}


def paper(k, kind, p, n, h, a=PINK, b="#3a3a9a", s=SKIN[0], hair="#3a1f3a", flip=False, both=False, lit=1.0):
    """A paper figure h meters high, its feet at p, looking along n."""
    p, n = np.asarray(p, float), unit(np.asarray(n, float)); u = unit(np.cross(UP3, n)) * (-1 if flip else 1); C = {"s": s, "a": a, "b": b, "h": hair}
    for i, (Q, c) in enumerate(FOLK[kind]):
        q = rgb(C.get(c, c)) * lit
        for e in ((1, -1) if both else (1,)):
            V, I = mf.triangulate([tuple(v) for v in Q]); V, I = np.asarray(V, float), np.asarray(I, int); W = p + h * (V[:, :1] * u + V[:, 1:2] * UP3) + n * e * 0.006 * (i + 1); f = np.cross(W[I[:, 1]] - W[I[:, 0]], W[I[:, 2]] - W[I[:, 0]]); I = np.where(((f @ n) * e < 0)[:, None], I[:, ::-1], I); k.glow(mf.Mesh(W, I, np.tile(n * e, (len(W), 1)), np.zeros((len(W), 2))), q if e > 0 else q * 0.7)


HUES = (("#ffcf8a", "#e8985a", "#b8603a"), ("#ffb0c0", "#e8708e", "#a83a68"), ("#a8f0e0", "#58c0b8", "#2a7a88"), ("#d0b8ff", "#9a7ae0", "#5a3fa8"), ("#fff0b8", "#f0c860", "#b8823a"), ("#a8d0ff", "#6a98e8", "#3a58b0"), ("#ffd0a0", "#ff8a6a", "#c04858"))
SCENES = (("dance", "dance"), ("sofa", "sit", "lamp"), ("tub", "robe"), ("drums", "horn"), ("plant", "cat", "dance"), ("bed", "lamp"), ("robe", "table"), ("dance", "robe"), ("frame", "stand"), ("lamp", "sit"), ("horn", "horn"), ("fridge", "stand"), ("plant", "plant", "robe"), ("table", "cat", "stand"), ("stand", "dance", "dance"))


def nook(k, x, y, z, w, h, d, q, hue):
    """A lit room behind a window that looks south (toward -z): a floor, walls, and somebody who lives there. (x, y): its lower middle; z: the front."""
    c, m, f = HUES[hue % len(HUES)]; a, b = x - w / 2, x + w / 2; e = 0.82; A, B = x - w / 2 * e, x + w / 2 * e; y1 = y + h; Y, Z = y + 0.06 * h, z + d; Y1 = y1 - 0.12 * h; N = (0, 0, -1)
    k.glow(fan([(A, Y, Z), (B, Y, Z), (B, Y1, Z), (A, Y1, Z)], N), c); k.glow(fan([(a, y, z), (b, y, z), (B, Y, Z), (A, Y, Z)], UP3), f); k.glow(fan([(a, y, z), (A, Y, Z), (A, Y1, Z), (a, y1, z)], (1, 0, 0)), m); k.glow(fan([(b, y, z), (B, Y, Z), (B, Y1, Z), (b, y1, z)], (-1, 0, 0)), rgb(m) * 0.88); k.glow(fan([(a, y1, z), (b, y1, z), (B, Y1, Z), (A, Y1, Z)], (0, -1, 0)), rgb(c) * 0.9)
    g = np.random.default_rng(q * 31 + hue); S = SCENES[q % len(SCENES)]; n = len(S); col = (PINK, GRAB, MINT, "#e8443a", "#4a6ae0", CREAM, ORANGE, "#7a3ac0")
    if g.random() < 0.5:                                                     # a picture on the wall
        px = x + g.uniform(-0.25, 0.25) * w; k.glow(fan([(px - 0.28, y + h * 0.58, Z - 0.02), (px + 0.28, y + h * 0.58, Z - 0.02), (px + 0.28, y + h * 0.80, Z - 0.02), (px - 0.28, y + h * 0.80, Z - 0.02)], N), col[int(g.integers(0, 8))])
    k.glow(mf.disc(0.14, 9).rotate(x=-90).move(x, y1 - 0.42, z + d * 0.5), "#fffbe0", 1.2); k.glow(rod((x, y1 - 0.3, z + d * 0.5), (x, y1 - 0.02, z + d * 0.5), 0.015), "#3a1f3a")
    for i, s in enumerate(S):
        big = {"sofa": 1.5, "tub": 1.6, "bed": 1.5, "table": 1.1, "cat": 0.9, "plant": 1.3, "drums": 1.5, "sit": 1.45, "frame": 1.0, "ball": 0.8}.get(s, 1.62) * h / 2.4; t = (i + 0.5) / n - 0.5; paper(k, s, (x + t * w * (0.0 if s in ("sofa", "sit", "bed", "tub") else 0.74), y + 0.05 + (0.24 * big if s == "sit" and "sofa" in S else 0.0), z + d * (0.72 - 0.22 * i)), N, big, col[int(g.integers(0, 8))], col[int(g.integers(0, 8))], SKIN[int(g.integers(0, 6))], ("#3a1f3a", "#e8e0f0", "#c84a2a", "#2a3a7a")[int(g.integers(0, 4))], bool(g.integers(0, 2)))


# =============================================================================================== the strips
def train_strip(k, z0, seed, L=60.0, y=0.0):
    """60 m of town on both sides of the elevated track, made to follow itself: nothing crosses its ends."""
    g = np.random.default_rng(seed)
    for s in (-1, 1):
        z = z0
        while z < z0 + L - 1:
            w = min(float(g.uniform(9, 15)), z0 + L - z); w = z0 + L - z if z0 + L - z - w < 7 else w; x = s * (9.5 + float(g.uniform(0, 3.5))); top = y + float(g.choice([-1.2, 3.5, 8.0, 15.0, 24.0])) + float(g.uniform(-1, 1)); d = 10.0; pt.tower(k, x + s * d / 2, z + w / 2, d, w - 0.8, y - 18, top, TINTS[int(g.integers(0, 5))], 0, (-s * 1.0, 0), int(g.integers(0, 99)), hat=(None, "tank", "mast")[int(g.integers(0, 3))])
            m = int((w - 1.6) / 2.4)
            for f in (0, 1):                                                 # somebody lives at eye level
                for i in range(m):
                    q = y + 0.2 + f * 3.0
                    if q + 1.9 < top:
                        e = (q + 0.9 - (y - 18)) / (top - y + 18); k.card("win:%d" % int(g.integers(0, 24)), (x - s * (0.06 + e), q + 0.85, z + w / 2 + (i - (m - 1) / 2) * 2.4), (-s, 0, 0), 1.45, 1.75)
            if top < y + 2.5 and g.random() < 0.8:                           # a neon shape on a low roof
                pt.neon(k, ("note", "eye", "fish", "glass", "moon", "heart", "bolt")[int(g.integers(0, 7))], (x + s * 2, top + 2.8, z + w / 2), (-s, 0, 0), 3.6, (PINK, MINT, ORANGE, SKYB, GRAB)[int(g.integers(0, 5))], 0, halo=0.30, r=0.07)
            z += w
        for i in range(5):                                                   # posts of the line, close and fast
            q = z0 + 6 + 12 * i; k.glow(rod((s * 3.4, y - 6, q), (s * 3.4, y + 4.6, q), 0.09), "#232060"); i % 2 == 0 and k.glow(octa((s * 3.4, y + 4.7, q), 0.16), (GOLD, RED)[i // 2 % 2], 1.3)
        k.glow(fan([(s * 2.2, y - 0.9, z0), (s * 4.4, y - 0.9, z0), (s * 4.4, y - 0.9, z0 + L), (s * 2.2, y - 0.9, z0 + L)], UP3), "#2c2a72"); [k.glow(mf.box(0.10, 0.12, L).move(s * v, y - 0.88, z0 + L / 2), "#b8a8f0") for v in (2.75, 3.9)]
    k.glow(fan([(-2.2, y - 0.9, z0), (2.2, y - 0.9, z0), (2.2, y - 0.9, z0 + L), (-2.2, y - 0.9, z0 + L)], UP3), "#3a2f7a")
    for i in range(int(L / 1.5)):
        q = z0 + 0.75 + 1.5 * i; k.glow(fan([(-1.35, y - 0.86, q - 0.16), (1.35, y - 0.86, q - 0.16), (1.35, y - 0.86, q + 0.16), (-1.35, y - 0.86, q + 0.16)], UP3), "#6a4a9a")
    for s in (-0.72, 0.72):
        k.glow(mf.box(0.09, 0.13, L).move(s, y - 0.86, z0 + L / 2), "#ffd0e8")
    street(k, -9.5, z0, 9.5, z0 + L, y - 14, "#26246a", True, "z", 6, seed)


def facade_strip(k, y0, seed, H=60.0, x0=-6.0, x1=44.0, z=300.0, floor=3.0):
    """60 m of house front that looks south, full of lit rooms; made to follow itself upward."""
    g = np.random.default_rng(seed); n = int(H / floor); W = 3.1; X = np.arange(x0 + 1.7, x1 - 1, W); N = np.array([0, 0, -1.0]); wall = ("#b04a78", "#a04488"); ow, oh = 2.2, 2.05
    for i in range(n):
        y = y0 + i * floor; c = rgb(wall[(i // 4) % 2]) * (0.96 + 0.08 * (i % 2)); box = lambda a, b, u, v, q=c: k.B("front", mf.Mesh(np.array([(a, u, z), (b, u, z), (b, v, z), (a, v, z)], float), np.array([[0, 2, 1], [0, 3, 2]]), np.tile(N, (4, 1)), np.array([(a, u), (b, u), (b, v), (a, v)], float)), q)      # noqa: E731
        box(x0, x1, y, y + 0.55); box(x0, x1, y + 0.55 + oh, y + floor); e = x0
        k.glow(mf.box(x1 - x0, 0.16, 0.30).move((x0 + x1) / 2, y + 0.36, z - 0.13), "#f0a0b8" if i % 4 else "#ffd0a0")
        for j, x in enumerate(X):
            box(e, x - ow / 2, y + 0.55, y + 0.55 + oh, c * 0.95); e = x + ow / 2; r = g.random()
            if 7.0 < x < 30.0 and r < 0.58:
                nook(k, x, y + 0.55, z, ow, oh, float(g.uniform(1.6, 2.6)), int(g.integers(0, 60)), int(g.integers(0, 7)))
            else:
                k.card("win:%d" % (int(g.integers(0, 24)) if r < 0.8 else int(g.integers(24, 32))), (x, y + 0.55 + oh / 2, z + 0.12), N, ow, oh)
            for q in (-1, 1):                                                # reveals
                k.glow(fan([(x + q * ow / 2, y + 0.55, z), (x + q * ow / 2, y + 0.55, z + 0.12), (x + q * ow / 2, y + 0.55 + oh, z + 0.12), (x + q * ow / 2, y + 0.55 + oh, z)], (-q, 0, 0)), "#5a2060")
            if 3.0 < x < 35.0:                                               # ink round every window
                for a, b, u, v in ((-ow / 2 - 0.07, ow / 2 + 0.07, -0.02, 0.07), (-ow / 2 - 0.07, ow / 2 + 0.07, oh - 0.05, oh + 0.06), (-ow / 2 - 0.07, -ow / 2 + 0.05, 0, oh), (ow / 2 - 0.05, ow / 2 + 0.07, 0, oh)):
                    k.glow(fan([(x + a, y + 0.55 + u, z - 0.012), (x + b, y + 0.55 + u, z - 0.012), (x + b, y + 0.55 + v, z - 0.012), (x + a, y + 0.55 + v, z - 0.012)], N), "#1c1030")
            if r > 0.90:
                k.glow(mf.box(0.9, 0.55, 0.5).move(x, y + 0.55, z - 0.27), "#c8c0f0"); k.card("fan", (x, y + 0.83, z - 0.53), N, 0.48, 0.48, mat="props")
        box(e, x1, y + 0.55, y + 0.55 + oh, c * 0.95)
    for x in (x0 + 0.1, x1 - 0.1):
        k.glow(mf.box(0.5, H, 0.4).move(x, y0, z - 0.1), "#ffb0a0")


# =============================================================================================== one sky for every room
def sky(k, key):
    r = k.far(key); Y = r.y; m = (r.lo + r.hi) / 2 if hasattr(r.lo, "__add__") and not isinstance(r.lo, (tuple, list)) else ((r.lo[0] + r.hi[0]) / 2, (r.lo[1] + r.hi[1]) / 2); c = np.array([m[0], Y + 2.0, m[1]]); SKIES[key](k, key, c, Y)


def s01(k, key, c, Y):
    base(k, c, low=-14, h=50, moon=(200.0, 34.0, 26.0)); street(k, -12, -78, 12, 0, -0.02, n=9, seed=1); town(k, key, c, -0.4, (18, 34), R1=112, more=((-12, -95, 12, 0), (-24, -8, 24, 54)), seed=1, pitch=16)
    g = np.random.default_rng(3)
    for i, x in enumerate((-6, 0, 6)):                                       # the jam goes on and on
        for j in range(6):
            kind = ("sedan", "bubble", "wagon", "van", "sedan", "pickup")[(i * 2 + j) % 6]; z = -6.5 - 6.6 * j + (i % 2) * 2; pt.car(k, kind, x + g.uniform(-0.3, 0.3), z, g.uniform(-4, 4), ("#e8443a", "#ffc23a", "#3fb8b0", "#e86aa8", "#7a6ae8", "#f08a3a", "#f4ead8")[int(g.integers(0, 7))], 0, solid=False)
    for s in (-1, 1):
        light_row(k, (s * 10.5, 0, -4), (s * 10.5, 0, -74), 7)
    search(k, (-30, 20, -60), (-60, 90, -40)); search(k, (40, 20, 80), (20, 95, 60), color="#b0fff0")


def s02(k, key, c, Y):
    base(k, c + [0, 8, 0], low=-22, h=46, moon=(12.0, 66.0, 24.0)); town(k, key, c, 0, (20, 30), R1=70, more=((-6, 44, 6, 92),), seed=2, pitch=15)


def s03(k, key, c, Y):
    C = np.array([0.0, Y + 6, 112.0]); base(k, C, 172, low=-52, h=62, moon=(326.0, 24.0, 40.0), turn=11); street(k, -110, 120, 110, 134, Y - 34, along="x", n=14, seed=3)
    town(k, key, C, Y - 40, (24, 44), R1=122, more=((-120, 119, 120, 135), (4, 178, 52, 240), (-9, 160, 9, 200)), seed=3, extra=34, tall=0.26)
    for x in range(-100, 101, 22):
        light_row(k, (x, Y - 34, 121.2), (x + 0.1, Y - 34, 121.2), 1, y=6); light_row(k, (x + 9, Y - 34, 132.8), (x + 9.1, Y - 34, 132.8), 1, y=6)
    search(k, (-60, Y - 8, 190), (-100, Y + 90, 210), 0.8, 9, a=0.26); search(k, (70, Y - 8, 190), (110, Y + 80, 170), 0.8, 9, "#b0fff0", 0.22)


def s04(k, key, c, Y):
    base(k, c, low=-34, h=56, moon=(262.0, 26.0, 34.0)); [heaven.ring(k, "sky9", c, 78, Y - 26, 40, 4, (0.95, 0.9, 1.1), 45, only=(q - 50, q + 50)) for q in (90, 270)]


def s05(k, key, c, Y):
    k.glow(fan([(-6, Y - 0.2, 220), (6, Y - 0.2, 220), (6, Y - 0.2, 238), (-6, Y - 0.2, 238)], UP3), "#2a1c4a")


def s06(k, key, c, Y):
    base(k, c + [0, 3, 0], low=-22, h=56, moon=(20.0, 40.0, 30.0)); town(k, key, c, Y - 1, (24, 40), R1=118, more=((-150, 255, 150, 274), (-23, 290, -9, 400), (9, 130, 23, 238)), seed=6, extra=30)
    for x0, x1 in ((-120, -28), (28, 120)):
        street(k, x0, 257.5, x1, 271.5, Y - 0.02, along="x", n=8, seed=6 + (x0 > 0)); [light_row(k, (x0, Y, z), (x1, Y, z), 6) for z in (257.0, 272.0)]
    queue(k, Y)
    for z0, z1, x in ((292.5, 372, -16), (157, 236.5, 16)):
        street(k, x - 5, z0, x + 5, z1, Y - 0.02, n=8, seed=8 + (x > 0)); [light_row(k, (x + s * 5.4, Y, z0), (x + s * 5.4, Y, z1), 5) for s in (-1, 1)]


def queue(k, Y):
    """Everybody waits for the light."""
    g = np.random.default_rng(66); C = ("#e8443a", "#ffc23a", "#3fb8b0", "#e86aa8", "#7a6ae8", "#f08a3a", "#f4ead8"); T = ("sedan", "van", "bubble", "wagon", "sedan", "pickup")
    for i in range(4):
        for x, z, yaw in ((-31.5 - 7 * i, 261.2, 90), (31.5 + 7 * i, 267.8, 270), (-18.4, 295.8 + 7 * i, 180), (18.4, 233.0 - 7 * i, 0)):
            pt.car(k, T[int(g.integers(0, 6))], x, z, yaw + g.uniform(-3, 3), C[int(g.integers(0, 7))], Y, solid=False)


def s07(k, key, c, Y):
    base(k, c, low=-60, h=62, moon=(110.0, 18.0, 34.0)); town(k, key, c, Y - 60, (22, 56), R0=14, R1=120, seed=7, extra=30, more=((-9, 290, 4, 311),))
    for u, w, a, b in ((-22.2, -0.9, -24, 40), (-0.9, 0.9, 2.4, 40), (0.9, 3.4, -24, 40)):      # the inside of the house wall the lift climbs along
        k.glow(fan([(u, Y + a, 298.93), (w, Y + a, 298.93), (w, Y + b, 298.93), (u, Y + b, 298.93)], (0, 0, 1)), "#3a2050")


def s08(k, key, c, Y):
    base(k, c, low=-56, h=60, moon=(158.0, 22.0, 38.0)); town(k, key, c, Y - 62, (24, 60), R0=16, R1=120, seed=8, extra=26, more=((-10, 292, 48, 420), (0, 270, 40, 300)))


def s09(k, key, c, Y):
    base(k, c, low=-50, h=60, moon=(238.0, 26.0, 36.0)); town(k, key, c, Y - 44, (24, 44), R1=118, seed=9, extra=30); search(k, (49, Y - 10, 352), (20, Y + 90, 372), 1.0, 10, a=0.26); search(k, (55, Y - 10, 352), (90, Y + 90, 362), 1.0, 10, "#ffb0d8", 0.24)


def climb_house(k, c, Y, tint, mat="blocks", rim="#7a5ae0", grow=0.0):
    """The house he climbs: 34 m wide, its front 45.4 m north of the middle."""
    pt.tower(k, c[0], c[2] + 52.4, 34.0 + grow, 14.0 + grow, Y - 12, Y + 96 + grow, tint, 180, (0, 0), 7, rim=rim, mat=mat)


def first_row(k, c, Y, tint, lit, grow=0.0, pick=None):
    """Tall houses round the square, all leaning in like a crowd."""
    for i in range(1, 19):
        a = math.radians(9 + 18 * i); g = np.random.default_rng(100 + i); R = 57 + 3 * (i % 2); w = float(g.uniform(14, 17)); x, z = c[0] + R * math.sin(a), c[2] + R * math.cos(a); top = Y - 12 + float(g.uniform(34, 62))
        if pick is None or pick(math.degrees(a)):
            pt.tower(k, x, z, w + grow, 12 + grow, Y - 12, top + grow, np.array(TINTS[i % 5]) * tint, math.degrees(a) + 180, (0, 5.5), i, hat=None if grow else ("tank", "spire", None, "mast")[i % 4], mat="blocks2" if lit else "blocks", rim="#ffd070" if lit else "#7a5ae0", roof="#a8503a" if lit else "#2a2468")


def s10(k, key, c, Y, lit=False):
    base(k, c + [0, 4, 0], 172, PARTY if lit else NIGHT, low=-46, h=70, moon=(196.0, 36.0, 40.0)); g_ = "#b0603a" if lit else "#2a2470"; k.glow(fan([(c[0] - 130, Y - 12.06, c[2] - 130), (c[0] + 130, Y - 12.06, c[2] - 130), (c[0] + 130, Y - 12.06, c[2] + 130), (c[0] - 130, Y - 12.06, c[2] + 130)], UP3), g_)
    T = np.array((0.62, 0.50, 0.80)) if lit else np.ones(3); M = ((-20, c[2] + 40, 120, c[2] + 64),) if False else (); first_row(k, c, Y, T, False); climb_house(k, c, Y, T * (0.95, 0.86, 1.2))
    town(k, key, c, Y - 12, (30, 60), R0=76, R1=128, seed=10, extra=34, tint=T, hats=not lit, more=M)
    for i in range(6 if lit else 3):
        a = math.radians(60 * i + 20 if lit else 120 * i + 30); search(k, (c[0] + 60 * math.sin(a), Y + 40, c[2] + 60 * math.cos(a)), (c[0] + 30 * math.sin(a + 0.8), Y + 110, c[2] + 30 * math.cos(a + 0.8)), 1.0, 11, (CREAM, PINK, MINT)[i % 3], 0.26)
    if lit:                                                                  # the twelve parts of the city that go on, one after the other: a lit shell over every dark house
        for i, q in enumerate((0, 30, 330, 60, 300, 90, 270, 120, 240, 150, 210, 180)):
            k.far("s11l%d" % (i + 1)); G = np.array((1.42, 1.12, 0.78)); hit = lambda a, q=q: abs((a - q + 180) % 360 - 180) <= 15.0                 # noqa: E731
            first_row(k, c, Y, G, True, 0.3, hit); town(k, key, c, Y - 12, (30, 60), R0=76, R1=128, seed=10, extra=34, tint=(1.35, 1.08, 0.80), mat="blocks2", hats=False, pick=hit, grow=0.3)
            q == 0 and climb_house(k, c, Y, G, "blocks2", "#ffd070", 0.3)
        k.far("11")


SKIES = {"01": s01, "02": s02, "03": s03, "04": s04, "05": s05, "06": s06, "07": s07, "08": s08, "09": s09, "10": s10, "11": lambda k, key, c, Y: s10(k, key, c, Y, True)}
