#!/usr/bin/env python3
"""RELAY's rooms. Runs the untouched build_relay.py with STRUCK (coat_relay.py) and LONG WAVE (coat_relay3.py) and prints the insides (pictures: coat_relay4_art.py):

  the SAUCER     gold: a wall of gauges that are eyes round the core, a compass for a ceiling, windows with teeth
  four bunkers   east red with a gull, west green with an angler, the battery blue with a sea serpent, the listening post pink with a bat
  the hall       orange: the dynamo giant, suns round both skylights, the three generators have faces
  four huts      the inside of a whale, each in its own color; the two halves of the wreck are scaled inside

Walls, floors and ceilings keep their colliders; only the drawn triangles are lifted and printed anew (compare_play.py). No new material: the page of the
old murals grew to the right, the page of the posters shrank.
  coat_relay4.py [--dry] [--check] [--look[=a,b]]        put.py installs"""
import json
import math
import os
import sys

import numpy as np

import coat_relay3 as r3
import coat_relay4_art as art
import coatbase_b as cb
from coat_rooms import Print, grid, rep, tiles, tint, wall
from coatkit_b import mf

SLUG = "relay"; LANE = r3.LANE; UP = r3.UP; W3 = r3.W3; DRY = "--dry" in sys.argv; r3.DRY = False
BUDGET = 149800                                                               # triangles in view; the limit is 150,000


# ================================================================================================= the rooms
ROOMS = [dict(name="east bunker", mural="gull", hue="#ff5a3c", floor=(0.62, 0.34, 0.40), dado="d_wave", dtint="#ffd9a0", ceil="#ff7a48", edge="#ffc921", lamp=(1.0, 0.86, 0.74)),
         dict(name="west bunker", mural="angler", hue="#35c4a8", floor=(0.26, 0.48, 0.52), dado="d_wave", dtint="#d8ffe4", ceil="#58dcae", edge="#ffc921", lamp=(0.84, 1.0, 0.92)),
         dict(name="battery", mural="serpent", hue="#4a86ff", floor=(0.32, 0.38, 0.70), dado="d_bolt", dtint="#cfe0ff", ceil="#6f9cff", edge="#f0761f", lamp=(0.86, 0.94, 1.0)),
         dict(name="listening post", mural="bat", hue="#ff6fb4", floor=(0.58, 0.34, 0.56), dado="d_bolt", dtint="#ffe0ee", ceil="#ff7cc0", edge="#ffc921", lamp=(1.0, 0.86, 0.94), dim=0.90)]


def bunkers(S, p):
    G = S.G; t = 0.7
    for (M, w, d, h), R in zip(G["BUNKERS"], ROOMS):
        A, o = M[:3, :3], M[:3, 3]; L = lambda P: (P - o) @ A                                             # noqa: E731, B023
        q_ = R.get("dim", 1.0); hue, deep, top_, low_, pic = tint(R["hue"], 0.76 * q_), tint(R["edge"], 0.92), tint(R["ceil"], 0.64 * q_), tint(R["dtint"], 0.80 * q_), (0.84 * q_,) * 3; wi, di = w / 2 - t, d / 2 - t

        def inside(c, fn):
            q = L(c); return (np.abs(q[:, 0]) < w / 2 - 0.05) & (np.abs(q[:, 2]) < d / 2 - 0.05) & (q[:, 1] > -0.1) & (q[:, 1] < h + 0.1)      # noqa: B023
        T = p.lift("conc", inside); q = L(T[:, :, :3].reshape(-1, 3)).reshape(-1, 3, 3); n = T[:, :, 3:6].mean(1) @ A; done = np.zeros(len(T), bool)
        k = n[:, 1] > 0.8; low = k & (q[:, :, 1].max(1) < 0.2); p.keep("conc", p.cells(T[low], q[low][:, :, [0, 2]], np.linspace(-1, 1, 5) * (w / 2 + 1.2), np.linspace(-1, 1, 5) * (d / 2 + 1.2), rep("swell", R["floor"]), True)); done |= low
        k = (n[:, 1] < -0.8) & (q[:, :, 1].min(1) > h - 0.1); us, vs = np.linspace(-1, 1, 5) * (w / 2 + 0.7), np.linspace(-1, 1, 5) * (d / 2 + 0.7); e = [(1, 0.5), (0.5, 0), (0, 0.5), (0.5, 1)]; p.keep("conc", p.cells(T[k], q[k][:, :, [0, 2]], us, vs, lambda i, j: ("sun", e[i], e[j], top_), True)); done |= k             # noqa: B023
        for ax, side, lim in ((0, -1, wi), (0, 1, wi), (2, 1, di), (2, -1, di)):
            k = (n[:, ax] * -side > 0.8) & (np.abs(q[:, :, ax] - side * lim).max(1) < 0.03); al = 2 - ax; sgn = {(0, -1): -1, (0, 1): 1, (2, 1): 1, (2, -1): -1}[(ax, side)]; sgn = sgn * (1 if ax == 2 else -1); half = di if ax == 0 else wi; Q = np.stack([q[k][:, :, al] * sgn, q[k][:, :, 1]], 2); rows = [(R["dado"], 0.0, 1.15, 4.0, 0.0, low_, False, False), ("t_drip", h - 0.4, h, 4.0, 0.0, top_, False, False)]
            if (ax, side) == (0, -1):                                        # the loud wall
                a = 2 * half; T2, Q2 = T[k], Q; s = np.linspace(-half, half, 5); T2, Q2 = (p.cells(T2, Q2, s, [0.0, 0.42, h], lambda i, j: (R["mural"], (i / 4, (i + 1) / 4), (0, 1), pic) if j else ("t_beads", (i * a / 4 / 4.0 % 1, i * a / 4 / 4.0 % 1 + a / 16.0), (0, 1), deep * 1.0) if i * a / 4 / 4.0 % 1 + a / 16.0 <= 1 else ("t_beads", (0, a / 16.0), (0, 1), deep * 1.0))), None; wall(p, "conc", T2, Q2, [])              # noqa: B023
            elif (ax, side) == (2, 1):                                       # the slit: teeth of ink hang over it
                wall(p, "conc", T[k], Q, rows + [("jamb", 2.1, 2.42, 2.4, 0.0, deep, True, False), ("rain", 1.15, h - 0.4, 2.5, 0.0, hue, False, False)])
            else:
                wall(p, "conc", T[k], Q, rows + [("rain", 1.15, h - 0.4, 2.5, 0.0, hue, False, False, h - 1.55)])
            done |= k
        if (~done).any():                                                    # the cheeks of doors and slit
            T2 = T[~done]; p.cells(T2, np.zeros((len(T2), 3, 2)) + 0.5, [0, 1], [0, 1], lambda i, j: ("jamb", (0.18, 0.22), (0.02, 0.03), deep * 0.8))         # noqa: B023
        X, Z = A[:, 0], A[:, 2]; at = lambda x, y, z: o + A @ np.array([x, y, z])                                                                                  # noqa: E731, B023
        for (c, r, top, half) in ((np.array([0, 0, -di + 0.035]), -X, 2.6, 1.5), (np.array([wi - 0.035, 0, di - 1.3]), -Z, 2.5, 1.3)):                              # ink round the doors
            f = 0.42
            for s in (-1, 1):
                m = at(*c) + r * s * (half + f / 2) + UP * (top / 2)
                if abs(float((m - o) @ (Z if abs(r @ Z) > 0.5 else X))) > (di if abs(r @ Z) > 0.5 else wi) - f / 2 + 0.02:
                    continue
                p.quad(m, r, UP, f, top, "jamb", deep, (0, 1) if s < 0 else (1, 0), (0, 1))
            [p.quad(at(*c) + UP * (top + f / 2) + r * s * (half + f) / 2, r, UP, half + f, f, "jamb", deep, (0, (half + f) / 2.4), (1, 0), True) for s in (-1, 1)]
        for i, q_ in enumerate(G["LAMPS"]):                                  # the bulb burns in the color of the room, the lamp by the door shows it to the outside
            v = L(q_[0][None])[0]
            if abs(v[0]) < w / 2 and abs(v[2]) < d / 2 + 2.2 and 0 < v[1] < h:
                G["LAMPS"][i] = (q_[0], np.array(R["lamp"]) if abs(v[2]) < d / 2 else tint(R["hue"]) * 0.6 + 0.4, *q_[2:])
        p.done(R["name"])


def saucer(S, p):
    G = S.G; x, _, z = G["MS"]; sg = G["SG"]; O = np.array([x, 0, z])
    ang = lambda P: np.arctan2(P[..., 0] - x, P[..., 2] - z)                                              # noqa: E731
    rad = lambda P: np.hypot(P[..., 0] - x, P[..., 2] - z)                                                # noqa: E731
    out = lambda c, fn: ((c - O) * fn * [1, 0, 1]).sum(1) / np.maximum(rad(c), 1e-6)                      # noqa: E731

    def turned(P):                                                           # angles of a triangle's corners without the jump
        a = ang(P); m = ang(P.mean(1))[:, None]; return m + (a - m + math.pi) % (2 * math.pi) - math.pi
    T = p.lift("conc", lambda c, fn: (rad(c) < 3.3) & (c[:, 1] > sg) & (c[:, 1] < 131.5) & (out(c, fn) > 0.8)); a = turned(T[:, :, :3]); a0 = float(np.unique(np.round(a, 5)).min()); s = 2 * math.pi / 20; Q = np.stack([-a, T[:, :, 1]], 2); us = -(a0 % s) + s * np.arange(-24, 25); us = us + (np.round(Q[0, 0, 0] - us, 9).min() * 0)
    k = int(np.argmin(np.abs((Q[0, 0, 0] - us + s / 2) % s - s / 2))); us = us + ((Q[0, 0, 0] - us[k] + s / 2) % s - s / 2); rest = p.cells(T, Q, us, [sg, 128.7, 131.4], lambda i, j: ("gauges", ((i % 10) / 10, (i % 10 + 1) / 10), ((0, 0.5), (0.5, 1))[j], (0.98, 0.98, 0.98))); p.keep("conc", rest)
    n = [0]

    def poster(c, fn):
        k = (rad(c) < 3.6) & (np.abs(c[:, 1] - sg - 3.2) < 1.4); n[0] += int(k.sum()); return k
    p.lift("decal", poster)                                                  # the posters would hang over the eyes
    T = p.lift("conc", lambda c, fn: (rad(c) < 20.7) & (np.abs(c[:, 1] - sg) < 0.05) & (fn[:, 1] > 0.8)); rim = T[:, :, :3].reshape(-1, 3); rim = rim[rad(rim) > 20.5]; rim = rim[np.unique(np.round(ang(rim), 3), return_index=True)[1]]; p.cells([np.concatenate([rim, np.tile([0, 1.0, 0], (len(rim), 1)), np.ones((len(rim), 6)), rim[:, [0, 2]] - [x, z]], 1)], None, np.arange(-22.5, 23, 5), np.arange(-22.5, 23, 5), rep("swell", (0.72, 0.54, 0.36)))
    T = p.lift("conc", lambda c, fn: (rad(c) < 15.0) & (np.abs(c[:, 1] - 131.38) < 0.05) & (fn[:, 1] < -0.8)); a = turned(T[:, :, :3]); a0 = float(a[0, int(np.argmax(rad(T[0, :, :3])))]); i = np.floor((ang(T[:, :, :3].mean(1)) - a0) / s).astype(int); m = a0 + (i + 0.5) * s; d = np.stack([np.sin(m), np.cos(m)], 1); lat = np.stack([-d[:, 1], d[:, 0]], 1); P = T[:, :, [0, 2]] - [x, z]; Q = np.stack([np.einsum("ijk,ik->ij", P, lat) / 4.752 + 0.5 , (np.einsum("ijk,ik->ij", P, d) - 3.0) / 12.0], 2)
    for odd, col in ((0, tint(art.GOLD, 0.80)), (1, np.array([0.50, 0.30, 0.92]))):
        k = i % 2 == odd; p.keep("conc", p.cells(T[k], Q[k], [-0.2, 1.2], [-0.05, 0.33, 0.66, 1.05], lambda u, v: ("dome", (-0.2, 1.2), ((-0.05, 0.33), (0.33, 0.66), (0.66, 1.05))[v], col), True))     # noqa: B023
    T = p.lift("conc", lambda c, fn: (np.abs(rad(c) - 14.6) < 0.75) & (out(c, fn) < -0.8) & (c[:, 1] > sg - 0.02) & (c[:, 1] < 131.45)); f = -T[:, :, 3:6].mean(1); f[:, 1] = 0; f /= np.linalg.norm(f, axis=1, keepdims=True); lat = np.stack([f[:, 2], -f[:, 0]], 1); P = T[:, :, [0, 2]] - [x, z]; Q = np.stack([-np.einsum("ijk,ik->ij", P, lat), T[:, :, 1] - sg], 2); w = 2.92
    red, bone = tint("#ff5a3c", 1.1), tint("#fff0cf", 1.05); p.keep("conc", p.cells(T, Q, [-w, w], [-0.05, 0.96, 3.69, 5.42], lambda i, j: None if j == 1 else ("d_teeth", (0, 1), (0, 1) if j == 0 else (1, 0), red if j == 0 else bone)))
    for a in (20, 80, 200, 260):                                             # the desks look back
        d = np.array([math.sin(math.radians(a)), 0, math.cos(math.radians(a))]); r = np.cross(UP, d); c0 = O + d * 5.2; T = p.lift("iron", lambda c, fn: (np.abs((c - c0) @ d) < 0.52) & (np.abs((c - c0) @ r) < 1.52) & (np.abs(c[:, 1] - sg - 0.475) < 0.5) & (np.abs(fn[:, 1]) < 0.3)); N = T[:, :, 3:6].mean(1); e = np.cross(UP, N); Q = np.stack([np.einsum("ijk,ik->ij", T[:, :, :3] - c0, e), T[:, :, 1] - sg], 2); wide = np.abs(N @ d) > 0.7       # noqa: B023
        for k, hw, uu in ((wide, 1.5, (0, 1)), (~wide, 0.5, (0.25, 0.5))):
            p.keep("iron", p.cells(T[k], Q[k], [-hw, hw], [0, 0.95], lambda i, j: ("d_dials", uu, (0, 1), tint("#ffd76a", 1.1))))                                                           # noqa: B023
    p.done("saucer"); print("    %d poster triangles off the core" % n[0])


def hall(S, p):
    G = S.G; x0, x1, z0, z1, y = G["HALL"]; roof = G["ROOF"]; inn = lambda c, e: (c[:, 0] > x0 - e) & (c[:, 0] < x1 + e) & (c[:, 2] > z0 - e) & (c[:, 2] < z1 + e)      # noqa: E731
    T = p.lift("conc", lambda c, fn: inn(c, 3) & (np.abs(c[:, 1] - y - 0.04) < 0.05) & (fn[:, 1] > 0.8)); tiles(p, "conc", T, T[:, :, [0, 2]] - [x0, z0], 6.0, rep("swell", (0.72, 0.46, 0.40)))
    T = p.lift("conc", lambda c, fn: inn(c, 1) & (np.abs(c[:, 1] - roof + 0.5) < 0.06) & (fn[:, 1] < -0.8)); Q = T[:, :, [0, 2]]; us = np.arange(60.0, 133, 6); vs = np.array([-6.7, -6, 3, 12, 21, 30, 30.7]); e = [(0.5, 0), (0, 0.5), (0.5, 1), (1, 0.5)]; g = lambda i: e[(i + 2) % 4]                 # noqa: E731
    ex = [(1, 0.5), (0.5, 0), (0, 0.5), (0.5, 1)]; vz = [(0.95, 1), (1, 0.5), (0.5, 0), (0, 0.5), (0.5, 1), (1, 0.95)]; del g; p.keep("conc", p.cells(T, Q, us, vs, lambda i, j: ("sun", ex[(i - 2) % 4], vz[j], tint("#ffa030", 0.86))))
    for ax, side, lim in ((2, -1, z0), (2, 1, z1), (0, -1, x0), (0, 1, x1)):
        T = p.lift("brick", lambda c, fn: inn(c, -0.2) & (fn[:, ax] * -side > 0.8) & (np.abs(c[:, ax] - lim + side * 0.35) < 0.08) & (c[:, 1] > y - 0.1) & (c[:, 1] < roof))              # noqa: B023
        sgn = 1 if (ax, side) in ((2, 1), (0, -1)) else -1; Q = np.stack([T[:, :, 2 - ax] * sgn, T[:, :, 1] - y], 2)
        if ax == 2:
            a = Q[:, :, 0]; rest = p.cells(T, Q, grid(float(a.min()), float(a.max()), 6.0, 0.0), [0.0, 2.4], rep("d_bolt", tint("#ffc27a", 1.1))); wall(p, "brick", rest, None, [])
        else:
            for lo in (-5.65, 20.0):                                         # two walls beside each gate: the giant, and the eyes again
                a = sorted((lo * sgn, (lo + 9.65) * sgn)); big = (lo < 0) == (side < 0); k = (Q[:, :, 0].mean(1) > a[0] - 0.2) & (Q[:, :, 0].mean(1) < a[1] + 0.2); s = np.linspace(a[0], a[1], 5); v = (2.4, 6.4, 10.4) if big else (2.4, 5.0, 7.6)
                rest = p.cells(T[k], Q[k], s, [0.0, v[0], v[1], v[2]], lambda i, j: ("d_teeth", ((i * 0.5) % 1, (i * 0.5) % 1 + 0.5), (0, 1), tint("#ffc27a", 1.1)) if j == 0 else ("giant" if big else "gauges", (i / 4, (i + 1) / 4), ((j - 1) / 2, j / 2), (1.14, 1.14, 1.14)))              # noqa: B023
                T2, Q2 = rest, None; wall(p, "brick", T2, Q2, [("t_drip", 13.6, 15.6, 12.0, 0.0, tint("#ff8a3c", 1.05), False, False)])
    for tx, tz in ((78.0, 1.6), (96.0, 22.6), (114.0, 1.6)):                 # a hub for a nose, two dials, a row of teeth: the generators are awake
        cy = y + 4.2; n = np.array([1.0, 0, 0]); X = lambda r: tx + 4.0 + (3.3 - r) * 0.2 / 1.7 + 0.05     # noqa: E731, B023
        for s, w in ((-1, (1.55, 3.45, 1.02)), (1, (6.75, 3.25, 1.10))):
            p.eye(np.array([X(1.75), cy + 1.55, tz + s * 1.42]), n + [0, 0.02, 0], 0.98, w)
        a = np.radians(np.linspace(205, 335, 8)); P, U = [], []
        for i, q in enumerate(a):
            for r, v in ((1.68, 0), (3.12, 1)):
                P.append((X(r), cy + r * math.sin(q), tz - r * math.cos(q))); U.append((i / 7 * 0.875, v))
        U = np.array(U); p.add(r3.mesh(P, [t for i in range(7) for t in ((2 * i, 2 * i + 1, 2 * i + 3), (2 * i, 2 * i + 3, 2 * i + 2))], n, art.uv("d_teeth", U[:, 0], U[:, 1]), tint("#ffe9c0", 1.05)))
    p.done("hall")


HUTC = [("#ff7e5c", (0.62, 0.40, 0.38)), ("#5cb4ff", (0.34, 0.46, 0.64)), ("#ffcf30", (0.62, 0.52, 0.30)), ("#62e06a", (0.34, 0.54, 0.38))]


def huts(S, p):
    G = S.G
    for k, ((hx, hz, yaw), gy) in enumerate(zip(G["HUTS"], G["HUT_Y"])):
        M = G["at"](hx, gy, hz, yaw); A, o = M[:3, :3], M[:3, 3]; L = lambda P: (P - o) @ A               # noqa: E731, B023

        def lining(c, fn):
            q, n = L(c), fn @ A; r = np.hypot(q[:, 0], q[:, 1] - 0.1); return (r > 2.95) & (r < 3.2) & (np.abs(q[:, 2]) < 5) & (q[:, 1] > 0) & ((q[:, 0] * n[:, 0] + (q[:, 1] - 0.1) * n[:, 1]) / r < -0.8)          # noqa: B023
        T = p.lift("iron", lining, 0.30); q = L(T[:, :, :3].reshape(-1, 3)).reshape(-1, 3, 3); a = np.arctan2(q[:, :, 1] - 0.1, q[:, :, 0]) / math.pi * 2; a = np.where(a < -1, a + 4, a); p.keep("iron", p.cells(T, np.stack([a, q[:, :, 2]], 2), [-0.01, 1, 2.01], np.arange(-5.0, 5.1, 2.0), lambda i, j: ("ribs", ((0, 1), (1, 0))[i], (0, 1), tint(HUTC[k][0], 0.66))))          # noqa: B023
        T = p.lift("conc", lambda c, fn: (np.abs(L(c)[:, 0]) < 3.9) & (np.abs(L(c)[:, 2]) < 5.8) & (np.abs(L(c)[:, 1] - 0.1) < 0.05) & (fn[:, 1] > 0.8)); q = L(T[:, :, :3].reshape(-1, 3)).reshape(-1, 3, 3); tiles(p, "conc", T, q[:, :, [0, 2]], 2.5, rep("check", HUTC[k][1]))          # noqa: B023
    p.done("huts")


def wreck(S, p):
    G = S.G; old = lambda cell: (lambda a, b: np.stack([(cell % 2 / 2 + 0.004 + 0.492 * a) * 0.5, 1 - (cell // 2 + 1) / 2 + 0.004 + 0.492 * b], -1))                                  # noqa: E731
    for name, L_, dy, bz, bh, col, fl, cell in (("bow", 39.0, 8.6, 26.45, 7.0, "#8fd86a", (0.42, 0.58, 0.40), 3), ("stern", 31.0, 7.6, 21.65, 5.8, "#b79cff", (0.50, 0.42, 0.66), 0)):
        M = G["SHIPM"][name]; A, o = M[:3, :3], M[:3, 3]; L = lambda P: (P - o) @ A                       # noqa: E731, B023

        def skin(c, fn):
            q, n = L(c), fn @ A; return (np.abs(q[:, 0]) < 6.6) & (q[:, 2] > 0) & (q[:, 2] < bz) & (q[:, 1] > -1.6) & (q[:, 1] < dy + 0.6) & (n[:, 0] * np.sign(q[:, 0]) < -0.5) & (np.abs(q[:, 0]) > 2.0)      # noqa: B023
        T = p.lift("iron", skin, 0.5); q = L(T[:, :, :3].reshape(-1, 3)).reshape(-1, 3, 3); p.keep("iron", p.cells(T, q[:, :, [2, 1]], np.arange(0, 41, 4.0), np.arange(1.6, 14, 4.0), rep("swell", tint(col, 0.72))))
        T = p.lift("iron", lambda c, fn: (np.abs(L(c)[:, 0]) < 5.4) & (L(c)[:, 2] > -1) & (L(c)[:, 2] < 27) & (np.abs(L(c)[:, 1] - 1.6) < 0.05) & ((fn @ A)[:, 1] > 0.8)); q = L(T[:, :, :3].reshape(-1, 3)).reshape(-1, 3, 3); tiles(p, "iron", T, q[:, :, [0, 2]], 3.4, rep("check", fl))        # noqa: B023
        T = p.lift("iron", lambda c, fn: (np.abs(L(c)[:, 0]) < 5.4) & (np.abs(L(c)[:, 2] - bz) < 0.06) & ((fn @ A)[:, 2] < -0.8)); q = L(T[:, :, :3].reshape(-1, 3)).reshape(-1, 3, 3); w = bh - 0.4; Q = np.stack([-q[:, :, 0], q[:, :, 1]], 2); T, Q = (p.cells(T, Q, np.linspace(-w / 2, w / 2, 3), np.linspace(1.6, 1.6 + w, 3), lambda i, j: (old(cell), (i / 2, i / 2 + 0.5), (j / 2, j / 2 + 0.5), (0.92, 0.92, 0.92)))), None; tiles(p, "iron", T, Q, 4.0, rep("swell", tint(col, 0.72)), (0.0, 1.6))     # noqa: B023
    p.done("the wreck")


# ================================================================================================= pages
def grow(G):
    """The mural page gets a right half; the poster page folds up: eight papers in half the width, four sprays as they were."""
    tg, MAT, s = G["tg"], G["MAT"], G["s"]; rev = cb.hashlib.sha1(open(art.__file__, "rb").read()).hexdigest()[:10]; mu, de = MAT["mural"], MAT["decal"]; old, oldp, dec, decp = tg.GENERATORS[mu.gen], dict(mu.params), tg.GENERATORS[de.gen], dict(de.params); KEEP = {8: 0, 9: 1, 10: 2, 15: 3}

    def rooms(size=2048, rev="", **_):
        a = old(size=1024, **oldp)["albedo"]; assert a.shape[:2] == (1024, 1024); return tg.out(np.concatenate([a, art.page()], 1), None, 0.85)

    def papers(size=1024, rev="", **_):
        d = dec(size=1024, **decp); A = np.concatenate([d["albedo"], np.broadcast_to(d.get("alpha", np.ones((1024, 1024))), (1024, 1024))[..., None]], 2); o = np.zeros((512, 1024, 4)); at = lambda c: A[256 * (c // 4):256 * (c // 4) + 256, 256 * (c % 4):256 * (c % 4) + 256]    # noqa: E731
        for c in range(8):
            q = at(c); w = np.maximum(q[..., 3:], 1e-3); m = np.concatenate([q[..., :3] * w, w], 2).reshape(256, 128, 2, 4).mean(2); o[:256, 128 * c:128 * c + 128] = np.concatenate([m[..., :3] / m[..., 3:], np.where(m[..., 3:] > 2e-3, m[..., 3:], 0)], 2)
        for c, k in KEEP.items():
            o[256:, 256 * k:256 * k + 256] = at(c)
        return tg.out(o[..., :3], None, 0.85, alpha=o[..., 3])
    tg.GENERATORS.update(rl4_rooms=rooms, rl4_papers=papers); mu.gen, mu.params, mu.size = "rl4_rooms", dict(rev=rev), 2048; de.gen, de.params = "rl4_papers", dict(rev=rev); mu._mean = de._mean = None
    for it in s.items:
        m = it.mesh
        if s.mats[it.mat] is mu:
            m.UV[:, 0] *= 0.5
        elif s.mats[it.mat] is de and m.nt:
            U = m.UV.astype(float); c = np.zeros(len(U), int); c[m.I.reshape(-1)] = np.repeat(np.floor(U[m.I].mean(1)[:, 0] * 4).astype(int) + 4 * np.floor((1 - U[m.I].mean(1)[:, 1]) * 4).astype(int), 3); fu, fv = U[:, 0] * 4 - c % 4, (1 - U[:, 1]) * 4 - c // 4; k = np.array([KEEP.get(int(v), -1) for v in c]); assert ((c < 8) | (k >= 0)).all(); m.UV[:, 0] = np.float32(np.where(c < 8, (c + fu) / 8, (k + fu) / 4)); m.UV[:, 1] = np.float32(1 - np.where(c < 8, fv / 2, 0.5 + fv / 2))


def coat(G):
    r3.coat(G); S = r3.coat.S; t, b = S.t, S.b; grow(G); p = Print(S, art.uv); saucer(S, p); bunkers(S, p); hall(S, p); huts(S, p); wreck(S, p); G["GEO_LIMIT"] += max(0, S.b - b) + 120000; G["TRI_BUDGET"] = BUDGET; s = G["s"]; print("  rooms: %+d triangles, %+.0f KiB" % (S.t - t, (S.b - b) / 1024))
    if DRY:
        vis = {}
        for it in s.items:
            if it.visible:
                vis[s.mats[it.mat].name] = vis.get(s.mats[it.mat].name, 0) + it.mesh.nt
        print("  dry: %d triangles in view, %s" % (sum(vis.values()), vis)); raise SystemExit("dry run ends here")


coat.early, coat.lod, coat.shown = r3.early, lambda r, P: 0.12 if r["name"] == "mural_paint_concrete" else r3.lod(r, P), r3.shown
DROP = {"bunker_concrete": ("normal", "roughnessMap", "occlusionMap", "metallicMap"), "painted_iron_metal": ("normal", "occlusionMap", "roughnessMap", "metallicMap"), "painted_deck_wood": ("roughnessMap", "occlusionMap"), "moor_grass": ("roughnessMap", "occlusionMap", "normal"), "track_mud_dirt": ("occlusionMap", "roughnessMap", "normal")}


def trim(G, out):
    from PIL import Image
    r3.trim(G, out); mp = os.path.join(out, "map.json"); man = json.load(open(mp)); drop = set()
    for r in man["materials"]:
        for k in DROP.get(r["name"], ()):
            if r.get(k):
                if k in ("roughnessMap", "metallicMap"):                     # the map's mean stays
                    a = np.asarray(Image.open(os.path.join(out, r[k])).convert("RGB"), float) / 255; f = "roughness" if k == "roughnessMap" else "metallic"; v = float(a[..., 1 if a[..., 1].std() > 0 else 0].mean()); print("    %s %s: %.2f x %.2f" % (r["name"], f, r[f], v)); r[f] = round(float(r[f]) * v, 3)
                drop.add(r[k]); r[k] = ""
    json.dump(man, open(mp, "w"), separators=(",", ":")); used = {r.get(k) for r in man["materials"] for k in ("color", "normal", "roughnessMap", "metallicMap", "occlusionMap", "emissionMap")}
    for f in drop - used - {""}:
        os.remove(os.path.join(out, f))
    print("  rooms: textures %.1f MB, %d materials" % (cb.textures_mb(out), len(man["materials"])))


if __name__ == "__main__":
    args = list(sys.argv[1:]); sys.argv = [sys.argv[0], "--no-preview"] + [a for a in args if a == "--check"]; look = [a for a in args if a.startswith("--look")]
    G = cb.run(SLUG, __file__, coat, trim, subs=[("set_environment(); assemble()", "COAT.early(globals()); set_environment(); assemble()"), ("lod = np.minimum(dist[g] * px * sc / cosv ** 0.5, 0.5)", "lod = np.minimum(dist[g] * px * sc * COAT.lod(r, P[g]) / cosv ** 0.5, 0.5)"), ('keep[g] = a[:, 3] * vc[g, 3] > r["alphaCutoff"]', 'keep[g] = (a[:, 3] * vc[g, 3] > r["alphaCutoff"]) & COAT.shown(r, md, I[g], d[q[g]])')])
    if look:
        only = look[0].partition("=")[2]; shots = [dict(q, width=960, height=540) for q in json.load(open(os.path.join(LANE, "proof", "rooms", "shots.json")))["shots"] if not only or any(q["name"].startswith(o) for o in only.split(","))]; G["draw"](shots, 1.0)
