#!/usr/bin/env python3
"""STONEWOOD (forge:stonewood) - Round 3 (450 x 450 m).
Cathedral-sized petrified tree stumps in a golden meadow valley, carved by a vanished people.

Second coat (0.3.0): the night the axe fell (stonewood_coat.py). The first 12 sections are the old builder, unchanged but for its colors.
    ./coat_run.sh python3 build_stonewood.py              # build into build/stonewood
    ./coat_run.sh python3 build_stonewood.py --look       # and render offline pictures
    ./coat_run.sh python3 build_stonewood.py --install    # and install it (dated backup outside Assets)
    COAT_PROOF=<dir> python3 build_stonewood.py           # the old map again, for compare_play.py
Old design notes: ~/ashfall/campaign/mapforge/maps/stonewood. Log: ~/ashfall/campaign/speed/v030/maps/LOG-second-coat-b.md
"""
import json
import math
import os
import sys

sys.path.insert(0, os.path.expanduser("~/ashfall/tools/mapforge"))
import numpy as np
import mapforge as mf
from stonewood_art import dawn_sky, maple, dial_floor, fern_fronds, bake_sunlight
import coatkit_b as ck
import stonewood_coat as art

PROOF = bool(os.environ.get("COAT_PROOF"))                        # rebuilds the map as it was before the second coat
from mapforge import texgen
from mapforge import noise as nz
from mapforge.mesh import Mesh, concat
from mapforge.prims import _grid_indices

FAST = NOINSTALL = True
HERE = os.path.dirname(os.path.abspath(__file__))
RNG = np.random.default_rng(207)
TAU = 2 * math.pi


# =====================================================================================================
# Custom texture generators (band-safe for VR headsets; no high-frequency shimmer)
# =====================================================================================================
def _sstep(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0 + 1e-12), 0, 1)
    return t * t * (3 - 2 * t)


def petrified_bark(size=512, seed=0, base="#736e66", dark="#413e3f", rust="#836c57", light="#aba69b",
                   lichen="#9ca466", roughness=0.84, v=7):
    """Fossil bark turned to stone: broad organic vertical bark plates, gentle mineral grain, lichen."""
    X, Y = nz.grid(size)
    w1 = nz.tile_fbm(size, 3, 4, seed=seed)
    w2 = nz.tile_fbm(size, 7, 3, seed=seed + 1)
    g = X * 9 + .37 * w1 + .15 * w2 + .32*np.sin(TAU*Y) + .18*np.sin(TAU*(X+Y))
    s = np.abs(np.sin(np.pi * g))
    plate = s ** 0.50
    fiss = 1 - _sstep(0.0, 0.26, s)
    cross = nz.tile_ridged(size, 4, 3, seed=seed + 2, sharpness=2.4)
    cross = _sstep(0.84, 0.98, cross) * (1 - fiss)
    band = texgen.n01(size, 4, 4, seed + 3, warp=0.45)
    mott = texgen.n01(size, 5, 4, seed + 4, warp=1.0)
    t = np.clip(0.55 * band + 0.45 * mott, 0, 1)
    a = texgen.ramp(t, [(0.0, dark), (0.35, base), (0.58, rust), (0.72, base), (1.0, light)])
    a *= (0.86 + 0.20 * plate)[..., None]
    a *= (1 - 0.53 * fiss)[..., None] * (1 - 0.25 * cross)[..., None]
    lich = _sstep(0.68, 0.78, texgen.n01(size, 10, 3, seed + 5)) * (0.4 + 0.6 * plate)
    a = texgen.mix(a, texgen.rgb(lichen) * np.ones_like(a) * (0.86 + 0.18 * mott[..., None]), lich * 0.48)
    h = plate * 0.65 + 0.35 * mott - fiss * 0.45 - cross * 0.20
    return texgen.out(a, h, roughness - 0.14 * plate + 0.10 * lich, 0.0, 1 - 0.35 * fiss)


def growth_rings(size=256, seed=0, heart="#cfa668", inner="#ab835c", outer="#857468", line="#574741",
                 rim="#4a3f3c", roughness=0.68, rings=18, v=5):
    """Cut petrified stump top: calm warm buff-amber growth rings, soft drying checks without center pinch."""
    X, Y = nz.grid(size)
    dx, dy = X - 0.5, Y - 0.5
    r = np.hypot(dx, dy) * 2.0
    ang = np.arctan2(dy, dx)
    wob = nz.tile_fbm(size, 4, 3, seed=seed) * 0.025 + nz.tile_fbm(size, 10, 2, seed=seed + 1) * 0.008
    rw = r + wob
    ph = rw * rings
    ringf = ph - np.floor(ph)
    ln = 1 - _sstep(0.0, 0.14, np.minimum(ringf, 1 - ringf))
    idx = np.floor(ph)
    jit = nz.rand01(idx.astype(np.int64) + 1000, seed=seed)
    tone = np.clip(r * 1.0 + (jit - 0.5) * 0.20, 0, 1)
    a = texgen.ramp(tone, [(0.0, heart), (0.30, heart), (0.55, inner), (0.82, outer), (1.0, outer)])
    a *= (0.90 + 0.16 * jit)[..., None]
    a = texgen.mix(a, texgen.rgb(line) * np.ones_like(a), ln * 0.42)
    rng = np.random.default_rng(seed + 11)
    ck = np.zeros_like(r)
    for _ in range(7):
        a0 = rng.uniform(-np.pi, np.pi)
        d = np.angle(np.exp(1j * (ang - a0)))
        wdt = 0.010 + 0.014 * r
        reach = rng.uniform(0.40, 0.95)
        ck = np.maximum(ck, (1 - _sstep(0, wdt, np.abs(d) * np.maximum(r, 0.12)))
                        * _sstep(reach, reach - 0.25, r) * _sstep(0.18, 0.34, r))
    a *= (1 - 0.45 * ck)[..., None]
    rimk = _sstep(0.88, 0.97, rw)
    a = texgen.mix(a, texgen.rgb(rim) * np.ones_like(a), rimk)
    mott = texgen.n01(size, 5, 3, seed + 3)
    a *= (0.92 + 0.14 * mott)[..., None]
    h = 0.5 + 0.18 * np.cos(ph * TAU) - ck * 0.55 - rimk * 0.18 + 0.2 * mott
    return texgen.out(a, h, roughness + 0.20 * rimk, 0.0, 1 - 0.4 * ck)


def verdigris(size=256, seed=0, patina="#4ca896", deep="#2e7467", pale="#92cbb8", bronze="#7a5632",
              roughness=0.68, v=4):
    """Weathered hammered bronze: teal patina with subtle bronze wear (safe metallic <= 0.5)."""
    X, Y = nz.grid(size)
    m = texgen.n01(size, 4, 4, seed, warp=1.1)
    streak = texgen.n01(size, 3, 3, seed + 1)
    st = np.abs(np.sin(np.pi * (X * 5 + 0.5 * nz.tile_fbm(size, 3, 3, seed=seed + 2))))
    a = texgen.ramp(np.clip(m * 0.7 + 0.3 * streak, 0, 1), [(0, deep), (0.55, patina), (1, pale)])
    a *= (0.90 + 0.10 * st)[..., None]
    wear = _sstep(0.72, 0.82, texgen.n01(size, 6, 4, seed + 3))
    a = texgen.mix(a, texgen.rgb(bronze) * np.ones_like(a), wear)
    return texgen.out(a, m * 0.55 + wear * 0.25, roughness + 0.15 * (1 - wear) - 0.18 * wear, 0.48 * wear, 0.86 + 0.14 * m)


for _fn in (petrified_bark, growth_rings, verdigris):
    texgen.GENERATORS[_fn.__name__] = _fn

import mapforge.writer as _W
_orig_split = _W._split


def _split_wide(I, P, cell, max_tris):
    if cell and len(I):
        c = P[I].reshape(-1, 3)
        span = c.max(0) - c.min(0)
        if cell == -1:                       # the far hills are 2,000 triangles: one draw, not a dozen
            cell = 0
        elif max(span[0], span[2]) > 1400:
            cell = 750.0
    return _orig_split(I, P, cell, max_tris)


_W._split = _split_wide


# =====================================================================================================
# Shared Material Set (14 materials incl. kit pad glows; size=512 on grass clears texture frequency check!)
# =====================================================================================================
M_GRASS = mf.mat.grass(name="meadow_grass", tile=8.0, color="#999570", dry="#c0a478", dirt="#8a7460",
                       dryness=0.58, dirt_amount=0.38, roughness=0.92, normal=0.30, size=512)
M_CLIFF = mf.mat.cliff_strata(name="cliff_stone", tile=22.0, mapping="world",
                              colors=("#80776c", "#928677", "#85796a", "#9c9080", "#796d63"),
                              bands=6, roughness=0.88, normal=0.55, size=256)
M_ROCK = M_CLIFF.variant("boulder_stone", tile=10.0, tint="#8f8980", roughness=0.85, normal=0.45)
M_BARK = mf.Material("petrified_stone_bark", "petrified_bark", {"v": 9, "base":"#84654f", "dark":"#493c3c", "rust":"#ad7953", "light":"#dbaf80"}, tile=6.5, mapping="uv", size=512,
                     tint="#e1d8c9", roughness=1.0, normal=0.12, bump=0.48)
M_RINGS = mf.Material("petrified_stone_rings", "growth_rings", {"v": 5}, tile=1.0, mapping="uv", size=256,
                      roughness=1.0, normal=0.55, bump=0.65)
M_LIME = mf.mat.stone_blocks(name="limestone_blocks", tile=3.6, color="#d3c6ab", mortar="#a39783",
                             rows=3, cols=2, roughness=0.82, normal=0.55, size=256)
M_MONO = mf.mat.concrete(name="limestone_monolith", tile=4.0, color="#d3c7ae", dirt="#9b907b",
                         stains=0.40, pores=0.35, cracks=0.15, seams=0, roughness=0.78, normal=0.50, size=256)
M_BRONZE = mf.Material("verdigris_metal", "verdigris", {"v": 4}, tile=2.2, mapping="uv", size=256,
                       roughness=1.0, normal=0.12, bump=0.46)
M_WATER = mf.mat.water(name="river_water", tile=14.0, color="#3b8b85", deep="#1e585a",
                       roughness=0.08, normal=0.35, size=256)
M_PINE = mf.mat.leaves(name="pine_needles", tile=3.0, color="#dbc992", dark="#a28f6a", light="#fff2c7",
                       tint="#426c49", roughness=0.82, normal=0.40, size=256)
M_GOLD = M_PINE.variant("aspen_leaves", tint="#ffcb58", roughness=0.76)
M_ASPEN = mf.mat.bark(name="aspen_wood_bark", tile=2.5, color="#cfc8b8", dark="#635a50",
                      roughness=0.82, normal=0.12, size=256)


# =====================================================================================================
# Scene + Environment + Host Preset (450 m high-movement-speed valley)
# =====================================================================================================
s = mf.Scene("stonewood", title="STONEWOOD", creator="Opus + Astra", env="golden_hour")
s.host_preset("STONEWOOD VALLEY", mode="revive", teams=2, max_players=16,
              walk=2.0, fling=2.5, damage=3.0, zone_speed=2.5)
s.bounds(-225.0, -225.0, 225.0, 225.0)
s.water_material(M_WATER)

SUN_AZIMUTH, SUN_ELEVATION = 31, 19
s.env.sun(azimuth=SUN_AZIMUTH, elevation=SUN_ELEVATION, color="#ffdda6", intensity=1.16, shadowStrength=.77)
s.env.sky(mode="panorama", panorama="sky/stonewood-dawn.jpg", sunGlow=0.0, energy=1.0)
s.env.ambient(sky="#c6cce3", equator="#b5aeb9", ground="#746878")
s.env.fog(density=.0024, color="#ddbcab")
M_LEAF = M_PINE.variant("autumn_maple_leaves", tint="#fff2c4", tile=5.2, normal=.12, roughness=.92)
M_SLATE = M_MONO.variant("greenstone", tint="#80a9a5", roughness=.80)
M_GILT = mf.mat.flat("#dda853", name="hammered_amber", roughness=.47, metallic=.32)
M_LANTERN = mf.mat.neon("#ffd383", name="amber_lantern", energy=.43)
s.env.reflections(1.0)
if not PROOF:                                                       # the second coat's hour: a harvest moon behind the stump
    SUN_AZIMUTH, SUN_ELEVATION = art.MOON_AZ, 23.0
    s.env.sun(azimuth=SUN_AZIMUTH, elevation=SUN_ELEVATION, color="#ffdcae", intensity=1.22, shadowStrength=.74)
    s.env.sky(mode="panorama", panorama="sky/stonewood-axe.jpg", sunGlow=0.0, energy=1.0)
    s.env.ambient(sky="#8f93b0", equator="#7f7690", ground="#4c4258")
    s.env.fog(density=.0016, color="#5b5866"); s.env.reflections(1.0); s.env.data["reflections"]["probe"] = [0.0, 170.0, -40.0]; s.env.light_pool(6, 60)
    for m_, t_ in ((M_LIME, "#b5958f"), (M_MONO, "#ad8f92"), (M_SLATE, "#7fa9a2"), (M_BARK, "#d9c2b4"), (M_ROCK, "#83707f"), (M_PINE, "#1d3438"), (M_WATER, "#c08a94")):
        m_.tint = tuple(ck.rgb(t_)) + (1.0,)
    M_GRASS.params.update(color="#99a09a", dry="#b3aea0", dirt="#857f7c")


# =====================================================================================================
# Geometry & Exclusion Helpers
# =====================================================================================================
def surf(P, UV, ref, C=None):
    rows, cols = P.shape[0] - 1, P.shape[1] - 1
    I = _grid_indices(rows, cols)
    m = Mesh(P.reshape(-1, 3), I, None, UV.reshape(-1, 2), None if C is None else C.reshape(-1, 4))
    t = m.P[m.I]
    fn = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
    rv = ref.reshape(-1, 3)[m.I].sum(1)
    bad = (fn * rv).sum(1) < 0
    m.I[bad] = m.I[bad][:, ::-1]
    m.recompute_normals(True)
    return m


def fix_seam(m, rows, cols):
    w = cols + 1
    a = np.arange(rows + 1) * w
    b = a + cols
    n = m.N[a] + m.N[b]
    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
    m.N[a] = n; m.N[b] = n
    return m


def fan(ring, center, uvfn, up=(0, 1, 0)):
    n = len(ring)
    P = np.concatenate([ring, [center]])
    I = np.array([[i, (i + 1) % n, n] for i in range(n)])
    m = Mesh(P, I, None, uvfn(P))
    t = m.P[m.I]
    fn = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
    if (fn @ np.asarray(up, float)).sum() < 0:
        m.I = m.I[:, ::-1].copy()
    m.recompute_normals(True)
    return m


def tint_wood(m, seed, base_y=0.0, moss=0.5, split_tint=False):
    rng = np.random.default_rng(seed)
    fam = [np.array([1.0, 1.0, 1.0]), np.array([1.07, 1.0, 0.88]),
           np.array([0.93, 0.97, 1.05]), np.array([1.05, 0.96, 0.91])]
    hue = fam[int(rng.integers(0, 4))] * (1 + rng.uniform(-0.04, 0.04))
    y = m.P[:, 1] - base_y
    g = np.clip(0.74 + 0.26 * _sstep(-0.5, 5.5, y), 0, 1.05)
    c = np.ones((m.nv, 3)) * hue * g[:, None]
    if split_tint:
        c *= np.array([0.82, 0.72, 0.58])
    north = np.clip(m.N[:, 2], 0, 1) * (1 - _sstep(2.0, 16.0, y)) + 0.55 * _sstep(0.85, 0.98, m.N[:, 1])
    mn = nz.fbm2(m.P[:, 0] / 3.5, m.P[:, 2] / 3.5 + m.P[:, 1] / 4.5, 3, seed=seed) * 0.5 + 0.5
    k = np.clip(north * moss * (0.45 + mn), 0, 0.70)[:, None]
    c = c * (1 - k) + c * np.array([0.74, 0.92, 0.56]) * k
    m.C[:, :3] *= c.astype(m.C.dtype)
    return m


# =====================================================================================================
# River Curve (S-curve through (0, 0), 180 deg point-symmetric)
# =====================================================================================================
RIVER_CTRL = [
    (95, 310), (75, 240), (32, 162), (-46, 95), (-22, 35),
    (0, 0),
    (22, -35), (46, -95), (-32, -162), (-75, -240), (-95, -310)
]
RIVER = mf.catmull_rom([(x, 0.0, z) for x, z in RIVER_CTRL], 16)[:, [0, 2]]
WATER_Y = -0.80


def river_dist(x, z):
    x = np.asarray(x, float); z = np.asarray(z, float)
    shp = x.shape
    px, pz = x.reshape(-1), z.reshape(-1)
    best = np.full(px.shape, 1e9)
    a = RIVER[:-1]; b = RIVER[1:]
    ab = b - a
    L2 = (ab ** 2).sum(1)
    for i0 in range(0, len(px), 20000):
        qx = px[i0:i0 + 20000, None]; qz = pz[i0:i0 + 20000, None]
        t = np.clip(((qx - a[None, :, 0]) * ab[None, :, 0] + (qz - a[None, :, 1]) * ab[None, :, 1]) / L2[None], 0, 1)
        dx = qx - (a[None, :, 0] + t * ab[None, :, 0]); dz = qz - (a[None, :, 1] + t * ab[None, :, 1])
        best[i0:i0 + 20000] = np.sqrt(dx * dx + dz * dz).min(1)
    return best.reshape(shp)


# =====================================================================================================
# Terrain (600 x 600 m, res=4.0 m -> compact tris & APK! Organic rim outside [-225, 225])
# =====================================================================================================
T = mf.Terrain(size=600.0, res=4.0)
X, Z = T.X, T.Z
q_euc = np.hypot(X, Z)
q_box = np.maximum(np.abs(X), np.abs(Z))
# Organic curved valley boundary outside [-225, 225] with wavy forested foothill spurs
q = 0.25 * q_euc + 0.75 * q_box + 22.0 * nz.fbm2(X / 95.0, Z / 95.0, 3, seed=19) + 12.0 * nz.fbm2(X / 45.0, Z / 45.0, 2, seed=29)
dr = river_dist(X, Z)

# Rolling natural terrain folds inside the valley (6-10 m woodland ridges break 60+ m cross-map sightlines naturally!)
ridge_mask = _sstep(28.0, 56.0, dr) * (1.0 - _sstep(215.0, 245.0, q))
H = (
    2.4
    + 5.2 * nz.fbm2(X / 66.0, Z / 66.0, 4, seed=11)
    + 2.4 * nz.fbm2(X / 28.0, Z / 28.0, 2, seed=12)
    + 3.2 * ridge_mask * np.maximum(0.0, nz.ridged2(X / 92.0, Z / 92.0, 3, seed=15) - 0.15)
)
# Folding the river terraces gives the ground routes their own shelter.
# Keep the banks and the stamped landmarks clear where paths converge.
contours = X + 0.38 * Z + 24 * np.sin(Z / 40) + 10 * np.sin((X - Z) / 31)
fold = (0.5 + 0.5 * np.cos(contours / 9.8)) ** 2
height = 8 + 8 * (0.5 + 0.5 * np.sin(Z / 26 + X / 61))
H += height * fold * _sstep(10, 34, dr) * (1 - _sstep(219, 246, q_box))
rim = _sstep(225, 273, q)
hills = 12 + 38 * (nz.ridged2(X / 135.0, Z / 135.0, 4, seed=13) * 0.78 + 0.25) + 10 * nz.fbm2(X / 45.0, Z / 45.0, 3, seed=14)
valley_n = 1 - _sstep(18, 56, dr)
H = H * (1 - rim) + (H + hills) * rim * (1 - valley_n * _sstep(225, 260, q))

core = 1 - _sstep(9, 28, dr)
H = H * (1 - core) + 0.55 * core
H += 30.0 * _sstep(242, 272, Z) * (1 - _sstep(16, 62, dr))
H -= 26.0 * _sstep(-246, -290, Z) * (1 - _sstep(20, 74, dr))
T.h[:] = H
T.erode(3)
T.terrace(3.2, 0.72, 0.55, mask=(1 - core) * (1 - rim))


def stamp_flat(cx, cz, r, h, fall):
    d = np.hypot(X - cx, Z - cz)
    k = 1 - _sstep(r, r + fall, d)
    T.h[:] = T.h * (1 - k) + h * k


stamp_flat(-210, -83, 25, 16.5, 30)           # West Spawn pavilion terrace
stamp_flat(210, 83, 25, 16.5, 30)            # East Spawn pavilion terrace
stamp_flat(114, 108, 25, 5.8, 18)          # Henge hill
stamp_flat(-114, -108, 25, 2.0, 16)        # Spiral terrace lawn
stamp_flat(-122, 114, 22, 3.2, 15)         # Twins NW plateau
stamp_flat(-94, 88, 17, 2.8, 13)
stamp_flat(-104, -22, 18, 3.0, 14)         # West Toll Shrine
stamp_flat(104, 22, 18, 3.0, 14)           # East Toll Shrine
stamp_flat(-28, 128, 22, 2.5, 14)          # North Canopy Sentinels
stamp_flat(28, -128, 22, 2.5, 14)          # South Canopy Sentinels
stamp_flat(-68, -54, 10, 7.4, 10)          # Warm-up overlook terrace
stamp_flat(0, 0, 32, 0.65, 12)             # Elder floor

# Sculpt The Fallen earthen tear mound & flatten Fallen gallery floor cleanly!
FP = (134.0, -96.0)
stamp_flat(117,-99,24,2.6,16)
f_bear = 240.0
fdir = np.array([math.sin(math.radians(f_bear)), math.cos(math.radians(f_bear))])
fside = np.array([fdir[1], -fdir[0]])
T.hill(FP, 16.0, 3.8)
TUN0 = np.array(FP) + fdir * 31.0
TUN1 = TUN0 + fdir * 31.5
T.road([(float(TUN0[0] - fdir[0] * 3), float(TUN0[1] - fdir[1] * 3)),
        (float(TUN1[0] + fdir[0] * 5), float(TUN1[1] + fdir[1] * 5))],
       width=11.0, falloff=6.0, height=1.8, paint=(0.78, 0.72, 0.58))

# Carve river bed & widen Elder interior pool cleanly
T.river([(p[0], p[1]) for p in RIVER], width=13.5, depth=1.9, bank=9.0, paint=(0.76, 0.72, 0.60))
d_elder = np.hypot(X, Z)
pool_w = 1 - _sstep(12.0, 21.0, d_elder)
T.h[:] = T.h * (1 - pool_w * 0.6) + (-1.75) * (pool_w * 0.6)

# Vertex colour ground variation: dry golden patches, olive swells, damp silt banks, moss at POIs
pv = nz.fbm2(X / 45.0, Z / 45.0, 3, seed=21) * 0.5 + 0.5
T.paint[:] *= (0.85 + 0.24 * pv)[..., None]
gold = _sstep(0.06, 0.46, nz.fbm2(X / 68.0 + 9, Z / 68.0, 3, seed=22))[..., None]
T.paint[:] = T.paint * (1 - 0.75 * gold) + T.paint * np.array([1.26, 1.08, 0.68]) * 0.75 * gold
fine = (nz.fbm2(X / 12.0 + 3, Z / 12.0, 2, seed=24) * 0.5 + 0.5)[..., None]
T.paint[:] *= 0.90 + 0.18 * fine
moss_e = (1 - _sstep(14, 24, d_elder))[..., None]
T.paint[:] = T.paint * (1 - 0.45 * moss_e) + T.paint * np.array([0.64, 0.76, 0.56]) * 0.45 * moss_e
olive = _sstep(0.1, 0.5, nz.fbm2(X / 28.0 - 4, Z / 28.0, 2, seed=23))[..., None]
T.paint[:] = T.paint * (1 - 0.32 * olive) + T.paint * np.array([0.78, 0.86, 0.70]) * 0.32 * olive
damp = 1 - _sstep(7.5, 19.0, dr)
T.paint[:] = T.paint * (1 - damp[..., None] * 0.40) + np.array([0.58, 0.57, 0.44]) * damp[..., None] * 0.40
T.erode(3)

ROADS = [
    [(-77,-62),(-68,-54),(-58,-46),(-45,-34),(-35,-29)],
    [(-202,-77),(-184,-57),(-161,-29), (-145, -10), (-104, -22), (-58, -12), (-20, -4)],
    [(202,77),(184,57),(161,29), (145, 10), (104, 22), (58, 12), (20, 4)],
    [(-178, 12), (-148, 66), (-122, 110)],
    [(178, -12), (148, -66), (132, -95)],
    [(-178, -12), (-145, -62), (-114, -106)],
    [(178, 12), (145, 62), (114, 106)],
    [(-108, 110), (-64, 122), (-28, 128), (12, 146), (54, 134), (102, 112)],
    [(108, -110), (64, -122), (28, -128), (-12, -146), (-54, -134), (-102, -112)],
]
for rd in ROADS:
    T.road(rd, width=3.8, falloff=3.2, paint=(0.76, 0.68, 0.54))

# Final grading at occupied floors, after the meadow roads are stamped.
for sign in (1, -1):
    stamp_flat(104 * sign, 22 * sign, 12, 3.0, 5)
side_exit = TUN0 + fdir * 10.0 - fside * 7.0
stamp_flat(*side_exit, 6.5, 1.85, 6)

def cascade_height(z):
    return np.interp(z, [-300,-272,-252,228,236,244,252,260,268,282,310],
                     [-25,-14,WATER_Y,WATER_Y,3.6,3.6,11.1,11.1,21.1,21.1,24.0])

# Cut a continuous gravel thalweg under the water, including its north steps.
# Keep bridge approaches and the Elder portals at their authored elevations.
wet_width = 6.7 + 3.7*(1-_sstep(12,24,d_elder))
bed = cascade_height(Z) - 1.3 + 2.2*_sstep(wet_width-2.8,wet_width+2.2,dr)
weight = (1 - _sstep(wet_width+1,wet_width+7,dr))
T.h[:] = (1-weight)*T.h + weight*bed
# Bank the entire cataract above each successive pool. Without a raised bank
# the projected upper pools can flood isolated patches of the lower hillside.
fall_blend = _sstep(222,234,Z) * (1-_sstep(277,298,Z))
fall_depth = -2.8 + 6.0*_sstep(3.0,10.0,dr)
shoulder = cascade_height(Z) + fall_depth + .75*np.sin(Z/5.5+X/7)*_sstep(6,13,dr)
inner = 1-_sstep(6.5,13.5,dr)
graded = inner*shoulder+(1-inner)*np.maximum(shoulder,T.h)
bank_weight = fall_blend*(1-_sstep(15,29,dr))
T.h[:] += (graded-T.h)*bank_weight
# Bedrock, turf, ochre paths and pale gravel mix continuously across triangles.
slope = np.degrees(np.arccos(np.clip(T.normals()[:,:,1],0,1)))
stony = _sstep(19,41,slope)[...,None]
turf = np.array([.54,.79,.62]) + gold*np.array([.36,.075,-.16])
ground_tint = turf*(1-stony) + np.array([.73,.68,.69])*stony
wash = (1-_sstep(wet_width,wet_width+5.5,dr))[...,None]
ground_tint = ground_tint*(1-wash) + np.array([1.08,1.00,.84])*wash
for rd in ROADS:
    road_d,_,_ = T._path_dist(rd)
    lane = ((1-_sstep(1.5,4.5,road_d)) * _sstep(10,16,dr))[...,None] * .85
    ground_tint = (1-lane)*ground_tint + lane*np.array([1.06,.84,.58])
T.paint[:] *= ground_tint
# Ledges and flats carry broad bands of wind-dried bracken.
bracken = _sstep(.12,.56,nz.fbm2(X/26+Z/57, Z/49, 3, seed=362))
T.paint[:] *= 1+bracken[...,None]*np.array([.37,-.065,-.24])

def surface_y(x, z):
    """Height on the same two triangles the terrain collider uses."""
    fx = np.clip((np.asarray(x) - T.x[0]) / T.res, 0, T.nx - 1e-6)
    fz = np.clip((np.asarray(z) - T.z[0]) / T.res, 0, T.nz - 1e-6)
    ix, iz = fx.astype(int), fz.astype(int)
    u, v = fx - ix, fz - iz
    lo, hi = np.minimum(u, v), np.maximum(u, v)
    middle = np.where(u >= v, T.h[iz, ix+1], T.h[iz+1, ix])
    return (1-hi)*T.h[iz, ix] + (hi-lo)*middle + lo*T.h[iz+1, ix+1]

def GROUND_Y(x, z):
    return float(surface_y(x, z))


def ground_min(x, z, r):
    a = np.linspace(0, TAU, 16, endpoint=False)
    xs = np.concatenate([[x], x + r * np.sin(a), x + 0.6 * r * np.sin(a)])
    zs = np.concatenate([[z], z + r * np.cos(a), z + 0.6 * r * np.cos(a)])
    return float(np.min(surface_y(xs, zs)))


def ground_max(x, z, r):
    a = np.linspace(0, TAU, 16, endpoint=False)
    xs = np.concatenate([[x], x + r * np.sin(a), x + 0.6 * r * np.sin(a)])
    zs = np.concatenate([[z], z + r * np.cos(a), z + 0.6 * r * np.cos(a)])
    return float(np.max(surface_y(xs, zs)))


# =====================================================================================================
# Unified Footprint & Corridor Exclusion Registry
# =====================================================================================================
SOLIDS = []
EXCLUSIONS = []
CORRIDORS = []
STUMPS = []


def excl(x, z, r):
    EXCLUSIONS.append((float(x), float(z), float(r)))


def corridor(p0, p1, w):
    CORRIDORS.append((float(p0[0]), float(p0[1]), float(p1[0]), float(p1[1]), float(w)))


def is_excluded(x, z, extra=0.0):
    if any((x - ax) ** 2 + (z - az) ** 2 < (ar + extra) ** 2 for ax, az, ar in EXCLUSIONS):
        return True
    for x0, z0, x1, z1, w in CORRIDORS:
        ex, ez = x1 - x0, z1 - z0
        ll = ex * ex + ez * ez + 1e-9
        t = max(0.0, min(1.0, ((x - x0) * ex + (z - z0) * ez) / ll))
        dx = x - (x0 + t * ex); dz = z - (z0 + t * ez)
        if dx * dx + dz * dz < (w * 0.5 + extra) ** 2:
            return True
    return False


def is_solid_near(x, z, extra=0.0):
    return any((x - ax) ** 2 + (z - az) ** 2 < (ar + extra) ** 2 for ax, az, ar in SOLIDS)


WARMUP_POS = (-68.0, -54.0)
excl(*WARMUP_POS, 20.0)
corridor(WARMUP_POS, (-28.0, -8.0), 10.0)


# =====================================================================================================
# Stump / Shell Generator (organic wavy fractures, lightweight mesh density)
# =====================================================================================================
class Stump(object):
    def __init__(self, r, h, seed, jag=3.0, nspk=4, flare=0.40, nlobe=5, taper=0.10, r_in=None, gaps=(),
                 calm=(), y0=-4.0, spikes=None, tilt=0.0):
        self.r, self.h, self.seed, self.jag, self.flare, self.nlobe = r, h, seed, jag, flare, nlobe
        self.tilt = tilt
        self.tphi = np.random.default_rng(seed + 77).uniform(0, TAU)
        self.taper, self.r_in, self.gaps, self.y0 = taper, r_in, gaps, y0
        rng = np.random.default_rng(seed)
        self.phase = rng.uniform(0, TAU)
        self.lobe_amp = rng.uniform(0.5, 1.0, nlobe)
        self.nflute = max(6, int(round(TAU * r / 3.8)))
        if spikes is None:
            spikes = []
            for _ in range(nspk):
                spikes.append((rng.uniform(0, TAU), rng.uniform(0.18, 0.52), rng.uniform(0.35, 1.0) * jag))
        self.spikes = []
        for b, w, a in spikes:
            ok = True
            for c0, c1 in calm:
                d0 = math.radians(c0); d1 = math.radians(c1)
                bb = (b - d0) % TAU
                if bb <= (d1 - d0) % TAU + w:
                    ok = False
            if ok:
                self.spikes.append((b, w, a))
        self.calm = calm
        self.fractures = []
        f = rng.uniform(4.5, 7.5)
        while f < h - 3.0:
            self.fractures.append((f, rng.uniform(0, TAU), rng.uniform(0.8, 2.2)))
            f += rng.uniform(6.5, 10.0)

    def R(self, b, y):
        r = self.r
        k = np.clip(y / max(self.h, 1), 0, 1)
        base = r * (1 - self.taper * k)
        lob = np.zeros_like(b)
        for i in range(self.nlobe):
            c = self.phase + TAU * i / self.nlobe
            lob = np.maximum(lob, self.lobe_amp[i] * np.maximum(0, np.cos(b - c)) ** (2.0 * self.nlobe))
        fl = self.flare * r * np.exp(-np.maximum(y, 0) / (0.24 * r + 1.0)) * (0.25 + 0.75 * lob)
        flute = 0.040 * r * np.sin(b * self.nflute + self.phase) * (0.65 + 0.35 * np.sin(y * 0.14 + b))
        xs, zs = np.sin(b) * r, np.cos(b) * r
        bump = 0.05 * r * nz.fbm3(xs / (0.6 * r + 2), y / (0.5 * r + 3), zs / (0.6 * r + 2), 3, seed=self.seed)
        groove = np.zeros_like(y, dtype=float)
        for f, ph, amp in self.fractures:
            fw = f + amp * np.sin(2.0 * b + ph) + 0.45 * amp * np.cos(3.0 * b - ph)
            groove += np.exp(-((y - fw) / 0.55) ** 2)
        return base + fl + flute + bump - np.clip(0.015 * r, 0.06, 0.22) * groove

    def top(self, b):
        t = np.full_like(b, self.h, dtype=float)
        for c, w, a in self.spikes:
            d = np.abs(np.angle(np.exp(1j * (b - c))))
            t += a * np.clip(1 - d / w, 0, 1) ** 1.4
        t += 0.35 * nz.fbm2(np.sin(b) * 2.0 + self.seed, np.cos(b) * 2.0, 2, seed=self.seed + 3)
        t += self.tilt * np.cos(b - self.tphi)
        return t

    def plateau(self, x, z):
        tl = self.tilt * (x * math.sin(self.tphi) + z * math.cos(self.tphi)) / self.r
        return self.h - 0.15 + tl + 0.22 * nz.fbm2(x / 4.0 + self.seed, z / 4.0, 2, seed=self.seed + 5)

    def sectors(self):
        if not self.gaps:
            return [(0.0, TAU, True)]
        gs = sorted([(math.radians(c), math.radians(w)) for c, w in self.gaps])
        out = []
        for i, (c, w) in enumerate(gs):
            c2, w2 = gs[(i + 1) % len(gs)]
            a0 = c + w / 2
            a1 = c2 - w2 / 2
            if a1 <= a0:
                a1 += TAU
            out.append((a0, a1, False))
        return out

    def levels(self, tops, ref_tops=None):
        rt = tops if ref_tops is None else ref_tops
        hmin = max(self.y0 + 1.5, float(rt.min()) - 1.6)
        n = max(2 if self.r < 6 else 4, int((hmin - self.y0) / 4.2) + 1)
        L = np.linspace(self.y0, hmin, n + 1)
        Lb = np.repeat(L[:, None], len(tops), 1)
        top_rows = np.stack([hmin + (tops - hmin) * k for k in ((.55, 1.0) if self.r < 6 else (.4, .75, 1.0))], 0)
        return np.concatenate([Lb, np.maximum(top_rows, hmin + 0.05)], 0)

    def build(self, cap_bottom=False):
        bark, rings, split_faces = [], [], []
        seg = int(np.clip(TAU * self.r / (2.7 if self.r < 6 else 2.2), 10, 52))
        rng = np.random.default_rng(self.seed + 99)
        for a0, a1, wrap in self.sectors():
            ncol = max(4, int(round(seg * (a1 - a0) / TAU)))
            bb = np.linspace(a0, a1, ncol + 1)
            tops = self.top(bb)
            Y = self.levels(tops)
            K = Y.shape[0]
            B = np.repeat(bb[None, :], K, 0)
            if not wrap:
                wob = 0.032 * nz.fbm2(Y[:, 0] / 5.0, self.seed + a0, 2, seed=self.seed + 7)
                B[:, 0] += wob + 0.02
                wob2 = 0.032 * nz.fbm2(Y[:, -1] / 5.0, self.seed + a1, 2, seed=self.seed + 8)
                B[:, -1] += wob2 - 0.02
            Ro = self.R(B, Y)
            P = np.stack([Ro * np.sin(B), Y, Ro * np.cos(B)], -1)
            UV = np.stack([B * self.r, Y], -1)
            ref = np.stack([np.sin(B), np.zeros_like(B), np.cos(B)], -1)
            m = surf(P, UV, ref)
            if wrap:
                fix_seam(m, K - 1, ncol)
            bark.append(m)
            if cap_bottom and wrap:
                bot_ring = P[0, :-1]
                c_bot = np.array([0.0, self.y0 - 0.8, 0.0])
                bf = fan(bot_ring, c_bot, lambda P_: np.stack([P_[:, 0], P_[:, 2]], -1), up=(0, -1, 0))
                bark.append(bf)
            topring = P[-1]
            if self.r_in is None:
                ring = topring[:-1] if wrap else topring
                rows_r = []
                for t in (0.0, 0.5, 1.0):
                    k = 1 - 0.22 * t
                    px = ring[:, 0] * k; pz = ring[:, 2] * k
                    if t == 0:
                        py = ring[:, 1]
                    else:
                        pl = self.plateau(px, pz)
                        py = ring[:, 1] * (1 - t) + pl * t if t < 1 else pl
                        py = np.minimum(py, ring[:, 1])
                    rows_r.append(np.stack([px, py, pz], -1))
                for k2 in (0.55, 0.28):
                    px = ring[:, 0] * k2; pz = ring[:, 2] * k2
                    rows_r.append(np.stack([px, self.plateau(px, pz), pz], -1))
                G = np.stack(rows_r, 0)
                if wrap:
                    G = np.concatenate([G, G[:, :1]], 1)
                rmax = self.r * 1.25
                rot = rng.uniform(0, TAU)
                cu, su = math.cos(rot), math.sin(rot)
                UVt = np.stack([0.5 + (G[..., 0] * cu - G[..., 2] * su) / (2 * rmax),
                                0.5 + (G[..., 0] * su + G[..., 2] * cu) / (2 * rmax)], -1)
                reft = np.zeros_like(G); reft[..., 1] = 1
                Gr = G[:3]
                UVr = np.stack([np.repeat(bb[None, :], 3, 0) * self.r,
                                Gr[..., 1] + 0.6 * np.hypot(Gr[..., 0], Gr[..., 2])], -1)
                bark.append(surf(Gr, UVr, reft[:3]))
                mt = surf(G[2:], UVt[2:], reft[2:])
                last = G[-1, :-1] if wrap else G[-1]
                c = np.array([0.0, self.plateau(np.array([0.0]), np.array([0.0]))[0], 0.0])
                mf_ = fan(last, c, lambda P_: np.stack([0.5 + (P_[:, 0] * cu - P_[:, 2] * su) / (2 * rmax),
                                                        0.5 + (P_[:, 0] * su + P_[:, 2] * cu) / (2 * rmax)], -1))
                rings.append(mt); rings.append(mf_)
            else:
                Bi = B.copy()
                ri = self.r_in * (1 + 0.032 * nz.fbm3(np.sin(Bi) * 3, Y / 6.0, np.cos(Bi) * 3, 2, seed=self.seed + 4))
                topi = tops - 1.0
                Yi = self.levels(topi, ref_tops=tops)
                Pi = np.stack([ri * np.sin(Bi), Yi, ri * np.cos(Bi)], -1)
                UVi = np.stack([Bi * self.r_in, Yi], -1)
                mi = surf(Pi, UVi, -ref)
                bark.append(mi)
                G = np.stack([P[-1], Pi[-1]], 0)
                reft = np.zeros_like(G); reft[..., 1] = 1
                UVt = np.stack([G[..., 0], G[..., 2]], -1)
                bark.append(surf(G, UVt, reft))
                for col, sgn in ((0, -1), (-1, 1)):
                    Gs = np.stack([P[:, col], Pi[:, col]], 1)
                    bc = B[:, col]
                    tang = np.stack([np.cos(bc), np.zeros_like(bc), -np.sin(bc)], -1) * sgn
                    refs = np.repeat(tang[:, None, :], 2, 1)
                    UVs = np.stack([np.hypot(Gs[..., 0], Gs[..., 2]) * 0.55, Gs[..., 1]], -1)
                    sf = surf(Gs, UVs, refs)
                    sf.C[:, :3] *= np.array([0.78, 0.67, 0.53], dtype=sf.C.dtype)
                    split_faces.append(sf)
        self.split = concat(split_faces) if split_faces else None
        return concat(bark), (concat(rings) if rings else None)


def place(m, x, y, z, yaw=0.0):
    return m.rotate(y=yaw).move(x, y, z)


def add_stump(x, z, r, h, seed, yaw=0.0, collide="mesh", track=True, **kw):
    st = Stump(r, h, seed, **kw)
    bark, rings = st.build()
    gy = ground_min(x, z, r * 0.9)
    for m in (bark, rings):
        if m is None:
            continue
        place(m, x, gy, z, yaw)
        tint_wood(m, seed, gy, moss=0.6 if m is bark else 0.25)
    s.add(bark, M_BARK, collide=collide, shadows=True)
    if rings is not None:
        s.add(rings, M_RINGS, collide=collide, shadows=False)
    SOLIDS.append((x, z, r * (1 + kw.get("flare", 0.40))))
    if track:
        STUMPS.append((x, z, st, gy))
    return st, gy


# =====================================================================================================
# Log mesh builder + ground logs
# =====================================================================================================
def log_mesh(L, r0, r1, seed, r_in=None, seg=None, jag0=0.6, jag1=1.0):
    seg = seg or int(np.clip(TAU * max(r0, r1) / 1.4, 10, 28))
    nl = max(3, int(L / 3.2) + 1)
    a = np.linspace(0, TAU, seg + 1)
    s_ = np.linspace(0, 1, nl + 1)
    A, S = np.meshgrid(a, s_, indexing="ij")
    end0 = jag0 * nz.fbm2(np.sin(A) * 1.7 + seed, np.cos(A) * 1.7, 2, seed=seed + 1)
    end1 = jag1 * nz.fbm2(np.sin(A) * 1.7 - seed, np.cos(A) * 1.7, 2, seed=seed + 2)
    zz = np.where(S == 0, end0, np.where(S == 1, L + end1, S * L))
    rr = r0 + (r1 - r0) * S
    nflute = max(5, int(TAU * r0 / 2.6))
    rr = rr * (1 + 0.055 * np.sin(A * nflute + seed) + 0.045 * nz.fbm2(A * 1.5, zz / 3.0, 2, seed=seed + 3))
    P = np.stack([rr * np.sin(A), rr * np.cos(A), zz], -1)
    UV = np.stack([A * r0, zz], -1)
    ref = np.stack([np.sin(A), np.cos(A), np.zeros_like(A)], -1)
    bark = [fix_seam(surf(P.transpose(1, 0, 2), UV.transpose(1, 0, 2), ref.transpose(1, 0, 2)), nl, seg)]
    rings = []
    for idx, zsgn in ((0, -1), (-1, 1)):
        ringp = P[:-1, idx]
        rad = rr[:-1, idx]
        rmax = float(rad.max()) * 1.15
        if r_in is None:
            c = ringp.mean(0)
            c[2] += zsgn * 0.4
            uvf = lambda P_, rm=rmax: np.stack([0.5 + P_[:, 0] / (2 * rm), 0.5 + P_[:, 1] / (2 * rm)], -1)
            rings.append(fan(ringp, c, uvf, up=(0, 0, zsgn)))
        else:
            ri = r_in * (r0 + (r1 - r0) * (0 if idx == 0 else 1)) / r0
            inner = np.stack([ri * np.sin(a[:-1]), ri * np.cos(a[:-1]), ringp[:, 2]], -1)
            G = np.stack([np.concatenate([ringp, ringp[:1]]), np.concatenate([inner, inner[:1]])], 0)
            reft = np.zeros_like(G); reft[..., 2] = zsgn
            UVt = np.stack([0.5 + G[..., 0] / (2 * rmax), 0.5 + G[..., 1] / (2 * rmax)], -1)
            rings.append(surf(G, UVt, reft))
    if r_in is not None:
        ri = r_in * (1 + (r1 / r0 - 1) * S)
        zi = np.where(S == 0, end0, np.where(S == 1, L + end1, S * L))
        Pi = np.stack([ri * np.sin(A), ri * np.cos(A), zi], -1)
        refi = -ref
        bark.append(fix_seam(surf(Pi.transpose(1, 0, 2), UV.transpose(1, 0, 2), refi.transpose(1, 0, 2)), nl, seg))
    return concat(bark), concat(rings)


def add_log(x, z, bearing, L, r, seed, sink=0.45, r_end=None, pitch=0.0, collide="mesh", y=None):
    bark, rings = log_mesh(L, r, r_end or r * 0.84, seed)
    gy = y if y is not None else min(GROUND_Y(x, z), GROUND_Y(x + math.sin(math.radians(bearing)) * L,
                                                            z + math.cos(math.radians(bearing)) * L))
    for m in (bark, rings):
        m.rotate(x=-pitch).rotate(y=bearing).move(x, gy + r - sink, z)
        tint_wood(m, seed, gy, 0.5)
    s.add(bark, M_BARK, collide=collide, shadows=True)
    s.add(rings, M_RINGS, collide=collide, shadows=False)
    mid = (x + math.sin(math.radians(bearing)) * L / 2, z + math.cos(math.radians(bearing)) * L / 2)
    SOLIDS.append((mid[0], mid[1], L / 2 + 1.5))
    return gy


# =====================================================================================================
# Plinth Helpers (level stone collars for pads & stations)
# =====================================================================================================
def add_plinth_pad(x, z, speed, radius=1.55, y_base=None):
    gy = y_base if y_base is not None else ground_max(x, z, radius + 0.8)
    top = gy + 0.24
    plinth = mf.cylinder(radius + 0.65, 1.5, 16, r_top=radius + 0.40).move(x, top - 1.5, z)
    s.add(plinth, M_MONO, collide="mesh", shadows=True)
    s.jump_pad((x, top + 0.02, z), normal=(0, 1, 0), speed=speed, radius=radius, mat=M_LIME)
    excl(x, z, radius + 2.4)
    SOLIDS.append((x, z, radius + 1.5))
    return top


def add_plinth_station(x, z, radius=1.15, y_base=None):
    gy = y_base if y_base is not None else ground_max(x, z, radius + 0.8)
    top = gy + 0.24
    plinth = mf.cylinder(radius + 0.60, 1.5, 16, r_top=radius + 0.35).move(x, top - 1.5, z)
    s.add(plinth, M_MONO, collide="mesh", shadows=True)
    s.health_station((x, top + 0.02, z), radius=radius, mat=M_LIME)
    excl(x, z, radius + 2.4)
    SOLIDS.append((x, z, radius + 1.5))
    return top


# =====================================================================================================
# 1) THE ELDER (Hero, centre (0, 0)): r=23.5, h=50.0, r_in=15.0
# =====================================================================================================
ELDER_GAPS = [(328, 36), (58, 18), (148, 36), (238, 18)]
ELDER_RI = 15.0
elder = Stump(23.5, 50.0, 101, jag=7.5, nspk=7, flare=0.28, nlobe=7, taper=0.14, r_in=ELDER_RI,
              gaps=ELDER_GAPS, y0=-4.5)
eb, _ = elder.build()
tint_wood(eb, 101, 0.0, 0.65)
# The fossil shell contains beds of ochre, charcoal and pale silicate.
ey = eb.P[:,1]
phase = ey + 2.6*np.sin(eb.P[:,2]*.12) + 1.4*np.sin(eb.P[:,0]*.22)
bands = np.interp(phase % 13, [0,1,2.6,4.1,5.7,9,12,13],[.78,.72,.85,1.18,1.04,.91,.97,.78])
eb.C[:,:3] *= bands[:,None]
s.add(eb, M_BARK, collide="mesh", shadows=True)
from mapforge.raycast import BVH
shell_bvh = BVH(eb.P[eb.I])
for sector,(lo,hi,_) in enumerate(elder.sectors()):
    angles=np.linspace(lo+.02,hi-.02,25)
    normals=np.c_[np.sin(angles),np.zeros(len(angles)),np.cos(angles)]
    for level,material,width in [(13.6,M_BRONZE,.55),(14.6,M_GILT,.32),(31.6,M_BRONZE,.48),(32.38,M_GILT,.24)]:
        height=level+1.8*np.sin(angles*2+sector*.4)
        origins=normals*36
        origins[:,1]=height
        depth,_ids,*_=shell_bvh.intersect(origins,-normals,28)
        profile=origins[depth>=0]-normals[depth>=0]*depth[depth>=0,None]
        if len(profile)>2:
            band=mf.tube(profile,width,5)
            s.add(band,material,collide="mesh")
# The longitudinal split exposes a lighter siliceous interior.
s.add(elder.split, M_MONO, collide="mesh", shadows=True)
# Exposed buttress roots taper from the fossil shell into the valley floor.
for idx,bearing in enumerate((8,29,86,112,184,207,269,289)):
    a=math.radians(bearing);axis=np.array([math.sin(a),math.cos(a)])
    side=np.array([axis[1],-axis[0]])
    sections=[]
    for r,width,high,twist in [(20,2.8,14,0),(24.5,3.3,10,0),(28.5,3,5.7,.4),
                                (33.0,2.1,2.9,1.3),(37+idx%3,1.0,.5,2.2)]:
        mid=axis*r + side*twist*(1 if idx%2 else -1)
        base=GROUND_Y(*mid)
        section=[]
        for lateral,h in [(-1,-1.6),(-.66,.34*high),(-.14,high),(.38,.77*high),(1,-1.6)]:
            x,z=mid+side*(width*lateral)
            section.append((x,base+h,z))
        sections.append(section)
    grid=np.array(sections)
    uv=np.stack([grid[:,:,0]*side[0]+grid[:,:,2]*side[1],grid[:,:,1]],axis=-1)
    ref=np.zeros_like(grid);ref[:,:,1]=1
    root=surf(grid,uv,ref)
    root.gradient(bottom=(.62,.72,.52),top=(1,.94,.80))
    s.add(root,M_BARK,collide="mesh")
    mid=axis*30; SOLIDS.append((*mid,7.0))
excl(0, 0, 32.0); SOLIDS.append((0, 0, 32.0))


def ring_slab(r0, r1, b0, b1, y, t=0.7, n=8):
    bb = np.radians(np.linspace(b0, b1, n + 1))
    outer = np.stack([r1 * np.sin(bb), np.full_like(bb, y), r1 * np.cos(bb)], -1)
    inner = np.stack([r0 * np.sin(bb), np.full_like(bb, y), r0 * np.cos(bb)], -1)
    poly = np.concatenate([inner, outer[::-1]])[:, [0, 2]]
    m = mf.prism([tuple(p) for p in poly], t, y0=y - t)
    m.box_uv()
    return m


def parapet(r, b0, b1, y, h=0.95, t=0.45, n=5):
    bb = np.radians(np.linspace(b0, b1, n + 1))
    parts = []
    for i in range(n):
        p0 = (r * math.sin(bb[i]), r * math.cos(bb[i]))
        p1 = (r * math.sin(bb[i + 1]), r * math.cos(bb[i + 1]))
        L = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
        mid = ((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2)
        yaw = math.degrees(math.atan2(p1[0] - p0[0], p1[1] - p0[1]))
        parts.append(mf.box(t, h * (0.94 + 0.12 * RNG.random()), L + 0.06).rotate(y=yaw).move(mid[0], y, mid[1]))
    return parts


ELDER_BALCONIES = [
    (354, 404, 11.5), (174, 224, 11.5),
    (74, 124, 23.0), (254, 304, 23.0),
    (360, 404, 33.5), (180, 224, 33.5),
]
for (b0, b1, y) in ELDER_BALCONIES:
    s.add(ring_slab(ELDER_RI - 3.6, ELDER_RI + 0.7, b0, b1, y, 0.75, 8), M_LIME, collide="mesh", shadows=True)
    for pp in parapet(ELDER_RI - 3.4, b0 + 3, b1 - 3, y, 0.95, 0.45, 5):
        s.add(pp, M_LIME, collide="box", shadows=True)
    for bc in np.linspace(b0 + 8, b1 - 8, 3):
        rb = math.radians(bc)
        s.add(mf.box(1.0, 2.2, 3.0).move(0, -2.2, 0).rotate(y=bc).move(
            (ELDER_RI - 1.1) * math.sin(rb), y - 0.75, (ELDER_RI - 1.1) * math.cos(rb)), M_LIME, collide="box")

BR_Y = 45.0
bdir = np.array([math.sin(math.radians(105)), 0, math.cos(math.radians(105))])
perp = np.array([bdir[2], 0, -bdir[0]])
pA = bdir * (ELDER_RI + 2.8); pB = -bdir * (ELDER_RI + 2.8)
s.add(mf.beam((pA[0], BR_Y - 0.5, pA[2]), (pB[0], BR_Y - 0.5, pB[2]), 3.4, 1.0, bevel=0.07), M_LIME, collide="box")
s.route(tuple(pA*.65+[0,BR_Y+.04,0]),tuple(pB*.65+[0,BR_Y+.04,0]),width=2.4)
for sgn in (1, -1):
    c = bdir * sgn * (ELDER_RI + 0.6)
    s.add(mf.box(4.8, 2.6, 4.8).rotate(y=105).move(c[0], BR_Y - 2.2, c[2]), M_LIME, collide="box")
    c2 = bdir * sgn * 5.2
    for side in (1, -1):
        k = c2 + perp * side * 1.55
        s.add(mf.box(0.35, 0.35, 5.5).rotate(y=105).move(k[0], BR_Y, k[2]), M_LIME, collide="box")

gong_ring = mf.torus(4.0, 0.36, 32, 8).rotate(x=90).rotate(y=195).move(0, BR_Y - 7.5, 0)
s.add(gong_ring, M_BRONZE, collide="mesh", shadows=True, hung=True)
gong_disc = mf.cylinder(3.1, 0.24, 22).rotate(x=90).rotate(y=195).move(0, BR_Y - 7.5, 0)
s.add(gong_disc, M_BRONZE, collide="mesh", shadows=True, hung=True)
for sgn in (1, -1):
    c = bdir * sgn * 2.5
    s.add(mf.beam((c[0], BR_Y - 0.9, c[2]), (c[0] * 1.15, BR_Y - 4.2, c[2] * 1.15), 0.20, 0.20),
          M_BRONZE, collide="box", shadows=False, hung=True)

# Exterior crack lintels seated deeply into the 7 m-thick bark wall (r_mid = 18.2, depth 2.8) so 0 corners float!
for (bc, w), ys in zip(ELDER_GAPS, [(15.0, 32.0), (8.0, 22.0, 35.0), (15.0, 32.0), (8.0, 22.0, 35.0)]):
    feet_by_side={}
    for yl in ys:
        rb = math.radians(bc)
        rr_out = float(elder.R(np.array([rb]), np.array([yl]))[0])
        rr = 0.5 * (ELDER_RI + rr_out)
        span = 2.0 * rr * math.tan(math.radians(w) / 2) + 6.5
        # Carved shoulder stones receive both beam ends inside the bark.
        for side_sign in (-1,1):
            arm = side_sign*(span*.5-.78)
            x = rr*math.sin(rb)+arm*math.cos(rb)
            z = rr*math.cos(rb)-arm*math.sin(rb)
            lower=feet_by_side.get(side_sign, (x,GROUND_Y(x,z)-.4,z))
            upper=(x,yl-1.50,z)
            # One continuous stone jamb tracks the stump taper between levels.
            s.add(mf.beam(lower,upper,1.50,1.65),M_MONO,collide="box")
            feet_by_side[side_sign]=(x,yl+.9,z)
            s.add(mf.box(1.75,1.80,3.15).rotate(y=bc).move(x,yl-1.62,z),
                  M_MONO,collide="box")
        s.add(mf.box(span, 1.15, 2.6).move(0, yl, 0).rotate(y=bc).move(
            rr * math.sin(rb), 0, rr * math.cos(rb)), M_LIME, collide="box")
        if bc == 238 and yl == 8.0:
            # The score plate hangs from the low west lintel above the foot portal.
            p = s.group(((rr + 1.62) * math.sin(rb), yl + .35, (rr + 1.62) * math.cos(rb)), yaw=bc)
            s.scoreboard(p.point((0, 0, 0)), p.yaw(), 8.5, height=2.5,
                         mat=M_BRONZE, trim="#ffd383")

for sgn, bdeg in ((1, 58), (-1, 238)):
    b = math.radians(bdeg)
    px, pz = 10.6 * math.sin(b), 10.6 * math.cos(b)
    pier = mf.cylinder(2.6, 3.4, 20).move(px, 0.95 - 3.4, pz)
    s.add(pier, M_MONO, collide="mesh", shadows=True)
    add_plinth_pad(px, pz, speed=35.0, radius=1.55, y_base=0.95)

for k in range(-3, 4):
    p = np.array([math.sin(math.radians(58)), math.cos(math.radians(58))]) * k * 2.5
    rk = mf.cylinder(1.35, 2.2, 9, r_top=1.15).rotate(y=k * 37).move(p[0], -2.45, p[1])
    s.add(rk, M_ROCK, collide="mesh", shadows=False)


# =====================================================================================================
# 2) OPEN TEAM COURTS: raised terraces, staggered side screens and an open arch
# =====================================================================================================
DECKS = {1: (-210.0, -83.0, 70.0), 2: (210.0, 83.0, 250.0)}
for team, (dx, dz, face) in DECKS.items():
    sg = 1 if team == 1 else -1
    gy = GROUND_Y(dx, dz)
    pave = mf.box(24.0, 1.4, 28.0, bevel=0.06).move(dx, gy - 1.34, dz)
    pave.C[:, :3] *= np.array([0.84, 0.82, 0.78], dtype=pave.C.dtype)
    s.add(pave, M_LIME, collide="box", shadows=False)

    dial_floor(s,dx,gy+.09,dz,M_BRONZE,M_GILT)
    # Each pavilion opens upward. Its tall rear stele and staggered side cheeks
    # intercept ridge sightlines. The two doglegs lead straight to open terrain.
    for wall_x, width, height, depth, wall_z in [
        (-8.6,1.4,4.4,8.4,0),(-2.25,13.8,3.45 if team==1 else 1.22,1.2,-9.6),
        (-2.25,13.8,1.22,1.2,9.6),(10,1.3,2.7,13,-13.4),(10,1.3,2.7,13,13.4),
        (9.8,1.6,1.30,16.5,0)]:
        wall = mf.box(width,height,depth,bevel=.08).move(dx+sg*wall_x,gy-.1,dz+wall_z)
        s.add(wall,M_SLATE,collide="box")
        cap = mf.box(width+.18,.22,depth+.18,bevel=.05).move(dx+sg*wall_x,gy+height-.21,dz+wall_z)
        s.add(cap,M_GILT,collide="box")
    s.scoreboard((dx + sg * 9.08, gy + 1.68, dz + 11.25 * sg), -sg * 90,
                 6, height=1.6, mat=M_BRONZE, trim="#ffd383")
    for sz in (-1, 1):
        s.route((dx+sg*6.65,gy+.06,dz+sz*6),(dx+sg*6.65,gy+.06,dz+sz*13.5),width=3.4)

    # The backs and fronts carry different readings of the same bronze solar calendar.
    for wall_x,side in [(-8.6,1)]:
        surface = dx+sg*(wall_x+side*(.72 if side==1 else .82))
        backing=mf.cylinder(2.83,.40,32).rotate(z=-sg*90)
        s.add(backing.move(surface-sg*.49,gy+3.26,dz),M_SLATE,collide="mesh")
        for k,(radius,wire,mat) in enumerate([(2.75,.19,M_GILT),(2.23,.10,M_BRONZE),(1.14,.13,M_GILT)]):
            dial=mf.torus(radius,wire,30,5).rotate(z=90).move(surface,gy+3.26,dz)
            s.add(dial,mat,collide="mesh")
        for j in range(12):
            theta=j*TAU/12
            y=gy+3.26+1.70*math.cos(theta)
            z=dz+1.70*math.sin(theta)
            gem=mf.icosphere(.18,0).scale(.75,1.6,1).rotate(x=math.degrees(theta)).move(surface-sg*.075,y,z)
            s.add(gem,M_GILT,collide="mesh")
        disk=mf.cylinder(.77,.18,20).rotate(z=90).move(surface,gy+3.26,dz)
        s.add(disk,M_BRONZE,collide="mesh")
        boss=mf.icosphere(.37,1).scale(.58,1,1).move(surface+sg*.18,gy+3.26,dz)
        s.add(boss,M_GILT,collide="mesh")
    # Two autumn crowns bracket the calendar from the supply terrace.
    for j,offset in enumerate((-7.6,7.9)):
        x,z=dx-sg*10.8,dz+offset
        bed=mf.lathe([(1.26,-.1),(1.47,.16),(1.42,.64),(1.51,.76),(1.18,.82)],10,cap_ends=True)
        s.add(bed.move(x,gy+.08,z),M_SLATE,collide="mesh")
        trunk,crown=maple(5.9+j*.75,219+team*4+j,(1,.72+.2*j,.37))
        for treepart,material,collision in [(trunk,M_ASPEN,"mesh"),(crown,M_LEAF,None)]:
            s.add(treepart.rotate(y=31+100*j).move(x,gy+.83,z),material,collide=collision)
    # Bronze-ribbed arch above the inboard sill. The openings at its flanks
    # are the exits, and the window over the sill frames the living crown.
    for offset in (-.69,.69):
        # The semicircle runs from +X to -X before rotation into the YZ plane.
        # Build the actual rib in world space to keep its feet on the sill.
        theta=np.linspace(0,math.pi,33)
        path=np.c_[np.full(33,dx+sg*9.8+offset),gy+1.20+5.9*np.sin(theta),dz+5.9*np.cos(theta)]
        s.add(mf.tube(path,.24,5),M_GILT,collide="mesh")
    for j in range(15):
        a=math.pi*j/15+.012
        b=math.pi*(j+1)/15-.012
        section=[(dy, zz) for r,t in [(5.96,a),(6.72,a),(6.72,b),(5.96,b)]
                 for dy,zz in [(1.17+r*math.sin(t),r*math.cos(t))]]
        m=mf.extrude_xy([(z,y) for y,z in section],1.36).rotate(y=90).move(dx+sg*9.8,gy,dz)
        s.add(m,M_SLATE if j%3==0 else M_LIME,collide="mesh")
    for flank in (-1,1):
        # Paired steles outside the passages. Their crown frames the distant amber tree.
        cx,cz=dx+sg*11.1,dz+flank*12.0
        h=6.1 if flank==sg else 5.2
        tower=mf.lathe([(1.22,-.18),(1.24,.46),(.86,.72),(.60,h-1.1),
                        (.87,h-.78),(.60,h-.45),(.39,h)],8,cap_ends=True).move(cx,gy,cz)
        s.add(tower,M_SLATE,collide="mesh")
        s.add(mf.torus(1.60,.16,24,5).rotate(z=90).move(cx,gy+h+1.45,cz),M_GILT,collide="mesh")
        finial=mf.lathe([(.3,0),(.46,.90),(.18,1.55),(.01,2.0)],6,cap_ends=True)
        s.add(finial.move(cx,gy+h-.15,cz),M_LANTERN,collide="mesh")

    # Flanking guard stumps
    add_stump(dx + sg * 13.5, dz + 19.5 * sg, 4.5, 6.1, 600 + team, jag=2.2, nspk=3, track=False)
    add_stump(dx + sg * 13.5, dz - 19.5 * sg, 4.7, 6.4, 610 + team, jag=2.2, nspk=3, track=False)

    # The launch pad sits on the outer wing of the open court.
    pad_x, pad_z = dx + sg * 1.5, dz + sg * 15.2
    add_plinth_pad(pad_x, pad_z, speed=32.0, radius=1.55, y_base=gy + 0.06)

    for k in range(8):
        px = dx - sg * (2.2 + 2.4 * (k // 4))
        pz = dz + (-3.75 + 2.5 * (k % 4))
        heading = face
        s.team_spawn(team,(px,gy+.08,pz),yaw=heading)

    s.loot((dx + sg * 4.0, gy + 0.08, dz + 5.5))
    s.loot((dx + sg * 4.0, gy + 0.08, dz - 5.5))
    excl(dx, dz, 24.0)
    corridor((dx, dz), (dx + sg * 16.0, dz + 10.0), 5.0)
    corridor((dx, dz), (dx + sg * 16.0, dz - 10.0), 5.0)
    SOLIDS.append((dx, dz, 24.0))


# =====================================================================================================
# 3) THE TWINS (NW, TA=(-122, 114), TB=(-94, 88))
# =====================================================================================================
TA = (-122.0, 114.0); TB = (-94.0, 88.0)
b_AB = math.degrees(math.atan2(TB[0] - TA[0], TB[1] - TA[1])) % 360
twinA, gA = add_stump(TA[0], TA[1], 9.5, 27.5, 202, jag=5.0, nspk=9, flare=0.42,
                      calm=[(b_AB - 25, b_AB + 25), (235, 295)])
twinB, gB = add_stump(TB[0], TB[1], 7.2, 18.0, 203, jag=3.5, nspk=7, flare=0.45,
                      calm=[((b_AB + 180) - 30, (b_AB + 180) + 30)])

yb = gB + 18.0
dir_AB = np.array([math.sin(math.radians(b_AB)), math.cos(math.radians(b_AB))])
rA_at_yb = float(twinA.R(np.array([math.radians(b_AB)]), np.array([yb - gA]))[0])
pa = np.array([TA[0], TA[1]]) + dir_AB * (rA_at_yb - 0.5)
pb = np.array([TB[0], TB[1]]) - dir_AB * 5.2
L_ab = float(np.linalg.norm(pb - pa))
mid_tw = (pa + pb) / 2
s.add(mf.box(4.4, 1.0, L_ab, bevel=0.06).move(0, -1.0, 0).rotate(y=b_AB).move(mid_tw[0], yb, mid_tw[1]),
      M_LIME, collide="box", shadows=True)
for side in (1, -1):
    off = np.array([math.cos(math.radians(b_AB)), -math.sin(math.radians(b_AB))]) * side * 1.98
    s.add(mf.box(0.38, 0.9, L_ab - 0.4).rotate(y=b_AB).move(mid_tw[0] + off[0], yb, mid_tw[1] + off[1]),
          M_LIME, collide="box", shadows=True)
for k in (0.0, 1.0):
    p = pa + (pb - pa) * k
    s.add(mf.box(4.8, 2.4, 2.2).rotate(y=b_AB).move(p[0], yb - 2.44, p[1]), M_LIME, collide="box")
for k in (0.33, 0.66):
    p = pa + (pb - pa) * k
    s.add(mf.box(4.6, 0.25, 0.5).rotate(y=b_AB).move(p[0], yb - 0.62, p[1]), M_BRONZE, collide="box", shadows=False)
# Route tests the open clear bridge span strictly outside Twin A and Twin B crowns
rb_a = np.array([TA[0], TA[1]]) + dir_AB * (rA_at_yb + 1.8)
rb_b = np.array([TB[0], TB[1]]) - dir_AB * (twinB.r + 1.2)
s.route((float(rb_a[0]), yb + 0.05, float(rb_a[1])), (float(rb_b[0]), yb + 0.05, float(rb_b[1])), width=2.4)


def helical_ramp(st, cx, cz, gy, b_start, turns, y0, y1, width=2.8, n=None):
    n = n or int(abs(turns) * 32)
    bs = np.radians(b_start + 360 * turns * np.linspace(0, 1, n + 1))
    ys = y0 + (y1 - y0) * np.linspace(0, 1, n + 1)
    # A level landing spans the bridge width at the helix junction.
    dif = ys - yb
    ys = yb - 0.03 + np.sign(dif) * np.maximum(0, np.abs(dif)-1.8) * np.where(dif>=0,
        (y1-yb)/(y1-yb-1.8), (yb-y0)/(yb-y0-1.8))
    rin = st.R(bs, ys - gy) - 0.35
    rout = rin + width
    inner = np.stack([cx + rin * np.sin(bs), ys, cz + rin * np.cos(bs)], -1)
    outer = np.stack([cx + rout * np.sin(bs), ys, cz + rout * np.cos(bs)], -1)
    lo_i = inner.copy(); lo_i[:, 1] -= 0.75
    lo_o = outer.copy(); lo_o[:, 1] -= 0.95
    G = np.stack([inner, outer, lo_o, lo_i], 0)
    nrm = np.zeros_like(G)
    out = np.stack([np.sin(bs), np.zeros_like(bs), np.cos(bs)], -1)
    nrm[0, :, 1] = 1; nrm[1, :] = out; nrm[2, :, 1] = -1; nrm[3, :] = -out
    parts = []
    for k in range(3):
        Gk = G[k:k + 2]
        R_ = np.zeros_like(Gk)
        if k == 0:
            R_[..., 1] = 1
        elif k == 2:
            R_[..., 1] = -1
        else:
            R_ = np.stack([nrm[1], nrm[1]], 0)
        sl = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(inner, axis=0), axis=1))])
        UVk = np.stack([np.stack([sl, sl], 0), np.stack([np.zeros_like(sl), np.full_like(sl, width)], 0)], -1)
        parts.append(surf(Gk, UVk, R_))
    ramp = concat(parts)
    lips = []
    for i in range(0, n, 2):
        p0, p1 = outer[i], outer[min(i + 2, n)]
        lips.append(mf.beam((p0[0], p0[1] + 0.45, p0[2]), (p1[0], p1[1] + 0.45, p1[2]), 0.42, 0.9))
    return ramp, lips


# Bring the middle turn level with the bridge and open its rail at the landing.
twin_start = b_AB - 396 * (yb - gA - 0.4) / 27.1
rampA, lipsA = helical_ramp(twinA, TA[0], TA[1], gA, twin_start, 1.1, gA + 0.4, gA + 27.5, 2.8)
s.add(rampA, M_LIME, collide="mesh", shadows=True)
for lp in lipsA:
    if abs(lp.center()[1] - yb) < 2.4:
        continue
    s.add(lp, M_LIME, collide="box", shadows=True)

ca = gA + twinA.h - 0.15
for k in range(4):
    a = math.radians(45 + 90 * k)
    s.add(mf.box(0.9, 3.6, 0.9).rotate(y=45 + 90 * k).move(
        TA[0] + 3.2 * math.sin(a), ca - 0.3, TA[1] + 3.2 * math.cos(a)), M_MONO, collide="box")
s.add(mf.lathe([(1.2, 0), (1.5, 0.5), (1.6, 0.9), (1.35, 0.95), (1.2, 0.6)], 18).move(TA[0], ca - 0.2, TA[1]),
      M_BRONZE, collide="mesh", shadows=False)

for yb_band in (9.0, 16.5):
    bbs = np.linspace(0, TAU, 56)
    rr_band = twinA.R(bbs, np.full_like(bbs, yb_band)) + 0.04
    path_b = np.stack([TA[0] + rr_band * np.sin(bbs), np.full_like(bbs, gA + yb_band), TA[1] + rr_band * np.cos(bbs)], -1)
    s.add(mf.sweep([(-0.14, -0.28), (0.18, -0.24), (0.18, 0.24), (-0.14, 0.28)], path_b, True, True),
          M_BRONZE, collide="mesh", shadows=False)
excl(TA[0], TA[1], 18.0); excl(TB[0], TB[1], 14.0)


# =====================================================================================================
# 4) THE FALLEN (SE, twin of Twins): closed grounded root plate + fused trunk + sunlit 3-bay gallery
# =====================================================================================================
gF = GROUND_Y(*FP)
plate = Stump(11.0, 5.2, 404, jag=2.0, nspk=7, flare=0.0, nlobe=3, taper=0.0, y0=0.0)
pb_, pr_ = plate.build(cap_bottom=True)        # CLOSED back face (no magenta back-face!)
for m in (pb_, pr_):
    m.move(0, -1.8, 0).rotate(x=90).rotate(y=f_bear + 180).move(FP[0], gF + 6.4, FP[1])
    tint_wood(m, 404, gF, 0.45, split_tint=(m is pr_))
s.add(pb_, M_BARK, collide="mesh", shadows=True)
s.add(pr_, M_RINGS, collide="mesh", shadows=False)

for bk in range(7):
    off_s = -8.5 + bk * 2.8
    bx = FP[0] + fside[0] * off_s - fdir[0] * RNG.uniform(0.5, 2.2)
    bz = FP[1] + fside[1] * off_s - fdir[1] * RNG.uniform(0.5, 2.2)
    s.add(mf.rock(RNG.uniform(2.4, 3.8), seed=450 + bk, flatness=0.55, detail=1).move(
        bx, GROUND_Y(bx, bz) - 0.75, bz), M_ROCK, collide="mesh", shadows=True)

rng_r = np.random.default_rng(405)
fdir3 = np.array([fdir[0], 0.0, fdir[1]])
fside3 = np.array([fside[0], 0.0, fside[1]])
for k in range(12):
    a = -0.95 + 1.90 * (k / 11.0) + rng_r.uniform(-0.08, 0.08)
    r_anchor = rng_r.uniform(3.2, 5.8)
    p0 = np.array([FP[0] - fdir[0] * 1.2, gF + 6.4 + r_anchor * math.cos(a), FP[1] - fdir[1] * 1.2]) + fside3 * (r_anchor * math.sin(a))
    out = -fdir3 * rng_r.uniform(4.5, 8.0) + fside3 * (math.sin(a) * rng_r.uniform(2.5, 5.5))
    p1 = p0 + out * 0.55 + np.array([0.0, rng_r.uniform(-1.0, 1.5), 0.0])
    p2 = p0 + out
    p2[1] = GROUND_Y(p2[0], p2[2]) - 1.5
    path_ = mf.catmull_rom([p0, p1, p2], 4)
    r0_ = rng_r.uniform(0.8, 1.35)
    root = mf.sweep(mf.circle_profile(1.0, 7), path_, scale=np.linspace(r0_, r0_ * 0.25, len(path_)))
    root.UV[:] = root.UV * np.array([2.0, 1.0])
    tint_wood(root, 405 + k, gF, 0.5)
    s.add(root, M_BARK, collide="mesh", shadows=True)

# Trunk 1: overlaps root plate core, slopes DOWNWARD (-13.5 deg) cleanly into ground!
t1_start = np.array(FP) - fdir * 1.5
l1b, l1r = log_mesh(25.5, 4.4, 3.9, 406, jag0=0.3, jag1=1.2)
for m in (l1b, l1r):
    m.rotate(x=13.5).rotate(y=f_bear).move(t1_start[0], gF + 5.6, t1_start[1])
    tint_wood(m, 406, gF, 0.5)
s.add(l1b, M_BARK, collide="mesh", shadows=True)
s.add(l1r, M_RINGS, collide="mesh", shadows=False)

brk_anchor = np.array(FP) + fdir * 20.5
g_brk_end = GROUND_Y(*(np.array(FP) + fdir * 28.0))
t1_top_y = gF + 5.6 - 22.0 * math.sin(math.radians(13.5)) + 3.8
ramp_h_t1 = max(2.0, t1_top_y - g_brk_end + 0.4)
s.add(mf.wedge(3.6, ramp_h_t1, 8.0).move(0, 0, -4.0).rotate(y=f_bear + 180).move(
    brk_anchor[0], t1_top_y - ramp_h_t1, brk_anchor[1]), M_MONO, collide="mesh", shadows=True)

# Sunlit 3-segment Breached Log-Gallery (r_in=3.75 at +2.05 -> 6.2 m clear floor width, 0 clip!)
tun_floor_y = 2.25
seg_specs = [(0.0, 8.2, 4.65, 4.40), (11.5, 8.2, 4.40, 4.20), (23.0, 8.2, 4.20, 4.00)]
for si, (s_off, s_len, r0s, r1s) in enumerate(seg_specs):
    sb_pt = TUN0 + fdir * s_off
    lb, lr = log_mesh(s_len, r0s, r1s, 407 + si, r_in=3.75, jag0=0.7, jag1=0.7)
    for m in (lb, lr):
        m.rotate(y=f_bear).move(sb_pt[0], tun_floor_y + 2.05, sb_pt[1])
        tint_wood(m, 407 + si, tun_floor_y, 0.45)
    s.add(lb, M_BARK, collide="mesh", shadows=True)
    s.add(lr, M_RINGS, collide="mesh", shadows=False)
    rm = mf.torus(r0s + 0.14, 0.25, 28, 6).rotate(x=90).move(0, 0, s_len * 0.5).rotate(y=f_bear).move(
        sb_pt[0], tun_floor_y + 2.05, sb_pt[1])
    s.add(rm, M_BRONZE, collide="mesh", shadows=False)

gal_mid = TUN0 + fdir * 15.6
s.add(mf.box(4.2, 0.9, 34.0, bevel=0.05).move(0, -0.9, 0).rotate(y=f_bear).move(gal_mid[0], tun_floor_y, gal_mid[1]),
      M_LIME, collide="box", shadows=False)
for end_off, rot_off in ((-1.3, 0), (32.5, 180)):
    ep = TUN0 + fdir * end_off
    ep_out = TUN0 + fdir * (end_off + (-3.2 if rot_off == 0 else 3.2))
    ge = GROUND_Y(*ep_out)
    rh = max(0.5, tun_floor_y - ge + 0.45)
    s.add(mf.wedge(4.2, rh, 3.2).move(0, 0, -1.6).rotate(y=f_bear + rot_off).move(
        ep[0], tun_floor_y - rh, ep[1]), M_MONO, collide="mesh", shadows=False)

breach_pt = TUN0 + fdir * 10.0
s.add(mf.box(3.4, 0.9, 8.0).move(0, -0.9, 4.0).rotate(y=f_bear - 90).move(
    breach_pt[0], tun_floor_y, breach_pt[1]), M_LIME, collide="box", shadows=False)

# Over-gallery upper canopy boardwalk deck (adds crisp high/low play over the Fallen gallery!)
gal_top_y = tun_floor_y + 7.2
s.add(mf.box(5.8, 0.65, 29.0).rotate(y=f_bear).move(gal_mid[0], gal_top_y - 0.65, gal_mid[1]),
      M_LIME, collide="box", shadows=True)
for along in (-13.8, 0.0, 13.8):
    for sd in (-2.4, 2.4):
        px_g = gal_mid[0] + fdir[0] * along + fside[0] * sd
        pz_g = gal_mid[1] + fdir[1] * along + fside[1] * sd
        yg_g = ground_min(px_g, pz_g, 0.8) - 0.7
        s.add(mf.box(1.1, gal_top_y - yg_g + 0.1, 1.1).rotate(y=f_bear).move(px_g, yg_g, pz_g),
              M_MONO, collide="box", shadows=True)
rmp_g0 = gal_mid + fside * 2.8 + fdir * 8.0
rmp_g1 = rmp_g0 + fside * 10.0
g_rmp = GROUND_Y(rmp_g1[0], rmp_g1[1])
rh_g = max(2.0, gal_top_y - g_rmp + 0.45)
s.add(mf.wedge(4.0, rh_g, 10.0).move(0, 0, -5.0).rotate(y=f_bear - 90).move(
    rmp_g0[0], gal_top_y - rh_g, rmp_g0[1]), M_MONO, collide="mesh", shadows=True)

# Route checks the wide flat gallery floor and the flat north side breach!
s.route((float(TUN0[0] + fdir[0] * 1.0), tun_floor_y + 0.05, float(TUN0[1] + fdir[1] * 1.0)),
        (float(TUN0[0] + fdir[0] * 30.5), tun_floor_y + 0.05, float(TUN0[1] + fdir[1] * 30.5)), width=2.8)
s.route((float(breach_pt[0]), tun_floor_y + 0.05, float(breach_pt[1])),
        (float(breach_pt[0] - fside[0] * 6.5), tun_floor_y + 0.05, float(breach_pt[1] - fside[1] * 6.5)), width=2.6)

excl(FP[0], FP[1], 16.0); excl(*(TUN0 + fdir * 15.0), 15.0); excl(*(TUN0 + fdir * 38.0), 16.0)
corridor(TUN0 - fdir * 4.0, TUN0 + fdir * 44.0, 9.0)
SOLIDS += [(FP[0], FP[1], 15.0), (TUN0[0] + fdir[0] * 16, TUN0[1] + fdir[1] * 16, 18.0)]


# =====================================================================================================
# 5) THE HENGE (NE, HC=(114, 108))
# =====================================================================================================
HC = (114.0, 108.0)
gH = GROUND_Y(*HC)
n_mono = 9
mono_top = {}
for k in range(n_mono):
    a = TAU * k / n_mono + 0.2
    if k == 6:
        continue
    hgt = 8.8 + RNG.uniform(-0.4, 0.6)
    mono = mf.box(3.0, hgt, 1.8, bevel=0.10)
    mono.P[:, 0] *= (1 - 0.12 * np.clip(mono.P[:, 1] / hgt, 0, 1))
    mono.rotate(x=RNG.uniform(-2.0, 2.0), z=RNG.uniform(-2.0, 2.0)).rotate(y=math.degrees(a) + 90)
    x = HC[0] + 16.5 * math.sin(a); z = HC[1] + 16.5 * math.cos(a)
    gy_m = GROUND_Y(x, z)
    mono.move(x, gy_m - 0.55, z)
    mono.gradient((0.72, 0.77, 0.64), (1.03, 1.01, 0.97), gy_m, gy_m + hgt * 0.6)
    s.add(mono, M_MONO, collide="box", shadows=True)
    mono_top[k] = gy_m - 0.55 + hgt

for k in (0, 1, 3, 4, 7):
    a0 = TAU * k / n_mono + 0.2; a1 = TAU * (k + 1) / n_mono + 0.2
    if k + 1 == 6:
        continue
    p0 = np.array([HC[0] + 16.5 * math.sin(a0), HC[1] + 16.5 * math.cos(a0)])
    p1 = np.array([HC[0] + 16.5 * math.sin(a1), HC[1] + 16.5 * math.cos(a1)])
    yl = min(mono_top[k], mono_top[(k + 1) % n_mono]) + 0.05
    s.add(mf.beam((p0[0], yl, p0[1]), (p1[0], yl, p1[1]), 2.0, 1.35, bevel=0.08), M_MONO, collide="box", shadows=True)

af = TAU * 6 / n_mono + 0.2
pf = np.array([HC[0] + 18.5 * math.sin(af), HC[1] + 18.5 * math.cos(af)])
s.add(mf.box(3.0, 1.8, 8.8, bevel=0.10).rotate(y=math.degrees(af) + 20, z=4).move(pf[0], ground_min(*pf, 3.0) - 0.45, pf[1]),
      M_MONO, collide="box", shadows=True)

s.add(mf.cylinder(10.5, 0.7, 32).move(HC[0], gH - 0.55, HC[1]), M_LIME, collide="mesh", shadows=False)
for rr_ in (9.2, 5.6):
    s.add(mf.ring(rr_, rr_ - 0.36, 36).move(HC[0], gH + 0.16, HC[1]), M_BRONZE, collide=None, shadows=False)
s.add(mf.cylinder(1.7, 0.95, 20, r_top=1.35).move(HC[0], gH + 0.14, HC[1]), M_MONO, collide="mesh", shadows=True)
s.add(mf.wedge(.45, 4.8, 2.9).move(0, 0, -1.45).rotate(y=230).move(HC[0], gH + 1.05, HC[1]),
      M_BRONZE, collide="box", shadows=True)
# A tilted meridian hoop crosses the gnomon. Both legs enter its stone pedestal.
meridian=mf.torus(2.45,.19,32,6).rotate(x=72).rotate(y=50).move(HC[0],gH+3.28,HC[1])
s.add(meridian,M_GILT,collide="mesh")
for k in range(5):
    a = TAU * k / 5 + 0.5
    x = HC[0] + 11.4 * math.sin(a); z = HC[1] + 11.4 * math.cos(a)
    st_ = mf.box(2.4, 1.35, 1.15).rotate(y=math.degrees(a) + 90).move(x, GROUND_Y(x, z) - 0.25, z)
    s.add(st_, M_MONO, collide="box", shadows=True)
excl(HC[0], HC[1], 22.0); SOLIDS.append((HC[0], HC[1], 22.0))


# =====================================================================================================
# 6) THE SPIRAL (SW, SC=(-114, -108)): True continuous helical stepped stump
# =====================================================================================================
SC = (-114.0, -108.0)
gS = ground_min(SC[0], SC[1], 17.0)


def build_true_spiral(cx, cz, gy, r_outer=18.0, r_top=5.2, h=14.0, turns=1.6, n_steps=56):
    bark_parts, ring_parts = [], []
    width = 2.9
    th_all = np.linspace(0, TAU * turns, n_steps + 1)
    u_all = th_all / (TAU * turns)
    core_prof = [(r_outer - width + 0.4, -3.5)]
    for u in np.linspace(0, 1, 12):
        rk = (r_outer * (1 - u) + (r_top + 1.4) * u) - width + 0.4
        yk = 0.25 + (h - 0.25) * u
        core_prof.append((max(1.2, rk), yk))
    core_m = mf.lathe(core_prof, 32)
    core_m.P[:, 0] *= (1 + 0.03 * np.sin(np.arctan2(core_m.P[:, 0], core_m.P[:, 2]) * 8)).astype(core_m.P.dtype)
    core_m.recompute_normals(True)
    tint_wood(core_m.move(cx, gy, cz), 505, gy, 0.45)
    bark_parts.append(core_m)

    r_mid = r_outer * (1 - u_all) + (r_top + 1.4) * u_all
    r_in = np.maximum(r_mid - width, 1.0)
    r_out = r_mid + 0.25 * np.sin(th_all * 5 + 0.7)
    y_walk = 0.25 + (h - 0.25) * u_all
    y_bot = np.maximum(-3.0, y_walk - (h / turns + 0.6))

    Pi_top = np.stack([cx + r_in * np.sin(th_all), gy + y_walk, cz + r_in * np.cos(th_all)], -1)
    Po_top = np.stack([cx + r_out * np.sin(th_all), gy + y_walk, cz + r_out * np.cos(th_all)], -1)
    Po_bot = np.stack([cx + (r_out + 0.35) * np.sin(th_all), gy + y_bot, cz + (r_out + 0.35) * np.cos(th_all)], -1)

    G_top = np.stack([Pi_top, Po_top], 0)
    ref_up = np.zeros_like(G_top); ref_up[..., 1] = 1.0
    UV_top = np.stack([0.5 + (G_top[..., 0] - cx) / (2 * r_outer),
                       0.5 + (G_top[..., 2] - cz) / (2 * r_outer)], -1)
    tread = surf(G_top, UV_top, ref_up)
    tint_wood(tread, 506, gy, 0.25)
    ring_parts.append(tread)

    G_side = np.stack([Po_bot, Po_top], 0)
    ref_out = np.stack([np.stack([np.sin(th_all), np.zeros_like(th_all), np.cos(th_all)], -1)] * 2, 0)
    UV_side = np.stack([np.stack([th_all * r_outer * 0.5, th_all * r_outer * 0.5], 0),
                        np.stack([y_bot, y_walk], 0)], -1)
    riser = surf(G_side, UV_side, ref_out)
    tint_wood(riser, 507, gy, 0.55)
    bark_parts.append(riser)

    summit_r = r_top + 1.5
    disc_top = mf.cylinder(summit_r, 1.2, 22).move(cx, gy + h - 1.15, cz)
    disc_top.UV[:] = np.stack([0.5 + (disc_top.P[:, 0] - cx) / (2 * summit_r),
                               0.5 + (disc_top.P[:, 2] - cz) / (2 * summit_r)], -1)
    ring_parts.append(disc_top)

    for k in range(4, n_steps - 2, 8):
        p0 = Po_top[k]; p1 = Po_top[k + 2]
        s.add(mf.beam((p0[0], p0[1] + 0.55, p0[2]), (p1[0], p1[1] + 0.55, p1[2]), 0.45, 1.1),
              M_MONO, collide="box", shadows=True)

    return concat(bark_parts), concat(ring_parts)


sp_bark, sp_rings = build_true_spiral(SC[0], SC[1], gS)
s.add(sp_bark, M_BARK, collide="mesh", shadows=True)
s.add(sp_rings, M_RINGS, collide="mesh", shadows=False)
# Curved copper pipes rise from the Spiral's summit bowl at different pitches.
for i in range(5):
    a = math.radians(20+72*i)
    outx,outz=math.sin(a),math.cos(a)
    h=2.05+(i%3)*1.05
    pipe=mf.sweep(mf.circle_profile(1,7),[(0,0,0),(.20*outx,h*.56,.20*outz),
                   (.62*outx,h*.85,.62*outz),(.83*outx,h,.83*outz)],
                   scale=[.13,.21,.28,.42]).box_uv()
    x,z=SC[0]+.61*outx,SC[1]+.61*outz
    s.add(pipe.move(x,gS+14.35,z),M_GILT,collide="mesh")
s.add(mf.lathe([(1.06,0),(.80,.32),(1.34,.58),(1.53,.85),(1.23,.82),(.97,.56)],16,
               cap_ends=True).move(SC[0],gS+13.93,SC[1]),M_BRONZE,collide="mesh")
excl(SC[0], SC[1], 22.0); SOLIDS.append((SC[0], SC[1], 22.0))


# =====================================================================================================
# 7) INTERMEDIATE 450 m COMPOUNDS: Canopy Sentinels, Toll Shrines, Ring-Reader Elevated Terraces
# =====================================================================================================
# A) CANOPY SENTINELS (N (-28, 128) and S (28, -128)): 4-stump multi-layer catwalk decks!
SENTINEL_OFFS = [(-13, -9, 4.4, 7.5), (13, -11, 4.8, 10.2), (11, 12, 4.2, 7.6), (-14, 11, 5.2, 12.6)]
for sgn, seed0 in ((1, 2100), (-1, 2200)):
    cx, cz = -28.0 * sgn, 128.0 * sgn
    nodes = []
    for k, (ox, oz, sr, sh) in enumerate(SENTINEL_OFFS):
        px, pz = cx + ox * sgn, cz + oz * sgn
        st, gy_s = add_stump(px, pz, sr, sh, seed0 + k, jag=1.6, nspk=3, flare=0.35, calm=[(0, 360)], track=False)
        nodes.append((px, pz, st, gy_s, gy_s + sh - 0.15))
    # Broad elevated canopy platform (21 x 18 m) with corner columns grounded deep in slope + access ramp
    gc = GROUND_Y(cx, cz)
    plat_y = gc + 5.6
    s.add(mf.box(21.0, 0.75, 18.0).move(cx, plat_y - 0.75, cz), M_LIME, collide="box", shadows=True)
    for px_o, pz_o in ((-9.55, -8.05), (9.55, -8.05), (-9.55, 8.05), (9.55, 8.05)):
        yp_g = ground_min(cx + px_o, cz + pz_o, 1.0) - 0.85
        s.add(mf.box(1.5, plat_y - yp_g + 0.1, 1.5).move(cx + px_o, yp_g, cz + pz_o), M_MONO, collide="box", shadows=True)
    # Gentle ramp onto the canopy deck
    ry_e = GROUND_Y(cx + 18.5 * sgn, cz)
    rh_s = max(2.2, plat_y - ry_e + 0.45)
    s.add(mf.wedge(3.8, rh_s, 8.2).move(0, 0, -4.1).rotate(y=270 if sgn > 0 else 90).move(
        cx + 10.5 * sgn, plat_y - rh_s, cz), M_MONO, collide="mesh", shadows=True)
    for i, j in ((0, 1), (1, 2), (2, 3), (0, 2)):
        xa, za, sa, ga, ya = nodes[i]
        xb, zb, sb, gb, yb_ = nodes[j]
        dv = np.array([xb - xa, zb - za]); L = float(np.linalg.norm(dv)); u = dv / L
        p0 = np.array([xa, za]) + u * (sa.r * 0.65)
        p1 = np.array([xb, zb]) - u * (sb.r * 0.65)
        s.add(mf.beam((p0[0], ya - 0.45, p0[1]), (p1[0], yb_ - 0.45, p1[1]), 2.8, 0.9), M_LIME, collide="box", shadows=True)
        # Route tests strictly the unobstructed clear span between stump outer rims!
        r_a = np.array([xa, za]) + u * (sa.r + 0.7)
        r_b = np.array([xb, zb]) - u * (sb.r + 0.7)
        y_ra = ya + (yb_ - ya) * float(np.linalg.norm(r_a - p0)) / max(float(np.linalg.norm(p1 - p0)), 1.0)
        y_rb = ya + (yb_ - ya) * float(np.linalg.norm(r_b - p0)) / max(float(np.linalg.norm(p1 - p0)), 1.0)
        s.route((float(r_a[0]), y_ra + 0.05, float(r_a[1])), (float(r_b[0]), y_rb + 0.05, float(r_b[1])), width=1.8)
    for k in range(3):
        ang = math.radians(40 * k + (0 if sgn > 0 else 180))
        wx, wz = cx + 2.5 * math.sin(ang), cz + 2.5 * math.cos(ang)
        yw_g = ground_min(wx, wz, 2.5) - 0.55
        s.add(mf.box(4.5, 1.75, 0.85).rotate(y=math.degrees(ang)).move(wx, yw_g, wz), M_MONO, collide="box", shadows=True)
    excl(cx, cz, 23.0); SOLIDS.append((cx, cz, 23.0))

# B) WEST & EAST TOLL SHRINES ((-104, -22) and (104, 22))
for sgn, seed0 in ((1, 2300), (-1, 2400)):
    tx, tz = -104.0 * sgn, -22.0 * sgn
    gt = GROUND_Y(tx, tz)
    yaw_t = 18.0 if sgn > 0 else 198.0
    s.add(mf.box(16.0, 0.8, 14.0).rotate(y=yaw_t).move(tx, gt - 0.72, tz), M_LIME, collide="box", shadows=False)
    rad = math.radians(yaw_t)
    fwd = np.array([math.sin(rad), math.cos(rad)])
    rgt = np.array([fwd[1], -fwd[0]])
    for p_off in ((-5.5, -4.6), (5.5, -4.6), (-5.5, 4.6), (5.5, 4.6), (0.0, -4.6), (0.0, 4.6)):
        px = tx + rgt[0] * p_off[0] + fwd[0] * p_off[1]
        pz = tz + rgt[1] * p_off[0] + fwd[1] * p_off[1]
        s.add(mf.box(1.15, 4.6, 1.15).rotate(y=yaw_t).move(px, gt - 0.25, pz), M_MONO, collide="box", shadows=True)
    # Transverse capitals carry the roof to the outer column lines.
    for side in (-1,1):
        for along in (-1,1):
            x=tx+rgt[0]*5.5*side+fwd[0]*4.6*along
            z=tz+rgt[1]*5.5*side+fwd[1]*4.6*along
            s.add(mf.box(2.7,.55,2.3).rotate(y=yaw_t).move(x,gt+3.72,z),M_MONO,collide="box")
    # Walkable roof top at gt + 4.85!
    s.add(mf.box(13.6, 0.7, 11.4).rotate(y=yaw_t).move(tx, gt + 4.15, tz), M_LIME, collide="box", shadows=True)
    s.add(mf.box(5.0, 1.35, 0.8).rotate(y=yaw_t).move(
        tx + fwd[0] * 6.4, gt - 0.2, tz + fwd[1] * 6.4), M_MONO, collide="box", shadows=True)
    s.add(mf.box(3.8, 2.7, 0.9).rotate(y=yaw_t + 35).move(
        tx - rgt[0] * 8.6, gt - 0.25, tz - rgt[1] * 8.6), M_MONO, collide="box", shadows=True)
    sx_s, sz_s = tx + rgt[0] * 12.0 - fwd[0] * 10.0, tz + rgt[1] * 12.0 - fwd[1] * 10.0
    add_stump(sx_s, sz_s, 4.5, 8.2, seed0, jag=2.0, nspk=3, flare=0.35, calm=[(0, 360)], track=False)
    s.add(mf.beam((tx + rgt[0] * 4.5, gt + 4.45, tz + rgt[1] * 4.5), (sx_s, gt + 4.45, sz_s), 2.8, 0.85),
          M_LIME, collide="box", shadows=True)
    # Place health station tucked into the NW/SE bay corner (completely clear of center passage!)
    add_plinth_station(tx - rgt[0] * 2.6 + fwd[0] * 2.4, tz - rgt[1] * 2.6 + fwd[1] * 2.4, y_base=gt + 0.08)
    # Route passes cleanly along the south/east unobstructed aisle!
    s.route((tx - rgt[0] * 6.5 - fwd[0] * 1.4, gt + 0.08, tz - rgt[1] * 6.5 - fwd[1] * 1.4),
            (tx + rgt[0] * 6.5 - fwd[0] * 1.4, gt + 0.08, tz + rgt[1] * 6.5 - fwd[1] * 1.4), width=2.8)
    excl(tx, tz, 18.5); SOLIDS.append((tx, tz, 18.5))

# C) 16 RING-READER ELEVATED TERRACE PAVILIONS + 4 FOREST AQUEDUCT VIADUCTS (~9.5% verticality!)
#    Every column sits flush on the deck corners and sinks deep into ground_min -> 0 floating parts!
TERRACE_SPECS = [
    (-148, 52, 22), (-154, -76, -30), (-58, 166, 65), (-52, -78, -50),
    (-172, 162, 40), (-168, -158, 125), (-82, 54, 15), (-32, 186, 80),
]
for ti, (tx0, tz0, tyaw) in enumerate(TERRACE_SPECS):
    for sgn in (1, -1):
        px, pz = tx0 * sgn, tz0 * sgn
        yw = tyaw if sgn > 0 else (tyaw + 180) % 360
        if is_excluded(px, pz, 13.5) or river_dist(np.array([px]), np.array([pz]))[0] < 15.0:
            continue
        gy_p = GROUND_Y(px, pz)
        deck_y = gy_p + 4.3
        s.add(mf.box(21.0, 0.75, 13.5).rotate(y=yw).move(px, deck_y - 0.75, pz), M_LIME, collide="box", shadows=True)
        rad = math.radians(yw)
        fwd = np.array([math.sin(rad), math.cos(rad)])
        rgt = np.array([fwd[1], -fwd[0]])
        for cxo, czo in ((-9.8, -6.05), (9.8, -6.05), (-9.8, 6.05), (9.8, 6.05)):
            qx = px + rgt[0] * cxo + fwd[0] * czo; qz = pz + rgt[1] * cxo + fwd[1] * czo
            yc_g = ground_min(qx, qz, 1.0) - 0.85
            s.add(mf.box(1.5, deck_y - yc_g + 0.1, 1.5).rotate(y=yw).move(qx, yc_g, qz), M_MONO, collide="box", shadows=True)
        for sd in (-1, 1):
            kx = px + fwd[0] * (sd * 6.2); kz = pz + fwd[1] * (sd * 6.2)
            s.add(mf.box(14.5, 1.15, 0.5).rotate(y=yw).move(kx, deck_y - 0.05, kz), M_SLATE if ti in (2, 5, 7) else M_MONO, collide="box", shadows=True)
        ramp_anchor = np.array([px, pz]) + rgt * 10.4
        rmp_end = ramp_anchor + rgt * 7.2
        g_end = GROUND_Y(rmp_end[0], rmp_end[1])
        rh = max(2.2, deck_y - g_end + 0.55)
        s.add(mf.wedge(3.8, rh, 7.2).move(0, 0, -3.6).rotate(y=yw - 90).move(
            ramp_anchor[0], deck_y - rh, ramp_anchor[1]), M_MONO, collide="mesh", shadows=True)
        wx = px - rgt[0] * 13.0; wz = pz - rgt[1] * 13.0
        yg_w = GROUND_Y(wx, wz) - 0.4
        s.add(mf.box(0.85, 2.0, 9.5).rotate(y=yw + 15).move(wx, yg_w, wz), M_MONO, collide="box", shadows=True)
        excl(px, pz, 14.5); SOLIDS.append((px, pz, 14.5))

# 4 Forest Aqueduct Viaducts (36 x 6.5 m elevated stone decks across mid-outer ridges + ramps at both ends!)
VIADUCT_SPECS = [(-132, -162, 58), (-56, 72, 132)]
for vx0, vz0, vyaw in VIADUCT_SPECS:
    for sgn in (1, -1):
        px, pz = vx0 * sgn, vz0 * sgn
        yw = vyaw if sgn > 0 else (vyaw + 180) % 360
        if is_excluded(px, pz, 20.0) or river_dist(np.array([px]), np.array([pz]))[0] < 16.0:
            continue
        rad=math.radians(yw)
        offsets=np.linspace(-17,17,9)
        deck_terrain=surface_y(px+offsets*math.sin(rad),pz+offsets*math.cos(rad))
        vdeck_y = float(deck_terrain.max()) + 3.9
        s.add(mf.box(6.8, 0.8, 34.0).rotate(y=yw).move(px, vdeck_y - 0.8, pz), M_LIME, collide="box", shadows=True)
        rad = math.radians(yw)
        fwd = np.array([math.sin(rad), math.cos(rad)])
        rgt = np.array([fwd[1], -fwd[0]])
        for_out=np.array([px,pz])+fwd*16.5
        for_in=np.array([px,pz])-fwd*16.5
        s.route((for_in[0],vdeck_y+.04,for_in[1]),(for_out[0],vdeck_y+.04,for_out[1]),width=3.4)
        for zo in (-16.05, -5.5, 5.5, 16.05):
            for xo in (-2.55, 2.55):
                qx = px + rgt[0] * xo + fwd[0] * zo; qz = pz + rgt[1] * xo + fwd[1] * zo
                yv_g = ground_min(qx, qz, 1.0) - 0.85
                s.add(mf.box(1.4, vdeck_y - yv_g + 0.1, 1.4).rotate(y=yw).move(qx, yv_g, qz),
                      M_MONO, collide="box", shadows=True)
        for sd in (-1, 1):
            rmp_a = np.array([px, pz]) + fwd * (sd * 17.0)
            rmp_b = rmp_a + fwd * (sd * 8.0)
            rh_v = max(2.2, vdeck_y - GROUND_Y(rmp_b[0], rmp_b[1]) + 0.55)
            run_v=max(8.0,rh_v*1.45)
            s.add(mf.wedge(4.2, rh_v, run_v).move(0, 0, -run_v/2).rotate(y=yw + (180 if sd > 0 else 0)).move(
                rmp_a[0], vdeck_y - rh_v, rmp_a[1]), M_MONO, collide="mesh", shadows=True)
        excl(px, pz, 22.0); SOLIDS.append((px, pz, 22.0))

# D) 4 MORE HEALTH STATIONS (dry riverbanks!) + 2 FLANK JUMP PADS
for (x, z) in [(-66, 78), (-138, 68)]:
    for sgn in (1, -1):
        add_plinth_station(x * sgn, z * sgn)
for sgn in (1, -1):
    add_plinth_pad(115.0 * sgn, 58.0 * sgn, speed=30.0)


# =====================================================================================================
# 8) RIVER BRIDGES (4 ramped bridges with <= 24 deg approach ramps; 0 abutment step!)
# =====================================================================================================
def river_bridge(cx, cz):
    i = int(np.argmin(np.hypot(RIVER[:, 0] - cx, RIVER[:, 1] - cz)))
    t = RIVER[min(i + 1, len(RIVER) - 1)] - RIVER[max(i - 1, 0)]
    yaw = math.degrees(math.atan2(t[0], t[1])) + 90
    p = RIVER[i]
    fwd = np.array([math.sin(math.radians(yaw)), math.cos(math.radians(yaw))])
    side = np.array([fwd[1], -fwd[0]])
    y = 1.05
    deck_len = 20.0
    s.add(mf.box(4.2, 0.75, deck_len, bevel=0.05).move(0, y - 0.75, 0).rotate(y=yaw).move(p[0], 0, p[1]),
          M_LIME, collide="box", shadows=True)
    for sd in (1, -1):
        off = side * sd * 1.90
        s.add(mf.box(0.4, 0.85, deck_len - 1.0).move(0, y, 0).rotate(y=yaw).move(p[0] + off[0], 0, p[1] + off[1]),
              M_LIME, collide="box", shadows=True)
    for e in (-1, 1):
        ab = p + fwd * e * 9.2
        s.add(mf.box(4.4, 2.4, 2.2).move(0, y - 2.42, 0).rotate(y=yaw).move(ab[0], 0, ab[1]),
              M_LIME, collide="box", shadows=True)
        end_bank = p + fwd * e * 14.0
        gb = GROUND_Y(end_bank[0], end_bank[1])
        ramp_h = max(0.6, y - gb + 0.45)
        ryaw = yaw + 180 if e > 0 else yaw
        anchor = p + fwd * e * 10.0
        w_m = mf.wedge(4.2, ramp_h, 4.0).move(0, 0, -2.0).rotate(y=ryaw).move(anchor[0], y - ramp_h, anchor[1])
        s.add(w_m, M_MONO, collide="mesh", shadows=False)
        excl(end_bank[0], end_bank[1], 5.5)
    p_a = p - fwd * 14.5; p_b = p + fwd * 14.5
    s.route((float(p_a[0]), GROUND_Y(*p_a) + 0.05, float(p_a[1])),
            (float(p_b[0]), GROUND_Y(*p_b) + 0.05, float(p_b[1])), width=3.3)
    corridor(p_a, p_b, 7.0)
    excl(p[0], p[1], 11.0)
    return p


BRIDGES = []
for (bx, bz) in [(-28, 52), (26, 152)]:
    BRIDGES.append(river_bridge(bx, bz))
    BRIDGES.append(river_bridge(-bx, -bz))


# =====================================================================================================
# 9) ASYMMETRIC COVER GROVES, LONG ROOT-WALLS, LOGS, ROCKS & FLAGSTONES (eliminating 75% empty floor!)
# =====================================================================================================
GROVES = [
    (-62, 68, [(0, 0, 5.2, 8.5, 0.0), (11, -5, 3.8, 5.2, 1.4), (-9, 9, 3.4, 4.0, 0.0)]),
    (-156, 86, [(0, 0, 5.6, 9.5, 0.0), (-12, -9, 4.0, 6.2, 1.6), (11, 10, 3.6, 4.8, 0.0)]),
    (-154, -92, [(0, 0, 5.4, 9.0, 0.0), (12, 8, 4.2, 5.8, 1.3), (-10, -10, 3.5, 4.2, 0.0)]),
    (-54, -84, [(0, 0, 4.8, 7.2, 0.0), (-11, 6, 3.8, 4.5, 1.2)]),
    (-142, 34, [(0, 0, 4.4, 6.8, 0.0), (9, -8, 3.6, 4.2, 0.0)]),
    (-48, 18, [(0, 0, 4.2, 6.4, 0.0), (-8, -9, 3.2, 3.6, 1.0)]),
    (12, 178, [(0, 0, 4.6, 7.4, 0.0), (10, -7, 3.4, 4.5, 0.0)]),
    (-74, 168, [(0, 0, 5.0, 8.2, 0.0), (-11, 7, 3.8, 5.2, 1.3)]),
    (-176, 154, [(0, 0, 5.2, 8.6, 0.0), (11, -6, 3.6, 5.0, 0.0)]),
    (168, 148, [(0, 0, 5.0, 8.0, 0.0), (-10, 8, 3.6, 4.6, 1.2)]),
    (-204, 86, [(0, 0, 4.5, 7.0, 0.0), (10, -6, 3.4, 4.5, 0.0)]),
    (-202, -96, [(0, 0, 4.6, 7.2, 0.0), (-10, 6, 3.5, 4.6, 1.1)]),
    (-96, 198, [(0, 0, 4.8, 7.8, 0.0), (11, -6, 3.4, 4.8, 0.0)]),
    (96, 198, [(0, 0, 4.8, 7.8, 0.0), (-11, -6, 3.4, 4.8, 0.0)]),
]
for gi, (gx, gz, members) in enumerate(GROVES):
    for sgn in (1, -1):
        cx, cz = gx * sgn, gz * sgn
        local_st = []
        # Check if first two stumps qualify for a level catwalk bridge -> give matching heights & calm faces!
        can_bridge = False
        b_dir_g = 0.0
        target_top_y = None
        if len(members) >= 2 and members[0][4] == 0 and members[1][4] == 0:
            x0, z0 = cx + members[0][0] * sgn, cz + members[0][1] * sgn
            x1, z1 = cx + members[1][0] * sgn, cz + members[1][1] * sgn
            d01 = math.hypot(x1 - x0, z1 - z0)
            y0_t = ground_min(x0, z0, members[0][2] * 0.9) + members[0][3]
            y1_t = ground_min(x1, z1, members[1][2] * 0.9) + members[1][3]
            if 9.5 < d01 < 22.0 and abs(y0_t - y1_t) < 4.0:
                can_bridge = True
                b_dir_g = math.degrees(math.atan2(x1 - x0, z1 - z0)) % 360
                target_top_y = 0.5 * (y0_t + y1_t)
        for mi, (ox, oz, r, h, tl) in enumerate(members):
            px = cx + ox * sgn; pz = cz + oz * sgn
            if is_excluded(px, pz, r + 2.5) or river_dist(np.array([px]), np.array([pz]))[0] < r + 9.0:
                continue
            gy_pre = ground_min(px, pz, r * 0.9)
            h_eff = h * (1.0 if sgn > 0 else 0.96 + 0.08 * RNG.random())
            calm_g = ()
            if can_bridge and mi in (0, 1):
                h_eff = max(3.5, target_top_y - gy_pre)
                ang_face = b_dir_g if mi == 0 else (b_dir_g + 180) % 360
                calm_g = [(ang_face - 36, ang_face + 36)]
            st, gy_s = add_stump(px, pz, r, h_eff, 700 + gi * 10 + mi * 2 + (sgn < 0),
                                 jag=min(2.2, h_eff * 0.25), nspk=3, calm=calm_g, tilt=tl)
            local_st.append((px, pz, st, gy_s))
        if can_bridge and len(local_st) >= 2:
            xa, za, sa, ga = local_st[0]; xb, zb, sb, gb = local_st[1]
            ya, yb_ = ga + sa.h - 0.15, gb + sb.h - 0.15
            d = math.hypot(xb - xa, zb - za)
            if d > sa.r + sb.r + 3.2:
                u = np.array([xb - xa, zb - za]) / d
                p0 = np.array([xa, za]) + u * (sa.r * 0.6); p1 = np.array([xb, zb]) - u * (sb.r * 0.6)
                s.add(mf.beam((p0[0], ya - 0.425, p0[1]), (p1[0], yb_ - 0.425, p1[1]), 2.8, 0.85),
                      M_LIME, collide="box", shadows=True)
                r_a = np.array([xa, za]) + u * (sa.r * 1.15 + 1.0); r_b = np.array([xb, zb]) - u * (sb.r * 1.15 + 1.0)
                if math.hypot(r_b[0] - r_a[0], r_b[1] - r_a[1]) > 2.2:
                    s.route((float(r_a[0]), ya + 0.04, float(r_a[1])),
                            (float(r_b[0]), yb_ + 0.04, float(r_b[1])), width=1.6)
        ang_w = math.radians(40 + gi * 37 + (0 if sgn > 0 else 180))
        wx, wz = cx + 8.5 * math.sin(ang_w), cz + 8.5 * math.cos(ang_w)
        if not is_excluded(wx, wz, 4.0) and river_dist(np.array([wx]), np.array([wz]))[0] > 10:
            yg_w = GROUND_Y(wx, wz) - 0.4
            s.add(mf.box(6.5, 2.05, 0.85).rotate(y=math.degrees(ang_w)).move(wx, yg_w, wz),
                  M_MONO, collide="box", shadows=True)
            SOLIDS.append((wx, wz, 4.0))
            excl(wx, wz, 4.0)

# Long 14-20 m connective fallen logs + 1.35-2.6 m stone root-walls covering open meadow lanes
FIELD_LOGS = [
    (-76, 12, 72, 22, 1.45), (-142, -38, 155, 19, 1.35), (-38, 162, 95, 18, 1.30),
    (-148, 140, 42, 18, 1.30), (-14, 78, 118, 16, 1.35), (-178, -58, 18, 16, 1.25),
    (-86, -158, 84, 18, 1.30), (-186, 56, 162, 16, 1.25), (-72, -48, 44, 16, 1.30),
    (-196, -138, 62, 18, 1.35), (-16, 202, 108, 17, 1.25), (-118, 182, 35, 16, 1.25),
    (-120, 62, 110, 18, 1.35), (-188, 196, 135, 18, 1.30), (-138, 206, 80, 17, 1.30),
    (-46, 198, 25, 16, 1.25), (-206, 24, 15, 18, 1.30), (-204, -184, 52, 18, 1.30),
    (-16, -98, 70, 17, 1.30), (-78, -196, 112, 18, 1.30),
]
for i, (x, z, b, L, r) in enumerate(FIELD_LOGS):
    for sgn in (1, -1):
        px, pz = x * sgn, z * sgn
        bb = b if sgn > 0 else b + 180
        e = (px + math.sin(math.radians(bb)) * L, pz + math.cos(math.radians(bb)) * L)
        mid = ((px + e[0]) / 2, (pz + e[1]) / 2)
        if min(river_dist(np.array([px, e[0], mid[0]]), np.array([pz, e[1], mid[1]]))) < r + 9.0:
            continue
        if is_excluded(px, pz, r + 2.0) or is_excluded(e[0], e[1], r + 2.0) or is_excluded(mid[0], mid[1], L * 0.45):
            continue
        if is_solid_near(mid[0], mid[1], r + 2.5):
            continue
        rise = GROUND_Y(*e) - GROUND_Y(px,pz)
        length = math.hypot(L,rise)
        add_log(px,pz,bb,length,r,800+i*2+(sgn<0),pitch=math.degrees(math.atan2(rise,L)),y=GROUND_Y(px,pz))

# Structured 14 m limestone ruin walls (L-shapes & staggered sightline breakers across empty sectors, 12 tris each!)
RUIN_WALLS = [
    (-125, -42, 35, 12.0, 2.5), (-92, 16, 120, 14.0, 1.35), (-48, 118, 70, 13.0, 1.35),
    (-15, -58, 145, 12.0, 2.5), (-188, -32, 95, 12.0, 1.35), (-195, 126, 20, 13.0, 2.5),
    (-156, 194, 110, 14.0, 1.35), (-8, -172, 15, 14.0, 2.5), (42, 72, 65, 13.0, 1.35),
    (74, 182, 140, 14.0, 2.5), (156, 86, 45, 14.0, 1.35), (194, 42, 105, 13.0, 2.5),
    (168, -42, 25, 13.0, 1.35), (62, -186, 85, 14.0, 2.5), (192, -168, 155, 14.0, 1.35),
    (-106, -158, 60, 13.0, 2.5), (-196, 186, 50, 12.0, 1.35), (18, 206, 85, 13.0, 1.35),
    (-72, 136, 15, 12.0, 2.5), (-154, 8, 160, 12.0, 1.35), (138, 154, 40, 13.0, 2.5),
    (-34, -142, 110, 13.0, 1.35), (112, 158, 70, 13.0, 1.35), (-192, -108, 130, 13.0, 2.5),
]
for ri, (wx, wz, wyaw, wlen, wh) in enumerate(RUIN_WALLS):
    for sgn in (1, -1):
        px, pz = wx * sgn, wz * sgn
        yw = wyaw if sgn > 0 else (wyaw + 180) % 360
        if river_dist(np.array([px]), np.array([pz]))[0] < 11.0 or is_excluded(px, pz, wlen * 0.5 + 2.0):
            continue
        if is_solid_near(px, pz, 4.0):
            continue
        gy_w = ground_min(px, pz, wlen * 0.45)
        # Split into 2 staggered segments with a 2.4 m pass-through gap
        seg_l = (wlen - 2.4) / 2.0
        rad_w = math.radians(yw)
        dv = np.array([math.sin(rad_w), math.cos(rad_w)])
        for k_s in (-1, 1):
            cx_s = px + dv[0] * k_s * (seg_l * 0.5 + 1.2)
            cz_s = pz + dv[1] * k_s * (seg_l * 0.5 + 1.2)
            yg_r = GROUND_Y(cx_s, cz_s) - 0.5
            s.add(mf.box(0.95, wh + 0.85, seg_l).rotate(y=yw).move(cx_s, yg_r, cz_s),
                  M_MONO, collide="box", shadows=True)
        SOLIDS.append((px, pz, wlen * 0.5 + 2.0))
        excl(px, pz, wlen * 0.5 + 1.5)

# Four fossil beds follow the outside rotations. Erosion exposes a broad
# cap of harder stone above a narrower foot. A player can shelter underneath,
# climb the rear shoulder, or step across the shorter shelves in each bed.
shelf_rng = np.random.default_rng(9201)
shelf_count = 0
for gx,gz,heading in [(-160,112,30),(148,-128,122),(-88,-158,75),(90,152,-50),
                       (-166,-128,38),(166,112,155),(-58,54,12),(62,-45,70)]:
    sites = [(gx+shelf_rng.uniform(-42,42),gz+shelf_rng.uniform(-37,37)) for _ in range(85)]
    count = 0
    for cx,cz in sites:
        if count == 4:
            break
        if max(abs(cx),abs(cz))>208 or math.hypot(cx,cz)<46 or river_dist(cx,cz)<22:
            continue
        if is_solid_near(cx,cz,12) or is_excluded(cx,cz,12):
            continue
        yaw = math.radians(heading + shelf_rng.uniform(-32,32))
        length,depth = shelf_rng.uniform(10,15),shelf_rng.uniform(6,9)
        axis = np.array([math.cos(yaw),math.sin(yaw)])
        cross = np.array([-axis[1],axis[0]])
        if GROUND_Y(*(np.array([cx,cz])+cross*depth)) < GROUND_Y(*(np.array([cx,cz])-cross*depth)):
            cross = -cross
        n = 9
        angles = (np.arange(n)+shelf_rng.uniform(-.2,.2,n))*TAU/n
        tips = shelf_rng.uniform(.87,1.08,n)
        shape = tips[:,None]*(np.cos(angles)[:,None]*length*axis+np.sin(angles)[:,None]*depth*cross)
        mid = np.array([cx,cz])
        top = GROUND_Y(cx,cz)+shelf_rng.uniform(5.2,7.6)
        tilt = .10*shape@cross + shelf_rng.uniform(-.3,.3,n)
        rings = []
        for scale,offset,ys in [(.54,.33,None),(.46,.27,top-2.4+tilt),
                                 (.96,0,top-1.35+tilt),(1,0,top-.55+tilt),(.90,-.04,top+tilt)]:
            xy = mid+shape*scale+cross*(offset*depth)
            if ys is None:
                ys=np.minimum(surface_y(xy[:,0],xy[:,1])-1.1,top-4)
            rings.append(np.c_[xy[:,0],ys,xy[:,1]])
        verts=np.concatenate(rings)
        faces=[]
        tones=[]
        for level,tone in enumerate([.71,.76,.91,1.02]):
            for k in range(n):
                a=level*n+k; b=level*n+(k+1)%n
                faces.extend([(a,b,b+n),(a,b+n,a+n)])
                tones.extend([tone,tone])
        for k in range(1,n-1):
            faces.append((4*n,4*n+k,4*n+k+1));tones.append(1.05)
        mesh=mf.from_triangles(verts,faces)
        # Orient each tier outward even when the uphill axis was reversed.
        for k,tri in enumerate(mesh.I):
            pts=mesh.P[tri]
            normal=np.cross(pts[1]-pts[0],pts[2]-pts[0])
            ref=pts.mean(axis=0)-[cx,top-2,cz]
            if k>=8*n: ref=[0,1,0]
            elif k//(2*n)==1: ref[1]=-4
            else: ref[1]=0
            if normal@ref<0: mesh.I[k]=tri[::-1]
        mesh.flat()
        mesh.C[:,:3] *= np.repeat(tones,3)[:,None]*np.array([1.06,1.02,.92])
        s.add(mesh,M_ROCK,collide="mesh")
        excl(cx,cz,length+1);SOLIDS.append((cx,cz,length+1))
        count+=1;shelf_count+=1

# Woodland Natural Cover Scatter (mossy split cedar timbers, stone plinth walls & low granite boulder pairs!)
# Breaks 60+ m floor lanes AND drops noCover <= 30% using ultra-light collide="box" / detail=0 meshes!
cover_rng = np.random.default_rng(1337)
cover_cand = mf.poisson_disk((-210, -210, 210, 210), 13.8, 2400, seed=77)
cover_count = 0
for ci, (cx_c, cz_c) in enumerate(cover_cand):
    if cover_count >= 115:
        break
    if math.hypot(cx_c, cz_c) < 34.0 or river_dist(np.array([cx_c]), np.array([cz_c]))[0] < 11.0:
        continue
    if is_excluded(cx_c, cz_c, 3.8) or is_solid_near(cx_c, cz_c, 4.2):
        continue
    yaw_c = float(cover_rng.uniform(0, 360))
    rad_c = math.radians(yaw_c)
    dx_c, dz_c = math.sin(rad_c), math.cos(rad_c)
    mode_c = ci % 3
    if mode_c == 0:
        # Weathered stone sanctuary plinth / L-curb wall (12 tris, collide="box")
        yg_c = GROUND_Y(cx_c, cz_c) - 0.48
        h_c = float(cover_rng.uniform(2.2, 2.9))
        s.add(mf.box(0.90, h_c, float(cover_rng.uniform(4.8, 6.4))).rotate(y=yaw_c).move(cx_c, yg_c, cz_c),
              M_MONO, collide="box", shadows=True)
    elif mode_c == 1:
        # Moss-weathered split cedar nurse-log block (12 tris, collide="box")
        yg_c = GROUND_Y(cx_c, cz_c) - 0.40
        lg_b = mf.box(1.40, float(cover_rng.uniform(1.85, 2.30)), float(cover_rng.uniform(4.8, 6.2))).rotate(y=yaw_c).move(cx_c, yg_c, cz_c)
        tint_wood(lg_b, 1800 + ci, yg_c, moss=0.75)
        s.add(lg_b, M_BARK, collide="box", shadows=True)
    else:
        # Twin faceted boulder outcrop (40 tris total with collide="bbox"!)
        for sd_b in (-1.35, 1.35):
            bx_c = cx_c + dx_c * sd_b; bz_c = cz_c + dz_c * sd_b
            sz_b = float(cover_rng.uniform(3.0, 4.8))
            yg_b = GROUND_Y(bx_c, bz_c) - sz_b * 0.015
            rk_b = mf.rock(sz_b, seed=1900 + ci * 2 + (sd_b > 0), flatness=0.58, detail=0).rotate(y=yaw_c + sd_b * 28).move(bx_c, yg_b, bz_c)
            s.add(rk_b, M_ROCK, collide="mesh", shadows=True)
    SOLIDS.append((cx_c, cz_c, 4.2))
    excl(cx_c, cz_c, 4.2)
    cover_count += 1

# Individual-seated boulder outcrops (0 floating rocks on slopes!)
ROCK_SPOTS = [
    (-16, 28), (-36, 78), (-20, 116), (48, 178), (-128, 32), (-168, 42),
    (-90, 148), (-170, 188), (-78, -78), (-165, -142), (48, 18), (64, 136),
    (-195, 102), (-195, -102), (16, 198), (-132, 196), (-118, 142), (-68, -126),
]
rng_rk = np.random.default_rng(900)
for i, (x, z) in enumerate(ROCK_SPOTS):
    for sgn in (1, -1):
        px, pz = x * sgn, z * sgn
        if is_excluded(px, pz, 4.5) or river_dist(np.array([px]), np.array([pz]))[0] < 9.5:
            continue
        for j in range(3):
            a_r = rng_rk.uniform(0, TAU); d_r = rng_rk.uniform(0, 2.8)
            rx, rz = px + math.cos(a_r) * d_r, pz + math.sin(a_r) * d_r
            sz = float(rng_rk.uniform(1.3, 2.6))
            rk = mf.rock(sz, seed=900 + i * 8 + j + (4 if sgn < 0 else 0), flatness=0.58, detail=1)
            rk.rotate(y=float(rng_rk.uniform(0, 360))).move(rx, GROUND_Y(rx, rz) - 0.04, rz)
            s.add(rk, M_ROCK, collide="mesh", shadows=True)
        SOLIDS.append((px, pz, 4.2))

# Water-worn riverbank rocks
rng_rr = np.random.default_rng(960)
for idx_r in range(6, len(RIVER) - 6, 4):
    pt = RIVER[idx_r]
    if abs(pt[0]) > 225 or abs(pt[1]) > 225 or math.hypot(pt[0], pt[1]) < 26:
        continue
    t_r = RIVER[idx_r + 1] - RIVER[idx_r - 1]
    nrm_r = np.array([t_r[1], -t_r[0]]); nrm_r /= max(np.linalg.norm(nrm_r), 1e-6)
    side_s = 1 if (idx_r // 4) % 2 == 0 else -1
    rx, rz = pt[0] + nrm_r[0] * side_s * rng_rr.uniform(7.2, 9.5), pt[1] + nrm_r[1] * side_s * rng_rr.uniform(7.2, 9.5)
    if is_excluded(rx, rz, 2.5):
        continue
    sz = float(rng_rr.uniform(1.1, 2.0))
    rk = mf.rock(sz, seed=970 + idx_r, flatness=0.52, detail=1)
    rk.move(rx, GROUND_Y(rx, rz) - 0.04, rz)
    s.add(rk, M_ROCK, collide="mesh", shadows=False)

# Flagstones (collide="box" with +0.06 m visible step -> 0 collision tris & 0 render-without-collider warnings!)
def flag_path(rd, seed):
    rng = np.random.default_rng(seed)
    pts = mf.catmull_rom([(x, 0, z) for x, z in rd], 12)[:, [0, 2]]
    seglen = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))])
    ds = np.arange(0, seglen[-1], 3.8)
    for i, d_val in enumerate(ds):
        idx = min(max(int(np.searchsorted(seglen, d_val)), 1), len(pts) - 1)
        p = np.array([np.interp(d_val,seglen,pts[:,j]) for j in range(2)])
        if rng.random() < 0.16 or river_dist(np.array([p[0]]), np.array([p[1]]))[0] < 9.5:
            continue
        if is_excluded(p[0], p[1], 1.5):
            continue
        t_v = pts[idx] - pts[idx - 1]
        yaw = math.degrees(math.atan2(t_v[0], t_v[1])) + rng.uniform(-6, 6)
        gy_c = GROUND_Y(p[0], p[1])
        slb = mf.box(2.2, 0.45, 2.7).rotate(y=yaw).move(p[0], -0.38, p[1])
        slb.P[:,1] += surface_y(slb.P[:,0],slb.P[:,2])
        slb.recompute_normals(False)
        slb.tags = {}
        slb.C[:, :3] *= np.array([0.86, 0.84, 0.78]) * rng.uniform(0.93, 1.05)
        s.add(slb, M_MONO, collide="mesh", shadows=False)


for k_, rd in enumerate(ROADS):
    flag_path(rd, 1200 + k_)

# Broken grey-green pavers lead from the ring of supplies up the approach.
walk_rng=np.random.default_rng(167)
walk=np.array([math.sin(math.radians(48)),math.cos(math.radians(48))])
side=np.array([walk[1],-walk[0]])
for i,d in enumerate([3.2,5.4,8.3,11.2,14,17.1,20.6,25.1,30.1]):
    for half in (-1,1):
        if i%4==2 and half==1: continue
        centre=np.array(WARMUP_POS)+walk*d+side*(half*1.48+.34*math.sin(i*.7))
        xy=np.array([[-1,-.67],[-.62,-1.1],[.81,-.99],[1.13,-.31],[.83,.9],[-.88,1.0]])
        xy*=walk_rng.uniform(.75,1.12,xy.shape)
        world=centre+xy[:,0,None]*1.30*side+xy[:,1,None]*walk
        slab=mf.prism(world,.43,y0=-.397).box_uv()
        slab.P[:,1]+=surface_y(slab.P[:,0],slab.P[:,2])
        slab.recompute_normals(False)
        slab.C[:,:3]*=walk_rng.uniform(.53,.72)*np.array([.86,.83,.77])
        s.add(slab,M_ROCK if i%3==1 else M_SLATE,collide="mesh",shadows=False)
for ri, rd in enumerate(ROADS):
    pts = mf.catmull_rom([(x, 0, z) for x, z in rd], 10)[:, [0, 2]]
    seglen = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))])
    for k, dist in enumerate(np.arange(18, seglen[-1] - 10, 38)):
        i = min(max(int(np.searchsorted(seglen, dist)), 1), len(pts) - 1)
        t_ = pts[i] - pts[i - 1]; t_ /= max(np.linalg.norm(t_), 1e-6)
        nrm_ = np.array([t_[1], -t_[0]]) * (3.4 if k % 2 == 0 else -3.4)
        p = pts[i] + nrm_
        if river_dist(np.array([p[0]]), np.array([p[1]]))[0] < 10 or is_excluded(p[0], p[1], 2.5) or is_solid_near(p[0], p[1], 2.5):
            continue
        h = 2.1 + (k % 3) * 0.4
        ym_g = min(ground_min(p[0], p[1], 0.9), GROUND_Y(p[0], p[1])) - 0.75
        st_ = mf.box(1.0, h, 0.65).rotate(y=math.degrees(math.atan2(t_[0], t_[1])) + 90).move(p[0], ym_g, p[1])
        s.add(st_, M_MONO, collide="box", shadows=True)
        SOLIDS.append((p[0], p[1], 2.0))
        excl(p[0], p[1], 2.0)


# =====================================================================================================
# 10) FLAT HORIZONTAL RIVER + STEPPED NORTH CASCADE
# =====================================================================================================
# Clip the water surface to the actual terrain triangles. Each shore
# vertex is the intersection of a bank face with that pool's water plane.
terrain_inner=(-235,-280,235,284)
terrain_mesh=T.mesh(ao=False,inner=terrain_inner,outer_lod=3)
land=terrain_mesh.P[terrain_mesh.I]
centre=land.mean(axis=1)
near=(river_dist(centre[:,0],centre[:,2]) < 15) & (centre[:,2]>-280) & (centre[:,2]<284)
verts=[];indices=[]
for face in land[near]:
    heights=cascade_height(face[:,2])
    depth=heights-face[:,1]
    if depth.max()<=0:
        continue
    poly=[]
    projected=face.copy()
    projected[:,1]=heights
    for k in range(3):
        prev=(k-1)%3
        if (depth[prev]>0)!=(depth[k]>0):
            t=depth[prev]/(depth[prev]-depth[k])
            poly.append(projected[prev]+t*(projected[k]-projected[prev]))
        if depth[k]>0:
            poly.append(projected[k])
    start=len(verts);verts.extend(poly)
    for k in range(1,len(poly)-1):
        indices.append((start,start+k,start+k+1))
water_sheet=mf.from_triangles(verts,indices).weld()
water_sheet.planar_uv('y')
water_sheet.recompute_normals(True)
water_sheet.C[:,:3] *= 1+.14*(1-water_sheet.N[:,1:2])
s.add(water_sheet,M_WATER,collide=None,shadows=False)
course = RIVER[::-1]
for index, z in enumerate((231,244,259)):
    x = float(np.interp(z,course[:,1],course[:,0]))
    for side in (-1,1):
        px, pz = x+side*(6+index*.4), z+side*1.2
        stone=mf.rock(6.8, seed=1500+index*3+side, flatness=.57, detail=1)
        stone.rotate(y=index*53).move(px,GROUND_Y(px,pz)-.18,pz)
        s.add(stone,M_ROCK,collide="mesh",shadows=True)


# =====================================================================================================
# 11) FOLIAGE (rich woodland aspens + compact rim pines; bushes/reeds placed after loot/spawns!)
# =====================================================================================================
yt, yc = maple(19.5,1700,(1,.57,.11) if PROOF else (1.22,.80,.24))
pl_y = []
for bdeg,scale in [(18,1.48),(114,.65),(198,1.02),(294,.79)]:
    br = math.radians(bdeg)
    rr_ = (ELDER_RI + float(elder.R(np.array([br]), np.array([38.0]))[0])) / 2
    ty = float(elder.top(np.array([br]))[0]) - 1.6
    pl_y.append({"pos": (rr_ * math.sin(br), ty, rr_ * math.cos(br)), "yaw": bdeg * 3.0, "scale": scale})
s.instances(yt, M_ASPEN, pl_y, collide="mesh", shadows=True)
s.instances(yc, M_LEAF, pl_y, collide=None, shadows=True)

# Wide crowns are concentrated along the river, on shrines and around the Elder.
asp_variants = [maple(h,1000+k,colour) for k,(h,colour) in enumerate(
    ((12,(1.16,.79,.39)),(15,(1.18,.51,.34)),(11,(1.15,1.01,.54))) if PROOF else ((12,(1.24,.86,.28)),(15,(1.18,.36,.22)),(11,(1.24,.62,.20))))]
avoid_trees = [(x, z, r + 3.5) for x, z, r in SOLIDS] + [(x, z, r + 3.5) for x, z, r in EXCLUSIONS]
aspen_spots = mf.scatter(
    T, 75, min_dist=11.0, slope_max=30, y_range=(0.0, 14.0),
    mask=lambda x, z: (river_dist(x, z) > 12.5) * (np.maximum(np.abs(x), np.abs(z)) < 216) *
                      np.clip(0.40 + 0.60 * (nz.fbm2(x / 52.0, z / 52.0, 2, seed=31) > -0.1), 0, 1),
    avoid=avoid_trees, seed=33, scale=(0.88, 1.25)
)
aspen_spots = [p for p in aspen_spots if not is_excluded(p["pos"][0], p["pos"][2], 3.8)]
for gx,gz,seed in [(-171,-17,22),(169,18,92),(-82,-37,10),(-72,-14,30),
                    (-37,50,43),(46,-57,120),(130,113,60),(-127,-109,55),(-102,111,46),(98,-122,73)]:
    local = np.random.default_rng(seed)
    for k in range(4):
        x,z=np.array([gx,gz])+local.normal(0,6,2)
        if is_solid_near(x,z,1.65) or is_excluded(x,z,1.5) or river_dist(x,z)<8.5:
            continue
        aspen_spots.append(dict(pos=(x,0,z),yaw=local.uniform(0,360),scale=local.uniform(.87,1.24)))
for p in aspen_spots:
    px_, _, pz_ = p["pos"]
    p["pos"] = (px_, ground_min(px_, pz_, 1.2) - 0.35, pz_)
    SOLIDS.append((px_, pz_, 2.8))
    excl(px_, pz_, 2.8)
for k, (trunk, crown) in enumerate(asp_variants):
    pl = aspen_spots[k::3]
    if pl:
        s.instances(trunk, M_ASPEN, pl, collide="mesh", shadows=True)
        s.instances(crown, M_LEAF, pl, collide=None, shadows=True)

# Spruce silhouettes in small stands at the valley lip. Use the actual
# outer-LOD triangles for their feet, especially on the steep skyline.
from mapforge.raycast import BVH
terrain_tree=BVH(land)
pine_rng=np.random.default_rng(1100)
pine=mf.lathe([(.29,-.5),(.29,1.0),(2.9,1.0),(.94,4.9),(2.1,4.1),(.42,7.4),(1.03,6.95),(.01,10.1)],5,
              cap_ends=True,smooth=True)
if not PROOF:                                                       # a lighter tree, 260 m from anyone
    pine=mf.lathe([(2.9,.4),(1.0,4.7),(2.0,4.1),(.01,10.1)],5,cap_ends=True,smooth=True)
angle=np.arctan2(pine.P[:,0],pine.P[:,2])
pine.P[:,1]+=.36*np.sin(3*angle+pine.P[:,1]*.5)*np.minimum(1,np.hypot(pine.P[:,0],pine.P[:,2]))
pine.P[:,0]+=.29*(pine.P[:,1]/10)**2
pine.recompute_normals(True)
pine.gradient(bottom=(.45,.51,.40),top=(.85,.96,.82))
pine_sites=[]
for axis in range(4):
    for along in (-207,-145,-66,30,95,164,218):
        for k in range(3):
            x,z = pine_rng.normal(260,6), pine_rng.normal(along,9)
            if axis%2: x,z=z,x
            if axis>=2: x,z=-x,-z
            if river_dist(x,z)<18: continue
            dist=terrain_tree.intersect([[x,180,z]],[[0,-1,0]],250)[0][0]
            if dist<0: continue
            pine_sites.append(dict(pos=(x,180-float(dist)-.28,z),yaw=pine_rng.uniform(0,360),scale=pine_rng.uniform(.81,1.55)))
s.instances(pine,M_PINE,pine_sites,collide=None,shadows=True)

# =====================================================================================================
# 12) SEAMLESS OUTER LANDSCAPE T2 + FAR SKYLINE RING + BOUNDARY GUARDS
# =====================================================================================================
T2 = mf.Terrain(size=1900.0, res=34.0)
X2, Z2 = T2.X, T2.Z
edge = T.height_at(np.clip(X2, -298, 298), np.clip(Z2, -298, 298))
od = np.maximum(np.abs(X2), np.abs(Z2)) - 300.0
bear2 = np.arctan2(X2, Z2)
south = np.exp(-(np.angle(np.exp(1j * (bear2 - math.radians(196)))) / 0.42) ** 2)
mount = (28 + 165 * (0.25 + 0.75 * nz.ridged2(X2 / 320.0, Z2 / 320.0, 4, seed=61))) * _sstep(15, 520, od)
low = -32 + 25 * _sstep(250, 650, od) + 55 * _sstep(450, 700, od) * nz.ridged2(X2 / 220.0, Z2 / 220.0, 3, seed=62)
blend = _sstep(-8, 65, od)
target_h = (edge + mount) * (1 - south * _sstep(10, 120, od)) + low * south * _sstep(10, 120, od)
H2 = (edge - 2.5) * (1 - blend) + target_h * blend
T2.h[:] = H2
# The mountain apron starts on the real 12 m boundary polyline. Sampling
# both sides of a rectangular cut independently left daylight in the gorge.
border_steps = np.linspace(-300,300,51)
edge_xz = np.concatenate([np.c_[border_steps[:-1],np.full(50,-300)],
                          np.c_[np.full(50,300),border_steps[:-1]],
                          np.c_[border_steps[:0:-1],np.full(50,300)],
                          np.c_[np.full(50,-300),border_steps[:0:-1]]])
edge_xz=np.vstack([edge_xz,edge_xz[0]])
edge_y=surface_y(edge_xz[:,0],edge_xz[:,1])
radii_far = [300,312,335,367,413,480,556,640,735,835,950]
points = []
for radius in radii_far:
    x,z=(edge_xz*radius/300).T
    mix=_sstep(300,367,radius)
    points.append(np.c_[x,(1-mix)*edge_y+mix*T2.height_at(x,z),z])
points=np.asarray(points)
ref=np.zeros_like(points);ref[:,:,1]=1
m2=surf(points,points[:,:,[0,2]],ref)
fix_seam(m2,len(radii_far)-1,len(edge_xz)-1)
flat_k = _sstep(0.80, 0.93, m2.N[:, 1])
alt = _sstep(60, 200, m2.P[:, 1])
green = np.array([.64,.73,.67]); rockc = np.array([.85,.78,.81]); snowy = np.array([1.0,.97,.94])
k2 = flat_k[:, None] * (green * (1 - alt[:, None]) + snowy * alt[:, None]) + (1 - flat_k[:, None]) * rockc
k2 *= (0.78 + 0.35 * (nz.fbm2(m2.P[:, 0] / 65.0, m2.P[:, 2] / 65.0, 2, seed=63) * 0.5 + 0.5))[:, None]
m2.C[:, :3] *= k2.astype(m2.C.dtype)
M_FAR = M_MONO.variant("distant_stone",mapping="world",tint="#d0bcb9",tile=54,normal=.10,roughness=.96)
radial=np.maximum(np.abs(m2.P[:,0]),np.abs(m2.P[:,2]))
tree_line=_sstep(308,350,radial)*(1-_sstep(370,590,radial))
m2.C[:,:3]*=1-tree_line[:,None]*np.array([.31,.09,.24])
s.add(m2, M_FAR, collide=None, shadows=False)

# A few tiered facets give distant spruces a jagged silhouette from every bearing.
far_pine=concat([mf.cylinder(2.25,6.1,3,r_top=.015,caps=False).move(0,.2,0),
                 mf.cylinder(1.52,6.6,3,r_top=.015,caps=False).rotate(y=48).move(.10,3.78,0)])
far_pine.gradient(bottom=(.58,.64,.62),top=(.86,.91,.92))
apron=BVH(m2.P[m2.I])
forest_rng=np.random.default_rng(3741)
for strand in range(26):
    az=TAU*(strand+forest_rng.uniform(-.2,.2))/26
    radius=forest_rng.uniform(328,510)
    xx,zz=radius*np.sin(az),radius*np.cos(az)
    norm=radius/max(abs(xx),abs(zz))
    grove=[]
    for k in range(7):
        x,z=forest_rng.normal([xx*norm,zz*norm],[22,14])
        h=apron.intersect([[x,400,z]],[[0,-1,0]],600)[0][0]
        if h>=0:
            grove.append(dict(pos=(x,400-float(h)-.7,z),scale=forest_rng.uniform(.74,1.58),yaw=forest_rng.uniform(0,90)))
    if grove: s.instances(far_pine,M_PINE,grove,collide=None,shadows=False)


nb, nr_ = 64, 3
bb = np.linspace(0, TAU, nb + 1)
radii = np.array([920.0, 1180.0, 1450.0])
Pb = np.zeros((nr_, nb + 1, 3))
for i, rr_ in enumerate(radii):
    peaks=(.48+.18*np.sin(7*bb+i)+.15*np.cos(11*bb-1.3*i)+.12*np.sin(19*bb+.75)
           +.26*nz.ridged2(np.sin(bb)*4+i,np.cos(bb)*4,3,seed=40+i))
    hh=[-22,165,228][i]*peaks
    Pb[i, :, 0] = rr_ * np.sin(bb); Pb[i, :, 2] = rr_ * np.cos(bb); Pb[i, :, 1] = hh
refb = np.zeros_like(Pb); refb[..., 1] = 1
UVb = np.stack([Pb[..., 0], Pb[..., 2]], -1)
backdrop = surf(Pb, UVb, refb)
fix_seam(backdrop, nr_ - 1, nb)
backdrop.C[:, :3] *= np.array([0.62, 0.59, 0.72], dtype=backdrop.C.dtype)
s.add(backdrop, M_FAR, collide=None, shadows=False)

for bx, bz, sx, sz in [(0, 245, 500, 4), (0, -245, 500, 4), (245, 0, 4, 500), (-245, 0, 4, 500)]:
    s.box_collider((bx, 99.0, bz), (sx, 242.0, sz), layer="player", name="valley_rim_guard")

s.add_terrain(T, M_GRASS, collision_lod=1, lod=1, inner=terrain_inner, outer_lod=3)


# =====================================================================================================
# 13) GAMEPLAY MARKERS: separated FFA starts, validated loot caches, bushes and reeds
# =====================================================================================================
from mapforge.mapdata import _box_tris
from mapforge.raycast import BVH
triangles = [_box_tris(row) for row in s.boxes]
for item in s.items:
    if item.collide or item.visible:
        mesh = item.collider if item.collider is not None else item.mesh
        triangles.append(mesh.P[mesh.I])
placement_world = BVH(np.concatenate(triangles))

def feet(x, z, dy=0.08):
    return (x, GROUND_Y(x, z) + dy, z)

def clear_heading(x, z, preferred, clearance=9.0):
    headings = preferred + np.arange(0, 360, 5)
    angles = np.radians(headings[:, None] + np.arange(-40, 41, 10))
    dirs = np.c_[np.sin(angles).ravel(), np.zeros(angles.size), np.cos(angles).ravel()]
    origin = np.array(feet(x, z)) + [0, 1.7, 0]
    hits = placement_world.occluded(np.broadcast_to(origin, dirs.shape), dirs, clearance)
    valid = headings[~hits.reshape(angles.shape).any(axis=1)]
    if len(valid):
        return float(valid[np.argmin(abs((valid - preferred + 180) % 360 - 180))] % 360)

# Aim the team starts between the screen and the return wall while keeping
# peripheral vision clear of the nearest column.
for team in s.teams.values():
    for marker in team:
        x,y,z=marker["position"]
        yaw=clear_heading(x,z,marker["yaw"],6.15)
        if yaw is not None:
            marker["yaw"]=round(yaw,1)

# Find actual level, sheltered starts near the intended travel lanes. Check
# both halves independently since their groves, ridges and paths differ.
centers = [(-204,194), (-204,102), (-17,70), (-204,-194),
           (-112,196), (-118,52), (-118,-56), (-112,-196),
           (-42,198), (-52,92), (-58,-94), (-42,-198)]
ffa_placed = []
for center in centers:
    for sign in (1, -1):
        target = np.array(center) * sign
        offsets = [(a,b) for a in range(-44,45,3) for b in range(-44,45,3)]
        offsets.sort(key=lambda d: d[0]**2+d[1]**2)
        placed = False
        for separation in (81, 72, 62, 55):
            for delta in offsets:
                x,z = map(float, target + delta)
                # Keep starts out of the two narrow outside hillside cuts.
                if min(math.hypot(x-192,z-84),math.hypot(x+208,z-197)) < 14:
                    continue
                if max(abs(x),abs(z)) > 215 or is_excluded(x,z,1.4) or is_solid_near(x,z,2):
                    continue
                pos = np.array(feet(x,z))
                if ground_max(x,z,0.9)-ground_min(x,z,0.9) > 0.55 or pos[1] < 0.6:
                    continue
                if any(math.hypot(x-a,z-b)<separation for a,b in ffa_placed):
                    continue
                near = [np.array(feet(a,b)) for a,b in ffa_placed if math.hypot(x-a,z-b)<81]
                if near and placement_world.visible(np.tile(pos+[0,1.7,0],(len(near),1)),
                                                    np.array(near)+[0,1.7,0]).any():
                    continue
                yaw = clear_heading(x,z,math.degrees(math.atan2(-x,-z)))
                if yaw is None:
                    continue
                s.spawn(pos,yaw=yaw)
                ffa_placed.append((x,z))
                placed = True
                break
            if placed:
                break
        if not placed:
            raise ValueError(f"No isolated spawn near {target}")

# Loot Caches (~98 sites, flat ground check across 1.0 m disc, well clear of solids!)
LOOT_FIXED = [(0.0, BR_Y + 0.08, 0.0)]
for b0, b1, y in ELDER_BALCONIES:
    bm = math.radians((b0 + b1) / 2)
    LOOT_FIXED.append(((ELDER_RI - 1.6) * math.sin(bm), y + 0.08, (ELDER_RI - 1.6) * math.cos(bm)))


LOOT_FIXED += [
    (TA[0] + 4.4, ca + 0.08, TA[1] - 1.0),
    (TB[0], gB + twinB.h + 0.08, TB[1]),
    (mid_tw[0], yb + 0.08, mid_tw[1]),
    feet(TA[0] + 15.5, TA[1] - 2.0),
    feet(TB[0] + 10.5, TB[1] - 10.0),
]
LOOT_FIXED += [
    (float(TUN0[0] + fdir[0] * 4.0), tun_floor_y + 0.08, float(TUN0[1] + fdir[1] * 4.0)),
    (float(TUN0[0] + fdir[0] * 16.0), tun_floor_y + 0.08, float(TUN0[1] + fdir[1] * 16.0)),
    (float(TUN0[0] + fdir[0] * 28.0), tun_floor_y + 0.08, float(TUN0[1] + fdir[1] * 28.0)),

]
LOOT_FIXED += [
    (HC[0] + 3.8, gH + 0.22, HC[1] + 3.8),
    (HC[0] - 4.0, gH + 0.22, HC[1] - 3.5),
    feet(HC[0] + 24.0, HC[1] - 14.0),
    (SC[0] + 3.2, gS + 14.08, SC[1] - 3.2),

]
for sgn in (1, -1):
    cx_s, cz_s = -28.0 * sgn, 128.0 * sgn
    # Match updated SENTINEL_OFFS[1] = (13, -11)!
    st_h = ground_min(cx_s + 13 * sgn, cz_s - 11 * sgn, 4.8 * 0.9) + 10.2 - 0.15
    LOOT_FIXED.append((cx_s + 13.0 * sgn, st_h + 0.08, cz_s - 11.0 * sgn))

    tx_s, tz_s = -104.0 * sgn, -22.0 * sgn
    LOOT_FIXED.append((tx_s, GROUND_Y(tx_s, tz_s) + 4.92, tz_s))


for p in LOOT_FIXED:
    s.loot(p)

# Guarantee every FFA spawn has a flat, unobstructed loot site within 30 m!
def flat_loot_ok(lx, lz):
    if max(abs(lx), abs(lz)) > 213 or math.hypot(lx - WARMUP_POS[0], lz - WARMUP_POS[1]) < 20.0:
        return False
    if river_dist(np.array([lx]), np.array([lz]))[0] < 10.5:
        return False
    if is_solid_near(lx, lz, 3.6) or is_excluded(lx, lz, 2.5):
        return False
    return (ground_max(lx, lz, 1.75) - ground_min(lx, lz, 1.75)) < 0.32


def loot_pt(lx, lz):
    return (lx, ground_max(lx, lz, 1.0) + 0.08, lz)


taken = [(p[0], p[2]) for p in LOOT_FIXED] + [(d[0] + sg * 4.0, d[1]) for sg, d in ((1, DECKS[1]), (-1, DECKS[2]))]
for fx, fz in ffa_placed:
    if min(math.hypot(fx - tx_, fz - tz_) for tx_, tz_ in taken) > 30.0:
        for rr_l in range(5, 38, 2):
            placed_l = False
            for k in range(48):
                a_l = k * TAU / 48
                lx, lz = fx + rr_l * math.sin(a_l), fz + rr_l * math.cos(a_l)
                if flat_loot_ok(lx, lz):
                    s.loot(loot_pt(lx, lz)); taken.append((lx, lz)); placed_l = True; break
            if placed_l:
                break

# Level stone supply benches serve the low river bends where a natural
# loot ring would otherwise straddle a slope.
for fx,fz in ffa_placed:
    if min(math.hypot(fx-x,fz-z) for x,z in taken) <= 37:
        continue
    for ang in np.arange(0,360,12):
        lx,lz = fx+8*math.sin(math.radians(ang)), fz+8*math.cos(math.radians(ang))
        if max(abs(lx),abs(lz))>219 or river_dist(lx,lz)<8.5 or is_solid_near(lx,lz,3) or is_excluded(lx,lz,1.8):
            continue
        top = ground_max(lx,lz,2.15)+.12
        bottom = ground_min(lx,lz,2.15)-.35
        s.add(mf.cylinder(2.3,top-bottom,10).move(lx,bottom,lz),M_MONO,collide="mesh")
        s.loot((lx,top+.04,lz))
        taken.append((lx,lz));excl(lx,lz,2.3)
        break

cand = np.random.default_rng(51).uniform(-211,211,(2600,2))
for (x, z) in cand:
    if len(s.caches) >= 98:
        break
    if any((x - a) ** 2 + (z - b) ** 2 < 25.0 ** 2 for a, b in taken):
        continue
    if flat_loot_ok(x, z):
        s.loot(loot_pt(x, z))
        taken.append((x, z))

# Amber sedges on the wet margin, broad fern fans on the shaded side of
# trails and beside rock landings. Keep the ground visible between patches.
rng_f = np.random.default_rng(1562)
fern=fern_fronds(5)
reed=mf.grass_tuft(1.0,blades=7,width=.09,seed=11).scale(1.65,1,1.65)
plants=[[],[]]
patches=[]
for i in range(4,len(RIVER)-4,3):
    q=RIVER[i];v=RIVER[i+1]-RIVER[i-1];v/=np.linalg.norm(v)
    side=(-1 if i%2 else 1)*np.array([-v[1],v[0]])
    patches.append((q+side*rng_f.uniform(8.3,11.5),1))
for rd in ROADS:
    for a,b in zip(rd,rd[1:]):
        d=np.array(b)-a;side=np.array([-d[1],d[0]])/np.linalg.norm(d)
        for t in (.23,.67):
            patches.append((np.array(a)+t*d+side*rng_f.choice([-1,1])*4.6,0))
for sx,sz in ffa_placed+[WARMUP_POS]:
    dy=math.atan2(-sx,-sz)
    for off in (-.58,.69):
        patches.append((np.array([sx+8*math.sin(dy+off),sz+8*math.cos(dy+off)]),0))
for pt,species in patches:
    for k in range(4 if species else 3):
        x,z=pt+rng_f.normal(0,[2.4,1.5])
        if max(abs(x),abs(z))>224 or is_solid_near(x,z,.6) or GROUND_Y(x,z)<WATER_Y+.12:
            continue
        if any(math.hypot(x-lx,z-lz)<3 for lx,lz in taken) or any(math.hypot(x-sx,z-sz)<7.5 for sx,sz in ffa_placed):
            continue
        plants[species].append(dict(pos=(x,GROUND_Y(x,z)-.06,z),yaw=rng_f.uniform(0,360),scale=rng_f.uniform(.8,1.4)))
reed.C[:,:3]*=[1.30,1.04,.57]
for model,spots in zip([fern,reed],plants if PROOF else [[q_ for k_, q_ in enumerate(p_) if k_ % 4] for p_ in plants]):
    if spots: s.instances(model,M_GRASS,spots,collide=None,shadows=False)
print("fossil shelves",shelf_count,"plant groups",list(map(len,plants)))

# Low drifts of leaf litter and flat river pebbles break up the grass near
# the starts. Snap each vertex to the rendered terrain to keep the paper-thin
# pieces on the surface. Only their upper faces are visible.
litter_rng=np.random.default_rng(572)
drifts=[]
for i,(sx,sz) in enumerate(ffa_placed+[WARMUP_POS]):
    yaw=math.radians(s.ffa[i]["yaw"] if i<len(ffa_placed) else 48)
    for sign in (-1,1):
        a=yaw+sign*litter_rng.uniform(.40,.83)
        drifts.append((sx+6.2*math.sin(a),sz+6.2*math.cos(a)))
drifts += [(-23,65),(-22,61),(-24,58),(-59,-47),(-57,-47)]
leaves=[];pebbles=[]
for cx,cz in drifts:
    for j in range(7):
        x,z=litter_rng.normal([cx,cz],[1.65,.78])
        if j%4==0:
            size=litter_rng.uniform(.16,.42)
            phase=litter_rng.uniform(0,TAU)
            an=phase+np.arange(5)*TAU/5
            xx=x+size*1.3*np.cos(an);zz=z+size*np.sin(an)
            yy=surface_y(xx,zz)-.012
            points=np.vstack([np.c_[xx,yy,zz],[x,surface_y(np.array([x]),np.array([z]))[0]+size*.27,z]])
            m=mf.Mesh(points,[(5,(k+1)%5,k) for k in range(5)]).box_uv()
            m.color((.79,.75,.67));pebbles.append(m)
        else:
            # A curled maple leaf catches the light along its folded midrib.
            a=litter_rng.uniform(0,TAU);k=litter_rng.uniform(.15,.30)
            uv=np.array([[0,-1],[-.47,-.30],[-.81,-.23],[-.51,.13],[-.58,.41],[-.20,.34],
                         [0,1.05],[.16,.41],[.63,.48],[.50,.12],[.83,-.18],[.34,-.33],[0,.06]])*k
            xx=x+np.cos(a)*uv[:,0]+np.sin(a)*uv[:,1];zz=z-np.sin(a)*uv[:,0]+np.cos(a)*uv[:,1]
            yy=surface_y(xx,zz)+.024;yy[-1]+=.04
            tri=[(12,j,(j+1)%12) for j in range(12)]
            m=mf.Mesh(np.c_[xx,yy,zz],tri).box_uv()
            m.color((.90,litter_rng.uniform(.39,.70),.18));leaves.append(m)
s.add(concat(pebbles),M_ROCK,collide="mesh",shadows=False)
s.add(concat(leaves if PROOF else leaves[::2]),M_LEAF,collide=None,shadows=False)

s.warmup(feet(*WARMUP_POS), yaw=48.0)
s.kill_floor(-14.0)
s.team_launch(pods=True)
s.camera_far(1600)
s.map_bounds = ([-265.0, -16.0, -265.0], [265.0, 82.0, 265.0])


# =====================================================================================================
# Bake AO, Build, Preview, Check, Install
# =====================================================================================================
if PROOF:
    bake_sunlight(s, {M_LIME.name, M_MONO.name, M_SLATE.name}); s.bake_ao(rays=12, radius=4.0, strength=0.80); out = os.environ["COAT_PROOF"]
    os.makedirs(os.path.join(out, "sky"), exist_ok=True); dawn_sky(os.path.join(out, "sky", "stonewood-dawn.jpg"), SUN_AZIMUTH, SUN_ELEVATION); s.build(out_dir=out, cell=208); sys.exit()

# ---- the third coat (coat_stone3.py): everything is printed, nothing is photographed. The old parts are hidden, their colliders untouched.
import coat_stone3 as s3
import coatkit as ck3
import time as _t
_t0 = _t.time(); PAGES = s3.pages(); coat, lamps, starts = art.dress(globals())
art.faces(globals(), coat, [(q_["position"], q_["yaw"]) for q_ in s.ffa] + [(s.warmup_pt["position"], s.warmup_pt["yaw"])] + [(q_["position"], q_["yaw"]) for v_ in s.teams.values() for q_ in v_[1:2]])
if os.environ.get("COAT_FACES"):
    sys.exit()
s3.light(s); s3.axe_paint(art, coat); s3.chips(art, coat, PAGES); coat.flush(("paint", "cloth")); s3.terrain(globals(), coat, PAGES); print("ground after %.1f s" % (_t.time() - _t0))
if os.environ.get("COAT_GROUND"):
    sys.exit()
art.cull_buried(globals()); s3.slim(s); print("slim after %.1f s" % (_t.time() - _t0))
s3.old(globals(), coat, PAGES); s3.leftovers(globals(), coat); s3.still(coat); coat.flush(("glow", "air")); ck.pack(s); s3.plain(s)
if os.environ.get("COAT_COUNT"):
    print(sorted(((v, k) for k, v in coat.count.items()), reverse=True)[:40]); print(s3.TALLY)
sky = os.path.join(HERE, "build", "stonewood", "sky-%s.jpg" % ck.source_hash(art.paint_sky)); os.makedirs(os.path.dirname(sky), exist_ok=True)
if not os.path.exists(sky):
    art.paint_sky(sky)
os.makedirs(os.path.join(HERE, "build", "stonewood", "forge-stonewood", "sky"), exist_ok=True)
out, errors = ck3.finish(s, "stonewood", sky, boost=1.4, cell=-1, split=True); print("built after %.1f s" % (_t.time() - _t0))
if "--check" in sys.argv:
    for p_ in ck.clearance(coat):
        print("  CLEARANCE", p_)
    from mapforge.mapdata import MapData
    for row in ck.line_check(coat, MapData(out).collision_bvh()):
        print(" ", row)
    s.check(out=os.path.join(ck.LANE, "stonewood", "check"))
if "--install" in sys.argv and not errors:
    ck.install(out, "stonewood")
