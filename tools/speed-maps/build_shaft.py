"""Copy of campaign/mapforge/maps/shaft/build.py (the old map, unchanged in play) with the second coat on top.

    python3 build_shaft.py [--look] [--check] [--install]      COAT_PROOF=<folder> rebuilds the old map alone

SHAFT v2 (forge:shaft) - FALLKEEPER prototype test course, rebuilt by SHAFT2 (2026-12-05).

A pale monumental massif standing in a sea of haze. One low sun from the west-south-west (13 degrees).
- Spawn terrace (0, 0, 0): calm plaza on the massif top, looking north up the Drop.
- The Drop (Catch), centre (0, 0, 44): kept exactly as v1 in layout (ledges 20 / 60 / 110 m, smooth overhang,
  climbing route); two tall sun slots added in its west wall; its column now plunges into the haze.
- The Gap (Catch): near rim x = 42, far rim x = 112, floor y = -90 (unchanged). New: a takeoff tower beside the
  near rim with a diving board, and an iron catch pole under the board's drop line.
- The Void (Wake): open sky west of a jetty. Stone needles rise out of the haze; the goal crown stands on a
  smooth needle (cannot be grabbed) at y = 96, out of single-throw reach of every solid grip.
- The Well (Catch + Wake; Chorus was cut 2026-12-05): a round drum 36 m across hung off the massif's south side,
  128 m deep. Its lining cannot be grabbed; grips are the rim, one ring ledge at -66 m and the floor.
  Sun slots on its west side throw blades of light inside. A door at the bottom leads to an outside rung rib
  (the slow way out when the rules are off).

Run:  python3 build.py [--install] [--no-preview]
Numbers for the layout gates: python3 gates.py (after a build).
"""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.expanduser("~/ashfall/tools/mapforge"))
import mapforge as mf  # noqa: E402
from mapforge import materials as MM  # noqa: E402
from mapforge import noise as nz  # noqa: E402
from mapforge import texgen as TG  # noqa: E402

SUN_AZ, SUN_EL = 245.0, 13.0
KILL_Y = -160.0          # below the Well floor (-148) and the chasm floor (-90)
COLLIDE_DEPTH = -166.0   # collision on cliffs and needles stops just under the kill floor
DEEP = -330.0            # render depth of everything that rises out of the haze

s = mf.Scene("shaft", title="SHAFT", creator="SHAFT2", env="golden_hour")

# ============================================================================ environment (no-kit look)
# The look kit (R30LookWorld) replaces sky, ambient and stone at run time while a new-game switch is on and keeps
# this sun bearing. Without the kit, these values follow LOOK's recommendation for a forge sky.
s.env.sky(zenith=[0.075, 0.11, 0.235], horizon=[0.86, 0.66, 0.46], nadir=[0.08, 0.12, 0.22],
          sunGlow=0.85, sunRadius=0.7, clouds=0.10, horizonHaze=0.9, hazeColor=[0.60, 0.58, 0.60])
s.env.sun(azimuth=SUN_AZ, elevation=SUN_EL, color=[1.0, 0.82, 0.58], intensity=0.95, shadows=True,
          shadowStrength=0.85)
s.env.ambient(sky=[0.34, 0.40, 0.56], equator=[0.33, 0.36, 0.48], ground=[0.19, 0.21, 0.28], intensity=1.0)
s.env.fog(density=0.0016, color=[0.60, 0.58, 0.60], enabled=True)
s.env.reflections(intensity=0.55)


# ============================================================================ textures (own generators)
def _blocks(size, courses, blocks, bond, seed):
    """Running-bond block layout over one tile: returns (row, block id, distance to the nearest joint in px)."""
    X, Y = nz.grid(size)
    yy = Y * courses
    row = np.floor(yy).astype(np.int64)
    uu = X * blocks + bond * (row % 2)
    col = np.floor(uu).astype(np.int64) % blocks
    fy = yy - row
    fu = uu - np.floor(uu)
    dy = np.minimum(fy, 1 - fy) * size / courses
    dx = np.minimum(fu, 1 - fu) * size / blocks
    return row, col, np.minimum(dx, dy)


def fk_ashlar(size=512, seed=0, color="#cdc7bb", courses=5, blocks=2, bond=0.5, joint=0.22, tone=0.05,
              mottle=0.05, roughness=0.86, rev=2):
    """Monumental chalk-stone ashlar: big calm blocks, soft wide joints, per-block tone, low mottling."""
    row, col, d = _blocks(size, courses, blocks, bond, seed)
    jt = 1 - TG.smooth(0.6, 3.2, d)                     # joint line ~3 px wide, soft edges
    edge = 1 - TG.smooth(2.0, 10.0, d)                  # slight wear near block edges
    btone = (nz.rand01(row, col, seed=seed) - 0.5) * 2 * tone
    m = TG.n01(size, 3, 4, seed + 3, warp=0.6) - 0.5
    a = TG.rgb(color)[None, None] * (1 + btone[..., None] + mottle * m[..., None] - 0.04 * edge[..., None])
    a *= (1 - joint * jt)[..., None]
    h = 0.85 - 0.9 * jt + 0.08 * m - 0.05 * edge
    r = roughness + 0.04 * m + 0.05 * jt
    return TG.out(a, h, r, 0.0, 1 - 0.35 * jt)


def fk_strata(size=512, seed=0, color="#a9a59c", dark="#8e8b86", bands=5, grain=0.02, wobble=0.05, roughness=0.92,
              rev=3):
    """Calm natural bedrock: a few soft, nearly level strata, very little grain (no cracks, no cells)."""
    X, Y = nz.grid(size)
    wob = (TG.n01(size, 1, 3, seed, warp=0.2) - 0.5) * wobble
    layer = (Y + wob) * bands
    li = np.floor(layer)
    pick = nz.rand01(np.mod(li, bands).astype(np.int64), seed=seed)
    lf = layer - li
    soft = TG.smooth(0.0, 0.18, lf) * TG.smooth(1.0, 0.82, lf)
    t = np.clip(0.35 + 0.5 * pick + 0.15 * (soft - 1), 0, 1)
    a = TG.mix(TG.rgb(dark) * np.ones((size, size, 3)), TG.rgb(color) * np.ones((size, size, 3)), t)
    g = TG.n01(size, 12, 3, seed + 1) - 0.5
    a *= (1 + grain * g)[..., None]
    h = 0.5 * t + 0.2 * g + 0.3 * soft
    return TG.out(a, h, roughness + 0.03 * g, 0.0, 0.92 + 0.08 * soft)


def fk_smooth(size=512, seed=0, color="#cfd0d2", cloud=0.035, roughness=0.5, rev=2):
    """Polished lining stone: nearly uniform with large faint clouding. Reads as 'nothing to hold'."""
    m = TG.n01(size, 2, 4, seed, warp=1.0) - 0.5
    v = TG.n01(size, 5, 3, seed + 7, warp=1.4) - 0.5
    a = TG.rgb(color)[None, None] * (1 + cloud * m[..., None] + 0.5 * cloud * v[..., None])
    return TG.out(a, 0.5 + 0.1 * m, roughness + 0.05 * m, 0.0, 1.0)


for _fn in (fk_ashlar, fk_strata, fk_smooth):
    TG.GENERATORS[_fn.__name__] = _fn


def stone(name, gen, params, tile, mapping="world", size=512, tint=(1, 1, 1, 1), **kw):
    return MM.Material(name, gen, params, tile, mapping, size, tint, **kw)


# Main walls: bone-white ashlar, 2.4 m courses and 6 m blocks (the look kit draws the same scale).
stone_bone = stone("stone_bone", "fk_ashlar", dict(color="#dad9d5", courses=5, blocks=2, joint=0.18), 12.0,
                   roughness=0.9, normal=0.45, bump=0.6, sharpness=6.0)
stone_grey = stone_bone.variant("stone_grey", tint="#dfdcd6")                   # warm grey piers and backs
stone_floor = stone("stone_floor", "fk_ashlar", dict(color="#d2d1ce", courses=2, blocks=2, bond=0.0, joint=0.16,
                                                     tone=0.035, mottle=0.04), 12.0,
                    roughness=0.88, normal=0.3, bump=0.5, sharpness=8.0)
stone_ledge = stone("stone_ledge", "fk_ashlar", dict(color="#e6e4df", courses=1, blocks=1, joint=0.0, tone=0.0,
                                                     mottle=0.03), 4.0, mapping="uv",
                    roughness=0.82, normal=0.2, bump=0.3)
rock_deep = stone("stone_deep_rock", "fk_strata", dict(color="#b9b8b4", dark="#a4a3a0", bands=4, wobble=0.05), 40.0,
                  roughness=0.92, normal=0.35, bump=0.5, sharpness=4.0)
stone_smooth = stone("stone_smooth_lining", "fk_smooth", dict(color="#c9ccd1"), 9.0, mapping="uv",
                     roughness=0.5, normal=0.1, bump=0.3)
dark_iron = mf.mat.painted_metal(name="dark_iron", color="#2b2f36", wear=0.22, panels=0, rivets=False, tile=3.0,
                                 roughness=0.6, metallic=0.35, bump=0.3, normal=0.3)
stone_far = mf.mat.flat("#dfe0e6", roughness=0.9, name="stone_far_city")
# FIXESART: iron is kept for machinery (the Drop's beam and its counterweights). Rungs, rails, braces, trims and floor
# rings are the city's stone: pale ledge stone in relief, or this dark inlaid stone.
stone_inlay = stone("stone_inlay", "fk_ashlar", dict(color="#807f7b", courses=1, blocks=1, joint=0.0, tone=0.0,
                                                     mottle=0.03), 4.0, mapping="uv",
                    roughness=0.86, normal=0.2, bump=0.3, tint=(0.36, 0.36, 0.38, 1.0))


PROOF = os.environ.get("COAT_PROOF")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import shaft_coat  # noqa: E402
if not PROOF:
    shaft_coat.restone(globals())


# ============================================================================ helpers
def compass(az_deg, r, cx=0.0, cz=0.0):
    a = math.radians(az_deg)
    return cx + r * math.sin(a), cz + r * math.cos(a)


def sector_poly(r_in, r_out, a0, a1, step=7.5, cx=0.0, cz=0.0):
    """Annular sector footprint between compass bearings a0..a1 (degrees clockwise from north)."""
    n = max(1, int(math.ceil(abs(a1 - a0) / step)))
    angs = np.linspace(a0, a1, n + 1)
    outer = [compass(a, r_out, cx, cz) for a in angs]
    inner = [compass(a, r_in, cx, cz) for a in angs[::-1]]
    return outer + inner


def sector(r_in, r_out, a0, a1, y0, y1, step=7.5, cx=0.0, cz=0.0, rows=1):
    """Solid annular sector, optionally cut into `rows` stacked pieces (vertices for vertex-colour gradients)."""
    poly = sector_poly(r_in, r_out, a0, a1, step, cx, cz)
    ys = np.linspace(y0, y1, rows + 1)
    return mf.concat([mf.prism(poly, ys[k + 1] - ys[k], y0=ys[k]) for k in range(rows)])


def stacked_prism(poly, levels, holes=()):
    """Prism cut at the given heights so vertex colours can carry a depth gradient."""
    return mf.concat([mf.prism(poly, levels[k + 1] - levels[k], holes=holes, y0=levels[k])
                      for k in range(len(levels) - 1)])


def chamfer_rect(x0, z0, x1, z1, c):
    return [(x0 + c, z0), (x1 - c, z0), (x1, z0 + c), (x1, z1 - c), (x1 - c, z1), (x0 + c, z1), (x0, z1 - c),
            (x0, z0 + c)]


def deep_tint(mesh, top=0.0, depth=230.0, far=(0.40, 0.48, 0.66) if PROOF else (1.0, 0.86, 0.60)):
    """Things below the terrace fade toward ink blue (vertex colour; the kit also adds its own height haze)."""
    if not PROOF:
        far = (1.0, 0.86, 0.60)
    y = mesh.P[:, 1]
    t = np.clip((top - y) / depth, 0, 1) ** 0.85
    c = np.array([1.0, 1.0, 1.0]) * (1 - t[:, None]) + np.asarray(far) * t[:, None]
    mesh.C[:, :3] *= c.astype(mesh.C.dtype)
    return mesh


def add_deep(target, mesh, mat, collide_part=None, **kw):
    """Add a mesh that reaches down into the haze: render all of it, collide only above COLLIDE_DEPTH."""
    deep_tint(mesh)
    target.add(mesh, mat, collide=None, hung=True, **kw)
    if collide_part is not None:
        target.add(collide_part, mat, collide="mesh", visible=False)


def add_rungs(parent, x, z, y0, y1, yaw=0.0, step=1.2, width=1.2, depth=0.4, mat=stone_ledge):
    """Human-sized stone rungs (FIXESART: no longer iron): the scale cue and the slow way up."""
    parts, plain = [], []
    y = y0
    while y <= y1 + 1e-4:
        parts.append(mf.box(width, 0.12, depth, bevel=0.02).rotate(y=yaw).move(x, y, z))
        plain.append(mf.box(width, 0.12, depth, bevel=0.0).rotate(y=yaw).move(x, y, z))
        y += step
    if parts:                                                                    # second coat: drawn without the 2 cm bevels, collision as it was
        parent.add(mf.concat(plain), mat, shadows=False, collider=mf.concat(parts))


def add_notches(parent, x, z, y0, y1, yaw=0.0, step=4.8, width=1.8, depth=0.45, mat=None):
    """Pale stone scale ribs every few metres on a pier face."""
    parts = []
    y = y0
    while y <= y1 + 1e-4:
        parts.append(mf.box(width, 0.3, depth, bevel=0.0).rotate(y=yaw).move(x, y, z))
        y += step
    if parts:
        parent.add(mf.concat(parts), mat or stone_ledge, collide="box", shadows=False)


def parapet(parent, p0, p1, h=1.05, t=0.7, cap=True):
    """Low wall with a clean pale cap between two (x, z) points on the y = 0 ground."""
    (x0, z0), (x1, z1) = p0, p1
    L = math.hypot(x1 - x0, z1 - z0)
    yaw = math.degrees(math.atan2(x1 - x0, z1 - z0))
    cx, cz = (x0 + x1) / 2, (z0 + z1) / 2
    parent.add(mf.box(t, h - 0.14, L, bevel=0.04).rotate(y=yaw).move(cx, -0.05, cz), stone_bone, collide="box",
               shadows=True)
    if cap:
        parent.add(mf.box(t + 0.16, 0.16, L + 0.12, bevel=0.03).rotate(y=yaw).move(cx, h - 0.2, cz), stone_ledge,
                   collide="box", shadows=False)


# ============================================================================ bounds and rules
s.bounds(-64, -78, 162, 70)
s.camera_far(1900)
s.kill_floor(KILL_Y)
s.team_launch(pods=False)

# ============================================================================ 1. THE MASSIF (no terrain heightfield)
# Main block x -30..42, z -32..30 (the near rim of the Gap is its east face); island x 112..160 (the far rim).
WX, WZ = -10.0, -52.0                      # the Well drum's centre (section 6)
R_CROWN = 23.0


def notched_south(poly_pts, z_edge, r):
    """Replace the straight south edge z = z_edge by the drum crown's arc where the circle reaches past it."""
    dx = math.sqrt(max(0.0, r * r - (z_edge - WZ) ** 2))
    xa, xb = WX - dx, WX + dx
    arc = [(WX + r * math.sin(math.radians(a)), WZ + r * math.cos(math.radians(a)))
           for a in np.linspace(math.degrees(math.atan2(xb - WX, z_edge - WZ)),
                                math.degrees(math.atan2(xa - WX, z_edge - WZ)), 13)]
    out = []
    for k, (x, z) in enumerate(poly_pts):
        out.append((x, z))
        nx_, nz_ = poly_pts[(k + 1) % len(poly_pts)]
        if abs(z - z_edge) < 1e-6 and abs(nz_ - z_edge) < 1e-6 and min(x, nx_) < xa < max(x, nx_):
            out += arc[::-1] if x < nx_ else arc
    return out


MAIN_TOP = notched_south(chamfer_rect(-30, -32, 42, 21, 4.0), -32.0, R_CROWN)
# The chasm faces stay flush and vertical (x = 42, x = 112): only outer faces step in under the cornice.
MAIN_ROCK = [(-28.5, -26.5), (-24.5, -30.5), (38.0, -30.5), (42.0, -26.5), (42.0, 17.0), (38.0, 19.5),
             (-24.5, 19.5), (-28.5, 15.5)]
ISLE_TOP = chamfer_rect(112, -32, 160, 21, 5.0)
ISLE_ROCK = [(112.0, -27.0), (112.0, 17.0), (114.5, 19.5), (154.5, 19.5), (158.5, 15.5), (158.5, -26.5),
             (154.5, -30.5), (116.5, -30.5)]
COMMON = [(-28.0, -24.0), (-22.0, -30.0), (152.0, -30.0), (158.0, -24.0), (158.0, 15.0), (154.0, 19.0),
          (-22.0, 19.0), (-28.0, 13.0)]

massif = s.group((0, 0, 0))
# Masonry crown band, 10 m: the ground everybody walks on and a cornice that overhangs the rock by 1.5 m.
for poly in (MAIN_TOP, ISLE_TOP):
    massif.add(mf.prism(poly, 9.7, y0=-10.0), stone_bone, collide="mesh", shadows=True)
    massif.add(mf.prism(poly, 0.3, y0=-0.3), stone_floor, collide="mesh", shadows=False)
# Natural rock to the chasm floor, then the common root down into the haze.
for poly in (MAIN_ROCK, ISLE_ROCK):
    add_deep(massif, stacked_prism(poly, [-90.3, -50.0, -10.0]), rock_deep,
             mf.prism(poly, 80.3, y0=-90.3), shadows=True)
add_deep(massif, stacked_prism(COMMON, [DEEP, -250.0, -170.0, -90.3]), rock_deep,
         mf.prism(COMMON, -90.3 - COLLIDE_DEPTH, y0=COLLIDE_DEPTH), shadows=True)
massif.add(deep_tint(mf.box(70.0, 0.3, 49.0).move(77.0, -90.3, -5.5)), stone_floor, collide="box", shadows=False)

# Buttresses: a slow vertical rhythm on the outer faces (6 m wide, 3.5 m deep), rising from the haze to the cornice.
buttress_spots = [(-30.0, z, 90) for z in (-14.0, 8.0)] + [(x, -32.0, 0) for x in (16.0, 32.0)] + \
                 [(x, 21.0, 0) for x in (30.0,)] + [(160.0, z, 90) for z in (-16.0, 8.0)] + \
                 [(x, -32.0, 0) for x in (126.0, 146.0)] + [(x, 21.0, 0) for x in (126.0, 146.0)]
for bx, bz, yaw in buttress_spots:
    w, d = 6.0, 3.6
    m = mf.concat([mf.box(w, h1 - h0, d, bevel=0.1).rotate(y=yaw).move(bx, h0, bz)
                   for h0, h1 in ((DEEP, -250.0), (-250.0, -170.0), (-170.0, -90.0), (-90.0, -40.0), (-40.0, -11.0))])
    col = mf.box(w, -11.0 - COLLIDE_DEPTH, d).rotate(y=yaw).move(bx, COLLIDE_DEPTH, bz)
    add_deep(massif, m, stone_grey, col, shadows=True)
    massif.add(mf.box(w + 0.6, 1.2, d + 0.6, bevel=0.06).rotate(y=yaw).move(bx, -11.2, bz), stone_ledge,
               collide="box", shadows=False)

# Calm ground: no heightfield. Pale inlaid paths join the terrace to each area (render only, 2 cm proud).
inlays, borders = [], []
for (x0, z0, x1, z1) in ((13.5, -2.0, 41.6, 2.0), (-29.9, -2.0, -13.5, 2.0), (-2.0, 13.5, 2.0, 20.9),
                         (-5.0, -29.6, -1.0, -13.5)):
    inlays.append(mf.box(x1 - x0, 0.02, z1 - z0).move((x0 + x1) / 2, 0.0, (z0 + z1) / 2))
    if x1 - x0 > z1 - z0:
        for zz in (z0 - 0.35, z1 + 0.35):
            borders.append(mf.box(x1 - x0, 0.02, 0.5).move((x0 + x1) / 2, 0.0, zz))
    else:
        for xx in (x0 - 0.35, x1 + 0.35):
            borders.append(mf.box(0.5, 0.02, z1 - z0).move(xx, 0.0, (z0 + z1) / 2))
massif.add(mf.concat(inlays), stone_ledge, collide=None, shadows=False)
massif.add(mf.concat(borders), stone_grey, collide=None, shadows=False)

# Edge parapets on the massif rim (bots and walkers stay on top; flings go over them).
for a, b in [((-30, -8), (-30, -6)), ((-30, 6), (-30, 13)),
             ((-26, 21), (-20, 21)), ((14, -32), (36, -32)), ((42, 17), (38, 21)),
             ((42, -28), (38, -32)), ((117, 21), (155, 21)), ((117, -32), (155, -32)),
             ((160, -27), (160, 16)), ((112, 12), (112, 17)), ((112, -28), (112, -27)),
             ((112, -17), (112, -12))]:
    parapet(massif, a, b)
# Near rim of the Gap: parapet except the crossing line (z -6..6) and the tower's drop line (z -26..-18).
for a, b in [((42, 8), (42, 16)), ((42, -16), (42, -8))]:
    parapet(massif, a, b)

# ============================================================================ 2. SPAWN TERRACE (0, 0, 0)
terrace = s.group((0, 0, 0))
ring = mf.prism(mf.regular_polygon(13.5, 8, phase=22.5), 0.02, holes=[mf.regular_polygon(11.2, 8, phase=22.5)],
                y0=0.0)
core = mf.prism(mf.regular_polygon(4.2, 8, phase=22.5), 0.02, y0=0.0)
terrace.add(mf.concat([ring, core]), stone_ledge, collide=None, shadows=False)
terrace.add(mf.prism(mf.regular_polygon(1.6, 8, phase=22.5), 0.03, holes=[mf.regular_polygon(1.1, 8, phase=22.5)],
                     y0=0.0), stone_inlay, collide=None, shadows=False)
# Four corner pylons with low wing walls: big simple cover with clean grabbable lips.
for ang in (45, 135, 225, 315):
    px, pz = compass(ang, 19.0)
    terrace.add(mf.box(2.4, 6.0, 2.4, bevel=0.08).rotate(y=ang).move(px, -0.1, pz), stone_bone, collide="box")
    terrace.add(mf.box(2.8, 0.4, 2.8, bevel=0.05).rotate(y=ang).move(px, 5.85, pz), stone_ledge, collide="box",
                shadows=False)
    for side in (-1, 1):
        wx, wz = compass(ang + side * 14.0, 17.2)
        terrace.add(mf.box(5.2, 1.1, 0.8, bevel=0.05).rotate(y=ang + 90).move(wx, -0.05, wz), stone_grey,
                    collide="box", shadows=True)
        terrace.add(mf.box(5.4, 0.15, 1.0, bevel=0.03).rotate(y=ang + 90).move(wx, 1.0, wz), stone_ledge,
                    collide="box", shadows=False)
# Two long benches on the team sides (hang-height cover, 1.3 m lip).
for sx in (-1, 1):
    terrace.add(mf.box(1.4, 1.2, 8.0, bevel=0.06).move(sx * 9.0, -0.05, 7.0), stone_grey, collide="box")
    terrace.add(mf.box(1.6, 0.15, 8.2, bevel=0.03).move(sx * 9.0, 1.12, 7.0), stone_ledge, collide="box",
                shadows=False)


def stoa(x0, z0, x1, z1, open_side, columns):
    """Open colonnade: back and end walls, a roof slab with a pale cornice, columns on the open side."""
    H, T = 5.6, 0.8
    cx, cz = (x0 + x1) / 2, (z0 + z1) / 2
    w, d = x1 - x0, z1 - z0
    walls = []
    if open_side in ("e", "w"):
        bx = x0 + T / 2 if open_side == "e" else x1 - T / 2
        walls.append(mf.box(T, H, d, bevel=0.05).move(bx, -0.05, cz))
        for zz in (z0 + T / 2, z1 - T / 2):
            walls.append(mf.box(w, H, T, bevel=0.05).move(cx, -0.05, zz))
        fx = x1 - 0.7 if open_side == "e" else x0 + 0.7
        cols = [mf.box(1.2, H, 1.2, bevel=0.06).move(fx, -0.05, z0 + (z1 - z0) * (k + 1) / (columns + 1))
                for k in range(columns)]
    else:
        bz = z1 - T / 2 if open_side == "s" else z0 + T / 2
        walls.append(mf.box(w, H, T, bevel=0.05).move(cx, -0.05, bz))
        for xx in (x0 + T / 2, x1 - T / 2):
            walls.append(mf.box(T, H, d, bevel=0.05).move(xx, -0.05, cz))
        fz = z0 + 0.7 if open_side == "s" else z1 - 0.7
        cols = [mf.box(1.2, H, 1.2, bevel=0.06).move(x0 + (x1 - x0) * (k + 1) / (columns + 1), -0.05, fz)
                for k in range(columns)]
    terrace.add(mf.concat(walls), stone_bone, collide="box", shadows=True)
    terrace.add(mf.concat(cols), stone_grey, collide="box", shadows=True)
    terrace.add(mf.box(w + 0.8, 0.8, d + 0.8, bevel=0.06).move(cx, H - 0.1, cz), stone_bone, collide="box",
                shadows=True)
    terrace.add(mf.box(w + 1.1, 0.22, d + 1.1, bevel=0.03).move(cx, H + 0.7, cz), stone_ledge, collide="box",
                shadows=False)


stoa(-29.6, -27.0, -21.4, -9.0, "e", 3)      # team 1, opens east onto the terrace
stoa(19.6, 12.6, 38.4, 20.8, "s", 3)         # team 2, opens south onto the terrace
# Plain non-glowing scoreboard on a plinth at the south-east of the terrace, facing the warm-up.
terrace.add(mf.box(6.6, 1.6, 1.4, bevel=0.06).rotate(y=315).move(14.6, -0.05, -15.4), stone_grey, collide="box")
s.scoreboard((14.2, 3.0, -15.0), yaw=315, width=5.2, height=2.6, mat=stone_grey, trim=stone_inlay)

# ============================================================================ 3. THE DROP (Catch) - layout from v1
drop = s.group((0, 0, 44))
R_SHAFT = 22.5
drop.add(mf.prism(mf.regular_polygon(23.5, 12, phase=15), 1.4, y0=-1.4), stone_floor, collide="mesh", shadows=False)
drop.add(mf.prism(mf.regular_polygon(14.0, 12, phase=15), 0.02, holes=[mf.regular_polygon(11.5, 12, phase=15)],
                  y0=0.001), stone_ledge, collide=None, shadows=False)
drop.add(mf.slab(22.0, 3.2, 1.4).move(0, -0.02, -23.0), stone_floor, collide="box", shadows=False)
# The Drop's root column: the shaft stands on the massif's north edge and plunges into the haze.
col_poly = mf.regular_polygon(29.5, 20, phase=9)
add_deep(drop, stacked_prism(col_poly, [DEEP, -250.0, -170.0, -90.0, -30.0, -1.45]), rock_deep,
         mf.prism(col_poly, -1.45 - COLLIDE_DEPTH, y0=COLLIDE_DEPTH), shadows=True)

SLOT_SEGMENTS = {-105.0: (96.0, 142.0), -135.0: (100.0, 138.0)}   # sun slots (bearing of segment centre)
LOW_SLOTS = {-135: (14.0, 80.0), -105: (66.0, 88.0)}               # lower slots, clear of the 60 m ledge
seg_angles = np.linspace(-150, 150, 11)
for i in range(len(seg_angles) - 1):
    a0, a1 = math.radians(seg_angles[i]), math.radians(seg_angles[i + 1])
    amid = 0.5 * (a0 + a1)
    adeg = math.degrees(amid)
    chord = 2.0 * (R_SHAFT + 2.8) * math.sin(0.5 * abs(a1 - a0)) + 1.6
    r_mid = R_SHAFT + 2.6
    cx, cz = r_mid * math.sin(amid), r_mid * math.cos(amid)
    low_slot = LOW_SLOTS.get(round(adeg))
    if low_slot is None:
        drop.add(mf.box(chord, 90.5, 5.2, bevel=0.12).rotate(y=adeg).move(cx, -0.5, cz), stone_bone, collide="box",
                 shadows=True)
    else:
        sw, (sy0, sy1) = 3.2, low_slot
        side_w = (chord - sw) / 2
        tx, tz = math.cos(amid), -math.sin(amid)
        for sgn in (-1, 1):
            off = sgn * (sw / 2 + side_w / 2)
            drop.add(mf.box(side_w, 90.5, 5.2, bevel=0.1).rotate(y=adeg).move(cx + tx * off, -0.5, cz + tz * off),
                     stone_bone, collide="box", shadows=True)
        drop.add(mf.box(sw + 0.1, sy0 + 0.5, 5.2).rotate(y=adeg).move(cx, -0.5, cz), stone_bone, collide="box",
                 shadows=True)
        drop.add(mf.box(sw + 0.1, 90.0 - sy1, 5.2).rotate(y=adeg).move(cx, sy1, cz), stone_bone, collide="box",
                 shadows=True)
        drop.add(mf.box(sw + 0.5, 0.35, 5.6, bevel=0.03).rotate(y=adeg).move(cx, sy0 - 0.2, cz), stone_ledge,
                 collide="box", shadows=False)
    cx_u, cz_u = (r_mid + 0.8) * math.sin(amid), (r_mid + 0.8) * math.cos(amid)
    slot = None
    for key, span in SLOT_SEGMENTS.items():
        if abs(adeg - key) < 1.0:
            slot = span
    if slot is None:
        drop.add(mf.box(chord * 0.96, 59.2, 4.4, bevel=0.12).rotate(y=adeg).move(cx_u, 90.0, cz_u), stone_bone,
                 collide="box", shadows=True)
    else:
        # A 3.2 m wide, ~40 m tall slot through the upper wall: the low sun throws a blade of light across the shaft.
        sw, (sy0, sy1) = 3.2, slot
        side_w = (chord * 0.96 - sw) / 2
        tx, tz = math.cos(amid), -math.sin(amid)        # along the wall
        for sgn in (-1, 1):
            off = sgn * (sw / 2 + side_w / 2)
            drop.add(mf.box(side_w, 59.2, 4.4, bevel=0.1).rotate(y=adeg).move(cx_u + tx * off, 90.0, cz_u + tz * off),
                     stone_bone, collide="box", shadows=True)
        drop.add(mf.box(sw + 0.1, sy0 - 90.0, 4.4).rotate(y=adeg).move(cx_u, 90.0, cz_u), stone_bone, collide="box",
                 shadows=True)
        drop.add(mf.box(sw + 0.1, 149.2 - sy1, 4.4).rotate(y=adeg).move(cx_u, sy1, cz_u), stone_bone, collide="box",
                 shadows=True)
        drop.add(mf.box(sw + 0.5, 0.35, 4.8, bevel=0.03).rotate(y=adeg).move(cx_u, sy0 - 0.2, cz_u), stone_ledge,
                 collide="box", shadows=False)
    drop.add(mf.box(chord * 0.98, 0.8, 5.0, bevel=0.06).rotate(y=adeg).move(cx_u, 149.2, cz_u), stone_ledge,
             collide="box", shadows=False)

for adeg in seg_angles:
    rad = math.radians(adeg)
    r_pier = R_SHAFT + 4.5
    px, pz = r_pier * math.sin(rad), r_pier * math.cos(rad)
    drop.add(mf.box(3.4, 152.5, 7.6, bevel=0.14).rotate(y=adeg).move(px, -0.5, pz), stone_grey, collide="box",
             shadows=True)
    irx, irz = (R_SHAFT - 0.3) * math.sin(rad), (R_SHAFT - 0.3) * math.cos(rad)
    drop.add(mf.box(1.4, 148.5, 1.4, bevel=0.06).rotate(y=adeg).move(irx, 0.0, irz), stone_grey, collide="box",
             shadows=False)
    nx, nz_ = (R_SHAFT - 0.85) * math.sin(rad), (R_SHAFT - 0.85) * math.cos(rad)
    add_notches(drop, nx, nz_, 4.0, 146.0, yaw=adeg, step=4.0, width=1.6, depth=0.6)

for sx in (-1, 1):
    gx, gz = sx * 12.8, -21.2
    drop.add(mf.box(4.8, 149.5, 6.2, bevel=0.14).move(gx, -0.5, gz), stone_bone, collide="box", shadows=True)
    drop.add(mf.box(5.4, 1.0, 6.8, bevel=0.08).move(gx, 149.0, gz), stone_ledge, collide="box", shadows=False)
    add_notches(drop, gx - sx * 2.25, gz, 4.0, 146.0, yaw=90 if sx > 0 else 270, step=4.0, width=3.2, depth=0.6)

drop.add(mf.beam((-12.5, 144.0, -19.5), (12.5, 144.0, -19.5), w=1.4, h=1.8, bevel=0.06), dark_iron, collide="box",
         shadows=True)
for cx_w, cz_w, y_w in [(-18.5, 11.0, 74.0), (18.5, 11.0, 48.0)]:
    drop.add(mf.beam((cx_w, 148.0, cz_w), (cx_w, y_w + 6.0, cz_w), w=0.22, h=0.22), dark_iron, collide="box",
             shadows=False, hung=True)
    drop.add(mf.box(2.2, 6.5, 2.2, bevel=0.08).move(cx_w, y_w, cz_w), dark_iron, collide="box", shadows=False,
             hung=True)
    drop.add(mf.box(2.5, 0.35, 2.5, bevel=0.03).move(cx_w, y_w + 6.5, cz_w), dark_iron, collide="box", shadows=False,
             hung=True)

# Ledge 1: 20 m (NW), with a runged buttress from the floor.
drop.add(mf.box(10.0, 1.75, 12.0, bevel=0.08).rotate(y=315).move(-13.5, 18.0, 13.5), stone_grey, collide="box",
         shadows=True)
drop.add(mf.box(10.4, 0.25, 12.4, bevel=0.04).rotate(y=315).move(-13.5, 19.75, 13.5), stone_ledge, collide="box",
         shadows=False)
drop.add(mf.box(3.5, 19.70, 3.0, bevel=0.06).rotate(y=325).move(-11.2, 0.0, 16.0), stone_bone, collide="box",
         shadows=True)
add_rungs(drop, -10.1, 14.5, 1.2, 19.2, yaw=325, step=1.2, width=1.4, depth=0.55)
# Ledge 2: 60 m (W) over a smooth flared overhang (unreachable from below).
overhang_prof = [(-23.2, 34.0), (-7.0, 58.0), (-7.0, 59.75), (-23.2, 59.75)]
drop.add(mf.extrude_xy(overhang_prof, depth=13.5), stone_grey, collide="mesh", shadows=True)
drop.add(mf.box(16.4, 0.25, 13.8, bevel=0.04).move(-15.1, 59.75, 0.0), stone_ledge, collide="box", shadows=False)
drop.add(mf.box(15.6, 0.85, 0.6, bevel=0.04).move(-15.0, 60.0, 6.5), stone_bone, collide="box", shadows=False)
drop.add(mf.box(15.6, 0.85, 0.6, bevel=0.04).move(-15.0, 60.0, -6.5), stone_bone, collide="box", shadows=False)
# Ledge 3: the 110 m gallery (N) and the slow climbing route up the E/NE wall.
drop.add(mf.box(18.0, 3.2, 12.5, bevel=0.10).move(0.0, 106.55, 16.5), stone_grey, collide="box", shadows=True)
drop.add(mf.box(18.4, 0.25, 12.9, bevel=0.05).move(0.0, 109.75, 16.5), stone_ledge, collide="box", shadows=False)
drop.add(mf.box(6.5, 1.8, 5.2, bevel=0.08).move(-2.5, 107.95, 7.6), stone_bone, collide="box", shadows=False)
drop.add(mf.box(6.8, 0.25, 5.5, bevel=0.04).move(-2.5, 109.75, 7.6), stone_ledge, collide="box", shadows=False)
climb_stops = [(115, 10.0, 5.5, 3.5), (102, 20.0, 5.5, 3.5), (88, 32.0, 5.5, 3.5), (74, 44.0, 5.5, 3.5),
               (60, 56.0, 5.5, 3.5), (46, 68.0, 5.5, 3.5), (32, 80.0, 5.5, 3.5), (20, 92.0, 5.5, 3.5),
               (10, 102.0, 6.0, 3.8)]
prev_y = 0.0
for ang, y_top, cw, cd in climb_stops:
    rad = math.radians(ang)
    rx, rz = (R_SHAFT - cd * 0.45) * math.sin(rad), (R_SHAFT - cd * 0.45) * math.cos(rad)
    drop.add(mf.box(cw, 1.4, cd, bevel=0.06).rotate(y=ang).move(rx, y_top - 1.65, rz), stone_grey, collide="box",
             shadows=False)
    drop.add(mf.box(cw + 0.3, 0.25, cd + 0.3, bevel=0.03).rotate(y=ang).move(rx, y_top - 0.25, rz), stone_ledge,
             collide="box", shadows=False)
    crad = math.radians(ang + 5.0)
    px, pz = (R_SHAFT - 0.5) * math.sin(crad), (R_SHAFT - 0.5) * math.cos(crad)
    drop.add(mf.box(2.0, (y_top - prev_y) + 0.8, 1.2, bevel=0.04).rotate(y=ang + 5.0).move(px, prev_y - 0.1, pz),
             stone_bone, collide="box", shadows=False)
    rnx, rnz = (R_SHAFT - 1.0) * math.sin(crad), (R_SHAFT - 1.0) * math.cos(crad)
    add_rungs(drop, rnx, rnz, prev_y + 1.0, y_top - 0.5, yaw=ang + 5.0, step=1.2, width=1.4, depth=0.55)
    prev_y = y_top
drop.add(mf.box(2.2, 8.2, 1.2, bevel=0.04).move(4.5, 101.5, 22.0), stone_bone, collide="box", shadows=False)
add_rungs(drop, 4.5, 21.5, 102.8, 109.5, yaw=0.0, step=1.2, width=1.4, depth=0.55)

# ============================================================================ 4. THE GAP (Catch)
gap = s.group((0, 0, 0))
# Takeoff tower beside the near rim: top deck 77.5 m, i.e. 77 m above the catch pole's head.
TX, TZ, TOP = 32.0, -22.0, 77.5
gap.add(mf.box(7.0, TOP - 1.6, 7.0, bevel=0.12).move(TX, -0.2, TZ), stone_bone, collide="box", shadows=True)
gap.add(mf.box(9.4, 1.4, 9.4, bevel=0.08).move(TX, TOP - 1.7, TZ), stone_grey, collide="box", shadows=True)
gap.add(mf.box(9.8, 0.3, 9.8, bevel=0.04).move(TX, TOP - 0.3, TZ), stone_ledge, collide="box", shadows=False)
for sx, sz in ((-1, -1), (-1, 1), (1, -1), (1, 1)):                 # corner piers: stepped silhouette
    gap.add(mf.box(1.6, TOP - 6.0, 1.6, bevel=0.06).move(TX + sx * 3.9, -0.2, TZ + sz * 3.9), stone_grey,
            collide="box", shadows=True)
# Diving board east over the rim; its end (x 47) is the drop line.
gap.add(mf.box(7.5, 0.6, 2.6, bevel=0.05).move(TX + 3.5 + 3.75, TOP - 0.6, TZ), stone_grey, collide="box",
        shadows=True)
gap.add(mf.box(7.7, 0.14, 2.8, bevel=0.02).move(TX + 3.5 + 3.75, TOP - 0.1, TZ), stone_ledge, collide="box",
        shadows=False)
gap.add(mf.beam((TX + 3.5, TOP - 6.0, TZ), (TX + 9.0, TOP - 0.7, TZ), w=0.5, h=0.7), stone_grey, collide="box",
        shadows=True)
add_rungs(gap, TX - 3.72, TZ, 1.0, TOP - 2.2, yaw=90, step=1.2, width=1.3, depth=0.45)
for face, yaw in ((-1, 0), (1, 0)):
    add_notches(gap, TX, TZ + face * 3.7, 4.0, TOP - 8.0, yaw=yaw, step=4.8, width=2.6, depth=0.5)
# Catch rail: a pale stone bar (iron until FIXESART) standing 0.6 m off the cliff face, just inside the board's end (x 43.0). A player who steps
# off the board falls past it within arm's reach and catches it; the brackets sit behind it, out of the drop line.
PX = 42.6
gap.add(mf.cylinder(0.17, 33.4, 12).move(PX, -32.8, TZ), stone_ledge, collide="mesh", shadows=True, hung=True)
gap.add(mf.sphere(0.2).move(PX, 0.6, TZ), stone_ledge, collide=None, shadows=False)
for by in (0.0, -16.0, -32.2):
    gap.add(mf.beam((41.7, by, TZ), (PX, by, TZ), w=0.3, h=0.4), stone_grey, collide="box", shadows=True)
# Rung tracks on both cliff faces: the slow way back out of the chasm.
for cz in (-12.0, 12.0):
    gap.add(mf.box(1.4, 89.8, 3.2, bevel=0.06).move(42.6, -90.2, cz), stone_grey, collide="box", shadows=False)
    add_rungs(gap, 43.45, cz, -88.2, -1.2, yaw=90, step=1.4, width=1.4, depth=0.5)
    gap.add(mf.box(1.4, 89.8, 3.2, bevel=0.06).move(111.4, -90.2, cz), stone_grey, collide="box", shadows=False)
    add_rungs(gap, 110.55, cz, -88.2, -1.2, yaw=270, step=1.4, width=1.4, depth=0.5)
# Chasm floor features (-90): two monoliths and end walls so walkers do not stroll off into the haze.
for mx, mz, mh in ((60.0, -9.0, 4.5), (93.0, 10.0, 6.0)):
    gap.add(mf.box(4.0, mh, 6.5, bevel=0.08).move(mx, -90.1, mz), stone_bone, collide="box", shadows=True)
    gap.add(mf.box(4.4, 0.25, 6.9, bevel=0.03).move(mx, -90.1 + mh, mz), stone_ledge, collide="box", shadows=False)
for zz in (-29.6, 18.6):
    gap.add(mf.box(70.0, 1.1, 0.8, bevel=0.04).move(77.0, -90.1, zz), stone_grey, collide="box", shadows=False)
    gap.add(mf.box(70.2, 0.15, 1.0, bevel=0.03).move(77.0, -89.1, zz), stone_ledge, collide="box", shadows=False)
# The island: a framing gate at its east end and a few big cover blocks; landing zone x 120..142 kept open.
for sz in (-1, 1):
    gap.add(mf.box(4.5, 26.0, 4.5, bevel=0.1).move(151.0, -0.2, sz * 8.5), stone_bone, collide="box", shadows=True)
    add_notches(gap, 148.6, sz * 8.5, 4.0, 22.0, yaw=90, step=4.8, width=2.4, depth=0.5)
gap.add(mf.box(5.2, 3.4, 22.6, bevel=0.1).move(151.0, 25.6, 0.0), stone_grey, collide="box", shadows=True)
ridge = mf.extrude_xy([(148.2, 28.95), (153.8, 28.95), (151.0, 32.3)], depth=22.6)   # pitched: not a perch
gap.add(ridge, stone_ledge, collide="mesh", shadows=True)
for bx, bz, by, bw, bd in ((128.0, -19.0, 2.6, 7.0, 3.0), (138.0, 19.5, 3.4, 3.0, 7.0), (146.0, -9.0, 1.3, 2.5, 6.0)):
    gap.add(mf.box(bw, by, bd, bevel=0.08).move(bx, -0.05, bz), stone_grey, collide="box", shadows=True)
    gap.add(mf.box(bw + 0.3, 0.2, bd + 0.3, bevel=0.03).move(bx, by - 0.1, bz), stone_ledge, collide="box",
            shadows=False)

# ============================================================================ 5. THE VOID (Wake)
void = s.group((0, 0, 0))
# Jetty from the west edge into open sky, carried on a deep corbel.
void.add(mf.box(32.0, 2.0, 10.0, bevel=0.08).move(-46.0, -2.2, 0.0), stone_bone, collide="box", shadows=True)
void.add(mf.box(32.0, 0.2, 10.4, bevel=0.03).move(-46.0, -0.2, 0.0), stone_floor, collide="box", shadows=False)
corbel = mf.extrude_xy([(-30.0, -2.0), (-62.0, -2.0), (-62.0, -4.0), (-30.0, -28.0)], depth=8.0)
void.add(corbel, stone_grey, collide="mesh", shadows=True)
for sz in (-1, 1):
    parapet(void, (-31.0, sz * 4.6), (-58.0, sz * 4.6))
void.add(mf.box(1.2, 0.3, 10.4, bevel=0.03).move(-61.6, -0.15, 0.0), stone_ledge, collide="box", shadows=False)
void.add(mf.beam((-62.3, -0.7, -4.6), (-62.3, -0.7, 4.6), w=0.3, h=0.3), stone_grey, collide="box", shadows=False)


def needle(cx, cz, top, r=3.0, smooth_shaft=False, seg=4, crown_r=None, solid=True,
           far=(0.74, 0.80, 0.95)):
    """A slender stone pier rising out of the haze. smooth_shaft: player-only collision (cannot be grabbed)."""
    poly = mf.regular_polygon(r, seg, phase=180.0 / seg)
    poly = [(x + cx, z + cz) for x, z in poly]
    levels = [DEEP, -250.0, -170.0, -100.0, -40.0, top - 1.2]
    shaft = stacked_prism(poly, levels)
    mat = stone_smooth if smooth_shaft else rock_deep          # monolithic bedrock piers, no block courses
    deep_tint(shaft, depth=300.0, far=far)
    void.add(shaft, mat, collide=None, shadows=True, hung=True)
    if solid:
        col = mf.prism(poly, top - 1.2 - COLLIDE_DEPTH, y0=COLLIDE_DEPTH)
        void.add(col, mat, collide="mesh", visible=False, layer="player" if smooth_shaft else "world")
    if not smooth_shaft:
        rings = []
        y = top - 24.0
        while y > -150.0:
            ring_poly = [(x + cx, z + cz) for x, z in mf.regular_polygon(r + 0.45, seg, phase=180.0 / seg)]
            rings.append(mf.prism(ring_poly, 0.9, y0=y))
            y -= 24.0
        void.add(deep_tint(mf.concat(rings), depth=300.0, far=far), stone_ledge, collide="mesh" if solid else None, shadows=False, hung=True)
        if solid:
            ap = r * math.cos(math.pi / seg)
            add_rungs(void, cx, cz - ap - 0.15, top - 26.0, top - 2.0, yaw=0.0, step=1.2, width=1.0, depth=0.4)
        cap = [(x + cx, z + cz) for x, z in mf.regular_polygon((crown_r or r + 1.4), seg, phase=180.0 / seg)]
        neck = [(x + cx, z + cz) for x, z in mf.regular_polygon(0.5 * (r + (crown_r or r + 1.4)), seg,
                                                                phase=180.0 / seg)]
        void.add(mf.prism(neck, 1.2, y0=top - 2.4), stone_grey, collide="mesh" if solid else None, shadows=True,
                 hung=True)
        void.add(mf.prism(cap, 1.0, y0=top - 1.25), stone_grey, collide="mesh" if solid else None, shadows=True,
                 hung=True)
        void.add(mf.prism(cap, 0.25, y0=top - 0.25), stone_ledge, collide="mesh" if solid else None, shadows=False,
                 hung=True)


# Stepping needles: tops well below the goal (more than one 45 m/s rise below it).
VOID_NEEDLES = [(-98.0, 22.0, -14.0), (-145.0, -2.0, 6.0), (-184.0, 16.0, -36.0), (-170.0, -74.0, 20.0),
                (-282.0, 52.0, 60.0)]                  # N5: the ladder's base under the Spire's halo
for nx_, nz2, top in VOID_NEEDLES:
    needle(nx_, nz2, top, r=3.6, crown_r=5.6)
# The goal: a crown at 96 m on a smooth needle (player-only collision: no grip below the crown).
GX, GZ, GTOP = -225.0, -50.0, 96.0
needle(GX, GZ, GTOP - 20.0, r=4.0, smooth_shaft=True, seg=12)


def goal_disc(r, y0, h, n=24):
    return mf.prism([(x + GX, z + GZ) for x, z in mf.regular_polygon(r, n, phase=7.5)], h, y0=y0)


corbel_profile = [(4.05, GTOP - 21.0), (5.2, GTOP - 12.0), (8.6, GTOP - 5.0), (10.3, GTOP - 2.8)]
taper = mf.lathe(corbel_profile, seg=24).move(GX, 0, GZ)
void.add(taper, stone_smooth, collide=None, shadows=True, hung=True)
void.add(mf.lathe(corbel_profile, seg=24).move(GX, 0, GZ), stone_smooth, collide="mesh", visible=False,
         layer="player")
void.add(goal_disc(10.5, GTOP - 2.8, 2.5), stone_bone, collide="mesh", shadows=True)     # lowest grip: 93.2 m
void.add(goal_disc(10.5, GTOP - 0.3, 0.3), stone_floor, collide="mesh", shadows=False)
void.add(mf.prism([(x + GX, z + GZ) for x, z in mf.regular_polygon(10.75, 24, phase=7.5)], 0.55,
                  holes=[[(x + GX, z + GZ) for x, z in mf.regular_polygon(9.85, 24, phase=7.5)]], y0=GTOP - 0.05),
         stone_ledge, collide="mesh", shadows=False)
# The Sky Ring: a great stone ring standing on the crown, turned to face the jetty, the low sun behind it.
RING_YAW = 253.0                                    # bearing from the jetty end to the goal
RING_R, RING_W, RING_D = 13.0, 2.4, 2.6
ring_outer = [(RING_R * math.sin(math.radians(a)), RING_R * math.cos(math.radians(a)) + RING_R)
              for a in np.arange(0, 360, 7.5)]
ring_inner = [(x * (RING_R - RING_W) / RING_R, (y - RING_R) * (RING_R - RING_W) / RING_R + RING_R)
              for x, y in ring_outer]
sky_ring = mf.extrude_xy(ring_outer, depth=RING_D, holes=[ring_inner[::-1]]).rotate(y=RING_YAW).move(GX, GTOP - 0.4,
                                                                                                    GZ)
void.add(sky_ring, stone_bone, collide="mesh", shadows=True)
# Two plinth blocks seat the ring on the platform.
for side in (-1, 1):
    ox, oz = compass(RING_YAW + 90.0, side * 4.2)
    void.add(mf.box(3.0, 1.3, RING_D + 1.2, bevel=0.06).rotate(y=RING_YAW).move(GX + ox, GTOP - 0.1, GZ + oz),
             stone_grey, collide="box", shadows=True)
# The Spire: the Void's goal. A halo at 260-263 m on a smooth needle out in the open sky (ARTPROPS, lowered from 297 m:
# about three ribbon catches from N5). Every grip on the map is too low or too far for a charged throw, one air catch
# and a knot throw to reach it (gates.py checks the two-throw envelope with distance): only ribbons get there.
# It stands west of pier N5 (top 60 m): a player hanging on N5's west face is 8.3 m from the Spire's axis, so a
# ribbon ladder from there rises through the halo's open centre (r 9). From the jetty it stands right of the Sky Ring.
SPX, SPZ = -282.0 - 3.96 - 0.55 - 8.3, 52.0
HALO_Y = 297.0          # the installed map still has the higher halo; the coat keeps it


def disc_at(r, n=24, cx=SPX, cz=SPZ, phase=7.5):
    return [(x + cx, z + cz) for x, z in mf.regular_polygon(r, n, phase=phase)]


needle(SPX, SPZ, HALO_Y + 3.0, r=3.4, smooth_shaft=True, seg=12)
# A long finial keeps the Spire's height in the skyline now that the halo sits lower: a collar at the halo, then a
# slow taper to a needle point about 29 m above it (player-only collision, so it gives no grips).
spire_top = [(3.45, HALO_Y + 1.8), (2.75, HALO_Y + 4.5), (2.05, HALO_Y + 9.0), (1.15, HALO_Y + 17.0),
             (0.45, HALO_Y + 25.5), (0.01, HALO_Y + 29.0)]
void.add(mf.lathe(spire_top, seg=12).move(SPX, 0, SPZ), stone_smooth, collide=None, shadows=True, hung=True)
void.add(mf.lathe(spire_top, seg=12).move(SPX, 0, SPZ), stone_smooth, collide="mesh", visible=False, layer="player")
void.add(mf.prism(disc_at(15.0), 2.4, holes=[disc_at(9.0)], y0=HALO_Y), stone_bone, collide="mesh", shadows=True,
         hung=True)
void.add(mf.prism(disc_at(15.35), 0.55, holes=[disc_at(14.45)], y0=HALO_Y + 2.35), stone_ledge, collide="mesh",
         shadows=False, hung=True)
void.add(mf.prism(disc_at(9.55), 0.55, holes=[disc_at(8.65)], y0=HALO_Y + 2.35), stone_ledge, collide="mesh",
         shadows=False, hung=True)
spokes = [mf.beam(compass(a, 3.3, SPX, SPZ) + (0,), compass(a, 9.2, SPX, SPZ) + (0,), w=0.9, h=1.4) for a in ()]
for a in (10.0, 100.0, 190.0, 280.0):          # spokes clear of the ladder line (bearing 90 from the Spire)
    (x0, z0), (x1, z1) = compass(a, 3.3, SPX, SPZ), compass(a, 9.2, SPX, SPZ)
    spokes.append(mf.beam((x0, HALO_Y + 1.0, z0), (x1, HALO_Y + 1.0, z1), w=0.9, h=1.4, bevel=0.05))
void.add(mf.concat(spokes), stone_grey, collide="box", shadows=True, hung=True)

# Far needles: silhouettes in the sun haze (render only).
for fx, fz, ftop, fr in ((-330.0, 120.0, 60.0, 4.0), (-360.0, -150.0, 140.0, 5.0), (-420.0, 20.0, 20.0, 4.5),
                         (-300.0, -260.0, 85.0, 4.0), (-260.0, 200.0, 30.0, 3.5)):
    needle(fx, fz, ftop, r=fr * 1.3, crown_r=fr * 1.3 + 2.0, solid=False, far=(0.85, 0.89, 1.0))

# ============================================================================ 6. THE WELL (Catch + Wake)
R_IN, R_WALL = 18.0, 21.0
FLOOR_Y = -148.0      # more than a charged throw plus one air catch (about 129 m) below the rim
well = s.group((0, 0, 0))
SLOTS = [192.0, 214.0, 236.0, 258.0, 280.0, 302.0]   # bearings of the sun slots (sun at 245)
SLOT_W = 10.5                               # degrees (about 3.3 m at the lining)
SLOT_Y = (-142.0, -8.0)
DOOR = (95.0, 8.0, FLOOR_Y, FLOOR_Y + 4.2)  # bearing, width deg, y0, y1


def wall_ring(r0, r1, y0, y1, mat, layer, gaps=(), rows=1):
    """Ring wall between y0 and y1 with angular gaps [(centre, width_deg, gy0, gy1)]."""
    cuts = sorted([(c - w / 2, c + w / 2, gy0, gy1) for c, w, gy0, gy1 in gaps])
    pieces = []
    for k in range(len(cuts)):                          # full-height arcs between gaps (wrapping)
        a = cuts[k][1]
        b = cuts[(k + 1) % len(cuts)][0] + (360.0 if k == len(cuts) - 1 else 0.0)
        if b > a:
            pieces.append(sector(r0, r1, a, b, y0, y1, cx=WX, cz=WZ, rows=rows))
    for c0, c1, gy0, gy1 in cuts:                       # above and below each gap
        if gy0 > y0:
            pieces.append(sector(r0, r1, c0, c1, y0, max(y0, gy0), step=2.0, cx=WX, cz=WZ))
        if gy1 < y1:
            pieces.append(sector(r0, r1, c0, c1, min(y1, gy1), y1, step=2.0, cx=WX, cz=WZ))
    m = mf.concat(pieces)
    deep_tint(m)
    well.add(m, mat, collide="mesh", shadows=True, layer=layer)


gaps = [(b, SLOT_W, SLOT_Y[0], SLOT_Y[1]) for b in SLOTS] + [DOOR]
# Smooth lining (cannot be grabbed) and the drum's masonry body (also player-only: no chimneys up the slots).
wall_ring(R_IN, R_IN + 0.45, FLOOR_Y, 0.0, stone_smooth, "player", gaps, rows=6)
wall_ring(R_IN + 0.45, R_WALL, FLOOR_Y, 0.0, stone_bone, "player", gaps, rows=6)
# Base column under the floor, down into the haze.
base_poly = [compass(a, R_WALL, WX, WZ) for a in np.arange(0, 360, 7.5)][::-1]
add_deep(well, stacked_prism(base_poly, [DEEP, -250.0, -170.0, FLOOR_Y - 2.0]), stone_bone,
         mf.prism(base_poly, FLOOR_Y - 2.0 - COLLIDE_DEPTH, y0=COLLIDE_DEPTH), shadows=True)
floor_poly = [compass(a, R_IN + 0.5, WX, WZ) for a in np.arange(0, 360, 7.5)][::-1]
well.add(deep_tint(mf.prism(floor_poly, 2.0, y0=FLOOR_Y - 2.0)), stone_floor, collide="mesh", shadows=False)
well.add(deep_tint(mf.prism([compass(a, 6.0, WX, WZ) for a in np.arange(0, 360, 11.25)][::-1], 0.03,
                            holes=[[compass(a, 4.6, WX, WZ) for a in np.arange(0, 360, 11.25)][::-1]], y0=FLOOR_Y)),
         stone_inlay, collide=None, shadows=False)
# Crown: walkable rim (world), inner lip parapet (the grip at the top), outer parapet open to the north.
crown = sector(R_WALL, R_CROWN, 0.0, 360.0, -10.0, 0.0, cx=WX, cz=WZ)   # world: grabbable from outside only
well.add(crown, stone_bone, collide="mesh", shadows=True)
well.add(sector(R_IN, R_IN + 0.8, 0.0, 360.0, 0.0, 0.9, cx=WX, cz=WZ), stone_bone, collide="mesh", shadows=True)
well.add(sector(R_IN - 0.08, R_IN + 0.88, 0.0, 360.0, 0.9, 1.05, cx=WX, cz=WZ), stone_ledge, collide="mesh",
         shadows=False)
well.add(sector(R_CROWN - 0.6, R_CROWN, 40.0, 320.0, 0.0, 0.9, cx=WX, cz=WZ), stone_bone, collide="mesh",
         shadows=True)
well.add(sector(R_CROWN - 0.68, R_CROWN + 0.08, 40.0, 320.0, 0.9, 1.05, cx=WX, cz=WZ), stone_ledge, collide="mesh",
         shadows=False)
well.add(sector(R_CROWN, R_CROWN + 0.6, 0.0, 360.0, -3.6, -2.4, cx=WX, cz=WZ), stone_ledge, collide="mesh",
         shadows=False)
# Bottom door -> outside balcony -> rung rib up the drum's east flank to the crown (the slow way out).
db = DOOR[0]
bx, bz = compass(db, R_WALL + 2.4, WX, WZ)
well.add(deep_tint(mf.box(5.0, 1.0, 5.0, bevel=0.06).rotate(y=db).move(bx, FLOOR_Y - 1.0, bz)), stone_bone,
         collide="box", shadows=True)
rib_b = db - 10.0
rx, rz = compass(rib_b, R_WALL + 0.9, WX, WZ)
rib = mf.box(2.2, -10.0 - (FLOOR_Y - 1.0), 1.9, bevel=0.06).rotate(y=rib_b).move(rx, FLOOR_Y - 1.0, rz)
well.add(deep_tint(rib), stone_grey, collide="box", shadows=True, hung=True)
rrx, rrz = compass(rib_b, R_WALL + 2.0, WX, WZ)
add_rungs(well, rrx, rrz, FLOOR_Y + 1.0, -10.6, yaw=rib_b, step=1.2, width=1.3, depth=0.4)

# ============================================================================ 7. THE DEAD CITY (backdrop, no collision)
city = []
rng = np.random.default_rng(23)
for k, (az, dist, top, w) in enumerate([(345, 700, 90, 30), (160, 760, 140, 40),
                                         (20, 880, 260, 56), (52, 720, 140, 38), (84, 940, 200, 48),
                                         (118, 780, 110, 36), (150, 860, 230, 50), (176, 700, 70, 32)]):
    cx, cz = compass(az, dist * 1.55, 40.0, 0.0)      # far enough that the haze takes most of them
    top, w = top * 1.5, w * 1.4
    yaw = float(rng.uniform(0, 90))
    body = mf.box(w, top + 420.0, w).rotate(y=yaw).move(cx, -420.0, cz)
    mid = mf.box(w * 0.78, 0.22 * top + 20.0, w * 0.78).rotate(y=yaw).move(cx, top, cz)
    crown_t = mf.box(w * 0.5, 0.12 * top + 14.0, w * 0.5).rotate(y=yaw).move(cx, top + 0.22 * top + 20.0, cz)
    city += [body, mid, crown_t]
cm = mf.concat(city)
deep_tint(cm, top=60.0, depth=420.0, far=(0.80, 0.85, 0.98))
s.add(cm, stone_far, collide=None, shadows=False, hung=True)

# ============================================================================ 8. GAMEPLAY MARKERS
s.warmup((0.0, 0.05, -13.0), yaw=0.0)
s.route((0, 0, -9), (0, 0, 18), width=4.0)          # terrace -> Drop mouth
s.route((14, 0, 0), (40, 0, 0), width=3.0)          # terrace -> Gap rim
s.route((-14, 0, 0), (-56, 0, 0), width=3.0)        # terrace -> jetty end
s.route((-3, 0, -16), (-3, 0, -28), width=3.0)      # terrace -> Well rim

ffa = [((16.0, 0.05, 2.0), 90.0), ((-16.0, 0.05, -2.0), 270.0), ((6.0, 0.05, -20.0), 180.0),
       ((-4.0, 0.05, 12.0), 0.0), ((36.0, 0.05, 6.0), 90.0), ((30.0, 0.05, -10.0), 60.0),
       ((-18.0, 0.05, -26.0), 200.0), ((-22.0, 0.05, 14.0), 270.0), ((-8.0, 0.05, 52.0), 135.0),
       ((11.0, 0.05, 38.0), 300.0), ((-15.0, 60.05, 44.0), 90.0), ((0.0, 110.05, 60.5), 180.0),
       ((128.0, 0.05, 12.0), 240.0), ((140.0, 0.05, -18.0), 300.0), ((-48.0, 0.05, 2.0), 270.0),
       ((77.0, -89.95, 14.0), 180.0)]
for pos, yaw in ffa:
    s.spawn(pos, yaw=yaw)
for k in range(6):
    s.team_spawn(1, (-27.6 + (k // 3) * 1.6, 0.05, -24.75 + (k % 3) * 9.0 if k % 3 < 2 else -11.25), yaw=90.0)
    s.team_spawn(2, (21.9 + (k % 3) * 9.4 if k % 3 < 2 else 36.1, 0.05, 18.6 - (k // 3) * 1.6), yaw=180.0)

for lp in [(-5.0, 0.05, 11.0), (8.0, 0.05, -8.0), (8.0, 0.05, 22.0), (-8.0, 0.05, -24.0),
           (11.0, 0.05, 50.0), (-13.5, 20.05, 54.0), (-12.5, 60.05, 44.0), (0.0, 110.05, 57.0),
           (TX, TOP + 0.05, TZ), (30.0, 0.05, 8.0), (124.0, 0.05, -8.0), (134.0, 0.05, 12.0), (144.0, 0.05, 6.0),
           (-52.0, 0.05, 0.0), (77.0, -89.95, -2.0), (WX, FLOOR_Y + 0.05, WZ)]:
    s.loot(lp)

# ============================================================================ build
if PROOF:
    s.bake_ao(rays=16, radius=4.0, strength=0.5, floor=0.66)
    s.build(PROOF, cell=80)
else:
    shaft_coat.finish(globals(), "--look" in sys.argv, "--install" in sys.argv)
