#!/usr/bin/env python3
"""AMP SKY (forge:amp-sky) - SPEED flagship map for momentum flight, jump pads and full-3D aerial cover.

A punk-rock concert blown up to giant scale and hung in a midnight sky: a 144 m stage deck, four towering
guitar-amp stacks, two colossal floating electric guitars, a floating drum kit whose kick drum is a 10 m tunnel
you can fly straight through, tilted brass cymbals, vinyl record platforms, crossed drumsticks, and a lighting-truss
cathedral with high-dive towers at 66 m.

Four altitude tiers:  0-6 m stage floor | 12-26 m amps, guitars, risers | 28-46 m drum kit, cymbals, vinyl
| 48-70 m truss, speaker arrays, dive decks.

    python3 tools/speed-maps/build_amp_sky.py            # build + verify + preview + check + install into SPEED
    python3 tools/speed-maps/build_amp_sky.py --no-install

Uses the mapforge toolkit (~/ashfall/tools/mapforge) read-only. It never calls mapforge's install(), which targets
the unity checkout; this script seals and indexes the map inside the SPEED checkout itself.
SPEED gravity is 9.8 m/s^2 both ways (R26FreefallTuning), so every pad arc below is solved with g = 9.8.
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
STAGE = os.path.join(HERE, "build", "amp-sky")          # gitignored staging (build/ is ignored repo-wide)
OUT = os.path.join(STAGE, "forge-amp-sky")
PREVIEWS = os.path.join(SPEED, "deliverables", "wave2e-previews")
SLUG, MAP_ID, TITLE, CREATOR = "amp-sky", "forge:amp-sky", "AMP SKY", "SPEED"
G = 9.8
TEXREV = 3   # bump when a custom generator below changes (the texture cache keys on params, not code)

# =============================================================================================== custom textures
# Original procedural, seamless generators registered into mapforge's generator table at run time.


def _amp_grille(size=512, seed=0, color="#2b2622", thread="#a58a55", weave=16, rev=TEXREV, **_):
    """Basket-weave speaker grille cloth: blocks of crossing gold/charcoal threads."""
    X, Y = nz.grid(size)
    w = weave
    bx = (np.floor(X * w / 2) + np.floor(Y * w / 2)) % 2
    tx = np.sin(Y * w * 3 * 2 * np.pi) * 0.5 + 0.5
    ty = np.sin(X * w * 3 * 2 * np.pi) * 0.5 + 0.5
    h = np.where(bx > 0, tx, ty)
    m = tg.n01(size, 6, 4, seed)
    t = tg.smooth(0.35, 0.75, h) * (0.7 + 0.3 * m)
    a = tg.mix(tg.rgb(color) * np.ones((size, size, 3)), tg.rgb(thread) * np.ones((size, size, 3)), t * 0.75)
    a *= (0.82 + 0.22 * tg.n01(size, 3, 4, seed + 3))[..., None]
    return tg.out(a, h * 0.6 + m * 0.2, 0.92, 0.0, 0.85 + 0.15 * h)


def _tolex(size=512, seed=0, color="#363035", scuff="#6a5a50", rev=TEXREV, **_):
    """Worn black tolex leather: pebble grain, scuffed lighter patches, darker grime."""
    cells = nz.tile_worley(size, 40, seed)[0]
    grain = tg.norm(cells)
    m = tg.n01(size, 5, 5, seed + 1, warp=0.5)
    sc = tg.smooth(0.62, 0.8, tg.n01(size, 8, 5, seed + 2, warp=0.8))
    a = tg.rgb(color) * (0.85 + 0.25 * grain[..., None]) * (0.9 + 0.2 * m[..., None])
    a = tg.mix(a, tg.rgb(scuff) * np.ones_like(a), sc * 0.55)
    r = 0.62 + 0.15 * grain + 0.15 * sc
    return tg.out(a, grain * 0.7 - sc * 0.2, r, 0.0, 0.85 + 0.15 * grain)


def _brass(size=512, seed=0, color="#d4a849", dark="#6f5420", rev=TEXREV, **_):
    """Cymbal bronze: concentric lathe tone-grooves around the tile centre, hammer dimples, bright bell."""
    X, Y = nz.grid(size)
    r = np.hypot(X - 0.5, Y - 0.5)
    groove = np.sin(r * 2 * np.pi * 34) * 0.5 + 0.5
    dimples = tg.norm(nz.tile_worley(size, 14, seed)[0])
    m = tg.n01(size, 4, 4, seed + 1)
    bell = 1 - tg.smooth(0.07, 0.13, r)
    edge = tg.smooth(0.43, 0.5, r)
    a = tg.rgb(color) * (0.78 + 0.18 * groove[..., None] + 0.1 * m[..., None])
    a = tg.mix(a, tg.rgb(dark) * np.ones_like(a), edge * 0.6 + (1 - dimples) * 0.12)
    a *= (1 + 0.12 * bell)[..., None]
    h = groove * 0.5 * (1 - bell) + dimples * 0.4
    rough = 0.34 + 0.12 * (1 - groove) * (1 - bell) + 0.1 * edge
    return tg.out(a, h, rough, 1.0, 0.9 + 0.1 * groove)


def _vinyl(size=512, seed=0, color="#2d2833", sheen="#5d5568", rev=TEXREV, **_):
    """Vinyl record: fine concentric grooves, silent track gaps, run-out ring; the label is separate geometry."""
    X, Y = nz.grid(size)
    r = np.hypot(X - 0.5, Y - 0.5)
    groove = np.sin(r * 2 * np.pi * 52) * 0.5 + 0.5
    gaps = np.zeros_like(r)
    for g0 in (0.21, 0.27, 0.33, 0.39, 0.45):
        gaps = np.maximum(gaps, 1 - tg.smooth(0.0, 0.006, np.abs(r - g0)))
    runout = 1 - tg.smooth(0.16, 0.175, r)
    play = (1 - gaps) * (1 - runout)
    m = tg.n01(size, 3, 3, seed)
    a = tg.mix(tg.rgb(color) * np.ones((size, size, 3)), tg.rgb(sheen) * np.ones((size, size, 3)),
               (groove * 0.35 * play + gaps * 0.5 + 0.1 * m)[..., None])
    return tg.out(a, groove * 0.4 * play - gaps * 0.3, 0.28 + 0.2 * gaps, 0.0)


def _fretboard(size=512, seed=0, wood="#4a2a1c", dark="#25140d", fret="#d6d2c8", pearl="#efe6d8", frets=4, rev=TEXREV, **_):
    """Rosewood fretboard along U: grain streaks, nickel frets across, pearl dot inlays (V = 0.3 is the centre line)."""
    X, Y = nz.grid(size)
    grain = tg.norm(nz.fbm2(X * 3, Y * 3, 4, seed=seed, period=3) * 0.6 + nz.fbm2(X * 2, Y * 24, 3, seed=seed + 5, period=2) * 0.4)
    m = tg.n01(size, 4, 4, seed + 1)
    a = tg.mix(tg.rgb(wood) * np.ones((size, size, 3)), tg.rgb(dark) * np.ones((size, size, 3)), (grain * 0.7 + 0.2 * m)[..., None])
    u = (X * frets) % 1
    fr = 1 - tg.smooth(0.0, 0.018, np.minimum(u, 1 - u))
    dots = np.zeros_like(X)
    for k in range(frets):
        if k % 2 == 0:
            cx = (k + 0.5) / frets
            d = np.hypot(np.minimum(np.abs(X - cx), 1 - np.abs(X - cx)), (Y - 0.3) * 1.0)
            dots = np.maximum(dots, 1 - tg.smooth(0.03, 0.04, d))
    a = tg.mix(a, tg.rgb(pearl) * np.ones_like(a), dots)
    a = tg.mix(a, tg.rgb(fret) * np.ones_like(a), fr)
    h = grain * 0.2 + fr * 0.9 + dots * 0.15
    return tg.out(a, h, 0.7 - 0.45 * fr - 0.3 * dots, fr)


def _stage_steel(size=512, seed=0, color="#77737f", chip="#a3a0a8", panels=2, rev=TEXREV, **_):
    """Distressed painted stage deck: steel plates, raised diamond tread, scuffs and bare-metal chips."""
    X, Y = nz.grid(size)
    p = panels
    u = (X * p) % 1
    v = (Y * p) % 1
    edge = np.minimum(np.minimum(u, 1 - u), np.minimum(v, 1 - v))
    seam = 1 - tg.smooth(0.0, 0.01 * p, edge)
    d = 24
    a1 = ((X + Y) * d) % 1
    a2 = ((X - Y) * d) % 1
    tread = (1 - tg.smooth(0.0, 0.12, np.abs(a1 - 0.5) - 0.32)) * ((X * d * 2 + Y * d * 2) % 2 < 1) + \
            (1 - tg.smooth(0.0, 0.12, np.abs(a2 - 0.5) - 0.32)) * ((X * d * 2 + Y * d * 2) % 2 >= 1)
    tread = np.clip(tread, 0, 1)
    m = tg.n01(size, 4, 5, seed)
    sc = tg.smooth(0.6, 0.78, tg.n01(size, 10, 5, seed + 1, warp=0.6))
    a = tg.rgb(color) * (0.86 + 0.18 * m[..., None]) * (1 - 0.35 * seam[..., None])
    a = tg.mix(a, tg.rgb(chip) * np.ones_like(a), np.clip(sc * 0.6 + tread * 0.18, 0, 1))
    h = tread * 0.5 - seam * 0.8 + m * 0.15
    return tg.out(a, h, 0.62 - 0.2 * tread * sc - 0.1 * sc, sc * 0.6 + tread * 0.2, 1 - 0.3 * seam)


def _lacquer(size=512, seed=0, color="#e8e2dc", rev=TEXREV, **_):
    """Pale gloss lacquer with soft metal-flake mottling; vertex colour paints it crimson / volt / violet."""
    m = tg.n01(size, 10, 4, seed)
    f = tg.n01(size, 40, 2, seed + 1)
    a = tg.rgb(color) * (0.9 + 0.08 * m[..., None] + 0.07 * f[..., None])
    return tg.out(a, m * 0.1, 0.22 + 0.1 * f, 0.0)


CUSTOM = {"amp_grille": _amp_grille, "tolex": _tolex, "cymbal_brass": _brass, "vinyl_groove": _vinyl,
          "fretboard": _fretboard, "stage_steel": _stage_steel, "lacquer": _lacquer}
tg.GENERATORS.update(CUSTOM)


def _code_hash(fn):
    import inspect
    return hashlib.sha1(inspect.getsource(fn).encode()).hexdigest()[:10]


def custom_mat(name, gen, tile, size=512, **kw):
    # the generator's own source text is part of the texture-cache key, so edits always regenerate
    return mf.Material(name, gen=gen, params={"rev": TEXREV, "code": _code_hash(CUSTOM[gen])}, tile=tile, size=size, **kw)


# =============================================================================================== scene + materials
s = mf.Scene(SLUG, title=TITLE, creator=CREATOR, env="night_neon")

deck_m = custom_mat("stage_metal_deck", "stage_steel", 4.0, bump=0.7)
tolex = custom_mat("amp_tolex_fabric", "tolex", 2.5, bump=0.6)
grille = custom_mat("amp_grille_fabric", "amp_grille", 3.0, bump=0.8)
brass = custom_mat("cymbal_brass_metal", "cymbal_brass", 16.0, metallic=0.22, bump=0.5)
vinyl = custom_mat("vinyl_record_glass", "vinyl_groove", 16.0, bump=0.5)
fret = custom_mat("fretboard_wood", "fretboard", 8.0, bump=0.6)
lacq = custom_mat("lacquer_paint_metal", "lacquer", 3.0, bump=0.3)
maple = mf.mat.wood_planks(color="#c9a46e", dark="#8a6a42", planks=1, gap=0.0, stagger=False, tile=3.0, size=256, normal=0, name="drumstick_wood")
chrome = mf.mat.brushed_steel(color="#b8bcc4", streaks=8, tile=3.0, metallic=0.6, normal=0, name="chrome_truss_metal")
head_m = mf.mat.plaster(color="#ddd6c6", dirt="#9c9488", grime=0.25, tile=4.0, size=256, normal=0, name="drumhead_fabric")
field = mf.mat.asphalt(color="#26232b", light="#3d3843", cracks=0.2, tile=8.0, size=256, normal=0, name="festival_field_dirt")
rim_rock = mf.mat.rock(color="#3b3442", dark="#1d1922", light="#5a5064", tile=14, size=256, normal=0, name="rim_rock_stone")
hazard = mf.mat.hazard(a_color="#d8233f", b_color="#161417", stripes=4, tile=1.5, name="gaffer_hazard_metal")
volt = mf.mat.neon("#c8ff2e", 2.2, name="pad_jump_glow")          # pads reuse this: volt-yellow launchers
crim = mf.mat.neon("#ff2a4f", 2.4, name="neon_crimson")
viol = mf.mat.neon("#9d5cff", 2.2, name="neon_violet")

CRIMSON = (0.78, 0.09, 0.16)
VOLT = (0.80, 0.95, 0.22)
INK = (0.13, 0.12, 0.15)
VIOLET = (0.36, 0.18, 0.62)
MIDNIGHT = (0.16, 0.14, 0.32)

REG = []   # (name, lo, hi) rough world AABBs of major pieces, for the overlap guard


def reg(name, mesh_or_lo, hi=None, pad=0.0):
    if hi is None:
        lo, hi = mesh_or_lo.bounds()
    else:
        lo = mesh_or_lo
    REG.append((name, np.asarray(lo, float) - pad, np.asarray(hi, float) + pad))


def add(mesh, mat, collide="mesh", **kw):
    return s.add(mesh, mat, collide=collide, **kw)


def colored(mesh, rgb):
    mesh.C[:, :3] = np.asarray(rgb, np.float32)
    return mesh


def M_place(pos, yaw=0.0, pitch=0.0, roll=0.0):
    """Local frame: +x along, +y up, +z toward the 'front'. yaw clockwise from +z (Unity)."""
    return translate(*pos) @ rot_y(yaw) @ rot_z(pitch) @ rot_x(roll)


def P(Mx, p):
    return tuple(float(v) for v in (Mx @ np.array([p[0], p[1], p[2], 1.0]))[:3])


def sym(p):
    return (-p[0], p[1], -p[2])


def yaw_to(src, dst):
    return math.degrees(math.atan2(dst[0] - src[0], dst[2] - src[2]))


def along(mesh, p0, p1):
    """Orient a mesh built along +y (from y=0) so it runs from p0 to p1."""
    p0 = np.asarray(p0, float); p1 = np.asarray(p1, float)
    d = p1 - p0
    R = np.eye(4)
    R[:3, :3] = look_rotation(d / np.linalg.norm(d)) @ rot_x(90)[:3, :3]
    return mesh.transform(translate(*p0) @ R)


def cyl_between(p0, p1, r, seg=12, caps=True):
    L = float(np.linalg.norm(np.asarray(p1, float) - np.asarray(p0, float)))
    return along(mf.cylinder(r, L, seg, caps), p0, p1)


def outward(mesh):
    """Flip a closed mesh whose faces point inward (lathe winding depends on profile direction)."""
    T = mesh.P[mesh.I]
    n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
    if np.mean(np.einsum("ij,ij->i", n, T.mean(1) - mesh.P.mean(0)) > 0) < 0.5:
        mesh.flip()
    return mesh


def disc_uv(mesh, R, tile):
    """Concentric texture: map the disc so the tile centre sits on the axis (local, before transform)."""
    mesh.UV = ((mesh.P[:, [0, 2]] / (2 * R)) + 0.5) * tile
    return mesh


# =============================================================================================== environment
s.env.sky(zenith="#0b0820", horizon="#5a1436", nadir="#08060d", sunGlow=0.55, sunRadius=0.8, clouds=0.28,
          horizonHaze=0.9, hazeColor="#3d1030")
s.env.sun(azimuth=212, elevation=24, color="#d2c2ff", intensity=0.85, shadows=True, shadowStrength=0.6)
s.env.ambient(sky="#3a3470", equator="#52264e", ground="#1c1622", intensity=1.3)
s.env.fog(density=0.0042, color="#2c0f2a")
s.env.light_pool(max=8, distance=60)

# =============================================================================================== tier 0: stage floor
HALF = 72.0
deck = mf.box(2 * HALF, 3.2, 2 * HALF).move(0, -3.2, 0)
add(deck, deck_m, collide="box", shadows=False)
for sx, sz, w, d in ((0, HALF + 0.2, 2 * HALF + 0.8, 0.4), (0, -HALF - 0.2, 2 * HALF + 0.8, 0.4),
                     (HALF + 0.2, 0, 0.4, 2 * HALF), (-HALF - 0.2, 0, 0.4, 2 * HALF)):
    add(mf.box(w, 3.4, d).move(sx, -3.2, sz), hazard, collide="box", shadows=False)       # gaffer-striped stage lip
# neon inlay rings echo the crimson/violet sky on the floor
add(mf.ring(20.35, 20.0, 96).move(0, 0.012, 0), viol, collide=None, shadows=False)
add(mf.ring(44.4, 44.0, 128).move(0, 0.012, 0), crim, collide=None, shadows=False)
for k in range(8):
    a = math.radians(k * 45)
    p0 = (20.6 * math.sin(a), 0.012, 20.6 * math.cos(a)); p1 = (43.6 * math.sin(a), 0.012, 43.6 * math.cos(a))
    add(mf.beam(p0, p1, 0.22, 0.012).move(0, -0.006, 0), viol, collide=None, shadows=False)

# centre drum riser (dais) under the kick-drum tunnel
add(mf.cylinder(10.6, 0.5, 48), deck_m, shadows=False)
add(mf.cylinder(8.8, 0.52, 48).move(0, 0.48, 0), tolex)
add(mf.cylinder(8.5, 0.06, 48).move(0, 1.0, 0), deck_m, shadows=False)
add(mf.torus(8.85, 0.07, 64, 6).move(0, 1.0, 0), crim, collide=None, shadows=False)
reg("dais", (-10.6, 0, -10.6), (10.6, 1.06, 10.6))


def monitor_wedge(pos, yaw, w=3.2, h=1.5, d=2.2, hung=False):
    """Floor monitor: slanted grille front facing local +z."""
    Mx = M_place(pos, yaw)
    prof = [(-d / 2, 0), (d / 2, 0), (d / 2, h * 0.38), (-d / 2, h)]           # (z, y) side profile
    body = mf.extrude_xy(prof, w).transform(rot_y(-90))                          # profile X->z, extrude along x
    add(body.copy().transform(Mx), tolex, float_ok=hung, hung=hung)
    # grille on the slanted front
    zt, yt, zb, yb = -d / 2, h, d / 2, h * 0.38
    ang = math.degrees(math.atan2(yt - yb, zb - zt))
    L = math.hypot(yt - yb, zb - zt)
    g = mf.box(w * 0.84, 0.06, L * 0.8).transform(rot_x(-ang)).move(0, (yt + yb) / 2 + 0.03, (zt + zb) / 2 + 0.02)
    add(g.transform(Mx), grille, collide=None, float_ok=hung, hung=hung)
    return Mx


def amp_cab_ramp(pos, yaw, w=8.0, h=3.2, d=7.0):
    """Speaker-cabinet ramp barricade: rises toward local +z, grille on the slope, tolex sides."""
    Mx = M_place(pos, yaw)
    prof = [(-d / 2, 0), (d / 2, 0), (d / 2, h), (d / 2 - 1.2, h)]
    body = mf.extrude_xy(prof, w).transform(rot_y(-90))
    add(body.transform(Mx), tolex)
    ang = math.degrees(math.atan2(h, d - 1.2))
    L = math.hypot(h, d - 1.2)
    g = mf.box(w * 0.86, 0.06, L * 0.86).transform(rot_x(-ang)).move(0, h / 2 + 0.04, -0.6 - 0.02)
    add(g.transform(Mx), grille, collide=None)
    for sx in (-w / 2 - 0.05, w / 2 + 0.05):     # chrome corner rails along the slope edges
        add(cyl_between(P(Mx, (sx, 0.15, -d / 2 + 0.1)), P(Mx, (sx, h, d / 2 - 1.2)), 0.08, 6), chrome, collide=None)
    REG.append(("ramp@%d,%d" % (pos[0], pos[2]), np.array(pos) - [5.3, 0, 5.3], np.array(pos) + [5.3, h, 5.3]))
    return Mx


def road_case(pos, yaw, w=2.4, h=1.5, d=1.5, hung=False):
    Mx = M_place(pos, yaw)
    add(mf.box(w, h, d, bevel=0.06).transform(Mx), tolex, collide="bbox", float_ok=hung, hung=hung)
    for sx in (-w / 2, w / 2):
        for sy in (0.03, h - 0.27):
            for sz in (-d / 2, d / 2):
                add(mf.box(0.26, 0.24, 0.26).move(sx * 0.96, sy, sz * 0.96).transform(Mx), chrome, collide=None,
                    float_ok=hung, hung=hung, vis_range=70)
    add(mf.box(w * 0.98, 0.08, 0.04).move(0, h * 0.55, d / 2 + 0.01).transform(Mx), chrome, collide=None, vis_range=70,
        float_ok=hung, hung=hung)


# 8 speaker-cabinet ramps on the 30 m ring, rising toward the centre
for k in range(8):
    a = k * 45 + 22.5
    p = (31 * math.sin(math.radians(a)), 0, 31 * math.cos(math.radians(a)))
    amp_cab_ramp(p, a + 180)
# 8 floor monitor wedges ring the dais, facing out at the crowd
for k in range(8):
    a = k * 45
    p = (14.5 * math.sin(math.radians(a)), 0, 14.5 * math.cos(math.radians(a)))
    monitor_wedge(p, a)
    REG.append(("monitor%d" % k, np.array(p) - 2.2, np.array(p) + [2.2, 1.6, 2.2]))
# road-case clusters on the floor
for base in [(24, 0, 46), (-50, 0, 24), (8, 0, -40)]:
    for q, yy in ((base, 0), (sym(base), 180)):
        road_case((q[0], 0, q[2]), yy + 15)
        road_case((q[0] + 2.7 * (1 if q[0] >= 0 else -1), 0, q[2] + 0.6), yy - 10)
        road_case((q[0] + 1.2, 1.5, q[2] + 0.3), yy + 40, w=2.0, h=1.2, d=1.3)

# =============================================================================================== corner pit platforms + truss towers
TRUSS_W = 1.2


def truss(p0, p1, w=TRUSS_W, lace=3.0, collide_chords=True, hung=True):
    """Box truss between two points: 4 chords + zig-zag lacing on the 4 faces."""
    p0 = np.asarray(p0, float); p1 = np.asarray(p1, float)
    d = p1 - p0; L = float(np.linalg.norm(d)); f = d / L
    up = np.array([0, 1.0, 0]) if abs(f[1]) < 0.95 else np.array([0, 0, 1.0])
    r = np.cross(up, f); r /= np.linalg.norm(r); u = np.cross(f, r)
    h = w / 2
    corners = [(r * h + u * h), (-r * h + u * h), (-r * h - u * h), (r * h - u * h)]
    for c in corners:
        add(mf.beam(tuple(p0 + c), tuple(p1 + c), 0.16), chrome, collide="box" if collide_chords else None,
            shadows=True, float_ok=hung, hung=hung)
    n = max(2, int(L / lace))
    lacing = []
    for i in range(n):
        a = p0 + f * (L * i / n); b = p0 + f * (L * (i + 1) / n)
        for j in range(4):
            c0, c1 = corners[j], corners[(j + 1) % 4]
            if i % 2 == 0:
                lacing.append(mf.beam(tuple(a + c0), tuple(b + c1), 0.07))
            else:
                lacing.append(mf.beam(tuple(a + c1), tuple(b + c0), 0.07))
    add(mf.concat(lacing), chrome, collide=None, shadows=False, vis_range=140, float_ok=True, hung=True)


CORNER = 58.0
DIVE_Y, MID_Y, PIT_Y = 66.0, 34.0, 4.0
corner_frames = []
for cx, cz in ((1, 1), (-1, 1), (-1, -1), (1, -1)):
    c = (cx * CORNER, 0, cz * CORNER)
    yw = yaw_to(c, (0, 0, 0))                      # local +z faces the arena centre
    Mx = M_place(c, yw)
    corner_frames.append(Mx)
    # pit platform: road-case riser 16 x 22, top at y=4 (local z -8..14)
    plat = mf.box(16, PIT_Y, 22).move(0, 0, 3)
    add(plat.transform(Mx), tolex, collide="box")
    add(mf.slab(15.6, 21.6, 0.08).move(0, PIT_Y + 0.08, 3).transform(Mx), deck_m, collide="box", shadows=False)
    for sx in (-8.02, 8.02):
        add(mf.box(0.06, 0.5, 21.0).move(sx, 1.6, 3).transform(Mx), crim, collide=None, shadows=False)
    # stairs up both flanks (rise toward -z), kerb lip at the back
    for sx in (-9.9, 9.9):
        add(mf.stairs(3.6, PIT_Y, 8.0).transform(rot_y(180)).move(sx, 0, 9.0).transform(Mx), deck_m, collide="mesh")
    add(mf.box(16, 0.5, 0.4).move(0, PIT_Y + 0.08, -7.8).transform(Mx), hazard, collide="box")
    # truss tower from the platform to the dive deck (local x -1.5..1.5, z -7.5..-4.5)
    for (tx, tz) in ((-1.4, -7.4), (1.4, -7.4), (1.4, -4.6), (-1.4, -4.6)):
        add(mf.beam(P(Mx, (tx, PIT_Y, tz)), P(Mx, (tx, DIVE_Y, tz)), 0.18), chrome, collide="box", float_ok=True)
    lacing = []
    ys = np.arange(PIT_Y, DIVE_Y + 0.01, 3.1)
    for i, y in enumerate(ys[:-1]):
        y1 = ys[i + 1]
        for (a0, a1) in (((-1.4, -7.4), (1.4, -7.4)), ((1.4, -7.4), (1.4, -4.6)), ((1.4, -4.6), (-1.4, -4.6)), ((-1.4, -4.6), (-1.4, -7.4))):
            if i % 2:
                a0, a1 = a1, a0
            lacing.append(mf.beam(P(Mx, (a0[0], y, a0[1])), P(Mx, (a1[0], y1, a1[1])), 0.08))
            lacing.append(mf.beam(P(Mx, (a0[0], y, a0[1])), P(Mx, (a1[0], y, a1[1])), 0.08))
    add(mf.concat(lacing), chrome, collide=None, shadows=False, float_ok=True)
    add(mf.box(2.9, DIVE_Y - PIT_Y, 2.9).move(0, PIT_Y, -6.0).transform(Mx), chrome, collide="box", visible=False)
    # mid deck (y=34): local x -5..5, z -6..4, hazard edge, volt underglow strip
    add(mf.slab(10, 10, 0.4).move(0, MID_Y, -1).transform(Mx), deck_m, collide="box", float_ok=True)
    add(mf.box(10.2, 0.3, 0.3).move(0, MID_Y - 0.62, 4.0).transform(Mx), volt, collide=None, float_ok=True)
    add(mf.railing([P(Mx, (-5, MID_Y, -6)), P(Mx, (-5, MID_Y, 4))], 1.0, 1.8), chrome, collide=None, float_ok=True)
    add(mf.railing([P(Mx, (5, MID_Y, -6)), P(Mx, (5, MID_Y, 4))], 1.0, 1.8), chrome, collide=None, float_ok=True)
    # high-dive deck (y=66): x -5..5, z -11..-1 with a diving plank toward the centre and a crimson beacon
    add(mf.slab(10, 10, 0.5).move(0, DIVE_Y, -6).transform(Mx), deck_m, collide="box", float_ok=True)
    add(mf.slab(2.2, 6.5, 0.3).move(0, DIVE_Y, 2.2).transform(Mx), deck_m, collide="box", float_ok=True)
    add(mf.box(2.3, 0.08, 6.4).move(0, DIVE_Y - 0.38, 2.2).transform(Mx), crim, collide=None, float_ok=True)
    add(mf.railing([P(Mx, (-5, DIVE_Y, -1)), P(Mx, (-5, DIVE_Y, -11)), P(Mx, (5, DIVE_Y, -11)), P(Mx, (5, DIVE_Y, -1))], 1.05, 1.8),
        chrome, collide=None, float_ok=True)
    add(mf.cylinder(0.9, 1.6, 12).transform(translate(*P(Mx, (0, DIVE_Y, -10)))), crim, collide=None, float_ok=True)
    s.light(P(Mx, (0, DIVE_Y + 2.5, -8)), "#ff2a4f", intensity=8, range=16)
    s.light(P(Mx, (0, MID_Y + 3, 0)), "#c8ff2e", intensity=6, range=12)
    REG.append(("corner%d%d" % (cx, cz), np.array(c) - 13, np.array(c) + [13, DIVE_Y + 2, 13]))

# =============================================================================================== tier 1: amp towers
AMP_R = 54.0
AMP_W, AMP_D = 14.0, 9.0
CAB1, CAB2, HEAD = 9.0, 17.0, 22.0           # tops of bottom cab, top cab, head (roof deck)
amp_frames = []


def lightning(scale=1.0):
    pts = [(-0.35, 1.0), (0.45, 1.0), (0.05, 0.15), (0.5, 0.15), (-0.45, -1.0), (-0.05, -0.15), (-0.5, -0.15)]
    return mf.extrude_xy([(x * scale, y * scale) for x, y in pts], 0.12)


for k, (ax, az) in enumerate(((0, 1), (1, 0), (0, -1), (-1, 0))):
    c = (ax * AMP_R, 0, az * AMP_R)
    Mx = M_place(c, yaw_to(c, (0, 0, 0)))
    amp_frames.append(Mx)
    hd = AMP_D / 2
    # bottom 4x12 cab
    add(mf.box(AMP_W, CAB1, AMP_D, bevel=0.3).transform(Mx), tolex, collide="box")
    add(mf.box(AMP_W - 1.4, CAB1 - 1.4, 0.2).move(0, 0.7, hd - 0.02).transform(Mx), grille, collide=None)
    # top cab with the slanted baffle (front leans back from z=4.5 at y=9 to z=3 at y=17)
    prof = [(-hd, 0), (hd, 0), (hd - 1.5, CAB2 - CAB1), (-hd, CAB2 - CAB1)]
    top = mf.extrude_xy(prof, AMP_W).transform(rot_y(-90)).move(0, CAB1, 0)
    add(top.transform(Mx), tolex, collide="mesh")
    ang = math.degrees(math.atan2(CAB2 - CAB1, 1.5))
    Ls = math.hypot(CAB2 - CAB1, 1.5)
    g = mf.box(AMP_W - 1.4, Ls - 1.2, 0.2).move(0, -(Ls - 1.2) / 2, 0).transform(rot_x(-(90 - ang)))
    g.move(0, CAB1 + (CAB2 - CAB1) / 2, hd - 0.75 + 0.08)
    add(g.transform(Mx), grille, collide=None)
    # piping + chrome corners on both cabs
    for y0, y1, zf0, zf1 in ((0.3, CAB1 - 0.3, hd + 0.05, hd + 0.05), (CAB1 + 0.3, CAB2 - 0.3, hd + 0.02 - 0.06, hd - 1.45)):
        for sx in (-AMP_W / 2 + 0.45, AMP_W / 2 - 0.45):
            add(mf.beam(P(Mx, (sx, y0, zf0)), P(Mx, (sx, y1, zf1)), 0.14), chrome, collide="box")
    for sx in (-AMP_W / 2, AMP_W / 2):
        for sy in (0.03, CAB1 - 0.9, CAB1 + 0.03, CAB2 - 0.9):
            for sz in (-hd, hd if sy < CAB1 else hd - 1.5 * (sy - CAB1 + 0.9) / (CAB2 - CAB1)):
                add(mf.box(0.9, 0.9, 0.9, bevel=0.08).move(sx * 0.97, sy, sz * 0.97 if sz < 0 else sz - 0.42).transform(Mx),
                    chrome, collide=None, vis_range=150)
    # climbable side handles every 3 m (both sides)
    for sx in (-AMP_W / 2 - 0.12, AMP_W / 2 + 0.12):
        for y in np.arange(2.0, HEAD - 1, 3.0):
            add(mf.box(0.3, 0.3, 2.4).move(sx, y, -1.0).transform(Mx), chrome, collide="box")
    # head: z -4.5..3.5
    add(mf.box(AMP_W, HEAD - CAB2, 8.0, bevel=0.25).move(0, CAB2, -0.5).transform(Mx), tolex, collide="box")
    add(mf.box(AMP_W - 1.0, 1.4, 0.12).move(0, CAB2 + 0.5, 3.52).transform(Mx), brass, collide=None)
    for i in range(9):
        x = -5.2 + i * 1.3
        add(mf.cylinder(0.38, 0.5, 14).transform(rot_x(90)).move(x, CAB2 + 1.2, 3.58).transform(Mx), chrome, collide="bbox", vis_range=120)
    add(lightning(1.25).move(0, CAB2 + 3.3, 3.6).transform(Mx), crim, collide=None)
    add(mf.box(AMP_W - 0.6, 0.18, 0.18).move(0, HEAD - 0.35, 3.58).transform(Mx), volt, collide=None)
    # roof fighting deck
    add(mf.slab(AMP_W - 0.6, 7.4, 0.1).move(0, HEAD + 0.1, -0.5).transform(Mx), deck_m, collide="box", shadows=False)
    for (x0, z0, x1, z1) in ((-AMP_W / 2 + 0.2, -4.3, AMP_W / 2 - 0.2, -4.3), (-AMP_W / 2 + 0.2, -4.3, -AMP_W / 2 + 0.2, 1.0),
                             (AMP_W / 2 - 0.2, -4.3, AMP_W / 2 - 0.2, 1.0)):
        add(mf.beam(P(Mx, (x0, HEAD + 0.1, z0)), P(Mx, (x1, HEAD + 0.1, z1)), 0.35, 0.5).move(0, 0, 0), hazard, collide="box")
    s.light(P(Mx, (0, CAB2 + 3.3, 5.0)), "#ff2a4f", intensity=7, range=14)
    REG.append(("amp%d" % k, np.array(c) - 8, np.array(c) + [8, HEAD + 0.6, 8]))

# =============================================================================================== tier 1: floating guitars
BODY = [(-10, 0), (-9.6, 3.6), (-8.0, 6.4), (-5.2, 7.5), (-2.0, 7.0), (0.6, 5.6), (3.0, 5.0), (5.6, 6.0), (8.4, 7.0),
        (10.2, 6.6), (9.6, 4.6), (7.6, 3.0), (7.4, 1.6), (7.4, -1.6), (8.0, -3.2), (9.8, -4.8), (10.0, -6.6),
        (7.8, -7.0), (5.0, -6.0), (2.8, -5.2), (0.4, -5.9), (-2.2, -7.4), (-5.4, -7.8), (-8.2, -6.6), (-9.7, -3.8)]
GUARD = [(-6.0, -3.2), (-2.0, -4.6), (3.0, -4.0), (6.4, -2.6), (6.6, 1.2), (4.6, 4.0), (1.0, 2.4), (-3.0, 0.6), (-6.4, -0.6)]
NECK_L, NECK0 = 34.0, 7.2
HEADSTOCK = [(0, -2.6), (0, 2.6), (2.6, 3.4), (7.4, 3.6), (9.4, 2.6), (9.0, -0.4), (6.0, -2.2), (2.8, -3.2)]
guitar_frames = []


def smooth_poly(pts, n=3):
    return [tuple(p) for p in mf.catmull_rom([(x, 0, z) for x, z in pts], n, closed=True)[:, [0, 2]]]


def guitar(center, toward, roll, pitch, paint):
    d = np.asarray(toward, float) - np.asarray(center, float)
    yaw = math.degrees(math.atan2(-d[2], d[0]))
    Mx = translate(*center) @ rot_y(yaw) @ rot_z(pitch) @ rot_x(roll)
    guitar_frames.append(Mx)
    body = mf.prism(smooth_poly(BODY), 3.0, y0=-1.5)
    add(colored(body, paint).transform(Mx), lacq, collide="mesh", float_ok=True)
    # binding stripe around the top edge + pickguard + hardware
    edge = [(x, 1.52, z) for x, z in smooth_poly(BODY, 2)]
    add(mf.tube(edge + [edge[0]], 0.09, 5, caps=False).transform(Mx), viol, collide=None, float_ok=True)
    add(colored(mf.prism(smooth_poly(GUARD), 0.12, y0=1.5), INK).transform(Mx), lacq, collide=None, float_ok=True)
    for x in (-1.0, 2.8):
        add(mf.box(1.3, 0.4, 4.4, bevel=0.1).move(x, 1.5, 0).transform(Mx), chrome, collide="box", float_ok=True)
    add(mf.box(1.6, 0.5, 5.0, bevel=0.1).move(-4.6, 1.5, 0).transform(Mx), chrome, collide="box", float_ok=True)
    for i, (x, z) in enumerate(((-6.2, -4.2), (-4.0, -5.2), (-7.6, -1.8), (-6.4, 4.4))):
        add(mf.cylinder(0.55, 0.6, 12).move(x, 1.5, z).transform(Mx), chrome, collide="bbox", float_ok=True, vis_range=120)
    # neck + fretboard (UV runs along the neck for frets)
    neck = mf.box(NECK_L + 1.0, 2.0, 4.6).move(NECK0 + NECK_L / 2, -0.5, 0)
    add(colored(neck, paint).transform(Mx), lacq, collide="box", float_ok=True)
    fb = mf.box(NECK_L + 2.0, 0.3, 5.0).move(NECK0 - 1.0 + (NECK_L + 2.0) / 2, 1.5, 0)
    fb.UV = np.stack([fb.P[:, 0] - (NECK0 - 1.0), fb.P[:, 2] + 2.5], 1).astype(np.float32)
    add(fb.transform(Mx), fret, collide="box", float_ok=True)
    frets = [mf.box(0.14, 0.12, 5.0).move(NECK0 - 1.0 + 2.0 * i, 1.8, 0) for i in range(1, int((NECK_L + 2.0) / 2.0))]
    add(mf.concat(frets).transform(Mx), chrome, collide=None, float_ok=True, vis_range=90)
    # 6 strings from the bridge to the nut
    for i in range(6):
        z = -1.9 + i * 0.76
        add(cyl_between(P(Mx, (-4.6, 2.05, z)), P(Mx, (NECK0 + NECK_L + 0.6, 2.0, z * 0.8)), 0.05, 5, caps=False),
            chrome, collide=None, float_ok=True, vis_range=110)
    # headstock: tipped back 6 deg from the neck -> a near-level sniper perch, tuners as cover posts
    Hx = Mx @ translate(NECK0 + NECK_L + 1.0, 0.5, 0) @ rot_z(-6)
    hs = mf.prism(HEADSTOCK, 1.6, y0=-0.6)
    add(mf.box(0.45, 0.5, 4.6).move(0.3, 0.98, 0).transform(Hx), head_m, collide="box", float_ok=True)   # nut
    add(colored(hs, paint).transform(Hx), lacq, collide="mesh", float_ok=True)
    add(mf.slab(8.0, 4.8, 0.06).move(4.6, 1.06, 0.3).transform(Hx), deck_m, collide="box", float_ok=True, shadows=False)
    for i in range(3):
        for sz in (-1, 1):
            x = 2.2 + i * 2.4
            add(mf.cylinder(0.42, 1.5, 12).move(x, 1.0, sz * 2.4).transform(Hx), chrome, collide="mesh", float_ok=True)
            add(mf.box(0.25, 0.9, 1.2, bevel=0.08).move(x, 2.3, sz * 2.4).transform(Hx), chrome, collide=None, float_ok=True)
    s.light(P(Hx, (4.6, 3.5, 0)), "#9d5cff", intensity=6, range=14)
    s.light(P(Mx, (0, 4.0, 0)), "#ff2a4f", intensity=7, range=16)
    return Mx, Hx


GN = guitar((-36, 16.5, 27), (40, 21, 19), roll=-32, pitch=7.5, paint=CRIMSON)
GS = guitar(sym((-36, 16.5, 27)), sym((40, 21, 19)), roll=-32, pitch=7.5, paint=VOLT)
for g in (GN, GS):
    REG.append(("guitar-body", np.array(P(g[0], (0, 0, 0))) - [11, 6, 11], np.array(P(g[0], (0, 0, 0))) + [11, 6, 11]))

# =============================================================================================== tier 2: floating drum kit
KICK_C, KICK_R_IN, KICK_R_OUT, KICK_L = (0.0, 35.0, 0.0), 5.0, 5.6, 12.0
Kx = translate(*KICK_C) @ rot_z(-90) @ translate(0, -KICK_L / 2, 0)       # pipe axis +y -> world +x
shell = colored(mf.pipe(KICK_R_OUT, KICK_R_IN, KICK_L, 40), CRIMSON)
add(shell.transform(Kx), lacq, collide="mesh", float_ok=True)
for y in (0.0, KICK_L):
    add(colored(mf.torus(KICK_R_OUT + 0.05, 0.42, 48, 8), INK).move(0, y, 0).transform(Kx), lacq, collide="mesh", float_ok=True)
    add(mf.torus(KICK_R_IN - 0.05, 0.1, 48, 5).move(0, y, 0).transform(Kx), volt if y else crim, collide=None, float_ok=True)
add(mf.ring(KICK_R_IN, 4.45, 48).transform(rot_x(0)).move(0, KICK_L + 0.01, 0).transform(Kx), head_m, collide=None, float_ok=True)
add(mf.ring(KICK_R_IN, 4.45, 48).flip().move(0, KICK_L - 0.01, 0).transform(Kx), head_m, collide=None, float_ok=True)
for i in range(10):
    a = 2 * math.pi * (i + 0.5) / 10
    for y in (2.2, KICK_L - 2.2):
        lug = mf.box(0.5, 1.6, 0.6, bevel=0.1).move(0, y - 0.8, 0)
        lug.transform(rot_y(math.degrees(a))).move((KICK_R_OUT + 0.2) * math.sin(a), 0, (KICK_R_OUT + 0.2) * math.cos(a))
        add(lug.transform(Kx), chrome, collide="bbox", float_ok=True, vis_range=150)
# spurs and the beater (decor)
for sz in (-1, 1):
    add(cyl_between((3.0, 35 - 4.6, sz * 3.0), (5.0, 35 - 10.0, sz * 6.0), 0.18, 8), chrome, collide=None, float_ok=True)
add(cyl_between((-7.8, 22.5, 0), (-6.7, 27.6, 0), 0.12, 8), chrome, collide="mesh", float_ok=True)
add(mf.sphere(0.8, 14).move(-6.6, 28.2, 0), head_m, collide="bbox", float_ok=True)
s.light((0, 35, 0), "#ff2a4f", intensity=9, range=18)
s.light((7.5, 35, 0), "#c8ff2e", intensity=6, range=12)
s.light((-7.5, 35, 0), "#ff2a4f", intensity=6, range=12)
REG.append(("kick", np.array([-6.5, 29, -6.5]), np.array([6.5, 41, 6.5])))


def drum(center, r, h, tilt_x, tilt_z, paint):
    Mx = translate(*center) @ rot_x(tilt_x) @ rot_z(tilt_z) @ translate(0, -h / 2, 0)
    add(colored(mf.cylinder(r, h, 32, caps=False), paint).transform(Mx), lacq, collide="mesh", float_ok=True)
    for y in (0.0, h):
        add(mf.disc(r - 0.02, 32).move(0, y, 0).transform(Mx) if y else mf.disc(r - 0.02, 32).flip().transform(Mx),
            head_m, collide="mesh", float_ok=True)
        add(mf.torus(r + 0.05, 0.22, 32, 6).move(0, y, 0).transform(Mx), chrome, collide=None, float_ok=True)
    for i in range(8):
        a = 2 * math.pi * i / 8
        add(mf.box(0.35, h * 0.5, 0.4).move(0, h * 0.25, 0).transform(rot_y(math.degrees(a)))
            .move((r + 0.15) * math.sin(a), 0, (r + 0.15) * math.cos(a)).transform(Mx), chrome, collide="mesh", float_ok=True, vis_range=120)
    REG.append(("drum", np.array(center) - r - 1, np.array(center) + r + 1))


drum((14, 33, 14), 4.0, 4.0, 12, -10, VIOLET)            # floor tom
drum((-14, 33, -14), 4.0, 4.0, -12, 10, VIOLET)
drum((-12, 44, 18), 3.2, 2.8, 18, 14, MIDNIGHT)           # rack toms above the kit
drum((12, 44, -18), 3.2, 2.8, -18, -14, MIDNIGHT)


def cymbal(center, R, tilt_axis_yaw, tilt):
    prof = [(0.0, 0.66), (0.5, 0.64), (1.5, 0.32), (2.0, 0.04), (R * 0.6, -0.16), (R, -0.4), (R, -0.26), (R * 0.6, 0.0),
            (2.0, 0.2), (1.5, 0.5), (0.5, 0.82), (0.0, 0.84)]
    c = outward(mf.lathe(prof, 48))
    disc_uv(c, R, brass.tile)
    Mx = translate(*center) @ rot_y(tilt_axis_yaw) @ rot_x(tilt)
    add(c.transform(Mx), brass, collide="mesh", float_ok=True)
    add(cyl_between(P(Mx, (0, -3.0, 0)), P(Mx, (0, 2.2, 0)), 0.16, 8), chrome, collide="mesh", float_ok=True)
    add(mf.cylinder(0.5, 0.35, 12).move(0, 0.86, 0).transform(Mx), head_m, collide="mesh", float_ok=True)
    add(mf.box(1.2, 0.3, 0.2).move(0, 1.4, 0).transform(Mx), chrome, collide="box", float_ok=True)
    s.light(P(Mx, (0, -2.5, 0)), "#c8ff2e", intensity=5, range=12)
    REG.append(("cymbal", np.array(center) - [R, 3.5, R], np.array(center) + [R, 3.5, R]))
    return Mx


CYMBALS = [((31, 40, 30), 8.5, 45, 24), ((-31, 40, -30), 8.5, 225, 24),        # crashes, steep
           ((-31, 31, 33), 7.5, 120, 16), ((31, 31, -33), 7.5, 300, 16)]        # rides, gentle
for c, R, ty, tt in CYMBALS:
    cymbal(c, R, ty, tt)

VINYLS = [((36, 32.0, 13), CRIMSON, crim), ((36, 36.0, -16), VOLT, volt),
          ((-36, 32.0, -13), CRIMSON, crim), ((-36, 36.0, 16), VOLT, volt)]
VINYL_R = 8.0
for c, paint, glow in VINYLS:
    v = mf.cylinder(VINYL_R, 0.5, 64)
    v.UV = ((v.P[:, [0, 2]] / (2 * VINYL_R)) + 0.5) * vinyl.tile
    add(v.move(c[0], c[1] - 0.5, c[2]), vinyl, collide="mesh", float_ok=True)
    add(colored(mf.cylinder(2.7, 0.5, 32), paint).move(c[0], c[1] - 0.44, c[2]), lacq, collide="mesh", float_ok=True)
    add(mf.cylinder(0.35, 0.9, 12).move(c[0], c[1] + 0.06, c[2]), chrome, collide="bbox", float_ok=True)
    add(mf.torus(VINYL_R + 0.03, 0.09, 96, 5).move(c[0], c[1] - 0.25, c[2]), glow, collide=None, float_ok=True)
    add(mf.torus(2.75, 0.06, 48, 5).move(c[0], c[1] + 0.06, c[2]), glow, collide=None, float_ok=True)
    s.light((c[0], c[1] - 3, c[2]), "#9d5cff", intensity=6, range=12)
    REG.append(("vinyl", np.array(c) - [VINYL_R, 1, VINYL_R], np.array(c) + [VINYL_R, 1, VINYL_R]))


def drumstick(p0, p1):
    L = float(np.linalg.norm(np.asarray(p1, float) - np.asarray(p0, float)))
    prof = [(0.0, 0.0), (0.72, 0.0), (0.75, 0.4), (0.75, L * 0.62), (0.55, L * 0.85), (0.32, L * 0.95), (0.0, L * 0.95)]
    st = mf.lathe(prof, 12)
    tip = mf.sphere(0.5, 10).scale(1, 1.3, 1).move(0, L * 0.97, 0)
    m = along(mf.concat([st, tip]), p0, p1)
    add(m, maple, collide="mesh", float_ok=True)


STICKS = [((-18, 34, 38), (16, 54, 38)), ((-16, 54, 45), (18, 34, 45))]
for a, b in STICKS:
    drumstick(a, b)
    drumstick(sym(a), sym(b))

# =============================================================================================== tier 1-3: floating risers, monitors, arrays
RISERS = [((20, 14, 40), 0), ((40, 15, 0), 90)]
riser_frames = []
for (c, yw) in RISERS + [(sym(c), yw + 180) for c, yw in RISERS]:
    Mx = M_place(c, yw)
    riser_frames.append(Mx)
    add(mf.box(12, 1.0, 10, bevel=0.1).move(0, -1.0, 0).transform(Mx), tolex, collide="box", float_ok=True)
    add(mf.slab(11.6, 9.6, 0.06).move(0, 0.06, 0).transform(Mx), deck_m, collide="box", float_ok=True, shadows=False)
    add(mf.box(12.2, 0.15, 0.15).move(0, -0.6, 5.05).transform(Mx), volt, collide=None, float_ok=True)
    add(mf.box(12.2, 0.15, 0.15).move(0, -0.6, -5.05).transform(Mx), volt, collide=None, float_ok=True)
    road_case(P(Mx, (-3.8, 0.06, -3.0)), yw + 8, hung=True)
    road_case(P(Mx, (-3.6, 1.56, -3.1)), yw - 6, w=2.0, h=1.2, d=1.3, hung=True)
    road_case(P(Mx, (4.0, 0.06, 3.0)), yw + 80, hung=True)
    s.light(P(Mx, (0, -2.0, 0)), "#c8ff2e", intensity=5, range=10)
    REG.append(("riser", np.array(c) - [6.5, 1.2, 6.5], np.array(c) + [6.5, 3.0, 6.5]))

MONITORS = [((12, 14, -32), 160), ((-30, 21, 6), 100), ((26, 19, 50), 210), ((52, 13, -36), 300)]
for c, yw in MONITORS + [(sym(c), yw + 180) for c, yw in MONITORS]:
    monitor_wedge(c, yw, w=6.0, h=3.4, d=4.2, hung=True)
    add(mf.box(6.2, 0.12, 0.12).move(0, -0.08, 2.15).transform(M_place(c, yw)), crim, collide=None, float_ok=True)
    REG.append(("monitor-float", np.array(c) - 3.6, np.array(c) + [3.6, 3.6, 3.6]))

# =============================================================================================== tier 3: lighting-truss cathedral
TRUSS_Y = 58.0
EDGE = 61.0
for a, b in (((-EDGE, TRUSS_Y, -EDGE), (EDGE, TRUSS_Y, -EDGE)), ((EDGE, TRUSS_Y, -EDGE), (EDGE, TRUSS_Y, EDGE)),
             ((EDGE, TRUSS_Y, EDGE), (-EDGE, TRUSS_Y, EDGE)), ((-EDGE, TRUSS_Y, EDGE), (-EDGE, TRUSS_Y, -EDGE)),
             ((-EDGE, TRUSS_Y, 0), (EDGE, TRUSS_Y, 0)), ((0, TRUSS_Y, -EDGE), (0, TRUSS_Y, EDGE))):
    truss(a, b)
add(mf.box(2.4, 2.4, 2.4, bevel=0.1).move(0, TRUSS_Y - 1.2, 0), chrome, collide="box", float_ok=True)
# par cans every 10 m along the trusses, alternating colours, with pooled spot lights over the action
pars = []
cols = [("#ff2a4f", crim), ("#c8ff2e", volt), ("#9d5cff", viol)]
k = 0
for t in np.arange(-50, 51, 10.0):
    for (x, z) in ((t, -EDGE), (t, EDGE), (-EDGE, t), (EDGE, t), (t, 0.0), (0.0, t)):
        if abs(x) < 3 and abs(z) < 3:
            continue
        pars.append((x, z, k)); k += 1
for (x, z, k) in pars:
    hexc, glow = cols[k % 3]
    tilt = 25 if (abs(x) == EDGE or abs(z) == EDGE) else 0
    aim = np.array([-x, -120.0, -z]) if tilt else np.array([0, -1.0, 0])
    aim = aim / np.linalg.norm(aim)
    can = along(mf.cylinder(0.55, 1.3, 10), (x, TRUSS_Y - 0.7, z), tuple(np.array([x, TRUSS_Y - 0.7, z]) + aim * 1.3))
    add(can, tolex, collide="mesh", float_ok=True, vis_range=160)
    lens = along(mf.cylinder(0.45, 0.05, 10), tuple(np.array([x, TRUSS_Y - 0.7, z]) + aim * 1.3),
                 tuple(np.array([x, TRUSS_Y - 0.7, z]) + aim * 1.36))
    add(lens, glow, collide=None, float_ok=True)
    if k % 2 == 0:
        s.light((x, TRUSS_Y - 2.4, z), hexc, intensity=10, range=40, type="spot",
                direction=[float(v) for v in aim], spotAngle=38)

# hanging line arrays (J-curves) under the cross trusses
for (x, z, yw) in ((0, 30, 180), (0, -30, 0), (30, 0, 270), (-30, 0, 90)):
    Mx = M_place((x, TRUSS_Y - 0.6, z), yw)
    y = -2.4
    tilt = 0.0
    boxes_g = []
    for i in range(6):
        Bx = Mx @ translate(0, y, 0) @ rot_x(tilt)
        add(mf.box(6.0, 1.7, 3.0, bevel=0.1).move(0, -1.7, 0).transform(Bx), tolex, collide="box", float_ok=True)
        add(mf.box(5.4, 1.3, 0.1).move(0, -1.5, 1.52).transform(Bx), grille, collide=None, float_ok=True)
        y -= 1.78 * math.cos(math.radians(tilt))
        tilt += [1, 2, 3, 5, 7, 9][i]
    for sx in (-2.6, 2.6):
        add(cyl_between(P(Mx, (sx, 0, 0)), P(Mx, (sx, -2.4, 0)), 0.07, 5), chrome, collide=None, float_ok=True)
    REG.append(("linearray", np.array([x, TRUSS_Y - 14, z]) - 4, np.array([x, TRUSS_Y, z]) + 4))

# giant floating speaker blocks in the truss quadrants (high cover + perches)
for (x, z) in ((30, 30), (-30, 30), (-30, -30), (30, -30)):
    yw = yaw_to((x, 0, z), (0, 0, 0))
    Mx = M_place((x, 61, z), yw)
    add(mf.box(10, 7, 7, bevel=0.25).transform(Mx), tolex, collide="box", float_ok=True)
    add(mf.box(9.0, 6.0, 0.2).move(0, 0.5, 3.52).transform(Mx), grille, collide=None, float_ok=True)
    add(mf.box(9.0, 6.0, 0.2).move(0, 0.5, -3.52).transform(Mx), grille, collide=None, float_ok=True)
    add(mf.slab(9.6, 6.6, 0.06).move(0, 7.06, 0).transform(Mx), deck_m, collide="box", float_ok=True, shadows=False)
    for (bw, bd, bx, bz) in ((10.3, 0.2, 0, 3.6), (10.3, 0.2, 0, -3.6), (0.2, 7.3, 5.1, 0), (0.2, 7.3, -5.1, 0)):
        add(mf.box(bw, 0.2, bd).move(bx, -0.22, bz).transform(Mx), viol, collide=None, float_ok=True)
    REG.append(("skyspeaker", np.array([x, 61, z]) - 6.5, np.array([x, 68.5, z]) + 6.5))

# =============================================================================================== backdrop beyond the stage
t = mf.Terrain(size=480, res=6.0)
t.add(lambda X, Z: -3.2 + 0 * X)
t.ridged(amp=70, scale=170, seed=31, mask=t.ring_mask(150, 230))
t.fbm(amp=2.0, scale=60, seed=32, mask=t.ring_mask(80, 140))
# Warp Speed playtest 1 ("tone down the invisible walls"): collision uses the render tessellation (lod 1 inside,
# outer_lod 2 outside). collision_lod=2 made a coarser heightfield (12/24 m cells) whose chords spanned valleys up to
# 6+ m above the visible ground: fliers skimming the rim hills hit air. The exact mesh is ~5k triangles.
s.add_terrain(t, field, cliff=rim_rock, cliff_deg=30, collision_lod=1, inner=(-90, -90, 90, 90), outer_lod=2)
for k in range(6):                                 # distant delay towers with neon crowns on the horizon
    a = math.radians(k * 60 + 30)
    x, z = 118 * math.sin(a), 118 * math.cos(a)
    add(mf.cylinder(1.2, 50, 8).move(x, -9.2, z), chrome, collide=None, shadows=False, float_ok=True)
    add(mf.box(7, 4, 7).move(x, 40.8, z), tolex, collide=None, shadows=False)
    add(mf.box(7.2, 0.5, 7.2).move(x, 44.8, z), crim if k % 2 else viol, collide=None, shadows=False)

# crowd barricades: low steel barrier runs between the ramps and the stage lip (floor cover)
for k in range(16):
    a = k * 22.5 + 11.25
    rr = 43.5 if min(abs(((a + 45) % 90) - 45), 90) < 12 else 49.0      # pull in where an amp tower stands
    p = (rr * math.sin(math.radians(a)), 0, rr * math.cos(math.radians(a)))
    Mx = M_place(p, a + 90)
    add(mf.box(5.2, 1.25, 0.9, bevel=0.06).transform(Mx), chrome, collide="box")
    add(mf.box(5.3, 0.12, 0.95).move(0, 0.85, 0).transform(Mx), hazard, collide=None)
    add(mf.box(5.0, 0.06, 1.6).move(0, 0.03, 0.4).transform(Mx), chrome, collide=None, vis_range=80)

# =============================================================================================== jump pads (solved for g = 9.8)
PADS = []


def solve_through(p0, p1, p2):
    """Launch velocity from p0 whose parabola (g=9.8) passes p1 then lands at p2 (all in one vertical plane)."""
    p0, p1, p2 = (np.asarray(p, float) for p in (p0, p1, p2))
    h = p2[[0, 2]] - p0[[0, 2]]; dirh = h / np.linalg.norm(h)
    s1 = float(np.dot(p1[[0, 2]] - p0[[0, 2]], dirh)); s2 = float(np.linalg.norm(h))
    A = np.array([[s1, -s1 * s1], [s2, -s2 * s2]]); b = np.array([p1[1] - p0[1], p2[1] - p0[1]])
    a, bb = np.linalg.solve(A, b)
    vh = math.sqrt(G / (2 * bb)); vy = a * vh
    return np.array([dirh[0] * vh, vy, dirh[1] * vh])


def solve_apex(p0, p2, apex_y):
    """Launch velocity from p0 that peaks at apex_y and lands at p2."""
    p0, p2 = np.asarray(p0, float), np.asarray(p2, float)
    vy = math.sqrt(2 * G * (apex_y - p0[1]))
    t = vy / G + math.sqrt(2 * (apex_y - p2[1]) / G)
    hv = (p2[[0, 2]] - p0[[0, 2]]) / t
    return np.array([hv[0], vy, hv[1]])


def pad(pos, vel=None, speed=None, kind="", radius=1.5):
    """vel: velocity vector, or a function of the (possibly raised) pad centre returning one.
    Tilted pads sit on a slanted plinth so the whole disc is above the floor and fully supported."""
    pos = np.asarray(pos, float)
    fn = vel if callable(vel) else (lambda q: np.array([0, speed, 0.0]) if vel is None else np.asarray(vel, float))
    c = pos.copy()
    for _ in range(3):
        v = fn(c); n = v / np.linalg.norm(v)
        lift = 0.0 if n[1] > 0.995 else (radius + 0.45) * math.sqrt(max(0.0, 1 - n[1] ** 2)) / n[1] + 0.08
        c = pos + [0, lift, 0]
    v = fn(c); sp = float(np.linalg.norm(v)); n = v / sp
    if n[1] <= 0.995:
        pl = mf.cylinder(radius + 0.45, 1.0, 28)
        top = pl.P[:, 1] > 0.5
        x = pl.P[top, 0] + c[0]; z = pl.P[top, 2] + c[2]
        pl.P[top, 1] = c[1] + (-0.13 - n[0] * (x - c[0]) - n[2] * (z - c[2])) / n[1] - c[1]
        pl.P[~top, 1] = (pos[1] - 0.3) - c[1]
        pl.recompute_normals(False)
        add(pl.move(c[0], c[1], c[2]), tolex, collide="mesh", shadows=False)
        add(mf.torus(radius + 0.47, 0.06, 28, 5).transform(
            translate(*(c - 0.13 * n)) @ _align_y(n)), volt, collide=None, shadows=False)
    s.jump_pad(tuple(float(q) for q in c), normal=tuple(n), speed=round(sp, 2), radius=radius, mat=deck_m)
    PADS.append(dict(pos=tuple(c), vel=v, kind=kind, speed=sp))


def _align_y(n):
    R = np.eye(4)
    R[:3, :3] = look_rotation(np.asarray(n, float), (0, 0, 1) if abs(n[2]) < 0.9 else (1, 0, 0)) @ rot_x(90)[:3, :3]
    return R


# (a) 8 floor sky-rockets, straight up (26-32 m/s -> 34-52 m apex)
FLOOR_UP = [((22, 0.05, 6), 30), ((17, 0.05, -5), 28), ((-46, 0.05, 2), 31), ((50, 0.05, -50 + 22), 29)]
for p, sp in FLOOR_UP:
    pad(p, speed=sp, kind="floor-vertical")
    pad(sym(p), speed=sp, kind="floor-vertical")
# (b) 4 floor catapults: two onto the N/S risers, two up onto the outer vinyl decks
for p0, p2, apex in (((-34, 0.05, 50), P(riser_frames[0], (0, 0.12, 0)), 16.0),      # flat fast catapult
                     ((50, 0.05, 30), (36 + 1.5, 32.05, 13 + 1.5), 41.0)):
    pad(p0, lambda q, p2=p2, apex=apex: solve_apex(q, p2, apex), kind="floor-catapult")
    pad(sym(p0), lambda q, p2=p2, apex=apex: solve_apex(q, sym(p2), apex), kind="floor-catapult")
# (c) corner platform -> mid deck, (d) mid deck -> high-dive deck
for Mx in corner_frames:
    p0 = P(Mx, (3.0, PIT_Y + 0.13, 9.5)); p2 = P(Mx, (3.0, MID_Y + 0.05, -1.0))
    pad(p0, lambda q, p2=p2: solve_apex(q, p2, 38.5), kind="pit->mid")
    p0 = P(Mx, (-3.0, MID_Y + 0.05, 2.0)); p2 = P(Mx, (-3.0, DIVE_Y + 0.05, -3.6))
    pad(p0, lambda q, p2=p2: solve_apex(q, p2, 69.5), kind="mid->dive", radius=1.3)
# (e) amp-roof catapults: E/W through the kick-drum tunnel onto the far riser; N/S across onto a vinyl deck
for i, Mx in enumerate(amp_frames):
    p0 = P(Mx, (0, HEAD + 0.15, 1.2))
    if i in (1, 3):
        far = riser_frames[3] if i == 1 else riser_frames[1]
        v = (lambda q, far=far: solve_through(q, (0, 35.0, 0), P(far, (0, 0.12, 0))))
    else:
        # N amp -> W vinyl, S amp -> E vinyl. 26.5 m/s: a faster (flatter) arc clips the crossed drumsticks.
        tgt = VINYLS[3][0] if i == 0 else VINYLS[1][0]
        v = (lambda q, tgt=tgt: solve_apex(q, (tgt[0], tgt[1] + 0.05, tgt[2]), tgt[1] + 3.2))
    pad(p0, v, kind="amp-catapult")
# (f) vinyl-deck rockets to the truss tier
for c, _, _ in VINYLS:
    off = 4.6 if c[0] > 0 else -4.6
    pad((c[0] + off, c[1] + 0.05, c[2]), speed=26.0, kind="vinyl-vertical", radius=1.3)

# =============================================================================================== spawns, loot, stations
s.bounds(-74, -74, 74, 74)
s.zone(-74, -74, 74, 74)
s.kill_floor(-14)
s.team_launch(pods=False)
s.warmup((0, 0.05, -26), yaw=0)

ffa = []
# stage floor (12): behind ramps / cases, facing the centre
FLOOR_SP = [(-20, 0.05, 50), (40, 0.05, 40), (58, 0.05, 14), (24, 0.05, -10), (-3, 0.05, 40), (32, 0.05, 58)]
for p in FLOOR_SP:
    ffa.append(p); ffa.append(sym(p))
for Mx in corner_frames:                                        # pit platforms (4)
    ffa.append(P(Mx, (-4.0, PIT_Y + 0.13, 4.0)))
for Mx in amp_frames:                                           # amp roofs (4)
    ffa.append(P(Mx, (-3.5, HEAD + 0.15, -2.0)))
for c, _, _ in VINYLS:                                          # vinyl decks (4)
    ffa.append((c[0] - (4.6 if c[0] > 0 else -4.6), c[1] + 0.05, c[2]))
for p in ffa:
    s.spawn(p, yaw=yaw_to(p, (0, p[1], 0)))

west = [p for p in ffa if p[0] < -0.5]
floor_w = [p for p in west if p[1] < 1][:3]
pit_w = [p for p in west if 3 < p[1] < 5][:2]
roof_w = [p for p in west if 20 < p[1] < 25][:1]
vinyl_w = [p for p in west if p[1] > 30][:2]
team1 = floor_w + pit_w + roof_w + vinyl_w
assert len(team1) == 8, team1
for p in team1:
    s.team_spawn(1, p, yaw_to(p, (0, p[1], 0)))
    q = sym(p)
    s.team_spawn(2, q, yaw_to(q, (0, q[1], 0)))

loot = []
for p in [(10, 0.05, 24), (-28, 0.05, 30), (44, 0.05, -4), (14, 0.05, -50)]:
    loot += [p, sym(p)]
for Mx in corner_frames:
    loot.append(P(Mx, (4.0, PIT_Y + 0.13, 2.0)))
for Mx in amp_frames:
    loot.append(P(Mx, (3.5, HEAD + 0.15, -2.0)))
for c, _, _ in VINYLS:
    loot.append((c[0], c[1] + 0.05, c[2] + (4.5 if c[2] < 0 else -4.5)))
for Mx in riser_frames:
    loot.append(P(Mx, (2.0, 0.12, -2.0)))
for p in loot:
    s.loot(p)

stations = [(-34, 0.05, -40), (34, 0.05, 40), (-54, 0.05, -24), (54, 0.05, 24)]
for p in stations:
    s.health_station(p)
for Mx in corner_frames[::2]:
    s.health_station(P(Mx, (2.5, MID_Y + 0.05, -4.0)), radius=1.0)
for Mx in corner_frames[1::2]:
    s.health_station(P(Mx, (2.5, DIVE_Y + 0.05, -8.0)), radius=1.0)

# scoreboards on the N and S amp heads' upper cabinets? No: frame them over the stage lip, facing in, on the S/N truss.
for Mx in (amp_frames[0], amp_frames[2]):
    c = P(Mx, (0, CAB1 + 4.2, AMP_D / 2 - 0.55))
    yw = yaw_to(c, (0, c[1], 0))
    s.scoreboard((c[0], c[1], c[2]), yw, 8.0, height=4.0, mat=tolex, trim=volt)


# =============================================================================================== overlap guard + pad simulation
def overlap_report():
    bad = []
    for i in range(len(REG)):
        for j in range(i + 1, len(REG)):
            a, b = REG[i], REG[j]
            if np.all(a[1] < b[2]) and np.all(b[1] < a[2]):
                bad.append((a[0], b[0]))
    return bad


if __name__ == "__main__":
    for a, b in overlap_report():
        print("  overlap?", a, "x", b)
    print("[amp-sky] pads: %d  (speeds %s)" % (len(PADS), ", ".join("%.1f" % p["speed"] for p in PADS)))

    s.bake_ao(rays=12, radius=3.0, strength=0.75)
    if os.path.isdir(STAGE):
        shutil.rmtree(STAGE)
    os.makedirs(STAGE)
    out = s.build(OUT, cell=80)

    # ------------------------------------------------------------------ verify pads in SPEED physics
    from mapforge.mapdata import MapData
    md = MapData(out)
    bvh = md.collision_bvh()
    k_drag = G / 70.0 ** 2                    # quadratic drag on descent, belly terminal 70 m/s (R26FreefallTuning)
    pad_rows = json.load(open(os.path.join(out, "gameplay.json")))["jumpPads"]
    report = []
    for i, (row, meta) in enumerate(zip(pad_rows, PADS)):
        p = np.asarray(row["position"], float) + [0, 1.0, 0]
        v = np.asarray(row["normal"], float) * row["speed"]
        apex, land, tunnel, dt = p[1], None, None, 1 / 120.0
        for step in range(int(14 / dt)):
            a = np.array([0, -G, 0])
            if v[1] < 0:
                sp = np.linalg.norm(v)
                a = a - k_drag * sp * v
            nv = v + a * dt
            npos = p + (v + nv) / 2 * dt
            seg = npos - p; L = float(np.linalg.norm(seg))
            tt, tri, _, _ = bvh.intersect([p], [seg / max(L, 1e-9)], L)
            if tri[0] >= 0:
                land = p + seg / L * tt[0]
                break
            if abs(npos[0]) < 0.3 and p[0] * npos[0] <= 0 and meta["kind"] == "amp-catapult" and abs(npos[2]) < 2:
                tunnel = (float(npos[1]), float(npos[2]))
            p, v = npos, nv
            apex = max(apex, p[1])
        base = np.asarray(row["position"], float)
        line = "pad %2d %-15s v=%.1f apex +%.1f m (y=%.1f) -> %s" % (
            i, meta["kind"], row["speed"], apex - base[1] - 1.0, apex - 1.0,
            "lands %s" % [round(float(x), 1) for x in land] if land is not None else "NO LANDING")
        if tunnel:
            line += "  | crosses x=0 at y=%.1f z=%.1f (tunnel bore %.1f..%.1f)" % (tunnel[0] - 1.0, tunnel[1], 35 - KICK_R_IN, 35 + KICK_R_IN)
        report.append(line)
    os.makedirs(PREVIEWS, exist_ok=True)
    with open(os.path.join(PREVIEWS, "pad-trajectories.txt"), "w") as f:
        f.write("AMP SKY jump pads, simulated with SPEED gravity 9.8 m/s^2 + descent drag (feet +1 m start)\n")
        f.write("\n".join(report) + "\n")
    print("\n".join(report))

    # ------------------------------------------------------------------ previews (offline path tracer of the built folder)
    if "--no-preview" not in sys.argv:
        from mapforge.preview import preview_folder
        W, H = 1600, 900
        shots = [
            {"name": "01-overhead", "ortho": True, "position": [0, 140, 0], "yaw": 0, "pitch": 90, "orthoSize": 76,
             "width": 1200, "height": 1200},
            {"name": "02-iso-aerial", "position": [96, 92, -104], "lookAt": [0, 26, 0], "fov": 56, "width": W, "height": H},
            {"name": "03-low-angle-up", "position": [-20, 1.7, -34], "lookAt": [6, 38, 6], "fov": 88, "width": W, "height": H},
            {"name": "04-tunnel-run", "position": [-56, 37, 1.5], "lookAt": [0, 35, 0], "fov": 74, "width": W, "height": H},
            {"name": "05-warmup-eye", "position": [0, 1.75, -26], "lookAt": [0, 22, 20], "fov": 82, "width": W, "height": H},
            {"name": "06-dive-deck", "position": list(P(corner_frames[2], (0, DIVE_Y + 1.7, 3.5))), "lookAt": [0, 20, 0],
             "fov": 80, "width": W, "height": H},
        ]
        preview_folder(out, os.path.join(STAGE, "preview-shots"), shots=shots, markers=False, ao_rays=6)
        for sh in shots:
            shutil.copy(os.path.join(STAGE, "preview-shots", sh["name"] + ".png"), os.path.join(PREVIEWS, sh["name"] + ".png"))
        preview_folder(out, os.path.join(STAGE, "preview-markers"), shots=shots[:1], markers=True, ao_rays=4)
        shutil.copy(os.path.join(STAGE, "preview-markers", "01-overhead.png"), os.path.join(PREVIEWS, "01-overhead-markers.png"))
        from PIL import Image
        im = Image.open(os.path.join(STAGE, "preview-shots", "02-iso-aerial.png")).convert("RGB").resize((512, 288), Image.LANCZOS)
        im.save(os.path.join(out, "preview.jpg"), quality=86)
    if "--check" in sys.argv:
        from mapforge.check import check_folder
        check_folder(out, os.path.join(STAGE, "check"))

    # ------------------------------------------------------------------ install into SPEED (sealed, indexed, .meta)
    if "--no-install" not in sys.argv:
        sys.path.insert(0, KIT)
        import forge_install
        errors, warnings_ = forge_install.validate(out)
        for w in warnings_:
            print("  validate warning:", w)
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
            return hashlib.md5(("speed-forge-amp-sky/" + rel).encode()).hexdigest()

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
        index["maps"] = [row] + [r for r in index["maps"] if r.get("id") != MAP_ID]
        with open(index_path + ".tmp", "w") as h:
            json.dump(index, h, indent=1)
            h.write("\n")
        os.replace(index_path + ".tmp", index_path)
        print("[amp-sky] installed %s  manifestSha256=%s  (%d files)" % (dest, digest, len([f for f in os.listdir(dest) if not f.endswith(".meta")])))
