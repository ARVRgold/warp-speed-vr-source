#!/usr/bin/env python3
"""SODIUM KNOT's second coat. Runs the untouched build_sodium_knot.py with new ink in its color constants, then adds on top:

  THE HITCHHIKER, a ghost in a bed sheet 125 m tall with headlights for eyes and its thumb out over the junction (you can fly
  in at its mouth and out at the back of its head); THE RIDE, a hearse as long as a city block that comes for it; giant moths;
  towers whose lit windows are faces; roads printed in black ink that sodium light turns lemon and the moon ultraviolet.

Only adds: coatkit.only_added proves that gameplay, boxes and collision of the old map are all still there.
  coat_sodium.py [--no-ao] [--keep-sky] [--install]"""
import json
import math
import os
import sys

import numpy as np

import coatkit as ck
import coat_sodium_art as art
from coatkit import frame, mf, nz, rgb, spline, unit
from coat_sodium_art import AMBER, BONE, GLARE, INK, LILAC, NIGHT, SODIUM, UV, VIOLET
from mapforge.raycast import BVH

SLUG = "sodium-knot"; UP = np.array([0, 1.0, 0]); AO = "--no-ao" not in sys.argv; RED = "#ff3048"
OUT = os.path.join(ck.HERE, "build", SLUG); BACKUP = os.path.join(ck.LANE, SLUG, "backup", "forge-sodium-knot.20261222_1902")
FACADES = []                                                     # (centre on the ground line, outward normal, width, height) of every tower


# ================================================================================================= the base map in new ink
def tower_paint(m):
    """Tower blocks: ultraviolet-black cut-outs, scorched orange at the foot where the street lamps are."""
    y = m.P[:, 1].astype(float); k = ck.smooth(-2.0, 75.0, y)[:, None]; own = (m.C[:, :3].mean(1) / 0.42)[:, None]
    m.C[:, :3] = np.float32(own * (np.array([1.05, 0.38, 0.12]) * (1 - k) ** 2 + np.array([0.26, 0.15, 0.62]) * (1 - (1 - k) ** 2))); return m


def base():
    """build_sodium_knot.py as it stands, with other colors. Every random draw stays, so every box and triangle does too."""
    src = open(os.path.join(ck.HERE, "build_sodium_knot.py")).read()

    def sub(old, new):
        nonlocal src
        if src.count(old) != 1:
            raise SystemExit("build_sodium_knot.py changed: %d x %r" % (src.count(old), old[:70]))
        src = src.replace(old, new)
    sub('items_off=["awp", "spr", "s85", "amr50", "xbow"], ', "")                                 # the host preset is copied from the installed map below
    sub('SPRAY_COLS = ["#ff2e88", "#c8ff2e", "#efe6d2", "#151217", "#39e6ff"]', 'SPRAY_COLS = ["%s", "%s", "%s", "%s", "%s"]' % (SODIUM, GLARE, BONE, INK, UV)); sub('"sk_spray", 1.0, size=1024', '"sk_spray", 1.0, size=512')
    sub("CAR_COLS = [BONE,", "BONE, OXBLOOD, TEAL, MUSTARD, INK, RUST, SOOT, SIGN_GREEN, SIGN_BLUE = (1.0, 0.93, 0.80), (1.0, 0.27, 0.10), (0.48, 0.20, 1.0), (1.0, 0.66, 0.08), (0.10, 0.06, 0.22), (0.95, 0.38, 0.10), (0.20, 0.14, 0.36), (0.42, 0.18, 0.95), (1.0, 0.42, 0.08)\nCAR_COLS = [BONE,")
    sub("LIGHT0 = 0.54", "LIGHT0 = 0.78"); sub("MOON_TINT = np.array([0.78, 0.88, 1.0])", "MOON_TINT = np.array([0.52, 0.38, 1.18])")
    sub("SODIUM_C = (1.0, 0.58, 0.22)", "SODIUM_C = (1.42, 0.66, 0.10)"); sub("AMBER_C = (1.0, 0.72, 0.32)", "AMBER_C = (1.42, 0.90, 0.16)"); sub("CYAN_C = (0.22, 0.74, 0.90)", "CYAN_C = (0.78, 0.40, 1.60)"); sub("PINK_C = (1.0, 0.30, 0.58)", "PINK_C = (1.45, 0.24, 0.20)"); sub("FIRE_C = (1.0, 0.50, 0.18)", "FIRE_C = (1.5, 0.60, 0.10)")
    sub("col * a, 0.0, 1.0)\n    mesh.C[:, :3] = np.clip(mesh.C[:, :3] * k, 0, 1)", "col * a, 0.0, 1.7)\n    mesh.C[:, :3] = np.clip(mesh.C[:, :3] * k, 0, 1.7)")
    sub("lamp(pc[0], pc[2], Pp[0][1], head=10.5, radius=19.0, color=col)", "lamp(pc[0], pc[2], Pp[0][1], head=10.5, radius=15.5, color=col)"); sub("lamp(pc[0], pc[2], Pp[0][1], head=9.5, radius=17.0, color=col)", "lamp(pc[0], pc[2], Pp[0][1], head=9.5, radius=14.0, color=col)")
    sub("    for k, mt in ((0, amber), (1, cyan), (2, pink)):\n        if quads[k]:\n            put(mf.concat(quads[k]), mt, None, shadows=False, lit=False)\n", "    FACADES.append((np.asarray(c, float), np.asarray(out, float), float(w), float(h)))\n")
    sub('put(grime(mf.concat(blocks), 0.7), conc, "box", shadows=False)', 'put(tower_paint(mf.concat(blocks)), conc, "box", shadows=False, lit=False)')
    g = {"__name__": "sodium_base", "__file__": os.path.join(ck.HERE, "build_sodium_knot.py"), "FACADES": FACADES, "tower_paint": tower_paint}; exec(compile(src, "build_sodium_knot.py", "exec"), g)
    return g


G = base(); s = G["s"]; relight, ground_y, heading = G["relight"], G["ground_y"], G["heading"]
art.register(mf, G)


def lit(m, k=0.6):
    """Lets the lamp pools and the moon color a mesh, but only by the share k: paint stays paint."""
    q = m.copy(); q.C[:, :3] = 1.0; relight(q); m.C[:, :3] = np.float32(m.C[:, :3] * ((1 - k) * 1.0 + k * q.C[:, :3])); return m


# ================================================================================================= shapes
def cells_mesh(Q, N, col, uv=None):
    n = len(Q); V = Q.reshape(-1, 3); I = (np.arange(n)[:, None, None] * 4 + np.array([[0, 1, 2], [0, 2, 3]])).reshape(-1, 3); f = np.cross(V[I[:, 1]] - V[I[:, 0]], V[I[:, 2]] - V[I[:, 0]]); NN = N.reshape(-1, 3); I = np.where(((f * NN[I[:, 0]]).sum(1) < 0)[:, None], I[:, ::-1], I)
    m = mf.Mesh(V, I, NN, V[:, [0, 1]] / 3.0 if uv is None else uv); m.C[:, :3] = np.float32(np.repeat(col, 4, 0)); return m


def poly(c, pts, out, tint, key="paint", solid=False, both=False):
    """A flat polygon, star-shaped about its middle, facing out."""
    m = G["face"](pts, out); c.B(key, m, tint)
    if both:
        q = m.copy().flip(); q.C[:] = m.C; c.parts[key].append(q)
    if solid:
        s.add(m.copy(), c.mat["paint"], collide="mesh", visible=False, two_sided=True, hung=True)
    return m


def ball(c, center, R, col, n=12, m=8, solid=True, low=None, E=None):
    """An egg: R = half sizes along the rows of E."""
    b = mf.sphere(1.0, n, m); shade = b.P[:, 1].astype(float); E = np.eye(3) if E is None else np.asarray(E); b.P = np.float32((b.P.astype(float) * R) @ E + center); b.recompute_normals(smooth=True); k = ck.smooth(-0.8, 0.0, shade)[:, None]; b.C[:, :3] = np.float32(rgb(col) * k + rgb(low or col) * (1 - k)); c.B("paint", b)
    if solid:
        s.add(b.copy(), c.mat["paint"], collide="mesh", visible=False, hung=True)


class Knot(ck.Coat):
    """Hoops with fewer corners: there are forty of them."""
    def hoop(self, c, t, R, color, seg=22, r=0.16, rim=NIGHT):
        super().hoop(c, t, R, color, 14, r, rim)


# ================================================================================================= THE HITCHHIKER
GHOST, FACE = np.array([205.0, 0.0, 182.0]), 250.0
HEM, TOP = 15.0, 140.0


def sheet_r(y, th):
    """Radius of the sheet at height y and angle th (0 = straight ahead): a head, shoulders, folds that open toward the hem."""
    y = np.asarray(y, float); r = np.interp(y, [HEM - 6, 26, 42, 62, 82, 100, 116, 126, 133, 137.5, 140], [37.5, 34.5, 30.5, 27.0, 24.6, 23.6, 22.0, 18.6, 13.2, 7.6, 0.4]); a = 0.135 * ck.smooth(96, 24, y); return r * (1 + a * np.cos(10 * th + 0.5) + 0.35 * a * np.cos(5 * th + 2.0))


def G_at(y, th, off=0.0):
    a = math.radians(FACE) + np.asarray(th, float); r = sheet_r(y, th) + off; return np.stack([GHOST[0] + np.sin(a) * r, np.broadcast_to(np.asarray(y, float), np.shape(r)), GHOST[2] + np.cos(a) * r], -1)


def patch(c, y0, th0, a, b, col, off, key="paint", inner=0.0, n=20, solid=False, tilt=0.0, both=False):
    """A flat shape that hugs the sheet: an ellipse (a wide, b high, metres) or the ring between inner and it."""
    t = np.linspace(0, 2 * math.pi, n, endpoint=False); rows = []
    for f in ((inner, 1.0) if inner else (0.0, 0.55, 1.0)):
        x, y = a * f * np.cos(t), b * f * np.sin(t)
        if inner and f == inner:
            x, y = inner * a * np.cos(t), inner * b * np.sin(t)
        x, y = x * math.cos(tilt) - y * math.sin(tilt), x * math.sin(tilt) + y * math.cos(tilt); rows.append(G_at(y0 + y, th0 - x / sheet_r(y0, th0), off))
    P = np.concatenate(rows); I = np.array([q for j in range(len(rows) - 1) for i in range(n) for q in ((j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n), (j * n + i, (j + 1) * n + (i + 1) % n, (j + 1) * n + i))]); m = mf.Mesh(P, I, None, P[:, [0, 1]] / 3.0); out = P.mean(0) - [GHOST[0], P[:, 1].mean(), GHOST[2]]
    m = m if (m.face_normals() @ out).mean() > 0 else m.flip(); m.recompute_normals(smooth=True); c.B(key, m, col)
    if both:
        q = m.copy().flip(); q.C[:, :3] = np.float32(rgb(NIGHT)); c.parts[key].append(q)
    if solid:
        s.add(m.copy(), c.mat["paint"], collide="mesh", visible=False, two_sided=True, hung=True)


MOUTH, TEAR = (95.0, 0.0, 9.5, 12.5), (95.0, math.pi, 9.0, 11.0)     # (height, angle, half width, half height) of the two holes


def ghost(c):
    n = 50; Y = np.r_[np.linspace(HEM, 74, 7), np.arange(79, 114, 3.8), np.linspace(116, 133, 5), 137.0, 140]; T = np.linspace(-math.pi, math.pi, n + 1); hem = HEM + 5.0 * np.cos(5 * T + 0.4) + 3.0 * np.cos(10 * T + 0.5)
    YY = np.repeat(Y[:, None], n + 1, 1); YY[0] = hem; YY[1] = np.maximum(YY[1], hem + 4); P = G_at(YY, np.repeat(T[None], len(Y), 0)); Q = np.stack([P[:-1, :-1], P[:-1, 1:], P[1:, 1:], P[1:, :-1]], 2)
    in_ = np.zeros(YY.shape, bool)
    for y0, t0, a, b in (MOUTH, TEAR):
        d = (T - t0 + math.pi) % (2 * math.pi) - math.pi; x = d[None] * sheet_r(YY, np.repeat(T[None], len(Y), 0)); in_ |= (x / (a * 1.20)) ** 2 + ((YY - y0) / (b * 1.16)) ** 2 < 1
    keep = ~(in_[:-1, :-1] | in_[:-1, 1:] | in_[1:, 1:] | in_[1:, :-1])
    fold_ = np.cos(10 * T + 0.5) + 0.35 * np.cos(5 * T + 2.0); lo, up, body = rgb(SODIUM) * 1.15, rgb(LILAC) * 1.02, rgb(BONE) * 1.28
    k = ck.smooth(66, 18, YY)[..., None]; v = (ck.smooth(0.1, -0.9, np.repeat(fold_[None], len(Y), 0)) * ck.smooth(112, 60, YY))[..., None]; C = body * (1 - k) + lo * k; C = C * (1 - 0.72 * v) + (rgb(UV) * 0.8 * (1 - k) + rgb("#a02a10") * k) * 0.72 * v; side = ck.smooth(0.9, 2.2, np.abs(T))[None, :, None]; C = C * (1 - 0.42 * side) + up * 0.42 * side
    fc = np.stack([C[:-1, :-1], C[:-1, 1:], C[1:, 1:], C[1:, :-1]], 2)[keep]; q = Q[keep]; V = q.reshape(-1, 3); I = (np.arange(len(q))[:, None, None] * 4 + np.array([[0, 1, 2], [0, 2, 3]])).reshape(-1, 3); m = mf.Mesh(V, I, None, V[:, [0, 1]] / 3.0); out = V[I].mean(1) - [GHOST[0], 0, GHOST[2]]; out[:, 1] = 0
    m = m if (m.face_normals() * out).sum(1).mean() > 0 else m.flip(); m.recompute_normals(smooth=True); m.C[:, :3] = np.float32(fc.reshape(-1, 3)); c.B("paint", m); s.add(m.copy(), c.mat["paint"], collide="mesh", visible=False, two_sided=True, hung=True)
    q = m.copy().flip(); q.C[:, :3] = np.float32((rgb(NIGHT) * (1 - ck.smooth(70, 15, V[:, 1])[:, None]) + rgb("#8a2c12") * ck.smooth(70, 15, V[:, 1])[:, None]) * 1.2); c.parts["paint"].append(q); print("  the hitchhiker: %d triangles of sheet" % (2 * m.nt))
    # the wail, the hole at the back with its stitches
    y0, t0, a, b = MOUTH; patch(c, y0, t0, a * 1.62, b * 1.52, INK, 0.45, inner=0.62, n=28, solid=True, both=True)
    y0, t0, a, b = TEAR; patch(c, y0, t0, a * 1.62, b * 1.52, VIOLET, 0.45, inner=0.62, n=22, solid=True, both=True)
    for k in range(9):
        w = 2 * math.pi * (k + 0.5) / 9; x, y = a * 1.55 * math.cos(w), b * 1.45 * math.sin(w); p = G_at(y0 + y * 0.80, t0 - x * 0.80 / 24, 0.7); q_ = G_at(y0 + y * 1.22, t0 - x * 1.22 / 24, 0.8); c.rod(p, q_, 0.55, GLARE, 4)
    # headlights
    for e in (-1, 1):
        th = e * 0.47; patch(c, 118.5, th, 7.4, 7.8, INK, 0.45, n=20); patch(c, 118.5, th, 5.9, 6.3, AMBER, 0.75, key="glow", n=20); patch(c, 118.5, th, 4.1, 4.4, "#fffbe0", 0.95, key="glow", n=16)
        patch(c, 129.3, e * 0.55, 6.4, 1.5, INK, 0.7, n=10, tilt=0.42 * e)                    # worried
        patch(c, 106.0, e * 0.83, 3.6, 2.2, SODIUM, 0.5, n=12)                                # blush
        p = G_at(118.5, th, 1.5); d = unit(np.array([math.sin(math.radians(FACE) + th * 0.5), -0.20, math.cos(math.radians(FACE) + th * 0.5)])); c.beam(p, p + d * 150, 5.2, 21.0, GLARE, 0.20, 2)
        c.lamp(p + d * 6, GLARE, 9.0, 40.0)
    # a patch on the sheet and a rope for a belt
    for x, y in ((-0.85, 60.0),):
        patch(c, y, x, 7.5, 7.0, AMBER, 0.5, n=4, tilt=0.2)
        for k in range(8):
            w = k / 8 * 2 * math.pi; p = G_at(y + 6.0 * math.sin(w), x - 6.4 * math.cos(w) / 27, 0.9); d = G_at(y + 7.8 * math.sin(w), x - 8.2 * math.cos(w) / 27, 0.9); c.rod(p, d, 0.35, INK, 3)
    # the arm: out over the road, sheet hanging from it, a fist, a thumb
    f, r = heading(FACE), heading(FACE - 90.0); P = lambda x, y, z=0.0: GHOST + r * x + UP * y + f * z  # noqa: E731   x: toward the road
    path = spline([P(14, 90, 4), P(30, 88, 7), P(44, 92, 11), P(57, 100, 14)], 1.0); L = len(path) - 1; m_ = 7; idx = np.linspace(0, L, m_ + 1).astype(int); ring = []; na = 12
    for j, i in enumerate(idx):
        t = j / m_; d = unit(path[min(i + 1, L)] - path[max(i - 1, 0)]); b1 = unit(np.cross(d, UP)); b2 = np.cross(b1, d); w = np.arange(na) / na * 2 * math.pi; rr = 8.6 - 2.6 * t; hang = 1 + (1.35 * (1 - t) + 0.45 + 0.35 * math.cos(j * 2.4)) * np.maximum(-np.sin(w), 0) ** 2; ring.append(path[i] + rr * (np.cos(w)[:, None] * b1 * 0.92 + (np.sin(w) * hang)[:, None] * b2))
    ring = np.array(ring); Q = np.stack([ring[:-1], np.roll(ring, -1, 1)[:-1], np.roll(ring, -1, 1)[1:], ring[1:]], 2).reshape(-1, 4, 3); mid = np.repeat((path[idx[:-1]] + path[idx[1:]]) / 2, na, 0); nn = Q.mean(1) - mid; nn /= np.linalg.norm(nn, axis=1, keepdims=True); shade = ck.smooth(-0.95, 0.2, nn[:, 1])[:, None]
    m = cells_mesh(Q, np.repeat(nn[:, None], 4, 1), (rgb(BONE) * 1.28 * shade + rgb(SODIUM) * 1.05 * (1 - shade)) * np.where(np.arange(len(Q)) % 2, 1.0, 0.93)[:, None]); c.B("paint", m); s.add(m.copy(), c.mat["paint"], collide="mesh", visible=False, two_sided=True, hung=True)
    E = np.array([r, UP, f]); fist = P(64, 104, 15); ball(c, fist, (9.0, 8.6, 7.6), rgb(BONE) * 1.28, 14, 9, E=E, low=SODIUM)
    for k in range(4):                                                                       # fingers folded over the front
        a, b = fist + f * 6.4 + UP * (5.0 - 3.6 * k) - r * 4.4, fist + f * 6.6 + UP * (4.7 - 3.6 * k) + r * 6.0; ball(c, (a + b) / 2, (5.9, 1.75, 2.1), rgb(BONE) * (1.30 if k % 2 else 1.18), 10, 6, solid=False, E=E); c.rod(a + f * 1.2 - UP * 1.85, b + f * 1.2 - UP * 1.85, 0.42, INK, 4)
    a, b = fist + UP * 5 - r * 1.5, fist + UP * 24.5 - r * 4.0 - f * 1.0; n_ = 6; sp = [a + (b - a) * t for t in np.linspace(0, 1, n_)]; rad = [4.0, 3.9, 3.7, 3.6, 3.4, 0.7]
    for p, q, r0, r1 in zip(sp[:-1], sp[1:], rad[:-1], rad[1:]):
        c.rod(p, q, r0, rgb(BONE) * 1.28, 10, r1=r1)
    s.add(mf.tube([tuple(a), tuple(b)], 3.3, 6), c.mat["paint"], collide="mesh", visible=False, hung=True); nail = sp[4] + f * 3.3 - UP * 1.5; ball(c, nail, (2.0, 2.9, 0.7), UV, 10, 6, solid=False, E=E)
    # its bag on a stick, over the other shoulder
    a, b = P(-10, 78, 23), P(-52, 126, -16); c.rod(a, b, 1.5, "#a8481a", 6, "box"); bag = b + UP * -10 - r * 3; ball(c, bag, (11.5, 10.5, 11.0), SODIUM, 14, 9, E=E, low="#a83408"); rr = np.random.default_rng(3)
    for k in range(26):
        d = unit(rr.normal(size=3)); o = bag + (d * [11.5, 10.5, 11.0]) @ E * 1.012; M = frame(o, unit(((d / [11.5, 10.5, 11.0]) @ E))); w = np.arange(8) / 8 * 2 * math.pi; poly(c, o + (np.outer(np.cos(w), M[:3, 0]) + np.outer(np.sin(w), M[:3, 1])) * 1.7, M[:3, 2], GLARE)
    for e in (-1, 1):
        ball(c, b + r * 5 * e + UP * 2.5, (5.0, 2.6, 2.2), SODIUM, 8, 6, solid=False, E=E)
    return P


# ================================================================================================= THE RIDE
RIDE, RIDE_YAW = np.array([-196.0, 84.0, -176.0]), 74.0


def ride(c):
    """A hearse 92 m long that has given up on roads. Its cabin is open: fly in at the back, out over the hood."""
    f, r = heading(RIDE_YAW), heading(RIDE_YAW + 90.0); E = np.array([r, UP, f]); q = lambda x, y, z: RIDE + r * x + UP * y + f * z  # noqa: E731
    W = 15.0; body, trim = NIGHT, UV

    def hull(prof, w, tint, side=None, top=None):
        """An outline (z, y) pushed out to both sides: sides, skin, collision."""
        for e in (-1, 1):
            tri = mf.triangulate([(z, y) for z, y in prof]); Pq = np.array([q(e * w, y, z) for z, y in tri[0]]); m = mf.Mesh(Pq, np.asarray(tri[1]), None, Pq[:, [0, 1]] / 3.0); m = m if (m.face_normals() @ (r * e)).mean() > 0 else m.flip(); m.recompute_normals(False); c.B("paint", m, side or tint); s.add(m.copy(), c.mat["paint"], collide="mesh", visible=False, two_sided=True, hung=True)
        mid = np.mean(prof, 0); Qs, Ns, Cs = [], [], []
        for (z0, y0), (z1, y1) in zip(prof, prof[1:] + prof[:1]):
            nn = unit(f * (y1 - y0) - UP * (z1 - z0)); nn = nn if nn @ (f * ((z0 + z1) / 2 - mid[0]) + UP * ((y0 + y1) / 2 - mid[1])) > 0 else -nn; Qs.append([q(-w, y0, z0), q(w, y0, z0), q(w, y1, z1), q(-w, y1, z1)]); Ns.append([nn] * 4); Cs.append(rgb(top) if top and nn[1] > 0.7 else rgb(tint))
        m = cells_mesh(np.array(Qs), np.array(Ns), np.array(Cs)); c.B("paint", m); s.add(m.copy(), c.mat["paint"], collide="mesh", visible=False, two_sided=True, hung=True)
    low = [(-46, 5), (-44, 0), (42, 0), (46, 4), (45.5, 10), (41, 12.4), (14, 13.6), (-30, 13.6), (-42, 13.4), (-49, 12.2), (-47.5, 7)]; hull(low, W, rgb(VIOLET) * 1.1, top=SODIUM)
    hull([(-33, 25.5), (-31, 28.4), (3, 28.4), (8, 25.5)], W - 1.6, INK, top=AMBER)                       # the roof is a deck
    for z0, z1 in ((-32, -34), (-19, -19), (-5, -5), (7.4, 14.5)):
        for e in (-1, 1):
            c.rod(q(e * (W - 2.6), 25.8, z0), q(e * (W - 1.8), 13.2, z1), 0.95, INK, 4, "box")
    for e in (-1, 1):
        o = r * e; sd = lambda y, z, d=0.0: q(e * (W + 0.12 + d), y, z)  # noqa: E731
        for k, (z, L, h) in enumerate(((40, 22, 5.6), (36, 26, 4.2), (39, 18, 2.4))):                      # flames from the front wheel
            for j, (kk, col) in enumerate(((1.0, SODIUM), (0.62, AMBER), (0.32, GLARE))):
                y = 9.6 - 3.0 * k; poly(c, [sd(y + 1.3 * kk, z, 0.1 * j), sd(y + 2.4 * kk, z - L * 0.35 * kk, 0.1 * j), sd(y + h * 0.55, z - L * kk - 9 * (1 - kk) * 0, 0.1 * j), sd(y + 0.2 * kk, z - L * 0.45 * kk, 0.1 * j), sd(y - 1.3 * kk, z, 0.1 * j)], o, col)
        c.rod(sd(12.9, -40), sd(12.4, 40), 0.42, GLARE, 4, key="glow"); c.rod(sd(1.0, -42), sd(1.0, 40), 0.5, UV, 4, key="glow")
        fin = [q(e * (W - 0.6), 13.2, -26), q(e * (W - 0.6), 21.5, -51), q(e * (W - 0.6), 17.0, -48.5), q(e * (W - 0.6), 12.0, -48.5)]; poly(c, fin, o, VIOLET, solid=True, both=True); c.rod(fin[0], fin[1], 0.45, GLARE, 4, key="glow")
        for z in (-30, 28):                                                                    # wheels
            w = np.arange(18) / 18 * 2 * math.pi; ctr = q(e * (W - 1.5), 0.5, z)
            for rad, d, col in ((9.0, 3.4, INK), (6.2, 3.7, BONE), (5.0, 3.95, VIOLET), (1.6, 4.4, AMBER)):
                poly(c, [ctr + o * d + f * rad * math.cos(v) + UP * rad * math.sin(v) for v in w], o, col)
            for k in range(6):
                v = k / 6 * 2 * math.pi; c.rod(ctr + o * 4.1, ctr + o * 4.1 + (f * math.cos(v) + UP * math.sin(v)) * 5.4, 0.45, BONE, 4)
            c.rod(ctr - o * 4, ctr + o * 3.4, 9.0, INK, 18); c.rod(ctr - o * 4.0, ctr - o * 4.1, 9.0, INK, 18, r1=0.1); s.add(mf.tube([tuple(ctr - o * 4), tuple(ctr + o * 3.4)], 8.6, 10), c.mat["paint"], collide="mesh", visible=False, hung=True)
        for x in (5.0, 11.2):                                                                  # four lamps in front, two behind
            w = np.arange(14) / 14 * 2 * math.pi
            for rad, d, col, key in ((3.0, 0.2, INK, "paint"), (2.4, 0.4, GLARE, "glow")):
                poly(c, [q(e * x + rad * math.cos(v), 7.6 + rad * math.sin(v), 45.9 + d) for v in w], f, col, key)
        w = np.arange(10) / 10 * 2 * math.pi; poly(c, [q(e * 11 + 2.2 * math.cos(v), 9.5 + 3.4 * math.sin(v), -47.6) for v in w], -f, RED, "glow"); c.beam(q(e * 8, 7.6, 47), q(e * 12, -6, 150), 3.0, 17.0, GLARE, 0.17, 2)
        for k, (R0, L, col) in enumerate(((2.6, 20, SODIUM), (1.7, 14, AMBER), (0.9, 8, GLARE))):       # afterburners
            c.rod(q(e * 7, 2.6, -45), q(e * 7, 2.0, -46 - L), R0, col, 8, key="glow", r1=0.05)
        c.rod(q(e * 7, 2.6, -40), q(e * 7, 2.6, -46.5), 3.1, BONE, 8)
    for k in range(9):                                                                         # a grin for a grille
        x = -12 + 3 * k; poly(c, [q(x - 1.35, 4.4, 46.4), q(x + 1.35, 4.4, 46.4), q(x + 0.2, 1.0, 46.2)], f, BONE)
    # the driver waves
    h = q(-7.2, 20.6, 6.5); ball(c, h, (3.5, 3.7, 3.4), rgb(BONE) * 1.25, 12, 8, solid=False, E=E); ball(c, h - UP * 3.2 + f * 0.8, (2.2, 1.7, 2.2), rgb(BONE) * 1.15, 10, 6, solid=False, E=E)
    for e in (-1, 1):
        ball(c, h + r * 1.35 * e + UP * 0.4 + f * 2.75, (0.95, 1.15, 0.8), INK, 8, 6, solid=False, E=E); ball(c, h + r * 1.35 * e + UP * 0.4 + f * 3.35, (0.4, 0.5, 0.4), RED, 6, 4, solid=False, E=E)
    c.rod(q(-7.2, 13.4, 4.5), h - UP * 3, 1.0, BONE, 6); el = [q(-8.2, 16.5, 4.8), q(-W - 5, 15.8, 6), q(-W - 9, 25, 7)]
    for a, b in zip(el[:-1], el[1:]):
        c.rod(a, b, 0.75, rgb(BONE) * 1.2, 6)
    for k, a in enumerate((-0.7, -0.35, 0.0, 0.35, 0.8)):
        d = UP * math.cos(a) + r * math.sin(a); c.rod(el[-1], el[-1] + d * (4.6 - 0.5 * abs(k - 2)), 0.42, rgb(BONE) * 1.2, 5)
    s.box_collider(tuple(q(0, 7, 0)), (2 * W - 1, 12, 84), yaw=RIDE_YAW, name="the ride")


# ================================================================================================= giant moths
def moth(c, p, yaw, k, cols=(SODIUM, INK), flap=0.35):
    """Wings 26 m from tip to tip at k = 1, a deck on its back. The wings stop bullets."""
    p = np.asarray(p, float); f, r = heading(yaw), heading(yaw + 90.0); E = np.array([r, UP, f])
    for e in (-1, 1):
        w = lambda x, z: p + (r * e * x * math.cos(flap) + UP * x * math.sin(flap) + f * z) * k + UP * 0.6 * k  # noqa: E731
        o = unit(UP * math.cos(flap) - r * e * math.sin(flap))
        for pts, col, eye in (([(0.8, 2.2), (6.0, 6.2), (12.6, 7.4), (13.4, 4.8), (10.6, -0.4), (5.0, -1.8), (0.8, -0.8)], cols[0], (8.6, 3.4)), ([(0.8, -0.6), (5.4, -1.6), (9.6, -3.6), (8.8, -7.0), (5.6, -8.6), (2.2, -5.4)], cols[1], (6.0, -4.9))):
            poly(c, [w(x, z) for x, z in pts], o, col, solid=True, both=True); mid = np.mean(pts, 0); poly(c, [w(*(mid + (np.array(v) - mid) * 0.80)) + o * 0.06 * k for v in pts], o, AMBER if col == SODIUM else VIOLET, both=False); poly(c, [w(*(mid + (np.array(v) - mid) * 0.80)) - o * 0.06 * k for v in pts], -o, AMBER if col == SODIUM else VIOLET)
            for rad, q_, key in ((1.75, INK, "paint"), (1.25, GLARE, "glow"), (0.6, INK, "paint")):
                d = 0.10 + 0.06 * (1.75 - rad)
                for sg in (-1, 1):
                    a = np.arange(8) / 8 * 2 * math.pi; poly(c, [w(eye[0] + rad * math.cos(v), eye[1] + rad * math.sin(v)) + o * sg * d * k for v in a], o * sg, q_, key)
    ball(c, p + UP * 0.4 * k - f * 1.6 * k, np.array([1.15, 1.1, 4.6]) * k, BONE, 10, 7, E=E, low=LILAC); ball(c, p + (UP * 0.7 + f * 3.6) * k, np.array([1.25, 1.2, 1.2]) * k, rgb(BONE) * 1.15, 10, 7, solid=False, E=E)
    for e in (-1, 1):
        ball(c, p + (UP * 0.95 + f * 4.45 + r * 0.55 * e) * k, np.array([0.42, 0.5, 0.35]) * k, INK, 5, 4, solid=False, E=E); a = p + (UP * 1.6 + f * 4.0 + r * 0.4 * e) * k; b = a + (UP * 1.6 + f * 2.6 + r * 2.2 * e) * k; c.rod(a, b, 0.12 * k, INK, 3)
        for j in range(3):
            m = a + (b - a) * (0.40 + 0.25 * j); c.rod(m, m + (r * e * 0.8 - f * 0.7) * k, 0.08 * k, INK, 3)
    c.slab(p + UP * 1.75 * k - f * 1.2 * k, (6.0, 0.35, 7.0), AMBER, yaw=yaw, under=SODIUM); c.slab(p + UP * (1.75 * k + 0.75) - f * (1.2 * k + 3.35), (6.0, 1.15, 0.28), INK, yaw=yaw); c.slab(p + UP * (1.75 * k + 0.75) - f * 1.2 * k + r * 2.85, (0.28, 1.15, 4.2), INK, yaw=yaw)


# ================================================================================================= faces in the towers
def towers(c):
    """Whoever is still in there left the lights on in the wrong rooms."""
    rr = np.random.default_rng(77); n = faces = 0
    for (ctr, out, w, h) in FACADES:
        r = np.cross(UP, out); cw, ch = 4.1, 4.6; nc, nr = int((w - 5) / cw), int((h - 9) / ch); grid = np.zeros((nr, nc), int); far = abs(ctr @ r) > 470
        if nc >= 7 and nr >= 11 and not far and rr.random() < 0.72:
            faces += 1; kind = rr.integers(4); m0 = nc // 2; top = nr - 2 - int(rr.integers(0, max(1, nr // 5))); ew = 3 if nc >= 9 else 2; gap = 1 if nc % 2 else 2; L0, R0 = m0 - ew - (0 if nc % 2 else 1), m0 + (1 if nc % 2 else 1)
            eye, mouth = (1, 2) if rr.random() < 0.65 else (4, 1)
            for x0, e in ((L0, -1), (R0, 1)):
                grid[top - 3:top, max(0, x0):x0 + ew] = eye; px = x0 + (ew - 1 if e < 0 else 0) if kind != 1 else x0 + (0 if e < 0 else ew - 1); grid[top - 3 + (0 if kind != 2 else 1), min(max(px, 0), nc - 1)] = 0; grid[top - 2, min(max(px, 0), nc - 1)] = 0
                for j in range(ew):                                                            # brows
                    y = top + ((j if e < 0 else ew - 1 - j) if kind in (0, 3) else (ew - 1 - j if e < 0 else j)) // 2
                    if y < nr and kind != 1:
                        grid[y, min(max(x0 + j, 0), nc - 1)] = 3
            b = top - 8; half = min(m0, 3 + int(rr.integers(0, 2)))
            for x in range(m0 - half, min(nc, m0 + half + (nc % 2))):
                d = abs(x - m0 + (0 if nc % 2 else 0.5)); up_ = int(d * 0.62) if kind in (0, 1) else 0
                for y in range(3):
                    if 0 <= b + y + up_ < nr:
                        grid[b + y + up_, x] = mouth if (y == 1 or (x + y) % 2 == 0) else 0
            free = grid == 0
        else:
            free = grid == 0
        lone = (rr.random(grid.shape) < (0.05 if faces and (grid > 0).any() else 0.16)) & free; ok = np.ones_like(lone)
        if (grid > 0).any():
            ys, xs = np.nonzero(grid); ok[max(0, ys.min() - 1):ys.max() + 2, max(0, xs.min() - 1):xs.max() + 2] = False
        grid[lone & ok] = rr.integers(1, 5, int((lone & ok).sum())); Q, C = [], []
        for y, x in zip(*np.nonzero(grid)):
            p = ctr + r * ((x - (nc - 1) / 2) * cw) + UP * (7.5 + y * ch) + out * 0.14; a, b_ = r * 1.55, UP * 3.0; Q.append([p - a, p + a, p + a + b_, p - a + b_]); C.append(rgb({1: "#ffe98a", 2: SODIUM, 3: RED, 4: "#a45cff"}[int(grid[y, x])]) * rr.uniform(0.88, 1.0))
        if Q:
            m = cells_mesh(np.array(Q), np.tile(out, (len(Q), 4, 1)), np.array(C)); c.parts.setdefault("glow", []).append(m); n += m.nt
    print("  towers: %d, faces on %d of them, %d triangles of windows" % (len(FACADES), faces, n))


# ================================================================================================= paint on the roads
BANDS = {"ew": (7, 0.19, 0.70), "ns": (6, 0.50, 0.75), "fly-sw": (5, 0.04, 0.96), "fly-ne": (5, 0.04, 0.96), "fly-wn": (7, 0.19, 0.70), "fly-es": (6, 0.50, 0.75), "con-se": (7, 0.19, 0.70), "con-sw": (5, 0.04, 0.96), "con-nw": (5, 0.04, 0.96), "con-ne": (7, 0.19, 0.70)}


def parapets(c):
    """The inside of every parapet: teeth, headlight eyes or arrows, one picture per length of wall."""
    n = 0
    for d in G["DECKS"]:
        cell, v0, v1 = BANDS[d.name]; hw = d.hw
        for sa, sb in d.pieces():
            rows = G["deck_rows"](d, sa, sb); Pp, T, b, nn = d.frame(rows); ok = (np.abs(Pp[:, [0, 2]]) < 345).all(1)
            for e in (-1, 1):
                A = Pp + b * e * (hw - 0.6 - 0.035) + nn * 0.03; B = Pp + b * e * (hw - 0.3 - 0.035) + nn * 1.07; mid = (rows[:-1] + rows[1:]) / 2; use = ok[:-1] & ok[1:] & (rows[:-1] > sa + 1.5) & (rows[1:] < sb - 1.5) & ~np.array([any(q0 - 0.1 <= m <= q1 + 0.1 for q0, q1 in d.skip[e]) for m in mid]); i = np.flatnonzero(use)
                if not len(i):
                    continue
                Q = np.stack([A[i], A[i + 1], B[i + 1], B[i]], 1); N = np.repeat((-b[i] * e * 0.96 + nn[i] * 0.27)[:, None], 4, 1); m = cells_mesh(Q, N, np.ones((len(i), 3)), np.asarray(c.uv(cell, np.tile([0, 1, 1, 0], len(i)).astype(float), np.tile([v0, v0, v1, v1], len(i)))).reshape(-1, 2)); c.parts.setdefault("mural", []).append(lit(m, 0.35)); n += m.nt
    print("  parapets: %d triangles" % n)


def piers(c):
    """Arrows climb the columns you can walk up to."""
    n = 0; eyes = [e[0] for e in ck.eyes_of(s)]
    for (x, z, r, top, name) in G["PIERS"]:
        if min(np.hypot(p[0] - x, p[2] - z) for p in eyes if p[1] < 45) > 75 or max(abs(x), abs(z)) > 380:
            continue
        gy = float(ground_y(x, z)); y0, y1 = gy + 0.9, min(gy + 9.4, top - 2.5)
        if y1 - y0 < 4:
            continue
        a = (np.arange(9) + 0.5) / 8 * 2 * math.pi; R = (r + 0.05) / math.cos(math.pi / 8) if False else r + 0.09; P = np.stack([x + np.cos(a) * R * 1.0, 0 * a, z + np.sin(a) * R], 1); Q = np.array([[P[i] + UP * y0, P[i + 1] + UP * y0, P[i + 1] + UP * y1, P[i] + UP * y1] for i in range(8)]); N = np.array([[unit([math.cos(v), 0, math.sin(v)])] * 4 for v in (a[:-1] + a[1:]) / 2]); v = np.arange(9) / 8.0
        uv = np.array([[(0.0, v[i]), (0.0, v[i + 1]), (1.0, v[i + 1]), (1.0, v[i])] for i in range(8)]); m = cells_mesh(Q, N, np.ones((8, 3)), np.asarray(c.uv(5, uv[..., 0] * 0.99, 0.04 + 0.92 * uv[..., 1])).reshape(-1, 2)); c.parts.setdefault("mural", []).append(lit(m, 0.35)); n += 1
    print("  piers with arrows: %d of %d" % (n, len(G["PIERS"])))


def fold(c):
    """Small flat and glowing materials of the base map become vertex colors on the coat's own: fewer draws, same picture."""
    glow, paint, cloth = (s.material(c.mat[k]) for k in ("glow", "paint", "cloth")); to = {}
    for m, k in ((G["amber"], "#ffd23a"), (G["sodium"], "#ff8a1a"), (G["cyan"], "#a860ff"), (G["pink"], RED), (G["tail_m"], "#ff1a10"), (G["head_m"], "#fff3c8")):
        to[s.material(m)] = (glow, rgb(k) * 1.1)
    to[s.material(G["dark_m"])] = (paint, rgb("#1c1238")); to[s.material(G["canvas"])] = (cloth, rgb("#efe4d0"))
    for k, m in enumerate(s.mats):
        if m.name.startswith("scoreboard_trim"):
            to[k] = (glow, rgb(SODIUM) * 1.1)
        elif m.name == "scoreboard_frame":
            to[k] = (paint, rgb(NIGHT))
    for it in s.items:
        if it.mat in to:
            j, col = to[it.mat]
            if it.visible:
                it.mesh.C[:, :3] *= np.float32(col)
            it.mat = j
    print("  paint triangles without UVs, now on clean paint: %d" % sum(ck.clean_uv(it.mesh) for it in s.items if it.visible and it.mat == paint))


# ================================================================================================= the coat
def second_coat():
    for it in s.items:                                                                          # lamp posts, wires and road skins throw no shadow anyone reads
        if it.visible and s.mats[it.mat] in (G["dark_m"], G["road_m"], G["canvas"], G["dirt_m"]):
            it.shadows = False
    e = s.env; e.sun(azimuth=80.0, elevation=21.0, color="#ece2ff", intensity=1.06, shadows=True, shadowStrength=0.50); e.ambient(sky="#b3a4e0", equator="#a58fb4", ground="#ff9440", intensity=1.38); e.fog(density=0.0, color="#ff9a3c"); e.data["sky"].update(zenith=[0.03, 0.02, 0.10], horizon=[1.0, 0.55, 0.15], nadir=[0.08, 0.03, 0.15])
    vis = [it for it in s.items if it.visible]; old = BVH(np.concatenate([it.mesh.P[it.mesh.I] for it in vis]).astype(np.float32)); c = Knot(s, mural=art.mural_material(mf), mural_cells=(2, 4))
    shots = json.load(open(os.path.join(ck.LANE, "ranking", "shots", SLUG + ".json"))); view = [(np.asarray(q["position"], float), q["yaw"]) for q in shots["shots"]]; eyes = view + ck.eyes_of(s)
    marks = ck.floor_marks(s, G["spray"]); rugs = []; ck.pavement(c, old, view, (3, 0, 1, 2, 4, 0, 1, 2), 9.6, 4.8, dist=(6.5, 7.5, 9, 11, 13), nx=8, ny=4, tint=1.1, step=0.45, avoid=marks, taken=rugs); ck.pavement(c, old, ck.eyes_of(s), (4, 1, 0, 2, 3), 8.4, 4.2, dist=(6.0, 7.5, 9, 12), tint=1.1, step=0.45, avoid=marks, taken=rugs)
    for m in c.parts["mural"]:
        lit(m, 0.45)
    ck.wall_murals(c, eyes, {G["conc"]: "stone", G["scrap"]: "sheet", G["steel"]: "sheet"}, stone=(0, 1, 2, 3, 4), sheet=(2, 7, 4, 6, 0, 1, 3, 5), least=9, reach=120, min_w=2.3, tint=1.12, most=130, exact=True, long=7, bands=((7, 0.19, 0.70), (6, 0.50, 0.75)))
    parapets(c); piers(c); towers(c)
    qx, qz = G["SCREEN"]; o = unit((-0.62, 0.0, 0.78)); hit = old.intersect(np.array([[qx, 18.0, qz]]) + o * 40, -o[None], 60.0); d = 40 - float(hit[0][0]); print("  drive-in screen %.1f m from its mark" % d)
    if hit[1][0] >= 0:
        c.panel(np.array([qx, 18.0, qz]) + o * (d + 0.12), o, 34.0, 17.0, 2, 1.25)
    ghost(c); ride(c)
    for p, yaw, k, cols in (((-262, 42, 190), 130, 1.5, (SODIUM, INK)), ((-60, 112, 150), 200, 1.35, (UV, INK)), ((112, 62, -60), 285, 1.3, (SODIUM, INK)), ((60, 118, 212), 215, 1.2, (SODIUM, INK)), ((250, 46, -70), 300, 1.3, (SODIUM, INK)), ((20, 96, -190), 330, 1.3, (UV, INK))):
        moth(c, p, yaw, k, cols)
    # lines
    f, r = heading(FACE), heading(FACE - 90.0); g = lambda y, z, x=0.0: tuple(GHOST + UP * y + f * z + r * x)  # noqa: E731
    c.line("THUMB A RIDE", [(-120, 104, 66), (-50, 112, 60), (30, 108, 92), g(98, 78), g(95, 40), g(95, 0), g(95, -40), g(88, -72, -20), g(70, -84, -70), g(56, -50, -112)], GLARE, 4.6, 33.0, 11, first=10, r=0.26)
    q = lambda x, y, z: tuple(RIDE + heading(RIDE_YAW + 90.0) * x + UP * y + heading(RIDE_YAW) * z)  # noqa: E731
    c.line("LAST EXIT", [q(-30, 20, -150), q(4, 21, -90), q(5, 19.6, -34), q(5, 19.6, 8), q(5, 23, 60), (-60, 116, -120), (10, 122, -64), (90, 112, 10), g(126, 42, 58), g(120, 16, 96), g(110, -24, 84), g(100, -56, 40), g(94, -70, 0)], SODIUM, 4.6, 33.0, 11, first=10, r=0.26)
    for it in c.flush(("paint", "cloth", "mural", "mirror")):
        it.shadows = False
    if AO:
        s.bake_ao(rays=12, radius=4.0, strength=0.5)
    c.flush(("glow", "air")); fold(c); bad = ck.clearance(c); print("clearance:", "PASS" if not bad else "\n  ".join(["FAIL"] + bad))
    sky = os.path.join(OUT, "panorama.jpg")
    if "--keep-sky" not in sys.argv or not os.path.exists(sky):
        os.makedirs(OUT, exist_ok=True); art.paint_sky(sky)
    out, errors = ck.finish(s, SLUG, sky, boost=G["BOOST_DENSITY"], split=True)
    p = os.path.join(out, "map.json"); raw = open(p).read(); new, was = json.loads(raw), json.load(open(os.path.join(BACKUP, "map.json"))); t = lambda v: json.dumps(v, separators=(",", ":"))  # noqa: E731  the bots' grid and the pickups are laid out from these: they stay
    for k in ("boundsMin", "boundsMax"):
        assert raw.count('"%s":%s' % (k, t(new[k]))) == 1, "%s is written differently" % k; raw = raw.replace('"%s":%s' % (k, t(new[k])), '"%s":%s' % (k, t(was[k])))
    open(p, "w").write(raw)
    p = os.path.join(out, "gameplay.json"); a, b = json.load(open(p)), json.load(open(os.path.join(BACKUP, "gameplay.json"))); a["hostPreset"] = b["hostPreset"]; json.dump(a, open(p, "w"), indent=1); print("gameplay.json:", "same as the installed map" if a == b else "DIFFERENT in %s" % [k for k in set(a) | set(b) if a.get(k) != b.get(k)])
    cast = sum(it.mesh.nt for it in s.items if it.visible and it.shadows); allt = sum(it.mesh.nt for it in s.items if it.visible); print("  shadow casters %d of %d triangles (before the coat 51727 of 118675); worst view about %d k drawn (before, by the same sum, 470)" % (cast, allt, (2 * allt + 4.5 * cast) / 1000))
    from mapforge.mapdata import MapData
    for row in ck.line_check(c, MapData(out).collision_bvh()):
        print(" ", row)
    same = ck.only_added(BACKUP, out); a, b = (json.load(open(os.path.join(f_, "map.json"))) for f_ in (BACKUP, out)); keys = [k for k in ("boundsMin", "boundsMax", "cameraFarDistance", "waterMaterials") if a.get(k) != b.get(k)]; print("map.json bounds and far distance:", "same" if not keys else "DIFFERENT %s" % [(k, a.get(k), b.get(k)) for k in keys]); same = same and not keys
    more = [dict(name="b0-ghost", position=[70, 60, 120], yaw=68, pitch=-14, fov=90), dict(name="b1-ride", position=[-95, 78, -70], yaw=224, pitch=-6, fov=90), dict(name="b2-under", position=[-52, 3.0, -58], yaw=45, pitch=-18, fov=90), dict(name="b3-high", position=[-330, 170, -90], yaw=72, pitch=16, fov=85)]
    json.dump(dict(shots, shots=shots["shots"] + [dict(q_, kind="view") for q_ in more]), open(os.path.join(ck.LANE, SLUG, "shots.json"), "w"))
    if "--install" in sys.argv:
        if errors or bad or not same:
            sys.exit("not installed: the checks above failed")
        ck.install(out, SLUG)


if __name__ == "__main__":
    second_coat()
