#!/usr/bin/env python3
"""SCREAMLINE (forge:screamline) - SPEED flight map: a dead seaside funfair at a poisoned sunset.

A giant roller coaster (the Screamline, ~1.5 km) circles a 460 m park. Everything in a funfair is already built
for speed and height, so every flight feature has a reason to exist:

  the coaster track        banked racing line, radius >= 65 m, hills that trade height for speed
  hoops around the track   22 m ring gates (where SPEED boost rings belong)
  two vertical loops       ring gates for the north-south Tent Run
  the Eye (Ferris wheel)   110 m gate in front of the sun, 12 gondolas = landing decks from 9 to 119 m
  the Big Top              half-stripped striped tent: a tunnel with a ring and bleachers inside
  the Needle (drop tower)  135 m landmark, catapult pad at its foot
  the Maw                  rock mountain cut by a slot canyon with a toothed portal
  the Gutter               dry log-flume channel: a ground-level slot run and trench cover
  blimp + balloons         cover in the upper air (60-115 m)

    python3 tools/speed-maps/build_screamline.py                 # build + pad check + previews + install into SPEED
    python3 tools/speed-maps/build_screamline.py --no-install    # build + previews only
    python3 tools/speed-maps/build_screamline.py --fast          # no AO bake, half-size previews (iteration)
    python3 tools/speed-maps/build_screamline.py --check         # also run mapforge.check

Uses the mapforge toolkit (~/ashfall/tools/mapforge) read-only. It never calls mapforge's install(), which targets
the old unity checkout; this script seals and indexes the map inside the SPEED checkout itself (after AMP SKY, so the
default map does not change). SPEED gravity is 9.8 m/s^2 both ways, so every pad arc is solved with g = 9.8.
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
SLUG, MAP_ID, TITLE, CREATOR = "screamline", "forge:screamline", "SCREAMLINE", "SPEED"
STAGE = os.path.join(HERE, "build", SLUG)                # gitignored staging (build/ is ignored repo-wide)
OUT = os.path.join(STAGE, "forge-" + SLUG)
EVIDENCE = os.path.expanduser("~/ashfall/campaign/speed/maps/" + SLUG)
PREVIEWS = os.path.join(EVIDENCE, "previews")
G = 9.8
TEXREV = 2
FAST = "--fast" in sys.argv
HALF = 230.0                                             # play square is -HALF..HALF
SUN_AZ, SUN_EL = 263.0, 24.0
MOON_AZ, MOON_EL = 74.0, 15.5
FOG = (0.70, 0.50, 0.47)
SEA_Y = -0.7

rng = np.random.default_rng(20261208)


# =============================================================================================== small helpers
def V(*a):
    return np.array(a if len(a) > 1 else a[0], float)


def unit(v):
    v = np.asarray(v, float)
    return v / max(np.linalg.norm(v), 1e-12)


def smoothstep(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0 + 1e-12), 0, 1)
    return t * t * (3 - 2 * t)


def colored(mesh, rgb):
    mesh.C[:, :3] = np.asarray(tg.rgb(rgb) if isinstance(rgb, str) else rgb, np.float32)
    return mesh


def M_place(pos, yaw=0.0, pitch=0.0, roll=0.0):
    """Local frame -> world: yaw clockwise from +z (Unity), then pitch about z, roll about x."""
    return translate(*pos) @ rot_y(yaw) @ rot_z(pitch) @ rot_x(roll)


def P(Mx, p):
    return tuple(float(v) for v in (Mx @ np.array([p[0], p[1], p[2], 1.0]))[:3])


def yaw_to(src, dst):
    return math.degrees(math.atan2(dst[0] - src[0], dst[2] - src[2]))


def along(mesh, p0, p1):
    """Orient a mesh built along +y (from y=0) so it runs from p0 to p1."""
    p0 = np.asarray(p0, float); p1 = np.asarray(p1, float)
    d = p1 - p0
    R = np.eye(4)
    R[:3, :3] = look_rotation(d / np.linalg.norm(d)) @ rot_x(90)[:3, :3]
    return mesh.transform(translate(*p0) @ R)


def cyl_between(p0, p1, r, seg=8, caps=False, r_top=None):
    L = float(np.linalg.norm(np.asarray(p1, float) - np.asarray(p0, float)))
    return along(mf.cylinder(r, L, seg, caps, r_top), p0, p1)


def resample(path, ds):
    """Uniform arc-length resampling of an open polyline."""
    p = np.asarray(path, float)
    seg = np.linalg.norm(np.diff(p, axis=0), axis=1)
    s = np.concatenate([[0], np.cumsum(seg)])
    n = max(2, int(round(s[-1] / ds)) + 1)
    t = np.linspace(0, s[-1], n)
    return np.stack([np.interp(t, s, p[:, k]) for k in range(3)], 1)


def frame_sweep(path, prof, b, n, closed_profile=True, orient="poly", row_colors=None, u0=0.0, flat="strip"):
    """Sweep a 2D profile [(side, up)...] along a path with explicit side/up frames (b, n).
    orient: "poly" = faces point out of the closed profile polygon (any shape) | "n" = faces point along +n."""
    prof = np.asarray(prof, float)
    pr = np.concatenate([prof, prof[:1]]) if closed_profile else prof
    k = len(pr); rows = len(path)
    Pv = (path[:, None, :] + b[:, None, :] * pr[None, :, 0:1] + n[:, None, :] * pr[None, :, 1:2]).reshape(-1, 3)
    sl = u0 + np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))])
    pl = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(pr, axis=0), axis=1))])
    UV = np.stack(np.meshgrid(sl, pl, indexing="ij"), -1).reshape(-1, 2)
    r, c = np.meshgrid(np.arange(rows - 1), np.arange(k - 1), indexing="ij")
    a = r * k + c; bb = a + 1; d = a + k; e = d + 1
    I = np.concatenate([np.stack([a, d, e], -1).reshape(-1, 3), np.stack([a, e, bb], -1).reshape(-1, 3)])
    seg = np.concatenate([r.reshape(-1), r.reshape(-1)]); col = np.concatenate([c.reshape(-1), c.reshape(-1)])
    tri = Pv[I]
    fn = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    if orient == "poly":
        x, y = prof[:, 0], prof[:, 1]
        ccw = np.sum(x * np.roll(y, -1) - np.roll(x, -1) * y) > 0
        ed = pr[1:] - pr[:-1]
        out2 = np.stack([ed[:, 1], -ed[:, 0]], 1) * (1.0 if ccw else -1.0)
        want = b[seg] * out2[col, 0:1] + n[seg] * out2[col, 1:2]
    else:
        want = n[seg]
    fl = (fn * want).sum(1) < 0
    I[fl] = I[fl][:, ::-1]
    if flat == "strip":
        base = col[:, None] * (rows * 2) + (I // k) * 2 + ((I % k) - col[:, None])
        Pg = Pv.reshape(rows, k, 3); UVg = UV.reshape(rows, k, 2)
        P2 = np.stack([Pg[:, :-1], Pg[:, 1:]], 2).transpose(1, 0, 2, 3).reshape(-1, 3)
        UV2 = np.stack([UVg[:, :-1], UVg[:, 1:]], 2).transpose(1, 0, 2, 3).reshape(-1, 2)
        if orient == "poly":
            nrm = b[None, :, :] * out2[:, None, 0:1] + n[None, :, :] * out2[:, None, 1:2]
        else:
            nrm = np.broadcast_to(n[None], (k - 1, rows, 3)).copy()
        nrm = nrm / np.maximum(np.linalg.norm(nrm, axis=2, keepdims=True), 1e-9)
        N2 = np.repeat(nrm[:, :, None, :], 2, axis=2).reshape(-1, 3)
        m = mf.Mesh(P2, base, N2, UV2)
        if row_colors is not None:
            m.C[:, :3] = np.tile(np.repeat(np.asarray(row_colors, np.float32), 2, axis=0), (k - 1, 1))
        return m
    m = mf.Mesh(Pv, I, None, UV)
    if row_colors is not None:
        m.C[:, :3] = np.repeat(np.asarray(row_colors, np.float32), k, axis=0)
    return m.flat() if flat else m


# =============================================================================================== custom textures
def _canvas(size=512, seed=0, color="#d6cab2", stain="#8d7a62", rev=TEXREV, **_):
    """Weathered tent canvas: soft mottling, water stains running down, a few sewn patches. Vertex colour paints it."""
    X, Y = nz.grid(size)
    m = tg.n01(size, 3, 5, seed, warp=0.6)
    streak = tg.norm(nz.fbm2(X * 9, Y * 1.2, 4, seed=seed + 3, period=9))
    stain_m = tg.smooth(0.55, 0.85, tg.n01(size, 2, 4, seed + 5, warp=1.0)) * (0.55 + 0.45 * streak)
    a = tg.rgb(color) * (0.86 + 0.16 * m[..., None]) * (0.95 + 0.07 * streak[..., None])
    a = tg.mix(a, tg.rgb(stain) * np.ones_like(a), stain_m * 0.6)
    soot = tg.smooth(0.55, 0.90, tg.n01(size, 3, 4, seed + 9, warp=1.2)) * (0.15 + 0.85 * streak)   # mildew and soot, in runs
    a = a * (1 - 0.30 * soot[..., None])
    h = m * 0.25
    r2 = np.random.default_rng(seed + 11)
    for _i in range(5):                                       # patches: lighter/darker rectangles with a stitched rim
        cx, cy = r2.uniform(0.1, 0.9, 2); w, hh = r2.uniform(0.05, 0.11, 2)
        dx = np.abs((X - cx + 0.5) % 1 - 0.5) / w; dy = np.abs((Y - cy + 0.5) % 1 - 0.5) / hh
        d = np.maximum(dx, dy)
        inside = 1 - tg.smooth(0.92, 1.0, d)
        rim = (1 - tg.smooth(0.0, 0.08, np.abs(d - 0.9))) * 0.6
        tone = r2.uniform(0.82, 1.1)
        a = a * (1 - inside[..., None]) + a * tone * inside[..., None]
        a = a * (1 - 0.35 * rim[..., None])
        h = h + inside * 0.25
    return tg.out(a, h, 0.86, 0.0, 0.9 + 0.1 * m)


def _stripes(size=512, seed=0, a_color="#d6cab2", b_color="#8a2028", stripes=2, stain="#6a5a4c", rev=TEXREV, **_):
    """Broad awning stripes across U with soft, bled edges and grime. No fine pattern (shimmer-safe)."""
    X, Y = nz.grid(size)
    m = tg.n01(size, 3, 5, seed, warp=0.6)
    wob = (tg.n01(size, 6, 3, seed + 2) - 0.5) * 0.012
    s = np.sin((X + wob) * stripes * 2 * np.pi)
    t = tg.smooth(-0.12, 0.12, s)
    a = tg.mix(tg.rgb(b_color) * np.ones((size, size, 3)), tg.rgb(a_color) * np.ones((size, size, 3)), t)
    streak = tg.norm(nz.fbm2(X * 1.2, Y * 8, 4, seed=seed + 3, period=8))
    stain_m = tg.smooth(0.5, 0.9, tg.n01(size, 2, 4, seed + 5, warp=1.0))
    a = a * (0.80 + 0.20 * m[..., None]) * (0.90 + 0.10 * streak[..., None])
    a = tg.mix(a, tg.rgb(stain) * np.ones_like(a), stain_m * 0.5)
    soot = tg.smooth(0.52, 0.90, tg.n01(size, 3, 4, seed + 9, warp=1.2)) * (0.15 + 0.85 * streak)    # mildew and soot, in runs
    a = a * (1 - 0.34 * soot[..., None])
    return tg.out(a, m * 0.2, 0.84, 0.0, 0.92 + 0.08 * m)


def _checker(size=512, seed=0, a_color="#b9ae98", b_color="#1b181d", checks=4, rev=TEXREV, **_):
    """Punk checkerboard paint on boards: big squares, chipped and scuffed."""
    X, Y = nz.grid(size)
    cx = np.floor(X * checks * 2); cy = np.floor(Y * checks * 2)
    k = ((cx + cy) % 2)
    ex = np.abs(((X * checks * 2) % 1) - 0.5); ey = np.abs(((Y * checks * 2) % 1) - 0.5)
    edge = tg.smooth(0.44, 0.5, np.maximum(ex, ey))
    m = tg.n01(size, 4, 5, seed, warp=0.5)
    chip = np.maximum(tg.smooth(0.52, 0.74, tg.n01(size, 9, 5, seed + 1, warp=0.8)),
                      tg.smooth(0.55, 0.8, tg.n01(size, 2, 4, seed + 4, warp=1.0)) * 0.8)      # whole worn-through patches
    a = tg.mix(tg.rgb(b_color) * np.ones((size, size, 3)), tg.rgb(a_color) * np.ones((size, size, 3)), k[..., None])
    a = a * (0.74 + 0.3 * m[..., None])
    a = tg.mix(a, tg.rgb("#6b5648") * np.ones_like(a), np.clip(chip * 0.7 + edge * 0.25, 0, 1))
    return tg.out(a, m * 0.3 - edge * 0.3 - chip * 0.2, 0.6 + 0.25 * chip, 0.0, 1 - 0.2 * edge)


def _fair_ground(size=512, seed=0, color="#716965", light="#8c827b", rev=TEXREV, **_):
    """Sun-bleached fairground tarmac: fine aggregate, pale grit, hairline cracks. Deliberately even, so the 7 m tile
    does not read as a grid from the air; tar patches and worn lanes are painted into the terrain vertices."""
    m = tg.n01(size, 5, 5, seed, warp=0.7)
    fine = tg.n01(size, 28, 3, seed + 1)
    grit = tg.smooth(0.62, 0.8, tg.n01(size, 40, 2, seed + 5))
    cr = tg._cracks(size, seed + 7, density=7, width=0.005)
    a = tg.rgb(color) * (0.93 + 0.12 * m[..., None]) * (0.94 + 0.10 * fine[..., None])
    a = tg.mix(a, tg.rgb(light) * np.ones_like(a), grit * 0.35)
    a = a * (1 - 0.45 * cr[..., None])
    return tg.out(a, m * 0.2 + fine * 0.25 - cr * 0.6, 0.86, 0.0, 1 - 0.25 * cr)


def _paint_steel(size=512, seed=0, color="#d9d2c6", chip="#5a3a2c", rev=TEXREV, **_):
    """Pale ride paint over steel: runs of rust from chipped spots, sun-bleached blotches. Vertex colour paints it."""
    X, Y = nz.grid(size)
    m = tg.n01(size, 3, 5, seed, warp=0.5)
    # chips: small flecks that gather along the rust runs. (Large warped blobs read as camouflage, not as wear.)
    chips = tg.smooth(0.66, 0.80, tg.n01(size, 17, 4, seed + 1, warp=0.5))
    run = tg.norm(nz.fbm2(X * 10, Y * 1.0, 4, seed=seed + 2, period=10))
    runs = tg.smooth(0.34, 0.74, tg.n01(size, 3, 4, seed + 3)) * tg.smooth(0.35, 0.9, run)
    grime = tg.smooth(0.45, 0.85, tg.n01(size, 2, 4, seed + 6, warp=1.1))                       # soot and salt film
    a = tg.rgb(color) * (0.80 + 0.22 * m[..., None]) * (1 - 0.13 * grime[..., None])
    a = tg.mix(a, tg.rgb(chip) * np.ones_like(a), np.clip(chips * (0.35 + 0.9 * runs) + runs * 0.80, 0, 1))
    return tg.out(a, m * 0.15 - chips * 0.5, 0.42 + 0.4 * chips + 0.1 * runs, chips * 0.5, 1 - 0.15 * chips)


SPRAY_COLS = ["#ff2e88", "#c8ff2e", "#efe6d2", "#151217", "#7dffd0"]          # pink, volt, bone, soot, mint
SPRAY_CELLS = [(0, "skull"), (1, "cross"), (2, "crown"), (0, "bolt"), (4, "eye"), (1, "arrow"), (0, "spiral"), (2, "star"),
               (3, "scorch"), (0, "heart"), (2, "grin"), (1, "chevrons"), (4, "target"), (3, "skid"), (0, "bomb"), (3, "scorch2")]


def _spray(size=1024, seed=0, rev=TEXREV, **_):
    """Atlas of 16 sprayed glyphs (4 x 4): abstract punk marks, no letters or numbers. Alpha is the stencil; overspray
    speckle and drips come from noise. Each cell is filled with one flat colour so mips do not bleed."""
    from PIL import Image, ImageDraw, ImageFilter
    cell = size // 4
    S = cell * 3                                                # draw each glyph 3x, then shrink
    r2 = np.random.default_rng(seed + 5)
    alb = np.zeros((size, size, 3)); alpha = np.zeros((size, size)); emi = np.zeros((size, size, 3))

    def pts(seq):
        return [(S * x, S * y) for x, y in seq]

    for k, (ci, name) in enumerate(SPRAY_CELLS):
        im = Image.new("L", (S, S), 0); d = ImageDraw.Draw(im)
        w = int(S * 0.055)

        def line(seq, width=w):
            d.line(pts(seq), fill=255, width=width, joint="curve")
            for x, y in seq:
                d.ellipse([S * x - width / 2, S * y - width / 2, S * x + width / 2, S * y + width / 2], fill=255)

        def ell(cx, cy, rx, ry, fill=255, width=0):
            box = [S * (cx - rx), S * (cy - ry), S * (cx + rx), S * (cy + ry)]
            if width:
                d.ellipse(box, outline=fill, width=width)
            else:
                d.ellipse(box, fill=fill)

        if name == "skull":
            ell(0.5, 0.42, 0.25, 0.24); d.rectangle([S * 0.36, S * 0.52, S * 0.64, S * 0.76], fill=255)
            ell(0.40, 0.44, 0.07, 0.08, 0); ell(0.60, 0.44, 0.07, 0.08, 0)
            d.polygon(pts([(0.5, 0.52), (0.46, 0.60), (0.54, 0.60)]), fill=0)
            for x in (0.43, 0.50, 0.57):
                d.line(pts([(x, 0.66), (x, 0.77)]), fill=0, width=int(S * 0.018))
        elif name == "cross":
            line([(0.22, 0.22), (0.78, 0.78)], int(w * 1.3)); line([(0.78, 0.2), (0.22, 0.8)], int(w * 1.3))
        elif name == "crown":
            d.polygon(pts([(0.2, 0.7), (0.2, 0.34), (0.35, 0.52), (0.5, 0.24), (0.65, 0.52), (0.8, 0.34), (0.8, 0.7)]), fill=255)
            d.rectangle([S * 0.26, S * 0.58, S * 0.74, S * 0.63], fill=0)
        elif name == "bolt":
            d.polygon(pts([(0.58, 0.14), (0.3, 0.54), (0.47, 0.54), (0.38, 0.86), (0.72, 0.42), (0.54, 0.42)]), fill=255)
        elif name == "eye":
            d.polygon(pts([(0.14, 0.5), (0.32, 0.34), (0.5, 0.29), (0.68, 0.34), (0.86, 0.5), (0.68, 0.66), (0.5, 0.71), (0.32, 0.66)]), fill=255)
            ell(0.5, 0.5, 0.15, 0.15, 0); ell(0.5, 0.5, 0.07, 0.07, 255)
            for x in (0.3, 0.5, 0.7):
                line([(x, 0.24), (x + (x - 0.5) * 0.35, 0.14)], int(w * 0.6))
        elif name == "arrow":
            line([(0.16, 0.5), (0.74, 0.5)], int(w * 1.3))
            d.polygon(pts([(0.86, 0.5), (0.62, 0.28), (0.62, 0.72)]), fill=255)
        elif name == "spiral":
            th = np.linspace(0, 5.2 * np.pi, 120)
            line([(0.5 + (0.03 + 0.021 * t) * math.cos(t), 0.5 + (0.03 + 0.021 * t) * math.sin(t)) for t in th], int(w * 0.9))
        elif name == "star":
            a = [(-90 + 36 * i) for i in range(10)]
            d.polygon(pts([(0.5 + (0.36 if i % 2 == 0 else 0.15) * math.cos(math.radians(t)),
                            0.5 + (0.36 if i % 2 == 0 else 0.15) * math.sin(math.radians(t))) for i, t in enumerate(a)]), fill=255)
        elif name in ("scorch", "scorch2"):
            for _i in range(26):
                cx, cy = 0.5 + r2.normal(0, 0.13, 2); rr = r2.uniform(0.04, 0.15)
                ell(float(np.clip(cx, 0.2, 0.8)), float(np.clip(cy, 0.2, 0.8)), rr, rr * r2.uniform(0.6, 1.0))
        elif name == "heart":
            ell(0.38, 0.38, 0.15, 0.15); ell(0.62, 0.38, 0.15, 0.15)
            d.polygon(pts([(0.235, 0.43), (0.765, 0.43), (0.5, 0.80)]), fill=255)
            d.line(pts([(0.5, 0.26), (0.44, 0.44), (0.56, 0.52), (0.48, 0.72)]), fill=0, width=int(S * 0.022))   # broken
        elif name == "grin":
            d.pieslice([S * 0.14, S * 0.02, S * 0.86, S * 0.74], 8, 172, fill=255)
            for x in np.linspace(0.24, 0.76, 7):
                d.polygon(pts([(x - 0.035, 0.4), (x + 0.035, 0.4), (x, 0.52)]), fill=0)
        elif name == "chevrons":
            for x in (0.22, 0.42, 0.62):
                line([(x, 0.24), (x + 0.2, 0.5), (x, 0.76)], int(w * 1.1))
        elif name == "target":
            ell(0.5, 0.5, 0.34, 0.34, 255, int(w * 1.0)); ell(0.5, 0.5, 0.2, 0.2, 255, int(w * 0.9)); ell(0.5, 0.5, 0.07, 0.07)
        elif name == "skid":
            for off in (-0.1, 0.1):
                th = np.linspace(-0.5, 0.5, 30)
                line([(0.5 + 0.44 * math.sin(t * 1.9), 0.5 + off + 0.25 * t + 0.1 * math.cos(t * 3.0)) for t in th], int(w * 0.85))
        elif name == "bomb":
            ell(0.46, 0.58, 0.24, 0.24); d.rectangle([S * 0.52, S * 0.28, S * 0.62, S * 0.40], fill=255)
            line([(0.58, 0.28), (0.66, 0.18), (0.76, 0.2)], int(w * 0.5))
            for t in range(0, 360, 60):
                line([(0.80 + 0.03 * math.cos(math.radians(t)), 0.2 + 0.03 * math.sin(math.radians(t))),
                      (0.80 + 0.08 * math.cos(math.radians(t)), 0.2 + 0.08 * math.sin(math.radians(t)))], int(w * 0.3))
        if not name.startswith("scorch") and name != "skid":                      # paint runs down from the stencil
            arr0 = np.asarray(im)
            for _i in range(5):
                x = int(r2.uniform(0.25, 0.75) * S); col = np.flatnonzero(arr0[:, x] > 128)
                if len(col):
                    y0 = col[-1]; ln = int(r2.uniform(0.04, 0.16) * S); ww = int(S * r2.uniform(0.012, 0.022))
                    d.rounded_rectangle([x - ww, y0 - 4, x + ww, min(y0 + ln, int(S * 0.94))], radius=ww, fill=255)
        im = im.filter(ImageFilter.GaussianBlur(S * 0.006)).resize((cell, cell), Image.LANCZOS)
        a = np.asarray(im, np.float64) / 255.0
        nse = tg.n01(cell, 48, 2, seed + 17 * k)                                    # overspray speckle on the edge
        blot = tg.n01(cell, 6, 3, seed + 31 * k)
        soft = np.asarray(Image.fromarray((a * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(cell * 0.03)), np.float64) / 255.0
        a = np.clip(a * (0.78 + 0.5 * blot) + soft * (nse - 0.42) * 1.4, 0, 1)
        if name.startswith("scorch") or name == "skid":
            a = np.clip(soft * 1.5 * (0.35 + 0.9 * blot) + soft * (nse - 0.5), 0, 1)
        yy, xx = np.mgrid[0:cell, 0:cell] / float(cell)
        a = a * np.clip(np.minimum(np.minimum(xx, 1 - xx), np.minimum(yy, 1 - yy)) / 0.05, 0, 1)      # clean cell border
        r, c = divmod(k, 4)
        sl = (slice(r * cell, (r + 1) * cell), slice(c * cell, (c + 1) * cell))
        col = tg.rgb(SPRAY_COLS[ci])
        alb[sl] = col * (0.86 + 0.2 * blot[..., None]); alpha[sl] = a
        if ci in (0, 1, 4):
            emi[sl] = col * 0.34
    return tg.out(alb, alpha * 0.2, 0.7, 0.0, 1.0, emission=emi, alpha=alpha)


CUSTOM = {"sl_spray": _spray, "sl_canvas": _canvas, "sl_stripes": _stripes, "sl_checker": _checker, "sl_ground": _fair_ground,
          "sl_paint_steel": _paint_steel}
tg.GENERATORS.update(CUSTOM)


def _code_hash(fn):
    import inspect
    return hashlib.sha1(inspect.getsource(fn).encode()).hexdigest()[:10]


def custom_mat(name, gen, tile, size=512, params=None, **kw):
    p = {"rev": TEXREV, "code": _code_hash(CUSTOM[gen])}
    p.update(params or {})
    return mf.Material(name, gen=gen, params=p, tile=tile, size=size, **kw)


# =============================================================================================== sky panorama
def paint_sky(path, W=2048, H=1024):
    """Original equirectangular sky: a poisoned sunset in the west, a huge pale moon rising in the east, torn
    cloud streaks lit from below. Left edge = north, 1/4 across = east. The horizon line equals the fog colour."""
    from PIL import Image
    u = (np.arange(W) + 0.5) / W
    v = (np.arange(H) + 0.5) / H
    az = u[None, :] * 2 * np.pi
    el = (0.5 - v[:, None]) * np.pi
    ce = np.cos(el)
    dx = np.sin(az) * ce; dy = np.sin(el) * np.ones_like(az); dz = np.cos(az) * ce

    def dirv(a, e):
        a = math.radians(a); e = math.radians(e)
        return np.array([math.sin(a) * math.cos(e), math.sin(e), math.cos(a) * math.cos(e)])

    sv = dirv(SUN_AZ, SUN_EL); mv = dirv(MOON_AZ, MOON_EL)
    sdot = np.clip(dx * sv[0] + dy * sv[1] + dz * sv[2], -1, 1)
    mdot = np.clip(dx * mv[0] + dy * mv[1] + dz * mv[2], -1, 1)
    ang_s = np.arccos(sdot); ang_m = np.arccos(mdot)
    # 0 on the moon side .. 1 on the sun side, by azimuth only
    side = 0.5 + 0.5 * (dx * math.sin(math.radians(SUN_AZ)) + dz * math.cos(math.radians(SUN_AZ))) / np.maximum(ce, 1e-6)
    side = smoothstep(0.05, 0.95, side)[..., None]

    def sphere_fbm(x, y, z, seed, freqs=(1.6, 3.3, 6.9, 14.0, 29.0)):
        r = np.random.default_rng(seed)
        acc = np.zeros_like(x); amp = 0.5
        for f in freqs:
            dirs = r.normal(size=(5, 3)); dirs /= np.linalg.norm(dirs, axis=1, keepdims=True)
            ph = r.uniform(0, 2 * np.pi, 5)
            lay = np.zeros_like(x)
            for k in range(5):
                lay += np.sin(f * (x * dirs[k, 0] + y * dirs[k, 1] + z * dirs[k, 2]) + ph[k])
            acc += amp * lay / 5; amp *= 0.55
        return acc

    c = lambda *a: np.array(a, float)  # noqa: E731
    fog = c(*FOG)
    zen = c(0.07, 0.08, 0.22)
    hi_sun, hi_moon = c(0.30, 0.16, 0.40), c(0.13, 0.16, 0.34)
    mid_sun, mid_moon = c(0.86, 0.42, 0.44), c(0.38, 0.33, 0.56)
    low_sun, low_moon = c(1.00, 0.66, 0.36), c(0.62, 0.48, 0.58)
    e = np.degrees(el)[..., None] * np.ones((1, W, 1))
    t_low = smoothstep(0.0, 9.0, e); t_mid = smoothstep(6.0, 30.0, e); t_hi = smoothstep(24.0, 62.0, e)
    low = low_moon * (1 - side) + low_sun * side
    mid = mid_moon * (1 - side) + mid_sun * side
    hi = hi_moon * (1 - side) + hi_sun * side
    sky = fog * (1 - t_low) + low * t_low
    sky = sky * (1 - t_mid) + mid * t_mid
    sky = sky * (1 - smoothstep(18.0, 46.0, e)) + hi * smoothstep(18.0, 46.0, e)
    sky = sky * (1 - t_hi) + zen * t_hi
    # the poison: a thin acid-green seam between the amber and the rose, on the sun side only
    seam = np.exp(-((e - 13.0) / 4.5) ** 2) * (0.25 + 0.75 * side) * 0.44
    sky = sky * (1 - seam) + c(0.58, 0.82, 0.44) * seam
    # sun glow
    glow = (0.55 * np.exp(-(ang_s / 0.36) ** 2) + 0.5 * np.exp(-(ang_s / 0.12) ** 2))[..., None]
    sky = sky + glow * c(1.0, 0.62, 0.30)

    # clouds: long torn streaks, squashed in elevation, thicker low in the sky
    n1 = sphere_fbm(dx, dy * 5.5, dz, 11)
    n2 = sphere_fbm(dx * 2.3, dy * 9.0, dz * 2.3, 23)
    zone = smoothstep(2.0, 9.0, e[..., 0]) * (1 - smoothstep(34.0, 66.0, e[..., 0]))
    cm = smoothstep(-0.04, 0.26, n1 + 0.45 * n2) * zone
    under = np.clip(0.5 - 0.5 * np.gradient(n1 + 0.45 * n2, axis=0) * 60, 0, 1)        # lit from below
    near_sun = np.exp(-(ang_s / 1.25) ** 2)
    cloud_dark = (c(0.13, 0.10, 0.22) * (1 - side) + c(0.22, 0.09, 0.19) * side)
    cloud_lit = (c(0.58, 0.50, 0.66) * (1 - side) + c(1.00, 0.56, 0.42) * side)
    lit = (under * (0.35 + 0.65 * near_sun))[..., None]
    ccol = cloud_dark * (1 - lit) + cloud_lit * lit
    sky = sky * (1 - 0.86 * cm[..., None]) + ccol * (0.86 * cm[..., None])

    # stars: sparse, high and away from the sun
    r = np.random.default_rng(5)
    stars = (r.random((H, W)) > 0.9994).astype(float) * smoothstep(20.0, 55.0, e[..., 0]) * (1 - side[..., 0]) * (1 - cm)
    sky = sky + stars[..., None] * 0.55

    # moon: a huge low sick-pale disc with a hard edge, dark seas and bright ray craters. Nothing passes in front
    # of it: at 5.7 px per degree every soft thing on the moon reads as blur.
    mr = math.radians(7.2)
    px_ = math.radians(360.0 / W)
    disc = smoothstep(mr + 0.6 * px_, mr - 0.6 * px_, ang_m)
    # local disc coordinates (east, up) in units of the radius
    ea = np.array([math.cos(math.radians(MOON_AZ)), 0.0, -math.sin(math.radians(MOON_AZ))])
    upv = np.cross(mv, ea); upv /= np.linalg.norm(upv)
    mx_ = (dx * ea[0] + dy * ea[1] + dz * ea[2]) / math.sin(mr)
    my_ = (dx * upv[0] + dy * upv[1] + dz * upv[2]) / math.sin(mr)
    # seas: ragged plains of unequal size, lopsided on purpose (round blobs or a symmetric set read as a cartoon face)
    seas = np.zeros_like(mx_)
    warp = 0.10 * nz.fbm2(mx_ * 3.1 + 7.0, my_ * 3.1 - 2.0, 3, seed=43)
    cut = nz.fbm2(mx_ * 5.3 - 1.0, my_ * 5.3 + 4.0, 3, seed=47)
    for (sx_, sy_, ax_, ay_, rot_) in ((-0.28, 0.20, 0.46, 0.30, 32.0), (0.36, -0.34, 0.27, 0.17, -34.0), (0.46, 0.40, 0.15, 0.11, 10.0), (-0.34, -0.50, 0.12, 0.09, 60.0)):
        cr_, sr_ = math.cos(math.radians(rot_)), math.sin(math.radians(rot_))
        u_ = ((mx_ - sx_) * cr_ + (my_ - sy_) * sr_) / ax_
        v_ = (-(mx_ - sx_) * sr_ + (my_ - sy_) * cr_) / ay_
        dd = np.hypot(u_, v_) + warp / min(ax_, ay_) + 0.22 * cut
        seas = np.maximum(seas, smoothstep(1.0, 0.86, dd))
    rays = np.zeros_like(mx_)
    for (cx_, cy_, cr_) in ((0.50, -0.56, 0.07), (-0.62, 0.10, 0.05), (0.02, 0.74, 0.045)):
        dd = np.hypot(mx_ - cx_, my_ - cy_)
        rays = np.maximum(rays, smoothstep(cr_ * 1.25, cr_ * 0.9, dd) * (1 - 0.6 * smoothstep(cr_ * 0.7, cr_ * 0.45, dd)))
    limb = np.clip(1 - (ang_m / mr) ** 2, 0, 1) ** 0.5
    mcol = c(0.96, 0.95, 0.80) * (1 - 0.17 * seas[..., None]) * (0.80 + 0.20 * limb[..., None])
    mcol = mcol * (1 - rays[..., None]) + c(1.0, 1.0, 0.92) * rays[..., None]
    halo = (0.20 * np.exp(-(ang_m / 0.22) ** 2) + 0.16 * np.exp(-((ang_m - mr) / 0.035) ** 2) * (ang_m > mr))[..., None]
    sky = sky + halo * c(0.70, 0.86, 0.72)
    vis = disc[..., None]
    sky = sky * (1 - vis) + mcol * vis
    # sun disc on top of everything
    sd = smoothstep(math.radians(1.9), math.radians(1.5), ang_s)[..., None]
    sky = sky * (1 - sd) + c(1.0, 0.93, 0.74) * sd

    # far shore silhouettes on the land side (east half) and a low spit in the west; they sit in the haze
    a_deg = np.degrees(az)[0]
    ridge = (1.6 + 1.3 * np.abs(np.sin(np.radians(a_deg) * 3.0 + 0.4)) + 0.8 * np.sin(np.radians(a_deg) * 7.0 - 1.1)
             + 0.5 * np.cos(np.radians(a_deg) * 13.0 + 0.7) + 0.3 * np.sin(np.radians(a_deg) * 29.0))
    land = smoothstep(200.0, 170.0, a_deg) * smoothstep(-10.0, 20.0, a_deg) + smoothstep(330.0, 352.0, a_deg)
    ridge = ridge * (0.35 + 0.65 * np.clip(land, 0, 1))
    rm = smoothstep(ridge[None, :] + 0.25, ridge[None, :] - 0.15, e[..., 0]) * smoothstep(-0.6, 0.0, e[..., 0])
    rcol = fog * 0.62 + c(0.05, 0.03, 0.10)
    sky = sky * (1 - 0.8 * rm[..., None]) + rcol * (0.8 * rm[..., None])

    # horizon haze = fog colour exactly on the line; below it the sea/haze darkens gently
    hz = np.exp(-(e / 2.2) ** 2) * (e >= 0)
    sky = sky * (1 - 0.8 * hz) + (fog * (1 - 0.35 * side) + low_sun * 0.35 * side) * (0.8 * hz)
    below = smoothstep(0.0, -40.0, e)
    sea = fog * (1 - below) + c(0.20, 0.17, 0.26) * below
    sky = np.where(e >= 0, sky, sea)
    sky = np.clip(sky + r.uniform(-0.004, 0.004, sky.shape), 0, 1)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    Image.fromarray((sky * 255 + 0.5).astype(np.uint8), "RGB").save(path, quality=90)
    return sky


# =============================================================================================== scene + materials
s = mf.Scene(SLUG, title=TITLE, creator=CREATOR, env="golden_hour")
s.bounds(-HALF, -HALF, HALF, HALF)

ground_m = custom_mat("fairground_asphalt_concrete", "sl_ground", 7.0, bump=0.45, normal=0.5)
rock_m = mf.mat.rock(color="#8b7873", dark="#54454c", light="#bfa794", tile=16, normal=0.8, name="maw_rock_stone")
sand_m = mf.mat.sand(color="#b39c86", dark="#8a7468", ripples=0.05, tile=9, normal=0.2, roughness=0.7, name="tide_sand_soil")
timber = mf.mat.wood_planks(color="#6c5a4e", dark="#33282a", planks=8, tile=2.4, normal=0.25, name="trestle_timber_wood")
canvas = custom_mat("tent_canvas_fabric", "sl_canvas", 6.0, bump=0.3, normal=0.4, cull="off")
stripes = custom_mat("awning_stripes_fabric", "sl_stripes", 4.0, bump=0.3, normal=0.3, cull="off")
checker = custom_mat("checker_boards_wood", "sl_checker", 4.0, bump=0.4, normal=0.4)          # 0.5 m squares
scrap = mf.mat.corrugated(color="#c9c2b8", rust=0.62, tile=2.6, normal=0.6, name="scrap_sheet_metal")   # vertex colour paints it
spray = custom_mat("spray_paint_decal", "sl_spray", 1.0, size=1024, normal=0.0, transparency="cutout", alpha_cutoff=0.42,
                   roughness=0.7, emission_map=False, jpg=False)
steel = custom_mat("ride_paint_metal", "sl_paint_steel", 5.0, bump=0.4, normal=0.5, metallic=0.25)
conc = mf.mat.concrete(color="#8d8580", dirt="#514a4e", stains=0.6, cracks=0.2, seams=1, tile=5, normal=0.5, name="flume_concrete")
dark_m = mf.mat.flat("#231f26", roughness=0.55, metallic=0.2, name="black_iron_metal")
water_m = mf.mat.water(color="#5d6f82", deep="#4c5d72", roughness=0.10, tile=88, normal=0.22, name="tide_water")
slime_m = mf.Material("slime_water", gen="water", params={"color": "#b6f04a", "deep": "#3f7a2a", "roughness": 0.1}, tile=10,
                      emission="#8fdc3a", energy=0.55, normal=0.25)
volt = mf.mat.neon("#c8ff2e", 1.5, name="pad_jump_glow")
pink = mf.mat.neon("#ff2e88", 1.5, name="neon_hot_pink")
amber = mf.mat.neon("#ffc04a", 1.4, name="bulb_amber")
ghost = mf.mat.neon("#7dffd0", 1.2, name="ghost_light")

BONE = (0.78, 0.72, 0.61)
OXBLOOD = (0.50, 0.11, 0.14)
SEAGREEN = (0.22, 0.44, 0.41)
REDLEAD = (0.64, 0.25, 0.16)
MUSTARD = (0.70, 0.52, 0.17)
INK = (0.16, 0.14, 0.18)
HOTPINK = (0.92, 0.20, 0.52)
TEAL = (0.17, 0.36, 0.43)
RUST = (0.46, 0.27, 0.18)
SOOT = (0.24, 0.21, 0.23)

TERRAIN = None
GRIMY = set()


def grime(mesh, amt=1.0):
    """Years of salt, soot and rust in the vertex colours: big world-space blotches that go warm-brown, and a dark
    splash band where things meet the ground. Costs no triangles; the textures carry the fine dirt."""
    p = mesh.P.astype(np.float64)
    n1 = nz.fbm2((p[:, 0] + 0.31 * p[:, 1]) / 13.0, (p[:, 2] - 0.27 * p[:, 1]) / 13.0, 3, seed=61)
    n2 = nz.fbm2((p[:, 0] - 0.5 * p[:, 1]) / 3.7, (p[:, 2] + 0.4 * p[:, 1]) / 3.7, 2, seed=67)
    dark = smoothstep(-0.15, 0.55, n1 + 0.35 * n2) * amt
    k = (1 - 0.20 * dark)[:, None] * (1 - dark[:, None] * (1 - np.array([1.0, 0.92, 0.82])))
    if TERRAIN is not None:
        rel = p[:, 1] - np.maximum(TERRAIN.height_at(p[:, 0], p[:, 2]), SEA_Y)
        splash = (1 - smoothstep(0.1, 2.6, rel)) * (rel > -1.5) * amt
        k = k * (1 - 0.24 * splash)[:, None]
    mesh.C[:, :3] = (mesh.C[:, :3] * k).astype(np.float32)
    return mesh


def add(mesh, mat, collide="mesh", grimy=None, **kw):
    if grimy or (grimy is None and mat in GRIMY):
        grime(mesh)
    return s.add(mesh, mat, collide=collide, **kw)


GRIMY.update([steel, timber, checker, stripes, canvas, scrap, conc])


# =============================================================================================== environment
SKY_FILE = "sky_screamline.jpg"
s.env.sky(mode="panorama", panorama=SKY_FILE, sunGlow=0.0, energy=1.0, yaw=0.0,
          zenith=(0.10, 0.12, 0.30), horizon=FOG, nadir=(0.20, 0.17, 0.26))
s.env.sun(azimuth=SUN_AZ, elevation=SUN_EL, color="#ffc27c", intensity=1.25, shadows=True, shadowStrength=0.72)
s.env.ambient(sky="#9a94b8", equator="#8c7786", ground="#4a3a40", intensity=1.18)
s.env.fog(density=0.0017, color=FOG)
s.env.reflections(1.0)
s.env.data["reflections"]["probe"] = [0.0, 175.0, -60.0]        # above everything: glossy things mirror the sky, not the midway
s.env.light_pool(max=6, distance=60)
SUN_DIR = np.array(s.env.sun_dir())

# =============================================================================================== layout
GATE_X, MID_Z = 204.0, 10.0                    # east gate; the midway boulevard runs west along z = MID_Z
WHEEL_C = V(-158.0, 64.0, 10.0); WHEEL_R = 55.0
TENT_C = (-10.0, 88.0); TENT_R = 44.0
NEEDLE = (132.0, -122.0)
MAW_C = (-163.0, -148.0); MAW_TOP = (-150.0, -131.0)
STAGE_C = (0.0, -150.0)
SHORE_X = -172.0
# the Maw canyon: an arc of radius 116 about (-88, -72); the coaster runs along the same arc
CANYON = [(-88 - 116 * math.sin(math.radians(a)), -72 - 116 * math.cos(math.radians(a))) for a in range(4, 90, 4)]
GUTTER = [(-84, -150), (-52, -118), (-8, -98), (44, -84), (88, -52), (108, 0), (100, 52), (74, 96), (62, 128)]
GUT = mf.catmull_rom([(x, 0, z) for x, z in GUTTER], 8)
POND_A, POND_B = (-90.0, -154.0), (60.0, 136.0)
MAW_FACE_A = 17.0
GUT_SPAWN = GUT[int(np.argmin(np.hypot(GUT[:, 0] - 44.0, GUT[:, 2] + 84.0)))]
GUT_LOOT = GUT[int(np.argmin(np.hypot(GUT[:, 0] - 44.0, GUT[:, 2] + 84.0))) + 2]
GUT_BRIDGE = GUT[int(np.argmin(np.hypot(GUT[:, 0] - 106.6, GUT[:, 2] - MID_Z)))]
BLIMP_M = translate(98.0, 106.0, 122.0) @ rot_y(62.0) @ rot_x(5.0)
AXLE_DECK_Y = 69.5

# coaster centre line (deck height), clockwise seen from above; closed
TRACK_CTRL = [
    # west run, north over the tide flats: two sea hills
    (-204, 9, -72), (-204, 14, -40), (-204, 30, -5), (-204, 11, 35), (-204, 24, 75), (-204, 13, 110),
    # north-west turn, brake run, station
    (-197.5, 12, 143), (-178.8, 13, 170.8), (-151, 14, 189.5), (-118, 14, 196), (-70, 14, 196), (-20, 14, 196),
    (40, 14, 196),
    # lift hill
    (70, 36.4, 196), (100, 58.7, 196), (130, 81.1, 196),
    # crest turn
    (160, 98, 196), (186.9, 97, 184.9), (198, 94, 158),
    # first drop, then a camelback that crests over the gate axis
    (198, 86, 146), (198, 64, 130), (198, 41, 114), (198, 22, 100), (198, 12, 88), (198, 9, 72),
    (198, 18, 50), (198, 36, 30), (198, 44, 10), (198, 36, -10), (198, 20, -32), (198, 11, -55), (198, 9, -80),
    (198, 10, -100),
    # banked turn round the Needle
    (198, 11, -122), (193, 13, -147.3), (178.7, 15, -168.7), (157.3, 16, -183), (132, 15, -188),
    # south straight (two vertical loops are spliced in)
    (105, 11, -188), (80, 8, -188), (62, 8, -188), (44, 8, -188), (25, 8, -188), (10, 8, -188), (-6, 8, -188),
    (-25, 8, -188), (-50, 9, -188), (-88, 9, -188),
    # the Maw canyon
    (-132.4, 9, -179.2), (-170, 10, -154), (-195.2, 10, -116.4),
]
LOOPS = [((62.0, 8.0, -188.0), 19.0, 7.0), ((-6.0, 8.0, -188.0), 17.0, -7.0)]     # (foot, radius, sideways shift)
HOOP_SPOTS = [(-204, 30, -5), (-204, 24, 75), (-178.8, 13, 170.8), (100, 58.7, 196), (198, 41, 114), (198, 44, 10),
              (198, 9, -80), (178.7, 15, -168.7), (105, 11, -188), (25, 8, -181), (-50, 9, -188)]


def coast_r(th):
    """Coast line of the island in the superellipse metric (x^4 + z^4)^(1/4), th = atan2(x, z)."""
    return 272 + 10 * np.sin(3 * th + 1.0) + 7 * np.sin(7 * th + 0.3) + 4 * np.sin(13 * th + 2.1)


def shore_x(z):
    return SHORE_X + 7 * np.sin(np.asarray(z) / 46.0) + 4 * np.sin(np.asarray(z) / 17.0 + 1.3)


# =============================================================================================== terrain
def build_terrain():
    t = mf.Terrain(size=960, res=3.0)
    land = lambda X, Z: smoothstep(-178, -120, X)                                  # noqa: E731  (no hills out at sea)
    t.fbm(amp=0.5, scale=70, octaves=3, seed=3)
    # the park stands on a tidal island: a strip of wind-cut dunes outside the fence, then a ragged coast and the sea.
    # (The first pass had 40 m hills out here; they read as smooth blobs. Low sharp-crested dunes and rock stacks
    # keep the horizon a clean line of water.)
    Dq = (t.X ** 4 + t.Z ** 4) ** 0.25
    THq = np.arctan2(t.X, t.Z)
    r0 = coast_r(THq)
    strip = smoothstep(236, 252, Dq) * land(t.X, t.Z)
    crest = 1 - np.abs(nz.fbm2((t.X + 0.6 * t.Z) / 46.0, (t.Z - 0.6 * t.X) / 17.0, 3, seed=5))      # long crests across the wind
    t.h += strip * (0.5 + 1.9 * crest ** 2.2)                                      # low: outside the fine square the mesh is 15 m, tall dunes read as blobs
    t.h = t.h * (1 - smoothstep(-30, -4, Dq - r0)) - 3.0 * smoothstep(-12, 12, Dq - r0)
    t.add(lambda X, Z: -1.6 * smoothstep(0, 34, shore_x(Z) - X))                   # beach down to the tide flat
    # the Maw: a sea-cliff headland
    t.plateau(MAW_C, 42, 52, falloff=22, noise=0.25, seed=9, cliff=0.85)
    t.ridged(amp=12, scale=40, seed=13, mask=t.radial(MAW_C, 34, 24))
    t.erode(4)
    t.flatten(MAW_TOP, 11, height=54, falloff=7)
    a_ = math.radians(MAW_FACE_A)                                                   # rock mass behind the carved face
    fwd = np.array([-math.cos(a_), math.sin(a_)]); side = np.array([fwd[1], -fwd[0]])
    base = canyon_point(MAW_FACE_A)[[0, 2]]
    df = (t.X - base[0]) * fwd[0] + (t.Z - base[1]) * fwd[1]
    dl = (t.X - base[0]) * side[0] + (t.Z - base[1]) * side[1]
    lat = np.where(dl < 0, 1 - smoothstep(35.0, 52.0, -dl), 1 - smoothstep(31.0, 41.0, dl))      # wider on the seaward side
    bm = smoothstep(-1.0, 5.0, df) * lat * (1 - smoothstep(34.0, 60.0, df))
    crag = 50.0 + 6.0 * nz.fbm2(t.X / 14.0, t.Z / 14.0, 3, seed=17)                                 # a broken skyline above the face
    t.h = np.where(bm > 0, np.maximum(t.h, crag * bm), t.h)
    t.road([(x, 2.0, z) for x, z in CANYON], width=18, falloff=10, paint=(0.94, 0.88, 0.84))
    # level ground where things stand
    t.road([(-150, 0.0, MID_Z), (236, 0.0, MID_Z)], width=36, falloff=14, paint=(1.12, 1.08, 1.05))
    t.flatten(TENT_C, 50, height=0.0, falloff=10)
    t.paint_radial(TENT_C, 40, (1.10, 0.95, 0.74), falloff=5)                      # sawdust
    t.flatten_rect(-125, 178, 95, 214, height=0.0, falloff=8)
    t.flatten_rect(-26, -172, 26, -128, height=0.0, falloff=8)
    t.flatten(NEEDLE, 28, height=0.0, falloff=8)
    t.flatten_rect(-176, -38, -126, 58, height=0.0, falloff=6)
    for c_, r_ in ((NEEDLE, 24), (STAGE_C, 30), ((-15, 170), 26), ((24, -34), 18)):
        t.paint_radial(c_, r_, (1.14, 1.10, 1.06), falloff=6)
    t.flatten_rect(198, -32, 234, 52, height=0.0, falloff=6)
    t.road([(236, 0.0, 7.5), (300, 0.8, 7.5), (479, 0.8, 7.5)], width=18, falloff=14)      # the causeway, the only way in
    # the Gutter: level kerb strip, then the trench the concrete channel sits in
    t.road([(p[0], 0.0, p[2]) for p in GUT], width=30, falloff=10)
    t.road([(p[0], -5.4, p[2]) for p in GUT], width=13.5, falloff=2.5)
    for pc in (POND_A, POND_B):
        t.flatten(pc, 14.5, height=-5.4, falloff=2.5)
    # the Squat's dirt jumps (south-west) and a spoil heap by the camp: relief you can duck behind
    for (hx_, hz_, hr_, hh_) in BERMS:
        t.hill((hx_, hz_), hr_, hh_)
        t.paint_radial((hx_, hz_), hr_ * 0.9, (0.82, 0.70, 0.60), falloff=hr_ * 0.5)
    # banked dirt berms on the bare ground: straight-crested ridges lying along the circle round the park centre,
    # 4-6 m high. Relief to land on and fight behind; sites are the largest gaps between structures and markers.
    for (bx_, bz_, br_) in RIDGES:
        ang = math.atan2(bx_, bz_) + math.pi / 2 + 0.35 * math.sin(bx_ * 0.07 + bz_ * 0.05)
        ux, uz = math.sin(ang), math.cos(ang)
        u_ = (t.X - bx_) * ux + (t.Z - bz_) * uz
        v_ = -(t.X - bx_) * uz + (t.Z - bz_) * ux
        hh_ = 2.6 + 0.2 * br_
        prof = np.clip(1 - np.abs(v_) / (0.52 * br_), 0, 1) ** 1.25 * smoothstep(1.0, 0.5, np.abs(u_) / br_)
        t.h = t.h + hh_ * prof
        t.paint_radial((bx_, bz_), br_ * 0.8, (0.80, 0.68, 0.58), falloff=br_ * 0.4)
    planarize(t)
    return t


RIDGES = [(-73.5, 115.5, 15.0), (151.5, 76.5, 15.0), (100.5, 151.5, 15.0), (169.5, -88.5, 14.5), (-133.5, 91.5, 14.0), (37.5, -205.5, 13.2),
          (100.5, -82.5, 13.2), (175.5, -130.5, 12.3), (-70.5, -208.5, 12.0), (-37.5, -166.5, 12.0), (-28.5, -208.5, 10.4),
          (85.5, -208.5, 10.4), (52.5, -160.5, 10.4), (49.5, 169.5, 10.4)]
BERMS = [(-104.0, -30.0, 13.0, 4.2), (-121.0, -64.0, 12.0, 3.4), (-78.0, -92.0, 10.0, 2.8), (163.0, 113.0, 9.0, 3.0)]
INNER_N0, INNER_N1 = 80, 240                      # terrain grid nodes of the fine inner square (-240..240 at 3 m)
MERGED = []                                       # (i0, j0, B) blocks of the height grid that are one flat patch


def terrain_tone(X, H, Z):
    big = nz.fbm2(X / 55.0, Z / 55.0, 2, seed=21)
    k = 0.84 + 0.26 * big                                                          # broad stains: oil, old fires, damp
    edge = smoothstep(26, 0, X - shore_x(Z)) * (X > shore_x(Z))                    # sand blown in off the beach
    c = np.stack([k * (1 + 0.30 * edge), k * (1 + 0.24 * edge), k * (1 + 0.12 * edge)], -1)
    Dq = (X ** 4 + Z ** 4) ** 0.25
    wet = smoothstep(0.0, -1.2, H) * ((X < shore_x(Z) + 4) | (Dq > 246))           # darker wet sand under the tide line
    dune = smoothstep(0.8, 2.3, H) * (Dq > 236) * (X > -150)                       # paler crests on the dunes
    c = c * (0.90 + 0.24 * dune[..., None])
    return c * (1 - 0.30 * wet[..., None])


def planarize(t, tol=0.08, ctol=0.035):
    """Level ground does not need a vertex every 3 m. Blocks of 8 x 8 and 4 x 4 cells whose heights and colours are
    within tolerance of a bilinear patch are set exactly to that patch; add_terrain() then draws each as one fan
    that keeps every border vertex, so there are no cracks and the collision, markers and render stay identical."""
    col = t.paint * terrain_tone(t.X, t.h, t.Z)
    park = in_park(t.X, t.Z)
    done = np.zeros((t.h.shape[0] - 1, t.h.shape[1] - 1), bool)
    for B in (8, 4):
        u = np.linspace(0, 1, B + 1)
        U, Vv = np.meshgrid(u, u)
        for j0 in range(INNER_N0, INNER_N1, B):
            for i0 in range(INNER_N0, INNER_N1, B):
                if i0 <= INNER_N0 or j0 <= INNER_N0 or i0 + B >= INNER_N1 or j0 + B >= INNER_N1:
                    continue
                if done[j0:j0 + B, i0:i0 + B].any():
                    continue
                sl = (slice(j0, j0 + B + 1), slice(i0, i0 + B + 1))
                h = t.h[sl]
                bil = h[0, 0] * (1 - U) * (1 - Vv) + h[0, -1] * U * (1 - Vv) + h[-1, 0] * (1 - U) * Vv + h[-1, -1] * U * Vv
                if np.abs(h - bil).max() > tol:
                    continue
                cc = col[sl]
                cb = (cc[0, 0] * ((1 - U) * (1 - Vv))[..., None] + cc[0, -1] * (U * (1 - Vv))[..., None]
                      + cc[-1, 0] * ((1 - U) * Vv)[..., None] + cc[-1, -1] * (U * Vv)[..., None])
                if np.abs(cc - cb).max() > ctol:
                    continue
                pk = park[sl]
                if pk.any() != pk.all():
                    continue
                t.h[sl] = bil
                done[j0:j0 + B, i0:i0 + B] = True
                MERGED.append((i0, j0, B))


def fan_merge(m, t):
    """Replace the fine triangles inside every MERGED block of mesh m by a fan from the block centre to its border."""
    if not MERGED:
        return m
    res = t.res; x0 = float(t.x[0]); z0 = float(t.z[0])
    gi = np.rint((m.P[:, 0] - x0) / res).astype(int); gj = np.rint((m.P[:, 2] - z0) / res).astype(int)
    on = (np.abs(m.P[:, 0] - (x0 + gi * res)) < 1e-3) & (np.abs(m.P[:, 2] - (z0 + gj * res)) < 1e-3)
    node = -np.ones(t.h.shape, int)
    idx = np.flatnonzero(on)
    node[gj[idx], gi[idx]] = idx
    cen = m.P[m.I].mean(1)
    ci = np.floor((cen[:, 0] - x0) / res).astype(int); cj = np.floor((cen[:, 2] - z0) / res).astype(int)
    cellmask = np.zeros((t.h.shape[0] - 1, t.h.shape[1] - 1), bool)
    tricount = np.zeros_like(cellmask, int)
    inside = (ci >= 0) & (cj >= 0) & (ci < cellmask.shape[1]) & (cj < cellmask.shape[0])
    np.add.at(tricount, (cj[inside], ci[inside]), 1)
    new = []
    for (i0, j0, B) in MERGED:
        if (tricount[j0:j0 + B, i0:i0 + B] != 2).any():           # a cliff split or a missing cell: leave it alone
            continue
        ring = [(i0 + k, j0) for k in range(B)] + [(i0 + B, j0 + k) for k in range(B)] \
            + [(i0 + B - k, j0 + B) for k in range(B)] + [(i0, j0 + B - k) for k in range(B)]
        vids = [node[j, i] for i, j in ring]
        c = node[j0 + B // 2, i0 + B // 2]
        if c < 0 or min(vids) < 0:
            continue
        cellmask[j0:j0 + B, i0:i0 + B] = True
        for k in range(len(vids)):
            new.append((c, vids[k], vids[(k + 1) % len(vids)]))
    keep = ~(inside & cellmask[np.clip(cj, 0, cellmask.shape[0] - 1), np.clip(ci, 0, cellmask.shape[1] - 1)])
    new = np.array(new, np.int32).reshape(-1, 3)
    if len(new):
        tri = m.P[new]
        fl = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])[:, 1] < 0
        new[fl] = new[fl][:, ::-1]
    out = mf.Mesh(m.P, np.concatenate([m.I[keep], new]), m.N, m.UV, m.C)
    return out


def in_park(x, z):
    """Tarmac inside the fence and on the forecourt; sand on the beach and outside."""
    inside = (x > shore_x(z) + 9) & (np.abs(z) < 228) & (x < GATE_X)
    fore = (x >= GATE_X) & (x < 234) & (z > -34) & (z < 54)
    cause = (x >= 234) & (z > 0) & (z < 15)
    return inside | fore | cause


def add_terrain(t):
    inner = (-240.0, -240.0, 240.0, 240.0)
    g, c = t.meshes(cliff_deg=40, lod=1, colors=lambda X, H, Z, Nn: terrain_tone(X, H, Z), inner=inner, outer_lod=5)
    n_before = len(g.I)
    g = fan_merge(g, t)
    dry = g.P[g.I][:, :, 1].max(1) > SEA_Y - 0.25                 # the sea is opaque: what lies under it is not drawn
    g = g.select(dry)
    print("[screamline] terrain ground tris %d -> %d (%d flat blocks merged, sea floor culled)" % (n_before, len(g.I), len(MERGED)))
    cen = g.P[g.I].mean(1)
    park = in_park(cen[:, 0], cen[:, 2])
    add(g.select(park), ground_m, collide=None, shadows=False)
    add(g.select(~park), sand_m, collide=None, shadows=False)
    add(c, rock_m, collide=None, shadows=True)
    col = fan_merge(t.mesh(1, ao=False, inner=inner, outer_lod=10), t)
    # v0.1.0 audit: keep every triangle that reaches into the +-340 m square the far_floor boxes leave open. Picking
    # by centroid (< 345 m) dropped big outer triangles and left holes in the sea floor at the square's edge (x ~ -335):
    # a diver fell through them into the space under the whole map
    ct_ = col.P[col.I]
    reach = (ct_[:, :, 0].min(1) < 340) & (ct_[:, :, 0].max(1) > -340) & (ct_[:, :, 2].min(1) < 340) & (ct_[:, :, 2].max(1) > -340)
    add(col.select(reach), ground_m, collide="mesh", visible=False)
    for k_, (cx_, cz_, wx_, wz_) in enumerate(((0, 1020, 3400, 1360), (0, -1020, 3400, 1360), (1020, 0, 1360, 680), (-1020, 0, 1360, 680))):
        s.box_collider((cx_, -4.6, cz_), (wx_, 5.0, wz_), name="far_floor_%d" % k_)      # nobody falls out of the world

    def grid_mesh(X, Z, y, keep=None):
        Pv = np.stack([X, np.full_like(X, y), Z], -1).reshape(-1, 3)
        w = X.shape[1]
        r, cq = np.meshgrid(np.arange(X.shape[0] - 1), np.arange(w - 1), indexing="ij")
        if keep is not None:
            r, cq = r[keep], cq[keep]
        a = (r * w + cq).reshape(-1); b_ = a + 1; d = a + w; e = d + 1
        m = mf.Mesh(Pv, np.concatenate([np.stack([a, d, e], -1), np.stack([a, e, b_], -1)]), None, Pv[:, [0, 2]])
        tri = m.P[m.I]
        fl = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])[:, 1] < 0
        m.I[fl] = m.I[fl][:, ::-1]
        m.recompute_normals()
        return m

    def sea_tint(m):
        x, z = m.P[:, 0].astype(float), m.P[:, 2].astype(float)
        shallow = (1 - smoothstep(0, 150, shore_x(z) - x)) * (1 - smoothstep(300, 420, np.abs(z))) * (x < -141)
        ux, uz = math.sin(math.radians(SUN_AZ)), math.cos(math.radians(SUN_AZ))
        al = (x + 150.0) * ux + (z - 10.0) * uz
        ac = (x + 150.0) * uz - (z - 10.0) * ux
        streak = np.exp(-(ac / (26 + 0.16 * np.maximum(al, 0))) ** 2) * smoothstep(-10, 60, al)
        far = smoothstep(150.0, 760.0, np.hypot(x, z))[:, None]
        base = np.stack([0.84 + 0.22 * shallow, 0.90 + 0.14 * shallow, 1.0 + 0.03 * shallow], 1) * (0.62 - 0.50 * far)
        m.C[:, :3] = (base * (1 - 0.6 * streak[:, None]) + np.array([1.10, 0.74, 0.50]) * 0.6 * streak[:, None]).astype(np.float32)
        return m

    # The sea. Forge geometry gets NO distance fog in this build (the world shader's fog is switched on only for the
    # old archive maps), so the far water is what the shader makes of it: at grazing angles it mirrors the horizon sky
    # at full strength and the lit water colour is added on top, which gave a band brighter than the sky. sea_tint()
    # therefore darkens the water colour with distance until only the mirrored sky is left. The sheet is a 40 m grid
    # out to 480 m and rings out to 3700 m so that gradient has vertices to live on. The park square is left out
    # because the Gutter and its ponds go below sea level.
    lin = np.arange(-480.0, 480.1, 40.0)
    X, Z = np.meshgrid(lin, lin)
    xc = (X[:-1, :-1] + X[1:, 1:]) / 2; zc = (Z[:-1, :-1] + Z[1:, 1:]) / 2
    hole = (xc > -120) & (xc < 240) & (np.abs(zc) < 240)
    sea = [grid_mesh(X, Z, SEA_Y, keep=~hole)]
    rad = np.array([480.0, 600, 750, 940, 1180, 1480, 1860, 2340, 2940, 3700])
    for k_ in range(4):
        U, Rr = np.meshgrid(lin / 480.0, rad)
        A_, B_ = U * Rr, Rr
        Xs, Zs = [(A_, B_), (B_, -A_), (-A_, -B_), (-B_, A_)][k_]
        sea.append(grid_mesh(Xs, Zs, SEA_Y))
    add(sea_tint(mf.concat(sea)), water_m, collide=None, shadows=False)
    s.water_material(water_m)
    # the causeway runs on east past the terrain square to the horizon, a line of poles beside it
    xs_c = [478.0, 560, 660, 780, 930, 1110, 1330, 1600, 1930, 2330, 2800]
    for xa, xb in zip(xs_c[:-1], xs_c[1:]):
        add(mf.box(xb - xa, 2.4, 23.0).move((xa + xb) / 2, -1.62, 7.5), sand_m, collide=None, shadows=False)
        add(mf.box(xb - xa, 0.1, 15.0).move((xa + xb) / 2, 0.72, 7.5), ground_m, collide=None, shadows=False)
    poles = []
    for x in range(252, 720, 39):
        gy = float(t.height_at(x, 19.5))
        poles.append(mf.cylinder(0.24, 9.6, 6).move(x, gy - 0.3, 19.5))
        poles.append(mf.box(0.22, 0.22, 2.8).move(x, gy + 8.2, 19.5))
        poles.append(mf.box(0.22, 0.22, 2.0).move(x, gy + 7.2, 19.5))
    pm_ = mf.concat(poles); pm_.tags = None; pm_.C[:, :3] = np.float32((0.40, 0.34, 0.34))
    add(pm_, timber, collide=None)
    # sea stacks: dark broken rock standing in the water off the coast
    stacks = []
    r5 = np.random.default_rng(97)
    for k_, (x, z, hh, rr) in enumerate(((-262, -232, 36, 9), (-236, -270, 22, 6), (-306, -150, 27, 7), (-280, 212, 31, 8),
                                         (-242, 268, 19, 6), (112, 306, 24, 7), (262, 268, 33, 9), (310, -128, 26, 8),
                                         (222, -296, 30, 8), (312, 148, 18, 6))):
        prof = [(rr * 1.25, -4.0), (rr, 0.0), (rr * 0.82, hh * 0.3), (rr * 0.66, hh * 0.58), (rr * 0.5, hh * 0.82), (rr * 0.2, hh), (0.03, hh + rr * 0.22)]   # closed top: flyers look down on these
        st_ = mf.lathe(prof, 9, smooth=False)
        st_.weld(1e-3)                                    # weld BEFORE the jitter: split vertices jittered apart = cracks
        st_.P[:, 0] += (st_.P[:, 1] / hh) * rr * float(r5.uniform(-0.5, 0.5))
        st_.P[:, [0, 2]] += r5.normal(0, rr * 0.045, (len(st_.P), 2)) * (st_.P[:, 1:2] > 0)      # more than this reads as a broken mesh
        st_.weld(1e-3); st_ = st_.flat()
        st_.box_uv(1.0)
        stacks.append(st_.rotate(y=float(r5.uniform(0, 360))).move(x, 0.0, z))
    sm_ = mf.concat(stacks); sm_.tags = None
    sm_.gradient(bottom=(0.55, 0.52, 0.56), top=(1.0, 0.96, 0.92), y0=-1, y1=30)
    add(sm_, rock_m, collide=None)
    # Warp Speed playtest 1 ("tone down the invisible walls"): the rock itself is the collider (~1.3k triangles). It was
    # one upright box per stack (1.5 r wide, 0.9 h tall) around a tapered, leaning rock: 41-53 % of each box stood in
    # open air, metres off the rock near the top, right where fliers skim past.
    add(sm_.copy(), rock_m, collide="mesh", visible=False, grimy=False)
    # groynes: black timber walls running from the dunes into the tide, so the rim of the island reads as a beach
    walls, posts, hulls = [], [], []
    r6 = np.random.default_rng(131)
    for th_ in (8, 31, 52, 118, 139, 158, 181, 203, 226, 318, 339):
        a_ = math.radians(th_ + float(r6.uniform(-4, 4)))
        q_ = (math.sin(a_) ** 4 + math.cos(a_) ** 4) ** 0.25
        rc = float(coast_r(a_)) / q_
        L = float(r6.uniform(30, 44)); rm = rc + 2.0
        cx_, cz_ = rm * math.sin(a_), rm * math.cos(a_)
        M_ = translate(cx_, 0.0, cz_) @ rot_y(math.degrees(a_))
        walls.append(mf.box(0.36, 3.6, L).move(0, -2.4, 0).transform(M_))
        hulls.append(mf.box(1.3, 4.7, L + 0.4).move(0, -2.4, 0).transform(M_))      # one collider for the wall and its posts
        for u_ in np.arange(-L / 2, L / 2 + 0.1, 3.4):
            hp = 2.3 + float(r6.uniform(-0.3, 0.5)) - 0.6 * (u_ + L / 2) / L
            for sx_ in (-0.42, 0.42):
                if r6.random() < 0.12:
                    continue
                posts.append(mf.box(0.34, hp + 2.4, 0.34).move(sx_, -2.4, float(u_)).transform(M_))
    wm_ = mf.concat(walls); wm_.tags = None; wm_.C[:, :3] = np.float32((0.36, 0.30, 0.31))
    add(wm_, timber, collide=None, shadows=False)
    add(mf.concat(hulls), timber, collide="mesh", visible=False)
    gm_ = mf.concat(posts); gm_.tags = None; gm_.C[:, :3] = np.float32((0.30, 0.25, 0.27))
    add(gm_, timber, collide=None, shadows=False)


def ground_y(x, z):
    return float(TERRAIN.height_at(x, z))


def decal(center, normal, size, glyph, up=(0.0, 1.0, 0.0), off=0.035, spin=0.0, tint=1.0):
    """One sprayed glyph (atlas cell 0-15) on a flat surface. `up` is the glyph's up direction in the surface."""
    n = unit(normal); u_ = np.asarray(up, float)
    u_ = unit(u_ - n * float(u_ @ n))
    r_ = np.cross(u_, n)
    if spin:
        a_ = math.radians(spin)
        r_, u_ = r_ * math.cos(a_) + u_ * math.sin(a_), u_ * math.cos(a_) - r_ * math.sin(a_)
    c = np.asarray(center, float) + n * off
    h = size / 2.0
    Pv = [c - r_ * h - u_ * h, c + r_ * h - u_ * h, c + r_ * h + u_ * h, c - r_ * h + u_ * h]
    row, colk = divmod(int(glyph) % 16, 4)
    u0, u1, v0, v1 = colk / 4.0, (colk + 1) / 4.0, 1 - (row + 1) / 4.0, 1 - row / 4.0
    m = mf.Mesh(np.array(Pv), np.array([[0, 1, 2], [0, 2, 3]]), None, np.array([[u0, v0], [u1, v0], [u1, v1], [u0, v1]]))
    if (m.N @ n).mean() < 0:
        m.flip()
    m.C[:, :3] = np.float32(tint)
    return m


DECALS = []


def tag(*a, **kw):
    DECALS.append(decal(*a, **kw))


# =============================================================================================== the Screamline
def build_track_path():
    ctrl = np.array(TRACK_CTRL, float)
    dense = mf.catmull_rom(ctrl, 12, closed=True)
    if np.linalg.norm(dense[0] - dense[-1]) > 1e-6:
        dense = np.vstack([dense, dense[:1]])
    Pp = resample(dense, 3.5)[:-1]
    up = np.tile([0.0, 1.0, 0.0], (len(Pp), 1))
    tag = np.zeros(len(Pp), int)
    for li, (foot, R, shift) in enumerate(LOOPS, 1):
        i = int(np.argmin(np.linalg.norm(Pp - np.asarray(foot) - [0, 0, 7.0 if li == 2 else 0.0], axis=1)))
        nn = int(round(2 * np.pi * R / 3.5))
        th = np.linspace(0, 2 * np.pi, nn + 1)[1:]
        x0, yb, z0 = Pp[i]
        loop = np.stack([x0 - R * np.sin(th), yb + R * (1 - np.cos(th)), z0 + shift * th / (2 * np.pi)], 1)
        cen = np.stack([np.full(nn, x0), np.full(nn, yb + R), loop[:, 2]], 1)
        lup = cen - loop
        lup /= np.linalg.norm(lup, axis=1, keepdims=True)
        rest = Pp[i + 1:] + [0.0, 0.0, shift]
        Pp = np.vstack([Pp[:i + 1], loop, rest])
        up = np.vstack([up[:i + 1], lup, up[i + 1:]])
        tag = np.concatenate([tag[:i + 1], np.full(nn, li), tag[i + 1:]])
        tag[i] = li
    n_ = len(Pp)
    T = np.roll(Pp, -1, 0) - np.roll(Pp, 1, 0)
    T /= np.linalg.norm(T, axis=1, keepdims=True)
    psi = np.arctan2(T[:, 0], T[:, 2])
    dpsi = (np.roll(psi, -1) - np.roll(psi, 1) + np.pi) % (2 * np.pi) - np.pi
    ds = np.linalg.norm(np.roll(Pp, -1, 0) - np.roll(Pp, 1, 0), axis=1)
    kappa = np.where(tag == 0, dpsi / np.maximum(ds, 1e-6), 0.0)
    bank = np.arctan(25.0 ** 2 * kappa / G)
    bank = np.clip(bank, -math.radians(48), math.radians(48))
    ker = np.ones(11) / 11.0
    bank = np.convolve(np.concatenate([bank[-5:], bank, bank[:5]]), ker, mode="valid")
    near_loop = np.convolve(np.concatenate([tag[-4:], tag, tag[:4]]) > 0, np.ones(9), mode="valid") > 0
    bank = np.where(near_loop, 0.0, bank)
    n0 = up - (up * T).sum(1)[:, None] * T
    n0 /= np.linalg.norm(n0, axis=1, keepdims=True)
    b0 = np.cross(n0, T)
    cb, sb = np.cos(bank)[:, None], np.sin(bank)[:, None]
    nrm = n0 * cb + b0 * sb
    bn = b0 * cb - n0 * sb
    return dict(P=Pp, T=T, b=bn, n=nrm, tag=tag, bank=bank)


def track_index(TR, pos, plain=True):
    d = np.linalg.norm(TR["P"] - np.asarray(pos, float), axis=1)
    if plain:
        d = np.where(TR["tag"] == 0, d, 1e9)
    return int(np.argmin(d))


TRACK_PROFILE = [(-0.5, -1.6), (0.5, -1.6), (0.7, -0.45), (2.0, -0.45), (2.0, 0.5), (1.5, 0.5), (1.5, 0.0), (-1.5, 0.0),
                 (-1.5, 0.5), (-2.0, 0.5), (-2.0, -0.45), (-0.7, -0.45)]
TRACK_COLLIDER = [(-2.0, -0.45), (2.0, -0.45), (2.0, 0.5), (1.5, 0.5), (1.5, 0.0), (-1.5, 0.0), (-1.5, 0.5), (-2.0, 0.5)]


def build_track(TR):
    Pc = np.vstack([TR["P"], TR["P"][:1]]); bc = np.vstack([TR["b"], TR["b"][:1]]); nc = np.vstack([TR["n"], TR["n"][:1]])
    tg_ = np.concatenate([TR["tag"], TR["tag"][:1]])
    cols = np.where((tg_ > 0)[:, None], np.array(HOTPINK)[None], np.array(REDLEAD)[None])
    body = frame_sweep(Pc, TRACK_PROFILE, bc, nc, row_colors=cols)
    coll = frame_sweep(Pc, TRACK_COLLIDER, bc, nc, flat=False)
    add(body, steel, collider=coll)
    walk = frame_sweep(Pc, [(-1.5, 0.03), (1.5, 0.03)], bc, nc, closed_profile=False, orient="n",
                       row_colors=np.tile(np.array([[0.78, 0.74, 0.72]]), (len(Pc), 1)))
    walk.UV = walk.UV[:, ::-1].copy()
    add(walk, timber, collide=None, shadows=False)


def build_track_supports(TR):
    Pp, bq, nq, tag = TR["P"], TR["b"], TR["n"], TR["tag"]
    parts = []
    for i in range(3, len(Pp), 7):
        x, y, z = Pp[i]
        if tag[i] != 0:
            continue
        if z > 186 and -126 < x < 158:                       # the timber trestle carries the north side
            continue
        if x > 185 and abs(z - MID_Z) < 42:                   # nothing in the gate opening (two columns added below)
            continue
        top = Pp[i] - nq[i] * 1.6
        gy = ground_y(top[0], top[2])
        h = top[1] - gy
        if h < 3.0 or gy > 8.0:
            continue
        r = 0.5 if h < 40 else 0.72
        col = cyl_between((top[0], gy - 0.6, top[2]), top, r, 8, r_top=r * 0.8)
        parts.append(col)
        cap = mf.box(2.2, 0.5, 2.2).move(top[0], gy - 0.1, top[2])
        parts.append(cap)
        if h > 24:
            bh = np.array([bq[i][0], 0.0, bq[i][2]]); bh /= max(np.linalg.norm(bh), 1e-6)
            sgn = 1.0 if np.dot(bh, -Pp[i] * [1, 0, 1]) > 0 else -1.0
            foot = top + bh * sgn * 0.24 * h
            fy = ground_y(foot[0], foot[2])
            parts.append(cyl_between((foot[0], fy - 0.6, foot[2]), top - [0, 2.0, 0], r * 0.8, 6))
            parts.append(mf.box(2.0, 0.5, 2.0).move(foot[0], fy - 0.1, foot[2]))
            for f in ((0.5,) if h < 50 else (0.34, 0.67)):
                a = np.array([top[0], gy + h * f, top[2]])
                b_ = foot + (top - [0, 2.0, 0] - foot) * ((gy + h * f - fy) / max(top[1] - 2.0 - fy, 1e-6))
                parts.append(cyl_between(a, b_, r * 0.5, 6))
    for zz in (MID_Z - 21.0, MID_Z + 21.0):                   # these stand hidden behind the gate piers
        i = track_index(TR, (198, 38, zz))
        top = Pp[i] - nq[i] * 1.6
        parts.append(cyl_between((top[0], ground_y(top[0], top[2]) - 0.6, top[2]), top, 0.72, 8, r_top=0.58))
    m = mf.concat(parts)
    colored(m, BONE)
    m.gradient(bottom=(0.72, 0.70, 0.72), top=(1.0, 1.0, 1.0), y0=0, y1=40)
    add(m, steel, collide="mesh")
    # the loops stand on a pair of raking legs each
    legs = []
    for li, (foot, R, shift) in enumerate(LOOPS, 1):
        idx = np.flatnonzero(tag == li)
        for frac, side in ((0.30, -1), (0.70, 1)):
            i = idx[int(len(idx) * frac)]
            p = Pp[i] + nq[i] * -1.6
            base = np.array([p[0] - side * 3.0, 0.0, p[2] + (9.0 if shift > 0 else -9.0) * (1 if frac < 0.5 else -1)])
            base[1] = ground_y(base[0], base[2]) - 0.5
            legs.append(cyl_between(base, p, 0.55, 8))
    lm = colored(mf.concat(legs), BONE)
    add(lm, steel, collide="mesh")


def build_hoops(TR):
    Pp, Tq, bq, nq = TR["P"], TR["T"], TR["b"], TR["n"]
    for k, spot in enumerate(HOOP_SPOTS):
        i = track_index(TR, spot)
        c = Pp[i] + nq[i] * 6.5
        Mx = np.eye(4)
        Mx[:3, 0] = nq[i]; Mx[:3, 1] = Tq[i]; Mx[:3, 2] = bq[i]; Mx[:3, 3] = c
        ring = mf.torus(11.0, 0.55, 30, 6).transform(Mx)
        coll = mf.torus(11.0, 0.55, 14, 4).transform(Mx)
        add(ring, pink if k % 2 == 0 else volt, collider=coll, shadows=False, hung=True)


def build_climb(TR):
    """Timber trestle under the brake run, the station and the lift hill; station decks, canopy and queue ramps."""
    Pp = TR["P"]
    north = np.flatnonzero((Pp[:, 2] > 190) & (TR["tag"] == 0))
    xs_n = Pp[north, 0]; ys_n = Pp[north, 1]
    order = np.argsort(xs_n)

    def deck_y(x):
        return float(np.interp(x, xs_n[order], ys_n[order]))

    Z0 = 196.0
    bent_x = [-118, -104.5, -91, -77.5, -64, -50.5, -37, -23.5, 3.5, 17, 30.5, 44, 57.5, 71, 84.5, 98, 111.5, 125, 138.5, 152]
    levels = [5.0 + 10.0 * k for k in range(10)]
    members = []
    reach = {}

    def half(x, y):
        return 2.2 + (deck_y(x) - 1.6 - y) / 7.0

    for x in bent_x:
        top = deck_y(x) - 1.6
        w0 = half(x, 0.0)
        for sgn in (-1, 1):
            members.append(mf.beam((x, top, Z0 + sgn * 2.2), (x, -0.5, Z0 + sgn * w0), 0.6))
        lv = [y for y in levels if y < top - 2.5]
        reach[x] = lv
        prev = 0.0
        for y in lv + [top]:
            wa, wb = half(x, prev), half(x, y)
            if y != top:
                members.append(mf.beam((x, y, Z0 - wb), (x, y, Z0 + wb), 0.42))
            members.append(mf.beam((x, prev + 0.2, Z0 - wa), (x, y - 0.2, Z0 + wb), 0.3))
            members.append(mf.beam((x, prev + 0.2, Z0 + wa), (x, y - 0.2, Z0 - wb), 0.3))
            prev = y
    for xa, xb in zip(bent_x[:-1], bent_x[1:]):
        for y in reach[xa]:
            if y in reach[xb]:
                for sgn in (-1, 1):
                    members.append(mf.beam((xa, y, Z0 + sgn * half(xa, y)), (xb, y, Z0 + sgn * half(xb, y)), 0.36))
    # girders under the track between bents (the long one spans the undercroft arch of the Tent Run)
    for xa, xb in zip(bent_x[:-1], bent_x[1:]):
        ya, yb = deck_y(xa) - 1.9, deck_y(xb) - 1.9
        deep = 2.6 if xb - xa > 20 else 0.7
        for sgn in (-1, 1):
            members.append(mf.beam((xa, ya - deep / 2, Z0 + sgn * 2.0), (xb, yb - deep / 2, Z0 + sgn * 2.0), 0.5, deep))
    tre = mf.concat(members)
    tre.C[:, :3] = np.float32((0.92, 0.88, 0.86))
    tre.gradient(bottom=(0.70, 0.68, 0.72), top=(1.04, 1.0, 0.96), y0=0, y1=60)
    add(tre, timber, collide="box")

    # station decks either side of the track (deck top level with the rail tops)
    DY = 14.5
    decks = [mf.box(118, 0.8, 12.8).move(-15, DY - 0.8, 187.4), mf.box(118, 0.8, 10.8).move(-15, DY - 0.8, 203.6)]
    add(mf.concat(decks), checker, collide="box")
    piles = []
    for x in np.arange(-70, 41, 13.5):
        for z in (182.2, 208.2):
            piles.append(mf.beam((x, DY - 0.8, z), (x, -0.5, z), 0.5))
        piles.append(mf.beam((x, DY - 1.2, 182.2), (x, DY - 1.2, 208.2), 0.4, 0.6))
    for xa in np.arange(-70, 30, 27.0):
        for z in (182.2, 208.2):
            piles.append(mf.beam((xa, 0.3, z), (xa + 13.5, DY - 1.4, z), 0.26))
            piles.append(mf.beam((xa + 13.5, 0.3, z), (xa, DY - 1.4, z), 0.26))
    # kerb along the launch edge, railing posts on the far side
    piles.append(mf.box(118, 0.35, 0.5).move(-15, DY, 181.3))
    pm = mf.concat(piles); pm.C[:, :3] = np.float32((0.9, 0.86, 0.84))
    add(pm, timber, collide="box")
    # canopy over the north deck only: the south deck (spawns) stays under open sky
    can = []
    for x in np.arange(-70, 41, 22.0):
        can.append(mf.beam((x, DY, 208.4), (x, DY + 5.2, 208.4), 0.4))
        can.append(mf.beam((x, DY, 199.2), (x, DY + 7.0, 199.2), 0.4))
        can.append(mf.beam((x, DY + 5.3, 209.4), (x, DY + 7.3, 197.6), 0.3, 0.4))
    cm = mf.concat(can); cm.C[:, :3] = np.float32(INK) * 2.2
    add(cm, timber, collide="box")
    roof = mf.quad((-76, DY + 7.55, 197.2), (46, DY + 7.55, 197.2), (46, DY + 5.45, 209.9), (-76, DY + 5.45, 209.9))
    roof.UV = np.stack([roof.P[:, 0], roof.P[:, 2] * 1.0], 1).astype(np.float32)
    add(roof, stripes, collide="mesh", two_sided=True)
    # a low striped shelter over the spawn rows: no single perch overlooks the whole team
    shel = []
    for x in (-35.0, -19.0, -3.0, 13.0):
        shel.append(mf.beam((x, DY, 184.7), (x, DY + 3.6, 184.7), 0.3))
        shel.append(mf.beam((x, DY, 193.4), (x, DY + 3.05, 193.4), 0.3))
        shel.append(mf.beam((x, DY + 3.62, 184.3), (x, DY + 3.02, 193.8), 0.24, 0.3))
    add(mf.concat(shel), timber, collide="box")
    roof2 = mf.quad((-37, DY + 3.82, 184.1), (15, DY + 3.82, 184.1), (15, DY + 3.2, 193.9), (-37, DY + 3.2, 193.9))
    roof2.UV = np.stack([roof2.P[:, 0], roof2.P[:, 2] * 1.0], 1).astype(np.float32)
    add(roof2, stripes, collide="mesh", two_sided=True)
    # queue ramps up to the south deck
    ramps = [mf.beam((-120, 0.0, 186.5), (-74, DY, 186.5), 6.0, 0.5), mf.beam((90, 0.0, 186.5), (44, DY, 186.5), 6.0, 0.5)]
    for (xa, xb) in ((-120, -74), (90, 44)):
        for f in (0.35, 0.7):
            x = xa + (xb - xa) * f
            for z in (183.9, 189.1):
                ramps.append(mf.beam((x, DY * f - 0.2, z), (x, -0.5, z), 0.4))
    rm = mf.concat(ramps); rm.C[:, :3] = np.float32((0.95, 0.9, 0.86))
    add(rm, timber, collide="box")


# =============================================================================================== the Eye (Ferris wheel)
def tri_colors(m, fn):
    """Per-triangle colour on a flat-shaded mesh: fn(centroids (n,3)) -> (n,3)."""
    cen = m.P[m.I].mean(1)
    col = np.asarray(fn(cen), np.float32)
    for k in range(3):
        m.C[m.I[:, k], :3] = col
    return m


def gondola(pivot, body):
    """Open cabin hanging from a rim pivot: floor to land in, flat roof to land on, parapets for cover."""
    px, py, pz = pivot
    fl = mf.box(7.0, 0.3, 4.8).move(px, py - 6.9, pz)
    shell = [mf.box(7.4, 0.25, 5.2).move(px, py - 2.6, pz)]
    for sz in (-1, 1):
        shell.append(mf.box(7.0, 1.15, 0.2).move(px, py - 6.6, pz + sz * 2.3))
    for sx in (-1, 1):
        shell.append(mf.box(0.2, 1.15, 4.8).move(px + sx * 3.4, py - 6.6, pz))
    frame = []
    for sx in (-1, 1):
        for sz in (-1, 1):
            frame.append(mf.beam((px + sx * 3.3, py - 6.6, pz + sz * 2.2), (px + sx * 3.3, py - 2.6, pz + sz * 2.2), 0.22))
            frame.append(mf.beam((px + sx * 3.5, py - 2.4, pz + sz * 1.5), (px + sx * 3.5, py, pz), 0.24))
    return colored(fl, (0.62, 0.56, 0.52)), colored(mf.concat(shell), body), colored(mf.concat(frame), INK)


def build_wheel():
    C, R = WHEEL_C, WHEEL_R
    lay = rot_z(90)                                           # torus axis y -> x
    steelwork, cabins, dark = [], [], []
    for dx in (-4.0, 4.0):
        O = C + [dx, 0, 0]
        steelwork.append(mf.torus(R, 0.62, 48, 6).transform(translate(*O) @ lay))
        steelwork.append(mf.torus(R * 0.56, 0.42, 36, 5).transform(translate(*O) @ lay))
        for k in range(12):
            a = math.radians(k * 30.0)
            d = np.array([0.0, -math.cos(a), math.sin(a)])
            steelwork.append(cyl_between(O + d * 3.4, O + d * R, 0.36, 6))
        for k in range(24):                                   # lacing between the inner ring and the rim
            a0 = math.radians(k * 15.0); a1 = math.radians(k * 15.0 + (7.5 if k % 2 == 0 else -7.5))
            d0 = np.array([0.0, -math.cos(a0), math.sin(a0)]); d1 = np.array([0.0, -math.cos(a1), math.sin(a1)])
            steelwork.append(cyl_between(O + d0 * R * 0.56, O + d1 * R, 0.2, 5))
    palette = [OXBLOOD, SEAGREEN, MUSTARD, BONE]
    for k in range(12):
        a = math.radians(k * 30.0)
        piv = C + np.array([0.0, -math.cos(a), math.sin(a)]) * R
        steelwork.append(cyl_between(piv - [4.4, 0, 0], piv + [4.4, 0, 0], 0.3, 6))
        fl, shell, frame = gondola(piv, palette[k % 4])
        cabins += [fl, shell]; dark.append(frame)
    sw = colored(mf.concat(steelwork), BONE)
    add(sw, steel, collide="mesh", hung=True)
    add(mf.concat(cabins), steel, collide="box", hung=True)
    add(mf.concat(dark), steel, collide="box", hung=True)
    # hub: a red drum with an amber iris on the park side - the Eye looks back at you
    hub = mf.cylinder(4.4, 14.0, 18).transform(translate(C[0] - 7.0, C[1], C[2]) @ rot_z(-90))
    add(colored(hub, REDLEAD), steel, collide="mesh", hung=True)
    iris = mf.ring(3.6, 1.7, 24).transform(translate(C[0] + 7.08, C[1], C[2]) @ rot_z(-90))
    add(iris, amber, collide=None, shadows=False, hung=True)
    pupil = mf.disc(1.7, 16).transform(translate(C[0] + 7.1, C[1], C[2]) @ rot_z(-90))
    add(colored(pupil, INK), dark_m, collide=None, shadows=False, hung=True)
    # A-frames either side
    legs = []
    for sx in (-1, 1):
        x = C[0] + sx * 8.8
        for sz in (-1, 1):
            legs.append(mf.beam((x, C[1], C[2]), (x, 0.6, C[2] + sz * 40.0), 2.4))
        zt = 40.0 * (1 - 46.0 / C[1])
        legs.append(mf.beam((x, 46.0, C[2] - zt), (x, 46.0, C[2] + zt), 1.3))
        legs.append(mf.box(5.0, 1.2, 5.0).move(x, 1.1, C[2] - 40.0)); legs.append(mf.box(5.0, 1.2, 5.0).move(x, 1.1, C[2] + 40.0))
    xa = C[0] + 8.8                                              # axle deck: a perch on top of the park-side A-frame
    legs.append(mf.box(10.0, 0.4, 10.0).move(xa + 3.4, AXLE_DECK_Y - 0.4, C[2]))
    for sz in (-1, 1):
        legs.append(mf.beam((xa, C[1], C[2]), (xa + 3.4, AXLE_DECK_Y - 0.4, C[2] + sz * 3.6), 0.5))
        legs.append(mf.box(10.0, 1.0, 0.2).move(xa + 3.4, AXLE_DECK_Y, C[2] + sz * 4.9))
    lm = colored(mf.concat(legs), BONE)
    lm.gradient(bottom=(0.74, 0.72, 0.74), top=(1.0, 1.0, 1.0), y0=0, y1=40)
    add(lm, steel, collide="box")
    # bulbs round the park-side rim
    bulbs = []
    for k in range(36):
        a = math.radians(k * 10.0 + 5.0)
        p = C + [4.75, 0, 0] + np.array([0.0, -math.cos(a), math.sin(a)]) * R
        bulbs.append(mf.icosphere(0.55, 0).move(*p))
    add(mf.concat(bulbs), amber, collide=None, shadows=False, hung=True)
    # the pier it stands on, out over the tide flat
    PY = 1.2
    deck = [mf.box(56, 0.5, 92).move(-154, PY - 0.5, 10), mf.box(34, 0.5, 14).move(-197, PY - 0.5, 10)]
    add(mf.concat(deck), timber, collide="box")
    piles = []
    for x in np.arange(-212, -126, 11.0):
        for z in np.arange(-34, 56, 11.0):
            if x < -182.5 and abs(z - 10) > 8:
                continue
            gy = ground_y(x, z)
            if PY - 0.5 - gy > 0.4:
                piles.append(mf.beam((x, PY - 0.4, z), (x, gy - 1.0, z), 0.55))
    rails = []
    for z in np.arange(-36, 57, 4.6):
        if abs(z - 10) < 7.2:
            continue
        rails.append(mf.beam((-181.8, PY, z), (-181.8, PY + 1.15, z), 0.16))
    rails.append(mf.beam((-181.8, PY + 1.1, -36), (-181.8, PY + 1.1, 2.8), 0.14))
    rails.append(mf.beam((-181.8, PY + 1.1, 17.2), (-181.8, PY + 1.1, 56), 0.14))
    for z in (2.9, 17.1):
        rails.append(mf.beam((-182, PY + 1.1, z), (-213.8, PY + 1.1, z), 0.14))
        for x in np.arange(-186, -213, -4.6):
            rails.append(mf.beam((x, PY, z), (x, PY + 1.15, z), 0.16))
    pm = mf.concat(piles + rails); pm.C[:, :3] = np.float32((0.74, 0.70, 0.70))
    add(pm, timber, collide="box")
    # ramp up from the boulevard, boarding platform under the lowest gondola
    add(mf.beam((-112, -0.25, MID_Z), (-126.2, PY - 0.25, MID_Z), 30.0, 0.5), timber, collide="box")
    board = mf.box(8.4, 1.2, 12.0).move(-150.2, PY, C[2])
    st = mf.stairs(12.0, 1.2, 2.6).rotate(y=-90).move(-144.7, PY, C[2])
    add(mf.concat([board, st]), checker, collide="mesh")


# =============================================================================================== the Big Top
TENT_NG, TENT_WALL, TENT_PEAK, TENT_BALE = 24, 10.0, 52.0, 6.5
TENT_RS = [TENT_R, 34.0, 24.0, 15.0, TENT_BALE]
TENT_GONE = {17, 18, 19, 21, 8}                 # stripped gores: the low sun comes in through the west ones
TENT_DOORS = {23, 0, 11, 12}                    # north and south portals (two gores wide)
TENT_OPEN_WALL = TENT_DOORS | {17, 18, 19, 5, 6}


def tent_roof_y(r):
    return TENT_WALL + (TENT_PEAK - TENT_WALL) * ((TENT_R - r) / (TENT_R - TENT_BALE)) ** 1.3


def tent_pt(a_deg, r, y):
    a = math.radians(a_deg)
    return (TENT_C[0] + r * math.sin(a), y, TENT_C[1] + r * math.cos(a))


def build_tent():
    cx, cz = TENT_C
    step = 360.0 / TENT_NG
    r2 = np.random.default_rng(7)
    cloth = []
    for k in range(TENT_NG):
        a0, a1 = k * step, (k + 1) * step
        tint = (1.0, 1.0, 1.0) if k % 2 == 0 else (0.70, 0.17, 0.22)
        for j in range(len(TENT_RS) - 1):
            ra, rb = TENT_RS[j], TENT_RS[j + 1]
            if k in TENT_GONE or (k in TENT_DOORS and j == 0):
                continue
            if j < 3 and r2.random() < 0.07:
                continue                                       # torn-out panel
            q = mf.quad(tent_pt(a0, ra, tent_roof_y(ra)), tent_pt(a1, ra, tent_roof_y(ra)),
                        tent_pt(a1, rb, tent_roof_y(rb)), tent_pt(a0, rb, tent_roof_y(rb)))
            if q.N[:, 1].mean() < 0:
                q.flip()
            w = math.radians(step)
            q.UV = np.float32([[a0 / step * 6.0, 0], [a1 / step * 6.0, 0], [a1 / step * 6.0, ra - rb], [a0 / step * 6.0, ra - rb]]) \
                + np.float32([0, TENT_R - ra])
            cloth.append(colored(q, np.array(tint) * (0.96 + 0.08 * r2.random())))
        if k not in TENT_OPEN_WALL:
            tint_w = (0.70, 0.17, 0.22) if k % 2 == 0 else (1.0, 1.0, 1.0)
            q = mf.quad(tent_pt(a0, TENT_R, 0.0), tent_pt(a1, TENT_R, 0.0), tent_pt(a1, TENT_R, TENT_WALL), tent_pt(a0, TENT_R, TENT_WALL))
            mid = np.array(tent_pt((a0 + a1) / 2, 1.0, 0.0)) - [cx, 0, cz]
            if (q.N @ mid).mean() < 0:
                q.flip()
            q.UV = np.float32([[a0 / step * 6.0, 0], [a1 / step * 6.0, 0], [a1 / step * 6.0, TENT_WALL], [a0 / step * 6.0, TENT_WALL]])
            cloth.append(colored(q, tint_w))
    cm_ = mf.concat(cloth)
    cm_.C[:, :3] = np.minimum(cm_.C[:, :3] * np.float32([1.30, 1.16, 1.14]), 1.6)      # lifted: the canvas has to read in shade
    add(cm_, canvas, collide="mesh", two_sided=True)
    # ribs, wall posts, bale ring, portal masts
    ribs = []
    for k in range(TENT_NG):
        a = k * step
        pts = [tent_pt(a, r, tent_roof_y(r) + 0.12) for r in TENT_RS]
        for p0, p1 in zip(pts[:-1], pts[1:]):
            ribs.append(cyl_between(p0, p1, 0.17, 5))
        ribs.append(cyl_between(tent_pt(a, TENT_R, 0.0), tent_pt(a, TENT_R, TENT_WALL + 0.2), 0.24, 5))
    ribs.append(mf.torus(TENT_BALE, 0.42, 20, 5).move(cx, TENT_PEAK, cz))
    ribs.append(mf.torus(TENT_R, 0.2, 48, 4).move(cx, TENT_WALL, cz))
    add(mf.concat(ribs), dark_m, collide="mesh")
    masts = []
    for a in (-15.0, 15.0, 165.0, 195.0):
        masts.append(cyl_between(tent_pt(a, TENT_R + 0.6, 0.0), tent_pt(a, TENT_R + 0.6, 23.0), 0.5, 8, r_top=0.32))
    for a0, a1 in ((-15.0, 15.0), (165.0, 195.0)):
        masts.append(cyl_between(tent_pt(a0, TENT_R + 0.6, 17.6), tent_pt(a1, TENT_R + 0.6, 17.6), 0.3, 6))
    mm = mf.concat(masts)
    tri_colors(mm.flat(), lambda c: np.where((np.floor(c[:, 1:2] / 2.9) % 2) == 0, np.array(BONE)[None], np.array(OXBLOOD)[None]))
    add(mm, steel, collide="mesh")
    # king poles (on the diagonals: the north-south run through the tent stays clear) with two high perches
    poles = []
    for sx, sz in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
        px, pz = cx + sx * 9.9, cz + sz * 9.9
        poles.append(mf.cylinder(0.55, tent_roof_y(14.0) + 0.3, 8, caps=False).move(px, 0, pz))
    pm = mf.concat(poles)
    tri_colors(pm.flat(), lambda c: np.where((np.floor(c[:, 1:2] / 4.8) % 2) == 0, np.array(BONE)[None], np.array(INK)[None] * 1.6))
    add(pm, steel, collide="mesh")
    perch = [mf.cylinder(2.8, 0.3, 14).move(cx + 9.9, 26.0, cz + 9.9), mf.cylinder(2.8, 0.3, 14).move(cx - 9.9, 26.0, cz + 9.9),
             mf.box(17.0, 0.25, 0.7).move(cx, 26.02, cz + 9.9)]
    add(colored(mf.concat(perch), (0.9, 0.86, 0.8)), timber, collide="mesh", hung=True)
    # the ring: a checkered kerb, bleachers in four blocks, a ghost light left burning
    kerb = mf.pipe(13.6, 12.7, 0.85, 32).flat()
    tri_colors(kerb, lambda c: np.where((np.floor((np.degrees(np.arctan2(c[:, 0:1], c[:, 2:3])) % 360) / 22.5) % 2) == 0,
                                        np.array(BONE)[None], np.array(INK)[None] * 1.4))
    add(kerb.move(cx, 0, cz), steel, collide="mesh")
    prof = [(-7, 0), (7, 0), (7, 5.5), (4.2, 5.5), (4.2, 4.4), (1.4, 4.4), (1.4, 3.3), (-1.4, 3.3), (-1.4, 2.2), (-4.2, 2.2),
            (-4.2, 1.1), (-7, 1.1)]
    seats = []
    for a0, a1 in ((24, 78), (102, 156), (204, 258), (282, 336)):
        aa = np.radians(np.linspace(a0, a1, 8))
        path = np.stack([cx + 33.0 * np.sin(aa), np.zeros_like(aa), cz + 33.0 * np.cos(aa)], 1)
        bb = np.stack([np.sin(aa), np.zeros_like(aa), np.cos(aa)], 1)
        nn = np.tile([0.0, 1.0, 0.0], (len(aa), 1))
        seats.append(frame_sweep(path, prof, bb, nn))
        pts2, tris2 = mf.triangulate(prof)
        for end, sgn in ((0, -1.0), (-1, 1.0)):
            Pv = path[end][None] + bb[end][None] * pts2[:, 0:1] + nn[end][None] * pts2[:, 1:2]
            cap = mf.Mesh(Pv, tris2)
            tdir = np.array([math.cos(aa[end]), 0.0, -math.sin(aa[end])]) * sgn
            if (cap.N @ tdir).mean() < 0:
                cap.flip()
            seats.append(cap)
    sm = mf.concat(seats); sm.box_uv(1.0)
    sm.C[:, :3] = np.float32((0.86, 0.80, 0.78))
    add(sm, timber, collide="mesh")
    gl = [mf.cylinder(0.1, 2.3, 6).move(cx + 4.2, 0, cz - 1.5), mf.cylinder(0.55, 0.12, 10).move(cx + 4.2, 0, cz - 1.5)]
    add(mf.concat(gl), dark_m, collide=None)
    add(mf.icosphere(0.34, 1).move(cx + 4.2, 2.5, cz - 1.5), ghost, collide=None, shadows=False)
    s.light((cx + 4.2, 2.7, cz - 1.5), "#7dffd0", intensity=9.0, range=18.0)


# =============================================================================================== the Needle (drop tower)
def build_needle():
    nx, nz_ = NEEDLE
    prof = []
    for y in np.arange(0.0, 112.1, 8.0):
        r = 5.2 - 2.0 * min(y / 100.0, 1.0) ** 0.8
        prof.append((r, y))
    prof.append((3.2, 116.0))
    shaft = mf.lathe(prof, 10, smooth=False)
    tri_colors(shaft, lambda c: np.where((np.floor((c[:, 1:2] + 0.01) / 8.0) % 2) == 0, np.array(BONE)[None], np.array(INK)[None] * 1.5))
    top = mf.lathe([(3.2, 116.0), (4.6, 117.6), (4.6, 121.0), (2.2, 125.5), (0.55, 134.5), (0.0, 135.0)], 10, smooth=False)
    colored(top, REDLEAD)
    add(mf.concat([shaft, top]).move(nx, 0, nz_), steel, collide="mesh")
    decks = []
    crown = mf.pipe(10.5, 3.25, 0.6, 20).move(0, 111.4, 0)
    ride = mf.pipe(10.0, 4.3, 0.8, 20).move(0, 57.2, 0)
    decks += [colored(crown, BONE), colored(ride, HOTPINK)]
    decks.append(colored(mf.pipe(10.5, 10.2, 1.1, 20).move(0, 112.0, 0), REDLEAD))
    decks.append(colored(mf.pipe(10.0, 9.7, 1.05, 20).move(0, 58.0, 0), INK))
    for k in range(10):
        a = math.radians(k * 36.0 + 18.0)
        d = np.array([math.sin(a), 0, math.cos(a)])
        decks.append(colored(cyl_between(d * 3.3 + [0, 103.5, 0], d * 9.6 + [0, 111.4, 0], 0.22, 5), INK))
        decks.append(colored(cyl_between(d * 3.9 + [0, 51.5, 0], d * 9.2 + [0, 57.2, 0], 0.22, 5), INK))
    add(mf.concat(decks).move(nx, 0, nz_), steel, collide="mesh", hung=True)
    bulbs = [mf.icosphere(0.5, 0).move(nx + 4.75 * math.sin(a), 119.3, nz_ + 4.75 * math.cos(a)) for a in np.radians(np.arange(0, 360, 36))]
    add(mf.concat(bulbs), amber, collide=None, shadows=False, hung=True)
    add(mf.cylinder(9.0, 1.0, 10).move(nx, 0.0, nz_), checker, collide="mesh")


# =============================================================================================== the Maw
def canyon_point(a_deg, off=0.0, y=0.0):
    a = math.radians(a_deg)
    return np.array([-88 - (116 + off) * math.sin(a), y, -72 - (116 + off) * math.cos(a)])


def build_maw():
    from mapforge.foliage import _noise_displace
    A = MAW_FACE_A
    a = math.radians(A)
    fwd = np.array([-math.cos(a), 0.0, math.sin(a)])              # along the track, into the mountain
    base = canyon_point(A, y=1.0)
    yaw = math.degrees(math.atan2(-fwd[0], -fwd[2]))               # facade +z faces back out at the park
    Mx = translate(*base) @ rot_y(yaw)
    face = mf.arch_gate(width=56, height=46, thickness=1.0, depth=5.0, opening_w=24, opening_h=30, seg=14)
    face.tags = None
    face.subdivide(2)
    _noise_displace(face, 1.3, 0.07, 31, strata=0.5)
    face.weld(); face.recompute_normals(); face.box_uv()
    add(face.transform(Mx), rock_m, collide="mesh")
    # teeth: a hanging row round the arch, stumps in the low corners; two burning eyes
    teeth = []
    for k in range(9):
        th = math.radians(20 + k * 17.5)
        ax, ay = 12.0 * math.cos(th), 18.0 + 12.0 * math.sin(th)
        ln = 4.6 if k % 2 == 0 else 3.4
        teeth.append(mf.cone(1.25, ln, 7).rotate(x=180).move(ax * 0.96, ay + 0.2, 2.2))
    for sx in (-1, 1):
        for j, (off, hh) in enumerate(((10.6, 5.0), (8.6, 3.8), (6.9, 2.8))):
            teeth.append(mf.cone(1.3, hh, 7).move(sx * off, -0.4, 2.2))
    tm = colored(mf.concat(teeth), BONE)
    add(tm.transform(Mx), steel, collide="mesh")
    for sx in (-1, 1):
        sock = mf.disc(4.2, 14).rotate(x=90).move(sx * 13.5, 38.0, 2.9)
        add(colored(sock, INK).transform(Mx), dark_m, collide=None, shadows=False)
        eye = mf.icosphere(2.5, 2).scale(1.0, 0.82, 0.5).move(sx * 13.5, 38.0, 3.2)
        add(eye.transform(Mx), amber, collide=None, shadows=False)
    # horns: rock spires on the brow, so the head has a silhouette from every side
    from mapforge.foliage import rock_spire
    horns = []
    for hx, hh, hr, sd, ln in ((-24.0, 24.0, 5.5, 3, -0.16), (24.0, 22.0, 5.2, 4, 0.16), (-9.0, 11.0, 3.2, 5, -0.05), (8.0, 13.0, 3.4, 6, 0.06)):
        sp = rock_spire(height=hh, radius=hr, seed=sd, lean=0.1)
        horns.append(sp.rotate(z=math.degrees(-ln)).move(hx, 43.0, -6.5))
    add(mf.concat(horns).transform(Mx), rock_m, collide="mesh")
    # two natural bridges further up the slot
    for A2, seed in ((41.0, 5), (64.0, 9)):
        a2 = math.radians(A2)
        c = canyon_point(A2, y=1.0)
        arch = mf.rock_arch(span=40.0, height=37.0, thickness=7.0, seed=seed)
        add(arch.transform(translate(*c) @ rot_y(A2 + 90.0)), rock_m, collide="mesh")      # arch x axis across the slot
    # the ribcage: bone ribs curl out of both walls over the track, a lit bulb on every tip
    ribs, tips = [], []
    for A3 in (24.0, 30.0, 36.0, 47.0, 53.0, 59.0, 70.0):
        Mr = translate(*canyon_point(A3, y=4.0)) @ rot_y(A3 + 90.0)
        for flip_ in (0.0, 180.0):
            rib = mf.torus(15.0, 0.62, 10, 6, arc=46.0).rotate(x=-90).rotate(z=-10).rotate(y=flip_)
            ribs.append(rib.transform(Mr))
            sgn = 1.0 if flip_ == 0.0 else -1.0
            tips.append(mf.icosphere(0.8, 1).move(*P(Mr, (sgn * 15.0 * math.sin(math.radians(10.0)), 15.0 * math.cos(math.radians(10.0)), 0.0))))
    rb = colored(mf.concat(ribs), BONE)
    add(rb, steel, collide="mesh")
    add(mf.concat(tips), amber, collide=None, shadows=False)
    # the Lip: a plank lookout hung off the summit, facing the whole park
    mx, mz = MAW_TOP
    Ml = translate(mx, 0, mz) @ rot_y(50.0)
    lip = [mf.box(7.0, 0.4, 18.0).move(0, 56.2, 21.0), mf.beam((0, 53.9, 5.0), (0, 56.42, 12.4), 7.0, 0.36)]
    for sx in (-1, 1):
        lip.append(mf.beam((sx * 2.6, 56.2, 28.5), (sx * 2.6, 47.0, 22.5), 0.5))
        lip.append(mf.beam((sx * 2.6, 56.2, 20.0), (sx * 2.6, 52.0, 17.0), 0.5))
        for zz in np.arange(12.5, 30.1, 3.5):
            lip.append(mf.box(0.22, 1.05, 0.22).move(sx * 3.3, 56.6, zz))
        lip.append(mf.box(0.16, 0.16, 17.6).move(sx * 3.3, 57.6, 21.2))
        lip.append(mf.box(0.3, 3.4, 0.3).move(sx * 3.3, 56.6, 29.8))
    lm2 = mf.concat(lip); lm2.C[:, :3] = np.float32((0.92, 0.88, 0.86))
    add(lm2.transform(Ml), timber, collide="box")
    add(mf.concat([mf.icosphere(0.2, 2).move(sx * 3.3, 60.2, 29.8) for sx in (-1, 1)]).transform(Ml), amber, collide=None, shadows=False)


# =============================================================================================== the Gutter (flume channel)
def hframes(path):
    T = np.gradient(path, axis=0)
    T[:, 1] = 0
    T /= np.linalg.norm(T, axis=1, keepdims=True)
    nn = np.tile([0.0, 1.0, 0.0], (len(path), 1))
    return T, np.cross(nn, T), nn


def humpback(center, heading_deg, span=44.0, width=14.0, rise=3.0, mat=None, tint=(0.74, 0.68, 0.66)):
    """Arched footbridge: walkable deck with low parapets, clear height under the crown."""
    h = math.radians(heading_deg)
    d = np.array([math.sin(h), 0.0, math.cos(h)])
    us = np.linspace(-span / 2, span / 2, 13)
    path = np.asarray(center, float)[None] + d[None] * us[:, None]
    path[:, 1] = np.asarray(center, float)[1] + rise * np.cos(np.pi * us / span) ** 2
    nn = np.tile([0.0, 1.0, 0.0], (len(us), 1))
    bb = np.tile(np.cross([0.0, 1.0, 0.0], d), (len(us), 1))
    w = width / 2
    prof = [(-w, -0.55), (w, -0.55), (w, 0.9), (w - 0.4, 0.9), (w - 0.4, 0.0), (-w + 0.4, 0.0), (-w + 0.4, 0.9), (-w, 0.9)]
    m = frame_sweep(path, prof, bb, nn)
    m.C[:, :3] = np.float32(tint)
    add(m, mat or timber, collide="mesh")
    posts, lamps_ = [], []
    for e in (0, -1):
        for sg in (-1, 1):
            q = path[e] + bb[e] * sg * (w - 0.2)
            posts.append(mf.box(0.55, 3.0, 0.55).move(q[0], q[1] - 0.5, q[2]))
            lamps_.append(mf.icosphere(0.36, 1).move(q[0], q[1] + 2.8, q[2]))
    for k in (3, 6, 9):
        for sg in (-1, 1):
            q = path[k] + bb[k] * sg * (w - 0.2)
            posts.append(mf.box(0.3, 1.5, 0.3).move(q[0], q[1] + 0.5, q[2]))
    add(colored(mf.concat(posts), np.array(INK) * 1.9), steel, collide="box")
    add(mf.concat(lamps_), amber, collide=None, shadows=False)


def build_gutter():
    T, bb, nn = hframes(GUT)
    prof = [(-6.2, -4.6), (6.2, -4.6), (6.2, 0.7), (5.0, 0.7), (5.0, -4.0), (-5.0, -4.0), (-5.0, 0.7), (-6.2, 0.7)]
    ch = frame_sweep(GUT[2:-2], prof, bb[2:-2], nn[2:-2])
    ch.C[:, :3] *= np.float32(1.0)
    add(ch, conc, collide="mesh")
    for x0, x1 in ((4.7, 5.0), (-5.0, -4.7)):                       # a mint light line along each lip: the trench reads at speed
        strip = frame_sweep(GUT[2:-2], [(x0, 0.16), (x1, 0.16), (x1, 0.44), (x0, 0.44)], bb[2:-2], nn[2:-2])
        add(strip, ghost, collide=None, shadows=False)
    for pc, end, slime in ((POND_A, 0, False), (POND_B, -1, True)):
        toward = GUT[3 if end == 0 else -4] - GUT[end]
        hd = math.degrees(math.atan2(toward[0], toward[2]))
        rot = rot_y(hd - 338.0)
        wall = mf.lathe([(13.6, -4.0), (13.6, 0.7)], 28, arc=316.0)
        rad = wall.P * [1, 0, 1]
        if (wall.N * rad).sum(1).mean() > 0:
            wall.flip()
        kerb = mf.lathe([(13.6, 0.7), (14.8, 0.7)], 28, arc=316.0)
        if kerb.N[:, 1].mean() < 0:
            kerb.flip()
        floor = mf.disc(13.7, 28).move(0, -4.0, 0)
        basin = mf.concat([wall, kerb, floor]).transform(translate(pc[0], 0, pc[1]) @ rot)
        basin.box_uv(1.0)
        add(basin, conc, collide="mesh")
        if slime:
            add(mf.disc(13.5, 24).move(pc[0], -3.35, pc[1]), slime_m, collide=None, shadows=False)
    # bridges: the boulevard, the Tent Run and two more
    for (bx, bz, hd, wd) in ((106.6, MID_Z, 90.0, 26.0), (-8.0, -98.0, 0.0, 12.0), (97.0, 62.0, 100.0, 9.0), (-60.0, -124.5, 135.0, 9.0)):
        i = int(np.argmin(np.hypot(GUT[:, 0] - bx, GUT[:, 2] - bz)))
        c = GUT[i].copy(); c[1] = 0.0
        tdir = T[i]
        hd2 = math.degrees(math.atan2(tdir[0], tdir[2])) + 90.0
        humpback(c, hd2, span=44.0, width=wd, rise=3.0)



# =============================================================================================== gate, fence, forecourt
def bulb_row(points, r=0.42):
    return mf.concat([mf.icosphere(r, 0).move(*p) for p in points])


def build_gate():
    """East gate: a sunburst of oxblood and bone wedges radiating from the arch, a crown of spikes continuing the rays,
    pink neon round the opening. Seen from the forecourt it frames the boulevard, the Eye and the sun."""
    Mx = translate(GATE_X, 0, MID_Z) @ rot_y(90)                 # local +z faces east (the forecourt)
    HW, HT, RO, SP, HD = 22.0, 27.0, 13.0, 6.5, 2.5

    def outer(th):
        dx, dy = math.sin(th), math.cos(th)
        tt = min((HT - SP) / dy if dy > 1e-9 else 1e9, HW / abs(dx) if abs(dx) > 1e-9 else 1e9)
        return (dx * tt, SP + dy * tt)

    polys = []
    ths = np.radians(np.linspace(-90, 90, 16))
    for k in range(15):
        a, b = ths[k], ths[k + 1]
        oa, ob = outer(a), outer(b)
        pts = [(RO * math.sin(a), SP + RO * math.cos(a)), oa]
        if abs(abs(oa[0]) - HW) < 1e-6 and abs(ob[1] - HT) < 1e-6:
            pts.append((-HW, HT))
        if abs(oa[1] - HT) < 1e-6 and abs(abs(ob[0]) - HW) < 1e-6:
            pts.append((HW, HT))
        pts += [ob, (RO * math.sin(b), SP + RO * math.cos(b))]
        polys.append((pts, OXBLOOD if k % 2 == 0 else BONE))
    for sx in (-1, 1):
        polys.append(([(sx * RO, 0.0), (sx * HW, 0.0), (sx * HW, SP), (sx * RO, SP)], np.array(INK) * 1.7))
    Pv, Iv, Cv = [], [], []

    def face(pts3, want, col):
        base = len(Pv)
        p = np.asarray(pts3, float)
        nrm = np.cross(p[1] - p[0], p[2] - p[0])
        order = list(range(len(p))) if np.dot(nrm, want) > 0 else list(range(len(p)))[::-1]
        for q in p:
            Pv.append(q); Cv.append(col)
        for j in range(1, len(p) - 1):
            Iv.append((base + order[0], base + order[j], base + order[j + 1]))

    for pts, col in polys:
        face([(x, y, HD) for x, y in pts], (0, 0, 1), col)
        face([(x, y, -HD) for x, y in pts], (0, 0, -1), col)
    # reveal of the opening, then the outer shell
    outline = [(-RO, 0.0)] + [(RO * math.sin(a), SP + RO * math.cos(a)) for a in np.radians(np.linspace(-90, 90, 19))] + [(RO, 0.0)]
    for (x0, y0), (x1, y1) in zip(outline[:-1], outline[1:]):
        mid = np.array([(x0 + x1) / 2, (y0 + y1) / 2 - SP if (y0 + y1) / 2 > SP else 0.0, 0.0])
        want = -mid if (y0 + y1) / 2 > SP else np.array([-np.sign(x0 + x1), 0.0, 0.0])
        face([(x0, y0, HD), (x1, y1, HD), (x1, y1, -HD), (x0, y0, -HD)], want, MUSTARD)
    shell = [(-HW, 0.0), (-HW, HT), (HW, HT), (HW, 0.0)]
    for ((x0, y0), (x1, y1)), want in zip(zip(shell[:-1], shell[1:]), ((-1, 0, 0), (0, 1, 0), (1, 0, 0))):
        face([(x0, y0, HD), (x1, y1, HD), (x1, y1, -HD), (x0, y0, -HD)], want, np.array(OXBLOOD) * 0.8)
    g = mf.Mesh(np.array(Pv), np.array(Iv), None, np.array(Pv)[:, :2])
    g.C[:, :3] = np.float32(np.array(Cv))
    add(g.transform(Mx), steel, collide=None)
    coll = mf.arch_gate(width=2 * HW, height=HT, thickness=1.0, depth=2 * HD, opening_w=2 * RO, opening_h=SP + RO, seg=14)
    coll.tags = None
    add(coll.transform(Mx), steel, collide="mesh", visible=False)
    # crown: spikes that carry the rays on past the top edge
    crown = []
    for deg in (-36, -24, -12, 0, 12, 24, 36):
        th = math.radians(deg)
        ox, oy = outer(th)
        ln = 10.0 - 4.0 * abs(deg) / 36.0
        crown.append(mf.cone(1.2, ln, 4).rotate(z=-deg).move(ox, oy - 0.4, 0))
    add(colored(mf.concat(crown), MUSTARD).transform(Mx), steel, collide="mesh")
    for face_ in (-1, 1):
        zf = face_ * (HD + 0.14)
        tube = [mf.torus(RO, 0.26, 22, 5, arc=180.0).rotate(x=90).rotate(z=90).move(0, SP, zf)]
        for sx in (-1, 1):
            tube.append(mf.cylinder(0.26, SP, 6, caps=False).move(sx * RO, 0, zf))
        add(mf.concat(tube).transform(Mx), pink, collide=None, shadows=False)
        pts = [(sx * 19.6, y, face_ * (HD + 0.3)) for sx in (-1, 1) for y in np.arange(2.2, 6.0, 1.7)]
        pts += [(x, HT - 0.9, face_ * (HD + 0.3)) for x in np.arange(-19.6, 19.7, 2.8)]
        add(bulb_row(pts).transform(Mx), amber, collide=None, shadows=False)


def build_fence():
    r2 = np.random.default_rng(11)
    r3f = np.random.default_rng(12)
    panels, posts = [], []
    tints = [np.array(INK) * 2.0, np.array(OXBLOOD) * 0.9, np.array(BONE) * 0.8, np.array(SEAGREEN) * 0.8, np.array(INK) * 2.6]

    def run(p0, p1):
        p0 = np.asarray(p0, float); p1 = np.asarray(p1, float)          # (x, z)
        L = np.linalg.norm(p1 - p0); n = max(1, int(round(L / 11.0)))
        d = (p1 - p0) / n
        yaw = math.degrees(math.atan2(d[0], d[1])) + 90.0
        for k in range(n):
            c = p0 + d * (k + 0.5)
            gy = ground_y(c[0], c[1])
            posts.append(mf.box(0.4, 4.2, 0.4).move(c[0] - d[0] / 2, gy - 0.3, c[1] - d[1] / 2))
            if r2.random() < 0.10:
                continue
            h = 3.1 + 0.6 * r2.random()
            tilt = float(r2.normal(0, 1.2))
            pn = mf.box(np.linalg.norm(d) - 0.3, h, 0.22).rotate(z=tilt).rotate(y=yaw).move(c[0], gy - 0.2, c[1])
            panels.append(colored(pn, tints[int(r2.integers(0, len(tints)))] * (0.9 + 0.2 * r2.random())))
            if r3f.random() < 0.3:                              # the inside face, toward the park
                Mp = translate(c[0], gy - 0.2, c[1]) @ rot_y(yaw) @ rot_z(tilt)
                nrm = (Mp @ np.array([0.0, 0.0, 1.0, 0.0]))[:3]
                sgn = 1.0 if nrm[0] * -c[0] + nrm[2] * -c[1] > 0 else -1.0
                tag(P(Mp, (float(r3f.uniform(-2.5, 2.5)), h * 0.5, sgn * 0.11)), nrm * sgn, min(h * 0.92, 2.9), int(r3f.integers(0, 16)), off=0.04)

    run((-168, 228), (GATE_X, 228)); run((GATE_X, 228), (GATE_X, MID_Z + 22)); run((GATE_X, MID_Z - 22), (GATE_X, -228))
    run((GATE_X, -228), (-98, -228))
    add(mf.concat(panels), steel, collide="box")
    add(colored(mf.concat(posts), np.array(INK) * 1.8), steel, collide="box")


def lamp(x, z, h=7.5, lit=False, side=0.0):
    gy = ground_y(x, z)
    post = [mf.cylinder(0.15, h, 6).move(x, gy, z), mf.cylinder(0.42, 0.5, 8).move(x, gy, z)]
    add(mf.concat(post), dark_m, collide="mesh", shadows=False)
    add(mf.icosphere(0.5, 1).move(x, gy + h + 0.35, z), amber, collide=None, shadows=False)
    if lit:
        s.light((x, gy + h - 0.3, z), "#ffc070", intensity=9.0, range=17.0)


# =============================================================================================== the midway
def stall(x, z, yaw, body, wrecked=False, seed=0, base=None):
    """Booth: three walls, a counter, a striped awning. Front is local -z."""
    r3 = np.random.default_rng(seed)
    gy = ground_y(x, z) if base is None else base
    Mx = translate(x, gy - 0.1, z) @ rot_y(yaw) @ (rot_z(9.0 * r3.choice([-1, 1])) if wrecked else np.eye(4))
    walls = [mf.box(8.0, 3.5, 0.3).move(0, 0, 2.0), mf.box(0.3, 3.5, 4.0).move(-3.85, 0, 0), mf.box(0.3, 3.5, 4.0).move(3.85, 0, 0),
             mf.box(8.0, 1.1, 0.5).move(0, 0, -1.9)]
    wm = colored(mf.concat(walls), np.asarray(body) * (0.85 + 0.25 * r3.random()))
    add(wm.transform(Mx), steel, collide="box")
    if not wrecked:
        aw = mf.beam((0, 4.15, 2.3), (0, 3.05, -3.6), 8.8, 0.14)
        add(aw.transform(Mx), stripes, collide="box")
        add(bulb_row([(sx * 3.2, 3.0, -3.55) for sx in (-1, 0, 1)], 0.24).transform(Mx), amber, collide=None, shadows=False)
    if r3.random() < 0.6:                                        # sprayed back wall
        tag(P(Mx, (float(r3.uniform(-1.6, 1.6)), 1.85, 2.15)), (Mx @ np.array([0.0, 0.0, 1.0, 0.0]))[:3], 2.7, int(r3.integers(0, 16)), off=0.04)
    if r3.random() < 0.35:
        sg = float(r3.choice([-1, 1]))
        tag(P(Mx, (sg * 4.0, 1.8, 0.0)), (Mx @ np.array([sg, 0.0, 0.0, 0.0]))[:3], 2.5, int(r3.integers(0, 16)), off=0.04)


def build_midway():
    r2 = np.random.default_rng(23)
    bodies = [SEAGREEN, np.array(INK) * 2.0, MUSTARD, np.array(INK) * 2.4, BONE, OXBLOOD, TEAL, np.array(INK) * 1.7]
    north = [-100, -88, -76, -64, 44, 56, 68, 80, 132, 144, 156, 168, 180]
    south = [-100, -88, -76, -64, -52, -40, 20, 32, 44, 56, 68, 80, 132, 144, 156, 168, 180]      # the Crossroads stands in the gap
    k = 0
    for xs, z, yaw in ((north, MID_Z + 21.0, 0.0), (south, MID_Z - 21.0, 180.0)):
        for x in xs:
            stall(x, z, yaw, bodies[k % len(bodies)], wrecked=(r2.random() < 0.24), seed=k)
            k += 1
    for i, x in enumerate(np.arange(-106, 196, 30.0)):
        for sz in (-1, 1):
            if abs(x - 106) < 16:
                continue
            lamp(float(x), MID_Z + sz * 15.5, lit=(i % 3 == (0 if sz > 0 else 1)))
    # carousel
    cx, cz = 24.0, -34.0
    add(mf.cylinder(9.6, 0.7, 20).move(cx, 0, cz), checker, collide="mesh")
    drum = colored(mf.cylinder(2.4, 7.4, 12).move(cx, 0.7, cz), MUSTARD)
    val = colored(mf.pipe(10.6, 10.3, 1.0, 20).move(cx, 6.6, cz), OXBLOOD)
    add(mf.concat([drum, val]), steel, collide="mesh")
    can = mf.lathe([(10.6, 7.6), (2.6, 11.0), (0.3, 13.2)], 16, smooth=False)
    tri_colors(can, lambda c: np.where((np.floor((np.degrees(np.arctan2(c[:, 0:1], c[:, 2:3])) % 360) / 22.5) % 2) == 0,
                                       np.array([1.0, 1.0, 1.0])[None], np.array([0.70, 0.17, 0.22])[None]))
    add(can.move(cx, 0, cz), canvas, collide="mesh", two_sided=True)
    hs = []
    for j in range(8):
        a = math.radians(j * 45.0 + 10)
        hx, hz = cx + 7.4 * math.sin(a), cz + 7.4 * math.cos(a)
        hy = 1.9 + (0.8 if j % 2 else 0.0)
        hs.append(colored(mf.cylinder(0.13, 7.0, 5, caps=False).move(hx, 0.7, hz), BONE))
        body = mf.box(0.6, 0.75, 2.0).move(0, 0, 0); head = mf.box(0.42, 0.95, 0.5).rotate(x=-25).move(0, 0.55, 0.95)
        horse = mf.concat([body, head]).rotate(y=math.degrees(a) + 90).move(hx, hy, hz)
        hs.append(colored(horse, [BONE, HOTPINK, TEAL, MUSTARD][j % 4]))
    add(mf.concat(hs), steel, collide=None)
    # chair swing
    sx_, sz_ = 62.0, 56.0
    mast = colored(mf.cylinder(1.5, 23.0, 10, r_top=0.95).move(sx_, 0, sz_), BONE)
    hub = colored(mf.pipe(9.2, 8.7, 0.9, 20).move(sx_, 21.4, sz_), HOTPINK)
    add(mf.concat([mast, hub]), steel, collide="mesh")
    top = mf.lathe([(9.2, 22.3), (1.6, 26.0), (0.2, 28.5)], 16, smooth=False)
    tri_colors(top, lambda c: np.where((np.floor((np.degrees(np.arctan2(c[:, 0:1], c[:, 2:3])) % 360) / 22.5) % 2) == 0,
                                       np.array([1.0, 1.0, 1.0])[None], np.array([0.35, 0.62, 0.60])[None]))
    add(top.move(sx_, 0, sz_), canvas, collide="mesh", two_sided=True)
    add(mf.cylinder(5.0, 0.6, 14).move(sx_, 0, sz_), checker, collide="mesh")
    ch = []
    for j in range(10):
        a = math.radians(j * 36.0)
        d = np.array([math.sin(a), 0, math.cos(a)])
        p0 = np.array([sx_, 21.5, sz_]) + d * 8.6
        p1 = p0 + d * 4.4 + [0, -8.6, 0]
        ch.append(colored(cyl_between(p0, p1, 0.1, 5), INK))
        ch.append(colored(mf.box(1.0, 0.9, 1.0).move(p1[0], p1[1] - 0.9, p1[2]), [OXBLOOD, MUSTARD][j % 2]))
    add(mf.concat(ch), steel, collide=None, hung=True)
    # helter-skelter
    hx, hz = -105.0, 160.0
    tw = mf.lathe([(5.2, 0), (4.6, 7.2), (4.0, 14.4), (3.4, 21.6)], 12, smooth=False)
    tri_colors(tw, lambda c: np.where((np.floor(c[:, 1:2] / 3.6) % 2) == 0, np.array(MUSTARD)[None], np.array(OXBLOOD)[None]))
    cap = colored(mf.lathe([(4.6, 21.6), (4.6, 23.0), (0.3, 28.5)], 12, smooth=False), TEAL)
    add(mf.concat([tw, cap]).move(hx, 0, hz), steel, collide="mesh")
    th = np.linspace(0, 6 * np.pi, 73)
    yy = 19.5 - 18.5 * th / th[-1]
    rr = 5.2 - 1.8 * yy / 21.6 + 1.55
    path = np.stack([hx + rr * np.sin(th), yy, hz + rr * np.cos(th)], 1)
    bb = np.stack([np.sin(th), np.zeros_like(th), np.cos(th)], 1)
    Tt = np.gradient(path, axis=0); Tt /= np.linalg.norm(Tt, axis=1, keepdims=True)
    nn = np.cross(Tt, bb); nn /= np.linalg.norm(nn, axis=1, keepdims=True)
    nn = np.where(nn[:, 1:2] < 0, -nn, nn)
    slide = frame_sweep(path, [(-1.5, -0.2), (1.25, -0.2), (1.25, 0.6), (1.05, 0.6), (1.05, 0.0), (-1.5, 0.0)], bb, nn)
    add(colored(slide, BONE), steel, collide="mesh", hung=True)
    add(mf.icosphere(0.9, 1).move(hx, 29.0, hz), amber, collide=None, shadows=False)
    # high striker (with a pad at its foot) and the bumper-car pavilion
    add(colored(mf.concat([mf.box(1.3, 17.0, 0.7).move(-38, 0, -23.2), mf.box(4.5, 0.5, 4.5).move(-38, 0, -22)]), OXBLOOD), steel, collide="box")
    add(mf.icosphere(1.2, 1).move(-38, 18.0, -23.2), amber, collide=None, shadows=False)
    bx, bz = 150.0, -46.0
    add(mf.box(32, 0.35, 22).move(bx, 0, bz), checker, collide="box")
    pav = [mf.box(34, 0.5, 24).move(bx, 6.6, bz)]
    for px in (-15.5, -5.2, 5.2, 15.5):
        for pz in (-10.5, 10.5):
            pav.append(mf.box(0.5, 6.3, 0.5).move(bx + px, 0.35, bz + pz))
    add(colored(mf.concat(pav), np.array(INK) * 2.0), steel, collide="box")
    add(mf.concat([mf.beam((bx - 17.2, 6.3, bz + sz * 12.2), (bx + 17.2, 6.3, bz + sz * 12.2), 0.2, 1.6) for sz in (-1, 1)]), stripes, collide=None)
    cars = []
    for j in range(7):
        px, pz = bx + r2.uniform(-13, 13), bz + r2.uniform(-8, 8)
        car = mf.concat([mf.box(1.9, 0.8, 2.9), mf.box(1.5, 0.6, 1.1).move(0, 0.8, -0.5), mf.cylinder(0.05, 4.6, 4, caps=False).move(0, 0.8, -1.2)])
        cars.append(colored(car.rotate(y=r2.uniform(0, 360)).move(px, 0.35, pz), [HOTPINK, TEAL, MUSTARD, OXBLOOD][j % 4]))
    add(mf.concat(cars), steel, collide=None)


# =============================================================================================== the pier stage
def build_stage():
    sx_, sz_ = STAGE_C
    DY = 8.0
    add(mf.box(40, 0.6, 20).move(sx_, DY - 0.6, sz_), timber, collide="box")
    und = []
    for px in np.arange(-18, 19, 9.0):
        for pz in (-8.5, 0.0, 8.5):
            und.append(mf.box(0.6, DY - 0.5, 0.6).move(sx_ + px, -0.3, sz_ + pz))
    for px in (-18, 18):
        und.append(mf.beam((sx_ + px, 0.4, sz_ - 8.5), (sx_ + px, DY - 1.0, sz_ + 8.5), 0.3))
        und.append(mf.beam((sx_ + px, 0.4, sz_ + 8.5), (sx_ + px, DY - 1.0, sz_ - 8.5), 0.3))
    for pz in (-8.5, 8.5):
        for xa in (-18, 0):
            und.append(mf.beam((sx_ + xa, 0.4, sz_ + pz), (sx_ + xa + 18, DY - 1.0, sz_ + pz), 0.3))
    um = mf.concat(und); um.C[:, :3] = np.float32((0.78, 0.74, 0.74))
    add(um, timber, collide="box")
    st = mf.stairs(16.0, DY, 12.0).rotate(y=180).move(sx_, 0, sz_ + 16.0)
    add(st, timber, collide="mesh")
    # proscenium: two towers and a lintel; the Tent Run flies straight through it
    pro = [mf.box(5.0, 32.0, 5.0).move(sx_ - 15.5, 0, sz_ - 7.0), mf.box(5.0, 32.0, 5.0).move(sx_ + 15.5, 0, sz_ - 7.0),
           mf.box(36.0, 4.5, 5.0).move(sx_, 28.0, sz_ - 7.0)]
    pm = mf.concat(pro); pm.tags = None; pm.flat(); pm.box_uv(1.0)
    tri_colors(pm, lambda c: np.where((np.floor((c[:, 1:2] + 0.01) / 4.0) % 2) == 0, np.array(INK)[None] * 1.7, np.array(BONE)[None]))
    add(pm, steel, collide="mesh")
    crown = []
    for k in range(7):
        ln = 9.5 - 3.5 * abs(k - 3) / 3.0
        crown.append(mf.cone(1.3, ln, 4).move(sx_ + (k - 3) * 5.0, 32.5, sz_ - 7.0))
    add(colored(mf.concat(crown), HOTPINK), steel, collide=None)
    dr = []
    for sgn in (-1, 1):
        q = mf.quad((sx_ + sgn * 13.0, DY, sz_ - 6.0), (sx_ + sgn * 9.6, DY, sz_ - 6.0), (sx_ + sgn * 11.2, 28.0, sz_ - 6.0), (sx_ + sgn * 13.0, 28.0, sz_ - 6.0))
        q.UV = np.float32([[0, 0], [3.4, 0], [1.8, 20], [0, 20]])
        dr.append(colored(q, (0.70, 0.17, 0.22)))
    add(mf.concat(dr), canvas, collide=None)
    for face in (-1, 1):
        pts = [(sx_ + px, 28.3, sz_ - 7.0 + face * 2.65) for px in np.arange(-12, 12.1, 3.0)]
        add(bulb_row(pts, 0.4), amber, collide=None, shadows=False)
    # amp stacks on the stage lip: the Whip's south deck looks straight down the stage, these hide the outer starts
    amps = []
    for (xa, xb) in ((-14.6, -10.9), (9.6, 13.2)):
        amps.append(mf.box(xb - xa, 1.7, 1.3).move(sx_ + (xa + xb) / 2, DY, sz_ + 8.8))
        amps.append(mf.box(xb - xa - 0.5, 1.4, 1.2).move(sx_ + (xa + xb) / 2, DY + 1.7, sz_ + 8.8))
    add(colored(mf.concat(amps), np.array(INK) * 1.5), steel, collide="box")
    wings, rig = [], []
    for sgn in (-1, 1):                                              # wing canopies: cover for the outer spawns, the middle stays open
        q = mf.quad((sx_ + sgn * 8.5, DY + 7.6, sz_ - 4.4), (sx_ + sgn * 19.5, DY + 6.8, sz_ - 4.4),
                    (sx_ + sgn * 19.5, DY + 6.8, sz_ + 9.0), (sx_ + sgn * 8.5, DY + 7.6, sz_ + 9.0))
        q.UV = np.stack([q.P[:, 2], q.P[:, 0]], 1).astype(np.float32)
        wings.append(q)
        rig.append(mf.beam((sx_ + sgn * 19.2, DY, sz_ + 8.7), (sx_ + sgn * 19.2, DY + 6.75, sz_ + 8.7), 0.35))
        rig.append(mf.beam((sx_ + sgn * 8.6, DY + 7.5, sz_ + 8.9), (sx_ + sgn * 13.2, 27.5, sz_ - 4.6), 0.2))
        rig.append(mf.beam((sx_ + sgn * 8.5, DY + 7.45, sz_ - 4.4), (sx_ + sgn * 8.5, DY + 7.45, sz_ + 9.0), 0.25))
        rig.append(mf.beam((sx_ + sgn * 8.5, DY + 7.45, sz_ + 8.9), (sx_ + sgn * 19.5, DY + 6.65, sz_ + 8.9), 0.25))
    add(mf.concat(wings), stripes, collide="mesh", two_sided=True)
    add(colored(mf.concat(rig), np.array(INK) * 1.8), steel, collide="box")
    stacks = [mf.box(4.2, 6.5, 3.2).move(sx_ - 17.2, DY, sz_ + 4.5), mf.box(4.2, 6.5, 3.2).move(sx_ + 17.2, DY, sz_ + 4.5)]
    add(colored(mf.concat(stacks), np.array(INK) * 1.5), steel, collide="box")


# =============================================================================================== upper air
BALLOONS = [(70, 62, 100, 0), (-70, 78, 150, 1), (-95, 56, -60, 2), (74, 70, -92, 3), (160, 84, 40, 4), (-50, 104, 22, 5),
            (30, 88, -112, 0), (-128, 70, 96, 3)]
BALLOON_COLS = [(OXBLOOD, BONE), (SEAGREEN, BONE), (MUSTARD, OXBLOOD), (HOTPINK, INK), (BONE, TEAL), (REDLEAD, BONE)]


def build_balloons():
    for (x, y, z, ci) in BALLOONS:
        ca, cb = BALLOON_COLS[ci]
        env_ = mf.lathe([(0.7, 0), (1.8, 1.6), (4.6, 6.0), (7.3, 11.0), (8.3, 15.5), (7.7, 19.6), (5.3, 22.7), (2.5, 24.3), (0.0, 24.7)], 12)
        env_.flat()
        rb = np.random.default_rng(int(x * 7 + z * 13) & 0xffff)
        fade = rb.uniform(0.62, 0.98, 12)                           # every gore has weathered differently; one is a patch
        fade[int(rb.integers(0, 12))] = 0.42

        def gore(c, ca=ca, cb=cb, fade=fade):
            k = np.floor(((np.degrees(np.arctan2(c[:, 0], c[:, 2])) + 0.5) % 360) / 30.0).astype(int) % 12
            base = np.where((k % 2 == 0)[:, None], np.array(ca)[None], np.array(cb)[None])
            return base * fade[k][:, None] * (0.80 + 0.2 * smoothstep(2.0, 14.0, c[:, 1]))[:, None]

        tri_colors(env_, gore)
        nb = env_.P * np.array([1.0 / 8.3 ** 2, 0.0, 1.0 / 8.3 ** 2]) + np.array([0.0, 1.0, 0.0]) * ((env_.P[:, 1:2] - 14.5) / 11.5 ** 2)
        env_.N = (nb / np.maximum(np.linalg.norm(nb, axis=1, keepdims=True), 1e-9)).astype(np.float32)   # round, not faceted
        add(env_.move(x, y + 6.0, z), steel, collide="mesh", hung=True)
        bk = [mf.box(5.0, 0.3, 5.0).move(0, -0.3, 0)]
        for sgn in (-1, 1):
            bk.append(mf.box(5.0, 1.1, 0.2).move(0, 0, sgn * 2.4)); bk.append(mf.box(0.2, 1.1, 5.0).move(sgn * 2.4, 0, 0))
        bm = mf.concat(bk).move(x, y, z); bm.C[:, :3] = np.float32((0.86, 0.78, 0.7))
        add(bm, timber, collide="box", hung=True)
        ropes = []
        for sxx in (-1, 1):
            for szz in (-1, 1):
                ropes.append(cyl_between((x + sxx * 2.4, y + 1.1, z + szz * 2.4), (x + sxx * 2.6, y + 9.4, z + szz * 2.6), 0.09, 4))
        add(mf.concat(ropes), dark_m, collide=None, shadows=False, hung=True)
    # the blimp: a sagging advertising airship nobody came back for
    Mb = BLIMP_M
    hull = mf.icosphere(1.0, 2).scale(11.0, 10.0, 34.0)
    hull.flat()
    tri_colors(hull, lambda c: np.where(c[:, 2:3] > 22.0, np.array(BONE)[None],
                                        np.where((np.floor((c[:, 2:3] + 40.0) / 7.0) % 2) == 0, np.array(OXBLOOD)[None], np.array(BONE)[None])))
    fins = [mf.box(0.5, 9.0, 9.0).move(0, 3.0, -31.0), mf.box(0.5, 9.0, 9.0).move(0, -12.0, -31.0), mf.box(20.0, 0.5, 9.0).move(0, -0.25, -31.0)]
    nh = hull.P / np.array([11.0 ** 2, 10.0 ** 2, 34.0 ** 2])
    hull.N = (nh / np.linalg.norm(nh, axis=1, keepdims=True)).astype(np.float32)
    fm = colored(mf.concat(fins), INK); fm.tags = None
    add(mf.concat([hull, fm]).transform(Mb), steel, collide="mesh", hung=True)
    car = [mf.box(4.6, 0.4, 14.0).move(0, -13.2, 2.0)]
    for sgn in (-1, 1):
        car.append(mf.box(0.2, 1.1, 14.0).move(sgn * 2.2, -12.8, 2.0))
    for zz in (-4.0, 2.0, 8.0):
        for sgn in (-1, 1):
            car.append(mf.beam((sgn * 2.1, -12.8, zz), (sgn * 1.6, -9.3, zz), 0.2))
    cm = mf.concat(car); cm.C[:, :3] = np.float32((0.8, 0.74, 0.7))
    add(cm.transform(Mb), timber, collide="box", hung=True)


def build_scatter():
    """Dead trees and a lookout on the Maw: dark, spiky silhouettes at the edges."""
    r2 = np.random.default_rng(41)
    spots = [(-120, 208), (-150, 150), (-140, 120), (-128, -92), (-140, -40), (60, -212), (120, -214), (186, -206), (188, 216), (120, 216),
             (-60, 214), (150, 150), (-30, -84), (176, 96), (-120, 66), (30, 150)]
    trees = []
    for k, (x, z) in enumerate(spots):
        th_ = float(r2.uniform(6.5, 11.0))
        tr = mf.tree_dead(height=th_, seed=100 + k, branches=6)
        trees.append(tr.rotate(y=float(r2.uniform(0, 360))).move(x, ground_y(x, z) - 0.2, z))
        s.box_collider((x, ground_y(x, z) + th_ * 0.4, z), (0.7, th_ * 0.8, 0.7), name="tree_%d" % k)
    tm = mf.concat(trees)
    tm.C[:, :3] = np.float32((0.42, 0.36, 0.36))
    add(tm, timber, collide=None)
    # the Pylon Slalom: six banded obelisks inside the east fence, set to weave between at speed
    pyl, caps_, lights = [], [], []
    for k, (x, z) in enumerate(((171, -110), (159, -70), (171, -30), (159, 50), (171, 90), (159, 130))):
        gy = ground_y(x, z)
        for b_ in range(5):
            seg = mf.cylinder(1.7 - 0.16 * b_, 4.4, 4, caps=False, r_top=1.7 - 0.16 * (b_ + 1)).rotate(y=45)
            pyl.append(colored(seg, OXBLOOD if b_ % 2 == 0 else BONE).move(x, gy - 0.1 + 4.4 * b_, z))
        caps_.append(mf.cone(1.5, 3.4, 4).rotate(y=45).move(x, gy + 21.9, z))
        lights.append(mf.icosphere(0.7, 1).move(x, gy + 25.6, z))
    pm = mf.concat(pyl); pm.tags = None; pm.flat()
    add(pm, steel, collide="mesh")
    add(colored(mf.concat(caps_), HOTPINK), steel, collide="mesh")
    add(mf.concat(lights), amber, collide=None, shadows=False)
    stall(214.0, MID_Z + 17.5, 270.0, TEAL, seed=71)             # ticket booths on the forecourt
    stall(214.0, MID_Z - 17.5, 270.0, OXBLOOD, seed=72)
    mx, mz = MAW_TOP
    look = [mf.cylinder(0.3, 9.0, 6).move(mx - 6, 54, mz + 3), mf.box(5.0, 0.3, 5.0).move(mx - 6, 57.2, mz + 3)]
    add(colored(mf.concat(look), np.array(INK) * 1.8), steel, collide="mesh")
    add(mf.icosphere(0.8, 1).move(mx - 6, 63.6, mz + 3), amber, collide=None, shadows=False)


# =============================================================================================== cover props
def build_cover():
    """Crate stacks, barrels and striped barriers where fights land: cover within a few steps of every loot cluster."""
    r4 = np.random.default_rng(77)
    zones = [((28, 6), 22, 9), ((-10, 62), 16, 6), ((-10, 122), 14, 5), ((-133, 22), 12, 5), ((-133, -8), 12, 4), ((0, -122), 18, 7),
             ((132, -100), 16, 6), ((-20, 168), 26, 7), ((150, -62), 14, 5), ((66, 62), 14, 4), ((-100, 140), 14, 4),
             ((-72, -160), 14, 4), ((160, 160), 16, 4), ((-60, -46), 14, 4), ((172, -165), 14, 4), ((214, 30), 10, 3), ((214, -10), 10, 3),
             ((-150, 120), 14, 4), ((60, -134), 14, 4), ((100, 100), 16, 4), ((-60, 20), 16, 5), ((90, -20), 14, 4)]
    crates, barrels, bars = [], [], []
    tints = [BONE, TEAL, OXBLOOD, MUSTARD, SEAGREEN]
    for (cx, cz), rad, cnt in zones:
        for _ in range(cnt):
            a_ = r4.uniform(0, 2 * math.pi); rr = rad * math.sqrt(r4.uniform(0.15, 1.0))
            x, z = cx + rr * math.sin(a_), cz + rr * math.cos(a_)
            if abs(z - MID_Z) < 9 and -150 < x < 236:              # keep the boulevard runway clear
                continue
            if np.min(np.hypot(GUT[:, 0] - x, GUT[:, 2] - z)) < 17 or min(math.hypot(x - c_[0], z - c_[1]) for c_ in (POND_A, POND_B)) < 18:
                continue
            gy = ground_y(x, z)
            if abs(gy) > 1.6 and abs(gy - 1.2) > 0.2:
                continue
            if any(math.hypot(x - kx, z - kz) < kr + 1.6 for kx, kz, kr in KEEP_OUT):
                continue
            kind = r4.integers(0, 3); yaw = float(r4.uniform(0, 360))
            tint = np.asarray(tints[int(r4.integers(0, len(tints)))]) * float(r4.uniform(0.8, 1.05))
            if kind == 0:
                sz = float(r4.uniform(1.3, 1.7))
                st_ = [mf.box(sz, sz, sz).rotate(y=yaw).move(x, gy - 0.05, z)]
                if r4.random() < 0.55:
                    st_.append(mf.box(sz * 0.8, sz * 0.8, sz * 0.8).rotate(y=yaw + 25).move(x, gy - 0.05 + sz, z))
                if r4.random() < 0.5:
                    st_.append(mf.box(sz, sz * 0.85, sz).rotate(y=yaw + 8).move(x + (sz + 0.15) * math.cos(math.radians(yaw)), gy - 0.05, z - (sz + 0.15) * math.sin(math.radians(yaw))))
                crates.append(colored(mf.concat(st_), np.array([0.92, 0.86, 0.80]) * float(r4.uniform(0.8, 1.1))))
            elif kind == 1:
                for j in range(int(r4.integers(2, 4))):
                    barrels.append(colored(mf.cylinder(0.62, 1.5, 10), tint).move(x + 1.35 * j * math.cos(math.radians(yaw)), gy - 0.05, z - 1.35 * j * math.sin(math.radians(yaw))))
            else:
                bars.append(mf.box(4.4, 1.35, 0.45).rotate(y=yaw).move(x, gy - 0.05, z))
    add(mf.concat(crates), timber, collide="box")
    bm_ = mf.concat(barrels); bm_.tags = None
    add(bm_, steel, collide="mesh")
    add(mf.concat(bars), stripes, collide="box")


# =============================================================================================== ground markings
def build_markings():
    """A chequered start line under the gate and worn pink chevrons down the boulevard: the Midway Strip reads as a
    runway from the first second."""
    add(mf.box(5.0, 0.05, 25.6).move(GATE_X, 0.0, MID_Z), checker, collide=None, shadows=False)
    chev = [(-5.0, 0.0), (3.0, 7.0), (6.5, 7.0), (-1.5, 0.0), (6.5, -7.0), (3.0, -7.0)]
    parts = []
    for k, x in enumerate([222.0, 212.0] + list(np.arange(184.0, -100.0, -28.0))):
        if 84 < x < 130:
            continue
        m = mf.prism([(x + px, MID_Z + pz) for px, pz in chev], h=0.045, y0=0.0)
        parts.append(colored(m, HOTPINK if k % 2 == 0 else BONE))
    add(mf.concat(parts), steel, collide=None, shadows=False)
    # the Tent Run gets its own trail: bone dashes from the stage to the tent door and on to the station
    dashes = []
    for z in list(np.arange(-112.0, 40.0, 13.0)) + list(np.arange(138.0, 172.0, 13.0)):
        if abs(z - MID_Z) < 26 or np.min(np.hypot(GUT[:, 0] + 9.0, GUT[:, 2] - z)) < 12:
            continue
        dashes.append(colored(mf.box(1.1, 0.045, 6.0).move(-9.0, ground_y(-9.0, z) + 0.005, z), np.array(BONE) * 1.05))
    add(mf.concat(dashes), steel, collide=None, shadows=False)
    burst = mf.ring(25.0, 11.0, 24).flat()
    burst = burst.select((np.floor((np.degrees(np.arctan2(burst.P[burst.I].mean(1)[:, 0], burst.P[burst.I].mean(1)[:, 2])) % 360) / 15.0) % 2) == 0)
    add(colored(burst, np.array(OXBLOOD) * 1.1).move(NEEDLE[0], 0.05, NEEDLE[1]), steel, collide=None, shadows=False)


# =============================================================================================== jump pads (g = 9.8)
PADS = []


def solve_apex(p0, p2, apex_y):
    """Launch velocity from p0 that peaks at apex_y and lands at p2 (gravity 9.8, no drag on the way up)."""
    p0, p2 = np.asarray(p0, float), np.asarray(p2, float)
    vy = math.sqrt(2 * G * (apex_y - p0[1]))
    t_ = vy / G + math.sqrt(2 * (apex_y - p2[1]) / G)
    hv = (p2[[0, 2]] - p0[[0, 2]]) / t_
    return np.array([hv[0], vy, hv[1]])


def align_y(n):
    n = unit(n)
    a = np.array([1.0, 0, 0]) if abs(n[0]) < 0.9 else np.array([0, 0, 1.0])
    u = unit(np.cross(a, n)); w = np.cross(u, n)
    Mx = np.eye(4); Mx[:3, 0] = u; Mx[:3, 1] = n; Mx[:3, 2] = w
    return Mx


def pad(pos, vel, kind, radius=1.6, ground=False):
    """Tilted pads sit on a slanted plinth so the whole disc is above the floor and supported."""
    pos = np.asarray(pos, float); v = np.asarray(vel, float)
    if ground:                                                # seat on the highest ground under the footprint
        ring = [(0.0, 0.0)] + [((radius + 0.5) * math.sin(a_), (radius + 0.5) * math.cos(a_)) for a_ in np.linspace(0, 2 * math.pi, 9)[:-1]]
        pos[1] = max(ground_y(pos[0] + dx, pos[2] + dz) for dx, dz in ring) + 0.02
    sp = float(np.linalg.norm(v)); n = v / sp
    c = pos.copy()
    if n[1] < 0.9995:
        lift = (radius + 0.45) * math.sqrt(max(0.0, 1 - n[1] ** 2)) / n[1] + 0.08
        c = pos + [0, lift, 0]
        pl = mf.cylinder(radius + 0.45, 1.0, 24)
        top = pl.P[:, 1] > 0.5
        pl.P[top, 1] = lift - 0.13 - (n[0] * pl.P[top, 0] + n[2] * pl.P[top, 2]) / n[1]
        pl.P[~top, 1] = -0.3
        pl.recompute_normals(False)
        add(pl.move(*pos), s._pad_metal(), collide="mesh", shadows=False)
    s.jump_pad(tuple(c), normal=tuple(n), speed=sp, radius=radius)
    PADS.append(dict(kind=kind, pos=c, vel=v))


RACK_SITES = [(16, 0.0, 4), (28, 0.0, 17), (40, 0.0, 4), (28, 0.0, -5), (20, 0.0, 12), (36, 0.0, 13),                    # midway (6)
              (-18, 0.0, 88), (-2, 0.0, 88), (-10, 0.0, 96), (-10, 0.0, 80), (-4, 0.0, 81),                              # big top (5)
              (-131, 1.2, 4.5), (-131, 1.2, 15.5), (-136, 1.2, 7.5), (-136, 1.2, 12.5)]                                  # pier (4)
RACK_H = 0.62


def build_racks():
    """Weapon tables under the three big loot clusters: dark boxes with a volt edge, so loot sits on something lit and
    deliberate instead of lying on the floor."""
    r6 = np.random.default_rng(606)
    tops, bodies, slabs = [], [], []
    for (x, base, z) in RACK_SITES:
        gy = base if base else ground_y(x, z)
        yaw = float(r6.choice([0.0, 90.0]) + r6.normal(0, 7.0))
        bodies.append(mf.box(2.3, RACK_H - 0.12, 1.3).rotate(y=yaw).move(x, gy - 0.03, z))
        slabs.append(mf.box(2.36, 0.07, 1.36).rotate(y=yaw).move(x, gy + RACK_H - 0.07, z))
        tops.append(mf.box(2.44, 0.05, 1.44).rotate(y=yaw).move(x, gy + RACK_H - 0.13, z))
        claim(x, z, 2.2)
    add(colored(mf.concat(bodies), np.array(INK) * 1.5), steel, collide="box")
    add(colored(mf.concat(slabs), np.array(BONE) * 1.12), steel, collide="box", grimy=False)   # pale top: dark guns read on it
    tm = mf.concat(tops); tm.tags = None
    add(tm, volt, collide=None, shadows=False)


def build_pier_dressing():
    """The pier under the Eye was bare boards: a dead kiosk, a gondola that came down, something to fight round."""
    stall(-143.0, -7.0, 270.0, np.array(INK) * 2.2, seed=91, base=1.15)
    claim(-143.0, -7.0, 5.5)
    stall(-170.0, 40.0, 180.0, OXBLOOD, wrecked=True, seed=92, base=1.15)
    claim(-170.0, 40.0, 5.5)
    piv = np.array([-137.0, 1.2 + 6.9 + 0.32, 34.0])
    fl, shell, frame = gondola(piv, SEAGREEN)
    Mt = translate(piv[0], 1.2, piv[2]) @ rot_y(28.0) @ rot_z(13.0) @ translate(-piv[0], -1.2 - 0.05, -piv[2])
    add(mf.concat([fl, shell, frame]).transform(Mt), steel, collide="box")
    claim(piv[0], piv[2], 5.0)


def build_gameplay():
    DYS, DYT = 14.5, 8.0                                       # station deck, stage deck
    s.warmup((228.0, 0.06, MID_Z), yaw=270)
    # teams: 1 on the coaster station (north), 2 on the pier stage (south); both look in at the park from a deck
    for k in range(12):
        x_ = [-15.0, -7.0, -23.0, 1.0, -31.0, 9.0][k % 6]
        booth = k // 6 == 1 and k % 6 >= 4
        s.team_spawn(1, (x_, DYS + 0.06, 186.0 + 3.5 * (k // 6)), yaw=(90 if x_ < 0 else 270) if booth else 180)
        if booth:
            sg = -1.0 if x_ < 0 else 1.0
            bw = [mf.box(4.8, 2.5, 0.2).move(x_, DYS, 187.75), mf.box(0.2, 2.5, 4.2).move(x_ + sg * 2.3, DYS, 189.75)]
            add(colored(mf.concat(bw), TEAL if x_ < 0 else OXBLOOD), steel, collide="box")
    for k in range(12):
        x_ = [-2.5, 2.5, -7.5, 7.5, -12.5, 12.5][k % 6]                # the outer pairs stand behind the amp stacks and face in
        s.team_spawn(2, (x_, DYT + 0.06, -143.5 - 3.5 * (k // 6)), yaw=0 if abs(x_) < 10 else (90 if x_ < 0 else 270))
    mx, mz = MAW_TOP
    ffa = [
        (214, 0.06, 2, 270), (20, DYS + 0.06, 187, 200), (9, DYT + 0.06, -145, 350), (-134, 1.26, 30, 100),
        (mx + 26.0 * math.sin(math.radians(50)), 56.66, mz + 26.0 * math.cos(math.radians(50)), 50), (127, 1.06, -117, 315), (-10, 0.06, 34, 200), (40, 0.06, -28, 300),
        (150, 7.16, -46, 300), (GUT_BRIDGE[0], 3.06, GUT_BRIDGE[2], 270), (-94, 0.06, 150, 135), (72, 0.06, 46, 250),
        (-60, 0.06, -150, 45), (-208, 1.26, 10, 90), (120, 0.06, 176, 215), (170, 0.06, -170, 315),
        (-24, 0.06, 96, 110), (-124, 0.06, 176, 135), (-70, 0.06, -42, 30), (GUT_SPAWN[0], -3.94, GUT_SPAWN[2], 62),
        (60, 0.06, -130, 0), (176, 0.06, 150, 225), (-150, 0.06, 118, 120), (-96, 0.06, -116, 60),
    ]
    def gnd(p):                                               # ground-level markers follow the terrain
        x, y, z = float(p[0]), float(p[1]), float(p[2])
        return (x, ground_y(x, z) + y, z) if abs(y) < 0.07 else (x, y, z)

    for x, y, z, yaw in ffa:
        s.spawn(gnd((x, y, z)), yaw=yaw)
    # loot: three big clusters first (midway, big top ring, pier), then small ones at every landmark
    loot = [(x, (base if base else ground_y(x, z)) + RACK_H + 0.04, z) for (x, base, z) in RACK_SITES]      # on the weapon tables
    loot += [
        (-40, DYS + 0.06, 203.5), (-30, DYS + 0.06, 203.5), (-35, DYS + 0.06, 188.5),                              # station
        (-9, DYT + 0.06, -151), (9, DYT + 0.06, -151), (0, DYT + 0.06, -150),                                      # stage
        (139, 1.06, -119), (127, 1.06, -127), (134, 0.06, -100),                                                   # needle foot
        (139, 112.06, -122), (125, 112.06, -122), (132, 58.06, -114.6), (132, 58.06, -129.4),                      # needle decks
        (mx - 3, 54.06, mz + 5), (mx + 4, 54.06, mz - 3),                                                          # the Maw
        (WHEEL_C[0], WHEEL_C[1] + WHEEL_R - 6.54, WHEEL_C[2]), (WHEEL_C[0], WHEEL_C[1] - WHEEL_R - 6.54, WHEEL_C[2]),  # gondolas
        (142, 0.41, -50), (158, 0.41, -42), (150, 0.41, -38),                                                      # bumper cars
        (-94, -3.94, -150), (-86, -3.94, -158), (88, -3.94, -52), (100, -3.94, 52),                                # the Gutter
        (-97, 0.06, 150), (-113, 0.06, 168), (55, 0.06, 66), (71, 0.06, 44),                                       # helter, swing
        (130, 0.06, 176), (100, 0.06, 216), (28, 0.06, -174), (224, 0.06, 24), (224, 0.06, -4),                    # corners
        (30.5, 0.76, -30), (18, 0.76, -37),                                                                        # carousel
        (26, DYS + 0.06, 203.5), (32, DYS + 0.06, 188.5), (80, 0.06, 2), (134, 0.06, 18), (-200, 1.26, 6), (-200, 1.26, 14),   # by lone spawns
        (176, 0.06, -160), (160, 0.06, -176), (-62, 0.06, -50), (-78, 0.06, -36), (142, 0.06, -158), (-142, 0.06, 124),
        (-156, 0.06, 110), (170, 0.06, 160), (GUT_LOOT[0], -3.94, GUT_LOOT[2]), (66, 0.06, -138),
    ]
    # iteration 2: the Crossroads decks, the Whip, the Squat, the Wall of Death, the Camp
    y2 = XR_H * 2 / 3
    loot += [(XROADS[0][0], y2 + 0.06, XROADS[0][1] - 1.2), (XROADS[3][0], y2 + 0.06, XROADS[3][1] + 1.2),
             (XROADS[1][0], XR_H + 0.06, XROADS[1][1]), (XROADS[2][0], XR_H + 0.06, XROADS[2][1]),
             (CAMP_T[0], CAMP_H + 0.06, CAMP_T[1]), (138, 0.06, 104), (140, 0.06, 127),
             (-88, 0.06, -78), (-70, 0.06, -84), (-112, 0.06, -92.5),
             (WOD_C[0] + 14.2, WOD_H + 0.06, WOD_C[1]), (WOD_C[0] - 14.2, WOD_H + 0.06, WOD_C[1]), (WOD_C[0] + 5.0, 0.06, WOD_C[1] - 4.0)]
    for PW_, f_ in ((WHIP_PW, 0.5), (WHIP_PE, 0.3), (WHIP_PE, 0.72)):
        q = PW_[int(len(PW_) * f_)]
        loot.append((q[0], q[1] + 0.06, q[2]))
    for (bx, by, bz, _) in BALLOONS[:5]:
        loot.append((bx, by + 0.06, bz))
    loot.append(P(BLIMP_M, (0, -12.74, 4.0)))
    for p in loot:
        s.loot(gnd(p))
    for p in ((0, DYT, -153.0), (-60, DYS, 204.0), (0, 0.0, 122.0), (-172, 1.2, -22), (137, 1.0, -127), (118, 0.0, -6)):
        s.health_station(gnd(p))
    # pads
    nx, nz_ = NEEDLE
    pad((nx - 26.0, 0.0, nz_), solve_apex((nx - 26.0, 1.0, nz_), (nx - 7.5, 113.0, nz_), 119.0), "needle-catapult", 1.8, ground=True)
    for x in (-46.0, 24.0):
        pad((x, 0.0, 171.0), solve_apex((x, 1.0, 171.0), (x, DYS + 1.0, 186.5), 20.5), "to-station", ground=True)
    for x in (-25.0, 25.0):
        pad((x, 0.0, -128.0), solve_apex((x, 1.0, -128.0), (x * 0.2, DYT + 1.0, -141.8), 14.0), "to-stage", ground=True)
    pad((-146.0, 1.2, 28.0), solve_apex((-146.0, 2.2, 28.0), (-146.0, AXLE_DECK_Y + 1.0, 11.5), AXLE_DECK_Y + 5.5), "to-axle-deck")
    pad((-104.0, 0.0, -104.0), solve_apex((-104.0, 1.0, -104.0), (mx, 55.0, mz), 63.0), "to-maw-summit", 1.8, ground=True)
    pad((TENT_C[0], 0.0, TENT_C[1]), (0.0, math.sqrt(2 * G * 78.0), 0.0), "out-of-the-big-top", 1.8, ground=True)
    pad((-38.0, 0.0, -18.4), (0.0, 22.0, 0.0), "high-striker", ground=True)
    pad((POND_A[0] + 3, -4.0, POND_A[1] + 2), solve_apex((POND_A[0] + 3, -3.0, POND_A[1] + 2), (-72.0, 1.0, -164.0), 9.0), "out-of-the-gutter")
    # iteration 2: up onto the Crossroads, the crow's nest, and out of the Wall of Death
    tx, tz = XROADS[1]
    pad((tx + 9.0, 0.0, tz + 9.0), solve_apex((tx + 9.0, 1.0, tz + 9.0), (tx, XR_H + 1.0, tz), XR_H + 6.0), "to-crossroads", ground=True)
    pad((CAMP_T[0] - 10.0, 0.0, CAMP_T[1]), solve_apex((CAMP_T[0] - 10.0, 1.0, CAMP_T[1]), (CAMP_T[0], CAMP_H + 1.0, CAMP_T[1]), CAMP_H + 6.0),
        "to-crows-nest", ground=True)
    pad((WOD_C[0], 0.0, WOD_C[1]), (0.0, 28.0, 0.0), "wall-of-death", 1.8, ground=True)
    # team launchers: off the deck edge and up, a head start for the first glide
    pad((-62.0, DYS, 183.6), np.array([0.0, math.sin(math.radians(52)), -math.cos(math.radians(52))]) * 30.0, "team-1-launch")
    pad((16.0, DYT, -141.6), np.array([0.0, math.sin(math.radians(52)), math.cos(math.radians(52))]) * 30.0, "team-2-launch")
    # score faces: stage lintel, station canopy, inside of the gate
    s.scoreboard((0.0, 30.2, -154.3), 0.0, 13.0, height=3.2, trim="#ff2e88")
    s.scoreboard((-15.0, DYS + 9.3, 196.9), 180.0, 14.0, height=3.4, trim="#ff2e88")
    s.scoreboard((GATE_X - 2.8, 23.4, MID_Z), 270.0, 12.0, height=2.9, trim="#ff2e88")
    s.team_launch(pods=False)
    s.kill_floor(-14.0)
    s.camera_far(3600)
    s.host_preset("SCREAMLINE RUSH", mode="respawn", teams=2, max_players=12, damage=3.0, time_limit=600, score_limit=60,
                  respawn_delay=3.0, jetpack=True, vehicles=False, tanks=False, helicopters=False)


def simulate_pads(out):
    """Fly every pad in SPEED physics (g = 9.8, quadratic drag on the way down) against the built collision."""
    from mapforge.mapdata import MapData
    bvh = MapData(out).collision_bvh()
    k_drag = G / 70.0 ** 2
    rows = json.load(open(os.path.join(out, "gameplay.json")))["jumpPads"]
    report = []
    for i, (row, meta) in enumerate(zip(rows, PADS)):
        p = np.asarray(row["position"], float) + [0, 1.0, 0]
        v = np.asarray(row["normal"], float) * row["speed"]
        apex, land, dt = p[1], None, 1 / 120.0
        for _ in range(int(20 / dt)):
            a = np.array([0, -G, 0])
            if v[1] < 0:
                a = a - k_drag * np.linalg.norm(v) * v
            nv = v + a * dt
            npos = p + (v + nv) / 2 * dt
            seg = npos - p; L = float(np.linalg.norm(seg))
            tt, tri, _, _ = bvh.intersect([p], [seg / max(L, 1e-9)], L)
            if tri[0] >= 0:
                land = p + seg / L * tt[0]
                break
            p, v = npos, nv
            apex = max(apex, p[1])
        base = np.asarray(row["position"], float)
        report.append("pad %2d %-20s v=%4.1f m/s  apex y=%6.1f (+%5.1f)  -> %s" % (
            i, meta["kind"], row["speed"], apex - 1.0, apex - base[1] - 1.0,
            "lands at (%.1f, %.1f, %.1f)%s" % (land[0], land[1], land[2], "  [still rising]" if v[1] > 0 else "") if land is not None else "NO LANDING"))
    return report


# =============================================================================================== iteration 2: the interior
# The first blind round faulted a bare, flat middle. Everything below stands inside the coaster circuit:
#   the Crossroads   four squat-built scaffold towers (36 m) round the crossing of the Midway Strip and the Tent Run,
#                    joined by sagging plank bridges at 24 m: a gate on both axes, decks to land and fight on
#   the Whip         a wrecked inner coaster, in two pieces with a gap, 22-42 m up, eight mint hoops: the inner racing
#                    line, walkable, crossing the boulevard twice
#   the Squat        container stacks, a bus on its side, burnt cars, dirt jumps (south-west)
#   the Wall of Death  a timber motordrome with a gallery and a launcher inside (south-east)
#   the Camp         a crow's-nest tower, caravans, a van (north-east)
XROADS = [(-26.0, 32.0), (6.0, 32.0), (-26.0, -12.0), (6.0, -12.0)]
XR_H, XR_LV = 36.0, 3
CAMP_T = (138.0, 116.0); CAMP_H = 44.0
WOD_C = (92.0, -152.0); WOD_H = 11.0
WHIP_W = [(-118, 22, 132), (-104, 27, 100), (-88, 33, 62), (-74, 35, 22), (-64, 32, -14), (-46, 27, -42), (-18, 24, -56)]
WHIP_E = [(22, 24, -50), (60, 27, -44), (96, 30, -42), (128, 34, -14), (134, 38, 26), (124, 41, 66), (104, 40, 104), (92, 38, 126)]
TW = dict(posts=[], light=[], decks=[], clad=[], cloth=[], bulbs=[], dark=[], banner=[])
KEEP_OUT = []                                   # (x, z, r): loose cover props stay off these spots


def claim(x, z, r):
    KEEP_OUT.append((float(x), float(z), float(r)))


def lattice_tower(x, z, h, levels, w=6.4, seed=0, base=None, flag=True, banners=()):
    """Squat-built scaffold tower: posts, ledgers, X braces, plank decks with a hatch corner, scrap-sheet screens."""
    r6 = np.random.default_rng(1000 + seed)
    gy = ground_y(x, z) if base is None else base
    hw = w / 2
    claim(x, z, hw + 2.5)
    for sx in (-1, 1):
        for sz in (-1, 1):
            TW["posts"].append(mf.beam((x + sx * hw, gy - 0.5, z + sz * hw), (x + sx * hw, gy + h + 1.3, z + sz * hw), 0.36))
    step = h / levels
    tints = [np.array(INK) * 2.0, OXBLOOD, RUST, SEAGREEN, np.array(BONE) * 0.8, np.array(INK) * 1.4, MUSTARD]
    for k in range(1, levels + 1):
        y = gy + step * k
        for sg in (-1, 1):
            TW["light"].append(mf.beam((x - hw, y - 0.16, z + sg * hw), (x + hw, y - 0.16, z + sg * hw), 0.2, 0.3))
            TW["light"].append(mf.beam((x + sg * hw, y - 0.16, z - hw), (x + sg * hw, y - 0.16, z + hw), 0.2, 0.3))
        y0 = y - step
        for sg in (-1, 1):
            if k % 2:
                TW["light"].append(mf.beam((x - hw, y0 + 0.2, z + sg * hw), (x + hw, y - 0.5, z + sg * hw), 0.15))
                TW["light"].append(mf.beam((x + hw, y0 + 0.2, z + sg * hw), (x - hw, y - 0.5, z + sg * hw), 0.15))
            else:
                TW["light"].append(mf.beam((x + sg * hw, y0 + 0.2, z - hw), (x + sg * hw, y - 0.5, z + hw), 0.15))
                TW["light"].append(mf.beam((x + sg * hw, y0 + 0.2, z + hw), (x + sg * hw, y - 0.5, z - hw), 0.15))
        d = w + 1.0; hole = 2.4
        cxs, czs = [(1, 1), (-1, 1), (-1, -1), (1, -1)][k % 4]
        if k == levels:
            TW["decks"].append(mf.box(d, 0.24, d).move(x, y - 0.24, z))
        else:
            TW["decks"].append(mf.box(d, 0.24, d - hole).move(x, y - 0.24, z - czs * hole / 2))
            TW["decks"].append(mf.box(d - hole, 0.24, hole).move(x - cxs * hole / 2, y - 0.24, z + czs * (d - hole) / 2))
        for f in range(4):
            if r6.random() < (0.8 if k == levels else 0.4):
                ph = float(r6.uniform(1.1, 1.45)) if k == levels else float(r6.uniform(1.5, 2.7))
                pw = w - float(r6.uniform(0.3, 1.8))
                Mx = translate(x, y, z) @ rot_y(90.0 * f)
                sheet = mf.box(pw, ph, 0.1).rotate(z=float(r6.normal(0, 2.2))).move(float(r6.uniform(-0.3, 0.3)), 0.0, hw + 0.25)
                tint = np.asarray(tints[int(r6.integers(0, len(tints)))]) * float(r6.uniform(0.85, 1.1))
                TW["clad"].append(colored(sheet.transform(Mx), tint))
                if ph > 1.3 and r6.random() < 0.55:
                    nrm = (Mx @ np.array([0.0, 0.0, 1.0, 0.0]))[:3]
                    tag(P(Mx, (0.0, ph / 2, hw + 0.30)), nrm, min(ph * 0.92, 2.2), int(r6.integers(0, 16)), off=0.04)
    for f in banners:                                          # long torn banners down the outer faces
        Mx = translate(x, gy, z) @ rot_y(90.0 * f)
        yt = h - 0.6; yb = h - float(r6.uniform(13.0, 17.0))
        pts = [(-1.8, yt), (1.8, yt), (1.8, yb + 2.2), (0.9, yb + 0.6), (0.2, yb + 1.9), (-0.7, yb), (-1.8, yb + 1.4)]
        Pb = np.array([P(Mx, (px_, py_, hw + 0.5)) for px_, py_ in pts])
        bn = mf.Mesh(Pb, np.array([[0, k_, k_ + 1] for k_ in range(1, len(pts) - 1)]), None, np.array(pts))
        TW["banner"].append(colored(bn, np.array([1.0, 0.95, 0.9]) * float(r6.uniform(0.75, 1.0))))
        TW["light"].append(mf.beam(P(Mx, (-2.0, yt, hw + 0.5)), P(Mx, (2.0, yt, hw + 0.5)), 0.12))
    if flag:                                                   # a torn black flag on a pole
        sx, sz = [(1, 1), (-1, 1), (-1, -1), (1, -1)][seed % 4]
        px, pz = x + sx * hw, z + sz * hw
        TW["dark"].append(mf.beam((px, gy + h + 1.3, pz), (px, gy + h + 6.4, pz), 0.12))
        fl = mf.Mesh(np.array([[px, gy + h + 6.2, pz], [px, gy + h + 4.2, pz], [px + 2.9 * sx, gy + h + 4.9, pz + 0.5],
                               [px + 3.3 * sx, gy + h + 6.0, pz + 0.3], [px + 2.0 * sx, gy + h + 5.3, pz + 0.2]]),
                     np.array([[0, 1, 4], [0, 4, 3], [1, 2, 4]]))
        TW["cloth"].append(colored(fl, np.array(INK) * 1.1))
    TW["bulbs"].append(mf.icosphere(0.5, 1).move(x - hw, gy + h + 1.9, z - hw))
    return gy + h


def rope_bridge(p0, p1, sag=1.5, width=2.2, seg=12):
    """Sagging plank bridge with rope rails between two decks."""
    p0 = np.asarray(p0, float); p1 = np.asarray(p1, float)
    u = np.linspace(0, 1, seg + 1)
    path = p0[None] * (1 - u[:, None]) + p1[None] * u[:, None]
    path[:, 1] -= sag * np.sin(np.pi * u)
    T = np.gradient(path, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
    bb = np.cross(np.tile([0.0, 1.0, 0.0], (len(u), 1)), T); bb /= np.linalg.norm(bb, axis=1, keepdims=True)
    nn = np.cross(T, bb)
    hw = width / 2
    prof = [(-hw, -0.14), (hw, -0.14), (hw, 0.0), (-hw, 0.0)]
    deck = frame_sweep(path, prof, bb, nn)
    deck.C[:, :3] = np.float32((0.84, 0.78, 0.74))
    add(deck, timber, collider=frame_sweep(path, prof, bb, nn, flat=False), hung=True)
    rails = []
    for sg in (-1, 1):
        e = sg * hw
        rails.append(frame_sweep(path, [(e - 0.05, 0.98), (e + 0.05, 0.98), (e + 0.05, 1.08), (e - 0.05, 1.08)], bb, nn))
        for k in range(0, seg + 1, 2):
            a = path[k] + bb[k] * e
            rails.append(mf.beam(tuple(a), tuple(a + nn[k] * 1.05), 0.09))
    rm = mf.concat(rails); rm.tags = None
    add(rm, dark_m, collide=None, hung=True)


def light_string(p0, p1, sag=2.0, n=9, r=0.4):
    p0 = np.asarray(p0, float); p1 = np.asarray(p1, float)
    u = np.linspace(0, 1, n + 2)
    pts = p0[None] * (1 - u[:, None]) + p1[None] * u[:, None]
    pts[:, 1] -= sag * np.sin(np.pi * u)
    for a, b in zip(pts[:-1], pts[1:]):
        TW["dark"].append(mf.beam(tuple(a), tuple(b), 0.06))
    for p in pts[1:-1]:
        TW["bulbs"].append(mf.icosphere(r, 0).move(p[0], p[1] - r, p[2]))


def build_crossroads():
    tops = []
    for k, (x, z) in enumerate(XROADS):
        tops.append(lattice_tower(x, z, XR_H, XR_LV, seed=k, banners=[(0, 3), (0, 1), (2, 3), (2, 1)][k]))
    # a painted ring on the tarmac under the crossing: pink and bone blocks, worn
    ring = mf.ring(21.0, 18.6, 48).flat()
    tri_colors(ring, lambda c: np.where((np.floor((np.degrees(np.arctan2(c[:, 0:1], c[:, 2:3])) % 360) / 15.0) % 2) == 0,
                                        np.array(HOTPINK)[None] * 0.9, np.array(BONE)[None]))
    add(ring.move(-10.0, 0.05, MID_Z), steel, collide=None, shadows=False)
    e = 3.7
    y2 = XR_H * 2 / 3
    (ax, az), (bx, bz), (cx, cz), (dx_, dz_) = XROADS
    rope_bridge((ax + e, y2, az), (bx - e, y2, bz), sag=1.3)            # north side
    rope_bridge((cx + e, y2, cz), (dx_ - e, y2, dz_), sag=1.3)          # south side
    rope_bridge((ax, y2, az - e), (cx, y2, cz + e), sag=1.8)            # west side, over the boulevard
    rope_bridge((bx, y2, bz - e), (dx_, y2, dz_ + e), sag=1.8)          # east side
    light_string((ax, XR_H + 1.6, az), (dx_, XR_H + 1.6, dz_), sag=3.2, n=11)
    light_string((bx, XR_H + 1.6, bz), (cx, XR_H + 1.6, cz), sag=3.2, n=11)
    # canvas caps on three of the four tops (the fourth is where the pad lands): from the air the lattice alone is
    # too thin to read, a block of pink and black cloth makes the crossing a landmark
    caps, legs = [], []
    for k, (x, z) in enumerate(XROADS):
        if k == 1:
            continue
        ye, ya, h_ = XR_H + 3.5, XR_H + 7.2, 4.7
        cor = [(x - h_, ye, z - h_), (x + h_, ye, z - h_), (x + h_, ye, z + h_), (x - h_, ye, z + h_)]
        for q in range(4):
            a_, b_ = np.array(cor[q]), np.array(cor[(q + 1) % 4])
            Pv = np.array([a_, b_, (x, ya, z)])
            tri = mf.Mesh(Pv, np.array([[0, 2, 1]]), None, np.array([[0.0, 0.0], [2 * h_, 0.0], [h_, 6.0]]))
            caps.append(colored(tri, np.array(HOTPINK) * 0.80 if (q + k) % 2 == 0 else np.array(INK) * 1.5))
        for sx_, sz_ in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            legs.append(mf.box(0.2, 3.6, 0.2).move(x + sx_ * 3.0, XR_H, z + sz_ * 3.0))
    add(mf.concat(caps), canvas, collide="mesh")
    lm_ = colored(mf.concat(legs), np.array(INK) * 1.6); lm_.tags = None
    add(lm_, steel, collide=None)


def whip_blocked(x, z):
    if np.min(np.hypot(GUT[:, 0] - x, GUT[:, 2] - z)) < 10.5:
        return True
    if min(math.hypot(x - c_[0], z - c_[1]) for c_ in (POND_A, POND_B)) < 18:
        return True
    if abs(z - MID_Z) < 27 and -150 < x < 236:
        return True
    for (cx, cz, r) in ((TENT_C[0], TENT_C[1], TENT_R + 5), (24, -34, 14), (62, 56, 16), (-38, -23, 6), (150, -46, 21)):
        if math.hypot(x - cx, z - cz) < r:
            return True
    return any(math.hypot(x - tx, z - tz) < 8 for tx, tz in XROADS)


def whip_piece(ctrl, droop0, droop1, hoop_rows, seed):
    dense = mf.catmull_rom(np.array(ctrl, float), 10)
    Pp = resample(dense, 4.0)
    n_ = len(Pp)
    for k in range(5):                                          # a broken end hangs down
        dz = ((5 - k) / 5.0) ** 2 * 4.0
        if droop0:
            Pp[k, 1] -= dz
        if droop1:
            Pp[n_ - 1 - k, 1] -= dz
    T = np.gradient(Pp, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
    bb = np.cross(np.tile([0.0, 1.0, 0.0], (n_, 1)), T); bb /= np.linalg.norm(bb, axis=1, keepdims=True)
    nn = np.cross(T, bb)
    sl = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Pp, axis=0), axis=1))])
    mixk = smoothstep(-0.3, 0.3, nz.fbm2(sl / 26.0, np.full_like(sl, seed * 3.7), 3, seed=83 + seed))[:, None]
    cols = np.array(SEAGREEN)[None] * 1.25 * (1 - mixk) + np.array(RUST)[None] * 1.1 * mixk
    prof = [(-1.7, -0.55), (1.7, -0.55), (1.7, 0.4), (1.45, 0.4), (1.45, 0.0), (-1.45, 0.0), (-1.45, 0.4), (-1.7, 0.4)]
    body = frame_sweep(Pp, prof, bb, nn, row_colors=cols)
    add(body, steel, collider=frame_sweep(Pp, prof, bb, nn, flat=False), hung=True)
    walk = frame_sweep(Pp, [(-1.45, 0.03), (1.45, 0.03)], bb, nn, closed_profile=False, orient="n",
                       row_colors=np.tile(np.array([[0.98, 0.92, 0.86]]), (n_, 1)))
    walk.UV = walk.UV[:, ::-1].copy()
    add(walk, timber, collide=None, shadows=False, hung=True, grimy=False)
    legs, feet = [], []
    for i in range(3, n_ - 2, 5):
        top = Pp[i] - nn[i] * 0.55
        bh = np.array([bb[i][0], 0.0, bb[i][2]]); bh /= max(np.linalg.norm(bh), 1e-6)
        gy0 = ground_y(top[0], top[2])
        h = top[1] - gy0
        fa, fb = top + bh * 0.2 * h, top - bh * 0.2 * h
        if not whip_blocked(fa[0], fa[2]) and not whip_blocked(fb[0], fb[2]):
            for f in (fa, fb):
                fy = ground_y(f[0], f[2])
                legs.append(cyl_between((f[0], fy - 0.6, f[2]), top, 0.36, 6, r_top=0.26))
                feet.append(mf.box(1.5, 0.45, 1.5).move(f[0], fy - 0.1, f[2]))
                claim(f[0], f[2], 2.2)
            mid = 0.5
            legs.append(cyl_between(top + (fa - top) * mid + [0, (ground_y(fa[0], fa[2]) - fa[1]) * 0, 0],
                                    top + (fb - top) * mid, 0.16, 5))
        elif not whip_blocked(top[0], top[2]):
            legs.append(cyl_between((top[0], gy0 - 0.6, top[2]), top, 0.42, 6, r_top=0.3))
            feet.append(mf.box(1.7, 0.45, 1.7).move(top[0], gy0 - 0.1, top[2]))
            claim(top[0], top[2], 2.4)
    if legs:
        lm = colored(mf.concat(legs), np.array(RUST) * 1.25)
        lm.gradient(bottom=(0.7, 0.68, 0.7), top=(1.0, 1.0, 1.0), y0=0, y1=30)
        add(lm, steel, collide="mesh")
        add(colored(mf.concat(feet), np.array(INK) * 2.2), steel, collide="box")
    for i in hoop_rows:
        i = int(np.clip(round(i * (n_ - 1)), 2, n_ - 3))
        c = Pp[i] + nn[i] * 5.2
        Mx = np.eye(4)
        Mx[:3, 0] = nn[i]; Mx[:3, 1] = T[i]; Mx[:3, 2] = bb[i]; Mx[:3, 3] = c
        add(mf.torus(8.0, 0.42, 24, 5).transform(Mx), ghost, collider=mf.torus(8.0, 0.42, 12, 4).transform(Mx), shadows=False, hung=True)
    return Pp


def build_whip():
    pw = whip_piece(WHIP_W, False, True, (0.16, 0.40, 0.63, 0.86), 1)
    pe = whip_piece(WHIP_E, True, False, (0.14, 0.38, 0.62, 0.86), 2)
    # each outer end lands on a tower: the old loading platforms
    lattice_tower(WHIP_W[0][0] - 2.0, WHIP_W[0][2] + 3.0, WHIP_W[0][1], 2, seed=11, banners=(1,))
    lattice_tower(WHIP_E[-1][0] - 2.4, WHIP_E[-1][2] + 2.6, WHIP_E[-1][1], 3, seed=12, banners=(1, 0))
    return pw, pe


def scrap_box(w, h, d, x, y, z, yaw=0.0, tint=RUST, roll=0.0, pitch=0.0):
    m = mf.box(w, h, d)
    if roll or pitch:
        m.rotate(x=pitch, z=roll)
    return colored(m.rotate(y=yaw).move(x, y, z), np.asarray(tint, float))


def side_tags(x, y, z, yaw, half_w, length, hgt, r6, p=0.6, size=2.2):
    """Spray marks on the two long sides of a box standing at (x, y, z) with its length along local z."""
    Mx = translate(x, y, z) @ rot_y(yaw)
    for sg in (-1, 1):
        if r6.random() < p:
            nrm = (Mx @ np.array([float(sg), 0.0, 0.0, 0.0]))[:3]
            tag(P(Mx, (sg * half_w, hgt * 0.5, float(r6.uniform(-0.3, 0.3)) * length)), nrm, size, int(r6.integers(0, 16)), off=0.04)


def car(x, z, yaw, tint, y=None, flipped=False, parts=None):
    gy = ground_y(x, z) - 0.05 if y is None else y
    b = scrap_box(1.9, 0.75, 4.3, x, gy + (0.0 if not flipped else 0.6), z, yaw, tint)
    cab_y = gy + 0.75 if not flipped else gy
    c = scrap_box(1.7, 0.6, 2.0, x - 0.3 * math.sin(math.radians(yaw)), cab_y, z - 0.3 * math.cos(math.radians(yaw)), yaw, np.asarray(tint) * 0.7)
    parts += [b, c]
    return gy + 1.35


def build_squat():
    r6 = np.random.default_rng(303)
    boxes = []
    conts = [(-112.0, -86.0, 90.0, 0, OXBLOOD), (-98.6, -86.5, 87.0, 0, TEAL), (-105.5, -86.2, 91.0, 1, np.array(RUST) * 1.2),
             (-62.0, -96.0, 35.0, 0, SEAGREEN), (-62.0, -96.0, 35.0, 1, np.array(OXBLOOD) * 0.9), (-61.2, -95.0, 72.0, 2, np.array(INK) * 2.2),
             (-84.0, -70.0, 115.0, 0, np.array(BONE) * 0.85), (-46.0, -90.0, 10.0, 0, RUST), (-126.0, -80.0, 4.0, 0, np.array(INK) * 2.0),
             (-126.4, -79.0, 8.0, 1, MUSTARD), (-74.0, -108.0, 60.0, 0, np.array(TEAL) * 1.1), (-73.0, -107.4, 64.0, 1, np.array(BONE) * 0.8),
             (-98.0, -100.0, 5.0, 0, np.array(INK) * 2.4), (-62.6, -95.6, 30.0, 3, MUSTARD)]
    L = 12.2
    for (x, z, yaw, lv, tint) in conts:
        gy = ground_y(x, z) - 0.06
        boxes.append(scrap_box(2.5, 2.6, L, x, gy + lv * 2.6, z, yaw, np.asarray(tint) * float(r6.uniform(0.9, 1.08))))
        side_tags(x, gy + lv * 2.6, z, yaw, 1.25, L, 2.6, r6)
        if lv == 0:
            for sg in (-1, 0, 1):
                claim(x + sg * 4.5 * math.sin(math.radians(yaw)), z + sg * 4.5 * math.cos(math.radians(yaw)), 3.6)
    # a bus on its side, windows punched out
    bx, bz, byaw = -93.0, -50.0, 22.0
    gy = ground_y(bx, bz) - 0.05
    boxes.append(scrap_box(3.0, 2.5, 11.0, bx, gy, bz, byaw, np.array(BONE) * 0.7))
    Mb = translate(bx, gy, bz) @ rot_y(byaw)
    win = mf.box(0.9, 0.06, 9.6).move(0.55, 2.5, 0.0)
    TW["dark"].append(win.transform(Mb))
    side_tags(bx, gy, bz, byaw, 1.5, 11.0, 2.5, r6, p=1.0, size=2.3)
    for sg in (-1, 0, 1):
        claim(bx + sg * 4.0 * math.sin(math.radians(byaw)), bz + sg * 4.0 * math.cos(math.radians(byaw)), 3.6)
    # burnt cars, one stack of three
    for (x, z, yaw, tint) in ((-70.0, -62.0, 40.0, SOOT), (-100.0, -72.0, -20.0, RUST), (-52.0, -76.0, 100.0, np.array(SOOT) * 1.2),
                              (-136.0, -100.0, 60.0, np.array(RUST) * 0.9), (214.0, 44.0, 20.0, SOOT), (-40.0, 150.0, 75.0, np.array(RUST) * 1.1),
                              (176.0, -196.0, -35.0, SOOT), (118.0, -66.0, 10.0, np.array(RUST) * 0.95)):
        car(x, z, yaw, tint, parts=boxes); claim(x, z, 3.4)
    sx_, sz_ = -117.0, -103.0
    y1 = car(sx_, sz_, 15.0, RUST, parts=boxes)
    y2 = car(sx_ + 0.2, sz_ - 0.1, 32.0, SOOT, y=y1, parts=boxes)
    car(sx_ - 0.1, sz_ + 0.2, -6.0, np.array(OXBLOOD) * 0.8, y=y2, flipped=True, parts=boxes)
    claim(sx_, sz_, 4.0)
    add(mf.concat(boxes), scrap, collide="box")
    # tyre heaps
    tyres = []
    for (x, z) in ((-80.0, -80.0), (-110.0, -70.0), (-56.0, -62.0), (122.0, 96.0), (-130.0, -98.0)):
        gy = ground_y(x, z)
        for j in range(5):
            a_ = float(r6.uniform(0, 2 * math.pi)); rr = float(r6.uniform(0.0, 1.5))
            t_ = mf.cylinder(0.55, 0.3, 8)
            if j == 4:
                t_.rotate(x=78.0).rotate(y=float(r6.uniform(0, 360)))
                tyres.append(t_.move(x + 1.3, gy + 0.5, z + 0.4))
            else:
                tyres.append(t_.move(x + rr * math.sin(a_), gy - 0.03 + 0.3 * (j % 2 if rr < 0.7 else 0), z + rr * math.cos(a_)))
        claim(x, z, 2.6)
    tm = colored(mf.concat(tyres), (1.25, 1.2, 1.25)); tm.tags = None
    add(tm, dark_m, collide=None, grimy=False)


BARRELS = [(-76.0, -77.0, 0.0), (130.0, 108.0, 0.0), (-31.0, 41.0, 0.0), (-140.0, -22.0, 1.2), (-20.0, -122.0, 0.0), (219.0, 20.5, 0.0),
           (-52.0, 166.0, 0.0), (100.0, -134.0, 0.0)]


def build_barrels():
    """Burn barrels: the only fires left on the island. Emissive coals and a pooled light each."""
    drums, coals = [], []
    for (x, z, base) in BARRELS:
        gy = base if base else ground_y(x, z)
        drums.append(mf.cylinder(0.46, 1.05, 10, caps=False).move(x, gy - 0.03, z))
        coals.append(mf.disc(0.44, 10).move(x, gy + 0.9, z))
        coals.append(mf.cone(0.3, 0.8, 5, cap=False).move(x, gy + 0.9, z))
        s.light((x, gy + 1.6, z), "#ff8a3a", intensity=8.0, range=13.0)
        s.box_collider((x, gy + 0.5, z), (0.9, 1.05, 0.9), name="barrel_%d_%d" % (int(x), int(z)))
        claim(x, z, 2.0)
    dm = colored(mf.concat(drums), np.array(RUST) * 0.9); dm.tags = None
    add(dm, scrap, collide=None)
    add(mf.concat(coals), amber, collide=None, shadows=False)


def build_wall_of_death():
    cx, cz = WOD_C
    gy = ground_y(cx, cz)
    H = WOD_H
    outer = mf.lathe([(12.1, -0.4), (12.9, H)], 24, smooth=True)
    inner = mf.lathe([(12.6, H), (11.8, -0.4)], 24, smooth=True)
    for m_, want in ((outer, 1.0), (inner, -1.0)):
        rad = m_.P * [1, 0, 1]
        if ((m_.N * rad).sum(1).mean() > 0) != (want > 0):
            m_.flip()
    rim = mf.lathe([(12.6, H), (12.9, H)], 24)
    if rim.N[:, 1].mean() < 0:
        rim.flip()
    wall = mf.concat([outer, inner, rim]); wall.box_uv(1.0)
    wall.C[:, :3] = np.float32((0.80, 0.72, 0.68))
    add(wall.move(cx, gy, cz), timber, collide="mesh")
    band = mf.lathe([(12.76, H - 3.6), (12.96, H - 0.5)], 24, smooth=False)
    rad = band.P * [1, 0, 1]
    if (band.N * rad).sum(1).mean() < 0:
        band.flip()
    band.flat()
    tri_colors(band, lambda c: np.where((np.floor((np.degrees(np.arctan2(c[:, 0:1], c[:, 2:3])) % 360) / 15.0) % 2) == 0,
                                        np.array(BONE)[None], np.array(INK)[None] * 1.5))
    add(band.move(cx, gy, cz), steel, collide=None)
    gal = mf.pipe(15.6, 12.9, 0.3, 24).move(cx, gy + H - 0.3, cz)
    gal.C[:, :3] = np.float32((0.86, 0.80, 0.76))
    add(gal, timber, collide="mesh")
    sticks = []
    for k in range(12):
        a_ = math.radians(k * 30.0 + 15.0)
        px, pz = cx + 15.2 * math.sin(a_), cz + 15.2 * math.cos(a_)
        sticks.append(mf.beam((px, ground_y(px, pz) - 0.4, pz), (px, gy + H - 0.3, pz), 0.34))
        sticks.append(mf.beam((px, gy + H, pz), (px, gy + H + 1.1, pz), 0.14))
        qx, qz = cx + 12.9 * math.sin(a_), cz + 12.9 * math.cos(a_)
        sticks.append(mf.beam((px, gy + H * 0.55, pz), (qx, gy + H - 0.5, qz), 0.2))
    sm = mf.concat(sticks); sm.C[:, :3] = np.float32((0.74, 0.68, 0.66))
    add(sm, timber, collide=None)
    add(mf.torus(15.2, 0.09, 24, 4).move(cx, gy + H + 1.1, cz), dark_m, collide=None)
    add(mf.torus(12.75, 0.2, 32, 4).move(cx, gy + H + 0.25, cz), pink, collide=None, shadows=False)
    # plank ramp up to the gallery from the north
    a0 = np.array([cx - 3.0, gy - 0.1, cz + 40.0]); a1 = np.array([cx - 3.0, gy + H - 0.02, cz + 15.2])
    add(mf.beam(tuple(a0), tuple(a1), 3.2, 0.3), timber, collide="box")
    props_ = []
    for f in (0.35, 0.68):
        q = a0 + (a1 - a0) * f
        for sg in (-1, 1):
            props_.append(mf.beam((q[0] + sg * 1.4, ground_y(q[0], q[2]) - 0.4, q[2]), (q[0] + sg * 1.4, q[1] - 0.2, q[2]), 0.3))
    add(mf.concat(props_), timber, collide="box")
    claim(cx, cz, 17.0); claim(cx - 3.0, cz + 28.0, 6.0); claim(cx - 3.0, cz + 38.0, 5.0)


def build_camp():
    r6 = np.random.default_rng(404)
    lattice_tower(CAMP_T[0], CAMP_T[1], CAMP_H, 4, seed=21, banners=(2, 3))
    boxes = []
    for (x, z, yaw, tint) in ((124.0, 127.0, 60.0, np.array(BONE) * 0.9), (151.0, 128.0, -25.0, np.array(SEAGREEN) * 0.9),
                              (153.0, 103.0, 85.0, np.array(MUSTARD) * 0.85)):
        gy = ground_y(x, z)
        boxes.append(scrap_box(2.4, 2.3, 6.4, x, gy + 0.45, z, yaw, tint))
        boxes.append(scrap_box(1.6, 0.5, 3.0, x, gy - 0.05, z, yaw, np.array(INK) * 1.6))
        side_tags(x, gy + 0.45, z, yaw, 1.2, 6.4, 2.3, r6, p=0.7, size=1.9)
        Mx = translate(x, gy + 0.45, z) @ rot_y(yaw)
        TW["dark"].append(mf.box(0.05, 0.7, 3.6).move(1.21, 1.2, 0.4).transform(Mx))
        for sg in (-1, 1):
            claim(x + sg * 2.0 * math.sin(math.radians(yaw)), z + sg * 2.0 * math.cos(math.radians(yaw)), 3.2)
    vx, vz = 127.0, 102.0
    gy = ground_y(vx, vz)
    boxes.append(scrap_box(2.2, 2.3, 5.4, vx, gy + 0.3, vz, 15.0, np.array(INK) * 2.0))
    side_tags(vx, gy + 0.3, vz, 15.0, 1.1, 5.4, 2.3, r6, p=1.0, size=2.0)
    claim(vx, vz, 4.0)
    add(mf.concat(boxes), scrap, collide="box")


def build_pennants():
    """Torn bunting between the boulevard lamps, along the stall rows (never across the runway)."""
    r6 = np.random.default_rng(505)
    xs = [float(x) for x in np.arange(-106, 196, 30.0) if abs(x - 106) >= 16]
    cols = [OXBLOOD, np.array(BONE) * 0.95, np.array(INK) * 1.7, MUSTARD, SEAGREEN, HOTPINK]
    Pv, Iv, Cv = [], [], []
    for sz in (-1, 1):
        z = MID_Z + sz * 15.5
        for xa, xb in zip(xs[:-1], xs[1:]):
            if xb - xa > 31:
                continue
            n = 24
            u = np.linspace(0, 1, n + 1)
            px = xa + (xb - xa) * u; py = 7.3 - 1.1 * np.sin(np.pi * u)
            for a in range(0, n, 4):
                TW["dark"].append(mf.beam((px[a], py[a], z), (px[a + 4], py[a + 4], z), 0.05))
            for k in range(n):
                if r6.random() < 0.3:
                    continue
                ln = float(r6.uniform(0.5, 1.15))
                base = len(Pv)
                Pv += [(px[k], py[k], z), (px[k + 1], py[k + 1], z), ((px[k] + px[k + 1]) / 2 + float(r6.normal(0, 0.1)), (py[k] + py[k + 1]) / 2 - ln, z + float(r6.normal(0, 0.12)))]
                Iv.append((base, base + 1, base + 2))
                Cv += [np.asarray(cols[int(r6.integers(0, len(cols)))]) * float(r6.uniform(0.8, 1.1))] * 3
    m = mf.Mesh(np.array(Pv), np.array(Iv), None, np.array(Pv)[:, :2])
    m.C[:, :3] = np.float32(np.array(Cv))
    add(m, canvas, collide=None, two_sided=True, shadows=False, hung=True)


def build_tags():
    """Spray paint on the big flat faces people look at: the gate piers, the stage towers, decks and tarmac."""
    Mg = translate(GATE_X, 0, MID_Z) @ rot_y(90)
    east = (Mg @ np.array([0, 0, 1.0, 0]))[:3]
    for (lx, g, face) in ((-17.5, 0, 1), (17.5, 2, 1), (-17.5, 4, -1), (17.5, 3, -1)):
        tag(P(Mg, (lx, 3.3, face * 2.5)), east * face, 5.2, g, off=0.06)
    sx_, sz_ = STAGE_C
    for sg in (-1, 1):
        for (y, g, sz2) in ((5.2, 1 if sg < 0 else 6, 4.2), (13.5, 10 if sg < 0 else 0, 4.4), (22.0, 9 if sg < 0 else 7, 3.8)):
            tag((sx_ + sg * 15.5, y, sz_ - 4.5), (0, 0, 1), sz2, g, off=0.06)
            tag((sx_ + sg * 15.5, y + 1.0, sz_ - 9.5), (0, 0, -1), sz2, (g + 5) % 16, off=0.06)
    up_w = (-1.0, 0.0, 0.0)
    flat = [((221.5, 0.0, 3.0), 4.6, 0, up_w), ((216.0, 0.0, 18.0), 3.2, 15, up_w), ((223.0, 0.0, -6.0), 3.0, 8, up_w),
            ((150.0, 0.0, 12.0), 5.0, 13, (0, 0, 1.0)), ((60.0, 0.0, 8.0), 5.0, 13, (0, 0, 1.0)), ((-60.0, 0.0, 11.0), 5.0, 13, (0, 0, -1.0)),
            ((-10.0, 0.0, 10.0), 6.5, 12, up_w), ((-128.0, 0.0, 10.0), 4.0, 5, (0, 0, -1.0)),
            ((2.0, 14.5, 184.0), 2.4, 1, up_w), ((-33.0, 14.5, 183.6), 2.4, 3, up_w),
            ((0.0, 8.0, -147.0), 3.6, 2, (0, 0, 1.0)), ((-12.0, 8.0, -152.0), 2.6, 8, (0, 0, 1.0)),
            ((-142.0, 1.2, 10.0), 4.2, 4, up_w), ((-136.0, 1.2, -18.0), 3.0, 15, up_w), ((-150.0, 1.2, 36.0), 3.0, 8, up_w),
            ((TENT_C[0] + 16.0, 0.0, TENT_C[1] - 6.0), 4.0, 6, (0, 0, 1.0)), ((TENT_C[0] - 18.0, 0.0, TENT_C[1] + 8.0), 3.6, 15, (0, 0, 1.0)),
            ((132.0 - 14.0, 0.0, -122.0 + 14.0), 4.0, 7, up_w), ((30.0, 0.0, 190.0), 3.4, 8, up_w), ((-90.0, 0.0, 190.0), 3.6, 1, up_w)]
    for (pos, size, g, up) in flat:
        y = pos[1] if pos[1] > 0.5 else ground_y(pos[0], pos[2])
        tag((pos[0], y, pos[2]), (0, 1, 0), size, g, up=up, off=0.07)
    for (x, z, base) in BARRELS:                                 # soot round every burn barrel
        y = base if base else ground_y(x, z)
        tag((x + 0.3, y, z - 0.2), (0, 1, 0), 3.4, 8 if int(x) % 2 else 15, up=up_w, off=0.045, spin=float(int(x * 7) % 360))


def flush_towers():
    if TW["posts"]:
        pm = colored(mf.concat(TW["posts"]), np.array(BONE) * 0.92)
        pm.gradient(bottom=(0.66, 0.60, 0.58), top=(1.0, 1.0, 1.0), y0=0, y1=40)
        add(pm, steel, collide="box")
    if TW["light"]:
        lm = colored(mf.concat(TW["light"]), np.array(RUST) * 1.35); lm.tags = None
        add(lm, steel, collide=None)
    if TW["decks"]:
        dm = mf.concat(TW["decks"]); dm.C[:, :3] = np.float32((0.86, 0.80, 0.76))
        add(dm, timber, collide="box", hung=True)
    if TW["clad"]:
        add(mf.concat(TW["clad"]), scrap, collide="box", hung=True)
    if TW["banner"]:
        add(mf.concat(TW["banner"]), stripes, collide=None, two_sided=True, hung=True)
    if TW["cloth"]:
        add(mf.concat(TW["cloth"]), canvas, collide=None, two_sided=True, shadows=False, hung=True)
    if TW["dark"]:
        km = mf.concat(TW["dark"]); km.tags = None
        add(km, dark_m, collide=None, shadows=False, hung=True)
    if TW["bulbs"]:
        add(mf.concat(TW["bulbs"]), amber, collide=None, shadows=False, hung=True)
    if DECALS:
        add(mf.concat(DECALS), spray, collide=None, shadows=False, hung=True)


# @@DEFS@@
# =============================================================================================== assemble
TERRAIN = build_terrain()
add_terrain(TERRAIN)
TR = build_track_path()
build_track(TR)
build_track_supports(TR)
build_hoops(TR)
build_climb(TR)
build_wheel()
build_tent()
build_needle()
build_maw()
build_gutter()
build_gate()
build_fence()
build_midway()
build_stage()
build_balloons()
build_scatter()
build_markings()
build_crossroads()
WHIP_PW, WHIP_PE = build_whip()
build_squat()
build_wall_of_death()
build_camp()
build_barrels()
build_pennants()
build_tags()
build_racks()
build_pier_dressing()
for _px, _pz in ((-46.0, 171.0), (24.0, 171.0), (-25.0, -128.0), (25.0, -128.0), (-104.0, -104.0), (NEEDLE[0] - 26.0, NEEDLE[1]),
                 (-38.0, -18.4), (XROADS[1][0] + 9.0, XROADS[1][1] + 9.0), (CAMP_T[0] - 10.0, CAMP_T[1]), (WOD_C[0], WOD_C[1])):
    claim(_px, _pz, 3.2)                       # ground pads are placed after the cover: keep loose props off them
build_cover()
build_gameplay()
flush_towers()
# @@SECTIONS@@

# =============================================================================================== build
def preview_shots():
    W, H = 1600, 900
    mx, mz = MAW_TOP
    cm = canyon_point(-14.0, y=15.0); cm2 = canyon_point(17.0, y=19.0)
    ci = canyon_point(27.0, y=13.5); ci2 = canyon_point(50.0, y=13.0)
    i0 = track_index(TR, (198, 94, 158)); i1 = track_index(TR, (198, 41, 114))
    eye = TR["P"][i0] + TR["n"][i0] * 5.0
    return [
        {"name": "01-overhead", "ortho": True, "position": [0, 300, 0], "yaw": 0, "pitch": 90, "orthoSize": 246,
         "width": 1400, "height": 1400, "fog": False},
        {"name": "02-iso-aerial", "position": [0, 262, -374], "lookAt": [0, 34, 0], "fov": 50, "width": W, "height": H, "fog": False},
        {"name": "03-low-angle-up", "position": [-118, 1.7, 36], "lookAt": [-158, 66, 6], "fov": 80, "width": W, "height": H},
        {"name": "04-flight-first-drop", "position": list(eye), "lookAt": list(TR["P"][i1] + TR["n"][i1] * 6.5), "fov": 90, "width": W, "height": H},
        {"name": "04b-flight-maw", "position": list(cm), "lookAt": list(cm2), "fov": 90, "width": W, "height": H},
        {"name": "04b2-flight-ribcage", "position": list(ci), "lookAt": list(ci2), "fov": 90, "width": W, "height": H},
        {"name": "04c-flight-midway", "position": [168, 13, MID_Z + 1], "yaw": 270, "pitch": 1, "fov": 90, "width": W, "height": H},
        {"name": "04d-flight-tent-run", "position": [-9, 15, -58], "lookAt": [-10, 9, 60], "fov": 90, "width": W, "height": H},
        {"name": "04e-flight-gutter", "position": [34, -1.6, -87.5], "lookAt": [82, -1.5, -58], "fov": 90, "width": W, "height": H},
        {"name": "05-warmup-eye", "position": [228, 1.66, MID_Z], "yaw": 270, "pitch": 3, "fov": 90, "width": W, "height": H},
        {"name": "06-team1-eye", "position": [-15, 16.16, 186], "yaw": 180, "pitch": 3, "fov": 90, "width": W, "height": H},
        {"name": "07-ffa04-eye", "position": [mx + 26.0 * math.sin(math.radians(50)), 58.26, mz + 26.0 * math.cos(math.radians(50))], "yaw": 50, "pitch": 3, "fov": 90, "width": W, "height": H},
        {"name": "08-loot-cluster-2", "position": [-128.0, 2.86, 9.6], "lookAt": [-133.5, 1.76, 10.0], "fov": 80, "width": W, "height": H},
        {"name": "09-team2-eye", "position": [-2.5, 9.66, -143.5], "yaw": 0, "pitch": 3, "fov": 90, "width": W, "height": H},
        {"name": "10-high-line", "position": [-128, 96, 26], "lookAt": [40, 70, -30], "fov": 90, "width": W, "height": H},
        {"name": "11-slalom", "position": [165, 9, -150], "lookAt": [165, 9, 0], "fov": 90, "width": W, "height": H},
        {"name": "13-crossroads", "position": [70, 9, MID_Z + 2], "lookAt": [-10, 20, MID_Z], "fov": 90, "width": W, "height": H},
        {"name": "14-whip", "position": [-112, 30, 118], "lookAt": [-80, 36, 40], "fov": 90, "width": W, "height": H},
        {"name": "15-squat", "position": [-66, 1.7, -40], "lookAt": [-100, 3, -84], "fov": 90, "width": W, "height": H},
        {"name": "16-wall-of-death", "position": [70, 22, -100], "lookAt": [92, 6, -152], "fov": 80, "width": W, "height": H},
        {"name": "17-camp", "position": [112, 1.7, 110], "lookAt": [140, 14, 116], "fov": 90, "width": W, "height": H},
        {"name": "18-centre-up", "position": [-10, 1.7, -30], "lookAt": [-10, 24, 20], "fov": 90, "width": W, "height": H},
        {"name": "12-island-east", "position": [-60, 150, 10], "lookAt": [300, 0, 10], "fov": 70, "width": W, "height": H},
    ]


if __name__ == "__main__":
    sys.path.insert(0, KIT)
    import forge_install
    if not FAST:
        s.bake_ao(rays=12, radius=4.0, strength=0.7)
    sky_cache = os.path.join(STAGE, SKY_FILE)
    sky_key = os.path.join(STAGE, "sky.key")
    import inspect
    key = hashlib.sha1((inspect.getsource(paint_sky) + repr((SUN_AZ, SUN_EL, MOON_AZ, MOON_EL, FOG))).encode()).hexdigest()
    os.makedirs(STAGE, exist_ok=True)
    if not (os.path.exists(sky_cache) and os.path.exists(sky_key) and open(sky_key).read() == key):
        paint_sky(sky_cache)
        open(sky_key, "w").write(key)
    real_validate = s.validate
    s.validate = lambda: ([], [])                        # the sky file is added after build(); validated just below
    out = s.build(OUT, cell=-1)
    s.validate = real_validate
    shutil.copyfile(sky_cache, os.path.join(out, SKY_FILE))
    errors, warnings_ = forge_install.validate(out)
    for w in warnings_:
        if "exceeds boundsMin/boundsMax" not in w:      # the sea and the far plain are outside the reachable box on purpose
            print("  validate warning:", w)
    for e in errors:
        print("  VALIDATE ERROR:", e)
    st = {k: v for k, v in s.stats.items() if k != "perMaterial"}
    print(json.dumps(st))
    print("per material:", json.dumps(s.stats.get("perMaterial", {})))
    os.makedirs(PREVIEWS, exist_ok=True)
    report = simulate_pads(out)
    with open(os.path.join(EVIDENCE, "pad-trajectories.txt"), "w") as f:
        f.write("SCREAMLINE jump pads, simulated with SPEED gravity 9.8 m/s^2 + descent drag (feet +1 m start)\n")
        f.write("\n".join(report) + "\n")
    print("\n".join(report))

    if "--no-preview" not in sys.argv:
        from mapforge.mapdata import MapData
        from mapforge import preview as pv
        from PIL import Image
        pano = np.asarray(Image.open(sky_cache).convert("RGB"), np.float32) / 255.0

        def sky_color(self, d):
            az = np.arctan2(d[:, 0], d[:, 2]) % (2 * np.pi)
            el = np.arcsin(np.clip(d[:, 1], -1, 1))
            u = (az / (2 * np.pi) * pano.shape[1]).astype(int) % pano.shape[1]
            v = np.clip(((0.5 - el / np.pi) * pano.shape[0]).astype(int), 0, pano.shape[0] - 1)
            return pano[v, u].astype(np.float64)

        pv.Shader.sky_color = sky_color
        shots = preview_shots()
        only = [a.split("=", 1)[1].split(",") for a in sys.argv if a.startswith("--shots=")]
        if only:
            shots = [q for q in shots if any(q["name"].startswith(o) for o in only[0])]
        sh = pv.Shader(MapData(out), ao_rays=0 if FAST else 6)
        sc = 0.5 if FAST else 1.0
        for shot in shots:
            keep = sh.fog
            if shot.get("fog") is False:
                sh.fog = None
            img, _, _, _ = sh.render(shot, int(shot["width"] * sc), int(shot["height"] * sc))
            sh.fog = keep
            im = Image.fromarray((img * 255 + 0.5).astype(np.uint8))
            im.save(os.path.join(PREVIEWS, shot["name"] + ".png"))
            if shot["name"] == "02-iso-aerial":
                im.convert("RGB").resize((512, 288), Image.LANCZOS).save(os.path.join(out, "preview.jpg"), quality=86)
            print("preview", shot["name"])
    if "--check" in sys.argv:
        from mapforge.check import check_folder
        check_folder(out, os.path.join(STAGE, "check"))

    # ------------------------------------------------------------------ install into SPEED (sealed, indexed, .meta)
    if "--no-install" not in sys.argv:
        if errors:
            raise SystemExit("validate errors:\n  " + "\n  ".join(errors))
        dest = os.path.join(MAPS, "forge-" + SLUG)
        old_meta = {}
        if os.path.isdir(dest):
            for f in os.listdir(dest):
                if f.endswith(".meta"):
                    old_meta[f] = open(os.path.join(dest, f)).read()
            shutil.rmtree(dest)
        shutil.copytree(out, dest)
        digest = forge_install.seal(dest)

        def guid(rel):
            return hashlib.md5(("speed-forge-screamline/" + rel).encode()).hexdigest()

        FILE_META = "fileFormatVersion: 2\nguid: %s\nDefaultImporter:\n  externalObjects: {}\n  userData: \n  assetBundleName: \n  assetBundleVariant: \n"
        DIR_META = "fileFormatVersion: 2\nguid: %s\nfolderAsset: yes\nDefaultImporter:\n  externalObjects: {}\n  userData: \n  assetBundleName: \n  assetBundleVariant: \n"
        for f in sorted(os.listdir(dest)):
            m = f + ".meta"
            with open(os.path.join(dest, m), "w") as h:
                h.write(old_meta.get(m) or FILE_META % guid(f))
        if not os.path.exists(dest + ".meta"):
            with open(dest + ".meta", "w") as h:
                h.write(DIR_META % guid(""))
        index_path = os.path.join(MAPS, "forge-index.json")
        index = json.load(open(index_path))
        sealed = json.load(open(os.path.join(dest, "map.json")))
        row = {"id": MAP_ID, "title": TITLE, "creator": sealed["forge"]["creator"], "folder": "Maps/forge-" + SLUG,
               "manifestSha256": digest}
        rows = [r for r in index["maps"] if r.get("id") != MAP_ID]
        if len(rows) == len(index["maps"]):                    # first install only: keep the index as it was before this map
            import time as _t
            bdir = os.path.join(os.path.dirname(EVIDENCE), "backup")           # never next to the index: StreamingAssets ships in the APK
            os.makedirs(bdir, exist_ok=True)
            bak = os.path.join(bdir, "forge-index.json." + _t.strftime("%Y%m%d_%H%M") + ".bak")
            if not os.path.exists(bak):
                shutil.copyfile(index_path, bak)
        index["maps"] = rows[:1] + [row] + rows[1:]            # second in the list: the default map (row 0) is untouched
        with open(index_path + ".tmp", "w") as h:
            json.dump(index, h, indent=1)
            h.write("\n")
        os.replace(index_path + ".tmp", index_path)
        print("[screamline] installed %s  manifestSha256=%s  (%d files)" % (dest, digest, len([f for f in os.listdir(dest) if not f.endswith(".meta")])))
