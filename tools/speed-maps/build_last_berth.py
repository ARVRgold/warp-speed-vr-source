#!/usr/bin/env python3
"""LAST BERTH, second coat: a wrecking beach under a blood-red eclipse, and something built from the scrap has climbed on the ship.

    coat_heavy.sh python3 build_last_berth.py [--no-ao] [--keep-sky] [--install]

The first part is the map as it was (campaign/mapforge/maps/last-berth/build.py) line by line with new colors and light and a
ground mesh with fewer triangles. Everything after "THE SECOND COAT" only adds. Coordinates: +X east, +Z north, Y up.
Ship keel on x = 0, bow north.
"""
import json
import math
import os
import sys

sys.path.insert(0, os.path.expanduser("~/ashfall/tools/mapforge"))
import numpy as np
import mapforge as mf
from PIL import Image
import coatkit as ck
import coat_lastberth_art as art
import coat_lastberth_tar as tar
import coat_berth3 as b3
from coatkit import frame, rgb, smooth, spline, unit

HERE = os.path.dirname(os.path.abspath(__file__))
RNG = np.random.default_rng(7)

# ----------------------------------------------------------------------------------------------- materials
# Light sand carries metre-scale tidal stains in vertex colour. Save the larger texture for the ship's skin.
SAND = tar.sand_material(mf)                # lino-cut ripples, 12 m (was the kit's plain sand, 9 m)
GRAVEL = tar.haul_material(mf)              # dried, cracked tar, 6 m (was the kit's dirt, 5.4 m)
WATER = mf.mat.water("sea_water", tile=48, color="#0f6472", deep="#083a4a", roughness=0.22, normal=0.18)
HULL = mf.mat.painted_metal("hull_metal_paint", tile=4.8, size=256, color="#d4d0c8", metal_color="#956e57",
                            wear=0.33, panels=1, rivets=False, roughness=0.66, metallic=0.22, bump=0.26, normal=0.32)
SHELL = mf.mat.painted_metal("ship_shell_metal", tile=3.2, color="#d4d0c8", metal_color="#a97354",
                             wear=0.55, panels=1, rivets=True, roughness=0.62, metallic=0.25, bump=0.23, normal=0.28)
TRIM = HULL.variant("trim_metal_paint", tile=1.8)
HOLD = HULL.variant("hold_metal_ochre", tint="#e58a55", tile=5.0)
STEEL = HULL.variant("dark_metal_steel", tint="#5573a0", tile=2.2)
DECK = HULL.variant("weatherdeck_metal", tile=3.5, normal=0.2, roughness=1.15)
TREAD = STEEL                               # stair treads and catwalks share the dark steel (one draw fewer)
BRONZE = HULL.variant("bronze_metal_prop", tint="#ffc24a", tile=2.0, metallic=0.5)
FAR = mf.mat.flat("#d4d0c8", roughness=0.86, name="far_metal_hull")
RUST = mf.mat.rusted_metal("rust_metal_scrap", tile=4, size=256, color="#6d5570", rust="#c04a30", rust_amount=0.6,
                           roughness=1.0, metallic=0.08, normal=0.22)
CORR = mf.mat.corrugated("shed_metal_corrugated", tile=2.4, color="#a9c6cc", waves=8, rust=0.3)
CONC = mf.mat.concrete("apron_concrete", tile=6, size=256, color="#a49bbd", dirt="#5f5684",
                       stains=0.58, pores=0.32, cracks=0.22, seams=1, normal=0.34, bump=0.6)
WOOD = mf.mat.wood_planks("plank_wood", tile=2.0, size=256, color="#b8764e", dark="#6a3a3c", planks=3, normal=0.12, bump=0.5)
GLASS = mf.mat.glass("window_glass_dark", tile=2.4, color="#1c2a33", frames=2)
TORCH = mf.mat.neon("#ff7a1c", energy=1.0, name="torch_glow")
LAMP = mf.mat.neon("#5ff5e0", energy=1.0, name="lamp_glow")
for _m in (TORCH, LAMP):                # emission ADDS to the lit albedo: keep the albedo dark or orange clips to yellow
    _m.tint = [0.1, 0.1, 0.1, 1.0]
HILL = mf.mat.flat("#5a3a5e", roughness=0.95, name="far_stone_hills")

PAINT_BASE = np.array([0xd4, 0xd0, 0xc8]) / 255.0


def hexrgb(h):
    h = h.lstrip("#")
    return np.array([int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)])


def pc(h, k=1.0):
    """Vertex colour that makes the neutral HULL paint read as colour h."""
    return tuple(np.clip(hexrgb(h) / PAINT_BASE * k, 0, 1.12))


TEAL, RED, CREAM, DGREEN = pc("#21a3a0"), pc("#e2432f"), pc("#f3e4c4"), pc("#17808a")
YELLOW, ORANGE, EGREEN, DARK = pc("#ffc038"), pc("#ff7a2a"), pc("#84d8c8"), pc("#2d2640")
BLUEGREY, CGREEN, ANTIFOUL, WHITE = pc("#4d62a6"), pc("#1f938a"), pc("#b0243c"), pc("#f5ebd4")

# Play rectangle first: terrain LOD and the checks use it (LESSONS T8). 468 x 464 m.
BX, BZ0, BZ1 = 234.0, -250.0, 214.0
s = mf.Scene("last-berth", title="Last Berth", creator="Fable + Sol", env="golden_hour")
s.bounds(-BX, BZ0, BX, BZ1)
# Sized for the author's fast lobbies: default-or-faster movement, up to 16 players, two teams.
s.host_preset('BREAKERS YARD', mode='revive', teams=2, max_players=16, walk=2.2, fling=2.7)
s.water_material(WATER)
# Toolkit request (LOG.md): build() has no switch for "small render groups as one draw". Groups under 2,600
# triangles are cheaper as a single draw call than as per-cell chunks, so the splitter is wrapped here.
import mapforge.writer as _W
_split0 = _W._split
def _split_tuned(I, P, cell, mx):
    if cell == -1:                         # third coat: one chunk per material, the two biggest in quarters round the ship, the far shore apart
        if len(I) < 22000:
            return _split0(I, P, 0, mx)
        q = P[I].mean(1); key = np.where(np.abs(q[:, [0, 2]]).max(1) > 330, 4, (q[:, 0] > 0) * 2 + (q[:, 2] > 0)); return [np.flatnonzero(key == k) for k in range(5) if (key == k).any()]
    if cell != 72.0 and len(I) <= 2600:    # 72 m = collision groups: leave those alone
        return _split0(I, P, 0, mx)
    return _split0(I, P, cell, mx)


_W._split = _split_tuned
AO_ITEMS = []
ao_on = [False]
LOOT, FFA = [], []


def jit(col, amt=0.06):
    k = 1 + RNG.uniform(-amt, amt)
    return tuple(min(1.15, c * k) for c in col)


NOSHADOW = ("sand_soil_tidal", "gravel_soil_haul", "sea_water", "lamp_glow", "torch_glow", "hazard_metal_stripe",
            "window_glass_dark", "far_stone_hills", "far_metal_hull", "trim_metal_paint", "weatherdeck_metal")
BOXMODE = ["box"]
BREG = []                                  # berm crest samples (x, z)
REG = []                                   # footprint registry (x, z, r): hulls, compounds, pads, stations, spawn cones


def reg(x, z, r):
    REG.append((float(x), float(z), float(r)))


def free(x, z, r=0.0):
    return not any(math.hypot(x - a, z - b) < c + r for a, b, c in REG)


def reg_rect(cx, cz, hw, hl, pad=3.0):
    """Cover a rectangle with a row of circles."""
    lo, hi = min(hw, hl), max(hw, hl)
    n = max(1, int(math.ceil(hi / lo)))
    r = math.hypot(lo, hi / n) + pad
    for i in range(n):
        k = -hi + (2 * i + 1) * hi / n
        reg(cx + (k if hw >= hl else 0.0), cz + (0.0 if hw >= hl else k), r)


def off_berm(x, z, r):
    return not any(math.hypot(x - a, z - b) < r for a, b in BREG)


def add(g, mesh, mat, col=None, collide="mesh", grad=None, **kw):
    kw.pop("vis_range", None)              # one (material, shadows) group per material keeps draw calls low
    kw["shadows"] = mat.name not in NOSHADOW
    if col is not None:
        mesh.set_color(col)
    if grad is not None:
        mesh.gradient((grad, grad, grad * 0.97), (1, 1, 1))
    if mat in (LAMP, TORCH, GLASS, BRONZE):    # fittings fixed to their parent: not "floating parts"
        kw["hung"] = True
    if collide == "box" and BOXMODE[0] != "box":
        collide = BOXMODE[0]                   # yard scrap collides as welded mesh: keeps the box-collider count for the ship
    it = g.add(mesh, mat, collide=collide, **kw)
    if ao_on[0] and it is not None:
        AO_ITEMS.append(it)
    return it


def B(g, w, h, d, pos, mat, col=None, bevel=0.0, collide="box", yaw=0.0, grad=None, **kw):
    """Box w*h*d whose base centre is at pos."""
    m = mf.box(w, h, d, bevel)
    m.UV += RNG.uniform(0, 7, 2).astype(np.float32)
    if yaw:
        m.rotate(y=yaw)
    m.move(*pos)
    return add(g, m, mat, col, collide, grad, **kw)


def beam(g, p0, p1, w, h, mat, col=None, collide="box", grad=None, **kw):
    m = mf.beam(p0, p1, w, h)
    return add(g, m, mat, col, collide, grad, **kw)


def loot(g, p):
    LOOT.append(g.point(p))


# ----------------------------------------------------------------------------------------------- hull lofts
def band_pts(pts, y0, y1, n, power=1.0):
    xs = np.array([p[0] for p in pts], float); ys = np.array([p[1] for p in pts], float)
    a = float(np.clip(y0, ys[0], ys[-1])); b = float(np.clip(y1, ys[0], ys[-1]))
    yy = a + (b - a) * np.linspace(0, 1, n) ** power
    return np.stack([np.interp(yy, ys, xs), yy], 1)


def tri_mesh(tris, axis_fn):
    T = np.array(tris, np.float64)
    ar = np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1)
    T = T[ar > 1e-4]
    c = T.mean(1)
    nrm = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
    ref = c - np.stack([np.zeros(len(c)), axis_fn(c[:, 2]), c[:, 2]], 1)
    flip = (nrm * ref).sum(1) < 0
    T[flip] = T[flip][:, ::-1]
    m = mf.Mesh(T.reshape(-1, 3), np.arange(len(T) * 3).reshape(-1, 3))
    m.box_uv()
    return m


def hull_loft(g, stations, bands, cap_first=None, cap_last=None, collide="mesh", mat=None):
    """stations: [(z, [(half_breadth, y) keel->deck])]. bands: [(y0, y1, n, colour, power)]. Faceted skin."""
    zs = np.array([st[0] for st in stations], float)
    mid = np.array([(st[1][0][1] + st[1][-1][1]) / 2 for st in stations], float)
    order = np.argsort(zs)
    axis_fn = lambda z: np.interp(z, zs[order], mid[order])
    for bi, (y0, y1, n, col, power) in enumerate(bands):
        tris = []
        rings = []
        for z, pts in stations:
            hp = band_pts(pts, y0, y1, n, power)
            rings.append((np.array([(x, y, z) for x, y in hp]), np.array([(-x, y, z) for x, y in hp])))
        for (sa, pa), (sb, pb) in zip(rings[:-1], rings[1:]):
            for A, Bq in ((sa, sb), (pa, pb)):
                for k in range(n - 1):
                    tris += [(A[k], A[k + 1], Bq[k + 1]), (A[k], Bq[k + 1], Bq[k])]
            if bi == 0:  # keel / bottom closure
                tris += [(sa[0], pa[0], pb[0]), (sa[0], pb[0], sb[0])]
        for which, capcol in ((0, cap_first), (-1, cap_last)):
            if capcol is None:
                continue
            sa, pa = rings[which]
            ring = np.concatenate([sa, pa[::-1]])
            cen = ring.mean(0)
            # push the cap's reference outward along z so tri_mesh orients it away from the hull
            for k in range(len(ring)):
                tris.append((cen, ring[k], ring[(k + 1) % len(ring)]))
        m = tri_mesh(tris, axis_fn)
        # caps: orient by z direction explicitly
        fn = m.face_normals()
        cz = m.P[m.I].mean(1)[:, 2]
        for which, capcol in ((0, cap_first), (-1, cap_last)):
            if capcol is None:
                continue
            zc = stations[which][0]
            outward = np.sign(zc - zs.mean())
            capt = (np.abs(cz - zc) < 1e-3) & (np.abs(fn[:, 2]) > 0.99)
            bad = capt & (fn[:, 2] * outward < 0)
            m.I[bad] = m.I[bad][:, ::-1]
        m.recompute_normals()
        m.set_color(col)
        m.gradient((0.7, 0.74, 0.7), (1.0, 1.0, 1.0)) if bi == 0 else None
        m.jitter_color(0.05, seed=bi + 3)
        add(g, m, mat or HULL, None, collide)


def deck_poly(stations, inset=0.0):
    st = [(pts[-1][0] - inset, z) for z, pts in stations]
    for end, adjacent in ((0, 1), (-1, -2)):
        x, z = st[end]
        st[end] = (x, z + math.copysign(inset, st[adjacent][1] - z))
    return st + [(-x, z) for x, z in reversed(st)]


def bulwark(g, stations, y, h, col, t=0.3, skip=None, close_first=False, close_last=False, mat=HULL):
    for sx in (-1, 1):
        for (z0, p0), (z1, p1) in zip(stations[:-1], stations[1:]):
            if skip and skip(sx, (z0 + z1) / 2):
                continue
            a = (sx * (p0[-1][0] - t / 2), y + h / 2, z0); b = (sx * (p1[-1][0] - t / 2), y + h / 2, z1)
            if abs(z1 - z0) < 0.5:
                continue
            beam(g, a, b, t, h, mat, col)
    for flag, (z, p) in ((close_first, stations[0]), (close_last, stations[-1])):
        if flag:
            beam(g, (-p[-1][0], y + h / 2, z), (p[-1][0], y + h / 2, z), t, h, mat, col)


# ----------------------------------------------------------------------------------------------- ship section
HB, DK, TT = 22.0, 24.0, 2.2          # half beam, main deck height, tank top (local to the keel)
FULL = [(20.4, 0.0), (22.0, 1.6), (22.0, 8.0), (22.0, 16.0), (22.0, 24.0)]


def dark_caps(m, col=(0.2, 0.17, 0.15)):
    cap = np.abs(m.N[:, 2]) > 0.9
    m.C[cap, :3] = np.array(col, np.float32)
    return m


def streak(g, sx, z, y_top, length, w, col):
    """A rust drip on the shell: a thin tapering quad just proud of the plate."""
    x = sx * 22.045
    pts = [(x, y_top, z - w / 2), (x, y_top, z + w / 2), (x, y_top - length, z + 0.05), (x, y_top - length, z - 0.05)]
    m = mf.quad(*pts).double_sided()
    m.set_color(col)
    m.C[2:4, :3] *= 0.8
    g.add(m, HULL, collide=None, shadows=True)


def side_shells(g, z0, z1, window=None, liner_col=None, liner=(7.9, 17.0), top=24.35):
    """Outer shell plates with paint bands, both sides. window = (zc, half_len) letterbox at y 13.6..17."""
    L = z1 - z0; zc = (z0 + z1) / 2
    for sx in (-1, 1):
        x = sx * 21.7
        ncol = max(1, int(round(L / 6.5)))
        for c in range(ncol):                                  # strakes: every plate weathers differently
            za = z0 + L * c / ncol; zb = z0 + L * (c + 1) / ncol
            for (ya, yb, k) in ((1.9, 7.4, (0.7, 0.8, 0.7)), (7.4, 13.0, (1, 1, 1))):
                col = jit(TEAL, 0.09)
                u = RNG.random()
                if u < 0.14:
                    col = jit(pc("#6f5a48"), 0.08)             # primer / rust-through patch
                elif u < 0.3:
                    col = jit(pc("#5b8f86"), 0.06)             # sun-faded plate
                col = tuple(a * b for a, b in zip(col, k))
                B(g, 0.6, yb - ya, zb - za, (x, ya, (za + zb) / 2), SHELL, col, collide=None, grad=0.82 if ya < 2 else None)
        g.box_collider((x, 7.45, zc), (0.6, 11.1, L), name="hull metal shell")
        B(g, 0.68, 0.6, L, (x, 13.0, zc), HULL, CREAM)
        segs = [(z0, z1)]
        if window:
            segs = [(z0, window[0] - window[1]), (window[0] + window[1], z1)]
        for a, b in segs:
            B(g, 0.6, 3.4, b - a, (x, 13.6, (a + b) / 2), SHELL, jit(RED))
        for c in range(ncol):
            za = z0 + L * c / ncol; zb = z0 + L * (c + 1) / ncol
            col = jit(RED, 0.09) if RNG.random() > 0.15 else jit(pc("#a8573a"), 0.06)
            B(g, 0.6, top - 17.0, zb - za, (x, 17.0, (za + zb) / 2), SHELL, col, collide=None, grad=0.92)
        g.box_collider((x, (17.0 + top) / 2, zc), (0.6, top - 17.0, L), name="hull metal shell")
        for _k in range(max(2, int(L / 4.5))):                 # rust weeping from the gunwale and the boot-top
            zz = RNG.uniform(z0 + 0.6, z1 - 0.6)
            if window and abs(zz - window[0]) < window[1] + 0.6:
                continue
            streak(g, sx, zz, top - 0.05, RNG.uniform(2.0, 5.5), RNG.uniform(0.3, 0.7), pc("#6a3120", RNG.uniform(0.85, 1.1)))
            streak(g, sx, RNG.uniform(z0 + 0.6, z1 - 0.6), 13.0, RNG.uniform(2.5, 7.5), RNG.uniform(0.3, 0.8),
                   pc("#6f5236", RNG.uniform(0.8, 1.05)))
        if liner_col is not None or True:
            lm, lc = (HOLD, None) if liner_col is None else (HULL, liner_col)
            B(g, 0.2, 13.6 - liner[0], L, (sx * 21.3, liner[0], zc), lm, lc, collide=None, grad=0.8)
            for a, b in segs:
                B(g, 0.2, liner[1] - 13.6, b - a, (sx * 21.3, 13.6, (a + b) / 2), lm, lc, collide=None)
            if window:  # sill + lintel trim (rust, grabbable lip) and frame glow
                B(g, 1.0, 0.18, 2 * window[1], (sx * 21.6, 13.45, window[0]), RUST, bevel=0.04)


def bottom(g, z0, z1, inset0=0.8, inset1=0.8):
    """Double bottom: recessed solid with dark cut caps, tank-top plate, cut-face girders."""
    a, b = z0 + inset0, z1 - inset1
    poly = [(-22, 1.6), (-20.4, 0), (20.4, 0), (22, 1.6), (22, 1.9), (-22, 1.9)]
    m = mf.extrude_xy(poly, b - a, z0=a)
    m.set_color(TEAL); m.gradient((0.6, 0.7, 0.6), (0.85, 0.9, 0.85)); dark_caps(m)
    g.add(m, HULL, collide="mesh")
    B(g, 42.8, 0.3, z1 - z0, (0, 1.9, (z0 + z1) / 2), HOLD, (0.6, 0.47, 0.42))        # ore-stained tank top
    for zz, on in ((z0 + inset0 / 2, inset0 > 0.1), (z1 - inset1 / 2, inset1 > 0.1)):
        if on:
            for x in range(-20, 21, 4):
                B(g, 0.3, 1.9, 0.8, (x, 0.0, zz), RUST, collide=None)


def corr_poly(x0, x1, pitch=2.4, depth=0.6, t=0.14):
    def f(x):
        u = (x % pitch) / pitch
        if u < 1 / 3:
            return depth
        if u < 0.5:
            return depth - 2 * depth * (u - 1 / 3) * 6
        if u < 5 / 6:
            return -depth
        return -depth + 2 * depth * (u - 5 / 6) * 6
    xs = {x0, x1}
    k0 = math.floor(x0 / pitch) - 1
    for k in range(k0, int(math.ceil(x1 / pitch)) + 1):
        for fr in (0, 1 / 3, 0.5, 5 / 6):
            x = (k + fr) * pitch
            if x0 < x < x1:
                xs.add(round(x, 5))
    xs = sorted(xs)
    return [(x, f(x + 1e-6) + t) for x in xs] + [(x, f(x + 1e-6) - t) for x in reversed(xs)]


def corrugated(g, x0, x1, y0, y1, z=0.0, mat=HOLD, col=None, collide="mesh"):
    m = mf.prism(corr_poly(x0, x1), y1 - y0, y0=y0).move(0, 0, z)
    m.box_uv()
    m.gradient((0.72, 0.7, 0.68), (1.03, 1.0, 0.97))
    if col is not None:
        m.color(*col)
    return add(g, m, mat, None, collide)


def stool(g, x0, x1, prof, mat=HOLD, col=None):
    m = mf.extrude_xy(prof, x1 - x0)
    m.rotate(y=90).move((x0 + x1) / 2, 0, 0)
    m.box_uv()
    m.color(0.86, 0.84, 0.82)
    add(g, m, mat, col, "mesh")


def deck_rail(g, x, z0, z1, y, col=CREAM):
    n = max(2, int(round((z1 - z0) / 3.25)))
    for i in range(n + 1):
        z = z0 + (z1 - z0) * i / n
        B(g, 0.1, 1.05, 0.1, (x, y, z), HULL, col, collide=None, shadows=False, vis_range=110)
    B(g, 0.09, 0.09, z1 - z0, (x, y + 1.0, (z0 + z1) / 2), HULL, col, shadows=False)
    B(g, 0.06, 0.06, z1 - z0, (x, y + 0.52, (z0 + z1) / 2), HULL, col, collide=None, shadows=False, vis_range=110)


def scaffold(g, pos, w, d, h, levels, yaw=0.0, top_plank=True):
    """Light scaffold tower (box poles, plank decks with colliders)."""
    gg = g.group(pos, yaw=yaw)
    for x in (-w / 2, w / 2):
        for z in (-d / 2, d / 2):
            B(gg, 0.1, h + 1.0, 0.1, (x, 0, z), STEEL, collide=None, shadows=False, hung=True)
    for i in range(1, levels + 1):
        y = h * i / levels
        for z in (-d / 2, d / 2):
            B(gg, w, 0.08, 0.08, (0, y - 0.3, z), STEEL, collide=None, shadows=False, vis_range=120)
        beam(gg, (-w / 2, y - h / levels, -d / 2), (w / 2, y - 0.3, -d / 2), 0.06, 0.06, STEEL, collide=None,
             shadows=False, vis_range=120)
        if i < levels or top_plank:
            B(gg, w + 0.2, 0.1, d + 0.2, (0, y - 0.1, 0), WOOD, jit((1, 1, 1), 0.1), hung=True)
    return gg


def crane_pedestal(g, pos, h=9.0, cab=True):
    gg = g.group(pos)
    add(gg, mf.cylinder(1.9, h, 12), HULL, jit(YELLOW), "mesh", grad=0.8)
    add(gg, mf.cylinder(2.5, 0.5, 12).move(0, h, 0), STEEL, None, "mesh")
    if cab:
        B(gg, 5.0, 3.4, 5.4, (0, h + 0.5, 0.2), HULL, YELLOW, bevel=0.12, grad=0.85)
        B(gg, 2.0, 1.2, 0.14, (-1.2, h + 2.2, 2.92), GLASS, collide=None)
        B(gg, 1.6, 2.6, 2.2, (0, h + 3.9, -1.4), HULL, jit(YELLOW, 0.1))
    return gg


def build_slice(g, idx, door_x, window_z, pad_sign, crane=None):
    """One 26 m hold slice (local z -13..13), bulkhead at z = 0, door at x = door_x .. door_x + 4.8."""
    L = 13.0
    bottom(g, -L, L)
    side_shells(g, -L, L, window=(window_z, 4.0))
    for sx in (-1, 1):
        # hopper tank: recessed solid + sloped plate; topside tank likewise
        m = mf.extrude_xy([(sx * 14.5, 2.2), (sx * 21.4, 2.2), (sx * 21.4, 7.95)], 24.4)
        dark_caps(m); g.add(m, HOLD, collide="mesh")
        beam(g, (sx * 14.0, 2.07, 0), (sx * 21.4, 8.27, 0), 26.0, 0.3, HOLD, (0.8, 0.7, 0.64))
        m = mf.extrude_xy([(sx * 21.4, 17.35), (sx * 21.4, 23.7), (sx * 10.7, 23.7)], 24.4)
        dark_caps(m); g.add(m, HOLD, collide="mesh")
        beam(g, (sx * 21.4, 17.0, 0), (sx * 10.0, 23.52, 0), 26.0, 0.3, HULL, jit(pc("#b4bfaa"), 0.05))
        # side decks, gunwale rail, coamings with a grabbable flange
        B(g, 11.4, 0.3, 26, (sx * 15.7, 23.7, 0), HULL, jit(DGREEN), grad=0.94)
        deck_rail(g, sx * 21.75, -L, L, 24.35)
        for zs in (-1, 1):
            B(g, 0.45, 1.4, 9.0, (sx * 10.2, 24.0, zs * 8.5), HULL, jit(DGREEN, 0.1), grad=0.8)
            B(g, 0.9, 0.14, 9.0, (sx * 10.2, 25.4, zs * 8.5), RUST, bevel=0.04, collide=None)
        # side frames (ribs)
        for k in range(8):
            z = -11.4 + k * 3.25
            if abs(z) < 1.2:
                continue
            B(g, 0.28, 9.1, 0.22, (sx * 21.05, 7.9, z), HOLD, (0.78, 0.74, 0.7), collide=None, shadows=False)
    # cross deck + its coamings + upper stool
    B(g, 20.6, 0.3, 8.0, (0, 23.7, 0), HULL, jit(DGREEN), grad=0.94)
    for zs in (-1, 1):
        B(g, 20.0, 1.4, 0.45, (0, 24.0, zs * 4.2), HULL, jit(DGREEN, 0.1), grad=0.8)
        B(g, 20.0, 0.14, 0.9, (0, 25.4, zs * 4.2), RUST, bevel=0.04, collide=None)
    stool(g, -10, 10, [(-4, 23.7), (4, 23.7), (1.0, 20.5), (-1.0, 20.5)], mat=HULL, col=pc("#b4bfaa"))
    # transverse bulkhead: corrugated plate on a lower stool, torch-cut doorway
    d0, d1 = door_x, door_x + 4.8
    lower = [(-2.5, 2.2), (2.5, 2.2), (0.8, 4.7), (-0.8, 4.7)]
    stool(g, -14, d0, lower); stool(g, d1, 14, lower)
    corrugated(g, -21.4, -10, 2.2, 23.7); corrugated(g, 10, 21.4, 2.2, 23.7)
    corrugated(g, -10, d0, 2.2, 20.5); corrugated(g, d1, 10, 2.2, 20.5); corrugated(g, d0, d1, 8.4, 20.5)
    for x, e in ((d0 - 0.1, 1), (d1 + 0.1, -1)):                # charred jambs, a thin ember line on the kerf
        B(g, 0.32, 6.5, 1.9, (x, 2.2, 0), STEEL, (0.42, 0.38, 0.36))
        B(g, 0.05, 6.0, 0.16, (x + e * 0.185, 2.3, 0), TORCH, collide=None, shadows=False)
    B(g, 5.44, 0.32, 1.9, ((d0 + d1) / 2, 8.4, 0), STEEL, (0.42, 0.38, 0.36))
    B(g, 4.6, 0.05, 0.16, ((d0 + d1) / 2, 8.36, 0), TORCH, collide=None, shadows=False)
    # ladder platforms on both bulkhead faces (opposite the door) - the vertical route inside the hold
    px = -12.5 if door_x > 0 else 12.5
    for zs in (-1, 1):
        for i, y in enumerate((8.0, 14.0, 20.0)):
            x = px * zs + (1.6 if i % 2 else -1.6) * zs
            if abs(x) > 15.5:
                x = math.copysign(15.5, x)
            B(g, 3.4, 0.16, 2.2, (x, y - 0.16, zs * 1.95), TREAD, hung=True)
            B(g, 3.4, 0.5, 0.08, (x, y, zs * 3.0), HULL, YELLOW, collide=None, shadows=False)
            beam(g, (x, y - 0.2, zs * 3.0), (x, y - 2.0, zs * 0.9), 0.1, 0.1, STEEL, collide=None, shadows=False)
    # gangway ramps from the sand onto the tank top at both cut faces (bots can walk in)
    for zs, rx in ((1, -6.0), (-1, 6.0)):
        m = mf.wedge(3.2, 2.25, 6.5)
        if zs > 0:
            m.rotate(y=180)
        m.move(rx, -0.05, zs * (L + 3.25))
        add(g, m, TREAD, (0.9, 0.86, 0.8), "mesh")
    # hold pad: fires you up through the open hatch
    PADS.append((g.point((0.0, TT, pad_sign * 8.5)), 31.0))
    loot(g, (9.0 * pad_sign, TT + 0.05, -5.5 * pad_sign))          # clear of the loader, the heaps and the stool
    loot(g, (9.0, TT + 0.05, 6.0 * pad_sign))
    for sx in (-1, 1):                                             # deck caches at the winch-free end
        loot(g, (sx * 16.0, 24.05, -(9.0 if (idx + (sx > 0)) % 2 else -9.0)))
    # ore residue heaps in the hold corners
    for k, (x, z) in enumerate(((11.5, -pad_sign * 10.5), (-10.5, pad_sign * 3.8))):
        m = mf.rock(4.6 + k, seed=idx * 5 + k, detail=1, flatness=0.3).move(x, TT - 0.3, z)
        add(g, m, RUST, (0.62, 0.42, 0.34), "mesh", shadows=False)
    # a skid loader left where it last scraped ore
    bx, bz = -6.5 * pad_sign, -pad_sign * 6.0
    lg = g.group((bx, TT, bz), yaw=35 * pad_sign)
    B(lg, 1.9, 1.0, 2.7, (0, 0.35, 0), HULL, jit(YELLOW, 0.05), bevel=0.12)
    B(lg, 1.5, 1.25, 1.5, (0, 1.35, -0.4), HULL, DARK, bevel=0.1)
    B(lg, 1.2, 0.7, 0.1, (0, 1.75, 0.38), GLASS, collide=None)
    for sx in (-1, 1):
        B(lg, 0.42, 0.75, 3.0, (sx * 1.05, 0.0, 0), STEEL, bevel=0.15, collide=None)
        beam(lg, (sx * 0.8, 1.5, -0.9), (sx * 0.8, 0.5, 1.9), 0.16, 0.2, HULL, YELLOW, collide=None)
    B(lg, 2.3, 0.7, 0.8, (0, 0.05, 1.9), STEEL, bevel=0.1)
    # deck gear: walkway stripes, air-pipe heads, a mooring winch, pipe runs - cover and rhythm on the deck road
    for sx in (-1, 1):
        B(g, 0.2, 0.03, 26.0, (sx * 17.6, 24.0, 0), HULL, YELLOW, collide=None)
        for zz in (-9.0, 9.5):
            add(g, mf.cylinder(0.4, 1.9, 8).move(sx * 19.9, 24.0, zz * (1 if sx > 0 else -1)), HULL, jit(CREAM, 0.05), "mesh")
            add(g, mf.cylinder(0.68, 0.35, 8).move(sx * 19.9, 25.9, zz * (1 if sx > 0 else -1)), HULL, jit(RED, 0.08), None)
        add(g, mf.cylinder(0.17, 26.0, 6, caps=False).rotate(x=90).move(sx * 11.3, 24.15, -13.0), TRIM, pc("#3a6a8a"), "mesh")
        wz = (9.0 if (idx + (sx > 0)) % 2 else -9.0)
        B(g, 3.4, 0.35, 2.4, (sx * 14.6, 24.0, wz), STEEL, bevel=0.06)
        add(g, mf.cylinder(0.75, 2.2, 10).move(0, -1.1, 0).rotate(z=90).move(sx * 14.3, 25.2, wz), STEEL, None, "mesh")
        B(g, 1.0, 1.25, 1.3, (sx * 15.9, 24.35, wz), HULL, jit(DGREEN, 0.1), bevel=0.08)
    if crane == "jib-up":                                        # the last hatch cover is still on: a roofed half-hold
        B(g, 21.3, 0.8, 9.3, (0, 25.5, 8.65), HULL, jit(RED, 0.06), bevel=0.12, grad=0.9)
        B(g, 2.4, 0.3, 0.5, (0, 24.9, 8.6), LAMP, collide=None)
        s.light(g.point((0, 23.5, 8.6)), "#ffd28a", intensity=3.0, range=18)
    if crane == "stump":
        crane_pedestal(g, (0, 24.0, 0), h=3.5, cab=False)
    elif crane:
        crane_pedestal(g, (0, 24.0, 0))


PADS = []
# Round 2: five slices and wider cuts. Cut widths, south to north: 28, 30, 32, 40 (the Middle Cut), 30, 28 m.
SLICES = [  # (x, z, yaw, roll, y0, door_x, window_z, pad_sign, crane)
    (1.5, -147.0, 3.0, 3.5, -1.3, 4.8, -5.0, 1, "stump"),
    (-2.0, -91.0, -3.0, 0.0, -0.2, -9.6, 5.0, -1, None),
    (2.0, -33.0, -4.0, 0.0, -0.05, 4.8, -5.0, 1, None),
    (-2.0, 33.0, 4.0, 0.0, 0.1, -9.6, 5.0, -1, "jib-bridge"),
    (1.5, 89.0, -3.0, 0.0, 0.35, 4.8, -5.0, -1, "jib-up"),
]
STERN_Z, STERN_Y = -188.0, -1.3
BOW_Z, BOW_Y = 130.0, 0.0

# ----------------------------------------------------------------------------------------------- layout tables
# Everything that owns ground is declared here first, so terrain, colouring, scatter and markers all read the
# same footprints (LESSONS L5). West and east are authored separately; only the coaster distance is mirrored.
SEAWALL_Z = 197.0
COASTER_X = 196.0
PROF_Z = [-300, -250, -205, -186, -120, 60, 150, 188, 196, 200, 270]
PROF_Y = [-1.2, -0.95, -0.6, -0.05, 0.0, 0.4, 1.0, 1.6, 2.3, 5.0, 5.0]


def prof(z):
    return np.interp(z, PROF_Z, PROF_Y)


# named compounds: name -> (cx, cz, half-x, half-z) of the concrete work pad
POI = {
    "gantry": (-128, 128, 30, 19), "funnel": (-112, 44, 26, 18), "tanks": (-150, -74, 24, 21),
    "trawler": (-104, -152, 24, 13),
    "hall": (124, 134, 25, 16), "boilers": (106, 40, 25, 17), "racks": (146, -80, 26, 22),
    "jetty": (96, -160, 8, 26),
}
PADDED = ("gantry", "funnel", "tanks", "hall", "boilers", "racks")          # compounds that stand on a slab
ROADS = [  # gravel haul roads, 9 m wide
    [(-96, 190), (-90, 150), (-72, 96), (-52, 44), (-46, 0), (-50, -60), (-58, -120), (-66, -168)],
    [(-52, 44), (-84, 40)], [(-46, 0), (-110, -6), (-176, -22)], [(-58, -120), (-80, -134)],
    [(96, 190), (86, 150), (62, 112), (44, 60), (42, 0), (52, -52), (68, -112), (92, -150)],
    [(62, 112), (98, 122)], [(42, 0), (104, -14), (176, -22)], [(52, -52), (118, -74)],
    [(-46, 0), (-20, -3), (20, 3), (42, 0)],
]
BERMS = [  # (path, height, half-width): bulldozed sand ridges - free cover that breaks the long N-S lanes
    ([(-72, 152), (-60, 120), (-66, 86)], 2.6, 7.0), ([(-192, 98), (-162, 86), (-136, 92)], 2.2, 6.5),
    ([(-84, 10), (-74, -22), (-88, -46)], 2.4, 6.5), ([(-132, -114), (-102, -106), (-78, -116)], 2.8, 7.0),
    ([(-204, -122), (-180, -142), (-172, -178)], 2.0, 6.5), ([(-222, 60), (-208, 86), (-214, 122)], 2.4, 6.5),
    ([(-66, -182), (-46, -204)], 1.3, 6.0), ([(-168, 176), (-140, 168), (-118, 176)], 1.35, 5.0),
    ([(64, 178), (86, 162), (112, 170)], 2.4, 6.5), ([(72, 94), (62, 64), (72, 36)], 2.8, 7.0),
    ([(152, 86), (178, 72), (206, 80)], 2.2, 6.5), ([(122, -22), (140, -38), (162, -30)], 1.35, 5.0),
    ([(84, -58), (98, -86), (88, -114)], 2.6, 7.0), ([(180, -130), (198, -152), (190, -188)], 2.2, 6.5),
    ([(214, 130), (223, 102), (212, 72)], 2.4, 6.5), ([(54, -180), (72, -200), (66, -224)], 1.3, 6.0),
    ([(150, 18), (168, 30), (160, 52)], 1.35, 5.0),
    ([(-150, -200), (-128, -212), (-104, -204)], 1.3, 6.0), ([(120, -212), (146, -224)], 1.3, 6.0),
]
CREEKS = [  # tidal creeks (bed at -0.72, the sea stands in them): each coaster was floated up one
    ([(-182, -252), (-172, -196), (-188, -142), (-204, -98), (-206, -56)], 13.0),
    ([(150, -252), (162, -204), (188, -164), (204, -112), (198, -60)], 12.0),
    ([(162, -204), (150, -170), (128, -150)], 9.0),
]
LAGOONS = [(-170, 64, 13.0), (132, -148, 12.0)]
SHEDS = {1: [(-206, 176, 122), (-216, -168, 75)], 2: [(206, 176, 243), (216, -168, 321)]}   # TDM muster sheds (x, z, door yaw)
FFA_PTS = [  # >= 82 m apart by construction: no pair falls inside the 80 m line-of-sight test
    (-46, -170, 90), (-46, -88, 90), (-46, -6, 90), (-46, 76, 90), (-46, 158, 90),
    (-136, -184, 90), (-136, -104, 79), (-136, -22, 90), (-136, 80, 90), (-136, 162, 90),
    (-218, 148, 110), (-216, 44, 90), (-222, -38, 80),
    (46, -150, 270), (46, -68, 270), (46, 14, 270), (46, 96, 270), (46, 178, 270),
    (130, -122, 270), (130, -40, 270), (130, 78, 270), (130, 166, 270),
    (218, 150, 250), (220, 48, 270), (222, -44, 280),
]
HEAL_PTS = [(-78, -44), (-176, 104), (-150, -128), (70, 20), (170, 118), (118, -116)]
YARD_PADS = [(-92, -74), (-178, 128), (88, 82), (178, -104)]
FLATS = [(-150, 6, 15), (-176, -116, 13), (158, 96, 15), (176, -52, 13), (-60, -136, 10), (64, 150, 10)]   # build-fight flats, kept empty

HULL_RECTS = [(x, z, 22.0, 13.0) for (x, z, *_r) in SLICES] + [(0, STERN_Z - 24, 21.5, 24.0), (0, BOW_Z + 18, 20.0, 19.0),
                                                                (-COASTER_X, 0, 9.0, 36.0), (COASTER_X, 0, 9.0, 36.0)]
for _x, _z, _hw, _hl in HULL_RECTS:
    reg_rect(_x, _z, _hw, _hl, 4.0)
for _n, (_x, _z, _hw, _hl) in POI.items():
    reg_rect(_x, _z, _hw, _hl, 3.0)
reg(-92, 76, 9.0); reg(74, -96, 9.0)                           # the two crawler cranes
for _path in ROADS:
    for _a, _b in zip(_path[:-1], _path[1:]):
        for _k in np.linspace(0, 1, max(2, int(math.hypot(_b[0] - _a[0], _b[1] - _a[1]) / 6))):
            reg(_a[0] + (_b[0] - _a[0]) * _k, _a[1] + (_b[1] - _a[1]) * _k, 5.5)
for _rows in SHEDS.values():
    for _x, _z, _yw in _rows:
        reg(_x, _z, 13.0)
for _x, _z, _yw in FFA_PTS:                                    # spawn + the cone it looks down
    reg(_x, _z, 5.0); reg(_x + 5.0 * math.sin(math.radians(_yw)), _z + 5.0 * math.cos(math.radians(_yw)), 6.0)
for _x, _z in HEAL_PTS + YARD_PADS:
    reg(_x, _z, 5.0)
for _x, _z, _r in FLATS:
    reg(_x, _z, _r)

def _dense(path, step=4.0):
    out = []
    for a, b in zip(path[:-1], path[1:]):
        n = max(1, int(math.hypot(b[0] - a[0], b[1] - a[1]) / step))
        out += [(a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n) for k in range(n + 1)]
    return out


for _p, _h, _w in BERMS:
    BREG += _dense(_p)
_r = np.random.default_rng(5)
for _side, _target in ((-1, 23), (1, 23)):                     # sand bunds round the work plots: free cover
    _made = 0
    for _ in range(6000):
        if _made >= _target:
            break
        _x0, _z0 = _side * _r.uniform(36, BX - 16), _r.uniform(BZ0 + 34, SEAWALL_Z - 24)
        _ang, _L = _r.uniform(0, math.pi), _r.uniform(34, 60)
        _pts = [(_x0 + math.sin(_ang) * _L * (k / 3 - 0.5) + _r.uniform(-4, 4),
                 _z0 + math.cos(_ang) * _L * (k / 3 - 0.5) + _r.uniform(-4, 4)) for k in range(4)]
        _d = _dense(_pts)
        if all(free(px, pz, 8.5) and 32 < abs(px) < BX - 12 and off_berm(px, pz, 21.0) for px, pz in _d):
            BERMS.append((_pts, float(_r.uniform(2.1, 3.0)), 6.5)); BREG += _d; _made += 1

# ----------------------------------------------------------------------------------------------- terrain
TW = 290.0                                                        # terrain half-width
t = mf.Terrain(size=(2 * TW, 560), res=3.5, center=(0, -16))
t.add(lambda X, Z: prof(Z))
beach = lambda X, Z: (np.clip((SEAWALL_Z - 4 - Z) / 12.0, 0, 1) * np.clip((TW - np.abs(X)) / 30.0, 0, 1))
t.fbm(amp=0.38, scale=70, seed=11, mask=beach)
t.fbm(amp=0.10, scale=17, seed=12, mask=beach)
for path, hgt, hw in BERMS:
    d = t._path_dist(path)[0]
    t.h += hgt * np.clip(1 - (d / hw) ** 2, 0, 1) ** 1.3
for path in ROADS:
    t.road(path, width=9.0, falloff=5.0, smooth_m=24.0)
for n in PADDED:
    cx, cz, hw, hl = POI[n]
    t.flatten_rect(cx - hw, cz - hl, cx + hw, cz + hl, height=float(prof(cz)) + 0.05, falloff=5.0)
for _rows in SHEDS.values():
    for _x, _z, _yw in _rows:
        t.flatten((_x, _z), 12.0, height=float(prof(_z)) + 0.05, falloff=5.0)
for _x, _z in HEAL_PTS + YARD_PADS:
    t.flatten((_x, _z), 3.5, falloff=3.0)
t.flatten_rect(-COASTER_X - 12, -40, -COASTER_X + 12, 40, height=0.2, falloff=6.0)
t.flatten_rect(COASTER_X - 12, -40, COASTER_X + 12, 40, height=0.2, falloff=6.0)
for path, w in CREEKS:
    d = t._path_dist(path)[0]
    k = np.clip(1 - (d / w) ** 2, 0, 1) ** 0.8
    t.h = t.h * (1 - k) + np.minimum(t.h, -0.72) * k
for lx_, lz_, lr_ in LAGOONS:
    d = np.hypot(t.X - lx_, t.Z - lz_)
    k = np.clip(1 - (d / lr_) ** 2, 0, 1) ** 0.8
    t.h = t.h * (1 - k) + np.minimum(t.h, -0.72) * k
# the listing slice digs into the sand: drop the terrain under it
sx_, sz_, syaw = SLICES[0][0], SLICES[0][1], math.radians(SLICES[0][2])
lx = (t.X - sx_) * math.cos(syaw) - (t.Z - sz_) * math.sin(syaw)
lz = (t.X - sx_) * math.sin(syaw) + (t.Z - sz_) * math.cos(syaw)
t.h[(np.abs(lx) < 17.5) & (np.abs(lz) < 8.5)] = -3.2
POOLS = []


def sand_colors(X, H, Z, N):
    n1 = mf.noise.fbm2(X / 55.0, Z / 55.0, 4, seed=21)
    n2 = mf.noise.fbm2(X / 13.0, Z / 13.0, 3, seed=22)
    v = 0.86 + 0.42 * n1 + 0.14 * n2
    base = prof(Z)
    wet = np.clip((base + 0.12 - H) / 0.5, 0, 1)                         # hollows are wet
    wet = np.maximum(wet, np.clip((-160 - Z) / 34.0, 0, 1) * 0.75)       # so is the foreshore
    dry = np.clip((Z - 120) / 60.0, 0, 1)
    col = np.stack([v, v, v], -1) * (1 - 0.42 * wet[..., None]) * np.array([1.0, 0.985, 0.96])
    col = col * (1 + dry[..., None] * np.array([0.10, 0.08, 0.04]))
    mud = np.clip((base - 0.3 - H) / 0.35, 0, 1) * np.clip((Z + 210) / 20.0, 0, 1)   # creek beds: dark silt
    col = col * (1 - mud[..., None] * np.array([0.62, 0.22, 0.18]))
    crest = np.clip((H - base - 0.7) / 1.2, 0, 1)                        # berm crests dry out paler
    col = col * (1 + crest[..., None] * np.array([0.14, 0.12, 0.08]))
    stain = np.zeros_like(X)
    for cx, cz, hw, hl in HULL_RECTS:                                   # rust-stained, shaded sand round the hulls
        dx = np.maximum(np.abs(X - cx) - hw, 0); dz = np.maximum(np.abs(Z - cz) - hl, 0)
        stain = np.maximum(stain, np.clip(1 - np.hypot(dx, dz) / 9.0, 0, 1))
    col = col * (1 - stain[..., None] * np.array([0.10, 0.34, 0.30]) * (0.6 + 0.4 * (n2[..., None] + 0.5)))
    shade = np.zeros_like(X)
    for cx, cz, hw, hl in POI.values():                                 # trampled, oil-dark sand round each compound
        dx = np.maximum(np.abs(X - cx) - hw, 0); dz = np.maximum(np.abs(Z - cz) - hl, 0)
        shade = np.maximum(shade, np.clip(1 - np.hypot(dx, dz) / 8.0, 0, 1))
    col = col * (1 - shade[..., None] * np.array([0.30, 0.26, 0.16]))
    return np.clip(col, 0.3, 1.15)


_n0 = len(s.items); s.add_terrain(t, SAND, collision_lod=1, lod=1, shadows=False, skirt=False, ao=True, colors=sand_colors)
for _it in s.items[_n0:]:                                         # the sand you stand on is untouched, the sand you see has a third of the triangles
    if _it.visible and _it.collide:
        _it.collider = _it.collider or _it.mesh.copy()
    _it.visible = False
_g, _c = ck.terrain_meshes(ck.pad_grid(t), 0.050, 1.0, lambda X, Z: 1 - smooth(0, 20, np.maximum(np.abs(X) - BX, np.maximum(BZ0 - Z, Z - BZ1))), 89.0, sand_colors, 0, 0.13)
s.add(mf.concat([m for m in (_g, _c) if m.nt]), SAND, collide=None, shadows=False); print("  ground %d triangles" % (_g.nt + _c.nt))
gy = lambda x, z: float(t.height_at(x, z))


def dry(x, z, r=2.2):
    """True when a cache ring at (x, z) stays clear of the water plane (-0.30)."""
    return min(gy(x + r * math.cos(a), z + r * math.sin(a)) for a in np.arange(0, 6.28, 0.785)) > -0.12 and gy(x, z) > -0.12


def gloot(x, z, pad=2.4):
    """Ground cache: only on dry, unclaimed sand (LESSONS M1)."""
    ring = [gy(x + 2.2 * math.cos(a), z + 2.2 * math.sin(a)) for a in np.arange(0, 6.28, 0.785)] + [gy(x, z)]
    if dry(x, z) and free(x, z, pad) and abs(x) < BX - 4 and BZ0 + 4 < z < BZ1 - 4 and max(ring) - min(ring) < 0.22:
        LOOT.append((x, max(ring) + 0.06, z)); reg(x, z, pad)
        return True
    return False


def ribbon(path, width, mat, col=(1, 1, 1), step=6.0, crown=0.09, skip_hulls=False):
    """A strip laid on the terrain (crowned centre, buried edges): gravel roads, drag marks."""
    pts = [np.array(p, float) for p in path]
    samples = []
    for a, b in zip(pts[:-1], pts[1:]):
        n = max(1, int(np.linalg.norm(b - a) / step))
        samples += [a + (b - a) * k / n for k in range(n)]
    samples.append(pts[-1])
    offs = ((-0.5, -0.05), (-0.4, crown * 0.8), (0.0, crown), (0.4, crown * 0.8), (0.5, -0.05))
    P, I, run = [], [], 0
    for i, c in enumerate(samples):
        d = samples[min(i + 1, len(samples) - 1)] - samples[max(i - 1, 0)]
        d = d / max(np.linalg.norm(d), 1e-9)
        nrm = np.array([d[1], -d[0]]) * width
        if skip_hulls and (gy(c[0], c[1]) < -0.12 or any(abs(c[0] - cx) < hw + 1.2 and abs(c[1] - cz) < hl + 1.2
                                                         for cx, cz, hw, hl in HULL_RECTS)):
            run = 0                                                # no marks under a hull or under water
            continue
        for f, lift in offs:
            q = c + nrm * f
            P.append((q[0], gy(q[0], q[1]) + lift, q[1]))
        if run:
            k = len(P) - 10
            for j in range(4):
                I += [(k + j, k + 5 + j, k + 6 + j), (k + j, k + 6 + j, k + 1 + j)]
        run += 1
    if not I:
        return
    m = mf.Mesh(np.array(P, float), np.array(I), N=np.repeat([[0, 1.0, 0]], len(P), 0),
                UV=np.array([(p[0], p[2]) for p in P], float))
    if m.face_normals()[:, 1].mean() < 0:
        m.flip()
    m.set_color(col)
    s.add(m, mat, collide=None, shadows=False)


for i, path in enumerate(ROADS):
    ribbon(path, 9.0, GRAVEL, col=(0.96, 0.95, 0.93) if i % 2 else (1.0, 0.99, 0.97))
# Gravel pressed into the sand on the Tank Farm's loading approach. Two darker wheel beds
# connect the foreground to the crossing without adding a step or obstructing the start.
tank_lead = [(-143, -109), (-132, -104), (-114, -98), (-100, -94), (-87, -94), (-79, -98)]
ribbon(tank_lead, 7.8, GRAVEL, col=(1.05, 1.03, 1.0), step=2, crown=0.07)
for track in (-1.35, 1.35):
    ribbon([(x, z + track) for x, z in tank_lead], 0.48, GRAVEL,
           col=(0.64, 0.66, 0.67), step=2, crown=0.10)
for xk in (-7.5, 7.5):                                             # the furrows the keel ploughed up the beach
    ribbon([(xk, 186), (xk * 1.05, 120), (xk * 0.95, 20), (xk, -100), (xk, -186)], 1.8, SAND, col=(0.58, 0.55, 0.52),
           step=3.0, crown=0.07, skip_hulls=True)

_r = np.random.default_rng(9)                                      # truck and drag tracks: ground features on the open flats
for _i in range(7):
    _a = (_r.choice([-1, 1]) * _r.uniform(34, BX - 14), _r.uniform(BZ0 + 70, SEAWALL_Z - 16))
    _ang = _r.uniform(0, 2 * math.pi); _L = _r.uniform(50, 110)
    _b = (float(np.clip(_a[0] + _L * math.sin(_ang), -BX + 12, BX - 12)), float(np.clip(_a[1] + _L * math.cos(_ang), BZ0 + 70, SEAWALL_Z - 14)))
    if _a[0] * _b[0] < 0:
        continue
    _m = ((_a[0] + _b[0]) / 2 + _r.uniform(-9, 9), (_a[1] + _b[1]) / 2 + _r.uniform(-9, 9))
    _n = np.array([_b[1] - _a[1], _a[0] - _b[0]]); _n = _n / max(np.linalg.norm(_n), 1e-6) * 1.15
    for _e in (-1, 1):
        ribbon([(p[0] + _e * _n[0], p[1] + _e * _n[1]) for p in (_a, _m, _b)], 0.8, SAND, col=(0.66, 0.63, 0.6), step=5.5,
               crown=0.06, skip_hulls=True)

# far ground beyond the terrain (east/west beach, yard behind the sheds) and the sea
for sx in (-1, 1):
    zs = [-300, -250, -205, -186, -120, 60, 150, 188, 196, 200, 264]
    P, I = [], []
    for i, z in enumerate(zs):
        P += [(sx * (TW - 2), prof(z) - 0.04, z), (sx * 2400, prof(z) - 0.04, z)]
    for i in range(len(zs) - 1):
        a = 2 * i
        I += [(a, a + 2, a + 3), (a, a + 3, a + 1)] if sx > 0 else [(a, a + 3, a + 2), (a, a + 1, a + 3)]
    m = mf.Mesh(np.array(P, float), np.array(I), N=np.repeat([[0, 1.0, 0]], len(P), 0),
                UV=np.array([(p[0], p[2]) for p in P], float))
    m.set_color((0.88, 0.86, 0.82))
    s.add(m, SAND, collide=None, shadows=False)
# Soft dune shapes behind the working apron ground the horizon in the overhead views.
# They are scenery beyond the back fence.
backshore = mf.plane(2600, 1240, 27).move(0, 4.94, 876)
x, z = backshore.P[:, 0], backshore.P[:, 2]
fade = np.clip((z - 262) / 95, 0, 1)
dune = mf.noise.fbm2(x / 310, z / 97, 3, seed=41)
backshore.P[:, 1] += fade * (11 + dune * 18)
backshore.recompute_normals(smooth=True)
shade = fade * np.clip(0.42 + dune * 0.75, 0, 0.86)
backshore.C[:, :3] = np.stack([0.89 - 0.27 * shade, 0.87 - 0.16 * shade, 0.83 - 0.27 * shade], axis=1)
s.add(backshore, HILL, collide=None, shadows=False)
s.add(mf.plane(4800, 1300, 1).move(0, 4.88, 262 + 650), SAND, collide=None, shadows=False)
s.add(mf.plane(6400, 2700, 2).move(0, -0.312, 262 - 1350), WATER, collide=None, shadows=False)

# ----------------------------------------------------------------------------------------------- hold slices
SLICE_G = []
for i, (x, z, yaw, roll, y0, door_x, window_z, pad_sign, crane) in enumerate(SLICES):
    g = s.group((x, y0, z), yaw=yaw, roll=roll)
    SLICE_G.append(g)
    build_slice(g, i, door_x, window_z, pad_sign, crane)
    # scaffold towers up to the letterbox windows, both sides
    for sx in (-1, 1):
        wp_ = g.point((sx * 23.6, 0.0, window_z))
        base = (gy(wp_[0], wp_[2]) - 0.15 - y0) if roll == 0 else 1.2
        sc = scaffold(g, (sx * 23.6, base, window_z), 2.6, 6.0, 13.3 - base, 4)

# the felled deck crane: jib from slice 4's crane across the 40 m Middle Cut onto slice 3's east side deck
g3, g2 = SLICE_G[3], SLICE_G[2]
root = np.array(g3.point((0.0, 35.4, -3.0))); tip = np.array(g2.point((14.5, 25.0, 11.0)))
beam(s, root, tip, 2.3, 1.7, HULL, YELLOW, grad=0.9, hung=True)
for k in range(1, 14):
    p = root + (tip - root) * k / 14.0
    B(s, 2.5, 0.12, 0.3, (p[0], p[1] + 0.85, p[2]), TRIM, DARK, collide=None, shadows=False, hung=True, yaw=math.degrees(math.atan2(tip[0] - root[0], tip[2] - root[2])))
hook = tip + (tip - root) / np.linalg.norm(tip - root) * 1.0
B(s, 1.2, 1.6, 1.0, (hook[0], hook[1] - 0.6, hook[2]), HULL, DARK, bevel=0.1, hung=True)
# slice 5: jib still raised - a yellow diagonal on the skyline
g4 = SLICE_G[4]
beam(g4, (0, 35.4, 2.5), (0, 35.4 + 21.5, 2.5 + 18.0), 2.0, 1.5, HULL, YELLOW, grad=0.9, hung=True)
beam(g4, (0, 38.2, -1.0), (0, 35.4 + 21.5, 2.5 + 18.0), 0.12, 0.12, STEEL, collide=None, hung=True)
beam(g4, (0, 35.4 + 21.0, 2.5 + 17.6), (0, 35.4 + 9.0, 2.5 + 17.6), 0.1, 0.1, STEEL, collide=None, hung=True)
B(g4, 1.0, 1.4, 1.0, (0, 35.4 + 7.6, 2.5 + 17.6), HULL, DARK, bevel=0.1, hung=True)


def stair_tower(g, zs, levels, x_lo=5.0, x_hi=12.0):
    """Zig-zag steel stairs in front of a cut face (zs = +1: the face looks toward +z). levels = deck heights.
    Round 2: the first flight starts on a footing at the real sand height (LESSONS G1)."""
    wp_ = g.point((x_hi, 0.0, zs * 1.9))
    ground = gy(wp_[0], wp_[2]) - wp_[1]
    levels = (ground - 0.2,) + tuple(levels)
    B(g, 4.2, 0.5, 4.2, (x_hi + 0.2, ground - 0.42, zs * 1.9), CONC, bevel=0.05)
    for i in range(len(levels) - 1):
        y0, y1 = levels[i], levels[i + 1]
        lane = 1.1 if i % 2 == 0 else 2.7
        m = mf.stairs(1.5, y1 - y0, x_hi - x_lo, solid=False)
        m.rotate(y=-90 if i % 2 == 0 else 90)                      # even flights rise toward -x
        m.move((x_lo + x_hi) / 2, y0, zs * lane)
        add(g, m, TREAD, (0.95, 0.9, 0.85), "mesh")
        lx0 = x_lo - 3.0 if i % 2 == 0 else x_hi
        B(g, 3.0, 0.2, 3.7, (lx0 + 1.5, y1 - 0.2, zs * 1.85), TREAD)
        B(g, 0.14, y1 - 0.2, 0.14, (lx0 + (0.2 if i % 2 == 0 else 2.8), 0, zs * 3.55), STEEL, collide=None)
        B(g, 3.0, 1.0, 0.07, (lx0 + 1.5, y1, zs * 3.66), HULL, YELLOW, collide=None, shadows=False)


# ----------------------------------------------------------------------------------------------- THE TOWER (stern)
def build_stern():
    g = s.group((0, STERN_Y, STERN_Z))
    # parallel body z -14..0: open engine room on the cut face
    bottom(g, -14, 0, inset0=0.0, inset1=0.8)
    ER = pc("#9aa392")                                             # pale engine-room paint keeps the shade readable
    side_shells(g, -14, 0, liner_col=ER, liner=(2.2, 23.7))
    B(g, 42.8, 21.45, 0.4, (0, 2.2, -14.2), HULL, ER, grad=0.8)
    B(g, 42.8, 0.3, 14.0, (0, 23.7, -7.0), HULL, jit(DGREEN))
    levels = (2.2, 8.0, 13.6, 19.0, 24.0)
    for y in levels[1:4]:
        for sx in (-1, 1):
            B(g, 15.4, 0.25, 14.0, (sx * 13.7, y - 0.25, -7.0), TREAD, grad=0.85)
            B(g, 0.08, 1.0, 10.0, (sx * 6.05, y, -7.0), HULL, YELLOW, collide=None, shadows=False)
            B(g, 0.3, y - 2.2 if y < 9 else 5.3, 0.3, (sx * 6.3, 2.2 if y < 9 else y - 5.55, -11.8), STEEL, collide=None)
        B(g, 12.0, 0.25, 2.0, (0, y - 0.25, -1.0), TREAD)
        B(g, 12.0, 0.25, 2.0, (0, y - 0.25, -13.0), TREAD)
        loot(g, (15.0 if y != 13.6 else -15.0, y + 0.05, -8.0))
    # the main engine in the well
    B(g, 6.4, 2.2, 10.6, (0, 2.2, -7.0), STEEL, bevel=0.15)
    B(g, 5.0, 7.0, 10.0, (0, 4.4, -7.0), HULL, EGREEN, bevel=0.12, grad=0.7)
    B(g, 4.2, 3.4, 9.6, (0, 11.4, -7.0), HULL, jit(EGREEN, 0.1), bevel=0.1)
    for k in range(5):
        add(g, mf.cylinder(0.85, 1.5, 10).move(0, 14.8, -10.6 + k * 1.8), STEEL, None, "mesh")
    add(g, mf.cylinder(0.7, 9.6, 10).rotate(x=90).move(2.9, 14.2, -11.8), RUST, None, "mesh")
    add(g, mf.cylinder(1.0, 2.2, 10).rotate(x=90).move(2.9, 15.0, -2.6), STEEL, None, "mesh")
    for y, x in ((7.2, -14.0), (12.8, 12.0), (18.2, -10.0)):      # work lamps: emissive + pooled light
        B(g, 1.6, 0.14, 0.5, (x, y, -6.0), LAMP, collide=None, shadows=False)
        s.light(g.point((x, y - 0.5, -6.0)), "#ffd28a", intensity=3.0, range=16)
    for k, (x, y, col) in enumerate(((-19.5, 2.2, ORANGE), (19.6, 8.0, ORANGE), (-19.4, 13.6, pc("#3a6a8a")), (9.0, 19.0, ORANGE))):
        B(g, 1.6, 2.2 + 0.4 * (k % 2), 1.4, (x, y, -12.2), HULL, col, bevel=0.1)          # pump and locker boxes
    stair_tower(g, 1, levels)
    add(g, mf.wedge(3.4, 2.3, 6.0).rotate(y=180).move(-9.0, -0.1, 3.0), TREAD, (0.9, 0.86, 0.8), "mesh")
    loot(g, (-10.0, 2.25, -3.0)); loot(g, (0.0, 24.05, -6.0))
    # the run: tapered hull skin from the parallel body to the transom
    st = [(-14.0, FULL), (-22.0, [(17.0, 0.0), (21.2, 2.2), (22, 8.5), (22, 16), (22, 24)]),
          (-31.0, [(7.0, 0.0), (15.0, 3.2), (20.0, 9.5), (21.6, 16.5), (21.8, 24)]),
          (-40.5, [(1.0, 0.6), (2.0, 6.5), (11.0, 12.6), (18.5, 17.2), (20.6, 24)]),
          (-41.6, [(0.6, 11.4), (4.0, 12.0), (12.0, 13.6), (18.4, 17.4), (20.5, 24)]),
          (-48.5, [(0.5, 13.6), (6.0, 14.2), (13.0, 15.4), (17.4, 18.2), (18.8, 24)])]
    hull_loft(g, st, [(-1, 13.0, 7, TEAL, 1.5), (13.0, 13.6, 2, CREAM, 1), (13.6, 24.0, 4, RED, 1)], cap_last=RED, mat=SHELL)
    # Inset the narrow deck edge from the shell cap to keep the two faces apart.
    m = mf.prism(deck_poly(st, inset=0.06), 0.3, y0=23.7)
    m.set_color(jit(DGREEN)); g.add(m, DECK, collide="mesh", shadows=False)
    bulwark(g, st, 24.0, 1.15, CREAM, close_last=True)
    # accommodation block: stepped cream tower, the palest and tallest thing on the map
    B(g, 30, 12.0, 14, (0, 24, -27), HULL, WHITE, bevel=0.15, grad=0.86)
    B(g, 26, 3.0, 12, (0, 36, -27.5), HULL, jit(WHITE, 0.03), bevel=0.12)
    B(g, 18, 3.0, 9, (0, 39, -27.5), HULL, WHITE, bevel=0.12)
    for y in (27.0, 30.0, 33.0, 36.0):                            # deck overhangs = balconies / climbing lips
        B(g, 32.4 if y < 36 else 30.4, 0.18, 16.4 if y < 36 else 15.0, (0, y - 0.18 if y < 36 else y - 0.14, -27), HULL, jit(CREAM, 0.04), hung=True)
    B(g, 42.0, 0.25, 5.0, (0, 38.79, -23.4), HULL, jit(CREAM, 0.04))          # bridge wings
    for sx in (-1, 1):
        B(g, 12.0, 1.15, 0.2, (sx * 15.0, 39.0, -21.0), HULL, WHITE)
        B(g, 0.2, 1.15, 5.0, (sx * 20.9, 39.0, -23.4), HULL, WHITE)
        B(g, 12.0, 1.15, 0.2, (sx * 15.0, 39.0, -25.8), HULL, WHITE)
        beam(g, (sx * 20.5, 38.6, -23.4), (sx * 15.2, 34.0, -23.4), 0.25, 0.25, HULL, CREAM, hung=True)
        loot(g, (sx * 17.0, 39.05, -23.4))
    for y in (24.9, 27.9, 30.9, 33.9):                            # window bands
        B(g, 26.0, 1.2, 0.16, (0, y, -19.94), GLASS, collide=None)
        B(g, 26.0, 1.2, 0.16, (0, y, -34.06), GLASS, collide=None)
        for sx in (-1, 1):
            B(g, 0.16, 1.2, 9.6, (sx * 15.06, y, -27), GLASS, collide=None)
    B(g, 16.0, 1.5, 0.16, (0, 39.9, -22.94), GLASS, collide=None)
    for sx in (-1, 1):
        B(g, 0.16, 1.5, 6.0, (sx * 9.06, 39.9, -26.5), GLASS, collide=None)
    B(g, 19.0, 0.25, 10.0, (0, 42.0, -27.5), HULL, jit(CREAM, 0.04))
    # mast, radar, funnel, free-fall lifeboat
    add(g, mf.cylinder(0.35, 9.5, 8, r_top=0.2).move(0, 42.2, -27.5), HULL, WHITE, "mesh")
    B(g, 6.0, 0.25, 0.5, (0, 48.5, -27.5), HULL, WHITE, hung=True)
    B(g, 3.2, 0.4, 0.5, (0, 50.6, -27.5), HULL, WHITE, hung=True)
    B(g, 0.5, 0.3, 0.5, (0, 51.7, -27.5), LAMP, collide=None)
    B(g, 9.0, 7.0, 7.5, (0, 24, -39.5), HULL, WHITE, bevel=0.15, grad=0.86)
    f = mf.cylinder(3.0, 12.5, 14).scale(1.0, 1.0, 1.35).move(0, 31, -39.5)
    f.set_color(RED)
    g.add(f, HULL, collide="mesh")
    add(g, mf.cylinder(3.08, 2.4, 14).scale(1.0, 1.0, 1.35).move(0, 38.6, -39.5), HULL, TEAL, None)
    add(g, mf.cylinder(3.1, 0.5, 14).scale(1.0, 1.0, 1.35).move(0, 43.2, -39.5), HULL, DARK, None)
    lb = mf.capsule(1.4, 7.0, 10).rotate(x=62).move(0, 26.4, -49.8)
    add(g, lb, HULL, ORANGE, "mesh")
    for sx in (-1, 1):
        beam(g, (sx * 1.3, 28.6, -43.6), (sx * 1.3, 24.6, -51.0), 0.3, 0.4, HULL, CREAM, hung=True)
        beam(g, (sx * 1.3, 24.0, -47.9), (sx * 1.3, 26.2, -47.9), 0.25, 0.25, HULL, CREAM)
        beam(g, (sx * 1.3, 24.0, -44.4), (sx * 1.3, 28.0, -44.4), 0.25, 0.25, HULL, CREAM)
    loot(g, (0.0, 42.3, -24.5)); loot(g, (10.0, 24.05, -17.0)); loot(g, (-12.0, 24.05, -43.0))
    # propeller, shaft, rudder - high and dry behind the sternpost
    add(g, mf.cylinder(0.75, 3.4, 10).rotate(x=90).move(0, 4.6, -43.9), BRONZE, None, "mesh")
    add(g, mf.cone(0.75, 1.4, 10).rotate(x=-90).move(0, 4.6, -43.9), BRONZE, None, "mesh")
    for k in range(4):
        bl = mf.icosphere(1.0, 2).scale(1.55, 2.25, 0.2).rotate(y=24).move(0, 2.55, 0).rotate(z=k * 90 + 20)
        bl.move(0, 4.6, -43.2)
        bl.gradient((0.8, 0.8, 0.78), (1.05, 1.03, 1.0))
        add(g, bl, BRONZE, None, "mesh")
    B(g, 0.9, 12.6, 4.2, (0, 0.5, -47.6), HULL, TEAL, bevel=0.2, grad=0.65)
    return g


# ----------------------------------------------------------------------------------------------- THE PROW (bow)
def build_bow():
    g = s.group((0, BOW_Y, BOW_Z))
    FC = 27.2
    bottom(g, 0, 9, inset0=0.8, inset1=0.0)
    side_shells(g, 0, 9, liner=(2.2, 23.7))
    B(g, 42.8, 21.8, 0.4, (0, 2.2, 9.2), HOLD, grad=0.75)
    B(g, 42.8, 0.3, 9.0, (0, 23.7, 4.5), HULL, jit(DGREEN))
    levels = (2.2, 9.0, 16.0, 24.0)
    for y in levels[1:3]:
        B(g, 42.8, 0.25, 6.4, (0, y - 0.25, 5.8), TREAD, grad=0.85)
        for sx in (-1, 1):
            B(g, 0.3, y - 2.2 if y < 10 else 6.75, 0.3, (sx * 10.0, 2.2 if y < 10 else 9.0, 2.9), STEEL, collide=None)
        if y < 10:
            loot(g, (-14.0, y + 0.05, 6.0))
    for k, x in enumerate((-17, -9, 9, 17)):                       # bosun's store: drums and a chain locker crate
        B(g, 3.0, 2.4 + 0.5 * (k % 2), 3.0, (x, 2.2, 6.4), RUST, bevel=0.08, yaw=8 * k)
    stair_tower(g, -1, levels, x_lo=-12.0, x_hi=-5.0)
    add(g, mf.wedge(3.4, 2.25, 6.5).move(8.0, -0.05, -3.25), TREAD, (0.9, 0.86, 0.8), "mesh")
    # flared bow skin; forecastle step at z = 9
    top = lambda pts, yt: pts[:-1] + [(pts[-1][0], yt)]
    st = [(9.0, top(FULL, FC)), (20.0, [(14.0, 0.0), (18.6, 3.0), (20.2, 9.0), (21.0, 17.0), (21.8, FC)]),
          (31.0, [(4.8, 0.0), (8.4, 3.6), (10.4, 9.6), (13.0, 17.0), (17.4, FC)]),
          (38.0, [(0.5, 1.6), (1.8, 5.0), (2.8, 10.0), (5.2, 18.0), (10.2, FC)]),
          (42.6, [(0.2, 11.0), (0.35, 12.5), (0.6, 15.5), (1.5, 20.5), (3.6, FC)])]
    hull_loft(g, st, [(-1, 13.0, 7, TEAL, 1.5), (13.0, 13.6, 2, CREAM, 1), (13.6, FC, 4, RED, 1)],
              cap_first=None, cap_last=RED, mat=SHELL)     # the bulkhead plates already close z = 9
    m = mf.prism(deck_poly(st, inset=0.06), 0.3, y0=FC - 0.3)
    m.set_color(jit(DGREEN)); g.add(m, DECK, collide="mesh", shadows=False)
    bulwark(g, st, FC, 1.2, RED, close_first=False, close_last=True)
    B(g, 43.4, FC - 23.7 - 0.32, 0.3, (0, 23.7, 9.15), HULL, RED, grad=0.9)             # forecastle break bulkhead
    for sx in (-1, 1):                                                         # steps up the break
        m = mf.stairs(2.0, FC - 24.0, 3.6).rotate(y=0).move(sx * 15.0, 24.0, 7.0)
        add(g, m, TREAD, None, "mesh")
    # bulbous bow
    bulb = mf.icosphere(1.0, 2).scale(3.3, 3.5, 7.0).move(0, 4.3, 37.5)
    bulb.set_color(TEAL); bulb.gradient((0.6, 0.7, 0.6), (1, 1, 1))
    g.add(bulb, HULL, collide="mesh")
    # forecastle gear: windlasses, bollards, foremast with a lamp, anchors on the flare
    for sx in (-1, 1):
        add(g, mf.cylinder(1.1, 3.2, 10).rotate(z=90).move(sx * 5.0 + 1.6, FC + 1.3, 24.0), STEEL, None, "mesh")
        B(g, 3.6, 0.5, 2.6, (sx * 5.0, FC, 24.0), HULL, DARK)
        for z in (14.0, 30.0):
            add(g, mf.cylinder(0.32, 0.9, 8).move(sx * (15.5 if z < 20 else 9.5), FC, z), STEEL, None, "mesh", shadows=False)
        a0 = np.array([sx * 17.6, 20.5, 27.0])
        B(g, 0.5, 4.6, 0.6, (a0[0] + sx * 0.5, a0[1] - 4.6, a0[2]), STEEL, yaw=0)            # anchor shank
        beam(g, (a0[0] + sx * 0.5, a0[1] - 4.3, a0[2] - 1.7), (a0[0] + sx * 0.5, a0[1] - 4.3, a0[2] + 1.7), 0.6, 0.7, STEEL)
        beam(g, (a0[0] + sx * 0.5, a0[1] - 4.3, a0[2] - 1.6), (a0[0] + sx * 0.9, a0[1] - 2.6, a0[2] - 2.2), 0.4, 0.5, STEEL, hung=True)
        beam(g, (a0[0] + sx * 0.5, a0[1] - 4.3, a0[2] + 1.6), (a0[0] + sx * 0.9, a0[1] - 2.6, a0[2] + 2.2), 0.4, 0.5, STEEL, hung=True)
    add(g, mf.cylinder(0.3, 11.0, 8, r_top=0.16).move(0, FC, 33.0), HULL, CREAM, "mesh")
    B(g, 3.0, 0.2, 0.4, (0, FC + 8.5, 33.0), HULL, CREAM, hung=True)
    B(g, 0.5, 0.3, 0.5, (0, FC + 11.0, 33.0), LAMP, collide=None, shadows=False)
    B(g, 5.0, 2.4, 4.0, (0, FC, 15.0), HULL, CREAM, bevel=0.12)                              # forecastle locker = cover
    loot(g, (-4.0, FC + 0.05, 30.0)); loot(g, (12.0, 2.25, 4.0))
    # a cut in progress on the port side: glowing kerf, staging, bottles - the breakers were here an hour ago
    B(g, 0.12, 11.0, 0.14, (-22.04, 2.2, 4.4), TORCH, collide=None)
    B(g, 0.12, 0.14, 4.4, (-22.04, 13.1, 2.2), TORCH, collide=None)
    scaffold(g, (-23.7, 0.2, 2.0), 2.6, 5.0, 12.9, 4)
    s.light(g.point((-23.4, 6.0, 4.4)), "#ff8a3a", intensity=2.6, range=12)
    # anchor chain: from the port hawse down across the west sand
    wp = [g.point(p) for p in ((-18.4, 15.0, 27.0), (-21.0, 6.0, 26.0), (-24.0, 0.9, 22.0))]
    wp += [(x_, gy(x_, z_) + 0.25, z_) for x_, z_ in ((-33, BOW_Z + 8), (-38, BOW_Z - 2), (-34, BOW_Z - 14), (-40, BOW_Z - 22))]
    add(s, mf.tube(mf.catmull_rom(wp, 5), 0.33, 6), RUST, (0.8, 0.7, 0.62), "mesh", shadows=False, hung=True)
    return g


# ----------------------------------------------------------------------------------------------- yard props
def panel(pos, yaw, w=13.0, h=9.5, seed=0, col=None):
    """A cut-out bulkhead panel standing on the sand, shored with struts. Runs along local x."""
    g = s.group(pos, yaw=yaw, roll=RNG.uniform(-2, 2))
    corrugated(g, -w / 2, w / 2, -0.3, h, col=col or (1, 0.97, 0.92))
    B(g, w + 0.4, 0.3, 1.9, (0, h, 0), RUST, bevel=0.06, hung=True)                         # top flange = hang lip
    B(g, w, 1.3, 2.6, (0, -0.3, 0), HOLD, (0.85, 0.82, 0.8), bevel=0.1)
    for x in (-w / 2 + 1.5, 0, w / 2 - 1.5):
        tx, ty, tz = g.point((x, 0.0, h * 0.5))
        bed = min(0.0, gy(tx, tz) - ty - 0.14)
        beam(g, (x, h * 0.72, 0.6), (x, bed, h * 0.5), 0.3, 0.3, RUST)
    return g


def stack(pos, yaw, n=3, seed=0):
    """Stacked hatch covers: stepped platform with lips."""
    g = s.group(pos, yaw=yaw)
    y = -0.15
    for i in range(n):
        w, d = 13.5 - 0.9 * i, 8.4 - 0.7 * i
        col = jit(DGREEN if (i + seed) % 3 else RED, 0.1)
        B(g, w, 0.95, d, (RNG.uniform(-0.4, 0.4) * (i > 0), y, RNG.uniform(-0.3, 0.3) * (i > 0)), HULL, col, bevel=0.1,
          yaw=RNG.uniform(-3, 3) * (i > 0), grad=0.8)
        y += 0.95
    B(g, 2.2, 0.5, 0.3, (4.0, y, 0.5), HULL, YELLOW, bevel=0.05)
    return g, y


TUBES = []                                                                                     # (item, group, radius, length): what you can walk through


def tube_shell(pos, yaw, r=3.5, L=15.0, col=CREAM, band=None):
    g = s.group(pos, yaw=yaw)
    m = mf.pipe(r, r - 0.28, L, 16).rotate(x=90).move(0, r - 0.5, -L / 2)
    m.set_color(col); m.gradient((0.7, 0.68, 0.66), (1.0, 1.0, 1.0))
    it = g.add(m, HULL if band else RUST, collide="mesh"); band or TUBES.append((it, g, r, L))
    if band:
        add(g, mf.pipe(r + 0.06, r - 0.02, 3.0, 16).rotate(x=90).move(0, r - 0.5, -1.5 + 2.0), HULL, band, None)
    return g


def lifeboat(pos, yaw, roll=0.0):
    g = s.group(pos, yaw=yaw, roll=roll)
    add(g, mf.capsule(1.35, 7.4, 10).rotate(x=90).move(0, 1.2, -3.7), HULL, jit(ORANGE, 0.05), "mesh", grad=0.75)
    B(g, 1.7, 0.75, 2.2, (0, 2.3, 0.6), HULL, jit(ORANGE, 0.08), bevel=0.15)
    B(g, 0.22, 0.5, 7.0, (0, -0.25, 0), HULL, DARK, collide=None)


def pipes(pos, yaw, n=3, r=0.62, L=12.0):
    g = s.group(pos, yaw=yaw)
    for row in range(n):
        for k in range(n - row):
            x = (k - (n - row - 1) / 2.0) * (2 * r + 0.04)
            y = r + row * r * 1.74 - 0.1
            m = mf.pipe(r, r - 0.07, L + RNG.uniform(-1.2, 1.2), 9).rotate(x=90).move(x, y, -L / 2)
            add(g, m, RUST, jit((0.95, 0.9, 0.86), 0.12), "mesh", shadows=row == n - 1)
    for z in (-L / 3, L / 3):
        B(g, 2 * r * n + 0.8, 0.25, 0.3, (0, -0.1, z), WOOD)


def huts(pos, yaw, cols=(CREAM, BLUEGREY), two=True):
    g = s.group(pos, yaw=yaw)
    B(g, 12.2, 2.6, 2.44, (0, -0.05, 0), CORR, tuple(c * 0.98 for c in hexrgb("#d9d2c0") / 0.68) if cols[0] is CREAM else (0.62, 0.72, 0.86), bevel=0.06, grad=0.85)
    B(g, 1.1, 2.1, 0.1, (-3.2, 0.1, 1.26), HULL, DARK, collide=None, shadows=False)
    B(g, 1.4, 0.9, 0.1, (2.5, 1.2, 1.26), GLASS, collide=None, shadows=False)
    if two:
        B(g, 12.2, 2.6, 2.44, (2.2, 2.56, 0.3), CORR, (0.62, 0.72, 0.86) if cols[1] is BLUEGREY else (1.0, 0.74, 0.5), bevel=0.06, yaw=14)
    return g


def gas_rack(pos, yaw):
    g = s.group(pos, yaw=yaw)
    B(g, 2.6, 0.12, 0.9, (0, 0, 0), STEEL, collide=None, shadows=False)
    B(g, 2.7, 1.5, 1.0, (0, 0, 0), STEEL, visible=False)
    for k in range(6):
        col = ORANGE if k % 3 else pc("#3a6a8a")
        add(g, mf.cylinder(0.15, 1.45, 7).move(-1.05 + k * 0.42, 0.1, RNG.uniform(-0.1, 0.1)), HULL, jit(col, 0.08), None,
            shadows=False, vis_range=90)
    B(g, 2.7, 0.07, 0.07, (0, 1.0, 0.4), STEEL, collide=None, shadows=False, vis_range=90, hung=True)


def scrap_bay(pos, yaw):
    g = s.group(pos, yaw=yaw)
    for x, z, w, d in ((-5.4, 0, 0.9, 9.0), (5.4, 0, 0.9, 9.0), (0, -4.1, 11.7, 0.9)):
        B(g, w, 3.1, d, (x, -0.2, z), CONC, bevel=0.07, grad=0.8)
    for k in range(4):                                             # a settled heap: every plate rests on the one below
        B(g, 8.6 - 2.0 * k, 0.5, 5.6 - 1.2 * k, (RNG.uniform(-0.3, 0.3), -0.1 + k * 0.5, RNG.uniform(-0.6, 0.0)), RUST,
          jit((1, 0.95, 0.9), 0.15), yaw=RNG.uniform(-6, 6))
    return g


def pontoon(pos, yaw):
    g = s.group(pos, yaw=yaw)
    B(g, 17.0, 2.7, 7.0, (0, -0.5, 0), HULL, jit(ANTIFOUL, 0.08), bevel=0.2, grad=0.7)
    B(g, 17.4, 0.25, 7.4, (0, 2.2, 0), RUST, bevel=0.05)
    for x in (-6.5, 6.5):
        add(g, mf.cylinder(0.3, 0.8, 8).move(x, 2.45, 2.6), STEEL, None, "mesh", shadows=False)
    B(g, 3.0, 2.3, 2.6, (-4.5, 2.45, -1.2), HULL, jit(CREAM, 0.05), bevel=0.1)
    return g


def crawler_crane(pos, yaw, col=YELLOW):
    g = s.group(pos, yaw=yaw)
    for sx in (-1, 1):
        B(g, 1.3, 1.4, 8.4, (sx * 2.6, -0.15, 0), STEEL, bevel=0.2)
    B(g, 4.6, 0.9, 5.4, (0, 1.1, 0), STEEL)
    B(g, 4.4, 2.8, 6.6, (0, 2.0, -0.8), HULL, col, bevel=0.15, grad=0.8)
    B(g, 1.5, 1.5, 0.12, (-1.1, 2.9, 2.56), GLASS, collide=None, shadows=False)
    B(g, 4.0, 1.6, 2.2, (0, 2.0, -5.0), STEEL, bevel=0.1)
    a = np.array([0, 3.2, 2.4]); b = np.array([0, 37.0, 15.5])       # lattice boom
    f = (b - a) / np.linalg.norm(b - a)
    up = np.cross(f, [1, 0, 0]); up /= np.linalg.norm(up)
    hw = 0.9
    cs = [a + np.array([sx * hw, 0, 0]) + up * sy * hw for sx in (-1, 1) for sy in (-1, 1)]
    ce = [b + np.array([sx * hw * 0.5, 0, 0]) + up * sy * hw * 0.5 for sx in (-1, 1) for sy in (-1, 1)]
    for p0, p1 in zip(cs, ce):
        beam(g, p0, p1, 0.2, 0.2, HULL, col)
    nb = 11
    for k in range(nb):
        t0, t1 = k / nb, (k + 1) / nb
        q0 = [c0 + (c1 - c0) * t0 for c0, c1 in zip(cs, ce)]; q1 = [c0 + (c1 - c0) * t1 for c0, c1 in zip(cs, ce)]
        for i, j in ((0, 1), (1, 3), (3, 2), (2, 0)):
            p, q = (q0[i], q1[j]) if k % 2 == 0 else (q0[j], q1[i])
            beam(g, p, q, 0.09, 0.09, HULL, col, collide=None, shadows=False)
    beam(g, b, (0, 6.0, -4.6), 0.07, 0.07, STEEL, collide=None, shadows=False)
    beam(g, b, (b[0], 14.0, b[2]), 0.06, 0.06, STEEL, collide=None, shadows=False)
    B(g, 0.9, 1.3, 0.7, (b[0], 12.7, b[2]), HULL, DARK, bevel=0.1, hung=True)
    B(g, 0.4, 0.3, 0.4, (b[0], b[1] + 0.2, b[2]), LAMP, collide=None, shadows=False)
    return g


def plate_litter(cx, cz, n, rad, seed):
    r = np.random.default_rng(seed)
    for _ in range(n):
        x, z = cx + r.uniform(-rad, rad), cz + r.uniform(-rad, rad)
        w, d = r.uniform(1.4, 4.2), r.uniform(1.0, 2.8)
        m = mf.box(w, 0.07, d).rotate(y=r.uniform(0, 180)).move(x, gy(x, z) + 0.02, z)
        k = r.uniform(0.75, 1.05)
        m.set_color((k, k * 0.95, k * 0.9))
        s.add(m, RUST, collide=None)


def shell_plate(pos, yaw, seed):
    """A cut piece of side shell leaning on struts: full-height cover with a lip, painted like the hull."""
    r = np.random.default_rng(seed)
    w, h = r.uniform(6.5, 9.0), r.uniform(5.0, 6.8)
    g = s.group(pos, yaw=yaw, pitch=11)
    hb = h * r.uniform(0.35, 0.6)
    B(g, w, hb, 0.5, (0, -0.4, 0), HULL, jit(TEAL, 0.08), grad=0.7)
    B(g, w + 0.06, 0.3, 0.56, (0, hb - 0.4, 0), HULL, CREAM)
    B(g, w, h - hb - 0.3, 0.5, (0, hb - 0.1, 0), HULL, jit(RED, 0.08))
    B(g, w + 0.3, 0.2, 0.9, (0, h - 0.42, 0), RUST, bevel=0.05, collide=None)
    for x in (-w / 2 + 0.8, 0, w / 2 - 0.8):
        B(g, 0.3, h - 0.6, 0.4, (x, -0.3, 0.42), HOLD, (0.8, 0.76, 0.72), collide=None)
    for x in (-w / 3, w / 3):
        beam(g, (x, h * 0.7, 0.5), (x, -0.3, h * 0.55), 0.26, 0.26, RUST)


def hull_block(pos, yaw, seed):
    """A lifted-out side block: 14 m of shell with its strip of deck still attached - tall cover, a roof to
    shelter under and a small rooftop perch one fling up."""
    r = np.random.default_rng(seed)
    g = s.group(pos, yaw=yaw, roll=r.uniform(-2.0, 2.0))
    w, h = 14.0, 7.4
    for c in range(2):
        x = -w / 4 + c * w / 2
        B(g, w / 2, 3.5, 0.6, (x, -0.4, 0), HULL, jit(TEAL, 0.09), grad=0.72)
        B(g, w / 2, h - 3.4, 0.6, (x, 3.4, 0), HULL, jit(RED, 0.09))
    B(g, w + 0.06, 0.32, 0.68, (0, 3.1, 0), HULL, CREAM)
    B(g, w, 0.35, 5.6, (0, h, 2.5), HULL, jit(DGREEN, 0.08))
    B(g, w + 0.3, 0.2, 0.5, (0, h + 0.35, 5.15), RUST, bevel=0.05)
    B(g, 0.5, 0.2, 5.6, (-w / 2 + 0.1, h + 0.35, 2.5), RUST, bevel=0.05)
    for x in (-w / 2 + 1.0, 0.0, w / 2 - 1.0):
        beam(g, (x, h - 2.6, 0.3), (x, h - 0.1, 4.6), 0.22, 0.3, HOLD, (0.8, 0.76, 0.72))
    for x in (-w / 2 + 0.8, w / 2 - 0.8):
        B(g, 0.32, h + 0.4, 0.32, (x, -0.4, 4.9), RUST, jit((0.9, 0.85, 0.8), 0.1))
    return g


def tank(pos, yaw, seed):
    r = np.random.default_rng(seed)
    rad, h = r.uniform(1.8, 2.4), r.uniform(4.2, 6.0)
    g = s.group(pos, yaw=yaw, roll=r.uniform(-3, 3))
    col = (WHITE, EGREEN, BLUEGREY, CREAM)[seed % 4]
    add(g, mf.cylinder(rad, h, 12).move(0, -0.3, 0), HULL, jit(col, 0.06), "mesh", grad=0.7)
    add(g, mf.cone(rad, rad * 0.45, 12).move(0, h - 0.3, 0), HULL, jit(col, 0.1), "mesh")
    add(g, mf.cylinder(rad + 0.12, 0.3, 12).move(0, h * 0.55, 0), RUST, None, None)
    for y in np.arange(0.5, h - 0.4, 0.7):
        B(g, 0.6, 0.07, 0.12, (0, y, rad + 0.05), STEEL, collide=None)


def bundle(pos, yaw, seed):
    r = np.random.default_rng(seed)
    g = s.group(pos, yaw=yaw)
    h1 = r.uniform(1.0, 1.5)
    B(g, 5.4, h1, 2.7, (0, -0.15, 0), RUST, jit((1, 0.95, 0.9), 0.12), bevel=0.06)
    if seed % 3:
        B(g, 4.2, r.uniform(0.6, 1.2), 2.4, (r.uniform(-0.5, 0.5), h1 - 0.15, r.uniform(-0.15, 0.15)), RUST,
          jit((0.95, 0.9, 0.85), 0.12), bevel=0.06, yaw=r.uniform(-10, 10))
    for x in (-1.8, 1.8):
        B(g, 0.25, 0.2, 3.0, (x, -0.2, 0), WOOD, collide=None)


def drum(pos, yaw, seed):
    g = s.group(pos, yaw=yaw)
    for x in (-0.95, 0.95):
        add(g, mf.cylinder(1.5, 0.16, 14).move(0, -0.08, 0).rotate(z=90).move(x, 1.4, 0), WOOD,
            jit((0.9, 0.85, 0.8), 0.1), "mesh")
    add(g, mf.cylinder(0.8, 1.8, 10).move(0, -0.9, 0).rotate(z=90).move(0, 1.4, 0), STEEL, None, "mesh")
    if seed % 2:
        add(g, mf.cylinder(1.5, 0.16, 14).move(2.9, -0.05, 1.0), WOOD, jit((0.9, 0.85, 0.8), 0.1), "mesh")
        add(g, mf.cylinder(0.8, 1.7, 10).move(2.9, 0.1, 1.0), STEEL, None, "mesh")
        add(g, mf.cylinder(1.5, 0.16, 14).move(2.9, 1.8, 1.0), WOOD, jit((0.9, 0.85, 0.8), 0.1), "mesh")


def liners(pos, yaw, seed):
    r = np.random.default_rng(seed)
    g = s.group(pos, yaw=yaw)
    for k in range(3 + seed % 2):
        a = k * 2.2 + 0.4
        add(g, mf.pipe(0.85, 0.7, r.uniform(2.6, 3.6), 10).move(math.cos(a) * 1.35, -0.2, math.sin(a) * 1.35),
            STEEL if k % 2 else RUST, jit((0.95, 0.92, 0.9), 0.1), "mesh")
    add(g, mf.pipe(0.85, 0.7, 3.2, 10).rotate(x=90).move(2.9, 0.7, -1.6), RUST, None, "mesh")


# =============================================================================================== ROUND 2 YARDS
def slab(name, col=(1.0, 0.98, 0.95)):
    """Concrete work pad under a compound: a second ground material with a kerb edge. Returns (cx, cz, top y)."""
    cx, cz, hw, hl = POI[name]
    finish = {
        "gantry": (0.73, 0.78, 0.79),       # graphite-stained cutting bed
        "funnel": (0.86, 0.79, 0.69),       # warm, iron-stained apron
        "tanks": (0.94, 0.96, 0.91),        # sealed concrete in the bund
        "hall": (0.79, 0.86, 0.91),         # cool concrete below the roof
        "boilers": (0.83, 0.75, 0.68),      # soot and oxide at the cradles
        "racks": (0.79, 0.82, 0.81),        # stained plate sorting aisles
    }[name]
    col = tuple(a * b for a, b in zip(col, finish))
    y = float(prof(cz)) + 0.05
    B(s, 2 * hw, 0.6, 2 * hl, (cx, y - 0.42, cz), CONC, col, bevel=0.04)
    return cx, cz, y + 0.18


def plate_wall(pos, yaw, L, h, seed):
    """A cut strake of shell plating stood on edge and shored: the yard's standard cover. h is either 1.3 m
    (peek over) or >= 2.6 m (blocks sight, hang from the rust lip); never the 1.5-2.1 m trap band (LESSONS L4)."""
    r = np.random.default_rng(seed)
    if h < 2.0:
        g = s.group(pos, yaw=yaw)
        B(g, L, h + 0.4, 0.5, (0, -0.4, 0), HULL, jit(TEAL if seed % 3 else RED, 0.1), grad=0.75)
        B(g, L + 0.2, 0.14, 0.8, (0, h, 0), RUST, bevel=0.04)
        return g
    g = s.group(pos, yaw=yaw, pitch=r.uniform(5, 9))
    hb = h * r.uniform(0.38, 0.55)
    B(g, L, hb, 0.45, (0, -0.4, 0), HULL, jit(TEAL, 0.09), grad=0.72, collide=None)
    B(g, L + 0.05, 0.28, 0.5, (0, hb - 0.4, 0), HULL, CREAM, collide=None)
    B(g, L, h - hb - 0.25, 0.45, (0, hb - 0.12, 0), HULL, jit(RED, 0.09), collide=None)
    g.box_collider((0, (h - 0.77) / 2, 0), (L, h + 0.03, 0.45), name="hull metal plate")
    B(g, L + 0.3, 0.18, 0.9, (0, h - 0.4, 0), RUST, bevel=0.04)
    for x in (-L / 3, L / 3):
        beam(g, (x, h * 0.7, 0.4), (x, -0.3, h * 0.55), 0.26, 0.26, RUST)
    return g


def build_gantry():
    """W1 THE GANTRY: a goliath crane astride the cutting slip. 16 m girder walk, the west yard's high ground."""
    cx, cz, y = slab("gantry")
    g = s.group((cx, y, cz))
    for sx in (-1, 1):
        for sz in (-1, 1):
            B(g, 1.5, 14.0, 1.5, (sx * 25.0, 0, sz * 8.0), HULL, jit(YELLOW, 0.04), grad=0.8)
        B(g, 1.2, 1.0, 19.0, (sx * 25.0, 0, 0), STEEL)                                   # bogie sill
        B(g, 1.0, 1.0, 17.5, (sx * 25.0, 13.0, 0), HULL, jit(YELLOW, 0.05))
        B(g, 4.0, 0.2, 17.3, (sx * 25.0, 6.8, 0), TREAD)                                 # rest platform between the legs
    for sz in (-1, 1):
        B(g, 53.0, 2.2, 1.4, (0, 14.0, sz * 2.9), HULL, jit(YELLOW, 0.04), grad=0.9)     # twin box girders
        # A higher south web keeps the gantry's standing deck out of the western launch aisle.
        B(g, 53.0, 2.34 if sz < 0 else 1.0, 0.14, (0, 16.2, sz * 2.1), TRIM, YELLOW)
    B(g, 0.14, 2.34, 4.2, (-26.42, 16.2, 0.0), TRIM)  # return closes the western end of the south web
    B(g, 53.0, 0.25, 4.4, (0, 15.95, 0), TREAD)                                          # girder walk, top 16.2
    B(g, 5.0, 3.2, 4.2, (9.0, 10.8, 0), HULL, jit(YELLOW, 0.08), bevel=0.1, hung=True)   # trolley cab under the girders
    B(g, 2.2, 1.3, 0.12, (9.0, 11.8, 2.16), GLASS, collide=None)
    beam(g, (-8.0, 14.0, 0), (-8.0, 8.6, 0), 0.14, 0.14, STEEL, collide=None, hung=True)
    B(g, 1.4, 1.2, 1.0, (-8.0, 7.5, 0), HULL, DARK, bevel=0.1, hung=True)                # hook block
    loot(g, (-14.0, 16.25, 0)); loot(g, (16.0, 16.25, 0)); loot(g, (8.0, 0.05, -12.0))
    hull_block((cx - 8, y, cz - 2), 8, seed=71); hull_block((cx + 12, y, cz + 9), 188, seed=72)
    stack((cx - 2, y, cz + 12), 4, n=3, seed=5)
    scrap_bay((cx - 17, y, cz - 11), 0)
    gas_rack((cx + 20, y, cz - 13), 10)
    return g


def build_funnel():
    """W2 FUNNEL ROW: the ship's funnel set upright as a landmark, its casing and a mast house lying beside it."""
    cx, cz, y = slab("funnel")
    g = s.group((cx - 14, y, cz + 4))
    m = mf.pipe(3.3, 3.0, 11.0, 16); m.set_color(RED); m.gradient((0.75, 0.75, 0.75), (1, 1, 1))
    g.add(m, HULL, collide="mesh")
    add(g, mf.pipe(3.38, 2.95, 2.2, 16).move(0, 6.4, 0), HULL, TEAL, None)
    add(g, mf.cylinder(3.7, 0.3, 16).move(0, 11.0, 0), HULL, DARK, "mesh", float_ok=True)   # capped: a round perch
    for k in range(1, 8):
        B(g, 0.7, 0.08, 0.14, (0, k * 1.4, 3.36), STEEL, collide=None, shadows=False)
    loot(g, (0, 11.35, 0))
    tg = tube_shell((cx + 6, y, cz - 9), 78, r=3.5, L=15.0, col=WHITE, band=TEAL); loot(tg, (0, 0.2, 0))
    tube_shell((cx + 14, y, cz + 8), 12, r=2.4, L=9.0, col=(0.82, 0.78, 0.74))
    hull_block((cx - 4, y, cz + 12), 176, seed=61); hull_block((cx - 18, y, cz - 11), 20, seed=62)
    g2 = panel((cx + 20, y, cz - 2), 96, w=13.0, h=9.6, col=(0.9, 0.97, 0.98)); loot(g2, (-3.5, 0.3, -4.0))
    lifeboat((cx - 2, y, cz - 4), 30, roll=10); lifeboat((cx + 2, y, cz + 1), 64, roll=-14)


def build_tanks():
    """W3 TANK FARM: three bunker tanks in a knee-wall bund, a pipe bridge between the tall two."""
    cx, cz, y = slab("tanks", (0.94, 0.93, 0.92))
    g = s.group((cx, y, cz))
    for (x, z, w, d) in ((0, -19.5, 44, 0.5), (0, 19.5, 44, 0.5), (-22.2, 7.0, 0.5, 25.0), (-22.2, -15.5, 0.5, 8.0),
                         (22.2, -7.0, 0.5, 25.0), (22.2, 15.5, 0.5, 8.0)):          # 1.3 m bund, two 4 m gates
        B(g, w, 1.3, d, (x, 0, z), CONC, jit((0.95, 0.93, 0.9), 0.04), bevel=0.05)
    for k, (x, z, rad, h, col) in enumerate(((-11, -6, 6.0, 11.0, WHITE), (7, 7, 5.0, 9.0, EGREEN), (11, -9, 4.2, 12.6, BLUEGREY))):
        add(g, mf.cylinder(rad, h, 18).move(x, 0, z), HULL, jit(col, 0.04), "mesh", grad=0.72)
        add(g, mf.pipe(rad + 0.1, rad - 0.25, 0.35, 18).move(x, h, z), RUST, None, "mesh")         # rim lip
        add(g, mf.cylinder(rad + 0.12, 0.35, 18).move(x, h * 0.5, z), RUST, None, None)
        B(g, 0.7, h, 0.12, (x, 0.1, z + rad + 0.06), STEEL, collide=None, shadows=False)           # ladder strip
        loot(g, (x, h + 0.05, z))
    beam(g, (-11, 10.6, -6), (11, 12.2, -9), 1.8, 0.3, TREAD)                                       # pipe bridge
    add(g, mf.cylinder(0.3, 22.4, 8).rotate(x=90).rotate(y=97.8).move(-11.0, 10.2, -5.2), TRIM, pc("#3a6a8a"), None, hung=True)
    pipes((cx - 2, y, cz + 13.5), 88, n=3)
    loot(g, (0, 0.05, 0)); loot(g, (-16, 0.05, 12))
    return g


def build_trawler():
    """W4 THE TRAWLER: a side trawler beached on the wet sand, heeled over: two decks and a gallows to hang from."""
    cx, cz, hw, hl = POI["trawler"]
    col = pc("#2f5d7a")
    g = s.group((cx, gy(cx, cz) - 0.9, cz), yaw=62, roll=8)
    st = [(-22.0, [(2.6, 2.6), (3.8, 4.2), (4.2, 6.0)]), (-14.0, [(3.4, 0.0), (4.4, 1.4), (4.6, 6.0)]),
          (8.0, [(3.6, 0.0), (4.5, 1.2), (4.6, 6.0)]), (17.0, [(1.8, 0.0), (3.2, 2.4), (3.9, 6.0)]),
          (22.0, [(0.2, 1.2), (0.8, 4.0), (1.8, 6.0)])]
    hull_loft(g, st, [(-1, 2.6, 3, ANTIFOUL, 1.3), (2.6, 6.0, 3, col, 1)], cap_first=col, cap_last=col)
    m = mf.prism(deck_poly(st), 0.25, y0=5.75); m.set_color(jit(pc("#7a5a44"))); g.add(m, HULL, collide="mesh")
    bulwark(g, st, 6.0, 1.05, col, close_first=True, close_last=True)
    B(g, 6.4, 2.9, 6.0, (0, 6.0, -12.0), HULL, WHITE, bevel=0.1, grad=0.85)
    B(g, 4.6, 2.4, 3.8, (0, 8.9, -11.4), HULL, jit(WHITE, 0.04), bevel=0.1)
    B(g, 4.0, 0.9, 0.12, (0, 9.8, -9.46), GLASS, collide=None, shadows=False)
    add(g, mf.cylinder(0.8, 2.6, 10).move(1.4, 8.9, -14.2), HULL, col, "mesh")
    for sx in (-1, 1):
        B(g, 0.35, 5.2, 0.35, (sx * 3.6, 6.0, 4.0), TRIM, YELLOW)                       # trawl gallows
    B(g, 7.6, 0.35, 0.35, (0, 11.0, 4.0), TRIM, YELLOW)
    B(g, 5.0, 1.1, 6.0, (0, 6.0, 11.0), HULL, jit(DGREEN, 0.08), bevel=0.08)             # fish-hold hatch
    add(g, mf.cylinder(0.16, 8.6, 6).move(0, 5.9, 16.0), TRIM, WHITE, "mesh")
    loot(g, (0, 7.35, 11.0)); loot(g, (0, 6.3, -4.0))                                    # raised: the deck heels 8 degrees
    return g


def build_hall():
    """E1 THE SCRAP HALL: an open-sided portal shed, 13 m to the ridge: shade, overhead cover from gliders,
    a mezzanine along the back wall."""
    cx, cz, y = slab("hall")
    g = s.group((cx, y, cz))
    for x in (-22, -11, 0, 11, 22):
        for sz in (-1, 1):
            B(g, 0.6, 10.6, 0.6, (x, 0, sz * 13.0), STEEL, grad=0.8)
            beam(g, (x, 10.4, sz * 13.0), (x, 13.0, 0), 0.4, 0.5, STEEL, collide=None)
    for sz in (-1, 1):
        beam(g, (0, 10.75, sz * 14.0), (0, 13.45, 0), 47.0, 0.2, CORR, (0.86, 0.9, 0.92))     # roof sheets
    B(g, 46.0, 7.8, 0.3, (0, 2.8, 13.3), CORR, (0.74, 0.8, 0.86), grad=0.85)                 # back cladding (upper)
    B(g, 46.0, 2.8, 0.5, (0, 0, 13.2), CONC, (0.95, 0.93, 0.9))                              # back dado wall
    B(g, 0.3, 6.0, 26.0, (23.3, 4.6, 0), CORR, (0.8, 0.84, 0.86), hung=True)                 # east gable cladding
    B(g, 46.0, 0.25, 5.0, (0, 5.75, 10.4), TREAD)                                            # mezzanine, top 6.0
    B(g, 46.0, 1.0, 0.1, (0, 6.0, 7.95), TRIM, YELLOW, shadows=False)
    add(g, mf.stairs(1.8, 6.0, 9.0).rotate(y=90).move(-17.5, 0, 6.9), TREAD, None, "mesh")   # rises toward +x
    B(g, 44.0, 0.5, 0.5, (0, 11.7, -4.0), HULL, jit(YELLOW, 0.05), hung=True)                # magnet-crane rail
    beam(g, (6.0, 11.7, -4.0), (6.0, 6.0, -4.0), 0.12, 0.12, STEEL, collide=None, hung=True)
    add(g, mf.cylinder(1.6, 0.5, 14).move(6.0, 5.5, -4.0), STEEL, None, "mesh", hung=True)   # the magnet
    B(g, 2.4, 0.1, 0.4, (-11, 10.0, 0), LAMP, collide=None, shadows=False)
    s.light(g.point((-11, 8.6, 0)), "#ffd28a", intensity=8.0, range=18)
    loot(g, (-8, 6.05, 10.4)); loot(g, (14, 6.05, 10.4)); loot(g, (17, 0.05, -10)); loot(g, (-3, 0.05, -9.5))
    scrap_bay((cx - 14, y, cz - 4), 180); scrap_bay((cx + 3, y, cz + 6), 0)
    bundle((cx + 15, y, cz + 2), 80, seed=7); drum((cx - 20, y, cz - 11), 10, seed=3)
    return g


def build_boilers():
    """E2 THE BOILER YARD: Scotch boilers on cradles, one stood on end as a 10 m drum with a railed top."""
    cx, cz, y = slab("boilers", (0.96, 0.95, 0.93))
    g = s.group((cx + 15, y, cz + 6))
    add(g, mf.cylinder(3.7, 10.0, 16), HULL, jit(pc("#7c6a5a"), 0.05), "mesh", grad=0.72)
    add(g, mf.cylinder(3.9, 0.3, 16).move(0, 10.0, 0), RUST, None, "mesh")
    add(g, mf.cylinder(3.82, 0.4, 16).move(0, 4.6, 0), RUST, None, None)
    for k in range(1, 7):
        B(g, 0.7, 0.08, 0.14, (0, k * 1.5, 3.76), STEEL, collide=None, shadows=False)
    loot(g, (0, 10.35, 0))
    for k, (x, z, yaw, rad, L) in enumerate(((-12, 8, 8, 3.6, 13.0), (-6, -7, 96, 4.2, 12.0), (12, -9, 20, 3.4, 11.0))):
        bg = tube_shell((cx + x, y + 0.5, cz + z), yaw, r=rad, L=L, col=jit((0.8, 0.72, 0.66), 0.08))
        for zz in (-L / 3, L / 3):
            B(bg, 2 * rad + 1.0, 1.1, 1.2, (0, -0.5, zz), CONC, bevel=0.05)             # cradle
        if k == 0:
            loot(bg, (0, 0.2, 0))
    liners((cx - 17, y, cz - 10), 30, seed=4); liners((cx + 2, y, cz + 13), 110, seed=5)
    gas_rack((cx + 21, y, cz - 13), 95)
    LOOT.append((cx + 3, y + 0.05, cz + 2))


def build_racks():
    """E3 THE RACKS: shell plating sorted on A-frames. Four long leaning walls with 9 m aisles and cross gaps."""
    cx, cz, y = slab("racks")
    for i, (x, segs) in enumerate(((-18, ((-12, 16), (9, 14))), (-6, ((-9, 22), (12, 8))), (6, ((-13, 12), (6, 22))),
                                   (18, ((-10, 18), (11, 10))))):
        for j, (zc, L) in enumerate(segs):
            h = 5.6 + 0.9 * ((i + j) % 3)
            for e in (-1, 1):
                g = s.group((cx + x + e * 1.25, y, cz + zc), roll=e * 11)
                hb = h * (0.4 + 0.1 * ((i + j) % 2))
                B(g, 0.4, hb, L, (0, 0, 0), HULL, jit(TEAL, 0.09), grad=0.75)
                B(g, 0.4, h - hb, L, (0, hb, 0), HULL, jit(RED if (i + j + (e > 0)) % 3 else pc("#a8573a"), 0.08))
            g = s.group((cx + x, y, cz + zc))
            B(g, 1.0, 0.2, L + 0.3, (0, h * 0.975, 0), RUST, bevel=0.05)                  # ridge cap = hang lip
            for zz in (-L / 2 + 0.6, L / 2 - 0.6):
                B(g, 3.2, 0.3, 0.3, (0, 0, zz), STEEL, collide=None)
            if j == 0:
                loot(g, (4.6 if i < 3 else -4.6, 0.05, 0))
    hull_block((cx + 6, y, cz + 20.0), 90, seed=81)


def build_jetty():
    """E4 THE JETTY: a caisson pier into the shallows with a pedestal crane and a moored barge."""
    x0 = POI["jetty"][0]
    z0, z1 = -150.0, -238.0
    B(s, 6.0, 0.35, z0 - z1, (x0, 2.45, (z0 + z1) / 2), WOOD, (0.95, 0.9, 0.85))            # deck, top 2.8
    for z in np.arange(z0 - 4, z1, -14.0):
        B(s, 5.0, 2.5 - gy(x0, z) + 1.0, 5.0, (x0, gy(x0, z) - 1.0, z), CONC, jit((0.9, 0.88, 0.86), 0.05), bevel=0.06)
    for sx in (-1, 1):
        B(s, 0.3, 0.3, z0 - z1, (x0 + sx * 2.85, 2.8, (z0 + z1) / 2), WOOD, (0.7, 0.66, 0.62))   # kerb timber
    add(s, mf.wedge(6.0, 2.9 - gy(x0, z0 + 5), 10.0).rotate(y=180).move(x0, gy(x0, z0 + 5) - 0.1, z0 + 5.0), CONC,
        (0.92, 0.9, 0.87), "mesh")
    cg = crane_pedestal(s, (x0, 2.8, -206.0), h=6.0)
    beam(cg, (0, 9.6, 2.0), (0, 15.0, 15.0), 1.1, 0.9, HULL, YELLOW, grad=0.9)
    pg = pontoon((x0 + 11.5, gy(x0 + 11.5, -214) - 0.2, -214.0), 90); loot(pg, (3.0, 2.5, 0.0))
    LOOT.append((x0, 2.85, -176.0)); LOOT.append((x0, 2.85, -232.0))
    s.route((x0, gy(x0, z0 + 12), z0 + 12.0), (x0, 2.85, z0 - 6.0), width=4.0)


def sheet_piles(pos, yaw, L, seed):
    """A short groyne of sheet piling in the shallows: cover that belongs in the water."""
    g = s.group(pos, yaw=yaw)
    B(g, L, 3.6, 0.45, (0, -0.9, 0), CORR, jit((0.62, 0.47, 0.38), 0.08), grad=0.7)
    B(g, L + 0.2, 0.25, 0.7, (0, 2.7, 0), WOOD, (0.7, 0.66, 0.62))
    return g


def connective(side, seed, min_d=20.0):
    """The ~30 % of cover that links the compounds: groups of two or three like pieces, authored per flank with
    its own seed (never mirrored), kept off every registered footprint, road, spawn cone and build flat."""
    r = np.random.default_rng(seed)
    centres = []
    for _ in range(30000):
        x, z = side * r.uniform(30.0, BX - 9.0), r.uniform(BZ0 + 9.0, SEAWALL_Z - 12.0)
        if z < -192 and r.random() < 0.7:                         # thinner in the shallows
            continue
        if free(x, z, 8.5) and off_berm(x, z, 9.5) and not any(math.hypot(x - a, z - b) < min_d for a, b in centres):
            centres.append((x, z))
    for i, (x, z) in enumerate(centres):
        yaw = r.uniform(0, 180)
        ca, sa = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
        P = lambda ox, oz: (x + ox * ca + oz * sa, z - ox * sa + oz * ca)
        G = lambda p: (p[0], gy(p[0], p[1]), p[1])
        sd = seed * 100 + i
        wet = gy(x, z) < -0.1
        k = r.integers(0, 3) if wet else 3 + r.choice(7, p=(0.34, 0.2, 0.16, 0.14, 0.1, 0.04, 0.02))
        if k < 2:
            sheet_piles(G(P(0, 0)), yaw, r.uniform(11, 16), sd); sheet_piles(G(P(r.uniform(-3, 3), 7.5)), yaw + r.uniform(60, 110), r.uniform(8, 12), sd + 1)
        elif k == 2:
            pontoon((x, gy(x, z) - 0.3, z), yaw)
        elif k == 3:
            plate_wall(G(P(0, -3.6)), yaw, r.uniform(13, 17), r.uniform(2.7, 4.6), sd)
            plate_wall(G(P(r.uniform(-3, 3), 3.8)), yaw + r.uniform(150, 210), r.uniform(11, 15), r.uniform(2.7, 4.2), sd + 1)
        elif k == 4:
            plate_wall(G(P(0, 0)), yaw, r.uniform(13, 17), r.uniform(2.7, 4.2), sd)
            for j, oz in enumerate((-6.0, 6.5)):
                plate_wall(G(P(j * 5.0 - 2.5, oz)), yaw + r.uniform(-8, 8), r.uniform(9, 12), 1.3, sd + j + 1)
        elif k == 5:
            hull_block(G(P(0, 0)), yaw, seed=sd); plate_wall(G(P(2.0, -8.5)), yaw + r.uniform(70, 110), r.uniform(8, 11), 1.3, sd)
        elif k == 6:
            g = panel(G(P(0, 0)), yaw, w=12.0 + r.integers(0, 3), h=9.0 + r.integers(0, 4) * 0.8, col=(1.0, 0.95, 0.9) if side > 0 else (0.9, 0.97, 0.98))
            bundle(G(P(-4.0, 6.5)), yaw + 20, seed=sd)
        elif k == 7:
            g, top = stack(G(P(0, 0)), yaw, n=2 + int(r.integers(0, 3)), seed=sd); drum(G(P(9.5, 2.0)), yaw + 40, seed=sd)
        elif k == 8:
            for j, (ox, oz) in enumerate(((-3.3, -1.5), (3.1, -1.0), (0.2, 3.6))[:r.integers(2, 4)]):
                tank(G(P(ox, oz)), yaw, seed=sd + j)
        else:
            pipes(G(P(0, 0)), yaw, n=3); plate_wall(G(P(0, 6.0)), yaw + 90, r.uniform(11, 14), r.uniform(2.7, 3.6), sd)
        reg(x, z, 8.5)
        if not wet and i % 2 == 0:
            if math.hypot(x + 150.65, z + 138.88) < 24:
                continue  # the trawler's working slip has its own two deck caches
            for ox, oz in ((0, 14.0), (14.0, 0), (-14.0, 0), (0, -14.0)):
                if gloot(*P(ox, oz), pad=4.5):
                    break
    return len(centres)


def deck_beacon(g, x, y, z, color):
    """A daymark with a lantern over the launch aisle."""
    B(g, 1.25, 0.18, 1.25, (x, y, z), STEEL)
    B(g, 0.34, 4.6, 0.34, (x, y + 0.08, z), HULL, color)
    B(g, 0.82, 0.62, 0.82, (x, y + 2.9, z), HULL, YELLOW)
    B(g, 0.55, 0.5, 0.55, (x, y + 4.64, z), LAMP, collide=None)
    add(g, mf.cone(0.54, 0.36, 8).move(x, y + 5.12, z), STEEL, collide="mesh", hung=True)


def muster_deck(g, y, inboard, color):
    """An open deck behind an inboard windbreak, with the launch aisles clear at both ends."""
    x = inboard * 7.65
    # A narrow horizontal slot gives a view of the hull paint below the protected skyline.
    # The upper panel catches the steeper lines from standable ship decks.
    north_tip = (10.4, 1.8, 2.76) if inboard == 1 else (12.0, 5.0, 2.95)
    for z, length, height in ((0.0, 19.0, 3.55), (-12.0, 5.0, 2.95), north_tip):
        B(g, 0.46, 1.39, length, (x, y, z), DECK, pc("#47626d"), grad=0.7)
        B(g, 0.46, height - 1.91, length, (x, y + 1.91, z), CORR, color)
        B(g, 0.64, 0.15, length - 0.08, (x, y + height, z), HULL, CREAM)
    for z in (-14.3, -9.6, -4.8, 0, 4.8, 9.6, north_tip[0] + north_tip[1] / 2 - 0.2):
        B(g, 0.58, 2.78, 0.32, (x - inboard * 0.09, y, z), HULL, color)
    # Dark mat and warm deck paint give the protected aisle a readable edge.
    B(g, 7.4, 0.035, 28.0, (-inboard * 1.2, y, 0), DECK, pc("#5b746a"), collide=None)
    for z in (-13.3, 13.3):
        for i in range(5):
            B(g, 0.36, 0.018, 1.15, (inboard * (3.1 + i * 0.78), y + 0.05, z),
              TRIM, YELLOW, yaw=37 * inboard, collide=None)
        deck_beacon(g, -inboard * 4.4, y, z + math.copysign(3.6, z), color)
    for z in (-15.4, 15.4):
        for x in (-2.5, 2.5):
            B(g, 0.13, 0.04, 3.7, (x, y + 0.035, z), TRIM, YELLOW, collide=None)
    for x in (-4.8, 2.4):
        B(g, 0.11, 0.02, 24.4, (inboard * x, y + 0.034, 0), TRIM, CREAM, collide=None)

def caged_lamp(g, p):
    B(g, 0.22, 1.25, 0.22, p, STEEL, collide=None, shadows=False)
    B(g, 0.34, 0.3, 0.34, (p[0], p[1] + 1.25, p[2]), LAMP, collide=None, shadows=False)
    B(g, 0.5, 0.06, 0.5, (p[0], p[1] + 1.58, p[2]), STEEL, collide=None, shadows=False)


def pad_on(p, speed, radius=1.5, plinth=0.2, mat=None):
    """Level jump pad on a plinth whose top is `plinth` above floor point p (LESSONS M1/M2)."""
    add(s, mf.cylinder(radius + 0.6, plinth + 0.2, 12).move(p[0], p[1] - 0.2, p[2]), mat or STEEL, (0.8, 0.8, 0.82), "mesh")
    add(s, mf.pipe(radius + 0.62, radius + 0.36, 0.03, 12).move(p[0], p[1] + plinth, p[2]), TRIM, YELLOW, None)
    s.jump_pad((p[0], p[1] + plinth + 0.13, p[2]), speed=speed, radius=radius, mat=STEEL)
    reg(p[0], p[2], radius + 2.0)


def station_on(x, z):
    top = max(gy(x + 1.9 * math.cos(a), z + 1.9 * math.sin(a)) for a in np.arange(0, 6.28, 0.52)) + 0.16
    add(s, mf.cylinder(2.0, 0.9, 12).move(x, top - 0.9, z), CONC, (0.95, 0.93, 0.9), "mesh")
    s.health_station((x, top + 0.11, z), mat=STEEL)


# ----------------------------------------------------------------------------------------------- spawn coasters
def build_coaster(side, team, hull_col):
    """A beached coaster with open muster and launch decks."""
    X0 = side * COASTER_X
    g = s.group((X0, -0.15, 0.0))
    o = side                                             # outboard direction (+1 for the east ship)
    DY = 9.3
    st = [(-36.0, [(5.2, 3.4), (7.4, 5.2), (8.4, DY)]), (-26.0, [(6.6, 0.0), (8.7, 1.5), (9.0, DY)]),
          (14.0, [(7.6, 0.0), (9.0, 1.3), (9.0, DY)]), (27.0, [(3.6, 0.0), (6.6, 3.0), (7.8, DY)]),
          (36.0, [(0.25, 1.4), (1.3, 5.0), (3.2, DY)])]
    hull_loft(g, st, [(-1, 4.4, 4, ANTIFOUL, 1.3), (4.4, DY, 3, hull_col, 1)], cap_first=hull_col, cap_last=hull_col, mat=SHELL)
    m = mf.prism(deck_poly(st, inset=0.06), 0.3, y0=DY - 0.3)
    m.set_color(jit(pc("#94543e")))
    g.add(m, DECK, collide="mesh", shadows=False)
    bulwark(g, st, DY, 1.15, hull_col, close_first=True, close_last=True)
    # wheelhouse aft, forecastle
    B(g, 14.0, 5.6, 7.6, (0, DY, -30.6), HULL, WHITE, bevel=0.12, grad=0.85)
    B(g, 10.0, 2.2, 5.0, (0, DY + 5.6, -30.2), HULL, jit(WHITE, 0.04), bevel=0.1)
    B(g, 8.4, 1.0, 0.14, (0, DY + 6.3, -27.64), GLASS, collide=None, shadows=False)
    B(g, 12.0, 1.1, 0.14, (0, DY + 2.6, -26.74), GLASS, collide=None, shadows=False)
    add(g, mf.cylinder(1.1, 3.2, 10).move(o * 3.0, DY + 5.6, -33.0), HULL, hull_col, "mesh")
    add(g, mf.cylinder(0.16, 6.0, 6).move(0, DY + 7.8, -30.2), TRIM, WHITE, "mesh")
    fc = mf.prism(deck_poly(st[3:]), 1.3, y0=DY); fc.set_color(jit(hull_col)); g.add(fc, HULL, collide="mesh")
    add(g, mf.cylinder(0.14, 7.0, 6).move(0, DY + 1.3, 31.0), TRIM, WHITE, "mesh")
    muster_deck(g, DY, -side, (0.60, 0.76, 0.85) if team == 1 else (0.63, 0.80, 0.68))
    # Keep the launch aisles clear by fitting the display to the upper windbreak.
    s.scoreboard(g.point((-side * 7.19, DY + 2.72, 0)), g.yaw(side * 90), 9.5,
                 height=1.46, mat=STEEL, trim="#f3ba65")
    # Keep the eye-height axis along the exposed fore or aft aisle, off the inboard screen.
    for e in (1, -1):
        for z in (5.4, 3.9, 2.4):
            for x in (-2.6, -0.9):
                cant = 41 if team == 1 and e > 0 else 34
                yaw = (cant * -side if e > 0 else 180 + cant * side) % 360
                s.team_spawn(team, g.point((x * -side, DY + 0.06, e * z)), yaw=yaw)
    # launch pads: three on the fore deck, three aft; level, on plinths
    for z in (21.3, -21.3):
        for x in (-5.0, 0.0, 5.0):
            pad_on(g.point((x, DY, z)), 30.0)
        for x in (-7.9, 7.9):
            caged_lamp(g, (x, DY, z + (5.2 if z > 0 else -5.2)))
    loot(g, (5.0, DY + 0.06, 0.0)); loot(g, (-5.0, DY + 0.06, 0.0)); loot(g, (3.0, DY + 1.35, 29.6))
    # gangway from the fore deck down to the sand on the inboard side
    gz = 25.0
    x0 = -o * 9.3
    beam(g, (x0, DY + 1.2, gz), (x0 - o * 15.5, 0.25, gz), 2.4, 0.22, WOOD)
    B(g, 2.6, 1.35, 2.2, (x0 + o * 1.2, DY, gz), TREAD, collide="box")
    add(g, mf.stairs(2.2, 1.35, 2.6).rotate(y=-90 * o).move(x0 + o * 3.8, DY, gz), TREAD, None, "mesh")
    for sgn in (-1, 1):
        beam(g, (x0, DY + 2.2, gz + sgn * 1.2), (x0 - o * 15.5, 1.25, gz + sgn * 1.2), 0.07, 0.07, TRIM, YELLOW,
             collide=None, shadows=False, hung=True)
    return g


def build_shed(team, x, z, yaw, tint):
    """A sheltered, open-air TDM muster court with an offset exit on each side."""
    y = float(prof(z)) + 0.05
    g = s.group((x, y, z), yaw=yaw)
    B(g, 23.0, 0.5, 24.0, (0, -0.32, 2.2), CONC, (0.95, 0.93, 0.9), bevel=0.04)
    north_west = team == 1 and z > 0
    h = 5.5 if north_west else 4.25
    B(g, 14.8, h, 0.36, (0, 0.18, -6.6), CORR, tint, grad=0.74)
    B(g, 17.1, 6.5 if north_west else h, 0.36, (0, 0.18, 8.5), CORR, tint, grad=0.74)
    for side in (-1, 1):
        B(g, 0.36, h, 9.9, (side * 7.2, 0.18, -1.65), CORR, tint, grad=0.74)
        # The northwest start sits below a raised cutting bed. Its down-yard wing is taller.
        wing_height = 7.1 if north_west and side == 1 else h
        B(g, 0.36, wing_height, 10.3, (side * 10.7, 0.18, 7.85), CORR, tint, grad=0.74)
        B(g, 0.55, 0.16, 9.86, (side * 7.2, 0.18 + h, -1.65), HULL, CREAM)
    deck_beacon(g, 5.0, 0.18, 6.8, tint)
    for xl, zl in ((-1.0, 0.1), (1.0, 0.1), (0.0, -1.9)):
        s.team_spawn(team, g.point((xl, 0.24, zl)), yaw=g.yaw(0))
    loot(g, (-3.4, 0.24, -3.6))
    return g


# ----------------------------------------------------------------------------------------------- shore and edges
def build_shore():
    Z = SEAWALL_Z
    B(s, 1500, 5.0, 2.6, (0, 0.0, Z + 1.3), CONC, grad=0.8)                      # sea wall
    for xa, xb in ((-750, -103.5), (-88.5, -12), (12, 88.5), (103.5, 750)):       # kerb, cut at every slipway
        B(s, xb - xa, 0.22, 0.5, ((xa + xb) / 2, 5.0, Z + 0.3), CONC, (0.9, 0.88, 0.84), collide="box")
    B(s, 620, 0.3, 46.0, (0, 4.76, Z + 2.6 + 23.0), CONC, (1.0, 0.98, 0.95))    # apron slab (top y 5.06)
    for x, w in ((0, 22.0), (-96, 13.0), (96, 13.0)):                            # slipways
        add(s, mf.wedge(w, 3.6, 13.0).move(x, 1.42, Z - 6.4), CONC, (0.93, 0.9, 0.86), "mesh")
        s.route((x, 1.75, Z - 12.0), (x, 4.95, Z - 0.3), width=min(w - 2.0, 8.0))
        s.route((x, 5.1, Z + 0.2), (x, 5.1, Z + 5.0), width=min(w - 2.0, 8.0))
    for sx in (-1, 1):                                                           # winches hauling the bow
        g = s.group((sx * 15.0, 5.06, Z + 10.0))
        B(g, 4.6, 0.5, 5.0, (0, 0, 0), STEEL, bevel=0.08)
        add(g, mf.cylinder(1.5, 3.4, 12).rotate(z=90).move(1.7, 2.1, 0), RUST, (0.9, 0.82, 0.76), "mesh")
        for e in (-1, 1):
            B(g, 0.35, 3.2, 3.6, (e * 2.0, 0.5, 0), HULL, YELLOW, bevel=0.06)
        hw = np.array(BOWG.point((sx * 17.0, 21.5, 27.0)))
        beam(s, g.point((0, 3.4, -1.0)), hw, 0.09, 0.09, STEEL, collide=None, shadows=False, hung=True)
    # sheds behind the back fence (skyline only); site huts along the fence are the apron's cover
    for i, (x, z, w, d, h, tint) in enumerate(((-180, 232, 34, 16, 9.5, (0.78, 0.86, 0.9)), (-60, 234, 30, 18, 11.0, (1, 0.96, 0.9)),
                                                 (58, 231, 24, 14, 8.5, (0.9, 0.78, 0.66)), (166, 233, 30, 18, 10.5, (1, 0.95, 0.88)),
                                                 (-290, 234, 30, 18, 11.0, (0.74, 0.8, 0.9)), (290, 234, 34, 18, 10.0, (0.86, 0.84, 0.8)))):
        B(s, w, h, d, (x, 5.0, z), CORR, tint, grad=0.75, collide=None)
        roof = mf.extrude_xy([(-w / 2 - 0.6, 0), (w / 2 + 0.6, 0), (0, 2.6 + 0.04 * w)], d + 1.0).move(x, 5.0 + h, z)
        roof.box_uv(); roof.set_color(tuple(c * 0.82 for c in tint))
        s.add(roof, CORR, collide=None)
    for i, (x, yw, two) in enumerate(((-200, 2, True), (-158, -3, False), (-70, 4, True), (-34, 0, False), (40, -2, True),
                                      (84, 3, True), (132, 0, False), (176, -4, True), (214, 2, False))):
        hg = huts((x, 5.11, 211.2), yw, cols=(CREAM, BLUEGREY) if i % 2 else (BLUEGREY, CREAM), two=two)
        LOOT.append((x + 7.5, 5.12, 208.6)) if i % 3 == 0 else None
    B(s, 1500, 7.5, 0.6, (0, 5.0, 216.4), CORR, (0.7, 0.72, 0.72), grad=0.8)      # back fence = the north edge
    # The forward apron is the harbour watch's arrival court, between the bow-hauling winches.
    # An open centre accommodates every warm-up offset and leads directly to the slipway.
    wg = s.group((WARM[0], 5.06, WARM[1]))
    for x in (-5.5, 5.5):
        B(wg, 0.24, 0.028, 16.0, (x, 0.025, 0.5), TRIM, YELLOW, collide=None)
    for x in (-10.2, 10.2):
        B(wg, 1.2, 0.11, 13.0, (x, 0.015, 1.5), STEEL)
        deck_beacon(wg, x, 0.12, 3.2, BLUEGREY)
    # east and west plot walls down the beach, sheet piling out through the shallows
    for sx in (-1, 1):
        B(s, 0.6, 8.0, 352.0, (sx * 236.6, -1.5, Z - 176.0), CORR, (0.72, 0.74, 0.72), grad=0.75)
        B(s, 1.2, 2.6, 352.0, (sx * 236.2, -1.2, Z - 176.0), CONC, (0.9, 0.88, 0.85))
        B(s, 0.7, 6.0, 106.0, (sx * 236.6, -1.6, -205.5), CORR, (0.6, 0.45, 0.37), grad=0.7)
        B(s, 1.1, 0.3, 106.0, (sx * 236.6, 4.4, -205.5), WOOD, (0.7, 0.66, 0.62))
    # south edge: an oil-containment boom on float drums between pile dolphins
    for x in np.arange(-231.0, 232.0, 7.0):
        add(s, mf.cylinder(0.5, 5.6, 5).rotate(z=90).move(x + 2.8, -0.22, -253.0), FAR, jit(ORANGE, 0.06), None)
    for x in (-236, -157, -78, 0, 78, 157, 236):
        for dx, dz in ((0, 0), (1.0, 0.6), (-0.6, 0.9)):
            B(s, 0.5, 5.4, 0.5, (x + dx, -1.6, -253.6 + dz), WOOD, jit((0.62, 0.58, 0.54), 0.12), yaw=30 * dx)
        B(s, 0.5, 0.4, 0.5, (x, 3.8, -253.6), LAMP, collide=None, shadows=False)
    for (cx, cz, w, d) in ((-237.5, -18, 2, 480), (237.5, -18, 2, 480), (0, -254.5, 480, 2), (0, 217.8, 480, 2)):
        s.box_collider((cx, 70, cz), (w, 160, d), layer="player", name="edge wall")
    # the bay: one closed arc of hills from the west headland round the north to the east headland
    for R, hmax, seed, k in ((1150, 80, 3, 0.9), (1500, 150, 5, 1.0)):
        th = np.radians(np.linspace(-118, 118, 49))
        taper = np.clip((np.radians(118) - np.abs(th)) / np.radians(24), 0, 1) ** 0.7
        hs = (10 + hmax * (0.45 + 0.55 * np.array([mf.noise.fbm2(a * 3.0, seed * 3.1, 3, seed=seed) for a in th]))) * taper + 0.5
        P, I = [], []
        for a, h in zip(th, hs):
            P += [(R * math.sin(a), -2.0, R * math.cos(a)), ((R + 60) * math.sin(a), float(h), (R + 60) * math.cos(a))]
        for i in range(len(th) - 1):
            a = 2 * i
            I += [(a, a + 1, a + 3), (a, a + 3, a + 2)]
        m = mf.from_triangles(np.array(P, float), np.array(I), smooth=False)
        c = m.P[m.I].mean(1); n = m.face_normals()
        if (n * -c).sum(1).mean() < 0:
            m.flip()
        m.set_color((0.62 * k, 0.73 * k, 0.83 * k))
        s.add(m, HILL, collide=None, shadows=False)


# ----------------------------------------------------------------------------------------------- distant fleet
def far_ship(x, z, length, col, house=True, yaw=0.0, cut=False):
    """Neighbouring plots. Sunk a metre into the beach on a dark sand berm, own no-shadow bucket (LESSONS C5)."""
    g = s.group((x, float(prof(z)) - 1.0, z), yaw=yaw)
    L = length
    st = [(-L / 2, [(9.0, 0.0), (16.0, 7.0), (18.0, 23.0)]), (-L / 2 + 26, [(18.0, 0.0), (21.0, 2.0), (21.0, 23.0)]),
          (L / 2 - 34, [(18.0, 0.0), (21.0, 2.0), (21.0, 23.0)])]
    if not cut:
        st += [(L / 2 - 10, [(6.0, 0.0), (10.0, 4.0), (14.0, 25.0)]), (L / 2, [(0.3, 3.0), (1.0, 8.0), (3.0, 25.0)])]
    hull_loft(g, st, [(-1, 12.0, 3, ANTIFOUL, 1), (12.0, 26.0, 2, col, 1)], cap_first=col, cap_last=col, collide=None, mat=FAR)
    m = mf.prism(deck_poly(st), 0.3, y0=22.8); m.set_color(pc("#6b4a3a")); g.add(m, FAR, collide=None, shadows=False)
    berm = mf.prism([(-27, -L / 2 - 6), (27, -L / 2 - 6), (27, L / 2 + 4), (-27, L / 2 + 4)], 1.5, y0=0.4)
    berm.set_color((0.6, 0.57, 0.54)); g.add(berm, SAND, collide=None, shadows=False)
    if house:
        B(g, 28, 13, 12, (0, 23, -L / 2 + 20), FAR, WHITE, collide=None)
        B(g, 7, 9, 6, (0, 36, -L / 2 + 22), FAR, col, collide=None)
        B(g, 0.5, 10, 0.5, (0, 36, -L / 2 + 15), FAR, WHITE, collide=None)


# ----------------------------------------------------------------------------------------------- assemble
WARM = (-2.5, 206.5)
STERNG = build_stern()
BOWG = build_bow()
ao_on[0] = True
# props in the six cuts (centre line). Middle Cut chicane: two 13.5 m bulkhead panels, staggered, so the ground
# route under the felled jib is an S-bend and the cut is not a 470 m corridor from wall to wall.
g = panel((9.0, gy(9, -9), -9.0), 90, w=14.5, h=13.5); loot(g, (-3.0, 0.3, -4.0))
s.scoreboard(g.point((0, 4.8, -.88)), g.yaw(180), 10, height=3.2, mat=STEEL, trim="#f3ba65")
g = panel((-9.0, gy(-9, 9), 9.0), 270, w=14.5, h=13.5); loot(g, (-3.0, 0.3, -4.0))
bundle((0.5, gy(0.5, 0.5), 0.5), 40, seed=5)
gas_rack((15.5, gy(15.5, 14), 14.0), 20)
hull_block((-14.0, gy(-14, -12), -12.0), 80, seed=91)
pipes((6.0, gy(6, -62), -62.0), 82, n=3)
plate_wall((-10.0, gy(-10, -60), -60.0), 100, 12.0, 3.6, 31)
g, top = stack((-7.0, gy(-7, 61), 61.0), 4, n=2, seed=2); loot(g, (0.0, top + 0.05, 0.0))
lifeboat((10.0, gy(10, 58), 58.0), 110, roll=14)
plate_wall((12.0, gy(12, 66), 66.0), 80, 11.0, 1.3, 32)
g = panel((-10.0, gy(-10, -119), -119.0), 97, w=12.0, h=8.5)
for _x, _z in ((-4.0, -117.7), (1.9, -122.8), (7.0, -117.0)):
    B(s, 4.6, 0.13, 4.6, (_x, gy(_x, _z) - 0.08, _z), CONC, (0.78, 0.70, 0.62), bevel=0.03)
    LOOT.append((_x, gy(_x, _z) + 0.11, _z))
for _x, _z in ((-7.1, -126.8), (8.9, -126.2)):
    caged_lamp(s, (_x, gy(_x, _z), _z))
    s.light((_x, gy(_x, _z) + 1.34, _z), "#ffc88f", intensity=4.0, range=13)
plate_wall((11.0, gy(11, -121), -121.0), 75, 10.0, 1.3, 33)
g, top = stack((9.0, gy(9, 116), 116.0), 172, n=2, seed=3); loot(g, (0.0, top + 0.05, 0.0))
plate_wall((-11.0, gy(-11, 114), 114.0), 95, 12.0, 3.2, 34)
sheet_piles((9.0, gy(9, -174), -174.0), 84, 12.0, 35)
for _x, _z in ((0, -62), (0, 61), (0, -119), (0, 116), (0, 0), (0, -174)):
    reg(_x, _z, 20.0)
build_gantry(); build_funnel(); build_tanks(); build_trawler()
build_hall(); build_boilers(); build_racks(); build_jetty()
cg = crawler_crane((-92.0, gy(-92, 76), 76.0), 205, col=pc("#d9742a")); loot(cg, (4.5, 0.25, 2.0))
cg = crawler_crane((74.0, gy(74, -96), -96.0), 20, col=YELLOW); loot(cg, (4.5, 0.25, 2.0))
BOXMODE[0] = "mesh"
NCONN = (connective(-1, 41), connective(1, 77))
BOXMODE[0] = "box"
ao_on[0] = False
build_coaster(-1, 1, BLUEGREY)
build_coaster(1, 2, CGREEN)
SHEDG = []
for _team, _rows in SHEDS.items():
    for _i, (_x, _z, _yw) in enumerate(_rows):
        SHEDG.append(build_shed(_team, _x, _z, _yw, (0.72, 0.8, 0.9) if _team == 1 else (0.78, 0.9, 0.8)))
build_shore()
far_ship(-336, 30, 190, pc("#35506a"))
far_ship(322, -24, 150, pc("#5a3030"), cut=True)
far_ship(-500, -30, 230, pc("#6a3a2a"), house=True, yaw=4)
far_ship(476, 30, 210, pc("#2f4a44"), yaw=-3)
far_ship(-700, 0, 200, pc("#4a4a52"), cut=True)
far_ship(668, -20, 240, pc("#6b3b2b"))
far_ship(900, 10, 220, pc("#3b4a5a"), yaw=5)
far_ship(-940, -10, 230, pc("#5a3a30"), yaw=-4)

# ----------------------------------------------------------------------------------------------- gameplay
for p, spd in PADS:                                                 # hold pads: up through the open hatch
    pad_on(p, spd, radius=1.6, plinth=0.35)
for x, z in YARD_PADS:                                              # yard pads: up to glide height
    top = max(gy(x + 2.2 * math.cos(a), z + 2.2 * math.sin(a)) for a in np.arange(0, 6.28, 0.52))
    pad_on((x, top - 0.05, z), 35.0, radius=1.6, plinth=0.22, mat=CONC)
for x, z in HEAL_PTS:                                               # health stations: mid-risk spots between compounds
    station_on(x, z)
s.health_station(STERNG.point((-17.0, 8.06, -9.0)), mat=STEEL)
s.health_station(BOWG.point((16.0, 9.06, 6.0)), mat=STEEL)

for x, z, yw in FFA_PTS:
    s.spawn((x, gy(x, z) + 0.12, z), yaw=yw)
for sx in (-1, 1):                                                  # ground caches along the hull sides and in the open
    for z in np.arange(BZ0 + 14, SEAWALL_Z - 10, 31.0):
        for x in (30.0, 64.0, 98.0, 132.0, 166.0, 216.0):
            gloot(sx * (x + 5.0 * math.sin(z * 0.7 + x)), z + 6.0 * math.cos(x * 0.3 + sx), pad=3.6)
for _x, _z, _yw in FFA_PTS:                                          # every FFA start has a cache within reach
    if not any(math.hypot(_x - p[0], _z - p[2]) < 34 for p in LOOT):
        for _rr, _aa in ((10, 3.9), (10, 2.4), (12, 5.2), (14, 3.1), (14, 0.9), (18, 4.4), (22, 2.0), (26, 5.6), (30, 1.2)):
            if gloot(_x + _rr * math.sin(_aa), _z + _rr * math.cos(_aa), pad=3.0):
                break
LOOT += [(WARM[0] + 3.0, 5.12, WARM[1] + 2.0)]
for p in LOOT:
    s.loot(p)

s.warmup((WARM[0], 5.12, WARM[1]), yaw=174)
s.kill_floor(-14)
s.team_launch(pods=False)
s.camera_far(2000)
s.map_bounds = ([-BX - 8.0, -16.0, BZ0 - 8.0], [BX + 8.0, 86.0, 222.0])

# ----------------------------------------------------------------------------------------------- light and sky
e = s.env
e.sun(azimuth=art.SUN[0], elevation=art.SUN[1], color="#ff9466", intensity=1.12, shadowStrength=0.70)
e.sky(mode="panorama", panorama="sky/panorama.jpg", energy=1.0, yaw=0.0, sunGlow=0.0, sunRadius=0.7, zenith="#170918", horizon="#d8283a", nadir="#12081a", hazeColor="#a01c34", clouds=0.0)
e.ambient(sky="#8f6a9c", equator="#a8707c", ground="#2f8a90")
e.fog(density=0.0009, color="#7c1f38")
e.reflections(1.0); e.data["reflections"]["probe"] = [0.0, 90.0, 0.0]
e.light_pool(max=6, distance=70)


# ================================================================================================= THE SECOND COAT: everything below only adds
from mapforge.raycast import BVH  # noqa: E402
SLUG = "last-berth"; UP = np.array([0.0, 1.0, 0.0])
INK, BLOOD, RED2, EMBER, GOLD, BONE, DEEP, CYAN, TEAL2, WINE, PLUM = "#0a0812", "#b0152f", "#ff3a30", "#ff8a3e", "#ffc24a", "#f3e6c8", "#12525c", "#3df5e0", "#1f8f94", "#3c0d24", "#4a3a6c"
OUT = os.path.join(ck.HERE, "build", SLUG); os.makedirs(OUT, exist_ok=True)
AO = "--no-ao" not in sys.argv


def fold(pairs):
    """Paint variants of one texture become that texture: tint goes into the vertex colors, the tile size into the uv."""
    for a, b in pairs:
        i = s.material(a)
        for it in s.items:
            if it.mat == i and it.mesh is not None:
                it.mesh.UV = it.mesh.UV * np.float32(b.tile / a.tile) if a.mapping == "uv" and a.tile else it.mesh.UV
    ck.merge_variants(s, pairs)


def quad_grid(P, close=False):
    """(n, m, 3) grid to one quad per cell with its own corners: (cells, 4, 3)."""
    Q = np.roll(P, -1, 1) if close else P[:, 1:]; A = P if close else P[:, :-1]
    return np.stack([A[:-1], A[1:], Q[1:], Q[:-1]], 2)


def cells_mesh(Q, N, col, uv=None):
    n = len(Q); V = Q.reshape(-1, 3); I = (np.arange(n)[:, None, None] * 4 + np.array([[0, 1, 2], [0, 2, 3]])).reshape(-1, 3); f = np.cross(V[I[:, 1]] - V[I[:, 0]], V[I[:, 2]] - V[I[:, 0]]); NN = N.reshape(-1, 3); I = np.where(((f * NN[I[:, 0]]).sum(1) < 0)[:, None], I[:, ::-1], I)
    m = mf.Mesh(V, I, NN, V[:, [0, 1]] / 3.0 if uv is None else uv); m.C[:, :3] = np.float32(np.repeat(col, 4, 0)); return m


def skin(c, P, N, col, solid=None, close=True, key="paint", every=(1, 1)):
    """A patchwork skin from a grid of points and normals; the collider may skip rings."""
    n, m = P.shape[:2]; Q, QN = quad_grid(P, close).reshape(-1, 4, 3), quad_grid(N, close).reshape(-1, 4, 3); c.B(key, cells_mesh(Q, QN, np.asarray(col).reshape(-1, 3)))
    if solid:
        k = sorted(set(range(0, n, every[0])) | {n - 1}); q = P[k][:, ::every[1]]; g = quad_grid(q, close).reshape(-1, 4, 3); gn = quad_grid(N[k][:, ::every[1]], close).reshape(-1, 4, 3); s.add(cells_mesh(g, gn, np.ones((len(g), 3))), c.mat["paint"], collide="mesh", visible=False, hung=True)


def limb(c, pts, w, seed, side, solid=True, n=34, seg=8, bands=(TEAL2, DEEP, TEAL2, "#2a6f8c"), sign=1.0, suck=True):
    """A tentacle bent from hull plate: patches, weld seams, two rows of glowing suckers on the under side."""
    r = np.random.default_rng(seed); p = np.asarray(spline(pts, 0.5)); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; t = np.linspace(0, 1, n + 1); C = np.stack([np.interp(t * L[-1], L, p[:, k]) for k in range(3)], 1); T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
    S = np.asarray(side, float); W = np.interp(t, w[0], w[1]); under = np.cross(T, S) * sign; under /= np.linalg.norm(under, axis=1, keepdims=True); a = 2 * np.pi * np.arange(seg) / seg
    N = np.cos(a)[None, :, None] * under[:, None] + np.sin(a)[None, :, None] * S[None, None]; P = C[:, None] + N * W[:, None, None]; col = np.zeros((n, seg, 3))
    for i in range(n):
        for j in range(seg):
            belly = j in (0, seg - 1); q = r.random(); k = bands[(i // 3) % len(bands)]; k = ("#d8b49a" if i % 2 else "#c79c8c") if belly else (RED2 if q < 0.07 else GOLD if q < 0.11 else "#8a4a52" if q < 0.18 else BONE if q < 0.21 else k); col[i, j] = rgb(k) * (0.90 + 0.16 * r.random())
    skin(c, P, N, col, solid, every=(2, 2))
    for i in range(3, n, 7):                                                                     # weld seams
        ring = C[i] + N[i] * (W[i] * 1.035); d = T[i] * 0.13; c.B("paint", cells_mesh(quad_grid(np.stack([ring - d, ring + d]), True).reshape(-1, 4, 3), quad_grid(np.stack([N[i], N[i]]), True).reshape(-1, 4, 3), np.tile(rgb(INK), (seg, 1))))
    if suck:
        step = 1.0; x = L[-1] * 0.10
        while x < L[-1] * 0.985:
            k = [np.interp(x, t * L[-1], v) for v in (C[:, 0], C[:, 1], C[:, 2])]; ww = float(np.interp(x, t * L[-1], W)); q = int(np.clip(x / L[-1] * n, 0, n - 1)); u, tt = under[q], T[q]
            for e in ((-1, 1) if ww > 1.35 else ((-1,) if (q // 1) % 2 else (1,))):
                nn = unit(u * 0.86 + S * 0.51 * e); o = np.array(k) + nn * ww * 0.955; rr = ww * 0.33; ax, ay = tt, np.cross(nn, tt); b = np.arange(6) / 6 * 2 * math.pi
                for z, (rad, colr, key) in enumerate(((rr * 1.35, INK, "paint"), (rr, CYAN if (int(x) + (e > 0)) % 5 else GOLD, "glow"))[0 if ww > 1.6 else 1:]):
                    V = np.concatenate([[o + nn * (0.05 + 0.04 * z)], o + nn * (0.05 + 0.04 * z) + np.outer(np.cos(b), ax) * rad + np.outer(np.sin(b), ay) * rad]); I = np.array([[1, 1 + h, 2 + h] for h in range(1, 5)]); I = I if np.cross(V[1] - V[0], V[2] - V[0]) @ nn > 0 else I[:, ::-1]; c.B(key, mf.Mesh(V, I, np.tile(nn, (7, 1)), V[:, :2]), colr)
            x += max(1.7, ww * 1.35)
    return C, W


MANTLE = np.array([[31.5, 5.0, 5.0], [34.5, 8.6, 8.6], [38.5, 11.6, 11.8], [43.0, 12.6, 13.4], [49.0, 12.9, 13.9], [55.0, 12.4, 13.2], [60.5, 10.6, 11.2], [65.0, 7.6, 8.0], [68.0, 4.0, 4.2], [69.2, 0.6, 0.6]])


def head_r(y):
    return np.interp(y, MANTLE[:, 0], MANTLE[:, 1]), np.interp(y, MANTLE[:, 0], MANTLE[:, 2])


def kraken(c):
    r = np.random.default_rng(8); Y = MANTLE[:, 0]; Y = np.sort(np.r_[Y, (Y[1:-2] + Y[2:-1]) / 2]); m = 22; a = 2 * np.pi * np.arange(m) / m; rx, rz = head_r(Y); P = np.stack([rx[:, None] * np.sin(a)[None], np.repeat(Y[:, None], m, 1), rz[:, None] * np.cos(a)[None]], -1)
    dy = np.gradient(Y); sl = -np.gradient((rx + rz) / 2) / np.maximum(dy, 1e-6); N = np.stack([np.repeat(np.sin(a)[None], len(Y), 0), np.repeat(sl[:, None], m, 1), np.repeat(np.cos(a)[None], len(Y), 0)], -1); N /= np.linalg.norm(N, axis=2, keepdims=True); col = np.zeros((len(Y) - 1, m, 3)); block = {}
    for i in range(len(Y) - 1):
        for j in range(m):
            key = (i // 2, (j + (i // 2) % 2) // 2); q = block.setdefault(key, r.random()); k = RED2 if q < 0.09 else GOLD if q < 0.14 else BONE if q < 0.20 else "#8a4a52" if q < 0.30 else TEAL2 if q < 0.62 else DEEP if q < 0.84 else "#2a6f8c"; col[i, j] = rgb(k) * (0.92 + 0.14 * r.random())
    skin(c, P, N, col, True, every=(2, 2))
    for i in range(0, len(Y) - 1, 2):                                                            # rivet seams between the plates
        for j in range(m):
            if (j + (i // 2) % 2) % 2 == 0 and 1 < i < len(Y) - 3:
                c.rod(P[i, j] + N[i, j] * 0.05, P[min(i + 2, len(Y) - 1), j] + N[min(i + 2, len(Y) - 1), j] * 0.05, 0.10, INK, 3)
        if 1 < i < len(Y) - 3:
            ring = P[i] + N[i] * 0.06; c.B("paint", cells_mesh(quad_grid(np.stack([ring - UP * 0.10, ring + UP * 0.10]), True).reshape(-1, 4, 3), quad_grid(np.stack([N[i], N[i]]), True).reshape(-1, 4, 3), np.tile(rgb(INK), (m, 1))))
    for sx in (-1, 1):                                                                           # a face on either side: it watches both beaches
        for sz in (-1, 1):
            y0 = 49.0; th = math.radians(20.5) * sz; hx, hz = head_r(y0); p = np.array([sx * hx * math.cos(th), y0, hz * math.sin(th)]); n = unit([sx, -0.24, 0.20 * sz]); E = frame(p + n * 0.2, n); R = 4.25
            ball = mf.sphere(R, 16, 10).scale(1, 1, 0.55).transform(E); c.B("paint", ball.select(ball.face_normals() @ n > 0.05), BONE, collider=mf.icosphere(R * 0.95, 1).scale(1, 1, 0.6).transform(E)); on = lambda u, v, k: p + n * 0.2 + E[:3, 0] * u + E[:3, 1] * v + n * 0.55 * math.sqrt(max(0.0, (R * k) ** 2 - u * u - v * v))  # noqa: E731,B023
            def patch(fu, fv, k, colr, key, m_=18):
                b_ = np.arange(m_) / m_ * 2 * math.pi; V = np.array([on(0, 0, k)] + [on(fu * q * math.cos(v), fv * q * math.sin(v), k) for q in (0.55, 1.0) for v in b_]); I = np.array([[0, 1 + h, 1 + (h + 1) % m_] for h in range(m_)] + [x for h in range(m_) for x in ([1 + h, 1 + m_ + h, 1 + m_ + (h + 1) % m_], [1 + h, 1 + m_ + (h + 1) % m_, 1 + (h + 1) % m_])]); f = np.cross(V[I[:, 1]] - V[I[:, 0]], V[I[:, 2]] - V[I[:, 0]]) @ n; I = np.where((f < 0)[:, None], I[:, ::-1], I); c.B(key, mf.Mesh(V, I, np.tile(n, (len(V), 1)), V[:, :2]), colr)
            patch(3.45, 3.45, 1.03, INK, "paint"); patch(3.0, 3.0, 1.055, GOLD, "glow"); patch(1.9, 1.9, 1.075, "#fff0a8", "glow"); patch(2.45, 0.72, 1.10, INK, "paint", 12)
            lid = mf.sphere(R * 1.13, 16, 10).scale(1, 1, 0.60).transform(E); tilt = unit(UP + np.array([0, 0, -sz]) * 0.44); keep = (lid.P[lid.I].mean(1) - p) @ tilt > R * 0.30; c.B("paint", lid.select(keep), "#8a2f4a")
            c.soft(p + n * 3.4, 10.5, GOLD, 0.30, normal=n); c.lamp(p + n * 7.0 - UP * 2.0, GOLD, 9.0, 34.0)
            o = p + tilt * (R * 0.62) + n * 1.3; v = unit(np.cross(tilt, n)); c.B("paint", mf.box(9.4, 1.5, 1.9, 0.25).move(0, -0.75, 0).transform(np.block([[np.stack([v, tilt, n], 1), o[:, None]], [np.zeros((1, 3)), np.ones((1, 1))]])), INK)
        for k, z0 in enumerate((-6.4, -3.8, -1.3, 1.3, 3.8, 6.4)):                               # a beard of short arms
            q = np.array([sx * (head_r(38.0)[0] * math.sqrt(max(0.05, 1 - (z0 / head_r(38.0)[1]) ** 2)) - 0.5), 38.0, z0]); drop = 6.0 + 1.6 * ((k * 5) % 3); pts = [q, q + [sx * 1.9, -drop * 0.35, 0.3 * z0 / 3], q + [sx * 1.5, -drop * 0.72, 0.6 * math.sin(k * 2.1)], q + [sx * 3.0, -drop * 0.95, 1.0 * math.cos(k * 1.3)], q + [sx * 4.1, -drop * 0.72, 1.2 * math.cos(k * 1.3)]]
            limb(c, pts, ([0, 1], [0.95, 0.22]), 60 + k, [0, 0, 1.0], False, 8, 4, (TEAL2, "#2a6f8c"), -sx, False)
    # the hat: somebody's funnel
    H = frame([1.2, 66.2, -0.6], unit([0.20, 1.0, -0.13])); T_ = H @ np.array([[1, 0, 0, 0], [0, 0, -1, 0], [0, 1, 0, 0], [0, 0, 0, 1.0]]); hat = lambda mesh, y: mesh.move(0, y, 0).transform(T_)  # noqa: E731
    c.B("paint", hat(mf.cylinder(10.4, 0.7, 22), 0.0), "#2d2640", "mesh")
    for k, (y, h, colr) in enumerate(((0.7, 2.2, RED2), (2.9, 3.0, INK), (5.9, 1.3, BONE), (7.2, 3.4, INK), (10.6, 0.9, RED2))):
        c.B("paint", hat(mf.cylinder(6.6 + 0.10 * y, h, 20, r_top=6.6 + 0.10 * (y + h)), y), {INK: "#2d2640"}.get(colr, colr), "mesh" if k in (0, 1, 2, 3, 4) else None)
    c.B("paint", hat(mf.torus(7.75, 0.42, 20, 6), 11.5), GOLD); top = (T_ @ np.array([0, 12.2, 0, 1.0]))[:3]; c.soft(top, 7.5, EMBER, 0.50, normal=H[:3, 2])
    for k, (h, rad) in enumerate(((3.0, 1.7), (6.2, 2.3), (10.0, 1.9))):                         # it still smokes
        q = top + H[:3, 2] * h + np.array([1.4 * math.sin(k * 2), 0, 1.0 * k]); b = mf.icosphere(rad, 1); b.C[:, :3] = np.where((b.P[:, 1] < -0.1 * rad)[:, None], rgb("#a02038"), rgb("#2b1c34")); c.B("cloth", b.move(*q))
    for sz in (-1, 1):                                                                           # anchors for earrings
        y0 = 43.0; q = np.array([0, y0, sz * (head_r(y0)[1] + 0.7)]); c.B("paint", mf.torus(1.6, 0.26, 12, 5).rotate(z=90).move(*(q - UP * 1.2)), GOLD); a0 = q - UP * 2.8
        A = np.array([0, 0, 1.0])
        for p0, p1, w in ((a0, a0 - UP * 6.2, 0.42), (a0 - UP * 1.3 - A * 1.9, a0 - UP * 1.3 + A * 1.9, 0.30)):
            c.rod(p0, p1, w, BONE, 6, "box")
        arc_ = [a0 - UP * 6.0 + A * 2.9 * math.sin(v) + UP * 2.9 * (1 - math.cos(v)) for v in np.linspace(-1.25, 1.25, 7)]
        for p0, p1 in zip(arc_[:-1], arc_[1:]):
            c.rod(p0, p1, 0.40, BONE, 6, "box")
        for e in (0, -1):
            tip_ = arc_[e]; o = np.sign((tip_ - a0) @ A); c.B("paint", mf.Mesh([tip_ + A * o * 1.1 + UP * 0.9, tip_ - A * o * 1.0 + UP * 1.1 + [0.35, 0, 0], tip_ - A * o * 0.3 - UP * 0.9, tip_ - A * o * 1.0 + UP * 1.1 - [0.35, 0, 0]], [[0, 1, 2], [0, 2, 3], [0, 3, 1], [1, 3, 2], [0, 2, 1], [0, 3, 2], [0, 1, 3], [1, 2, 3]], None, None), RED2)
    gates = []
    for k, az in enumerate((26, 56, 124, 152, 206, 236, 304, 331)):                              # eight arms over the ship; each one ends in a ring to fly through
        d = np.array([math.sin(math.radians(az)), 0, math.cos(math.radians(az))]); side = np.cross(UP, d); hy = 18.0 + (1.0 if k % 2 else 0.0); lift = (0.0, 1.5, -0.5, 1.0)[k % 4]; q = [(5.5, 35.5), (14.0, 39.5 + lift), (26.0, 44.0 + lift), (37.5, 42.5 + lift), (46.0, 34.5), (50.4, 26.5)]
        for f in np.radians(np.linspace(-78, -78 - 322, 13)):
            u = (math.radians(-78) - f) / math.radians(322); R = 11.0 - 2.2 * u; q.append((62.0 + R * math.sin(f), hy + R * math.cos(f)))
        limb(c, [d * x + UP * y for x, y in q], ([0, 0.12, 0.42, 0.55, 1], [3.3, 2.7, 1.75, 1.25, 0.34]), 20 + k, side, True, 32, 8, sign=-1.0); gates.append(d * 62 + UP * hy)
    # the ninth holds a boat up to have a better look at it
    limb(c, [np.array(q, float) for q in ((4, 38, 7), (9.5, 44.5, 15.5), (14, 51, 22), (17, 57, 27), (17.8, 61.0, 29.4), (15.6, 62.0, 30.6), (14.2, 62.0, 27.4), (16.6, 62.0, 25.2), (18.6, 62.1, 27.2))], ([0, 0.15, 0.6, 1], [2.9, 2.3, 1.25, 0.45]), 40, unit([0.83, 0, -0.55]), True, 26, 8, sign=-1.0)
    boat(c, np.array([16.4, 63.0, 27.6]), 24.0, 6.6, 15.0); return gates


def boat(c, p, yaw, w, L, hull=RED2, solid=True):
    """An open launch: hull, deck you can stand on, gunwale to hide behind, a mast with a lantern."""
    R = frame(p, [math.sin(math.radians(yaw)), 0, math.cos(math.radians(yaw))]); st = [(-0.5, 0.62, 0.3), (-0.3, 0.95, 0.0), (0.05, 1.0, 0.0), (0.32, 0.72, 0.25), (0.5, 0.06, 1.0)]; G = []
    for z, k, y in st:
        G.append([[-w / 2 * k, 2.9 + 0.3 * y, z * L], [-w / 2 * k * 0.88, 1.2 + 0.3 * y, z * L], [-w / 2 * k * 0.42, y * 0.9, z * L], [w / 2 * k * 0.42, y * 0.9, z * L], [w / 2 * k * 0.88, 1.2 + 0.3 * y, z * L], [w / 2 * k, 2.9 + 0.3 * y, z * L]])
    G = np.array(G) @ R[:3, :3].T + R[:3, 3]; Q = quad_grid(G).reshape(-1, 4, 3); f = np.cross(Q[:, 1] - Q[:, 0], Q[:, 3] - Q[:, 0]); mid = p + UP * 2.6; f = np.where((((Q.mean(1) - mid) * f).sum(1) < 0)[:, None], -f, f); f /= np.maximum(np.linalg.norm(f, axis=1, keepdims=True), 1e-9); col = np.array([rgb((BONE, hull, "#7a1026", hull, BONE)[k % 5]) for k in range(len(Q))])
    c.B("cloth", cells_mesh(Q, np.repeat(f[:, None], 4, 1), col)); s.add(cells_mesh(Q, np.repeat(f[:, None], 4, 1), col), c.mat["paint"], collide="mesh", visible=False, two_sided=True, hung=True)
    q = lambda x, y, z: (R @ np.array([x, y, z, 1.0]))[:3]  # noqa: E731
    c.slab(q(0, 1.55, -0.06 * L), (w * 0.80, 0.25, L * 0.74), "#c48a5c", yaw=yaw); c.slab(q(0, 2.35, -0.28 * L), (w * 0.62, 1.35, 1.7), GOLD, yaw=yaw); c.slab(q(-w * 0.16, 2.2, 0.14 * L), (1.5, 1.1, 1.5), TEAL2, yaw=yaw + 14); c.rod(q(0, 1.6, 0.02 * L), q(0, 7.6, 0.02 * L), 0.16, BONE, 5, "box"); c.bead(q(0, 7.9, 0.02 * L), 0.5, CYAN); a0, a1 = q(0, 7.2, 0.02 * L), q(0, 4.9, 0.02 * L)
    c.B("cloth", mf.Mesh([a0, a1, q(0, 6.0, -0.30 * L)], [[0, 1, 2]], None, None), BLOOD)


def deck(c, p, yaw, w, d, col, hang, cell=7):
    """A slung deck: slab, two painted screens to hide behind, a crate, four chains."""
    a = math.radians(yaw); f = np.array([math.sin(a), 0, math.cos(a)]); r = np.array([math.cos(a), 0, -math.sin(a)]); q = lambda x, h, z: p + r * x + UP * h + f * z  # noqa: E731
    c.slab(p, (w, 0.35, d), "#b8764e", yaw=yaw, under=col); c.slab(q(0, 0.80, d / 2 - 0.15), (w, 1.25, 0.28), col, yaw=yaw); c.slab(q(-w * 0.27, 0.80, 0.15 - d / 2), (w * 0.46, 1.25, 0.28), col, yaw=yaw); c.panel(q(0, 0.80, d / 2 + 0.01), f, w - 0.1, 1.2, cell); c.panel(q(-w * 0.27, 0.80, -d / 2 - 0.01), -f, w * 0.45, 1.2, 5); c.slab(q(w * 0.28, 0.85, -0.6), (1.4, 1.35, 1.4), GOLD, yaw=yaw + 20)
    for x in (q(-w / 2 + 0.1, 0.1, -d / 2 + 0.1), q(w / 2 - 0.1, 0.1, -d / 2 + 0.1), q(w / 2 - 0.1, 0.1, d / 2 - 0.1), q(-w / 2 + 0.1, 0.1, d / 2 - 0.1)):
        c.rod(x, min(hang, key=lambda h: np.linalg.norm((h - x)[[0, 2]])), 0.07, INK, 3)


def mine(c, x, z, y, k, ground):
    """A sea mine that floats: horns, a stitched grin, a deck on chains under it. Cover halfway up."""
    R = 3.9; p = np.array([x, y + 9.6, z]); face = unit([-x, 0, -z]); E = frame(p, face); col = ("#2f3f6a", "#8a1f3c", "#17606a", "#5a3a6c")[k % 4]; m = mf.sphere(R, 14, 10); band = np.abs(m.P[:, 1]) < 0.16 * R; m.C[:, :3] = np.where(band[:, None], rgb(BONE), rgb(col)); c.B("paint", m.move(*p), None, collider=mf.icosphere(R * 0.97, 1).move(*p))
    for i in range(12):
        y_ = 0.93 - 1.75 * (i + 0.5) / 12; a = i * 2.39996 + k; d = np.array([math.sqrt(max(0, 1 - y_ * y_)) * math.sin(a), y_, math.sqrt(max(0, 1 - y_ * y_)) * math.cos(a)])
        if d @ face < 0.62:
            c.rod(p + d * R * 0.94, p + d * (R + 0.9), 0.24, INK, 4); c.bead(p + d * (R + 1.05), 0.34, RED2 if i % 2 else CYAN)
    on = lambda u, v, lift=0.06: p + unit(E[:3, 0] * u + E[:3, 1] * v + E[:3, 2] * math.sqrt(max(0.05, 1 - u * u - v * v))) * (R + lift)  # noqa: E731
    for e in (-1, 1):
        o = on(e * 0.36, 0.33); n = unit(o - p); F = frame(o, n); b = np.arange(10) / 10 * 2 * math.pi
        for rad, colr, key, h in ((0.98, INK, "paint", 0.0), (0.60, CYAN if k % 2 else GOLD, "glow", 0.08)):
            V = np.concatenate([[o + n * (h + 0.10)], o + n * (h - 0.05) + (np.outer(np.cos(b), F[:3, 0]) + np.outer(np.sin(b), F[:3, 1])) * rad]); I = np.array([[0, 1 + q, 1 + (q + 1) % 10] for q in range(10)]); I = I if np.cross(V[1] - V[0], V[2] - V[0]) @ n > 0 else I[:, ::-1]; c.B(key, mf.Mesh(V, I, np.tile(n, (11, 1)), V[:, :2]), colr)
    U = np.linspace(-0.62, 0.62, 9); G = np.array([[on(u, -0.30 + 0.34 * u * u + dv * (1 - 0.7 * (u / 0.62) ** 2), 0.07) for u in U] for dv in (-0.17, 0.0, 0.17)]); Q = quad_grid(G).reshape(-1, 4, 3); c.B("paint", cells_mesh(Q, np.repeat((unit(face))[None, None], 4, 1).repeat(len(Q), 0), np.array([rgb(BONE) * (0.92 + 0.08 * (q % 2)) for q in range(len(Q))])))
    for q in range(9):
        c.rod(G[0, q] + face * 0.05, G[2, q] + face * 0.05, 0.07, INK, 3)
    c.rod(G[1, 0], G[1, 4] + face * 0.05, 0.06, INK, 3); c.rod(G[1, 4] + face * 0.05, G[1, 8], 0.06, INK, 3); deck(c, np.array([x, y, z]), math.degrees(math.atan2(face[0], face[2])), 6.5, 5.5, (RED2, TEAL2, GOLD, "#c05aa0")[k % 4], [p + np.array([a, -2.6, b]) for a, b in ((2.0, 2.0), (2.0, -2.0), (-2.0, 2.0), (-2.0, -2.0))], 5 + k % 3)
    q = ck.sagging(np.array([x, y - 0.2, z]), np.array([x + 3.0, ground, z + 2.0]), 0.6, 7)
    for i, (a, b) in enumerate(zip(q[:-1], q[1:])):
        c.rod(a, b, 0.09, INK, 3)


def jelly(c, p, r, col, k):
    """The tide went out and these stayed where they were. Light and nothing else: you can fly through them."""
    a = np.arange(8) / 8 * 2 * math.pi; rows = ((0.0, 1.0, 0.75), (0.34, 0.94, 0.42), (0.66, 0.74, 0.30), (0.92, 0.38, 0.34), (1.0, 0.0, 0.45)); V, C = [], []
    for h, w, al in rows:
        for j in range(8):
            V.append(p + np.array([math.cos(a[j]) * w * r, h * r * 0.82 - (0.10 * r if h == 0 and j % 2 else 0), math.sin(a[j]) * w * r])); C.append((*rgb(col), al))
    I = [x for i in range(4) for j in range(8) for x in ((i * 8 + j, i * 8 + (j + 1) % 8, (i + 1) * 8 + (j + 1) % 8), (i * 8 + j, (i + 1) * 8 + (j + 1) % 8, (i + 1) * 8 + j))]; m = mf.Mesh(np.array(V), np.array(I), None, np.zeros((len(V), 2))); m.C[:] = np.float32(np.array(C)); c.parts.setdefault("air", []).append(m); c.bead(p + UP * r * 0.35, r * 0.24, BONE); c.soft(p + UP * r * 0.2, r * 2.6, col, 0.22, n=6)
    for j in range(4):
        b = a[(j * 2) % 8]; w = np.array([math.cos(b), 0, math.sin(b)]); t = np.array([-w[2], 0, w[0]]); L = r * (2.6 + 0.9 * ((j * 3 + k) % 4)); q = [p + w * r * (0.62 + 0.16 * math.sin(3.2 * u + j + k)) + t * r * 0.22 * math.sin(4.4 * u + j * 2 + k) - UP * L * u for u in np.linspace(0, 1, 6)]; W = np.linspace(0.13, 0.02, 6) * r; P = np.array([[x - t * y, x + t * y] for x, y in zip(q, W)]).reshape(-1, 3); m = mf.Mesh(P, np.array([x for i in range(5) for x in ((2 * i, 2 * i + 1, 2 * i + 3), (2 * i, 2 * i + 3, 2 * i + 2))]), None, np.zeros((12, 2))); m.C[:, :3] = np.float32(rgb(col)); m.C[:, 3] = np.repeat(np.linspace(0.85, 0.15, 6), 2).astype(np.float32); c.parts.setdefault("air", []).append(m)


def tide(c, level, w, col, box=(-232, 232, -238, 60), grid=5.0, key="glow", lift=0.05):
    """A thread of light along the edge of the water (marching squares over the terrain)."""
    X, Z = np.arange(box[0], box[1], grid), np.arange(box[2], box[3], grid); XX, ZZ = np.meshgrid(X, Z, indexing="ij"); H = t.height_at(XX, ZZ) - level; V, I = [], []
    for i in range(len(X) - 1):
        for j in range(len(Z) - 1):
            q = [(X[i], Z[j], H[i, j]), (X[i + 1], Z[j], H[i + 1, j]), (X[i + 1], Z[j + 1], H[i + 1, j + 1]), (X[i], Z[j + 1], H[i, j + 1])]; cut = [(a[0] + (b[0] - a[0]) * a[2] / (a[2] - b[2]), a[1] + (b[1] - a[1]) * a[2] / (a[2] - b[2])) for a, b in zip(q, q[1:] + q[:1]) if (a[2] > 0) != (b[2] > 0)]
            if len(cut) == 2 and (i * 7 + j * 3) % 11:
                a, b = np.array(cut[0]), np.array(cut[1]); d = b - a; L = np.linalg.norm(d)
                if L < 0.3:
                    continue
                n = np.array([-d[1], d[0]]) / L * w * (0.5 + 0.5 * ((i * 5 + j) % 3)); k = len(V); y = level + lift; V += [(a[0] - n[0], y, a[1] - n[1]), (a[0] + n[0], y, a[1] + n[1]), (b[0] + n[0], y, b[1] + n[1]), (b[0] - n[0], y, b[1] - n[1])]; I += [(k, k + 1, k + 2), (k, k + 2, k + 3)]
    m = mf.Mesh(np.array(V, float), np.array(I), np.tile([0, 1.0, 0], (len(V), 1)), np.zeros((len(V), 2)))
    if m.face_normals()[:, 1].mean() < 0:
        m.flip()
    c.B(key, m, col); print("  tide line at %.2f: %d triangles" % (level, len(I)))


def bury():
    """Faces that lie under the sand are never seen: they leave the picture, not the collision."""
    cut = 0
    for it in s.items:
        if not it.visible or it.mesh.nt == 0 or s.mats[it.mat] in (SAND, WATER, GRAVEL, HILL, FAR) or s.mats[it.mat].name.startswith("coat_"):
            continue
        P = it.mesh.P; low = P[:, 1] - t.height_at(P[:, 0].astype(float), P[:, 2].astype(float)); q = low[it.mesh.I]; down = it.mesh.face_normals()[:, 1] < -0.9; gone = (q < -0.03).all(1) | (down & (q < 0.05).all(1))
        if gone.any() and not gone.all():
            if it.collide and it.collider is None:
                it.collider = it.mesh.copy()
            it.mesh = it.mesh.select(~gone); cut += int(gone.sum())
    # plates that press against each other: a face is sealed when every ray from seven places on it ends within 10 cm
    rows = [it for it in s.items if it.visible and it.mesh.nt]; b = BVH(np.concatenate([it.mesh.P[it.mesh.I] for it in rows]).astype(np.float32)); shut = 0; W = np.array([[1, 1, 1], [8, 1, 1], [1, 8, 1], [1, 1, 8], [4.8, 4.8, 0.4], [0.4, 4.8, 4.8], [4.8, 0.4, 4.8]], float); W /= W.sum(1, keepdims=True); at = 0
    for it in rows:
        n0 = at; at += it.mesh.nt
        if s.mats[it.mat] not in (HULL, SHELL, RUST, WOOD, CONC, CORR):
            continue
        T = np.einsum("kc,ncd->nkd", W, it.mesh.P[it.mesh.I].astype(float)); n = it.mesh.face_normals().astype(float); u = np.cross(n, np.where(np.abs(n[:, 1:2]) < 0.8, [[0, 1.0, 0]], [[1.0, 0, 0]])); u /= np.maximum(np.linalg.norm(u, axis=1, keepdims=True), 1e-9); v = np.cross(n, u); ok = np.ones(it.mesh.nt, bool)
        for x, y in ((0, 0), (1.2, 0), (-1.2, 0), (0, 1.2), (0, -1.2)):
            i = np.flatnonzero(ok)
            if not len(i):
                break
            d = n[i] + u[i] * x + v[i] * y; d /= np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-9); o = T[i] + n[i][:, None] * 0.004; h, tri, _, _ = b.intersect(o.reshape(-1, 3), np.repeat(d, 7, 0), 0.10); ok[i] = (tri >= 0).reshape(-1, 7).all(1)
        if ok.any():
            if it.collide and it.collider is None:
                it.collider = it.mesh.copy()
            shut += int(ok.sum()); it.mesh = it.mesh.select(~ok)
    for it in [it for it in s.items if it.visible and it.mesh.nt == 0]:
        it.visible = False
        if not it.collide:
            s.items.remove(it)
    print("  buried faces left out: %d, sealed faces: %d" % (cut, shut))


def thin():
    """Triangles without any area (poles of spheres, tips of cones) cost a slot and show nothing."""
    cut = 0
    for it in s.items:
        if not it.visible or it.mesh.nt == 0:
            continue
        T = it.mesh.P[it.mesh.I].astype(float); flat = np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1) < 2e-5
        if flat.any() and not flat.all():
            if it.collide and it.collider is None:
                it.collider = it.mesh.copy()
            it.mesh = it.mesh.select(~flat); cut += int(flat.sum())
    print("  empty triangles left out: %d" % cut)


def broadside(c, old, g, sx, cell, flip=False, w=25.0, y0=13.6):
    """A picture as long as the hull slice, painted round its holes: one-metre cells that lie on the plating, joined to strips."""
    o = np.asarray(g.point((sx * 22.0, y0, 0)), float); n = unit(np.asarray(g.point((sx * 23.0, y0, 0)), float) - o); up = unit(np.asarray(g.point((sx * 22.0, y0 + 1, 0)), float) - o); r = np.cross(n, up); W, H = 50, 25; k = w / W; X = (np.arange(W) + 0.5) * k - w / 2; Y = (np.arange(H) + 0.5) * k - w / 4; ok = np.ones((H, W), bool)
    for dx, dy in ((0, 0), (-0.45, -0.45), (0.45, -0.45), (0.45, 0.45), (-0.45, 0.45)):
        q = o + n * 0.12 + (X[None, :, None] + dx * k) * r + (Y[:, None, None] + dy * k) * up; d, tri, _, _ = old.intersect(q.reshape(-1, 3), np.tile(-n, (W * H, 1)), 0.4); ok &= ((tri >= 0) & (d > 0.03) & (d < 0.26)).reshape(H, W)
    V, U, used = [], [], ~ok
    for j in range(H):
        for i in range(W):
            if used[j, i]:
                continue
            i1 = i
            while i1 < W and not used[j, i1]:
                i1 += 1
            j1 = j + 1
            while j1 < H and not used[j1, i:i1].any():
                j1 += 1
            used[j:j1, i:i1] = True; V.append([(i, j), (i1, j), (i1, j1), (i, j1)])
    V = np.array(V, float); uv = np.stack([V[..., 0] / W, V[..., 1] / H], -1); P = o + n * 0.07 + ((V[..., :1] * k - w / 2) * r + (V[..., 1:] * k - w / 4) * up); m = cells_mesh(P, np.tile(n, (len(P), 4, 1)), np.full((len(P), 3), 1.05), np.asarray(c.uv(cell, uv[..., 0], uv[..., 1], flip)).reshape(-1, 2)); c.parts.setdefault("mural", []).append(m)
    print("  broadside %+d at z %.0f: %d%% on the plate, %d triangles" % (sx, o[2], 100 * ok.mean(), m.nt))


def painted_ground(c, old, eyes):
    """A picture in front of every start, and from the wreck to each of them an arm that was printed on the sand."""
    c.mat["tar"] = tar.material(mf); g = tar.Ground(c, old, t.height_at, [q["position"] for q in s.pads + s.stations], (BX - 3, abs(BZ0) - 3)); ends = []
    for p, yaw in eyes:
        if any(np.linalg.norm((p - e[0])[[0, 2]]) < 6 for e in ends):
            continue
        far = g.picture(p, yaw, len(ends) % 4, (6.6, 7.6, 9.0, 10.5))
        if far is not None:
            ends.append((p, yaw) + far)
    a0 = g.tris; r = np.random.default_rng(3); n = 0; been = []
    for i, (p, yaw, far, mid) in enumerate(ends):                                 # the first eight are the starts of the pictures; then wherever none is near
        if any(np.linalg.norm(far - q) < (20 if i < 8 else 62) for q in been):
            continue
        a = math.radians(yaw); f = np.array([math.sin(a), math.cos(a)]); best = None
        for _ in range(24):                                                  # the way that has the fewest props standing on it
            q0, q1 = far - f * 1.5, far + f * r.uniform(10, 18) + np.array([f[1], -f[0]]) * r.uniform(-6, 6); hub = np.array([r.uniform(-26, 26), np.clip(far[1] * r.uniform(0.15, 0.75), -120, 120)]); hub[0] = math.copysign(27.0, far[0]) if abs(far[0]) > 30 else hub[0]; d = hub - q1; L = np.linalg.norm(d)
            if L < 24:
                continue
            nn = np.array([-d[1], d[0]]) / L; k = r.choice([-1, 1]) * min(15.0, 0.13 * L); way = [hub, q1 - d * -0.72 + nn * k, q1 + d * 0.38 - nn * k * 0.9, q1, far + f * 4.5, q0]; W = ck.spline([(x, 0, z) for x, z in way], 1.5)[:, [0, 2]]; N = np.gradient(W, axis=0); N = np.stack([-N[:, 1], N[:, 0]], 1) / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9); y = np.stack([g.look(*(W + N * o).T) for o in (-2.0, 0, 2.0)], 1); good = np.isfinite(y).all(1) & (np.ptp(np.nan_to_num(y), axis=1) < 0.5); clash = (np.linalg.norm(W[:, None] - g.taken[None], axis=2).min(1) < 3.6)[: -8].mean(); score = good.mean() - 1.5 * clash - 0.0012 * L
            if best is None or score > best[0]:
                best = (score, way, L, good.mean())
        if best and best[3] > 0.45:
            n += bool(g.arm(best[1], 6.0, 1.4, seg=3.0, u0=0.37 * n, own=mid)); been.append(far)
    print("  painted ground: %d pictures (%d triangles), %d arms (%d triangles)" % (len(ends), a0, n, g.tris - a0))


def second_coat():
    M3 = b3.pages(); b3.light(s); ink3 = []; b3.terrain(globals(), M3, ink3)                       # third coat: the ground first, everything below lands on it
    fold([(HOLD, HULL), (TRIM, HULL), (DECK, HULL), (BRONZE, HULL), (STEEL, HULL)]); ck.merge_variants(s, [(HILL, FAR)]); b3.debevel(s)
    flat3 = mf.Material("coat_paint_metal", roughness=0.95, metallic=0.0); s.add(mf.concat(ink3), flat3, collide=None, shadows=False)
    old = BVH(np.concatenate([it.mesh.P[it.mesh.I] for it in s.items if it.visible]).astype(np.float32)); top = lambda x, z, y=150.0: y - float(old.intersect(np.array([[x, y, z]], float), np.array([[0, -1.0, 0]]), 400.0)[0][0])  # noqa: E731
    c = ck.Coat(s, mural=art.mural_material(mf), mural_cells=(2, 4)); c.mat["paint"] = flat3; c.mat["mirror"] = M3["pools"]; c.soft = lambda *a, **k: None; shots = json.load(open(os.path.join(ck.LANE, "ranking", "shots", SLUG + ".json"))); view = [(np.asarray(q["position"], float), q["yaw"]) for q in shots["shots"]]; eyes = view + ck.eyes_of(s)
    for i, sx, cell, flip in ((0, -1, 3, False), (1, -1, 1, False), (3, -1, 4, False), (4, -1, 0, False), (0, 1, 0, False), (1, 1, 2, False), (3, 1, 3, True), (4, 1, 1, True)):
        broadside(c, old, SLICE_G[i], sx, cell, flip)
    ck.wall_murals(c, eyes, {HULL: "stone", SHELL: "stone", CONC: "stone", CORR: "sheet"}, stone=(0, 1, 2, 3, 4), sheet=(5, 6, 7), tint=1.08, most=90, skip=[(q[0], 12.0, q[1], 27.0) for q in SLICES])
    bury()
    painted_ground(c, old, eyes); gates = kraken(c)
    for k, (x, z, y) in enumerate(((104, 12, 28), (-104, 10, 28), (98, -48, 33), (-100, -44, 33), (84, 116, 33), (-110, -128, 29))):
        mine(c, x, z, y, k, top(x + 3.0, z + 2.0))
    # glowing prints: something walked from every start to the ship
    marks = [np.asarray(q["position"], float) for q in s.pads + s.stations]; n = 0
    for f in s.ffa:
        p = np.asarray(f["position"], float); d = unit([-p[0], 0, -p[2] * 0.25]); r = np.array([d[2], 0, -d[0]])
        for i in range(4):
            q = p + d * (12.0 + 5.2 * i) + r * (1.1 if i % 2 else -1.1); h = old.intersect(np.array([q + UP * 1.2]), np.array([[0, -1.0, 0]]), 4.0); y = q[1] + 1.2 - float(h[0][0])
            if h[1][0] < 0 or old.fn[h[1][0]][1] < 0.95 or abs(y - p[1]) > 1.0 or any(np.linalg.norm(q - m) < 3 for m in marks):
                continue
            b = np.arange(7) / 7 * 2 * math.pi; e = np.array([[math.cos(v), 0, math.sin(v)] for v in b]); F = old.fn[h[1][0]]; lift = lambda P: P + UP[None] * (0.07 - ((P - [q[0], y, q[2]]) @ F / F[1])[:, None])  # noqa: E731
            for r0, r1, col in ((0.62, 0.92, CYAN), (0.0, 0.30, CYAN)):
                A, B_ = np.array([q[0], y, q[2]]) + e * r0, np.array([q[0], y, q[2]]) + e * r1; V = np.concatenate([lift(A), lift(B_)]); I = np.array([x for v in range(7) for x in ((v, (v + 1) % 7, 7 + (v + 1) % 7), (v, 7 + (v + 1) % 7, 7 + v))]); I = I if r0 else I[1::2]; I = I if np.cross(V[I[0][1]] - V[I[0][0]], V[I[0][2]] - V[I[0][0]])[1] > 0 else I[:, ::-1]; c.B("glow", mf.Mesh(V, I, np.tile(UP, (14, 1)), V[:, [0, 2]]), rgb(col) * (0.95 - 0.12 * i))
            n += 1
    print("  prints: %d" % n)
    tide(c, -0.29, 0.22, CYAN)
    # what the tide left where you start: pools that hold the sky, starfish, bones
    r = np.random.default_rng(31); pools = stars = 0
    for f in s.ffa:
        p = np.asarray(f["position"], float); a0 = math.radians(f["yaw"]); fw, rt = np.array([math.sin(a0), 0, math.cos(a0)]), np.array([math.cos(a0), 0, -math.sin(a0)]); mine_ = []
        for _ in range(30):
            q = p + fw * r.uniform(3.5, 17) + rt * r.uniform(-8.5, 8.5); R = r.uniform(1.2, 2.3); b = np.arange(14) / 14 * 2 * math.pi; w = R * (1 + 0.16 * np.sin(2 * b + r.uniform(0, 6)) + 0.10 * np.sin(3 * b + r.uniform(0, 6))); e = np.stack([q[0] + np.cos(b) * w * 1.35, q[2] + np.sin(b) * w], 1); y = np.asarray(t.height_at(e[:, 0], e[:, 1]), float); hit = old.intersect(np.column_stack([e[:, 0], y + 1.5, e[:, 1]]), np.tile([0, -1.0, 0], (14, 1)), 3.0)
            if len(mine_) >= 2 or np.ptp(y) > 0.16 or (np.abs(hit[0] - 1.5) > 0.12).any() or any(np.linalg.norm(q - m) < 5 for m in mine_) or any(np.linalg.norm((q - m)[[0, 2]]) < 4.5 for m in marks) or np.linalg.norm(((q - p) @ rt, max(0.0, abs((q - p) @ fw - 7.0) - 3.0))) < 5.2 and abs((q - p) @ fw - 7.0) < 5.0:
                continue
            h = float(y.max()) + 0.03
            for k, (sc, col, key) in enumerate(((1.10, INK, "paint"), (1.0, "#ffffff", "mirror"))):
                V = np.concatenate([[[q[0], h + 0.012 * k, q[2]]], np.column_stack([q[0] + (e[:, 0] - q[0]) * sc, np.full(14, h + 0.012 * k), q[2] + (e[:, 1] - q[2]) * sc])]); I = np.array([[0, 1 + (v + 1) % 14, 1 + v] for v in range(14)]); du, dv = np.r_[0, np.cos(b) * rt[0] + np.sin(b) * rt[2]] * 0.235, np.r_[0, np.cos(b) * fw[0] + np.sin(b) * fw[2]] * 0.235; c.B(key, mf.Mesh(V, I, np.tile(UP, (15, 1)), np.stack([(pools % 2) * 0.5 + 0.25 + du, (1 - pools // 2 % 2) * 0.5 + 0.25 + dv], 1) if k else np.zeros((15, 2))), col)
            mine_.append(q); pools += 1
        for _ in range(5):                                                                       # starfish
            q = p + fw * r.uniform(2.5, 15) + rt * r.uniform(-7, 7); y = float(t.height_at(q[0], q[2])); hit = old.intersect(np.array([[q[0], y + 1.0, q[2]]]), np.array([[0, -1.0, 0]]), 2.0); g_ = np.array([-(float(t.height_at(q[0] + 0.5, q[2])) - float(t.height_at(q[0] - 0.5, q[2]))), 1.0, -(float(t.height_at(q[0], q[2] + 0.5)) - float(t.height_at(q[0], q[2] - 0.5)))])
            if abs(float(hit[0][0]) - 1.0) > 0.11 or any(np.linalg.norm(q - m) < 3.2 for m in mine_):
                continue
            F = frame([q[0], y + 1.0 + 0.05 - float(hit[0][0]) + 0.0, q[2]], unit(g_)); R = r.uniform(0.32, 0.62); a = r.uniform(0, 6.28); b = a + np.arange(10) / 10 * 2 * math.pi; rad = np.where(np.arange(10) % 2, 0.38, 1.0) * R; V = np.concatenate([[F[:3, 3] + F[:3, 2] * 0.10], F[:3, 3] + np.outer(np.cos(b) * rad, F[:3, 0]) + np.outer(np.sin(b) * rad, F[:3, 1])]); I = np.array([[0, 1 + v, 1 + (v + 1) % 10] for v in range(10)]); I = I if np.cross(V[1] - V[0], V[2] - V[0])[1] > 0 else I[:, ::-1]; c.B("paint", mf.Mesh(V, I, np.tile(F[:3, 2], (11, 1)), V[:, [0, 2]]), (EMBER, RED2, GOLD, "#ff7aa0")[stars % 4]); stars += 1
    print("  tide pools %d, starfish %d" % (pools, stars))
    # dressed over all: signal flags from the hat to bow and stern, and down to the cranes
    for k, (a, b, sag) in enumerate((((0, 66, 10), (0, 40, 140), 11), ((0, 66, -10), (0, 58, -196), 13), ((9, 65, 4), (82, 24, 78), 8), ((-9, 65, 4), (-92, 24, 76), 8), ((9, 65, -4), (74, 24, -96), 9), ((-9, 65, -4), (-86, 24, -86), 9))):
        a, b = np.array(a, float), np.array(b, float); m = int(np.linalg.norm(b - a) / 3.0); L = ck.sagging(a, b, sag, m); c.cable(a, b, sag, 0.05, max(8, m // 3), rgb(INK))
        for j in range(3, m - 1, 2):
            v0, v1 = L[j], L[j] + (L[j + 1] - L[j]) * 0.85; col = (RED2, BONE, GOLD, CYAN, EMBER)[(j // 2 + k) % 5]
            if (j // 2) % 3 == 0:
                c.B("cloth", mf.Mesh([v0, v1, v1 - UP * 1.7, v0 - UP * 1.7], [[0, 1, 2], [0, 2, 3]], None, None), col)
            else:
                c.B("cloth", mf.Mesh([v0, v1, (v0 + v1) / 2 - UP * 2.2], [[0, 1, 2]], None, None), col)
    r = np.random.default_rng(12); put = []                                                       # jellyfish: a few where you start, the rest anywhere
    for f in [q for q in s.ffa] + [None] * 5:
        for _ in range(12):
            if f is not None:
                p = np.asarray(f["position"], float); a = math.radians(f["yaw"] + r.uniform(-38, 38)); q = p + np.array([math.sin(a), 0, math.cos(a)]) * r.uniform(13, 21) + UP * r.uniform(5.5, 9.5)
            else:
                q = np.array([r.uniform(-215, 215), r.uniform(12, 26), r.uniform(-215, 180)])
            if any(np.linalg.norm(q - o) < 19 for o in put) or (old.intersect(np.tile(q, (6, 1)), np.concatenate([np.eye(3), -np.eye(3)]), 3.4)[1] >= 0).any():
                continue
            col = (CYAN, "#ff5a8a", "#7df0c8", "#ff9a5a")[len(put) % 4]; size = r.uniform(1.0, 1.7) if f is not None else r.uniform(1.6, 2.6); jelly(c, q, size, col, len(put)); put.append(q)
            if len(put) % 3 == 0:
                c.lamp(q - UP * 1.5, col, 7.0, 17.0)
            break
    print("  jellyfish: %d" % len(put))
    for z in (-16.0, 16.0):
        c.lamp([0, 14, z], CYAN, 10.0, 30.0)
    for g_ in gates[::2]:
        c.lamp(g_ - UP * 3, CYAN, 8.0, 24.0)
    c.soft([0, 30.0, 0], 16.0, CYAN, 0.16, flat=True, n=14)
    # lines
    c.line("ROUND THE DROWNED", [tuple(62 * np.array([math.sin(v), 0, math.cos(v)]) + UP * (18.5 + 0.8 * math.sin(4 * v))) for v in np.radians(np.arange(0, 360, 15))], CYAN, 4.4, 32.46, 6, closed=True, first=28.1, r=0.24)
    c.line("HATS OFF", [(150, 40, -34), (92, 50, -37), (46, 57.5, -32), (13, 60, -23.5), (-12, 60, -20), (-25, 58.5, -7), (-48, 55, 5), (-92, 47, 8), (-150, 39, 4)], GOLD, 4.4, 24.0, 6, first=6, r=0.24)
    parts = c.flush(("paint", "cloth", "mural", "mirror")); c.flush(("tar",)); b3.repaint(globals(), c, M3)
    for m_ in c.parts.get("paint", ()):
        m_.UV[:] = 1.5
    s.add(mf.concat(c.parts.pop("paint")), flat3, collide=None, shadows=False, hung=True); b3.tame(s)
    for it in s.items:                                                       # only what is large and stands on the ground casts a shadow
        if it.visible and s.mats[it.mat].name in ("coat_mural_metal", "coat_pools_water", "coat_cloth_fabric"):
            it.shadows = False
    if AO and False:                                                         # the third coat is a print: no baked dirt on it
        s.bake_ao(rays=20, radius=2.6, strength=0.45, floor=0.62, items=[it for it in AO_ITEMS if it.visible and id(it) in {id(q) for q in s.items}] + parts[:1])
    c.flush(("glow", "air")); bad = ck.clearance(c); print("clearance:", "PASS" if not bad else "\n  ".join(["FAIL"] + bad)); sky = os.path.join(OUT, "panorama.jpg")
    if "--keep-sky" not in sys.argv or not os.path.exists(sky):
        art.paint_sky(sky)
    thin(); from coatkit_b import pack; pack(s); b3.plain(s)
    out, errors = ck.finish(s, SLUG, sky, split=True)
    from mapforge.mapdata import MapData
    for row in ck.line_check(c, MapData(out).collision_bvh()):
        print(" ", row)
    same = ck.only_added(os.path.join(ck.LANE, SLUG, "backup", "forge-last-berth.20261222_1810"), out)
    more = [dict(name="b0-face", position=[-74, 20, -20], yaw=74, pitch=-14, fov=85), dict(name="b1-gate", position=[-40, 21, -76], yaw=330, pitch=-6, fov=90), dict(name="b2-deck", position=[-14, 26.4, 84], yaw=172, pitch=-12, fov=90), dict(name="b3-high", position=[150, 56, -120], yaw=306, pitch=6, fov=80), dict(name="c0-card", position=[-74, 24, -20], yaw=74, pitch=6, fov=80), dict(name="c1-arms", position=[-70, 14, 60], yaw=90, pitch=18, fov=80)]
    json.dump(dict(shots, shots=shots["shots"] + [dict(q, kind="view") for q in more]), open(os.path.join(ck.LANE, SLUG, "shots.json"), "w"))
    if "--install" in sys.argv:
        if errors or bad or not same:
            sys.exit("not installed: the checks above failed")
        ck.install(out, SLUG)


second_coat()
