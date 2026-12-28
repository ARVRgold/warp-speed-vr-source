#!/usr/bin/env python3
"""SPILLWAY (forge:spillway) - Warp Speed flight map: a cracked 170 m arch dam at dawn. The jetpack is off in its
host preset (GRAVITY RUN), so height is the only fuel.

  the crest road            640 m run across the dam under two portal cranes; the Breach cuts it
  the face                  170 m concave concrete wall: galleries at 60 and 115 m, the Weeping Eye, the tar tongue
  two intake wells          flared open shafts in the reservoir: drop 100 m, through the dam, out of the powerhouse
  two spillway chutes       35 degree dive lines down the abutments with ski-jump lips
  the drowned town          flooded street run between roofs on the gorge floor
  the cableway              three skips hanging over the gorge = decks in the air
  the Arch                  road bridge closing the rim circuit, a 260 x 80 m gate
  the Cannon                express pad in the powerhouse court: 0 -> 170 m in one launch

    python3 tools/speed-maps/build_spillway.py                 # build + pad check + previews + install into SPEED
    python3 tools/speed-maps/build_spillway.py --no-install    # build + previews only
    python3 tools/speed-maps/build_spillway.py --fast          # no AO bake, half-size previews (iteration)
    python3 tools/speed-maps/build_spillway.py --check         # also run mapforge.check
    python3 tools/speed-maps/build_spillway.py --shots=02,05   # only these previews

Run it under the memory cap: systemd-run --user --scope -p MemoryMax=6G -p MemorySwapMax=0 python3 ...

Uses the mapforge toolkit (~/ashfall/tools/mapforge) read-only and never its install(); this script seals and indexes
the map inside the SPEED checkout itself (a new row after row 0, inserted as exact bytes). Warp Speed gravity is 9.8
both ways and a pad launch holds its velocity for 0.3 s before gravity acts; every pad arc is solved and flown with
that rule.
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
SLUG, MAP_ID, TITLE, CREATOR = "spillway", "forge:spillway", "SPILLWAY", "SPEED"
STAGE = os.path.join(HERE, "build", SLUG)                # gitignored staging (build/ is ignored repo-wide)
OUT = os.path.join(STAGE, "forge-" + SLUG)
EVIDENCE = os.path.expanduser("~/ashfall/campaign/speed/maps/" + SLUG)
PREVIEWS = os.path.join(EVIDENCE, "previews")
G = 9.8
LAUNCH_FREE = 0.3                                        # s of constant velocity after a pad launch (FlightMachine.Launch)
BOOST_DENSITY = 2.3                                      # play area / SCREAMLINE's 211,600 m2
TEXREV = 1
FAST = "--fast" in sys.argv
XB, ZB = 320.0, 380.0                                    # play rectangle is -XB..XB, -ZB..ZB
SUN_AZ, SUN_EL = 162.0, 21.0
MOON_AZ, MOON_EL = 344.0, 14.5
FOG = (0.78, 0.63, 0.62)                                 # the haze line at the horizon
CREST = 170.0
ARC_C = (0.0, -210.0)
ARC_R = 250.0
SILT_Y = 150.0
FLOOD_Y = 0.0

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


def box_between(p0, p1, w, h=None):
    """A square bar from p0 to p1 (made of one mf.box, so it can take a box collider)."""
    p0 = np.asarray(p0, float); p1 = np.asarray(p1, float)
    return mf.beam(tuple(p0), tuple(p1), w, h if h is not None else w)


def resample(path, ds):
    """Uniform arc-length resampling of an open polyline."""
    p = np.asarray(path, float)
    seg = np.linalg.norm(np.diff(p, axis=0), axis=1)
    sl = np.concatenate([[0], np.cumsum(seg)])
    n = max(2, int(round(sl[-1] / ds)) + 1)
    t = np.linspace(0, sl[-1], n)
    return np.stack([np.interp(t, sl, p[:, k]) for k in range(3)], 1)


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


def path_frames(path, up=(0.0, 1.0, 0.0)):
    """(side, normal) frames for a polyline: side is horizontal-ish, normal is perpendicular to the path, near up."""
    p = np.asarray(path, float)
    t = np.gradient(p, axis=0)
    t /= np.maximum(np.linalg.norm(t, axis=1, keepdims=True), 1e-9)
    upv = np.asarray(up, float)
    b = np.cross(upv[None], t)
    b /= np.maximum(np.linalg.norm(b, axis=1, keepdims=True), 1e-9)
    n = np.cross(t, b)
    return b, n


def path_sweep(path, prof, closed_profile=True, orient="poly", **kw):
    p = np.asarray(path, float)
    b, n = path_frames(p)
    return frame_sweep(p, prof, b, n, closed_profile, orient, **kw)


# --------------------------------------------------------------------------- the dam's arc
def arc_pt(phi_deg, r=ARC_R, y=0.0):
    a = math.radians(phi_deg)
    return np.array([r * math.sin(a), y, ARC_C[1] + r * math.cos(a)])


def arc_dir(phi_deg):
    """(radial out, tangent toward +phi = toward +x at the crown)."""
    a = math.radians(phi_deg)
    return np.array([math.sin(a), 0.0, math.cos(a)]), np.array([math.cos(a), 0.0, -math.sin(a)])


def arc_path(phi0, phi1, r=ARC_R, y=0.0, step=7.0):
    n = max(2, int(math.ceil(abs(math.radians(phi1 - phi0)) * r / step)) + 1)
    ph = np.linspace(phi0, phi1, n)
    a = np.radians(ph)
    path = np.stack([r * np.sin(a), np.full(n, y), ARC_C[1] + r * np.cos(a)], 1)
    b = np.stack([np.sin(a), np.zeros(n), np.cos(a)], 1)
    return path, b, np.tile(np.array([0.0, 1.0, 0.0]), (n, 1)), ph


def arc_sweep(prof, phi0, phi1, closed_profile=True, orient="poly", step=7.0, **kw):
    """Sweep a profile [(r - ARC_R, y)...] round the dam's arc from phi0 to phi1 (degrees from north, + = east)."""
    path, b, n, _ = arc_path(phi0, phi1, step=step)
    return frame_sweep(path, prof, b, n, closed_profile, orient, **kw)


def face_r(y):
    """Radius of the downstream face at height y (battered 0.2: 41 m forward at the base)."""
    return ARC_R - 7.0 - 0.2 * (CREST - np.asarray(y, float))


def up_r(y):
    return ARC_R + 7.0 + 0.03 * (CREST - np.asarray(y, float))


def face_pt(phi_deg, y, off=0.0):
    """Point on the downstream face; off > 0 is out into the gorge (toward the arc centre)."""
    return arc_pt(phi_deg, float(face_r(y)) - off, y)


def wall_half(y):
    """Half-width of the gorge at height y (matches the terrain's wall profile)."""
    return 55.0 + 145.0 * np.clip(np.asarray(y, float) / CREST, 0, 1) ** (1 / 0.9)


def face_phi_max(y, inset=0.0):
    """Angle at which the downstream face runs into the gorge wall at height y."""
    return math.degrees(math.asin(min(0.999, (float(wall_half(y)) - inset) / float(face_r(y)))))


# =============================================================================================== custom textures
def _dam_concrete(size=512, seed=0, color="#9a938b", dark="#2c282b", rev=TEXREV, **_):
    """Board-formed dam concrete after decades of weather: lift joints you can only just see, form-board grain, black
    seep runs of every length, pale lime bloom under them, rust flecks. V (rows) is down the face."""
    X, Y = nz.grid(size)
    m = tg.n01(size, 4, 5, seed, warp=0.6)
    big = tg.n01(size, 2, 3, seed + 11, warp=0.9)
    fine = tg.n01(size, 30, 3, seed + 1)
    jd = np.abs((Y * 4 + 0.012 * np.sin(X * 2 * np.pi * 3)) % 1 - 0.5)
    joint = tg.smooth(0.47, 0.5, jd)
    board = 0.5 + 0.5 * np.sin(Y * 2 * np.pi * 32 + 2.0 * fine)                             # form boards
    run = tg.norm(nz.fbm2(X * 16, Y * 1.0, 4, seed=seed + 3, period=16))                    # columns
    run2 = tg.norm(nz.fbm2(X * 41, Y * 0.5, 3, seed=seed + 13, period=41))                  # hair-thin runs
    gate = tg.smooth(0.42, 0.78, tg.n01(size, 3, 3, seed + 4, warp=0.8))                    # where it seeps at all
    below = 1 - ((Y * 4) % 1)                                                               # 1 just under a joint
    seep = np.clip(tg.smooth(0.5, 0.86, run) * gate * (0.45 + 0.55 * below) + 0.6 * tg.smooth(0.62, 0.9, run2) * (0.3 + 0.7 * gate), 0, 1)
    bloom = tg.smooth(0.42, 0.7, tg.norm(nz.fbm2(X * 9, Y * 1.0, 3, seed=seed + 6, period=9))) * gate * below ** 2
    rust = tg.smooth(0.72, 0.86, tg.n01(size, 9, 3, seed + 8, warp=0.6)) * tg.smooth(0.4, 0.8, run)
    cr = tg._cracks(size, seed + 7, density=5, width=0.004)
    a = tg.rgb(color) * (0.80 + 0.22 * m[..., None]) * (0.90 + 0.16 * big[..., None]) * (0.95 + 0.07 * fine[..., None]) \
        * (0.97 + 0.05 * board[..., None])
    a = tg.mix(a, tg.rgb("#d6d0c2") * np.ones_like(a), bloom * 0.22)
    a = tg.mix(a, tg.rgb("#7a4a30") * np.ones_like(a), rust * 0.5)
    a = tg.mix(a, tg.rgb(dark) * np.ones_like(a), np.clip(seep * 0.5, 0, 1))
    a = a * (1 - 0.22 * joint[..., None]) * (1 - 0.5 * cr[..., None])
    h = 0.4 * m + 0.2 * fine + 0.12 * board - 0.8 * joint - 0.6 * cr
    return tg.out(a, h, 0.86 - 0.22 * seep, 0.0, 1 - 0.25 * joint - 0.3 * cr)


def _strata(size=512, seed=0, colors=("#6e6170", "#8d7a80", "#574b5c", "#a08a86", "#665a68"), rev=TEXREV, **_):
    """Bedded gorge rock for world mapping: seven beds of very different thickness that wander, seams that come and
    go, a few cracks. Nothing regular: from across the gorge it has to read as layers, not as tiles."""
    X, Y = nz.grid(size)
    wob = nz.tile_fbm(size, 2, 4, seed=seed) * 0.07 + nz.tile_fbm(size, 7, 3, seed=seed + 9) * 0.012
    yy = np.mod(Y + wob, 1.0)
    cuts = np.array([0.0, 0.07, 0.25, 0.31, 0.52, 0.60, 0.83, 1.0])
    idx = np.clip(np.searchsorted(cuts, yy, side="right") - 1, 0, len(cuts) - 2)
    d_edge = np.minimum(yy - cuts[idx], cuts[idx + 1] - yy)
    pal = np.array([tg.rgb(c) for c in colors])
    a = pal[np.array([0, 2, 1, 4, 3, 2, 1])[idx]]
    grain = tg.n01(size, 24, 4, seed + 1)
    m = tg.n01(size, 3, 5, seed + 2, warp=0.9)
    gate = 0.25 + 0.75 * tg.smooth(0.3, 0.7, tg.n01(size, 3, 3, seed + 4))
    edge = (1 - tg.smooth(0.0, 0.014, d_edge)) * gate
    cr = tg._cracks(size, seed + 7, density=4, width=0.004)
    a = a * (0.80 + 0.22 * grain[..., None] + 0.18 * m[..., None]) * (1 - 0.3 * edge[..., None]) * (1 - 0.35 * cr[..., None])
    h = m * 0.45 + grain * 0.25 - edge * 0.6 - cr * 0.5
    return tg.out(a, h, 0.9, 0.0, 1 - 0.35 * edge)


def _road(size=512, seed=0, color="#4b4649", rev=TEXREV, **_):
    """The crest road and every flat roof: dark worn asphalt, tar-filled cracks, repair patches, pale wear, oil. Flat:
    the low sun must not turn the aggregate into dimples."""
    m = tg.n01(size, 4, 5, seed, warp=0.7)
    fine = tg.n01(size, 48, 3, seed + 1)
    cr = tg._cracks(size, seed + 2, density=7, width=0.006)
    patch = tg.smooth(0.62, 0.66, tg.n01(size, 2, 2, seed + 3, warp=0.3))
    wear = tg.smooth(0.5, 0.9, tg.n01(size, 3, 4, seed + 4, warp=1.0))
    oil = tg.smooth(0.72, 0.9, tg.n01(size, 5, 3, seed + 5, warp=0.5))
    a = tg.rgb(color) * (0.8 + 0.3 * m[..., None]) * (0.9 + 0.2 * fine[..., None])
    a = tg.mix(a, tg.rgb("#7d7471") * np.ones_like(a), wear * 0.45)
    a = tg.mix(a, tg.rgb("#2a272b") * np.ones_like(a), patch * 0.6)
    a = tg.mix(a, tg.rgb("#1a181c") * np.ones_like(a), np.clip(cr * 0.9 + oil * 0.5, 0, 1))
    h = 0.3 * m + 0.2 * fine - 0.6 * cr + 0.15 * patch
    return tg.out(a, h, 0.85 - 0.25 * oil - 0.2 * patch, 0.0, 1 - 0.3 * cr)


def _scrub(size=512, seed=0, color="#5f5557", pale="#8a7c74", tuft="#2c302c", rev=TEXREV, **_):
    """Rim ground: dark dry earth, pale dust in the hollows, gravel, black scrub tufts, fine cracks."""
    m = tg.n01(size, 3, 5, seed, warp=0.8)
    fine = tg.n01(size, 40, 3, seed + 1)
    f1, f2, _ = nz.tile_worley(size, 14, seed + 2)
    cr = (1 - tg.smooth(0.0, 0.05, f2 - f1)) * tg.smooth(0.45, 0.7, tg.n01(size, 3, 3, seed + 3))
    g1, _, _ = nz.tile_worley(size, 46, seed + 4)
    stone = (1 - tg.smooth(0.06, 0.16, g1)) * tg.smooth(0.5, 0.75, tg.n01(size, 6, 3, seed + 5))
    t1, _, _ = nz.tile_worley(size, 7, seed + 6)
    tuft_ = (1 - tg.smooth(0.12, 0.30, t1 + 0.12 * (fine - 0.5))) * tg.smooth(0.35, 0.6, tg.n01(size, 4, 3, seed + 7))
    a = tg.rgb(color) * (0.78 + 0.3 * m[..., None]) * (0.92 + 0.14 * fine[..., None])
    a = tg.mix(a, tg.rgb(pale) * np.ones_like(a), tg.smooth(0.55, 0.85, m) * 0.5)
    a = tg.mix(a, tg.rgb("#a39a92") * np.ones_like(a), stone * 0.7)
    a = tg.mix(a, tg.rgb(tuft) * (0.8 + 0.4 * fine[..., None]), tuft_ * 0.85)
    a = a * (1 - 0.5 * cr[..., None])
    h = 0.3 * m + 0.25 * fine + 0.5 * stone + 0.35 * tuft_ - 0.6 * cr
    return tg.out(a, h, 0.92, 0.0, 1 - 0.3 * cr - 0.2 * tuft_)


def _sheet(size=512, seed=0, color="#c9c2b8", rev=TEXREV, **_):
    """Corrugated roofing: ribs along V, lap seams twice a tile, rust that starts under the seams and runs with the
    ribs. Vertex colour paints it."""
    X, Y = nz.grid(size)
    ribs = 0.5 + 0.5 * np.sin(X * 8 * 2 * np.pi)
    m = tg.n01(size, 4, 5, seed)
    run = tg.norm(nz.fbm2(X * 24, Y * 1.2, 3, seed=seed + 2, period=24))
    t = (Y * 2) % 1
    seam = 1 - tg.smooth(0.0, 0.03, np.minimum(t, 1 - t))
    rust = np.clip(tg.smooth(0.45, 0.85, run) * (0.2 + 0.9 * (1 - t) ** 2)
                   + 0.5 * tg.smooth(0.6, 0.8, tg.n01(size, 3, 4, seed + 1, warp=0.6)) * tg.smooth(0.5, 0.9, run), 0, 1)
    a = tg.rgb(color) * (0.80 + 0.24 * ribs[..., None]) * (0.9 + 0.1 * m[..., None])
    a = tg.mix(a, tg.ramp(m, [(0, "#4a2210"), (1, "#8a4a26")]), rust * 0.85)
    a = a * (1 - 0.45 * seam[..., None])
    return tg.out(a, ribs - 0.3 * seam, 0.6 + 0.3 * rust, 0.0)


def _tar(size=512, seed=0, color="#17151b", crust="#322d35", rev=TEXREV, **_):
    """The silted reservoir: glossy black tar with dull crusted plates between the wet seams. Vertex colour paints it."""
    f1, f2, _ = nz.tile_worley(size, 5, seed)
    edge = f2 - f1
    w = tg.n01(size, 6, 3, seed + 3)
    wet = 1 - tg.smooth(0.02, 0.10 + 0.10 * w, edge)                                         # seams between plates
    m = tg.n01(size, 3, 5, seed + 1, warp=0.8)
    plate = tg.smooth(0.45, 0.75, tg.n01(size, 2, 4, seed + 5, warp=1.0)) * (1 - wet)        # some plates are dry crust
    a = tg.rgb(color) * (0.8 + 0.4 * m[..., None])
    a = tg.mix(a, tg.rgb(crust) * (0.8 + 0.4 * m[..., None]), plate * 0.3)
    rough = 0.10 + 0.62 * plate + 0.05 * m
    return tg.out(a, 0.5 * plate - 0.6 * wet + 0.15 * m, rough, 0.0, 1 - 0.2 * wet)


def _mud(size=512, seed=0, color="#b3a493", dark="#5b4f4b", rev=TEXREV, **_):
    """Dried lake-bed mud: pale polygons with dark cracks, salt bloom. Used for the bathtub ring and the gorge bars."""
    f1, f2, _ = nz.tile_worley(size, 9, seed)
    edge = f2 - f1
    cr = 1 - tg.smooth(0.0, 0.07, edge)
    m = tg.n01(size, 4, 5, seed + 1, warp=0.6)
    salt = tg.smooth(0.55, 0.85, tg.n01(size, 3, 4, seed + 2, warp=1.0))
    a = tg.rgb(color) * (0.82 + 0.26 * m[..., None])
    a = tg.mix(a, tg.rgb("#e4dccd") * np.ones_like(a), salt * 0.4)
    a = tg.mix(a, tg.rgb(dark) * np.ones_like(a), cr * 0.8)
    return tg.out(a, 0.4 * m + 0.5 * tg.smooth(0.0, 0.3, edge) - cr, 0.9, 0.0, 1 - 0.4 * cr)


def _paint_steel(size=512, seed=0, color="#d9d2c6", chip="#5a3a2c", rev=TEXREV, **_):
    """Pale machine paint over steel: flecks of rust that gather into runs, a soot film. Vertex colour paints it."""
    X, Y = nz.grid(size)
    m = tg.n01(size, 3, 5, seed, warp=0.5)
    chips = tg.smooth(0.66, 0.80, tg.n01(size, 17, 4, seed + 1, warp=0.5))
    run = tg.norm(nz.fbm2(X * 10, Y * 1.0, 4, seed=seed + 2, period=10))
    runs = tg.smooth(0.34, 0.74, tg.n01(size, 3, 4, seed + 3)) * tg.smooth(0.35, 0.9, run)
    grime_ = tg.smooth(0.45, 0.85, tg.n01(size, 2, 4, seed + 6, warp=1.1))
    a = tg.rgb(color) * (0.80 + 0.22 * m[..., None]) * (1 - 0.13 * grime_[..., None])
    a = tg.mix(a, tg.rgb(chip) * np.ones_like(a), np.clip(chips * (0.35 + 0.9 * runs) + runs * 0.80, 0, 1))
    return tg.out(a, m * 0.15 - chips * 0.5, 0.42 + 0.4 * chips + 0.1 * runs, chips * 0.5, 1 - 0.15 * chips)


def _cloth(size=512, seed=0, color="#d6cab2", stain="#6d5d55", rev=TEXREV, **_):
    """Squatters' banner cloth: plain, weather-stained, run marks down it. Vertex colour gives each banner its block."""
    X, Y = nz.grid(size)
    m = tg.n01(size, 3, 5, seed, warp=0.6)
    streak = tg.norm(nz.fbm2(X * 9, Y * 1.0, 4, seed=seed + 3, period=9))
    stain_m = tg.smooth(0.55, 0.85, tg.n01(size, 2, 4, seed + 5, warp=1.0)) * (0.5 + 0.5 * streak)
    fold = 0.5 + 0.5 * np.sin((X + 0.02 * streak) * 2 * np.pi * 6)
    a = tg.rgb(color) * (0.84 + 0.18 * m[..., None]) * (0.92 + 0.10 * fold[..., None])
    a = tg.mix(a, tg.rgb(stain) * np.ones_like(a), stain_m * 0.55)
    a = a * (1 - 0.28 * (tg.smooth(0.55, 0.9, tg.n01(size, 3, 4, seed + 9, warp=1.2)) * (0.2 + 0.8 * streak))[..., None])
    return tg.out(a, 0.3 * m + 0.4 * fold, 0.88, 0.0, 0.9 + 0.1 * m)


def _plaster(size=512, seed=0, color="#c9bfb0", dirt="#4b423f", rev=TEXREV, **_):
    """Company-town render: stained plaster with a dark tide band in the lowest quarter (V = down) and fallen patches
    showing brick. Vertex colour gives each house its tone."""
    X, Y = nz.grid(size)
    m = tg.n01(size, 4, 5, seed, warp=0.6)
    run = tg.norm(nz.fbm2(X * 12, Y * 1.0, 4, seed=seed + 3, period=12))
    streak = tg.smooth(0.5, 0.9, run) * tg.smooth(0.4, 0.8, tg.n01(size, 3, 3, seed + 4))
    patch = tg.smooth(0.62, 0.72, tg.n01(size, 3, 4, seed + 5, warp=1.2))
    bx = np.abs(((X * 12) % 1) - 0.5); by = np.abs(((Y * 24 + 0.5 * (np.floor(X * 12) % 2)) % 1) - 0.5)
    mortar = tg.smooth(0.40, 0.5, np.maximum(bx, by))
    brick = tg.rgb("#7c4a3b") * (0.8 + 0.3 * tg.n01(size, 12, 2, seed + 6)[..., None])
    brick = tg.mix(brick, tg.rgb("#8f887e") * np.ones_like(brick), mortar * 0.7)
    a = tg.rgb(color) * (0.82 + 0.24 * m[..., None])
    a = tg.mix(a, tg.rgb(dirt) * np.ones_like(a), np.clip(streak * 0.6, 0, 1))
    a = tg.mix(a, brick, patch)
    return tg.out(a, 0.3 * m - 0.3 * patch - 0.4 * mortar * patch, 0.9, 0.0, 1 - 0.2 * patch)


SPRAY_COLS = ["#ff2e88", "#c8ff2e", "#efe6d2", "#151217", "#7dffd0", "#ffb03a"]      # pink, volt, bone, soot, mint, amber


def _spray(size=1024, seed=0, rev=TEXREV, **_):
    """Atlas (4 x 4 cells) of sprayed marks, no letters or numbers. The top two rows and the lower-left block hold 12
    small glyphs; the lower-right 2 x 2 block is one big mural, the Weeping Eye. Alpha is the stencil."""
    from PIL import Image, ImageDraw, ImageFilter
    cell = size // 4
    r2 = np.random.default_rng(seed + 5)
    alb = np.zeros((size, size, 3)); alpha = np.zeros((size, size)); emi = np.zeros((size, size, 3))
    glyphs = [(0, "skull"), (1, "cross"), (2, "crown"), (5, "bolt"),
              (4, "drop"), (1, "arrow"), (0, "spiral"), (2, "teeth"),
              (3, "seep"), (3, "seep2"), None, None,
              (2, "hand"), (1, "chevrons"), None, None]

    def stencil(S, draw):
        im = Image.new("L", (S, S), 0); d = ImageDraw.Draw(im)
        draw(d, S)
        return im

    def finish(im, S, cs, k, soft_only=False, drips=True):
        """Blur, shrink to cs px, add overspray speckle and (optionally) paint runs."""
        if drips:
            d = ImageDraw.Draw(im)
            arr0 = np.asarray(im)
            for _i in range(5):
                x = int(r2.uniform(0.25, 0.75) * S); colm = np.flatnonzero(arr0[:, x] > 128)
                if len(colm):
                    y0 = colm[-1]; ln = int(r2.uniform(0.04, 0.16) * S); ww = int(S * r2.uniform(0.010, 0.02))
                    y1 = min(y0 + ln, int(S * 0.95))
                    if y1 > y0:
                        d.rounded_rectangle([x - ww, y0 - 4, x + ww, y1], radius=ww, fill=255)
        im = im.filter(ImageFilter.GaussianBlur(S * 0.006)).resize((cs, cs), Image.LANCZOS)
        a = np.asarray(im, np.float64) / 255.0
        nse = tg.n01(cs, 48, 2, seed + 17 * k)
        blot = tg.n01(cs, 6, 3, seed + 31 * k)
        soft = np.asarray(Image.fromarray((a * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(cs * 0.03)), np.float64) / 255.0
        if soft_only:
            a = np.clip(soft * 1.5 * (0.35 + 0.9 * blot), 0, 1)
        else:                                        # smooth alpha: the cutoff contour stays a clean curve when magnified
            a = np.clip(a * (0.80 + 0.45 * blot) + soft * 0.22, 0, 1)
        yy, xx = np.mgrid[0:cs, 0:cs] / float(cs)
        a = a * np.clip(np.minimum(np.minimum(xx, 1 - xx), np.minimum(yy, 1 - yy)) / 0.04, 0, 1)
        return a, blot

    for k, g in enumerate(glyphs):
        if g is None:
            continue
        ci, name = g
        S = cell * 3
        w = int(S * 0.055)

        def draw(d, S, name=name, w=w):
            def pts(seq):
                return [(S * x, S * y) for x, y in seq]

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
            elif name == "drop":
                ell(0.5, 0.60, 0.2, 0.2)
                d.polygon(pts([(0.5, 0.16), (0.32, 0.54), (0.68, 0.54)]), fill=255)
                ell(0.43, 0.64, 0.05, 0.07, 0)
            elif name == "arrow":
                line([(0.5, 0.84), (0.5, 0.3)], int(w * 1.3))
                d.polygon(pts([(0.5, 0.14), (0.28, 0.4), (0.72, 0.4)]), fill=255)
            elif name == "spiral":
                th = np.linspace(0, 5.2 * np.pi, 120)
                line([(0.5 + (0.03 + 0.021 * t) * math.cos(t), 0.5 + (0.03 + 0.021 * t) * math.sin(t)) for t in th], int(w * 0.9))
            elif name == "teeth":
                d.pieslice([S * 0.14, S * 0.02, S * 0.86, S * 0.74], 8, 172, fill=255)
                for x in np.linspace(0.24, 0.76, 7):
                    d.polygon(pts([(x - 0.035, 0.4), (x + 0.035, 0.4), (x, 0.52)]), fill=0)
            elif name in ("seep", "seep2"):
                for _i in range(7):                                                  # long runs down the cell
                    x = float(r2.uniform(0.3, 0.7)); y0 = float(r2.uniform(0.04, 0.3)); y1 = float(r2.uniform(0.6, 0.96))
                    ww = float(r2.uniform(0.02, 0.06))
                    d.polygon(pts([(x - ww, y0), (x + ww, y0), (x + ww * 0.3, y1), (x - ww * 0.3, y1)]), fill=255)
            elif name == "hand":
                ell(0.5, 0.62, 0.17, 0.2)
                for x, t in ((0.34, 0.3), (0.44, 0.2), (0.55, 0.19), (0.65, 0.27)):
                    line([(x, 0.56), (x, t)], int(w * 1.25))
                line([(0.66, 0.66), (0.8, 0.52)], int(w * 1.25))
            elif name == "chevrons":
                for y in (0.26, 0.46, 0.66):
                    line([(0.24, y + 0.2), (0.5, y), (0.76, y + 0.2)], int(w * 1.1))

        soft = name.startswith("seep")
        a, blot = finish(stencil(S, draw), S, cell, k, soft_only=soft, drips=not soft)
        r, c = divmod(k, 4)
        sl = (slice(r * cell, (r + 1) * cell), slice(c * cell, (c + 1) * cell))
        col = tg.rgb(SPRAY_COLS[ci])
        alb[sl] = col * (0.86 + 0.2 * blot[..., None]); alpha[sl] = a
        if ci in (0, 1, 4, 5):
            emi[sl] = col * 0.30

    # the Weeping Eye, painted to be read from the far end of the gorge: a bone-white eye with a heavy soot outline,
    # lashes and tears, a hot-pink iris and a soot pupil (the tar runs through it)
    big = cell * 2
    S = big * 2

    def eye_layer(part):
        def draw(d, S):
            def pts(seq):
                return [(S * x, S * y) for x, y in seq]
            up = [(0.05, 0.5), (0.2, 0.33), (0.36, 0.24), (0.5, 0.21), (0.64, 0.24), (0.8, 0.33), (0.95, 0.5)]
            lo = [(0.95, 0.5), (0.8, 0.64), (0.64, 0.72), (0.5, 0.75), (0.36, 0.72), (0.2, 0.64), (0.05, 0.5)]
            w = int(S * 0.05)
            if part == "fill":
                d.polygon(pts(up + lo), fill=255)
            elif part == "outline":
                d.line(pts(up + lo + up[:2]), fill=255, width=w, joint="curve")
                for x, y, dx, dy in ((0.2, 0.33, -0.06, -0.11), (0.35, 0.245, -0.035, -0.14), (0.5, 0.21, 0.0, -0.15),
                                     (0.65, 0.245, 0.035, -0.14), (0.8, 0.33, 0.06, -0.11)):
                    d.line(pts([(x, y), (x + dx, y + dy)]), fill=255, width=int(w * 0.9))
                    d.ellipse([S * (x + dx) - w * 0.45, S * (y + dy) - w * 0.45, S * (x + dx) + w * 0.45, S * (y + dy) + w * 0.45], fill=255)
                for x, y0, y1 in ((0.30, 0.70, 0.86), (0.40, 0.73, 0.95), (0.60, 0.73, 0.90), (0.70, 0.70, 0.82)):       # tears
                    d.line(pts([(x, y0), (x, y1)]), fill=255, width=int(w * 0.8))
                    d.ellipse([S * (x - 0.03), S * (y1 - 0.015), S * (x + 0.03), S * (y1 + 0.05)], fill=255)
            elif part == "iris":
                d.ellipse([S * 0.325, S * 0.305, S * 0.675, S * 0.655], fill=255)
            elif part == "ring":
                d.ellipse([S * 0.325, S * 0.305, S * 0.675, S * 0.655], outline=255, width=int(S * 0.022))
                for t in range(0, 360, 30):
                    a_ = math.radians(t)
                    d.line(pts([(0.5 + 0.09 * math.cos(a_), 0.48 + 0.09 * math.sin(a_)),
                                (0.5 + 0.15 * math.cos(a_), 0.48 + 0.15 * math.sin(a_))]), fill=255, width=int(S * 0.014))
            else:
                d.ellipse([S * 0.43, S * 0.41, S * 0.57, S * 0.55], fill=255)
        return finish(stencil(S, draw), S, big, 40 + len(part), drips=(part == "outline"))

    sl = (slice(2 * cell, 4 * cell), slice(2 * cell, 4 * cell))
    a_f, blot = eye_layer("fill"); a_o, _ = eye_layer("outline"); a_i, _ = eye_layer("iris"); a_r, _ = eye_layer("ring"); a_p, _ = eye_layer("pupil")
    col = np.zeros((big, big, 3))
    col[:] = tg.rgb(SPRAY_COLS[2])
    col = tg.mix(col, tg.rgb(SPRAY_COLS[0]) * np.ones_like(col), np.clip(a_i * 3, 0, 1))
    col = tg.mix(col, tg.rgb(SPRAY_COLS[3]) * np.ones_like(col), np.clip(np.maximum(np.maximum(a_o, a_p), a_r) * 3, 0, 1))
    alb[sl] = col * (0.86 + 0.2 * blot[..., None])
    alpha[sl] = np.clip(np.maximum.reduce([a_f, a_o, a_i, a_p]), 0, 1)
    emi[sl] = tg.rgb(SPRAY_COLS[0]) * 0.22 * (np.clip(a_i * 3, 0, 1) * (1 - np.clip(np.maximum(a_r, a_p) * 3, 0, 1)))[..., None]
    return tg.out(alb, alpha * 0.2, 0.7, 0.0, 1.0, emission=emi, alpha=alpha)


GLYPH = {"skull": 0, "cross": 1, "crown": 2, "bolt": 3, "drop": 4, "arrow": 5, "spiral": 6, "teeth": 7, "seep": 8, "seep2": 9,
         "hand": 12, "chevrons": 13}
CUSTOM = {"sp_spray": _spray, "sp_concrete": _dam_concrete, "sp_tar": _tar, "sp_mud": _mud, "sp_paint_steel": _paint_steel,
          "sp_cloth": _cloth, "sp_plaster": _plaster, "sp_strata": _strata, "sp_sheet": _sheet, "sp_scrub": _scrub, "sp_road": _road}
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
    """Original equirectangular sky: a cold dawn. A peach sun low over the lowland in the south-south-east, the pink
    band and the grey earth shadow opposite it, a big pale moon going down in the north-north-west, thin torn cloud
    lit from below, and a far mountain line everywhere but toward the sun. Left edge = north, 1/4 across = east."""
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
    side = 0.5 + 0.5 * (dx * math.sin(math.radians(SUN_AZ)) + dz * math.cos(math.radians(SUN_AZ))) / np.maximum(ce, 1e-6)
    side = smoothstep(0.05, 0.95, side)[..., None]                          # 0 opposite the sun .. 1 toward it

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
    zen = c(0.10, 0.16, 0.34)
    hi_sun, hi_moon = c(0.26, 0.36, 0.56), c(0.15, 0.21, 0.42)
    mid_sun, mid_moon = c(0.72, 0.62, 0.66), c(0.52, 0.42, 0.62)            # the anti-solar side carries the pink band
    low_sun, low_moon = c(1.00, 0.76, 0.52), c(0.44, 0.44, 0.60)            # ... above the grey-blue earth shadow
    e = np.degrees(el)[..., None] * np.ones((1, W, 1))
    t_low = smoothstep(0.0, 7.0, e); t_mid = smoothstep(5.0, 22.0, e); t_hi = smoothstep(26.0, 66.0, e)
    low = low_moon * (1 - side) + low_sun * side
    mid = mid_moon * (1 - side) + mid_sun * side
    hi = hi_moon * (1 - side) + hi_sun * side
    sky = fog * (1 - t_low) + low * t_low
    sky = sky * (1 - t_mid) + mid * t_mid
    sky = sky * (1 - smoothstep(16.0, 44.0, e)) + hi * smoothstep(16.0, 44.0, e)
    sky = sky * (1 - t_hi) + zen * t_hi
    # the pink band (Belt of Venus) opposite the sun, 8-16 degrees up
    belt = np.exp(-((e - 11.5) / 4.5) ** 2) * (1 - side) * 0.55
    sky = sky * (1 - belt) + c(0.93, 0.56, 0.62) * belt
    # a thin sick-green seam above the sun's glow
    seam = np.exp(-((e - 15.0) / 4.0) ** 2) * side * 0.30
    sky = sky * (1 - seam) + c(0.62, 0.84, 0.62) * seam
    glow = (0.50 * np.exp(-(ang_s / 0.40) ** 2) + 0.55 * np.exp(-(ang_s / 0.13) ** 2))[..., None]
    sky = sky + glow * c(1.0, 0.70, 0.42)

    # moon: a full moon going down in the pink band opposite the sunrise, washed out like a day moon and BEHIND the
    # cloud streaks: soft limb, grey seas only a little darker than the disc, no glow
    mr = math.radians(2.7)
    px_ = math.radians(360.0 / W)
    disc = smoothstep(mr + 0.9 * px_, mr - 0.9 * px_, ang_m)
    ea = np.array([math.cos(math.radians(MOON_AZ)), 0.0, -math.sin(math.radians(MOON_AZ))])
    upv = np.cross(mv, ea); upv /= np.linalg.norm(upv)
    mx_ = (dx * ea[0] + dy * ea[1] + dz * ea[2]) / math.sin(mr)
    my_ = (dx * upv[0] + dy * upv[1] + dz * upv[2]) / math.sin(mr)
    limb = np.sqrt(np.clip(1 - mx_ ** 2 - my_ ** 2, 0, 1))
    n_ = nz.fbm2(mx_ * 1.9 + 3.0, my_ * 1.9 - 1.0, 4, seed=53) + 0.5 * nz.fbm2(mx_ * 5.0, my_ * 5.0, 3, seed=57)
    seas = smoothstep(-0.05, 0.4, n_ + 0.2 * (0.6 * my_ + 0.3 * mx_))
    mcol = c(0.98, 0.90, 0.88) * (0.84 + 0.16 * limb[..., None]) * (1 - 0.2 * seas[..., None])
    mcol = sky * 0.3 + mcol * 0.7
    sky = sky * (1 - disc[..., None]) + mcol * disc[..., None]

    # cloud: long thin streaks, squashed in elevation, mostly low; lit pink-gold from below on the sun side
    n1 = sphere_fbm(dx, dy * 6.5, dz, 31)
    n2 = sphere_fbm(dx * 2.3, dy * 10.0, dz * 2.3, 43)
    zone = smoothstep(3.0, 9.0, e[..., 0]) * (1 - smoothstep(30.0, 58.0, e[..., 0]))
    cm = smoothstep(0.02, 0.30, n1 + 0.45 * n2) * zone
    under = np.clip(0.5 - 0.5 * np.gradient(n1 + 0.45 * n2, axis=0) * 60, 0, 1)
    near_sun = np.exp(-(ang_s / 1.3) ** 2)
    cloud_dark = (c(0.20, 0.20, 0.36) * (1 - side) + c(0.34, 0.24, 0.34) * side)
    cloud_lit = (c(0.86, 0.60, 0.68) * (1 - side) + c(1.00, 0.74, 0.52) * side)
    lit = (under * (0.45 + 0.55 * near_sun))[..., None]
    ccol = cloud_dark * (1 - lit) + cloud_lit * lit
    sky = sky * (1 - 0.82 * cm[..., None]) + ccol * (0.82 * cm[..., None])

    r = np.random.default_rng(5)
    stars = (r.random((H, W)) > 0.9995).astype(float) * smoothstep(30.0, 60.0, e[..., 0]) * (1 - side[..., 0]) * (1 - cm)
    sky = sky + stars[..., None] * 0.40

    sd = smoothstep(math.radians(1.9), math.radians(1.5), ang_s)[..., None]
    sky = sky * (1 - sd) + c(1.0, 0.95, 0.80) * sd

    # far mountains: two ranges, the nearer darker; none within 40 degrees of the sun (the lowland the gorge opens on)
    a_deg = np.degrees(az)[0]
    off_sun = np.abs((a_deg - SUN_AZ + 180.0) % 360.0 - 180.0)
    open_ = smoothstep(26.0, 62.0, off_sun)
    r1 = (2.6 + 1.7 * np.abs(np.sin(np.radians(a_deg) * 2.0 + 0.9)) + 1.1 * np.sin(np.radians(a_deg) * 5.0 - 0.4)
          + 0.6 * np.cos(np.radians(a_deg) * 11.0 + 0.7) + 0.35 * np.sin(np.radians(a_deg) * 23.0) + 0.2 * np.sin(np.radians(a_deg) * 47.0 + 1.3))
    r2_ = (1.5 + 1.0 * np.abs(np.sin(np.radians(a_deg) * 3.0 - 0.5)) + 0.7 * np.sin(np.radians(a_deg) * 8.0 + 1.9)
           + 0.4 * np.cos(np.radians(a_deg) * 17.0) + 0.2 * np.sin(np.radians(a_deg) * 37.0))
    r1 = np.maximum(r1, 0.4) * (0.25 + 0.75 * open_); r2_ = np.maximum(r2_, 0.3) * (0.2 + 0.8 * open_)
    ee = e[..., 0]
    far_m = smoothstep(r1[None, :] + 0.12, r1[None, :] - 0.10, ee) * smoothstep(-0.6, 0.0, ee)
    near_m = smoothstep(r2_[None, :] + 0.10, r2_[None, :] - 0.08, ee) * smoothstep(-0.6, 0.0, ee)
    side1 = side[0, :, 0][None, :]
    far_col = (fog * 0.78 + c(0.06, 0.08, 0.18))[None, None, :] * (1 - 0.25 * side1[..., None]) + c(0.30, 0.16, 0.10)[None, None, :] * 0.25 * side1[..., None]
    near_col = (fog * 0.56 + c(0.04, 0.05, 0.14))[None, None, :] * np.ones((1, W, 1))
    sky = sky * (1 - 0.86 * far_m[..., None]) + far_col * (0.86 * far_m[..., None])
    sky = sky * (1 - 0.90 * near_m[..., None]) + near_col * (0.90 * near_m[..., None])

    hz = np.exp(-(e / 1.6) ** 2) * (e >= 0)
    sky = sky * (1 - 0.7 * hz) + (fog * (1 - 0.45 * side) + low_sun * 0.45 * side) * (0.7 * hz)
    below = smoothstep(0.0, -40.0, e)
    ground = fog * (1 - below) + c(0.20, 0.19, 0.25) * below
    sky = np.where(e >= 0, sky, ground)
    sky = np.clip(sky + r.uniform(-0.004, 0.004, sky.shape), 0, 1)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    Image.fromarray((sky * 255 + 0.5).astype(np.uint8), "RGB").save(path, quality=90)
    return sky


# =============================================================================================== scene + materials
s = mf.Scene(SLUG, title=TITLE, creator=CREATOR, env="golden_hour")
s.bounds(-XB, -ZB, XB, ZB)

conc = custom_mat("dam_face_concrete", "sp_concrete", 12.0, bump=0.5, normal=0.6)
rock_m = custom_mat("gorge_strata_rock", "sp_strata", 26.0, bump=0.6, normal=0.7, mapping="world")
rim_m = custom_mat("rim_scrub_soil", "sp_scrub", 9.0, bump=0.5, normal=0.4)
mud_m = custom_mat("lakebed_mud_soil", "sp_mud", 10.0, bump=0.6, normal=0.6)
tar_m = custom_mat("silt_tar_asphalt", "sp_tar", 23.0, bump=0.35, normal=0.25)
soot_m = mf.mat.flat("#131115", roughness=0.94, metallic=0.0, name="tar_run_soot")           # tar that ran down the face: dead matt
road_m = custom_mat("crest_road_asphalt", "sp_road", 8.0, bump=0.4, normal=0.22)
steel = custom_mat("crane_paint_metal", "sp_paint_steel", 5.0, bump=0.4, normal=0.5, metallic=0.25)
scrap = custom_mat("roof_sheet_metal", "sp_sheet", 2.6, bump=0.6, normal=0.6, metallic=0.3, cull="off")                   # vertex colour paints it
plaster = custom_mat("town_wall_plaster", "sp_plaster", 7.0, bump=0.4, normal=0.4)
cloth = custom_mat("banner_cloth_fabric", "sp_cloth", 6.0, bump=0.3, normal=0.3, cull="off")
timber = mf.mat.wood_planks(color="#6c5a4e", dark="#33282a", planks=8, tile=2.4, normal=0.25, name="jetty_timber_wood")
spray = custom_mat("spray_paint_decal", "sp_spray", 1.0, size=1024, normal=0.0, transparency="cutout", alpha_cutoff=0.42,
                   roughness=0.7, emission_map=False, jpg=False)
dark_m = mf.mat.flat("#201d23", roughness=0.55, metallic=0.2, name="black_iron_metal")
water_m = mf.mat.water(color="#56666e", deep="#3c4a54", roughness=0.08, tile=70, normal=0.2, name="flood_water")
volt = mf.mat.neon("#c8ff2e", 1.5, name="pad_jump_glow")
pink = mf.mat.neon("#ff2e88", 1.5, name="neon_hot_pink")
amber = mf.mat.neon("#ffb03a", 1.5, name="strobe_amber")
mint = mf.mat.neon("#7dffd0", 1.3, name="seep_mint_glow")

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
PALE = (1.0, 0.98, 0.95)

TERRAIN = None
GRIMY = set()


def ground_at(x, z):
    """Terrain height, or the flat / flood level where those cover it (arrays)."""
    h = TERRAIN.height_at(x, z)
    return h


def grime(mesh, amt=1.0):
    """Years of seep, soot and rust in the vertex colours: big world-space blotches that go warm-brown, and a dark
    splash band where things meet the ground. Costs no triangles; the textures carry the fine dirt."""
    p = mesh.P.astype(np.float64)
    n1 = nz.fbm2((p[:, 0] + 0.31 * p[:, 1]) / 17.0, (p[:, 2] - 0.27 * p[:, 1]) / 17.0, 3, seed=61)
    n2 = nz.fbm2((p[:, 0] - 0.5 * p[:, 1]) / 4.3, (p[:, 2] + 0.4 * p[:, 1]) / 4.3, 2, seed=67)
    dark = smoothstep(-0.15, 0.55, n1 + 0.35 * n2) * amt
    k = (1 - 0.22 * dark)[:, None] * (1 - dark[:, None] * (1 - np.array([1.0, 0.92, 0.82])))
    if TERRAIN is not None:
        rel = p[:, 1] - TERRAIN.height_at(p[:, 0], p[:, 2])
        splash = (1 - smoothstep(0.1, 2.6, rel)) * (rel > -1.5) * amt
        k = k * (1 - 0.24 * splash)[:, None]
    mesh.C[:, :3] = (mesh.C[:, :3] * k).astype(np.float32)
    return mesh


def add(mesh, mat, collide="mesh", grimy=None, **kw):
    if mesh is None:
        return None
    if grimy or (grimy is None and mat in GRIMY):
        grime(mesh)
    return s.add(mesh, mat, collide=collide, **kw)


GRIMY.update([steel, timber, scrap, conc, plaster, cloth])

# =============================================================================================== environment
SKY_FILE = "sky_spillway.jpg"
s.env.sky(mode="panorama", panorama=SKY_FILE, sunGlow=0.0, energy=1.0, yaw=0.0,
          zenith=(0.10, 0.16, 0.34), horizon=FOG, nadir=(0.20, 0.19, 0.25))
s.env.sun(azimuth=SUN_AZ, elevation=SUN_EL, color="#ffc9a2", intensity=1.3, shadows=True, shadowStrength=0.7)
s.env.ambient(sky="#93a0c8", equator="#8d7f96", ground="#4a4048", intensity=1.2)
s.env.fog(density=0.0012, color=FOG)
s.env.reflections(1.0)
s.env.data["reflections"]["probe"] = [0.0, 330.0, 120.0]         # high over the flat: glossy things mirror the sky only
s.env.light_pool(max=6, distance=60)
s.openness = False                 # Warp Speed's world shader does not read baked openness; vertex alpha stays 1
SUN_DIR = np.array(s.env.sun_dir())

# =============================================================================================== layout
T_SIZE, T_RES = 1664.0, 4.0                       # terrain square -832..832 at 4 m
INNER = (-320.0, -448.0, 320.0, 448.0)            # fine part (the play rectangle and a margin); the rest is 64 m cells
OUTER_LOD = 4
MESH_INNER = (INNER[0] + 4.0, INNER[1] + 4.0, INNER[2], INNER[3])    # the kit snaps an on-grid lower bound one coarse cell further out
WELLS = [(-48.0, 75.0), (48.0, 75.0)]             # intake wells (x, z)
WELL_R = 8.0                                      # 16 m shaft
WELL_WALL_R = WELL_R + 1.0
WELL_LIP_R = WELL_R + 3.4
WELL_ANGLES = np.linspace(0, 2 * np.pi, 15)[:-1]
WELL_PROFILE = np.stack([np.cos(WELL_ANGLES), np.sin(WELL_ANGLES)], axis=1)
TUNNEL_Y = 15.0                                   # axis of the horizontal penstock run
BREACH_PHI, BREACH_HALF, BREACH_DEPTH = 0.0, 15.0, 22.0        # the Breach: at the crown; half width (m), depth
ARCH_Z, ARCH_DECK = -300.0, 172.0                 # the road bridge
GALLERY = (60.0, 115.0)
CABLE_Z = -150.0
HALLS = [(-70.0, -16.0), (16.0, 70.0)]            # powerhouse halls (x0, x1); the court lies between them
HALL_Z = (-54.0, -6.0); HALL_TOP = 30.0
APRON_Y = 2.0
CHUTE_W = 18.0


def gorge_cx(z):
    """Centreline of the gorge: straight south from the dam, then 18 degrees toward the sun."""
    u = np.maximum(0.0, -260.0 - np.asarray(z, float))
    return 0.325 * u * u / (u + 80.0)


def wall_y(d):
    """The gorge wall's mean profile (no strata, no noise): height at lateral distance d from the centreline."""
    return CREST * np.clip((np.asarray(d, float) - 55.0) / 145.0, 0, 1) ** 0.9


def chute_path(sign):
    """Spillway chute down an abutment: gate sill on the rim, a 40 degree run cut 2.5 m into the wall, then a
    ski-jump bucket (radius 22 m) that leaves the lip 15 degrees above level, heading down the gorge."""
    dirx, dirz = -0.7346, -0.6788
    s_ = np.arange(0.0, 165.1, 5.0)
    x = 232.0 + dirx * s_; z = -62.0 + dirz * s_
    y = np.minimum(167.0 - 0.06 * s_, wall_y(x) - 2.5)
    y = np.convolve(np.pad(y, 2, mode="edge"), np.ones(5) / 5, mode="valid")
    pts = [(sign * a, b, c) for a, b, c in zip(x, y, z)]
    th0 = math.atan2(y[-1] - y[-2], 5.0)
    R = 22.0
    for th in np.linspace(th0, math.radians(15.0), 8)[1:]:
        h = R * (math.sin(th) - math.sin(th0)); dy = R * (math.cos(th0) - math.cos(th))
        pts.append((sign * (x[-1] + dirx * h), y[-1] + dy, z[-1] + dirz * h))
    return np.array(pts, float)


CHUTES = {-1: chute_path(-1), 1: chute_path(1)}
RIM_ROADS = {sg: [(sg * 200.0, CREST - 0.3, -60.0), (sg * 224.0, 171.0, -80.0), (sg * 250.0, 172.5, -130.0), (sg * 258.0, 173.0, -200.0),
                  (sg * 250.0, 172.5, -262.0), (sg * 232.0, ARCH_DECK - 0.2, ARCH_Z)] for sg in (-1, 1)}
BENCHES = [(sg * x, y, z) for sg in (-1, 1) for (x, y, z) in ((108.0, 58.0, -276.0), (152.0, 115.0, -268.0))]   # south pad stages


def base_height(X, Z):
    """The land as one function of (x, z), valid far outside the terrain square too (the far rings sample it)."""
    X = np.asarray(X, float); Z = np.asarray(Z, float)
    south = smoothstep(-470.0, -1040.0, Z)                           # the plateau falls away to the flooded lowland
    out = smoothstep(380.0, 800.0, np.abs(X)) * (1 - south)          # mountains east and west
    n_big = nz.fbm2(X / 130.0, Z / 130.0, 3, seed=3)
    n_mid = nz.fbm2(X / 41.0, Z / 41.0, 3, seed=5)
    rim = 174.0 + 7.0 * n_big + 1.6 * n_mid
    rim = rim + 95.0 * out + 70.0 * out * (1 - np.abs(nz.fbm2(X / 170.0, Z / 170.0, 4, seed=7))) ** 2
    low = -1.6 + 3.4 * smoothstep(0.15, 0.75, nz.fbm2(X / 120.0, Z / 120.0, 3, seed=9))      # mud islands in the far flood
    rim = rim * (1 - south) + low * south
    # ---- the gorge
    cx = gorge_cx(Z)
    nearDam = smoothstep(-150.0, -40.0, Z)                           # keep the wall true where the dam meets it
    wig = (9.0 * nz.fbm2(Z / 55.0, X / 300.0 + 3.0, 3, seed=11) + 5.0 * (1 - np.abs(nz.fbm2(X / 38.0, Z / 38.0, 3, seed=13)))) * (1 - 0.8 * nearDam)
    d = np.abs(X - cx) - wig
    u = np.clip((d - 55.0) / 145.0, 0, 1)
    wall = CREST * u ** 0.9
    step = 12.5                                                      # strata ledges: grab bands and flat landings
    k = wall / step
    ter = (np.floor(k) + smoothstep(0.42, 0.92, k - np.floor(k))) * step
    wall = wall * 0.45 + ter * 0.55
    top = smoothstep(0.9, 1.0, u)                                    # the plateau: long swells only, so it can be drawn in big pieces
    wall = wall + 2.2 * nz.fbm2(X / 17.0, Z / 17.0 + 9.0, 2, seed=15) * smoothstep(0.02, 0.2, u) * (1 - 0.92 * top) \
        + 1.7 * top * nz.fbm2(X / 120.0, Z / 120.0 + 4.0, 1, seed=33)
    bars = 2.4 * smoothstep(0.2, 0.7, nz.fbm2(X / 34.0, Z / 34.0, 3, seed=17)) * smoothstep(-338.0, -356.0, Z)
    floor = -1.6 + bars                                                           # mud bars south of the Arch only
    gorge = np.where(u <= 0, floor, np.maximum(wall, floor))
    hg = np.minimum(rim, gorge)
    # ---- the reservoir basin
    bw = 205.0 + 0.30 * (Z - 40.0) + 0.9 * np.maximum(0.0, Z - 420.0) + 16.0 * nz.fbm2(Z / 90.0, X / 400.0 + 5.0, 3, seed=19)
    db = np.abs(X) - bw
    shore = 147.0 + 27.0 * smoothstep(0.0, 36.0, db) ** 0.8 + 0.06 * np.maximum(db, 0)
    hn = np.minimum(rim, shore)
    # ---- which side of the dam
    r = np.hypot(X - ARC_C[0], Z - ARC_C[1])
    wN = smoothstep(240.0, 256.0, r) * smoothstep(-84.0, -76.0, Z)
    return hg * (1 - wN) + hn * wN


def north_side(x, z):
    r = np.hypot(np.asarray(x, float) - ARC_C[0], np.asarray(z, float) - ARC_C[1])
    return (r > 248.0) & (np.asarray(z, float) > -80.0)


# =============================================================================================== terrain
MERGED = []                                       # (i0, j0, B) blocks of the height grid that are one flat patch


def build_terrain():
    t = mf.Terrain(size=T_SIZE, res=T_RES)
    t.h = base_height(t.X, t.Z)
    # the apron at the toe, the powerhouse stands on it
    t.flatten_rect(-84.0, -84.0, 84.0, 4.0, height=APRON_Y - 0.25, falloff=5.0)
    # crest road on to the rims, rim roads to the Arch
    for sg in (-1, 1):
        t.road(RIM_ROADS[sg], width=13.0, falloff=9.0, paint=(1.22, 1.18, 1.14))
        t.flatten_rect(min(sg * 203.0, sg * 262.0), -66.0, max(sg * 203.0, sg * 262.0), -18.0, height=CREST + 0.6, falloff=8.0)   # team deck yard, out to the lip
        t.road([tuple(p) for p in CHUTES[sg]], width=CHUTE_W + 5.0, falloff=7.0)
        t.road([(sg * 232.0, ARCH_DECK - 0.2, ARCH_Z), (sg * 300.0, ARCH_DECK + 1.0, ARCH_Z - 6.0), (sg * 420.0, 178.0, ARCH_Z - 30.0)],
               width=13.0, falloff=9.0, paint=(1.22, 1.18, 1.14))
    for (bx, by, bz) in BENCHES:
        t.flatten((bx, bz), 9.0, height=by, falloff=7.0)
    planarize(t)
    return t


def tclass(X, H, Z, slope_y=None):
    """0 rock (gorge walls, cliffs) | 1 rim soil | 2 mud (gorge floor, bathtub ring, lowland)."""
    X = np.asarray(X, float); Z = np.asarray(Z, float); H = np.asarray(H, float)
    north = north_side(X, Z)
    d = np.abs(X - gorge_cx(Z))
    ring_top = 169.0 + 2.5 * nz.fbm2(X / 23.0, Z / 23.0, 2, seed=23)
    cls = np.ones(X.shape, int)
    cls = np.where(north & (H < ring_top), 2, cls)
    wallzone = (~north) & (d < 204.0) & (H < 168.0)
    cls = np.where(wallzone, 0, cls)
    cls = np.where((~north) & (H < 1.3), 2, cls)
    # outside the fine part the cells are 32 m: a class edge there is a sawtooth, so the far shore stays rim soil and
    # vertex colour alone paints its bathtub ring
    outer = (X < INNER[0]) | (X > INNER[2]) | (Z < INNER[1]) | (Z > INNER[3])
    cls = np.where(outer & (cls == 2), 1, cls)
    if slope_y is not None:
        cls = np.where((slope_y < math.cos(math.radians(41.0))) & (cls != 0) & ~(north & (H < ring_top)), 0, cls)
    return cls


def terrain_tone(X, H, Z):
    big = nz.fbm2(X / 70.0, Z / 70.0, 2, seed=21)
    k = 0.84 + 0.26 * big
    scrub = smoothstep(-0.05, 0.4, nz.fbm2(X / 96.0 + 7.0, Z / 96.0, 3, seed=27))                   # dark scrub against pale dust
    scrub = np.clip(scrub + 0.5 * smoothstep(0.1, 0.5, nz.fbm2(X / 29.0 - 3.0, Z / 29.0 + 5.0, 3, seed=33)) - 0.2, 0, 1)[..., None]
    c = k[..., None] * (np.array([1.12, 1.02, 0.94]) * (1 - scrub) + np.array([0.50, 0.57, 0.52]) * scrub)
    glow_ = smoothstep(215.0, 420.0, H)[..., None]                                                   # the first sun is on the high ground
    c = c * (1 - glow_) + c * np.array([1.42, 1.08, 1.06]) * glow_
    north = north_side(X, Z)
    d = np.abs(X - gorge_cx(Z))
    wallzone = (~north) & (d < 204.0) & (H < 168.0)
    # gorge walls: strata bands by height, damp and dark low down, a pale mineral line at the flood level
    band = 0.5 + 0.5 * np.sin(H / 12.5 * 2 * np.pi + 3.2 * nz.fbm2(X / 45.0, Z / 45.0, 3, seed=25))
    gully = smoothstep(0.05, 0.55, nz.fbm2(Z / 11.0 + X / 90.0, H / 140.0 + 2.0, 3, seed=29))        # dark runs down the wall
    blotch = nz.fbm2(X / 55.0 + 3.0, Z / 55.0 + H / 60.0, 3, seed=31)
    wall_k = (0.84 + 0.16 * band + 0.14 * blotch) * (1 - 0.24 * gully) * (0.72 + 0.28 * smoothstep(4.0, 70.0, H))
    wc = np.stack([wall_k * 1.02, wall_k * 0.97, wall_k * 1.0], -1)
    tide = np.exp(-((H - 2.2) / 1.8) ** 2)[..., None]
    wc = wc * (1 - 0.7 * tide) + np.array([1.5, 1.42, 1.3]) * 0.7 * tide
    c = np.where(wallzone[..., None], wc, c)
    # the reservoir's bathtub ring: bleached below the old water line, darker wet band at the tar
    ring = (north * smoothstep(174.0, 167.0, H + 2.5 * nz.fbm2(X / 23.0, Z / 23.0, 2, seed=23)))[..., None]
    rk = 1.0 + 0.25 * smoothstep(151.0, 158.0, H) - 0.45 * smoothstep(153.0, 150.0, H)
    c = c * (1 - ring) + np.stack([rk * 1.04, rk, rk * 0.94], -1) * k[..., None] * ring
    # the far lowland takes the haze
    far = smoothstep(520.0, 1500.0, np.hypot(X, Z))[..., None]
    c = c * (1 - 0.45 * far) + np.array([1.25, 1.02, 1.0]) * 0.45 * far
    return c


def planarize(t, tol=(0.22, 0.9, 0.5), ctol=(0.05, 0.6, 0.3)):
    """Level ground does not need a vertex every 4 m. Blocks of 8 x 8 and 4 x 4 cells of the fine part whose heights
    and colours are within tolerance of a bilinear patch are set exactly to that patch; add_terrain() then draws each
    as one fan that keeps every border vertex, so there are no cracks and collision, markers and render agree."""
    col = t.paint * terrain_tone(t.X, t.h, t.Z)
    cls = tclass(t.X, t.h, t.Z)
    i_lo = int(round((INNER[0] - t.x[0]) / t.res)); i_hi = int(round((INNER[2] - t.x[0]) / t.res))
    j_lo = int(round((INNER[1] - t.z[0]) / t.res)); j_hi = int(round((INNER[3] - t.z[0]) / t.res))
    done = np.zeros((t.h.shape[0] - 1, t.h.shape[1] - 1), bool)
    for B in (16, 8, 4):
        u = np.linspace(0, 1, B + 1)
        U, Vv = np.meshgrid(u, u)
        for j0 in range(j_lo, j_hi - B + 1, B):
            for i0 in range(i_lo, i_hi - B + 1, B):
                if done[j0:j0 + B, i0:i0 + B].any():
                    continue
                sl = (slice(j0, j0 + B + 1), slice(i0, i0 + B + 1))
                h = t.h[sl]
                bil = h[0, 0] * (1 - U) * (1 - Vv) + h[0, -1] * U * (1 - Vv) + h[-1, 0] * (1 - U) * Vv + h[-1, -1] * U * Vv
                pk = cls[sl]
                if pk.min() != pk.max():
                    continue
                kc = int(pk[0, 0])                                   # rock keeps its shape; rim soil and mud are allowed to go flat
                if np.abs(h - bil).max() > tol[kc]:
                    continue
                cc = col[sl]
                cb = (cc[0, 0] * ((1 - U) * (1 - Vv))[..., None] + cc[0, -1] * (U * (1 - Vv))[..., None]
                      + cc[-1, 0] * ((1 - U) * Vv)[..., None] + cc[-1, -1] * (U * Vv)[..., None])
                if np.abs(cc - cb).max() > ctol[kc]:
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
        if (tricount[j0:j0 + B, i0:i0 + B] != 2).any():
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
    return mf.Mesh(m.P, np.concatenate([m.I[keep], new]), m.N, m.UV, m.C)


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


def hidden_tri(cen, ymax):
    """Terrain triangles nobody can see or touch: under the tar, under the flood, inside the dam's footprint."""
    x, z = cen[:, 0], cen[:, 2]
    r = np.hypot(x - ARC_C[0], z - ARC_C[1])
    north = north_side(x, z)
    under_tar = north & (ymax < SILT_Y - 0.8)
    under_flood = (~north) & (ymax < FLOOD_Y - 0.7) & (z < -86.0)
    yc = cen[:, 1]
    in_dam = (r > face_r(yc) + 2.0) & (r < up_r(yc) - 2.0) & (np.abs(x) < 212.0) & (z > -80.0) & (ymax < 168.0)
    return under_tar | under_flood | in_dam


def add_terrain(t):
    g = t.mesh(1, ao=True, colors=lambda X, H, Z, Nn: terrain_tone(X, H, Z), inner=MESH_INNER, outer_lod=OUTER_LOD)
    n_before = len(g.I)
    g = fan_merge(g, t)
    tri = g.P[g.I]
    cen = tri.mean(1)
    g = g.select(~hidden_tri(cen, tri[:, :, 1].max(1)))
    tri = g.P[g.I]; cen = tri.mean(1)
    fn = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    fn /= np.maximum(np.linalg.norm(fn, axis=1, keepdims=True), 1e-9)
    cls = tclass(cen[:, 0], cen[:, 1], cen[:, 2], slope_y=fn[:, 1])
    print("[spillway] terrain tris %d -> %d (%d flat blocks merged; rock %d, rim %d, mud %d)" % (
        n_before, len(g.I), len(MERGED), int((cls == 0).sum()), int((cls == 1).sum()), int((cls == 2).sum())))
    add(g.select(cls == 0), rock_m, collide=None, shadows=True)
    add(g.select(cls == 1), rim_m, collide=None, shadows=False)
    add(g.select(cls == 2), mud_m, collide=None, shadows=False)
    # v0.1.0 audit: collision uses the render tessellation outside the fine part too; outer_lod=32 left the rim
    # strip inside the bounds (|x| 316..344) with an invisible floor up to 8 m above the drawn ground
    col = fan_merge(t.mesh(1, ao=False, inner=MESH_INNER, outer_lod=OUTER_LOD), t)
    tri = col.P[col.I]; cc = tri.mean(1)
    keep = (~hidden_tri(cc, tri[:, :, 1].max(1))) & (np.abs(cc[:, 0]) < 600) & (np.abs(cc[:, 2]) < 700)
    add(col.select(keep), rock_m, collide="mesh", visible=False)

    # ---- far rings: the same land function out to 4 km, so the overview never shows an edge
    half = T_SIZE / 2
    nodes = np.arange(-half, half + 0.1, T_RES * OUTER_LOD)
    border = [(x, -half) for x in nodes[:-1]] + [(half, z) for z in nodes[:-1]] + [(x, half) for x in nodes[::-1][:-1]] + [(-half, z) for z in nodes[::-1][:-1]]
    border = np.array(border)
    mult = np.array([1.0, 1.22, 1.55, 2.05, 2.9, 4.4])
    rows = []
    for k_, mlt in enumerate(mult):
        p = border * mlt
        y = base_height(p[:, 0], p[:, 1])
        if k_ == 0:
            y = t.height_at(border[:, 0], border[:, 1])
        rows.append(np.stack([p[:, 0], y, p[:, 1]], 1))
    nb = len(border)
    Pv = np.concatenate(rows)
    I = []
    for k_ in range(len(mult) - 1):
        for i in range(nb):
            a = k_ * nb + i; b_ = k_ * nb + (i + 1) % nb; c_ = a + nb; d_ = b_ + nb
            I += [(a, c_, d_), (a, d_, b_)]
    far = mf.Mesh(Pv, np.array(I), None, Pv[:, [0, 2]])
    tri = far.P[far.I]
    fl = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])[:, 1] < 0
    far.I[fl] = far.I[fl][:, ::-1]
    far.recompute_normals(True)
    far.C[:, :3] = terrain_tone(far.P[:, 0], far.P[:, 1], far.P[:, 2]).astype(np.float32) * 0.9
    tri = far.P[far.I]
    keepf = ~((tri[:, :, 1].max(1) < FLOOD_Y - 0.5) | ((tri[:, :, 1].max(1) < SILT_Y - 0.8) & (tri[:, :, 2].mean(1) > 300)))
    add(far.select(keepf), rim_m, collide=None, shadows=False)
    for k_, (cx_, cz_, wx_, wz_) in enumerate(((0, 2200, 6000, 2800), (0, -2200, 6000, 2800), (2200, 0, 2800, 1700), (-2200, 0, 2800, 1700))):
        s.box_collider((cx_, -8.0, cz_), (wx_, 5.0, wz_), name="far_floor_%d" % k_)      # nobody falls out of the world

    # ---- the tar flat: one glossy black sheet from the dam to the horizon; the land rises through it
    lin_x = np.arange(-832.0, 832.1, 32.0)
    lin_z = np.arange(-64.0, 832.1, 32.0)
    X, Z = np.meshgrid(lin_x, lin_z)
    xc = (X[:-1, :-1] + X[1:, 1:]) / 2; zc = (Z[:-1, :-1] + Z[1:, 1:]) / 2
    landed = np.ones(xc.shape, bool)                                   # cells wholly inside the land are not drawn
    for dx_ in (-16.0, 0.0, 16.0):
        for dz_ in (-16.0, 0.0, 16.0):
            landed &= t.height_at(np.clip(xc + dx_, -half, half), np.clip(zc + dz_, -half, half)) > SILT_Y + 1.5
    holes = np.zeros_like(landed)
    for (wx, wz) in WELLS:
        holes |= (np.abs(xc - wx) < 16.0) & (np.abs(zc - 80.0) < 16.0)
    tar = grid_mesh(X, Z, SILT_Y, keep=~(landed | holes))
    # clamp the sheet's southern vertices onto the dam's centre line: its edge ends inside the concrete
    r = np.hypot(tar.P[:, 0] - ARC_C[0], tar.P[:, 2] - ARC_C[1])
    sect = (np.abs(tar.P[:, 0]) < 232.0) & (r < 249.0)
    tar.P[sect, 0] = ARC_C[0] + (tar.P[sect, 0] - ARC_C[0]) * 249.0 / np.maximum(r[sect], 1e-6)
    tar.P[sect, 2] = ARC_C[1] + (tar.P[sect, 2] - ARC_C[1]) * 249.0 / np.maximum(r[sect], 1e-6)
    tri = tar.P[tar.I]
    area = np.linalg.norm(np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]), axis=1)
    tar = tar.select(area > 0.5)
    parts = [tar]
    for (wx, wz) in WELLS:                                             # the 32 m cell round each well, with its hole
        x0, z0 = wx - 16.0, 64.0
        sq = [(x0, z0), (x0 + 32, z0), (x0 + 32, z0 + 32), (x0, z0 + 32)]
        # End the reservoir surface inside the concrete wall, clear of the bore.
        hole = WELL_PROFILE * ((WELL_R + WELL_WALL_R) / 2) + (wx, wz)
        pts, tris = mf.triangulate(sq, holes=[hole])
        m = mf.Mesh(np.stack([pts[:, 0], np.full(len(pts), SILT_Y), pts[:, 1]], 1), np.asarray(tris), None, pts.copy())
        tri = m.P[m.I]
        fl = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])[:, 1] < 0
        m.I[fl] = m.I[fl][:, ::-1]
        m.recompute_normals()
        parts.append(m)
    rad = np.array([832.0, 1030, 1290, 1640, 2100, 2750, 3700])
    U, Rr = np.meshgrid(np.linspace(-1, 1, 17), rad)
    parts.append(grid_mesh(U * Rr * 1.2, Rr, SILT_Y))                 # north fan to the horizon
    tar = mf.concat(parts); tar.tags = None
    tar.UV = tar.P[:, [0, 2]].astype(np.float32).copy()
    x, z = tar.P[:, 0].astype(float), tar.P[:, 2].astype(float)
    shore_d = np.clip((t.height_at(np.clip(x, -half, half), np.clip(z, -half, half)) - (SILT_Y - 3.0)) / 3.0, 0, 1)   # 1 at the shore line
    crust = np.clip(0.6 * shore_d + 0.18 * nz.fbm2(x / 170.0, z / 170.0, 3, seed=41), 0, 1)
    far_k = smoothstep(500.0, 3000.0, z)[:, None]
    base = (0.78 + 0.36 * crust)[:, None] * np.array([1.0, 0.98, 1.02])
    tar.C[:, :3] = (base * (1 - 0.35 * far_k)).astype(np.float32)
    add(tar, tar_m, collide=None, shadows=False, grimy=False)
    near = tar.select(tar.P[tar.I][:, :, 2].max(1) < 833.0)
    add(near.copy(), tar_m, collide="mesh", visible=False, grimy=False)

    # ---- the flood: still grey water over the gorge floor and out across the lowland to the sun
    lin = np.arange(-560.0, 560.1, 40.0)
    lz = np.arange(-840.0, -39.9, 40.0)
    X, Z = np.meshgrid(lin, lz)
    xc = (X[:-1, :-1] + X[1:, 1:]) / 2; zc = (Z[:-1, :-1] + Z[1:, 1:]) / 2
    wet = np.zeros(xc.shape, bool)
    for dx_ in (-20.0, 0.0, 20.0):
        for dz_ in (-20.0, 0.0, 20.0):
            wet |= t.height_at(np.clip(xc + dx_, -half, half), np.clip(zc + dz_, -half, half)) < FLOOD_Y + 0.6
    sheets = [grid_mesh(X, Z, FLOOD_Y, keep=wet)]
    rad = np.array([840.0, 1040, 1300, 1650, 2110, 2750, 3700])
    U, Rr = np.meshgrid(np.linspace(-1, 1, 17), rad)
    sheets.append(grid_mesh(U * Rr * 1.4, -Rr, FLOOD_Y))
    wat = mf.concat(sheets); wat.tags = None
    wat.UV = wat.P[:, [0, 2]].astype(np.float32).copy()
    x, z = wat.P[:, 0].astype(float), wat.P[:, 2].astype(float)
    ux, uz = math.sin(math.radians(SUN_AZ)), math.cos(math.radians(SUN_AZ))
    al = x * ux + (z + 200.0) * uz
    ac = x * uz - (z + 200.0) * ux
    streak = np.exp(-(ac / (40 + 0.2 * np.maximum(al, 0))) ** 2) * smoothstep(120.0, 600.0, al)
    far_k = smoothstep(500.0, 3200.0, np.hypot(x, z))[:, None]
    base = np.array([0.92, 0.98, 1.0]) * (0.74 - 0.45 * far_k)
    wat.C[:, :3] = (base * (1 - 0.6 * streak[:, None]) + np.array([1.15, 0.86, 0.62]) * 0.6 * streak[:, None]).astype(np.float32)
    add(wat, water_m, collide=None, shadows=False, grimy=False)
    s.water_material(water_m)
    # the bed you wade on: 12 cm under the surface, flat (the terrain under it is culled)
    bed = grid_mesh(X, Z, FLOOD_Y - 0.12, keep=wet)
    add(bed, mud_m, collide="mesh", visible=False, grimy=False)


def ground_y(x, z):
    return float(TERRAIN.height_at(x, z))


def decal(center, normal, size, glyph, up=(0.0, 1.0, 0.0), off=0.05, spin=0.0, tint=1.0, aspect=1.0):
    """One sprayed glyph (atlas cell name or index, or "eye" for the mural) on a flat surface. `up` is the glyph's up
    direction in the surface; aspect stretches it along up (seep runs)."""
    n = unit(normal); u_ = np.asarray(up, float)
    u_ = unit(u_ - n * float(u_ @ n))
    r_ = np.cross(u_, n)
    if spin:
        a_ = math.radians(spin)
        r_, u_ = r_ * math.cos(a_) + u_ * math.sin(a_), u_ * math.cos(a_) - r_ * math.sin(a_)
    c = np.asarray(center, float) + n * off
    h = size / 2.0
    Pv = [c - r_ * h - u_ * h * aspect, c + r_ * h - u_ * h * aspect, c + r_ * h + u_ * h * aspect, c - r_ * h + u_ * h * aspect]
    if glyph == "eye":
        u0, u1, v0, v1 = 0.5, 1.0, 0.0, 0.5
    else:
        row, colk = divmod(int(GLYPH.get(glyph, glyph)) % 16, 4)
        u0, u1, v0, v1 = colk / 4.0, (colk + 1) / 4.0, 1 - (row + 1) / 4.0, 1 - row / 4.0
    m = mf.Mesh(np.array(Pv), np.array([[0, 1, 2], [0, 2, 3]]), None, np.array([[u0, v0], [u1, v0], [u1, v1], [u0, v1]]))
    if (m.N @ n).mean() < 0:
        m.flip()
    m.C[:, :3] = np.float32(tint)
    return m


DECALS = []


def tag(*a, **kw):
    DECALS.append(decal(*a, **kw))


# =============================================================================================== the dam
PHI_END = 57.0                                    # the body runs on into the rock beyond both abutments
BREACH_FLOOR = SILT_Y - 0.05
EYE_Y, EYE_SIZE = 100.0, 64.0                     # the Weeping Eye: centre height and cell size (m) on the face
DEG_M = 180.0 / (math.pi * ARC_R)                 # degrees of arc per metre along the centreline
KEEP_OUT = []                                     # (x, z, r): loose props stay off these spots


def claim(x, z, r):
    KEEP_OUT.append((float(x), float(z), float(r)))


def clear_of(x, z, r=0.0):
    return all((x - a) ** 2 + (z - b) ** 2 > (r + c) ** 2 for a, b, c in KEEP_OUT)


def sheet(Pg, UVg, want, smooth=True):
    """Mesh from a (rows, cols, 3) lattice of points. want(centroids) -> vectors the faces must point along.
    Collapsed (zero-area) triangles are dropped and the vertices compacted."""
    rows, cols = Pg.shape[:2]
    Pv = Pg.reshape(-1, 3)
    r, c = np.meshgrid(np.arange(rows - 1), np.arange(cols - 1), indexing="ij")
    a = (r * cols + c).reshape(-1); b_ = a + 1; d = a + cols; e = d + 1
    I = np.concatenate([np.stack([a, d, e], -1), np.stack([a, e, b_], -1)])
    tri = Pv[I]
    fn = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    keep = np.linalg.norm(fn, axis=1) > 1e-3
    I = I[keep]; fn = fn[keep]; cen = tri[keep].mean(1)
    fl = (fn * want(cen)).sum(1) < 0
    I[fl] = I[fl][:, ::-1]
    m = mf.Mesh(Pv, I, None, UVg.reshape(-1, 2))
    m = m.select(np.ones(len(m.I), bool))
    m.recompute_normals(smooth)
    return m


def radial_of(cen):
    v = cen - np.array([ARC_C[0], 0.0, ARC_C[1]])
    v[:, 1] = 0
    return v / np.maximum(np.linalg.norm(v, axis=1, keepdims=True), 1e-9)


def breach_top(d):
    """Crest height at arc distance d (metres along the centreline, + = east) from the middle of the Breach: a
    12 m floor at the tar level and four 5 m steps up each side (the west side is the longer one)."""
    d = np.asarray(d, float)
    a = np.where(d < 0, -d * 0.84, d)
    return np.interp(a, [0.0, 6.0, 6.5, 8.25, 8.75, 10.5, 11.0, 12.75, 13.25, 900.0],
                     [BREACH_FLOOR, BREACH_FLOOR, 155.0, 155.0, 160.0, 160.0, 165.0, 165.0, CREST, CREST])


def dam_columns():
    east = np.array([0.0, 3.0, 6.0, 6.5, 8.25, 8.75, 10.5, 11.0, 12.75, 13.25, 15.0])
    d = np.concatenate([-east[:0:-1] / 0.84, east])
    core = BREACH_PHI + d * DEG_M
    step = 0.45
    left = np.arange(-PHI_END, core[0] - 0.4, step)
    right = np.arange(PHI_END, core[-1] + 0.4, -step)[::-1]
    return np.concatenate([left, core, right])


FACE_BASE = 0.72


def face_streaks():
    """(phi0, y_top, length, sigma in degrees, strength, kind, phase): every run the face has. kind 0 black seep,
    1 rust, 2 lime. They start under the crest, under both galleries and at the torn steps of the Breach."""
    r = np.random.default_rng(171)
    out = []

    def kind():
        u = r.random()
        return 0 if u < 0.62 else (1 if u < 0.82 else 2)
    for _ in range(64):
        ph = float(r.uniform(-54.0, 54.0))
        if abs(ph - BREACH_PHI) < 19.0 * DEG_M:
            continue
        g_ = 0.25 + 0.75 * float(smoothstep(-0.25, 0.2, nz.fbm2(np.array([ph / 9.0]), np.array([0.7]), 2, seed=87)[0]))
        out.append((ph, CREST, float(r.uniform(22.0, 125.0)), float(r.uniform(0.28, 0.95)), float(r.uniform(0.4, 0.95)) * g_, kind(), float(r.uniform(0, 6.3))))
    for gy in GALLERY:
        lim = face_phi_max(gy) - 2.0
        for _ in range(30):
            out.append((float(r.uniform(-lim, lim)), gy - 0.6, float(r.uniform(12.0, 58.0)), float(r.uniform(0.24, 0.6)), float(r.uniform(0.35, 0.85)), kind(),
                        float(r.uniform(0, 6.3))))
    for d in (-19.0, -15.6, -12.4, -9.6, -7.3, 7.0, 8.9, 11.2, 13.6, 16.0):
        dd = d + float(r.uniform(-0.5, 0.5))
        out.append((BREACH_PHI + dd * DEG_M, float(breach_top(dd)) + 0.5, float(r.uniform(70.0, 150.0)), float(r.uniform(0.3, 0.55)), float(r.uniform(0.8, 1.0)), 0,
                    float(r.uniform(0, 6.3))))
    return out


STREAKS = []


def face_tone(phi, y):
    """Vertex colour of the downstream face. Mid-grey concrete that leaves the lighting headroom, then everything that
    has run down it since: black seep and rust and lime from the crest, the gallery drains and the Breach; pour blocks
    of slightly different greys; a damp green foot; the pale line where the tailwater stood; dark where it meets rock."""
    if not STREAKS:
        STREAKS.extend(face_streaks())
    phi = np.asarray(phi, float); y = np.asarray(y, float)
    shp = phi.shape
    ph = phi.reshape(-1); yy = y.reshape(-1)
    acc = [np.zeros(len(ph)), np.zeros(len(ph)), np.zeros(len(ph))]
    rag = nz.fbm2(ph * 1.7, yy / 31.0, 2, seed=79)                         # the ends are ragged, not ruled
    for (p0, yt, L, sg, st, kd, phs) in STREAKS:
        t = (yt - yy) / L
        on = (t >= -0.02) & (t < 1.0)
        if not on.any():
            continue
        tt = np.clip(t[on] + 0.12 * rag[on], 0, 1)
        pc = p0 + 0.22 * np.sin((yt - yy[on]) / 23.0 + phs) + 0.1 * np.sin((yt - yy[on]) / 7.0 + 2 * phs)
        w = np.exp(-0.5 * ((ph[on] - pc) / (sg * (1.0 - 0.45 * tt))) ** 2) * st * (1 - tt) ** 0.75
        acc[kd][on] = 1 - (1 - acc[kd][on]) * (1 - np.clip(w, 0, 1))
    seep, rust, lime = (a_.reshape(shp) for a_ in acc)
    blk = np.floor((phi + 60.0) / 4.3).astype(np.int64); lift = np.floor(y / 15.0).astype(np.int64)
    pour = 0.94 + 0.12 * nz.rand01(blk * 131 + lift * 17, seed=83)          # pour blocks
    big = nz.fbm2(phi / 11.0 + 4.0, y / 75.0, 3, seed=77)
    k = FACE_BASE * (0.96 + 0.2 * big) * pour * (0.90 + 0.16 * smoothstep(40.0, 165.0, y))
    c = np.stack([k * 1.02, k * 0.99, k * 0.95], -1)
    c = c * (1 - lime[..., None] * 0.55) + np.array([0.98, 0.95, 0.88]) * (lime[..., None] * 0.55)
    c = c * (1 - rust[..., None] * (1 - np.array([0.88, 0.66, 0.52])))
    c = c * (1 - seep[..., None] * (1 - np.array([0.30, 0.30, 0.34])))
    damp = smoothstep(36.0, 3.0, y)[..., None]
    c = c * (1 - 0.5 * damp) * (1 - damp * (1 - np.array([0.86, 1.0, 0.92])))
    thin = nz.fbm2(phi * 2.6 + 9.0, y / 420.0, 2, seed=73)
    tide = np.exp(-((y - 9.5) / 2.4) ** 2)[..., None] * (0.55 + 0.45 * smoothstep(-0.3, 0.4, thin))[..., None]
    c = c * (1 - 0.6 * tide) + np.array([0.98, 0.94, 0.85]) * 0.6 * tide
    lim = np.degrees(np.arcsin(np.clip(wall_half(np.maximum(y, 0.0)) / face_r(y), 0, 0.999)))
    edge = smoothstep(lim - 7.0, lim - 0.5, np.abs(phi))[..., None]         # wet and dark against the abutment rock
    c = c * (1 - 0.42 * edge)
    return c


def tunnel_x():
    return [w[0] for w in WELLS]


def build_dam():
    cols = dam_columns()
    d_arc = (cols - BREACH_PHI) / DEG_M
    ytop = breach_top(d_arc)
    rag = 0.55 * nz.fbm2(cols * 3.1, cols * 0.0 + 2.0, 2, seed=81) * (ytop < CREST - 0.1) * (ytop > BREACH_FLOOR + 0.1)
    ytop = ytop + rag
    rows = np.unique(np.concatenate([[-2.5, 2.0, 7.0, 11.0, 15.0, 19.0, 23.0, 30.0], np.arange(35.0, CREST + 0.1, 5.0)]))
    a = np.radians(cols)
    sa, ca = np.sin(a), np.cos(a)

    def lattice(r_of_y, ys):
        Y = np.minimum(ys[:, None], ytop[None, :])
        R = r_of_y(Y)
        return np.stack([R * sa[None, :], Y, ARC_C[1] + R * ca[None, :]], -1), Y

    # ---- downstream face
    Pg, Y = lattice(face_r, rows)
    PH = np.broadcast_to(cols[None, :], Y.shape)
    UV = np.stack([np.radians(PH) * 243.0, Y * 1.02], -1)
    face = sheet(Pg, UV, lambda cen: -radial_of(cen) + np.array([0.0, 0.2, 0.0]))
    ph = np.degrees(np.arctan2(face.P[:, 0] - ARC_C[0], face.P[:, 2] - ARC_C[1]))
    face.C[:, :3] = face_tone(ph, face.P[:, 1]).astype(np.float32)
    # dark edge where the Breach tore it
    dd = (ph - BREACH_PHI) / DEG_M
    torn = np.clip(1 - (breach_top(dd) + 0.6 - face.P[:, 1]) / 7.0, 0, 1) * (np.abs(dd) < 19)
    face.C[:, :3] *= (1 - 0.45 * torn)[:, None]
    # drop what is buried in the abutment rock, and open the two penstock mouths
    tri = face.P[face.I]; cen = tri.mean(1)
    phc = np.abs(np.degrees(np.arctan2(cen[:, 0] - ARC_C[0], cen[:, 2] - ARC_C[1])))
    lim = np.degrees(np.arcsin(np.clip(wall_half(np.maximum(cen[:, 1], 0.0)) / face_r(cen[:, 1]), 0, 0.999)))
    keep = phc < lim + 2.6
    # v0.1.0 audit: the apron and the team-deck yards cut the abutment rock away, so "buried" face triangles there
    # were open holes into the hollow dam (plugged only by invisible dam_fill boxes). Keep every triangle that is
    # not wholly under the ground.
    ground = TERRAIN.height_at(cen[:, 0], cen[:, 2])
    keep |= ground < tri[:, :, 1].max(1) - 0.05
    for wx in tunnel_x():
        box_ = (tri[:, :, 0].max(1) > wx - WELL_R - 0.4) & (tri[:, :, 0].min(1) < wx + WELL_R + 0.4) \
            & (tri[:, :, 1].max(1) > TUNNEL_Y - WELL_R - 0.4) & (tri[:, :, 1].min(1) < TUNNEL_Y + WELL_R + 0.4)
        keep &= ~box_
    add(face.select(keep), conc, collide="mesh", grimy=False)

    # ---- crest road (asphalt) between the parapet lines, and the torn steps of the Breach (concrete)
    def strip(r0, r1, rk=0):
        rs = np.linspace(r0, r1, 3)
        Pc = []
        for r_ in rs:
            Yc = ytop
            Rr = np.where(ytop < CREST - 0.05, face_r(Yc) + (up_r(Yc) - face_r(Yc)) * (r_ - 243.0) / 14.0, r_)
            Pc.append(np.stack([Rr * sa, Yc, ARC_C[1] + Rr * ca], -1))
        Pc = np.stack(Pc)
        UVc = np.stack([np.broadcast_to(a[None, :] * ARC_R, Pc.shape[:2]), np.broadcast_to(rs[:, None], Pc.shape[:2])], -1)
        return sheet(Pc, UVc, lambda cen: np.tile([0.0, 1.0, 0.0], (len(cen), 1)), smooth=False)

    top = strip(243.0, 257.0)
    tri = top.P[top.I]; cen = tri.mean(1)
    dd = (np.degrees(np.arctan2(cen[:, 0] - ARC_C[0], cen[:, 2] - ARC_C[1])) - BREACH_PHI) / DEG_M
    in_breach = (dd > -16.2) & (dd < 13.6)
    road = top.select(~in_breach)
    k = 0.92 + 0.16 * nz.fbm2(road.P[:, 0] / 23.0, road.P[:, 2] / 23.0, 3, seed=83)
    road.C[:, :3] = np.stack([k, k * 0.985, k * 0.97], -1).astype(np.float32)
    add(road, road_m, collide="mesh", shadows=False)
    notch = top.select(in_breach)
    notch.UV = np.stack([notch.P[:, 0] + notch.P[:, 1], notch.P[:, 2]], -1).astype(np.float32)
    notch.C[:, :3] = np.float32(0.5)
    add(notch, conc, collide="mesh", grimy=False)

    # ---- upstream face, crest to under the tar
    ys = np.array([SILT_Y - 4.0, SILT_Y + 1.0, 157.0, 164.0, CREST])
    Pg, Y = lattice(up_r, ys)
    UV = np.stack([np.radians(np.broadcast_to(cols[None, :], Y.shape)) * 257.0, Y], -1)
    back = sheet(Pg, UV, lambda cen: radial_of(cen))
    kk = 0.74 + 0.22 * smoothstep(151.0, 160.0, back.P[:, 1]) + 0.08 * nz.fbm2(back.P[:, 0] / 9.0, back.P[:, 1] / 30.0, 2, seed=85)
    back.C[:, :3] = np.stack([kk * 1.03, kk, kk * 0.93], -1).astype(np.float32)          # the bathtub ring again
    add(back, conc, collide="mesh", grimy=False)

    # ---- parapets: 1.1 m concrete walls on both edges, broken where things cross them
    gaps_dn = [(BREACH_PHI - 17.0 * DEG_M, BREACH_PHI + 14.5 * DEG_M)]
    gaps_up = list(gaps_dn) + [(math.degrees(math.asin(wx / 257.0)) - 1.1, math.degrees(math.asin(wx / 257.0)) + 1.1) for wx in tunnel_x()]
    gaps_up += [(-31.0, -28.6), (17.5, 19.4), (36.0, 38.8), (-46.5, -44.0)]            # bites out of the upstream rail
    gaps_dn += [(-22.0, -18.8), (18.4, 21.6), (28.4, 31.2), (44.0, 45.6), (-54.9, -48.6), (48.6, 54.9)]
    for (r_in, r_out, gaps) in ((243.0, 243.55, gaps_dn), (256.45, 257.0, gaps_up)):
        runs = []; cur = -PHI_END + 2.2
        for g0, g1 in sorted(gaps):
            if g0 > cur:
                runs.append((cur, g0))
            cur = max(cur, g1)
        if cur < PHI_END - 2.2:
            runs.append((cur, PHI_END - 2.2))
        for p0, p1 in runs:
            prof = [(r_in - ARC_R, CREST - 0.15), (r_out - ARC_R, CREST - 0.15), (r_out - ARC_R, CREST + 1.1), (r_in - ARC_R, CREST + 1.1)]
            w = arc_sweep(prof, p0, p1, step=9.0)
            ends = [mf.box(0.56, 1.25, 0.2).rotate(y=p).move(*arc_pt(p, (r_in + r_out) / 2, CREST - 0.15)) for p in (p0, p1)]
            add(mf.concat([w] + ends), conc, collide="mesh")


def dam_fill():
    """The dam is a shell, and so is everything else the kit builds; the bots' route finder calls a cell free when a
    0.6 m ball at its centre touches nothing, so the cells INSIDE the shell are free, and a bot hanging on the face
    whose cell centre is behind it starts its search in there and never gets out ("no route"). Invisible box colliders
    fill the body (PhysX counts a ball inside a box as touching): 4 m lifts of 9.5 degree chords, a metre inside both
    faces, left open round the two penstock tunnels and under the Breach."""
    edges = [-57.0, -47.5, -38.0, -28.5, -19.0, -9.5, -4.2, 3.6, 9.5, 19.0, 28.5, 38.0, 47.5, 57.0]
    n = 0
    for y0 in np.arange(-2.0, CREST - 2.0, 4.0):
        y1 = min(y0 + 4.0, CREST - 0.1)     # v0.1.0: up to the road (CREST - 1.4 left a 1.4 m slot under it, open at the yard lips)
        for pa, pb in zip(edges[:-1], edges[1:]):
            top = y1
            if pa > -5.0 and pb < 5.0:
                top = min(y1, BREACH_FLOOR - 0.8)
            if top - y0 < 1.0:
                continue
            xs = [arc_pt(q, 235.0, 0.0)[0] for q in (pa, pb)]
            if y0 < TUNNEL_Y + WELL_R + 2.5 and any(min(xs) < sg * WELLS[1][0] + WELL_R + 2.5 and max(xs) > sg * WELLS[1][0] - WELL_R - 2.5 for sg in (-1, 1)):
                continue
            half = math.radians((pb - pa) / 2)
            d_in = float(face_r(top)) + 1.0                                  # the chord's middle
            d_out = (float(up_r(top)) - 1.0) * math.cos(half)                # its ends must stay inside the upstream face
            if d_out - d_in < 1.2:
                continue
            ph = math.radians((pa + pb) / 2)
            R = np.array([[math.cos(ph), 0.0, math.sin(ph)], [0.0, 1.0, 0.0], [-math.sin(ph), 0.0, math.cos(ph)]])      # columns: tangent, up, radial
            rc = (d_in + d_out) / 2
            s.box_collider((ARC_C[0] + rc * math.sin(ph), (y0 + top) / 2, ARC_C[1] + rc * math.cos(ph)),
                           (2 * d_in * math.tan(half), top - y0, d_out - d_in), name="dam_fill", rotation=R)
            n += 1
            if y0 >= 160.0 and max(abs(pa), abs(pb)) >= 57.0:
                # v0.1.0 audit: the end lifts run on past the gorge wall, where the yard cut leaves their ends standing
                # above the abutment lip; draw them as concrete so the dam's end cheek is solid you can see
                Mx = np.eye(4); Mx[:3, :3] = R
                Mx[:3, 3] = (ARC_C[0] + rc * math.sin(ph), (y0 + top) / 2, ARC_C[1] + rc * math.cos(ph))
                cheek = mf.box(2 * d_in * math.tan(half), top - y0, d_out - d_in).transform(Mx)
                colored(cheek, (0.84, 0.82, 0.78))
                add(cheek, conc, collide=None)
    print("[spillway] dam fill: %d box colliders" % n)


def face_patch(phi_c, y_c, width, height, off=0.09, cols=None, rows=None, uv=(0.0, 1.0, 0.0, 1.0), spin_cols=None):
    """A sheet lying on the downstream face (it follows the arc and the batter), centred at (phi_c, y_c)."""
    cols = cols or max(2, int(math.ceil(width / 6.0)) + 1)
    rows = rows or max(2, int(math.ceil(height / 12.0)) + 1)
    us = np.linspace(-0.5, 0.5, cols); vs = np.linspace(-0.5, 0.5, rows)
    Pg = np.zeros((rows, cols, 3)); UVg = np.zeros((rows, cols, 2))
    for i, v in enumerate(vs):
        y = y_c + v * height
        r = float(face_r(y)) - off
        for j, u in enumerate(us):
            ph = phi_c + u * width / r * 180.0 / math.pi
            Pg[i, j] = arc_pt(ph, r, y)
            UVg[i, j] = (uv[0] + (u + 0.5) * (uv[1] - uv[0]), uv[2] + (v + 0.5) * (uv[3] - uv[2]))
    return sheet(Pg, UVg, lambda cen: -radial_of(cen))


def build_face_art():
    """The Weeping Eye, the tar tongue that pours through its pupil, mint seep lines, squatters' banners."""
    # ---- the tongue: from the Breach floor down the face to a pool at the toe
    ys = np.concatenate([[BREACH_FLOOR + 0.07], np.arange(145.0, 4.9, -5.0), [2.3]])
    cen = BREACH_PHI + 0.5 * DEG_M + 1.6 * DEG_M * np.array([nz.fbm2(np.array([y / 37.0]), np.array([0.3]), 2, seed=91)[0] for y in ys])
    t_ = np.clip((BREACH_FLOOR - ys) / 148.0, 0, 1)
    half = 5.2 - 3.0 * smoothstep(0.0, 0.35, t_) + 0.5 * np.sin(ys / 9.0) + 2.6 * smoothstep(0.86, 1.0, t_)
    half = half + 0.9 * np.array([nz.fbm2(np.array([y / 13.0]), np.array([4.7]), 2, seed=93)[0] for y in ys])
    half = np.where(np.abs(ys - EYE_Y) < 11.0, np.minimum(half, 2.3), half)                 # a slit through the pupil
    us = np.linspace(-1, 1, 5)
    Pg = np.zeros((len(ys), 5, 3))
    for i, y in enumerate(ys):
        r = float(face_r(y)) - 0.16
        for j, u in enumerate(us):
            Pg[i, j] = arc_pt(cen[i] + u * half[i] / r * 180 / math.pi, r - 0.10 * (1 - u * u), y)
    UVg = np.stack([Pg[..., 0], Pg[..., 1]], -1)
    tongue = sheet(Pg, UVg, lambda c_: -radial_of(c_))
    runs = [tongue]
    # the flat part on the Breach floor, from the reservoir sheet to the lip
    fl = np.zeros((2, 5, 3))
    for i, r in enumerate((250.5, float(face_r(BREACH_FLOOR)) - 0.16)):
        for j, u in enumerate(us):
            fl[i, j] = arc_pt(cen[0] + u * 5.2 / r * 180 / math.pi, r, SILT_Y + 0.02)
    parts = [sheet(fl, np.stack([fl[..., 0], fl[..., 2]], -1), lambda c_: np.tile([0.0, 1.0, 0.0], (len(c_), 1)))]
    # the pool at the toe, round the foot of the Cannon's plinth
    pool = mf.disc(1.0, 18); pool.P[:, 0] *= 13.0; pool.P[:, 2] *= 7.5
    pool.P[:, 0] += 3.0 * np.sin(pool.P[:, 2] * 1.3)
    pool.move(0.6, APRON_Y + 0.05, -7.4)
    pool.UV = pool.P[:, [0, 2]].astype(np.float32).copy()
    parts.append(pool)
    # runs beside it: the tar came over the whole floor of the Breach and down every step
    r9 = np.random.default_rng(909)
    side = [(-9.5, 150.0, 97.0, 0.9), (7.2, 155.0, 118.0, 0.7)]
    for _ in range(11):
        d_ = float(r9.uniform(-17.0, 14.5))
        if abs(d_) < 5.6:
            d_ = math.copysign(5.6 + abs(d_) * 0.3, d_)
        y0 = float(breach_top(d_)) - 0.3
        side.append((d_, y0, y0 - float(r9.uniform(16.0, 95.0)), float(r9.uniform(0.35, 1.25))))
    for (d_, y0, y1, w) in side:
        yy = np.arange(y0, y1 - 0.1, -6.0)
        Pr = np.zeros((len(yy), 2, 3))
        ph0 = float(r9.uniform(0, 6.3))
        for i, y in enumerate(yy):
            r = float(face_r(y)) - 0.14
            wob = 0.5 * DEG_M * math.sin(y / 7.0 + ph0)
            wk = w * (1 - 0.8 * i / max(1, len(yy) - 1))
            for j, u in enumerate((-1, 1)):
                Pr[i, j] = arc_pt(BREACH_PHI + d_ * DEG_M + wob + u * wk / r * 180 / math.pi, r, y)
        runs.append(sheet(Pr, np.stack([Pr[..., 0], Pr[..., 1]], -1), lambda c_: -radial_of(c_)))
    tar = mf.concat(parts); tar.tags = None
    add(tar, tar_m, collide=None, shadows=False, grimy=False)
    rn = mf.concat(runs); rn.tags = None
    add(rn, soot_m, collide=None, shadows=False, grimy=False)

    # ---- the Eye
    eye = face_patch(BREACH_PHI + 0.5 * DEG_M, EYE_Y, EYE_SIZE, EYE_SIZE, off=0.08, cols=13, rows=9, uv=(0.5, 1.0, 0.0, 0.5))
    DECALS.append(eye)
    # sprayed marks on the face where hands can reach from the galleries and the hall roofs
    r5 = np.random.default_rng(55)
    names = ["skull", "cross", "crown", "bolt", "drop", "arrow", "spiral", "teeth", "hand", "chevrons"]
    for gy in GALLERY:
        lim = face_phi_max(gy) - 3.0
        for sg in (-1, 1):
            for ph in np.arange(11.0, lim, 6.5):
                if r5.random() < 0.72:
                    sz = float(r5.uniform(2.6, 5.2))
                    g_ = names[int(r5.integers(len(names)))]
                    k_ = GLYPH[g_]; row, colk = divmod(k_, 4)
                    DECALS.append(face_patch(sg * (ph + float(r5.uniform(-1.5, 1.5))), gy + 1.4 + sz / 2 + float(r5.uniform(0, 1.6)), sz, sz, off=0.07,
                                             cols=2, rows=2, uv=(colk / 4.0, (colk + 1) / 4.0, 1 - (row + 1) / 4.0, 1 - row / 4.0)))
    # mint seep: thin glowing lines that leak from the Eye's lower lid and from the gallery drains
    glow = []
    for (ph, y0, y1) in ((BREACH_PHI - 4.6 * DEG_M, 77.0, 31.0), (BREACH_PHI + 9.3 * DEG_M, 80.0, 44.0), (BREACH_PHI - 12.0 * DEG_M, 83.0, 62.0),
                         (-17.0, 59.0, 33.0), (19.5, 59.0, 38.0), (-27.0, 114.0, 84.0), (30.0, 114.0, 78.0), (-12.5, 114.0, 96.0)):
        yy = np.arange(y0, y1 - 0.1, -7.0)
        Pr = np.zeros((len(yy), 2, 3))
        for i, y in enumerate(yy):
            r = float(face_r(y)) - 0.11
            for j, u in enumerate((-1, 1)):
                Pr[i, j] = arc_pt(ph + 0.3 * DEG_M * math.sin(y / 5.0) + u * 0.16 / r * 180 / math.pi, r, y)
        glow.append(sheet(Pr, np.stack([Pr[..., 0], Pr[..., 1]], -1), lambda c_: -radial_of(c_)))
    gm = mf.concat(glow); gm.tags = None
    add(gm, mint, collide=None, shadows=False)

    # ---- banners: plain colour blocks hung off the downstream parapet
    cols_ = [HOTPINK, BONE, OXBLOOD, MUSTARD, TEAL, BONE, HOTPINK, SEAGREEN]
    ban = []
    for k, (ph, w, L) in enumerate(((-41.0, 7.0, 17.0), (-33.5, 5.0, 11.0), (-15.5, 8.0, 22.0), (11.0, 6.0, 14.0), (22.0, 9.0, 26.0),
                                    (34.5, 5.0, 12.0), (41.5, 7.0, 19.0), (-24.5, 6.0, 9.0))):
        Pg = np.zeros((5, 3, 3)); UVg = np.zeros((5, 3, 2))
        for i, v in enumerate(np.linspace(0, 1, 5)):
            y = CREST + 0.9 - v * L
            r = float(face_r(min(y, CREST))) - 0.45 - 0.5 * math.sin(v * 3.0 + k) * v
            for j, u in enumerate((-0.5, 0.0, 0.5)):
                Pg[i, j] = arc_pt(ph + u * w / r * 180 / math.pi * (1 - 0.12 * v * (k % 2)), r - 0.25 * (j == 1) * v, y)
                UVg[i, j] = (u * w + 3.1 * k, -v * L)
        b = sheet(Pg, UVg, lambda c_: -radial_of(c_))
        b.C[:, :3] = (np.array(cols_[k]) * 1.25 * (1 - 0.25 * np.clip((CREST - b.P[:, 1]) / L, 0, 1))[:, None]).astype(np.float32)
        ban.append(b)
    bm = mf.concat(ban); bm.tags = None
    add(bm, cloth, collide=None, shadows=True)


# =============================================================================================== small-part bins
BINS = {}


def put(mesh, mat, collide="box", shadows=True, grimy=None):
    """Collect small parts; flush_bins() adds one mesh per (material, collision kind, shadow flag)."""
    if mesh is None:
        return
    BINS.setdefault((id(mat), collide, shadows, grimy), [mat, []])[1].append(mesh)


def flush_bins():
    for (_, collide, shadows, grimy), (mat, parts) in BINS.items():
        m = mf.concat(parts)
        if collide != "box":
            m.tags = None
        add(m, mat, collide=collide, shadows=shadows, grimy=grimy)
    BINS.clear()


def bx(w, h, d, x, y, z, yaw=0.0, tint=None, pitch=0.0, roll=0.0):
    m = mf.box(w, h, d)
    if pitch or roll:
        m.rotate(x=pitch, z=roll)
    if yaw:
        m.rotate(y=yaw)
    m.move(x, y, z)
    if tint is not None:
        colored(m, tint)
    return m


def bm(p0, p1, w, h=None, tint=None):
    m = mf.beam(tuple(float(v) for v in p0), tuple(float(v) for v in p1), w, h if h is not None else w)
    if tint is not None:
        colored(m, tint)
    return m


def crest_frame(phi, r=ARC_R, y=CREST):
    """Local frame on the dam's arc: +x along the crest toward +phi, +z upstream (radially out), origin at (phi, r, y)."""
    return translate(*arc_pt(phi, r, y)) @ rot_y(phi)


def walkway(p0, p1, width=3.0, tint=None, mat=None, rails=True, thick=0.3, post_every=3.2):
    """Plank deck from p0 to p1 with thin side rails (top of the deck at the points' height)."""
    mat = mat or steel
    p0 = np.asarray(p0, float); p1 = np.asarray(p1, float)
    d = p1 - p0; L = float(np.linalg.norm(d)); f = d / L
    side = unit(np.cross([0.0, 1.0, 0.0], f))
    put(bm(p0 - [0, thick / 2, 0], p1 - [0, thick / 2, 0], width, thick, tint), mat)
    if rails:
        for sg in (-1, 1):
            o = side * sg * (width / 2 - 0.08)
            put(bm(p0 + o + [0, 1.05, 0], p1 + o + [0, 1.05, 0], 0.09, 0.09, tint), mat, collide=None, shadows=False)
            n = max(2, int(L / post_every) + 1)
            for k in range(n):
                q = p0 + d * (k / (n - 1)) + o
                put(bm(q, q + [0, 1.05, 0], 0.09, 0.09, tint), mat, collide=None, shadows=False)


# =============================================================================================== crest machinery
CRANES = [(-24.0, MUSTARD, 0), (27.5, REDLEAD, 1)]            # (phi, paint, variant)
STROBES = [-48.0, -39.0, -30.0, -12.0, 9.0, 18.0, 36.0, 46.5]


def portal_crane(phi, paint, variant):
    """A gate crane straddling the crest road: four legs on the parapet lines, twin girders reaching out over the
    downstream face, a trolley, a machine house. You fly under it along the crest."""
    Mx = crest_frame(phi)
    H = 17.0
    c2 = np.array(paint) * 1.1
    parts = []
    for sx in (-5.2, 5.2):
        for sz in (-6.1, 6.1):
            parts.append(bx(0.9, H, 0.9, sx, 0.0, sz, tint=c2))
        parts.append(bx(1.0, 0.9, 13.6, sx, 0.0, 0.0, tint=c2))                                  # sill beam on the road edge... across
        parts.append(bm((sx, H + 0.8, -24.0), (sx, H + 0.8, 9.0), 1.1, 1.6, c2))                 # girder
        for (za, zb) in ((-6.1, 6.1), (6.1, -6.1)):                                              # leg bracing
            parts.append(bm((sx, 1.2, za), (sx, H - 0.4, zb), 0.28, 0.28, c2))
    for sz in (-24.0, -6.1, 6.1, 9.0):
        parts.append(bm((-5.2, H + 0.8, sz), (5.2, H + 0.8, sz), 0.7, 1.2, c2))
    for sz in (-6.1, 6.1):                                                                       # portal bracing over the road
        parts.append(bm((-5.2, H - 3.5, sz), (0.0, H + 0.2, sz), 0.28, 0.28, c2))
        parts.append(bm((5.2, H - 3.5, sz), (0.0, H + 0.2, sz), 0.28, 0.28, c2))
    tz = -17.5 if variant == 0 else -10.0
    parts.append(bx(6.0, 1.8, 4.2, 0.0, H + 1.6, tz, tint=np.array(INK) * 2.0))                   # trolley
    drop = 26.0 if variant == 0 else 9.0
    parts.append(bx(0.22, drop, 0.22, 0.0, H + 1.6 - drop, tz, tint=SOOT))                        # hoist rope
    parts.append(bx(1.5, 1.7, 1.1, 0.0, H - drop - 0.1, tz, tint=np.array(paint) * 0.8))          # hook block
    house = bx(7.2, 4.2, 5.6, 0.0, H + 1.6, 4.4, tint=np.array(BONE) * 1.05)
    parts.append(house)
    parts.append(bx(7.8, 0.3, 6.2, 0.0, H + 5.8, 4.4, tint=RUST, roll=4.0))
    m = mf.concat(parts).transform(Mx)
    put(m, steel)
    lamp = bx(0.7, 0.5, 0.7, 0.0, H + 6.2, 4.4).transform(Mx)
    put(lamp, amber, collide=None, shadows=False)
    q = P(Mx, (0.0, H + 6.0, 4.4))
    s.light(q, "#ffb03a", intensity=7.0, range=22.0)
    claim(float(Mx[0, 3]), float(Mx[2, 3]), 9.0)


def fallen_boom():
    """A crane boom lying across the Breach: the only way over on foot, 2.4 m wide, 170 m of air on one side."""
    a = arc_pt(BREACH_PHI - 21.0 * DEG_M, 247.0, CREST + 1.5)
    b = arc_pt(BREACH_PHI + 18.0 * DEG_M, 248.2, CREST + 0.9)
    d = b - a; L = float(np.linalg.norm(d)); f = d / L
    side = unit(np.cross([0, 1.0, 0], f)); up = np.cross(f, side)
    w = 1.2
    col = np.array(OXBLOOD) * 1.25
    parts = []
    corners = [(-w, -w), (w, -w), (w, w), (-w, w)]
    for (cs, cu) in corners:
        o = side * cs + up * cu
        parts.append(bm(a + o, b + o, 0.34, 0.34, col))
    nb = 13
    for k in range(nb + 1):
        t0 = a + d * (k / nb)
        for i in range(4):
            c0 = corners[i]; c1 = corners[(i + 1) % 4]
            parts.append(bm(t0 + side * c0[0] + up * c0[1], t0 + side * c1[0] + up * c1[1], 0.2, 0.2, col))
            if k < nb:
                t1 = a + d * ((k + 1) / nb)
                e0, e1 = (c0, c1) if (k + i) % 2 == 0 else (c1, c0)
                parts.append(bm(t0 + side * e0[0] + up * e0[1], t1 + side * e1[0] + up * e1[1], 0.16, 0.16, col))
    put(mf.concat(parts), steel, collide=None)
    put(bm(a + up * (w + 0.12), b + up * (w + 0.12), 2.2, 0.14, np.array(SOOT) * 1.6), steel)       # the plank you walk on
    s.box_collider(tuple((a + b) / 2), (2.6, 2.5, L), yaw=yaw_to(a, b), rotation=None, name="boom")


def build_crest():
    for phi, paint, variant in CRANES:
        portal_crane(phi, paint, variant)
    fallen_boom()
    # gate piers on the downstream rail, each with an amber strobe
    for k, phi in enumerate(STROBES):
        Mx = crest_frame(phi)
        put(bx(1.5, 3.0, 1.5, 0.0, -0.1, -6.2, tint=(0.86, 0.84, 0.80)).transform(Mx), conc, collide="box")
        put(bx(0.55, 0.45, 0.55, 0.0, 2.9, -6.2).transform(Mx), amber, collide=None, shadows=False)
        if k % 2 == 0:
            s.light(P(Mx, (0.0, 3.4, -5.4)), "#ffb03a", intensity=6.0, range=16.0)
    # jersey barriers in chicanes, dead trucks, drums: cover on a road that is otherwise a 600 m lane
    r7 = np.random.default_rng(707)
    for phi in (-44.0, -35.0, -10.0, -6.0, 7.0, 15.0, 33.0, 42.0):
        Mx = crest_frame(phi)
        sgn = 1 if int(phi) % 2 == 0 else -1
        for j in range(3):
            put(bx(3.2, 0.95, 0.7, -3.4 + 3.4 * j, -0.05, sgn * (2.6 - 1.3 * j), yaw=float(r7.normal(0, 9)),
                   tint=np.array([0.9, 0.87, 0.82]) * float(r7.uniform(0.8, 1.0))).transform(Mx), conc, collide="box")
        if r7.random() < 0.6:
            put(bx(0.9, 0.55, 0.7, -1.0, 0.9, sgn * 1.9, yaw=20.0, tint=np.array([RUST, TEAL, MUSTARD][int(r7.integers(3))]) * 1.1).transform(Mx), steel, collide="box")
        tag(P(Mx, (0.0, 0.42, sgn * 1.3 - 0.37)), tuple(Mx[:3, 2] * -1.0), 0.8, ["skull", "bolt", "teeth", "hand", "cross"][int(r7.integers(5))])
    for (phi, body, flip) in ((-38.5, TEAL, 0), (11.5, RUST, 1), (39.0, np.array(BONE) * 0.9, 0)):
        truck(crest_frame(phi) @ translate(0.0, 0.0, 2.6 if flip else -2.4) @ rot_y(84.0 if flip else -97.0), body, burnt=bool(flip))
    for (phi, z_) in ((-27.5, 4.6), (-5.4, -4.2), (22.0, 4.8), (31.0, -4.4), (47.0, 3.8)):
        Mx = crest_frame(phi)
        for j in range(3):
            dr = mf.cylinder(0.32, 0.95, 8).move(0.75 * j - 0.6, 0.0, z_ + 0.3 * (j % 2))
            put(colored(dr, [OXBLOOD, TEAL, MUSTARD][j]).transform(Mx), steel, collide="mesh")


def truck(Mx, body, burnt=False):
    """A dead flatbed: cab, bed, six wheels. +z is its nose."""
    c = np.array(SOOT) * 1.3 if burnt else np.array(body)
    parts = [bx(2.5, 1.7, 2.3, 0.0, 0.9, 2.6, tint=c), bx(2.4, 0.9, 1.5, 0.0, 0.75, 4.3, tint=c * 0.9),
             bx(2.6, 0.35, 5.6, 0.0, 0.95, -1.4, tint=np.array(RUST) * 0.9), bx(2.6, 1.1, 0.14, 0.0, 1.3, 1.35, tint=c * 0.8),
             bx(0.14, 0.7, 5.6, -1.25, 1.3, -1.4, tint=c * 0.8), bx(0.14, 0.7, 5.6, 1.25, 1.3, -1.4, tint=c * 0.8)]
    for (wx_, wz_) in ((-1.15, 3.6), (1.15, 3.6), (-1.15, -1.0), (1.15, -1.0), (-1.15, -2.6), (1.15, -2.6)):
        parts.append(bx(0.42, 1.0, 1.0, wx_, 0.0, wz_, tint=np.array(INK) * 0.9))
    m = mf.concat(parts).transform(Mx)
    put(m, steel)
    claim(float(Mx[0, 3]), float(Mx[2, 3]), 5.0)


# =============================================================================================== the galleries
GAL_W = 6.0
GAL_IN = {GALLERY[0]: 7.4, GALLERY[1]: 8.8}                   # degrees from the Breach line where each gallery stops


def gallery_pt(gy, phi, back=3.0, up=0.0):
    """A point on a gallery deck, `back` metres out from the face."""
    return arc_pt(phi, float(face_r(gy)) - back, gy + up)


def build_galleries():
    for gy in GALLERY:
        rf = float(face_r(gy))
        lim = face_phi_max(gy) + 0.6
        for sg in (-1, 1):
            p0, p1 = sorted((sg * GAL_IN[gy], sg * lim))
            deck = [(rf + 0.5 - ARC_R, gy - 0.75), (rf - GAL_W - ARC_R, gy - 0.75), (rf - GAL_W - ARC_R, gy), (rf + 0.5 - ARC_R, gy)]
            add(arc_sweep(deck, p0, p1, step=8.0), conc, collide="mesh")
            # outer rail with missing lengths
            cur = p0 + 0.3
            r8 = np.random.default_rng(int(gy) * 7 + (3 if sg > 0 else 5))
            while cur < p1 - 2.0:
                run = float(r8.uniform(5.0, 11.0))
                e = min(cur + run, p1 - 0.5)
                rail = [(rf - GAL_W - ARC_R, gy - 0.1), (rf - GAL_W + 0.4 - ARC_R, gy - 0.1), (rf - GAL_W + 0.4 - ARC_R, gy + 1.0), (rf - GAL_W - ARC_R, gy + 1.0)]
                w_ = arc_sweep(rail, cur, e, step=9.0)
                caps = [mf.box(0.42, 1.12, 0.16).rotate(y=q).move(*arc_pt(q, rf - GAL_W + 0.2, gy - 0.1)) for q in (cur, e)]
                add(mf.concat([w_] + caps), conc, collide="mesh")
                mid = (cur + e) / 2
                put(bx(1.6, 0.14, 0.12, 0.0, 0.62, 0.0).transform(crest_frame(mid, rf - GAL_W - 0.07, gy)), amber, collide=None, shadows=False)
                cur = e + float(r8.uniform(0.5, 1.4))
            # brackets under the deck, doors in the face
            for ph in np.arange(p0 + 1.6, p1 - 0.5, 3.6):
                a_ = arc_pt(ph, rf - GAL_W + 0.5, gy - 0.7); b_ = arc_pt(ph, float(face_r(gy - 6.6)) + 0.3, gy - 6.6)
                put(bm(a_, b_, 0.55, 0.8, (0.80, 0.78, 0.74)), conc, collide=None)
            for ph in np.arange(p0 + 3.0, p1 - 2.0, 7.3):
                put(bx(1.7, 2.5, 0.25, 0.0, 0.0, 0.16).transform(crest_frame(ph, rf, gy)), dark_m, collide=None, shadows=False)
            # the inner end: a stub wall and a hot-pink rag, so the end reads from across the gorge
            end = sg * GAL_IN[gy]
            put(bx(0.4, 1.3, GAL_W, 0.0, -0.1, -GAL_W / 2 + 0.2).transform(crest_frame(end, rf, gy)), conc, collide="box")


# =============================================================================================== intake wells
WELL_TOP = CREST + 0.4
BEND_R = 22.0
MOUTH_Z = -10.5                                   # the penstocks come out of the head blocks here


def tunnel_path(wx, wz):
    pts = [(wx, y, wz) for y in np.linspace(WELL_TOP, TUNNEL_Y + BEND_R, 10)]
    for t in np.linspace(0, math.pi / 2, 8)[1:]:
        pts.append((wx, TUNNEL_Y + BEND_R - BEND_R * math.sin(t), wz - BEND_R + BEND_R * math.cos(t)))
    for z in np.linspace(wz - BEND_R, MOUTH_Z, 6)[1:]:
        pts.append((wx, TUNNEL_Y, z))
    return np.array(pts, float)


def build_wells():
    circ = WELL_R * WELL_PROFILE
    ring_p = 0.975 * circ
    for (wx, wz) in WELLS:
        path = tunnel_path(wx, wz)
        tv = np.gradient(path, axis=0); tv /= np.linalg.norm(tv, axis=1, keepdims=True)
        b = np.tile([1.0, 0.0, 0.0], (len(path), 1))
        n = np.cross(tv, b)
        depth = np.clip((WELL_TOP - path[:, 1]) / 120.0, 0, 1)
        out_k = smoothstep(wz - BEND_R - 6.0, MOUTH_Z, path[:, 2]) * (path[:, 1] < TUNNEL_Y + 1.0)
        k = 0.95 - 0.5 * depth + 0.45 * out_k
        rc = np.stack([k * 0.95, k * 1.0, k * 0.98], -1)
        tube = frame_sweep(path, circ, b, n, True, "poly", row_colors=rc).flip()
        add(tube, conc, collide="mesh", shadows=False, grimy=False)
        rings = []
        for i in list(range(1, len(path) - 1, 2)):
            seg = np.array([path[i] - tv[i] * 0.35, path[i] + tv[i] * 0.35])
            rings.append(frame_sweep(seg, ring_p, b[i:i + 2] if i + 2 <= len(b) else b[-2:], np.stack([n[i], n[i]]), True, "poly").flip())
        rm = mf.concat(rings); rm.tags = None
        add(rm, mint, collide=None, shadows=False)
        s.light((wx, TUNNEL_Y, MOUTH_Z + 6.0), "#7dffd0", intensity=7.0, range=20.0)
        # Extend the flared tower to the outlet. The exterior adds opaque concrete
        # and outward-facing collision while the original bore faces inward.
        outer_path = np.concatenate([path[:1], [(wx, 168.4, wz), (wx, 160.0, wz)], path[1:]])
        wall_radii = np.full((len(outer_path), 1), WELL_WALL_R)
        wall_radii[:2] = WELL_LIP_R
        outer_rows = np.r_[0, 0, np.arange(len(path))]
        wall_tone = 0.80 + 0.2 * smoothstep(151.0, 160.0, outer_path[:, 1])
        wall_colors = wall_tone[:, None] * [1.03, 1.0, 0.94]
        shell = frame_sweep(outer_path, WELL_PROFILE, b[outer_rows] * wall_radii, n[outer_rows] * wall_radii,
                            row_colors=wall_colors)
        add(shell, conc, collide="mesh", shadows=False, grimy=False)
        lip = mf.ring(WELL_LIP_R, WELL_R, len(WELL_PROFILE)).rotate(y=90).move(wx, WELL_TOP, wz)
        add(lip, conc, collide="mesh", shadows=False)
        put(mf.pipe(WELL_R + 0.06, WELL_R - 0.25, 0.5, 16).move(wx, WELL_TOP - 0.1, wz), mint, collide=None, shadows=False)
        # the footbridge from the crest
        zc = ARC_C[1] + math.sqrt(257.0 ** 2 - wx ** 2)
        walkway((wx, CREST + 0.25, zc - 0.6), (wx, WELL_TOP + 0.02, wz - WELL_R - 3.0), 3.2, tint=np.array(SEAGREEN) * 1.2)
        for zt in (zc + 6.0, zc + 13.0):
            for sx in (-1.3, 1.3):
                put(bm((wx + sx, SILT_Y - 1.0, zt), (wx + sx * 0.6, CREST, zt), 0.3, 0.3, np.array(SEAGREEN) * 0.9), steel, collide=None)
        claim(wx, wz, WELL_R + 5.0)


# =============================================================================================== the powerhouse
HALL_PIERS = [-54.0, -43.0, -32.0, -21.0]


def build_powerhouse():
    # the apron: one stained concrete quay under both halls and the court
    lin_x = np.arange(-84.0, 84.1, 6.0); lin_z = np.arange(-84.0, 0.1, 6.0)
    X, Z = np.meshgrid(lin_x, lin_z)
    ap = grid_mesh(X, Z, APRON_Y)
    k = (0.68 + 0.22 * nz.fbm2(ap.P[:, 0] / 23.0, ap.P[:, 2] / 23.0, 3, seed=101) + 0.12 * nz.fbm2(ap.P[:, 0] / 7.0, ap.P[:, 2] / 7.0, 2, seed=103)
         - 0.22 * smoothstep(-26.0, -2.0, ap.P[:, 2]) - 0.16 * np.exp(-((ap.P[:, 0]) / 7.0) ** 2) * smoothstep(-84.0, -40.0, ap.P[:, 2]))
    ap.C[:, :3] = np.stack([k, k * 0.98, k * 0.95], -1).astype(np.float32)
    add(ap, conc, collide="mesh", shadows=False, grimy=False)
    quay = []
    for (x0, z0, x1, z1) in ((-84, -84, 84, -84), (-84, -84, -84, 0), (84, -84, 84, 0)):
        quay.append(bm((x0, APRON_Y - 2.06, z0), (x1, APRON_Y - 2.06, z1), 1.2, 4.0, (0.62, 0.62, 0.6)))
    put(mf.concat(quay), conc, collide="box")
    r9 = np.random.default_rng(909)
    for sg in (-1, 1):
        x0, x1 = sorted((sg * HALLS[1][0], sg * HALLS[1][1]))
        wx = sg * WELLS[1][0]
        xc = (x0 + x1) / 2
        top = HALL_TOP
        # ---- head block: the hall's north end, the penstock comes out of it
        # Match the shaft's exact outlet profile where it meets this concrete face.
        hole = WELL_R * WELL_PROFILE + (wx, TUNNEL_Y)
        pts, tris = mf.triangulate([(x0, -0.5), (x1, -0.5), (x1, top + 1.0), (x0, top + 1.0)], holes=[hole])
        plate = mf.Mesh(np.stack([pts[:, 0], pts[:, 1], np.full(len(pts), MOUTH_Z)], 1), np.asarray(tris), None, pts.copy())
        if plate.N[:, 2].mean() > 0:
            plate.flip()
        kk = 0.78 - 0.25 * np.clip((plate.P[:, 1] - 2.0) / -6.0, -1, 0) * 0 + 0.0
        plate.C[:, :3] = np.float32(0.8)
        cap = mf.concat([mf.quad((x0, top + 1.0, MOUTH_Z), (x1, top + 1.0, MOUTH_Z), (x1, top + 1.0, 4.0), (x0, top + 1.0, 4.0)),
                         mf.quad((x0, -0.5, MOUTH_Z), (x0, top + 1.0, MOUTH_Z), (x0, top + 1.0, 4.0), (x0, -0.5, 4.0)),
                         mf.quad((x1, -0.5, MOUTH_Z), (x1, -0.5, 4.0), (x1, top + 1.0, 4.0), (x1, top + 1.0, MOUTH_Z))])
        for q in (cap,):
            tri = q.P[q.I]; fn = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]); cen = tri.mean(1)
            want = np.where(np.abs(fn[:, 1:2]) > np.abs(fn[:, 0:1]), [0.0, 1.0, 0.0], np.sign(cen[:, 0:1] - xc) * [1.0, 0.0, 0.0])
            fl = (fn * want).sum(1) < 0
            q.I[fl] = q.I[fl][:, ::-1]
            q.recompute_normals()
            q.UV = (np.stack([q.P[:, 0] + q.P[:, 2], q.P[:, 1] + q.P[:, 2] * 0.0], -1)).astype(np.float32)
            q.C[:, :3] = np.float32(0.84)
        blk = mf.concat([plate, cap]); blk.tags = None
        add(blk, conc, collide="mesh")
        put(mf.pipe(WELL_R + 0.9, WELL_R, 0.8, 16).rotate(x=90).move(wx, TUNNEL_Y, MOUTH_Z - 0.75), steel, collide=None)
        # ---- floor, piers, walls
        put(bx(x1 - x0, 0.3, MOUTH_Z - HALL_Z[0], xc, APRON_Y - 0.12, (MOUTH_Z + HALL_Z[0]) / 2, tint=(0.55, 0.54, 0.53)), conc, collide="box", shadows=False)
        tone = np.array([0.92, 0.89, 0.84]) if sg > 0 else np.array([0.86, 0.86, 0.84])
        for xs in (x0 + 0.8, x1 - 0.8):
            court = (xs - xc) * sg < 0
            for zp in HALL_PIERS:
                put(bx(1.6, top - APRON_Y, 1.6, xs, APRON_Y, zp + 0.8, tint=tone), conc, collide="box")
            zs = HALL_PIERS + [MOUTH_Z - 0.8]
            for i in range(len(zs) - 1):
                za, zb = zs[i] + 1.6, zs[i + 1]
                zm = (za + zb) / 2; ln = zb - za
                gone = r9.random() < (0.35 if court else 0.15)
                if not gone:
                    put(bx(0.6, 6.5, ln, xs, APRON_Y, zm, tint=tone * 0.95), conc, collide="box")
                put(bx(0.9, 3.4, ln, xs, top - 3.4, zm, tint=tone), conc, collide="box")                # spandrel beam
                for f in (0.33, 0.67):                                                                  # mullions
                    if r9.random() < 0.8:
                        put(bx(0.25, top - 3.4 - APRON_Y - (0 if gone else 6.5), 0.25, xs, APRON_Y + (0 if gone else 6.5), za + ln * f, tint=SOOT), steel, collide=None)
                if r9.random() < 0.55:                                                                  # cladding that is still up
                    hh = float(r9.uniform(6.0, 14.0)); y0 = float(r9.uniform(8.5, top - 4.0 - hh))
                    cl = bx(0.12, hh, ln * float(r9.uniform(0.4, 0.8)), xs + (0.35 if xs > xc else -0.35), y0, zm + float(r9.uniform(-1, 1)),
                            tint=[OXBLOOD, TEAL, np.array(BONE) * 0.9, RUST, SEAGREEN][int(r9.integers(5))])
                    put(cl, scrap, collide="box")
        # south front: two wall wings and a lintel; the gap is the way out for anything that comes down the penstock
        gw = 13.0
        for (xa, xb) in ((x0, wx - gw), (wx + gw, x1)):
            if xb - xa > 1.0:
                put(bx(xb - xa, top - APRON_Y, 1.2, (xa + xb) / 2, APRON_Y, HALL_Z[0] + 0.6, tint=tone), conc, collide="box")
        put(bx(2 * gw + 0.2, 5.0, 1.2, wx, top - 5.0, HALL_Z[0] + 0.6, tint=tone * 0.96), conc, collide="box")
        # roof deck at the south end (a pad stage) and the perimeter beams
        put(bx(x1 - x0, 0.5, 5.0, xc, top - 0.5, HALL_Z[0] + 2.5, tint=tone * 0.9), conc, collide="box")
        # ---- roof: trusses on the pier lines, sheets where they have not gone
        ridge = top + 6.0
        for zp in HALL_PIERS[1:] + [-13.0]:
            put(bm((x0, top - 0.5, zp + 0.8), (x1, top - 0.5, zp + 0.8), 0.5, 0.7, SOOT), steel, collide="box")
            for (xa, xb) in ((x0, xc), (x1, xc)):
                put(bm((xa, top - 0.2, zp + 0.8), (xb, ridge, zp + 0.8), 0.4, 0.5, SOOT), steel, collide="box")
            for f in (0.25, 0.5, 0.75):
                xa = x0 + (x1 - x0) * f
                put(bm((xa, top - 0.3, zp + 0.8), (xa, top + (ridge - top) * (1 - abs(2 * f - 1)), zp + 0.8), 0.22, 0.22, SOOT), steel, collide=None)
        zs = HALL_PIERS[1:] + [-13.0]
        zs = [HALL_Z[0] + 5.0] + [z_ + 0.8 for z_ in zs]
        for i in range(len(zs) - 1):
            for side in (-1, 1):
                for half in (0, 1):
                    if r9.random() < (0.42 if sg < 0 else 0.62):
                        xa = xc + side * (x1 - x0) / 2 * (half / 2.0); xb = xc + side * (x1 - x0) / 2 * ((half + 1) / 2.0)
                        ya = ridge - (ridge - top) * (half / 2.0); yb = ridge - (ridge - top) * ((half + 1) / 2.0)
                        zm = (zs[i] + zs[i + 1]) / 2; ln = zs[i + 1] - zs[i] - 0.3
                        sheet_ = mf.beam((xa, ya + 0.25, zm), (xb, yb + 0.25, zm), ln, 0.14)
                        colored(sheet_, np.array([RUST, np.array(BONE) * 0.8, SOOT, TEAL][int(r9.integers(4))]) * 1.1)
                        put(sheet_, scrap, collide="box")
        # ---- inside: two dead generator housings off the flight line, a gantry over them
        gx = xc - sg * 15.0
        for zg in (-24.0, -40.0):
            g1 = mf.cylinder(5.2, 3.2, 14).move(gx, APRON_Y, zg); g2 = mf.cylinder(2.6, 2.4, 12, r_top=2.0).move(gx, APRON_Y + 3.2, zg)
            put(colored(mf.concat([g1, g2]), SEAGREEN if sg > 0 else OXBLOOD), steel, collide="mesh")
        put(bm((x0 + 1.6, top - 5.5, -32.0), (x1 - 1.6, top - 5.5, -32.0), 1.4, 2.0, np.array(MUSTARD) * 1.1), steel, collide="box")
        put(bx(0.2, 9.0, 0.2, gx, top - 14.5, -32.0, tint=SOOT), steel, collide=None)
        put(bx(1.2, 1.2, 1.0, gx, top - 15.4, -32.0, tint=MUSTARD), steel, collide="box")
        claim(xc, -32.0, 30.0)
    # ---- the court between the halls: tool sheds, a tank, drums; the Cannon's plinth is built with the pads
    put(bx(7.0, 3.2, 5.0, -10.5, APRON_Y, -47.0, yaw=8.0, tint=TEAL), scrap, collide="box")
    put(bx(7.6, 0.25, 5.6, -10.5, APRON_Y + 3.2, -47.0, yaw=8.0, tint=RUST, roll=5.0), scrap, collide="box")
    tank = mf.cylinder(2.6, 8.0, 14).rotate(z=90).move(77.0, APRON_Y + 3.3, -72.0)
    kt = 0.75 + 0.3 * nz.fbm2(tank.P[:, 0] / 2.0, tank.P[:, 1] / 2.0 + tank.P[:, 2], 2, seed=141)
    tank.C[:, :3] = (np.array(BONE)[None] * 0.95 * kt[:, None] * (0.7 + 0.3 * smoothstep(APRON_Y + 0.8, APRON_Y + 4.5, tank.P[:, 1]))[:, None]).astype(np.float32)
    put(tank, steel, collide="mesh")
    for xc_ in (71.0, 75.0):
        put(bx(0.7, 1.2, 4.6, xc_, APRON_Y, -72.0, tint=(0.7, 0.7, 0.68)), conc, collide="box")
    pud = []
    for (x_, z_, rx, rz) in ((-4.5, -50.5, 3.4, 2.0), (5.5, -55.0, 2.4, 3.6), (-1.0, -66.0, 4.6, 2.6), (8.0, -40.5, 1.8, 2.4), (-11.0, -58.0, 2.2, 1.6), (2.0, -76.0, 3.0, 2.0)):
        d_ = mf.disc(1.0, 10); d_.P[:, 0] *= rx; d_.P[:, 2] *= rz
        d_.P[:, 0] += 0.5 * np.sin(d_.P[:, 2] * 2.1); d_.move(x_, APRON_Y + 0.025, z_)
        d_.UV = d_.P[:, [0, 2]].astype(np.float32).copy()
        pud.append(d_)
    pm = mf.concat(pud); pm.tags = None
    add(pm, tar_m, collide=None, shadows=False, grimy=False)


# =============================================================================================== shared dressing
def panel(center, normal, w, h, up=(0.0, 1.0, 0.0), tint=None):
    """A flat rectangle facing `normal` (windows, rags, plates)."""
    n = unit(normal); u_ = np.asarray(up, float)
    u_ = unit(u_ - n * float(u_ @ n)); r_ = np.cross(u_, n)
    c = np.asarray(center, float)
    Pv = np.array([c - r_ * w / 2 - u_ * h / 2, c + r_ * w / 2 - u_ * h / 2, c + r_ * w / 2 + u_ * h / 2, c - r_ * w / 2 + u_ * h / 2])
    m = mf.Mesh(Pv, np.array([[0, 1, 2], [0, 2, 3]]), None, np.array([[0.0, 0.0], [w, 0.0], [w, h], [0.0, h]]))
    if (m.N @ n).mean() < 0:
        m.flip()
    if tint is not None:
        colored(m, tint)
    return m


def rubble(x, y, z, r, n, rng, mat=None, tint=(0.62, 0.60, 0.58)):
    """A heap of broken concrete: n skewed slabs inside radius r, half sunk into what they lie on."""
    mat = mat or conc
    for _ in range(n):
        a_ = float(rng.uniform(0, 2 * math.pi)); d_ = r * math.sqrt(float(rng.random()))
        w_ = float(rng.uniform(0.6, 1.9)) * (0.6 + r / 7.0)
        m = bx(w_, w_ * float(rng.uniform(0.3, 0.8)), w_ * float(rng.uniform(0.6, 1.5)), x + d_ * math.cos(a_), y - 0.22 * w_, z + d_ * math.sin(a_),
               yaw=float(rng.uniform(0, 180)), tint=np.array(tint) * float(rng.uniform(0.72, 1.08)), pitch=float(rng.normal(0, 13)), roll=float(rng.normal(0, 13)))
        put(m, mat, collide="box" if w_ > 1.5 else None, shadows=False)


def cut_ranges(ranges, gaps):
    """Remove the gap intervals from a list of (a, b) intervals."""
    out = []
    for (a, b) in ranges:
        segs = [(a, b)]
        for (ga, gb) in gaps:
            nxt = []
            for (p, q) in segs:
                if gb <= p or ga >= q:
                    nxt.append((p, q)); continue
                if ga > p:
                    nxt.append((p, ga))
                if gb < q:
                    nxt.append((gb, q))
            segs = nxt
        out += [(p, q) for (p, q) in segs if q - p > 1.0]
    return out


def drums(x, y, z, n, rng, spread=1.4):
    for j in range(n):
        dr = mf.cylinder(0.32, 0.95, 8).move(x + float(rng.uniform(-spread, spread)), y, z + float(rng.uniform(-spread, spread)))
        put(colored(dr, [OXBLOOD, TEAL, MUSTARD, RUST, SOOT][int(rng.integers(5))]), steel, collide="mesh")


def fire_drum(x, y, z, light=True):
    """A drum with a fire in it: the squatters' lamp."""
    put(colored(mf.cylinder(0.36, 0.95, 8).move(x, y, z), np.array(SOOT) * 0.9), steel, collide="mesh")
    put(mf.cylinder(0.30, 0.06, 8).move(x, y + 0.93, z), amber, collide=None, shadows=False)
    if light:
        s.light((x, y + 1.7, z), "#ffb03a", intensity=4.0, range=10.0)


def rag_mesh(corner, w, h, tint, seed=0, yaw=0.0):
    """A torn flag hanging from `corner` (its top inner corner): uneven lower edge, a bite out of the fly."""
    r = np.random.default_rng(1000 + seed)
    xs = np.linspace(0.0, w, 5)
    low = -h * np.array([1.0, float(r.uniform(0.75, 1.0)), float(r.uniform(0.45, 0.9)), float(r.uniform(0.7, 1.05)), float(r.uniform(0.3, 0.7))])
    top = -0.12 * xs * float(r.uniform(0.5, 1.5))
    Pv = np.concatenate([np.stack([xs, top, 0.06 * np.sin(xs * 2.5 + seed)], 1), np.stack([xs, low, 0.25 * np.sin(xs * 1.7 + seed)], 1)])
    I = []
    for i in range(4):
        I += [(i, i + 5, i + 6), (i, i + 6, i + 1)]
    m = mf.Mesh(Pv, np.array(I), None, Pv[:, :2].copy())
    m.C[:, :3] = (np.asarray(tint, float)[None] * (1.0 - 0.3 * (Pv[:, 1] / -h))[:, None]).astype(np.float32)
    if yaw:
        m.rotate(y=yaw)
    return m.move(*corner)


def mast(x, y, z, h, glow=None, tint=None, rag=None, lean=0.0):
    """A pole with an optional lamp head and a rag: the map's way markers."""
    top = (x + h * math.sin(math.radians(lean)), y + h, z)
    put(bm((x, y - 0.4, z), top, 0.22, 0.22, tint if tint is not None else np.array(SOOT) * 1.3), steel, collide=None)
    if glow is not None:
        put(bx(0.5, 0.4, 0.5, top[0], top[1], top[2]), glow, collide=None, shadows=False)
    if rag is not None:
        put(rag_mesh((top[0], top[1] - 0.15, top[2]), 1.7, 2.3, np.array(rag) * 1.2, seed=int(abs(x * 7 + z * 13)) % 97), cloth, collide=None, shadows=False)


# =============================================================================================== spillway chutes
def build_chutes():
    """Two concrete chutes down the abutments: gate works on the rim, a 40 degree run, a ski-jump lip over the town."""
    hw = CHUTE_W / 2
    prof = [(-hw - 0.9, 2.4), (-hw, 2.4), (-hw, 0.25), (hw, 0.25), (hw, 2.4), (hw + 0.9, 2.4), (hw + 0.9, -1.5), (-hw - 0.9, -1.5)]
    strip = [(-0.3, 0.3), (0.3, 0.3)]
    r1 = np.random.default_rng(111)
    for sg in (-1, 1):
        path = CHUTES[sg]
        b, n = path_frames(path)
        sl = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))])
        k = 0.82 + 0.10 * nz.fbm2(sl / 23.0, sl * 0 + 3.0 + sg, 2, seed=131) - 0.20 * smoothstep(sl[-1] - 70.0, sl[-1], sl)
        add(frame_sweep(path, prof, b, n, True, "poly", row_colors=np.stack([k, k * 0.98, k * 0.94], -1)), conc, collide="mesh")
        off = -hw * 0.4 * sg
        for (i0, i1) in ((3, 9), (11, 18), (21, 29), (32, len(path) - 1)):                    # the seep line you follow down
            seg = path[i0:i1 + 1] + b[i0:i1 + 1] * off
            put(frame_sweep(seg, strip, b[i0:i1 + 1], n[i0:i1 + 1], False, "n"), mint, collide=None, shadows=False)
        # gate works at the head
        f = path[1] - path[0]
        yaw = math.degrees(math.atan2(f[0], f[2]))
        Mx = M_place(tuple(path[0]), yaw=yaw)
        tone = np.array([0.86, 0.84, 0.80])
        parts = [bx(1.8, 12.5, 7.5, px, -1.5, -1.0, tint=tone) for px in (-hw - 0.9, -hw / 3, hw / 3, hw + 0.9)]
        parts.append(bx(CHUTE_W + 5.0, 1.3, 4.4, 0.0, 11.0, -1.0, tint=tone * 0.93))
        put(mf.concat(parts).transform(Mx), conc, collide="box")
        leaves = []
        for j, (gx_, gw_) in enumerate(((-6.45, 5.2), (0.0, 4.2), (6.45, 5.2))):
            st = (j + (0 if sg > 0 else 2)) % 3
            col = np.array([OXBLOOD, TEAL, MUSTARD][j]) * 1.05
            if st == 0:
                leaves.append(bx(gw_, 5.2, 0.35, gx_, 5.4, -1.0, tint=col))                    # raised
            elif st == 1:
                leaves.append(bx(gw_, 5.2, 0.35, gx_, 1.5, -1.0, tint=col, roll=7.0))          # jammed half way, askew
            else:
                leaves.append(bx(gw_, 0.35, 5.2, gx_ + 0.8, 0.3, 11.0, yaw=17.0, tint=col))    # torn out, lying in the chute
        put(mf.concat(leaves).transform(Mx), steel, collide="box")
        put(bx(5.0, 3.0, 3.6, sg * 4.0, 12.3, -1.0, tint=np.array(BONE) * 0.95).transform(Mx), scrap, collide="box")
        put(bx(5.6, 0.25, 4.2, sg * 4.0, 15.3, -1.0, tint=RUST, roll=5.0).transform(Mx), scrap, collide="box")
        put(bx(0.6, 0.45, 0.6, -sg * 6.0, 12.3, -1.0).transform(Mx), amber, collide=None, shadows=False)
        s.light(P(Mx, (-sg * 6.0, 13.0, 1.0)), "#ffb03a", intensity=7.0, range=20.0)
        claim(float(path[0][0]), float(path[0][2]), 14.0)
        # the lip: two rag masts, and what the last flood left in the bucket
        lip = path[-1]; bl = b[-1]
        for sd in (-1, 1):
            q = lip + bl * sd * (hw + 0.45)
            mast(float(q[0]), float(q[1]) + 2.4, float(q[2]), 6.0, glow=pink, rag=HOTPINK if sd > 0 else BONE, lean=4.0 * sd)
        mid = path[len(path) - 6]
        rubble(float(mid[0]), float(mid[1]) + 0.3, float(mid[2]), 4.0, 7, r1)
        if DECALS is not None:
            for i_ in (6, 14, 24):
                q = path[i_] + b[i_] * (hw - 0.02) * sg
                tag(q + n[i_] * 1.35, -b[i_] * sg, 2.0, ["teeth", "arrow", "hand"][i_ % 3], up=n[i_], tint=1.0)


# =============================================================================================== the Arch
ARCH_HALF = 232.0
ARCH_W = 12.0
FALLEN = (58.0, 92.0)                             # the bay that went into the flood
RIB_CROWN, RIB_SPRING, RIB_HALF = 158.0, 86.0, 128.0
BAY_Z = ARCH_Z + ARCH_W / 2 + 6.2                 # north edge of the viewing bay
WARM = (0.0, ARCH_DECK, BAY_Z - 1.2)              # the warm-up stands at the notch where the middle of the bay broke away


def rib_y(x):
    return RIB_CROWN - (RIB_CROWN - RIB_SPRING) * (float(x) / RIB_HALF) ** 2


def build_arch():
    """The road bridge downstream: an open-spandrel concrete arch, one bay gone, and the best view of the dam."""
    z0 = ARCH_Z
    tone = np.array([0.86, 0.83, 0.79])
    r5 = np.random.default_rng(505)
    ends = (-ARCH_HALF - 6.0, ARCH_HALF + 6.0)
    for (xa, xb) in cut_ranges([ends], [FALLEN]):
        put(bm((xa, ARCH_DECK - 0.8, z0), (xb, ARCH_DECK - 0.8, z0), ARCH_W, 1.6, tone * 0.92), conc, collide="box")
        put(bm((xa + 0.4, ARCH_DECK + 0.03, z0), (xb - 0.4, ARCH_DECK + 0.03, z0), 8.6, 0.1, (0.9, 0.9, 0.9)), road_m, collide=None, shadows=False)
    # the viewing bay
    put(bx(17.0, 1.2, 6.4, 0.0, ARCH_DECK - 1.2, z0 + ARCH_W / 2 + 3.0, tint=tone * 0.96), conc, collide="box")
    for sx in (-7.0, 0.0, 7.0):
        put(bm((sx, ARCH_DECK - 1.3, z0 + ARCH_W / 2 + 5.6), (sx, ARCH_DECK - 5.2, z0 + ARCH_W / 2 - 0.5), 0.7, 0.9, tone * 0.8), conc, collide=None)
    for sx in (-8.3, 8.3):
        put(bx(0.4, 1.1, 6.2, sx, ARCH_DECK, z0 + ARCH_W / 2 + 3.0, tint=tone), conc, collide="box")
    for sg in (-1, 1):                                                                           # the two prongs that are left of the front
        put(bx(3.6, 1.0, 4.2, sg * 6.7, ARCH_DECK - 1.0, BAY_Z + 2.0, tint=tone * 0.9), conc, collide="box")
        put(bx(0.4, 1.1, 4.2, sg * 8.3, ARCH_DECK, BAY_Z + 2.0, tint=tone), conc, collide="box")
        put(bm((sg * 6.7, ARCH_DECK - 1.0, BAY_Z + 3.8), (sg * 6.7, ARCH_DECK - 6.0, BAY_Z - 5.0), 0.7, 0.9, tone * 0.8), conc, collide=None)
        for j in range(4):
            zz = BAY_Z + 0.3 + 1.1 * j
            put(bm((sg * 4.9, ARCH_DECK - 0.5, zz), (sg * (4.9 - float(r5.uniform(0.6, 1.9))), ARCH_DECK - 0.5 - float(r5.uniform(0.2, 1.3)), zz + float(r5.uniform(-0.3, 0.3))), 0.08, 0.08, RUST),
                dark_m, collide=None, shadows=False)
    for (sx, zz, lean) in ((-5.2, 3.9, 24.0), (-8.0, 4.0, -8.0), (5.3, 3.8, -31.0), (7.9, 4.0, 9.0)):      # what is left of the front rail
        put(bx(0.14, 1.0, 0.14, sx, ARCH_DECK, BAY_Z + zz, tint=RUST, pitch=lean), steel, collide=None)
    fire_drum(-6.9, ARCH_DECK, BAY_Z + 2.6)
    drums(6.4, ARCH_DECK, BAY_Z + 1.4, 2, r5, spread=0.5)
    mast(-7.9, ARCH_DECK, BAY_Z + 3.7, 5.6, rag=HOTPINK, lean=-5.0)
    lt = (7.7 + 0.9, ARCH_DECK + 6.2, BAY_Z + 3.6)
    put(bm((7.7, ARCH_DECK, BAY_Z + 3.6), lt, 0.22, 0.22, np.array(SEAGREEN) * 0.9), steel, collide=None)
    put(bx(0.8, 0.24, 0.5, lt[0] - 0.5, lt[1] - 0.1, lt[2]), amber, collide=None, shadows=False)
    s.light((lt[0] - 0.5, lt[1] - 1.0, lt[2]), "#ffb03a", intensity=5.0, range=12.0)
    tag((-6.7, ARCH_DECK + 0.02, BAY_Z + 0.9), (0.0, 1.0, 0.0), 2.6, "spiral", up=(0.0, 0.0, 1.0))
    tag((6.8, ARCH_DECK + 0.02, BAY_Z + 2.6), (0.0, 1.0, 0.0), 2.4, "teeth", up=(0.0, 0.0, 1.0), spin=20.0)
    # parapets, with lengths missing
    for side in (-1, 1):
        zz = z0 + side * (ARCH_W / 2 - 0.25)
        runs = []; x = ends[0]
        while x < ends[1]:
            ln = float(r5.uniform(14.0, 30.0)); xb = min(x + ln, ends[1])
            runs.append((x, xb))
            x = xb + (float(r5.uniform(2.5, 8.0)) if r5.random() < 0.28 else 0.0)
        gaps = [(FALLEN[0] - 1.0, FALLEN[1] + 1.0)] + ([(-8.5, 8.5)] if side > 0 else [])
        for (xa, xb) in cut_ranges(runs, gaps):
            put(bm((xa, ARCH_DECK + 0.55, zz), (xb, ARCH_DECK + 0.55, zz), 0.5, 1.1, tone * float(r5.uniform(0.9, 1.04))), conc, collide="box")
    # ribs, spandrel columns, cross beams
    xs = np.linspace(-RIB_HALF - 10.0, RIB_HALF + 10.0, 21)
    for zr in (z0 - 3.6, z0 + 3.6):
        for i in range(len(xs) - 1):
            put(bm((xs[i], rib_y(xs[i]), zr), (xs[i + 1], rib_y(xs[i + 1]), zr), 2.2, 3.0, tone * 0.82), conc, collide="box")
    for x in np.arange(-216.0, 216.1, 24.0):
        on_rib = abs(x) < RIB_HALF + 6.0
        yb = rib_y(x) + 1.0 if on_rib else ground_y(x, z0) - 1.5
        yt = ARCH_DECK - 1.6
        if yb > yt - 0.5:
            continue
        gone = FALLEN[0] < x < FALLEN[1]
        for zr in (z0 - 3.6, z0 + 3.6):
            put(bx(1.3, (yt - yb) * (0.42 if gone else 1.0), 1.3, x, yb, zr, tint=tone * 0.88), conc, collide="box")
        if on_rib:
            put(bm((x, yb + 0.2, z0 - 3.6), (x, yb + 0.2, z0 + 3.6), 0.9, 1.1, tone * 0.8), conc, collide=None)
    # the fallen bay: one slab still hangs from the east stub, one lies in the flood, bars stick out of both ends
    slab = mf.box(15.0, 1.4, ARCH_W).move(-7.5, -1.4, 0.0).rotate(z=41.0).move(FALLEN[1], ARCH_DECK - 0.1, z0)
    put(colored(slab, tone * 0.85), conc, collide="box")
    put(bx(16.0, 1.4, ARCH_W, 70.0, -1.0, z0 + 3.0, yaw=11.0, tint=tone * 0.7, roll=9.0), conc, collide="box")
    put(bx(7.0, 1.4, 6.0, 81.0, rib_y(81.0) + 1.4, z0 - 1.0, yaw=-20.0, tint=tone * 0.8, roll=-14.0), conc, collide="box")
    for (xe, dr) in ((FALLEN[0], 1.0), (FALLEN[1], -1.0)):
        for j in range(7):
            zz = z0 - 5.0 + 1.6 * j + float(r5.uniform(-0.3, 0.3))
            ln = float(r5.uniform(1.2, 3.4))
            put(bm((xe - dr * 0.3, ARCH_DECK - 0.9, zz), (xe + dr * ln, ARCH_DECK - 0.9 - ln * float(r5.uniform(0.2, 0.8)), zz + float(r5.uniform(-0.5, 0.5))), 0.09, 0.09, RUST),
                dark_m, collide=None, shadows=False)
    # road block at both stubs, lamp standards (three still burn), wrecks
    for (xe, dr) in ((FALLEN[0] - 5.0, 1.0), (FALLEN[1] + 5.0, -1.0)):
        for j in range(3):
            put(bx(0.7, 0.95, 3.2, xe + dr * 0.7 * (j % 2), ARCH_DECK + 0.08, z0 - 3.6 + 3.6 * j, yaw=float(r5.normal(0, 9)), tint=tone * float(r5.uniform(0.8, 1.0))), conc, collide="box")
        put(bx(0.5, 0.4, 0.5, xe, ARCH_DECK + 1.0, z0 - 3.6), amber, collide=None, shadows=False)
        s.light((xe, ARCH_DECK + 2.0, z0 - 2.0), "#ffb03a", intensity=6.0, range=15.0)
    for k, x in enumerate(np.arange(-208.0, 208.1, 52.0)):
        if FALLEN[0] - 4 < x < FALLEN[1] + 4:
            continue
        side = 1 if k % 2 else -1
        zz = z0 + side * (ARCH_W / 2 - 0.9)
        lean = float(r5.normal(0, 3.0))
        top = (x + 8.0 * math.sin(math.radians(lean)), ARCH_DECK + 8.0, zz)
        put(bm((x, ARCH_DECK, zz), top, 0.24, 0.24, np.array(SEAGREEN) * 0.9), steel, collide=None)
        put(bm(top, (top[0], top[1] + 0.3, zz - side * 2.2), 0.18, 0.18, np.array(SEAGREEN) * 0.9), steel, collide=None)
        if k in (3, 5, 8):
            put(bx(0.9, 0.22, 0.5, top[0], top[1] + 0.05, zz - side * 2.2), amber, collide=None, shadows=False)
            s.light((top[0], top[1] - 1.0, zz - side * 2.2), "#ffb03a", intensity=9.0, range=22.0)
    truck(M_place((-41.0, ARCH_DECK + 0.08, z0 - 1.6), yaw=98.0), TEAL)
    truck(M_place((49.5, ARCH_DECK + 0.08, z0 + 1.2), yaw=77.0), np.array(BONE) * 0.9, burnt=True)
    truck(M_place((141.0, ARCH_DECK + 0.08, z0 + 2.0), yaw=-104.0), OXBLOOD)
    drums(22.0, ARCH_DECK + 0.08, z0 - 3.4, 3, r5)
    drums(-96.0, ARCH_DECK + 0.08, z0 + 3.2, 4, r5)
    for (x, g_, sz) in ((-30.0, "skull", 1.0), (-13.0, "arrow", 0.95), (16.0, "teeth", 1.0), (120.0, "crown", 1.0), (-150.0, "bolt", 1.0), (34.0, "hand", 0.9)):
        tag((x, ARCH_DECK + 0.58, z0 - ARCH_W / 2 + 0.5), (0.0, 0.0, 1.0), sz, g_)
    tag((-3.0, ARCH_DECK + 0.14, z0 + 0.5), (0.0, 1.0, 0.0), 3.4, "chevrons", up=(0.0, 0.0, 1.0))
    claim(0.0, z0, 12.0)


# =============================================================================================== the drowned town
TOWN_Y = -1.9
CAUSEWAY_Y = 3.2
ROOF4 = (-21.0, -200.0, 14.0, 13.0, 8.6)                     # the squat's roof (x, z, w, d, height): FFA spawn 4 stands on it
TOWN_HALL = (24.0, -238.0)
TOWN_ROOFS = []                                              # (x, y, z) of flat roofs you can stand on


def windows(w, d, h, rng, lit=0.05):
    dark, glow = [], []
    rows = list(np.arange(1.5, h - 2.3, 3.1))
    for (axis, half, length) in ((0, w / 2, d), (2, d / 2, w)):
        for sgn in (-1, 1):
            nn = int(length // 3.0)
            for i in range(nn):
                t = (i + 0.5) / nn * length - length / 2
                for y in rows:
                    q = float(rng.random())
                    if q > 0.8:
                        continue
                    c = [0.0, y + 0.75, 0.0]; nrm = [0.0, 0.0, 0.0]
                    c[axis] = sgn * (half + 0.05); c[2 - axis] = t; nrm[axis] = sgn
                    (glow if q < lit else dark).append(panel(c, nrm, 1.0, 1.5))
    return dark, glow


def house(x, z, w, d, h, yaw, tint, roof, rng):
    Mx = M_place((x, 0.0, z), yaw=yaw)
    put(bx(w, h - TOWN_Y, d, 0.0, TOWN_Y, 0.0, tint=tint).transform(Mx), plaster, collide="box")
    dark, glow = windows(w, d, h, rng)
    for m_ in dark:
        put(m_.transform(Mx), dark_m, collide=None, shadows=False)
    for m_ in glow:
        put(m_.transform(Mx), amber, collide=None, shadows=False)
    rc = [np.array(RUST) * 1.2, np.array(TEAL) * 1.15, np.array(SOOT) * 1.6, np.array(OXBLOOD) * 1.15, np.array(BONE) * 0.85][int(rng.integers(5))]
    if roof == "gable":
        rise = float(rng.uniform(2.4, 4.4))
        r_ = mf.roof_gable(w, d, rise, 0.45) if d >= w else mf.roof_gable(d, w, rise, 0.45).rotate(y=90)
        r_.tags = None
        put(colored(r_, rc).move(0.0, h, 0.0).transform(Mx), scrap, collide="mesh")
    elif roof == "flat":
        put(colored(mf.roof_flat(w, d, 0.8, 0.3, 0.3), np.array(tint) * 0.82).move(0.0, h + 0.12, 0.0).transform(Mx), plaster, collide="box")
        TOWN_ROOFS.append(P(Mx, (0.0, h + 0.12, 0.0)))
    else:                                                    # roof gone: a ridge and what rafters are left
        rise = 3.2
        long_z = d >= w
        L = d if long_z else w; W = w if long_z else d
        parts = [bm((0.0, h + rise, -L / 2), (0.0, h + rise, L / 2), 0.25, 0.3)]
        for t in np.arange(-L / 2 + 0.6, L / 2, 1.9):
            for sd in (-1, 1):
                if rng.random() < 0.7:
                    parts.append(bm((sd * W / 2, h, t), (0.0, h + rise, t), 0.16, 0.2))
        m_ = colored(mf.concat(parts), np.array(SOOT) * 1.1)
        if not long_z:
            m_.rotate(y=90)
        m_.tags = None
        put(m_.transform(Mx), timber, collide=None)


def build_town():
    """Roofs standing out of the flood between the powerhouse and the Arch: the squatters live on top of it."""
    r4 = np.random.default_rng(404)
    paints = [np.array(BONE) * 1.05, np.array(BONE) * 0.9, np.array([0.72, 0.62, 0.54]), np.array([0.64, 0.68, 0.64]), np.array([0.78, 0.58, 0.50]),
              np.array([0.60, 0.62, 0.70]), np.array([0.84, 0.78, 0.60])]
    keep_clear = [(ROOF4[0], ROOF4[1], 11.0), (TOWN_HALL[0], TOWN_HALL[1], 14.0), (34.0, -126.0, 8.0), (-41.0, -148.0, 6.0), (41.0, -264.0, 6.0),
                  (-31.0, -258.0, 14.0)]
    cross = (-190.0, -268.0)
    for side in (-1, 1):
        for row, x_in in enumerate((7.5, 29.0)):
            z = -99.0 - (5.0 if row else 0.0)
            while z > -287.0:
                d = float(r4.uniform(8.0, 15.0)); w = float(r4.uniform(8.5, 13.0)) if row == 0 else float(r4.uniform(9.0, 15.0))
                zc = z - d / 2; xc = side * (x_in + w / 2) + float(gorge_cx(zc))
                if any(abs(zc - g) < d / 2 + 2.6 for g in cross):
                    z -= 3.0
                    continue
                z -= d + float(r4.uniform(0.5, 3.8))
                if r4.random() > 0.86 or any(abs(xc - a) < w / 2 + r and abs(zc - b_) < d / 2 + r for a, b_, r in keep_clear):
                    continue
                if abs(xc - float(gorge_cx(zc))) + w / 2 > 49.0:
                    continue
                h = float(r4.uniform(4.6, 9.5)) + (3.1 if r4.random() < 0.3 else 0.0)
                roof = ["gable", "gable", "flat", "gable", "gone"][int(r4.integers(5))]
                house(xc, zc, w, d, h, float(r4.normal(0, 2.5)), paints[int(r4.integers(len(paints)))] * float(r4.uniform(0.86, 1.02)), roof, r4)
    # ---- the squat (flat roof, half its parapet gone): a tent, a fire, rags
    x, z, w, d, h = ROOF4
    put(bx(w, h - TOWN_Y, d, x, TOWN_Y, z, tint=np.array(BONE) * 0.96), plaster, collide="box")
    dark, glow = windows(w, d, h, r4, lit=0.12)
    for m_ in dark:
        put(m_.move(x, 0.0, z), dark_m, collide=None, shadows=False)
    for m_ in glow:
        put(m_.move(x, 0.0, z), amber, collide=None, shadows=False)
    put(bx(w + 0.5, 0.3, d + 0.5, x, h - 0.18, z, tint=(0.95, 0.93, 0.92)), road_m, collide="box")
    ry = h + 0.12
    for (xa, za, xb, zb) in ((x - w / 2, z - d / 2, x + w / 2, z - d / 2), (x - w / 2, z - d / 2, x - w / 2, z + 1.5), (x + w / 2, z - 2.0, x + w / 2, z + d / 2),
                             (x - w / 2, z + d / 2, x - 3.4, z + d / 2), (x + 4.0, z + d / 2, x + w / 2, z + d / 2)):
        put(bm((xa, ry + 0.4, za), (xb, ry + 0.4, zb), 0.3, 0.8, np.array(BONE) * 0.8), plaster, collide="box")
    tent = [panel((x - 4.6, ry + 0.95, z - 3.6), (-0.72, 0.69, 0.0), 2.7, 3.4, up=(0.0, 0.0, 1.0), tint=np.array(OXBLOOD) * 1.3),
            panel((x - 2.7, ry + 0.95, z - 3.6), (0.72, 0.69, 0.0), 2.7, 3.4, up=(0.0, 0.0, 1.0), tint=np.array(MUSTARD) * 1.2)]
    for m_ in tent:
        put(m_, cloth, collide=None)
    put(bm((x - 3.65, ry + 1.9, z - 5.4), (x - 3.65, ry + 1.9, z - 1.8), 0.1, 0.1, SOOT), steel, collide=None)
    fire_drum(x + 4.4, ry, z + 3.6)
    put(bx(2.0, 0.5, 0.9, x + 3.2, ry, z + 0.4, yaw=14.0, tint=TEAL), steel, collide="box")
    put(bx(1.0, 0.9, 1.0, x - 5.3, ry, z + 3.4, yaw=30.0, tint=np.array(RUST) * 1.1), steel, collide="box")
    mast(x - 6.4, ry, z + 5.6, 5.0, rag=HOTPINK, lean=-4.0)
    tag((x + 1.7, ry + 0.02, z + 4.6), (0.0, 1.0, 0.0), 2.0, "crown", up=(0.0, 0.0, 1.0), spin=-18.0)
    TOWN_ROOFS.insert(0, (x, ry, z))
    walkway((x + w / 2 + 0.2, ry, z - 0.3), (1.9, CAUSEWAY_Y, z - 0.3), 2.0, tint=np.array(BONE) * 0.9, mat=timber, rails=False)
    # ---- the hall and its tower
    hx, hz = TOWN_HALL
    put(bx(17.0, 10.5 - TOWN_Y, 12.0, hx, TOWN_Y, hz, tint=np.array([0.80, 0.74, 0.62])), plaster, collide="box")
    rh = colored(mf.roof_hip(17.0, 12.0, 4.0, 0.5), np.array(OXBLOOD) * 1.1).move(hx, 10.5, hz); rh.tags = None
    put(rh, scrap, collide="mesh")
    dark, glow = windows(17.0, 12.0, 10.5, r4, lit=0.08)
    for m_ in dark:
        put(m_.move(hx, 0.0, hz), dark_m, collide=None, shadows=False)
    for m_ in glow:
        put(m_.move(hx, 0.0, hz), amber, collide=None, shadows=False)
    put(bx(5.4, 27.0 - TOWN_Y, 5.4, hx - 5.0, TOWN_Y, hz + 6.5, tint=np.array([0.84, 0.78, 0.66])), plaster, collide="box")
    put(bx(6.4, 0.5, 6.4, hx - 5.0, 27.0, hz + 6.5, tint=np.array(BONE) * 0.8), plaster, collide="box")
    spire = colored(mf.cone(3.6, 7.0, 4), np.array(TEAL) * 1.2).rotate(y=45).move(hx - 5.0, 27.5, hz + 6.5); spire.tags = None
    put(spire, scrap, collide="mesh")
    for a_ in (0.0, 90.0, 180.0, 270.0):                     # belfry openings
        nrm = (math.sin(math.radians(a_)), 0.0, math.cos(math.radians(a_)))
        put(panel((hx - 5.0 + nrm[0] * 2.75, 23.0, hz + 6.5 + nrm[2] * 2.75), nrm, 1.6, 3.2), dark_m, collide=None, shadows=False)
    put(bx(0.5, 0.5, 0.5, hx - 5.0, 34.5, hz + 6.5), pink, collide=None, shadows=False)
    s.light((hx - 5.0, 31.0, hz + 3.0), "#ff2e88", intensity=8.0, range=24.0)
    # ---- water tower
    wx, wz = 34.0, -126.0
    tank = mf.cylinder(4.4, 5.6, 12).move(wx, 16.5, wz)
    put(colored(tank, np.array(OXBLOOD) * 1.1), steel, collide="mesh")
    roof_ = colored(mf.cone(4.9, 2.2, 12), np.array(RUST) * 1.1).move(wx, 22.1, wz); roof_.tags = None
    put(roof_, scrap, collide="mesh")
    legs = []
    for (lx, lz) in ((-3.0, -3.0), (3.0, -3.0), (3.0, 3.0), (-3.0, 3.0)):
        legs.append(bm((wx + lx * 1.5, TOWN_Y, wz + lz * 1.5), (wx + lx, 16.6, wz + lz), 0.4, 0.4, SOOT))
    for (a_, b_) in ((0, 1), (1, 2), (2, 3), (3, 0)):
        c0 = [(-3.0, -3.0), (3.0, -3.0), (3.0, 3.0), (-3.0, 3.0)][a_]; c1 = [(-3.0, -3.0), (3.0, -3.0), (3.0, 3.0), (-3.0, 3.0)][b_]
        legs.append(bm((wx + c0[0] * 1.3, 6.0, wz + c0[1] * 1.3), (wx + c1[0] * 1.1, 12.5, wz + c1[1] * 1.1), 0.18, 0.18, SOOT))
        legs.append(bm((wx + c0[0] * 1.2, 9.5, wz + c0[1] * 1.2), (wx + c1[0] * 1.2, 9.5, wz + c1[1] * 1.2), 0.2, 0.2, SOOT))
    put(mf.concat(legs), steel, collide="box")
    # ---- two stacks: the tall things you whip round on the way down the gorge
    for (cx_, cz_, ch, lit_) in ((-41.0, -148.0, 40.0, True), (41.0, -264.0, 50.0, False)):
        st = mf.cylinder(2.7, ch - TOWN_Y, 10, True, 1.6).move(cx_, TOWN_Y, cz_)
        kb = 0.85 + 0.25 * nz.fbm2(st.P[:, 1] / 9.0, st.P[:, 0] / 3.0, 2, seed=211) - 0.3 * smoothstep(ch - 9.0, ch, st.P[:, 1])
        st.C[:, :3] = (np.array([0.66, 0.36, 0.28])[None] * kb[:, None]).astype(np.float32)
        put(st, plaster, collide="mesh", grimy=False)
        for yb_ in (ch * 0.45, ch * 0.8):
            rr = 2.7 - (2.7 - 1.6) * (yb_ - TOWN_Y) / (ch - TOWN_Y)
            put(colored(mf.pipe(rr + 0.14, rr - 0.05, 0.35, 10).move(cx_, yb_, cz_), SOOT), steel, collide=None)
        if lit_:
            put(mf.cylinder(1.3, 0.3, 10).move(cx_, ch + 0.05, cz_), amber, collide=None, shadows=False)
    # ---- the chapel: a nave with a steep roof and a tower that lost its top
    nx_, nz_ = -31.0, -258.0
    put(bx(10.0, 9.0 - TOWN_Y, 20.0, nx_, TOWN_Y, nz_, tint=np.array(BONE) * 1.02), plaster, collide="box")
    rg = colored(mf.roof_gable(10.0, 20.0, 6.5, 0.5), np.array(SOOT) * 1.7).move(nx_, 9.0, nz_); rg.tags = None
    put(rg, scrap, collide="mesh")
    put(bx(5.6, 21.0 - TOWN_Y, 5.6, nx_, TOWN_Y, nz_ + 12.6, tint=np.array(BONE) * 0.95, roll=2.5), plaster, collide="box")
    for (sx, hh) in ((-2.3, 3.5), (2.3, 1.6)):
        put(bx(1.0, hh, 5.6, nx_ + sx, 20.6, nz_ + 12.6, tint=np.array(BONE) * 0.85), plaster, collide="box")
    for zz in np.arange(nz_ - 7.5, nz_ + 8.0, 5.0):
        for sd in (-1, 1):
            put(panel((nx_ + sd * 5.06, 5.2, zz), (sd, 0.0, 0.0), 1.2, 4.4), amber if (zz < nz_ - 5 and sd > 0) else dark_m, collide=None, shadows=False)
    # ---- street lamps standing in the water: most are dead, a few still burn mint under the surface glare
    for k, zz in enumerate(np.arange(-108.0, -284.0, -22.0)):
        sd = 1 if k % 2 else -1
        x_ = sd * 4.6 + float(gorge_cx(zz))
        put(bm((x_, TOWN_Y, zz), (x_ + sd * 0.3, 6.2, zz), 0.2, 0.2, np.array(SEAGREEN) * 0.8), steel, collide=None)
        put(bm((x_ + sd * 0.3, 6.2, zz), (x_ - sd * 1.4, 6.5, zz), 0.14, 0.14, np.array(SEAGREEN) * 0.8), steel, collide=None)
        if k % 3 == 1:
            put(bx(0.7, 0.2, 0.4, x_ - sd * 1.4, 6.25, zz), mint, collide=None, shadows=False)
            s.light((x_ - sd * 1.4, 5.4, zz), "#7dffd0", intensity=7.0, range=16.0)
    build_causeway(r4)


def build_causeway(rng):
    """Plank roads on piles through the town: the only dry way from the powerhouse to the south plinths."""
    tint = np.array(BONE) * 0.92
    pts = [(0.0, APRON_Y + 0.05, -83.2), (0.0, CAUSEWAY_Y, -97.0), (1.2, CAUSEWAY_Y, -124.0), (-0.9, CAUSEWAY_Y + 0.25, -150.0), (0.5, CAUSEWAY_Y, -176.0),
           (0.0, CAUSEWAY_Y, -190.0), (-0.7, CAUSEWAY_Y - 0.15, -214.0), (0.6, CAUSEWAY_Y, -240.0), (0.0, CAUSEWAY_Y, -268.0)]
    runs = list(zip(pts[:-1], pts[1:]))
    runs += [((-47.0, CAUSEWAY_Y, -190.0), (-1.7, CAUSEWAY_Y, -190.0)), ((1.7, CAUSEWAY_Y, -190.0), (46.0, CAUSEWAY_Y, -190.0)),
             ((-53.0, 1.3, -268.0), (-1.7, CAUSEWAY_Y, -268.0)), ((1.7, CAUSEWAY_Y, -268.0), (53.0, 1.3, -268.0))]
    for k, (a, b) in enumerate(runs):
        walkway(a, b, 3.4, tint=tint * float(rng.uniform(0.85, 1.05)), mat=timber, rails=(k % 3 != 1), post_every=4.2)
        a_ = np.array(a); d_ = np.array(b) - a_; L = float(np.linalg.norm(d_))
        side = unit(np.cross([0.0, 1.0, 0.0], d_ / L))
        for t in np.arange(1.0, L, 7.5):
            q = a_ + d_ * (t / L)
            for sd in (-1, 1):
                p_top = q + side * sd * 1.4 - [0.0, 0.25, 0.0]
                put(bm(p_top, (p_top[0] + side[0] * sd * 0.5, TOWN_Y, p_top[2] + side[2] * sd * 0.5), 0.28, 0.28, np.array(SOOT) * 1.5), timber, collide=None)
    put(bx(6.0, 0.3, 6.0, 0.0, CAUSEWAY_Y - 0.3, -190.0, tint=tint), timber, collide="box")          # the crossing: the town's loot table stands here
    put(bx(5.0, 0.3, 5.0, 0.0, CAUSEWAY_Y - 0.3, -268.0, tint=tint * 0.9), timber, collide="box")
    fire_drum(2.2, CAUSEWAY_Y, -187.6)
    mast(-2.6, CAUSEWAY_Y, -192.6, 6.5, glow=pink, rag=TEAL)
    # boats that stayed
    for (x_, z_, yaw, col) in ((13.0, -150.0, 24.0, TEAL), (-9.5, -229.0, -70.0, OXBLOOD), (27.0, -205.0, 110.0, np.array(BONE) * 0.9)):
        put(hull(5.6, 1.9, 1.0, col).transform(M_place((x_, -0.35, z_), yaw=yaw, roll=6.0)), steel, collide="mesh")


def hull(L, beam_w, depth, tint):
    """An open boat hull, bow toward +z, keel at y = 0."""
    prof = [(-beam_w / 2, depth), (-beam_w / 2 * 0.8, depth * 0.3), (0.0, 0.0), (beam_w / 2 * 0.8, depth * 0.3), (beam_w / 2, depth), (beam_w / 2 - 0.12, depth),
            (0.0, 0.18), (-beam_w / 2 + 0.12, depth)]
    zs = np.linspace(-L / 2, L / 2, 6)
    sc = np.array([0.62, 0.92, 1.0, 0.95, 0.66, 0.08])
    path = np.stack([np.zeros(6), (1 - sc) * depth * 0.55, zs], 1)
    m = mf.sweep(prof, path, True, True, scale=sc, smooth=False)
    m.tags = None
    return colored(m, tint)


# =============================================================================================== the cableway
SKIPS = [(-84.0, 150.0), (27.0, 115.0), (95.0, 75.0)]        # (x, deck height) on the line z = CABLE_Z
CABLE_X, CABLE_TOP, CABLE_LOW = 214.0, 201.0, 182.0
SKIP_W, SKIP_D = 11.0, 7.0


def cable_y(x):
    return CABLE_LOW + (CABLE_TOP - CABLE_LOW) * (float(x) / CABLE_X) ** 2


def build_cableway():
    """An ore cableway from rim to rim. Three skips hang where it stopped, each lower than the last: steps in the
    air between the town and the rims."""
    z0 = CABLE_Z
    col = np.array(SOOT) * 1.5
    for sg in (-1, 1):
        x0 = sg * CABLE_X
        gy = ground_y(x0, z0) - 1.0
        parts = []
        for (lx, lz) in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            parts.append(bm((x0 + lx * 4.2, gy, z0 + lz * 4.2), (x0 + lx * 1.3, CABLE_TOP, z0 + lz * 1.3), 0.5, 0.5, np.array(REDLEAD) * 1.1))
        for lv in range(4):
            ya = gy + (CABLE_TOP - gy) * lv / 4.0; yb = gy + (CABLE_TOP - gy) * (lv + 1) / 4.0
            wa = 4.2 - 2.9 * lv / 4.0; wb = 4.2 - 2.9 * (lv + 1) / 4.0
            for (c0, c1) in (((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1))):
                parts.append(bm((x0 + c0[0] * wa, ya, z0 + c0[1] * wa), (x0 + c1[0] * wb, yb, z0 + c1[1] * wb), 0.2, 0.2, np.array(REDLEAD) * 0.95))
                parts.append(bm((x0 + c0[0] * wb, yb, z0 + c0[1] * wb), (x0 + c1[0] * wb, yb, z0 + c1[1] * wb), 0.22, 0.22, np.array(REDLEAD) * 0.95))
        parts.append(bx(4.6, 1.0, 7.4, x0, CABLE_TOP, z0, tint=np.array(INK) * 2.0))
        # v0.1.0 audit: every leg, strut and the head take their own box collider. A 6 m hull box round the open
        # lattice was an invisible wall between the struts.
        for part in parts:
            put(part, steel, collide="box")
        put(bx(0.6, 0.45, 0.6, x0, CABLE_TOP + 1.0, z0), amber, collide=None, shadows=False)
        for zz in (z0 - 2.4, z0 + 2.4):                                    # back stays to the rim
            put(bm((x0, CABLE_TOP + 0.5, zz), (sg * (CABLE_X + 44.0), ground_y(sg * (CABLE_X + 44.0), zz) - 0.5, zz), 0.14, 0.14, col), dark_m, collide=None, shadows=False)
        claim(x0, z0, 9.0)
    xs = np.linspace(-CABLE_X, CABLE_X, 19)
    for zz in (z0 - 2.4, z0 + 2.4):
        for i in range(len(xs) - 1):
            put(bm((xs[i], cable_y(xs[i]) + 0.5, zz), (xs[i + 1], cable_y(xs[i + 1]) + 0.5, zz), 0.16, 0.16, col), dark_m, collide=None, shadows=False)
    paints = [MUSTARD, TEAL, OXBLOOD]
    for k, (x, y) in enumerate(SKIPS):
        cy = cable_y(x) + 0.5
        pc = np.array(paints[k]) * 1.1
        parts = [bx(SKIP_W, 0.3, SKIP_D, x, y - 0.3, z0, tint=pc * 0.8)]
        for (sx, wall_h) in ((-1, 1.0), (1, 0.45)):
            parts.append(bx(0.2, wall_h, SKIP_D, x + sx * (SKIP_W / 2 - 0.1), y, z0, tint=pc))
        parts.append(bx(SKIP_W, 0.7, 0.2, x, y, z0 - SKIP_D / 2 + 0.1, tint=pc))
        put(mf.concat(parts), steel, collide="box")
        hang = []
        apex = (x, y + 6.5, z0)
        for (sx, sz) in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            hang.append(bm((x + sx * (SKIP_W / 2 - 0.2), y, z0 + sz * (SKIP_D / 2 - 0.2)), apex, 0.16, 0.16, SOOT))
        hang.append(bm(apex, (x, cy - 0.6, z0), 0.12, 0.12, SOOT))
        hang.append(bx(2.6, 0.8, 5.6, x, cy - 0.7, z0, tint=np.array(INK) * 2.2))
        hm = mf.concat(hang); hm.tags = None
        put(hm, steel, collide=None)
        for sz in (-1, 1):
            put(bx(SKIP_W - 0.4, 0.12, 0.12, x, y - 0.34, z0 + sz * (SKIP_D / 2 + 0.02)), pink, collide=None, shadows=False)
        tag((x - SKIP_W / 2 + 0.22, y + 0.5, z0), (1.0, 0.0, 0.0), 0.9, ["bolt", "skull", "teeth"][k])


# =============================================================================================== the reservoir flat
FLAT_PADS = [(-29.8, 268.5), (37.4, 268.5)]                  # (phi, r): pump blocks on the silt, each throws you onto the crest
HULKS = [(-96.0, 112.0, 62.0, 30.0, 0), (128.0, 150.0, -24.0, 24.0, 1), (22.0, 196.0, 100.0, 36.0, 2)]      # (x, z, yaw, length, kind)


def build_flat():
    """What the reservoir left when it turned to tar: three hulks, a jetty that reaches nothing, the roofs of the village
    that was here before the lake, snags, and a line of poles from the Breach to all of it."""
    r6 = np.random.default_rng(606)
    for (x, z, yaw, L, kind) in HULKS:
        col = [np.array(OXBLOOD) * 1.05, np.array(TEAL) * 1.1, np.array(BONE) * 0.8][kind]
        heel = [14.0, -9.0, 5.0][kind]
        Mx = M_place((x, SILT_Y - 1.3, z), yaw=yaw, roll=heel)
        h_ = hull(L, L * 0.26, L * 0.15, col)
        h_.C[:, :3] *= (0.62 + 0.38 * smoothstep(0.5, 2.6, h_.P[:, 1]))[:, None].astype(np.float32)        # tar-black below the old water line
        put(h_.transform(Mx), steel, collide="mesh")
        dk = L * 0.15
        put(bx(L * 0.2, 0.25, L * 0.72, 0.0, dk - 0.3, -L * 0.04, tint=np.array(RUST) * 1.05).transform(Mx), steel, collide="box")
        put(bx(L * 0.15, 3.0, L * 0.16, 0.0, dk - 0.1, -L * 0.24, tint=np.array(BONE) * 0.95).transform(Mx), steel, collide="box")
        put(bx(L * 0.17, 0.2, L * 0.19, 0.0, dk + 2.9, -L * 0.24, tint=col * 0.9).transform(Mx), steel, collide="box")
        put(bm((0.0, dk + 3.0, -L * 0.20), (0.0, dk + 8.5, -L * 0.22), 0.5, 0.5, SOOT).transform(Mx), steel, collide=None)
        put(bm((0.0, dk, L * 0.12), (0.0, dk + 7.0, L * 0.10), 0.22, 0.22, SOOT).transform(Mx), steel, collide=None)
        put(bm((0.0, dk + 6.6, L * 0.10), (0.0, dk + 3.6, L * 0.36), 0.16, 0.16, SOOT).transform(Mx), steel, collide=None)
        if kind == 0:
            q = P(Mx, (0.0, dk + 9.0, -L * 0.22))
            put(bx(0.5, 0.4, 0.5, q[0], q[1], q[2]), pink, collide=None, shadows=False)
            s.light(q, "#ff2e88", intensity=8.0, range=22.0)
        claim(x, z, L * 0.55)
    # the jetty from the west shore: timber on piles, the outer end fallen in
    ja = np.array([-236.0, SILT_Y + 3.6, 168.0]); jb = np.array([-146.0, SILT_Y + 3.6, 158.0])
    cuts = [(0.0, 0.34), (0.40, 0.72), (0.79, 0.9)]
    for (t0, t1) in cuts:
        a = ja + (jb - ja) * t0; b = ja + (jb - ja) * t1
        walkway(a, b, 4.2, tint=np.array(BONE) * 0.9, mat=timber, rails=(t0 < 0.3), post_every=5.0)
        for t in np.arange(t0 + 0.02, t1, 0.065):
            q = ja + (jb - ja) * t
            for sd in (-1.8, 1.8):
                put(bm((q[0], q[1] - 0.2, q[2] + sd), (q[0] + 0.3, SILT_Y - 1.0, q[2] + sd * 1.15), 0.32, 0.32, np.array(SOOT) * 1.4), timber, collide=None)
    put(bm(ja + (jb - ja) * 0.9, ja + (jb - ja) * 0.99 - [0.0, 3.3, 0.0], 4.2, 0.3, np.array(BONE) * 0.8), timber, collide="box")
    fire_drum(float(ja[0] + 30.0), SILT_Y + 3.6, float(ja[2] - 3.0), light=False)
    # the old village: ridges and a steeple standing out of the tar
    for (x, z, w, d, out, yaw, lean) in ((70.0, 232.0, 9.0, 13.0, 2.6, 20.0, 5.0), (88.0, 246.0, 8.0, 11.0, 1.6, -12.0, -7.0), (58.0, 256.0, 10.0, 12.0, 3.2, 64.0, 3.0),
                                         (104.0, 226.0, 8.0, 10.0, 1.2, 40.0, 9.0), (80.0, 268.0, 9.0, 14.0, 2.2, -30.0, -4.0), (-150.0, 232.0, 9.0, 12.0, 2.4, 15.0, 6.0),
                                         (-166.0, 250.0, 8.0, 12.0, 1.5, -48.0, -8.0)):
        Mx = M_place((x, SILT_Y - 3.6 + out, z), yaw=yaw, roll=lean)
        rg = mf.roof_gable(w, d, 3.4, 0.4); rg.tags = None
        rc = [np.array(SOOT) * 1.5, np.array(RUST) * 1.0, np.array(OXBLOOD) * 0.9][int(r6.integers(3))]
        put(colored(rg, rc).transform(Mx), scrap, collide="mesh")
        put(bx(w, 4.0, d, 0.0, -4.0, 0.0, tint=np.array(BONE) * 0.7).transform(Mx), plaster, collide="box")
        claim(x, z, 8.0)
    Mx = M_place((84.0, SILT_Y - 2.0, 252.0), yaw=8.0, roll=7.0)
    put(bx(4.6, 15.0, 4.6, 0.0, 0.0, 0.0, tint=np.array(BONE) * 0.85).transform(Mx), plaster, collide="box")
    sp = colored(mf.cone(3.2, 9.0, 4), np.array(SOOT) * 1.6).rotate(y=45).move(0.0, 15.0, 0.0); sp.tags = None
    put(sp.transform(Mx), scrap, collide="mesh")
    for a_ in (0.0, 90.0, 180.0, 270.0):
        nrm = (math.sin(math.radians(a_)), 0.0, math.cos(math.radians(a_)))
        put(panel((nrm[0] * 2.35, 11.0, nrm[2] * 2.35), nrm, 1.3, 2.6).transform(Mx), dark_m, collide=None, shadows=False)
    q = P(Mx, (0.0, 24.6, 0.0))
    put(bx(0.5, 0.5, 0.5, q[0], q[1], q[2]), mint, collide=None, shadows=False)
    # snags: dead trees the tar kept
    for _ in range(26):
        x = float(r6.uniform(-200.0, 200.0)); z = float(r6.uniform(70.0, 372.0))
        if not clear_of(x, z, 5.0) or ground_y(x, z) > SILT_Y - 0.5 or abs(x) < 16.0:
            continue
        h = float(r6.uniform(4.0, 10.0)); ln = float(r6.normal(0, 9.0))
        top = (x + h * math.sin(math.radians(ln)), SILT_Y + h, z + float(r6.normal(0, 0.7)))
        parts = [bm((x, SILT_Y - 0.5, z), top, 0.34, 0.34)]
        for j in range(int(r6.integers(1, 4))):
            t = float(r6.uniform(0.45, 0.9)); a_ = float(r6.uniform(0, 2 * math.pi)); bl = float(r6.uniform(1.4, 3.6))
            p0 = (x + (top[0] - x) * t, SILT_Y + h * t, z + (top[2] - z) * t)
            parts.append(bm(p0, (p0[0] + bl * math.cos(a_), p0[1] + bl * 0.7, p0[2] + bl * math.sin(a_)), 0.16, 0.16))
        sm = colored(mf.concat(parts), np.array(INK) * 1.7); sm.tags = None
        put(sm, timber, collide=None, grimy=False)
    # the pole line across the silt: from the Breach, past the hulks, to the village
    line = [(0.0, 62.0), (-6.0, 86.0), (4.0, 112.0), (14.0, 140.0), (26.0, 168.0), (44.0, 196.0), (60.0, 222.0)]
    for k, (x, z) in enumerate(line):
        mast(x, SILT_Y, z, float(r6.uniform(4.2, 6.2)), glow=(pink if k % 2 == 0 else None), rag=[HOTPINK, BONE, TEAL][k % 3], lean=float(r6.normal(0, 5.0)))
    # pump blocks for the two pads back to the crest
    for (phi, r) in FLAT_PADS:
        q = arc_pt(phi, r, SILT_Y)
        put(bx(7.0, 1.4, 7.0, 0.0, -0.8, 0.0, tint=(0.8, 0.78, 0.74)).transform(crest_frame(phi, r, SILT_Y)), conc, collide="box")
        put(colored(mf.cylinder(0.7, 6.5, 8).rotate(z=90).move(3.2, 0.9, 2.6), np.array(SEAGREEN) * 1.1).transform(crest_frame(phi, r, SILT_Y)), steel, collide=None)
        claim(float(q[0]), float(q[2]), 6.0)
    # the Breach floor: rubble from the walls, bars, a rag mast at each lip
    for sd in (-1, 1):
        q = arc_pt(BREACH_PHI + sd * 5.2 * DEG_M, 250.0, BREACH_FLOOR)
        rubble(float(q[0]), BREACH_FLOOR + 0.2, float(q[2]) + 3.0 * sd, 2.2, 7, r6)
    for (dphi, r, lean) in ((-4.6, 239.6, -8.0), (4.8, 239.8, 10.0), (-4.9, 257.0, 6.0), (5.0, 257.2, -5.0)):
        q = arc_pt(BREACH_PHI + dphi * DEG_M, r, BREACH_FLOOR)
        mast(float(q[0]), BREACH_FLOOR, float(q[2]), 4.6, glow=pink if r < 245 else None, rag=HOTPINK if dphi < 0 else BONE, lean=lean)


# =============================================================================================== the rims
YARD = (214.0, 262.0, -66.0, -18.0)               # |x| range and z range of each team's gate yard
YARD_Y = CREST + 0.9


def build_rims():
    """Each team wakes in the gate yard above its chute: a slab on the rim, screens toward the gorge, dead plant."""
    r2 = np.random.default_rng(202)
    for sg in (-1, 1):
        xa, xb = sorted((sg * (YARD[0] + 1.0), sg * (YARD[1] - 2.0)))
        put(bx(xb - xa, 0.5, 40.0, (xa + xb) / 2, YARD_Y - 0.5, -41.0, tint=(0.80, 0.78, 0.75)), conc, collide="box")
        # the shed at the back: three walls and a roof with sheets missing
        bxk = sg * (YARD[1] - 6.5)
        col = np.array(TEAL if sg < 0 else OXBLOOD) * 1.1
        put(bx(0.25, 4.6, 26.0, bxk + sg * 4.0, YARD_Y, -42.0, tint=col), scrap, collide="box")
        for zz in (-55.0, -29.0):
            put(bx(8.0, 4.6, 0.25, bxk, YARD_Y, zz, tint=col * 0.92), scrap, collide="box")
        for (za, zb, c_) in ((-54.9, -44.4, np.array(BONE) * 0.9), (-37.6, -29.1, col * 0.85)):
            put(bx(0.22, 4.6, zb - za, bxk - sg * 4.0, YARD_Y, (za + zb) / 2, tint=c_), scrap, collide="box")
        for zz in np.arange(-53.0, -30.0, 4.4):
            if r2.random() < 0.72:
                put(bx(8.8, 0.16, 4.2, bxk, YARD_Y + 4.7, zz, tint=np.array(RUST) * float(r2.uniform(0.9, 1.3)), roll=float(r2.normal(0, 3.0))), scrap, collide="box")
            put(bm((bxk - sg * 4.0, YARD_Y + 4.5, zz - 2.2), (bxk + sg * 4.0, YARD_Y + 4.5, zz - 2.2), 0.2, 0.3, SOOT), steel, collide=None)
        for zz in (-55.0, -46.0, -38.0, -29.0):
            put(bx(0.3, 4.6, 0.3, bxk - sg * 4.0, YARD_Y, zz, tint=SOOT), steel, collide=None)
        # screens on the gorge side: cover for the first seconds, with gaps to run through
        xe = sg * (YARD[0] + 2.2)
        for (z0, z1, hh, c_) in ((-60.5, -53.5, 3.4, RUST), (-52.0, -47.0, 2.6, BONE), (-34.5, -30.0, 2.4, MUSTARD), (-26.5, -21.0, 3.2, SEAGREEN)):
            put(bx(0.2, hh, z1 - z0, xe, YARD_Y, (z0 + z1) / 2, yaw=float(r2.normal(0, 3.0)), tint=np.array(c_) * 1.05), scrap, collide="box")
            for zz in (z0 + 0.3, z1 - 0.3):
                put(bx(0.24, hh + 0.5, 0.24, xe + sg * 0.25, YARD_Y, zz, tint=SOOT), steel, collide=None)
        truck(M_place((sg * 236.0, YARD_Y, -24.5), yaw=sg * 80.0), np.array(MUSTARD) * 0.95, burnt=(sg > 0))
        drums(sg * 247.0, YARD_Y, -22.0, 4, r2)
        put(bx(2.4, 1.2, 1.6, sg * 243.0, YARD_Y, -60.0, yaw=12.0, tint=col * 0.8), steel, collide="box")
        put(bx(1.6, 0.9, 1.2, sg * 243.4, YARD_Y + 1.2, -60.2, yaw=-9.0, tint=np.array(BONE) * 0.9), steel, collide="box")
        mast(sg * 216.2, YARD_Y, -33.5, 7.5, glow=amber, rag=HOTPINK, lean=3.0 * sg)
        s.light((sg * 217.0, YARD_Y + 6.5, -33.5), "#ffb03a", intensity=8.0, range=22.0)
        tag((sg * 232.0, YARD_Y + 0.02, -40.0), (0.0, 1.0, 0.0), 5.0, "arrow", up=(-sg, 0.0, 0.0))
        tag((bxk + sg * 3.85, YARD_Y + 2.6, -42.0), (-sg, 0.0, 0.0), 3.0, "skull" if sg < 0 else "crown")
        claim(sg * 238.0, -42.0, 26.0)
        # rim road: marker posts, two wrecks, a hut at the Arch end
        road = np.array(RIM_ROADS[sg])
        pts = resample(road, 30.0)
        for k, q in enumerate(pts[1:-1]):
            off = 7.6 if k % 2 else -7.6
            x_, z_ = float(q[0]) + off, float(q[2])
            if clear_of(x_, z_, 3.0):
                mast(x_, ground_y(x_, z_), z_, 3.4, glow=amber if k % 3 == 0 else None, tint=np.array(BONE) * 0.9, lean=float(r2.normal(0, 4.0)))
        truck(M_place((sg * 252.0, ground_y(sg * 252.0, -150.0) + 0.05, -150.0), yaw=8.0 * sg), np.array(SEAGREEN) * 1.1, burnt=(sg < 0))
        hx_, hz_ = sg * 246.0, -246.0
        hy = ground_y(hx_, hz_) - 0.4
        put(bx(6.0, 3.4, 5.0, hx_, hy, hz_, yaw=20.0 * sg, tint=np.array(BONE) * 0.92), plaster, collide="box")
        put(bx(6.8, 0.22, 5.8, hx_, hy + 3.4, hz_, yaw=20.0 * sg, tint=RUST, roll=4.0), scrap, collide="box")
        claim(hx_, hz_, 6.0)
    # scrub: dead bushes and boulders on the plateau, so the rims are not bare
    r3 = np.random.default_rng(313)
    n_ = 0
    while n_ < 70:
        x = float(r3.uniform(-340.0, 340.0)); z = float(r3.uniform(-370.0, 60.0))
        gy = ground_y(x, z)
        if gy < 169.5 or not clear_of(x, z, 3.0) or abs(ground_y(x + 3.0, z) - gy) > 1.2:
            continue
        n_ += 1
        if r3.random() < 0.45:
            w_ = float(r3.uniform(1.2, 3.6))
            put(bx(w_, w_ * 0.6, w_ * float(r3.uniform(0.7, 1.4)), x, gy - 0.3 * w_, z, yaw=float(r3.uniform(0, 180)), tint=np.array([0.62, 0.56, 0.58]) * float(r3.uniform(0.8, 1.1)),
                   pitch=float(r3.normal(0, 12)), roll=float(r3.normal(0, 12))), rock_m, collide="box" if w_ > 2.0 else None, shadows=False, grimy=False)
        else:
            parts = []
            for j in range(4):
                a_ = float(r3.uniform(0, 2 * math.pi)); bl = float(r3.uniform(0.9, 2.2))
                parts.append(bm((x, gy - 0.2, z), (x + bl * math.cos(a_) * 0.6, gy + bl, z + bl * math.sin(a_) * 0.6), 0.09, 0.09))
            sm = colored(mf.concat(parts), np.array(INK) * 1.6); sm.tags = None
            put(sm, timber, collide=None, shadows=False, grimy=False)


# =============================================================================================== loot tables
RACK_H = 0.62
RACKS = {
    "court": [(-2.7, APRON_Y, -42.4), (2.7, APRON_Y, -42.6), (-2.3, APRON_Y, -46.6), (2.5, APRON_Y, -46.2)],
    "town": [(-1.6, CAUSEWAY_Y, -188.6), (1.5, CAUSEWAY_Y, -191.4), (-9.0, CAUSEWAY_Y, -190.0), (9.5, CAUSEWAY_Y, -190.0), (-18.0, CAUSEWAY_Y, -190.0), (19.0, CAUSEWAY_Y, -190.0)],
}


def crest_racks():
    out = []
    for (phi, r) in ((-16.6, 247.0), (-15.4, 253.0), (-14.2, 247.5), (-13.0, 252.6), (-11.9, 248.0)):
        q = arc_pt(phi, r, CREST)
        out.append((float(q[0]), CREST, float(q[2])))
    return out


def build_racks():
    """Weapon tables under the three big loot clusters: dark boxes with a pale top and a volt edge."""
    RACKS["crest"] = crest_racks()
    r6 = np.random.default_rng(616)
    tops, bodies, slabs = [], [], []
    for name, sites in RACKS.items():
        for (x, base, z) in sites:
            yaw = float(r6.choice([0.0, 90.0]) + r6.normal(0, 8.0))
            if name == "crest":
                yaw += math.degrees(math.atan2(x - ARC_C[0], z - ARC_C[1]))
            bodies.append(mf.box(2.3, RACK_H - 0.12, 1.3).rotate(y=yaw).move(x, base - 0.03, z))
            slabs.append(mf.box(2.36, 0.07, 1.36).rotate(y=yaw).move(x, base + RACK_H - 0.07, z))
            tops.append(mf.box(2.44, 0.05, 1.44).rotate(y=yaw).move(x, base + RACK_H - 0.13, z))
            claim(x, z, 2.2)
    put(colored(mf.concat(bodies), np.array(INK) * 1.5), steel, collide="box")
    put(colored(mf.concat(slabs), np.array(BONE) * 1.12), steel, collide="box", grimy=False)
    tm = mf.concat(tops); tm.tags = None
    put(tm, volt, collide=None, shadows=False)


# =============================================================================================== grit
def build_grit():
    """Everything that says nobody has swept here for thirty years."""
    r7 = np.random.default_rng(717)
    # the court: a truck that never left, cable drums, rubble where the roof sheets came down, a lamp mast, floor marks
    truck(M_place((-7.5, APRON_Y, -63.0), yaw=-38.0), np.array(SEAGREEN) * 1.05)
    for (x, z, r_, yaw) in ((7.0, -58.0, 1.5, 20.0), (9.6, -60.4, 1.1, 75.0)):
        put(colored(mf.cylinder(r_, 1.3, 10).rotate(z=90).rotate(y=yaw).move(x, APRON_Y + r_, z), np.array(RUST) * 1.1), steel, collide="mesh")
    rubble(12.5, APRON_Y, -70.0, 4.0, 9, r7)
    rubble(-13.0, APRON_Y, -34.0, 3.0, 7, r7)
    rubble(4.0, APRON_Y, -18.0, 3.4, 7, r7, tint=(0.36, 0.34, 0.36))
    for sg in (-1, 1):
        rubble(sg * 54.0, APRON_Y, -73.0, 5.0, 9, r7)
        rubble(sg * 77.0, APRON_Y, -38.0, 4.0, 7, r7)
        drums(sg * 22.0, APRON_Y, -76.0, 4, r7)
    mast(13.6, APRON_Y, -76.0, 9.0, glow=amber, rag=BONE, lean=-3.0)
    s.light((13.6, APRON_Y + 8.0, -76.0), "#ffb03a", intensity=10.0, range=24.0)
    mast(-14.5, APRON_Y, -80.0, 7.0, glow=None, rag=HOTPINK, lean=5.0)
    for (x, z, g_, sz, spin) in ((0.0, -52.0, "arrow", 4.4, 180.0), (-6.0, -39.0, "skull", 3.0, 20.0), (6.5, -35.5, "spiral", 2.6, -30.0), (-3.5, -57.0, "drop", 2.2, 8.0),
                                 (5.0, -64.0, "teeth", 3.4, 12.0), (0.5, -24.0, "chevrons", 3.2, 0.0), (-9.0, -72.0, "hand", 2.4, -25.0), (9.0, -78.0, "bolt", 2.6, 15.0)):
        tag((x, APRON_Y + 0.03, z), (0.0, 1.0, 0.0), sz, g_, up=(0.0, 0.0, 1.0), spin=spin)
    # marks on the halls' south fronts and court walls
    names = ["skull", "cross", "crown", "bolt", "drop", "arrow", "spiral", "teeth", "hand", "chevrons"]
    for sg in (-1, 1):
        x0, x1 = sorted((sg * HALLS[1][0], sg * HALLS[1][1]))
        for k in range(5):
            x = float(r7.uniform(x0 + 2.0, x1 - 2.0))
            if abs(x - sg * WELLS[1][0]) < 14.0:
                continue
            sz = float(r7.uniform(2.2, 4.6))
            tag((x, APRON_Y + 1.2 + sz / 2 + float(r7.uniform(0, 2.5)), HALL_Z[0] - 0.02), (0.0, 0.0, -1.0), sz, names[int(r7.integers(len(names)))])
        xi = sg * HALLS[1][0]
        for zz in (-48.5, -37.5, -26.5, -15.5):
            if r7.random() < 0.75:
                sz = float(r7.uniform(1.8, 3.2))
                tag((xi - sg * 0.5, APRON_Y + 1.0 + sz / 2, zz + 0.8), (-sg, 0.0, 0.0), sz, names[int(r7.integers(len(names)))])
    # crest: rags on the cranes, marks on the road, bars and rubble at the Breach lips
    for (phi, g_, sz) in ((-46.0, "arrow", 4.0), (-29.0, "skull", 3.6), (-20.0, "chevrons", 4.2), (-9.0, "teeth", 3.6), (8.0, "spiral", 3.4), (16.0, "crown", 3.2),
                          (24.0, "bolt", 3.4), (37.0, "hand", 3.0), (44.0, "arrow", 4.0)):
        q = arc_pt(phi, ARC_R + float(r7.uniform(-3.0, 3.0)), CREST + 0.02)
        tag(tuple(q), (0.0, 1.0, 0.0), sz, g_, up=tuple(arc_dir(phi)[1] * (1 if phi < 0 else -1)), spin=float(r7.normal(0, 14)))
    for sd in (-1, 1):
        for step_d, yy in ((7.4, 155.0), (9.6, 160.0), (11.9, 165.0), (15.5, CREST)):
            d_ = step_d / (0.84 if sd < 0 else 1.0)
            q = arc_pt(BREACH_PHI + sd * d_ * DEG_M, 250.0 + float(r7.uniform(-4.0, 4.0)), yy)
            rubble(float(q[0]), yy + 0.15, float(q[2]), 1.4, 4, r7)
            for j in range(3):
                p0 = arc_pt(BREACH_PHI + sd * (d_ - 0.9) * DEG_M, 246.0 + 4.0 * j, yy - 0.4)
                p1 = p0 + np.array([-sd * float(r7.uniform(0.8, 2.2)), float(r7.uniform(-1.2, 0.4)), float(r7.uniform(-0.5, 0.5))])
                put(bm(p0, p1, 0.08, 0.08, RUST), dark_m, collide=None, shadows=False)
    # the crest road: tar that crept over the upstream rail, marks on the inside of both rails
    pud = []
    for _ in range(16):
        ph = float(r7.uniform(-46.0, 46.0))
        if abs(ph) < 5.0:
            continue
        d_ = mf.disc(1.0, 9); d_.P[:, 0] *= float(r7.uniform(1.2, 3.4)); d_.P[:, 2] *= float(r7.uniform(1.0, 2.6))
        d_.P[:, 0] += 0.4 * np.sin(d_.P[:, 2] * 2.3)
        d_.rotate(y=float(r7.uniform(0, 180))).move(*arc_pt(ph, float(r7.uniform(246.0, 255.5)), CREST + 0.025))
        d_.UV = d_.P[:, [0, 2]].astype(np.float32).copy()
        pud.append(d_)
    pm = mf.concat(pud); pm.tags = None
    add(pm, tar_m, collide=None, shadows=False, grimy=False)
    for _ in range(26):
        ph = float(r7.uniform(-47.0, 47.0))
        if abs(ph) < 5.0:
            continue
        up_side = r7.random() < 0.5
        r_ = 256.42 if up_side else 243.58
        rad = arc_dir(ph)[0]
        tag(tuple(arc_pt(ph, r_, CREST + 0.56)), tuple(-rad if up_side else rad), 0.95, names[int(r7.integers(len(names)))])
    # the ends of the crest, where each team wakes: the rail is gone, its stubs and bars are not
    for sg in (-1, 1):
        for (ph, hh, lean) in ((48.9, 0.9, 14.0), (49.6, 0.5, -20.0), (54.4, 0.7, 9.0)):
            Mx = crest_frame(sg * ph, 243.3, CREST)
            put(bx(1.6, hh, 0.55, 0.0, -0.1, 0.0, tint=(0.82, 0.80, 0.76), roll=lean * 0.5, pitch=lean).transform(Mx), conc, collide="box")
        for j in range(6):
            ph = sg * (50.0 + 0.75 * j)
            p0 = arc_pt(ph, 243.2, CREST - 0.1)
            p1 = p0 + np.array([float(r7.uniform(-0.5, 0.5)), float(r7.uniform(0.3, 1.5)), float(r7.uniform(-0.9, 0.2))])
            put(bm(p0, p1, 0.07, 0.07, RUST), dark_m, collide=None, shadows=False)
        q = arc_pt(sg * 52.0, 246.6, CREST)
        rubble(float(q[0]), CREST + 0.1, float(q[2]), 1.3, 5, r7)
        q = arc_pt(sg * 55.2, 247.0, CREST)
        drums(float(q[0]), CREST, float(q[2]), 3, r7, spread=0.8)
        q = arc_pt(sg * 48.2, 244.4, CREST)
        mast(float(q[0]), CREST, float(q[2]), 6.0, glow=amber, rag=HOTPINK if sg < 0 else TEAL, lean=-4.0 * sg)
        s.light((float(q[0]), CREST + 5.0, float(q[2])), "#ffb03a", intensity=7.0, range=18.0)
        for (ph, r_, g_, sz, spin) in ((50.0, 247.2, "chevrons", 1.9, 90.0), (51.0, 250.6, "skull", 2.4, 30.0), (54.0, 250.0, "hand", 2.2, -20.0), (49.6, 251.5, "bolt", 2.4, 10.0)):
            q = arc_pt(sg * ph, r_, CREST + 0.02)
            tag(tuple(q), (0.0, 1.0, 0.0), sz, g_, up=(sg * 1.0, 0.0, -0.4), spin=spin)
    # the old road across the silt: a pale bar of dried mud from the jetty to the village, broken where the tar took it
    road = resample(np.array([(-140.0, 0.0, 160.0), (-92.0, 0.0, 150.0), (-40.0, 0.0, 166.0), (10.0, 0.0, 190.0), (56.0, 0.0, 224.0), (96.0, 0.0, 250.0),
                              (150.0, 0.0, 262.0), (236.0, 0.0, 272.0)]), 9.0)
    road[:, 1] = SILT_Y + 0.07
    rb, rn = path_frames(road)
    i = 0
    while i < len(road) - 3:
        ln = int(r7.integers(3, 9)); j = min(i + ln, len(road) - 1)
        seg = road[i:j + 1]
        hw_ = 3.6 * (0.6 + 0.4 * np.sin(np.linspace(0.3, 2.8, len(seg)))) * float(r7.uniform(0.7, 1.1))
        Pg = np.stack([seg - rb[i:j + 1] * hw_[:, None], seg + rb[i:j + 1] * hw_[:, None]], 1)
        m_ = sheet(Pg, np.stack([Pg[..., 0], Pg[..., 2]], -1), lambda c_: np.tile([0.0, 1.0, 0.0], (len(c_), 1)))
        m_.C[:, :3] = (np.array([0.66, 0.62, 0.57]) * float(r7.uniform(0.8, 1.05))).astype(np.float32)
        put(m_, mud_m, collide=None, shadows=False, grimy=False)
        i = j + int(r7.integers(1, 3))
    # the toe of the dam outside the halls: talus where the face has shed
    for (x, z) in ((-79.0, -18.0), (80.0, -15.0), (-80.0, -62.0), (81.0, -58.0)):
        rubble(x, APRON_Y, z, 4.0, 8, r7, mat=rock_m, tint=(0.60, 0.54, 0.58))


# =============================================================================================== pads
PADS = []
K_DRAG = G / 95.0 ** 2                              # FlightMachine: quadratic drag on the way down, 95 m/s terminal
COAST_KNEE, COAST_DECAY = 38.0, 0.45                # FlightMachine.CoastDrag (unpowered)
CHAIN_PHI = {-1: -20.4, 1: 20.0}                    # where the gallery pads put you on the crest (parapet gaps there)
STAGE_PHI = {-1: -16.0, 1: 16.0}                    # gallery 60 -> gallery 115
ROOF_PHI = 12.2                                     # hall roof -> gallery 60 lands here (+/-)


def fly(p0, v, t_max=40.0, dt=1.0 / 240.0, stop_y=None):
    """Feet path of a launched body exactly as FlightMachine flies it with no input: LAUNCH_FREE seconds at the launch
    velocity (the pad's clearance), then R26Freefall.Fall on the vertical speed alone (gravity 9.8 going up,
    dv/dt = -g + (g / 95^2) v^2 coming down) while the horizontal speed stays what it was, except that CoastDrag bleeds
    whatever is above 38 m/s at 0.45 of the excess per second. Returns the list of (t, position, velocity) samples."""
    p = np.asarray(p0, float).copy(); v = np.asarray(v, float).copy()
    out = [(0.0, p.copy(), v.copy())]
    t = 0.0
    while t < t_max:
        if t >= LAUNCH_FREE:
            vy = float(v[1])
            nvy = vy + (-G + (K_DRAG * vy * vy if vy < 0 else 0.0)) * dt
            flat = math.hypot(float(v[0]), float(v[2]))
            k = max(COAST_KNEE, flat - COAST_DECAY * (flat - COAST_KNEE) * dt) / flat if flat > COAST_KNEE else 1.0
            nv = np.array([v[0] * k, nvy, v[2] * k])
            p = p + (v + nv) / 2 * dt
            v = nv
        else:
            p = p + v * dt
        t += dt
        out.append((t, p.copy(), v.copy()))
        if stop_y is not None and v[1] < 0 and p[1] <= stop_y:
            break
    return out


def solve_pad(p0, p1, apex):
    """Launch velocity that takes the feet from p0 over a top at height `apex` down to p1."""
    p0 = np.asarray(p0, float); p1 = np.asarray(p1, float)
    h = max(0.5, apex - p0[1])
    vy = G * (-LAUNCH_FREE + math.sqrt(LAUNCH_FREE ** 2 + 2 * h / G))
    hd = p1[[0, 2]] - p0[[0, 2]]
    T = LAUNCH_FREE + vy / G + math.sqrt(2 * max(0.1, apex - p1[1]) / G)
    v = np.array([hd[0] / T, vy, hd[1] / T])
    for _ in range(3):                                 # the drag on the way down stretches the fall a little
        tr = fly(p0, v, stop_y=p1[1])
        T = tr[-1][0]
        v = np.array([hd[0] / T, vy, hd[1] / T])
    return v


def pad(pos, target, apex, kind, radius=1.6, vel=None):
    """A launcher whose plate is square to its throw. Tilted plates sit on a slanted plinth so the whole disc is
    above the floor. Without `vel` the throw is solved for `target` (feet) over `apex`."""
    pos = np.asarray(pos, float)
    c = pos.copy()
    v = np.asarray(vel, float) if vel is not None else solve_pad(pos + [0.0, 0.1, 0.0], target, apex)
    for _ in range(2):
        n = v / float(np.linalg.norm(v))
        lift = (radius + 0.45) * math.sqrt(max(0.0, 1 - n[1] ** 2)) / n[1] + 0.08 if n[1] < 0.9995 else 0.0
        c = pos + [0.0, lift, 0.0]
        if vel is None:
            v = solve_pad(c + [0.0, 0.1, 0.0], target, apex)
    sp = float(np.linalg.norm(v)); n = v / sp
    if n[1] < 0.9995:
        pl = mf.cylinder(radius + 0.45, 1.0, 24)
        top = pl.P[:, 1] > 0.5
        pl.P[top, 1] = lift - 0.13 - (n[0] * pl.P[top, 0] + n[2] * pl.P[top, 2]) / n[1]
        pl.P[~top, 1] = -0.3
        pl.recompute_normals(False)
        add(pl.move(*pos), s._pad_metal(), collide="mesh", shadows=False)
    s.jump_pad(tuple(c), normal=tuple(n), speed=sp, radius=radius)
    PADS.append(dict(kind=kind, pos=c, vel=v, target=None if target is None else np.asarray(target, float)))


def build_pads():
    # ---- the Cannon: court to the Breach floor, 148 m up, between the galleries and in front of the Eye
    put(bx(7.6, 0.36, 7.6, 0.0, APRON_Y - 0.1, -30.0, yaw=45.0, tint=(0.66, 0.64, 0.62)), conc, collide="box")      # low: the bots' route cell over it must stay free
    put(bx(9.4, 0.3, 9.4, 0.0, APRON_Y - 0.1, -30.0, tint=(0.56, 0.55, 0.54)), conc, collide="box")
    for a_ in (45.0, 135.0, 225.0, 315.0):
        x_, z_ = 4.9 * math.sin(math.radians(a_)), -30.0 + 4.9 * math.cos(math.radians(a_))
        put(bx(0.5, 2.6, 0.5, x_, APRON_Y, z_, tint=SOOT), steel, collide=None)
        put(bx(0.34, 0.5, 0.34, x_, APRON_Y + 2.6, z_), volt, collide=None, shadows=False)
    s.light((0.0, APRON_Y + 3.4, -30.0), "#c8ff2e", intensity=8.0, range=18.0)
    pad((0.0, APRON_Y + 0.26, -30.0), (0.0, BREACH_FLOOR + 0.1, 38.0), BREACH_FLOOR + 6.5, "cannon court->breach", 2.0)
    claim(0.0, -30.0, 7.0)
    # ---- out of the Breach onto the crest, either side (upstream of the fallen boom)
    for sd, d_land in ((-1, -21.5), (1, 17.5)):
        p0 = arc_pt(BREACH_PHI + sd * 3.4 * DEG_M, 253.2, BREACH_FLOOR + 0.02)
        p1 = arc_pt(BREACH_PHI + d_land * DEG_M, 252.4, CREST + 0.1)
        pad(p0, p1, CREST + 6.5, "breach->crest %s" % ("west" if sd < 0 else "east"), 1.4)
    # ---- the face chains: apron -> hall roof -> gallery 60 -> gallery 115 -> crest, on both sides
    for sg in (-1, 1):
        side = "west" if sg < 0 else "east"
        pad((sg * 43.0, APRON_Y + 0.02, -64.0), (sg * 43.0, HALL_TOP + 0.1, -51.6), HALL_TOP + 6.0, "apron->hall roof " + side)
        claim(sg * 43.0, -64.0, 4.0)
        pad((sg * 30.0, HALL_TOP + 0.02, -51.6), gallery_pt(GALLERY[0], sg * ROOF_PHI, 2.8, 0.1), GALLERY[0] + 7.0, "hall roof->gallery 60 " + side)
        pad(gallery_pt(GALLERY[0], STAGE_PHI[sg], 2.9, 0.02), gallery_pt(GALLERY[1], STAGE_PHI[sg], 2.6, 0.1), GALLERY[1] + 6.5, "gallery 60->115 " + side)
        pad(gallery_pt(GALLERY[1], CHAIN_PHI[sg], 3.4, 0.02), arc_pt(CHAIN_PHI[sg], 248.6, CREST + 0.1), CREST + 8.0, "gallery 115->crest " + side)
        # ---- the south chains by the Arch: plinth in the flood -> bench 58 -> bench 115 -> rim road
        put(bx(7.0, 3.2, 7.0, sg * 56.0, TOWN_Y, -268.0, tint=(0.70, 0.68, 0.66)), conc, collide="box")
        b58 = BENCHES[(0 if sg < 0 else 2)]; b115 = BENCHES[(1 if sg < 0 else 3)]
        pad((sg * 56.0, TOWN_Y + 3.22, -268.0), (b58[0] - sg * 3.0, b58[1] + 0.1, b58[2]), b58[1] + 7.5, "flood->bench 58 " + side)
        pad((b58[0] + sg * 3.0, b58[1] + 0.02, b58[2] + 2.0), (b115[0] - sg * 2.0, b115[1] + 0.1, b115[2]), b115[1] + 8.0, "bench 58->115 " + side)
        tx, tz = sg * 238.0, -286.0
        pad((b115[0] + sg * 3.5, b115[1] + 0.02, b115[2] + 2.0), (tx, ground_y(tx, tz) + 0.1, tz), ground_y(tx, tz) + 14.0, "bench 115->rim " + side)
        for b_ in (b58, b115):
            mast(b_[0] - sg * 6.5, b_[1], b_[2] - 5.0, 5.0, glow=pink, rag=HOTPINK, lean=4.0 * sg)
            claim(b_[0], b_[2], 9.0)
        # ---- team launchers at the ends of the crest: out over the gorge, a head start for the first glide
        ph = sg * 50.4
        q = arc_pt(ph, 245.3, CREST + 0.02)
        aim = unit(np.array([-q[0] * 0.9, 0.0, -150.0 - q[2]]))
        pad(q, None, None, "team launcher " + side, 1.6, vel=(aim * math.cos(math.radians(50.0)) + np.array([0.0, math.sin(math.radians(50.0)), 0.0])) * 31.0)
    # ---- silt flat -> crest
    for (phi, r) in FLAT_PADS:
        pad(arc_pt(phi, r, SILT_Y + 0.62), arc_pt(phi, 251.0, CREST + 0.1), CREST + 6.5, "silt->crest %s" % ("west" if phi < 0 else "east"))
    # ---- the cable ladder: town crossing -> skip 75 -> skip 115 -> skip 150 -> west rim
    z0 = CABLE_Z
    (x150, y150), (x115, y115), (x75, y75) = SKIPS
    put(bx(5.0, 0.3, 5.0, 46.0, CAUSEWAY_Y - 0.3, -190.0, tint=np.array(BONE) * 0.85), timber, collide="box")
    pad((46.5, CAUSEWAY_Y + 0.02, -190.0), (x75 - 2.4, y75 + 0.1, z0), y75 + 8.0, "town->skip 75")
    pad((x75 + 3.2, y75 + 0.02, z0), (x115 + 2.6, y115 + 0.1, z0), y115 + 8.0, "skip 75->skip 115")
    pad((x115 - 3.2, y115 + 0.02, z0), (x150 + 2.6, y150 + 0.1, z0), y150 + 8.0, "skip 115->skip 150")
    tx, tz = -207.0, -136.0
    pad((x150 - 3.2, y150 + 0.02, z0), (tx, ground_y(tx, tz) + 0.1, tz), ground_y(tx, tz) + 13.0, "skip 150->west rim")


def simulate_pads(out):
    """Fly every pad against the built collision (feet, hips and head rays). A throw is good when nothing stops it on
    the way up and it comes down within 3.5 m of where it was aimed."""
    from mapforge.mapdata import MapData
    bvh = MapData(out).collision_bvh()
    rows = json.load(open(os.path.join(out, "gameplay.json")))["jumpPads"]
    report, bad = [], 0
    offs = [np.array([0.0, 0.3, 0.0]), np.array([0.0, 1.0, 0.0]), np.array([0.0, 1.75, 0.0])]
    for i, (row, meta) in enumerate(zip(rows, PADS)):
        base = np.asarray(row["position"], float)
        v0 = np.asarray(row["normal"], float) * row["speed"]
        tr = fly(base + [0.0, 0.05, 0.0], v0, dt=1.0 / 120.0)
        apex = max(q[1][1] for q in tr)
        land = None; rising = False; t_land = 0.0
        for (ta, pa, va), (tb, pb, vb) in zip(tr[:-1], tr[1:]):
            if ta < 0.12:
                continue                                    # leaving the plate
            seg = pb - pa; L = float(np.linalg.norm(seg))
            if L < 1e-9:
                continue
            hit = None
            for o in offs:
                tt, tri, _, _ = bvh.intersect([pa + o], [seg / L], L)
                if tri[0] >= 0 and (hit is None or tt[0] < hit):
                    hit = float(tt[0])
            if hit is not None:
                land = pa + seg / L * hit; rising = va[1] > 0.5; t_land = ta
                break
        tgt = meta["target"]
        if land is None:
            verdict = "NO LANDING"; bad += 1
        else:
            verdict = "lands (%.1f, %.1f, %.1f) after %.1f s" % (land[0], land[1], land[2], t_land)
            if rising:
                verdict += "  BLOCKED ON THE WAY UP"; bad += 1
            elif tgt is not None:
                miss = float(np.linalg.norm((land - tgt)[[0, 2]])); dy = float(land[1] - tgt[1])
                verdict += "  miss %.1f m, %+.1f m" % (miss, dy)
                if miss > 3.5 or abs(dy) > 2.0:
                    verdict += "  OFF TARGET"; bad += 1
        tilt = math.degrees(math.acos(max(-1.0, min(1.0, row["normal"][1]))))
        report.append("pad %2d %-28s v=%5.1f m/s tilt %4.1f deg  top y=%6.1f (+%5.1f)  %s" % (
            i, meta["kind"], row["speed"], tilt, apex, apex - base[1], verdict))
    # the slate's express figure, flown from the Cannon's plate for the record
    c0 = np.asarray(rows[0]["position"], float)
    for (label, v_) in (("58 m/s straight up", np.array([0.0, 58.0, 0.0])), ("58 m/s along the Cannon's tilt", np.asarray(rows[0]["normal"], float) * 58.0)):
        tr = fly(c0 + [0.0, 0.05, 0.0], v_, dt=1.0 / 120.0)
        apex = max(q[1][1] for q in tr); land = None
        for (ta, pa, va), (tb, pb, vb) in zip(tr[:-1], tr[1:]):
            if ta < 0.12:
                continue
            seg = pb - pa; L = float(np.linalg.norm(seg))
            tt, tri, _, _ = bvh.intersect([pa + offs[0]], [seg / max(L, 1e-9)], L)
            if tri[0] >= 0:
                land = pa + seg / L * float(tt[0]); break
        report.append("test   %-32s top y=%6.1f (+%5.1f, %.1f m over the crest)  %s" % (
            label, apex, apex - c0[1], apex - CREST, "lands (%.1f, %.1f, %.1f)" % tuple(land) if land is not None else "NO LANDING"))
    return report, bad


# =============================================================================================== markers
def build_gameplay():
    s.warmup((WARM[0], WARM[1] + 0.06, WARM[2]), yaw=0)
    # ---- teams: 1 wakes at the west end of the crest and its gate yard, 2 at the east end
    yard_pts = [(222, -44), (222, -37.5), (230, -41), (237, -36), (243, -45), (238, -50), (244, -33), (255, -49), (255, -41), (255, -34)]
    for team, sg in ((1, -1), (2, 1)):
        q = arc_pt(sg * 53.2, 245.0, CREST + 0.06)
        s.team_spawn(team, tuple(q), yaw=100.0 if sg < 0 else 260.0)             # spawn 0: at the gap in the rail, the whole gorge in front
        q = arc_pt(sg * 47.5, 250.0, CREST + 0.06)
        s.team_spawn(team, tuple(q), yaw=110.0 if sg < 0 else 250.0)
        for (x, z) in yard_pts:
            yaw = 90.0 if sg < 0 else 270.0
            if x > 250 and abs(z + 41.0) > 3.0:                                  # in the shed, behind its front wall: face the door
                yaw = math.degrees(math.atan2(-sg * 3.5, -41.0 - z)) % 360.0
            s.team_spawn(team, (sg * x, YARD_Y + 0.06, z), yaw=yaw)
    # ---- free-for-all: every level of the map; index 4 is the squat's roof
    rx, ry, rz = TOWN_ROOFS[0]
    g60 = lambda ph: tuple(gallery_pt(GALLERY[0], ph, 2.8, 0.06))
    g115 = lambda ph: tuple(gallery_pt(GALLERY[1], ph, 2.8, 0.06))
    cr = lambda ph, r=250.0: tuple(arc_pt(ph, r, CREST + 0.06))
    ffa = [
        (cr(-33.0), 80), ((-30.0, APRON_Y + 0.06, -72.0), 20), (g115(-27.0), 110), ((40.0, SILT_Y + 0.06, 150.0), 200),
        ((rx, ry + 0.06, rz + 1.0), 0), (cr(31.0), 280), ((-60.0, ARCH_DECK + 0.14, ARCH_Z), 20), (g60(22.0), 250),
        ((0.0, CAUSEWAY_Y + 0.06, -236.0), 0), ((-236.0, YARD_Y + 0.06, -40.0), 90), ((30.0, APRON_Y + 0.06, -70.0), 340), (cr(8.5, 251.0), 250),
        ((120.0, ARCH_DECK + 0.14, ARCH_Z), 320), (g60(-24.0), 110), ((-70.0, SILT_Y + 0.06, 120.0), 150), ((236.0, YARD_Y + 0.06, -40.0), 270),
        ((0.0, BREACH_FLOOR + 0.06, 44.0), 180), (g115(30.0), 250), ((-44.0, CAUSEWAY_Y + 0.06, -190.0), 90), (cr(-44.0), 70),
        ((58.0, APRON_Y + 0.26, -44.0), 200), ((-150.0, ARCH_DECK + 0.14, ARCH_Z), 40), (cr(44.0), 290), ((44.0, CAUSEWAY_Y + 0.06, -190.0), 300),
    ]
    for p, yaw in ffa:
        s.spawn(p, yaw=yaw)
    # ---- loot: the town crossing (6), the crest tables (5), the court (4), then twos and threes at every landmark
    loot = []
    for name in ("town", "crest", "court"):
        loot += [(x, base + RACK_H + 0.04, z) for (x, base, z) in RACKS[name]]
    loot += [g60(-10.0), g60(-24.5), g60(10.5), g60(25.0), g115(-13.0), g115(-34.0), g115(14.0), g115(35.0)]
    loot += [(-100.0, ARCH_DECK + 0.14, ARCH_Z + 1.0), (-88.0, ARCH_DECK + 0.14, ARCH_Z - 2.0), (30.0, ARCH_DECK + 0.14, ARCH_Z + 2.0), (160.0, ARCH_DECK + 0.14, ARCH_Z - 1.0),
             (172.0, ARCH_DECK + 0.14, ARCH_Z + 2.0), (108.0, ARCH_DECK + 0.14, ARCH_Z - 2.0), (-140.0, ARCH_DECK + 0.14, ARCH_Z + 2.0),
             tuple(arc_pt(13.4, 247.4, CREST + 0.06))]
    loot += [(-2.5, BREACH_FLOOR + 0.06, 41.0), (2.5, BREACH_FLOOR + 0.06, 35.0)]
    loot += [(-62.0, SILT_Y + 0.06, 96.0), (-74.0, SILT_Y + 0.06, 104.0), (0.0, SILT_Y + 0.06, 100.0), (114.0, SILT_Y + 0.06, 136.0), (10.0, SILT_Y + 0.06, 172.0),
             (62.0, SILT_Y + 0.06, 214.0), (-190.0, SILT_Y + 3.66, 162.9)]
    for sg in (-1, 1):
        loot += [(sg * 240.0, YARD_Y + 0.06, -54.0), (sg * 248.0, YARD_Y + 0.06, -36.0), tuple(arc_pt(sg * 40.0, 252.0, CREST + 0.06)),
                 (sg * 58.0, APRON_Y + 0.26, -30.0), (sg * 28.0, APRON_Y + 0.26, -32.0), (sg * 43.0, HALL_TOP + 0.06, -50.4)]
        b58 = BENCHES[(0 if sg < 0 else 2)]; b115 = BENCHES[(1 if sg < 0 else 3)]
        loot += [(b58[0], b58[1] + 0.06, b58[2] - 4.0), (b115[0], b115[1] + 0.06, b115[2] - 4.0)]
    for (x, y) in SKIPS:
        loot.append((x, y + 0.06, CABLE_Z))
    loot += [(rx - 3.0, ry + 0.06, rz - 2.0), (-0.1, CAUSEWAY_Y + 0.22, -140.0), (0.0, CAUSEWAY_Y + 0.06, -266.0), (0.6, CAUSEWAY_Y + 0.06, -112.0)]
    for p in loot:
        s.loot(p)
    for p in ((0.0, APRON_Y + 0.12, -72.0), (-0.7, CAUSEWAY_Y - 0.03, -214.0), tuple(arc_pt(-33.0, 247.0, CREST + 0.12)), tuple(arc_pt(33.5, 247.0, CREST + 0.12)),
              (-20.0, ARCH_DECK + 0.2, ARCH_Z + 1.5), (-8.0, SILT_Y + 0.12, 122.0)):
        s.health_station(p)
    # ---- score faces: over the east hall's way out, under the Arch's crown, on the crest by the Breach
    s.scoreboard((WELLS[1][0], HALL_TOP - 2.5, HALL_Z[0] - 0.25), 180.0, 15.0, height=3.4, trim="#ff2e88")
    s.scoreboard((0.0, RIB_CROWN + 6.4, ARCH_Z + 4.2), 0.0, 17.0, height=3.8, trim="#ff2e88")
    q = arc_pt(-7.4, 255.6, CREST + 3.4)
    s.scoreboard(tuple(q), 180.0 - 7.4, 10.0, height=2.5, trim="#ff2e88")
    for dx in (-4.6, 4.6):
        put(bx(0.3, 2.4, 0.3, dx, 0.0, 0.2, tint=SOOT).transform(crest_frame(-7.4, 255.6, CREST)), steel, collide=None)
    s.team_launch(pods=False)
    s.kill_floor(-14.0)
    s.camera_far(4200)
    s.host_preset("GRAVITY RUN", mode="respawn", teams=2, max_players=10, jetpack=False, fling=3.0, walk=2.5, damage=3.0, health_regen=3.0,
                  respawn_delay=3.0, time_limit=600, score_limit=40, vehicles=False, tanks=False, helicopters=False)


PRESET_EXTRA = {"stamina": 1.5}
NAV_BOUNDS = ([-(XB + 24.0), -19.7, -(ZB + 24.0)], [XB + 24.0, 226.0, ZB + 24.0])                     # a real host rule (0.25-3) that the kit's own checker does not know yet


# @@SECTIONS@@

# =============================================================================================== assemble
TERRAIN = build_terrain()
add_terrain(TERRAIN)
build_dam()
dam_fill()
build_face_art()
build_crest()
build_galleries()
build_wells()
build_powerhouse()
s.material(volt)                  # registered before the first pad: the kit's pad model then glows volt, not amber
build_chutes()
build_arch()
build_town()
build_cableway()
build_flat()
build_rims()
build_racks()
build_grit()
build_pads()
build_gameplay()
# @@ASSEMBLE@@
flush_bins()
if DECALS:
    _dm = mf.concat(DECALS); _dm.tags = None
    add(_dm, spray, collide=None, shadows=False, grimy=False)


# =============================================================================================== build
def preview_shots():
    W, H = 1600, 900
    return [
        {"name": "01-overhead", "ortho": True, "position": [0, 420, 0], "yaw": 0, "pitch": 90, "orthoSize": 403,
         "width": 1400, "height": 1400, "fog": False},
        {"name": "02-oblique-from-s", "position": [0, 585, -608], "lookAt": [0, 205, 0], "fov": 50, "width": W, "height": H, "fog": False},
        {"name": "03-warmup-eye", "position": [WARM[0], WARM[1] + 1.66, WARM[2]], "yaw": 0, "pitch": 3, "fov": 90, "width": W, "height": H},
        {"name": "04-face-close", "position": [0, 96, -120], "lookAt": [0, 104, 20], "fov": 70, "width": W, "height": H},
        {"name": "05-crest-east", "position": list(arc_pt(14.0, 247.5, CREST + 1.66)), "lookAt": list(arc_pt(34.0, 250.0, CREST + 4.0)), "fov": 80, "width": W, "height": H},
        {"name": "06-court", "position": [0, 3.7, -74], "lookAt": [0, 60, 10], "fov": 90, "width": W, "height": H},
        {"name": "07-breach", "position": list(arc_pt(-7.5, 250.0, CREST + 1.66)), "lookAt": list(arc_pt(2.0, 250.0, CREST - 6.0)), "fov": 90, "width": W, "height": H},
        {"name": "08-gallery", "position": list(gallery_pt(GALLERY[1], 30.0, 3.0, 1.66)), "lookAt": list(gallery_pt(GALLERY[1], 12.0, 3.0, 4.0)), "fov": 90, "width": W, "height": H},
        {"name": "09-well-drop", "position": [WELLS[1][0], CREST + 9.0, WELLS[1][1] - 16.0], "lookAt": [WELLS[1][0], 150.0, WELLS[1][1]], "fov": 80, "width": W, "height": H},
        {"name": "10-penstock-out", "position": [WELLS[1][0], TUNNEL_Y, 6.0], "lookAt": [WELLS[1][0], TUNNEL_Y - 2.0, -80.0], "fov": 90, "width": W, "height": H},
        {"name": "11-ffa04-town-roof", "position": [ROOF4[0], ROOF4[4] + 0.12 + 1.6, ROOF4[1] - 4.0], "yaw": 0, "pitch": 3, "fov": 90, "width": W, "height": H},
        {"name": "12-court-loot", "position": [0.0, APRON_Y + RACK_H + 1.64, -38.9], "lookAt": [0.05, APRON_Y + RACK_H + 0.54, -44.45], "fov": 80, "width": W, "height": H},
        {"name": "13-team1-spawn", "position": list(arc_pt(-53.2, 245.0, CREST + 1.66)), "yaw": 100, "pitch": 3, "fov": 90, "width": W, "height": H},
        {"name": "14-town-street", "position": [0.0, CAUSEWAY_Y + 1.66, -236.0], "lookAt": [0.0, 60.0, 0.0], "fov": 90, "width": W, "height": H},
        {"name": "15-flat", "position": [-30.0, SILT_Y + 1.66, 150.0], "lookAt": [10.0, SILT_Y + 14.0, 40.0], "fov": 90, "width": W, "height": H},
        {"name": "16-arch-under", "position": [-30.0, 40.0, -200.0], "lookAt": [20.0, 150.0, -300.0], "fov": 80, "width": W, "height": H},
        {"name": "17-chute", "position": [-200.0, 168.0, -92.0], "lookAt": [-120.0, 70.0, -170.0], "fov": 90, "width": W, "height": H},
    ]
# @@SHOTS@@


def cutout_preview(sh, md):
    """The kit's offline renderer draws cutout materials as solid cards. This makes its camera rays pass through the
    transparent texels (shadow rays still see the card), so the previews show the sprayed marks as the game does."""
    from PIL import Image
    cut = {}
    for k, r in enumerate(md.materials):
        if r.get("transparency") == 2 and r.get("color"):
            a = np.asarray(Image.open(os.path.join(md.folder, r["color"])).convert("RGBA"), np.float32)[..., 3] / 255.0
            cut[k] = (a, float(r.get("alphaCutoff", 0.5)), np.asarray(r.get("uvScale", [1, 1, 1]), float))
    if not cut:
        return
    inner = sh.bvh.intersect

    def intersect(o, d, maxd):
        t, tri, bu, bv = inner(o, d, maxd)
        if maxd < 4999:
            return t, tri, bu, bv
        o = np.asarray(o, float); d = np.asarray(d, float)
        t = np.array(t, float); tri = np.array(tri); bu = np.array(bu, float); bv = np.array(bv, float)
        for _ in range(4):
            idx = np.flatnonzero(tri >= 0)
            if not len(idx):
                break
            m = md.tri_mat[tri[idx]]
            redo = []
            for k, (a, cutoff, sc) in cut.items():
                sel = idx[m == k]
                if not len(sel):
                    continue
                I = md.I[tri[sel]]
                w0 = 1 - bu[sel] - bv[sel]
                uv = md.UV[I[:, 0]] * w0[:, None] + md.UV[I[:, 1]] * bu[sel][:, None] + md.UV[I[:, 2]] * bv[sel][:, None]
                H_, W_ = a.shape
                x = (np.mod(uv[:, 0] * sc[0], 1.0) * W_).astype(int) % W_
                y = (np.mod(1.0 - uv[:, 1] * sc[1], 1.0) * H_).astype(int) % H_
                redo.append(sel[a[y, x] < cutoff])
            redo = np.concatenate(redo) if redo else np.zeros(0, int)
            if not len(redo):
                break
            o2 = o[redo] + d[redo] * (t[redo, None] + 0.02)
            t2, tri2, bu2, bv2 = inner(o2, d[redo], maxd)
            t[redo] = t[redo] + 0.02 + t2; tri[redo] = tri2; bu[redo] = bu2; bv[redo] = bv2
        return t, tri, bu, bv

    sh.bvh.intersect = intersect
    inner_occ = sh.bvh.occluded
    ids = np.array(sorted(cut), int)

    def occluded(o, d, maxd):
        o = np.asarray(o, np.float32).reshape(-1, 3)
        d = np.asarray(np.broadcast_to(np.asarray(d, np.float32), o.shape), np.float32)
        occ = np.asarray(inner_occ(o, d, maxd)).astype(bool)
        idx = np.flatnonzero(occ)
        for _ in range(3):                                   # re-test the shadowed rays: a card alone does not shade
            if not len(idx):
                break
            t, tri, _, _ = inner(o[idx], d[idx], maxd)
            card = (tri >= 0) & np.isin(md.tri_mat[np.maximum(tri, 0)], ids)
            if not card.any():
                break
            sub = idx[card]
            o2 = o[sub] + d[sub] * (np.asarray(t, np.float32)[card][:, None] + 0.03)
            occ2 = np.asarray(inner_occ(o2, d[sub], maxd)).astype(bool)
            occ[sub] = occ2
            o[sub] = o2
            idx = sub[occ2]
        return occ.astype(np.uint8)

    sh.bvh.occluded = occluded


def patch_gameplay(out):
    """Keys the kit's scene writer has no setter for. Done on the staged file, before it is validated and sealed."""
    p = os.path.join(out, "gameplay.json")
    gp = json.load(open(p))
    gp["boostDensity"] = BOOST_DENSITY
    gp["hostPreset"]["overrides"].update(PRESET_EXTRA)
    with open(p, "w") as f:
        json.dump(gp, f, indent=1)
    # The manifest bounds the kit writes are the geometry's: +-3.6 km of far land and flood. The game sizes the bots'
    # route-finding cells from them (R26BotNav: at most 5 million cells), which made the cells 14.6 m and the galleries,
    # roofs and pads invisible to bots. The manifest gets the reachable box instead (6 m cells); its floor is set so a
    # body standing on any deck of the map and the pad beside it fall in the same layer of cells. The far distance
    # stays what s.camera_far() wrote (cameraFarDistance).
    p = os.path.join(out, "map.json")
    raw = open(p).read()
    man = json.loads(raw)
    old_min = json.dumps(man["boundsMin"], separators=(",", ":")); old_max = json.dumps(man["boundsMax"], separators=(",", ":"))
    new = raw.replace('"boundsMin":' + old_min, '"boundsMin":' + json.dumps(NAV_BOUNDS[0], separators=(",", ":")), 1) \
             .replace('"boundsMax":' + old_max, '"boundsMax":' + json.dumps(NAV_BOUNDS[1], separators=(",", ":")), 1)
    if json.loads(new)["boundsMin"] != NAV_BOUNDS[0] or json.loads(new)["boundsMax"] != NAV_BOUNDS[1]:
        raise SystemExit("manifest bounds not patched")
    with open(p, "w") as f:
        f.write(new)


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
    s.validate = lambda: ([], [])                        # the sky file and the patched keys come after build()
    out = s.build(OUT, cell=-1)
    s.validate = real_validate
    shutil.copyfile(sky_cache, os.path.join(out, SKY_FILE))
    patch_gameplay(out)
    errors, warnings_ = forge_install.validate(out)
    for w in warnings_:
        if "exceeds boundsMin/boundsMax" not in w:      # the far land and the flood are outside the reachable box on purpose
            print("  validate warning:", w)
    errors = [e for e in errors if not any(("hostPreset rule: " + k) in e for k in PRESET_EXTRA)]    # checked against the game's own reader instead
    for e in errors:
        print("  VALIDATE ERROR:", e)
    st = {k: v for k, v in s.stats.items() if k != "perMaterial"}
    print(json.dumps(st))
    print("per material:", json.dumps(s.stats.get("perMaterial", {})))
    os.makedirs(PREVIEWS, exist_ok=True)
    report, bad_pads = simulate_pads(out)
    with open(os.path.join(EVIDENCE, "pad-trajectories.txt"), "w") as f:
        f.write("SPILLWAY jump pads, flown offline against the built collision.\n"
                "Model (Modules/Flight/FlightMachine.cs): %.1f s at the launch velocity, then gravity %.1f m/s^2, drag only while falling (terminal 95 m/s).\n"
                "Rays from the feet, hips and head. A throw fails if something stops it on the way up or it lands more than 3.5 m from its aim.\n\n" % (LAUNCH_FREE, G))
        f.write("\n".join(report) + "\n\n%d of %d pads fail.\n" % (bad_pads, len(PADS)))
    print("\n".join(report))
    print("[spillway] pads: %d of %d fail" % (bad_pads, len(PADS)))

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
        md_ = MapData(out)
        sh = pv.Shader(md_, ao_rays=0 if FAST else 6)
        cutout_preview(sh, md_)
        sc = 0.5 if FAST else 1.0
        for shot in shots:
            keep = sh.fog
            sh.fog = None                                # forge geometry gets no distance fog in Warp Speed
            img, _, _, _ = sh.render(shot, int(shot["width"] * sc), int(shot["height"] * sc))
            sh.fog = keep
            im = Image.fromarray((img * 255 + 0.5).astype(np.uint8))
            im.save(os.path.join(PREVIEWS, shot["name"] + ".png"))
            if shot["name"].startswith("02-") and not only:
                im.convert("RGB").resize((512, 288), Image.LANCZOS).save(os.path.join(out, "preview.jpg"), quality=86)
            print("preview", shot["name"])
    if "--check" in sys.argv:
        from mapforge.check import check_folder
        check_folder(out, os.path.join(STAGE, "check"))

    # ------------------------------------------------------------------ install into SPEED (sealed, indexed, .meta)
    if "--install" in sys.argv:
        if errors:
            raise SystemExit("validate errors:\n  " + "\n  ".join(errors))
        dest = os.path.join(MAPS, "forge-" + SLUG)
        existing_preview = os.path.join(dest, "preview.jpg")
        if "--no-preview" in sys.argv and os.path.isfile(existing_preview):
            shutil.copyfile(existing_preview, os.path.join(out, "preview.jpg"))
        if not os.path.exists(os.path.join(out, "preview.jpg")):
            raise SystemExit("no preview.jpg in the staged folder: run the full preview set (no --shots, no --no-preview) before installing")
        old_meta = {}
        if os.path.isdir(dest):
            for f in os.listdir(dest):
                if f.endswith(".meta"):
                    old_meta[f] = open(os.path.join(dest, f)).read()
            shutil.rmtree(dest)
        shutil.copytree(out, dest)
        digest = forge_install.seal(dest)

        def guid(rel):
            return hashlib.md5(("speed-forge-spillway/" + rel).encode()).hexdigest()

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
            shutil.copyfile(index_path, os.path.join(bdir, "forge-index.json." + _t.strftime("%Y%m%d_%H%M") + ".before-spillway.bak"))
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
        print("[spillway] installed %s  manifestSha256=%s  (%d files)" % (dest, digest, len([f for f in os.listdir(dest) if not f.endswith(".meta")])))
