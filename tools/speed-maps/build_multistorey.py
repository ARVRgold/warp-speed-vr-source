#!/usr/bin/env python3
"""MULTISTOREY (forge:multistorey) - Warp Speed 0.3.0 combat map: a derelict seven-floor car park at blue hour, in the rain.

    systemd-run --user --scope -p MemoryMax=8G -p MemorySwapMax=0 python3 tools/speed-maps/build_multistorey.py [flags]
      --gray         shell and gameplay only, no light bake (writes a folder the bot simulator can read)
      --plan         everything placed and checked, but no light, no pictures (about 10 s)
      --fast         coarse light bake, half-size previews (iteration)
      --no-preview   skip the offline renders        --shots=a,b   only shots whose name starts with a or b
      --check        run mapforge.check on the built folder
      --install      seal, copy into StreamingAssets and add the forge-index row (never by default)

x = east, z = north, y = up. The car park is two halves, south (floors at 0, 6, 12 ...) and north (3, 9, 15 ...), with an open
slot between them; short ramps cross the slot. The bots' route grid is 6 m cells: every column, wall and door sits on a
multiple of 6 m, so the middle of every bay, door and floor is a free cell.
All light is baked into vertex colors here (sky, sodium lamps, two bounces); there is no realtime shadow.
Uses the mapforge toolkit read-only and never calls its install(). Generic helpers come from build_backstage.py.
"""
import hashlib
import inspect
import json
import math
import os
import shutil
import sys
import time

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
SLUG, MAP_ID, TITLE, CREATOR = "multistorey", "forge:multistorey", "MULTISTOREY", "SPEED"
STAGE = os.path.join(HERE, "build", SLUG)
OUT = os.path.join(STAGE, "forge-" + SLUG)
EVIDENCE = os.path.expanduser("~/ashfall/campaign/speed/v030/maps/" + SLUG)
PREVIEWS = os.path.join(EVIDENCE, "previews")
G = 9.8
GRAY, FAST, PLAN = "--gray" in sys.argv, "--fast" in sys.argv, "--plan" in sys.argv
DUSK_AZ, DUSK_EL = 300.0, 24.0                    # where the last light comes from
HAZE = (0.150, 0.215, 0.315)                      # the color of the wet air: horizon, far things

# ---------------------------------------------------------------- the block (metres, everything on multiples of 6)
BX0, BX1, BZ0, BZ1 = -132.0, 132.0, -96.0, 84.0   # play bounds
CX0, CX1 = -78.0, 54.0                            # the car park, west and east faces
SZ0, SZ1, NZ0, NZ1 = -48.0, -6.0, 6.0, 48.0       # south half, slot, north half
SY = [-6.0, 0.0, 6.0, 12.0, 18.0, 24.0, 30.0]     # south floors (basement first, roof last)
NY = [-3.0, 3.0, 9.0, 15.0, 21.0, 27.0, 33.0]     # north floors, half a level higher
SLAB = 0.5
COLX = [-72.0 + 12.0 * k for k in range(11)]
SCOL, NCOL = [-42.0, -30.0, -18.0, -6.0], [6.0, 18.0, 30.0, 42.0]
FLOOD_Y = -5.45                                   # the water in the basement
DC, DR0, DR1 = (-97.0, -27.0), 10.5, 20.0         # the drum: center, inner and outer radius of the double ramp
KC, KR0, KR1 = (67.0, 27.0), 5.0, 14.0            # the corkscrew on the north-east corner
TX0, TX1, TZ0, TZ1 = 90.0, 114.0, -24.0, 6.0      # the half-built tower
TSH = (96.0, 108.0, -18.0, -6.0)                  # its open shaft
TY = [6.0 * k for k in range(1, 10)]              # its floors
BRIDGE = (-19.5, -10.5, 24.0, 66.0, 78.0)         # skybridge: z0, z1, floor, and the gap x0..x1
MAST, JIB_Y, JIB_TO = (96.0, 15.0), 74.0, (-13.0, 3.8)      # crane: mast, jib height, jib tip (x, z)
HOOK = np.array([12.0, 74.0, 7.0])                # where the cable leaves the jib
TRENCH = (-108.0, -78.0, -6.0, 6.0)               # the way out of the basement to the west street
SKULL_C, SKULL_AZ = np.array([-42.0, 33.0, 27.0]), 152.0    # neon skull on the north roof: foot of the sign, the way it faces
STATION = (0.0, 30.0, -84.0, -70.0, 7.6)          # petrol station canopy
ALLEY_N = 60.0                                    # tenement front
# the crash: x, z, half axes and seed of the hole in each floor
HOLES = {30.0: (6, 0, 23, 17, 3), 33.0: (6, 0, 23, 17, 3), 24.0: (4, 0, 21, 15.6, 5), 27.0: (5, 0, 22, 16.2, 4), 18.0: (1, 0, 20, 15, 7), 21.0: (2.5, 0, 20, 15.3, 6),
         12.0: (-3, 0, 20, 14.6, 9), 15.0: (-1, 0, 20, 14.8, 8), 6.0: (-8, 0, 21, 14.2, 11), 9.0: (-5.5, 0, 20, 14.4, 10), 0.0: (-18, 0, 28, 14.5, 13), 3.0: (-13, 0, 24, 14.2, 12)}
# smaller holes: floors that gave way elsewhere (x, z, half axes, seed)
BITES = {12.0: [(-71, -45, 9, 7, 21)], 18.0: [(34, -45.5, 8, 6.5, 22), (-39, -36, 4.6, 4.2, 23)], 21.0: [(-73, 46, 9, 8, 24)], 27.0: [(-21, 36, 4.8, 4.2, 25)], 9.0: [(33, 46, 8, 6, 26)], 6.0: [(-63, -24, 4.4, 4.0, 27)], 24.0: [(-75, -46, 7, 7, 28)], 33.0: [(51, 46, 8, 7, 29)], 15.0: [(9, 36, 4.6, 4.4, 30)]}
# short ramps across the slot: x0, x1, height at the south edge, height at the north edge
WX, EX = (-59.0, -49.0), (37.0, 47.0)
HALF = [(25.0, 35.0, -6.0, -3.0), (*EX, 0.0, -3.0)] + [(*WX, 6.0 * k, 6.0 * k + 3) for k in range(6)] + [(*EX, 6.0 * k + 6, 6.0 * k + 3) for k in range(5)]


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


# =============================================================================================== scene
s = mf.Scene(SLUG, title=TITLE, creator=CREATOR, env="moonlit")
s.openness = False                                # vertex alpha is real alpha here (beams, reflections, decals)
s.bounds(BX0, BZ0, BX1, BZ1)
MAT, BIN = {}, {}
LAMPS, BEAMS, KEEP, SCORCH = [], [], [], []       # lights of the bake; blended sheets; spots kept free of loose props; soot
SHELL = set()                                     # ids of the wall, floor and roof items: only these are refined
CREAM, RAW, DIM, DARK, SOOTY = (0.98, 0.95, 0.88), (0.86, 0.85, 0.84), (0.66, 0.66, 0.70), (0.42, 0.43, 0.48), (0.30, 0.28, 0.29)
PALE = (1.06, 1.05, 1.02)


def void_field(y, seed_rough=0.15):
    """Signed field of every hole in the floor at height y: > 0 where the slab still stands."""
    fs = []
    if y in HOLES:
        cx, cz, rx, rz, sd = HOLES[y]; fs.append(ragged(cx, cz, rx, rz, sd, seed_rough, 7.0))
    for (cx, cz, rx, rz, sd) in BITES.get(y, ()):
        fs.append(ragged(cx, cz, rx, rz, sd, 0.13, 4.0))
    return (lambda u, v: np.minimum.reduce([f(u, v) for f in fs])) if fs else None


def standing(x, z, y, pad=0.0):
    """True where the floor at height y exists under (x, z)."""
    f = void_field(y)
    return f is None or float(f(np.array(float(x)), np.array(float(z)))) > pad


# =============================================================================================== textures and materials
TEXREV = 1
LEVEL = ["#1fb8a4", "#f2b632", "#e8442e", "#27b4ea", "#f0329a", "#ff7a1f", "#d9dde4", "#d9dde4"]   # one color per floor: basement, street, market, slalom, stage, wrecks


def _draw(S):
    from PIL import Image, ImageDraw
    im = Image.new("RGB", (S, S)); return im, ImageDraw.Draw(im)


def _t_deck(size=1024, seed=5, rev=TEXREV, **_):
    """Car park floor, 12 x 12 m a tile: a row of bays 5 m deep behind the column line, a 7 m aisle with polished wheel tracks, rain blown in."""
    X, Y = nz.grid(size); f = tg.n01(size, 48, 3, seed); m = tg.n01(size, 3, 5, seed + 1, warp=0.5); k = tg.n01(size, 11, 4, seed + 2)
    v = 0.50 * (0.82 + 0.22 * m + 0.13 * f + 0.08 * k); a = np.dstack([v * 1.02, v * 1.0, v * 0.965]); h = 0.4 * f + 0.4 * m
    z = (1 - Y) * 12.0; x = X * 12.0                                       # metres; the columns stand at x = 0, z = 6
    for c in (7.4 - 5.0, 9.4 - 5.0 - 5.0 + 0.6):                            # wheel tracks down the aisle
        d = np.abs((z - (c + 0.9) + 6) % 12 - 6); a *= (1 - 0.16 * np.exp(-(d / 0.42) ** 2) * (0.6 + 0.6 * k))[..., None]
    joint = np.minimum(np.abs((x + 3) % 6 - 3), np.abs((z + 3) % 6 - 3)); j = 1 - tg.smooth(0.012, 0.035, joint); a *= (1 - 0.55 * j)[..., None]; h -= 0.6 * j
    worn = tg.n01(size, 9, 5, seed + 5, warp=0.4) * 0.65 + 0.35 * f
    line = (np.abs((x + 1.5) % 3 - 1.5) < 0.065) & (z > 6.0) & (z < 11.0); line |= (np.abs(z - 11.0) < 0.05) & (np.abs((x + 1.5) % 3 - 1.5) < 0.45)
    a = tg.mix(a, np.ones_like(a) * [0.83, 0.82, 0.76], line * tg.smooth(0.34, 0.46, worn) * 0.92)
    r = np.random.default_rng(seed)
    for _i in range(26):                                                    # oil under every parked engine that ever stood here
        cx, cz, q = 1.5 + 3 * r.integers(0, 4) + r.uniform(-0.5, 0.5), r.uniform(6.6, 10.4), r.uniform(0.05, 0.24); d = np.hypot((x - cx + 6) % 12 - 6, (z - cz + 6) % 12 - 6)
        a = tg.mix(a, np.ones_like(a) * [0.15, 0.145, 0.15], tg.smooth(q * 1.3, q * 0.5, d + 0.30 * (k - 0.5)) * 0.48)
    ax, az = x - 6.0, z - 2.5; arrow = ((np.abs(az) < 0.09) & (ax > -1.7) & (ax < 0.9)) | ((ax > 0.55) & (ax < 1.7) & (np.abs(az) < 0.50 * (1.7 - ax) / 1.15)); a = tg.mix(a, np.ones_like(a) * [0.83, 0.82, 0.76], arrow * tg.smooth(0.36, 0.50, worn) * 0.85)
    dust = tg.smooth(0.55, 0.75, tg.n01(size, 24, 4, seed + 21)); a = tg.mix(a, a * [1.16, 1.13, 1.06], dust * 0.5)
    cr = tg._cracks(size, seed + 4, 3, 0.006) * tg.smooth(0.40, 0.62, m); a *= (1 - 0.55 * cr)[..., None]
    wn = tg.n01(size, 5, 6, seed + 9, warp=0.7); wet = tg.smooth(0.545, 0.575, wn); shore = tg.smooth(0.50, 0.545, wn) * (1 - wet); wet = np.maximum(wet, 0.8 * j)
    a *= (1 - 0.17 * wet - 0.06 * shore)[..., None]; a = a * (1 - wet[..., None] * np.array([0.06, 0.02, -0.05]))
    return tg.out(a, h - 0.4 * cr, 0.74 - 0.52 * wet, 0.0, 1 - 0.3 * cr)


def _t_conc(size=512, seed=7, rev=TEXREV, **_):
    """Board-marked concrete, 6 m a tile: planks, panel joints, tie holes, black rain runs, lime bleeding from the joints, a little rust."""
    X, Y = nz.grid(size); f = tg.n01(size, 40, 3, seed); m = tg.n01(size, 3, 5, seed + 1, warp=0.5); n = 24
    b = nz.rand01(np.floor(Y * n).astype(np.int64), np.floor(X * 2 + 0.5 * (np.floor(Y * n) % 2)).astype(np.int64), seed=seed); grain = nz.fbm2(X * 6, Y * 90, 3, seed=seed + 2, period=6) * 0.5 + 0.5
    v = 0.60 * (0.84 + 0.16 * m + 0.08 * f + 0.10 * (b - 0.5) + 0.08 * (grain - 0.5)); e = np.abs((Y * n) % 1 - 0.5); v = v * (1 - 0.13 * tg.smooth(0.42, 0.49, e)); h = 0.4 * b + 0.3 * grain
    jx = np.abs((X * 2) % 1 - 0.5); jy = np.abs((Y * 2) % 1 - 0.5); j = tg.smooth(0.492, 0.497, np.maximum(jx, jy)); v = v * (1 - 0.42 * j); h = h - 0.8 * j
    a = np.dstack([v * 1.02, v * 1.0, v * 0.965])
    tx, ty = (X * 4) % 1 - 0.5, (Y * 4) % 1 - 0.5; hole = np.hypot(tx, ty) < 0.035; a = np.where(hole[..., None], a * 0.42, a); h = np.where(hole, 0, h)
    run = np.repeat(tg.n01(size, 28, 3, seed + 4)[:1], size, 0); down = (Y * 2) % 1; dark = tg.smooth(0.52, 0.80, run * 0.75 + 0.35 * m) * (1 - 0.55 * down)
    a = tg.mix(a, a * [0.46, 0.46, 0.48], dark * 0.78)
    lime = tg.smooth(0.70, 0.80, np.roll(run, 97, 1)) * tg.smooth(0.75, 0.1, down) * tg.smooth(0.45, 0.6, tg.n01(size, 5, 3, seed + 6)); a = tg.mix(a, np.ones_like(a) * [0.80, 0.80, 0.76], lime * 0.6)
    rust = tg.smooth(0.80, 0.88, np.roll(run, 211, 1)) * tg.smooth(0.8, 0.0, down) * tg.smooth(0.55, 0.7, tg.n01(size, 4, 3, seed + 8)); a = tg.mix(a, np.ones_like(a) * [0.46, 0.25, 0.13], rust * 0.7)
    return tg.out(a, h, 0.80 - 0.25 * dark, 0.0, 1 - 0.3 * j)


def _icon(k, S):
    """The picture that names each floor: drop, eye, flame, arrow, bolt, skull."""
    from PIL import Image, ImageDraw
    im = Image.new("L", (S, S), 0); d = ImageDraw.Draw(im); P_ = lambda q: [(S * a, S * b) for a, b in q]; E = lambda x, y, r, c, ry=None: d.ellipse([S * (x - r), S * (y - (ry or r)), S * (x + r), S * (y + (ry or r))], fill=c)   # noqa: E731
    if k == 0:
        d.polygon(P_([(0.5, 0.06), (0.72, 0.46), (0.76, 0.64), (0.24, 0.64), (0.28, 0.46)]), fill=255); E(0.5, 0.66, 0.265, 255); d.pieslice([S * 0.32, S * 0.48, S * 0.68, S * 0.84], 100, 175, fill=0)
    elif k == 1:
        d.polygon(P_([(0.04, 0.5), (0.28, 0.24), (0.5, 0.17), (0.72, 0.24), (0.96, 0.5), (0.72, 0.76), (0.5, 0.83), (0.28, 0.76)]), fill=255); E(0.5, 0.5, 0.22, 0); E(0.5, 0.5, 0.11, 255)
    elif k == 2:
        d.polygon(P_([(0.52, 0.04), (0.60, 0.26), (0.72, 0.20), (0.82, 0.52), (0.74, 0.82), (0.5, 0.96), (0.26, 0.82), (0.18, 0.54), (0.32, 0.36), (0.38, 0.44)]), fill=255); d.polygon(P_([(0.52, 0.46), (0.63, 0.68), (0.5, 0.86), (0.38, 0.68)]), fill=0)
    elif k == 3:
        for x in (0.10, 0.36, 0.62):
            d.polygon(P_([(x, 0.14), (x + 0.14, 0.14), (x + 0.34, 0.5), (x + 0.14, 0.86), (x, 0.86), (x + 0.20, 0.5)]), fill=255)
    elif k == 4:
        d.polygon(P_([(0.60, 0.03), (0.20, 0.56), (0.46, 0.56), (0.36, 0.97), (0.82, 0.38), (0.55, 0.38)]), fill=255)
    else:
        E(0.5, 0.40, 0.34, 255); d.rectangle([S * 0.32, S * 0.60, S * 0.68, S * 0.90], fill=255); E(0.36, 0.44, 0.105, 0); E(0.64, 0.44, 0.105, 0); d.polygon(P_([(0.5, 0.54), (0.56, 0.66), (0.44, 0.66)]), fill=0)
        for x in (0.42, 0.5, 0.58):
            d.line(P_([(x, 0.76), (x, 0.92)]), fill=0, width=max(1, int(S * 0.025)))
    return np.asarray(im, np.float64) / 255.0


def _t_column(size=1024, seed=11, rev=TEXREV, lv=tuple(LEVEL), **_):
    """Eight posts side by side (4 x 2), 2.9 m round and 5.5 m high each: raw concrete, a painted band with the picture of the floor, scraped bumpers."""
    base = _t_conc(size, seed)["albedo"]; W, H = size // 4, size // 2; a = base * 1.04; ht = np.zeros((size, size))
    for k in range(8):
        x0, y0 = (k % 4) * W, (k // 4) * H; yy, xx = np.mgrid[0:H, 0:W]; h = (H - 1 - yy) / H * 5.5; u = xx / W; c = tg.rgb(lv[k]); sl = (slice(y0, y0 + H), slice(x0, x0 + W)); t = a[sl]
        n = tg.n01(H, 7, 5, seed + 3 * k)[:, :W] * 0.6 + tg.n01(H, 40, 2, seed + 3 * k + 1)[:, :W] * 0.4; keep = tg.smooth(0.33, 0.40, n)
        if k < 6:
            band = ((h > 1.35) & (h < 3.55)) | ((h > 3.75) & (h < 3.95)); t = tg.mix(t, np.ones_like(t) * c * (0.80 + 0.35 * n)[..., None], band * keep * 0.96)
            S = int(1.75 / 5.5 * H); ic = _icon(k, S * 3); ic = ic.reshape(S, 3, S, 3).mean((1, 3)); w = int(S * W / (2.9 / 5.5 * H)); ic = ic[:, (np.arange(w) * S / w).astype(int)]
            for cx in (W // 4, 3 * W // 4):
                yb = H - int(2.45 / 5.5 * H) - S // 2; xa = np.arange(cx - w // 2, cx - w // 2 + w) % W; g = ic * keep[yb:yb + S][:, xa]; t[yb:yb + S][:, xa] = 0; sub = tg.mix((np.ones((S, w, 3)) * c * (0.80 + 0.35 * n[yb:yb + S][:, xa])[..., None]) * keep[yb:yb + S][:, xa][..., None] + base[sl][yb:yb + S][:, xa] * (1 - keep[yb:yb + S][:, xa])[..., None], np.ones((S, w, 3)) * [0.075, 0.07, 0.08], g)
                t[np.ix_(np.arange(yb, yb + S), xa)] = sub
        else:
            haz = ((u * 6 + h * 1.6) % 1) < 0.5; b2 = (h < 1.1) & (k == 6); t = tg.mix(t, np.where(haz[..., None], np.array([0.86, 0.66, 0.12]), np.array([0.10, 0.10, 0.10])), b2 * keep * 0.9)
        scrape = (np.abs(h - 0.62) < 0.16) * tg.smooth(0.50, 0.62, tg.n01(H, 5, 3, seed + 5 * k)[:, :W]); t = tg.mix(t, np.ones_like(t) * tg.rgb(["#b9b2a4", "#7d2b22", "#23415c"][k % 3]), scrape * 0.7)
        t = t * (0.62 + 0.38 * tg.smooth(0.0, 0.55, h))[..., None]; a[sl] = t
    return tg.out(a, ht, 0.8, 0.0, 1.0)


def _t_facade(size=1024, seed=24, rev=TEXREV, **_):
    """Tenements, 16 x 16 m a tile, 5 bays by 4 floors: soot-black brick, paired sashes, washing on the sills. Many rooms are lit at this hour."""
    X, Y = nz.grid(size); nx, ny = 5, 4
    cx, cy = np.floor(X * nx).astype(int), np.floor(Y * ny).astype(int); u, v = (X * nx) % 1, (Y * ny) % 1; cid = cy * nx + cx
    b = tg.brick(size, seed, color="#5a3d36", color2="#7a5648", mortar="#55504e", rows=56, cols=24, soot=0.3); a = b["albedo"].copy()
    arch = 0.17 + 0.05 * (2 * np.abs(u - 0.5) / 0.44) ** 2 * (cy % 2 == 1); sur = (np.abs(u - 0.5) < 0.29) & (v > arch - 0.055) & (v < 0.86); win = (np.abs(u - 0.5) < 0.22) & (v > arch) & (v < 0.79)
    sill = (np.abs(u - 0.5) < 0.33) & (np.abs(v - 0.825) < 0.024); band = (v < 0.035) | (v > 0.98)
    stone = np.array([0.50, 0.48, 0.46]) * (0.84 + 0.24 * tg.n01(size, 20, 3, seed + 1))[..., None]; a = np.where((sur | sill | band)[..., None], stone, a); a = np.where(((v > 0.849) & (v < 0.90) & (np.abs(u - 0.5) < 0.34))[..., None], a * 0.6, a)
    rid = nz.rand01(cx, cy, seed=seed + 3); glass = np.array([0.075, 0.11, 0.17]) + 0.10 * tg.smooth(0.35, 0.95, (u * 0.8 + 1 - v))[..., None] * np.array([0.8, 1.0, 1.3]); a = np.where(win[..., None], glass, a)
    curt = win & (np.abs(u - 0.5) > 0.09 + 0.10 * rid) & (rid > 0.2); fold = 0.5 + 0.5 * np.sin(u * 210); cc = np.where((rid > 0.6)[..., None], np.array([0.34, 0.29, 0.25]), np.array([0.26, 0.13, 0.14])); a = np.where(curt[..., None], cc * (0.55 + 0.35 * fold)[..., None], a)
    bars = win & ((np.abs(u - 0.5) < 0.014) | (np.abs(v - (arch + 0.30)) < 0.010) | (np.abs(u - 0.5) > 0.206) | (v < arch + 0.013) | (v > 0.778)); a[bars] = [0.44, 0.42, 0.41]
    board = np.isin(cid, [6, 13]) & win; a = np.where(board[..., None], np.array([0.33, 0.26, 0.19]) * (0.65 + 0.45 * (np.abs((v * 9) % 1 - 0.5) > 0.06))[..., None], a)
    warm = {0: (1.0, 0.62, 0.26), 3: (1.0, 0.72, 0.38), 7: (1.0, 0.56, 0.22), 9: (0.45, 0.72, 0.95), 11: (1.0, 0.66, 0.30), 14: (1.0, 0.50, 0.30), 17: (1.0, 0.70, 0.34), 19: (0.92, 0.80, 0.52)}; e = np.zeros_like(a)
    for q, c in warm.items():
        l = (cid == q) & win & ~bars; g = (0.62 + 0.5 * np.exp(-(((u - 0.5) / 0.20) ** 2 + ((v - 0.36) / 0.30) ** 2))) * np.where(curt, 0.55 + 0.25 * fold, 1.0); furn = (v > 0.62 + 0.05 * np.sin(u * 23 + q)) & ~curt; g = np.where(furn, g * 0.35, g); e = np.where(l[..., None], np.array(c) * g[..., None], e); a = np.where(l[..., None], a * 0.3, a)
    m = tg.n01(size, 5, 4, seed + 6); run = np.repeat(tg.n01(size, 34, 3, seed + 7)[:1], size, 0); a = a * (0.72 + 0.44 * m)[..., None] * (1 - 0.30 * tg.smooth(0.55, 0.8, run) * ~win)[..., None]
    return tg.out(a, 0.5 + 0 * X, np.where(win, 0.18, 0.85), 0.0, 1.0, emission=e)


def _halftone(size, n, val, ang=0.5):
    X, Y = nz.grid(size); u, v = (X * math.cos(ang) + Y * math.sin(ang)) * n, (-X * math.sin(ang) + Y * math.cos(ang)) * n
    return np.hypot(u % 1 - 0.5, v % 1 - 0.5) < 0.62 * np.sqrt(np.clip(val, 0, 1))


def _t_mural(size=1024, seed=30, rev=TEXREV, **_):
    """Four painted walls, 2 x 2: the road painter's portrait, the hand with the eye, the crow and the wheel, the burning cassette. No words."""
    from PIL import Image, ImageDraw
    W = size // 2; S = W * 2; out_ = np.zeros((size, size, 3)); ink = (18, 15, 20)
    for k in range(4):
        bg = ["#6f3bd1", "#0f2b3a", "#e6d9bd", "#1a1420"][k]; im = Image.new("RGB", (S, S), bg); d = ImageDraw.Draw(im); P_ = lambda q: [(S * a, S * b) for a, b in q]                                        # noqa: E731
        E = lambda x, y, r, c, o=0, ry=None: d.ellipse([S * (x - r), S * (y - (ry or r)), S * (x + r), S * (y + (ry or r))], fill=c, outline=ink if o else None, width=int(S * o))                       # noqa: E731
        G_ = lambda q, c, o=0.014: (d.polygon(P_(q), fill=c), d.line(P_(list(q) + [q[0], q[1]]), fill=ink, width=int(S * o), joint="curve"))                                                          # noqa: E731
        if k == 0:                                                          # a hooded face behind a gas mask, in a ring of road paint
            ac = "#a8ff1e"; n = 34
            ring_ = [(0.5 + (0.485 if i % 4 < 2 else 0.43) * math.cos(2 * math.pi * i / (4 * n) * 1.0), 0.5 + (0.485 if i % 4 < 2 else 0.43) * math.sin(2 * math.pi * i / (4 * n))) for i in range(4 * n)]; G_(ring_, ac); E(0.5, 0.5, 0.36, "#3a1c78", 0.014)
            G_([(0.5, 0.06), (0.72, 0.22), (0.80, 0.56), (0.90, 0.98), (0.10, 0.98), (0.20, 0.56), (0.28, 0.22)], "#8f5cf0", 0.018); G_([(0.5, 0.06), (0.545, 0.26), (0.5, 0.30), (0.455, 0.26)], ac)
            G_([(0.5, 0.26), (0.66, 0.36), (0.70, 0.60), (0.60, 0.80), (0.40, 0.80), (0.30, 0.60), (0.34, 0.36)], "#1b1524", 0.016)
            for x in (0.405, 0.595):
                E(x, 0.47, 0.088, ac, 0.014); E(x, 0.47, 0.055, "#efe6cf"); E(x + 0.012, 0.475, 0.022, "#1b1524")
            E(0.5, 0.63, 0.055, "#8a8394", 0.012); E(0.5, 0.63, 0.022, "#1b1524")
            for sx in (-1, 1):
                E(0.5 + sx * 0.215, 0.715, 0.10, ac, 0.014); E(0.5 + sx * 0.215, 0.715, 0.062, "#1b1524")
                for q in range(-2, 3):
                    d.line(P_([(0.5 + sx * 0.215 + 0.022 * q, 0.68), (0.5 + sx * 0.215 + 0.022 * q, 0.75)]), fill="#a8ff1e", width=int(S * 0.007))
        elif k == 1:                                                        # an open hand with an eye in its palm, rays behind
            for q in range(18):
                a0 = 2 * math.pi * q / 18
                if q % 2:
                    d.polygon(P_([(0.5, 0.56), (0.5 + math.cos(a0), 0.56 + math.sin(a0)), (0.5 + math.cos(a0 + 0.349), 0.56 + math.sin(a0 + 0.349))]), fill="#17495c")
            for (x, y, w, h, t) in ((0.33, 0.20, 0.085, 0.40, -9), (0.445, 0.10, 0.09, 0.48, -3), (0.56, 0.11, 0.09, 0.47, 4), (0.67, 0.21, 0.08, 0.38, 11)):
                c, s_ = math.cos(math.radians(t)), math.sin(math.radians(t)); cx_, cy_ = x + 0.02, y + h; pts = [(-w / 2, -h), (-w * 0.25, -h - 0.035), (w * 0.25, -h - 0.035), (w / 2, -h), (w / 2, 0), (-w / 2, 0)]; G_([(cx_ + px * c - py * s_, cy_ + px * s_ + py * c) for px, py in pts], "#ffb53a", 0.014)
            G_([(0.28, 0.56), (0.10, 0.50), (0.07, 0.56), (0.24, 0.74), (0.36, 0.93), (0.66, 0.93), (0.74, 0.72), (0.73, 0.55), (0.5, 0.50)], "#ffb53a", 0.014); d.polygon(P_([(0.31, 0.565), (0.71, 0.565), (0.71, 0.60), (0.31, 0.62)]), fill="#ffb53a")
            G_([(0.33, 0.71), (0.42, 0.62), (0.52, 0.60), (0.62, 0.63), (0.69, 0.71), (0.62, 0.79), (0.51, 0.82), (0.41, 0.80)], "#efe6cf", 0.012); E(0.51, 0.71, 0.082, "#e0285e", 0.010); E(0.51, 0.71, 0.036, "#120f14")
        elif k == 2:                                                        # a crow on a burning wheel
            E(0.46, 0.66, 0.30, "#e23a22", 0.016); E(0.46, 0.66, 0.215, "#e6d9bd", 0.014); E(0.46, 0.66, 0.07, "#e23a22", 0.012)
            for q in range(8):
                a0 = math.pi * q / 4 + 0.2; d.line(P_([(0.46 + 0.07 * math.cos(a0), 0.66 + 0.07 * math.sin(a0)), (0.46 + 0.215 * math.cos(a0), 0.66 + 0.215 * math.sin(a0))]), fill=ink, width=int(S * 0.018))
            for (x, h) in ((0.18, 0.20), (0.28, 0.32), (0.70, 0.26), (0.80, 0.16)):
                G_([(x - 0.05, 0.62), (x - 0.02, 0.62 - h), (x + 0.03, 0.60 - h * 0.5), (x + 0.07, 0.62 - h * 0.9), (x + 0.07, 0.66)], "#ffae2b", 0.010)
            G_([(0.30, 0.38), (0.20, 0.10), (0.36, 0.20), (0.44, 0.04), (0.52, 0.22), (0.64, 0.20), (0.72, 0.13), (0.82, 0.16), (0.95, 0.22), (0.80, 0.25), (0.72, 0.34), (0.58, 0.44), (0.40, 0.46), (0.16, 0.52)], "#17131c", 0.010); E(0.755, 0.185, 0.020, "#ffae2b")
        else:                                                               # a cassette in a star-burst, on fire
            pts = [(0.5 + (0.49 if q % 2 == 0 else 0.33) * math.cos(math.pi * q / 13), 0.5 + (0.47 if q % 2 == 0 else 0.31) * math.sin(math.pi * q / 13)) for q in range(26)]; G_(pts, "#ff2e97", 0.012)
            G_([(0.20, 0.34), (0.80, 0.34), (0.80, 0.70), (0.20, 0.70)], "#ffc22e", 0.018); G_([(0.26, 0.40), (0.74, 0.40), (0.74, 0.57), (0.26, 0.57)], "#efe6cf", 0.012)
            for x in (0.37, 0.63):
                E(x, 0.485, 0.058, "#1a1420"); E(x, 0.485, 0.024, "#efe6cf")
            d.rectangle([S * 0.44, S * 0.455, S * 0.56, S * 0.515], fill="#1a1420"); G_([(0.34, 0.70), (0.38, 0.60), (0.62, 0.60), (0.66, 0.70)], "#ff2e97", 0.012)
            for (x, h) in ((0.27, 0.16), (0.40, 0.24), (0.52, 0.18), (0.63, 0.27), (0.73, 0.15)):
                G_([(x - 0.05, 0.34), (x - 0.01, 0.34 - h), (x + 0.02, 0.34 - h * 0.45), (x + 0.05, 0.34 - h * 0.8), (x + 0.06, 0.34)], "#ff6a1c", 0.008)
        a = np.asarray(im.resize((W, W), Image.LANCZOS), np.float64) / 255.0; m = tg.n01(W, 4, 5, seed + k); f = tg.n01(W, 60, 2, seed + k + 9); X, Y = nz.grid(W)
        dots = _halftone(W, 64, 0.42 * tg.smooth(0.25, 1.0, Y) * (0.6 + 0.8 * m)); a = np.where(dots[..., None], a * 0.62, a); a = a * (0.80 + 0.26 * m + 0.10 * f)[..., None]
        run = np.repeat(tg.n01(W, 26, 3, seed + 40 + k)[:1], W, 0); a = tg.mix(a, a * 0.5, tg.smooth(0.62, 0.85, run) * 0.5); chip = tg.smooth(0.70, 0.76, tg.n01(W, 10, 5, seed + 50 + k, warp=0.5)); a = tg.mix(a, np.ones_like(a) * [0.42, 0.41, 0.40] * (0.8 + 0.4 * f)[..., None], chip * 0.85)
        out_[(k // 2) * W:(k // 2 + 1) * W, (k % 2) * W:(k % 2 + 1) * W] = a
    return tg.out(out_, None, 0.85)


DECAL = dict(cassette=0, fist=1, bolt=2, eye=3, rat=4, sun=5, wheel=6, speaker=7, vandal=8, crown=9, arrows=10, face=11, blob=12, stain=13, rings=14, skid=15)


def _t_decal(size=1024, seed=40, rev=TEXREV, **_):
    """4 x 4 atlas: eight gig posters without a word, sprayed marks, worn road arrows, rain rings, oil and tire marks."""
    from PIL import Image, ImageDraw, ImageFilter
    cell = size // 4; S = cell * 3; alb = np.zeros((size, size, 3)); alpha = np.zeros((size, size)); r = np.random.default_rng(seed); ink = "#141017"
    for k in range(16):
        ro, co = divmod(k, 4); sl = (slice(ro * cell, (ro + 1) * cell), slice(co * cell, (co + 1) * cell)); yy, xx = np.mgrid[0:cell, 0:cell] / float(cell); n1 = tg.n01(cell, 6, 4, seed + 7 * k); n2 = tg.n01(cell, 40, 2, seed + 7 * k + 1); P_ = lambda q: [(S * a, S * b) for a, b in q]   # noqa: E731
        if k < 8:
            im = Image.new("RGB", (S, S), ["#ff2e97", "#e9dcc4", "#17131c", "#f2b632", "#a8ff1e", "#e8442e", "#e9dcc4", "#27b4ea"][k]); d = ImageDraw.Draw(im); E = lambda x, y, q, c, ry=None: d.ellipse([S * (x - q), S * (y - (ry or q)), S * (x + q), S * (y + (ry or q))], fill=c)   # noqa: E731
            burst = lambda c, n, x=0.5, y=0.5: [d.polygon(P_([(x, y), (x + 1.5 * math.cos(2 * math.pi * q / n), y + 1.5 * math.sin(2 * math.pi * q / n)), (x + 1.5 * math.cos(2 * math.pi * (q + 0.5) / n), y + 1.5 * math.sin(2 * math.pi * (q + 0.5) / n))]), fill=c) for q in range(n)]   # noqa: E731
            if k == 0:
                burst("#17131c", 14); d.rounded_rectangle([S * 0.14, S * 0.30, S * 0.86, S * 0.74], radius=S * 0.05, fill="#ffc22e", outline=ink, width=int(S * 0.03)); d.rectangle([S * 0.24, S * 0.38, S * 0.76, S * 0.56], fill="#e9dcc4")
                for x in (0.37, 0.63):
                    E(x, 0.47, 0.065, ink); E(x, 0.47, 0.025, "#e9dcc4")
                d.polygon(P_([(0.30, 0.74), (0.35, 0.62), (0.65, 0.62), (0.70, 0.74)]), fill=ink)
            elif k == 1:
                burst("#e8442e", 12, 0.5, 0.9); d.rounded_rectangle([S * 0.36, S * 0.50, S * 0.66, S * 1.05], radius=S * 0.04, fill=ink); d.rounded_rectangle([S * 0.26, S * 0.24, S * 0.74, S * 0.60], radius=S * 0.08, fill=ink)
                for q in range(4):
                    d.rounded_rectangle([S * (0.28 + 0.113 * q), S * 0.20, S * (0.375 + 0.113 * q), S * 0.44], radius=S * 0.04, fill="#e9dcc4", outline=ink, width=int(S * 0.018))
                d.rounded_rectangle([S * 0.24, S * 0.44, S * 0.60, S * 0.54], radius=S * 0.05, fill="#e9dcc4", outline=ink, width=int(S * 0.018))
            elif k == 2:
                burst("#4b2a96", 10, 0.5, 0.45); d.polygon(P_([(0.64, 0.05), (0.18, 0.56), (0.45, 0.56), (0.32, 0.95), (0.84, 0.38), (0.55, 0.38)]), fill="#a8ff1e")
            elif k == 3:
                for q in range(6):
                    E(0.5, 0.52, 0.62 - 0.09 * q, ink if q % 2 else "#f2b632")
                d.polygon(P_([(0.08, 0.52), (0.30, 0.32), (0.5, 0.26), (0.70, 0.32), (0.92, 0.52), (0.70, 0.72), (0.5, 0.78), (0.30, 0.72)]), fill="#e9dcc4", outline=ink); E(0.5, 0.52, 0.17, "#e8442e"); E(0.5, 0.52, 0.08, ink)
            elif k == 4:
                E(0.44, 0.62, 0.30, ink, 0.22); d.polygon(P_([(0.60, 0.50), (0.90, 0.40), (0.95, 0.47), (0.70, 0.72)]), fill=ink); E(0.62, 0.40, 0.10, ink); E(0.62, 0.40, 0.055, "#ff2e97"); E(0.78, 0.48, 0.022, "#e8442e"); d.arc([S * -0.05, S * 0.30, S * 0.45, S * 0.95], 90, 250, fill=ink, width=int(S * 0.035)); d.polygon(P_([(0.50, 0.30), (0.47, 0.12), (0.56, 0.20), (0.62, 0.08), (0.68, 0.20), (0.77, 0.12), (0.74, 0.31)]), fill="#ff2e97")
            elif k == 5:
                burst("#f2b632", 16, 0.5, 0.62); E(0.5, 0.62, 0.25, "#17131c"); d.rectangle([0, S * 0.70, S, S], fill="#17131c")
                for q in range(5):
                    d.polygon(P_([(0.5 - 0.02 - 0.012 * q, 0.70 + 0.055 * q), (0.5 + 0.02 + 0.012 * q, 0.70 + 0.055 * q), (0.5 + 0.03 + 0.014 * q, 0.735 + 0.055 * q), (0.5 - 0.03 - 0.014 * q, 0.735 + 0.055 * q)]), fill="#e9dcc4")
            elif k == 6:
                burst("#27b4ea", 9, 0.2, 0.2); E(0.5, 0.52, 0.36, ink); E(0.5, 0.52, 0.25, "#e9dcc4"); E(0.5, 0.52, 0.08, ink)
                for q in range(7):
                    a0 = 2 * math.pi * q / 7; d.line(P_([(0.5, 0.52), (0.5 + 0.25 * math.cos(a0), 0.52 + 0.25 * math.sin(a0))]), fill=ink, width=int(S * 0.035))
                d.polygon(P_([(0.02, 0.88), (0.98, 0.80), (0.98, 0.93), (0.02, 0.98)]), fill="#ff2e97")
            else:
                d.rounded_rectangle([S * 0.24, S * 0.08, S * 0.76, S * 0.94], radius=S * 0.03, fill=ink)
                for (y, q) in ((0.66, 0.21), (0.29, 0.13)):
                    E(0.5, y, q, "#e9dcc4"); E(0.5, y, q * 0.80, "#17131c"); E(0.5, y, q * 0.36, "#ff2e97")
                for q in range(3):
                    d.arc([S * (0.60 + 0.08 * q - 0.2), S * 0.06, S * (0.92 + 0.08 * q), S * 0.60], -50, 50, fill="#17131c", width=int(S * 0.025)); d.arc([S * (0.08 - 0.08 * q), S * 0.06, S * (0.60 - 0.08 * q), S * 0.60], 130, 230, fill="#17131c", width=int(S * 0.025))
            a = np.asarray(im.resize((cell, cell), Image.LANCZOS), np.float64) / 255.0; a *= (0.74 + 0.34 * n1 + 0.10 * n2)[..., None]; dots = _halftone(cell, 34, 0.30 * n1); a = np.where(dots[..., None], a * 0.72, a)
            crease = (np.abs(xx - 0.5) < 0.006) | (np.abs(yy - 0.5) < 0.006); a[crease] = a[crease] * 0.7 + 0.25; edge = np.minimum(np.minimum(xx, 1 - xx), np.minimum(yy, 1 - yy)); tear = edge - 0.010 - 0.12 * np.clip(n1 - 0.55, 0, 1) - 0.40 * np.clip(n1 - 0.58, 0, 1) * (yy > 0.6)
            a = tg.mix(a, np.ones_like(a) * [0.78, 0.76, 0.70], (1 - tg.smooth(0.0, 0.022, tear)) * 0.8); alb[sl] = a; alpha[sl] = tg.smooth(-0.004, 0.004, tear); continue
        im = Image.new("L", (S, S), 0); d = ImageDraw.Draw(im); w = int(S * 0.05); E = lambda x, y, q, c=255: d.ellipse([S * (x - q), S * (y - q), S * (x + q), S * (y + q)], fill=c); col, sprayed = "#a8ff1e", True   # noqa: E731
        if k == 8:                                                          # the road painter's mark: a cog and two goggles
            for q in range(13):
                a0 = 2 * math.pi * q / 13; d.line(P_([(0.5 + 0.36 * math.cos(a0), 0.5 + 0.36 * math.sin(a0)), (0.5 + 0.455 * math.cos(a0), 0.5 + 0.455 * math.sin(a0))]), fill=255, width=int(S * 0.07))
            E(0.5, 0.5, 0.39); E(0.5, 0.5, 0.30, 0); E(0.38, 0.47, 0.105); E(0.62, 0.47, 0.105); E(0.38, 0.47, 0.055, 0); E(0.62, 0.47, 0.055, 0); d.line(P_([(0.38, 0.66), (0.62, 0.66)]), fill=255, width=w)
        elif k == 9:
            col = "#ff2e97"; d.line(P_([(0.14, 0.76), (0.12, 0.30), (0.34, 0.52), (0.5, 0.18), (0.66, 0.52), (0.88, 0.30), (0.86, 0.76), (0.14, 0.76)]), fill=255, width=int(S * 0.065), joint="curve")
            for x in (0.12, 0.5, 0.88):
                E(x, 0.17 if x == 0.5 else 0.28, 0.05)
        elif k == 10:
            col = "#ddd8ca"; sprayed = False
            for y in (0.10, 0.40, 0.70):
                d.polygon(P_([(0.5, y), (0.86, y + 0.20), (0.86, y + 0.31), (0.5, y + 0.11), (0.14, y + 0.31), (0.14, y + 0.20)]), fill=255)
        elif k == 11:
            col = "#27d4ff"; d.arc([S * 0.12, S * 0.10, S * 0.88, S * 0.86], 0, 360, fill=255, width=w)
            for x in (0.35, 0.65):
                d.line(P_([(x - 0.08, 0.32), (x + 0.08, 0.48)]), fill=255, width=w); d.line(P_([(x + 0.08, 0.32), (x - 0.08, 0.48)]), fill=255, width=w)
            d.line(P_([(0.28, 0.66), (0.36, 0.60), (0.43, 0.68), (0.50, 0.60), (0.57, 0.68), (0.64, 0.60), (0.72, 0.66)]), fill=255, width=w, joint="curve")
        elif k == 12:                                                       # fat sprayed shapes, two colors, black line: a tag that says nothing
            col_ = Image.new("RGB", (S, S), "#ff7a1f"); dc = ImageDraw.Draw(col_); sh = [[(0.05, 0.60), (0.10, 0.28), (0.26, 0.22), (0.32, 0.45), (0.22, 0.52), (0.34, 0.70), (0.14, 0.78)], [(0.33, 0.30), (0.50, 0.18), (0.60, 0.36), (0.50, 0.50), (0.62, 0.70), (0.42, 0.80), (0.36, 0.58)], [(0.60, 0.24), (0.78, 0.20), (0.74, 0.40), (0.94, 0.36), (0.96, 0.66), (0.78, 0.80), (0.66, 0.66), (0.70, 0.52)]]
            for q, p in enumerate(sh):
                d.polygon(P_(p), fill=255); d.line(P_(p + [p[0], p[1]]), fill=255, width=int(S * 0.09), joint="curve"); dc.line(P_(p + [p[0], p[1]]), fill=ink, width=int(S * 0.09), joint="curve"); dc.polygon(P_(p), fill=["#ff7a1f", "#ffd23a", "#ff7a1f"][q]); dc.line(P_([p[1], p[2]]), fill="#fff2d0", width=int(S * 0.02))
            a = np.asarray(im.filter(ImageFilter.GaussianBlur(S * 0.004)).resize((cell, cell), Image.LANCZOS), np.float64) / 255.0; alb[sl] = np.asarray(col_.resize((cell, cell), Image.LANCZOS), np.float64) / 255.0 * (0.80 + 0.3 * n1)[..., None]; alpha[sl] = a * (0.75 + 0.4 * n2); continue
        elif k == 13:
            rr = np.hypot(xx - 0.5, yy - 0.5) + 0.20 * (n1 - 0.5); alb[sl] = np.array([0.045, 0.045, 0.055]); alpha[sl] = np.clip((0.42 - rr) * 7 + 0.4 * (n2 - 0.5), 0, 1) * (np.minimum(np.minimum(xx, 1 - xx), np.minimum(yy, 1 - yy)) > 0.01); continue
        elif k == 14:                                                       # where the drops hit
            rr = np.zeros((cell, cell))
            for (x, y, q) in ((0.30, 0.32, 0.19), (0.72, 0.27, 0.12), (0.64, 0.70, 0.23), (0.20, 0.76, 0.10)):
                dd = np.hypot(xx - x, yy - y)
                for (t, ww) in ((1.0, 0.006), (0.62, 0.005), (0.28, 0.005)):
                    rr = np.maximum(rr, (np.abs(dd - q * t) < ww) * 1.0)
            alb[sl] = np.array([0.62, 0.74, 0.90]); alpha[sl] = rr; continue
        else:
            for x in (0.24, 0.40):
                d.line(P_([(x + 0.36 * t + 0.10 * math.sin(5 * t), t) for t in np.linspace(0.03, 0.97, 24)]), fill=255, width=int(S * 0.055), joint="curve")
            col, sprayed = "#0e0d10", False
        a = np.asarray(im.filter(ImageFilter.GaussianBlur(S * (0.006 if sprayed else 0.003))).resize((cell, cell), Image.LANCZOS), np.float64) / 255.0
        if sprayed:                                                         # drips
            for _i in range(9):
                cx = int(r.integers(int(cell * 0.12), int(cell * 0.88))); hit = np.flatnonzero(a[:, cx] > 0.6)
                if len(hit):
                    y0 = hit[-1]; y1 = min(cell - 6, y0 + int(cell * r.uniform(0.05, 0.22))); a[y0:y1, cx:cx + 3] = 1.0
        a = np.clip(a * ((0.80 + 0.45 * n1) if sprayed else (0.45 + 0.95 * n1 * n2 * 2.2)), 0, 1); a *= np.clip(np.minimum(np.minimum(xx, 1 - xx), np.minimum(yy, 1 - yy)) / 0.02, 0, 1); alb[sl] = tg.rgb(col) * (0.82 + 0.3 * n1)[..., None]; alpha[sl] = a
    return tg.out(alb, alpha * 0.2, 0.75, 0.0, 1.0, alpha=alpha)


def _soot(size, seed, amount=0.5):
    """0..1 soot: big blotches with long vertical licks."""
    X, Y = nz.grid(size)
    big = nz.tile_fbm(size, 2, 4, seed=seed, warp=0.6) * 0.5 + 0.5
    lick = nz.tile_fbm(size, 6, 3, seed=seed + 5) * 0.5 + 0.5
    return tg.smooth(1 - amount, 1.25 - amount * 0.5, big * 0.75 + lick * 0.35)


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


def _t_brick(size=512, seed=9, rev=TEXREV, **_):
    d = tg.brick(size, seed, color="#6f4437", color2="#9a6650", mortar="#6d6660", rows=22, cols=8, soot=0.0)
    m = tg.n01(size, 3, 5, seed + 2); lime = tg.smooth(0.62, 0.8, tg.n01(size, 5, 4, seed + 3, warp=0.7))
    a = d["albedo"] * (0.82 + 0.34 * m)[..., None]
    a = tg.mix(a, np.ones_like(a) * [0.62, 0.58, 0.55], lime * 0.35)
    a = tg.mix(a, np.ones_like(a) * [0.14, 0.12, 0.125], _soot(size, seed + 4, 0.42) * 0.35)
    d["albedo"] = np.clip(a * 1.12, 0, 1)
    return d


def _t_iron(size=512, seed=22, rev=TEXREV, **_):
    """Painted steel, light grey so vertex tints colour it: chips, rust streaks, seams every half tile."""
    d = tg.painted_metal(size, seed, color="#c6c2bd", metal_color="#8a8680", wear=0.32, panels=2, roughness=0.52)
    rust = tg.smooth(0.58, 0.74, tg.n01(size, 5, 5, seed + 4, warp=0.7))
    a = tg.mix(d["albedo"], tg.ramp(tg.n01(size, 16, 3, seed + 5), [(0, "#3a1e12"), (1, "#8c4a24")]), rust * 0.75)
    a = tg.mix(a, np.ones_like(a) * [0.12, 0.11, 0.11], _soot(size, seed + 6, 0.38) * 0.6)
    d["albedo"] = a; d["metal"] = d["metal"] * 0.4 * (1 - rust); d["rough"] = np.clip(d["rough"] + 0.3 * rust, 0, 1)
    return d


def _t_ply(size=512, seed=3, rev=TEXREV, **_):
    d = tg.wood_planks(size, seed, color="#a9835a", dark="#6a4a30", planks=8, gap=0.006); m = tg.n01(size, 4, 5, seed + 5, warp=0.6); a = d["albedo"] * (0.70 + 0.45 * m)[..., None]
    a = tg.mix(a, np.ones_like(a) * [0.20, 0.17, 0.16], tg.smooth(0.66, 0.84, tg.n01(size, 3, 4, seed + 6)) * 0.7); return tg.out(a, d["height"], 0.62 + 0.2 * m, 0.0, d["ao"])


def _t_cloth(size=256, seed=12, rev=TEXREV, **_):
    X, Y = nz.grid(size); fold = 0.5 + 0.5 * np.sin(2 * np.pi * (X * 5 + 0.16 * nz.tile_fbm(size, 2, 3, seed=seed))); w = tg.n01(size, 3, 4, seed + 2); v = 0.58 + 0.34 * fold + 0.10 * (w - 0.5); a = np.dstack([v, v * 0.985, v * 0.97])
    return tg.out(tg.mix(a, a * 0.55, tg.smooth(0.62, 0.8, tg.n01(size, 4, 4, seed + 3)) * 0.5), fold, 0.9, 0.0, 1.0)


def _t_grate(size=256, seed=14, rev=TEXREV, **_):
    X, Y = nz.grid(size); u, v = np.abs((X * 8) % 1 - 0.5), np.abs((Y * 4) % 1 - 0.5); bar = (u > 0.36) | (v > 0.42); n = tg.n01(size, 6, 4, seed); a = tg.ramp(n, [(0, "#4a4644"), (0.6, "#7d7872"), (1, "#8f5a38")])
    return tg.out(a, None, 0.6, 0.0, 1.0, alpha=bar * 1.0)


CUSTOM = {"ms_deck": _t_deck, "ms_conc": _t_conc, "ms_column": _t_column, "ms_facade": _t_facade, "ms_mural": _t_mural, "ms_decal": _t_decal, "ms_ply": _t_ply, "ms_cloth": _t_cloth, "ms_grate": _t_grate, "ms_asphalt": _t_asphalt, "ms_brick": _t_brick, "ms_iron": _t_iron}
tg.GENERATORS.update(CUSTOM)


def custom_mat(name, gen, tile, size=512, params=None, **kw):
    p = {"code": hashlib.sha1((inspect.getsource(CUSTOM[gen]) + (inspect.getsource(_icon) + inspect.getsource(_t_conc) if gen == "ms_column" else "")).encode()).hexdigest()[:10]} if gen in CUSTOM else {}
    p.update(params or {})
    return mf.Material(name, gen=gen, params=p, tile=tile, size=size, **kw)


MAT.update(
    deck=custom_mat("deck_concrete_wet", "ms_deck", 12.0, size=1024, normal=0.0),
    conc=custom_mat("board_concrete", "ms_conc", 6.0, bump=0.6, normal=0.6),
    column=custom_mat("column_concrete", "ms_column", 1.0, size=1024, normal=0.0),
    asphalt=custom_mat("asphalt_wet", "ms_asphalt", 9.0, bump=0.5, normal=0.5),
    facade=custom_mat("tenement_brick", "ms_facade", 16.0, size=1024, normal=0.0, emission=(1, 1, 1), energy=0.95),
    brick=custom_mat("brick_soot", "ms_brick", 4.5, normal=0.0),
    iron=custom_mat("painted_iron_metal", "ms_iron", 3.0, bump=0.6, normal=0.6),
    ply=custom_mat("plywood_boards", "ms_ply", 3.2, normal=0.0),
    cloth=custom_mat("cloth_fabric", "ms_cloth", 2.4, size=256, normal=0.0, cull="off"),
    grate=custom_mat("steel_grate_metal", "ms_grate", 1.6, size=256, normal=0.0, cull="off", transparency="cutout", alpha_cutoff=0.5),
    mural=custom_mat("mural_paint_concrete", "ms_mural", 1.0, size=1024, normal=0.0, cull="off"),
    decal=custom_mat("spray_paper_decal", "ms_decal", 1.0, size=1024, normal=0.0, transparency="cutout", alpha_cutoff=0.45),
    paint=mf.Material("car_paint_metal", tint="#ffffff", roughness=0.30, metallic=0.0),
    glass=mf.Material("dark_glass", tint="#0d1622", roughness=0.08, metallic=0.0),
    glow=mf.Material("lamp_glow", unshaded=True, cull="off"),
    beam=mf.Material("light_beam_air", unshaded=True, cull="off", transparency="blend"),
    water=mf.Material("flood_water", tint="#0c1a22", roughness=0.05, metallic=0.0),
    lake=mf.Material("lake_water", tint="#0c1a22", roughness=0.78, metallic=0.0),          # the game mirrors the open sky in smooth water, even under a ceiling
)
s.pad_mat = MAT["iron"]
FLATMATS = ("column", "facade", "brick", "ply", "cloth", "grate", "mural", "decal")       # no roughness, metal or occlusion maps: texture memory saved


def trim_textures(out):
    from PIL import Image
    mp = os.path.join(out, "map.json"); man = json.load(open(mp)); drop = set()
    for r in man["materials"]:
        if r["name"] in [MAT[q].name for q in FLATMATS]:
            for k in ("roughnessMap", "metallicMap", "occlusionMap"):
                drop.add(r.get(k, "")); r[k] = ""
            r["roughness"] = 0.82; r["metallic"] = 0.0
        if r["name"] == MAT["deck"].name and r.get("roughnessMap"):         # half the floor's roughness detail is plenty
            p = os.path.join(out, r["roughnessMap"]); im = Image.open(p); im.resize((512, 512), Image.LANCZOS).save(p)
    json.dump(man, open(mp, "w"), separators=(",", ":"))
    for f in drop - {""}:
        os.remove(os.path.join(out, f))


# =============================================================================================== small kit
AMBER, HOT, SODIUM, ACID, MAGENTA, RED, TEAL, CYAN, PINK, MOONW, VIOLET = ("#ffb84a", "#ffe2a8", "#ff9a36", "#a8ff1e", "#ff2e97", "#ff2a22", "#22d6b8", "#38c8ff", "#ff7ab0", "#cfe0ff", "#8f5cf0")
DEADBULB, BLACK, STEEL, RUSTY, CRANE = (0.24, 0.24, 0.27), (0.15, 0.15, 0.17), (0.46, 0.48, 0.52), (0.50, 0.31, 0.21), (0.98, 0.62, 0.12)
GOLD = (1.0, 0.8, 0.4)


def weather(m, amt=1.0):
    """Big slow stains in the vertex colors so that a texture never repeats visibly, and soot above every fire."""
    p = m.P.astype(float); n1 = nz.fbm3(p[:, 0] / 19.0, p[:, 1] / 11.0, p[:, 2] / 19.0, 3, seed=61); n2 = nz.fbm3(p[:, 0] / 6.0, p[:, 1] / 5.0, p[:, 2] / 6.0, 2, seed=67)
    k = np.clip(1.04 + 0.42 * n1 + 0.20 * n2, 0.55, 1.35)
    for (x, y, z, rx, ry, rz) in SCORCH:
        dy = p[:, 1] - y; r = np.hypot((p[:, 0] - x) / rx, (p[:, 2] - z) / rz); up = np.where(dy > 0, dy / ry, -dy / (0.35 * ry)); k = k * (1 - 0.80 * np.exp(-(np.maximum(r + 0.45 * n2, 0) ** 2) * 1.5 - up ** 2 * 1.2))
    m.C[:, :3] = (m.C[:, :3] * (1 + (k - 1) * amt)[:, None]).astype(np.float32)
    return m


WEATHERED = ("deck", "conc", "asphalt", "facade", "brick")


def add(mesh, mat, collide="mesh", **kw):
    if mesh is None or mesh.nt == 0:
        return None
    if mat in WEATHERED:
        weather(mesh)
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


def spline(pts, closed=False, ds=1.0):
    p = mf.catmull_rom([tuple(q) for q in pts], 14, closed=closed)
    if closed and np.linalg.norm(p[0] - p[-1]) > 1e-6:
        p = np.concatenate([p, p[:1]])
    seg = np.linalg.norm(np.diff(p, axis=0), axis=1); a = np.concatenate([[0], np.cumsum(seg)])
    n = max(4, int(a[-1] / ds)); t = np.linspace(0, a[-1], n + 1)
    return np.stack([np.interp(t, a, p[:, k]) for k in range(3)], 1)


def check_lines(bvh, quiet=False):
    """Every line keeps the clear tube it asks for, is not cut, and turns no tighter than a pilot can at the listed speed."""
    rep, ok = [], True
    for name, (p, closed, col, need) in flight_lines().items():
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


def B(mat, mesh, tint=None, collide=None):
    if mesh is None or mesh.nt == 0:
        return
    if tint is not None:
        colored(mesh, tint)
    if mat in ("iron", "ply") and mesh.nt == 12 and mesh.nv == 24 and mesh.tags and len(mesh.tags.get("obbs") or ()) == 1:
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
        if col == "ramp":                                                  # stairs to look at, a slope to walk on
            add(mf.concat([a for a, b in ms]), mat, collider=mf.concat([b for a, b in ms])); continue
        add(mf.concat(ms), mat, collide=col, two_sided=mat in ("cloth", "mural", "grate"), hung=True)
    BIN.clear()


def lamp(pos, color, power, reach=16.0, aim=None, half=30.0):
    LAMPS.append((np.asarray(pos, float), rgb(color), float(power), float(reach), None if aim is None else unit(np.asarray(aim, float) - np.asarray(pos, float)), float(half)))


def glow(mesh, color, energy=1.0):
    B("glow", mesh, rgb(color) * energy)


def octa(p, r, ry=None):
    ry = r if ry is None else ry
    V_ = np.array([[r, 0, 0], [0, 0, r], [-r, 0, 0], [0, 0, -r], [0, ry, 0], [0, -ry, 0]], float) + np.asarray(p, float)
    I_ = [[0, 4, 1], [1, 4, 2], [2, 4, 3], [3, 4, 0], [1, 5, 0], [2, 5, 1], [3, 5, 2], [0, 5, 3]]
    m = mf.Mesh(V_, np.array(I_), None, V_[:, :2])
    if (np.cross(V_[I_[0][1]] - V_[I_[0][0]], V_[I_[0][2]] - V_[I_[0][0]]) @ (V_[I_[0][0]] - np.asarray(p, float))) < 0:
        m.flip()
    return m


def turn(profile, seg=10):
    """A turned shape with hard rings but round sides: two vertices per ring edge instead of six."""
    a = np.linspace(0, 2 * math.pi, seg + 1); P_, N_, U_, I_ = [], [], [], []
    for (r0, y0), (r1, y1) in zip(profile[:-1], profile[1:]):
        L = math.hypot(r1 - r0, y1 - y0)
        if L < 1e-6:
            continue
        n = np.array([(y1 - y0) / L, -(r1 - r0) / L]); b = len(P_)
        for t in a:
            c, s_ = math.sin(t), math.cos(t); P_ += [(r0 * c, y0, r0 * s_), (r1 * c, y1, r1 * s_)]; N_ += [(n[0] * c, n[1], n[0] * s_)] * 2; U_ += [(t * max(r0, r1), y0), (t * max(r0, r1), y0 + L)]
        for q in range(seg):
            i = b + 2 * q
            I_ += [t_ for t_, r_ in (((i, i + 2, i + 1), r0), ((i + 1, i + 2, i + 3), r1)) if r_ > 1e-6]
    m = mf.Mesh(np.array(P_), np.array(I_), np.array(N_), np.array(U_)); f = m.face_normals(); w = (f * m.N[m.I].sum(1)).sum(1) < 0; m.I[w] = m.I[w][:, ::-1]
    return m


def wall_strip(path, w, h, base=0.0):
    """A low wall along a path: outer side, top and inner side, vertices shared along its length."""
    p = np.asarray(path, float); t = np.gradient(p, axis=0); t[:, 1] = 0; t /= np.maximum(np.linalg.norm(t, axis=1, keepdims=True), 1e-9); sd = np.stack([t[:, 2], 0 * t[:, 0], -t[:, 0]], 1); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]); n = len(p); ms = []
    for (a, ya, b, yb, nn) in ((-w / 2, h, -w / 2, base, -sd), (w / 2, h, -w / 2, h, np.tile([0, 1.0, 0], (n, 1))), (w / 2, base, w / 2, h, sd)):
        A, B_ = p + sd * a + [0, ya, 0], p + sd * b + [0, yb, 0]; q = max(abs(yb - ya), abs(b - a)); m = mf.Mesh(np.concatenate([A, B_]), np.array([k for i in range(n - 1) for k in ((i, i + 1, n + i + 1), (i, n + i + 1, n + i))]), np.concatenate([nn, nn]), np.concatenate([np.stack([L, 0 * L], 1), np.stack([L, 0 * L + q], 1)]))
        f = m.face_normals(); w_ = (f * m.N[m.I].sum(1)).sum(1) < 0; m.I[w_] = m.I[w_][:, ::-1]; ms.append(m)
    return mf.concat(ms)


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


def hoop(c, t, R, color, seg=24):
    M = frame(c, t)
    for dz in (-0.35, 0.35):
        B("iron", ring_xy(mf.torus(R + 0.30, 0.09, seg, 3)).move(0, 0, dz).transform(M), STEEL)
    glow(ring_xy(mf.torus(R, 0.13, seg + 8, 4)).transform(M), color)
    a = np.linspace(0, 2 * math.pi, 19)
    for k in range(18):
        s0, s1 = (-0.35, 0.35) if k % 2 else (0.35, -0.35)
        B("iron", beam((M @ np.array([(R + 0.3) * math.sin(a[k]), (R + 0.3) * math.cos(a[k]), s0, 1]))[:3], (M @ np.array([(R + 0.3) * math.sin(a[k + 1]), (R + 0.3) * math.cos(a[k + 1]), s1, 1]))[:3], 0.06), STEEL)


def crate(x, y, z, sx, sy, sz, yaw=0.0, tint=(0.75, 0.62, 0.48), mat="ply", edge=True):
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
    B("water", m, (8.5, 4.0, 2.4))                    # the evening sky lies in it, seen from the air too


def rubble(x, y, z, n, spread, seed, mats=(("conc", (0.80, 0.78, 0.76)), ("conc", (0.66, 0.65, 0.66)), ("ply", (0.55, 0.50, 0.46)))):
    r = np.random.default_rng(seed)
    for k in range(n):
        a, d = r.uniform(0, 6.28), spread * r.random() ** 0.7; m, t = mats[k % len(mats)]; q = r.uniform(0.35, 1.0)
        if m == "ply":
            b = mf.box(float(r.uniform(0.8, 3.0)), 0.16 * q + 0.08, float(r.uniform(0.14, 0.42)))
        else:
            b = mf.box(0.8 * q, 0.5 * q, 0.6 * q); b.P[:, [0, 2]] *= np.float32(1 - 0.45 * (b.P[:, 1:2] > 0.2 * q) * r.random()); b.recompute_normals(False)
        B(m, b.rotate(x=float(r.uniform(-20, 20)), y=float(r.uniform(0, 360)), z=float(r.uniform(-18, 18))).move(x + d * math.cos(a), y - 0.05, z + d * math.sin(a)), t)


def far_color(p, base, near=150.0, far=620.0):
    d = np.hypot(p[:, 0], p[:, 2]); k = np.clip((d - near) / (far - near), 0, 1)[:, None] ** 0.7
    return np.asarray(base)[None] * (1 - k) + np.asarray(HAZE)[None] * k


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
    s.jump_pad(tuple(c), normal=tuple(n), speed=sp, radius=radius, model=False); T = np.eye(4); T[:3, 3] = c
    if n[1] < 0.9995:
        T[:3, :3] = look_rotation(n, (0, 1, 0)) @ rot_x(90)[:3, :3]
    B("iron", turn([(radius + 0.25, -0.12), (radius + 0.25, 0.03), (0.0, 0.03)], 16).transform(T), (0.62, 0.64, 0.70), "mesh")
    for (a, b) in ((radius, radius * 0.55), (radius * 0.35, radius * 0.12)):
        glow(mf.ring(a, b, 16).move(0, 0.06, 0).transform(T), "#ffb03d")
    PADS.append(dict(kind=kind, pos=c, vel=v)); KEEP.append((*pos, radius + 1.0))


def pad_to(p0, p2, apex, kind, radius=1.6):
    p0, p2 = np.asarray(p0, float), np.asarray(p2, float); pad(p0, solve_apex(p0 + [0, 1.0, 0], p2 + [0, 1.0, 0], apex), kind, radius)


def table(x, y, z, yaw=0.0):
    """Loot lies on a pale board over a dark case, so dark guns read against it; amber edges find it in the dark."""
    M = translate(x, y, z) @ rot_y(yaw); B("iron", mf.box(2.3, 0.50, 2.3).transform(M), (0.24, 0.23, 0.27), "box"); B("conc", mf.box(2.5, 0.10, 2.5).move(0, 0.50, 0).transform(M), (1.55, 1.46, 1.26), "box")
    for a in (-1, 1):
        glow(rod(on(M, (-1.2, 0.44, a * 1.2)), on(M, (1.2, 0.44, a * 1.2)), 0.035), AMBER)
    s.loot((x, y + 0.66, z)); KEEP.append((x, y, z, 2.0))


# =============================================================================================== the car park
def build_carpark():
    for half, ys in (("s", SY), ("n", NY)):
        z0, z1 = (SZ0, SZ1) if half == "s" else (NZ0, NZ1)
        for k, y in enumerate(ys):
            us, vs = cuts(CX0, CX1, 4.0), cuts(z0, z1, 4.2)
            top = "deck" if k else "conc"
            if k == 0:                                                      # the ground under the lowest floor carries it
                if half == "s":
                    vs = cuts(SZ0, NZ0, 4.2, [SZ1])
                f, _, _ = sheet(us, vs, plane_map((0, y, 0), (1, 0, 0), (0, 0, 1), (0, 1, 0)))
                add(colored(f, DARK if half == "s" else RAW), "deck")
                continue
            f, b, r = sheet(us, vs, plane_map((0, y, 0), (1, 0, 0), (0, 0, 1), (0, 1, 0)), field=void_field(y), thick=SLAB)
            add_sheet((f, b, r), (top, "conc", "conc"), ((0.74, 0.77, 0.84) if k == len(ys) - 1 else RAW, RAW, (0.78, 0.76, 0.74)))
    # basement walls
    def wall(o, u, n, L, y0, y1, holes=(), tint=DIM, step=4.0, extra=()):
        f, _, _ = sheet(cuts(0, L, step, [h[q] for h in holes for q in (0, 1)] + list(extra)), cuts(y0, y1, 3.0, [h[q] for h in holes for q in (2, 3)]), plane_map(o, u, (0, 1, 0), n), mask=rect_mask(*holes) if holes else None)
        add(colored(f, tint), "conc")
    wall((CX0, 0, SZ0), (1, 0, 0), (0, 0, 1), CX1 - CX0, SY[0], 0.0)
    wall((CX0, 0, SZ0), (0, 0, 1), (1, 0, 0), SZ1 - SZ0, SY[0], 0.0, [(15.0, 27.0, SY[0], -0.5)])      # door to the drum
    wall((CX1, 0, SZ0), (0, 0, 1), (-1, 0, 0), NZ0 - SZ0, SY[0], 0.0)
    wall((CX0, 0, NZ0), (1, 0, 0), (0, 0, -1), CX1 - CX0, SY[0], NY[0], step=6.0)
    wall((CX0, 0, NZ1), (1, 0, 0), (0, 0, -1), CX1 - CX0, NY[0], 0.0)
    wall((CX0, 0, NZ0), (0, 0, 1), (1, 0, 0), NZ1 - NZ0, NY[0], 0.0)
    wall((CX1, 0, NZ0), (0, 0, 1), (-1, 0, 0), NZ1 - NZ0, NY[0], 0.0, [(15.2, 26.8, NY[0], 0.0)])                               # door to the corkscrew
    # the short ramps across the slot
    for (x0, x1, ys, yn) in HALF:
        f, b, r = sheet(cuts(x0, x1, 3.4), cuts(SZ1, NZ0, 3.0), lambda u, v, w: np.stack([u, ys + (yn - ys) * (v - SZ1) / (NZ0 - SZ1) + w, v], 1), thick=0.45)
        add_sheet((f, b, r), ("deck", "conc", "conc"), (RAW, RAW, RAW))
        for x in (x0 + 0.15, x1 - 0.15):
            B("conc", mf.beam((x, ys + 0.15, SZ1), (x, yn + 0.15, NZ0), 0.3, 0.6), CREAM, "box")
    # columns; where the bus went through, only stubs with bent bars are left
    r = np.random.default_rng(4)
    for half, ys, rows in (("s", SY, SCOL), ("n", NY, NCOL)):
        for k in range(len(ys) - 1):
            for x in COLX:
                for z in rows:
                    zz = z + (0.45 if z == NZ0 else -0.45 if z == SZ1 else 0)
                    lo, hi = k == 0 or standing(x, zz, ys[k], 0.5), standing(x, zz, ys[k + 1], 0.5)
                    if lo and hi:
                        column(x, zz, ys[k], ys[k + 1] - SLAB, k)
                    elif lo:
                        column(x, zz, ys[k], ys[k] + float(r.uniform(0.7, 2.6)), k, broken=True)
                    elif hi:
                        column(x, zz, ys[k + 1] - SLAB - float(r.uniform(0.6, 2.0)), ys[k + 1] - SLAB, k, broken=True, hang=True)


def column(x, z, y0, y1, k, r=0.46, broken=False, hang=False):
    """An eight-sided post. The atlas column (one of eight) carries the color and the picture of its floor."""
    m = mf.lathe([(r, 0.0), (r, y1 - y0)], 8).move(x, y0, z); L = 2 * math.pi * r
    cu, cv = k % 4, k // 4
    m.UV[:, 0] = (cu + 0.004 + 0.992 * m.UV[:, 0] / L) / 4.0; v0 = (y0 - (y1 - 5.5) if hang else 0.0)
    m.UV[:, 1] = 1.0 - (cv + 1 - 0.004 - 0.992 * np.clip((m.P[:, 1] - y0 + v0) / 5.5, 0, 1)) / 2.0
    B("column", m, PALE); s.box_collider((x, (y0 + y1) / 2, z), (0.86, y1 - y0, 0.86), name="concrete_column")
    if broken:
        q = np.random.default_rng(int(abs(x * 7 + z * 13 + y0 * 3))); ye = y0 if hang else y1
        for _ in range(4):
            a = q.uniform(0, 6.28); p = np.array([x + 0.3 * math.cos(a), ye, z + 0.3 * math.sin(a)]); d = np.array([q.uniform(-0.6, 0.6), (-1 if hang else 1) * q.uniform(0.7, 1.7), q.uniform(-0.6, 0.6)])
            B("iron", rod(p, p + d, 0.05), RUSTY)
        B("conc", disc_at((x, ye, z), r, -1 if hang else 1), (0.8, 0.78, 0.75))


def disc_at(p, r, up=1, seg=8):
    m = mf.disc(r, seg)
    if up < 0:
        m.flip()
    return m.move(*p)


# =============================================================================================== the drum and the corkscrew
def climb(a, rise, flat):
    """Height along a ramp that gains `rise` every half turn, level for `flat` degrees either side of each landing (a = 0 is a landing)."""
    t = np.asarray(a, float) / 180.0; k = np.floor(t); f = (t - k) * 180.0
    return rise * (k + np.clip((f - flat) / (180.0 - 2 * flat), 0, 1))


DRUM_B = (90.0, 90.0 + 1080.0, lambda a: -6.0 + climb(a - 90.0, 6.0, 20.0))         # from the basement door to the roof; street door in the west
DRUM_A = (270.0, 270.0 + 1080.0, lambda a: -6.0 + climb(a - 270.0, 6.0, 20.0))      # from the pit to the west lookout
CORK = (270.0, 270.0 + 2160.0, lambda a: -3.0 + climb(a - 270.0, 3.0, 24.0))


def on_circle(C, r, a, y):
    t = np.radians(a)
    return np.stack([C[0] + r * np.sin(t), np.broadcast_to(y, np.shape(t)) * 1.0, C[1] + r * np.cos(t)], -1)


def helix(C, r0, r1, spec, step=9.0, nr=2, tint=RAW, thick=0.45):
    a0, a1, yf = spec; rm = (r0 + r1) / 2
    keys = [a0 + 180.0 * k + e for k in range(int((a1 - a0) / 180) + 1) for e in (-20.0, 20.0, -24.0, 24.0)]
    us = cuts(a0, a1, step, [k for k in keys if abs(yf(np.array(k + 0.5)) - 2 * yf(np.array(k)) + yf(np.array(k - 0.5))) > 1e-3])
    f, b, r = sheet(us, cuts(r0, r1, (r1 - r0) / nr), lambda u, v, w: np.stack([C[0] + v * np.sin(np.radians(u)), yf(u) + w, C[1] + v * np.cos(np.radians(u))], 1), thick=thick)
    for m in (f, b):
        m.UV[:, 0] = np.radians(m.UV[:, 0]) * rm
        m.tags["solid"].UV[:, 0] = m.UV[:, 0]
        m.recompute_normals(True)
    add_sheet((f, b, r), ("deck", "conc", "conc"), (tint, tint, tint))
    return us


def rail_wall(C, r, us, yf, h, w, mat="conc", tint=CREAM, skip=None, collide="mesh"):
    """A low wall that follows a helix; `skip(a)` True leaves a gap."""
    run = []
    def out_():
        if len(run) > 1:
            B(mat, wall_strip(run, w, h), tint, collide)
            for q in (run[0], run[-1]):                                     # closed ends
                k = 1 if q is run[0] else -2; d = unit((np.asarray(q) - run[k]) * [1, 0, 1]); e = np.array([d[2], 0, -d[0]]) * w / 2; a = np.asarray(q, float); m = mf.quad(a - e, a + e, a + e + [0, h, 0], a - e + [0, h, 0]); B(mat, m if m.N[0] @ d > 0 else m.flip(), tint)
        run.clear()
    for a in us:
        if skip is not None and skip(a):
            out_(); continue
        run.append(on_circle(C, r, np.array(a), float(yf(np.array(a))))[()])
    out_()


def near_az(a, c, w):
    return abs((a - c + 180.0) % 360.0 - 180.0) < w


def build_drum():
    ub = helix(DC, DR0, DR1, DRUM_B); ua = helix(DC, DR0, DR1, DRUM_A)
    for us, spec in ((ub, DRUM_B), (ua, DRUM_A)):
        yf = spec[2]
        rail_wall(DC, DR1 - 0.16, us, yf, 1.0, 0.32, skip=lambda a: near_az(a, 90, 19.5) or (near_az(a, 270, 21) and abs(float(yf(np.array(a)))) < 0.4) or float(yf(np.array(a))) < -1.2)
        rail_wall(DC, DR0 + 0.14, us, yf, 0.75, 0.28, skip=lambda a: float(yf(np.array(a))) < -5.5)
    # the pit under it
    f, _, _ = sheet(np.linspace(0, 360, 41), cuts(0.01, DR1, 7.0), lambda u, v, w: np.stack([DC[0] + v * np.sin(np.radians(u)), -6.0 - 0.06 + w, DC[1] + v * np.cos(np.radians(u))], 1))
    f.UV = np.float32(f.P[:, [0, 2]]); add(colored(f, DARK), "conc")
    w_, _, _ = sheet(cuts(90 + 17.5, 90 + 342.5, 9.0), cuts(-6.1, 0.0, 3.0), lambda u, v, w: np.stack([DC[0] + (DR1 - w) * np.sin(np.radians(u)), v, DC[1] + (DR1 - w) * np.cos(np.radians(u))], 1))
    w_.UV[:, 0] = np.radians(w_.UV[:, 0]) * DR1; add(colored(w_, DIM), "conc")
    # fins outside, posts inside, a crown on top
    for k in range(24):
        a = 15.0 * k + 7.5
        if near_az(a, 90, 20):
            continue
        y0 = 5.6 if near_az(a, 270, 23) else 0.0
        p = on_circle(DC, DR1 + 0.35, np.array(a), 0.0); M = translate(p[0], 0, p[2]) @ rot_y(a)
        B("conc", mf.box(0.5, 36.4 - y0, 1.1).move(0, y0, 0).transform(M), CREAM, "box")
    for k in range(8):
        a = 45.0 * k + 22.5; p = on_circle(DC, DR0 + 0.05, np.array(a), 0.0)
        B("conc", mf.lathe([(0.26, -6.0), (0.26, 34.6)], 6).move(p[0], 0, p[2]), CREAM); s.box_collider((p[0], 14.3, p[2]), (0.5, 40.6, 0.5), yaw=a, name="concrete_post")
    ring_ = [tuple(on_circle(DC, DR1 + 0.35, np.array(a), 36.4)) for a in np.linspace(0, 360, 49)]
    B("conc", wall_strip(ring_, 1.5, 1.1), CREAM, "mesh"); m = mf.ring(DR1 + 1.1, DR1 - 0.4, 48).move(DC[0], 36.4, DC[1]); B("conc", m.flip(), CREAM)
    # the lookout where ramp A ends: a short apron out over the west street
    B("conc", mf.box(9.0, 0.45, 9.0).move(DC[0] - DR1 - 3.6, 29.55, DC[1]), CREAM, "box")


def build_corkscrew():
    us = helix(KC, KR0, KR1, CORK, 10.0, 2)
    yf = CORK[2]
    rail_wall(KC, KR1 - 0.14, us, yf, 0.55, 0.28, skip=lambda a: near_az(a, 270, 23.5) or (near_az(a, 90, 24) and float(yf(np.array(a))) < 0.3) or float(yf(np.array(a))) < -0.6)
    ys = [-3.0] + [y + d for y in (3.0, 9.0, 15.0, 21.0, 27.0) for d in (0.6, 1.9)] + [34.0]; core = turn([(KR0, y) for y in ys] + [(KR0 + 0.6, 34.6), (KR0 + 0.6, 35.4), (KR0 - 0.6, 36.0), (KR0 - 0.6, 41.0)], 20).move(KC[0], 0, KC[1])
    core.C[:, :3] = np.float32(CREAM); part = core.P.reshape(-1, 2, 3)[:, :, 1].mean(1)                                     # the color of every floor runs round the core
    for k, y in enumerate((3.0, 9.0, 15.0, 21.0, 27.0)):
        core.C.reshape(-1, 2, 4)[np.abs(part - y - 1.25) < 0.5, :, :3] = np.float32(rgb(LEVEL[k + 1]) * 1.25 + 0.05)
    B("conc", core, None, "mesh")
    B("conc", mf.disc(KR0 - 0.6, 20).move(KC[0], 41.0, KC[1]), CREAM, "mesh")
    f, _, _ = sheet(np.linspace(0, 360, 31), cuts(KR0 - 0.2, KR1, 4.6), lambda u, v, w: np.stack([KC[0] + v * np.sin(np.radians(u)), -3.02 + w, KC[1] + v * np.cos(np.radians(u))], 1))
    f.UV = np.float32(f.P[:, [0, 2]]); add(colored(f, DIM), "conc")
    w_, _, _ = sheet(cuts(270 + 24.5, 270 + 335.5, 12.0), cuts(-3.1, 0.0, 3.1), lambda u, v, w: np.stack([KC[0] + (KR1 - w) * np.sin(np.radians(u)), v, KC[1] + (KR1 - w) * np.cos(np.radians(u))], 1))
    w_.UV[:, 0] = np.radians(w_.UV[:, 0]) * KR1; add(colored(w_, DIM), "conc")


# =============================================================================================== the tower, the crane and the bridge
def tower_field(y):
    """The top floors are not finished: the edge of the formwork is ragged."""
    if y >= 54.0:
        return ragged(93.0, 8.0, 15.0, 17.0, 33, 0.14, 5.0)
    if y >= 48.0:
        return ragged(116.0, 8.0, 12.0, 12.0, 34, 0.14, 5.0)
    if y == 30.0:
        return ragged(116.0, -25.0, 9.0, 8.0, 35, 0.14, 5.0)
    return None


def build_tower():
    for y in TY:
        f, b, r = sheet(cuts(TX0, TX1, 4.0, TSH[:2]), cuts(TZ0, TZ1, 4.0, TSH[2:]), plane_map((0, y, 0), (1, 0, 0), (0, 0, 1), (0, 1, 0)), field=tower_field(y), mask=rect_mask(TSH), thick=0.4)
        add_sheet((f, b, r), ("conc", "conc", "conc"), (PALE, CREAM, CREAM))
    for (x, z) in [(x, z) for x in (90.6, 102.0, 113.4) for z in (-23.4, 5.4)] + [(x, z) for x in (90.6, 113.4) for z in (-6.0,)] + [(96.0, -18.0), (108.0, -18.0), (96.0, -6.0), (108.0, -6.0)]:
        ys = [0.0] + [y for y in TY if (tower_field(y) is None or float(tower_field(y)(np.array(x), np.array(z))) > 0.4)]
        top = ys[-1]; B("conc", mf.box(0.8, top + 1.6, 0.8).move(x, 0, z), CREAM, "box")
        for a in (-0.3, 0.3):
            for c in (-0.3, 0.3):
                B("iron", rod((x + a, top + 1.5, z + c), (x + a * 1.25, top + 4.2, z + c * 1.25), 0.045), RUSTY)


def build_bridge():
    z0, z1, y, g0, g1 = BRIDGE
    for x0, x1 in ((CX1, g0), (g1, TX0)):
        B("conc", mf.box(x1 - x0, 0.4, z1 - z0).move((x0 + x1) / 2, y - 0.4, (z0 + z1) / 2), CREAM, "box")
        B("iron", mf.box(x1 - x0, 0.3, z1 - z0).move((x0 + x1) / 2, y + 6.3, (z0 + z1) / 2), (0.42, 0.52, 0.56), "box")
        for z in (z0 + 0.15, z1 - 0.15):
            for yy, h in ((y, 0.5), (y + 5.9, 0.42)):
                B("iron", mf.box(x1 - x0, h, 0.36).move((x0 + x1) / 2, yy, z), (0.50, 0.62, 0.66), "box")
            n = 3; w = (x1 - x0) / n
            for k in range(n + 1):
                B("iron", mf.box(0.3, 5.6, 0.3).move(x0 + w * k, y + 0.4, z), (0.50, 0.62, 0.66), "box")
            for k in range(n):
                a, b = (y + 0.5, y + 5.9) if k % 2 else (y + 5.9, y + 0.5)
                B("iron", beam((x0 + w * k, a, z), (x0 + w * (k + 1), b, z), 0.2), (0.50, 0.62, 0.66))
    for x, s_ in ((g0, 1), (g1, -1)):                                       # kickers: a bike clears the gap at 18 m/s
        k = mf.wedge(6.0, 0.7, 3.4).rotate(y=90 * s_).move(x - s_ * 1.7, y, (z0 + z1) / 2); B("iron", k, (0.30, 0.31, 0.34), "mesh"); zc = (z0 + z1) / 2
        for q in range(3):
            for e in (-1, 1):
                f = lambda t: (x - s_ * (3.3 - t), y + 0.05 + 0.7 * t / 3.4)                                              # noqa: E731,B023
                a, b = f(0.25 + q * 0.95), f(0.75 + q * 0.95); c, d = f(0.75 + q * 0.95 + 0.0), f(1.2 + q * 0.95); m = mf.quad((a[0], a[1], zc + e * 2.6), (b[0], b[1], zc + e * 2.6), (d[0], d[1], zc), (c[0], c[1], zc)); B("paint", m if m.N[0][1] > 0 else m.flip(), (1.0, 0.70, 0.08))


def build_crane():
    x, z = MAST; h = 1.35
    s.box_collider((x, 41.0, z), (2.7, 82.0, 2.7), name="metal_mast")
    for a in (-h, h):
        for b in (-h, h):
            B("iron", mf.box(0.24, 84.0, 0.24).move(x + a, 0, z + b), CRANE)
    n = 24
    for k in range(n):
        y0, y1 = 84.0 * k / n, 84.0 * (k + 1) / n
        for (a, b, c, d) in ((-h, -h, h, -h), (h, -h, h, h), (h, h, -h, h), (-h, h, -h, -h)):
            if k % 2:
                a, b, c, d = c, d, a, b
            B("iron", rod((x + a, y0, z + b), (x + c, y1, z + d), 0.075), CRANE)
    B("conc", mf.box(7.0, 1.2, 7.0).move(x, -0.1, z), CREAM, "box")
    # the jib: a walkway between two trusses
    tip = np.array([JIB_TO[0], JIB_Y, JIB_TO[1]]); o = np.array([x, JIB_Y, z]); d = unit(tip - o); L = float(np.linalg.norm(tip - o)); sd = np.array([-d[2], 0, d[0]])
    back = o - d * 26.0
    B("iron", mf.beam(tuple(back + [0, 0.1, 0]), tuple(tip + [0, 0.1, 0]), 1.9, 0.16), (0.55, 0.52, 0.46), "box")
    for q in (-1.0, 1.0):
        B("iron", mf.beam(tuple(back + sd * q + [0, 0.05, 0]), tuple(tip + sd * q + [0, 0.05, 0]), 0.26, 0.3), CRANE)
    B("iron", mf.beam(tuple(o + [0, 2.3, 0]), tuple(tip + [0, 1.6, 0]), 0.24), CRANE); B("iron", mf.beam(tuple(back + [0, 2.0, 0]), tuple(o + [0, 2.3, 0]), 0.24), CRANE)
    n = 30
    for k in range(n):
        p0, p1 = o + d * L * k / n, o + d * L * (k + 1) / n; m = (p0 + p1) / 2 + [0, 2.3 - 0.7 * (k + 0.5) / n, 0]
        for q in (-1.0, 1.0):
            B("iron", rod(p0 + sd * q, m, 0.075), CRANE); B("iron", rod(m, p1 + sd * q, 0.075), CRANE)
    for k in range(7):
        p0, p1 = o - d * 26.0 * k / 7, o - d * 26.0 * (k + 1) / 7; m = (p0 + p1) / 2 + [0, 2.1, 0]
        for q in (-1.0, 1.0):
            B("iron", rod(p0 + sd * q, m, 0.075), CRANE); B("iron", rod(m, p1 + sd * q, 0.075), CRANE)
    top = o + [0, 13.0, 0]
    for a in (-h, h):
        for b in (-h, h):
            B("iron", rod((x + a, 83.0, z + b), top, 0.12), CRANE)
    for t in (0.36, 0.80):
        B("iron", rod(top, o + d * L * t + [0, 2.2, 0], 0.07), BLACK)
    B("iron", rod(top, back + [0, 2.0, 0], 0.07), BLACK)
    M = np.eye(4); M[:3, :3] = look_rotation(d); M[:3, 3] = o
    B("iron", mf.box(2.3, 2.7, 2.6).move(2.7, -1.6, 0.6).transform(M), CRANE, "box")                                     # cab
    B("glass", mf.box(2.36, 1.3, 1.6).move(2.7, -0.6, 1.2).transform(M), (1, 1, 1))
    for k in range(4):
        B("conc", mf.box(2.4, 3.2, 1.3).move(0, -3.0, -25.0 + 1.5 * k).transform(M), RAW, "box")                         # counterweights
    B("iron", mf.box(6.4, 0.2, 6.4).move(0, -0.25, 0).transform(M), (0.55, 0.52, 0.46), "box")
    for q in (-3.1, 3.1):
        for (a, b) in (((q, -3.1), (q, 3.1)), ((-3.1, q), (3.1, q))):
            p0, p1 = (M @ np.array([a[0], 0.95, a[1], 1]))[:3], (M @ np.array([b[0], 0.95, b[1], 1]))[:3]; B("iron", rod(p0, p1, 0.06), CRANE)


# =============================================================================================== stairwell towers
STAIRS = [(49.5, -51.0, 0.0, 36.0, 0), (-16.5, -51.0, 0.0, 39.0, 0), (-81.0, 43.5, 90.0, 39.0, 3)]     # x, z, yaw (its open side faces +z before turning), top, base of the first floor served


def flight(w, h, d, n=9):
    """Treads, risers and the slope underneath; the sides stand against walls and are left out."""
    q = []
    for k in range(n):
        y0, y1, a, b = h * k / n, h * (k + 1) / n, -d / 2 + d * k / n, -d / 2 + d * (k + 1) / n; q += [mf.quad((w / 2, y0, a), (-w / 2, y0, a), (-w / 2, y1, a), (w / 2, y1, a)), mf.quad((-w / 2, y1, a), (-w / 2, y1, b), (w / 2, y1, b), (w / 2, y1, a))]
    q.append(mf.quad((-w / 2, 0.0, -d / 2), (w / 2, 0.0, -d / 2), (w / 2, h - 0.25, d / 2), (-w / 2, h - 0.25, d / 2)))
    for m, up in zip(q, [(0, 0, -1), (0, 1, 0)] * n + [(0, -1, 0)]):
        if m.N[0] @ np.array(up, float) < 0:
            m.flip()
    return mf.concat(q)


def build_stairs():
    """Three towers of 9 x 6 m: two short flights a floor, doors to every deck, a flat lid you can stand on."""
    for (x, z, yaw, top, base) in STAIRS:
        M = translate(x, 0, z) @ rot_y(yaw); lv = [y for y in (SY if base == 0 else NY) if y >= 0]
        glassy = x == -16.5
        t = 0.28
        for q in (-1, 1):                                                   # end walls
            B("conc", mf.box(t, top, 6.0).move(q * (4.5 - t / 2), 0, 0).transform(M), CREAM, "box")
        n = int(top // 6)
        for k in range(n + 1):                                              # outer wall in panels with a slit between
            y0 = 6.0 * k; h = min(4.4, top - y0)
            if h <= 0:
                continue
            if glassy and k:
                B("glass", mf.box(8.4, h + 1.2, 0.12).move(0, y0, -2.9).transform(M), (1, 1, 1), "box")
            else:
                door = k == 0
                if door:
                    B("conc", mf.box(2.6, h, t).move(-2.9, y0, -3.0 + t / 2).transform(M), CREAM, "box"); B("conc", mf.box(2.6, h, t).move(2.9, y0, -3.0 + t / 2).transform(M), CREAM, "box")
                else:
                    B("conc", mf.box(8.4, h, t).move(0, y0, -3.0 + t / 2).transform(M), CREAM, "box")
        B("conc", mf.box(9.4, 0.45, 6.4).move(0, top, 0).transform(M), CREAM, "box")
        for k, y in enumerate(lv):                                          # deck side: lintel strip above each door
            if y + 6 <= top:
                B("conc", mf.box(8.4, 1.7, t).move(0, y + 4.1, 3.0 - t / 2).transform(M), CREAM, "box"); B("conc", mf.box(3.0, 4.1, t).move(-2.7, y, 3.0 - t / 2).transform(M), CREAM, "box")
        for y in lv[:-1]:
            for (zz, ya, sgn) in ((-1.35, y, 1), (1.35, y + 3.0, -1)):
                f = mf.wedge(2.4, 3.0, 5.0).rotate(y=90 * sgn).move(0, ya, zz); st = flight(2.4, 3.0, 5.0).rotate(y=90 * sgn).move(0, ya, zz)
                BIN.setdefault(("conc", "ramp"), []).append((colored(st.transform(M), RAW), f.transform(M)))
            B("conc", mf.box(1.72, 0.3, 5.4).move(3.36, y + 2.7, 0).transform(M), RAW, "box")
            B("conc", mf.box(1.72, 0.3, 5.4).move(-3.36, y + 5.7, 0).transform(M), RAW, "box")
        if base == 3:
            st = flight(2.4, 3.0, 5.0).rotate(y=90).move(0, 0, -1.35); f = mf.wedge(2.4, 3.0, 5.0).rotate(y=90).move(0, 0, -1.35)
            BIN.setdefault(("conc", "ramp"), []).append((colored(st.transform(M), RAW), f.transform(M))); B("conc", mf.box(1.72, 0.3, 5.4).move(3.36, 2.7, 0).transform(M), RAW, "box")


# =============================================================================================== street level and the neighbors
def build_ground():
    a = lambda x, z, C, R: np.hypot(x - C[0], z - C[1]) - R                                                       # noqa: E731
    fld = lambda x, z: np.minimum(a(x, z, DC, DR1 - 0.02), a(x, z, KC, KR1 - 0.02))                                # noqa: E731
    mask = lambda x, z: rect_mask((CX0, CX1, SZ0, NZ1), (TRENCH[0], TRENCH[1], TRENCH[2], TRENCH[3]))(x, z)        # noqa: E731
    xs = cuts(-150, 150, 6.0, [CX0, CX1, TRENCH[0], *np.linspace(DC[0] - 21, CX0, 19), *np.linspace(CX1, KC[0] + 15, 13)]); zs = cuts(-114, 78, 6.0, [SZ0, NZ1, -6, 6, *np.linspace(-48.0, -6.0, 19), *np.linspace(12.0, 42.0, 13)])
    f, _, _ = sheet(xs, zs, plane_map((0, 0, 0), (1, 0, 0), (0, 0, 1), (0, 1, 0)), field=fld, mask=mask)
    add(colored(f, (0.92, 0.95, 1.0)), "asphalt")
    x0, x1, z0, z1 = TRENCH
    f, _, _ = sheet(cuts(x0, x1, 4.0), cuts(z0, z1, 4.0), lambda u, v, w: np.stack([u, -6.0 * (u - x0) / (x1 - x0) + w, v], 1)); add(colored(f, RAW), "deck")
    for z, n in ((z0, 1), (z1, -1)):
        f, _, _ = sheet(cuts(x0, x1, 4.0), cuts(-6.0, 0.0, 3.0), plane_map((0, 0, z), (1, 0, 0), (0, 1, 0), (0, 0, n))); add(colored(f, DIM), "conc")
        B("conc", mf.box(x1 - x0, 0.9, 0.35).move((x0 + x1) / 2, 0, z - n * 0.17), CREAM, "box")
    # a ramp from the west yard up to the first north floor
    B("conc", mf.wedge(12.0, 3.0, 18.0).rotate(y=90).move(-87.0, -0.01, 30.0), RAW, "mesh")
    for z in (24.15, 35.85):
        B("conc", mf.beam((-96.0, 0.35, z), (-78.0, 3.35, z), 0.3, 0.7), CREAM, "box")


NEIGHBORS = []                                    # x, z, w, d, h, kind


def build_neighbors():
    r = np.random.default_rng(12); rows = []
    def row(a0, a1, at, depth, side, hs, lo=20, hi=36):
        a = a0; k = 0
        while a < a1 - 1:
            w = float(r.uniform(lo, hi)); w = min(w, a1 - a)
            if a1 - (a + w) < 14:
                w = a1 - a
            w = round(w / 6.0) * 6.0 if a + w < a1 - 0.1 else a1 - a
            h = hs[k % len(hs)]; k += 1
            rows.append((a + w / 2, at, w, depth, h, side) if side in "ns" else (at, a + w / 2, depth, w, h, side)); a += w
    row(-150, 150, 69.0, 18.0, "n", [19.0, 31.0, 38.0, 27.0, 34.5, 41.0, 24.0, 30.0, 16.0, 21.0])
    row(-114, 60, 141.0, 18.0, "e", [22.0, 30.0, 17.0, 26.0, 20.0, 33.0])
    row(-114, 60, -141.0, 18.0, "w", [13.0, 9.0, 16.0, 11.0, 14.0])
    row(-132, 132, -105.0, 18.0, "s", [9.0, 13.0, 8.0, 11.0, 15.0, 9.5, 12.0, 8.5, 14.0])
    NEIGHBORS.extend(rows); walls, tops, i = [], [], 0
    for (x, z, w, d, h, side) in rows:
        s.box_collider((x, (h - 14.0) / 2, z), (w, h + 14.0, d), name="brick_block_%d" % i)
        t = float(r.uniform(0.82, 1.18)); hue = np.array([[1.0, 0.94, 0.92], [1.10, 0.98, 0.86], [0.86, 0.95, 1.05], [1.06, 0.84, 0.80], [0.95, 1.0, 0.94]][i % 5]) * t
        ox = 3.2 * float(r.integers(0, 5)); oy = 4.0 * float(r.integers(0, 4))
        for (o, u, n, L) in (((x - w / 2, 0, z - d / 2), (1, 0, 0), (0, 0, -1), w), ((x + w / 2, 0, z + d / 2), (-1, 0, 0), (0, 0, 1), w), ((x - w / 2, 0, z + d / 2), (0, 0, -1), (-1, 0, 0), d), ((x + w / 2, 0, z - d / 2), (0, 0, 1), (1, 0, 0), d)):
            c = np.asarray(o, float) + np.asarray(u, float) * L / 2 + np.asarray(n, float); inner = BX0 - 0.5 < c[0] < BX1 + 0.5 and BZ0 - 0.5 < c[2] < 61.0
            f, _, _ = sheet(cuts(0, L, 5.0 if inner else 40.0), cuts(-0.5 if inner else -10.0, h, 5.0 if inner else 50.0), plane_map(o, u, (0, 1, 0), n))
            f.UV[:, 0] += ox; f.UV[:, 1] += oy + 0.4
            if inner or True:
                walls.append((colored(f, hue), "facade"))
        b, _, _ = sheet(cuts(x - w / 2, x + w / 2, 9.0), cuts(z - d / 2, z + d / 2, 9.0), plane_map((0, h, 0), (1, 0, 0), (0, 0, 1), (0, 1, 0))); tops.append(colored(b, (0.85, 0.88, 0.95))); i += 1
    add(mf.concat([m for m, k in walls]), "facade", collide=None); add(mf.concat(tops), "asphalt", collide=None)


def build_station():
    x0, x1, z0, z1, y = STATION
    B("iron", mf.box(x1 - x0, 1.25, z1 - z0).move((x0 + x1) / 2, y, (z0 + z1) / 2), (0.92, 0.90, 0.84), "box")
    for x in (6.0, 24.0):
        B("iron", mf.box(0.7, y, 0.7).move(x, 0, -77.0), (0.85, 0.84, 0.80), "box")
    B("conc", mf.box(24.0, 0.18, 3.0).move(15.0, 0, -77.0), CREAM, "box")


def build_foundation():
    """Solid ground under every one-sided floor, so nobody can dive below the map and come up inside a wall."""
    for (x0, x1, z0, z1, top) in ((-150, 150, -114, -48, -0.25), (-150, 150, 48, 78, -0.25), (81.2, 150, -48, 48, -0.25), (54.0, 81.2, -48, 12.8, -0.25), (54.0, 81.2, 41.2, 48, -0.25), (54.0, 81.2, 12.8, 41.2, -3.4),
                                  (-150, -117.2, -48, -6, -0.25), (-150, -108, -6, 6, -0.25), (-150, -78, 6, 48, -0.25), (-108, -78, -6, 6, -6.6), (-117.2, -78, -48, -6, -6.6), (-78, 54, -48, 6, -6.6), (-78, 54, 6, 48, -3.6)):
        s.box_collider(((x0 + x1) / 2, (top - 20.0) / 2, (z0 + z1) / 2), (x1 - x0, top + 20.0, z1 - z0), name="stone_foundation")


# =============================================================================================== flight lines
def helix_line(C, r, spec, a0, a1, lift, n=14):
    a = np.linspace(a0, a1, int((a1 - a0) / 360 * n) + 2)
    return [tuple(q) for q in on_circle(C, r, a, spec[2](a) + lift)]


LINES = {}


def flight_lines():
    if LINES:
        return LINES
    weave = [(x, 14.75, -30.0 - 7.0 * math.cos(2 * math.pi * (x - 24.0) / 72.0)) for x in np.arange(52.0, -53.0, -9.0)]
    LINES.update({
        "VOID DIVE": (spline([(66, 68, -22), (42, 57, -12.5), (23, 44, -7.0), (10, 31, -4.6), (0, 19, -3.0), (-9.5, 8.5, -1.6), (-21, 0.9, -0.6), (-35, -1.9, 0), (-56, -2.1, 0), (-78, -1.9, 0), (-95, 1.6, 0), (-110, 6.0, 1.0), (-121, 10, 8), (-126, 14, 20)]), False, "hazard", 2.8),
        "DECK SLALOM": (spline([(106, 20, -39), (84, 17, -32), (67, 15.1, -26.2)] + weave + [(-57, 14.7, -38), (-66, 14.6, -42), (-74.5, 14.6, -48.5), (-87, 16.5, -60), (-98, 19, -73)]), False, "cyan", 2.4),
        "DRUM SPIRAL": (spline([(-129, 5, -40), (-122, 3.3, -31.5)] + helix_line(DC, 15.3, DRUM_B, 280, 1146, 2.7) + [(-79.8, 32.7, -27.5), (-74.0, 33.4, -35.0), (-64, 35.5, -41), (-50, 39, -47), (-34, 42, -54)]), False, "amber", 2.2),
        "ALLEY LAP": (spline([(-120, 10.2, 34), (-112, 9.6, 47), (-97, 8.6, 53.0), (-60, 8.4, 53.3), (-20, 8.4, 53.3), (20, 8.4, 53.3), (56, 9, 53.0), (88, 11, 49.5), (110, 13, 38), (122.5, 13, 12), (123, 12, -26), (118, 10, -52), (100, 9, -63.5), (60, 8, -64.5), (10, 7.6, -62.0), (-50, 8, -64), (-94, 9, -66), (-117, 9.4, -58), (-124.5, 9.8, -36), (-124.5, 10.4, 0)], True), True, "pink", 4.0),
        "SKYBRIDGE GAP": (spline([(70, 5.5, -92), (71.5, 7.0, -66), (72, 13.5, -42), (72, 25.5, -17.5), (72, 38, 6), (69, 49, 28), (60, 56, 50), (42, 58, 66), (18, 55, 70)]), False, "teal", 4.0),
        "SKULL RUN": (spline([(84, 62, -48), (52, 57, -52), (16, 50, -42), (-12, 44.5, -23), (-31.5, 42.0, 7.2), (-42, 41.6, 27), (-52, 42.5, 46), (-68, 47, 60), (-90, 45, 62), (-110, 34, 48), (-119, 22, 26)]), False, "magenta", 3.8),
        "THE SLOT": (spline([(-112, 15.5, 1.5), (-94, 16.4, 0.5), (-78, 16.6, 0), (-54, 16.5, 0), (-28, 16.2, -0.6), (6, 15.0, -1.4), (28, 13.75, -0.4), (42, 13.5, 0), (56, 13.9, -0.4), (69, 14.6, -4.5), (79, 16.5, -16), (84, 19, -32), (84, 22, -50)]), False, "red", 2.4),
    })
    return LINES


# =============================================================================================== art: tools
THEME = [TEAL, SODIUM, "#ffb060", CYAN, MAGENTA, "#ff6a2a", SODIUM]       # the light of each level: drowned, street, market, slalom, stage, burnt, roof
ZONES = [(-64, -44, -12, 12, -9, 40), (24, 52, -12, 12, -9, 40), (-79, -66, -35.5, -18.5, -9, 40), (41, 55, 14, 40, -9, 40), (43, 55, -22, -8, 22, 33), (17, 37, -49, -41, -1, 5), (-79, -69, 23, 37, 1, 8)]     # kept free for wheels: x0, x1, z0, z1, y0, y1


def line_gap(p):
    """Distance from a point to the nearest flight line."""
    if "_all" not in line_gap.__dict__:
        line_gap._all = np.concatenate([q[0] for q in flight_lines().values()])
    return float(np.linalg.norm(line_gap._all - np.asarray(p, float), axis=1).min())


def free(x, y, z, r=1.5, gap=3.6):
    """True where a loose prop hurts nobody: off the ramps' run-ups, off the flight lines, on a floor that still stands."""
    if any(a - r < x < b + r and c - r < z < d + r and e < y < f for (a, b, c, d, e, f) in ZONES) or line_gap((x, y + 1.0, z)) < gap or any(math.hypot(x - a, z - c) < r + q and abs(y - b) < 3 for (a, b, c, q) in KEEP):
        return False
    return all(standing(x + a, z + b, y, 0.4) for a in (-r, 0, r) for b in (-r, 0, r))


def outward(m, c=None):
    T = m.P[m.I].astype(float); n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); c = m.P.mean(0) if c is None else np.asarray(c, float)
    if (n * (T.mean(1) - c)).sum() < 0:
        m.flip()
    return m


def at(x, y, z, yaw=0.0, pitch=0.0, roll=0.0):
    return translate(x, y, z) @ rot_y(yaw) @ rot_x(pitch) @ rot_z(roll)


def bx(mat, M, w, h, d, x=0.0, y=0.0, z=0.0, tint=None, collide=None, yaw=0.0):
    """One box in the frame M, standing on y."""
    m = mf.box(w, h, d)
    B(mat, (m.rotate(y=yaw) if yaw else m).move(x, y, z).transform(M), tint, collide)


def bar(M, p0, p1, r=0.05, tint=STEEL, mat="iron"):
    a, b = (M @ np.array([*p0, 1.0]))[:3], (M @ np.array([*p1, 1.0]))[:3]
    B(mat, rod(a, b, r), tint)


def on(M, p):
    return (M @ np.array([*p, 1.0]))[:3]


def pool_light(x, y, z, rx, rz, color, a=0.30, yaw=0.0):
    """The shine of a lamp on wet concrete: a soft blended ellipse, painted, no extra draw call."""
    n = 8; t = np.linspace(0, 2 * math.pi, n + 1)[:-1]; c_, s_ = math.cos(math.radians(yaw)), math.sin(math.radians(yaw)); u, v = rx * np.cos(t), rz * np.sin(t)
    P_ = np.concatenate([[[x, y, z]], np.stack([x + 0.45 * (u * c_ + v * s_), np.full(n, y), z + 0.45 * (v * c_ - u * s_)], 1), np.stack([x + u * c_ + v * s_, np.full(n, y), z + v * c_ - u * s_], 1)])
    I_ = [[0, 1 + (q + 1) % n, 1 + q] for q in range(n)] + [w for q in range(n) for w in ([1 + q, 1 + (q + 1) % n, 1 + n + (q + 1) % n], [1 + q, 1 + n + (q + 1) % n, 1 + n + q])]
    m = mf.Mesh(P_, np.array(I_), np.tile([0, 1.0, 0], (len(P_), 1)), P_[:, [0, 2]]); m.C[:, :3] = np.float32(rgb(color)); m.C[:, 3] = np.float32([min(0.92, a * 2.6)] + [a * 0.55] * n + [0.0] * n); m.C[0, :3] = np.float32(0.45 * rgb(color) + 0.55); BEAMS.append(m)


def streak(x, y, z, L, w, color, a=0.4, yaw=0.0):
    """A colored window or tube mirrored in a wet street: one long soft smear, 9 corners."""
    t = np.linspace(0, 2 * math.pi, 9)[:-1]; c_, s_ = math.cos(math.radians(yaw)), math.sin(math.radians(yaw)); u, v = w * np.cos(t), L * np.sin(t); P_ = np.concatenate([[[x, y, z]], np.stack([x + u * c_ + v * s_, np.full(8, y), z + v * c_ - u * s_], 1)])
    m = mf.Mesh(P_, np.array([[0, 1 + (q + 1) % 8, 1 + q] for q in range(8)]), np.tile([0, 1.0, 0], (9, 1)), P_[:, [0, 2]]); m.C[:, :3] = np.float32(rgb(color)); m.C[:, 3] = np.float32([a] + [0.0] * 8); BEAMS.append(m)


def cone(x, y, z, seed=0):
    r = np.random.default_rng(seed); M = at(x, y, z, r.uniform(0, 360), 88 if r.random() < 0.25 else 0); m = mf.lathe([(0.19, 0.03), (0.13, 0.28), (0.10, 0.42), (0.03, 0.66)], 6).transform(M); B("paint", m, rgb("#ff6a1e")); m.C[np.arange(m.nv) % 4 == 1, :3] = 0.9; bx("iron", M, 0.44, 0.04, 0.44, 0, 0, 0, BLACK)


def bag(x, y, z, seed=0):
    r = np.random.default_rng(seed); m = octa((x, y + 0.26, z), r.uniform(0.36, 0.55), r.uniform(0.3, 0.42)); B("paint", m, (0.15, 0.16, 0.21))


def halo(p, r, color, a=0.35):
    """Glow of a lamp in wet air: two crossed soft discs."""
    p = np.asarray(p, float); n = 7; t = np.linspace(0, 2 * math.pi, n + 1)[:-1]
    for ax in ((1.0, 0, 0), (0, 0, 1.0)):
        P_ = np.concatenate([[p], p + r * (np.outer(np.cos(t), ax) + np.outer(np.sin(t), [0, 1.0, 0]))]); m = mf.Mesh(P_, np.array([[0, 1 + q, 1 + (q + 1) % n] for q in range(n)]), None, np.zeros((n + 1, 2)))
        m.C[:, :3] = np.float32(rgb(color)); m.C[:, 3] = np.float32([a] + [0.0] * n); BEAMS.append(m)


def fall(p, h, w, seed=0, a=0.34, color="#bcd4ff"):
    """Rain water running off a torn edge: a few streaks that thin out on the way down, and a splash."""
    r = np.random.default_rng(300 + seed); p = np.asarray(p, float); yaw = r.uniform(0, 3.14); d = np.array([math.cos(yaw), 0, math.sin(yaw)])
    for k in range(4):
        o = p + d * r.uniform(-w, w); q = r.uniform(0.03, 0.10); l = h * r.uniform(0.75, 1.0); s_ = np.array([-d[2], 0, d[0]]) if k % 2 else d
        P_ = [o - s_ * q, o + s_ * q, o - s_ * q * 0.6 + [0, -l * 0.5, 0], o + s_ * q * 0.6 + [0, -l * 0.5, 0], o - s_ * q * 0.2 + [0, -l, 0], o + s_ * q * 0.2 + [0, -l, 0]]
        m = mf.Mesh(np.array(P_), np.array([[0, 1, 3], [0, 3, 2], [2, 3, 5], [2, 5, 4]]), None, np.zeros((6, 2))); m.C[:, :3] = np.float32(rgb(color)); m.C[:, 3] = np.float32([a, a, a * 0.7, a * 0.7, a * 0.15, a * 0.15]); BEAMS.append(m)


def neon(path, color, r=0.11, closed=False, M=None, energy=1.0):
    p = [tuple(q) for q in path]; p = p + [p[0]] if closed else p; m = mf.tube(p, r, 3, caps=False)
    glow(m.transform(M) if M is not None else m, color, energy)


def ring_light(c, t, R, color, seg=20, r=0.14):
    """A race gate: one thin ring of light in a steel hoop."""
    M = frame(c, t); glow(ring_xy(mf.torus(R, r, seg, 3)).transform(M), color); B("iron", ring_xy(mf.torus(R + 0.26, 0.10, seg, 3)).transform(M), BLACK)
    return M


def mural(cell, center, normal, w, h, n=4, tint=1.0, spin=0.0):
    nn = unit(normal); up = np.array([0, 1.0, 0]); r_ = np.cross(up, nn); c = np.asarray(center, float); row, col = divmod(cell, 2); e = 0.004
    u, v = np.meshgrid(np.linspace(0, 1, n + 1), np.linspace(0, 1, n + 1), indexing="ij"); P_ = c + r_ * ((u - 0.5) * w)[..., None] + up * ((v - 0.5) * h)[..., None]
    UV = np.stack([col / 2 + e + (0.5 - 2 * e) * u, 1 - (row + 1) / 2 + e + (0.5 - 2 * e) * v], -1); I_ = [k for i in range(n) for j in range(n) for b in [i * (n + 1) + j] for k in ((b, b + n + 1, b + n + 2), (b, b + n + 2, b + 1))]
    m = mf.Mesh(P_.reshape(-1, 3), np.array(I_), None, UV.reshape(-1, 2))
    if (m.N @ nn).mean() < 0:
        m.flip()
    B("mural", m, np.ones(3) * tint)


def cloth(p0, p1, drop, tint, waves=2.0, amp=0.18, seed=0, nx=5, ny=2, hem=0.0):
    """A sheet pinned along p0..p1 that hangs `drop` metres, moved by the wind."""
    p0, p1 = np.asarray(p0, float), np.asarray(p1, float); d = unit(p1 - p0); n = unit(np.cross(d, [0, 1.0, 0])); r = np.random.default_rng(seed); f = r.uniform(0, 6.28); u, v = np.meshgrid(np.linspace(0, 1, nx + 1), np.linspace(0, 1, ny + 1), indexing="ij")
    P_ = p0 + (p1 - p0) * u[..., None] - np.array([0, 1.0, 0]) * (v * (drop + hem * np.sin(9 * u + f)))[..., None] + n * (amp * v * np.sin(waves * 6.28 * u + f) + 0.35 * amp * v)[..., None]
    I_ = [k for i in range(nx) for j in range(ny) for b in [i * (ny + 1) + j] for k in ((b, b + 1, b + ny + 2), (b, b + ny + 2, b + ny + 1))]; L = float(np.linalg.norm(p1 - p0))
    B("cloth", mf.Mesh(P_.reshape(-1, 3), np.array(I_), None, np.stack([u * L, v * drop], -1).reshape(-1, 2)), tint)


def garment(kind, p, d, tint, size=1.35):
    """Washing on a line: a shirt, trousers, a towel or a sock pair."""
    q = {"shirt": [(-0.45, 0), (-0.85, -0.18), (-0.74, -0.46), (-0.46, -0.32), (-0.46, -1.1), (0.46, -1.1), (0.46, -0.32), (0.74, -0.46), (0.85, -0.18), (0.45, 0), (0, -0.10)],
         "jeans": [(-0.36, 0), (-0.42, -1.25), (-0.10, -1.25), (0, -0.42), (0.10, -1.25), (0.42, -1.25), (0.36, 0)], "towel": [(-0.55, 0), (-0.55, -0.95), (0.55, -0.95), (0.55, 0)]}[kind]
    from mapforge.prims import triangulate
    pts, tris = triangulate([(a * size, b * size) for a, b in q]); d = unit(d); P_ = np.asarray(p, float) + pts[:, :1] * d + pts[:, 1:2] * np.array([0, 1.0, 0]) + np.cross(d, [0, 1.0, 0]) * (0.10 * np.sin(3 * pts[:, 1:2] + p[0]))
    B("cloth", mf.Mesh(P_, tris, None, pts), tint)


def poster_wall(p, n, kinds, size=2.0, seed=0, spread=1.05):
    r = np.random.default_rng(seed); n = unit(n); u = np.cross([0, 1.0, 0], n)
    for k, c in enumerate(kinds):
        decal(np.asarray(p, float) + u * (k - (len(kinds) - 1) / 2) * size * spread + np.array([0, r.uniform(-0.25, 0.25), 0]), n, size, c, spin=float(r.uniform(-7, 7)), off=0.03 + 0.012 * (k % 3), aspect=0.78)


# =============================================================================================== art: vehicles and furniture
PAINTS = ["#a8322a", "#2f6f86", "#c9a227", "#d8d2c2", "#3a7d4f", "#4a4f9c", "#b8592a", "#7a7f87", "#8c2f5d"]
CARS = {  # half profile: (z, top, half width) from nose to tail; cabin: base z0, z1, roof z0, z1, roof height
    "hatch": ([(1.95, 0.46, 0.70), (1.90, 0.68, 0.77), (0.85, 0.86, 0.82), (-1.30, 0.92, 0.82), (-1.92, 0.84, 0.77), (-1.96, 0.46, 0.72)], (0.95, -1.88, 0.25, -1.45, 1.46), (1.22, -1.22)),
    "sedan": ([(2.35, 0.46, 0.74), (2.28, 0.68, 0.82), (1.05, 0.84, 0.88), (-1.35, 0.90, 0.88), (-2.28, 0.84, 0.82), (-2.36, 0.46, 0.76)], (1.10, -1.60, 0.30, -0.95, 1.42), (1.45, -1.42)),
    "van": ([(2.45, 0.50, 0.84), (2.40, 0.86, 0.90), (1.75, 1.02, 0.95), (-1.0, 1.06, 0.96), (-2.40, 1.06, 0.95), (-2.45, 0.46, 0.92)], (1.80, -2.42, 1.10, -2.38, 2.12), (1.55, -1.50)),
    "pickup": ([(2.45, 0.52, 0.84), (2.38, 0.80, 0.90), (1.15, 0.96, 0.94), (-0.30, 1.0, 0.94), (-2.40, 1.0, 0.93), (-2.46, 0.50, 0.90)], (1.20, -0.40, 0.55, -0.30, 1.72), (1.55, -1.45))}


def wheel(r=0.32, w=0.20, n=7):
    a = np.arange(n) * 2 * math.pi / n; c, s_ = np.sin(a), np.cos(a); rim_ = np.stack([c, 0 * a, s_], 1); P_ = np.concatenate([rim_ * r, rim_ * r + [0, w, 0], [[0, w * 0.8, 0]]]); N_ = np.concatenate([rim_, rim_ * 0.7 + [0, 0.7, 0], [[0, 1.0, 0]]])
    m = mf.Mesh(P_, np.array([t for q in range(n) for j in [(q + 1) % n] for t in ((q, j, n + j), (q, n + j, n + q), (n + q, n + j, 2 * n))]), N_, P_[:, [0, 2]]); f = (m.face_normals() * m.N[m.I].sum(1)).sum(1) < 0; m.I[f] = m.I[f][:, ::-1]
    return m


def car(x, y, z, yaw=0.0, kind="hatch", paint=0, burnt=False, lit=0, pitch=0.0, roll=0.0, wheels=True, solid=True):
    """A dead car, about 200 triangles: pressed body, glasshouse, four wheels, lamps that may still burn (lit: 1 lamps, 2 lamps and beams)."""
    M = at(x, y, z, yaw, pitch, roll); st, (b0, b1, r0, r1, rh), axles = CARS[kind]; col = rgb(PAINTS[paint % len(PAINTS)]) if not burnt else np.array([0.30, 0.17, 0.12]) * (0.7 + 0.12 * (paint % 5)); sill = 0.25
    P_, I_ = [], []
    for (zz, t, w) in st:
        P_ += [(-w * 0.95, sill, zz), (-w, t - 0.10, zz), (-w + 0.12, t, zz), (w - 0.12, t, zz), (w, t - 0.10, zz), (w * 0.95, sill, zz)]
    for i in range(len(st) - 1):
        for j in range(5):
            a = i * 6 + j; I_ += [(a, a + 1, a + 7), (a, a + 7, a + 6)]
    e = (len(st) - 1) * 6; I_ += [(0, k, k + 1) for k in range(1, 5)] + [(e, e + k + 1, e + k) for k in range(1, 5)]
    m = outward(mf.Mesh(np.array(P_), np.array(I_), None, np.array(P_)[:, [2, 1]])); B("iron" if burnt else "paint", m.transform(M), col * (2.0 if burnt else 1.0))
    by = 0.88 if kind in ("hatch", "sedan") else 1.02; w0, w1 = st[2][2] - 0.10, st[2][2] - 0.24
    lo, hi = [(-w0, by, b0), (w0, by, b0), (w0, by, b1), (-w0, by, b1)], [(-w1, rh, r0), (w1, rh, r0), (w1, rh, r1), (-w1, rh, r1)]
    if not burnt:
        g = mf.concat([mf.quad(lo[k], lo[(k + 1) % 4], hi[(k + 1) % 4], hi[k]) for k in range(4)]); B("glass", outward(g, (0, by, (b0 + b1) / 2)).transform(M), (1, 1, 1))
        if kind == "van":
            for q in (-1, 1):
                pts = [(q * (w0 + 0.015), by, 0.55), (q * (w0 + 0.015), by, b1 + 0.03), (q * (w1 + 0.015), rh, r1 + 0.03), (q * (w1 + 0.015), rh, 0.55)]; B("paint", outward(mf.quad(*pts), (0, by, -1.0)).transform(M), col)
    q = [(-w1 - 0.03, rh, r0 + 0.04), (w1 + 0.03, rh, r0 + 0.04), (w1 + 0.03, rh, r1 - 0.04), (-w1 - 0.03, rh, r1 - 0.04)]; c4 = [(0, rh + 0.045, r0 - 0.25), (0, rh + 0.045, r1 + 0.25)]; m = mf.Mesh(np.array(q + c4), np.array([(0, 1, 4), (1, 5, 4), (1, 2, 5), (2, 3, 5), (3, 4, 5), (3, 0, 4)]), None, np.array(q + c4)[:, [0, 2]]); f = m.face_normals()[:, 1] < 0; m.I[f] = m.I[f][:, ::-1]; m.recompute_normals(); B("iron" if burnt else "paint", m.transform(M), col * (2.0 if burnt else 0.96))
    for k in range(4):
        bar(M, lo[k], hi[k], 0.05, col * (2.0 if burnt else 0.6) if burnt else (0.2, 0.2, 0.22))
    if wheels:
        for zz in axles:
            for q in (-1, 1):
                wm = wheel().rotate(z=-90 * q).move(q * (st[2][2] - 0.20), 0.31, zz); B("iron", wm.transform(M), (0.16, 0.16, 0.17) if not burnt else (0.4, 0.22, 0.14))
    zf, tf, wf = st[1]; zr, tr, wr = st[-2]
    for q in (-1, 1):
        p = (q * (wf - 0.26), tf - 0.15, zf + 0.055)
        if lit:
            glow(mf.disc(0.16, 6).rotate(x=90).move(*p).transform(M), "#fff2cf"); glow(mf.quad((q * wr - q * 0.05, tr - 0.22, zr - 0.05), (q * wr - q * 0.40, tr - 0.22, zr - 0.05), (q * wr - q * 0.40, tr - 0.05, zr - 0.05), (q * wr - q * 0.05, tr - 0.05, zr - 0.05)).transform(M), RED)
        elif not burnt:
            B("iron", mf.disc(0.16, 6).rotate(x=90).move(*p).transform(M), (0.7, 0.72, 0.75))
        if lit > 1:
            light_beam(on(M, p), on(M, (p[0] * 1.5, p[1] - 0.25, zf + 13.0)), 0.18, 1.7, "#fff0c4", 0.26, 0.0, 2)
    if lit:
        lamp(on(M, (0, tf + 0.25, zf + 1.0)), "#ffefc8", 26 if lit > 1 else 9, 17, on(M, (0, 0.0, zf + 10.0)), 34)
    if solid:
        s.box_collider(on(M, (0, (sill + by) / 2, (st[0][0] + st[-1][0]) / 2)), (2 * st[2][2], by - 0.12, st[0][0] - st[-1][0]), rotation=M[:3, :3], name="metal_car"); s.box_collider(on(M, (0, (by + rh) / 2, (r0 + r1 + b0 + b1) / 4)), (2 * w1 + 0.1, rh - by, (r0 - r1 + b0 - b1) / 2), rotation=M[:3, :3], name="metal_car")


def crushed(x, y, z, yaw, n, seed):
    """Cars after the press, stacked."""
    r = np.random.default_rng(seed)
    for k in range(n):
        m = mf.box(1.75, 0.62, 4.1); m.P[:, 1] += np.float32(0.10 * np.sin(m.P[:, 2] * 2.0 + k)); m.P[:, 0] *= np.float32(1 - 0.10 * (m.P[:, 1] > 0.3)); m.recompute_normals(False)
        M = at(x + r.uniform(-0.2, 0.2), y + 0.66 * k, z + r.uniform(-0.25, 0.25), yaw + r.uniform(-9, 9), r.uniform(-2, 2), r.uniform(-2, 2)); B("paint", m.transform(M), rgb(PAINTS[int(r.integers(0, 9))]) * 0.72)
        for q in (-0.89, 0.89):
            B("glass", outward(mf.quad((q, 0.30, -1.1), (q, 0.30, 0.6), (q, 0.46, 0.6), (q, 0.46, -1.1)), (0, 0.4, 0)).transform(M), (1, 1, 1))
    s.box_collider((x, y + 0.33 * n, z), (1.9, 0.66 * n, 4.2), yaw=yaw, name="metal_car")


def bus(M, tint="#d8462f", band="#efe3c8", lit=True, wreck=True):
    """The city bus, 11 m: nose at +z. Lit windows, two headlights, one wheel gone."""
    L, W, H = 11.0, 2.5, 3.0; c = rgb(tint); b = rgb(band)
    side = [(-L / 2, 0.35), (L / 2 - 0.10, 0.35), (L / 2, 0.8), (L / 2 - 0.05, 1.5), (L / 2 - 0.30, H - 0.15), (L / 2 - 0.6, H), (-L / 2 + 0.25, H), (-L / 2, H - 0.3)]
    m = mf.extrude_xy([(a, h) for a, h in side], W).rotate(y=-90); B("paint", m.transform(M), c); s.box_collider(on(M, (0, H / 2 + 0.17, 0)), (W, H - 0.35, L), rotation=M[:3, :3], name="metal_bus")
    for q in (-1, 1):
        bx("paint", M, 0.03, 0.34, L - 0.3, q * (W / 2 + 0.01), 1.02, -0.05, b); bx("paint", M, 0.03, 0.16, L - 0.6, q * (W / 2 + 0.01), 2.66, -0.1, b)
        for k in range(7):
            z0 = -L / 2 + 0.55 + 1.42 * k; w = 1.18; p = [(q * (W / 2 + 0.02), 1.48, z0), (q * (W / 2 + 0.02), 1.48, z0 + w), (q * (W / 2 + 0.02), 2.52, z0 + w), (q * (W / 2 + 0.02), 2.52, z0)]; g = outward(mf.quad(*p), (0, 2, z0))
            if lit and k not in (2, 5):
                glow(g.transform(M), "#ffd27a", 0.95 if k % 3 else 0.7)
            else:
                B("glass", g.transform(M), (1, 1, 1))
        for zz in (-3.4, 3.3):
            B("iron", wheel(0.50, 0.24, 10).rotate(z=-90 * q).move(q * (W / 2 - 0.18), 0.45, zz).transform(M), (0.15, 0.15, 0.16))
        glow(mf.disc(0.20, 8).rotate(x=90).move(q * 0.86, 0.80, L / 2 + 0.03).transform(M), "#fff4d6"); light_beam(on(M, (q * 0.86, 0.80, L / 2)), on(M, (q * 1.9, 0.4, L / 2 + 21.0)), 0.25, 3.0, "#fff0c8", 0.34, 0.0, 3)
        bx("glow", M, 0.30, 0.16, 0.03, q * 0.95, 0.9, -L / 2 - 0.02, rgb(RED))
    B("glass", outward(mf.quad((-1.12, 1.35, L / 2 + 0.03), (1.12, 1.35, L / 2 + 0.03), (1.12, 2.62, L / 2 - 0.20), (-1.12, 2.62, L / 2 - 0.20)), (0, 2, 0)).transform(M), (1, 1, 1))
    for (a, b_) in (((-1.0, 1.4), (0.5, 2.3)), ((0.5, 2.3), (0.1, 2.6)), ((0.5, 2.3), (1.0, 1.7))):
        k = lambda h: L / 2 + 0.05 - 0.23 * (h - 1.35) / 1.27                                                                                                       # noqa: E731
        bar(M, (a[0], a[1], k(a[1])), (b_[0], b_[1], k(b_[1])), 0.02, (0.9, 0.95, 1.0))
    lamp(on(M, (0, 0.8, L / 2 + 0.7)), "#fff0c8", 95, 34, on(M, (0, 0.5, L / 2 + 14.0)), 30); lamp(on(M, (2.4, 2.0, 0)), "#ffd27a", 9, 11); lamp(on(M, (-2.4, 2.0, 0)), "#ffd27a", 9, 11)


def fire_drum(x, y, z, seed=0, power=20.0, big=1.0):
    """An oil drum on fire."""
    r = np.random.default_rng(700 + seed); B("iron", mf.lathe([(0.31, 0.0), (0.33, 0.45), (0.31, 0.92)], 9).move(x, y, z), (0.42, 0.24, 0.17)); s.box_collider((x, y + 0.46, z), (0.6, 0.92, 0.6), name="metal_drum")
    flames(x, y + 0.86, z, 0.34 * big, 1.25 * big, seed); lamp((x, y + 1.75, z), "#ff8a34", power, 15); pool_light(x, y + 0.03, z, 3.4, 3.4, "#ff7a2a", 0.22); KEEP.append((x, y, z, 1.2))


def flames(x, y, z, w, h, seed=0):
    r = np.random.default_rng(800 + seed)
    for k in range(4):
        a = r.uniform(0, 6.28); d = 0.6 * w if k else 0; c, g = [("#fff0a8", 0.55), ("#ff9a2e", 1.0), ("#ff5a1e", 0.85), ("#ffb23a", 0.7)][k]; m = octa((x + d * math.cos(a), y + 0.42 * h * g, z + d * math.sin(a)), 0.55 * w, 0.55 * h * g); m.P[m.P[:, 1] > y + 0.8 * h * g] += np.float32([r.uniform(-0.12, 0.12), 0, r.uniform(-0.12, 0.12)]); glow(m, c)
    halo((x, y + 0.5 * h, z), 1.5 * h, "#ff7a2a", 0.30)


def crate_stack(x, y, z, yaw, n, seed=0, tint=(0.78, 0.66, 0.50)):
    r = np.random.default_rng(seed); h = 0.0
    for k in range(n):
        q = 1.15 - 0.18 * (k % 3); B("ply", mf.box(q, q * 0.8, q).transform(at(x + r.uniform(-0.1, 0.1), y + h, z + r.uniform(-0.1, 0.1), yaw + r.uniform(-14, 14))), np.array(tint) * r.uniform(0.75, 1.1), "box"); h += q * 0.8


def sofa(x, y, z, yaw, tint):
    M = at(x, y, z, yaw)
    bx("cloth", M, 2.1, 0.45, 0.9, 0, 0, 0, tint, "box"); bx("cloth", M, 2.1, 0.55, 0.26, 0, 0.42, -0.34, np.array(tint) * 0.85, "box")
    for q in (-1, 1):
        bx("cloth", M, 0.26, 0.66, 0.9, q * 1.02, 0, 0, np.array(tint) * 0.92, "box")


def spool(x, y, z, r=0.9, tint=(0.80, 0.66, 0.48)):
    B("ply", turn([(r, 0.0), (r, 0.12), (r * 0.45, 0.13), (r * 0.45, 0.76), (r, 0.77), (r, 0.89), (0, 0.89)], 10).move(x, y, z), tint); s.box_collider((x, y + 0.45, z), (1.5 * r, 0.89, 1.5 * r), name="wood_spool")


def tires(x, y, z, n=3):
    prof = [(0.20, 0.0)] + [q for k in range(n) for q in ((0.33, 0.24 * k), (0.40, 0.24 * k + 0.12))] + [(0.33, 0.24 * n), (0.18, 0.24 * n - 0.02), (0.18, 0.24 * n - 0.20)]
    B("iron", mf.lathe(prof, 8).move(x, y, z), (0.15, 0.15, 0.16)); s.box_collider((x, y + 0.12 * n, z), (0.7, 0.24 * n, 0.7), name="rubber_tires")


def jersey(x, y, z, yaw, L=3.6, tint=CREAM, stripe=None):
    """A concrete road barrier; `stripe` paints its top half."""
    M = at(x, y, z, yaw); m = mf.box(L, 0.95, 0.62); up = m.P[:, 1] > 0.5; m.P[up, 2] *= 0.38; m.recompute_normals(False); B("conc", m.transform(M), tint, "bbox" if abs(yaw % 90) < 0.1 else "mesh")
    if stripe is not None:
        for q in (-1, 1):
            for k in range(int(L // 0.9)):
                x0 = -L / 2 + 0.25 + 0.9 * k; f = lambda h: q * (0.31 - 0.192 * h / 0.95 + 0.012)                                                                  # noqa: E731
                B("paint", outward(mf.quad((x0, 0.42, f(0.42)), (x0 + 0.42, 0.42, f(0.42)), (x0 + 0.62, 0.86, f(0.86)), (x0 + 0.20, 0.86, f(0.86))), (0, 0.5, 0)).transform(M), rgb(stripe))


def container(x, y, z, yaw, tint, L=6.1, door=False):
    M = at(x, y, z, yaw); bx("iron", M, 2.44, 2.6, L, 0, 0, 0, tint, "box")
    for q in (-1, 1):
        for k in range(int(L // 0.76)):
            bx("iron", M, 0.05, 2.2, 0.30, q * 1.235, 0.2, -L / 2 + 0.5 + 0.76 * k, np.array(tint) * 0.80)


def amp(x, y, z, yaw, w=1.5, h=1.6, tint=(0.20, 0.19, 0.22), cones=2):
    M = at(x, y, z, yaw); bx("iron", M, w, h, 0.75, 0, 0, 0, tint, "box")
    for k in range(cones):
        r = min(w, h / cones) * 0.38; B("iron", mf.lathe([(0.0, -0.10), (r * 0.35, -0.05), (r, 0.02), (r * 1.12, 0.03)], 8).rotate(x=90).move(0, h * (k + 0.5) / cones, 0.385).transform(M), (0.62, 0.60, 0.62))


def string_lights(p0, p1, sag, color, step=1.5, r=0.10, colors=None):
    n = max(2, int(np.linalg.norm(np.subtract(p1, p0)) / step)); cable(p0, p1, sag, 0.025, min(n, 10)); t = (np.arange(n) + 0.5) / n; p = np.asarray(p0, float) * (1 - t)[:, None] + np.asarray(p1, float) * t[:, None]; p[:, 1] -= sag * 4 * t * (1 - t) + 0.14
    for k, q in enumerate(p):
        glow(octa(q, r), colors[k % len(colors)] if colors else color)


def street_lamp(x, z, yaw, lit=True, h=9.0, y=0.0):
    M = at(x, y, z, yaw); bar(M, (0, 0, 0), (0, h, 0), 0.13, (0.30, 0.32, 0.36)); bar(M, (0, h, 0), (0, h + 0.5, 2.2), 0.10, (0.30, 0.32, 0.36)); bx("iron", M, 0.42, 0.18, 1.1, 0, h + 0.42, 2.6, (0.30, 0.32, 0.36)); s.box_collider((x, y + h / 2, z), (0.35, h, 0.35), name="metal_lamp"); p = on(M, (0, h + 0.38, 2.6))
    if lit:
        glow(mf.box(0.34, 0.06, 0.9).move(0, h + 0.36, 2.6).transform(M), "#ffd08a"); lamp(p - [0, 0.2, 0], SODIUM, 78, 24); light_beam(p, (p[0], y + 0.1, p[2]), 0.3, 4.6, SODIUM, 0.20, 0.0, 2); pool_light(p[0], y + 0.035, p[2], 5.6, 5.6, SODIUM, 0.26); halo(p, 1.5, SODIUM, 0.5)
    else:
        glow(mf.box(0.34, 0.06, 0.9).move(0, h + 0.36, 2.6).transform(M), "#30302e")


def scoop(x, y, z, aim, color, power=40, reach=22, beam_to=None):
    """A work light on two legs."""
    p = np.array([x, y + 1.5, z]); d = unit(np.asarray(aim, float) - p); M = frame(p, d); bx("iron", M, 0.62, 0.42, 0.22, 0, -0.21, -0.12, (0.85, 0.62, 0.14)); glow(mf.quad((-0.27, -0.17, 0.0), (0.27, -0.17, 0.0), (0.27, 0.17, 0.0), (-0.27, 0.17, 0.0)).transform(M), color); lamp(p + d * 0.4, color, power, reach, p + d * 8, 42)
    for q in (-0.5, 0.5):
        bar(np.eye(4), (x + q, y, z + 0.3), p, 0.03, BLACK); bar(np.eye(4), (x + q, y, z - 0.3), p, 0.03, BLACK)
    if beam_to is not None:
        light_beam(p + d * 0.1, beam_to, 0.25, 2.2, color, 0.20, 0.0, 2)

# =============================================================================================== art: the building
def level(half, k):
    return (SY if half == "s" else NY)[k]


def rim(y, half, step=1.6):
    """Points along the torn edge of a floor: (x, z, unit vector toward the hole)."""
    out_ = []
    for h, (cx, cz, rx, rz, sd) in enumerate(([HOLES[y]] if y in HOLES else []) + BITES.get(y, [])):
        f = ragged(cx, cz, rx, rz, sd, 0.15 if h == 0 and y in HOLES else 0.13, 7.0 if h == 0 and y in HOLES else 4.0); n = int(2 * math.pi * (rx + rz) / 2 / step)
        for k in range(n):
            a = 2 * math.pi * (k + 0.5) / n; d = np.array([math.cos(a), math.sin(a)]); t = np.linspace(0.3, 1.9, 60); v = f(cx + d[0] * rx * t, cz + d[1] * rz * t); g = np.flatnonzero(v > 0)
            if not len(g):
                continue
            q = t[g[0]]; x, z = cx + d[0] * rx * q, cz + d[1] * rz * q; lo, hi = (SZ0, SZ1) if half == "s" else (NZ0, NZ1)
            if CX0 + 0.3 < x < CX1 - 0.3 and lo + 0.3 < z < hi - 0.3 and standing(x, z, y, -0.3):
                w = unit([-d[0] / rx, -d[1] / rz]); out_.append((x, z, w[0], w[1], h))
    return out_


def build_edges():
    """Bent bars, hanging slabs and a string of bulbs round every torn floor: looking down the void you count the levels by color."""
    r = np.random.default_rng(31)
    for half in "sn":
        for k in range(1, 7):
            y = level(half, k); pts = rim(y, half)
            for i, (x, z, nx, nz_, h) in enumerate(pts):
                if r.random() < 0.48:
                    L = r.uniform(0.5, 1.5); p = np.array([x - nx * 0.2, y - r.uniform(0.12, 0.4), z - nz_ * 0.2]); q = p + np.array([nx * L, -r.uniform(0.0, 0.9) * L, nz_ * L]); B("iron", rod(p, q, 0.035), RUSTY)
                if h == 0 and y in HOLES and i % 2 == 0 and i + 2 < len(pts):
                    q = pts[i + 2]
                    if math.hypot(q[0] - x, q[1] - z) < 6:
                        a, b = np.array([x + nx * 0.12, y + 0.10, z + nz_ * 0.12]), np.array([q[0] + q[2] * 0.12, y + 0.10, q[1] + q[3] * 0.12]); B("iron", rod(a, b, 0.018), BLACK); glow(octa(a, 0.11), THEME[k] if k < 6 else AMBER)
                if r.random() < 0.055 and h == 0:                           # a slab that still hangs on its bars
                    M = at(x + nx * 0.9, y - 1.7, z + nz_ * 0.9, math.degrees(math.atan2(nx, nz_)), r.uniform(50, 80), r.uniform(-12, 12)); sl = np.array([x + nx * 0.9, y - 1.7, z + nz_ * 0.9])
                    if line_gap(sl) > 4.2:
                        bx("conc", M, r.uniform(1.6, 3.0), 0.42, r.uniform(1.6, 2.6), 0, -0.2, 0, RAW, "box")
                        for q in (-0.5, 0.5):
                            B("iron", rod((x - nx * 0.1 + q * nz_, y - 0.3, z - nz_ * 0.1 - q * nx), sl + [q * nz_ * 0.8, 0.5, -q * nx * 0.8], 0.035), RUSTY)
            hot = [q for q in pts if q[4] == 0]
            for q in hot[::max(1, len(hot) // 3)][:3]:                      # the bulbs light the lip
                lamp((q[0] + q[2] * 0.8, y + 0.7, q[1] + q[3] * 0.8), THEME[k], 7.0, 9)
            for j in range(2):                                              # rain runs off the lip
                if hot:
                    q = hot[int(r.integers(0, len(hot)))]; below = [v for v in (SY if half == "s" else NY) if v < y and standing(q[0] + q[2] * 0.35, q[1] + q[3] * 0.35, v)]; fall((q[0] + q[2] * 0.35, y - 0.2, q[1] + q[3] * 0.35), min(26.0, y - 0.2 - (max(below) if below else (-6 if half == "s" else -3))), 0.8, k * 10 + j + (5 if half == "n" else 0))


BLOCK = [(-22.5, -10.5, -56, -47, -9, 60), (43.5, 56, -57, -47, -9, 60), (-86, -77, 38, 50, -9, 60)]          # stair towers: no panels there


def build_fascia():
    """Cast panels hung on every slab edge; one in three carries the color of its floor. Many are gone, some hang by one bolt."""
    r = np.random.default_rng(8); sides = []
    for half in "sn":
        z0, z1 = (SZ0, SZ1) if half == "s" else (NZ0, NZ1); zo = z0 if half == "s" else z1; no = -1.0 if half == "s" else 1.0
        for k in range(1, 7):
            y = level(half, k)
            if y == 0:
                continue
            sides += [(half, k, y, (CX0 + 3 + 6 * i, zo), (0, no)) for i in range(22)] + [(half, k, y, (xe, z0 + 3 + 6 * i), (nx, 0)) for xe, nx in ((CX0, -1.0), (CX1, 1.0)) for i in range(7)]
    for (half, k, y, (x, z), (nx, nz_)) in sides:
        roof = k == 6; hgt, top = (1.75, 1.0) if roof else (1.12, 0.26); c = np.array([x + nx * 0.14, y + top - hgt, z + nz_ * 0.14]); bad = r.random() < (0.10 if roof else 0.17); t = r.random(); u = r.random(); q = r.random()
        if any(a < x < b and c_ < z < d for (a, b, c_, d, *_) in BLOCK) or not standing(x - nx * 0.6, z - nz_ * 0.6, y, 0.3):
            continue
        if line_gap((x, y + 0.5, z)) < 7.0 or (x == CX0 and -36 < z < -18) or (x == CX1 and 14 < z < 40) or (x == CX1 and -22 < z < -8 and y in (24, 30)) or (x == CX0 and 22 < z < 38 and y == 3) or bad:
            continue
        L = 5.72; yaw = 0 if nx == 0 else 90; M = at(*c, yaw); tint = np.array(RAW) * (0.86 + 0.2 * u)
        if q < 0.34:
            tint = rgb(LEVEL[min(k, 5)]) * 0.95 + 0.16
        if t < 0.10 and not roof:                                           # one bolt left
            M = at(c[0], c[1] - 0.6, c[2], yaw) @ rot_z(float(r.choice([-1, 1]) * r.uniform(9, 20)))
        p = [(-L / 2, 0.085), (L / 2, 0.085), (L / 2, -0.085), (-L / 2, -0.085)]; m = mf.concat([mf.quad((a[0], 0, a[1]), (b[0], 0, b[1]), (b[0], hgt, b[1]), (a[0], hgt, a[1])) for a, b in ((p[0], p[1]), (p[2], p[3]))] + [mf.quad((-L / 2, hgt, 0.085), (L / 2, hgt, 0.085), (L / 2, hgt, -0.085), (-L / 2, hgt, -0.085)), mf.quad((-L / 2, 0, -0.085), (L / 2, 0, -0.085), (L / 2, 0, 0.085), (-L / 2, 0, 0.085))])
        B("conc", m.transform(M), tint); s.box_collider(on(M, (0, hgt / 2, 0)), (L, hgt, 0.17), rotation=M[:3, :3], name="concrete_panel")
        if roof:
            bx("conc", M, L, 0.12, 0.42, 0, hgt, 0, CREAM)


def build_tubes():
    """Batten lamps under every ceiling and bare tubes along the slot, each floor in its own color; a third of them are dead."""
    r = np.random.default_rng(17)
    for half in "sn":
        rows = (-36.0, -12.0) if half == "s" else (12.0, 36.0)
        for k in range(6):
            y1 = level(half, k + 1) - SLAB; y0 = level(half, k); base = THEME[k]
            for i in range(11):
                for j, z in enumerate(rows):
                    x = -72.0 + 12.0 * i + (6.0 if (i + j) % 2 == 0 else -6.0) * 0 + 6.0
                    if x > CX1 - 2 or (i + j) % 2 or not standing(x, z, level(half, k + 1), 1.4):
                        continue
                    dead = r.random() < (0.16 if k not in (5,) else 0.45); hang = r.random() < 0.13; col = base
                    if k == 4 and (i + j) % 4 == 0:
                        col = ACID if i == 3 else VIOLET
                    if k == 3 and i % 5 == 4:
                        col = SODIUM
                    M = at(x, y1 - 0.24, z, 90 if half == "n" else 0, 0, 0) if not hang else at(x, y1 - 0.75, z, 90 if half == "n" else 0, 24, 0)
                    bx("iron", M, 0.34, 0.12, 2.5, 0, 0.10, 0, (0.45, 0.46, 0.48))
                    glow(mf.box(0.20, 0.10, 2.3).transform(M), rgb(col) * 0.35 + 0.65 if not dead else DEADBULB)
                    if hang:
                        bar(np.eye(4), on(M, (0, 0.2, -1.1)), (x, y1, z - 1.0 if half == "s" else z), 0.02, BLACK)
                    if not dead:
                        lamp((x, y1 - 0.45, z), col, (34 if k else 26) * (0.6 if col is ACID else 1.0), 17); halo((x, y1 - 0.30, z), 1.3, col, 0.30)
                        if standing(x, z, y0, 2.6) and not (half == "s" and k == 0):
                            pool_light(x, y0 + 0.03, z, 0.9, 4.6, col, 0.26, 90 if half == "n" else 0)
            for i in range(11):                                             # the slot: bare tubes on both lips
                x = CX0 + 6 + 12.0 * i; z = SZ1 if half == "s" else NZ0; e = 0.16 if half == "s" else -0.16
                if not standing(x, z - e * 3, level(half, k + 1), 0.8) or r.random() < 0.30 or any(a - 5.2 < x < b + 5.2 for a, b in (WX, EX)):
                    continue
                p = np.array([x, level(half, k + 1) - 0.25, z + e]); glow(rod(p - [4.6, 0, 0], p + [4.6, 0, 0], 0.075), rgb(base) * 0.7 + 0.25); lamp(p + [0, -0.35, e * 5], base, 12, 11)


def build_lines_art():
    """Each flight line wears one color of light: hazard, cyan, amber, pink, teal, magenta, red."""
    # VOID DIVE: a gate hung from the jib over the hole, striped boards round the roof edge, a gate at the trench
    p, *_ = flight_lines()["VOID DIVE"]
    i = int(np.argmin(np.abs(p[:, 1] - 45.5))); M = ring_light(p[i], p[i + 3] - p[i - 3], 5.2, AMBER, 26, 0.17); g = jib(p[i][0] + 3)
    for q in (-1, 1):
        B("iron", rod(on(M, (q * 3.4, 4.3, 0)), g + [0, -0.2, 0], 0.04), BLACK)
    for y, half in ((30.0, "s"), (33.0, "n")):
        for (x, z, nx, nz_, h) in rim(y, half, 5.5):
            if h == 0 and line_gap((x, y + 0.8, z)) > 4:
                M = at(x - nx * 1.1, y, z - nz_ * 1.1, math.degrees(math.atan2(nx, nz_)))
                for q in (-1, 1):
                    bar(M, (q * 1.15, 0, -0.3), (q * 1.15, 1.35, 0), 0.05, (0.25, 0.25, 0.27))
                for q in range(6):
                    x0 = -1.58 + 0.53 * q; c = (1.0, 0.70, 0.08) if q % 2 == 0 else (0.10, 0.10, 0.11); f = mf.quad((x0, 0.86, 0.03), (x0 + 0.53, 0.86, 0.03), (x0 + 0.53, 1.32, 0.03), (x0, 1.32, 0.03)); b = mf.quad((x0 + 0.53, 0.86, -0.03), (x0, 0.86, -0.03), (x0, 1.32, -0.03), (x0 + 0.53, 1.32, -0.03)); B("paint", mf.concat([f, b]).transform(M), c)
                s.box_collider(on(M, (0, 0.7, 0)), (3.2, 1.3, 0.12), rotation=M[:3, :3], name="metal_barrier")
                glow(octa(on(M, (1.4, 1.55, 0)), 0.17), AMBER)
    x = -80.5                                                               # over the basement door, facing the void: chevrons to the way out
    for q in range(3):
        for sg in (-1, 1):
            glow(rod((x + 2.4 - 0.9 * q, -0.9, 0), (x + 3.5 - 0.9 * q, -0.9, sg * 1.1), 0.09), AMBER)
    ring_light((-103.0, 3.6, 0.3), (1, -0.42, 0), 4.3, AMBER, 22, 0.15)
    # DECK SLALOM: collars of light on the posts you swing round, arrows on the floor
    for x in COLX:
        if -66 < x < 50 and standing(x, -30.0, 12.0, 0.6) and standing(x, -30.0, 18.0, 0.6):
            for yy in (13.0, 16.1):
                glow(mf.lathe([(0.58, 0.0), (0.58, 0.16)], 8).move(x, yy, -30.0), CYAN)
    for x in (52.0, -56.0):
        z = -25.6 if x > 0 else -38.0
        for q in (-1, 1):
            glow(rod((x, 12.1, z + q * 4.4), (x, 17.3, z + q * 4.4), 0.10), CYAN)
        glow(rod((x, 17.35, z - 4.4), (x, 17.35, z + 4.4), 0.10), CYAN)
    for (x, z, sp) in ((45, -26, 70), (24, -36.6, 90), (6, -30, 115), (-12, -23.4, 90), (-30, -30, 65), (-48, -36.8, 90)):
        decal((x, 12.0, z), (0, 1, 0), 3.6, "arrows", up=(-1, 0, 0), spin=sp - 90, tint=(0.5, 1.1, 1.3), off=0.03)
    # DRUM SPIRAL: one unbroken rope of amber along the inner wall of ramp B, white studs on ramp A
    yf = DRUM_B[2]; a = np.arange(94.0, 1167.0, 9.0); neon(on_circle(DC, DR0 - 0.06, a, yf(a) + 0.62), "#ffb648", 0.085)
    yf = DRUM_A[2]
    for a in np.arange(290.0, 1330.0, 22.5):
        glow(octa(on_circle(DC, DR0 - 0.05, np.array(a), float(yf(np.array(a))) + 0.55), 0.10), "#e8f0ff")
    ring_light(on_circle(DC, DR1 + 1.6, np.array(270.0), 3.4), (1, 0, 0), 3.6, AMBER, 20, 0.15)
    # SKYBRIDGE GAP: teal frames on both broken ends
    z0, z1, y, g0, g1 = BRIDGE
    for x in (g0 + 0.05, g1 - 0.05):
        for (a, b) in (((y + 0.2, z0), (y + 6.0, z0)), ((y + 6.0, z0), (y + 6.0, z1)), ((y + 6.0, z1), (y + 0.2, z1))):
            glow(rod((x, a[0], a[1]), (x, b[0], b[1]), 0.10), TEAL)
        lamp((x, y + 4.6, -15.0), TEAL, 22, 15)
    p, *_ = flight_lines()["SKYBRIDGE GAP"]; i = int(np.argmin(np.abs(p[:, 1] - 8.4))); ring_light(p[i], p[i + 3] - p[i - 3], 5.0, TEAL, 24, 0.16)
    # THE SLOT: red edges on every short ramp you pass over or under
    for (x0, x1, ys, yn) in HALF:
        if yn < 8 or yn > 22:
            continue
        for x in (x0 - 0.05, x1 + 0.05):
            glow(rod((x, ys - 0.18, SZ1 + 0.3), (x, yn - 0.18, NZ0 - 0.3), 0.07), RED)
    ring_light((-96.0, 16.4, 0.6), (1, 0.02, 0), 4.4, RED, 22, 0.15)


def build_bus():
    """What made the hole: the bus hangs in it, nose down, on the crane's hook, with its lamps still on."""
    c = np.array([13.0, 19.6, 8.6]); M = translate(*c) @ rot_y(200) @ rot_x(66) @ rot_z(8) @ translate(0, -1.5, 0); bus(M)
    e = on(M, (0, 1.6, -5.2)); hk = HOOK - [0, 1.0, 0]; block = np.array([e[0], e[1] + 5.0, e[2]])
    for q in (-0.35, 0.35):
        B("iron", rod(hk + [q, 0, 0], block + [q, 0.6, 0], 0.045), BLACK)
    B("iron", mf.box(1.1, 1.3, 0.5).move(block[0], block[1] - 0.5, block[2]), CRANE)
    for q in ((-1.1, 3.0, -4.9), (1.1, 3.0, -4.9), (-1.1, 0.5, -5.3), (1.1, 0.5, -5.3)):
        B("iron", rod(block, on(M, q), 0.04), BLACK)
    # the flood lamp on the jib that keeps an eye on it
    p = jib(19.0) + [0, -0.5, 0]; bx("iron", at(*p), 0.9, 0.5, 0.9, 0, -0.2, 0, BLACK); glow(mf.disc(0.36, 10).rotate(x=180).move(p[0], p[1] - 0.22, p[2]), "#eaf2ff"); light_beam(p - [0, 0.3, 0], (9.0, 4.0, 1.0), 0.4, 9.5, "#cfe0ff", 0.16, 0.0, 3)
    lamp(p - [0, 0.5, 0], "#dbe8ff", 2400, 82, (9.0, 4.0, 2.0), 12); halo(p - [0, 0.5, 0], 3.0, "#dbe8ff", 0.5)
    # the tanker that went all the way down
    M = at(-24.0, -5.2, -20.0, 62, 6, 10); B("paint", mf.lathe([(0.0, -4.6), (0.9, -4.55), (1.3, -4.2), (1.3, 4.2), (0.9, 4.55), (0.0, 4.6)], 12).rotate(x=90).move(0, 1.3, -1.0).transform(M), rgb("#c9c2ae")); s.box_collider(on(M, (0, 1.3, -1.0)), (2.3, 2.3, 9.0), rotation=M[:3, :3], name="metal_tank")
    for zz in (-3.0, 0.0, 2.6):
        B("paint", mf.lathe([(1.33, zz), (1.33, zz + 0.35)], 12).rotate(x=90).move(0, 1.3, -1.0).transform(M), rgb("#d8462f"))
    bx("paint", M, 2.3, 2.2, 2.0, 0, 0.2, 5.0, rgb("#d8462f"), "box"); bx("glass", M, 2.0, 0.8, 0.1, 0, 1.4, 6.0, (1, 1, 1))
    for q in (-0.8, 0.8):
        glow(mf.disc(0.17, 6).rotate(x=90).move(q, 0.75, 6.03).transform(M), "#fff2cf")
    light_beam(on(M, (0.8, 0.75, 6.0)), on(M, (1.5, 0.6, 20.0)), 0.2, 2.2, "#dff5e4", 0.28, 0.0, 2); lamp(on(M, (0, 0.9, 6.8)), "#e8f8e8", 34, 20, on(M, (0, 0, 16)), 34)


def skull_frame():
    a = math.radians(SKULL_AZ); return frame(SKULL_C, (math.sin(a), 0, math.cos(a)))


def build_skull():
    """The dead neon sign: a bone-white skull 28 m high on the north roof. Its mouth is a gate, between the teeth; one eye still burns."""
    M = skull_frame(); BONE = (1.30, 1.22, 1.06); half = [(0, 27.6), (4.8, 27.0), (8.7, 24.9), (11.0, 21.2), (11.1, 17.6), (10.0, 15.2), (8.0, 14.0), (7.2, 12.2), (6.9, 4.6), (5.2, 2.4), (0, 2.1)]
    poly = [(x, y) for x, y in half] + [(-x, y) for x, y in half[-2:0:-1]]; mouth = [(-5.2, 3.8), (5.2, 3.8), (5.5, 4.4), (5.7, 12.9), (5.2, 13.7), (-5.2, 13.7), (-5.7, 12.9), (-5.5, 4.4)]
    eye = lambda sx, k=1.0: [(sx * (4.9 + k * (3.5 * math.cos(2 * math.pi * q / 11) + 0.5 * math.sin(2 * math.pi * q / 11))), 19.0 + k * 2.9 * math.sin(2 * math.pi * q / 11)) for q in range(11)]       # noqa: E731
    nose = [(0, 17.6), (1.7, 14.9), (0.55, 14.6), (0, 15.3), (-0.55, 14.6), (-1.7, 14.9)]
    B("iron", mf.extrude_xy(poly, 0.45, [mouth, eye(-1), nose]).transform(M), BONE, "mesh")
    for k, x in enumerate((-4.3, -2.58, -0.86, 0.86, 2.58, 4.3)):           # teeth: plates that stand into the gate, two knocked out
        if k != 4:
            bx("iron", M, 1.42, 1.15 - 0.1 * abs(x) / 4, 0.34, x, 12.62 + 0.1 * abs(x) / 4, 0, BONE, "box")
        if k != 1:
            bx("iron", M, 1.36, 0.95, 0.34, x, 3.75, 0, BONE, "box")
    for (z, sgn) in ((0.36, 1), (-0.36, -1)):
        glow_ = (lambda p, c, r=0.13, cl=True: neon([(x, y, z) for x, y in p], c, r, cl, M))                                                                                                              # noqa: E731
        glow_([(x * 0.965, 14.8 + (y - 14.8) * 0.965) for x, y in poly], MAGENTA, 0.20); glow_([(x * 1.06, 8.75 + (y - 8.75) * 1.05) for x, y in mouth], "#ff7a1f", 0.14); glow_([(x, 15.9 + (y - 15.9) * 1.25) for x, y in nose], MAGENTA, 0.11)
        m = mf.Mesh(np.array([(4.9, 19.0, z * 0.70)] + [(x, y, z * 0.70) for x, y in eye(1)]), np.array([(0, 1 + q, 1 + (q + 1) % 11) for q in range(11)]), np.tile([0, 0, float(sgn)], (12, 1)), np.zeros((12, 2))); f = m.face_normals()[0, 2] * sgn; B("glass", (m if f > 0 else m.flip()).transform(M), (1, 1, 1))
        glow_(eye(-1, 1.08), MAGENTA, 0.12); star = [(4.9 + (2.5 if q % 2 == 0 else 1.05) * math.sin(2 * math.pi * q / 10), 18.9 + (2.5 if q % 2 == 0 else 1.05) * math.cos(2 * math.pi * q / 10)) for q in range(10)]; glow_(star, "#ffe23a", 0.19); glow_(eye(1, 1.08), "#ffe23a", 0.12)
        for sx in (-1, 1):                                                  # cracks, brows
            glow_([(sx * 9.4, 24.2), (sx * 5.6, 23.4), (sx * 2.2, 21.4)], "#ff7a1f", 0.12, False)
        B("paint", mf.quad((1.6, 27.0, z * 0.70), (2.1, 27.0, z * 0.70), (3.4, 23.9, z * 0.70), (2.9, 24.0, z * 0.70)).transform(M) if sgn < 0 else mf.quad((2.9, 24.0, z * 0.70), (3.4, 23.9, z * 0.70), (2.1, 27.0, z * 0.70), (1.6, 27.0, z * 0.70)).transform(M), (0.10, 0.08, 0.10))
    for k in range(11):                                                     # the crest: tall spikes of tube light, hot at the roots
        x = -5.0 + k; h = 7.2 - 0.20 * (x + 0.8) ** 2; b = 26.9 - 0.022 * x * x; lean = 0.20 * x + 0.5
        neon([(x - 0.52, b, 0), (x + lean, b + h, -0.2), (x + 0.52, b, 0)], [MAGENTA, "#ff7a1f", "#ff5ab4"][k % 3], 0.14, False, M)
    # steel that carries it, and the walkway behind the eyes
    for x in (-8.6, -6.6, 6.6, 8.6):
        bar(M, (x, 0, -0.5), (x, 21.5 if abs(x) < 8 else 16.0, -0.5), 0.13, (0.30, 0.30, 0.34)); bar(M, (x, 0, -5.4), (x, 15.0, -0.6), 0.11, (0.30, 0.30, 0.34))
    for y in (3.4, 9.0, 15.0):
        for q in (-1, 1):
            bar(M, (q * 6.6, y, -0.5), (q * 8.6, y + 3.0, -0.5), 0.07, (0.30, 0.30, 0.34)); bar(M, (q * 7.6, y * 0.98, -0.6), (q * 7.6, y * 0.98, -5.4 + 4.8 * y / 15.0), 0.07, (0.30, 0.30, 0.34))
    bx("grate", M, 17.0, 0.1, 2.3, 0, 15.1, -1.7, (0.8, 0.8, 0.85), "box"); bar(M, (-8.5, 16.2, -2.8), (8.5, 16.2, -2.8), 0.05, STEEL)
    for k in range(5):
        bar(M, (-8.5 + 4.25 * k, 15.1, -2.8), (-8.5 + 4.25 * k, 16.2, -2.8), 0.04, STEEL)
    for q in (-1, 1):
        lamp(on(M, (q * 6.0, 1.2, 8.5)), "#ffe9c8", 190, 40, on(M, (q * 2.0, 18.0, 0)), 50); lamp(on(M, (q * 6.0, 1.2, -9.5)), "#ffd8c8", 150, 40, on(M, (q * 2.0, 18.0, 0)), 50); lamp(on(M, (q * 8.4, 9.0, 3.4)), MAGENTA, 90, 30); lamp(on(M, (q * 8.4, 9.0, -3.6)), MAGENTA, 70, 26)
        for z in (8.5, -9.5):
            bx("iron", M, 0.9, 0.4, 0.5, q * 6.0, 0, z, BLACK); glow(mf.box(0.74, 0.08, 0.36).move(q * 6.0, 0.42, z).transform(M), "#fff6e4")
    lamp(on(M, (0, 30.5, 1.5)), "#ff5a7a", 60, 24); lamp(on(M, (4.9, 19.0, 2.6)), "#ffe23a", 30, 15); halo(on(M, (4.9, 19.0, 0)), 6.0, "#ffe23a", 0.22)
    pool_light(*(on(M, (0, 0, 7.0)) + [0, 0.035, 0]), 9.0, 7.0, MAGENTA, 0.26, SKULL_AZ); pool_light(*(on(M, (0, 0, -9.0)) + [0, 0.035, 0]), 8.0, 5.0, MAGENTA, 0.20, SKULL_AZ); KEEP.append((*SKULL_C, 6.0))
    for q in (-1, 1):                                                       # guy wires
        cable(on(M, (q * 9.5, 20.0, -0.4)), on(M, (q * 14.5, 0.1, -9.0)), 0.0, 0.03, 2)


def build_pipes():
    """Sprinkler mains and cable trays under every ceiling: they pull the eye down the deck."""
    for half in "sn":
        rows = ((-33.0, 0.10, (0.72, 0.20, 0.16)), (-21.0, 0.10, (0.72, 0.20, 0.16)), (-20.4, 0.06, (0.55, 0.56, 0.60))) if half == "s" else ((21.0, 0.10, (0.72, 0.20, 0.16)), (33.6, 0.06, (0.55, 0.56, 0.60)), (39.0, 0.10, (0.72, 0.20, 0.16)))
        for k in range(6):
            y = level(half, k + 1)
            for (z, r_, c) in rows:
                keep = [all(standing(x, z, y, 0.4) for x in np.linspace(CX0 + 12.0 * i, CX0 + 12.0 * i + 12.0, 7)) for i in range(11)] + [False]
                for i in range(11):
                    x0 = CX0 + 12.0 * i
                    if keep[i]:
                        if i % 2 == 0 or not keep[i - 1]:                   # 24 m lengths where the ceiling allows it
                            B("iron", rod((x0, y - SLAB - 0.28, z), (x0 + (24.0 if i % 2 == 0 and keep[i + 1] else 12.0), y - SLAB - 0.28, z), r_), c)
                        if i % 2 == k % 2 and r_ > 0.08:
                            B("iron", rod((x0 + 6.0, y - SLAB - 0.28, z), (x0 + 6.0, y - SLAB - 0.28, z + (3.4 if i % 4 < 2 else -3.4)), 0.05), c)


def build_litter():
    """What a floor collects in ten years: flyers, bags, cones, tape. Mostly single quads, thick round the posts and thin in the lanes."""
    r = np.random.default_rng(91); kinds = ["cassette", "fist", "bolt", "eye", "rat", "sun", "wheel", "speaker"]
    for half in "sn":
        rows = SCOL if half == "s" else NCOL
        for k in range(7):
            y = level(half, k); wet = half == "s" and k == 0
            for x in COLX:
                for z in rows:
                    zz = z + (0.45 if z == NZ0 else -0.45 if z == SZ1 else 0)
                    if not standing(x, zz, y, 1.2):
                        continue
                    if k < 6 and r.random() < 0.34 and standing(x, zz, level(half, k + 1), 0.5):              # a flyer pasted on the post, facing the lane
                        a = float(r.choice([0, 90, 180, 270])); n = np.array([math.sin(math.radians(a)), 0, math.cos(math.radians(a))]); decal(np.array([x, y + r.uniform(1.0, 1.7) + (0 if r.random() < 0.7 else 2.6), zz]) + n * 0.47, n, r.uniform(0.7, 1.05), kinds[int(r.integers(0, 8))], spin=float(r.uniform(-9, 9)), off=0.02, aspect=0.72)
                    if wet:
                        continue
                    for _ in range(int(r.integers(0, 3))):                  # paper on the floor
                        d, a = r.uniform(0.7, 3.4), r.uniform(0, 6.28); p = (x + d * math.cos(a), y, zz + d * math.sin(a))
                        if standing(p[0], p[2], y, 0.5) and (CX0 + 1 < p[0] < CX1 - 1):
                            decal(p, (0, 1, 0), r.uniform(0.35, 0.75), kinds[int(r.integers(0, 8))], up=(0, 0, 1), spin=float(r.uniform(0, 360)), tint=0.85, off=0.02, aspect=0.75)
                    t = r.random(); a = r.uniform(0, 6.28); p = (x + 1.1 * math.cos(a), zz + 1.1 * math.sin(a))
                    if t < 0.13:
                        for q in range(int(r.integers(1, 4))):
                            bag(p[0] + r.uniform(-0.5, 0.5), y, p[1] + r.uniform(-0.5, 0.5), int(r.integers(0, 9999)))
                    elif t < 0.22 and line_gap((p[0], y + 1, p[1])) > 3:
                        cone(p[0], y, p[1], int(r.integers(0, 9999)))
                    if r.random() < 0.10:
                        q = (x + r.uniform(-5, 5), zz + r.uniform(4, 7))
                        if standing(q[0], q[1], y, 2.4) and CX0 + 3 < q[0] < CX1 - 3:
                            decal((q[0], y, q[1]), (0, 1, 0), r.uniform(2.4, 4.2), "skid", up=(1, 0, 0), spin=float(r.uniform(-30, 30)), off=0.025)
    # the street mirrors the building: every floor's color lies in the wet asphalt
    for i in range(30):
        x = -75.0 + 4.4 * i + r.uniform(-1, 1); k = int(r.integers(0, 6)); streak(x, 0.03, -58.0 - r.uniform(0, 6), r.uniform(7, 15), r.uniform(0.5, 1.3), [SODIUM, "#ffb060", CYAN, MAGENTA, "#ff6a2a", SODIUM][k], r.uniform(0.28, 0.5), r.uniform(-4, 4))
    for i in range(24):
        streak(-74.0 + 5.4 * i + r.uniform(-1, 1), 0.03, 54.0 + r.uniform(-2.4, 2.4), r.uniform(2, 4.6), r.uniform(0.25, 0.7), [PINK, "#ffb060", PINK, "#8fc8ff"][i % 4], r.uniform(0.25, 0.45), r.uniform(-6, 6))
    for i in range(14):
        streak(59.0 + r.uniform(0, 12), 0.03, -46.0 + 4.6 * i if i < 9 else 44.0 + 1.0 * i - 9, r.uniform(3, 7), r.uniform(0.3, 0.8), [SODIUM, CYAN, MAGENTA, "#ffb060"][i % 4], r.uniform(0.24, 0.42), 90 + r.uniform(-5, 5))
    for i in range(9):
        streak(-84.0 - r.uniform(0, 10), 0.03, 9.5 + 1.2 * i if i < 4 else 38.0 + 2 * (i - 4), r.uniform(3, 6), r.uniform(0.3, 0.7), [SODIUM, TEAL, "#ffb060"][i % 3], r.uniform(0.24, 0.4), 90 + r.uniform(-5, 5))
    for (x, z) in ((-14, -55), (20, -54), (36, -55), (-44, -66), (8, -90), (92, -46), (108, -70), (-96, -56), (-92, 48), (62, 10), (80, -6), (118, 6), (-30, 57.6), (44, 50)):
        for q in range(int(r.integers(2, 5))):
            (bag if r.random() < 0.6 else cone)(x + r.uniform(-1.6, 1.6), 0.0, z + r.uniform(-0.9, 0.9), int(r.integers(0, 9999)))
    for (p, c, sz, sp) in (((-27.0, 0.0, -68.5), "vandal", 13.0, 8), ((24.0, SY[6], -30.0), "vandal", 15.0, -80), ((-8.0, NY[6], 40.0), "crown", 7.0, 180), ((72.0, 0.0, -20.0), "face", 9.0, -90), ((-105.0, 0.0, 24.0), "crown", 7.0, 90)):
        decal(p, (0, 1, 0), sz, c, up=(0, 0, 1), spin=sp, tint=0.9, off=0.042)
    for (x, z, sp, sz) in ((-34, -76, 70, 7), (-12, -70, 100, 8), (2, -92, 80, 6), (46, -78, 60, 8), (-70, -78, 95, 8), (70, -52, 30, 7), (82, -8, 10, 7), (-112, -80, 60, 7), (96, 48, 80, 6), (-90, 22, 95, 6)):
        decal((x, 0.0, z), (0, 1, 0), sz, "skid", up=(0, 0, 1), spin=sp, tint=2.0, off=0.026)
    # kerbs and pavements, so the street has an edge
    for (x0, x1, z0, z1) in ((-74, 14, -52.4, -48.2), (40, 54, -57.6, -54.2), (-116, 116, -96, -92.6), (-84, 52, 58.2, 60), (112.5, 117, -92, 60), (-132, -128.6, -92, 10)):
        B("conc", mf.box(x1 - x0, 0.16, z1 - z0).move((x0 + x1) / 2, 0, (z0 + z1) / 2), (0.70, 0.70, 0.74), "box")


# =============================================================================================== art: what people left on each floor
def cars_on(half, k, spots, r, burnt=False, lit=()):
    """Fill marked bays: (bay x index, row 0-3) pairs; skips every spot that would be in somebody's way."""
    y = level(half, k); n = 0; kinds = ["hatch", "sedan", "van", "hatch", "pickup", "sedan"]
    rows = [-39.5, -27.5, -15.5] if half == "s" else [8.5, 20.5, 32.5, 44.5]
    for j, (bay, row) in enumerate(spots):
        x, z = 1.5 + 3.0 * bay, rows[row]
        if not free(x, y, z, 1.7, 3.9):
            print("   car skipped on %s%d at (%.0f, %.0f)" % (half, k, x, z)); continue
        car(x, y, z, float(r.choice([0, 180]) + r.uniform(-5, 5)), kinds[int(r.integers(0, 6))], int(r.integers(0, 9)), burnt, 2 if j in lit else 0, wheels=r.random() > 0.2); KEEP.append((x, y, z, 1.6)); n += 1
    return n


def build_basement():
    r = np.random.default_rng(51); y = SY[0]
    # the lake under the hole
    n = 44; a = np.linspace(0, 2 * math.pi, n + 1)[:-1]; k = 1 + 0.09 * np.sin(3 * a + 1) + 0.06 * np.sin(7 * a + 4); P_ = np.concatenate([[[-14.0, FLOOD_Y, -20.0]], np.stack([np.clip(-14 + 47 * k * np.cos(a), -77.9, 24), np.full(n, FLOOD_Y), np.clip(-20 + 23.5 * k * np.sin(a), -47.9, 4.4)], 1)])
    c0, rim_ = P_[0], P_[1:]; P_ = np.concatenate([[c0]] + [c0 + (rim_ - c0) * f for f in (0.3, 0.6, 0.85, 1.0)]); I_ = [(0, 1 + (q + 1) % n, 1 + q) for q in range(n)] + [t for j in range(3) for q in range(n) for a_, b_ in [(1 + j * n + q, 1 + j * n + (q + 1) % n)] for t in ((a_, b_, b_ + n), (a_, b_ + n, a_ + n))]
    m = mf.Mesh(P_, np.array(I_), np.tile([0, 1.0, 0], (len(P_), 1)), P_[:, [0, 2]]); f = m.face_normals()[:, 1] < 0; m.I[f] = m.I[f][:, ::-1]; col = np.tile(np.array([0.45, 1.0, 0.95]), (len(P_), 1))
    for (x, z, rr, k_, cc) in ((8, 1, 12, 5.5, "#ffe2a0"), (-46, -24, 11, 4.5, TEAL), (-8, -20, 12, 4.0, TEAL), (-30, -36, 9, 3.0, TEAL), (10, -34, 9, 2.6, TEAL)):
        col += np.exp(-((P_[:, 0] - x) ** 2 + (P_[:, 2] - z) ** 2) / rr ** 2)[:, None] * k_ * rgb(cc)
    m.C[:, :3] = np.float32(col * [1.6, 1.5, 1.2]); B("lake", m)
    for (x, z, rx, rz, c, q) in ((8, 1, 9, 3.4, "#ffe9b8", 0.34), (-34, -30, 8, 3, TEAL, 0.30), (-8, -40, 9, 2.4, TEAL, 0.26), (-46, -14, 7, 2.6, TEAL, 0.26), (-60, -8, 7, 2.0, AMBER, 0.24), (12, -32, 7, 2.4, TEAL, 0.22)):
        pool_light(x, FLOOD_Y + 0.03, z, rx, rz, c, q)
    for (x, z, yaw, kd, p, lit, pt) in ((-44, -33.5, 200, "sedan", 1, 2, 7), (3, -40.5, 80, "hatch", 0, 0, -5), (-4, -10.8, 320, "van", 3, 2, 6), (18, -28, 40, "hatch", 5, 0, 8), (-62, -41, 100, "pickup", 4, 0, -4), (-36, -9.5, 65, "hatch", 2, 0, 4)):
        car(x, y - 0.12, z, yaw, kd, p, False, lit, pt, float(r.uniform(-6, 6)), wheels=False); KEEP.append((x, y, z, 2.6))
    rubble(-18.0, y, -8.0, 26, 11.0, 61); rubble(4.0, y, -16.0, 14, 7.0, 62); rubble(-34.0, y, -24.0, 10, 5.0, 63)
    for (x, z, sx, sz, h, yaw) in ((-14, -13, 6.0, 4.2, 0.9, 24), (-9, -9.5, 5.0, 3.6, 1.6, 65), (-20.5, -10.5, 4.6, 3.4, 0.7, -12)):               # fallen slabs: an island and stepping stones
        B("conc", mf.box(sx, 0.5, sz).transform(at(x, y + h - 0.45, z, yaw, float(r.uniform(-9, 9)), float(r.uniform(-9, 9)))), RAW, "box")
    for x, z in ((36.0, -40.0), (48.0, -24.0), (-70.0, -14.0)):
        crate_stack(x, y, z, 20, 3, int(x) + 100)
    for (x, yaw) in ((-66, 10), (33, 40)):                                  # trolleys
        M = at(x, y, -44.0 if x < 0 else -36.0, yaw)
        for q in (-0.3, 0.3):
            bar(M, (q, 0.95, 0.5), (q, 0.95, -0.5), 0.025); bar(M, (q, 0.45, 0.4), (q, 0.45, -0.4), 0.025); bar(M, (q, 0.95, 0.5), (q, 0.45, 0.4), 0.025); bar(M, (q, 0.95, -0.5), (q, 0.12, -0.4), 0.025); bar(M, (q, 0.45, 0.4), (q, 0.12, 0.4), 0.025)
        for q in (0.5, 0.2, -0.1, -0.4):
            bar(M, (-0.3, 0.95, q), (0.3, 0.95, q), 0.02); bar(M, (-0.3, 0.45, q), (0.3, 0.45, q), 0.02)
    # pump room, north side
    y = NY[0]
    for z in (13.5, 14.6):
        B("iron", mf.tube([(-76, y + 0.9, z), (-30, y + 0.9, z), (-28, y + 1.6, z), (-28, y + 5.4, z)], 0.34, 8, caps=False), (0.34, 0.55, 0.52) if z == 13.5 else (0.62, 0.30, 0.22), "mesh")
    for x in (-66.0, -48.0):
        B("iron", mf.lathe([(0.0, 0.0), (1.5, 0.0), (1.5, 2.6), (0.9, 3.3), (0.0, 3.4)], 12).move(x, y, 20.0), (0.34, 0.55, 0.52), "mesh"); glow(octa((x + 1.3, y + 2.1, 18.9), 0.14), RED if x == -66 else ACID)
    cars_on("n", 0, [(-9, 2), (-4, 1), (3, 3), (9, 2), (14, 3)], r, lit=(1,)); fire_drum(-3.0, y, 40.0, 1); fire_drum(33.0, y, 18.0, 2)
    puddle(-12.0, y, 26.0, 5.0, 3.0, 3); puddle(20.0, y, 33.0, 4.0, 2.4, 4)
    for (x, z, n_) in ((-77.9, -40.0, 1.0), (53.9, -30.0, -1.0)):
        poster_wall((x, SY[0] + 2.6, z), (n_, 0, 0), ("rat", "eye", "vandal"), 2.4, int(z) + 60)
    for (x, z, c, sz) in ((-40, 47.9, "crown", 3.0), (-20, 47.9, "blob", 3.6), (16, 47.9, "face", 2.6), (34, 47.9, "vandal", 3.4)):
        decal((x, NY[0] + 1.6, z), (0, 0, -1), sz, c, off=0.03)


def build_street_floor():
    r = np.random.default_rng(52)
    cars_on("s", 1, [(-22, 0), (-16, 2), (-13, 0), (3, 0), (16, 2), (14, 0), (10, 1), (15, 1)], r, lit=(2,)); cars_on("n", 1, [(-20, 3), (-8, 3), (-3, 2), (6, 3), (12, 1), (16, 3)], r, lit=(3,))
    # the way in: two booths, arms up, tickets everywhere
    for x in (21.0, 33.0):
        M = at(x, 0, -45.4, 0); bx("conc", M, 1.7, 1.1, 2.6, 0, 0, 0, (1.1, 0.75, 0.25), "box"); bx("glass", M, 1.6, 1.2, 2.5, 0, 1.1, 0, (1, 1, 1), "box"); bx("conc", M, 2.1, 0.25, 3.0, 0, 2.3, 0, CREAM, "box"); q = 1.6 if x < 27 else -1.6
        for k in range(6):
            a = math.radians(62); d = np.array([math.copysign(math.cos(a), q), math.sin(a), 0]); p = np.array([x + q * 0.8, 1.0, -46.2]); B("paint", mf.beam(tuple(p + d * 0.75 * k), tuple(p + d * 0.75 * (k + 1)), 0.16), (0.95, 0.93, 0.88) if k % 2 else rgb(RED))
        glow(mf.box(1.5, 0.08, 0.08).move(x, 2.25, -46.95), HOT); lamp((x, 2.3, -47.6), SODIUM, 16, 11)
    glow(mf.box(16.0, 0.10, 0.10).move(27.0, 5.2, -48.12), AMBER)
    for k in range(3):                                                      # arrows over the entrance, no words
        for sg in (-1, 1):
            glow(rod((23.0 + 4.0 * k + sg * 1.0, 7.3, -48.35), (23.0 + 4.0 * k, 6.5, -48.35), 0.10), AMBER)
    decal((27.0, 0, -40.0), (0, 1, 0), 4.5, "arrows", up=(0, 0, 1), off=0.042); decal((27.0, 0, -54.0), (0, 1, 0), 5.5, "arrows", up=(0, 0, 1), off=0.042)
    # a skate spot built of whatever was there
    y = NY[1]
    for (x, z, yaw, w, h, d) in ((-28.0, 40.0, 90, 5.0, 1.7, 4.4), (-10.0, 40.0, 270, 5.0, 1.7, 4.4)):
        B("ply", mf.wedge(w, h, d).rotate(y=yaw).move(x, y, z), (0.95, 0.80, 0.62), "mesh"); decal((x + (0.4 if yaw == 90 else -0.4), y + h * 0.55, z), unit([-h if yaw == 90 else h, d, 0]), 2.6, "vandal" if x < -20 else "crown", up=(1 if yaw == 90 else -1, 0.3, 0), off=0.05)
    B("iron", rod((-24, y + 0.5, 38.0), (-14, y + 0.5, 38.0), 0.06), (0.9, 0.9, 0.95)); jersey(-19.0, y, 42.0, 0, 4.0, CREAM, MAGENTA)
    fire_drum(-19.0, y, 31.0, 3); sofa(-22.4, y, 28.6, 60, rgb("#7a2f3a")); sofa(-15.4, y, 28.4, 300, rgb("#3a5a4a")); tires(-12.4, y, 31.6, 4)
    poster_wall((-77.0, 0, 0), (1, 0, 0), (), 1)
    for (x, z) in ((6.0, -12.6), (42.0, -40.6), (-40.0, 12.8)):
        crate_stack(x, 0.0 if z < 0 else 3.0, z, 12, 3, int(x) + 60)
    for x in (-6.0, 0.0, 6.0):
        jersey(x - 60.0, 0.0, -45.0, 0, 3.6, CREAM, "#e8442e")


def stall(x, y, z, yaw, tint, seed):
    """A market stall: awning on four poles, a counter, things to sell, bulbs."""
    r = np.random.default_rng(seed); M = at(x, y, z, yaw)
    for (a, b, h) in ((-1.7, 1.2, 2.5), (1.7, 1.2, 2.5), (-1.7, -1.1, 3.0), (1.7, -1.1, 3.0)):
        bar(M, (a, 0, b), (a, h, b), 0.045, (0.5, 0.5, 0.52))
    n = 6
    for k in range(n):                                                      # striped awning
        x0, x1 = -1.95 + 3.9 * k / n, -1.95 + 3.9 * (k + 1) / n; c = np.array(tint) if k % 2 else np.array([0.95, 0.90, 0.80]); m = mf.concat([mf.quad((x0, 2.45, 1.5), (x1, 2.45, 1.5), (x1, 3.05, -1.3), (x0, 3.05, -1.3)), mf.quad((x0, 2.10, 1.55), (x1, 2.10, 1.55), (x1, 2.45, 1.5), (x0, 2.45, 1.5))]); B("cloth", m.transform(M), c)
    bx("ply", M, 3.4, 0.9, 0.8, 0, 0, 0.7, (0.75, 0.62, 0.48), "box")
    for k in range(5):
        q = r.uniform(0.25, 0.45); bx(["ply", "paint", "cloth"][k % 3], M, q, q * r.uniform(0.6, 1.3), q, -1.4 + 0.7 * k, 0.9, 0.7, rgb(PAINTS[int(r.integers(0, 9))]), yaw=float(r.uniform(-20, 20)))
    for k in range(4):
        glow(octa(on(M, (-1.5 + k, 2.32, 1.35)), 0.10), [AMBER, "#ff6a5a", AMBER, "#ffd98a"][k])
    lamp(on(M, (0, 2.0, 0.9)), "#ffb868", 14, 10); KEEP.append((x, y, z, 2.4))


def build_market():
    y = SY[2]
    for (x, z, yaw, c) in ((-34.0, -40.5, 0, "#c23a34"), (-28.5, -40.5, 0, "#2f8f86"), (-16.0, -40.5, 0, "#c98a1f"), (10.0, -40.5, 0, "#7a3f8f"), (16.0, -40.5, 0, "#c23a34"), (-34.0, -31.6, 180, "#c98a1f"), (-22.0, -31.6, 180, "#a8322a"), (12.0, -31.0, 180, "#2f6f86")):
        if free(x, y, z, 1.6, 3.4):
            stall(x, y, z, yaw, rgb(c), int(x) + 80)
    for (x0, x1, z) in ((-54, -30, -36), (-30, -6, -36), (0, 24, -36), (24, 48, -36)):
        string_lights((x0, y + 5.2, z), (x1, y + 5.2, z), 0.9, AMBER, 1.6, 0.11, [AMBER, "#ff5a4a", "#ffe6a8", TEAL])
    fire_drum(-44.0, y, -30.0, 5); fire_drum(33.0, y, -24.4, 6); car(-64.0, y, -37.5, 180, "van", 3, lit=1); KEEP.append((-64, y, -37.5, 2)); car(45.0, y, -45.4, 90, "van", 5); cars_on("s", 2, [(10, 1), (13, 1), (12, 2), (-20, 1)], np.random.default_rng(71), lit=(1,)); stall(39.0, y, -40.6, 0, rgb("#2f8f86"), 401)
    for k, (x, z) in enumerate(((-50.5, -43.0), (-46.0, -44.4), (28.0, -43.6))):
        crate_stack(x, y, z, 15 * k, 3 + k % 2, 90 + k)
    sofa(-40.0, y, -26.4, 200, rgb("#8c2f5d")); spool(-42.6, y, -26.2)
    y = NY[2]                                                              # where they cook and sleep
    for (x, z, yaw, c) in ((-34.0, 42.0, 0, "#c98a1f"), (-14.0, 42.0, 10, "#2f8f86"), (0.0, 41.0, -8, "#a8322a"), (14.0, 34.0, 80, "#4a4f9c")):           # tents out of tarpaulin
        M = at(x, y, z, yaw); q = [(-1.9, 0, 1.6), (1.9, 0, 1.6), (1.9, 2.1, 0), (-1.9, 2.1, 0), (-1.9, 0, -1.6), (1.9, 0, -1.6)]; B("cloth", mf.concat([mf.quad(q[0], q[1], q[2], q[3]), mf.quad(q[5], q[4], q[3], q[2])]).transform(M), rgb(c), "mesh"); bar(M, (-2.1, 2.12, 0), (2.1, 2.12, 0), 0.05, RUSTY); glow(octa(on(M, (0, 1.2, 0)), 0.16), HOT); lamp(on(M, (0, 1.0, 1.9)), "#ffb868", 8, 8); KEEP.append((x, y, z, 2.4))
    fire_drum(-24.0, y, 38.0, 7, 24, 1.2); fire_drum(22.0, y, 14.0, 8)
    for (x0, x1, z) in ((-48, -24, 30), (-24, 0, 30), (24, 48, 18)):
        string_lights((x0, y + 5.1, z), (x1, y + 5.1, z), 0.8, AMBER, 1.6, 0.11)
    cars_on("n", 2, [(-22, 1), (-17, 3), (5, 3), (9, 1), (14, 3), (12, 2)], np.random.default_rng(53)); sofa(-28.0, y, 35.0, 130, rgb("#3a5a4a"))


def build_slalom_floor():
    r = np.random.default_rng(54); cars_on("s", 3, [(-24, 1), (-19, 2), (-15, 2), (7, 0), (9, 0), (12, 2), (-6, 0)], r, lit=()); cars_on("n", 3, [(-21, 3), (-17, 2), (-20, 2), (-6, 3), (5, 3), (8, 1), (15, 2)], r, lit=(1, 5))
    y = SY[3]
    for k, x in enumerate((-40.0, -16.0, 8.0, 32.0)):                       # tires stacked where the racers cut in
        for q in (-1, 1):
            if line_gap((x + q * 0.9, y + 0.6, -42.4)) > 3.4 and standing(x + q, -42.4, y, 0.5):
                tires(x + q * 0.9, y, -42.4, 4)
    y = NY[3]
    for (x, z, yaw) in ((-66.0, 18.0, 90), (-66.0, 26.0, 90)):
        jersey(x, y, z, yaw, 4.0, CREAM, CYAN)
    fire_drum(27.0, y, 27.0, 9); spool(24.6, y, 25.0); sofa(29.8, y, 24.6, 210, rgb("#2f6f86")); crate_stack(-30.0, y, 40.0, 8, 4, 93); crate_stack(36.0, y, 43.0, 30, 3, 94)


def build_stage_floor():
    """A gig nobody was told about: a plank stage against the west wall, amps to the ceiling, lamps in two colors."""
    y = NY[4]; X0 = -76.4; r = np.random.default_rng(55)
    B("ply", mf.box(9.0, 1.0, 20.0).move(X0 + 4.6, y, 21.0), (0.80, 0.66, 0.52), "box"); mural(3, (X0 - 0.2, y + 3.05, 21.0), (1, 0, 0), 10.0, 4.6, 4, 1.15)
    for z, n in ((12.6, 3), (14.3, 3), (27.7, 3), (29.4, 3)):
        amp(X0 + 1.1, y + 1.0, z, 90, 1.6, 1.4, cones=1); amp(X0 + 1.1, y + 2.4, z, 90, 1.6, 1.4, (0.26, 0.14, 0.20), cones=1)
        if z in (12.6, 29.4):
            amp(X0 + 1.1, y + 3.8, z, 90, 1.6, 0.6, cones=1)
    for z in (15.4, 26.6):
        amp(X0 + 8.4, y + 1.0, z, 90, 0.9, 0.45, cones=1)                   # wedges
    M = at(X0 + 3.0, y + 1.0, 21.0, 90)                                     # drums: a kick with an eye on it, two toms, three cymbals
    B("cloth", turn([(0.55, -0.3), (0.55, 0.3), (0.0, 0.3)], 12).rotate(x=90).move(0, 0.56, 0.3).transform(M), rgb("#c23a34")); decal(on(M, (0, 0.56, 0.62)), (1, 0, 0), 0.92, "eye", off=0.01)
    for (a, b, h, q) in ((-0.4, 0.2, 1.15, 0.24), (0.4, 0.2, 1.15, 0.24), (0.95, -0.2, 0.7, 0.34)):
        B("cloth", turn([(q, -0.2), (q, 0.12), (0.0, 0.12)], 9).move(a, h, b).transform(M), rgb("#c23a34"))
    for (a, b, h) in ((-1.1, 0.1, 1.45), (1.15, 0.2, 1.6), (-0.9, -0.5, 1.1)):
        B("paint", mf.lathe([(0.0, 0.05), (0.36, 0.0)], 9).move(a, h, b).transform(M), GOLD); bar(M, (a, 0, b), (a, h, b), 0.02)
    for z in (17.6, 21.0, 24.4):
        M = at(X0 + 7.6, y + 1.0, z, 90); bar(M, (0, 0, 0), (0, 1.5, 0), 0.025, STEEL); bar(M, (0, 1.45, 0), (0, 1.6, -0.5), 0.02, STEEL); B("iron", octa(on(M, (0, 1.62, -0.55)), 0.07), (0.8, 0.8, 0.85))
    for z, c, to in ((13.5, MAGENTA, 18.0), (17.0, ACID, 22.5), (25.0, CYAN, 19.0), (28.5, MAGENTA, 24.0)):
        p = np.array([X0 + 10.5, y + 5.15, z]); q = np.array([X0 + 3.5, y + 1.0, to]); glow(octa(p, 0.2), c); light_beam(p, q, 0.15, 1.3, c, 0.34, 0.03, 2); lamp(p - [0, 0.2, 0], c, 30, 15, q, 40)
    B("iron", rod((X0 + 10.5, y + 5.3, 10.0), (X0 + 10.5, y + 5.3, 32.0), 0.12), BLACK); neon([(X0 + 9.15, y + 0.95, 11.2), (X0 + 9.15, y + 0.95, 30.8)], MAGENTA, 0.07)
    lamp((X0 + 11.0, y + 1.4, 16.0), MAGENTA, 16, 13); lamp((X0 + 11.0, y + 1.4, 26.0), MAGENTA, 16, 13); KEEP.append((X0 + 4.6, y, 16.0, 6.5)); KEEP.append((X0 + 4.6, y, 26.0, 6.5))
    for z in (14.0, 17.5, 21.0, 24.5, 28.0):                                # rail
        bar(np.eye(4), (X0 + 11.6, y, z - 1.6), (X0 + 11.6, y + 1.05, z - 1.6), 0.035); bar(np.eye(4), (X0 + 11.6, y + 1.05, z - 1.6), (X0 + 11.6, y + 1.05, z + 1.6), 0.04)
    for (x, z, c) in ((-58.0, 13.0, 0), (-52.0, 41.0, 1)):
        amp(x, y, z, 200, 1.8, 2.4)
    for (x0, x1, z) in ((-60, -36, 18), (-36, -12, 30), (24, 48, 30), (-60, -36, 36)):
        string_lights((x0, y + 5.1, z), (x1, y + 5.1, z), 0.7, MAGENTA, 1.7, 0.11, [MAGENTA, ACID, CYAN])
    cars_on("n", 4, [(-9, 3), (-4, 3), (6, 3), (10, 1), (14, 3)], r, lit=(3,)); crate_stack(-46.0, y, 32.0, 10, 3, 95); sofa(-40.0, y, 26.0, 270, rgb("#8c2f5d")); spool(-43.0, y, 23.4); fire_drum(33.0, y, 21.0, 10)
    y = SY[4]                                                              # the south side: a painter's gallery
    cars_on("s", 4, [(-20, 2), (-8, 0), (10, 2), (14, 1)], r)
    for (x, z, yaw, c, n) in ((-54.0, -36.0, 0, "vandal", "face"), (-30.0, -24.0, 0, "blob", "crown"), (12.0, -36.0, 0, "vandal", "cassette"), (36.0, -24.0, 0, "eye", "blob"), (-66.0, -15.0, 90, "crown", "vandal")):
        if free(x, y, z, 1.8, 3.2):
            M = at(x, y, z, yaw); bx("ply", M, 4.2, 3.0, 0.16, 0, 0.35, 0, (0.95, 0.90, 0.82), "box"); f = np.array([math.sin(math.radians(yaw)), 0, math.cos(math.radians(yaw))]); decal(np.array([x, y + 1.85, z]) + f * 0.1, f, 2.7, c, off=0.02); decal(np.array([x, y + 1.85, z]) - f * 0.1, -f, 2.7, n, off=0.02); KEEP.append((x, y, z, 2.4))
            for q in (-1.7, 1.7):
                bar(M, (q, 0, 0.9), (q, 2.2, 0.1), 0.05, BLACK); bar(M, (q, 0, -0.9), (q, 2.2, -0.1), 0.05, BLACK)
    for (x0, x1, z) in ((-60, -36, -36), (12, 36, -36)):
        string_lights((x0, y + 5.1, z), (x1, y + 5.1, z), 0.7, ACID, 1.7, 0.11, [ACID, MAGENTA])
    crate_stack(-18.0, y, -43.0, 0, 3, 96); sofa(0.0, y, -42.6, 0, rgb("#c98a1f"))


def build_burnt_floor():
    """The pile-up that never went out."""
    y = SY[5]; r = np.random.default_rng(56)
    for (x, z, yaw, kd, dy, p, q) in ((-42, -36, 30, "sedan", 0, 0, 0), (-39, -33.5, 100, "hatch", 0, 0, 0), (-41, -34.5, 60, "hatch", 1.25, 12, 9), (-36, -38, 160, "van", 0, 0, 0), (-30, -35, 75, "sedan", 0, 0, 3), (-27.5, -39, 10, "hatch", 0, 0, 0), (-29, -37, 40, "pickup", 1.2, -11, -7), (-18, -42, 95, "sedan", 0, 0, 0), (19, -40, 20, "hatch", 0, 0, 0), (23, -37.4, 80, "sedan", 0, 0, 0), (33, -30, 10, "van", 0, 0, 0)):
        if standing(x, z, y, 1.5) and line_gap((x, y + 1, z)) > 3.5:
            car(x, y + dy, z, yaw, kd, int(r.integers(0, 5)), True, 0, p, q, wheels=r.random() > 0.5); KEEP.append((x, y, z, 2.3))
    for (x, z, w, h) in ((-38.5, -36.2, 0.9, 2.6), (-31.5, -37.6, 0.8, 2.2), (-28.4, -34.2, 0.5, 1.6), (21, -38.8, 0.7, 2.0), (-18.5, -41.0, 0.4, 1.3)):
        flames(x, y + 0.5, z, w, h, int(x) + 100); lamp((x, y + 2.4, z), "#ff7a2a", 46 if h > 2 else 22, 20); pool_light(x, y + 0.03, z, 5.5, 4.5, "#ff6a1e", 0.30)
        for _ in range(7):
            glow(octa((x + r.uniform(-1.6, 1.6), y + r.uniform(1.6, 4.9), z + r.uniform(-1.6, 1.6)), 0.05), "#ffb04a")
    rubble(-34.0, y, -30.0, 14, 7.0, 64, (("conc", SOOTY), ("ply", (0.2, 0.17, 0.16)), ("conc", DARK)))
    y = NY[5]
    cars_on("n", 5, [(-19, 1), (-16, 3), (-3, 3), (7, 3), (12, 2)], r, True); flames(-9.0, y + 0.4, 44.0, 0.6, 1.8, 31); lamp((-9.0, y + 2.2, 43.0), "#ff7a2a", 34, 18); flames(37.0, y + 0.4, 33.0, 0.5, 1.5, 32); lamp((37.0, y + 2.0, 32.0), "#ff7a2a", 26, 16)
    for (x, z) in ((-46.0, 40.0), (18.0, 24.0)):
        crate_stack(x, y, z, 25, 3, 97, (0.4, 0.33, 0.28))
    for (x, yy, z, n_, c, sz) in ((-66, 27, -47.0, 1, "vandal", 3.0),):
        pass


def build_roof():
    y = SY[6]; r = np.random.default_rng(57)
    cars_on("s", 6, [(-19, 0), (8, 0), (13, 1)], r, lit=(1,)); cars_on("n", 6, [(9, 3), (13, 2), (-23, 3)], r)
    fire_drum(-54.0, y, -30.0, 11, 30, 1.25)
    for (x, z, yaw, c) in ((-57.6, -31.6, 65, "#8c2f5d"), (-54.0, -34.0, 0, "#3a5a4a"), (-50.6, -31.0, 290, "#c98a1f")):
        sofa(x, y, z, yaw, rgb(c)); KEEP.append((x, y, z, 1.5))
    spool(-56.0, y, -27.4); crate_stack(-49.8, y, -34.6, 20, 2, 98)
    poles = [(-66.0, -42.0), (-66.0, -20.0), (-42.0, -20.0), (-42.0, -42.0)]
    for (x, z) in poles:
        B("iron", rod((x, y, z), (x, y + 5.6, z), 0.08), RUSTY)
    for k in range(4):
        a, b = poles[k], poles[(k + 1) % 4]; string_lights((a[0], y + 5.5, a[1]), (b[0], y + 5.5, b[1]), 1.0, AMBER, 1.7, 0.12)
    for (x, z, w, d, h) in ((-24.0, -38.0, 5.0, 3.0, 2.2), (28.0, -42.0, 4.0, 3.4, 2.4), (48.0, -30.0, 3.0, 4.6, 2.0)):              # air handlers: cover on an open roof
        if free(x, y, z, 2.4, 4):
            bx("iron", at(x, y, z), w, h, d, 0, 0.25, 0, (0.60, 0.64, 0.66), "box"); KEEP.append((x, y, z, 3.0))
            for q in (-0.25, 0.25):
                B("iron", mf.lathe([(0.0, 0.0), (0.2, 0.06), (0.85, 0.02), (0.95, 0.16), (1.05, 0.16), (1.05, 0.0)], 10).move(x + q * w * 0.95, y + 0.25 + h, z), (0.35, 0.36, 0.40))
    M = at(-12.0, y, -40.0, 0)                                              # the water tank, with an eye painted on it
    for (a, b) in ((-1.9, -1.9), (1.9, -1.9), (1.9, 1.9), (-1.9, 1.9)):
        bar(M, (a, 0, b), (a, 5.0, b), 0.13, RUSTY); bar(M, (a, 0.4, b), (-b, 4.8, a), 0.05, RUSTY)
    B("ply", turn([(0.0, 5.0), (2.7, 5.0), (2.7, 9.4), (2.95, 9.4), (0.0, 11.4)], 14).transform(M), (0.92, 0.72, 0.56), "mesh"); decal((-12.0, y + 7.2, -42.72), (0, 0, -1), 3.2, "vandal", off=0.05); KEEP.append((-12, y, -40, 3.4))
    y = NY[6]
    for (x, z, w, d, h) in ((16.0, 43.0, 6.0, 3.0, 2.4), (-14.0, 41.0, 4.0, 3.6, 2.2), (43.0, 12.0, 3.4, 4.0, 2.0)):
        if free(x, y, z, 2.4, 4):
            bx("iron", at(x, y, z), w, h, d, 0, 0.25, 0, (0.60, 0.64, 0.66), "box"); KEEP.append((x, y, z, 3.0))
    # mast with dishes
    x, z = 32.0, 41.0
    for (a, b) in ((-0.7, -0.4), (0.7, -0.4), (0, 0.8)):
        B("iron", rod((x + a, y, z + b), (x + a * 0.3, y + 15.0, z + b * 0.3), 0.07), (0.8, 0.3, 0.24))
    for k in range(6):
        q = 1 - 0.7 * k / 6; B("iron", rod((x - 0.7 * q, y + 2.5 * k, z - 0.4 * q), (x + 0.6 * q, y + 2.5 * k + 2.2, z - 0.4 * q), 0.04), (0.85, 0.85, 0.85)); B("iron", rod((x + 0.7 * q, y + 2.5 * k, z - 0.4 * q), (x, y + 2.5 * k + 2.2, z + 0.7 * q), 0.04), (0.85, 0.85, 0.85))
    glow(mf.icosphere(0.26, 0).move(x, y + 15.3, z), RED); halo((x, y + 15.3, z), 2.4, RED, 0.5)
    for (h, yaw) in ((9.0, 200), (11.4, 120), (12.6, 300)):
        B("iron", mf.lathe([(0.0, 0.0), (0.6, 0.12), (0.95, 0.36)], 10).rotate(x=90).move(0, 0, 0.5).transform(at(x, y + h, z, yaw)), (0.80, 0.82, 0.86))
    for k, (px, py, pz, rx, rz) in enumerate(((-30.0, 30.0, -14.0, 5.0, 3.0), (37.0, 30.0, -33.5, 4.4, 2.3), (-60.0, 33.0, 14.0, 4.0, 3.0), (-28.0, 33.0, 38.0, 5.0, 2.6), (40.0, 33.0, 28.0, 4.4, 3.0), (-66.0, 30.0, -21.5, 3.4, 2.4))):
        puddle(px, py, pz, rx, rz, 20 + k)
        for q in range(2):
            decal((px + r.uniform(-0.5, 0.5) * rx, py + 0.02, pz + r.uniform(-0.5, 0.5) * rz), (0, 1, 0), 1.7, "rings", up=(0, 0, 1), spin=float(r.uniform(0, 360)), off=0.02)
    scoop(-30.0, NY[6], 20.0, (-40.0, 48.0, 27.0), "#ffd9a0", 60, 26)

# =============================================================================================== art: tower, alley, street, city
def build_tower_art():
    r = np.random.default_rng(58)
    mural(0, (TX0 - 0.35, 18.4, -9.0), (-1, 0, 0), 23.0, 23.0, 6, 1.2)       # the painter's own face, four floors high, looking at the car park
    for (z, y) in ((-20.6, 7.2), (2.6, 7.2)):
        for q in (0, 1):
            bar(np.eye(4), (TX0 - 0.3, y - 0.2 + 23 * q, z), (TX0 + 0.3, y + 0.4 + 23 * q, z), 0.05, BLACK)
    for z in (-19.0, -9.0, 1.0):
        p = np.array([TX0 - 4.6, 0.3, z]); bx("iron", at(*p), 0.9, 0.4, 0.6, 0, 0, 0, BLACK); glow(mf.quad((p[0] - 0.4, 0.75, z - 0.25), (p[0] - 0.4, 0.75, z + 0.25), (p[0] + 0.4, 0.75, z + 0.25), (p[0] + 0.4, 0.75, z - 0.25)), "#e8f2ff"); lamp(p + [0, 0.7, 0], "#dfe9ff", 150, 34, (TX0, 19.0, z), 46)
    for (x0, x1, z, y, h, c) in ((90.5, 101.5, 6.35, 36.0, 5.6, "#3f6f8f"), (102.5, 113.5, 6.35, 24.0, 5.8, "#b8592a"), (91, 101, -24.35, 42.0, 5.4, "#c9a227"), (103, 113, -24.35, 18.0, 5.6, "#3f6f8f"), (102.5, 113.0, -24.35, 36.0, 5.0, "#7a3a3a")):
        cloth((x0, y, z), (x1, y, z), h, rgb(c), 2.5, 0.35, int(x0 + y), 7, 3, 0.4)
    for (z0, z1, y, h, c) in ((-23, -13, 30.0, 5.6, "#b8592a"), (-4, 5, 48.0, 5.0, "#3f6f8f")):
        cloth((TX1 + 0.35, y, z0), (TX1 + 0.35, y, z1), h, rgb(c), 2.5, 0.35, int(y), 7, 3, 0.4)
    for y, k in zip(TY, range(9)):
        for (x, z) in ((93.0, -21.0), (111.0, 3.0), (93.0, 3.0), (111.0, -21.0)):
            if r.random() < 0.5 and (tower_field(y) is None or float(tower_field(y)(np.array(x), np.array(z))) > 1):
                if r.random() < 0.55:
                    crate_stack(x + r.uniform(-0.8, 0.8), y, z, r.uniform(0, 90), int(r.integers(1, 4)), 200 + k)
                else:
                    spool(x, y, z, 0.8)
        if k % 2 == 1 and y < 54:                                           # work light on every second floor
            x, z = (102.0, 3.6) if k % 4 == 1 else (102.0, -21.6); p = np.array([x, y + 5.0, z]); bx("iron", at(*p), 1.1, 0.14, 0.3, 0, 0.05, 0, BLACK); glow(mf.box(0.9, 0.08, 0.2).move(*p), "#ffe9c0"); lamp(p - [0, 0.3, 0], "#ffd9a0", 44, 20); halo(p, 1.4, "#ffd9a0", 0.4); pool_light(x, y + 0.03, z, 3.6, 2.2, "#ffc070", 0.22)
        for (x, z) in ((93.6, -9.0), (110.6, -9.0)):                        # props under the fresh slabs
            if y >= 30 and r.random() < 0.8 and tower_field(y) is None:
                for q in (-1.4, 1.4):
                    B("iron", rod((x, y, z + q), (x, y + 5.6, z + q), 0.06), (0.75, 0.30, 0.22))
    for x in (92.0, 97.0, 102.0, 107.0, 112.0):                             # scaffold on the south face, five floors
        for z in (-25.4, -26.8):
            B("iron", rod((x, 0, z), (x, 32.0, z), 0.05), STEEL)
    for k in range(5):
        bx("ply", at(102.0, 6.0 * k + 5.9, -26.1), 20.6, 0.1, 1.5, 0, 0, 0, (0.72, 0.60, 0.46), "box"); B("iron", rod((92, 6.0 * k + 7.0, -26.8), (112, 6.0 * k + 7.0, -26.8), 0.04), STEEL)
        for j in range(4):
            if (j + k) % 2:
                B("iron", rod((92 + 5 * j, 6.0 * k, -26.8), (97 + 5 * j, 6.0 * k + 6, -26.8), 0.04), STEEL)
    scoop(112.0, 54.0, -9.0, (60.0, 30.0, 0.0), "#dfe9ff", 60, 26); glow(mf.icosphere(0.4, 0).move(MAST[0], 87.6, MAST[1]), RED); halo((MAST[0], 87.6, MAST[1]), 4.0, RED, 0.6)
    o, tip = jib(96.0), jib(-13.0)                                          # the jib is strung with work bulbs: from below it reads as a line of stars
    for k in range(1, 17):
        p = o + (tip - o) * k / 17.0; glow(octa(p + [0, -0.35, 0], 0.20), "#ffe2b0" if k % 4 else RED)
    glow(mf.icosphere(0.34, 0).move(*(tip + [0, 1.9, 0])), RED); halo(tip + [0, 1.9, 0], 3.0, RED, 0.6)
    M = at(100.6, 0, 11.0, 0); lamp((101.0, 4.0, 15.0), SODIUM, 30, 16)


def fire_escape(x, z, floors, y0=4.6, dy=4.0, w=6.4):
    """Iron galleries and ladders on the tenement front; every gallery can be stood on."""
    for k in range(floors):
        y = y0 + dy * k; B("grate", mf.box(w, 0.08, 1.7).move(x, y, z - 0.88), (0.75, 0.72, 0.72), "box")
        for yy in (0.55, 1.05):
            B("iron", rod((x - w / 2, y + yy, z - 1.68), (x + w / 2, y + yy, z - 1.68), 0.035), (0.34, 0.33, 0.36))
        for q in (-1, 1):
            B("iron", rod((x + q * w / 2, y, z - 1.68), (x + q * w / 2, y + 1.1, z - 1.68), 0.05), (0.34, 0.33, 0.36)); B("iron", rod((x + q * w / 2, y + 1.05, z - 1.68), (x + q * w / 2, y + 1.05, z), 0.035), (0.34, 0.33, 0.36)); B("iron", rod((x + q * w * 0.4, y - 0.1, z - 1.5), (x + q * w * 0.4, y - 1.3, z), 0.05), (0.34, 0.33, 0.36))
        if k < floors - 1:                                                  # the slanting ladder
            a, b = (x - 2.2, x + 1.4) if k % 2 else (x + 2.2, x - 1.4)
            for q in (0.0, 0.62):
                B("iron", rod((a, y + 0.05, z - 0.35 - q), (b, y + dy, z - 0.35 - q), 0.05), (0.34, 0.33, 0.36))
            for j in range(1, 7):
                t = j / 7.0; B("iron", rod((a + (b - a) * t, y + dy * t, z - 0.33), (a + (b - a) * t, y + dy * t, z - 0.99), 0.035), (0.5, 0.48, 0.48))


def build_alley():
    r = np.random.default_rng(59); z = ALLEY_N
    for (x, f) in ((-58.0, 4), (-20.0, 6), (16.0, 5), (44.0, 6)):
        fire_escape(x, z, f)
    for (x, y0, seed) in ((-66, 18.4, 1), (-50, 22.5, 2), (-34, 16.2, 3), (-27, 24.0, 4), (-8, 17.6, 5), (4, 26.5, 6), (22, 16.6, 7), (30, 22.0, 8), (49, 18.0, 9)):   # washing across the canyon
        ya, yb = y0, y0 + r.uniform(-0.8, 0.8); x1 = x + r.uniform(-2.5, 2.5); a, b = np.array([x, ya, NZ1 + 0.1]), np.array([x1, yb, z]); cable(a, b, 0.35, 0.02, 5); d = b - a; t = 0.10
        while t < 0.86:
            kd = ["shirt", "jeans", "towel", "shirt"][int(r.integers(0, 4))]; p = a + d * t - [0, 0.35 * 4 * t * (1 - t), 0]; garment(kd, p, d, rgb(["#d8d2c2", "#a8322a", "#2f6f86", "#c9a227", "#ff7ab0", "#8fb0c8", "#5a4a86", "#e8e2d4"][int(r.integers(0, 8))]) * 1.05); t += r.uniform(0.15, 0.22)
    # the pink line: paper lanterns down the middle of the alley
    for x0 in range(-78, 54, 24):
        a, b = (x0, 14.4, NZ1 + 0.2), (x0 + 24, 14.4, z - 0.1) if (x0 // 24) % 2 else (x0 + 24, 14.4, NZ1 + 0.2); a = (x0, 14.4, z - 0.1) if not (x0 // 24) % 2 else a; cable(a, b, 0.9, 0.025, 8)
        for k in range(1, 6):
            t = k / 6.0; p = np.array(a) * (1 - t) + np.array(b) * t - [0, 0.9 * 4 * t * (1 - t) + 0.40, 0]; glow(mf.icosphere(0.36, 0).move(*p), [PINK, "#ff9ac6", "#ff6aa0"][k % 3])
        p = (np.array(a) + np.array(b)) / 2 - [0, 1.6, 0]; lamp(p, PINK, 62, 22); pool_light(p[0], 0.035, p[2], 6.0, 3.4, PINK, 0.24); halo(p + [0, 0.3, 0], 2.6, PINK, 0.22)
    for (x, c) in ((-70.0, AMBER), (-44.0, HOT), (-4.0, AMBER), (32.0, HOT)):                                             # back doors
        bx("iron", at(x, 0, z - 0.1), 1.3, 2.3, 0.16, 0, 0, 0, (0.28, 0.42, 0.38)); glow(mf.box(0.8, 0.12, 0.16).move(x, 2.65, z - 0.18), c); lamp((x, 2.6, z - 0.9), c, 15, 11); bx("conc", at(x, 0, z - 0.6), 1.9, 0.18, 1.0, 0, 0, 0, CREAM, "box")
    for (x, z_, yaw, c) in ((-50.0, 58.6, 0, "#2f5f4a"), (-10.0, 58.4, 3, "#5a3a30"), (24.0, 49.6, 180, "#2f5f4a")):       # dumpsters
        M = at(x, 0, z_, yaw); bx("iron", M, 2.4, 1.25, 1.3, 0, 0.12, 0, rgb(c), "box"); m = mf.box(2.5, 0.08, 1.4).rotate(x=-14).move(0, 1.42, 0.05); B("iron", m.transform(M), (0.18, 0.18, 0.20))
    for (x, z_, n) in ((-36.0, 58.6, 3), (6.0, 49.4, 2), (38.0, 58.4, 4)):
        crate_stack(x, 0, z_, 10, n, int(x) + 300)
    for k, (x, y, c, sz) in enumerate(((-39.0, 2.6, "vandal", 3.6), (-31.0, 2.2, "blob", 3.2), (-2.0, 2.4, "crown", 3.0), (27.0, 2.6, "vandal", 3.4), (50.0, 2.4, "face", 2.8), (-64.0, 2.5, "blob", 3.4))):
        decal((x, y, z), (0, 0, -1), sz, c, off=0.06)
    poster_wall((8.0, 2.2, z), (0, 0, -1), ("fist", "cassette", "sun", "bolt"), 2.3, 71); poster_wall((-14.5, 2.2, z), (0, 0, -1), ("eye", "rat", "speaker"), 2.3, 72)
    mural(1, (71.0, 9.0, z - 0.12), (0, 0, -1), 15.0, 15.0, 4, 1.1); lamp((71.0, 13.0, z - 7.0), "#ffe0b0", 95, 26, (71.0, 8.0, z), 60)                   # the hand at the corner of the alley
    for q in (-5.0, 0.0, 5.0):
        bar(np.eye(4), (71 + q, 17.4, z), (71 + q, 17.9, z - 1.5), 0.04, BLACK); glow(mf.box(0.7, 0.10, 0.25).move(71 + q, 17.8, z - 1.5), "#ffe0b0")
    neon([(71 - 7.8, 1.3, z - 0.2), (71 - 7.8, 16.8, z - 0.2), (71 + 7.8, 16.8, z - 0.2), (71 + 7.8, 1.3, z - 0.2)], PINK, 0.08)


def build_street():
    r = np.random.default_rng(60)
    for (x, z, yaw, lit) in ((-108, -52.5, 180, 1), (-70, -57, 180, 1), (-34, -56, 180, 1), (4, -56, 180, 0), (38, -56, 180, 1), (76, -55, 180, 1), (112, -44, 90, 1), (116.6, -28, 90, 1), (116.6, 16, 90, 0), (108, 47, 180, 1), (-118.4, -48, 270, 1), (-117.6, -7.5, 270, 1), (-103, 43, 270, 1), (70, -30, 180, 1), (80, 46.5, 180, 1), (-60, -92, 0, 1), (60, -91, 0, 1), (100, -88, 0, 1)):
        if line_gap((x, 8.0, z)) > 4.6:
            street_lamp(float(x), float(z), yaw, bool(lit))
        else:
            print("   street lamp skipped at", x, z)
    for (x, z, yaw, kd, p, lit) in ((-88, -76, 82, "sedan", 1, 0), (-64, -89, 95, "hatch", 2, 0), (52, -88, 88, "van", 3, 0), (72, -72, 20, "sedan", 0, 2), (112, -80, 60, "hatch", 5, 0), (118, -30, 5, "pickup", 4, 0), (76, 4, 100, "sedan", 6, 0), (-122, -20, 4, "van", 7, 0), (-88, 52, 90, "hatch", 8, 0), (100, 52, 80, "sedan", 2, 1), (-46, -54.0, 92, "sedan", 5, 1), (2, -53.5, 88, "pickup", 6, 0)):
        if line_gap((x, 1.0, z)) > 3.6:
            car(float(x), 0.0, float(z), yaw, kd, p, False, lit, wheels=r.random() > 0.15); KEEP.append((x, 0, z, 2.6))
    for k in range(9):                                                      # lane dashes and a crossing
        for x0 in (-108.0,):
            B("paint", mf.quad((x0 + 24 * k, 0.022, -66.6), (x0 + 24 * k, 0.022, -66.3), (x0 + 24 * k + 9, 0.022, -66.3), (x0 + 24 * k + 9, 0.022, -66.6)), (0.62, 0.62, 0.58))
    for k in range(8):
        B("paint", mf.quad((-66 + 1.5 * k, 0.022, -70), (-66 + 1.5 * k, 0.022, -62), (-65.2 + 1.5 * k, 0.022, -62), (-65.2 + 1.5 * k, 0.022, -70)), (0.62, 0.62, 0.58))
    for k, (x, z, rx, rz) in enumerate(((-52, -76, 5, 3), (-8, -57, 6, 2.6), (54, -70, 5, 3.4), (100, -58, 4.4, 3), (84, 14, 4, 3), (-120, 2, 3.4, 5), (-98, -58, 4, 2.6), (62, 52, 5, 2.4), (-34, 52, 6, 1.8), (14, 55, 5, 1.8), (-18, -86, 4, 2.4))):
        puddle(x, 0.0, z, rx, rz, 40 + k); decal((x + 0.4 * rx, 0.02, z), (0, 1, 0), 1.8, "rings", up=(0, 0, 1), off=0.02)
    for (x, z, yaw) in ((-20, -92, 88), (24, -93, 92), (-100, -92, 84)):
        container(x, 0.0, z, yaw, rgb(["#7d3a2a", "#2f5f6f", "#6a6a3a"][int(abs(x)) % 3]))
    # the petrol station: dead pumps, a lit ceiling, a teal edge you see from everywhere on the south side
    x0, x1, z0, z1, y = STATION
    for (a, b) in (((x0, z0), (x1, z0)), ((x1, z0), (x1, z1)), ((x1, z1), (x0, z1)), ((x0, z1), (x0, z0))):
        glow(rod((a[0], y + 0.25, a[1]), (b[0], y + 0.25, b[1]), 0.11), TEAL); glow(rod((a[0], y + 1.0, a[1]), (b[0], y + 1.0, b[1]), 0.07), "#ff5a4a")
    for x in (5.0, 15.0, 25.0):
        for z in (-81.0, -73.0):
            dead = x == 25.0 and z == -73.0; glow(mf.box(2.2, 0.06, 1.1).move(x, y - 0.07, z), "#e8fff6" if not dead else DEADBULB)
            if not dead:
                lamp((x, y - 0.5, z), "#cfeee0", 40, 19); pool_light(x, 0.035, z, 3.4, 2.4, "#bfe8da", 0.20)
    for x in (10.0, 15.0, 20.0):
        for q in (-0.9, 0.9):
            bx("paint", at(x, 0.18, -77.0 + q), 1.0, 1.7, 0.55, 0, 0, 0, rgb("#d8462f") if x != 15 else rgb("#d8d2c2"), "box"); bx("glass", at(x, 0.18, -77.0 + q), 0.8, 0.45, 0.58, 0, 1.05, 0, (1, 1, 1)); KEEP.append((x, 0, -77, 1.6))
    M = at(34.5, 0, -90.0, 0); bx("conc", M, 9.0, 3.4, 5.0, 0, 0, 0, CREAM, "box"); bx("glow", M, 6.4, 1.5, 0.06, 0, 1.0, 2.52, rgb("#ffdf9a") * 0.92); bx("iron", M, 9.6, 0.4, 5.8, 0, 3.4, 0.2, rgb("#d8462f"), "box"); lamp((34.5, 2.2, -86.4), "#ffd890", 34, 17); pool_light(34.5, 0.035, -84.6, 4.6, 2.6, "#ffce7a", 0.26)
    for k in range(5):
        bx("iron", M, 0.08, 1.5, 0.05, -2.6 + 1.3 * k, 1.0, 2.57, BLACK)
    M = at(-3.4, 0, -84.0, 20)                                              # pylon: a drop, not a word
    bar(M, (-0.7, 0, 0), (-0.7, 9.6, 0), 0.12, (0.8, 0.8, 0.78)); bar(M, (0.7, 0, 0), (0.7, 9.6, 0), 0.12, (0.8, 0.8, 0.78)); bx("iron", M, 2.6, 3.4, 0.34, 0, 6.2, 0, (0.20, 0.42, 0.44), "box")
    for sg in (-1, 1):
        neon([(0, 9.2, sg * 0.22), (0.75, 7.7, sg * 0.22), (0.55, 6.9, sg * 0.22), (0, 6.6, sg * 0.22), (-0.55, 6.9, sg * 0.22), (-0.75, 7.7, sg * 0.22)], "#ff8a2a", 0.08, True, M)
    lamp((-3.4, 8.0, -81.6), "#ff8a2a", 26, 15)
    # east yard, under the crane
    for (x, z, yaw, c) in ((84, -34, 12, "#2f5f6f"), (88, 24, 96, "#7d3a2a"), (112, 40, 5, "#6a6a3a")):
        if line_gap((x, 1.5, z)) > 4.4:
            container(x, 0.0, z, yaw, rgb(c)); KEEP.append((x, 0, z, 3.6))
    for (x, z, yaw) in ((62, -44, 0), (66, -44, 0), (84, -52, 90), (118, -58, 90), (-84, -52, 0), (-120, 30, 90)):
        jersey(float(x), 0.0, float(z), yaw, 3.6, CREAM, "#ffb21a")
    for (x, z) in ((60.0, -8.0), (118.0, 30.0), (-46.0, -84.0), (72.0, -84.0)):
        fire_drum(x, 0.0, z, int(x) + 200, 26, 1.2)
    fire_drum(-100.0, 0.0, 30.0, 211, 30, 1.3)


def build_yard():
    """The breaker's yard on the west side, team 1's corner: crushed cars, a tin roof, a dog-chain of lamps."""
    for k, (x, z, yaw, n) in enumerate(((-128.6, 33.0, 0, 4), (-126.2, 38.5, 84, 3), (-104.0, 38.0, 6, 3), (-101.4, 38.2, -4, 5), (-98.4, 38.0, 3, 2), (-86.0, 20.6, 88, 2))):
        crushed(x, 0.0, z, yaw, n, 400 + k); KEEP.append((x, 0, z, 2.6))
    B("iron", mf.box(18.0, 0.18, 19.0).rotate(z=-3).move(-118.6, 5.2, 20.4), (0.55, 0.36, 0.28), "mesh")
    for (x, z) in ((-127.0, 11.6), (-127.0, 29.2), (-110.4, 11.6), (-110.4, 29.2), (-118.6, 29.2)):
        bx("iron", at(x, 0, z), 0.3, 5.0, 0.3, 0, 0, 0, RUSTY, "box")
    for (x, z) in ((-122.0, 16.0), (-114.0, 24.0)):
        bx("iron", at(x, 4.6, z), 0.3, 0.10, 2.0, 0, 0, 0, STEEL); glow(mf.box(0.18, 0.08, 1.8).move(x, 4.52, z), "#ffd08a"); lamp((x, 4.2, z), SODIUM, 40, 18); pool_light(x, 0.035, z, 3.6, 3.6, SODIUM, 0.24)
    string_lights((-109.0, 5.0, 29.2), (-84.0, 6.6, 47.0), 1.2, AMBER, 1.8, 0.12)


def build_roofs():
    """Things on the neighbors' roofs, so the skyline is not a row of boxes."""
    r = np.random.default_rng(61)
    for i, (x, z, w, d, h, side) in enumerate(NEIGHBORS):
        inner = {"n": (0, z - d / 2), "s": (0, z + d / 2), "e": (x - w / 2, 0), "w": (x + w / 2, 0)}[side]
        if side in "ns":
            B("conc", mf.box(w, 0.9, 0.35).move(x, h, inner[1] + (0.18 if side == "n" else -0.18)), (0.62, 0.55, 0.52), "box")
        else:
            B("conc", mf.box(0.35, 0.9, d).move(inner[0] + (0.18 if side == "e" else -0.18), h, z), (0.62, 0.55, 0.52), "box")
        for k in range(2):
            a, b = x + r.uniform(-0.36, 0.36) * w, z + r.uniform(0.0, 0.34) * d * (1 if side in "ne" else -1); t = r.random()
            if line_gap((a, h + 2, b)) < 6 or any(math.hypot(a - p["position"][0], b - p["position"][2]) < 4 for p in s.ffa):
                continue
            if t < 0.45:
                bx("brick", at(a, h, b), 2.2, r.uniform(2.0, 4.2), 1.2, 0, 0, 0, (0.9, 0.85, 0.85), "box")
            elif t < 0.75:
                bx("conc", at(a, h, b), 4.2, 2.9, 3.6, 0, 0, 0, (0.8, 0.76, 0.74), "box"); g = -1 if side == "n" else 1; glow(mf.box(0.9, 0.12, 0.1).move(a, h + 2.4, b + g * 1.86), HOT)
            else:
                B("ply", turn([(0.0, 2.4), (1.6, 2.4), (1.6, 5.2), (0.0, 6.5)], 9).move(a, h, b), (0.8, 0.62, 0.5), "mesh")
                for q in ((-1.1, -1.1), (1.1, -1.1), (1.1, 1.1), (-1.1, 1.1)):
                    B("iron", rod((a + q[0], h, b + q[1]), (a + q[0], h + 2.5, b + q[1]), 0.08), RUSTY)


def build_far():
    """The rest of the town, painted in the color of the wet air: three rows of roofs, a few chimneys, lit windows."""
    r = np.random.default_rng(62); H = np.array(HAZE)
    for q, (R0, R1, n, k, hs) in enumerate(((175, 240, 46, 0.42, (16, 44)), (280, 370, 54, 0.66, (22, 64)), (430, 560, 60, 0.84, (30, 96)))):
        for i in range(n):
            a = 2 * math.pi * (i + r.uniform(-0.3, 0.3)) / n; R = r.uniform(R0, R1); w, d, h = r.uniform(18, 46) * (1 + 0.5 * q), r.uniform(16, 30) * (1 + 0.4 * q), r.uniform(*hs) * (1.35 if i % 9 == 0 else 1.0); x, z = 1.15 * R * math.sin(a), R * math.cos(a) - 8; yaw = float(math.degrees(a) + r.choice([0, 0, 12, -14]))
            base = np.array([0.050, 0.062, 0.098]) * r.uniform(0.8, 1.2); west = max(0.0, math.cos(a - math.radians(DUSK_AZ))) ** 3; col = base * (1 - k) + (H * 0.86 + np.array([0.20, 0.085, 0.04]) * west) * k
            m = mf.box(w, h + 30, d); up = m.P[:, 1] > 1; m.C[:, :3] = np.float32(col * np.where(up, 0.82, 1.25)[:, None]); T = m.P[m.I]; ny = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])[:, 1]; m = m.select(ny > -1e-3); M = at(x, -30, z, yaw); m.transform(M); BIN.setdefault(("glow", None), []).append(m.select((m.face_normals() * (m.P[m.I].mean(1) - [0, 60, 0])).sum(1) < 0))
            if q < 2:
                f = -unit(np.array([x, 0, z])); face = [np.array(v, float) for v in ((0, 0, 1), (0, 0, -1), (1, 0, 0), (-1, 0, 0))]; face = max(face, key=lambda v: float((M[:3, :3] @ v) @ f)); hx, hz = w / 2, d / 2; u = np.cross([0, 1.0, 0], face); span, dep = (w, hz) if abs(face[2]) > 0 else (d, hx)
                for _ in range(int(r.integers(5, 11)) if q == 0 else int(r.integers(2, 6))):
                    c = face * (dep + 0.25) + u * r.uniform(-0.42, 0.42) * span + np.array([0, 30 + r.uniform(0.18, 0.94) * h, 0]); a_, b_ = u * r.uniform(0.7, 1.5) * (1 + 0.4 * q), np.array([0, r.uniform(0.8, 1.3) * (1 + 0.4 * q), 0]); g = mf.quad(c - a_ - b_, c + a_ - b_, c + a_ + b_, c - a_ + b_); wc = rgb(["#ffb25a", "#ffcf86", "#ff9a4a", "#a8d4ff", "#ffc070"][int(r.integers(0, 5))]) * (1 - 0.55 * k) + H * 0.55 * k; glow(outward(g, (0, 30 + h / 2, 0)).transform(M), wc)
    # ground between and beyond the blocks
    n = 40; a = np.linspace(0, 2 * math.pi, n + 1); Rs = [40.0, 200.0, 330.0, 900.0]; P_, C_ = [], []
    for j, R in enumerate(Rs):
        k = [0.10, 0.40, 0.72, 1.0][j]
        for t in a:
            P_.append((1.15 * R * math.sin(t), -9.2 - j * 0.5, R * math.cos(t) - 8)); west = max(0.0, math.cos(t - math.radians(DUSK_AZ))) ** 3; C_.append(np.array([0.040, 0.050, 0.078]) * (1 - k) + (H * 0.92 + np.array([0.30, 0.13, 0.06]) * west) * k)
    I_ = [w for j in range(3) for q in range(n) for b in [j * (n + 1) + q] for w in ((b, b + n + 1, b + n + 2), (b, b + n + 2, b + 1))]; m = mf.Mesh(np.array(P_), np.array(I_), np.tile([0, 1.0, 0], (len(P_), 1)), np.zeros((len(P_), 2))); m.C[:, :3] = np.float32(np.array(C_))
    if m.face_normals()[0, 1] < 0:
        m.flip(); m.N[:] = [0, 1, 0]
    BIN.setdefault(("glow", None), []).append(m)


def build_marks():
    """Spray paint where a painter would stand: the ring mark near every perch and every ramp."""
    for (p, n, c, sz) in (((-59.4, 3.4, -48.0), (0, 0, -1), "vandal", 3.4), ((-16.5, 2.2, -54.0), (0, 0, -1), "crown", 2.4), ((49.5, 7.4, -54.0), (0, 0, -1), "blob", 4.6), ((54.0, 8.0, -51.0), (1, 0, 0), "vandal", 3.8), ((49.5, 22.0, -54.0), (0, 0, -1), "face", 4.2),
                          ((-84.0, 9.0, 43.5), (-1, 0, 0), "vandal", 5.0), ((-84.0, 20.0, 43.5), (-1, 0, 0), "crown", 4.0), ((-16.5, 41.2, -54.2), (0, 0, -1), "crown", 0.1)):
        decal(p, n, sz, c, off=0.05)
    for k, (x, y0) in enumerate([(-54.0, 3.0 * q) for q in (3, 5, 7, 9, 11)] + [(42.0, 3.0 * q) for q in (3, 5, 7, 9)]):          # arrows on the short ramps
        up = y0 / 3.0 % 2; decal((x, y0 - 1.5, 0.0), unit([0, 12.0, -3.0 if x < 0 else 3.0]), 4.2, "arrows", up=(0, 0.25, 1), off=0.05)
    for (x, y, z, yaw) in ((-72, 6, -27, 90), (-72, 18, -27, 90), (-72, 30, -27, 90), (48, 9, 27, 270), (48, 21, 27, 270), (47, 24, -15, 270)):
        a = math.radians(yaw); decal((x, y, z), (0, 1, 0), 3.4, "arrows", up=(-math.sin(a), 0, math.cos(a)), off=0.042)
    for (x, y, z, sp) in ((30, 6, -24, 80), (-24, 9, 27, 100), (6, 18, -39, 70), (-36, 24, -14, 95), (24, 30, -36, 20), (-20, 33, 40, 60), (36, 0, -30, 10), (-90, 0, -60, 80), (66, 0, -58, 30)):
        if standing(x, z, y, 2.0):
            decal((x, y, z), (0, 1, 0), 5.0, "skid", up=(0, 0, 1), spin=sp, off=0.042)
    # drum and corkscrew
    for k in range(6):
        a = 180.0 + 180.0 * k; y = 1.4 + 6.0 * k * 0 + float(DRUM_B[2](np.array(270.0 + 180 * 0))) + 6.0 * k
        if y > 33:
            break
    for a in np.arange(180.0, 1100.0, 180.0):                               # lamps in the drum, on the posts
        y = float(DRUM_B[2](np.array(a + 90.0))) + 4.4
        for q in (0.0, 180.0):
            p = on_circle(DC, DR0 + 0.6, np.array(a + q + 22.5), y); glow(octa(p, 0.26), "#ffc477"); lamp(on_circle(DC, DR0 + 1.6, np.array(a + q + 22.5), y), SODIUM, 32, 16); halo(p, 1.1, SODIUM, 0.35)
    glow(mf.disc(0.9, 14).move(DC[0], -5.90, DC[1]), "#ffb03d"); lamp((DC[0], -3.5, DC[1]), AMBER, 60, 20)
    for k in range(12):
        a = 270.0 + 90.0 + 180.0 * k; y = float(CORK[2](np.array(a))) + 2.6
        if y < 34:
            p = on_circle(KC, KR0 + 0.12, np.array(a), y + 0.1); glow(octa(p, 0.22), "#ffc477"); lamp(on_circle(KC, KR0 + 1.0, np.array(a), y), SODIUM, 14, 14)
    neon(on_circle(KC, KR0 + 0.9, np.linspace(0, 360, 25), 36.4), RED, 0.12); neon(on_circle(KC, KR0 + 0.9, np.linspace(0, 360, 25), 40.2), RED, 0.12); lamp((KC[0], 39.0, KC[1] - 8.0), RED, 40, 18); lamp((KC[0], 39.0, KC[1] + 8.0), RED, 40, 18)
    # stairwells: a bulb per flight, a green lamp over every door
    for (x, z, yaw, top, base) in STAIRS:
        M = at(x, 0, z, yaw)
        for k in range(int(top // 6)):
            y = base + 6.0 * k; p = on(M, (3.0, y + 5.0, 0)); glow(octa(p, 0.16), "#dff5e0"); lamp(p, "#cfe8d0", 13, 9); q = on(M, (3.0, y + 3.85, 3.06)); glow(mf.box(1.1, 0.16, 0.10).transform(translate(*q) @ rot_y(yaw)), ACID)


def build_art():
    build_edges(); build_fascia(); build_tubes(); build_pipes(); build_lines_art(); build_bus(); build_skull(); build_basement(); build_street_floor(); build_market(); build_slalom_floor(); build_stage_floor(); build_burnt_floor(); build_roof()
    build_tower_art(); build_alley(); build_street(); build_yard(); build_far(); build_marks(); build_litter()


# =============================================================================================== gameplay
PADS, TABLES, PERCH = [], [], []


def roof_of(x, z):
    """Height of the neighbor roof over (x, z)."""
    return max([h for (a, b, w, d, h, _) in NEIGHBORS if abs(a - x) <= w / 2 and abs(b - z) <= d / 2] + [0.0])


def build_gameplay():
    s.warmup((-30.0, 0.06, -82.0), yaw=8)
    # team 1 in the breaker's yard west of the building, team 2 under the unfinished tower: both 110 m from the middle, both under a roof
    # every team starts in two or three groups with something solid between them, so that no single perch covers all of its starts
    for t, rows in ((1, ((-125.0, 14.0, 95), (-120.6, 14.0, 95), (-116.2, 14.0, 95), (-125.0, 20.4, 95), (-120.6, 20.4, 95), (-127.0, 25.0, 90), (-120.0, 25.6, 95), (-89.4, 10.2, 90), (-89.4, 16.8, 90), (-93.8, 14.6, 90), (-91.6, 21.2, 105), (-89.4, 45.4, 135))),
                    (2, ((98.4, -21.5, 270), (92.8, 1.6, 270), (92.8, -14.6, 270), (92.8, -6.0, 210), (98.4, 1.6, 270), (110.4, -6.2, 210), (114.8, 4.8, 225), (114.0, -8.0, 255), (110.0, -18.0, 210), (114.8, -19.4, 270), (101.6, 15.8, 330), (106.0, 18.0, 270))),
                    (3, ((3.0, -72.2, 0), (18.2, -72.2, 0), (10.6, -72.2, 0), (44.0, -51.0, 330), (-7.4, -50.4, 0), (27.8, -59.2, 0), (40.0, -51.0, 0), (30.0, -51.0, 330))),
                    (4, ((88.5, 31.0, 255), (76.0, 50.0, 255), (80.4, 31.0, 255), (76.0, 39.6, 255), (80.4, 26.0, 255), (96.0, 34.0, 250), (76.0, 30.8, 315), (103.0, 34.0, 250)))):
        for (x, z, yaw) in rows:
            s.team_spawn(t, (x, 0.22 if x > 111.5 or z == -50.4 else 0.06, z), yaw=yaw)            # some stand on a kerb
    ffa = [(15.0, 0.06, -88.5, 350), (-110.0, 0.06, 40.0, 172), (122.0, 0.06, -60.0, 320), (118.0, 0.06, 50.0, 235),
           (-66.0, 30.06, -36.0, 70), (102.0, 48.06, -21.0, 285), (-68.0, 12.06, -14.0, 80), (30.0, 33.06, 36.0, 225),
           (-24.0, 3.06, 38.0, 170), (48.0, 6.06, -36.0, 280), (-66.0, 21.06, 12.0, 90), (-4.0, 24.06, -43.0, 300),
           (-34.0, -5.94, -36.0, 60), (40.0, -2.94, 36.0, 250), (-90.0, 0.06, -70.0, 40), (60.0, 0.06, -78.0, 330),
           (-60.0, roof_of(-60, 69) + 0.06, 69.0, 150), (30.0, roof_of(30, 69) + 0.06, 69.0, 200), (-124.0, 0.06, -78.0, 45), (0.0, 18.06, -36.0, 60),
           (-54.0, 27.06, 36.0, 120), (92.6, 24.06, 3.0, 120), (12.0, 9.06, 37.0, 210), (-46.0, 0.06, 54.0, 90)]
    for (x, y, z, yaw) in ffa:
        s.spawn((x, y, z), yaw=yaw)
    build_loot(); build_pads()
    s.team_launch(pods=False); s.kill_floor(-13.0); s.camera_far(2400)
    s.host_preset("BOOTLEGGERS", mode="respawn", teams=2, max_players=8, damage=2.0, time_limit=480, score_limit=100, respawn_delay=3.0, jetpack=True, vehicles=True, tanks=False, helicopters=False)


def build_loot():
    # two or three pale boards on every deck, near something worth a fight, always over the middle of a bay
    for (x, k, z) in ((-52.5, 0, -27.0), (33.0, 0, -21.0), (-27.0, 0, -45.0), (9.0, 1, -21.0), (-39.0, 1, -33.0), (45.0, 1, -33.0), (-63.0, 1, -45.0), (-45.0, 2, -15.0), (21.0, 2, -27.0), (-3.0, 2, -45.0), (-9.0, 3, -39.0), (33.0, 3, -15.0), (-51.0, 3, -15.0),
                      (-45.0, 4, -39.0), (21.0, 4, -21.0), (45.0, 4, -39.0), (3.0, 5, -33.0), (45.0, 5, -39.0), (-57.0, 5, -15.0), (-33.0, 6, -39.0), (45.0, 6, -15.0), (9.0, 6, -39.0)):
        table(x, SY[k], z)
    for (x, k, z) in ((-57.0, 0, 27.0), (15.0, 0, 39.0), (39.0, 0, 21.0), (-39.0, 1, 21.0), (9.0, 1, 33.0), (45.0, 1, 45.0), (-3.0, 2, 33.0), (33.0, 2, 27.0), (-57.0, 2, 39.0), (-39.0, 3, 33.0), (39.0, 3, 15.0), (-9.0, 3, 21.0), (-45.0, 4, 15.0), (-21.0, 4, 39.0), (27.0, 4, 33.0),
                      (-33.0, 5, 21.0), (27.0, 5, 39.0), (-63.0, 5, 33.0), (27.0, 6, 27.0), (-63.0, 6, 39.0), (-15.0, 6, 33.0)):
        table(x, NY[k], z)
    for (x, y, z) in ((99.0, 12.0, 3.0), (111.0, 24.0, -21.0), (93.0, 36.0, -21.0), (105.0, 42.0, 3.0), (-120.0, 0.0, -66.0), (84.0, 0.0, -76.0), (112.0, 0.0, 20.0), (-112.0, 0.0, 46.0), (-93.0, 0.0, 32.0), (104.0, 0.0, -72.0), (-20.0, 0.0, -74.0), (40.0, 0.0, -74.0)):
        table(x, y, z)
    j1, j2 = jib(30.0), jib(-9.0); tr = roof_of(-6, 69)
    for p in ((15.0, STATION[4] + 1.25, -80.0), (84.0, 30.6, -15.0), tuple(j1), tuple(j2), (96.0, 54.0, -21.5), (KC[0], 41.0, KC[1]), (-6.0, tr, 69.0), (-16.5, 39.45, -51.0), (49.5, 36.45, -51.0), (-81.0, 39.45, 43.5), (DC[0] - DR1 - 3.6, 30.0, DC[1]), tuple(on(skull_frame(), (-4.9, 15.2, -1.7)))):
        s.loot((float(p[0]), float(p[1]) + 0.06, float(p[2])))
    for (x, y, z) in ((-27.0, 0.0, -21.0 - 6.0), (39.0, 3.0, 33.0), (-21.0, 12.0, -45.0), (3.0, 21.0, 33.0), (-69.0, 30.0, -45.0), (27.0, 33.0, 33.0), (15.0, -3.0, 21.0), (100.5, 30.0, 2.0), (-30.0, 0.0, -72.0), (-100.0, 0.0, 24.0)):
        s.health_station((x, y + 0.12, z), model=False); KEEP.append((x, y, z, 2.0)); B("iron", turn([(1.4, 0.0), (1.4, 0.14), (0.0, 0.14)], 16).move(x, y, z), (0.62, 0.64, 0.70), "mesh"); glow(mf.disc(1.1, 16).move(x, y + 0.17, z), "#3dffa0"); lamp((x, y + 1.0, z), "#3dffa0", 9, 8)
        for q in ((1.5, 0.34), (0.34, 1.5)):
            B("iron", mf.box(q[0], 0.02, q[1]).move(x, y + 0.18, z), (0.95, 1.0, 0.97))
    nb = len(s.items)                                                        # the score, where fights end: over the entrance, on the stage's side wall, on the stair tower of the roof
    s.scoreboard((27.0, 9.4, -48.7), 180.0, 9.0, height=3.2, mat=MAT["iron"], trim=MAT["glow"]); s.scoreboard((-16.5, 34.6, -47.4), 0.0, 8.0, height=3.0, mat=MAT["iron"], trim=MAT["glow"]); s.scoreboard((-77.2, 36.4, 43.5), 90.0, 5.4, height=2.6, mat=MAT["iron"], trim=MAT["glow"])
    for it in s.items[nb:]:
        colored(it.mesh, (0.17, 0.16, 0.20) if s.mats[it.mat].name == MAT["iron"].name else rgb(AMBER))


def jib(x):
    """A point on the walkway of the crane's jib."""
    k = (x - MAST[0]) / (JIB_TO[0] - MAST[0])
    return np.array([x, JIB_Y + 0.2, MAST[1] + (JIB_TO[1] - MAST[1]) * k])


def build_pads():
    pad((DC[0], -6.0, DC[1]), (0, math.sqrt(2 * G * 50.0), 0), "drum lift", 2.2)
    pad_to((0.0, -6.0, 2.0), (-24.0, 33.0, 24.0), 42.5, "flooded hall, up the void to the north roof", 2.0)
    pad_to((-54.0, 0.0, -60.0), (-44.0, 30.0, -36.0), 36.0, "south street to the south roof", 1.8)
    pad_to((36.0, 0.0, -60.0), (30.0, 12.0, -40.0), 15.6, "south street to the slalom floor")
    pad_to((-99.0, 0.0, 14.0), (-68.0, 33.0, 24.0), 39.0, "breaker's yard to the skull")
    pad_to((66.0, 0.0, -33.0), (83.0, 30.6, -15.0), 35.6, "yard to the skybridge roof")
    pad_to((84.0, 0.0, 36.0), (99.0, 30.0, 2.0), 36.0, "yard to the tower")
    pad_to((98.4, 0.0, -12.0), (111.6, 54.0, -12.0), 60.0, "up the tower shaft to its top deck")
    pad_to((40.0, 30.0, -14.0), (*jib(48.0)[:2], jib(48.0)[2]), 80.0, "south roof to the crane's jib", 1.8)
    pad_to((-40.0, 0.0, 51.4), (-40.0, roof_of(-40, 69), 67.0), roof_of(-40, 69) + 9.0, "alley to the tenement roof")
    pad_to((30.0, 0.0, 54.0), (30.0, 9.0, 41.0), 12.3, "alley to the market floor")
    pad_to((15.0, 0.0, -62.0), (15.0, STATION[4] + 1.25, -75.0), 13.0, "street to the station canopy")


# =============================================================================================== light, sky, environment
AMB = dict(sky=(0.42, 0.50, 0.68), equator=(0.40, 0.45, 0.56), ground=(0.30, 0.30, 0.34))
SUN_I, SUN_C = 0.18, np.array([0.86, 0.84, 1.0])
MOON_E = np.array([0.52, 0.46, 0.56])             # the last light from the west-north-west (display units)
FLOOR = np.array([0.120, 0.135, 0.180])           # nothing goes blacker than this
SKY_FILE = "sky_multistorey.jpg"
UNLIT = ("glow", "beam", "water", "lake", "glass")
JOBS = 6
BOOST_DENSITY = 1.6                               # extra pads and sky rings from the game's own scatter (gameplay.json "boostDensity")
TRI_BUDGET = 135500                               # everything is one chunk per material, so the whole map is always submitted
COVER = "10-warmup-eye"                           # the picture on the map card


def moon_dir():
    a, e = math.radians(DUSK_AZ), math.radians(DUSK_EL)
    return np.array([math.sin(a) * math.cos(e), math.sin(e), math.cos(a) * math.cos(e)])


def set_environment():
    s.env.sky(mode="panorama", panorama=SKY_FILE, sunGlow=0.0, energy=1.0, yaw=0.0, zenith=(0.05, 0.08, 0.17), horizon=HAZE, nadir=tuple(0.7 * c for c in HAZE), clouds=0.0)
    s.env.sun(azimuth=DUSK_AZ, elevation=DUSK_EL, color=tuple(SUN_C), intensity=SUN_I, shadows=False, shadowStrength=0.0)
    s.env.ambient(sky=AMB["sky"], equator=AMB["equator"], ground=AMB["ground"], intensity=1.0)
    s.env.fog(density=0.0, color=HAZE, enabled=False)
    s.env.reflections(0.8); s.env.data["reflections"]["probe"] = [-6.0, 95.0, -20.0]
    s.env.light_pool(max=6, distance=45)


def sky_radiance(d):
    """What an open patch of sky adds, by direction: blue above, a warmer band where the sun went down."""
    y = np.clip(d[:, 1], 0, 1)[:, None]; w = np.clip(d @ np.array([math.sin(math.radians(DUSK_AZ)), 0.0, math.cos(math.radians(DUSK_AZ))]), 0, 1)[:, None]
    return (np.array([0.30, 0.44, 0.74]) * (0.80 + 0.35 * y) + np.array([0.42, 0.24, 0.20]) * w ** 3 * (1 - y) ** 2) * (d[:, 1:2] > -0.02)


def paint_sky(path, W=2048, H=1024):
    """Blue hour: ink overhead, slate cloud decks, a torn strip of rose and brass in the west-north-west, rain hanging under the clouds."""
    from PIL import Image
    az = (np.arange(W) + 0.5) / W * 2 * np.pi; el = (0.5 - (np.arange(H) + 0.5) / H) * np.pi
    A, E_ = np.meshgrid(az, el); dx, dy, dz = np.sin(A) * np.cos(E_), np.sin(E_), np.cos(A) * np.cos(E_); e = np.degrees(E_); c = lambda *a: np.array(a, float)          # noqa: E731
    off = np.abs((np.degrees(A) - DUSK_AZ + 180) % 360 - 180); west = np.exp(-(off / 52.0) ** 2)
    t = np.clip(e / 60.0, 0, 1)[..., None]; sky = c(*HAZE) * 1.12 * (1 - t) ** 1.6 + c(0.075, 0.150, 0.330) * (1 - (1 - t) ** 1.6) * (1 - t) + c(0.030, 0.055, 0.150) * t
    glow_ = (np.exp(-np.clip(e, 0, 90) / 5.5) * west)[..., None] * c(1.00, 0.46, 0.24) * 0.80 + (np.exp(-np.clip(e, 0, 90) / 14.0) * west)[..., None] * c(0.42, 0.20, 0.30) * 0.75; sky = sky + glow_
    # cloud decks: long flat rolls, lit from below in the west
    p = 1.0 / np.maximum(np.sin(np.radians(np.clip(e, 1.5, 90))), 0.03); u, v = np.sin(A) * p, np.cos(A) * p; q = np.minimum(p, 22.0)
    n1 = nz.fbm3(dx * 1.8 + 5, dy * 7.0, dz * 1.8, 5, seed=3); n2 = nz.fbm3(dx * 5 + 1, dy * 20, dz * 5 + 4, 5, seed=9); n3 = nz.fbm3(dx * 13, dy * 46, dz * 13, 3, seed=15)
    d = smoothstep(-0.10, 0.30, n1 + 0.45 * n2 + 0.12 * n3 + 0.10 * smoothstep(10, 45, e)) * smoothstep(1.0, 7.0, e); under = np.clip(0.55 - 3.2 * (n1 - np.roll(n1, -14, 0)) * 3 + 0.5 * n2, 0, 1)
    cc = c(0.070, 0.098, 0.165) * (0.75 + 0.7 * under)[..., None] + (west * np.exp(-np.clip(e, 0, 90) / 17.0) * under)[..., None] * c(0.85, 0.34, 0.26) * 0.95; k = (0.90 * d)[..., None]; sky = sky * (1 - k) + cc * k
    # rain: grey curtains leaning with the wind
    lean = np.degrees(A) + 0.55 * e; band = nz.fbm2(lean / 7.0, np.zeros_like(lean) + 2.2, 4, seed=21); rain = smoothstep(0.02, 0.36, band) * smoothstep(34, 5, e) * smoothstep(-2, 2, e) * (0.35 + 0.65 * smoothstep(18, 60, off)); fine = 0.5 + 0.5 * nz.fbm2(lean / 0.7, np.zeros_like(lean), 2, seed=23)
    sky = sky * (1 - 0.42 * rain[..., None]) + c(0.135, 0.185, 0.270) * (0.42 * rain * (0.75 + 0.5 * fine))[..., None]
    r = np.random.default_rng(7); st = (r.random((H, W)) > 0.9993) * smoothstep(30, 55, e) * (1 - d) ** 2; sky = sky + (st * r.uniform(0.3, 0.8, (H, W)))[..., None]
    lo = e < 0; g = np.exp(np.clip(e, -90, 0) / 24)[..., None]; sky = np.where(lo[..., None], c(*HAZE) * (0.50 + 0.55 * g) + (west * np.exp(np.clip(e, -90, 0) / 5))[..., None] * c(0.45, 0.20, 0.14), sky)
    Image.fromarray((np.clip(sky, 0, 1) * 255 + 0.5).astype(np.uint8)).save(path, quality=94)


def preview_shots():
    W, H = 1600, 900; q = lambda n, p, l, f=90, **k: dict(name=n, position=list(p), lookAt=list(l), fov=f, width=W, height=H, **k)    # noqa: E731
    e = 1.65
    out_ = [q("01-overview-s", (-40, 150, -215), (-4, 14, 0), 48), q("02-overview-ne", (165, 120, 150), (0, 16, 0), 48), q("03-overview-w", (-215, 95, 70), (0, 18, 0), 50),
            q("10-warmup-eye", (-30, e, -82), (-14, 17, -30)), q("11-team1-eye", (-120, e, 20), (-78, 14, 10)), q("12-team2-eye", (93, e, 1.6), (50, 14, 0)),
            q("20-flooded-hall", (40, -6 + e, -10), (-10, -1, 0)), q("21-basement-south", (-70, -6 + e, -34), (0, -4, -24)), q("22-street-floor", (46, e, -36), (0, 2.6, -26)), q("23-floor-n3", (-72, 3 + e, 24), (0, 5.4, 26)),
            q("24-market-s6", (48, 6 + e, -36), (0, 8.4, -28)), q("25-floor-n9", (48, 9 + e, 36), (0, 11.4, 26)), q("26-slalom-s12", (50, 12 + e, -22), (0, 14.4, -26)), q("27-floor-n15", (-72, 15 + e, 36), (0, 17.6, 26)),
            q("28-stage-s18", (-68, 18 + e, -30), (0, 20.2, -26)), q("29-floor-n21", (46, 21 + e, 24), (-20, 23.4, 28)), q("30-wrecks-s24", (-66, 24 + e, -18), (0, 26.2, -26)), q("31-floor-n27", (44, 27 + e, 36), (-20, 29.4, 26)),
            q("32-roof-south", (-68, 30 + e, -40), (0, 36, 4)), q("33-roof-north", (48, 33 + e, 14), (-42, 46, 27)), q("34-void-down", (-9, 34.5, -12), (6, 2, 4), 95), q("35-void-up", (-20, -4.2, -4), (12, 24, 5), 95),
            q("36-void-side", (-24, 13.7, -9), (14, 18, 6)), q("37-drum-core", (-97, -4.3, -20), (-97, 30, -30), 95), q("38-drum-ramp", on_circle(DC, 15.5, np.array(20.0), -6 + 5.9 * 1 + 6 + 1.7).tolist(), on_circle(DC, 15.0, np.array(75.0), 13.6).tolist()),
            q("39-alley", (-70, e, 54), (10, 13, 55)), q("40-alley-up", (10, e, 51), (-20, 20, 59), 95), q("41-tower-deck", (100, 30 + e, -21), (20, 36, 6)), q("42-crane-view", (58, 75.8, 10.9), (-30, 30, 4)), q("43-corkscrew", (90, e, 30), (62, 14, 24)),
            q("44-station", (-10, e, -90), (18, 6, -74)), q("45-breakers-yard", (-84, e, 44), (-120, 6, 20)), q("46-bridge", (60, 24 + e, -15), (100, 26, -13)), q("47-drum-outside", (-128, e, -60), (-96, 18, -26)), q("48-stage", (-56, 21 + e, 24), (-76, 23.6, 21), 80), q("49a-market-near", (-20, 6 + e, -35), (-38, 7.4, -39), 80), q("49b-bus", (-2, 21, -5), (13, 19, 8), 75), q("49c-lake", (22, -4.2, -20), (-30, -4.6, -16), 85), q("49d-skull", (-25, 34.6, 3), (-42, 48, 27), 80), q("49e-mural", (62, 14, -12), (90, 18, -9), 80)]
    for n_, (name, (p, closed, col, need)) in enumerate(flight_lines().items()):
        n = len(p)
        for k, f in enumerate({"VOID DIVE": (0.10, 0.36, 0.62), "SKULL RUN": (0.12, 0.42, 0.62), "SKYBRIDGE GAP": (0.18, 0.40, 0.62)}.get(name, (0.08, 0.42, 0.76))):
            i = int(f * n); j = min(i + 15, n - 1) if not closed else (i + 15) % n; out_.append(q("5%d-%s-%d" % (n_, name.lower().replace(" ", "-"), k + 1), p[i], p[j]))
    return out_


# =============================================================================================== the light bake, checks and pictures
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
    vis = [it for it in s.items if it.visible]; solid = [it for it in vis if s.mats[it.mat].name not in [MAT[k].name for k in UNLIT + ("decal", "cloth", "grate")]]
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
    P = np.concatenate([it.mesh.P for it in lit]).astype(float); N = np.concatenate([it.mesh.N for it in lit]).astype(float); N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9); N[np.abs(N).max(1) < 1e-6] = [0, 1.0, 0]
    key = np.concatenate([np.round(P * 12), np.round(N * 3)], 1).astype(np.int64); _, idx, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); inv = inv.reshape(-1)
    p, n = P[idx], N[idx]
    D = bake.direct(p, n); G_ = bake.gather(p, n, 24 if FAST else 56, 1)
    E = 1.35 * D + 1.8 * G_ + FLOOR
    E = np.where(E > 0.95, 0.95 + 0.75 * (1 - np.exp(-(E - 0.95) / 0.75)), E)                                 # soft shoulder: lamps never bleach the paint
    V = (E / env_light(n))[inv]; at = 0
    for it in lit:
        k = it.mesh.nv; it.mesh.C[:, :3] = (it.mesh.C[:, :3] * V[at:at + k]).astype(np.float32); at += k
    print("  bake: %d light samples, %.1f s in all" % (len(idx), time.time() - t0))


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
        if not (BX0 + 0.5 < p[0] < BX1 - 0.5 and BZ0 + 0.5 < p[2] < BZ1 - 0.5):
            why.append("outside the bounds")
        if why:
            bad.append("%s at %s: %s" % (name, np.round(p, 1).tolist(), "; ".join(why)))
    print("markers: %d checked, %d need work" % (len(rows), len(bad))); print("\n".join("   " + b for b in bad))


def overlaps():
    """Pairs of faces in the same plane that face the same way (they would flicker): a ray onto a face must hit that face, nothing else."""
    from mapforge.raycast import BVH
    vis = [it for it in s.items if it.visible and s.mats[it.mat].name != MAT["beam"].name]; T = np.concatenate([it.mesh.P[it.mesh.I] for it in vis]).astype(float); own = np.concatenate([np.full(it.mesh.nt, k) for k, it in enumerate(vis)])
    n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); a = np.linalg.norm(n, axis=1); n /= np.maximum(a, 1e-12)[:, None]; bvh = BVH(T.astype(np.float32)); near = np.hypot(T.mean(1)[:, 0], T.mean(1)[:, 2]) < 175; A, B_ = [], []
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
    kids = [subprocess.Popen([sys.executable, os.path.join(HERE, os.path.basename(__file__)), "--draw=%d" % k], env=env) for k in range(min(JOBS, len(shots)))]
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


def grid_bounds(out):
    """The bots lay their 6 m cells from boundsMin (4 m below it in height): put the cell centers in the middle of bays and floors."""
    mp = os.path.join(out, "map.json"); man = json.load(open(mp)); lo, hi = man["boundsMin"], man["boundsMax"]
    man["boundsMin"] = [-156.0, -9.5 if lo[1] >= -15.5 else -15.5, -120.0]; man["boundsMax"] = [156.0, 100.0, 84.0]
    json.dump(man, open(mp, "w"), separators=(",", ":"))


def assemble():
    n0 = len(s.items); build_carpark(); build_drum(); build_corkscrew(); build_tower(); build_ground(); build_neighbors()
    for it in s.items[n0:]:
        SHELL.add(id(it))
    build_bridge(); build_crane(); build_stairs(); build_station(); build_foundation()
    if not GRAY:
        build_art()
    build_gameplay()
    if not GRAY:
        build_roofs()
    flush()
    if BEAMS:
        add(mf.concat(BEAMS), "beam", collide=None, hung=True)
    if not GRAY:
        A, T, n = settle()
        for k in np.unique(A)[:12]:
            print("     still shared: near %s facing %s" % (np.round(T[k].mean(0), 1).tolist(), np.round(n[k], 1).tolist()))


def blame():
    """Name what stands in the way of a flight line."""
    for name, (p, closed, col, need) in flight_lines().items():
        bad = {}
        for b in s.boxes:
            x, y, z, w = b.get("rotation", [0, 0, 0, 1])
            R = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])
            l = (p - np.array(b["center"])) @ R; q = np.linalg.norm(np.maximum(np.abs(l) - np.array(b["size"]) / 2, 0), axis=1); d = q.min()
            if d < need:
                bad["%s c=%s s=%s at %s" % (b["name"], np.round(b["center"], 1).tolist(), np.round(b["size"], 1).tolist(), np.round(p[int(np.argmin(q))], 0).tolist())] = d
        for it in s.items:
            if it.collide and it.collide != "box":
                m = it.collider or it.mesh; V_ = m.P[m.I].mean(1)
                for a in range(0, len(p), 2):
                    d = np.linalg.norm(V_ - p[a], axis=1); j = int(np.argmin(d))
                    if d[j] < need:
                        bad["mesh %s at %s" % (s.mats[it.mat].name, np.round(V_[j], 0).tolist())] = d[j]
        for k, d in sorted(bad.items(), key=lambda a: a[1])[:6]:
            print("     %-13s %.1f m  %s" % (name, d, k))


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
    if not ok:
        blame()
    for it in s.items:
        if it.visible:
            per[s.mats[it.mat].name] = per.get(s.mats[it.mat].name, 0) + it.mesh.nt
    print("  " + ", ".join("%s %d" % kv for kv in sorted(per.items(), key=lambda a: -a[1])))
    check_markers(BVH(T))
    if PLAN:
        tidy(); lean_colliders(); raise SystemExit
    tidy()
    if not GRAY:
        bake_light()
    lean_colliders()
    sky = os.path.join(STAGE, SKY_FILE); paint_sky(sky)
    keep = s.validate; s.validate = lambda: ([], []); out = s.build(OUT, cell=-1); s.validate = keep; shutil.copyfile(sky, os.path.join(out, SKY_FILE)); grid_bounds(out)
    trim_textures(out)
    gp = os.path.join(out, "gameplay.json"); play = json.load(open(gp)); play["boostDensity"] = BOOST_DENSITY; json.dump(play, open(gp, "w"), indent=1)   # the scene writer has no setter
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
        shots = [q for q in shots if not only or any(q["name"].startswith(o) for o in only[0])]; draw(shots, 0.5 if FAST or GRAY else 1.0)
    cover = os.path.join(PREVIEWS, COVER + ".png")
    if os.path.exists(cover):
        Image.open(cover).convert("RGB").resize((512, 288), Image.LANCZOS).save(os.path.join(out, "preview.jpg"), quality=88)
    print("built %.1f s" % (time.time() - t0))
    if "--check" in sys.argv:
        from mapforge.check import check_folder
        check_folder(out, os.path.join(STAGE, "check")); print("checked %.1f s" % (time.time() - t0))
    if "--install" in sys.argv:
        if errors or FAST or GRAY:
            raise SystemExit("not installed: " + ("; ".join(errors) or "--fast and --gray builds are for looking only"))
        install(out)
