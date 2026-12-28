#!/usr/bin/env python3
"""THE HULL (forge:hull) - Warp Speed 0.3.0 combat map, the finale: a supertanker in a drained dry dock, its bow cut open like a cathedral door.

    systemd-run --user --scope -p MemoryMax=8G -p MemorySwapMax=0 python3 tools/speed-maps/build_hull.py [flags]
      --plan         everything placed and checked, no light, no pictures (about 20 s)
      --gray         shapes and gameplay only, no light bake
      --fast         coarse light bake, half-size previews (iteration)
      --no-preview   skip the offline renders        --shots=a,b   only shots whose name starts with a or b
      --check        run mapforge.check on the built folder
      --install      seal, copy into StreamingAssets and add the forge-index row (never by default)

x = east, z = north, y = up. The quay is y = 0, the dock floor -18, the sea outside -2.
The ship lies along x: bow cut at x = -150 (west), stern at x = 165. Keel -9, hold floor -6, gallery +6, deck +18.
Inside: six holds of 36 m with torn bulkheads (one light color each), the engine room, the steering flat, the south propeller tunnel.
Crane 1 (x = -166) holds the propeller in front of the open bow, crane 2 (x = 12) holds an engine over the open hatch of hold 5.
North quay: scrap yard. South quay: the shed with the vault, reached from the dock floor by a tunnel and a sunken ramp.
All light is baked into vertex colors here (moon in the east, floods, work lamps, two bounces).
Uses the mapforge toolkit read-only and never calls its install(). Generic helpers come from build_relay.py and build_backstage.py.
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
SLUG, MAP_ID, TITLE, CREATOR = "hull", "forge:hull", "THE HULL", "SPEED"
STAGE = os.path.join(HERE, "build", SLUG)
OUT = os.path.join(STAGE, "forge-" + SLUG)
EVIDENCE = os.path.expanduser("~/ashfall/campaign/speed/v030/maps/" + SLUG)
PREVIEWS = os.path.join(EVIDENCE, "previews")
G = 9.8
LAUNCH_FREE, COAST_KNEE, COAST_DECAY, K_DRAG = 0.3, 30.0, 0.8, 9.8 / 95.0 ** 2      # FlightMachine.Launch, CoastKnee, CoastDecay, belly terminal speed
GRAY, FAST, PLAN = "--gray" in sys.argv, "--fast" in sys.argv, "--plan" in sys.argv
MOON_AZ, MOON_EL = 90.0, 22.5                     # behind the propeller, seen from the gate
HAZE = (0.075, 0.105, 0.085)                      # the color of the night air low over the water
BX0, BX1, BZ0, BZ1 = -260.0, 260.0, -132.0, 132.0 # play bounds

# ---------------------------------------------------------------- the plan (metres)
DF, QY, SEA = -18.0, 0.0, -2.0                    # dock floor, quay, sea
DX0, DX1, DW, DU = -238.0, 236.0, 56.0, 59.0      # dock: west gate, east head, half width at the floor, half width above the ledge
LEDGE = -6.0                                      # the walkway along both dock walls
LX0, LX1, LZ = -250.0, 250.0, 130.0               # the island
KEEL, HF, GAL, DK = -9.0, -6.0, 6.0, 18.0         # ship: bottom, hold floor, gallery, deck
BOW, STERN, HB = -150.0, 165.0, 24.0              # ship: cut bow, transom, half beam
HOLDS = [-150.0, -114.0, -78.0, -42.0, -6.0, 30.0, 66.0]     # bulkheads
ER1 = 114.0                                       # aft end of the engine room
SF = 6.0                                          # floor of the steering flat
C1, C2 = -166.0, 12.0                             # x of the two cranes
G1, G2 = (58.0, 64.0), (72.0, 80.0)               # girders: under side, top
RAIL = 62.0                                       # z of the crane rails
VAULT = np.array([84.0, 0.0, -104.0])             # the core
SHED = (40.0, 124.0, -128.0, -82.0, 15.0, 21.0)   # x0, x1, z0, z1, eaves, ridge
STAGE_AT, STAGE_W, STAGE_D = np.array([-82.0, 18.35, 0.0]), 44.0, 30.0
GAL_ROOM = (-120.0, 48.0, 60.2, 70.0)             # the gallery inside the north dock wall: x0, x1, z0, z1
SLIP = (50.0, 110.0, 122.0, -78.0, -66.0)         # sunken ramp: x at the quay, x at the bottom, x end, z0, z1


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
s.openness = False                                # vertex alpha is real alpha here (beams, decals)
s.bounds(BX0, BZ0, BX1, BZ1)
MAT, BIN = {}, {}
LAMPS, BEAMS, KEEP = [], [], []                   # lights of the bake; blended sheets; spots kept free of loose props
SHELL = set()                                     # ids of the items the light bake may refine
PADS, LOCKS, STAGE_LIGHTS = [], [], []


# =============================================================================================== textures and materials
TEXREV = 1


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
    v = 0.56 * (0.82 + 0.20 * m + 0.10 * f + 0.12 * (b - 0.5) + 0.08 * (grain - 0.5)); e = np.abs((Y * n) % 1 - 0.5); v = v * (1 - 0.08 * tg.smooth(0.42, 0.49, e)); h = 0.4 * b + 0.3 * grain; j = tg.smooth(0.490, 0.497, np.maximum(np.abs((X * 2) % 1 - 0.5), np.abs((Y * 2) % 1 - 0.5))); v = v * (1 - 0.32 * j); h = h - 0.8 * j
    a = np.dstack([v * 1.0, v * 0.99, v * 0.98]); run = np.repeat(tg.n01(size, 28, 3, seed + 4)[:1], size, 0); down = (Y * 2) % 1; dark = tg.smooth(0.50, 0.78, run * 0.75 + 0.35 * m) * (1 - 0.45 * down); a = tg.mix(a, a * [0.40, 0.41, 0.46], dark * 0.50)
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


def _t_hull(size=1024, seed=5, rev=TEXREV, **_):
    """Ship's side, 18 m a tile: welded plates in uneven strakes, replaced plates, long rust runs from the seams, scrapes along the length. Neutral: the vertex color paints it."""
    X, Y = nz.grid(size); f = tg.n01(size, 48, 3, seed); m = tg.n01(size, 3, 5, seed + 1, warp=0.5); g = tg.n01(size, 14, 4, seed + 2, warp=0.4)
    ye = np.array([0.0, 0.20, 0.37, 0.58, 0.79, 1.0]); r_ = np.clip(np.searchsorted(ye, Y, side="right") - 1, 0, 4); v = (Y - ye[r_]) / (ye[r_ + 1] - ye[r_]); n = 3
    u = (X * n + 0.37 * r_ + 0.11 * (r_ % 2)); iu = np.floor(u).astype(int) % n; u = u % 1; tone = nz.rand01(iu, r_, seed=seed + 3); hy = (ye[r_ + 1] - ye[r_]); du = np.minimum(u, 1 - u) / n; dv = np.minimum(v, 1 - v) * hy; e = np.minimum(du, dv)
    weld = tg.smooth(0.0042, 0.0016, e); lip = tg.smooth(0.011, 0.004, e) * (1 - weld); dent = nz.tile_fbm(size, 7, 3, seed=seed + 4)
    vv = 0.62 * (0.80 + 0.22 * tone + 0.16 * (m - 0.5) + 0.10 * (f - 0.5)); a = np.dstack([vv, vv * 0.995, vv * 0.985]); fresh = nz.rand01(iu, r_, seed=seed + 5) > 0.86; a = tg.mix(a, np.ones_like(a) * [0.80, 0.77, 0.70] * (0.9 + 0.2 * f)[..., None], fresh * 0.55)
    scr = tg.smooth(0.70, 0.86, nz.fbm2(X * 5, Y * 120, 3, seed=seed + 6, period=5) * 0.5 + 0.5) * tg.smooth(0.45, 0.70, m); a = tg.mix(a, np.ones_like(a) * [0.74, 0.72, 0.70], scr * 0.45)
    run = tg.n01(size, 36, 3, seed + 7); run = np.repeat(run[:1], size, 0); run2 = np.repeat(tg.n01(size, 90, 2, seed + 8)[:1], size, 0); fade = tg.smooth(0.95, 0.05, v * hy / 0.22)
    rust = tg.smooth(0.52, 0.80, run * 0.7 + 0.25 * run2 + 0.18 * g) * fade; rust = np.maximum(rust, tg.smooth(0.70, 0.80, g * 0.8 + 0.3 * m) * 0.9); rust = np.maximum(rust, weld * 0.75 + lip * 0.45 * g)
    a = tg.mix(a, tg.ramp(np.clip(0.6 * f + 0.5 * g, 0, 1), [(0, "#54240f"), (0.55, "#a04a1c"), (1, "#d07a3a")]) * 0.95, np.clip(rust, 0, 1) * 0.80); h = 0.30 * m + 0.25 * dent + 0.12 * tone - 0.5 * lip * 0.4 + 0.9 * weld - 0.15 * rust
    return tg.out(a, h, 0.46 + 0.34 * rust + 0.10 * f, 0.0, 1 - 0.35 * lip)


def _t_inner(size=512, seed=15, rev=TEXREV, **_):
    """Inside of a cargo hold, 13 m a tile: long riveted plates in four uneven strakes, some replaced, scale of rust at the seams and short runs below them."""
    X, Y = nz.grid(size); f = tg.n01(size, 40, 3, seed); m = tg.n01(size, 3, 5, seed + 1, warp=0.5); g = tg.n01(size, 12, 4, seed + 2, warp=0.6); ye = np.array([0.0, 0.17, 0.46, 0.66, 1.0]); r_ = np.clip(np.searchsorted(ye, Y, side="right") - 1, 0, 3); hy = ye[r_ + 1] - ye[r_]; v = (Y - ye[r_]) / hy; n = np.array([1, 2, 1, 2])[r_]; q = X * n + np.array([0.10, 0.20, 0.72, 0.20])[r_]; iu = np.floor(q).astype(int) % n; u = q % 1
    du, dv = np.minimum(u, 1 - u) / n, np.minimum(v, 1 - v) * hy; e = np.minimum(du, dv); weld = tg.smooth(0.0034, 0.0014, e); lip = tg.smooth(0.026, 0.004, e) * (1 - weld); tone = nz.rand01(iu, r_, seed=seed + 3); along = np.where(dv < du, X * 44, Y * 44); riv = tg.smooth(0.0044, 0.0028, np.hypot(e - 0.012, (np.abs(along % 1 - 0.5)) / 44)); shade = tg.smooth(0.0080, 0.0034, np.hypot(e - 0.012, (np.abs(along % 1 - 0.5)) / 44)) * (1 - riv)
    vv = 0.46 * (0.80 + 0.13 * (tone - 0.3) + 0.22 * (m - 0.5) + 0.16 * (f - 0.5) + 0.14 * (g - 0.5)); a = np.dstack([vv * 1.06, vv * 1.02, vv * 0.97]); fresh = nz.rand01(iu, r_, seed=seed + 6) > 0.84; a = tg.mix(a, np.ones_like(a) * [0.56, 0.54, 0.48] * (0.85 + 0.3 * f)[..., None], fresh * 0.35)
    run = np.repeat(tg.n01(size, 30, 3, seed + 5)[:1], size, 0); rust = tg.smooth(0.50, 0.78, run * 0.7 + 0.34 * g) * tg.smooth(0.95, 0.0, v * hy / 0.24) * 0.85; rust = np.maximum(rust, tg.smooth(0.60, 0.74, g * 0.7 + 0.36 * m) * 0.75); rust = np.maximum(rust, lip * tg.smooth(0.35, 0.65, g) * 0.75); a = tg.mix(a, tg.ramp(np.clip(0.6 * f + 0.4 * g, 0, 1), [(0, "#4a2413"), (0.6, "#8c4a22"), (1, "#b06a36")]), rust * 0.62)
    a *= (1 - 0.30 * weld - 0.16 * lip + 0.22 * riv - 0.24 * shade)[..., None]; return tg.out(a, 0.35 * tone + 0.8 * riv - 0.5 * weld + 0.12 * f + 0.2 * rust, 0.66 + 0.2 * rust, 0.0, 1 - 0.3 * lip)


def _t_deckp(size=512, seed=25, rev=TEXREV, **_):
    """Deck plates, 6 m a tile: worn paint, raised lozenges in patches, tie-down rings, oil and tire scuffs."""
    X, Y = nz.grid(size); f = tg.n01(size, 44, 3, seed); m = tg.n01(size, 3, 5, seed + 1, warp=0.6); g = tg.n01(size, 9, 4, seed + 2, warp=0.6); u, v = (X * 2) % 1, (Y * 2 + 0.5 * (np.floor(X * 2) % 2)) % 1; e = np.minimum(np.minimum(u, 1 - u), np.minimum(v, 1 - v)); weld = tg.smooth(0.011, 0.004, e)
    p, q = (X + Y) * 28, (X - Y) * 28; loz = tg.smooth(0.20, 0.10, np.minimum(np.hypot((p % 2 - 1) * 0.5, (q % 2 - 1) * 1.6), np.hypot(((p + 1) % 2 - 1) * 1.6, ((q + 1) % 2 - 1) * 0.5))) * tg.smooth(0.42, 0.56, m); wear = tg.smooth(0.55, 0.68, g)
    vv = 0.56 * (0.82 + 0.26 * m + 0.14 * (f - 0.5)); a = np.dstack([vv, vv * 0.99, vv * 0.97]); a = tg.mix(a, tg.ramp(f, [(0, "#5c3018"), (1, "#a4602f")]), wear * 0.55); a = tg.mix(a, a * [0.30, 0.29, 0.31], tg.smooth(0.64, 0.80, tg.n01(size, 4, 4, seed + 4, warp=0.4)) * 0.45)
    ring = tg.smooth(0.010, 0.005, np.abs(np.hypot(u - 0.5, v - 0.5) - 0.045)); hole = tg.smooth(0.045, 0.038, np.hypot(u - 0.5, v - 0.5)); a *= (1 - 0.40 * hole - 0.32 * weld + 0.18 * ring + 0.12 * loz)[..., None]
    return tg.out(a, 0.35 * loz + 0.6 * weld + 0.5 * ring - 0.4 * hole + 0.14 * f, 0.52 + 0.28 * wear - 0.12 * loz, 0.0, 1 - 0.3 * hole)


def _t_dirt(size=512, seed=35, rev=TEXREV, **_):
    """Yard ground, 12 m a tile: oil-black earth pressed flat, tire lines, metal crumbs, wet hollows."""
    X, Y = nz.grid(size); f = tg.n01(size, 44, 3, seed); m = tg.n01(size, 3, 5, seed + 1, warp=0.6); k = tg.n01(size, 9, 4, seed + 2, warp=0.6); v = 0.36 + 0.20 * (m - 0.5) + 0.12 * (f - 0.5) + 0.12 * (k - 0.5); a = np.dstack([v * 1.04, v * 0.97, v * 0.84]); w = 0.03 * nz.tile_fbm(size, 2, 3, seed=seed + 9)
    tr = np.zeros_like(X)
    for c, amp in ((0.22, 1.0), (0.34, 1.0), (0.71, 0.7), (0.83, 0.7)):
        d = np.abs(((X + w - c + 0.5) % 1) - 0.5); tr = np.maximum(tr, tg.smooth(0.030, 0.020, d) * amp * (0.55 + 0.45 * ((Y * 60 + (X + w) * 40) % 1 > 0.45)))
    a *= (1 - 0.26 * tr)[..., None]; crumb = tg.smooth(0.76, 0.84, tg.n01(size, 60, 2, seed + 4)) * tg.smooth(0.45, 0.62, k); a = tg.mix(a, tg.ramp(tg.n01(size, 21, 2, seed + 6), [(0, "#7a3f20"), (0.6, "#96918c"), (1, "#c9a14a")]), crumb * 0.55); wet = tg.smooth(0.58, 0.68, tg.n01(size, 4, 5, seed + 5, warp=0.7)); a *= (1 - 0.50 * wet)[..., None]
    return tg.out(a, 0.5 * f * (1 - wet) - 0.4 * tr * (1 - wet) + 0.4 * crumb + 0.3 * m, 0.88 - 0.62 * wet, 0.0, 1 - 0.2 * tr)


def _cracks(X, Y, seed):
    """A few straight, forked breaks (polylines with small bends, so none of them curls into a letter)."""
    r = np.random.default_rng(seed); d = np.full(X.shape, 9.0)
    for k in range(5):
        p, a = r.random(2), r.uniform(0, 2 * np.pi); w = 0.0016
        for j in range(9):
            a += r.uniform(-0.38, 0.38) if j != 4 else 0.0; q = p + 0.026 * np.array([np.cos(a), np.sin(a)]); dx, dy = (X - p[0] + 0.5) % 1 - 0.5, (Y - p[1] + 0.5) % 1 - 0.5; e = q - p; t = np.clip((dx * e[0] + dy * e[1]) / (e @ e), 0, 1); d = np.minimum(d, np.hypot(dx - t * e[0], dy - t * e[1]) - w * (1 - j / 9)); p = q
    return tg.smooth(0.0016, 0.0, d)


def _t_slab(size=512, seed=33, rev=TEXREV, **_):
    """Dock and quay floor, 12 m a tile: poured slabs of three sizes, hair cracks, tire black, dried puddle rings, a few patched holes."""
    X, Y = nz.grid(size); f = tg.n01(size, 44, 3, seed); m = tg.n01(size, 3, 5, seed + 1, warp=0.6); k = tg.n01(size, 8, 4, seed + 2, warp=0.6); r_ = np.floor(Y * 3).astype(int) % 3; n = np.array([3, 2, 3])[r_]; u = X * n + 0.31 * r_; iu = np.floor(u).astype(int) % n; tone = nz.rand01(iu, r_, seed=seed + 3); fu, fv = u % 1, (Y * 3) % 1; e = np.minimum(np.minimum(fu, 1 - fu) / n, np.minimum(fv, 1 - fv) / 3); joint = tg.smooth(0.0040, 0.0018, e); worn = tg.smooth(0.016, 0.004, e)
    v = 0.50 * (0.84 + 0.20 * (tone - 0.5) + 0.26 * m + 0.12 * (f - 0.5) + 0.12 * (k - 0.5)); a = np.dstack([v * 1.0, v * 0.99, v * 0.95]); crack = _cracks(X, Y, seed + 5); pud = tg.n01(size, 4, 4, seed + 6, warp=0.4); wet = tg.smooth(0.60, 0.66, pud); ring = np.exp(-((pud - 0.60) / 0.012) ** 2)
    a *= (1 - 0.40 * joint - 0.14 * worn - 0.42 * crack - 0.34 * wet - 0.12 * ring)[..., None]; oil = tg.smooth(0.66, 0.80, tg.n01(size, 7, 4, seed + 7, warp=0.5)); a = tg.mix(a, a * [0.42, 0.42, 0.46], oil * 0.6); patch = (nz.rand01(iu, r_, seed=seed + 8) > 0.80) * tg.smooth(0.5, 0.52, m); a = tg.mix(a, np.ones_like(a) * [0.46, 0.45, 0.42] * (0.8 + 0.4 * f)[..., None], patch * 0.4)
    return tg.out(a, None, 0.8)


def _t_scrap(size=512, seed=45, rev=TEXREV, **_):
    """Pressed cars, 4.4 m a tile: crumpled layers of sheet in dead car colors, folds and rust."""
    X, Y = nz.grid(size); f = tg.n01(size, 40, 3, seed); w = 0.050 * nz.tile_fbm(size, 4, 4, seed=seed + 1) + 0.016 * nz.tile_fbm(size, 13, 3, seed=seed + 2); y = (Y + w) % 1; r = np.random.default_rng(seed); e = np.sort(np.concatenate([[0.0], np.cumsum(r.uniform(0.4, 2.0, 22))])); e /= e[-1]; k = np.clip(np.searchsorted(e, y, side="right") - 1, 0, 21); lo, hi = e[k], e[k + 1]; t = (y - lo) / np.maximum(hi - lo, 1e-6)
    seg = np.floor(X * 3 + nz.rand01(k, seed=seed + 3) * 3).astype(int) % 3; c = nz.rand01(k, seg, seed=seed + 4); pal = np.array([tg.rgb(q) for q in ("#7e2c22", "#2f5a6a", "#a98a2c", "#a39c8e", "#33563f", "#3f4470", "#82401f", "#5e6268", "#201e20", "#8a4a26")]); a = pal[np.minimum((c * 10).astype(int), 9)] * (0.80 + 0.50 * f)[..., None]
    a *= (0.45 + 0.80 * tg.smooth(0.0, 0.55, t) * tg.smooth(1.0, 0.80, t))[..., None]; rust = tg.smooth(0.50, 0.66, tg.n01(size, 8, 5, seed + 5, warp=0.6)); a = tg.mix(a, tg.ramp(f, [(0, "#4a2010"), (1, "#a8562a")]), rust * 0.65); g = a.mean(-1, keepdims=True); a = (g + (a - g) * 0.52) * 0.80
    return tg.out(a, 0.8 * tg.smooth(0, 0.5, t) * tg.smooth(1, 0.7, t) + 0.3 * f, 0.62, 0.0, 0.6 + 0.4 * tg.smooth(0, 0.4, t))


def _t_moon(size=512, seed=55, rev=TEXREV, **_):
    """The moon, lit full: bone with a green breath, seas with hard coasts, rayed craters."""
    X, Y = nz.grid(size); x, y = X * 2 - 1, Y * 2 - 1; r = np.hypot(x, y); f = nz.fbm2(x * 22, y * 22, 3, seed=seed) * 0.5 + 0.5; big = nz.fbm2(x * 1.7 + 0.4, y * 1.7 - 0.2, 5, seed=seed + 1) + 0.55 * nz.fbm2(x * 5, y * 5, 4, seed=seed + 2); sea = tg.smooth(0.05, 0.16, big + 0.22 * (0.4 - np.hypot(x + 0.25, y + 0.15))); v = 0.93 + 0.08 * (f - 0.5); a = np.dstack([v * 0.98, v * 1.00, v * 0.84]); a = tg.mix(a, np.ones_like(a) * [0.64, 0.71, 0.58] * (0.92 + 0.2 * f)[..., None], sea * 0.9)
    q = np.random.default_rng(seed)
    for k in range(46):
        c = q.uniform(-0.9, 0.9, 2); R = 0.012 + 0.055 * q.random() ** 3; d = np.hypot(x - c[0], y - c[1]) / R; rim = np.exp(-((d - 1) / 0.22) ** 2); a = a * (1 - 0.16 * tg.smooth(1.0, 0.8, d))[..., None] + (rim * 0.16)[..., None]
        if k < 5:
            an = np.arctan2(y - c[1], x - c[0]); ray = tg.smooth(0.35, 0.9, nz.rand01(np.floor((an + 3.2) * 9).astype(int), seed=seed + k)) * np.exp(-d / 6) * (d > 1); a = a + (ray * 0.13)[..., None]
    return tg.out(a * (1 - 0.20 * np.clip(r, 0, 1) ** 4)[..., None], None, 1.0)


def _eye(d, S, x, y, r, iris, ink, bone):
    """An angry eye: slanted lid, slit pupil."""
    P_ = lambda q: [(S * (x + r * a), S * (y + r * b)) for a, b in q]                                                                                     # noqa: E731
    d.polygon(P_([(-1.25, -0.30), (-0.2, -0.72), (0.9, -0.34), (1.32, 0.34), (0.7, 0.78), (-0.3, 0.84), (-1.0, 0.42)]), fill=bone, outline=ink); d.line(P_([(-1.25, -0.30), (-0.2, -0.72), (0.9, -0.34), (1.32, 0.34), (0.7, 0.78), (-0.3, 0.84), (-1.0, 0.42), (-1.25, -0.30), (-0.2, -0.72)]), fill=ink, width=int(S * r * 0.14), joint="curve")
    d.ellipse([S * (x - 0.52 * r), S * (y - 0.50 * r), S * (x + 0.60 * r), S * (y + 0.66 * r)], fill=iris, outline=ink, width=int(S * r * 0.07)); d.polygon(P_([(0.04, -0.46), (0.20, 0.08), (0.04, 0.62), (-0.12, 0.08)]), fill=ink); d.polygon(P_([(-1.6, -0.62), (-0.2, -1.12), (1.25, -0.52), (1.0, -0.24), (-0.2, -0.72), (-1.3, -0.30)]), fill=ink); d.ellipse([S * (x + 0.16 * r), S * (y - 0.28 * r), S * (x + 0.34 * r), S * (y - 0.10 * r)], fill=bone)


def _t_mural(size=1024, seed=30, rev=TEXREV, **_):
    """Four paintings, 2 x 2: the stage floor (a crowned skull in a burst), the thing from below that takes a ship, the eye of the bow, a pierced heart on an anchor. No words."""
    from PIL import Image, ImageDraw
    W = size // 2; S = W * 2; out_ = np.zeros((size, size, 3)); ink, bone, yel, mag, sea_, red, org = (15, 14, 18), "#eae2cc", "#ffc22e", "#ff2e97", "#127a74", "#e8281f", "#ff7a1e"
    for k in range(4):
        im = Image.new("RGB", (S, S), [yel, "#0c4a4a", "#20262a", "#d8cfb8"][k]); d = ImageDraw.Draw(im); P_ = lambda q: [(S * a, S * b) for a, b in q]                                                         # noqa: E731
        E = lambda x, y, r, c, o=0, ry=None: d.ellipse([S * (x - r), S * (y - (ry or r)), S * (x + r), S * (y + (ry or r))], fill=c, outline=ink if o else None, width=int(S * o))                       # noqa: E731
        G_ = lambda q, c, o=0.012: (d.polygon(P_(q), fill=c), d.line(P_(list(q) + [q[0], q[1]]), fill=ink, width=int(S * o), joint="curve"))                                                          # noqa: E731
        burst = lambda c, n, x, y, w=0.5: [d.polygon(P_([(x, y), (x + 1.5 * math.cos(2 * math.pi * q / n), y + 1.5 * math.sin(2 * math.pi * q / n)), (x + 1.5 * math.cos(2 * math.pi * (q + w) / n), y + 1.5 * math.sin(2 * math.pi * (q + w) / n))]), fill=c) for q in range(n)]   # noqa: E731
        if k == 0:
            burst(ink, 18, 0.5, 0.52); E(0.5, 0.52, 0.415, ink); E(0.5, 0.52, 0.385, mag); burst2 = [(0.5 + (0.375 if q % 2 else 0.30) * math.cos(2 * math.pi * q / 40), 0.52 + (0.375 if q % 2 else 0.30) * math.sin(2 * math.pi * q / 40)) for q in range(40)]; d.polygon(P_(burst2), fill=yel)
            _skull(d, S, 0.5, 0.54, 0.215, bone, ink, None, 0.014); G_([(0.29, 0.40), (0.26, 0.17), (0.38, 0.28), (0.43, 0.10), (0.50, 0.25), (0.57, 0.10), (0.62, 0.28), (0.74, 0.17), (0.71, 0.40)], red, 0.014)
            for q in range(5):
                E(0.33 + 0.085 * q, 0.365, 0.021, yel, 0.006)
        elif k == 1:
            burst("#0f5f5c", 14, 0.5, 0.0); E(0.76, 0.20, 0.12, "#d9e6b8")
            G_([(0.18, 0.42), (0.86, 0.34), (0.78, 0.52), (0.28, 0.58)], red, 0.012); G_([(0.62, 0.36), (0.62, 0.20), (0.74, 0.19), (0.74, 0.35)], bone, 0.010); d.line(P_([(0.35, 0.40), (0.33, 0.16)]), fill=ink, width=int(S * 0.012))
            for q, (x, lean, h, w) in enumerate(((0.10, 0.9, 0.72, 0.085), (0.34, -0.7, 0.62, 0.075), (0.56, 0.8, 0.80, 0.090), (0.82, -1.0, 0.76, 0.085), (0.98, -0.5, 0.52, 0.07))):
                t = np.linspace(0, 1, 34); cx = x + lean * 0.20 * np.sin(t * 3.4) + lean * 0.12 * t * np.cos(t * 5); cy = 1.02 - h * t + 0.10 * np.sin(t * 6) * t; r = w * (1 - t) + 0.010; g = np.stack([cx, cy], 1); dd = np.gradient(g, axis=0); dd /= np.linalg.norm(dd, axis=1, keepdims=True); nn = np.stack([-dd[:, 1], dd[:, 0]], 1); G_([tuple(v) for v in np.concatenate([g + nn * r[:, None], (g - nn * r[:, None])[::-1]])], [mag, "#b81f77"][q % 2], 0.012)
                for i in range(2, 31, 3):
                    E(*(g[i] + nn[i] * r[i] * 0.45), r[i] * 0.36, bone, 0.005)
            _eye(d, S, 0.45, 0.90, 0.10, yel, ink, bone)
        elif k == 2:
            burst("#2c343a", 22, 0.5, 0.52); _eye(d, S, 0.48, 0.52, 0.34, org, ink, bone)
            for q in range(7):
                a0 = -2.5 + 0.30 * q; d.line(P_([(0.48 + 0.44 * math.cos(a0), 0.52 + 0.44 * math.sin(a0)), (0.48 + 0.60 * math.cos(a0 + 0.1), 0.52 + 0.60 * math.sin(a0 + 0.1))]), fill=red, width=int(S * 0.022))
        else:
            burst("#cbbf9f", 16, 0.5, 0.46); G_([(0.47, 0.16), (0.53, 0.16), (0.545, 0.80), (0.455, 0.80)], "#27424a", 0.014); E(0.5, 0.115, 0.062, "#27424a", 0.014); E(0.5, 0.115, 0.028, "#d8cfb8", 0.010); G_([(0.30, 0.225), (0.70, 0.225), (0.70, 0.275), (0.30, 0.275)], "#27424a", 0.012)
            t = np.linspace(0.15, math.pi - 0.15, 24); o = [(0.5 + 0.36 * math.cos(v), 0.56 + 0.36 * math.sin(v)) for v in t]; i_ = [(0.5 + 0.27 * math.cos(v), 0.54 + 0.26 * math.sin(v)) for v in t[::-1]]; G_(o + [(0.10, 0.50)] + i_ + [(0.90, 0.50)], "#27424a", 0.014)
            h = [(0.5 + 0.0165 * 16 * math.sin(v) ** 3, 0.50 - 0.0165 * (13 * math.cos(v) - 5 * math.cos(2 * v) - 2 * math.cos(3 * v) - math.cos(4 * v))) for v in np.linspace(0, 2 * math.pi, 40)[:-1]]; G_(h, red, 0.016); d.line(P_([(0.40, 0.38), (0.36, 0.43), (0.37, 0.50)]), fill=bone, width=int(S * 0.018), joint="curve"); G_([(0.10, 0.70), (0.80, 0.28), (0.82, 0.31), (0.12, 0.74)], yel, 0.009); G_([(0.78, 0.24), (0.92, 0.20), (0.86, 0.34)], yel, 0.009)
        a = np.asarray(im.resize((W, W), Image.LANCZOS), np.float64) / 255.0; m = tg.n01(W, 4, 5, seed + k); f = tg.n01(W, 60, 2, seed + k + 9); X, Y = nz.grid(W); dots = _halftone(W, 58, 0.36 * tg.smooth(0.2, 1.0, Y) * (0.6 + 0.8 * m)); a = np.where(dots[..., None], a * 0.62, a) * (0.84 + 0.26 * m + 0.10 * f)[..., None]
        chip = tg.smooth(0.69, 0.75, tg.n01(W, 10, 5, seed + 50 + k, warp=0.5)); a = tg.mix(a, np.ones_like(a) * [0.36, 0.30, 0.26] * (0.8 + 0.4 * f)[..., None], chip * 0.85); scr = tg.smooth(0.74, 0.88, nz.fbm2(X * 80, Y * 5, 3, seed=seed + 60 + k, period=5) * 0.5 + 0.5); a = tg.mix(a, a * 0.55, scr * 0.5); out_[(k // 2) * W:(k // 2 + 1) * W, (k % 2) * W:(k % 2 + 1) * W] = a
    return tg.out(out_, None, 0.85)


DECAL = dict(p_diver=0, p_fish=1, p_moon=2, p_rat=3, p_wave=4, p_prop=5, p_hand=6, p_bell=7, fish=8, wave=9, skull=10, crown=11, arrows=12, blob=13, stain=14, scorch=15)


def _bones(d, S, x, y, L, c, w, bg=None):
    """A fish made of bones, nose to the left."""
    P_ = lambda q: [(S * (x + L * a), S * (y + L * b)) for a, b in q]                                                                                     # noqa: E731
    d.line(P_([(-0.2, 0), (0.40, 0)]), fill=c, width=w); d.polygon(P_([(-0.52, 0.02), (-0.36, -0.16), (-0.18, -0.13), (-0.18, 0.14), (-0.34, 0.15)]), fill=c); d.polygon(P_([(0.36, 0), (0.54, -0.18), (0.48, 0), (0.54, 0.18)]), fill=c)
    for q in range(6):
        u = -0.10 + 0.085 * q; h = 0.17 - 0.018 * q; d.line(P_([(u - 0.02, -h), (u + 0.03, 0), (u - 0.02, h)]), fill=c, width=w, joint="curve")
    if bg is not None:
        d.ellipse([S * (x - 0.39 * L), S * (y - 0.075 * L), S * (x - 0.31 * L), S * (y + 0.005 * L)], fill=bg)


def _t_decal(size=1024, seed=40, rev=TEXREV, **_):
    """4 x 4 atlas: eight gig posters without a word, sprayed marks (fish bones, waves, skull, crown), worn chevrons, a tag of plain shapes, damp and burn marks."""
    from PIL import Image, ImageDraw, ImageFilter
    cell = size // 4; S = cell * 3; alb = np.zeros((size, size, 3)); alpha = np.zeros((size, size)); r = np.random.default_rng(seed); ink, bone, yel, org, red, sea_, mag = "#121114", "#e9e0c8", "#ffc22e", "#ff7a1e", "#e8281f", "#17a398", "#ff2e97"
    for k in range(16):
        ro, co = divmod(k, 4); sl = (slice(ro * cell, (ro + 1) * cell), slice(co * cell, (co + 1) * cell)); yy, xx = np.mgrid[0:cell, 0:cell] / float(cell); n1 = tg.n01(cell, 6, 4, seed + 7 * k); n2 = tg.n01(cell, 40, 2, seed + 7 * k + 1); P_ = lambda q: [(S * a, S * b) for a, b in q]   # noqa: E731
        if k < 8:
            im = Image.new("RGB", (S, S), [sea_, ink, "#17262a", org, bone, red, yel, mag][k]); d = ImageDraw.Draw(im); E = lambda x, y, q, c, ry=None: d.ellipse([S * (x - q), S * (y - (ry or q)), S * (x + q), S * (y + (ry or q))], fill=c)   # noqa: E731
            burst = lambda c, n, x=0.5, y=0.5: [d.polygon(P_([(x, y), (x + 1.5 * math.cos(2 * math.pi * q / n), y + 1.5 * math.sin(2 * math.pi * q / n)), (x + 1.5 * math.cos(2 * math.pi * (q + 0.5) / n), y + 1.5 * math.sin(2 * math.pi * (q + 0.5) / n))]), fill=c) for q in range(n)]   # noqa: E731
            if k == 0:                                                      # a diver with a skull in the helmet
                burst(ink, 12, 0.5, 0.42); d.polygon(P_([(0.12, 1.0), (0.24, 0.72), (0.76, 0.72), (0.88, 1.0)]), fill=yel); E(0.5, 0.42, 0.34, yel); E(0.5, 0.42, 0.25, ink); _skull(d, S, 0.5, 0.40, 0.165, bone, ink, None, 0.014)
                for q in range(8):
                    E(0.5 + 0.295 * math.cos(q * 0.785), 0.42 + 0.295 * math.sin(q * 0.785), 0.022, ink)
            elif k == 1:
                E(0.5, 0.5, 0.44, red); _bones(d, S, 0.5, 0.40, 0.80, bone, int(S * 0.026), ink); _bones(d, S, 0.52, 0.68, 0.56, bone, int(S * 0.020), ink)
            elif k == 2:                                                    # the moon with teeth bites a crane
                E(0.40, 0.40, 0.36, "#dfe9b4"); E(0.30, 0.28, 0.06, "#a9b98a"); E(0.50, 0.24, 0.035, "#a9b98a"); d.polygon(P_([(0.24, 0.56), (0.76, 0.40), (0.78, 0.52), (0.30, 0.70)]), fill="#17262a")
                for q in range(6):
                    x0 = 0.27 + 0.075 * q; y0 = 0.565 - 0.022 * q; d.polygon(P_([(x0, y0 - 0.015), (x0 + 0.075, y0 - 0.04), (x0 + 0.045, y0 + 0.05)]), fill="#dfe9b4")
                d.line(P_([(0.84, 1.0), (0.84, 0.30), (0.30, 0.86)]), fill=org, width=int(S * 0.035)); d.line(P_([(0.60, 0.55), (0.84, 0.62)]), fill=org, width=int(S * 0.02))
            elif k == 3:                                                    # a rat on a rope
                burst(yel, 10, 0.2, 0.1); d.line(P_([(0, 0.78), (1, 0.66)]), fill=ink, width=int(S * 0.035)); d.polygon(P_([(0.16, 0.72), (0.20, 0.50), (0.38, 0.36), (0.58, 0.38), (0.72, 0.46), (0.92, 0.60), (0.80, 0.66), (0.60, 0.70)]), fill=ink); E(0.66, 0.40, 0.065, ink); E(0.78, 0.54, 0.018, bone); d.line(P_([(0.18, 0.70), (0.06, 0.60), (0.10, 0.40), (0.02, 0.28)]), fill=ink, width=int(S * 0.025), joint="curve")
            elif k == 4:                                                    # the wave with fingers
                E(0.68, 0.28, 0.18, red); d.polygon(P_([(0, 1), (0, 0.56), (0.16, 0.34), (0.36, 0.22), (0.58, 0.24), (0.70, 0.36), (0.60, 0.36), (0.66, 0.48), (0.55, 0.43), (0.56, 0.56), (0.46, 0.48), (0.44, 0.62), (0.56, 0.76), (0.80, 0.80), (1, 0.70), (1, 1)]), fill=sea_); d.line(P_([(0.03, 0.96), (0.10, 0.62), (0.26, 0.40)]), fill=ink, width=int(S * 0.03), joint="curve"); d.line(P_([(0.16, 0.98), (0.20, 0.70), (0.34, 0.50)]), fill=ink, width=int(S * 0.03), joint="curve")
            elif k == 5:                                                    # a propeller like a flower
                for q in range(5):
                    a0 = 2 * math.pi * q / 5 - 0.3; pts = [(0.5 + rr * math.cos(a0 + da), 0.48 + rr * math.sin(a0 + da)) for rr, da in ((0.06, -0.3), (0.26, -0.42), (0.42, -0.10), (0.44, 0.22), (0.30, 0.42), (0.08, 0.5))]; d.polygon(P_(pts), fill=yel if q % 2 else org); d.line(P_(pts + [pts[0]]), fill=ink, width=int(S * 0.02), joint="curve")
                E(0.5, 0.48, 0.09, ink); E(0.5, 0.48, 0.045, bone)
            elif k == 6:                                                    # a hand with a hook
                burst(ink, 14, 0.5, 0.9); d.polygon(P_([(0.34, 1.0), (0.32, 0.62), (0.22, 0.50), (0.27, 0.44), (0.38, 0.52), (0.36, 0.24), (0.43, 0.22), (0.47, 0.46), (0.50, 0.18), (0.57, 0.18), (0.57, 0.46), (0.62, 0.24), (0.69, 0.26), (0.66, 0.60), (0.64, 1.0)]), fill=red); d.arc([S * 0.42, S * 0.56, S * 0.62, S * 0.80], -90, 150, fill=bone, width=int(S * 0.035))
            else:                                                           # a bell that rings
                for q in range(4):
                    E(0.5, 0.48, 0.50 - 0.09 * q, ink if q % 2 == 0 else mag)
                d.polygon(P_([(0.42, 0.24), (0.58, 0.24), (0.66, 0.52), (0.74, 0.66), (0.26, 0.66), (0.34, 0.52)]), fill=yel); E(0.5, 0.22, 0.05, yel); E(0.5, 0.70, 0.055, bone)
            a = np.asarray(im.resize((cell, cell), Image.LANCZOS), np.float64) / 255.0; a *= (0.76 + 0.34 * n1 + 0.10 * n2)[..., None]; dots = _halftone(cell, 34, 0.30 * n1); a = np.where(dots[..., None], a * 0.72, a)
            crease = (np.abs(xx - 0.5) < 0.006) | (np.abs(yy - 0.5) < 0.006); a[crease] = a[crease] * 0.7 + 0.25; edge = np.minimum(np.minimum(xx, 1 - xx), np.minimum(yy, 1 - yy)); tear = edge - 0.010 - 0.12 * np.clip(n1 - 0.55, 0, 1) - 0.40 * np.clip(n1 - 0.58, 0, 1) * (yy > 0.6)
            a = tg.mix(a, np.ones_like(a) * [0.78, 0.76, 0.72], (1 - tg.smooth(0.0, 0.022, tear)) * 0.8); alb[sl] = a; alpha[sl] = tg.smooth(-0.004, 0.004, tear); continue
        im = Image.new("L", (S, S), 0); d = ImageDraw.Draw(im); w = int(S * 0.055); col, sprayed = yel, True
        if k == 8:
            col = bone; _bones(d, S, 0.5, 0.5, 0.86, 255, int(S * 0.038), 0)
        elif k == 9:
            col = sea_
            for q in range(3):
                t = np.linspace(0.06, 0.94, 40); d.line(P_([(v, 0.28 + 0.22 * q + 0.07 * math.sin(v * 15 + q)) for v in t]), fill=255, width=w, joint="curve")
        elif k == 10:
            col = org; _skull(d, S, 0.5, 0.42, 0.30, 255, 0, None, 0.024)
        elif k == 11:
            col = red; d.line(P_([(0.14, 0.76), (0.12, 0.30), (0.34, 0.52), (0.5, 0.18), (0.66, 0.52), (0.88, 0.30), (0.86, 0.76), (0.14, 0.76)]), fill=255, width=int(S * 0.065), joint="curve")
        elif k == 12:
            col = bone; sprayed = False
            for y in (0.10, 0.40, 0.70):
                d.polygon(P_([(0.5, y), (0.86, y + 0.20), (0.86, y + 0.31), (0.5, y + 0.11), (0.14, y + 0.31), (0.14, y + 0.20)]), fill=255)
        elif k == 13:                                                       # fat sprayed shapes, two colors, black line: a tag that says nothing
            col_ = Image.new("RGB", (S, S), mag); dc = ImageDraw.Draw(col_); sh = [[(0.04, 0.56), (0.16, 0.20), (0.34, 0.30), (0.28, 0.50), (0.38, 0.72), (0.12, 0.80)], [(0.34, 0.36), (0.48, 0.14), (0.64, 0.30), (0.56, 0.48), (0.66, 0.74), (0.44, 0.84), (0.40, 0.60)], [(0.62, 0.28), (0.84, 0.18), (0.80, 0.42), (0.97, 0.52), (0.88, 0.80), (0.68, 0.70)]]
            for q, p in enumerate(sh):
                d.polygon(P_(p), fill=255); d.line(P_(p + [p[0], p[1]]), fill=255, width=int(S * 0.09), joint="curve"); dc.line(P_(p + [p[0], p[1]]), fill=ink, width=int(S * 0.09), joint="curve"); dc.polygon(P_(p), fill=[org, sea_, org][q]); dc.line(P_([p[1], p[2]]), fill="#f4efe0", width=int(S * 0.02))
            a = np.asarray(im.filter(ImageFilter.GaussianBlur(S * 0.004)).resize((cell, cell), Image.LANCZOS), np.float64) / 255.0; alb[sl] = np.asarray(col_.resize((cell, cell), Image.LANCZOS), np.float64) / 255.0 * (0.80 + 0.3 * n1)[..., None]; alpha[sl] = a * (0.75 + 0.4 * n2); continue
        elif k == 14:
            rr = np.hypot(xx - 0.5, yy - 0.5) + 0.20 * (n1 - 0.5); alb[sl] = np.array([0.055, 0.052, 0.050]); alpha[sl] = np.clip((0.42 - rr) * 7 + 0.4 * (n2 - 0.5), 0, 1) * (np.minimum(np.minimum(xx, 1 - xx), np.minimum(yy, 1 - yy)) > 0.01); continue
        else:                                                               # where a torch slipped: long burns round a black heart
            for q in range(15):
                a0 = 2 * math.pi * q / 15 + r.uniform(-0.2, 0.2); L = r.uniform(0.20, 0.46); d.polygon(P_([(0.5 + 0.10 * math.cos(a0 - 0.25), 0.5 + 0.10 * math.sin(a0 - 0.25)), (0.5 + L * math.cos(a0), 0.5 + L * math.sin(a0)), (0.5 + 0.10 * math.cos(a0 + 0.25), 0.5 + 0.10 * math.sin(a0 + 0.25))]), fill=255)
            d.ellipse([S * 0.36, S * 0.36, S * 0.64, S * 0.64], fill=255); col, sprayed = "#100d0c", False
        a = np.asarray(im.filter(ImageFilter.GaussianBlur(S * (0.006 if sprayed else 0.003))).resize((cell, cell), Image.LANCZOS), np.float64) / 255.0
        if sprayed:                                                         # drips
            for _i in range(9):
                cx = int(r.integers(int(cell * 0.12), int(cell * 0.88))); hit = np.flatnonzero(a[:, cx] > 0.6)
                if len(hit):
                    y0 = hit[-1]; y1 = min(cell - 6, y0 + int(cell * r.uniform(0.05, 0.20))); a[y0:y1, cx:cx + 3] = 1.0
        a = np.clip(a * ((0.80 + 0.45 * n1) if sprayed else (0.45 + 0.95 * n1 * n2 * 2.2) if k == 12 else 1.0), 0, 1); a *= np.clip(np.minimum(np.minimum(xx, 1 - xx), np.minimum(yy, 1 - yy)) / 0.02, 0, 1); alb[sl] = tg.rgb(col) * (0.82 + 0.3 * n1)[..., None]; alpha[sl] = a
    return tg.out(alb, alpha * 0.2, 0.75, 0.0, 1.0, alpha=alpha)


CUSTOM = {"hl_hull": _t_hull, "hl_inner": _t_inner, "hl_deck": _t_deckp, "hl_dirt": _t_dirt, "hl_scrap": _t_scrap, "hl_slab": _t_slab, "hl_moon": _t_moon, "hl_sea": _t_sea, "hl_conc": _t_conc, "hl_iron": _t_iron, "hl_ply": _t_ply, "hl_cloth": _t_cloth, "hl_grate": _t_grate, "hl_roof": _t_roof, "hl_mural": _t_mural, "hl_decal": _t_decal}
tg.GENERATORS.update(CUSTOM)


def custom_mat(name, gen, tile, size=512, params=None, **kw):
    src = inspect.getsource(CUSTOM[gen]) + (inspect.getsource(_skull) + inspect.getsource(_eye) + inspect.getsource(_bones) if gen in ("hl_mural", "hl_decal") else "") + (inspect.getsource(_soot) if gen == "hl_iron" else "") + (inspect.getsource(_cracks) if gen == "hl_slab" else "")
    p = {"code": hashlib.sha1(src.encode()).hexdigest()[:10]}
    p.update(params or {})
    return mf.Material(name, gen=gen, params=p, tile=tile, size=size, **kw)


MAT.update(
    hull=custom_mat("hull_plate_metal", "hl_hull", 18.0, size=1024, bump=0.7, normal=0.6),
    inner=custom_mat("hold_rust_metal", "hl_inner", 13.0, bump=0.8, normal=0.7),
    deck=custom_mat("deck_plate_metal", "hl_deck", 6.0, bump=0.6, normal=0.5),
    conc=custom_mat("dock_concrete", "hl_conc", 12.0, size=1024, normal=0.0),
    slab=custom_mat("floor_concrete", "hl_slab", 12.0, size=1024, normal=0.0),
    dirt=custom_mat("yard_dirt", "hl_dirt", 12.0, normal=0.0),
    scrap=custom_mat("pressed_scrap_metal", "hl_scrap", 4.4, normal=0.0),
    iron=custom_mat("painted_iron_metal", "hl_iron", 3.0, bump=0.6, normal=0.5),
    roof=custom_mat("sheet_roof_metal", "hl_roof", 5.0, normal=0.0, cull="off"),
    ply=custom_mat("boards_wood", "hl_ply", 3.2, normal=0.0),
    cloth=custom_mat("cloth_fabric", "hl_cloth", 2.4, size=256, normal=0.0, cull="off"),
    grate=custom_mat("steel_grate_metal", "hl_grate", 1.6, size=256, normal=0.0, cull="off", transparency="cutout", alpha_cutoff=0.5),
    mural=custom_mat("mural_paint_metal", "hl_mural", 1.0, size=1024, normal=0.0, cull="off"),
    decal=custom_mat("spray_paper_decal", "hl_decal", 1.0, size=1024, normal=0.0, transparency="cutout", alpha_cutoff=0.45),
    sea=custom_mat("night_sea_water", "hl_sea", 40.0, bump=0.8, normal=0.5),
    moon=custom_mat("moon_far", "hl_moon", 1.0, normal=0.0, unshaded=True),
    paint=mf.Material("gloss_paint_metal", tint="#ffffff", roughness=0.30, metallic=0.0),
    glass=mf.Material("dark_glass", tint="#0e1a18", roughness=0.10, metallic=0.0),
    glow=mf.Material("lamp_glow", unshaded=True, cull="off"),
    beam=mf.Material("light_beam_air", unshaded=True, cull="off", transparency="blend"),
    water=mf.Material("bilge_water", tint="#141b19", roughness=0.16, metallic=0.0),
)
s.pad_mat = MAT["iron"]
FLATMATS = ("conc", "slab", "dirt", "scrap", "roof", "ply", "cloth", "grate", "mural", "decal", "moon")        # no roughness, metal or occlusion maps: texture memory saved
HALFMAPS = ("hull", "conc")                       # normal and roughness maps of the 1024 px sets are kept at 512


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
    if mat in ("conc", "slab", "roof", "hull", "inner", "deck", "dirt"):
        weather(mesh)
    return s.add(mesh, MAT[mat] if isinstance(mat, str) else mat, collide=collide, shadows=False, **kw)


def solid(mesh, name="iron"):
    """Something to bump into that is not drawn; corners nobody uses are dropped."""
    u, inv = np.unique(mesh.I, return_inverse=True); mesh = mf.Mesh(mesh.P[u], inv.reshape(-1, 3), mesh.N[u], mesh.UV[u])
    return s.add(mesh, MAT[name], collide="mesh", visible=False, shadows=False)


def B(mat, mesh, tint=None, collide=None):
    if mesh is None or mesh.nt == 0:
        return
    if tint is not None:
        colored(mesh, tint)
    if collide == "box" and not (mesh.tags and mesh.tags.get("obbs")):       # round things get one upright box each, never the exact mesh for the whole material
        collide = "bbox"
    if mat in ("iron", "ply") and mesh.nt == 12 and mesh.nv == 24 and mesh.tags and len(mesh.tags.get("obbs") or ()) == 1:
        mesh = slim(mesh)
    BIN.setdefault((mat, collide), []).append(mesh)


def slim(m, widest=0.80):
    """Bars, slats and posts share their eight corners (24 vertices become 8); nobody can see the softened edge."""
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
    if r < 0.26:                                                             # small bulbs: three sides are enough
        a = np.array([0.5, 2.594, 4.689]); V_ = np.concatenate([np.stack([r * np.cos(a), 0 * a, r * np.sin(a)], 1), [[0, ry, 0], [0, -ry, 0]]]) * [1.12, 1, 1.12] + np.asarray(p, float); return mf.Mesh(V_, np.array([[1, 0, 3], [2, 1, 3], [0, 2, 3], [0, 1, 4], [1, 2, 4], [2, 0, 4]]), None, V_[:, :2])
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
    for k in range(3):
        a = r.uniform(0, 1) + 1.05 * k; B("glow", flame(2.3 * w, h * r.uniform(0.85, 1.15), seed + k).transform(at(x, y, z, math.degrees(a))))
    halo((x, y + 0.5 * h, z), 1.5 * h, "#ff7a2a", 0.30)


def flame(w, h, seed=0):
    """One sheet of fire: a torn outline, white-yellow at its heart, red at its tips."""
    r = np.random.default_rng(900 + seed); o = [(-0.40, 0.0), (-0.52, 0.26), (-0.38, 0.44), (-0.44, 0.74), (-0.20, 0.56), (0.04, 1.0), (0.16, 0.60), (0.36, 0.84), (0.38, 0.46), (0.54, 0.24), (0.40, 0.0)]; o = np.array(o) * np.array([1 if r.random() > 0.5 else -1, 1]) + r.uniform(-0.05, 0.05, (11, 2)) * [1, 0.8]; o[[0, -1], 1] = 0.0
    P_ = np.concatenate([[[0.0, 0.24]], o]) * [w, h]; P_ = np.stack([P_[:, 0], P_[:, 1], 0 * P_[:, 0]], 1); m = mf.Mesh(P_, np.array([[0, k, k + 1] for k in range(1, 11)] + [[0, 11, 1]]), None, np.zeros((12, 2))); t = np.clip(np.concatenate([[0.0], o[:, 1] * 0.8 + 0.25]), 0, 1)[:, None]
    m.C[:, :3] = np.float32(np.where(t < 0.45, np.array([1.0, 0.90, 0.52]) * (1 - t / 0.45) + np.array([1.0, 0.56, 0.14]) * t / 0.45, np.array([1.0, 0.56, 0.14]) * (1 - (t - 0.45) / 0.55) + np.array([0.84, 0.16, 0.04]) * (t - 0.45) / 0.55)); return mf.concat([m, m.copy().flip()])            # both sides: the game draws solid materials from the front only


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
    prof = [q for k in range(n) for q in ((0.33, 0.24 * k), (0.40, 0.24 * k + 0.12))] + [(0.33, 0.24 * n), (0.16, 0.24 * n - 0.06)]
    B("iron", mf.lathe(prof, 7).move(x, y, z), (0.15, 0.15, 0.16)); s.box_collider((x, y + 0.12 * n, z), (0.7, 0.24 * n, 0.7), name="rubber_tires")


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
    n = int(L // 1.1); z = np.linspace(-L / 2 + 0.25, L / 2 - 0.25, 4 * n + 1); d = np.array([0.02, 0.02, 0.10, 0.10])[np.arange(4 * n + 1) % 4]
    for q in (-1, 1):                                                        # folded sheet: one strip a side
        P_ = np.concatenate([np.stack([q * (1.22 + d), np.full(len(z), h), z], 1) for h in (0.2, 2.4)]); j = np.arange(len(z) - 1); m = mf.Mesh(P_, np.concatenate([np.stack([j, j + 1, j + 1 + len(z)], 1), np.stack([j, j + 1 + len(z), j + len(z)], 1)]), None, P_[:, [2, 1]])
        if (m.N[:, 0] * q).mean() < 0:
            m.flip()
        B("iron", m.transform(M), np.array(tint) * 0.86)


def amp(x, y, z, yaw, w=1.5, h=1.6, tint=(0.20, 0.19, 0.22), cones=2):
    M = at(x, y, z, yaw); bx("iron", M, w, h, 0.75, 0, 0, 0, tint, "box")
    for k in range(cones):
        r = min(w, h / cones) * 0.38; B("iron", mf.lathe([(0.0, -0.10), (r * 0.40, -0.05), (r * 1.10, 0.03)], 8).rotate(x=90).move(0, h * (k + 0.5) / cones, 0.385).transform(M), (0.62, 0.60, 0.62))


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
    M = translate(x, y, z) @ rot_y(yaw); B("iron", slim(mf.box(2.3, 0.50, 2.3).transform(M), 9.9), (0.24, 0.23, 0.27)); s.box_collider((x, y + 0.25, z), (2.3, 0.5, 2.3), yaw=yaw, name="metal_case"); B("conc", mf.box(2.5, 0.10, 2.5).move(0, 0.50, 0).transform(M), (1.55, 1.46, 1.26), "box")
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
    glow(mf.icosphere(r, 1).move(*p) if r > 0.5 else mf.icosphere(r, 0).move(*p), RED); halo(p, r * 5.5, RED, 0.30); lamp(p + [0, 0.2, 0], RED, power, reach); B("iron", mf.torus(r * 1.25, 0.05, 6, 3).move(*p), BLACK)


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



# =============================================================================================== the kit of this map
ORANGE, GOLD, TEAL, MOONC, FIRE, ACID, WELD, COLD = "#ff8a24", "#ffc64a", "#1fe0c0", "#d6ecc8", "#ff4a1c", "#8dff2e", "#d4e8ff", "#d8ffe0"
BOTTOM, SIDE, BONEP, INNER, DOCK, ALGAE = (0.74, 0.24, 0.17), (0.27, 0.32, 0.33), (0.96, 0.91, 0.76), (0.98, 0.94, 0.90), (0.80, 0.82, 0.80), np.array([0.42, 0.58, 0.40])


def paint_dock(P):
    """Dock walls: a green tide mark near the bottom, wet and dark under the quay's edge."""
    y = P[:, 1]; n = nz.fbm2(P[:, 0] / 9.0 + P[:, 2] / 11.0, y / 6.0, 3, seed=71); a = smoothstep(-7.0, -14.0, y + 2.6 * n)[:, None]; return (1 - a) + a * ALGAE


def shell(mat, mesh, tint=None, paint=None, refine=True):
    """A large drawn surface: the light bake may split it, it has no collision of its own."""
    if mesh.nt == 0:
        return None
    if tint is not None:
        colored(mesh, tint)
    if paint is not None:
        mesh.C[:, :3] *= np.float32(paint(mesh.P.astype(float)))
    it = add(mesh, mat, collide=None, hung=True)
    if refine:
        SHELL.add(id(it))
    return it


def block(x0, x1, y0, y1, z0, z1, name="concrete"):
    """Solid, not drawn."""
    s.box_collider(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), (x1 - x0, y1 - y0, z1 - z0), name=name)


def fill_wall(x, thick, z0, z1, y0, y1, holes, field, name="metal_bulkhead", step=1.0, least=5.0):
    """Solid boxes in the core of a two-sheet wall across the ship, so that nothing gets wedged between its sheets: the largest free rectangles first."""
    zs, ys = np.linspace(z0, z1, int((z1 - z0) / step) + 1), np.linspace(y0, y1, int((y1 - y0) / step) + 1); Z, Y = np.meshgrid(zs, ys, indexing="ij"); ok = field(Z, Y) > 0.25
    for (a, b, c, d) in holes:
        ok &= ~((Z > a - 0.15) & (Z < b + 0.15) & (Y > c - 0.15) & (Y < d + 0.15))
    M = ok[:-1, :-1] & ok[1:, :-1] & ok[:-1, 1:] & ok[1:, 1:]; n, k = M.shape; dz, dy = zs[1] - zs[0], ys[1] - ys[0]
    while True:
        best, H = (0, None), np.zeros(k, int)
        for i in range(n):
            H = np.where(M[i], H + 1, 0)
            for j in range(k):
                h = H[j]; q = j
                while q < k and H[q] > 0:
                    h = min(h, H[q])
                    if h * (q - j + 1) > best[0]:
                        best = (h * (q - j + 1), (i - h + 1, i + 1, j, q + 1))
                    q += 1
        if best[0] * dz * dy < least:
            return
        i0, i1, j0, j1 = best[1]; M[i0:i1, j0:j1] = False; block(x - thick / 2, x + thick / 2, ys[j0], ys[j1], zs[i0], zs[i1], name)


def carve(x0, x1, z0, z1, holes):
    """A rectangle without its rectangular holes, as few rectangles."""
    xs = sorted({x0, x1} | {float(np.clip(v, x0, x1)) for h in holes for v in h[:2]}); zs = sorted({z0, z1} | {float(np.clip(v, z0, z1)) for h in holes for v in h[2:4]}); rows = []
    for a, b in zip(xs[:-1], xs[1:]):
        run = []
        for c, d in zip(zs[:-1], zs[1:]):
            if any(h[0] < (a + b) / 2 < h[1] and h[2] < (c + d) / 2 < h[3] for h in holes):
                continue
            if run and abs(run[-1][1] - c) < 1e-9:
                run[-1][1] = d
            else:
                run.append([c, d])
        rows.append([a, b, [tuple(r) for r in run]])
    out = []
    for a, b, run in rows:
        for r in run:
            k = next((q for q in out if abs(q[1] - a) < 1e-9 and q[2:] == list(r)), None)
            if k:
                k[1] = b
            else:
                out.append([a, b, *r])
    return [tuple(q) for q in out]


def wall(mat, axis, at_, sign, u0, u1, v0, v1, step=6.0, vstep=None, holes=(), field=None, thick=0.0, tint=None, paint=None, back=None, back_tint=None, rim="iron", rim_tint=None, collide=False, refine=True, uex=(), vex=()):
    """A flat surface square to `axis` that faces `sign`: u, v are the two other axes (x before z before y). `holes` are rectangles in u, v; `field` > 0 keeps."""
    if axis == "y":
        M = lambda u, v, w: np.stack([u, np.full_like(u, at_) + sign * w, v], 1)                                                                          # noqa: E731
    elif axis == "z":
        M = lambda u, v, w: np.stack([u, v, np.full_like(u, at_) + sign * w], 1)                                                                          # noqa: E731
    else:
        M = lambda u, v, w: np.stack([np.full_like(u, at_) + sign * w, v, u], 1)                                                                          # noqa: E731
    f, b, r = sheet(cuts(u0, u1, step, [h[0] for h in holes] + [h[1] for h in holes] + list(uex)), cuts(v0, v1, vstep or step, [h[2] for h in holes] + [h[3] for h in holes] + list(vex)), M, field, rect_mask(*holes) if holes else None, thick, rim_outer=False)
    if f.nt == 0:
        return f, b, r
    if collide:
        solid(f.tags["solid"].copy())
        if thick:
            solid(b.tags["solid"].copy()); solid(r.copy()) if r.nt else None
    shell(mat, f, tint, paint, refine)
    if thick:
        shell(back or mat, b, back_tint if back_tint is not None else tint, paint, refine)
        if rim and r.nt:
            B(rim, r, rim_tint if rim_tint is not None else RUSTY)
    return f, b, r


def hot_rim(r, share=0.3, color=(1.0, 0.40, 0.08), seed=0, tint=(0.36, 0.22, 0.17)):
    """The cut edge of a torn plate: its front lip still glows, the rest is burnt steel."""
    if r.nt == 0:
        return
    Q = r.P.astype(float).reshape(-1, 4, 3); a, b, c, d = Q[:, 0], Q[:, 1], Q[:, 2], Q[:, 3]; b2, a2 = b + (c - b) * share, a + (d - a) * share; n = len(Q)
    k = np.clip(0.62 + 0.9 * nz.fbm3(*(np.concatenate([a, b, b2, a2]) / 3.0).T, 3, seed=seed), 0.16, 1.15)
    P_ = np.concatenate([a, b, b2, a2]); j = np.arange(n); m = mf.Mesh(P_, np.concatenate([np.stack([j, j + n, j + 2 * n], 1), np.stack([j, j + 2 * n, j + 3 * n], 1)]), None, np.zeros((4 * n, 2))); col = np.array(color)[None] * k[:, None]; col[:, 1] += 0.25 * np.clip(k - 0.8, 0, 1); m.C[:, :3] = np.float32(np.clip(col, 0, 1)); B("glow", m)
    P2 = np.stack([a2, b2, c, d], 1).reshape(-1, 3); B("iron", mf.Mesh(P2, r.I.copy(), r.N.copy(), r.UV.copy()), tint)


def slope_frame(p0, p1):
    """Rotation whose z runs from p0 to p1 and whose y is as upright as it can be."""
    z = unit(np.asarray(p1, float) - np.asarray(p0, float)); x = unit(np.cross([0, 1.0, 0], z)); return np.stack([x, np.cross(z, x), z], 1)


def plank(p0, p1, w, mat="deck", tint=RAW, t=0.35, rails="lr", side=YELLOW, lamps=None):
    """A gangway from p0 to p1 (top edge points), solid, with thin rails."""
    p0, p1 = np.asarray(p0, float), np.asarray(p1, float); R = slope_frame(p0, p1); L = float(np.linalg.norm(p1 - p0)); M = np.eye(4); M[:3, :3] = R; M[:3, 3] = (p0 + p1) / 2; n = max(1, int(L / 6))
    for k in range(n):
        B(mat, mf.box(w, t, L / n).move(0, -t, -L / 2 + L / n * (k + 0.5)).transform(M), tint)
    s.box_collider(on(M, (0, -t / 2, 0)), (w, t, L), rotation=R, name="metal_gangway")
    for q in (-1, 1):
        B("iron", mf.box(0.16, 0.5, L).move(q * (w / 2 + 0.06), -t - 0.06, 0).transform(M), side)
        if ("l" if q < 0 else "r") in rails:
            for h in (0.55, 1.05):
                bar(M, (q * w / 2, h, -L / 2), (q * w / 2, h, L / 2), 0.045, STEEL)
            for k in range(int(L / 5) + 1):
                z = -L / 2 + k * L / int(L / 5); bar(M, (q * w / 2, 0, z), (q * w / 2, 1.08, z), 0.05, STEEL)
    if lamps:
        for k in range(int(L / 7)):
            glow(octa(on(M, (w / 2, 1.2, -L / 2 + 3.5 + 7 * k)), 0.15), lamps)
    return M


def steps_mesh(w, h, d, n, side=False):
    """Treads and risers from (y 0, z -d/2) up to (y h, z d/2), four triangles a step, one sloped sheet below; `side` closes the flanks."""
    ms = []; dy, dz = h / n, d / n; q = lambda a, b, c, e: mf.quad(a, b, c, e)                                                                           # noqa: E731
    for k in range(n):
        z, y = -d / 2 + k * dz, k * dy; ms += [q((-w / 2, y, z), (-w / 2, y + dy, z), (w / 2, y + dy, z), (w / 2, y, z)), q((-w / 2, y + dy, z), (-w / 2, y + dy, z + dz), (w / 2, y + dy, z + dz), (w / 2, y + dy, z))]
    ms.append(q((-w / 2, -0.25, -d / 2), (w / 2, -0.25, -d / 2), (w / 2, h - 0.25, d / 2), (-w / 2, h - 0.25, d / 2)))
    for k, m in enumerate(ms):
        want = np.array([0, 0, -1.0] if k % 2 == 0 else [0, 1.0, 0]) if k < 2 * n else np.array([0, -1.0, 0])
        if (m.N @ want).mean() < 0:
            m.flip()
    if side:
        for sg in (-1, 1):
            m = q((sg * w / 2, 0, -d / 2), (sg * w / 2, 0, d / 2), (sg * w / 2, h, d / 2), (sg * w / 2, dy, -d / 2))
            if (m.N[:, 0] * sg).mean() < 0:
                m.flip()
            ms.append(m)
    return mf.concat(ms)


def stair(p0, p1, w, mat="iron", tint=DIM, riser=0.5, solid_under=False, edge=YELLOW):
    """Open steps from p0 up to p1; feet walk on a slope."""
    p0, p1 = np.asarray(p0, float), np.asarray(p1, float); h = p1[1] - p0[1]; d = math.hypot(p1[0] - p0[0], p1[2] - p0[2]); yaw = math.degrees(math.atan2(p1[0] - p0[0], p1[2] - p0[2])); n = max(2, int(round(h / riser))); M = at((p0[0] + p1[0]) / 2, p0[1], (p0[2] + p1[2]) / 2, yaw)
    B(mat, steps_mesh(w, h, d, n, solid_under).transform(M), tint); R = slope_frame(p0, p1); L = float(np.linalg.norm(p1 - p0)); c = (p0 + p1) / 2 - R[:, 1] * 0.2 + [0, 0.05, 0]
    if solid_under:
        solid(mf.wedge(w, h, d).transform(M))
    else:
        s.box_collider(c, (w, 0.4, L), rotation=R, name="metal_stairs")
    for q in (-1, 1):
        B("iron", mf.box(0.14, 0.55, L).move(q * (w / 2 + 0.05), -0.42, 0).transform(np.block([[R, ((p0 + p1) / 2)[:, None]], [np.zeros((1, 3)), np.ones((1, 1))]])), edge)


def arch_curve(hw, y0, ys, ya, n=7):
    """A pointed arch as (z, y) points from the north foot over the top to the south foot."""
    r = ya - ys; c = (r * r - hw * hw) / (2 * hw); R = hw + c; a = np.linspace(0, math.atan2(r, c), n); h = [(R * math.cos(t) - c, ys + R * math.sin(t)) for t in a]; h = ([(hw, y0)] if y0 < ys else []) + h; h[-1] = (0.0, ya); return np.array(h + [(-z, y) for z, y in h[:-1][::-1]])


def in_arch(z, y, hw, ys, ya):
    """Metres outside a pointed arch (below 0 inside)."""
    r = ya - ys; c = (r * r - hw * hw) / (2 * hw); R = hw + c; z = np.abs(z); return np.where(y <= ys, z - hw, np.hypot(z + c, y - ys) - R)


def arch_beam(mat, pts, x0, x1, depth, tint, faces="ifb", collide=None):
    """A moulding along an arch in the plane x: inner face, front (x0) and back (x1), corners shared along its length. depth goes outward."""
    p = np.asarray(pts, float); t = np.gradient(p, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True); n2 = np.stack([t[:, 1], -t[:, 0]], 1); c = p.mean(0); n2 *= np.sign(((p - c) * n2).sum(1))[:, None]; q = p + n2 * depth; k = len(p); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]); ms = []
    P3 = lambda a, x: np.stack([np.full(k, x), a[:, 1], a[:, 0]], 1); N3 = lambda a: np.stack([np.zeros(k), a[:, 1], a[:, 0]], 1); X = np.tile([[1.0, 0, 0]], (k, 1))   # noqa: E731
    sides = {"i": (P3(p, x0), P3(p, x1), -N3(n2)), "f": (P3(p, x0), P3(q, x0), -np.sign(x1 - x0) * X), "b": (P3(p, x1), P3(q, x1), np.sign(x1 - x0) * X), "o": (P3(q, x0), P3(q, x1), N3(n2))}
    for f in faces:
        A, B_, N_ = sides[f]; w = float(np.linalg.norm(A[0] - B_[0])); j = np.arange(k - 1); m = mf.Mesh(np.concatenate([A, B_]), np.concatenate([np.stack([j, j + 1, k + j + 1], 1), np.stack([j, k + j + 1, k + j], 1)]), np.concatenate([N_, N_]), np.concatenate([np.stack([L, 0 * L], 1), np.stack([L, 0 * L + w], 1)])); g = (m.face_normals() * m.N[m.I].sum(1)).sum(1) < 0; m.I[g] = m.I[g][:, ::-1]; ms.append(m)
    B(mat, mf.concat(ms), tint, collide)


def lamp_post(x, z, color, y0=0.0, h=8.5, power=520, reach=36, yaw=0.0, arms=1):
    """A tall post with a hooded lamp and a pool of its light on the ground."""
    M = at(x, y0, z, yaw); B("iron", turn([(0.34, 0.0), (0.22, 0.5), (0.14, h)], 6).transform(M), BLACK); s.box_collider((x, y0 + h / 2, z), (0.4, h, 0.4), name="metal_post")
    for q in (1, -1)[:arms]:
        p = on(M, (0, h, q * 1.9)); B("iron", mf.beam(on(M, (0, h - 0.4, 0)), tuple(p), 0.16, 0.16), BLACK); B("iron", mf.box(0.9, 0.22, 1.3).transform(at(*p, yaw)), BLACK); glow(mf.box(0.7, 0.10, 1.05).transform(at(p[0], p[1] - 0.12, p[2], yaw)), np.minimum(rgb(color) * 0.6 + 0.42, 1)); halo(p - [0, 0.2, 0], 2.6, color, 0.30); lamp(p - [0, 0.5, 0], color, power, reach, p - [0, 9, 0], 74)


def sparks(p, seed=0, r=1.7, n=16, power=60):
    """A welding arc: white heart, a shower of slivers that fall, blue light on everything near."""
    q = np.random.default_rng(500 + seed); p = np.asarray(p, float); glow(octa(p, 0.17), "#f4fbff"); halo(p, 1.25, WELD, 0.42); V_, C_ = [], []
    for k in range(n):
        a, e = q.uniform(0, 6.28), q.uniform(-1.1, 0.9); d = np.array([math.cos(a) * math.cos(e), math.sin(e), math.sin(a) * math.cos(e)]); l = q.uniform(0.35, 1.0) * r; m0, m1 = p + d * l * 0.45 - [0, 0.10 * l, 0], p + d * l - [0, 0.42 * l, 0]; w = np.cross(d, [0.3, 0.9, 0.2]) * 0.035; V_ += [m0 - w, m0 + w, m1]; c = rgb(["#fff3c0", "#ffc04a", "#ff8a24"][k % 3]); C_ += [c, c, c * 0.8]
    m = mf.Mesh(np.array(V_), np.arange(3 * n).reshape(-1, 3), None, np.zeros((3 * n, 2))); m.C[:, :3] = np.float32(np.array(C_)); B("glow", m); lamp(p, WELD, power, 20)


def work_light(p, aim, color=ORANGE, power=200, reach=30, half=48, beam_to=0.0, w=1.1):
    """A flood lamp in a yellow frame: glowing face, light in the bake, a dust beam if asked for."""
    p = np.asarray(p, float); d = unit(np.asarray(aim, float) - p); M = frame(p, d); B("iron", mf.box(w * 1.16, w * 0.8, 0.34).move(0, -w * 0.4, -0.24).transform(M), (0.80, 0.58, 0.14)); glow(mf.quad((-w / 2, -w * 0.32, 0), (w / 2, -w * 0.32, 0), (w / 2, w * 0.32, 0), (-w / 2, w * 0.32, 0)).transform(M), np.minimum(rgb(color) * 0.75 + 0.35, 1.0)); lamp(p + d * 0.5, color, power, reach, p + d * 9, half)
    if beam_to:
        light_beam(p + d * 0.1, p + d * beam_to, w * 0.45, w * 0.45 + beam_to * 0.16, color, 0.15, 0.0, 2)


def flood_tower(x, z, aim, color, h=15.0, y0=0.0, power=2600, reach=78):
    """A mast on the quay with a row of floods for the ship's side."""
    lattice(upright((x, 0, z), np.linspace(y0, y0 + h, 5), np.linspace(1.1, 0.7, 5)), 3, 0.13, 0.07, STEEL, 20.0, ring=False); s.box_collider((x, y0 + h / 2, z), (1.0, h, 1.0), name="metal_mast"); c = np.array([x, y0 + h + 0.5, z]); d = unit(np.asarray(aim, float) - c); M = frame(c, d); B("iron", mf.box(4.4, 1.7, 0.4).move(0, -0.85, -0.3).transform(M), BLACK)
    for a in (-1.35, 0.0, 1.35):
        for b in (-0.38, 0.38):
            glow(mf.quad((a - 0.52, b - 0.28, 0), (a + 0.52, b - 0.28, 0), (a + 0.52, b + 0.28, 0), (a - 0.52, b + 0.28, 0)).transform(M), np.minimum(rgb(color) * 0.7 + 0.4, 1.0))
    halo(c + d * 0.4, 3.0, color, 0.24); lamp(c + d * 1.0, color, power, reach, c + d * 10, 40); light_beam(c + d * 0.3, c + d * 26, 1.6, 6.5, color, 0.10, 0.0, 2)


def big_chain(p0, p1, r=0.55, n=None, tint=RUSTY):
    p0, p1 = np.asarray(p0, float), np.asarray(p1, float); L = np.linalg.norm(p1 - p0); n = n or max(3, int(L / (r * 2.5))); d = unit(p1 - p0); M = np.eye(4); M[:3, :3] = look_rotation(d, (0.2, 0.3, 0.9) if abs(d[1]) > 0.8 else (0, 1, 0))
    for k in range(n):
        m = mf.torus(r * 0.80, r * 0.24, 6, 3).scale(0.72, 1, 1.35 * L / (n * r * 2.5) + 0.25).rotate(z=90 * (k % 2)); M[:3, 3] = p0 + d * L * (k + 0.5) / n; B("iron", m.transform(M), tint)


def propeller(M, R, blades=5, tint=(1.0, 0.70, 0.32), skew=0.5, collide=True):
    """A ship's propeller in the frame M, its shaft along +z: a turned boss and broad blades with pitch."""
    B("paint", turn([(0.0, -0.17 * R), (0.10 * R, -0.16 * R), (0.17 * R, -0.05 * R), (0.18 * R, 0.10 * R), (0.12 * R, 0.24 * R), (0.0, 0.29 * R)], 12).rotate(x=90).transform(M), np.array(tint) * 0.9, "mesh" if collide else None); rr = np.array([0.15, 0.34, 0.56, 0.78, 0.93, 1.0]); ch = np.array([0.20, 0.33, 0.43, 0.42, 0.27, 0.05]); u = np.linspace(-1, 1, 5)
    for k in range(blades):
        a0 = 2 * math.pi * k / blades; P_ = []
        for r, c in zip(rr, ch):
            pit = math.atan2(0.62, 2 * math.pi * r) * 1.6 + 0.16; ph = a0 + skew * (r - 0.4) ** 2 * 1.4
            for v in u:
                w = v * c * R * 0.62; ang = ph + w * math.cos(pit) / (r * R); P_.append((r * R * math.sin(ang), r * R * math.cos(ang), w * math.sin(pit)))
        P_ = np.array(P_); I_ = np.array([t for i in range(5) for j in range(4) for b in [i * 5 + j] for t in ((b, b + 1, b + 6), (b, b + 6, b + 5))]).reshape(-1, 3); m = mf.Mesh(P_, I_, None, P_[:, :2]); m.recompute_normals(True); th = np.repeat(0.030 * R * (1.05 - rr), 5) * np.tile([0.15, 0.8, 1.0, 0.8, 0.15], 6)
        a = mf.Mesh(P_ + m.N * th[:, None], I_, m.N, P_[:, :2]); b = mf.Mesh(P_ - m.N * th[:, None], I_[:, ::-1].copy(), -m.N, P_[:, :2]); sh = np.float32(0.82 + 0.30 * nz.rand01(np.arange(len(P_)), seed=k))[:, None]
        for q in (a, b):
            q.C[:, :3] = np.float32(tint) * sh; B("paint", q.transform(M), None, "mesh" if collide else None)


def flat_poly(mat, pts, normal, off, tint, depth=0.3, M=None):
    """A plate cut to the outline `pts` (x, y), standing `depth` off the z = 0 plane of the frame M."""
    m = mf.extrude_xy([tuple(p) for p in pts], depth, z0=off); B(mat, m.transform(M) if M is not None else m, tint)


def hazard(M, w, h, n, z, tint=YELLOW):
    """Slanted bars across a sill or a beam."""
    for k in range(n):
        x = -w / 2 + w * (k + 0.25) / n; e = 0.5 * w / n; B("paint", mf.quad((x, 0, z), (x + e, 0, z), (x + e + h * 0.5, h, z), (x + h * 0.5, h, z)).transform(M), tint)


# =============================================================================================== the dock, the quay, the sea
NARCH = [-108.0 + 24.0 * k for k in range(7)]     # openings of the gallery in the north wall
LV = [(-96.0, -1), (12.0, 1)]                     # level gangways from the torn hull to the ledge: x, side
SLOPED = [(-30.0, -1), (54.0, 1)]                 # gangways from the deck down to the quay
WET = [(-206, 26, 17, 11), (-176, -30, 14, 9), (-60, 38, 26, 7), (40, -40, 30, 7), (96, 37, 16, 8), (196, -18, 20, 14), (205, 30, 13, 9), (-130, 5, 14, 6)]


def paint_floor(P):
    """Dock floor: darker where water stood, green along the walls, a pale worn lane under the ship."""
    x, z = P[:, 0], P[:, 2]; n = nz.fbm2(x / 14.0, z / 14.0, 4, seed=73); wet = np.zeros(len(P))
    for (a, b, rx, rz) in WET:
        wet = np.maximum(wet, smoothstep(1.25, 0.8, np.hypot((x - a) / rx, (z - b) / rz) + 0.6 * n))
    al = (smoothstep(36, 52, np.abs(z) + 9 * n) * 0.8)[:, None]; c = (1 - al) + al * np.array([0.55, 0.72, 0.50]); return c * (1 - 0.52 * wet)[:, None] * (1.0 + 0.25 * n)[:, None]


def paint_quay(P):
    n = nz.fbm2(P[:, 0] / 17.0, P[:, 2] / 17.0, 4, seed=79); return np.clip(1.0 + 0.55 * n, 0.5, 1.4)[:, None] * np.array([[1.0, 0.98, 0.94]])


def quay(x0, x1, z0, z1, mat="slab", holes=(), step=13.0, tint=DOCK):
    wall(mat, "y", QY, 1, x0, x1, z0, z1, step, holes=holes, tint=tint, paint=paint_quay)


def build_dock():
    r = np.random.default_rng(11)
    # ---- floor, gutters, lower walls, ledges
    for (z0, z1) in ((-50.0, 50.0), (-56.0, -53.0), (53.0, 56.0)):
        wall("slab", "y", DF, 1, DX0, DX1, z0, z1, 11.0, 12.5, tint=DOCK, paint=paint_floor); block(-250, 250, -30, DF, z0, z1)
    for q in (-1, 1):
        a, b = sorted((q * 50.0, q * 53.0)); wall("water", "y", DF - 0.3, 1, DX0, DX1, a, b, 60.0, refine=False); block(-250, 250, -30, DF - 0.3, a, b, "water")
        for zz, sg in ((a, 1), (b, -1)):
            wall("conc", "z", zz, sg, DX0, DX1, DF - 0.5, DF, 40.0, tint=ALGAE, refine=False)
        for x in np.arange(-226, 236, 24.0):
            B("iron", mf.box(3.0, 0.14, 3.4).move(x, DF - 0.08, q * 51.5), RUSTY); s.box_collider((x, DF - 0.05, q * 51.5), (3.0, 0.16, 3.4), name="metal_plate")
        mouth = [(110.0, 122.0, DF, -9.0)] if q < 0 else []; wall("conc", "z", q * DW, -q, DX0, DX1, DF, LEDGE, 10.0, 6.0, holes=mouth, tint=DOCK, paint=paint_dock)
        wall("slab", "y", LEDGE, 1, DX0, DX1, *sorted((q * DW, q * DU)), 8.0, tint=DOCK, paint=paint_quay)
        if q > 0:
            block(DX0, DX1, -30, LEDGE, DW, GAL_ROOM[2])
        else:
            for (x0, x1) in ((DX0, 110.0), (122.0, DX1)):
                block(x0, x1, -30, LEDGE, -DU, -DW)
            block(110, 122, -9, LEDGE, -DU, -DW)
        for x in np.arange(-226, 230, 24.0):                                 # buttresses with a cap, the beat of the canyon at 40 m/s
            if q < 0 and 100 < x < 130:
                continue
            B("conc", mf.box(2.6, 11.4, 1.3).move(x, DF, q * (DW - 0.62)), np.array(DOCK) * 0.92); B("conc", mf.box(3.2, 0.7, 1.7).move(x, DF + 11.3, q * (DW - 0.8)), CREAM); s.box_collider((x, DF + 6, q * (DW - 0.7)), (2.8, 12.0, 1.5), name="concrete_pillar")
            col = SODIUM if q > 0 else COLD; glow(mf.box(1.1, 0.34, 0.24).move(x, DF + 8.6, q * (DW - 1.42)), np.minimum(rgb(col) * 0.6 + 0.4, 1)); lamp((x, DF + 8.6, q * (DW - 2.4)), col, 95, 24); B("iron", mf.box(1.5, 0.2, 0.7).move(x, DF + 9.0, q * (DW - 1.5)), BLACK)
        for y, rr, tint in ((-8.2, 0.42, VERDI if q > 0 else REDLEAD), (-9.3, 0.26, STEEL)):
            for (x0, x1) in (((-236, 108), (124, 234)) if q < 0 else ((-236, 234),)):
                B("iron", mf.tube([(x, y, q * (DW - 1.9)) for x in np.linspace(x0, x1, 8)], rr, 5, caps=True), tint)
        for x in np.arange(-214, 230, 48.0):                                 # iron rungs up to the ledge
            for zz in (-0.35, 0.35):
                B("iron", mf.box(0.09, 12.8, 0.09).move(x + zz, DF, q * (DW - 0.16)), YELLOW)
            for y in np.arange(DF + 0.6, LEDGE + 0.6, 1.1):
                B("iron", rod((x - 0.35, y, q * (DW - 0.16)), (x + 0.35, y, q * (DW - 0.16)), 0.045), YELLOW)
    # ---- upper walls: the south one closed, the north one with the gallery behind pointed arches
    wall("conc", "z", -DU, 1, DX0, DX1, LEDGE, QY, 8.0, 3.0, tint=DOCK, paint=paint_dock)
    for (x0, x1) in ((DX0, GAL_ROOM[0]), (GAL_ROOM[1], DX1)):
        wall("conc", "z", DU, -1, x0, x1, LEDGE, QY, 8.0, 3.0, tint=DOCK, paint=paint_dock)
    f = lambda u, v: np.min([in_arch(u - c, v, 4.4, -4.2, -0.9) for c in NARCH], axis=0)                                                              # noqa: E731
    _, _, rim = wall("conc", "z", DU, -1, GAL_ROOM[0], GAL_ROOM[1], LEDGE, QY, 2.0, 1.25, field=f, thick=GAL_ROOM[2] - DU, tint=DOCK, paint=paint_dock, rim="conc", rim_tint=CREAM, collide=True, refine=False)
    build_gallery_room()
    # ---- both ends
    wall("conc", "x", DX1, -1, -DW, DW, DF, QY, 7.0, 4.5, tint=DOCK, paint=paint_dock); block(DX1, 250, -30, QY, -DU, DU); wall("slab", "y", QY, 1, DX1, 250, -DU, DU, 7.0, 13.0, tint=DOCK, paint=paint_quay)
    for q in (-1, 1):
        a, b = sorted((q * DW, q * DU)); wall("conc", "x", DX1, -1, a, b, LEDGE, QY, 3.0, tint=DOCK); wall("conc", "x", DX0, 1, a, b, LEDGE, QY, 3.0, tint=DOCK)
    build_gate()
    # ---- quay tops and the solid ground below them
    for (x0, x1, z0, z1) in carve(-250, 250, DU, LZ, [(-132, 60, DU, 70)]):
        block(x0, x1, -30, QY, z0, z1)
    block(-132, 60, -30, LEDGE, GAL_ROOM[2], 70); block(GAL_ROOM[0], GAL_ROOM[1], -0.8, QY, GAL_ROOM[2], 70)
    wells = [(-132.0, -120.0, 62.0, 68.0), (48.0, 60.0, 62.0, 68.0)]
    for (x0, x1, z0, z1) in wells:
        block(x0, x1, LEDGE, QY, DU, z0); block(x0, x1, LEDGE, QY, z1, 70)
        for zz, sg in ((z0, 1), (z1, -1)):
            wall("conc", "z", zz, sg, x0, x1, LEDGE, QY, 6.0, tint=DOCK, refine=False)
    stair((-120, LEDGE, 65), (-132, QY, 65), 5.8, "conc", CREAM, 0.4, True); stair((48, LEDGE, 65), (60, QY, 65), 5.8, "conc", CREAM, 0.4, True)
    quay(-250, 250, DU, 74, holes=wells); quay(-250, 250, 74, LZ, "dirt", step=14.0, tint=RAW)
    slip = (SLIP[0], SLIP[2], SLIP[3], SLIP[4]); shed = (SHED[0], SHED[1], SHED[2], SHED[3])
    quay(-250, 250, -82, -DU, holes=[slip]); quay(-250, 250, -LZ, -82, "dirt", holes=[shed], step=14.0, tint=RAW)
    for (x0, x1, z0, z1) in carve(-250, 250, -LZ, -DU, [slip, (110, 122, -66, -DU)]):
        block(x0, x1, -30, QY, z0, z1)
    block(110, 122, -9, QY, -66, -DU); block(110, 122, -30, DF, -78, -DU + 3)
    for q in (-1, 1):                                                        # bright copings: the edge of the drop reads from far away
        for (x0, x1) in ((-238, 236),):
            B("conc", mf.box(x1 - x0, 0.32, 0.9).move((x0 + x1) / 2, 0, q * (DU + 0.45)), (1.25, 1.16, 0.92)); s.box_collider(((x0 + x1) / 2, 0.16, q * (DU + 0.45)), (x1 - x0, 0.32, 0.9), name="concrete_curb")
        for z in (RAIL - 0.8, RAIL + 0.8):
            B("iron", mf.box(470, 0.16, 0.16).move(0, 0, q * z), STEEL)
    build_slip(); build_seawall(); build_sea()


def build_gallery_room():
    x0, x1, z0, z1 = GAL_ROOM; y0, y1 = LEDGE, -0.8
    wall("slab", "y", y0, 1, x0, x1, z0, z1, 8.0, 5.0, tint=DOCK, paint=paint_quay); wall("conc", "y", y1, -1, x0, x1, z0, z1, 8.0, 5.0, tint=DIM, refine=False); wall("conc", "z", z1, -1, x0, x1, y0, y1, 8.0, 5.2, tint=DOCK, paint=paint_dock)
    for x, sg in ((x0, 1), (x1, -1)):
        for (a, b) in ((z0, 62.0), (68.0, z1)):
            wall("conc", "x", x, sg, a, b, y0, y1, 4.0, tint=DOCK, refine=False)
    for k, x in enumerate(np.arange(-96, 48, 24.0)):                          # columns, lamps, pipes under the ceiling
        B("conc", turn([(0.95, 0.0), (0.95, 0.5), (0.62, 0.8), (0.62, 4.0), (1.15, 5.2)], 8).move(x, y0, 66.2), CREAM); s.box_collider((x, y0 + 2.6, 66.2), (1.3, 5.2, 1.3), name="concrete_column")
        neon([(x - 9.5, y1 - 0.35, 69.3), (x - 2.5, y1 - 0.35, 69.3)], CYAN, 0.10); lamp((x - 6, y1 - 0.9, 67.0), CYAN, 60, 19)
        if k % 2:
            crate_stack(x + 3.0, y0, 68.6, 10.0 * k, 2, k); mural(k % 4, (x - 6, y0 + 2.4, z1 - 0.05), (0, 0, -1), 4.4, 4.4, 2)
        else:
            amp(x + 3.5, y0, 68.7, 180, 2.2, 1.7); poster_wall((x - 6, y0 + 2.2, z1), (0, 0, -1), ["p_moon", "p_hand", "p_fish"], 2.0, k)
    for z, y, c in ((61.4, y1 - 0.5, REDLEAD), (62.3, y1 - 0.45, STEEL)):
        B("iron", mf.tube([(x, y, z) for x in np.linspace(x0, x1, 5)], 0.26, 5, caps=False), c)
    for (x, c) in ((-84, REDLEAD), (-36, VERDI), (12, YELLOW)):               # pumps: a drum, a flywheel, a bend into the wall
        M = at(x, y0, 68.4, 0); B("iron", mf.cylinder(1.0, 1.5, 9).transform(M), c); s.box_collider((x, y0 + 0.9, 68.4), (2.0, 1.8, 1.8), name="metal_pump"); B("iron", ring_xy(mf.torus(0.85, 0.12, 12, 4)).move(0, 1.5, -1.15).transform(M), STEEL); B("iron", mf.tube([(0, 1.4, 0), (0, 3.2, 0), (0, 3.6, 1.4)], 0.30, 6, caps=False).transform(M), c)


def build_gate():
    """The dock gate: a steel wall that keeps the sea out, badly."""
    x = DX0; wall("hull", "x", x, 1, -DW, DW, DF, QY, 8.0, 6.0, tint=(0.62, 0.46, 0.34)); block(-250, x, -30, QY, -DU, DU); wall("deck", "y", QY + 0.02, 1, -250, x, -DU, DU, 9.0, tint=RAW)
    for y in (-14.0, -9.5, -5.0, -0.7):
        B("iron", mf.box(1.5, 0.6, 2 * DW).move(x + 0.7, y, 0), RUSTY); s.box_collider((x + 0.7, y + 0.3, 0), (1.5, 0.6, 2 * DW), name="metal_girder")
    for z in np.arange(-48, 49, 8.0):
        B("iron", mf.box(0.9, 17.2, 0.45).move(x + 0.45, DF, z), RUSTY)
    for k, (z, y) in enumerate(((-37, -7.4), (-21, -11.6), (20, -7.0), (34, -11.4), (44, -3.0))):                                                         # leaks
        for j in range(3):
            t = np.linspace(0, 1, 6); v = 5.5 + 1.2 * j; h = y - DF; T_ = math.sqrt(2 * h / 9.8); p = np.stack([x + 0.6 + v * t * T_, y - 0.5 * 9.8 * (t * T_) ** 2, z + (j - 1) * 0.35 * t], 1); w = np.stack([0 * t, 0 * t, 0.12 + 0.5 * t], 1); P_ = np.concatenate([p - w, p + w]); m = mf.Mesh(P_, np.array([q for i in range(5) for q in ((i, i + 1, i + 7), (i, i + 7, i + 6))]), None, np.zeros((12, 2))); m.C[:, :3] = np.float32([0.62, 0.86, 0.80]); m.C[:, 3] = np.float32(np.tile(0.42 - 0.26 * t, 2)); BEAMS.append(m)
        lamp((x + 5.0, y + 1.5, z), COLD, 46, 15); glow(octa((x + 1.7, y + 1.7, z), 0.22), "#eafff0")
    for z in (-51, 51):
        beacon((x + 1.4, 3.2, z), 0.4, 60, 24, 3.2)
    for z in np.arange(-54, 55, 9.0):                                        # posts and chain along the drop, open in the middle
        if abs(z) > 14:
            B("iron", turn([(0.28, 0.0), (0.22, 0.7), (0.34, 0.8), (0.0, 1.0)], 6).move(x - 0.6, 0, z), YELLOW)


def build_slip():
    """The tunnel through the south wall and the sunken ramp from the dock floor up to the shed."""
    xq, xb, xe, z0, z1 = SLIP; tint = (0.95, 0.90, 0.82)
    wall("slab", "y", DF, 1, xb, xe, -66, -DW, 6.0, tint=DOCK); wall("conc", "y", -9.0, -1, xb, xe, -66, -DW, 6.0, tint=DIM, refine=False)
    for x, sg in ((xb, 1), (xe, -1)):
        wall("conc", "x", x, sg, -66, -DW, DF, -9.0, 5.0, tint=DOCK, refine=False)
    wall("conc", "z", z1, -1, xb, xe, -9.0, QY, 6.0, tint=tint); wall("slab", "y", DF, 1, xb, xe, z0, z1, 6.0, tint=DOCK); wall("conc", "x", xe, -1, z0, z1, DF, QY, 6.0, tint=tint)
    n = 10; xs = np.linspace(xq, xb, n + 1); ys = np.linspace(QY, DF, n + 1); L = math.hypot(xb - xq, DF)
    M = lambda u, v, w: np.stack([xq + u * (xb - xq) / L, u * DF / L + w, v], 1)                                                                       # noqa: E731
    f, _, _ = sheet(np.linspace(0, L, n + 1), np.linspace(z0, z1, 3), M); shell("slab", f, DOCK, paint_quay); solid(mf.wedge(z1 - z0, -DF, xb - xq).transform(at((xq + xb) / 2, DF, (z0 + z1) / 2, 270)))
    for zz, sg in ((z0, 1), (z1, -1)):                                       # side walls that follow the ramp
        M = lambda u, v, w: np.stack([u, (np.clip((u - xq) / (xb - xq), 0, 1) * DF) * (1 - v), np.full_like(u, zz) + sg * w], 1)                                 # noqa: E731
        f, _, _ = sheet(np.linspace(xq, xe if sg > 0 else xb, 13), np.linspace(0, 1, 4), M); f.UV = np.float32(f.P[:, [0, 1]]); shell("conc", f, tint)
    for k, (x, c) in enumerate(((104, 2), (92, 0), (80, 1))):
        mural(c, (x, -8.2 + 0.25 * (104 - x) * 0.3, z0 + 0.06), (0, 0, 1), 9.0, 7.0, 3)
    for x, y in ((116, -11.0), (98, -8.0), (78, -2.6)):
        glow(mf.box(1.4, 0.3, 0.2).move(x, y, z1 - 0.2), "#ffd9a0"); lamp((x, y, z1 - 1.6), ORANGE, 110, 24)
    lamp((116, -10.2, -61), FIRE, 60, 16); neon([(111, -9.4, -60.5), (121, -9.4, -60.5)], FIRE, 0.12)
    B("iron", mf.box(13.2, 0.7, 0.8).move(116, -9.2, -55.8), YELLOW)
    for (x0, x1, z) in ((52, 121, z0 - 0.4), (52, 108, z1 + 0.4)):
        for h in (0.55, 1.05):
            bar(np.eye(4), (x0, h, z), (x1, h, z), 0.05, YELLOW)
        for x in np.arange(x0, x1 + 0.1, 5.75 if z < -70 else 5.6):
            bar(np.eye(4), (x, 0, z), (x, 1.08, z), 0.055, YELLOW)
        s.box_collider(((x0 + x1) / 2, 0.55, z), (x1 - x0, 1.1, 0.12), name="metal_rail")


def build_seawall():
    """A thick wall against the sea with a walk on top; its inner side is the longest canvas of the yard."""
    x0, x1, h, ze = -256.0, -250.0, 9.0, 116.0; wall("conc", "x", x1, 1, -ze, ze, QY, h, 9.0, 4.5, tint=DOCK, paint=paint_quay); wall("conc", "x", x0, -1, -ze, ze, -5.0, h, 18.0, 7.0, tint=DOCK, refine=False); wall("conc", "y", h, 1, x0, x1, -ze, ze, 9.0, 6.0, tint=CREAM); block(x0, x1, -30, h, -ze, ze)
    for q in (-1, 1):
        wall("conc", "z", q * ze, q, x0, x1, -5.0, h, 7.0, tint=DOCK, refine=False); stair((-247.6, 0, q * 100), (-247.6, h, q * 82), 3.6, "conc", CREAM, 0.45, True); B("conc", mf.box(4.8, h, 4.0).move(-247.6, 0, q * 80), DOCK, "box")
    for z in np.arange(-108, 109, 12.0):
        B("conc", mf.box(1.1, 1.1, 5.0).move(x0 + 0.6, h, z), CREAM); s.box_collider((x0 + 0.6, h + 0.55, z), (1.1, 1.1, 5.0), name="concrete_wall")
    for k, (z, c, w) in enumerate(((-64, 1, 15), (-42, 3, 9), (30, 2, 12), (58, 0, 10), (100, 1, 11), (-108, 2, 10))):
        mural(c, (x1 + 0.05, 4.5, z), (1, 0, 0), w, 8.4, 4)
    for z in (-72, -24, 24, 72):
        bar(np.eye(4), (x1 - 0.6, h, z), (x1 - 0.6, h + 5.0, z), 0.10, BLACK); work_light((x1 - 0.2, h + 5.0, z), (x1 + 11, 0, z), COLD, 420, 34, 62)
    # the far edges of the island: a skirt, a low curb with gaps
    for (axis, a, sg, u0, u1) in (("z", LZ, 1, -250, 250), ("z", -LZ, -1, -250, 250), ("x", LX1, 1, -LZ, LZ)):
        wall("conc", axis, a, sg, u0, u1, -4.0, QY, 20.0, tint=ALGAE, refine=False)
    for q in (-1, 1):
        wall("conc", "x", -250, -1, *sorted((q * ze, q * LZ)), -4.0, QY, 14.0, tint=ALGAE, refine=False)
        for x in np.arange(-240, 241, 15.0):
            if abs(x - 8) > 16:
                B("conc", mf.box(10.5, 0.8, 0.9).move(x, 0, q * (LZ - 0.6)), CREAM, "box")
        B("conc", outward(mf.wedge(16.0, 2.4, 7.0)).transform(at(8, SEA - 0.4, q * (LZ + 3.2), 180 if q > 0 else 0)), DIM, "mesh")
    for z in np.arange(-120, 121, 15.0):
        if abs(z) > 14:
            B("conc", mf.box(0.9, 0.8, 10.5).move(LX1 - 0.6, 0, z), CREAM, "box")
    B("conc", outward(mf.wedge(16.0, 2.4, 7.0)).transform(at(LX1 + 3.2, SEA - 0.4, 0, 270)), DIM, "mesh")
    r = np.random.default_rng(83)                                            # broken rock along the water line, so the island has a shore and not an edge
    for (ax, a, u0, u1, gap) in (("z", LZ + 2.0, -246, 246, 8), ("z", -LZ - 2.0, -246, 246, 8), ("x", LX1 + 2.0, -126, 126, 0)):
        for u in np.arange(u0, u1, 9.0):
            if abs(u - gap) < 13:
                continue
            q = r.uniform(-2.5, 2.5); R = r.uniform(2.2, 4.8); c = (u + q, SEA - 0.2, a + r.uniform(-0.6, 1.6) * np.sign(a)) if ax == "z" else (a + r.uniform(-0.6, 1.6), SEA - 0.2, u + q); m = octa((0, 0, 0), R, R * r.uniform(0.5, 0.85)); m.P[:] *= np.float32(r.uniform(0.75, 1.25, (m.nv, 1))); m.recompute_normals(False); m.UV[:] = m.P[:, [0, 2]]; B("conc", m.rotate(y=r.uniform(0, 90)).move(*c), (0.42, 0.46, 0.44))
    for (x0, x1, z0, z1) in ((LX1, 420, -300, 300), (-420, LX1, LZ, 300), (-420, LX1, -300, -LZ), (-420, -250, -LZ, LZ)):
        block(x0, x1, -30, SEA - 0.3, z0, z1, "water_bed")


def sea_edge(off):
    """Color of the last strip of water under the horizon, `off` degrees away from the moon (see LOG-hull.md, engine captures)."""
    off = np.asarray(off, float)[..., None]; return np.array([0.050, 0.075, 0.066]) + np.exp(-(off / 16.0) ** 2) * np.array([0.15, 0.19, 0.14])


def build_sea():
    a = [165.0, 220, 310, 450, 680, 1050, 1700, 2500, 3700]; ax = np.concatenate([[-q - 110 for q in a[::-1]], np.arange(-250, 251, 50.0), [q + 110 for q in a]]); az_ = np.concatenate([[-q for q in a[::-1]], np.arange(-130, 131, 52.0), a]); X, Z = np.meshgrid(ax, az_, indexing="ij"); n, k = X.shape
    P_ = np.stack([X, np.full_like(X, SEA), Z], -1).reshape(-1, 3); i, j = np.meshgrid(np.arange(n - 1), np.arange(k - 1), indexing="ij"); xc, zc = (ax[:-1] + ax[1:]) / 2, (az_[:-1] + az_[1:]) / 2; keep = ~((np.abs(xc)[:, None] < 250) & (np.abs(zc)[None] < 130)); b = (i * k + j)[keep]
    I_ = np.concatenate([np.stack([b, b + 1, b + k + 1], 1), np.stack([b, b + k + 1, b + k], 1)]); u, inv = np.unique(I_, return_inverse=True); m = mf.Mesh(P_[u], inv.reshape(-1, 3), np.tile([0, 1.0, 0], (len(u), 1)), P_[u][:, [0, 2]]); f = m.face_normals()[:, 1] < 0; m.I[f] = m.I[f][:, ::-1]
    p = P_[u]; rr = np.hypot(p[:, 0], p[:, 2]); off = np.abs((np.degrees(np.arctan2(p[:, 0], p[:, 2])) - MOON_AZ + 180) % 360 - 180); n1 = nz.fbm2(p[:, 0] / 70, p[:, 2] / 70, 3, seed=101); c = np.array([0.80, 1.0, 0.92]) * np.clip(0.75 + 0.45 * n1, 0.35, 1.3)[:, None]
    far_c = sea_edge(off) / (np.array(MAT["sea"].mean_albedo())[None] * env_light(np.array([[0, 1.0, 0]]))); w = smoothstep(300, 2200, rr)[:, None]; m.C[:, :3] = np.float32(c * (1 - w) + far_c * w); s.water_material(MAT["sea"]); add(m, "sea", collide=None)


# =============================================================================================== the ship
def hbx(x):
    return HB - 6.0 * smoothstep(112.0, 168.0, np.asarray(x, float))


def ybx(x):
    return KEEL + 13.0 * smoothstep(112.0, 152.0, np.asarray(x, float))


TORN = [(-114.0, 1.5, 3.5, 11.4, 10.2, 5), (-78.0, -2.5, 3.0, 11.0, 10.0, 9), (-42.0, 2.5, 3.2, 11.6, 10.0, 14), (-6.0, -2.5, 3.0, 11.0, 10.3, 21), (30.0, 2.0, 3.4, 11.8, 10.2, 27), (66.0, 0.0, 3.5, 12.4, 10.4, 33)]     # bulkhead x, hole z, y, radii, seed
SIDE_HOLES = {-1: (-96.0, -1.6, 8.5, 6.4, 41), 1: (12.0, -1.6, 8.0, 6.2, 47)}
HATCH = [(-130.0, -116.0, -8.0, 8.0), (-34.0, -14.0, -10.0, 10.0), (2.0, 22.0, -10.0, 10.0), (40.0, 56.0, -8.0, 8.0), (68.0, 76.0, -8.0, 8.0)]
SLOTS = [(-36.0, -18.0, 14.0, 17.5), (36.0, 54.0, -17.5, -14.0)]
SHAFT = (-30.0, -18.0, -7.0, 7.0)                 # the hole in the bottom of hold 4
AFT = (0.0, 11.4, 10.0, 5.75)                       # hole between engine room and steering flat: z, y, radii
TRANSOM = (0.0, 11.4, 10.4, 5.75)
TUN = (114.0, 150.0, -16.5, -8.5, HF, 1.5)        # propeller tunnel
HOLDC = [ORANGE, GOLD, TEAL, MOONC, MAGENTA, FIRE]


def paint_side(P):
    """Red lead below the water line, a bone-white line, green-black above it."""
    y, x = P[:, 1], P[:, 0]; n = nz.fbm2(x / 13.0, y / 5.0, 4, seed=83); c = np.where(y[:, None] < 3.2, np.array(BOTTOM), np.where(y[:, None] < 4.4, np.array(BONEP), np.array(SIDE)))
    rust = smoothstep(0.12, 0.42, n)[:, None] * 0.6; return c * (1 - rust) + np.array([0.52, 0.27, 0.15]) * rust


def rusty(P):
    n = nz.fbm3(P[:, 0] / 9.0, P[:, 1] / 6.0, P[:, 2] / 9.0, 3, seed=89); return np.clip(1.0 + 0.7 * n, 0.5, 1.4)[:, None] * np.array([[1.0, 0.97, 0.93]])


def build_ship():
    build_skin(); build_bow(); build_bulkheads(); build_frames(); build_stern(); build_crypt()
    build_h1(); build_h2(); build_h3(); build_h4(); build_h5(); build_h6(); build_engine(); build_steering(); build_tunnel()


def build_skin():
    # ---- bottom with its round bilges
    def M(u, v, w):
        a = np.abs(v); hb, yb = hbx(u), ybx(u); th = np.clip((a - 21.0) / 3.0, 0, math.pi / 2); sg = np.sign(v); z = np.where(a <= 21, v * (hb - 3) / 21.0, sg * (hb - 3 + 3 * np.sin(th))); y = np.where(a <= 21, yb, yb + 3 - 3 * np.cos(th)); return np.stack([u, y - w * np.cos(th), z + sg * w * np.sin(th)], 1)
    e = 21 + 3 * math.pi / 2; vs = [-e, -23.2, -21, -14, -7, 0, 7, 14, 21, 23.2, e]; f, _, _ = sheet(cuts(BOW, STERN, 9.0, [SHAFT[0], SHAFT[1], 112, 121, 130, 139, 152]), vs, M, None, rect_mask(SHAFT)); solid(f.tags["solid"].copy()); shell("hull", f, None, lambda P: paint_side(np.minimum(P, [1e9, 0.0, 1e9])))
    # ---- sides: outer plate, two meters of nothing, inner plate; torn open once on each side
    for q in (-1, 1):
        cx, cy, rx, ry, sd = SIDE_HOLES[q]; fld = ragged(cx, cy, rx, ry, sd, 0.13, 4.0); wx = np.arange(cx - 11, cx + 11.1, 1.7)
        for (a, b) in ((BOW, cx - 11), (cx + 11, 112.0)):
            wall("hull", "z", q * HB, q, a, b, HF, DK, 7.5, 6.0, paint=paint_side, vex=[3.19, 3.21, 4.39, 4.41], collide=True); wall("inner", "z", q * (HB - 2), -q, a, b, HF, DK, 7.5, 6.0, tint=INNER, paint=rusty, collide=True)
        _, _, rim = wall("hull", "z", q * HB, q, cx - 11, cx + 11, HF, DK, 7.5, 6.0, field=fld, thick=2.0, paint=paint_side, back="inner", rim=None, uex=wx, vex=[-4.2, -2.4, -0.6, 1.2, 3.19, 3.21, 4.39, 4.41, 6.2, 8.0], collide=True); solid(rim.copy()); hot_rim(rim, 0.25, seed=sd)
        for (x0, x1) in ((BOW + 0.2, cx - 10.5), (cx + 10.5, 111.8)):
            block(x0, x1, HF, DK, *sorted((q * 22.2, q * 23.8)), "metal_hull")
        block(cx - 10.5, cx + 10.5, 7.5, DK, *sorted((q * 22.2, q * 23.8)), "metal_hull")
        B("deck", mf.box(22, 0.4, 2.4).move(cx, HF - 0.4, q * 23.0), RAW); s.box_collider((cx, HF - 0.2, q * 23.0), (22, 0.4, 2.4), name="metal_floor")

        def Ms(u, v, w, q=q):
            hb, y0 = hbx(u), ybx(u) + 3; return np.stack([u, y0 + (v + 6) / 24.0 * (DK - y0), q * (hb + w)], 1)
        f, b, _ = sheet(cuts(112, STERN, 9.0), cuts(HF, DK, 6.0, [3.19, 3.21, 4.39, 4.41]), Ms, None, None, 1.2); shell("inner", b, INNER, rusty); solid(f.tags["solid"].copy()); solid(b.tags["solid"].copy()); shell("hull", f, None, paint_side)
    # ---- the floor of the holds; hold 3 is under water, the shaft goes through
    h3 = (HOLDS[2], HOLDS[3], -22.0, 22.0)
    wall("deck", "y", HF, 1, BOW, ER1, -22, 22, 6.0, 7.4, holes=[SHAFT], tint=RAW, paint=rusty)
    for (x0, x1, z0, z1) in carve(BOW, ER1, -22.0, 22.0, [SHAFT]):
        block(x0, x1, KEEL + 0.1, HF, z0, z1, "metal_floor")
    for (ax, a, sg, u0, u1) in (("x", SHAFT[0], 1, SHAFT[2], SHAFT[3]), ("x", SHAFT[1], -1, SHAFT[2], SHAFT[3]), ("z", SHAFT[2], 1, SHAFT[0], SHAFT[1]), ("z", SHAFT[3], -1, SHAFT[0], SHAFT[1])):
        wall("inner", ax, a, sg, u0, u1, KEEL, HF, 4.0, 3.0, tint=INNER, refine=False)
        c = {"x": (a - sg * 0.35, HF, 0), "z": ((SHAFT[0] + SHAFT[1]) / 2, HF, a - sg * 0.35)}[ax]; B("iron", mf.box(0.7 if ax == "x" else u1 - u0 + 1.4, 0.22, u1 - u0 if ax == "x" else 0.7).move(*c), YELLOW)
    # ---- the deck, its under side, its openings
    holes = HATCH + SLOTS; stagehole = (STAGE_AT[0] - STAGE_W / 2, STAGE_AT[0] + STAGE_W / 2, -STAGE_D / 2, STAGE_D / 2); tow = (78.0, 108.0, -20.0, 20.0)
    wall("deck", "y", DK, 1, BOW, 112.0, -HB, HB, 7.0, 8.0, holes=holes + [stagehole, tow], tint=(0.62, 0.72, 0.66), paint=rusty); wall("inner", "y", DK - 0.8, -1, BOW, 112.0, -22, 22, 7.0, 7.4, holes=holes, tint=INNER, paint=rusty)
    for (x0, x1, z0, z1) in carve(BOW, 112.0, -HB, HB, holes):
        block(x0, x1, DK - 0.8, DK, z0, z1, "metal_deck")
    Md = lambda u, v, w: np.stack([u, np.full_like(u, DK) + w, v * hbx(u) / HB], 1)                                                                     # noqa: E731
    f, b, _ = sheet(cuts(112, STERN, 7.0), cuts(-HB, HB, 8.0), Md, None, None, 0.8); shell("deck", f, (0.62, 0.72, 0.66), rusty); shell("inner", b, INNER, rusty, False); block(112, STERN, DK - 0.8, DK, -20.5, 20.5, "metal_deck"); solid(f.tags["solid"].copy())
    for (x0, x1, z0, z1) in holes:                                            # rims: thick, low, striped, easy to step over and to see from the air
        w = 0.7 if z1 - z0 > 5 else 0.3
        for (a0, a1, b0, b1) in ((x0 - w, x1 + w, z0 - w, z0), (x0 - w, x1 + w, z1, z1 + w), (x0 - w, x0, z0, z1), (x1, x1 + w, z0, z1)):
            if z1 - z0 < 5 and a1 - a0 < 1:
                continue                                                     # the stairs come up here
            B("iron", mf.box(a1 - a0, 1.3, b1 - b0).move((a0 + a1) / 2, DK - 0.85, (b0 + b1) / 2), YELLOW, "box")
    for q in (-1, 1):                                                        # bulwark rail along the ship, open every third bay
        for k, x in enumerate(np.arange(BOW + 24, 160, 6.0)):
            z = q * (float(hbx(x)) - 0.25); z2 = q * (float(hbx(x + 6)) - 0.25); bar(np.eye(4), (x, DK, z), (x, DK + 1.1, z), 0.06, BONE)
            if k % 4 < 3 and all(abs(x + 3 - g) > 5.5 for g, sd in SLOPED if sd == q):
                for h in (0.55, 1.08):
                    bar(np.eye(4), (x, DK + h, z), (x + 6, DK + h, z2), 0.05, BONE)
                s.box_collider((x + 3, DK + 0.55, (z + z2) / 2), (6.0, 1.1, 0.14), name="metal_rail")
    build_bones()


def build_bones():
    """A giant fish skeleton of bone-white plates along both sides: the picture that tells you which ship this is from any height."""
    for q in (-1, 1):
        F = np.eye(4); F[:3, 3] = (0, 0, q * HB)
        if q < 0:
            F = F @ rot_y(180)
        sx = lambda x: x * q                                                                                                                            # noqa: E731
        t = np.linspace(-120, 92, 23); y = 9.4 + 1.3 * np.sin((t + 120) / 212 * 5.2)
        for a, b, ya, yb in zip(t[:-1], t[1:], y[:-1], y[1:]):               # vertebrae
            flat_poly("iron", [(sx(a + 0.7), ya - 1.0), (sx(b - 0.5), yb - 0.75), (sx(b + 0.3), yb), (sx(b - 0.5), yb + 0.75), (sx(a + 0.7), ya + 1.0)][::q], None, 0.02, BONEP, 0.35, F)
        for k, (x, y0) in enumerate(zip(t[1:-2], y[1:-2])):                  # ribs, long in the middle
            L = 6.3 * math.sin(math.pi * (0.13 + 0.80 * k / 20)) + 0.8
            if abs(x - SIDE_HOLES[q][0]) < 9:
                L = min(L, 2.2)
            for up in (-1, 1):
                l = L * (0.95 if up < 0 else 0.80); p = [(x, y0 + up * 0.9), (x + 1.6, y0 + up * (0.9 + 0.55 * l)), (x + 4.4, y0 + up * (0.9 + l))]; w = [0.62, 0.50, 0.12]; a_ = [(sx(px - ww), py) for (px, py), ww in zip(p, w)] + [(sx(px + ww), py) for (px, py), ww in zip(p[::-1], w[::-1])]
                flat_poly("iron", a_[::q * up], None, 0.02, BONEP, 0.30, F)
        for sg in (-1, 1):                                                   # tail
            flat_poly("iron", [(sx(91), 9.2 + sg * 0.2), (sx(107), 9.2 + sg * 7.2), (sx(101.5), 9.2 + sg * 1.2)][::q * sg], None, 0.02, BONEP, 0.35, F)
        flat_poly("iron", [(sx(-121), 6.0), (sx(-118.5), 9.4), (sx(-121), 14.4), (sx(-129), 15.6), (sx(-138), 11.0), (sx(-131), 9.4), (sx(-138.5), 7.2), (sx(-129), 4.9)][::-q], None, 0.02, BONEP, 0.40, F)      # skull with an open jaw
        eye = mf.disc(1.25, 12).rotate(x=90).move(sx(-126.5), 12.0, 0.46).transform(F); B("glow", eye, rgb(ORANGE)); lamp(on(F, (sx(-126.5), 12.0, 2.0)), ORANGE, 40, 13)


def tudor(hw, y0, ys, ya, bow=0.965, n=9):
    """Half a wide pointed arch, foot to crown, as (z, y)."""
    t = np.linspace(0, 1, n); a, b, c = np.array([hw, ys]), np.array([hw * bow, ya - 2.1]), np.array([0.0, ya]); return np.concatenate([[[hw, y0]], ((1 - t) ** 2)[:, None] * a + (2 * t * (1 - t))[:, None] * b + (t ** 2)[:, None] * c])


def web_frame(x, q, zmin, w=0.55, wall_z=22.0, top=17.2, tint=INNER):
    """Half a frame of the hull: a deep web with a curved inner edge, from the floor to `zmin` from the middle line."""
    p = tudor(21.1, HF, 5.0, 16.5)
    if zmin > 0:
        k = int(np.flatnonzero(p[:, 0] >= zmin)[-1])
        if k + 1 < len(p):
            t = (p[k, 0] - zmin) / (p[k, 0] - p[k + 1, 0]); p = np.concatenate([p[:k + 1], [p[k] + (p[k + 1] - p[k]) * t]])
    o = np.where((p[:, 0] > 15.5)[:, None] & (p[:, 1] < 13.0)[:, None], np.stack([np.full(len(p), wall_z), p[:, 1]], 1), np.stack([p[:, 0], np.full(len(p), top)], 1)); ms = []; n = len(p); j = np.arange(n - 1); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]); P3 = lambda a, xx: np.stack([np.full(n, xx), a[:, 1], q * a[:, 0]], 1)     # noqa: E731
    tg_ = np.gradient(p, axis=0); tg_ /= np.linalg.norm(tg_, axis=1, keepdims=True); inn = np.stack([0 * L, tg_[:, 0], -q * tg_[:, 1]], 1)            # square to the edge, toward the middle and the floor
    for (A, C, N_) in ((P3(p, x - w / 2), P3(p, x + w / 2), inn), (P3(p, x - w / 2), P3(o, x - w / 2), np.tile([[-1.0, 0, 0]], (n, 1))), (P3(p, x + w / 2), P3(o, x + w / 2), np.tile([[1.0, 0, 0]], (n, 1)))):
        d = np.linalg.norm(A - C, axis=1); m = mf.Mesh(np.concatenate([A, C]), np.concatenate([np.stack([j, j + 1, n + j + 1], 1), np.stack([j, n + j + 1, n + j], 1)]), np.concatenate([N_, N_]), np.concatenate([np.stack([L, 0 * L], 1), np.stack([L, d], 1)])); g = (m.face_normals() * m.N[m.I].sum(1)).sum(1) < 0; m.I[g] = m.I[g][:, ::-1]; ms.append(m)
    B("inner", mf.concat(ms), tint, None)
    for (a, b) in (((21.1, 5.0), (18.6, 10.1)), ((18.6, 10.1), (12.5, 13.9)), ((12.5, 13.9), (0.0, 16.5))):          # solid beams behind the curved edge: a hollow web would swallow bots
        a, b = np.array(a), np.array(b)
        if zmin > a[0] - 0.8:
            break
        if zmin > b[0]:
            b = a + (b - a) * (a[0] - zmin) / (a[0] - b[0])
        d = b - a; L_ = float(np.hypot(*d)); d = d / L_; o = np.array([-d[1], d[0]]); o = o if o[1] > 0 else -o; c = (a + b) / 2 + o * (0.85 if a[0] > 21 else 0.55); s.box_collider((x, c[1], q * c[0]), (w, 0.9, L_), rotation=np.array([[1.0, 0, 0], [0, o[1], d[1]], [0, q * o[0], q * d[0]]]) if np.linalg.det(np.array([[1.0, 0, 0], [0, o[1], d[1]], [0, q * o[0], q * d[0]]])) > 0 else np.array([[1.0, 0, 0], [0, o[1], -d[1]], [0, q * o[0], -q * d[0]]]), name="metal_frame")
    s.box_collider((x, (HF + 6.0) / 2, q * 21.5), (w, 12.0, 1.0), name="metal_frame")


def build_frames():
    """Frames every six meters turn the holds into a nave; stringers tie them together; each hold washes its own frames in its color."""
    for h in range(6):
        for x in np.arange(HOLDS[h] + 6, HOLDS[h + 1] - 1, 6.0):
            for q in (-1, 1):
                if abs(x - SIDE_HOLES[q][0]) < 9:
                    continue
                zmin = 0.0
                for (x0, x1, z0, z1) in HATCH:
                    if x0 - 0.4 <= x <= x1 + 0.4:
                        zmin = max(zmin, z1 + 0.7)
                for (x0, x1, z0, z1) in SLOTS:
                    if x0 - 0.4 <= x <= x1 + 0.4 and q * z0 > 0:
                        zmin = 18.3
                web_frame(float(x), q, zmin)
    for x in np.arange(HOLDS[6] + 6, ER1 - 1, 8.0):
        for q in (-1, 1):
            web_frame(float(x), q, 8.7 if x <= 77 else 0.0)
    for q in (-1, 1):
        for h in range(7):
            x0, x1 = HOLDS[h] + 0.4, (HOLDS + [ER1])[h + 1] - 0.4
            B("inner", mf.box(x1 - x0, 0.35, 0.5).move((x0 + x1) / 2, 12.6, q * 21.7), INNER)
            if not (h in (1, 4) and q == (-1 if h == 1 else 1)):
                B("inner", mf.box(x1 - x0, 0.35, 0.5).move((x0 + x1) / 2, 0.4, q * 21.7), INNER)
            gallery(x0, x1, q, h)


RAIL_GAPS = [(-1, -17.5, -10.0), (1, -21.0, -10.0), (-1, 34.0, 39.0)]                                                                                                       # where stairs meet a gallery: side, x


def gallery(x0, x1, q, h):
    """A grate walkway along the side of a hold, five meters under the deck."""
    a, b = sorted((q * 18.0, q * 22.0)); wall("grate", "y", GAL, 1, x0, x1, a, b, 9.0, 4.0, tint=(0.80, 0.78, 0.74)); s.box_collider(((x0 + x1) / 2, GAL - 0.12, q * 20), (x1 - x0, 0.24, 4.0), name="metal_grate"); col = [ORANGE, GOLD, TEAL, MOONC, MAGENTA, FIRE, AMBER][h]
    B("iron", mf.box(x1 - x0, 0.42, 0.22).move((x0 + x1) / 2, GAL - 0.44, q * 18.0), YELLOW); n = int((x1 - x0) / 6); xs = np.linspace(x0, x1, n + 1)
    for k in range(n + 1):
        bar(np.eye(4), (xs[k], GAL, q * 18.0), (xs[k], GAL + 1.1, q * 18.0), 0.055, STEEL); B("iron", rod((xs[k], GAL - 0.4, q * 18.1), (xs[k], GAL - 3.4, q * 21.8), 0.10), RUSTY)
        if k < n and k != n // 2 and not (h == 6 and 0 < k < n - 1) and not any(g == q and xs[k] < b1 and xs[k + 1] > a1 for g, a1, b1 in RAIL_GAPS):
            for y in (0.55, 1.08):
                bar(np.eye(4), (xs[k], GAL + y, q * 18.0), (xs[k + 1], GAL + y, q * 18.0), 0.045, STEEL)
            s.box_collider(((xs[k] + xs[k + 1]) / 2, GAL + 0.55, q * 18.0), (xs[k + 1] - xs[k], 1.1, 0.1), name="metal_rail")
    for k in (1, n - 2):
        x = (xs[k] + xs[k + 1]) / 2; glow(mf.box(1.5, 0.16, 0.14).move(x, GAL + 4.4, q * 21.6), np.minimum(rgb(col) * 0.7 + 0.3, 1)); lamp((x, GAL + 4.0, q * 20.2), col, 36, 15)


def build_bulkheads():
    gd = [(-21.7, -18.3, GAL, GAL + 3.7), (18.3, 21.7, GAL, GAL + 3.7)]
    for k, (x, cz, cy, rz, ry, sd) in enumerate(TORN):
        fd = [(-17.0, -13.4, HF, HF + 4.2), (13.4, 17.0, HF, HF + 4.2)]
        _, _, rim = wall("inner", "x", x - 0.35, -1, -22, 22, HF, DK - 0.8, 2.3, 2.1, holes=gd + fd, field=ragged(cz, cy, rz, ry, sd, 0.15, 5.0), thick=0.7, tint=INNER, paint=rusty, back="inner", rim=None, collide=True); solid(rim.copy()); fill_wall(x, 0.66, -22, 22, HF, DK - 0.8, gd + fd, ragged(cz, cy, rz, ry, sd, 0.15, 5.0)); hot_rim(rim, 0.45, seed=sd)
        r = np.random.default_rng(sd)
        for j in range(9):                                                  # plates that were bent out of the way
            a = 2 * math.pi * j / 9 + r.uniform(-0.2, 0.2); p = np.array([x, cy + ry * 1.04 * math.sin(a), cz + rz * 1.04 * math.cos(a)])
            if p[1] < HF + 2.0 or p[1] > 15.5:
                continue
            c = np.array([0, -math.sin(a), -math.cos(a)]); sg = 1 if j % 2 else -1; tan = np.array([0, math.cos(a), -math.sin(a)]); w, l = r.uniform(0.9, 1.7), r.uniform(1.2, 2.2); tip = p + c * l * 0.25 + np.array([sg * l, 0, 0]); m = mf.Mesh(np.array([p - tan * w, p + tan * w, tip + tan * w * 0.35, tip - tan * w * 0.15]), np.array([[0, 1, 2], [0, 2, 3]]), None, np.array([[0, 0], [w, 0], [w, l], [0, l]])); B("inner", m, INNER); m2 = m.copy(); m2.flip(); B("inner", m2, INNER)
        for q in (-1, 1):                                                    # door frames that catch the light
            for (a, b, y0, h) in ((13.4, 17.0, HF, 4.2), (18.3, 21.7, GAL, 3.7)):
                for (cz_, w, y, hh) in ((q * (a - 0.12), 0.3, y0, h), (q * (b + 0.12), 0.3, y0, h), (q * (a + b) / 2, b - a + 0.5, y0 + h, 0.3)):
                    B("iron", mf.box(1.0, hh, w).move(x, y, cz_), YELLOW if y0 == HF else BONE)
    x = ER1; fd = [(-14.8, -10.8, HF, HF + 5.4), (-14.8, -11.0, GAL, GAL + 3.8), (11.0, 14.8, GAL, GAL + 3.8)]
    _, _, rim = wall("inner", "x", x - 0.35, -1, -22, 22, HF, DK - 0.8, 1.75, 1.75, holes=fd, field=ragged(AFT[0], AFT[1], AFT[2], AFT[3], 38, 0.06, 5.0), thick=0.7, tint=INNER, paint=rusty, rim=None, collide=True); solid(rim.copy()); fill_wall(x, 0.66, -22, 22, HF, DK - 0.8, fd, ragged(AFT[0], AFT[1], AFT[2], AFT[3], 38, 0.06, 5.0)); hot_rim(rim, 0.45, seed=38)


def build_bow():
    """The west front: the ship's bow was cut off, split and swung open like two doors. Pointed arch, three mouldings, a round window, a gable."""
    arch = (14.0, -1.0, 16.6)

    def fld(z, y):
        c = np.where((np.abs(z) > 21) & (y < -6), 3.0 - np.hypot(np.abs(z) - 21, y + 6), 50.0); return np.minimum(in_arch(z, y, *arch), c)
    _, _, rim = wall("hull", "x", BOW, -1, -HB, HB, HF, DK, 1.7, 1.7, field=fld, thick=1.6, paint=lambda P: paint_side(P) * 0.9 + 0.05, back="inner", back_tint=INNER, rim=None, collide=True); solid(rim.copy()); hot_rim(rim, 0.5, (1.0, 0.55, 0.16), 3)
    wall("hull", "x", BOW, -1, -21, 21, KEEL, HF, 7.0, tint=BOTTOM); block(BOW, BOW + 0.2, KEEL, HF, -22, 22)
    for k, (hw, ya, x0, dep, tint) in enumerate(((14.6, 17.6, -151.2, 1.3, BONEP), (16.3, 19.8, -152.6, 1.4, REDLEAD), (18.2, 22.2, -154.2, 1.6, BONEP))):
        p = arch_curve(hw, HF if k == 0 else KEEL, -1.0, ya, 9); arch_beam("iron", p, x0, BOW if k == 0 else x0 + 1.5, dep, tint, "if"); arch_beam("iron", arch_curve(hw + dep, KEEL, -1.0, ya + dep, 9), x0, BOW, 0.01, np.array(tint) * 0.6, "o")
        for q in (-1, 1):
            s.box_collider(((x0 + BOW) / 2, 0.0, q * (hw + dep / 2)), (BOW - x0, 18.0, dep), name="metal_arch")
        tube = [(x0 - 0.12, y, z) for z, y in arch_curve(hw + dep * 0.5, -5.0, -1.0, ya + dep * 0.55, 9)]
        if k != 1:
            neon(tube, ORANGE if k == 0 else HOT, 0.13)
    g = [(-24.0, 18.0), (24.0, 18.0), (17.5, 21.2), (8.0, 25.0), (0.0, 33.0), (-8.0, 25.0), (-17.5, 21.2)]; F = frame((BOW, 0, 0), (-1, 0, 0)); flat_poly("hull", g, None, -1.4, (0.36, 0.42, 0.42), 1.4, F); solid(mf.extrude_xy(g, 1.4, z0=-1.4).transform(F))
    for a, b in zip([g[1], g[2], g[3], g[4], g[5], g[6]], [g[2], g[3], g[4], g[5], g[6], g[0]]):
        B("iron", mf.beam((BOW - 0.4, a[1], -a[0]), (BOW - 0.4, b[1], -b[0]), 0.9, 0.9), BONEP)
    rose = (BOW - 1.6, 26.0, 0.0); M = frame(rose, (-1, 0, 0)); B("iron", ring_xy(mf.torus(2.5, 0.38, 20, 5)).transform(M), BONEP); glow(mf.disc(2.35, 20).rotate(x=90).move(0, 0, -0.15).transform(M), (1.0, 0.50, 0.10)); B("iron", ring_xy(mf.torus(0.8, 0.2, 10, 4)).transform(M), BLACK); lamp((BOW - 4.0, 26.0, 0), ORANGE, 150, 26); halo((BOW - 2.2, 26.0, 0), 5.5, ORANGE, 0.26)
    for k in range(8):
        a = 2 * math.pi * k / 8; bar(M, (0.8 * math.cos(a), 0.8 * math.sin(a), 0), (2.4 * math.cos(a), 2.4 * math.sin(a), 0), 0.13, BLACK)
    block(BOW + 1.4, -130, DK, 21.0, -22, 22, "metal_deck"); wall("deck", "y", 21.0, 1, BOW + 1.4, -130, -22, 22, 7.0, tint=(0.62, 0.72, 0.66), paint=rusty); wall("hull", "x", -130, 1, -22, 22, DK, 21.0, 7.0, tint=SIDE)
    for q in (-1, 1):
        wall("hull", "z", q * 22, q, BOW + 1.4, -130, DK, 21.0, 9.0, tint=SIDE); stair((-122.6, DK, q * 17), (-130, 21.0, q * 17), 4.0, "deck", RAW, 0.4, True)
        big_chain((-142, 21.4, q * 9), (-133, 21.4, q * 11), 0.55, 7); B("iron", turn([(1.5, 0.0), (1.5, 0.4), (0.8, 0.6), (0.7, 1.7), (1.3, 1.9), (0.0, 2.1)], 9).move(-143.4, 21.0, q * 9), VERDI, "box")
        bow_door(q)
    # ---- the great stairs, a dark red carpet down the middle, burning drums on both sides
    n = 26; h, d = (HF - DF) / n, 36.0 / n
    for (a, b, mat, tint) in ((-10.0, -2.6, "conc", CREAM), (-2.6, 2.6, "conc", (0.62, 0.10, 0.10)), (2.6, 10.0, "conc", CREAM)):
        B(mat, steps_mesh(b - a, HF - DF, 36.0, n).transform(at(-168, DF, (a + b) / 2, 90)), tint)
    solid(mf.wedge(20.0, HF - DF, 36.0).transform(at(-168, DF, 0, 90)))
    for q in (-1, 1):
        M_ = lambda u, v, w, q=q: np.stack([u, DF + v * np.clip((u + 186) / 36.0, 0, 1) * (HF - DF), np.full_like(u, q * (10.0 + w))], 1)                              # noqa: E731
        f, _, _ = sheet(np.linspace(-186, -150, 7), np.linspace(0, 1, 3), M_); f.UV = np.float32(f.P[:, [0, 1]]); shell("conc", f, DOCK)
        for k, x in enumerate((-187.5, -175.0, -163.0)):
            y = DF + max(0.0, (x + 186) / 36.0) * (HF - DF)
            if k:
                B("conc", mf.box(2.6, y - DF + 0.8, 2.6).move(x, DF, q * 11.4), DOCK, "box"); fire_drum(x, y + 0.8, q * 11.4, k, 90, 1.5)
            else:
                fire_drum(x, y, q * 9.0, 9, 90, 1.5)


def bow_door(q, deg=48.0):
    """Half of the cut bow, turned outward on the ship's side: outer plates, ribs inside, a row of teeth where the stem was sawn."""
    a = math.radians(deg) * -q; R = np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]]); hinge = np.array([BOW - 0.4, q * (HB + 0.2)])

    def M(u, v, w):
        L = 31.0 + 11.0 * (v - KEEL) / 33.0; flare = 1.0 - 0.34 * (1 - smoothstep(KEEL, 4.0, v)) * u ** 1.2; p = np.stack([-L * np.sin(u * math.pi / 2), HB * (np.cos(u * math.pi / 2) * flare)], 1); e = 1e-3; p2 = np.stack([-L * np.sin((u + e) * math.pi / 2), HB * (np.cos((u + e) * math.pi / 2) * flare)], 1); t = p2 - p; t /= np.linalg.norm(t, axis=1, keepdims=True); nn = np.stack([t[:, 1] * 1.0, -t[:, 0]], 1); nn *= np.sign(nn[:, 1:2] + 1e-9); p = p + nn * w[:, None]
        p = np.stack([p[:, 0], q * p[:, 1] - q * HB], 1) @ R.T + hinge; return np.stack([p[:, 0], v, p[:, 1]], 1)
    us, vs = np.linspace(0, 0.97, 11), np.array([KEEL, -5.0, -0.8, 3.19, 3.21, 4.39, 4.41, 8.5, 13.5, 18.5, 24.0]); f, b, r = sheet(us, vs, M, None, None, 0.7); UV = np.stack([f.UV[:, 0] * 46.0, f.UV[:, 1]], 1); f.UV = np.float32(UV); b.UV = np.float32(UV)
    solid(f.tags["solid"].copy()); solid(b.tags["solid"].copy()); shell("hull", f, None, paint_side); shell("inner", b, INNER, rusty); hot_rim(r, 0.5, seed=60 + q)
    for u in (0.12, 0.28, 0.44, 0.60, 0.76):                                 # ribs
        v = np.linspace(KEEL + 0.3, 23.6, 6); o = M(np.full(6, u), v, np.full(6, -0.7)); i = M(np.full(6, u), v, np.full(6, -1.9))
        for k in range(5):
            m = mf.quad(o[k], i[k], i[k + 1], o[k + 1]); B("inner", m, INNER); m2 = m.copy(); m2.flip(); B("inner", m2, INNER)
            d = unit(np.cross(i[k + 1] - i[k], o[k] - i[k])) * 0.25; m = mf.quad(i[k] - d, i[k] + d, i[k + 1] + d, i[k + 1] - d); m2 = m.copy(); m2.flip(); B("inner", m, INNER); B("inner", m2, INNER)
    tip = M(np.full(9, 0.97), np.linspace(KEEL + 1.0, 23.0, 9), np.full(9, -0.35)); back = M(np.full(9, 0.90), np.linspace(KEEL + 1.0, 23.0, 9), np.full(9, -0.35)); fwd = (tip - back); fwd[:, 1] = 0; fwd /= np.linalg.norm(fwd, axis=1, keepdims=True); inw = np.array([0, 0, -q * 1.0])
    for k in range(8):                                                       # teeth
        p0, p1 = tip[k] * 0.94 + tip[k + 1] * 0.06, tip[k] * 0.06 + tip[k + 1] * 0.94; m_ = (p0 + p1) / 2 + fwd[k] * 0.9 + inw * (3.6 if k % 2 else 2.7) + [0, -0.5, 0]; w = np.cross(fwd[k], [0, 1.0, 0]) * 0.35; c4 = [p0 - w, p1 - w, p1 + w, p0 + w]; ms = [mf.Mesh(np.array([c4[a], c4[(a + 1) % 4], m_]), np.array([[0, 1, 2]]), None, np.zeros((3, 2))) for a in range(4)]; g = outward(mf.concat(ms), (p0 + p1) / 2 * 0.7 + m_ * 0.3); g.recompute_normals(False); B("iron", g, BONEP)
    c = M(np.array([0.36]), np.array([9.5]), np.array([0.0]))[0]; n = unit(M(np.array([0.36]), np.array([9.5]), np.array([1.0]))[0] - c); w_ = 13.0; mu, mv = np.meshgrid(np.linspace(0, 1, 8), np.linspace(0, 1, 4), indexing="ij"); fl = mu if q > 0 else 1 - mu; uu = 0.36 + (mu - 0.5) * 0.30; vv = 9.5 + (mv - 0.5) * w_; P_ = M(uu.ravel(), vv.ravel(), np.full(32, 0.07)); e = 0.004; UV = np.stack([e + (0.5 - 2 * e) * fl, e + (0.5 - 2 * e) * mv], -1).reshape(-1, 2)     # the eye, bent with the plate
    I_ = np.array([t for i in range(7) for j in range(3) for b_ in [i * 4 + j] for t in ((b_, b_ + 4, b_ + 5), (b_, b_ + 5, b_ + 1))]); m = mf.Mesh(P_, I_, None, UV)
    if (m.N @ n).mean() < 0:
        m.flip()
    B("mural", m, (1, 1, 1)); lamp(c + n * 9 + [0, -6, 0], COLD, 240, 26, c, 60)
    for u, l in ((0.35, 3.2), (0.62, 3.2), (0.85, 2.6)):                      # timber props down to the dock floor
        t = M(np.array([u]), np.array([2.0]), np.array([0.3]))[0]; o = unit(M(np.array([u]), np.array([2.0]), np.array([1.3]))[0] - t); foot = np.array([t[0] + o[0] * l, DF, t[2] + o[2] * l]); B("ply", mf.beam(tuple(foot), tuple(t), 0.55, 0.55), (0.80, 0.62, 0.42), "box"); B("conc", mf.box(1.8, 0.5, 1.8).move(*foot), DOCK)
    t = M(np.array([0.5]), np.array([KEEL]), np.array([-0.3]))[0]; t2 = M(np.array([0.85]), np.array([KEEL]), np.array([-0.3]))[0]
    for p in (t, t2):
        B("conc", mf.box(3.0, KEEL - DF, 3.0).move(p[0], DF, p[2]), DOCK, "box")


def build_stern():
    # ---- skegs: the north one is solid, the south one hides the shaft tunnel
    for q in (-1, 1):
        z0, z1 = (8.0, 17.0) if q > 0 else (-17.0, -8.0); xs = cuts(112, 150, 6.5)
        for zz, sg in ((z0, -1), (z1, 1)):
            M = lambda u, v, w: np.stack([u, KEEL + v * (ybx(u) + 0.6 - KEEL), np.full_like(u, zz) + sg * w], 1)                                          # noqa: E731
            f, _, _ = sheet(xs, np.linspace(0, 1, 4), M); f.UV = np.float32(f.P[:, [0, 1]]); shell("hull", f, BOTTOM); solid(f.tags["solid"].copy())
        wall("hull", "y", KEEL, -1, 112, 150, z0, z1, 6.5, 4.5, tint=BOTTOM); B("hull", mf.box(0.6, 1.5 if q < 0 else 12.8, z1 - z0).move(150.2, 2.6 if q < 0 else KEEL, (z0 + z1) / 2), BOTTOM, "box")
        if q > 0:
            block(112, 149.8, KEEL, -1.5, z0 + 0.1, z1 - 0.1, "metal_hull"); block(132, 149.8, -1.5, 1.8, z0 + 0.1, z1 - 0.1, "metal_hull")
        else:
            B("hull", mf.box(0.6, 3.0, z1 - z0).move(150.2, KEEL, (z0 + z1) / 2), BOTTOM, "box"); block(112, 150, KEEL, HF, z0 + 0.05, z1 - 0.05, "metal_hull")
        xp = 153.6 if q > 0 else 159.5; M = frame((xp, -2.6, q * 12.5), (1, 0, 0)); propeller(M, 6.2, 5 if q > 0 else 4, (1.0, 0.66, 0.30), 0.5 * q); B("iron", mf.cylinder(0.75, xp - 149, 9).rotate(z=-90).move(149, -2.6, q * 12.5), STEEL, None); s.box_collider(((xp + 149) / 2, -2.6, q * 12.5), (xp - 149, 1.3, 1.3), name="metal_shaft"); lamp((xp + 5, -7.0, q * 20), ORANGE if q > 0 else FIRE, 260, 30, (xp, -2, q * 12), 65)
    for x in (156.5, 162.0):                                                 # the cradle of the drawn propeller
        for z in (-15.5, -9.5):
            B("ply", mf.box(1.0, 8.6 if x < 160 else 6.0, 1.0).move(x, DF, z), (0.80, 0.62, 0.42), "box")
        B("ply", mf.box(1.1, 0.8, 9.0).move(x, DF + (8.6 if x < 160 else 6.0), -12.5), (0.80, 0.62, 0.42), "box")
    rud = [(158.0, 3.6), (164.6, 3.8), (165.0, -7.4), (159.4, -8.4), (158.0, -3.0)]; F = np.eye(4); F[:3, 3] = (0, 0, 12.5); flat_poly("hull", rud, None, -0.6, BOTTOM, 1.2, F); s.box_collider((161.6, -2.3, 12.5), (6.6, 12.0, 1.2), name="metal_rudder")
    M = at(182.0, DF + 0.2, -47.2, 0, 62, 0); flat_poly("hull", [(0, 0), (7, 0.4), (7, 11.4), (0.6, 12.2)], None, 0, BOTTOM, 1.0, M); solid(mf.extrude_xy([(0, 0), (7, 0.4), (7, 11.4), (0.6, 12.2)], 1.0, z0=0).transform(M))
    # ---- the transom, burnt open: the way out for whoever flies through the whole ship
    hb = float(hbx(STERN)); y0 = float(ybx(STERN)); fld0 = ragged(TRANSOM[0], TRANSOM[1], TRANSOM[2], TRANSOM[3], 52, 0.05, 5.0)

    def fld(z, y):
        c = np.where((np.abs(z) > hb - 3) & (y < y0 + 3), 3.0 - np.hypot(np.abs(z) - (hb - 3), y - (y0 + 3)), 50.0); return np.minimum(fld0(z, y), c)
    _, _, rim = wall("hull", "x", STERN, 1, -hb, hb, y0, DK, 1.7, 1.7, field=fld, thick=1.0, paint=paint_side, back="inner", back_tint=INNER, rim=None, collide=True); solid(rim.copy()); hot_rim(rim, 0.5, seed=52)
    for q in (-1, 1):
        lamp((STERN + 9, 22.0, q * 9), COLD, 900, 44, (STERN, 6, 0), 66); B("iron", beam((STERN, 17.5, q * 9), (STERN + 9, 22.4, q * 9), 0.5), YELLOW); glow(mf.box(0.9, 0.3, 0.9).move(STERN + 9, 22.0, q * 9), "#e8ffe8")
    decal((STERN, 15.4, 14.0), (1, 0, 0), 4.0, "skull", off=0.06)


def build_crypt():
    """Under the keel: two rows of blocks like the columns of a crypt, sour green tubes, props along the bilge."""
    r = np.random.default_rng(23)
    for k, x in enumerate(np.arange(-97, 110, 9.0)):
        for q in (-1, 1):
            z = q * 11.0
            for j, (y, h, w) in enumerate(((0.0, 5.0, 3.0), (5.0, 4.0, 2.7))):
                B("conc" if j < 1 else "ply", mf.box(w, h, w).transform(at(x, DF + y, z, r.uniform(-3, 3))), DOCK if j < 1 else (0.80, 0.60, 0.40))
            s.box_collider((x, (DF + KEEL) / 2, z), (2.8, KEEL - DF, 2.8), name="concrete_block")
            if k % 2 == 0:
                glow(mf.box(0.16, 3.4, 0.16).move(x, DF + 1.7, z - q * 1.56), ACID); lamp((x, DF + 3.4, z - q * 2.4), ACID, 60, 17)
            if k % 3 == 1 and abs(x - SIDE_HOLES[q][0]) > 8:
                a, b = (x + 3, DF, q * 31.0), (x + 3, -5.6, q * 23.4); B("ply", mf.beam(a, b, 0.6, 0.6), (0.80, 0.62, 0.42), "box"); B("conc", mf.box(1.8, 0.45, 1.8).move(*a), DOCK)
    for x in (-141,):                                                   # under the front the ship rests on a pair of piers
        for q in (-1, 1):
            B("conc", mf.box(4.4, KEEL - DF, 3.0).move(x, DF, q * 4.6), DOCK, "box"); lamp((x + 5, DF + 3, q * 9), ACID, 50, 16)
    for (x, z, sd) in ((-60, 4, 1), (20, -4, 2), (74, 3, 3)):
        fall((x, KEEL - 0.1, z), 8.6, 0.8, sd, 0.4, "#a8ffb0")
    neon([(SHAFT[0], KEEL - 0.12, SHAFT[2]), (SHAFT[1], KEEL - 0.12, SHAFT[2]), (SHAFT[1], KEEL - 0.12, SHAFT[3]), (SHAFT[0], KEEL - 0.12, SHAFT[3])], COLD, 0.13, closed=True)


# =============================================================================================== inside the ship: six holds, engine room, steering flat, tunnel
def hold_lamps(h, power=230, zs=(-12.0, 12.0), y=10.5):
    x0, x1 = HOLDS[h], HOLDS[h + 1]
    for z in zs:
        lamp(((x0 + x1) / 2, y, z), HOLDC[h], power, 34)


def hang_lamp(x, y, z, color, power, top=17.2, r=0.7, reach=26):
    """A big shade on a cable with a bright mouth."""
    bar(np.eye(4), (x, y + 0.9, z), (x, top, z), 0.04, BLACK); B("iron", turn([(r, 0.0), (0.45 * r, 0.55), (0.18, 0.95), (0.0, 1.0)], 8).move(x, y, z), BLACK); glow(mf.Mesh(*_down(mf.disc(r * 0.86, 8).move(x, y + 0.03, z))), np.minimum(rgb(color) * 0.6 + 0.42, 1)); lamp((x, y - 0.4, z), color, power, reach); halo((x, y - 0.1, z), 1.9, color, 0.22)


def _down(m):
    return m.P, m.I[:, ::-1].copy(), -m.N, m.UV


def scaffold(x, z, yaw, w=9.0, levels=(0.0, 5.0), d=2.6, y0=HF, tint=(0.78, 0.60, 0.40)):
    M = at(x, y0, z, yaw)
    for q in (-1, 0, 1):
        for zz in (-d / 2, d / 2):
            bar(M, (q * w / 2, 0, zz), (q * w / 2, levels[-1] + 1.2, zz), 0.07, YELLOW)
    for k, y in enumerate(levels):
        if y > 0:
            bx("ply", M, w, 0.16, d, 0, y - 0.16, 0, tint, "box")
            bar(M, (-w / 2, y + 1.0, -d / 2), (w / 2, y + 1.0, -d / 2), 0.045, STEEL)
        bar(M, (-w / 2, y, d / 2), (0, (levels + (levels[-1],))[k + 1], d / 2), 0.045, STEEL); bar(M, (w / 2, y, d / 2), (0, (levels + (levels[-1],))[k + 1], d / 2), 0.045, STEEL)
    return M


def pier_lock(x, y, z, yaw, color, wall_=False):
    """A lock of the vault: a black slab with a glowing keyhole, on a post or on a wall, never without its own light. The game puts its lock on top."""
    M = at(x, y, z, yaw); f = M[:3, 2]
    bx("iron", M, 1.7, 2.3, 0.34, 0, -1.4 + 0.35, -0.42, (0.62, 0.52, 0.16) if not wall_ else (0.30, 0.30, 0.32), "box"); bx("iron", M, 1.4, 1.9, 0.10, 0, -0.85, -0.26, BLACK)
    if not wall_:
        bx("iron", M, 0.9, 1.0, 0.6, 0, -1.4, -0.42, BLACK, "box")
    for (a, b) in (((-0.62, -0.78, -0.19), (0.62, -0.78, -0.19)), ((0.62, -0.78, -0.19), (0.62, 0.98, -0.19)), ((0.62, 0.98, -0.19), (-0.62, 0.98, -0.19)), ((-0.62, 0.98, -0.19), (-0.62, -0.78, -0.19))):
        glow(rod(on(M, a), on(M, b), 0.05), color)
    for sg in (-1, 1):
        bar(M, (sg * 1.0, -1.4, -0.42), (sg * 1.0, 2.3, -0.42), 0.09, YELLOW); beacon(on(M, (sg * 1.0, 2.5, -0.42)), 0.20, 12, 9)
    LOCKS.append((x, y, z, yaw)); KEEP.append((*on(M, (0, -1.4, 1.4)), 2.4)); lamp(on(M, (0, 1.6, 1.6)), color, 30, 11)


def shallow_water(x0, x1, y):
    """Knee-deep water you can look into: a clear teal sheet over the plates, brighter where the lamps stand, with slow swells and drip rings. (A mirror surface would show the outdoor sky down here.)"""
    xs, zs = np.linspace(x0, x1, 13), np.linspace(-22, 22, 17); X, Z = np.meshgrid(xs, zs, indexing="ij"); n, k = X.shape; i, j = np.meshgrid(np.arange(n - 1), np.arange(k - 1), indexing="ij"); b = (i * k + j).ravel(); P_ = np.stack([X, np.full_like(X, y), Z], -1).reshape(-1, 3)
    m = mf.Mesh(P_, np.concatenate([np.stack([b, b + 1, b + k + 1], 1), np.stack([b, b + k + 1, b + k], 1)]), np.tile([0, 1.0, 0], (len(P_), 1)), P_[:, [0, 2]]); w = nz.fbm2(P_[:, 0] / 9, P_[:, 2] / 5, 3, seed=77); c = np.hypot(P_[:, 0] - (x0 + x1) / 2, P_[:, 2]); g = np.clip(0.62 + 0.55 * np.exp(-(c / 11) ** 2) + 0.5 * w, 0.3, 1.4)[:, None]
    m.C[:, :3] = np.float32(np.clip(np.array([0.05, 0.36, 0.33]) * g, 0, 1)); m.C[:, 3] = np.float32(np.clip(0.60 - 0.10 * g[:, 0], 0.42, 0.62)); BEAMS.append(m); r = np.random.default_rng(78)
    for q in range(15):
        x, z = r.uniform(x0 + 3, x1 - 3), r.uniform(-18, 18)
        for R in (0.5, 1.1, 1.9)[:2 + q % 2]:
            a = mf.ring(R, R - 0.05 - 0.02 * R, 14).move(x, y + 0.02, z); a.C[:, :3] = (0.55, 1.0, 0.90); a.C[:, 3] = 0.62 - 0.2 * R; BEAMS.append(a)


def build_h1():
    """The porch: work never stopped here. Orange floods, welders on scaffolds, chains."""
    c = ORANGE; work_light((-147, 13.4, 17.6), (-126, -5, -4), c, 460, 44, 56, 16); work_light((-147, 13.4, -17.6), (-126, -5, 4), c, 460, 44, 56, 16)
    lamp((-138, 6, 0), c, 200, 34); lamp((-157, 5, 0), c, 170, 44)
    scaffold(-139, 15.8, 0, 10.0, (0.0, 4.5)); scaffold(-125, -15.8, 180, 10.0, (0.0, 4.5)); stair((-131.5, HF, 15.8), (-134.2, -1.5, 15.8), 1.6, "iron", STEEL); stair((-132.5, HF, -15.8), (-130.2, -1.5, -15.8), 1.6, "iron", STEEL)
    sparks((-136.4, -0.4, 17.4), 1, 2.2, 18, 150); sparks((-122.6, -0.2, -17.2), 2, 2.2, 18, 150); sparks((-114.8, 9.4, 10.6), 3, 2.6, 20, 130)
    for k, (x, z) in enumerate(((-141, -14.5), (-119, 14.5))):
        spool(x, HF, z, 1.3); crate_stack(x + 3.2, HF, z, 20.0 * k, 2, 31 + k)
    for (x, z, L) in ((-145, 9.0, 6.4), (-133, -10.5, 5.0)):
        big_chain((x, 16.6, z), (x, 16.6 - L, z), 0.42)
    cloth((-120, 5.6, 17.9), (-128, 5.6, 17.9), 5.4, (0.74, 0.26, 0.10), seed=5); poster_wall((-128, 9.2, -21.9), (0, 0, 1), ["p_prop", "p_bell", "p_wave"], 2.4, 3)
    for q in (-1, 1):
        hang_lamp(-146, 9.0, q * 8.5, c, 60)


def build_h2():
    """The organ: cargo pipes cut to length and lit gold. The first lock stands where the keys would be."""
    c = GOLD; hold_lamps(1, 260, (-10.0, 6.0)); r = np.random.default_rng(31)
    for k in range(15):
        x = -109.0 + 1.86 * k; u = abs(k - 7) / 7.0; h = 15.6 - 7.4 * (1 - u) ** 1.4 if k % 2 else 9.8 + 4.6 * u; rr = 0.72 if k % 2 else 0.58; y0 = HF + 1.4
        B("iron", turn([(rr * 0.35, 0.0), (rr, 1.2), (rr, 1.5)], 8).move(x, y0, 15.8), VERDI); B("iron", mf.cylinder(rr, h - 1.5, 8, caps=False).move(x, y0 + 1.5, 15.8), (1.0, 0.76, 0.34) if k % 2 else (0.86, 0.88, 0.80)); B("iron", mf.torus(rr, 0.10, 8, 3).move(x, y0 + h, 15.8), BLACK)
        B("iron", mf.box(rr * 1.1, 0.55, 0.12).move(x, y0 + 2.2, 15.8 - rr - 0.02), BLACK)
    s.box_collider((-96, 1.0, 15.8), (28.0, 14.0, 1.5), name="metal_pipes"); B("iron", mf.box(29.0, 1.4, 2.6).move(-96, HF, 15.8), (0.30, 0.24, 0.16), "box")
    for x in (-108, -102, -90, -84):
        glow(mf.box(3.6, 0.12, 0.2).move(x, HF + 1.5, 14.4), GOLD); lamp((x, HF + 2.2, 13.2), GOLD, 90, 20)
    pier_lock(-96, HF + 1.4, 13.6, 180, GOLD)
    for q in (-1, 1):                                                        # keys of the console: valves in rows
        for j in range(4):
            B("iron", mf.torus(0.30, 0.07, 8, 3).rotate(x=60).move(-96 + q * (1.9 + 0.8 * j), HF + 1.75, 14.0), [REDLEAD, YELLOW, VERDI, BONE][j])
        fire_drum(-96 + q * 6.0, HF, 11.4, 20 + q, 26)
    for j, z in enumerate((-6.4, -9.6, -12.8)):                              # pews
        for (x0, x1) in ((-108, -99.5), (-92.5, -84)):
            x = (x0 + x1) / 2; B("ply", mf.box(x1 - x0, 0.14, 0.75).move(x, HF + 0.5, z), (0.72, 0.52, 0.34)); B("ply", mf.box(x1 - x0, 0.7, 0.10).transform(at(x, HF + 0.6, z - 0.4, 0, -10)), (0.64, 0.45, 0.30)); s.box_collider((x, HF + 0.45, z - 0.1), (x1 - x0, 0.9, 0.9), name="wood_pew")
            for e in (x0 + 0.4, x1 - 0.4):
                B("ply", mf.box(0.14, 0.5, 0.7).move(e, HF, z), (0.5, 0.36, 0.24))
    light_beam((-96, 16.4, -4), (-96, HF + 0.5, 8), 1.2, 4.6, c, 0.14, 0.0, 2); decal((-114.0 + 0.36, 12.8, 14.5), (1, 0, 0), 3.0, "crown"); poster_wall((-86, 9.0, -21.9), (0, 0, 1), ["p_hand", "p_moon"], 2.6, 7)
    lamp((-96, -1.5, -26.5), COLD, 60, 18)


def build_h3():
    """The font: knee-deep water that glows, rafts of drums, everything drips."""
    c = TEAL; x0, x1 = HOLDS[2], HOLDS[3]; shallow_water(x0 + 0.35, x1 - 0.35, HF + 0.42); lamp((-60, HF + 1.2, 0), c, 340, 34); lamp((-60, 11, 0), c, 220, 34)
    for (x, z) in ((-72, -14), (-50, 13), (-70, 12), (-49, -15)):
        lamp((x, HF + 1.0, z), c, 130, 20); glow(octa((x, HF + 0.48, z), 0.5, 0.14), c); pool_light(x, HF + 0.72, z, 4.6, 4.6, c, 0.22)
    for k, (x, z, yaw) in enumerate(((-66, -14.5, 12), (-54, -9.0, -20), (-52, 15.0, 5), (-67, 9.5, 76))):                                                    # rafts
        M = at(x, HF, z, yaw)
        for a in (-1.4, 0, 1.4):
            B("iron", mf.cylinder(0.42, 3.4, 7).rotate(x=90).move(a, 0.42, -1.7).transform(M), [REDLEAD, VERDI, YELLOW][k % 3])
        bx("ply", M, 4.4, 0.16, 3.2, 0, 0.84, 0, (0.76, 0.58, 0.38)); s.box_collider(on(M, (0, 0.5, 0)), (4.4, 1.0, 3.2), rotation=M[:3, :3], name="wood_raft")
    F = at(-60, HF, 13.6); B("conc", turn([(2.6, 0.0), (2.2, 0.5), (0.9, 0.9), (0.8, 2.0), (2.3, 3.0), (2.5, 3.5), (2.1, 3.5), (1.7, 3.0), (0.0, 2.9)], 12).transform(F), BONE, None); s.box_collider((-60, HF + 1.75, 13.6), (3.6, 3.5, 3.6), name="concrete_font"); glow(mf.disc(1.85, 12).move(-60, HF + 3.15, 13.6), c); lamp((-60, HF + 4.6, 13.6), c, 150, 20); light_beam((-60, HF + 3.2, 13.6), (-60, 12.0, 13.6), 1.6, 2.4, c, 0.20, 0.0, 3)
    for k, (x, z) in enumerate(((-73, 6), (-64, -10), (-58, 13.6), (-47, 7), (-53, -16.5), (-70, 16.0))):
        fall((x, 17.0, z), 22.4, 0.5, 40 + k, 0.42, "#9dffe8")
    for (x, z) in ((-72, 14.6), (-48, -9.8)):
        B("iron", mf.icosphere(1.5, 1).move(x, HF + 1.0, z), REDLEAD); B("iron", mf.torus(1.52, 0.16, 12, 3).move(x, HF + 1.0, z), BLACK); s.box_collider((x, HF + 1.0, z), (2.2, 2.2, 2.2), name="metal_buoy")
    for x in (-74, -46):
        big_chain((x, 16.8, 0), (x, 11.6, 0), 0.6)
    mural(1, (-64, 11.6, 21.9), (0, 0, -1), 9.6, 7.0, 3); poster_wall((-50, 9.2, -21.9), (0, 0, 1), ["p_diver", "p_fish"], 2.6, 9)


def bell(p, R=2.3, tint=(1.0, 0.72, 0.34)):
    x, y, z = p; B("iron", turn([(R, 0.0), (R * 0.94, 0.3), (R * 0.70, 1.3 * R), (R * 0.52, 1.7 * R), (R * 0.2, 1.95 * R), (0.0, 2.0 * R)], 14).move(x, y, z), tint, "mesh"); B("iron", mf.Mesh(*_down(turn([(R * 0.93, 0.05), (R * 0.62, 1.3 * R), (0.0, 1.7 * R)], 14).move(x, y, z))), DARK); B("iron", mf.torus(R * 0.99, 0.16, 14, 4).move(x, y + 0.2, z), VERDI)
    B("iron", mf.icosphere(0.48, 1).move(x, y - 0.1, z), BLACK); bar(np.eye(4), (x, y, z), (x, y + 1.6 * R, z), 0.09, BLACK); B("iron", ring_xy(mf.torus(0.45, 0.14, 8, 4)).move(x, y + 2.0 * R + 0.4, z), STEEL)


def build_h4():
    """The bell: the hatch is open above, the bottom is cut out below, moonlight falls through both. A bell buoy hangs in the shaft."""
    c = MOONC; x = -24.0; light_beam((-24, 26, 0), (-24, DF + 0.6, 0), 8.0, 6.0, c, 0.20, 0.08, 4); lamp((-24, 15.5, 0), c, 460, 40, (-24, -18, 0), 50); lamp((-24, 6, 0), c, 320, 36); lamp((-10, 12, 8), c, 160, 26); lamp((-38, 12, -8), c, 160, 26); pool_light(-24, DF + 0.06, 0, 8.0, 6.5, c, 0.34)
    B("iron", mf.box(24.0, 1.1, 1.1).move(-23, DK + 2.6, 0), YELLOW); s.box_collider((-23, DK + 3.15, 0), (24.0, 1.1, 1.1), name="metal_beam")
    for xx in (-35.4, -12.6):
        for q in (-1, 1):
            B("iron", mf.beam((xx, DK, q * 2.6), (xx, DK + 3.0, 0), 0.4, 0.4), YELLOW, "box")
    big_chain((-15.5, DK + 2.6, 0), (-15.5, 15.0, 0), 0.5); bell((-15.5, 10.0, 0), 2.3)
    for (a, b) in ((SHAFT[0] - 1.2, 0), (SHAFT[1] + 1.2, 0)):                # low rails on two sides of the shaft
        for zz in (-6.4, 6.4):
            B("iron", turn([(0.26, 0.0), (0.20, 0.8), (0.32, 0.9), (0.0, 1.1)], 6).move(a, HF, zz), YELLOW)
    stair((-19.0, GAL, 15.75), (-35.0, DK, 15.75), 2.6); B("iron", mf.box(3.2, 0.24, 2.6).move(-18.2, GAL - 0.24, 16.7), STEEL, "box")
    stair((-38.5, HF, -16.4), (-14.0, GAL, -16.4), 2.6); stair((-38.5, HF, 12.2), (-14.0, GAL, 12.2), 2.6); B("iron", mf.box(3.4, 0.24, 7.2).move(-12.3, GAL - 0.24, 14.4), STEEL, "box"); B("iron", mf.box(3.4, 0.24, 2.9).move(-12.3, GAL - 0.24, -16.5), STEEL, "box")
    for k, (xx, zz) in enumerate(((-39, 5), (-11, -11), (-9, 9))):
        crate_stack(xx, HF, zz, 15.0 * k, 2 + k % 2, 60 + k); tires(xx + 2.4, HF, zz + 1.0, 3)
    mural(3, (-9.5, 11.5, -21.9), (0, 0, 1), 6.4, 7.4, 2); decal((-41.6, 13.4, -14.0), (1, 0, 0), 3.2, "fish")


def build_h5():
    """The squat: somebody plays here every night. Magenta tubes, a stage of oil drums, a torn side with a gangway to the quay."""
    c = MAGENTA; lamp((8, 9, -8), c, 230, 34); lamp((18, 4, 8), c, 120, 28); M = at(12, HF, -16.4)
    bx("ply", M, 19.0, 1.2, 7.0, 0, 0, 0, (0.62, 0.44, 0.34), "box"); B("iron", mf.box(19.2, 0.3, 0.2).move(12, HF + 0.95, -12.8), BLACK); glow(rod((2.6, HF + 0.86, -12.68), (21.4, HF + 0.86, -12.68), 0.07), c)
    for q in (-1, 1):
        for j in range(2):
            amp(12 + q * (7.4 - 0.1 * j), HF + 1.2 + 1.9 * j, -17.8, 0, 2.6, 1.9, cones=1); amp(12 + q * 4.6, HF + 1.2 + 1.3 * j, -18.3, 0, 1.6, 1.3, cones=2)
    for (xx, zz, rr, hh) in ((12, -17.4, 0.75, 0.9), (10.7, -16.8, 0.45, 0.6), (13.4, -16.8, 0.45, 0.6), (13.9, -17.8, 0.42, 0.9)):                               # drums
        B("iron", mf.cylinder(rr, hh, 10).move(xx, HF + 1.25, zz), REDLEAD); B("paint", mf.disc(rr * 0.94, 10).move(xx, HF + 1.28 + hh, zz), CREAM)
    s.box_collider((12.2, HF + 1.7, -17.3), (4.0, 1.0, 1.6), name="metal_drums")
    for xx in (8.6, 15.4):
        bar(np.eye(4), (xx, HF + 1.2, -14.0), (xx, HF + 2.8, -14.0), 0.035, STEEL); B("iron", octa((xx, HF + 2.85, -13.9), 0.10), BLACK)
    z_ = [(4.2, 4.0), (9.0, 8.2), (8.0, 4.8), (13.6, 9.6), (12.4, 5.6), (19.8, 9.0), (15.0, 2.6), (15.6, 5.2), (10.0, 1.6), (10.8, 4.4)]
    neon([(a, b + 0.4, -20.9) for a, b in z_], c, 0.14, closed=True); lamp((12, 5.5, -18.6), c, 260, 26); neon([(0, HF + 0.2, 21.4), (0, 3.6, 21.4), (3.5, 5.2, 21.4)], CYAN, 0.10)
    ball = np.array([12.0, 12.6, 0.0]); B("paint", mf.icosphere(1.15, 1).move(*ball), (1.3, 1.3, 1.4)); bar(np.eye(4), ball, (12, DK + 0.6, 0), 0.04, BLACK); B("iron", mf.box(20.4, 0.35, 0.35).move(12, DK + 0.1, 0), BLACK); r = np.random.default_rng(71)
    for k in range(9):
        d = unit([r.uniform(-1, 1), r.uniform(-1.0, -0.2), r.uniform(-1, 1)]); light_beam(ball + d * 1.2, ball + d * 13, 0.12, 0.7, [c, CYAN, HOT][k % 3], 0.22, 0.0, 1)
    for k, (xx, zz, yaw) in enumerate(((1.0, 6.0, 120), (3.6, 10.5, 160), (24.4, 6.0, 250), (22.0, -7.4, 300))):
        sofa(xx, HF, zz, yaw, [(0.62, 0.16, 0.30), (0.30, 0.42, 0.46), (0.70, 0.46, 0.14), (0.44, 0.20, 0.50)][k])
    table(24.0, HF, 12.6); string_lights((-5, 9.8, -17.6), (29, 9.8, 17.6), 1.6, AMBER, 1.8, 0.12, [AMBER, c, CYAN]); string_lights((-5, 9.8, 17.6), (29, 9.8, -17.6), 1.6, AMBER, 1.8, 0.12, [c, AMBER, CYAN])
    poster_wall((26.0, 1.2, -21.9), (0, 0, 1), ["p_rat", "p_prop", "p_hand"], 2.2, 13); decal((29.6, 13.6, -14), (-1, 0, 0), 3.4, "skull"); decal((-5.6, 13.6, 14.5), (1, 0, 0), 3.4, "crown")
    lamp((12, -1.0, 27.0), c, 90, 20)


def build_h6():
    """The furnace: scrap goes in on one side, fire comes out on the other."""
    c = FIRE; lamp((48, 6, 0), c, 300, 36); M = at(48, HF, 17.4, 180)
    bx("iron", M, 12.0, 8.6, 7.0, 0, 0, 0, (0.40, 0.24, 0.18), "box"); bx("conc", M, 13.0, 1.0, 7.8, 0, 8.6, 0, DOCK); F = M @ translate(0, 0, 3.55)
    p = np.array([(2.6 * math.cos(t), 2.8 + 2.4 * math.sin(t)) for t in np.linspace(0, math.pi, 9)] + [(-2.6, 0.9), (2.6, 0.9)]); flat_poly("glow", p, None, 0.0, (1.0, 0.62, 0.16), 0.05, F); flat_poly("glow", p * [0.55, 0.55] + [0, 1.0], None, 0.06, (1.0, 0.92, 0.55), 0.03, F)
    B("iron", mf.tube([(a * 1.06, (b - 2.8) * 1.06 + 2.8, 0.15) for a, b in p] + [(p[0, 0] * 1.06, p[0, 1], 0.15)], 0.26, 5, caps=False).transform(F), BLACK)
    for sg in (-1, 1):                                                       # small eyes in the oven: it looks back
        glow(mf.disc(0.62, 8).rotate(x=90).move(sg * 3.6, 6.6, 0.06).transform(F), (1.0, 0.72, 0.2)); B("iron", ring_xy(mf.torus(0.72, 0.16, 8, 4)).move(sg * 3.6, 6.6, 0.08).transform(F), BLACK)
    lamp((48, -2.6, 11.0), c, 480, 34); halo((48, HF + 3.0, 13.2), 6.0, c, 0.30); light_beam((48, HF + 3, 13.6), (48, HF + 1.0, -6.0), 2.4, 5.0, c, 0.24, 0.0, 2)
    for x, y in ((43.6, 10.0), (52.4, 10.0)):
        B("iron", mf.cylinder(0.9, 8.4, 9, caps=False).move(x, HF + 8.6, 18.4), RUSTY)
    r = np.random.default_rng(77)
    for k, (x, z, R, h, t) in enumerate(((36, 11, 3.4, 2.6, (0.12, 0.12, 0.13)), (60, 11.0, 3.6, 2.4, (0.12, 0.12, 0.13)), (61, -9.6, 3.0, 2.0, (0.5, 0.26, 0.16)))):      # coal, slag
        m = mf.icosphere(1.0, 2).scale(R, h, R); m = m.select(m.P[m.I].mean(1)[:, 1] > -0.05 * h); m.P[:] *= np.float32(1 + 0.16 * r.uniform(-1, 1, (m.nv, 1))); m.recompute_normals(False); B("scrap" if t[0] > 0.3 else "conc", m.move(x, HF, z), t, "mesh")
    for (x, z) in ((40, -8.6), (43.5, -10.4)):                               # crucibles
        B("iron", turn([(0.9, 0.0), (1.5, 1.8), (1.3, 1.8), (1.0, 1.5), (0.0, 1.5)], 10).move(x, HF, z), BLACK); s.box_collider((x, HF + 0.9, z), (2.3, 1.8, 2.3), name="metal_pot"); glow(mf.disc(1.1, 10).move(x, HF + 1.56, z), (1.0, 0.60, 0.14)); lamp((x, HF + 3.0, z), c, 60, 14)
    big_chain((34, 16.8, 0), (34, 11.8, 0), 0.6); decal((65.6, 13.6, 14.4), (-1, 0, 0), 3.4, "arrows", spin=90)


def build_engine():
    """The engine room: two engines as tall as houses. The north one is closed; the south one stands open and its crankshaft is a street."""
    c = AMBER; x0, x1, top = 71.0, 105.0, GAL
    for x in (76, 90, 104):
        hang_lamp(x, 11.0, 0 if x != 104 else 5.0, c, 170, reach=34)
    # north: solid block, five heads
    N = (x0 + x1) / 2; B("paint", mf.box(x1 - x0, 5.4, 7.6).move(N, 0.4, 14.0), (0.24, 0.42, 0.36), "box"); B("iron", mf.box(x1 - x0 + 1.2, 6.4, 8.4).move(N, HF, 14.0), (0.34, 0.36, 0.36), "box"); B("grate", mf.box(x1 - x0, 0.05, 8.0).move(N, top - 0.12, 14.0), CREAM); s.box_collider((N, top - 0.12, 14.0), (x1 - x0, 0.24, 8.0), name="metal_grate")
    S0 = -14.4; B("paint", mf.box(x1 - x0, 3.0, 7.6).move(N, 2.8, S0), (0.56, 0.16, 0.12), "box"); B("grate", mf.box(x1 - x0, 0.05, 8.0).move(N, top - 0.12, S0), CREAM); s.box_collider((N, top - 0.12, S0), (x1 - x0, 0.24, 8.0), name="metal_grate"); B("iron", mf.box(x1 - x0 + 1.2, 0.5, 8.6).move(N, HF, S0), (0.34, 0.36, 0.36), "box")
    for k in range(5):
        x = x0 + 4.0 + 6.5 * k
        for q in (-1, 1):
            z = 14.0 * q if q > 0 else S0
            B("iron", turn([(1.5, 0.0), (1.5, 0.5), (1.15, 0.7), (1.15, 1.5), (0.5, 1.7), (0.4, 2.2), (0.0, 2.3)], 9).move(x, top - 0.1, z - q * 1.7), [YELLOW, VERDI][k % 2]); s.box_collider((x, top + 0.9, z - q * 1.7), (2.3, 2.0, 2.3), name="metal_head"); B("iron", mf.tube([(x, top + 1.7, z - q * 1.7), (x, top + 2.4, z + q * 0.4), (x, top + 2.6, z + q * 2.6)], 0.3, 6, caps=False), RUSTY)
            for h in (1.4, 3.0):
                if q > 0:
                    B("iron", mf.box(3.4, 1.3, 0.2).move(x, HF + 0.8 + h, z - q * 4.28), STEEL if h < 2 else (0.2, 0.3, 0.27)); glow(mf.box(0.5, 0.18, 0.1).move(x, HF + 4.0, z - q * 4.4), c)
        # the open crankcase: columns, connecting rod, crank throw
        a = 2 * math.pi * k * 2 / 5 + 0.5; cy, R = -2.3, 1.55; z = S0 - 1.4; py, pz = cy + R * math.cos(a), z + R * math.sin(a)
        for w in (-0.75, 0.75):
            M_ = at(x + w, cy, z, 0, math.degrees(a)); bx("iron", M_, 0.42, 3.6, 1.5, 0, -1.2, 0, STEEL)
        B("iron", mf.cylinder(0.46, 1.1, 8).rotate(z=-90).move(x - 0.55, py, pz), CREAM); B("iron", mf.beam((x, py, pz), (x, 2.9, z), 0.55, 0.8), STEEL); B("iron", mf.cylinder(0.55, 5.0, 8).rotate(z=-90).move(x + 0.75, cy, z), STEEL)
        s.box_collider((x, cy, z), (2.0, 3.0, 2.2), name="metal_crank")
        for zz in (S0 - 3.6, S0 + 3.7):
            B("iron", mf.box(0.9, 8.4, 0.7).move(x + 3.25, HF + 0.4, zz), (0.56, 0.16, 0.12), "box")
        lamp((x + 3.0, 1.6, S0 + 1.8), c, 40, 13); glow(mf.box(1.0, 0.14, 0.22).move(x + 1.8, 2.72, S0 + 1.8), HOT)
    B("iron", mf.cylinder(0.55, 3.8, 8).rotate(z=-90).move(x0 - 0.6, -2.3, S0 - 1.4), STEEL)
    for q, z in ((1, 9.3), (-1, -9.6)):                                      # boxes of tools, a control desk, gauges
        for x in (68.6, 108.6):
            crate_stack(x, HF, q * 19.6, 12.0, 2, int(x + q))
    B("paint", mf.box(6.0, 1.1, 1.3).move(110.2, HF, 8.0), (0.24, 0.42, 0.36), "box")
    pier_lock(112.6, HF + 1.4, 0.0, 270, AMBER, True); lamp((108, 4.0, 0), c, 150, 24)
    for q in (-1, 1):
        for (z, y, r_) in ((4.4, -1.4, 0.8), (6.6, -2.2, 0.6), (4.6, 1.2, 0.6)):
            B("iron", ring_xy(mf.torus(r_, 0.12, 12, 4)).transform(frame((113.5, y, q * z), (-1, 0, 0))), BRASS); glow(mf.disc(r_ * 0.9, 12).rotate(x=90).transform(frame((113.55, y, q * z), (-1, 0, 0))), (0.95, 0.80, 0.42))
    B("iron", mf.tube([(66.8, 14.0, 8.0), (110.0, 14.0, 8.0), (112.8, 12.0, 11.0)], 0.7, 7, caps=False), RUSTY); B("iron", mf.tube([(66.8, 14.6, -9.0), (113.0, 14.6, -9.0)], 0.5, 6, caps=False), CREAM); fall((92, 14.0, 8.0), 13.0, 0.3, 90, 0.3, "#fff0c8")
    stair((74.0, HF, 8.0), (92.0, GAL, 8.0), 2.2); B("iron", mf.box(3.0, 0.24, 3.4).move(93.4, GAL - 0.24, 8.6), STEEL, "box")
    B("iron", mf.box(5.0, 0.24, 3.4).move(108.0, GAL - 0.24, 16.4), STEEL, "box"); B("iron", mf.box(5.0, 0.24, 3.4).move(108.0, GAL - 0.24, -16.4), STEEL, "box")


BRASS = (1.0, 0.62, 0.25)


def build_steering():
    """The steering flat: violet, low, a toothed arc as wide as the room, hammocks between the pipes."""
    c = VIOLET; wall("deck", "y", SF, 1, ER1, STERN - 1.0, -19, 19, 6.0, 6.4, tint=RAW, paint=rusty); block(ER1, STERN - 0.2, SF - 1.6, SF, -17, 17, "metal_floor")
    for x in (124, 140, 154):
        lamp((x, 14.6, 0), c, 170, 26); neon([(x, 16.7, -9), (x, 16.7, 9)], c, 0.12)
    for x in np.arange(120, 162, 6.0):                                       # beams and ribs of the stern
        hb = float(hbx(x)) - 1.2; B("inner", mf.box(0.5, 0.55, 2 * hb).move(x, 16.65, 0), INNER)
        for q in (-1, 1):
            B("inner", mf.box(0.5, 11.0, 0.8).move(x, SF, q * (hb - 0.4)), INNER)
    a = np.linspace(-1.05, 1.05, 15); arc = [(134 + 13.0 * math.cos(t), SF - 0.04, 13.0 * math.sin(t)) for t in a]
    B("iron", mf.tube(arc, 0.34, 6), (0.62, 0.48, 0.80)); s.box_collider((146.2, SF + 0.1, 0), (1.2, 0.3, 12.0), name="metal_arc")
    for t in np.linspace(-1.0, 1.0, 25):
        B("iron", mf.box(0.8, 0.26, 0.34).transform(at(134 + 13.6 * math.cos(t), SF, 13.6 * math.sin(t), -math.degrees(t))), STEEL)
    for q in (-1, 1):
        B("iron", turn([(1.3, 0.0), (1.3, 1.0), (0.8, 1.3), (0.8, 10.2)], 9).move(156, SF, q * 12.5), BLACK); s.box_collider((156, SF + 5, q * 12.5), (1.8, 10.0, 1.8), name="metal_stock"); B("iron", mf.beam((156, SF + 1.6, q * 12.5), (144, SF + 1.4, q * 9.0), 0.6, 0.5), YELLOW)
        for k in range(3):
            x = 119 + 6 * k; hb = float(hbx(x)) - 2.2; cloth((x + 0.4, SF + 2.0, q * hb), (x + 5.2, SF + 2.0, q * (hb - 0.6)), 0.9, [(0.46, 0.24, 0.58), (0.66, 0.60, 0.44), (0.24, 0.42, 0.46)][k], 1.0, 0.3, 90 + k)
        poster_wall((130, 11.4, q * 20.1), (0, 0, -q), ["p_rat", "p_bell"], 2.2, 50 + q)
    table(128, SF, -9.0); crate_stack(122, SF, 9.6, 10, 2, 95); decal((ER1 + 0.05, 13.8, 14.2), (1, 0, 0), 3.0, "fish")


def build_tunnel():
    """The shaft tunnel: a red pipe with the shaft down its middle; the far end is open to the dock."""
    x0, x1, z0, z1, y0, y1 = TUN; zc = (z0 + z1) / 2; n = 9; prof = [(z0, y0)] + [(zc + (z1 - z0) / 2 * math.cos(t), y1 - 3.6 + 3.6 * math.sin(t)) for t in np.linspace(math.pi, 0, n)] + [(z1, y0)]; prof = np.array(prof); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(prof, axis=0), axis=1))]); xs = np.linspace(x0, x1, 9); mid = np.array([zc, -2.0]); N2 = np.gradient(prof, axis=0); N2 = np.stack([N2[:, 1], -N2[:, 0]], 1); N2 /= np.linalg.norm(N2, axis=1, keepdims=True); N2 *= np.sign(((mid - prof) * N2).sum(1))[:, None]
    f = lambda u, v, w: np.stack([u, np.interp(v, L, prof[:, 1]) + w * np.interp(v, L, N2[:, 1]), np.interp(v, L, prof[:, 0]) + w * np.interp(v, L, N2[:, 0])], 1)                                                # noqa: E731
    a, _, _ = sheet(xs, L, f); shell("inner", a, INNER, rusty); solid(a.tags["solid"].copy()); wall("deck", "y", y0, 1, x0, x1 + 1, z0, z1, 6.0, 4.0, tint=RAW, paint=rusty)
    B("iron", mf.cylinder(0.62, x1 - x0 + 1.0, 10, caps=False).rotate(z=-90).move(x0 - 0.5, -2.6, zc), (0.95, 0.90, 0.84)); s.box_collider(((x0 + x1) / 2, -2.6, zc), (x1 - x0 + 1, 1.2, 1.2), name="metal_shaft")
    for k, x in enumerate(np.arange(x0 + 4, x1 - 2, 7.0)):
        B("iron", mf.box(1.5, 2.9, 1.5).move(x, y0, zc), YELLOW, "box"); B("iron", mf.torus(0.9, 0.24, 10, 4).rotate(z=90).move(x, -2.6, zc), BLACK); B("inner", mf.tube([(x + 3.5, q[1] - 0.05, q[0]) for q in prof], 0.24, 4, caps=False), RUSTY)
        glow(mf.box(1.2, 0.16, 0.16).move(x + 1.5, y1 - 0.45, zc), FIRE); lamp((x + 1.5, y1 - 1.0, zc), RED, 60, 13)
    B("iron", mf.beam((x1 + 0.6, y0, z0 - 0.2), (x1 + 0.6, 2.4, z0 - 0.2), 0.6, 0.6), YELLOW); B("iron", mf.beam((x1 + 0.6, y0, z1 + 0.2), (x1 + 0.6, 2.4, z1 + 0.2), 0.6, 0.6), YELLOW)
    B("iron", mf.box(4.0, 0.3, 11.5).move(152.4, y0 - 0.3, -16.5), RAW, "box"); stair((152.4, DF, -41.0), (152.4, y0, -22.4), 3.4); lamp((153, -1.0, -20), RED, 60, 18); beacon((151.4, 2.8, -17.8), 0.3, 40, 18)


# =============================================================================================== on deck: the stage, the tower, the helipad, the gangways
def build_deck():
    build_stage(); build_tower(); build_funnels(); build_helipad(); build_deck_things(); build_gangways()


def floor_mural(cell, cx, y, cz, w, d, turn_=0, n=5, tint=1.0):
    """A painting that is the floor itself, not a layer on top of it."""
    row, col = divmod(cell, 2); e = 0.004; u, v = np.meshgrid(np.linspace(0, 1, n + 1), np.linspace(0, 1, n + 1), indexing="ij"); P_ = np.stack([cx + (u - 0.5) * w, np.full_like(u, y), cz + (v - 0.5) * d], -1).reshape(-1, 3); a, b = u, v
    for _ in range(turn_):
        a, b = b, 1 - a
    UV = np.stack([col / 2 + e + (0.5 - 2 * e) * a, 1 - (row + 1) / 2 + e + (0.5 - 2 * e) * b], -1).reshape(-1, 2); I_ = np.array([k for i in range(n) for j in range(n) for q in [i * (n + 1) + j] for k in ((q, q + 1, q + n + 2), (q, q + n + 2, q + n + 1))]).reshape(-1, 3); m = mf.Mesh(P_, I_, np.tile([0, 1.0, 0], (len(P_), 1)), UV)
    if m.face_normals()[:, 1].mean() < 0:
        m.I = m.I[:, ::-1].copy()
    m.C[:, :3] = np.float32(tint); it = add(m, "mural", collide=None, hung=True); SHELL.add(id(it))


def build_stage():
    """THE HEADLINER's stage: a raised platform between crane one and the hatches, inside a crown of six claws that carry its lights."""
    cx, y, cz = STAGE_AT; x0, x1, z0, z1 = cx - STAGE_W / 2, cx + STAGE_W / 2, -STAGE_D / 2, STAGE_D / 2; mu = (cx - 14, cx + 14, -14.0, 14.0)
    wall("deck", "y", y, 1, x0, x1, z0, z1, 5.5, holes=[mu], tint=(0.50, 0.50, 0.54)); floor_mural(0, cx, y, 0.0, 28, 28, 1, 7); block(x0, x1, DK - 0.1, y, z0, z1, "metal_stage")
    for (a0, a1, b0, b1) in ((x0 - 0.4, x1 + 0.4, z0 - 0.4, z0), (x0 - 0.4, x1 + 0.4, z1, z1 + 0.4), (x0 - 0.4, x0, z0, z1), (x1, x1 + 0.4, z0, z1)):
        B("iron", mf.box(a1 - a0, 0.55, b1 - b0).move((a0 + a1) / 2, DK - 0.15, (b0 + b1) / 2), YELLOW)
    for k in range(23):
        for zz in (z0 - 0.42, z1 + 0.42):
            glow(octa((x0 + 1 + 42 / 22 * k, y + 0.02, zz), 0.17), HOT if k % 2 else MAGENTA)
    for k in range(15):
        for xx in (x0 - 0.42, x1 + 0.42):
            glow(octa((xx, y + 0.02, z0 + 1 + 2 * k), 0.17), HOT if k % 2 else MAGENTA)
    cols = [HOT, MAGENTA, HOT, MAGENTA, HOT, MAGENTA]
    for k, (x, q) in enumerate(((-106.5, -1), (cx, -1), (-57.5, -1), (-106.5, 1), (cx, 1), (-57.5, 1))):
        t = np.linspace(0, 1, 8); top = 46.0 if x == cx else 40.0; lean = 0 if x == cx else (cx - x) * 0.16; ys = DK + (top - DK) * t; zs = q * (20.6 + 4.6 * np.sin(math.pi * t * 0.92) - 5.2 * t ** 3); xs = x + lean * t ** 3 - (lean * 0.35) * np.sin(math.pi * t); C = np.stack([xs, ys, zs], 1); T_ = np.gradient(C, axis=0); T_ /= np.linalg.norm(T_, axis=1, keepdims=True); nodes = []
        for c, d, u in zip(C, T_, t):
            a = unit(np.cross(d, [1.0, 0, 0])); b = np.cross(d, a); nodes.append((c, 1.25 * (1 - 0.72 * u), a, b))
        lattice(nodes, 3, 0.17, 0.075, lambda i: BONEP if i % 2 else (0.10, 0.10, 0.12), 90.0)
        for i in range(7):
            p, r_ = C[i], C[i + 1]; d = r_ - p; R = look_rotation(unit(d), (1, 0, 0)); s.box_collider((p + r_) / 2, (1.5 - 0.15 * i, 1.5 - 0.15 * i, float(np.linalg.norm(d))), rotation=R, name="metal_mast")
        tip = C[-1]; aim = np.array([cx + (x - cx) * 0.25, y, 0.0]); d = unit(aim - tip); c = tip + d * 0.9; M = frame(c, d); B("iron", turn([(0.5, -1.0), (1.25, 0.2), (1.35, 0.35), (1.2, 0.35)], 10).rotate(x=90).transform(M), BLACK); glow(mf.disc(1.16, 12).rotate(x=90).move(0, 0, 0.22).transform(M), np.minimum(rgb(cols[k]) * 0.75 + 0.3, 1)); lamp(c + d * 0.6, cols[k], 900, 52, aim, 34); light_beam(c + d * 0.4, aim, 1.0, 5.4, cols[k], 0.17, 0.02, 2); halo(c + d * 0.5, 4.0, cols[k], 0.30); STAGE_LIGHTS.append(tuple(c + d * 0.5)); B("iron", mf.cone(0.34, 2.6, 5).move(*tip), (1.0, 0.70, 0.12))
        for i in range(1, 7):
            glow(octa(C[i] + [0, 0, -q * 0.9 * (1 - 0.6 * t[i])], 0.16), HOT)
    for q in (-1, 1):                                                        # walls of speakers behind the claws
        for x in (-94.5, -69.5):
            for j in range(3):
                amp(x, DK + 2.5 * j, q * 19.6, 180 if q > 0 else 0, 5.4 - 0.5 * j, 2.5, (0.17, 0.16, 0.19), 1); amp(x + (4.2 if x < cx else -4.2), DK + 1.7 * j, q * 19.9, 180 if q > 0 else 0, 2.2, 1.7, (0.24, 0.15, 0.20), 2)
            glow(rod((x - 2.4, DK + 7.55, q * 19.1), (x + 2.4, DK + 7.55, q * 19.1), 0.08), MAGENTA); lamp((x, DK + 5.0, q * 15.0), MAGENTA, 60, 16)


def tower_wall(axis, a, sg, u0, u1, v0, v1, holes=(), field=None, tint=(0.80, 0.78, 0.70), inner=INNER, step=5.0, uex=(), vex=()):
    _, _, r = wall("hull", axis, a, sg, u0, u1, v0, v1, step, 3.0, holes=holes, field=field, thick=0.4, tint=tint, paint=lambda P: np.clip(1.0 + 0.55 * nz.fbm3(P[:, 0] / 7, P[:, 1] / 4, P[:, 2] / 7, 3, seed=97), 0.55, 1.2)[:, None] * np.ones((1, 3)), back="inner", back_tint=inner, rim="iron", rim_tint=BLACK, collide=True, uex=uex, vex=vex)
    solid(r.copy()) if r.nt else None


def build_tower():
    """The bridge tower: you can fly through its foot, eat on its first floor and see everything from its second."""
    x0, x1, zz = 78.0, 108.0, 20.0; f1, f2, rf = 30.0, 36.0, 42.0; arch = (7.5, 22.5, 29.4)
    fa = lambda z, y: in_arch(z, y, *arch)                                                                                                                # noqa: E731
    port = lambda ys, us: [(u - 0.9, u + 0.9, y, y + 1.8) for y in ys for u in us]                                                                        # noqa: E731
    front = [(-17.6 + 7.2 * k, -11.2 + 7.2 * k, 37.0, 40.0) for k in range(5)]; doors = lambda us, y: [(u - 1.5, u + 1.5, y, y + 3.4) for u in us]          # noqa: E731
    for x, sg in ((x0, -1), (x1, 1)):
        tower_wall("x", x, sg, -zz, zz, DK, 30.0, doors((-13.8, 13.8), DK) + port((25.0,), (-13.8, 13.8)), fa, uex=np.arange(-9, 9.1, 1.5), vex=np.arange(19.5, 30, 1.5)); tower_wall("x", x, sg, -zz, zz, 30.0, rf, (front if sg < 0 else front[:2] + front[3:] + [(-3.0, 3.0, f2, 40.0)]) + port((32.4,), (-14.0, 14.0)) + [(-4.0, 4.0, f1 + 0.9, f1 + 4.6)])
        for q in (-1, 1):
            arch_beam("iron", arch_curve(7.6, DK, 22.5, 29.6, 8), x + sg * 0.02, x + sg * 0.8, 0.7, YELLOW, "ifb")
    for q in (-1, 1):
        tower_wall("z", q * zz, q, x0, x1, DK, 30.0, doors((93.0,), DK) + port((25.0,), (85.0, 101.0))); tower_wall("z", q * zz, q, x0, x1, 30.0, rf, doors((81.4, 104.0), f2) + doors((93.0,), f1) + port((32.0,), (84.0, 101.0)) + [(85.6, 92.0, 37.0, 40.0), (93.4, 99.8, 37.0, 40.0)])
        tower_wall("z", q * 7.7, -q, x0 + 0.4, x1 - 0.4, DK, 29.6, doors((86.0, 100.0), DK), tint=(0.62, 0.42, 0.24))
    wells = {f1: [(83.0, 97.5, 15.6, 18.8)], f2: [(88.5, 99.0, -18.8, -15.6)], rf: [(83.0, 93.0, 15.6, 18.8)]}; tint = {f1: RAW, f2: (0.50, 0.56, 0.58), rf: (0.62, 0.72, 0.66)}
    for y, w in wells.items():
        wall("deck", "y", y, 1, x0 + 0.35, x1 - 0.35, -zz + 0.35, zz - 0.35, 6.0, holes=w, tint=tint[y], paint=rusty); wall("inner", "y", y - 0.4, -1, x0 + 0.35, x1 - 0.35, -zz + 0.35, zz - 0.35, 7.5, holes=w, tint=INNER, refine=False)
        for (a, b, c, d) in carve(x0, x1, -zz, zz, w):
            block(a, b, y - 0.4, y, c, d, "metal_floor")
        for (a, b, c, d) in w:
            for (e0, e1, g0, g1) in ((a, b, c - 0.1, c + 0.05), (a, b, d - 0.05, d + 0.1)):
                B("iron", mf.box(e1 - e0, 0.5, g1 - g0).move((e0 + e1) / 2, y - 0.42, (g0 + g1) / 2), YELLOW)
    wall("deck", "y", DK, 1, x0, x1, -zz, zz, 6.0, 5.0, tint=(0.62, 0.62, 0.60), paint=rusty)
    stair((81.0, DK, 17.2), (97.5, f1, 17.2), 2.6); stair((99.0, f1, -17.2), (88.5, f2, -17.2), 2.6); stair((93.0, f2, 17.2), (83.0, rf, 17.2), 2.6)
    for q in (-1, 1):                                                        # bridge wings
        B("deck", mf.box(9.0, 0.4, 8.0).move(82.5, f2 - 0.4, q * 24.0), RAW, "box")
        for (a, b) in (((78, 28), (87, 28)), ((78, 20.4), (78, 28)), ((87, 20.4), (87, 28))):
            for h in (0.55, 1.08):
                bar(np.eye(4), (a[0], f2 + h, q * a[1]), (b[0], f2 + h, q * b[1]), 0.05, YELLOW)
            bar(np.eye(4), (b[0], f2, q * b[1]), (b[0], f2 + 1.1, q * b[1]), 0.06, YELLOW)
        for xx in (79.0, 86.0):
            B("iron", mf.beam((xx, f2 - 0.4, q * 27.0), (xx, f2 - 6.0, q * 20.2), 0.35, 0.35), BLACK)
        beacon((78.5, f2 + 2.2, q * 27.4), 0.34, 90, 28, 2.2); lamp((82.5, f2 - 1.6, q * 25), COLD, 120, 26)
        lamp((93, 28.4, q * 13.8), SODIUM, 130, 20); glow(mf.box(3.0, 0.2, 0.4).move(93, 29.3, q * 13.8), SODIUM); crate_stack(103, DK, q * 17.6, 10, 3, 110 + q); crate_stack(105, DK, q * 10.0, 40, 2, 113 + q)
    for x in (83, 93, 103):                                                  # the way through: lamps in the vault
        glow(mf.box(0.4, 0.2, 5.0).move(x, 29.3, 0), SODIUM); lamp((x, 27.8, 0), SODIUM, 150, 24)
    # mess: a bar, tables, amber
    for x, z in ((86, 0), (100, 0), (93, -11), (86, 10.5)):
        hang_lamp(x, 33.6, z, AMBER, 52, 35.6, 0.6, 20)
    B("ply", mf.box(1.2, 1.15, 12.0).move(103.5, f1, -2.0), (0.62, 0.34, 0.20), "box"); B("iron", mf.box(1.5, 0.1, 12.4).move(103.5, f1 + 1.15, -2.0), BONE)
    for (x, z) in ((84, -5), (89, 4.5), (95.5, 5.5), (84.5, -13)):
        spool(x, f1, z, 1.1); [B("iron", mf.cylinder(0.3, 0.55, 7).move(x + 1.8 * math.cos(a), f1, z + 1.8 * math.sin(a)), REDLEAD) for a in (0.4, 2.4, 4.4)]
    poster_wall((97.5, 32.4, -19.55), (0, 0, 1), ["p_fish", "p_moon", "p_diver"], 2.2, 61); mural(3, (107.5, 33.0, 11.0), (-1, 0, 0), 5.0, 5.0, 2)
    # bridge: ice light, a wheel, a desk along the windows, lock three
    ice = "#8fe6ff"
    for z in (-12, 0, 12):
        neon([(84, 41.3, z), (102, 41.3, z)], ice, 0.10); lamp((92, 40.6, z), ice, 190, 24)
    B("iron", mf.box(1.4, 1.0, 26.0).move(80.0, f2, 0), (0.24, 0.32, 0.34), "box")
    for k in range(12):
        z = -12.0 + 2.2 * k; glow(mf.box(0.05, 0.42, 1.3 if k % 3 else 0.8).transform(at(80.75, f2 + 0.42, z)), [ice, AMBER, PLANKTON, ice][k % 4])
    B("iron", ring_xy(mf.torus(1.5, 0.12, 16, 4)).transform(frame((84.6, f2 + 1.75, 0), (-1, 0, 0))), BRASS); M = frame((84.6, f2 + 1.75, 0), (-1, 0, 0)); B("iron", mf.box(0.5, 1.6, 0.5).move(84.9, f2, 0), BLACK, "box")
    for k in range(4):
        a = math.pi * k / 4; bar(M, (-1.9 * math.cos(a), -1.9 * math.sin(a), 0), (1.9 * math.cos(a), 1.9 * math.sin(a), 0), 0.06, BRASS)
    pier_lock(96.0, f2 + 1.4, 0.0, 270, ice)
    # roof: radar mast, scoreboard frame, warning lamps
    lattice(upright((103, 0, 0), np.linspace(rf, rf + 16, 6), np.linspace(1.6, 0.6, 6)), 3, 0.16, 0.08, BONEP, 0.0); s.box_collider((103, rf + 8, 0), (1.8, 16, 1.8), name="metal_mast"); beacon((103, rf + 17.2, 0), 0.7, 260, 46, 1.4); B("iron", mf.box(0.5, 0.9, 9.0).move(103, rf + 12.4, 0), BONEP); B("iron", mf.box(0.4, 0.7, 6.0).transform(at(103, rf + 9.4, 0, 60)), REDLEAD)
    for (x, z) in ((79, -19), (79, 19), (107, -19), (107, 19)):
        beacon((x, rf + 1.4, z), 0.3, 40, 18, 1.4)
    decal((77.3, 45.6, 0.0), (1, 0, 0), 4.6, "skull", off=0.5); dish(at(98, rf + 1.6, -13, 200, 50), 3.4, 0.24, 2, 12, BONEP, DIM); B("iron", mf.box(1.0, 1.9, 1.0).move(98, rf, -13), BLACK, "box")
    for q in (-1, 1):                                                        # lifeboats in their davits
        for x in (89.0, 99.0):
            M = at(x, 24.0, q * 23.6); m = turn([(0.0, -1.0), (0.62, -0.78), (1.0, -0.2), (0.96, 0.35), (0.55, 0.85), (0.0, 1.0)], 10).scale(4.2, 1.7, 1.6); B("paint", m.transform(M), (0.95, 0.34, 0.08), "bbox"); B("iron", mf.box(8.0, 0.25, 3.5).transform(M), BONE)
            for e in (-2.6, 2.6):
                B("iron", mf.tube([(x + e, DK, q * 21.4), (x + e, 27.0, q * 21.6), (x + e, 28.6, q * 23.6)], 0.17, 4), YELLOW); bar(np.eye(4), (x + e, 28.6, q * 23.6), (x + e, 25.0, q * 23.6), 0.04, BLACK)


def build_funnels():
    for q in (-1, 1):
        x, z = 118.0, q * 12.5; B("hull", turn([(3.9, DK), (3.6, 30.0), (3.4, 40.0), (3.8, 41.2), (3.3, 43.2), (2.6, 43.2)], 14).move(x, 0, z), (0.24, 0.25, 0.27)); B("iron", turn([(3.72, 32.5), (3.56, 37.0)], 14).move(x, 0, z), REDLEAD if q > 0 else (0.98, 0.70, 0.12)); s.box_collider((x, 30.5, z), (5.6, 25.4, 5.6), name="metal_funnel"); s.box_collider((x, 30.5, z), (5.6, 25.2, 5.6), yaw=45, name="metal_funnel")
        glow(mf.disc(2.6, 12).move(x, 42.6, z), (1.0, 0.45, 0.10)); lamp((x, 45.4, z), FIRE, 260, 30); halo((x, 44.0, z), 5.5, FIRE, 0.30); decal((x + (0), 34.7, z + q * 3.75), (0, 0, q), 4.2, "skull" if q > 0 else "crown", off=0.10)
        r = np.random.default_rng(130 + q)
        for k in range(10):
            a = r.uniform(0, 6.28); e = r.uniform(0.4, 2.0); glow(octa((x + e * math.cos(a), 44 + 7 * r.random(), z + e * math.sin(a)), 0.13), "#ffb04a")


def build_helipad():
    x, y, R = 146.0, 22.2, 13.0; poly = [(R * math.cos(t), R * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 21)[:-1]]; h = 7.6; m = mf.prism(poly, 0.5, holes=[[(-h, -h), (h, -h), (h, h), (-h, h)]], y0=-0.5).move(x, y, 0); shell("deck", m, (0.52, 0.56, 0.56)); B("iron", mf.box(2 * h + 0.1, 0.06, 2 * h + 0.1).move(x, y - 0.5, 0), (0.40, 0.42, 0.42)); floor_mural(2, x, y, 0, 2 * h, 2 * h, 1, 4)
    for a in range(5):
        s.box_collider((x, y - 0.25, 0), (2 * R * math.cos(math.pi / 10 * a + 0.08) if a else 2 * R - 0.6, 0.5, 2 * R * math.sin(math.pi / 10 * a + 0.08) if a else 4.4), name="metal_pad")
    for k in range(10):
        a = 2 * math.pi * k / 10 + 0.15; c = np.array([x + (R - 0.3) * math.cos(a), y, (R - 0.3) * math.sin(a)]); glow(octa(c + [0, 0.18, 0], 0.24), [ACID, HOT][k % 2]); lamp(c + [0, 1.0, 0], [ACID, HOT][k % 2], 14, 10)
        if k % 2 == 0:
            B("iron", mf.beam((x + (R - 3) * math.cos(a), DK, (R - 3) * math.sin(a)), (x + (R - 1.4) * math.cos(a), y - 0.5, (R - 1.4) * math.sin(a)), 0.45, 0.45), STEEL, "box")
    lamp((x, y + 9, 0), COLD, 260, 26, (x, y, 0), 60); stair((130.5, DK, 0), (133.6, y, 0), 3.4)


def build_deck_things():
    """Pipe racks to run on, winches, vents, a fallen crate field: cover on the deck."""
    for (x0, x1, z) in ((-10.0, 74.0, 13.2), (-54.0, 32.0, -13.2)):          # racks three meters up: under them is free
        for k, x in enumerate(np.arange(x0 + 1, x1, 10.4)):
            for q in (-1.5, 1.5):
                B("iron", mf.box(0.35, 3.0, 0.35).move(x, DK, z + q), YELLOW)
            B("iron", mf.box(0.4, 0.4, 3.8).move(x, DK + 2.8, z), YELLOW); s.box_collider((x, DK + 1.5, z), (0.5, 3.0, 3.4), name="metal_rack")
        for zz, r_, c in ((-1.15, 0.46, REDLEAD), (0.0, 0.56, BONE), (1.15, 0.42, VERDI)):
            B("iron", mf.cylinder(r_, x1 - x0, 7).rotate(z=-90).move(x0, DK + 3.2 + r_, z + zz), c)
        s.box_collider(((x0 + x1) / 2, DK + 3.75, z), (x1 - x0, 1.1, 3.2), name="metal_pipes")
        for x in (x0 + 16, x1 - 18):
            B("iron", ring_xy(mf.torus(0.8, 0.12, 10, 4)).move(x, DK + 5.2, z), (0.95, 0.72, 0.10)); bar(np.eye(4), (x, DK + 4, z), (x, DK + 5.2, z), 0.1, STEEL)
    for k, (x, z) in enumerate(((-46, 16), (-54, -20), (-6, 17.5), (30, 3), (63, -17), (34, 18.5), (-8, -18.5), (62, 4))):
        if k % 2:
            horn((x, DK + 1.6, z), (0.2, 0.25, 1 if z > 0 else -1), 2.0, 1.2, (0.94, 0.42, 0.12)); B("iron", mf.cylinder(0.62, 2.2, 8).move(x, DK, z), BONE, "box")
        else:
            M = at(x, DK, z, 90 * (k % 4 // 2)); bx("iron", M, 3.4, 0.4, 2.0, 0, 0, 0, BLACK, "box"); B("iron", mf.cylinder(0.85, 2.6, 9).rotate(z=-90).move(-1.3, 1.2, 0).transform(M), RUSTY); s.box_collider((x, DK + 1.2, z), (2.4, 1.7, 2.4), name="metal_winch")
            for e in (-1.35, 1.35):
                B("iron", mf.cylinder(1.25, 0.14, 10).rotate(z=-90).move(e, 1.25, 0).transform(M), VERDI)
    container(-3.5, DK, -18.8, 90, (0.62, 0.20, 0.12)); container(30.5, DK, -5.0, 0, (0.16, 0.36, 0.38)); container(66.0, DK, 12.0 - 20.0, 90, (0.72, 0.50, 0.12))
    for (x0, x1, z0, z1) in HATCH[1:4]:                                       # hatch lids thrown open like wings
        for q in (-1, 1):
            if abs(x0 - 40) < 1 and q < 0:
                continue
            M = at((x0 + x1) / 2, DK + 0.3, q * (z1 + 0.9), 0, -q * 62, 0); w = x1 - x0 - 1.0; bx("hull", M, w, 0.35, 5.0, 0, 0, q * 2.5, SIDE, "box")
            for e in (-0.3, 0.0, 0.3):
                bx("iron", M, 0.35, 0.3, 5.0, e * w, 0.35, q * 2.5, RUSTY)
    for (x, z, c) in ((-44, -19, SODIUM), (-2, 21, SODIUM), (34, -21, SODIUM), (62, 21, SODIUM), (-52, 19, SODIUM), (128, 16, COLD), (128, -16, COLD)):       # lamp posts
        bar(np.eye(4), (x, DK, z), (x, DK + 6.4, z), 0.12, BLACK); bulb((x, DK + 6.6, z), color=c, r=0.34); halo((x, DK + 6.6, z), 2.2, c, 0.28); lamp((x, DK + 6.2, z), c, 130, 26); s.box_collider((x, DK + 3.2, z), (0.3, 6.4, 0.3), name="metal_post")
    string_lights((-57, 38.5, 18), (77.6, 40.5, 12), 5.0, AMBER, 5.0, 0.22, [AMBER, MAGENTA, CYAN]); string_lights((-57, 38.5, -18), (77.6, 40.5, -12), 5.0, AMBER, 5.0, 0.22, [CYAN, AMBER, MAGENTA])


def build_gangways():
    for (x, q) in LV:
        plank((x, HF, q * 24.4), (x, LEDGE, q * (DW + 0.4)), 3.6, "deck", RAW, 0.35, "lr", YELLOW, AMBER)
        for z in (34.0, 46.0):
            for e in (-1.6, 1.6):
                B("iron", mf.beam((x + e * 1.5, DF, q * z), (x + e, HF - 0.4, q * z), 0.35, 0.35), STEEL)
            B("iron", mf.beam((x - 2.0, DF + 5, q * z), (x + 2.0, DF + 5, q * z), 0.25, 0.25), STEEL); s.box_collider((x, (DF + HF) / 2, q * z), (3.6, HF - DF - 0.6, 0.4), name="metal_trestle")
        lamp((x + 3, HF + 3.0, q * 40), AMBER, 90, 24)
    for (x, q) in SLOPED:
        plank((x, 0.05, q * 68.4), (x, DK + 0.05, q * 23.9), 3.4, "deck", RAW, 0.4, "lr", YELLOW, CYAN)
        for z, h in ((58.2, 4.0),):
            for e in (-1.6, 1.6):
                B("iron", mf.box(0.4, h - 0.3, 0.4).move(x + e, 0.1, q * (z + 1.6)), STEEL)
        lamp((x + 3, 12.0, q * 42), CYAN, 110, 26)


# =============================================================================================== the two cranes
def crane_feet(x, spread, color):
    for q in (-1, 1):
        for e in (-spread, spread):
            B("iron", mf.box(4.6, 1.5, 2.2).move(x + e, 0.5, q * (RAIL + 1.6)), color, "box")
            for w in (-1.4, 1.4):
                B("iron", mf.cylinder(0.62, 2.6, 8).rotate(x=90).move(x + e + w, 0.66, q * (RAIL + 1.6) - 1.3), BLACK)


def build_crane1():
    """Crane one: yellow box girders; it holds a ship's propeller in front of the open bow, in the middle of the moon."""
    x, zl = C1, RAIL + 1.6; Y = (0.96, 0.62, 0.10); y0, y1 = G1; crane_feet(x, 9.0, Y)
    for q in (-1, 1):
        for e in (-1, 1):
            B("iron", mf.beam((x + e * 9.0, 1.8, q * zl), (x + e * 3.4, y0, q * zl), 1.9, 2.2), Y, "box")
            for k in range(8):
                y = 5 + 6.4 * k; xx = x + e * (9.0 - 5.6 * (y - 1.8) / (y0 - 1.8)); B("iron", mf.box(2.1, 1.1, 2.36).move(xx, y, q * zl), BLACK) if k % 2 == 0 else None
        for y in (13.0, 28.0, 43.0):
            w = 9.0 - 5.6 * (y - 1.8) / (y0 - 1.8); B("iron", mf.box(2 * w, 1.0, 1.0).move(x, y, q * zl), Y, "box"); w2 = 9.0 - 5.6 * (y + 15 - 1.8) / (y0 - 1.8); B("iron", mf.beam((x - w, y, q * zl), (x + w2, min(y + 15, y0), q * zl), 0.4, 0.4), BLACK); B("iron", mf.beam((x + w, y, q * zl), (x - w2, min(y + 15, y0), q * zl), 0.4, 0.4), BLACK)
        beacon((x, y1 + 2.4, q * 77), 0.6, 200, 40, 2.4)
    for e in (-1, 1):
        B("iron", mf.box(2.2, y1 - y0, 156).move(x + e * 4.1, y0, 0), Y, "box")
        for z in np.arange(-72, 73, 12.0):
            B("iron", mf.box(0.24, y1 - y0 - 0.6, 0.5).move(x + e * 5.3, y0 + 0.3, z), (0.70, 0.42, 0.08))
    wall("grate", "y", y1 - 0.02, 1, x - 3.0, x + 3.0, -78, 78, 12.0, 6.0, tint=CREAM); s.box_collider((x, y1 - 0.2, 0), (6.4, 0.4, 156), name="metal_grate")
    for e in (-1, 1):
        for k, z in enumerate(np.arange(-78, 78, 13.0)):
            bar(np.eye(4), (x + e * 5.1, y1, z), (x + e * 5.1, y1 + 1.1, z), 0.06, BLACK)
            if k % 4 != 1:
                for h in (0.55, 1.08):
                    bar(np.eye(4), (x + e * 5.1, y1 + h, z), (x + e * 5.1, y1 + h, z + 13), 0.05, BLACK)
                s.box_collider((x + e * 5.1, y1 + 0.55, z + 6.5), (0.12, 1.1, 13.0), name="metal_rail")
    B("iron", mf.box(5.0, 4.2, 9.0).move(x, y1 + 0.1, 0), (0.30, 0.33, 0.35), "box"); B("roof", mf.box(5.8, 0.25, 10.0).move(x, y1 + 4.3, 0), REDLEAD)
    for z in (-3.2, 3.2):
        glow(mf.box(0.08, 1.2, 1.6).move(x - 2.55, y1 + 1.6, z), AMBER); glow(mf.box(0.08, 1.2, 1.6).move(x + 2.55, y1 + 1.6, z), AMBER)
    lamp((x - 5, y1 + 3, 0), AMBER, 60, 16); lamp((x + 5, y1 + 3, 0), AMBER, 60, 16)
    B("paint", mf.box(6.4, 4.4, 5.0).move(x, y0 - 4.6, 31.0), Y, "box"); glow(mf.box(6.5, 1.7, 4.0).move(x, y0 - 3.4, 31.0), (1.0, 0.80, 0.42)); lamp((x, y0 - 5.6, 27), AMBER, 90, 22)
    # the load: hook block, slings, propeller
    hub = np.array([x, 36.5, 0.0]); hook = np.array([x, 52.0, 0.0])
    for (a, b) in ((-1.3, -1.3), (1.3, -1.3), (-1.3, 1.3), (1.3, 1.3)):
        bar(np.eye(4), (x + a, y0, b), (x + a * 0.8, hook[1] + 1.4, b * 0.8), 0.09, BLACK)
    B("iron", mf.box(2.6, 2.8, 2.6).move(x, hook[1] - 1.2, 0), (0.90, 0.20, 0.10), "box"); B("iron", ring_xy(mf.torus(0.9, 0.26, 10, 5)).rotate(y=90).move(x, hook[1] - 2.0, 0), BLACK)
    for q in (-1, 1):
        big_chain((x, hook[1] - 1.8, q * 0.4), (x + 0.2, hub[1] + 1.2, q * 2.4), 0.55, 11)
    propeller(frame(hub, (-1, 0, 0)), 10.5, 5, (0.86, 0.55, 0.22), 0.55); lamp(hub + [-20, -13, 0], COLD, 330, 46, hub, 60); lamp(hub + [9, -9, 0], ORANGE, 260, 30)
    for q in (-1, 1):                                                        # floods under the girder light the bow
        work_light((x + 2, y0 - 0.6, q * 14), (BOW, 14, q * 6), COLD, 1500, 74, 40, 24, 1.8); work_light((x + 2, y0 - 0.6, q * 48), (-172, 2, q * 34), COLD, 1300, 74, 40, 0, 1.8); ring_light((x, 47.5, q * 36.0), (1, 0, 0), 7.6, [CYAN, ORANGE][q > 0]); [bar(np.eye(4), (x, 55.2, q * 36 + e), (x, y0, q * 36 + e), 0.05, BLACK) for e in (-1.5, 1.5)]


def build_crane2():
    """Crane two: a red and white lattice; a dead engine swings over the open hatches."""
    x, zl = C2, RAIL + 1.6; y0, y1 = G2; rw = lambda i: (0.86, 0.13, 0.10) if i % 2 else (0.95, 0.92, 0.86); h = (y1 - y0) / 2                                        # noqa: E731
    nodes = [((x, y0 + h, z), h * math.sqrt(2), (1, 0, 0), (0, 1, 0)) for z in np.linspace(-84, 84, 19)]; lattice(nodes, 4, 0.34, 0.15, rw); crane_feet(x, 5.0, (0.86, 0.13, 0.10))
    for q in (-1, 1):
        lattice(upright((x, 0, q * zl), np.linspace(1.6, y0, 11), np.linspace(7.0, 5.4, 11)), 4, 0.36, 0.15, rw)
        for e in (-1, 1):
            for g in (-1, 1):
                t0, t1 = 7.0 * 0.7071, 5.4 * 0.7071; a, b = np.array([x + e * t0, 1.6, q * zl + g * t0]), np.array([x + e * t1, y0, q * zl + g * t1]); s.box_collider((a + b) / 2, (0.8, float(np.linalg.norm(b - a)), 0.8), rotation=look_rotation(unit(b - a), (1, 0, 0)) @ rot_x(90)[:3, :3], name="metal_leg")
        beacon((x, y1 + 2.4, q * 82), 0.6, 200, 40, 2.4)
        for y in (24.0, 48.0):                                               # landings in the legs
            B("grate", mf.box(8.0, 0.05, 8.0).move(x, y, q * zl), CREAM); s.box_collider((x, y - 0.1, q * zl), (8.0, 0.24, 8.0), name="metal_grate"); lamp((x, y + 3, q * zl), [COLD, SODIUM][q > 0], 60, 16)
    for e in (-1, 1):
        for y in (y0, y1):
            s.box_collider((x + e * h, y, 0), (0.8, 0.8, 168), name="metal_girder")
    wall("grate", "y", y1 + 0.42, 1, x - 3.6, x + 3.6, -84, 84, 12.0, 7.2, tint=CREAM); s.box_collider((x, y1 + 0.22, 0), (8.0, 0.4, 168), name="metal_grate")
    for e in (-1, 1):
        for k, z in enumerate(np.arange(-84, 84, 14.0)):
            bar(np.eye(4), (x + e * 3.8, y1 + 0.4, z), (x + e * 3.8, y1 + 1.5, z), 0.06, BLACK)
            if k % 4 != 2:
                for g in (0.95, 1.48):
                    bar(np.eye(4), (x + e * 3.8, y1 + g, z), (x + e * 3.8, y1 + g, z + 14), 0.05, BLACK)
                s.box_collider((x + e * 3.8, y1 + 0.95, z + 7), (0.12, 1.1, 14.0), name="metal_rail")
    B("iron", mf.box(8.6, 3.6, 7.0).move(x, y0 - 3.7, 0), (0.20, 0.22, 0.24), "box"); glow(mf.box(8.7, 0.9, 5.0).move(x, y0 - 2.4, 0), "#8fe6ff"); lamp((x, y0 - 5, 0), "#8fe6ff", 160, 30)
    E = np.array([x, 42.0, 0.0])
    for (a, b) in ((-1.2, -1.2), (1.2, -1.2), (-1.2, 1.2), (1.2, 1.2)):
        bar(np.eye(4), (x + a, y0 - 3.6, b), (x + a * 0.8, 58.0, b * 0.8), 0.09, BLACK)
    B("iron", mf.box(2.6, 2.8, 2.6).move(x, 55.4, 0), YELLOW, "box")
    for a in (-1, 1):
        for b in (-1, 1):
            bar(np.eye(4), (x, 55.4, 0), (x + a * 1.8, E[1] + 3.4, b * 4.2), 0.10, BLACK)
    M = at(*E, 90, 6, 4); bx("paint", M, 4.2, 4.0, 11.0, 0, -2.4, 0, (0.16, 0.34, 0.34), "box"); bx("iron", M, 3.0, 1.8, 9.6, 0, -4.1, 0, BLACK, "box"); B("iron", mf.cylinder(2.5, 0.7, 14).rotate(x=90).move(0, -0.8, 5.6).transform(M), STEEL)
    for q in (-1, 1):
        H = M @ translate(q * 1.5, 1.2, 0) @ rot_z(-q * 40); bx("paint", H, 2.9, 2.9, 10.4, 0, 0, 0, (0.62, 0.14, 0.10), "box")
        for k in range(4):
            B("iron", mf.cylinder(0.62, 0.7, 8).move(0, 2.9, -3.9 + 2.6 * k).transform(H), BRASS); B("iron", mf.tube([(q * 1.4, 1.2, -3.9 + 2.6 * k), (q * 3.0, 0.8, -3.9 + 2.6 * k), (q * 3.6, -2.0, -3.5 + 2.6 * k)], 0.34, 6, caps=False).transform(H), BONE); glow(octa(on(H, (q * 3.62, -2.3, -3.5 + 2.6 * k)), 0.36, 0.6), ORANGE)
    lamp(E + [0, -9, 0], ORANGE, 380, 34); lamp(E + [-12, 4, 9], ORANGE, 200, 28); lamp(E + [12, 4, -9], ORANGE, 200, 28)
    for q in (-1, 1):
        ring_light((x, 58.0, q * 36.0), (1, 0, 0), 8.4, [ORANGE, CYAN][q > 0]); [bar(np.eye(4), (x, 66.6, q * 36 + e), (x, y0, q * 36 + e), 0.05, BLACK) for e in (-1.5, 1.5)]; work_light((x - 3, y0 - 0.4, q * 18), (-6, DK, q * 8), COLD, 900, 72, 40, 0, 1.6); work_light((x + 3, y0 - 0.4, q * 30), (60, 10, q * 24), COLD, 1100, 78, 40, 0, 1.6)


# =============================================================================================== the yards on both quays, the shed, the far shore
SCRAPC = [(1.0, 0.62, 0.46), (0.62, 0.78, 0.80), (0.95, 0.80, 0.48), (0.74, 0.74, 0.76), (0.86, 0.44, 0.34), (0.60, 0.70, 0.52)]


def cube(x, y, z, yaw=0.0, k=0, w=6.2, h=1.7, d=2.3):
    """Pressed cars, a bale and a half long."""
    m = mf.box(w, h, d).transform(at(x, y, z, yaw)); B("scrap", m, np.array(SCRAPC[k % 6]), "bbox" if abs(yaw % 90) < 0.1 else "box")


def cube_wall(x, z, yaw, n, hs, seed=0):
    """A stacked row of pressed cars, uneven on top."""
    r = np.random.default_rng(seed); M = at(x, 0, z, yaw); n = max(2, int(round(n * 0.72)))
    for i in range(n):
        for j in range(hs[i % len(hs)]):
            p = on(M, ((i - (n - 1) / 2) * 6.4 + r.uniform(-0.12, 0.12), 1.7 * j, r.uniform(-0.25, 0.25))); cube(*p, yaw, int(r.integers(6)))


def heap(x, z, R, h, seed=0, mat="scrap", tint=(0.80, 0.70, 0.62)):
    """A heap of loose scrap with things sticking out of it."""
    r = np.random.default_rng(seed); m = mf.icosphere(1.0, 2); m = m.select(m.P[m.I].mean(1)[:, 1] > -0.02); p = m.P.astype(float); n = nz.fbm3(p[:, 0] * 2.2 + seed, p[:, 1] * 2.2, p[:, 2] * 2.2, 3, seed=seed); m.P[:] = np.float32(p * (1 + 0.55 * n)[:, None] * [R, h, R]); m.UV[:] = m.P[:, [0, 2]]; m.recompute_normals(False); m.P[:, 1] = np.where(p[:, 1] < 0.05, -0.2, m.P[:, 1]); B(mat, m.move(x, 0, z), tint, "mesh")
    for k in range(5):
        a = r.uniform(0, 6.28); e = r.uniform(0.3, 0.7); q = np.array([x + e * R * math.cos(a), h * (1 - e ** 2) * 0.7, z + e * R * math.sin(a)]); d = unit([r.uniform(-1, 1), r.uniform(0.6, 1.6), r.uniform(-1, 1)]); B("iron", mf.beam(tuple(q - d), tuple(q + d * r.uniform(1.6, 3.6)), 0.35, 0.22), [RUSTY, STEEL, YELLOW][k % 3])


def hut(x, z, yaw, w, d, h, color, tint, sgn=None, mat="roof"):
    """A yard hut with two ways in, a pitched iron roof and one color of light. Returns its frame (door on +z)."""
    M = at(x, 0, z, yaw); t = 0.25
    for (cx, cz, ww, dd) in ((-w / 2, 0, t, d), (w / 2, 0, t, d), (-w / 4 - 0.9, d / 2, w / 2 - 1.8, t), (w / 4 + 0.9, d / 2, w / 2 - 1.8, t), (-w / 4 - 0.9, -d / 2, w / 2 - 1.8, t), (w / 4 + 0.9, -d / 2, w / 2 - 1.8, t)):
        bx(mat, M, ww, h, dd, cx, 0, cz, tint, "box")
    for q in (-1, 1):
        bx(mat, M, 3.6, h - 3.2, t, 0, 3.2, q * d / 2, tint, "box"); bx("iron", M, 3.9, 0.25, 0.5, 0, 3.0, q * d / 2, YELLOW); halo(on(M, (0, 3.7, q * (d / 2 + 0.7))), 1.2, color, 0.25); glow(octa(on(M, (0, 3.7, q * (d / 2 + 0.4))), 0.24), color); lamp(on(M, (0, 3.6, q * (d / 2 + 1.2))), color, 40, 15)
        rf = mf.box(w + 1.0, 0.2, math.hypot(d / 2 + 0.6, 1.8)).transform(M @ translate(0, h + 0.8, q * (d / 4 + 0.15)) @ rot_x(q * math.degrees(math.atan2(1.8, d / 2 + 0.6)))); B("roof", rf, np.array(tint) * 0.8, "box")
        g = mf.Mesh(np.array([(q * w / 2, h, -d / 2), (q * w / 2, h, d / 2), (q * w / 2, h + 1.7, 0)]), np.array([[0, 1, 2]]), None, np.array([[0, 0], [d, 0], [d / 2, 1.7]])); g = g.transform(M); B(mat, mf.concat([g, g.copy().flip()]), tint)
    bx("deck", M, w - 0.3, 0.12, d - 0.3, 0, 0, 0, RAW, "box"); lamp(on(M, (0, h - 0.6, 0)), color, 70, 15); glow(mf.box(2.6, 0.14, 0.3).move(0, h - 0.25, 0).transform(M), color)
    return M


def ship_ribs(x0, x1, z, n, hw, h, y0=0.0, tint=RUSTY, plates=3, seed=0):
    """The ribs of a smaller ship, standing open like a whale on the beach: fly through."""
    r = np.random.default_rng(seed); xs = np.linspace(x0, x1, n)
    for k, x in enumerate(xs):
        u = abs(2 * k / (n - 1) - 0.9); f = 1 - 0.40 * u ** 3; t = np.linspace(0, 1, 9)
        for q in (-1, 1):
            hh = h * (1.0 if r.random() > 0.25 else r.uniform(0.55, 0.8)); P_ = [(x, y0 + hh * a ** 1.5 * (0.9 + 0.1 * f), z + q * hw * f * (math.sin(a * math.pi * 0.62) ** 0.7)) for a in t]; m = mf.sweep([(-0.45, -0.22), (0.45, -0.22), (0.45, 0.22), (-0.45, 0.22)], P_, smooth=True); B("iron", m, tint)
            for a, b in zip(P_[1:-1:2], P_[3::2]):
                a, b = np.array(a), np.array(b); s.box_collider((a + b) / 2, (0.6, 0.6, float(np.linalg.norm(b - a))), rotation=look_rotation(unit(b - a), (1, 0, 0)), name="metal_rib")
    B("iron", mf.box(x1 - x0 + 5, 0.9, 1.3).move((x0 + x1) / 2, y0, z), tint, "box")
    for k in range(plates):
        i = int(r.integers(1, n - 2)); q = -1 if k % 2 else 1; a = 0.42; b = 0.7
        c = [(xs[i], y0 + h * a ** 1.5, z + q * hw * math.sin(a * math.pi * 0.62) ** 0.7), (xs[i + 1], y0 + h * a ** 1.5, z + q * hw * math.sin(a * math.pi * 0.62) ** 0.7), (xs[i + 1], y0 + h * b ** 1.5, z + q * hw * math.sin(b * math.pi * 0.62) ** 0.7), (xs[i], y0 + h * b ** 1.5, z + q * hw * math.sin(b * math.pi * 0.62) ** 0.7)]; m = mf.quad(*c); m2 = m.copy(); m2.flip(); B("hull", mf.concat([m, m2]), BOTTOM, "mesh")


def build_north():
    """The scrap yard: alleys of pressed cars, a press like a portal, a magnet crane, the ribs of a trawler."""
    for q, (x, z, yaw, n, hs, sd) in enumerate(((-196, 84, 0, 5, (3, 4, 2), 1), (-164, 112, 90, 4, (2, 3, 4), 2), (-112, 118, 0, 6, (4, 3, 5, 2), 3), (-92, 86, 90, 3, (3, 2), 4), (-20, 84, 0, 5, (4, 2, 3), 5), (4, 116, 0, 5, (5, 4, 3), 6), (72, 84, 0, 4, (2, 4), 7), (78, 118, 90, 3, (4, 5), 8), (184, 86, 90, 3, (3, 4), 9), (216, 116, 0, 5, (4, 3, 2), 10), (-222, 118, 0, 4, (2, 4), 11), (172, 119, 0, 4, (3, 5), 12))):
        cube_wall(x, z, yaw, n, hs, 200 + sd)
    for (x, z, R, h, sd) in ((-40, 118, 10, 8.5, 1), (-140, 100, 7, 5.0, 2), (60, 100, 6, 4.4, 3), (-66, 90, 6.5, 4.6, 4), (206, 88, 8, 6.0, 5)):
        heap(x, z, R, h, 220 + sd)
    for (x, z, c, yaw) in ((-232, 96, SODIUM, 0), (-178, 104, SODIUM, 90), (-116, 100, SODIUM, 180), (-84, 104, SODIUM, 0), (-26, 104, SODIUM, 0), (12, 90, SODIUM, 0), (62, 116, SODIUM, 180), (86, 86, SODIUM, 0), (172, 104, SODIUM, 90), (196, 124, SODIUM, 180), (232, 92, SODIUM, 0), (-66, 82, SODIUM, 0)):
        lamp_post(x, z, c, yaw=yaw)
    # the press: a gate with a plate that hangs over you
    x, z = 34.0, 101.0; Y = (0.94, 0.60, 0.10)
    for q in (-1, 1):
        B("iron", mf.box(6.0, 24.0, 4.4).move(x, 0, z + q * 14.0), Y, "box"); B("iron", mf.box(7.0, 2.0, 5.4).move(x, 0, z + q * 14.0), BLACK, "box"); B("iron", mf.cylinder(1.0, 17, 10).move(x - 3.7, 4, z + q * 14.0), STEEL); hazard(at(x - 3.05, 2.4, z + q * 14.0, 270), 4.2, 1.6, 4, 0.02, BLACK); hazard(at(x + 3.05, 2.4, z + q * 14.0, 90), 4.2, 1.6, 4, 0.02, BLACK)
        glow(mf.box(0.2, 14.0, 0.2).move(x - 3.1, 6, z + q * 11.6), FIRE); glow(mf.box(0.2, 14.0, 0.2).move(x + 3.1, 6, z + q * 11.6), FIRE); lamp((x - 6, 9, z + q * 9), FIRE, 170, 26); lamp((x + 6, 9, z + q * 9), FIRE, 170, 26)
    B("iron", mf.box(6.6, 5.0, 33.0).move(x, 24.0, z), Y, "box"); B("iron", mf.box(5.4, 2.2, 21.0).move(x, 19.4, z), BLACK, "box"); mural(1, (x - 3.36, 26.5, z), (-1, 0, 0), 9.0, 4.8, 2); mural(0, (x + 3.36, 26.5, z), (1, 0, 0), 9.0, 4.8, 2); beacon((x, 30.8, z), 0.5, 160, 34, 1.8)
    # the magnet crane
    cx, cz = -64.0, 108.0
    for q in (-1, 1):
        B("iron", mf.box(8.0, 1.8, 1.8).move(cx, 0, cz + q * 2.8), BLACK, "box")
    B("paint", mf.box(6.2, 3.6, 5.0).move(cx, 1.8, cz), Y, "box"); glow(mf.box(0.1, 1.4, 2.4).move(cx + 3.12, 3.4, cz + 1.0), AMBER); a, b = np.array([cx + 2, 5.0, cz]), np.array([cx + 22, 27.0, cz - 5]); d = unit(b - a); u = unit(np.cross(d, [0, 1.0, 0])); v = np.cross(d, u); lattice([(a + (b - a) * t, 1.1 - 0.5 * t, u, v) for t in np.linspace(0, 1, 8)], 4, 0.16, 0.08, Y); s.box_collider((a + b) / 2, (1.4, 1.4, float(np.linalg.norm(b - a))), rotation=look_rotation(d), name="metal_boom")
    m_ = b + [0, -13.0, 0]; bar(np.eye(4), b, m_, 0.08, BLACK); B("iron", mf.cylinder(2.2, 1.0, 14).move(m_[0], m_[1] - 1.0, m_[2]), BLACK, "box"); glow(mf.torus(2.2, 0.12, 14, 3).move(m_[0], m_[1] - 0.5, m_[2]), CYAN); lamp(m_ - [0, 4, 0], CYAN, 90, 20); car(m_[0], m_[1] - 2.7, m_[2], 30, "sedan", 2, solid=True, pitch=8); beacon(b + [0, 0.8, 0], 0.35, 80, 26)
    ship_ribs(100, 156, 101, 9, 13.0, 19.0, seed=5); lamp((128, 6, 101), PLANKTON, 420, 40); lamp((106, 4, 101), PLANKTON, 160, 26); lamp((150, 4, 101), PLANKTON, 160, 26)
    for x in (108, 128, 148):
        glow(octa((x, 1.4, 101), 0.4), PLANKTON)
    # the anchor of the ship, and its chain
    A = at(-130, 0.2, 92, 30, -14, 0); an = [(-0.9, 1.5), (0.9, 1.5), (0.7, 14.0), (-0.7, 14.0)]; flat_poly("iron", an, None, -0.6, BONEP, 1.2, A)
    for q in (-1, 1):
        flat_poly("iron", [(0, 0), (q * 4.0, 1.6), (q * 6.2, 6.4), (q * 7.4, 5.4), (q * 7.0, 8.6), (q * 4.0, 7.2), (q * 5.0, 6.6), (q * 3.2, 3.4), (0, 2.6)][::q], None, -0.55, BONEP, 1.1, A)
    B("iron", mf.box(6.6, 0.8, 0.8).move(0, 11.6, 0).transform(A), BONEP); B("iron", ring_xy(mf.torus(1.2, 0.3, 12, 5)).move(0, 15.2, 0).transform(A), BONEP); solid(mf.box(1.6, 14, 1.2).transform(A)); solid(mf.box(12, 4, 1.2).move(0, 1.0, 0).transform(A)); big_chain(on(A, (0, 16.0, 0)), (-118, 0.5, 78), 0.8, 9)
    for (x, z, yaw, c, L) in ((-212, 98, 20, 0, 6.1), (-206, 102, 96, 1, 6.1), (-82, 124, 90, 2, 12.0), (30, 124, 90, 3, 6.1), (232, 78, 0, 4, 12.0), (110, 122, 90, 1, 12.0), (-240, 82, 0, 2, 6.1)):
        container(x, 0, z, yaw, [(0.62, 0.20, 0.12), (0.16, 0.36, 0.38), (0.72, 0.50, 0.12), (0.30, 0.34, 0.26), (0.46, 0.20, 0.32)][c], L)
    container(-206, 2.6, 101, 60, (0.72, 0.50, 0.12)); container(110, 2.6, 122, 90, (0.62, 0.20, 0.12), 6.1)
    r = np.random.default_rng(241)
    for (x, z, yaw, kind, p, burnt, lit) in ((-150, 80, 40, "hatch", 1, False, 1), (-34, 98, 110, "van", 3, True, 0), (16, 92, 70, "sedan", 0, False, 2), (88, 96, 10, "hatch", 2, True, 0), (166, 100, 200, "sedan", 4, True, 0), (194, 106, 130, "van", 1, False, 0), (-184, 98, 300, "sedan", 2, True, 0), (-8, 124.5, 88, "hatch", 3, True, 0)):
        car(x, 0, z, yaw, kind, p, burnt, lit)
    for k, (x, z) in enumerate(((-176, 94), (-104, 100), (-12, 100), (52, 88), (90, 108), (176, 94), (222, 98))):
        fire_drum(x, 0, z, 30 + k, 60, 1.3)
    M = hut(204, 106, 200, 13, 9, 4.6, SODIUM, (0.62, 0.40, 0.26)); M = hut(-196, 106, 160, 13, 9, 4.6, SODIUM, (0.36, 0.50, 0.46))
    for x in (-120, -60, 0, 60, 120):
        flood_tower(x + 6, 77, (x + 6, 4, 20), SODIUM, 15.0)
    for k in range(22):
        tires(r.uniform(-230, 230), 0, r.uniform(78, 126), 2 + k % 3) if k < 10 else bag(r.uniform(-230, 230), 0, r.uniform(78, 126), k)
    string_lights((-134, 14, 90), (-60, 16, 104), 4, AMBER, 4.0, 0.2, [AMBER, FIRE]); string_lights((37, 25, 101), (100, 18, 101), 5, AMBER, 4.0, 0.2, [AMBER, FIRE])


def build_south():
    """Plates, frames and half a section of a ship that was never built; the canteen, the winch house, the shed."""
    build_shed()
    for (x, z, c, yaw) in ((-226, -100, COLD, 0), (-168, -108, COLD, 90), (-90, -104, COLD, 0), (-36, -86, COLD, 180), (4, -112, SODIUM, 0), (32, -78, SODIUM, 0), (146, -118, SODIUM, 180), (182, -122, COLD, 0), (232, -106, COLD, 180), (100, -76, GOLD, 180)):
        lamp_post(x, z, c, yaw=yaw)
    ship_ribs(-150, -110, -104, 6, 15.0, 17.0, tint=(0.80, 0.24, 0.14), plates=4, seed=9); lamp((-130, 5, -104), COLD, 300, 36); sparks((-128, 5.6, -117.4), 5, 2.4, 20, 200); sparks((-142, 1.0, -92.6), 6, 2.0, 16, 120)
    for (x, z, yaw, n) in ((-60, -100, 0, 5), (-52, -116, 90, 4), (-20, -96, 0, 6), (-84, -122, 0, 3), (12, -118, 90, 5)):                                    # stacks of plate
        for k in range(n):
            B("hull", mf.box(9.0, 0.5, 4.2).transform(at(x + 0.3 * (k % 2), 0.55 * k, z, yaw + (k * 7 % 5) - 2)), [BOTTOM, SIDE, (0.6, 0.6, 0.6)][k % 3])
        s.box_collider((x, 0.275 * n, z), (9.4, 0.55 * n, 4.6), yaw=yaw, name="metal_plates")
    for (x, z, yaw) in ((-30, -112, 20), (-96, -92, -15)):                    # a bulkhead section on its feet, with a hole to fly through
        M = at(x, 0, z, yaw); sec = [(-9, 0.3), (9, 0.3), (9, 12.5), (-9, 12.5)]; hole = [(5.4 * math.cos(t), 6.4 + 5.2 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 15)[:-1]]; m = mf.extrude_xy(sec, 0.6, holes=[hole], z0=-0.3); B("inner", m.transform(M), INNER, "mesh"); ring = ring_xy(mf.torus(1.0, 0.03, 16, 4)).scale(5.5, 5.3, 6.0).move(0, 6.4, 0); B("iron", ring.transform(M), YELLOW)
        for q in (-1, 1):
            B("ply", mf.beam(on(M, (q * 7, 0, 5.0)), on(M, (q * 7, 9.0, 0.3)), 0.5, 0.5), (0.80, 0.62, 0.42), "box"); B("ply", mf.beam(on(M, (q * 7, 0, -5.0)), on(M, (q * 7, 9.0, -0.3)), 0.5, 0.5), (0.80, 0.62, 0.42), "box")
        lamp(on(M, (0, 3, 6)), COLD, 110, 22); lamp(on(M, (0, 3, -6)), COLD, 110, 22)
    M = hut(-200, -104, 20, 15, 10, 4.8, AMBER, (0.66, 0.30, 0.18)); lamp(on(M, (0, 3, 0)), AMBER, 60, 14); M = hut(206, -108, 340, 14, 9, 4.6, AMBER, (0.42, 0.44, 0.50))
    for (x, z, yaw, c, L) in ((-224, -92, 0, 1, 12.0), (-176, -120, 90, 0, 6.1), (-160, -84, 90, 2, 6.1), (236, -92, 0, 3, 6.1), (228, -120, 90, 0, 6.1), (22, -88, 0, 1, 6.1), (30, -124, 90, 2, 6.1), (142, -124, 90, 4, 6.1), (156, -124, 90, 1, 6.1)):
        container(x, 0, z, yaw, [(0.62, 0.20, 0.12), (0.16, 0.36, 0.38), (0.72, 0.50, 0.12), (0.30, 0.34, 0.26), (0.46, 0.20, 0.32)][c], L)
    container(-176, 2.6, -120, 76, (0.72, 0.50, 0.12)); container(-224, 2.6, -93, 0, (0.62, 0.20, 0.12), 6.1)
    for (x, z, yaw, kind, p, burnt, lit) in ((-176, -100, 130, "van", 0, False, 2), (-72, -88, 250, "sedan", 4, True, 0), (168, -122, 80, "hatch", 1, False, 0), (190, -90, 20, "sedan", 3, True, 0), (6, -100, 200, "hatch", 0, True, 0)):
        car(x, 0, z, yaw, kind, p, burnt, lit)
    for k, (x, z) in enumerate(((-212, -88), (-104, -118), (-44, -90), (24, -104), (142, -104), (194, -122), (232, -104))):
        fire_drum(x, 0, z, 50 + k, 60, 1.3)
    for x in (-120, -60, 0, 60, 120):
        flood_tower(x - 8 if x != 120 else 132, -80.0, (x - 8, 4, -20), COLD, 15.0)
    B("iron", mf.cylinder(2.2, 5.0, 12).rotate(z=-90).move(-12.5, 2.6, -76), RUSTY); s.box_collider((-10, 2.6, -76), (5.0, 4.4, 4.4), name="metal_drum")                                                  # the big winch
    for e in (-13, -7):
        B("iron", mf.cylinder(2.9, 0.5, 14).rotate(z=-90).move(e - 0.25, 2.9, -76), VERDI)
    r = np.random.default_rng(251)
    for k in range(8):
        tires(r.uniform(-236, 30), 0, r.uniform(-126, -86), 2 + k % 3)
    string_lights((-190, 8, -98), (-150, 14, -104), 3, AMBER, 4.0, 0.2, [AMBER, CYAN])


def build_shed():
    """The shed over the vault: a long iron hall, a round hole in its roof, and in the middle a strong room without a lid."""
    x0, x1, z0, z1, e, rg = SHED; zc = (z0 + z1) / 2; tint = (0.40, 0.52, 0.50); xm = (x0 + x1) / 2
    wall("slab", "y", 0.0, 1, x0, x1, z0, z1, 9.0, tint=DOCK, paint=paint_quay)
    for (ax, a, sg, u0, u1, hs) in (("z", z0, -1, x0, x1, [(60.0, 70.0, 0.0, 6.0), (98.0, 108.0, 0.0, 6.0)]), ("z", z1, 1, x0, x1, [(54.0, 64.0, 0.0, 7.0), (92.0, 104.0, 0.0, 7.0)]), ("x", x0, -1, z0, z1, [(-110.0, -98.0, 0.0, 9.0)]), ("x", x1, 1, z0, z1, [(-113.0, -95.0, 0.0, 13.6)])):
        f, b, r = wall("roof", ax, a, sg, u0, u1, 0.0, e, 7.0, 5.0, holes=hs, thick=0.3, tint=tint, back_tint=np.array(tint) * 0.8, rim="iron", rim_tint=YELLOW, collide=True)
        for (a0, a1, v0, v1) in hs:                                          # frames round the doors
            for (c, w, y, h) in ((a0 - 0.3, 0.6, 0.0, v1), (a1 + 0.3, 0.6, 0.0, v1), ((a0 + a1) / 2, a1 - a0 + 1.2, v1, 0.6)):
                p = (c, y, a) if ax == "z" else (a, y, c); B("iron", mf.box(w if ax == "z" else 0.8, h, 0.8 if ax == "z" else w).move(*p), YELLOW)
            c = ((a0 + a1) / 2, v1 + 1.4, a + sg * 0.9) if ax == "z" else (a + sg * 0.9, v1 + 1.2, (a0 + a1) / 2); glow(octa(c, 0.4), GOLD); lamp(np.array(c) + ([0, 0, sg * 1.5] if ax == "z" else [sg * 1.5, 0, 0]), GOLD, 90, 20); halo(c, 2.2, GOLD, 0.28)
    # gables and roof: a hole over the vault, light falls out of it
    for x, sg in ((x0, -1), (x1, 1)):
        g = mf.Mesh(np.array([(x, e, z0), (x, e, z1), (x, rg, zc)]), np.array([[0, 1, 2]]), None, np.array([[0, 0], [z1 - z0, 0], [(z1 - z0) / 2, rg - e]])); B("roof", mf.concat([g, g.copy().flip()]), tint, "mesh")
    L = math.hypot(z1 - zc, rg - e); c, q0 = (z1 - zc) / L, (rg - e) / L; hf = lambda q: (lambda u, v: np.hypot((u - VAULT[0]) / 11.5, ((v * c) * q + zc - VAULT[2]) / 8.5) * 8.5 - 8.5 + 1.1 * nz.fbm2(u / 3.0, v / 3.0 + q, 3, seed=263))                              # noqa: E731
    for q in (-1, 1):
        M = lambda u, v, w: np.stack([u, rg - v * q0 + w * c, zc + q * (v * c + w * q0)], 1)                                                              # noqa: E731
        f, b, r = sheet(cuts(x0 - 0.8, x1 + 0.8, 7.0, np.arange(71, 98, 2.2)), cuts(0, L + 1.0, 6.0, np.arange(1.5, 13, 1.8)), M, hf(q), None, 0.25); shell("roof", f, np.array(tint) * 0.9); shell("roof", b, np.array(tint) * 0.7); solid(f.tags["solid"].copy()); B("iron", r, RUSTY)
    for x in np.arange(x0 + 7, x1 - 1, 14.0):                                # trusses and posts
        for q in (-1, 1):
            B("iron", mf.box(0.6, e, 0.6).move(x, 0, zc + q * (z1 - zc - 0.8)), REDLEAD, "box")
            if not 72 < x < 97:
                B("iron", mf.beam((x, e - 0.2, zc + q * (z1 - zc - 0.8)), (x, rg - 0.6, zc), 0.4, 0.5), REDLEAD); B("iron", rod((x, e - 0.4, zc + q * 11), (x, rg - 3.4, zc + q * 11), 0.14), REDLEAD)
        if not 72 < x < 97:
            B("iron", mf.box(0.3, 0.35, z1 - z0 - 1.6).move(x, e - 0.5, zc), REDLEAD)
    for (x, z) in ((50, -88), (50, -122), (114, -88), (114, -122)):
        hang_lamp(x, 11.0, z, GOLD, 480, e - 0.3, 0.8, 30)
    # ---- the strong room
    cx, _, cz = VAULT; hx, hz, h, t = 11.0, 9.0, 8.0, 1.2; pale = (0.92, 0.88, 0.76)
    for (a0, a1, b0, b1) in ((cx - hx - t, cx - 3.0, cz + hz, cz + hz + t), (cx + 3.0, cx + hx + t, cz + hz, cz + hz + t), (cx - hx - t, cx + hx + t, cz - hz - t, cz - hz), (cx - hx - t, cx - hx, cz + 3.0, cz + hz), (cx - hx - t, cx - hx, cz - hz, cz - 3.0), (cx + hx, cx + hx + t, cz + 6.6, cz + hz), (cx + hx, cx + hx + t, cz - hz, cz - 6.6)):
        B("conc", mf.box(a1 - a0, h, b1 - b0).move((a0 + a1) / 2, 0, (b0 + b1) / 2), pale, "box"); B("iron", mf.box(a1 - a0 + 0.3, 0.5, b1 - b0 + 0.3).move((a0 + a1) / 2, h, (b0 + b1) / 2), YELLOW)
        n = max(1, int(max(a1 - a0, b1 - b0) / 3.4))
        for k in range(n):                                                   # rivets the size of fists
            for y in (1.2, 6.8):
                f = (k + 0.5) / n
                if a1 - a0 > b1 - b0:
                    for zz in (b0 - 0.02, b1 + 0.02):
                        B("iron", octa((a0 + (a1 - a0) * f, y, zz), 0.27), BRASS)
                else:
                    for xx in (a0 - 0.02, a1 + 0.02):
                        B("iron", octa((xx, y, b0 + (b1 - b0) * f), 0.27), BRASS)
    D = at(cx + hx + 4.6, 5.3, cz + 11.2, 25); B("iron", turn([(0.0, -0.8), (4.4, -0.8), (4.9, -0.3), (4.9, 0.5), (4.2, 0.8), (0.0, 0.8)], 20).rotate(x=90).transform(D), (0.72, 0.74, 0.78)); s.box_collider(on(D, (0, 0, 0)), (7.6, 9.4, 1.6), rotation=D[:3, :3], name="metal_door")                                          # the round door, leaning beside the gap
    for sg in (-1, 1):
        B("iron", ring_xy(mf.torus(1.7, 0.2, 16, 5)).move(0, 0, sg * 1.4).transform(D), BRASS); B("iron", ring_xy(mf.torus(3.7, 0.24, 20, 4)).move(0, 0, sg * 0.8).transform(D), BRASS)
        for k in range(6):
            a = math.pi * k / 3; bar(D, (0, 0, sg * 1.4), (1.7 * math.cos(a), 1.7 * math.sin(a), sg * 1.4), 0.11, BRASS); B("iron", mf.cylinder(0.32, 0.9, 7).rotate(x=90).move(3.0 * math.cos(a), 3.0 * math.sin(a), sg * 0.8 - 0.45).transform(D), BRASS)
    B("conc", turn([(2.3, 0.0), (2.3, 0.35), (1.7, 0.36), (1.7, 0.75), (1.05, 0.8), (0.95, 1.5), (1.25, 1.75), (0.0, 1.75)], 14).move(cx, 0, cz), pale); s.box_collider((cx, 0.36, cz), (3.6, 0.72, 3.6), name="concrete_plinth"); s.box_collider((cx, 1.2, cz), (1.9, 1.1, 1.9), name="concrete_plinth"); glow(mf.torus(1.36, 0.09, 16, 3).move(cx, 1.72, cz), GOLD); glow(mf.torus(2.34, 0.09, 16, 3).move(cx, 0.38, cz), GOLD)
    lamp((cx, 13.5, cz), "#fff0c0", 900, 40, (cx, 0, cz), 52); light_beam((cx, 22.0, cz), (cx, 1.7, cz), 7.0, 2.6, "#ffe9a8", 0.22, 0.10, 3); lamp((cx, 3.6, cz), GOLD, 260, 20)
    for (a, b, w) in ((cx - 7.6, cz - 6.0, 0), (cx + 6.0, cz + 6.2, 1), (cx - 6.6, cz + 6.0, 2)):                                                         # shelves of boxes, cover for the fight
        bx("iron", at(a, 0, b, 30 * w), 3.0, 1.3, 1.2, 0, 0, 0, (0.30, 0.34, 0.36), "box")
        for k in range(3):
            glow(mf.box(0.5, 0.10, 0.02).move(-0.9 + 0.9 * k, 0.9, 0.62).transform(at(a, 0, b, 30 * w)), GOLD)
    for (x, z, n) in ((46, -92, 3), (47, -118, 2), (62, -90, 2), (108, -90, 3), (118, -116, 2), (66, -123, 3), (112, -124, 2)):
        crate_stack(x, 0, z, 12.0 * n, n, int(x)); crate_stack(x + 1.7, 0, z + 0.6, 40.0, max(1, n - 1), int(x) + 1)
    car(58, 0, -106, 95, "van", 0, False, 1); mural(2, (x0 + 0.40, 10.6, -121), (1, 0, 0), 8.0, 7.6, 3); mural(0, (76, 11.0, z1 + 0.42), (0, 0, 1), 8.0, 7.4, 3); mural(3, (84, 10.6, z0 + 0.40), (0, 0, 1), 8.0, 7.4, 3)


def refinery(R, az, scale=1.0, seed=0):
    """Works on the far shore: columns, tanks, flares, thousands of lamps' worth of light in a few hundred triangles."""
    r = np.random.default_rng(seed); a = math.radians(az); c = np.array([R * math.sin(a), 0, R * math.cos(a)]); M = translate(*c) @ rot_y(az + 180); dark = np.array([0.055, 0.060, 0.052]); warm = [ORANGE, SODIUM, HOT, AMBER]
    for k in range(19):
        x = r.uniform(-420, 420) * scale; z = r.uniform(-60, 60) * scale; h = r.uniform(30, 135) * scale * (1.4 if k % 7 == 0 else 1); w = r.uniform(7, 16) * scale; t = np.array([0.20, 0.115, 0.055]) * r.uniform(0.35, 1.0); m = mf.cylinder(w / 2, h, 5, caps=False).move(x, -4, z); m.C[:, :3] = np.float32(dark + (t - dark) * np.exp(-m.P[:, 1:2] / 60.0)); B("glow", m.transform(M))
        for j in range(int(h / 14 / scale)):
            q = 1.7 * scale; cx, cy, cz = x + r.uniform(-w, w) * 0.4, (8 + 14 * j) * scale, z + w * 0.62; glow(mf.quad((cx - q, cy, cz), (cx, cy - q, cz), (cx + q, cy, cz), (cx, cy + q, cz)).transform(M), warm[int(r.integers(4))])
    for k in range(9):
        x = (-400 + 100 * k + r.uniform(-20, 20)) * scale; m = mf.cylinder(34 * scale, 24 * scale, 10).move(x, -4, 90 * scale); m.C[:, :3] = np.float32(dark * 1.3 + np.array([0.13, 0.075, 0.03]) * np.exp(-m.P[:, 1:2] / 18.0)); B("glow", m.transform(M)); glow(octa(on(M, (x + 20 * scale, 21 * scale, 124 * scale)), 1.6 * scale), RED if k % 3 == 0 else HOT)
    for x, h in ((-250, 170), (40, 205), (300, 150)):                        # flares
        m = mf.cylinder(3.4 * scale, h * scale, 5).move(x * scale, 0, 0); m.C[:, :3] = np.float32(dark); B("glow", m.transform(M)); p = on(M, (x * scale, h * scale, 0))
        B("glow", flame(34 * scale, 58 * scale, int(x) % 7).transform(translate(*p) @ rot_y(az + 180)))
        halo(p + [0, 20 * scale, 0], 150 * scale, "#ff7a2a", 0.30)


def build_far():
    """The moon, the far shore, two dead ships in the roads."""
    # the moon: a disc of its own, so its edge stays sharp on the headset
    D = 3300.0; r = D * math.tan(math.radians(11.0)); L = moon_dir(); c = L * D + [0, 0, 0]; n = -L; u = unit(np.cross([0, 1.0, 0], n)); v = np.cross(n, u); k = 40; a = np.linspace(0, 2 * math.pi, k + 1)[:-1]; P_ = np.concatenate([[c], c + r * (np.outer(np.cos(a), u) + np.outer(np.sin(a), v))]); UV = np.concatenate([[[0.5, 0.5]], np.stack([0.5 + 0.485 * np.cos(a), 0.5 + 0.485 * np.sin(a)], 1)]); m = mf.Mesh(P_, np.array([[0, 1 + q, 1 + (q + 1) % k] for q in range(k)]), None, UV)
    if (m.N @ n).mean() < 0:
        m.flip()
    m.C[:, :3] = np.float32(1.0); add(m, "moon", collide=None, hung=True)
    refinery(1050.0, 24.0, 1.0, 301); refinery(1500.0, 330.0, 1.2, 303); refinery(1700.0, 168.0, 1.2, 307)
    for (R, az0, az1, h, col) in ((1250.0, -46.0, 52.0, 26.0, (0.060, 0.058, 0.044)), (2300.0, 120.0, 215.0, 60.0, (0.050, 0.072, 0.062)), (2600.0, 225.0, 318.0, 70.0, (0.046, 0.068, 0.060))):    # low black shores
        az = np.radians(np.linspace(az0, az1, 40)); hh = h * (0.45 + 0.9 * np.clip(0.5 + nz.fbm2(np.degrees(az) / 9.0, np.zeros(40), 4, seed=311), 0, 1)) * np.sin(np.linspace(0, math.pi, 40)) ** 0.35; P_ = np.concatenate([np.stack([R * np.sin(az), np.full(40, -4.0), R * np.cos(az)], 1), np.stack([R * np.sin(az), hh, R * np.cos(az)], 1)]); j = np.arange(39); m = mf.Mesh(P_, np.concatenate([np.stack([j, j + 1, j + 41], 1), np.stack([j, j + 41, j + 40], 1)]), None, np.zeros((80, 2))); m.C[:, :3] = np.float32(col); B("glow", m)
    # the causeway: the only road here, out of the scrap yard to the works on the far shore, a string of lamps over black water
    p = np.asarray(mf.catmull_rom([(212, QY - 0.1, LZ - 1), (214, QY, 220), (238, QY, 400), (300, QY, 640), (404, QY, 930)], 5)); t = np.gradient(p, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True); sd = np.stack([t[:, 2], 0 * t[:, 0], -t[:, 0]], 1); n = len(p); j = np.arange(n - 1)
    for (a, b, nn) in ((p - sd * 7, p + sd * 7, np.tile([[0, 1.0, 0]], (n, 1))), (p - sd * 7, p - sd * 10 - [0, 4, 0], -sd), (p + sd * 7, p + sd * 10 - [0, 4, 0], sd)):
        m = mf.Mesh(np.concatenate([a, b]), np.concatenate([np.stack([j, j + 1, n + j + 1], 1), np.stack([j, n + j + 1, n + j], 1)]), np.concatenate([nn, nn]), np.concatenate([a, b])[:, [0, 2]]); f = (m.face_normals() * m.N[m.I].sum(1)).sum(1) < 0; m.I[f] = m.I[f][:, ::-1]; B("dirt", m, RAW)
    for k in range(1, n - 1):
        q = p[k] + sd[k] * 5.6; B("iron", rod(q, q + [0, 9, 0], 0.22), BLACK); glow(octa(q + [0, 9.2, 0] - sd[k] * 1.5, 0.7), SODIUM); halo(q + [0, 9.0, 0] - sd[k] * 1.5, 4.5, SODIUM, 0.32)
        if k < 9:
            lamp(q + [0, 8.6, 0] - sd[k] * 1.5, SODIUM, 420, 40)
    for (x, z, yaw, L_) in ((-620, -420, 40, 190), (520, -640, 100, 230)):    # dead ships in the roads
        M = at(x, SEA, z, yaw); dark = (0.042, 0.055, 0.050); m = mf.extrude_xy([(-L_ / 2, 0), (L_ / 2 - 14, 0), (L_ / 2, 17), (-L_ / 2 - 4, 14)], 26, z0=-13); B("glow", m.transform(M), dark); B("glow", mf.box(22, 26, 24).move(-L_ / 2 + 22, 14, 0).transform(M), dark); B("glow", mf.box(1.6, 34, 1.6).move(L_ / 4, 14, 0).transform(M), dark)
        for k in range(5):
            glow(octa(on(M, (-L_ / 2 + 14 + 4 * k, 34, 12.6)), 0.9), HOT if k % 2 else AMBER); glow(octa(on(M, (-L_ / 2 + 14 + 4 * k, 34, -12.6)), 0.9), HOT if k % 2 else AMBER)
        glow(octa(on(M, (L_ / 4, 50, 0)), 1.3), RED)
    for (x, z) in ((-300, -40), (-306, 60), (290, 60), (300, -70), (60, 170), (-90, -176)):                                                                  # channel buoys
        B("iron", turn([(2.2, -1.0), (2.2, 1.0), (0.7, 2.0), (0.4, 6.0), (0.0, 6.4)], 8).move(x, SEA, z), REDLEAD); beacon((x, SEA + 7.0, z), 0.5, 30, 24)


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
        pl = mf.cylinder(radius + 0.45, 1.0, 12); top = pl.P[:, 1] > 0.5; pl.P[top, 1] = lift - 0.13 - (n[0] * pl.P[top, 0] + n[2] * pl.P[top, 2]) / n[1]; pl.P[~top, 1] = -0.6; pl.recompute_normals(False); B("iron", pl.move(*pos), (0.32, 0.32, 0.36), "mesh")
    s.jump_pad(tuple(c), normal=tuple(n), speed=sp, radius=radius, model=False); T = np.eye(4); T[:3, 3] = c
    if n[1] < 0.9995:
        T[:3, :3] = look_rotation(n, (0, 1, 0)) @ rot_x(90)[:3, :3]
    B("iron", turn([(radius + 0.25, -0.12), (radius + 0.25, 0.03), (0.0, 0.03)], 12).transform(T), (0.62, 0.64, 0.70), "mesh")
    for (a, b) in ((radius, radius * 0.55), (radius * 0.35, radius * 0.12)):
        glow(mf.ring(a, b, 12).move(0, 0.06, 0).transform(T), "#ffb03d")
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

# =============================================================================================== flight lines and the way out
def getaway():
    """The escape of THE HEIST: vault, stern, through the whole ship, out of the bow, round and over crane one, over the sea wall.

    Found by a search (about 1,000 m at most, straight through the ship, turns as wide as the length allows), so the points are plain numbers.
    """
    return [(84.00, 7.00, -104.00), (170.53, 8.00, -101.55), (205.62, 8.85, -75.75), (214.77, 9.70, -44.67), (201.82, 10.55, -15.48), (171.23, 11.40, -0.63),
            (106.00, 11.00, 0.00), (52.00, 3.60, 0.00), (-60.00, 3.10, 0.00), (-176.74, 4.40, 0.00), (-223.81, 16.10, 16.55), (-238.27, 25.51, 53.93),
            (-217.45, 36.00, 93.54), (-175.99, 46.10, 105.04), (-140.68, 55.84, 83.17), (-133.71, 65.20, 43.86), (-162.98, 76.00, 8.35), (-256.00, 72.00, -6.88)]


def flight_lines():
    """name: points one metre apart, closed, color, clear tube the line must keep."""
    L = {}
    L["NAVE"] = (spline([(-230, -8, -8), (-202, -7, -3), (-174, -1, 0), (-150, 3.2, 0), (-114, 3.4, 1), (-78, 3.2, -1.5), (-42, 3.2, 1.5), (-6, 3.2, -1.5), (30, 3.4, 1), (62, 3.6, 0), (82, 5.6, 0), (100, 9.6, 0), (114, 11.3, 0), (140, 11.3, 0), (165, 11.3, 0), (190, 10, 1), (222, 9, 10)]), False, ORANGE, 4.6)
    L["CRYPT"] = (spline([(-226, -8, 36), (-202, -11, 29), (-174, -13, 20), (-148, -13.4, 15.5), (-130, -13.4, 12.5), (-112, -13.4, 5), (-94, -13.4, 0.6), (-60, -13.4, 0), (0, -13.4, 0), (60, -13.4, 0), (100, -13.4, 0), (126, -13.0, 0), (150, -11.0, 0), (174, -7.6, 0), (202, 0, 6), (228, 8, 22)]), False, ACID, 4.0)
    L["DECK RUN"] = (spline([(-216, 41, 31), (-190, 37, 28), (-166, 33, 25), (-140, 31.5, 16), (-112, 30, 5), (-82, 28, 0), (-40, 27.4, 0), (12, 27.4, 0), (50, 25.6, 0), (78, 24, 0), (108, 24, 0), (130, 28.5, 0), (146, 30, 0), (182, 26, -4), (216, 20, -20)]), False, YELLOW, 5.0)
    L["CANYON"] = (spline([(-206, -7, 29), (-187, -8, 48), (-152, -9, 45), (-104, -9, 40), (-44, -9, 40), (-8, -12, 40), (12, -12.3, 40), (32, -12, 40), (84, -8, 40), (140, -7, 40), (172, -6.4, 37), (200, -5.6, 26), (213, -5, 0), (200, -5.6, -26), (172, -6.4, -37), (140, -7, -40), (64, -9, -40), (-24, -9, -40), (-74, -11.8, -40), (-96, -12.3, -40), (-118, -12, -40), (-152, -9, -45), (-187, -8, -48), (-206, -7, -29), (-215, -6, 0)], True), True, CYAN, 4.6)
    L["CRANE LOOP"] = (spline([(-172, 47.5, 38), (-122, 52, 39), (-70, 56, 39), (12, 58, 36), (48, 58, 30), (64, 57, 0), (48, 58, -30), (12, 58, -36), (-70, 56, -39), (-122, 52, -39), (-172, 47.5, -38), (-200, 47, -27), (-211, 46.5, 0), (-200, 47, 27)], True), True, HOT, 5.0)
    L["YARD RUN"] = (spline([(-234, 16, 92), (-200, 13, 95), (-164, 12, 103), (-130, 12, 109), (-98, 11, 101), (-66, 10.5, 92), (-34, 10, 93), (0, 9.8, 99), (34, 9.6, 101), (70, 9.4, 101), (100, 8.4, 101), (128, 8.2, 101), (156, 8.4, 101), (186, 11, 98), (216, 14, 88)]), False, SODIUM, 4.0)
    L["GETAWAY"] = (spline(getaway()), False, GOLD, 5.0)
    return L


def clearance(P, T):
    """Distance from every point of P to the nearest triangle of T, metres (exact), and where that triangle is."""
    out, who = np.full(len(P), 99.0), np.zeros((len(P), 3)); lo, hi = T.min(1), T.max(1)
    for i, p in enumerate(P):
        k = np.flatnonzero((lo < p + 14).all(1) & (hi > p - 14).all(1))
        if not len(k):
            continue
        a, b, c = T[k, 0], T[k, 1], T[k, 2]; n = np.cross(b - a, c - a); nn = np.maximum((n * n).sum(1), 1e-12); w = p - a; g = (np.cross(b - a, w) * n).sum(1) / nn; be = (np.cross(w, c - a) * n).sum(1) / nn; ins = (g >= 0) & (be >= 0) & (g + be <= 1); d = np.where(ins, np.abs((w * n).sum(1)) / np.sqrt(nn), 1e9)
        for (e, f) in ((a, b), (b, c), (c, a)):
            v = f - e; t = np.clip(((p - e) * v).sum(1) / np.maximum((v * v).sum(1), 1e-12), 0, 1)[:, None]; d = np.minimum(d, np.linalg.norm(p - e - v * t, axis=1))
        j = int(np.argmin(d)); out[i] = d[j]; who[i] = T[k[j]].mean(0)
    return out, who


def check_escape(T):
    """The numbers the brief asks for: length, tightest turn in space, free air along the smooth path and along the straight pieces between its points."""
    pts = np.array(getaway()); rep = []
    for name, p in (("smooth path", spline(pts, ds=1.0)), ("straight pieces", np.concatenate([a + (b - a) * np.linspace(0, 1, max(2, int(np.linalg.norm(b - a))), endpoint=False)[:, None] for a, b in zip(pts[:-1], pts[1:])] + [pts[-1:]]))):
        q = p[3:] if name[0] == "s" else p; d, who = clearance(q, T.astype(float)); i = int(np.argmin(d)); L = np.linalg.norm(np.diff(p, axis=0), axis=1).sum(); line = "escape, %s: %.0f m long, free air at least %.1f m, at (%.0f, %.0f, %.0f) from something near (%.0f, %.0f, %.0f)" % (name, L, d[i], *q[i], *who[i])
        if name == "smooth path":
            m = mf.catmull_rom([tuple(v) for v in pts], 400); at = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(m, axis=0), axis=1))]); m = np.stack([np.interp(np.arange(0, at[-1], 0.25), at, m[:, k]) for k in range(3)], 1)
            for reach in (1, 3, 5):                                          # radius of the circle through three points of the curve, `reach` metres apart
                w = reach * 4; a, b, c = m[:-2 * w], m[w:-w], m[2 * w:]; l1, l2, l3 = (np.linalg.norm(x, axis=1) for x in (b - a, c - b, c - a)); k = 2 * np.linalg.norm(np.cross(b - a, c - a), axis=1) / np.maximum(l1 * l2 * l3, 1e-9); j = int(np.argmax(k))
                line += ", tightest turn over %d m r=%.1f m at (%.0f, %.0f, %.0f), %.1f m of the way under 35" % (2 * reach, 1 / k[j], *b[j], (k > 1 / 35).sum() * 0.25)
            line += ", steepest climb %.0f degrees" % np.degrees(np.arcsin(np.abs(np.diff(p[:, 1]) / np.linalg.norm(np.diff(p, axis=0), axis=1)).max()))
        rep.append(line)
        for k in np.argsort(d)[:0]:
            rep.append(str(k))
    print("\n".join(rep)); print("  escape: %d points" % len(pts)); return rep


# =============================================================================================== people, guns, pads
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


def free(x, z, y=0.0, r=1.5):
    """The nearest free place to (x, z) on a level floor at height y."""
    for R in np.arange(0.0, 13.0, 1.0):
        for q in (np.linspace(0, 2 * math.pi, max(1, int(R * 5)), endpoint=False) if R else [0.0]):
            px, pz = x + R * math.cos(q), z + R * math.sin(q)
            if all(math.hypot(px - k[0], pz - k[2]) > k[3] + r - 1.0 or abs(y - k[1]) > 4 for k in KEEP) and SOLID(px, y, pz, r) and (y != 0 or (abs(pz) > 71 and abs(pz) < 126 and abs(px) < 243 and not (48 < px < 124 and -80 < pz < -64))):
                return px, y, pz
    print("  no free place near (%.0f, %.0f, %.0f)" % (x, y, z)); return x, y, z


HUTS = [(-200.0, -104.0, 20.0), (204.0, 106.0, 200.0), (-196.0, 106.0, 160.0), (206.0, -108.0, 340.0)]


def build_gameplay():
    face = lambda x, z: math.degrees(math.atan2(-x, -z)) % 360                                                                                             # noqa: E731
    s.warmup((-244.0, QY + 0.08, 0.0), yaw=90)
    out_ = {1: [(-214, -96), (-220, -108), (-206, -120), (-188, -112)], 2: [(190, 100), (218, 106), (192, 116), (222, 92)], 3: [(-210, 112), (-182, 104), (-206, 88), (-226, 104)], 4: [(192, -102), (220, -108), (198, -118), (222, -98)]}
    for t, (x, z, yaw) in enumerate(HUTS, 1):
        M = at(x, 0, z, yaw)
        for (a, b, w) in ((-3.6, 1.2, 0), (3.6, 1.2, 0), (-3.6, -1.6, 180), (3.6, -1.6, 180)):
            s.team_spawn(t, tuple(on(M, (a, 0.18, b))), yaw=(yaw + w) % 360)
        KEEP.append((x, 0, z, 8.0))
    for t, ps in out_.items():
        for (x, z) in ps:
            x, y, z = free(x, z); s.team_spawn(t, (x, y + 0.08, z), yaw=face(x, z)); KEEP.append((x, y, z, 1.6))
    for (x, y, z) in FFA:
        x, y, z = free(x, z, y); s.spawn((x, y + 0.08, z), yaw=face(x, z)); KEEP.append((x, y, z, 1.6))
    build_loot(); build_pads(); s.team_launch(pods=False); s.kill_floor(-26.0); s.camera_far(4300)
    s.host_preset("ALL HANDS ON DECK", mode="respawn", teams=2, max_players=8, damage=1.0, time_limit=480, score_limit=60, respawn_delay=3.0, jetpack=True, vehicles=False, tanks=False, helicopters=False)


FFA = [(-206, DF, -38), (-190, DF, 34), (204, DF, 36), (198, DF, -34), (70, DF, 40), (-60, DF, -41), (-132, HF, 6), (-84, HF, -2), (-46, HF, -4), (-36, HF, -8), (26, HF, 0), (60, HF, 2), (92, HF, 3), (124, SF, 4), (-44, DK, 10), (60, DK, 14), (122, DK, 2), (90, 30.0, 10), (100, 36.0, 8), (-72, LEDGE, 63.5), (20, LEDGE, 63.5),
       (-160, 0, 94), (-20, 0, 100), (92, 0, 80), (158, 0, 112), (-236, 0, 104), (-90, 0, -108), (0, 0, -90), (150, 0, -100), (-150, 0, -86), (56, 0, -100)]
TABLES = [(-212, DF, -14), (-196, DF, 24), (206, DF, 8), (190, DF, -40), (60, DF, 42), (-74, DF, 42), (30, DF, -42), (-140, DF, -40), (-92, DF, 7), (46, DF, -7), (100, DF, -2),                                             # dock, crypt
          (-143, HF, 3), (-120, HF, -8), (-110, HF, 2), (-82, HF, 4), (-46, HF, 1), (-39, HF, -3), (-1, HF, 0), (35, HF, 2), (60, HF, -3), (69, HF, 2), (97, HF, -3), (108, HF, -6), (140, SF, 6), (160, SF, -5),                 # holds, engine room, stern
          (-96, LEDGE, 63.6), (-24, LEDGE, 63.6), (40, LEDGE, 63.6), (-50, DK, 0), (-4, DK, 8), (30, DK, 7), (62, DK, -10), (70, DK, 16), (124, DK, 8), (84, DK, -14), (100, DK, 14),
          (-216, 0, 92), (-174, 0, 82), (-124, 0, 108), (-90, 0, 96), (-20, 0, 110), (20, 0, 90), (84, 0, 90), (128, 0, 101), (180, 0, 104), (232, 0, 100), (-232, 0, -104), (-164, 0, -96), (-130, 0, -104), (-76, 0, -106), (-40, 0, -102), (10, 0, -106), (110, 0, -100), (54, 0, -96), (168, 0, -110), (216, 0, -90)]
SPOTS = [(-129, GAL, -20), (-93, GAL, 20), (-57, GAL, -20), (15, GAL, -20), (51, GAL, 20), (92, GAL, 20), (92, GAL, -20), (134, HF, -10.2), (82, 30, -8), (99, 30, 9), (82, 36, 9), (103, 36, -9), (88, 42, 4), (-96, DK + 0.35, -12.6), (-68, DK + 0.35, 12.6), (146, 22.2, -10), (-140, 21, 3), (C1, G1[1], -52), (C1, G1[1], 60), (C2, G2[1] + 0.42, -60), (C2, G2[1] + 0.42, 34), (C2, 24.0, 63.6), (C2, 48.0, -63.6), (-253, 9.0, -40), (-253, 9.0, 92), (89, 0, -110.6)]
HEALTH = [(-226, DF, 8), (222, DF, -14), (4, DF, 41), (-104, HF, -2), (18, HF, 5), (118, SF, -4), (-6, DK, -14), (94, 30, -12), (-110, 0, 90), (150, 0, 82), (-122, 0, -92), (134, 0, -98), (-253, 9.0, 8)]


def build_loot():
    for (x, y, z) in TABLES:
        table(*free(x, z, y, 2.4))
    for (x, y, z) in SPOTS:
        s.loot((float(x), float(y) + 0.10, float(z)))
    for (x, y, z) in HEALTH:
        x, y, z = free(x, z, y, 2.2) if y != 9.0 else (x, y, z); s.health_station((x, y + 0.16, z), model=False); KEEP.append((x, y, z, 2.0)); B("iron", turn([(1.4, -0.3), (1.4, 0.18), (0.0, 0.18)], 14).move(x, y, z), (0.62, 0.64, 0.70), "mesh"); glow(mf.disc(1.1, 14).move(x, y + 0.21, z), "#3dffa0"); lamp((x, y + 1.0, z), "#3dffa0", 9, 8)
        for q in ((1.5, 0.34), (0.34, 1.5)):
            B("iron", mf.box(q[0], 0.02, q[1]).move(x, y + 0.22, z), (0.95, 1.0, 0.97))
    nb = len(s.items); s.scoreboard((77.0, 45.6, 0.0), 270.0, 15.0, height=5.0, mat=MAT["iron"], trim=MAT["glow"]); s.scoreboard((-249.0, 13.0, 0.0), 90.0, 11.0, height=3.8, mat=MAT["iron"], trim=MAT["glow"]); s.scoreboard((84.0, 16.4, SHED[3] + 1.0), 0.0, 9.0, height=3.2, mat=MAT["iron"], trim=MAT["glow"])
    for it in s.items[nb:]:
        colored(it.mesh, (0.16, 0.17, 0.17) if s.mats[it.mat].name == MAT["iron"].name else rgb(AMBER))
    for z in (-5.0, 5.0):
        B("iron", mf.box(0.35, 2.4, 0.35).move(77.9, 41.8, z), BLACK); B("iron", mf.box(0.35, 4.0, 0.35).move(-250.0, 8.6, z * 0.8), BLACK)


def build_pads():
    pad((-216, DF, -38), (-216, QY, -72), QY + 9.0, "dock floor west to the south quay"); pad((-216, DF, 40), (-216, QY, 73), QY + 9.0, "dock floor west to the north quay"); pad((210, DF, 40), (210, QY, 74), QY + 9.0, "dock floor east to the north quay"); pad((214, DF, -36), (214, QY, -72), QY + 9.0, "dock floor east to the south quay")
    pad((-24, DF, 3.6), (-47.5, DK, 5.0), DK + 13.0, "crypt, through the shaft, to the deck", 1.8); pad((-123, HF, 0.0), (-110.2, DK, 0.0), DK + 8.0, "porch to the deck", 1.6); pad((72, HF, 0), (61.5, DK, 0.0), DK + 8.0, "engine room to the deck", 1.6)
    pad((198, DF, 0.0), (156, SF, 0.0), 14.2, "dock floor into the stern", 1.8)
    pad((-186, QY, -86), (C1, G1[1], -68), G1[1] + 7.0, "south quay to crane one", 1.8); pad((32, QY, 78), (C2, G2[1] + 0.42, 70), G2[1] + 7.0, "north quay to crane two", 1.8); pad((-138, 21.0, 15), (C1, G1[1], 24), G1[1] + 6.0, "forecastle to crane one", 1.5)
    pad((C1, G1[1], -40), (C2 + 2.6, G2[1] + 0.42, -50), G2[1] + 38.0, "crane one to crane two", 1.5); pad((C2, G2[1] + 0.42, 14), (92, 42.0, 10), G2[1] + 24.0, "crane two to the bridge roof", 1.5)
    pad((64, DK, -14.0), (84, 42.0, -13.5), 49.0, "deck to the bridge roof", 1.6); pad((150, QY, -72), (146, 22.2, -5), 31.0, "south quay to the helipad", 1.6); pad((-40, QY, 78), (-40, DK, 18), 28.0, "north quay to the deck", 1.6); pad((-253, 9.0, 24), (C1, G1[1], 44), G1[1] + 10.0, "sea wall to crane one", 1.5)
    for z in (-62, 62):                                                      # rafts in the sea
        B("ply", mf.box(3.4, 0.7, 7.0).move(-258.2, SEA - 0.35, z), (0.72, 0.55, 0.38), "box"); pad((-258.2, SEA + 0.35, z), (-253.4, 9.0, z * 0.97), 13.0, "raft to the sea wall", 1.3)


# =============================================================================================== pictures
def preview_shots():
    W, H = 1600, 900; e = 1.65; q = lambda n, p, l, f=90, **k: dict(name=n, position=[float(v) for v in p], lookAt=[float(v) for v in l], fov=f, width=W, height=H, **k)    # noqa: E731
    out_ = [q("01-overview-wnw", (-420, 150, 250), (-20, 10, 0), 50), q("02-overview-ese", (420, 170, -250), (0, 0, 0), 50), q("03-overview-south", (20, 150, -330), (0, 5, 0), 58), q("04-overview-north", (-60, 130, 320), (0, 5, 0), 58), q("05-top", (0, 460, -1), (0, 0, 0), 60), q("06-from-the-sea", (-520, 24, 60), (0, 40, 0), 50),
            q("10-warmup-eye", (-244, e, 0), (-150, 14, 0), 90), q("11-cut-bow", (-206, DF + e, -10), (-150, 8, 1), 95), q("12-bow-stairs", (-170, -9.4, 5), (-120, 5, -2), 90), q("13-bow-side", (-196, DF + e, 46), (-150, 4, 10), 90),
            q("20-hold-1", (-146, HF + e, -8), (-114, 4, 3), 95), q("21-hold-2", (-110, HF + e, -13), (-88, 2, 14), 95), q("22-hold-3", (-75, HF + e, -9), (-52, 2, 12), 95), q("23-hold-4", (-39, HF + e, 10), (-15, 7, -4), 95), q("24-hold-5", (-3, HF + e, 12), (16, 2, -14), 95), q("25-hold-6", (33, HF + e, -10), (52, 1, 14), 95),
            q("26-engine-room", (69, HF + e, 4), (100, 1, -7), 95), q("27-crank-street", (72, HF + 0.5 + e, -11.2), (100, -2, -15), 95), q("28-engine-top", (106, GAL + e, 16), (80, 6, -6), 95), q("29-steering", (117, SF + e, -7), (160, 11, 5), 95), q("30-tunnel", (116, HF + e, -10), (150, -3, -13), 90), q("31-tunnel-exit", (156, DF + e, -34), (152, -3, -10), 90),
            q("32-gallery-hold-5", (28, GAL + e, 20), (4, 0, -12), 95), q("33-under-keel-west", (-88, DF + e, 3), (-20, -12, -1), 90), q("34-under-keel-east", (90, DF + e, -4), (156, -6, 6), 90), q("35-shaft", (-31, DF + e, 4), (-22, 14, 0), 95),
            q("40-stern", (212, DF + e, 22), (156, 0, 0), 90), q("41-props", (178, DF + e, 2), (152, -3, 8), 95), q("42-canyon-north", (-60, DF + e, 44), (10, -4, 38), 90), q("43-canyon-south", (70, DF + e, -44), (-20, 0, -36), 90), q("44-dock-gallery", (-116, LEDGE + e, 65), (-60, -4, 64), 90), q("45-slip", (116, DF + e, -72), (70, -4, -72), 90), q("46-gate", (-180, DF + e, 20), (-238, -8, -6), 90),
            q("50-stage", (-48, DK + e, 10), (-84, 24, 0), 95), q("51-stage-from-mast", (-60, 48, 40), (-88, 18, 0), 80), q("52-deck-mid", (36, DK + e, 3), (80, 30, 0), 90), q("53-deck-west", (30, DK + e, -9), (-90, 40, 0), 90), q("54-tower-pass", (66, DK + e, 2), (110, 25, 0), 90), q("55-mess", (82, 30 + e, 8), (100, 31, -8), 95), q("56-bridge", (102, 36 + e, 7), (80, 37, -4), 95), q("57-bridge-view", (82.4, 36 + e, 2), (-60, 26, 0), 90), q("58-bridge-roof", (90, 42 + e, -12), (-40, 50, 10), 90), q("59-helipad", (157, 22.2 + e, 6), (100, 32, -3), 90),
            q("60-crane-1", (C1, 64 + e, 22), (-60, 30, -10), 90), q("61-crane-1-propeller", (-206, 6, 34), (-166, 38, 0), 80), q("62-crane-2", (C2, 80.4 + e, 34), (-90, 40, -10), 90), q("63-crane-2-engine", (34, DK + e, 14), (12, 44, 0), 90), q("64-crane-2-leg", (38, e, 90), (12, 40, 60), 90),
            q("70-yard-west", (-222, e, 104), (-150, 6, 96), 90), q("71-yard-magnet", (-94, e, 108), (-40, 12, 100), 90), q("72-yard-press", (0, e, 104), (40, 12, 101), 90), q("73-yard-ribs", (86, e, 97), (130, 8, 102), 90), q("74-hut-ne", (188, e, 94), (206, 3, 107), 85),
            q("80-shed-outside", (28, e, -90), (76, 9, -100), 90), q("81-shed-inside", (46, e, -100), (90, 5, -106), 95), q("82-vault", (76, e, -98.5), (87, 1.8, -106), 95), q("83-vault-east", (118, e, -99), (86, 5, -104), 90), q("84-south-frames", (-94, e, -110), (-130, 8, -104), 90), q("85-south-quay", (-20, e, -86), (-80, 22, -30), 90), q("86-canteen", (-184, e, -96), (-202, 3, -105), 85), q("87-seawall", (-253, 9 + e, -50), (-170, 34, 0), 90), q("36-behind-stairs", (-118, DF + e, 6), (-158, -13, -2), 90), q("65-stage-back", (-98, DK + e, 13), (-90, DK + 2, 22), 90), q("89-east-quay", (243, e, -40), (238, 1, 30), 90), q("88-north-quay", (60, e, 76), (-60, 30, 0), 90)]
    for n_, (name, (p, closed, col, need)) in enumerate(flight_lines().items()):
        n = len(p)
        for k, f in enumerate({"GETAWAY": (0.20, 0.45, 0.62, 0.80, 0.93)}.get(name, (0.10, 0.42, 0.76))):
            i = int(f * n); j = min(i + 15, n - 1) if not closed else (i + 15) % n; out_.append(q("9%d-%s-%d" % (n_, name.lower().replace(" ", "-"), k + 1), p[i], p[j]))
    return out_


def grid_bounds(out):
    """The bots lay their 6 m cells from boundsMin (4 m below it in height): floors at multiples of six sit in the lower half of a cell."""
    mp = os.path.join(out, "map.json"); man = json.load(open(mp)); man["boundsMin"] = [-270.0, GRID_Y0, -138.0]; man["boundsMax"] = [270.0, 130.0, 138.0]; json.dump(man, open(mp, "w"), separators=(",", ":"))


GRID_Y0 = -20.0


def aim_spawns(out, bvh):
    """Turn every start toward open space: nine rays over 80 degrees at eye height, six metres free if the place allows it, close to the planned heading."""
    gp = os.path.join(out, "gameplay.json"); play = json.load(open(gp)); n = 0; yaws = np.arange(0, 360, 5.0); sp = play["spawns"]
    for m in list(sp["ffa"]) + [p for t in sp["teams"] for p in t["points"]]:
        p = np.array(m["position"], float) + [0, 1.7, 0]; a = np.radians(yaws); t, i, _, _ = bvh.intersect(np.tile(p, (len(a), 1)), np.stack([np.sin(a), 0 * a, np.cos(a)], 1), 60.0); t = np.where(i < 0, 60.0, t); w = np.stack([np.roll(t, -k) for k in range(-8, 9)], 1)
        old = float(m.get("yaw", 0)); off = np.abs((yaws - old + 180) % 360 - 180); score = 3.0 * np.minimum(w, 6.5).min(1) + 1.2 * np.minimum(w[:, 8], 9.0) + 0.10 * np.minimum(w, 40).mean(1) - off * 0.035; here = np.minimum(w[int(round(old / 5)) % len(yaws)], 6.5).min()
        if here < 6.4:
            m["yaw"] = float(yaws[int(score.argmax())]); n += 1
    json.dump(play, open(gp, "w"), indent=1); print("  starts turned toward open space: %d" % n)


def add_gig(out):
    """What THE HEIST and THE HEADLINER need, under the optional key "gig" (the scene writer has no setter)."""
    gp = os.path.join(out, "gameplay.json"); play = json.load(open(gp)); v3 = lambda p: dict(zip("xyz", [round(float(v), 2) for v in p]))                                    # noqa: E731
    play["boostDensity"] = BOOST_DENSITY; play["gig"] = dict(locks=[dict(v3(q[:3]), yaw=float(q[3])) for q in LOCKS], core=v3((VAULT[0], 1.75, VAULT[2])), escape=[v3(p) for p in getaway()], stage=dict(v3(STAGE_AT), yaw=180.0), stage_size=[STAGE_W, STAGE_D], stage_lights=[v3(p) for p in STAGE_LIGHTS])
    json.dump(play, open(gp, "w"), indent=1)


def assemble():
    build_dock(); build_ship(); build_deck(); build_crane1(); build_crane2(); build_gameplay_first(); build_north(); build_south(); build_gameplay()
    if not GRAY:
        build_far()
    flush(); add(mf.concat(BEAMS), "beam", collide=None, hung=True)
    if not GRAY and not PLAN:
        A, T, n = settle(rounds=2)
        for k in np.unique(A)[:12]:
            print("     still shared: near %s facing %s" % (np.round(T[k].mean(0), 1).tolist(), np.round(n[k], 1).tolist()))


def build_gameplay_first():
    """Places that loose props must keep free: pads, spots, doors."""
    for (x, z, r) in ((-186, -86, 4), (32, 78, 4), (150, -72, 4), (-40, 78, 4), (84, -104, 14)):
        KEEP.append((x, 0.0, z, r))


# =============================================================================================== light, sky, environment
AMB = dict(sky=(0.42, 0.50, 0.46), equator=(0.38, 0.45, 0.42), ground=(0.28, 0.32, 0.30))
SUN_I, SUN_C = 0.26, np.array([0.86, 1.0, 0.86])
MOON_E = np.array([0.50, 0.68, 0.55])             # the moon, low in the east behind the propeller (display units)
FLOOR = np.array([0.070, 0.098, 0.088])           # nothing goes blacker than this
SKY_FILE = "sky_hull.jpg"
UNLIT = ("glow", "beam", "water", "glass", "sea", "moon")
JOBS = 4
BOOST_DENSITY = 1.5                               # extra pads and sky rings from the game's own scatter (gameplay.json "boostDensity")
GEO_LIMIT = 12 * 1048576                          # bytes of geometry.bytes: 72 for a vertex, 12 for a triangle
TRI_BUDGET = 138400                               # everything is one chunk per material, so the whole map is always submitted
COVER = "10-warmup-eye"                           # the picture on the map card


def moon_dir():
    a, e = math.radians(MOON_AZ), math.radians(MOON_EL)
    return np.array([math.sin(a) * math.cos(e), math.sin(e), math.cos(a) * math.cos(e)])


def set_environment():
    s.env.sky(mode="panorama", panorama=SKY_FILE, sunGlow=0.0, energy=1.0, yaw=0.0, zenith=(0.02, 0.035, 0.03), horizon=HAZE, nadir=tuple(0.5 * c for c in HAZE), clouds=0.0)
    s.env.sun(azimuth=MOON_AZ, elevation=MOON_EL, color=tuple(SUN_C), intensity=SUN_I, shadows=False, shadowStrength=0.0)
    s.env.ambient(sky=AMB["sky"], equator=AMB["equator"], ground=AMB["ground"], intensity=1.0)
    s.env.fog(density=0.0, color=HAZE, enabled=False)
    s.env.reflections(0.8); s.env.data["reflections"]["probe"] = [-200.0, 20.0, 0.0]
    s.env.light_pool(max=6, distance=45)


def sky_radiance(d):
    """What an open patch of sky adds, by direction: black-green above, pale green toward the moon, a little rust low in the north."""
    y = np.clip(d[:, 1], 0, 1)[:, None]; w = np.clip(d @ moon_dir(), 0, 1)[:, None]; n = np.clip(d @ np.array([0.35, 0.0, 0.94]), 0, 1)[:, None]
    return (np.array([0.16, 0.25, 0.21]) * (0.8 + 0.3 * y) + np.array([0.40, 0.55, 0.42]) * w ** 5 + np.array([0.42, 0.20, 0.06]) * n ** 3 * (1 - y) ** 4) * (d[:, 1:2] > -0.02)


def paint_sky(path, W=2048, H=1024):
    """Green-black night: torn cloud lit from behind by the moon in the east, a dirty orange dome over the refinery in the north, a few stars."""
    from PIL import Image
    az = (np.arange(W) + 0.5) / W * 2 * np.pi; el = (0.5 - (np.arange(H) + 0.5) / H) * np.pi
    A, E_ = np.meshgrid(az, el); dx, dy, dz = np.sin(A) * np.cos(E_), np.sin(E_), np.cos(A) * np.cos(E_); e = np.degrees(E_); c = lambda *a: np.array(a, float)          # noqa: E731
    L = moon_dir(); ang = np.degrees(np.arccos(np.clip(dx * L[0] + dy * L[1] + dz * L[2], -1, 1))); off = np.abs((np.degrees(A) - MOON_AZ + 180) % 360 - 180)
    n1 = nz.fbm3(dx * 1.9 + 3, dy * 6.0, dz * 1.9, 5, seed=5); n2 = nz.fbm3(dx * 5.2, dy * 16, dz * 5.2 + 7, 5, seed=11); n3 = nz.fbm3(dx * 14, dy * 40, dz * 14, 4, seed=17); n4 = nz.fbm3(dx * 30, dy * 80, dz * 30, 3, seed=23)
    t = smoothstep(0, 62, e)[..., None]; sky = c(0.062, 0.098, 0.082) * (1 - t) + c(0.014, 0.030, 0.027) * t
    cloud = smoothstep(-0.02, 0.42, n1 + 0.45 * n2 + 0.18 * n3); lit = np.exp(-ang / 26.0); edge = np.clip(1 - np.abs(cloud - 0.42) * 2.6, 0, 1) * (0.6 + 0.8 * (n3 + 0.5))
    r = np.random.default_rng(29); st = np.zeros((H, W)); k = int(W * H * 0.00055); yy, xx = r.integers(0, H // 2, k), r.integers(0, W, k); st[yy, xx] = r.uniform(0.15, 0.75, k) ** 1.6; sky = sky + (st * (1 - cloud) * smoothstep(6, 26, e) * (1 - np.clip(lit * 2.4, 0, 1)))[..., None] * c(0.80, 1.0, 0.90)
    body = c(0.030, 0.046, 0.041) * (0.7 + 1.1 * np.clip(0.5 + n2 + 0.6 * n4, 0, 1.3))[..., None]; sky = sky * (1 - 0.86 * cloud[..., None]) + body * (0.86 * cloud)[..., None]
    sky = sky + (lit ** 1.2 * (0.30 + 0.55 * cloud))[..., None] * c(0.40, 0.56, 0.42) * 0.62 + (np.exp(-ang / 13.0) * edge)[..., None] * c(0.80, 0.95, 0.70) * 0.55 + (np.exp(-ang / 46.0) * edge)[..., None] * c(0.20, 0.32, 0.25) * 0.40
    for (a0, w, h, k) in ((24, 34, 13.0, 0.62), (330, 26, 9.0, 0.34), (168, 24, 7.0, 0.26)):                                                       # fire on the underside of the clouds
        o = np.abs((np.degrees(A) - a0 + 180) % 360 - 180); g = np.exp(-(o / w) ** 2) * np.exp(-np.clip(e, 0, 90) / h) * k; sky = sky + (g * (0.55 + 0.9 * np.clip(0.5 + n2 + 0.5 * n3, 0, 1.2)))[..., None] * c(0.92, 0.42, 0.12)
    o = np.abs((np.degrees(A) - 268 + 180) % 360 - 180); g = np.exp(-(o / 38) ** 2) * np.exp(-np.clip(e, 0, 90) / 8.0); sky = sky + (g * (0.60 + 0.8 * np.clip(0.5 + n2 + 0.5 * n3, 0, 1.2)))[..., None] * c(0.42, 0.15, 0.34) * 1.05      # the city, west: where the getaway goes
    r = np.random.default_rng(41); pts = np.zeros((H, W, 3)); tw = 1.0 + 2.1 * np.abs(np.interp(np.arange(W) / W * 90 % 90, np.arange(91), r.random(91))) ** 2
    for k in range(800):
        q = r.normal(268, 21); x_ = int(q / 360 * W) % W; top = tw[x_] * np.exp(-((q - 268) / 26) ** 2) * 1.6; y_ = int((0.5 - r.uniform(0.15, 0.4 + top) / 180) * H); pts[y_, x_] = np.array([(1.0, 0.72, 0.36), (1.0, 0.45, 0.55), (0.70, 0.95, 0.80)][k % 7 % 3]) * r.uniform(0.25, 0.8)
    sky = np.maximum(sky, pts)
    lo = e < 0; up = (e > 0.4) & (e < 5.0); hz = np.where(up[..., None], sky, 0).sum(0) / up.sum(0)[:, None]; hz = np.stack([np.convolve(np.r_[hz[-18:, q], hz[:, q], hz[:18, q]], np.ones(37) / 37, "valid") for q in range(3)], 1); far = 0.62 * hz + c(0.020, 0.028, 0.024) + np.exp(-(off / 14.0) ** 2)[..., None] * c(0.10, 0.13, 0.09)      # the sea mirrors the sky right over the horizon
    low = far * (0.45 + 0.55 * smoothstep(-30, -5, e))[..., None]; sky = np.where(lo[..., None], low, sky)
    Image.fromarray((np.clip(sky, 0, 1) * 255 + 0.5).astype(np.uint8)).save(path, quality=93)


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
    room = int((GEO_LIMIT + 248000 - used) / 56); print("  geometry: %.0f KiB before the refinement, room for %d triangles more" % (used / 1024, room))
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
    n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); a = np.linalg.norm(n, axis=1); n /= np.maximum(a, 1e-12)[:, None]; bvh = BVH(T.astype(np.float32)); near = (np.abs(T.mean(1)[:, 0]) < 268) & (np.abs(T.mean(1)[:, 2]) < 140); A, B_ = [], []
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
    esc = check_escape(T)
    for it in s.items:
        if it.visible:
            per[s.mats[it.mat].name] = per.get(s.mats[it.mat].name, 0) + it.mesh.nt
    print("  " + ", ".join("%s %d" % kv for kv in sorted(per.items(), key=lambda a: -a[1])))
    check_markers(solid_bvh); tidy()
    if not GRAY and not PLAN:
        bake_light()                                                         # also makes the colliders lean, it needs their size
    else:
        lean_colliders()
    sky = os.path.join(STAGE, SKY_FILE); paint_sky(sky, *((256, 128) if PLAN else (1536, 768)))
    keep = s.validate; s.validate = lambda: ([], []); out = s.build(OUT, cell=-1); s.validate = keep; shutil.copyfile(sky, os.path.join(out, SKY_FILE)); grid_bounds(out); trim_textures(out)
    add_gig(out); aim_spawns(out, solid_bvh)
    prep = simulate_pads(out); os.makedirs(EVIDENCE, exist_ok=True); open(os.path.join(EVIDENCE, "pads-and-lines.txt"), "w").write("\n".join(rep + esc + [""] + prep) + "\n"); print("\n".join(prep))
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
