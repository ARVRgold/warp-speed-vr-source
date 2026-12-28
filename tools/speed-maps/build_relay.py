#!/usr/bin/env python3
"""RELAY (forge:relay) - Warp Speed 0.3.0 combat map: a storm headland covered in pirate-radio masts. The cable bundles between
the mast tops are permanent sky roads; lightning strikes the tips.

    systemd-run --user --scope -p MemoryMax=8G -p MemorySwapMax=0 python3 tools/speed-maps/build_relay.py [flags]
      --plan         everything placed and checked, no light, no pictures (about 20 s)
      --gray         land, masts, roads and gameplay only, no light bake
      --fast         coarse light bake, half-size previews (iteration)
      --no-preview   skip the offline renders        --shots=a,b   only shots whose name starts with a or b
      --check        run mapforge.check on the built folder
      --install      seal, copy into StreamingAssets and add the forge-index row (never by default)

x = east, z = north, y = up, the sea is y = 0. The headland is one solid (a density field, meshed with surface nets), so the cliffs
overhang and the sea cave runs right through it: in at the west cove, out at the wreck, with the blowhole in the middle.
Five masts: NEEDLE (190 m, guyed, red and white), SAUCER (studio pod on a concrete stem), DOME (the spark tower),
HARP (two towers and a curtain of strings), CROOK (rusty, its head broken over). Twelve cable roads join them.
All light is baked into vertex colors here (storm sky, the torn band in the south-south-west, lamps, two bounces).
Uses the mapforge toolkit read-only and never calls its install(). Generic helpers come from build_multistorey.py.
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
SLUG, MAP_ID, TITLE, CREATOR = "relay", "forge:relay", "RELAY", "SPEED"
STAGE = os.path.join(HERE, "build", SLUG)
OUT = os.path.join(STAGE, "forge-" + SLUG)
EVIDENCE = os.path.expanduser("~/ashfall/campaign/speed/v030/maps/" + SLUG)
PREVIEWS = os.path.join(EVIDENCE, "previews")
G = 9.8
LAUNCH_FREE, COAST_KNEE, COAST_DECAY, K_DRAG = 0.3, 30.0, 0.8, 9.8 / 95.0 ** 2      # FlightMachine.Launch, CoastKnee, CoastDecay, belly terminal speed
GRAY, FAST, PLAN = "--gray" in sys.argv, "--fast" in sys.argv, "--plan" in sys.argv
BAND_AZ, BAND_EL = 206.0, 15.0                    # where the torn band is, and how high its light comes from
HAZE = (0.200, 0.185, 0.290)                      # the color of the wet air: horizon, far things
BX0, BX1, BZ0, BZ1 = -240.0, 240.0, -210.0, 210.0 # play bounds

# ---------------------------------------------------------------- the headland (metres)
LAND = [(24, 186), (62, 176), (104, 164), (150, 140), (184, 100), (188, 55), (172, 14), (178, -32), (190, -78), (172, -118), (128, -138), (92, -134),
        (66, -114), (44, -108), (20, -118), (-8, -140), (-52, -150), (-98, -143), (-134, -116), (-142, -82), (-122, -48), (-130, -10), (-166, 18),
        (-186, 58), (-178, 104), (-136, 138), (-82, 156), (-34, 178), (-6, 188)]
MN, MS, MD, MC = np.array([12.0, 43.0, -8.0]), np.array([-118.0, 41.0, 62.0]), np.array([128.0, 40.0, 84.0]), np.array([-92.0, 49.0, -86.0])   # feet of NEEDLE, SAUCER, DOME, CROOK
MA, MB = np.array([92.0, 49.0, -112.0]), np.array([152.0, 47.0, -72.0])             # feet of the two HARP towers
HALL = (66.0, 126.0, -6.0, 30.0, 42.0)            # generator hall: x0, x1, z0, z1, floor
HOLE, HOLE_R = np.array([-44.0, 0.0, -66.0]), 8.5 # the blowhole over the cave's chamber
CAVE = [(-176, 8, -44, 15), (-140, 8, -46, 14.5), (-112, 8, -49, 13), (-82, 8, -54, 13), (-44, 8.5, -66, 14), (-10, 8, -86, 13), (18, 8, -104, 13.5), (44, 8, -124, 15), (66, 8, -146, 17)]   # x, y, z, radius
LAMP_AT = np.array([-206.0, 30.0, -128.0])        # the sea stack that carries the lighthouse
ARCH = np.array([186.0, 0.0, -160.0])             # the rock arch in the south-east
WARM = np.array([0.0, 36.0, 164.0])               # the gate at the head of the viaduct: warm-up
SHIP = np.array([78.0, 0.0, -168.0])              # the gap in the broken relay ship
SEA_BED = -0.35                                   # what you stand on in the shallows


# =============================================================================================== small helpers (from build_multistorey.py)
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


# =============================================================================================== scene
s = mf.Scene(SLUG, title=TITLE, creator=CREATOR, env="moonlit")
s.openness = False                                # vertex alpha is real alpha here (beams, foam, decals)
s.bounds(BX0, BZ0, BX1, BZ1)
MAT, BIN = {}, {}
LAMPS, BEAMS, KEEP = [], [], []                   # lights of the bake; blended sheets; spots kept free of loose props
SHELL = set()                                     # ids of the items the light bake may refine
PADS, STRIKES, ROADS = [], [], []


# =============================================================================================== textures and materials
TEXREV = 1


def _t_moor(size=1024, seed=5, rev=TEXREV, **_):
    """Storm-beaten turf, 14 m a tile: combed tussocks that all lean one way, bare peat, small stones, wet hollows. Neutral, the vertex color paints it."""
    X, Y = nz.grid(size); f = tg.n01(size, 40, 3, seed); m = tg.n01(size, 3, 5, seed + 1, warp=0.6); k = tg.n01(size, 11, 4, seed + 2, warp=0.4)
    bend = nz.tile_fbm(size, 4, 3, seed=seed + 9); comb = 0.5 + 0.28 * nz.fbm2(X * 44 + 1.6 * bend, Y * 11, 3, seed=seed + 3, period=11) + 0.34 * nz.fbm2(X * 176 + 3.0 * bend, Y * 44, 2, seed=seed + 13, period=44)
    tuft = tg.smooth(0.40, 0.70, comb * 0.7 + 0.45 * k); v = 0.34 + 0.30 * tuft + 0.18 * (m - 0.5) + 0.14 * (f - 0.5); a = np.dstack([v * 1.03, v * 1.02, v * 0.90]); h = 0.7 * tuft + 0.2 * f
    peat = tg.smooth(0.62, 0.72, tg.n01(size, 5, 5, seed + 6, warp=0.8)) * (1 - 0.6 * tuft); a = tg.mix(a, np.ones_like(a) * [0.23, 0.19, 0.19] * (0.8 + 0.5 * f)[..., None], peat * 0.85); h = h * (1 - 0.6 * peat)
    d1, _d2, cid = _cells(size, 26, seed + 7); st = tg.smooth(0.20, 0.15, d1) * (nz.rand01(cid, seed=seed + 8) > 0.80) * (peat * 0.8 + 0.35); a = tg.mix(a, np.ones_like(a) * [0.62, 0.60, 0.62] * (0.85 + 0.3 * f)[..., None], st); h = h + 0.5 * st
    wet = tg.smooth(0.60, 0.68, 1 - m + 0.25 * (k - 0.5)) * peat
    for d in (1, 2, 4):                                                       # no grain finer than a few pixels: it would shimmer
        for ax in (0, 1):
            h = 0.5 * h + 0.25 * (np.roll(h, d, ax) + np.roll(h, -d, ax))
    return tg.out(a, h, 0.86 - 0.50 * wet - 0.10 * peat, 0.0, 0.75 + 0.25 * tuft)


def _cells(size, n, seed):
    """Tiling Worley cells: distance to the nearest point (in cell units), to the second one, and the id of the nearest."""
    X, Y = nz.grid(size); u, v = X * n, Y * n; iu, iv = np.floor(u).astype(int), np.floor(v).astype(int); best = np.full((size, size), 9.0); sec = best.copy(); cid = np.zeros((size, size), int)
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            cu, cv = (iu + a) % n, (iv + b) % n; d = np.hypot(iu + a + nz.rand01(cu, cv, seed=seed) - u, iv + b + nz.rand01(cu, cv, seed=seed + 1) - v); c = d < best
            sec = np.where(c, best, np.minimum(sec, d)); cid = np.where(c, cu * n + cv, cid); best = np.minimum(best, d)
    return best, sec, cid


def _t_rock(size=1024, seed=15, rev=TEXREV, **_):
    """Wet slate cliff, 24 m wide and high a tile: tilted beds of uneven thickness, broken faces, slanting cracks, black seeps, lichen."""
    X, Y = nz.grid(size); f = tg.n01(size, 40, 3, seed); m = tg.n01(size, 3, 5, seed + 1, warp=0.6); w = 0.050 * nz.tile_fbm(size, 2, 5, seed=seed + 2) + 0.012 * nz.tile_fbm(size, 11, 4, seed=seed + 12); y = (Y + w) % 1
    r = np.random.default_rng(seed); e = np.sort(np.concatenate([[0.0], np.cumsum(r.uniform(0.25, 2.2, 15))])); e = e / e[-1]; k = np.clip(np.searchsorted(e, y, side="right") - 1, 0, 14); lo, hi = e[k], e[np.minimum(k + 1, 15)]; t = (y - lo) / np.maximum(hi - lo, 1e-6)
    tone = nz.rand01(k, seed=seed + 3); fac = tg.n01(size, 7, 3, seed + 4, warp=1.2); ch = np.floor(fac * 6) / 6; edge = tg.smooth(0.10, 0.0, np.abs((fac * 6) % 1 - 0.5) * -1 + 0.5)                                          # chipped faces of different heights
    crack = tg.smooth(0.90, 0.98, nz.tile_ridged(size, 4, 4, seed=seed + 5)) * tg.smooth(0.42, 0.60, tg.n01(size, 5, 3, seed + 6))
    v = 0.37 * (0.70 + 0.30 * tone + 0.55 * (ch - 0.5) + 0.30 * (m - 0.5) + 0.34 * (f - 0.5)); h = 0.20 + 0.55 * ch + 0.20 * tone + 0.18 * f; gap = np.maximum(tg.smooth(0.09, 0.0, t) * tg.smooth(0.30, 0.62, tg.n01(size, 9, 3, seed + 7)), crack * 0.9); lip = tg.smooth(0.82, 0.97, t) * tg.smooth(0.35, 0.6, m)
    v = v * (1 - 0.60 * gap) * (1 + 0.30 * lip) * (1 - 0.18 * edge); h = h - 0.5 * gap; a = np.dstack([v * (0.95 + 0.12 * tone), v * 0.97, v * (1.18 - 0.14 * tone)]); run = np.repeat(tg.n01(size, 30, 3, seed + 8)[:1], size, 0); seep = tg.smooth(0.55, 0.80, run * 0.72 + 0.44 * m)
    a = tg.mix(a, a * [0.40, 0.42, 0.50], seep * 0.85); li = tg.smooth(0.64, 0.74, tg.n01(size, 18, 4, seed + 10, warp=0.5)) * tg.smooth(0.48, 0.68, tg.n01(size, 3, 3, seed + 11)); a = tg.mix(a, np.ones_like(a) * [0.60, 0.56, 0.38], li * 0.55 * (1 - seep))
    for d in (1, 2):
        for ax in (0, 1):
            h = 0.5 * h + 0.25 * (np.roll(h, d, ax) + np.roll(h, -d, ax))
    return tg.out(a, h, 0.70 - 0.42 * seep - 0.10 * gap, 0.0, 1 - 0.45 * gap)


def _t_path(size=512, seed=25, rev=TEXREV, **_):
    """Gravel and mud track, 7 m a tile: two wet ruts, small stones, foil and broken tape."""
    X, Y = nz.grid(size); f = tg.n01(size, 40, 3, seed); m = tg.n01(size, 3, 5, seed + 1, warp=0.5); d1, d2, cid = _cells(size, 52, seed + 2); q = nz.rand01(cid, seed=seed + 3); st = tg.smooth(0.44, 0.26, d1 + 0.12 * (f - 0.5)) * (q > 0.35)
    v = 0.36 + 0.20 * (m - 0.5) + 0.14 * (f - 0.5) + st * (0.10 * q); a = np.dstack([v * 1.03, v * 0.98, v * 0.95]); wet = tg.smooth(0.56, 0.66, tg.n01(size, 4, 5, seed + 5, warp=0.6)); a *= (1 - 0.42 * wet)[..., None]
    h = 0.6 * st + 0.3 * f - 0.4 * wet * st
    for d in (1, 2):
        for ax in (0, 1):
            h = 0.5 * h + 0.25 * (np.roll(h, d, ax) + np.roll(h, -d, ax))
    return tg.out(a, h, 0.80 - 0.60 * wet, 0.0, 1 - 0.25 * (1 - st))


def _t_sea(size=1024, seed=35, rev=TEXREV, **_):
    """Black storm water: short steep waves that all run one way, broken white along some crests, foam rags torn downwind. The vertex color decides how bright it is."""
    X, Y = nz.grid(size); w1 = nz.tile_fbm(size, 3, 4, seed=seed); m = tg.n01(size, 3, 5, seed + 2, warp=0.6); f = tg.n01(size, 48, 3, seed + 3); g = tg.n01(size, 22, 4, seed + 5, warp=0.6)
    ph = Y * 9 + 0.9 * w1 + 0.45 * nz.tile_fbm(size, 7, 3, seed=seed + 1); c1 = (ph % 1); wave = tg.smooth(0.0, 0.72, c1) * tg.smooth(1.0, 0.80, c1); fine = tg.n01(size, 26, 3, seed + 8, warp=0.8)
    cap = tg.smooth(0.60, 0.76, c1) * tg.smooth(1.0, 0.82, c1) * tg.smooth(0.60, 0.74, tg.n01(size, 7, 3, seed + 6)) * tg.smooth(0.30, 0.62, g); rag = tg.smooth(0.60, 0.78, m) * tg.smooth(0.52, 0.72, g) * tg.smooth(0.35, 0.6, f) * 0.75; foam = np.clip(np.maximum(cap, rag) * (0.6 + 0.7 * f), 0, 1)
    v = 0.095 + 0.085 * wave + 0.05 * (fine - 0.5) + 0.05 * (m - 0.5); a = np.dstack([v * 0.76, v * 1.00, v * 1.34]); a = tg.mix(a, np.ones_like(a) * [0.74, 0.79, 0.88], foam * 0.9)
    return tg.out(a, 0.7 * wave + 0.3 * fine + 0.2 * foam, 0.17 + 0.6 * foam, 0.0, 1.0)


def _soot(size, seed, amount=0.5):
    big = nz.tile_fbm(size, 2, 4, seed=seed, warp=0.6) * 0.5 + 0.5; lick = nz.tile_fbm(size, 6, 3, seed=seed + 5) * 0.5 + 0.5
    return tg.smooth(1 - amount, 1.25 - amount * 0.5, big * 0.75 + lick * 0.35)


def _t_conc(size=512, seed=7, rev=TEXREV, **_):
    """Weathered bunker concrete, 6 m a tile: board marks, joints, rain runs, moss at the joints, rust from the bars."""
    X, Y = nz.grid(size); f = tg.n01(size, 40, 3, seed); m = tg.n01(size, 3, 5, seed + 1, warp=0.5); n = 20
    b = nz.rand01(np.floor(Y * n).astype(np.int64), np.floor(X * 2 + 0.5 * (np.floor(Y * n) % 2)).astype(np.int64), seed=seed); grain = nz.fbm2(X * 6, Y * 90, 3, seed=seed + 2, period=6) * 0.5 + 0.5
    v = 0.56 * (0.82 + 0.20 * m + 0.10 * f + 0.12 * (b - 0.5) + 0.08 * (grain - 0.5)); e = np.abs((Y * n) % 1 - 0.5); v = v * (1 - 0.14 * tg.smooth(0.42, 0.49, e)); h = 0.4 * b + 0.3 * grain; j = tg.smooth(0.490, 0.497, np.maximum(np.abs((X * 2) % 1 - 0.5), np.abs((Y * 2) % 1 - 0.5))); v = v * (1 - 0.45 * j); h = h - 0.8 * j
    a = np.dstack([v * 1.0, v * 0.99, v * 0.98]); run = np.repeat(tg.n01(size, 28, 3, seed + 4)[:1], size, 0); down = (Y * 2) % 1; dark = tg.smooth(0.50, 0.78, run * 0.75 + 0.35 * m) * (1 - 0.45 * down); a = tg.mix(a, a * [0.40, 0.41, 0.46], dark * 0.85)
    moss = tg.smooth(0.52, 0.72, tg.n01(size, 7, 4, seed + 6)) * tg.smooth(0.30, 0.0, down); a = tg.mix(a, np.ones_like(a) * [0.30, 0.34, 0.20], moss * 0.55); rust = tg.smooth(0.78, 0.88, np.roll(run, 211, 1)) * tg.smooth(0.9, 0.0, down) * tg.smooth(0.5, 0.7, tg.n01(size, 4, 3, seed + 8)); a = tg.mix(a, np.ones_like(a) * [0.46, 0.24, 0.12], rust * 0.75)
    return tg.out(a, h, 0.80 - 0.34 * dark, 0.0, 1 - 0.3 * j)


def _t_iron(size=512, seed=22, rev=TEXREV, **_):
    """Painted steel by the sea, light grey so vertex tints color it: chips, rust streaks, seams every half tile."""
    d = tg.painted_metal(size, seed, color="#cac6c1", metal_color="#8a8680", wear=0.36, panels=2, roughness=0.42); rust = tg.smooth(0.56, 0.74, tg.n01(size, 5, 5, seed + 4, warp=0.7)); run = np.repeat(tg.n01(size, 24, 3, seed + 14)[:1], size, 0)
    rust = np.maximum(rust, tg.smooth(0.70, 0.86, run) * 0.7); a = tg.mix(d["albedo"], tg.ramp(tg.n01(size, 16, 3, seed + 5), [(0, "#3a1e12"), (1, "#8c4a24")]), rust * 0.72); a = tg.mix(a, np.ones_like(a) * [0.12, 0.11, 0.12], _soot(size, seed + 6, 0.36) * 0.5)
    d["albedo"] = a; d["metal"] = d["metal"] * 0.4 * (1 - rust); d["rough"] = np.clip(d["rough"] + 0.3 * rust, 0, 1)
    return d


def _t_ply(size=512, seed=3, rev=TEXREV, **_):
    d = tg.wood_planks(size, seed, color="#9d8268", dark="#5d4738", planks=8, gap=0.010); m = tg.n01(size, 4, 5, seed + 5, warp=0.6); a = d["albedo"] * (0.68 + 0.48 * m)[..., None]
    a = tg.mix(a, np.ones_like(a) * [0.20, 0.18, 0.19], tg.smooth(0.62, 0.84, tg.n01(size, 3, 4, seed + 6)) * 0.7); return tg.out(a, d["height"], 0.60 + 0.2 * m, 0.0, d["ao"])


def _t_cloth(size=256, seed=12, rev=TEXREV, **_):
    X, Y = nz.grid(size); fold = 0.5 + 0.5 * np.sin(2 * np.pi * (X * 5 + 0.16 * nz.tile_fbm(size, 2, 3, seed=seed))); w = tg.n01(size, 3, 4, seed + 2); v = 0.58 + 0.34 * fold + 0.10 * (w - 0.5); a = np.dstack([v, v * 0.985, v * 0.97])
    return tg.out(tg.mix(a, a * 0.55, tg.smooth(0.62, 0.8, tg.n01(size, 4, 4, seed + 3)) * 0.5), fold, 0.9, 0.0, 1.0)


def _t_grate(size=256, seed=14, rev=TEXREV, **_):
    X, Y = nz.grid(size); u, v = np.abs((X * 8) % 1 - 0.5), np.abs((Y * 4) % 1 - 0.5); bar = (u > 0.36) | (v > 0.42); n = tg.n01(size, 6, 4, seed); a = tg.ramp(n, [(0, "#4a4648"), (0.6, "#7d7878"), (1, "#8f5a38")])
    return tg.out(a, None, 0.6, 0.0, 1.0, alpha=bar * 1.0)


def _t_brick(size=512, seed=9, rev=TEXREV, **_):
    d = tg.brick(size, seed, color="#6a4038", color2="#8f5a4c", mortar="#6d6660", rows=22, cols=8, soot=0.0); m = tg.n01(size, 3, 5, seed + 2); lime = tg.smooth(0.62, 0.8, tg.n01(size, 5, 4, seed + 3, warp=0.7)); a = d["albedo"] * (0.82 + 0.34 * m)[..., None]
    a = tg.mix(a, np.ones_like(a) * [0.62, 0.58, 0.55], lime * 0.35); a = tg.mix(a, np.ones_like(a) * [0.14, 0.12, 0.125], _soot(size, seed + 4, 0.42) * 0.35); d["albedo"] = np.clip(a * 1.15, 0, 1)
    return d


def _t_roof(size=512, seed=44, rev=TEXREV, **_):
    """Corrugated sheet, 5 m a tile: ribs, overlapping rows, rust along the overlaps."""
    X, Y = nz.grid(size); rib = 0.5 + 0.5 * np.cos(2 * np.pi * X * 16); row = (Y * 2) % 1; m = tg.n01(size, 3, 5, seed, warp=0.5); f = tg.n01(size, 30, 3, seed + 1); sh = nz.rand01(np.floor(X * 4).astype(int), np.floor(Y * 2).astype(int), seed=seed + 2)
    v = 0.55 * (0.66 + 0.34 * rib) * (0.80 + 0.22 * m + 0.20 * (sh - 0.5)); a = np.dstack([v, v, v * 1.03]); lap = tg.smooth(0.05, 0.0, row); a *= (1 - 0.5 * lap)[..., None]; rust = tg.smooth(0.50, 0.80, m * 0.6 + 0.5 * tg.smooth(0.45, 0.0, row) + 0.3 * (f - 0.5)); a = tg.mix(a, tg.ramp(f, [(0, "#4a2414"), (1, "#a5582c")]) * (0.7 + 0.3 * rib)[..., None], rust * 0.8)
    return tg.out(a, rib * 0.6 + 0.3 * (row < 0.04), 0.5 + 0.35 * rust, 0.0, 0.8 + 0.2 * rib)


def _halftone(size, n, val, ang=0.5):
    X, Y = nz.grid(size); u, v = (X * math.cos(ang) + Y * math.sin(ang)) * n, (-X * math.sin(ang) + Y * math.cos(ang)) * n
    return np.hypot(u % 1 - 0.5, v % 1 - 0.5) < 0.62 * np.sqrt(np.clip(val, 0, 1))


BOLT = [(0.60, 0.03), (0.20, 0.56), (0.46, 0.56), (0.36, 0.97), (0.82, 0.38), (0.55, 0.38)]


def _skull(d, S, x, y, r, bone, ink, phones=None, w=0.016):
    """A skull that wears headphones. Center (x, y), head radius r, everything in picture units."""
    Q = lambda q: [(S * (x + r * a), S * (y + r * b)) for a, b in q]; E = lambda a, b, p, c, q=None: d.ellipse([S * (x + r * (a - p)), S * (y + r * (b - (q or p))), S * (x + r * (a + p)), S * (y + r * (b + (q or p)))], fill=c)   # noqa: E731
    if phones:
        d.arc([S * (x - 1.28 * r), S * (y - 1.42 * r), S * (x + 1.28 * r), S * (y + 1.1 * r)], 180, 360, fill=ink, width=int(S * r * 0.34)); d.arc([S * (x - 1.22 * r), S * (y - 1.36 * r), S * (x + 1.22 * r), S * (y + 1.04 * r)], 182, 358, fill=phones, width=int(S * r * 0.20))
    head = [(1.0 * math.cos(t), -0.12 + 0.98 * math.sin(t)) for t in np.linspace(math.radians(150), math.radians(390), 26)]; jaw = [(0.62, 0.62), (0.56, 1.16), (0.30, 1.28), (-0.30, 1.28), (-0.56, 1.16), (-0.62, 0.62)]
    d.polygon(Q(head + jaw), fill=bone); d.line(Q(head + jaw + [head[0], head[1]]), fill=ink, width=int(S * w), joint="curve"); E(-0.42, 0.02, 0.27, ink, 0.31); E(0.42, 0.02, 0.27, ink, 0.31); d.polygon(Q([(0, 0.30), (0.15, 0.62), (-0.15, 0.62)]), fill=ink)
    for a in (-0.36, -0.12, 0.12, 0.36):
        d.line(Q([(a, 0.84), (a, 1.24)]), fill=ink, width=max(1, int(S * w * 0.8)))
    d.line(Q([(-0.58, 0.84), (0.58, 0.84)]), fill=ink, width=max(1, int(S * w * 0.7)))
    if phones:
        for a in (-1.18, 1.18):
            E(a, 0.06, 0.34, ink, 0.50); E(a, 0.06, 0.24, phones, 0.38)


def _t_mural(size=1024, seed=30, rev=TEXREV, **_):
    """Four painted walls, 2 x 2: the skull on the air, the ear of the storm (an eye in a dish), the fist with the bolt, the arms from the sea. No words."""
    from PIL import Image, ImageDraw
    W = size // 2; S = W * 2; out_ = np.zeros((size, size, 3)); ink = (16, 13, 20)
    for k in range(4):
        bg = ["#5a37c4", "#f2cf22", "#14202e", "#d9d2c2"][k]; im = Image.new("RGB", (S, S), bg); d = ImageDraw.Draw(im); P_ = lambda q: [(S * a, S * b) for a, b in q]                                        # noqa: E731
        E = lambda x, y, r, c, o=0, ry=None: d.ellipse([S * (x - r), S * (y - (ry or r)), S * (x + r), S * (y + (ry or r))], fill=c, outline=ink if o else None, width=int(S * o))                       # noqa: E731
        G_ = lambda q, c, o=0.014: (d.polygon(P_(q), fill=c), d.line(P_(list(q) + [q[0], q[1]]), fill=ink, width=int(S * o), joint="curve"))                                                          # noqa: E731
        if k == 0:
            for q in range(7, 0, -1):
                E(0.5, 0.52, 0.10 * q, "#f7dc1c" if q % 2 else "#5a37c4")
            _skull(d, S, 0.5, 0.47, 0.255, "#efe7d4", ink, "#ff2f3c", 0.018)
        elif k == 1:
            for q in range(18):
                a0 = 2 * math.pi * q / 18
                if q % 2:
                    d.polygon(P_([(0.5, 0.44), (0.5 + math.cos(a0), 0.44 + math.sin(a0)), (0.5 + math.cos(a0 + 0.349), 0.44 + math.sin(a0 + 0.349))]), fill="#e0561f")
            G_([(0.40, 0.70), (0.60, 0.70), (0.74, 1.02), (0.26, 1.02)], "#14202e", 0.016); G_([(0.10, 0.30)] + [(0.5 + 0.42 * math.cos(t), 0.36 + 0.40 * math.sin(t)) for t in np.linspace(math.pi * 1.04, -0.12, 20)][0:20], "#efe7d4", 0.018); E(0.5, 0.34, 0.41, "#8f7be8", 0.016, 0.135)
            E(0.5, 0.34, 0.26, "#efe7d4", 0.013, 0.10); E(0.5, 0.34, 0.085, "#ff2f3c", 0.010); E(0.5, 0.34, 0.038, ink)
        elif k == 2:
            for q in range(26):
                x = (0.04 + 0.07 * q) % 1.1; d.line(P_([(x, (0.13 * q) % 0.9), (x - 0.05, (0.13 * q) % 0.9 + 0.16)]), fill="#2f5f86", width=int(S * 0.010))
            G_([(a * 1.15 - 0.09, b * 1.10 - 0.05) for a, b in BOLT], "#f7dc1c", 0.020); G_([(0.36, 0.66), (0.66, 0.66), (0.70, 1.03), (0.32, 1.03)], "#8f7be8", 0.016)
            for q in range(4):
                G_([(0.30 + 0.105 * q, 0.44), (0.395 + 0.105 * q, 0.44), (0.40 + 0.105 * q, 0.62), (0.30 + 0.105 * q, 0.62)], "#efe7d4", 0.014)
            G_([(0.27, 0.58), (0.60, 0.555), (0.64, 0.62), (0.58, 0.68), (0.30, 0.71)], "#efe7d4", 0.014)
        else:
            for q, (x, lean, h) in enumerate(((0.16, 0.5, 0.62), (0.36, -0.4, 0.80), (0.60, 0.5, 0.74), (0.84, -0.6, 0.58))):
                t = np.linspace(0, 1, 30); cx = x + lean * 0.16 * np.sin(t * 3.6) + lean * 0.10 * t; cy = 1.0 - h * t + 0.10 * np.sin(t * 5) * t; r = 0.075 * (1 - t) + 0.012; g = np.stack([cx, cy], 1); dd = np.gradient(g, axis=0); dd /= np.linalg.norm(dd, axis=1, keepdims=True); nn = np.stack([-dd[:, 1], dd[:, 0]], 1)
                G_([tuple(v) for v in np.concatenate([g + nn * r[:, None], (g - nn * r[:, None])[::-1]])], ["#ff2f3c", "#5a37c4", "#ff2f3c", "#5a37c4"][q], 0.014)
                for i in range(2, 27, 3):
                    E(*(g[i] + nn[i] * r[i] * 0.45), r[i] * 0.34, "#efe7d4", 0.005)
            G_([(0.0, 0.93), (0.12, 0.86), (0.25, 0.92), (0.38, 0.85), (0.50, 0.92), (0.63, 0.85), (0.76, 0.92), (0.88, 0.86), (1.0, 0.93), (1.0, 1.05), (0.0, 1.05)], "#14202e", 0.014)
        a = np.asarray(im.resize((W, W), Image.LANCZOS), np.float64) / 255.0; m = tg.n01(W, 4, 5, seed + k); f = tg.n01(W, 60, 2, seed + k + 9); X, Y = nz.grid(W)
        dots = _halftone(W, 60, 0.40 * tg.smooth(0.25, 1.0, Y) * (0.6 + 0.8 * m)); a = np.where(dots[..., None], a * 0.62, a); a = a * (0.82 + 0.26 * m + 0.10 * f)[..., None]
        run = np.repeat(tg.n01(W, 26, 3, seed + 40 + k)[:1], W, 0); a = tg.mix(a, a * 0.5, tg.smooth(0.60, 0.85, run) * 0.5); chip = tg.smooth(0.69, 0.75, tg.n01(W, 10, 5, seed + 50 + k, warp=0.5)); a = tg.mix(a, np.ones_like(a) * [0.40, 0.39, 0.42] * (0.8 + 0.4 * f)[..., None], chip * 0.85)
        out_[(k // 2) * W:(k // 2 + 1) * W, (k % 2) * W:(k % 2 + 1) * W] = a
    return tg.out(out_, None, 0.85)


DECAL = dict(p_bolt=0, p_skull=1, p_mast=2, p_wave=3, p_eye=4, p_fist=5, p_crow=6, p_horn=7, bolt=8, waves=9, skull=10, crown=11, arrows=12, blob=13, stain=14, scorch=15)


def _t_decal(size=1024, seed=40, rev=TEXREV, **_):
    """4 x 4 atlas: eight gig posters without a word, sprayed marks (bolt, radio rings, skull, crown), worn chevrons, a tag of plain shapes, damp and burn marks."""
    from PIL import Image, ImageDraw, ImageFilter
    cell = size // 4; S = cell * 3; alb = np.zeros((size, size, 3)); alpha = np.zeros((size, size)); r = np.random.default_rng(seed); ink, bone, yel, vio, red, cya = "#141017", "#e9e0cc", "#f7dc1c", "#7a4fe0", "#ff2f3c", "#22c8ea"
    for k in range(16):
        ro, co = divmod(k, 4); sl = (slice(ro * cell, (ro + 1) * cell), slice(co * cell, (co + 1) * cell)); yy, xx = np.mgrid[0:cell, 0:cell] / float(cell); n1 = tg.n01(cell, 6, 4, seed + 7 * k); n2 = tg.n01(cell, 40, 2, seed + 7 * k + 1); P_ = lambda q: [(S * a, S * b) for a, b in q]   # noqa: E731
        if k < 8:
            im = Image.new("RGB", (S, S), [vio, ink, bone, ink, cya, red, yel, bone][k]); d = ImageDraw.Draw(im); E = lambda x, y, q, c, ry=None: d.ellipse([S * (x - q), S * (y - (ry or q)), S * (x + q), S * (y + (ry or q))], fill=c)   # noqa: E731
            burst = lambda c, n, x=0.5, y=0.5: [d.polygon(P_([(x, y), (x + 1.5 * math.cos(2 * math.pi * q / n), y + 1.5 * math.sin(2 * math.pi * q / n)), (x + 1.5 * math.cos(2 * math.pi * (q + 0.5) / n), y + 1.5 * math.sin(2 * math.pi * (q + 0.5) / n))]), fill=c) for q in range(n)]   # noqa: E731
            if k == 0:
                burst(ink, 11, 0.5, 0.45); d.polygon(P_(BOLT), fill=yel)
            elif k == 1:
                burst(red, 14, 0.5, 0.45); _skull(d, S, 0.5, 0.44, 0.27, bone, ink, yel, 0.022)
            elif k == 2:
                for q in range(5):
                    E(0.5, 0.20, 0.62 - 0.12 * q, vio if q % 2 else bone)
                for q in (-1, 1):
                    d.line(P_([(0.5, 0.18), (0.5 + 0.26 * q, 1.0)]), fill=ink, width=int(S * 0.045))
                for q in range(6):
                    y0, y1 = 0.30 + 0.12 * q, 0.42 + 0.12 * q; w0, w1 = 0.26 * (y0 - 0.18) / 0.82, 0.26 * (y1 - 0.18) / 0.82; d.line(P_([(0.5 - w0, y0), (0.5 + w1, y1), (0.5 - w1, y1), (0.5 + w0, y0)]), fill=ink, width=int(S * 0.022))
                E(0.5, 0.17, 0.06, red)
            elif k == 3:
                E(0.70, 0.26, 0.17, yel); d.polygon(P_([(0, 1), (0, 0.62), (0.14, 0.38), (0.34, 0.24), (0.56, 0.26), (0.66, 0.38), (0.62, 0.50), (0.54, 0.42), (0.44, 0.44), (0.42, 0.58), (0.54, 0.74), (0.78, 0.80), (1, 0.72), (1, 1)]), fill=cya)
                for q in range(3):
                    d.line(P_([(0.02 + 0.09 * q, 0.98), (0.08 + 0.09 * q, 0.66 - 0.02 * q), (0.24 + 0.07 * q, 0.42 + 0.06 * q)]), fill=ink, width=int(S * 0.03), joint="curve")
            elif k == 4:
                burst(ink, 16); d.polygon(P_([(0.06, 0.5), (0.28, 0.28), (0.5, 0.21), (0.72, 0.28), (0.94, 0.5), (0.72, 0.72), (0.5, 0.79), (0.28, 0.72)]), fill=bone); E(0.5, 0.5, 0.20, red); E(0.5, 0.5, 0.09, ink)
            elif k == 5:
                burst(ink, 12, 0.5, 0.95); d.rounded_rectangle([S * 0.36, S * 0.50, S * 0.66, S * 1.05], radius=S * 0.04, fill=ink); d.rounded_rectangle([S * 0.26, S * 0.24, S * 0.74, S * 0.60], radius=S * 0.08, fill=ink)
                for q in range(4):
                    d.rounded_rectangle([S * (0.28 + 0.113 * q), S * 0.20, S * (0.375 + 0.113 * q), S * 0.44], radius=S * 0.04, fill=bone, outline=ink, width=int(S * 0.018))
                d.rounded_rectangle([S * 0.24, S * 0.44, S * 0.60, S * 0.54], radius=S * 0.05, fill=bone, outline=ink, width=int(S * 0.018))
            elif k == 6:                                                    # a crow on a wire
                burst("#e8b514", 9, 0.2, 0.1); d.line(P_([(0, 0.74), (1, 0.66)]), fill=ink, width=int(S * 0.03)); d.polygon(P_([(0.18, 0.86), (0.30, 0.56), (0.46, 0.36), (0.60, 0.24), (0.74, 0.22), (0.95, 0.30), (0.76, 0.36), (0.72, 0.54), (0.58, 0.68), (0.40, 0.72)]), fill=ink); E(0.70, 0.285, 0.024, red)
            else:                                                           # a horn speaker that shouts
                d.polygon(P_([(0.10, 0.42), (0.30, 0.42), (0.30, 0.60), (0.10, 0.60)]), fill=ink); d.polygon(P_([(0.30, 0.42), (0.62, 0.18), (0.62, 0.84), (0.30, 0.60)]), fill=red); E(0.62, 0.51, 0.09, ink, 0.33)
                for (a, b, c, e) in ((0.76, 0.30, 0.94, 0.16), (0.78, 0.51, 0.97, 0.51), (0.76, 0.72, 0.94, 0.86)):
                    d.line(P_([(a, b), (c, e)]), fill=ink, width=int(S * 0.05))
            a = np.asarray(im.resize((cell, cell), Image.LANCZOS), np.float64) / 255.0; a *= (0.74 + 0.34 * n1 + 0.10 * n2)[..., None]; dots = _halftone(cell, 34, 0.30 * n1); a = np.where(dots[..., None], a * 0.72, a)
            crease = (np.abs(xx - 0.5) < 0.006) | (np.abs(yy - 0.5) < 0.006); a[crease] = a[crease] * 0.7 + 0.25; edge = np.minimum(np.minimum(xx, 1 - xx), np.minimum(yy, 1 - yy)); tear = edge - 0.010 - 0.12 * np.clip(n1 - 0.55, 0, 1) - 0.40 * np.clip(n1 - 0.58, 0, 1) * (yy > 0.6)
            a = tg.mix(a, np.ones_like(a) * [0.78, 0.76, 0.72], (1 - tg.smooth(0.0, 0.022, tear)) * 0.8); alb[sl] = a; alpha[sl] = tg.smooth(-0.004, 0.004, tear); continue
        im = Image.new("L", (S, S), 0); d = ImageDraw.Draw(im); w = int(S * 0.055); E = lambda x, y, q, c=255: d.ellipse([S * (x - q), S * (y - q), S * (x + q), S * (y + q)], fill=c); col, sprayed = yel, True   # noqa: E731
        if k == 8:
            d.polygon(P_(BOLT), fill=255)
        elif k == 9:                                                        # a mast that sends: a dot, a foot and broken rings
            col = cya; E(0.5, 0.42, 0.07); d.polygon(P_([(0.5, 0.50), (0.60, 0.94), (0.40, 0.94)]), fill=255)
            for q in (0.17, 0.27, 0.37):
                for a0 in (-48, 132):
                    d.arc([S * (0.5 - q), S * (0.42 - q), S * (0.5 + q), S * (0.42 + q)], a0, a0 + 96, fill=255, width=w)
        elif k == 10:
            col = bone; _skull(d, S, 0.5, 0.44, 0.27, 255, 0, 255, 0.022)
        elif k == 11:
            col = red; d.line(P_([(0.14, 0.76), (0.12, 0.30), (0.34, 0.52), (0.5, 0.18), (0.66, 0.52), (0.88, 0.30), (0.86, 0.76), (0.14, 0.76)]), fill=255, width=int(S * 0.065), joint="curve")
        elif k == 12:
            col = bone; sprayed = False
            for y in (0.10, 0.40, 0.70):
                d.polygon(P_([(0.5, y), (0.86, y + 0.20), (0.86, y + 0.31), (0.5, y + 0.11), (0.14, y + 0.31), (0.14, y + 0.20)]), fill=255)
        elif k == 13:                                                       # fat sprayed shapes, two colors, black line: a tag that says nothing
            col_ = Image.new("RGB", (S, S), vio); dc = ImageDraw.Draw(col_); sh = [[(0.05, 0.60), (0.10, 0.28), (0.26, 0.22), (0.32, 0.45), (0.22, 0.52), (0.34, 0.70), (0.14, 0.78)], [(0.33, 0.30), (0.50, 0.18), (0.60, 0.36), (0.50, 0.50), (0.62, 0.70), (0.42, 0.80), (0.36, 0.58)], [(0.60, 0.24), (0.78, 0.20), (0.74, 0.40), (0.94, 0.36), (0.96, 0.66), (0.78, 0.80), (0.66, 0.66), (0.70, 0.52)]]
            for q, p in enumerate(sh):
                d.polygon(P_(p), fill=255); d.line(P_(p + [p[0], p[1]]), fill=255, width=int(S * 0.09), joint="curve"); dc.line(P_(p + [p[0], p[1]]), fill=ink, width=int(S * 0.09), joint="curve"); dc.polygon(P_(p), fill=[vio, yel, vio][q]); dc.line(P_([p[1], p[2]]), fill="#f4efe0", width=int(S * 0.02))
            a = np.asarray(im.filter(ImageFilter.GaussianBlur(S * 0.004)).resize((cell, cell), Image.LANCZOS), np.float64) / 255.0; alb[sl] = np.asarray(col_.resize((cell, cell), Image.LANCZOS), np.float64) / 255.0 * (0.80 + 0.3 * n1)[..., None]; alpha[sl] = a * (0.75 + 0.4 * n2); continue
        elif k == 14:
            rr = np.hypot(xx - 0.5, yy - 0.5) + 0.20 * (n1 - 0.5); alb[sl] = np.array([0.055, 0.050, 0.070]); alpha[sl] = np.clip((0.42 - rr) * 7 + 0.4 * (n2 - 0.5), 0, 1) * (np.minimum(np.minimum(xx, 1 - xx), np.minimum(yy, 1 - yy)) > 0.01); continue
        else:                                                               # where lightning struck: forked burns round a black heart
            for q in range(13):
                a0 = 2 * math.pi * q / 13 + r.uniform(-0.15, 0.15); p = [(0.5, 0.5)]; L = r.uniform(0.26, 0.46)
                for t in (0.35, 0.65, 1.0):
                    p.append((0.5 + L * t * math.cos(a0 + r.uniform(-0.22, 0.22)), 0.5 + L * t * math.sin(a0 + r.uniform(-0.22, 0.22))))
                d.line(P_(p), fill=255, width=int(S * r.uniform(0.012, 0.028)), joint="curve"); e = a0 + r.choice([-0.6, 0.6]); d.line(P_([p[2], (p[2][0] + 0.12 * math.cos(e), p[2][1] + 0.12 * math.sin(e))]), fill=255, width=int(S * 0.012))
            E(0.5, 0.5, 0.13); col, sprayed = "#0e0c12", False
        a = np.asarray(im.filter(ImageFilter.GaussianBlur(S * (0.006 if sprayed else 0.003))).resize((cell, cell), Image.LANCZOS), np.float64) / 255.0
        if sprayed:                                                         # drips
            for _i in range(9):
                cx = int(r.integers(int(cell * 0.12), int(cell * 0.88))); hit = np.flatnonzero(a[:, cx] > 0.6)
                if len(hit):
                    y0 = hit[-1]; y1 = min(cell - 6, y0 + int(cell * r.uniform(0.05, 0.20))); a[y0:y1, cx:cx + 3] = 1.0
        a = np.clip(a * ((0.80 + 0.45 * n1) if sprayed else (0.45 + 0.95 * n1 * n2 * 2.2) if k == 12 else 1.0), 0, 1); a *= np.clip(np.minimum(np.minimum(xx, 1 - xx), np.minimum(yy, 1 - yy)) / 0.02, 0, 1); alb[sl] = tg.rgb(col) * (0.82 + 0.3 * n1)[..., None]; alpha[sl] = a
    return tg.out(alb, alpha * 0.2, 0.75, 0.0, 1.0, alpha=alpha)


CUSTOM = {"rl_moor": _t_moor, "rl_rock": _t_rock, "rl_path": _t_path, "rl_sea": _t_sea, "rl_conc": _t_conc, "rl_iron": _t_iron, "rl_ply": _t_ply, "rl_cloth": _t_cloth, "rl_grate": _t_grate, "rl_brick": _t_brick, "rl_roof": _t_roof, "rl_mural": _t_mural, "rl_decal": _t_decal}
tg.GENERATORS.update(CUSTOM)


def custom_mat(name, gen, tile, size=512, params=None, **kw):
    src = inspect.getsource(CUSTOM[gen]) + (inspect.getsource(_cells) if gen in ("rl_moor", "rl_path") else "") + (inspect.getsource(_skull) if gen in ("rl_mural", "rl_decal") else "") + (inspect.getsource(_soot) if gen in ("rl_iron", "rl_brick") else "")
    p = {"code": hashlib.sha1(src.encode()).hexdigest()[:10]}
    p.update(params or {})
    return mf.Material(name, gen=gen, params=p, tile=tile, size=size, **kw)


MAT.update(
    moor=custom_mat("moor_grass", "rl_moor", 11.0, size=1024, bump=0.5, normal=0.45),
    rock=custom_mat("cliff_slate_stone", "rl_rock", 24.0, size=1024, bump=0.8, normal=0.7),
    path=custom_mat("track_mud_dirt", "rl_path", 7.0, bump=0.5, normal=0.20),
    sea=custom_mat("storm_sea_water", "rl_sea", 46.0, size=1024, bump=0.8, normal=0.55),
    conc=custom_mat("bunker_concrete", "rl_conc", 6.0, bump=0.6, normal=0.6),
    iron=custom_mat("painted_iron_metal", "rl_iron", 3.0, bump=0.6, normal=0.5),
    roof=custom_mat("sheet_roof_metal", "rl_roof", 5.0, normal=0.0, cull="off"),
    brick=custom_mat("brick_soot", "rl_brick", 4.5, normal=0.0),
    ply=custom_mat("boards_wood", "rl_ply", 3.2, normal=0.0),
    cloth=custom_mat("cloth_fabric", "rl_cloth", 2.4, size=256, normal=0.0, cull="off"),
    grate=custom_mat("steel_grate_metal", "rl_grate", 1.6, size=256, normal=0.0, cull="off", transparency="cutout", alpha_cutoff=0.5),
    mural=custom_mat("mural_paint_concrete", "rl_mural", 1.0, size=1024, normal=0.0, cull="off"),
    decal=custom_mat("spray_paper_decal", "rl_decal", 1.0, size=1024, normal=0.0, transparency="cutout", alpha_cutoff=0.45),
    paint=mf.Material("gloss_paint_metal", tint="#ffffff", roughness=0.30, metallic=0.0),
    leaf=mf.Material("pine_needles_grass", tint="#ffffff", roughness=0.92, metallic=0.0, cull="off"),
    glass=mf.Material("dark_glass", tint="#12162a", roughness=0.08, metallic=0.0),
    glow=mf.Material("lamp_glow", unshaded=True, cull="off"),
    beam=mf.Material("light_beam_air", unshaded=True, cull="off", transparency="blend"),
    water=mf.Material("puddle_water", tint="#141726", roughness=0.10, metallic=0.0),
)
s.pad_mat = MAT["iron"]
FLATMATS = ("roof", "brick", "ply", "cloth", "grate", "mural", "decal")       # no roughness, metal or occlusion maps: texture memory saved
HALFMAPS = ("moor", "rock", "sea")                # normal and roughness maps of the 1024 px sets are kept at 512


def trim_textures(out):
    from PIL import Image
    mp = os.path.join(out, "map.json"); man = json.load(open(mp)); drop = set()
    for r in man["materials"]:
        if r["name"] in [MAT[q].name for q in FLATMATS]:
            for k in ("roughnessMap", "metallicMap", "occlusionMap"):
                drop.add(r.get(k, "")); r[k] = ""
            r["roughness"] = 0.80; r["metallic"] = 0.0
        if r["name"] in [MAT[q].name for q in HALFMAPS]:
            for k in ("roughnessMap", "normal"):
                if r.get(k):
                    p = os.path.join(out, r[k]); im = Image.open(p)
                    if im.width > 512:
                        im.resize((512, 512), Image.BOX).save(p)
        if r["name"] == MAT["decal"].name:                                    # paper and spray paint need no more than 32 shades a channel
            p = os.path.join(out, r["color"]); a = np.asarray(Image.open(p).convert("RGBA")).astype(int); q = np.minimum((a + 4) // 8 * 8, 255); q[a[..., 3] < 8, :3] = 0; Image.fromarray(np.uint8(q), "RGBA").save(p, optimize=True)
    json.dump(man, open(mp, "w"), separators=(",", ":"))
    for f in drop - {""}:
        os.remove(os.path.join(out, f))


# =============================================================================================== small kit (from build_multistorey.py)
AMBER, HOT, SODIUM, YELLOW, MAGENTA, RED, PLANKTON, CYAN, VIOLET, WHITE = ("#ffb84a", "#ffe2a8", "#ff9a36", "#ffe21e", "#ff2e97", "#ff2a22", "#22f0c8", "#38c8ff", "#9a62ff", "#e6ecff")
DEADBULB, BLACK, STEEL, RUSTY, BONE = (0.24, 0.24, 0.27), (0.15, 0.15, 0.17), (0.46, 0.47, 0.53), (0.62, 0.32, 0.17), (0.92, 0.88, 0.80)
CREAM, RAW, DIM, DARK = (0.98, 0.95, 0.90), (0.86, 0.85, 0.86), (0.66, 0.66, 0.72), (0.42, 0.42, 0.50)
VERDI, REDLEAD, OXIDE = (0.30, 0.62, 0.54), (0.86, 0.22, 0.13), (0.78, 0.38, 0.16)


def weather(m, amt=1.0):
    """Big slow stains in the vertex colors so that a texture never repeats visibly."""
    p = m.P.astype(float); n1 = nz.fbm3(p[:, 0] / 19.0, p[:, 1] / 11.0, p[:, 2] / 19.0, 3, seed=61); n2 = nz.fbm3(p[:, 0] / 6.0, p[:, 1] / 5.0, p[:, 2] / 6.0, 2, seed=67)
    k = np.clip(1.02 + 0.40 * n1 + 0.20 * n2, 0.55, 1.35); m.C[:, :3] = (m.C[:, :3] * (1 + (k - 1) * amt)[:, None]).astype(np.float32)
    return m


def add(mesh, mat, collide="mesh", **kw):
    if mesh is None or mesh.nt == 0:
        return None
    if mat in ("conc", "brick", "roof"):
        weather(mesh)
    return s.add(mesh, MAT[mat] if isinstance(mat, str) else mat, collide=collide, shadows=False, **kw)


def solid(mesh, name="iron"):
    """Something to bump into that is not drawn."""
    return s.add(mesh, MAT[name], collide="mesh", visible=False, shadows=False)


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


def poster_wall(p, n, kinds, size=2.0, seed=0, spread=1.05):
    r = np.random.default_rng(seed); n = unit(n); u = np.cross([0, 1.0, 0], n)
    for k, c in enumerate(kinds):
        decal(np.asarray(p, float) + u * (k - (len(kinds) - 1) / 2) * size * spread + np.array([0, r.uniform(-0.25, 0.25), 0]), n, size, c, spin=float(r.uniform(-7, 7)), off=0.03 + 0.012 * (k % 3), aspect=0.78)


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


def scoop(x, y, z, aim, color, power=40, reach=22, beam_to=None):
    """A work light on two legs."""
    p = np.array([x, y + 1.5, z]); d = unit(np.asarray(aim, float) - p); M = frame(p, d); bx("iron", M, 0.62, 0.42, 0.22, 0, -0.21, -0.12, (0.85, 0.62, 0.14)); glow(mf.quad((-0.27, -0.17, 0.0), (0.27, -0.17, 0.0), (0.27, 0.17, 0.0), (-0.27, 0.17, 0.0)).transform(M), color); lamp(p + d * 0.4, color, power, reach, p + d * 8, 42)
    for q in (-0.5, 0.5):
        bar(np.eye(4), (x + q, y, z + 0.3), p, 0.03, BLACK); bar(np.eye(4), (x + q, y, z - 0.3), p, 0.03, BLACK)
    if beam_to is not None:
        light_beam(p + d * 0.1, beam_to, 0.25, 2.2, color, 0.20, 0.0, 2)


def table(x, y, z, yaw=0.0):
    """Loot lies on a pale board over a dark case, so dark guns read against it; amber edges find it in the dark."""
    M = translate(x, y, z) @ rot_y(yaw); B("iron", mf.box(2.3, 0.50, 2.3).transform(M), (0.24, 0.23, 0.27), "box"); B("conc", mf.box(2.5, 0.10, 2.5).move(0, 0.50, 0).transform(M), (1.55, 1.46, 1.26), "box")
    for a in (-1, 1):
        glow(rod(on(M, (-1.2, 0.44, a * 1.2)), on(M, (1.2, 0.44, a * 1.2)), 0.035), AMBER)
    s.loot((x, y + 0.66, z)); KEEP.append((x, y, z, 2.0))


def bag(x, y, z, seed=0):
    r = np.random.default_rng(seed); m = octa((x, y + 0.26, z), r.uniform(0.36, 0.55), r.uniform(0.3, 0.42)); B("paint", m, (0.15, 0.16, 0.21))


PAINTS = ["#a8322a", "#2f6f86", "#c9a227", "#d8d2c2", "#3a7d4f", "#4a4f9c", "#b8592a", "#7a7f87", "#8c2f5d"]
CARS = {  # half profile: (z, top, half width) from nose to tail; cabin: base z0, z1, roof z0, z1, roof height
    "hatch": ([(1.95, 0.46, 0.70), (1.90, 0.68, 0.77), (0.85, 0.86, 0.82), (-1.30, 0.92, 0.82), (-1.92, 0.84, 0.77), (-1.96, 0.46, 0.72)], (0.95, -1.88, 0.25, -1.45, 1.46), (1.22, -1.22)),
    "sedan": ([(2.35, 0.46, 0.74), (2.28, 0.68, 0.82), (1.05, 0.84, 0.88), (-1.35, 0.90, 0.88), (-2.28, 0.84, 0.82), (-2.36, 0.46, 0.76)], (1.10, -1.60, 0.30, -0.95, 1.42), (1.45, -1.42)),
    "van": ([(2.45, 0.50, 0.84), (2.40, 0.86, 0.90), (1.75, 1.02, 0.95), (-1.0, 1.06, 0.96), (-2.40, 1.06, 0.95), (-2.45, 0.46, 0.92)], (1.80, -2.42, 1.10, -2.38, 2.12), (1.55, -1.50)),
    "pickup": ([(2.45, 0.52, 0.84), (2.38, 0.80, 0.90), (1.15, 0.96, 0.94), (-0.30, 1.0, 0.94), (-2.40, 1.0, 0.93), (-2.46, 0.50, 0.90)], (1.20, -0.40, 0.55, -0.30, 1.72), (1.55, -1.45))}


# =============================================================================================== the headland
# flat places cut into the land: x, z, radius, height, how far the slope around it runs
STAMPS = [(MN[0], MN[2], 30, 43.0, 22), (MS[0], MS[2], 24, 41.0, 18), (MD[0], MD[2], 25, 40.0, 20), (MC[0], MC[2], 17, 49.0, 14), (MA[0], MA[2], 11, 49.0, 12), (MB[0], MB[2], 12, 47.0, 14),
          (0, 164, 15, 36.0, 16), (-10, -126, 13, 50.0, 14), (170, 34, 11, 41.0, 12), (-156, 30, 11, 42.0, 12), (-14, -58, 9, 47.5, 10), (12, 40, 14, 42.5, 14), (-60, 20, 12, 43.0, 14), (40, -70, 12, 47.0, 14), (-118, 118, 11, 38.0, 12)]
HALL_PAD = (54.0, 138.0, -18.0, 42.0)             # the level ground round the hall
PATHS = [[(0, 186), (0, 164), (6, 130), (10, 90), (12, 40), (12, 12)], [(12, 40), (34, 28), (52, 12), (66, 12)], [(126, 12), (146, 20), (170, 34)], [(128, 60), (134, 36), (140, 22)], [(12, 34), (-26, 26), (-60, 20), (-96, 44), (-118, 40)],
         [(-60, 20), (-100, 12), (-130, 22), (-156, 30)], [(12, -28), (24, -52), (40, -70), (66, -92), (92, -98)], [(40, -70), (10, -96), (-10, -126)], [(66, -92), (108, -78), (134, -74)], [(-4, -26), (-14, -58)], [(-14, -58), (-34, -88), (-72, -92)],
         [(-118, 84), (-118, 118)], [(10, 90), (52, 104), (96, 92)]]
CELL = (4.8, 3.2, 4.8)
GX, GY, GZ = np.arange(-50, 51) * CELL[0], -7.2 + np.arange(24) * CELL[1], np.arange(-43, 44) * CELL[2]
LANDP = None


def land_outline():
    global LANDP
    if LANDP is None:
        p = mf.catmull_rom([(x, 0.0, z) for x, z in LAND], 10, closed=True); LANDP = np.asarray(p)[:, [0, 2]]
    return LANDP


def edge_dist(x, z):
    """Metres inside the coast line (negative = out at sea)."""
    q = land_outline(); a, b = q, np.roll(q, -1, 0); x, z = np.asarray(x, float), np.asarray(z, float); best = np.full(x.shape, 1e9); inside = np.zeros(x.shape, bool)
    for (ax, az), (bx_, bz) in zip(a, b):
        dx, dz = bx_ - ax, bz - az; t = np.clip(((x - ax) * dx + (z - az) * dz) / max(dx * dx + dz * dz, 1e-9), 0, 1); best = np.minimum(best, np.hypot(x - ax - t * dx, z - az - t * dz)); c = (az > z) != (bz > z)
        inside ^= c & (x < (bx_ - ax) * (z - az) / (bz - az + 1e-12) + ax)
    return np.where(inside, best, -best)


def path_dist(x, z):
    best = np.full(np.shape(x), 1e9)
    for p in PATHS:
        q = np.asarray(mf.catmull_rom([(a, 0.0, b) for a, b in p], 6))[:, [0, 2]]
        for (ax, az), (bx_, bz) in zip(q[:-1], q[1:]):
            dx, dz = bx_ - ax, bz - az; t = np.clip(((x - ax) * dx + (z - az) * dz) / max(dx * dx + dz * dz, 1e-9), 0, 1); best = np.minimum(best, np.hypot(x - ax - t * dx, z - az - t * dz))
    return best


def top_height(x, z):
    """Height of the moor: it climbs slowly to the south, rolls, and lies flat where something stands."""
    h = 44.0 - 0.045 * z + 7.5 * nz.fbm2(x / 62.0, z / 62.0, 4, seed=3) + 1.4 * nz.fbm2(x / 17.0, z / 17.0, 3, seed=8)
    pd = path_dist(x, z); h = h - 0.7 * smoothstep(5.0, 1.0, pd)
    for (cx, cz, r, y, w) in STAMPS:
        k = smoothstep(r + w, r, np.hypot(x - cx, z - cz)); h = h * (1 - k) + y * k
    x0, x1, z0, z1 = HALL_PAD; d = np.hypot(np.maximum(np.maximum(x0 - x, x - x1), 0), np.maximum(np.maximum(z0 - z, z - z1), 0)); k = smoothstep(16, 0, d)
    return h * (1 - k) + HALL[4] * k


HUTS = [(-106.0, 27.0, 100.0), (162.0, 54.0, 75.0), (30.0, 150.0, 35.0), (-46.0, -110.0, 60.0)]          # one shelter for each team
STAMPS += [(x, z, 8.0, float(top_height(np.array([x]), np.array([z]))[0]), 9.0) for x, z, _ in HUTS]


def smin(a, b, k):
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1); return b * (1 - h) + a * h - k * h * (1 - h)


def cave_field(x, y, z):
    """Metres outside the cave's open space (negative = air), with the shelf on its north side and the island in the chamber."""
    c = np.array(CAVE, float); best = np.full(x.shape, 1e9); lat = np.zeros(x.shape)
    for a, b in zip(c[:-1], c[1:]):
        d = b[:3] - a[:3]; t = np.clip(((x - a[0]) * d[0] + (y - a[1]) * d[1] + (z - a[2]) * d[2]) / (d @ d), 0, 1); r = a[3] + (b[3] - a[3]) * t; px, py, pz = x - a[0] - t * d[0], y - a[1] - t * d[1], z - a[2] - t * d[2]
        q = np.sqrt(px * px + (py * 0.92) ** 2 + pz * pz) - r; L = math.hypot(d[0], d[2]); s_ = (px * -d[2] + pz * d[0]) / L; g = q < best; lat = np.where(g, s_, lat); best = np.where(g, q, best)
    ch = np.sqrt((x - HOLE[0]) ** 2 + ((y - 9.0) * 0.95) ** 2 + (z - HOLE[2]) ** 2) - 20.0; best = smin(best, ch, 4.0)
    n = nz.fbm3(x / 13.0, y / 7.0, z / 13.0, 3, seed=31); best = best - 3.4 * n
    r = HOLE_R + 0.42 * np.clip(y - 38.0, 0, 20) + 1.1 * nz.fbm3(x / 9.0, y / 9.0, z / 9.0, 2, seed=33); hole = np.maximum(np.hypot(x - HOLE[0], z - HOLE[2]) - r, 9.0 - y)
    best = smin(best, hole, 3.0)
    shelf = np.minimum(1.9 - y, lat - 6.0 - 1.6 * nz.fbm2(x / 15.0, z / 15.0, 2, seed=35)); shelf = np.minimum(shelf, -125.0 * 0 + 20.0)
    isle = np.minimum(2.5 - y, 7.2 - np.hypot(x - HOLE[0], z - HOLE[2]))
    return np.maximum(best, np.maximum(np.where(x > -128, np.where(x < 52, shelf, -9.0), -9.0), isle))


def rock_field(x, y, z):
    """Positive inside the rock. One solid for the land, the stacks, the arch and the cave."""
    e = edge_dist(x[:, 0, :], z[:, 0, :])[:, None, :]; h = top_height(x[:, 0, :], z[:, 0, :])[:, None, :]
    cove = 11.0 * nz.fbm2(x[:, 0, :] / 44.0, z[:, 0, :] / 44.0, 3, seed=11)[:, None, :]; crag = nz.fbm3(x / 17.0, y / 21.0, z / 17.0, 3, seed=13); big = nz.ridged2((x + 0.5 * z)[:, 0, :] / 40.0, (z - 0.4 * x)[:, 0, :] / 40.0, 3, seed=17)[:, None, :]
    bed = ((y + 2.6 * nz.fbm2(x[:, 0, :] / 50.0, z[:, 0, :] / 50.0, 2, seed=19)[:, None, :]) / 9.5) % 1.0; ledge = 2.6 * smoothstep(0.35, 0.10, bed) - 1.3 * smoothstep(0.6, 0.95, bed)
    side = e + cove * smoothstep(60, 20, np.abs(e)) + 5.5 * crag + ledge + 10.0 * (big - 0.45) + 0.15 * (44.0 - y)
    plat = np.minimum(e + cove + 9.0 + 6.0 * nz.fbm2(x[:, 0, :] / 24.0, z[:, 0, :] / 24.0, 3, seed=21)[:, None, :], 2.1 + 1.1 * nz.fbm2(x[:, 0, :] / 15.0, z[:, 0, :] / 15.0, 3, seed=23)[:, None, :] - y)       # what the waves left
    f = np.maximum(smin(h - y, side * 0.9, 2.6), plat)
    for (cx, cz, r, top, lean, sd) in ((LAMP_AT[0], LAMP_AT[2], 15.0, 30.0, 0.06, 1), (-196.0, 134.0, 10.0, 41.0, -0.10, 2), (-216.0, 112.0, 6.0, 26.0, 0.14, 3), (196.0, 150.0, 11.0, 35.0, 0.10, 4), (216.0, 128.0, 6.0, 21.0, -0.12, 5), (-226.0, -96.0, 5.5, 17.0, 0.10, 6)):
        d = np.hypot(x - cx - lean * y, z - cz) ; q = r + 0.16 * (top - y) + 2.4 * nz.fbm3(x / 11.0, y / 14.0, z / 11.0, 3, seed=40 + sd) + 0.7 * ledge - d; f = np.maximum(f, smin(q, top + 0.9 * nz.fbm2(x[:, 0, :] / 7.0, z[:, 0, :] / 7.0, 2, seed=50 + sd)[:, None, :] * (sd > 1) - y, 1.6))
    a = np.array([0.62, -0.785]); u = (x - ARCH[0]) * a[0] + (z - ARCH[2]) * a[1]; w = (x - ARCH[0]) * a[1] - (z - ARCH[2]) * a[0]; yy = np.maximum(y - 13.0, 0); rr = np.sqrt((np.hypot(u, yy * 1.05) - 21.0) ** 2 + (w * 0.92) ** 2)        # the arch: a bent leg of rock
    f = np.maximum(f, 7.6 + 0.10 * (20 - y) + 2.2 * nz.fbm3(x / 10.0, y / 12.0, z / 10.0, 3, seed=61) + 0.6 * ledge - rr)
    return np.minimum(f, cave_field(x, y, z))


def surface_net(f, X, Y, Z):
    """Dual mesh of the zero set: one corner per cell that is cut, one quad per grid edge that is cut."""
    sx, sy, sz = f.shape; s_ = f > 0; C = [(a, b, c) for a in (0, 1) for b in (0, 1) for c in (0, 1)]; tot = np.zeros((sx - 1, sy - 1, sz - 1), int)
    for (a, b, c) in C:
        tot += s_[a:sx - 1 + a, b:sy - 1 + b, c:sz - 1 + c]
    act = (tot > 0) & (tot < 8); idx = np.full(act.shape, -1); ii = np.argwhere(act); idx[act] = np.arange(len(ii)); i, j, k = ii.T; acc, cnt = np.zeros((len(ii), 3)), np.zeros(len(ii))
    for p in C:
        for ax in range(3):
            if p[ax]:
                continue
            q = list(p); q[ax] = 1; f0, f1 = f[i + p[0], j + p[1], k + p[2]], f[i + q[0], j + q[1], k + q[2]]; h = (f0 > 0) != (f1 > 0); t = np.where(h, f0 / np.where(h, f0 - f1, 1.0), 0); o = np.stack([X[i + p[0]], Y[j + p[1]], Z[k + p[2]]], 1); o[:, ax] += t * [X[1] - X[0], Y[1] - Y[0], Z[1] - Z[0]][ax]
            acc += o * h[:, None]; cnt += h
    P_ = acc / cnt[:, None]; Q = []
    for ax in range(3):
        n = [sx, sy, sz]; b, c = (ax + 1) % 3, (ax + 2) % 3; lo = [slice(None)] * 3; hi = [slice(None)] * 3; lo[ax], hi[ax] = slice(0, n[ax] - 1), slice(1, n[ax]); e = np.argwhere(s_[tuple(lo)] != s_[tuple(hi)]); e = e[(e[:, b] > 0) & (e[:, b] < n[b] - 1) & (e[:, c] > 0) & (e[:, c] < n[c] - 1)]
        g = []
        for (db, dc) in ((1, 1), (0, 1), (0, 0), (1, 0)):
            w = e.copy(); w[:, b] -= db; w[:, c] -= dc; g.append(idx[w[:, 0], w[:, 1], w[:, 2]])
        Q.append(np.stack(g, 1))
    Q = np.concatenate(Q); d1 = np.linalg.norm(P_[Q[:, 0]] - P_[Q[:, 2]], axis=1) <= np.linalg.norm(P_[Q[:, 1]] - P_[Q[:, 3]], axis=1)
    I_ = np.concatenate([np.where(d1[:, None], Q[:, [0, 1, 2]], Q[:, [0, 1, 3]]), np.where(d1[:, None], Q[:, [0, 2, 3]], Q[:, [1, 2, 3]])])
    return P_, I_


def grid_sample(F, p):
    """Trilinear look-up in the density grid."""
    x = [(p[:, k] - g[0]) / CELL[k] for k, g in enumerate((GX, GY, GZ))]; i = [np.clip(np.floor(q).astype(int), 0, n - 2) for q, n in zip(x, F.shape)]; t = [np.clip(q - k, 0, 1) for q, k in zip(x, i)]; out = 0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1):
                out = out + F[i[0] + a, i[1] + b, i[2] + c] * (t[0] if a else 1 - t[0]) * (t[1] if b else 1 - t[1]) * (t[2] if c else 1 - t[2])
    return out


def cut_by(P_, N_, I_, v):
    """Cut triangles along v = 0; returns the arrays and the two index lists (v > 0, v <= 0)."""
    s_ = v[I_] > 0; n = s_.sum(1); pos, neg = [I_[n == 3]], [I_[n == 0]]; P2, N2, V2 = [P_], [N_], len(P_); cache_a, cache_b = [], []
    for odd, single in ((1, True), (2, False)):
        g = np.flatnonzero(n == odd); t = I_[g]; k = np.argmax(s_[g] == single, 1); a, b, c = (t[np.arange(len(g)), (k + q) % 3] for q in range(3)); m = []
        for u in (b, c):
            w = np.clip(v[a] / np.where(np.abs(v[a] - v[u]) < 1e-9, 1e-9, v[a] - v[u]), 0.02, 0.98)[:, None]; P2.append(P_[a] * (1 - w) + P_[u] * w); N2.append(N_[a] * (1 - w) + N_[u] * w); m.append(V2 + np.arange(len(g))); V2 += len(g)
        one, two = np.stack([a, m[0], m[1]], 1), np.concatenate([np.stack([m[0], b, c], 1), np.stack([m[0], c, m[1]], 1)]); (pos if single else neg).append(one); (neg if single else pos).append(two)
    return np.concatenate(P2), np.concatenate(N2), np.concatenate(pos), np.concatenate(neg)


def fine_edge(P_, N_, I_, v, near=3.2):
    """Halve the triangles that lie within `near` of v = 0."""
    k = (np.abs(v[I_]) < near).any(1); m = mf.Mesh(P_, I_, N_, np.stack([v, v], 1)); e = np.sort(np.concatenate([I_[:, [0, 1]], I_[:, [1, 2]], I_[:, [2, 0]]]).astype(np.int64), 1); u, inv = np.unique(e, axis=0, return_inverse=True); inv = inv.reshape(-1).reshape(3, -1).T
    sel = np.zeros(len(u), bool); sel[inv[k].ravel()] = True; r = split_edges(m, u, inv, sel)
    return r.P.astype(float), r.N.astype(float), r.I.astype(np.int64), r.UV[:, 0].astype(float)


GROUND = {}


def ground(x, z, top=90.0):
    """Height of the land under (x, z), by ray."""
    x, z = np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(z, float)); t, tri, _, _ = GROUND["bvh"].intersect(np.stack([x, np.full(len(x), top), z], 1), np.tile([0, -1.0, 0], (len(x), 1)), 200.0); y = np.where(tri >= 0, top - t, 0.0)
    return y if len(y) > 1 else float(y[0])


def build_land():
    from mapforge.raycast import BVH
    t0 = time.time(); X, Y, Z = np.meshgrid(GX, GY, GZ, indexing="ij"); F = rock_field(X, Y, Z); F[[0, -1]] = -1; F[:, :, [0, -1]] = -1; F[:, -1] = -1
    P_, I_ = surface_net(F, GX, GY, GZ); I_ = I_[(P_[I_][:, :, 1] > -1.2).any(1)]; e = 1.0
    N_ = -np.stack([grid_sample(F, P_ + d) - grid_sample(F, P_ - d) for d in np.eye(3) * e * 1.5], 1); N_ /= np.maximum(np.linalg.norm(N_, axis=1, keepdims=True), 1e-9)
    fn = np.cross(P_[I_[:, 1]] - P_[I_[:, 0]], P_[I_[:, 2]] - P_[I_[:, 0]]); ref = mf.box(1, 1, 1); sg = np.sign((np.cross(ref.P[ref.I[:, 1]] - ref.P[ref.I[:, 0]], ref.P[ref.I[:, 2]] - ref.P[ref.I[:, 0]]) * ref.N[ref.I[:, 0]]).sum()); w = (fn * N_[I_].sum(1)).sum(1) * sg < 0; I_[w] = I_[w][:, ::-1]
    lab = pieces_of(I_, len(P_)); cnt = np.bincount(lab[I_[:, 0]], minlength=len(P_)); I_ = I_[cnt[lab[I_[:, 0]]] > 120]                                        # crumbs of the noise
    whole = mf.Mesh(P_, I_, N_, P_[:, [0, 2]]); GROUND["bvh"] = BVH(P_[I_].astype(np.float32)); GROUND["mesh"] = whole
    # what is what: turf where it is flat and high, rock elsewhere, tracks on the turf
    under = np.zeros(len(P_), bool); t, tri, _, _ = GROUND["bvh"].intersect(P_ + N_ * 0.3 + [0, 0.4, 0], np.tile([0, 1.0, 0], (len(P_), 1)), 80.0); under = tri >= 0
    flat = N_[:, 1] - 0.80 + 0.10 * nz.fbm2(P_[:, 0] / 9.0, P_[:, 2] / 9.0, 2, seed=71); high = (P_[:, 1] - 16.0) / 20.0; turf = np.minimum(flat, high); turf = np.where(under, -0.3, turf)
    P1, N1, a, b = cut_by(P_, N_, I_, turf); pd = 2.5 + 0.9 * nz.fbm2(P1[:, 0] / 6.0, P1[:, 2] / 6.0, 2, seed=73) - path_dist(P1[:, 0], P1[:, 2])
    for (cx, cz, r) in ((MN[0], MN[2], 17), (12, 40, 11), (0, 166, 12), (-10, -126, 9)):
        pd = np.maximum(pd, r + 2.5 * nz.fbm2(P1[:, 0] / 7.0, P1[:, 2] / 7.0, 3, seed=74) - np.hypot(P1[:, 0] - cx, P1[:, 2] - cz))
    x0, x1, z0, z1 = HALL[:4]; pd = np.maximum(pd, 4.0 + 1.5 * nz.fbm2(P1[:, 0] / 7.0, P1[:, 2] / 7.0, 3, seed=75) - np.hypot(np.maximum(np.maximum(x0 - P1[:, 0], P1[:, 0] - x1), 0), np.maximum(np.maximum(z0 - P1[:, 2], P1[:, 2] - z1), 0)))
    P1, N1, a, pd = fine_edge(P1, N1, a, pd); P2, N2, trk, moor = cut_by(P1, N1, a, pd)
    for nm, I2 in (("moor", moor), ("path", trk)):
        u, inv = np.unique(I2, return_inverse=True); m = mf.Mesh(P2[u], inv.reshape(-1, 3), N2[u], P2[u][:, [0, 2]] * ([1, 1] if nm == "moor" else [1, 1])); p = P2[u]; c = np.ones((len(u), 3))
        n1, n2, n3 = (nz.fbm2(p[:, 0] / q + 7 * k, p[:, 2] / q, 3, seed=80 + k) for k, q in enumerate((46.0, 27.0, 11.0)))
        if nm == "moor":                                                    # storm grass, heather, rust bracken, black peat, bleached toward the edge
            c = np.array([0.44, 0.53, 0.40]) * np.ones((len(u), 1)); c = c + (np.array([0.80, 0.72, 0.44]) - c) * smoothstep(-0.05, 0.45, n1)[:, None]; c = c + (np.array([0.46, 0.36, 0.48]) - c) * smoothstep(0.10, 0.45, n2)[:, None] * 0.8; c = c + (np.array([0.62, 0.38, 0.27]) - c) * smoothstep(0.14, 0.50, -n2)[:, None] * 0.7
            c = c * (1.0 + 0.55 * n3)[:, None]; ed = edge_dist(p[:, 0], p[:, 2]); c = c + (np.array([0.80, 0.74, 0.56]) - c) * (smoothstep(12, 2, ed) * 0.5)[:, None]; c = c + (np.array([0.44, 0.38, 0.33]) - c) * (smoothstep(3.6, 0.2, path_dist(p[:, 0], p[:, 2]) - 2.5) * 0.75)[:, None]
        else:
            c = c * np.array([0.80, 0.74, 0.74]) * (0.95 + 0.5 * n3)[:, None]
        m.C[:, :3] = np.float32(np.clip(c, 0.25, 1.4)); it = add(m, nm, collide=None); SHELL.add(id(it))
    T = P1[b]; fn = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]) * sg; fn /= np.maximum(np.linalg.norm(fn, axis=1, keepdims=True), 1e-9); ax = np.abs(fn) * 0.35 + 0.22 * np.abs(N1[b].sum(1)); ax[:, 1] *= 0.85; ax = np.argmax(ax, 1)
    p = T.reshape(-1, 3); sm, f3 = N1[b].reshape(-1, 3), np.repeat(fn, 3, 0); nn = np.where(((sm * f3).sum(1) > 0.80)[:, None], sm, 0.45 * sm + 0.55 * f3); nn /= np.maximum(np.linalg.norm(nn, axis=1, keepdims=True), 1e-9); a3 = np.repeat(ax, 3); uv = np.where((a3 == 0)[:, None], p[:, [2, 1]], np.where((a3 == 2)[:, None], p[:, [0, 1]], p[:, [0, 2]]))
    m = mf.Mesh(p, np.arange(len(p)).reshape(-1, 3), nn, uv); n1 = nz.fbm3(p[:, 0] / 30, p[:, 1] / 16, p[:, 2] / 30, 3, seed=91); n2 = nz.fbm2(p[:, 1] / 5.5 + 1.5 * n1, np.zeros(len(p)) + 0.5, 2, seed=93); y = p[:, 1]
    c = np.array([0.72, 0.71, 0.82]) * (1.0 + 0.6 * n1 + 0.5 * n2)[:, None]; c = c + (np.array([0.62, 0.66, 0.42]) - c) * (smoothstep(26, 42, y) * smoothstep(0.35, 0.8, nn[:, 1]) * 0.6)[:, None]; wet = smoothstep(7.0, 1.5, y + 3 * n1); c = c * (1 - 0.55 * wet)[:, None]; c = c + (np.array([0.24, 0.40, 0.30]) - c) * (smoothstep(3.2, 1.6, y) * 0.5)[:, None]
    m.C[:, :3] = np.float32(np.clip(c, 0.14, 1.5)); key = np.concatenate([np.round(p * 200), np.round(nn * 60), a3[:, None], np.round(c * 60)], 1).astype(np.int64); _, ix, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); r = mf.Mesh(m.P[ix], inv.reshape(-1, 3), m.N[ix], m.UV[ix]); r.C[:] = m.C[ix]; it = add(r, "rock", collide=None); SHELL.add(id(it))
    s.add(whole.copy(), MAT["rock"], collide="mesh", visible=False, shadows=False)
    print("  land: %d triangles (%d turf, %d track, %d rock), %.1f s" % (len(I_), len(moor), len(trk), len(b), time.time() - t0))


def pieces_of(I_, m):
    lab = np.arange(m)
    while True:
        new = lab.copy(); low = lab[I_].min(1)
        for c in range(3):
            np.minimum.at(new, I_[:, c], low)
        new = new[new]
        if (new == lab).all():
            return lab
        lab = new


# =============================================================================================== the sea
def swell(x, z):
    far = smoothstep(230, 700, np.hypot(x, z)); near = 0.16 * np.sin(x / 11.0 + z / 17.0) + 0.10 * np.sin(z / 7.5 - x / 13.0 + 1.0)
    return near * (1 - far) + far * (1.7 * np.sin(x / 90.0 + z / 60.0 + 1.3 * np.sin(z / 150.0)) + 1.0 * np.sin(z / 45.0 - x / 70.0))


def sea_far(off):
    """Color of the water at the horizon, `off` degrees away from the band."""
    return np.array([0.078, 0.080, 0.130]) + np.exp(-(np.asarray(off, float)[..., None] / 34.0) ** 2) * np.array([0.44, 0.31, 0.12]) + np.exp(-(np.asarray(off, float)[..., None] / 80.0) ** 2) * np.array([0.050, 0.036, 0.030])


def sea_edge(off):
    """Color of the last strip of water as the game draws it (it mirrors the sky there), measured in engine captures from 90 to 210 m up. The sky just under the horizon takes it, so no dark seam shows behind the sea."""
    t = np.array([[0, 0.86, 0.65, 0.37], [22, 0.71, 0.54, 0.36], [37, 0.62, 0.455, 0.34], [52, 0.41, 0.325, 0.33], [67, 0.285, 0.235, 0.305], [90, 0.26, 0.225, 0.315], [120, 0.255, 0.23, 0.345], [180, 0.25, 0.225, 0.34]]); return np.stack([np.interp(off, t[:, 0], t[:, k]) for k in (1, 2, 3)], -1)


def build_sea():
    a = [330.0, 390, 480, 620, 820, 1150, 1700, 2500, 3600]; ax = np.concatenate([[-q for q in a[::-1]], np.arange(-288.0, 288.1, 16.0), a]); X, Z = np.meshgrid(ax, ax, indexing="ij"); n = len(ax); e = edge_dist(X, Z); far = np.hypot(X, Z)
    P_ = np.stack([X, swell(X, Z), Z], -1).reshape(-1, 3); e1 = e.reshape(-1)
    I_ = np.array([k for i in range(n - 1) for j in range(n - 1) for b in [i * n + j] for k in ((b, b + 1, b + n + 1), (b, b + n + 1, b + n))]).reshape(-1, 3); cv = cave_plan(P_[:, 0], P_[:, 2])
    keep = ~((e1[I_] > 24).all(1) & (cv[I_] > 20).all(1)); I_ = I_[keep]; u, inv = np.unique(I_, return_inverse=True); m = mf.Mesh(P_[u], inv.reshape(-1, 3), np.tile([0, 1.0, 0], (len(u), 1)), P_[u][:, [0, 2]]); f = m.face_normals()[:, 1] < 0; m.I[f] = m.I[f][:, ::-1]
    p = P_[u]; r = np.hypot(p[:, 0], p[:, 2]); sh = smoothstep(-46, -6, e1[u]); az = np.degrees(np.arctan2(p[:, 0], p[:, 2])); off = np.abs((az - BAND_AZ + 180) % 360 - 180); n1 = nz.fbm2(p[:, 0] / 60, p[:, 2] / 60, 3, seed=101)
    k = 0.62 + 0.42 * sh + 0.35 * n1 - 0.10 * smoothstep(300, 1500, r); c = np.array([0.92, 0.95, 1.06]) * np.clip(k, 0.3, 1.3)[:, None]; far_c = sea_far(off) / (np.array(MAT["sea"].mean_albedo())[None] * env_light(np.array([[0, 1.0, 0]]))); w = smoothstep(260, 1900, r)[:, None]; c = c * (1 - w) + far_c * w                                      # far out it takes the color of the strip under the horizon
    inside = smoothstep(4, 16, e1[u]); c = c * (1 - 0.3 * inside)[:, None] + np.array([0.0, 0.55, 0.62]) * inside[:, None]; m.C[:, :3] = np.float32(c); s.water_material(MAT["sea"]); it = add(m, "sea", collide=None)
    for (cx, cz, w, d) in ((0, 0, 1000, 1000),):
        s.box_collider((cx, SEA_BED - 2.0, cz), (w, 4.0, d), name="water_bed")
    # surf where the sea meets the rock: soft white ribbons that follow the coast, two deep
    q = land_outline(); q = np.asarray(mf.catmull_rom([(x_, 0, z_) for x_, z_ in LAND], 6, closed=True))[:, [0, 2]]; t = np.roll(q, -1, 0) - np.roll(q, 1, 0); t /= np.linalg.norm(t, axis=1, keepdims=True); nn = np.stack([t[:, 1], -t[:, 0]], 1); nn *= np.sign(edge_dist(q[:, 0], q[:, 1]) - edge_dist(q[:, 0] + nn[:, 0] * 4, q[:, 1] + nn[:, 1] * 4))[:, None]
    for lay, (o0, w0, a0, y) in enumerate(((13.0, 13.0, 0.55, 0.42), (31.0, 9.0, 0.30, 0.36))):
        n = len(q); w = nz.fbm2(q[:, 0] / 21, q[:, 1] / 21, 3, seed=111 + lay); oo = o0 + 9 * w; ww = w0 * (0.7 + 0.8 * np.abs(nz.fbm2(q[:, 0] / 9, q[:, 1] / 9, 2, seed=113 + lay))); al = a0 * np.clip(0.75 + 1.6 * nz.fbm2(q[:, 0] / 17, q[:, 1] / 17, 2, seed=115 + lay), 0.05, 1.2); rows = []
        for (f, g) in ((-0.5, 0.0), (0.0, 1.0), (0.18, 0.55), (1.0, 0.0)):
            pp = q + nn * (oo + f * ww)[:, None]; rows.append((np.stack([pp[:, 0], np.full(n, y), pp[:, 1]], 1), al * g))
        for (A, a1), (B_, b1) in zip(rows[:-1], rows[1:]):
            j = np.arange(n); jj = (j + 1) % n; m = mf.Mesh(np.concatenate([A, B_]), np.concatenate([np.stack([j, jj, n + jj], 1), np.stack([j, n + jj, n + j], 1)]), np.tile([0, 1.0, 0], (2 * n, 1)), np.zeros((2 * n, 2))); m.C[:, :3] = np.float32([0.74, 0.78, 0.90]); m.C[:, 3] = np.float32(np.concatenate([a1, b1])); BEAMS.append(m)
    # plankton: the water in the cave glows
    c = np.array(CAVE, float)
    for a_, b_ in zip(c[1:-2], c[2:-1]):
        for t_ in (0.25, 0.75):
            g = a_ + (b_ - a_) * t_; yaw = math.degrees(math.atan2(b_[0] - a_[0], b_[2] - a_[2])); pool_light(g[0], 0.42 + 0.09 * (len(BEAMS) % 3), g[2], 7.0, 13.0, PLANKTON, 0.13, yaw); lamp((g[0], 1.2, g[2]), PLANKTON, 34, 30)


def cave_plan(x, z):
    """Metres in plan from the middle line of the cave."""
    c = np.array(CAVE, float)[:, [0, 2]]; best = np.full(np.shape(x), 1e9)
    for a, b in zip(c[:-1], c[1:]):
        d = b - a; t = np.clip(((x - a[0]) * d[0] + (z - a[1]) * d[1]) / (d @ d), 0, 1); best = np.minimum(best, np.hypot(x - a[0] - t * d[0], z - a[1] - t * d[1]))
    return best


# =============================================================================================== mast kit
def lattice(nodes, n=4, leg=0.30, brace=0.12, tint=STEEL, phase=45.0, skip=0, ring=True, legbox=None, solid_legs=False):
    """An open lattice along `nodes` = [(center, half width, u axis, v axis)]: legs, rings and zigzag braces. `tint` may be a function of the bay number. `skip` leaves the braces out of the first bays, to fly through."""
    pt = lambda q, k: np.asarray(q[0], float) + q[1] * (math.cos(math.radians(phase + 360.0 * k / n)) * np.asarray(q[2], float) + math.sin(math.radians(phase + 360.0 * k / n)) * np.asarray(q[3], float))                      # noqa: E731
    for i, (a, b) in enumerate(zip(nodes[:-1], nodes[1:])):
        c = tint(i) if callable(tint) else tint
        for k in range(n):
            p, q, r, t = pt(a, k), pt(b, k), pt(b, k + 1), pt(a, k + 1); m = mf.beam(tuple(p), tuple(q), legbox, legbox) if legbox else rod(p, q, leg); B("iron", m, c, ("box" if legbox else "mesh") if solid_legs else None)
            if ring or i == len(nodes) - 2:
                B("iron", rod(q, r, brace * 1.15), c)
            if i >= skip:
                B("iron", rod(*((p, r) if (i + k) % 2 else (t, q)), brace), c)


def upright(c, ys, halves):
    return [((c[0], y, c[2]), h, (1, 0, 0), (0, 0, 1)) for y, h in zip(ys, halves)]


def beacon(p, r=0.55, power=70, reach=34, post=0.0):
    """Red warning lamp in a cage: a lit core, a soft halo and its light on everything near it."""
    p = np.asarray(p, float)
    if post:
        B("iron", rod(p - [0, post, 0], p, 0.07), BLACK)
    glow(mf.icosphere(r, 1).move(*p), RED); halo(p, r * 5.5, RED, 0.30); lamp(p + [0, 0.2, 0], RED, power, reach); B("iron", mf.torus(r * 1.25, 0.05, 8, 3).move(*p), BLACK)


def deck(x, y, z, w, d, yaw=0.0, tint=RAW, rails="", hole=None, lampc=AMBER, mat="ply", stripe=True, power=26, tag=None):
    """A plank platform on two iron beams, top at y. `rails` names the closed sides (n e s w before turning)."""
    M = at(x, y, z, yaw); DECKS.append((x, y, z, w, d)); B(mat, mf.box(w, 0.22, d).move(0, -0.22, 0).transform(M), tint, "box")
    for q in (-1, 1):
        bx("iron", M, 0.35, 0.45, d - 0.4, q * w * 0.32, -0.66, 0, DARK); B("iron", mf.box(w + 0.16, 0.30, 0.12).move(0, -0.27, q * (d / 2 + 0.05)).transform(M), YELLOW if stripe else DARK); B("iron", mf.box(0.12, 0.30, d + 0.16).move(q * (w / 2 + 0.05), -0.27, 0).transform(M), YELLOW if stripe else DARK)
    side = dict(n=((-w / 2, d / 2), (w / 2, d / 2)), s=((-w / 2, -d / 2), (w / 2, -d / 2)), e=((w / 2, -d / 2), (w / 2, d / 2)), w=((-w / 2, -d / 2), (-w / 2, d / 2)))
    for r in rails:
        (x0, z0), (x1, z1) = side[r]; L = math.hypot(x1 - x0, z1 - z0); n = max(1, int(L / 2.6))
        for h in (0.55, 1.08):
            bar(M, (x0, h, z0), (x1, h, z1), 0.045, STEEL)
        for k in range(n + 1):
            t = k / n; bar(M, (x0 + (x1 - x0) * t, 0, z0 + (z1 - z0) * t), (x0 + (x1 - x0) * t, 1.1, z0 + (z1 - z0) * t), 0.05, STEEL)
        s.box_collider(on(M, ((x0 + x1) / 2, 0.55, (z0 + z1) / 2)), (abs(x1 - x0) + 0.08, 1.1, abs(z1 - z0) + 0.08), rotation=M[:3, :3], name="metal_rail")
    if lampc:
        q = (w / 2 - 0.35, 0.0, d / 2 - 0.35); bar(M, q, (q[0], 3.0, q[2]), 0.06, BLACK); bulb(on(M, (q[0], 3.1, q[2])), color=lampc, r=0.24); halo(on(M, (q[0], 3.1, q[2])), 1.3, lampc, 0.26); lamp(on(M, (q[0] - 0.5, 3.0, q[2] - 0.5)), lampc, power, 17)
    return M


def dish(M, R, depth=0.24, rings=3, seg=16, tint=CREAM, back=DIM, feed=True, solid=True, color=RED):
    """A parabolic dish in the frame M: opening along +y, its lowest point at the origin."""
    t = np.linspace(0, 1, rings + 1); a = np.linspace(0, 2 * math.pi, seg + 1); T_, A = np.meshgrid(t, a, indexing="ij"); X, Z = R * T_ * np.sin(A), R * T_ * np.cos(A); Y = depth * R * T_ ** 2; P_ = np.stack([X, Y, Z], -1).reshape(-1, 3); w = seg + 1
    N_ = np.stack([-2 * depth * X / R, np.ones_like(X), -2 * depth * Z / R], -1).reshape(-1, 3); N_ /= np.linalg.norm(N_, axis=1, keepdims=True); I_ = np.array([k for i in range(rings) for j in range(seg) for b in [i * w + j] for k in ((b, b + w, b + w + 1), (b, b + w + 1, b + 1))]).reshape(-1, 3)
    g = P_[I_]; ok = np.linalg.norm(np.cross(g[:, 1] - g[:, 0], g[:, 2] - g[:, 0]), axis=1) > 1e-6; I_ = I_[ok]; up = mf.Mesh(P_, I_, N_, P_[:, [0, 2]])
    if (up.face_normals() * N_[I_[:, 0]]).sum(1).mean() < 0:
        up.flip(); up.N[:] = N_
    lo = mf.Mesh(P_ - N_ * 0.22, up.I[:, ::-1].copy(), -N_, P_[:, [0, 2]]); B("iron", up.transform(M), tint, "mesh" if solid else None); B("iron", lo.transform(M), back, "mesh" if solid else None); rim = [(R * math.sin(q), depth * R, R * math.cos(q)) for q in a]; B("iron", mf.tube(rim, 0.16, 3, caps=False).transform(M), BLACK)
    if feed:
        f = (0, R * 0.75, 0)
        for k in range(3):
            q = 2 * math.pi * k / 3 + 0.4; bar(M, (R * 0.86 * math.sin(q), depth * R * 0.74, R * 0.86 * math.cos(q)), f, 0.07 + 0.006 * R, STEEL)
        B("iron", mf.cylinder(0.05 * R + 0.12, 0.10 * R + 0.2, 8).move(f[0], f[1] - 0.1 * R, f[2]).transform(M), BLACK); glow(octa((0, f[1] + 0.35, 0), 0.24 + 0.02 * R).transform(M), color); halo(on(M, (0, f[1] + 0.35, 0)), 1.6, color, 0.25)


def horn(p, aim, L=2.4, r=1.1, tint=BONE):
    """A horn loudspeaker."""
    B("iron", turn([(0.16, 0.0), (0.22, 0.35 * L), (0.45 * r, 0.70 * L), (r, L)], 10).rotate(x=90).transform(frame(p, unit(np.asarray(aim, float)))), tint); B("iron", turn([(r * 0.97, L - 0.03), (0.40 * r, 0.68 * L), (0.10, 0.4 * L)], 10).rotate(x=90).transform(frame(p, unit(np.asarray(aim, float)))), DARK)


def rag(p, L, w, tint, seed=0, wind=(0.62, 0.0, 0.78)):
    """A torn strip of cloth streaming in the wind."""
    r = np.random.default_rng(seed); p, d = np.asarray(p, float), unit(wind); t = np.linspace(0, 1, 5); c = p + d * (t * L)[:, None] + np.stack([0 * t, -0.42 * L * t ** 1.6 + 0.07 * L * np.sin(9 * t + r.uniform(0, 6)), 0 * t], 1); h = w * (1 - 0.55 * t)[:, None] * np.array([0, 0.5, 0]); P_ = np.concatenate([c + h, c - h])
    B("cloth", mf.Mesh(P_, np.array([k for i in range(4) for k in ((i, i + 1, i + 6), (i, i + 6, i + 5))]), None, np.stack([np.tile(t * L, 2), np.repeat([0, w], 5)], 1)), tint)


# =============================================================================================== the cable roads
ROAD_W, DECKS = 2.8, []


def edge(c, q, y, inside=0.9):
    """Where a road from the mast at c toward q leaves the deck at height y."""
    x, _, z, w, d = min((k for k in DECKS if abs(k[1] - y) < 0.1), key=lambda k: math.hypot(k[0] - c[0], k[2] - c[2])); u = np.asarray(q, float)[[0, 2]] - np.asarray(c, float)[[0, 2]]; u = u / np.linalg.norm(u)
    r = min(((x - c[0]) + math.copysign(w / 2, u[0])) / u[0] if abs(u[0]) > 1e-6 else 1e9, ((z - c[2]) + math.copysign(d / 2, u[1])) / u[1] if abs(u[1]) > 1e-6 else 1e9) - inside
    return np.array([c[0] + u[0] * r, y + 0.04, c[2] + u[1] * r])


def road(name, p0, p1, sag, color, flags=3):
    """A cable bundle with planks lashed on top: a permanent road through the sky. The top is 2.8 m wide, both edges are lit in the road's own color."""
    p0, p1 = np.asarray(p0, float), np.asarray(p1, float); L = float(np.linalg.norm((p1 - p0)[[0, 2]])); n = max(6, int(round(L / 7.0))); f = unit((p1 - p0) * [1, 0, 1]); a_, b_ = p0 + f * 1.7, p1 - f * 1.7; t = np.linspace(0, 1, n - 1); p = a_ + (b_ - a_) * t[:, None]; sag = max(0.0, min(sag, (0.665 * (L - 3.4) - abs(p1[1] - p0[1])) / 4)); p[:, 1] -= sag * 4 * t * (1 - t); p = np.concatenate([[p0], p, [p1]])                 # level where it meets a deck
    sd = np.array([f[2], 0, -f[0]]); T_ = np.gradient(p, axis=0); T_ /= np.linalg.norm(T_, axis=1, keepdims=True); up = np.cross(T_, sd); up *= np.sign(up[:, 1:2]); arc = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]); hw = ROAD_W / 2; j = np.arange(n)

    def strip(A, B_, nn, ua, ub):
        m = mf.Mesh(np.concatenate([A, B_]), np.concatenate([np.stack([j, j + 1, n + 2 + j], 1), np.stack([j, n + 2 + j, n + 1 + j], 1)]), np.concatenate([nn, nn]), np.concatenate([np.stack([arc, np.full(n + 1, ua)], 1), np.stack([arc, np.full(n + 1, ub)], 1)])); w = (m.face_normals() * m.N[m.I].sum(1)).sum(1) < 0; m.I[w] = m.I[w][:, ::-1]
        return m
    top = strip(p + sd * hw, p - sd * hw, up, 0.0, ROAD_W); k = 0.86 + 0.24 * nz.rand01(np.arange(n + 1), seed=len(ROADS)); top.C[:, :3] = np.float32(np.tile(np.repeat(k[:, None], 3, 1), (2, 1)) * [1.12, 1.04, 0.98]); lowp = p - up * 0.34; bot = strip(lowp + sd * hw * 0.8, lowp - sd * hw * 0.8, -up, 0.0, ROAD_W)
    sides = [strip(p + sd * q * hw, lowp + sd * q * hw * 0.8, np.tile(sd * q, (n + 1, 1)), 0.0, 0.34) for q in (-1, 1)]
    s.add(mf.concat([m.copy() for m in [top, bot] + sides]), MAT["ply"], collide="mesh", visible=False, shadows=False, two_sided=True, hung=True)
    B("ply", top); B("iron", bot, DARK)
    for m in sides:
        B("iron", m, BLACK)
    c2 = p - up * 0.62
    B("iron", mf.tube([tuple(q) for q in c2], 0.34, 4, caps=False), (0.20, 0.19, 0.23))                                                                     # the bundle itself
    for q in (-1, 1):
        a, b = p + sd * q * (hw + 0.02) + up * 0.04, p + sd * q * (hw + 0.15) + up * 0.13; glow(strip(a, b, up, 0, 1), color)
    for i in range(1, n, 2):                                                                                                                                 # clamps
        B("iron", rod(p[i] + sd * (hw + 0.25) - up[i] * 0.18, p[i] - sd * (hw + 0.25) - up[i] * 0.18, 0.13), STEEL)
        for q in (-1, 1):
            glow(octa(p[i] + sd * q * (hw + 0.24) + up[i] * 0.10, 0.21), rgb(color) * 0.55 + 0.45)
    r = np.random.default_rng(len(ROADS) + 5)
    for i in r.choice(np.arange(2, n - 1), size=min(flags, n - 3), replace=False):
        rag(p[i] + sd * (hw + 0.2) - up[i] * 0.4, float(r.uniform(3.0, 5.5)), 0.9, [(0.75, 0.16, 0.14), (0.20, 0.18, 0.24), (0.86, 0.80, 0.68), (0.44, 0.30, 0.72)][int(r.integers(4))], int(i))
    slope = np.degrees(np.arctan2(np.abs(np.diff(p[:, 1])), np.linalg.norm(np.diff(p[:, [0, 2]], axis=0), axis=1))).max(); ROADS.append(dict(name=name, p=p, slope=float(slope), length=float(arc[-1])))


def toward(c, q, r):
    """A point r metres from c in plan, in the direction of q."""
    d = np.asarray(q, float)[[0, 2]] - np.asarray(c, float)[[0, 2]]; d = d / np.linalg.norm(d); return np.array([c[0] + d[0] * r, 0.0, c[2] + d[1] * r])


ND = (105.0, 165.0, 223.0)                        # decks of the NEEDLE
SG, SR = 126.0, 132.0                             # gallery and roof of the SAUCER
DD = (92.0, 110.0)                                # decks of the DOME
CD = (112.0, 168.0)                               # decks of the CROOK
HA, HB, HD = 160.0, 138.0, 104.0                  # tops of the HARP towers, side deck of the tall one
LG = 53.0                                         # gallery of the lighthouse
ROOF = 58.0                                       # roof of the hall
SHIP_TOP = 24.0                                   # platform on the ship's mast
DISH_END, NORTH_END, BATTERY = np.array([66.0, 0.0, 121.0]), np.array([14.0, 0.0, 170.0]), np.array([-10.0, 0.0, -127.0])


def build_needle():
    x, _, z = MN; ys = np.concatenate([np.arange(43.0, 226.0, 6.0), [229.0]]); band = lambda i: REDLEAD if (i // 3) % 2 == 0 else BONE                                                                                      # noqa: E731
    lattice(upright(MN, ys, [2.3 if y < 200 else 2.0 for y in ys]), 3, 0.26, 0.105, band, 90.0); B("iron", rod((x, 227, z), (x, 238.6, z), 0.16), BONE); beacon((x, 239.0, z), 0.75, 160, 60); STRIKES.append((x, 239.8, z))
    for y0 in np.arange(43.0, 228.0, 31.0):
        s.box_collider((x, y0 + 15.5, z), (2.2, 31.0, 2.2), name="metal_mast")
    B("conc", mf.cylinder(5.4, 1.3, 10).move(x, 42.4, z), DIM, "mesh"); B("iron", rod((x + 0.9, 43, z), (x + 0.9, 223, z), 0.22), BLACK)                          # the feeder cable
    for k, (y, dx, dz) in enumerate(((ND[0], 3.6, -1.0), (ND[1], -3.6, -1.0), (ND[2], 2.2, 0.0))):
        deck(x + dx, y, z + dz, 14.6 if k < 2 else 11.0, 11.0, tint=RAW, rails="", power=40)
        for q in range(3):
            a = math.radians(30 + 120 * q); B("iron", rod((x + 2 * math.cos(a), y - 6, z + 2 * math.sin(a)), (x + dx + 5 * math.cos(a), y - 0.4, z + dz + 4.6 * math.sin(a)), 0.13), STEEL)
        beacon((x - 1.2, y + 4.5, z + 2.2), 0.42, 60, 30)
    for k, (y, a, R) in enumerate([(y, a, R) for y, R in ((140.0, 56.0), (196.0, 66.0), (228.0, 76.0)) for a in (35.0, 155.0, 275.0)]):                          # guys
        q = np.array([x + R * math.sin(math.radians(a)), 0, z + R * math.cos(math.radians(a))]); q[1] = ground(q[0], q[2]); cable((x, y, z), q + [0, 0.5, 0], 2.5, 0.055, 6, (0.30, 0.29, 0.34)); B("conc", mf.box(2.0, 1.1, 2.0).move(q[0], q[1] - 0.3, q[2]), DIM, "box")
        for t in (0.33, 0.66):
            c = np.array([x, y, z]) * (1 - t) + q * t; bulb(c - [0, 2.5 * 4 * t * (1 - t), 0], color=RED, r=0.20)
    for y, a, R in ((84.0, 200, 2.4), (98.0, 20, 2.0), (128.0, 140, 2.6), (152.0, 260, 2.0), (186.0, 60, 2.2), (206.0, 200, 1.8)):                                 # drums bolted to the side
        d = np.array([math.sin(math.radians(a)), 0.1, math.cos(math.radians(a))]); p = np.array([x, y, z]) + d * 2.6; dish(frame(p, d) @ rot_x(90), R, 0.3, 2, 12, BONE, DARK, feed=False, solid=False); bulb(p + d * 1.4, color=RED, r=0.18)


def build_saucer():
    x, y0, z = MS; seg = 20; pod = lambda prof, tint, col="mesh", mat="conc": B(mat, turn(prof, seg).move(x, 0, z), tint, col)                                                                                               # noqa: E731
    pod([(7.6, y0 - 1.0), (7.6, y0 + 1.2), (5.0, y0 + 3.0), (4.1, y0 + 24), (3.4, 116.5), (3.6, 118.0)], CREAM); pod([(3.6, 118.0), (8.0, 120.5), (17.0, 124.2), (20.6, 125.2), (20.6, SG), (3.2, SG)], CREAM); pod([(3.2, SG), (3.2, 131.4)], DIM)
    for y in (58.0, 76.0, 94.0, 110.0):                                                                                                                       # red hoops on the stem
        q = [float(np.interp(v, [44.0, 65.0, 116.5], [5.0, 4.1, 3.4])) + 0.30 for v in (y, y + 2.6)]; B("iron", turn([(q[0] - 0.4, y), (q[0], y), (q[1], y + 2.6), (q[1] - 0.4, y + 2.6)], seg).move(x, 0, z), REDLEAD)
    r = 14.6; n = 16; w = 2 * r * math.tan(math.pi / n) + 0.02; doors = (1, 5, 9, 13)
    for k in range(n):
        a = 360.0 * k / n; M = at(x, SG, z, a) @ translate(0, 0, r)
        if k in doors:
            bx("conc", M, w, 1.7, 0.35, 0, 3.7, 0, CREAM, "box"); lamp(on(M, (0, 3.2, 1.4)), HOT, 18, 13); bulb(on(M, (0, 3.45, 0.32)), color=AMBER, r=0.2)
            for q in (-1, 1):
                bx("iron", M, 0.35, 3.7, 0.45, q * (w / 2 - 0.2), 0, 0, REDLEAD, "box")
            continue
        bx("conc", M, w, 0.95, 0.35, 0, 0, 0, CREAM, "box"); bx("conc", M, w, 1.5, 0.35, 0, 3.9, 0, CREAM, "box"); s.box_collider(on(M, (0, 2.4, 0)), (w, 3.0, 0.2), rotation=M[:3, :3], name="glass_window")
        for q, c in ((-1, 1.0), (1, 0.82)):
            pts = [(q * 0.1, 0.95, 0.02), (q * (w / 2 - 0.12), 0.95, 0.02), (q * (w / 2 - 0.12), 3.9, 0.02), (q * 0.1, 3.9, 0.02)]; glow(mf.quad(*pts).transform(M), np.array([1.0, 0.70, 0.30]) * (c if k % 5 else 0.55))
        bar(M, (0, 0.95, 0.06), (0, 3.9, 0.06), 0.09, BLACK); bar(M, (-w / 2, 2.6, 0.06), (w / 2, 2.6, 0.06), 0.06, BLACK); bar(M, (w / 2, 0.9, 0.05), (w / 2, 4.0, 0.05), 0.14, BLACK)
    pod([(3.0, 131.38), (15.0, 131.38), (15.6, 131.7), (15.3, SR), (0.0, SR)], DIM); neon([(x + 20.75 * math.sin(q), SG - 0.25, z + 20.75 * math.cos(q)) for q in np.linspace(0, 2 * math.pi, 33)[:-1]], AMBER, 0.13, True)
    neon([(x + 15.75 * math.sin(q), 131.7, z + 15.75 * math.cos(q)) for q in np.linspace(0, 2 * math.pi, 29)[:-1]], RED, 0.10, True)
    for k in range(6):
        a = math.radians(60 * k + 20); lamp((x + 9 * math.sin(a), SG + 3.6, z + 9 * math.cos(a)), HOT, 26, 14); bulb((x + 9 * math.sin(a), SG + 4.5, z + 9 * math.cos(a)), color=AMBER, r=0.26)
    # rail round the gallery with gaps where a road or a pad arrives
    gaps = [math.degrees(math.atan2(q[0] - x, q[2] - z)) % 360 for q in (DISH_END, MC)] + [270.0, 180.0 + 25]
    for k in range(24):
        a0, a1 = 15.0 * k, 15.0 * (k + 1); mid = (a0 + 7.5) % 360
        if any(abs((mid - g + 180) % 360 - 180) < 13 for g in gaps):
            continue
        q0, q1 = (np.array([x + 20.3 * math.sin(math.radians(a)), SG, z + 20.3 * math.cos(math.radians(a))]) for a in (a0, a1))
        for h in (0.55, 1.05):
            B("iron", rod(q0 + [0, h, 0], q1 + [0, h, 0], 0.05), STEEL)
        B("iron", rod(q0, q0 + [0, 1.1, 0], 0.06), STEEL)
    # the studio: desks round the core, a sofa, records on the floor
    for k, a in enumerate((20, 80, 200, 260)):
        M = at(x, SG, z, a) @ translate(0, 0, 5.2); bx("iron", M, 3.0, 0.95, 1.0, 0, 0, 0, (0.20, 0.19, 0.24), "box"); m = mf.quad((-1.4, 0.98, -0.35), (1.4, 0.98, -0.35), (1.4, 1.35, 0.35), (-1.4, 1.35, 0.35)); B("iron", outward(m, on(np.eye(4), (0, 0, 0))).transform(M), BLACK)
        for i in range(7):
            glow(octa(on(M, (-1.2 + 0.4 * i, 1.24, 0.05)), 0.07), [RED, AMBER, CYAN][(i + k) % 3])
    for a, k in ((150, 0), (320, 1)):
        q = (x + 11.6 * math.sin(math.radians(a)), z + 11.6 * math.cos(math.radians(a))); amp(q[0], SG, q[1], a + 180, 1.65, 1.9, (0.17, 0.15, 0.19)); crate_stack(x + 11.4 * math.sin(math.radians(a + 17)), SG, z + 11.4 * math.cos(math.radians(a + 17)), a, 2, 30 + k)
    for k, (a, c) in enumerate(((0, "p_skull"), (50, "p_mast"), (110, "p_bolt"), (170, "p_eye"), (230, "p_horn"), (290, "p_crow"))):
        d = np.array([math.sin(math.radians(a)), 0, math.cos(math.radians(a))]); decal(np.array([x, SG + 3.2, z]) + d * 3.2, d, 2.0, c, off=0.06, aspect=0.78)
    sofa(x + 9.5, SG, z - 6.0, 235, (0.55, 0.16, 0.18)); sofa(x - 8.5, SG, z + 7.0, 45, (0.30, 0.22, 0.48))
    # antenna on the roof
    pod([(3.4, SR), (3.4, SR + 2.6), (0, SR + 2.6)], REDLEAD, "mesh", "iron"); ys = np.linspace(SR + 2.6, 171.0, 9); lattice(upright(MS, ys, np.linspace(1.5, 0.6, 9)), 3, 0.17, 0.08, lambda i: BONE if i % 2 else REDLEAD, 30.0); s.box_collider((x, 153.0, z), (1.6, 38.0, 1.6), name="metal_mast"); B("iron", rod((x, 170, z), (x, 176.0, z), 0.12), BONE)
    beacon((x, 176.4, z), 0.65, 130, 50); STRIKES.append((x, 177.1, z))
    for k in range(4):
        a = math.radians(90 * k + 62); d = np.array([math.sin(a), 0.25, math.cos(a)]); p = np.array([x, SR + 1.9, z]) + d * 3.2; horn(p, d, 3.4, 1.5, BONE if k % 2 else REDLEAD)
    for k, a in enumerate((35, 118, 300)):
        d = np.array([math.sin(math.radians(a)), 0.35, math.cos(math.radians(a))]); dish(frame(np.array([x, SR + 2.2, z]) + d * [12.4, 1, 12.4], d) @ rot_x(90), 2.6, 0.26, 2, 12, BONE, DARK, solid=False); B("iron", mf.box(0.5, 2.2, 0.5).move(x + 12.0 * d[0] / 1.0, SR, z + 12.0 * d[2]), DARK, "box")


def build_dome():
    x, y0, z = MD; ys = [y0 - 0.5, 60.0, 76.0, DD[0], DD[1] - 0.4]; hs = [20.0, 15.4, 12.2, 9.4, 7.2]; lattice(upright(MD, ys, hs), 8, tint=lambda i: (0.36, 0.34, 0.44), phase=22.5, skip=1, brace=0.17, legbox=0.85, solid_legs=True)
    for k in range(8):                                                                                                                                           # arched knees between the legs, and feet
        a0, a1 = math.radians(22.5 + 45 * k), math.radians(67.5 + 45 * k); p0, p1 = (np.array([x + 17.2 * math.cos(a), 52.0, z + 17.2 * math.sin(a)]) for a in (a0, a1)); q = np.array([x + 14.6 * math.cos((a0 + a1) / 2), 60.0, z + 14.6 * math.sin((a0 + a1) / 2)]); B("iron", rod(p0, q, 0.22), (0.36, 0.34, 0.44)); B("iron", rod(p1, q, 0.22), (0.36, 0.34, 0.44))
        f = (x + 20 * math.cos(a0), y0 - 0.6, z + 20 * math.sin(a0)); B("conc", mf.box(2.6, 1.8, 2.6).move(*f), DIM, "box"); bulb((f[0], y0 + 1.5, f[2]), color=VIOLET, r=0.26)
    B("conc", turn([(4.6, y0 - 0.6), (4.6, y0 + 1.4), (2.6, y0 + 2.2), (2.0, DD[1])], 10).move(x, 0, z), DIM, "mesh")
    t = np.linspace(0, 1, 108); ang = t * 2 * math.pi * 11; hy = 46.0 + t * 44.0; neon(list(zip(x + 3.4 * np.cos(ang), hy, z + 3.4 * np.sin(ang))), VIOLET, 0.17)
    for y, R in ((47.0, 9.0), (49.6, 8.2)):
        B("iron", mf.torus(R, 0.42, 18, 5).move(x, y, z), OXIDE)
    for k in range(4):
        a = math.radians(90 * k); B("iron", rod((x + 2.2 * math.cos(a), 48.3, z + 2.2 * math.sin(a)), (x + 8.8 * math.cos(a), 48.3, z + 8.8 * math.sin(a)), 0.16), BLACK)
    for y in (54.0, 68.0, 84.0):
        lamp((x, y, z + 4.5), VIOLET, 150, 36); lamp((x, y + 5, z - 4.5), VIOLET, 150, 36)
    for y, r0, r1 in ((DD[0], 2.4, 13.5), (DD[1], 2.0, 15.5)):                                                                                                 # two round decks
        m = turn([(r1, y - 0.35), (r1, y), (r0, y)], 16).move(x, 0, z); B("ply", m, RAW, "mesh"); B("iron", turn([(r0, y - 0.4), (r1 - 0.1, y - 0.36)], 16).move(x, 0, z), DARK, "mesh"); neon([(x + (r1 + 0.1) * math.sin(q), y - 0.18, z + (r1 + 0.1) * math.cos(q)) for q in np.linspace(0, 2 * math.pi, 25)[:-1]], VIOLET, 0.10, True)
        for k in range(4):
            a = math.radians(45 + 90 * k); p = (x + (r1 - 1.0) * math.sin(a), y, z + (r1 - 1.0) * math.cos(a)); B("iron", rod(p, (p[0], y + 2.6, p[2]), 0.07), BLACK); bulb((p[0], y + 2.7, p[2]), color=AMBER, r=0.22); lamp((p[0], y + 2.6, p[2]), AMBER, 22, 14)
    prof = [(2.4, 114.6), (11.4, 115.6), (13.8, 117.4), (13.6, 120.5), (11.8, 124.6), (8.4, 128.2), (4.0, 130.6), (0.0, 131.4)]; B("paint", mf.lathe(prof, 20).move(x, 0, z), VERDI, "mesh")
    for k in range(8):
        a = math.radians(45 * k); B("iron", rod((x + 6.5 * math.sin(a), DD[1], z + 6.5 * math.cos(a)), (x + 9.0 * math.sin(a), 115.6, z + 9.0 * math.cos(a)), 0.18), (0.36, 0.34, 0.44), "mesh")
        ar = [(x + (r_ + 0.10) * math.sin(a), y_ + 0.10, z + (r_ + 0.10) * math.cos(a)) for r_, y_ in prof[2:]]; B("iron", mf.tube(ar, 0.16, 3, caps=False), OXIDE)
    B("iron", turn([(1.5, 130.8), (1.5, 132.0), (0.5, 133.0), (0.16, 140.6)], 8).move(x, 0, z), OXIDE, "mesh"); beacon((x, 141.2, z), 0.65, 120, 50); STRIKES.append((x, 141.9, z)); glow(mf.icosphere(0.9, 1).move(x, 134.6, z), VIOLET)


NECK = None


def neck_path():
    """The harp's neck: down from the tall tower in an S, flat in the middle, down to the short one."""
    global NECK
    if NECK is None:
        d = MB - MA; w = lambda t, y, o=0.0: (MA[0] + d[0] * t + o * d[2] / 72.0, y, MA[2] + d[2] * t - o * d[0] / 72.0)                                         # noqa: E731
        NECK = spline([w(0.05, HA + 0.03), (w(0.16, 154.6)), w(0.32, 148.0, 1.2), w(0.52, 145.0, 1.8), w(0.70, 144.6, 1.2), w(0.86, 141.2), w(0.95, HB + 0.03)], ds=4.0)
    return NECK


def build_harp():
    for M_, top, h0, h1, step in ((MA, HA, 4.2, 2.7, 9.0), (MB, HB, 3.9, 2.7, 9.0)):
        n = int(round((top - M_[1]) / step)); ys = np.linspace(M_[1] - 0.6, top - 0.5, n + 1); hs = h1 + (h0 - h1) * np.linspace(1, 0, n + 1) ** 1.6; lattice(upright(M_, ys, hs), 4, 0.30, 0.13, lambda i: BONE if i % 4 else REDLEAD, 45.0)
        for a, b in zip(ys[:-1:2], np.append(ys[2::2], ys[-1])[:len(ys[:-1:2])]):
            s.box_collider((M_[0], (a + b) / 2, M_[2]), (3.4, b - a, 3.4), name="metal_mast")
        B("conc", mf.box(9.0, 1.9, 9.0).move(M_[0], M_[1] - 1.0, M_[2]), DIM, "box"); deck(M_[0], top, M_[2], 9.6, 9.6, tint=RAW, power=40)
        B("iron", rod((M_[0] - 3.6, top, M_[2] - 3.6), (M_[0] - 3.6, top + 8.0, M_[2] - 3.6), 0.13), BONE); beacon((M_[0] - 3.6, top + 8.4, M_[2] - 3.6), 0.6, 100, 44); STRIKES.append((M_[0] - 3.6, top + 9.1, M_[2] - 3.6))
    deck(MA[0], HD, MA[2] + 4.0, 10.0, 11.0, tint=RAW, power=40)
    # the neck you can run along, a beam of riveted plate
    p = neck_path(); n = len(p); t = np.gradient(p, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True); sd = np.cross([0, 1.0, 0], t); sd /= np.linalg.norm(sd, axis=1, keepdims=True); up = np.cross(t, sd); q = np.linspace(0, math.pi, n); dp = 1.6 + 1.8 * np.sin(q); ring = [p + sd * 1.7, p - sd * 1.7, p - sd * 1.1 - up * dp[:, None], p + sd * 1.1 - up * dp[:, None]]; L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]); ms = []
    for k in range(4):
        A, B_ = ring[k], ring[(k + 1) % 4]; nn = [up, -sd, -up, sd][k]; w = [3.4, 2, 2.2, 2][k]; m = mf.Mesh(np.concatenate([A, B_]), np.array([v for i in range(n - 1) for v in ((i, i + 1, n + i + 1), (i, n + i + 1, n + i))]), np.concatenate([nn, nn]), np.concatenate([np.stack([L, 0 * L], 1), np.stack([L, 0 * L + w], 1)])); f = (m.face_normals() * m.N[m.I].sum(1)).sum(1) < 0; m.I[f] = m.I[f][:, ::-1]; ms.append(m)
    B("iron", mf.concat(ms), BONE, "mesh")
    for q_ in (-1, 1):
        neon([tuple(v) for v in p[::2] + sd[::2] * q_ * 1.78 + [0, 0.05, 0]], CYAN, 0.08)
    # the sound box between the feet, and the strings
    a, b = np.array([MA[0], 58.0, MA[2]]), np.array([MB[0], 60.0, MB[2]]); d = unit(b - a); B("ply", mf.beam(tuple(a), tuple(b), 3.0, 2.2), (0.72, 0.46, 0.34), "box")
    for k in range(13):
        f = (k + 1.4) / 14.8; i = f * (n - 1); i0 = int(i); hi = p[i0] * (1 - i + i0) + p[min(i0 + 1, n - 1)] * (i - i0) - [0, 2.6, 0]; lo = a + (b - a) * np.clip(((hi - a) @ (b - a)) / ((b - a) @ (b - a)), 0.05, 0.95) + [0, 1.1, 0]; glow(rod(lo, hi, 0.075), [CYAN, WHITE, VIOLET][k % 3]); B("iron", octa(lo + [0, 0.2, 0], 0.4), BLACK)
    for f in (0.2, 0.5, 0.8):
        lamp(a + (b - a) * f + [0, 5, 0], CYAN, 80, 32); lamp(p[int(f * (n - 1))] - [0, 9, 0], CYAN, 80, 32)


def build_crook():
    x, y0, z = MC; ys = [y0 - 0.6, 62.0, 75.0, 88.0, 100.0, CD[0] - 0.4]; hs = [15.5, 12.0, 9.0, 6.7, 5.2, 4.4]; lattice(upright(MC, ys, hs), 4, tint=lambda i: OXIDE if i % 2 else RUSTY, legbox=0.9, brace=0.19, solid_legs=True)
    ys = np.linspace(CD[0] - 0.4, CD[1] - 0.4, 9); lattice(upright(MC, ys, np.linspace(4.4, 3.2, 9)), 4, 0.27, 0.13, lambda i: RUSTY if i % 2 else OXIDE); s.box_collider((x, 140.0, z), (3.6, 56.0, 3.6), name="metal_mast")
    cv = np.asarray(mf.catmull_rom([(x, 167.6, z), (x - 0.6, 176.0, z), (x - 5.0, 183.6, z + 0.8), (x - 13.0, 186.0, z + 2.0), (x - 21.0, 181.5, z + 3.0), (x - 26.0, 172.5, z + 3.6)], 2)); tn = np.gradient(cv, axis=0); tn /= np.linalg.norm(tn, axis=1, keepdims=True)      # its head, broken over
    nodes = [(c, h, unit(np.cross([0, 0, 1.0], t)), (0, 0, 1)) for c, t, h in zip(cv, tn, np.linspace(3.2, 1.5, len(cv)))]; lattice(nodes, 4, 0.24, 0.11, lambda i: RUSTY if i % 2 else OXIDE)
    for a, b in zip(cv[:-1:2], cv[2::2]):
        d = unit(b - a); s.box_collider(tuple((a + b) / 2), (2.4, 2.4, float(np.linalg.norm(b - a))), rotation=look_rotation(d, (0, 0, 1)), name="metal_mast")
    tip = cv[-1]; cable(tip, tip - [0.5, 9.0, 0], 0.0, 0.10, 2, BLACK); dish(frame(tip - [0.5, 11.5, 0], unit((-0.7, -0.45, 0.55))) @ rot_x(90), 3.6, 0.28, 2, 14, (0.80, 0.52, 0.38), RUSTY, solid=False); top = cv[int(np.argmax(cv[:, 1]))]; beacon(top + [0, 3.2, 0], 0.6, 120, 50, 1.4); STRIKES.append(tuple(top + [0, 4.0, 0]))
    deck(x, CD[0], z, 19.0, 19.0, tint=(0.80, 0.70, 0.62), power=40); deck(x + 0.8, CD[1], z, 12.6, 9.4, tint=(0.80, 0.70, 0.62), power=40); beacon((x + 6.4, CD[1] + 2.0, z - 4.0), 0.35, 45, 26, 2.0)
    for q in range(4):
        a = math.radians(45 + 90 * q); f = (x + 15.5 * math.cos(a), y0 - 1.2, z + 15.5 * math.sin(a)); B("conc", mf.box(3.2, 2.4, 3.2).move(*f), DIM, "box")
    for k, (y, dx, dz, L) in enumerate(((108.0, 5.0, 4.0, 9.0), (97.0, -5.5, 5.0, 7.0), (150.0, 3.5, 3.5, 8.0), (166.0, 5.0, 4.5, 11.0), (181.0, -8.0, 2.0, 8.0), (128.0, 4.0, -3.5, 6.0))):
        rag((x + dx, y, z + dz), L, 1.7, [(0.75, 0.16, 0.14), (0.20, 0.18, 0.24), (0.86, 0.80, 0.68)][k % 3], 40 + k)


def build_lighthouse():
    x, y0, z = LAMP_AT; seg = 16; g = lambda prof, tint, col="mesh", mat="conc": B(mat, turn(prof, seg).move(x, 0, z), tint, col)                                                                                              # noqa: E731
    g([(5.6, y0 - 1.5), (5.6, y0 + 0.8), (4.3, y0 + 0.8), (4.05, y0 + 6.5)], CREAM); g([(4.05, y0 + 6.5), (3.75, y0 + 12.5)], (0.24, 0.22, 0.28)); g([(3.75, y0 + 12.5), (3.5, y0 + 18.0)], CREAM); g([(3.5, y0 + 18.0), (3.4, LG - 2.0), (6.2, LG - 0.6), (6.2, LG - 0.28), (0.0, LG - 0.28)], (0.24, 0.22, 0.28))
    glow(turn([(2.5, LG + 0.5), (2.5, LG + 3.6)], 10).move(x, 0, z), (1.0, 0.90, 0.62)); g([(2.75, LG - 0.4), (2.75, LG + 0.5)], REDLEAD, "mesh", "iron"); s.box_collider((x, LG + 2.0, z), (4.4, 4.0, 4.4), name="glass_lamp"); g([(3.3, LG + 3.6), (3.3, LG + 3.9), (1.2, LG + 5.6), (0.3, LG + 6.2), (0.12, LG + 9.0)], REDLEAD, "mesh", "iron"); STRIKES.append((x, LG + 9.8, z))
    for k in range(8):
        a = math.radians(45 * k); B("iron", rod((x + 2.6 * math.sin(a), LG + 0.4, z + 2.6 * math.cos(a)), (x + 2.6 * math.sin(a), LG + 3.7, z + 2.6 * math.cos(a)), 0.08), BLACK)
    c = toward(LAMP_AT, MC, 8.4); yaw = math.degrees(math.atan2(MC[0] - x, MC[2] - z)); deck(c[0], LG, c[2], 7.0, 8.0, yaw, tint=RAW, lampc=None); B("iron", rod((c[0], LG - 0.5, c[2]), (x, LG - 9.0, z), 0.2), DARK); lamp((x, LG + 2.2, z), (1.0, 0.88, 0.6), 260, 60); halo((x, LG + 2.0, z), 13.0, (1.0, 0.86, 0.55), 0.42)
    e = np.array([MS[0], SG + 1.0, MS[2]]); d = unit(e - [x, LG + 2.0, z]); light_beam(np.array([x, LG + 2.0, z]) + d * 2.6, np.array([x, LG + 2.0, z]) + d * 214.0, 1.1, 13.0, (1.0, 0.90, 0.62), 0.36, 0.03, 3); d2 = unit(d * [-1, 0.3, -1]); light_beam(np.array([x, LG + 2.0, z]) + d2 * 2.6, np.array([x, LG + 2.0, z]) + d2 * 170.0, 1.1, 11.0, (1.0, 0.90, 0.62), 0.26, 0.0, 3)
    for k, (h, a) in enumerate(((4.0, 60), (9.5, 150), (15.0, 40))):
        q = math.radians(a); r = 4.2 - 0.045 * h; M = at(x + r * math.sin(q), y0 + h, z + r * math.cos(q), a); glow(mf.quad((-0.4, 0, 0.04), (0.4, 0, 0.04), (0.4, 1.3, 0.04), (-0.4, 1.3, 0.04)).transform(M), AMBER)
    a = math.radians(60); M = at(x + 4.32 * math.sin(a), y0 + 0.8, z + 4.32 * math.cos(a), 60); bx("iron", M, 1.5, 2.6, 0.2, 0, 0, 0, REDLEAD)


def build_roads():
    up = lambda q, y: np.array([q[0], y + 0.04, q[2]])                                                                                                              # noqa: E731
    road("A needle top to harp", edge(MN, MA, ND[2]), edge(MA, MN, HA), 5.0, YELLOW); road("B needle top to crook head", edge(MN, MC, ND[2]), edge(MC, MN, CD[1]), 6.0, WHITE)
    road("C needle to saucer roof", edge(MN, MS, ND[1]), up(toward(MS, MN, 14.4), SR), 7.0, AMBER); road("D needle to dome", edge(MN, MD, ND[1]), up(toward(MD, MN, 14.8), DD[1]), 7.0, VIOLET)
    e = np.append(DISH_END[[0, 2]], 0); g = ground(DISH_END[0], DISH_END[2]); road("E saucer to dish field", up(toward(MS, DISH_END, 20.0), SG), np.array([DISH_END[0], g + 0.65, DISH_END[2]]), 13.0, RED, 5)
    road("F crook to lighthouse", edge(MC, LAMP_AT, CD[0]), up(toward(LAMP_AT, MC, 11.6), LG), 6.0, YELLOW); road("G crook to the wreck", edge(MC, SHIP_MAST, CD[0]), up(toward(SHIP_MAST, MC, 3.0), SHIP_TOP), 12.0, CYAN, 5)
    hr = np.array([96.0, 0, 26.0]); road("H harp to hall roof", edge(MA, hr, HD), np.array([hr[0], ROOF + 0.05, hr[2] - 6.0]), 9.0, WHITE); g = ground(NORTH_END[0], NORTH_END[2]); road("I dome to north gate", up(toward(MD, NORTH_END, 13.0), DD[0]), np.array([NORTH_END[0], g + 0.65, NORTH_END[2]]), 10.0, VIOLET, 5)
    road("J needle to south battery", edge(MN, BATTERY, ND[0]), np.array([BATTERY[0], BAT_ROOF + 0.05, BATTERY[2] + 3.0]), 8.0, RED); road("K saucer to crook", up(toward(MS, MC, 20.2), SG), edge(MC, MS, CD[0]), 9.0, AMBER); road("L harp to dome", edge(MB, MD, HB), up(toward(MD, MB, 14.8), DD[1]), 9.0, CYAN)
    for q, fr in ((DISH_END, MS), (NORTH_END, MD)):                                                                                                                 # anchor blocks
        g = ground(q[0], q[2]); M = at(q[0], g, q[2], math.degrees(math.atan2(q[0] - fr[0], q[2] - fr[2]))); bx("conc", M, 6.4, 2.6, 6.0, 0, -2.0, 0.8, CREAM, "box")
        for a in (-1, 1):
            bx("conc", M, 1.0, 1.6, 6.0, a * 2.7, 0.6, 0.8, DIM, "box"); bulb(on(M, (a * 2.7, 2.5, 3.0)), color=AMBER, r=0.22)
        lamp((q[0], g + 3.2, q[2] + 2.4), AMBER, 40, 18)
    bad = [r for r in ROADS if r["slope"] > 35.0]; print("  roads: %d, %.0f m in all, steepest %.1f degrees%s" % (len(ROADS), sum(r["length"] for r in ROADS), max(r["slope"] for r in ROADS), "  TOO STEEP: " + ", ".join(r["name"] for r in bad) if bad else ""))


SHIP_MAST = np.array([54.0, 0.0, -186.0])
BAT_ROOF = 54.0


# =============================================================================================== the generator hall
def build_hall():
    x0, x1, z0, z1, y = HALL; H_ = ROOF - y; B("conc", mf.box(x1 - x0 + 5, 1.2, z1 - z0 + 5).move((x0 + x1) / 2, y - 1.16, (z0 + z1) / 2), DIM, "box")
    for z, q in ((z0, -1), (z1, 1)):                                                                                                                              # long walls: ten bays of tall windows
        for k in range(10):
            a = x0 + 6.0 * k; door = k in (2, 7); lit = k not in (4, 5) and not door; M = translate(a + 3.0, y, z); w = 3.8
            for e in (-1, 1):
                bx("brick", M, (6.0 - w) / 2, H_ - 0.5, 0.7, e * (w / 2 + (6.0 - w) / 4), 0, 0, CREAM, "box")
            bx("brick", M, w, H_ - 0.5 - 11.6, 0.7, 0, 11.6, 0, CREAM, "box"); bx("conc", M, 0.9, H_ - 0.4, 0.34, -3.0, 0, q * 0.5, DIM)
            if not door:
                bx("brick", M, w, 2.4, 0.7, 0, 0, 0, CREAM, "box")
            if lit:
                c = [1.0, 0.80, 0, 0.92, 0, 0, 0.70, 0, 0.86, 1.0][k]; glow(mf.quad((-w / 2, 2.4, 0.0), (w / 2, 2.4, 0.0), (w / 2, 11.6, 0.0), (-w / 2, 11.6, 0.0)).transform(M), np.array([1.0, 0.66, 0.26]) * c); s.box_collider((a + 3.0, y + 7.0, z), (w, 9.2, 0.2), name="glass_window")
                for h in (4.7, 7.0, 9.3):
                    bar(M, (-w / 2, h, q * 0.05), (w / 2, h, q * 0.05), 0.06, BLACK); bar(M, (-w / 2, h, -q * 0.05), (w / 2, h, -q * 0.05), 0.06, BLACK)
                for h in (-0.65, 0.65):
                    bar(M, (h, 2.4, q * 0.05), (h, 11.6, q * 0.05), 0.06, BLACK)
                if k % 2:
                    lamp((a + 3.0, y + 6.5, z + q * 2.2), (1.0, 0.66, 0.28), 70, 22)
            elif door:
                bx("iron", M, w + 0.4, 0.5, 1.0, 0, 5.4, 0, YELLOW, "box"); bx("brick", M, w, 11.6 - 5.9, 0.6, 0, 5.9, 0, CREAM, "box"); bulb((a + 3.0, y + 6.4, z + q * 0.9), color=RED, r=0.24); lamp((a + 3.0, y + 5.0, z + q * 2.0), HOT, 30, 14)
    for x, q in ((x0, -1), (x1, 1)):                                                                                                                              # the ends stand open: 16 m wide, 13 m high
        for (a, b) in ((z0, 4.0), (20.0, z1)):
            B("brick", mf.box(0.7, H_ - 0.5, b - a - 0.7).move(x, y, (a + b) / 2 + (0.35 if a < 0 else -0.35)), CREAM, "box")
        B("brick", mf.box(0.7, H_ - 0.5 - 13.0, 16.0).move(x, y + 13.0, 12.0), CREAM, "box")
        for z in (3.6, 20.4):
            B("iron", mf.box(1.1, 13.2, 0.8).move(x, y, z), YELLOW, "box")
        B("iron", mf.box(1.1, 0.8, 17.6).move(x, y + 13.0, 12.0), YELLOW, "box"); neon([(x + q * 0.62, y + 0.4, 4.1), (x + q * 0.62, y + 12.9, 4.1), (x + q * 0.62, y + 12.9, 19.9), (x + q * 0.62, y + 0.4, 19.9)], AMBER, 0.12); lamp((x + q * 3.0, y + 11.5, 12.0), AMBER, 120, 30)
        mural(0 if q < 0 else 2, (x + q * 0.42, y + 6.4, 25.2), (q, 0, 0), 8.2, 10.4, 3); mural(3 if q < 0 else 1, (x + q * 0.42, y + 6.4, -1.2), (q, 0, 0), 8.2, 10.4, 3)
    holes = ((78.0, 90.0), (102.0, 114.0)); zh = (7.0, 17.0); T = lambda a, b, c, d: B("conc", mf.box(b - a, 0.5, d - c).move((a + b) / 2, ROOF - 0.5, (c + d) / 2), (0.80, 0.79, 0.84), "box")                                       # noqa: E731
    T(x0 - 0.6, x1 + 0.6, z0 - 0.6, zh[0]); T(x0 - 0.6, x1 + 0.6, zh[1], z1 + 0.6)
    for a, b in ((x0 - 0.6, holes[0][0]), (holes[0][1], holes[1][0]), (holes[1][1], x1 + 0.6)):
        T(a, b, *zh)
    for a, b in holes:                                                                                                                                             # two open skylights
        for q in zh:
            B("iron", mf.box(b - a + 0.6, 0.5, 0.3).move((a + b) / 2, ROOF, q), YELLOW, "box")
        for q in (a, b):
            B("iron", mf.box(0.3, 0.5, zh[1] - zh[0]).move(q, ROOF, 12.0), YELLOW, "box")
        light_beam(((a + b) / 2, ROOF - 0.5, 12.0), ((a + b) / 2 + 6, ROOF + 30.0, 14.0), 5.0, 8.0, (1.0, 0.72, 0.34), 0.16, 0.0, 3); lamp(((a + b) / 2, ROOF - 5.0, 12.0), HOT, 150, 26)
    for (cx, cz, w, d) in ((x0 - 0.35, 12.0, 0.5, 37.2), (x1 + 0.35, 12.0, 0.5, 37.2), (96.0, z1 + 0.35, 60.2, 0.5)):
        B("brick", mf.box(w, 0.9, d).move(cx, ROOF, cz), DIM, "box")
    for (px, pz, ph) in ((72.0, 26.0, 2.4), (120.0, 1.0, 3.0), (118.0, 25.0, 2.0)):
        B("iron", mf.box(4.4, ph, 3.2).move(px, ROOF, pz), (0.62, 0.62, 0.70), "box"); B("iron", mf.cylinder(1.2, 0.5, 9).move(px, ROOF + ph, pz), DARK)
    for k, (tx, tz) in enumerate(((78.0, 1.6), (96.0, 22.6), (114.0, 1.6))):                                                                                    # three big generators
        c = [VERDI, OXIDE, (0.36, 0.40, 0.66)][k]; B("conc", mf.box(12.0, 1.4, 6.6).move(tx, y, tz), DIM, "box"); m = turn([(0.0, -5.0), (1.6, -5.0), (1.6, -4.2), (3.3, -4.0), (3.3, 1.6), (2.5, 1.8), (2.5, 3.6), (1.0, 3.8), (1.0, 5.2), (0.0, 5.2)], 14).rotate(z=90).move(tx, y + 4.2, tz); B("iron", m, c, "mesh")
        for q in np.arange(-1.4, 4.0, 0.9):
            B("iron", mf.torus(3.42, 0.13, 14, 3).rotate(z=90).move(tx + q, y + 4.2, tz), DARK)
        for q in (-1, 1):
            bx("iron", translate(tx, y, tz), 0.8, 2.2, 5.4, q * 3.0, 1.4, 0, DARK)
        glow(mf.torus(2.62, 0.10, 14, 3).rotate(z=90).move(tx - 2.7, y + 4.2, tz), CYAN); lamp((tx - 3.0, y + 5.0, tz + (4.6 if tz < 12 else -4.6)), CYAN, 40, 14)
    for z, q in ((-3.7, 1), (27.7, -1)):                                                                                                                         # catwalks and stairs
        B("grate", mf.box(56.0, 0.10, 3.0).move(96.0, y + 5.9, z), RAW); s.box_collider((96.0, y + 5.9, z), (56.0, 0.2, 3.0), name="metal_catwalk"); B("iron", mf.box(56.0, 0.35, 0.16).move(96.0, y + 5.62, z + q * 1.5), YELLOW)
        for k in range(8):
            bar(np.eye(4), (71.0 + 7.0 * k, y + 5.8, z - q * 1.2), (71.0 + 7.0 * k, y + 8.6, z - q * 2.0), 0.07, BLACK)
        sx = 70.0 if q > 0 else 122.0; e = 1 if q > 0 else -1; st = mf.stairs(2.4, 6.0, 9.6, steps=16, solid=False).rotate(y=90 * e).move(sx + 4.8 * e - 2.0 * e, y, z + q * 2.9); rm = mf.wedge(2.4, 6.0, 9.6).rotate(y=90 * e).move(sx + 4.8 * e - 2.0 * e, y, z + q * 2.9); BIN.setdefault(("iron", "ramp"), []).append((colored(st, DIM), rm))
        STAIRS.append((sx, e, z, q))
    for z in (-5.0, 29.0):
        B("iron", mf.box(58.0, 0.7, 0.5).move(96.0, y + 11.4, z), DARK)
    for e in (-0.9, 0.9):
        B("iron", mf.box(0.7, 1.1, 34.0).move(95.0 + e, y + 12.0, 12.0), YELLOW, "box")
    B("iron", mf.box(3.0, 1.5, 2.6).move(95.0, y + 13.1, 5.0), (0.62, 0.62, 0.70)); cable((95.0, y + 12.2, 5.0), (95.0, y + 8.8, 5.0), 0, 0.07, 2); B("iron", octa((95.0, y + 8.4, 5.0), 0.5), YELLOW)
    cx, cz = CHIMNEY; g = ground(cx, cz); B("brick", turn([(3.4, g - 1.0), (3.4, g + 2.0), (2.9, g + 2.2), (1.9, 88.0), (2.4, 88.4), (2.4, 90.0), (1.5, 90.0)], 12).move(cx, 0, cz), DIM, "mesh"); B("iron", rod((cx + 1.9, 86.0, cz), (cx + 1.9, 95.0, cz), 0.10), BONE); STRIKES.append((cx + 1.9, 95.4, cz)); beacon((cx - 1.9, 91.0, cz), 0.4, 50, 30)
    for q in (70.0, 80.0):
        B("brick", turn([(2.42, q), (2.42, q + 1.6)], 12).move(cx, 0, cz), REDLEAD)


CHIMNEY, STAIRS = (135.0, -4.0), []


# =============================================================================================== the wreck
def hull(M, st, tint, inner):
    """Half a ship from its stations (z, half beam at the deck, half beam at the bilge, keel, deck height): outer and inner skin."""
    P_ = []
    for (z, hb, bb, ky, dy) in st:
        P_ += [(-hb, dy + 1.0, z), (-hb, dy - 2.2, z), (-bb, ky + 2.0, z), (-bb * 0.55, ky, z), (bb * 0.55, ky, z), (bb, ky + 2.0, z), (hb, dy - 2.2, z), (hb, dy + 1.0, z)]
    P_ = np.array(P_, float); I_ = np.array([v for i in range(len(st) - 1) for j in range(7) for a in [i * 8 + j] for v in ((a, a + 1, a + 9), (a, a + 9, a + 8))]).reshape(-1, 3); m = mf.Mesh(P_[I_].reshape(-1, 3), np.arange(I_.size).reshape(-1, 3), None, P_[I_].reshape(-1, 3)[:, [2, 1]]); outward(m, (0, 4.0, 12.0)); m.recompute_normals(False)
    y = m.P[:, 1]; c = np.where(y[:, None] > 6.6, rgb(tint), np.where(y[:, None] > 0.4, rgb(tint) * 0.8, np.array([0.50, 0.17, 0.12]))); i2 = mf.Mesh(m.P - m.N * 0.16, m.I[:, ::-1].copy(), -m.N, m.UV); m.C[:, :3] = np.float32(c); B("iron", m.transform(M), None, "mesh"); B("iron", i2.transform(M), inner)


def build_ship():
    ax = np.array([0.8, 0.0, 0.6]); yaw = math.degrees(math.atan2(ax[0], ax[2])); C = np.asarray(SHIP, float); red, dk = (0.62, 0.17, 0.15), (0.42, 0.36, 0.38)
    # bow half: nose up on the rocks under the cliff
    M = at(*(C + ax * 9.0 + [0, 0.2, 0]), yaw, -5.0, 7.0); hull(M, [(0, 6.5, 5.8, -4.5, 8.6), (11, 6.5, 5.6, -4.5, 8.6), (21, 5.9, 4.4, -4.5, 8.9), (29, 4.3, 2.5, -4.0, 9.6), (35, 2.0, 0.9, -2.8, 10.6), (39, 0.25, 0.1, -0.8, 11.4)], red, dk)
    for (a, b, c, d) in ((-6.3, 6.3, 6.0, 11.0), (-6.3, -2.6, 11.0, 19.0), (2.6, 6.3, 11.0, 19.0), (-5.7, 5.7, 19.0, 25.0), (-4.2, 4.2, 25.0, 31.0), (-2.4, 2.4, 31.0, 35.0)):
        bx("ply", M, b - a, 0.25, d - c, (a + b) / 2, 8.35 + 0.05 * max(0, c - 19), (c + d) / 2, RAW, "box")
    bx("iron", M, 10.6, 0.3, 27.0, 0, 1.3, 13.0, (0.44, 0.30, 0.26), "box"); bx("iron", M, 10.0, 7.0, 0.3, 0, 1.4, 26.6, dk, "box"); bx("iron", M, 1.6, 1.0, 1.6, 0, 8.6, 27.0, DARK, "box")
    for q, L in ((-5.4, 5.0), (-2.6, 3.0), (0.8, 5.6), (3.9, 3.6)):                                                                                               # torn deck plates
        bx("iron", M, 2.2, 0.12, L, q, 8.4, 6.2 - L / 2, RUSTY)
    lamp(on(M, (0, 6.2, 15.0)), HOT, 90, 20); bulb(on(M, (0, 7.4, 15.0)), color=AMBER, r=0.3); lamp(on(M, (0, 5.0, 4.0)), AMBER, 60, 18); bulb(on(M, (3.4, 7.6, 5.0)), color=AMBER, r=0.26); SHIPM["bow"] = M
    # stern half: list to the other side, with bridge, funnel and the aerial mast
    M = at(*(C - ax * 9.0), yaw + 180.0, 2.5, 6.0); hull(M, [(0, 6.5, 5.8, -4.5, 7.6), (12, 6.5, 5.7, -4.5, 7.6), (22, 6.2, 4.8, -4.2, 7.6), (28, 5.0, 3.0, -2.6, 7.8), (31, 3.2, 1.4, -0.6, 8.0)], red, dk)
    for (a, b, c, d) in ((-6.3, 6.3, 4.5, 7.0), (-6.3, -2.4, 7.0, 13.0), (2.4, 6.3, 7.0, 13.0), (-6.2, 6.2, 13.0, 23.0), (-4.9, 4.9, 23.0, 28.0), (-3.1, 3.1, 28.0, 30.8)):
        bx("ply", M, b - a, 0.25, d - c, (a + b) / 2, 7.35, (c + d) / 2, RAW, "box")
    bx("iron", M, 10.6, 0.3, 22.0, 0, 1.3, 11.0, (0.44, 0.30, 0.26), "box"); bx("iron", M, 10.4, 5.8, 0.3, 0, 1.5, 21.8, dk, "box"); bx("iron", M, 3.4, 0.9, 3.0, 0, 6.0, -0.4, RUSTY)
    lamp(on(M, (0, 5.6, 10.0)), HOT, 90, 20); bulb(on(M, (0, 6.6, 14.0)), color=AMBER, r=0.3); lamp(on(M, (0, 4.4, 2.5)), AMBER, 60, 18); bulb(on(M, (-3.0, 6.6, 3.0)), color=AMBER, r=0.26)
    bx("iron", M, 7.6, 3.0, 6.0, 0, 7.6, 26.0 - 1.0, CREAM, "box"); bx("iron", M, 6.0, 2.5, 4.2, 0, 10.6, 25.6, CREAM, "box"); bx("iron", M, 6.6, 0.25, 4.8, 0, 13.1, 25.6, REDLEAD, "box")
    for q in (-2.0, 0.0, 2.0):
        glow(mf.quad((q - 0.7, 11.5, 0.0), (q + 0.7, 11.5, 0.0), (q + 0.7, 12.6, 0.0), (q - 0.7, 12.6, 0.0)).move(0, 0, 23.46).transform(M), (1.0, 0.72, 0.34))
        for e in (-1, 1):
            glow(mf.disc(0.34, 8).rotate(z=-90 * e).move(e * 3.83, 9.4, 25.0 + q).transform(M), (1.0, 0.72, 0.34))
    lamp(on(M, (0, 11.5, 21.0)), AMBER, 34, 18); lamp(on(M, (-6.4, 9.4, 25.0)), AMBER, 14, 12); lamp(on(M, (6.4, 9.4, 25.0)), AMBER, 14, 12); SHIPM["stern"] = M
    x, _, z = SHIP_MAST; y = float(on(M, (0, 7.6, 21.0))[1]); ys = np.linspace(y - 1.0, 35.0, 8); lattice(upright(SHIP_MAST, ys, np.linspace(1.7, 0.5, 8)), 3, 0.17, 0.08, lambda i: BONE if i % 2 else REDLEAD, 20.0); s.box_collider((x, 21.0, z), (1.4, 27.0, 1.4), name="metal_mast")
    deck(x, SHIP_TOP, z, 7.6, 7.6, math.degrees(math.atan2(MC[0] - x, MC[2] - z)), tint=RAW, power=30); beacon((x, 36.0, z), 0.5, 110, 50); STRIKES.append((x, 36.7, z)); b2 = on(SHIPM["bow"], (0, 13.0, 33.0)); B("iron", rod(on(SHIPM["bow"], (0, 9.8, 33.0)), b2, 0.12), BONE)
    for q in (-0.5, 0.0, 0.5):
        cable((x + q, 34.0, z), b2 + [q, 0, 0], 4.0, 0.04, 6, (0.30, 0.29, 0.34))
    decal(on(SHIPM["bow"], (-6.62, 5.6, 12.0)), -SHIPM["bow"][:3, 0], 5.0, "skull", up=SHIPM["bow"][:3, 1], off=0.10); decal(on(M, (6.62, 5.0, 11.0)), M[:3, 0], 5.0, "waves", up=M[:3, 1], off=0.10)


SHIPM = {}


# =============================================================================================== bunkers and other concrete
def bunker(x, z, yaw, w=10.0, d=9.0, h=3.3, y=None, posters=(), flag=True, seed=0):
    """Old coastal concrete: a slit all along the front (+z before turning), a wide door at the back and one at the side, a roof you can stand on."""
    y = ground(x, z) if y is None else y; M = at(x, y, z, yaw); t = 0.7; BUNKERS.append((M, w, d, h)); bx("conc", M, w + 2.4, 1.0, d + 2.4, 0, -0.96, 0, DIM, "box")
    bx("conc", M, w, 1.15, t, 0, 0, d / 2 - t / 2, CREAM, "box"); bx("conc", M, w, h - 2.1, t, 0, 2.1, d / 2 - t / 2, CREAM, "box")
    for q in (-1, 0, 1):
        bx("conc", M, 0.7, 0.95, t, q * (w / 2 - 0.35), 1.15, d / 2 - t / 2, CREAM, "box")
    for q in (-1, 1):
        bx("conc", M, w / 2 - 1.5, h, t, q * (w / 4 + 0.75), 0, -d / 2 + t / 2, CREAM, "box")
    bx("conc", M, 3.0, h - 2.6, t, 0, 2.6, -d / 2 + t / 2, CREAM, "box"); bx("conc", M, t, h, d - 2 * t, -w / 2 + t / 2, 0, 0, CREAM, "box"); L = d - 2 * t
    bx("conc", M, t, h, L - 2.6, w / 2 - t / 2, 0, -1.3, CREAM, "box"); bx("conc", M, t, h - 2.5, 2.6, w / 2 - t / 2, 2.5, L / 2 - 1.3, CREAM, "box"); bx("conc", M, w + 1.4, 0.7, d + 1.4, 0, h, 0, RAW, "box")
    B("iron", mf.box(w + 1.5, 0.16, 0.10).move(0, h + 0.30, d / 2 + 0.72).transform(M), REDLEAD); lamp(on(M, (0, 2.6, 0)), AMBER, 40, 13); bulb(on(M, (0, 2.95, 0)), color=AMBER, r=0.24); lamp(on(M, (0, 2.4, -d / 2 - 1.6)), AMBER, 16, 10); bulb(on(M, (1.9, 2.7, -d / 2 - 0.14)), color=AMBER, r=0.2)
    glow(mf.box(w - 1.6, 0.10, 0.05).move(0, 1.62, d / 2 - t - 0.10).transform(M), (0.55, 0.30, 0.10))
    for k, c in enumerate(posters):
        decal(on(M, (-w / 2 - 0.02, 1.7, -d / 4 + 2.1 * k)), -M[:3, 0], 1.9, c, spin=(-5, 4, 7)[k % 3], aspect=0.78)
    if flag:
        p = on(M, (-w / 2 + 0.6, h + 0.7, -d / 2 + 0.6)); B("iron", rod(p, p + [0, 5.0, 0], 0.06), BLACK); rag(p + [0, 4.4, 0], 3.6, 1.6, [(0.75, 0.16, 0.14), (0.20, 0.18, 0.24), (0.44, 0.30, 0.72)][seed % 3], seed)
    return M


BUNKERS = []


def build_concrete():
    bunker(170.0, 34.0, 75.0, posters=("p_bolt", "p_mast"), seed=1); bunker(-156.0, 30.0, 285.0, posters=("p_crow", "p_skull"), seed=2); M = bunker(BATTERY[0], BATTERY[2] + 1.0, 190.0, 15.0, 10.0, BAT_ROOF - 50.0 - 0.7, 50.0, ("p_horn", "p_wave", "p_eye"), seed=0)
    for q in (-1, 1):                                                                                                                                            # the battery's guns are loudspeakers now
        c = on(M, (q * 5.2, BAT_ROOF - 50.0 + 1.5, 3.0)); B("iron", mf.box(1.0, 1.4, 1.0).move(c[0], c[1] - 1.5, c[2]), DARK, "box"); horn(c - M[:3, 2] * 1.2, M[:3, 2] + [0, 0.18, 0], 4.6, 1.7, BONE)
    bunker(-14.0, -58.0, 300.0, 8.0, 8.0, posters=("p_fist",), seed=1)                                                                                            # listening post at the blowhole
    # the ear: a concrete sound mirror that listens to the storm
    x, z = EAR; g = ground(x, z); d = np.array([math.sin(math.radians(BAND_AZ)), 0.10, math.cos(math.radians(BAND_AZ))]); prof = [(0.0, -1.7), (2.6, -1.45), (4.8, -0.75), (6.4, 0.35), (7.3, 0.35), (7.3, -1.3), (5.4, -2.7), (0.0, -3.1)]; F = frame((x, g + 7.0, z), d); B("conc", mf.lathe(prof, 22).rotate(x=90).transform(F), CREAM, "mesh"); r = np.array([d[2], 0, -d[0]])
    for q in (-1, 1):
        a = np.array([x, 0, z]) + r * q * 4.4 - d * 2.0; B("conc", mf.box(1.6, 6.5, 4.6).rotate(y=BAND_AZ).move(a[0], g - 1.0, a[2]), DIM, "box")
    B("iron", rod(np.array([x, g + 7.0, z]) - d * 1.0, np.array([x, g + 7.0, z]) + d * 4.2, 0.09), BLACK); bulb(np.array([x, g + 7.0, z]) + d * 4.3, color=RED, r=0.34); lamp(np.array([x, g + 7.0, z]) + d * 3.4, RED, 40, 14); decal((x, g + 7.0, z) - unit(d) * 3.14, -d, 5.0, "waves", off=0.06)
    # the gate at the head of the broken viaduct
    for q in (-1, 1):
        B("conc", mf.box(3.0, 13.0, 3.6).move(q * 8.4, 35.0, 181.0), CREAM, "box"); beacon((q * 8.4, 48.8, 181.0), 0.45, 60, 28); mural(1 if q < 0 else 0, (q * 8.4, 41.2, 179.15), (0, 0, -1), 2.8, 5.6, 2)
        for k in range(5):
            jersey(q * (5.4 + 0.2 * (k % 2)), 36.0, 186.0 + 4.6 * k, 90 + 3 * q * (k % 3), 4.2, CREAM if k % 2 else RAW, stripe=REDLEAD if k % 2 else None)
    B("iron", mf.box(17.0, 1.6, 1.2).move(0, 45.0, 181.0), REDLEAD, "box"); decal((0.0, 45.85, 180.38), (0, 0, -1), 1.5, "bolt"); lamp((0, 44.0, 178.0), HOT, 90, 24)
    for q in (-4.0, 4.0):
        glow(mf.quad((q - 0.5, 0, 0), (q + 0.5, 0, 0), (q + 0.5, 0, 0.6), (q - 0.5, 0, 0.6)).move(0, 44.94, 180.7), HOT)
    horn((-3.0, 47.3, 180.6), (-0.4, 0.05, -1), 2.6, 1.1, BONE); horn((3.0, 47.3, 180.6), (0.4, 0.05, -1), 2.6, 1.1, BONE)
    B("conc", mf.box(11.0, 1.6, 113.0).move(0, 34.4 - 0.02, 235.5), RAW, "box")
    for z in (216.0, 246.0, 276.0):
        B("conc", mf.box(8.0, 40.0, 4.4).move(0, -5.6, z), DIM, "box"); B("conc", mf.box(10.0, 1.6, 6.0).move(0, 32.8, z), DIM, "box")
    for z in np.arange(212.0, 291.0, 8.0):
        for q in (-1, 1):
            B("conc", mf.box(0.4, 1.0, 7.6 if z < 280 else 4.0).move(q * 5.2, 36.0, z), CREAM)
    for k in range(7):                                                                                                                                            # torn steel at the broken end
        B("iron", rod((-4.5 + 1.5 * k, 35.2, 291.8), (-4.8 + 1.6 * k, 34.2 - 0.5 * (k % 3), 294.6 + (k * 7 % 4)), 0.09), RUSTY)
    B("conc", mf.box(8.0, 26.0, 4.4).rotate(z=7).move(0, -5.0, 318.0), DIM); B("conc", mf.box(11.0, 1.6, 26.0).rotate(x=24).move(1.0, 6.0, 304.0), RAW)
    for z in range(352, 640, 32):
        B("conc", mf.box(8.0, 40.0, 4.4).move(0, -5.6, float(z)), DIM)
    B("conc", mf.box(11.0, 1.6, 300.0).move(0, 34.4, 490.0), DIM); s.box_collider((0.0, 38.0, 209.0), (10.0, 4.0, 0.6), name="metal_gate"); container(-1.8, 36.0, 207.0, 84, (0.75, 0.22, 0.16))
    for k in range(4):
        hut(k)
    for (x, z) in RODS:                                                                                                                                          # lightning rods on the moor
        g = ground(x, z); B("conc", mf.box(3.6, 1.2, 3.6).move(x, g - 0.8, z), CREAM, "box"); B("iron", rod((x, g + 0.3, z), (x, g + 11.0, z), 0.13), OXIDE); s.box_collider((x, g + 5.5, z), (0.4, 11.0, 0.4), name="metal_rod"); B("iron", octa((x, g + 11.3, z), 0.42), (0.95, 0.55, 0.30)); STRIKES.append((x, g + 11.8, z)); decal((x, g + 0.4, z), (0, 1, 0), 3.4, "scorch", up=(0, 0, 1), off=0.03)
        for k in range(4):
            a = math.radians(90 * k + 45); B("iron", rod((x + 0.7 * math.cos(a), g + 9.4, z + 0.7 * math.sin(a)), (x, g + 10.6, z), 0.05), OXIDE)


HUT_Y = []


def hut(k):
    """A round tin hut, open at both ends: a roof over the heads of a team's first four."""
    x, z, yaw = HUTS[k]; y = ground(x, z); HUT_Y.append(y); M = at(x, y, z, yaw); R, L, n = 3.4, 10.0, 9; a = np.linspace(0, math.pi, n + 1); bx("conc", M, 7.6, 1.3, 11.4, 0, -1.2, 0, CREAM, "box"); KEEP.append((x, y, z, 6.6))
    N_ = np.stack([np.cos(a), np.sin(a), 0 * a], 1); A, B_ = N_ * R + [0, 0.1, -L / 2], N_ * R + [0, 0.1, L / 2]; I_ = np.array([v for i in range(n) for v in ((i, i + 1, n + i + 2), (i, n + i + 2, n + i + 1))]); m = mf.Mesh(np.concatenate([A, B_]), I_, np.concatenate([N_, N_]), np.concatenate([np.stack([a * R, 0 * a], 1), np.stack([a * R, 0 * a + L], 1)]))
    if (m.face_normals() * m.N[m.I[:, 0]]).sum(1).mean() < 0:
        m.I = m.I[:, ::-1].copy()
    c = m.copy(); c.P[:, :2] = np.float32((c.P[:, :2] - [0, 0.1]) * (R - 0.25) / R + [0, 0.1]); c.N[:] = -c.N; c.I = c.I[:, ::-1].copy(); c.transform(M); B("roof", m.transform(M), [(0.86, 0.52, 0.40), (0.62, 0.70, 0.78), (0.80, 0.74, 0.50), (0.60, 0.74, 0.62)][k])
    s.add(mf.concat([m.copy(), c.copy()]), MAT["roof"], collide="mesh", visible=False, shadows=False, hung=True); B("iron", c, (0.46, 0.41, 0.36))                                            # the lining
    for q in (-L / 2, 0.0, L / 2):
        B("iron", mf.tube([tuple(v) for v in N_ * (R - 0.12) + [0, 0.1, q]], 0.20, 3, caps=False).transform(M), [REDLEAD, YELLOW, REDLEAD, YELLOW][k] if q else BLACK)
    for q in (-1, 1):
        bulb(on(M, (0, R + 0.55, q * (L / 2 + 0.05))), color=AMBER, r=0.28); halo(on(M, (0, R + 0.55, q * (L / 2 + 0.05))), 1.5, AMBER, 0.26); lamp(on(M, (0, R - 0.3, q * (L / 2 + 1.0))), AMBER, 34, 15); lamp(on(M, (0, 2.4, q * 2.0)), HOT, 16, 9)
        decal(on(M, (q * (R * math.cos(0.42) + 0.03), 0.1 + R * math.sin(0.42), q * 1.6)), M[:3, :3] @ np.array([q * math.cos(0.42), math.sin(0.42), 0]), 2.3, ["p_crow", "p_bolt", "p_eye", "p_fist"][(k + (q > 0)) % 4], aspect=0.78, off=0.10)
    glow(mf.box(0.12, 0.10, 8.4).move(0, R - 0.38, 0).transform(M), HOT); q = on(M, (-2.3, 0.1, 0)); crate_stack(q[0], q[1], q[2], yaw + 8, 1, 40 + k); q = on(M, (R + 1.6, 0, 2.0)); spool(q[0], ground(q[0], q[2]), q[2], 0.8)
    return M


def drystone(path, seed):
    """An old field wall of piled slate that follows the ground: chest high, half fallen. It leaves out every place that has to stay open."""
    r = np.random.default_rng(300 + seed); q = spline([(a, 0.0, b) for a, b in path], ds=2.6)[:, [0, 2]]; q = q + 0.35 * np.stack([nz.fbm2(q[:, 0] / 6, q[:, 1] / 6, 2, seed=310 + k) for k in (0, 1)], 1); low = [R_["p"][R_["p"][:, 1] < 58][:, [0, 2]] for R_ in ROADS]; low = np.concatenate([v for v in low if len(v)]); pd, e = path_dist(q[:, 0], q[:, 1]), edge_dist(q[:, 0], q[:, 1])
    ok = np.array([clear(a, b, 1.5) and all(math.hypot(a - c, b - d) > 4 for c, d in RODS) and np.linalg.norm(low - [a, b], axis=1).min() > 6 for a, b in q]) & (pd > 3.4) & (e > 5); gap = r.random(len(q)) < 0.05; ok &= ~gap; out = []; i = 0
    while i < len(q):
        j = i
        while j < len(q) and ok[j]:
            j += 1
        if j - i >= 4:
            p = q[i:j]; n = len(p); y = ground(p[:, 0], p[:, 1]); h = np.clip(1.20 + 0.60 * nz.fbm2(p[:, 0] / 5.0, p[:, 1] / 5.0, 2, seed=320 + seed) + r.uniform(-0.24, 0.24, n), 0.7, 1.55); h[[0, -1]] = 0.12; h[[1, -2]] *= 0.78; t = np.gradient(p, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True); sd = np.stack([t[:, 1], 0 * y, -t[:, 0]], 1); c = np.stack([p[:, 0], y, p[:, 1]], 1); L = np.arange(n) * 2.6; up = np.array([0, 1.0, 0]); w0, w1 = 0.42, 0.26
            rows = [(c + sd * w0 - up * 0.5, sd, 0.0), (c + sd * w1 + up * h[:, None], unit(np.array([0, 0.5, 0])) * 0.5 + sd, 0.0), (c + sd * w1 + up * h[:, None], np.tile(up, (n, 1)), 0.0), (c - sd * w1 + up * h[:, None], np.tile(up, (n, 1)), 0.0), (c - sd * w1 + up * h[:, None], unit(np.array([0, 0.5, 0])) * 0.5 - sd, 0.0), (c - sd * w0 - up * 0.5, -sd, 0.0)]; P_ = np.concatenate([v[0] for v in rows]); N_ = np.concatenate([v[1] for v in rows]); N_ /= np.linalg.norm(N_, axis=1, keepdims=True)
            V = np.concatenate([0 * h, h + 0.5, h + 0.5, h + 1.02, 0 * h + 0.2, h + 0.7]); I_ = np.array([v for a in (0, 2, 4) for k in range(n - 1) for b in [a * n + k] for v in ((b, b + 1, b + n + 1), (b, b + n + 1, b + n))]); m = mf.Mesh(P_, I_, N_, np.stack([np.tile(L, 6), V], 1) * 0.36); f = (m.face_normals() * m.N[m.I].sum(1)).sum(1) < 0; m.I[f] = m.I[f][:, ::-1]
            k = 0.84 + 0.5 * nz.fbm2(P_[:, 0] / 3.0, P_[:, 2] / 3.0 + P_[:, 1], 2, seed=330) + np.tile(r.uniform(-0.16, 0.16, n), 6); m.C[:, :3] = np.float32(np.clip(np.array([1.30, 1.28, 1.38]) * k[:, None], 0.45, 1.8)); m.C[:2 * n, :3] *= 0.9; m.C[:n, :3] *= 0.55; m.C[5 * n:, :3] *= 0.55; out.append(m)
        i = max(j, i + 1)
    if out:
        B("path", mf.concat(out), None, "mesh")
    return sum(m.nt for m in out)


WALLS = [[(-172, 88), (-150, 92), (-138, 104), (-134, 126)], [(-98, 60), (-92, 84), (-98, 104), (-92, 132), (-70, 142), (-40, 154)], [(-62, 66), (-40, 62), (-14, 62), (4, 64)], [(-4, 122), (-6, 100), (-4, 78), (-12, 50), (-36, 38), (-70, 40)], [(20, 66), (40, 48), (60, 54), (88, 48), (108, 42)], [(54, 88), (58, 108), (48, 134), (42, 158)],
         [(152, -18), (122, -22), (96, -28), (70, -26), (46, -30)], [(58, -62), (84, -54), (108, -58), (130, -48), (152, -42)], [(-28, -12), (-50, -14), (-78, -22), (-104, -30)], [(-74, -58), (-68, -42), (-52, -34), (-34, -38)], [(-28, -100), (-6, -98), (10, -78), (12, -58)], [(106, -68), (110, -92), (128, -98), (146, -92)], [(116, 128), (126, 142), (148, 140)], [(-164, 12), (-140, 8), (-122, -2)]]


EAR = (-58.0, -131.0)
RODS = [(-66.0, -22.0), (42.0, 58.0), (-152.0, 96.0), (164.0, -34.0), (176.0, 74.0)]


# =============================================================================================== the dish field, the yard, the wild things
DISHES = [(-46, 106, 13.0, 200, 22), (-74, 86, 9.0, 212, 26), (-78, 122, 10.0, 190, 20), (-26, 134, 9.0, 206, 28), (-22, 82, 8.5, 198, 24), (34, 80, 11.0, 210, 20), (30, 122, 9.5, 196, 26), (62, 148, 9.0, 220, 24), (92, 122, 13.0, 204, 21), (76, 72, 9.0, 214, 27), (108, 150, 8.5, 192, 25), (146, 118, 9.0, 60, 24)]


def dish_frame(k):
    x, z, R, az, tilt = DISHES[k]; g = ground(x, z); th = math.radians(tilt); n = np.array([math.sin(math.radians(az)) * math.sin(th), math.cos(th), math.cos(math.radians(az)) * math.sin(th)]); M = np.eye(4); M[:3, 1] = n; M[:3, 0] = unit(np.cross(n, [0.0, 0.3, 1.0])); M[:3, 2] = np.cross(M[:3, 0], n); M[:3, 3] = (x, g + 0.35 + max(0.3, R * math.sin(th) - 0.24 * R * math.cos(th)), z)
    return M


def build_dishes():
    for k, (x, z, R, az, tilt) in enumerate(DISHES):
        M = dish_frame(k); dish(M, R, 0.24, 4 if R > 10 else 3, 18 if R > 10 else 15, (0.94, 0.92, 0.90) if k % 3 else (0.86, 0.70, 0.60), DIM, color=RED if k != 11 else CYAN); d = np.array([math.sin(math.radians(az)), 0, math.cos(math.radians(az))]); r = np.array([d[2], 0, -d[0]]); g = ground(x, z)
        for q in (-1, 1):                                                                                                                                       # legs under the raised side
            f = np.array([x, 0, z]) - d * R * 0.55 + r * q * R * 0.45; B("iron", beam((f[0], g - 1.0, f[2]), on(M, (0, 0, 0)) + (on(M, (0, 0, 0)) - on(M, (0, 1, 0))) * -0.05 - d * R * 0.55 * math.cos(math.radians(tilt)) + r * q * R * 0.45 + [0, 0.55 * R * math.sin(math.radians(tilt)) + 0.24 * R * 0.45 - 0.3, 0], 0.5), DARK, "box")
        B("conc", mf.cylinder(R * 0.26, 3.0, 10).move(x, M[1, 3] - 3.3 - 0.28 * R * math.sin(math.radians(tilt)), z), DIM, "mesh"); lamp(on(M, (0, R * 0.8, 0)), RED if k != 11 else CYAN, 26 + 3 * R, R * 1.7); KEEP.append((x, g, z, R + 1.5))


def build_yard():
    """The pirates live round the foot of the NEEDLE: containers, vans, a stage of amplifiers, sofas, fires."""
    y = 43.0; x, _, z = MN
    container(-10, y, -22, 40, (0.72, 0.20, 0.15), door=True); container(-14.5, y, -15, 40, (0.20, 0.34, 0.50)); container(-12.0, y + 2.6, -18.6, 47, (0.80, 0.62, 0.18)); container(34, y, -16, 118, (0.24, 0.42, 0.36)); container(31, y, 14, 20, (0.42, 0.26, 0.58))
    car(-9, y, 10, 65, "van", 7, lit=2); car(38, y, 8, 200, "van", 0); car(24, y, -27, 285, "pickup", 6, lit=1); car(-14, y, 0, 100, "hatch", 5)
    for k in range(5):                                                                                                                                         # the wall of sound faces the yard
        amp(4.5 + 1.75 * k, y, -30.5 + 0.2 * (k % 2), 0, 1.65, 1.9, (0.17, 0.15, 0.19)); amp(5.2 + 1.75 * k, y + 1.9, -30.5, 0, 1.65, 1.6, (0.20, 0.16, 0.20), 1) if k < 4 else None
    B("ply", mf.box(12.0, 0.7, 6.0).move(8.0, y - 0.1, -26.4), RAW, "box"); cloth((1.5, y + 7.2, -31.6), (15.0, y + 7.2, -31.6), 5.6, (0.36, 0.20, 0.62), 2.0, 0.35, 3, 8, 2)
    for q in (1.5, 15.0):
        B("iron", rod((q, y, -31.6), (q, y + 7.6, -31.6), 0.10), BLACK); bulb((q, y + 7.9, -31.6), color=RED, r=0.26); lamp((q, y + 6.6, -29.0), RED, 40, 16)
    decal((8.2, y + 4.7, -31.2), (0, 0, 1), 4.4, "bolt", off=0.45)
    fire_drum(4.0, y, 10.0, 1, 34, 1.3); fire_drum(21.0, y, -9.0, 2, 34, 1.3); fire_drum(-4.0, y, -12.0, 3, 30, 1.2); sofa(6.5, y, 13.0, 200, (0.55, 0.16, 0.18)); sofa(1.2, y, 13.2, 160, (0.30, 0.22, 0.48)); sofa(24.0, y, -6.0, 235, (0.44, 0.40, 0.20)); spool(23.0, y, -12.0); spool(-1.5, y, 6.5, 0.8); tires(-7.0, y, -5.0, 3); tires(27.5, y, 9.0, 4); crate_stack(-7.0, y, -20.0, 20, 3, 1); crate_stack(28.5, y, -13.0, 60, 2, 2); crate_stack(18.0, y, 15.0, 10, 2, 3)
    poles = [(-16.0, 7.0), (28.0, 18.0), (36.0, -8.0), (22.0, -31.0), (-6.0, -29.0)]
    for k, (px, pz) in enumerate(poles):
        B("iron", rod((px, y, pz), (px, y + 6.5, pz), 0.09), BLACK); string_lights((px, y + 6.3, pz), (x, y + 15.0, z), 2.6, AMBER, 2.4, 0.15, [AMBER, HOT, AMBER, RED]); s.box_collider((px, y + 3.2, pz), (0.3, 6.5, 0.3), name="metal_pole"); lamp((px * 0.6 + x * 0.4, y + 6.0, pz * 0.6 + z * 0.4), AMBER, 60, 20)
    for k, (px, pz, w) in enumerate(((-14.0, -26.0, 30), (38.0, 2.0, 80), (-18.0, 15.0, 110), (30.0, 24.0, 10), (-6.0, 24.0, 170))):
        jersey(px, y, pz, w, 3.6, CREAM, stripe=[REDLEAD, YELLOW][k % 2])
    M = at(-12.0, y, -18.6, 47); mural(3, on(M, (1.27, 3.9, 0)), M[:3, 0], 5.6, 2.3, 2); M = at(34, y, -16, 118); mural(0, on(M, (-1.29, 1.3, 0)), -M[:3, 0], 4.6, 2.3, 2)
    # on the track from the gate, by the hall and on the battery
    car(18, ground(18, 118), 118, 200, "sedan", 4, burnt=True); car(60, HALL[4], -12, 80, "pickup", 2, lit=1); car(52, HALL[4], 34, 140, "van", 3, burnt=True); container(134, HALL[4], 24, 10, (0.72, 0.20, 0.15)); container(134.6, HALL[4] + 2.6, 23.6, 16, (0.20, 0.34, 0.50)); container(58, HALL[4], -3.0, 95, (0.42, 0.26, 0.58)); fire_drum(60, HALL[4], 20, 5, 34, 1.3); fire_drum(131, HALL[4], 12, 6, 30, 1.2); fire_drum(-18, 50.0, -118, 7, 30, 1.2); fire_drum(8, 36.0, 157, 8, 34, 1.3); car(-10, 36.0, 160, 30, "van", 5, lit=2); sofa(10.5, 36.0, 160.5, 220, (0.55, 0.16, 0.18)); amp(-9.0, 36.0, 170, 150, 1.65, 1.9); amp(-7.2, 36.0, 171, 160, 1.65, 1.9); crate_stack(11.5, 36.0, 153, 15, 2, 9)
    for (px, pz) in ((-9.5, 176.0), (9.5, 176.0), (-14.0, 156.0), (14.0, 156.0)):
        g = ground(px, pz); B("iron", rod((px, g, pz), (px, g + 6.6, pz), 0.10), BLACK); bulb((px, g + 6.8, pz), color=AMBER, r=0.3); lamp((px * 0.8, g + 6.0, pz), AMBER, 80, 24); s.box_collider((px, g + 3.3, pz), (0.3, 6.6, 0.3), name="metal_pole")
    string_lights((-14, ground(-14, 156) + 6.6, 156), (14, ground(14, 156) + 6.6, 156), 1.6, AMBER, 1.6, 0.14, [AMBER, HOT, RED])
    # lamp posts lead along the tracks
    for k, p in enumerate(PATHS[:9]):
        q = spline([(a, 0.0, b) for a, b in p], ds=1.0); t = np.gradient(q, axis=0)
        for i in range(14, len(q) - 6, 26):
            d = unit(t[i]); c = q[i] + np.array([d[2], 0, -d[0]]) * (3.9 if (i // 26) % 2 else -3.9)
            if any(math.hypot(c[0] - a[0], c[2] - a[2]) < a[3] + 1.0 for a in KEEP) or math.hypot(c[0] - x, c[2] - z) < 34 or (HALL[0] - 6 < c[0] < HALL[1] + 6 and HALL[2] - 6 < c[2] < HALL[3] + 6):
                continue
            g = ground(c[0], c[2]); B("iron", rod((c[0], g - 0.3, c[2]), (c[0] + 0.5, g + 4.4, c[2] + 0.4), 0.09), BLACK); e = np.array([c[0] + 0.5, g + 4.6, c[2] + 0.4]); bulb(e, color=[AMBER, VIOLET][k in (5, 6, 8, 9)], r=0.28); halo(e, 1.7, [AMBER, VIOLET][k in (5, 6, 8, 9)], 0.26); lamp(e + [0, -0.2, 0], [AMBER, VIOLET][k in (5, 6, 8, 9)], 46, 19)


def pine(x, z, h, seed=0):
    """A pine the storm has combed to the north-east."""
    r = np.random.default_rng(900 + seed); g = ground(x, z); w = np.array([0.62, 0, 0.78]); t = np.linspace(0, 1, 6); lean = h * r.uniform(0.45, 0.70); c = np.array([x, g - 0.5, z]) + np.outer(t ** 1.7 * lean, w) + np.outer(t * h * (1 - 0.22 * t), [0, 1.0, 0]); B("ply", mf.tube([tuple(q) for q in c], 0.24, 4, caps=False, ), (0.36, 0.28, 0.28)); s.box_collider((x + 0.06 * lean, g + 0.22 * h, z + 0.08 * lean), (0.5, 0.45 * h, 0.5), name="wood_trunk")
    for k in range(11):
        u = 0.40 + 0.62 * k / 10.0; p = np.array([np.interp(min(u, 1), t, c[:, q]) for q in range(3)]) + w * h * 0.10 * r.uniform(-0.3, 1.9) + np.array([w[2], 0, -w[0]]) * h * r.uniform(-0.12, 0.12) + [0, r.uniform(-0.2, 0.5), 0]; R = h * (0.19 - 0.09 * u) * r.uniform(0.8, 1.3); m = octa((0, 0, 0), 1.0); n_ = m.P / [0.85, 0.42, 1.7]; m.N[:] = np.float32(n_ / np.linalg.norm(n_, axis=1, keepdims=True)); m.P[:] = np.float32(m.P * [R * 0.85, R * 0.42, R * 1.7]); m = m.transform(at(*p, math.degrees(math.atan2(w[0], w[2])) + r.uniform(-34, 34), r.uniform(-2, 22), r.uniform(-20, 20))); B("leaf", m, np.array([0.13, 0.20, 0.17]) * r.uniform(0.8, 1.6) + np.array([0.05, 0.03, 0.0]) * k / 6)


def clear(x, z, r):
    return all(math.hypot(x - a[0], z - a[2]) > a[3] + r for a in KEEP) and all(math.hypot(x - a[0], z - a[1]) > a[2] + r for a in STAMPS[:6]) and not (HALL_PAD[0] - r < x < HALL_PAD[1] + r and HALL_PAD[2] - r < z < HALL_PAD[3] + r) and math.hypot(x - HOLE[0], z - HOLE[2]) > 19 + r


def build_wild():
    r = np.random.default_rng(77); spots = [(-100, 100), (-152, 72), (150, 62), (160, -84), (-30, -34), (62, -40), (-110, -120), (-52, 46), (118, -30), (26, -128), (-24, 160), (44, 166), (142, 146), (-96, -8)]; n = 0
    for (cx, cz) in spots:
        for q in range(3):
            x, z = cx + r.normal(0, 8), cz + r.normal(0, 8)
            if edge_dist(np.array([x]), np.array([z]))[0] > 9 and clear(x, z, 1.5) and path_dist(np.array([x]), np.array([z]))[0] > 5 and all(math.hypot(x - a, z - b) > 5 for a, b in RODS) and all(np.linalg.norm(R_["p"][:, [0, 2]] - [x, z], axis=1).min() > 5 or R_["p"][int(np.argmin(np.linalg.norm(R_["p"][:, [0, 2]] - [x, z], axis=1))), 1] > 66 for R_ in ROADS):
                pine(x, z, float(r.uniform(8.0, 14.0)), n); KEEP.append((x, 0, z, 1.2)); n += 1
    # field walls and stray boulders: something to duck behind out on the open moor
    nt = sum(drystone(w, k) for k, w in enumerate(WALLS)); q = np.concatenate([spline([(a, 0.0, b) for a, b in w], ds=2.6)[:, [0, 2]] for w in WALLS]); ms = []; n = 0
    for x, z in np.stack([r.uniform(-175, 185, 900), r.uniform(-145, 175, 900)], 1):
        if n >= 34 or edge_dist(np.array([x]), np.array([z]))[0] < 9 or path_dist(np.array([x]), np.array([z]))[0] < 5.5 or not clear(x, z, 3.0) or np.linalg.norm(q - [x, z], axis=1).min() < 4.5 or any(math.hypot(x - a, z - b) < 6 for a, b in RODS) or min(np.linalg.norm(R_["p"][R_["p"][:, 1] < 60][:, [0, 2]] - [x, z], axis=1).min() if (R_["p"][:, 1] < 60).any() else 99 for R_ in ROADS) < 8:
            continue
        R = r.uniform(1.3, 2.3); m = mf.icosphere(1.0, 1); w = 1.0 + 0.30 * nz.fbm3(m.P[:, 0] * 1.3 + n, m.P[:, 1] * 1.3, m.P[:, 2] * 1.3, 2, seed=350); m.P[:] = np.float32(np.sign(m.P) * np.abs(m.P) ** 0.72 * (R * w)[:, None] * [r.uniform(0.8, 1.35), r.uniform(0.75, 1.05), 1.0]); m.recompute_normals(True); m = m.rotate(y=float(r.uniform(0, 360)), x=float(r.uniform(-16, 16))).move(x, ground(x, z) + 0.30 * R, z); m.UV[:] = m.P[:, [0, 1]] + m.P[:, [2, 1]] * [1, 0]; up = np.clip(m.N[:, 1:2], 0, 1); ms.append(colored(m, np.array([0.66, 0.66, 0.76]) * r.uniform(0.8, 1.2))); m.C[:, :3] = np.float32(m.C[:, :3] * (0.75 + 0.35 * up)); KEEP.append((x, 0, z, R * 1.2)); n += 1
    B("rock", mf.concat(ms), None, "mesh"); print("  field walls: %d triangles, boulders: %d" % (nt, n))
    # grass tufts, all lying the same way, thickest beside the tracks and at the edge
    X, Z = r.uniform(-185, 185, 5200), r.uniform(-150, 185, 5200); e, pd = edge_dist(X, Z), path_dist(X, Z); k = np.flatnonzero((e > 3) & (pd > 3.4) & (r.random(5200) < np.where(pd < 9, 0.9, np.where(e < 12, 0.6, 0.18)))); k = [i for i in k if clear(X[i], Z[i], 0.3)][:400]; gy = ground(X[k], Z[k]); ms = []
    for j, (i, y) in enumerate(zip(k, gy)):
        h = r.uniform(0.45, 0.95); c = np.array([X[i], y - 0.05, Z[i]]); w = np.array([0.62, 0, 0.78]); V_, I_ = [], []
        for q in range(6):
            a = r.uniform(0, math.pi); sd = np.array([math.cos(a), 0, math.sin(a)]) * r.uniform(0.035, 0.075); o = c + np.array([r.uniform(-0.3, 0.3), 0, r.uniform(-0.3, 0.3)]); V_ += [o - sd, o + sd, o + w * h * r.uniform(0.5, 0.9) + [0, h * r.uniform(0.6, 1.0), 0]]; I_.append([3 * q, 3 * q + 1, 3 * q + 2])
        if j % 10 > 6:                                                       # 280 of the 400 places, five blades each: geometry.bytes has to stay under 12 MiB
            r.integers(3); r.uniform(0.8, 1.3); continue
        V_, I_ = V_[:15], I_[:5]
        m = mf.Mesh(np.array(V_), np.array(I_), np.tile([0.2, 0.95, 0.2], (15, 1)), np.array(V_)[:, [0, 2]]); t = [(0.42, 0.42, 0.24), (0.26, 0.32, 0.20), (0.40, 0.24, 0.17)][int(r.integers(3))]; m.C[:, :3] = np.float32(np.array(t) * r.uniform(0.8, 1.3)); ms.append(m)
    B("leaf", mf.concat(ms))
    # fallen rock at the foot of the cliffs
    q = land_outline(); ms = []
    for i in range(0, len(q), 3):
        t = unit(np.append(q[(i + 1) % len(q)] - q[i - 1], 0)); nn = np.array([t[1], -t[0]]); nn = nn if edge_dist(q[i, 0] + nn[0] * 5, q[i, 1] + nn[1] * 5) < 0 else -nn
        for _ in range(int(r.integers(0, 3))):
            o = q[i] + nn * r.uniform(7, 24) + r.normal(0, 3, 2)
            if cave_plan(o[0], o[1]) < 24 or math.hypot(o[0] - SHIP[0], o[1] - SHIP[2]) < 34 or abs(o[0]) > 236 or abs(o[1]) > 206:
                continue
            if ground(o[0], o[1]) > 3.6:
                continue
            R = r.uniform(1.4, 4.6); m = mf.icosphere(1.0, 0); m.P[:] = np.float32(m.P * (R * r.uniform(0.75, 1.25, (m.nv, 1))) * [1, r.uniform(0.6, 1.0), 1]); m.recompute_normals(False); m = m.rotate(y=float(r.uniform(0, 360))).move(o[0], ground(o[0], o[1]) + 0.1 * R, o[1]); m.UV[:] = m.P[:, [0, 1]] + m.P[:, [2, 1]] * [1, 0]; ms.append(colored(m, np.array([0.40, 0.40, 0.48]) * r.uniform(0.7, 1.2)))
    B("rock", mf.concat(ms), None, "mesh")
    # breath of the blowhole, water off the edges
    light_beam((HOLE[0], 6.0, HOLE[2]), (HOLE[0] + 10, 84.0, HOLE[2] + 12), 6.0, 15.0, "#bff4f2", 0.24, 0.02, 3); lamp((HOLE[0], 14.0, HOLE[2]), "#9fe6ff", 420, 40); lamp((HOLE[0], 31.0, HOLE[2]), "#9fe6ff", 200, 26)
    for k in range(10):
        a = math.radians(36 * k); p = np.array([HOLE[0] + 12.6 * math.cos(a), 0, HOLE[2] + 12.6 * math.sin(a)]); g = ground(p[0], p[2]); B("iron", rod((p[0], g - 0.2, p[2]), (p[0], g + 1.0, p[2]), 0.09), YELLOW); bulb((p[0], g + 1.2, p[2]), color=PLANKTON, r=0.24); lamp((p[0], g + 1.4, p[2]), PLANKTON, 12, 9)
    for (a, b, c) in ((-146, -96, 40), (186, 30, 38), (-172, 84, 36), (66, 175, 34), (30, -112, 44)):
        fall((a, c, b), c - 2, 2.0, int(abs(a)), 0.30)
    c = np.array(CAVE, float)                                                                                                                                 # a string of work lamps through the cave
    for i, (px, py, pz, pr) in enumerate(CAVE[1:-1]):
        for a in (1.0, 2.1):
            t, tri, _, _ = GROUND["bvh"].intersect(np.array([[px, 9.0, pz]]), np.array([[0.0, math.sin(a), math.cos(a)]]), 40.0)
            if tri[0] >= 0 and t[0] < 24:
                q = np.array([px, 9.0 + math.sin(a) * (t[0] - 0.7), pz + math.cos(a) * (t[0] - 0.7)]); bulb(q, color=AMBER if i % 2 else PLANKTON, r=0.34); halo(q, 2.2, AMBER if i % 2 else PLANKTON, 0.30); lamp(q - [0, 1.0, 0], AMBER if i % 2 else PLANKTON, 90, 26)


def build_far():
    """Beyond the bounds: a dark coast in the north that the viaduct ran to, islands, a ship on the lit horizon."""
    r = np.random.default_rng(12)

    def ridge(az0, az1, R, h, c, seed, n=40):
        a = np.radians(np.linspace(az0, az1, n)); y = h * (0.35 + 0.9 * np.abs(nz.fbm2(np.linspace(0, 5, n), np.zeros(n) + seed, 4, seed=seed))) * np.sin(np.linspace(0, math.pi, n)) ** 0.5; P_ = np.concatenate([np.stack([R * np.sin(a), y, R * np.cos(a)], 1), np.stack([R * np.sin(a), np.full(n, -6.0), R * np.cos(a)], 1)]); m = mf.Mesh(P_, np.array([k for i in range(n - 1) for k in ((i, i + 1, n + i + 1), (i, n + i + 1, n + i))]), None, P_[:, [0, 1]]); m.C[:, :3] = np.float32(np.concatenate([np.tile(c, (n, 1)), np.tile(np.array(c) * 0.75 + [0.02, 0.02, 0.035], (n, 1))])); BIN.setdefault(("glow", None), []).append(m); return a, y, R
    ridge(-70, 78, 2300, 260, (0.180, 0.165, 0.262), 3); ridge(-46, 52, 1500, 150, (0.135, 0.125, 0.205), 5); a, y, R = ridge(-34, 40, 900, 74, (0.088, 0.082, 0.142), 7, 48); ridge(150, 168, 2100, 60, (0.150, 0.130, 0.200), 9, 14); ridge(236, 250, 1500, 70, (0.13, 0.115, 0.18), 11, 14)
    for k in range(34):
        i = int(r.integers(6, 42)); h = float(y[i]) * r.uniform(0.15, 0.8); p = np.array([(R - 3) * math.sin(a[i] + r.uniform(-0.01, 0.01)), h, (R - 3) * math.cos(a[i])]); glow(octa(p, r.uniform(1.0, 1.9)), [AMBER, AMBER, HOT, RED][int(r.integers(4))])
    for az, d, h in ((-12, 890, 130), (9, 1470, 260), (24, 885, 110)):                                                                                          # more masts, far away: the net goes on
        p = np.array([d * math.sin(math.radians(az)), 0, d * math.cos(math.radians(az))]); glow(mf.beam(tuple(p + [0, 20, 0]), tuple(p + [0, h, 0]), 2.6 * d / 900, 2.6 * d / 900), (0.075, 0.070, 0.125)); glow(octa(p + [0, h + 2, 0], 3.0 * d / 900), RED)
    q = math.radians(214); p = np.array([1500 * math.sin(q), 0, 1500 * math.cos(q)]); M = at(p[0], 0, p[2], 100)
    for (w, h, d, zz, yy) in ((14, 13, 130, 0, 0), (12, 16, 22, -44, 13), (6, 12, 7, -40, 29), (2, 30, 2, 20, 13)):
        glow(mf.box(w, h, d).move(0, yy, zz).transform(M), (0.10, 0.075, 0.10))


# =============================================================================================== launch pads
def fly(p0, v, t_max=40.0, dt=1.0 / 240.0, stop_y=None):
    """Feet path of a launched body as FlightMachine flies it with no input: LAUNCH_FREE seconds at the launch velocity, then gravity, drag only on the way down, and the coast drag on fast sideways flight."""
    p, v, t = np.asarray(p0, float).copy(), np.asarray(v, float).copy(), 0.0; out = [(0.0, p.copy(), v.copy())]
    while t < t_max:
        if t >= LAUNCH_FREE:
            vy = float(v[1]); nvy = vy + (-G + (K_DRAG * vy * vy if vy < 0 else 0.0)) * dt; flat = math.hypot(float(v[0]), float(v[2])); k = max(COAST_KNEE, flat - COAST_DECAY * (flat - COAST_KNEE) * dt) / flat if flat > COAST_KNEE else 1.0; nv = np.array([v[0] * k, nvy, v[2] * k]); p = p + (v + nv) / 2 * dt; v = nv
        else:
            p = p + v * dt
        t += dt; out.append((t, p.copy(), v.copy()))
        if stop_y is not None and v[1] < 0 and p[1] <= stop_y:
            break
    return out


def solve_pad(p0, p1, apex):
    """Launch velocity that takes the feet from p0 over a top at height `apex` down to p1."""
    p0, p1 = np.asarray(p0, float), np.asarray(p1, float); h = max(0.5, apex - p0[1]); vy = G * (-LAUNCH_FREE + math.sqrt(LAUNCH_FREE ** 2 + 2 * h / G)); hd = p1[[0, 2]] - p0[[0, 2]]; T = LAUNCH_FREE + vy / G + math.sqrt(2 * max(0.1, apex - p1[1]) / G); v = np.array([hd[0] / T, vy, hd[1] / T])
    for _ in range(3):
        T = fly(p0, v, stop_y=p1[1])[-1][0]; v = np.array([hd[0] / T, vy, hd[1] / T])
    return v


def pad(pos, target, apex, kind, radius=1.6, vel=None):
    """A launcher whose plate is square to its throw. A tilted plate sits on a slanted plinth, so the whole disc is above the floor."""
    pos = np.asarray(pos, float); v = np.asarray(vel, float) if vel is not None else solve_pad(pos + [0, 0.1, 0], target, apex); lift = 0.10
    for _ in range(2):
        n = v / float(np.linalg.norm(v)); lift = (radius + 0.45) * math.sqrt(max(0.0, 1 - n[1] ** 2)) / n[1] + 0.08 if n[1] < 0.9995 else 0.10; c = pos + [0, lift, 0]
        if vel is None:
            v = solve_pad(c + [0, 0.1, 0], target, apex)
    sp = float(np.linalg.norm(v)); n = v / sp
    if n[1] < 0.9995:
        pl = mf.cylinder(radius + 0.45, 1.0, 16); top = pl.P[:, 1] > 0.5; pl.P[top, 1] = lift - 0.13 - (n[0] * pl.P[top, 0] + n[2] * pl.P[top, 2]) / n[1]; pl.P[~top, 1] = -0.6; pl.recompute_normals(False); B("iron", pl.move(*pos), (0.32, 0.32, 0.36), "mesh")
    s.jump_pad(tuple(c), normal=tuple(n), speed=sp, radius=radius, model=False); T = np.eye(4); T[:3, 3] = c
    if n[1] < 0.9995:
        T[:3, :3] = look_rotation(n, (0, 1, 0)) @ rot_x(90)[:3, :3]
    B("iron", turn([(radius + 0.25, -0.12), (radius + 0.25, 0.03), (0.0, 0.03)], 14).transform(T), (0.62, 0.64, 0.70), "mesh")
    for (a, b) in ((radius, radius * 0.55), (radius * 0.35, radius * 0.12)):
        glow(mf.ring(a, b, 14).move(0, 0.06, 0).transform(T), "#ffb03d")
    lamp(c + n * 1.2, AMBER, 14, 9); PADS.append(dict(kind=kind, pos=c, vel=v, target=None if target is None else np.asarray(target, float))); KEEP.append((*pos, radius + 1.2))


def simulate_pads(out):
    """Fly every pad against the built collision (feet, hip and head rays). Good = nothing stops it on the way up and it lands within 3.5 m of the aim."""
    from mapforge.mapdata import MapData
    bvh = MapData(out).collision_bvh(); rows = json.load(open(os.path.join(out, "gameplay.json")))["jumpPads"]; report, bad = [], 0; offs = [np.array([0.0, h, 0.0]) for h in (0.3, 1.0, 1.75)]
    for i, (row, meta) in enumerate(zip(rows, PADS)):
        base = np.asarray(row["position"], float); tr = fly(base + [0, 0.05, 0], np.asarray(row["normal"], float) * row["speed"], dt=1 / 120.0); apex = max(q[1][1] for q in tr); P_ = np.array([q[1] for q in tr]); V_ = np.array([q[2] for q in tr]); T_ = np.array([q[0] for q in tr]); seg = np.diff(P_, axis=0); L = np.linalg.norm(seg, axis=1); first = np.full(len(seg), np.inf)
        for o in offs:
            tt, tri, _, _ = bvh.intersect(P_[:-1] + o, seg / np.maximum(L, 1e-9)[:, None], L); first = np.minimum(first, np.where(tri >= 0, tt, np.inf))
        first[T_[:-1] < 0.12] = np.inf; k = np.flatnonzero(np.isfinite(first)); tgt = meta["target"]
        if not len(k):
            verdict = "NO LANDING"; bad += 1
        else:
            k = k[0]; land = P_[k] + seg[k] / max(L[k], 1e-9) * first[k]; verdict = "lands (%.1f, %.1f, %.1f) after %.1f s" % (*land, T_[k])
            if V_[k][1] > 0.5:
                verdict += "  BLOCKED ON THE WAY UP"; bad += 1
            elif tgt is not None:
                miss, dy = float(np.linalg.norm((land - tgt)[[0, 2]])), float(land[1] - tgt[1]); verdict += "  miss %.1f m, %+.1f m" % (miss, dy)
                if miss > 3.5 or abs(dy) > 2.0:
                    verdict += "  OFF TARGET"; bad += 1
        report.append("pad %2d %-34s v=%5.1f m/s tilt %4.1f deg  top y=%6.1f (+%5.1f)  %s" % (i, meta["kind"], row["speed"], math.degrees(math.acos(max(-1.0, min(1.0, row["normal"][1])))), apex, apex - base[1], verdict))
    report.append("pads: %d, %d need work" % (len(rows), bad)); return report


# =============================================================================================== flight lines
LINES = {}


def over(p, h):
    """A line h metres above a road."""
    return [tuple(q) for q in (np.asarray(p) + [0, h, 0])[::3]]


def flight_lines():
    if LINES:
        return LINES
    R_ = {r["name"][0]: r["p"] for r in ROADS}; nk = neck_path()
    LINES.update({
        "MAST SLALOM": (spline([(58, 84, -64), (88, 88, -90), (121, 92, -92), (160, 92, -98), (180, 90, -62), (172, 88, -10), (158, 92, 50), (156, 97, 92), (128, 99, 116), (92, 98, 106), (56, 96, 66), (30, 94, 22), (-6, 92, 14), (-44, 92, 34), (-84, 92, 40), (-116, 91, 34), (-142, 90, 50), (-142, 88, 82), (-114, 87, 92), (-84, 88, 70), (-74, 90, 22), (-82, 92, -28), (-112, 92, -64), (-120, 90, -100), (-92, 88, -118), (-62, 83, -110), (-28, 88, -78), (4, 93, -46), (32, 88, -50)], True), True, YELLOW, 3.0),
        "WIRE HIGHWAY": (spline(over(R_["A"][2:-6], 2.7) + [(82, 167.0, -112), (96, 164.5, -119), (109, 158.5, -110)] + over(nk[8:-8], 3.2) + [(145, 146.0, -78), (152, 142.5, -62)] + over(R_["L"][5:-1], 2.7)), False, CYAN, 1.9),
        "BLOWHOLE DIVE": (spline([(-196, 128, 30), (-206, 96, 4), (-202, 58, -22), (-184, 24, -38), (-160, 10.5, -44), (-138, 8.6, -46.5), (-112, 8.6, -49), (-86, 8.8, -53.5), (-68, 9.4, -58.0), (-55, 13.0, -62.0), (-47.0, 21.0, -65.0), (-44.2, 32.0, -66.0), (-43.4, 46.0, -66.0), (-41.0, 62.0, -64.0), (-34.0, 78.0, -58.0), (-20.0, 90.0, -46.0)]), False, PLANKTON, 2.8),
        "WRECK RUN": (spline([(-176, 11, -44), (-140, 9, -46), (-112, 8.8, -49), (-82, 9.2, -54), (-44, 9.4, -64), (-10, 9.2, -86), (18, 9.0, -104), (44, 9.0, -124), (62, 9.2, -145), (77, 9.6, -167), (96, 10.5, -184), (128, 12.0, -192), (160, 13.5, -180), (186, 15.0, -160), (205, 19.0, -132), (212, 26, -98), (208, 36, -62), (196, 46, -30)]), False, RED, 3.0),
        "CLIFF RUN": (spline([(-168, 20, -118), (-176, 19, -66), (-184, 19, -18), (-205, 19, 34), (-201, 20, 80), (-177, 21, 118), (-152, 21, 150), (-110, 20, 176), (-52, 20, 198), (0, 19, 202), (56, 20, 196), (116, 20, 184), (172, 20, 150), (206, 19, 108), (212, 18, 50), (204, 18, 0), (213, 18, -60), (212, 18, -112), (186, 15.5, -160), (150, 19, -178), (112, 24, -163), (88, 25, -160), (40, 24, -146), (4, 22, -156), (-46, 21, -178), (-110, 20, -172), (-154, 20, -150)], True), True, VIOLET, 3.4),
        "DISH FIELD": (spline([(-132, 54, 96), (-104, 50, 104), (-86, 49.0, 104), (-62, 50, 92), (-44, 50, 84), (-32, 49.5, 98), (-29, 49.0, 118), (-10, 47.5, 122), (4, 47.0, 108), (14, 48, 92), (22, 49, 100), (46, 49.5, 101), (62, 50, 88), (78, 51, 92), (70, 52, 104), (62, 54, 112), (50, 52, 126), (44, 50, 140), (50, 50, 160), (74, 50, 160), (92, 51, 142), (112, 52, 132), (134, 54, 134)]), False, AMBER, 2.2),
        "CROWN RING": (spline([(14, 219, -32), (40, 208, -44), (62, 196, -78), (96, 180, -128), (142, 164, -96), (166, 156, -54), (166, 152, 20), (146, 152, 76), (118, 153, 100), (70, 158, 104), (0, 168, 100), (-80, 180, 90), (-124, 184, 78), (-142, 187, 44), (-132, 194, -30), (-104, 200, -80), (-70, 207, -92), (-34, 214, -68), (-10, 218, -44)], True), True, WHITE, 3.0),
        "HALL RUN": (spline([(-44, 60, -24), (-14, 53, 18), (22, 50, 24), (46, 48.6, 15), (66, 48.0, 12), (96, 47.6, 12), (126, 48.2, 12), (148, 51, 22), (150, 54, 44), (139.4, 55.4, 68), (138.6, 55.4, 84), (138.6, 56.0, 100), (134, 60, 124), (112, 66, 150)]), False, HOT, 2.6),
    }); return LINES


def build_lines():
    """Rings that mark the lines: a few, where a line would be missed."""
    L = flight_lines()

    def ring_at(name, fs, R):
        p, closed, col, need = L[name]; t = np.gradient(p, axis=0)
        for f in fs:
            i = int(f * (len(p) - 1)); ring_light(p[i], t[i], R, col, 18, 0.16); lamp(p[i], col, 40, 16)
    ring_at("MAST SLALOM", (0.085, 0.30, 0.52, 0.72, 0.90), 5.0); ring_at("BLOWHOLE DIVE", (0.24, 0.44, 0.93), 5.0); ring_at("WRECK RUN", (0.52, 0.72, 0.93), 5.0); ring_at("CLIFF RUN", (0.04, 0.20, 0.40, 0.56), 5.4); ring_at("CROWN RING", (0.0, 0.14, 0.33, 0.45, 0.60, 0.80), 5.4); ring_at("DISH FIELD", (0.07, 0.47, 0.93), 4.4); ring_at("HALL RUN", (0.10, 0.93), 4.8)


# =============================================================================================== people, guns, pads
def build_gameplay():
    g = lambda x, z: float(ground(x, z))                                                                                                                          # noqa: E731
    s.warmup((0.0, g(0, 164) + 0.06, 164.0), yaw=180)
    rows = {1: [(-126, 34), (-131, 30), (-126, 27), (-150, 42), (-145, 38), (-140, 44), (-112, 86), (-124, 86)],
            2: [(146, 58), (142, 62), (153, 26), (146, 42), (106, 100), (112, 60), (106, 64), (150, 100)],
            3: [(-5, 166), (5, 166), (-5, 160), (6, 154), (0, 170), (-32, 150), (-38, 146), (-34, 156)],
            4: [(-18, -128), (-16, -122), (-20, -118), (2, -122), (4, -128), (52, -84), (58, -80), (50, -78)]}
    for t in rows:                                                                                                                                                # the first four of a team stand under a roof
        x, z, yaw = HUTS[t - 1]; M = at(x, HUT_Y[t - 1], z, yaw)
        for (a, b, w) in ((-1.4, 3.3, 0), (1.4, 3.3, 0), (-1.4, -3.3, 180), (1.4, -3.3, 180)):
            p = on(M, (a, 0.18, b)); s.team_spawn(t, tuple(p), yaw=(yaw + w) % 360)
    for t, ps in rows.items():
        for (x, z) in ps:
            x, y, z = level(x, z); s.team_spawn(t, (x, y + 0.08, z), yaw=math.degrees(math.atan2(12 - x, -8 - z)) % 360); KEEP.append((x, 0, z, 1.6))
    ffa = [(20, 12), (-2, -20), (-60, 24), (-100, 8), (-150, 110), (-60, 138), (18, 104), (56, 108), (120, 136), (160, 100), (134, 40), (176, -10), (160, -50), (122, -84), (72, -104), (24, -90), (-24, -96), (-66, -120), (-112, -104), (-84, -40), (40, -40)]
    for (x, z) in ffa:
        x, y, z = level(x, z); s.spawn((x, y + 0.08, z), yaw=math.degrees(math.atan2(12 - x, -8 - z)) % 360); KEEP.append((x, 0, z, 1.6))
    for (x, y, z, yaw) in ((96.0, HALL[4], 14.0, 270), (MS[0] + 12.5, SG, MS[2] + 12.5, 70), (MD[0] - 10.5, DD[0], MD[2], 250), (MC[0] - 6.0, CD[0], MC[2] - 6.0, 40), (MA[0] + 3.6, HD, MA[2] + 1.2, 25), (118.0, ROOF, 14.0, 250)):
        s.spawn((x, y + 0.08, z), yaw=yaw)
    build_loot(); build_pads(); s.team_launch(pods=False); s.kill_floor(-6.0); s.camera_far(4200)
    s.host_preset("STORM WARNING", mode="respawn", teams=0, max_players=8, damage=1.5, time_limit=480, score_limit=80, respawn_delay=3.0, jetpack=True, vehicles=True, tanks=False, helicopters=False)


def level(x, z, need=0.30, r=1.5, body=1.6):
    """The nearest place that is level and free, on the land."""
    a = np.linspace(0, 2 * math.pi, 9)[:-1]
    for R in np.arange(0.0, 15.0, 1.5):
        for q in (np.linspace(0, 2 * math.pi, max(1, int(R * 4)), endpoint=False) if R else [0.0]):
            px, pz = x + R * math.cos(q), z + R * math.sin(q); y = ground(np.append(px + r * np.cos(a), px), np.append(pz + r * np.sin(a), pz))
            if np.abs(y - y[-1]).max() < need and y[-1] > 20 and all(math.hypot(px - k[0], pz - k[2]) > k[3] + body - 1.0 for k in KEEP) and SOLID(px, float(y[-1]), pz, body):
                return px, float(y[-1]), pz
    print("  no level place near (%.0f, %.0f)" % (x, z)); return x, float(ground(x, z)), z


def SOLID(x, y, z, r):
    """True when no box or placed thing stands within r metres."""
    p = np.array([x, y + 0.9, z])
    for b in s.boxes:
        c, h = np.array(b["center"]), np.array(b["size"]) / 2
        if np.abs(p - c).max() > h.max() * 1.75 + r + 1:
            continue
        qx, qy, qz, qw = b.get("rotation", [0, 0, 0, 1]); R = np.array([[1 - 2 * (qy * qy + qz * qz), 2 * (qx * qy - qz * qw), 2 * (qx * qz + qy * qw)], [2 * (qx * qy + qz * qw), 1 - 2 * (qx * qx + qz * qz), 2 * (qy * qz - qx * qw)], [2 * (qx * qz - qy * qw), 2 * (qy * qz + qx * qw), 1 - 2 * (qx * qx + qy * qy)]]); l = np.abs((p - c) @ R) - h
        if (l < [r, 0.8, r]).all():
            return False
    for (mat, col), ms in BIN.items():
        if col:
            for m in (ms if col != "ramp" else [q[1] for q in ms]):
                lo, hi = m.P.min(0) - r, m.P.max(0) + r
                if (p > lo - [0, 0.5, 0]).all() and (p < hi).all() and np.prod((hi - lo)[[0, 2]]) < 420:
                    return False
    return True


def fit(pos, target, apexes):
    """The lowest top that carries a launched player clear of the rock."""
    for ap in apexes:
        tr = fly(np.asarray(pos, float) + [0, 0.6, 0], solve_pad(np.asarray(pos, float) + [0, 0.6, 0], target, ap), dt=1 / 60.0); P_ = np.array([q[1] for q in tr]); V_ = np.array([q[2] for q in tr]); k = np.flatnonzero((V_[:, 1] > -3.0) & (np.arange(len(P_)) > 6)); f = unit(np.asarray(target, float) * [1, 0, 1] - np.asarray(pos, float) * [1, 0, 1]); sd = np.array([f[2], 0, -f[0]]); hit = False
        for o in (sd * 1.2, -sd * 1.2, sd * 0 + [0, 1.8, 0], f * 1.3, f * 0):
            a = P_[k[:-1]] + o; d = P_[k[1:]] - P_[k[:-1]]; L = np.linalg.norm(d, axis=1); hit |= bool(GROUND["bvh"].occluded(a, d / L[:, None], L).any())
        if not hit:
            return ap
    return None


def build_loot():
    g = lambda x, z: float(ground(x, z))                                                                                                                          # noqa: E731
    for (x, z) in ((12, 22), (24, -20), (-18, -4), (-62, 16), (-126, 44), (-104, 78), (-118, 112), (-160, 60), (-66, 60), (2, 142), (-54, 144), (52, 88), (118, 70), (142, 100), (150, 14), (182, 44), (134, -64), (166, -90), (104, -112), (36, -70), (28, -100), (-14, -76), (-30, -52), (-72, -104), (-108, -78), (-40, -138), (-128, -16), (10, 60), (84, -40), (124, 134), (-78, -46)):
        table(*level(x, z, 0.22, 1.7, 2.4))
    for (x, y, z) in ((84.0, HALL[4], 14.0), (108.0, HALL[4], 9.0), (90.0, HALL[4] + 6.0, -3.7), (102.0, HALL[4] + 6.0, 27.7), (72.0, ROOF, 0.0), (120.0, ROOF, 12.0)):
        s.loot((x, y + 0.08, z)) if abs(y - HALL[4] - 6.0) < 0.1 else table(x, y, z)
    for (x, y, z) in ((MN[0] + 8.6, ND[0], MN[2] + 2.4), (MN[0] - 4.6, ND[1], MN[2] - 4.6), (MN[0] + 6.0, ND[2], MN[2] + 3.6), (MS[0] - 9.5, SG, MS[2] - 3.0), (MS[0] + 3.0, SG, MS[2] + 9.5), (MS[0] - 9.0, SR, MS[2] - 4.0), (MD[0], DD[0], MD[2] - 11.2), (MD[0] + 8.0, DD[1], MD[2] + 9.0), (MA[0] - 2.0, HD, MA[2] + 7.0), (MA[0] + 2.8, HA, MA[2] - 2.8), (MB[0] + 2.8, HB, MB[2] - 2.8), (MC[0] - 5.6, CD[0], MC[2] + 5.6), (MC[0] + 5.6, CD[1], MC[2] - 1.0), (HOLE[0] - 4.2, 2.6, HOLE[2] + 1.0)):
        s.loot((float(x), float(y) + 0.08, float(z)))
    for M, w, d, h in BUNKERS:
        p = on(M, (-w / 4, 0.1, 0.2)); s.loot(tuple(p))
    for (k, q) in (("bow", (1.5, 1.86, 18.0)), ("bow", (2.0, 8.88, 22.0)), ("stern", (-1.0, 1.86, 12.0)), ("stern", (2.4, 7.86, 17.5))):
        s.loot(tuple(on(SHIPM[k], q)))
    for (x, y, z) in ((30.0, 43.0, -6.0), (-134.0, None, 62.0), (152.0, None, 72.0), (96.0, HALL[4], 0.0), (-6.0, None, 150.0), (6.0, None, -112.0), (-70.0, None, -82.0), (MS[0] - 7.0, SR, MS[2] + 8.0), (120.0, None, -104.0), (MD[0] - 9.0, DD[1], MD[2] + 6.0)):
        x, y, z = level(x, z, 0.22, 1.7, 2.2) if y is None else (x, y, z); s.health_station((x, y + 0.16, z), model=False); KEEP.append((x, y, z, 2.0)); B("iron", turn([(1.4, -0.3), (1.4, 0.18), (0.0, 0.18)], 14).move(x, y, z), (0.62, 0.64, 0.70), "mesh"); glow(mf.disc(1.1, 14).move(x, y + 0.21, z), "#3dffa0"); lamp((x, y + 1.0, z), "#3dffa0", 9, 8)
        for q in ((1.5, 0.34), (0.34, 1.5)):
            B("iron", mf.box(q[0], 0.02, q[1]).move(x, y + 0.22, z), (0.95, 1.0, 0.97))
    nb = len(s.items); s.scoreboard((8.2, 57.4, -31.0), 0.0, 9.0, height=3.4, mat=MAT["iron"], trim=MAT["glow"]); s.scoreboard((0.0, 51.0, 180.4), 180.0, 9.0, height=3.2, mat=MAT["iron"], trim=MAT["glow"]); s.scoreboard((HALL[0] - 1.0, 60.6, 12.0), 270.0, 10.0, height=3.4, mat=MAT["iron"], trim=MAT["glow"])
    for it in s.items[nb:]:
        colored(it.mesh, (0.17, 0.16, 0.20) if s.mats[it.mat].name == MAT["iron"].name else rgb(AMBER))
    for (x, z, y0, y1) in ((3.6, -31.6, 43.0, 57.6), (12.8, -31.6, 43.0, 57.6)):                                                                                   # what carries the board over the stage
        B("iron", rod((x, y0, z), (x, y1, z), 0.16), BLACK)


def build_pads():
    g = lambda x, z: float(ground(x, z)); G3 = lambda x, z: (x, g(x, z), z)                                                                                       # noqa: E731
    B("conc", mf.cylinder(6.4, 2.4, 12).move(HOLE[0], 0.2, HOLE[2]), DIM, "mesh"); pad((HOLE[0], 2.6, HOLE[2]), (-24.0, g(-24, -44), -44.0), 102.0, "blowhole", 2.2)
    pad((32.4, 43.0, -4.4), (MN[0] + 7.0, ND[0], MN[2] - 0.6), ND[0] + 5.0, "yard to needle 105", 1.8); pad((MN[0] + 8.8, ND[0], MN[2] - 4.4), (MN[0] + 1.0, ND[1], MN[2] - 4.2), ND[1] + 5.0, "needle 105 to 165", 1.3); pad((MN[0] - 9.0, ND[1], MN[2] - 0.6), (MN[0] - 1.4, ND[2], MN[2] + 3.6), ND[2] + 5.0, "needle 165 to 223", 1.3)
    pad(G3(-146, 62), (-134.8, SG, 62.0), SG + 5.5, "moor to saucer gallery", 1.8); pad((MS[0], SG, MS[2] + 18.8), (MS[0], SR, MS[2] + 12.0), SR + 4.4, "saucer gallery to roof", 1.2)
    pad(G3(103, 84), (MD[0] - 9.0, DD[0], MD[2]), DD[0] + 5.0, "moor to dome 92", 1.8); pad(G3(153, 84), (MD[0] + 11.8, DD[1], MD[2]), DD[1] + 3.2, "moor to dome 110", 1.8)
    pad(G3(77, -104), (MA[0] - 2.4, HD, MA[2] + 6.4), HD + 5.0, "moor to harp 104", 1.8); pad((MA[0] + 3.4, HD, MA[2] + 7.6), (MA[0] + 1.6, HA, MA[2] + 3.0), HA + 5.0, "harp 104 to 160", 1.3); pad(G3(163, -61), (MB[0] + 2.6, HB, MB[2] + 2.4), HB + 5.0, "moor to harp 138", 1.8)
    pad(G3(-71, -86), (MC[0] + 6.4, CD[0], MC[2]), CD[0] + 5.0, "moor to crook 112", 1.8); pad((MC[0] - 7.6, CD[0], MC[2] - 7.9), (MC[0] - 3.4, CD[1], MC[2] - 2.6), CD[1] + 5.0, "crook 112 to 168", 1.3)
    pad((139.0, HALL[4], 6.0), (122.0, ROOF, 6.5), ROOF + 6.0, "yard to hall roof", 1.6)
    # out of the sea, back onto the land
    for (x, z, tx, tz, nm) in ((-128, -78, -108, -66, "west cove"), (24, -128, 14, -104, "south cove"), (128, -152, 130, -124, "south-east shelf"), (204, 28, 178, 30, "east shelf"), (-206, 66, -174, 70, "west shelf"), (70, 192, 62, 164, "north shelf"), (-96, 166, -90, 142, "north-west shelf")):
        lift((x, z), level(tx, tz), nm)
    pad((LAMP_AT[0] + 11.0, g(LAMP_AT[0] + 11.0, LAMP_AT[2] - 3.0), LAMP_AT[2] - 3.0), tuple(toward(LAMP_AT, MC, 9.0) + [0, LG, 0]), LG + 5.0, "stack to lighthouse", 1.4)
    for k, tgt, ap in ((0, (MS[0] + 15.5, SG, MS[2] + 8.0), SG + 6.0), (8, (MD[0] - 9.0, DD[0], MD[2] + 5.0), DD[0] + 6.0)):                                          # the two biggest dishes throw
        c = on(dish_frame(k), (0, 0.55, 0)); pad(tuple(c), tgt, ap, "dish %d to a mast" % k, 1.7)
    a = on(SHIPM["bow"], (4.0, 8.6, 14.0)); b = level(98.0, -121.0); pad(tuple(a), b, fit(a, b, np.arange(b[1] + 7, b[1] + 40, 3)) or b[1] + 12, "wreck to the headland", 1.4)


def lift(q, target, nm):
    """A concrete raft at the foot of a cliff with a launcher that throws you back onto the land."""
    o = unit(np.array([q[0] - target[0], 0, q[1] - target[2]])); best = None
    for k in range(18):                                                      # step away from the cliff until the throw clears it
        for tw in (0.0, 14.0, -14.0, 28.0, -28.0):
            d = rot_y(tw)[:3, :3] @ o; L = math.hypot(q[0] - target[0], q[1] - target[2]) + 1.5 * k; c = np.array([target[0] + d[0] * L, 1.4, target[2] + d[2] * L]); ap = fit(c, target, (target[1] + 7.0, target[1] + 12.0))
            if ap and max(ground(c[0] + np.array([-3, 3, 3, -3, 0]), c[2] + np.array([-3, -3, 3, 3, 0]))) < 1.6 and abs(c[0]) < 232 and abs(c[2]) < 202:
                best = (c[0], c[2], ap); break
        if best:
            break
    if best is None:
        print("  no lift fits:", nm); return
    x, z, ap = best; m = mf.box(7.0, 2.6, 7.0); m.P[m.P[:, 1] < 1.0] *= np.float32([2.2, 1, 2.2]); m.recompute_normals(False); B("conc", m.move(x, -1.2, z), DIM, "mesh")                                                         # sloping sides: you can walk up out of the water
    for a, b in ((-3, -3), (3, -3), (-3, 3), (3, 3)):
        B("iron", rod((x + a, 1.2, z + b), (x + a, 3.4, z + b), 0.09), YELLOW); bulb((x + a, 3.6, z + b), color=RED, r=0.24)
    lamp((x, 4.0, z), AMBER, 60, 18); pad((x, 1.4, z), target, ap, "lift, " + nm, 1.8)


# =============================================================================================== pictures
def preview_shots():
    W, H = 1600, 900; q = lambda n, p, l, f=90, **k: dict(name=n, position=[float(v) for v in p], lookAt=[float(v) for v in l], fov=f, width=W, height=H, **k)    # noqa: E731
    e = 1.65; g = lambda x, z, l, f=90, n="": q(n, (x, ground(x, z) + e, z), l, f)                                                                              # noqa: E731
    out_ = [q("01-overview-nne", (150, 210, 420), (0, 80, 0), 50), q("02-overview-sw", (-380, 170, -330), (0, 80, 0), 50), q("03-overview-e", (460, 150, 40), (0, 80, 0), 50), q("04-from-the-sea", (-60, 12, -360), (0, 96, 0), 62), q("05-top", (0, 640, -1), (0, 0, 0), 45),
            g(6, 166, (6, 74, 40), 90, "10-warmup-eye"), g(26, 14, (10, 60, -20), 90, "11-yard-eye"), g(-2, 18, (12, 50, -30), 90, "12-stage"), g(-96, 40, (-120, 90, 64), 95, "13-saucer-foot"), g(110, 58, (130, 74, 86), 95, "14-dome-foot"), g(70, -92, (116, 90, -96), 95, "15-harp-foot"), g(-66, -66, (-94, 96, -88), 95, "16-crook-foot"),
            g(56, 14, (100, 50, 12), 85, "17-hall-west"), q("18-hall-inside", (70, HALL[4] + e, 6), (110, 48, 14)), q("19-hall-roof", (70, ROOF + e, 3), (112, 62, 16)), g(-60, 92, (10, 56, 126), 90, "20-dish-field"), g(-22, -48, (-60, 42, -80), 90, "21-blowhole-rim"),
            q("22-cave-chamber", (-70, 3.6, -48), (-40, 14, -70), 95), q("23-cave-west-mouth", (-172, 7, -40), (-120, 14, -48), 85), q("24-cave-exit", (40, 6, -118), (80, 9, -172), 85), q("25-wreck", (30, 10, -160), (86, 10, -166), 85), q("26-wreck-hold", on(SHIPM["bow"], (1.0, 3.2, 21.0)), on(SHIPM["bow"], (0, 4.0, 0.0)), 95), q("27-lighthouse", (-178, 34, -108), (-206, 48, -128), 85),
            q("28-arch", (140, 8, -192), (190, 18, -156), 85), g(-20, -120, (-56, 58, -132), 85, "29-battery-ear"), g(150, 24, (172, 42, 36), 80, "30-east-bunker"), g(-140, 22, (-158, 43, 32), 80, "31-west-bunker"), g(-88, 14, (-108, 41, 29), 80, "34-hut-west"), g(178, 62, (150, 42, 50), 80, "35-hut-east"), g(-30, 52, (-20, 40, 66), 90, "36-field-wall"), g(74, -34, (118, 46, -40), 90, "37-south-moor"), g(44, 158, (20, 38, 146), 80, "38-hut-north"), q("32-viaduct", (0, 37.65, 196), (0, 40, 320), 85), q("33-cliff-edge", (-164, ground(-164, 24) + e, 24), (-206, 30, -128), 90),
            q("40-needle-top", (MN[0] + 5.6, ND[2] + e, MN[2] + 4.6), (92, 158, -112), 95), q("41-needle-165", (MN[0] - 7.0, ND[1] + e, MN[2] + 3.6), (-118, 130, 62), 95), q("42-needle-105", (MN[0] + 7.6, ND[0] + e, MN[2] + 3.0), (0, 60, -130), 95), q("43-saucer-gallery", (MS[0] + 14, SG + e, MS[2] + 13.0), (40, 110, 60), 95), q("44-saucer-studio", (MS[0] + 11, SG + e, MS[2] + 7.0), (MS[0] - 6, SG + 1.4, MS[2] - 6), 95), q("45-saucer-roof", (MS[0] - 11, SR + e, MS[2] + 3), (12, 146, -8), 90),
            q("46-dome-110", (MD[0] - 12, DD[1] + e, MD[2] + 7), (12, 150, -8), 95), q("47-dome-92", (MD[0] - 9, DD[0] + e, MD[2] + 7), (0, 70, 160), 95), q("48-harp-top", (MA[0] - 3, HA + e, MA[2] + 3.6), (152, 138, -72), 95), q("49-harp-neck", neck_path()[8] + [0, e, 0], neck_path()[-3] + [0, 1, 0], 90), q("50-crook-168", (MC[0] + 7, CD[1] + e, MC[2] - 4), (12, 190, -8), 95), q("51-crook-112", (MC[0] - 6.4, CD[0] + e, MC[2] + 6), (-206, 60, -128), 95), q("52-ship-mast", (SHIP_MAST[0] + 2.8, SHIP_TOP + e, SHIP_MAST[2] - 2.0), (-20, 80, -110), 95)]
    for r in ROADS:
        if r["name"][0] in "AEGJ":
            p = r["p"]; k = int(0.38 * len(p)); out_.append(q("6%s-road" % r["name"][0], p[k] + [0, e, 0], p[min(k + 8, len(p) - 1)] + [0, 1.0, 0]))
    for n_, (name, (p, closed, col, need)) in enumerate(flight_lines().items()):
        n = len(p)
        for k, f in enumerate({"BLOWHOLE DIVE": (0.16, 0.36, 0.60), "WRECK RUN": (0.10, 0.50, 0.66), "HALL RUN": (0.12, 0.42, 0.68)}.get(name, (0.08, 0.42, 0.76))):
            i = int(f * n); j = min(i + 15, n - 1) if not closed else (i + 15) % n; out_.append(q("7%d-%s-%d" % (n_, name.lower().replace(" ", "-"), k + 1), p[i], p[j]))
    return out_


def grid_bounds(out):
    """The bots lay their 6 m cells from boundsMin (4 m below it in height): cell edges on multiples of six, the hall floor in the lower half of a cell."""
    mp = os.path.join(out, "map.json"); man = json.load(open(mp)); man["boundsMin"] = [-264.0, GRID_Y0, -234.0]; man["boundsMax"] = [264.0, 252.0, 234.0]; json.dump(man, open(mp, "w"), separators=(",", ":"))


GRID_Y0 = -8.0


def assemble():
    build_land(); build_sea(); n0 = len(s.items); build_needle(); build_saucer(); build_dome(); build_harp(); build_crook(); build_lighthouse(); build_ship(); build_concrete(); build_hall(); build_roads(); build_dishes(); build_yard(); build_lines(); build_gameplay()
    if not GRAY:
        build_wild(); build_far()
    flush(); add(mf.concat(BEAMS), "beam", collide=None, hung=True)
    if not GRAY and not PLAN:
        A, T, n = settle(rounds=2)
        for k in np.unique(A)[:12]:
            print("     still shared: near %s facing %s" % (np.round(T[k].mean(0), 1).tolist(), np.round(n[k], 1).tolist()))


# =============================================================================================== light, sky, environment
AMB = dict(sky=(0.46, 0.47, 0.66), equator=(0.42, 0.42, 0.56), ground=(0.30, 0.29, 0.36))
SUN_I, SUN_C = 0.24, np.array([1.0, 0.86, 0.58])
MOON_E = np.array([1.02, 0.80, 0.42])             # the torn band: a low warm light from the south-south-west (display units)
FLOOR = np.array([0.110, 0.108, 0.165])           # nothing goes blacker than this
SKY_FILE = "sky_relay.jpg"
UNLIT = ("glow", "beam", "water", "glass", "sea")
JOBS = 6
BOOST_DENSITY = 1.5                               # extra pads and sky rings from the game's own scatter (gameplay.json "boostDensity")
GEO_LIMIT = 12 * 1048576                          # bytes of geometry.bytes: 72 for a vertex, 12 for a triangle
TRI_BUDGET = 140000                               # everything is one chunk per material, so the whole map is always submitted
COVER = "10-warmup-eye"                           # the picture on the map card


def moon_dir():
    a, e = math.radians(BAND_AZ), math.radians(BAND_EL)
    return np.array([math.sin(a) * math.cos(e), math.sin(e), math.cos(a) * math.cos(e)])


def set_environment():
    s.env.sky(mode="panorama", panorama=SKY_FILE, sunGlow=0.0, energy=1.0, yaw=0.0, zenith=(0.05, 0.05, 0.12), horizon=HAZE, nadir=tuple(0.5 * c for c in HAZE), clouds=0.0)
    s.env.sun(azimuth=BAND_AZ, elevation=BAND_EL, color=tuple(SUN_C), intensity=SUN_I, shadows=False, shadowStrength=0.0)
    s.env.ambient(sky=AMB["sky"], equator=AMB["equator"], ground=AMB["ground"], intensity=1.0)
    s.env.fog(density=0.0, color=HAZE, enabled=False)
    s.env.reflections(0.8); s.env.data["reflections"]["probe"] = [-30.0, 150.0, 20.0]
    s.env.light_pool(max=6, distance=45)


def sky_radiance(d):
    """What an open patch of sky adds, by direction: violet slate above, brass low in the south-south-west."""
    y = np.clip(d[:, 1], 0, 1)[:, None]; w = np.clip(d @ np.array([math.sin(math.radians(BAND_AZ)), 0.0, math.cos(math.radians(BAND_AZ))]), 0, 1)[:, None]
    return (np.array([0.40, 0.42, 0.68]) * (0.75 + 0.40 * y) + np.array([0.90, 0.62, 0.22]) * w ** 5 * (1 - y) ** 3) * (d[:, 1:2] > -0.02)


def paint_sky(path, W=2048, H=1024):
    """Storm dusk: a slate and violet lid of cloud torn open along the south-south-west, so one ragged yellow band lies on the horizon; rain hangs on both sides."""
    from PIL import Image
    az = (np.arange(W) + 0.5) / W * 2 * np.pi; el = (0.5 - (np.arange(H) + 0.5) / H) * np.pi
    A, E_ = np.meshgrid(az, el); dx, dy, dz = np.sin(A) * np.cos(E_), np.sin(E_), np.cos(A) * np.cos(E_); e = np.degrees(E_); c = lambda *a: np.array(a, float)          # noqa: E731
    off = np.abs((np.degrees(A) - BAND_AZ + 180) % 360 - 180); side = np.exp(-(off / 62.0) ** 2); wide = np.exp(-(off / 100.0) ** 2)
    n1 = nz.fbm3(dx * 1.7 + 5, dy * 6.5, dz * 1.7, 5, seed=3); n2 = nz.fbm3(dx * 4.6 + 1, dy * 17, dz * 4.6 + 4, 5, seed=9); n3 = nz.fbm3(dx * 12, dy * 40, dz * 12, 4, seed=15); n4 = nz.fbm3(dx * 28, dy * 80, dz * 28, 3, seed=19)
    t = smoothstep(0, 65, e)[..., None]; lid = c(0.225, 0.205, 0.330) * (1 - t) + c(0.105, 0.100, 0.200) * t                                                             # the lid
    roll = np.clip(0.5 + 1.15 * n1 + 0.55 * n2 + 0.28 * n3, 0, 1.3); lid = lid * (0.42 + 1.05 * roll)[..., None]; lit = np.clip(0.62 - 3.4 * (n2 - np.roll(n2, -9, 0)) * 2.4 + 0.6 * n3, 0, 1)
    lid = lid + (wide * np.exp(-np.clip(e, 0, 90) / 20.0) * lit ** 1.5)[..., None] * c(0.60, 0.36, 0.20) * 0.85 + (np.exp(-np.clip(e, 0, 90) / 45.0) * lit ** 2)[..., None] * c(0.16, 0.12, 0.26) * 0.55
    # the tear: open sky under the ragged edge of the lid, brightest at the water line
    edge = 7.6 * side + 2.4 * wide + 7.5 * n1 * wide + 5.0 * n2 * wide + 2.2 * n3 + 0.9 * n4 - 1.0; gap = smoothstep(-0.7, 0.9, edge - e) * smoothstep(0.04, 0.30, wide); q = np.clip(e / 9.0, 0, 1)[..., None]
    band = (c(1.00, 0.86, 0.42) * (1 - q) + c(0.98, 0.58, 0.20) * q) * (0.30 + 0.78 * side)[..., None] + c(0.30, 0.22, 0.34) * (1 - side)[..., None] * 0.7; streaks = smoothstep(0.10, 0.34, nz.fbm3(dx * 3, dy * 60, dz * 3, 4, seed=27)); band = band * (1 - 0.55 * streaks * (0.4 + 0.6 * smoothstep(1, 6, e)))[..., None]
    sky = lid * (1 - gap[..., None]) + band * gap[..., None]; rim = np.exp(-((edge - e) / 1.5) ** 2) * side; sky = sky + rim[..., None] * c(1.0, 0.70, 0.30) * 0.42
    # rain: grey curtains that lean with the wind, thick away from the band
    lean = np.degrees(A) + 0.60 * e; bnd = nz.fbm3(np.sin(np.radians(lean)) * 7, np.cos(np.radians(lean)) * 7, np.zeros_like(lean) + 2.2, 4, seed=21); rain = smoothstep(0.00, 0.32, bnd) * smoothstep(38, 6, e) * smoothstep(-2, 2, e) * (0.25 + 0.75 * smoothstep(22, 80, off)); fine = 0.5 + 0.5 * nz.fbm3(np.sin(np.radians(lean)) * 60, np.cos(np.radians(lean)) * 60, np.zeros_like(lean), 2, seed=23)
    sky = sky * (1 - 0.55 * rain[..., None]) + c(0.185, 0.180, 0.275) * (0.55 * rain * (0.70 + 0.6 * fine))[..., None]
    lo = e < 0; g = np.exp(np.clip(e, -90, 0) / 20)[..., None]; low = sea_edge(off) * (0.40 + 0.60 * smoothstep(-30, -6, e))[..., None]; sky = np.where(lo[..., None], low, sky)
    Image.fromarray((np.clip(sky, 0, 1) * 255 + 0.5).astype(np.uint8)).save(path, quality=94)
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
    lean_colliders(); vis = [it for it in s.items if it.visible]; col = [it.collider for it in s.items if it.collide and it.collide != "box"]
    used = 72 * (sum(it.mesh.nv for it in vis) + 1.065 * sum(m.nv for m in col)) + 12 * (sum(it.mesh.nt for it in vis) + sum(m.nt for m in col)) + 4000     # collision chunks repeat about 6% of their corners
    room = int((GEO_LIMIT - 12000 - used) / 56); print("  geometry: %.0f KiB before the refinement, room for %d triangles more" % (used / 1024, room))
    refine(shell, bake, max(0, min(room, TRI_BUDGET - sum(it.mesh.nt for it in vis))), 2 if FAST else 3)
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


def check_strikes(bvh):
    """Open sky above every place the lightning may hit."""
    P_ = np.array(STRIKES, float); t, tri, _, _ = bvh.intersect(P_ + [0, 0.05, 0], np.tile([0, 1.0, 0], (len(P_), 1)), 500.0); bad = np.flatnonzero(tri >= 0); print("lightning: %d strike points, %d covered%s" % (len(P_), len(bad), "" if not len(bad) else ": " + ", ".join(str(np.round(P_[k], 1).tolist()) for k in bad)))


def check_roads(bvh):
    """Head room and shoulder room along every cable road, without its last metres at each end."""
    for r in ROADS:
        p = r["p"]; q = np.concatenate([p[:-1] + (p[1:] - p[:-1]) * t for t in (0.0, 0.5)]); d = unit((p[-1] - p[0]) * [1, 0, 1]); sd = np.array([d[2], 0, -d[0]]); worst = 9.0; where = None
        for o in (-0.9, 0.0, 0.9):
            t, tri, _, _ = bvh.intersect(q + sd * o + [0, 0.35, 0], np.tile([0, 1.0, 0], (len(q), 1)), 8.0); t = np.where(tri >= 0, t + 0.35, 9.0); i = int(np.argmin(t))
            if t[i] < worst:
                worst, where = float(t[i]), q[i]
        L = np.linalg.norm(p[-1] - p[0]); cut = False
        for o in (-0.9, 0.0, 0.9):
            a = p[:-1] + sd * o + [0, 1.0, 0]; e = np.diff(p, axis=0); l = np.linalg.norm(e, axis=1); h = bvh.occluded(a, e / l[:, None], l); cut |= bool(h.any()); where = a[int(np.argmax(h))] if h.any() else where
        if worst < 2.4 or cut:
            print("  road %-26s %s at %s" % (r["name"], "BLOCKED" if cut else "head room %.1f m" % worst, np.round(where, 1).tolist()))


if __name__ == "__main__":
    for _a in sys.argv:
        if _a.startswith("--draw="):
            draw_part(int(_a[7:])); raise SystemExit
    t0 = time.time(); os.makedirs(STAGE, exist_ok=True); set_environment(); assemble()
    from mapforge.raycast import BVH
    from mapforge.mapdata import _box_tris
    T = np.concatenate([np.asarray((it.collider or it.mesh).P[(it.collider or it.mesh).I], np.float32) for it in s.items if it.collide] + [_box_tris(b).astype(np.float32) for b in s.boxes])
    print("assembled: %d render triangles, %d boxes, %.1f s" % (sum(it.mesh.nt for it in s.items if it.visible), len(s.boxes), time.time() - t0))
    solid_bvh = BVH(T); ok, rep = check_lines(solid_bvh); per = {}
    if not ok:
        blame()
    check_strikes(solid_bvh); check_roads(solid_bvh)
    for it in s.items:
        if it.visible:
            per[s.mats[it.mat].name] = per.get(s.mats[it.mat].name, 0) + it.mesh.nt
    print("  " + ", ".join("%s %d" % kv for kv in sorted(per.items(), key=lambda a: -a[1])))
    check_markers(solid_bvh); tidy()
    if not GRAY and not PLAN:
        bake_light()                                                         # also makes the colliders lean, it needs their size
    else:
        lean_colliders()
    sky = os.path.join(STAGE, SKY_FILE); paint_sky(sky, *((256, 128) if PLAN else (2048, 1024)))
    keep = s.validate; s.validate = lambda: ([], []); out = s.build(OUT, cell=-1); s.validate = keep; shutil.copyfile(sky, os.path.join(out, SKY_FILE)); grid_bounds(out); trim_textures(out)
    gp = os.path.join(out, "gameplay.json"); play = json.load(open(gp)); play["boostDensity"] = BOOST_DENSITY; play["lightning"] = [dict(zip("xyz", [round(float(v), 2) for v in p])) for p in STRIKES]; json.dump(play, open(gp, "w"), indent=1)   # the scene writer has no setter
    prep = simulate_pads(out); os.makedirs(EVIDENCE, exist_ok=True); open(os.path.join(EVIDENCE, "pads-and-lines.txt"), "w").write("\n".join(rep + ["", "ROADS"] + ["%-28s %4.0f m  steepest %4.1f degrees" % (r["name"], r["length"], r["slope"]) for r in ROADS] + [""] + prep) + "\n"); print("\n".join(prep))
    if PLAN:
        print("plan %.1f s" % (time.time() - t0)); raise SystemExit
    import forge_install
    errors, warns = forge_install.validate(out); geo = os.path.getsize(os.path.join(out, "geometry.bytes")); print("  geometry.bytes: %d bytes, limit %d" % (geo, GEO_LIMIT))
    if geo > GEO_LIMIT:
        errors = list(errors) + ["geometry.bytes is over 12 MiB"]
    for w in warns:
        if "exceeds boundsMin/boundsMax" not in w:
            print("  validate warning:", w)
    for e in errors:
        print("  VALIDATE ERROR:", e)
    from PIL import Image
    tex = sum(int(np.prod(Image.open(os.path.join(out, f)).size)) * 4 * 1.333 for f in os.listdir(out) if f.endswith((".png", ".jpg"))) / 1048576
    print("  textures after trimming: %.1f MB decoded; %.1f s" % (tex, time.time() - t0))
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
