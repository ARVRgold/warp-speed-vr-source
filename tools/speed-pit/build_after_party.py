#!/usr/bin/env python3
"""THE AFTERPARTY of THE PIT: the endless room. A round club inside a giant broken jukebox: lobby 01, hall 02.
    /home/you/ashfall/campaign/speed/pit/floors/bake.sh build_after_party.py [--plan | --fast | --only=02 | --shots=02-a | --install]
Places in the hall are polar: P(r, a, y) with a in degrees clockwise from north (the stage). Everything a script needs is a mark."""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pitkit as pk  # noqa: E402
import pitkit_run as pr  # noqa: E402
import build_after_party_paint as art  # noqa: E402
from pitkit import flat, frame, mf, ngon, octa, rect, rgb, rod, unit  # noqa: E402,F401
from build_floor3 import face, portal, ring_glow, strip, torn  # noqa: E402

K = pk.Pit("after-party", "THE AFTERPARTY", __file__); K.cover = "02-a"
CZ, WALL, IN, UP, THICK = 22.0, 13.0, 10.2, 3.2, 0.30                         # middle of the hall, wall, inner edge of the gallery, its height and thickness
R0, R1 = 7.7, 10.1                                                           # the curved ramps
RAMPS = ((67.5, 120.0, 52.5), (247.5, 300.0, 232.5))                         # top, foot, end of the landing
GATES, VENTS, UPS = (45, 135, 225, 315), (30, 120, 300, 330), (90, 270)
COLS = (22.5, 90, 168, 192, 270, 337.5)                                      # glass columns that carry the gallery
HOLES = ((-4.6, 4.6), (4.6, -4.6))                                           # in the ceiling, from the middle
HOT, AMBER, CYAN, UV, COAL = "#ff2f92", "#ffab2e", "#3fd8ff", "#7a4dff", "#1c1626"
CHROME, WINE, GOLD = "#d2cbe6", "#c22f62", "#e6b02e"


def P(r, a, y=0.0):
    t = math.radians(a); return np.array([r * math.sin(t), y, CZ + r * math.cos(t)])


def into(a):
    """The yaw that looks from the wall at a to the middle."""
    return (a + 180.0) % 360


# =============================================================================================== the plan
def plan(k):
    k.room("01", "THE COIN SLOT", rect(-3, 0.5, 3, 8.5), 3.6, wall=[(0.9, "flutes", "#c9a24a"), (None, "panel", "#8a3f6a")], floor=("chess", "#cc8cac"), ceil=("flutes", "#5a3a72"), light="#ffb860", level=0.6, amb=("#5a3a9a", 0.36), step=1.0, hero="you come in where the coins go")
    k.room("02", "THE AFTERPARTY", ngon(0, CZ, WALL / math.cos(math.radians(7.5)), 24, 7.5), 10.0, roof=pk.cone(0, CZ, 8.6, 10.0, 13.0, 8.3, 24, 7.5), wall=[(0.35, "flutes", CHROME), (UP, "pad", WINE), (None, "sleeves", "#f0dcf4")], floor=("chess", "#d890c0"), ceil=("panel", "#4a2f80"), light="#ff9ad0", level=0.75, amb=("#5a3aa8", 0.37), step=1.6, hero="a club in a jukebox")
    k.door("01", "02", 0, 8.75, 0, w=2.6, h=2.7, kind="door_chrome", look=("flutes", "#8a7ab0"))
    for a in GATES:
        q = P(WALL, a); k.recess("02", q[0], q[2], into(a), 3.0, 2.8, 2.2, look=("flutes", "#5a4a78"), back=("dark", None), floor=("flutes", "#5a4a78"))
    for a in VENTS:
        q = P(WALL, a); k.recess("02", q[0], q[2], into(a), 1.3, 0.95, 1.2, sill=0.0, look=("flutes", "#5a4a78"), back=("dark", None))
    for a in UPS:
        q = P(WALL, a); k.recess("02", q[0], q[2], into(a), 2.4, 2.6, 1.8, sill=UP, look=("flutes", "#5a4a78"), back=("dark", None), floor=("flutes", "#5a4a78"))
    for x, z in HOLES:
        k.skylight("02", ngon(x, CZ + z, 1.15, 10), 2.4, look=("flutes", "#4a3a68"), top=("dark", None))


# =============================================================================================== round things
def sweep(k, look, A, p0, p1, toward, collide="mesh", m=None, solid=None):
    """A band along the angles A from the points p0(a) to p1(a); `toward`: a fixed direction, or "in" / "out" for a flank."""
    A = np.asarray(A, float); Q0 = np.array([p0(a) for a in A]); Q1 = np.array([p1(a) for a in A]); w = float(np.linalg.norm(Q1 - Q0, axis=1).max()); m = m or max(1, int(round(w))); s = np.linspace(0, 1, m + 1); G = Q0[:, None] + (Q1 - Q0)[:, None] * s[None, :, None]
    run = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff((Q0 + Q1) / 2, axis=0), axis=1))]); UV = np.stack([np.repeat(run[:, None], m + 1, 1), np.linalg.norm(G - Q0[:, None], axis=2)], -1); du = np.gradient(G, axis=0); dv = np.gradient(G, axis=1) if m > 0 else None
    N = np.cross(du, dv); L = np.linalg.norm(N, axis=2, keepdims=True); N = N / np.maximum(L, 1e-9); mid = np.array([0, 0, CZ]); T = np.tile(np.asarray(toward, float), G.shape[:2] + (1,)) if not isinstance(toward, str) else (G - mid) * np.array([1, 0, 1]) * (1 if toward == "out" else -1); sg = np.sign((N * T).sum(-1)).sum(); N = N if sg > 0 else -N
    I = np.array([t for i in range(len(A) - 1) for j in range(m) for q in [i * (m + 1) + j] for t in ((q, q + m + 1, q + m + 2), (q, q + m + 2, q + 1))]); V = G.reshape(-1, 3); f = np.cross(V[I[:, 1]] - V[I[:, 0]], V[I[:, 2]] - V[I[:, 0]]); I = I if (f * N.reshape(-1, 3)[I[:, 0]]).sum() > 0 else I[:, ::-1]
    k._skin(mf.Mesh(V, I, N.reshape(-1, 3), UV.reshape(-1, 2)), look, k.cur, collide); return G


def arc(a0, a1, step=3.75):
    return np.linspace(a0, a1, max(2, int(round(abs(a1 - a0) / step)) + 1))


def rail(k, a, b, h, style="steel"):
    """A rail with a hand bar that stands on its edge: nobody can stand on it (the game measures its floors from above)."""
    a, b = np.asarray(a, float), np.asarray(b, float); k.rail(a, b, h, style, post=9.0); d = unit(b - a); s = unit(np.cross([0, 1.0, 0], d)); u = np.cross(d, s); r = 0.105; o = h + 0.075; C = [s * r, u * r * 1.25, -s * r, -u * r * 0.6]; P, I, N = [], [], []
    for i in range(4):
        p, q = C[i], C[(i + 1) % 4]; n = unit(np.cross(q - p, d)); n = n if n @ (p + q) > 0 else -n; j = len(P); e = d * 0.03; P += [a + u * o + p - e, a + u * o + q - e, b + u * o + q + e, b + u * o + p + e]; N += [n] * 4; I += [(j, j + 1, j + 2), (j, j + 2, j + 3)] if np.cross(P[j + 1] - P[j], P[j + 2] - P[j]) @ n > 0 else [(j, j + 2, j + 1), (j, j + 3, j + 2)]
    m = mf.Mesh(np.array(P), np.array(I), np.array(N), np.tile([[0.0, 0], [0.2, 0], [0.2, 1], [0, 1]], (4, 1))); k._skin(m, ("flutes", GOLD), k.cur)


def round_rail(k, r, a0, a1, y0=UP, y1=None, h=1.0, step=11.25, style="steel"):
    A = arc(a0, a1, step); y1 = y0 if y1 is None else y1; Q = [P(r, a, y0 + (y1 - y0) * i / (len(A) - 1)) for i, a in enumerate(A)]
    for a, b in zip(Q[:-1], Q[1:]):
        rail(k, a, b, h, style)


def gallery(k, top=("planks", "#b0708a"), under=("panel", "#6a3f8a"), edge=("flutes", CHROME)):
    full = arc(0, 360, 7.5); sweep(k, top, full, lambda a: P(IN, a, UP), lambda a: P(WALL + 0.08, a, UP), (0, 1, 0)); sweep(k, under, full, lambda a: P(IN, a, UP - THICK), lambda a: P(WALL + 0.05, a, UP - THICK), (0, -1, 0))
    a = [RAMPS[0][2], RAMPS[0][0], RAMPS[1][2], RAMPS[1][0]]                  # the edge is open where the landings touch it
    for b0, b1 in ((a[1], a[2]), (a[3], a[0] + 360)):
        sweep(k, edge, arc(b0, b1, 7.5), lambda q: P(IN, q, UP - THICK), lambda q: P(IN, q, UP), "in"); round_rail(k, IN + 0.12, b0, b1)


def ramp(k, top, foot, end, tread=("planks", "#c0809a"), side=("flutes", "#b8a8d8"), under=("panel", "#6a3f8a"), free=2.05):
    """Solid as long as nobody could walk under it, then open, with the landing on two legs."""
    y = lambda a: float(np.interp(a, [top, foot], [UP, 0.0])); hole = foot + (top - foot) * (free + THICK) / UP; low = lambda a: 0.0 if a >= hole else y(a) - THICK                                    # noqa: E731
    sweep(k, tread, arc(top, foot), lambda a: P(R0, a, y(a)), lambda a: P(R1, a, y(a)), (0, 1, 0)); sweep(k, tread, arc(end, top), lambda a: P(R0, a, UP), lambda a: P(IN, a, UP), (0, 1, 0))
    for r, t in ((R0, "in"), (R1, "out")):
        sweep(k, side, arc(hole, foot), lambda a: P(r, a, 0), lambda a: P(r, a, y(a)), t, m=3); sweep(k, side, arc(top, hole), lambda a: P(r, a, y(a) - THICK), lambda a: P(r, a, y(a)), t, m=1)          # noqa: B023
    sweep(k, side, arc(end, top), lambda a: P(R0, a, UP - THICK), lambda a: P(R0, a, UP), "in"); sweep(k, under, arc(top, hole), lambda a: P(R0, a, y(a) - THICK), lambda a: P(R1, a, y(a) - THICK), (0, -1, 0)); sweep(k, under, arc(end, top), lambda a: P(R0, a, UP - THICK), lambda a: P(IN, a, UP - THICK), (0, -1, 0))
    for a, lo in ((hole, 0.0), (end, UP - THICK)):                            # the two ends
        n = P(1, a - 90) - P(0, 0); rr = np.linspace(R0, R1 if a == hole else IN, 4); sweep(k, side, rr, lambda r: P(r, a, lo), lambda r: P(r, a, y(a) if a == hole else UP), n, m=2 if a == hole else 1)   # noqa: B023
    round_rail(k, R0 + 0.06, foot - 3, top, 3 / (foot - top) * UP, UP, 0.95, 9.0); round_rail(k, R1 - 0.02, foot - 3, top + 1.5, 3 / (foot - top) * UP, UP * (1 - 1.5 / (foot - top)), 0.95, 9.0); round_rail(k, R0 + 0.06, top, end, h=1.0); rail(k, P(R0 + 0.06, end, UP), P(IN + 0.1, end, UP), 1.0)
    q = P(R0 + 0.25, end + 2.0); k.pillar(q[0], q[2], UP - THICK, 0.16, side, sides=8, cap=None)


# =============================================================================================== marks
def marks01(k):
    k.into("01"); k.marks("start", [(-0.7, 1.7, 0), (0.7, 1.7, 0), (-0.7, 2.8, 0), (0.7, 2.8, 0)]); k.marks("foe", [(-1.4, 6.8, 180), (1.4, 6.8, 180), (-1.4, 5.8, 180), (1.4, 5.8, 180)]); k.marks("item", [(-1.0, 5.0, 0), (1.0, 5.0, 0), (0, 6.2, 0)]); k.mark("exit", 0, 7.4, 0)
    k.mark("rack1", -1.9, 5.0, 90, loose=True); k.mark("rack2", 1.9, 5.0, 270, loose=True); k.mark("tonight", 2.12, 8.44, 180, y=1.72); k.mark("high1", -2.2, 7.6, 135, y=2.8)


def marks02(k):
    k.into("02"); far = lambda n, rows, **kw: [k.mark("%s%d" % (n, i + 1), P(r, a)[0], P(r, a)[2], yaw, **kw) for i, (r, a, yaw) in enumerate(rows)]                                                     # noqa: E731
    k.marks("start", [(-0.8, CZ - 9.2, 0), (0.8, CZ - 9.2, 0), (-0.8, CZ - 10.4, 0), (0.8, CZ - 10.4, 0)]); far("foe", [(5.6, a, into(a)) for a in (0, 45, 315, 90, 270, 135, 225, 20)]); k.mark("exit", 0, CZ - 11.4, 180)
    far("gate", [(14.1, a, into(a)) for a in GATES], loose=True); far("mouth", [(11.6, a, into(a)) for a in GATES]); far("vent", [(12.3, a, into(a)) for a in VENTS], loose=True); far("up", [(13.9, a, into(a)) for a in UPS], up=UP + 1.0, loose=True); far("gal", [(11.6, a, into(a)) for a in (20, 340, 110, 250, 150, 210, 60, 240)], up=UP + 1.0, loose=True)
    for i, (x, z) in enumerate(HOLES):
        k.mark("hole%d" % (i + 1), x, CZ + z, math.degrees(math.atan2(-x, -z)) % 360, y=9.2)
    far("item", [(6.4, 180, 0), (6.4, 60, 240), (6.4, 300, 120), (6.4, 0, 180)]); far("gift", [(9.7, a, into(a)) for a in (140.5, 148, 155.5, 163, 170)], loose=True); far("cover", [(8.9, 45, into(45)), (8.9, 315, into(315)), (8.9, 225, into(225)), (10.9, 128, into(128))]); far("bar", [(8.4, 155, 155)])
    for i, a in enumerate((22.5, 337.5, 157.5, 202.5, 75, 285)):
        q = P(9.0, a); k.mark("high%d" % (i + 1), q[0], q[2], into(a), y=5.6)
    for i, a in enumerate((0, 90, 180, 270)):                                # low over the dance floor, on a long cable: what hangs there can be hit from the floor
        q = P(5.0, a + 45); k.mark("hang%d" % (i + 1), q[0], q[2], into(a + 45), y=1.55)
    k.mark("boss", 0, CZ + 1.5, 180); k.mark("center", 0, CZ, 0); k.mark("stage", 0, CZ + 9.4, 180, loose=True); far("band", [(10.6, 0, 180), (10.0, 346, 170), (10.0, 14, 190), (11.9, 0, 180)], loose=True)


# =============================================================================================== helpers
def W(a, u=0.0, y=0.0, off=0.0):
    """A place on the wall: side a (every 15 degrees), u to the right as you look at it, off the wall; and the way it looks."""
    t = math.radians(a); n = np.array([-math.sin(t), 0, -math.cos(t)]); s = np.array([math.cos(t), 0, -math.sin(t)]); return np.array([0, y, CZ]) - n * (WALL - off) + s * u, n


def on(k, cell, a, u, y, h, spin=0.0, off=0.02):
    p, n = W(a, u, y); k.paint(cell, tuple(p), tuple(n), h, spin, off=off)


def coin(k, c, axis, r=1.0, t=0.16, q=0, solid=True):
    """A coin as big as a table."""
    c, axis = np.asarray(c, float), unit(np.asarray(axis, float)); up = (0, 1, 0) if abs(axis[1]) < 0.9 else (0, 0, 1); M = np.asarray(frame(c, axis, up)); k.T("brass" if q % 2 == 0 else "steel", mf.cylinder(r, t, 26).move(0, -t / 2, 0).rotate(x=90).transform(M))
    for e in (-1, 1):
        k.round_card("coin:%d" % q, tuple(c + axis * e * (t / 2 + 0.006)), tuple(axis * e), r * 0.985, 26, up=up)
    if solid:
        old = k.M; k.M = M if old is None else old @ M; k.block((0, 0, 0), (r * 1.6, r * 1.6, t), "metal coin"); k.M = old


def speaker(k, w=1.1, h=1.3, d=0.9, y=0.0, hue=HOT, n=1):
    """A loudspeaker box, front along +z."""
    k.T("black", mf.box(w, h, d).move(0, y, 0)); r = min(w, h) * 0.38
    for i in range(n):
        c = y + h * (i + 0.5) / n; r = min(w, h / n) * 0.38; k.T("iron", mf.cylinder(r, 0.05, 14).rotate(x=90).move(0, c, d / 2)); k.inked(mf.cylinder(r * 0.68, 0.05, 12).rotate(x=90).move(0, c, d / 2 + 0.03), rgb(hue)); k.inked(octa((0, c, d / 2 + 0.09), r * 0.28), rgb("#1c1626"))
    k.block((0, y + h / 2, 0), (w, h, d), "wood speaker")


def bottle(k, x, y, z, c, h=0.32, r=0.045):
    k.T("white", mf.lathe([(0.0, 0.0), (r, 0.0), (r, h * 0.55), (r * 0.36, h * 0.72), (r * 0.36, h), (0.0, h)], 7, cap_ends=False).move(x, y, z), c)


def tile(k, r0, r1, a, da, y, color, energy=1.0):
    q = [P(r0, a - da, y), P(r1, a - da, y), P(r1, a, y + 0.0), P(r1, a + da, y), P(r0, a + da, y)]; face(k, "glow", q, [(0, 1, 2), (0, 2, 4), (4, 2, 3)], (0, 1, 0), color, energy)


def dance(k):
    """Three rings of twelve glass tiles, sunk into black. They glow a little by themselves; the game lights them on the beat."""
    face(k, "glow", [P(0, 0, 0.007)] + [P(7.62, 7.5 * i, 0.007) for i in range(48)], [(0, 1 + i, 1 + (i + 1) % 48) for i in range(48)], (0, 1, 0), "#0b0812")
    deep = ("#a8267a", "#5a36c8", "#7a2458", "#40289a", "#d02a80", "#6a3ae0")
    for ring in range(3):
        for s in range(12):
            r0, r1, a = ring * 2.5 + 0.10, (ring + 1) * 2.5 - 0.08, s * 30.0; c = "#ff9a2e" if (s * 5 + ring * 4) % 12 == 3 else deep[(s * 5 + ring * 2) % 6]; tile(k, r0, r1, a, 13.9 if ring else 13.0, 0.016, c, 0.66)
            if ring:                                                         # the shine lies in every tile
                m = (r0 + r1) / 2; q = P(m, a - 6, 0.022); d = unit(P(1, a + 20) - P(0, 0)); e = np.array([d[2], 0, -d[0]]); face(k, "glow", [q - d * 0.62 - e * 0.07, q + d * 0.62 - e * 0.07, q + d * 0.62 + e * 0.07, q - d * 0.62 + e * 0.07], [(0, 1, 2), (0, 2, 3)], (0, 1, 0), rgb(c) * 1.25 + 0.06)
    ring_glow(k, 0, CZ, 7.56, "#f4eeff", 0.10, 0.020, 60, 0.95); ring_glow(k, 0, CZ, 7.92, AMBER, 0.07, 0.020, 60)
    for i in range(6):
        k.lamp(tuple(P(4.6, 60 * i + 15, 0.8)), (HOT, UV, AMBER)[i % 3], 6.0, 8.0)


def rib(k, a, color):
    """A chrome arch from the gallery up the wall and over the ceiling to the hub, with a line of light on both sides."""
    Q = [(12.86, UP), (12.86, 8.18), (8.6, 9.86), (1.75, 9.86)]; t = np.array([math.cos(math.radians(a)), 0, -math.sin(math.radians(a))])
    for (r0, y0), (r1, y1) in zip(Q[:-1], Q[1:]):
        p, q = P(r0, a, y0), P(r1, a, y1); d = unit(q - p); n = unit(np.cross(d, t)); n = n if n @ (np.array([0, 5.0, CZ]) - (p + q) / 2) > 0 else -n; k.T("steel", mf.beam(tuple(p), tuple(q), 0.40, 0.24), CHROME)
        for e in (-1, 1):
            strip(k, tuple(p + t * e * 0.13 + n * 0.125), tuple(q + t * e * 0.13 + n * 0.125), color, 0.075, tuple(n), 1.2, 0.02)
    p = P(12.7, a, 5.8); k.halo(p, 1.5, color, 0.16, tuple(P(0, 0) - P(1, a))); k.lamp(tuple(P(11.6, a, 6.6)), color, 15.0, 8.5); k.lamp(tuple(P(7.0, a, 8.6)), color, 12.0, 9.0)


# =============================================================================================== 01 the coin slot
def dress01(k):
    k.into("01"); portal(k, 0, 8.5, 180, 2.6, 2.7, HOT, "steel", power=5.0)
    for e in (-1, 1):                                                        # the slot you fell through, with the coin that got stuck in it
        k.T("steel", mf.box(0.16, 2.9, 0.18).move(e * 0.24, 0.62, 0.56), CHROME)
    k.T("steel", mf.box(0.80, 0.18, 0.18).move(0, 0.48, 0.56), CHROME); k.T("steel", mf.box(0.80, 0.18, 0.18).move(0, 3.40, 0.56), CHROME); k.glow(mf.box(0.30, 2.76, 0.03).move(0, 0.65, 0.52), "#ffe2a8", 1.25); k.halo((0, 2.1, 0.75), 1.7, "#ffcf7a", 0.36, (0, 0, 1)); coin(k, (0, 1.92, 0.62), (1, 0, 0), 0.98, 0.16, 0); k.light_beam((0, 2.6, 0.7), (0, 0.05, 3.4), 0.30, 1.5, "#ffd890", 0.20)
    k.lamp((0, 2.4, 1.6), "#ffcf7a", 13.0, 8.0); k.lamp((0, 2.9, 5.2), "#ff9ac8", 9.0, 7.0); k.lamp((-2.2, 1.0, 7.4), AMBER, 3.0, 4.0); k.lamp((2.2, 1.0, 3.0), HOT, 3.0, 4.0)
    a, b = np.array([-2.74, 2.55, 1.0]), np.array([-2.74, 1.30, 8.0]); d = unit(b - a)                                               # the chute: coins roll down the west wall
    for h, w in ((-0.58, 0.16), (0.60, 0.10)):
        k.T("steel", mf.beam(tuple(a + [0, h, 0]), tuple(b + [0, h, 0]), 0.36, w), CHROME)
    for t, q in ((0.7, 0), (1.95, 1), (4.3, 0), (5.5, 0), (6.6, 1)):
        coin(k, a + d * t + [0.02, 0.0, 0], (1, 0, 0), 0.52, 0.12, q, solid=False)
    k.block((-2.78, 1.9, 4.5), (0.36, 2.2, 7.0), "metal rail")
    for z, c in ((2.3, "titles:0"), (4.0, "titles:1")):                      # what they play here
        k.T("steel", mf.box(0.08, 1.44, 1.44).move(2.98, 1.38, z), CHROME); k.card(c, (2.93, 2.10, z), (-1, 0, 0), 1.28, 1.28); k.halo((2.8, 2.1, z), 1.2, "#fff0c8", 0.14, (-1, 0, 0))
    for z, c in ((3.15, "keys:0"), (6.3, "keys:1")):
        k.T("steel", mf.box(0.14, 0.70, 2.56).move(2.96, 0.60 if z < 5 else 1.55, z), CHROME); k.card(c, (2.88, 0.95 if z < 5 else 1.90, z), (-1, 0, 0), 2.40, 0.60)
    k.glow(mf.box(0.05, 0.05, 2.3).move(2.90, 2.34, 6.3), HOT, 1.2); k.lamp((2.2, 2.2, 6.3), HOT, 4.0, 4.5); k.T("black", mf.box(1.06, 1.56, 0.07).move(2.12, 0.94, 8.48)); k.lamp((1.9, 2.5, 7.5), "#fff0d0", 3.6, 3.5); k.glow(mf.box(0.8, 0.05, 0.08).move(2.12, 2.60, 8.42), "#fff0c8", 1.2)
    for x in (-1.9, 1.9):                                                    # a coin under each pedestal
        k.T("brass", mf.cylinder(0.72, 0.05, 24).move(x, 0, 5.0)); k.round_card("coin:0", (x, 0.056, 5.0), (0, 1, 0), 0.70, 24, up=(0, 0, 1)); ring_glow(k, x, 5.0, 0.84, AMBER, 0.06, 0.02, 24); k.lamp((x, 2.6, 5.0), "#fff0c8", 4.0, 4.0)
    k.paint("g_arrow", (0, 0, 3.7), (0, 1, 0), 0.62, 90, up=(0, 0, 1)); k.paint("sticker:1", (-1.95, 1.9, 8.48), (0, 0, -1), 0.40, 9); k.paint("sticker:5", (-2.30, 1.36, 8.48), (0, 0, -1), 0.38, -12); k.paint("sticker:9", (-1.74, 1.10, 8.48), (0, 0, -1), 0.36, 5); k.paint("g_mirrorball", (-1.75, 1.9, 0.52), (0, 0, 1), 1.35, 4); k.paint("g_bolt", (1.8, 1.9, 0.52), (0, 0, 1), 1.6, -8); k.paint("g_heart", (-2.24, 2.62, 8.48), (0, 0, -1), 0.6, 8); k.paint("c_scuff", (0.6, 0, 6.6), (0, 1, 0), 0.7, 70, up=(0, 0, 1))
    [k.glow(mf.box(0.06, 0.03, 7.6).move(e * 2.2, 3.55, 4.5), AMBER, 1.15) for e in (-1, 1)]


# =============================================================================================== 02 the hall
def dress02(k):
    k.into("02"); gallery(k); [ramp(k, *q) for q in RAMPS]; dance(k); mid = np.array([0, 0, CZ]); full = arc(0, 360, 7.5)
    sweep(k, ("glow", HOT), full, lambda a: P(IN - 0.012, a, UP - 0.20), lambda a: P(IN - 0.012, a, UP - 0.12), "in", collide=None, m=1); sweep(k, ("glow", AMBER), full, lambda a: P(WALL - 0.06, a, UP - THICK - 0.03), lambda a: P(WALL - 0.06, a, UP - THICK - 0.10), "in", collide=None, m=1)
    for i in range(8):
        rib(k, 22.5 + 45 * i, (HOT, AMBER)[i % 2])
    # the hub the arm hangs from
    k.T("steel", mf.torus(1.85, 0.16, 30, 6).move(0, 9.86, CZ), CHROME); k.T("black", mf.cylinder(1.45, 0.42, 24).move(0, 9.56, CZ)); k.glow(mf.torus(1.52, 0.05, 30, 4).move(0, 9.62, CZ), "#fff0d8", 1.3); k.halo((0, 9.4, CZ), 3.0, "#ffd8f0", 0.32, (0, -1, 0)); k.lamp((0, 9.0, CZ), "#ffd0e8", 150.0, 22.0, (0, 0, CZ), 52)
    # the lights: a ring of truss under the ceiling
    T = [P(9.3, 22.5 + 45 * i, 8.55) for i in range(8)]
    for i, (a, b) in enumerate(zip(T, T[1:] + T[:1])):
        k.truss(tuple(a), tuple(b), 0.30); k.T("steel", rod(tuple(a + [0, 1.05, 0]), tuple(a), 0.03)); m = (a + b) / 2; aim = mid + (mid - m) * np.array([0.30, 0, 0.30]); aim[1] = 0; k.flood(tuple(m - [0, 0.36, 0]), tuple(aim), (HOT, AMBER, UV, AMBER, HOT, "#ff8ac8", UV, AMBER)[i], 74.0, 19.0, 26.0, 0.72, 0.26, 0.11)
    # glass columns: bubbles rise in them
    for a in COLS:
        q = P(IN + 0.02, a); top = float(k.cur.roof(q[0], q[2])); k.pillar(q[0], q[2], top, 0.31, ("tubes", CYAN, 1.5), sides=12, cap=None); r = lambda y, w, h: k.T("steel", mf.lathe([(w, 0.0), (w * 1.12, h * 0.3), (w * 1.12, h * 0.7), (w, h)], 14, cap_ends=False).move(q[0], y, q[2]), CHROME)                              # noqa: E731,B023
        r(0.0, 0.42, 0.42); r(UP - 0.42, 0.40, 0.20); r(UP + 0.02, 0.40, 0.20); r(5.7, 0.36, 0.16); r(top - 0.50, 0.42, 0.50); k.halo((q[0], 1.6, q[2]), 1.25, CYAN, 0.20, tuple(P(0, 0) - P(1, a))); k.halo((q[0], 5.6, q[2]), 1.6, CYAN, 0.18, tuple(P(0, 0) - P(1, a))); n = unit(mid - np.array([q[0], 0, q[2]])); k.lamp((q[0] + n[0] * 0.7, 1.3, q[2] + n[2] * 0.7), CYAN, 5.5, 5.5); k.lamp((q[0] + n[0] * 0.8, 5.6, q[2] + n[2] * 0.8), CYAN, 9.0, 7.5)
    stage(k); bar(k); gates(k); walls(k); upstairs(k)
    for a in range(0, 360, 30):                                              # lamps under the gallery
        q = P(11.7, a + 15, UP - THICK - 0.02); k.T("steel", mf.cylinder(0.24, 0.07, 14).move(q[0], q[1] - 0.05, q[2]), CHROME); k.glow(mf.disc(0.18, 12).flip().move(q[0], q[1] - 0.056, q[2]), "#ffd890", 1.25); k.halo((q[0], q[1] - 0.14, q[2]), 0.8, "#ffcf7a", 0.26, (0, -1, 0)); k.lamp((q[0], q[1] - 0.35, q[2]), (AMBER, "#ff8ab8")[a // 30 % 2], 8.0, 6.5)
    for r, a, yaw, q in ((9.1, 28, 20, 0), (9.1, 332, -20, 1), (9.2, 207, 30, 1)):    # a little cover: tour cases somebody left
        p = P(r, a)
        with k.here(p[0], p[2], into(a) + yaw):
            k.tourcase(1.4, 0.75, 0.8, q); k.paint("sticker:%d" % (3 + q * 4), (0.32, 0.38, 0.412), (0, 0, 1), 0.34, 10)
    for x, z in HOLES:                                                       # the holes in the roof: bent chrome, black inside
        k.T("steel", mf.torus(1.20, 0.10, 20, 5).move(x, 9.96, CZ + z), CHROME); k.T("steel", mf.torus(1.36, 0.03, 20, 4).move(x, 9.93, CZ + z), HOT); ring = mf.torus(1.28, 0.028, 24, 4).move(x, 9.86, CZ + z); k.glow(ring, HOT, 1.3); k.halo((x, 9.7, CZ + z), 2.0, HOT, 0.26, (0, -1, 0)); k.lamp((x, 9.3, CZ + z), HOT, 9.0, 6.0)
        for i in range(5):
            a = 72.0 * i + 20 * x; u = np.array([math.sin(math.radians(a)), 0, math.cos(math.radians(a))]); c = np.array([x, 9.90, CZ + z]) + u * 1.1; k.T("steel", mf.beam(tuple(c), tuple(c - u * 0.30 - np.array([0, 0.42 + 0.1 * (i % 2), 0])), 0.34, 0.03), "#8f86b8")


def stage(k):
    with k.here(0, CZ, 0):
        k.mass(-3.4, 0, 8.7, 3.4, 0.4, 12.9, ("flutes", CHROME), ("planks", "#e08a4a"), name="wood stage"); k.steps((0, 0, 7.9), (0, 0.4, 8.7), 2.4, tread=("planks", "#c8703a"), style="steel", rails=False)
        k.glow(mf.box(6.7, 0.05, 0.03).move(0, 0.33, 8.68), AMBER, 1.25)
        for x in (-3.0, -2.2, -1.5, 1.5, 2.2, 3.0):                          # footlights
            k.T("black", mf.box(0.26, 0.16, 0.16).move(x, 0.4, 8.86)); k.glow(mf.box(0.20, 0.10, 0.02).move(x, 0.44, 8.95), "#fff0c8", 1.3); k.halo((x, 0.56, 9.02), 0.5, "#ffd890", 0.3, (0, 0, 1)); k.lamp((x, 0.7, 9.6), "#ffc070", 2.6, 4.5)
        for x, c in ((-1.0, HOT), (1.0, AMBER)):
            k.lamp((x * 2.4, 2.5, 10.6), c, 9.0, 6.0)
    A = arc(-15, 15, 3.75); sweep(k, ("weave", "#d89a3a"), A, lambda a: P(12.84, a, 0.40), lambda a: P(12.84, a, UP - THICK), "in", collide=None)                                                   # the loudspeaker behind the band
    p = P(12.70, 0, 1.68); k.round_card("burst", tuple(p), (0, 0, -1), 1.16, 32); k.T("brass", mf.torus(1.18, 0.07, 32, 5).rotate(x=90).move(*p)); k.halo(p - [0, 0, 0.3], 2.0, AMBER, 0.30, (0, 0, -1)); k.lamp((0, 1.8, CZ + 11.6), AMBER, 8.0, 6.0)
    for i in range(-3, 4):                                                   # chrome rays over the cloth
        if i:
            q = P(12.78, i * 4.6, 0.4); k.T("steel", mf.beam(tuple(q), tuple(P(12.78, i * 4.6 + (0.9 if i > 0 else -0.9), UP - THICK)), 0.12, 0.08), CHROME)
    for e in (-1, 1):
        p = P(11.75, 21.5 * e)
        with k.here(p[0], p[2], into(21.5 * e)):
            speaker(k, 1.15, 1.34, 0.9, 0, HOT); speaker(k, 1.15, 1.34, 0.9, 1.36, AMBER); k.paint("sticker:%d" % (1 if e < 0 else 11), (0.36 * e, 0.26, 0.47), (0, 0, 1), 0.30, 12 * e)
    for a in (-13, 0, 13):
        k.flood(tuple(P(10.35, a, UP - THICK - 0.22)), tuple(P(11.3, a * 0.5, 0.6)), (HOT, "#fff0d0", UV)[(a + 13) // 13], 9.0, 6.0, 44.0, 0.9, 0.15, 0.13)


def foot(k, q, r=0.21, h=0.70, n=10):
    """A pointed stem: you walk round it, and nobody can stand on it, so the way to a gift ends beside the table and not on top."""
    A = np.linspace(0, 2 * math.pi, n + 1); P_, I, N = [], [], []
    for a, b in zip(A[:-1], A[1:]):
        c = lambda t, rr, y: np.array([q[0] + rr * math.sin(t), y, q[2] + rr * math.cos(t)]); m = (a + b) / 2; j = len(P_); P_ += [c(a, r, 0.0), c(b, r, 0.0), c(b, 0.03, h), c(a, 0.03, h)]; N += [unit(np.array([math.sin(m), 0.25, math.cos(m)]))] * 4; I += [(j, j + 1, j + 2), (j, j + 2, j + 3)] if np.cross(P_[j + 1] - P_[j], P_[j + 2] - P_[j]) @ N[-1] > 0 else [(j, j + 2, j + 1), (j, j + 3, j + 2)]
    k._skin(mf.Mesh(np.array(P_), np.array(I), np.array(N), np.tile([[0.0, 0], [0.2, 0], [0.2, 1], [0, 1]], (n, 1))), ("flutes", CHROME), k.cur)


def bar(k):
    A = arc(143.5, 171.0, 5.5); sweep(k, ("flutes", CHROME), A, lambda a: P(11.32, a, 0), lambda a: P(11.32, a, 0.20), "in", m=1); sweep(k, ("pad", "#ffb040"), A, lambda a: P(11.3, a, 0.20), lambda a: P(11.3, a, 1.02), "in", m=1); sweep(k, ("planks", "#8a3a2a"), A, lambda a: P(11.12, a, 1.08), lambda a: P(12.98, a, 1.08), (0, 1, 0)); sweep(k, ("flutes", CHROME), A, lambda a: P(11.12, a, 1.0), lambda a: P(11.12, a, 1.08), "in", m=1); sweep(k, ("planks", "#6a2a20"), A, lambda a: P(11.12, a, 1.0), lambda a: P(11.3, a, 1.0), (0, -1, 0), m=1)
    sweep(k, ("glow", HOT), A, lambda a: P(11.29, a, 0.95), lambda a: P(11.29, a, 0.99), "in", collide=None, m=1)
    for a in (A[0], A[-1]):
        n = P(1, a + (-90 if a == A[0] else 90)) - P(0, 0); sweep(k, ("planks", "#8a3a2a"), np.linspace(11.12, 12.95, 3), lambda r: P(r, a, 0), lambda r: P(r, a, 1.08), n)                              # noqa: B023
    for a, b in zip(A[:-1], A[1:]):                                          # foot rail
        k.T("brass", mf.beam(tuple(P(11.05, a, 0.22)), tuple(P(11.05, b, 0.22)), 0.05, 0.05)); k.T("brass", mf.beam(tuple(P(11.05, a, 0.22)), tuple(P(11.32, a, 0.22)), 0.04, 0.04))
    for a, u, w in ((150, 0.12, 3.0), (165, -0.12, 3.0)):                    # bottles in front of a mirror
        p, n = W(a, u, 1.98, 0.06); k.card("mirror", tuple(p), tuple(n), w, 1.5); k.halo(p + n * 0.3, 1.9, "#ffcf7a", 0.18, tuple(n)); k.lamp(tuple(p + n * 0.9 + [0, 0.3, 0]), "#ffc070", 8.0, 5.0)
        for e in (-1, 1):
            q, _ = W(a, u + e * (w / 2 + 0.05), 1.18, 0.09); k.T("steel", mf.beam(tuple(q), tuple(q + [0, 1.6, 0]), 0.10, 0.10), CHROME)
    g = np.random.default_rng(12)
    for i, a in enumerate(np.linspace(145.5, 169, 12)):
        q = P(11.42 + 0.16 * (i % 3), a, 1.08); bottle(k, *q, (HOT, "#b8f03a", AMBER, "#fff0c8", CYAN, "#ff6a3a")[i % 6], float(g.uniform(0.20, 0.36)), float(g.uniform(0.035, 0.055)))
    for a in (148, 155.5, 163):
        q = P(10.75, a, 2.28); k.bell_lamp(q[0], q[1], q[2], UP - THICK, "#ffc45a", 9.0, 7.0, 0.27, 70, "red")
    for a in (140.5, 148, 155.5, 163, 170):                                  # five small tables with a lit top: here lie the gifts
        q = P(9.7, a); k.T("steel", mf.lathe([(0.30, 0.0), (0.28, 0.05), (0.06, 0.10), (0.05, 0.66), (0.33, 0.71), (0.35, 0.76), (0.33, 0.77)], 16, cap_ends=False).move(*q), CHROME); k.T("black", mf.disc(0.33, 16).move(q[0], 0.772, q[2])); ring_glow(k, q[0], q[2], 0.27, AMBER, 0.035, 0.778, 20); k.glow(mf.disc(0.13, 14).move(q[0], 0.778, q[2]), "#ffe2a8", 1.1); k.halo((q[0], 0.95, q[2]), 0.6, "#ffcf7a", 0.22, (0, 1, 0)); foot(k, q); k.lamp((q[0], 1.15, q[2]), "#ffcf7a", 1.6, 3.0)
    p, n = W(150, -1.0, 2.85, 0.1)
    c, n = P(11.0, 157, UP + 0.55), unit(P(0, 0) - P(1, 157)); s = np.array([n[2], 0, -n[0]]); L = lambda u, v: c + s * u + np.array([0, v, 0])                                                           # noqa: E731
    k.neon([L(-0.62, 0.70), L(0.62, 0.70), L(0.0, 0.0), L(-0.62, 0.70)], HOT, 5.0, 6.0, tuple(n), r=0.036); k.neon([L(0.0, 0.0), L(0.0, -0.45), L(-0.32, -0.52), L(0.32, -0.52), L(0.0, -0.45)], HOT, 0, 6.0, tuple(n), r=0.036); k.neon([L(-0.30, 0.36), L(0.30, 0.36)], AMBER, 0, 6.0, tuple(n), r=0.036); k.neon([L(0.05, 0.40), L(0.78, 1.10)], CYAN, 0, 6.0, tuple(n), r=0.03)      # the sign of the bar


def gates(k):
    for i, a in enumerate(GATES):
        q = P(WALL, a); portal(k, q[0], q[2], into(a), 3.0, 2.8, (HOT, AMBER)[i % 2], "steel", power=5.0); k.lamp(tuple(P(14.2, a, 1.9)), "#ff3a4a", 8.0, 5.0); p = P(11.2, a, 0.0); n = P(0, 0) - P(1, a); s = np.array([n[2], 0, -n[0]])
        for e in (-1, 1):                                                    # chevrons on the floor: here they come
            for j in range(2):
                c = p + n * (0.55 * j) + [0, 0.0, 0]; strip(k, tuple(c + n * 0.35), tuple(c + s * e * 0.75 - n * 0.10), (HOT, AMBER)[i % 2], 0.11)
    for a in UPS:
        q = P(WALL, a); portal(k, q[0], q[2], into(a), 2.4, 2.6, UV, "steel", y=UP, power=5.0); k.lamp(tuple(P(13.9, a, UP + 1.8)), "#8a3aff", 7.0, 5.0)
    for a in VENTS:                                                          # the covers of the vents lie beside them
        q = P(WALL, a)
        with k.here(q[0], q[2], into(a)):
            for x, y, w, h in ((-0.72, 0, 0.12, 1.06), (0.72, 0, 0.12, 1.06), (0, 0.96, 1.56, 0.12)):
                k.T("steel", mf.box(w, h, 0.12).move(x, y, 0.04), CHROME)
            k.glow(mf.box(1.3, 0.035, 0.02).move(0, 1.0, 0.11), CYAN, 1.2); k.halo((0, 0.5, 0.2), 0.9, CYAN, 0.18); k.lamp((0, 0.6, -0.7), CYAN, 3.0, 3.0)
            e = 1 if a in (30, 300) else -1; M = [((x, 0.02, 0.10 + 0.06), (x, 0.92, 0.10)) for x in np.linspace(-0.5, 0.5, 6) + e * 1.45]; [k.T("iron", mf.beam(*q_, 0.05, 0.03)) for q_ in M]; k.T("iron", mf.beam((e * 1.45 - 0.55, 0.90, 0.11), (e * 1.45 + 0.55, 0.90, 0.11), 0.07, 0.05)); k.T("iron", mf.beam((e * 1.45 - 0.55, 0.06, 0.17), (e * 1.45 + 0.55, 0.06, 0.17), 0.07, 0.05))


def walls(k):
    """What hangs downstairs, wall by wall (15 degrees each): murals, the list of songs, paint, a lot of stickers."""
    for a, u in ((195, 0.45), (210, -0.45)):                                 # the list of songs, with its buttons
        for e in (-1, 1):
            p, n = W(a, u + e * 0.72, 1.92, 0.07); k.T("steel", mf.box(1.40, 1.40, 0.06).transform(frame(p - np.array([0, 0.70, 0]) - n * 0.02, n)), CHROME); k.card("titles:%d" % (e > 0), tuple(p + n * 0.012), tuple(n), 1.28, 1.28)
        p, n = W(a, u, 0.86, 0.14); k.T("steel", mf.box(2.84, 0.72, 0.22).transform(frame(p - np.array([0, 0.36, 0]) - n * 0.03, n)), CHROME); k.card("keys:%d" % (a == 210), tuple(p + n * 0.085), tuple(n), 2.72, 0.66); k.halo(p + n * 0.4 + [0, 0.9, 0], 1.9, "#fff0c8", 0.16, tuple(n)); k.lamp(tuple(p + n * 1.0 + [0, 1.2, 0]), "#ffe0b0", 6.0, 5.0)
    for a in (90, 270):
        p, n = W(a, 0, 1.62, 0.03); k.card("dancers", tuple(p), tuple(n), 3.1, 1.55); k.lamp(tuple(p + n * 1.1 + [0, 0.5, 0]), "#ffd0e0", 7.0, 5.0)
    for a, u, c in ((60, 0.2, "poster_records"), (240, -0.2, "poster_micdrop"), (285, 0.3, "cocktail"), (75, -0.3, "cocktail")):
        p, n = W(a, u, 1.65); k.poster(c, tuple(p), tuple(n), 1.35, 1.35, spin=(3 if a < 180 else -4))
    g = np.random.default_rng(4); n = 0
    for a, us in ((60, (-1.3, 1.35)), (75, (0.75, 1.3)), (105, (-1.2, -0.5, 0.4, 1.2)), (165, (1.55,)), (180, (-1.56, 1.56)), (195, (-1.35,)), (240, (0.9, 1.4)), (255, (-1.2, 0.0, 0.9)), (285, (-0.9, -1.4)), (345, (-1.3,)), (15, (1.3,)), (210, (1.45,)), (120, (-1.3, 1.3))):
        for u in us:
            for y in ((0.95, 1.75, 2.35) if len(us) < 3 else (1.0, 1.9)):
                on(k, "sticker:%d" % (n * 5 % 12), a, u + g.uniform(-0.10, 0.10), y + g.uniform(-0.12, 0.12), float(g.uniform(0.34, 0.46)), float(g.uniform(-16, 16))); n += 1
    on(k, "g_guitar", 105, 0.05, 1.5, 1.7, 6); on(k, "g_note", 60, -1.25, 1.35, 0.5, 8) if False else None; on(k, "g_shout", 255, -0.5, 1.7, 1.5, -4)
    for c, r, a, h, s in (("splat:0", 9.0, 190, 0.8, 0), ("c_burn", 8.8, 350, 1.3, 20), ("splat:3", 8.9, 12, 0.7, 60), ("c_scuff", 9.0, 140, 0.8, 30), ("shards", 11.4, 215, 1.4, 0), ("c_oil", 8.7, 318, 0.9, 40), ("c_scuff", 11.6, 65, 0.8, 100)):
        q = P(r, a); k.paint(c, (q[0], 0, q[2]), (0, 1, 0), h, s, up=(0, 0, 1))


def upstairs(k):
    """The magazine behind the gallery: neon, a crack in the glass, coins and records as big as cars."""
    def sign(a, y, pts, color, scale=1.0, power=9.0, u0=0.0):
        c, n = W(a, u0, y, 0.16); s = np.array([-n[2], 0, n[0]]) * -1; s = np.array([math.cos(math.radians(a)), 0, -math.sin(math.radians(a))]); k.neon([tuple(c + s * u * scale + np.array([0, v * scale, 0])) for u, v in pts], color, power, 9.0, tuple(n), r=0.045)
    heart = [(0.062 * 16 * math.sin(t) ** 3, 0.066 * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))) for t in np.linspace(0, 2 * math.pi, 21)]; bolt_ = [(0.28, 1.0), (-0.56, -0.12), (-0.08, -0.08), (-0.30, -1.0), (0.58, 0.20), (0.08, 0.16), (0.28, 1.0)]; note_ = [(-0.36, -0.60), (-0.36, 0.70), (0.80, 1.00), (0.80, -0.36)]; ring_ = lambda r, x=0.0, y=0.0, n=10: [(x + r * math.cos(t), y + r * math.sin(t)) for t in np.linspace(0, 2 * math.pi, n + 1)]                     # noqa: E731
    sign(0, 5.9, heart, HOT, 1.35, 22.0); sign(0, 5.9, bolt_, AMBER, 0.78, 0); sign(45, 5.9, note_, AMBER, 1.0, 9.0); sign(45, 5.9, ring_(0.24, -0.60, -0.62), AMBER, 1.0, 0); sign(45, 5.9, ring_(0.24, 0.56, -0.38), AMBER, 1.0, 0); sign(315, 5.9, bolt_, HOT, 1.25, 9.0)
    sign(180, 6.0, ring_(1.30, 0, 0, 20), HOT, 1.0, 14.0); sign(180, 6.0, ring_(0.42, 0, 0, 12), AMBER, 1.0, 0); sign(180, 6.0, [(math.cos(t) * 0.92, math.sin(t) * 0.92) for t in np.linspace(0.3, 1.5, 7)], "#ffffff", 1.0, 0); sign(180, 6.0, [(math.cos(t) * 0.92, math.sin(t) * 0.92) for t in np.linspace(3.4, 4.6, 7)], "#ffffff", 1.0, 0)
    p, n = W(225, 0.2, 5.9); torn(k, tuple(p + n * 0.02), tuple(n), 2.5, 1, light=CYAN); k.lamp(tuple(p + n * 1.2), CYAN, 22.0, 9.0); p, n = W(120, -0.4, 6.1); torn(k, tuple(p + n * 0.02), tuple(n), 1.7, 4, light=AMBER); k.lamp(tuple(p + n * 1.0), AMBER, 9.0, 7.0)
    for a, u, y, r, t, c in ((240, 0.9, 7.0, 1.15, 34, HOT), (150, 0.3, 6.4, 1.35, -28, AMBER), (300, -0.4, 6.6, 1.0, 50, CYAN), (75, 0.4, 6.9, 1.1, -40, HOT)):                                       # records thrown so hard that they stuck
        p, n = W(a, u, y); s = np.array([math.cos(math.radians(a)), 0, -math.sin(math.radians(a))]); ax = unit(np.array([0, math.cos(math.radians(t)), 0]) + s * math.sin(math.radians(t)) + n * 0.25); c0 = p + n * r * 0.35; M = np.asarray(frame(c0, ax, tuple(n))); k.T("rubber", mf.cylinder(r, 0.05, 28).move(0, -0.025, 0).rotate(x=90).transform(M)); [k.inked(mf.cylinder(r * 0.36, 0.02, 18).rotate(x=90).move(0, 0, e * 0.03 - 0.01).transform(M), rgb(c)) for e in (-1, 1)]
        k.paint("c_crack:0", tuple(p), tuple(n), r * 1.5, t, off=0.03)
    p = P(12.35, 105, UP); n = unit(P(0, 0) - P(1, 105)); coin(k, p + [0, 1.02, 0], n * 0.96 + np.array([0, 0.28, 0]), 1.05, 0.18, 0); p = P(12.3, 203, UP); n = unit(P(0, 0) - P(1, 203)); coin(k, p + [0, 0.92, 0], n * 0.95 + np.array([0, 0.30, 0]), 0.95, 0.18, 1); p = P(11.9, 212, UP + 0.10); coin(k, p, (0.1, 1, 0.05), 0.8, 0.18, 0)
    C = [P(IN + 0.02, a, 5.55) for a in COLS]                               # strings of bulbs from column to column
    for i, (a, b) in enumerate(zip(C, C[1:] + C[:1])):
        k.bulbs(tuple(a), tuple(b), 9, "#ffcf7a", 0.55, 0.0, 1.0, 100, hues=("#ffcf7a", "#ff8ab8", "#ffcf7a"))
    g = np.random.default_rng(9)
    for i, a in enumerate((30, 60, 330, 285, 255, 165, 195, 210, 105, 135)):
        c = ("g_crown", "g_bolt", "g_eyes", "g_hand", "g_mirrorball", "sticker:5", "sticker:2", "g_wave", "g_shout", "g_heart")[i]; h = (1.5, 1.7, 0.8, 1.2, 1.7, 1.0, 1.0, 0.8, 1.5, 1.2)[i]; on(k, c, a, float(g.uniform(-0.5, 0.5)), UP + 1.45, h, float(g.uniform(-9, 9)))


GAIN = {"01": 0.26, "02": 0.29}                                              # all lamps of a room louder or quieter


def assemble(k):
    for key, m, d in (("01", marks01, dress01), ("02", marks02, dress02)):
        n = len(k.lamps); m(k); d(k); k.lamps[n:] = [(p, c, w * GAIN[key], *q) for p, c, w, *q in k.lamps[n:]]


def sharp(look=pr.rk.Look):
    """The offline camera takes a picture sheet for a tile of one meter and blurs it. Here it looks as closely as the headset does."""
    old = look.sample; look.sample = lambda me, name, uv, lod: old(me, name, uv, np.minimum(lod * 0.12, 0.004) if "pit4_" in name else lod)


def views(k):
    k.view("01-a", "01", (0, 1.65, 1.7), (0.2, 1.6, 8), 95); k.view("01-b", "01", (0.6, 1.65, 7.8), (-0.6, 1.5, 0.6), 95); c = lambda r, a, y=1.65: tuple(P(r, a, y))                                                                                                  # noqa: E731
    k.view("02-a", "02", c(10.6, 180), c(6, 0, 3.4), 105); k.view("02-b", "02", c(6.0, 20), c(11, 160, 1.6), 100); k.view("02-c", "02", c(11.8, 250, UP + 1.65), c(5, 80, 1.5), 105); k.view("02-d", "02", c(3, 200), c(11, 95, 2.2), 105); k.view("02-e", "02", c(1.0, 180), c(3.5, 0, 9), 110)


if __name__ == "__main__":
    art.materials(K, ["chess", "pad", "sleeves", "flutes", "panel", "planks", "weave", "tubes"]); sharp(); pk.run(K, plan, assemble, views)
