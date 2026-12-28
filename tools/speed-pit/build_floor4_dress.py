"""build_floor4_dress - what stands on the roofs of ON AIR: things you can touch, lamps, and the small stories. build_floor4.py makes the floors, walls and marks."""
import math

import numpy as np

import pitkit as pk
from build_floor4_sky import GRAB, ICE, RED, SODIUM, WEAK, WHITE, board, clump, dish, barrel, puff3  # noqa: F401
from pitkit import frame, mf, octa, rgb, rod, unit  # noqa: F401

PINK, TURQ, GOLD, VIOLET, WARM = "#ff5fb0", "#2fd8d8", "#ffc23a", "#a070ff", "#ffc88a"
RAINBOW = ("#ff5fb0", "#ffc23a", "#2fd8d8", "#fff0d8")


# =============================================================================================== things on roofs
def ac(k, x, z, y=0.0, yaw=0.0, w=1.3, h=0.95, d=0.95, tint="#a8b0d8", solid=True):
    """An air conditioner: a fan in front, slots at its sides."""
    with k.here(x, z, yaw, y):
        k.T("steel", mf.box(w, h - 0.10, d).move(0, 0.10, 0), tint); [k.T("black", mf.box(0.14, 0.12, d).move(s * w * 0.36, 0, 0)) for s in (-1, 1)]; k.card("fan", (-w * 0.18, 0.10 + (h - 0.1) / 2, d / 2), (0, 0, 1), min(h * 0.78, w * 0.6), h * 0.78); k.card("vent4", (w * 0.32, 0.10 + (h - 0.1) / 2, d / 2), (0, 0, 1), w * 0.26, h * 0.7)
        [k.card("vent4", (s * w / 2, 0.10 + (h - 0.1) / 2, 0), (s, 0, 0), d * 0.7, h * 0.6) for s in (-1, 1)]
        if solid:
            k.block((0, h / 2, 0), (w, h, d), "metal fan box")


def cowl(k, x, z, y=0.0, h=1.1, r=0.20, tint="#8a92c0", solid=True):
    """A pipe out of the roof with a tin hat."""
    k.T("steel", mf.cylinder(r, h, 8, False).move(x, y, z), tint); k.T("steel", mf.lathe([(r * 1.9, 0.0), (r * 0.5, r * 1.1), (0.0, r * 1.2)], 8, cap_ends=False).move(x, y + h, z), tint); k.T("black", mf.disc(r * 1.9, 8).flip().move(x, y + h, z))
    if solid:
        k.block((x, y + h / 2 + 0.1, z), (r * 2.6, h + 0.2, r * 2.6), "metal pipe")


def loft(k, x, z, y=0.0, yaw=0.0, w=2.0, tint="#4f9a78"):
    """A pigeon loft with a tilted roof; feathers and worse in front of it."""
    with k.here(x, z, yaw, y):
        h, d = 1.75, 1.1; [k.T("wood", mf.box(0.12, 0.35, 0.12).move(s * w * 0.42, 0, t * d * 0.38)) for s in (-1, 1) for t in (-1, 1)]; k.T("wood", mf.box(w, h, d).move(0, 0.35, 0), tint); k.card("loft", (0, 0.35 + h / 2, d / 2), (0, 0, 1), w - 0.08, h - 0.05); M = mf.box(w + 0.35, 0.10, d + 0.5).rotate(x=10).move(0, 0.35 + h + 0.06, 0.05); k.T("rust", M, "#b8492a"); k.block((0, (h + 0.5) / 2, 0), (w, h + 0.5, d), "wood loft"); k.paint("c_bird", (0.2, 0.01, d / 2 + 0.55), (0, 1, 0), 0.9, 30)


def antenna(k, x, z, y=0.0, h=4.5, yaw=0.0, tint="#6a70a8"):
    """An old roof antenna; nobody can bump into it."""
    k.T("steel", rod((x, y, z), (x, y + h, z), 0.035), tint)
    with k.here(x, z, yaw, y):
        for i, (v, w) in enumerate(((h - 0.15, 1.5), (h - 0.55, 1.15), (h - 0.95, 0.8))):
            k.T("steel", rod((-w / 2, v, 0), (w / 2, v, 0), 0.022), tint); [k.T("steel", rod((s * w * 0.42, v, -0.22), (s * w * 0.42, v, 0.22), 0.016), tint) for s in (-1, 0, 1)]
    k.glow(octa((x, y + h + 0.06, z), 0.07), WEAK, 1.4); k.halo((x, y + h + 0.06, z), 0.5, WEAK, 0.45)


def curb(k, x0, z0, x1, z1, y=0.0, h=0.32, look=("brick", "#7a5a80"), top=("tin", "#a8a0d0"), name="stone curb"):
    """A low wall along the edge of a roof."""
    k.mass(x0, y, z0, x1, y + h, z1, look, top, solid=True, name=name, step=2.0)


def lantern(k, x, z, y=0.0, h=3.2, color=SODIUM, power=20.0, reach=13.0, arm=0.0, yaw=0.0, solid=True):
    """A roof lamp on a pole: a tin hat, a bulb, a pool of light."""
    with k.here(x, z, yaw, y):
        k.T("iron", rod((0, 0, 0), (0, h, 0), 0.05)); k.T("iron", mf.box(0.34, 0.10, 0.34)); arm and k.T("iron", rod((0, h - 0.05, 0), (0, h + 0.10, arm), 0.035)); p = np.array([0, h + 0.02, arm]); k.T("steel", mf.lathe([(0.34, 0.0), (0.26, 0.14), (0.07, 0.26)], 9, cap_ends=False).move(*p), "#7a6ae0"); k.glow(mf.disc(0.32, 9).flip().move(*(p + [0, 0.02, 0])), color, 1.15); k.glow(octa(p - [0, 0.02, 0], 0.13), color, 1.3); k.halo(p - [0, 0.05, 0], 1.0, color, 0.42); k.lamp(p - [0, 0.18, 0], color, power, reach)
        solid and k.block((0, h / 2, 0), (0.16, h, 0.16), "metal pole")


def speaker(k, w, h, d, n, tint="#3a3368", color=PINK):
    """A loudspeaker cabinet standing at the origin, looks along +z."""
    k.T("black", mf.box(w, h, d), tint); s = min(w, h / n) * 0.90; [k.round_card("cone", (0, h * (i + 0.5) / n, d / 2 + 0.02), (0, 0, 1), s / 2, 16) for i in range(n)]; [k.T("steel", mf.box(0.12, h, 0.05).move(e * (w / 2 - 0.06), 0, d / 2)) for e in (-1, 1)] if w > s + 0.3 else None; back(k, w, h, -d / 2 - 0.005)


def back(k, w, h, z, q=0):
    """The back of a loudspeaker: slots, a panel with needles, a cable that hangs out."""
    k.card("vent4", (0, h * 0.70, z), (0, 0, -1), w * 0.66, min(w * 0.5, h * 0.34)); k.card("meter:%d" % (q % 2), (0, h * 0.26, z), (0, 0, -1), w * 0.66, w * 0.33); [k.T("steel", mf.box(0.06 * w, h * 0.22, 0.07).move(e * w * 0.42, h * 0.40, z - 0.03), "#a8a0d0") for e in (-1, 1)]


def horn(k, x, z, y, yaw=0.0, r=0.42, tint="#e8c04a", sock=None):
    """A tin loudspeaker horn on a pole. DEAD AIR has stuffed a sock into every one of them on the way up; the ones on the last mast are free."""
    with k.here(x, z, yaw, y):
        q = r / 0.42; k.T("white", mf.lathe([(0.07 * q, 0.0), (0.09 * q, 0.26 * q), (0.17 * q, 0.52 * q), (r, 0.82 * q), (r * 1.06, 0.86 * q)], 14, cap_ends=False).rotate(x=90).move(0, 0, 0.10), tint); k.T("iron", mf.box(0.20 * q, 0.20 * q, 0.24 * q).move(0, -0.10 * q, 0.06)); z1 = 0.10 + 0.74 * q; k.round_card("cone", (0, 0, z1), (0, 0, 1), r * 0.84, 14); k.T("white", mf.lathe([(r * 1.06, 0.86 * q), (r * 0.82, 0.735 * q)], 14, cap_ends=False).rotate(x=90).move(0, 0, 0.10), tint)
        if sock:
            k.P(mf.lathe([(r * 0.74, 0.0), (r * 0.80, 0.12), (r * 0.62, 0.22), (r * 0.40, 0.28)], 10, cap_ends=False).rotate(x=90).move(0, 0, z1), sock); k.P(mf.lathe([(r * 0.40, 0.28), (r * 0.20, 0.32), (0.0, 0.33)], 10, cap_ends=False).rotate(x=90).move(0, 0, z1), sock)
            hang(k, (0.05, -r * 0.30, z1 + 0.22), sock, r * 2.1)


def hang(k, p, tint, h=0.6):
    """An odd sock, hanging by its cuff: two colors, a heel, a toe."""
    Q = np.array([(-0.17, 0), (0.17, 0), (0.17, -0.16), (-0.17, -0.16), (0.16, -0.62), (0.44, -0.74), (0.46, -0.94), (0.30, -1.0), (-0.08, -0.98), (-0.20, -0.80), (0.28, -0.66), (0.24, -1.0)], float) * h; I = lambda *t: np.array(t)                          # noqa: E731
    for c, t in ((WHITE, I((0, 1, 2), (0, 2, 3), (10, 5, 6), (10, 6, 7), (10, 7, 11))), (tint, I((3, 2, 4), (3, 4, 9), (9, 4, 10), (9, 10, 11), (9, 11, 8)))):
        for sg in (1, -1):
            k.P(mf.Mesh(np.stack([Q[:, 0], Q[:, 1], np.zeros(12)], 1) + p, t if sg < 0 else t[:, ::-1], np.tile([0, 0, float(sg)], (12, 1)), np.zeros((12, 2))), c)


def puddle(k, x, z, y=0.0, r=1.2, seed=0, east=False):
    """Rain on the roof, cut out of paper: dark water with an ink edge, a slice of evening sky, and lamps that lie in it in broken strokes."""
    g = np.random.default_rng(700 + seed); N = 36; a = np.arange(N) * 2 * math.pi / N; f = g.uniform(0, 6.28, 3); q = r * (1 + 0.13 * np.sin(2 * a + f[0]) + 0.10 * np.sin(3 * a + f[1]) + 0.035 * np.sin(5 * a + f[2])); t = g.uniform(0, 6.28); X, Z = 1.45 * q * np.sin(a), 0.85 * q * np.cos(a); X, Z = X * math.cos(t) + Z * math.sin(t), Z * math.cos(t) - X * math.sin(t); up = lambda n: np.tile([0, 1.0, 0], (n, 1))                                                       # noqa: E731
    L = [np.stack([x + v * r + X * s, np.full(N, y + 0.02), z + v * r + Z * s], 1) for s, v in ((1.0, 0), (0.955, 0), (0.88, 0.02), (0.0, 0.02))]; n = (np.arange(N) + 1) % N; I = np.array([t_ for i in range(N) for t_ in ((i, n[i], N + n[i]), (i, N + n[i], N + i))])
    for A, B, c in zip(L[:-1], L[1:], ("#191648", "#6f86f0", "#2f319c")):
        k.glow(facing_up(mf.Mesh(np.concatenate([A, B]), I, up(2 * N), np.zeros((2 * N, 2)))), c, 0.90)
    R = np.hypot(X, Z); A_ = np.arctan2(X, Z); o = np.argsort(A_); wet = lambda u, v: math.hypot(u, v) < 0.80 * np.interp(math.atan2(u, v), A_[o], R[o], period=2 * math.pi)                                                                # noqa: E731
    def blade(cx, cz, w, h, c, e):                                           # one stroke of light, pointed at both ends, lying across the way you look
        for less in (1.0, 0.75, 0.5):                                        # near the edge the strokes get shorter and move to the middle
            P = np.array([(-w, 0), (-w * 0.55, h), (w * 0.6, h * 0.9), (w, 0), (w * 0.5, -h), (-w * 0.6, -h * 0.85)]) * (less, 1) + (cx * less, cz); P = P[:, ::-1] if east else P
            if not all(wet(*v) for v in P):
                continue
            k.glow(facing_up(mf.Mesh(np.stack([x + P[:, 0], np.full(6, y + 0.028), z + P[:, 1]], 1), np.array([(0, i, i + 1) for i in range(1, 5)]), up(6), np.zeros((6, 2)))), c, e); break
    for cx, c, e in ((g.uniform(-0.50, -0.36) * r, "#ffb45a", 1.0), (g.uniform(0.30, 0.50) * r, ("#ff7ab0", "#9fd8ff", "#ffd89a")[seed % 3], 0.95)):
        for i in range(9):
            blade(cx + g.uniform(-0.07, 0.07) * r, r * (-0.92 + 0.23 * i), r * (0.34 - 0.035 * abs(i - 3)) * g.uniform(0.75, 1.1), r * 0.058, c, e)


def facing_up(m):
    a, b, c = (m.P[m.I[0][i]] for i in range(3)); return m if np.cross(b - a, c - a)[1] > 0 else mf.Mesh(m.P, m.I[:, ::-1], m.N, m.UV)


def bands(k, x, z, y0, y1, w, bay=2.2, r=0.07, solid=False):
    """The mast of the transmitter, near: red and white in turns."""
    c = [(x + a * w / 2, z + b * w / 2) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; n = max(1, int(round((y1 - y0) / bay))); h = (y1 - y0) / n
    for i in range(n):
        t = ("#e8486a", "#fff0e0")[i % 2]; a0, a1 = y0 + h * i, y0 + h * (i + 1)
        for q in range(4):
            (a, b), (e, f) = c[q], c[(q + 1) % 4]; k.T("white", mf.beam((a, a0, b), (a, a1, b), r * 2.2, r * 2.2), t); k.T("white", rod((a, a0, b), (e, a1, f), r * 0.6), t); k.T("white", rod((e, a0, f), (a, a1, b), r * 0.6), t); k.T("white", rod((a, a1, b), (e, a1, f), r * 0.62), t)
    if solid:
        k.block((x, (y0 + y1) / 2, z), (w, y1 - y0, w), "metal mast")


def beacon(k, p, size=0.22, power=8.0, reach=10.0, color=WEAK):
    p = np.asarray(p, float); k.glow(octa(p, size), color, 1.5); k.halo(p, size * 5, color, 0.42); power and k.lamp(p, color, power, reach)


def pennants(k, a, b, n=12, sag=0.6, cols=RAINBOW, size=0.34):
    """A string of paper flags."""
    a, b = np.asarray(a, float), np.asarray(b, float); k.cable(a, b, sag, 0.012); d = unit((b - a) * [1, 0, 1]); P = lambda t: a + (b - a) * t - [0, sag * 4 * t * (1 - t), 0]                                             # noqa: E731
    for i in range(n):
        p = P((i + 0.5) / n); T = np.array([p - d * size * 0.45, p + d * size * 0.45, p - [0, size, 0]]); m = np.cross(T[1] - T[0], T[2] - T[0]); k.glow(mf.Mesh(T, np.array([[0, 1, 2]]), np.tile(unit(m), (3, 1)), np.zeros((3, 2))), cols[i % len(cols)], 0.85)


def cards_on(k, w, h, d, cell, tint=(1, 1, 1)):
    k.card(cell, (0, h / 2, d / 2), (0, 0, 1), w, h, tint=tint)


# =============================================================================================== 01 COAT CHECK: a hut that lost its lid
def d01(k, key):
    wall = lambda x0, z0, x1, z1, h: k.mass(x0, 0, z0, x1, h, z1, ("planks", "#b0704a"), ("planks", "#e0a070"), name="wood wall", step=1.5)                                                                  # noqa: E731
    wall(-96, -168, -95.75, -165.2, 2.5); wall(-96, -165.2, -95.75, -162.9, 2.1); wall(-96, -162.9, -95.75, -160, 1.3); wall(-83.25, -168, -83, -164.6, 2.6); wall(-83.25, -164.6, -83, -162.2, 1.9); wall(-83.25, -162.2, -83, -160, 1.1); wall(-95.75, -168, -94.0, -167.75, 2.3); wall(-85.0, -168, -83.25, -167.75, 2.5)
    k.card("coats", (-95.72, 1.18, -165.7), (1, 0, 0), 4.2, 2.1); k.card("shelfstuff:0", (-83.28, 0.62, -166.0), (-1, 0, 0), 2.4, 1.2); k.card("shelfstuff:1", (-83.28, 1.82, -166.0), (-1, 0, 0), 2.4, 1.2); k.card("shelfstuff:1", (-83.28, 0.62, -163.55), (-1, 0, 0), 2.4, 1.2)
    for x, z in ((-95.6, -167.6), (-83.4, -167.6), (-95.6, -160.25), (-83.4, -160.25)):                                                                  # posts of a roof that flew away
        k.T("wood", mf.box(0.22, 3.7, 0.22).move(x, 0, z), "#8a5230"); k.block((x, 1.85, z), (0.22, 3.7, 0.22), "wood post")
    k.T("wood", mf.beam((-95.6, 3.7, -167.6), (-83.4, 3.7, -167.6), 0.2, 0.2), "#8a5230"); k.T("wood", mf.beam((-95.6, 3.7, -167.6), (-95.6, 3.7, -163.4), 0.2, 0.2), "#8a5230"); k.T("wood", mf.beam((-83.4, 3.75, -167.6), (-84.2, 3.2, -162.6), 0.18, 0.18), "#8a5230"); [k.T("rust", mf.box(1.1, 0.05, 1.5).rotate(x=a, z=b).move(x, 3.85, -167.3), "#c0603a") for x, a, b in ((-94.4, 8, 3), (-93.2, 14, -5), (-85.0, 10, 6))]
    k.bulbs((-95.6, 3.55, -163.6), (-83.6, 3.5, -167.4), 9, "#ffd08a", 0.7, 3.4, 7.0, 3); k.bell_lamp(-89.5, 2.75, -167.35, 3.7, SODIUM, 15.0, 9.0, 0.32)
    with k.here(-94.9, -164.9, 90, 0):                                       # the counter
        k.counter(3.2, 1.0, 0.7); k.T("brass", mf.sphere(0.09, 8, 5).move(0.9, 1.04, 0)); [k.boxed(0.5, 0.42, 0.4, "box:%d" % i, -1.1 + 0.75 * i, 1.0, 0, ry=10 * i) for i in range(2)]
    with k.here(-84.0, -167.0, 300, 0):
        k.stand(4, 3)
    [k.suitcase(0.8, 0.55, 0.28, q, x, 0, z, a) for q, x, z, a in ((0, -95.0, -169.0, 84), (1, -95.05, -170.1, 98), (2, -84.2, -169.2, 78))]; k.paint("c_ring", (-89.5, 0.015, -161.4), (0, 1, 0), 1.7, 0, up=(0, 0, 1)); [puddle(k, x, z, y, r, 30 + i) for i, (x, y, z, r) in enumerate(((-93.0, 0, -166.6, 1.1), (-88.2, 0, -170.6, 1.3)))]
    k.paint("g_arrow", (-94.6, 1.35, -160.0), (0, 0, -1), 0.85, 90); k.paint("g_note", (-84.3, 1.4, -160.0), (0, 0, -1), 0.9, 10)
    front01(k)
    # the billboard you climb over
    k.card("ad_climb", (-89.5, 5.05, -156.5), (0, 0, -1), 9.4, 4.7, off=0.02); [k.T("mustard", mf.box(0.16, 5.1, 0.12).move(x, 2.5, -156.56), "#6a5ad0") for x in (-94.4, -84.6)]; k.T("mustard", mf.box(9.9, 0.16, 0.12).move(-89.5, 7.34, -156.56), "#6a5ad0")
    for x in (-93.6, -85.4):
        k.cage_lamp((x + (-1.3 if x < -90 else 1.3), 4.3, -156.52), (0, 0, -1), SODIUM, 9.0, 8.0, 1.2)
    lantern(k, -95.4, -156.9, 7.5, 3.0, SODIUM, 24.0, 12.0, solid=False); horn(k, -95.4, -156.9, 9.6, 100, 0.42, "#e8a03a", PINK); lantern(k, -83.6, -150.6, 7.5, 3.0, ICE, 22.0, 12.0); antenna(k, -91.6, -150.35, 7.5, 5.0, 20); cowl(k, -88.4, -150.5, 7.5, 0.9); curb(k, -96, -150.25, -83, -150, 7.5, 0.35); k.paint("c_stripes", (-89.5, 7.515, -156.15), (0, 1, 0), 0.5, 0, aspect=9.0, up=(0, 0, 1)); k.paint("c_chev", (-86.8, 7.515, -154.5), (0, 1, 0), 0.9, 0, up=(0, 0, 1)); puddle(k, -92.4, -153.6, 7.5, 1.35, 32, True); puddle(k, -87.6, -151.9, 7.5, 0.95, 33, True)
    k.lamp((-89.5, 4.0, -163.5), ICE, 14.0, 12.0); k.lamp((-89.5, 10.5, -153.0), ICE, 18.0, 12.0)


def tiles(R, o=(0, 0, 0), u=(1, 0, 0), v=(0, 0, 1)):
    """Painted boxes in one plane, one mesh: R = (u0, v0, u1, v1) seen from o along u and v; they look the way u and v make with the left hand (floor: up)."""
    o, u, v = (np.asarray(q, float) for q in (o, u, v)); n = np.cross(v, u); P = np.array([o + u * a + v * b for u0, v0, u1, v1 in R for a, b in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))]); I = np.array([(4 * i, 4 * i + a, 4 * i + b) for i in range(len(R)) for a, b in ((2, 1), (3, 2))]); return mf.Mesh(P, I, np.tile(n, (len(P), 1)), np.zeros((len(P), 2)))


def quads(Q, n):
    """Flat pieces with four corners each, all looking along n: arrows on signs."""
    P = np.array([p for q in Q for p in q], float); n = np.asarray(n, float); I = []
    for i in range(len(Q)):
        a, b, c = P[4 * i], P[4 * i + 1], P[4 * i + 2]; t = ((0, 1, 2), (0, 2, 3)) if np.cross(b - a, c - a) @ n > 0 else ((0, 2, 1), (0, 3, 2)); I += [tuple(4 * i + j for j in q) for q in t]
    return mf.Mesh(P, np.array(I), np.tile(n, (len(P), 1)), np.zeros((len(P), 2)))


def station(k, x, z, color, y=0.0, r=0.75, power=10.0):
    """A ring of light on the floor and a warm lamp above: something waits here."""
    k.glow(mf.torus(r, 0.030, 28, 4).move(x, y + 0.03, z), color, 1.35); k.glow(mf.torus(r + 0.17, 0.014, 28, 3).move(x, y + 0.02, z), color, 0.9); k.lamp((x, y + 2.3, z), color, power, 5.5)


def turnsign(k, x, y, z, yaw, hue, ad):
    """A sign that hangs from two balloons: the lap turns to the right here. It looks along +z."""
    with k.here(x, z, yaw, y):
        k.T("black", mf.box(8.2, 3.5, 0.16)); k.glow(tiles(((-3.95, 0.16, 3.95, 3.34),), (0, 0, 0.10), (-1, 0, 0), (0, 1, 0)), "#2a1c66", 0.9); k.glow(tiles(((-3.95, 0.16, 3.95, 3.34),), (0, 0, -0.10), (1, 0, 0), (0, 1, 0)), hue, 0.75); k.card(ad, (0, 1.75, -0.12), (0, 0, -1), 6.4, 3.2); k.glow(quads([((c + 0.35, 1.75 + 1.3 * b, 0.13), (c + 1.35, 1.75 + 1.3 * b, 0.13), (c - 0.05, 1.75, 0.13), (c - 1.05, 1.75, 0.13)) for c in (2.35, -0.10, -2.55) for b in (1, -1)], (0, 0, 1)), hue, 1.2); [k.glow(mf.beam(p, q, 0.10, 0.08), "#fff0d8", 1.1) for p, q in (((-4.1, 0.02, 0.08), (4.1, 0.02, 0.08)), ((-4.1, 3.48, 0.08), (4.1, 3.48, 0.08)), ((-4.1, 0.02, 0.08), (-4.1, 3.48, 0.08)), ((4.1, 0.02, 0.08), (4.1, 3.48, 0.08)))]
        for s, h, c in ((-1, 6.6, "#ff6a7a"), (1, 7.3, "#ffc84a")):          # they shine a little: far from every lamp they would be black
            k.glow(mf.sphere(1.25, 10, 7).move(s * 2.9, h, 0), c, 0.80); k.glow(mf.sphere(0.30, 6, 4).move(s * 2.9 - 0.45, h + 0.62, 0.86), "#fff4e0", 1.0); k.glow(mf.lathe([(0.24, -0.18), (0.0, 0.10)], 6, cap_ends=False).move(s * 2.9, h - 1.28, 0), c, 0.6); k.T("black", rod((s * 2.9, 3.5, 0), (s * 2.9, h - 1.28, 0), 0.03))


def front01(k):
    """Level 0: the roof before the hut. A stair head, three fat pipes, a board with bottles."""
    k.mass(-95.6, 0.0, -184.6, -93.3, 2.5, -182.2, ("brick", "#b0607a"), ("tar", "#7a80c0"), name="stone wall", step=1.5); k.T("rust", mf.box(2.9, 0.12, 3.0).rotate(z=-7).move(-94.35, 2.56, -183.4), "#b8492a"); k.T("black", mf.box(0.08, 2.12, 1.24).move(-93.29, 0.0, -183.4)); k.T("wood", mf.box(0.10, 2.0, 1.06).move(-93.26, 0.03, -183.4), "#2f9a8a"); k.glow(mf.box(0.04, 0.42, 0.42).move(-93.20, 1.32, -183.4), SODIUM, 1.3); k.glow(tiles(((0, -0.62, 0.9, 0.62),), (-93.2, 0.012, -183.4)), "#8a5a4a", 0.8); k.T("iron", rod((-93.18, 1.05, -183.05), (-93.18, 1.05, -182.95), 0.045)); k.cage_lamp((-93.29, 2.28, -183.4), (1, 0, 0), SODIUM, 18.0, 8.0, 1.1)   # one comes up here
    ac(k, -84.6, -183.9, 0, 0); cowl(k, -86.4, -184.2, 0, 1.2); cowl(k, -87.1, -184.2, 0, 0.8, 0.15); antenna(k, -94.9, -182.8, 2.55, 3.6, 20)
    for i, (z, c) in enumerate(((-179.4, "#ff8a4a"), (-176.4, "#2fd8d8"), (-173.4, "#ff5fb0"))):    # three pipes: stripes before each, a wheel, a wisp of steam
        k.paint("c_stripes", (-89.5, 0.014, z - 0.62), (0, 1, 0), 0.40, 0, aspect=20.0, up=(0, 0, 1)); k.paint("c_chev", (-89.5, 0.014, z - 1.45), (0, 1, 0), 1.0, 90, up=(0, 0, 1))
        s = (-1, 1)[i % 2]; x = -89.5 + s * 5.2; k.T("iron", rod((x, 0.45, z), (x, 0.86, z), 0.05)); k.T("rust", mf.torus(0.30, 0.045, 14, 5).move(x, 0.88, z), "#e8385a"); [k.T("rust", rod((x - 0.29 * a, 0.88, z - 0.29 * b), (x + 0.29 * a, 0.88, z + 0.29 * b), 0.026), "#e8385a") for a, b in ((1, 0), (0, 1))]; x = -89.5 - s * 5.5; k.T("iron", mf.cylinder(0.06, 0.16, 7).move(x, 0.48, z)); k.light_beam((x, 0.62, z), (x + 0.25, 2.3, z), 0.07, 0.55, "#e8f0ff", 0.24)
    for a, b, c in (((-95.45, -181.2), (-83.55, -177.9), "#ffd08a"), ((-83.55, -177.9), (-95.45, -174.9), "#ff9ad0"), ((-95.45, -174.9), (-83.55, -171.9), "#8ae8f0"), ((-83.55, -171.9), (-95.45, -168.6), "#ffd08a")):                                                       # strings of lamps from side to side lead the way
        k.bulbs((a[0], 3.7, a[1]), (b[0], 3.7, b[1]), 11, c, 0.7, 5.0, 8.0, 3)
    [k.T("iron", rod((x, 0.0, z), (x, 3.75, z), 0.05)) for x, z in ((-95.45, -181.2), (-83.55, -177.9), (-95.45, -174.9), (-83.55, -171.9), (-95.45, -168.6))]
    k.neon([(-94.42, 0.12, -160.22), (-94.42, 2.24, -160.22), (-90.78, 2.24, -160.22), (-90.78, 0.12, -160.22)], PINK, 9.0, 6.0, (0, 0, -1)); [k.glow(octa((x, 2.44, -160.3), 0.09), (GOLD, WHITE)[j % 2], 1.4) for j, x in enumerate(np.linspace(-94.3, -90.9, 9))]      # a shooting gallery
    for x in (-93.75, -92.6, -91.45):
        [k.P(mf.cylinder(r, h, 14).rotate(x=-90).move(x, 1.95, -160.23), c) for r, h, c in ((0.26, 0.02, "#ff4a5a"), (0.175, 0.035, "#fff4e0"), (0.09, 0.05, "#ff4a5a"))]
    station(k, -91.6, -169.3, GOLD); station(k, -87.2, -166.0, TURQ, 0, 0.75, 8.0); station(k, -85.2, -164.0, PINK, 0, 0.95, 8.0)
    curb(k, -96, -185, -95.7, -168, 0, 1.1); curb(k, -83.3, -185, -83, -168, 0, 1.1); curb(k, -95.7, -185, -83.3, -184.7, 0, 1.1)
    for i, z in enumerate((-179.4, -176.4, -173.4)):
        k.pipe([(-95.7, 0.25, z), (-83.3, 0.25, z)], 0.25, ("#ff8a4a", "#2fd8d8", "#ff5fb0")[i], 2.4, seg=12)
    k.mass(-94.2, 1.0, -161.65, -91.0, 1.06, -161.25, ("planks", "#e0a070"), ("planks", "#e0a070"), name="wood board", under=True); [(k.T("rust", mf.cylinder(0.26, 1.0, 12).move(x, 0, -161.45), "#4a8ab0"), k.block((x, 0.5, -161.45), (0.5, 1.0, 0.5), "metal barrel")) for x in (-93.7, -91.5)]
    k.mass(-94.5, 0.0, -160.22, -90.7, 2.3, -160.0, ("planks", "#2a2f78"), ("planks", "#4a5088"), name="wood board", step=1.5)
    k.lamp((-90, 3.6, -181.5), SODIUM, 30.0, 13.0); k.lamp((-89.5, 3.4, -174.5), ICE, 24.0, 12.0); k.lamp((-92.5, 2.6, -163.4), WARM, 12.0, 7.0)


# =============================================================================================== 02 BILLBOARD ALLEY
def d02(k, key, plat):
    pics = iter(("ad_shush", "ad_shoe", "ad_soda", "ad_cat", "ad_grin", "ad_radio")); hue = iter((TURQ, PINK, GOLD, TURQ, GOLD, PINK))
    for z, yaw, xs in ((-165.6, 0, (-76, -62, -48)), (-152.4, 180, (-69, -55, -42))):
        for x in xs:
            with k.here(x, z, yaw, 0):
                c = next(hue); board(k, next(pics), 9.0, 2.7, c, 3, back=False); [k.T("iron", mf.beam((s * 3.9, -1.0, -0.2), (s * 3.9, 7.2, -0.2), 0.22, 0.22), "#5a5490") for s in (-1, 1)]; k.lamp((0, 7.0, 2.2), WARM, 26.0, 11.0, (0, 1.0, 5.0), 80.0); k.lamp((0, 3.4, 1.0), c, 11.0, 8.0)
                if yaw == 0 and x < -60:                                     # who starts on the roof of 01 sees these from behind
                    k.T("black", mf.box(9.4, 4.9, 0.06).move(0, 2.8, -0.35)); k.card({-76: "ad_radio", -62: "ad_soda"}[x], (0, 5.25, -0.385), (0, 0, -1), 9.0, 4.5); k.lamp((0, 6.4, -2.4), c, 14.0, 8.0)
    for (_, _, _), (c, _, y2) in zip(plat[:-1], plat[1:]):                   # where one throws oneself back
        for z in (-162.4, -155.6):
            k.paint("c_stripes", (c + 0.62, y2 + 0.012, z), (0, 1, 0), 0.30, 90, aspect=8.0, up=(0, 0, 1)); k.paint("c_chev", (c + 1.9, y2 + 0.012, z), (0, 1, 0), 0.9, 180, up=(0, 0, 1))
    station(k, -40.4, -161.3, GOLD, 1.5)
    for i, (a, b, y) in enumerate(plat):
        [k.mass(a, y, z0, b, y + 0.30, z1, ("brick", "#8a6a90"), ("tin", "#a8a0d0"), name="stone curb", step=2.0) for z0, z1 in ((-165, -164.75), (-153.25, -153))]
        if i < 3:
            k.paint("c_stripes", (b - 0.32, y + 0.012, -159), (0, 1, 0), 0.42, 90, aspect=8.6, up=(0, 0, 1)); k.paint("c_chev", (b - 2.6, y + 0.012, -159), (0, 1, 0), 1.3, 0, up=(0, 0, 1)); k.paint("g_hand", (b - 0.25, y + 1.95, -159.62), (-1, 0, 0), 0.4)
    for (_, b, y), (c, _, _) in zip(plat[:-1], plat[1:]):                    # striped cloth under the gaps, on ropes
        n = 7; w = 12.0 / n; [k.mass(b + 0.02, y - 2.41, -165 + w * i, c - 0.02, y - 2.37, -165 + w * (i + 1), ("snow", ("#ff5a5a", "#fff0d8")[i % 2]), solid=False, step=2.0, skip=("-x", "+x", "+z", "-z")) for i in range(n)]; [k.cable((b if s < 0 else c, y - 0.4, z), ((b + c) / 2 + s * 0.4, y - 2.35, z), 0.1, 0.02) for s in (-1, 1) for z in (-164.6, -159, -153.4)]; k.lamp(((b + c) / 2, y - 1.2, -159), "#ff8a6a", 9.0, 7.0)
    loft(k, -81.7, -161.6, 0, 90); ac(k, -76.2, -153.9, 0, 200); cowl(k, -72.0, -164.3, 0.4); antenna(k, -66.0, -153.6, 0.4, 4.6, 30); ac(k, -61.0, -164.1, 0.8, 0); cowl(k, -55.0, -153.7, 0.8, 0.9); cowl(k, -55.9, -153.7, 0.8, 1.3, 0.16); loft(k, -39.5, -164.0, 1.5, 310); antenna(k, -49.0, -164.5, 1.5, 5.0, 70); ac(k, -47.0, -153.8, 1.5, 180)
    for (x0, z0), (x1, z1), y in (((-76, -164.9), (-69, -153.1), 8.6), ((-62, -164.9), (-69, -153.1), 9.0), ((-62, -164.9), (-55, -153.1), 9.0), ((-48, -164.9), (-42, -153.1), 9.6)):
        k.bulbs((x0, y - 0.7, z0), (x1, y - 0.5, z1), 9, "#ffd08a", 0.8, 3.0, 8.0, 3)
    pennants(k, (-55, 8.4, -153.1), (-48, 8.5, -164.9), 14, 0.9); [puddle(k, x, z, y, r, i, True) for i, (x, y, z, r) in enumerate(((-79.6, 0, -162.4, 1.3), (-70.0, 0.4, -157.2, 1.2), (-57.6, 0.8, -160.6, 1.5), (-43.5, 1.5, -159.4, 1.3)))]
    k.pipe([(-65.4, 0.9, -153.15), (-65.4, 3.2, -153.0), (-61.5, 3.6, -153.0)], 0.09); k.lamp((-79.5, 4.2, -159), SODIUM, 20.0, 12.0); k.lamp((-44, 6.0, -159), ICE, 24.0, 13.0)


# =============================================================================================== 03 WATER TOWERS
def d03(k, key, tanks):
    x0, z0, x1, z1 = -38, -172, -14, -148; [curb(k, *q) for q in ((x0, z0, -18.6, z0 + 0.28), (x0, z1 - 0.28, x1, z1), (x0, z0 + 0.28, x0 + 0.28, -160.6), (x0, -157.4, x0 + 0.28, z1 - 0.28), (x1 - 0.28, -154.0, x1, z1 - 0.28))]
    for i, (x, z, y) in enumerate(tanks):                                    # the hat slid off, a ladder, a wreath of lamps
        d = np.array([x + 26, z + 160.0]); d = d / np.linalg.norm(d); a = math.degrees(math.atan2(d[0], d[1])); c = (TURQ, SODIUM, PINK, GOLD)[i]
        with k.here(x, z, a, y):
            k.T("rust", mf.lathe([(1.75, 0.0), (0.0, 1.25)], 12, cap_ends=False).rotate(x=62).move(0, -0.75, 2.25), ("#d8583a", "#5a8ac8", "#d8a03a", "#8a5ac0")[i]); k.T("black", mf.torus(1.75, 0.05, 12, 4).rotate(x=62).move(0, -0.75, 2.25)); k.T("rust", mf.disc(1.75, 12).flip().rotate(x=62).move(0, -0.75, 2.25))
        with k.here(x, z, a + 180, y):
            [k.T("iron", rod((s * 0.24, -3.6, 2.52), (s * 0.24, 0.12, 2.52), 0.03)) for s in (-1, 1)]; [k.T("iron", rod((-0.24, -3.4 + 0.4 * j, 2.52), (0.24, -3.4 + 0.4 * j, 2.52), 0.022)) for j in range(9)]; k.paint("c_stripes", (0, 0.03, 2.1), (0, 1, 0), 0.34, 0, aspect=4.0, up=(0, 0, 1))
        for j in range(8):
            q = np.array([x + 2.5 * math.sin(j * math.pi / 4), y - 0.32, z + 2.5 * math.cos(j * math.pi / 4)]); k.glow(octa(q, 0.09), c, 1.4); k.halo(q, 0.42, c, 0.30)
        k.lamp((x, y - 4.3, z), c, 24.0, 10.0); k.lamp((x - 2.4 * d[0], y + 2.0, z - 2.4 * d[1]), WARM, 9.0, 8.0)
        k.pipe([(x + 0.5, y - 3.6, z), (x + 0.5, 0.0, z)], 0.16, ("#c0603a", "#4a8ab0", "#c0603a", "#4a8ab0")[i], 2.0)
    for a, b in ((0, 2), (2, 1), (1, 3)):                                    # pipes from tank to tank, high up
        p, q = np.array([tanks[a][0], tanks[a][2] - 3.0, tanks[a][1]]), np.array([tanks[b][0], tanks[b][2] - 3.0, tanks[b][1]]); m = (p + q) / 2; k.cable(p, q, 1.2, 0.03); k.bulbs(p + [0, 0.8, 0], q + [0, 0.8, 0], 8, "#ffd08a", 1.0, 2.6, 7.0, 4)
    x, z, y = tanks[0]; station(k, x, z, GOLD, y, 0.85, 12.0)                 # level 0: up here with the jetpack
    with k.here(x, z, -10, y + 2.6):
        [k.glow(quads([((-0.27, 2.3, f), (0.27, 2.3, f), (0.27, 0.95, f), (-0.27, 0.95, f)), ((-0.95, 1.05, f), (0, 1.05, f), (0, 0.0, f), (0, 0.0, f)), ((0.95, 1.05, f), (0, 1.05, f), (0, 0.0, f), (0, 0.0, f))], (0, 0, unit([0, 0, f])[2])), PINK, 1.2) for f in (0.06, -0.06)]; k.T("black", mf.box(1.5, 0.08, 0.08).move(0, 2.32, 0))
        for s, h, c in ((-1, 3.5, TURQ), (1, 3.9, GOLD)):
            k.glow(mf.sphere(0.62, 10, 7).move(s * 0.68, h + 0.6, 0), c, 0.75); k.glow(mf.sphere(0.15, 6, 4).move(s * 0.68 - 0.2, h + 0.92, 0.42), "#fff4e0", 1.0); k.T("black", rod((s * 0.66, 2.35, 0), (s * 0.68, h, 0), 0.016))
    k.paint("c_ring", (-28.2, 0.014, -159.4), (0, 1, 0), 3.0, 270, up=(0, 0, 1)); ac(k, -15.2, -149.0, 0, 200); ac(k, -36.9, -165.2, 0, 90); loft(k, -36.9, -153.6, 0, 100); cowl(k, -37.2, -149.3, 0, 1.2); cowl(k, -23.4, -148.7, 0, 0.9); antenna(k, -14.6, -152.4, 0, 6.0, 10)
    lantern(k, -37.2, -161.9, 0, 3.4, SODIUM, 26.0, 13.0); horn(k, -37.2, -161.9, 2.5, 60, 0.42, "#d8d0f0", "#3fc0a0"); lantern(k, -15.0, -164.6, 4.0, 2.8, SODIUM, 20.0, 11.0, solid=False); [puddle(k, x, z, 0, r, 10 + i) for i, (x, z, r) in enumerate(((-30.6, -163.4, 1.5), (-22.0, -157.6, 1.7), (-26.6, -169.4, 1.3), (-33.6, -156.4, 1.2), (-26.4, -152.4, 1.5)))]
    k.lamp((-26, 12, -160), ICE, 40.0, 18.0); k.lamp((-26, 3.0, -152), ICE, 12.0, 10.0)


# =============================================================================================== 04 DISH FARM
def d04(k, key, tower_):
    [curb(k, *q) for q in ((-13.5, -172, 12.5, -171.72), (12.22, -171.72, 12.5, -160), (-13.5, -171.7, -13.22, -169.0))]; [curb(k, *q, 1.2) for q in ((-13.5, -160, -13.22, -150), (12.22, -160, 12.5, -150))]; [curb(k, *q, 2.4) for q in ((-13.5, -150, -13.22, -142), (12.22, -150, 12.5, -142), (-13.22, -142.28, -1.8, -142), (1.8, -142.28, 12.22, -142))]
    for i, (x, z, y) in enumerate(tower_):
        beacon(k, (x + 1.1, y + 0.22, z + 1.1), 0.12, 5.0, 6.0); k.lamp((x, y - 1.2, z), (TURQ, SODIUM)[i % 2], 13.0, 8.0); k.glow(octa((x, y - 0.42, z), 0.13), (TURQ, SODIUM)[i % 2], 1.4); k.halo((x, y - 0.42, z), 0.8, (TURQ, SODIUM)[i % 2], 0.4)
    for x, y, z, a, c in ((-1.6, 1.2, -150.45, 180, "meter:0"), (2.3, 1.2, -150.45, 180, "meter:1"), (-4.4, 1.2, -150.45, 180, "meter:1")):
        with k.here(x, z, a, y):                                             # consoles against the upper step
            k.T("steel", mf.box(1.7, 1.15, 0.6), "#5a5a98"); k.card(c, (0, 0.62, 0.30), (0, 0, 1), 1.6, 0.8); k.block((0, 0.58, 0), (1.7, 1.15, 0.6), "metal console"); k.glow(mf.box(1.2, 0.05, 0.05).move(0, 1.17, 0.2), TURQ, 1.2)
    g = np.random.default_rng(4)
    for a, b in (((-6, -156), (-1.6, -150.6)), ((5, -156), (2.3, -150.6)), ((0, -154.5), (-0.6, -150.6)), ((2.0, -163), (0.2, -160.2)), ((8.5, -165), (4.6, -160.2)), ((-9.5, -146.4), (-4.4, -149.8)), ((9.5, -146.4), (4.0, -149.8)), ((0, -147), (0.4, -149.8))):
        y = 0 if a[1] < -160 else 1.2 if a[1] < -150 else 2.4; m = ((a[0] + b[0]) / 2 + g.uniform(-0.8, 0.8), (a[1] + b[1]) / 2 + g.uniform(-0.5, 0.5)); [k.P(rod((p[0], y + 0.025, p[1]), (q[0], y + 0.025, q[1]), 0.03), ("#2b2734", "#c03a5a")[int(g.integers(0, 2))]) for p, q in ((a, m), (m, b))]
    k.card("mural", (-0.5, 0.6, -160.0), (0, 0, -1), 2.3, 1.15); k.paint("g_eyes", (11.0, 0.62, -160.0), (0, 0, -1), 0.8); k.paint("g_bolt", (-11.6, 0.6, -160.0), (0, 0, -1), 1.0, 12); k.paint("g_mouth", (11.4, 1.8, -150.0), (0, 0, -1), 1.05)
    loft(k, -12.3, -163.0, 0, 165, 1.8); lantern(k, -12.9, -171.3, 0, 3.2, SODIUM, 24.0, 12.0); horn(k, -12.9, -171.3, 2.4, 30, 0.42, "#e8a03a", "#5a8af0"); lantern(k, 11.8, -161.0, 0, 3.4, SODIUM, 26.0, 13.0); lantern(k, -12.9, -150.6, 1.2, 3.2, SODIUM, 22.0, 12.0); lantern(k, 11.9, -143.0, 2.4, 3.2, SODIUM, 24.0, 12.0); horn(k, 11.9, -143.0, 4.7, 225, 0.42, "#d8d0f0", PINK); lantern(k, -2.4, -142.7, 2.4, 2.9, SODIUM, 16.0, 9.0)
    cowl(k, 12.0, -147.6, 2.4, 0.9); cowl(k, -12.8, -145.4, 2.4, 1.1); antenna(k, 4.6, -142.6, 2.4, 5.0, 35); [puddle(k, x, z, y, r, 20 + i) for i, (x, y, z, r) in enumerate(((-3.6, 0, -166.6, 1.8), (6.0, 0, -167.6, 1.5), (3.6, 1.2, -155.0, 1.3), (3.0, 2.4, -144.8, 1.1)))]; k.lamp((-4, 7, -165), TURQ, 26.0, 14.0); k.lamp((4, 9, -154), TURQ, 30.0, 15.0); k.lamp((-4, 9, -147), ICE, 20.0, 13.0)


# =============================================================================================== 05 THE LONG WAY
def d05(k, key, isles, drafts, lifts, pylons):
    Y = "#ff8a3a"
    for s in (-1, 1):                                                        # the arm of a crane
        k.T("mustard", mf.beam((s * 3.9, -1.9, -141.5), (s * 2.9, -1.0, -130.6), 0.22, 0.22), Y); k.T("mustard", mf.beam((s * 3.95, -0.3, -141.5), (s * 3.95, -0.3, -130.8), 0.26, 0.26), Y); [k.T("mustard", rod((s * 3.95, -0.3, z), (s * (3.9 - 0.092 * (z + 141.5) - 0.1), -1.85 + 0.08 * (z + 141.5), z + 1.1), 0.07), Y) for z in np.arange(-141.3, -131.5, 1.3)]
        k.T("mustard", mf.box(0.16, 3.4, 0.16).move(s * 3.8, 0, -134.2), Y); k.block((s * 3.8, 1.7, -134.2), (0.18, 3.4, 0.18), "metal post"); beacon(k, (s * 3.8, 3.52, -134.2), 0.14, 7.0, 8.0)
    k.T("mustard", mf.beam((-3.8, 3.35, -134.2), (3.8, 3.35, -134.2), 0.16, 0.16), Y); k.bulbs((-3.8, 3.3, -134.2), (3.8, 3.3, -134.2), 7, "#ffd08a", 0.35, 3.5, 8.0, 2); pennants(k, (-3.8, 3.2, -134.25), (3.8, 3.2, -134.25), 11, 0.9)
    puddle(k, 1.7, -137.9, 0, 1.2, 40); puddle(k, -2.2, -134.6, 0, 0.8, 41); k.paint("c_stripes", (0, 0.014, -131.35), (0, 1, 0), 0.5, 0, aspect=14.0, up=(0, 0, 1)); k.paint("c_chev", (0, 0.014, -133.4), (0, 1, 0), 1.5, 90, up=(0, 0, 1)); k.T("black", rod((0, -0.6, -130.9), (0, -7.0, -130.9), 0.035)); k.T("mustard", mf.box(0.8, 0.9, 0.5).move(0, -7.9, -130.9), Y); k.T("iron", mf.torus(0.42, 0.10, 10, 5).rotate(x=90).move(0, -8.3, -130.9))
    lantern(k, -3.55, -141.0, 0, 3.0, SODIUM, 20.0, 11.0, solid=False); horn(k, -3.55, -141.0, 2.3, 35, 0.42, "#e8a03a", "#a070ff"); k.lamp((2.5, 3.0, -137), SODIUM, 13.0, 9.0); k.lamp((-2, 4.0, -132.5), ICE, 14.0, 10.0); k.tourcase(1.3, 0.75, 0.7, 0, -3.1, 0, -139.0, 90)
    for i, (x, y, z, _) in enumerate(drafts):                                # chimneys of a laundry: warm wind comes out
        r = 4.0; t = -19.8; k.mass(x - r, t, z - r, x + r, y - 0.5, z + r, ("brick", "#d888a0"), ("tar", "#7a70b0"), name="metal grate", step=2.5); k.T("steel", mf.cylinder(3.1, 0.5, 18, False).move(x, y - 0.5, z), "#f0a04a"); k.round_card("fan", (x, y + 0.004, z), (0, 1, 0), 3.0, 18, up=(0, 0, 1)); k.glow(mf.torus(3.12, 0.07, 18, 4).move(x, y + 0.02, z), "#ffb04a", 1.3); k.lamp((x, y + 1.2, z), "#ff9a4a", 34.0, 12.0); k.light_beam((x, y, z), (x, y + 13, z), 2.6, 3.4, "#ffc88a", 0.16)
    race05(k, lifts, pylons)
    for i, (x, z, y, w) in enumerate(isles):
        h = w / 2; [curb(k, *q, y, 0.28) for q in ((x - h, z - h, x + h, z - h + 0.25), (x - h, z + h - 0.25, x + h, z + h), (x - h, z - h + 0.25, x - h + 0.25, z + h - 0.25), (x + h - 0.25, z - h + 0.25, x + h, z + h - 0.25))]; loft(k, x + (2.9 if i else -2.9), z + 1.0, y, 270 if i else 90, 1.8); ac(k, x + (-0.4 if i else 2.4), z - (3.2 if i else 3.0), y, 0); cowl(k, x + 1.0, z + 3.3, y, 1.0); lantern(k, x - 3.4 * (1 if i else -1), z + 3.4, y, 3.0, (TURQ, PINK)[i], 24.0, 13.0, solid=False); k.lamp((x, y + 4, z), SODIUM, 16.0, 12.0); k.paint("c_ring", (x, y + 0.014, z - 0.6), (0, 1, 0), 2.4, 0, up=(0, 0, 1))
    y = 5.0; [curb(k, *q, y, 0.32, ("tin", "#6a6ab0")) for q in ((1.0, -31.78, 20, -31.5), (19.72, -36.6, 20, -31.78), (19.72, -43.5, 20, -39.4))]; [k.glow(mf.box(0.9, 0.03, 0.14).move(x, y + 0.004, -43.2), GOLD, 1.3) for x in np.arange(2.2, 19.6, 1.9)]; [k.glow(mf.box(0.14, 0.03, 0.9).move(1.25, y + 0.004, z), GOLD, 1.3) for z in np.arange(-42.4, -32, 1.9)]
    k.paint("c_ring", (9.0, y + 0.014, -38.6), (0, 1, 0), 4.6, 45, up=(0, 0, 1)); k.paint("c_chev", (15.2, y + 0.014, -38.0), (0, 1, 0), 1.4, 0, up=(0, 0, 1)); lantern(k, 1.7, -32.2, y, 3.4, PINK, 22.0, 12.0); lantern(k, 19.3, -43.0, y, 3.4, TURQ, 22.0, 12.0); lantern(k, 12.0, -32.1, y, 3.2, SODIUM, 24.0, 12.0); k.lamp((9, y + 5, -40), SODIUM, 22.0, 13.0); ac(k, 8.4, -32.3, y, 180)
    with k.here(5.2, -32.2, 200, y):                                         # a sock that shows the wind
        k.T("iron", rod((0, 0, 0), (0, 3.6, 0), 0.04)); [k.P(mf.lathe([(0.34 - 0.05 * i, 0.0), (0.29 - 0.05 * i, 0.5)], 9, cap_ends=False).rotate(x=98).move(0, 3.45 - 0.07 * i, 0.5 * i), (RED, WHITE)[i % 2]) for i in range(5)]
    [k.T("iron", mf.beam((x, 4.6, -33), (x - 5, -4, -31.6), 0.3, 0.3), "#5a5490") for x in (5, 11, 17)]
    for a, z in ((-16, -118), (16, -118), (-17, -88), (17, -92), (-17, -52), (18, -66)):
        k.lamp((a, 6, z), (ICE, SODIUM)[int(abs(z)) % 2], 30.0, 20.0)


def race05(k, lifts, pylons):
    """Level 0: the lap. Four more warm chimneys and a striped post in the middle of each bend."""
    for x, y, z, _ in lifts:
        k.mass(x - 3.2, -19.8, z - 3.2, x + 3.2, y - 0.5, z + 3.2, ("brick", "#d888a0"), ("tar", "#7a70b0"), name="metal grate", step=2.5); k.T("steel", mf.cylinder(2.5, 0.5, 16, False).move(x, y - 0.5, z), "#f0a04a"); k.round_card("fan", (x, y + 0.004, z), (0, 1, 0), 2.4, 16, up=(0, 0, 1)); k.glow(mf.torus(2.52, 0.07, 16, 4).move(x, y + 0.02, z), "#ffb04a", 1.3); k.lamp((x, y + 1.2, z), "#ff9a4a", 30.0, 12.0); k.light_beam((x, y, z), (x, y + 13, z), 2.0, 2.8, "#ffc88a", 0.16)
    for x, z in pylons:
        bands(k, x, z, -19.8, 9.0, 1.4, 3.6, 0.08, True); beacon(k, (x, 9.6, z), 0.3, 20.0, 12.0)
    for a, z in ((-50, -118), (-50, -88), (-50, -52), (-28, -78)):
        k.lamp((a, 6, z), (ICE, SODIUM)[int(abs(z)) % 2], 30.0, 20.0)
    for (cx, cz), A in (((-16, -104), ((122, 0.5), (183, 5.0), (216, 7.0), (246, 8.0))), ((-16, -66), ((292, 3.5), (326, 6.0), (356, 9.0), (24, 10.0)))):        # signs on the outside of both bends, turned to whoever comes
        for i, (a, y) in enumerate(A):
            P = lambda q, r: np.array([cx + r * math.sin(math.radians(q)), cz + r * math.cos(math.radians(q))]); p, q = P(a, 37.0), P(a - 42, 28.0); turnsign(k, p[0], y - 0.6, p[1], math.degrees(math.atan2(*(q - p))), (PINK, GOLD)[i % 2], ("ad_cat", "ad_soda", "ad_grin", "ad_pigeon")[(i + (cz > -80)) % 4])                # noqa: E731
    y = 5.0; W, D = [(6.8 + 0.4 * i, -43.05 + 0.24 * j, 7.2 + 0.4 * i, -42.81 + 0.24 * j) for i in range(24) for j in range(2) if (i + j) % 2 == 0], [(6.8 + 0.4 * i, -43.05 + 0.24 * j, 7.2 + 0.4 * i, -42.81 + 0.24 * j) for i in range(24) for j in range(2) if (i + j) % 2]; k.P(tiles(W, (0, y + 0.012, 0)), "#fff6e8"); k.P(tiles(D, (0, y + 0.012, 0)), "#1c1838")                                     # the line, four places, a banner over it
    [k.P(tiles(((x - 0.62, -42.62, x + 0.62, -42.54), (x - 0.62, -42.54, x - 0.54, -41.6), (x + 0.54, -42.54, x + 0.62, -41.6)), (0, y + 0.013, 0)), GOLD) for x in (8.3, 10.5, 12.7, 14.9)]
    for x in (6.3, 16.9):
        k.truss((x, y, -42.93), (x, y + 5.1, -42.93), 0.36, "steel", "#8a7ae0"); k.block((x, y + 2.5, -42.93), (0.4, 5.0, 0.4), "metal post"); beacon(k, (x, y + 5.3, -42.93), 0.16, 8.0, 8.0, GOLD)
    k.T("black", mf.box(10.3, 1.14, 0.12).move(11.6, y + 3.75, -42.93)); B = [(6.6 + 0.5 * i, y + 3.82 + 0.5 * j, 7.1 + 0.5 * i, y + 4.32 + 0.5 * j) for i in range(20) for j in range(2) if (i + j) % 2 == 0 and not 7 <= i <= 12]
    for z, u in ((-42.86, 1), (-43.0, -1)):                                  # squares at both ends, arrows in the middle
        k.glow(tiles(B if u < 0 else [(-c, b, -a, d) for a, b, c, d in B], (0, 0, z), (-u, 0, 0) if u > 0 else (1, 0, 0), (0, 1, 0)), "#fff0d8", 0.95); k.glow(quads([((c + s * 0.40, y + 3.90, z + u * 0.02), (c + s * 0.40, y + 4.22, z + u * 0.02), (c, y + 4.72, z + u * 0.02), (c, y + 4.40, z + u * 0.02)) for c in (10.6, 11.6, 12.6) for s in (-1, 1)], (0, 0, u)), PINK, 1.2)
    k.lamp((11.6, y + 3.4, -41.6), WARM, 16.0, 8.0); k.bulbs((6.3, y + 3.7, -42.8), (16.9, y + 3.7, -42.8), 14, "#ffd08a", 0.12, 3.0, 6.0, 4)


# =============================================================================================== 06 HAIL ROOM: winter lives on this deck
def d06(k, key):
    x0, z0, x1, z1 = 20.5, -57, 42.5, -33; frost = lambda *q: curb(k, *q[:4], q[4] if len(q) > 4 else 0.0, 0.36, ("tin", "#8a9ae0"), ("snow", "#f4faff"), "stone curb")                                                  # noqa: E731
    frost(x0, z0, 36, z0 + 0.3); frost(x0, z1 - 0.3, 36, z1); frost(x0, z0 + 0.3, x0 + 0.3, -40.4); frost(x0, -35.6, x0 + 0.3, z1 - 0.3); frost(36, z0, x1, z0 + 0.3, 3.0); frost(36, z1 - 0.3, x1, z1, 3.0); frost(x1 - 0.3, z0 + 0.3, x1, -40.4, 3.0)
    g = np.random.default_rng(6)
    for i in range(9):                                                       # ice hangs from the step
        z = z0 + 1.5 + 2.6 * i; k.paint("c_ice", (35.98, 2.55, z), (-1, 0, 0), 0.95 * g.uniform(0.8, 1.1), aspect=2.6)
    [k.paint("c_ice", (24.38, 1.86, z), (-1, 0, 0), 0.6) for z in (-44.9, -43.4, -41.9, -40.4, -38.9, -37.4)]; [k.paint("c_ice", (24.92, 1.86, z), (1, 0, 0), 0.6) for z in (-45.2, -42.6, -40.0, -37.4)]
    for x, z, n, s in ((35.97, -54.6, (-1, 0, 0), 1.1), (35.97, -46.4, (-1, 0, 0), 0.9), (35.97, -36.0, (-1, 0, 0), 1.2), (24.92, -44.0, (1, 0, 0), 0.8), (24.92, -38.0, (1, 0, 0), 0.9), (24.38, -41.0, (-1, 0, 0), 0.7), (28.0, -56.69, (0, 0, 1), 1.0), (33.0, -33.31, (0, 0, -1), 1.0), (24.0, -33.31, (0, 0, -1), 0.8)):
        k.paint("c_drift", (x, s * 0.42, z), n, s, aspect=2.4)
    for x, z, y, r in ((21.6, -56.0, 0, 1.0), (35.3, -33.9, 0, 0.9), (21.3, -34.2, 0, 1.0), (41.6, -33.9, 3, 0.8), (31.5, -56.5, 0, 0.7), (37.2, -56.6, 3, 0.6)):         # heaps nobody shovels
        k.P(mf.lathe([(r, 0.0), (r * 0.86, r * 0.32), (r * 0.5, r * 0.62), (0.0, r * 0.74)], 9, cap_ends=False).move(x, y, z), "#f4faff"); k.block((x, y + r * 0.32, z), (r * 1.3, r * 0.64, r * 1.3), "snow heap")
    [k.P(mf.sphere(float(q), 6, 4).move(float(a), float(q) * 0.7, float(b)), "#dcecff") for a, b, q in zip(g.uniform(25.6, 35.4, 34), g.uniform(-56, -34, 34), g.uniform(0.04, 0.10, 34))]
    with k.here(22.0, -54.4, 40, 0):                                         # he likes it here
        [k.P(mf.sphere(r, 12, 8).move(0, y, 0), "#f8fcff") for r, y in ((0.52, 0.42), (0.38, 1.10), (0.28, 1.62))]; k.P(mf.lathe([(0.055, 0.0), (0.0, 0.36)], 6, cap_ends=False).rotate(x=90).move(0, 1.62, 0.26), "#ff8a2a"); [k.glow(octa((s * 0.10, 1.72, 0.25), 0.035), "#17122e") for s in (-1, 1)]; k.P(mf.torus(0.31, 0.035, 14, 5).rotate(x=90).move(0, 1.62, 0), PINK); [k.P(mf.cylinder(0.12, 0.09, 10).rotate(z=90).move(s * 0.31 + 0.045, 1.62, 0), PINK) for s in (-1, 1)]; [k.T("wood", rod((s * 0.32, 1.15, 0), (s * 0.85, 1.55, 0.1), 0.025)) for s in (-1, 1)]; k.block((0, 0.9, 0), (0.8, 1.8, 0.8), "snow man")
    W = np.array([(21.4, -38.2), (22.9, -41.5), (23.3, -45.0), (22.9, -48.6), (24.0, -51.6), (26.7, -53.2)]); L = np.r_[0, np.cumsum(np.hypot(*np.diff(W, axis=0).T))]; at = lambda u: np.array([np.interp(u, L, W[:, 0]), np.interp(u, L, W[:, 1])])                  # noqa: E731
    for i, u in enumerate(np.arange(0.2, L[-1] - 0.9, 0.52)):                # somebody came along here before you
        d = unit(at(u + 0.2) - at(u - 0.2)); m = np.array([-d[1], d[0]]) * 0.13 * (-1) ** i; a = np.arange(9) * 2 * math.pi / 9
        for o, l, w in ((0.05, 0.13, 0.062), (-0.12, 0.06, 0.05)):
            c = at(u) + m + d * o; P = np.array([(c[0] + d[0] * l * math.cos(v) - d[1] * w * math.sin(v), 0.016, c[1] + d[1] * l * math.cos(v) + d[0] * w * math.sin(v)) for v in a]); k.P(facing_up(mf.Mesh(P, np.array([(0, j, j + 1) for j in range(1, 8)]), np.tile([0, 1.0, 0], (9, 1)), np.zeros((9, 2)))), "#8496e8")
    with k.here(27.5, -53.5, 200, 0):                                        # and this is how far
        k.P(mf.lathe([(0.95, 0.0), (0.86, 0.26), (0.60, 0.50), (0.26, 0.64), (0.0, 0.66)], 11, cap_ends=False), "#f4faff"); [k.P(mf.sphere(float(q), 7, 5).move(float(r * math.cos(v)), float(h), float(r * math.sin(v))), "#c8dcff") for q, r, v, h in ((0.13, 0.62, 0.4, 0.50), (0.10, 0.80, 1.5, 0.34), (0.15, 0.50, 2.6, 0.58), (0.11, 0.98, 3.4, 0.09), (0.13, 0.75, 4.4, 0.40), (0.09, 1.05, 5.5, 0.07), (0.12, 0.35, 5.6, 0.64))]; k.block((0, 0.3, 0), (1.2, 0.6, 1.2), "snow heap")
        J = [np.array([0.10, 0.4, 0.0]), np.array([0.16, 1.12, 0.0])] + [np.array([0.16 + 0.10 - 0.10 * math.cos(v), 1.12 + 0.10 * math.sin(v), 0.0]) for v in np.linspace(0.5, 3.4, 6)]; [k.P(rod(p, q, 0.032), "#c0703a") for p, q in zip(J[:-1], J[1:])]
        k.P(mf.lathe([(0.0, 0.0), (0.34, 0.0), (0.34, 0.03), (0.21, 0.05), (0.21, 0.17), (0.12, 0.27), (0.0, 0.29)], 14, cap_ends=False).rotate(x=-16).move(-0.30, 0.60, 0.10), "#3a2a5a"); k.P(mf.lathe([(0.216, 0.055), (0.216, 0.10)], 14, cap_ends=False).rotate(x=-16).move(-0.30, 0.60, 0.10), PINK)
    for z in (-43.2, -41.53, -39.87, -38.2):                                 # a window of clear ice in the screen: from the start one sees him on his stage
        k.T("wood", mf.box(0.30, 1.27, 0.12).move(24.65, 0.75, z), "#5a44a0")
    [k.T("wood", mf.box(0.34, 0.10, 5.1).move(24.65, y, -40.7), "#5a44a0") for y in (0.72, 1.95)]
    for z, y, l in ((-42.75, 1.05, 0.55), (-42.55, 1.05, 0.80), (-40.9, 1.10, 0.62), (-39.35, 1.0, 0.75), (-39.15, 1.0, 0.45)):
        m = quads([((24.56, y, z), (24.56, y, z + 0.07), (24.56, y + l, z + 0.07 + l * 0.5), (24.56, y + l, z + l * 0.5))], (-1, 0, 0)); m.C[:] = np.float32((*rgb("#e8f4ff"), 0.34)); k.B("beam", m)
    A = np.arange(10) * math.pi / 5                                          # his stage: a star, footlights, an arch of light, curtains drawn aside
    for r, c, y in ((1.72, "#2a1a4a", 0.246), (1.52, GOLD, 0.252)):
        k.P(facing_up(mf.Mesh(np.array([(30.0, y, -45.0)] + [(30.0 - r * (1.0, 0.44)[i % 2] * math.cos(a), y, -45.0 + r * (1.0, 0.44)[i % 2] * math.sin(a)) for i, a in enumerate(A)]), np.array([(0, 1 + i, 1 + (i + 1) % 10) for i in range(10)]), np.tile([0, 1.0, 0], (11, 1)), np.zeros((11, 2)))), c)
    C = [(27.87, 0.20, -46.93), (32.13, 0.20, -46.93), (32.13, 0.20, -43.07), (27.87, 0.20, -43.07)]; [k.glow(rod(p, q, 0.045), PINK, 1.5) for p, q in zip(C, C[1:] + C[:1])]
    for i, z in enumerate((-46.3, -45.65, -44.35, -43.7)):
        k.T("black", mf.box(0.22, 0.15, 0.36).move(28.04, 0.24, z)); k.glow(mf.box(0.17, 0.02, 0.30).move(28.05, 0.392, z), (TURQ, GOLD)[i % 2], 1.4)
    for s in (-1, 1):
        z = -45 + 1.72 * s; k.T("mustard", mf.box(0.24, 3.0, 0.24).move(31.9, 0.24, z), "#ffb03a"); k.block((31.9, 1.7, z), (0.34, 2.9, 0.34), "metal post"); k.T("mustard", mf.box(0.40, 0.14, 0.40).move(31.9, 3.24, z), "#ffb03a")
        for i, (r, d) in enumerate(((0.15, 0.24), (0.14, 0.46), (0.12, 0.65))):                                                                       # cloth, gathered by a cord
            k.P(mf.lathe([(r * 1.25, 0.0), (r * 1.05, 0.7), (r * 0.55, 1.05), (r * 1.1, 1.5), (r * 1.35, 2.85)], 7, cap_ends=False).move(31.92, 0.25, z - s * d * 0.8), ("#e8386a", "#b8245a", "#e8386a")[i])
        k.P(mf.torus(0.22, 0.045, 10, 4).move(31.92, 1.30, z - s * 0.30), GOLD)
    k.T("mustard", mf.box(0.26, 0.24, 3.7).move(31.9, 3.10, -45.0), "#ffb03a"); [k.P(mf.cylinder(0.30, 0.07, 14).rotate(z=90).move(31.80, 3.10, -45 + d), ("#e8386a", "#b8245a")[i % 2]) for i, d in enumerate(np.linspace(-1.38, 1.38, 6))]
    V = [np.array([31.86, 3.42 + 1.05 * math.sin(a), -45.0 - 1.72 * math.cos(a)]) for a in np.linspace(0, math.pi, 13)]; [k.glow(rod(p, q, 0.05), PINK, 1.55) for p, q in zip(V, V[1:])]; V = [np.array([31.86, 3.42 + 0.78 * math.sin(a), -45.0 - 1.38 * math.cos(a)]) for a in np.linspace(0, math.pi, 13)]; [k.glow(rod(p, q, 0.035), TURQ, 1.5) for p, q in zip(V, V[1:])]
    [k.glow(octa((31.84, 3.42 + 1.27 * math.sin(a), -45.0 - 1.98 * math.cos(a)), 0.095), GOLD, 1.5) for a in np.linspace(0.12, math.pi - 0.12, 11)]; k.paint("g_note", (31.80, 3.86, -45.0), (-1, 0, 0), 0.75); k.lamp((30.2, 3.1, -45), "#ffb0d8", 16.0, 6.0); k.lamp((28.2, 1.0, -45), GOLD, 5.0, 4.0)
    for z, y in ((-52.0, 1.5), (-39.0, 1.5)):                                # small cannons asleep in the wall
        k.round_card("snowfan", (35.94, y, z), (-1, 0, 0), 0.92, 20); k.T("mustard", mf.torus(0.95, 0.09, 20, 5).rotate(z=90).move(35.96, y, z), "#ff8a2a")
    for x, z, y, c, p in ((20.95, -56.5, 0, ICE, 24), (20.95, -33.5, 0, SODIUM, 15), (42.0, -56.5, 3, ICE, 22), (42.0, -33.5, 3, SODIUM, 18), (35.4, -56.5, 0, SODIUM, 14)):
        lantern(k, x, z, y, 3.3, c, float(p), 12.0)
    k.cage_lamp((24.37, 1.7, -43.9), (-1, 0, 0), SODIUM, 11.0, 7.0, 1.2); k.cage_lamp((24.37, 1.7, -37.0), (-1, 0, 0), SODIUM, 9.0, 7.0, 1.2); k.paint("c_ring", (26.6, 0.014, -48.5), (0, 1, 0), 1.8, 90, up=(0, 0, 1)); k.paint("c_chev", (33.0, 0.014, -42.0), (0, 1, 0), 1.2, 0, up=(0, 0, 1)); k.pipe([(36.4, 3.35, -56.2), (36.4, 3.35, -34.0)], 0.14, "#6a8ae0", 3.0)
    k.lamp((29, 6.5, -45), ICE, 20.0, 15.0); k.lamp((39, 8, -45), "#e8c8ff", 17.0, 14.0); k.lamp((22.5, 3.0, -47), SODIUM, 10.0, 8.0); pennants(k, (36.2, 6.3, -56.6), (36.2, 6.3, -33.4), 26, 1.6, ("#fff4ff", "#8ab0ff", "#ff9ad0")); [k.T("iron", rod((36.2, 3.0, z), (36.2, 6.4, z), 0.05)) for z in (-56.6, -33.4)]
    k.snowy = [clump(k, x, y, z, r, ("#ffffff", "#d8dcff", "#a8a8e8"), seed=i, n=4) for i, (x, y, z, r) in enumerate(((19.2, -2.0, -47, 2.0), (44.2, 0.0, -50, 2.2), (30, -2.0, -59, 2.1), (27, -1.9, -31.4, 1.9), (40, 0.4, -31.0, 2.0)))]


# =============================================================================================== 07 THE CHASE
def d07(k, key, ups, nooks):
    hue = (SODIUM, VIOLET, PINK)
    for i, (x, z, y, a) in enumerate(ups):
        c = hue[i % 3]
        if i:
            k.glow(octa((x, y - 0.62, z), 0.16), c, 1.4); k.halo((x, y - 0.62, z), 1.0, c, 0.42); k.lamp((x, y - 0.9, z), c, 20.0, 8.0); d = unit(np.array([55.0 - x, 0, -43.5 - z])); p = np.array([x, y - 0.3, z]); [k.T("iron", rod(p + d * 1.5 + np.array([d[2], 0, -d[0]]) * s, np.array([55 - d[0] * 0.9, y - 1.6, -43.5 - d[2] * 0.9]) + np.array([d[2], 0, -d[0]]) * s * 0.6, 0.07), "#7a6ac0") for s in (-0.8, 0.8)]
            k.glow(mf.box(3.1, 0.06, 0.06).rotate(y=0).move(x, y - 0.12, z - 1.68), c, 1.2) if z - 1.7 > -55.4 else None; k.glow(mf.box(3.1, 0.06, 0.06).move(x, y - 0.12, z + 1.68), c, 1.2) if z + 1.7 < -31.6 else None
        if i < 12:
            q = ups[i + 1]; e = math.degrees(math.atan2(q[0] - x, q[1] - z)); u = np.array([math.sin(math.radians(e)), math.cos(math.radians(e))]); k.paint("c_chev", (x + u[0] * 0.55, y + 0.014, z + u[1] * 0.55), (0, 1, 0), 0.8, 90 - e, up=(0, 0, 1))
        k.lamp((x + (x - 55) * 0.05, y + 2.6, z + (z + 43.5) * 0.05), WARM if i % 2 else ICE, 9.0, 7.0)
    for i, (x, z, y) in enumerate(nooks):
        k.lamp((x, y + 1.8, z), WARM, 8.0, 6.0); k.paint("c_bird", (x, y + 0.012, z), (0, 1, 0), 0.8, 40 * i)
    for y in np.arange(4.0, 47, 8.6):
        beacon(k, (55, y, -42.35), 0.14, 6.0, 7.0); beacon(k, (55, y, -44.65), 0.14, 0)
    k.pipe([(54.3, -8, -42.3), (54.3, 48, -42.3)], 0.10, "#6a5ac0", 4.0); k.pipe([(55.9, -8, -42.35), (55.9, 48, -42.35)], 0.07, "#ff6a9a", 5.0)
    for h, a, r in ((9.5, 60, 2.2), (18.5, 200, 1.9), (31.0, 140, 2.1), (42.0, 100, 1.8)):      # ears on the mast
        with k.here(55 + 1.7 * math.sin(math.radians(a)), -43.5 + 1.7 * math.cos(math.radians(a)), a, h):
            dish(k, r * 0.62, 15.0, 0.0, foot=False)
    lantern(k, 43.6, -41.0, 0, 3.2, SODIUM, 24.0, 12.0); horn(k, 43.6, -41.0, 2.5, 50, 0.42, "#d8d0f0", "#3fc0a0"); lantern(k, 43.6, -34.9, 0, 3.2, VIOLET, 20.0, 11.0); curb(k, 43, -34.78, 50.4, -34.5, 0, 0.3, ("tin", "#8a78c8")); [k.cable((55, 47, -43.5), (x, 26, z), 1.5, 0.03, "#5a4aa0") for x, z in ((43.2, -55.2), (66.8, -55.2), (66.8, -31.8), (43.2, -31.8))]; k.lamp((55, 50.5, -34), "#ffd0a0", 26.0, 12.0)
    for i, (x, y, z, r) in enumerate(((44.5, -6.5, -53, 3.0), (64, -7.0, -36, 3.2), (52, -7.4, -49, 2.6), (60, -7.0, -52, 3.0), (47, -7.2, -44, 2.6))):
        clump(k, x, y, z, r, ("#fff0f4", "#d8bcf0", "#a084d8"), seed=i, n=4)


# =============================================================================================== 08 CLOUD NINE: a dance floor on the clouds
def d08(k, key, perches):
    cx, cz, R = 47.5, -14.0, 14.5; s = 2.2; cols = ("#f060a8", "#f0c050", "#48c0d0", "#d8c0f0")
    for i in range(-6, 7):                                                   # squares of light under your feet
        for j in range(-6, 7):
            if math.hypot((abs(i) + 0.5) * s, (abs(j) + 0.5) * s) < R - 1.4:
                x, z = cx + i * s, cz + j * s; m = mf.box(s - 0.14, 0.02, s - 0.14).move(x, 0.0, z); m = m.select(m.N[m.I[:, 0], 1] > 0.9) if hasattr(m, "select") else m; k.P(m, cols[(i * 3 + j * 5) % 4 if (i + j) % 2 else (i + 2 * j) % 4])
    ring_ = [np.array([cx + (R + 0.04) * math.sin(a), -0.16, cz + (R + 0.04) * math.cos(a)]) for a in np.arange(40) * math.pi / 20]; [k.glow(rod(p, q, 0.09), PINK, 1.35) for p, q in zip(ring_, ring_[1:] + ring_[:1])]
    P = [(cx + 15.6 * math.sin(math.radians(a)), cz + 15.6 * math.cos(math.radians(a))) for a in (15, 50, 88, 125, 195, 235, 272, 300)]
    for (x, z), (x2, z2) in zip(P, P[1:] + P[:1]):                           # poles stand in the clouds, bulbs between them
        k.T("white", rod((x, -9.5, z), (x, 4.6, z), 0.07), "#ff9ac8"); k.glow(octa((x, 4.75, z), 0.16), GOLD, 1.4); k.halo((x, 4.75, z), 0.9, GOLD, 0.4); k.bulbs((x, 4.6, z), (x2, 4.6, z2), 9, sag=1.0, power=5.0, reach=9.0, every=4, hues=("#ffd86a", "#ff7ab8", "#5fd8e0"))
    (xa, za), (xb, zb) = P[4], P[5]; yaw = math.degrees(math.atan2(-(zb - za), xb - xa)); w = math.hypot(xb - xa, zb - za); k.T("black", rod((xa, 3.3, za), (xb, 3.3, zb), 0.02))
    with k.here((xa + xb) / 2, (za + zb) / 2, yaw, 3.3):                     # washing day: the socks out of the horns
        [hang(k, (v * w, 0, 0), c, 0.95) or k.P(mf.box(0.05, 0.14, 0.05).move(v * w, -0.06, 0), "#e0a070") for v, c in ((-0.34, PINK), (-0.22, "#3fc0a0"), (-0.08, "#5a8af0"), (0.06, "#a070ff"), (0.19, "#38388c"), (0.33, PINK))]
    for i, (x, z, y) in enumerate(perches):                                  # cushions of cloud
        for a in range(0, 360, 45):
            q = 1.75 if a % 90 == 0 else 2.1; puff3(k, x + q * math.sin(math.radians(a)), y - 0.52, z + q * math.cos(math.radians(a)), (1.0, 1.18, 0.92)[a // 45 % 3], ("#fff8ee", "#ffd8d0", "#e8a8d0"), 0.62, a)
        puff3(k, x, y - 1.35, z, 2.0, ("#fff8ee", "#ffd0cc", "#d890c8"), 0.6, 1); k.lamp((x, y + 1.6, z), GOLD, 6.0, 6.0)
    for a in (35, 105, 250, 338):                                            # loudspeakers at the rim
        x, z = cx + 13.2 * math.sin(math.radians(a)), cz + 13.2 * math.cos(math.radians(a))
        with k.here(x, z, a + 180, 0):
            speaker(k, 1.3, 2.5, 0.9, 2, "#6a4a9a"); k.block((0, 1.25, 0), (1.3, 2.5, 0.9), "wood speaker"); k.lamp((0, 2.9, 1.2), (PINK, TURQ)[a % 2], 14.0, 9.0)
    for a, q in ((72, 0), (285, 1), (140, 2)):                               # shade for nobody
        x, z = cx + 12.9 * math.sin(math.radians(a)), cz + 12.9 * math.cos(math.radians(a)); k.open_umbrella((x, 2.5, z), (0.12, 1, 0.08), 1.35, q, 2.4); k.T("white", mf.cylinder(0.45, 0.10, 12).move(x, 0.72, z), "#fff0dc"); k.T("white", mf.cylinder(0.06, 0.72, 8).move(x, 0, z)); k.block((x, 0.42, z), (0.8, 0.84, 0.8), "wood table"); k.P(mf.cylinder(0.05, 0.16, 8).move(x + 0.15, 0.82, z), TURQ); k.P(mf.cylinder(0.05, 0.16, 8).move(x - 0.12, 0.82, z + 0.1), PINK)
    k.paint("c_chev", (34.5, 1.514, 0.2), (0, 1, 0), 1.0, 90, up=(0, 0, 1)); [clump(k, x, y, z, r, ("#fff8ee", "#ffd4c8", "#e4a0cc"), seed=i, n=4) for i, (x, y, z, r) in enumerate(((47.5, -6.0, -14, 7.0), (37, -3.4, -25, 3.6), (59.5, -3.4, -23, 3.6), (60, -3.4, -4, 3.4), (36.5, -3.2, -6, 3.0), (55, -2.6, -29.5, 2.4)))]
    k.lamp((47.5, 9, -14), "#ffd0a0", 24.0, 18.0); k.lamp((40, 5, -20), TURQ, 18.0, 11.0); k.lamp((55, 5, -8), PINK, 18.0, 11.0); k.lamp((34.5, 4, -1), GOLD, 12.0, 8.0); k.lamp((55, 3, -28), GOLD, 12.0, 8.0)


# =============================================================================================== 09 THE PLUG: quiet
def d09(k, key, mast, ledges):
    mx, mz = mast; x0, z0, x1, z1 = 30.5, 3.5, 38.5, 23.5; bands(k, mx, mz, 0, 31.5, 1.8, 2.1); beacon(k, (mx, 31.9, mz), 0.26, 14.0, 9.0); h = 26.0 / 6
    k.T("white", rod((mx, 31.5, mz), (mx, 32.0, mz), 0.05)); [curb(k, *q, 0, 0.35, ("planks", "#c88a70"), ("planks", "#ffd0a0"), "wood curb") for q in ((x0, z0 + 0.0, x0 + 0.2, 10.4), (x1 - 0.2, z0, x1, 10.4), (x0 + 0.2, 10.2, mx - 1.6, 10.4), (mx + 1.6, 10.2, x1 - 0.2, 10.4))]
    [curb(k, *q, 26.0, 0.35, ("planks", "#c88a70"), ("planks", "#ffd0a0"), "wood curb") for q in ((x1 - 0.2, mz + 0.9, x1, 21), (x0, 20.8, x1 - 0.2, 21), (x0, 14.4, x0 + 0.2, 20.8))]
    a = np.linspace(0, 6 * math.pi, 46); r = np.linspace(0.75, 0.40, 46); C = [np.array([33.4 + q * math.cos(v), 0.05 + 0.0016 * i, 8.6 + q * math.sin(v)]) for i, (q, v) in enumerate(zip(r, a))]; [k.P(rod(p, q, 0.045), PINK) for p, q in zip(C[:-1], C[1:])]; [k.P(rod(p, q, 0.045), PINK) for p, q in zip(((33.4 + 0.75, 0.05, 8.6), (35.3, 0.05, 9.4), (35.35, 0.05, 12.5), (35.35, 4.0, 12.55), (35.3, 14, 12.55), (35.35, 25.8, 12.55)), ((35.3, 0.05, 9.4), (35.35, 0.05, 12.5), (35.35, 4.0, 12.55), (35.3, 14, 12.55), (35.35, 25.8, 12.55), (35.35, 26.9, 14.38)))]
    k.T("steel", mf.box(1.15, 1.5, 0.10).move(mx, 26.62, mz + 0.90), "#5a4a9a"); k.card("meter:1", (mx, 27.92, mz + 0.95), (0, 0, 1), 1.0, 0.36); k.neon([(mx - 0.62, 26.55, mz + 0.95), (mx + 0.62, 26.55, mz + 0.95), (mx + 0.62, 28.2, mz + 0.95), (mx - 0.62, 28.2, mz + 0.95)], GOLD, 5.0, 6.0, (0, 0, 1), True)
    with k.here(37.6, 7.0, 270, 0):                                          # a bench, a radio, somebody's tea
        k.T("wood", mf.box(1.7, 0.08, 0.45).move(0, 0.44, 0), "#e0a070"); [k.T("wood", mf.box(0.10, 0.44, 0.40).move(s * 0.7, 0, 0)) for s in (-1, 1)]; k.boxed(0.46, 0.34, 0.22, "radio", 0.4, 0.52, 0); k.P(mf.cylinder(0.05, 0.10, 8).move(-0.25, 0.52, 0.05), WHITE); k.block((0, 0.45, 0), (1.7, 0.9, 0.45), "wood bench")
    for x, z, y, c in ((30.95, 4.0, 0, PINK), (31.0, 9.9, 0, GOLD), (38.0, 9.9, 0, PINK), (37.9, 20.3, 26, GOLD), (31.0, 20.3, 26, PINK), (38.0, 15.0, 26, PINK)):              # flowers in paint pots
        k.T("rust", mf.lathe([(0.18, 0.0), (0.24, 0.36)], 9, cap_ends=False).move(x, y, z), "#d8704a"); g = np.random.default_rng(int(x * 10)); [k.P(rod((x, y + 0.3, z), (x + u, y + 0.62 + w, z + v), 0.012), "#3f9a6a") or k.glow(octa((x + u, y + 0.64 + w, z + v), 0.075), c, 0.95) for u, v, w in g.uniform(-0.17, 0.17, (5, 3))]
    for i, (p, q) in enumerate(ledges):
        x, z, y = mx + p * 1.0, mz + q * 1.0, h * (i + 1); k.lamp((x + p * 0.2, y - 0.9, z + q * 0.2), (GOLD, PINK)[i % 2], 9.0, 6.0); k.glow(octa((x, y - 0.36, z), 0.10), (GOLD, PINK)[i % 2], 1.3); k.halo((x, y - 0.36, z), 0.6, (GOLD, PINK)[i % 2], 0.4); i < 5 and [k.T("iron", rod((x + s * (0.9 if q else 0), y - 0.2, z + s * (0.9 if p else 0)), (mx + p * 0.42 + s * (0.6 if q else 0), y - 1.6, mz + q * 0.42 + s * (0.6 if p else 0)), 0.05), "#b06a9a") for s in (-1, 1)]
    [horn(k, mx + 0.95 * math.sin(math.radians(a)), mz + 0.95 * math.cos(math.radians(a)), 30.1, a, 0.62, c) for a, c in ((0, "#ffd86a"), (90, "#ff9ac8"), (180, "#8fe0e0"), (270, "#ffb070"))]
    k.paint("c_ring", (mx, 0.014, 11.6), (0, 1, 0), 1.3, 0, up=(0, 0, 1)); k.bulbs((x0 + 0.3, 29.6, 20.6), (x1 - 0.3, 29.6, 20.6), 8, "#ffd08a", 0.5, 4.0, 7.0, 3); [k.T("white", rod((x, 26, 20.65), (x, 29.7, 20.65), 0.05), "#e8a0a8") for x in (x0 + 0.3, x1 - 0.3)]; lantern(k, 38.1, 4.0, 0, 3.0, GOLD, 18.0, 10.0, solid=False); lantern(k, 30.9, 14.9, 26, 2.8, PINK, 14.0, 9.0, solid=False); k.lamp((34.5, 29.0, 17.5), "#ffd8b0", 16.0, 9.0)
    [clump(k, x, y, z, r, ("#fff8ee", "#ffd4c8", "#e4a0cc"), seed=i, n=4) for i, (x, y, z, r) in enumerate(((33, -2.0, 7, 3.0), (37, -2.2, 14, 2.6), (31, -3.0, 19, 3.0)))]


# =============================================================================================== 10 THE HEADLINER
def d10(k, key, stacks, roofs):
    R = 20.0; at = lambda a, r, y=0.0: np.array([r * math.sin(math.radians(a)), y, r * math.cos(math.radians(a))])                                                                               # noqa: E731
    bands(k, 0, 0, 0, 24, 1.8, 2.4); beacon(k, (0, 24.6, 0), 0.5, 30.0, 14.0); [k.glow(octa((s * 0.95, y, t * 0.95), 0.10), GOLD, 1.4) for y in np.arange(2.4, 24, 2.4) for s in (-1, 1) for t in (-1, 1)]
    for y, a, r in ((9.5, 40, 1.5), (13.0, 170, 1.3), (16.5, 290, 1.5)):
        with k.here(*at(a, 1.35)[[0, 2]], a, y):
            dish(k, r, 12.0, 0.0, foot=False)
    P = [at(a, R + 0.03, -0.12) for a in np.arange(56) * 360 / 56]; [k.glow(rod(p, q, 0.10), PINK, 1.35) for p, q in zip(P, P[1:] + P[:1])]; P = [at(a, R + 0.03, -0.85) for a in np.arange(56) * 360 / 56]; [k.glow(rod(p, q, 0.06), TURQ, 1.3) for p, q in zip(P, P[1:] + P[:1])]
    for a in np.arange(0, 360, 15):                                          # footlights
        if not 48 < a < 68:
            p = at(a, R - 0.45); k.T("black", mf.box(0.42, 0.16, 0.30).rotate(y=a).move(*p)); k.glow(mf.box(0.34, 0.03, 0.22).rotate(y=a).move(*(p + [0, 0.155, 0])), (GOLD, PINK, TURQ)[int(a / 15) % 3], 1.35); int(a / 15) % 2 and k.lamp(p + [0, 0.5, 0], (GOLD, PINK, TURQ)[int(a / 15) % 3], 7.0, 6.0)
    for i, (r, a, y) in enumerate(stacks):
        with k.here(*at(a, r)[[0, 2]], a + 180, 0):                          # the fronts of the loudspeakers
            n = max(1, int(round(y / 2.0))); s = min(2.5, y / n * 0.94); [k.round_card("cone", (0, y * (j + 0.5) / n, 1.33), (0, 0, 1), s / 2, 20) for j in range(n)]; [k.neon([(-1.42, 0.1, 1.3), (-1.42, y - 0.05, 1.3), (1.42, y - 0.05, 1.3), (1.42, 0.1, 1.3)], (PINK, TURQ, GOLD)[i % 3], 0, 0)]; k.lamp((0, y * 0.6, 3.2), (PINK, TURQ, GOLD)[i % 3], 26.0, 11.0); [k.card("cone", (e * 1.4, y - 1.2, 0), (e, 0, 0), 1.6, 1.6) for e in (-1, 1)]; back(k, 2.6, y, -1.312, i)
    for r_, w, c in ((5.4, 0.16, "#ffd86a"), (11.8, 0.16, "#5fd8e0"), (17.0, 0.12, "#ff7ab8")):                                                      # rings painted on the boards
        Q = np.arange(48) * 7.5; m = np.array([[at(a, r_ - w, 0.012), at(a, r_ + w, 0.012)] for a in Q]).reshape(-1, 3); I = np.array([t for i in range(48) if i % 8 != 7 for e in [((i + 1) % 48) * 2] for t in ((2 * i, 2 * i + 1, e + 1), (2 * i, e + 1, e))]); k.P(mf.Mesh(m, I, np.tile([0, 1.0, 0], (len(m), 1)), np.zeros((len(m), 2))), c)
    M = k.rooms["10"].marks
    for i, c in enumerate((VIOLET, PINK, GOLD)):                             # a pool of light before each of the three posters: one step from here one touches it
        m = M["poster%d" % (i + 1)]; f = np.array([math.sin(math.radians(m["yaw"])), 0, math.cos(math.radians(m["yaw"]))]); p = np.array([m["x"], 0.0, m["z"]]); k.lamp(p + f * 1.1 + [0, 2.5, 0], c, 11.0, 4.5); k.glow(mf.torus(0.42, 0.022, 24, 3).move(*(p + f * 0.95 + [0, 0.022, 0])), c, 1.3)
    m = M["buttonstand"]; k.glow(mf.torus(0.46, 0.025, 24, 3).move(m["x"], 0.022, m["z"]), RED, 1.4); k.lamp((m["x"], 2.0, m["z"]), RED, 6.0, 4.0)
    g = np.random.default_rng(10)
    for (r, a, y) in stacks:                                                 # cables to the mast
        p = at(a, r - 1.6, 0.03); q = at(a + 14, 9.5, 0.03); e = at(a, 1.5, 0.03); [k.P(rod(u, v, 0.045), ("#2b2734", "#c03a6a", "#3a4a9a")[int(g.integers(0, 3))]) for u, v in ((p, q), (q, e))]
    for i, (x, z, a) in enumerate(roofs):                                    # they came to hear him
        with k.here(x, z, a + 180, -5.0):
            for s, zz, c in ((-1, -0.7, 0), (1, -0.9, 0)):
                k.card("crowd:0", (s * 2.0, 1.22, zz), (0, 0, 1), 4.0, 2.5)
            k.card("crowd:0", (0, 3.4 + 0.92, -2.4), (0, 0, 1), 6.8, 1.9 * 1.3, tint=(0.92, 0.85, 1.0)); [k.glow(octa((s * 3.7, 3.6, -1.8), 0.14), (GOLD, PINK)[i % 2], 1.4) for s in (-1, 1)]; k.lamp((0, 2.6, 1.0), (GOLD, PINK, TURQ)[i % 3], 22.0, 10.0); curb(k, -4.0, 3.72, 4.0, 4.0, 0, 0.3); cowl(k, 3.3, -3.4, 3.4, 0.9); antenna(k, -3.3, -3.2, 3.4, 3.4, 40)
            clump(k, 0, -4.4, 0, 6.6, ("#fff8ea", "#ffd4cc", "#e8a0cc"), seed=i, n=5)
    for i, a in enumerate((0, 90, 130, 180, 226, 270, 314)):
        p, q = at(a, 0.95, 21.0), at(a + 8, 21.5, 5.0); pennants(k, p, q, 20, 2.2, size=0.5) if i % 2 == 0 else k.bulbs(p, q, 14, "#ffd08a", 2.0, 4.0, 9.0, 4)
    [k.tourcase(1.3, 0.75, 0.75, q, *at(a, 18.4, 0), a + 90) for a, q in ((38, 0), (112, 1), (140, 0), (322, 1))]; k.paint("c_chev", (21.5, -0.006, 13.0), (0, 1, 0), 1.6, 180, up=(0, 0, 1)); [curb(k, 20.6, z - 0.12, 29.6, z + 0.12, -0.02, 0.32, ("tin", "#8a5aa8")) for z in (10.42, 15.58)]
    for i, (a, c, to) in enumerate(((130, TURQ, 300), (228, PINK, 60), (315, GOLD, 150), (45, PINK, 230), (270, TURQ, 100))):      # light towers behind the rim
        p = at(a, R + 0.75, -1.0); k.truss(p, p + [0, 10.5, 0], 0.5, "steel", "#8a7ae0"); q = p + [0, 10.6, 0]; k.T("steel", mf.box(2.6, 0.16, 0.5).rotate(y=a).move(*q), "#8a7ae0"); u = unit([math.cos(math.radians(a)), 0, -math.sin(math.radians(a))])
        for j, s in enumerate((-0.95, 0.0, 0.95)):
            k.flood(q + u * s + [0, -0.35, 0] - at(a, 0.35), at(to + 40 * (j - 1), 9.0), (c, GOLD, c)[j], 16.0, 24.0, 24.0, 0.42, 0.30, 0.13)
        beacon(k, q + [0, 0.45, 0], 0.14, 0)
    k.lamp((0, 8, 0), "#ffd8b0", 46.0, 17.0); [k.lamp(at(a, 11, 7.0), c, 30.0, 13.0) for a, c in ((45, GOLD), (135, PINK), (225, TURQ), (315, VIOLET))]
    [clump(k, *at(a, r, y), s, ("#fff8ea", "#ffd4cc", "#e8a0cc"), seed=i, n=5) for i, (a, r, y, s) in enumerate(((20, 24, -4.6, 4.5), (62, 27, -5.0, 4.0), (108, 26, -4.8, 4.4), (156, 26, -4.8, 4.2), (203, 27, -4.6, 4.2), (248, 26, -4.8, 4.4), (292, 27, -4.8, 4.2), (338, 26, -4.6, 4.4)))]
