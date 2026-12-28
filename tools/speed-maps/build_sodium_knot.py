#!/usr/bin/env python3
"""SODIUM KNOT (forge:sodium-knot) - Warp Speed flight map: a four-level freeway interchange at 3 a.m.

Two mainlines cross at the centre (east-west at 18 m, north-south at 36 m). Four left-turn flyovers wind round the
centre like a pinwheel (two at 56 m, two at 78 m, radius 160 m, the 72 m/s turn radius), four tight connectors join
the mainlines (18-36 m), and a concrete flood canal cuts under everything on a diagonal. Six spans have snapped:

  G1  east-west mainline, west arm   60 m   the fallen span is a ramp from the ground to the deck
  G2  north-south mainline, north    70 m   the fallen span is a ramp from the ground to 36 m
  G3  flyover south->west (56 m)     90 m   over the camp, lips on both ends
  G4  flyover north->east (56 m)     50 m   the span lies broken in the canal
  G5  flyover west->north (78 m)     72 m   the top-level gap
  G6  connector north-east           40 m   the fallen span is a ramp from the ground

A gap is crossed by gliding off the tipped-up lip, by an authored pad (G1, G3, G5), or by laying your own sky road on
one pass and riding it on the next (roads last 28 s). Under the decks the column rows are a slalom with a roof.

    python3 tools/speed-maps/build_sodium_knot.py --install       # build + previews + install into SPEED (index row added as text)
    python3 tools/speed-maps/build_sodium_knot.py                 # build + previews only (nothing installed)
    python3 tools/speed-maps/build_sodium_knot.py --fast          # no AO bake, half-size previews (iteration)
    python3 tools/speed-maps/build_sodium_knot.py --check         # also run mapforge.check

Uses the mapforge toolkit (~/ashfall/tools/mapforge) read-only and never calls its install() (that targets the old
unity checkout). Gravity in Warp Speed is 9.8 m/s^2, so every pad arc is solved and flown with g = 9.8.
Run under: systemd-run --user --scope -p MemoryMax=6G -p MemorySwapMax=0 python3 build_sodium_knot.py ...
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
SLUG, MAP_ID, TITLE, CREATOR = "sodium-knot", "forge:sodium-knot", "SODIUM KNOT", "SPEED"
STAGE = os.path.join(HERE, "build", SLUG)                # gitignored staging (build/ is ignored repo-wide)
OUT = os.path.join(STAGE, "forge-" + SLUG)
EVIDENCE = os.path.expanduser("~/ashfall/campaign/speed/maps/" + SLUG)
PREVIEWS = os.path.join(EVIDENCE, "previews")
G = 9.8
TEXREV = 2
FAST = "--fast" in sys.argv
HALF = 380.0                                             # play square is -HALF..HALF
BOOST_DENSITY = 2.7                                      # map area / SCREAMLINE's (gameplay.json "boostDensity")
MOON_AZ, MOON_EL = 80.0, 21.0                            # the key light is the moon: low in the east, behind the stack from the warm-up
HORIZON = (0.62, 0.33, 0.15)                             # sodium glow on the horizon

rng = np.random.default_rng(20261209)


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


def obox(w, h, d, x, y, z, yaw=0.0, pitch=0.0, roll=0.0, bevel=0.0):
    """Box standing on y (its base centre at x, y, z), turned by yaw (deg, clockwise from +z), pitch about x, roll about z."""
    m = mf.box(w, h, d, bevel=bevel)
    if pitch or roll:
        m.rotate(x=pitch, z=roll)
    if yaw:
        m.rotate(y=yaw)
    return m.move(x, y, z)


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


def fan(points, normal_up=True, uv_scale=1.0):
    """Flat convex polygon (list of 3D points, in order) as a triangle fan with planar x/z UVs."""
    Pv = np.asarray(points, float)
    I = np.array([[0, i, i + 1] for i in range(1, len(Pv) - 1)], np.int32)
    m = mf.Mesh(Pv, I, None, Pv[:, [0, 2]] * uv_scale)
    tri = m.P[m.I]
    fl = (np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])[:, 1] < 0) == normal_up
    m.I[fl] = m.I[fl][:, ::-1]
    m.recompute_normals(False)
    return m


# =============================================================================================== custom textures
def _road(size=512, seed=0, color="#77737a", line="#cfc8b4", edge="#c9a23e", rev=TEXREV, **_):
    """Worn freeway asphalt, 13 m square: V runs across one carriageway (edge line, two lane lines, edge line), U runs
    along it (one 4 m dash per tile). Tar seams, oil down the wheel tracks, lines chipped half away."""
    X, Y = nz.grid(size)
    m = tg.n01(size, 4, 5, seed, warp=0.6)
    fine = tg.n01(size, 30, 3, seed + 1)
    grit = tg.smooth(0.60, 0.82, tg.n01(size, 44, 2, seed + 5))
    cr = tg._cracks(size, seed + 7, density=6, width=0.006)
    a = tg.rgb(color) * (0.86 + 0.20 * m[..., None]) * (0.92 + 0.12 * fine[..., None])
    a = tg.mix(a, tg.rgb("#77736e") * np.ones_like(a), grit * 0.30)
    v = Y * 13.0
    # oil and rubber along the wheel tracks of each lane (centres at 2.6, 6.6, 10.6 m)
    track = np.zeros_like(v)
    for c_ in (2.6, 6.6, 10.6):
        track = np.maximum(track, np.exp(-((v - c_ - 0.85) / 0.42) ** 2) + np.exp(-((v - c_ + 0.85) / 0.42) ** 2))
    oil = track * (0.45 + 0.55 * tg.n01(size, 3, 3, seed + 9))
    a = a * (1 - 0.26 * oil[..., None])
    patch = tg.smooth(0.60, 0.66, tg.n01(size, 2, 2, seed + 12, warp=0.3))                 # tar repair patches
    a = a * (1 - 0.22 * patch[..., None])
    wear = tg.smooth(0.30, 0.62, tg.n01(size, 7, 4, seed + 15, warp=0.8))
    w_ = 0.085
    dash = ((X * 13.0) % 13.0 < 4.0).astype(float)
    lane = np.maximum(np.exp(-((v - 4.6) / w_) ** 4), np.exp(-((v - 8.6) / w_) ** 4)) * dash
    edg = np.maximum(np.exp(-((v - 0.7) / (w_ * 1.2)) ** 4), np.exp(-((v - 12.3) / (w_ * 1.2)) ** 4))
    a = tg.mix(a, tg.rgb(line) * np.ones_like(a), np.clip(lane * (0.25 + 0.75 * wear), 0, 1) * 0.85)
    a = tg.mix(a, tg.rgb(edge) * np.ones_like(a), np.clip(edg * (0.2 + 0.8 * wear), 0, 1) * 0.8)
    a = a * (1 - 0.5 * cr[..., None])
    return tg.out(a, m * 0.2 + fine * 0.2 - cr * 0.6, 0.82 - 0.2 * oil, 0.0, 1 - 0.25 * cr)


def _lot(size=512, seed=0, color="#807a77", light="#a09890", rev=TEXREV, **_):
    """Ground under a freeway: old concrete and packed dirt, even at the tile scale (the big shapes are geometry)."""
    m = tg.n01(size, 5, 5, seed, warp=0.7)
    fine = tg.n01(size, 28, 3, seed + 1)
    grit = tg.smooth(0.62, 0.8, tg.n01(size, 40, 2, seed + 5))
    cr = tg._cracks(size, seed + 7, density=8, width=0.005)
    a = tg.rgb(color) * (0.90 + 0.16 * m[..., None]) * (0.94 + 0.10 * fine[..., None])
    a = tg.mix(a, tg.rgb(light) * np.ones_like(a), grit * 0.35)
    a = a * (1 - 0.45 * cr[..., None])
    return tg.out(a, m * 0.2 + fine * 0.25 - cr * 0.6, 0.88, 0.0, 1 - 0.25 * cr)


def _slab(size=512, seed=0, color="#b9b3a7", stain="#6b5f52", rev=TEXREV, **_):
    """Board-marked structural concrete: form-board bands, tie holes, black seep runs from the joints, rust tears."""
    X, Y = nz.grid(size)
    m = tg.n01(size, 3, 5, seed, warp=0.5)
    fine = tg.n01(size, 26, 3, seed + 1)
    boards = 0.5 + 0.5 * np.sign(np.sin(Y * 8 * 2 * np.pi)) * 0.06                           # 8 form boards per tile
    joint = np.exp(-(((Y * 8) % 1.0 - 0.5) / 0.035) ** 2) * 0.0 + (1 - tg.smooth(0.0, 0.025, np.abs((Y * 8) % 1.0 - 0.0)))
    seam = 1 - tg.smooth(0.0, 0.012, np.abs((X * 2) % 1.0))                                  # pour joints every half tile
    run = tg.norm(nz.fbm2(X * 12, Y * 1.1, 4, seed=seed + 2, period=12))
    runs = tg.smooth(0.42, 0.80, tg.n01(size, 3, 4, seed + 3)) * tg.smooth(0.40, 0.92, run)
    rust = tg.smooth(0.55, 0.86, tg.n01(size, 4, 4, seed + 8)) * tg.smooth(0.55, 0.95, tg.norm(nz.fbm2(X * 16, Y * 1.0, 3, seed=seed + 4, period=16)))
    a = tg.rgb(color) * (0.84 + 0.20 * m[..., None]) * (0.95 + 0.08 * fine[..., None]) * (0.97 + boards[..., None] - 0.5)
    a = a * (1 - 0.30 * np.clip(joint + seam, 0, 1)[..., None])
    a = tg.mix(a, tg.rgb("#2c2a2c") * np.ones_like(a), runs * 0.62)
    a = tg.mix(a, tg.rgb(stain) * np.ones_like(a), rust * 0.55)
    ys, xs = np.mgrid[0:size, 0:size] / float(size)
    holes = np.zeros((size, size))
    for hx in (0.125, 0.375, 0.625, 0.875):
        for hy in (0.25, 0.75):
            holes = np.maximum(holes, np.exp(-(((xs - hx) ** 2 + (ys - hy) ** 2) / 0.00009)))
    a = a * (1 - 0.5 * holes[..., None])
    return tg.out(a, m * 0.2 - joint * 0.5 - seam * 0.5 - holes * 0.6, 0.84, 0.0, 1 - 0.3 * np.clip(joint + seam, 0, 1))


def _paint_steel(size=512, seed=0, color="#d9d2c6", chip="#5a3a2c", rev=TEXREV, **_):
    """Pale paint over steel: rust runs from chipped spots, soot film. Vertex colour paints it (cars, sheds, signs)."""
    X, Y = nz.grid(size)
    m = tg.n01(size, 3, 5, seed, warp=0.5)
    chips = tg.smooth(0.66, 0.80, tg.n01(size, 17, 4, seed + 1, warp=0.5))
    run = tg.norm(nz.fbm2(X * 10, Y * 1.0, 4, seed=seed + 2, period=10))
    runs = tg.smooth(0.34, 0.74, tg.n01(size, 3, 4, seed + 3)) * tg.smooth(0.35, 0.9, run)
    grime_ = tg.smooth(0.45, 0.85, tg.n01(size, 2, 4, seed + 6, warp=1.1))
    a = tg.rgb(color) * (0.80 + 0.22 * m[..., None]) * (1 - 0.13 * grime_[..., None])
    a = tg.mix(a, tg.rgb(chip) * np.ones_like(a), np.clip(chips * (0.35 + 0.9 * runs) + runs * 0.80, 0, 1))
    return tg.out(a, m * 0.15 - chips * 0.5, 0.46 + 0.4 * chips + 0.1 * runs, chips * 0.4, 1 - 0.15 * chips)


def _canvas(size=512, seed=0, color="#d6cab2", stain="#8d7a62", rev=TEXREV, **_):
    """Weathered tarp: soft mottling, water stains, sewn patches. Vertex colour paints it."""
    X, Y = nz.grid(size)
    m = tg.n01(size, 3, 5, seed, warp=0.6)
    streak = tg.norm(nz.fbm2(X * 9, Y * 1.2, 4, seed=seed + 3, period=9))
    stain_m = tg.smooth(0.55, 0.85, tg.n01(size, 2, 4, seed + 5, warp=1.0)) * (0.55 + 0.45 * streak)
    a = tg.rgb(color) * (0.86 + 0.16 * m[..., None]) * (0.95 + 0.07 * streak[..., None])
    a = tg.mix(a, tg.rgb(stain) * np.ones_like(a), stain_m * 0.6)
    soot = tg.smooth(0.55, 0.90, tg.n01(size, 3, 4, seed + 9, warp=1.2)) * (0.15 + 0.85 * streak)
    a = a * (1 - 0.30 * soot[..., None])
    h = m * 0.25
    r2 = np.random.default_rng(seed + 11)
    for _i in range(5):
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


SPRAY_COLS = ["#ff2e88", "#c8ff2e", "#efe6d2", "#151217", "#39e6ff"]          # pink, volt, bone, soot, cyan
SPRAY_CELLS = [(0, "skull"), (1, "cross"), (2, "crown"), (0, "bolt"), (4, "eye"), (1, "arrow"), (0, "spiral"), (2, "star"),
               (3, "scorch"), (0, "heart"), (2, "grin"), (1, "chevrons"), (4, "target"), (3, "skid"), (0, "bomb"), (3, "scorch2")]


def _spray(size=1024, seed=0, rev=TEXREV, **_):
    """Atlas of 16 sprayed glyphs (4 x 4): abstract punk marks, no letters or numbers. Alpha is the stencil; overspray
    speckle and drips come from noise. Each cell is filled with one flat colour so mips do not bleed."""
    from PIL import Image, ImageDraw, ImageFilter
    cell = size // 4
    S = cell * 3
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
            d.line(pts([(0.5, 0.26), (0.44, 0.44), (0.56, 0.52), (0.48, 0.72)]), fill=0, width=int(S * 0.022))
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
        nse = tg.n01(cell, 48, 2, seed + 17 * k)
        blot = tg.n01(cell, 6, 3, seed + 31 * k)
        soft = np.asarray(Image.fromarray((a * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(cell * 0.03)), np.float64) / 255.0
        a = np.clip(a * (0.78 + 0.5 * blot) + soft * (nse - 0.42) * 1.4, 0, 1)
        if name.startswith("scorch") or name == "skid":
            a = np.clip(soft * 1.5 * (0.35 + 0.9 * blot) + soft * (nse - 0.5), 0, 1)
        yy, xx = np.mgrid[0:cell, 0:cell] / float(cell)
        a = a * np.clip(np.minimum(np.minimum(xx, 1 - xx), np.minimum(yy, 1 - yy)) / 0.05, 0, 1)
        r, c = divmod(k, 4)
        sl = (slice(r * cell, (r + 1) * cell), slice(c * cell, (c + 1) * cell))
        col = tg.rgb(SPRAY_COLS[ci])
        alb[sl] = col * (0.86 + 0.2 * blot[..., None]); alpha[sl] = a
        if ci in (0, 1, 4):
            emi[sl] = col * 0.34
    return tg.out(alb, alpha * 0.2, 0.7, 0.0, 1.0, emission=emi, alpha=alpha)


CUSTOM = {"sk_spray": _spray, "sk_canvas": _canvas, "sk_road": _road, "sk_lot": _lot, "sk_slab": _slab, "sk_paint_steel": _paint_steel}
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
    """Original equirectangular night sky: a hard pale moon in the east-north-east, a sodium-orange glow lying along
    the whole horizon (brighter in three places, like the lights of other districts), torn cloud bands lit amber from
    below and silver near the moon, a far skyline of dead blocks with a few lit windows. Left edge = north."""
    from PIL import Image
    u = (np.arange(W) + 0.5) / W
    v = (np.arange(H) + 0.5) / H
    az = u[None, :] * 2 * np.pi
    el = (0.5 - v[:, None]) * np.pi
    ce = np.cos(el)
    dx = np.sin(az) * ce; dy = np.sin(el) * np.ones_like(az); dz = np.cos(az) * ce
    a = math.radians(MOON_AZ); e_ = math.radians(MOON_EL)
    mv = np.array([math.sin(a) * math.cos(e_), math.sin(e_), math.cos(a) * math.cos(e_)])
    ang_m = np.arccos(np.clip(dx * mv[0] + dy * mv[1] + dz * mv[2], -1, 1))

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

    c = lambda *q: np.array(q, float)  # noqa: E731
    e = np.degrees(el)[..., None] * np.ones((1, W, 1))
    a_deg = np.degrees(az)[0]
    # how strongly the city glows in each direction (three lobes)
    lobe = (0.62 + 0.38 * np.cos(np.radians(a_deg - 205.0)) ** 2 + 0.30 * np.exp(-((((a_deg - 320.0) + 180) % 360 - 180) / 28.0) ** 2)
            + 0.22 * np.exp(-((((a_deg - 110.0) + 180) % 360 - 180) / 22.0) ** 2))[None, :, None]
    zen = c(0.030, 0.045, 0.115)
    hi = c(0.060, 0.085, 0.200)
    mid = c(0.150, 0.130, 0.260)
    low = c(0.420, 0.230, 0.200)
    glow = c(*HORIZON) * 1.25
    sky = glow * np.clip(lobe, 0, 1.3) * np.ones((H, W, 1))
    sky = sky * (1 - smoothstep(0.0, 7.0, e)) + low * (0.75 + 0.25 * lobe) * smoothstep(0.0, 7.0, e)
    sky = sky * (1 - smoothstep(4.0, 20.0, e)) + mid * smoothstep(4.0, 20.0, e)
    sky = sky * (1 - smoothstep(14.0, 44.0, e)) + hi * smoothstep(14.0, 44.0, e)
    sky = sky * (1 - smoothstep(36.0, 80.0, e)) + zen * smoothstep(36.0, 80.0, e)
    # moonlight in the air round the moon
    sky = sky + (0.16 * np.exp(-(ang_m / 0.42) ** 2) + 0.10 * np.exp(-(ang_m / 0.16) ** 2))[..., None] * c(0.55, 0.70, 0.86)

    # clouds: long torn bands, amber underneath where the city lights them, silver near the moon
    n1 = sphere_fbm(dx, dy * 5.5, dz, 31)
    n2 = sphere_fbm(dx * 2.3, dy * 9.0, dz * 2.3, 37)
    zone = smoothstep(3.0, 10.0, e[..., 0]) * (1 - smoothstep(38.0, 70.0, e[..., 0]))
    cm = smoothstep(0.02, 0.30, n1 + 0.45 * n2) * zone
    under = np.clip(0.5 - 0.5 * np.gradient(n1 + 0.45 * n2, axis=0) * 60, 0, 1)
    lowness = (1 - smoothstep(6.0, 34.0, e[..., 0]))
    near_moon = np.exp(-(ang_m / 0.75) ** 2)
    ccol = c(0.050, 0.050, 0.095) * np.ones((H, W, 1))
    ccol = ccol + (under * lowness)[..., None] * c(0.55, 0.27, 0.10) * lobe
    ccol = ccol + (near_moon * (0.35 + 0.65 * under))[..., None] * c(0.42, 0.50, 0.58)
    sky = sky * (1 - 0.88 * cm[..., None]) + ccol * (0.88 * cm[..., None])

    # stars: sparse and high
    r = np.random.default_rng(7)
    stars = (r.random((H, W)) > 0.9990).astype(float) * smoothstep(16.0, 50.0, e[..., 0]) * (1 - cm) * (1 - np.exp(-(ang_m / 0.5) ** 2))
    sky = sky + stars[..., None] * r.uniform(0.35, 0.8, (H, W, 1))

    # the moon: a hard pale disc, ragged seas of unequal size, three ray craters. Nothing passes in front of it.
    mr = math.radians(5.4)
    px_ = math.radians(360.0 / W)
    disc = smoothstep(mr + 0.6 * px_, mr - 0.6 * px_, ang_m)
    ea = np.array([math.cos(math.radians(MOON_AZ)), 0.0, -math.sin(math.radians(MOON_AZ))])
    upv = np.cross(mv, ea); upv /= np.linalg.norm(upv)
    mx_ = (dx * ea[0] + dy * ea[1] + dz * ea[2]) / math.sin(mr)
    my_ = (dx * upv[0] + dy * upv[1] + dz * upv[2]) / math.sin(mr)
    seas = np.zeros_like(mx_)
    warp = 0.10 * nz.fbm2(mx_ * 3.1 + 7.0, my_ * 3.1 - 2.0, 3, seed=43)
    cut = nz.fbm2(mx_ * 5.3 - 1.0, my_ * 5.3 + 4.0, 3, seed=47)
    for (sx_, sy_, ax_, ay_, rot_) in ((-0.30, 0.22, 0.44, 0.28, 28.0), (0.34, -0.30, 0.25, 0.16, -38.0), (0.44, 0.42, 0.14, 0.10, 14.0), (-0.30, -0.52, 0.11, 0.08, 55.0)):
        cr_, sr_ = math.cos(math.radians(rot_)), math.sin(math.radians(rot_))
        u_ = ((mx_ - sx_) * cr_ + (my_ - sy_) * sr_) / ax_
        v_ = (-(mx_ - sx_) * sr_ + (my_ - sy_) * cr_) / ay_
        dd = np.hypot(u_, v_) + warp / min(ax_, ay_) + 0.22 * cut
        seas = np.maximum(seas, smoothstep(1.0, 0.86, dd))
    rays = np.zeros_like(mx_)
    for (cx_, cy_, cr_) in ((0.52, -0.58, 0.07), (-0.64, 0.08, 0.05), (0.04, 0.76, 0.045)):
        dd = np.hypot(mx_ - cx_, my_ - cy_)
        rays = np.maximum(rays, smoothstep(cr_ * 1.25, cr_ * 0.9, dd) * (1 - 0.6 * smoothstep(cr_ * 0.7, cr_ * 0.45, dd)))
    limb = np.clip(1 - (ang_m / mr) ** 2, 0, 1) ** 0.5
    mcol = c(0.93, 0.95, 0.86) * (1 - 0.24 * seas[..., None]) * (0.78 + 0.22 * limb[..., None])
    mcol = mcol * (1 - rays[..., None]) + c(1.0, 1.0, 0.94) * rays[..., None]
    sky = sky * (1 - disc[..., None]) + mcol * disc[..., None]

    # far skyline: dead blocks against the glow, one window in a thousand lit
    r3 = np.random.default_rng(19)
    hgt = np.zeros(W)
    x = 0
    while x < W:
        wpx = int(r3.integers(5, 16)); h_ = float(r3.uniform(0.8, 3.4)) * (1.0 + 0.5 * (r3.random() < 0.12))
        hgt[x:x + wpx] = h_ if r3.random() > 0.18 else 0.35
        x += wpx
    sil = smoothstep(hgt[None, :] + 0.10, hgt[None, :] - 0.06, e[..., 0]) * (e[..., 0] > -0.2)
    sky = sky * (1 - sil[..., None]) + c(0.045, 0.040, 0.070) * sil[..., None]
    win = (r3.random((H, W)) > 0.965) * sil * (e[..., 0] > 0.25)
    wc = np.where(r3.random((H, W, 1)) > 0.3, c(1.0, 0.72, 0.36), c(0.78, 0.90, 1.0))
    sky = sky * (1 - win[..., None]) + wc * win[..., None] * 0.9
    # below the horizon: the dark plain of the city
    below = smoothstep(0.0, -18.0, e)
    gcol = c(0.105, 0.100, 0.118) * (1 - below) + c(0.085, 0.090, 0.110) * below
    sky = np.where(e >= -0.2, sky, gcol)
    sky = np.clip(sky + r.uniform(-0.004, 0.004, sky.shape), 0, 1)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    Image.fromarray((sky * 255 + 0.5).astype(np.uint8), "RGB").save(path, quality=92)
    return sky


# =============================================================================================== scene + materials
s = mf.Scene(SLUG, title=TITLE, creator=CREATOR, env="moonlit")
s.bounds(-HALF, -HALF, HALF, HALF)

road_m = custom_mat("freeway_asphalt_concrete", "sk_road", 13.0, bump=0.4, normal=0.45)
conc = custom_mat("deck_slab_concrete", "sk_slab", 6.0, bump=0.4, normal=0.5)
lot_m = custom_mat("under_lot_concrete", "sk_lot", 7.0, bump=0.45, normal=0.5)
dirt_m = mf.mat.dirt(tile=6, normal=0.4, name="spoil_dirt_soil", color="#a48d70", dark="#7b6950")
steel = custom_mat("wreck_paint_metal", "sk_paint_steel", 4.0, bump=0.4, normal=0.5, metallic=0.2)
scrap = mf.mat.corrugated(color="#c9c2b8", rust=0.6, tile=2.6, normal=0.6, name="scrap_sheet_metal")
canvas = custom_mat("tarp_canvas_fabric", "sk_canvas", 6.0, bump=0.3, normal=0.4, cull="off")
spray = custom_mat("spray_paint_decal", "sk_spray", 1.0, size=1024, normal=0.0, transparency="cutout", alpha_cutoff=0.42,
                   roughness=0.7, emission_map=False, jpg=False)
dark_m = mf.mat.flat("#1d1b21", roughness=0.5, metallic=0.2, name="black_iron_metal")
water_m = mf.mat.water(color="#0b1418", deep="#05090c", roughness=0.07, tile=40, normal=0.25, name="canal_water")
amber = mf.mat.neon("#ffb238", 1.5, name="sodium_amber")           # lamp heads, the two top tiers
sodium = mf.mat.neon("#ff6a1c", 1.4, name="sodium_low")            # the two mainlines
cyan = mf.mat.neon("#39e6ff", 1.3, name="canal_cyan")              # the canal
pink = mf.mat.neon("#ff2e88", 1.5, name="neon_hot_pink")           # the camp and every snapped lip
volt = mf.mat.neon("#c8ff2e", 1.5, name="pad_jump_glow")           # pads (the kit's jump-pad glow takes this name)
s.material(volt)                                                    # registered now, so the kit's pad model finds it
tail_m = mf.mat.neon("#ff1206", 1.25, name="tail_light_red")        # the frozen traffic: tail lights still on
head_m = mf.mat.neon("#fff0c8", 1.4, name="head_light_pale")       # and headlights

BONE = (0.80, 0.76, 0.66)
OXBLOOD = (0.50, 0.11, 0.14)
TEAL = (0.17, 0.36, 0.43)
MUSTARD = (0.70, 0.52, 0.17)
INK = (0.16, 0.14, 0.18)
RUST = (0.46, 0.27, 0.18)
SOOT = (0.24, 0.21, 0.23)
SIGN_GREEN = (0.18, 0.40, 0.30)
SIGN_BLUE = (0.16, 0.28, 0.50)
CAR_COLS = [BONE, OXBLOOD, TEAL, MUSTARD, (0.30, 0.31, 0.34), (0.62, 0.62, 0.60), RUST, (0.20, 0.26, 0.42), (0.74, 0.70, 0.62)]

# paint (vertex colours before light); relight() multiplies the moon base or a lamp pool in
ROAD_BASE = np.array([1.00, 1.00, 1.00])
CONC_BASE = np.array([0.96, 0.95, 0.93])
GROUND_TINT = np.array([1.36, 1.36, 1.36])           # the ground sits a step under the lamp-lit decks

# =============================================================================================== environment
# Vertex colours are stored 0..1 and multiply the engine's light (moon + ambient, about 1.25 on open ground and 1.7
# on a face turned to the moon: SCREAMLINE's range, so avatars and guns are lit as they are there). A surface in
# moonlight alone carries LIGHT0 x a cool tint; where a lamp pool dominates, the vertex colour blends to the lamp's
# colour at full value (a blend, not a sum: under sodium light a road is orange, not white).
LIGHT0 = 0.54
MOON_TINT = np.array([0.78, 0.88, 1.0])
s.openness = False                 # Warp Speed's world shader does not read the baked openness; alpha stays 1
SKY_FILE = "sky_sodium_knot.jpg"
s.env.sky(mode="panorama", panorama=SKY_FILE, sunGlow=0.0, energy=1.0, yaw=0.0,
          zenith=(0.03, 0.045, 0.115), horizon=HORIZON, nadir=(0.04, 0.035, 0.05))
s.env.sun(azimuth=MOON_AZ, elevation=MOON_EL, color="#dbe6ff", intensity=1.10, shadows=True, shadowStrength=0.42)
# the ground term is warm on purpose: the underside of every deck is lit sodium-orange from below, never black
s.env.ambient(sky="#9ea3c7", equator="#8c8799", ground="#d08a52", intensity=1.45)
s.env.fog(density=0.0012, color=HORIZON)
s.env.reflections(1.0)
s.env.data["reflections"]["probe"] = [0.0, 190.0, 0.0]        # above everything: glossy things mirror the sky
s.env.light_pool(max=8, distance=70)
SUN_DIR = np.array(s.env.sun_dir())


# =============================================================================================== the knot: paths
def rot_cw(p, k):
    """Turn a plan point (x, z) by k quarter turns clockwise seen from above (north -> east)."""
    x, z = p
    for _ in range(k % 4):
        x, z = z, -x
    return (x, z)


class Deck(object):
    """A swept roadway. The plan is a chain of lines and arcs; height, kickers and bank are functions of arc length."""
    def __init__(self, name, parts, hw, tier, yfun, bank_deg=0.0, lanes="ramp"):
        self.name, self.hw, self.tier, self.yfun, self.bank_deg, self.lanes = name, hw, tier, yfun, bank_deg, lanes
        self.parts = []                 # ("line", p0, p1, s0, len) | ("arc", c, R, a0, a1, s0, len)
        s0 = 0.0
        for p in parts:
            if p[0] == "line":
                L = math.hypot(p[2][0] - p[1][0], p[2][1] - p[1][1])
                self.parts.append(("line", p[1], p[2], s0, L))
            else:
                L = abs(p[4] - p[3]) * p[2]
                self.parts.append(("arc", p[1], p[2], p[3], p[4], s0, L))
            s0 += L
        self.length = s0
        self.gaps = []                  # dict(s0, s1, kick0, kick1)
        self.skip = {-1: [], 1: []}     # parapet-free stretches per side (-1 = left, +1 = right of travel)

    def xz(self, s):
        s = np.atleast_1d(np.asarray(s, float))
        x = np.zeros_like(s); z = np.zeros_like(s); tx = np.zeros_like(s); tz = np.zeros_like(s); kap = np.zeros_like(s)
        for p in self.parts:
            s0, L = p[-2], p[-1]
            last = p is self.parts[-1]; first = p is self.parts[0]
            m = ((s >= s0) | first) & ((s < s0 + L) | last)
            if not m.any():
                continue
            q = s[m] - s0
            if p[0] == "line":
                d = np.array([p[2][0] - p[1][0], p[2][1] - p[1][1]]) / L
                x[m] = p[1][0] + d[0] * q; z[m] = p[1][1] + d[1] * q; tx[m] = d[0]; tz[m] = d[1]
            else:
                _, c, R, a0, a1, _, _ = p
                sg = 1.0 if a1 > a0 else -1.0
                a = a0 + sg * q / R
                x[m] = c[0] + R * np.cos(a); z[m] = c[1] + R * np.sin(a)
                tx[m] = -np.sin(a) * sg; tz[m] = np.cos(a) * sg
                kap[m] = -sg / R                      # heading (clockwise from north) rate: a left turn is negative
        return x, z, tx, tz, kap

    def kick(self, s):
        """Extra height of the tipped-up lips: a parabola over the last KICK_L metres before a snapped end."""
        s = np.atleast_1d(np.asarray(s, float)); dy = np.zeros_like(s)
        for g in self.gaps:
            if g["kick0"]:
                dy += g["kick0"] * np.clip((s - (g["s0"] - KICK_L)) / KICK_L, 0, 1) ** 2 * (s <= g["s0"] + 1e-6)
            if g["kick1"]:
                dy += g["kick1"] * np.clip(((g["s1"] + KICK_L) - s) / KICK_L, 0, 1) ** 2 * (s >= g["s1"] - 1e-6)
        return dy

    def y(self, s):
        return self.yfun(np.atleast_1d(np.asarray(s, float))) + self.kick(s)

    def frame(self, s):
        s = np.atleast_1d(np.asarray(s, float))
        x, z, tx, tz, kap = self.xz(s)
        y = self.y(s)
        dy = (self.y(s + 0.05) - self.y(s - 0.05)) / 0.1
        T = np.stack([tx, dy, tz], 1); T /= np.linalg.norm(T, axis=1, keepdims=True)
        up = np.tile([0.0, 1.0, 0.0], (len(s), 1))
        n0 = up - (up * T).sum(1)[:, None] * T; n0 /= np.linalg.norm(n0, axis=1, keepdims=True)
        b0 = np.cross(n0, T)
        # bank into the turn, eased in over 30 m at each end of an arc
        bank = np.zeros_like(s)
        if self.bank_deg:
            for p in self.parts:
                if p[0] == "arc":
                    s0, L = p[-2], p[-1]
                    sg = -1.0 if p[4] > p[3] else 1.0
                    bank += sg * math.radians(self.bank_deg) * smoothstep(s0 - 10, s0 + 30, s) * (1 - smoothstep(s0 + L - 30, s0 + L + 10, s))
        bank = bank + getattr(self, "roll", 0.0)
        cb, sb = np.cos(bank)[:, None], np.sin(bank)[:, None]
        n = n0 * cb + b0 * sb
        b = b0 * cb - n0 * sb
        return np.stack([x, y, z], 1), T, b, n

    def point(self, s, side=0.0, up=0.0):
        Pp, T, b, n = self.frame([s])
        return Pp[0] + b[0] * side + n[0] * up

    def yaw(self, s):
        _, _, tx, tz, _ = self.xz([s])
        return math.degrees(math.atan2(tx[0], tz[0]))

    def in_gap(self, s, margin=0.0):
        return any(g["s0"] - margin < s < g["s1"] + margin for g in self.gaps)

    def pieces(self, lo=None, hi=None):
        """Standing stretches between the gaps as (sa, sb)."""
        cuts = [lo if lo is not None else 0.0]
        for g in sorted(self.gaps, key=lambda q: q["s0"]):
            cuts += [g["s0"], g["s1"]]
        cuts.append(hi if hi is not None else self.length)
        return [(cuts[i], cuts[i + 1]) for i in range(0, len(cuts), 2) if cuts[i + 1] - cuts[i] > 0.5]


KICK_L = 14.0
O = 19.2            # centre-line offset of a ramp beside a mainline (13 m half deck + 6 m half ramp + a seam)
RF, RC = 160.0, 90.0   # flyover and connector radius
EXT = 470.0         # the mainlines run on past the play square into the tower blocks


def ease(s, a0, a1, y0, y1):
    return y0 + (y1 - y0) * smoothstep(a0, a1, s)


def flyover(name, k, y_in, y_top, y_out, tier):
    """Left-turn flyover: the base shape leaves the south arm heading north on its east side, swings left round the
    centre (radius RF) and joins the west arm heading west on its north side; k quarter turns clockwise place it."""
    c = (O - RF, O - RF)
    base = [("line", (O, -340.0), (O, O - RF)), ("arc", c, RF, 0.0, math.pi / 2), ("line", (O - RF, O), (-340.0, O))]
    parts = []
    for p in base:
        if p[0] == "line":
            parts.append(("line", rot_cw(p[1], k), rot_cw(p[2], k)))
        else:
            parts.append(("arc", rot_cw(p[1], k), p[2], p[3] - k * math.pi / 2, p[4] - k * math.pi / 2))
    L1 = 340.0 + O - RF; LA = RF * math.pi / 2; LT = 2 * L1 + LA
    up0, up1 = 24.0, L1 + 62.0                   # the climb ends before the first crossing
    dn0, dn1 = L1 + LA - 62.0, LT - 24.0         # the descent starts after the second crossing

    def yfun(s):
        return np.where(s < (up1 + dn0) / 2, ease(s, up0, up1, y_in, y_top), ease(s, dn0, dn1, y_top, y_out))
    d = Deck(name, parts, 6.0, tier, yfun, bank_deg=5.0)
    d.kind = "fly"
    d.merge = [(0.0, 30.0, -1), (LT - 30.0, LT, -1)]      # (s0, s1, side): where it runs beside a mainline at its level
    return d


def connector(name, k, y_a, y_b, tier):
    """Tight right-turn connector in the inner corner of a quadrant (radius RC). Base shape: leaves the south arm on
    its east side heading north, turns right, joins the east arm heading east on its south side."""
    z0 = -O - RC
    base = [("line", (O, z0 - 30.0), (O, z0)), ("arc", (O + RC, z0), RC, math.pi, math.pi / 2), ("line", (O + RC, -O), (O + RC + 30.0, -O))]
    parts = []
    for p in base:
        if p[0] == "line":
            parts.append(("line", rot_cw(p[1], k), rot_cw(p[2], k)))
        else:
            parts.append(("arc", rot_cw(p[1], k), p[2], p[3] - k * math.pi / 2, p[4] - k * math.pi / 2))
    LT = 60.0 + RC * math.pi / 2

    def yfun(s):
        return ease(s, 28.0, LT - 28.0, y_a, y_b)
    d = Deck(name, parts, 6.0, tier, yfun, bank_deg=4.0)
    d.kind = "con"
    d.merge = [(0.0, 30.0, -1), (LT - 30.0, LT, -1)]
    return d


Y_EW, Y_NS, Y_L3, Y_L4 = 18.0, 36.0, 56.0, 78.0
EW = Deck("ew", [("line", (-EXT, 0.0), (EXT, 0.0))], 13.0, "low", lambda s: np.full_like(s, Y_EW), lanes="main")
NS = Deck("ns", [("line", (0.0, -EXT), (0.0, EXT))], 13.0, "low", lambda s: np.full_like(s, Y_NS), lanes="main")
EW.merge = []; NS.merge = []; EW.kind = NS.kind = "main"
F_SW = flyover("fly-sw", 0, Y_NS, Y_L3, Y_EW, "top")      # south arm -> west arm, 56 m
F_NE = flyover("fly-ne", 2, Y_NS, Y_L3, Y_EW, "top")      # north arm -> east arm, 56 m
F_WN = flyover("fly-wn", 1, Y_EW, Y_L4, Y_NS, "top")      # west arm -> north arm, 78 m
F_ES = flyover("fly-es", 3, Y_EW, Y_L4, Y_NS, "top")      # east arm -> south arm, 78 m
C_SE = connector("con-se", 0, Y_NS, Y_EW, "low")
C_SW = connector("con-sw", 1, Y_EW, Y_NS, "low")
C_NW = connector("con-nw", 2, Y_NS, Y_EW, "low")
C_NE = connector("con-ne", 3, Y_EW, Y_NS, "low")
DECKS = [EW, NS, F_SW, F_NE, F_WN, F_ES, C_SE, C_SW, C_NW, C_NE]
FLY_L1 = 340.0 + O - RF                                    # length of a flyover's lead-in (and lead-out)
FLY_LA = RF * math.pi / 2

# the six snapped spans: (deck, s0, s1, kick0, kick1); a kick is the rise of that lip in metres (0 = a plain end)
EW.gaps.append(dict(s0=EXT - 236.0, s1=EXT - 176.0, kick0=2.0, kick1=0.0, name="G1", hinge="s1"))                 # x -236..-176
NS.gaps.append(dict(s0=EXT + 150.0, s1=EXT + 220.0, kick0=0.0, kick1=2.0, name="G2", hinge="s0"))                 # z 150..220
F_SW.gaps.append(dict(s0=FLY_L1 + 81.0, s1=FLY_L1 + 171.0, kick0=2.0, kick1=2.0, name="G3"))          # the south-west corner of the eye
F_NE.gaps.append(dict(s0=FLY_L1 + FLY_LA + 22.0, s1=FLY_L1 + FLY_LA + 72.0, kick0=1.6, kick1=0.0, name="G4"))
F_WN.gaps.append(dict(s0=FLY_L1 + 90.0, s1=FLY_L1 + 162.0, kick0=2.0, kick1=2.0, name="G5"))          # the north-west corner, top level
C_NE.gaps.append(dict(s0=22.0, s1=62.0, kick0=0.0, kick1=0.9, name="G6", hinge="s0"))                             # low end of the north-east connector

# the flood canal: a straight concrete channel on a diagonal, 94 m south-east of the centre at its nearest
CANAL_C = np.array([60.0, -75.0]); CANAL_A = math.radians(28.0)
CANAL_D = np.array([math.cos(CANAL_A), math.sin(CANAL_A)]); CANAL_N = np.array([-CANAL_D[1], CANAL_D[0]])
CANAL_HW, CANAL_DEPTH = 20.0, 7.0
RING_R, RING_HW = 292.0, 7.0                               # the ground-level ring road


def canal_coords(x, z):
    """(along, across) of plan points in the canal's frame."""
    dx = np.asarray(x, float) - CANAL_C[0]; dz = np.asarray(z, float) - CANAL_C[1]
    return dx * CANAL_D[0] + dz * CANAL_D[1], dx * CANAL_N[0] + dz * CANAL_N[1]


def canal_point(t, side=0.0, y=0.0):
    p = CANAL_C + CANAL_D * t + CANAL_N * side
    return np.array([p[0], y, p[1]])


def ground_y(x, z):
    """Height of the ground: 0 everywhere, the canal's banks and bed inside the channel."""
    _, ac = canal_coords(x, z)
    a = np.abs(ac)
    return np.where(a >= CANAL_HW, 0.0, np.where(a <= 8.0, -CANAL_DEPTH, -CANAL_DEPTH * (CANAL_HW - a) / (CANAL_HW - 8.0)))


# ------------------------------------------------------------------ sodium light, baked into vertex colours
LAMPS = []          # (x, z, surface y, head height, radius, strength, (r, g, b))
SODIUM_C = (1.0, 0.58, 0.22)
AMBER_C = (1.0, 0.72, 0.32)
CYAN_C = (0.22, 0.74, 0.90)
PINK_C = (1.0, 0.30, 0.58)
FIRE_C = (1.0, 0.50, 0.18)


def lamp(x, z, surf_y, head=9.0, radius=13.0, color=SODIUM_C, strength=1.0):
    """A pool of light on the surface at surf_y under a head `head` metres above it."""
    LAMPS.append((float(x), float(z), float(surf_y), float(head), float(radius), float(strength), tuple(color)))


def relight(mesh):
    """Vertex colour = paint x (moonlight + every lamp's pool), capped at 1. A lamp lights what stands between its
    surface and its head (fading 3 m under and 2.5 m over), so a deck's lamps never light the deck above or below."""
    P_ = mesh.P.astype(np.float64)
    add = np.zeros((len(P_), 3)); wsum = np.zeros(len(P_))
    if LAMPS:
        L = np.array([l[:6] for l in LAMPS]); Lc = np.array([l[6] for l in LAMPS])
        for i0 in range(0, len(P_), 6000):
            q = P_[i0:i0 + 6000]
            d2 = (q[:, None, 0] - L[None, :, 0]) ** 2 + (q[:, None, 2] - L[None, :, 1]) ** 2
            dy = q[:, None, 1] - L[None, :, 2]
            wv = np.clip((dy + 3.0) / 2.0, 0, 1) * np.clip((L[None, :, 3] + 2.5 - dy) / 2.5, 0, 1)
            w = np.exp(-d2 / (2 * (L[None, :, 4] * 0.48) ** 2)) * wv * L[None, :, 5]
            add[i0:i0 + 6000] = w @ Lc
            wsum[i0:i0 + 6000] = w.sum(1)
    a = (1.0 - np.exp(-1.8 * wsum))[:, None]                                 # how far the lamps take over from the moon
    col = add / np.maximum(wsum, 1e-6)[:, None]
    k = np.clip(LIGHT0 * MOON_TINT[None, :] * (1 - a) + col * a, 0.0, 1.0)
    mesh.C[:, :3] = np.clip(mesh.C[:, :3] * k, 0, 1).astype(np.float32)
    return mesh


def grime(mesh, amt=1.0, ground=True):
    """Soot and seep in the vertex colours: broad low-contrast stains, and a dark splash band at ground contact."""
    p = mesh.P.astype(np.float64)
    n1 = nz.fbm2((p[:, 0] + 0.31 * p[:, 1]) / 17.0, (p[:, 2] - 0.27 * p[:, 1]) / 17.0, 3, seed=61)
    dark = smoothstep(-0.1, 0.6, n1) * amt
    k = (1 - 0.16 * dark)[:, None] * (1 - dark[:, None] * (1 - np.array([1.0, 0.94, 0.86])))
    if ground:
        rel = p[:, 1] - ground_y(p[:, 0], p[:, 2])
        k = k * (1 - 0.22 * (1 - smoothstep(0.1, 2.4, rel)) * (rel > -1.0) * amt)[:, None]
    mesh.C[:, :3] = (mesh.C[:, :3] * k).astype(np.float32)
    return mesh


BINS = {}           # (material, collide, shadows, lit) -> meshes; flushed into a few big scene items at the end
COLS = []           # collision-only meshes (welded sweeps): one invisible item


def put(mesh, mat, collide=None, shadows=True, lit=True):
    """Queue geometry. Everything with the same material and flags becomes ONE scene item (one chunk with cell=-1).
    lit=True: the vertex colour is paint only, and relight() multiplies the moon and the lamp pools in at the end."""
    if mesh is None or mesh.nt == 0:
        return
    BINS.setdefault((mat, collide, shadows, lit), []).append(mesh)


def flush_bins():
    for (mat, collide, shadows, lit), parts in BINS.items():
        m = mf.concat(parts)
        if lit:
            relight(m)
        s.add(m, mat, collide=collide, shadows=shadows, hung=True)
    BINS.clear()
    if COLS:
        s.add(mf.concat(COLS), conc, collide="mesh", visible=False, shadows=False, hung=True)


def face(points, out):
    """Flat polygon (3D points in order, convex or star-shaped about its centroid) facing `out`, planar UVs."""
    Pv = np.asarray(points, float)
    c = Pv.mean(0)
    V_ = np.concatenate([[c], Pv])
    k = len(Pv)
    I = np.array([[0, 1 + i, 1 + (i + 1) % k] for i in range(k)], np.int32)
    o = unit(out)
    a_ = np.array([0.0, 1.0, 0.0]) if abs(o[1]) < 0.9 else np.array([1.0, 0.0, 0.0])
    u_ = unit(np.cross(a_, o)); w_ = np.cross(o, u_)
    m = mf.Mesh(V_, I, None, np.stack([V_ @ u_, V_ @ w_], 1))
    tri = m.P[m.I]
    fl = (np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]) @ o) < 0
    m.I[fl] = m.I[fl][:, ::-1]
    m.recompute_normals(False)
    return m


DECALS = []


def decal(center, normal, size, glyph, up=(0.0, 1.0, 0.0), off=0.06, spin=0.0, tint=1.0):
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
    DECALS.append(m)
    return m


# =============================================================================================== sweeping the decks
PAR_H = 1.1                                               # parapet height: peek-over cover
KEEP = []                                                 # (x, z, r) footprints later props must stay off


def claim(x, z, r):
    KEEP.append((float(x), float(z), float(r)))


def is_free(x, z, r=0.0):
    return all(math.hypot(x - kx, z - kz) > kr + r for kx, kz, kr in KEEP)


def strips(Pp, T, b, n, sl, pts, vs=None, jag0=None, jag1=None):
    """Sweep an open polyline of profile points [(side, up)...] along a framed path: one flat-shaded strip per
    profile edge, vertices shared along the path. The polyline is listed counter-clockwise (side to the right, up
    upward), so faces point away from the solid. vs = V coordinate per point (metres across), default the profile
    length. jag0 / jag1 = functions giving an along-path offset for the first / last row (snapped ends)."""
    pts = np.asarray(pts, float); k = len(pts); rows = len(Pp)
    Gd = Pp[:, None, :] + b[:, None, :] * pts[None, :, 0:1] + n[:, None, :] * pts[None, :, 1:2]
    if jag0 is not None:
        Gd[0] += T[0][None, :] * jag0(pts)[:, None]
    if jag1 is not None:
        Gd[-1] += T[-1][None, :] * jag1(pts)[:, None]
    if vs is None:
        vs = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))])
    vs = np.asarray(vs, float)
    ed = pts[1:] - pts[:-1]
    o2 = np.stack([ed[:, 1], -ed[:, 0]], 1); o2 /= np.maximum(np.linalg.norm(o2, axis=1, keepdims=True), 1e-9)
    P2 = np.stack([Gd[:, :-1], Gd[:, 1:]], 2).transpose(1, 0, 2, 3).reshape(-1, 3)
    UV = np.zeros((k - 1, rows, 2, 2))
    UV[..., 0] = np.asarray(sl, float)[None, :, None]
    UV[..., 1] = np.stack([vs[:-1], vs[1:]], 1)[:, None, :]
    Nn = b[None, :, :] * o2[:, None, 0:1] + n[None, :, :] * o2[:, None, 1:2]
    N2 = np.repeat(Nn[:, :, None, :], 2, axis=2).reshape(-1, 3)
    e_, r_ = np.meshgrid(np.arange(k - 1), np.arange(rows - 1), indexing="ij")
    base = (e_ * rows * 2 + r_ * 2).reshape(-1)
    I = np.stack([np.stack([base, base + 2, base + 3], 1), np.stack([base, base + 3, base + 1], 1)], 1).reshape(-1, 3)
    tri = P2[I]
    fl = (np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]) * N2[I[:, 0]]).sum(1) < 0
    I[fl] = I[fl][:, ::-1]
    return mf.Mesh(P2, I, N2, UV.reshape(-1, 2))


def row_select(mesh, rows, edges, keep_rows):
    """Keep only the quads of a strips() mesh whose row index is flagged in keep_rows (length rows - 1)."""
    mask = np.tile(np.repeat(np.asarray(keep_rows, bool), 2), edges)
    return mesh.select(mask) if mask.any() else None


def jag_fn(seed, sign):
    """Ragged break: how far each profile point of a snapped end stands back from (or pokes past) the cut."""
    ph = seed * 1.37

    def f(pts):
        pts = np.asarray(pts, float)
        sd, up_ = pts[:, 0], pts[:, 1]
        return sign * (0.9 * np.sin(sd * 1.9 + ph) + 0.55 * np.sin(up_ * 2.7 + sd * 0.8 + 2 * ph) - 0.7)
    return f


def deck_rows(d, sa, sb, ds_line=6.0, ds_arc=4.2):
    """Arc-length samples of a stretch: denser on arcs and where the height changes; part joints are always rows."""
    out = [sa]
    q = sa
    while q < sb - 1e-6:
        _, _, _, _, kap = d.xz([q + 0.01])
        dy = abs(float(d.y([q + 3.0])[0] - 2 * d.y([q])[0] + d.y([q - 3.0])[0]))
        step = ds_arc if (abs(kap[0]) > 0 or dy > 0.004) else ds_line
        q = min(sb, q + step)
        out.append(q)
    for p in d.parts:
        if sa + 0.8 < p[-2] < sb - 0.8:
            out.append(p[-2])
    out = sorted(out)
    keep = [out[0]]
    for q in out[1:-1]:
        if q - keep[-1] > 0.8 and out[-1] - q > 0.8:
            keep.append(q)
    keep.append(out[-1])
    return np.array(keep)


def deck_polylines(d, left, right):
    """Profile of a deck stretch as open polylines: [(material key, points, V coordinates or None)]."""
    hw = d.hw
    polys = []
    if d.kind == "main":
        wr = hw - 0.6 if right else hw
        wl = hw - 0.6 if left else hw
        xs_r = [wr, 8.4, 4.4, 0.45]; xs_l = [-0.45, -4.4, -8.4, -wl]
        polys.append(("road", [(x, 0.0) for x in xs_r], [0.5 + abs(x) - 0.4 for x in xs_r]))
        polys.append(("conc", [(0.45, 0.0), (0.2, 0.85), (-0.2, 0.85), (-0.45, 0.0)], None))
        polys.append(("road", [(x, 0.0) for x in xs_l], [0.5 + abs(x) - 0.4 for x in xs_l]))
        top = [(x, 0.0) for x in xs_r] + [(0.2, 0.85), (-0.2, 0.85)] + [(x, 0.0) for x in xs_l]
    else:
        wr = hw - 0.6 if right else hw + 0.2
        wl = hw - 0.6 if left else hw + 0.2
        xs = [wr, 2.7, 0.0, -2.7, -wl]
        polys.append(("road", [(x, 0.0) for x in xs], [max(0.05, 0.3 + 4.3 * (1 - abs(x) / 5.4)) for x in xs]))
        top = [(x, 0.0) for x in xs]
    lp = [(-hw + 0.6, 0.0), (-hw + 0.3, PAR_H), (-hw, PAR_H), (-hw, -1.0)] if left else [(-hw, 0.0), (-hw, -1.0)]
    rp = [(hw, -1.0), (hw, PAR_H), (hw - 0.3, PAR_H), (hw - 0.6, 0.0)] if right else [(hw, -1.0), (hw, 0.0)]
    under = [(-hw, -1.0), (-0.55 * hw, -2.4), (0.55 * hw, -2.4), (hw, -1.0)]
    polys.append(("conc", lp + under[1:] + rp[1:], None))
    body = list(top)
    if left:
        body.append((-hw, 0.0))
    body += under
    if right:
        body.append((hw, 0.0))
    return polys, body


BROKEN = np.array([0.50, 0.47, 0.44])                     # exposed aggregate on a snapped face
ENDS = []                                                 # snapped ends: dict(deck, s, sign, kick, pos, T, b, n)


def deck_cap(d, s_, sign, left, right, jf, broken):
    """End faces of a deck at s_ (sign +1 = facing along travel): the body and each parapet as fans."""
    Pp, T, b, n = d.frame([s_])
    _, body = deck_polylines(d, left, right)

    def pt(seq):
        a = np.asarray(seq, float)
        q = Pp[0] + b[0] * a[:, 0:1] + n[0] * a[:, 1:2]
        return q + T[0] * jf(a)[:, None] if jf is not None else q

    hw = d.hw
    out = [face(pt(body), T[0] * sign)]
    if left:
        out.append(face(pt([(-hw + 0.6, 0.0), (-hw + 0.3, PAR_H), (-hw, PAR_H), (-hw, 0.0)]), T[0] * sign))
    if right:
        out.append(face(pt([(hw - 0.6, 0.0), (hw - 0.3, PAR_H), (hw, PAR_H), (hw, 0.0)]), T[0] * sign))
    m = mf.concat(out)
    return colored(m, BROKEN if broken else CONC_BASE)


def parapet_cap(d, s_, sign, side):
    Pp, T, b, n = d.frame([s_])
    hw = d.hw
    a = np.array([(hw - 0.6, 0.0), (hw - 0.3, PAR_H), (hw, PAR_H), (hw, 0.0)]) * [side, 1.0]
    return colored(face(Pp[0] + b[0] * a[:, 0:1] + n[0] * a[:, 1:2], T[0] * sign), CONC_BASE)


def build_deck(d, lights=True, seed=0):
    """Sweep one deck: road, parapets, median, box girder, snapped ends, edge marker lights."""
    r5 = np.random.default_rng(900 + seed)
    glow = amber if d.tier == "top" else sodium
    road_parts, conc_parts, glow_parts = [], [], []
    gap_s0 = {round(g["s0"], 3) for g in d.gaps}; gap_s1 = {round(g["s1"], 3) for g in d.gaps}
    hinge_s = {round(g[g["hinge"]], 3) for g in d.gaps if g.get("hinge")}       # ends a fallen span still hangs from
    for (sa, sb) in d.pieces():
        cuts = {sa, sb}
        for side in (-1, 1):
            for (q0, q1) in d.skip[side]:
                for q in (q0, q1):
                    if sa + 0.5 < q < sb - 0.5:
                        cuts.add(q)
        cuts = sorted(cuts)
        cfg = []
        for a, bq in zip(cuts[:-1], cuts[1:]):
            mid = (a + bq) / 2
            cfg.append((a, bq, not any(q0 <= mid <= q1 for q0, q1 in d.skip[-1]), not any(q0 <= mid <= q1 for q0, q1 in d.skip[1])))
        start_broken = round(sa, 3) in gap_s1
        end_broken = round(sb, 3) in gap_s0
        start_plain = getattr(d, "plain_start", False) or round(sa, 3) in hinge_s
        end_plain = getattr(d, "plain_end", False) or round(sb, 3) in hinge_s
        for ci, (a, bq, left, right) in enumerate(cfg):
            rows = deck_rows(d, a, bq)
            Pp, T, b, n = d.frame(rows)
            first, last = ci == 0, ci == len(cfg) - 1
            j0 = jag_fn(seed * 7 + 1 + sa, -1.0) if (first and start_broken and not start_plain) else None
            j1 = jag_fn(seed * 7 + 2 + sb, 1.0) if (last and end_broken and not end_plain) else None
            polys, _ = deck_polylines(d, left, right)
            for key, pts, vs in polys:
                m = strips(Pp, T, b, n, rows, pts, vs, j0, j1)
                if key == "road":
                    road_parts.append(colored(m, ROAD_BASE))
                else:
                    conc_parts.append(colored(m, CONC_BASE))
            # end faces
            if first:
                conc_parts.append(deck_cap(d, a, -1.0, left, right, j0, start_broken))
                if start_broken:
                    ENDS.append(dict(deck=d, s=a, sign=-1.0, hinge=start_plain))
            elif left != cfg[ci - 1][2] or right != cfg[ci - 1][3]:
                for side, here, there in ((-1, left, cfg[ci - 1][2]), (1, right, cfg[ci - 1][3])):
                    if here != there:
                        conc_parts.append(parapet_cap(d, a, -1.0 if here else 1.0, side))
            if last:
                conc_parts.append(deck_cap(d, bq, 1.0, left, right, j1, end_broken))
                if end_broken:
                    ENDS.append(dict(deck=d, s=bq, sign=1.0, hinge=end_plain))
            # edge marker lights: dashes on the fascia and on the parapet top, with dead stretches
            if lights and len(rows) > 1:
                mids = (rows[:-1] + rows[1:]) / 2
                lit = np.array([(int(q / 5.0) % 2 == 0) and (((int(q / 48.0) * 7919 + seed * 131) % 100) < 76) for q in mids])
                lit &= (mids > sa + 3.0) & (mids < sb - 3.0)
                hw = d.hw
                for side, has in ((-1, left), (1, right)):
                    if not has or not lit.any():
                        continue
                    if side > 0:
                        pl = [[(hw + 0.05, -0.92), (hw + 0.05, -0.16)], [(hw - 0.02, PAR_H + 0.025), (hw - 0.29, PAR_H + 0.025)]]
                    else:
                        pl = [[(-hw - 0.05, -0.16), (-hw - 0.05, -0.92)], [(-hw + 0.29, PAR_H + 0.025), (-hw + 0.02, PAR_H + 0.025)]]
                    for pts in pl:
                        g_ = row_select(strips(Pp, T, b, n, rows, pts), len(rows), 1, lit)
                        if g_ is not None:
                            glow_parts.append(g_)
    put(mf.concat(road_parts), road_m, "mesh")
    put(grime(mf.concat(conc_parts), 0.8, ground=False), conc, "mesh")
    if glow_parts:
        put(mf.concat(glow_parts), glow, None, shadows=False, lit=False)


def prep(d):
    """Plan samples of a deck every 2 m (for nearest-deck tests)."""
    d.ss = np.arange(0.0, d.length + 1e-6, 2.0)
    x, z, _, _, _ = d.xz(d.ss)
    d.sx, d.sz = x, z
    d.sy = d.y(d.ss)
    d.sgap = np.array([d.in_gap(q) for q in d.ss])


def deck_near(d, x, z):
    """Distance from plan points to a deck's centre line and the index of the nearest sample."""
    x = np.atleast_1d(np.asarray(x, float)); z = np.atleast_1d(np.asarray(z, float))
    d2 = (x[:, None] - d.sx[None, :]) ** 2 + (z[:, None] - d.sz[None, :]) ** 2
    i = d2.argmin(1)
    return np.sqrt(d2[np.arange(len(x)), i]), i


def deck_matrix(d, s_, side=0.0, up=0.0, yaw=0.0):
    """Placement on a deck: local +z along travel (turned by yaw), +y the deck's normal, origin at (s, side, up)."""
    Pp, T, b, n = d.frame([s_])
    c, sn = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    f = T[0] * c + b[0] * sn; r = b[0] * c - T[0] * sn
    Mx = np.eye(4); Mx[:3, 0] = r; Mx[:3, 1] = n[0]; Mx[:3, 2] = f; Mx[:3, 3] = Pp[0] + b[0] * side + n[0] * up
    return Mx


# merge zones: where a ramp runs beside a mainline at its level, neither carries a parapet on the shared edge
for _d in DECKS:
    for (q0, q1, side) in _d.merge:
        _d.skip[side].append((q0, q1))
        pa = (_d.xz([q0])[0][0], _d.xz([q0])[1][0]); pb = (_d.xz([q1])[0][0], _d.xz([q1])[1][0])
        if abs(abs(pa[1]) - O) < 1.0 and abs(abs(pb[1]) - O) < 1.0:            # beside the east-west mainline
            EW.skip[1 if pa[1] < 0 else -1].append(tuple(sorted((pa[0] + EXT, pb[0] + EXT))))
        else:                                                                # beside the north-south mainline
            NS.skip[1 if pa[0] > 0 else -1].append(tuple(sorted((pa[1] + EXT, pb[1] + EXT))))


# ------------------------------------------------------------------ fallen spans (decks that came down as ramps)
def fallen(name, p0, p1, y0, y1, like, roll=0.0, tier="low"):
    L = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
    d = Deck(name, [("line", p0, p1)], like.hw, tier, lambda s, y0=y0, y1=y1, L=L: y0 + (y1 - y0) * np.asarray(s, float) / L)
    d.kind = like.kind; d.merge = []; d.roll = roll
    d.gaps = [dict(s0=-10.0, s1=0.0, kick0=0, kick1=0, name=name), dict(s0=L, s1=L + 10.0, kick0=0, kick1=0, name=name)]
    return d


_g1h = EW.point(EW.gaps[0]["s1"]); _g2h = NS.point(NS.gaps[0]["s0"]); _g6h = C_NE.point(C_NE.gaps[0]["s0"])
FALL_G1 = fallen("fall-g1", (_g1h[0], 0.0), (_g1h[0] - 64.6, 0.0), Y_EW, -2.3, EW)          # 17.5 deg, foot in the ground
FALL_G2 = fallen("fall-g2", (0.0, _g2h[2]), (0.0, _g2h[2] + 64.6), Y_NS, -2.8, NS)          # 31 deg
FALL_G6 = fallen("fall-g6", (_g6h[0], _g6h[2]), (_g6h[0] - 41.0, _g6h[2]), _g6h[1], -2.7, C_NE)   # 27 deg
for _f in (FALL_G1, FALL_G2, FALL_G6):
    _f.plain_start = True                                  # the hinge end meets the standing deck flush
# G4: the span lies in two pieces in the canal under its gap
_g4a = F_NE.point(F_NE.gaps[0]["s0"] + 9.0); _g4b = F_NE.point(F_NE.gaps[0]["s1"] - 9.0)
FALL_G4A = fallen("fall-g4a", (_g4a[0] - 2.0, _g4a[2] + 9.0), (_g4a[0] + 19.0, _g4a[2] + 3.0), 4.6, -5.4, F_NE, roll=math.radians(9.0), tier="top")
FALL_G4B = fallen("fall-g4b", (_g4b[0] - 13.0, _g4b[2] - 3.0), (_g4b[0] + 7.0, _g4b[2] + 4.0), -5.6, 1.2, F_NE, roll=math.radians(-13.0), tier="top")
FALLEN = [FALL_G1, FALL_G2, FALL_G6, FALL_G4A, FALL_G4B]
ALL_DECKS = DECKS + FALLEN
for _d in ALL_DECKS:
    prep(_d)


def build_decks():
    for i, d in enumerate(DECKS):
        build_deck(d, lights=True, seed=i + 1)
    for i, d in enumerate(FALLEN):
        build_deck(d, lights=False, seed=40 + i)


def build_ends():
    """Every snapped end: rebar, a line of pink flares across the road, two beacon posts, a pink pool of light."""
    r5 = np.random.default_rng(77)
    bars, flares, posts = [], [], []
    for e in ENDS:
        d, s_, sign = e["deck"], e["s"], e["sign"]
        Pp, T, b, n = d.frame([s_])
        Pp, T, b, n = Pp[0], T[0], b[0], n[0]
        hw = d.hw
        e["pos"], e["T"] = Pp, T
        if e["hinge"]:
            continue
        for _ in range(11 if d.hw > 8 else 7):
            sd = r5.uniform(-hw + 0.8, hw - 0.8); up_ = r5.uniform(-2.1, -0.25)
            p0 = Pp + b * sd + n * up_ - T * sign * 0.8
            ln = r5.uniform(1.3, 3.4)
            p1 = p0 + T * sign * (ln + 0.8) + np.array([0, -r5.uniform(0.1, 0.9) * ln * 0.45, 0]) + b * r5.normal(0, 0.25)
            bars.append(mf.beam(p0, p1, 0.13))
        if d in FALLEN:
            continue
        back = s_ - sign * 2.6
        for sd in np.linspace(-hw + 1.6, hw - 1.6, 7 if hw > 8 else 4):
            flares.append(mf.box(0.42, 0.24, 0.42).transform(deck_matrix(d, back, sd, 0.0, r5.uniform(0, 90))))
        for sd in (-hw + 0.15, hw - 0.15):
            if any(q0 <= back <= q1 for q0, q1 in d.skip[-1 if sd < 0 else 1]):
                continue
            base = d.point(back - sign * 1.0, sd, PAR_H)
            posts.append(mf.box(0.2, 2.6, 0.2).move(*base))
            flares.append(mf.box(0.46, 0.9, 0.46).move(base[0], base[1] + 2.6, base[2]))
        c = d.point(back, 0.0, 0.0)
        lamp(c[0], c[2], c[1], head=4.0, radius=hw + 3.0, color=PINK_C, strength=0.75)
    put(mf.concat(bars), dark_m, None, shadows=False)
    put(mf.concat(flares), pink, None, shadows=False, lit=False)
    put(mf.concat(posts), dark_m, None, shadows=False)


# =============================================================================================== piers
PIERS = []          # (x, z, radius, top y, deck name): every column that stands on the ground


def pier_blocked(d, x, z, r, y_road):
    """A column may not stand in the canal, on the ring road, or rise through a lower deck."""
    _, ac = canal_coords(x, z)
    if abs(float(ac)) < CANAL_HW + 2.0:
        return True
    if abs(math.hypot(x, z) - RING_R) < RING_HW + 3.5:
        return True
    for e in ALL_DECKS:
        if e is d:
            continue
        dist, i = deck_near(e, x, z)
        if e.sgap[i[0]]:
            continue
        if e.sy[i[0]] < y_road - 1.0 and dist[0] < e.hw + r + 0.9:
            return True
    return False


def build_piers():
    cols, caps, feet = [], [], []
    for d in DECKS:
        main = d.kind == "main"
        for (sa, sb) in d.pieces():
            if sb - sa < 16.0:
                continue
            n_b = max(1, int(math.ceil((sb - sa - 16.0) / 32.0)))
            for i in range(n_b + 1):
                s0 = sa + 8.0 + (sb - sa - 16.0) * i / n_b
                for off in (0.0, 6.0, -6.0, 12.0, -12.0, 17.0, -17.0):
                    s_ = s0 + off
                    if not (sa + 3.0 <= s_ <= sb - 3.0):
                        continue
                    Pp, T, b, n = d.frame([s_])
                    y_road = float(Pp[0][1]); top = y_road - 2.4
                    r = 1.25 if main else (1.35 if y_road < 46 else 1.75)
                    sides = (-8.5, 8.5) if main else (0.0,)
                    pts = [Pp[0] + b[0] * sd for sd in sides]
                    if any(pier_blocked(d, q[0], q[2], r, y_road) for q in pts):
                        continue
                    yaw = d.yaw(s_)
                    for q in pts:
                        gy = float(ground_y(q[0], q[2]))
                        cols.append(mf.cylinder(r, top - gy + 0.6, 8, caps=False).move(q[0], gy - 0.5, q[2]))
                        feet.append(mf.box(r * 2 + 1.5, 0.75, r * 2 + 1.5).rotate(y=yaw).move(q[0], gy - 0.3, q[2]))
                        PIERS.append((float(q[0]), float(q[2]), r, top, d.name))
                        claim(q[0], q[2], r + 1.6)
                    capw = 21.6 if main else 7.6
                    caps.append(mf.box(capw, 1.8, 2.7).rotate(y=yaw).move(Pp[0][0], top - 1.7, Pp[0][2]))
                    break
    put(grime(colored(mf.concat(cols), CONC_BASE * 0.97), 1.0), conc, "mesh")
    put(grime(colored(mf.concat(caps), CONC_BASE * 0.94), 0.7, ground=False), conc, "box")
    put(colored(mf.concat(feet), CONC_BASE * 0.86), conc, "box", shadows=False)


# =============================================================================================== street lamps
def build_lamps():
    """Sodium lamps on every deck (a third of them dead). The pools they throw are baked into the vertex colours."""
    r5 = np.random.default_rng(31)
    posts, lit_a, lit_s, dead = [], [], [], []
    for di, d in enumerate(DECKS):
        col = AMBER_C if d.tier == "top" else SODIUM_C
        bucket = lit_a if d.tier == "top" else lit_s
        main = d.kind == "main"
        step = 34.0 if main else 32.0
        for (sa, sb) in d.pieces():
            q = sa + 11.0 + (di * 13.0) % step
            while q < sb - 9.0:
                Pp, T, b, n = d.frame([q])
                up = np.array([0.0, 1.0, 0.0])
                if abs(Pp[0][0]) > HALF + 55 or abs(Pp[0][2]) > HALF + 55:
                    q += step
                    continue
                if main:
                    base = Pp[0] + up * 0.85
                    shown = not (d is EW and WARM[0] < Pp[0][0] < WARM[0] + 44.0)     # no post across the warm-up's view
                    if shown:
                        posts.append(mf.cylinder(0.19, 10.2, 6, caps=False).move(*base))
                    for sg in (-1.0, 1.0):
                        tip = base + up * 10.6 + b[0] * sg * 3.6
                        is_dead = r5.random() < 0.20
                        if shown:
                            posts.append(mf.beam(base + up * 10.1, tip, 0.16))
                            hd = mf.box(1.7, 0.24, 0.62).rotate(y=d.yaw(q)).move(tip[0], tip[1] - 0.2, tip[2])
                            (dead if is_dead else bucket).append(hd)
                        if not is_dead:
                            pc = Pp[0] + b[0] * sg * 5.2
                            lamp(pc[0], pc[2], Pp[0][1], head=10.5, radius=19.0, color=col)
                else:
                    sg = 1.0 if (int(q / step) + di) % 2 else -1.0
                    if any(q0 - 4 <= q <= q1 + 4 for q0, q1 in d.skip[int(sg)]):
                        sg = -sg
                    base = Pp[0] + b[0] * sg * (d.hw - 0.15) + up * PAR_H
                    tip = base + up * 8.6 - b[0] * sg * 3.4
                    posts.append(mf.cylinder(0.17, 8.2, 6, caps=False).move(*base))
                    posts.append(mf.beam(base + up * 8.1, tip, 0.15))
                    is_dead = r5.random() < 0.20
                    hd = mf.box(1.5, 0.24, 0.6).rotate(y=d.yaw(q)).move(tip[0], tip[1] - 0.2, tip[2])
                    (dead if is_dead else bucket).append(hd)
                    if not is_dead:
                        pc = Pp[0] + b[0] * sg * 1.2
                        lamp(pc[0], pc[2], Pp[0][1], head=9.5, radius=17.0, color=col)
                q += step
    put(mf.concat(posts), dark_m, None)
    put(mf.concat(dead), dark_m, None, shadows=False)
    if lit_a:
        put(mf.concat(lit_a), amber, None, shadows=False, lit=False)
    if lit_s:
        put(mf.concat(lit_s), sodium, None, shadows=False, lit=False)


# =============================================================================================== ground and canal
SLOT_HW, SLOT_D = 3.0, 0.6


LOT_H = 0.22
LOTS = []                                                  # (cx, cz, half along u, half across, ux, uz, kind): the yards' raised slabs


def base_y(x, z):
    """The ground lattice: 0, except the flood canal (banks, flat bed, a low-flow slot down the middle)."""
    _, ac = canal_coords(x, z)
    a = np.abs(ac)
    bank = -CANAL_DEPTH * (CANAL_HW - a) / (CANAL_HW - 8.0)
    slot = -CANAL_DEPTH - SLOT_D * np.clip((SLOT_HW + 0.3 - a) / 0.3, 0, 1)
    return np.where(a >= CANAL_HW, 0.0, np.where(a > 8.0, bank, slot))


def lot_coords(x, z, lot):
    dx = np.asarray(x, float) - lot[0]; dz = np.asarray(z, float) - lot[1]
    return dx * lot[4] + dz * lot[5], dx * lot[5] - dz * lot[4]


def ground_y(x, z):
    """What things stand on: the lattice, or the top of a yard's lot."""
    y = base_y(x, z)
    for lot in LOTS:
        a, c = lot_coords(x, z, lot)
        y = np.where((np.abs(a) <= lot[2]) & (np.abs(c) <= lot[3]), LOT_H, y)
    return y


T0R, A0R = -20.0, 90.0                                     # lattice origin in the canal's frame (near the map centre)


def snap_ground(x, z):
    """Nearest vertex of the fine ground lattice (lamp pools on the ground sit on vertices)."""
    t, a = canal_coords(x, z)
    t = T0R + 10.0 * round((float(t) - T0R) / 10.0); a = A0R + 10.0 * round((float(a) - A0R) / 10.0)
    p = canal_point(t, a)
    return float(p[0]), float(p[2])


def deck_clear(x, z):
    """Plan distance from points to the edge of the nearest standing deck (negative under a deck)."""
    x = np.atleast_1d(np.asarray(x, float)); z = np.atleast_1d(np.asarray(z, float))
    best = np.full(len(x), 1e9)
    for d in DECKS:
        keep = ~d.sgap
        for i0 in range(0, len(x), 4000):
            d2 = (x[i0:i0 + 4000, None] - d.sx[None, keep]) ** 2 + (z[i0:i0 + 4000, None] - d.sz[None, keep]) ** 2
            best[i0:i0 + 4000] = np.minimum(best[i0:i0 + 4000], np.sqrt(d2.min(1)) - d.hw)
    return best


def build_ground():
    off = [10.0 * i for i in range(0, 32)] + [310 + 30.0 * i for i in range(1, 5)] + [430 + 85.0 * i for i in range(1, 3)] + [600 + 300.0 * i for i in range(1, 4)]
    tl = np.array(sorted({round(T0R + sg * o, 3) for o in off for sg in (-1, 1)}))
    al = sorted({round(A0R + sg * o, 3) for o in off for sg in (-1, 1)})
    al = [a for a in al if abs(a) > 19.0 or abs(abs(a) - 20.0) < 0.01]
    al = np.array(sorted(set(al) | {-8.0, 8.0, -SLOT_HW - 0.3, SLOT_HW + 0.3, -SLOT_HW, SLOT_HW}))
    Tg, Ag = np.meshgrid(tl, al, indexing="ij")
    X = CANAL_C[0] + CANAL_D[0] * Tg + CANAL_N[0] * Ag
    Z = CANAL_C[1] + CANAL_D[1] * Tg + CANAL_N[1] * Ag
    Y = base_y(X, Z)
    nt, na = len(tl), len(al)
    Pv = np.stack([X, Y, Z], -1).reshape(-1, 3)
    i, j = np.meshgrid(np.arange(nt - 1), np.arange(na - 1), indexing="ij")
    a_ = (i * na + j).reshape(-1); b_ = a_ + 1; c_ = a_ + na; d_ = c_ + 1
    I = np.concatenate([np.stack([a_, c_, d_], 1), np.stack([a_, d_, b_], 1)])
    m = mf.Mesh(Pv, I, None, Pv[:, [0, 2]])
    tri = m.P[m.I]
    fl = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])[:, 1] < 0
    m.I[fl] = m.I[fl][:, ::-1]
    m.recompute_normals(True)
    # paint: paler concrete under and beside the decks and in the canal, a broad plaza under the stack, dirt lots
    x, z = Pv[:, 0].astype(float), Pv[:, 2].astype(float)
    clear = deck_clear(x, z)
    apron = 1 - smoothstep(1.0, 11.0, clear)
    r = np.hypot(x, z)
    _, ac = canal_coords(x, z)
    incanal = np.abs(ac) < CANAL_HW + 0.5
    nse = nz.fbm2(x / 140.0 + 3.1, z / 140.0 - 1.7, 3, seed=5)
    dirt = smoothstep(0.0, 0.22, nse) * (1 - apron) * smoothstep(96.0, 120.0, r) * (~incanal) * smoothstep(8.0, 16.0, np.abs(r - RING_R))
    plaza = 1 - smoothstep(62.0, 92.0, r)
    val = 0.74 + 0.20 * apron + 0.10 * plaza + 0.22 * incanal - 0.03 * nse
    far = smoothstep(430.0, 620.0, np.maximum(np.abs(x), np.abs(z)))
    dirt = dirt * 0.7
    col = val[:, None] * GROUND_TINT[None, :] * (1 - dirt[:, None]) + dirt[:, None] * np.array([0.92, 0.76, 0.58])[None, :]
    col = col * (1 - 0.45 * far[:, None])                  # the city beyond the blocks sinks into the dark
    m.C[:, :3] = np.clip(col, 0, 1.6).astype(np.float32)
    # one material: the dust on the lots is a soft tint in the vertex colours (a second material drew a sawtooth edge)
    cen = m.P[m.I].mean(1)
    near = np.maximum(np.abs(cen[:, 0]), np.abs(cen[:, 2])) < 640.0
    put(m.select(near), lot_m, "mesh", shadows=False)
    put(m.select(~near), lot_m, None, shadows=False)
    return dict(tl=tl, al=al)


def dirt_at(x, z):
    """Same dirt field as the ground paint (for props that belong on dirt)."""
    nse = float(nz.fbm2(np.array([x / 140.0 + 3.1]), np.array([z / 140.0 - 1.7]), 3, seed=5)[0])
    return nse > 0.16 and math.hypot(x, z) > 118 and float(deck_clear([x], [z])[0]) > 12


def canal_frame(ts):
    ts = np.asarray(ts, float)
    Pp = np.stack([CANAL_C[0] + CANAL_D[0] * ts, np.zeros_like(ts), CANAL_C[1] + CANAL_D[1] * ts], 1)
    T = np.tile([CANAL_D[0], 0.0, CANAL_D[1]], (len(ts), 1))
    n = np.tile([0.0, 1.0, 0.0], (len(ts), 1))
    b = np.cross(n, T)                                       # = -CANAL_N: profile side is minus "across"
    return Pp, T, b, n


def build_canal():
    ts = np.arange(-520.0, 520.1, 10.0)
    Pp, T, b, n = canal_frame(ts)
    kerb, glow = [], []
    lit = np.array([int(round(q / 10.0)) % 3 != 2 for q in (ts[:-1] + ts[1:]) / 2])
    for sg in (-1.0, 1.0):
        a0, a1 = CANAL_HW * sg, (CANAL_HW + 0.6) * sg
        box_ = [(a0, 0.0), (a0, 0.5), (a1, 0.5), (a1, 0.0)] if sg < 0 else [(a1, 0.0), (a1, 0.5), (a0, 0.5), (a0, 0.0)]
        kerb.append(strips(Pp, T, b, n, ts, box_))
        face_ = [(a0 + 0.03 * -sg, 0.1), (a0 + 0.03 * -sg, 0.42)] if sg < 0 else [(a0 + 0.03 * -sg, 0.42), (a0 + 0.03 * -sg, 0.1)]
        top_ = [(a0 + 0.08 * sg, 0.525), (a0 + 0.5 * sg, 0.525)] if sg < 0 else [(a0 + 0.5 * sg, 0.525), (a0 + 0.08 * sg, 0.525)]
        for pl in (face_, top_):
            g_ = row_select(strips(Pp, T, b, n, ts, pl), len(ts), 1, lit)
            if g_ is not None:
                glow.append(g_)
    put(grime(colored(mf.concat(kerb), CONC_BASE * 0.9), 0.6), conc, "mesh", shadows=False)
    put(mf.concat(glow), cyan, None, shadows=False, lit=False)
    tw = np.arange(-520.0, 520.1, 40.0)
    Pw, Tw, bw, nw = canal_frame(tw)
    wy = -CANAL_DEPTH - 0.14
    water = strips(Pw, Tw, bw, nw, tw, [(SLOT_HW + 0.2, wy), (-SLOT_HW - 0.2, wy)])
    water.C[:, :3] = 0.55
    put(water, water_m, None, shadows=False, lit=False)
    s.water_material(water_m)
    for t in np.arange(-500.0, 500.1, 30.0):                # cyan wash on the banks, from the lip lights
        for sg in (-1.0, 1.0):
            p = canal_point(t, sg * CANAL_HW)
            lamp(p[0], p[2], -3.2, head=4.6, radius=13.0, color=CYAN_C, strength=0.42)


# =============================================================================================== ring road
RING = Deck("ring", [("arc", (0.0, 0.0), RING_R, 0.0, 2 * math.pi)], RING_HW, "low", lambda s: np.full(np.shape(np.atleast_1d(s)), 0.32))
RING.kind = "ring"; RING.merge = []


def build_ring():
    rows = np.linspace(0.0, RING.length, 232)
    Pp, T, b, n = RING.frame(rows)
    _, ac = canal_coords(Pp[:, 0], Pp[:, 2])
    over = np.abs(ac) < CANAL_HW + 3.0
    q_over = over[:-1] | over[1:]
    xs = [RING_HW, 3.5, 0.0, -3.5, -RING_HW]
    put(colored(strips(Pp, T, b, n, rows, [(x, 0.0) for x in xs], [max(0.05, 0.3 + 4.3 * (1 - abs(x) / 6.4)) for x in xs]), ROAD_BASE), road_m, "mesh", shadows=False)
    sh = [row_select(strips(Pp, T, b, n, rows, [(-RING_HW, 0.0), (-RING_HW - 1.7, -0.38)]), len(rows), 1, ~q_over),
          row_select(strips(Pp, T, b, n, rows, [(RING_HW + 1.7, -0.38), (RING_HW, 0.0)]), len(rows), 1, ~q_over)]
    put(colored(mf.concat(sh), GROUND_TINT * 0.8), lot_m, "mesh", shadows=False)
    gir = row_select(strips(Pp, T, b, n, rows, [(-RING_HW + 0.5, 0.0), (-RING_HW + 0.3, 0.9), (-RING_HW, 0.9), (-RING_HW, -1.4), (RING_HW, -1.4), (RING_HW, 0.9),
                                               (RING_HW - 0.3, 0.9), (RING_HW - 0.5, 0.0)]), len(rows), 7, q_over)
    if gir is not None:
        put(grime(colored(gir, CONC_BASE), 0.7), conc, "mesh")
    cols = []
    for i in range(len(rows) - 1):                           # two round piers where the road bridges the canal
        if (abs(ac[i]) - 9.0) * (abs(ac[i + 1]) - 9.0) < 0:
            p = (Pp[i] + Pp[i + 1]) / 2
            cols.append(mf.cylinder(1.1, CANAL_DEPTH + 0.2, 8, caps=False).move(p[0], -CANAL_DEPTH - 0.6, p[2]))
    if cols:
        put(grime(colored(mf.concat(cols), CONC_BASE), 1.0), conc, "mesh")
    # lamps: one every 61 m, alternating sides, a third dead
    r5 = np.random.default_rng(57)
    posts, heads, dead = [], [], []
    k = 0
    for q in np.arange(14.0, RING.length - 20.0, 38.0):
        P1, T1, b1, n1 = RING.frame([q])
        _, a1 = canal_coords(P1[0][0], P1[0][2])
        k += 1
        if abs(float(a1)) < CANAL_HW + 8.0 or float(deck_clear([P1[0][0]], [P1[0][2]])[0]) < 6.0:
            continue
        sg = 1.0 if k % 2 else -1.0
        base = P1[0] + b1[0] * sg * (RING_HW + 1.0) + np.array([0.0, -0.3, 0.0])
        tip = base + np.array([0.0, 8.9, 0.0]) - b1[0] * sg * 3.6
        posts.append(mf.cylinder(0.17, 8.6, 6, caps=False).move(*base))
        posts.append(mf.beam(base + np.array([0.0, 8.5, 0.0]), tip, 0.15))
        is_dead = r5.random() < 0.12
        hd = mf.box(1.5, 0.24, 0.6).rotate(y=RING.yaw(q)).move(tip[0], tip[1] - 0.2, tip[2])
        (dead if is_dead else heads).append(hd)
        claim(base[0], base[2], 1.2)
        if not is_dead:
            pc = P1[0] - b1[0] * sg * 1.5
            lamp(pc[0], pc[2], 0.32, head=9.0, radius=16.5, color=SODIUM_C)
    put(mf.concat(posts), dark_m, None)
    put(mf.concat(dead), dark_m, None, shadows=False)
    put(mf.concat(heads), sodium, None, shadows=False, lit=False)


# =============================================================================================== scenery: parts
R7 = np.random.default_rng(707)
DARKGLASS = np.array(INK) * 1.35
TYRE = np.array(INK) * 0.85
UP = np.array([0.0, 1.0, 0.0])
MAST = (112.0, 118.0)          # the High Mast stands in the eye of the north-east loop
TANK = (-112.0, -100.0)        # the Skull Tank in the eye of the south-west loop
SCREEN = (168.0, -214.0)       # the dead drive-in, south-east
CAMP_C = (-30.0, -30.0)        # the camp under the hole in the 56 m flyover
MAST_H, MAST_DECKS = 118.0, (38.0, 74.0, 106.0)
TANK_Y, TANK_R, TANK_H = 27.0, 10.0, 11.0
_o = unit((-0.62, 0.0, 0.78))
LOTS += [(-150.0, 150.0, 46.0, 48.0, math.sin(math.radians(8.0)), math.cos(math.radians(8.0)), "asphalt"),     # bus graveyard
         (196.0, 92.0, 29.0, 38.0, 0.0, 1.0, "asphalt"),                                                        # scrapyard
         (SCREEN[0] + _o[0] * 42.0, SCREEN[1] + _o[2] * 42.0, 30.0, 35.0, float(_o[0]), float(_o[2]), "asphalt"),  # drive-in
         (-196.0, -66.0, 56.0, 32.0, 1.0, 0.0, "slab")]                                                         # container yard
SPOKES = [(22.5, 130.0), (112.5, 160.0), (202.5, 96.0), (292.5, 130.0)]     # (bearing, inner radius): service roads off the ring
SPOKE_HW, SPOKE_OUT = 4.5, 452.0


def pick(cols):
    return np.array(cols[int(R7.integers(len(cols)))], float)


def heading(yaw):
    a = math.radians(yaw)
    return np.array([math.sin(a), 0.0, math.cos(a)])


def mat_at(pos, fwd, up=UP):
    """Placement: local +z along fwd, +y towards up (made square to fwd), origin at pos."""
    f = unit(fwd); r = unit(np.cross(np.asarray(up, float), f)); u = np.cross(f, r)
    Mx = np.eye(4); Mx[:3, 0] = r; Mx[:3, 1] = u; Mx[:3, 2] = f; Mx[:3, 3] = np.asarray(pos, float)
    return Mx


def gmat(x, z, yaw, lift=0.0, tilt=None):
    """On the ground at (x, z), nose towards yaw; tilt = an up vector for something lying askew."""
    return mat_at((x, float(ground_y(x, z)) + lift, z), heading(yaw), UP if tilt is None else tilt)


def wreck(kind, col, burnt=False):
    """A dead vehicle in local space (+z forward, wheels on y = 0): (solid box parts, loose parts)."""
    col = np.array(SOOT) * R7.uniform(0.8, 1.15) if burnt else np.asarray(col, float)
    glass = TYRE if burnt else DARKGLASS
    if kind == "car":
        W, L = 1.86, 4.4
        solid = [colored(mf.box(W, 0.68, L).move(0, 0.30, 0), col),
                 colored(mf.box(W - 0.24, 0.56, L * 0.46).move(0, 0.98, -0.25), glass)]
        loose = [colored(mf.box(W - 0.2, 0.07, L * 0.44).move(0, 1.54, -0.25), col)]
        axles = (L * 0.31, -L * 0.31)
    elif kind == "van":
        W, L = 2.05, 5.3
        solid = [colored(mf.box(W, 1.85, L).move(0, 0.36, 0), col)]
        loose = [colored(mf.box(W + 0.05, 0.6, 1.3).move(0, 1.45, L / 2 - 0.9), glass)]
        axles = (L * 0.32, -L * 0.30)
    elif kind == "bus":
        W, L = 2.6, 11.6
        solid = [colored(mf.box(W, 2.75, L).move(0, 0.42, 0), col)]
        loose = [colored(mf.box(W + 0.06, 0.85, L - 0.9).move(0, 1.78, 0), glass),
                 colored(mf.box(W + 0.04, 0.3, L - 0.3).move(0, 0.95, 0), np.array(BONE) * 0.9)]
        axles = (L * 0.33, -L * 0.30)
    else:                                                     # box truck
        W, L = 2.5, 8.4
        solid = [colored(mf.box(W, 2.7, L - 2.6).move(0, 0.95, -1.3), col),
                 colored(mf.box(W - 0.1, 2.2, 2.3).move(0, 0.5, L / 2 - 1.15), pick(CAR_COLS))]
        loose = [colored(mf.box(W - 0.06, 0.7, 0.3).move(0, 1.75, L / 2 - 0.12), glass)]
        axles = (L * 0.34, -L * 0.18, -L * 0.36)
    for zz in axles:
        loose.append(colored(mf.box(W + 0.08, 0.66, 0.7).move(0, 0.0, zz), TYRE))
    return mf.concat(solid), mf.concat(loose)


VEH = {"car": (1.86, 4.4, 0.72, 0.60), "van": (2.05, 5.3, 1.00, 0.80), "bus": (2.6, 11.6, 1.05, 0.95), "truck": (2.5, 8.4, 1.30, 0.90)}
R8 = np.random.default_rng(808)        # lights and the jam draw from their own stream, so the older layout does not move


def car_lights(kind, Mx):
    """Lights somebody left on: two red tail lights and two pale headlights (unlit quads)."""
    W, L, yt, yh = VEH[kind]
    X_, Y_, Z_ = np.array([1.0, 0.0, 0.0]), np.array([0.0, 1.0, 0.0]), np.array([0.0, 0.0, 1.0])
    for sx in (-1.0, 1.0):
        c = np.array([sx * (W / 2 - 0.38), yt, -L / 2 - 0.04])
        put(face([c - X_ * 0.25 - Y_ * 0.10, c + X_ * 0.25 - Y_ * 0.10, c + X_ * 0.25 + Y_ * 0.10, c - X_ * 0.25 + Y_ * 0.10], -Z_).transform(Mx),
            tail_m, None, shadows=False, lit=False)
        c = np.array([sx * (W / 2 - 0.40), yh, L / 2 + 0.04])
        put(face([c - X_ * 0.20 - Y_ * 0.12, c + X_ * 0.20 - Y_ * 0.12, c + X_ * 0.20 + Y_ * 0.12, c - X_ * 0.20 + Y_ * 0.12], Z_).transform(Mx),
            head_m, None, shadows=False, lit=False)


def drop(kind, Mx, col=None, burnt=None, on_ground=True, lights=0.4):
    burnt = (R7.random() < 0.2) if burnt is None else burnt
    a, b_ = wreck(kind, pick(CAR_COLS) if col is None else col, burnt)
    put(grime(a.transform(Mx), 0.9, ground=on_ground), steel, "box")
    put(b_.transform(Mx), steel, None, shadows=False)
    if not burnt and kind in VEH and R8.random() < lights:
        car_lights(kind, Mx)


def container(Mx, col=None, long_=None):
    L = (12.2 if R7.random() < 0.45 else 6.06) if long_ is None else (12.2 if long_ else 6.06)
    m = colored(mf.box(2.44, 2.6, L), pick([OXBLOOD, TEAL, MUSTARD, BONE, RUST, (0.22, 0.30, 0.46)]) if col is None else col)
    put(grime(m.transform(Mx), 0.8, ground=False), scrap, "box")
    return L


def post_lamp(x, z, h=11.0, color=SODIUM_C, mat=None, radius=17.0, arm=2.6, yaw=0.0, base=None, strength=1.0):
    """A yard lamp on the ground: post, arm, glowing head, and its pool on the nearest ground vertices."""
    gy = float(ground_y(x, z)) if base is None else base
    f = heading(yaw)
    tip = np.array([x, gy + h, z]) + f * arm
    put(mf.concat([mf.cylinder(0.2, h, 6, caps=False).move(x, gy, z), mf.beam((x, gy + h - 0.3, z), tip, 0.16)]), dark_m, None)
    put(mf.box(1.5, 0.26, 0.62).rotate(y=yaw).move(tip[0], tip[1] - 0.22, tip[2]), mat or sodium, None, shadows=False, lit=False)
    px, pz = (tip[0], tip[2]) if base is not None else snap_ground(tip[0], tip[2])
    lamp(px, pz, gy, head=h, radius=radius, color=color, strength=strength)
    claim(x, z, 0.9)


def bulbs(p0, p1, sag=1.6, step=1.9, mat=None, pool=True, color=PINK_C):
    """A string of bare bulbs between two points, and the pool it throws on the ground."""
    p0 = np.asarray(p0, float); p1 = np.asarray(p1, float)
    n_ = max(3, int(np.linalg.norm(p1 - p0) / step))
    out, wire = [], []
    prev = p0
    for i in range(1, n_ + 1):
        t = i / (n_ + 1.0)
        q = p0 + (p1 - p0) * t - UP * sag * 4 * t * (1 - t)
        out.append(mf.box(0.34, 0.34, 0.34).move(q[0], q[1] - 0.36, q[2]))
        if i % 3 == 0 or i == n_:
            wire.append(mf.beam(prev, q, 0.05)); prev = q
    wire.append(mf.beam(prev, p1, 0.05))
    put(mf.concat(out), mat or pink, None, shadows=False, lit=False)
    put(mf.concat(wire), dark_m, None, shadows=False)
    if pool:
        for t in (0.25, 0.75) if np.linalg.norm(p1 - p0) > 22 else (0.5,):
            q = p0 + (p1 - p0) * t
            gx, gz = snap_ground(q[0], q[2])
            lamp(gx, gz, float(ground_y(gx, gz)), head=max(4.0, q[1] - float(ground_y(gx, gz))), radius=11.0, color=color, strength=0.3)


def banner(p0, p1, drop_=5.0, cols=None):
    """Colour-block cloth hung from a line p0-p1 (no lettering anywhere on this map)."""
    p0 = np.asarray(p0, float); p1 = np.asarray(p1, float)
    cols = cols or [pick([OXBLOOD, TEAL, MUSTARD, BONE]) for _ in range(3)]
    parts = []
    y_ = 0.0
    for k, c in enumerate(cols):
        h_ = drop_ * (0.5, 0.18, 0.32)[k % 3]
        a, b_ = p0 - UP * y_, p1 - UP * y_
        sway = np.cross(unit(p1 - p0), UP) * 0.25 * (k + 1)
        q = mf.quad(a - UP * h_ + sway, b_ - UP * h_ + sway, b_, a)
        parts.append(colored(q, c)); y_ += h_; p0 = p0 + sway; p1 = p1 + sway
    put(mf.concat(parts), canvas, None, shadows=False)


def tent(x, z, yaw, w=3.2, L=4.4, h=2.3, col=None):
    """Ridge tent: two cloth slopes and two gable triangles."""
    f = heading(yaw); r = np.cross(UP, f); gy = float(ground_y(x, z)); c = np.array([x, gy, z])
    a0, a1 = c - f * L / 2 - r * w / 2, c - f * L / 2 + r * w / 2
    b0, b1 = c + f * L / 2 - r * w / 2, c + f * L / 2 + r * w / 2
    t0, t1 = c - f * L / 2 + UP * h, c + f * L / 2 + UP * h
    m = mf.concat([mf.quad(a0, b0, t1, t0), mf.quad(b1, a1, t0, t1), face([a1, a0, t0], -f), face([b0, b1, t1], f)])
    put(colored(m, pick([BONE, MUSTARD, TEAL, OXBLOOD, (0.55, 0.57, 0.50)]) if col is None else col), canvas, "mesh")
    claim(x, z, max(w, L) * 0.6)


def t_wall(x, z, yaw, n_=3, h=3.4, glyphs=True):
    """A row of concrete blast-wall slabs: cover, and something flat to spray on."""
    f = heading(yaw); r = np.cross(UP, f)
    for k in range(n_):
        c = np.array([x, 0, z]) + r * (k - (n_ - 1) / 2.0) * 2.5
        gy = float(ground_y(c[0], c[2]))
        lean = R7.normal(0, 2.0)
        put(grime(colored(mf.box(2.4, h, 0.42).rotate(x=lean).rotate(y=yaw).move(c[0], gy - 0.1, c[2]), CONC_BASE * R7.uniform(0.82, 1.0)), 1.0), conc, "box")
        if glyphs and R7.random() < 0.8:
            sd = 1.0 if R7.random() < 0.5 else -1.0
            decal((c[0], gy + h * 0.55, c[2]) + f * sd * 0.22, f * sd, R7.uniform(1.9, 2.5), int(R7.integers(0, 16)), spin=R7.normal(0, 8), off=0.05)
    claim(x, z, n_ * 1.4)


def barrel_fire(x, z, base=None, light=True):
    gy = float(ground_y(x, z)) if base is None else base
    put(colored(mf.cylinder(0.42, 1.05, 8, caps=False).move(x, gy, z), np.array(RUST) * 0.9), scrap, "mesh")
    put(mf.concat([mf.cylinder(0.37, 0.05, 8, caps=True).move(x, gy + 0.97, z),
                   mf.cylinder(0.17, 0.46, 5, caps=True, r_top=0.03).move(x - 0.12, gy + 0.98, z + 0.06),
                   mf.cylinder(0.12, 0.30, 5, caps=True, r_top=0.02).move(x + 0.17, gy + 0.98, z - 0.10)]), sodium, None, shadows=False, lit=False)
    if light:
        s.light((x, gy + 1.9, z), color="#ff8a3c", intensity=7.5, range=10.0)
    px, pz = (x, z) if base is not None else snap_ground(x, z)
    lamp(px, pz, gy, head=5.0, radius=15.0, color=FIRE_C, strength=1.0)
    claim(x, z, 1.4)


def window_grid(c, out, w, h, col_step=7.5, row_step=6.5, frac=0.2, y0=8.0):
    """Lit windows on one face of a block (centre c on the ground line, outward normal out)."""
    r = np.cross(UP, out)
    quads = {0: [], 1: [], 2: []}
    for u in np.arange(-w / 2 + 4.5, w / 2 - 3.0, col_step):
        for v in np.arange(y0, h - 4.0, row_step):
            if R7.random() < frac:
                p = np.asarray(c, float) + r * u + UP * v + out * 0.12
                k = 0 if R7.random() < 0.78 else (1 if R7.random() < 0.6 else 2)
                quads[k].append(face([p - r * 1.7, p + r * 1.7, p + r * 1.7 + UP * 2.6, p - r * 1.7 + UP * 2.6], out))
    for k, mt in ((0, amber), (1, cyan), (2, pink)):
        if quads[k]:
            put(mf.concat(quads[k]), mt, None, shadows=False, lit=False)


# =============================================================================================== the edge: tower blocks
def build_edge():
    """A wall of dead tower blocks round the square, the freeways running on into them; a few windows still lit."""
    blocks = []
    for side in range(4):                                     # 0 north, 1 east, 2 south, 3 west
        t = -590.0
        while t < 590.0:
            w = R7.uniform(34, 58); dp = R7.uniform(30, 46); h = R7.uniform(42, 120) * (1.25 if abs(t) > 300 else 1.0)
            dist = R7.uniform(426, 452) + dp / 2
            tc = t + w / 2
            x, z = [(tc, dist), (dist, -tc), (-tc, -dist), (-dist, tc)][side]
            out = [np.array([0, 0, -1.0]), np.array([-1.0, 0, 0]), np.array([0, 0, 1.0]), np.array([1.0, 0, 0])][side]
            t += w + R7.uniform(5, 16)
            if abs(tc) < 44 + w / 2:                            # the mainline's slot
                continue
            _, off = canal_coords(x, z)
            if abs(off) < CANAL_HW + 16 + w / 2:
                continue
            gy = float(ground_y(x, z))
            col = np.array([0.42, 0.40, 0.44]) * R7.uniform(0.75, 1.15)
            b_ = mf.box(w if side % 2 == 0 else dp, h, dp if side % 2 == 0 else w).move(x, gy - 0.5, z)
            blocks.append(colored(b_, col))
            if R7.random() < 0.6:
                blocks.append(colored(mf.box(9, R7.uniform(4, 9), 8).move(x + R7.uniform(-8, 8), gy + h - 0.5, z + R7.uniform(-6, 6)), col * 0.8))
            window_grid(np.array([x, gy, z]) + out * dp / 2, out, w, h, frac=R7.uniform(0.08, 0.24))
            if h > 105:
                put(mf.box(1.2, 1.2, 1.2).move(x, gy + h + 4, z), pink, None, shadows=False, lit=False)
    # the freeways run on into parking-structure blocks; a dark mouth swallows each deck
    for k, (d, y_) in enumerate(((EW, Y_EW), (NS, Y_NS))):
        for sg in (-1.0, 1.0):
            c = np.array([sg * 500.0, 0, 0.0]) if d is EW else np.array([0.0, 0, sg * 500.0])
            out = -c / 500.0
            wx, wz = (62.0, 74.0) if d is EW else (74.0, 62.0)
            h = y_ + 46.0 + 12.0 * k
            blocks.append(colored(mf.box(wx, h, wz).move(c[0], -0.5, c[2]), np.array([0.40, 0.39, 0.42])))
            r = np.cross(UP, out); m = c + out * 31.2 + UP * (y_ - 0.4)
            put(face([m - r * 15.5, m + r * 15.5, m + r * 15.5 + UP * 9.5, m - r * 15.5 + UP * 9.5], out), dark_m, None, shadows=False, lit=False)
            for lv in range(3):                               # lit parking decks above the mouth
                q = c + out * 31.15 + UP * (y_ + 14.0 + lv * 9.0)
                put(face([q - r * 28, q + r * 28, q + r * 28 + UP * 1.5, q - r * 28 + UP * 1.5], out), sodium if lv % 2 == 0 else amber, None, shadows=False, lit=False)
    put(grime(mf.concat(blocks), 0.7), conc, "box", shadows=False)
    # barricades where the play square ends: buses nose to tail across each mainline, beacons on top
    for d, y_ in ((EW, Y_EW), (NS, Y_NS)):
        for s_ in (EXT - 394.0, EXT + 394.0):
            for sd, yaw_ in ((-6.4, 82.0), (6.6, 96.0)):
                drop("bus", deck_matrix(d, s_ + R7.uniform(-1, 1), sd, 0.02, yaw_), col=pick([OXBLOOD, TEAL, MUSTARD, BONE]), burnt=False, on_ground=False)
                p = d.point(s_, sd, 3.3)
                put(mf.box(0.5, 0.9, 0.5).move(*p), pink, None, shadows=False, lit=False)
            c = d.point(s_, 0.0, 0.0)
            lamp(c[0], c[2], c[1], head=5.0, radius=16.0, color=PINK_C, strength=0.6)


# =============================================================================================== the High Mast
def build_mast():
    """A 118 m lighting mast: a fat riveted tube, three ring decks to land on, a crown of floodlights that lights the
    whole north-east lot amber."""
    x, z = MAST
    gy = float(ground_y(x, z))
    put(grime(colored(mf.cylinder(6.5, 5.0, 10, caps=True).move(x, gy - 0.4, z), CONC_BASE * 0.92), 1.0), conc, "mesh")
    shaft = mf.cylinder(2.6, MAST_H - 4.0, 10, caps=True, r_top=1.5).move(x, gy + 4.4, z)
    band = (np.floor(shaft.P[:, 1] / 9.0) % 2)[:, None]
    shaft.C[:, :3] = (np.array(BONE) * 0.95 * (1 - band) + np.array(OXBLOOD) * 1.05 * band).astype(np.float32)
    put(grime(shaft, 0.8, ground=False), steel, "mesh")
    rails, decks, glow, struts = [], [], [], []
    for k, y_ in enumerate(MAST_DECKS):
        r_o = 9.5 - k * 0.8
        yy = gy + y_
        decks.append(mf.cylinder(r_o, 0.5, 10, caps=True).move(x, yy - 0.5, z))
        for a_ in np.arange(0, 360, 36.0):
            o = heading(a_ + 18.0); o2 = heading(a_ + 54.0)
            p0 = np.array([x, yy, z]) + o * (r_o - 0.25); p1 = np.array([x, yy, z]) + o2 * (r_o - 0.25)
            if int(a_ / 36) % 5 != k:                           # one bay open on each deck: the way on and off
                rails.append(mf.beam(p0 + UP * 1.05, p1 + UP * 1.05, 0.14))
                rails.append(mf.beam(p0, p0 + UP * 1.05, 0.14))
            if int(a_ / 36) % 2 == 0:
                struts.append(mf.beam(np.array([x, yy - 0.3, z]) + o * (r_o - 1.0), np.array([x, yy - 6.5, z]) + o * 2.3, 0.3))
        glow.append(mf.pipe(r_o + 0.12, r_o - 0.1, 0.22, 20).move(x, yy - 0.42, z))
        lamp(x, z, yy, head=6.0, radius=r_o * 1.9, color=AMBER_C, strength=1.0)
        claim(x, z, 12.0)
    put(colored(mf.concat(decks), np.array(BONE) * 0.9), steel, "mesh")
    put(mf.concat(rails + struts), dark_m, None)
    put(mf.concat(glow), amber, None, shadows=False, lit=False)
    # the crown: a ring of floodlight boxes, most still burning
    top = gy + MAST_H
    heads, deadh = [], []
    for a_ in np.arange(0, 360, 30.0):
        o = heading(a_)
        hd = mf.box(2.6, 1.5, 0.7).rotate(x=-24).rotate(y=a_).move(x + o[0] * 5.2, top - 2.4, z + o[2] * 5.2)
        (deadh if int(a_ / 30) in (3, 8) else heads).append(hd)
    put(mf.concat(heads), amber, None, shadows=False, lit=False)
    put(mf.concat(deadh), dark_m, None, shadows=False)
    put(mf.pipe(5.6, 4.6, 0.5, 12).move(x, top - 3.0, z), dark_m, None)
    put(mf.box(0.9, 2.2, 0.9).move(x, top + 0.4, z), pink, None, shadows=False, lit=False)
    for k, a_ in enumerate((20.0, 110.0, 200.0, 290.0)):
        o = heading(a_)
        px_, pz_ = x + o[0] * 24.0, z + o[2] * 24.0
        put(mf.cylinder(0.22, 12.5, 6, caps=False).move(px_, gy, pz_), dark_m, None)
        bulbs((px_, gy + 12.3, pz_), (x + o[0] * 2.4, gy + 15.0, z + o[2] * 2.4), sag=2.2, mat=volt, pool=False)
        claim(px_, pz_, 1.0)
        t_wall(x + heading(a_ + 45.0)[0] * 19.0, z + heading(a_ + 45.0)[2] * 19.0, a_ + 45.0, n_=3)
        if k % 2 == 0:
            cyaw = a_ + 100.0
            cx_, cz_ = x + heading(a_ - 28.0)[0] * 30.0, z + heading(a_ - 28.0)[2] * 30.0
            container(gmat(cx_, cz_, cyaw), long_=True); claim(cx_, cz_, 6.8)
    for rx in (-30.0, 0.0, 30.0):                               # its light on the lot: one broad amber pool
        for rz in (-30.0, 0.0, 30.0):
            if math.hypot(rx, rz) < 44:
                px, pz = snap_ground(x + rx, z + rz)
                lamp(px, pz, float(ground_y(px, pz)), head=30.0, radius=30.0, color=AMBER_C, strength=0.5)


# =============================================================================================== the Skull Tank
def build_tank():
    """An eight-sided water tank on four legs; a skull three storeys high sprayed on two faces; a catwalk round it."""
    x, z = TANK
    gy = float(ground_y(x, z))
    legs = []
    for a_ in (45.0, 135.0, 225.0, 315.0):
        o = heading(a_)
        p0 = np.array([x, gy - 0.4, z]) + o * 11.0; p1 = np.array([x, gy + TANK_Y, z]) + o * 7.4
        legs.append(mf.beam(p0, p1, 0.9))
        put(colored(mf.box(2.6, 0.9, 2.6).move(p0[0], gy - 0.3, p0[2]), CONC_BASE * 0.9), conc, "box", shadows=False)
        claim(p0[0], p0[2], 2.4)
        o2 = heading(a_ + 90.0)
        q0 = np.array([x, gy, z]) + o2 * 11.0; q1 = np.array([x, gy + TANK_Y, z]) + o2 * 7.4
        for f0, f1 in ((0.12, 0.5), (0.5, 0.9)):
            legs.append(mf.beam(p0 + (p1 - p0) * f0, q0 + (q1 - q0) * f1, 0.34))
            legs.append(mf.beam(q0 + (q1 - q0) * f0, p0 + (p1 - p0) * f1, 0.34))
    put(colored(mf.concat(legs), np.array(RUST) * 1.1), steel, "mesh")
    tank = mf.cylinder(TANK_R, TANK_H, 8, caps=True).rotate(y=22.5).move(x, gy + TANK_Y, z)
    put(grime(colored(tank, np.array(BONE) * 0.98), 1.1, ground=False), steel, "mesh")
    put(colored(mf.cone(TANK_R + 0.6, 2.4, 8).rotate(y=22.5).move(x, gy + TANK_Y + TANK_H, z), np.array(OXBLOOD) * 1.05), steel, "mesh")
    put(colored(mf.pipe(TANK_R + 2.4, TANK_R - 0.2, 0.3, 8).rotate(y=22.5).move(x, gy + TANK_Y - 0.3, z), np.array(BONE) * 0.8), steel, "mesh")
    rails = []
    ap = (TANK_R + 2.2)
    for k in range(8):
        o = heading(k * 45.0 + 22.5); o2 = heading(k * 45.0 + 67.5)
        p0 = np.array([x, gy + TANK_Y, z]) + o * ap; p1 = np.array([x, gy + TANK_Y, z]) + o2 * ap
        if k != 2:
            rails.append(mf.beam(p0 + UP * 1.05, p1 + UP * 1.05, 0.13))
        rails.append(mf.beam(p0, p0 + UP * 1.05, 0.13))
    put(mf.concat(rails), dark_m, None)
    apo = TANK_R * math.cos(math.radians(22.5))
    for a_, g in ((0.0, 0), (180.0, 0), (90.0, 2), (270.0, 4)):
        o = heading(a_)
        decal(np.array([x, gy + TANK_Y + TANK_H * 0.5, z]) + o * apo, o, 7.3 if g == 0 else 5.0, g, off=0.07)
    lamp(x, z, gy + TANK_Y, head=TANK_H + 4, radius=24.0, color=PINK_C, strength=0.55)
    for a_ in (0.0, 180.0):                                     # two pink floods at its feet light the skull from below
        o = heading(a_)
        put(mf.box(1.6, 0.5, 0.8).rotate(x=-30).rotate(y=a_).move(x + o[0] * 15.5, gy + 0.1, z + o[2] * 15.5), pink, None, shadows=False, lit=False)
        px, pz = snap_ground(x + o[0] * 14.0, z + o[2] * 14.0)
        lamp(px, pz, float(ground_y(px, pz)), head=6.0, radius=11.0, color=PINK_C, strength=0.42)
    for a_ in (95.0, 265.0):
        o = heading(a_)
        post_lamp(x + o[0] * 23.0, z + o[2] * 23.0, yaw=a_ + 180.0)
    put(mf.pipe(TANK_R + 0.25, TANK_R - 0.05, 0.3, 8).rotate(y=22.5).move(x, gy + TANK_Y + TANK_H - 0.5, z), pink, None, shadows=False, lit=False)
    claim(x, z, 9.0)


# =============================================================================================== gameplay sites
# Decided before the dressing, so wrecks and camp clutter stay off spawns, pads and loot.
RACK_H = 0.62
RESERVED = []                   # (x, y, z, r): keep loose props away
PERCH = dict(bus=[], stack=[], scrap=[], screen=[], pump=[], shed=[])


def reserve(p, r=5.0):
    RESERVED.append((float(p[0]), float(p[1]), float(p[2]), float(r)))
    return p


def reserved(p, r=0.0):
    return any(math.dist(p, q[:3]) < q[3] + r for q in RESERVED)


def dk(d, s_, side=0.0, up=0.06):
    p = d.point(s_, side, up)
    return (float(p[0]), float(p[1]), float(p[2]))


WARM = (-138.0, Y_EW + 0.06, -5.0)                             # inside the knot, looking east at the moon through the stack
# between the lanes of the jam (lanes at 2.5, 6.5 and 10.5 m either side), so nobody starts behind a bus
# and four at the canopy's front edge with the jam in front of them; the other eight start behind the booths, where no
# perch in the knot sees them (the check fails a team whose twelve starts share one sightline)
_TEAM = [(-4.5, 321.0), (-8.5, 321.0), (4.5, 321.0), (8.5, 321.0), (-9.8, 345.0), (-3.2, 345.0), (3.2, 345.0), (9.8, 345.0),
         (-6.5, 350.0), (6.5, 350.0), (-2.6, 350.5), (2.6, 350.5)]
TEAM1 = [(x_, Y_NS + 0.06, z_) for x_, z_ in _TEAM]
TEAM2 = [(-x_, Y_NS + 0.06, -z_) for x_, z_ in _TEAM]
G3, G5, G4, G6 = F_SW.gaps[0], F_WN.gaps[0], F_NE.gaps[0], C_NE.gaps[0]
_ma = math.radians(250.0)
FFA_MAST = ((MAST[0] + 6.3 * math.sin(_ma), MAST_DECKS[1] + 0.06, MAST[1] + 6.3 * math.cos(_ma)), 231)     # the lookout: the whole knot from 74 m
FFA = [
    ((-300.0, Y_EW + 0.06, 6.0), 90), ((300.0, Y_EW + 0.06, -6.0), 270), ((-58.0, 0.06, -54.0), 45), ((6.0, Y_NS + 0.06, 300.0), 180),
    FFA_MAST, (dk(F_SW, G3["s0"] - 14.0), F_SW.yaw(G3["s0"] - 14.0)),
    (dk(F_ES, FLY_L1 + FLY_LA * 0.35), F_ES.yaw(FLY_L1 + FLY_LA * 0.35)), (dk(F_NE, FLY_L1 + 40.0), F_NE.yaw(FLY_L1 + 40.0)),
    ((-6.0, Y_NS + 0.06, -290.0), 0), (dk(F_WN, G5["s0"] - 15.0), F_WN.yaw(G5["s0"] - 15.0)), ((TANK[0] + 18.0, 0.06, TANK[1] + 20.0), 222),
    ((SCREEN[0] - 40.0, 0.06, SCREEN[1] + 52.0), 143), ((-150.0, 0.06, 118.0), 300), ((176.0, 0.06, 96.0), 250),
    (dk(C_SE, 100.0), C_SE.yaw(100.0)), (dk(C_NW, 100.0), C_NW.yaw(100.0)), (dk(C_SW, 96.0), C_SW.yaw(96.0)),
    ((-208.0, 0.06, -74.0), 60), ((0.0, 0.38, RING_R), 90), ((0.0, 0.38, -RING_R), 270),
    (dk(F_WN, G5["s1"] + 60.0), F_WN.yaw(G5["s1"] + 60.0) + 180), (dk(F_SW, G3["s1"] + 70.0), F_SW.yaw(G3["s1"] + 70.0) + 180),
    ((130.0, Y_EW + 0.06, 6.0), 270), ((-6.0, Y_NS + 0.06, 96.0), 180),
]
FFA = [(((q[0], float(ground_y(q[0], q[2])) + 0.06, q[2]) if abs(q[1] - 0.06) < 1e-6 else q), yw) for q, yw in FFA]     # on the raised lots
for _p in [WARM] + TEAM1 + TEAM2 + [q for q, _ in FFA]:
    reserve(_p, 5.5)
    if _p[1] < 2.0:
        claim(_p[0], _p[2], 4.5)
CATAPULT = (CAMP_C[0] + 10.0, CAMP_C[1] + 8.0)
claim(CATAPULT[0], CATAPULT[1], 4.6)
DECK_LOOT = []
for _d in DECKS:                                                # something to grab at every lip
    for _g in _d.gaps:
        for _s, _sign, _h in ((_g["s0"], 1.0, "s0"), (_g["s1"], -1.0, "s1")):
            if _g.get("hinge") != _h:
                DECK_LOOT += [dk(_d, _s - _sign * 15.0, _sd) for _sd in ((-9.5, 9.5) if _d.kind == "main" else (0.0,))]
for _d, _ss in ((EW, (EXT - 318, EXT - 120, EXT + 60, EXT + 150, EXT + 318)), (NS, (EXT - 318, EXT - 170, EXT - 40, EXT + 80, EXT + 318))):
    DECK_LOOT += [dk(_d, _q, 8.0 if _i % 2 else -8.0) for _i, _q in enumerate(_ss)]
for _d in (F_SW, F_NE, F_WN, F_ES):
    DECK_LOOT += [dk(_d, _q, -1.5) for _q in (70.0, FLY_L1 + 30.0, _d.length - 150.0, _d.length - 60.0) if not _d.in_gap(_q, 12.0)]
DECK_LOOT += [dk(F_ES, FLY_L1 + FLY_LA * 0.5, 2.0), dk(F_ES, FLY_L1 + FLY_LA * 0.5 + 6.0, -2.0), dk(F_ES, FLY_L1 + FLY_LA * 0.5 - 6.0, -2.0),
              dk(F_SW, G3["s1"] + 80.0, 1.5), dk(C_NE, 120.0, 1.5)]
for _d in (C_SE, C_SW, C_NW):
    DECK_LOOT += [dk(_d, 70.0, 1.5), dk(_d, 130.0, -1.5)]
DECK_LOOT += [dk(_fd, _fd.length * 0.5, 2.0) for _fd in (FALL_G1, FALL_G2, FALL_G6)]
GROUND_LOOT = [(SCREEN[0] - 22.0, 0.06, SCREEN[1] + 28.0), (SCREEN[0] - 30.0, 0.06, SCREEN[1] + 40.0), (SCREEN[0] - 14.0, 0.06, SCREEN[1] + 44.0),
               (10.0, 0.38, RING_R), (-10.0, 0.38, -RING_R)]
GROUND_LOOT += [(RING_R * math.sin(_a), 0.38, RING_R * math.cos(_a)) for _a in np.radians(np.arange(22.5, 360, 45.0))]
STATIONS = [(CAMP_C[0] + 5.0, 0.0, CAMP_C[1] - 16.5), (MAST[0] - 9.5, 0.0, MAST[1] - 14.5), (TANK[0] - 2.0, 0.0, TANK[1] + 15.0),
            (-300.0, Y_EW, 9.5), (300.0, Y_EW, -9.5), (-9.5, Y_NS, 300.0), (9.5, Y_NS, -300.0), dk(F_ES, FLY_L1 + FLY_LA * 0.5 + 14.0, 0.0, 0.10),
            (SCREEN[0] - 30.0, 0.0, SCREEN[1] + 22.0), (-150.0, 0.0, 128.0)]
GROUND_LOOT = [((q[0], float(ground_y(q[0], q[2])) + 0.06, q[2]) if abs(q[1] - 0.06) < 1e-6 else q) for q in GROUND_LOOT]
STATIONS = [((q[0], float(ground_y(q[0], q[2])), q[2]) if q[1] == 0.0 else q) for q in STATIONS]
for _p in DECK_LOOT + GROUND_LOOT + STATIONS:
    reserve(_p, 3.2)
    if _p[1] < 2.0:
        claim(_p[0], _p[2], 2.6)
PLAZA_Z = 335.5                                                 # toll plazas over the team starts (canopy z 318-353)
for _sg in (-1.0, 1.0):
    for _x in (-8.25, -4.75, 4.75, 8.25):
        reserve((_x, Y_NS, _sg * 338.5), 3.4)
CAMP_RACKS = [(CAMP_C[0] + 9.0 * math.sin(a_), CAMP_C[1] + 9.0 * math.cos(a_)) for a_ in np.radians(np.arange(20, 379, 360.0 / 7))]
MAST_RACKS = [(MAST[0] + 10.0 * math.sin(a_), MAST[1] + 10.0 * math.cos(a_)) for a_ in np.radians(np.arange(0, 359, 40.0))]
TANK_RACKS = [(TANK[0] + 5.2 * math.sin(a_), TANK[1] + 5.2 * math.cos(a_)) for a_ in np.radians(np.arange(30, 390, 72.0))] + \
             [(TANK[0] + 8.6 * math.sin(a_), TANK[1] + 8.6 * math.cos(a_)) for a_ in np.radians((0.0, 120.0, 240.0))]
for _x, _z in CAMP_RACKS + MAST_RACKS + TANK_RACKS:
    claim(_x, _z, 2.4)
# lip pads: (deck, s from, s to, side from, apex above the higher end, name)
LIP_PADS = [
    (EW, EXT - 243.0, EXT - 164.0, 6.0, 22.0, "g1-east"), (EW, EXT - 169.0, EXT - 247.0, -6.0, 22.0, "g1-west"),
    (NS, EXT + 227.0, EXT + 141.0, -6.0, 23.0, "g2-south"), (NS, EXT + 143.0, EXT + 229.0, 6.0, 23.0, "g2-north"),
    (F_SW, G3["s0"] - 6.0, G3["s1"] + 9.0, -2.6, 28.0, "g3-over-camp"), (F_SW, G3["s1"] + 6.0, G3["s0"] - 9.0, 2.6, 28.0, "g3-back"),
    (F_WN, G5["s0"] - 6.0, G5["s1"] + 9.0, -2.6, 24.0, "g5-top"), (F_WN, G5["s1"] + 6.0, G5["s0"] - 9.0, 2.6, 24.0, "g5-back"),
    (F_NE, G4["s0"] - 6.0, G4["s1"] + 9.0, -2.6, 15.0, "g4-down"), (F_NE, G4["s1"] + 6.0, G4["s0"] - 9.0, 2.6, 14.0, "g4-up"),
    (C_NE, G6["s1"] + 6.0, G6["s0"] - 8.0, 0.0, 14.0, "g6-back"),
]
for (_d, _a, _b, _sd, _, _) in LIP_PADS:
    reserve(dk(_d, _a, _sd), 5.0); reserve(dk(_d, _b, _sd), 6.0)
    reserve(dk(_d, _a - math.copysign(8.0, _b - _a), _sd), 5.0)


# =============================================================================================== the camp, the yards
def scatter(n_, cx, cz, r0, r1, rad, tries=400, need_dirt=False, clear=None):
    """Free spots in a ring round (cx, cz): off the piers, the canal, the reserved sites and each other."""
    out = []
    for _ in range(tries):
        if len(out) >= n_:
            break
        a_ = R7.uniform(0, 2 * math.pi); rr = math.sqrt(R7.uniform(r0 * r0, r1 * r1))
        x, z = cx + rr * math.sin(a_), cz + rr * math.cos(a_)
        _, off = canal_coords(x, z)
        if abs(off) < CANAL_HW + rad + 2 or not is_free(x, z, rad) or reserved((x, 0.0, z), rad):
            continue
        if abs(math.hypot(x, z) - RING_R) < RING_HW + rad + 2 or (need_dirt and not dirt_at(x, z)):
            continue
        if clear is not None and float(deck_clear([x], [z])[0]) < clear:
            continue
        claim(x, z, rad)
        out.append((x, z))
    return out


def rack(x, z, base=None):
    gy = float(ground_y(x, z)) if base is None else base
    yaw = float(R7.choice([0.0, 90.0]) + R7.normal(0, 7.0))
    put(colored(mf.box(2.3, RACK_H - 0.12, 1.3).rotate(y=yaw).move(x, gy - 0.03, z), np.array(INK) * 1.6), steel, "box")
    put(colored(mf.box(2.4, 0.07, 1.4).rotate(y=yaw).move(x, gy + RACK_H - 0.07, z), np.array(BONE) * 1.9), steel, "box", shadows=False)
    put(mf.box(2.48, 0.05, 1.48).rotate(y=yaw).move(x, gy + RACK_H - 0.14, z), volt, None, shadows=False, lit=False)
    return (x, gy + RACK_H + 0.04, z)


def rubble(cx, cz, n_, r1, r0=6.0):
    for (x, z) in scatter(n_, cx, cz, r0, r1, 3.6):
        w, d_, t = R7.uniform(3.5, 8.5), R7.uniform(2.6, 5.5), R7.uniform(0.7, 1.3)
        m = mf.box(w, t, d_).rotate(x=R7.uniform(-24, 24), z=R7.uniform(-20, 20)).rotate(y=R7.uniform(0, 360)).move(x, float(ground_y(x, z)) - 0.25, z)
        up_face = m.N[:, 1] > 0.6
        m.C[:, :3] = np.where(up_face[:, None], np.array([0.42, 0.40, 0.42]), BROKEN * R7.uniform(0.85, 1.1)).astype(np.float32)
        put(grime(m, 0.8), conc, "box")
        for _ in range(int(R7.integers(0, 3))):
            a_ = R7.uniform(0, 6.28)
            put(mf.beam((x, 0.5, z), (x + 2.6 * math.sin(a_), R7.uniform(1.6, 3.2), z + 2.6 * math.cos(a_)), 0.11), dark_m, None, shadows=False)


def build_camp():
    cx, cz = CAMP_C
    for a_ in (62.0, 150.0, 205.0, 300.0):                        # sprayed walls round the tables: placed first, so nothing takes the spot
        o = heading(a_)
        t_wall(cx + o[0] * 16.0, cz + o[2] * 16.0, a_, n_=3)
    for a_, g in ((10.0, 0), (128.0, 6), (250.0, 2)):
        o = heading(a_)
        decal((cx + o[0] * 13.5, 0.0, cz + o[2] * 13.5), UP, 5.5, g, up=-o, off=0.045)
    barrel_fire(cx, cz)                                         # the fire the tables stand round
    rubble(cx, cz, 15, 30.0, 18.0)                              # what is left of the 56 m span
    rubble(-28.0, 28.0, 10, 24.0, 4.0)                          # and of the 78 m one
    for (x, z) in CAMP_RACKS:
        rack(x, z)
    for k, (x, z) in enumerate(scatter(5, 0.0, 0.0, 30.0, 92.0, 7.0)):
        drop("bus", gmat(x, z, R7.uniform(0, 360)), col=pick([OXBLOOD, TEAL, MUSTARD, BONE]), burnt=(k == 3))
        PERCH["bus"].append((x, float(ground_y(x, z)) + 3.23, z))
        decal((x, 3.2, z), UP, 2.2, int(R7.choice([0, 2, 6, 7, 9, 10])), up=(1, 0, 0), spin=R7.uniform(0, 360), off=0.04)
    for (x, z) in scatter(9, 0.0, 0.0, 24.0, 90.0, 6.8):
        yaw = R7.uniform(0, 360)
        L = container(gmat(x, z, yaw))
        f = heading(yaw); r = np.cross(UP, f)
        for sd in (-1.0, 1.0):
            if R7.random() < 0.75:
                decal(np.array([x, 1.35, z]) + r * sd * 1.22 + f * R7.uniform(-L * 0.25, L * 0.25), r * sd, 2.1, int(R7.integers(0, 12)), off=0.07, spin=R7.normal(0, 6))
        if R7.random() < 0.45:
            container(mat_at((x, 2.6, z), heading(yaw + R7.normal(0, 14))), long_=(L > 8))
            PERCH["stack"].append((x, 5.26, z))
        else:
            PERCH["stack"].append((x, 2.66, z))
    for (x, z) in scatter(10, 0.0, 0.0, 20.0, 88.0, 3.6):
        t_wall(x, z, R7.uniform(0, 360), n_=int(R7.integers(2, 5)))
    for (x, z) in scatter(16, 0.0, 0.0, 16.0, 84.0, 3.2):
        tent(x, z, R7.uniform(0, 360))
    for k, (x, z) in enumerate(scatter(8, 0.0, 0.0, 12.0, 76.0, 2.0)):
        barrel_fire(x, z, light=k < 6)
    for (x, z) in scatter(14, 0.0, 0.0, 14.0, 88.0, 3.4):
        drop("car" if R7.random() < 0.75 else "van", gmat(x, z, R7.uniform(0, 360)))
    for _ in range(16):                                         # sprayed on the plaza floor, big enough to read from the decks
        a_ = R7.uniform(0, 6.28); rr = R7.uniform(10.0, 86.0)
        decal((rr * math.sin(a_), 0.0, rr * math.cos(a_)), UP, R7.uniform(4.5, 8.5), int(R7.choice([0, 1, 2, 3, 4, 6, 7, 9, 10, 12, 14])), up=heading(R7.uniform(0, 360)), off=0.045)
    # bulb strings from pier to pier
    near = [p for p in PIERS if math.hypot(p[0], p[1]) < 96 and p[3] > 11.0]
    used, n_str = {}, 0
    order = R7.permutation(len(near))
    for i in order:
        a = near[i]
        for j in order:
            b_ = near[j]
            dd = math.hypot(a[0] - b_[0], a[1] - b_[1])
            if j <= i or not (13.0 < dd < 33.0) or used.get(i, 0) >= 2 or used.get(j, 0) >= 2 or n_str >= 26:
                continue
            h_ = min(a[3], b_[3], 9.5) - R7.uniform(0.6, 2.0)
            k3 = n_str % 5
            bulbs((a[0], h_, a[1]), (b_[0], h_, b_[1]), sag=dd * 0.07, mat=pink if k3 < 3 else (volt if k3 == 3 else cyan),
                  color=PINK_C if k3 < 3 else ((0.78, 1.0, 0.18) if k3 == 3 else CYAN_C))
            used[i] = used.get(i, 0) + 1; used[j] = used.get(j, 0) + 1; n_str += 1
    ring_p = sorted([p for p in PIERS if 9.0 < math.hypot(p[0] - cx, p[1] - cz) < 46.0 and p[3] > 11.0], key=lambda p: math.hypot(p[0] - cx, p[1] - cz))[:6]
    ring_p.sort(key=lambda p: math.atan2(p[0] - cx, p[1] - cz))
    for k in range(len(ring_p)):
        a, b_ = ring_p[k], ring_p[(k + 1) % len(ring_p)]
        bulbs((a[0], 8.6, a[1]), (b_[0], 8.6, b_[1]), sag=2.4, mat=pink, pool=False)
        bulbs((a[0], 7.4, a[1]), (cx, 11.5, cz), sag=1.2, mat=pink if k % 2 else volt, pool=False)
    put(mf.cylinder(0.16, 0.6, 6, caps=True).move(cx, 11.3, cz), dark_m, None, shadows=False)
    lamp(*snap_ground(cx + 6.0, cz + 6.0), 0.0, head=9.0, radius=15.0, color=PINK_C, strength=0.3)
    # a car on chains under the east-west deck, and cloth on the fascias over the camp
    hx, hz = -62.0, 3.5
    drop("car", mat_at((hx, 7.4, hz), heading(68.0), unit((0.12, 1.0, 0.05))), col=OXBLOOD, burnt=False, on_ground=False)
    put(mf.concat([mf.beam((hx + sx_, 8.9, hz + sz_), (hx + sx_ * 0.4, Y_EW - 2.3, hz), 0.09) for sx_, sz_ in ((1.6, 0.7), (-1.6, -0.7))]), dark_m, None, shadows=False)
    for d_, s_, sd in ((EW, EXT - 78.0, 1), (EW, EXT - 52.0, -1), (EW, EXT + 44.0, 1), (EW, EXT + 70.0, -1), (NS, EXT - 60.0, 1), (NS, EXT + 52.0, -1),
                       (NS, EXT - 84.0, -1), (EW, EXT - 100.0, -1)):
        banner(d_.point(s_, sd * (d_.hw + 0.5), 0.9), d_.point(s_ + 7.5, sd * (d_.hw + 0.5), 0.9), drop_=R7.uniform(5.0, 8.0))


def under_lights():
    """Sodium wall-packs on the piers: pools of light on the ground under every deck."""
    on, off_ = [], []
    last = None
    for k, (x, z, r, top, name) in enumerate(PIERS):
        if top < 9.0 or max(abs(x), abs(z)) > 400 or (name in ("ew", "ns") and k % 2):
            continue
        if last is not None and math.hypot(x - last[0], z - last[1]) < 14.0:
            continue
        last = (x, z)
        gy = float(ground_y(x, z))
        a_ = R7.uniform(0, 360); o = heading(a_)
        hd = mf.box(0.9, 0.4, 0.34).rotate(y=a_).move(x + o[0] * (r + 0.1), gy + min(top - 2.6, 8.4), z + o[2] * (r + 0.1))
        if R7.random() < 0.22:
            off_.append(hd)
            continue
        on.append(hd)
        px, pz = snap_ground(x + o[0] * 3.0, z + o[2] * 3.0)
        lamp(px, pz, float(ground_y(px, pz)), head=min(top - 2.0, 9.0), radius=17.0, color=SODIUM_C, strength=0.9)
    put(mf.concat(on), sodium, None, shadows=False, lit=False)
    put(mf.concat(off_), dark_m, None, shadows=False)


def build_yards():
    under_lights()
    # --- bus graveyard, north-west
    bx, bz = -150.0, 150.0
    for i in range(4):
        for j in range(4):
            if (i, j) in ((1, 2), (3, 0)):
                continue
            x, z = bx - 21 + i * 14.0 + R7.normal(0, 0.5), bz - 24 + j * 15.0 + R7.normal(0, 0.8)
            if not is_free(x, z, 6.0):
                continue
            tilt = unit((R7.normal(0, 0.03), 1.0, R7.normal(0, 0.03)))
            drop("bus", gmat(x, z, 8.0 + R7.normal(0, 4), tilt=tilt), col=pick([OXBLOOD, TEAL, MUSTARD, BONE, (0.3, 0.31, 0.34)]), burnt=R7.random() < 0.15)
            PERCH["bus"].append((x, float(ground_y(x, z)) + 3.23, z)); claim(x, z, 6.5)
    drop("bus", mat_at((bx - 7.0, 2.62, bz + 12.0), unit((0.14, 0.42, 0.9))), col=MUSTARD, burnt=False)   # one shoved up onto the next
    for (x, z, yw) in ((bx - 34, bz - 2, 90.0), (bx + 38, bz + 16, 270.0), (bx + 2, bz + 44, 180.0)):
        post_lamp(x, z, yaw=yw)
    # --- container yard, south-west
    cx0, cz0 = -196.0, -66.0
    for i in range(5):
        for j in range(3):
            x, z = cx0 - 34 + i * 17.0, cz0 - 12 + j * 13.0
            if not is_free(x, z, 7.0) or reserved((x, 0, z), 7.0):
                continue
            n_h = int(R7.choice([1, 2, 2, 3, 3]))
            for lv in range(n_h):
                container(mat_at((x + R7.normal(0, 0.15), 2.6 * lv + float(ground_y(x, z)), z + R7.normal(0, 0.15)), heading(90.0 + R7.normal(0, 2.0))), long_=True)
            PERCH["stack"].append((x, float(ground_y(x, z)) + 2.6 * n_h + 0.06, z)); claim(x, z, 7.0)
            if R7.random() < 0.6:
                decal((x, 2.6 * (n_h - 0.5), z - 1.22), (0, 0, -1.0), 2.2, int(R7.integers(0, 12)), off=0.07)
    for (x, z, yw) in ((cx0 - 46, cz0 + 24, 135.0), (cx0 + 44, cz0 - 22, 315.0), (cx0, cz0 + 28, 180.0)):
        post_lamp(x, z, yaw=yw, h=13.0)
    # --- scrapyard, north-east: stacked wrecks
    sx0, sz0 = 196.0, 92.0
    for i in range(4):
        for j in range(3):
            x, z = sx0 - 21 + i * 12.0, sz0 - 10 + j * 10.0
            if not is_free(x, z, 3.6):
                continue
            n_h = int(R7.choice([2, 3, 3, 4]))
            for lv in range(n_h):
                drop("car", mat_at((x + R7.normal(0, 0.2), 1.52 * lv, z + R7.normal(0, 0.2)), heading(R7.normal(0, 7.0))), burnt=R7.random() < 0.3)
            PERCH["scrap"].append((x, float(ground_y(x, z)) + 1.52 * n_h + 0.12, z)); claim(x, z, 3.8)
    for (x, z, yw) in ((sx0 - 34, sz0 + 26, 110.0), (sx0 + 32, sz0 - 24, 290.0)):
        post_lamp(x, z, yaw=yw)
    # --- the dead drive-in, south-east: a pale screen and rows of cars still parked in front of it
    qx, qz = SCREEN
    out = unit((-0.62, 0.0, 0.78)); r = np.cross(UP, out)
    yaw_s = math.degrees(math.atan2(out[0], out[2]))
    scr = mf.box(46.0, 21.0, 1.4).rotate(y=yaw_s).move(qx, 8.0, qz)
    put(colored(scr, np.array(BONE) * 1.25), steel, "box")
    put(colored(mf.box(46.0, 0.35, 3.6).rotate(y=yaw_s).move(qx - out[0] * 1.1, 29.0, qz - out[2] * 1.1), np.array(RUST) * 1.1), steel, "box")   # a gangway along the top
    legs = [mf.beam(np.array([qx, -0.3, qz]) + r * u - out * 0.2, np.array([qx, 8.2, qz]) + r * u - out * 0.2, 1.1) for u in (-19.0, -6.5, 6.5, 19.0)]
    legs += [mf.beam(np.array([qx, -0.3, qz]) + r * u - out * 11.0, np.array([qx, 24.0, qz]) + r * u - out * 0.6, 0.6) for u in (-19.0, 19.0)]
    put(colored(mf.concat(legs), np.array(RUST) * 1.05), steel, "mesh")
    for u, v, g, sz_ in ((-11.0, 19.5, 6, 9.0), (9.0, 17.5, 4, 10.0), (0.5, 12.0, 15, 6.0), (17.0, 24.5, 8, 5.0)):
        decal(np.array([qx, v, qz]) + r * u + out * 0.7, out, sz_, g, off=0.06, spin=R7.normal(0, 10))
    for u in (-15.0, 0.0, 15.0):
        c = np.array([qx, 0, qz]) + r * u + out * 2.0
        lamp(c[0], c[2], 7.0, head=23.0, radius=26.0, color=(0.74, 0.86, 1.0), strength=1.0)
    for u in (-14.0, 14.0):                                       # two projectors on the ground still throwing light
        c = np.array([qx, 0, qz]) + r * u + out * 16.0
        put(mf.box(1.6, 0.9, 1.0).rotate(x=-35).rotate(y=yaw_s + 180).move(c[0], 0.0, c[2]), cyan, None, shadows=False, lit=False)
        px, pz = snap_ground(c[0], c[2])
        lamp(px, pz, 0.0, head=6.0, radius=18.0, color=(0.74, 0.86, 1.0), strength=0.8)
    PERCH["screen"] += [tuple(np.array([qx, 29.41, qz]) - out * 1.1 + r * u) for u in (-14.0, 0.0, 14.0)]
    claim(qx, qz, 24.0)
    for row, rr in enumerate((26.0, 38.0, 50.0, 62.0)):
        for u in np.arange(-24.0, 24.1, 6.0):
            c = np.array([qx, 0, qz]) + out * rr + r * (u + (row % 2) * 3.0)
            if R7.random() < 0.3 or not is_free(c[0], c[2], 2.6) or reserved((c[0], 0, c[2]), 3.0):
                continue
            drop("car" if R7.random() < 0.85 else "van", mat_at((c[0], float(ground_y(c[0], c[2])), c[2]), -out + r * R7.normal(0, 0.08)))
            claim(c[0], c[2], 2.8)
    # --- pump house on the canal's south bank
    pc = canal_point(52.0, -36.0); pyaw = math.degrees(CANAL_A)
    f = np.array([CANAL_N[0], 0.0, CANAL_N[1]])                   # towards the canal
    yaw_p = math.degrees(math.atan2(f[0], f[2]))
    put(grime(colored(mf.box(15.0, 7.5, 9.0).rotate(y=yaw_p).move(pc[0], -0.2, pc[2]), CONC_BASE * 0.9), 1.1), conc, "box")
    put(colored(mf.box(16.0, 0.5, 10.0).rotate(y=yaw_p).move(pc[0], 7.3, pc[2]), np.array(TEAL) * 1.1), steel, "box")
    rr_ = np.cross(UP, f)
    for u in (-4.5, 0.0, 4.5):
        a = pc + rr_ * u + f * 4.5 + UP * 2.4; b_ = pc + rr_ * u + f * 22.0 + UP * -3.2
        put(colored(cyl_between(a, b_, 1.0, 8, caps=True), np.array(RUST) * 1.15), steel, "mesh")
    put(mf.box(9.0, 0.35, 0.3).rotate(y=yaw_p).move(*(pc + f * 4.6 + UP * 5.6)), cyan, None, shadows=False, lit=False)
    px, pz = snap_ground(*(pc + f * 9.0)[[0, 2]])
    lamp(px, pz, 0.0, head=6.0, radius=17.0, color=CYAN_C, strength=0.8)
    decal(pc - f * 4.52 + UP * 3.6, -f, 3.6, 10, off=0.06)
    PERCH["pump"] += [(float(pc[0] + rr_[0] * u), 7.86, float(pc[2] + rr_[2] * u)) for u in (-4.0, 4.0)]
    claim(pc[0], pc[2], 10.0)
    # --- spoil heaps on the dirt lots, and lamps dotted over the open ground
    for (x, z) in scatter(9, 0.0, 0.0, 130.0, 300.0, 11.0, tries=3000, need_dirt=True, clear=16.0):
        rr0, hh = R7.uniform(7.0, 11.0), R7.uniform(3.0, 6.0)
        m = mf.cone(rr0, hh, 9, cap=False).move(x, -0.2, z)
        top_ = m.P[:, 1] > 0.5
        m.P[top_] += [R7.normal(0, 1.2), 0.0, R7.normal(0, 1.2)]
        m.recompute_normals(False)
        put(colored(m, np.array([0.84, 0.74, 0.62]) * 1.3), dirt_m, "mesh")


def build_canal_dressing():
    """The flood canal: sprayed banks, cars that ended up in the bed."""
    Nn = np.array([CANAL_N[0], 0.0, CANAL_N[1]]); Dd = np.array([CANAL_D[0], 0.0, CANAL_D[1]])
    for k, t_ in enumerate(np.arange(-318.0, 330.0, 36.0)):
        sg = 1.0 if k % 2 else -1.0
        t2 = t_ + R7.uniform(-8, 8)
        c = canal_point(t2, sg * 14.0, -3.5)
        if max(abs(c[0]), abs(c[2])) > 372:
            continue
        nrm = unit(-sg * Nn * 7.0 + UP * 12.0); upv = unit(sg * Nn * 12.0 + UP * 7.0)
        decal(c, nrm, R7.uniform(6.0, 9.0), int(R7.choice([0, 1, 2, 3, 4, 6, 7, 9, 10, 12, 14])), up=upv, off=0.06, spin=R7.normal(0, 7))
    for t_ in (-240.0, -175.0, -70.0, 40.0, 105.0, 200.0, 262.0):
        c = canal_point(t_ + R7.uniform(-6, 6), -5.6, -CANAL_DEPTH)
        tilt = unit((R7.normal(0, 0.12), 1.0, R7.normal(0, 0.12)))
        drop("car" if R7.random() < 0.7 else "van", mat_at((c[0], c[1] - 0.12, c[2]), heading(R7.uniform(0, 360)), tilt), burnt=R7.random() < 0.5)


# =============================================================================================== wrecks and signs on the decks
def build_wrecks():
    for d in DECKS:
        main = d.kind == "main"
        s_ = 26.0 + R7.uniform(0, 20)
        while s_ < d.length - 24.0:
            x, z, _, _, _ = d.xz([s_])
            if d.in_gap(s_, 9.0) or max(abs(x[0]), abs(z[0])) > 384 or any(q0 - 4 < s_ < q1 + 4 for sd in (-1, 1) for q0, q1 in d.skip[sd]):
                s_ += 9.0
                continue
            side = float(R7.choice([-1.0, 1.0]) * R7.uniform(2.6, 10.2)) if main else float(R7.uniform(-2.9, 2.9))
            p = d.point(s_, side, 0.0)
            kind = R7.choice(["car", "car", "car", "car", "van", "truck", "bus"]) if main else R7.choice(["car", "car", "car", "van"])
            if not reserved(p, 6.5 if kind in ("bus", "truck") else 3.5):
                yaw = R7.normal(0, 16) + (180.0 if R7.random() < 0.4 else 0.0) + (90.0 if (main and R7.random() < 0.12) else 0.0)
                if not main and kind != "car":
                    yaw = R7.normal(0, 8)
                drop(str(kind), deck_matrix(d, s_, side, 0.02, yaw), on_ground=False)
                reserve(p, 4.0)
                if R7.random() < 0.5:
                    decal(d.point(s_ - R7.uniform(5, 9), side + R7.normal(0, 0.8), 0.0), d.frame([s_])[3][0], R7.uniform(4.5, 7.5), int(R7.choice([13, 13, 8, 15])),
                          up=d.frame([s_])[1][0], off=0.035, spin=R7.normal(0, 14))
            s_ += R7.uniform(17, 34) if main else R7.uniform(26, 52)
    # pile-ups at the snapped ends: whoever was driving did not all stop in time
    for e in ENDS:
        d, s0, sign = e["deck"], e["s"], e["sign"]
        if e["hinge"] or d in FALLEN:
            continue
        for k in range(5 if d.kind == "main" else 2):
            back = s0 - sign * R7.uniform(11.0, 30.0)
            side = float(R7.uniform(-d.hw + 2.6, d.hw - 2.6))
            p = d.point(back, side, 0.0)
            if abs(side) < 1.6 and d.kind == "main" or reserved(p, 3.6):
                continue
            drop("car" if R7.random() < 0.8 else "van", deck_matrix(d, back, side, 0.02, R7.uniform(-60, 60) + (0 if sign > 0 else 180)), on_ground=False)
            reserve(p, 3.6)
        chunks = []
        for _ in range(9):
            back = s0 - sign * R7.uniform(0.6, 13.0); side = float(R7.uniform(-d.hw + 1.2, d.hw - 1.2))
            if reserved(d.point(back, side, 0.0), -1.5):
                continue
            w_ = R7.uniform(0.35, 1.3)
            chunks.append(colored(mf.box(w_, w_ * R7.uniform(0.35, 0.8), w_ * R7.uniform(0.6, 1.4)).rotate(x=R7.uniform(-20, 20), z=R7.uniform(-20, 20)), BROKEN * R7.uniform(0.8, 1.15))
                          .transform(deck_matrix(d, back, side, -0.04, R7.uniform(0, 360))))
        if chunks:
            put(mf.concat(chunks), conc, "box", shadows=False)
    # one car that almost made it: nose over the top lip
    lip = F_WN.gaps[0]["s0"]
    Mx = deck_matrix(F_WN, lip - 0.7, 2.9, 0.02, 4.0) @ rot_x(11.0)
    drop("car", Mx, col=MUSTARD, burnt=False, on_ground=False)
    # a jack-knifed tanker on the east arm, burnt out
    sT = EXT + 236.0
    Mt = deck_matrix(EW, sT, 5.2, 0.02, 38.0)
    tank = mf.cylinder(1.35, 9.6, 10, caps=True).rotate(x=90)
    tank.move(0, 1.9, -float(tank.P[:, 2].min() + tank.P[:, 2].max()) / 2)
    band = ((tank.P[:, 2] > -1.2) & (tank.P[:, 2] < 1.2))[:, None]
    tank.C[:, :3] = np.where(band, np.array(OXBLOOD), np.array(BONE) * 0.9).astype(np.float32)
    put(grime(tank.transform(Mt), 1.2, ground=False), steel, "mesh")
    put(colored(mf.concat([mf.box(2.3, 0.5, 9.4).move(0, 0.55, 0)] + [mf.box(2.5, 0.7, 0.75).move(0, 0, zz) for zz in (-3.6, -2.6, 3.4)]), TYRE).transform(Mt), steel, None)
    drop("truck", deck_matrix(EW, sT + 8.6, 1.2, 0.02, -34.0), col=OXBLOOD, burnt=True, on_ground=False)
    reserve(EW.point(sT, 5.2, 0), 9.0)
    for off_ in (-6.0, 5.0):
        decal(EW.point(sT + off_, 4.0 + off_ * 0.3, 0.0), UP, 9.0, 8 if off_ < 0 else 15, up=(1, 0, 0), off=0.035, spin=R7.uniform(0, 360))
    c = EW.point(sT, 4.0, 0.0)
    lamp(c[0], c[2], c[1], head=5.0, radius=12.0, color=FIRE_C, strength=0.8)
    put(mf.cylinder(0.5, 0.7, 6, caps=True, r_top=0.1).move(c[0] + 2.5, c[1] + 0.02, c[2] + 3.0), sodium, None, shadows=False, lit=False)


def build_gridlock():
    """The jam that never cleared: three lanes each way, nose to tail, between each toll plaza and the knot. Most still
    have their lights on, so each team start looks down a river of red on its right and of white on its left."""
    st = R7.bit_generator.state
    sgn = 1.0 if NS.point(EXT, 1.0, 0.0)[0] > 0 else -1.0
    for sg in (1.0, -1.0):
        z0, z1 = (254.0, 315.5) if sg > 0 else (236.0, 315.5)
        for lane in (-10.5, -6.5, -2.5, 2.5, 6.5, 10.5):
            fill = 0.62 if abs(lane) < 3.0 else 0.84
            z = z0 + R8.uniform(0.0, 5.0)
            while z < z1 - 4.4:
                tall = z < z1 - 34.0                           # nothing tall in the first rows the team looks down
                kind = str(R8.choice(["car"] * 7 + ["van"] * 2 + ["truck", "bus"])) if tall else "car"
                L = VEH[kind][1]
                if z + L > z1:
                    kind, L = "car", VEH["car"][1]
                if R8.random() < fill:
                    s_ = EXT + sg * (z + L / 2)
                    side = sgn * (lane + float(R8.normal(0, 0.2)))
                    p = NS.point(s_, side, 0.0)
                    if reserved(p, L * 0.5 + 0.8):
                        z += 2.0                               # something is there: try a little further on
                        continue
                    yaw = (0.0 if lane > 0 else 180.0) + float(R8.normal(0, 2.5))
                    drop(kind, deck_matrix(NS, s_, side, 0.02, yaw), col=np.array(CAR_COLS[int(R8.integers(len(CAR_COLS)))], float),
                         burnt=False, on_ground=False, lights=0.85)
                    reserve(p, L * 0.5)
                z += L + float(R8.uniform(1.5, 3.6))
    R7.bit_generator.state = st


def build_plazas():
    """A toll plaza over each team start: a canopy that hides the whole team from the flyovers, booths between the
    lanes for side cover. Nothing is written on it."""
    for sg in (-1.0, 1.0):
        zc = sg * PLAZA_Z
        roof = [colored(mf.box(26.8, 0.6, 35.0).move(0.0, Y_NS + 4.4, zc), np.array(BONE) * 0.95)]
        for dz in (-17.6, 17.6):
            roof.append(colored(mf.box(27.2, 1.1, 0.35).move(0.0, Y_NS + 4.15, zc + dz), np.array(OXBLOOD) * 1.1))
        cols = [mf.box(0.7, 4.4, 0.7).move(x_, Y_NS, zc + dz) for x_ in (-12.3, 0.0, 12.3) for dz in (-15.5, 0.0, 15.5)]
        put(grime(mf.concat(roof), 0.7, ground=False), steel, "box")
        put(colored(mf.concat(cols), np.array(INK) * 1.6), steel, "box")
        bars = [mf.box(22.0, 0.08, 0.34).move(0.0, Y_NS + 4.3, zc + dz) for dz in (-11.0, 0.0, 11.0)]
        put(mf.concat(bars), amber, None, shadows=False, lit=False)
        for x_ in (-7.0, 7.0):
            for dz in (-9.0, 9.0):
                lamp(x_, zc + dz, Y_NS, head=4.3, radius=13.0, color=AMBER_C, strength=1.0)
        booths, glass, kerbs = [], [], []
        for k, x_ in enumerate((-8.25, -4.75, 4.75, 8.25)):
            zb = sg * 338.5
            booths.append(colored(mf.box(1.5, 2.7, 3.4).move(x_, Y_NS, zb), np.array((OXBLOOD, TEAL, MUSTARD, OXBLOOD)[k]) * 1.1))
            glass.append(colored(mf.box(1.56, 0.8, 3.0).move(x_, Y_NS + 1.3, zb), DARKGLASS))
            kerbs.append(colored(mf.box(1.9, 0.25, 7.5).move(x_, Y_NS, zb), np.array(BONE) * 0.9))
        put(grime(mf.concat(booths + kerbs), 0.8, ground=False), steel, "box")
        put(mf.concat(glass), steel, None, shadows=False)


GANTRIES = [(EW, EXT - 92.0, -1, "score1"), (NS, EXT + 288.0, 1, "score"), (NS, EXT - 288.0, -1, "score"),
            (EW, EXT + 286.0, 1, "blank"), (EW, EXT - 296.0, -1, "blank"), (NS, EXT - 132.0, -1, "blank"), (EW, EXT + 98.0, 1, "blank"), (NS, EXT + 112.0, 1, "blank")]


def build_gantries():
    """Sign bridges over the mainlines. The signs are blank: colour and a pale border, nothing to read."""
    steelw, panels, rims = [], [], []
    for (d, s_, facing, kind) in GANTRIES:
        Pp, T, b, n = d.frame([s_])
        Pp, T, b = Pp[0], T[0], b[0]
        out = T * facing                                        # the side the signs face
        for sd in (-1.0, 1.0):
            base = Pp + b * sd * (d.hw + 0.9) - UP * 1.2
            steelw.append(mf.beam(base, base + UP * 10.6, 0.7))
            s.box_collider(tuple(base + UP * 5.3), (0.7, 10.6, 0.7), yaw=d.yaw(s_), name="gantry-post")
        for h_ in (8.2, 9.3):
            steelw.append(mf.beam(Pp - b * (d.hw + 0.9) + UP * h_, Pp + b * (d.hw + 0.9) + UP * h_, 0.42))
        yaw_o = math.degrees(math.atan2(out[0], out[2]))
        if kind.startswith("score"):
            side = 6.5 * (1 if (d is EW) == (facing < 0) else -1)
            c = Pp + b * side + UP * 8.2 + out * 0.55
            s.scoreboard(tuple(c), yaw_o, 11.5, height=3.0, trim="#ff2e88")
            other = Pp - b * side + UP * 6.9 + out * 0.4
        else:
            other = None
        for sd in (() if kind == "score1" else (-6.5, 6.5) if other is None else (float((other - Pp) @ b),)):
            w_, h_ = R7.uniform(7.5, 10.5), R7.uniform(3.4, 4.6)
            c = Pp + b * sd + UP * 6.9 + out * 0.36
            col = np.array(SIGN_GREEN if R7.random() < 0.6 else SIGN_BLUE) * 1.25
            r = np.cross(UP, out)
            rims.append(colored(face([c - r * (w_ / 2 + 0.2) - UP * 0.2, c + r * (w_ / 2 + 0.2) - UP * 0.2, c + r * (w_ / 2 + 0.2) + UP * (h_ + 0.2), c - r * (w_ / 2 + 0.2) + UP * (h_ + 0.2)], out), np.array(BONE)))
            cc = c + out * 0.12
            panels.append(colored(face([cc - r * w_ / 2, cc + r * w_ / 2, cc + r * w_ / 2 + UP * h_, cc - r * w_ / 2 + UP * h_], out), col))
            back = c - out * 0.2
            rims.append(colored(face([back - r * (w_ / 2 + 0.2) - UP * 0.2, back + r * (w_ / 2 + 0.2) - UP * 0.2, back + r * (w_ / 2 + 0.2) + UP * (h_ + 0.2), back - r * (w_ / 2 + 0.2) + UP * (h_ + 0.2)], -out), np.array(SOOT) * 1.4))
    put(mf.concat(steelw), dark_m, None)
    put(grime(mf.concat(rims + panels), 0.6, ground=False), steel, None, shadows=False)


# =============================================================================================== jump pads (g = 9.8)
PADS = []


def solve_apex(p0, p2, apex_y):
    """Launch velocity from p0 that peaks at apex_y and lands at p2 (gravity 9.8, no drag on the way up)."""
    p0, p2 = np.asarray(p0, float), np.asarray(p2, float)
    vy = math.sqrt(2 * G * (apex_y - p0[1]))
    t_ = vy / G + math.sqrt(2 * (apex_y - p2[1]) / G)
    hv = (p2[[0, 2]] - p0[[0, 2]]) / t_
    return np.array([hv[0], vy, hv[1]])


def pad(pos, vel, kind, radius=1.7, ground=False):
    """A pad. Steep launches use the kit's disc on a slanted plinth; a shallow launch (more than 25 degrees off the
    vertical) is a low kicker ramp, open at the back so you run up it, with volt bars across the slope."""
    pos = np.asarray(pos, float).copy(); v = np.asarray(vel, float)
    if ground:                                                # seat on the highest ground under the footprint
        ring = [(0.0, 0.0)] + [((radius + 0.5) * math.sin(a_), (radius + 0.5) * math.cos(a_)) for a_ in np.linspace(0, 2 * math.pi, 9)[:-1]]
        pos[1] = max(float(ground_y(pos[0] + dx, pos[2] + dz)) for dx, dz in ring) + 0.02
    sp = float(np.linalg.norm(v)); n = v / sp
    c = pos.copy()
    if n[1] < 0.906:
        f = unit((n[0], 0.0, n[2])); r = np.cross(UP, f)
        W_, H_ = 3.3, 0.7
        def q(z_, y_, sd):
            return pos + f * z_ + r * sd * W_ / 2 + UP * y_
        slope_n = unit(UP * 2.0 - f * (H_ + 0.06))
        body = mf.concat([face([q(-2.4, -0.06, -1), q(-2.4, -0.06, 1), q(-0.4, H_, 1), q(-0.4, H_, -1)], slope_n),
                          face([q(-0.4, H_, -1), q(-0.4, H_, 1), q(2.4, H_, 1), q(2.4, H_, -1)], UP),
                          face([q(2.4, -0.3, -1), q(2.4, -0.3, 1), q(2.4, H_, 1), q(2.4, H_, -1)], f),
                          face([q(-2.4, -0.06, -1), q(-0.4, H_, -1), q(2.4, H_, -1), q(2.4, -0.3, -1)], -r),
                          face([q(-2.4, -0.06, 1), q(-0.4, H_, 1), q(2.4, H_, 1), q(2.4, -0.3, 1)], r)])
        put(colored(body, np.array([1.9, 1.9, 2.0])), s._pad_metal(), "mesh", shadows=False)
        c = pos + f * 1.0 + UP * H_
        glow = [mf.ring(radius, radius * 0.6, 20).move(c[0], c[1] + 0.035, c[2])]
        up_s = unit(q(-0.4, H_, 0) - q(-2.4, -0.06, 0))
        for k_ in (0.3, 0.7):
            m_ = q(-2.4, -0.06, 0) + (q(-0.4, H_, 0) - q(-2.4, -0.06, 0)) * k_ + slope_n * 0.035
            hw_ = W_ / 2 - 0.3
            glow.append(face([m_ - r * hw_ - up_s * 0.18, m_ + r * hw_ - up_s * 0.18, m_ + r * hw_ + up_s * 0.18, m_ - r * hw_ + up_s * 0.18], slope_n))
        put(mf.concat(glow), volt, None, shadows=False, lit=False)
        s.jump_pad(tuple(c), normal=tuple(n), speed=sp, radius=radius, model=False)
    else:
        if n[1] < 0.9995:
            lift = (radius + 0.45) * math.sqrt(max(0.0, 1 - n[1] ** 2)) / n[1] + 0.08
            c = pos + [0, lift, 0]
            pl = mf.cylinder(radius + 0.45, 1.0, 24)
            top = pl.P[:, 1] > 0.5
            pl.P[top, 1] = lift - 0.13 - (n[0] * pl.P[top, 0] + n[2] * pl.P[top, 2]) / n[1]
            pl.P[~top, 1] = -0.45
            pl.recompute_normals(False)
            put(colored(pl.move(*pos), np.array([1.9, 1.9, 2.0])), s._pad_metal(), "mesh", shadows=False)
        s.jump_pad(tuple(c), normal=tuple(n), speed=sp, radius=radius)
    PADS.append(dict(kind=kind, pos=c, vel=v))


def up_pad(x, z, tx, ty, tz, over, kind, radius=1.7):
    """Ground pad at (x, z) that lands on (tx, ty, tz), peaking `over` metres above it."""
    gy = float(ground_y(x, z))
    pad((x, gy, z), solve_apex((x, gy + 1.0, z), (tx, ty + 1.0, tz), ty + 1.0 + over), kind, radius, ground=True)


def build_gameplay():
    s.warmup(WARM, yaw=90)
    for p in TEAM1:
        s.team_spawn(1, p, yaw=180)
    for p in TEAM2:
        s.team_spawn(2, p, yaw=0)
    for p, yaw in FFA:
        y_ = p[1] if p[1] > 0.5 else float(ground_y(p[0], p[2])) + p[1]
        s.spawn((p[0], y_, p[2]), yaw=yaw % 360)
    # loot: three clusters on weapon tables (the camp, the mast's foot, under the tank), then everywhere worth going
    loot = [rack(x, z) for (x, z) in MAST_RACKS] + [rack(x, z) for (x, z) in TANK_RACKS]
    loot = [(x, float(ground_y(x, z)) + RACK_H + 0.04, z) for (x, z) in CAMP_RACKS] + loot
    gy_m = float(ground_y(*MAST))
    for k, y_ in enumerate(MAST_DECKS):
        for a_ in (40.0 + 120 * k, 220.0 + 120 * k):
            o = heading(a_)
            loot.append((MAST[0] + o[0] * 5.6, gy_m + y_ + 0.06, MAST[1] + o[2] * 5.6))
    loot += [(TANK[0] + 3.0, TANK_Y + TANK_H + 1.75, TANK[1] - 2.0), (TANK[0] - 11.2, TANK_Y + 0.06, TANK[1])]
    loot += DECK_LOOT + GROUND_LOOT
    loot += [(sx_, Y_NS + 5.06, sg_ * PLAZA_Z) for sg_ in (-1.0, 1.0) for sx_ in (-6.0, 6.0)]      # on the toll canopies
    loot += [q for q in PERCH["bus"][:9] + PERCH["stack"][:12] if math.hypot(q[0] - CAMP_C[0], q[2] - CAMP_C[1]) > 34.0]
    loot += PERCH["scrap"][:5] + PERCH["screen"] + PERCH["pump"] + PERCH["shed"]
    for t in (-190.0, -110.0, -20.0, 70.0, 160.0):
        p = canal_point(t, 5.5, -CANAL_DEPTH + 0.06)
        loot.append((p[0], p[1], p[2]))
    for p in loot:
        s.loot(p)
    cx, cz = CAMP_C
    qx, qz = SCREEN
    stations = STATIONS
    for p in stations:
        s.health_station((p[0], p[1] if p[1] > 0.5 else float(ground_y(p[0], p[2])) + 0.02, p[2]))
    # ---- pads. Every snapped span has one each way; the rest lift you from the lots onto the knot.
    for (d, a, b_, sd, over, name) in LIP_PADS:
        p0 = d.point(a, sd, 0.0); p2 = d.point(b_, sd, 0.0)
        pad(p0, solve_apex(p0 + UP, p2 + UP, max(p0[1], p2[1]) + 1.0 + over), name, 1.3)
    pad((CATAPULT[0], 0.0, CATAPULT[1]), (0.0, math.sqrt(2 * G * 74.0), 0.0), "camp-catapult", 1.9, ground=True)
    up_pad(-362.0, -38.0, -362.0, Y_EW, -8.0, 7.0, "west-gate")
    up_pad(362.0, 38.0, 362.0, Y_EW, 8.0, 7.0, "east-gate")
    up_pad(40.0, 362.0, 8.0, Y_NS, 362.0, 8.0, "north-gate")
    up_pad(-40.0, -362.0, -8.0, Y_NS, -362.0, 8.0, "south-gate")
    up_pad(MAST[0] + 19.0, MAST[1] + 2.0, MAST[0] + 5.6, MAST_DECKS[0], MAST[1] + 0.6, 6.0, "mast-low")
    up_pad(MAST[0] - 12.0, MAST[1] + 21.0, MAST[0] - 3.3, MAST_DECKS[1], MAST[1] + 4.3, 7.0, "mast-mid")
    up_pad(MAST[0] - 9.0, MAST[1] - 26.0, MAST[0] - 1.4, MAST_DECKS[2], MAST[1] - 4.6, 7.0, "mast-crown", 1.9)
    up_pad(TANK[0] + 19.0, TANK[1] - 9.0, TANK[0] + 3.6, TANK_Y + TANK_H + 1.5, TANK[1] - 1.6, 6.0, "onto-the-tank")
    up_pad(qx - 16.0, qz + 20.0, qx + 0.62 * 1.1 + 4.0 * 0.78, 29.35, qz - 0.78 * 1.1 + 4.0 * 0.62, 5.0, "onto-the-screen")
    for t, sd in ((-150.0, 1.0), (10.0, -1.0), (150.0, 1.0)):
        p0 = canal_point(t, sd * 6.0, -CANAL_DEPTH); p2 = canal_point(t + 6.0, sd * 30.0, 0.0)
        pad(p0, solve_apex(p0 + UP, p2 + UP, 9.0), "out-of-the-canal", 1.3)
    # ground to the low decks from the middle of each arm's lot, and a hop from each mainline up a level
    up_pad(-226.0, 44.0, -262.0, float(F_SW.y([F_SW.length - 80.0])[0]), 19.2, 7.0, "nw-lot-to-ramp")
    up_pad(226.0, -44.0, 262.0, float(F_NE.y([F_NE.length - 80.0])[0]), -19.2, 7.0, "se-lot-to-ramp")
    # team launchers: off the deck and up, a head start for the first glide
    pad((9.5, Y_NS, 311.0), np.array([0.0, math.sin(math.radians(62)), -math.cos(math.radians(62))]) * 31.0, "team-1-launch", 1.3)
    pad((-9.5, Y_NS, -311.0), np.array([0.0, math.sin(math.radians(62)), math.cos(math.radians(62))]) * 31.0, "team-2-launch", 1.3)
    s.team_launch(pods=False)
    s.kill_floor(-26.0)
    # Play-space edge (0.2.0 maps-m0): the lot ground only has collision to max(|x|,|z|) ~ 470 m (the coarse outer
    # triangles are kept by centroid < 640 m), but is drawn to ~2 km, so a low flyer used to drop through it and come
    # back under the whole map. Four players-only walls at EDGE (inside full ground coverage, outside the +-380 m play
    # square) keep everyone over solid ground. They run from the kill floor to 250 m, so nobody slips underneath or
    # flies round them, and they sit outside the play square so the manifest bounds do not change. The game draws
    # them with the shared visible play-space edge (Speed/Edge/SpeedPlayEdge.cs), so they are not invisible walls.
    EDGE, EDGE_T, EDGE_LO, EDGE_HI = 460.0, 2.0, -26.0, 250.0
    for sx, sz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        c = (sx * (EDGE + EDGE_T / 2), (EDGE_LO + EDGE_HI) / 2, sz * (EDGE + EDGE_T / 2))
        span = 2 * (EDGE + EDGE_T)
        size = (EDGE_T, EDGE_HI - EDGE_LO, span) if sx else (span, EDGE_HI - EDGE_LO, EDGE_T)
        s.box_collider(c, size, layer="player", name="play edge")
    s.camera_far(3400)
    s.host_preset("GRIDLOCK", mode="respawn", teams=0, max_players=12, damage=3.5, headshots=1.5, dual_wield=True,
                  items_off=["awp", "spr", "s85", "amr50", "xbow"], respawn_delay=3.0, time_limit=600, score_limit=30,
                  vehicles=False, tanks=False, helicopters=False)


def simulate_pads(out):
    """Fly every pad in Warp Speed physics (g = 9.8, quadratic drag on the way down) against the built collision."""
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
        report.append("pad %2d %-18s v=%4.1f m/s  apex y=%6.1f (+%5.1f)  -> %s" % (
            i, meta["kind"], row["speed"], apex - 1.0, apex - base[1] - 1.0,
            "lands at (%.1f, %.1f, %.1f)%s" % (land[0], land[1], land[2], "  [still rising]" if v[1] > 0 else "") if land is not None else "NO LANDING"))
    return report


# =============================================================================================== the ground plan
def build_lots():
    """The yards stand on low slabs with sloped edges: old asphalt still carrying its bay lines, or a pale concrete pad."""
    for (cx, cz, hu, hv, ux, uz, kind) in LOTS:
        u = np.array([ux, 0.0, uz]); v = np.array([uz, 0.0, -ux])
        nu, nv = max(2, int(round(2 * hu / 10.0)) + 1), max(2, int(round(2 * hv / 10.0)) + 1)
        us = np.linspace(-hu, hu, nu); vs = np.linspace(-hv, hv, nv)
        Ug, Vg = np.meshgrid(us, vs, indexing="ij")
        c = np.array([cx, LOT_H, cz])
        Pv = c[None, :] + Ug.reshape(-1, 1) * u[None, :] + Vg.reshape(-1, 1) * v[None, :]
        i, j = np.meshgrid(np.arange(nu - 1), np.arange(nv - 1), indexing="ij")
        a_ = (i * nv + j).reshape(-1); b_ = a_ + 1; c_ = a_ + nv; d_ = c_ + 1
        I = np.concatenate([np.stack([a_, c_, d_], 1), np.stack([a_, d_, b_], 1)])
        m = mf.Mesh(Pv, I, None, np.stack([Ug.reshape(-1), Vg.reshape(-1) + 6.5], 1))
        tri = m.P[m.I]
        fl = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])[:, 1] < 0
        m.I[fl] = m.I[fl][:, ::-1]
        m.recompute_normals(True)
        if kind == "asphalt":
            put(grime(colored(m, ROAD_BASE * 0.88), 0.7, ground=False), road_m, "mesh", shadows=False)
        else:
            put(grime(colored(m, CONC_BASE * 0.92), 0.9, ground=False), conc, "mesh", shadows=False)
        skirt = []
        for (du, dv, ou, ov) in ((hu, 0.0, 1.0, 0.0), (-hu, 0.0, -1.0, 0.0), (0.0, hv, 0.0, 1.0), (0.0, -hv, 0.0, -1.0)):
            mid = c + u * du + v * dv
            tang = v * hv if du else u * hu
            out = u * ou + v * ov
            q0, q1 = mid - tang, mid + tang
            lo = out * 1.3 - UP * (LOT_H + 0.1)
            skirt.append(face([q0, q1, q1 + lo + unit(tang) * 1.3, q0 + lo - unit(tang) * 1.3], unit(UP * 1.3 + out * 0.32)))
        put(colored(mf.concat(skirt), GROUND_TINT * 0.82), lot_m, "mesh", shadows=False)


def ground_road(name, p0, p1, hw=SPOKE_HW, lamp_step=34.0, seed=0, lamps_to=1e9):
    """A service road on the ground from p0 to p1 (plan points): asphalt, sloped shoulders, a girder where it bridges the
    canal, sodium lamps along one side then the other (the row of pools is what reads from the air)."""
    L = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
    d = Deck(name, [("line", p0, p1)], hw, "low", lambda s: np.full(np.shape(np.atleast_1d(s)), 0.30))
    d.kind = "ring"; d.merge = []
    rows = np.linspace(0.0, L, max(2, int(round(L / 10.0)) + 1))
    Pp, T, b, n = d.frame(rows)
    _, ac = canal_coords(Pp[:, 0], Pp[:, 2])
    over = np.abs(ac) < CANAL_HW + 3.0
    q_over = over[:-1] | over[1:]
    xs = [hw, hw / 2, 0.0, -hw / 2, -hw]
    put(colored(strips(Pp, T, b, n, rows, [(x, 0.0) for x in xs], [max(0.05, 0.3 + 4.3 * (1 - abs(x) / (hw - 0.6))) for x in xs]), ROAD_BASE),
        road_m, "mesh", shadows=False)
    sh = [row_select(strips(Pp, T, b, n, rows, [(-hw, 0.0), (-hw - 1.5, -0.36)]), len(rows), 1, ~q_over),
          row_select(strips(Pp, T, b, n, rows, [(hw + 1.5, -0.36), (hw, 0.0)]), len(rows), 1, ~q_over)]
    sh = [q for q in sh if q is not None]
    if sh:
        put(colored(mf.concat(sh), GROUND_TINT * 0.8), lot_m, "mesh", shadows=False)
    if q_over.any():
        gir = row_select(strips(Pp, T, b, n, rows, [(-hw + 0.5, 0.0), (-hw + 0.3, 0.9), (-hw, 0.9), (-hw, -1.4), (hw, -1.4), (hw, 0.9), (hw - 0.3, 0.9), (hw - 0.5, 0.0)]),
                         len(rows), 7, q_over)
        put(grime(colored(gir, CONC_BASE), 0.7), conc, "mesh")
        cols = []
        for i in range(len(rows) - 1):
            if (abs(ac[i]) - 9.0) * (abs(ac[i + 1]) - 9.0) < 0:
                q = (Pp[i] + Pp[i + 1]) / 2
                cols.append(mf.cylinder(1.0, CANAL_DEPTH + 0.2, 8, caps=False).move(q[0], -CANAL_DEPTH - 0.6, q[2]))
        if cols:
            put(grime(colored(mf.concat(cols), CONC_BASE), 1.0), conc, "mesh")
    for q in np.arange(0.0, L + 1e-6, 7.0):
        P1 = d.point(q)
        claim(P1[0], P1[2], hw + 3.2)
    r5 = np.random.default_rng(500 + seed)
    k = 0
    for q in np.arange(lamp_step * 0.5, min(L, lamps_to) - 4.0, lamp_step):
        P1, T1, b1, n1 = d.frame([q])
        k += 1
        _, a1 = canal_coords(P1[0][0], P1[0][2])
        if abs(float(a1)) < CANAL_HW + 6.0 or r5.random() < 0.1:
            continue
        sg = 1.0 if k % 2 else -1.0
        base = P1[0] + b1[0] * sg * (hw + 1.2)
        post_lamp(base[0], base[2], h=9.5, yaw=math.degrees(math.atan2(-b1[0][0] * sg, -b1[0][2] * sg)), radius=16.5, arm=3.0)


def build_spokes():
    """Four service roads off the ring road, turned like the flyovers' pinwheel: in to the stack, out between the blocks."""
    for k, (brg, r_in) in enumerate(SPOKES):
        o = heading(brg)
        ground_road("spoke-in-%d" % k, (o[0] * r_in, o[2] * r_in), (o[0] * (RING_R - RING_HW), o[2] * (RING_R - RING_HW)), seed=k)
        ground_road("spoke-out-%d" % k, (o[0] * (RING_R + RING_HW), o[2] * (RING_R + RING_HW)), (o[0] * SPOKE_OUT, o[2] * SPOKE_OUT), seed=10 + k,
                    lamps_to=112.0)


def spoke_clear(x, z):
    """Plan distance from a point to the nearest service road's centre line."""
    best = 1e9
    for brg, r_in in SPOKES:
        o = heading(brg)
        along_ = x * o[0] + z * o[2]
        if along_ > r_in - 20.0:
            best = min(best, abs(x * o[2] - z * o[0]))
    return best


def build_sheds():
    """Dead warehouses in the band between the ring road and the tower blocks: flat roofs to land on, a sodium strip
    over the dock doors, and a glyph three storeys wide sprayed on every roof (what you read from the air)."""
    spots = []
    for r_ in (350.0, 428.0):
        for a_ in np.arange(7.5, 360.0, 15.0):
            o = heading(a_ + R7.uniform(-2.0, 2.0))
            x, z = o[0] * r_, o[2] * r_
            _, off = canal_coords(x, z)
            if max(abs(x), abs(z)) > 372.0 or min(abs(x), abs(z)) < 66.0 or abs(float(off)) < CANAL_HW + 26.0:
                continue
            if spoke_clear(x, z) < 26.0 or not is_free(x, z, 24.0) or reserved((x, 0.0, z), 24.0):
                continue
            spots.append((x, z, a_))
    glyphs = [0, 2, 3, 4, 6, 7, 9, 10, 12, 14, 1, 5]
    for k, (x, z, a_) in enumerate(spots):
        Lh, Wh, H = R7.uniform(38.0, 54.0), R7.uniform(19.0, 25.0), R7.uniform(8.5, 13.0)
        yaw = (90.0 if (abs(x) > abs(z)) else 0.0) + R7.normal(0, 3.0)              # long side across the way in to the stack
        f = heading(yaw); r = np.cross(UP, f)
        inward = -r if (r[0] * x + r[2] * z) > 0 else r                               # the dock side faces the centre
        body = mf.box(Lh, H, Wh).rotate(y=yaw + 90.0).move(x, -0.3, z)
        top = body.N[:, 1] > 0.6
        wall = pick([BONE, TEAL, OXBLOOD, MUSTARD, (0.55, 0.57, 0.50), (0.42, 0.44, 0.50)]) * R7.uniform(0.75, 1.0)
        body.C[:, :3] = np.where(top[:, None], np.array(BONE) * 0.86, wall).astype(np.float32)
        put(grime(body, 0.9), scrap, "box")
        roof_y = H - 0.3
        put(colored(mf.box(Lh * 0.3, 2.2, Wh * 0.36).rotate(y=yaw + 90.0).move(x + f[0] * Lh * 0.22, roof_y, z + f[2] * Lh * 0.22), wall * 0.8), scrap, "box", shadows=False)
        c = np.array([x, 0.0, z]) + inward * (Wh / 2 + 0.06)
        doors = []
        for u_ in (-Lh * 0.3, 0.0, Lh * 0.3):
            q = c + f * u_
            doors.append(face([q - f * 3.2, q + f * 3.2, q + f * 3.2 + UP * 5.0, q - f * 3.2 + UP * 5.0], inward))
        put(colored(mf.concat(doors), np.array(INK) * 1.5), steel, None, shadows=False)
        q = c + inward * 0.1 + UP * 6.1
        put(face([q - f * Lh * 0.42, q + f * Lh * 0.42, q + f * Lh * 0.42 + UP * 0.42, q - f * Lh * 0.42 + UP * 0.42], inward), sodium, None, shadows=False, lit=False)
        for u_ in (-Lh * 0.25, Lh * 0.25):
            px, pz = snap_ground(*(c + f * u_ + inward * 7.0)[[0, 2]])
            lamp(px, pz, 0.0, head=7.0, radius=17.0, color=SODIUM_C, strength=0.9)
        decal((x - f[0] * Lh * 0.12, roof_y, z - f[2] * Lh * 0.12), UP, min(Wh, Lh) * 0.82, glyphs[k % len(glyphs)], up=f, off=0.07, spin=R7.normal(0, 5))
        PERCH["shed"].append((x - f[0] * Lh * 0.36, roof_y + 0.06, z - f[2] * Lh * 0.36))
        claim(x, z, Lh * 0.55)


def build_ground_glyphs():
    """One glyph per quadrant sprayed on the open ground, thirty metres across: the map's signature from above."""
    for (x, z, g, a_) in ((158.0, 212.0, 0, 200.0), (-95.0, 224.0, 6, 150.0), (-226.0, -160.0, 3, 20.0), (72.0, -216.0, 4, 330.0)):
        decal((x, float(ground_y(x, z)), z), UP, 31.0, g, up=heading(a_), off=0.07)
        claim(x, z, 15.0)


# @@SECTIONS@@

# =============================================================================================== assemble
def assemble():
    build_decks()
    build_ends()
    build_piers()
    build_lamps()
    build_ground()
    build_canal()
    build_ring()
    build_spokes()
    build_lots()
    build_ground_glyphs()
    build_edge()
    build_mast()
    build_tank()
    build_camp()
    build_yards()
    build_sheds()
    build_canal_dressing()
    build_plazas()
    build_wrecks()
    build_gantries()
    build_gridlock()
    build_gameplay()
    if DECALS:
        put(mf.concat(DECALS), spray, None, shadows=False)
    flush_bins()


assemble()


# =============================================================================================== build
def preview_shots():
    W, H = 1600, 900
    return [
        {"name": "01-overhead", "ortho": True, "position": [0, 400, 0], "yaw": 0, "pitch": 90, "orthoSize": 400,
         "width": 1400, "height": 1400, "fog": False},
        {"name": "02-iso-aerial", "position": [0, 330, -560], "lookAt": [0, 30, 0], "fov": 50, "width": W, "height": H, "fog": False},
        {"name": "03-warmup-eye", "position": [WARM[0], WARM[1] + 1.6, WARM[2]], "yaw": 90, "pitch": 3, "fov": 90, "width": W, "height": H},
        {"name": "04-team1-eye", "position": [TEAM1[0][0], Y_NS + 1.66, TEAM1[0][2]], "yaw": 180, "pitch": 3, "fov": 90, "width": W, "height": H},
        {"name": "17-mast-lookout", "position": [FFA_MAST[0][0], FFA_MAST[0][1] + 1.6, FFA_MAST[0][2]], "yaw": FFA_MAST[1], "pitch": 3, "fov": 90, "width": W, "height": H},
        {"name": "05-stack-from-camp", "position": [-52, 1.7, -58], "lookAt": [0, 40, 0], "fov": 90, "width": W, "height": H},
        {"name": "06-under-ew", "position": [-150, 7, 0.0], "lookAt": [0, 9, 0], "fov": 90, "width": W, "height": H},
        {"name": "07-g1-lip", "position": [-262, Y_EW + 1.7, -6], "lookAt": [-170, Y_EW, 0], "fov": 90, "width": W, "height": H},
        {"name": "08-g5-top", "position": list(F_WN.point(F_WN.gaps[0]["s0"] - 16.0, 0.0, 1.7)), "lookAt": list(F_WN.point(F_WN.gaps[0]["s1"] + 6.0, 0.0, 2.0)), "fov": 90, "width": W, "height": H},
        {"name": "09-g3-over-camp", "position": list(F_SW.point(F_SW.gaps[0]["s0"] - 14.0, 0.0, 1.7)), "lookAt": list(F_SW.point(F_SW.gaps[0]["s1"] + 6.0, 0.0, 2.0)), "fov": 90, "width": W, "height": H},
        {"name": "10-canal-run", "position": list(canal_point(-150.0, 0.0, -3.0)), "lookAt": list(canal_point(60.0, 0.0, -3.0)), "fov": 90, "width": W, "height": H},
        {"name": "11-flyover-bank", "position": list(F_ES.point(FLY_L1 + 30.0, 0.0, 3.0)), "lookAt": list(F_ES.point(FLY_L1 + 110.0, 0.0, 2.0)), "fov": 90, "width": W, "height": H},
        {"name": "12-aerial-nw", "position": [-330, 150, 330], "lookAt": [0, 30, 0], "fov": 60, "width": W, "height": H, "fog": False},
        {"name": "13-aerial-low-east", "position": [300, 60, -120], "lookAt": [0, 40, 0], "fov": 70, "width": W, "height": H, "fog": False},
        {"name": "14-fall-g2", "position": [22, 1.7, 246], "lookAt": [0, 22, 170], "fov": 90, "width": W, "height": H},
        {"name": "15-ring-road", "position": [200, 2.0, 215], "lookAt": [120, 3, 268], "fov": 90, "width": W, "height": H},
        {"name": "16-centre-top", "position": [-30, 120, -30], "lookAt": [10, 30, 10], "fov": 80, "width": W, "height": H, "fog": False},
    ]


def glide_gap_report():
    """Each snapped span: can it be glided, and does a sky road laid on one pass still stand for the next?
    The glide is the game's own model (FlightMachine.FlyAirplane: trim -4.5 deg, lift, induced + parasitic drag, coast
    decay above 38 m/s), flown hands-off from the lip at the 12 m/s entry speed with the head on the far lip."""
    out = []
    RAD = math.pi / 180.0
    for d in DECKS:
        for g in d.gaps:
            for (sa, sb, sign) in ((g["s0"], g["s1"], 1.0), (g["s1"], g["s0"], -1.0)):
                p0 = d.point(sa, 0.0, 0.0) + np.array([0.0, 1.0, 0.0]); p1 = d.point(sb + sign * 4.0, 0.0, 0.0)
                L = float(np.linalg.norm((p1 - p0)[[0, 2]]))
                best = None
                for v0 in (12.0, 39.0):
                    pos = p0.copy(); speed = v0; pitch = math.atan2(float(d.y([sa])[0] - d.y([sa - sign * 1.0])[0]) * sign, 1.0)
                    hd = unit((p1 - p0) * [1, 0, 1])
                    t = 0.0; dt = 0.0125
                    while t < 20.0:
                        dx = float(np.linalg.norm((p1 - pos)[[0, 2]]))
                        if float((p1 - pos) @ hd) <= 0:
                            break
                        head = math.atan2(p1[1] + 1.5 - pos[1], max(dx, 1.0))
                        trim = -4.5 * RAD * (1 - min(abs(head) / 0.20, 1.0))
                        target = min(max(head + trim, -68 * RAD), 62 * RAD)
                        q = min(max(speed / 13.5, 0.0), 1.5); lift = min(1.0, q * q)
                        rate = (38 + 98 * min(max(speed / 28.0, 0), 1)) * RAD
                        cmd = target
                        if speed < 10.5:
                            sb_ = 1 - min(max((speed - 5) / 5.5, 0), 1)
                            cmd = target + (-18 * RAD - target) * sb_
                        dp = min(max(cmd - pitch, -rate * dt), rate * dt)
                        drop = (1 - lift) * (G * math.cos(pitch) / max(speed, 5.5)) * dt
                        prev = pitch
                        pitch = min(max(pitch + dp - drop, -72 * RAD), 65 * RAD)
                        pull = abs(pitch - prev) / dt
                        load = max(0.15, math.cos(pitch) + pull * speed / G * 0.45)
                        acc = -G * math.sin(pitch) - 0.00032 * speed * speed - 0.055 * load * load / max(speed, 8.5) - 0.45 * max(0.0, speed - 38.0)
                        speed = min(max(speed + acc * dt, 0.0), 72.0)
                        pos = pos + (hd * math.cos(pitch) + np.array([0, math.sin(pitch), 0])) * speed * dt
                        t += dt
                    best = (v0, pos[1] - 1.0 - p1[1], t, speed) if best is None else best + (v0, pos[1] - 1.0 - p1[1], t, speed)
                run = L / 9.2
                out.append("%s %-7s %s  %5.1f m, lips y %5.1f -> %5.1f | glide from 12 m/s: feet %+5.1f m over the far deck after %4.1f s (%4.1f m/s) | "
                           "from 39 m/s: %+5.1f m after %4.1f s | on a road: %4.1f s at a 9.2 m/s jog (road stands 28 s, so %4.1f s to turn back)" % (
                               g["name"], d.name, "forward " if sign > 0 else "backward", L, p0[1] - 1.0, p1[1], best[1], best[2], best[3], best[5], best[6],
                               run, 28.0 - best[6] - run))
    return out


if __name__ == "__main__":
    sys.path.insert(0, KIT)
    import forge_install
    if not FAST:
        s.bake_ao(rays=12, radius=4.0, strength=0.6)
    sky_cache = os.path.join(STAGE, SKY_FILE)
    sky_key = os.path.join(STAGE, "sky.key")
    import inspect
    key = hashlib.sha1((inspect.getsource(paint_sky) + repr((MOON_AZ, MOON_EL, HORIZON))).encode()).hexdigest()
    os.makedirs(STAGE, exist_ok=True)
    if not (os.path.exists(sky_cache) and os.path.exists(sky_key) and open(sky_key).read() == key):
        paint_sky(sky_cache)
        open(sky_key, "w").write(key)
    real_validate = s.validate
    s.validate = lambda: ([], [])                        # the sky file is added after build(); validated just below
    out = s.build(OUT, cell=-1)
    s.validate = real_validate
    shutil.copyfile(sky_cache, os.path.join(out, SKY_FILE))
    # Warp Speed scales its auto-placed boost pads, launchers and rings by this (R27ForgeGameplay.boostDensity, 1-3).
    # The scene writer has no setter, so the staged file is patched here, before validation and before the seal.
    gp_path = os.path.join(out, "gameplay.json")
    gp = json.load(open(gp_path))
    gp["boostDensity"] = BOOST_DENSITY
    with open(gp_path, "w") as f:
        json.dump(gp, f, indent=1)
    errors, warnings_ = forge_install.validate(out)
    for w in warnings_:
        if "exceeds boundsMin/boundsMax" not in w:      # the mainlines and the tower blocks run on past the play square
            print("  validate warning:", w)
    for e in errors:
        print("  VALIDATE ERROR:", e)
    st = {k: v for k, v in s.stats.items() if k != "perMaterial"}
    print(json.dumps(st))
    print("per material:", json.dumps(s.stats.get("perMaterial", {})))
    os.makedirs(PREVIEWS, exist_ok=True)
    if "simulate_pads" in globals():
        report = simulate_pads(out)
        with open(os.path.join(EVIDENCE, "pad-trajectories.txt"), "w") as f:
            f.write("SODIUM KNOT jump pads, flown with Warp Speed gravity 9.8 m/s^2 + descent drag against the built collision (feet +1 m start)\n")
            f.write("\n".join(report) + "\n")
        print("\n".join(report))
    gaps = glide_gap_report()
    with open(os.path.join(EVIDENCE, "gap-crossings.txt"), "w") as f:
        f.write("SODIUM KNOT snapped spans: glide and sky-road crossing (FlightMachine glide model, SpeedSkyRoads Lifetime 28 s)\n")
        f.write("\n".join(gaps) + "\n")
    print("\n".join(gaps))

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
            sh.fog = None                                 # forge geometry gets no distance fog in Warp Speed
            img, _, _, _ = sh.render(shot, int(shot["width"] * sc), int(shot["height"] * sc))
            sh.fog = keep
            im = Image.fromarray((img * 255 + 0.5).astype(np.uint8))
            im.save(os.path.join(PREVIEWS, shot["name"] + ".png"))
            if shot["name"] == "02-iso-aerial":
                im.convert("RGB").resize((512, 288), Image.LANCZOS).save(os.path.join(out, "preview.jpg"), quality=86)
            print("preview", shot["name"])
        cap_img = os.path.join(EVIDENCE, "capture", "010-warmup-eye.png")
        if os.path.exists(cap_img):       # the picker thumbnail is the game's own render of the warm-up view when one exists
            Image.open(cap_img).convert("RGB").resize((512, 288), Image.LANCZOS).save(os.path.join(out, "preview.jpg"), quality=86)
            print("preview.jpg from the in-game warm-up capture")
    if "--check" in sys.argv:
        from mapforge.check import check_folder
        check_folder(out, os.path.join(STAGE, "check"))

    # ------------------------------------------------------------------ install into SPEED (sealed, indexed, .meta)
    if "--install" in sys.argv:
        if errors:
            raise SystemExit("validate errors:\n  " + "\n  ".join(errors))
        if not os.path.exists(os.path.join(out, "preview.jpg")):
            raise SystemExit("no preview.jpg in the staged folder: run the full preview set (no --shots, no --no-preview) before installing")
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
            return hashlib.md5(("speed-forge-sodium-knot/" + rel).encode()).hexdigest()

        FILE_META = "fileFormatVersion: 2\nguid: %s\nDefaultImporter:\n  externalObjects: {}\n  userData: \n  assetBundleName: \n  assetBundleVariant: \n"
        DIR_META = "fileFormatVersion: 2\nguid: %s\nfolderAsset: yes\nDefaultImporter:\n  externalObjects: {}\n  userData: \n  assetBundleName: \n  assetBundleVariant: \n"
        for f in sorted(os.listdir(dest)):
            m = f + ".meta"
            with open(os.path.join(dest, m), "w") as h:
                h.write(old_meta.get(m) or FILE_META % guid(f))
        if not os.path.exists(dest + ".meta"):
            with open(dest + ".meta", "w") as h:
                h.write(DIR_META % guid(""))
        # The index is shared with other map agents: re-read it now, change only this map's row as text (every other
        # byte stays), and swap the file in one step. The default map (row 0) is never touched.
        index_path = os.path.join(MAPS, "forge-index.json")
        text = open(index_path).read()
        index = json.loads(text)
        sealed = json.load(open(os.path.join(dest, "map.json")))
        row = {"id": MAP_ID, "title": TITLE, "creator": sealed["forge"]["creator"], "folder": "Maps/forge-" + SLUG,
               "manifestSha256": digest}
        row_text = "  {\n" + ",\n".join('   %s: %s' % (json.dumps(k), json.dumps(v)) for k, v in row.items()) + "\n  }"
        ids = [r.get("id") for r in index["maps"]]
        if MAP_ID in ids:
            import re
            pat = re.compile(r'(\{\s*"id": "%s",.*?"manifestSha256": ")[0-9a-f]{64}(")' % re.escape(MAP_ID), re.S)
            new_text, n_sub = pat.subn(lambda mo: mo.group(1) + digest + mo.group(2), text)
            if n_sub != 1:
                raise SystemExit("forge-index.json: could not find this map's row to update")
        else:
            import time as _t
            bdir = os.path.join(os.path.dirname(EVIDENCE), "backup")           # never next to the index: StreamingAssets ships in the APK
            os.makedirs(bdir, exist_ok=True)
            shutil.copyfile(index_path, os.path.join(bdir, "forge-index.json." + _t.strftime("%Y%m%d_%H%M") + ".before-sodium-knot.bak"))
            first_end = text.index("\n  },\n", text.index('"maps": [')) + len("\n  },\n")      # just after row 0
            new_text = text[:first_end] + row_text + ",\n" + text[first_end:]
        after = json.loads(new_text)
        others_before = [r for r in index["maps"] if r.get("id") != MAP_ID]
        others_after = [r for r in after["maps"] if r.get("id") != MAP_ID]
        mine = [r for r in after["maps"] if r.get("id") == MAP_ID]
        if others_before != others_after or mine != [row] or after["maps"][0] != index["maps"][0] or {k: v for k, v in after.items() if k != "maps"} != {k: v for k, v in index.items() if k != "maps"}:
            raise SystemExit("forge-index.json: the edit would change something besides this map's row; nothing written")
        if open(index_path).read() != text:
            raise SystemExit("forge-index.json changed while installing (another agent): run again")
        with open(index_path + ".tmp", "w") as h:
            h.write(new_text)
        os.replace(index_path + ".tmp", index_path)
        print("[sodium-knot] installed %s  manifestSha256=%s  (%d files)" % (dest, digest, len([f for f in os.listdir(dest) if not f.endswith(".meta")])))
