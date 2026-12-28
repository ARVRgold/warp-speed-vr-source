#!/usr/bin/env python3
"""BACKSTAGE (forge:backstage) - Warp Speed 0.3.0 combat map: a burnt-out concert hall, the night after the fire.

    systemd-run --user --scope -p MemoryMax=6G -p MemorySwapMax=0 python3 tools/speed-maps/build_backstage.py [flags]
      --gray         shell, flight lines and line check only (graybox)
      --fast         coarse light bake, half-size previews (iteration)
      --no-preview   skip the offline renders        --shots=a,b   only shots whose name starts with a or b
      --check        run mapforge.check on the built folder
      --install      seal, copy into StreamingAssets and add the forge-index row (never by default)

x = east, z = north, stage at the north end. Everything is lit by a light bake in this script (moon through the burnt
roof, stage lamps, embers, one bounce) stored in vertex colors: the realtime moon has no shadow map, because its 50 m
range would let moonlight leak through the roof and it would double the draw calls.
Uses the mapforge toolkit read-only and never calls its install().
"""
import hashlib
import json
import math
import os
import shutil
import sys

import numpy as np

KIT = os.path.expanduser("~/ashfall/tools/mapforge")
sys.path.insert(0, KIT)
import mapforge as mf  # noqa: E402
from mapforge import texgen as tg  # noqa: E402
from mapforge import noise as nz  # noqa: E402
from mapforge.mesh import rot_x, rot_y, rot_z, translate, look_rotation  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
SPEED = os.path.abspath(os.path.join(HERE, "..", ".."))
MAPS = os.path.join(SPEED, "Assets", "StreamingAssets", "PlayableR23", "Maps")
SLUG, MAP_ID, TITLE, CREATOR = "backstage", "forge:backstage", "BACKSTAGE", "SPEED"
STAGE = os.path.join(HERE, "build", SLUG)
OUT = os.path.join(STAGE, "forge-" + SLUG)
EVIDENCE = os.path.expanduser("~/ashfall/campaign/speed/v030/maps/" + SLUG)
PREVIEWS = os.path.join(EVIDENCE, "previews")
G = 9.8
GRAY, FAST = "--gray" in sys.argv, "--fast" in sys.argv
MOON_AZ, MOON_EL = 248.0, 50.0
SMOKE = (0.150, 0.165, 0.235)                    # the colour of the night air: horizon, smoke sea, far things

# ---------------------------------------------------------------- the building (metres)
HX, HZ0, HZ1 = 34.0, -48.0, 12.0                 # hall interior half width, rear wall, proscenium face
UC = -14.0                                       # centre z of the horseshoe's half circle (radius HX)
BD = 9.0                                         # balcony depth
B1, B2 = 12.0, 22.5                              # balcony front heights
EAVE, RIDGE = 36.0, 50.0
TX, TZ0, TZ1, TTOP = 25.0, 16.0, 56.0, 70.0      # fly tower interior
TC = (0.0, 36.0)                                 # tower centre = lift shaft
STAGE_Y, TRAP_Y = 2.0, -8.0
GRID_Y = 62.0
SX = 55.0                                        # outer face of the side strips
STRIP_ROOF = 13.0
FZ0, FX, FROOF = -75.0, 30.0, 21.0               # foyer: front wall, half width, roof
BX, BZ = 72.0, 94.0                              # play bounds half sizes
PIT = (-15.0, 15.0, -2.0, 12.0)
LIFT = (-5.0, 5.0, 26.5, 41.0)                   # the lift opening in the stage: x0, x1, z0, z1
ARCH = (17.0, 17.0, 8.5)                         # proscenium: half width, spring line, rise
ROOF_HOLE = (-8.0, -17.0, 19.0, 20.0)            # x, z, half axes in plan
CH_C, CH_R = np.array([0.0, 14.2, -15.0]), 13.5  # the fallen chandelier


# =============================================================================================== small helpers
def unit(v):
    v = np.asarray(v, float)
    return v / max(np.linalg.norm(v), 1e-12)


def smoothstep(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0 + 1e-12), 0, 1)
    return t * t * (3 - 2 * t)


def rgb(c):
    return np.asarray(tg.rgb(c) if isinstance(c, str) else c, np.float64)


def colored(mesh, c):
    mesh.C[:, :3] = rgb(c).astype(np.float32)
    return mesh


def cuts(a, b, step, extra=()):
    """Grid lines from a to b about `step` apart that always include the `extra` positions."""
    keys = sorted({float(a), float(b)} | {float(e) for e in extra if a < e < b})
    out = [keys[0]]
    for p, q in zip(keys[:-1], keys[1:]):
        n = max(1, int(round((q - p) / step)))
        out += list(p + (q - p) * np.arange(1, n + 1) / n)
    return np.array(out)


def merge_cells(full, at, thick, idx):
    """Cover the whole cells of a plate with the largest flat rectangles (every grid point within 1.5 cm of its bilinear place)."""
    W = [at(0.0)] + ([at(-thick)] if thick > 0 else []); left = full.copy(); out = []; nu, nv = full.shape

    def flat(i0, i1, j0, j1):
        a = np.linspace(0, 1, i1 - i0 + 1)[:, None, None]; b = np.linspace(0, 1, j1 - j0 + 1)[None, :, None]
        for w in W:
            g = w[i0:i1 + 1, j0:j1 + 1]; e, f, h, k = g[0, 0], g[-1, 0], g[-1, -1], g[0, -1]
            n = np.cross(f - e, k - e); n = n / max(np.linalg.norm(n), 1e-9)
            if abs((h - e) @ n) > 0.015 or np.abs((g - e) @ n).max() > 0.015:
                return False
            for s0, s1, r in ((e, k, g[0]), (f, h, g[-1]), (e, f, g[:, 0]), (k, h, g[:, -1])):    # the four sides must be straight
                d = s1 - s0; d = d / max(np.linalg.norm(d), 1e-9); q = r - s0
                if np.linalg.norm(q - np.outer(q @ d, d), axis=1).max() > 0.015:
                    return False
        return True

    for i in range(nu):
        for j in range(nv):
            if not left[i, j]:
                continue
            i1, j1 = i + 1, j + 1
            while j1 < nv and left[i, j1] and flat(i, i1, j, j1 + 1):
                j1 += 1
            while i1 < nu and left[i1, j:j1].all() and flat(i, i1 + 1, j, j1):
                i1 += 1
            left[i:i1, j:j1] = False; a, b, d, e = idx[(i, j)], idx[(i1, j)], idx[(i1, j1)], idx[(i, j1)]; out += [(a, b, d), (a, d, e)]
    return out


def sheet(us, vs, M, field=None, mask=None, thick=0.0, rim_outer=True, flip=False):
    """A plate over a (u, v) grid with rectangular holes (`mask(uc, vc)` True = keep the cell) and ragged holes (`field(u, v)`
    > 0 = keep, cut by marching squares). M(u, v, w) -> world points; w runs from 0 (front) to -thick (back).
    Returns front, back and rim meshes with UVs in metres. Front normals follow dM/dw (or its opposite with flip)."""
    us, vs = np.asarray(us, float), np.asarray(vs, float)
    nu, nv = len(us), len(vs)
    U, Vv = np.meshgrid(us, vs, indexing="ij")
    Fv = np.ones_like(U) if field is None else np.asarray(field(U, Vv), float)
    Fv = np.where(np.abs(Fv) < 1e-5, 1e-5, Fv)
    keep = np.ones((nu - 1, nv - 1), bool)
    if mask is not None:
        keep = np.asarray(mask((us[:-1, None] + us[1:, None]) / 2 + 0 * vs[None, :-1], (vs[None, :-1] + vs[None, 1:]) / 2 + 0 * us[:-1, None]), bool)
    pts, idx, tris, full, part = [], {}, [], np.zeros((nu - 1, nv - 1), bool), []

    def node(i, j):
        k = (i, j)
        if k not in idx:
            idx[k] = len(pts); pts.append((us[i], vs[j]))
        return idx[k]

    def cross(a, b):
        k = (a, b) if a < b else (b, a)
        if k not in idx:
            fa, fb = Fv[k[0]], Fv[k[1]]
            t = float(np.clip(fa / (fa - fb), 0.06, 0.94))
            idx[k] = len(pts)
            pts.append((us[k[0][0]] * (1 - t) + us[k[1][0]] * t, vs[k[0][1]] * (1 - t) + vs[k[1][1]] * t))
        return idx[k]

    for i, j in zip(*np.nonzero(keep)):
        c = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
        s_ = [Fv[k] > 0 for k in c]
        if all(s_):
            a, b, d, e = (node(*k) for k in c); full[i, j] = True
            tris += [(a, b, d), (a, d, e)] if (i + j) % 2 else [(a, b, e), (b, d, e)]
        elif any(s_):
            if s_[0] == s_[2] and s_[1] == s_[3]:                      # saddle: two separate corners
                for q in range(4):
                    if s_[q]:
                        tris.append((node(*c[q]), cross(c[q], c[(q + 1) % 4]), cross(c[(q - 1) % 4], c[q]))); part.append(tris[-1])
                continue
            poly = []
            for q in range(4):
                if s_[q]:
                    poly.append(node(*c[q]))
                if s_[q] != s_[(q + 1) % 4]:
                    poly.append(cross(c[q], c[(q + 1) % 4]))
            new = [(poly[0], poly[q], poly[q + 1]) for q in range(1, len(poly) - 1)]; tris += new; part += new
    p2 = np.array(pts, float).reshape(-1, 2); I = np.array(tris, int).reshape(-1, 3)
    if len(I) == 0:
        return mf.Mesh(), mf.Mesh(), mf.Mesh()
    P0 = np.asarray(M(p2[:, 0], p2[:, 1], np.zeros(len(p2))), float)
    e_ = 1e-3
    N0 = np.asarray(M(p2[:, 0], p2[:, 1], np.full(len(p2), e_)), float) - P0
    N0 /= np.maximum(np.linalg.norm(N0, axis=1, keepdims=True), 1e-12)
    if flip:
        N0 = -N0
    fn = np.cross(P0[I[:, 1]] - P0[I[:, 0]], P0[I[:, 2]] - P0[I[:, 0]])
    bad = (fn * N0[I[:, 0]]).sum(1) < 0
    I[bad] = I[bad][:, ::-1]
    front = mf.Mesh(P0, I, N0, p2)
    Ic = np.array(merge_cells(full, lambda w: np.asarray(M(U.ravel(), Vv.ravel(), np.full(nu * nv, w)), float).reshape(nu, nv, 3), thick, idx) + part, int).reshape(-1, 3)
    bad = (np.cross(P0[Ic[:, 1]] - P0[Ic[:, 0]], P0[Ic[:, 2]] - P0[Ic[:, 0]]) * N0[Ic[:, 0]]).sum(1) < 0; Ic[bad] = Ic[bad][:, ::-1]
    front.tags = dict(solid=mf.Mesh(P0, Ic, N0, p2))                        # what the player bumps into: the same plate in far fewer triangles
    if thick <= 0:
        return front, mf.Mesh(), mf.Mesh()
    P1 = np.asarray(M(p2[:, 0], p2[:, 1], np.full(len(p2), -thick)), float)
    back = mf.Mesh(P1, I[:, ::-1].copy(), -N0, p2); back.tags = dict(solid=mf.Mesh(P1, Ic[:, ::-1].copy(), -N0, p2))
    ed = np.concatenate([I[:, [0, 1]], I[:, [1, 2]], I[:, [2, 0]]])
    key = np.sort(ed, 1)
    _, inv, cnt = np.unique(key, axis=0, return_inverse=True, return_counts=True)
    b = ed[cnt[inv.reshape(-1)] == 1]
    if not rim_outer:
        tol = 1e-6
        on = lambda k, v: (np.abs(p2[b[:, 0], k] - v) < tol) & (np.abs(p2[b[:, 1], k] - v) < tol)  # noqa: E731
        b = b[~(on(0, us[0]) | on(0, us[-1]) | on(1, vs[0]) | on(1, vs[-1]))]
    if len(b) == 0:
        return front, back, mf.Mesh()
    A, B_, C_, D = P0[b[:, 0]], P0[b[:, 1]], P1[b[:, 1]], P1[b[:, 0]]
    Pr = np.stack([A, B_, C_, D], 1).reshape(-1, 3)
    k4 = np.arange(len(b))[:, None] * 4
    Ir = np.concatenate([k4 + [0, 2, 1], k4 + [0, 3, 2]])
    L = np.linalg.norm(B_ - A, axis=1)
    acc = np.concatenate([[0], np.cumsum(L)[:-1]])
    UVr = np.stack([np.stack([acc, 0 * L], 1), np.stack([acc + L, 0 * L], 1), np.stack([acc + L, 0 * L + thick], 1), np.stack([acc, 0 * L + thick], 1)], 1).reshape(-1, 2)
    rim = mf.Mesh(Pr, Ir, None, UVr)
    rim.recompute_normals(False)
    return front, back, rim


def plane_map(o, u, v, n):
    """Affine map for sheet(): origin o, unit axes u and v, front normal n."""
    o, u, v, n = (np.asarray(a, float) for a in (o, u, v, n))
    return lambda a, b, w: o + np.outer(a, u) + np.outer(b, v) + np.outer(w, n)


def rect_mask(*rects):
    """Keep cells that are outside every (u0, u1, v0, v1) rectangle."""
    def f(u, v):
        k = np.ones(np.broadcast(u, v).shape, bool)
        for (a, b, c, d) in rects:
            k &= ~((u > a) & (u < b) & (v > c) & (v < d))
        return k
    return f


def ragged(cu, cv, ru, rv, seed, rough=0.16, scale=6.0):
    """Signed field of a burnt hole: > 0 outside a noisy ellipse (metres, roughly)."""
    def f(u, v):
        du, dv = (np.asarray(u) - cu) / ru, (np.asarray(v) - cv) / rv
        r = np.hypot(du, dv)
        n = nz.fbm2(np.asarray(u) / scale + seed * 3.1, np.asarray(v) / scale - seed * 1.7, 3, seed=seed)
        return (r - 1 - rough * 1.7 * n) * min(ru, rv)
    return f


# =============================================================================================== scene and materials
s = mf.Scene(SLUG, title=TITLE, creator=CREATOR, env="moonlit")
s.openness = False                                # vertex alpha is real alpha here (beams, decals)
s.bounds(-BX, -BZ, BX, BZ)
MAT = {}


# =============================================================================================== textures and materials
import inspect

TEXREV = 3
BACK_X, BACK_Y0, BACK_H = 20.0, 2.0, 30.0         # the painted backdrop: 40 m wide, 30 m high
MOUTH = (0.0, 9.0, 8.2, 6.6)                      # the burnt hole = the singer's mouth: x, y, half width, half height


def _t_asphalt(size=512, seed=26, rev=TEXREV, **_):
    """Street and tar roof: fine grain, square repair patches, tar seams, long cracks, oil."""
    X, Y = nz.grid(size); f = tg.n01(size, 60, 2, seed); m = tg.n01(size, 4, 5, seed + 1); k = tg.n01(size, 14, 3, seed + 2)
    v = 0.235 + 0.10 * (m - 0.5) + 0.09 * (f - 0.5) + 0.05 * (k - 0.5); h = 0.6 * f + 0.2 * m
    for (x0, x1, y0, y1, d) in ((0.08, 0.36, 0.10, 0.30, -0.022), (0.60, 0.94, 0.52, 0.80, 0.018)):
        ins = (X > x0) & (X < x1) & (Y > y0) & (Y < y1); ed = np.minimum(np.minimum(np.abs(X - x0), np.abs(X - x1)), np.minimum(np.abs(Y - y0), np.abs(Y - y1)))
        v = np.where(ins, v + d, v); near = (X > x0 - 0.008) & (X < x1 + 0.008) & (Y > y0 - 0.008) & (Y < y1 + 0.008) & (ed < 0.008); v = np.where(near, v * 0.72, v); h = np.where(near, 0.35, h)
    cr = tg._cracks(size, seed + 4, 4, 0.010); v = v * (1 - 0.65 * cr); wet = tg.smooth(0.52, 0.72, tg.n01(size, 3, 4, seed + 6)); v = v * (1 - 0.35 * wet)
    a = np.dstack([v * 1.0, v * 1.0, v * 1.06])
    return tg.out(a, h - 0.6 * cr, 0.86 - 0.52 * wet, 0.0, 1 - 0.4 * cr)


def _soot(size, seed, amount=0.5):
    """0..1 soot: big blotches with long vertical licks."""
    X, Y = nz.grid(size)
    big = nz.tile_fbm(size, 2, 4, seed=seed, warp=0.6) * 0.5 + 0.5
    lick = nz.tile_fbm(size, 6, 3, seed=seed + 5) * 0.5 + 0.5
    return tg.smooth(1 - amount, 1.25 - amount * 0.5, big * 0.75 + lick * 0.35)


def _t_plaster(size=512, seed=4, rev=TEXREV, **_):
    """Old painted plaster after a fire: crazed paint, blistered patches down to grey-brown undercoat, water runs."""
    X, Y = nz.grid(size)
    m = tg.n01(size, 3, 5, seed); f = tg.n01(size, 24, 4, seed + 1)
    base = np.ones((size, size, 3)) * [0.80, 0.78, 0.75]
    a = base * (0.86 + 0.16 * m + 0.08 * f)[..., None]
    peel_n = nz.tile_fbm(size, 5, 5, seed=seed + 2, warp=0.8) * 0.5 + 0.5
    peel_n = peel_n - 0.16 * tg.smooth(0.62, 0.40, tg.n01(size, 2, 3, seed + 21))                     # blisters gather in a few places instead of dotting the wall
    peel = tg.smooth(0.615, 0.632, peel_n); rim = tg.smooth(0.585, 0.615, peel_n) * (1 - peel)
    under = tg.ramp(f, [(0, "#85776a"), (1, "#a59685")])
    lath = 0.5 + 0.5 * np.sin(Y * 2 * np.pi * 40)
    deep = tg.smooth(0.70, 0.715, peel_n)
    under = tg.mix(under, tg.ramp(lath, [(0, "#2d2420"), (0.5, "#59463a"), (1, "#6e5847")]), deep)
    a = tg.mix(a, under, peel)
    a *= (1 + 0.10 * rim)[..., None]
    runs = nz.fbm2(X * 22, Y * 2 + 0.0 * X, 3, seed=seed + 7, period=2)
    runs = tg.smooth(0.56, 0.86, np.repeat(tg.n01(size, 26, 2, seed + 8)[:1], size, 0) * 0.62 + 0.42 * m)
    a = tg.mix(a, a * np.array([0.66, 0.60, 0.54]), runs * 0.55)
    cr = tg._cracks(size, seed + 3, 5, 0.012)
    a *= (1 - 0.55 * cr)[..., None]
    a = tg.mix(a, np.ones_like(a) * [0.11, 0.10, 0.105], _soot(size, seed + 11, 0.52) * 0.72)
    h = 0.25 * f + 0.35 * (1 - peel) + 0.25 * rim - 0.5 * cr - 0.2 * deep * (1 - lath)
    return tg.out(a, h, 0.82 + 0.1 * f, 0.0, 1 - 0.3 * peel - 0.3 * cr)


def _t_brick(size=512, seed=9, rev=TEXREV, **_):
    d = tg.brick(size, seed, color="#6f4437", color2="#9a6650", mortar="#6d6660", rows=22, cols=8, soot=0.0)
    m = tg.n01(size, 3, 5, seed + 2); lime = tg.smooth(0.62, 0.8, tg.n01(size, 5, 4, seed + 3, warp=0.7))
    a = d["albedo"] * (0.82 + 0.34 * m)[..., None]
    a = tg.mix(a, np.ones_like(a) * [0.62, 0.58, 0.55], lime * 0.35)
    a = tg.mix(a, np.ones_like(a) * [0.14, 0.12, 0.125], _soot(size, seed + 4, 0.42) * 0.35)
    d["albedo"] = np.clip(a * 1.12, 0, 1)
    return d


def _t_boards(size=512, seed=3, rev=TEXREV, **_):
    """Stage boards: black paint worn through to pine, screw lines, tape marks and scorches."""
    d = tg.wood_planks(size, seed, color="#a27a55", dark="#5d412c", planks=10, gap=0.006)
    X, Y = nz.grid(size)
    wear = tg.n01(size, 4, 5, seed + 5, warp=0.6)
    pid = nz.rand01(np.floor(Y * 10).astype(np.int64), seed=seed + 9)
    paint = tg.smooth(0.40, 0.62, 1 - wear + 0.18 * (pid - 0.5))
    a = tg.mix(d["albedo"], d["albedo"] * 0.16 + np.array([0.105, 0.10, 0.115]), paint)
    r = np.random.default_rng(seed)
    for k in range(7):                                                    # gaffer-tape crosses and dashes
        cx, cy, an = r.random(), r.random(), r.uniform(0, np.pi)
        col = tg.rgb(["#d8d2c4", "#d0326e", "#a8c832", "#d8d2c4"][k % 4])
        for q in range(1 + (k % 2)):
            t = an + q * np.pi / 2
            px = (X - cx + 0.5) % 1 - 0.5; py = (Y - cy + 0.5) % 1 - 0.5
            u, v = px * np.cos(t) + py * np.sin(t), -px * np.sin(t) + py * np.cos(t)
            msk = (np.abs(u) < 0.045) & (np.abs(v) < 0.008) & (wear < 0.72)
            a[msk] = col * (0.55 + 0.3 * wear[msk])[..., None]
    scr = tg._scratches(size, seed + 4, 60)
    a = tg.mix(a, np.ones_like(a) * [0.42, 0.36, 0.30], scr * 0.35)
    a = tg.mix(a, np.ones_like(a) * [0.05, 0.045, 0.045], tg.smooth(0.70, 0.86, tg.n01(size, 3, 4, seed + 6)) * 0.85)
    return tg.out(a, d["height"], 0.45 + 0.35 * (1 - paint) + 0.1 * wear, 0.0, d["ao"])


def _t_char(size=512, seed=6, rev=TEXREV, **_):
    """Charred timber: alligator scales, ash in the cracks. Mid grey so that vertex tints decide how burnt it is."""
    X, Y = nz.grid(size)
    f1, f2, cid = nz.tile_worley(size, 6, seed, 0.95)
    q = (np.arange(size) * 5) % size                                       # squeeze the cells to long scales along the grain
    f1, f2, cid = f1[q], f2[q], cid[q]
    e = tg.smooth(0.01, 0.12, f2 - f1)
    grain = nz.fbm2(X * 4, Y * 64, 3, seed=seed + 1, period=4) * 0.5 + 0.5
    b = nz.rand01(cid.astype(np.int64), seed=seed + 2)
    v = 0.22 + 0.20 * e * (0.5 + 0.8 * b) + 0.42 * grain * (0.6 + 0.4 * e)
    ash = tg.smooth(0.6, 0.8, tg.n01(size, 5, 4, seed + 3))
    a = np.dstack([v * 1.04, v * 0.98, v * 0.95])
    a = tg.mix(a, np.ones_like(a) * [0.62, 0.60, 0.59], ash * (1 - e) * 0.35)
    return tg.out(a, e * 0.8 + 0.2 * grain, 0.78, 0.0, 0.5 + 0.5 * e)


def _t_carpet(size=512, seed=8, rev=TEXREV, **_):
    """Theatre carpet: gold fans on wine red, trodden, singed."""
    X, Y = nz.grid(size)
    n = 5
    a = np.ones((size, size, 3)) * [0.42, 0.055, 0.085]
    done = np.zeros((size, size), bool)
    for row in range(-1, 2 * n + 2):                                       # scallops, front rows cover the ones behind
        cy = row / (2.0 * n)
        off = 0.5 * (row % 2)
        px = ((X * n + off) % 1) - 0.5; py = (Y - cy) * n
        r = np.hypot(px, py)
        inside = (r < 0.5) & (py <= 0.02) & ~done
        th = np.arctan2(-py, px)
        rays = np.abs(((th / np.pi * 9) % 1) - 0.5)
        band = (np.abs(r - 0.455) < 0.026) | ((r > 0.20) & (r < 0.40) & (rays < 0.10)) | (np.abs(r - 0.15) < 0.022) | (r < 0.06)
        a[inside & band] = [0.66, 0.44, 0.17]
        a[inside & ~band & (r > 0.40)] = [0.30, 0.035, 0.07]
        done |= inside
    w = tg.n01(size, 4, 5, seed); f = tg.n01(size, 40, 2, seed + 1)
    a *= (0.66 + 0.42 * w + 0.14 * f)[..., None]
    burn = tg.smooth(0.63, 0.78, tg.n01(size, 4, 5, seed + 3, warp=0.5))
    a = tg.mix(a, np.ones_like(a) * [0.055, 0.045, 0.045], burn * 0.9)
    return tg.out(a, 0.6 * f + 0.4 * w - 0.4 * burn, 0.95, 0.0, 1.0)


def _t_velvet(size=512, seed=12, rev=TEXREV, **_):
    X, Y = nz.grid(size)
    fold = 0.5 + 0.5 * np.sin(2 * np.pi * (X * 6 + 0.10 * nz.tile_fbm(size, 2, 2, seed=seed)))
    nap = tg.n01(size, 30, 2, seed + 1); w = tg.n01(size, 3, 4, seed + 2)
    v = 0.30 + 0.62 * fold ** 1.5 + 0.10 * nap - 0.12 * w
    a = np.dstack([v, v * 0.96, v * 0.95])
    return tg.out(a, fold, 0.85, 0.0, 0.55 + 0.45 * fold)


def _t_gilt(size=512, seed=14, rev=TEXREV, **_):
    """Gilded plaster relief: rosettes in lozenges between bead rows; gold leaf rubbed off, soot in the hollows."""
    X, Y = nz.grid(size)
    n = 3
    u, v = (X * n) % 1 - 0.5, (Y * n) % 1 - 0.5
    r, th = np.hypot(u, v), np.arctan2(v, u)
    pet = tg.smooth(0.0, 0.10, (0.20 + 0.11 * np.cos(8 * th)) - r)
    pet2 = tg.smooth(0.0, 0.05, (0.10 + 0.045 * np.cos(8 * th + np.pi)) - r)
    loz = 1 - tg.smooth(0.015, 0.05, np.abs(np.abs(u) + np.abs(v) - 0.43))
    corner = tg.smooth(0.0, 0.05, 0.12 - np.hypot(np.abs(u) - 0.5, np.abs(v) - 0.5))
    bx = (X * n * 6) % 1 - 0.5
    bead = 0 * X
    h = np.clip(0.8 * pet + 0.5 * pet2 + 0.65 * loz + 0.8 * corner + bead, 0, 1.4)
    f = tg.n01(size, 20, 4, seed); m = tg.n01(size, 3, 5, seed + 1)
    lost = tg.smooth(0.60, 0.68, tg.n01(size, 7, 5, seed + 2, warp=0.5))
    gold = tg.ramp(np.clip(h / 1.2 + 0.18 * (f - 0.5), 0, 1), [(0, "#4a3013"), (0.35, "#8f6224"), (0.8, "#d9a548"), (1, "#f6d586")])
    a = tg.mix(gold, np.ones_like(gold) * [0.66, 0.60, 0.53] * (0.7 + 0.4 * f)[..., None], lost)
    a = tg.mix(a, np.ones_like(a) * [0.10, 0.085, 0.08], _soot(size, seed + 3, 0.45) * 0.7)
    a *= (0.80 + 0.3 * m)[..., None]
    return tg.out(a, h, 0.36 + 0.4 * lost + 0.12 * f, 0.55 * (1 - lost), 0.45 + 0.55 * np.clip(h, 0, 1))


def _t_slate(size=512, seed=16, rev=TEXREV, **_):
    mask, bid, u, v = tg._bond(size, 12, 7, 0.5, 0.035, seed=seed)
    f = tg.n01(size, 24, 4, seed + 1); m = tg.n01(size, 3, 4, seed + 2)
    miss = bid > 0.93
    a = tg.ramp(np.clip(bid * 0.7 + 0.3 * f, 0, 1), [(0, "#3d434f"), (0.5, "#5a6272"), (1, "#7d8596")])
    a = tg.mix(a, np.ones_like(a) * [0.20, 0.16, 0.14], miss * 0.9)
    a *= ((1 - 0.75 * mask) * (0.72 + 0.32 * v) * (0.8 + 0.3 * m))[..., None]
    return tg.out(a, (1 - mask) * (0.5 + 0.5 * v) * (1 - 0.7 * miss) + 0.1 * f, 0.5 + 0.2 * f, 0.0, 1 - 0.5 * mask)


def _t_lino(size=512, seed=18, rev=TEXREV, **_):
    """Backstage floor: checkerboard lino, scuffed to the grey, tyre marks, wet sheen in the hollows."""
    X, Y = nz.grid(size)
    n = 6
    cx, cy = np.floor(X * n).astype(np.int64), np.floor(Y * n).astype(np.int64)
    chk = (cx + cy) % 2; tid = nz.rand01(cx, cy, seed=seed)
    f = tg.n01(size, 28, 3, seed + 1); m = tg.n01(size, 3, 5, seed + 2)
    a = np.where(chk[..., None] > 0, np.array([0.70, 0.65, 0.56]), np.array([0.17, 0.155, 0.17])) * (0.80 + 0.22 * tid + 0.1 * f)[..., None]
    gone = (tid > 0.90)
    a = np.where(gone[..., None], np.array([0.34, 0.31, 0.29]) * (0.7 + 0.5 * f)[..., None], a)
    e = np.minimum(np.minimum((X * n) % 1, 1 - (X * n) % 1), np.minimum((Y * n) % 1, 1 - (Y * n) % 1))
    a *= (1 - 0.5 * (1 - tg.smooth(0.0, 0.03, e)))[..., None]
    dirt = tg.smooth(0.45, 0.8, m)
    a = tg.mix(a, np.ones_like(a) * [0.12, 0.105, 0.10], dirt * 0.62)
    a = tg.mix(a, np.ones_like(a) * [0.08, 0.075, 0.08], tg._scratches(size, seed + 3, 46) * 0.6)
    return tg.out(a, 0.5 + 0.2 * f - 0.5 * gone - 0.3 * (e < 0.012), 0.42 + 0.35 * dirt + 0.1 * f, 0.0, 1.0)


def _t_marble(size=512, seed=20, rev=TEXREV, **_):
    """Foyer terrazzo: cream field, black-and-wine star set in brass strips, one star per tile."""
    X, Y = nz.grid(size)
    f1, _, cid = nz.tile_worley(size, 44, seed, 1.0)
    chip = nz.rand01(cid.astype(np.int64), seed=seed)
    u, v = X - 0.5, Y - 0.5
    r, th = np.hypot(u, v), np.arctan2(v, u)
    k = np.abs(((th / (2 * np.pi) * 8) % 1) - 0.5) * 2
    star = r < 0.16 + 0.26 * k ** 1.6
    ringm = np.abs(r - 0.46) < 0.014
    a = np.where(star[..., None], np.where((((th / (2 * np.pi) * 8) % 1) < 0.5)[..., None], np.array([0.13, 0.11, 0.12]), np.array([0.44, 0.10, 0.12])), np.array([0.74, 0.69, 0.60]))
    a = np.where(ringm[..., None], np.array([0.70, 0.50, 0.24]), a)
    grid_ = np.minimum(np.abs(u), np.abs(v)) * 0 + np.minimum(np.minimum(X, 1 - X), np.minimum(Y, 1 - Y)) < 0.008
    a = np.where(grid_[..., None], np.array([0.62, 0.46, 0.24]), a)
    a = a * (0.80 + 0.34 * chip * (f1 < 0.42))[..., None]
    m = tg.n01(size, 3, 5, seed + 2)
    a = tg.mix(a, np.ones_like(a) * [0.12, 0.10, 0.10], tg.smooth(0.5, 0.85, m) * 0.65)
    cr = tg._cracks(size, seed + 4, 4, 0.01)
    a *= (1 - 0.6 * cr)[..., None]
    return tg.out(a, 0.5 - 0.5 * cr, 0.26 + 0.4 * tg.smooth(0.4, 0.8, m), 0.0, 1.0)


def _t_iron(size=512, seed=22, rev=TEXREV, **_):
    """Painted steel, light grey so vertex tints colour it: chips, rust streaks, seams every half tile."""
    d = tg.painted_metal(size, seed, color="#c6c2bd", metal_color="#8a8680", wear=0.32, panels=2, roughness=0.52)
    rust = tg.smooth(0.58, 0.74, tg.n01(size, 5, 5, seed + 4, warp=0.7))
    a = tg.mix(d["albedo"], tg.ramp(tg.n01(size, 16, 3, seed + 5), [(0, "#3a1e12"), (1, "#8c4a24")]), rust * 0.75)
    a = tg.mix(a, np.ones_like(a) * [0.12, 0.11, 0.11], _soot(size, seed + 6, 0.38) * 0.6)
    d["albedo"] = a; d["metal"] = d["metal"] * 0.4 * (1 - rust); d["rough"] = np.clip(d["rough"] + 0.3 * rust, 0, 1)
    return d


def _t_facade(size=512, seed=24, rev=TEXREV, **_):
    """Neighbor houses: 5 bays by 4 floors per tile. Tall sashes in stone surrounds with keystones, balcony rails, drawn curtains;
    a few rooms are still lit."""
    X, Y = nz.grid(size); nx, ny = 5, 4
    cx, cy = np.floor(X * nx).astype(int), np.floor(Y * ny).astype(int); u, v = (X * nx) % 1, (Y * ny) % 1; cid = cy * nx + cx
    b = tg.brick(size, seed, color="#6a4a40", color2="#8a6656", mortar="#5f5550", rows=56, cols=24, soot=0.2); a = b["albedo"].copy()
    top = np.where(cy % 2 == 0, 0.16, 0.20); sur = (np.abs(u - 0.5) < 0.30) & (v > top - 0.07) & (v < 0.86); win = (np.abs(u - 0.5) < 0.215) & (v > top) & (v < 0.80)
    key = (np.abs(u - 0.5) < 0.055) & (v > top - 0.12) & (v < top); sill = (np.abs(u - 0.5) < 0.35) & (np.abs(v - 0.84) < 0.022); band = (v < 0.045) | (v > 0.975)
    stone = np.array([0.56, 0.52, 0.49]) * (0.86 + 0.2 * tg.n01(size, 20, 3, seed + 1))[..., None]; a = np.where((sur | key | sill | band)[..., None], stone, a)
    shade = (sur & ~win & (u < 0.5)) | (v < 0.045) & (v > 0.03); a = np.where(shade[..., None], a * 0.72, a)
    rid = nz.rand01(cx, cy, seed=seed + 3); glass = np.array([0.055, 0.07, 0.105]) + 0.07 * tg.smooth(0.35, 0.9, (u * 0.8 + 1 - v))[..., None]
    curt = win & (np.abs(u - 0.5) > 0.10 + 0.08 * rid); fold = 0.5 + 0.5 * np.sin(u * 150); cc = np.where((rid > 0.5)[..., None], np.array([0.30, 0.25, 0.22]), np.array([0.24, 0.12, 0.13]))
    a = np.where(win[..., None], glass, a); a = np.where((curt & (rid > 0.25))[..., None], cc * (0.55 + 0.35 * fold)[..., None], a)
    bars = win & ((np.abs(u - 0.5) < 0.013) | (np.abs(v - (top + 0.30)) < 0.010) | (np.abs(u - 0.5) > 0.203) | (v < top + 0.012) | (v > 0.788)); a[bars] = [0.62, 0.58, 0.54]
    rail = (cy == 2) & (np.abs(u - 0.5) < 0.33) & (v > 0.60) & (v < 0.82) & ((np.abs((u * 26) % 1 - 0.5) < 0.16) | (v < 0.625) | (v > 0.80)); a[rail] = [0.09, 0.085, 0.10]
    boarded = np.isin(cid, [7, 18]) & win; a = np.where(boarded[..., None], np.array([0.36, 0.27, 0.19]) * (0.7 + 0.4 * (np.abs((v * 9) % 1 - 0.5) > 0.06))[..., None], a)
    lit = np.isin(cid, [3, 11, 14]) & win & ~bars & ~rail; warm = np.where((cid == 14)[..., None], np.array([0.40, 0.60, 0.80]), np.array([1.0, 0.64, 0.28])); e = np.zeros_like(a)
    e = np.where(lit[..., None], warm * (np.where(curt, 0.45, 0.80) * (0.75 + 0.4 * (1 - v)))[..., None], e); a = np.where(lit[..., None], a * 0.4, a)
    sm = tg.n01(size, 5, 4, seed + 6); drip = np.clip(v - 0.86, 0, 1) * 0 + 1.0
    a = a * (0.74 + 0.42 * sm)[..., None] * np.where(rail & lit, 1, drip)[..., None]
    return tg.out(a, 0.5 + 0 * X, np.where(win, 0.2, 0.88), 0.0, 1.0, emission=e)


def _t_backdrop(size=1024, seed=30, rev=TEXREV, **_):
    """The painted backcloth: a singer's face, eyes shut, mouth wide open. The mouth is where the fire went through."""
    from PIL import Image, ImageDraw, ImageFilter
    S = size * 2
    im = Image.new("RGB", (S, S), "#14304a"); d = ImageDraw.Draw(im)

    def X(x): return (x + BACK_X) / (2 * BACK_X) * S
    def Y(y): return (1 - (y - BACK_Y0) / BACK_H) * S
    def poly(p, c): d.polygon([(X(a), Y(b)) for a, b in p], fill=c)
    def ell(cx, cy, rx, ry, c): d.ellipse([X(cx - rx), Y(cy + ry), X(cx + rx), Y(cy - ry)], fill=c)
    cx, cy = 0.0, 15.0
    for k in range(36):                                                    # sun rays behind the head
        a0, a1 = 2 * math.pi * k / 36, 2 * math.pi * (k + 1) / 36
        c = ["#d98e2b", "#9c2146", "#e9c46a", "#1d4e63"][k % 4]
        poly([(cx, cy), (cx + 40 * math.cos(a0), cy + 40 * math.sin(a0)), (cx + 40 * math.cos(a1), cy + 40 * math.sin(a1))], c)
    ell(cx, cy + 1, 15.2, 15.6, "#14304a"); ell(cx, cy + 1, 14.5, 14.9, "#e9c46a")
    r = np.random.default_rng(seed)
    for k in range(34):                                                    # hair: long flames streaming up and out
        a = math.radians(-28 + 236 * k / 33); L = 14.2 + 3.6 * r.random() + 2.2 * (k % 2)
        b = 0.15
        poly([(cx + 9.0 * math.cos(a - b), 13.5 + 10.0 * math.sin(a - b)), (cx + L * math.cos(a + 0.10), 13.5 + L * math.sin(a + 0.10)),
              (cx + 9.0 * math.cos(a + b), 13.5 + 10.0 * math.sin(a + b))], ["#c2185b", "#8e1245", "#e8478a", "#5d0f38"][k % 4])
    ell(cx, 12.6, 11.2, 12.6, "#e9dcc4")                                   # face
    poly([(-11.2, 12), (-7.5, 3.0), (-9.6, 2.0), (-12, 2)], "#c7b191"); poly([(11.2, 12), (7.5, 3.0), (9.6, 2.0), (12, 2)], "#c7b191")
    for sx in (-1, 1):
        poly([(sx * 1.6, 18.6), (sx * 3.6, 21.0), (sx * 7.0, 21.6), (sx * 10.4, 20.0), (sx * 13.0, 22.2), (sx * 10.2, 17.0), (sx * 6.4, 15.8), (sx * 3.0, 16.6)], "#10222f")   # eye paint
        poly([(sx * 2.4, 18.3), (sx * 4.2, 19.9), (sx * 6.8, 20.3), (sx * 9.4, 18.9), (sx * 8.6, 18.0), (sx * 5.6, 17.3)], "#1aa39a")
        for q in range(6):                                                # lashes on the closed lid
            x0 = 3.0 + q * 1.15
            poly([(sx * x0, 17.0 - 0.1 * q), (sx * (x0 + 0.35), 17.0 - 0.1 * q), (sx * (x0 + 0.5 + 0.12 * q), 14.9)], "#10222f")
        poly([(sx * 2.2, 22.6), (sx * 6.4, 24.6), (sx * 10.6, 23.0), (sx * 6.4, 23.5)], "#10222f")                 # brow
        ell(sx * 8.6, 11.6, 1.9, 1.6, "#e0577f")                                                                # cheek
        poly([(sx * 6.4, 15.6), (sx * 7.1, 15.6), (sx * 7.4, 11.8), (sx * 6.75, 10.6), (sx * 6.1, 11.8)], "#1aa39a")   # painted tear
    ell(0, 23.4, 1.15, 1.15, "#c2185b"); ell(0, 23.4, 0.6, 0.6, "#e9c46a")
    poly([(-0.9, 17.8), (0.9, 17.8), (1.7, 15.9), (0.0, 15.3), (-1.7, 15.9)], "#c7b191")
    mx, my, mw, mh = MOUTH
    ell(mx, my, mw + 1.6, mh + 1.35, "#8e1245"); ell(mx, my, mw + 1.25, mh + 1.0, "#d81b60"); ell(mx, my + 0.35, mw + 0.4, mh + 0.35, "#5d0f38")
    for x in range(-6, 7):                                                 # upper teeth, just above the burnt edge
        d.rounded_rectangle([X(x * 1.15 - 0.52), Y(my + mh + 0.55 - 0.05 * x * x), X(x * 1.15 + 0.52), Y(my + mh - 1.6 - 0.05 * x * x)], radius=int(S * 0.006), fill="#f3ead2")
    for k in range(9):                                                     # painted waves along the foot of the cloth
        ell(-20 + 5 * k, 1.6, 3.4, 2.4, "#1d4e63"); ell(-20 + 5 * k, 1.1, 2.8, 2.0, "#1aa39a")
    im = im.filter(ImageFilter.GaussianBlur(1.2)).resize((size, size), Image.LANCZOS)
    a = np.asarray(im, np.float64) / 255.0
    XX, YY = nz.grid(size)
    wx, wy = XX * 2 * BACK_X - BACK_X, BACK_Y0 + (1 - YY) * BACK_H
    f = tg.n01(size, 60, 3, seed + 1); m = tg.n01(size, 4, 5, seed + 2)
    a *= (0.78 + 0.22 * m + 0.14 * f)[..., None]
    fold = 0.5 + 0.5 * np.sin(XX * 2 * np.pi * 9 + 1.6 * nz.tile_fbm(size, 2, 2, seed=seed + 3))
    a *= (0.86 + 0.16 * fold)[..., None]
    rr = np.hypot((wx - mx) / mw, (wy - my) / mh)
    n = nz.tile_fbm(size, 9, 5, seed=seed + 4)
    b1 = 1 - tg.smooth(1.02, 1.30, rr + 0.22 * n); b2 = 1 - tg.smooth(1.0, 1.10, rr + 0.12 * n)
    a = tg.mix(a, a * np.array([0.62, 0.42, 0.26]), b1 * 0.8)
    a = tg.mix(a, np.ones_like(a) * [0.055, 0.04, 0.035], b2)
    # the fire also climbed the right edge
    e2 = tg.smooth(15.0, 20.0, wx + 3.0 * n + 0.12 * (wy - 14)); a = tg.mix(a, np.ones_like(a) * [0.07, 0.05, 0.045], e2 * 0.95)
    run = tg.smooth(0.55, 0.8, np.repeat(tg.n01(size, 40, 2, seed + 5)[:1], size, 0)) * (0.3 + 0.7 * YY)
    a = tg.mix(a, a * 0.62, run * 0.6)
    return tg.out(a, 0.5 * f + 0.5 * fold, 0.9, 0.0, 1.0)


DECAL = dict(sun=0, eyes=1, bolts=2, dancer=3, moonwave=4, stripes=5, bird=6, hand=7, scorch=8, scorch2=9, puddle=10, crack=11, crown=12, heart=13, drips=14, chevron=15)


def _t_decal(size=1024, seed=40, rev=TEXREV, **_):
    """4 x 4 atlas: eight abstract gig posters (no words), scorches, a crack, sprayed marks."""
    from PIL import Image, ImageDraw, ImageFilter
    cell = size // 4; S = cell * 3
    alb = np.zeros((size, size, 3)); alpha = np.zeros((size, size))
    r = np.random.default_rng(seed)
    pal = [("#e9dcc4", "#c2185b", "#10222f", "#e9c46a"), ("#10222f", "#a8c832", "#e9dcc4", "#d81b60"), ("#d98e2b", "#10222f", "#e9dcc4", "#8e1245"),
           ("#1d4e63", "#e9c46a", "#d81b60", "#e9dcc4"), ("#14304a", "#e9dcc4", "#1aa39a", "#d98e2b"), ("#e9dcc4", "#10222f", "#d81b60", "#1aa39a"),
           ("#c2185b", "#e9dcc4", "#10222f", "#e9c46a"), ("#a8c832", "#10222f", "#e9dcc4", "#c2185b")]
    for k in range(16):
        ro, co = divmod(k, 4); sl = (slice(ro * cell, (ro + 1) * cell), slice(co * cell, (co + 1) * cell))
        yy, xx = np.mgrid[0:cell, 0:cell] / float(cell)
        n1 = tg.n01(cell, 6, 4, seed + 7 * k); n2 = tg.n01(cell, 40, 2, seed + 7 * k + 1)
        if k < 8:
            bg, c1, c2, c3 = pal[k]
            im = Image.new("RGB", (S, S), bg); d = ImageDraw.Draw(im)
            P_ = lambda q: [(S * a, S * b) for a, b in q]                                                # noqa: E731
            E = lambda x, y, rx, ry, c: d.ellipse([S * (x - rx), S * (y - ry), S * (x + rx), S * (y + ry)], fill=c)   # noqa: E731
            if k == 0:
                for q in range(24):
                    a0 = 2 * math.pi * q / 24
                    if q % 2:
                        d.polygon(P_([(0.5, 0.55), (0.5 + math.cos(a0), 0.55 + math.sin(a0)), (0.5 + math.cos(a0 + 0.262), 0.55 + math.sin(a0 + 0.262))]), fill=c1)
                E(0.5, 0.55, 0.24, 0.24, c2); E(0.5, 0.55, 0.19, 0.19, c3)
            elif k == 1:
                for q in range(5):
                    E(0.5, 0.18 + 0.16 * q, 0.34, 0.07, c1 if q % 2 else c3); E(0.5, 0.18 + 0.16 * q, 0.07, 0.07, c2); E(0.5, 0.18 + 0.16 * q, 0.03, 0.03, bg)
            elif k == 2:
                for x in (0.12, 0.40, 0.68):
                    d.polygon(P_([(x + 0.16, 0.08), (x, 0.52), (x + 0.10, 0.52), (x + 0.03, 0.92), (x + 0.24, 0.42), (x + 0.13, 0.42)]), fill=c1 if x != 0.40 else c3)
            elif k == 3:
                E(0.5, 0.22, 0.09, 0.09, c1)
                d.polygon(P_([(0.5, 0.30), (0.78, 0.12), (0.60, 0.44), (0.86, 0.90), (0.52, 0.62), (0.18, 0.90), (0.40, 0.44), (0.20, 0.14)]), fill=c1)
                d.polygon(P_([(0.40, 0.44), (0.60, 0.44), (0.70, 0.66), (0.30, 0.66)]), fill=c2)
            elif k == 4:
                E(0.62, 0.30, 0.20, 0.20, c1); E(0.54, 0.27, 0.18, 0.18, bg)
                for q in range(4):
                    t = np.linspace(0, 1, 40); y = 0.58 + 0.10 * q + 0.035 * np.sin(t * 12 + q)
                    d.polygon(P_(list(zip(t, y)) + [(1, 1), (0, 1)]), fill=[c2, c3, c1, c2][q])
            elif k == 5:
                for q in range(-8, 14, 2):
                    d.polygon(P_([(q * 0.1, 0), (q * 0.1 + 0.1, 0), (q * 0.1 + 0.6, 1), (q * 0.1 + 0.5, 1)]), fill=c1)
                E(0.5, 0.5, 0.27, 0.27, c2); d.pieslice([S * 0.23, S * 0.23, S * 0.77, S * 0.77], 30, 210, fill=c3)
            elif k == 6:
                d.polygon(P_([(0.08, 0.34), (0.48, 0.48), (0.92, 0.16), (0.66, 0.60), (0.74, 0.90), (0.50, 0.70), (0.22, 0.84), (0.38, 0.58)]), fill=c2)
                E(0.78, 0.78, 0.10, 0.10, c3); E(0.60, 0.40, 0.025, 0.025, c1)
            else:
                d.rounded_rectangle([S * 0.34, S * 0.48, S * 0.68, S * 0.84], radius=S * 0.08, fill=c1)
                for q, L in enumerate((0.20, 0.10, 0.13, 0.24)):
                    d.rounded_rectangle([S * (0.34 + 0.087 * q), S * L, S * (0.41 + 0.087 * q), S * 0.62], radius=S * 0.035, fill=c1)
                E(0.51, 0.66, 0.09, 0.06, c2); E(0.51, 0.66, 0.035, 0.035, c3)
            d.rectangle([S * 0.03, S * 0.03, S * 0.97, S * 0.97], outline=c2, width=int(S * 0.018))
            a = np.asarray(im.resize((cell, cell), Image.LANCZOS), np.float64) / 255.0
            a *= (0.72 + 0.35 * n1 + 0.10 * n2)[..., None]
            crease = (np.abs(xx - 0.5) < 0.006) | (np.abs(yy - 0.5) < 0.006); a[crease] *= 1.18
            edge = np.minimum(np.minimum(xx, 1 - xx), np.minimum(yy, 1 - yy))
            tear = edge - 0.012 - 0.12 * np.clip(n1 - 0.55, 0, 1) - 0.35 * np.clip(n1 - 0.60, 0, 1) * (yy > 0.6)
            burn = 1 - tg.smooth(0.0, 0.05, tear)
            a = tg.mix(a, a * np.array([0.45, 0.33, 0.25]), burn * 0.8)
            alb[sl] = a; alpha[sl] = tg.smooth(-0.004, 0.004, tear)
        else:
            im = Image.new("L", (S, S), 0); d = ImageDraw.Draw(im)
            P_ = lambda q: [(S * a, S * b) for a, b in q]                                                # noqa: E731
            col = "#0d0b0c"
            if k in (8, 9):
                rr = np.hypot(xx - 0.5, (yy - 0.5) * (1.0 if k == 8 else 1.35))
                a = np.clip((0.46 - rr) * 4.2 - 1.5 * np.clip(n1 - 0.40, 0, 1) - 0.9 * np.clip(n2 - 0.40, 0, 1) * (rr > 0.2) + 0.25, 0, 1)
                alb[sl] = np.array([0.055, 0.045, 0.045]) * (0.8 + 0.6 * n1)[..., None]; alpha[sl] = a; continue
            if k == 10:
                rr = np.hypot(xx - 0.5, (yy - 0.5) * 1.3) + 0.22 * (n1 - 0.5)
                alb[sl] = np.array([0.05, 0.06, 0.085]); alpha[sl] = 1 - tg.smooth(0.36, 0.40, rr); continue
            if k == 11:
                for q in range(7):
                    a0 = 2 * math.pi * q / 7 + r.uniform(-0.3, 0.3); p = [(0.5, 0.5)]
                    for _i in range(6):
                        a0 += r.uniform(-0.6, 0.6); p.append((p[-1][0] + 0.075 * math.cos(a0), p[-1][1] + 0.075 * math.sin(a0)))
                    d.line(P_(p), fill=255, width=int(S * 0.012))
                    d.line(P_([p[3], (p[3][0] + 0.10 * math.cos(a0 + 1), p[3][1] + 0.10 * math.sin(a0 + 1))]), fill=255, width=int(S * 0.008))
            elif k == 12:
                col = "#e9c46a"; d.polygon(P_([(0.18, 0.72), (0.14, 0.30), (0.34, 0.50), (0.5, 0.20), (0.66, 0.50), (0.86, 0.30), (0.82, 0.72)]), fill=255)
                d.line(P_([(0.24, 0.62), (0.76, 0.62)]), fill=0, width=int(S * 0.03))
            elif k == 13:
                col = "#d81b60"
                for x in (0.35, 0.65):
                    d.ellipse([S * (x - 0.17), S * 0.20, S * (x + 0.17), S * 0.54], fill=255)
                d.polygon(P_([(0.19, 0.42), (0.81, 0.42), (0.5, 0.84)]), fill=255)
                d.line(P_([(0.5, 0.24), (0.42, 0.44), (0.58, 0.54), (0.47, 0.78)]), fill=0, width=int(S * 0.03))
            elif k == 14:
                col = "#a8c832"
                for q in range(9):
                    x = 0.12 + 0.095 * q; L = r.uniform(0.3, 0.85)
                    d.rounded_rectangle([S * (x - 0.025), S * 0.08, S * (x + 0.025), S * L], radius=S * 0.02, fill=255)
                d.rectangle([S * 0.09, S * 0.08, S * 0.91, S * 0.20], fill=255)
            else:
                col = "#e9dcc4"
                for x in (0.14, 0.38, 0.62):
                    d.line(P_([(x, 0.2), (x + 0.22, 0.5), (x, 0.8)]), fill=255, width=int(S * 0.085), joint="curve")
            a = np.asarray(im.filter(ImageFilter.GaussianBlur(S * 0.005)).resize((cell, cell), Image.LANCZOS), np.float64) / 255.0
            if k != 11:
                a = np.clip(a * (0.74 + 0.5 * n1) + 0 * n2, 0, 1)
            a *= np.clip(np.minimum(np.minimum(xx, 1 - xx), np.minimum(yy, 1 - yy)) / 0.03, 0, 1)
            alb[sl] = tg.rgb(col) * (0.80 + 0.3 * n1)[..., None]; alpha[sl] = a
    return tg.out(alb, alpha * 0.2, 0.75, 0.0, 1.0, alpha=alpha)


def _t_solid(size=64, seed=0, rev=TEXREV, **_):
    return tg.out(np.ones((size, size, 3)), None, np.ones((size, size)))


CUSTOM = {"bs_plaster": _t_plaster, "bs_brick": _t_brick, "bs_boards": _t_boards, "bs_char": _t_char, "bs_carpet": _t_carpet, "bs_velvet": _t_velvet,
          "bs_gilt": _t_gilt, "bs_slate": _t_slate, "bs_lino": _t_lino, "bs_marble": _t_marble, "bs_iron": _t_iron, "bs_facade": _t_facade,
          "bs_asphalt": _t_asphalt, "bs_backdrop": _t_backdrop, "bs_decal": _t_decal}
tg.GENERATORS.update(CUSTOM)


def custom_mat(name, gen, tile, size=512, params=None, **kw):
    p = {}
    if gen in CUSTOM:
        p = {"code": hashlib.sha1((inspect.getsource(CUSTOM[gen]) + repr((BACK_X, BACK_Y0, BACK_H, MOUTH))).encode()).hexdigest()[:10]}
    p.update(params or {})
    return mf.Material(name, gen=gen, params=p, tile=tile, size=size, **kw)


MAT.update(
    plaster=custom_mat("plaster_soot", "bs_plaster", 9.0, bump=0.8, normal=0.8),
    brick=custom_mat("brick_soot", "bs_brick", 4.5, bump=0.8, normal=0.8),
    boards=custom_mat("stage_boards_wood", "bs_boards", 4.0, bump=0.5, normal=0.6),
    wood=custom_mat("charred_wood", "bs_char", 2.6, bump=0.9, normal=0.9),
    carpet=custom_mat("carpet_fabric", "bs_carpet", 4.0, normal=0.0),
    velvet=custom_mat("velvet_fabric", "bs_velvet", 3.0, normal=0.0, cull="off"),
    gilt=custom_mat("gilded_plaster_relief", "bs_gilt", 2.4, bump=1.6, normal=1.0),
    slate=custom_mat("roof_slate_stone", "bs_slate", 4.0, bump=0.7, normal=0.7),
    lino=custom_mat("lino_tiles", "bs_lino", 4.8, normal=0.0),
    marble=custom_mat("terrazzo_stone", "bs_marble", 7.5, normal=0.0),
    concrete=custom_mat("concrete_wet", "concrete", 6.0, params={"color": "#8f8a86", "dirt": "#3d3836", "stains": 0.7, "cracks": 0.35}, normal=0.5),
    asphalt=custom_mat("asphalt_wet", "bs_asphalt", 9.0, bump=0.5, normal=0.6),
    facade=custom_mat("neighbor_brick", "bs_facade", 16.0, bump=0.4, normal=0.0, emission=(1, 1, 1), energy=0.85),
    iron=custom_mat("painted_iron_metal", "bs_iron", 3.0, bump=0.7, normal=0.7),
    backdrop=custom_mat("painted_backcloth_fabric", "bs_backdrop", 1.0, size=1024, normal=0.0, cull="off"),
    decal=custom_mat("poster_paper_decal", "bs_decal", 1.0, size=1024, normal=0.0, transparency="cutout", alpha_cutoff=0.45),
    glow=mf.Material("lamp_glow", unshaded=True, cull="off"),
    beam=mf.Material("light_beam_air", unshaded=True, cull="off", transparency="blend"),
    water=mf.Material("puddle_water", tint="#1a2130", roughness=0.06, metallic=0.0),
)
MAT["roofing"] = MAT["asphalt"]
s.pad_mat = MAT["iron"]

ITEMS = {}                                        # material name -> list of meshes, for one item per material and zone


def weather(m, amt=1.0):
    """Big slow stains in the vertex colours so that a texture never repeats visibly, and black licks above every burnt opening."""
    p = m.P.astype(float); n1 = nz.fbm3(p[:, 0] / 17.0, p[:, 1] / 26.0, p[:, 2] / 17.0, 3, seed=61); n2 = nz.fbm3(p[:, 0] / 5.0, p[:, 1] / 9.0, p[:, 2] / 5.0, 2, seed=67)
    k = np.clip(1.06 + 0.42 * n1 + 0.20 * n2, 0.55, 1.35)
    for (x, y, z, rx, ry, rz) in SCORCH:
        dy = p[:, 1] - y; r = np.hypot((p[:, 0] - x) / rx, (p[:, 2] - z) / rz); up = np.where(dy > 0, dy / ry, -dy / (0.35 * ry)); k = k * (1 - 0.78 * np.exp(-(np.maximum(r + 0.45 * n2, 0) ** 2) * 1.5 - up ** 2 * 1.2))
    m.C[:, :3] = (m.C[:, :3] * (1 + (k - 1) * amt)[:, None]).astype(np.float32)
    return m


SCORCH = [(-26, 58, 38, 6, 15, 9), (26, 53, 31, 6, 15, 8), (-55, 11, -27, 5, 6, 6), (55, 11, -35, 5, 6, 6), (0, 19.5, -75, 5.5, 6, 5), (16, 19.5, -75, 5, 6, 5), (0, 15, 57, 8, 10, 5), (-36, 21, -7, 5, 8, 5), (36, 21, -7, 5, 8, 5), (0, 44, -50, 11, 8, 5), (0, 25, 11, 12, 9, 5)]


def add(mesh, mat, collide="mesh", **kw):
    if mesh is None or mesh.nt == 0:
        return None
    if mat in ("brick", "plaster", "slate", "asphalt", "roofing", "facade", "concrete", "carpet", "lino", "marble", "boards"):
        weather(mesh, 0.55 if mat in ("carpet", "lino", "marble") else 1.0)
    solid = (mesh.tags or {}).get("solid"); mesh.tags = None if solid is not None else mesh.tags
    if solid is not None and collide == "mesh":
        kw["collider"] = solid
    return s.add(mesh, MAT[mat] if isinstance(mat, str) else mat, collide=collide, shadows=False, **kw)


def add_sheet(parts, mats, tints=(None, None, None), collide=True):
    """Add front, back and rim of a sheet with their own materials and tints."""
    for m, mat, tint in zip(parts, mats, tints):
        if mat is None or m.nt == 0:
            continue
        if tint is not None:
            colored(m, tint)
        add(m, mat, collide="mesh" if collide else None)


# tints
CREAM, SAGE, OXB, SOOT = (0.92, 0.84, 0.70), (0.55, 0.66, 0.60), (0.55, 0.13, 0.13), (0.30, 0.27, 0.28)
CHAR = (0.16, 0.13, 0.13)
RAW = (0.80, 0.74, 0.68)


# =============================================================================================== the hall
def u_path(r):
    """Horseshoe at distance r from the hall's centre line: straight sides, half circle round (0, UC). Parameter = arc length on
    the wall radius HX, 0 at the east proscenium corner, so the balconies and the wall share grid lines."""
    side = HZ1 - UC
    arc = math.pi * HX

    def f(u):
        u = np.asarray(u, float)
        th = np.clip((u - side) / HX, 0, math.pi)
        x = r * np.cos(th)
        z = UC - r * np.sin(th)
        z = np.where(u < side, HZ1 - u, np.where(u > side + arc, UC + (u - side - arc), z))
        return x, z, np.cos(th), np.where((u >= side) & (u <= side + arc), -np.sin(th), 0.0)
    return f, 2 * side + arc


U_LEN = u_path(HX)[1]
U_MID = U_LEN / 2                                 # the middle of the rear wall


def hall_floor_y(z):
    return np.where(z < PIT[2], 2.0 * (PIT[2] - z) / (PIT[2] - HZ0), 0.0)


def in_u(x, z, r):
    """Signed distance inside the horseshoe of radius r (positive inside)."""
    return np.where(z > UC, r - np.abs(x), r - np.hypot(x, z - UC))


def build_hall():
    pw, L = u_path(HX)

    def Mw(u, v, w):
        x, z, nx, nzz = pw(u)
        return np.stack([x - nx * w, v, z - nzz * w], 1)              # front normal points into the hall
    side_u = HZ1 - (-7.0)                                             # side doors, centred on z = -7
    doors = [(side_u - 5, side_u + 5, -1, 10), (L - side_u - 5, L - side_u + 5, -1, 10),            # stalls level
             (side_u - 4.5, side_u + 4.5, B1, B1 + 8), (L - side_u - 4.5, L - side_u + 4.5, B1, B1 + 8),  # balcony doors to the terraces
             (U_MID - 6.5, U_MID + 6.5, -1, 10.4), (U_MID - 6.0, U_MID + 6.0, B1, B1 + 8.5)]        # rear: vomitory and circle door
    us = cuts(0, L, 3.0, [d[k] for d in doors for k in (0, 1)] + [HZ1 - UC, L - (HZ1 - UC)])
    vs = cuts(-0.5, EAVE + 0.2, 3.2, [10, 10.4, B1, B1 + 8, B1 + 8.5, B2])
    f, b, r = sheet(us, vs, Mw, mask=rect_mask(*doors), thick=2.0, rim_outer=False)
    add_sheet((f, b, r), ("plaster", "brick", "plaster"), (CREAM, RAW, SOOT))
    # outer box of the hall behind the curve, and the gable
    for sx in (-1, 1):
        fr, _, _ = sheet(cuts(-50, UC, 4.0), cuts(1.0, EAVE + 0.3, 4.0, [STRIP_ROOF]), plane_map((sx * 36, 0, 0), (0, 0, 1), (0, 1, 0), (sx, 0, 0)))
        add_sheet((fr, None, None), ("brick", None, None), (RAW, None, None)) if False else add(colored(fr, RAW), "brick")
    gab = lambda x, y: np.where(y > EAVE, (EAVE + (RIDGE - EAVE) * (1 - np.abs(x) / 36.0)) - y, 1.0)   # noqa: E731
    f, b, r = sheet(cuts(-36, 36, 4.0, [-6.5, 6.5, -6, 6]), cuts(1.0, RIDGE + 0.2, 3.0, [10.4, B1, B1 + 8.5, EAVE]),
                    plane_map((0, 0, -50), (1, 0, 0), (0, 1, 0), (0, 0, -1)), field=gab,
                    mask=rect_mask((-6.5, 6.5, 0, 10.4), (-6, 6, B1, B1 + 8.5)), thick=0.6)
    add_sheet((f, b, r), ("brick", None, "brick"), (RAW, None, SOOT))
    # stalls floor, with the pit cut out
    fl = lambda x, z: in_u(x, z, HX + 0.6)                                                      # noqa: E731
    f, b, r = sheet(cuts(-HX - 0.6, HX + 0.6, 3.2, [-15, 15]), cuts(HZ0 - 0.8, HZ1, 3.0, [PIT[2], UC]),
                    lambda x, z, w: np.stack([x, hall_floor_y(z) + w, z], 1), field=fl, mask=rect_mask((PIT[0], PIT[1], PIT[2], 99)))
    add(colored(f, (0.80, 0.70, 0.66)), "carpet")
    # pit walls (the floor belongs to the trap room)
    for o, u, n, a, b_ in (((0, 0, PIT[2]), (1, 0, 0), (0, 0, 1), PIT[0], PIT[1]), ((PIT[0], 0, 0), (0, 0, 1), (1, 0, 0), PIT[2], PIT[3]),
                           ((PIT[1], 0, 0), (0, 0, 1), (-1, 0, 0), PIT[2], PIT[3])):
        fr, _, _ = sheet(cuts(a, b_, 3.0), cuts(TRAP_Y, 0.0, 2.7), plane_map(o, u, (0, 1, 0), n))
        add(colored(fr, SOOT), "brick")
    # balconies: sloped floor, soffit, ragged where the fire took them
    for y0, seed in ((B1, 1), (B2, 2)):
        def Mb(u, v, w, y0=y0):
            x, z, nx, nzz = pw(u)
            return np.stack([x - nx * v, y0 + 1.2 * (1 - v / BD) + w, z - nzz * v], 1)
        ends = 10.0                                                    # the balconies stop at z = 2, short of the organ wall
        if y0 == B2:                                                   # the east side of the upper one came down (z -13..2)
            hole = lambda u, v: np.minimum((u - 24.0) + 2.2 * nz.fbm2(np.asarray(v) / 2.4, np.asarray(u) / 9.0, 3, seed=5) * 1.6,        # noqa: E731
                                           ragged(U_MID + 27, BD + 0.5, 6.5, 6.0, 8, 0.12, 4.0)(u, v))
        else:
            hole = ragged(U_MID - 31, BD + 1.0, 5.0, 4.4, 9, 0.14, 4.0)
        u0 = ends if y0 == B1 else 20.0
        f, b, r = sheet(cuts(u0, L - ends, 2.4, [HZ1 - UC, L - HZ1 + UC]), cuts(-0.1, BD, 2.3), Mb, field=hole, thick=0.7)
        add_sheet((f, b, r), ("carpet", "plaster", "wood"), ((0.72, 0.62, 0.60), CREAM, CHAR))
    # the fallen slab of the upper balcony: a ramp from the lower circle to the upper one
    a, b_ = np.array([29.0, B1 + 0.55, 1.0]), np.array([29.6, B2 + 0.35, -13.6])
    d = unit(b_ - a); side = unit(np.cross([0, 1, 0], d)); up = np.cross(d, side)
    Ls = float(np.linalg.norm(b_ - a))
    f, b, r = sheet(cuts(0, Ls, 2.2), cuts(-3.4, 3.6, 1.8), lambda u, v, w: a + np.outer(u, d) + np.outer(v, side) + np.outer(w, up),
                    field=lambda u, v: 3.3 - np.abs(v) + 1.0 * nz.fbm2(np.asarray(u) / 2.5, np.asarray(v) / 3.0, 3, seed=12), thick=0.6)
    add_sheet((f, b, r), ("carpet", "plaster", "wood"), ((0.66, 0.55, 0.54), CREAM, CHAR))


def roof_hole(x, z):
    a = ragged(ROOF_HOLE[0], ROOF_HOLE[1], ROOF_HOLE[2], ROOF_HOLE[3], 21, 0.15, 8.0)(x, z)
    b = ragged(ROOF_HOLE[0], ROOF_HOLE[1], ROOF_HOLE[2], ROOF_HOLE[3], 21, 0.10, 2.4)(x, z)
    return 0.6 * a + 0.4 * b


def build_hall_roof():
    sl = math.hypot(36.5, RIDGE - EAVE)
    for sx in (-1, 1):
        d = np.array([sx * 36.5, -(RIDGE - EAVE) * 36.5 / 36.0, 0.0]); Ld = float(np.linalg.norm(d)); d /= Ld
        n = np.array([-d[1] * sx, d[0] * sx, 0.0]) * (1 if sx > 0 else 1)
        n = n if n[1] > 0 else -n
        f, b, r = sheet(cuts(0, Ld, 2.6), cuts(-50.6, 12.0, 2.6), plane_map((0, RIDGE + 0.3, 0), d, (0, 0, 1), n),
                        field=lambda u, v, dx=d[0]: roof_hole(u * dx, v), thick=0.55)
        add_sheet((f, b, r), ("slate", "wood", "wood"), ((0.85, 0.88, 0.95), CHAR, CHAR))
    # what is left of the plaster ceiling
    f, b, r = sheet(cuts(-HX - 0.5, HX + 0.5, 3.0), cuts(HZ0 - 0.6, HZ1, 3.0, [UC]),
                    plane_map((0, EAVE - 0.6, 0), (1, 0, 0), (0, 0, 1), (0, -1, 0)),
                    field=lambda x, z: np.minimum(in_u(x, z, HX + 0.5), roof_hole(x, z) - 2.2 + 1.6 * nz.fbm2(x / 3.0, z / 3.0, 2, seed=33)), thick=0.35)
    add_sheet((f, b, r), ("plaster", "wood", "wood"), (CREAM, CHAR, CHAR))


# =============================================================================================== proscenium and tower
def build_proscenium():
    def arch(x, y):
        ax = np.abs(x)
        inside = np.where(y < ARCH[1], ARCH[0] - ax, (1 - np.sqrt((ax / ARCH[0]) ** 2 + (np.maximum(y - ARCH[1], 0) / ARCH[2]) ** 2)) * ARCH[2])
        stage = np.where(y > STAGE_Y - 0.5, -np.minimum(inside, 9), 1.0)
        gable = np.where(ax > 25.99, np.maximum(EAVE + (RIDGE - EAVE) * (1 - ax / 36.0), 0) + 0.3 - y, 1.0)
        return np.minimum(stage, gable)
    holes = lambda x, y: rect_mask((-15, 15, TRAP_Y - 1, STAGE_Y - 0.4), (20.5, 24.5, STAGE_Y, 7.0), (-24.5, -20.5, STAGE_Y, 7.0))(x, y) & ~((np.abs(x) > 26) & (y > 52))          # noqa: E731
    f, b, r = sheet(cuts(-36, 36, 2.6, [-26, 26, -15, 15, -17, 17, -24.5, -20.5, 20.5, 24.5]),
                    cuts(TRAP_Y, TTOP + 0.8, 3.0, [0.6, STAGE_Y - 0.4, STAGE_Y, 7.0, 17, 19, 21, 22.5, 24, EAVE]),
                    plane_map((0, 0, HZ1), (1, 0, 0), (0, 1, 0), (0, 0, -1)), field=arch,
                    mask=holes, thick=4.0)
    colored(f, CREAM)
    f.C[f.P[:, 1] > EAVE + 6, :3] = np.float32(RAW)
    hall = f.P[f.I].mean(1)[:, 1] < EAVE + 1.5
    add(f.select(hall), "plaster"); add(f.select(~hall), "brick")
    add_sheet((None or mf.Mesh(), b, r), (None, "brick", "plaster"), (None, SOOT, SOOT))
    # a solid core: the wall is two skins four meters apart, and a bot that touched it was given a route from inside
    x_, y_ = np.arange(-35.5, 36.0, 1.0), np.arange(TRAP_Y + 0.5, TTOP + 0.4, 1.0); X, Y = np.meshgrid(x_, y_, indexing="ij"); full = np.ones(X.shape, bool)
    for dx in (-0.8, 0.0, 0.8):
        for dy in (-0.8, 0.0, 0.8):
            full &= (arch(X + dx, Y + dy) > 0.1) & holes(X + dx, Y + dy)
    n = 0
    while full.any():                                                        # widest strip first, then as tall as it goes
        best = (0,)
        for j in range(full.shape[1]):
            i = 0
            while i < full.shape[0]:
                k = i
                while k < full.shape[0] and full[k, j]:
                    k += 1
                if k > i:
                    m = j
                    while m < full.shape[1] and full[i:k, m].all():
                        m += 1
                    best = max(best, ((k - i) * (m - j), i, k, j, m))
                i = k + 1
        _, i, k, j, m = best; full[i:k, j:m] = False; n += 1
        if (k - i) * (m - j) >= 3:
            s.box_collider(((x_[i] + x_[k - 1]) / 2, (y_[j] + y_[m - 1]) / 2, HZ1 + 2.0), (k - i, m - j, 1.0), name="stone_core")
    print("  wall core: %d boxes" % n)


BREACH_W, BREACH_E = (38.0, 52.0, 8.6, 8.6), (31.0, 47.0, 8.2, 8.0)       # (z, y, half z, half y)


def build_tower():
    for sx, br, seed in ((-1, BREACH_W, 41), (1, BREACH_E, 43)):
        fld = ragged(br[0], br[1], br[2], br[3], seed, 0.16, 5.0)
        rects = [(20, 31, STAGE_Y, 12.0)] + ([(40, 50, TRAP_Y - 1, 0.0)] if sx > 0 else [])
        f, b, r = sheet(cuts(TZ0, TZ1, 2.7, [20, 31, 40, 50]), cuts(TRAP_Y, TTOP + 0.8, 3.0, [0, STAGE_Y - 0.5, STAGE_Y, 12.0, STRIP_ROOF]),
                        plane_map((sx * TX, 0, 0), (0, 0, 1), (0, 1, 0), (-sx, 0, 0)), field=fld, mask=rect_mask(*rects), thick=1.0)
        add_sheet((f, b, r), ("brick", "brick", "brick"), (RAW, RAW, SOOT))
    f, b, r = sheet(cuts(-26, 26, 2.7, [-8, 8]), cuts(TRAP_Y, TTOP + 0.8, 3.0, [STAGE_Y, 15.0]),
                    plane_map((0, 0, TZ1), (1, 0, 0), (0, 1, 0), (0, 0, -1)), mask=rect_mask((-8, 8, STAGE_Y, 15.0)), thick=1.0)
    add_sheet((f, b, r), ("brick", "brick", "brick"), (RAW, RAW, SOOT))
    # stage deck with the lift opening; its underside is the trap room's ceiling
    f, b, r = sheet(cuts(-TX, TX, 2.8, [LIFT[0], LIFT[1]]), cuts(TZ0 - 4.0, TZ1, 2.8, [LIFT[2], LIFT[3]]), plane_map((0, STAGE_Y, 0), (1, 0, 0), (0, 0, 1), (0, 1, 0)),
                    mask=lambda x, z: rect_mask(LIFT)(x, z) & ~((z < TZ0) & (np.abs(x) > ARCH[0] + 1.0)), thick=0.5)
    add_sheet((f, b, r), ("boards", "wood", "wood"), (RAW, SOOT, CHAR))
    f, _, _ = sheet(cuts(-TX, TX, 3.2), cuts(PIT[2], TZ1, 3.2, [HZ1, TZ0]), plane_map((0, TRAP_Y, 0), (1, 0, 0), (0, 0, 1), (0, 1, 0)),
                    mask=lambda x, z: ~((z < TZ0) & (np.abs(x) > 15.6)))
    add(colored(f, (0.7, 0.68, 0.7)), "concrete")
    # the grid under the roof, and the roof itself
    f, b, r = sheet(cuts(-TX, TX, 2.8), cuts(TZ0, TZ1, 2.8), plane_map((0, GRID_Y, 0), (1, 0, 0), (0, 0, 1), (0, 1, 0)),
                    field=ragged(TC[0], TC[1], 14.5, 13.0, 51, 0.13, 6.0), thick=0.3)
    add_sheet((f, b, r), ("boards", "wood", "wood"), (RAW, CHAR, CHAR))
    f, b, r = sheet(cuts(-26.6, 26.6, 2.8), cuts(11.4, 57.6, 2.8), plane_map((0, TTOP + 0.6, 0), (1, 0, 0), (0, 0, 1), (0, 1, 0)),
                    field=ragged(-1.0, 35.0, 13.0, 12.0, 53, 0.15, 6.0), thick=0.6)
    add_sheet((f, b, r), ("slate", "wood", "wood"), ((0.8, 0.82, 0.9), CHAR, CHAR))


# =============================================================================================== side strips, foyer, street
def build_strips():
    for sx in (-1, 1):
        inner = lambda z: np.where(z < HZ0 - 2, 30.0, np.where(z < 14.0, 36.0, 26.0))                       # noqa: E731
        hole = [(29.0, 45.0, 40.0, 50.0)] if sx > 0 else []
        X = lambda u: sx * u                                                                                 # noqa: E731
        # floor and roof share a plan: x 26..55 behind the hall wall, 36..55 beside it, 30..55 beside the foyer
        plan = lambda u, v: u > inner(v)                                                                     # noqa: E731
        us = cuts(26, SX, 3.2, [29, 30, 36, 45]); vs = cuts(FZ0, TZ1, 3.4, [HZ0 - 2, 14.0, 40, 50])
        f, _, _ = sheet(us, vs, lambda u, v, w: np.stack([sx * u, STAGE_Y + w, v], 1), mask=lambda u, v: plan(u, v) & rect_mask(*hole)(u, v))
        add(colored(f, (0.78, 0.74, 0.74)), "lino")
        burnt = ragged(44.0, -20.0 if sx < 0 else 2.0, 7.0, 9.0, 61 if sx < 0 else 63, 0.16, 5.0)
        f, b, r = sheet(us, vs, lambda u, v, w: np.stack([sx * u, STRIP_ROOF + w, v], 1), field=burnt, mask=plan, thick=0.6)
        add_sheet((f, b, r), ("roofing", "plaster", "wood"), ((0.8, 0.8, 0.86), SOOT, CHAR))
        win = [(-32.0, -22.0, 3.6, 11.4), (-6.0, 4.0, 3.6, 11.4)] if sx < 0 else [(-40.0, -30.0, STAGE_Y, 11.4), (20.0, 30.0, 3.6, 11.4)]
        f, b, r = sheet(cuts(FZ0, TZ1, 3.4, [w[k] for w in win for k in (0, 1)]), cuts(-0.2, STRIP_ROOF + 1.1, 3.0, [STAGE_Y, 3.6, 11.4]),
                        plane_map((sx * SX, 0, 0), (0, 0, 1), (0, 1, 0), (sx, 0, 0)), mask=rect_mask(*win), thick=0.7)
        add_sheet((f, b, r), ("brick", "plaster", "brick"), (RAW, SAGE if sx < 0 else CREAM, SOOT))
        # north end wall with a door to the yard, south end wall on the street front
        door = (38.0, 49.0, STAGE_Y, 11.5)
        f, b, r = sheet(cuts(26, SX, 3.2, door[:2]), cuts(-0.2, STRIP_ROOF + 1.1, 3.0, [STAGE_Y, 11.5]),
                        lambda u, v, w: np.stack([sx * u, v, TZ1 + w], 1), mask=rect_mask(door), thick=0.7)
        add_sheet((f, b, r), ("brick", "plaster", "brick"), (RAW, CREAM, SOOT))
        f, b, r = sheet(cuts(FX, SX, 3.2, [40, 47]), cuts(-0.2, STRIP_ROOF + 1.1, 3.0, [4.0, 10.0]),
                        lambda u, v, w: np.stack([sx * u, v, FZ0 - w], 1), mask=rect_mask((40, 47, 4.0, 10.0)), thick=0.7)
        add_sheet((f, b, r), ("brick", "plaster", "brick"), (RAW, CREAM, SOOT))
        # hall rear corner: closes the strip where it widens beside the foyer, and where it narrows behind the proscenium
        f, _, _ = sheet(cuts(30, 36, 3.0), cuts(STAGE_Y, STRIP_ROOF, 3.0), lambda u, v, w: np.stack([sx * u, v, np.full_like(u, -50.0) - w], 1))
        add(colored(f, CREAM), "plaster")
        f, _, _ = sheet(cuts(26, 36, 3.0), cuts(STAGE_Y - 0.5, STRIP_ROOF, 3.0), lambda u, v, w: np.stack([sx * u, v, np.full_like(u, 16.0) + w], 1))
        add(colored(f, RAW), "brick")
        f, _, _ = sheet(cuts(14.0, 16.0, 2.0), cuts(STAGE_Y - 0.5, STRIP_ROOF, 3.0), plane_map((sx * 36.0, 0, 0), (0, 0, 1), (0, 1, 0), (sx, 0, 0)))
        add(colored(f, RAW), "brick")
        # plinth faces under the raised floor along the yard and street are the walls above (they start at -0.2)
    # the scenery ramp from the trap room up into the workshop
    f, _, _ = sheet(cuts(25, 45, 3.0, [27.0]), cuts(40, 50, 3.3), lambda u, v, w: np.stack([u, np.where(u < 27, TRAP_Y, TRAP_Y + (u - 27) * 10.0 / 18.0) + w, v], 1))
    add(colored(f, RAW), "boards")
    for z, n in ((40.0, 1), (50.0, -1)):
        f, _, _ = sheet(cuts(25, 45, 3.3), cuts(TRAP_Y, STAGE_Y, 3.3), plane_map((0, 0, z), (1, 0, 0), (0, 1, 0), (0, 0, n)))
        add(colored(f, SOOT), "brick")
    f, _, _ = sheet(cuts(25, 29, 2.0), cuts(40, 50, 3.3), plane_map((0, 0.0, 0), (1, 0, 0), (0, 0, 1), (0, -1, 0)))
    add(colored(f, SOOT), "concrete")
    f, _, _ = sheet(cuts(40, 50, 3.3), cuts(0.0, STAGE_Y, 2.0), plane_map((29.0, 0, 0), (0, 0, 1), (0, 1, 0), (1, 0, 0)))
    add(colored(f, SOOT), "concrete")


def build_foyer():
    f, _, _ = sheet(cuts(-FX, FX, 3.0), cuts(FZ0, HZ0 - 0.6, 3.0, [-50.0]), plane_map((0, STAGE_Y, 0), (1, 0, 0), (0, 0, 1), (0, 1, 0)),
                    mask=lambda x, z: ~((z > -50.0) & (np.abs(x) > 7)))
    add(f, "marble")

    def arches(x, y):
        out = np.full(np.broadcast(x, y).shape, 9.0)
        for cx in (-16.0, 0.0, 16.0):
            ax = np.abs(x - cx)
            low = np.where(y < 7.5, 4.8 - ax, (1 - np.sqrt((ax / 4.8) ** 2 + (np.maximum(y - 7.5, 0) / 3.6) ** 2)) * 3.6)
            hi = np.minimum(4.2 - ax, np.minimum(y - 13.0, 19.4 - y))
            out = np.minimum(out, -np.maximum(np.where(y > 1.9, low, -5), hi))
        return out
    xs = cuts(-FX - 0.7, FX + 0.7, 2.6, [c + e for c in (-16, 0, 16) for e in (-4.8, -4.2, 4.2, 4.8, 0)])
    f, b, r = sheet(xs, cuts(-0.2, FROOF + 3.0, 1.9, [STAGE_Y, 7.5, 13.0, 19.4]), plane_map((0, 0, FZ0), (1, 0, 0), (0, 1, 0), (0, 0, -1)), field=arches, thick=1.4)
    add_sheet((f, b, r), ("plaster", "plaster", "plaster"), (CREAM, OXB, SOOT))
    for sx in (-1, 1):
        o = (-69.0, -58.0, STAGE_Y, 11.6)
        f, b, r = sheet(cuts(FZ0, -50, 3.0, o[:2]), cuts(STAGE_Y, FROOF + 1.0, 3.0, [11.6, STRIP_ROOF]),
                        plane_map((sx * FX, 0, 0), (0, 0, 1), (0, 1, 0), (-sx, 0, 0)), mask=rect_mask(o), thick=0.7)
        add_sheet((f, b, r), ("plaster", "brick", "plaster"), (OXB, RAW, SOOT))
    f, b, r = sheet(cuts(-FX - 0.7, FX + 0.7, 3.0), cuts(FZ0, -50.0, 2.8), plane_map((0, FROOF, 0), (1, 0, 0), (0, 0, 1), (0, 1, 0)),
                    field=ragged(13.0, -61.0, 9.0, 7.5, 71, 0.16, 5.0), thick=0.5)
    add_sheet((f, b, r), ("roofing", "plaster", "wood"), ((0.8, 0.8, 0.86), CREAM, CHAR))
    # rear wall of the foyer (inside face of the hall's south wall)
    f, _, _ = sheet(cuts(-FX, FX, 3.0, [-6.5, 6.5, -6, 6]), cuts(STAGE_Y, FROOF, 3.0, [10.4, B1, B1 + 8.5]),
                    plane_map((0, 0, -50.05), (1, 0, 0), (0, 1, 0), (0, 0, -1)), mask=rect_mask((-6.5, 6.5, 0, 10.4), (-6, 6, B1, B1 + 8.5)))
    add(colored(f, OXB), "plaster", collide=None)
    # crush bar bridge at circle level, reached by two stairs that climb outward along it
    f, b, r = sheet(cuts(-FX, FX, 3.0), cuts(-54.2, -50.0, 2.1), plane_map((0, B1, 0), (1, 0, 0), (0, 0, 1), (0, 1, 0)), thick=0.6)
    add_sheet((f, b, r), ("carpet", "plaster", "gilt"), ((0.8, 0.7, 0.66), CREAM, (0.8, 0.7, 0.6)))
    f, _, _ = sheet(cuts(-6.8, 6.8, 3.3), cuts(-50.0, -47.0, 1.5), plane_map((0, B1, 0), (1, 0, 0), (0, 0, 1), (0, 1, 0)))
    add(colored(f, (0.72, 0.62, 0.6)), "carpet")
    for sx in (-1, 1):
        st = mf.stairs(4.2, B1 - STAGE_Y, 16.0).rotate(y=90.0 * sx).move(sx * 16.0, STAGE_Y, -56.5)
        ramp = mf.wedge(4.2, B1 - STAGE_Y + 0.05, 16.0).rotate(y=90.0 * sx).move(sx * 16.0, STAGE_Y - 0.02, -56.5)
        add(colored(st, (0.86, 0.72, 0.66)), "plaster", collider=ramp)
        f, b, r = sheet(cuts(24, FX, 3.0), cuts(-58.6, -54.2, 2.2), lambda u, v, w: np.stack([sx * u, B1 + w, v], 1), thick=0.6)
        add_sheet((f, b, r), ("carpet", "plaster", "gilt"), ((0.8, 0.7, 0.66), CREAM, (0.8, 0.7, 0.6)))


NEIGHBORS = []


def grid_box(x, z, w, d, h, src):
    """Side walls of a block, cut into 6 m cells so stains and lamp light have vertices to live on."""
    out = []; r0 = float(src.UV[0, 0]) % 16.0; hgt = h + 2.0
    for (o, u, n, L) in (((x - w / 2, 0, z - d / 2), (1, 0, 0), (0, 0, -1), w), ((x + w / 2, 0, z + d / 2), (-1, 0, 0), (0, 0, 1), w), ((x - w / 2, 0, z + d / 2), (0, 0, -1), (-1, 0, 0), d), ((x + w / 2, 0, z - d / 2), (0, 0, 1), (1, 0, 0), d)):
        c = np.asarray(o, float) + np.asarray(u, float) * L / 2 + np.asarray(n, float); inner = abs(c[0]) < BX + 0.5 and abs(c[2]) < BZ + 0.5
        f, _, _ = sheet(cuts(0, L, 5.0 if inner else 40.0), cuts(-2.0 if inner else -14.0, h, 5.0 if inner else 40.0), plane_map(o, u, (0, 1, 0), n)); f.UV[:, 0] += r0 + 3.2 * len(out); f.UV[:, 1] += 0.4; out.append(f)
    return mf.concat(out)


def build_street():
    keep = lambda x, z: ~((np.abs(x) < SX) & (z > FZ0) & (z < TZ1))                                          # noqa: E731
    f, _, _ = sheet(cuts(-BX - 1, BX + 1, 5.0, [-SX, SX]), cuts(-BZ - 1, BZ + 1, 5.0, [FZ0, TZ1]),
                    plane_map((0, 0, 0), (1, 0, 0), (0, 0, 1), (0, 1, 0)), mask=keep)
    add(colored(f, (0.85, 0.85, 0.9)), "asphalt")
    st = mf.stairs(48.0, STAGE_Y, 5.0, steps=9).move(0, 0, FZ0 - 2.45)
    add(colored(st, (0.7, 0.68, 0.7)), "concrete", collider=mf.wedge(48.0, STAGE_Y + 0.02, 5.0).move(0, -0.01, FZ0 - 2.45))
    rp = mf.wedge(16.5, STAGE_Y + 0.02, 8.0).rotate(y=180).move(0, -0.02, TZ1 + 5.0)
    add(colored(rp, (0.7, 0.68, 0.7)), "concrete")
    for sx in (-1, 1):
        rp = mf.wedge(11.0, STAGE_Y + 0.02, 8.0).rotate(y=180).move(sx * 43.5, -0.02, TZ1 + 4.7)
        add(colored(rp, (0.7, 0.68, 0.7)), "concrete")
    # neighbor blocks: they close the street; their roofs can be landed on
    r = np.random.default_rng(77)
    rows = []
    D = 17.0
    for sx in (-1, 1):
        z = -BZ - D
        while z < BZ + D - 1:
            w = float(r.uniform(22, 40)); w = min(w, BZ + D - z)
            if BZ + D - (z + w) < 12:
                w = BZ + D - z
            rows.append((sx * (BX + D / 2), z + w / 2, D, w, float(r.uniform(15, 31)))); z += w
    for sz in (-1, 1):
        x = -BX
        while x < BX - 1:
            w = float(r.uniform(22, 38)); w = min(w, BX - x)
            if BX - (x + w) < 12:
                w = BX - x
            rows.append((x + w / 2, sz * (BZ + D / 2), w, D, float(r.uniform(11, 19) if sz < 0 else r.uniform(14, 24)) if not (sz > 0 and x < 9 and x + w > -9) else 5.0)); x += w
    NEIGHBORS.extend(rows)
    walls, tops = [], []
    for k, (x, z, w, d, h) in enumerate(rows):
        b = mf.box(w, h + 14.0, d).move(x, -14.0, z)
        b.box_uv(); b.UV[:, 0] += 3.2 * float(r.integers(0, 5)); b.UV[:, 1] += 4.0 * float(r.integers(0, 4)) + 0.4
        fn = b.face_normals()[:, 1] if hasattr(b, "face_normals") else None
        up = b.N[b.I[:, 0], 1] > 0.5
        t = float(r.uniform(0.80, 1.25)); hue = np.array([[1.0, 0.95, 0.95], [1.12, 0.98, 0.84], [0.84, 0.94, 1.04], [1.08, 0.86, 0.82]][k % 4])
        walls.append(colored(grid_box(x, z, w, d, h, b), hue * t)); tops.append(colored(b.select(up), np.array([0.8, 0.82, 0.9]) * t))
        s.box_collider((x, (h - 14.0) / 2, z), (w, h + 14.0, d), name="stone_block_%d" % k)
    add(mf.concat(walls), "facade", collide=None)
    add(mf.concat(tops), "roofing", collide=None)


# =============================================================================================== flight lines
def spline(pts, closed=False, ds=1.0):
    p = mf.catmull_rom([tuple(q) for q in pts], 14, closed=closed)
    if closed and np.linalg.norm(p[0] - p[-1]) > 1e-6:
        p = np.concatenate([p, p[:1]])
    seg = np.linalg.norm(np.diff(p, axis=0), axis=1); a = np.concatenate([[0], np.cumsum(seg)])
    n = max(4, int(a[-1] / ds)); t = np.linspace(0, a[-1], n + 1)
    return np.stack([np.interp(t, a, p[:, k]) for k in range(3)], 1)


def helix(turns, y0, y1, r, a0, n=16):
    out = []
    for k in range(int(turns * n) + 1):
        f = k / (turns * n); a = math.radians(a0) + 2 * math.pi * turns * f
        out.append((TC[0] + r * math.sin(a), y0 + (y1 - y0) * f, TC[1] - 0.7 + r * math.cos(a)))
    return out


def flight_lines():
    q = lambda *a: a                                                                                          # noqa: E731
    hx = 29.4
    arc = [(hx * math.cos(t), B1 + 5.75, UC - hx * math.sin(t)) for t in np.linspace(0.12, math.pi - 0.12, 13)]
    return {
        "RIGGER": (spline(helix(3.3, 9.0, 54.0, 13.4, 200.0)), False, "acid"),
        "HORSESHOE": (spline([(20.6, 17.0, -9.0), (24.4, 17.6, -19.5)] + arc[2:] + [(-hx, 17.75, -8.0), (-24.6, 17.75, 2.0), (-13.0, 17.6, 6.4), (0, 17.0, 7.0), (12.0, 17.0, 4.4), (19.0, 17.0, -1.6)], True), True, "amber"),
        "TRAPDOOR": (spline([(0, 22, -32), (0, 14.5, -15), (0, 10.2, -9), (0, 5.4, -2.6), (0, 0.7, 4.0), (0, -2.7, 10.5), (0, -3.4, 18.0), (0, -3.0, 26.0), (0, -0.2, 32.4), (0, 7.0, 35.0), (0, 18, 35.3), (0, 40, 35.3), (0, 60, 35.3)]), False, "red"),
        "SKYLIGHT": (spline([(-4, 20, -20), (-9, 34, -19), (-16, 45, -14), (-28, 53, 0), (-40, 55.5, 14), (-43, 55, 26), (-37.5, 53, 35.5), (-26, 52, 38.4), (-10, 50, 37), (8, 48, 33.5), (25, 47, 31.0), (37, 48.5, 25), (41, 52, 12), (35, 56, -3), (22, 55.5, -11.5), (8, 49, -16), (0, 38, -18), (-3, 26, -19)], True), True, "ember"),
        "GREEN ROOM": (spline([(-41.6, 7.2, -40), (-41.6, 7.2, -15), (-41.6, 7.2, 8), (-38.2, 7.2, 20.4), (-29.0, 7.2, 25.4), (-12, 8.6, 25.4), (12, 8.6, 25.4), (29.0, 7.2, 25.4), (38.6, 7.2, 20.4), (42.6, 7.2, 8), (43.0, 7.2, -15), (42.4, 7.2, -42), (38.6, 7.0, -57), (28, 6.9, -63.5), (0, 7.4, -64.2), (-28, 6.9, -63.5), (-38.2, 7.0, -56)], True), True, "magenta"),
        "FRONT TO BACK": (spline([(0, 9, -92), (0, 6.8, -75), (0, 6.3, -58), (0, 6.3, -49), (0, 6.9, -40), (0, 9.0, -30), (0, 13.0, -15), (0, 12.4, 0), (0, 10.5, 14), (0, 9.4, 34), (0, 8.4, 50), (0, 8.4, 57), (0, 9, 74)]), False, "bone"),
        "ALLEY LAP": (spline([(62.6, 6.4, -60), (62.6, 6, 0), (62.8, 7, 60), (57.5, 8, 78), (42, 8, 84.0), (0, 9, 84.5), (-42, 8, 84.0), (-57.5, 8, 78), (-62.8, 7, 60), (-62.6, 6, 0), (-62.6, 6.4, -60), (-58.8, 7.6, -77.5), (-44, 7.8, -85), (0, 8, -86.2), (44, 7.8, -85), (58.8, 7.6, -77.5)], True), True, "moon"),
    }


def check_lines(bvh, need=4.0, quiet=False):
    """Every line keeps a clear tube of `need` metres, is not cut, and turns no tighter than a pilot can at the listed speed."""
    rep, ok = [], True
    for name, (p, closed, col) in flight_lines().items():
        t = np.gradient(p, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True)
        rmin = np.full(len(p), 99.0)
        for k in range(16):
            a = 2 * math.pi * k / 16
            side = np.cross([0, 1.0, 0], t); bad = np.linalg.norm(side, axis=1) < 0.2; side[bad] = [1, 0, 0]
            side -= (side * t).sum(1, keepdims=True) * t; side /= np.linalg.norm(side, axis=1, keepdims=True)
            up = np.cross(t, side)
            d = side * math.cos(a) + up * math.sin(a)
            tt, tri, _, _ = bvh.intersect(p, d, 40.0)
            rmin = np.minimum(rmin, np.where(tri >= 0, tt, 40.0))
        seg = np.diff(p, axis=0); Ls = np.linalg.norm(seg, axis=1)
        cut = bvh.occluded(p[:-1], seg / Ls[:, None], Ls)
        tot = float(Ls.sum())
        w = 5
        h = np.stack([p[:, 0], p[:, 2]], 1)
        a_, b_, c_ = h[:-2 * w], h[w:-w], h[2 * w:]
        A2 = np.abs((b_[:, 0] - a_[:, 0]) * (c_[:, 1] - a_[:, 1]) - (b_[:, 1] - a_[:, 1]) * (c_[:, 0] - a_[:, 0]))
        l1, l2, l3 = (np.linalg.norm(x, axis=1) for x in (b_ - a_, c_ - b_, c_ - a_))
        R = np.where(A2 > 1e-6, l1 * l2 * l3 / np.maximum(2 * A2, 1e-9), 1e4)
        R = np.where(l3 > 0.6 * 2 * w, R, 1e4)                          # near-vertical parts have no heading to turn
        i = int(np.argmin(rmin)); j = int(np.argmin(R)) + w
        good = rmin.min() >= need and not cut.any()
        ok &= good
        rep.append("%-14s %4.0f m %s  tightest tube %.1f m at (%.0f, %.0f, %.0f)%s  tightest turn r=%.0f m at (%.0f, %.0f, %.0f) = %.0f m/s by gaze  %s" % (
            name, tot, "loop" if closed else "run ", rmin[i], *p[i], "  CUT at (%.0f, %.0f, %.0f)" % tuple(p[int(np.argmax(cut))]) if cut.any() else "", R.min(), *p[j], min(58, 1.65 * R.min()), "ok" if good else "FAIL"))
    if not quiet:
        print("\n".join(rep))
    return ok, rep


# =============================================================================================== dressing
LAMPS = []                                        # (pos, rgb, power, reach, dir or None, half angle)
BIN = {}                                          # (material, collide) -> meshes
BEAMS = []
KEEP = []                                         # (x, y, z, r): spots kept free of loose props
AMBER, HOT, ACID, MAGENTA, RED, EMBER, MOONW, TEAL = ("#ffb84a", "#ffe2a8", "#a6ff2e", "#ff2e97", "#ff2a22", "#ff6a1c", "#b9cdff", "#1fc4b2")
DEADBULB = (0.20, 0.17, 0.13)
BLACK = (0.13, 0.125, 0.14)
STEEL, RUSTY, GOLD = (0.40, 0.40, 0.44), (0.46, 0.30, 0.22), (1.0, 0.92, 0.78)
R0 = np.random.default_rng(20261222)


def B(mat, mesh, tint=None, collide=None):
    if mesh is None or mesh.nt == 0:
        return
    if tint is not None:
        colored(mesh, tint)
    if mat in ("iron", "wood", "gilt") and mesh.nt == 12 and mesh.nv == 24 and mesh.tags and len(mesh.tags.get("obbs") or ()) == 1:
        mesh = slim(mesh)
    BIN.setdefault((mat, collide), []).append(mesh)


def slim(m, widest=0.46):
    """Bars and slats up to a hand's width share their eight corners (24 vertices become 8); nobody can see the softened edge."""
    c, R, h = m.tags["obbs"][0]; h = np.asarray(h, float); o = np.argsort(-h)
    if 2 * h[o[1]] > widest:
        return m
    L = (m.P.astype(float) - c) @ R; k = np.round(L / np.maximum(h, 1e-6)).astype(int); _, idx, inv = np.unique(k, axis=0, return_index=True, return_inverse=True)
    if len(idx) != 8:
        return m
    N_ = np.sign(k[idx]).astype(float); N_[:, o[0]] *= 0.25; N_ = N_ @ np.asarray(R).T; N_ /= np.linalg.norm(N_, axis=1, keepdims=True); l = L[idx]
    r = mf.Mesh(m.P[idx], inv.reshape(-1)[m.I], N_, np.stack([l[:, o[0]] + h[o[0]], l[:, o[1]] + l[:, o[2]]], 1)); r.C[:] = m.C[idx]; r.tags = m.tags
    return r


def flush():
    for (mat, col), ms in BIN.items():
        if col == "bbox":                                                  # one box each, never one box round them all
            for m in ms:
                s._mesh_box(m, MAT[mat], 1, MAT[mat].name, fit=True)
            col = None
        add(mf.concat(ms), mat, collide=col, two_sided=mat in ("velvet", "backdrop"), hung=True)
    BIN.clear()


def lamp(pos, color, power, reach=16.0, aim=None, half=30.0):
    LAMPS.append((np.asarray(pos, float), rgb(color), float(power), float(reach), None if aim is None else unit(np.asarray(aim, float) - np.asarray(pos, float)), float(half)))


def glow(mesh, color, energy=1.0):
    B("glow", mesh, rgb(color) * energy)


def cinder(w):
    """A glowing splinter: a three-sided stick along x."""
    return rod((-w / 2, 0.06, 0), (w / 2, 0.06, 0), 0.11)


def octa(p, r, ry=None):
    ry = r if ry is None else ry
    V_ = np.array([[r, 0, 0], [0, 0, r], [-r, 0, 0], [0, 0, -r], [0, ry, 0], [0, -ry, 0]], float) + np.asarray(p, float)
    I_ = [[0, 4, 1], [1, 4, 2], [2, 4, 3], [3, 4, 0], [1, 5, 0], [2, 5, 1], [3, 5, 2], [0, 5, 3]]
    m = mf.Mesh(V_, np.array(I_), None, V_[:, :2])
    if (np.cross(V_[I_[0][1]] - V_[I_[0][0]], V_[I_[0][2]] - V_[I_[0][0]]) @ (V_[I_[0][0]] - np.asarray(p, float))) < 0:
        m.flip()
    return m


def bulb(p, lit=True, color=AMBER, r=0.16, energy=1.0):
    B("glow", mf.icosphere(r, 0).move(*p) if r >= 0.215 else octa(p, r), rgb(HOT if color == AMBER else color) * energy if lit else DEADBULB)


def rod(p0, p1, r):
    """Three-sided open bar for ropes, rails and wires: 6 triangles instead of a box's 12."""
    p0, p1 = np.asarray(p0, float), np.asarray(p1, float); d = unit(p1 - p0); a = unit(np.cross(d, [0.2, 0.31, 0.93] if abs(d[2]) < 0.8 else [0.1, 1.0, 0.2])); b = np.cross(d, a)
    N_ = np.array([a * math.cos(t) + b * math.sin(t) for t in (0, 2.0944, 4.18879)]); P_ = np.concatenate([p0 + N_ * r, p1 + N_ * r]); L = float(np.linalg.norm(p1 - p0))
    m = mf.Mesh(P_, np.array([[0, 1, 4], [0, 4, 3], [1, 2, 5], [1, 5, 4], [2, 0, 3], [2, 3, 5]]), np.concatenate([N_, N_]), np.array([[0, 0], [0.2, 0], [0.4, 0], [0, L], [0.2, L], [0.4, L]]))
    f = np.cross(P_[1] - P_[0], P_[4] - P_[0])
    if f @ (N_[0] + N_[1]) < 0:
        m.I = m.I[:, ::-1].copy()
    return m


def beam(p0, p1, w=0.2, h=None):
    if max(w, h or w) <= 0.135:
        return rod(p0, p1, max(w, h or w) * 0.62)
    return mf.beam(tuple(p0), tuple(p1), w, h)


def frame(center, forward, up=(0, 1, 0)):
    """4x4 with +z along `forward`."""
    M = np.eye(4); M[:3, :3] = look_rotation(forward, up); M[:3, 3] = center
    return M


def ring_xy(mesh):
    """Bring a torus / ring lying in xz into the xy plane (axis = z)."""
    return mesh.rotate(x=90)


def chain(p0, p1, sag=0.0, size=0.30, step=0.62, tint=RUSTY):
    n = max(2, int(np.linalg.norm(np.subtract(p1, p0)) / step)); t = np.linspace(0, 1, n + 1)
    p = np.asarray(p0, float) * (1 - t)[:, None] + np.asarray(p1, float) * t[:, None]; p[:, 1] -= sag * 4 * t * (1 - t)
    for k in range(n):
        a, b = p[k], p[k + 1]; m = beam(a - (b - a) * 0.12, b + (b - a) * 0.12, size if k % 2 else size * 0.32, size * 0.32 if k % 2 else size)
        B("iron", m, tint)


def cable(p0, p1, sag=0.0, r=0.05, n=8, tint=BLACK):
    t = np.linspace(0, 1, n + 1); p = np.asarray(p0, float) * (1 - t)[:, None] + np.asarray(p1, float) * t[:, None]; p[:, 1] -= sag * 4 * t * (1 - t)
    B("iron", mf.tube([tuple(q) for q in p], r, 3, caps=False), tint)


def light_beam(p0, p1, r0, r1, color, a0=0.20, a1=0.0, n=3):
    """Lit dust: three crossed sheets, clear at their edges and at the far end, so a beam has no hard outline."""
    p0, p1 = np.asarray(p0, float), np.asarray(p1, float); d = unit(p1 - p0); s1 = unit(np.cross(d, [0.31, 0.2, 0.93])); s2 = np.cross(d, s1)
    for q in range(n):
        ax = s1 * math.cos(math.pi * q / n) + s2 * math.sin(math.pi * q / n); P_, C_ = [], []
        for t, k in ((0, 1.0), (0.12, 0.82), (0.4, 0.42), (0.75, 0.16), (1.0, 0.0)):
            for e, f in ((-1, 0), (-0.5, 0.62), (0, 1.0), (0.5, 0.62), (1, 0)):
                P_.append(p0 + (p1 - p0) * t + ax * e * (r0 + (r1 - r0) * t)); C_.append((*rgb(color), (a1 + (a0 - a1) * k) * f * (1 if k else 0)))
        I_ = [x for i in range(4) for j in range(4) for b in [i * 5 + j] for x in ((b, b + 1, b + 6), (b, b + 6, b + 5))]
        m = mf.Mesh(np.array(P_), np.array(I_), None, np.zeros((len(P_), 2))); m.C[:] = np.float32(np.array(C_)); BEAMS.append(m)


def spot(pos, aim, color, power, reach=42.0, half=14.0, beam_a=0.24, length=None, body=True):
    """Stage lantern: black can, glowing lens, lamp in the bake and a cone of lit smoke."""
    pos, aim = np.asarray(pos, float), np.asarray(aim, float); d = unit(aim - pos)
    if body:
        M = frame(pos, d); B("iron", mf.cylinder(0.34, 0.85, 8, True, 0.24).rotate(x=-90).move(0, 0, 0.35).transform(M), BLACK)
        glow(mf.disc(0.29, 8).rotate(x=90).move(0, 0, 0.40).transform(M), color, 1.0)
        B("iron", beam(pos + [0, 0.05, 0], pos + [0, 0.75, 0], 0.08), BLACK)
    lamp(pos + d * 0.6, color, power, reach, aim, half)
    if beam_a > 0:
        L = float(np.linalg.norm(aim - pos)) if length is None else length
        light_beam(pos + d * 0.4, pos + d * L, 0.28, L * math.tan(math.radians(half * 0.72)), color, beam_a, 0.012)


def decal(center, normal, size, cell, up=(0, 1, 0), spin=0.0, tint=1.0, off=0.04, aspect=1.0):
    n = unit(normal); u_ = np.asarray(up, float); u_ = unit(u_ - n * float(u_ @ n)); r_ = np.cross(u_, n)
    if spin:
        a = math.radians(spin); r_, u_ = r_ * math.cos(a) + u_ * math.sin(a), u_ * math.cos(a) - r_ * math.sin(a)
    c = np.asarray(center, float) + n * off; h = size / 2.0; w = h * aspect
    row, col = divmod(DECAL[cell] if isinstance(cell, str) else int(cell) % 16, 4); e = 0.004
    u0, u1, v0, v1 = col / 4 + e, (col + 1) / 4 - e, 1 - (row + 1) / 4 + e, 1 - row / 4 - e
    m = mf.Mesh(np.array([c - r_ * w - u_ * h, c + r_ * w - u_ * h, c + r_ * w + u_ * h, c - r_ * w + u_ * h]), np.array([[0, 1, 2], [0, 2, 3]]), None, np.array([[u0, v0], [u1, v0], [u1, v1], [u0, v1]]))
    if (m.N @ n).mean() < 0:
        m.flip()
    B("decal", m, np.ones(3) * tint)


PW, _ = u_path(HX)


def on_u(u, r, y):
    x, z, nx, nzz = PW(np.asarray(u, float)); k = HX - r
    return np.stack([x - nx * k, np.broadcast_to(y, np.shape(x)) * 1.0, z - nzz * k], -1), np.stack([-nx, 0 * nx, -nzz], -1)


# =============================================================================================== the chandelier (landmark)
def build_chandelier():
    C = CH_C; tilt, yaw = 17.0, 10.0
    M = np.eye(4); M[:3, :3] = (rot_y(yaw) @ rot_x(tilt))[:3, :3]; M[:3, 3] = C
    R = CH_R; r = np.random.default_rng(3)
    prof = [(-0.75, -0.42), (0.75, -0.42), (0.95, 0.0), (0.75, 0.42), (-0.75, 0.42), (-0.95, 0.0)]
    th = np.linspace(0, 2 * math.pi, 57)
    path = [(R * math.sin(a), R * math.cos(a), 0.0) for a in th]
    hoop = mf.sweep(prof, path, True, False, up=(0, 0, 1), smooth=False)
    B("gilt", hoop.transform(M), GOLD, "mesh")
    for (rr, zz, w) in ((R - 1.15, 0.85, 0.16), (R - 1.15, -0.85, 0.16), (R + 1.0, 0.0, 0.20)):
        B("gilt", ring_xy(mf.torus(rr, w, 48, 4)).move(0, 0, zz).transform(M), GOLD)
    P = lambda x, y, z: (M @ np.array([x, y, z, 1.0]))[:3]                                                  # noqa: E731
    down = np.array([0, -1.0, 0])
    for k in range(40):
        a = 2 * math.pi * k / 40; ca, sa = math.cos(a), math.sin(a)
        bent = float(r.normal(0, 0.12)); low = ca < -0.80                                          # the bottom arms are crushed under it
        L = 0.7 if low else 2.0
        p = [P(R * sa, R * ca, 0.3), P((R + 0.8 * L) * sa, (R + 0.8 * L) * ca, 0.75 + bent), P((R + 1.2 * L) * sa, (R + 1.2 * L) * ca, 1.5 + bent)]
        B("gilt", mf.tube([tuple(q) for q in p], 0.10, 4, caps=False), GOLD)
        q = p[-1]; lit = (k * 7) % 5 != 0 and not low
        B("gilt", mf.cylinder(0.26, 0.16, 6).move(q[0], q[1] - 0.05, q[2]), GOLD)
        bulb((q[0], q[1] + 0.40, q[2]), lit, r=0.24)
        if k % 2 == 0:                                                                             # studs of light round the inside
            bulb(P((R - 1.35) * sa, (R - 1.35) * ca, 0.0), k % 6 != 0, r=0.17)
        if lit and k % 4 == 0:
            lamp(P((R + 1.0) * sa, (R + 1.0) * ca, 0.8), AMBER, 26.0, 20.0)
        elif k % 4 == 2:
            lamp(P((R - 2.0) * sa, (R - 2.0) * ca, -1.2), AMBER, 9.0, 14.0)
        if ca > -0.2:                                                                              # crystal strands hang by gravity
            for zz in (-0.6, 0.6):
                s0 = P((R - 0.8) * sa, (R - 0.8) * ca, zz); n = 2 + int(r.integers(0, 4)) + (2 if abs(sa) > 0.8 else 0)
                for q_ in range(n):
                    v = 0.34 + 0.40 * float(r.random())
                    B("glow", octa(s0 + down * (0.35 + 0.52 * q_), 0.12, 0.22), np.array([0.62, 0.74, 0.95]) * v)
    for k in range(12):                                                                            # stiffeners across the band
        a = 2 * math.pi * (k + 0.5) / 12
        B("gilt", beam(P((R - 1.2) * math.sin(a), (R - 1.2) * math.cos(a), -0.85), P((R - 1.2) * math.sin(a), (R - 1.2) * math.cos(a), 0.85), 0.14), GOLD)
    top = P(0, R + 0.9, 0)
    chain(top, (6.0, 36.8, -4.6), 0.5, 0.42, 0.8)                                                  # the last chain holds
    chain(P(-9.2, 9.8, 0), (-15.5, 23.0, -26.0), -0.3, 0.36, 0.8); chain((-15.5, 23.0, -26.0), (-19.0, 13.6, -27.5), 0.4, 0.36, 0.8)
    chain(P(9.6, 9.6, 0), (12.8, 10.0, -15.2), 0.0, 0.36, 0.8)
    for k in range(22):                                                                            # splintered floor and plaster round the foot
        a, d = r.uniform(0, 2 * math.pi), r.uniform(1.0, 6.5); x, z = d * math.cos(a) * 1.5, CH_C[2] + 3.6 + d * math.sin(a) * 0.55
        y = float(hall_floor_y(np.array(z))); h = float(r.uniform(0.25, 0.9))
        B("plaster" if k % 3 else "wood", mf.box(float(r.uniform(0.5, 1.8)), h, float(r.uniform(0.4, 1.3))).rotate(x=float(r.uniform(-25, 25)), y=float(r.uniform(0, 180)), z=float(r.uniform(-20, 20))).move(x, y - 0.12, z), CREAM if k % 3 else CHAR, "box")


# =============================================================================================== proscenium, organ, curtain
def build_proscenium_art():
    hw, sp, rise = ARCH
    path = [(-hw - 0.2, y, HZ1) for y in np.linspace(0.6, sp, 8)]
    path += [(-(hw + 0.2) * math.cos(a), sp + (rise + 0.2) * math.sin(a), HZ1) for a in np.linspace(0, math.pi, 25)[1:-1]]
    path += [(hw + 0.2, y, HZ1) for y in np.linspace(sp, 0.6, 8)]
    prof = [(-2.1, 0.1), (-2.1, -0.45), (-1.6, -0.75), (-1.1, -0.5), (-0.4, -0.95), (0.2, -0.6), (0.25, 0.4)]
    m = mf.sweep(prof, path, False, False, up=(0, 0, 1), smooth=False)
    c = np.array([0, 10.0, HZ1])
    out_ = m.P - c                                                         # the frame must lie outside the opening and stand proud of the wall
    if (np.abs(m.P[:, 0]).max() < hw + 1.5):
        m = mf.sweep([(-a, b) for a, b in prof], path, False, False, up=(0, 0, 1), smooth=False)
    if m.P[:, 2].min() > HZ1 - 0.3:
        m.P[:, 2] = 2 * HZ1 - m.P[:, 2]; m.flip(); m.recompute_normals(False)
    fn = np.cross(m.P[m.I[:, 1]] - m.P[m.I[:, 0]], m.P[m.I[:, 2]] - m.P[m.I[:, 0]])
    if fn[:, 2].sum() > 0:
        m.flip()
    m.recompute_normals(False)
    B("gilt", m, GOLD)
    for k, q in enumerate(path[1:-1]):                                     # a string of bulbs just inside the frame
        a = np.array([q[0] * 0.985, q[1] - 0.15, HZ1 - 0.75]); lit = k % 4 != 1
        bulb(a, lit, r=0.17)
        if lit and k % 5 == 0:
            lamp(a + [0, 0, -0.9], AMBER, 7.0, 11.0)
    # sunburst with a painted mask on the crown
    cy = sp + rise + 3.4
    for k in range(17):
        a = math.radians(-10 + 200 * k / 16); L = 4.6 if k % 2 else 3.5
        M = translate(0, cy, HZ1 - 0.45) @ rot_z(math.degrees(a) - 90)
        B("gilt", mf.extrude_xy([(-0.42, 1.8), (0.42, 1.8), (0.06, L), (-0.06, L)], 0.35).transform(M), GOLD)
    B("gilt", ring_xy(mf.torus(2.15, 0.30, 24, 6)).move(0, cy, HZ1 - 0.75), GOLD)
    B("gilt", mf.lathe([(2.0, 0.0), (1.8, 0.35), (1.1, 0.62), (0.0, 0.72)], 20).rotate(x=-90).move(0, cy, HZ1 - 0.6), (0.95, 0.86, 0.80))
    for sx in (-1, 1):
        B("iron", mf.extrude_xy([(-0.55, 0.0), (0.0, 0.26), (0.55, 0.0), (0.0, -0.18)], 0.2).rotate(z=12 * sx).move(sx * 0.78, cy + 0.42, HZ1 - 1.30), BLACK)
    B("iron", mf.extrude_xy([(-0.7, 0.0), (0.7, 0.0), (0.42, -0.62), (-0.42, -0.62)], 0.2).move(0, cy - 0.45, HZ1 - 1.25), BLACK)
    # organ: tin pipes in waves on a carved case, west rank whole, east rank knocked about by the ring's fall
    r = np.random.default_rng(12)
    for sx in (-1, 1):
        B("gilt", mf.box(13.6, 1.5, 2.6).move(sx * 26.6, 8.2, HZ1 - 1.35), (0.62, 0.50, 0.42), "box")
        B("wood", mf.box(13.2, 1.3, 2.2).move(sx * 26.6, 7.0, HZ1 - 1.2), (0.5, 0.34, 0.30))
        n = 15
        for k in range(n):
            t = k / (n - 1); x = sx * (20.4 + 12.6 * t)
            h = 8.0 + 13.0 * (0.5 + 0.5 * math.cos(2 * math.pi * (t * 1.5 + 0.05))) + (4.0 if sx < 0 else -1.0)
            if sx > 0:
                h = min(h, 14.6)
            rad = 0.40 if k % 2 else 0.46
            pipe = mf.lathe([(0.10, 0), (rad, 1.5), (rad, h), (rad * 0.92, h), (rad * 0.86, h - 0.5)], 9)
            pipe.move(0, 9.7, 0)
            lean = 0.0
            if sx > 0 and k in (4, 5, 9):
                lean = float(r.uniform(6, 15)) * (1 if k != 5 else -1)
            pipe.rotate(z=lean, about=(0, 9.7, 0)); pipe.move(x, 0, HZ1 - (1.1 if k % 2 else 1.75))
            B("iron", pipe, (1.02, 0.96, 0.84) if k % 2 else (0.92, 0.84, 0.70))
            B("iron", mf.box(rad * 1.0, 0.5, 0.12).move(x, 9.7 + 1.75, HZ1 - (1.1 if k % 2 else 1.75) - rad), BLACK)
    for (y, h) in ((12.6, 0.5), (16.4, 0.4)):
        B("gilt", mf.box(13.4, h, 0.5).move(-26.6, y, HZ1 - 2.0), GOLD)
    # organ loft on the east side: a perch with a console
    B("boards", mf.box(14.0, 0.5, 7.6).move(26.6, 25.4, 8.2), RAW, "box")
    B("gilt", mf.box(14.0, 1.2, 0.35).move(26.6, 25.5, 4.4), (0.9, 0.8, 0.68), "box")
    B("gilt", mf.box(0.35, 1.2, 7.4).move(19.75, 25.5, 8.2), (0.9, 0.8, 0.68), "box")
    B("wood", mf.box(3.4, 2.2, 1.4).move(28.5, 25.9, 11.0), (0.62, 0.36, 0.28), "box")
    for q in range(3):
        B("iron", mf.box(2.8, 0.10, 0.45).rotate(x=8).move(28.5, 26.9 + 0.32 * q, 10.15 + 0.22 * q), (1.0, 0.95, 0.85))
    B("wood", mf.box(2.2, 0.5, 0.7).move(28.5, 25.9, 8.4), (0.5, 0.3, 0.25), "box")
    for x in (21.0, 26.0, 31.0):
        B("gilt", beam((x, 22.4, HZ1), (x, 25.5, 5.2), 0.35, 0.5), GOLD)
    # house curtain: the west half survived, scorched ragged along its foot
    def drape(x0, x1, ytop, foot, z, folds, tint, amp=0.55, seed=0):
        us = np.linspace(0, 1, folds * 6 + 1); vs = cuts(0, 1, 0.09)
        F = lambda u, v: (v * (ytop - foot(u)) + 0 * u) - 0.0                                                  # noqa: E731
        U, Vv = np.meshgrid(us, vs, indexing="ij")
        pinch = 0.75 + 0.25 * Vv
        X_ = x0 + (x1 - x0) * U; Z_ = z + amp * pinch * np.sin(U * folds * 2 * np.pi) + 0.25 * nz.fbm2(U * 4, Vv * 3, 2, seed=seed)
        Y_ = foot(U) + (ytop - foot(U)) * Vv
        P_ = np.stack([X_, Y_, Z_], -1).reshape(-1, 3); nu, nv = len(us), len(vs)
        i, j = np.meshgrid(np.arange(nu - 1), np.arange(nv - 1), indexing="ij"); a = (i * nv + j).ravel()
        I_ = np.concatenate([np.stack([a, a + nv, a + nv + 1], 1), np.stack([a, a + nv + 1, a + 1], 1)])
        m_ = mf.Mesh(P_, I_, None, np.stack([U.ravel() * 0.5, P_[:, 1]], 1)); m_.recompute_normals(True)
        burn = np.clip((P_[:, 1] - foot(U).ravel()) / 3.2, 0, 1)
        m_.C[:, :3] = np.float32(rgb(tint)[None] * (0.16 + 0.84 * burn[:, None]) * (0.55 + 0.45 * (np.sin(U * folds * 2 * np.pi).ravel() * 0.5 + 0.5))[:, None])
        return m_
    foot = lambda u: 3.6 + 9.0 * np.clip(u - 0.45, 0, 1) ** 1.3 * 1.6 + 1.6 * nz.fbm2(np.asarray(u) * 9.0, 0 * np.asarray(u) + 0.5, 3, seed=71)   # noqa: E731
    B("velvet", drape(-17.2, -7.4, 25.2, foot, 14.6, 8, "#b01840"), None, "mesh")
    foot2 = lambda u: 14.0 + 7.5 * np.abs(np.asarray(u) - 0.2) + 1.6 * nz.fbm2(np.asarray(u) * 8.0, 0 * np.asarray(u) + 4.5, 3, seed=73)          # noqa: E731
    B("velvet", drape(12.6, 17.2, 25.2, foot2, 14.6, 4, "#b01840"), None)
    foot3 = lambda u: 21.2 - 0.9 * np.abs(np.sin(np.asarray(u) * 5 * np.pi)) + 0.5 * nz.fbm2(np.asarray(u) * 14, 0 * np.asarray(u), 2, seed=75)    # noqa: E731
    B("velvet", drape(-17.0, 17.0, 25.8, foot3, 13.7, 20, "#9c1238", 0.35), None)
    B("iron", beam((-17.5, 25.3, 14.6), (17.5, 25.3, 14.6), 0.22), BLACK)
    for k in range(13):                                                    # footlights in shells along the stage edge
        x = -15.0 + 2.5 * k; lit = k not in (3, 4, 9)
        B("gilt", mf.dome(0.42, 8, 3).rotate(x=-70).move(x, STAGE_Y + 0.05, HZ1 + 0.55), GOLD)
        bulb((x, STAGE_Y + 0.35, HZ1 + 0.75), lit, r=0.17)
        if lit and k % 2 == 0:
            lamp((x, STAGE_Y + 0.9, HZ1 + 1.4), AMBER, 5.0, 11.0)


# =============================================================================================== hall furniture
def balcony_field(which):
    if which == 2:
        return lambda u: (np.asarray(u) > 32.0) & (np.abs(np.asarray(u) - (U_MID + 27)) > 7.6)
    return lambda u: np.abs(np.asarray(u) - (U_MID - 31)) > 5.8


def build_hall_art():
    L = U_LEN
    # balcony fronts: a bulging gilt parapet with a string of lamps, gone where the slab is gone
    for y0, which in ((B1, 1), (B2, 2)):
        ok = balcony_field(which); us = np.arange(10.2 if which == 1 else 32.4, L - 10.0, 1.55)
        run = []
        def done(run):
            if len(run) < 3:
                return
            p, n = on_u(np.array(run), HX - BD, y0 + 1.2 * 0)
            prof = [(-0.05, -0.75), (0.55, -0.55), (0.75, 0.0), (0.42, 0.55), (0.50, 1.05), (0.05, 1.12), (-0.25, 1.05), (-0.25, 0.0)]
            P_ = np.concatenate([p + n * a + np.array([0, b, 0]) for a, b in prof]); k = len(run); I_ = []
            for q in range(len(prof) - 1):
                a = q * k + np.arange(k - 1); I_ += [np.stack([a, a + 1, a + k + 1], 1), np.stack([a, a + k + 1, a + k], 1)]
            arc = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]); vv = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(np.array(prof), axis=0), axis=1))])
            m = mf.Mesh(P_, np.concatenate(I_), None, np.stack([np.tile(arc, len(prof)), np.repeat(vv, k)], 1))
            c = np.cross(m.P[m.I[0, 1]] - m.P[m.I[0, 0]], m.P[m.I[0, 2]] - m.P[m.I[0, 0]])
            if c @ n[0] < 0:
                m.flip()
            m.recompute_normals(True)
            B("gilt", m, GOLD, "mesh")
            cap = mf.tube([tuple(q) for q in p + n * 0.12 + [0, 1.16, 0]], 0.17, 5); B("velvet", cap, "#a01838")
        for u in us:
            if bool(ok(u)):
                run.append(u)
            else:
                done(run); run = []
        done(run)
        for k, u in enumerate(np.arange(us[0] + 0.7, us[-1], 2.9)):
            if not bool(ok(u)):
                continue
            p, n = on_u(np.array([u]), HX - BD, y0 + 0.28); q = p[0] + n[0] * 0.92; lit = (k * 5 + which) % 7 not in (0, 3)
            bulb(q, lit, r=0.19)
            if lit and k % 3 == 0:
                lamp(q + n[0] * 0.9 + [0, -0.2, 0], AMBER, 8.0, 12.0)
    # iron columns under the lower circle
    for u in np.arange(15.0, L - 14.0, 9.3):
        p, n = on_u(np.array([u]), HX - BD + 1.0, 0.0); x, _, z = p[0]; y = float(hall_floor_y(np.array(z)))
        if abs(x) < 7.5 or (-13.0 < z < -1.0):
            continue
        B("iron", mf.lathe([(0.42, 0), (0.42, 0.5), (0.24, 0.8), (0.21, 8.4 - y * 0), (0.55, 9.3), (0.55, 9.6)], 8).move(x, y, z).scale(1, (B1 - 0.7 - y) / 9.6, 1, about=(x, y, z)), (0.80, 0.70, 0.55))
        s.box_collider((x, y + 5.4, z), (0.6, 10.8, 0.6), name="metal_column")
    # wall: pilasters, cornice, drapes between them, brackets of light
    for i, u in enumerate(np.arange(5.0, L - 4.0, 10.6)):
        for (a, b) in ((B1 + 1.3, B2 - 0.8), (B2 + 1.4, EAVE - 1.6)):
            p, n = on_u(np.array([u]), HX - 0.05, a); M = frame(p[0], n[0])
            if abs(p[0][2] + 7.0) < 6.0 and a < 20 or (abs(p[0][0]) < 7.5 and p[0][2] < -40 and a < 20):
                continue
            B("plaster", mf.box(1.5, b - a - 1.4, 0.5).move(0, 0.4, 0.2).transform(M), (0.98, 0.90, 0.76))
            B("gilt", mf.box(1.9, 0.9, 0.8).move(0, b - a - 1.0, 0.25).transform(M), GOLD); B("gilt", mf.box(1.8, 0.5, 0.7).transform(M), GOLD)
            if a < 20 or i % 2:
                q = (M @ np.array([0, 3.4, 0.95, 1.0]))[:3]; lit = i % 3 != 1
                B("gilt", mf.cone(0.34, 0.7, 7).rotate(x=180).move(0, 3.2, 0.85).transform(M), GOLD); bulb(q, lit, r=0.24)
                if lit:
                    lamp(q + n[0] * 0.5, AMBER, 9.0, 13.0)
    p, n = on_u(np.linspace(0.3, L - 0.3, 64), HX, EAVE - 1.7)
    prof = [(0.0, -0.9), (0.35, -0.8), (0.5, -0.2), (1.1, 0.1), (1.25, 0.7), (0.0, 0.8)]
    k = len(p); P_ = np.concatenate([p + n * a + np.array([0, b, 0]) for a, b in prof]); I_ = []
    for q in range(len(prof) - 1):
        a = q * k + np.arange(k - 1); I_ += [np.stack([a, a + 1, a + k + 1], 1), np.stack([a, a + k + 1, a + k], 1)]
    arc = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
    m = mf.Mesh(P_, np.concatenate(I_), None, np.stack([np.tile(arc, len(prof)), np.repeat([b for _, b in prof], k)], 1))
    if np.cross(m.P[m.I[0, 1]] - m.P[m.I[0, 0]], m.P[m.I[0, 2]] - m.P[m.I[0, 0]]) @ n[0] < 0:
        m.flip()
    m.recompute_normals(False); B("gilt", m, GOLD)
    # red lamps over every way out: a bar and two chevrons, no words
    side_u = HZ1 + 7.0
    for (u, y) in ((side_u, 10.4), (L - side_u, 10.4), (side_u, B1 + 8.4), (L - side_u, B1 + 8.4), (U_MID, 10.9), (U_MID, B1 + 8.9)):
        p, n = on_u(np.array([u]), HX, y); M = frame(p[0], n[0])
        B("iron", mf.box(3.6, 1.0, 0.5).move(0, 0, 0.3).transform(M), BLACK)
        glow(mf.box(1.5, 0.34, 0.1).move(0.4, 0.33, 0.6).transform(M), RED); glow(mf.extrude_xy([(-1.35, 0.5), (-0.62, 0.12), (-0.62, 0.88)], 0.1).move(0, 0, 0.6).transform(M), RED)
        lamp((M @ np.array([0, -0.6, 1.4, 1]))[:3], RED, 13.0, 15.0)
    build_seats()
    # fallen timbers: two charred trusses lean from the roof hole into the stalls, clear of every line
    r = np.random.default_rng(5)
    for (a, b, w) in (((17.5, 1.0, -27.0), (11.5, 36.0, -33.0), 0.8), ((-15.0, 0.8, -25.0), (-23.4, 13.6, -28.4), 0.6), ((21.5, 1.4, -33.0), (28.4, 13.2, -30.6), 0.7), ((-20.0, 0.2, 5.0), (-23.0, 12.5, 1.5), 0.6)):
        B("wood", beam(a, b, w, w * 1.3), (0.34, 0.27, 0.24), "box")
        a, b = np.array(a), np.array(b)
        for q in range(5):
            t = float(r.uniform(0.1, 0.7)); c = a + (b - a) * t
    for k in range(9):                                                     # posters and spray in the side aisles, behind the columns
        u = [8.0, 27.5, 34.0, 45.0, 96.0, 108.0, 126.0, 133.0, 140.0][k] * L / 159.0
        p, n = on_u(np.array([u]), HX, 5.4)
        if abs(p[0][0]) < 8 and p[0][2] < -40:
            continue
        decal(p[0], n[0], 3.0, k % 8, spin=float(r.uniform(-4, 4)))


SEATS = []
BOWLS = ((1, U_MID - 50), (1, U_MID - 47), (1, U_MID - 16), (1, U_MID + 24), (1, U_MID + 50), (2, U_MID - 30), (2, U_MID), (2, U_MID + 48))     # balcony spots with a gun or a start: no seat behind them


def seat(p, yaw, burnt, r):
    M = translate(*p) @ rot_y(yaw)
    if burnt > 0.86:
        M = translate(p[0], p[1] + 0.1, p[2]) @ rot_y(yaw + float(r.uniform(-50, 50))) @ rot_x(float(r.uniform(50, 95)))
    t = rgb("#b32143") * (0.75 + 0.3 * r.random()) if burnt < 0.60 else np.array([0.16, 0.13, 0.13])
    SEATS.append((M, t))


def build_seats():
    r = np.random.default_rng(9)
    for k, z in enumerate(np.arange(-43.0, -4.5, 1.62)):
        for x in np.arange(-26.4, 26.5, 1.14):
            ax = abs(x); zz = z - 0.0045 * x * x + 1.2
            if ax < 2.9 or 13.4 < ax < 16.0 or float(in_u(np.array(x), np.array(zz), HX)) < 5.6:
                continue
            if math.hypot(x / 1.28, zz - (CH_C[2] + 3.8)) < 6.0 or (x < -17 and -32 < zz < -18) or (x > 17 and -36 < zz < -30.5) or zz > PIT[2] - 2.6:
                continue
            if math.hypot(x - 23.0, zz + 10.2) < 2.9 or math.hypot(x + 17.0, zz + 21.0) < 2.9:          # the two pads in the stalls
                continue
            nx_ = float(nz.fbm2(np.array(x / 7.0), np.array(zz / 7.0), 3, seed=44)) + 0.32 * r.random() + 0.35
            if nx_ > 0.86 + 0.1:
                continue
            seat((x, float(hall_floor_y(np.array(zz))), zz), float(math.degrees(math.atan2(-x * 0.009, 1))), nx_ + (0.2 if r.random() < 0.05 else 0), r)
    for y0, which in ((B1, 1), (B2, 2)):
        ok = balcony_field(which)
        for v in ((3.0, 5.0) if which == 1 else (3.0, 5.0, 7.0)):
            for u in np.arange(12.0 if which == 1 else 33.5, U_LEN - 11.0, 1.2):
                if not bool(ok(u)) or r.random() < 0.13 or (int(u / 1.2) % 13 in (0, 1)) or (v < 4 and any(which == w_ and abs(u - u_) < 1.9 for w_, u_ in BOWLS)):
                    continue
                p, n = on_u(np.array([u]), HX - BD + v, y0 + 1.2 * (1 - 0) * 0)
                x, _, z = p[0]
                if (which == 1 and (-13.5 < z < 0.5 and x > 0 or (z > -13 and z < -1 and v > 4))) or (abs(x) < 7 and z < -40 and which == 1 and v > 4):
                    continue
                y = y0 + 1.2 * v / BD
                seat((x, y, z), float(math.degrees(math.atan2(n[0][0], n[0][2]))), 0.35 + 0.5 * r.random() + (0.1 if which == 2 else 0), r)
    w2 = 0.49; L_ = [(0.30, 0.0), (0.30, 0.46), (-0.24, 0.42), (-0.36, 1.22), (-0.52, 1.20), (-0.44, 0.0)]           # side view: cushion, then the back
    parts = [mf.quad((-w2, y0, z0), (w2, y0, z0), (w2, y1, z1), (-w2, y1, z1)) for (z0, y0), (z1, y1) in zip(L_[:-1], L_[1:])]
    for k_, m in enumerate(parts):
        want = np.array([(0, 0, 1), (0, 1, 0), (0, 0.1, 1), (0, 1, 0), (0, 0, -1)][k_], float)
        if (m.N @ want).mean() < 0:
            m.flip()
    for sx in (-1, 1):
        P_ = np.array([(sx * w2, y, z) for z, y in L_]); m = mf.Mesh(P_, np.array([[0, 1, 2], [0, 2, 5], [2, 3, 5], [3, 4, 5]]), np.tile([sx, 0, 0], (6, 1)), P_[:, [2, 1]]); f_ = np.cross(P_[1] - P_[0], P_[2] - P_[0])[0]
        if f_ * sx < 0:
            m.I = m.I[:, ::-1].copy()
        parts.append(m)
    unit_ = mf.concat(parts); unit_.tags = None
    # away from the warm-up aisle a seat is one welded shell: 12 vertices instead of 32
    P_ = np.array([(sx * w2, y, z) for sx in (-1, 1) for z, y in L_]); I_ = [t for i in range(5) for t in ((i, i + 6, i + 7), (i, i + 7, i + 1))] + [(2, 3, 5), (3, 4, 5)] + [(8, 11, 9), (9, 11, 10)]
    c_ = np.array([0, 0.4, -0.1]); I_ = np.array(I_); far_ = mf.Mesh(P_, I_, None, np.stack([P_[:, 0] + 0.3 * P_[:, 2], P_[:, 1] + P_[:, 2]], 1))
    f_ = np.cross(P_[I_[:, 1]] - P_[I_[:, 0]], P_[I_[:, 2]] - P_[I_[:, 0]]); want = np.concatenate([np.repeat([(0, 0, 1), (0, 1, 0), (0, 0.1, 1), (0, 1, 0), (0, 0, -1)], 2, 0), np.tile([-1, 0, 0], (2, 1)), np.tile([1, 0, 0], (2, 1))])
    bad_ = (f_ * want).sum(1) < 0; I_[bad_] = I_[bad_][:, ::-1]; far_.I = I_.astype(far_.I.dtype); far_.recompute_normals(True); far_.tags = None
    for z in np.arange(-41.5, -8.0, 4.86):                                 # aisle lamps on the seat ends: a runway to the ring
        for sx in (-1, 1):
            y = float(hall_floor_y(np.array(z))); glow(mf.box(0.08, 0.16, 0.42).move(sx * 2.62, y + 0.42, z), HOT if (z * 7) % 3 < 2 else AMBER); lamp((sx * 2.1, y + 0.75, z), HOT, 6.0, 9.0)
            B("iron", mf.box(0.16, 0.66, 0.5).move(sx * 2.72, y, z), BLACK)
    ms = []
    for M, t in SEATS:
        q = (unit_ if math.hypot(M[0, 3], M[2, 3] + 41.0) < 9.0 and M[1, 3] < 6 else far_).copy().transform(M); q.C[:, :3] = np.float32(t); hi = q.P[:, 1] > q.P[:, 1].min() + 0.9; q.C[hi, :3] *= 1.25; ms.append(q)
        yaw = math.degrees(math.atan2(M[0, 2], M[2, 2]))
    B("velvet", mf.concat(ms))
    rows = {}                                                             # collision: one low box per three seats
    for M, t in SEATS:
        if M[1, 1] > 0.95:
            rows.setdefault((round(M[1, 3] * 2), round(math.degrees(math.atan2(M[0, 2], M[2, 2])) / 12), int(M[0, 3] // 3.5), int(M[2, 3] // (1.0 if M[1, 3] < 6 else 3.5))), []).append(M)
    for ms_ in rows.values():
        P_ = np.array([m[:3, 3] for m in ms_]); yaw = float(np.mean([math.degrees(math.atan2(m[0, 2], m[2, 2])) for m in ms_]))
        c = P_.mean(0); a = math.radians(yaw); side = (P_ - c) @ np.array([math.cos(a), 0, -math.sin(a)]); dep = (P_ - c) @ np.array([math.sin(a), 0, math.cos(a)])
        s.box_collider((c[0], c[1] + 0.52, c[2]), (np.ptp(side) + 0.95, 1.04, np.ptp(dep) + 0.55), yaw=yaw, name="fabric_seats")


def build_roof_timber():
    """Charred rafters and trusses under the slates; where the fire broke through, only their stubs stick out into the sky."""
    r = np.random.default_rng(8)
    for z in np.arange(-48.0, 11.0, 2.9):
        for sx in (-1, 1):
            t = np.linspace(0.02, 0.97, 34); x = sx * 36.0 * t; y = RIDGE - (RIDGE - EAVE) * t - 0.45
            d = np.array([float(roof_hole(np.array(a), np.array(z))) for a in x]); keep = d > -float(r.uniform(0.6, 3.4))
            k = 0
            while k < len(t):
                if keep[k]:
                    j = k
                    while j + 1 < len(t) and keep[j + 1]:
                        j += 1
                    if j > k:
                        ends_in_hole = (d[k] < 0) or (d[j] < 0)
                        B("wood", beam((x[k], y[k], z), (x[j], y[j], z), 0.34, 0.55), (0.30, 0.24, 0.22))
                        for e in ([k] if d[k] < 0 else []) + ([j] if d[j] < 0 else []):
                            glow(mf.box(0.42, 0.42, 0.42).rotate(z=45).move(x[e], y[e] - 0.2, z), EMBER, 1.0)
                    k = j + 1
                else:
                    k += 1
    for z in (-42.0, -33.0, -4.6, 5.0):                                    # whole trusses
        B("wood", beam((-35.5, EAVE + 0.6, z), (35.5, EAVE + 0.6, z), 0.55, 0.8), CHAR, "box")
        for sx in (-1, 1):
            B("wood", beam((sx * 35.0, EAVE + 0.8, z), (0, RIDGE - 1.0, z), 0.5, 0.7), CHAR)
            for q in (9.0, 20.0):
                yq = RIDGE - (RIDGE - EAVE) * q / 36.0 - 1.0
                B("wood", beam((sx * q, EAVE + 0.8, z), (sx * q, yq, z), 0.35), CHAR); B("wood", beam((sx * q, EAVE + 0.8, z), (sx * (q - 8.0), yq + 2.6, z), 0.3), CHAR)
        B("wood", beam((0, EAVE + 0.8, z), (0, RIDGE - 0.6, z), 0.45), CHAR)
    for (z, xw, xe) in ((-23.6, -24.6, 12.8), (-13.4, -26.0, 14.0)):       # broken ones
        B("wood", beam((-35.5, EAVE + 0.6, z), (xw, EAVE + 0.2, z), 0.55, 0.8), CHAR, "box"); B("wood", beam((35.5, EAVE + 0.6, z), (xe, EAVE - 0.6, z), 0.55, 0.8), CHAR, "box")
        for x in (xw, xe):
            glow(mf.box(0.62, 0.5, 0.86).rotate(y=20).move(x, EAVE + (0.0 if x < 0 else -0.8), z), EMBER, 1.0); lamp((x, EAVE + 1.0, z), EMBER, 9.0, 12.0)
    # the glowing lip of the hole: embers still alive in the ends of the battens
    a = np.linspace(0, 2 * math.pi, 150)
    for k, t in enumerate(a[:-1]):
        lo, hi = 0.55, 1.6
        for _i in range(18):
            mid = (lo + hi) / 2; x, z = ROOF_HOLE[0] + ROOF_HOLE[2] * mid * math.cos(t), ROOF_HOLE[1] + ROOF_HOLE[3] * mid * math.sin(t)
            lo, hi = (lo, mid) if float(roof_hole(np.array(x), np.array(z))) > 0 else (mid, hi)
        x, z = ROOF_HOLE[0] + ROOF_HOLE[2] * hi * math.cos(t), ROOF_HOLE[1] + ROOF_HOLE[3] * hi * math.sin(t); y = RIDGE - (RIDGE - EAVE) * abs(x) / 36.0
        if r.random() < 0.62:
            e = float(r.uniform(0.55, 1.0)); glow(mf.box(float(r.uniform(0.3, 1.3)), 0.14, float(r.uniform(0.15, 0.35))).rotate(y=math.degrees(-t) + 90).move(x, y + float(r.uniform(-0.35, 0.3)), z), "#ff5a14" if k % 3 else "#ffb030", e)
        if k % 11 == 0:
            lamp((x, y + 1.0, z), EMBER, 10.0, 11.0); lamp((x * 0.95 - 0.4, y - 2.0, z * 0.95 - 0.8), EMBER, 9.0, 12.0)


# =============================================================================================== the fly tower
PERCH = []                                        # (name, x, y, z): everywhere two duellists can stand


def deck(x0, x1, y, z0, z1, rail=(), tint=RAW, name=None, t=0.35):
    B("boards", mf.box(x1 - x0, t, z1 - z0).move((x0 + x1) / 2, y - t, (z0 + z1) / 2), tint, "box")
    B("iron", mf.box(x1 - x0 + 0.1, 0.42, 0.14).move((x0 + x1) / 2, y - 0.5, z0), BLACK); B("iron", mf.box(x1 - x0 + 0.1, 0.42, 0.14).move((x0 + x1) / 2, y - 0.5, z1), BLACK)
    B("iron", mf.box(0.14, 0.42, z1 - z0).move(x0, y - 0.5, (z0 + z1) / 2), BLACK); B("iron", mf.box(0.14, 0.42, z1 - z0).move(x1, y - 0.5, (z0 + z1) / 2), BLACK)
    for side in rail:
        a, b = {"w": ((x0, z0), (x0, z1)), "e": ((x1, z0), (x1, z1)), "s": ((x0, z0), (x1, z0)), "n": ((x0, z1), (x1, z1))}[side]
        L = math.hypot(b[0] - a[0], b[1] - a[1]); n = max(1, int(round(L / 2.6)))
        for h in (0.55, 1.05):
            B("iron", beam((a[0], y + h, a[1]), (b[0], y + h, b[1]), 0.08), (0.75, 0.62, 0.20))
        for k in range(n + 1):
            q = k / n; px, pz = a[0] + (b[0] - a[0]) * q, a[1] + (b[1] - a[1]) * q; B("iron", beam((px, y, pz), (px, y + 1.05, pz), 0.08), (0.75, 0.62, 0.20))
    if name:
        PERCH.append((name, (x0 + x1) / 2, y, (z0 + z1) / 2))


def ladder(x, y, z, h):
    for dz in (-0.4, 0.4):
        B("iron", rod((x, y, z + dz), (x, y + h, z + dz), 0.06), (0.70, 0.58, 0.22))
    for q in np.arange(0.5, h, 0.75):
        B("iron", rod((x, y + q, z - 0.4), (x, y + q, z + 0.4), 0.045), (0.70, 0.58, 0.22))


def rope(x, z, y0, y1=GRID_Y, tint=(0.62, 0.52, 0.38)):
    B("iron", beam((x, y0, z), (x, y1, z), 0.11), tint)


def build_tower_art():
    r = np.random.default_rng(31)
    # galleries: broken stretches at staggered heights; the two at 43.4 and 38.8 are the sills of the wall breaches
    deck(-25, -21, 18.0, 20.5, 49.0, "e", name="west gallery, low"); deck(-25, -21, 33.0, 24.0, 55.0, "", name="west gallery, middle")
    deck(-25, -20.6, 43.2, 28.5, 48.0, "", name="west breach sill"); deck(-25, -21, 57.6, 17.0, 33.0, "e", name="west gallery, top")
    deck(21, 25, 11.0 + 2.6, 33.5, 55.0, "w", name="east gallery, low"); deck(21, 25, 25.0, 17.0, 47.0, "", name="east gallery, middle")
    deck(20.6, 25, 38.6, 21.0, 41.0, "", name="east breach sill"); deck(21, 25, 55.4, 38.0, 55.0, "w", name="east gallery, top")
    deck(-20.8, 20.8, 30.0, 19.0, 21.2, "s", name="lamp bridge, front"); deck(-20.8, 12.0, 46.0, 53.7, 55.9, "", name="lamp bridge, back")
    B("brick", mf.box(36.0, 0.8, 2.2).move(0, 25.7, 17.1), SOOT, "box"); PERCH.append(("proscenium ledge", -12.0, 26.5, 17.1))
    for (x, ys, z0, z1) in ((-23.0, (18.0, 33.0, 43.2, 57.6), 0, 0),):
        pass
    for x, z, ya, yb in ((-24.2, 30.0, 18.0, 33.0), (-24.2, 46.0, 2.0, 18.0), (24.2, 45.0, 13.6, 25.0), (24.2, 24.0, 25.0, 38.6), (24.2, 52.0, 2.0, 13.6), (-24.2, 30.0, 43.2, 57.6)):
        ladder(x, ya, z, yb - ya + 1.0)
    # flown scenery: five painted pieces and a grand piano, still hanging. Each has a flat top you can fight on
    fly_moon(*flown(286, 6.9, 14.0)); fly_ship(*flown(104, 6.8, 21.0)); fly_cloud(*flown(228, 6.9, 28.4)); fly_skull(*flown(52, 6.9, 34.6)); fly_piano(*flown(318, 6.7, 41.4)); fly_star((0.0, 57.4, 27.4))
    # counterweights: steel cables and iron bricks up the north-east wall, one arbor wrenched loose
    for k in range(13):
        z = 43.0 + 0.95 * k; x = 24.45
        B("iron", beam((x, STAGE_Y, z), (x, 66.0, z), 0.09), (0.62, 0.62, 0.66)); y = float(r.uniform(15.5, 50))
        if k % 2 == 0:
            B("iron", mf.box(0.42, 3.4, 0.62).move(x - 0.05, y, z), (0.52, 0.20, 0.14) if k % 3 else (0.72, 0.60, 0.22))
    # battens with lanterns and hanging cloth, kept to the front and back of the tower
    for (y, z, x0, x1) in ((36.0, 18.6, -18, 14), (24.0, 53.0, -19, 19), (52.0, 54.6, -10, 18), (59.0, 21.0, -14, 16), (13.5, 51.4, -20, -11)):
        B("iron", beam((x0, y, z), (x1, y, z), 0.16), STEEL)
        for x in np.linspace(x0 + 1.5, x1 - 1.5, 4):
            rope(x, z, y, 69.5 if y > 55 else GRID_Y)
    # lit lanterns: magenta from the west, acid green from the east, one hot white straight down on the ghost light
    spot((-20.4, 29.2, 21.5), (4.0, 2.2, 38.0), MAGENTA, 520.0, 48.0, 15.0)
    spot((19.0, 29.2, 21.5), (-8.0, 2.2, 42.0), ACID, 430.0, 48.0, 15.0)
    spot((-14.0, 45.2, 53.6), (9.0, 24.0, 20.0), MAGENTA, 480.0, 52.0, 14.0)
    spot((21.0, 24.4, 40.0), (-24.0, 6.0, 34.0), ACID, 420.0, 52.0, 15.0)
    spot((8.0, 45.2, 53.6), (-24.0, 20.0, 34.0), ACID, 420.0, 52.0, 13.0)
    spot((21.0, 54.6, 46.0), (-20.0, 36.0, 24.0), MAGENTA, 520.0, 60.0, 14.0)
    spot((-20.6, 17.4, 24.0), (22.0, 6.0, 32.0), MAGENTA, 460.0, 50.0, 14.0)
    # caged bulkhead lamps up the walls: the fire crew left them on, and they give the climb its depth
    for (x, y, z, col) in ((24.6, 20.0, 22.0, AMBER), (24.6, 32.5, 44.0, AMBER), (24.6, 48.0, 22.0, HOT), (24.6, 61.0, 34.0, AMBER), (-24.6, 26.0, 52.0, AMBER), (-24.6, 39.0, 21.0, AMBER), (-24.6, 53.0, 50.0, HOT), (-24.6, 12.0, 26.0, AMBER),
                           (-14.0, 38.5, 55.6, AMBER), (12.0, 58.0, 55.6, HOT), (16.0, 39.0, 16.4, AMBER), (-14.0, 54.0, 16.4, AMBER), (15.0, 50.5, 16.4, AMBER)):
        n_ = np.array([-np.sign(x), 0, 0]) if abs(x) > 24 else np.array([0, 0, -1.0 if z > 40 else 1.0]); c = np.array([x, y, z]) + n_ * 0.3
        glow(mf.box(0.34 if n_[0] else 0.8, 0.5, 0.8 if n_[0] else 0.34).move(*(c - [0, 0.25, 0])), col, 1.0); B("iron", mf.box(0.5 if n_[0] else 1.0, 0.12, 1.0 if n_[0] else 0.5).move(*(c + [0, 0.26, 0])), BLACK); lamp(c + n_ * 1.6, col, 30.0, 19.0)
    for x in (-15.0, -8.5, -2.0, 4.5, 11.0):                               # dead ones on the front bridge
        M = translate(x, 28.9, 21.8) @ rot_x(35 + 10 * math.sin(x)); B("iron", mf.cylinder(0.32, 0.85, 7, True, 0.24).rotate(x=90).transform(M), BLACK)
    # spiral marks: truss rings with an acid tube, one every 130 degrees or so of the climb
    p = flight_lines()["RIGGER"][0]; n = len(p)
    for k in range(8):
        i = int(n * (0.05 + 0.90 * k / 7)); c = p[i]; t = unit(p[min(i + 3, n - 1)] - p[max(i - 3, 0)])
        hoop(c, t, 5.2, ACID, 24)
        out_ = unit(np.array([c[0], 0, c[2] - TC[1]])); top = c + np.array([0, 5.4, 0])
        rope(top[0], top[2], top[1], GRID_Y - 0.2 if c[1] < 55 else 69)
        lamp(c + out_ * 3.5, ACID, 15.0, 13.0)
    # the grid's edge and the tower roof lip smoulder
    fld = ragged(TC[0], TC[1], 14.5, 13.0, 51, 0.13, 6.0); fld2 = ragged(-1.0, 35.0, 13.0, 12.0, 53, 0.15, 6.0)
    for (f, cx, cz, rx, rz, y) in ((fld, TC[0], TC[1], 14.5, 13.0, GRID_Y - 0.1), (fld2, -1.0, 35.0, 13.0, 12.0, TTOP + 0.4)):
        for k in range(64):
            t = 2 * math.pi * k / 64; lo, hi = 0.5, 1.7
            for _i in range(16):
                mid = (lo + hi) / 2
                lo, hi = (lo, mid) if float(f(np.array(cx + rx * mid * math.cos(t)), np.array(cz + rz * mid * math.sin(t)))) > 0 else (mid, hi)
            x, z = cx + rx * hi * math.cos(t), cz + rz * hi * math.sin(t)
            if r.random() < 0.6:
                glow(cinder(float(r.uniform(0.3, 1.2))).rotate(y=math.degrees(-t) + 90).move(x, y, z), "#ff5a14" if k % 3 else "#ffb030", float(r.uniform(0.6, 1.0)))
            if k % 13 == 0:
                lamp((x, y - 1.2, z), EMBER, 8.0, 11.0)
    for (cz, cy, hz_, hy, seed, sx) in ((*BREACH_W, 41, -1), (*BREACH_E, 43, 1)):
        f = ragged(cz, cy, hz_, hy, seed, 0.16, 5.0)
        for k in range(46):
            t = 2 * math.pi * k / 46; lo, hi = 0.5, 1.7
            for _i in range(16):
                mid = (lo + hi) / 2; lo, hi = (lo, mid) if float(f(np.array(cz + hz_ * mid * math.cos(t)), np.array(cy + hy * mid * math.sin(t)))) > 0 else (mid, hi)
            z, y = cz + hz_ * hi * math.cos(t), cy + hy * hi * math.sin(t)
            if r.random() < 0.55:
                glow(mf.box(0.5, 0.16, float(r.uniform(0.3, 1.0))).rotate(x=-math.degrees(t) + 90).move(sx * 25.5, y, z), "#ff5a14" if k % 3 else "#ffb030", float(r.uniform(0.6, 1.0)))
            if k % 12 == 0:
                lamp((sx * 27.5, y, z), EMBER, 9.0, 11.0); lamp((sx * 23.6, y, z), EMBER, 7.0, 10.0)
    # joists under the ragged grid and roof
    for x in np.arange(-22.5, 23.0, 5.0):
        for (y, f) in ((GRID_Y - 0.62, fld), (TTOP - 0.35, fld2)):
            z = np.linspace(16.2, 55.8, 40); d = np.array([float(f(np.array(x), np.array(q))) for q in z]); keep = d > -float(r.uniform(0.3, 2.2)); k = 0
            while k < 40:
                j = k
                while keep[k] and j + 1 < 40 and keep[j + 1]:
                    j += 1
                if keep[k] and j > k:
                    B("wood", beam((x, y, z[k]), (x, y, z[j]), 0.3, 0.6), CHAR)
                k = j + 1


def hoop(c, t, R, color, seg=24):
    M = frame(c, t)
    for dz in (-0.35, 0.35):
        B("iron", ring_xy(mf.torus(R + 0.30, 0.09, seg, 3)).move(0, 0, dz).transform(M), STEEL)
    glow(ring_xy(mf.torus(R, 0.13, seg + 8, 4)).transform(M), color)
    a = np.linspace(0, 2 * math.pi, 19)
    for k in range(18):
        s0, s1 = (-0.35, 0.35) if k % 2 else (0.35, -0.35)
        B("iron", beam((M @ np.array([(R + 0.3) * math.sin(a[k]), (R + 0.3) * math.cos(a[k]), s0, 1]))[:3], (M @ np.array([(R + 0.3) * math.sin(a[k + 1]), (R + 0.3) * math.cos(a[k + 1]), s1, 1]))[:3], 0.06), STEEL)


def hang(c, pts, y):
    for (dx, dz) in pts:
        rope(c[0] + dx, c[2] + dz, y, GRID_Y - 0.2)


def flown(a, r, y):
    """Place a flown piece round the lift shaft, its long side along the climb."""
    return (r * math.sin(math.radians(a)), y, TC[1] - 0.7 + r * math.cos(math.radians(a))), a


def fly_moon(c, yaw):
    """A crescent moon cut from ply, twice as tall as a man, with a shelf along its lap."""
    t = np.linspace(-0.62 * math.pi, 0.62 * math.pi, 23); outer = [(-3.6 * math.cos(a) * -1 * -1, 3.6 * math.sin(a)) for a in t]
    t2 = np.linspace(0.62 * math.pi, -0.62 * math.pi, 23); inner = [(-2.9 * math.cos(a) * 1.0 + 1.35, 3.1 * math.sin(a)) for a in t2]
    M = translate(c[0], c[1] + 2.4, c[2]) @ rot_y(yaw)
    B("iron", mf.extrude_xy(outer + inner[1:-1], 0.35).transform(M), (1.25, 1.12, 0.72), "mesh")
    for k, a in enumerate(np.linspace(-0.5 * math.pi, 0.5 * math.pi, 9)):
        q = (M @ np.array([-3.3 * math.cos(a), 3.3 * math.sin(a), 0.32, 1]))[:3]; bulb(q, k % 4 != 2, r=0.17); bulb((M @ np.array([-3.3 * math.cos(a), 3.3 * math.sin(a), -0.32, 1]))[:3], k % 4 != 2, r=0.17)
    lamp(c + np.array([1.0, 2.0, 1.5]), AMBER, 14.0, 12.0)
    B("boards", mf.box(5.0, 0.35, 3.2).move(0, -0.35, 0).transform(translate(*c) @ rot_y(yaw)), RAW, "box"); PERCH.append(("hanging moon", *c)); hang(c, [(-1.6, -1.3), (1.6, -1.3), (1.6, 1.3), (-1.6, 1.3)], c[1])


def fly_ship(c, yaw):
    M = translate(*c) @ rot_y(yaw)
    hull = [(-3.9, 1.3), (-3.2, -0.9), (-2.2, -1.6), (2.2, -1.6), (3.4, -0.8), (4.4, 1.7), (3.2, 0.9), (-2.6, 0.7)]
    for z in (-1.5, 1.5):
        B("iron", mf.extrude_xy(hull, 0.18).move(0, 0, z).transform(M), (0.95, 0.42, 0.30), "mesh")
    for k in range(4):
        B("iron", mf.box(6.6 - 0.5 * k, 0.12, 0.05).move(0, 0.2 - 0.45 * k, 1.63).transform(M), (1.1, 0.95, 0.7)); B("iron", mf.box(6.6 - 0.5 * k, 0.12, 0.05).move(0, 0.2 - 0.45 * k, -1.63).transform(M), (1.1, 0.95, 0.7))
    B("wood", mf.box(5.6, 0.3, 3.0).move(-0.1, -0.3, 0).transform(M), (0.6, 0.42, 0.32), "box")
    B("wood", mf.beam((0.4, 0, 0), (0.4, 6.4, 0), 0.24).transform(M), (0.6, 0.42, 0.32))
    sail = mf.extrude_xy([(-0.0, 1.9), (3.1, 2.1), (2.4, 4.0), (0.0, 6.0)], 0.06).transform(M); B("velvet", sail, (1.05, 0.98, 0.82))
    B("velvet", mf.extrude_xy([(0.7, 6.4), (2.2, 6.1), (0.7, 5.8)], 0.06).transform(M), MAGENTA)
    PERCH.append(("hanging ship", c[0], c[1], c[2])); hang(c, [(-0.8, 2.4), (0.9, -2.6), (0.1, 0.4)], c[1] + 0.4)


def fly_cloud(c, yaw):
    M = translate(*c) @ rot_y(yaw)
    for z in (-1.7, 1.7):
        pts = [(4.0 * math.cos(a) * (1 + 0.07 * math.cos(7 * a)), 0.2 + 1.55 * math.sin(a) * (1 + 0.18 * math.sin(5 * a + 0.6))) for a in np.linspace(0, 2 * math.pi, 33)[:-1]]
        B("iron", mf.extrude_xy(pts, 0.16).move(0, -0.5, z).transform(M), (0.92, 1.0, 1.12), "mesh")
    B("boards", mf.box(6.6, 0.3, 3.3).move(0, -0.3, 0).transform(M), RAW, "box")
    for k in range(7):                                                     # tin rain
        x = -2.7 + 0.9 * k; B("iron", mf.beam((x, -1.6, 0.0), (x - 0.4, -4.4 - 1.0 * (k % 3), 0.0), 0.07).transform(M), (0.75, 0.9, 1.1)); B("glow", octa((M @ np.array([x - 0.45, -4.8 - 1.0 * (k % 3), 0, 1]))[:3], 0.17, 0.34), rgb("#7fb4ff") * 0.9)
    PERCH.append(("hanging cloud", c[0], c[1], c[2])); hang(c, [(-3.0, -1.2), (3.0, 1.2), (-2.6, 1.4), (2.8, -1.4)], c[1])


def fly_skull(c, yaw):
    """Papier-mache skull with its crown sliced off flat: you stand in it."""
    M = translate(*c) @ rot_y(yaw + 150) @ np.diag([0.84, 0.84, 0.84, 1.0])
    m = mf.lathe([(0.5, -3.6), (1.7, -3.3), (2.2, -2.3), (2.9, -1.2), (3.15, 0.0), (3.0, 0.5)], 18); m.P[:, 2] *= 1.05
    B("plaster", m.transform(M), (1.15, 1.10, 0.98), "mesh")
    B("boards", mf.cylinder(2.95, 0.25, 16).move(0, -0.25, 0).transform(M), RAW, "mesh")
    for sx in (-1, 1):
        B("iron", mf.sphere(0.85, 10, 6).scale(1, 1.05, 0.45).move(sx * 1.15, -1.15, 2.62).transform(M), BLACK)
        glow(mf.sphere(0.20, 6, 4).move(sx * 1.15, -1.2, 3.02).transform(M), MAGENTA)
    B("iron", mf.extrude_xy([(-0.34, 0.0), (0.34, 0.0), (0.0, 0.75)], 0.35).move(0, -2.35, 2.45).transform(M), BLACK)
    for k in range(6):
        a = math.radians(-32 + 12.8 * k); B("plaster", mf.box(0.40, 0.75, 0.22).rotate(y=math.degrees(a)).move(2.15 * math.sin(a), -3.45, 2.2 * math.cos(a)).transform(M), (1.3, 1.25, 1.1))
    lamp((M @ np.array([0, -1.0, 5.0, 1]))[:3], MAGENTA, 9.0, 9.0)
    PERCH.append(("hanging skull", c[0], c[1], c[2])); hang(c, [(-2.0, -1.6), (2.0, 1.6), (-1.6, 2.0), (1.8, -1.8)], c[1])


def fly_piano(c, yaw):
    """The grand piano on its one last rope, lid shut."""
    pts = [(-2.7, -2.0), (2.7, -2.0), (2.7, 0.4), (2.2, 1.9), (1.0, 2.6), (0.1, 3.8), (-1.2, 4.6), (-2.4, 4.2), (-2.7, 3.0)]
    M = translate(*c) @ rot_y(yaw + 90) @ rot_x(3.0) @ np.diag([0.80, 0.92, 0.80, 1.0]) @ translate(0, 0, -1.1)
    B("iron", mf.prism(pts, 1.1).move(0, -1.1, 0).transform(M), (0.17, 0.16, 0.19), "mesh")
    B("gilt", mf.prism([(1.02 * a, 1.02 * b) for a, b in pts], 0.10).move(0, -0.62, 0).transform(M), GOLD)
    B("iron", mf.box(4.9, 0.12, 0.62).move(0, -0.62, -2.25).transform(M), (1.35, 1.32, 1.22))
    for k in range(14):
        if k % 7 not in (2, 6):
            B("iron", mf.box(0.17, 0.1, 0.36).move(-2.2 + 0.34 * k, -0.52, -2.12).transform(M), BLACK)
    for (x, z) in ((-2.2, -1.5), (2.2, -1.5), (-1.6, 3.6)):
        B("iron", mf.cylinder(0.24, 1.9, 7, True, 0.16).rotate(x=180).move(x, -1.0, z).transform(M), (0.17, 0.16, 0.19))
    PERCH.append(("hanging piano", c[0], c[1], c[2])); q = (M @ np.array([0, 0, 0.9, 1]))[:3]
    B("iron", beam(q + [0, 3.4, 0], (q[0], GRID_Y, q[2]), 0.24), (0.72, 0.60, 0.42))
    for (x, z) in ((-2.6, -1.8), (2.6, -1.8), (-1.6, 4.0)):
        B("iron", beam((M @ np.array([x, 0, z, 1]))[:3], q + [0, 3.4, 0], 0.13), (0.72, 0.60, 0.42))


def fly_star(c):
    M = translate(*c)
    pts = [((3.4 if k % 2 == 0 else 1.75) * math.sin(math.pi * k / 5), (3.4 if k % 2 == 0 else 1.75) * math.cos(math.pi * k / 5)) for k in range(10)]
    B("boards", mf.prism(pts, 0.4).move(0, -0.4, 0).transform(M), (1.0, 0.8, 0.5), "mesh")
    for k in range(10):
        a, b = np.array(pts[k]), np.array(pts[(k + 1) % 10])
        glow(mf.beam((a[0], -0.2, a[1]), (b[0], -0.2, b[1]), 0.13).transform(M), "#ffd257")
    lamp(c + np.array([0, -1.5, 0]), AMBER, 22.0, 14.0)
    PERCH.append(("hanging star", c[0], c[1], c[2])); hang(c, [(-1.2, 0.0), (1.2, 0.0), (0, 1.3)], c[1])


# =============================================================================================== places
def crate(x, y, z, sx, sy, sz, yaw=0.0, tint=(0.75, 0.62, 0.48), mat="boards", edge=True):
    M = translate(x, y, z) @ rot_y(yaw)
    B(mat, mf.box(sx, sy, sz).transform(M), tint, "box")
    if edge:
        for a in (-1, 1):
            for b in (-1, 1):
                B("iron", mf.box(0.12, sy + 0.04, 0.12).move(a * sx / 2, 0, b * sz / 2).transform(M), (0.62, 0.62, 0.66))
        B("iron", mf.box(sx + 0.06, 0.12, sz + 0.06).move(0, sy * 0.5, 0).transform(M), (0.62, 0.62, 0.66))


def puddle(x, y, z, rx, rz, seed=0):
    r = np.random.default_rng(900 + seed); n = 18; a = np.linspace(0, 2 * math.pi, n + 1)[:-1]
    k = 1 + 0.16 * np.sin(3 * a + r.uniform(0, 6)) + 0.10 * np.sin(5 * a + r.uniform(0, 6))
    P_ = np.concatenate([[[x, y + 0.018, z]], np.stack([x + rx * k * np.cos(a), np.full(n, y + 0.018), z + rz * k * np.sin(a)], 1)])
    m = mf.Mesh(P_, np.array([[0, 1 + (q + 1) % n, 1 + q] for q in range(n)]), np.tile([0, 1.0, 0], (n + 1, 1)), P_[:, [0, 2]])
    if m.face_normals()[0, 1] < 0:
        m.flip(); m.N[:] = [0, 1, 0]
    B("water", m, (1, 1, 1))


def rubble(x, y, z, n, spread, seed, mats=(("wood", (0.42, 0.33, 0.28)), ("brick", (0.66, 0.60, 0.58)), ("wood", (0.30, 0.25, 0.23)))):
    r = np.random.default_rng(seed)
    for k in range(n):
        a, d = r.uniform(0, 6.28), spread * r.random() ** 0.7; m, t = mats[k % len(mats)]; q = r.uniform(0.35, 1.0)
        if m == "wood":
            b = mf.box(float(r.uniform(0.8, 3.0)), 0.16 * q + 0.08, float(r.uniform(0.14, 0.42)))
        else:
            b = mf.box(0.8 * q, 0.5 * q, 0.6 * q); b.P[:, [0, 2]] *= np.float32(1 - 0.45 * (b.P[:, 1:2] > 0.2 * q) * r.random()); b.recompute_normals(False)
        B(m, b.rotate(x=float(r.uniform(-20, 20)), y=float(r.uniform(0, 360)), z=float(r.uniform(-18, 18))).move(x + d * math.cos(a), y - 0.05, z + d * math.sin(a)), t)


# =============================================================================================== stage
def build_stage_art():
    r = np.random.default_rng(17)
    # the painted backcloth: a singer mid-scream; you fly out through her mouth
    mx, my, mw, mh = MOUTH
    f = lambda x, y: (np.hypot((x - mx) / mw, (y - my) / mh) - 1.0 - 0.06 * nz.fbm2(x / 1.3, y / 1.3, 3, seed=81)) * 6.0                 # noqa: E731
    g = lambda x, y: np.minimum(np.minimum(f(x, y), 18.6 + 1.4 * nz.fbm2(y / 3.0, x * 0 + 2.0, 3, seed=83) - x - 0.10 * (y - 14)), y - 2.25 - 0.5 * nz.fbm2(x / 1.7, y * 0 + 1.0, 3, seed=85))   # noqa: E731
    fr, _, _ = sheet(cuts(-BACK_X, BACK_X, 1.25), cuts(BACK_Y0, BACK_Y0 + BACK_H, 1.25), lambda u, v, w: np.stack([u, v, 53.15 + 0.22 * np.sin(u * 1.4 + 0.3 * np.sin(v * 0.4)) * np.clip((v - 1) / 6, 0.2, 1) - w], 1), field=g)
    fr.UV = np.stack([(fr.P[:, 0] + BACK_X) / (2 * BACK_X), (fr.P[:, 1] - BACK_Y0) / BACK_H], 1).astype(np.float32)
    B("backdrop", fr, (1.15, 1.15, 1.15), "mesh")
    B("iron", beam((-20.5, 32.2, 53.2), (20.5, 32.2, 53.2), 0.24), STEEL)
    for x in (-18, -9, 0, 9, 18):
        rope(x, 53.2, 32.2)
    for k in range(40):                                                    # the burnt edge of the mouth is still alive
        t = 2 * math.pi * k / 40; x, y = mx + mw * 1.0 * math.cos(t), my + mh * 1.0 * math.sin(t)
        if y > 2.6 and r.random() < 0.75:
            glow(cinder(float(r.uniform(0.3, 1.0))).rotate(z=math.degrees(math.atan2(mh * math.cos(t), -mw * math.sin(t)))).move(x, y, 53.12), "#ff5a14" if k % 3 else "#ffb030", float(r.uniform(0.7, 1.0)))
    for q in ((-7.5, 13.0), (7.5, 13.0), (0, 16.0), (-8.0, 6.0), (8.0, 6.0)):
        lamp((q[0], q[1], 51.6), EMBER, 9.0, 11.0)
    for x in (-15.0, 14.5):                                                # two floods wash the cloth from below
        spot((x, 3.0, 46.0), (x * 0.50, 20.0, 53.0), "#ffe6c4", 330.0, 40.0, 46.0, 0.0)
    # wing flats: painted canvas on battens, some burnt to the frame
    for (x, z, w, h, yaw, tint, burnt) in ((-20.5, 18.2, 6.4, 13.0, 0, "#2a6f72", 0), (20.8, 18.2, 6.0, 13.0, 0, "#2a6f72", 1), (-21.0, 33.2, 6.6, 14.0, 0, "#9c2a4a", 1), (21.2, 33.6, 6.4, 12.0, 0, "#9c2a4a", 0),
                                          (-21.0, 42.6, 6.6, 14.0, 0, "#c98a2c", 0), (21.0, 43.0, 6.0, 12.6, 0, "#c98a2c", 1)):
        M = translate(x, STAGE_Y, z) @ rot_y(yaw); sx = -1 if x < 0 else 1
        fl = (lambda u, v, b=burnt, sx=sx, w=w, h=h: np.minimum((w / 2 - 0.05 + sx * u) - 1.2 * np.maximum(0, np.sin(v * 0.62)) - 0.6 * nz.fbm2(v / 1.5, u / 3, 2, seed=int(abs(x) * 7 + z)),
                                                                 9.0 if not b else h * 0.62 - v + 1.6 * nz.fbm2(u / 2.0, v / 4.0, 3, seed=int(z)) + 1.2 * sx * u / w))                    # noqa: E731
        fr, bk, rm = sheet(cuts(-w / 2, w / 2, 0.8), cuts(0, h, 1.2), lambda u, v, ww: np.stack([u, v, ww], 1), field=fl, thick=0.12)
        for m, t in ((fr, rgb(tint) * 1.5), (bk, rgb(tint) * 1.1), (rm, np.array(RAW) * 0.6)):
            yy = m.P[:, 1].copy(); m.C[:, :3] = np.float32(t); band = ((np.abs((yy * 0.55 + (m.P[:, 0] if m is fr else 0)) % 2.6 - 1.3) < 0.42) & (m is fr)); m.C[band, :3] = np.float32(rgb("#e9dcc4"))
            if burnt:
                m.C[:, :3] *= np.float32(np.clip((h * 0.66 - yy) / 2.2, 0.14, 1))[:, None]
            B("plaster", m.transform(M), None, "mesh")
        for q in (-w / 2 + 0.2, w / 2 - 0.2):
            B("wood", mf.box(0.16, h * (0.92 if burnt else 1.0), 0.16).move(q, 0, 0.16).transform(M), (0.7, 0.55, 0.42) if not burnt else CHAR)
        for q in (0.2, 0.45, 0.7):
            B("wood", mf.box(w - 0.4, 0.16, 0.12).move(0, h * q, 0.16).transform(M), (0.7, 0.55, 0.42) if not burnt else CHAR)
        B("wood", mf.beam((0, h * 0.62, 0.2), (0, 0.05, 3.2 * (1 if z < 40 else 1)), 0.16).transform(M), (0.7, 0.55, 0.42))
    # the ghost light: the one bulb every theatre leaves on
    gx, gz = -8.4, 21.4
    B("iron", mf.cylinder(0.5, 0.12, 10).move(gx, STAGE_Y, gz), BLACK); B("iron", beam((gx, STAGE_Y, gz), (gx, STAGE_Y + 2.1, gz), 0.09), (0.7, 0.6, 0.4))
    bulb((gx, STAGE_Y + 2.35, gz), True, "#fff3d6", 0.26); lamp((gx, STAGE_Y + 2.6, gz), "#ffe9c0", 20.0, 17.0)
    for k in range(6):
        a = k * math.pi / 3; B("iron", beam((gx + 0.42 * math.cos(a), STAGE_Y + 2.0, gz + 0.42 * math.sin(a)), (gx + 0.2 * math.cos(a), STAGE_Y + 2.85, gz + 0.2 * math.sin(a)), 0.035), (0.7, 0.6, 0.4))
    # band gear pushed upstage left: drum riser, stacks, a keyboard; and the wreck of a lamp batten downstage
    B("boards", mf.box(7.0, 0.9, 5.6).move(12.6, STAGE_Y, 47.6), (0.55, 0.5, 0.55), "box")
    kit(12.4, STAGE_Y + 0.9, 47.6)
    for (x, z, n, yaw) in ((-14.6, 48.6, 3, 160), (-11.2, 49.2, 2, 175), (18.4, 47.2, 3, 205)):
        for q in range(n):
            M = translate(x, STAGE_Y + 1.55 * q, z) @ rot_y(yaw); B("iron", mf.box(2.6, 1.5, 1.3).transform(M), (0.20, 0.19, 0.22), "box")
            for u in (-0.62, 0.62):
                B("iron", mf.disc(0.50, 14).rotate(x=90).move(u, 0.75, 0.665).transform(M), (0.40, 0.38, 0.42)); B("iron", mf.disc(0.20, 10).rotate(x=90).move(u, 0.75, 0.68).transform(M), (0.75, 0.70, 0.62))
            B("gilt", mf.box(2.6, 0.08, 0.06).move(0, 1.40, 0.66).transform(M), GOLD)
    B("iron", beam((6.5, 2.3, 18.6), (17.4, 5.2, 20.8), 0.22), STEEL)
    for q in (0.15, 0.4, 0.65, 0.9):
        x, y, z = 6.5 + 10.9 * q, 2.3 + 2.9 * q, 18.6 + 2.2 * q; B("iron", mf.cylinder(0.36, 0.9, 8, True, 0.26).rotate(x=60 + 40 * q, y=70 * q).move(x, y - 0.5, z), BLACK)
    lamp((12.0, 4.0, 18.0), MAGENTA, 16.0, 10.0); glow(mf.disc(0.27, 8).rotate(x=60).move(10.9, 3.4, 19.4), MAGENTA)
    rubble(-3.0, STAGE_Y, 45.2, 14, 3.4, 3); rubble(17.5, STAGE_Y, 38.6, 12, 2.6, 4)
    puddle(-14.0, STAGE_Y, 28.0, 2.6, 1.7, 1); puddle(10.5, STAGE_Y, 30.6, 2.2, 1.5, 2)
    # the lift opening: steel lip, red lamps, the scissor table jammed far below
    x0, x1, z0, z1 = LIFT
    for (a, b) in (((x0, z0), (x1, z0)), ((x1, z0), (x1, z1)), ((x1, z1), (x0, z1)), ((x0, z1), (x0, z0))):
        B("iron", beam((a[0], STAGE_Y + 0.02, a[1]), (b[0], STAGE_Y + 0.02, b[1]), 0.36, 0.10), (0.80, 0.66, 0.18))
        n = 5
        for k in range(n):
            q = (k + 0.5) / n; p = (a[0] + (b[0] - a[0]) * q, STAGE_Y - 0.28, a[1] + (b[1] - a[1]) * q); glow(mf.box(0.9 if a[1] == b[1] else 0.12, 0.12, 0.12 if a[1] == b[1] else 0.9).move(*p), RED)
    for q in ((0, 0.6, 27.6), (0, 0.6, 40.0), (-3.8, 0.4, 34.0), (3.8, 0.4, 34.0)):
        lamp(q, RED, 11.0, 12.0)


def kit(x, y, z):
    for (dx, dz, rr, h, t) in ((0, 0.4, 0.95, 0.95, "#b01840"), (-1.2, 0.0, 0.5, 0.55, "#e9dcc4"), (1.3, 0.2, 0.62, 0.8, "#b01840")):
        if dx == 0:
            m = mf.cylinder(rr, h, 16).rotate(x=90).move(x, y + rr, z - 0.5)
        else:
            m = mf.cylinder(rr, h, 14).move(x + dx, y + 0.5, z + dz)
        B("iron", m, rgb(t) * 1.1)
    for (dx, dz, h) in ((-1.9, 0.7, 1.9), (2.0, 0.7, 2.2), (0.9, 1.4, 2.4)):
        B("iron", beam((x + dx, y, z + dz), (x + dx, y + h, z + dz), 0.06), STEEL); B("gilt", mf.cylinder(0.72, 0.04, 14).rotate(x=12, z=9 * dx).move(x + dx, y + h, z + dz), GOLD)


# =============================================================================================== the trap room and the pit
def build_trap_art():
    r = np.random.default_rng(23)
    for x in (-13.0, 13.0):
        for z in (15.5, 23.0, 30.5, 38.0, 45.5, 53.0):
            B("iron", beam((x, TRAP_Y, z), (x, STAGE_Y - 0.5, z), 0.5), (0.62, 0.36, 0.26), "box"); B("iron", beam((x, 0.7, z), (x + (2.0 if x < 0 else -2.0), 1.45, z), 0.28), (0.62, 0.36, 0.26))
        B("iron", beam((x, 1.2, 12.4), (x, 1.2, 55.6), 0.42, 0.6), (0.62, 0.36, 0.26))
    for z in (13.4, 19.6, 45.5, 51.5):
        B("wood", beam((-24.5, 1.2, z), (24.5, 1.2, z), 0.4, 0.55), (0.62, 0.48, 0.40))
    # red strips along the floor and ceiling pull you down the pit and under the stage to the lift
    for sx in (-1, 1):
        for k, z in enumerate(np.arange(-0.4, 30.0, 3.4)):
            y = TRAP_Y + 0.05; glow(mf.box(0.22, 0.10, 1.8).move(sx * 5.6, y, z), RED)
            if k % 2 == 0:
                lamp((sx * 5.6, y + 0.7, z), RED, 8.0, 11.0)
        glow(mf.box(0.14, 0.14, 13.0).move(sx * 6.0, 1.28, 20.0), RED)
    hoop(np.array([0, -3.1, 14.4]), np.array([0, 0, 1.0]), 4.35, RED, 20)
    lamp((0, 0.5, 20.0), RED, 18.0, 16.0)
    # the lift: scissor table under the opening, two winch drums, and the big spring everyone talks about
    B("iron", mf.box(9.6, 0.24, 12.0).move(0, TRAP_Y, 33.8), (0.30, 0.30, 0.34), "box")
    for sx in (-1, 1):
        B("iron", mf.cylinder(1.5, 4.6, 16).rotate(z=90).move(sx * 9.4 + 2.3, TRAP_Y + 2.0, 40.5), (0.66, 0.30, 0.22), "mesh")
        for q in (-2.3, 0.0, 2.3):
            B("iron", mf.torus(1.62, 0.13, 18, 4).rotate(z=90).move(sx * 9.4 + q, TRAP_Y + 2.0, 40.5), STEEL)
        B("iron", mf.box(5.4, 0.8, 2.6).move(sx * 9.4, TRAP_Y, 40.5), BLACK, "box"); cable((sx * 9.4, TRAP_Y + 3.4, 40.5), (sx * 4.9, 1.3, 40.6), 0.0, 0.07, 2)
        for z in (27.2, 40.4):                                             # guide rails up the shaft
            B("iron", beam((sx * 5.25, TRAP_Y, z), (sx * 5.25, STAGE_Y - 0.1, z), 0.3), (0.80, 0.66, 0.18), "box")
    # stores: old props under dust sheets, flats, hampers, a harp in the pit, a row of music stands
    for (x, z, w, h, d) in ((-18.5, 20, 3.2, 2.4, 2.4), (-19.6, 26, 2.4, 3.4, 2.0), (-18.0, 34, 3.6, 1.8, 2.6), (19.0, 20, 3.0, 2.0, 3.0), (18.2, 28.5, 3.4, 2.8, 2.2), (-19.0, 49, 3.0, 2.6, 3.0), (17.2, 34.6, 2.2, 1.6, 2.2)):
        crate(x, TRAP_Y, z, w, h, d, float(r.uniform(-14, 14)), (0.62, 0.50, 0.42) if r.random() < 0.6 else (0.45, 0.55, 0.52))
    for k in range(7):
        x = -12.0 + 4.0 * k
        if abs(x) < 6.2:
            continue
        for z in (0.6, 3.4):
            B("iron", beam((x, TRAP_Y, z), (x, TRAP_Y + 1.2, z), 0.06), STEEL); B("iron", mf.box(0.8, 0.5, 0.05).rotate(x=-30).move(x, TRAP_Y + 1.15, z), (0.32, 0.32, 0.36))
            glow(mf.box(0.42, 0.05, 0.05).move(x, TRAP_Y + 1.62, z - 0.2), AMBER) if (k + int(z)) % 3 == 0 else None
            B("wood", mf.box(0.6, 0.5, 0.6).rotate(y=float(r.uniform(0, 60))).move(x + 0.2, TRAP_Y, z + 1.0), (0.6, 0.4, 0.3), "box")
    lamp((-10.5, TRAP_Y + 2.0, 2.0), AMBER, 10.0, 11.0); lamp((11.0, TRAP_Y + 2.0, 2.0), AMBER, 8.0, 10.0)
    hx, hz = 12.2, 8.6                                                     # the harp
    B("gilt", mf.tube([(hx, TRAP_Y + 0.3, hz), (hx + 0.2, TRAP_Y + 3.8, hz), (hx - 0.7, TRAP_Y + 4.2, hz), (hx - 1.5, TRAP_Y + 3.5, hz), (hx - 2.2, TRAP_Y + 3.3, hz), (hx - 2.0, TRAP_Y + 1.6, hz), (hx, TRAP_Y + 0.3, hz)], 0.17, 6), GOLD)
    for k in range(9):
        q = k / 9; B("iron", beam((hx - 0.2 - 1.8 * q, TRAP_Y + 0.6 + 1.1 * q, hz), (hx - 0.2 - 1.9 * q, TRAP_Y + 4.0 - 0.6 * q, hz), 0.03), (1.0, 0.95, 0.8))
    for (x, z, rr) in ((-11.0, 9.0, 0.95), (-8.4, 9.6, 0.8), (-13.0, 6.6, 0.75)):   # timpani
        B("gilt", mf.lathe([(0.15, 0.2), (rr * 0.8, 0.6), (rr, 1.2)], 14).move(x, TRAP_Y, z), (1.0, 0.72, 0.5)); B("plaster", mf.disc(rr, 14).move(x, TRAP_Y + 1.21, z), (0.62, 0.55, 0.48)); s.box_collider((x, TRAP_Y + 0.6, z), (rr * 1.7, 1.2, rr * 1.7), name="metal_drum")
    for (x, z, col) in ((-24.6, 16.5, AMBER), (24.6, 17.5, AMBER), (-24.6, 35.0, AMBER), (24.6, 33.0, AMBER), (-14.6, 4.6, AMBER), (14.6, 5.0, AMBER), (-9.0, 55.6, RED), (9.0, 55.6, RED)):
        n_ = np.array([-np.sign(x), 0, 0]) if z < 50 else np.array([0, 0, -1.0]); c = np.array([x, TRAP_Y + 5.6 if abs(x) < 20 else TRAP_Y + 6.0, z]) + n_ * 0.2
        glow(mf.box(0.3 if n_[0] else 0.8, 0.45, 0.8 if n_[0] else 0.3).move(*c), col); lamp(c + n_ * 1.5 - [0, 0.3, 0], col, 24.0, 16.0)
    puddle(3.0, TRAP_Y, 17.5, 3.4, 2.2, 5); puddle(-4.0, TRAP_Y, 7.0, 2.4, 2.0, 6); puddle(-9.0, TRAP_Y, 34.5, 2.6, 2.0, 7)
    for (x, z) in ((-24.4, 26.0), (-24.4, 44.0)):
        B("iron", mf.box(0.4, 2.6, 1.6).move(x, TRAP_Y + 1.2, z), (0.45, 0.52, 0.50), "box"); lamp((x + 1.6, TRAP_Y + 3.0, z), ACID, 9.0, 11.0); glow(mf.box(0.1, 0.3, 1.0).move(x + 0.26, TRAP_Y + 3.2, z), ACID)
    lamp((24.0, TRAP_Y + 4.0, 45.0), AMBER, 14.0, 14.0); bulb((24.0, TRAP_Y + 5.0, 45.0), True)
    for z in (17.0, 31.5, 48.0):                                           # pipes under the ceiling
        cable((-24.5, 0.6, z), (24.5, 0.6, z), 0.0, 0.16, 1, (0.55, 0.50, 0.46))


# =============================================================================================== green room corridor (west), workshop (east)
def arch_neon(x, z, w, h, color, along="z", y0=STAGE_Y):
    """A bright tube round the corridor: the green-room line reads as a string of these."""
    pts = [(-w / 2, 0.2), (-w / 2, h * 0.72), (-w * 0.36, h * 0.94), (-w * 0.2, h), (w * 0.2, h), (w * 0.36, h * 0.94), (w / 2, h * 0.72), (w / 2, 0.2)]
    P_ = [(x + a, y0 + b, z) if along == "z" else (x, y0 + b, z + a) for a, b in pts]
    glow(mf.tube(P_, 0.13, 5), color)
    Q = [(x + a * 1.035, y0 + b + 0.1, z) if along == "z" else (x, y0 + b + 0.1, z + a * 1.035) for a, b in pts]
    B("iron", mf.tube(Q, 0.24, 4).move(*((0, 0, 0.22) if along == "z" else (0.22, 0, 0))), BLACK)
    for t in (-0.32, 0.32):
        lamp((x + t * w, y0 + h * 0.62, z) if along == "z" else (x, y0 + h * 0.62, z + t * w), color, 12.0, 13.0)


def build_west_strip():
    r = np.random.default_rng(29)
    # dressing rooms: open alcoves along the outer wall, a lamp-ringed mirror in each
    zs = [-46.0, -38.5, -20.5, -13.0, 5.5, 13.0, 20.5, 28.5, 37.0]
    for k, z in enumerate(zs + [45.5]):
        B("plaster", mf.box(7.2, 7.4, 0.35).move(-51.3, STAGE_Y, z), (0.62, 0.74, 0.68) if k % 2 else (0.86, 0.58, 0.56), "box"); B("wood", mf.box(7.4, 0.3, 0.55).move(-51.3, STAGE_Y + 7.4, z), (0.6, 0.45, 0.36))
    for k, (z0, z1) in enumerate(((-46.0, -38.5), (-20.5, -13.0), (5.5, 13.0), (13.0, 20.5), (20.5, 28.5), (28.5, 37.0), (37.0, 45.5))):
        z = (z0 + z1) / 2; x = SX * -1 + 0.72; y = STAGE_Y; lit = k != 4
        B("iron", mf.box(0.12, 2.2, 3.4).move(x + 0.10, y + 1.35, z), (0.55, 0.62, 0.68)); B("wood", mf.box(1.0, 0.16, 4.6).move(x + 0.55, y + 0.95, z), (0.75, 0.5, 0.38), "box")
        for q in range(16):                                                # bulbs round the mirror
            t = q / 16 * 11.2
            if t < 3.4: p = (0, 3.55, -1.7 + t)
            elif t < 5.6: p = (0, 3.55 - (t - 3.4), 1.7)
            elif t < 9.0: p = (0, 1.35, 1.7 - (t - 5.6))
            else: p = (0, 1.35 + (t - 9.0), -1.7)
            bulb((x + 0.26, y + p[1], z + p[2]), lit and (q * 5 + k) % 7 != 0, r=0.13)
        if lit:
            lamp((x + 1.5, y + 2.8, z), HOT, 17.0, 13.0)
        B("velvet", mf.cylinder(0.42, 0.55, 9).move(x + 2.0, y, z + 0.6), "#c2185b", "bbox")
        B("iron", beam((x + 1.2, y + 2.3, z1 - 0.9), (x + 5.0, y + 2.3, z1 - 0.9), 0.07), STEEL)       # costume rail
        for q in range(8):
            t = ["#c2185b", "#1fa39a", "#e9c46a", "#6a2a8c", "#e9dcc4", "#d98e2b", "#8e1245", "#2a4a8c"][(q * 3 + k) % 8]
            B("velvet", mf.extrude_xy([(-0.12, 0), (0.42, 0), (0.34, 1.2), (0.42, 2.0), (-0.12, 2.0)], 0.16).rotate(y=90 + float(r.uniform(-15, 15))).move(x + 1.4 + 0.48 * q, y + 0.2, z1 - 0.8), rgb(t) * (0.9 + 0.3 * r.random()))
        decal((x - 0.0 + 0.06, y + 5.6, z), (1, 0, 0), 2.0, (k * 3) % 8)
    for z in (-34.0, -20.0, -6.0, 8.0):
        arch_neon(-41.6, z, 10.4, 9.9, MAGENTA)
    for z in (34.0, 46.0):
        arch_neon(-36.0, z, 10.4, 9.9, MAGENTA)
    for (y, x, rr) in ((11.7, -37.2, 0.22), (11.4, -37.9, 0.14), (11.8, -46.4, 0.28)):
        cable((x, y, -48.0), (x, y, 13.0), 0.0, rr, 1, (0.60, 0.55, 0.50))
    for k, z in enumerate((-43.0, -31.0, -25.5, 1.2, 10.0)):                # inner wall: posters
        decal((-36.02, 5.4, z), (-1, 0, 0), 3.0, (k * 3 + 1) % 8, spin=float(r.uniform(-5, 5)))
    decal((-36.02, 5.0, -37.0), (-1, 0, 0), 3.6, "heart"); decal((-26.02, 5.6, 37.0), (-1, 0, 0), 4.2, "crown"); decal((-26.02, 5.4, 45.5), (-1, 0, 0), 3.6, "drips")
    crate(-29.4, STAGE_Y, 51.0, 2.6, 1.6, 2.0, 12); crate(-29.0, STAGE_Y, 47.4, 1.6, 1.1, 1.6, 40); crate(-48.6, STAGE_Y, -56.5, 2.8, 1.4, 1.8, 8); crate(-50.6, STAGE_Y, -66.5, 2.2, 2.0, 2.2, -12)
    B("velvet", mf.box(5.2, 0.6, 1.8).move(-48.0, STAGE_Y + 0.25, -8.0), "#1f8f88", "box"); B("velvet", mf.box(5.2, 1.3, 0.5).move(-48.0, STAGE_Y + 0.4, -8.9), "#1f8f88", "box")
    for sx in (-1, 1):
        B("velvet", mf.box(0.55, 1.0, 1.8).move(-48.0 + sx * 2.6, STAGE_Y + 0.25, -8.0), "#1f8f88")
    puddle(-41.0, STAGE_Y, -21.0, 2.6, 3.8, 11); puddle(-39.6, STAGE_Y, 4.0, 1.8, 2.8, 12)
    for (x, z) in ((-33.5, 24.0), (-33.0, 41.0), (-46.0, 32.0)):           # the passage from the wings to the dressing rooms
        bulb((x, 10.6, z), True, r=0.28); lamp((x, 8.4, z), HOT, 24.0, 16.0)
    lamp((-41.0, 8.0, 52.0), AMBER, 14.0, 14.0); bulb((-41.0, 11.6, 52.0), True, r=0.3); lamp((-42.0, 8.0, -62.0), AMBER, 16.0, 15.0); bulb((-42.0, 11.8, -62.0), True, r=0.3)


def build_east_strip():
    r = np.random.default_rng(37)
    for z in (-34.0, -20.0, -6.0, 8.0):
        arch_neon(43.0, z, 11.4, 9.9, MAGENTA)
    # giant papier-mache hand and head from some old show, scenery flats, benches, the paint frame
    big_hand(50.4, STAGE_Y, -12.0, 1.0); big_eye(50.6, STAGE_Y, -24.6)
    for k, (z, t) in enumerate(((-46.0, "#1fa39a"), (-44.6, "#d98e2b"), (12.4, "#c2185b"), (11.0, "#e9dcc4"), (33.0, "#2a4a8c"), (34.4, "#d98e2b"))):
        M = translate(36.9 if z < 14 else 27.0, STAGE_Y, z) @ rot_y(90) @ rot_x(-11)
        m = mf.box(5.0, 7.2 - 0.5 * (k % 3), 0.14).transform(M); B("plaster", m, rgb(t) * 1.2, "box")
        for q in (-2.3, 0, 2.3):
            B("wood", mf.box(0.14, 6.6, 0.12).move(q, 0, -0.13).transform(M), (0.7, 0.55, 0.42))
    for (x, z, yaw) in ((50.5, 2.0, 0), (50.8, 12.0, 0)):
        B("boards", mf.box(2.0, 0.18, 6.0).move(x, STAGE_Y + 1.0, z), (1.0, 0.85, 0.66), "box")
        for a in (-0.8, 0.8):
            for b in (-2.7, 2.7):
                B("wood", mf.box(0.2, 1.0, 0.2).move(x + a, STAGE_Y, z + b), (0.75, 0.55, 0.42))
        for q in range(6):
            B("iron", mf.cylinder(0.20, 0.36, 8).move(x + float(r.uniform(-0.6, 0.6)), STAGE_Y + 1.18, z - 2.3 + 0.85 * q), rgb(["#c2185b", "#1fa39a", "#e9c46a", "#e9dcc4", "#a6ff2e", "#2a4a8c"][q]))
        B("iron", beam((x, 9.0, z), (x, 12.4, z), 0.05), BLACK); B("iron", mf.cone(0.8, 0.6, 10).move(x, 8.6, z), (0.35, 0.55, 0.45)); bulb((x, 8.6, z), True, r=0.22); lamp((x, 7.9, z), AMBER, 22.0, 13.0)
    for (x, z, a, b, c, w) in ((51.0, -44.5, 3.0, 2.4, 2.4, 5), (51.6, -47.0, 2.0, 1.4, 1.8, -20), (34.0, 52.0, 3.0, 2.2, 2.2, 10), (51.6, 35.0, 2.6, 2.6, 2.6, 0), (51.2, 38.4, 2.2, 1.5, 2.2, 24), (48.6, -57.0, 2.6, 1.6, 2.2, -10), (51.0, -68.0, 3.0, 2.8, 2.6, 6)):
        crate(x, STAGE_Y, z, a, b, c, w, (0.80, 0.62, 0.42))
    for sz in (39.6, 50.4):                                                # rails round the ramp
        for h in (0.55, 1.1):
            B("iron", beam((29.0, STAGE_Y + h, sz), (44.0, STAGE_Y + h, sz), 0.09), (0.80, 0.66, 0.18))
        for x in np.arange(29.0, 44.5, 3.0):
            B("iron", beam((x, STAGE_Y, sz), (x, STAGE_Y + 1.1, sz), 0.10), (0.80, 0.66, 0.18))
        s.box_collider((36.5, STAGE_Y + 0.55, sz), (15.2, 1.1, 0.14), name="metal_rail")
    for (y, x, rr) in ((11.6, 38.0, 0.26), (11.9, 49.8, 0.34)):
        cable((x, y, -48.0), (x, y, 13.0), 0.0, rr, 1, (0.60, 0.55, 0.50))
    decal((36.02, 5.2, -26.0), (1, 0, 0), 4.0, "chevron"); decal((36.02, 5.2, -38.5), (1, 0, 0), 3.0, "sun"); decal((36.02, 5.6, 1.6), (1, 0, 0), 3.0, "moonwave"); decal((26.02, 5.4, 35.0), (1, 0, 0), 3.6, "eyes")
    lamp((43.0, 8.6, 52.0), AMBER, 16.0, 14.0); bulb((43.0, 11.6, 52.0), True, r=0.3); lamp((42.0, 8.0, -62.0), AMBER, 16.0, 15.0); bulb((42.0, 11.8, -62.0), True, r=0.3)
    lamp((33.0, 7.0, 30.0), HOT, 32.0, 18.0); lamp((30.0, 8.4, 21.0), HOT, 22.0, 15.0); bulb((30.0, 10.6, 21.0), True, r=0.26); bulb((33.0, 10.0, 30.0), True, r=0.26)
    puddle(43.0, STAGE_Y, -33.0, 3.0, 4.4, 13); puddle(41.5, STAGE_Y, 14.0, 2.2, 2.6, 14)


def big_hand(x, y, z, k):
    """A five-metre papier-mache hand, palm up, thumb broken off: cover, and something to hide behind."""
    c = (1.05, 0.72, 0.62); M = translate(x, y, z) @ rot_y(-70)
    B("plaster", mf.box(3.4, 1.3, 3.2, 0.3).transform(M), c, "mesh")
    for q, (L, b) in enumerate(((2.6, 24), (3.1, 32), (2.9, 40), (2.1, 30))):
        X_ = -1.25 + 0.84 * q; p = [(X_, 0.75, 1.4), (X_, 0.95, 1.4 + L * 0.45), (X_, 0.95 + L * 0.45 * math.sin(math.radians(b)), 1.4 + L * 0.8), (X_, 0.95 + L * 0.9 * math.sin(math.radians(b + 16)), 1.4 + L * 1.0)]
        m = mf.tube(p, 0.40, 8); B("plaster", m.transform(M), c, "mesh"); e = (M @ np.array([*p[-1], 1]))[:3]; B("plaster", mf.sphere(0.40, 8, 5).move(*e), "#c2185b")
    B("plaster", mf.tube([(1.5, 0.7, -0.6), (2.5, 1.0, 0.2)], 0.45, 8).transform(M), c, "mesh")
    B("iron", mf.cylinder(0.55, 1.4, 8).rotate(x=90).move(0, 0.7, -2.9).transform(M), RUSTY)


def big_eye(x, y, z):
    M = translate(x, y + 1.7, z) @ rot_y(-105) @ rot_x(-18)
    B("plaster", mf.sphere(1.75, 18, 10).transform(M), (1.15, 1.10, 1.02), "mesh"); B("iron", mf.lathe([(1.0, 0), (0.7, 0.18), (0.0, 0.26)], 16).rotate(x=90).move(0, 0, 1.45).transform(M), TEAL); B("iron", mf.lathe([(0.45, 0), (0.0, 0.12)], 12).rotate(x=90).move(0, 0, 1.68).transform(M), BLACK)
    B("wood", mf.box(2.2, 0.5, 2.2).move(x, y, z), (0.6, 0.45, 0.35), "box")


# =============================================================================================== foyer
def build_foyer_art():
    r = np.random.default_rng(41)
    for x in (-23.5, -8.2, 8.2, 23.5):                                     # columns hold the front of the bridge
        z = -55.0 if abs(x) < 10 else -59.0
        B("plaster", mf.lathe([(0.75, 0), (0.75, 0.5), (0.52, 0.8), (0.48, 8.0), (0.85, 9.0), (0.85, 9.4)], 12).move(x, STAGE_Y, z), (0.95, 0.66, 0.60)); s.box_collider((x, STAGE_Y + 4.7, z), (1.1, 9.4, 1.1), name="stone_column")
    p = [(-FX, B1 + 0.0, -54.2), (-24.0, B1 + 0.0, -54.2)]
    for (a, b) in (((-7.8, -54.25), (7.8, -54.25)), ((-30, -58.65), (-24, -58.65)), ((24, -58.65), (30, -58.65)), ((-24.0, -58.6), (-24.0, -54.2 - 4.4)), ):
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        if L < 0.5:
            continue
        B("gilt", beam((a[0], B1 + 1.05, a[1]), (b[0], B1 + 1.05, b[1]), 0.22), GOLD); n = max(2, int(L / 0.9))
        for k in range(n + 1):
            q = k / n; B("gilt", mf.lathe([(0.11, 0), (0.05, 0.3), (0.13, 0.55), (0.05, 0.95)], 5).move(a[0] + (b[0] - a[0]) * q, B1, a[1] + (b[1] - a[1]) * q), GOLD)
    for sx in (-1, 1):                                                     # outer stair rails
        cable((sx * 8.0, STAGE_Y + 1.1, -58.6), (sx * 24.0, B1 + 1.1, -58.6), 0.0, 0.10, 1, GOLD)
        for k in range(9):
            q = k / 8; B("gilt", beam((sx * (8 + 16 * q), STAGE_Y + 10 * q, -58.6), (sx * (8 + 16 * q), STAGE_Y + 10 * q + 1.1, -58.6), 0.09), GOLD)
    # crush bar on the bridge, shattered mirror wall, bottles
    for sx in (-1, 1):
        B("wood", mf.box(7.0, 1.1, 1.0).move(sx * 13.5, B1, -51.6), (0.62, 0.36, 0.28), "box"); B("gilt", mf.box(7.2, 0.14, 1.2).move(sx * 13.5, B1 + 1.1, -51.6), GOLD)
        for q in range(9):
            if r.random() < 0.75:
                B("iron", mf.cylinder(0.10, 0.42, 6, True, 0.05).move(sx * 13.5 - 3.0 + 0.75 * q, B1 + 1.24, -51.7), rgb(["#1fa39a", "#a6ff2e", "#d98e2b", "#c2185b"][q % 4]))
        B("gilt", mf.box(6.0, 0.25, 0.2).move(sx * 13.5, B1 + 6.2, -50.2), GOLD); decal((sx * 13.5, B1 + 4.2, -50.1), (0, 0, -1), 3.4, 3 if sx < 0 else 6)
        lamp((sx * 13.5, B1 + 4.0, -53.0), AMBER, 16.0, 13.0); bulb((sx * 13.5, B1 + 7.4, -52.4), True, r=0.28)
    # the foyer's own chandelier fell too; only its hook and three lamps are left
    for (x, z) in ((-15.0, -65.0), (4.0, -66.5)):
        cable((x, FROOF - 0.6, z), (x, 15.4, z), 0.0, 0.07, 1); B("gilt", mf.torus(1.6, 0.10, 16, 5).move(x, 15.2, z), GOLD)
        for k in range(8):
            a = k * math.pi / 4; bulb((x + 1.6 * math.cos(a), 15.5, z + 1.6 * math.sin(a)), (k + int(abs(x))) % 4 != 0, r=0.19)
        lamp((x, 14.6, z), AMBER, 42.0, 18.0)
    B("wood", mf.cylinder(1.9, 2.9, 8).move(-24.6, STAGE_Y, -71.2), (0.62, 0.36, 0.28), "mesh"); B("gilt", mf.lathe([(2.3, 0), (2.3, 0.3), (1.2, 1.0), (0.2, 1.5)], 8).move(-24.6, STAGE_Y + 2.9, -71.2), GOLD)   # box office
    glow(mf.box(1.0, 0.8, 0.1).rotate(y=70).move(-22.8, STAGE_Y + 1.5, -70.6), AMBER); lamp((-21.7, STAGE_Y + 2.2, -70.2), AMBER, 10.0, 10.0)
    for k, x in enumerate((-27.0, -22.4, 22.4, 27.0)):
        decal((x, 6.0, -50.1), (0, 0, -1), 3.2, (2 * k + 1) % 8, spin=float(r.uniform(-4, 4)))
    for (x, z) in ((10.5, -69.0), (13.4, -66.6), (12.0, -71.2)):
        B("gilt", mf.lathe([(0.32, 0), (0.05, 0.1), (0.05, 1.0), (0.12, 1.1)], 7).move(x, STAGE_Y, z), GOLD)
    cable((10.5, 3.0, -69.0), (13.4, 3.0, -66.6), 0.3, 0.07, 6, "#a01838")
    rubble(13.0, STAGE_Y, -61.0, 26, 4.0, 5); rubble(-6.0, STAGE_Y, -70.0, 8, 2.0, 6)
    puddle(12.6, STAGE_Y, -62.4, 4.2, 3.0, 21); puddle(-13.0, STAGE_Y, -68.0, 2.6, 1.6, 22)
    a = np.linspace(0, 2 * math.pi, 40)
    fld = ragged(13.0, -61.0, 9.0, 7.5, 71, 0.16, 5.0)
    for k, t in enumerate(a[:-1]):
        lo, hi = 0.5, 1.7
        for _i in range(16):
            mid = (lo + hi) / 2; lo, hi = (lo, mid) if float(fld(np.array(13 + 9 * mid * math.cos(t)), np.array(-61 + 7.5 * mid * math.sin(t)))) > 0 else (mid, hi)
        x, z = 13 + 9 * hi * math.cos(t), -61 + 7.5 * hi * math.sin(t)
        if r.random() < 0.6:
            glow(cinder(float(r.uniform(0.3, 1.1))).rotate(y=math.degrees(-t) + 90).move(x, FROOF - 0.05, z), "#ff5a14" if k % 3 else "#ffb030", float(r.uniform(0.6, 1.0)))
        if k % 13 == 0:
            lamp((x, FROOF - 1.6, z), EMBER, 8.0, 11.0); lamp((x, FROOF + 1.0, z), EMBER, 7.0, 9.0)
    # posters outside the doors, seen as you fly in
    for k, x in enumerate((-24.6, -8.0, 8.0, 24.6)):
        B("gilt", mf.box(3.6, 4.6, 0.25).move(x, 4.2, FZ0 - 0.12), (0.9, 0.8, 0.65)); decal((x, 6.5, FZ0 - 0.26), (0, 0, -1), 3.1, (k * 2) % 8, spin=float(r.uniform(-3, 3)))
        bulb((x, 9.1, FZ0 - 0.7), k != 2, r=0.22)
        if k != 2:
            lamp((x, 8.6, FZ0 - 1.6), AMBER, 13.0, 11.0)


# =============================================================================================== street, yard, roofs
def build_street_art():
    r = np.random.default_rng(43)
    # marquee: a wide canopy of bulbs over the steps; no words on it, half its lamps dead
    y0 = 11.6
    B("iron", mf.box(31.0, 1.8, 6.6).move(0, y0, FZ0 - 3.9), (0.42, 0.10, 0.14), "box"); B("gilt", mf.box(31.6, 0.25, 7.0).move(0, y0 + 1.8, FZ0 - 3.9), GOLD); B("gilt", mf.box(31.4, 0.2, 6.9).move(0, y0 - 0.1, FZ0 - 3.9), GOLD)
    for k in range(32):
        x = -15.1 + 30.2 * k / 31
        for (yy, zz) in ((y0 + 0.12, FZ0 - 7.32), (y0 + 1.66, FZ0 - 7.32)):
            bulb((x, yy, zz), (k * 7 + int(yy * 3)) % 9 not in (0, 4), r=0.15)
    for (x, c) in ((-10.4, MAGENTA), (-5.2, ACID), (0.0, "#ffd257"), (5.2, ACID), (10.4, MAGENTA)):    # a row of neon signs without a word
        glow(ring_xy(mf.torus(0.52, 0.07, 16, 4)).move(x, y0 + 0.9, FZ0 - 7.36), c); glow(mf.extrude_xy([(-0.05, 0.28), (0.24, 0.0), (0.05, 0.0), (0.05, -0.28), (-0.24, 0.0), (-0.05, 0.0)], 0.05).move(x, y0 + 0.9, FZ0 - 7.36), c)
    for k in range(6):
        for j in range(2):
            x, z = -12.5 + 5.0 * k, FZ0 - 2.4 - 3.0 * j; bulb((x, y0 - 0.2, z), (k + j) % 4 != 3, r=0.2)
    for x in (-10.0, 0.0, 10.0):
        lamp((x, y0 - 0.8, FZ0 - 4.0), AMBER, 40.0, 17.0); lamp((x, y0 + 0.9, FZ0 - 9.6), AMBER, 14.0, 12.0)
    for x in (-13.0, 13.0):
        cable((x, y0 + 1.8, FZ0 - 6.8), (x, y0 + 7.0, FZ0 - 0.2), 0, 0.08, 1)
    # upright blade sign and the big star on the roof: the hall's face from the street
    B("iron", mf.box(0.7, 13.0, 2.6).move(-27.4, 10.0, FZ0 - 1.9), (0.42, 0.10, 0.14), "box")
    for sx in (-1, 1):
        for k in range(7):
            glow(mf.extrude_xy([(-0.9, 0.0), (0.0, 0.75), (0.9, 0.0), (0.9, 0.35), (0.0, 1.1), (-0.9, 0.35)], 0.08).rotate(y=90).move(-27.4 + sx * 0.42, 10.9 + 1.65 * k, FZ0 - 1.9), MAGENTA if k % 2 else "#ffd257")
        lamp((-27.4 + sx * 2.0, 16.0, FZ0 - 2.4), MAGENTA, 16.0, 13.0)
    sc = np.array([14.0, 30.6, -72.6])
    pts = [((6.0 if k % 2 == 0 else 2.7) * math.sin(math.pi * k / 5), (6.0 if k % 2 == 0 else 2.7) * math.cos(math.pi * k / 5)) for k in range(10)]
    for (sc_, col) in ((1.0, "#ffd257"), (0.80, MAGENTA)):
        for k in range(10):
            a, b = pts[k], pts[(k + 1) % 10]
            if sc_ == 1.0 and k == 6:
                continue
            glow(mf.beam((sc[0] + a[0] * sc_, sc[1] + a[1] * sc_, sc[2] - 0.3), (sc[0] + b[0] * sc_, sc[1] + b[1] * sc_, sc[2] - 0.3), 0.20), col)
    for k in range(10):
        a, b = pts[k], pts[(k + 1) % 10]; B("iron", beam((sc[0] + a[0], sc[1] + a[1], sc[2]), (sc[0] + b[0], sc[1] + b[1], sc[2]), 0.3), BLACK)
    for x in (-3.4, 0.0, 3.4):
        B("iron", beam((sc[0] + x, FROOF, sc[2] + 0.2), (sc[0] + x, sc[1] - (4.4 if x else 2.7), sc[2] + 0.2), 0.3), STEEL, "box"); B("iron", beam((sc[0] + x, FROOF, sc[2] + 5.0), (sc[0] + x, sc[1] + 0.5, sc[2] + 0.3), 0.18), STEEL)
    lamp(sc + [0, 0, -4], "#ffd257", 60.0, 24.0); lamp(sc + [0, -3, 5], MAGENTA, 24.0, 18.0)
    # street lamps, wreckage, the fire engine
    posts = [(-36, -92), (-12, -92), (14, -92), (38, -92), (68, -72), (68, -38), (68, -4), (68, 30), (68, 64), (-68, -72), (-68, -38), (-68, -4), (-68, 30), (-68, 64), (-40, 91), (40, 91)]
    for k, (x, z) in enumerate(posts):
        d = unit(np.array([-np.sign(x) if abs(x) > 60 else 0.0, 0, 0 if abs(x) > 60 else (1.0 if z < 0 else -1.0)])); lit = k not in (3, 7, 12)
        B("iron", mf.lathe([(0.30, 0), (0.30, 0.8), (0.13, 1.1), (0.10, 9.2)], 7).move(x, 0, z), BLACK, "bbox"); q = np.array([x, 9.2, z]) + d * 2.2
        B("iron", beam((x, 9.0, z), q + [0, 0.35, 0], 0.13), BLACK); B("iron", mf.box(0.7, 0.22, 0.7).move(q[0], q[1] + 0.12, q[2]), BLACK)
        B("glow", mf.box(0.52, 0.14, 0.52).move(q[0], q[1], q[2]), rgb(MOONW) * 1.15 if lit else DEADBULB)
        if lit:
            lamp(q - [0, 0.4, 0], MOONW, 62.0, 21.0)
    fire_engine(33.0, -84.5, 101)
    car(-60.5, -18.0, 4, "#1f8f88"); car(61.0, 14.0, 183, "#8e1245"); car(-34.0, -88.0, 96, "#c98a2c"); car(60.5, -52.0, 172, "#3c4a66")
    for (x, z, yaw) in ((-6.0, -84.0, 8), (-10.5, -83.2, -14), (21.0, -82.4, 30), (62.0, 41.0, 80), (-62.0, 22.0, 100)):   # barriers
        M = translate(x, 0, z) @ rot_y(yaw)
        for q in (0.45, 0.95):
            B("iron", mf.box(3.4, 0.3, 0.1).move(0, q, 0).transform(M), (1.2, 0.45, 0.25) if q > 0.6 else (1.2, 1.12, 1.0), "box")
        for q in (-1.4, 1.4):
            B("iron", mf.box(0.12, 1.3, 0.7).move(q, 0, 0).transform(M), STEEL)
    # what the crews dragged out: a heap of burnt seats and timber by the steps, hoses, a harp of rafters
    rubble(-19.0, 0, -84.0, 30, 3.6, 9); rubble(56.8, 0, -28.0, 16, 2.4, 10); rubble(-57.6, 0, 46.0, 16, 2.0, 11)
    hose = mf.catmull_rom([(28.0, 0.12, -83.0), (22.0, 0.12, -86.0), (15.0, 0.12, -84.0), (8.0, 0.12, -86.5), (3.0, 0.12, -82.6), (2.2, 0.12, -80.6)], 7)
    B("iron", mf.tube([tuple(q) for q in hose], 0.12, 5), (0.95, 0.85, 0.60))
    for k, (x, z, a, b) in enumerate(((8, -85.5, 4.6, 2.6), (-27, -82, 3.4, 2.0), (63, -20, 3.0, 5.4), (62, 44, 2.6, 4.6), (-63, -46, 3.0, 5.0), (-61.5, 8, 2.4, 4.2), (-22, 84, 5.0, 2.8), (26, 80, 4.4, 2.6), (63, 82, 3.0, 3.0), (-63, -84, 3.2, 3.2))):
        puddle(x, 0.0, z, a, b, 30 + k)
    for k, z in enumerate((-60.0, -47.0, -16.5, 13.0, 46.0)):               # alley walls: gig posters and spray
        decal((-SX - 0.72, 4.6, z), (-1, 0, 0), 3.6, (3 * k + 2) % 8, spin=float(r.uniform(-4, 4))); decal((-SX - 0.72, 4.2, z + 4.4), (-1, 0, 0), 3.0, [12, 13, 14, 15, 13][k])
    for k, z in enumerate((-66.0, -48.0, -22.0, -8.0, 8.0, 40.0)):
        decal((SX + 0.72, 4.6, z), (1, 0, 0), 3.6, (3 * k) % 8, spin=float(r.uniform(-4, 4)))
        if k % 2:
            decal((SX + 0.72, 4.2, z + 4.4), (1, 0, 0), 3.2, [12, 15, 13][k // 2])
    for sx in (-1, 1):                                                     # fire escapes: a way up to the terraces from each alley
        z = 12.0 if sx < 0 else -14.0
        x = sx * (SX + 2.2)
        deck(min(x - 1.5, x + 1.5), max(x - 1.5, x + 1.5), 7.0, z - 4.0, z + 4.0, ("e" if sx > 0 else "w",)); ladder(x, 0.0, z + 3.6, 7.2)
        st = mf.wedge(2.0, 7.3, 8.6).rotate(y=180 if sx < 0 else 0)
        B("iron", mf.beam((sx * (SX + 1.9), 7.0, z - 3.6), (sx * (SX + 1.9), 14.0, z - 12.0), 1.6, 0.2), STEEL, "box"); lamp((x, 5.8, z), RED, 9.0, 10.0); glow(mf.box(0.3, 0.3, 0.3).move(x - sx * 1.2, 5.9, z), RED)
    # what stands on the kerb across the street
    for k in range(14):
        a = r.integers(0, 2) * 2 - 1; z = float(-86 + 12.4 * k); crate(float(a) * (BX - 1.6), 0, z, float(r.uniform(1.4, 2.6)), float(r.uniform(1.0, 1.9)), float(r.uniform(1.4, 2.6)), 0, (0.42, 0.50, 0.46), "iron", False)


def car(x, z, yaw, tint):
    M = translate(x, 0, z) @ rot_y(yaw); t = rgb(tint) * 1.1
    body = [(-2.4, 0.45), (2.4, 0.45), (2.45, 1.0), (1.5, 1.15), (0.9, 1.85), (-1.1, 1.85), (-1.8, 1.15), (-2.45, 1.05)]
    B("iron", mf.extrude_xy(body, 1.9).rotate(y=90).transform(M), t, "mesh")
    B("iron", mf.extrude_xy([(1.42, 1.18), (0.86, 1.75), (-1.05, 1.75), (-1.7, 1.18)], 1.94).rotate(y=90).transform(M), (0.10, 0.12, 0.16))
    for sx in (-1, 1):
        for q in (-1.5, 1.5):
            B("iron", mf.cylinder(0.42, 0.3, 10).rotate(z=90).move(sx * 0.98 + 0.15, 0.42, q).transform(M), BLACK)


def fire_engine(x, z, yaw):
    M = translate(x, 0, z) @ rot_y(yaw); red = (0.95, 0.12, 0.10)
    B("iron", mf.box(2.7, 2.0, 6.2, 0.08).move(0, 0.75, -1.3).transform(M), red, "bbox"); B("iron", mf.box(2.7, 2.5, 2.5, 0.12).move(0, 0.75, 3.2).transform(M), red, "bbox")
    B("iron", mf.box(2.5, 0.95, 0.1).move(0, 2.05, 4.46).transform(M), (0.10, 0.13, 0.18)); B("iron", mf.box(2.74, 0.9, 1.3).move(0, 2.05, 3.3).transform(M), (0.10, 0.13, 0.18))
    B("iron", mf.box(2.76, 0.26, 8.8).move(0, 1.35, 0.0).transform(M), (1.25, 1.2, 1.1)); B("iron", mf.box(2.8, 0.35, 0.3).move(0, 0.55, 4.5).transform(M), STEEL)
    for q in range(4):
        for sx in (-1, 1):
            B("iron", mf.box(0.06, 0.72, 1.2).move(sx * 1.36, 1.75, -3.6 + 1.5 * q).transform(M), (0.55, 0.55, 0.58))
    for sx in (-1, 1):
        for q in (-3.0, 2.9):
            B("iron", mf.cylinder(0.56, 0.4, 12).rotate(z=90).move(sx * 1.24 + 0.2, 0.56, q).transform(M), BLACK)
        B("iron", mf.beam((sx * 0.55, 3.05, -4.6), (sx * 0.55, 3.9, 4.6), 0.12).transform(M), (1.1, 1.08, 1.0))
        glow(mf.box(0.8, 0.3, 0.4).move(sx * 0.75, 3.26, 3.2).transform(M), "#3a7bff" if sx > 0 else RED); lamp((M @ np.array([sx * 2.4, 4.0, 3.2, 1]))[:3], "#3a7bff" if sx > 0 else RED, 26.0, 16.0)
    for q in range(12):
        t = q / 11; B("iron", mf.beam((-0.55, 3.05 + 0.85 * t, -4.6 + 9.2 * t), (0.55, 3.05 + 0.85 * t, -4.6 + 9.2 * t), 0.08).transform(M), (1.1, 1.08, 1.0))


def build_yard():
    r = np.random.default_rng(47)
    # canopy over the scene dock, a scenery lorry with its shutter up, bins, a stack of flats
    B("iron", mf.box(20.0, 0.4, 5.0).move(0, 16.2, TZ1 + 3.4), (0.45, 0.45, 0.48), "box")
    for x in (-9.4, 9.4):
        B("iron", beam((x, 16.3, TZ1 + 5.6), (x, 20.5, TZ1 + 1.0), 0.16), STEEL)
    for x in (-6.0, 0.0, 6.0):
        glow(mf.box(1.6, 0.14, 0.4).move(x, 16.05, TZ1 + 3.4), "#ffe2b0"); lamp((x, 15.4, TZ1 + 3.6), HOT, 46.0, 19.0)
    M = translate(-24.0, 0, 70.0) @ rot_y(62)
    B("iron", mf.box(3.0, 3.3, 7.6).move(0, 1.0, -0.8).transform(M), (0.85, 0.80, 0.72), "bbox"); B("iron", mf.box(2.8, 2.4, 2.2, 0.15).move(0, 0.8, 4.3).transform(M), "#1f8f88", "bbox"); B("iron", mf.box(2.6, 0.9, 0.1).move(0, 2.1, 5.42).transform(M), (0.10, 0.13, 0.18))
    for sx in (-1, 1):
        for q in (-3.0, 4.2):
            B("iron", mf.cylinder(0.55, 0.4, 12).rotate(z=90).move(sx * 1.35 + 0.2, 0.55, q).transform(M), BLACK)
        decal((M @ np.array([sx * 1.52, 2.7, -0.8, 1]))[:3], (M @ np.array([sx, 0, 0, 0]))[:3], 2.9, "bird" if sx > 0 else "sun")
    for (x, z, a, b, c, w) in ((16.0, 72.0, 3.4, 1.8, 2.2, 10), (17.2, 76.0, 2.6, 2.6, 2.6, -8), (24.0, 66.0, 4.6, 1.9, 2.2, 4), (-12.0, 78.0, 2.6, 1.5, 2.6, 30), (31.0, 78.0, 2.4, 2.4, 2.4, 14), (-37.0, 76.0, 3.6, 1.9, 2.2, -20), (6.0, 84.5, 2.6, 1.4, 1.9, 0)):
        crate(x, 0, z, a, b, c, w, (0.45, 0.60, 0.55) if a > 3 else (0.80, 0.62, 0.42), "iron" if a > 3 else "boards", a <= 3)
    for x in (-20.0, 20.0):
        B("iron", mf.box(0.5, 0.8, 0.5).move(x, 12.4, TZ1 + 0.4), BLACK); glow(mf.box(0.4, 0.3, 0.1).move(x, 12.5, TZ1 + 0.7), MOONW); lamp((x, 12.0, TZ1 + 1.6), MOONW, 40.0, 18.0)
    decal((-15.0, 6.4, TZ1 + 1.02), (0, 0, 1), 5.0, "heart"); decal((15.0, 6.0, TZ1 + 1.02), (0, 0, 1), 5.0, "crown"); decal((-21.0, 5.0, TZ1 + 1.02), (0, 0, 1), 3.0, "eyes"); decal((21.5, 5.0, TZ1 + 1.02), (0, 0, 1), 3.0, "dancer")
    rubble(-3.0, 0, 77.0, 14, 3.0, 12)


def build_facades():
    """Relief and painted walls outside: string courses, piers, blind arches, two giant faded murals, cornices on the neighbors."""
    st = (0.86, 0.80, 0.74)
    for y in (22.0, 40.0, 66.0):                                           # tower: bands and corner piers
        for sz in (15.4 if y > 36 else None, 57.2):
            if sz:
                B("plaster", mf.box(53.2, 1.0, 0.7).move(0, y, sz - (0 if sz > 50 else 4.2)), st)
        for sx in (-1, 1):
            if y > STRIP_ROOF:
                B("plaster", mf.box(0.7, 1.0, 45.6).move(sx * 26.2, y, 34.6), st)
    for sx in (-1, 1):
        for z in (12.4, 24.0 if sx > 0 else 26.0, 56.6):
            y0 = STRIP_ROOF if z < 50 else 0.0; B("brick", mf.box(1.0, TTOP - y0, 2.2).move(sx * 26.2, y0, z), (0.92, 0.84, 0.78))
        for x in (11.0, 25.4):
            B("brick", mf.box(2.2, TTOP, 1.0).move(sx * x, 0.0, 57.2), (0.92, 0.84, 0.78))
        for (x0, x1) in ((11.6, 24.8),):                                   # blind arches on the yard side
            for y in (24.0, 44.0):
                a = np.linspace(0, math.pi, 9); p = [(sx * 18.2 - 4.6, y, 57.25)] + [(sx * 18.2 - 4.6 * math.cos(t), y + 12 + 4.6 * math.sin(t), 57.25) for t in a] + [(sx * 18.2 + 4.6, y, 57.25)]
                B("plaster", mf.sweep([(-0.4, -0.3), (0.4, -0.3), (0.4, 0.3), (-0.4, 0.3)], p, True, False, up=(0, 0, 1), smooth=False), st)
    decal((0.0, 42.0, 57.0), (0, 0, 1), 19.0, "sun", tint=0.80, off=0.06); decal((0.0, 27.4, -50.62), (0, 0, -1), 0.01, "sun")
    decal((-15.0, 31.0, -50.6), (0, 0, -1), 15.0, "eyes", tint=0.80, off=0.06); decal((26.0, 28.0, 45.0), (1, 0, 0), 15.0, "hand", tint=0.85, off=0.08); decal((-26.0, 27.0, 47.4), (-1, 0, 0), 15.0, "bird", tint=0.85, off=0.08)
    for sx in (-1, 1):                                                     # hall flanks above the terraces
        for z in (-45.0, -32.0, -19.0, 5.0):
            B("brick", mf.box(0.9, EAVE - STRIP_ROOF - 0.6, 1.8).move(sx * 36.4, STRIP_ROOF, z), (0.92, 0.84, 0.78))
        B("plaster", mf.box(0.8, 1.1, 62.0).move(sx * 36.5, EAVE - 1.4, -19.5), st); B("plaster", mf.box(0.6, 0.6, 62.0).move(sx * 36.4, 24.6, -19.5), st)
        B("concrete", mf.box(0.9, 0.35, 131.0).move(sx * (SX - 0.35), STRIP_ROOF + 1.05, -9.5), st); B("brick", mf.box(0.35, 0.5, 131.0).move(sx * (SX + 0.1), 11.9, -9.5), (0.95, 0.9, 0.85))
        for z in np.arange(-70.0, 56.0, 9.7):
            if min(abs(z + 27) if sx < 0 else abs(z + 35), abs(z + 1) if sx < 0 else abs(z - 25)) > 6.0:
                B("brick", mf.box(0.6, 12.0, 1.3).move(sx * (SX + 0.2), 0, z), (0.92, 0.84, 0.78))
    B("plaster", mf.box(74.0, 1.0, 0.7).move(0, 24.0, -50.8), st)
    for (x, z, w, d, h) in NEIGHBORS:                                      # cornice, shop band and piers on the street side
        if h < 8:
            continue
        side = abs(x) > BX; f = np.array([-np.sign(x), 0, 0]) if side else np.array([0, 0, -np.sign(z)]); L = d if side else w; c = np.array([x, 0, z]) + f * (w / 2 if side else d / 2)
        M = frame(c, f)
        B("plaster", mf.box(L, 0.8, 1.0).move(0, h - 1.0, 0.3).transform(M), st); B("plaster", mf.box(L, 0.45, 0.5).move(0, 4.6, 0.15).transform(M), st)
        for q in range(max(1, int(L // 8))):
            xx = -L / 2 + (q + 0.5) * L / max(1, int(L // 8)); shut = (0.40, 0.46, 0.44) if (q + int(h)) % 3 else (0.50, 0.24, 0.22)
            B("iron", mf.box(5.2, 3.7, 0.24).move(xx, 0, 0.06).transform(M), shut); B("plaster", mf.box(0.8, 4.6, 0.4).move(xx + 3.4, 0, 0.1).transform(M), st)
            if (q + int(h)) % 2:
                B("velvet", mf.beam((xx - 2.6, 4.1, 0.2), (xx + 2.6, 4.1, 0.2), 0.05).transform(M), "#7a2038"); sh = mf.quad((xx - 2.7, 4.2, 0.2), (xx + 2.7, 4.2, 0.2), (xx + 2.7, 3.3, 1.9), (xx - 2.7, 3.3, 1.9)); B("velvet", sh.transform(M), ["#8a2440", "#23625f", "#a5702c"][(q + int(h)) % 3])
        if int(h * 7) % 2:
            decal((M @ np.array([0.8, 2.3, 0.32, 1]))[:3], f, 2.2, int(h * 5) % 8)


def build_roofs():
    r = np.random.default_rng(53)
    # terraces on the side strips: skylights, vents, ducts, a water tank; the way in at circle level
    for sx in (-1, 1):
        for z in ((-60.0, 28.0) if sx < 0 else (-22.0, 36.0)):
            B("iron", mf.box(5.0, 1.0, 7.0).move(sx * 46.0, STRIP_ROOF, z), (0.42, 0.44, 0.48), "box")
            m = mf.extrude_xy([(-2.4, 0), (2.4, 0), (0, 1.7)], 6.8).move(sx * 46.0, STRIP_ROOF + 1.0, z); B("iron", m, (0.30, 0.42, 0.50), "mesh")
            glow(mf.box(0.1, 0.1, 6.6).move(sx * 46.0, STRIP_ROOF + 2.7, z), AMBER, 0.8); lamp((sx * 46.0, STRIP_ROOF + 4.0, z), AMBER, 12.0, 12.0)
        for (x, z, h) in ((50.5, -8.0, 1.8), (41.0, -36.0, 2.4), (50.0, 14.0, 1.6), (40.5, 20.0, 2.8), (51.0, 48.0, 2.0), (34.5, 47.0, 1.8)):
            B("iron", mf.box(2.0, h, 2.0).move(sx * x, STRIP_ROOF, z), (0.60, 0.60, 0.62), "box"); B("iron", mf.box(2.4, 0.2, 2.4).move(sx * x, STRIP_ROOF + h, z), BLACK)
        p = [(sx * 38.5, STRIP_ROOF + 0.7, 26.0), (sx * 38.5, STRIP_ROOF + 0.7, 4.0), (sx * 38.5, STRIP_ROOF + 0.7, 4.0)]
        B("iron", mf.box(1.2, 1.0, 20.0).move(sx * 37.6, STRIP_ROOF + 0.2, -29.0), (0.66, 0.66, 0.68), "box")
        for z in (-14.6, 0.6):                                             # lamps either side of the circle doors
            q = np.array([sx * 36.4, STRIP_ROOF + 4.0, z]); bulb(q, True, r=0.25); lamp(q + [sx * 1.2, 0, 0], AMBER, 18.0, 14.0)
        rubble(sx * 44.0, STRIP_ROOF, -12.0 if sx < 0 else 10.0, 12, 3.2, 60 + sx)
    # burnt lip of the terrace holes
    for (cx, cz, seed) in ((-44.0, -20.0, 61), (44.0, 2.0, 63)):
        for k in range(22):
            t = 2 * math.pi * k / 22; x, z = cx + 7.2 * math.cos(t), cz + 9.2 * math.sin(t)
            if r.random() < 0.6:
                glow(cinder(float(r.uniform(0.3, 1.1))).rotate(y=math.degrees(-t) + 90).move(x, STRIP_ROOF - 0.3, z), "#ff5a14", float(r.uniform(0.6, 1.0)))
        lamp((cx, STRIP_ROOF - 1.8, cz + 8), EMBER, 9.0, 11.0); lamp((cx, STRIP_ROOF - 1.8, cz - 8), EMBER, 9.0, 11.0)
    # water tank on legs at the back of the west terrace: a lookout
    tx, tz = -47.0, 40.0
    for a in (-2.2, 2.2):
        for b in (-2.2, 2.2):
            B("iron", beam((tx + a, STRIP_ROOF, tz + b), (tx + a * 0.8, 21.0, tz + b * 0.8), 0.28), RUSTY, "box")
    B("boards", mf.cylinder(3.0, 4.6, 14).move(tx, 21.0, tz), (0.85, 0.62, 0.46), "mesh")
    for y in (21.6, 23.2, 24.8):
        B("iron", mf.torus(3.03, 0.09, 16, 4).move(tx, y, tz), BLACK)
    PERCH.append(("water tank", tx, 25.6, tz))
    # ridge line of the hall: vents and lightning rods; parapets
    for z in (-46.0, 8.0):
        B("iron", mf.lathe([(1.1, 0), (1.1, 1.4), (1.5, 1.6), (0.2, 2.8)], 10).move(0, RIDGE, z), (0.36, 0.48, 0.44), "mesh"); B("iron", beam((0, RIDGE + 2.6, z), (0, RIDGE + 5.4, z), 0.09), GOLD)
    for (x, z) in ((-22.0, -42.0), (22.5, 3.0), (23.0, -40.0)):
        y = RIDGE - (RIDGE - EAVE) * abs(x) / 36.0; B("brick", mf.box(2.2, 5.5, 2.2).move(x, y - 1.6, z), RAW, "box"); B("concrete", mf.box(2.6, 0.4, 2.6).move(x, y + 3.9, z), SOOT, "box")
    for (a, b) in (((-26, 11.6), (26, 11.6)), ((-26, 57.4), (26, 57.4)), ((-26.4, 11.6), (-26.4, 57.4)), ((26.4, 11.6), (26.4, 57.4))):
        L = math.hypot(b[0] - a[0], b[1] - a[1]); B("brick", mf.beam((a[0], TTOP + 1.2, a[1]), (b[0], TTOP + 1.2, b[1]), 0.6, 1.3), RAW, "box")
    B("iron", beam((22.0, TTOP + 0.6, 53.0), (22.0, TTOP + 9.0, 53.0), 0.22), STEEL); bulb((22.0, TTOP + 9.3, 53.0), True, RED, 0.42); lamp((22.0, TTOP + 9.0, 53.0), RED, 12.0, 13.0)
    for (x, z) in ((-20.0, 18.0), (18.5, 16.0)):
        B("iron", mf.box(3.4, 1.9, 2.6).move(x, TTOP + 0.6, z), (0.55, 0.56, 0.60), "box")
    # roof furniture on the neighbours so their tops read as roofs
    for (x, z, w, d, h) in NEIGHBORS:
        for q in range(int(r.integers(1, 3))):
            a, b = float(r.uniform(-0.3, 0.3)) * w, float(r.uniform(-0.25, 0.25)) * d; bh = float(r.uniform(1.4, 3.2))
            B("brick" if q else "iron", mf.box(float(r.uniform(2, 4)), bh, float(r.uniform(2, 4))).move(x + a, h, z + b), (0.55, 0.52, 0.52), "box")
        B("concrete", mf.box(w, 0.7, 0.5).move(x, h, z - d / 2 + 0.25), (0.7, 0.68, 0.70)); B("concrete", mf.box(w, 0.7, 0.5).move(x, h, z + d / 2 - 0.25), (0.7, 0.68, 0.70))
        B("concrete", mf.box(0.5, 0.7, d).move(x - w / 2 + 0.25, h, z), (0.7, 0.68, 0.70)); B("concrete", mf.box(0.5, 0.7, d).move(x + w / 2 - 0.25, h, z), (0.7, 0.68, 0.70))


# =============================================================================================== sky: moon, smoke, the city below the smoke
def far_color(p, base, near=150.0, far=620.0):
    d = np.hypot(p[:, 0], p[:, 2]); k = np.clip((d - near) / (far - near), 0, 1)[:, None] ** 0.7
    return np.asarray(base)[None] * (1 - k) + np.asarray(SMOKE)[None] * k


def build_far():
    r = np.random.default_rng(59)
    a = np.linspace(0, 2 * math.pi, 65); rings = [70.0, 150.0, 260.0, 460.0, 800.0]; P_, C_ = [], []
    for q, R in enumerate(rings):                                          # the smoke sea, lit from inside by a few far fires
        for t in a:
            x, z = R * math.sin(t) * (1.0 if q else 1.25), R * math.cos(t) * (1.0 if q else 1.45); n = float(nz.fbm2(np.array(x / 90.0), np.array(z / 90.0), 3, seed=3))
            P_.append((x, -7.0 + (3.0 * n if q else 0) + (2.5 if q > 2 else 0), z)); c = np.array(SMOKE) * ((0.62, 0.70, 0.80, 0.92)[q] + 0.25 * n) if q < 4 else np.array(SMOKE)
            for (fa, fr, fp) in ((0.9, 300, 0.55), (2.5, 380, 0.45), (4.4, 340, 0.6), (5.6, 280, 0.35)):
                dd = math.hypot(x - fr * math.sin(fa), z - fr * math.cos(fa)); c = c + np.array([0.95, 0.36, 0.10]) * fp * math.exp(-(dd / 95.0) ** 2)
            C_.append(c)
    n = 65; I_ = [t for q in range(len(rings) - 1) for k in range(64) for b in [q * n + k] for t in ((b, b + n, b + n + 1), (b, b + n + 1, b + 1))]
    m = mf.Mesh(np.array(P_), np.array(I_), None, np.zeros((len(P_), 2)))
    if m.face_normals()[:, 1].mean() < 0:
        m.flip()
    m.C[:, :3] = np.float32(np.array(C_)); B("glow", m, None)
    for k in range(150):                                                   # rooftops and towers standing out of the smoke
        t = float(r.uniform(0, 2 * math.pi)); R = float(r.uniform(135, 560)); w, d = float(r.uniform(14, 34)), float(r.uniform(14, 34)); h = float(r.uniform(10, 34)) * (1 + (r.random() < 0.18) * float(r.uniform(0.6, 1.8))) + R * 0.02
        x, z = R * math.sin(t), R * math.cos(t)
        b = mf.box(w, h + 9, d)
        if k % 2:
            b = mf.concat([b, mf.box(w * 0.62, float(r.uniform(3, 9)), d * 0.62).move(float(r.uniform(-0.15, 0.15)) * w, h + 9, 0)])
        if k % 5 == 1:
            b = mf.concat([b, mf.lathe([(2.2, 0), (2.2, 3.4), (0.1, 5.0)], 7).move(0.25 * w, h + 9, 0.2 * d)])
        b = b.rotate(y=float(r.uniform(-20, 20)) + math.degrees(t) * (k % 3 == 0)).move(x, -9, z); fn = b.face_normals(); b = b.select(fn[:, 1] > -0.5); b.tags = None
        L = moon_dir(); sh = 0.55 + 0.75 * np.clip(b.N @ L, 0, 1); base = np.array([0.085, 0.095, 0.145]) * float(r.uniform(0.8, 1.25))
        c = far_color(b.P, base) * sh[:, None]; low = np.clip((b.P[:, 1] + 9) / 12.0, 0, 1)[:, None]; b.C[:, :3] = np.float32(c * low + np.array(SMOKE) * 0.75 * (1 - low)); B("glow", b, None)
        if r.random() < 0.7:
            dirc = -unit(np.array([x, 0, z])); side = np.array([dirc[2], 0, -dirc[0]])
            for q in range(int(r.integers(1, 4))):
                p = np.array([x, 0, z]) + dirc * (max(w, d) * 0.55 + 0.6) + side * float(r.uniform(-0.35, 0.35)) * w; p[1] = float(r.uniform(3, max(5, h - 11)))
                hs = 0.9; e = float(np.clip(1.15 - R / 700.0, 0.3, 1)) * (1.0 if r.random() < 0.7 else 0.6)
                qd = mf.quad(p - side * hs - [0, hs * 1.3, 0], p + side * hs - [0, hs * 1.3, 0], p + side * hs + [0, hs * 1.3, 0], p - side * hs + [0, hs * 1.3, 0]); glow(qd, "#ffb35a" if r.random() < 0.8 else "#8fd0ff", e)
    # the moon: a hard-edged disc with seas and ray craters, big enough to steer by
    D = 1500.0; c = moon_dir() * D; R = D * math.tan(math.radians(5.2)); M = frame(c, -moon_dir()); nr, na = 10, 40; P_, C_ = [], []
    for i in range(nr + 1):
        for j in range(na):
            q = R * (i / nr) ** 0.9; t = 2 * math.pi * j / na; x, y = q * math.cos(t), q * math.sin(t); u, v = x / R, y / R
            sea = float(nz.fbm2(np.array(u * 1.7 + 3), np.array(v * 1.7 - 1), 4, seed=17)); fine = float(nz.fbm2(np.array(u * 7), np.array(v * 7), 3, seed=19))
            k = 1.0 - 0.34 * float(smoothstep(0.0, 0.32, sea)) + 0.08 * fine - 0.10 * (q / R) ** 4
            for (cx, cy, cr) in ((0.32, -0.48, 0.10), (-0.40, 0.30, 0.07), (0.05, 0.62, 0.06)):
                dd = math.hypot(u - cx, v - cy); k += 0.24 * math.exp(-(dd / cr) ** 2)
            P_.append((x, y, 0)); C_.append(np.clip(np.array([0.97, 0.965, 0.90]) * k, 0, 1))
    I_ = [t for i in range(nr) for j in range(na) for b, b1 in [(i * na + j, i * na + (j + 1) % na)] for t in ((b, b1, b1 + na), (b, b1 + na, b + na))]
    m = mf.Mesh(np.array(P_), np.array(I_), None, np.zeros((len(P_), 2))); m.C[:, :3] = np.float32(np.array(C_)); B("glow", m.transform(M), None)
    # smoke still climbing from the two holes, leaning away on the wind; soft sheets, few of them
    for (x0, y0, z0, w, h, lean, al) in ((-6.0, 44.0, -18.0, 15.0, 95.0, 34.0, 0.30), (0.0, 66.0, 35.0, 11.0, 80.0, 30.0, 0.24)):
        for ang in (20.0, 95.0):
            n = 9; P_, C_, I_ = [], [], []; sd = np.array([math.cos(math.radians(ang)), 0, math.sin(math.radians(ang))])
            for i in range(n + 1):
                t = i / n; c = np.array([x0 + lean * t ** 1.5, y0 + h * t, z0 + 0.45 * lean * t ** 1.3]) + 5.0 * t * np.array([math.sin(5 * t + ang), 0, math.cos(4 * t)])
                for j, e in enumerate((-1.0, -0.5, 0.0, 0.5, 1.0)):
                    P_.append(c + sd * e * w * (0.45 + 1.5 * t)); f = (0, 0.75, 1.0, 0.7, 0)[j] * math.sin(math.pi * min(1, 0.10 + 0.9 * t)) * (0.75 + 0.5 * math.sin(6 * t + 2.0 * j)) * (1 - t) ** 0.5
                    glowk = max(0.0, 1 - 4.0 * t); C_.append((*(np.array([0.24, 0.26, 0.36]) * (1 + 0.5 * (e < 0)) + np.array([0.55, 0.20, 0.05]) * glowk), max(0.0, al * f)))
            for i in range(n):
                for j in range(4):
                    b = i * 5 + j; I_ += [(b, b + 1, b + 6), (b, b + 6, b + 5)]
            m = mf.Mesh(np.array(P_), np.array(I_), None, np.zeros((len(P_), 2))); m.C[:] = np.float32(np.array(C_)); BEAMS.append(m)


def build_beacons():
    """What the house throws up into the smoke: two stage lanterns that point out through the tower roof, and the glow of the hall."""
    light_beam((-5.0, 58.0, 38.0), (-30.0, 150.0, 62.0), 0.8, 11.0, MAGENTA, 0.34); light_beam((6.0, 58.0, 33.0), (34.0, 146.0, 20.0), 0.8, 11.0, ACID, 0.28)
    light_beam((-8.0, 40.0, -17.0), (-14.0, 74.0, -20.0), 10.0, 17.0, "#ff9a4a", 0.17)


def build_shafts():
    build_beacons()
    """Moonlight in the smoke: soft-edged shafts from the burnt openings, along the true light direction."""
    d = -moon_dir()
    side = unit(np.cross(d, [0, 1, 0]))
    def shaft(c, w, L, a):
        c = np.asarray(c, float)
        for ax in (side, np.cross(d, side)):
            P_, C_ = [], []
            for (t, k) in ((0, 0.75), (0.25, 1.0), (0.7, 0.55), (1.0, 0.0)):
                for (e, q) in ((-1, 0), (-0.45, 1), (0.45, 1), (1, 0)):
                    P_.append(c + d * L * t + ax * e * w * (1 + 0.12 * t)); C_.append((0.62, 0.72, 0.98, a * k * q))
            I_ = [x for i in range(3) for j in range(3) for b in [i * 4 + j] for x in ((b, b + 1, b + 5), (b, b + 5, b + 4))]
            m = mf.Mesh(np.array(P_), np.array(I_), None, np.zeros((len(P_), 2))); m.C[:] = np.float32(np.array(C_)); BEAMS.append(m)
    shaft((-17, 44.0, -26), 3.2, 52, 0.13); shaft((-9, 46.0, -15), 4.2, 56, 0.15); shaft((1, 48.0, -25), 2.6, 58, 0.12); shaft((-2.0, 47.0, -4.5), 2.6, 52, 0.12)
    shaft((-25.6, 52.0, 38.0), 6.0, 56, 0.16); shaft((0.0, 69.0, 34.0), 3.4, 44, 0.11); shaft((13.0, 20.4, -61.0), 3.4, 22, 0.13); shaft((-44, 12.6, -20.0), 3.2, 15, 0.12)


# =============================================================================================== gameplay
PADS = []


def solve_apex(p0, p2, apex_y):
    p0, p2 = np.asarray(p0, float), np.asarray(p2, float); vy = math.sqrt(2 * G * (apex_y - p0[1])); t_ = vy / G + math.sqrt(2 * (apex_y - p2[1]) / G)
    hv = (p2[[0, 2]] - p0[[0, 2]]) / t_
    return np.array([hv[0], vy, hv[1]])


def pad(pos, vel, kind, radius=1.6):
    """Tilted pads sit on a slanted plinth, so the whole disc is above the floor and supported."""
    pos = np.asarray(pos, float); v = np.asarray(vel, float); sp = float(np.linalg.norm(v)); n = v / sp; c = pos + [0, 0.10, 0]
    if n[1] < 0.9995:
        lift = (radius + 0.45) * math.sqrt(max(0.0, 1 - n[1] ** 2)) / n[1] + 0.08; c = pos + [0, lift, 0]; pl = mf.cylinder(radius + 0.45, 1.0, 20); top = pl.P[:, 1] > 0.5
        pl.P[top, 1] = lift - 0.13 - (n[0] * pl.P[top, 0] + n[2] * pl.P[top, 2]) / n[1]; pl.P[~top, 1] = -0.2; pl.recompute_normals(False); B("iron", pl.move(*pos), (0.32, 0.32, 0.36), "mesh")
    s.jump_pad(tuple(c), normal=tuple(n), speed=sp, radius=radius); PADS.append(dict(kind=kind, pos=c, vel=v)); KEEP.append((*pos, radius + 1.0))


def pad_to(p0, p2, apex, kind, radius=1.6):
    p0, p2 = np.asarray(p0, float), np.asarray(p2, float); pad(p0, solve_apex(p0 + [0, 1.0, 0], p2 + [0, 1.0, 0], apex), kind, radius)


TABLES = []


def table(x, y, z, yaw=0.0):
    """Loot stands on a road case with a pale felt lid, so dark guns read against it."""
    M = translate(x, y, z) @ rot_y(yaw); B("iron", mf.box(2.7, 0.54, 2.7).transform(M), (0.24, 0.23, 0.27), "box"); B("concrete", mf.box(2.5, 0.08, 2.5).move(0, 0.54, 0).transform(M), (1.62, 1.50, 1.28), "box")
    for a in (-1, 1):
        B("iron", mf.box(2.78, 0.10, 0.10).move(0, 0.50, a * 1.33).transform(M), (0.85, 0.85, 0.90)); B("iron", mf.box(0.10, 0.10, 2.78).move(a * 1.33, 0.50, 0).transform(M), (0.85, 0.85, 0.90))
        for b in (-1, 1):
            B("iron", mf.box(0.14, 0.54, 0.14).move(a * 1.31, 0, b * 1.31).transform(M), (0.85, 0.85, 0.90))
    s.loot((x, y + 0.68, z)); KEEP.append((x, y, z, 2.4))


def build_gameplay():
    s.warmup((0.0, float(hall_floor_y(np.array(-43.6))) + 0.08, -43.6), yaw=0)
    # solid ground under the whole block: the floors are one-sided plates, and a flyer who crosses the neighbor roofs could
    # otherwise dive below the street and come up inside the walls
    for (x0, x1, z0, z1, top_) in ((-91, 91, -113, -3, -0.25), (-91, -26.2, -3, 113, -0.25), (26.2, 91, -3, 38.6, -0.25), (46.2, 91, 38.6, 51.4, -0.25), (26.2, 91, 51.4, 113, -0.25), (-26.2, 26.2, 57.2, 113, -0.25),
                                   (-26.2, -16.2, -3, 15.4, -0.25), (16.2, 26.2, -3, 15.4, -0.25), (-26.2, 26.2, -3, 57.2, TRAP_Y - 0.6), (26.2, 46.2, 38.6, 51.4, TRAP_Y - 0.6),
                                   (-54.4, 54.4, -74.4, -50.2, 1.75), (-54.4, -36.2, -50.2, 55.6, 1.75), (36.2, 54.4, -50.2, 38.6, 1.75), (46.2, 54.4, 38.6, 55.6, 1.75), (26.2, 54.4, 51.4, 55.6, 1.75), (-36.2, -26.2, 12.6, 55.6, 1.75), (26.2, 36.2, 12.6, 38.6, 1.75),
                                   *[(-33.8, 33.8, z, z + 4.0, float(np.min(hall_floor_y(np.linspace(z, z + 4.0, 9)))) - 0.2) for z in np.arange(-48.0, -4.5, 4.0)]):
        s.box_collider(((x0 + x1) / 2, (top_ - 21.0) / 2, (z0 + z1) / 2), (x1 - x0, top_ + 21.0, z1 - z0), name="stone_foundation")
    # teams: 1 on the street before the house, 2 in the scene-dock yard, 3 and 4 on the side terraces
    for k in range(12):
        x = [-3.5, 3.5, -10.5, 10.5, -17.0, 0.0][k % 6]                    # two of the twelve stand behind the fire engine, so no roof sees them all
        s.team_spawn(1, (32.5 + 0.9 * (k - 5), 0.06, -87.1) if k % 6 == 5 else (x, 0.06, -84.6 - 4.2 * (k // 6)), yaw=250 if k % 6 == 5 else 0)
    for k in range(12):
        x = [-3.5, 3.5, -10.0, 10.0, -16.5, 21.0][k % 6]
        s.team_spawn(2, {4: (-12.5, 0.06, 60.5), 5: (12.5, 0.06, 60.5)}.get(k, (x, 0.06, 80.5 + 5.6 * (k // 6) if not (k == 9 or k == 8) else 88.6)), yaw={4: 275, 5: 85}.get(k, 180))     # two under the dock canopy
    for k in range(8):
        s.team_spawn(3, (-40.0, STRIP_ROOF + 0.06, -42.5) if k == 2 else (-43.0 - 5.5 * (k % 2), STRIP_ROOF + 0.06, [-48.0, -44.5, -5.5, 0.5][k // 2]), yaw=295 if k == 2 else 20)              # both teams look along the terrace to the pad and the breach
        s.team_spawn(4, (42.0 + (6.0 if k < 4 else 5.0) * (k % 2), STRIP_ROOF + 0.06, [-48.0, -44.5, -14.5, -9.5][k // 2]), yaw=340)
    top = lambda x, z: max([h for (a, b, w, d, h) in NEIGHBORS if abs(a - x) < w / 2 and abs(b - z) < d / 2] + [0.0])           # noqa: E731
    wr = [(a, b, h) for (a, b, w, d, h) in NEIGHBORS if a < -BX and abs(b) < 60]; er = [(a, b, h) for (a, b, w, d, h) in NEIGHBORS if a > BX and abs(b) < 60]
    cx, cz = on_u(np.array([U_MID - 47.0]), HX - BD + 1.4, B1 + 1.2 * 1.4 / BD + 0.06)[0][0][[0, 2]]
    ffa = [(0.0, float(hall_floor_y(np.array(-39.0))) + 0.06, -39.0, 0), (-16.0, STAGE_Y + 0.06, 37.0, 38), (44.0, STAGE_Y + 0.06, -40.0, 0), (-62.0, 0.06, -62.0, 30),
           (-47.0, 25.66, 40.0, 90), (-41.6, STAGE_Y + 0.06, -29.0, 0), (62.0, 0.06, 66.0, 215), (0.0, TRAP_Y + 0.06, 49.0, 180),
           (float(cx), B1 + 0.25, float(cz), 288), (23.0, 25.06, 28.0, 270), (-23.0, 33.06, 46.0, 90), (22.0, STAGE_Y + 0.06, -64.0, 290),
           (62.0, 0.06, -30.0, 340), (-62.0, 0.06, 54.0, 150), (43.0, STAGE_Y + 0.06, 22.0, 200), (-30.0, STAGE_Y + 0.06, 40.5, 180),
           (26.0, STRIP_ROOF * 0 + 25.96, 7.2, 200), (22.0, TTOP + 0.66, 22.0, 300), (-20.0, B2 + 1.0, -39.0, 25), (48.0, 0.06, 84.0, 215),
           (-46.0, 0.06, -87.0, 60), (-10.0, FROOF + 0.06, -57.0, 330), (46.0, STRIP_ROOF + 0.06, 52.0, 230), (9.0, TRAP_Y + 0.06, 5.6, 330)]
    for x, y, z, yaw in ffa:
        s.spawn((x, y, z), yaw=yaw)
    # loot: three clusters on tables first (stage, foyer, workshop), then singles where a line passes
    for (x, z, yaw) in ((-9.6, 27.6, 10), (-14.8, 24.4, -8), (10.2, 24.8, 6), (14.8, 28.6, -12), (-9.4, 41.0, 4), (9.4, 40.6, 12)):
        table(x, STAGE_Y, z, yaw)
    for (x, z, yaw) in ((-17.5, -61.5, 0), (-12.0, -64.6, 14), (18.4, -68.6, 0), (24.4, -65.0, -10)):
        table(x, STAGE_Y, z, yaw)
    for (x, z, yaw) in ((47.4, -38.0, 0), (47.6, -4.4, 0), (45.8, 25.0, 9), (39.0, 33.0, 0), (-46.4, -26.6, 0), (-46.4, 1.0, 0), (-33.0, 35.0, 8), (-42.6, 51.0, 0)):
        table(x, STAGE_Y, z, yaw)
    for (x, z) in ((-6.8, 21.0), (7.6, 26.4), (-9.0, 47.6), (10.0, 50.2)):
        table(x, TRAP_Y, z)
    singles = [(-22.8, 18.06, 36.0), (-22.8, 33.06, 34.0), (-22.6, 43.26, 38.0), (22.8, 13.66, 48.0), (22.8, 25.06, 36.0), (22.8, 38.66, 26.0), (-22.8, 57.66, 24.0), (22.8, 55.46, 46.0),
               (-10.0, 30.06, 20.1), (8.0, 30.06, 20.1), (-8.0, 46.06, 54.8), (6.0, 46.06, 54.8), (0, 57.46, 27.4), *[(flown(a, r_, y)[0][0], y + e, flown(a, r_, y)[0][2]) for (a, r_, y, e) in ((286, 6.6, 14.0, 0.06), (104, 6.8, 21.0, 0.06), (228, 6.9, 28.4, 0.06), (52, 6.9, 34.6, 0.06), (318, 6.7, 41.4, 0.12))],
               (18.0, GRID_Y + 0.06, 22.0), (-19.0, GRID_Y + 0.06, 50.0), (18.0, TTOP + 0.66, 46.0), (-20.0, TTOP + 0.66, 30.0), (24.0, 25.96, 7.0),
               (-22.6, float(hall_floor_y(np.array(-27.0))) + 0.06, -27.0), (-46.0, STRIP_ROOF + 0.06, -40.0), (-46.0, STRIP_ROOF + 0.06, 8.0), (46.0, STRIP_ROOF + 0.06, -38.0), (44.0, STRIP_ROOF + 0.06, 24.0), (-22.0, FROOF + 0.06, -56.0), (0.0, FROOF + 0.06, -62.0),
               (0.0, B1 + 0.06, -52.0), (26.8, B1 + 0.06, -56.4), (-26.8, B1 + 0.06, -56.4), (-61.0, 0.06, -30.0), (61.0, 0.06, -8.0), (-60.0, 0.06, 68.0), (30.0, 0.06, 70.0), (-6.0, 0.06, 70.0), (0.0, 0.06, -89.0), (52.0, 0.06, -84.0), (-52.0, 0.06, -80.0)]
    for u, which, v in ((U_MID - 50, 1, 1.37), (U_MID - 16, 1, 1.37), (U_MID + 24, 1, 1.37), (U_MID + 50, 1, 1.37), (U_MID - 30, 2, 1.37), (U_MID, 2, 1.37), (U_MID + 48, 2, 1.37)):
        p, n = on_u(np.array([u]), HX - BD + v, 0); y0 = B1 if which == 1 else B2; singles.append((float(p[0][0]), y0 + 1.2 * v / BD + 0.07, float(p[0][2])))
    for p in singles:
        s.loot(p)
    for p in ((-20.0, STAGE_Y, -53.0), (-18.6, STAGE_Y, 29.6), (0.0, TRAP_Y, 52.4), (46.4, STAGE_Y, 41.6 - 5.0), (-39.6, STAGE_Y, -52.0), (-22.9, 33.0, 27.0), (0.0, 0.0, 86.0), (24.0, FROOF, -56.0)):
        s.health_station(p)
    # pads. The lift is the big one: from the trap room up the whole tower
    pad((0.0, TRAP_Y + 0.24, 35.3), (0.0, math.sqrt(2 * G * 71.0), 0.0), "the lift: up the tower", 2.0)
    pad_to((-17.6, STAGE_Y, 45.8 - 5.0), (-23.0, 18.0, 45.0 - 6.0), 24.0, "stage to west gallery")
    pad_to((17.4, STAGE_Y, 35.8), (22.9, 25.0, 32.0), 30.0, "stage to east gallery")
    pad_to((-17.0, 0.9, -21.0), (-20.4, B1 + 0.6, -33.0), 17.6 - 0.5, "stalls to circle")
    pad_to((23.0, 0.36, -10.2), (28.4, 25.4 - 0.0, 7.0), 31.0, "stalls to organ loft")
    pad_to((-60.0, 0.0, -8.0), (-46.0, STRIP_ROOF, -6.0), 19.0, "west alley to terrace"); pad_to((60.0, 0.0, 26.0), (45.5, STRIP_ROOF, 24.0 + 4.0), 19.0, "east alley to terrace")
    pad_to((-24.0, 0.0, -84.0), (-15.0, FROOF, -63.0), 28.0, "street to foyer roof")
    pad_to((-40.0, STRIP_ROOF, 14.0), (-24.0, 43.2, 35.0), 51.0, "west terrace to the breach", 1.7); pad_to((40.4, STRIP_ROOF, 14.0 + 0.0), (24.0, 38.6, 28.0), 47.0, "east terrace to the breach", 1.7)
    pad_to((12.0, 0.0, 86.0), (8.0, 16.6, 59.4), 24.0, "yard to the dock canopy")
    nb = len(s.items); s.scoreboard((-33.0, 30.6, 6.0 + 0.0), 90.0 + 0.0, 9.0, height=3.4, mat=MAT["iron"], trim=MAT["glow"])
    s.scoreboard((13.2, 42.0, 16.55), 0.0, 11.0, height=3.4, mat=MAT["iron"], trim=MAT["glow"])
    s.scoreboard((0.0, 17.6, -50.9), 180.0, 9.0, height=3.0, mat=MAT["iron"], trim=MAT["glow"])
    for it in s.items[nb:]:
        colored(it.mesh, (0.17, 0.16, 0.20) if s.mats[it.mat].name == MAT["iron"].name else rgb(MAGENTA))
    s.team_launch(pods=False); s.kill_floor(-20.0); s.camera_far(2400)
    s.host_preset("STAGE DIVE", mode="respawn", teams=2, max_players=12, damage=3.0, time_limit=480, score_limit=50, respawn_delay=2.0, loadout="pistols", jetpack=True, vehicles=False, tanks=False, helicopters=False)


# =============================================================================================== light bake, checks, pictures, build
import time

AMB = dict(sky=(0.50, 0.54, 0.68), equator=(0.46, 0.46, 0.55), ground=(0.34, 0.30, 0.34))
SUN_I, SUN_C = 0.30, np.array([0.80, 0.88, 1.0])
MOON_E = np.array([0.82, 0.93, 1.12]) * 1.9       # what full moonlight adds to a surface facing it (display units)
FLOOR = np.array([0.165, 0.165, 0.215])            # nothing goes blacker than this
SKY_FILE = "sky_backstage.jpg"
UNLIT = ("glow", "beam", "water")
JOBS = 6
BOOST_DENSITY = 1.5                                # extra pads and sky rings from the game's own scatter (gameplay.json "boostDensity")
TRI_BUDGET = 142500                                # everything is one chunk per material, so the whole map is always submitted
COVER = "35-front-to-back-2"                       # the picture on the map card: the ring, the seats, the burning cloth
SHELL = set()                                      # ids of the wall, floor and roof items: only these are refined


def moon_dir():
    a, e = math.radians(MOON_AZ), math.radians(MOON_EL)
    return np.array([math.sin(a) * math.cos(e), math.sin(e), math.cos(a) * math.cos(e)])


def set_environment():
    s.env.sky(mode="panorama", panorama=SKY_FILE, sunGlow=0.0, energy=1.0, yaw=0.0, zenith=(0.05, 0.06, 0.12), horizon=SMOKE, nadir=tuple(0.7 * c for c in SMOKE), clouds=0.0)
    s.env.sun(azimuth=MOON_AZ, elevation=MOON_EL, color=tuple(SUN_C), intensity=SUN_I, shadows=False, shadowStrength=0.0)
    s.env.ambient(sky=AMB["sky"], equator=AMB["equator"], ground=AMB["ground"], intensity=1.0)
    s.env.fog(density=0.0, color=SMOKE, enabled=False)
    s.env.reflections(0.7); s.env.data["reflections"]["probe"] = [-4.0, 9.0, -6.0]
    s.env.light_pool(max=6, distance=45)


def sky_radiance(d):
    """What an open patch of sky adds, by direction."""
    y = np.clip(d[:, 1], 0, 1)[:, None]; m = np.clip(d @ moon_dir(), 0, 1)[:, None]
    return (np.array([0.44, 0.52, 0.76]) * (0.75 + 0.35 * y) + np.array([0.30, 0.33, 0.38]) * m ** 6) * (d[:, 1:2] > -0.02)


def paint_sky(path, W=1024, H=512):
    from PIL import Image
    az = (np.arange(W) + 0.5) / W * 2 * np.pi; el = (0.5 - (np.arange(H) + 0.5) / H) * np.pi
    A, E_ = np.meshgrid(az, el); dx, dy, dz = np.sin(A) * np.cos(E_), np.sin(E_), np.cos(A) * np.cos(E_)
    e = np.degrees(E_); L = moon_dir(); ang = np.degrees(np.arccos(np.clip(dx * L[0] + dy * L[1] + dz * L[2], -1, 1)))
    c = lambda *a: np.array(a, float)                                                                       # noqa: E731
    n1 = nz.fbm3(dx * 2.2 + 5, dy * 6.5, dz * 2.2, 5, seed=3); n2 = nz.fbm3(dx * 6 + 1, dy * 15, dz * 6 + 4, 4, seed=9)
    up = smoothstep(0, 55, e)[..., None]; sky = c(*SMOKE) * (1 - up) + c(0.040, 0.052, 0.115) * up
    fire = np.zeros((H, W))
    for a0, w, p in ((52, 20, 1.0), (143, 16, 0.8), (252, 24, 0.9), (321, 15, 0.65)):                           # fires far off under the smoke
        d = (np.degrees(A) - a0 + 180) % 360 - 180; fire += p * np.exp(-(d / w) ** 2)
    sky = sky + (fire * np.exp(-np.clip(e, 0, 90) / 7.5))[..., None] * c(0.62, 0.24, 0.07)
    halo = 0.42 * np.exp(-(ang / 13) ** 1.3) + 0.20 * np.exp(-(ang / 38) ** 2); sky = sky + halo[..., None] * c(0.62, 0.72, 0.95)
    band = smoothstep(0, 10, e) * (1 - smoothstep(48, 85, e)); cl = smoothstep(-0.02, 0.30, n1 + 0.45 * n2) * band
    lit = np.clip(0.5 + 2.2 * (n1 - np.roll(n1, 5, 0)) * 6, 0, 1); near = np.exp(-(ang / 46) ** 2)
    cc = c(0.085, 0.092, 0.14) + (0.16 + 0.75 * near)[..., None] * lit[..., None] * c(0.42, 0.47, 0.60) + (fire * np.exp(-np.clip(e, 0, 90) / 16))[..., None] * c(0.36, 0.13, 0.05)
    k = (0.80 * cl)[..., None]; sky = sky * (1 - k) + cc * k
    r = np.random.default_rng(7); st = (r.random((H, W)) > 0.9982) * smoothstep(24, 50, e) * (1 - cl) * (ang > 14); sky = sky + (st * r.uniform(0.25, 0.8, (H, W)))[..., None]
    lo = e < 0; g = np.exp(np.clip(e, -90, 0) / 26)[..., None]; sky = np.where(lo[..., None], (c(*SMOKE) * (0.55 + 0.45 * g)) + (fire * np.exp(np.clip(e, -90, 0) / 5))[..., None] * c(0.62, 0.24, 0.07), sky)
    Image.fromarray((np.clip(sky, 0, 1) * 255 + 0.5).astype(np.uint8)).save(path, quality=95)


# =============================================================================================== the light bake
def _dirs(n, seed=0):
    i = np.arange(n) + 0.5; u = i / n; ph = i * 2.399963 + seed
    r = np.sqrt(u); return np.stack([r * np.cos(ph), r * np.sin(ph), np.sqrt(1 - u)], 1)                       # cosine weighted, +z up


def _basis(N):
    a = np.where(np.abs(N[:, 1:2]) < 0.9, np.array([[0, 1.0, 0]]), np.array([[1.0, 0, 0]])); t = np.cross(a, N); t /= np.linalg.norm(t, axis=1, keepdims=True)
    return t, np.cross(N, t)


class Bake(object):
    def __init__(self, items):
        from mapforge.raycast import BVH
        T, A = [], []
        for it in items:
            m = s.mats[it.mat]; al = np.array(m.mean_albedo()); T.append(it.mesh.P[it.mesh.I]); A.append(al[None] * it.mesh.C[it.mesh.I][:, :, :3].mean(1))
        self.T = np.concatenate(T).astype(np.float32); self.A = np.clip(np.concatenate(A), 0, 0.9); self.bvh = BVH(self.T); self.L = moon_dir()
        self.rad = np.zeros_like(self.A)
        self.lp = np.array([q[0] for q in LAMPS]); self.t = 0.0

    def direct(self, P, N):
        O = P + N * 0.06; E = np.zeros((len(P), 3)); up = N @ self.L; f = np.flatnonzero(up > 0.01)
        if len(f):
            t1, t2 = _basis(self.L[None]); vis = np.zeros(len(f))
            for (a, b) in ((0.010, 0.0), (-0.006, 0.009), (-0.006, -0.009)):
                d = unit(self.L + a * t1[0] + b * t2[0]); vis += ~self.bvh.occluded(O[f], np.broadcast_to(d, (len(f), 3)), 400.0)
            E[f] += MOON_E * (up[f] * vis / 3)[:, None]
        for (p, col, power, reach, aim, half) in LAMPS:
            v = p - O; d2 = (v * v).sum(1); k = np.flatnonzero(d2 < reach * reach)
            if not len(k):
                continue
            d = np.sqrt(d2[k]); vn = v[k] / d[:, None]; ndl = np.clip((N[k] * vn).sum(1) * 0.92 + 0.08, 0, 1); w = ndl * power / (d2[k] + 1.6) * (1 - (d / reach) ** 4) ** 2
            if aim is not None:
                ca = -(vn @ aim); w *= smoothstep(math.cos(math.radians(half)), math.cos(math.radians(half * 0.55)), ca)
            g = w > 0.004; k, d, vn, w = k[g], d[g], vn[g], w[g]
            if len(k):
                occ = self.bvh.occluded(O[k], vn, np.maximum(d - 0.45, 0.01)); E[k] += col * (w * ~occ)[:, None]
        return E

    def gather(self, P, N, n, seed=0):
        t, b = _basis(N); D = _dirs(n, seed); O = P + N * 0.06; out = np.zeros((len(P), 3))
        for q in D:
            d = t * q[0] + b * q[1] + N * q[2]; tt, tri, _, _ = self.bvh.intersect(O, d, 400.0); hit = tri >= 0
            out += np.where(hit[:, None], self.rad[np.maximum(tri, 0)], sky_radiance(d))
        return out / n

    def solve(self):
        C = self.T.mean(1).astype(float); N = np.cross(self.T[:, 1] - self.T[:, 0], self.T[:, 2] - self.T[:, 0]).astype(float); N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12)
        key = np.round(np.concatenate([C * 0.8, N * 2], 1)).astype(np.int64); _, idx, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); inv = inv.reshape(-1)
        D = self.direct(C[idx], N[idx]); self.rad = self.A * (D[inv] + 0.05)
        for k in range(2):
            self.rad = self.A * (D[inv] + self.gather(C[idx], N[idx], 16, k)[inv] + 0.04)


def edge_errors(m, bake, min_len=1.5):
    """Edges whose midpoint light differs from what their ends would interpolate, with the size of the mistake."""
    P, N, I = m.P.astype(float), m.N.astype(float), m.I.astype(np.int64)
    e = np.sort(np.concatenate([I[:, [0, 1]], I[:, [1, 2]], I[:, [2, 0]]]), 1); u, inv = np.unique(e, axis=0, return_inverse=True)
    a, b = u[:, 0], u[:, 1]; L = np.linalg.norm(P[a] - P[b], axis=1); err = np.zeros(len(u)); c = np.flatnonzero(L > min_len)
    if len(c):
        E = bake.direct(P, N); Nm = (N[a] + N[b])[c]; Nm /= np.maximum(np.linalg.norm(Nm, axis=1, keepdims=True), 1e-9); Em = bake.direct((P[a] + P[b])[c] / 2, Nm)
        err[c] = np.abs(np.minimum(Em, 1.2) - np.minimum((E[a] + E[b])[c] / 2, 1.2)).max(1) * np.minimum(L[c], 3.0)
    return u, inv.reshape(-1).reshape(3, -1).T, err


def split_edges(m, u, inv, sel):
    P, N, UV, C, I = (np.asarray(q, float) for q in (m.P, m.N, m.UV, m.C, m.I)); I = I.astype(np.int64); a, b = u[sel, 0], u[sel, 1]
    new = np.full(len(u), -1); new[sel] = len(P) + np.arange(int(sel.sum())); Nm = N[a] + N[b]; Nm /= np.maximum(np.linalg.norm(Nm, axis=1, keepdims=True), 1e-9)
    P, N, UV, C = (np.concatenate([q, w]) for q, w in ((P, (P[a] + P[b]) / 2), (N, Nm), (UV, (UV[a] + UV[b]) / 2), (C, (C[a] + C[b]) / 2)))
    k = new[inv]; cnt = (k >= 0).sum(1); out = [I[cnt == 0]]
    for r in range(3):                                                       # rotate so the pattern starts at edge r
        i0, i1, i2 = I[:, r], I[:, (r + 1) % 3], I[:, (r + 2) % 3]; k0, k1, k2 = k[:, r], k[:, (r + 1) % 3], k[:, (r + 2) % 3]
        g = (cnt == 1) & (k0 >= 0); out += [np.stack([i0[g], k0[g], i2[g]], 1), np.stack([k0[g], i1[g], i2[g]], 1)]
        g = (cnt == 2) & (k2 < 0); out += [np.stack([k0[g], i1[g], k1[g]], 1), np.stack([i0[g], k0[g], k1[g]], 1), np.stack([i0[g], k1[g], i2[g]], 1)]
    g = cnt == 3; i0, i1, i2 = I[g].T; k0, k1, k2 = k[g].T
    out += [np.stack([i0, k0, k2], 1), np.stack([k0, i1, k1], 1), np.stack([k2, k1, i2], 1), np.stack([k0, k1, k2], 1)]
    r = mf.Mesh(P, np.concatenate(out), N, UV); r.C[:] = np.float32(C)
    return r


def refine(items, bake, budget, rounds=3):
    """Crisp shadow edges where they are missed most, for at most `budget` extra triangles over all items together."""
    for q in range(rounds):
        E = [edge_errors(it.mesh, bake) for it in items]; every = np.sort(np.concatenate([e[2] for e in E]))[::-1]; n = int(budget / 2 / (rounds - q)); tol = max(0.10, float(every[min(n, len(every) - 1)]))
        for it, (u, inv, err) in zip(items, E):
            if (err > tol).any():
                k = it.mesh.nt; it.mesh = split_edges(it.mesh, u, inv, err > tol); budget -= it.mesh.nt - k
        print("    refine round %d: error above %.2f split, %d triangles left" % (q + 1, tol, budget))


def env_light(N):
    ny = N[:, 1:2]; sk, eq, gr = (np.array(AMB[k]) for k in ("sky", "equator", "ground"))
    a = np.where(ny >= 0, eq * (1 - ny) + sk * ny, eq * (1 + ny) - gr * ny)
    return a + SUN_I * SUN_C * np.clip(N @ moon_dir(), 0, 1)[:, None]


def tidy():
    """Drop faces pressed flat against something solid (nobody can see them) and share vertices where nothing is shaded."""
    from mapforge.raycast import BVH
    vis = [it for it in s.items if it.visible]; solid = [it for it in vis if s.mats[it.mat].name not in [MAT[k].name for k in UNLIT + ("decal", "velvet")]]
    bvh = BVH(np.concatenate([it.mesh.P[it.mesh.I] for it in solid]).astype(np.float32)); n0 = n1 = 0
    for it in vis:
        m = it.mesh; nm = s.mats[it.mat].name; n0 += m.nt
        if nm in (MAT["glow"].name, MAT["beam"].name):
            k = np.concatenate([np.round(m.P * 500), np.round(m.C * 64)], 1).astype(np.int64); _, idx, inv = np.unique(k, axis=0, return_index=True, return_inverse=True); inv = inv.reshape(-1)
            r = mf.Mesh(m.P[idx], inv[m.I], np.tile([0, 1.0, 0], (len(idx), 1)), m.UV[idx]); r.C[:] = m.C[idx]; it.mesh = r
        elif it in solid and id(it) not in SHELL:
            T = m.P[m.I].astype(float); n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); a = np.linalg.norm(n, axis=1, keepdims=True); n /= np.maximum(a, 1e-12); hid = a[:, 0] > 1e-9
            for w in ((1 / 3, 1 / 3, 1 / 3), (0.90, 0.05, 0.05), (0.05, 0.90, 0.05), (0.05, 0.05, 0.90)):
                p = (T * np.array(w)[None, :, None]).sum(1); t, tri, _, _ = bvh.intersect(p + n * 0.004, n, 0.09); hid &= tri >= 0
            hid |= a[:, 0] <= 1e-9
            if hid.any():
                if it.collide and it.collider is None:
                    it.collider = m
                it.mesh = m.select(~hid)
        if nm not in (MAT["glow"].name, MAT["beam"].name):                   # corners that are the same in every respect are stored once
            m = it.mesh; k = np.concatenate([np.round(m.P * 1000), np.round(m.N * 100), np.round(m.UV * 1000), np.round(m.C * 128)], 1).astype(np.int64); _, idx, inv = np.unique(k, axis=0, return_index=True, return_inverse=True)
            if len(idx) < m.nv:
                r = mf.Mesh(m.P[idx], inv.reshape(-1)[m.I], m.N[idx], m.UV[idx]); r.C[:] = m.C[idx]; r.tags = m.tags; it.collider = it.collider or (m if it.collide else None); it.mesh = r
        n1 += it.mesh.nt
    print("  tidy: %d -> %d triangles, %d vertices" % (n0, n1, sum(it.mesh.nv for it in vis))); a, b = {}, {}
    for it in s.items:
        n = s.mats[it.mat].name
        if it.visible:
            a[n] = a.get(n, 0) + it.mesh.nv
        if it.collide:
            b[n] = b.get(n, 0) + (it.collider or it.mesh).nt
    print("  vertices:", ", ".join("%s %d" % q for q in sorted(a.items(), key=lambda q: -q[1])[:12])); print("  collision triangles:", ", ".join("%s %d" % q for q in sorted(b.items(), key=lambda q: -q[1])[:12]))


def lean_colliders():
    """The physics mesh needs no normals or texture coordinates: corners at the same place become one vertex."""
    n0 = n1 = 0
    for it in s.items:
        if it.collide and it.collide != "box":
            m = (it.collider or it.mesh).copy(); n0 += m.nv; m.weld(1e-3); n1 += m.nv; it.collider = m
    print("  collision: %d -> %d vertices" % (n0, n1))


def bake_light():
    t0 = time.time(); lit = [it for it in s.items if it.visible and s.mats[it.mat].name not in [MAT[k].name for k in UNLIT]]
    bake = Bake(lit); bake.solve(); print("  bake: %d triangles, %d lamps, radiosity %.1f s" % (len(bake.T), len(LAMPS), time.time() - t0))
    tris0 = sum(it.mesh.nt for it in lit); shell = [it for it in lit if id(it) in SHELL]
    for it in shell:
        if it.collide and it.collider is None:
            it.collider = it.mesh.copy()
    refine(shell, bake, TRI_BUDGET - sum(it.mesh.nt for it in s.items if it.visible), 2 if FAST else 3)
    print("  bake: refined %d -> %d triangles, %.1f s" % (tris0, sum(it.mesh.nt for it in lit), time.time() - t0))
    P = np.concatenate([it.mesh.P for it in lit]).astype(float); N = np.concatenate([it.mesh.N for it in lit]).astype(float); N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)
    key = np.concatenate([np.round(P * 12), np.round(N * 3)], 1).astype(np.int64); _, idx, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); inv = inv.reshape(-1)
    p, n = P[idx], N[idx]
    D = bake.direct(p, n); G_ = bake.gather(p, n, 24 if FAST else 56, 1)
    E = 1.35 * D + 1.8 * G_ + FLOOR
    E = np.where(E > 0.95, 0.95 + 0.75 * (1 - np.exp(-(E - 0.95) / 0.75)), E)                                 # soft shoulder: lamps never bleach the paint
    V = (E / env_light(n))[inv]; at = 0
    for it in lit:
        k = it.mesh.nv; it.mesh.C[:, :3] = (it.mesh.C[:, :3] * V[at:at + k]).astype(np.float32); at += k
    print("  bake: %d light samples, %.1f s in all" % (len(idx), time.time() - t0))


# =============================================================================================== pictures
class Look(object):
    """Offline renderer close to the headset shader: textures at full size, vertex light, cutouts, blended beams, puddle mirrors."""
    def __init__(self, out):
        from mapforge.mapdata import MapData
        from mapforge.raycast import BVH
        from PIL import Image
        md = self.md = MapData(out); self.rows = md.materials; blend = np.array([r["transparency"] == 1 for r in self.rows])[md.tri_mat]
        self.I0, self.I1 = md.I[~blend], md.I[blend]; self.m0 = md.tri_mat[~blend]
        self.b0 = BVH(md.P[self.I0]); self.b1 = BVH(md.P[self.I1]) if len(self.I1) else None; self.tex = {}
        for r in self.rows:
            for k in ("color", "emissionMap"):
                if r.get(k) and r[k] not in self.tex:
                    im = Image.open(os.path.join(out, r[k])); self.tex[r[k]] = np.asarray(im.convert("RGBA"), np.float32) / 255.0
        self.pano = np.asarray(Image.open(os.path.join(out, SKY_FILE)).convert("RGB"), np.float32) / 255.0

    def sky(self, d):
        H, W = self.pano.shape[:2]; u = (np.arctan2(d[:, 0], d[:, 2]) % (2 * np.pi)) / (2 * np.pi) * W; v = (0.5 - np.arcsin(np.clip(d[:, 1], -1, 1)) / np.pi) * H
        return self.pano[np.clip(v.astype(int), 0, H - 1), u.astype(int) % W].astype(float)

    def sample(self, name, uv, lod):
        t = self.tex[name]; H, W = t.shape[:2]; out = np.zeros((len(uv), 4))
        for (a, b) in ((0.25, 0.25), (-0.25, 0.25), (0.25, -0.25), (-0.25, -0.25)):                                  # box filter over the pixel footprint
            x = (np.mod(uv[:, 0] + a * lod, 1) * W).astype(int) % W; y = (np.mod(1 - uv[:, 1] + b * lod, 1) * H).astype(int) % H; out += t[y, x]
        return out / 4

    def shade(self, o, d, px, depth=0):
        md = self.md; col = self.sky(d); far = np.full(len(d), 1e9); live = np.arange(len(d)); oo = o.copy(); base = np.zeros(len(d))
        for _pass in range(4):
            t, tri, bu, bv = self.b0.intersect(oo[live], d[live], 6000.0); h = tri >= 0
            if not h.any():
                break
            q = live[h]; tri, t, bu, bv = tri[h], t[h], bu[h], bv[h]; I = self.I0[tri]; w = np.stack([1 - bu - bv, bu, bv], 1)[:, :, None]
            mix = lambda A: (A[I] * w).sum(1)                                                                    # noqa: E731
            P, N, uv, vc, mt = mix(md.P), mix(md.N), mix(md.UV), mix(md.C), self.m0[tri]; N = N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9); N = np.where(((N * d[q]).sum(1) > 0)[:, None], -N, N)
            dist = base[q] + t; keep = np.ones(len(q), bool); c = np.zeros((len(q), 3))
            for k in np.unique(mt):
                r = self.rows[k]; g = np.flatnonzero(mt == k); sc = r["uvScale"][0]; cosv = np.maximum(np.abs((N[g] * d[q[g]]).sum(1)), 0.12); lod = np.minimum(dist[g] * px * sc / cosv ** 0.5, 0.5)
                a = np.ones((len(g), 4)) * np.array(r["tint"])
                if r["color"]:
                    a = a * self.sample(r["color"], np.stack([uv[g, 0] * sc, uv[g, 1] * sc], 1), lod)
                a[:, :3] *= vc[g, :3]
                if r["transparency"] == 2:
                    keep[g] = a[:, 3] * vc[g, 3] > r["alphaCutoff"]
                if r["unshaded"]:
                    c[g] = a[:, :3]; continue
                c[g] = a[:, :3] * env_light(N[g])
                if r["emissionEnabled"] and r["emissionMap"]:
                    c[g] += self.sample(r["emissionMap"], np.stack([uv[g, 0] * sc, uv[g, 1] * sc], 1), lod)[:, :3] * r["emissionEnergy"]
                if r["name"] == MAT["water"].name and depth == 0 and len(g):
                    v = d[q[g]]; rf = v - 2 * (v * N[g]).sum(1)[:, None] * N[g]; fr = 0.06 + 0.94 * (1 - np.clip(-(v * N[g]).sum(1), 0, 1)) ** 4; c[g] = c[g] * 0.5 + self.shade(P[g] + N[g] * 0.05, rf, px, 1) * np.minimum(fr + 0.12, 1)[:, None]
            col[q[keep]] = np.clip(c[keep], 0, 1); far[q[keep]] = dist[keep]; rest = q[~keep]
            if not len(rest):
                break
            adv = dist[~keep] + 0.02; oo[rest] = o[rest] + d[rest] * adv[:, None]; base[rest] = adv; live = rest
        if self.b1 is not None and depth == 0:
            layers = []; live = np.arange(len(d)); base = np.zeros(len(d))
            for _pass in range(10):
                t, tri, bu, bv = self.b1.intersect(o[live] + d[live] * base[live, None], d[live], 3000.0); h = (tri >= 0) & (base[live] + t < far[live])
                if not h.any():
                    break
                q = live[h]; I = self.I1[tri[h]]; w = np.stack([1 - bu[h] - bv[h], bu[h], bv[h]], 1)[:, :, None]; layers.append((q, (md.C[I] * w).sum(1))); base[q] += t[h] + 0.01; live = q
            for q, c in reversed(layers):
                a = np.clip(c[:, 3:4], 0, 1); col[q] = col[q] * (1 - a) + np.clip(c[:, :3], 0, 1) * a
        return np.clip(col, 0, 1)

    def render(self, shot, W, H, ss=2):
        from mapforge import preview as pv
        o, d = pv.make_rays(shot, W * ss, H * ss); px = 2 * math.tan(math.radians(shot.get("fov", 60) / 2)) / (H * ss) * 1.5
        o, d = np.array(o, float), np.array(d, float); c = np.concatenate([self.shade(o[k:k + 480000], d[k:k + 480000], px) for k in range(0, len(d), 480000)])    # in bands, to keep memory low
        return c.reshape(H, ss, W, ss, 3).mean((1, 3))


def preview_shots():
    W, H = 1600, 900; q = lambda n, p, l, f=90, **k: dict(name=n, position=list(p), lookAt=list(l), fov=f, width=W, height=H, **k)    # noqa: E731
    out_ = [q("01-overview-s", (-62, 150, -196), (0, 16, 2), 46), q("02-overview-ne", (120, 105, 150), (0, 22, 6), 48),
            q("10-warmup-eye", (0, 3.6, -43.6), (0, 11.2, 0)), q("11-team1-eye", (-3.5, 1.7, -84.6), (0, 10.5, -60)), q("12-team2-eye", (-3.5, 1.7, 80.5), (0, 14, 50)),
            q("13-stage-from-wing", (-15.5, 3.7, 20.5), (6, 11, 42)), q("14-loot-foyer", (-15.0, 3.7, -66.5), (-12.6, 6.5, -52)), dict(name="15-ffa-lookout", position=[p + (1.6 if k == 1 else 0) for k, p in enumerate(s.ffa[4]["position"])] if s.ffa else [80, 26, -26], yaw=80, pitch=-4, fov=90, width=W, height=H),
            q("16-circle-eye", (-28.6, 14.4, -24), (12, 15, 0)), q("17-dressing-rooms", (-39.5, 3.7, -4.0), (-51, 5.0, 14)), q("18-workshop", (42.0, 3.7, -36.0), (47.5, 5.5, -8)), q("19-trap-room", (-14.0, -6.3, 6.5), (2, -3, 36)),
            q("20-under-the-mouth", (0, 3.7, 34.0), (0, 13, 53)), q("21-up-the-tower", (-9, 4.0, 24), (2, 40, 40), 95), q("22-down-the-tower", (13, 60.5, 25), (-4, 2, 40), 95), q("23-yard", (-30, 1.7, 84), (2, 18, 56))]
    for name, (p, closed, col) in flight_lines().items():
        n = len(p)
        for k, f in enumerate(dict(RIGGER=(0.04, 0.42, 0.80), HORSESHOE=(0.02, 0.30, 0.78), TRAPDOOR=(0.02, 0.25, 0.60), SKYLIGHT=(0.10, 0.52, 0.80)).get(name, (0.06, 0.38, 0.74))):
            i = int(f * n); j = min(i + (14 if name != "FRONT TO BACK" else 24), n - 1) if not closed else (i + 14) % n
            out_.append(q("3%d-%s-%d" % (list(flight_lines()).index(name), name.lower().replace(" ", "-"), k + 1), p[i], p[j]))
    return out_


def check_markers(bvh):
    """Every place a player or a gun appears: floor right below, headroom, nothing within a body's width, inside the bounds."""
    rows = [("warmup", s.warmup_pt["position"], 2.2, 0.8, 4.0)] + [("ffa %d" % k, p["position"], 2.0, 0.7, 0.8) for k, p in enumerate(s.ffa)]
    rows += [("team %d #%d" % (t, k), p["position"], 2.0, 0.7, 0.8) for t, ps in s.teams.items() for k, p in enumerate(ps)]
    rows += [("loot %d" % k, p["position"], 1.4, 0.92, 0.95) for k, p in enumerate(s.caches)] + [("health %d" % k, p["position"], 2.0, 0.9, 1.0) for k, p in enumerate(s.stations)]
    bad = []; a = np.linspace(0, 2 * math.pi, 17)[:-1]
    for name, pos, head, wide, level in rows:
        p = np.asarray(pos, float); o = p + [0, 0.5, 0]; why = []
        t, tri, _, _ = bvh.intersect(o[None], np.array([[0, -1.0, 0]]), 5.0); drop = float(t[0]) - 0.5 if tri[0] >= 0 else 99
        if not -0.12 <= drop <= 0.35:
            why.append("floor %.2f m below" % drop)
        t, tri, _, _ = bvh.intersect(o[None], np.array([[0, 1.0, 0]]), 6.0)
        if tri[0] >= 0 and t[0] + 0.5 < head:
            why.append("headroom %.2f" % (t[0] + 0.5))
        for h in (0.45, 1.3) if head > 1.5 else (0.45,):
            t, tri, _, _ = bvh.intersect(np.tile(p + [0, h, 0], (16, 1)), np.stack([np.sin(a), 0 * a, np.cos(a)], 1), 10.0); m = np.where(tri >= 0, t, 9.0)
            if m.min() < wide:
                why.append("something %.2f m away at height %.1f toward (%.0f deg)" % (m.min(), h, math.degrees(a[int(np.argmin(m))])))
        q = p + np.stack([np.sin(a), 0 * a, np.cos(a)], 1) * level + [0, 0.5, 0]; t, tri, _, _ = bvh.intersect(q, np.tile([0, -1.0, 0], (16, 1)), 4.0); f = np.where(tri >= 0, t - 0.5, 9.0)
        if np.abs(f - drop).max() > 0.45:
            why.append("floor not level within %.1f m (%.2f)" % (level, np.abs(f - drop).max()))
        if abs(p[0]) > BX - 0.5 and "ffa 4" != name or abs(p[2]) > BZ - 0.5:
            why.append("outside the bounds")
        if why:
            bad.append("%s at %s: %s" % (name, np.round(p, 1).tolist(), "; ".join(why)))
    print("markers: %d checked, %d need work" % (len(rows), len(bad))); print("\n".join("   " + b for b in bad))


def overlaps():
    """Pairs of faces in the same plane that face the same way (they would flicker): a ray onto a face must hit that face, nothing else."""
    from mapforge.raycast import BVH
    vis = [it for it in s.items if it.visible and s.mats[it.mat].name != MAT["beam"].name]; T = np.concatenate([it.mesh.P[it.mesh.I] for it in vis]).astype(float); own = np.concatenate([np.full(it.mesh.nt, k) for k, it in enumerate(vis)])
    n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); a = np.linalg.norm(n, axis=1); n /= np.maximum(a, 1e-12)[:, None]; bvh = BVH(T.astype(np.float32)); near = np.hypot(T.mean(1)[:, 0], T.mean(1)[:, 2]) < 130; A, B_ = [], []
    for w in ((1 / 3, 1 / 3, 1 / 3), (0.8, 0.1, 0.1), (0.1, 0.8, 0.1), (0.1, 0.1, 0.8), (0.45, 0.45, 0.1), (0.1, 0.45, 0.45), (0.45, 0.1, 0.45)):
        p = (T * np.array(w)[None, :, None]).sum(1); t, tri, _, _ = bvh.intersect(p + n * 0.02, -n, 0.05); tri = np.asarray(tri); bad = np.flatnonzero((tri >= 0) & (tri != np.arange(len(T))) & (np.abs(t - 0.02) < 0.004) & (a > 0.05) & near)
        bad = bad[(n[bad] * n[tri[bad]]).sum(1) > 0.99]; A.append(bad); B_.append(tri[bad])
    return vis, own, T, n, a / 2, np.concatenate(A), np.concatenate(B_)


def settle(step=0.012, rounds=4):
    """Wherever two plates or boxes share a plane, sink the smaller one a centimeter, so no wall flickers in the headset."""
    def pieces(I, m):                                                        # connected parts of an index list, by spreading the smallest label
        lab = np.arange(m)
        while True:
            new = lab.copy(); low = lab[I].min(1)
            for c in range(3):
                np.minimum.at(new, I[:, c], low)
            new = new[new]
            if (new == lab).all():
                return lab
            lab = new

    for q in range(rounds + 1):
        vis, own, T, n, area, A, B_ = overlaps(); print("  %s: %d faces share a plane, %.0f m2" % ("overlaps" if q == 0 else "after round %d" % q, len(np.unique(A)), area[np.unique(A)].sum()))
        if q == rounds or not len(A):
            return A, T, n
        part, base = np.zeros(len(T), int), 0; at = 0
        for it in vis:                                                       # loose pieces of every item (a box, a plate)
            _, w = np.unique(np.round(it.mesh.P * 500).astype(np.int64), axis=0, return_inverse=True); I = w.reshape(-1)[it.mesh.I]; m = int(I.max()) + 1
            lab = pieces(I, m); part[at:at + len(I)] = base + lab[I[:, 0]]; base += m; at += len(I)
        d = (T[:, 0] * n).sum(1); key = np.stack([part, *np.round(n * 50).astype(int).T, np.round(d * 100).astype(int)], 1); _, plane = np.unique(key, axis=0, return_inverse=True); plane = plane.reshape(-1); size = np.bincount(plane, area)
        sink = set()
        for i, j in zip(plane[A], plane[B_]):
            if i != j and i not in sink and j not in sink:
                sink.add(i if (size[i], i) < (size[j], j) else j)
        off = np.isin(plane, list(sink)); at = 0
        for it in vis:
            k = it.mesh.nt; o = off[at:at + k]
            if o.any():
                v = it.mesh.I[o].ravel(); mv = np.zeros_like(it.mesh.P); mv[v] = np.repeat(n[at:at + k][o], 3, 0) * step; it.mesh.P = (it.mesh.P - mv).astype(np.float32)
            at += k


def simulate_pads(out):
    """Fly every pad in Speed physics (g = 9.8, quadratic drag on the way down) against the built collision."""
    from mapforge.mapdata import MapData
    bvh = MapData(out).collision_bvh(); rep = []
    for i, (row, meta) in enumerate(zip(json.load(open(os.path.join(out, "gameplay.json")))["jumpPads"], PADS)):
        p = np.asarray(row["position"], float) + [0, 1.0, 0]; v = np.asarray(row["normal"], float) * row["speed"]; apex, land, dt = p[1], None, 1 / 60.0
        for _ in range(int(20 / dt)):
            a = np.array([0, -G, 0]) - (G / 70.0 ** 2 * np.linalg.norm(v) * v if v[1] < 0 else 0); nv = v + a * dt; np_ = p + (v + nv) / 2 * dt; seg = np_ - p; L = float(np.linalg.norm(seg))
            tt, tri, _, _ = bvh.intersect([p], [seg / max(L, 1e-9)], L)
            if tri[0] >= 0:
                land = p + seg / L * tt[0]; break
            p, v = np_, nv; apex = max(apex, p[1])
        rep.append("pad %2d %-28s v=%4.1f m/s  apex y=%5.1f  -> %s" % (i, meta["kind"], row["speed"], apex - 1, "lands at (%.1f, %.1f, %.1f)%s" % (*land, "  [still rising]" if v[1] > 0 else "") if land is not None else "NO LANDING"))
    return rep


def draw_part(k):
    """One render process: every JOBS-th picture of the list the parent wrote."""
    from PIL import Image
    todo = json.load(open(os.path.join(STAGE, "shots.json"))); lk = Look(OUT)
    for sh in todo["shots"][k::JOBS]:
        im = Image.fromarray((lk.render(sh, int(sh["width"] * todo["scale"]), int(sh["height"] * todo["scale"])) * 255 + 0.5).astype(np.uint8)); im.save(os.path.join(PREVIEWS, sh["name"] + ".png"))


def draw(shots, scale):
    """Pictures in separate processes (a fork would hang: the ray caster's threads do not survive it)."""
    import subprocess
    os.makedirs(PREVIEWS, exist_ok=True); json.dump(dict(shots=shots, scale=scale), open(os.path.join(STAGE, "shots.json"), "w")); env = dict(os.environ, OMP_NUM_THREADS="4")
    kids = [subprocess.Popen([sys.executable, os.path.join(HERE, "build_backstage.py"), "--draw=%d" % k], env=env) for k in range(min(JOBS, len(shots)))]
    bad = [k for k, p in enumerate(kids) if p.wait() != 0]
    if bad:
        print("  RENDER PROCESSES FAILED:", bad)


def install(out):
    """Seal, copy into StreamingAssets with stable .meta files, and splice one row into the index without touching any other byte."""
    import forge_install
    dest = os.path.join(MAPS, "forge-" + SLUG); index = os.path.join(MAPS, "forge-index.json"); guid = lambda rel: hashlib.md5(("speed-forge-%s/" % SLUG + rel).encode()).hexdigest()   # noqa: E731
    if os.path.isdir(dest):
        shutil.rmtree(dest)
    shutil.copytree(out, dest); digest = forge_install.seal(dest); tail = "DefaultImporter:\n  externalObjects: {}\n  userData: \n  assetBundleName: \n  assetBundleVariant: \n"
    for f in sorted(os.listdir(dest)):
        open(os.path.join(dest, f + ".meta"), "w").write("fileFormatVersion: 2\nguid: %s\n" % guid(f) + tail)
    open(dest + ".meta", "w").write("fileFormatVersion: 2\nguid: %s\nfolderAsset: yes\n" % guid("") + tail)
    creator = json.load(open(os.path.join(dest, "map.json")))["forge"]["creator"]
    row = '  {\n   "id": "%s",\n   "title": "%s",\n   "creator": "%s",\n   "folder": "Maps/forge-%s",\n   "manifestSha256": "%s"\n  }' % (MAP_ID, TITLE, creator, SLUG, digest)
    old = open(index, "rb").read().decode(); before = [r for r in json.loads(old)["maps"] if r["id"] != MAP_ID]
    if '"id": "%s"' % MAP_ID in old:                                         # reinstall: only this row changes
        a = old.rindex("  {", 0, old.index('"id": "%s"' % MAP_ID)); new = old[:a] + row + old[old.index("}", a) + 1:]
    else:                                                                    # first install: second place, the default map stays first
        bak = os.path.join(os.path.dirname(EVIDENCE), "backup"); os.makedirs(bak, exist_ok=True); shutil.copyfile(index, os.path.join(bak, "forge-index." + time.strftime("%Y%m%d_%H%M") + ".json"))
        a = old.index("  {", old.index("}")); new = old[:a] + row + ",\n" + old[a:]
    got = json.loads(new)["maps"]
    assert [r for r in got if r["id"] != MAP_ID] == before and sum(r["id"] == MAP_ID for r in got) == 1, "index splice failed"
    assert open(index, "rb").read().decode() == old, "the index changed under us, run --install again"
    open(index + ".tmp", "wb").write(new.encode()); os.replace(index + ".tmp", index); print("installed %s  manifest %s" % (dest, digest))


def assemble():
    n0 = len(s.items); build_hall(); build_hall_roof(); build_proscenium(); build_tower(); build_strips(); build_foyer(); build_street()
    for it in s.items[n0:]:
        SHELL.add(id(it))
    if GRAY:
        return
    build_chandelier(); build_proscenium_art(); build_hall_art(); build_roof_timber(); build_tower_art()
    build_stage_art(); build_trap_art(); build_west_strip(); build_east_strip(); build_foyer_art(); build_street_art(); build_yard(); build_facades(); build_roofs(); build_far(); build_shafts()
    build_gameplay(); flush()
    add(mf.concat(BEAMS), "beam", collide=None, hung=True)
    A, T, n = settle()
    for k in np.unique(A)[:12]:
        print("     still shared: near %s facing %s" % (np.round(T[k].mean(0), 1).tolist(), np.round(n[k], 1).tolist()))


if __name__ == "__main__":
    for _a in sys.argv:
        if _a.startswith("--draw="):
            draw_part(int(_a[7:])); raise SystemExit
    t0 = time.time(); os.makedirs(STAGE, exist_ok=True); set_environment(); assemble()
    from mapforge.raycast import BVH
    from mapforge.mapdata import _box_tris
    T = np.concatenate([np.asarray((it.collider or it.mesh).P[(it.collider or it.mesh).I], np.float32) for it in s.items if it.collide] + [_box_tris(b).astype(np.float32) for b in s.boxes])
    print("assembled: %d render triangles, %d boxes, %.1f s" % (sum(it.mesh.nt for it in s.items if it.visible), len(s.boxes), time.time() - t0))
    ok, rep = check_lines(BVH(T)); per = {}
    for it in s.items:
        per[s.mats[it.mat].name] = per.get(s.mats[it.mat].name, 0) + it.mesh.nt
    if not ok:                                                               # name what stands in the way
        for name, (p, closed, col) in flight_lines().items():
            bad = {}
            for b in s.boxes:
                q = b.get("rotation", [0, 0, 0, 1]); x, y, z, w = q
                R = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])
                l = (p - np.array(b["center"])) @ R; d = np.linalg.norm(np.maximum(np.abs(l) - np.array(b["size"]) / 2, 0), axis=1).min()
                if d < 4.0:
                    bad["%s c=%s s=%s" % (b["name"], np.round(b["center"], 1).tolist(), np.round(b["size"], 1).tolist())] = d
            for it in s.items:
                if it.collide and it.collide != "box":
                    m = it.collider or it.mesh; V_ = m.P[m.I].mean(1); 
                    for a in range(0, len(p), 1):
                        d = np.linalg.norm(V_ - p[a], axis=1); j = int(np.argmin(d))
                        if d[j] < 3.4:
                            bad["mesh %s at %s" % (s.mats[it.mat].name, np.round(V_[j], 0).tolist())] = d[j]
            for k, d in sorted(bad.items(), key=lambda a: a[1])[:9]:
                print("     %-13s %.1f m  %s" % (name, d, k))
    print("  " + ", ".join("%s %d" % kv for kv in sorted(per.items(), key=lambda a: -a[1])))
    if not GRAY:
        check_markers(BVH(T))
        if "--plan" in sys.argv:
            tidy(); lean_colliders()
    if GRAY or "--plan" in sys.argv:
        raise SystemExit
    tidy(); bake_light(); lean_colliders()
    sky = os.path.join(STAGE, SKY_FILE); paint_sky(sky)
    keep = s.validate; s.validate = lambda: ([], []); out = s.build(OUT, cell=-1); s.validate = keep; shutil.copyfile(sky, os.path.join(out, SKY_FILE))
    # the flat cloth, the poster atlas and the far facades need no roughness / occlusion maps: 8 MB of texture memory saved
    mp = os.path.join(out, "map.json"); man = json.load(open(mp)); drop = set()
    for r in man["materials"]:
        if r["name"] in [MAT[q].name for q in ("backdrop", "decal", "facade", "carpet", "velvet", "wood", "brick", "slate")]:
            for k in ("roughnessMap", "metallicMap", "occlusionMap"):
                drop.add(r[k]); r[k] = ""
            r["roughness"] = 0.88; r["metallic"] = 0.0
    json.dump(man, open(mp, "w"), separators=(",", ":"))
    for f in drop - {""}:
        os.remove(os.path.join(out, f))
    gp = os.path.join(out, "gameplay.json"); play = json.load(open(gp)); play["boostDensity"] = BOOST_DENSITY; play["closeQuarters"] = dict(cell=2.5, origin=[0, 0, 0], heat=1.15, speedKill=22, warp=0.6, boosts=True); json.dump(play, open(gp, "w"), indent=1)   # the scene writer has no setter
    import forge_install
    errors, warns = forge_install.validate(out)
    for w in warns:
        if "exceeds boundsMin/boundsMax" not in w:
            print("  validate warning:", w)
    for e in errors:
        print("  VALIDATE ERROR:", e)
    from PIL import Image
    tex = sum(int(np.prod(Image.open(os.path.join(out, f)).size)) * 4 * 1.333 for f in os.listdir(out) if f.endswith((".png", ".jpg"))) / 1048576
    print("  textures after trimming: %.1f MB decoded; %.1f s" % (tex, time.time() - t0))
    prep = simulate_pads(out); os.makedirs(EVIDENCE, exist_ok=True); open(os.path.join(EVIDENCE, "pads-and-lines.txt"), "w").write("\n".join(rep + [""] + prep) + "\n"); print("\n".join(prep))
    if "--no-preview" not in sys.argv:
        shots = preview_shots(); only = [a.split("=", 1)[1].split(",") for a in sys.argv if a.startswith("--shots=")]
        shots = [q for q in shots if not only or any(q["name"].startswith(o) for o in only[0])]; draw(shots, 0.5 if FAST else 1.0)
    cover = os.path.join(PREVIEWS, COVER + ".png")
    if os.path.exists(cover):
        Image.open(cover).convert("RGB").resize((512, 288), Image.LANCZOS).save(os.path.join(out, "preview.jpg"), quality=88)
    print("built %.1f s" % (time.time() - t0))
    if "--check" in sys.argv:
        from mapforge.check import check_folder
        check_folder(out, os.path.join(STAGE, "check")); print("checked %.1f s" % (time.time() - t0))
    if "--install" in sys.argv:
        if errors or FAST:
            raise SystemExit("not installed: " + ("; ".join(errors) or "--fast builds are for looking only"))
        install(out)
