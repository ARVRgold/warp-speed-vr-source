#!/usr/bin/env python3
"""STARWELL — MAPFORGE build script (Round 3: the meridian observatory).

A drained midnight meteor-crater where a forgotten order built a monumental
bronze-and-obsidian celestial orrery over glowing turquoise brine basins,
flanked by amber lens-casting kilns, a shattered crystal conservatory, a
collapsed stone aqueduct with a layered brine cascade, a leaning slate
mirror-tower, a lantern-crane tide pier, stepped salt cisterns, and four
distinct crater-rim outposts under a starry aurora sky.

Creator: Neon

Copy of campaign/mapforge/maps/starwell/build.py for the second coat: the old observatory is built line by line as before,
second_coat() only adds (coatkit_c, coat_starwell_art). The roofed courts are printed by coat_starwell_rooms. THE NIGHT AFTER THE BIG SNOW: a yeti has found the telescope.
  coat_run.sh python3 build_starwell.py [--look] [--only=<shot>] [--no-ao] [--install]
"""
import json
import math
import os
import sys

sys.path.insert(0, os.path.expanduser("~/ashfall/tools/mapforge"))
import numpy as np
from PIL import Image
import mapforge as mf
from mapforge import noise as nz

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import coat_starwell_art as art
import coatkit_c as ck
import coat_starwell_rooms as rooms
from coatkit_c import frame, rgb, smooth, unit
from coatshapes_c import pool

SLUG = "starwell"
TITLE = "STARWELL"
CREATOR = "Neon + Astra"
CAPS = []                  # lower edges of every coping: where icicles grow

PLAY_HALF = 177.0          # 354 x 354 m playable square [-177, +177]
TERRAIN_SIZE = 540.0       # 540 x 540 m circular volcanic meteor caldera (-270..+270)
TERRAIN_RES = 2.5          # 5 m playable mesh, with the outermost collision vertices clipped to the boundary.


def smoothstep(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0 + 1e-12), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def crater_dist(X, Z):
    """Pure organic circular meteor-impact radius with natural asymmetric crater lobes (0% r_box)."""
    r = np.hypot(X, Z)
    ang = np.arctan2(Z, X)
    wob = (
        1.0
        + 0.052 * np.sin(3.0 * ang + 0.45)
        + 0.038 * np.cos(5.0 * ang - 0.85)
        + 0.022 * np.sin(7.0 * ang + 1.30)
    )
    return r * wob


def vgrad(mesh, lo=0.76, hi=1.05, y0=None, y1=None):
    """Apply subtle vertical grime-to-moonlight vertex gradient (pseudo-GI, free on Quest)."""
    if mesh is None or mesh.nv == 0:
        return mesh
    y = mesh.P[:, 1]
    a = float(y.min()) if y0 is None else float(y0)
    b = float(y.max()) if y1 is None else float(y1)
    if b - a < 1e-4:
        return mesh
    t = np.clip((y - a) / (b - a), 0.0, 1.0)
    g = (lo + (hi - lo) * (t ** 0.75)).astype(np.float32)
    mesh.C[:, :3] *= g[:, None]
    return mesh


def col_height_at(t, x, z, lod=2):
    """Piecewise planar height on the collision_lod terrain mesh so markers never float."""
    step = t.res * lod
    fx = (x - t.x[0]) / step
    fz = (z - t.z[0]) / step
    hx = t.h[::lod, ::lod]
    ix = int(np.clip(math.floor(fx), 0, hx.shape[1] - 2))
    iz = int(np.clip(math.floor(fz), 0, hx.shape[0] - 2))
    tx = np.clip(fx - ix, 0.0, 1.0)
    tz = np.clip(fz - iz, 0.0, 1.0)
    # The mesh diagonal joins the low-x/low-z and high-x/high-z vertices.
    h00, h11 = hx[iz, ix], hx[iz+1, ix+1]
    if tx >= tz:
        return float((1-tx)*h00 + (tx-tz)*hx[iz, ix+1] + tz*h11)
    return float((1-tz)*h00 + (tz-tx)*hx[iz+1, ix] + tx*h11)


def upright_arch_tube(R, r, a0_deg=0.0, a1_deg=180.0, seg=18, side=6):
    """Build an upright arch in the XY plane (rising over +Y) — never buries half underground."""
    angs = np.radians(np.linspace(a0_deg, a1_deg, seg + 1))
    pts = [(R * math.cos(a), R * math.sin(a), 0.0) for a in angs]
    return mf.tube(pts, r=r, seg=side)


def add_capped_wall(parent, w, h_total, d, pos, M, yaw=0.0, wall_mat="stone", cap_mat="trim",
                    embed=0.45, shadows=True, bevel=0.0):
    """Clean wall + bright coping lip sharing ONE exact box collider (lean verts for APK budget!).

    Note: bevel=0 on repeated cover walls saves ~4x vertices in geometry.bytes while keeping crisp
    beveled silhouettes on hero structures; uniform shadows per material keeps renderChunks low!
    """
    x, y, z = pos
    cap_h = 0.16
    cap_over = 0.05
    body_h = max(0.30, h_total - (cap_h - cap_over)) + embed
    body_y0 = y - embed
    cap_y0 = y + h_total - cap_h

    wall_m = vgrad(mf.box(w, body_h, d, bevel=bevel).rotate(y=yaw).move(x, body_y0, z))
    cap_m = mf.box(w + 0.12, cap_h, d + 0.12).rotate(y=yaw).move(x, cap_y0, z)
    here = parent.point((x, y, z)); pick = int(abs(math.sin(here[0] * 12.9898 + here[2] * 78.233)) * 1000) % 20
    if h_total > 1.2 and w > 2.5 and wall_mat in ("stone", "stone_dark") and math.hypot(here[0], here[2]) > 34:
        wall_mat = ("stone_o", "stone", "stone_l", "stone_g", "stone_o", "stone_l", "stone", "stone_y", "stone_o", "stone_l", "stone", "stone_g", "stone_l", "stone_o", "stone", "stone_l", "stone_y", "stone", "stone_o", "stone_g")[pick]
    parent.add(wall_m, M[wall_mat], collide=None, shadows=shadows)
    parent.add(cap_m, M[cap_mat], collide=None, shadows=(cap_mat == "bronze"))
    a, dx, dz = math.radians(yaw), w / 2 + 0.05, d / 2 + 0.05
    for (x0, z0), (x1, z1) in (((-dx, dz), (dx, dz)), ((-dx, -dz), (dx, -dz)), ((-dx, -dz), (-dx, dz)), ((dx, -dz), (dx, dz))):
        q = [parent.point((x + u * math.cos(a) + v * math.sin(a), cap_y0, z - u * math.sin(a) + v * math.cos(a))) for u, v in ((x0, z0), (x1, z1))]
        CAPS.append((np.asarray(q[0], float), np.asarray(q[1], float), h_total))
    col_h = h_total + embed
    parent.box_collider((x, body_y0 + col_h * 0.5, z), (w + 0.08, col_h, d + 0.08), yaw=yaw, name="stone_wall")


def stair_flight(group, width, height, depth, steps, origin, yaw, material):
    """Use a continuous walk surface just below the visible stair nosings."""
    stairs = mf.stairs(width, height, depth, steps=steps).rotate(y=yaw).move(*origin)
    group.add(vgrad(stairs), material, collide=None, shadows=True)
    ramp = mf.wedge(width, height + 0.06, depth).rotate(y=yaw).move(origin[0], origin[1] - 0.06, origin[2])
    group.add(ramp, material, collide="mesh", visible=False)


class FootprintRegistry:
    """Tracks every structure, deck, bridge, pad, station, spawn and loot footprint to prevent overlaps."""

    def __init__(self):
        self.circles = []

    def reserve(self, x, z, r):
        self.circles.append((float(x), float(z), float(r)))

    def as_avoid(self):
        return list(self.circles)

    def clear_of(self, x, z, margin=0.0):
        for cx, cz, cr in self.circles:
            if math.hypot(x - cx, z - cz) < cr + margin:
                return False
        return True


def build_exposed_brine_mesh(t, y_level=-1.0, max_r=148.0, step=4.0):
    """Emit solid walkable brine triangles ONLY where terrain dips below y_level (NO buried cavern floor!)."""
    xs = np.arange(-max_r, max_r + 0.1, step)
    zs = np.arange(-max_r, max_r + 0.1, step)
    X, Z = np.meshgrid(xs, zs)
    H = t.height_at(X, Z)
    # Keep quads where at least one corner is depressed below y_level + 0.35 (overlaps banks cleanly)
    dep = (H < y_level + 0.45) & (np.hypot(X, Z) <= max_r)
    q_keep = dep[:-1, :-1] | dep[:-1, 1:] | dep[1:, :-1] | dep[1:, 1:]
    izs, ixs = np.nonzero(q_keep)
    if len(izs) == 0:
        return None
    nz_g, nx_g = X.shape
    vmap = {}
    P, UV, I = [], [], []
    def vidx(iz, ix):
        k = (int(iz), int(ix))
        if k not in vmap:
            vmap[k] = len(P)
            P.append((float(X[iz, ix]), float(y_level), float(Z[iz, ix])))
            UV.append((float(X[iz, ix]), float(Z[iz, ix])))
        return vmap[k]
    for iz, ix in zip(izs, ixs):
        a = vidx(iz, ix)
        b = vidx(iz, ix + 1)
        c = vidx(iz + 1, ix + 1)
        d = vidx(iz + 1, ix)
        # Unity clockwise from +Y: (a, d, c), (a, c, b) -> cross points +Y
        I.append((a, d, c))
        I.append((a, c, b))
    P_arr = np.array(P, dtype=np.float32)
    I_arr = np.array(I, dtype=np.int32)
    N_arr = np.tile(np.array([[0.0, 1.0, 0.0]], dtype=np.float32), (len(P), 1))
    UV_arr = np.array(UV, dtype=np.float32)
    m = mf.Mesh(P_arr, I_arr, N_arr, UV_arr)
    # Verify +Y upward winding
    tri = m.P[m.I]
    fn = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    if (fn[:, 1] < 0).mean() > 0.5:
        m.I = m.I[:, ::-1].copy()
    return m


def make_materials():
    """Second coat: snow on everything, violet stone under it, signal-orange metal. Names stay (footsteps, impacts), looks change."""
    stone = mf.mat.stone_blocks(name="obs_stone", tile=3.4, mapping="uv", size=512, color="#dcdcf4", mortar="#7d76b4", rows=4, cols=2, roughness=0.78, bump=0.70, seed=11).variant("obs_stone", tint="#9a90f0")
    concrete = mf.mat.concrete(name="obs_concrete", tile=4.6, mapping="uv", size=512, color="#e6e6f6", dirt="#a9a4d2", stains=0.22, cracks=0.14, seams=2, roughness=0.74, bump=0.50, seed=12)
    metal = mf.mat.painted_metal(name="bronze_metal", tile=2.8, mapping="uv", size=512, color="#f0ede8", metal_color="#8d86a8", wear=0.24, panels=3, rivets=True, roughness=0.60, metallic=0.0, bump=0.40, normal=0.25, seed=16)
    crystal = mf.mat.ice(name="crystal_violet", tile=4.0, mapping="world", size=256, color="#eef6ff", deep="#7f8fd8", tint="#b9a4ff", roughness=0.24, emission="#1f7a52", energy=0.45, normal=0.0, seed=22)
    lake = mf.mat.lava(name="brine_stone_floor", tile=13.0, mapping="world", size=512, crust="#9fc0f2", glow="#2fe58a", hot="#c9ff6a", roughness=0.35, energy=0.80, bump=0.35, seed=15)
    light = lambda name, c: mf.Material(name, tint=c, unshaded=True, cull="off")  # noqa: E731
    return {
        "ember": mf.mat.lava(name="furnace_ember_glass", tile=4.2, mapping="uv", size=256, crust="#b8430f", glow="#ff7a1a", hot="#ffe08a", roughness=.60, energy=.85, bump=.25, normal=.12, seed=15),
        "lens": mf.Material("sea_glass", tint=(.66, 1.0, .30, .30), roughness=.42, metallic=.16, transparency="blend", normal=0),
        "ground": art.snow_material(mf),
        "cliff": mf.mat.cliff_strata(name="crater_stone_cliff", tile=24.0, mapping="world", size=256, colors=("#5747c6", "#f1f3ff", "#4636a8", "#6d5ce0", "#d9dcff"), bands=8, roughness=0.85, bump=0.70, seed=14),
        "brine": lake, "brine_trough": lake.variant("brine_stone_trough"),
        "stone": stone, "stone_dark": stone.variant("obs_stone_dark", tint="#6a5bd6"), "stone_white": stone.variant("obs_stone_white", tint="#ffffff"),
        "stone_o": stone.variant("obs_stone", tint="#ff7b33"), "stone_g": stone.variant("obs_stone", tint="#35c98a"), "stone_l": stone.variant("obs_stone", tint="#e4e0ff"), "stone_y": stone.variant("obs_stone", tint="#ffbd3d"),
        "concrete": concrete.variant("obs_concrete", tint="#a39cf0"), "trim": concrete.variant("obs_trim_stone", tint="#f6f7ff"),
        "path": art.paving_material(mf, "obs_path_slate"),
        "bronze": metal.variant("bronze_metal", tint="#ff7a24"), "iron": metal.variant("dark_iron_metal", tint="#4b39b0"), "verdigris": metal.variant("verdigris_metal", tint="#ffb42e"),
        "brick": mf.mat.brick(name="kiln_stone_brick", tile=2.0, mapping="uv", size=512, color="#e85a22", color2="#ff8636", mortar="#43206e", rows=8, cols=4, soot=0.22, roughness=0.80, bump=0.60, seed=19),
        "wood": mf.mat.wood_planks(name="pier_wood", tile=2.2, mapping="uv", size=256, color="#d98d55", dark="#7a4270", planks=5, roughness=0.70, bump=0.40, normal=0.12, seed=20),
        "glass": mf.mat.glass(name="conservatory_glass", tile=2.8, mapping="uv", size=256, color="#2fae7c", roughness=0.18, frames=2, metallic=0.35, normal=0.50, seed=21),
        "cryst_v": crystal, "cryst_a": crystal.variant("crystal_aqua", tint="#9dffca"),
        "amber": light("neon_amber", "#ff8a2c"), "cyan": light("neon_cyan", "#a4ff3d"), "magenta": light("neon_magenta", "#b69aff"),
    }


def make_crystal(height, seed, count=5, radius=0.55):
    m = mf.crystal(height=height, seed=seed, count=count, radius=radius).flat()
    if 101 <= seed <= 106:
        # The conservatory specimens have large growth zones and bright cleaved
        # tips. Keep the original crystal silhouette and collision envelope.
        if seed in (101,103):
            m.subdivide(1)
        u = np.clip(m.P[:,1]/max(m.P[:,1].max(),.01),0,1)
        facet = .72 + .28*np.sin(2.8*m.N[:,0]+4.2*m.N[:,2]+seed)
        seam = np.exp(-((u-.53)/.14)**2)
        m.C[:,:3] *= np.column_stack(((.36+1.48*u+.55*seam)*facet,
                                        (.25+.95*u+.95*seam)*facet,
                                        (.60+.68*u+.16*seam)))
    return vgrad(m, lo=0.55, hi=1.15)


# ---------------------------------------------------------------------------
# Terrain (540x540 m Circular Meteor Caldera + Macro Vertex-Colour Variation)
# ---------------------------------------------------------------------------
def build_terrain():
    t = mf.Terrain(size=TERRAIN_SIZE, res=TERRAIN_RES, base=1.4)

    cd = crater_dist(t.X, t.Z)
    r_box = np.maximum(np.abs(t.X), np.abs(t.Z))

    inner_mask = 1.0 - smoothstep(180.0, 212.0, cd)
    t.fbm(amp=2.0, scale=115.0, octaves=4, seed=11, mask=inner_mask)

    shore_rise = smoothstep(100.0, 175.0, cd) * (1.0 - smoothstep(192.0, 222.0, cd))
    t.h += 3.0 * shore_rise

    t.flatten((0, 0), radius=33.0, height=-1.65, falloff=8.5)

    # Weathered concentric impact terraces. The four breaks follow the canal beds.
    # Rotating shoulders divide the flank approaches into alternating shelves and saddles.
    az = np.arctan2(t.Z, t.X)
    folded = cd + 8*np.sin(2*az + cd/42) + 4*np.cos(5*az - cd/75)
    phase = np.cos(folded/6.8)
    banks = smoothstep(-0.60, 0.48, phase)
    breaks = smoothstep(0.05, 0.35, np.abs(np.cos(2*az + 0.22*np.sin(cd/34))))
    belt = smoothstep(61, 85, np.hypot(t.X,t.Z)) * (1 - smoothstep(184, 206, cd))
    t.h += belt * breaks * banks * (10.8 + 3.4*np.sin(3*az + cd/50))
    t.paint *= (1 - 0.13*belt*breaks*banks)[...,None]

    channels = [
        [(22, 22), (50, 50), (84, 84), (108, 72)],                               # NE -> Tide Pier
        [(-22, -22), (-50, -50), (-78, -78), (-92, -62)],                        # SW -> Salt Cisterns
        [(22, -22), (50, -50), (66, -78), (44, -98), (30, -100), (16, -96)],     # SE -> Drydock Barge Cove
        [(-22, 22), (-50, 50), (-84, 84), (-106, 106)],                          # NW -> Aqueduct Cascade
    ]
    for ch in channels:
        t.river(ch, width=11.0, depth=2.6, bank=8.0, paint=(0.74, 0.89, 0.97))

    t.flatten((32, -100), radius=14.0, height=-1.75, falloff=7.0)

    # Team Gate plateaus (z = +/-138)
    t.flatten_rect(-38, 120, 38, 162, height=5.8, falloff=10.0)
    t.flatten_rect(-38, -162, 38, -120, height=5.8, falloff=10.0)

    # West Kilns (-114, +6) & East Prism Garden (+114, -6)
    t.flatten((-114, 6), radius=29.0, height=2.65, falloff=10.0)
    t.flatten((-142, 6), radius=18.0, height=5.75, falloff=8.0)
    t.flatten((114, -6), radius=29.0, height=2.65, falloff=10.0)
    t.flatten((142, -6), radius=18.0, height=5.75, falloff=8.0)

    # Cardinal Baffle & Causeway plazas
    t.flatten((0, 78), radius=16.0, height=1.9, falloff=7.0)
    t.flatten((0, -78), radius=16.0, height=1.9, falloff=7.0)
    t.flatten((-68, 0), radius=14.0, height=1.6, falloff=7.0)
    t.flatten((68, 0), radius=14.0, height=1.6, falloff=7.0)

    # 4 Quadrant Outposts (+/-86, +/-86)
    t.flatten((86, -86), radius=20.0, height=1.1, falloff=8.0)     # Mirror Tower
    t.flatten((100, 100), radius=12.0, height=1.4, falloff=6.0)   # Tide Pier shore landing (below pier y=3.0!)
    t.flatten((-86, -86), radius=24.0, height=0.8, falloff=8.0)   # Salt Cisterns
    t.flatten((-100, 102), radius=13.0, height=2.6, falloff=7.0)  # Aqueduct NW apron

    # 4 Distinct Outer Corner Compounds (+/-138, +/-136)
    for cx, cz in [(-138, 136), (138, 136), (138, -136), (-138, -136)]:
        t.flatten((cx, cz), radius=22.0, height=4.6, falloff=10.0)

    # Mid-ring relay flats & NE Towpath / SE Shoulder
    for rx, rz, rh in [
        (76, 86, 3.4), (56, 108, 3.6), (104, 58, 3.4),
        (-56, 108, 3.4), (-108, 56, 3.4),
        (-56, -108, 3.4), (-108, -56, 3.4),
        (56, -108, 3.4), (108, -56, 3.4), (104, -108, 3.8),
        (114, -46, 3.6), (-114, 46, 3.6),
    ]:
        t.flatten((rx, rz), radius=13.0, height=rh, falloff=7.0)

    for jx, jz, jy in [
        (-46, 126, 4.4), (46, -126, 4.4),
        (-146, -24, 4.4), (146, 24, 4.4),
        (112, 112, 4.0), (-112, -112, 4.0),
    ]:
        t.flatten((jx, jz), radius=7.0, height=jy, falloff=5.5)

    for hx, hz, hy in [
        (44, 66, 2.2), (-44, -66, 2.2),
        (-76, -34, 2.0), (76, 34, 2.0),
        (-76, 36, 2.0), (76, -36, 2.0),
    ]:
        t.flatten((hx, hz), radius=6.0, height=hy, falloff=5.0)

    # PURE ORGANIC CIRCULAR CRATER RIM (rising outside r_crater ~ 202 m -> zero square bathtub!)
    rim_mask = smoothstep(200.0, 248.0, cd) * smoothstep(166.0, 191.0, r_box)
    outer_mask = smoothstep(208.0, 268.0, cd) * smoothstep(166.0, 191.0, r_box)
    t.h += 24.0 * rim_mask
    t.ridged(amp=17.0, scale=95.0, octaves=4, seed=7, sharpness=2.0, mask=outer_mask)
    t.terrace(step=5.5, sharpness=0.58, amount=0.38, mask=rim_mask)
    t.erode(iterations=10, talus=0.85, rate=0.22)
    t.clamp(-3.2, 44.0)

    # Outer Brine Moat in the 4 crescent bays between +/-177 seawalls and the curving circular rim
    moat_mask = smoothstep(177.5, 183.0, r_box) * (1.0 - smoothstep(196.0, 212.0, cd))
    t.h = t.h * (1.0 - moat_mask) + (-3.0) * moat_mask

    # Re-stamp critical flat pads post-erosion
    t.flatten((0, 0), radius=31.0, height=-1.65, falloff=6.0)
    t.flatten((32, -100), radius=12.5, height=-1.75, falloff=5.0)
    t.flatten((86, 86), radius=12.0, height=-1.60, falloff=6.0)   # Keep Tide Pier canal deep beneath pier!
    t.flatten((86, -86), radius=17.0, height=1.10, falloff=6.0)   # Keep Mirror Tower plaza crisp!
    t.flatten_rect(-36, 122, 36, 160, height=5.75, falloff=5.0)
    t.flatten_rect(-36, -160, 36, -122, height=5.75, falloff=5.0)
    t.flatten((-114, 6), radius=26.0, height=2.65, falloff=6.0)
    t.flatten((114, -6), radius=26.0, height=2.65, falloff=6.0)

    ring_pts = [
        (0, 108), (52, 106), (96, 86), (118, 38), (116, -24), (94, -84),
        (52, -106), (0, -108), (-52, -106), (-96, -86), (-118, -38),
        (-116, 24), (-94, 84), (-52, 106), (0, 108),
    ]
    t.road(ring_pts, width=7.5, falloff=6.0, paint=(1.18, 1.20, 1.24), smooth_m=20.0)
    t.road([(0, 126), (0, 56)], width=8.0, falloff=5.0, paint=(1.16, 1.18, 1.22), smooth_m=12.0)
    t.road([(0, -126), (0, -56)], width=8.0, falloff=5.0, paint=(1.16, 1.18, 1.22), smooth_m=12.0)
    t.road([(-94, 4), (-54, 0)], width=7.0, falloff=5.0, paint=(1.14, 1.06, 1.00), smooth_m=10.0)
    t.road([(94, -4), (54, 0)], width=7.0, falloff=5.0, paint=(1.10, 1.04, 1.18), smooth_m=10.0)

    # Re-flatten key POI basins after road smoothing
    t.flatten((-114, 6), radius=24.0, height=2.65, falloff=5.0)
    t.flatten((114, -6), radius=24.0, height=2.65, falloff=5.0)
    t.flatten((32, -100), radius=12.0, height=-1.75, falloff=4.5)
    t.flatten((86, 86), radius=11.0, height=-1.60, falloff=5.0)
    t.flatten((86, -86), radius=16.5, height=1.10, falloff=5.0)

    # Bench the two aqueduct crossings and open the approaches on either side.
    for z in (-13, 15):
        a = math.sqrt(0.5)
        t.flatten((-86-z*a, 86+z*a), radius=13.0, height=0.65, falloff=3.0)
    t.flatten((-86,86), radius=4.0, height=-1.70, falloff=3.0)
    for cx,cz in [(-63,154),(62,-153),(-155,48),(150,-48)]:
        t.flatten((cx,cz),radius=16,height=4.2,falloff=6.5)
    for sx in (-1,1):
        for sz in (-1,1):
            for x,z in [(82,148),(152,80),(50,102)]:
                t.flatten((sx*x, sz*z), radius=10, height=None, falloff=7)
            t.flatten((sx*52,sz*52), radius=21, height=-0.35, falloff=5)
    for x,z in [(-156,-36),(156,36),(-62,32),(62,-32)]:
        t.flatten((x,z), radius=10, height=None, falloff=7)
    # Grade the narrow incision beside the rear kiln landing so there is an open side.
    t.flatten((-142,-3), radius=4.8, height=5.72, falloff=3.5)
    # Carve four narrow mineral runnels on the diagonal bridge axes. Fade the
    # cut before the outpost foundations and at the four crossing platforms.
    cross = np.minimum(np.abs(t.X-t.Z),np.abs(t.X+t.Z)) / math.sqrt(2)
    reach = np.maximum(np.abs(t.X), np.abs(t.Z))
    cut = (1-smoothstep(2.6,6.5,cross))*smoothstep(17,27,reach)*(1-smoothstep(72,80,reach))
    t.h = t.h + cut * np.minimum(0,-2.25-t.h)
    t.paint_radial((-114, 6), 42.0, (1.10, 0.90, 0.82), falloff=24.0)
    t.paint_radial((114, -6), 42.0, (1.00, 0.88, 1.18), falloff=24.0)
    t.paint_radial((0, 0), 46.0, (0.84, 1.08, 1.16), falloff=18.0)
    t.paint_radial((-138, 136), 30.0, (1.06, 1.00, 0.90), falloff=16.0)
    t.paint_radial((138, -136), 30.0, (1.02, 0.92, 1.12), falloff=16.0)
    return t


def macro_terrain_colors(X, H, Z, N):
    """Fresh snow: white where the wind left it, violet in the hollows, and the aurora lying across it in long green bands."""
    m = nz.fbm2(X / 42.0, Z / 42.0, 3, seed=51) * 0.10 + nz.fbm2(X / 14.0, Z / 14.0, 2, seed=52) * 0.06
    col = np.ones(X.shape + (3,)) * (0.90 + m)[..., None]
    low = 1.0 - smoothstep(-0.9, 1.6, H); col *= 1 - low[..., None] * np.array([0.34, 0.26, 0.06])
    w = nz.fbm2((X + 0.5 * Z) / 75.0, (Z - 0.5 * X) / 26.0, 3, seed=57); band = smoothstep(0.10, 0.42, w); col *= 1 - band[..., None] * np.array([0.46, 0.00, 0.36])
    w = nz.fbm2((X - 0.4 * Z) / 60.0 + 9, (Z + 0.4 * X) / 30.0, 3, seed=58); col *= 1 - smoothstep(0.18, 0.46, w)[..., None] * np.array([0.22, 0.24, 0.0])
    return np.clip(col, 0.40, 1.15)


# ---------------------------------------------------------------------------
# Hero Landmark: THE STARWELL (Central Celestial Orrery)
# ---------------------------------------------------------------------------
def build_starwell(s, t, M, fp):
    fp.reserve(0, 0, 35.0)
    g = s.group((0, 0, 0))

    # ONLY emit walkable brine mesh where terrain is depressed below y=-1.0 (NO buried cavern floor!)
    brine_mesh = build_exposed_brine_mesh(t, y_level=-1.0, max_r=148.0, step=4.0)
    if brine_mesh is not None:
        g.add(brine_mesh, M["brine"], collide="mesh", shadows=False)
    # Render-only outer moat in the four crescent bays beyond the seawalls.
    g.add(mf.ring(220.0, 174.0, seg=48).move(0, -1.65, 0), M["brine"], collide=None, shadows=False)

    # Concentric stepped basalt stepping rings
    for r_out, r_in, y_top in [(30.8, 27.0, -0.25), (22.6, 19.8, 0.40)]:
        n_seg = 16
        for k in range(n_seg):
            ang = k * (360.0 / n_seg)
            if min(abs(ang % 90), 90 - abs(ang % 90)) < 16:
                continue
            rad = math.radians(ang)
            rm = 0.5 * (r_out + r_in)
            seg_w = r_out - r_in
            seg_l = 2 * math.pi * rm / n_seg * 0.84
            h_tot = y_top - (-1.0)
            add_capped_wall(
                g, seg_w, h_tot, seg_l,
                (rm * math.cos(rad), -1.0, rm * math.sin(rad)), M,
                yaw=-ang, wall_mat="concrete", cap_mat="trim", embed=0.14, shadows=False, bevel=0.0,
            )

    # Central raised Ritual Dais (r=14.6, top at y=1.60) + inlaid bronze compass rose
    g.add(vgrad(mf.cylinder(14.95, 1.35, seg=28).move(0, -1.12, 0)), M["stone_dark"], collide="mesh", shadows=True)
    g.add(vgrad(mf.cylinder(14.6, 1.65, seg=28).move(0, -0.05, 0)), M["stone"], collide="mesh", shadows=True)
    g.add(mf.cylinder(13.9, 0.14, seg=28).move(0, 1.50, 0), M["trim"], collide=None, shadows=False)
    g.add(mf.ring(12.8, 12.1, 32).move(0, 1.66, 0), M["bronze"], collide=None, shadows=True)
    g.add(mf.ring(6.8, 6.3, 24).move(0, 1.66, 0), M["bronze"], collide=None, shadows=True)
    # Each compass ray ends beneath the central rivet without crossing its neighbours.
    inner, outer = 0.65, 11.8
    for yaw in range(0, 360, 45):
        ray = mf.box(0.32, 0.04, outer - inner).move(0, 1.63, (inner + outer) / 2)
        g.add(ray.rotate(y=yaw), M["bronze"], collide=None, shadows=True)
    g.add(mf.cylinder(0.73, 0.10, seg=16).move(0, 1.60, 0),
          M["verdigris"], collide=None, shadows=False)

    # Four staircases connect the ring at basin level to the raised dais.
    for yaw in (0, 90, 180, 270):
        sg = g.group((0, 0, 0), yaw=yaw)
        stair_flight(sg, 5.2, 2.56, 6.2, 16, (0, -1.0, -17.5), 0, M["stone"])
        for sx in (-2.75, 2.75):
            sg.add(mf.beam((sx, -0.8, -20.4), (sx, 1.8, -14.4), w=0.38, h=0.82), M["trim"], collide="box", shadows=False)
        add_capped_wall(sg, 5.6, 1.38, 0.68, (8.8, 1.60, 8.8), M, yaw=45.0, embed=0.15, bevel=0.05)
        sg.route((0, -0.98, -21.75), (0, 1.60, -13.05), width=3.6)

    # 4 Monumental Arched Basalt-and-Bronze Buttress Piers (NE, NW, SE, SW)
    for yaw in (45, 135, 225, 315):
        pg = g.group((0, 0, 0), yaw=yaw)
        pg.add(vgrad(mf.box(4.6, 2.8, 5.0, bevel=0.05).move(0, -1.12, 22.4)), M["stone_dark"], collide="box", shadows=True)
        pg.add(vgrad(mf.box(3.8, 9.8, 4.2, bevel=0.05).move(0, 1.6, 22.4)), M["stone"], collide="box", shadows=True)
        pg.add(mf.box(4.2, 0.24, 4.6).move(0, 11.3, 22.4), M["trim"], collide="box", shadows=False)
        for ry in (1.72, 4.6, 7.6, 10.4):  # ry=1.72 avoids coplanar overlap with base top y=1.68!
            pg.add(mf.box(3.8, 0.36, 0.64).move(0, ry, 24.30), M["bronze"], collide="box", shadows=True)
        pg.add(mf.box(0.32, 4.2, 0.16).move(0, 3.4, 24.52), M["cyan"], collide=None, shadows=False)
        pg.add(vgrad(mf.beam((0, 7.8, 22.0), (0, 17.5, 10.6), w=2.4, h=1.9, bevel=0.05)), M["stone"], collide="box", shadows=True)
        pg.add(mf.beam((0, 9.0, 22.0), (0, 18.5, 10.6), w=0.55, h=0.42), M["bronze"], collide="box", shadows=True)
        pg.add(mf.beam((0, 5.6, 20.5), (0, 11.8, 11.0), w=0.45, h=0.45), M["iron"], collide="box", shadows=True)
        pg.add(vgrad(mf.box(2.4, 16.2, 2.4, bevel=0.04).move(0, 1.4, 10.6)), M["stone"], collide="box", shadows=True)
        for ry in (4.2, 7.4, 10.6, 13.8, 16.8):
            pg.add(mf.box(2.85, 0.35, 2.85).move(0, ry, 10.6), M["bronze"], collide="box", shadows=True)
        pg.add(mf.box(0.32, 2.0, 0.16).move(0, 4.6, 9.36), M["amber"], collide=None, shadows=False)

    # Mid Gimbal Catwalk Ring (y=9.0, r=17.4..21.0)
    n_seg = 16
    for k in range(n_seg):
        ang = k * (360.0 / n_seg)
        rad = math.radians(ang)
        rm = 19.0
        seg_l = 2 * math.pi * rm / n_seg * 0.94
        g.add(mf.box(3.8, 0.56, seg_l).rotate(y=-ang).move(rm * math.cos(rad), 8.44, rm * math.sin(rad)),
              M["concrete"], collide="box", shadows=False)
        if k % 2 == 0:
            ro = 20.5
            add_capped_wall(
                g, 0.48, 1.32, seg_l * 0.84,
                (ro * math.cos(rad), 9.0, ro * math.sin(rad)), M,
                yaw=-ang, embed=0.10, shadows=True, bevel=0.0,
            )

    # The score dial hangs from the north rim below the gimbal walkway.
    for x in (-1.85, 1.85):
        g.add(mf.box(.35, 1.25, .58).move(x, 8.25, 20.58), M["bronze"], collide="box")
    s.scoreboard((0, 8.45, 21.04), 0, 6.5, height=1.9, mat=M["verdigris"], trim=M["cyan"])

    # Upper Orrery Deck (y=17.5) — zero coplanar overlap!
    g.add(mf.box(4.8, 0.62, 4.8).move(0, 16.92, 0), M["stone"], collide="box", shadows=True)
    for yaw in (0, 90, 180, 270):
        ag = g.group((0, 0, 0), yaw=yaw)
        ag.add(mf.box(4.6, 0.56, 9.4).move(0, 16.94, 7.1), M["stone"], collide="box", shadows=True)
    for k in range(8):
        ang = k * 45.0 + 22.5
        rad = math.radians(ang)
        rm = 10.6
        g.add(mf.box(2.8, 0.48, 7.6).rotate(y=-ang).move(rm * math.cos(rad), 16.96, rm * math.sin(rad)),
              M["concrete"], collide="box", shadows=False)
        if k % 2 == 0:
            ro = 11.8
            g.add(mf.box(0.45, 1.34, 5.8).rotate(y=-ang).move(ro * math.cos(rad), 17.40, ro * math.sin(rad)),
                  M["bronze"], collide="box", shadows=True)

    # A tall polar meridian on the outer cradle outlines the tilted ecliptic
    # against the sky. Cast bosses graduate its circumference at thirty degrees.
    meridian = g.group((0,22.4,0),yaw=22)
    meridian.add(mf.torus(R=21.9,r=.72,seg=64,side=8).rotate(x=90),
                 M["bronze"],collide="mesh",shadows=True)
    meridian.add(mf.torus(R=21.88,r=.19,seg=64,side=6).rotate(x=90).move(0,0,.61),
                 M["amber"],collide=None,shadows=False)
    for k in range(12):
        a=math.radians(k*30)
        meridian.add(mf.icosphere(1.13 if k%3==0 else .78,subdiv=1).flat().move(21.9*math.cos(a),21.9*math.sin(a),0),
                     M["verdigris"],collide="mesh",shadows=False)

    # TWO GIANT TILTED CELESTIAL BRONZE RINGS + DEGREE-TICK CLIMBING BRACKETS
    g.add(mf.torus(R=19.2, r=0.92, seg=36, side=10).rotate(x=32, y=20).move(0, 21.5, 0), M["bronze"], collide="mesh", shadows=True)
    g.add(mf.torus(R=13.5, r=0.70, seg=32, side=10).rotate(x=-44, y=-65).move(0, 21.5, 0), M["bronze"], collide="mesh", shadows=True)
    g.add(mf.torus(R=18.2, r=0.16, seg=32, side=6).rotate(x=32, y=20).move(0, 21.5, 0), M["amber"], collide=None, shadows=False)
    rg = g.group((0, 21.5, 0), pitch=32, yaw=20)
    for k in range(12):
        a = math.radians(k * 30.0)
        rg.add(mf.box(1.2, 0.38, 1.8).rotate(y=-k * 30.0).move(19.9 * math.cos(a), 0, 19.9 * math.sin(a)),
               M["iron"], collide="box", shadows=True)

    # 4 Bronze Astrolabe Cradle Prongs + SOLID CENTRAL AXLE (zero floating spire!)
    for k in range(4):
        ang = math.radians(k * 90.0)
        ca, sa = math.cos(ang), math.sin(ang)
        g.add(mf.box(1.3, 0.50, 1.3).move(5.4 * ca, 17.42, 5.4 * sa), M["bronze"], collide="box", shadows=True)
        pts = [
            (5.4 * ca, 17.55, 5.4 * sa),
            (5.2 * ca, 20.20, 5.2 * sa),
            (3.7 * ca, 23.60, 3.7 * sa),
            (1.3 * ca, 25.80, 1.3 * sa),
            (0.40 * ca, 27.80, 0.40 * sa),
        ]
        g.add(mf.tube(pts, r=0.32, seg=6), M["bronze"], collide="mesh", shadows=True)

    g.add(mf.lathe([
        (0.95, 17.4), (0.65, 19.2), (0.65, 25.8), (0.82, 26.2),
        (0.58, 28.5), (0.34, 33.5), (0.08, 38.5),
    ], seg=12, cap_ends=True), M["bronze"], collide="mesh", shadows=True)
    g.add(mf.torus(R=1.45, r=0.26, seg=16, side=6).move(0, 25.8, 0), M["bronze"], collide="mesh", shadows=True)

    # Crown halo ring + bronze spokes (with collider so zero render-without-collider warning!)
    hg = g.group((0, 31.8, 0), pitch=22)
    hg.add(mf.torus(R=2.2, r=0.16, seg=20, side=6), M["amber"], collide=None, shadows=False)
    for k in range(3):
        a = math.radians(k * 120.0)
        hg.add(mf.beam((0, 0, 0), (2.15 * math.cos(a), 0, 2.15 * math.sin(a)), w=0.14, h=0.14), M["bronze"], collide="box", shadows=True)

    # Caged Glowing Amber Solar Core
    g.add(mf.icosphere(2.1, subdiv=2).flat().move(0, 21.5, 0), M["amber"], collide="mesh", shadows=False)
    for rx, ry in [(0, 0), (90, 0), (90, 90)]:
        g.add(mf.torus(R=2.48, r=0.20, seg=20, side=6).rotate(x=rx, y=ry).move(0, 21.5, 0), M["iron"], collide="mesh", shadows=True)

    # Central Dais Pedestal Spine (bronze collars tightly hugging amber column with collision!)
    g.add(vgrad(mf.lathe([(3.2, 1.5), (2.7, 2.4), (2.3, 8.2), (1.8, 9.6), (2.2, 10.0)], seg=8, cap_ends=True)),
          M["stone_dark"], collide="mesh", shadows=True)
    g.add(mf.box(3.8, 0.42, 3.8).move(0, 9.9, 0), M["bronze"], collide="box", shadows=True)
    g.add(mf.cylinder(0.68, 7.4, seg=8).move(0, 10.1, 0), M["amber"], collide="mesh", shadows=False)
    for ry in (11.6, 13.6, 15.6):
        g.add(mf.cylinder(0.86, 0.32, seg=8).move(0, ry, 0), M["bronze"], collide="mesh", shadows=True)

    g.light((0, 21.5, 0), "#ff9430", intensity=12.5, range=36.0)
    g.light((0, 5.2, 0), "#ff9430", intensity=9.0, range=24.0)

    # An inboard landing supports the whole pickup ring on either side of the gimbal.
    for side in (-1, 1):
        g.add(mf.cylinder(3.45, 0.52, seg=16).move(side * 16.5, 8.73, side * 1.6),
              M["stone"], collide="mesh", shadows=False)
    for lx, ly, lz in [
        (0, 1.65, 10.2), (0, 1.65, -10.2), (10.2, 1.65, 0), (-10.2, 1.65, 0),
        (16.5, 9.31, 1.6), (-16.5, 9.31, -1.6), (0, 17.55, 8.8), (0, 17.55, -8.8),
    ]:
        g.loot((lx, ly, lz))


# ---------------------------------------------------------------------------
# Cardinal Bridges, 4 Asymmetric Diagonal Bridges & Solstice Baffles
# ---------------------------------------------------------------------------
def build_bridges_and_baffles(s, t, M, fp):
    # 4 Cardinal Bridges spanning r=30..52 m with EXACT flush end ramps!
    for yaw, col_mat in [(0, M["amber"]), (180, M["amber"]), (90, M["cyan"]), (270, M["amber"])]:
        ang = math.radians(yaw)
        fp.reserve(44.5 * math.sin(ang), 44.5 * math.cos(ang), 14.0)
        bg = s.group((0, 0, 0), yaw=yaw)
        bg.add(mf.box(7.2, 0.65, 22.0).move(0, 1.15, 41.0), M["concrete"], collide="box", shadows=False)
        bg.add(mf.box(4.2, 0.05, 21.6).move(0, 1.79, 41.0), M["path"], collide=None, shadows=False)
        for pz in (32.5, 41.0, 49.5):
            bg.add(vgrad(mf.box(7.8, 2.32, 1.6).move(0, -1.12, pz)), M["stone_dark"], collide="box", shadows=True)
        for sx in (-3.25, 3.25):
            for pz in (35.0, 47.0):
                add_capped_wall(bg, 0.56, 1.34, 5.8, (sx, 1.80, pz), M, embed=0.08, shadows=True)
            bg.add(mf.box(0.80, 0.85, 0.80).move(sx, 1.76, 30.8), M["stone_dark"], collide="box", shadows=True)
            bg.add(mf.cylinder(0.18, 2.9, seg=8).move(sx, 2.55, 30.8), M["iron"], collide="box", shadows=True)
            bg.add(mf.box(0.52, 0.75, 0.52).move(sx, 5.30, 30.8), col_mat, collide=None, shadows=False)
            bg.add(mf.cone(0.52, 0.45, seg=6).move(sx, 6.02, 30.8), M["bronze"], collide="box", shadows=True)
        # Inner ramp: z = 23.3..30.1 (center 26.7, rises +Z from y=-1.05 to 1.80)
        bg.add(mf.wedge(6.8, 2.85, 6.8).move(0, -1.05, 26.7), M["stone"], collide="mesh", shadows=True)
        # Outer ramp: z = 51.9..58.7 (center 55.3, rotate(y=180) rises -Z from terrain to 1.80)
        outer_y = col_height_at(t, 59.0 * math.sin(ang), 59.0 * math.cos(ang), lod=2)
        ramp_base = min(outer_y - 0.15, 1.2)
        bg.add(mf.wedge(6.8, max(0.45, 1.80 - ramp_base), 6.8).rotate(y=180).move(0, ramp_base, 55.3),
               M["stone"], collide="mesh", shadows=True)
        bg.loot((0, 1.88, 41.0))
        bg.route((0, -0.98, 22.8), (0, 1.80, 41.0), width=3.6)
        bg.route((0, 1.80, 41.0), (0, outer_y, 60.0), width=3.6)

    # 4 ASYMMETRIC Diagonal Canal Bridges at (+/-52, +/-52) — ramps facing CORRECTLY inward!
    diag_specs = [
        (52, 52, 45, "ne"),
        (-52, -52, 45, "sw"),
        (-52, 52, -45, "nw"),
        (52, -52, -45, "se"),
    ]
    for bx, bz, byaw, tag in diag_specs:
        fp.reserve(bx, bz, 15.0)
        cg = s.group((bx, 0.0, bz), yaw=byaw)
        cg.add(mf.box(15.6, 0.65, 6.0).move(0, 2.15, 0), M["concrete"], collide="box", shadows=False)
        cg.add(mf.box(15.2, 0.05, 3.6).move(0, 2.79, 0), M["path"], collide=None, shadows=False)
        for sx in (-7.0, 7.0):
            cg.add(vgrad(mf.box(2.4, 3.4, 6.4).move(sx, -1.12, 0)), M["stone_dark"], collide="box", shadows=True)
            # CORRECT ramp orientation: sx<0 rises toward +X (y=90); sx>0 rises toward -X (y=-90)!
            ryaw = -90 if sx > 0 else 90
            rcx = 11.1 if sx > 0 else -11.1
            end_pt = cg.point((14.6 if sx > 0 else -14.6, 0.0, 0.0))
            shore_y = col_height_at(t, end_pt[0], end_pt[2], lod=2)
            r_base = min(shore_y - 0.15, 2.2)
            cg.add(mf.wedge(5.8, max(0.50, 2.80 - r_base), 6.8).rotate(y=ryaw).move(rcx, r_base, 0),
                   M["stone"], collide="mesh", shadows=True)
        for sz in (-2.70, 2.70):
            for ox in (-3.8, 3.8):
                if tag == "sw" and sz < 0 and ox > 0:
                    cg.add(vgrad(mf.box(2.2, 0.85, 0.7).rotate(y=22).move(5.2, 2.8, -2.5)), M["stone"], collide="box", shadows=True)
                    continue
                add_capped_wall(cg, 5.4, 1.34, 0.56, (ox, 2.80, sz), M, embed=0.08, shadows=True)
        if tag == "nw":
            cg.add(vgrad(mf.arch_gate(6.4, 6.2, thickness=1.1, depth=1.8, opening_w=4.2, opening_h=4.3).rotate(y=90).move(0, 2.75, 0)),
                   M["stone"], collide="mesh", shadows=True)
            cg.add(mf.box(2.1, 0.36, 6.8).move(0, 8.90, 0), M["bronze"], collide="box", shadows=True)
            cg.add(mf.box(0.36, 0.55, 0.36).move(0, 9.26, 0), M["cyan"], collide=None, shadows=False)
        elif tag == "ne":
            cg.add(mf.box(5.6, 0.14, 4.8).move(-1.5, 2.74, 0), M["wood"], collide="box", shadows=True)
            cg.add(make_crystal(height=3.6, seed=411, count=4, radius=0.45).move(1.6, 2.75, 2.5), M["cryst_v"], collide="bbox", shadows=False)
            cg.add(make_crystal(height=2.8, seed=412, count=3, radius=0.38).move(-2.2, 2.75, -2.4), M["cryst_a"], collide="bbox", shadows=False)
        elif tag == "se":
            for oz in (-0.65, 0.65):
                p_pts = [(-6.2, 3.2, 2.7 + oz * 0.25), (-4.0, 6.4, 2.7 + oz * 0.25),
                         (4.0, 6.4, 2.7 + oz * 0.25), (6.2, 3.2, 2.7 + oz * 0.25)]
                cg.add(mf.tube(p_pts, r=0.28, seg=8), M["iron"], collide="mesh", shadows=True)
            cg.add(mf.box(1.4, 3.6, 1.4).move(-5.2, 2.75, 2.7), M["stone_dark"], collide="box", shadows=True)
            cg.add(mf.box(1.4, 3.6, 1.4).move(5.2, 2.75, 2.7), M["stone_dark"], collide="box", shadows=True)
        elif tag == "sw":
            for sx in (-2.4, 2.4):
                cg.add(mf.beam((sx, 2.75, -2.6), (sx, 7.6, -2.6), w=0.35, h=0.35), M["iron"], collide="box", shadows=True)
                cg.add(mf.beam((sx, 2.75, 2.6), (sx, 7.6, 2.6), w=0.35, h=0.35), M["iron"], collide="box", shadows=True)
                cg.add(mf.beam((sx, 7.5, -2.7), (sx, 7.5, 2.7), w=0.38, h=0.40), M["iron"], collide="box", shadows=True)
            cg.add(mf.beam((-2.4, 7.5, 0), (2.4, 7.5, 0), w=0.32, h=0.32), M["bronze"], collide="box", shadows=True)
        cg.loot((0, 2.86, 0))
        p_l = cg.point((-15.0, 0.0, 0.0))
        p_r = cg.point((15.0, 0.0, 0.0))
        yl = col_height_at(t, p_l[0], p_l[2], lod=2)
        yr = col_height_at(t, p_r[0], p_r[2], lod=2)
        cg.route((-15.0, yl, 0), (0, 2.80, 0), width=3.2)
        cg.route((0, 2.80, 0), (15.0, yr, 0), width=3.2)

    # 2 Grand Solstice Baffle Gates at (0, +/-78) — raised plaza pad +0.16 m above terrain -> ZERO coplanar!
    for sign, yaw in [(1, 0), (-1, 180)]:
        z0 = sign * 78.0
        fp.reserve(0, z0, 18.0)
        y0 = col_height_at(t, 0, z0, lod=2)
        gg = s.group((0, y0, z0), yaw=yaw)
        gg.add(mf.box(28.0, 0.56, 12.0).move(0, -0.40, 0), M["path"], collide="box", shadows=False)
        gg.add(vgrad(mf.box(9.0, 1.3, 2.8, bevel=0.05).move(0, 0.12, 0)), M["stone_dark"], collide="box", shadows=True)
        gg.add(vgrad(mf.box(8.4, 3.6, 2.2, bevel=0.05).move(0, 1.22, 0)), M["stone"], collide="box", shadows=True)
        gg.add(mf.box(9.0, 0.38, 2.6).move(0, 4.78, 0), M["bronze"], collide="box", shadows=True)
        for sx in (-7.2, 7.2):
            gg.add(vgrad(mf.arch_gate(6.4, 7.4, thickness=1.1, depth=2.2, opening_w=4.2, opening_h=5.2).move(sx, 0.14, 0)),
                   M["stone"], collide="mesh", shadows=True)
            gg.add(mf.box(6.7, 0.28, 2.45).move(sx, 7.50, 0), M["trim"], collide="box", shadows=False)
            gg.route((sx, 0.16, -5.5), (sx, 0.16, 5.5), width=3.2)
        for sx in (-14.5, 14.5):
            add_capped_wall(gg, 5.8, 1.38, 0.90, (sx, 0.16, 4.2), M, yaw=sx * 1.1, embed=0.55)
        gg.add(mf.box(0.32, 2.8, 2.30).move(0, 1.62, 0), M["amber"], collide=None, shadows=False)
        gg.light((0, 4.8, -3.0), "#ff9430", intensity=7.5, range=18.0)
        gg.loot((-7.2, 0.22, -4.8))
        gg.loot((7.2, 0.22, 4.8))

    # 2 East/West Causeway Arches at (+/-68, 0) — raised plaza pad +0.16 m -> ZERO coplanar!
    for sign, yaw in [(-1, 90), (1, 270)]:
        x0 = sign * 68.0
        fp.reserve(x0, 0, 14.0)
        y0 = col_height_at(t, x0, 0, lod=2)
        ew = s.group((x0, y0, 0), yaw=yaw)
        ew.add(mf.box(16.0, 0.56, 10.0).move(0, -0.40, 0), M["path"], collide="box", shadows=False)
        ew.add(vgrad(mf.arch_gate(8.4, 7.2, thickness=1.4, depth=2.0, opening_w=5.4, opening_h=5.2).move(0, 0.14, 0)),
               M["stone"], collide="mesh", shadows=True)
        ew.add(mf.box(8.8, 0.35, 2.3).move(0, 7.30, 0), M["bronze"], collide="box", shadows=True)
        for sx in (-6.8, 6.8):
            add_capped_wall(ew, 4.8, 1.38, 0.85, (sx, 0.16, 2.6), M, yaw=sx * 2.5, embed=0.55)
        ew.route((0, 0.16, -4.5), (0, 0.16, 4.5), width=4.0)


# ---------------------------------------------------------------------------
# POI 1 & 2: NORTH GATE (Moon-Lock, T1 + Warmup) & SOUTH GATE (Drydock, T2)
# Open-air lens courts with two staggered exits on each wing.
# ---------------------------------------------------------------------------
def build_team_gates(s, t, M, fp):
    fp.reserve(0, 138, 42.0)
    fp.reserve(0, -138, 42.0)
    fp.reserve(32, -100, 14.0)

    def build_lens_court(g, accent, lhex):
        # The storm lenses are set into a stone sill. Bronze mullions hold the
        # tinted panes. Two offset ends open to the court and the flank stair.
        for sx in (-1, 1):
            cx = sx * 22
            g.add(mf.slab(21, 21, .18).move(cx,.025,-3), M["path"], collide="box", shadows=False)
            for x in (-7.9, 7.9):
                g.add(mf.box(.28,.04,19.2).move(cx+x,.037,-3),M["bronze"],collide=None,shadows=False)
            for x,z,length,yaw,height in [(cx,3.6,26.35,0,7.65),(cx,-13.1,27.6,0,7.85),
                                         (sx*9.0,.65,8.1,90,7.85),(sx*34.9,-7.7,11.7,90,7.85),
                                         (sx*5.15,-8.0,17.5,90,7.75),(sx*38.7,2.0,15.2,90,7.75)]:
                frame = g.group((x,0,z),yaw=yaw)
                add_capped_wall(frame,length,1.30,.9,(0,0,0),M,wall_mat="stone_dark",
                                cap_mat="bronze",embed=.12)
                # A bowed storm lens rises above the brass transom. The curved
                # upper edge sheds water and has no horizontal standing ledge.
                crown = 5.6 if yaw==0 and z>0 else 2.8
                top = [(length*.5*math.cos(a),height+crown*math.sin(a))
                       for a in np.linspace(0, math.pi, 13)]
                outline = [(-length*.5,1.29),(length*.5,1.29),*top]
                frame.add(mf.extrude_xy(outline,.15),M["lens"],collide="mesh",shadows=False)
                crest=mf.tube([(tx,ty,0) for tx,ty in top],r=.12,seg=4)
                frame.add(crest,M["verdigris"],collide="mesh",shadows=False)
                for at in (-.491,0,.491):
                    foot = at*length
                    frame.add(mf.box(.38,height,.52).move(foot,0,0),M["verdigris"],collide="mesh",shadows=False)
                    frame.add(mf.box(.5,.32,.62).move(foot,1.24,0),M["bronze"],collide="mesh",shadows=False)
                frame.add(mf.box(length+.22,.19,.32).move(0,height-.15,0),M["bronze"],collide="mesh",shadows=False)
                if yaw==0 and z>0:
                    # Two fan-shaped brackets transfer the transom to its end posts.
                    for side in (-1,1):
                        pivot = np.array([side*(length*.492),height-.18,-.16])
                        arc = [pivot+[-side*3.5*math.cos(a),-3.5*math.sin(a),0]
                               for a in np.linspace(0,math.pi/2,11)]
                        frame.add(mf.tube(arc,r=.12,seg=5),M["bronze"],collide="mesh",shadows=False)
                        for end in arc[2:-1:3]:
                            frame.add(mf.beam(pivot,end,w=.14,h=.14),M["verdigris"],collide="mesh",shadows=False)
            # A navigator's azimuth dial engraved in the open court.
            for radius,width,metal in [(7.0,.32,"bronze"),(6.50,.16,"verdigris"),(2.3,.25,"bronze")]:
                g.add(mf.ring(radius,radius-width,48).move(cx,.086,-3),M[metal],collide=None,shadows=False)
            for k in range(12):
                a = math.radians(k*30)
                g.add(mf.box(.18,.032,.62).rotate(y=k*30).move(cx+5.84*math.sin(a),.055,-3+5.84*math.cos(a)),
                      M["bronze"],collide=None,shadows=False)
            # Copper strips turn out through the two clear aisles. A lit newel
            # marks the opening between the ends of the staggered screens.
            for xx,zz,run in [(sx*30.2,.72,16.0),(sx*13.5,-6.5,14.1)]:
                for edge in (-1,1):
                    g.add(mf.box(run,.038,.15).move(xx,.031,zz+edge*1.18),
                          M["verdigris"],collide=None,shadows=False)
            for xx,zz in [(sx*34.9,-1.91),(sx*9.0,-3.36)]:
                g.add(mf.cylinder(.48,1.28,seg=8).move(xx,.0,zz),M["bronze"],collide="mesh",shadows=False)
                g.add(mf.icosphere(.35,subdiv=1).flat().move(xx,1.52,zz),accent,collide="mesh",shadows=False)
            g.light((cx,3.7,5),lhex,intensity=8,range=16)
            g.route((cx,.07,-6.5),(sx*7.4,.07,-6.5),width=3.6)
            g.route((cx,.07,.7),(sx*36.4,.07,.7),width=3.0)
            g.add(vgrad(mf.stairs(4.6,3.6,8.4,steps=16).rotate(y=90 if sx>0 else -90).move(sx*36.2,-3.65,8.2)),
                  M["stone"],collide="mesh",shadows=True)

        # Bronze archivolt and keystone sit against the approach face.
        radius = 4.27
        for face in (7.91,11.29):
            g.add(upright_arch_tube(radius,.28,seg=30,side=8).move(0,4.3,face),
                  M["bronze"],collide="mesh",shadows=False)
            for side in (-1,1):
                g.add(mf.box(.56,4.4,.52).move(side*radius,0,face),M["bronze"],collide="box",shadows=False)
            for step in range(1,8):
                a=math.pi*step/8
                g.add(mf.box(.32,.72,.47).rotate(z=step*22.5-90).move(radius*math.cos(a),4.3+radius*math.sin(a),face),
                      M["verdigris"],collide="mesh",shadows=False)
        for x in (-3.15,3.15):
            g.add(mf.box(.22,.035,22).move(x,.074,-.25),M["bronze"],collide=None,shadows=False)
        for r,w in [(5.9,.27),(5.46,.12),(2.0,.21)]:
            g.add(mf.ring(r,r-w,60).move(0,.12,4.7),M["bronze"],collide=None,shadows=False)
        for k in range(8):
            # Triangular points form a different silhouette from the circular graduation marks.
            length = 4.9 if k%2==0 else 3.55
            fin = mf.prism([(-.48,1.65),(.48,1.65),(0,length)],h=.034)
            g.add(fin.rotate(y=k*45).move(0,.088,4.7),M["verdigris" if k%2 else "bronze"],collide=None,shadows=False)

    # --- 1. NORTH GATE ("Moon-Lock", Team 1 + Warmup) ---
    ng = s.group((0, 6.2, 138.0), yaw=180)
    ng.add(mf.slab(77.0, 28.0, 3.6).move(0, 0, -2.0), M["concrete"], collide="box", shadows=False)
    ng.add(mf.box(7.4, 0.05, 23.0).move(0, 0.01, 0.0), M["path"], collide=None, shadows=False)
    # Monumental Moon-Lock Arrival Arch framing the Starwell Orrery straight south!
    ng.add(vgrad(mf.arch_gate(12.2, 11.2, thickness=2.2, depth=3.2, opening_w=7.8, opening_h=8.2).move(0, 0, 9.6)),
           M["stone"], collide="mesh", shadows=True)
    ng.add(mf.box(13.0, 0.52, 3.7).move(0, 11.15, 9.6), M["bronze"], collide="box", shadows=True)
    s.scoreboard(ng.point((0, 9.8, 7.50)), ng.yaw(180), 9.5,
                 height=2.25, mat=M["bronze"], trim=M["cyan"])
    # Properly seated upright bronze crescent arch resting directly on the lintel (0 floating!)
    ng.add(upright_arch_tube(R=2.2, r=0.22, a0_deg=0.0, a1_deg=180.0, seg=18, side=6).move(0, 11.55, 9.6),
           M["bronze"], collide="mesh", shadows=True)
    ng.add(mf.cylinder(0.18, 1.8, seg=8).move(0, 11.55, 9.6), M["bronze"], collide="box", shadows=True)
    ng.add(mf.icosphere(0.55, subdiv=1).move(0, 13.4, 9.6), M["cyan"], collide=None, shadows=False)

    for sx in (-16.5, 16.5):
        ng.add(vgrad(mf.box(4.4, 2.2, 4.4, bevel=0.05).move(sx, 0, 9.2)), M["stone_dark"], collide="box", shadows=True)
        ng.add(vgrad(mf.box(3.8, 13.8, 3.8, bevel=0.05).move(sx, 2.0, 9.2)), M["stone"], collide="box", shadows=True)
        for ry in (6.5, 11.2):
            ng.add(mf.box(4.15, 0.28, 4.15).move(sx, ry, 9.2), M["bronze"], collide="box", shadows=True)
        ng.add(mf.cone(2.5, 5.8, seg=6).move(sx, 15.7, 9.2), M["verdigris"], collide="mesh", shadows=True)
        ng.add(mf.box(0.42, 10.6, 3.94).move(sx, 3.2, 9.2), M["cyan"], collide=None, shadows=False)
        ng.light((sx, 8.8, 12.2), "#2ce0f0", intensity=7.5, range=20.0)

    build_lens_court(ng, M["cyan"], "#2ce0f0")

    for px in (-9.6, 9.6):
        add_capped_wall(ng, 5.0, 1.38, 0.78, (px, 0.0, 9.8), M, embed=0.10)
    # Stairs shifted -0.04 m vertically so top face doesn't z-fight slab top!
    for sx in (-7.2, 7.2):
        ng.add(vgrad(mf.stairs(4.8, 4.2, 9.2, steps=18).rotate(y=180).move(sx, -4.24, 16.4)), M["stone"], collide="mesh", shadows=True)
    # High rear arrival baffle protects the central court from the north rim.
    add_capped_wall(ng, 24.0, 5.2, 1.2, (0, 0.0, -13.0), M, embed=0.10)
    ng.route((0, 0.05, -2.0), (0, 0.05, 11.5), width=5.0)
    for lx, lz in [(-20.0, -5.5), (20.0, -5.5), (-26.0, 1.5), (26.0, 1.5), (-2.0, -9.7), (2.0, -7.6)]:
        ng.loot((lx, 0.05, lz))

    # --- 2. SOUTH GATE ("Drydock", Team 2) ---
    sg = s.group((0, 6.2, -138.0), yaw=0)
    sg.add(mf.slab(77.0, 28.0, 3.6).move(0, 0, -2.0), M["concrete"], collide="box", shadows=False)
    sg.add(mf.box(7.4, 0.05, 23.0).move(0, 0.01, 0.0), M["path"], collide=None, shadows=False)
    sg.add(vgrad(mf.arch_gate(12.2, 11.2, thickness=2.2, depth=3.2, opening_w=7.8, opening_h=8.2).move(0, 0, 9.6)),
           M["stone"], collide="mesh", shadows=True)
    sg.add(mf.box(13.0, 0.52, 3.7).move(0, 11.15, 9.6), M["verdigris"], collide="box", shadows=True)
    s.scoreboard(sg.point((0, 9.8, 7.50)), sg.yaw(180), 9.5,
                 height=2.25, mat=M["verdigris"], trim=M["cyan"])

    sg.add(vgrad(mf.box(4.4, 2.2, 4.4, bevel=0.05).move(16.5, 0, 9.2)), M["stone_dark"], collide="box", shadows=True)
    sg.add(vgrad(mf.box(3.8, 13.8, 3.8, bevel=0.05).move(16.5, 2.0, 9.2)), M["stone"], collide="box", shadows=True)
    sg.add(mf.cone(2.5, 5.2, seg=12).move(16.5, 15.7, 9.2), M["verdigris"], collide="mesh", shadows=True)
    sg.add(mf.box(0.42, 10.6, 3.94).move(16.5, 3.2, 9.2), M["cyan"], collide=None, shadows=False)
    sg.light((16.5, 8.8, 12.2), "#2ce0f0", intensity=7.5, range=20.0)

    sg.add(vgrad(mf.box(4.4, 2.2, 4.4, bevel=0.05).move(-16.5, 0, 9.2)), M["stone_dark"], collide="box", shadows=True)
    sg.add(vgrad(mf.box(3.8, 7.6, 3.8, bevel=0.05).move(-16.5, 2.0, 9.2)), M["stone"], collide="box", shadows=True)
    sg.add(mf.scaffold(4.8, 15.2, 4.8, levels=4).move(-16.5, 0, 9.2), M["iron"], collide="mesh", shadows=True)
    sg.add(mf.box(0.42, 6.2, 3.94).move(-16.5, 2.2, 9.2), M["cyan"], collide=None, shadows=False)
    sg.light((-16.5, 7.5, 12.2), "#2ce0f0", intensity=7.5, range=20.0)

    for oz in (-0.85, 0.85):
        pipe_pts = [(12.0 + oz, -0.5, 10.2), (12.0 + oz, -1.2, 16.0), (16.5 + oz, -5.8, 22.0), (22.0 + oz, -6.8, 28.0)]
        sg.add(mf.tube(pipe_pts, r=0.36, seg=8), M["iron"], collide="mesh", shadows=True)

    build_lens_court(sg, M["cyan"], "#2ce0f0")

    for px in (-9.6, 9.6):
        add_capped_wall(sg, 5.0, 1.38, 0.78, (px, 0.0, 9.8), M, embed=0.10)
    for sx in (-7.2, 7.2):
        sg.add(vgrad(mf.stairs(4.8, 4.2, 9.2, steps=18).rotate(y=180).move(sx, -4.24, 16.4)), M["stone"], collide="mesh", shadows=True)
    add_capped_wall(sg, 24.0, 5.2, 1.2, (0, 0.0, -13.0), M, embed=0.10)
    sg.route((0, 0.05, -2.0), (0, 0.05, 11.5), width=5.0)
    for lx, lz in [(-20.0, -5.5), (20.0, -5.5), (-26.0, 1.5), (26.0, 1.5), (-2.0, -9.7), (2.0, -7.6)]:
        sg.loot((lx, 0.05, lz))

    # Drydocked Verdigris Survey Barge moored in the flooded SE brine cove at (32, -100)
    bg = s.group((32.0, -1.10, -100.0), yaw=32, roll=7)
    hull_poly = [(-2.8, -7.8), (2.8, -7.8), (3.6, 3.2), (0.0, 10.0), (-3.6, 3.2)]
    bg.add(vgrad(mf.prism(hull_poly, h=2.5)), M["verdigris"], collide="mesh", shadows=True)
    bg.add(mf.box(4.8, 0.22, 11.6).move(0, 2.40, -1.0), M["wood"], collide="box", shadows=True)
    bg.add(vgrad(mf.box(4.4, 2.3, 4.6, bevel=0.05).move(0, 2.48, -3.6)), M["iron"], collide="box", shadows=True)
    bg.add(mf.box(4.7, 0.32, 5.0).move(0, 4.72, -3.6), M["bronze"], collide="box", shadows=True)
    bg.add(mf.box(3.5, 0.45, 0.14).move(0, 3.65, -1.26), M["amber"], collide=None, shadows=False)
    bg.add(mf.cylinder(0.24, 8.2, seg=8, r_top=0.10).move(0, 2.5, 2.8), M["bronze"], collide="box", shadows=True)
    for sx in (-2.9, 2.9):
        bg.add(mf.beam((0, 9.8, 2.8), (sx, 2.5, 1.5), w=0.09, h=0.09), M["iron"], collide=None, shadows=True)
    bg.add(mf.beam((0, 9.8, 2.8), (0, 2.5, 8.8), w=0.09, h=0.09), M["iron"], collide=None, shadows=True)
    bg.add(mf.torus(R=0.80, r=0.11, seg=14, side=6).rotate(x=90).move(0, 10.4, 2.8), M["bronze"], collide="mesh", shadows=True)
    bg.add(mf.cylinder(0.32, 0.72, seg=8).move(0, 10.0, 2.8), M["cyan"], collide=None, shadows=False)
    bg.light((0, 10.4, 2.8), "#22e8e4", intensity=6.0, range=16.0)
    # Stone slipway mooring pier
    slip_y = t.height_at(21.0, -103.0)
    sg_pier = s.group((21.0, max(slip_y, 0.6), -103.0), yaw=32)
    sg_pier.add(vgrad(mf.box(4.2, 2.6, 13.0).move(0, -1.9, 0)), M["stone_dark"], collide="box", shadows=True)
    sg_pier.add(mf.box(4.4, 0.14, 13.2).move(0, 0.65, 0), M["path"], collide="box", shadows=False)
    for pz in (-5.0, 0.0, 5.0):
        sg_pier.add(mf.cylinder(0.26, 0.85, seg=8).move(1.6, 0.72, pz), M["iron"], collide="box", shadows=True)
    sg_pier.loot((0.0, 0.85, -2.5))


# ---------------------------------------------------------------------------
# POI 3: WEST FLANK — THE KILNS (-114, +6)
# ---------------------------------------------------------------------------
def build_kilns(s, t, M, fp):
    fp.reserve(-114, 6, 33.0)
    kg = s.group((-114.0, 3.0, 6.0), yaw=6)
    kg.add(mf.slab(44.0, 50.0, 2.6).move(0, 0, 0), M["concrete"], collide="box", shadows=False)
    kg.add(mf.box(16.0, 0.05, 42.0).move(9.0, 0.01, 0), M["path"], collide=None, shadows=False)
    kg.add(vgrad(mf.box(15.0, 3.2, 42.0).move(-18.0, -0.1, 0)), M["stone_dark"], collide="box", shadows=True)
    kg.add(mf.box(15.2, 0.14, 42.2).move(-18.0, 3.04, 0), M["trim"], collide="box", shadows=False)
    # Flush stairs: rear terrace east edge is at x=-10.5, stairs length 6.4 -> center x=-7.3 (-10.5..-4.1)
    for z in (-8.0, 8.0):
        stair_flight(kg, 4.2, 3.14, 6.4, 20, (-7.3, 0, z), -90, M["stone"])
        kg.route((-3.5, 0.05, z), (-12.5, 3.18, z), width=3.0)

    kiln_specs = [
        (-10.2, -16.2, 5.2, 13.0),
        (-13.5, 0.0,  5.7, 22.0),
        (-9.4, 16.8,  5.4, 17.0),
    ]
    for kx, kz, r, h in kiln_specs:
        for a in (45, 135, 225, 315):
            ar = math.radians(a)
            lx, lz = kx + r * 0.78 * math.cos(ar), kz + r * 0.78 * math.sin(ar)
            kg.add(vgrad(mf.box(2.3, 1.2, 2.3).rotate(y=-a).move(lx, 0, lz)), M["stone_dark"], collide="box", shadows=True)
            kg.add(vgrad(mf.box(2.0, 4.8, 2.0).rotate(y=-a).move(lx, 1.0, lz)), M["brick"], collide="box", shadows=True)
        kg.add(mf.cylinder(r * 0.38, 1.4, seg=14).move(kx, 0, kz), M["iron"], collide="mesh", shadows=True)
        kg.add(mf.cylinder(r * 0.32, 0.22, seg=14).move(kx, 1.32, kz), M["amber"], collide=None, shadows=False)
        kg.light((kx, 3.0, kz), "#ff7c24", intensity=9.5, range=20.0)
        prof = [(r, 5.2), (r * 0.90, h * 0.68), (r * 0.66, h), (r * 0.78, h + 0.55), (r * 0.68, h + 0.72)]
        kg.add(vgrad(mf.lathe(prof, seg=18, cap_ends=True).move(kx, 0, kz), lo=0.72, hi=1.02), M["brick"], collide="mesh", shadows=True)
        for by in range(6, int(h), 3):
            frac = (by - 5.2) / max(1.0, h - 5.2)
            br = r * (1.0 - 0.30 * frac) + 0.16
            kg.add(mf.torus(R=br, r=0.20, seg=18, side=6).move(kx, by, kz), M["iron"], collide="mesh", shadows=True)
        kg.add(mf.cylinder(r * 0.52, 0.22, seg=12).move(kx, h + 0.42, kz), M["amber"], collide=None, shadows=False)
        # The capped brick drum feeds an open, glowing flue above its rim.
        foot = h + .65
        kg.add(mf.cylinder(r*.61,1.62,seg=20).move(kx,foot,kz),M["ember"],collide="mesh",shadows=False)
        for k in range(10):
            a=math.radians(k*36)
            kg.add(mf.box(.85,1.80,.50).rotate(y=k*36).move(kx+r*.62*math.sin(a),foot-.06,kz+r*.62*math.cos(a)),
                   M["brick"],collide="mesh",shadows=True)
        kg.add(mf.cylinder(r*.73,.44,seg=20,r_top=r*.79).move(kx,foot+1.55,kz),
               M["bronze"],collide="mesh",shadows=True)
        for da in (0, 90):
            kg.add(mf.beam((kx - r * 0.65 * math.cos(math.radians(da)), h + 0.7, kz - r * 0.65 * math.sin(math.radians(da))),
                           (kx + r * 0.65 * math.cos(math.radians(da)), h + 2.0, kz + r * 0.65 * math.sin(math.radians(da))),
                           w=0.30, h=0.30), M["iron"], collide="box", shadows=True)
        kg.add(mf.cone(r * 0.64, 1.8, seg=16).move(kx, h + 2.60, kz), M["iron"], collide="mesh", shadows=True)

    kg.add(mf.catwalk((-3.2, 8.0, -14.0), (-3.2, 8.0, 15.5), width=3.4), M["iron"], collide="mesh", shadows=True)
    kg.add(mf.catwalk((-11.5, 13.5, 1.5), (6.5, 13.5, 1.5), width=3.2), M["iron"], collide="mesh", shadows=True)
    kg.add(mf.box(7.2, 0.45, 7.8).move(7.0, 13.0, 1.5), M["wood"], collide="box", shadows=True)
    kg.add(mf.box(0.45, 1.36, 7.6).move(10.3, 13.45, 1.5), M["iron"], collide="box", shadows=True)
    for sx in (4.0, 9.6):
        for sz in (-2.0, 5.0):
            kg.add(mf.box(0.85, 13.1, 0.85).move(sx, 0, sz), M["iron"], collide="box", shadows=True)
        kg.add(mf.beam((sx, 0.5, -2.0), (sx, 6.8, 5.0), w=0.28, h=0.28), M["iron"], collide="box", shadows=True)
        kg.add(mf.beam((sx, 6.8, -2.0), (sx, 12.8, 5.0), w=0.28, h=0.28), M["iron"], collide="box", shadows=True)
    for sz in (-2.0, 5.0):
        kg.add(mf.beam((4.0, 6.8, sz), (9.6, 6.8, sz), w=0.35, h=0.35), M["iron"], collide="box", shadows=True)
        kg.add(mf.beam((4.0, 12.9, sz), (9.6, 12.9, sz), w=0.40, h=0.40), M["iron"], collide="box", shadows=True)
    kg.light((6.8, 11.2, 1.5), "#ff9430", intensity=7.0, range=16.0)

    kg.add(mf.box(12.5, 0.45, 1.2).move(1.0, 0.0, 1.5), M["iron"], collide="box", shadows=True)
    kg.add(mf.box(11.6, 0.14, 0.52).move(1.0, 0.38, 1.5), M["amber"], collide=None, shadows=False)

    # Casting aisles and inspection rings carry the glow of the hot glass.
    for z in (-8,8):
        for dz in (-2.12,2.12):
            kg.add(mf.box(19.0,.04,.25).move(5.55,.08,z+dz),M["bronze"],collide=None,shadows=False)
    for x,z in [(2.5,-5.5),(13.5,-15),(14,15.5)]:
        kg.add(mf.ring(2.65,2.39,32).move(x,.074,z),M["verdigris"],collide=None,shadows=False)
    # 28-segment smooth riveted bronze lens blanks
    for cx, cz, cr, ch in [
        (6.5, -11.5, 2.2, 1.38), (12.5, -5.5, 1.9, 1.42), (9.5, 10.5, 2.3, 1.38),
        (4.0, 17.5, 2.0, 1.42), (14.5, 2.5, 2.0, 1.36),
    ]:
        kg.add(mf.box(cr * 1.65, 0.35, cr * 1.65).move(cx, 0, cz), M["wood"], collide="box", shadows=True)
        kg.add(mf.cylinder(cr, ch, seg=28).move(cx, 0.30, cz), M["bronze"], collide="mesh", shadows=True)
        kg.add(mf.ring(cr * 0.76, cr * 0.52, 28).move(cx, 0.30 + ch + 0.03, cz), M["iron"], collide=None, shadows=True)

    for pz in (-16.5, -4.5, 9.5, 19.0):
        add_capped_wall(kg, 0.78, 1.38, 6.2, (20.2, 0.0, pz), M, embed=0.10)
    add_capped_wall(kg, 1.0, 2.6, 8.0, (-18.0, 3.15, -17.5), M, embed=0.10)
    add_capped_wall(kg, 1.0, 2.6, 8.0, (-18.0, 3.15, 17.5), M, embed=0.10)

    for lx, ly, lz in [
        (13.5, 0.05, -15.0), (14.0, 0.05, 15.5), (2.5, 0.05, -5.5),
        (-20.5, 3.22, -6.5), (-20.5, 3.22, 8.5), (6.5, 13.50, 1.5),
        (-3.2, 8.10, 6.5), (16.0, 0.05, -9.5),
    ]:
        kg.loot((lx, ly, lz))


# ---------------------------------------------------------------------------
# POI 4: EAST FLANK — PRISM GARDEN (+114, -6)
# ---------------------------------------------------------------------------
def build_prism_garden(s, t, M, fp):
    fp.reserve(114, -6, 33.0)
    pg = s.group((114.0, 3.0, -6.0), yaw=-6)
    pg.add(mf.cylinder(26.0, 2.6, seg=8).move(0, -2.6, 0), M["concrete"], collide="mesh", shadows=False)
    pg.add(mf.cylinder(16.0, 0.05, seg=8).move(0, 0.01, 0), M["path"], collide=None, shadows=False)
    pg.add(vgrad(mf.box(15.0, 3.2, 40.0).move(18.0, -0.1, 0)), M["stone_dark"], collide="box", shadows=True)
    pg.add(mf.box(15.2, 0.14, 40.2).move(18.0, 3.04, 0), M["trim"], collide="box", shadows=False)
    # Flush stairs: terrace west edge x=+10.5, stairs length 6.4 -> center x=+7.3 (+4.1..+10.5)
    for z in (-8.0, 8.0):
        stair_flight(pg, 4.2, 3.14, 6.4, 20, (7.3, 0, z), 90, M["stone"])
        pg.route((3.5, 0.05, z), (12.5, 3.18, z), width=3.0)

    R_dome = 19.2
    H_dome = 20.5
    for k in range(8):
        ang = k * 45.0
        rad = math.radians(ang)
        max_phi = 76.0 if k not in (2, 5) else 48.0
        pts = [
            (R_dome * math.cos(math.radians(step * max_phi / 8.0)) * math.cos(rad),
             H_dome * math.sin(math.radians(step * max_phi / 8.0)),
             R_dome * math.cos(math.radians(step * max_phi / 8.0)) * math.sin(rad))
            for step in range(9)
        ]
        pg.add(mf.tube(pts, r=0.48, seg=6), M["bronze"], collide="mesh", shadows=True)
        pg.add(vgrad(mf.box(2.4, 3.0, 2.4).rotate(y=-ang).move(R_dome * math.cos(rad), 0, R_dome * math.sin(rad))),
               M["stone"], collide="box", shadows=True)
        pg.add(mf.box(2.7, 0.28, 2.7).rotate(y=-ang).move(R_dome * math.cos(rad), 2.95, R_dome * math.sin(rad)),
               M["bronze"], collide="box", shadows=True)

    # EXACT radius at y=6.8 and y_hi so horizontal beams intersect every dome rib solidly (0 floating!)
    y_mid = 6.8
    r_mid = R_dome * math.sqrt(max(0.01, 1.0 - (y_mid / H_dome) ** 2))
    r_hi = R_dome * math.cos(math.radians(46.0))
    y_hi = H_dome * math.sin(math.radians(46.0))
    for k in range(8):
        a0 = math.radians(k * 45.0)
        a1 = math.radians((k + 1) * 45.0)
        pg.add(mf.beam((r_mid * math.cos(a0), y_mid, r_mid * math.sin(a0)),
                       (r_mid * math.cos(a1), y_mid, r_mid * math.sin(a1)), w=0.58, h=0.62),
               M["bronze"], collide="box", shadows=True)
        # Only bridge between adjacent ribs that BOTH reach phi >= 48 (all ribs reach 48, skip 2 & 5 for broken roof!)
        if k in (0, 3, 6, 7):
            pg.add(mf.beam((r_hi * math.cos(a0), y_hi, r_hi * math.sin(a0)),
                           (r_hi * math.cos(a1), y_hi, r_hi * math.sin(a1)), w=0.42, h=0.42),
                   M["bronze"], collide="box", shadows=True)
        if k in (0, 1, 6, 7):
            am = 0.5 * (a0 + a1)
            rm = r_mid - 2.4
            pg.add(mf.box(4.2, 0.48, 12.2).rotate(y=-math.degrees(am)).move(rm * math.cos(am), 6.20, rm * math.sin(am)),
                   M["stone"], collide="box", shadows=True)
            ri = r_mid - 4.3
            pg.add(vgrad(mf.box(0.45, 1.32, 9.4).rotate(y=-math.degrees(am)).move(ri * math.cos(am), 6.64, ri * math.sin(am))),
                   M["trim"], collide="box", shadows=False)
        # Framed glass curtain bays seated cleanly from y=0.0 up to y_mid=6.8 (zero floating mullions!)
        if k in (0, 2, 5, 7):
            am = 0.5 * (a0 + a1)
            rg = r_mid * math.cos(math.radians(22.5))
            pg.add(mf.box(0.30, 6.8, 11.4).rotate(y=-math.degrees(am)).move(rg * math.cos(am), 0.0, rg * math.sin(am)),
                   M["glass"], collide="box", shadows=False)
            for frac in (-0.33, 0.0, 0.33):
                m_ang = a0 + (a1 - a0) * (0.5 + frac)
                pg.add(mf.box(0.38, 6.9, 0.24).rotate(y=-math.degrees(m_ang)).move(rg * math.cos(m_ang), 0.0, rg * math.sin(m_ang)),
                       M["bronze"], collide="box", shadows=True)

    # Intact and broken panes alternate above the walking ring. In section
    # each pane follows the two brass ribs and folds out into a shallow kite.
    for k in (0,2,3,5,7):
        a,b = math.radians(k*45), math.radians((k+1)*45)
        def shell(angle,elevation):
            v=math.radians(elevation)
            return (R_dome*math.cos(v)*math.cos(angle),H_dome*math.sin(v),R_dome*math.cos(v)*math.sin(angle))
        lo,hi = shell(a,20),shell(b,20)
        peak = shell(a if k%2 else b,46)
        fold = shell((a+b)*.5,38 if k in (2,5) else 44)
        pane = mf.Mesh(P=[lo,hi,fold,peak],I=[(0,2,1),(0,3,2)]).double_sided()
        pg.add(pane,M["lens"],collide="mesh",shadows=False)
        pg.add(mf.beam(lo,fold,w=.23,h=.25),M["verdigris"],collide="mesh",shadows=False)
        pg.add(mf.beam(fold,hi,w=.23,h=.25),M["verdigris"],collide="mesh",shadows=False)
    for r,w in [(11.9,.28),(12.65,.12),(7.1,.35)]:
        pg.add(mf.ring(r,r-w,48).move(0,.085,0),M["verdigris"],collide=None,shadows=False)
    # Central Amethyst Crystal Spire + 3 bolted bronze halo struts
    pg.add(vgrad(mf.cylinder(6.4, 1.45, seg=8).move(0, 0, 0)), M["stone_dark"], collide="mesh", shadows=True)
    pg.add(mf.cylinder(5.8, 0.16, seg=8).move(0, 1.38, 0), M["trim"], collide="mesh", shadows=False)
    pg.add(make_crystal(height=13.5, seed=101, count=8, radius=1.15).move(0, 1.25, 0), M["cryst_v"], collide="mesh", shadows=False)
    pg.add(mf.torus(R=4.8, r=0.24, seg=24, side=6).rotate(x=16).move(0, 6.0, 0), M["bronze"], collide="mesh", shadows=True)
    for k in range(3):
        a = math.radians(k * 120.0 + 30.0)
        ca, sa = math.cos(a), math.sin(a)
        ry_ring = 6.0 + 4.8 * sa * math.sin(math.radians(16.0))
        rz_ring = 4.8 * sa * math.cos(math.radians(16.0))
        pg.add(mf.beam((5.4 * ca, 1.35, 5.4 * sa), (4.8 * ca, ry_ring, rz_ring), w=0.24, h=0.24),
               M["bronze"], collide="box", shadows=True)
    pg.light((0, 7.0, 0), "#c854ff", intensity=11.0, range=26.0)

    for cx, cz, ch, cmat, seed in [
        (-10.0, -7.5, 5.2, M["cryst_a"], 102),
        (-10.5,  8.0, 5.8, M["cryst_v"], 103),
        ( 3.8, -14.3, 4.6, M["cryst_a"], 104),
        ( 3.8,  14.3, 5.4, M["cryst_v"], 105),
        (-15.5, 0.0,  3.8, M["cryst_a"], 106),
    ]:
        pg.add(mf.cylinder(1.75, 0.55, seg=6).move(cx, 0, cz), M["stone_dark"], collide="mesh", shadows=True)
        pg.add(make_crystal(height=ch, seed=seed, count=5, radius=0.62).move(cx, 0.25, cz), cmat, collide="mesh", shadows=False)

    for pz in (-11.5, 11.5):
        add_capped_wall(pg, 0.78, 1.38, 6.2, (-20.5, 0.0, pz), M, embed=0.10)
    add_capped_wall(pg, 1.0, 2.6, 8.0, (18.0, 3.15, -17.0), M, embed=0.10)
    add_capped_wall(pg, 1.0, 2.6, 8.0, (18.0, 3.15, 17.0), M, embed=0.10)

    add_capped_wall(pg, 6.8, 3.2, 0.82, (23.0, 3.18, 11.8), M, embed=0.18, cap_mat="bronze")
    # Separate cache sites on the conservatory floor, terrace and upper balcony.
    for lx, ly, lz in [
        (-8.8, 0.05, 0.0), (0.0, 0.05, -12.5), (0.0, 0.05, 12.5),
        (20.5, 3.22, -6.0), (20.8, 3.22, 0.1), (14.25, 6.78, 5.65),
        (-12.5, 0.05, -4.5), (-12.5, 0.05, 4.5),
    ]:
        pg.loot((lx, ly, lz))


# ---------------------------------------------------------------------------
# 4 Quadrant Outposts at (+/-86, +/-86)
# ---------------------------------------------------------------------------
def build_quadrants(s, t, M, fp):
    # --- 5. NW (-86, +86): THE BROKEN AQUEDUCT + LAYERED BRINE CASCADE ---
    fp.reserve(-86, 86, 28.0)
    aq = s.group((-86.0, 0.0, 86.0), yaw=-45)
    for pz in [-20.0, -6.0, 8.0, 22.0]:
        aq.add(vgrad(mf.box(5.0, 2.9, 4.4).move(0, -1.12, pz)), M["stone_dark"], collide="box", shadows=True)
        aq.add(vgrad(mf.box(4.4, 12.0, 3.8).move(0, 1.50, pz)), M["stone"], collide="box", shadows=True)
        for ry in (3.6, 7.4, 11.2):
            aq.add(mf.box(4.85, 0.36, 4.25).move(0, ry, pz), M["trim"], collide="box", shadows=False)

    for z0, z1 in [(-21.8, -4.2), (6.2, 23.8)]:
        zc = 0.5 * (z0 + z1)
        zl = z1 - z0
        aq.add(vgrad(mf.arch_gate(width=12.6, height=13.4, thickness=1.9, depth=3.5,
                                  opening_w=8.6, opening_h=9.6, seg=14).rotate(y=90).move(0, 0.0, zc)),
               M["stone"], collide="mesh", shadows=True)
        p_a = aq.point((-6.0, 0.0, zc))
        p_b = aq.point((6.0, 0.0, zc))
        aq.route((-6.0, max(col_height_at(t, p_a[0], p_a[2], lod=2), -1.0), zc),
                 (6.0, max(col_height_at(t, p_b[0], p_b[2], lod=2), -1.0), zc), width=2.8)
        aq.add(mf.box(5.0, 0.34, zl + 0.3).move(0, 13.44, zc), M["trim"], collide="box", shadows=False)
        aq.add(mf.box(4.4, 0.72, zl).move(0, 13.78, zc), M["concrete"], collide="box", shadows=False)
        for sx in (-1.95, 1.95):
            add_capped_wall(aq, 0.52, 1.32, zl, (sx, 14.50, zc), M, cap_mat="bronze", embed=0.08, shadows=True)
        aq.add(mf.box(2.7, 0.08, zl - 0.8).move(0, 14.48, zc), M["brine_trough"], collide=None, shadows=False)

    # The remains of the broken centre pier support the cascade shelf.
    aq.add(vgrad(mf.cylinder(1.55, 7.6, seg=7, r_top=1.25).move(0.4,-1.32,1.0)), M["stone"], collide="mesh", shadows=True)
    # Sculpted Layered Brine Waterfall Cascade
    aq.add(vgrad(mf.box(4.2, 1.4, 3.6).rotate(y=14, z=-8).move(0.4, 5.8, 1.0)), M["stone_dark"], collide="box", shadows=True)
    aq.add(mf.box(2.8, 0.14, 2.4).rotate(y=14, z=-8).move(0.4, 7.12, 1.0), M["brine_trough"], collide=None, shadows=False)
    for fz, dir_z in [(-4.1, 1.0), (6.1, -1.0)]:
        for ox, w_s in [(-0.55, 0.55), (0.50, 0.45)]:
            upper_pts = [
                (ox, 14.50, fz),
                (ox * 1.1, 12.8, fz + dir_z * 1.4),
                (ox * 1.2, 9.6, fz + dir_z * 2.8),
                (ox * 1.3, 6.8, fz + dir_z * 4.0),
            ]
            aq.add(mf.ribbon(upper_pts, width=w_s, thickness=0.05).double_sided(), M["cryst_a"], collide=None, shadows=False, float_ok=True)
            lower_pts = [
                (ox * 1.3, 6.9, fz + dir_z * 4.1),
                (ox * 1.6, 4.2, fz + dir_z * 4.6),
                (ox * 1.9, -1.0, fz + dir_z * 4.9),
            ]
            aq.add(mf.ribbon(lower_pts, width=w_s * 1.25, thickness=0.05).double_sided(), M["cyan"], collide=None, shadows=False, float_ok=True)
    aq.add(mf.ring(4.2, 2.8, seg=14).move(0, -0.94, 1.0), M["stone_dark"], collide=None, shadows=True)
    aq.add(mf.disc(3.0, seg=14).move(0, -0.90, 1.0), M["brine_trough"], collide=None, shadows=False)
    aq.add(make_crystal(height=2.8, seed=341, count=4, radius=0.45).move(-2.8, -1.0, 2.6), M["cryst_a"], collide="bbox", shadows=False)
    aq.add(make_crystal(height=2.4, seed=342, count=3, radius=0.40).move(2.9, -1.0, -0.6), M["cryst_a"], collide="bbox", shadows=False)

    for fx, fz, fyaw in [(-4.8, 0.5, 18), (4.6, 2.0, -32), (-1.5, -2.5, 55)]:
        aq.add(vgrad(mf.box(3.8, 1.38, 2.2).rotate(y=fyaw).move(fx, -1.05, fz)), M["stone"], collide="box", shadows=True)
    aq.light((0, 16.4, -13.0), "#7ceef2", intensity=4.2, range=16.0)
    aq.light((0, 16.4, 15.0), "#7ceef2", intensity=4.2, range=16.0)
    aq.light((0, 4.8, 1.0), "#22e8e4", intensity=8.0, range=20.0)
    aq.loot((0, 14.60, -13.0))
    aq.loot((0, 14.60, 15.0))
    p_ap = aq.point((-5.0, 0.0, -13.0))
    s.loot((p_ap[0], max(col_height_at(t, p_ap[0], p_ap[2], lod=2), -1.0) + 0.08, p_ap[2]))

    # --- 6. SE (+86, -86): THE LEANING MIRROR-TOWER ---
    fp.reserve(86, -86, 22.0)
    mt_y = col_height_at(t, 86, -86, lod=2) + 0.35
    mt_base = s.group((86.0, mt_y, -86.0), yaw=135)
    mt_base.add(mf.cylinder(15.0, 1.20, seg=8).move(0, -1.20, 0), M["path"], collide="mesh", shadows=False)
    for k in range(8):
        if k in (0, 4):
            continue
        ang = k * 45.0
        rad = math.radians(ang)
        add_capped_wall(mt_base, 0.78, 1.38, 6.8, (13.6 * math.cos(rad), 0.0, 13.6 * math.sin(rad)), M, yaw=-ang, embed=0.45)
    # Upright shattered bronze lens arch seated cleanly on TWIN masonry plinths (0 floating!)
    rg_arc = mt_base.group((-9.5, 0.0, 8.5), yaw=35)
    for sx in (-3.2, 3.2):
        rg_arc.add(vgrad(mf.box(1.8, 1.2, 1.8).move(sx, -0.2, 0)), M["stone_dark"], collide="box", shadows=True)
    rg_arc.add(upright_arch_tube(R=3.2, r=0.28, a0_deg=0.0, a1_deg=180.0, seg=18, side=6).move(0, 0.85, 0),
               M["bronze"], collide="mesh", shadows=True)

    mt = mt_base.group((0, -0.6, 0), pitch=10)
    mt.add(vgrad(mf.cylinder(5.6, 3.0, seg=8).move(0, -0.2, 0)), M["stone_dark"], collide="mesh", shadows=True)
    r_bot, r_top, y_bot, y_top = 5.2, 4.1, 2.2, 20.2
    mt.add(vgrad(mf.cylinder(r_bot, y_top - y_bot, seg=8, r_top=r_top).move(0, y_bot, 0)), M["stone"], collide="mesh", shadows=True)
    for a in (22.5, 202.5):
        ar = math.radians(a)
        ca, sa = math.cos(ar), math.sin(ar)
        y0s, y1s = 4.0, 18.8
        rb = (r_bot + (r_top - r_bot) * ((y0s - y_bot) / (y_top - y_bot))) * 0.9239 + 0.05
        rt = (r_bot + (r_top - r_bot) * ((y1s - y_bot) / (y_top - y_bot))) * 0.9239 + 0.05
        mt.add(mf.beam((rb * ca, y0s, rb * sa), (rt * ca, y1s, rt * sa), w=0.34, h=0.20), M["cyan"], collide=None, shadows=False)
        mt.add(mf.box(0.85, 0.45, 0.70).rotate(y=-a).move(rb * ca, y0s - 0.1, rb * sa), M["bronze"], collide="box", shadows=True)
        mt.add(mf.box(0.85, 0.45, 0.70).rotate(y=-a).move(rt * ca, y1s - 0.1, rt * sa), M["bronze"], collide="box", shadows=True)
    for step in range(11):
        ang = step * 48.0
        rad = math.radians(ang)
        yy = 2.4 + step * 1.60
        r_shaft = r_bot + (r_top - r_bot) * ((yy - y_bot) / (y_top - y_bot))
        rr = r_shaft * 0.92 + 0.45
        mt.add(mf.box(2.4, 0.46, 2.7).rotate(y=-ang).move(rr * math.cos(rad), yy, rr * math.sin(rad)),
               M["bronze"], collide="box", shadows=True)
    mt.add(mf.cylinder(6.0, 0.60, seg=8).move(0, 20.0, 0), M["concrete"], collide="mesh", shadows=False)
    for k in range(8):
        if k in (0, 4):
            continue
        ang = k * 45.0
        rad = math.radians(ang)
        mt.add(mf.box(0.45, 1.36, 3.8).rotate(y=-ang).move(5.4 * math.cos(rad), 20.55, 5.4 * math.sin(rad)),
               M["bronze"], collide="box", shadows=True)
    for sx in (-2.2, 2.2):
        mt.add(mf.beam((sx, 20.5, 1.2), (sx * 0.9, 23.6, 1.5), w=0.42, h=0.42), M["bronze"], collide="box", shadows=True)
    dg = mt.group((0, 24.0, 1.6), pitch=55)
    dg.add(mf.torus(R=4.5, r=0.34, seg=22, side=8), M["bronze"], collide="mesh", shadows=True)
    dg.add(mf.torus(R=2.4, r=0.18, seg=18, side=6).move(0, -0.45, 0), M["iron"], collide="mesh", shadows=True)
    for k in range(6):
        a = math.radians(k * 60.0)
        dg.add(mf.beam((0, -0.7, 0), (4.5 * math.cos(a), 0.0, 4.5 * math.sin(a)), w=0.22, h=0.22), M["bronze"], collide="box", shadows=True)
        dg.add(mf.beam((4.5 * math.cos(a), 0.0, 4.5 * math.sin(a)), (0, 2.2, 0), w=0.14, h=0.14), M["iron"], collide="box", shadows=True)
    dg.add(mf.icosphere(0.80, subdiv=1).flat().move(0, 2.2, 0), M["amber"], collide="mesh", shadows=False)
    mt.light((0, 24.0, 2.0), "#ff9430", intensity=8.5, range=22.0)

    # Top loot moved slightly clear of tilted dish yoke (-3.0) + base loot cleanly above flat deck!
    mt.loot((0.0, 20.92, -1.2))
    mt_base.loot((9.2, 0.08, 0.0))
    mt_base.loot((-9.2, 0.08, 0.0))

    # --- 7. NE (+86, +86): THE TIDE PIER & LANTERN CRANE (Deck raised to y=3.0 -> well above shore!) ---
    fp.reserve(86, 86, 24.0)
    cp = s.group((86.0, 0.0, 86.0), yaw=-135)
    cp.add(mf.slab(12.0, 26.0, 0.58).move(0, 3.0, 0), M["wood"], collide="box", shadows=True)
    for sx in (-5.9, 5.9):
        cp.add(mf.box(0.30, 0.36, 26.0).move(sx, 2.84, 0), M["iron"], collide="box", shadows=True)
        for pz in (-9.5, 0.0, 9.5):
            cp.add(mf.cylinder(0.28, 0.88, seg=8).move(sx * 0.9, 2.98, pz), M["iron"], collide="box", shadows=True)
    for px in (-4.8, 4.8):
        for pz in (-10.5, -3.5, 3.5, 10.5):
            cp.add(vgrad(mf.cylinder(0.68, 4.10, seg=8).move(px, -1.12, pz)), M["stone_dark"], collide="mesh", shadows=True)
    # Smooth shore stair meeting pier at z=-13.0 (length 6.4 -> center z=-16.1, -19.3..-12.9)
    p_st = cp.point((0.0, 0.0, -19.5))
    sh_y = col_height_at(t, p_st[0], p_st[2], lod=2)
    st_base = min(sh_y - 0.08, 2.2)
    stair_flight(cp, 5.6, 3.0 - st_base, 6.4, 18, (0, st_base, -16.1), 0, M["wood"])
    cp.route((0, sh_y, -20.0), (0, 3.05, -10.5), width=3.8)
    # Warm entry lantern lighting the timber pier deck & stairs
    cp.add(mf.box(0.7, 0.7, 0.7).move(4.6, 2.98, -11.5), M["stone_dark"], collide="box", shadows=True)
    cp.add(mf.cylinder(0.16, 3.2, seg=8).move(4.6, 3.6, -11.5), M["iron"], collide="box", shadows=True)
    cp.add(mf.box(0.48, 0.72, 0.48).move(4.6, 6.6, -11.5), M["amber"], collide=None, shadows=False)
    cp.light((3.2, 6.4, -10.5), "#ffaa44", intensity=8.5, range=18.0)

    cp.add(vgrad(mf.box(3.8, 2.6, 3.8).move(0, 2.98, -3.2)), M["stone_dark"], collide="box", shadows=True)
    cp.add(mf.scaffold(3.0, 14.5, 3.0, levels=4).move(0, 5.5, -3.2), M["iron"], collide="mesh", shadows=True)
    cp.add(mf.box(3.6, 2.5, 4.4).move(0, 16.1, -3.4), M["bronze"], collide="box", shadows=True)
    cp.add(mf.beam((0, 17.2, -9.2), (0, 19.4, 13.8), w=1.45, h=1.15), M["iron"], collide="box", shadows=True)
    cp.add(mf.beam((0, 21.1, -3.2), (0, 19.4, 13.5), w=0.22, h=0.22), M["iron"], collide="box", shadows=True)
    cp.add(mf.beam((0, 21.1, -3.2), (0, 17.4, -8.8), w=0.22, h=0.22), M["iron"], collide="box", shadows=True)
    cp.add(mf.box(2.6, 2.2, 2.6).move(0, 15.1, -8.8), M["concrete"], collide="box", shadows=False)
    for sx in (-0.48, 0.48):
        cp.add(mf.beam((sx, 19.0, 11.2), (sx, 11.0, 11.2), w=0.14, h=0.14), M["iron"], collide="box", shadows=True)
    cp.add(mf.box(2.8, 2.3, 2.8).move(0, 8.8, 11.2), M["bronze"], collide="box", shadows=True, float_ok=True)
    cp.add(mf.box(2.92, 0.46, 2.92).move(0, 9.7, 11.2), M["cyan"], collide=None, shadows=False, float_ok=True)
    cp.light((0, 9.4, 11.2), "#22e8e4", intensity=8.5, range=22.0)
    for cx, cz, cw, ch, cd, cyaw in [
        (-3.6, 5.8, 2.3, 1.38, 1.9, 12), (3.5, 2.2, 2.2, 1.38, 2.2, -18),
        (3.5, 9.2, 2.1, 1.42, 1.6, 30), (-3.8, -7.8, 2.5, 1.38, 1.7, 5),
    ]:
        cp.add(mf.box(cw, ch, cd).rotate(y=cyaw).move(cx, 2.98, cz), M["verdigris"], collide="box", shadows=True)
        cp.add(mf.box(cw + 0.08, 0.14, cd + 0.08).rotate(y=cyaw).move(cx, 2.98 + ch * 0.5, cz), M["iron"], collide=None, shadows=True)
    cp.loot((0.0, 3.06, 3.2))
    cp.loot((0.0, 3.06, -9.5))
    cp.loot((-1.8, 3.06, 11.2))

    # --- 8. SW (-86, -86): THE SALT-TERRACE CISTERNS ---
    fp.reserve(-86, -86, 26.0)
    sc = s.group((-86.0, 0.5, -86.0), yaw=45)
    tiers = [
        (0.0, 0.0, 17.0, 2.4, M["concrete"]),
        (-6.8, -5.8, 12.0, 5.2, M["stone"]),
        (-11.5, -10.5, 7.2, 8.2, M["concrete"]),
    ]
    for tx, tz, tr, th, tmat in tiers:
        sc.add(vgrad(mf.cylinder(tr, th, seg=16).move(tx, -0.8, tz)), tmat, collide="mesh", shadows=(tmat is M["stone"]))
        sc.add(mf.ring(tr + 0.15, tr - 0.55, 16).move(tx, th - 0.78, tz), M["trim"], collide=None, shadows=False)
        sc.add(mf.cylinder(tr * 0.55, 0.14, seg=16).move(tx, th - 0.76, tz), M["brine_trough"], collide=None, shadows=False)
        for k in range(6):
            if k in (0, 3):
                continue
            ang = k * 60.0 + 15.0
            rad = math.radians(ang)
            seg_l = tr * 0.65
            add_capped_wall(
                sc, 0.56, 1.32, seg_l,
                (tx + (tr - 0.52) * math.cos(rad), th - 0.80, tz + (tr - 0.52) * math.sin(rad)),
                M, yaw=-ang, embed=0.10, shadows=True,
            )
    for p0, p1 in [((-6.2, 7.3, -6.2), (-2.6, 4.4, -2.6)), ((2.0, 4.4, 1.2), (5.6, 1.6, 4.0))]:
        sc.add(mf.beam(p0, p1, w=1.4, h=0.35), M["stone_dark"], collide="box", shadows=True)
        sc.add(mf.beam((p0[0], p0[1] + 0.16, p0[2]), (p1[0], p1[1] + 0.16, p1[2]), w=0.85, h=0.10),
               M["cryst_a"], collide=None, shadows=False)
    sc.add(vgrad(mf.arch_gate(7.8, 8.6, thickness=1.4, depth=2.2, opening_w=4.6, opening_h=5.4).move(-11.5, 7.35, -10.5)),
           M["stone"], collide="mesh", shadows=True)
    sc.add(mf.box(8.4, 0.42, 2.5).move(-11.5, 15.90, -10.5), M["bronze"], collide="box", shadows=True)
    sc.add(mf.box(1.1, 0.45, 2.3).move(-11.5, 15.2, -10.5), M["cyan"], collide=None, shadows=False)
    sc.light((-11.5, 12.2, -10.5), "#22e8e4", intensity=8.0, range=22.0)

    # Deeply grounded forecourt pad (extends down -1.6 m so zero floating over slope!)
    sc.add(mf.box(16.0, 1.80, 10.0).move(18.5, -1.55, 14.0), M["path"], collide="box", shadows=False)
    add_capped_wall(sc, 6.2, 1.36, 0.72, (23.0, 0.25, 17.5), M, yaw=-25, embed=0.55)

    sc.loot((9.8, 1.68, 4.5))
    sc.loot((-1.8, 4.48, -1.8))
    sc.loot((-11.5, 7.48, -6.2))


# ---------------------------------------------------------------------------
# 4 UNIQUE NAMED OUTER CORNER COMPOUNDS (With Integrated Clean Corner FFA Spawns!)
# ---------------------------------------------------------------------------
def build_corner_compounds(s, t, M, fp):
    # 1. NW Corner (-138, +136): AQUEDUCT INTAKE SLUICEHOUSE
    fp.reserve(-138, 136, 24.0)
    y_nw = col_height_at(t, -138, 136, lod=2)
    nw = s.group((-138.0, y_nw, 136.0), yaw=135)
    nw.add(mf.slab(28.0, 24.0, 2.2).move(0, 0.4, 0), M["concrete"], collide="box", shadows=False)
    nw.add(mf.box(18.0, 0.05, 14.0).move(0, 0.41, 2.0), M["path"], collide=None, shadows=False)
    nw.add(mf.box(10.0, 0.12, 6.0).move(0, 0.42, -5.0), M["brine_trough"], collide=None, shadows=False)
    nw.add(vgrad(mf.box(12.0, 5.2, 4.2).move(0, 0.4, -9.2)), M["stone"], collide="box", shadows=True)
    nw.add(mf.box(12.6, 0.42, 4.6).move(0, 5.58, -9.2), M["bronze"], collide="box", shadows=True)
    for sx in (-3.2, 3.2):
        nw.add(mf.torus(R=1.15, r=0.14, seg=14, side=6).rotate(x=90).move(sx, 3.2, -7.0), M["iron"], collide="mesh", shadows=True)
        nw.add(mf.cylinder(0.20, 1.0, seg=8).rotate(x=90).move(sx, 3.2, -7.5), M["iron"], collide="box", shadows=True)
    add_capped_wall(nw, 8.2, 1.38, 0.85, (-10.5, 0.4, 6.0), M, yaw=22, embed=0.35)
    add_capped_wall(nw, 8.2, 1.38, 0.85, (10.5, 0.4, 6.0), M, yaw=-22, embed=0.35)
    add_capped_wall(nw, 6.8, 2.8, 0.90, (-12.5, 0.4, -2.5), M, yaw=85, embed=0.35)
    nw.add(vgrad(mf.stairs(3.8, 5.2, 8.2, steps=22).rotate(y=90).move(9.8, 0.4, -6.5)), M["stone"], collide="mesh", shadows=True)
    nw.add(mf.box(0.40, 3.6, 0.20).move(0, 1.6, -7.05), M["amber"], collide=None, shadows=False)
    nw.light((0, 5.2, -4.5), "#ff9430", intensity=7.5, range=20.0)
    nw.loot((-5.5, 0.46, 3.5))
    nw.loot((0.0, 6.05, -9.2))
    # Clean corner FFA spawn directly on deck looking cleanly south-east toward arena!
    nw.spawn((0.0, 0.48, 3.5), yaw=0.0)

    # 2. NE Corner (+138, +136): MOON-TIDE LIGHTHOUSE & DRY-QUAY
    fp.reserve(138, 136, 24.0)
    y_ne = col_height_at(t, 138, 136, lod=2)
    ne = s.group((138.0, y_ne, 136.0), yaw=225)
    ne.add(mf.slab(26.0, 26.0, 2.2).move(0, 0.4, 0), M["concrete"], collide="box", shadows=False)
    ne.add(mf.box(16.0, 0.05, 16.0).move(2.0, 0.41, 2.0), M["path"], collide=None, shadows=False)
    ne.add(vgrad(mf.cylinder(4.2, 2.4, seg=12).move(-6.0, 0.3, -6.0)), M["stone_dark"], collide="mesh", shadows=True)
    ne.add(vgrad(mf.cylinder(3.6, 11.2, seg=12, r_top=2.9).move(-6.0, 2.5, -6.0)), M["stone"], collide="mesh", shadows=True)
    for ry, rr in [(5.5, 3.65), (9.0, 3.40), (12.5, 3.15)]:
        ne.add(mf.torus(R=rr, r=0.22, seg=14, side=6).move(-6.0, ry, -6.0), M["bronze"], collide="mesh", shadows=True)
    ne.add(mf.cylinder(3.9, 0.55, seg=12).move(-6.0, 13.5, -6.0), M["bronze"], collide="mesh", shadows=True)
    ne.add(mf.cylinder(1.5, 2.2, seg=10).move(-6.0, 14.0, -6.0), M["cyan"], collide=None, shadows=False)
    ne.add(mf.cone(2.6, 2.4, seg=10).move(-6.0, 16.2, -6.0), M["verdigris"], collide="mesh", shadows=True)
    ne.light((-6.0, 15.2, -6.0), "#22e8e4", intensity=8.5, range=24.0)
    for cx, cz, cw, ch, cd, cyaw in [(6.5, -4.5, 3.2, 1.38, 2.2, 15), (7.5, 4.5, 2.6, 2.5, 2.4, -20), (-3.5, 8.2, 3.4, 1.38, 2.0, 5)]:
        ne.add(mf.box(cw, ch, cd).rotate(y=cyaw).move(cx, 0.4, cz), M["verdigris"], collide="box", shadows=True)
    add_capped_wall(ne, 9.0, 1.38, 0.80, (4.0, 0.4, 11.0), M, yaw=-10, embed=0.35)
    add_capped_wall(ne, 8.0, 1.38, 0.80, (11.5, 0.4, 2.0), M, yaw=80, embed=0.35)
    ne.loot((3.5, 0.46, -1.5))
    ne.loot((-6.75, 0.46, 1.0))
    ne.spawn((1.0, 0.48, 3.0), yaw=0.0)

    # 3. SE Corner (+138, -136): SHATTERED LENS QUARRY
    fp.reserve(138, -136, 24.0)
    y_se = col_height_at(t, 138, -136, lod=2)
    se = s.group((138.0, y_se, -136.0), yaw=315)
    se.add(mf.slab(28.0, 26.0, 2.2).move(0, 0.4, 0), M["stone_dark"], collide="box", shadows=True)
    se.add(vgrad(mf.box(24.0, 3.0, 8.5).move(0, 0.4, -8.5)), M["stone"], collide="box", shadows=True)
    se.add(vgrad(mf.stairs(4.0, 3.0, 5.5, steps=13).rotate(y=180).move(-7.5, 0.4, -1.5)), M["stone"], collide="mesh", shadows=True)
    se.add(mf.box(6.5, 1.2, 3.6).move(4.5, 0.4, 1.0), M["wood"], collide="box", shadows=True)
    se.add(mf.cylinder(4.0, 0.85, seg=22).rotate(x=32, y=15).move(4.5, 2.7, 1.0), M["bronze"], collide="mesh", shadows=True)
    se.add(make_crystal(height=6.8, seed=361, count=6, radius=0.80).move(-7.8, 0.4, 5.5), M["cryst_v"], collide="mesh", shadows=False)
    se.light((-7.5, 4.8, 5.0), "#d446ff", intensity=8.5, range=22.0)
    add_capped_wall(se, 7.6, 1.38, 0.80, (9.5, 0.4, 8.5), M, yaw=-28, embed=0.35)
    add_capped_wall(se, 7.2, 1.38, 0.80, (-1.0, 0.4, 10.5), M, yaw=12, embed=0.35)
    se.loot((6.0, 3.48, -8.5))
    se.loot((-3.0, 0.46, 5.5))
    se.spawn((-1.5, 0.48, 3.0), yaw=0.0)

    # 4. SW Corner (-138, -136): BRINE EVAPORATOR MANIFOLD
    fp.reserve(-138, -136, 24.0)
    y_sw = col_height_at(t, -138, -136, lod=2)
    sw = s.group((-138.0, y_sw, -136.0), yaw=45)
    sw.add(mf.slab(28.0, 26.0, 2.2).move(0, 0.4, 0), M["concrete"], collide="box", shadows=False)
    for vx, vz in [(-7.5, -5.5), (6.5, -6.5)]:
        sw.add(vgrad(mf.cylinder(4.8, 5.0, seg=12).move(vx, 0.4, vz)), M["stone"], collide="mesh", shadows=True)
        sw.add(mf.cylinder(5.1, 0.40, seg=12).move(vx, 5.35, vz), M["bronze"], collide="mesh", shadows=True)
        sw.add(mf.cylinder(2.6, 0.16, seg=12).move(vx, 5.72, vz), M["brine_trough"], collide=None, shadows=False)
    for oy in (3.2, 4.4):
        sw.add(mf.beam((-7.5, oy, -5.5), (6.5, oy, -6.5), w=0.45, h=0.45), M["iron"], collide="box", shadows=True)
    sw.add(mf.box(5.6, 1.36, 1.2).move(-5.0, 0.4, 2.5), M["iron"], collide="box", shadows=True)
    sw.add(mf.box(4.6, 0.18, 0.45).move(-5.0, 1.72, 2.5), M["amber"], collide=None, shadows=False)
    add_capped_wall(sw, 8.0, 1.38, 0.80, (-8.5, 0.4, 8.8), M, yaw=20, embed=0.35)
    add_capped_wall(sw, 7.6, 1.38, 0.80, (8.8, 0.4, 7.5), M, yaw=-25, embed=0.35)
    sw.light((0, 4.5, 2.0), "#ff9430", intensity=7.5, range=20.0)
    sw.loot((-7.5, 5.82, -5.5))
    sw.loot((1.5, 0.46, 9.2))
    sw.spawn((1.0, 0.48, 3.0), yaw=0.0)


# ---------------------------------------------------------------------------
# Mid-Ring Relay Compounds, Towpath, SE Shoulder, Dense Cover, Seawalls & Rim
# ---------------------------------------------------------------------------
def build_midring_and_perimeter(s, t, M, fp):
    # Workshop interiors extend the foundry and observatory into their own outskirts.
    # Large openings at either end create a through-route and cross-light the floor.
    workshops = [
        (-63,154,8, "wood","verdigris", "cyan"),
        (62,-153,-20, "stone","bronze", "amber"),
        (-155,48,82, "brick","iron","amber"),
        (150,-48,108, "concrete","verdigris","magenta"),
    ]
    for i,(x,z,yaw,wall,roof,accent) in enumerate(workshops):
        g=s.group((x,4.45,z),yaw=yaw)
        w,d=11.4,23+i*1.2
        g.add(mf.slab(w+1.8,d+1.2,2.0),M["concrete"],collide="box",shadows=False)
        for side in (-1,1):
            for end in (-1,1):
                zz=end*d*.31
                g.add(vgrad(mf.box(.95,5.8,d*.37).move(side*w*.5,0,zz)),M[wall],collide="box",shadows=True)
                g.add(mf.box(.22,2.1,.8).move(side*(w*.5+.46),2.5,zz),M[accent],collide=None,shadows=False)
                g.add(mf.box(2.45,5.9,1.05).move(side*(w*.5-.72),0,end*(d*.5-.5)),M["stone_dark"],collide="box",shadows=True)
            g.add(mf.box(1.1,.82,d+.2).move(side*w*.5,5.62,0),M["stone_dark"],collide="box",shadows=True)
            g.add(mf.beam((-w*.5,5.73,side*d*.48),(w*.5,5.73,side*d*.48),w=.6,h=.64),M["bronze"],collide="box",shadows=True)
        g.add(mf.roof_gable(w+.4,d+.3,rise=3.1+i*.50,overhang=.25,t=.34).move(0,5.82,0),M[roof],collide="mesh",shadows=True)
        g.light((0,3.8,0), ["#5fd2e0","#ffb06d","#ff9750","#b997ef"][i], intensity=9, range=16)
        g.loot((0,.08,0))
        g.route((0,.04,-d*.48),(0,.04,d*.48),width=4.0)
        fp.reserve(x,z,16)
    # Four roofed service galleries link the outer terraces. Platforms step with the local
    # ground and leave open aisles beneath; rear walls screen the climb from the basin.
    galleries = [
        ("sluice inspection walk", [(-108,157),(-89,159),(-74,157)], "stone", "bronze"),
        ("lighthouse stores", [(158,108),(160,88),(163,67)], "wood", "verdigris"),
        ("quarry sorting house", [(74,-157),(88,-159),(104,-154)], "stone", "iron"),
        ("evaporator pipe rack", [(-158,-109),(-162,-85),(-161,-60)], "iron", "bronze"),
    ]
    for district, points, deck_material, trim_material in galleries:
        for (ax,az),(bx,bz) in zip(points,points[1:]):
            dx,dz=bx-ax,bz-az
            length=math.hypot(dx,dz)
            yaw=math.degrees(math.atan2(dx,dz))
            mx,mz=(ax+bx)/2,(az+bz)/2
            base=max(col_height_at(t,ax,az),col_height_at(t,bx,bz),col_height_at(t,mx,mz))
            g=s.group((mx,base,mz),yaw=yaw)
            g.add(mf.box(6.2,0.45,length-0.25).move(0,3.8,0), M[deck_material], collide="box",shadows=True)
            for z in (-length*0.38, length*0.38):
                for x in (-2.55,2.55):
                    wx,_,wz=g.point((x,0,z))
                    foot=col_height_at(t,wx,wz)-base-0.65
                    g.add(mf.box(1.1,4.0-foot,1.25).move(x,foot,z), M["stone_dark"],collide="box",shadows=True)
            foot=min(col_height_at(t,ax,az),col_height_at(t,bx,bz))-base-1.0
            g.add(mf.box(0.8,4.0-foot,length*0.56).move(2.65,foot,0), M["stone"],collide="box",shadows=True)
            add_capped_wall(g,0.75,1.3,length*0.65,(-2.72,4.25,0),M,cap_mat=trim_material,embed=0.08)
            fp.reserve(mx,mz,length/2+1.0)

    # --- A. NE RAISED TOWPATH (Sol #1) ---
    tow_pts = [(50, 114), (66, 100), (84, 84), (98, 66), (112, 48)]
    for i in range(len(tow_pts) - 1):
        x0, z0 = tow_pts[i]
        x1, z1 = tow_pts[i + 1]
        mx, mz = 0.5 * (x0 + x1), 0.5 * (z0 + z1)
        if not fp.clear_of(mx, mz, margin=3.0):
            continue
        fp.reserve(mx, mz, 9.5)
        ang = math.degrees(math.atan2(x1 - x0, z1 - z0))
        L = math.hypot(x1 - x0, z1 - z0)
        my = col_height_at(t, mx, mz, lod=2)
        tg = s.group((mx, my, mz), yaw=ang)
        tg.add(mf.box(6.4, 1.0, L * 0.92).move(0, -0.40, 0), M["path"], collide="box", shadows=False)
        side = -2.75 if i % 2 == 0 else 2.75
        add_capped_wall(tg, 0.72, 1.38, L * 0.52, (side, 0.60, 0.0), M, embed=0.25)
        add_capped_wall(tg, 0.72, 1.34, L * 0.34, (-side, 0.60, L * 0.24), M, embed=0.25)

    # --- B. SE STEPPED RETAINING SHOULDER (Sol #1) ---
    for sx, sz, syaw in [(104, -108, -42), (116, -48, -72), (66, -114, -18)]:
        if not fp.clear_of(sx, sz, margin=2.0):
            continue
        fp.reserve(sx, sz, 13.0)
        sy = col_height_at(t, sx, sz, lod=2)
        sh = s.group((sx, sy, sz), yaw=syaw)
        sh.add(mf.box(14.0, 0.80, 9.0).move(0, -0.45, 0), M["path"], collide="box", shadows=False)
        add_capped_wall(sh, 8.6, 3.6, 1.4, (0, 0.35, -1.5), M, embed=0.65)
        add_capped_wall(sh, 5.6, 1.38, 0.80, (-5.2, 0.35, 2.8), M, yaw=25, embed=0.55)
        add_capped_wall(sh, 5.6, 1.38, 0.80, (5.2, 0.35, 2.8), M, yaw=-25, embed=0.55)
        sh.add(mf.box(2.0, 4.6, 2.0).move(-4.6, -0.2, -1.5), M["stone_dark"], collide="box", shadows=True)
        sh.add(mf.box(2.3, 0.35, 2.3).move(-4.6, 4.35, -1.5), M["bronze"], collide="box", shadows=True)

    # --- C. 14 ASYMMETRIC NAMED MID-RING RELAY COMPOUNDS ---
    mid_relays = [
        (-56, 108, -22, "colonnade_broken"),
        (56, -108, 158, "pipe_manifold"),
        (-108, 56, -68, "pipe_manifold"),
        (108, 52, 74, "colonnade_intact"),
        (-108, -56, 68, "terrace_fort"),
        (-56, -108, 22, "colonnade_broken"),
        (36, 86, 20, "sluice_wall"),
        (-36, -86, 20, "sluice_wall"),
        (-36, 86, -20, "terrace_fort"),
        (36, -86, -20, "sluice_wall"),
        (82, 22, 80, "pipe_manifold"),
        (-82, -22, 80, "terrace_fort"),
        (-82, 26, -80, "sluice_wall"),
        (82, -26, -80, "colonnade_broken"),
    ]
    for rx, rz, ryaw, kind in mid_relays:
        if not fp.clear_of(rx, rz, margin=2.0):
            continue
        fp.reserve(rx, rz, 12.0)
        ry = max(col_height_at(t, rx, rz, lod=2), -0.6)
        rg = s.group((rx, ry, rz), yaw=ryaw)
        rg.add(mf.box(14.5, 0.85, 7.5).move(0, -0.65, 0), M["path"], collide="box", shadows=False)

        if kind == "colonnade_intact":
            for px in (-6.0, 0.0, 6.0):
                rg.add(vgrad(mf.box(1.9, 1.1, 1.9).move(px, -0.5, 0)), M["stone_dark"], collide="box", shadows=True)
                rg.add(vgrad(mf.box(1.45, 4.9, 1.45).move(px, 0.35, 0)), M["stone"], collide="box", shadows=True)
                rg.add(mf.box(1.90, 0.30, 1.90).move(px, 5.18, 0), M["bronze"], collide="box", shadows=True)
            rg.add(mf.box(14.4, 0.62, 2.2).move(0, 5.42, 0), M["trim"], collide="box", shadows=False)
            add_capped_wall(rg, 5.4, 1.38, 0.80, (-3.2, 0.18, 2.5), M, embed=0.45)
            add_capped_wall(rg, 5.4, 1.38, 0.80, (3.2, 0.18, -2.5), M, embed=0.45)
        elif kind == "colonnade_broken":
            # Seat lintel solidly onto BOTH pillars (zero floating!)
            for px, ph in [(-5.8, 5.0), (0.0, 5.0), (5.8, 2.4)]:
                rg.add(vgrad(mf.box(1.9, 1.1, 1.9).move(px, -0.5, 0)), M["stone_dark"], collide="box", shadows=True)
                rg.add(vgrad(mf.box(1.45, ph, 1.45).move(px, 0.35, 0)), M["stone"], collide="box", shadows=True)
            rg.add(mf.box(6.5, 0.62, 1.55).move(-2.9, 5.20, 0), M["trim"], collide="box", shadows=False)
            rg.add(mf.cylinder(0.82, 4.2, seg=12).rotate(x=90, y=28).move(3.6, 0.65, 2.4), M["stone_dark"], collide="bbox", shadows=True)
            add_capped_wall(rg, 5.6, 1.38, 0.80, (-4.2, 0.18, -2.2), M, yaw=14, embed=0.45)
        elif kind == "pipe_manifold":
            for px in (-5.5, 0.0, 5.5):
                rg.add(vgrad(mf.box(1.6, 2.8, 2.4).move(px, -0.4, 0)), M["stone_dark"], collide="box", shadows=True)
            for oz in (-0.55, 0.55):
                rg.add(mf.beam((-6.4, 2.55, oz), (6.4, 2.55, oz), w=0.52, h=0.52), M["iron"], collide="box", shadows=True)
            add_capped_wall(rg, 5.0, 1.38, 0.78, (-2.8, 0.18, 2.4), M, embed=0.45)
            add_capped_wall(rg, 4.8, 2.6, 0.85, (4.8, 0.18, -2.2), M, yaw=-25, embed=0.45)
        elif kind == "terrace_fort":
            add_capped_wall(rg, 7.6, 3.2, 1.25, (0, 0.18, 0), M, embed=0.55)
            add_capped_wall(rg, 5.2, 1.38, 0.80, (-5.8, 0.18, 2.4), M, yaw=28, embed=0.45)
            add_capped_wall(rg, 5.2, 1.38, 0.80, (5.8, 0.18, -2.2), M, yaw=28, embed=0.45)
            rg.add(mf.box(2.2, 4.2, 2.2).move(-4.0, -0.3, -0.2), M["stone_dark"], collide="box", shadows=True)
        else:
            add_capped_wall(rg, 6.8, 2.7, 0.95, (-1.8, 0.18, 0), M, embed=0.55)
            add_capped_wall(rg, 5.4, 1.38, 0.80, (4.8, 0.18, 1.6), M, yaw=-24, embed=0.45)
            rg.add(mf.box(2.6, 1.38, 1.8).rotate(y=15).move(-5.2, 0.18, -2.2), M["verdigris"], collide="box", shadows=True)

    # Inner salvage courts: alternating lens racks and stone vaults along the exposed
    # approaches. Oblique openings preserve the view back to the Orrery.
    courts = [
        (31,61,20,"bronze"), (55,20,65,"verdigris"), (31,-61,-25,"stone_dark"),
        (54,-24,-62,"bronze"), (-30,-60,20,"stone_dark"), (-55,-23,73,"iron"),
        (-28,59,-19,"stone_dark"), (-53,23,-63,"iron"),
        (18,111,10,"verdigris"), (-18,-112,-12,"stone_dark"),
        (114,34,62,"bronze"), (-116,-31,68,"iron")
    ]
    for x,z,yaw,material in courts:
        g=s.group((x,0,z), yaw=yaw)
        def floor(lx,lz):
            wx,_,wz=g.point((lx,0,lz))
            return max(-1., col_height_at(t,wx,wz))
        crown=max(floor(0,-8),floor(0,0),floor(0,8))+5.2
        for end in (-1,1):
            zz=end*6.25
            foot=min(floor(0,zz-2.6),floor(0,zz+2.6))-0.55
            g.add(vgrad(mf.box(2.4,crown-foot,5.8).move(0,foot,zz)),M["brick" if x < -48 else "stone"],collide="box",shadows=True)
            g.add(mf.box(3.0,0.42,6.2).move(0,crown-0.24,zz),M[material],collide="box",shadows=True)
        g.add(mf.slab(4.5,18.8,0.48).move(0,crown+0.6,0),M["concrete"],collide="box",shadows=False)
        add_capped_wall(g,0.6,1.3,8.6,(1.88,crown+0.6,1.8),M,embed=0.07)
        fp.reserve(x,z,11)

    # --- D. COVER RIBS & OUTER SIGHTLINE BREAKERS (Brings exposed60 & noCover <= 25% + breaks FFA LOS!) ---
    # Protect the outer spawn approaches with four pairs of retaining walls.
    for x, z, yaw in [(143, 107, 0), (-143, 107, 0), (142.5, 16.0, -30), (153, 57, 5),
                      (108,141,75), (-108,141,-75), (-65,125,-50), (155,50,0), (118,137,80), (139,29,30)]:
        for side in (-1, 1):
            wx, wz = side*x, side*z
            add_capped_wall(s, 11.0, 5.3, 1.15, (wx, col_height_at(t, wx, wz), wz), M, yaw=yaw, embed=1.0)
            fp.reserve(wx, wz, 6.5)

    cover_clusters = [
        # Inner-mid ring (r ~ 50..85 m)
        (26, 62, 24, 2.7), (-26, -62, 24, 2.7), (-26, 62, -24, 2.7), (26, -62, -24, 2.7),
        (60, 26, 72, 2.7), (-60, -26, 72, 2.7), (-60, 26, -72, 2.7), (60, -26, -72, 2.7),
        (30, 32, 42, 1.38), (-30, -32, 42, 1.38), (-30, 32, -42, 1.38), (30, -32, -42, 1.38),
        (18, 102, 10, 2.8), (-18, -102, 10, 2.8), (-18, 102, -10, 2.8), (18, -102, -10, 2.8),
        # Outer ring aprons & spawn-pair LOS breakers (blocks 10<->17, 11<->16, 4<->8, 3<->7, 5<->9, 2<->6, etc.!)
        (108, 140, -18, 3.2), (-108, -140, -18, 3.2), (-108, 140, 18, 3.2), (108, -140, 18, 3.2),
        (140, 106, 72, 3.2), (-140, -106, 72, 3.2), (-140, 106, -72, 3.2), (140, -106, -72, 3.2),
        (152, 58, 10, 3.2), (-152, -58, 10, 3.2), (-152, 58, -10, 3.2), (152, -58, -10, 3.2),
        (78, 134, -18, 2.8), (-78, -134, -18, 2.8), (-78, 134, 18, 2.8), (78, -134, 18, 2.8),
        (134, 78, 72, 2.8), (-134, -78, 72, 2.8), (-134, 78, -72, 2.8), (134, -78, -72, 2.8),
        (148, 36, 82, 2.6), (-148, -36, 82, 2.6), (-148, 36, -82, 2.6), (148, -36, -82, 2.6),
        (48, 152, 8, 2.8), (-48, -152, 8, 2.8), (-48, 152, -8, 2.8), (48, -152, -8, 2.8),
        (96, 156, -22, 2.6), (-96, -156, -22, 2.6), (-96, 156, 22, 2.6), (96, -156, 22, 2.6),
        (156, 96, 68, 2.6), (-156, -96, 68, 2.6), (-156, 96, -68, 2.6), (156, -96, -68, 2.6),
        (160, -44, -84, 2.8), (-160, 44, -84, 2.8), (160, 56, 80, 2.8), (-160, -56, 80, 2.8),
        (164, 118, 55, 2.8), (-164, -118, 55, 2.8), (-164, 118, -55, 2.8), (164, -118, -55, 2.8),
        (118, 164, -35, 2.8), (-118, -164, -35, 2.8), (-118, 164, 35, 2.8), (118, -164, 35, 2.8),
        (68, 166, -6, 2.6), (-68, -166, -6, 2.6), (-68, 166, 6, 2.6), (68, -166, 6, 2.6),
        (166, 68, 84, 2.6), (-166, -68, 84, 2.6), (-166, 68, -84, 2.6), (166, -68, -84, 2.6),
        (162, 10, 86, 2.8), (-162, -10, 86, 2.8), (10, 164, 4, 2.6), (-10, -164, 4, 2.6),
        # Mid-ring L-baffles & high sightline breakers across every quadrant
        (72, 54, -40, 2.6), (-72, -54, -40, 2.6), (-72, 54, 40, 2.6), (72, -54, 40, 2.6),
        (54, 72, -50, 2.6), (-54, -72, -50, 2.6), (-54, 72, 50, 2.6), (54, -72, 50, 2.6),
        (118, 116, -45, 2.8), (-118, -116, -45, 2.8), (-118, 116, 45, 2.8), (118, -116, 45, 2.8),
        (88, 118, -30, 2.6), (-88, -118, -30, 2.6), (-88, 118, 30, 2.6), (88, -118, 30, 2.6),
        (124, 92, 60, 2.6), (-124, -92, 60, 2.6), (-124, 92, -60, 2.6), (124, -92, -60, 2.6),
        (144, 16, 85, 2.7), (-144, -16, 85, 2.7), (144, -30, -82, 2.6), (-144, 30, -82, 2.6),
        (24, 88, 12, 1.38), (-24, -88, 12, 1.38), (-24, 88, -12, 1.38), (24, -88, -12, 1.38),
        (68, 42, -55, 2.6), (-68, -42, -55, 2.6), (-68, 42, 55, 2.6), (68, -42, 55, 2.6),
        # Extra dense quadrant cover islands (breaks remaining open 60m corridors!)
        (44, 126, 20, 2.6), (-44, -126, 20, 2.6), (92, 128, -28, 2.6), (-92, -128, -28, 2.6),
        (-92, 128, 28, 2.6), (92, -128, 28, 2.6), (128, 42, 78, 2.6), (-128, -42, 78, 2.6),
        (-128, 42, -78, 2.6), (128, -42, -78, 2.6), (128, 12, 85, 1.38), (-128, -12, 85, 1.38),
        (36, 146, -12, 2.6), (-36, -146, -12, 2.6), (-36, 146, 12, 2.6), (36, -146, 12, 2.6),
        (146, 148, -45, 2.8), (-146, -148, -45, 2.8), (-146, 148, 45, 2.8), (146, -148, 45, 2.8),
        (166, 154, -45, 2.6), (-166, -154, -45, 2.6), (-166, 154, 45, 2.6), (166, -154, 45, 2.6),
        (42, 42, 45, 1.38), (-42, -42, 45, 1.38), (-42, 42, -45, 1.38), (42, -42, -45, 1.38),
        (98, 16, 80, 2.6), (-98, -16, 80, 2.6), (-98, 16, -80, 2.6), (98, -16, -80, 2.6),
        (16, 118, 8, 1.38), (-16, -118, 8, 1.38), (-16, 118, -8, 1.38), (16, -118, -8, 1.38),
        (68, 92, -32, 2.6), (-68, -92, -32, 2.6), (-68, 92, 32, 2.6), (68, -92, 32, 2.6),
        (92, 68, -58, 2.6), (-92, -68, -58, 2.6), (-92, 68, 58, 2.6), (92, -68, 58, 2.6),
        (140, 122, -45, 2.6), (-140, -122, -45, 2.6), (-140, 122, 45, 2.6), (140, -122, 45, 2.6),
        (122, 140, -45, 2.6), (-122, -140, -45, 2.6), (-122, 140, 45, 2.6), (122, -140, 45, 2.6),
    ]
    for cx, cz, cyaw, ch in cover_clusters:
        if not fp.clear_of(cx, cz, margin=1.5):
            continue
        fp.reserve(cx, cz, 5.2)
        cy = max(col_height_at(t, cx, cz, lod=2), -0.6)
        cg = s.group((cx, cy, cz), yaw=cyaw)
        # Single L-cover cluster with raised slate pad + 1.38 m return wing (lean boxes: 2 colliders per L!)
        cg.add(mf.box(8.0, 0.55, 4.6).move(0, -0.40, 0.6), M["path"], collide="box", shadows=False)
        surface = "brick" if cx < -62 and abs(cz)<64 else "stone_dark"
        coping = "verdigris" if cx>62 and abs(cz)<85 else "stone"
        add_capped_wall(cg, 6.8, ch, 0.90, (0.0, 0.15, 0.0), M, embed=0.65,wall_mat=surface,cap_mat=coping)
        add_capped_wall(cg, 0.85, 1.36, 3.8, (-3.4, 0.15, 1.9), M, embed=0.68)

    # --- E. PAVED SLATE RING ROAD & RADIAL PATH SLABS (C2 ground richness!) ---
    ring_path_pts = [
        (0, 108), (34, 107), (68, 98), (96, 80), (114, 52), (118, 22),
        (114, -22), (104, -56), (86, -86), (56, -104), (24, -108),
        (-24, -108), (-56, -104), (-86, -86), (-104, -56), (-114, -22),
        (-118, 22), (-114, 52), (-96, 80), (-68, 98), (-34, 107), (0, 108),
    ]
    for i in range(len(ring_path_pts) - 1):
        x0, z0 = ring_path_pts[i]
        x1, z1 = ring_path_pts[i + 1]
        for frac in (0.30, 0.70):
            px = x0 + (x1 - x0) * frac
            pz = z0 + (z1 - z0) * frac
            if not fp.clear_of(px, pz, margin=-2.5):
                continue
            py = col_height_at(t, px, pz, lod=2)
            if py < 0.2:
                continue
            ang = math.degrees(math.atan2(x1 - x0, z1 - z0))
            s.add(mf.box(4.8, 0.55, 7.6).rotate(y=ang).move(px, py - 0.42, pz),
                  M["path"], collide="box", shadows=False)
            for sx in (-2.55, 2.55):
                kx = px + sx * math.cos(math.radians(ang))
                kz = pz - sx * math.sin(math.radians(ang))
                s.add(mf.box(0.32, 0.60, 7.2).rotate(y=ang).move(kx, py - 0.40, kz),
                      M["trim"], collide="box", shadows=False)

    # Ruined meridian screens between the gates and the central well. Each lane has
    # openings at ground level and a climbable high counter-route.
    screens = [(18,73,-10),(-24,88,18),(-17,66,10),
               (-19,-72,-14),(23,-85,17),(17,-65,12),
               (-98,38,-68),(-150,9,80),(108,-36,-68),(146,-8,80)]
    for i,(x,z,yaw) in enumerate(screens):
        g=s.group((x,0,z),yaw=yaw)
        for j,zz in enumerate((-6.5,0,6.5)):
            wx,_,wz=g.point((0,0,zz))
            foot=col_height_at(t,wx,wz)-1.25
            h=6.8+1.6*((i+j)%3)
            g.add(vgrad(mf.box(1.9,h,4.5).move(0,foot,zz)),M["stone_dark"],collide="box",shadows=True)
            g.add(mf.box(2.25,.4,4.8).move(0,foot+h-.13,zz),M["bronze"],collide="box",shadows=True)
        wx,_,wz=g.point((0,0,0))
        fp.reserve(wx,wz,10)
    # --- F. REAL VISIBLE PERIMETER CALDERA SEAWALLS + NON-GRABBABLE RIM LOCK AT +/-177 ---
    # Merge long straight runs (seg_step = 17.7 m -> only 10 wall segments per side instead of 15 -> saves boxes!)
    edge = PLAY_HALF - 0.6
    seg_step = 17.7
    for side in (-1, 1):
        for ix in range(-10, 11):
            run = seg_step if abs(ix)<10 else seg_step*0.5
            cx = ix*seg_step if abs(ix)<10 else math.copysign(PLAY_HALF-run*0.5-1.0, ix)
            cz = side * (PLAY_HALF-2.0)
            cy = max(col_height_at(t, cx, cz, lod=2), 1.5)
            wall_h = 7.4 + 2.5*math.sin(ix*0.8+side)
            s.add(vgrad(mf.box(run - 0.06, wall_h + 9.0, 2.2).move(cx, cy - 9.0, cz)),
                  M["stone_dark"], collide="box", shadows=True)
            s.add(mf.box(run - 0.08, 0.32, 2.5).move(cx, cy + wall_h - 0.06, cz),
                  M["trim"], collide="mesh", shadows=False)
            s.add(vgrad(mf.box(3.4, wall_h + 10.6, 3.6).move(cx, cy - 9.2, cz)),
                  M["stone"], collide="box", shadows=True)
            s.add(mf.box(3.7, 0.38, 3.9).move(cx, cy + wall_h + 1.35, cz),
                  M["stone_dark"], collide="mesh", shadows=True)
        for iz in range(-10, 11):
            run = seg_step if abs(iz)<10 else seg_step*0.5
            cz = iz*seg_step if abs(iz)<10 else math.copysign(PLAY_HALF-run*0.5-3.0, iz)
            cx = side * (PLAY_HALF-2.0)
            cy = max(col_height_at(t, cx, cz, lod=2), 1.5)
            wall_h = 7.2 + 2.6*math.cos(iz*0.8-side)
            s.add(vgrad(mf.box(2.2, wall_h + 9.0, run - 0.06).move(cx, cy - 9.0, cz)),
                  M["stone_dark"], collide="box", shadows=True)
            s.add(mf.box(2.5, 0.32, run - 0.08).move(cx, cy + wall_h - 0.06, cz),
                  M["trim"], collide="mesh", shadows=False)
            s.add(vgrad(mf.box(3.6, wall_h + 10.6, 3.4).move(cx, cy - 9.2, cz)),
                  M["stone"], collide="box", shadows=True)
            s.add(mf.box(3.9, 0.38, 3.7).move(cx, cy + wall_h + 1.35, cz),
                  M["stone_dark"], collide="mesh", shadows=True)

    for side in (-1, 1):
        s.box_collider((0.0, 45.0, side * (PLAY_HALF + 0.6)), (PLAY_HALF * 2 + 4.0, 120.0, 1.0),
                       layer="player", name="rim_boundary_ns")
        s.box_collider((side * (PLAY_HALF + 0.6), 45.0, 0.0), (1.0, 120.0, PLAY_HALF * 2 + 4.0),
                       layer="player", name="rim_boundary_ew")

    # --- G. WAYFINDING LANTERN BEACONS ---
    lantern_spots = [
        (96, 32), (62, 86), (26, 102), (-26, 102), (-96, 52), (-96, -26),
        (-62, -92), (-26, -102), (48, -94), (96, -52), (88, -32), (92, 58),
        (124, 124), (-124, 124), (124, -124), (-124, -124),
    ]
    for lx, lz in lantern_spots:
        if not fp.clear_of(lx, lz, margin=-1.5):
            continue
        fp.reserve(lx, lz, 2.2)
        ly = max(col_height_at(t, lx, lz, lod=2), -0.5)
        if lx < -55:
            lmat, lhex = M["amber"], "#ff9430"
        elif lx > 55:
            lmat, lhex = M["magenta"], "#d446ff"
        else:
            lmat, lhex = M["cyan"], "#22e8e4"
        s.add(mf.box(0.90, 1.0, 0.90).move(lx, ly - 0.35, lz), M["stone_dark"], collide="box", shadows=True)
        s.add(mf.cylinder(0.18, 3.8, seg=8).move(lx, ly + 0.55, lz), M["iron"], collide="box", shadows=True)
        s.add(mf.box(0.52, 0.85, 0.52).move(lx, ly + 4.15, lz), lmat, collide=None, shadows=False)
        s.add(mf.cone(0.56, 0.45, seg=6).move(lx, ly + 4.98, lz), M["bronze"], collide="box", shadows=True)
        s.light((lx, ly + 4.4, lz), lhex, intensity=6.8, range=18.0)

    # --- H. BIOLUMINESCENT CRYSTAL OUTCROPS ALONG BRINE SHORES ---
    crystal_shores = [
        (38, 22, 3.2, 301), (-38, -22, 3.2, 302), (-38, 22, 3.0, 303), (38, -22, 3.0, 304),
        (68, 66, 3.6, 305), (-68, -66, 3.4, 306), (70, -64, 3.4, 307), (-66, 68, 3.5, 308),
        (98, 30, 3.8, 309), (96, -38, 3.6, 310), (22, -92, 3.0, 311), (-24, 90, 3.2, 312),
        (132, -16, 3.8, 313), (128, 28, 3.4, 314), (-126, -98, 3.2, 315), (126, 98, 3.2, 316),
    ]
    for cx, cz, ch, seed in crystal_shores:
        if not fp.clear_of(cx, cz, margin=0.0):
            continue
        fp.reserve(cx, cz, 2.5)
        cy = max(col_height_at(t, cx, cz, lod=2), -0.9)
        cmat = M["cryst_v"] if cx > 75 else M["cryst_a"]
        s.add(make_crystal(height=ch, seed=seed, count=4, radius=0.50).move(cx, cy - 0.18, cz), cmat, collide="bbox", shadows=False)

    # --- I. CLUSTERED VOLCANIC BASALT OUTCROPS & SMALL RUBBLE ---
    boulder_clusters = [
        (-42, 134), (42, 134), (-42, -134), (42, -134),
        (-136, 56), (-136, -56), (136, 56), (136, -56),
        (-96, 138), (96, 138), (-96, -138), (96, -138),
        (-156, 86), (-156, -86), (156, 86), (156, -86),
        (-62, 14), (62, -14), (-22, 46), (22, -46),
        (-154, 152), (154, 152), (-154, -152), (154, -152),
        (-164, 18), (164, -18), (-18, 162), (18, -162),
        (-118, 154), (118, 154), (-118, -154), (118, -154),
        (-154, 118), (154, 118), (-154, -118), (154, -118),
        (-44, 62), (44, -62), (-62, -44), (62, 44),
        (-96, -34), (96, 34), (-34, -96), (34, 96),
        (-128, -28), (128, 28), (-28, 128), (28, -128),
        # Additional mid-crater rock spires breaking long sightlines!
        (-38, 118), (38, -118), (38, 118), (-38, -118),
        (-118, 38), (118, -38), (-118, -38), (118, 38),
        (-66, 128), (66, -128), (66, 128), (-66, -128),
        (-128, 66), (128, -66), (128, 66), (-128, -66),
    ]
    rock_placements = []
    rng = np.random.default_rng(707)
    for bx, bz in boulder_clusters:
        if not fp.clear_of(bx, bz, margin=2.0):
            continue
        by = col_height_at(t, bx, bz, lod=2)
        if by < -0.2:
            continue
        fp.reserve(bx, bz, 5.0)
        for k in range(3):
            ang = rng.uniform(0, 2 * math.pi)
            dist = 0.0 if k == 0 else rng.uniform(2.2, 4.4)
            rx, rz = bx + dist * math.cos(ang), bz + dist * math.sin(ang)
            if abs(rx) > PLAY_HALF - 4 or abs(rz) > PLAY_HALF - 4:
                continue
            ry = col_height_at(t, rx, rz, lod=2)
            sc = rng.uniform(2.0, 3.1) if k == 0 else rng.uniform(1.1, 1.8)
            rock_placements.append({
                "pos": (rx, ry - 0.35, rz),
                "yaw": float(rng.uniform(0, 360)),
                "pitch": float(rng.uniform(-10, 10)),
                "roll": float(rng.uniform(-10, 10)),
                "scale": sc,
            })
    extra_spots = mf.scatter(
        t, 180, min_dist=9.5, slope_max=32.0, y_range=(0.2, 10.0),
        rect=(-172, -172, 172, 172), avoid=fp.as_avoid(), seed=42, scale=(1.5, 2.8), align=0.35,
    )
    # Scatter heights use the high-resolution height field. Seat each rock in the published mesh.
    for rock in extra_spots:
        x,y,z=rock["pos"]
        rock["pos"]=(x,col_height_at(t,x,z)-0.45,z)
    all_rocks = rock_placements + [r for r in extra_spots if max(abs(r["pos"][0]), abs(r["pos"][2])) > 111]
    for i in range(3):
        sub = all_rocks[i::3]
        if sub:
            # Use collide="mesh" on batched rocks -> saves ~350 box colliders (stays well under 1500!)
            s.instances(mf.rock(1.9, seed=200 + i, detail=0 if i==2 else 1, flatness=0.72), M["cliff"], sub, collide="mesh", shadows=False)

    # Small ground rubble piles near POIs (scale <= 0.34 -> decorative gravel, never triggers render-without-collider!)
    rubble_spots = [
        (14, -92), (-14, -92), (16, 92), (-16, 92),
        (-74, -68), (-68, -74), (66, -72), (72, 68),
        (-66, 68), (-88, 32), (88, -32), (40, -112),
        (-40, 112), (112, -88), (-112, 88), (112, 118),
    ]
    rubble_placements = []
    for rx, rz in rubble_spots:
        if t.height_at(rx, rz) < 0.0:
            continue
        for j in range(6):
            ox = rng.uniform(-3.6, 3.6)
            oz = rng.uniform(-3.6, 3.6)
            rubble_placements.append({
                "pos": (rx + ox, t.height_at(rx + ox, rz + oz) - 0.05, rz + oz),
                "yaw": float(rng.uniform(0, 360)),
                "scale": float(rng.uniform(0.18, 0.32)),
            })
    if rubble_placements:
        s.instances(mf.rock(0.65, seed=250, detail=1, flatness=0.45), M["stone_dark"], rubble_placements, collide=None, shadows=False)

    # --- J. OUTER CIRCULAR CRATER RIM ARCHITECTURE (Seated at crest height, ZERO partly-buried/floating!) ---
    for k in range(12):
        ang = math.radians(k * (360.0 / 12.0) + 15.0)
        rr = 253.0 + (k % 3) * 6.0
        mx, mz = rr * math.cos(ang), rr * math.sin(ang)
        my = t.height_at(mx, mz)
        mh = min(16.0 + (k % 3) * 4.0, max(10.0, 54.0 - my))
        og = s.group((mx, my - 0.4, mz), yaw=math.degrees(ang) + 25)
        if k % 3 == 0:
            # Twin sighting-pillars + flat horizontal lintel resting squarely on BOTH pillars (zero floating!)
            og.add(vgrad(mf.box(3.8, mh, 3.2).move(-3.8, 0, 0), lo=0.45, hi=1.0), M["stone_dark"], collide=None, shadows=False)
            og.add(vgrad(mf.box(3.8, mh, 3.2).move(3.8, 0, 0), lo=0.45, hi=1.0), M["stone_dark"], collide=None, shadows=False)
            og.add(mf.box(10.6, 1.6, 3.2).move(0.0, mh - 0.15, 0), M["stone"], collide=None, shadows=False)
        else:
            og.add(vgrad(mf.box(5.4, mh * 0.35, 5.4), lo=0.45, hi=0.95), M["stone_dark"], collide=None, shadows=False)
            og.add(vgrad(mf.box(4.0, mh * 0.55, 4.0).move(0, mh * 0.30, 0), lo=0.65, hi=1.0), M["stone"], collide=None, shadows=False)
            og.add(mf.box(4.6, 0.65, 4.6).move(0, mh * 0.84, 0), M["bronze"], collide=None, shadows=False)

        if k in (0,6,9):
            crest_y = mh+1.38
            og.add(upright_arch_tube(4.0,.54,6,168,14,5).move(0,crest_y-.58,0),
                   M["verdigris"],collide=None,shadows=False)
        elif k in (1,4,7,10):
            og.add(mf.cone(2.05,6.0,seg=5).move(0,mh*.84+.47,0),
                   M["verdigris"],collide=None,shadows=False)

    # Two upright monumental bronze sighting-arches on NW & SE outer crests (feet matched to local ground, 0 buried!)
    for rx, rz, ryaw in [(-198, 188, 45), (198, -188, 225)]:
        rad = math.radians(ryaw)
        y_l = t.height_at(rx - 12.0 * math.cos(rad), rz + 12.0 * math.sin(rad))
        y_r = t.height_at(rx + 12.0 * math.cos(rad), rz - 12.0 * math.sin(rad))
        y_top_plinth = max(y_l, y_r) + 5.5
        hg = s.group((rx, 0.0, rz), yaw=ryaw)
        for sx, yf in [(-12.0, y_l), (12.0, y_r)]:
            ph = max(2.5, y_top_plinth - (yf - 0.4))
            hg.add(vgrad(mf.box(4.2, ph, 4.2).move(sx, yf - 0.4, 0), lo=0.45, hi=0.95), M["stone_dark"], collide=None, shadows=True)
        hg.add(upright_arch_tube(R=12.0, r=1.05, a0_deg=0.0, a1_deg=180.0, seg=18, side=6).move(0, y_top_plinth - 0.4, 0),
               M["bronze"], collide=None, shadows=True)


# ---------------------------------------------------------------------------
# Gameplay Markers: Spawns, Plinth Pads & Stations (Reserved BEFORE mid-ring cover!)
# ---------------------------------------------------------------------------
def place_spawns_and_pads(s, t, M, fp):
    def floor_y(x, z):
        return max(col_height_at(t, x, z, lod=2), -1.0) + 0.08

    # Warm-up Plaza on clean central North Gate Arrival Court facing Orrery straight south!
    s.warmup((0.0, 6.25, 140.0), yaw=180.0)
    fp.reserve(0.0, 140.0, 10.0)

    # Start looking past the mounted lens, toward the Orrery and the first flank.
    bank = [(27,-7), (25,-4.5), (17,-6), (22,-7.5), (29,-6.6), (21,-4)]
    team_local = [(side*x,z,side*(24 if x>=25 else -29)) for side in (-1,1) for x,z in bank]
    for lx, lz, lyaw in team_local:
        s.team_spawn(1, (-lx, 6.25, 138.0 - lz), yaw=(lyaw + 180.0) % 360.0)
        s.team_spawn(2, (lx, 6.25, -138.0 + lz), yaw=lyaw)

    # Remaining 20 FFA Spawns (+ 4 Corner Compound spawns already placed in build_corner_compounds = 24 total!)
    ffa_specs = [
        # Prism Garden specimen aisle and south gate arrival court.
        (104.0, 3.08, 7.0, 142.4, False),
        (0.0, 6.25, -141.0, 0.0, False),
        # North/South Outer Shore Aprons
        (82.0, None, 148.0, 200.0, True),
        (-82.0, None, -148.0, 20.0, True),
        (-82.0, None, 148.0, 160.0, True),
        (82.0, None, -148.0, 340.0, True),
        # East/West Outer Shore Aprons
        (152.0, None, 80.0, 250.0, True),
        (-152.0, None, -80.0, 70.0, True),
        (-152.0, None, 80.0, 110.0, True),
        (152.0, None, -80.0, 290.0, True),
        # Kilns & Prism Garden Rear Terraces (clear open forward gaze along wide rear terrace!)
        (-134.5, 6.22, -4.0, 0.0, False),
        (134.5, 6.22, 4.0, 180.0, False),
        # Far West & Far East Flank Shoulders
        (-156.0, None, -36.0, 65.0, True),
        (156.0, None, 36.0, 245.0, True),
        # Mid-Ring Shoreline Approaches
        (50.0, None, 102.0, 215.0, True),
        (-50.0, None, -102.0, 35.0, True),
        (-50.0, None, 102.0, 145.0, True),
        (50.0, None, -102.0, 325.0, True),
        # Inner-Mid Flank Approaches (well clear of Health Stations at +/-76, +/-36!)
        (-62.0, None, 32.0, 85.0, True),
        (62.0, None, -32.0, 265.0, True),
    ]
    for fx, fy, fz, fyaw, rear_shield in ffa_specs:
        y = fy if fy is not None else floor_y(fx, fz)
        s.spawn((fx, y, fz), yaw=fyaw)
        fp.reserve(fx, fz, 8.5)
        rad = math.radians(fyaw)
        fp.reserve(fx + 5.5 * math.sin(rad), fz + 5.5 * math.cos(rad), 5.5)
        if rear_shield:
            bx = fx - 4.2 * math.sin(rad)
            bz = fz - 4.2 * math.cos(rad)
            by = max(col_height_at(t, bx, bz, lod=2), -0.6)
            add_capped_wall(s, 7.0, 2.55, 0.90, (bx, by, bz), M, yaw=fyaw, embed=0.60)
            # Flush paving mat strictly BELOW spawn.y (top at y - 0.05!)
            s.add(mf.box(4.8, 0.35, 4.8).rotate(y=fyaw).move(fx, y - 0.40, fz),
                  M["path"], collide="box", shadows=False)

    # Small supply niches behind the outer arrival screens keep first pickups on the flank.
    for fx, fz, yaw in [(-156,-36,65),(156,36,245),(82,148,200),(-82,-148,20),(-82,148,160),(82,-148,340),
                        (152,80,250),(-152,-80,70),(-152,80,110),(152,-80,290)]:
        a=math.radians(yaw)
        x,z=fx+4.8*math.cos(a), fz-4.8*math.sin(a)
        s.loot((x,floor_y(x,z),z))
        fp.reserve(x,z,3.0)

    # 6 Plinth-Mounted Vertical Jump Pads (speed=28 -> ~41 m apex!)
    for jx, jz in [
        (-46.0, 126.0), (46.0, -126.0),
        (-146.0, -24.0), (146.0, 24.0),
        (112.0, 112.0), (-112.0, -112.0),
    ]:
        fp.reserve(jx, jz, 7.5)
        rim_y = max(
            col_height_at(t, jx + 2.8 * math.cos(a), jz + 2.8 * math.sin(a), lod=2)
            for a in np.linspace(0, 2 * math.pi, 12, endpoint=False)
        )
        plinth_top = max(rim_y, 0.0) + 0.38
        s.add(vgrad(mf.cylinder(3.1, 1.70, seg=8).move(jx, plinth_top - 1.80, jz)), M["stone_dark"], collide="mesh", shadows=True)
        s.add(mf.cylinder(2.75, 0.14, seg=8).move(jx, plinth_top - 0.14, jz), M["trim"], collide="mesh", shadows=False)
        s.jump_pad((jx, plinth_top + 0.02, jz), normal=(0, 1, 0), speed=28.0, radius=1.6, mat=M["iron"])

    # 6 High-Contrast Plinth-Mounted Emerald Health Stations (dark basalt inset + pale stone rim!)
    for hx, hz in [
        (44.0, 66.0), (-44.0, -66.0),
        (-76.0, -34.0), (76.0, 34.0),
        (-76.0, 36.0), (76.0, -36.0),
    ]:
        fp.reserve(hx, hz, 6.5)
        rim_y = max(
            col_height_at(t, hx + 2.5 * math.cos(a), hz + 2.5 * math.sin(a), lod=2)
            for a in np.linspace(0, 2 * math.pi, 12, endpoint=False)
        )
        plinth_top = max(rim_y, 0.2) + 0.36
        s.add(vgrad(mf.cylinder(2.9, 1.8, seg=8).move(hx, plinth_top - 1.80, hz)), M["stone_dark"], collide="mesh", shadows=True)
        s.add(mf.ring(2.85, 1.75, seg=16).move(hx, plinth_top + 0.01, hz), M["trim"], collide=None, shadows=False)
        s.light((hx, plinth_top + 2.4, hz), "#44ff9c", intensity=6.0, range=12.0)
        s.health_station((hx, plinth_top + 0.02, hz), radius=1.15, mat=M["stone_dark"])


def place_ring_loot(s, t, fp):
    """Place extra terrain loot AFTER all mid-ring cover & rocks so ZERO loot ever clips a wall or rock!"""
    def floor_y(x, z):
        return max(col_height_at(t, x, z, lod=2), -1.0) + 0.08

    extra_loot = [
        (36, 98), (-36, -98), (-36, 98), (36, -98),
        (96, 36), (-96, -36), (-96, 36), (96, -36),
        (68, 134), (-68, -134), (-68, 134), (68, -134),
        (134, 68), (-134, -68), (-134, 68), (134, -68),
        (64, 108), (-64, -108), (-64, 108), (64, -108),
        (108, 64), (-108, -64), (-108, 64), (108, -64),
        (32, 158), (-32, -158), (-32, 158), (32, -158),
        (158, 32), (-158, -32), (-158, 32), (158, -32),
        (98, 158), (-98, -158), (-98, 158), (98, -158),
        (158, 98), (-158, -98), (-158, 98), (158, -98),
        (26, 68), (-26, -68), (-26, 68), (26, -68),
        (68, 22), (-68, -22), (-68, 22), (68, -22),
        (114, 18), (-114, -18), (-114, -36), (114, 36),
        (144, -44), (-144, 44), (144, 44), (-144, -44),
        (78, 160), (-78, -160), (-78, 160), (78, -160),
        (160, 78), (-160, -78), (-160, 78), (160, -78),
    ]
    for lx, lz in extra_loot:
        if not fp.clear_of(lx, lz, margin=3.5):
            continue
        ly = floor_y(lx, lz)
        if ly < -0.5:
            continue
        # Ensure flat ground across the 1.2 m cache scatter ring
        ring_ys = [col_height_at(t, lx + 1.2 * math.cos(a), lz + 1.2 * math.sin(a), lod=2)
                   for a in np.linspace(0, 2 * math.pi, 8, endpoint=False)]
        if max(ring_ys) - min(ring_ys) > 0.40:
            continue
        fp.reserve(lx, lz, 3.8)
        s.loot((lx, max(ly, max(ring_ys) + 0.04), lz))


def build():
    sky_rel = "sky/sky_starwell.jpg"
    s = mf.Scene(SLUG, title=TITLE, creator=CREATOR, env="night_neon")
    s.host_preset(
        "STARWELL RIVALS",
        mode="revive",
        teams=2,
        max_players=12,
        walk=2.2,
        fling=2.5,
        damage=2.5,
        vehicles=False,
    )

    # CRITICAL (T8): Call s.bounds() FIRST before any terrain so outer_lod=4 is active!
    s.bounds(-PLAY_HALF, -PLAY_HALF, PLAY_HALF, PLAY_HALF)
    s.zone(-PLAY_HALF, -PLAY_HALF, PLAY_HALF, PLAY_HALF)
    s.kill_floor(-14.0)
    s.team_launch(pods=True)

    s.env.sky(mode="panorama", panorama=sky_rel, energy=1.0, yaw=0.0, zenith="#0f0834", horizon="#6a4fd0", nadir="#241a58", sunGlow=0.0, sunRadius=0.0, clouds=0.0, horizonHaze=0.0, hazeColor="#5a40bd")
    s.env.sun(azimuth=art.MOON[0], elevation=art.MOON[1], color="#f6fff0", intensity=0.80, shadows=True, shadowStrength=0.74)
    s.env.ambient(sky="#8f97da", equator="#8d84cf", ground="#8a7cc6", intensity=1.0)
    s.env.fog(density=0.0006, color="#3a2a86", enabled=True)
    s.env.reflections(1.0)
    s.env.light_pool(max=6, distance=64.0)

    M = make_materials()
    t = build_terrain()

    # Match the 5 m play mesh on both sides of the renderer/physics boundary; use a 10 m scenic grid beyond it.
    inner_rect = (-PLAY_HALF - 5.0, -PLAY_HALF - 5.0, PLAY_HALF + 5.0, PLAY_HALF + 5.0)
    g_mesh, c_mesh = t.meshes(
        cliff_deg=36.0, lod=2, ao=True, colors=macro_terrain_colors,
        inner=inner_rect, outer_lod=4,
    )
    s.add(g_mesh, M["ground"], collide=None, shadows=False)
    s.add(c_mesh, M["cliff"], collide=None, shadows=True)
    s.add(t.skirt(lod=4), M["cliff"], collide=None, shadows=False)
    col_mesh = t.mesh(lod=2, ao=False, region=(-180.0, -180.0, 180.0, 180.0))
    col_mesh.P[:, 0] = np.clip(col_mesh.P[:, 0], -PLAY_HALF, PLAY_HALF)
    col_mesh.P[:, 2] = np.clip(col_mesh.P[:, 2], -PLAY_HALF, PLAY_HALF)
    s.add(col_mesh, M["ground"], collide="mesh", visible=False)

    fp = FootprintRegistry()

    # 1. Core Landmarks & POIs
    build_starwell(s, t, M, fp)
    build_bridges_and_baffles(s, t, M, fp)
    build_team_gates(s, t, M, fp)
    build_kilns(s, t, M, fp)
    build_prism_garden(s, t, M, fp)
    build_quadrants(s, t, M, fp)
    build_corner_compounds(s, t, M, fp)

    # 2. Spawns, Plinth Pads & Plinth Health Stations (reserved BEFORE mid-ring cover & boulders!)
    place_spawns_and_pads(s, t, M, fp)

    # 3. Mid-Ring Relays, Towpath, SE Shoulder, Cover Ribs, Paved Ring Road, Seawalls, Lanterns, Rocks & Rim
    build_midring_and_perimeter(s, t, M, fp)

    # 4. Ring Terrain Loot placed LAST using complete FootprintRegistry -> ZERO wall/rock clips!
    place_ring_loot(s, t, fp)

    s.map_bounds = ([-272.0, -16.0, -272.0], [272.0, 56.0, 272.0])
    s.camera_far(780.0)
    second_coat(s, t, M)


# ================================================================================================= second coat
INK, PLUM, VIOLET, LILAC, SNOW, LIME, GREEN, ORANGE, AMBER, BONE = art.INK, art.PLUM, art.VIOLET, art.LILAC, art.SNOW, art.LIME, art.GREEN, art.ORANGE, art.AMBER, art.BONE
UP = np.array([0, 1.0, 0])


def turned(p, d, prof, n, cols, inside=False, a0=0.0, a1=2 * math.pi, up=(0, 1, 0), squash=1.0):
    """A turned shape round the axis d through p. prof: [(along, radius)], cols: one color (or a list to go round) per step."""
    M = frame(p, d, up); a = np.linspace(a0, a1, n + 1); ring = np.outer(np.cos(a), M[:3, 0]) + np.outer(np.sin(a), M[:3, 1]) * squash; P, N, C, I = [], [], [], []
    for k, ((s0, r0), (s1, r1)) in enumerate(zip(prof[:-1], prof[1:])):
        c = cols[k % len(cols)]; c = [c] if isinstance(c, str) or np.ndim(c) == 1 and not isinstance(c, list) else c; L = math.hypot(s1 - s0, r1 - r0) or 1.0; nr, ns = (s1 - s0) / L, -(r1 - r0) / L
        for i in range(n):
            j = len(P); P += [M[:3, 3] + M[:3, 2] * s + ring[q] * r for s, r, q in ((s0, r0, i), (s0, r0, i + 1), (s1, r1, i + 1), (s1, r1, i))]; N += [ring[q] * nr + M[:3, 2] * ns for q in (i, i + 1, i + 1, i)]; C += [rgb(c[i % len(c)])] * 4
            I += [(j, j + 1, j + 2)] * (r0 > 1e-6) + [(j, j + 2, j + 3)] * (r1 > 1e-6)
    P, N, I = np.array(P), np.array(N) * (-1 if inside else 1), np.array(I); f = np.cross(P[I[:, 1]] - P[I[:, 0]], P[I[:, 2]] - P[I[:, 0]]); w = ((f * N[I].mean(1)).sum(1) < 0); I = np.where(w[:, None], I[:, ::-1], I)
    m = mf.Mesh(P, I, N, np.zeros((len(P), 2))); m.C[:, :3] = np.float32(np.array(C)); return m


def ball(p, r, n, m, col, d=UP, v0=0.0, v1=math.pi, up=(0, 0, 1)):
    """An ellipsoid (or a cap of one). r: 3 radii in the frame of d (x, y, along d). col(unit points) -> colors, or one color."""
    M = frame(p, d, up); r = np.asarray(r if np.ndim(r) else [r] * 3, float); u, v = np.meshgrid(np.linspace(0, 2 * math.pi, n + 1), np.linspace(v0, v1, m + 1), indexing="ij"); q = np.stack([np.cos(u) * np.sin(v), np.sin(u) * np.sin(v), np.cos(v)], -1).reshape(-1, 3)
    P = M[:3, 3] + (q * r) @ M[:3, :3].T; N = (q / r) @ M[:3, :3].T; N /= np.linalg.norm(N, axis=1, keepdims=True); I = []
    for i in range(n):
        for j in range(m):
            b = i * (m + 1) + j; I += [(b, b + 1, b + m + 2)] * (j < m - 1 or v1 < 3.14) + [(b, b + m + 2, b + m + 1)] * (j > 0 or v0 > 0)
    I = np.array(I); f = np.cross(P[I[:, 1]] - P[I[:, 0]], P[I[:, 2]] - P[I[:, 0]]); I = np.where(((f * N[I].mean(1)).sum(1) < 0)[:, None], I[:, ::-1], I)
    me = mf.Mesh(P, I, N, np.stack([u.reshape(-1) / 2 / math.pi, 1 - (v.reshape(-1) - v0) / (v1 - v0)], 1)); me.C[:, :3] = np.float32(col(q @ M[:3, :3].T) if callable(col) else rgb(col)); return me


def spikes(P, D, L, W, c0, c1, sides=3):
    """Many cones at once: fur, icicles, claws. P roots, D unit directions, L lengths, W radii, colors root and tip."""
    P, D = np.asarray(P, float), np.asarray(D, float); n = len(P); D = D / np.linalg.norm(D, axis=1, keepdims=True); h = np.where(np.abs(D[:, 1:2]) > 0.9, [[1.0, 0, 0]], [[0, 1.0, 0]]); X = np.cross(h, D); X /= np.linalg.norm(X, axis=1, keepdims=True); Y = np.cross(D, X)
    a = np.arange(sides) / sides * 2 * math.pi; R = np.einsum("k,nd->nkd", np.cos(a), X) + np.einsum("k,nd->nkd", np.sin(a), Y); W = np.broadcast_to(W, n)[:, None, None]; L = np.broadcast_to(L, n)[:, None]; V = np.concatenate([P[:, None] + R * W, (P + D * L)[:, None]], 1); N = np.concatenate([R, (D * 0.6 + R[:, 0] * 0.0)[:, None]], 1)
    I = np.array([(k, (k + 1) % sides, sides) for k in range(sides)]); f = np.cross(V[0][I[0][1]] - V[0][I[0][0]], V[0][I[0][2]] - V[0][I[0][0]]); I = I if f @ R[0, 0] > 0 or f @ (R[0, 0] + R[0, 1]) > 0 else I[:, ::-1]
    I = (np.arange(n)[:, None, None] * (sides + 1) + I).reshape(-1, 3); m = mf.Mesh(V.reshape(-1, 3), I, N.reshape(-1, 3), np.zeros((n * (sides + 1), 2))); c0, c1 = (np.broadcast_to(rgb(c) if isinstance(c, str) else c, (n, 3)) for c in (c0, c1)); C = np.concatenate([np.repeat(c0[:, None], sides, 1), c1[:, None]], 1); m.C[:, :3] = np.float32(C.reshape(-1, 3)); return m


def lay(P):
    """A loose polygon (fan from its middle)."""
    P = np.asarray(P, float); m = P.mean(0); n = len(P); V = np.concatenate([[m], P]); return V, np.array([(0, 1 + k, 1 + (k + 1) % n) for k in range(n)])


BIG, EYE = 1.5, np.array([0, 64.0, 224.0])                                       # how big he is, and where his right eye sits


def yeti(c, t):
    """He looks over the crater rim, one eye at the telescope, the other on you. Outside the bounds: nothing here is solid."""
    H = lambda x, z: float(t.height_at(x, z)); r = np.random.default_rng(8); X0 = -17.0; FACE, DARK, PALE = "#6f7dff", "#4638b8", "#a3afff"; mark = {k: len(v) for k, v in c.parts.items()}; O, R = np.array([X0, 38.0, 243.0]), np.array([39.0, 33.0, 25.0])
    skin = lambda q: rgb(FACE) * (0.72 + 0.34 * smooth(-0.6, 0.7, q[:, 1:2])) + 0.10 * smooth(0.3, 0.9, np.abs(q[:, :1])) * (rgb(PALE) - rgb(FACE))  # noqa: E731
    c.B("cloth", ball(O, (R[0], R[2], R[1]), 28, 14, skin)); c.B("cloth", ball((X0, 40, 262), (50, 31, 45), 24, 12, lambda q: rgb("#c9cdfb") * (0.80 + 0.22 * smooth(-0.5, 0.8, q[:, 1:2]))))

    def on(x, y, lift=0.5):
        k = 1 - ((x - O[0]) / R[0]) ** 2 - ((y - O[1]) / R[1]) ** 2; return np.array([x, y, O[2] - R[2] * math.sqrt(max(k, 0.0)) - lift])

    def patch(pts, col, lift=0.5, key="cloth"):
        V, I = lay([on(X0 + x, y, lift) for x, y in pts]); V[0] = on(V[0][0], V[0][1], lift); f = np.cross(V[I[0][1]] - V[0], V[I[0][2]] - V[0]); m = mf.Mesh(V, I if f[2] < 0 else I[:, ::-1], np.tile([0, 0, -1.0], (len(V), 1)), np.zeros((len(V), 2))); c.B(key, m, col)
    # mouth: a crooked grin under the nose, with two fangs that stick up
    top = [(-27, 26.0), (-18, 21.5), (-8, 19.5), (2, 19.5), (12, 21.0), (22, 24.5), (28, 29.0)]; low = [(25, 20.0), (14, 13.5), (3, 11.0), (-8, 11.0), (-18, 14.5), (-25, 20.0)]
    for k in range(6):
        a, b = top[k], top[k + 1]; e, f = (low[::-1] + [(28, 29.0)])[k], (low[::-1] + [(28, 29.0)])[k + 1]; e = (-27, 26.0) if k == 0 else e; patch([a, b, f, e], INK, 0.8)
    for k in range(9):
        x = -21 + 5.0 * k; y = float(np.interp(x, [q[0] for q in top], [q[1] for q in top])); L = (4.6, 5.2, 3.8, 5.6, 6.0, 4.4, 5.4, 3.6, 4.2)[k]
        if k != 5:
            patch([(x, y + 0.3), (x + 4.2, y + 0.2), (x + 3.9, y - L), (x + 0.5, y - L * 0.92)], AMBER if k == 2 else BONE, 1.7)
    for x in (-19.0, 17.0):
        p = on(X0 + x, 15.0, 0.5); c.B("cloth", spikes([p - UP * 3], [[0.05 * np.sign(x), 1, -0.16]], [19.0], [3.4], "#e8d3a4", BONE, 6))
    # nose with a ring in it
    n = on(X0, 37, 5.5); c.B("cloth", ball(n, (7.8, 9.0, 12.5), 14, 9, lambda q: rgb("#7f6cff") * (0.78 + 0.34 * smooth(-0.7, 0.8, q[:, 1:2])))); c.B("cloth", ball(n + [0, -9.5, -4.5], (6.0, 5.6, 5.6), 10, 6, "#8d7bff"))
    for e in (-1, 1):
        c.B("cloth", ball(n + [e * 3.6, -13.2, -7.2], (1.9, 1.7, 1.6), 8, 4, INK))
    c.B("cloth", mf.tube([tuple(n + [4.4 * math.sin(a), -16.5 - 4.4 * math.cos(a), -7.5]) for a in np.linspace(-2.6, 2.6, 13)], 0.95, 6), AMBER)
    # eyes: the free one is on you, the other one is at the eyepiece and has seen something
    for x, y, rad, look, iris, kr in ((-34.5, 52.0, 13.0, (0.26, -0.30, -1), LIME, 0.62), (0.0, 51.5, 14.0, (0.02, -0.16, -1), ORANGE, 0.78)):
        p = on(x, y, -2.0); d = unit(look); c.B("cloth", ball(p, rad, 20, 10, lambda q: rgb("#fff6e4") * (0.86 + 0.14 * smooth(-0.8, 0.6, q[:, 1:2])), d=d, v0=kr))
        th = [0.0, 0.16, kr * 0.52, kr * 0.90, kr * 1.04]; prof = [(rad * 1.004 * math.cos(a), rad * 1.004 * math.sin(a)) for a in th]; rays_ = [rgb(iris) * k for k in (1.0, 0.72, 1.0, 0.86)]
        c.parts.setdefault("glow", []).append(turned(p, d, prof, 28, [INK, INK, rays_, "#2a1060"])); M = frame(p, d); c.bead(p + d * rad * 1.0 + M[:3, 0] * rad * 0.16 + M[:3, 1] * rad * 0.2, rad * 0.10, SNOW)
        for k in range(9):                                                                  # bloodshot
            a = k * 0.7 + 0.3 * r.uniform(); q = [p + rad * 1.01 * (d * math.cos(b) + (M[:3, 0] * math.cos(a + w) + M[:3, 1] * math.sin(a + w)) * math.sin(b)) for b, w in zip(np.linspace(1.45, kr * 1.12 + 0.12 * (k % 3), 5), (0, 0.10, -0.06, 0.08, -0.02))]; c.B("cloth", mf.tube([tuple(v) for v in q], 0.34, 4), "#ff5030")
        lid = unit([0.10 if x < -20 else -0.05, 1.0, -0.42 if x < -20 else -0.05]); c.B("cloth", ball(p, rad * 1.07, 18, 5, lambda q: rgb(DARK) * (0.9 + 0.4 * smooth(0.0, 1.0, q[:, 1:2])), d=lid, v1=1.02 if x < -20 else 0.80))
    for k in range(9):                                                                      # a lightning bolt of face paint through the free eye
        pass
    patch([(-23, 74), (-13, 72), (-17, 65.5), (-9, 65), (-21, 55), (-17, 62), (-26, 63)], LIME, 0.9)
    # fur: a mane round the face, brows, cheeks
    n_ = 330; k = np.arange(n_) + 0.5; y = 1 - 1.62 * k / n_; a = k * 2.39996; q = np.stack([np.sqrt(1 - y * y) * np.cos(a), y, np.sqrt(1 - y * y) * np.sin(a)], 1); P = np.array([X0, 40, 262]) + q * [50, 45, 31]; keep = (P[:, 2] < 262) & (P[:, 1] > 6) & (((P[:, 0] - O[0]) / 40) ** 2 + ((P[:, 1] - 39) / 35) ** 2 > 0.86); P, q = P[keep], q[keep]
    D = q / [50, 45, 31]; D = D / np.linalg.norm(D, axis=1, keepdims=True) * 0.8 + np.array([0, -0.75, -0.25]) + r.normal(0, 0.14, P.shape); g = r.uniform(0.84, 1.02, (len(P), 1)); c.B("cloth", spikes(P, D, r.uniform(11, 19, len(P)), r.uniform(3.2, 5.2, len(P)), rgb("#a9aef6") * g, rgb(SNOW) * g, 4))
    a = np.linspace(0, 2 * math.pi, 46, endpoint=False); P = np.array([on(O[0] + 37.0 * math.cos(b), O[1] + 31.0 * math.sin(b), 1.5) for b in a]); D = np.stack([np.cos(a), np.sin(a) - 0.55, -0.55 + 0 * a], 1) + r.normal(0, 0.10, P.shape); keep = P[:, 1] > 10; c.B("cloth", spikes(P[keep], D[keep], r.uniform(10, 17, keep.sum()), 4.2, "#b9bdfb", SNOW, 4))
    for x0, x1, y0, y1 in ((-50, -22, 68, 63), (-13, 14, 64, 71)):                          # brows
        u = np.linspace(0, 1, 9); P = np.array([on(x0 + (x1 - x0) * v, y0 + (y1 - y0) * v + 2.4 * math.sin(math.pi * v), 3.0) for v in u]); D = np.stack([(u - 0.5) * 1.6, 0.55 + 0 * u, -0.8 + 0 * u], 1); c.B("cloth", spikes(P, D, r.uniform(9, 12, 9), 3.0, "#8f86e8", SNOW, 4))
    # ears, one with too much metal in it
    for e in (-1, 1):
        p = np.array([X0 + e * 49, 47, 250]); c.B("cloth", ball(p, (6, 13, 11), 12, 7, FACE, d=UP)); c.B("cloth", ball(p + [0, 0, -3.5], (3.8, 11, 7.5), 10, 6, DARK, d=UP))
        for j in range(3 if e < 0 else 1):
            w = p + [e * 5.5, -4.0 - 4.0 * j, -8.0]; c.B("cloth", mf.tube([tuple(w + [2.6 * math.cos(b), 2.6 * math.sin(b), 0]) for b in np.linspace(0, 6.28, 11)], 0.62, 5), AMBER)
    # the beanie, knitted: eight panels of grandmother's pattern
    B = np.array([X0 - 1, 66.0, 258]); lean = unit([-0.10, 1, 0.10]); m = ball(B, (47, 36, 44), 24, 8, SNOW, d=lean, v1=1.56, up=(0, 0, -1)); u = m.UV[:, 0] * 4 % 1.0; I = m.I; U = m.UV[I][:, :, 0] * 4; base = np.floor(U.min(1) + 1e-4); P, N, V = m.P[I].reshape(-1, 3), m.N[I].reshape(-1, 3), m.UV[I][:, :, 1].reshape(-1)
    w = mf.Mesh(P, np.arange(len(P)).reshape(-1, 3), N, c.uv(5, np.clip((U - base[:, None]).reshape(-1), 0, 1), V * 0.98)); w.C[:, :3] = 1.0; c.parts.setdefault("mural", []).append(w)
    M = frame(B, lean, (0, 0, -1)); s_ = 40; ring = lambda a: B + M[:3, 0] * 47.5 * math.cos(a) + M[:3, 1] * 36.5 * math.sin(a)  # noqa: E731
    for k in range(s_):                                                                       # ribbed brim
        a0, a1 = 2 * math.pi * k / s_, 2 * math.pi * (k + 1) / s_; p0, p1 = ring(a0), ring(a1)
        if min(p0[2], p1[2]) < 268:
            c.rod(p0 - lean * 1.0, p1 - lean * 1.0, 5.2, ORANGE if k % 2 else "#ff8d3a", 6, key="cloth")
    top = B + M[:3, 2] * 47; q = np.stack([np.cos(np.arange(70) * 2.39996) * np.sqrt(1 - (1 - 2 * (np.arange(70) + .5) / 70) ** 2), 1 - 2 * (np.arange(70) + .5) / 70, np.sin(np.arange(70) * 2.39996) * np.sqrt(1 - (1 - 2 * (np.arange(70) + .5) / 70) ** 2)], 1); c.B("cloth", ball(top, 6.5, 10, 6, GREEN)); c.B("cloth", spikes(top + q * 5, q, r.uniform(5.5, 8.5, 70), 2.0, GREEN, LIME, 3))
    for k, rows in c.parts.items():                                                            # drawn at one size, then he grew
        for m in rows[mark.get(k, 0):]:
            m.P = np.float32(EYE + BIG * (np.asarray(m.P, float) - [0, 51.5, 222.0]))
    # left hand: four fingers over the rim; the right one is round the eyepiece
    for k, x in enumerate((-112, -98, -84, -71)):
        z = [252, 240, 229, 219, 212]; p = [np.array([x + 1.2 * j * (k - 1.5) * 0.4, H(x, zz) + 6.4 - 0.4 * j, zz]) for j, zz in enumerate(z)]; finger(c, p, 6.0, LIME, r)
    p = np.array([-93, 46, 264]); c.B("cloth", ball(p, (36, 20, 19), 14, 7, "#c3c8fb", d=UP))
    return O


def finger(c, p, w, nail, r):
    q = ck.spline(p, 3.0); n = len(q); f = np.arange(n) / (n - 1); c.B("cloth", mf.tube([tuple(v) for v in q], w * 0.92, 8), "#5d6bf0")
    for j in (0.42, 0.72):
        v = q[int(j * (n - 1))]; c.B("cloth", ball(v, w * 1.10, 8, 5, "#6f7df6"))
    e, d = q[-1], unit(q[-1] - q[-3]); M = frame(e, d); u = M[:3, 1] if M[1, 1] > 0 else -M[:3, 1]; c.B("cloth", ball(e, w * 0.98, 8, 5, "#6f7df6")); c.B("cloth", spikes([e + u * w * 0.45 + d * w * 0.2], [d + u * 0.10], [w * 2.0], [w * 0.80], nail, nail, 6)); i = [int(v * (n - 1)) for v in (0.08, 0.2, 0.32)]
    P = np.array([q[a] + (M[:3, 0] * s + u) * w * 0.6 for a in i for s in (-0.8, 0, 0.8)]); c.B("cloth", spikes(P, np.tile(d + u * 0.25, (len(P), 1)) + r.normal(0, 0.12, P.shape), w * 2.1, w * 0.62, "#a9aef6", SNOW, 3))


def cel(c, m, tint=None):
    """Painted like a comic: bright whatever the hour, three steps of shade that go to red and violet instead of brown."""
    if tint is not None:
        m.C[:, :3] = np.float32(rgb(tint))
    a, e = math.radians(art.MOON[0]), math.radians(art.MOON[1]); L = unit([math.sin(a) * math.cos(e), math.sin(e) + 0.35, math.cos(a) * math.cos(e)]); k = m.face_normals() @ L; step = np.array([(0.70, 0.40, 0.86), (0.90, 0.72, 0.96), (1.0, 1.0, 1.0)])[(k > -0.25).astype(int) + (k > 0.30)]
    C = m.C.copy(); C[m.I.reshape(-1), :3] = m.C[m.I.reshape(-1), :3] * np.repeat(step, 3, 0); m.C = C; return c.B("glow", m)


def telescope(c, s, t):
    """The great refractor, 130 m of it. The front is open, the barrel is a street, and between z 132 and 166 the wall is missing: way out."""
    A, B = np.array([0, 35.6, 50.0]), np.array([0, 37.6, 134.0]); d = unit(B - A); L = float(np.linalg.norm(B - A)); at = lambda z: A + d * z  # noqa: E731
    N = 16; stripe = [ORANGE, "#ff8a3a"]; dark = ["#3c28a0", "#4a34bc"]
    out = [(0, 8.5), (3.2, 8.5), (3.2, 7.7), (24, 7.7), (24, 8.2), (26.5, 8.2), (26.5, 7.5), (46, 7.5), (46, 8.0), (49, 8.0), (49, 6.7), (74, 6.7), (74, 7.3), (77, 7.3), (77, 6.7), (L, 6.7)]
    col = [AMBER, AMBER, stripe, INK, SNOW, INK, stripe, INK, SNOW, INK, stripe, INK, SNOW, INK, stripe]
    m = turned(A, d, out, N, col); cel(c, m); inn = [(0, 7.3), (47, 7.0), (49, 6.2), (L, 6.2)]; m2 = turned(A, d, inn, N, [dark, INK, dark], inside=True); c.B("paint", m2)
    rim = turned(A, d, [(0, 7.3), (-0.9, 7.6), (-0.9, 8.3), (0, 8.5)], N, [SNOW, SNOW, AMBER]); cel(c, rim); back = turned(at(L), d, [(0, 6.7), (0.4, 6.7), (0.4, 6.2), (0, 6.2)], N, [INK]); c.B("paint", back)
    shell = turned(A, d, [(-0.9, 7.6), (-0.9, 8.3), (3.2, 8.5), (3.2, 7.7), (46, 7.6), (49, 7.9), (49, 6.7), (L, 6.7), (L, 6.2), (49, 6.2), (47, 7.0), (-0.9, 7.4)], N, [INK]); shell2 = turned(A, d, [(0, 7.3), (47, 7.0), (49, 6.2), (L, 6.2)], N, [INK], inside=True); c.s.add(mf.concat([shell, shell2]), c.mat["paint"], collide="mesh", visible=False)
    for z0, z1, w in ((12.0, 13.2, 7.78), (24.6, 25.9, 8.28), (47.0, 48.0, 8.08), (60.0, 61.0, 6.78), (75.0, 76.0, 7.38)):
        c.parts["glow"].append(turned(A, d, [(z0, w), (z1, w)], N, [LIME]))
    # snow along the top, bulbs round the mouth, stars inside
    r = np.random.default_rng(4); rows = 26
    for k in range(rows):
        z0, z1 = 3.6 + (L - 4) * k / rows, 3.6 + (L - 4) * (k + 1) / rows; rad = (8.3 if z0 < 47 else 7.45) + r.uniform(0, 0.35); w = 0.62 + 0.20 * math.sin(k * 1.7) + r.uniform(-0.08, 0.08); c.B("cloth", turned(at(z0), d, [(0, rad), (z1 - z0, rad)], 4, [SNOW], a0=math.pi / 2 - w, a1=math.pi / 2 + w)); c.B("cloth", turned(at(z0), -d, [(-0.01, rad - 0.9), (0, rad)], 4, ["#d9ddff"], a0=math.pi / 2 - w, a1=math.pi / 2 + w))
    M = frame(A, d)
    for k in range(20):
        a = 2 * math.pi * k / 20; c.bead(A - d * 1.1 + (M[:3, 0] * math.cos(a) + M[:3, 1] * math.sin(a)) * 7.95, 0.36, (LIME, BONE)[k % 2])
    for k in range(64):
        a, z = r.uniform(0, 2 * math.pi), r.uniform(3, L - 2); rad = float(np.interp(z, [0, 47, 49, L], [7.2, 6.9, 6.1, 6.1])); c.bead(at(z) + (M[:3, 0] * math.cos(a) + M[:3, 1] * math.sin(a)) * rad, r.choice([0.10, 0.16, 0.26]), (SNOW, LILAC, AMBER, LIME)[k % 4])
    # the open part: six struts and two hoops, then the eyepiece with the eye at the end of it
    E0 = at(L); E1 = np.array([0, 38.6, 167.0])
    for k in range(6):
        a = math.radians(30 + 60 * k); u = M[:3, 0] * math.cos(a) + M[:3, 1] * math.sin(a)
        if k in (2, 5):                                                                        # the side ways out stay open
            continue
        c.rod(E0 + u * 6.4, E1 + u * 5.4, 0.42, INK if k % 2 else LIME, 6, "box")
    for q in (0.0, 1.0):
        pass
    e = unit(E1 - E0); eye_ = np.array([0, 61.0, 206.0]); mid = np.array([0, 40.0, 178.0]); e2 = unit(eye_ - mid)
    pieces = [(E1, e, [(0, 4.9), (0, 6.1), (2.2, 6.1), (2.2, 5.4), (float(np.linalg.norm(mid - E1)), 5.4)], [INK, LIME, INK, stripe]), (mid, e2, [(-1.4, 5.4), (-1.4, 6.4), (2.0, 6.4), (2.0, 5.2), (14, 5.2), (14, 6.6), (17, 6.6), (17, 6.0), (float(np.linalg.norm(eye_ - mid)) - 1, 10.5), (float(np.linalg.norm(eye_ - mid)) - 1, 9.0)], [INK, AMBER, INK, stripe, INK, SNOW, INK, "#2a1a72", INK])]
    for p, dd, prof, cc in pieces:
        cel(c, turned(p, dd, prof, N, cc))
    c.B("paint", turned(E1, e, [(0, 4.9), (float(np.linalg.norm(mid - E1)), 4.9)], N, [dark], inside=True)); cap = turned(E1, e, [(0, 0.0), (0, 6.1), (10.0, 6.1)], N, [INK]); c.s.add(cap, c.mat["paint"], collide="mesh", visible=False)
    pe = E1 + e * 1.2; prof = [(0.0, 0.0), (0.02, 1.5), (0.03, 3.3), (0.02, 3.7), (0.0, 4.95)]; c.parts["glow"].append(turned(pe, -e, prof[::1], 28, [INK, [ORANGE, "#d9480a", "#ff8a2c", "#e85a12"], "#2a1060", ["#fff6e4", "#fff6e4", "#ffd9cc"]])); c.bead(pe - e * 0.4 + [0.9, 1.1, 0], 0.5, SNOW)
    c.soft(pe - e * 0.6, 7.5, ORANGE, 0.30, normal=-e, n=14)
    # carried by an A-frame on the plaza and by two props on the gate towers
    for q in (-1, 1):
        for z, w in ((58.0, 13.5), (69.0, 13.5)):
            x = q * w; y = float(t.height_at(x, z)); p = at(z + 5 - 50 - (z - 63.5) * 0.7); c.rod([x, y - 0.8, z], p + [q * 5.2, -6.0, 0], 0.60, INK, 6, "box"); c.B("paint", ball([x, y + 0.1, z], (1.5, 1.5, 0.5), 8, 3, SNOW, v1=1.57))
        c.rod([q * 12.0, 12.5, 60.4], [q * 12.0, 12.5, 66.6], 0.34, ORANGE, 5, "box"); a, b = np.array([q * 16.5, 21.4, 128.8]), at(78.5) + [q * 5.4, -4.4, 0]; c.rod(a, b, 0.55, INK, 6, "box"); c.B("paint", ball(b, 1.2, 8, 5, AMBER))
    # the finder: a small telescope on the big one, with a rat on duty
    f0, f1 = at(8) + [8.0, 6.8, 0], at(30) + [8.0, 6.8, 0]; c.B("paint", turned(f0, d, [(0, 0), (0, 1.5), (1.6, 1.5), (1.6, 1.1), (15, 1.1), (15, 0.8), (22, 0.8), (22, 1.1), (23, 1.1), (23, 0)], 10, ["#101030", LIME, INK, [LIME, "#8ce62c"], INK, LIME, INK, INK, INK])); s._box_row((f0 + f1) / 2, (2.2, 2.2, 23.0), frame(f0, d)[:3, :3], "world", c.mat["paint"].name)
    for z in (12, 26):
        c.rod(at(z) + [4.6, 5.6, 0], at(z) + [8.0, 6.4, 0], 0.30, INK, 5)
    # focus wheel, turned by the right hand
    w = at(L - 12) + [7.2, 0, 0]; c.B("paint", turned(w, [1, 0, 0], [(-0.4, 0), (-0.4, 3.2), (0.5, 3.2), (0.5, 0)], 14, [AMBER, [INK, AMBER], AMBER])); s._box_row(w, (1.0, 5.4, 5.4), np.eye(3), "world", c.mat["paint"].name)
    r = np.random.default_rng(12); M = frame(mid, e2)
    for k in range(4):                                                                        # fingers round the eyepiece
        o = mid + e2 * (3.8 + 6.4 * k); rad = 5.4 + 3.0; p = [o + (M[:3, 0] * math.cos(a) + M[:3, 1] * math.sin(a)) * (rad + g) for a, g in zip(np.radians((-40, 10, 60, 105, 140)), (8, 2.4, 0.4, 0, 0.3))]; p = [q if M[0, 0] > 0 else np.array([-q[0], q[1], q[2]]) for q in p]; finger(c, p, 3.0, INK, r)
    a = [np.array([78, 30, 262]), np.array([62, 36, 236]), np.array([36, 46, 210]), np.array([16, 51, 197])]; q = ck.spline(a, 5.0); n = len(q); c.B("cloth", mf.tube([tuple(v) for v in q], 11.5, 10), "#c3c8fb"); D = tan(q); g = r.integers(0, n, 90); b = r.uniform(0, 6.28, 90); X = np.stack([frame(q[i], D[i])[:3, 0] * math.cos(v) + frame(q[i], D[i])[:3, 1] * math.sin(v) for i, v in zip(g, b)]); c.B("cloth", spikes(q[g] + X * 10.4, X * 0.7 + D[g] * 0.7 - UP * 0.5, r.uniform(10, 17, 90), 4.0, "#a9aef6", SNOW, 3))
    return dict(mouth=A, out=E0)


tan = ck.tangents


def snowman(c, s, p, yaw, k, h=1.0):
    """Two and a half balls of bad attitude; solid."""
    a = math.radians(yaw); f = np.array([math.sin(a), 0, math.cos(a)]); q = np.array([math.cos(a), 0, -math.sin(a)]); p = np.asarray(p, float); hat = (ORANGE, LIME, VIOLET, AMBER)[k % 4]
    for y, r, n in ((0.55, 0.92, 9), (1.75, 0.66, 9), (2.62, 0.46, 9)):
        c.B("cloth", ball(p + UP * y * h, np.array([r, r, r * 0.9]) * h, n, 5, lambda u: rgb(SNOW) * (0.80 + 0.20 * smooth(-0.7, 0.4, u[:, 1:2])), v1=2.7 if y < 1 else math.pi))
    e = p + UP * 2.68 * h
    for g in (-1, 1):
        c.B("cloth", ball(e + (f * 0.40 + q * g * 0.17 + UP * 0.08) * h, 0.075 * h, 6, 3, INK)); c.rod(p + (UP * 1.9 + q * g * 0.5) * h, p + (UP * (2.75 if (k + g) % 3 else 1.5) + q * g * 1.35 + f * 0.25) * h, 0.045 * h, INK, 3)
    c.B("cloth", spikes([e + f * 0.38 * h], [f - UP * 0.06], [0.62 * h], [0.085 * h], ORANGE, "#ff8a3a", 5))
    c.B("cloth", spikes([e + (f * (0.42 - 0.13 * j) + UP * (0.26 + 0.13 * math.sin(j * 0.7))) * h for j in range(6)], [UP + f * (0.30 - 0.14 * j) for j in range(6)], 0.52 * h, 0.085 * h, hat, hat, 3)); c.B("paint", turned(p + UP * 2.16 * h, UP, [(0, 0.50 * h), (0.13 * h, 0.56 * h), (0.24 * h, 0.46 * h)], 9, [(ORANGE, VIOLET, LIME, ORANGE)[k % 4]])); c.B("paint", mf.box(0.24 * h, 0.72 * h, 0.07).move(0, 0, 0).rotate(y=yaw).move(*(p + (UP * 1.52 + f * 0.58 + q * 0.22) * h)), (ORANGE, VIOLET, LIME, ORANGE)[k % 4])
    s._box_row(p + UP * 1.35 * h, (1.25 * h, 2.9 * h, 1.25 * h), np.eye(3), "world", "coat_cloth_fabric")


def crossed_skis(c, p, yaw, k):
    a = math.radians(yaw); q = np.array([math.cos(a), 0, -math.sin(a)]); f = np.array([math.sin(a), 0, math.cos(a)])
    for g in (-1, 1):
        lo, hi = np.asarray(p, float) - UP * 0.5 + q * g * 0.55, np.asarray(p, float) + UP * 2.5 - q * g * 0.55; M = frame(lo, hi - lo, f); L = float(np.linalg.norm(hi - lo)); m = mf.box(0.24, 0.07, L).move(0, 0, L / 2); m.P = np.float32(m.P @ M[:3, :3].T + lo + f * g * 0.06); m.recompute_normals(smooth=False) if hasattr(m, "recompute_normals") else None; c.B("paint", m, (ORANGE, LIME, AMBER, VIOLET)[(k + (g > 0)) % 4]); c.B("paint", spikes([hi], [hi - lo + f * 0.8], [0.5], [0.14], SNOW, SNOW, 4))
    c.s._box_row(np.asarray(p, float) + UP * 0.95, (1.1, 1.9, 0.3), np.stack([q, UP, f], 1), "world", "coat_paint_metal")


def tent(c, s, p, yaw, k):
    """Polar tent, signal orange, solid."""
    m = mf.box(0.1, 0.1, 0.1); a = math.radians(yaw); f = np.array([math.sin(a), 0, math.cos(a)]); q = np.array([math.cos(a), 0, -math.sin(a)]); p = np.asarray(p, float); W, D, Hh = 2.1, 2.6, 2.5; top = [p + UP * Hh + f * D * 0.45 * g for g in (-1, 1)]; b = [p - UP * 0.4 + q * W * x + f * D * y for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    F = [([b[0], b[3], top[1], top[0]], ORANGE), ([b[2], b[1], top[0], top[1]], "#ff8a3a"), ([b[1], b[0], top[0]], AMBER), ([b[3], b[2], top[1]], AMBER)]; col = []; mid = p + UP
    for poly, cc in F:
        V = np.array(poly); I = np.array([(0, j, j + 1) for j in range(1, len(V) - 1)]); n = np.cross(V[1] - V[0], V[2] - V[0]); I = I if n @ (V.mean(0) - mid) > 0 else I[:, ::-1]; me = mf.Mesh(V, I, None, np.zeros((len(V), 2))); cel(c, me, cc); col.append(me.copy())
    s.add(mf.concat(col), c.mat["paint"], collide="mesh", visible=False); V = np.array([p + f * (D * 0.98) + q * 0.62 - UP * 0.1, p + f * (D * 0.98) - q * 0.62 - UP * 0.1, p + f * D * 0.62 + UP * 1.75]); V += f * 0.10; c.glow(mf.Mesh(V, [[0, 1, 2]], None, np.zeros((3, 2))), LIME, 0.95)
    for g in (0, 1):
        c.rod(top[g] - UP * 0.1, top[g] + UP * 1.1, 0.05, INK, 3); z = top[g] + UP * 1.05; c.B("cloth", mf.Mesh([z, z - UP * 0.5, z + q * 0.9 - UP * 0.2], [[0, 1, 2]], None, np.zeros((3, 2))), LIME)


def cabin(c, s, p, d, k):
    """A cable car with somebody in it. Solid, roof and all: air cover."""
    M = frame(p, [d[0], 0, d[2]]); R = M[:3, :3]; yaw = math.degrees(math.atan2(R[0, 2], R[2, 2])); body = (ORANGE, "#ff8a3a", AMBER)[k % 3]; W, H, L = 3.0, 2.9, 5.6; y0 = -H / 2; at = lambda x, y, z: np.asarray(p) + R @ np.array([x, y, z], float)  # noqa: E731
    cel(c, mf.box(W, H, L).move(0, y0, 0).rotate(y=yaw).move(*p), body); c.B("paint", mf.box(W + 0.5, 0.25, L + 0.5).move(0, H / 2, 0).rotate(y=yaw).move(*p), INK); c.B("cloth", mf.box(W + 0.2, 0.42, L + 0.1).move(0, H / 2 + 0.25, 0).rotate(y=yaw).move(*p), SNOW); c.B("paint", mf.box(W + 0.16, 0.34, L + 0.16).move(0, y0 - 0.1, 0).rotate(y=yaw).move(*p), INK)
    s._box_row(np.asarray(p) + UP * 0.2, (W + 0.4, H + 0.9, L + 0.4), R, "world", c.mat["paint"].name)
    for g in (-1, 1):
        c.panel(at(g * (W / 2 + 0.05), 0.05, 0), R @ [g, 0, 0], 5.0, 2.5, (3, 4, 1, 2, 0)[(k + (g > 0) * 2) % 5], tint=1.12)
        z = at(0, 0.35, g * (L / 2 + 0.05)); c.glow(mf.box(2.2, 1.1, 0.05).move(0, -0.55, 0).rotate(y=yaw).move(*z), LIME, 0.92)
        for e in (-0.5, 0.5):
            c.B("cloth", ball(at(e, 0.05, g * (L / 2 + 0.10)), (0.34, 0.34, 0.06), 8, 4, INK, d=R @ [0, 0, 1.0]))
    c.rod(np.asarray(p) + UP * H / 2, np.asarray(p) + UP * (H / 2 + 3.2), 0.13, INK, 5)


def draped(c, b, center, yaw, w, h, cell, nx=6, ny=3, flip=False, step=0.55, lift=0.05, tint=1.0):
    """One cutout picture pressed into the snow; skipped where the ground is too rough."""
    a = math.radians(yaw); f = np.array([math.sin(a), 0, math.cos(a)]); r = np.array([math.cos(a), 0, -math.sin(a)]); U, V = np.meshgrid(np.linspace(-0.5, 0.5, 2 * nx + 1), np.linspace(-0.5, 0.5, 2 * ny + 1), indexing="ij"); o = np.asarray(center, float) + U[..., None] * w * r + V[..., None] * h * f; t, tri, _, _ = b.intersect(o.reshape(-1, 3), np.tile([0, -1.0, 0], (U.size, 1)), 60.0)
    if (tri < 0).any() or (np.abs(b.fn[tri][:, 1]) < 0.72).any():
        return False
    y = (o[..., 1].reshape(-1) - t).reshape(U.shape)
    if max(np.abs(np.diff(y, axis=0)).max(), np.abs(np.diff(y, axis=1)).max()) > step:
        return False
    y2 = y[::2, ::2].copy()
    for _ in range(6):
        fine = np.empty_like(y); fine[::2, ::2] = y2; fine[1::2, ::2] = (y2[1:] + y2[:-1]) / 2; fine[:, 1::2] = (fine[:, 2::2] + fine[:, :-1:2]) / 2; low = np.maximum(y - fine, 0); y2 += np.maximum.reduce([np.pad(low, 1)[1 + i:1 + i + low.shape[0], 1 + j:1 + j + low.shape[1]] for i in (-1, 0, 1) for j in (-1, 0, 1)])[::2, ::2] * 0.6
    o2 = o[::2, ::2]; P = np.stack([o2[..., 0], y2 + lift, o2[..., 2]], -1).reshape(-1, 3); I = np.array([q for i in range(nx) for j in range(ny) for k in [i * (ny + 1) + j] for q in ((k, k + 1, k + ny + 2), (k, k + ny + 2, k + ny + 1))]); fc = np.cross(P[I[0][1]] - P[I[0][0]], P[I[0][2]] - P[I[0][0]]); I = I if fc[1] > 0 else I[:, ::-1]
    v = V[::2, ::2] + 0.5; m = mf.Mesh(P, I, np.tile([0, 1.0, 0], (len(P), 1)), c.uv(cell, U[::2, ::2] + 0.5, 1 - v if flip else v).reshape(-1, 2)); m.C[:, :3] = tint; c.parts.setdefault("snowart", []).append(m); return True


def second_coat(s, t, M):
    from mapforge.raycast import BVH
    LANE = os.path.join(ck.LANE, SLUG); out_dir = os.path.join(ck.HERE, "build", SLUG); os.makedirs(out_dir, exist_ok=True); H = lambda x, z: float(t.height_at(x, z)); r = np.random.default_rng(21)  # noqa: E731
    solid = lambda: BVH(np.concatenate([(it.collider or it.mesh).P[(it.collider or it.mesh).I] for it in s.items if it.visible or it.collide == "mesh"]).astype(np.float32))  # noqa: E731
    seen = lambda: BVH(np.concatenate([it.mesh.P[it.mesh.I] for it in s.items if it.visible]).astype(np.float32))  # noqa: E731
    old = solid(); c = ck.Coat(s, mural=art.mural_material(mf), mural_cells=(2, 4)); c.mat["snowart"] = art.decal_material(mf); hoop0 = c.hoop; c.hoop = lambda p, d, R, color, seg=14, r=0.2, rim=INK: hoop0(p, d, R, color, seg, r, rgb(rim))  # noqa: E731
    ck.merge_variants(s, [*[(M[k], M["stone_white"]) for k in ("stone_dark", "stone_o", "stone_g", "stone_l", "stone_y", "stone")], (M["trim"], M["concrete"]), (M["iron"], M["bronze"]), (M["verdigris"], M["bronze"]), (M["brine_trough"], M["brine"]), (M["cryst_a"], M["cryst_v"])])
    for it in s.items:                                                                         # everything that glows by itself becomes one material
        for k in ("amber", "cyan", "magenta"):
            if it.mat == s.material(M[k]):
                it.mesh.C[:, :3] = np.float32(np.asarray(M[k].tint[:3], float)); it.mat = s.material(c.mat["glow"]); it.shadows = False
    for l in s.env.data["lights"]:
        q = np.asarray(l["color"][:3], float); l["color"][:3] = [float(v) for v in rgb(ORANGE if q[0] > q[2] and q[0] > q[1] else GREEN if q[1] >= q[0] else "#a78bff")]
    marks = [np.asarray(q["position"], float) for q in s.ffa + [w for v in s.teams.values() for w in v] + s.pads + s.stations + [s.warmup_pt]]; loot = [np.asarray(q["position"], float) for q in s.caches]; routes = [(np.asarray(q["start"], float), np.asarray(q["end"], float), q["width"]) for q in s.check_routes]
    arcs = np.concatenate([ck.arc(p)[::3] for p in s.pads])

    def top(x, z, y=120.0):
        return y - float(old.intersect(np.array([[x, y, z]], float), np.array([[0, -1.0, 0]]), 400.0)[0][0])

    def free(x, z, rad=1.0, h=3.0, gap=8.0):
        """Ground where something small may stand: off routes, away from spawns, pads and loot, flat, nothing over it."""
        if max(abs(x), abs(z)) > 168 or any(math.hypot(x - m[0], z - m[2]) < gap + rad for m in marks) or any(math.hypot(x - m[0], z - m[2]) < 3.4 + rad for m in loot):
            return None
        for a, b, w in routes:
            e = (b - a) * [1, 0, 1]; u = np.clip(((np.array([x, 0, z]) - a) * [1, 0, 1]) @ e / max(e @ e, 1e-6), 0, 1)
            if np.linalg.norm((a + (b - a) * u - [x, 0, z])[[0, 2]]) < w / 2 + 1.2 + rad:
                return None
        y = [top(x + rad * u, z + rad * v) for u, v in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1))]
        return min(y) if max(y) - min(y) < max(0.45 * rad, 0.55) and abs(y[0] - H(x, z)) < 0.25 and y[0] > -0.6 else None
    shots = json.load(open(os.path.join(ck.LANE, "ranking", "shots", SLUG + ".json"))); view = [(np.asarray(q["position"], float), q["yaw"]) for q in shots["shots"]]; eyes = view + ck.eyes_of(s)
    ck.wall_murals(c, eyes, {M["stone_white"]: "stone", M["concrete"]: "stone", M["bronze"]: "sheet", M["brick"]: "sheet"}, tint=1.10, most=80, skip=[(*q["center"], 0.4) for q in s.scoreboards], slim=(1, 2, 3, 5, 6, 7)); ck.wall_murals(c, eyes, {M["stone_white"]: "stone"}, stone=(5, 7, 2), least=8, reach=24.0, min_w=2.4, min_h=0.6, tint=1.08, most=40)
    # the snow has fallen on everything that looks up
    for it in s.items:                                                                         # no two mats show the same page of the chart
        if it.visible and it.mat == s.material(M["path"]):
            q = it.mesh.center(); it.mesh.UV = it.mesh.UV + np.float32([2 * (int(abs(q[0]) * 7.3) % 6), 2 * (int(abs(q[2]) * 5.1) % 6)])
    n = 0
    for it in list(s.items):
        if it.visible and it.mat in [s.material(M[k]) for k in ("stone_white", "concrete", "bronze", "brick", "wood")]:
            sel = it.mesh.face_normals()[:, 1] > 0.70; m = it.mesh
            if sel.any():
                a = m.select(sel); q = m.select(~sel); it.collider = m.copy() if it.collide and it.collider is None else it.collider; it.mesh = q; a.UV = np.float32(a.P[:, [0, 2]]); a.C[:, :3] = 0.98; s.add(a, M["ground"], collide=None, shadows=False, hung=True); n += int(sel.sum())
    for it in [it for it in s.items if it.visible and it.mesh.nt == 0]:
        it.visible = False
        if not it.collide:
            s.items.remove(it)
    print("  snow on %d faces" % n)
    P, L = [], []                                                                              # icicles under the copings
    for a, b, h in CAPS:
        d = float(np.linalg.norm(b - a))
        if h > 1.2 and max(abs(a[0]), abs(a[2])) < 176:
            u = np.arange(0.15, d, 0.42); u = u + r.uniform(-0.12, 0.12, len(u)); keep = nz.fbm2(a[0] / 7 + u / 4.5, a[2] / 7 + u / 9.0, 2, seed=5) > 0.02; P += [a + (b - a) * v / d for v in u[keep]]; L += list(r.uniform(0.18, 0.55, keep.sum()) * min(1.7, h / 2.2))
    k = r.permutation(len(P))[:640]; P, L = np.array(P)[k], np.array(L)[k]; c.B("cloth", spikes(P, np.tile([0, -1.0, 0], (len(P), 1)), L, 0.055 + 0.07 * L, "#e9edff", "#9fb4ff", 3)); print("  icicles: %d" % len(P))
    # pictures in the snow: in front of every spawn, and the trail of whoever is up there at the telescope
    b = seen(); put = []
    for p, w in eyes:
        a = math.radians(w); f = np.array([math.sin(a), 0, math.cos(a)]); g = np.array([math.cos(a), 0, -math.sin(a)])
        for d, o, st in [(d, o, st) for st in (0.34, 0.7, 1.0) for d in (6.5, 8.0, 9.5, 11.5) for o in (0, 2.5, -2.5)]:
            v = p + f * d + g * o
            if any(np.linalg.norm((v - q)[[0, 2]]) < 9.5 for q in put):
                break
            if draped(c, b, v + UP * 1.5, w, 9.2, 4.6, (0, 5, 1, 6, 2, 0, 5, 1, 6, 4)[len(put) % 10], 7, 4, step=st):
                put.append(v); break
    print("  pictures in the snow: %d" % len(put))
    path = ck.spline([(-128, 0, -104), (-92, 0, -40), (-60, 0, 10), (-34, 0, 62), (-46, 0, 104), (-52, 0, 140), (-58, 0, 176)], 1.0); T = tan(path); k = 0
    for i in range(4, len(path) - 4, 13):
        q = np.array([T[i][2], 0, -T[i][0]]); p = path[i] + q * (3.0 if k % 2 else -3.0); yaw = math.degrees(math.atan2(T[i][0], T[i][2])) - 90; k += bool(draped(c, b, p + UP * 40, yaw, 11.5, 5.75, 3, 8, 4, flip=k % 2 == 0, step=1.3))
    print("  footprints: %d" % k); yeti(c, t); telescope(c, s, t)
    # frozen puddles with the aurora in them
    n = 0
    for x, z in [(p + np.array([math.sin(math.radians(w + g)), 0, math.cos(math.radians(w + g))]) * d)[[0, 2]] for p, w in eyes for g, d in ((24, 9), (-26, 13), (8, 19))]:
        a = np.linspace(0, 2 * math.pi, 15)[:-1]; R = 2.2 * (1 + 0.22 * np.sin(2 * a + x) + 0.16 * np.sin(3 * a + z)); q = np.stack([x + 1.5 * R * np.cos(a), z + R * np.sin(a)], 1); y = np.array([top(u, v) for u, v in q] + [top(x, z)])
        if n < 26 and np.ptp(y) < 0.26 and abs(y[-1] - H(x, z)) < 0.2 and all(math.hypot(x - m[0], z - m[2]) > 3.5 for m in marks) and all(np.linalg.norm(np.array([x, z]) - w) > 11 for w in getattr(second_coat, "wet", [])):
            second_coat.wet = getattr(second_coat, "wet", []) + [np.array([x, z])]; pool(c, x, z, y.max() + 0.03, 2.2, 1.5, x, [(1.0, "#e4e9ff", (0, 0)), (0.92, "#2c1c86", (0, 0)), (0.64, "#18b765", (0.10, 0.12)), (0.36, "#a4ff6a", (0.16, 0.20))]); n += 1
    print("  puddles: %d" % n)
    # rink: the lake round the orrery is black ice between the cracks
    for k in range(28):
        a = 2 * math.pi * (k + 0.5) / 28; R0, R1 = 23.4, 26.4 + 0.3 * math.sin(k * 2.1); w = 2 * math.pi / 28 * 0.44; V = np.array([[q * math.sin(a + g), -0.972, q * math.cos(a + g)] for q, g in ((R0, -w), (R1, -w * 0.93), (R1, w * 0.95), (R0, w))]); c.B("glow", ck.quads_mesh(V[None], np.array([rgb(("#2c1c86", "#3a27a4", "#17a35f", "#2c1c86", "#54e08a", "#3a27a4", "#17a35f")[k % 7])])))
    # people and gear in front of the spawns
    men = tents = skis = lit = 0; spots = []
    clear = lambda x, z, d: all(math.hypot(x - q[0], z - q[1]) > d for q in spots)  # noqa: E731
    for p, yaw in eyes[:8] + ck.eyes_of(s)[:len(s.ffa)] + ck.eyes_of(s)[len(s.ffa)::3]:
        a = math.radians(yaw); f = np.array([math.sin(a), 0, math.cos(a)]); q = np.array([math.cos(a), 0, -math.sin(a)])
        for d, g, what in ((11, 5.5, 0), (12, -6.5, 1), (17, 8, 0), (15, -3.5, 0), (18, -10, 2), (24, 6, 1), (24, 12, 2), (13, 9, 1), (21, -5, 0)):
            v = p + f * d + q * g; rad = (0.9, 0.8, 2.9)[what]; y = free(v[0], v[2], rad) if clear(v[0], v[2], (5.0, 6.0, 9.0)[what]) and (men, skis, tents)[what] < (20, 16, 8)[what] else None
            if y is None or abs(y - p[1]) > 7:
                continue
            if what == 0:
                snowman(c, s, (v[0], y - 0.15, v[2]), yaw + 180 + r.uniform(-30, 30), men, r.uniform(0.9, 1.15)); men += 1
            elif what == 1:
                crossed_skis(c, (v[0], y, v[2]), yaw + r.uniform(-25, 25), skis); skis += 1
            else:
                tent(c, s, (v[0], y, v[2]), yaw + 180 + r.uniform(-50, 50), tents); tents += 1
            spots.append((v[0], v[2]))
        for d in (14, 18, 23):                                                                # a string of bulbs on two masts
            e = [p + f * (d + g) + q * 8.5 * (1 if g > 0 else -1) for g in (-1.5, 1.5)]; y = [free(v[0], v[2], 0.6) for v in e]
            if lit < 16 and None not in y and max(y) - p[1] < 4 and all(clear(v[0], v[2], 4.0) for v in e) and not any(math.hypot(e[0][0] - w[0], e[0][2] - w[1]) < 20 for w in getattr(second_coat, "masts", [])):
                P = [np.array([v[0], h + 6.4, v[2]]) for v, h in zip(e, y)]; second_coat.masts = getattr(second_coat, "masts", []) + [(e[0][0], e[0][2])]
                for v, h in zip(P, y):
                    c.rod([v[0], h - 0.4, v[2]], v + UP * 0.3, 0.13, ORANGE, 5, "box"); c.bead(v + UP * 0.55, 0.26, LIME); spots.append((v[0], v[2]))
                c.bulbs(P[0], P[1], 1.5, [AMBER, LIME, ORANGE, "#c9b8ff"], 1.5, 0.16); lit += 1; break
    print("  %d snowmen, %d crossed skis, %d tents, %d strings of bulbs" % (men, skis, tents, lit))
    # a ski lift that only goes round: masts off the routes, orange cabins to hide behind in the air
    post = []
    for k in range(8):
        best = None
        for da in (0, 3, -3, 6, -6, 9, -9, 12, -12):
            for R in (98, 92, 104, 86, 110):
                a = math.radians(22.5 + 45 * k + da); x, z = R * math.sin(a), R * math.cos(a); y = free(x, z, 1.2)
                if y is not None and np.linalg.norm(arcs[:, [0, 2]] - [x, z], axis=1).min() > 9 and clear(x, z, 5):
                    best = (x, y, z); break
            if best:
                break
        if best:
            post.append(np.array(best))
    print("  lift masts: %d of 8" % len(post)); tips = [p + UP * (25.0 + 2.5 * (k % 2)) for k, p in enumerate(post)]; seats = 0
    for k, (p, e) in enumerate(zip(post, tips)):
        q = unit(np.cross(tips[(k + 1) % len(tips)] - tips[k - 1], UP)); c.rod(p - UP * 0.8, e + UP * 1.2, 0.55, INK, 8, "box", r1=0.34); c.rod(e - q * 2.6, e + q * 2.6, 0.30, ORANGE, 5, "box"); c.bead(e + UP * 1.8, 0.5, LIME); s._box_row(e, (0.5, 0.5, 5.2), frame(e, q)[:3, :3], "world", c.mat["paint"].name) if False else None; c.B("cloth", ball(p + UP * 0.05, (1.7, 1.7, 0.55), 9, 3, SNOW, v1=1.57))
        nxt = tips[(k + 1) % len(tips)]; Q = ck.sagging(e, nxt, 3.4, 24); c.cable(e, nxt, 3.4, 0.07, 12, rgb(INK))
        for j in range(1, 24, 2):
            c.bead(Q[j] - UP * 0.25, 0.22, (ORANGE, LIME)[(j // 2 + k) % 2])
        for j in (7, 17):
            m = Q[j] - UP * 4.65; g = (nxt - e)
            if np.linalg.norm(arcs - m, axis=1).min() > 9.0 and (old.intersect((m + [0, 3, 0])[None], np.array([[0, -1.0, 0]]), 12.0)[1] < 0).all():
                cabin(c, s, m, g, seats); seats += 1
    print("  cabins: %d" % seats)
    c.line("DOWN THE BARREL", [(96, 15, -62), (64, 22, -20), (34, 31, 16), (8, 35.0, 40), (0, 35.8, 56), (0, 36.5, 90), (0, 37.3, 124), (-3, 37.4, 140), (-15, 36.0, 153), (-36, 31, 157), (-62, 24, 146), (-86, 19, 124)], ORANGE, 4.4, 24.0, 8, first=8, r=0.24)
    c.line("CURTAIN CALL", [(152, 24, 66), (112, 34, 40), (66, 30, 50), (30, 20, 74), (0, 17.5, 84), (-30, 20, 74), (-66, 30, 50), (-112, 34, 40), (-152, 24, 66)], LIME, 4.4, 28.0, 8, first=8, r=0.24)
    a = np.radians(np.linspace(100, 340, 26)); c.line("BLACK ICE", [(q * math.sin(w), h, q * math.cos(w)) for w, q, h in zip(a, np.linspace(120, 46, 26), 14 + 5 * np.sin(np.linspace(0, 9, 26)) + np.linspace(10, 12, 26))], "#c9b8ff", 4.4, 28.0, 8, first=8, r=0.24)
    c.flush(("paint", "cloth", "mural"))
    rooms.rooms(s, M)
    if "--rooms-dry" in sys.argv:
        sys.exit("dry run ends here: %d triangles in view" % sum(it.mesh.nt for it in s.items if it.visible))
    if "--no-ao" not in sys.argv:                                                             # shade between things is violet here, never gray
        rows = [it for it in s.items if it.visible]; before = [it.mesh.C[:, :3].copy() for it in rows]; s.bake_ao(rays=14, radius=3.0, strength=0.60, floor=0.45)
        for it, q in zip(rows, before):
            k = np.clip((it.mesh.C[:, :3] / np.maximum(q, 1e-4)).mean(1, keepdims=True), 0, 1); it.mesh.C[:, :3] = q * (k + (1 - k) * np.float32([0.55, 0.45, 0.92]))
    c.flush(("mirror", "snowart", "glow", "air"))
    bad = ck.clearance(c); print("clearance:", "PASS" if not bad else "\n  ".join(["FAIL"] + bad)); sky = os.path.join(out_dir, "panorama.jpg")
    if "--keep-sky" not in sys.argv or not os.path.exists(sky):
        art.paint_sky(sky)
    out, errors = ck.finish(s, SLUG, sky)
    errors += rooms.slim(out)
    from mapforge.mapdata import MapData
    for row in ck.line_check(c, MapData(out).collision_bvh()):
        print(" ", row)
    same = ck.only_added(os.path.join(LANE, "backup", "forge-starwell.20261222_1900"), out)
    more = [dict(name="b0-peek", position=[34, 4.0, -66], yaw=342, pitch=-10, fov=85), dict(name="b1-barrel", position=[7, 34, 26], yaw=352, pitch=-6, fov=80), dict(name="b2-inside", position=[0, 36.8, 92], yaw=0, pitch=0, fov=80), dict(name="b4-yeti", position=[34, 46, 78], yaw=344, pitch=-8, fov=70), dict(name="b3-high", position=[-112, 52, -70], yaw=48, pitch=8, fov=88)]
    json.dump(dict(shots, shots=shots["shots"] + [dict(q, kind="view") for q in more]), open(os.path.join(LANE, "shots.json"), "w"))
    if "--look" in sys.argv:
        ck.previews(out, shots["shots"] + more, os.path.join(LANE, "proof", "look"), 800, 450, [a[7:] for a in sys.argv if a.startswith("--only=")] or None)
    if "--install" in sys.argv:
        if errors or bad or not same:
            sys.exit("not installed: the checks above failed")
        ck.install(out, SLUG)


if __name__ == "__main__":
    build()
