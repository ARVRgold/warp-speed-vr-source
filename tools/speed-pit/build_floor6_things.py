"""build_floor6_things - the furniture of SPACE BAR: lamps, seats, amplifiers, regulars, lilies with horns, ribs of glass domes. Every function draws in the coordinates of k.here."""
import math

import numpy as np

import pitkit as pk
from build_floor5_life import curve3, flat_, hose, onto, smoothed, tinted  # noqa: F401
from pitkit import frame, mf, octa, rgb, rod, unit, unit_rows  # noqa: F401

ORANGE, CREAM, BROWN, AMBER, RUST, TEAL, PINK, PLUM, CHROME, GRAB, WEAK = "#f07a28", "#fff0d2", "#7a3f2a", "#ffb03a", "#b8452a", "#2fc0b0", "#ff7a9a", "#6a2f5a", "#d4dcec", "#ffd21e", "#ff3a2a"
WARM = (ORANGE, CREAM, RUST, AMBER)


def lathe(k, prof, p=(0, 0, 0), tint=CREAM, seg=14, style="white", M=None, caps=False):
    m = mf.lathe(prof, seg, cap_ends=caps); m = m if M is None else m.transform(M); k.T(style, m.move(*p), tint)


def turn(p, up):
    """A frame whose y axis is `up`."""
    u = unit(np.asarray(up, float)); s = unit(np.cross(u, [0.31, 0.2, 0.93])); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = s, u, np.cross(s, u), p; return M


# =============================================================================================== light
def globe(k, p, r=0.22, color="#ffd8a0", power=8.0, reach=10.0, top=None, cap=ORANGE, halo=0.3):
    """A glowing ball in a plastic cup; top: the point it hangs from (or stands on)."""
    p = np.asarray(p, float); k.glow(mf.sphere(r, 12, 8).move(*p), color, 1.12)
    if top is not None:
        d = unit(np.asarray(top, float) - p); k.T("black", rod(p + d * r * 0.9, top, 0.018)); k.T("white", mf.lathe([(r * 0.92, r * 0.42), (r * 0.62, r * 0.98), (0.05, r * 1.35)], 12, cap_ends=False).transform(turn(p, d)), cap)
    halo and k.halo(p, r * 3.2, color, halo); power and k.lamp(p + (0 if top is None else -unit(np.asarray(top, float) - p) * (r + 0.12)), color, power, reach)


def sputnik(k, p, r=1.2, n=16, color="#ffd890", power=40.0, reach=16.0, top=None, seed=0):
    """A chandelier like an exploding thought: a chrome ball, spikes, a lamp on every end."""
    p = np.asarray(p, float); k.T("steel", mf.sphere(r * 0.20, 12, 8).move(*p), CHROME); i = np.arange(n) + 0.5; a, e = math.pi * (1 + 5 ** 0.5) * i + seed, np.arccos(1 - 2 * i / n); D = np.stack([np.cos(a) * np.sin(e), np.cos(e), np.sin(a) * np.sin(e)], 1)
    for j, d in enumerate(D):
        L = r * (1.0 if j % 2 else 0.74); k.T("brass", rod(p + d * r * 0.18, p + d * L, 0.014), "#ffd070"); k.glow(mf.sphere(0.085 if j % 2 else 0.06, 8, 6).move(*(p + d * L)), color, 1.2)
    top is not None and k.T("black", rod(p, top, 0.022)); k.halo(p, r * 1.5, color, 0.24); power and k.lamp(p - [0, 0.1, 0], color, power, reach)


def lava(k, x, y, z, h=0.9, q=0, power=4.0, reach=6.0, solid=True):
    """A lava lamp: two brass cones and a glass with somebody slow in it."""
    r = h * 0.17; c = ("#ff8a3a", "#ff6aa8", "#3ae0c0")[q % 3]; k.T("brass", mf.lathe([(r * 1.05, 0.0), (r * 0.62, h * 0.20), (r * 0.98, h * 0.36)], 14, cap_ends=False).move(x, y, z), "#e8b040"); g = mf.lathe([(r * 0.95, h * 0.36), (r * 0.98, h * 0.48), (r * 0.58, h * 0.86)], 14, cap_ends=False); onto(k, g.move(x, y, z), "lava:%d" % (q % 3), 2, 1); k.T("brass", mf.lathe([(r * 0.62, h * 0.86), (r * 0.40, h * 1.0), (0.0, h * 1.01)], 14, cap_ends=False).move(x, y, z), "#e8b040")
    k.halo((x, y + h * 0.6, z), h * 0.7, c, 0.34); power and k.lamp((x, y + h * 0.62, z), c, power, reach); solid and k.block((x, y + h / 2, z), (r * 1.8, h, r * 1.8), "glass lamp")


def strip(k, a, b, color="#ffd8a0", r=0.035, power=0.0, reach=6.0, n=(0, 1, 0)):
    """A thin line of light."""
    a, b = np.asarray(a, float), np.asarray(b, float); k.glow(rod(a, b, r), color, 1.15); power and k.lamp((a + b) / 2 + np.asarray(n, float) * 0.3, color, power, reach)


def disc_lamp(k, p, n, r=0.35, color="#fff0d0", power=6.0, reach=8.0, rim=ORANGE):
    """A flat round lamp on any side of a room."""
    p, n = np.asarray(p, float), unit(np.asarray(n, float)); k.T("white", mf.lathe([(r * 1.25, 0.0), (r * 1.18, 0.10), (r * 0.95, 0.12)], 16, cap_ends=False).transform(turn(p, n)), rim); k.glow(k._disc(p + n * 0.09, n, r, 16), color, 1.12); k.halo(p + n * 0.2, r * 1.7, color, 0.22, n); power and k.lamp(p + n * 0.32, color, power, reach)


# =============================================================================================== walls
def ribbon(k, path, n, w, color, off=0.02, mat="trim"):
    """A flat band of paint along a path on a wall (n looks off the wall)."""
    P = np.asarray(path, float); n = unit(np.asarray(n, float)); d = unit_rows(np.gradient(P, axis=0)); s = np.cross(d, n); A, B = P + s * w / 2 + n * off, P - s * w / 2 + n * off; m = len(P); Q = np.concatenate([A, B]); I = np.array([t for j in range(m - 1) for t in ((j, j + 1, m + j + 1), (j, m + j + 1, m + j))]); T = Q[I[0]]; I = I if np.cross(T[1] - T[0], T[2] - T[0]) @ n > 0 else I[:, ::-1]; tinted(k, mf.Mesh(Q, I, np.tile(n, (2 * m, 1)), np.zeros((2 * m, 2))), rgb(color))


def bend(pts, r=1.0, n=6):
    """A path with round corners through points of a plane."""
    P = [np.asarray(p, float) for p in pts]; out = [P[0]]
    for a, b, c in zip(P[:-2], P[1:-1], P[2:]):
        u, v = unit(a - b), unit(c - b); q = min(r, np.linalg.norm(a - b) * 0.48, np.linalg.norm(c - b) * 0.48); p0, p1 = b + u * q, b + v * q; t = np.linspace(0, 1, n)[:, None]; out += list((1 - t) ** 2 * p0 + 2 * t * (1 - t) * b + t ** 2 * p1)
    return np.array(out + [P[-1]])


def stripes(k, pts, n, cols=(RUST, ORANGE, AMBER, CREAM), w=0.30, r=1.4, off=0.02, gap=0.0):
    """Supergraphics: bands of color side by side that run along a wall and turn together. pts lie on the wall."""
    n = unit(np.asarray(n, float)); P = [np.asarray(p, float) for p in pts]
    for i, c in enumerate(cols):
        o = (i - (len(cols) - 1) / 2) * (w + gap); Q = []
        for j, p in enumerate(P):
            d0 = unit(P[j] - P[j - 1]) if j else unit(P[1] - P[0]); d1 = unit(P[j + 1] - P[j]) if j < len(P) - 1 else d0; s0, s1 = np.cross(d0, n), np.cross(d1, n); m = s0 + s1; m = m / max(m @ s0, 0.3); Q.append(p + m * o)
        ribbon(k, bend(Q, max(0.3, r + o)) if len(Q) > 2 else np.linspace(Q[0], Q[1], 7), n, w, c, off)


def port(k, p, n, r, tint=ORANGE, bolts=12, thick=0.16, inner=CREAM):
    """The frame of a round window."""
    M = turn(np.asarray(p, float), n); k.T("white", mf.lathe([(r + thick * 2.2, 0.0), (r + thick * 1.9, thick * 0.8), (r + thick * 0.8, thick), (r - 0.02, thick * 0.35), (r - 0.03, 0.0)], 36 if r > 1.5 else 22, cap_ends=False).transform(M), tint)
    for i in range(bolts):
        a = 2 * math.pi * i / bolts; k.T("steel", octa(((M @ np.array([(r + thick * 1.35) * math.cos(a), thick * 0.95, (r + thick * 1.35) * math.sin(a), 1.0]))[:3]), 0.05), inner)


def cone(k, p, n, r=0.5, tint=ORANGE, rim=BROWN, glow=None):
    """A loudspeaker in a wall."""
    p, n = np.asarray(p, float), unit(np.asarray(n, float)); k.T("white", mf.lathe([(r * 1.16, 0.0), (r * 1.12, 0.10), (r * 0.96, 0.11), (r * 0.94, 0.02)], 18, cap_ends=False).transform(turn(p, n)), rim); k.round_card("cone", p + n * 0.045, n, r, 18, tint=rgb(tint) * 0.55 + 0.45); glow and k.glow(mf.sphere(r * 0.16, 8, 5).move(*(p + n * 0.07)), glow, 1.1)


def amp(k, x, y, z, yaw=0.0, s=1.0, q=0, solid=True, pitch=0.0, roll=0.0):
    """An amplifier with four cones on its front and a handle."""
    with k.here(x, z, yaw, y, pitch=pitch, roll=roll):
        k.T("leather", mf.box(1.1 * s, 1.1 * s, 0.6 * s), (BROWN, RUST, "#5a2f3a")[q % 3]); k.card("rack6", (0, 0.55 * s, 0.301 * s), (0, 0, 1), 1.04 * s, 1.04 * s); k.T("black", mf.beam((-0.2 * s, 1.14 * s, 0), (0.2 * s, 1.14 * s, 0), 0.05 * s, 0.07 * s)); solid and k.block((0, 0.55 * s, 0), (1.1 * s, 1.1 * s, 0.6 * s), "wood amplifier")


def desk(k, x, y, z, yaw=0.0, w=2.0, h=1.0, d=0.8, q=0, solid=True):
    """A console with a slanted top full of knobs."""
    with k.here(x, z, yaw, y):
        k.T("white", mf.box(w, h * 0.72, d), (ORANGE, CREAM, BROWN)[(q + 1) % 3]); m = max(1, int(round(w / (h * 0.62) / 2))); u = w / m; a = math.atan2(h * 0.28, d * 0.8); c = np.array([0, h * 0.86, 0.0]); nn = np.array([0, math.cos(a), math.sin(a)]); up = np.array([0, math.sin(a), -math.cos(a)]); L = math.hypot(h * 0.28, d * 0.8)
        k.T("white", mf.box(w, 0.06, L).move(0, -0.05, 0).rotate(x=math.degrees(a)).move(*c), (ORANGE, CREAM, BROWN)[q % 3]); [k.card("dials:%d" % ((q + i) % 3), c + [(i - (m - 1) / 2) * u, 0, 0] + nn * 0.02, nn, u * 0.95, L * 0.94, up) for i in range(m)]; k.T("white", mf.box(w, h * 0.42, 0.08).move(0, h * 0.60, -d * 0.40), (ORANGE, CREAM, BROWN)[(q + 1) % 3]); solid and k.block((0, h * 0.45, 0), (w, h * 0.9, d), "metal console")


# =============================================================================================== seats
def tulip(k, x, z, y=0.0, h=0.72, r=0.26, tint=ORANGE, solid=True):
    """A stool: one foot, one round cushion."""
    lathe(k, [(r * 1.0, 0.0), (r * 0.85, 0.04), (0.06, 0.16), (0.05, h * 0.62), (r * 0.8, h * 0.86)], (x, y, z), CREAM, 14); k.T("velvet", mf.lathe([(r * 0.9, h * 0.84), (r * 1.08, h * 0.92), (r * 0.9, h), (0.0, h * 1.02)], 14, cap_ends=False).move(x, y, z), tint); solid and k.block((x, y + h / 2, z), (r * 1.7, h, r * 1.7), "wood stool")


def ball_chair(k, x, z, yaw=0.0, y=0.0, s=1.0, tint=CREAM, inside=ORANGE, solid=True):
    """A ball with a hole in it to sit in."""
    with k.here(x, z, yaw, y):
        r = 0.72 * s; lathe(k, [(0.46 * s, 0.0), (0.42 * s, 0.05 * s), (0.10 * s, 0.10 * s), (0.08 * s, 0.24 * s)], (0, 0, 0), CHROME, 16, "steel"); a = np.linspace(math.radians(52), math.pi, 8); M = np.eye(4); M[:3, :3] = np.stack([[1, 0, 0], [0, 0.26, 0.966], [0, 0.966, -0.26]], 1); M[:3, 1] = (0, 0.20, 0.98); M[:3, 2] = (0, 0.98, -0.20); M[:3, 0] = (1, 0, 0); M[:3, 3] = (0, r + 0.20 * s, 0); o = mf.lathe([(r * math.sin(t), r * math.cos(t)) for t in a[::-1]], 18, cap_ends=False).transform(M); q = mf.lathe([(r * 0.93 * math.sin(t), r * 0.93 * math.cos(t)) for t in a], 18, cap_ends=False).transform(M)
        for m, c, sg, st in ((o, tint, 1, "white"), (q, inside, -1, "velvet")):
            T = m.P[m.I]; mid = np.array([0, r + 0.20 * s, 0]); m = m if (((T.mean(1) - mid) * np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])).sum(1).mean() * sg) > 0 else m.flip(); k.T(st, m, c)
        k.T("velvet", mf.sphere(r * 0.62, 12, 6).scale(1, 0.32, 0.9).move(0, r * 0.62 + 0.2 * s, 0.10 * s), inside); solid and k.block((0, r + 0.2 * s, -0.05), (1.3 * s, 1.4 * s, 1.2 * s), "plastic chair")


def booth(k, x, z, yaw=0.0, r=1.5, y=0.0, tint=RUST, table=True, arc=200.0):
    """A round sofa and a mushroom of a table."""
    with k.here(x, z, yaw, y):
        n = 9; A = np.radians(np.linspace(-arc / 2, arc / 2, n + 1) + 180)
        for i in range(n):
            a0, a1 = A[i], A[i + 1]; P0, P1 = np.array([math.sin(a0), 0, math.cos(a0)]), np.array([math.sin(a1), 0, math.cos(a1)]); c = (tint, AMBER)[i % 2]
            for r0, r1, h0, h1, st in ((r, r + 0.62, 0.0, 0.44, "velvet"), (r + 0.50, r + 0.78, 0.40, 1.05, "velvet")):
                V = np.array([P0 * r0 + [0, h0, 0], P1 * r0 + [0, h0, 0], P1 * r1 + [0, h0, 0], P0 * r1 + [0, h0, 0], P0 * r0 + [0, h1, 0], P1 * r0 + [0, h1, 0], P1 * r1 + [0, h1, 0], P0 * r1 + [0, h1, 0]]); F = ((4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (1, 2, 6, 5), (3, 0, 4, 7)); P, I, UV = [], [], []; mid = V.mean(0)
                for f in F:
                    q = V[list(f)]; e = len(P); P += list(q); w_, h_ = np.linalg.norm(q[1] - q[0]), np.linalg.norm(q[2] - q[1]); UV += [(0, 0), (w_, 0), (w_, h_), (0, h_)]; I += [(e, e + 1, e + 2), (e, e + 2, e + 3)] if np.cross(q[1] - q[0], q[2] - q[0]) @ (q.mean(0) - mid) > 0 else [(e, e + 2, e + 1), (e, e + 3, e + 2)]
                P, I = np.array(P), np.array(I); T = P[I]; N = np.repeat(unit_rows(np.cross(T[::2, 1] - T[::2, 0], T[::2, 2] - T[::2, 0])), 4, 0); k.T(st, mf.Mesh(P, I, N, np.array(UV)), c)
            m = (P0 + P1) / 2 * (r + 0.4); k.block((m[0], 0.5, m[2]), (0.75, 1.0, 0.75), "cloth sofa")
        if table:
            lathe(k, [(0.42, 0.0), (0.36, 0.05), (0.07, 0.14), (0.07, 0.56), (0.46, 0.68), (0.62, 0.70), (0.62, 0.75), (0.0, 0.76)], (0, 0, 0), CREAM, 20); k.block((0, 0.38, 0), (0.9, 0.76, 0.9), "plastic table")


def theater(k, c, r, y, a0, a1, n, tint="#a82a3a", skip=(), w=0.62):
    """A row of plush seats in a circle that look at its middle. Angles from north, clockwise."""
    for i in range(n):
        if i in skip:
            continue
        a = math.radians(a0 + (a1 - a0) * (i + 0.5) / n)
        with k.here(c[0] + r * math.sin(a), c[1] + r * math.cos(a), math.degrees(a) + 180, y):
            k.bx("velvet", w, 0.42, 0.52, 0, 0, 0.05, tint); _thin(k, [(0, -1, 0), (0, 0, -1)]); k.bx("velvet", w, 0.95, 0.16, 0, 0.1, -0.26, rgb(tint) * 1.18); _thin(k, [(0, -1, 0)])


def _thin(k, sides):
    """Leave out the sides of the last box that nobody can see."""
    L = k.bins[("trim", None, k.group)]; m = L[-1]; N = np.asarray(m.N, float)[m.I[:, 0]]; gone = np.zeros(len(m.I), bool)
    for d in sides:
        gone |= N @ unit(k.M[:3, :3] @ np.asarray(d, float)) > 0.9
    L[-1] = m.select(~gone)


# =============================================================================================== the regulars: whoever has sat here since the opening
def eye(k, p, f, r=0.09, iris="#2fa8c0", lid=None):
    p, f = np.asarray(p, float), unit(np.asarray(f, float)); k.P(mf.sphere(r, 10, 7).move(*p), "#fff8ea"); k.P(mf.sphere(r * 0.62, 8, 6).move(*(p + f * r * 0.52)), iris); k.P(mf.sphere(r * 0.34, 7, 5).move(*(p + f * r * 0.92)), "#1a1024")
    if lid:
        k.P(mf.sphere(r * 1.10, 10, 7).scale(1, 0.62, 1).move(*(p + [0, r * 0.52, 0])), lid)


def regular(k, kind, x, z, yaw=0.0, y=0.0, solid=True):
    """Five of them, all awake, none of them in a hurry. y: what they sit on."""
    with k.here(x, z, yaw, y):
        F = np.array([0, 0, 1.0])
        if kind == "blob":                                                   # a pudding with three eyes and a straw
            k.T("white", mf.lathe([(0.52, 0.0), (0.56, 0.16), (0.46, 0.42), (0.40, 0.72), (0.30, 0.98), (0.12, 1.12), (0.0, 1.14)], 16, cap_ends=False), "#7ad04a"); [eye(k, (u, 0.86 + v, 0.30), F, 0.085, "#c83a6a", "#5aa838") for u, v in ((-0.19, 0.0), (0.0, 0.10), (0.19, 0.0))]; k.P(hose(curve3([(-0.16, 0.60, 0.40), (0, 0.55, 0.45), (0.16, 0.60, 0.40)], 4), [0.022], 6), "#2a4a1a"); [k.P(mf.sphere(0.07, 7, 5).move(u, v, w), "#9af05a") for u, v, w in ((0.36, 0.40, 0.26), (-0.42, 0.28, 0.24), (0.20, 0.24, 0.48))]
            k.T("black", mf.lathe([(0.22, 1.08), (0.21, 1.11), (0.13, 1.12), (0.13, 1.30), (0.0, 1.31)], 12, cap_ends=False), "#e0402a")
        elif kind == "radio":                                                # an old set in a coat, dials for eyes
            k.T("leather", mf.lathe([(0.34, 0.0), (0.30, 0.50), (0.20, 0.70)], 10, cap_ends=False), "#c8743c"); k.T("wood", mf.box(0.86, 0.60, 0.40).move(0, 0.72, 0), "#d88a48"); k.card("cone", (0, 0.92, 0.201), F, 0.30, 0.30, tint=(1, 0.9, 0.7)); [k.round_card("gauge", (e * 0.24, 1.16, 0.202), F, 0.135, 14) for e in (-1, 1)]; k.T("black", mf.box(0.94, 0.05, 0.46).move(0, 1.32, 0)); [k.T("steel", rod((e * 0.16, 1.36, -0.05), (e * 0.36, 1.86, -0.10), 0.014), CHROME) or k.P(mf.sphere(0.045, 7, 5).move(e * 0.36, 1.87, -0.10), "#ff5a3a") for e in (-1, 1)]; [k.T("leather", hose(curve3([(e * 0.30, 0.62, 0.05), (e * 0.50, 0.36, 0.20), (e * 0.30, 0.34, 0.50)], 4), [0.09, 0.07], 7), "#c8743c") for e in (-1, 1)]
        elif kind == "lamp":                                                 # a lady with a lamp shade and a very long neck
            k.T("velvet", mf.lathe([(0.40, 0.0), (0.34, 0.24), (0.18, 0.58), (0.20, 0.72), (0.05, 0.84)], 14, cap_ends=False), "#8a4ad0"); k.P(hose(curve3([(0, 0.80, 0), (0.05, 1.02, 0.02), (-0.03, 1.26, 0), (0, 1.42, 0.03)], 4), [0.05, 0.04], 7), "#ffd8a8"); k.glow(mf.sphere(0.13, 10, 7).move(0, 1.50, 0.03), "#fff0b0", 1.1); [k.P(mf.sphere(0.028, 6, 4).move(e * 0.05, 1.50, 0.155), "#1a1024") for e in (-1, 1)]; k.T("white", mf.lathe([(0.36, 1.46), (0.14, 1.80), (0.0, 1.80)], 14, cap_ends=False), PINK); k.T("white", mf.lathe([(0.35, 1.462), (0.14, 1.79)], 14, cap_ends=False).flip(), "#ffe0c0"); k.halo((0, 1.46, 0.05), 0.5, "#ffe0a0", 0.26); [k.P(hose(curve3([(e * 0.20, 0.62, 0), (e * 0.44, 0.40, 0.10), (e * 0.26, 0.42, 0.46)], 4), [0.045, 0.035], 6), "#ffd8a8") for e in (-1, 1)]
        elif kind == "cactus":                                               # a trucker from a dry moon
            k.T("white", mf.lathe([(0.26, 0.0), (0.31, 0.30), (0.30, 1.00), (0.18, 1.24), (0.0, 1.30)], 10, cap_ends=False), "#2f9a5a"); [k.T("white", hose(curve3([(e * 0.24, 0.62, 0), (e * 0.52, 0.62, 0.02), (e * 0.54, 0.98, 0.02)], 5), [0.12, 0.11], 8), "#2f9a5a") for e in (-1, 1)]; k.T("black", mf.box(0.52, 0.13, 0.08).move(0, 0.94, 0.27), "#241a30"); k.T("white", mf.lathe([(0.33, 1.12), (0.32, 1.16), (0.27, 1.17), (0.25, 1.38), (0.0, 1.42)], 12, cap_ends=False), "#ff6a3a"); k.T("white", mf.box(0.42, 0.04, 0.30).move(0, 1.13, 0.34), "#ff6a3a"); k.P(hose(curve3([(-0.10, 0.76, 0.29), (0.02, 0.73, 0.31), (0.13, 0.79, 0.28)], 4), [0.018], 5), "#1a3a24"); k.P(mf.sphere(0.08, 7, 5).move(-0.54, 1.16, 0.02), "#ff7aa8"); G = np.random.default_rng(3)
            for _ in range(26):
                a, h = G.uniform(0, 6.28), G.uniform(0.1, 1.05); d = np.array([math.cos(a), 0, math.sin(a)]); k.P(rod(d * 0.29 + [0, h, 0], d * 0.37 + [0, h + 0.02, 0], 0.007), "#fff0c0")
        else:                                                                # an arm with one eye and a bow tie
            p = curve3([(0, 0.0, 0), (0.10, 0.45, -0.06), (-0.12, 0.92, 0.02), (0.02, 1.36, 0.08), (0.0, 1.60, 0.24)], 5); k.T("white", hose(p, [0.38, 0.27, 0.22, 0.20, 0.22, 0.10], 12), "#d05aa0"); eye(k, (0, 1.60, 0.30), (0, 0.02, 1), 0.24, "#ffb03a", "#a83a7a"); [k.P(mf.sphere(0.052, 7, 5).scale(1, 1, 0.5).move(*(q + np.array([math.sin(i) * 0.12, 0, 0.20]))), "#ffb0d8") for i, q in enumerate(p[2:-6:2])]; k.T("velvet", flat_([(0, 1.04, 0.24), (-0.20, 1.14, 0.26), (-0.20, 0.94, 0.26)], F), "#2fc0b0"); k.T("velvet", flat_([(0, 1.04, 0.24), (0.20, 1.14, 0.26), (0.20, 0.94, 0.26)], F), "#2fc0b0"); k.P(mf.sphere(0.05, 7, 5).move(0, 1.04, 0.25), "#ffd23a")
        solid and k.block((0, 0.55, 0), (0.75, 1.1, 0.6), "cloth regular")


def drink(k, x, y, z, q=0, s=1.0):
    """A glass with an umbrella."""
    c = (ORANGE, "#58e0d0", "#ff5a9a", "#b8f04a")[q % 4]; k.P(mf.lathe([(0.055 * s, 0.0), (0.012 * s, 0.02 * s), (0.012 * s, 0.11 * s), (0.085 * s, 0.24 * s)], 10, cap_ends=False).move(x, y, z), "#d8f0f4"); k.glow(mf.disc(0.078 * s, 10).move(x, y + 0.225 * s, z), c, 1.05); k.P(rod((x, y + 0.14 * s, z), (x + 0.07 * s, y + 0.36 * s, z), 0.006), "#fff0d0"); k.P(mf.lathe([(0.075 * s, 0.33 * s), (0.0, 0.38 * s)], 8, cap_ends=False).move(x + 0.06 * s, y, z), (PINK, AMBER, TEAL, CREAM)[q % 4])


# =============================================================================================== green, rocks, glass
def lily(k, x, z, h=2.2, q=0, y=0.0, lean=(0.5, 0.3), n=1, pot=True, glow=True):
    """A flower that is a gramophone horn; it leans toward the sound. lean: how far its head is off its foot (x, z)."""
    C = (("#ff8a4a", "#ffe08a"), ("#ff6ab0", "#ffe0f0"), ("#b07af0", "#f0d8ff"), ("#48d8b8", "#e0fff0"))[q % 4]; G = np.random.default_rng(q * 5 + int(abs(x) * 3) + int(abs(z)))
    pot and k.T("white", mf.lathe([(0.22, 0.0), (0.34, 0.34), (0.38, 0.38), (0.32, 0.40), (0.0, 0.34)], 12, cap_ends=False).move(x, y, z), WARM[q % 4])
    for i in range(n):
        a = G.uniform(-0.5, 0.5); L = np.array([lean[0] * math.cos(a) - lean[1] * math.sin(a), 0, lean[0] * math.sin(a) + lean[1] * math.cos(a)]) * G.uniform(0.7, 1.2); H = h * (1 - 0.22 * i); b = np.array([x, y + 0.3, z]); p = curve3([b, b + [0, H * 0.45, 0] - L * 0.15, b + [0, H * 0.85, 0] + L * 0.35, b + [0, H * 0.95, 0] + L], 5); k.P(hose(p, [0.05, 0.03], 6, False), "#3a9a5a"); f = unit(unit(p[-1] - p[-3]) + np.array([0, 0.18, 0])); r = 0.36 * h / 2.2 * (1 - 0.15 * i); M = turn(p[-1], f); m = mf.lathe([(0.03, 0.0), (r * 0.30, r * 0.7), (r * 0.62, r * 1.1), (r * 1.0, r * 1.32)], 12, cap_ends=False).transform(M); k.T("white", m, C[0]); k.T("white", mf.lathe([(0.02, r * 0.05), (r * 0.28, r * 0.72), (r * 0.60, r * 1.12), (r * 1.0, r * 1.325)], 12, cap_ends=False).transform(M).flip(), C[1])
        if glow:
            c = p[-1] + f * r * 0.8; k.glow(mf.sphere(r * 0.16, 7, 5).move(*c), "#fff0b0", 1.1); k.halo(p[-1] + f * r * 1.3, r * 1.6, C[0], 0.22)
        for s in (-1, 1):                                                    # a leaf on each side
            q0 = p[3 + (s > 0)]; w = unit(np.cross(f, [0, 1.0, 0.01])) * s; e = q0 + w * 0.42 * h / 2.2 + [0, 0.18, 0]; mid = (q0 + e) / 2 + [0, 0.10, 0]; v = unit(np.cross(e - q0, [0, 1.0, 0])) * 0.10 * h / 2.2; k.P(flat_([q0, mid + v, e, mid - v], np.cross(e - q0, v)), "#2f8a4a")
    pot and k.block((x, y + 0.35, z), (0.6, 0.7, 0.6), "plastic pot")


def rock(k, p, r, seed=0, tint="#a89a90", lit=None, sq=(1.0, 0.8, 0.9), sub=2):
    """A rock with flat sides and craters. lit: the way to the sun, when nothing bakes it (far away)."""
    G = np.random.default_rng(seed); m = mf.icosphere(1.0, sub); P = np.asarray(m.P, float); D = unit_rows(P); h = np.ones(len(P))
    for _ in range(7):
        c = unit(G.normal(size=3)); d = D @ c; h -= G.uniform(0.10, 0.30) * np.clip((d - 0.72) / 0.28, 0, 1)
    m.P = np.float32(D * h[:, None] * r * np.array(sq) * (1 + 0.06 * np.sin(D @ G.normal(size=3) * 5))[:, None]); m = m.move(*p); T = m.P[m.I].astype(float); fn = unit_rows(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])); q = mf.Mesh(T.reshape(-1, 3), np.arange(len(T) * 3).reshape(-1, 3), np.repeat(fn, 3, 0), np.zeros((len(T) * 3, 2)))
    if lit is None:
        tinted(k, q, rgb(tint))
    else:
        s = np.clip(q.N @ lit, 0, 1); C = rgb(tint) * (0.16 + 0.95 * s)[:, None] + np.array([0.03, 0.03, 0.09]); q.C[:, :3] = np.float32(np.clip(C, 0, 1)); k.B("glow", q)


def _ico2():
    try:
        mf.icosphere(1.0, 1); return True
    except Exception:                                                        # noqa: BLE001
        return False


def moon(k, p, r, tint="#e8d8b8", dark="#b89a80", seed=0, seg=20, lit=None):
    """A small round moon with painted craters."""
    m = mf.sphere(r, seg, seg // 2); D = unit_rows(np.asarray(m.P, float)); G = np.random.default_rng(seed); C = np.tile(rgb(tint), (len(D), 1))
    m.N = np.float32(D); m = m.move(*p)
    if lit is not None:
        s = np.clip(D @ lit, 0, 1)[:, None]; m.C[:, :3] = np.float32(np.clip(C * (0.16 + 0.95 * s) + np.array([0.03, 0.03, 0.09]), 0, 1)); k.B("glow", m)
    else:
        tinted(k, m, C)
    for _ in range(9):
        c = unit(G.normal(size=3)); q = r * G.uniform(0.10, 0.26); M = turn(np.asarray(p, float) + c * r * math.sqrt(max(0.0, 1 - (q / r) ** 2)) * 1.004, c); f = 1.0 if lit is None else 0.16 + 0.95 * max(0.0, float(c @ lit)); (k.P if lit is None else k.glow)(mf.disc(q, 11).transform(M), np.clip(rgb(dark) * f, 0, 1)); (k.P if lit is None else k.glow)(mf.disc(q * 0.72, 10).transform(M).move(*(c * r * 0.012 - c * 0)), np.clip(rgb(tint) * 0.86 * f, 0, 1))


def ribs(k, c, r, low, top, y0, angles, rings=(0.34, 0.62, 0.84), w=0.34, tint=ORANGE, inner=CREAM, foot=None, gap=lambda a, t: False, steps=9):
    """The bones of a glass dome: meridians and rings that follow the kit's roof (a half ellipse from `low` at the wall to `top`), everything in from it by a hand."""
    R = r * 0.985; at = lambda a, t: np.array([c[0] + R * math.cos(t) * math.sin(a), low + (top - low) * math.sin(t) - 0.20, c[1] + R * math.cos(t) * math.cos(a)])                                                                                  # noqa: E731
    for a in angles:
        T = np.linspace(0.0, 1.45, steps)
        if foot is not None:
            p = at(a, 0.0); q = np.array([p[0], foot, p[2]]); k.T("white", mf.beam(tuple(q), tuple(p), w, w), tint)
        for t0, t1 in zip(T[:-1], T[1:]):
            if gap(a, (t0 + t1) / 2):
                continue
            k.T("white", mf.beam(tuple(at(a, t0)), tuple(at(a, t1)), w, w, up=(math.sin(a), 0.3, math.cos(a))), tint)
    A = np.sort(np.asarray(angles)); full = len(A) > 2 and abs((A[-1] - A[0] + (A[1] - A[0])) - 2 * math.pi) < 0.2
    for q in rings:
        t = q * math.pi / 2; L = list(zip(A[:-1], A[1:])) + ([(A[-1], A[0] + 2 * math.pi)] if full else [])
        for a, b in L:
            if gap((a + b) / 2, t):
                continue
            for u, v in ((a, (a + b) / 2), ((a + b) / 2, b)):
                k.T("white", mf.beam(tuple(at(u, t)), tuple(at(v, t)), w * 0.6, w * 0.6), inner)


def crown(k, c, r, low, top, n, tint, w=0.24, only=lambda a: True, bulbs=None, steps=5):
    """A trim along the edge where the straight walls of a round room meet its dome (n walls: the edge runs in waves)."""
    for i in range(n):
        a0, a1 = 2 * math.pi * (i - 0.5) / n, 2 * math.pi * (i + 0.5) / n
        if not only((a0 + a1) / 2):
            continue
        p, q = (np.array([c[0] + r * math.sin(a), 0, c[1] + r * math.cos(a)]) for a in (a0, a1)); P = []
        for s in np.linspace(0, 1, steps):
            v = p + (q - p) * s; h = math.hypot(v[0] - c[0], v[2] - c[1]); inn = np.array([c[0] - v[0], 0, c[1] - v[2]]) / h; P.append(v + inn * 0.12 + [0, low + (top - low) * math.sqrt(max(0.0, 1 - (h / (r * 1.004)) ** 2)), 0])
        for a, b in zip(P[:-1], P[1:]):
            k.T("white", mf.beam(tuple(a), tuple(b), w, w), tint)
        if bulbs:
            for v in P[:-1]:
                k.glow(octa(v + [(c[0] - v[0]) / r * 0.2, 0, (c[1] - v[2]) / r * 0.2], 0.10), bulbs, 1.3)


def suit(k, p, n, tint=ORANGE, s=1.0):
    """A space suit on a hook: round helmet, fat arms, nobody in it."""
    M = np.eye(4); n = unit(np.asarray(n, float)); M[:3, 2] = n; M[:3, 1] = (0, 1, 0); M[:3, 0] = np.cross([0, 1.0, 0], n); M[:3, 3] = np.asarray(p, float); old = k.M; k.M = M if old is None else old @ M
    k.T("white", mf.sphere(0.25 * s, 14, 9).move(0, 1.52 * s, 0.26 * s), CREAM); k.T("black", mf.sphere(0.20 * s, 12, 7).scale(1, 0.80, 0.7).move(0, 1.53 * s, 0.40 * s), "#3a2a5a"); k.T("white", mf.lathe([(0.20 * s, 0.62 * s), (0.27 * s, 0.86 * s), (0.27 * s, 1.18 * s), (0.17 * s, 1.34 * s)], 12, cap_ends=False).move(0, 0, 0.24 * s), tint); k.card("dials:1", (0, 1.04 * s, 0.525 * s), (0, 0, 1), 0.30 * s, 0.15 * s)
    for e in (-1, 1):
        k.T("white", hose(curve3([(e * 0.22 * s, 1.22 * s, 0.24 * s), (e * 0.40 * s, 0.98 * s, 0.26 * s), (e * 0.36 * s, 0.70 * s, 0.32 * s)], 4), [0.11 * s, 0.09 * s], 8), tint); k.P(mf.sphere(0.10 * s, 8, 6).move(e * 0.36 * s, 0.64 * s, 0.33 * s), CREAM); k.T("white", hose([(e * 0.12 * s, 0.66 * s, 0.24 * s), (e * 0.14 * s, 0.36 * s, 0.24 * s), (e * 0.14 * s, 0.12 * s, 0.26 * s)], [0.13 * s, 0.10 * s], 8), tint); k.T("black", mf.box(0.17 * s, 0.13 * s, 0.32 * s).move(e * 0.14 * s, 0.0, 0.30 * s), BROWN)
    k.T("steel", rod((0, 1.80 * s, 0.0), (0, 1.80 * s, 0.26 * s), 0.02), CHROME); k.M = old
