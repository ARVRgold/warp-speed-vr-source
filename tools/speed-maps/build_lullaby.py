#!/usr/bin/env python3
"""LULLABY — a duet music box at beetle scale (forge:lullaby).

Copy of campaign/mapforge/maps/lullaby/build.py for the second coat: everything that can be touched is built line by line as before,
coat_lullaby.py only adds. THE NURSERY AT THREE IN THE MORNING: the box stands in a crib under a mobile of hand-sewn monsters.
    coat_run.sh python3 build_lullaby.py [--look] [--only=<shot>] [--no-ao] [--keep-sky] [--install]

Scale: 1 real mm = 0.4 m. The 210 x 150 m chest has a floor at y=0 and a rim at y=19.
Paired starts share route timings. The trays, salon displays and movement fixtures identify each half.
"""
import math
import os
import sys

sys.path.insert(0, os.path.expanduser("~/ashfall/tools/mapforge"))
import numpy as np
import mapforge as mf

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import coat_lullaby as coat

BLOCKOUT = False
LEGS, DRUMS, BARRELS = [], [], []                 # places of things that get a new skin

W, D, T = 105.0, 75.0, 3.0
RIM, BASE, TABLE = 19.0, -36.0, -40.0
PART_X, PART_T, PART_H = 69.0, 1.6, 9.5
SALON_Z = 28.0
FLANK_Z = 46.0
TRAY_Y, TRAY_Z = 8.0, 25.0
DECK_Y = 13.5
DRUM_Z, DRUM_Y, DRUM_R, DRUM_HL = 52.0, 12.0, 6.5, 28.0
COMB_Z0, COMB_Z1, COMB_H = 30.5, 36.5, 8.5
GOV = (48.0, 57.0)
GOV_BRIDGE = 21.0
BARREL = (-48.0, 57.0)
BEARINGS = (-30.2, 0.0, 30.2)
DAIS_R, DAIS_H = 13.5, 2.2

rng = np.random.default_rng(7)

# ----------------------------------------------------------------------------------------------- materials
from mapforge import texgen as _tg


def lullaby_brush(size=256, seed=0):
    """A shared satin finish with fine variation in albedo and no ridged normal."""
    x, y = _tg.nz.grid(size)
    grain = _tg.nz.fbm2(x * 2, y * 6, 3, seed=seed, period=2) * .5 + .5
    cloud = _tg.n01(size, 3, 3, seed + 1)
    return _tg.out(np.repeat((.70 + .16 * grain + .14 * cloud)[..., None], 3, axis=2),
                   None, .80 + .2 * cloud, 1.0)


def lullaby_veneer_r2(size=512, seed=0):
    """Seamless long grain. Plank boundaries are drawn by the builder where boards actually meet."""
    x, y = _tg.nz.grid(size)
    curl = _tg.nz.tile_fbm(size, 4, 3, seed=seed)
    grain = _tg.nz.fbm2(x * 2, (y + .019 * curl) * 12, 3, seed=seed + 1, period=2) * .5 + .5
    bands = .5 + .5 * np.sin(2 * np.pi * (y * 12 + .5 * curl))
    value = .73 + .19 * grain + .032 * bands + .075 * curl
    return _tg.out(np.repeat(value[..., None], 3, axis=2), None, .86 + .12 * grain, 0)


def lullaby_cloth(size=256, seed=0):
    """Soft directional nap. A faint weave reads only at arm's length."""
    x, y = _tg.nz.grid(size)
    cloud = _tg.n01(size, 4, 3, seed)
    nap = _tg.nz.fbm2(x * 8, y * 4, 3, seed=seed + 1, period=4) * .5 + .5
    weave = np.cos(2 * np.pi * 24 * x) * np.cos(2 * np.pi * 24 * y)
    value = .83 + .105 * cloud + .06 * nap + .007 * weave
    return _tg.out(np.repeat(value[..., None], 3, axis=2), None, .90 + .06 * cloud, 0)


def lullaby_brass_r3(size=512, seed=0):
    """Polished brass: metre-scale tarnish clouds and soft polish streaks; nothing finer than ~1/40 tile."""
    x, y = _tg.nz.grid(size)
    cloud = _tg.n01(size, 2, 4, seed)
    patch = _tg.n01(size, 5, 3, seed + 3)
    polish = _tg.nz.fbm2(x * 1.5, y * 9, 3, seed=seed + 1, period=1.5) * .5 + .5
    value = .80 + .12 * cloud + .07 * polish - .10 * _tg.smooth(.62, .9, patch)
    rough = .80 + .35 * _tg.smooth(.55, .9, patch) + .15 * (1 - polish)
    return _tg.out(np.repeat(value[..., None], 3, axis=2), cloud * .4 + polish * .2, rough, 1.0)


def lullaby_velvet_r3(size=512, seed=0):
    """Crushed velvet: pile direction changes in 0.5-2 m patches, a faint weave that stays under the S1 cap."""
    x, y = _tg.nz.grid(size)
    crush = _tg.n01(size, 3, 4, seed, warp=1.4)
    nap = _tg.nz.fbm2(x * 6, y * 3, 3, seed=seed + 1, period=3) * .5 + .5
    weave = np.cos(2 * np.pi * 40 * x) * np.cos(2 * np.pi * 40 * y)
    value = .60 + .30 * crush + .12 * nap + .025 * weave
    return _tg.out(np.repeat(value[..., None], 3, axis=2), crush * .8 + nap * .2, .82 + .14 * (1 - crush), 0)


def lullaby_walnut_r4(size=512, seed=0):
    """Figured walnut veneer: long straight grain along u, soft irregular figure, metre-scale colour clouds."""
    x, y = _tg.nz.grid(size)
    curl = _tg.nz.tile_fbm(size, 2, 3, seed=seed)
    figure = _tg.nz.fbm2(x * 2, (y + .05 * curl) * 5, 3, seed=seed + 4, period=1) * .5 + .5
    grain = _tg.nz.fbm2(x * 2, (y + .01 * curl) * 30, 3, seed=seed + 1, period=1) * .5 + .5
    cloud = _tg.n01(size, 2, 3, seed + 2)
    value = .62 + .10 * figure + .16 * grain + .14 * cloud
    return _tg.out(np.repeat(value[..., None], 3, axis=2), grain * .5 + figure * .2, .80 + .2 * grain, 0)


_tg.GENERATORS["lullaby_cloth"] = lullaby_cloth
_tg.GENERATORS["lullaby_brush"] = lullaby_brush
_tg.GENERATORS["lullaby_veneer_r2"] = lullaby_veneer_r2
_tg.GENERATORS["lullaby_brass_r3"] = lullaby_brass_r3
_tg.GENERATORS["lullaby_velvet_r3"] = lullaby_velvet_r3
_tg.GENERATORS["lullaby_walnut_r4"] = lullaby_walnut_r4


def make_mats():
    m = mf.mat
    wood = mf.Material("walnut_wood", "lullaby_walnut_r4", tile=9, size=512, tint="#8763d8",
                       roughness=.48, normal=.12, bump=.6)
    metal = mf.Material("brass_metal", "lullaby_brass_r3", tile=6, size=512, tint="#ffc64e",
                        metallic=.16, roughness=.40, normal=.10, bump=.5)
    cloth = mf.Material("velvet_crimson", "lullaby_velvet_r3", tint="#e23560", tile=5,
                        size=512, roughness=.92, normal=.30, bump=.7)
    paint = m.painted_metal(name="iron_metal", color="#7a55cf", metal_color="#d9cbfb", wear=.16, panels=1,
                           rivets=False, tile=5, size=256, roughness=.58, metallic=.0, normal=.3)
    satin_tex = mf.Material("satin_cream", "lullaby_velvet_r3", tint="#ead6b6", tile=6, size=512,
                            roughness=.55, normal=.18, bump=.5)
    mats = dict(
        walnut=wood,
        satinwood=wood.variant("satinwood_wood", tint="#ffe9d6", roughness=.44),
        velvet=[cloth, cloth.variant("velvet_midnight", tint="#5d55e6")],
        satin=satin_tex,
        brass=metal,
        steel=metal.variant("steel_metal", tint="#e6dcff", metallic=.16, roughness=.44),
        iron=paint,
        porcelain=m.flat("#fff4ea", roughness=.30, name="porcelain_stone"),
        mirror=m.flat("#d6c8ff", roughness=.06, metallic=.70, name="mirror_glass"),
        pearl=m.flat("#fff4ea", roughness=.24, name="pearl_stone"),
        teak=wood.variant("teak_wood", tint="#9a7456", tile=40, roughness=.6),
        leaves=m.flat("#ffffff", roughness=.95, name="backdrop_leaves"),
        lawn=mf.Material("garden_distance", None, tint="#ffffff", unshaded=True),
        gem=[m.neon("#e8203f", .95, name="gem_crimson"), m.neon("#3f74ff", .95, name="gem_midnight")],
    )
    if BLOCKOUT:
        for field, value in mats.items():
            if field in ("velvet", "gem"):
                mats[field] = [m.flat(v.tint, .8, name=v.name) for v in value]
            elif value.gen:
                mats[field] = m.flat(value.tint, .65, name=value.name)
    mats.update(wood_white=wood.variant("nursery_wood", tint="#ffffff", roughness=.5), metal_white=metal.variant("toy_metal", tint="#ffffff"), velvet_white=cloth.variant("velvet_fabric", tint="#ffffff"))
    return mats


MAT = make_mats()


# ----------------------------------------------------------------------------------------------- helpers
def panel(o, u, v, nu, nv, normal):
    """Grid quad o + i/nu*u + j/nv*v with the visible side facing `normal` (gives AO resolution)."""
    o, u, v, n = (np.asarray(a, np.float64) for a in (o, u, v, normal))
    nu, nv = max(1, int(nu)), max(1, int(nv))
    I_, J_ = np.meshgrid(np.arange(nu + 1), np.arange(nv + 1), indexing="ij")
    P = (o + (I_ / nu)[..., None] * u + (J_ / nv)[..., None] * v).reshape(-1, 3)
    UV = np.stack([I_ * np.linalg.norm(u) / nu, J_ * np.linalg.norm(v) / nv], -1).reshape(-1, 2)
    tris = []
    for a in range(nu):
        for b in range(nv):
            p0, p1, p2, p3 = a * (nv + 1) + b, (a + 1) * (nv + 1) + b, (a + 1) * (nv + 1) + b + 1, a * (nv + 1) + b + 1
            tris += [(p0, p1, p2), (p0, p2, p3)]
    I = np.array(tris, np.int64)
    fn = np.cross(P[I[0, 1]] - P[I[0, 0]], P[I[0, 2]] - P[I[0, 0]])
    if np.dot(fn, n) < 0:
        I = I[:, ::-1].copy()
    return mf.Mesh(P, I, np.repeat(n[None] / np.linalg.norm(n), len(P), 0), UV)


def floor_panel(x0, z0, x1, z1, y=0.0, cell=2.0, quilt=0.0, period=4.0):
    m = panel((x0, y, z0), (x1 - x0, 0, 0), (0, 0, z1 - z0), (x1 - x0) / cell, (z1 - z0) / cell, (0, 1, 0))
    if quilt:   # tufted lining: darker buttons on a diamond grid (vertex colour, free at runtime)
        u = np.cos(np.pi * (m.P[:, 0] + m.P[:, 2]) / period) * np.cos(np.pi * (m.P[:, 0] - m.P[:, 2]) / period)
        m.C[:, :3] *= (1.0 - quilt * np.clip(u, 0, 1))[:, None].astype(np.float32)
    return m


def parquet(x0, z0, x1, z1, y=0.0, board_w=1.4, board_l=8.4, seed=0, sub=3.6, tones=((1, 1, 1), (.9, .86, .82), (1.06, 1.02, .96))):
    """Staggered boards along X, each with its own tone and grain offset (large-scale variation instead of fine
    texture, LESSONS B5/S1). Subdivided every ~2.4 m so the AO bake has vertices."""
    r = np.random.default_rng(seed)
    out = []
    z = z0
    row = 0
    while z < z1 - 1e-6:
        w = min(board_w, z1 - z)
        x = x0 - (row * 0.37 % 1.0) * board_l
        while x < x1 - 1e-6:
            a, b = max(x, x0), min(x + board_l, x1)
            if b - a > .05:
                m = panel((a, y, z), (b - a, 0, 0), (0, 0, w), math.ceil((b - a) / sub), 1, (0, 1, 0))
                m.UV += r.uniform(0, 9, 2)
                t = np.asarray(tones[int(r.integers(len(tones)))]) * r.uniform(.94, 1.05)
                m.C[:, :3] *= t.astype(np.float32)
                out.append(m)
            x += board_l
        z += w
        row += 1
    return mf.concat(out)


def arched_poly(L, H, doors, seg=10):
    """Wall outline in (s, y): length L, height H, round-topped doors [(centre, width, height)]."""
    pts = [(0.0, 0.0)]
    for c, w, h in sorted(doors):
        x0, x1, r = c - w / 2, c + w / 2, w / 2
        spring = h - r
        pts += [(x0, 0.0), (x0, spring)]
        for k in range(1, seg):
            t = math.pi - math.pi * k / seg
            pts.append((c + r * math.cos(t), spring + r * math.sin(t)))
        pts += [(x1, spring), (x1, 0.0)]
    pts += [(L, 0.0), (L, H), (0.0, H)]
    return pts


def arched_wall_z(x, z0, z1, H, thick, doors_z):
    """Arched wall running along Z at x (doors given as (z_centre, width, height))."""
    L = z1 - z0
    poly = arched_poly(L, H, [(z1 - zc, w, h) for zc, w, h in doors_z])
    m = mf.extrude_xy(poly, thick)            # along local +x, thickness along z
    m.rotate(y=90)                            # local +x -> world -z
    m.move(x, 0, z1)
    return m


def gear_poly(r, teeth, depth, phase=0.0):
    pts = []
    da = 2 * math.pi / teeth
    for k in range(teeth):
        a = phase + k * da
        for f, rr in ((0.0, r - depth), (0.18, r), (0.47, r), (0.65, r - depth)):
            pts.append((rr * math.cos(a + f * da), rr * math.sin(a + f * da)))
    return pts


def gear(r, teeth, thick, depth=0.45, holes=0, hole_r=None, phase=0.0):
    hs = []
    if holes:
        hr = hole_r or r * 0.2
        for k in range(holes):
            a = 2 * math.pi * k / holes + 0.3
            cx, cz = r * 0.55 * math.cos(a), r * 0.55 * math.sin(a)
            hs.append([(cx + hr * math.cos(t), cz + hr * math.sin(t)) for t in np.linspace(2 * math.pi, 0, 14, endpoint=False)])
    return mf.prism(gear_poly(r, teeth, depth, phase), thick, holes=hs)


def lying_x(mesh_upright):
    """Upright (axis +y, standing on 0..h) mesh -> axis along X, centred on the origin."""
    h = mesh_upright.bounds()[1][1]
    return mesh_upright.move(0, -h / 2, 0).rotate(z=90)


def lying_z(mesh_upright):
    h = mesh_upright.bounds()[1][1]
    return mesh_upright.move(0, -h / 2, 0).rotate(x=90)


def jit(mesh, a=0.06, seed=None):
    return mesh.jitter_color(a, seed=int(rng.integers(1 << 30)) if seed is None else seed, per="vertex")


def grime(mesh, y0=0.0, y1=6.0, low=0.82):
    """Darker toward the floor (dust and handling), full value above y1."""
    return mesh.gradient((low, low * 0.98, low * 0.95), (1.0, 1.0, 1.0), y0, y1)


# ----------------------------------------------------------------------------------------------- the case
def build_case(s):
    wal, sat = MAT["walnut"], MAT["satinwood"]
    # floor lining (render panels; one box collider below)
    s.add(coat.gingham(-W, -D, -PART_X, D, 0.0, 0), MAT["velvet_white"], collide=None, shadows=False)
    s.add(coat.gingham(PART_X, -D, W, D, 0.0, 1), MAT["velvet_white"], collide=None, shadows=False)
    s.add(coat.boards(-PART_X, -SALON_Z, PART_X, SALON_Z, 2.8, 4.6, coat.SALON), MAT["wood_white"], collide=None, shadows=False)
    s.add(coat.boards(-PART_X, SALON_Z, PART_X, D, 3.0, 5.8, coat.WORKS), MAT["wood_white"], collide=None, shadows=False)
    s.add(coat.boards(-PART_X, -D, PART_X, -SALON_Z, 3.0, 5.8, coat.WORKS), MAT["wood_white"], collide=None, shadows=False)
    # brass seam strips where the satin meets the movement floors (tiny raised trims, no z-fight)
    for z in (SALON_Z, -SALON_Z):
        s.add(mf.box(2 * PART_X, 0.06, 0.5).move(0, 0, z), MAT["brass"], collide=None, shadows=False)
    s.box_collider((0, -1, 0), (2 * W + 2.2, 2, 2 * D + 2.2), name="floor_wood")
    # the inner walls are wallpapered by coat_lullaby.wallpaper()
    # Match the visible outer wood with a body-only skin. Inner walls and the rim remain handholds.
    outer_low = -16.0
    outer_top = RIM - .36
    shell_y = (outer_top + outer_low) / 2
    shell_h = outer_top - outer_low
    for z, nz in ((D, 1), (-D, -1)):
        zc = z + nz * T / 2
        s.add(panel((-W - T, RIM, z if nz > 0 else z - T), (2 * (W + T), 0, 0), (0, 0, T), 30, 1, (0, 1, 0)), wal,
              collide=None)
        s.add(jit(panel((-W - T, BASE, z + nz * T), (2 * (W + T), 0, 0), (0, RIM - BASE, 0), 24, 8, (0, 0, nz))), wal,
              collide=None, shadows=False)
        s.box_collider((0, RIM / 2 - 0.2, z + nz * 0.60), (2 * (W + T), RIM + 0.4, 1.20), name="case_wood")
        s.box_collider((0, RIM - .18, zc), (2 * (W + T), .36, T), name="rim_wood")
        s.box_collider((0, shell_y, z + nz * (T - .11)), (2 * (W + T), shell_h, .22),
                       layer="player", name="case_outer_wood")
    for x, nx in ((-W, -1), (W, 1)):
        xc = x + nx * T / 2
        s.add(panel((x if nx > 0 else x - T, RIM, -D), (T, 0, 0), (0, 0, 2 * D), 1, 20, (0, 1, 0)), wal, collide=None)
        s.add(jit(panel((x + nx * T, BASE, -D - T), (0, 0, 2 * (D + T)), (0, RIM - BASE, 0), 18, 8, (nx, 0, 0))), wal,
              collide=None)
        s.box_collider((x + nx * 0.60, RIM / 2 - 0.2, 0), (1.20, RIM + 0.4, 2 * D), name="case_wood")
        s.box_collider((xc, RIM - .18, 0), (T, .36, 2 * D), name="rim_wood")
        s.box_collider((x + nx * (T - .11), shell_y, 0), (.22, shell_h, 2 * (D + T) - .44),
                       layer="player", name="case_outer_wood")
    # inlaid satinwood stringing near the top of the inner walls + brass bead on the inner rim edge (hand lip)
    for z, nz in ((D, -1), (-D, 1)):
        bead = lying_x(mf.cylinder(0.26, 2 * W + 2 * T, 10)).move(0, RIM, z + nz * 0.05)
        s.add(bead, MAT["brass"], collide="mesh", shadows=False)
    for x, nx in ((-W, 1), (W, -1)):
        bead = lying_z(mf.cylinder(0.26, 2 * D, 10)).move(x + nx * 0.05, RIM, 0)
        s.add(bead, MAT["brass"], collide="mesh", shadows=False)
    # exterior: plinth, top moulding, pilasters (marquetry frame strips), ball feet
    s.add(mf.box(2 * (W + T) + 2.4, 3.2, 2 * (D + T) + 2.4, bevel=.3).move(0, BASE, 0),
          wal, collide=None, shadows=False)
    for z in (D + T + 0.25, -D - T - 0.25):        # top moulding ring (outside only)
        s.add(mf.box(2 * (W + T) + 1.0, 0.9, 0.5, bevel=0.15).move(0, RIM - 1.6, z), wal, collide=None)
    for x in (W + T + 0.25, -W - T - 0.25):
        s.add(mf.box(0.5, 0.9, 2 * (D + T), bevel=0.15).move(x, RIM - 1.6, 0), wal, collide=None)
    for xs in np.linspace(-W - T, W + T, 7)[1:-1]:
        for z, nz in ((D + T, 1), (-D - T, -1)):
            s.add(mf.box(1.2, RIM - BASE - 5.5, 0.16).move(xs, BASE + 3.2, z + nz * 0.08), sat, collide=None, shadows=False)
    for zs in np.linspace(-D - T, D + T, 5)[1:-1]:
        for x, nx in ((W + T, 1), (-W - T, -1)):
            s.add(mf.box(0.16, RIM - BASE - 5.5, 1.2).move(x + nx * 0.08, BASE + 3.2, zs), sat, collide=None, shadows=False)
    for sx in (-1, 1):
        for sz in (-1, 1):
            # brass corner protectors over the rim corners
            s.add(mf.box(4.4, 0.45, 4.4, bevel=0.1).move(sx * (W + T / 2 + 0.2), RIM, sz * (D + T / 2 + 0.2)),
                  MAT["brass"], collide="box")
    # lid hinges (lid lifted off, the knuckles remain) on the north rim; clasp on the south rim
    for hx in (-63.0, 57.0):
        kn = lying_x(mf.cylinder(1.15, 9.0, 16)).move(hx, RIM + 0.95, D + T - 0.6)
        s.add(kn, MAT["brass"], collide="convex")
        s.add(mf.box(9.0, 0.16, 2.3).move(hx, RIM, D + 1.2), MAT["brass"], collide=None)
        for dx in (-3, 0, 3):
            s.add(mf.cylinder(0.32, 0.1, 10).move(hx + dx, RIM + 0.16, D + 1.0), MAT["steel"], collide=None, shadows=False)
        s.add(lying_x(mf.cylinder(0.45, 9.8, 10)).move(hx, RIM + .95, D + T - .60), MAT["steel"], collide=None, shadows=False, hung=True)
    # folded brass lid stays lying on the east and west rims (break the 100 m rim lines; 2 m hang-and-peek cover)
    for sx in (-1, 1):
        xr = sx * (W + T / 2)
        for dz, h in ((-3.2, 2.2), (3.2, 1.6)):
            s.add(mf.beam((xr, RIM, dz - 3.0 * (1 if dz > 0 else -1)), (xr, RIM + h, dz), 0.7, 0.35), MAT["brass"],
                  collide="box")
        s.add(mf.beam((xr, RIM + 2.2, -3.2), (xr, RIM + 1.6, 3.2), 0.7, 0.35), MAT["brass"], collide="box")
        s.add(lying_x(mf.cylinder(0.55, 0.9, 12)).move(xr, RIM + 2.2, -3.2), MAT["steel"], collide="convex", shadows=False)
        s.add(mf.box(2.0, 0.2, 2.6).move(xr, RIM, -6.4), MAT["brass"], collide=None)
        s.add(mf.box(2.0, 0.2, 2.6).move(xr, RIM, 6.4), MAT["brass"], collide=None)
    hasp = mf.torus(1.7, 0.32, 20, 8, arc=180).rotate(y=90).rotate(x=-90)
    s.add(hasp.move(0, RIM + 0.15, -D - 1.4), MAT["brass"], collide="mesh")
    s.add(mf.box(6.0, 0.18, 2.6).move(0, RIM, -D - 1.5), MAT["brass"], collide=None)
    s.add(mf.box(4.6, 5.2, 0.3, bevel=0.06).move(0, RIM - 5.6, -D - T - .15), MAT["brass"], collide=None, shadows=False)


def build_key(s):
    """The winding bow is attached to the exterior shaft below the recovery plane."""
    kx, ky, kz = 24, -16, -D - T
    br = MAT["brass"]
    s.add(lying_z(mf.cylinder(1.03, 9.8, 16)).move(kx, ky, kz - 4.7), br, collide=None, shadows=False)
    s.add(lying_z(mf.cylinder(1.78, 1.4, 18)).move(kx, ky, kz - .60), br, collide=None, shadows=False)
    s.add(lying_z(mf.cylinder(1.80, 1.36, 16)).move(kx, ky, kz - 9.55), br, collide=None, shadows=False)
    for side in (-1, 1):
        a = np.linspace(0, 2 * np.pi, 32, endpoint=False)
        outer = [(side * (3.55 + 3.05 * np.cos(t)), 3.45 * np.sin(t)) for t in a]
        inner = [(side * (3.6 + 1.54 * np.cos(t)), 1.67 * np.sin(t)) for t in a[::-1]]
        bow = mf.extrude_xy(outer, .94, holes=[inner]).move(kx, ky, kz - 9.65)
        s.add(bow, br, collide=None, shadows=False, hung=True)


# ----------------------------------------------------------------------------------------------- team trays
def arch_trim(g, x, z, width, height, material, thickness):
    """Fit the frame to the same semicircle that cuts the partition."""
    r = width / 2
    spring = height - r
    for side in (-1, 1):
        sx = x + side * (thickness / 2 - 0.02)
        points = [(sx, spring, z - r - .12)]
        for a in np.linspace(math.pi, 0, 15):
            points.append((sx, spring + (r + .12) * math.sin(a), z + (r + .12) * math.cos(a)))
        points.append((sx, 0, z + r + .12))
        points[0] = (sx, 0, z - r - .12)
        g.add(mf.tube(points, .17, 5), material, collide=None, shadows=False)


def build_tray_side(g, k):
    vel = MAT["velvet"][k]
    wal, sat, br = MAT["walnut"], MAT["satinwood"], MAT["brass"]
    doorways = [(-FLANK_Z, 6.6, 5.7), (0.0, 9.0, 6.5), (FLANK_Z, 6.6, 5.7)]
    pw = arched_wall_z(-PART_X, -D, D, PART_H, PART_T, doorways)
    g.add(grime(pw, y1=PART_H), wal, collide="mesh")
    g.add(mf.box(PART_T + 0.4, 0.32, 2 * D - .08, bevel=.05).move(-PART_X, PART_H, 0), sat, collide="box")
    for z, width, height in doorways:
        g.route((-PART_X - 6, 0, z), (-PART_X + 6, 0, z), width=3.4)
        if not BLOCKOUT:
            arch_trim(g, -PART_X, z, width, height, br, PART_T)
    for i, x in enumerate((-78.0, -85.0, -92.0, -99.0)):
        for z0, z1 in ((-72 + i % 2 * 3, -52), (-40, -21 - i % 2 * 3), (8 + i % 2 * 2, 23)):
            if i == 3 and z0 < -60:
                z0 = -62.95
            g.add(mf.box(1.8, 1.35, z1 - z0, bevel=.28).move(x, -.01, (z0 + z1) / 2), vel, collide="box", visible=False)
            g.add(coat.bolster(1.8, 1.34, z1 - z0, k).move(x, 0, (z0 + z1) / 2), MAT["velvet_white"], collide=None)
    rx, rz, radius = -95.2, -26.0, 3.1
    ring = mf.torus(radius, .42, 28, 8).rotate(z=90).move(rx, radius + .06, rz)
    g.add(ring, br, collide="mesh", shadows=False)
    gem_rgb = (.79, .18, .29, 1) if k == 0 else (.21, .35, .79, 1)
    top = 2 * radius + .48
    g.add(mf.cylinder(.90, .52, 12, r_top=1.2).move(rx, top - .15, rz), br, collide="convex")
    g.add(mf.icosphere(1.15, 1).scale(1, .8, 1).move(rx, top + 1.08, rz).flat().set_color(gem_rgb), MAT["pearl"],
          collide="convex")
    # r3: the lifted jewel tray is an OPEN-SKY spawn deck (B3). At DECK_Y the rim (y 19) is less than 8 m above the
    # starts, so it is no perch; velvet ring rolls (1.35 m flat lips) and the tray rim give peek cover, a giant ring and a
    # gem beacon mark the start, and the Dancer and both drums are in view over the 9.5 m partition.
    x0, x1 = -W, -PART_X - PART_T / 2
    z0, z1 = TRAY_Z, D
    xc, zc = (x0 + x1) / 2, (z0 + z1) / 2
    g.add(mf.box(x1 - x0, 1.1, z1 - z0, bevel=.12).move(xc, DECK_Y - 1.13, zc), wal, collide="box")
    g.add(coat.gingham(x0, z0, x1, z1, DECK_Y, k), MAT["velvet_white"], collide=None, shadows=False)
    g.box_collider((xc, DECK_Y - .015, zc), (x1 - x0, .04, z1 - z0), name="tray_floor_wood")
    # Satinwood edge band with brass stringing frames the deck (reads from below and from the salon).
    g.add(mf.box(x1 - x0 + .1, .5, .14).move(xc, DECK_Y - .78, z0 - .05), sat, collide=None, shadows=False)
    g.add(mf.box(.14, .5, z1 - z0).move(x1 + .05, DECK_Y - .78, zc), sat, collide=None, shadows=False)
    # Tray rim lips: south edge with one gap, east edge with two exits over the partition.
    for xa, xb in ((x0, -93.0), (-88.0, x1)):
        g.add(mf.box(xb - xa, 1.25, .55, bevel=.08).move((xa + xb) / 2, DECK_Y - .03, z0 + .28), wal, collide="box")
        g.add(mf.box(xb - xa + .1, .12, .65, bevel=.03).move((xa + xb) / 2, DECK_Y + 1.18, z0 + .28), br,
              collide="box", shadows=False)
    for za, zb in ((z0, 33.0), (39.0, 59.0), (65.0, z1)):
        g.add(mf.box(.55, 1.25, zb - za, bevel=.08).move(x1 - .28, DECK_Y - .03, (za + zb) / 2), wal, collide="box")
        g.add(mf.box(.65, .12, zb - za + .1, bevel=.03).move(x1 - .28, DECK_Y + 1.18, (za + zb) / 2), br,
              collide="box", shadows=False)
    # A brass display sits on the closed section of the tray rim.
    for x in (-84.9, -80.1):
        g.add(mf.box(.30, 3.8, .40).move(x, DECK_Y, 25.32), br, collide="box")
    g.scene.scoreboard(g.point((-82.5, DECK_Y + 3.5, 25.66)), g.yaw(0), 7.2,
                       height=2.35, mat=br, trim="#f6bf78")
    # Velvet ring rolls running N-S (the jewellery tray's ring slots), broken by a cross lane at z 47-51.
    for x in (-101.0, -94.0, -87.0, -80.0):
        for za, zb in ((z0 + 3.0, 47.0), (51.0, 60.0)):
            roll = mf.box(1.9, 1.35, zb - za, bevel=.34).move(x, DECK_Y - .02, (za + zb) / 2)
            g.add(jit(roll, .05), vel, collide="box", visible=False)
            g.add(coat.bolster(1.9, 1.33, zb - za, k).move(x, DECK_Y, (za + zb) / 2), MAT["velvet_white"], collide=None)
    # Deck ground detail (C2): a cream satin runner down the cross lane with brass stringing, brass tacks along
    # the roll feet and loose seed pearls at the trench ends.
    run = floor_panel(x0 + .3, 47.6, x1 - .6, 50.4, DECK_Y + .018, cell=2.4)
    g.add(jit(run, .04).color(1.0, .85, .45), MAT["pearl"], collide=None, shadows=False)
    for zz in (47.45, 50.55):
        g.add(mf.box(x1 - x0 - .9, .02, .12).move(xc - .15, DECK_Y + .02, zz), br, collide=None, shadows=False)
    for px_, pz_, pr in ((-97.6, 46.0, .5), (-96.9, 45.2, .42), (-90.2, 45.7, .46)):
        g.add(mf.sphere(pr, 12, 8).move(px_, DECK_Y + pr - .02, pz_), MAT["pearl"], collide="convex", shadows=False)
    # Brass legs carry the deck; the floor tray below stays an open hall (13.5 m headroom).
    for z in (25.9, 41, 58, 72.5):
        for x in (-101.5, -84.5, -72.0):
            g.add(mf.cylinder(.62, DECK_Y - 1.1, 12).move(x, -.03, z), br, collide="convex", visible=False); LEGS.append(g.point((x, 0, z)))
            g.add(mf.cylinder(.9, .3, 12).move(x, -.035, z), br, collide=None, shadows=False)
    # The giant ring stands in the last slot and frames the view east toward the Dancer.
    ring_r = 3.0
    rgx, rgz, ryaw = -76.6, 45.0, 120.0     # stands across the first start's line of sight to the Dancer
    rg = g.group((rgx, DECK_Y, rgz), yaw=ryaw - 90)
    rg.add(mf.torus(ring_r, .5, 36, 10).rotate(z=90).move(0, ring_r - .55, 0), br, collide="mesh")
    rg.add(mf.box(1.4, .9, 2.6, bevel=.2).rotate(y=90).move(0, -.02, 0), vel, collide="box")
    rg.add(mf.cylinder(1.0, .55, 10, r_top=1.3).move(0, 2 * ring_r - 1.05, 0), br, collide="convex")
    rg.add(mf.icosphere(1.35, 1).scale(1, .8, 1).move(0, 2 * ring_r + .45, 0).flat(), MAT["gem"][k], collide="convex")
    # Team beacon: a brass lamp standard with a faceted gem lantern at the deck's south-east corner.
    bx_, bz_ = -73.0, 28.4
    g.add(mf.cylinder(1.3, .5, 12).move(bx_, DECK_Y - .03, bz_), br, collide="convex")
    g.add(mf.cylinder(.32, 7.2, 10).move(bx_, DECK_Y, bz_), br, collide="convex")
    g.add(mf.torus(.42, .13, 16, 6).move(bx_, DECK_Y + 7.0, bz_), br, collide=None, shadows=False)
    lamp = mf.icosphere(1.0, 1).scale(1, 1.5, 1).move(bx_, DECK_Y + 8.3, bz_).flat()
    g.add(lamp, MAT["gem"][k], collide="convex")
    g.light((bx_, DECK_Y + 8.3, bz_), "#ff6a72" if k == 0 else "#7aa0ff", intensity=8, range=22)
    for ez in (36.0, 62.0):
        g.route((-76.0, DECK_Y, ez), (-71.0, DECK_Y, ez), width=2.0)
    g.route((-90.5, DECK_Y, 31.0), (-90.5, DECK_Y, 26.0), width=2.0)
    # A drawer front under the deck screens the floor-level hall (FFA lines) and gives a 3.4 m wall to climb.
    g.add(mf.box(17.0, 3.4, 1.2, bevel=.1).move(-96.5, -.03, 40.0), wal, collide="box")
    g.add(mf.box(17.1, .14, 1.3, bevel=.03).move(-96.5, 3.33, 40.0), br, collide="box", shadows=False)
    # South drawer divider (3.4 m, brass-capped lip) splits the floor tray between two FFA starts.
    g.add(mf.box(19.0, 3.4, 1.2, bevel=.1).move(-95.5, -.03, -50.6), wal, collide="box")
    g.add(mf.box(19.1, .14, 1.3, bevel=.03).move(-95.5, 3.33, -50.6), br, collide="box", shadows=False)
    # Floor-level hall under the deck: low walls in other parts of the tray stay as before.
    for x, z, w, h, d in ((-102.5, 18, 3.2, 3.2, 9.5), (-99, -65, 8.4, 3.4, 3.8),
                          (-75.3, -16, 4.0, 3.2, 13), (-95.5, -8, 10, 2.55, 3.0),
                          (-75.2, -59, 3.7, 3.2, 14)):
        g.add(mf.box(w, h, d, bevel=.09).move(x, -.028, z), vel, collide="box")
    if k == 0:
        for i in range(6):
            a = .5 + i * .85
            p = mf.sphere(.76, 12, 7).move(-95 + 3.0 * math.cos(a), DECK_Y + .72, 65 + 3.0 * math.sin(a))
            g.add(p, MAT["pearl"], collide="convex", shadows=False)
    else:
        for x, z, yaw in ((-96, 64, 22), (-93, 68, -22)):
            stud = mf.cylinder(1.57, .5, 16).scale(1.24, 1, .75).rotate(x=18).rotate(y=yaw).move(x, DECK_Y + .33, z)
            g.add(stud, br, collide="convex")
            cap = mf.sphere(1.16, 14, 8).scale(1.24, .29, .75).rotate(x=18).rotate(y=yaw)
            g.add(cap.move(x, DECK_Y + .99, z).set_color(gem_rgb), MAT["pearl"], collide="convex")
        g.add(mf.torus(2.7, .19, 20, 5).scale(.55, 1, 1).rotate(y=35).move(-94.5, DECK_Y + .13, 66),
              br, collide="mesh")
    for dx, dz in ((-1.6, -1.0), (2.0, 1.4)):
        g.add(mf.torus(2.0, .25, 20, 6).move(-77 + dx, DECK_Y + .22, 65 + dz), br, collide="mesh", shadows=False)


# ----------------------------------------------------------------------------------------------- movement
def build_movement_side(g, k):
    br, st, ir = MAT["brass"], MAT["steel"], MAT["iron"]
    # Stepped cast-iron bedplate, with a rear deck and open melody teeth.
    g.add(mf.box(59, 2.25, 6, bevel=.12).move(0, -.032, 33.35), ir, collide="box")
    g.add(mf.box(58, 3.25, 5.4, bevel=.12).move(0, 2.18, 33.6), ir, collide="box")
    g.add(mf.box(57.2, 3.15, 3.15, bevel=.10).move(0, 5.35, 35.0).color(.9, .92, .95), ir, collide="box")
    for x in (-25, -16, -7, 7, 16, 25):
        g.add(mf.box(1.45, 5.65, 1.55, bevel=.11).move(x, -.035, 30.35), ir, collide="box")
        g.add(mf.box(1.73, .36, 1.83, bevel=.07).move(x, 5.55, 30.33), br, collide="box")
    for i in range(29):
        x = (i - 14) * 1.98
        length = 9.9 - .07 * i
        g.add(mf.box(.93, .46, length).move(x, 8.0, 36.38 + length / 2), st, collide="box")
        if i < 8:
            g.add(mf.box(.78, .71, 1.85, bevel=.06).move(x, 7.34, 43.65), ir, collide="box")
    # r3: the comb deck top gets a brass tuning rail, screw rows and a walnut wear strip (it fills FFA views).
    g.add(mf.box(56.4, .07, .34).move(0, COMB_H - .005, 34.25), br, collide=None, shadows=False)
    g.add(mf.box(56.4, .03, .9).move(0, COMB_H - .015, 35.85).color(.86, .84, .82), MAT["walnut"], collide=None, shadows=False)
    for x in (-23, -11, 0, 11, 23):
        g.add(mf.cylinder(.64, .22, 12).move(x, COMB_H - .045, 35.25), st, collide=None, shadows=False)
        g.add(mf.box(.94, .055, .12).move(x, COMB_H + .165, 35.25), ir, collide=None, shadows=False)
    drum = lying_x(mf.cylinder(DRUM_R, 2 * DRUM_HL, 36)).move(0, DRUM_Y, DRUM_Z)
    g.add(drum, br, collide="mesh", visible=False); DRUMS.append(g.point((0, DRUM_Y, DRUM_Z)))
    prng = np.random.default_rng(11 + k)
    pin = mf.cylinder(.20, .65, 5).move(0, DRUM_R - .12, 0)
    pins, thin = [], []
    slim = mf.cylinder(.20, .65, 3).move(0, DRUM_R - .12, 0)
    for line in range(12):
        phase = 30 * line + prng.uniform(-4, 4)
        slope = prng.choice([-8, -5, 5, 8])
        for i in range(27):
            if prng.random() < .39:
                continue
            x = (i - 13) * 1.98
            a = phase + slope * i + 14 * math.sin(i * .74 + line)
            thin.append(slim.copy().rotate(x=float(a)).move(x, DRUM_Y, DRUM_Z))
            pins.append(pin.copy().rotate(x=float(a)).move(x, DRUM_Y, DRUM_Z))
    g.add(mf.concat(pins), st, collide="mesh", visible=False)
    g.add(mf.concat(thin), st, collide=None, shadows=False)
    for x in (-DRUM_HL, DRUM_HL):
        g.add(mf.torus(DRUM_R, .24, 32, 5).rotate(z=90).move(x, DRUM_Y, DRUM_Z), br, collide="mesh", shadows=False)
    g.add(lying_x(gear(7.28, 40, .82, .43, holes=5, hole_r=1.02)).move(DRUM_HL + .56, DRUM_Y, DRUM_Z),
          br, collide="mesh")
    g.add(lying_x(mf.cylinder(.83, 67, 14)).move(0, DRUM_Y, DRUM_Z), st, collide="mesh", shadows=False, hung=True)
    for x in BEARINGS:
        h = 12.1 if x else 6.7
        g.add(arched_wall_z(x, DRUM_Z - 6.8, DRUM_Z + 6.8, h, 1.5, [(DRUM_Z, 6.2, 4.8)]), ir, collide="mesh")
        for dz in (-5.25, 5.25):
            g.add(mf.box(3.6, .68, 3.3, bevel=.11).move(x, -.03, DRUM_Z + dz), ir, collide="box")
        if x:
            g.add(mf.box(2.1, 1.25, 3.1, bevel=.12).move(x, h - .16, DRUM_Z), br, collide="box")
        g.route((x - 4.8, 0, DRUM_Z), (x + 4.8, 0, DRUM_Z), width=3.2)
    # The shallow saddle provides level landing for drum loot.
    g.add(mf.box(6.4, .70, 5.3, bevel=.075).move(-12, 18.03, DRUM_Z), st, collide="box")
    gx, gz = GOV
    g.add(mf.prism(mf.regular_polygon(5, 8, 22.5), .65).move(gx, -.03, gz), br, collide="mesh")
    gz_mast = gz + 2.7
    g.add(mf.cylinder(.57, 29.7, 12).move(gx, -.045, gz_mast), st, collide="convex")
    for y, r, n, t in ((6, 4.7, 32, .80), (11.5, 3.5, 29, .75), (16.5, 2.7, 24, .7)):
        g.add(gear(r, n, t, .30, holes=4 if r > 3 else 0, hole_r=.58).move(gx, y - t, gz_mast), br, collide="mesh", shadows=False)
    for x in (gx - 6.3, gx + 6.3):
        g.add(mf.cylinder(.64, GOV_BRIDGE - .60, 12).move(x, -.04, gz), br, collide="convex")
        g.add(mf.cylinder(1.12, .56, 12).move(x, -.055, gz), ir, collide="convex")
        g.add(mf.beam((x, GOV_BRIDGE - 3.8, gz), (x + (1.2 if x < gx else -1.2), GOV_BRIDGE - .52, gz), .50, .52),
              br, collide="box", shadows=False, hung=True)
    g.add(mf.box(14.7, .82, 3.45, bevel=.08).move(gx, GOV_BRIDGE - .82, gz), br, collide="box", shadows=False, hung=True)
    g.add(mf.beam((gx, GOV_BRIDGE - .43, gz + 1.55), (gx, GOV_BRIDGE - .43, gz_mast), 1.05, .67),
          br, collide="box", shadows=False, hung=True)
    g.route((gx - 6.3, GOV_BRIDGE, gz), (gx + 6.3, GOV_BRIDGE, gz), width=2.0)
    for side in (-1, 1):
        g.add(mf.box(4.1, 2.3, .31, bevel=.045).move(side * 2.2, 27.0, 0).rotate(y=25).move(gx, 0, gz_mast),
              ir, collide="box")
        g.add(mf.box(4.2, .23, .42).move(side * 2.2, 26.88, 0).rotate(y=25).move(gx, 0, gz_mast),
              br, collide="box")
    g.add(mf.cone(.96, 1.6, 12).move(gx, 29.45, gz_mast), br, collide="convex")
    bx, bz = BARREL
    g.add(mf.prism(mf.regular_polygon(7, 8, 22.5), .56).move(bx, -.035, bz), ir, collide="mesh")
    g.add(mf.cylinder(6.3, 8.9, 32, caps=False).move(bx, .48, bz), br, collide="mesh", visible=False); BARRELS.append(g.point((bx, 0, bz)))
    g.add(gear(6.98, 42, .86, .42).move(bx, 9.32, bz), br, collide="mesh", shadows=False)
    for y in (3.1, 6.35):
        g.add(mf.torus(6.28, .23, 32, 5).move(bx, y, bz), br, collide="mesh", shadows=False)
    g.add(mf.box(1.6, 2.2, 1.6, bevel=.10).move(bx, 10.12, bz), br, collide="box")
    g.add(gear(2.55, 16, .62, .44).move(bx, 10.14, bz), st, collide="mesh")
    g.add(mf.box(3.6, .52, .84, bevel=.06).rotate(y=-26).move(bx + 3.5, 10.14, bz + .95), st, collide="box")
    # Loose parts rest on the bed. The screw's tip and head share one tilted axis.
    for x, z, yaw in ((-14, 48, 20), (-10, 49, 71), (9, 55, 143), (17, 48.7, 100)):
        g.add(lying_x(mf.cylinder(.19, .89, 5)).rotate(y=yaw).move(x, .15, z), st, collide="mesh", shadows=False)
    screw = mf.concat([lying_x(mf.cylinder(.58, 6.0, 12)),
                       lying_x(mf.cylinder(1.17, .83, 14)).move(3.38, 0, 0),
                       mf.box(.07, .17, 1.5).move(3.79, -.08, 0).color(.52, .52, .50)])
    g.add(screw.rotate(z=5.3).rotate(y=-10).move(8, .85, 67.5), st, collide="mesh")
    face = [lying_x(mf.cylinder(.25, .05, 10)).move(3.81, .44, e * .46).color(.10, .03, .16) for e in (-1, 1)] + [lying_x(mf.cylinder(.10, .05, 6)).move(3.85, .40, e * .40).color(1.0, .85, .35) for e in (-1, 1)]
    face += [mf.box(.06, .10, .62).rotate(x=e * 24).move(3.83, .74, e * .46).color(.10, .03, .16) for e in (-1, 1)] + [mf.box(.06, .20, .13).move(3.83, -.17, z).color(1.0, .96, .90) for z in (-.44, -.15, .15, .44)]
    g.add(mf.concat(face).rotate(z=5.3).rotate(y=-10).move(8, .85, 67.5), st, collide=None, shadows=False)      # it has been trodden on before

    # Four repair clusters break the rear alley and the approach to the governor.
    for x, z, yaw, w, h, d in ((-57, 34, -18, 12, 3.9, 4.6), (-47, 69, 5, 14, 2.65, 4.0),
                               (-19, 66, -8, 13, 4.2, 5.0), (24, 68, 13, 13, 3.3, 4.8),
                               (52, 40, 23, 12, 4.4, 3.7), (60, 67, -12, 7.5, 3.25, 5.1),
                               (-44, 43, 0, 5.5, 4.8, 4), (39, 43, -27, 6.3, 3.3, 4.3)):
        shape = g.group((x, 0, z), yaw=yaw)
        shape.add(mf.box(w, h, d, bevel=.18 if not k else .34).move(0, -.025, 0), ir if not k else st, collide="box")
        shape.add(mf.box(w + .2, .31, d + .23, bevel=.075).move(0, h - .10, 0), br, collide="box", shadows=False)
        shape.add(mf.box(w * .67, 1.3, 2, bevel=.09).move(-w * .15, -.035, -d / 2 - 1.03), st, collide="box")
    for (x, z), n in (((-5, 68), 4), ((33, 65.5), 7), ((-41, 30), 4), ((42, 29), 4)):
        coin_stack(g, (x, z), n)


def coin_stack(g, xz, n):
    br = MAT["brass"]
    x, z = xz
    srng = np.random.default_rng(int(1000 + x * 7 + z * 13 + n))
    coins = []
    y = 0.0
    for i in range(n):
        ox, oz = srng.uniform(-0.25, 0.25, 2)
        c = mf.cylinder(2.5, .36, 15, caps=i == n - 1).move(x + ox, y, z + oz).color(*coat.BUTTONS[int(srng.integers(4))])
        coins.append(c)
        y += 0.36
    # relief on the top coin: rim ring + boss (abstract glyph, no text)
    coins += coat.button_top(x, y, z)
    g.add(mf.concat(coins), br, collide=None, shadows=False)
    g.add(mf.cylinder(2.59, y, 12).move(x, 0, z), br, collide="convex", visible=False)


# ----------------------------------------------------------------------------------------------- the salon
def radial_face(radius, segments=40, rings=5):
    strips = [mf.disc(radius / rings, segments)]
    for j in range(2, rings + 1):
        strips.append(mf.ring(radius * j / rings, radius * (j - 1) / rings, segments))
    return mf.concat(strips)


def make_watch(g, x, z):
    br, st, pc = MAT["brass"], MAT["steel"], MAT["porcelain"]
    g.add(mf.cylinder(5, 1.3, 40, caps=False).move(x, -.04, z), br, collide="mesh")
    g.add(radial_face(4.98).move(x, 1.26, z), pc, collide="mesh", shadows=False)
    g.add(mf.torus(4.87, .18, 40, 6).move(x, 1.26, z), br, collide="mesh", shadows=False)
    for i in range(12):
        mark = mf.box(.24, .045, .68 if i % 3 == 0 else .39).move(0, 1.268, 3.91)
        g.add(mark.rotate(y=i * 30).move(x, 0, z).color(.43, .42, .40), st, collide=None, shadows=False)
    for angle, width, length, height in ((130, .27, 2.6, 1.31), (40, .20, 3.55, 1.34)):
        needle = mf.box(width, .08, length).move(0, height, length / 2).rotate(y=angle)
        g.add(needle.move(x, 0, z), br, collide=None, shadows=False)
    g.add(mf.cylinder(.29, .13, 10).move(x, 1.27, z), br, collide=None, shadows=False)
    stem = lying_x(mf.cylinder(.42, 1.62, 10)).move(x + 5.40, .67, z)
    crown = lying_x(gear(.83, 12, .85, .13)).move(x + 6.42, .67, z)
    hinge = lying_x(mf.cylinder(.59, 4.06, 16)).move(x, 1.02, z + 4.67)
    g.add(mf.concat([stem, crown, hinge]), br, collide="mesh", shadows=False)
    lid_y, lid_z = 5.90, z + 5.04
    g.add(lying_z(mf.cylinder(4.97, .56, 40)).move(x, lid_y, lid_z), br, collide="mesh")
    mirror = radial_face(4.59).rotate(x=-90).move(x, lid_y, lid_z - .315)
    g.add(mirror, MAT["mirror"], collide=None, shadows=False)
    rim = mf.torus(4.76, .12, 40, 6).rotate(x=90).move(x, lid_y, lid_z - .27)
    g.add(rim, br, collide=None, shadows=False)


def make_locket(g, x, z):
    br, pc = MAT["brass"], MAT["porcelain"]
    heart = []
    for t in np.linspace(0, 2 * np.pi, 64, endpoint=False):
        hz = 13 * math.cos(t) - 5 * math.cos(2*t) - 2 * math.cos(3*t) - math.cos(4*t)
        heart.append((4.8 * math.sin(t) ** 3, .30 * hz - .6))
    point = min(v for _, v in heart)
    g.add(mf.prism(heart, 1.2).move(x, -.03, z), br, collide="mesh")
    face = radial_face(2.74).scale(.86, 1, 1).move(x, 1.20, z - .58)
    g.add(face, pc, collide=None, shadows=False)
    g.add(mf.torus(2.89, .13, 32, 6).scale(.86, 1, 1).move(x, 1.20, z - .58),
          br, collide=None, shadows=False)
    # The pointed clasp of the pendant doubles as the hinge for the open lid.
    axis_y = 1.16
    axis_z = z + point + .21
    seat = mf.box(1.5, 1.06, 1.03, bevel=.08).move(x, -.035, axis_z + .46)
    barrel = lying_x(mf.cylinder(.53, 2.26, 16)).move(x, axis_y, axis_z)
    g.add(mf.concat([seat, barrel]), br, collide="mesh")
    profile = [(u, v - point) for u, v in heart]
    tilted = g.group((x, axis_y - .17, axis_z), pitch=-74)
    tilted.add(mf.prism(profile, .52), br, collide="mesh")
    tilted.add(mf.prism([(u * .88, (v - 4.1) * .88 + 4.1) for u, v in profile], .055).move(0, .53, 0),
               pc, collide=None, shadows=False)
    tilted.add(mf.torus(1.85, .105, 28, 5).scale(1.22, 1, .79).move(0, .595, 5.10),
               br, collide=None, shadows=False)


def build_salon_side(g, k):
    br, st = MAT["brass"], MAT["steel"]
    # coin stacks: hang-and-peek lips at 1.1 - 2.5 m
    for xz, n in (((-52.0, -17.0), 4), ((-25.0, 14.0), 4), ((-32.0, -9.0), 7), ((-59.0, 13.5), 4)):
        coin_stack(g, xz, n)
    # r3 (B4/C1): three large, named salon set pieces per side instead of seven small display boxes.
    vel = MAT["velvet"][k]
    # 1. Thimble (west) / thread spool (east): a 6 m climbable tower with a flat top and knurled rows.
    tx, tz = -30.0, 20.0
    if k == 0:
        prof = [(3.15, 0.0)] + [(3.1 - .02 * i, .45 * i) for i in range(1, 13)] + [(2.75, 5.75), (2.2, 6.05), (0.0, 6.12)]
        th = mf.lathe(prof, 40)
        rows = np.cos(2 * np.pi * th.P[:, 1] / .9) * .5 + .5
        th.C[:, :3] *= (.86 + .14 * rows)[:, None].astype(np.float32)
        g.add(th.move(tx, -.03, tz), br, collide="convex")
        g.add(mf.torus(3.2, .3, 40, 6).move(tx, .27, tz), br, collide=None, shadows=False)
    else:
        g.add(mf.cylinder(3.4, .6, 32).move(tx, -.03, tz), MAT["walnut"], collide="convex")
        g.add(mf.cylinder(3.4, .6, 32).move(tx, 5.0, tz), MAT["walnut"], collide="convex")
        thread = mf.cylinder(2.6, 4.45, 32, caps=False).move(tx, .56, tz)
        bands = np.cos(2 * np.pi * thread.P[:, 1] / .8) * .5 + .5
        thread.C[:, :3] *= ((.82 + .18 * bands)[:, None] * np.array([1.0, .42, .62])).astype(np.float32)
        g.add(thread, br, collide="convex")
        g.add(mf.tube([(tx + 2.6, 3.0, tz), (tx + 4.5, 1.6, tz - 2.5), (tx + 6.5, .1, tz - 6.0)], .12, 6), br,
              collide=None, shadows=False)
    # 2. Ring box: a velvet cushion (1.3 m lip) holding a giant gold ring, its lid standing open behind it (3.6 m).
    cush = g.group((-57.5, 0, 13.0), yaw=0)
    cush.add(jit(mf.box(8.4, 1.32, 5.2, bevel=.5).move(0, -.03, 0), .05), vel, collide="box")
    cush.add(mf.box(1.2, .05, 5.0).move(0, 1.29, 0).color(.62, .6, .6), vel, collide=None, shadows=False)
    cush.add(mf.box(9.0, 1.0, 6.0, bevel=.12).move(0, -.04, 0), MAT["walnut"], collide="box")
    cush.add(mf.box(9.0, 4.6, .55, bevel=.12).move(0, .9, 3.2), MAT["walnut"], collide="box")
    cush.add(mf.box(8.2, 3.9, .1).move(0, 1.2, 2.88), vel, collide=None, shadows=False)
    cush.add(mf.box(9.1, .14, .65, bevel=.03).move(0, 5.47, 3.2), br, collide="box", shadows=False)
    cush.add(mf.torus(2.5, .34, 32, 8).rotate(z=90).rotate(y=90).move(0, 2.95, -.4), br, collide="mesh")
    cush.add(mf.cylinder(.6, .4, 10, r_top=.8).move(0, 5.6, -.4), br, collide="convex")
    cush.add(mf.icosphere(.85, 1).scale(1, .8, 1).move(0, 6.55, -.4).flat(), MAT["gem"][k], collide="convex")
    # 2b. Scent flacon: a 5 m cut-glass bottle with a brass atomiser collar (breaks the long south-west lines).
    fl = g.group((-60.5, 0, -18.0), yaw=15 if k == 0 else -20)
    fl.add(mf.prism(mf.regular_polygon(2.1, 8), 4.2).move(0, -.03, 0), MAT["mirror"], collide="convex")
    fl.add(mf.cylinder(2.25, .35, 8).move(0, -.05, 0), br, collide=None, shadows=False)
    fl.add(mf.cylinder(.8, 1.0, 12).move(0, 4.15, 0), br, collide="convex")
    fl.add(mf.icosphere(.9, 1).scale(1, 1.3, 1).move(0, 5.9, 0).flat(), MAT["gem"][k], collide="convex")
    # 3. Cameo brooch: an oval porcelain relief in a brass frame, 1.15 m high, a long hang-and-peek lip.
    mx, mz = (-24.0, -19.5) if k == 0 else (-27.0, -23.0)
    cam = g.group((mx, 0, mz), yaw=-25 if k == 0 else 35)
    cam.add(mf.cylinder(3.0, .95, 40).scale(1.35, 1, .95).move(0, -.03, 0), br, collide="convex")
    face = radial_face(2.55, 40, 5).scale(1.35, 1, .95)
    rr = np.hypot(face.P[:, 0] / 1.35, face.P[:, 2] / .95) / 2.55
    face.P[:, 1] += (.18 * (1 - rr ** 2)).astype(face.P.dtype)
    face.C[:, :3] *= np.where(rr[:, None] < .72, np.array([.93, .80, .78], np.float32), 1.0)
    cam.add(face.recompute_normals(smooth=True).move(0, .93, 0), MAT["porcelain"], collide="mesh", shadows=False)
    petals = [(1.05 * math.cos(t) * (.6 + .4 * abs(math.cos(2.5 * t))), 1.05 * math.sin(t) * (.6 + .4 * abs(math.cos(2.5 * t))))
              for t in np.linspace(0, 2 * math.pi, 40, endpoint=False)]
    cam.add(mf.prism(petals, .12).move(0, 1.08, 0).color(1.0, .97, .94), MAT["porcelain"], collide=None, shadows=False)
    cam.add(mf.torus(2.62, .16, 40, 6).scale(1.35, 1, .95).move(0, .95, 0), br, collide=None, shadows=False)
    # pocket watch (k=0) / locket (k=1) at (-30, 10): flat case 1.3 m + standing lid (9-10 m climbable disc)
    wx, wz = -45.0, 15.0
    if k == 0:
        make_watch(g, wx, wz)
    else:
        make_locket(g, wx, wz)
    if k == 1:
        # The locket's side gets a standing compact mirror (the watch lid's counterpart; breaks a 70 m FFA line).
        cm = g.group((-44.5, 0, 21.8))
        cm.add(mf.box(3.0, .5, 1.6, bevel=.1).move(0, -.03, 0), br, collide="box")
        cm.add(lying_z(mf.cylinder(4.1, .42, 36)).move(0, 4.5, 0), br, collide="mesh")
        cm.add(radial_face(3.75).rotate(x=90).move(0, 4.5, .22), MAT["mirror"], collide=None, shadows=False)
        cm.add(radial_face(3.75).rotate(x=-90).move(0, 4.5, -.22), MAT["mirror"], collide=None, shadows=False)
    # broken pearl strand (1.6 m pearls) + loose pearls
    path = mf.catmull_rom([(-56.0, -4.0), (-48.0, -11.0), (-41.0, -16.5), (-32.0, -17.8)], 12)
    pts = np.array([(p[0], p[1]) for p in path])
    seglen = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]
    pearls = []
    for d in np.arange(0.0, seglen[-1], 1.63):
        x = float(np.interp(d, seglen, pts[:, 0])); z = float(np.interp(d, seglen, pts[:, 1]))
        pearls.append((x, z))
    s_beads = []
    for (x, z) in pearls + [(-30, -16), (-29, -19.6), (-34, -20.5)]:
        p = mf.sphere(.8, 8, 5).move(x, .78, z)
        g.add(p.color(*coat.BEADS[len(s_beads) % 4]), MAT["pearl"], collide=None, shadows=False)
        s_beads.append(1)
        solid = mf.sphere(0.8, 8, 4).move(x, 0.8, z)
        g.add(solid, MAT["pearl"], collide="convex", visible=False)
    thread = mf.tube([(x, 0.8, z) for x, z in pearls], 0.05, 5)
    g.add(thread.color(0.85, 0.7, 0.45), br, collide=None, hung=True)


def build_dais_and_dancer(s):
    br, st, pc, wal = MAT["brass"], MAT["steel"], MAT["porcelain"], MAT["walnut"]
    R, H = DAIS_R, DAIS_H
    s.add(jit(mf.lathe([(R, 0.0), (R, H)], 56), 0.04), wal, collide=None)
    s.add(radial_face(R, 56, 8).move(0, H, 0), MAT["mirror"], collide="mesh", shadows=False)
    s.add(mf.cylinder(R, H, 56, caps=False), wal, collide="mesh", visible=False)
    # Brass score plate fitted to the west shoulder of the dancer's plinth.
    plate = s.group(yaw=305)
    for x in (-2.4, 2.4):
        plate.add(mf.box(.46, 1.5, .68).move(x, .55, R - .12), br, collide=None)
    s.scoreboard(plate.point((0, 1.55, R + .38)), plate.yaw(0), 6.8,
                 height=1.8, mat=br, trim="#f6bf78")
    s.add(mf.torus(R + 0.05, 0.24, 56, 6).move(0, 0.28, 0), br, collide=None, shadows=False)
    for yaw in (102, 282):
        rim = mf.torus(R, .16, 28, 6, arc=156).rotate(y=yaw).move(0, H - .07, 0)
        s.add(rim, br, collide="mesh", shadows=False)
    for i in range(16):                       # brass inlay rays in the mirror (a compass rose, no text)
        a = 360.0 * i / 16
        L = 8.6 if i % 4 == 0 else (6.0 if i % 2 == 0 else 4.2)
        s.add(mf.box(.22 if i % 4 else .34, .024, L - .60).move(0, H + .025, 3.25 + (L - .60) / 2).rotate(y=a), br, collide=None,
              shadows=False)
    for sx in (-1, 1):   # stair flights on the east and west sides
        yaw = 90 if sx < 0 else -90
        x = sx * (R + 3.55)
        ramp = mf.wedge(4.2, H, 5.6).rotate(y=yaw).move(x, 0, 0)
        s.add(mf.slab(1.26, 4.2, .19).move(sx * (R + .12), H + .027, 0),
              MAT["satinwood"], collide="box", shadows=False)
        # Inclined walnut stair carriage with broad inlaid, flush tread marks.
        s.add(ramp, MAT["satinwood"], collide="mesh")
        for i in range(8):
            z = -2.8 + .70 * (i + .55)
            strip = mf.box(4.08, .017, .061).move(0, (z + 2.8) * H / 5.6 + .025, z)
            s.add(strip.rotate(y=yaw).move(x, 0, 0), br, collide=None, shadows=False)
        s.route((sx * (R + 6.75), 0, 0), (sx * (R - .75), H, 0), width=2.4)
    # spinning pedestal + spindle; the figurine is modelled in local units and scaled by SC about the dais top
    SC = 1.63
    up = lambda m: m.scale(SC, SC, SC, about=(0, H, 0))
    s.add(up(gear(1.9, 24, .5, .15).move(0, H, 0)), br, collide="convex", shadows=False)
    s.add(up(mf.cylinder(0.45, 1.6, 12).move(0, H + 0.5, 0)), st, collide="mesh")
    y0 = H + 2.1
    blush = np.array((0.42, 0.16, 0.60), np.float32)
    rose = np.array((0.18, 0.07, 0.26), np.float32)
    hair = np.array((0.16, 0.06, 0.24), np.float32)
    parts = []
    leg = mf.lathe([(0.14, y0), (0.40, y0 + 0.9), (0.36, y0 + 1.6), (0.58, y0 + 3.1), (0.52, y0 + 4.4),
                    (0.82, y0 + 6.0), (1.12, y0 + 7.6), (1.15, y0 + 8.1)], 20)
    leg.C[leg.P[:, 1] < y0 + 1.7, :3] *= rose
    parts.append(leg)
    # A continuous glazed skirt with rounded radial pleats, including its return underside.
    hem = [(1.03, 8.26), (2.08, 8.18), (3.75, 7.87), (5.28, 7.24), (6.48, 6.98),
           (6.60, 7.16), (5.64, 7.56), (4.24, 8.17), (2.63, 8.68), (1.07, 8.58)]
    skirt = mf.lathe([(r, y0 + y) for r, y in hem], 72)
    a = np.arctan2(skirt.P[:, 0], skirt.P[:, 2])
    extent = np.clip((np.linalg.norm(skirt.P[:, (0, 2)], axis=1) - 1.14) / 5.2, 0, 1)
    fold = np.cos(12 * a)
    skirt.P[:, (0, 2)] *= (1 + (.026 * fold + .009 * np.sin(6 * a)) * extent)[:, None]
    skirt.P[:, 1] += ((.31 * fold + .09 * np.sin(6 * a)) * extent).astype(skirt.P.dtype)
    skirt.recompute_normals(smooth=True)
    skirt.C[:, :3] *= ((.89 + .105 * (.5 + .5 * fold))[:, None] * np.array([1.0, .30, .46]))
    parts.append(skirt)
    torso = mf.lathe([(1.05, y0 + 8.3), (1.0, y0 + 9.4), (1.32, y0 + 10.8), (1.45, y0 + 11.9), (1.30, y0 + 12.7),
                      (0.62, y0 + 13.25), (0.46, y0 + 13.6), (0.44, y0 + 14.3), (0.2, y0 + 14.5)], 22)
    torso.C[torso.P[:, 1] < y0 + 11.6, :3] *= blush
    parts.append(torso)
    head = mf.sphere(1.15, 20).scale(1, 1.12, 1).move(0, y0 + 15.3, 0)
    hairline = np.clip((head.P[:, 1] - (y0 + 15.70 - .53 * head.P[:, 2])) / .31, 0, 1)
    head.C[:, :3] *= 1 + hairline[:, None] * (hair - 1)
    nose = mf.sphere(.26, 12, 7).scale(.72, 1.11, 1.06).move(.04, y0 + 15.13, -1.01)
    n_head0 = len(parts)
    parts.append(nose)
    for side in (-1, 1):
        brow = mf.sphere(.34, 10, 6).scale(1.1, .39, .6).move(side * .39, y0 + 15.43, -.915)
        parts.append(brow.color(.83, .71, .67))
    parts.append(head)
    parts.append(mf.sphere(.65, 14, 8).scale(.91, .88, 1.12).move(0, y0 + 16.21, .81).color(*hair))
    parts.append(mf.torus(.54, .055, 20, 5).rotate(x=-28).move(0, y0 + 16.1, .86).color(.91, .66, .48))
    n_head1 = len(parts)
    # arms: the front (right) arm reaches forward and up to the south, the back arm sweeps out to the north-west
    # Collision proxy (B3/L1): ridged arms and leg, cone hands, and one steep cone from the shoulders up, so the
    # figure stays climbable but offers no standing perch above the open spawn decks.
    diamond = [(.78, 0.0), (0.0, 1.2), (-.78, 0.0), (0.0, -1.0)]
    col = [parts[0].copy(), parts[1].copy(),
           mf.lathe([(1.05, y0 + 8.3), (1.0, y0 + 9.4), (1.32, y0 + 10.8), (1.45, y0 + 11.9), (1.47, y0 + 12.3)], 22),
           mf.cone(1.75, 5.4, 14).move(0, y0 + 12.3, 0)]
    def bicone(c, r, h=1.8, seg=8):
        return mf.concat([mf.cone(r, h * r, seg).move(c[0], c[1], c[2]),
                          mf.cone(r, h * r, seg).rotate(x=180).move(c[0], c[1], c[2])])
    col.append(bicone((0, y0 + 15.3, 0), 1.16, 2.0, 14))
    col.append(bicone((0, y0 + 16.21, .86), .66, 1.9, 10))
    for path, r0, r1 in (([(1.25, y0 + 12.6, 0.0), (1.95, y0 + 13.3, -1.4), (2.05, y0 + 14.5, -3.3), (1.7, y0 + 15.8, -4.9)], 0.44, 0.24),
                         ([(-1.25, y0 + 12.6, 0.0), (-2.8, y0 + 12.9, 0.8), (-4.6, y0 + 13.3, 1.9), (-6.1, y0 + 13.7, 2.7)], 0.44, 0.24)):
        arm = mf.catmull_rom(path, 6)
        parts.append(mf.sweep(mf.circle_profile(1.0, 10), arm, scale=np.linspace(r0, r1, len(arm))))
        parts.append(mf.sphere(0.34, 10).scale(1, 0.8, 1.3).move(*arm[-1]))
        col.append(mf.sweep(diamond, arm, scale=np.linspace(r0, r1, len(arm))))
        col.append(bicone(arm[-1], .36))
    ar = mf.catmull_rom([(0.35, y0 + 8.1, 0.6), (0.4, y0 + 9.2, 3.5), (0.45, y0 + 12.8, 6.4), (0.5, y0 + 10.9, 8.6)], 6)
    al = mf.sweep(mf.circle_profile(1.0, 12), ar, scale=np.linspace(1.05, 0.30, len(ar)))
    al.C[al.P[:, 2] > 7.5, :3] *= rose
    parts.append(al)
    col.append(mf.sweep(diamond, ar, scale=np.linspace(1.05, 0.30, len(ar))))
    proxy = up(mf.concat(col))
    dancer = up(mf.concat(parts))
    s.add(dancer, pc, collider=proxy)
    s.add(up(mf.torus(1.04, .095, 28, 6).move(0, y0 + 8.55, 0)), br, collide=None, shadows=False)
    for side in (-1, 1):
        ribbon = mf.ribbon([(side * .83, y0 + 8.57, .63), (side * 1.55, y0 + 8.56, 1.4),
                            (side * 2.63, y0 + 8.31, 2.28), (side * 3.06, y0 + 8.16, 2.62)], .28)
        s.add(up(ribbon.double_sided().color(.65, .29, .38)), pc, collide=None, shadows=False)
    s.add(up(mf.torus(0.5, 0.08, 16, 5).move(0, y0 + 13.5, 0)), br, collide=None)   # gold choker


def dress_floor(s):
    br, st, ir = MAT["brass"], MAT["steel"], MAT["iron"]
    # Wide satin runner and marquetry crosses guide the centre crossing.
    # Team-colour velvet runners lead from each centre door to the dais (crimson west, midnight east).
    for k, (xa, xb) in enumerate(((-68.1, 0.0), (0.0, 68.1))):
        runner = floor_panel(xa, -2.27, xb, 2.27, y=.022, cell=2.5)
        s.add(jit(runner, .04), MAT["velvet"][k], collide=None, shadows=False)
    for x in (-65, -57, -48, -29, -21, 21, 29, 48, 57, 65):
        s.add(mf.box(.055, .012, 4.45).move(x, .024, 0).color(.71, .68, .63), br,
              collide=None, shadows=False)
    for k in (0, 1):
        g = s.group(yaw=180 * k)
        # Cast rails and scattered oil marks are flush with the gallery floor.
        for z, width, material in ((48.55, .23, ir), (55.45, .23, ir), (61.8, .48, st)):
            g.add(mf.box(68.0, .036, width).move(0, .015, z), material, collide=None, shadows=False)
        for x in (-30, -19, -10, 0, 12, 24, 30):
            for z in (48.55, 55.45):
                g.add(mf.box(.78, .035, .75, bevel=.01).move(x, .013, z), br, collide=None, shadows=False)
        for x in (-25, -16, -7, 7, 16, 25):
            face = g.group((x, 0, 0))
            for y in (1.03, 3.84):
                face.add(mf.cylinder(.22, .13, 10).rotate(x=-90).move(0, y, 29.55),
                         br, collide=None, shadows=False)
            face.add(mf.box(.74, .16, .07).move(0, 4.55, 29.55), st, collide=None, shadows=False)
        # Bracket cover follows each wall. Repeated posts and boxes stay outside the authored passage strips.
        for x, z, yaw, w, h in ((-56, 42, 17, 4.0, 1.26),
                                 (-31, 70, -12, 7.2, 1.28), (16, 61, 8, 5.8, 1.36),
                                 (64, 58, 25, 5.4, 1.34), (-96, 6, -13, 3.5, 1.25),
                                 (-76, -42, 26, 4.0, 1.20)):
            lip = g.group((x, 0, z), yaw=yaw)
            lip.add(mf.box(w, h, 1.94, bevel=.11).move(0, -.03, 0), ir, collide="box")
            lip.add(mf.box(w + .15, .11, 2.0, bevel=.035).move(0, h - .07, 0), br, collide="box")
        # Keep the rear rim's firing line interrupted by small fitted prop stands.
        for x, z, w, d in ((-34, -D - 1.5, 4.8, 2.25), (33, -D - 1.5, 5.0, 2.15),
                           (-W - 1.5, -39, 2.16, 5.6), (-W - 1.5, 31, 2.16, 4.8)):
            g.add(mf.box(w, 1.35, d, bevel=.1).move(x, RIM - .035, z), MAT["walnut"], collide="box")
            g.add(mf.box(w + .12, .12, d + .08, bevel=.04).move(x, RIM + 1.25, z),
                  br, collide="box", shadows=False)


# ----------------------------------------------------------------------------------------------- gameplay
def fixture(g, x, z, launch=False):
    radius = 1.45 if launch else 1.10
    top = .19
    g.add(mf.cylinder(radius + .29, top + .03, 16, r_top=radius + .20).move(x, -.03, z),
          MAT["brass"], collide="convex")
    g.add(mf.ring(radius + .12, radius - .15, 16).move(x, top + .008, z),
          MAT["brass"], collide=None, shadows=False)
    cue = mf.mat.neon("#e6a84e" if launch else "#77cdb7", .52 if launch else .48,
                      name="launch_enamel" if launch else "health_enamel")
    if launch:
        for xoff in (-.46, 0, .46):
            g.add(mf.box(.15, .028, .95 - abs(xoff) * .5).move(x + xoff, top + .005, z), cue,
                  collide=None, shadows=False)
        g.jump_pad((x, top + .025, z), speed=24.0, radius=radius, model=False)
    else:
        cross = mf.concat([mf.box(.74, .026, .23), mf.box(.23, .025, .74).move(0, .003, 0)])
        g.add(cross.move(x, top + .005, z), cue, collide=None, shadows=False)
        g.health_station((x, top + .025, z), radius=radius, model=False)


FFA = [
    (-102, .05, -58, 15), (-88.5, .05, -46, 60), (-97, .05, 18, 125), (-100, .05, 67, 127.5),
    (-97.5, DECK_Y + .05, 52, 88), (-61, .05, 64, 180), (-51, .05, 31, 90), (-58, .05, 5, 90),
    (-13, .05, 59, 90), (15, .05, 69, 195), (44, .05, 67, 180), (63, .05, 37, 180),
]


def build_markers(s):
    team_starts = [
        (-83.5, 49, 120.4), (-97.5, 30, 105), (-97.5, 37, 110), (-97.5, 44, 100),
        (-90.5, 30, 115), (-90.5, 44, 108), (-83.5, 30, 120), (-83.5, 37, 112),
        (-97.5, 55, 120), (-90.5, 55, 122), (-83.5, 55, 125), (-75.0, 55, 108),
    ]
    loot = [
        (-86, .05, 45), (-93, .05, 62), (14, .05, 13), (22, .05, 14), (18, .05, 20), (-97, .05, 3), (-88.5, .05, -27),
        (-96, .05, -56.5), (-82.5, .05, -68), (-90.5, DECK_Y + .05, 49),
        (-83.5, DECK_Y + .05, 63), (-75.5, DECK_Y + .05, 36.5),
        (-59, .05, -13), (-41, .05, -24), (-30, .05, 4),
        (-9, DAIS_H + .06, 5), (-12, 18.77, DRUM_Z),
        (BARREL[0] - 3.3, 10.23, BARREL[1] - 2), (GOV[0] + 5, GOV_BRIDGE + .05, GOV[1]),
        (-37, .05, 64), (-18, .05, 54), (12, .05, 64.5), (43, .05, 66),
        (59, .05, 50), (12, COMB_H + .05, 35.15), (-12, .05, 25),
        (37, .05, 35),
    ]
    for k in (0, 1):
        g = s.group(yaw=k * 180)
        for x, z, yaw in team_starts:
            g.team_spawn(k + 1, (x, DECK_Y + .05, z), yaw=yaw)
        for x, y, z, yaw in FFA:
            g.spawn((x, y, z), yaw=yaw)
        for p in loot:
            g.loot(p)
        fixture(g, -54, 23)
        fixture(g, -12, -24)
        fixture(g, -86, -8, launch=True)
        fixture(g, 36, 61, launch=True)
    s.warmup((-62.5, .05, 2.8), yaw=92.5)
    s.bounds(-W - T, -D - T, W + T, D + T)
    s.kill_floor(-13)
    s.team_launch(pods=False)
    s.camera_far(1100)


# ----------------------------------------------------------------------------------------------- environment
def build_env(s):
    e = s.env
    e.sun(azimuth=coat.art.LAMP[0], elevation=31, color="#ffd9b4", intensity=.58, shadowStrength=.58)
    e.sky(mode="panorama", panorama="panorama.jpg", energy=1.0, yaw=0.0, zenith="#3a2270", horizon="#b48cf0", nadir="#3a1a5c", sunGlow=0.0, sunRadius=0.0, clouds=0.0, horizonHaze=0.0)
    e.ambient(sky="#b9a6f4", equator="#b097ea", ground="#9d7bd2", intensity=1.0)
    e.reflections(.55)
    e.fog(density=0.0009, color="#7f5cc8")


def main():
    s = mf.Scene("lullaby", title="LULLABY", creator="Opus + Sol", env="golden_hour")
    s.host_preset("DUET SKIRMISH", mode="respawn", teams=2, max_players=6, walk=1.5,
                  fling=1.9, damage=1.5, vehicles=False, zone_enabled=False)
    build_env(s)
    build_case(s)
    build_key(s)
    for k in (0, 1):
        g = s.group(yaw=180.0 * k)
        build_tray_side(g, k)
        build_movement_side(g, k)
        build_salon_side(g, k)
    build_dais_and_dancer(s)
    dress_floor(s)
    build_markers(s)
    coat.second_coat(s, MAT, LEGS, DRUMS, BARRELS)


if __name__ == "__main__":
    main()
