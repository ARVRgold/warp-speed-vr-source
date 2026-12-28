#!/usr/bin/env python3
"""CLOUDWEIR (forge:cloudweir) — High-altitude cloud-harvesting terraced sanctuary & barometer spire.

Second coat (0.3.0): a loud lemon-and-mint morning, and a patchwork whale the size of a street moored to the barometer spire.
Copy of campaign/mapforge/maps/cloudweir/build.py; the old terraces are built line by line as before, second_coat() only adds.

    coat_heavy.sh python3 build_cloudweir.py [--no-ao] [--keep-sky] [--look] [--install]
"""
import json
import math
import os
import sys

sys.path.insert(0, os.path.expanduser("~/ashfall/tools/mapforge"))

import numpy as np
from PIL import Image
import mapforge as mf
import coatkit as ck
import coat_cloudweir_art as art
import coat_cloud3 as c3
from coatkit import frame, rgb, spline, unit

SLUG = "cloudweir"
TITLE = "CLOUDWEIR"
CREATOR = "Neon + Sol"
MAP_DIR = os.path.dirname(os.path.abspath(__file__))

# Play bounds: 400 m x 380 m
BX0, BZ0, BX1, BZ1 = -200.0, -190.0, 200.0, 190.0

# Uniform shadow policy per material (LESSONS T1: 1 chunk grid per material, never split by shadows!)
SHADOW_MATS = {
    "sandstone", "sandstone_dark", "concrete", "teal_iron",
    "sail_vermilion", "sail_saffron",
}


def mat_shadows(key):
    return key in SHADOW_MATS


# ============================================================================
# Helper utilities (math, tinting, footprint registry)
# ============================================================================

def clamp01(v):
    return np.clip(v, 0.0, 1.0)


def smoothstep(e0, e1, x):
    d = np.asarray(e1, float) - np.asarray(e0, float)
    d = np.where(np.abs(d) < 1e-6, 1e-6, d)
    t = clamp01((x - e0) / d)
    return t * t * (3.0 - 2.0 * t)


def tint_mesh(m, seed=0, amt=0.05, grad=None, curv=False):
    if m is None or m.nt == 0:
        return m
    if grad is not None:
        lo, hi = m.bounds()
        m.gradient(grad[0], grad[1], lo[1], max(hi[1], lo[1] + 0.1))
    if curv and m.nt <= 4000:
        mf.curvature_tint(m, edge=(1.08, 1.06, 1.03), cavity=(0.76, 0.75, 0.78), strength=0.80)
    if amt > 0:
        m.jitter_color(amt, seed=seed)
    return m


class FootprintRegistry:
    """Single source of truth for reserved pads, doorways, bridges, stations, spawns."""
    def __init__(self):
        self.circles = []  # (x, z, r, tag)

    def add(self, x, z, r, tag=""):
        self.circles.append((float(x), float(z), float(r), tag))

    def add_rect(self, x0, z0, x1, z1, margin=1.5, tag=""):
        cx, cz = 0.5 * (x0 + x1), 0.5 * (z0 + z1)
        r = 0.5 * math.hypot(x1 - x0, z1 - z0) + margin
        self.circles.append((cx, cz, r, tag))

    def avoid_list(self, extra=()):
        return [(x, z, r) for (x, z, r, _) in self.circles] + list(extra)

    def is_clear(self, x, z, r=0.0):
        for cx, cz, cr, _ in self.circles:
            if math.hypot(x - cx, z - cz) < cr + r:
                return False
        return True


def make_materials():
    """20 materials sharing lean procedural texture sets (Quest 3 + APK <= 7 MB + shimmer-safe)."""
    M = {}
    # 1. Dominant alpine basalt ground (UV, soft normal <= 0.42)
    M["basalt_ground"] = mf.mat.rock(
        name="basalt_ground_stone", tile=10.0, mapping="uv", size=512,
        color="#a088cc", dark="#6f60b0", light="#d2aadb", crack=0.08,
        roughness=0.89, bump=0.28, normal=0.26, seed=11
    )
    # 2. World-triplanar volcanic caldera cliffs & rock buttresses
    M["basalt_cliff"] = mf.mat.cliff_strata(
        name="basalt_cliff_stone", tile=28.0, mapping="world", size=512,
        colors=("#5b60ab", "#8480c6", "#444a92", "#ee959b", "#6f70ba"),
        bands=6, roughness=0.88, bump=0.60, normal=0.58, seed=17
    )
    # 3. Warm sun-baked sandstone masonry
    M["sandstone"] = mf.mat.stone_blocks(
        name="sandstone_stone", tile=3.8, mapping="uv", size=512,
        color="#f0d0b2", mortar="#b0766a", rows=4, cols=2,
        roughness=0.76, bump=0.50, normal=0.48, seed=23
    )
    # 4. Darker aged sandstone (SHARES texture set #3 -> 0 extra bytes!)
    M["sandstone_dark"] = M["sandstone"].variant(
        "sandstone_dark_stone", tint="#e58f7f", roughness=0.84
    )
    # 5. Paved flagstone decks, plazas, roads (damp sheen 0.60)
    M["flagstone"] = art.paving_material(mf)
    # 6. Aquamarine wet cistern tiles (SHARES texture set #5 -> 0 extra bytes!)
    M["cistern_tile"] = M["flagstone"].variant(
        "cistern_tile_stone", tint="#5fcabd", roughness=0.46
    )
    # 7. Storm-scoured architectural concrete (procedural cyberWeathered -> 0 texture bytes + crisp 4 m seams!)
    M["concrete"] = mf.Material(
        name="storm_concrete", gen=None, tint="#8fd6c8",
        roughness=0.78, metallic=0.0, profile="cyberWeathered", floor_finish=0.0, normal=0.0
    )
    # 8. Weathered teal-iron painted structural metal (dielectric, rivetless -> S1/S2 clean)
    M["teal_iron"] = mf.mat.painted_metal(
        name="teal_iron_metal", tile=3.0, mapping="uv", size=512,
        color="#ccd2dc", metal_color="#8f96a8", wear=0.28, panels=2, rivets=False,
        roughness=0.54, metallic=0.0, bump=0.42, normal=0.45, seed=53, tint="#4058dc"
    )
    # 9. Dark storm-iron trim & trusses (SHARES texture set #8!)
    M["iron_dark"] = M["teal_iron"].variant(
        "iron_dark_metal", tint="#33386e", roughness=0.58, metallic=0.0
    )
    # 10. Weathered brass/bronze barometer accents (SHARES texture set #8! metallic 0.42 <= 0.55)
    M["brass"] = M["teal_iron"].variant(
        "brass_trim_metal", tint="#ffc244", roughness=0.42, metallic=0.0
    )
    # 11. Storm-weathered cedar planks (256px lean, stagger=True, normal=0.12 per S1/G4)
    M["cedar"] = mf.mat.wood_planks(
        name="cedar_wood", tile=2.2, mapping="uv", size=256,
        color="#d2726a", dark="#93444f", planks=4, gap=0.016, stagger=True,
        roughness=0.68, bump=0.35, normal=0.12, seed=61
    )
    # 12. Dark timber beams & rafters (SHARES texture set #11!)
    M["timber_dark"] = M["cedar"].variant(
        "timber_dark_wood", tint="#8a5a80", roughness=0.76
    )
    # 13. Terracotta-vermilion storm-canvas sails (weave=32 <= 44, normal=0.07 <= 0.08 per S1)
    M["sail_vermilion"] = mf.mat.fabric(
        name="sail_vermilion_fabric", tile=2.4, mapping="uv", size=256,
        color="#f4ede2", weave=32, roughness=0.84, bump=0.24, normal=0.07, seed=71, tint="#ff6558"
    )
    # 14. Signal-gold wind-banners & accents (SHARES texture set #13!)
    M["sail_saffron"] = M["sail_vermilion"].variant(
        "sail_saffron_fabric", tint="#ffdc50", roughness=0.82
    )
    # 15. Windswept alpine lichen/grass patches (256px -> lean APK, second natural ground material for C2)
    M["storm_grass"] = mf.mat.grass(
        name="storm_grass", tile=8.0, mapping="uv", size=256,
        color="#86c765", dry="#dcd868", dirt="#8c84ac", dryness=0.55, dirt_amount=0.35,
        roughness=0.88, bump=0.0, normal=0.0, seed=79
    )
    # 16. Contained rainwater cistern water
    M["rain_water"] = mf.mat.water(
        name="rain_water", tile=10.0, mapping="uv", size=256,
        color="#3fc0c8", deep="#2a6fb0", roughness=0.14, bump=0.20, normal=0.24, seed=83
    )
    # 17. Alpine pine needles
    M["pine_leaves"] = mf.mat.leaves(
        name="pine_leaves", tile=3.5, mapping="world", size=256,
        color="#2f9a88", dark="#1d5a6c", light="#93e2ac",
        roughness=0.78, bump=0.36, normal=0.30, seed=89
    )
    # 18-20. Emissive accents (tiny 16px solids, energy 1.1-1.22 so no clipping white)
    M["amber_glow"] = mf.mat.neon("#ffd34a", energy=1.18, name="amber_glow")
    M["mint_glow"] = mf.mat.neon("#36cda3", energy=0.88, name="mint_glow")
    M["pad_glow"] = mf.mat.neon("#ff9a32", energy=0.91, name="pad_glow")
    return M


# ============================================================================
# Terrain builder (640 m caldera saddle, res=3.0 m -> super lean APK + crisp flats)
# ============================================================================

def build_terrain():
    t = mf.Terrain(size=640.0, res=3.0, center=(0.0, 0.0), base=2.2)

    t.fbm(amp=3.8, scale=105.0, octaves=4, seed=101, warp=0.35)

    def bowl_fn(X, Z):
        rx = np.abs(X) / 200.0
        rz = np.abs(Z) / 190.0
        r_edge = np.maximum(rx, rz)
        mid_rise = 3.2 * smoothstep(0.35, 0.88, r_edge)
        ns = 1.6 * np.tanh(Z / 110.0)
        return mid_rise + ns
    t.add(bowl_fn)

    t.terrace(step=2.5, sharpness=0.45, amount=0.35, mask=t.ring_mask(52.0, 170.0))

    # Flatten POI bases cleanly (0.45 m below slab tops per LESSONS T4!)
    t.flatten((0.0, 0.0), radius=42.0, height=-0.35, falloff=18.0)

    # North Sail-Harp basin: ALL 3 tower footprints flattened uniformly to 3.55 m (below y=4.0 plaza slab!)
    t.flatten_rect(-50.0, 96.0, 40.0, 148.0, height=3.55, falloff=16.0)

    # South Sluice Cisterns valley (walkways at y=2.0 -> terrain 1.55) + recessed pool
    t.flatten((6.0, -118.0), radius=42.0, height=1.55, falloff=18.0)
    t.flatten_rect(-26.0, -148.0, 36.0, -134.0, height=-1.85, falloff=5.0)

    # Four Mid-Compounds
    t.flatten((-88.0, 72.0), radius=28.0, height=5.55, falloff=14.0)
    t.flatten((-86.0, -68.0), radius=28.0, height=3.55, falloff=14.0)
    t.flatten((88.0, 68.0), radius=28.0, height=5.55, falloff=14.0)
    t.flatten((86.0, -72.0), radius=28.0, height=3.55, falloff=14.0)

    # Four Outer Corner Watch-Terraces
    t.flatten((-146.0, 130.0), radius=24.0, height=7.55, falloff=14.0)
    t.flatten((146.0, 130.0), radius=24.0, height=7.55, falloff=14.0)
    t.flatten((-146.0, -130.0), radius=24.0, height=6.55, falloff=14.0)
    t.flatten((146.0, -130.0), radius=24.0, height=6.55, falloff=14.0)

    # West & East Team Deck bases
    t.flatten_rect(-188.0, -42.0, -134.0, 42.0, height=9.55, falloff=16.0)
    t.flatten_rect(134.0, -42.0, 188.0, 42.0, height=9.55, falloff=16.0)

    # Mid-lane aqueduct approaches
    t.flatten_rect(-132.0, -16.0, -44.0, 16.0, height=2.2, falloff=14.0)
    t.flatten_rect(44.0, -16.0, 132.0, 16.0, height=2.2, falloff=14.0)
    t.flatten_rect(-16.0, 42.0, 16.0, 96.0, height=2.4, falloff=12.0)
    t.flatten_rect(-16.0, -96.0, 16.0, -42.0, height=1.2, falloff=12.0)

    # Dramatic volcanic caldera rim outside bounds (clamped <= 68 m so zero boundsMax warning!)
    def rim_mask_fn(X, Z):
        rx = np.abs(X) - 188.0
        rz = np.abs(Z) - 178.0
        return smoothstep(0.0, 42.0, np.maximum(rx, rz))

    def rim_wall_fn(X, Z):
        m = rim_mask_fn(X, Z)
        ang = np.arctan2(Z, X)
        peaks = 32.0 + 14.0 * np.sin(ang * 5.0 + 0.7) + 10.0 * np.cos(ang * 9.0 - 0.5)
        se_notch = 1.0 - 0.35 * np.exp(-((ang + math.pi * 0.25) ** 2) / 0.14)
        return m * np.maximum(22.0, peaks * se_notch)

    t.add(rim_wall_fn)
    t.ridged(amp=20.0, scale=125.0, seed=307, sharpness=2.0, mask=rim_mask_fn)
    t.clamp(-3.0, 68.0)

    # Multi-zone vertex colour painting (warm dust trails, damp cistern slate, olive alpine benches -> C2!)
    trails = [
        [(-140, 26), (-92, 68), (-14, 114)],
        [(140, 26), (92, 66), (8, 114)],
        [(-140, -26), (-88, -66), (-8, -104)],
        [(140, -26), (88, -68), (12, -104)],
        [(-136, 0), (-42, 0)],
        [(136, 0), (42, 0)],
        [(0, 40), (0, 102)],
        [(0, -40), (0, -96)],
        [(-144, 126), (-94, 76)],
        [(144, 126), (94, 74)],
        [(-144, -126), (-92, -74)],
        [(144, -126), (92, -76)],
        [(-148, 66), (-146, 128)],
        [(148, 66), (146, 128)],
        [(-148, -66), (-146, -128)],
        [(148, -66), (146, -128)],
    ]
    for path in trails:
        t.road(path, width=5.5, falloff=3.5, paint=(1.15, 1.07, 0.96))

    t.paint_radial((6.0, -138.0), 40.0, (0.76, 0.84, 0.90))
    t.paint_radial((0.0, 0.0), 48.0, (0.94, 0.93, 0.92))
    for px, pz in [(-120, 96), (120, 96), (-120, -96), (120, -96), (-50, 148), (50, 148),
                   (-55, -148), (55, -148), (-165, 95), (165, 95), (-165, -95), (165, -95)]:
        t.paint_radial((px, pz), 30.0, (0.86, 0.96, 0.82))

    return t


# ============================================================================
# Reusable Architectural Helpers (Uniform shadows, 0 coplanar, 0 floating!)
# ============================================================================

def add_m(g, mesh, M, mat_key, collide="box", **kw):
    """Add mesh with material's uniform shadow policy (LESSONS T1)."""
    return g.add(mesh, M[mat_key], collide=collide, shadows=mat_shadows(mat_key), **kw)


def add_plinth_pad(s, reg, pos, speed, radius, M):
    """Level vertical jump pad on flush octagonal masonry plinth (M1/M2)."""
    x, base_y, z = pos
    plinth_h = 0.24
    embed = 0.20  # starts inside deck/terrain (never punches out under thin slabs!)
    plinth_top = base_y + plinth_h
    plinth = mf.cylinder(radius + 0.65, plinth_h + embed, seg=8).move(x, base_y - embed, z)
    tint_mesh(plinth, seed=int(abs(x * 7 + z * 13)) % 997, amt=0.04)
    add_m(s, plinth, M, "sandstone_dark", collide="mesh")
    collar = mf.cylinder(radius + 0.45, 0.06, seg=12).move(x, plinth_top - 0.02, z)
    add_m(s, collar, M, "iron_dark", collide="mesh")
    # The collar supports the trigger. Coloured rings sit just above its metal surface.
    s.jump_pad((x, plinth_top + 0.02, z), normal=(0, 1, 0), speed=speed, radius=radius, model=False)
    for outer, inner in ((radius, radius*.71), (radius*.48, radius*.28)):
        ring = mf.ring(outer, inner, 24).move(x, plinth_top + 0.051, z)
        add_m(s, ring, M, "pad_glow", collide=None)
    reg.add(x, z, radius + 3.0, "jump_pad")
    return plinth_top


def add_plinth_station(s, reg, pos, M):
    """Health station on flush masonry plinth with glowing bumper posts (M1/C6)."""
    x, base_y, z = pos
    plinth_h = 0.26
    embed = 0.20
    plinth_top = base_y + plinth_h
    plinth = mf.cylinder(1.85, plinth_h + embed, seg=8).move(x, base_y - embed, z)
    add_m(s, plinth, M, "sandstone", collide="mesh")
    for k in range(3):
        ang = math.radians(k * 120 + 30)
        bx, bz = x + 2.40 * math.sin(ang), z + 2.40 * math.cos(ang)
        post = mf.box(0.32, 0.75 + embed, 0.32).move(bx, base_y - embed, bz)
        add_m(s, post, M, "teal_iron", collide="box")
        cap = mf.box(0.24, 0.14, 0.24).move(bx, base_y + 0.75, bz)
        add_m(s, cap, M, "mint_glow", collide=None)
    add_m(s, mf.cylinder(1.45, .13, 24).move(x, plinth_top - .10, z), M, "iron_dark", collide="mesh")
    add_m(s, mf.ring(1.15, .89, 24).move(x, plinth_top + .041, z), M, "mint_glow", collide=None)
    s.health_station((x, plinth_top + 0.02, z), radius=1.15, model=False)
    reg.add(x, z, 3.4, "health_station")
    return plinth_top


def add_lantern(g, pos, M, height=3.8, pool=True, intensity=8.5, lrange=22.0):
    """Storm lantern post (grounded cleanly inside floor by 0.15 m, shadows=False)."""
    x, y, z = pos
    add_m(g, mf.box(0.24, height + 0.15, 0.24).move(x, y - 0.15, z), M, "iron_dark", collide="mesh")
    add_m(g, mf.box(0.52, 0.14, 0.52).move(x, y + height - 0.02, z), M, "iron_dark", collide="mesh")
    add_m(g, mf.box(0.36, 0.42, 0.36).move(x, y + height + 0.10, z), M, "amber_glow", collide="mesh")
    add_m(g, mf.cone(0.42, 0.30, seg=6).move(x, y + height + 0.52, z), M, "iron_dark", collide="mesh")
    if pool:
        g.light((x, y + height + 0.3, z), "#ffaa42", intensity=intensity, range=lrange)


def add_peek_wall(g, p0, p1, y_base, h, thickness, M, mat_key="sandstone", cap_key="sandstone_dark",
                  embed=0.18, seed=1, bevel=0.0):
    """Hang-and-peek cover wall (h=1.25 m peek OR h>=2.6 m sight-blocker) with overhanging flat grab lip."""
    p0 = np.asarray(p0, float); p1 = np.asarray(p1, float)
    dx, dz = p1[0] - p0[0], p1[1] - p0[1]
    L = math.hypot(dx, dz)
    if L < 0.2:
        return
    cx, cz = 0.5 * (p0[0] + p1[0]), 0.5 * (p0[1] + p1[1])
    yaw = math.degrees(math.atan2(dx, dz))
    body = mf.box(thickness, h + embed, L, bevel=bevel).rotate(y=yaw).move(cx, y_base - embed, cz)
    tint_mesh(body, seed=seed, amt=0.05, grad=((0.80, 0.80, 0.82), (1.02, 1.01, 0.99)))
    add_m(g, body, M, mat_key, collide="box")
    cap = mf.box(thickness + 0.18, 0.14, L + 0.14).rotate(y=yaw).move(cx, y_base + h - 0.02, cz)
    add_m(g, cap, M, cap_key, collide="box")


def add_storm_container(g, pos, yaw, M, body_key="teal_iron", open_end=False):
    """Zero-coplanar bevelled cargo container with framed corner posts & climbable top."""
    cg = g.group(pos, yaw=yaw)
    W, H, L = 2.6, 2.75, 6.2
    if open_end:
        # Hollow walk-through container (floor proud 0.12 m, roof, 2 side walls -> 0 coplanar!)
        add_m(cg, mf.box(W, 0.14, L).move(0, -0.02, 0), M, "cedar", collide="box")
        add_m(cg, mf.box(W, 0.18, L).move(0, H - 0.18, 0), M, body_key, collide="box")
        for sx in (-W * 0.5 + 0.12, W * 0.5 - 0.12):
            add_m(cg, mf.box(0.24, H - 0.30, L - 0.04).move(sx, 0.12, 0), M, body_key, collide="box")
    else:
        add_m(cg, mf.box(W, H, L, bevel=0.04).move(0, -0.04, 0), M, body_key, collide="box")
    # Proud exterior iron corner ribs (offset by 0.06 m outward -> crisp trim, 0 coplanar!)
    for sx in (-W * 0.5 - 0.03, W * 0.5 + 0.03):
        for sz in (-L * 0.5 + 0.20, 0.0, L * 0.5 - 0.20):
            add_m(cg, mf.box(0.14, H + 0.04, 0.22).move(sx, -0.04, sz), M, "iron_dark", collide=None)


def add_sail_frame(g, pos, yaw, w, h, M, sail_key="sail_vermilion", embed=0.20):
    """Iconic Cloudweir wind-harp cloud-catcher sail frame (solid grounded frame + taut billowing canvas)."""
    sg = g.group(pos, yaw=yaw)
    for sx in (-w * 0.5, w * 0.5):
        add_m(sg, mf.box(0.46, h + embed, 0.46).move(sx, -embed, 0), M, "timber_dark", collide="box")
        add_m(sg, mf.beam((sx, 0.0, -2.4), (sx, h * 0.55, 0.0), 0.28, 0.28), M, "iron_dark", collide="box")
        add_m(sg, mf.box(0.65, 0.8 + embed, 0.65).move(sx, -embed, -2.4), M, "sandstone_dark", collide="box")
    for hy in (2.6, 2.6 + (h - 3.2) * 0.5, h - 0.5):
        add_m(sg, mf.box(w + 1.1, 0.32, 0.34).move(0, hy, 0), M, "timber_dark", collide="box")
    panel_h = h - 3.25
    half_w = w * 0.48
    p_l = mf.box(half_w, panel_h, 0.28).rotate(y=8).move(-half_w * 0.48, 2.82, 0.26)
    p_r = mf.box(half_w, panel_h, 0.28).rotate(y=-8).move(half_w * 0.48, 2.82, 0.26)
    tint_mesh(p_l, seed=int(abs(pos[0] * 3 + pos[2])) % 997, amt=0.04, grad=((0.82, 0.80, 0.80), (1.04, 1.02, 0.98)))
    tint_mesh(p_r, seed=int(abs(pos[0] * 5 + pos[2])) % 997, amt=0.04, grad=((0.82, 0.80, 0.80), (1.04, 1.02, 0.98)))
    add_m(sg, p_l, M, sail_key, collide="box")
    add_m(sg, p_r, M, sail_key, collide="box")
    add_m(sg, mf.box(0.30, panel_h + 0.5, 0.42).move(0, 2.65, 0.32), M, "iron_dark", collide="box")
    for sx in (-w * 0.5, w * 0.5):
        add_m(sg, mf.cone(0.34, 1.0, seg=6).move(sx, h - 0.05, 0), M, "brass", collide="mesh")


def add_ramp_flight(g, p0, p1, width, M, deck_key="flagstone", wall_key="sandstone_dark",
                    t=None, route_on=None, ground_sub=True, route_width=None):
    """Smooth walkable ramp p0 -> p1 with zero coplanar overlap and grounded substructure!"""
    p0 = np.asarray(p0, float); p1 = np.asarray(p1, float)
    dx, dz = p1[0] - p0[0], p1[2] - p0[2]
    run = math.hypot(dx, dz)
    dy = p1[1] - p0[1]
    if run < 0.5:
        return
    yaw = math.degrees(math.atan2(dx, dz))
    if dy >= 0:
        lo_p, hi_p, lyaw, rise = p0, p1, yaw, dy
    else:
        lo_p, hi_p, lyaw, rise = p1, p0, (yaw + 180.0) % 360.0, -dy

    rg = g.group((lo_p[0], lo_p[1], lo_p[2]), yaw=lyaw)
    # The walking surface follows the endpoint heights. A constant-depth deck keeps
    # the underside of steep ramps clear where they pass over a lower route.
    profile = [(0.0, -0.42), (run, rise - 0.42), (run, rise), (0.0, 0.0)]
    deck = mf.extrude_xy(profile, width).rotate(y=-90)
    add_m(rg, deck, M, deck_key, collide="mesh")
    for fraction in (0.25, 0.74):
        distance = fraction * run
        top = fraction * rise - 0.32
        if ground_sub and t is not None:
            wx, _, wz = rg.point((0, 0, distance))
            base = min(-0.55, float(t.height_at(wx, wz)) - lo_p[1] - 0.45)
            half_depth = 0.85
            pitch = rise / run
            pier = mf.extrude_xy([
                (-half_depth, base), (half_depth, base),
                (half_depth, top + half_depth * pitch), (-half_depth, top - half_depth * pitch),
            ], width - 0.65).rotate(y=-90).move(0, 0, distance)
            add_m(rg, pier, M, wall_key, collide="mesh")

    for side in (-1, 1):
        x = side * (width * 0.5 - 0.16)
        start, end = 0.35, run - 0.35
        add_m(rg, mf.beam((x, 0.88 + rise * start / run, start),
                         (x, 0.88 + rise * end / run, end), 0.16, 0.16), M, "iron_dark", collide="mesh", hung=True)
        for fraction in (0.08, 0.5, 0.92):
            add_m(rg, mf.box(0.18, 1.02, 0.18).move(x, fraction * rise - 0.13, fraction * run),
                  M, "iron_dark", collide="mesh")

    if route_on is not None:
        # Mark route starting 0.25 m INWARD from endpoints (off the razor-thin wedge tip!) along the true slope
        # Project horizontal inset 0.35 m
        h_frac = min(0.12, 0.35 / max(run, 1.0))
        ra = p0 + h_frac * (p1 - p0)
        rb = p1 - h_frac * (p1 - p0)
        route_on.route(tuple(ra), tuple(rb), width=route_width or max(1.4, width - 1.1))


def add_arches_span(s, p0, p1, deck_y, width, M, t, piers=3, cover_fins=True, route=True):
    """Multi-arch sandstone viaduct with uniform shadows, 0 coplanar faces, and clear center sprint lane!"""
    p0 = np.asarray(p0, float); p1 = np.asarray(p1, float)
    dx, dz = p1[0] - p0[0], p1[1] - p0[1]
    L = math.hypot(dx, dz)
    cx, cz = 0.5 * (p0[0] + p1[0]), 0.5 * (p0[1] + p1[1])
    yaw = math.degrees(math.atan2(dx, dz))
    vg = s.group((cx, 0.0, cz), yaw=yaw)

    deck_t = 0.65
    # Shorten slab by 0.04 m at ends so adjacent slabs never coplanar-overlap!
    deck = mf.slab(width, max(1.0, L - 0.04), deck_t).move(0, deck_y, 0)
    tint_mesh(deck, seed=int(abs(cx + cz)) % 997, amt=0.04)
    add_m(vg, deck, M, "flagstone", collide="box")

    # Underside stone cornice beams (inset 0.40 m from deck edge, start below deck_t -> 0 coplanar!)
    for sx in (-width * 0.5 + 0.45, width * 0.5 - 0.45):
        add_m(vg, mf.box(0.55, 0.90, max(1.0, L - 0.50)).move(sx, deck_y - deck_t - 0.88, 0),
              M, "sandstone_dark", collide="box")

    pier_zs = np.linspace(-L * 0.40, L * 0.40, piers)
    for k, pz in enumerate(pier_zs):
        wx, _, wz = vg.point((0, 0, pz))
        gy = float(t.height_at(wx, wz))
        bot_y = gy - 0.25
        top_y = deck_y - deck_t + 0.15  # penetrates 15 cm INTO deck slab (0 floating, 0 coplanar with deck_y!)
        h_pier = top_y - bot_y
        if h_pier > 1.0:
            leg_off = width * 0.5 - 0.78
            for sx in (-leg_off, leg_off):
                leg = mf.box(1.45, h_pier, 2.1).move(sx, bot_y, pz)
                tint_mesh(leg, seed=k * 17 + int(abs(cx)), amt=0.05, grad=((0.76, 0.77, 0.79), (1.0, 1.0, 1.0)))
                add_m(vg, leg, M, "sandstone", collide="box")
                foot = mf.box(2.05, 1.4, 2.7).move(sx, bot_y, pz)
                add_m(vg, foot, M, "sandstone_dark", collide="box")
            add_m(vg, mf.box(width - 0.7, 1.05, 1.75).move(0, deck_y - deck_t - 1.35, pz),
                  M, "sandstone_dark", collide="box")
            if k < len(pier_zs) - 1:
                z_next = pier_zs[k + 1]
                span = z_next - pz
                for sx in (-leg_off, leg_off):
                    add_m(vg, mf.beam((sx, deck_y - 3.6, pz + 0.6), (sx, deck_y - 0.75, pz + span * 0.42), 1.05, 0.65),
                          M, "sandstone", collide="box")
                    add_m(vg, mf.beam((sx, deck_y - 3.6, z_next - 0.6), (sx, deck_y - 0.75, z_next - span * 0.42), 1.05, 0.65),
                          M, "sandstone", collide="box")

    # Hang-and-peek parapets along outer edges (1.22 m tall, alternating glide-off gaps)
    seg_len = 5.4
    n_segs = max(2, int(L / 10.5))
    for k in range(n_segs):
        z_mid = -L * 0.5 + (k + 0.5) * (L / n_segs)
        for side in (-1, 1):
            sx = side * (width * 0.5 - 0.25)
            if (k + (0 if side < 0 else 1)) % 3 == 0:
                continue
            add_m(vg, mf.box(0.42, 1.24, seg_len).move(sx, deck_y - 0.04, z_mid), M, "sandstone", collide="box")
            add_m(vg, mf.box(0.56, 0.14, seg_len + 0.12).move(sx, deck_y + 1.18, z_mid), M, "sandstone_dark", collide="box")

    # Side-mounted tall wind-baffle piers (placed on outer edge leaving a crisp 3.0 m center sprint corridor!)
    if cover_fins and L >= 24.0:
        n_fins = max(2, int(L / 18.0))
        for k in range(n_fins):
            fz = -L * 0.34 + k * (L * 0.68 / max(1, n_fins - 1))
            side = -1 if k % 2 == 0 else 1
            fin_w = max(1.1, (width - 3.4) * 0.5)
            fx = side * (width * 0.5 - fin_w * 0.5 - 0.15)
            add_m(vg, mf.box(fin_w, 2.95, 0.65).move(fx, deck_y - 0.10, fz), M, "teal_iron", collide="box")
            add_m(vg, mf.box(fin_w + 0.12, 0.14, 0.78).move(fx, deck_y + 2.84, fz), M, "brass", collide="box")

    if route:
        vg.route((0, deck_y, -L * 0.44), (0, deck_y, L * 0.44), width=max(1.8, min(2.8, width - 3.2)))


# ============================================================================
# 1. HERO LANDMARK: THE BAROMETER SPIRE (0, 0) — 4 tiers: 0, 12, 24, 36, 52 m
# ============================================================================

def build_barometer_spire(s, t, reg, M):
    g = s.group((0.0, 0.0, 0.0))

    # Ground Eye Plaza: stepped sandstone kerb (top y=0.14 m) + flagstone deck (top y=0.26 m) -> 0 coplanar!
    plaza_outer = mf.cylinder(37.8, 1.14, seg=16).move(0, -1.0, 0)
    tint_mesh(plaza_outer, seed=1, amt=0.03)
    add_m(g, plaza_outer, M, "sandstone_dark", collide="mesh")
    plaza_deck = mf.cylinder(35.5, 0.36, seg=16).move(0, -0.10, 0)  # top = +0.26 m!
    add_m(g, plaza_deck, M, "flagstone", collide="mesh")
    dais = mf.cylinder(11.5, 0.26, seg=16).move(0, 0.16, 0)         # top = +0.42 m (16 cm step!)
    add_m(g, dais, M, "cistern_tile", collide="mesh")
    reg.add(0, 0, 38.5, "spire_plaza")

    # Central Vertical Updraft Pad shooting straight up through open oculus to y=36 m Crown!
    add_plinth_pad(s, reg, (0.0, 0.42, 0.0), speed=27.5, radius=1.8, M=M)

    # Four colossal diagonal arched buttress legs (45, 135, 225, 315 deg — cardinal axes wide open!)
    for idx, deg in enumerate((45, 135, 225, 315)):
        lg = g.group((0, 0, 0), yaw=deg)
        # Buttress foot starts INSIDE plaza slab (y=0.05) -> grounded with zero void protrusion!
        add_m(lg, mf.box(5.4, 1.9, 7.6, bevel=0.08).move(0, 0.05, 27.5), M, "sandstone_dark", collide="box")
        leg1 = mf.beam((0, 0.4, 27.5), (0, 12.0, 20.5), 4.2, 3.8)
        leg2 = mf.beam((0, 11.6, 20.5), (0, 24.0, 13.8), 3.4, 3.0)
        leg3 = mf.beam((0, 23.6, 13.8), (0, 36.0, 8.2), 2.4, 2.2)
        for k, segm in enumerate((leg1, leg2, leg3)):
            tint_mesh(segm, seed=idx * 11 + k, amt=0.05, grad=((0.80, 0.80, 0.82), (1.02, 1.01, 0.99)))
            add_m(lg, segm, M, "sandstone", collide="box")
        # Climbable horizontal stone ribs on outer back of each leg
        for ly, lz in ((3.6, 25.4), (7.4, 23.2), (15.5, 18.4), (19.5, 16.2), (27.8, 12.0), (31.8, 10.1)):
            add_m(lg, mf.box(4.8 if ly < 13 else 3.7 if ly < 25 else 2.7, 0.44, 1.25).move(0, ly, lz + 1.15),
                  M, "sandstone_dark", collide="box")
        add_m(lg, mf.beam((0, 1.4, 29.2), (0, 11.8, 22.1), 0.55, 0.45), M, "teal_iron", collide="box")
        # Ground-level asymmetric cover walls radiating around the Plaza
        add_peek_wall(lg, (-5.5, 15.5), (5.5, 15.5), 0.26, 1.25, 0.65, M, seed=idx + 40, bevel=0.04)
        add_peek_wall(lg, (-8.5, 22.5), (-3.5, 20.0), 0.26, 2.85, 0.70, M, mat_key="sandstone_dark", seed=idx + 50)
        add_lantern(lg, (4.2, 0.26, 25.5), M, height=4.2, pool=(idx % 2 == 0), intensity=9.5, lrange=26.0)

    # LEVEL 1: RING GALLERY (y=12.0 m, octagonal ring r_in=14.2 .. r_out=23.6 m)
    ring1_outer = mf.regular_polygon(23.6, 8, phase=math.pi / 8)
    ring1_hole = mf.regular_polygon(14.2, 8, phase=math.pi / 8)
    add_m(g, mf.prism(ring1_outer, 0.85, holes=[ring1_hole], y0=11.15), M, "flagstone", collide="mesh")
    # Underside stone belt strictly below 11.15 -> 0 coplanar!
    r1_belt = mf.prism(mf.regular_polygon(24.1, 8, phase=math.pi / 8), 0.55,
                       holes=[mf.regular_polygon(22.4, 8, phase=math.pi / 8)], y0=10.62)
    add_m(g, r1_belt, M, "sandstone_dark", collide="mesh")
    # The south gallery carries a barometer-style display above the approach.
    for x in (-3.9, 3.9):
        add_m(g, mf.box(.40, 2.8, 1.55).move(x, 8.65, -22.65), M, "iron_dark", collide="box")
    s.scoreboard((0, 8.9, -23.49), 180, 11, height=3.2,
                 mat=M["teal_iron"], trim="#68d9d2")
    for k in range(8):
        if k % 2 == 0:
            continue
        pg = g.group((0, 12.0, 0), yaw=k * 45)
        add_m(pg, mf.box(8.5, 1.20, 0.45).move(0, -0.06, 14.3), M, "sandstone", collide="box")
        add_m(pg, mf.box(8.7, 0.14, 0.58).move(0, 1.12, 14.3), M, "brass", collide="box")
    for k in range(4):
        pg = g.group((0, 12.0, 0), yaw=k * 90 + 45)
        add_m(pg, mf.box(9.5, 1.26, 0.55).move(0, -0.06, 21.8), M, "sandstone", collide="box")
        add_m(pg, mf.box(3.4, 2.95, 0.70).move(-4.6, -0.06, 19.2), M, "teal_iron", collide="box")
        add_lantern(pg, (5.2, 0.0, 21.0), M, height=3.4, pool=(k % 2 == 1), intensity=8.5, lrange=22.0)

    # A pair of stone access ramps beside the cardinal viaducts joins the balcony
    # from outside its rim. The ramp and viaduct can be used independently.
    for direction in (-1, 1):
        x = direction * 7.4
        z = direction * 45.5
        foot = float(t.height_at(x, z))
        add_ramp_flight(s, (x, foot + 0.12, z), (x, 12.0, direction * 21.70),
                        4.0, M, t=t, route_on=s)

    # LEVEL 2: ANEMOMETER DECK (y=24.0 m, teal-iron ring r_in=7.6 .. r_out=15.6 m)
    add_m(g, mf.prism(mf.regular_polygon(15.6, 12), 0.75, holes=[mf.regular_polygon(7.6, 12)], y0=23.25),
          M, "teal_iron", collide="mesh")
    add_m(g, mf.prism(mf.regular_polygon(15.1, 12), 0.14, holes=[mf.regular_polygon(7.9, 12)], y0=23.98),
          M, "cedar", collide="mesh")
    # Four Iconic Tilted Vermilion-and-Brass Cyclone Scoop Vanes (solidly bolted to deck & mast -> 0 floating!)
    for k, deg in enumerate((0, 90, 180, 270)):
        vg = g.group((0, 24.0, 0), yaw=deg)
        # Mast embedded cleanly INTO the Anemometer deck (y=-0.35 -> y=+6.0, inside r=13.5 m!)
        add_m(vg, mf.box(0.58, 6.06, 0.58).move(0, -0.06, 13.5), M, "iron_dark", collide="box")
        # Angled cyclone vane blade grounded into a solid steel mounting cradle on the deck!
        add_m(vg, mf.box(4.6, 0.55, 0.80).rotate(y=18).move(1.2, -0.10, 13.4), M, "iron_dark", collide="box")
        blade = mf.box(4.6, 3.6, 0.36).rotate(x=-10, y=18).move(1.2, 0.30, 13.5)
        add_m(vg, blade, M, "sail_vermilion" if k % 2 == 0 else "sail_saffron", collide="box")
        add_m(vg, mf.beam((0, 2.9, 13.5), (3.1, 3.1, 12.8), 0.24, 0.24), M, "brass", collide="box")
        add_m(vg, mf.box(4.2, 1.24, 0.38).move(-3.6, -0.06, 13.3), M, "iron_dark", collide="box")
        add_m(vg, mf.box(0.46, 0.46, 0.46).move(0, 6.0, 13.5), M, "amber_glow", collide=None)

    # LEVEL 3: CROWN RING (y=36.0 m) + LIGHTNING FINIAL (y=36..55 m)
    add_m(g, mf.prism(mf.regular_polygon(9.5, 8, phase=math.pi / 8), 0.65,
                      holes=[mf.regular_polygon(5.3, 8, phase=math.pi / 8)], y0=35.35),
          M, "sandstone", collide="mesh")
    for k in range(4):
        cg = g.group((0, 36.0, 0), yaw=k * 90)
        add_m(cg, mf.box(4.6, 1.24, 0.42).move(0, -0.06, 8.6), M, "teal_iron", collide="box")
        add_m(cg, mf.box(4.8, 0.14, 0.54).move(0, 1.16, 8.6), M, "brass", collide="box")

    for deg in (45, 135, 225, 315):
        fg = g.group((0, 36.0, 0), yaw=deg)
        add_m(fg, mf.beam((0, -0.3, 8.2), (0, 15.2, 0.35), 0.65, 0.65), M, "iron_dark", collide="box")
    add_m(g, mf.torus(4.82, 0.34, seg=20, side=8).move(0, 42.5, 0), M, "brass", collide="mesh")
    add_m(g, mf.torus(2.23, 0.28, seg=16, side=8).move(0, 47.5, 0), M, "brass", collide="mesh")
    # Tilted storm gauges silhouette against the sky. The clear center stays above the updraft apex.
    for bank in (-24.0, 24.0):
        ring = mf.torus(5.2, 0.22, seg=30, side=6).rotate(z=bank).move(0, 43.5, 0)
        add_m(g, ring, M, "brass", collide="mesh", hung=True)
    add_m(g, mf.sphere(1.05, seg=12, rings=8).move(0, 51.4, 0), M, "amber_glow", collide=None)
    add_m(g, mf.cylinder(0.24, 3.6, seg=8, r_top=0.05).move(0, 51.8, 0), M, "brass", collide="mesh")

    # Loot caches on Eye Plaza, Ring Gallery, Anemometer Deck, Crown Ring
    for pos in [
        (-16.0, 0.30, 0.0), (16.0, 0.30, 0.0), (0.0, 0.30, 16.0), (0.0, 0.30, -16.0),
        (-19.0, 12.05, 0.0), (19.0, 12.05, 0.0), (0.0, 12.05, 19.0), (0.0, 12.05, -19.0),
        (-11.2, 24.16, 4.5), (11.2, 24.16, -4.5),
        (0.0, 36.05, 7.1),
    ]:
        s.loot(pos)


# ============================================================================
# 2. AUTHORED TEAM SPAWN DECKS WITH LAUNCH STRIPS (West T1 & East T2, y=24 m)
# ============================================================================

def build_team_deck(s, t, reg, M, side):
    """Authored Westward Gale-Deck (side=-1, Team 1) & Eastward Squall-Deck (side=+1, Team 2)."""
    cx = side * 166.0
    deck_y = 24.0
    inward_yaw = 90.0 if side < 0 else 270.0
    g = s.group((cx, 0.0, 0.0), yaw=inward_yaw)
    reg.add_rect(cx - 28, -42, cx + 28, 42, margin=2.0, tag=f"team_deck_{side}")

    is_west = (side < 0)
    wall_key = "sandstone" if is_west else "concrete"
    trim_key = "sandstone_dark" if is_west else "teal_iron"

    # 1. Main deck slab (top y=24.0 m) + inlaid cedar Launch Strip (top y=24.08 m -> 0 coplanar!)
    add_m(g, mf.slab(58.0, 48.0, 1.4).move(0, deck_y, 2.0), M, "flagstone", collide="box")
    add_m(g, mf.box(54.0, 0.20, 17.0).move(0, deck_y - 0.12, 17.0), M, "cedar", collide="box")
    strip_y = deck_y + 0.08

    # Grounded cliff-pier foundations (y=9.30 inside terrain -> y=22.80 inside deck slab -> 0 floating, 0 coplanar!)
    for bx in (-23.0, -8.5, 8.5, 23.0):
        for bz in (-16.0, 1.0, 18.0):
            pier = mf.box(4.6, 13.5, 5.2).move(bx, 9.30, bz)
            tint_mesh(pier, seed=int(abs(bx * 5 + bz * 11)) + (0 if is_west else 77), amt=0.05)
            add_m(g, pier, M, "sandstone_dark" if is_west else "concrete", collide="box")
    add_m(g, mf.box(56.0, 13.5, 4.0).move(0, 9.30, -20.0), M, "basalt_cliff", collide="box")

    # 2. Protected Cloister / Hangar Hall (z in [-21.5, +7.6], ceiling y=30.0..30.9 m)
    ceil_y = deck_y + 6.0
    add_m(g, mf.box(56.0, 0.9, 30.0).move(0, ceil_y, -6.8), M, trim_key, collide="box")
    add_m(g, mf.box(56.0, 6.2, 1.4).move(0, deck_y - 0.15, -21.2), M, wall_key, collide="box")
    for sx in (-27.4, 27.4):
        add_m(g, mf.box(1.4, 6.2, 30.0).move(sx, deck_y - 0.15, -6.8), M, wall_key, collide="box")

    # Inner Cloister Wall at z = +1.5 m (25 m central monolith + two 8.5 m portals at x = ±16.75)
    add_m(g, mf.box(25.0, 6.2, 1.3).move(0.0, deck_y - 0.15, 1.5), M, wall_key, collide="box")
    s.scoreboard(g.point((0, deck_y + 3.05, .50)), g.yaw(180), 11, height=3.15,
                 mat=M["teal_iron"], trim="#68d9d2")
    for sx in (-24.0, 24.0):
        add_m(g, mf.box(6.0, 6.2, 1.3).move(sx, deck_y - 0.15, 1.5), M, wall_key, collide="box")
    for px in (-16.75, 16.75):
        add_m(g, mf.box(8.8, 1.5, 1.5).move(px, deck_y + 4.65, 1.5), M, trim_key, collide="box")

    # Outer Storm-Baffle Curtain at z = +7.5 m (5.3 m wide breezeway, 14.4 m open central gateway!)
    for bx in (-17.1, 17.1):
        add_m(g, mf.box(19.8, 6.2, 1.3).move(bx, deck_y - 0.15, 7.5), M, wall_key, collide="box")
    add_m(g, mf.box(14.8, 1.4, 1.5).move(0.0, deck_y + 4.75, 7.5), M, trim_key, collide="box")

    # Recessed power conduits and storm door frames point each group into the
    # central breezeway. The two teams use the same clear widths and floor levels.
    lane_mat = "cedar" if is_west else "cistern_tile"
    frame_mat = "brass" if is_west else "teal_iron"
    signal = "amber_glow" if is_west else "mint_glow"
    signal_color = "#ffaa42" if is_west else "#68d9d2"
    for sign in (-1, 1):
        x = 16.75 * sign
        add_m(g, mf.slab(4.2, 19.8, .07).move(x, deck_y + .023, -5.3), M, lane_mat, collide=None)
        for dx in (-1.8, 1.8):
            add_m(g, mf.slab(.095, 18.4, .04).move(x+dx, deck_y + .048, -5.7), M, frame_mat, collide=None)
        add_m(g, mf.box(8.10, .24, .40).move(x, deck_y + 4.45, .76), M, frame_mat, collide="mesh")
        add_m(g, mf.box(5.4, .085, .105).move(x, deck_y + 4.51, .525), M, signal, collide=None)
        for dx in (-4.03, 4.03):
            add_m(g, mf.box(.27, 4.49, .34).move(x+dx, deck_y - .035, .80), M, frame_mat, collide="mesh")
        add_m(g, mf.slab(16.3, 1.55, .07).move(sign * 8.35, deck_y + .031, 4.48), M, lane_mat, collide=None)
        # A raised, open arrowhead faces the turn from behind the storm baffle.
        arrow_x = sign * 14.75
        for dz in (-.48, .48):
            start = (arrow_x + sign * .65, deck_y + 2.45 + dz, 6.82)
            end = (arrow_x, deck_y + 2.45, 6.82)
            add_m(g, mf.beam(start, end, .075, .075), M, signal, collide=None)
        g.light((x, deck_y + 3.8, 1.0), signal_color, intensity=7.5, range=17.0)
    add_m(g, mf.slab(2.5, 4.25, .06).move(0, deck_y + .034, 6.55), M, lane_mat, collide=None)

    # Marked chicane passages
    g.route((-16.75, deck_y, -8.0), (-16.75, deck_y, 4.5), width=6.0)
    g.route((16.75, deck_y, -8.0), (16.75, deck_y, 4.5), width=6.0)
    g.route((-16.75, deck_y, 4.5), (0.0, deck_y, 4.5), width=3.8)
    g.route((16.75, deck_y, 4.5), (0.0, deck_y, 4.5), width=3.8)
    g.route((0.0, deck_y, 4.5), (0.0, strip_y, 13.5), width=8.0)

    # Distinct Roof Silhouettes (West Monastery Gables vs East Iron Hangar Louvres & Masts!)
    if is_west:
        for gx in (-17.0, 0.0, 17.0):
            add_m(g, mf.roof_gable(16.2, 28.5, 4.4, overhang=0.5).move(gx, ceil_y + 0.85, -6.8),
                  M, "sail_vermilion", collide="mesh")
        add_m(g, mf.box(5.2, 7.5, 5.2, bevel=0.06).move(0, ceil_y + 0.8, -14.0), M, "sandstone", collide="box")
        add_m(g, mf.roof_hip(6.2, 6.2, 3.2, overhang=0.4).move(0, ceil_y + 8.2, -14.0), M, "sail_saffron", collide="mesh")
    else:
        for gz in (-15.0, -6.5, 2.0):
            # Continuous seated beam + 5 stanchions reaching into tilted iron storm-deflector louvre -> 0 floating!
            for px in (-24.5, -12.0, 0.0, 12.0, 24.5):
                add_m(g, mf.box(0.85, 3.2, 0.85).move(px, ceil_y + 0.6, gz), M, "iron_dark", collide="box")
            add_m(g, mf.box(51.0, 0.55, 1.0).move(0, ceil_y + 2.35, gz), M, "iron_dark", collide="box")
            louver = mf.box(52.0, 0.65, 5.8).rotate(x=-14).move(0, ceil_y + 2.55, gz)
            add_m(g, louver, M, "teal_iron", collide="box", hung=True)
        # Twin signal-gold barometer masts with bolted cross-spokes inside the halo rings -> 0 floating!
        for mx in (-18.0, 18.0):
            add_m(g, mf.cylinder(0.65, 9.5, seg=8, r_top=0.35).move(mx, ceil_y + 0.7, -12.0), M, "iron_dark", collide="mesh")
            add_m(g, mf.torus(2.0, 0.24, seg=14, side=6).move(mx, ceil_y + 8.5, -12.0), M, "brass", collide="mesh")
            add_m(g, mf.box(4.0, 0.26, 0.26).move(mx, ceil_y + 8.37, -12.0), M, "brass", collide="box")
            add_m(g, mf.box(0.26, 0.26, 4.0).move(mx, ceil_y + 8.37, -12.0), M, "brass", collide="box")

    for lx in (-16.0, 0.0, 16.0):
        add_lantern(g, (lx, deck_y, -18.5), M, height=3.8, pool=True, intensity=9.0, lrange=24.0)
    for lx in (-9.0, 9.0):
        add_lantern(g, (lx, strip_y, 11.0), M, height=3.6, pool=True, intensity=8.5, lrange=22.0)

    # 3. OPEN LAUNCH STRIP: 3 Level Vertical Boost Pads + Glide-Off Aprons!
    for px in (-17.5, 0.0, 17.5):
        wx, wy, wz = g.point((px, strip_y, 19.5))
        add_plinth_pad(s, reg, (wx, wy, wz), speed=26.0, radius=1.65, M=M)
        for kside in (-1, 1):
            add_m(g, mf.box(0.36, 0.55, 6.0).move(px + kside * 4.2, strip_y - 0.05, 19.5), M, "teal_iron", collide="box")
            add_m(g, mf.box(0.22, 0.14, 5.2).move(px + kside * 4.2, strip_y + 0.50, 19.5), M, "amber_glow", collide=None)
    for kx in (-8.8, 8.8):
        add_m(g, mf.box(7.0, 0.45, 0.45).move(kx, strip_y - 0.04, 25.4), M, "sandstone_dark", collide="box")

    # 4. Dual Smooth Walkable Flank Ramp Descents (0 coplanar butt joints!)
    for fside in (-1, 1):
        # Flank apron cleanly butts against x=±29.0 (starts at 29.04, width 4.0 -> x in [29.04, 33.04]!)
        add_m(g, mf.slab(4.0, 6.0, 0.55).move(fside * 31.04, deck_y, 18.0), M, "flagstone", collide="box")
        add_m(g, mf.box(3.4, 14.3, 4.4).move(fside * 31.04, 9.30, 18.0), M, "sandstone_dark", collide="box")
        land_x, land_z = fside * 31.5, 1.0
        add_m(g, mf.box(6.4, 7.65, 6.4).move(land_x, 9.30, land_z), M, "sandstone_dark", collide="box")
        add_m(g, mf.slab(6.8, 6.8, 0.40).move(land_x, 17.0, land_z), M, "flagstone", collide="box")
        # Upper ramp: from apron south edge (z=14.96, y=24.0) -> landing north edge (z=4.44, y=17.0) -> run 10.5? Make land_z=-2.0 (run 13.5 m!)
        # Actually use land_z = -2.0 cleanly right here:
        # Wait: let's adjust the landing above to land_z = 0.0 and start ramp at z=14.96 -> z=3.44 = 11.52 m (31 deg, clean!)
        # Let's place mid-landing at z=0.0? Already placed at z=1.0 -> run = 14.96 - 4.44 = 10.52 m -> slope = atan(7/10.52)=33.6 deg (<45 deg, walkable!).
        add_ramp_flight(g, (fside * 31.04, deck_y, 14.96), (land_x, 17.0, 4.44), 3.8, M, t=t, route_on=g)
        wx_end, _, wz_end = g.point((fside * 51.0, 0, 1.0))
        gy_end = float(t.height_at(wx_end, wz_end))
        add_ramp_flight(g, (fside * 34.94, 17.0, 1.0), (fside * 51.0, gy_end, 1.0), 3.8, M, t=t, route_on=g)

    # 5. Twelve Team Spawns inside the Protected Cloister Hall
    team_num = 1 if side < 0 else 2
    left_portal = (-16.75, 1.5)
    right_portal = (16.75, 1.5)
    spawn_specs = [
        (-16.5, -14.0, left_portal), (-12.5, -14.0, left_portal), (-8.5, -14.0, left_portal),
        (-16.5, -9.0, left_portal),  (-12.5, -9.0, left_portal),  (-8.5, -9.5, left_portal),
        (8.5, -14.0, right_portal),  (12.5, -14.0, right_portal), (16.5, -14.0, right_portal),
        (8.5, -9.5, right_portal),   (12.5, -9.0, right_portal),  (16.5, -9.0, right_portal),
    ]
    for sx, sz, (tx, tz) in spawn_specs:
        lyaw = math.degrees(math.atan2(tx - sx, tz - sz))
        g.team_spawn(team_num, (sx, deck_y + 0.05, sz), yaw=lyaw)

    # 6. Six symmetric loot caches on each team's deck / breezeway / strip
    for lx, ly, lz in [
        (-16.5, deck_y + 0.05, -3.5), (16.5, deck_y + 0.05, -3.5),
        (-12.0, deck_y + 0.05, 4.5),  (12.0, deck_y + 0.05, 4.5),
        (-9.0, strip_y + 0.05, 14.0), (9.0, strip_y + 0.05, 14.0),
    ]:
        g.loot((lx, ly, lz))


# ============================================================================
# 3. NORTH POI: SAIL-HARP VIADUCT ("Red Sails", (-8, +122))
# ============================================================================

def build_north_sail_harp(s, t, reg, M):
    base_y = 4.0
    g = s.group((-8.0, 0.0, 122.0), yaw=0.0)
    reg.add(-8.0, 122.0, 46.0, "north_sail_harp")

    # Stepped sandstone catchment plaza covering ALL 3 sail towers cleanly (x in [-48, +48], z in [-22, +24])
    add_m(g, mf.slab(88.0, 44.0, 1.2).move(2.0, base_y, 2.0), M, "flagstone", collide="box")

    towers = [
        (-30.0, 6.0, 14.0, 11.0, 10.0, 13.0, "sail_vermilion", 12.0),
        (2.0,  12.0, 20.0, 13.0, 11.0, 15.0, "sail_vermilion", -6.0),
        (34.0,  2.0, 16.0, 11.0, 10.0, 13.0, "sail_saffron", -18.0),
    ]
    for idx, (tx, tz, dy, w, d, sail_h, sail_key, syaw) in enumerate(towers):
        tg = g.group((tx, 0.0, tz), yaw=syaw)
        # Four corner piers starting INSIDE the y=4.0 plaza slab (y=3.80) and stopping INSIDE the y=dy top slab (dy-0.25)!
        pier_h = (dy - 0.25) - 3.80
        for sx in (-w * 0.5 + 1.3, w * 0.5 - 1.3):
            for sz in (-d * 0.5 + 1.3, d * 0.5 - 1.3):
                col = mf.box(2.5, pier_h, 2.5).move(sx, 3.80, sz)
                tint_mesh(col, seed=idx * 23 + int(abs(sx + sz)), amt=0.05)
                add_m(tg, col, M, "sandstone", collide="box")
        # Mid timber mezzanine overlapping the 4 corner piers cleanly (0 floating!)
        mid_y = base_y + 5.5
        add_m(tg, mf.slab(w - 0.6, d - 0.6, 0.35).move(0, mid_y, 0), M, "cedar", collide="box", hung=True)
        add_m(tg, mf.slab(w + 0.20, d + 0.20, 0.38).move(0, mid_y - 0.27, 0), M, "timber_dark", collide="box")
        # Top deck slab at y=dy
        add_m(tg, mf.slab(w + 1.2, d + 1.2, 0.65).move(0, dy, 0), M, "flagstone", collide="box")
        # Keep the northeast corner of the highest parapet open to the switchback.
        north_rail = (-w * .5, 2.45 if idx == 1 else w * .5)
        rail_length = north_rail[1] - north_rail[0]
        rail_center = (north_rail[0] + north_rail[1]) * .5
        add_m(tg, mf.box(rail_length, 1.24, .45).move(rail_center, dy - .04, d*.5), M, "sandstone_dark")
        for sx in (-w * 0.5, w * 0.5):
            add_m(tg, mf.box(0.45, 1.24, d * 0.65).move(sx, dy - 0.04, 1.0), M, "sandstone", collide="box")
        # Iconic billowing Wind-Harp Sail Frame
        add_sail_frame(tg, (0, dy, d * 0.35), 0.0, w * 0.85, sail_h, M, sail_key=sail_key, embed=0.25)
        add_lantern(tg, (-w * 0.38, dy, -d * 0.38), M, height=3.6, pool=(idx == 1), intensity=9.0, lrange=24.0)
        # Loot cleanly on top deck and open ground chamber (plaza slab top = 4.0 m!)
        tg.loot((0.0, dy + 0.05, -1.5))
        tg.loot((0.0, base_y + 0.05, 0.0))

    # Sweeping Stone Bridges linking West -> Center -> East Sail Towers (butt-jointed cleanly outside tower footprints!)
    add_arches_span(s, (-32.0, 129.0), (-12.8, 132.5), 14.0, 4.8, M, t, piers=2, cover_fins=False, route=True)
    add_arches_span(s, (1.5, 132.0), (20.2, 125.5), 16.0, 4.8, M, t, piers=2, cover_fins=False, route=True)
    # Switchback from the west bridge to the high tower, outside its roof shadow.
    add_m(s, mf.slab(4.5, 5.2, 0.55).move(-12.8, 14.0, 132.5), M, "flagstone", collide="box")
    add_m(s, mf.box(3.8, 10.0, 3.8).move(-12.8, 3.80, 132.5), M, "sandstone_dark", collide="box")
    add_m(s, mf.slab(4.5, 10.2, 0.48).move(-12.8, 14.08, 138.9), M, "flagstone", collide="box")
    add_m(s, mf.box(2.9, 10.0, 2.9).move(-12.8, 3.72, 141.7), M, "sandstone_dark")
    add_ramp_flight(s, (-12.8, 14.08, 144.0), (-2.04, 20.02, 144.0), 3.2, M, t=t, route_on=s)
    add_m(s, mf.slab(4.0, 5.6, 0.52).move(0, 20.08, 142.0), M, "flagstone", collide="box")
    add_m(s, mf.box(1.9, 16.05, 1.8).move(-.5, 3.72, 143.8), M, "sandstone_dark")
    s.route((-1.12, 20.08, 143.5), (-1.12, 20.0, 138.95), width=1.55)

    # Walkable stone ramp from plaza ground (y=4.0) up to West Tower deck (y=14.0) (run 18 m -> 29 deg!)
    add_ramp_flight(g, (-30.0, base_y, -17.5), (-30.0, 14.0, 0.3), 4.0, M, t=t, route_on=g)

    # Vertical Updraft Launch Pad on front plaza apron
    add_plinth_pad(s, reg, (-8.0, base_y, 100.0), speed=23.0, radius=1.55, M=M)
    add_plinth_station(s, reg, (-24.0, base_y, 108.0), M)

    add_peek_wall(g, (-18.0, -8.0), (-6.0, -6.0), base_y, 1.26, 0.60, M, seed=101, bevel=0.04)
    add_peek_wall(g, (8.0, -10.0), (20.0, -6.0), base_y, 1.26, 0.60, M, seed=102, bevel=0.04)
    add_peek_wall(g, (-16.0, 14.0), (-8.0, 16.0), base_y, 2.80, 0.65, M, mat_key="sandstone_dark", seed=103)
    add_peek_wall(g, (12.0, 12.0), (22.0, 10.0), base_y, 2.80, 0.65, M, mat_key="teal_iron", seed=104)


# ============================================================================
# 4. SOUTH POI: SLUICE CISTERNS ("Teal Sluice") + WARMUP OVERLOOK
# ============================================================================

def build_south_sluice_cisterns(s, t, reg, M):
    base_y = 2.0
    g = s.group((0.0, 0.0, -124.0), yaw=0.0)
    reg.add(0.0, -124.0, 46.0, "south_sluice")

    # Stepped lower spillway apron (y=2.0 m)
    add_m(g, mf.slab(84.0, 38.0, 1.2).move(4.0, base_y, 12.0), M, "flagstone", collide="box")

    # Recessed framed rainwater cistern pool (water y=-0.65 m, >= 12 m from all markers)
    add_m(s, mf.plane(60.0, 14.0, segs=4).move(5.0, -0.65, -141.0), M, "rain_water", collide=None)
    s.water_material(M["rain_water"])
    add_m(s, mf.slab(62.0, 16.0, 0.8).move(5.0, -1.65, -141.0), M, "cistern_tile", collide="box")
    for kz in (-133.5, -148.5):
        add_m(s, mf.box(64.0, 3.8, 1.4).move(5.0, -1.7, kz), M, "sandstone_dark", collide="box")
    for kx in (-26.5, 36.5):
        add_m(s, mf.box(1.4, 3.8, 16.0).move(kx, -1.7, -141.0), M, "sandstone_dark", collide="box")
    add_m(s, mf.slab(68.0, 14.0, 1.2).move(5.0, 2.5, -156.0), M, "flagstone", collide="box")

    # ---- WARM-UP OVERLOOK PROMENADE: Open 22 x 18 m terrace at (0, 14.0, -108) facing NORTH! ----
    wu_y, wu_z = 14.0, -108.0
    add_m(s, mf.slab(22.0, 18.0, 0.85).move(0.0, wu_y, wu_z), M, "flagstone", collide="box")
    # Four piers starting INSIDE the y=2.0 apron slab (y=1.80) and stopping INSIDE the y=14.0 slab (y=13.70)!
    for sx in (-8.5, 8.5):
        for sz in (-114.5, -101.5):
            add_m(s, mf.box(2.6, 11.9, 2.6).move(sx, 1.80, sz), M, "sandstone", collide="box")
    # Tiled drainage grooves and step-through parapets frame the ascent toward the Spire.
    for side in (-1, 1):
        x = side * 5.2
        add_m(s, mf.slab(1.35, 14.5, 0.075).move(x, wu_y + .024, wu_z - .3), M, "cistern_tile", collide="box")
        add_m(s, mf.slab(.18, 14.5, .08).move(x - .71, wu_y + .044, wu_z - .3), M, "brass", collide="box")
        add_m(s, mf.slab(.18, 14.5, .08).move(x + .71, wu_y + .044, wu_z - .3), M, "brass", collide="box")
        add_m(s, mf.box(4.2, 1.30, .55).move(side * 7.15, wu_y - .10, wu_z + 8.55),
              M, "sandstone_dark", collide="box")
    for sx in (-9.6, 9.6):
        add_lantern(s, (sx, wu_y, wu_z + 7.6), M, height=3.4, pool=True, intensity=8.5, lrange=22.0)
    s.warmup((0.0, wu_y + 0.05, wu_z), yaw=0.0)
    reg.add(0.0, wu_z, 12.0, "warmup_overlook")

    # West Floodgate Bastion (-34, -124, deck y=14.0 m)
    wg = s.group((-34.0, 0.0, -124.0), yaw=8.0)
    for sx in (-6.5, 6.5):
        for sz in (-6.5, 6.5):
            add_m(wg, mf.box(2.8, 11.9, 2.8).move(sx, 1.80, sz), M, "sandstone", collide="box")
    add_m(wg, mf.slab(16.5, 16.5, 0.75).move(0, 14.0, 0), M, "flagstone", collide="box")
    add_m(wg, mf.box(12.0, 3.6, 0.55).move(0, 13.90, -6.8), M, "teal_iron", collide="box")
    add_m(wg, mf.box(12.6, 0.45, 5.5).move(0, 17.45, -4.4), M, "teal_iron", collide="box", hung=True)
    for sx in (-5.6, 5.6):
        add_m(wg, mf.box(0.55, 3.80, 0.55).move(sx, 13.90, -2.0), M, "iron_dark", collide="box")
    add_m(wg, mf.box(9.5, 1.25, 0.45).move(0, 13.94, 7.6), M, "sandstone_dark", collide="box")
    wg.loot((0.0, 14.05, 1.5))
    wg.loot((0.0, base_y + 0.05, 0.0))

    # East High Floodgate Tower (+40, -124, decks y=14.0 & 22.0 m)
    eg = s.group((40.0, 0.0, -124.0), yaw=-10.0)
    for sx in (-6.5, 6.5):
        for sz in (-6.5, 6.5):
            # Grounded inside apron slab (y=1.80), rising INSIDE upper deck slab (y=21.85)!
            add_m(eg, mf.box(2.8, 20.05, 2.8).move(sx, 1.80, sz), M, "sandstone", collide="box")
    add_m(eg, mf.slab(16.5, 16.5, 0.75).move(0, 14.0, 0), M, "flagstone", collide="box")
    add_m(eg, mf.slab(15.2, 15.2, 0.65).move(0, 22.0, 0), M, "teal_iron", collide="box")
    # Giant bronze sluice gate wheel bolted cleanly to the north face!
    add_m(eg, mf.torus(3.2, 0.34, seg=18, side=8).rotate(x=90).move(0, 18.2, 7.8), M, "brass", collide="mesh")
    add_m(eg, mf.box(6.4, 0.36, 0.42).move(0, 18.02, 7.7), M, "iron_dark", collide="box")
    add_m(eg, mf.box(0.36, 6.4, 0.42).move(0, 15.0, 7.7), M, "iron_dark", collide="box")
    add_m(eg, mf.box(10.0, 1.25, 0.45).move(0, 21.94, 6.8), M, "sandstone_dark", collide="box")
    add_m(eg, mf.box(4.5, 2.85, 0.55).move(-4.5, 21.94, -3.5), M, "teal_iron", collide="box")
    add_lantern(eg, (5.5, 22.0, 5.5), M, height=3.6, pool=True, intensity=9.0, lrange=24.0)
    eg.loot((0.0, 22.05, 1.5))
    eg.loot((0.0, 14.05, 1.0))

    # Sweeping Stone Bridges linking Overlook (y=14) to West Bastion & East Tower (butt-jointed cleanly!)
    add_arches_span(s, (-25.5, -120.0), (-11.1, -110.5), 14.0, 4.8, M, t, piers=2, cover_fins=False, route=True)
    add_arches_span(s, (11.1, -110.5), (31.5, -120.0), 14.0, 4.8, M, t, piers=2, cover_fins=False, route=True)
    # Clean 24 m walkable ramp from West Bastion (-34, 14, -115.6) down to lower apron (-34, 2.0, -91.5) (26.5 deg!)
    add_ramp_flight(s, (-34.0, 14.0, -115.6), (-34.0, base_y, -91.5), 4.2, M, t=t, route_on=s)

    add_plinth_pad(s, reg, (18.0, base_y, -94.0), speed=23.5, radius=1.55, M=M)
    add_plinth_station(s, reg, (-18.0, base_y, -100.0), M)

    add_peek_wall(s, (-8.0, -98.0), (6.0, -96.0), base_y, 1.26, 0.60, M, seed=201, bevel=0.04)
    add_peek_wall(s, (-24.0, -118.0), (-14.0, -114.0), base_y, 2.75, 0.65, M, mat_key="teal_iron", seed=202)
    add_peek_wall(s, (14.0, -118.0), (24.0, -114.0), base_y, 2.75, 0.65, M, mat_key="sandstone_dark", seed=203)
    s.loot((0.0, base_y + 0.05, -120.0))
    s.loot((24.0, base_y + 0.05, -108.0))
    s.loot((5.0, 2.55, -156.0))


# ============================================================================
# 5. FOUR ASYMMETRIC MID-COMPOUNDS (NW, SW, NE, SE)
# ============================================================================

def build_nw_windmill_bastion(s, t, reg, M):
    """NW (-88, +72): Cylindrical Sandstone Windmill Drum Tower (y=20 m) + Crescent Courtyard (y=6 m)."""
    cx, cz, by = -88.0, 72.0, 6.0
    g = s.group((cx, 0.0, cz), yaw=35.0)
    reg.add(cx, cz, 30.0, "nw_windmill")

    add_m(g, mf.cylinder(22.5, 1.4, seg=16).move(0, by - 1.4, 0), M, "flagstone", collide="mesh")

    tg = g.group((-4.0, 0.0, 4.0))
    for k in range(4):
        ag = tg.group((0, 0, 0), yaw=k * 90 + 45)
        add_m(ag, mf.box(2.6, 5.2, 2.6).move(0, by - 0.20, 5.2), M, "sandstone_dark", collide="box")
    drum = mf.lathe([(6.6, 10.5), (6.1, 19.6), (6.7, 20.0), (6.7, 20.4), (5.8, 20.4), (5.8, 19.8)], seg=12)
    tint_mesh(drum, seed=301, amt=0.05)
    add_m(tg, drum, M, "sandstone", collide="mesh")
    add_m(tg, mf.cylinder(6.0, 0.5, seg=12).move(0, 19.52, 0), M, "cedar", collide="mesh")

    # Windmill Hub embedded deeply INTO the sandstone drum wall (z = -4.5 .. -7.3 -> 0 floating!)
    add_m(tg, mf.cylinder(1.1, 2.8, seg=10).rotate(x=90).move(0, 16.5, -7.3), M, "brass", collide="mesh")
    for k, ang in enumerate((25, 115, 205, 295)):
        span_len = 8.2 if k != 2 else 4.5
        rad = math.radians(ang)
        p1 = (span_len * math.sin(rad), 16.5 + span_len * math.cos(rad), -7.1)
        add_m(tg, mf.beam((0, 16.5, -7.1), p1, 0.34, 0.28), M, "timber_dark", collide="box")
        if k in (0, 1, 3):
            p_a = (span_len * 0.32 * math.sin(rad), 16.5 + span_len * 0.32 * math.cos(rad), -7.25)
            p_b = (span_len * 0.94 * math.sin(rad), 16.5 + span_len * 0.94 * math.cos(rad), -7.25)
            add_m(tg, mf.beam(p_a, p_b, 1.35, 0.18), M, "sail_vermilion", collide="box")

    # Mid terrace balcony at y=12.5 m + grounded support piers (start inside slab y=5.80, stop inside balcony y=12.30!)
    add_m(tg, mf.slab(9.5, 6.5, 0.45).move(7.5, 12.5, -2.0), M, "flagstone", collide="box")
    add_m(tg, mf.box(2.0, 6.5, 2.0).move(10.5, by - 0.20, -3.5), M, "sandstone_dark", collide="box")
    add_m(tg, mf.box(2.0, 6.5, 2.0).move(10.5, by - 0.20, 0.5), M, "sandstone_dark", collide="box")
    add_ramp_flight(tg, (10.5, by, -17.5), (10.5, 12.5, -5.28), 3.4, M, route_on=tg, ground_sub=False, route_width=1.55)

    add_peek_wall(g, (-17.0, -6.0), (-8.0, -14.0), by, 1.28, 0.65, M, seed=302, bevel=0.04)
    add_peek_wall(g, (-2.0, -16.0), (7.0, -14.0), by, 2.85, 0.65, M, mat_key="sandstone_dark", seed=303)
    add_peek_wall(g, (16.0, 4.0), (12.0, 15.0), by, 1.28, 0.60, M, seed=304)

    # Walk-in timber storm-supply shed (sunk 0.06 m into floor slab so mf.wall bottom face never breaks doorway routes!)
    add_m(g, mf.room(8.5, 6.5, 3.66, 0.30, doors=[("s", 0.0, 3.2, 2.5), ("e", 0.0, 2.8, 2.5)], floor=False).move(-12.0, by - 0.06, 10.0),
          M, "cedar", collide="mesh")
    add_m(g, mf.roof_flat(9.0, 7.0, parapet=0.95).move(-12.0, by + 3.60, 10.0), M, "sandstone_dark", collide="box")
    g.route((-12.0, by, 5.2), (-12.0, by, 10.2), width=2.2)

    add_lantern(g, (2.5, by, -13.2), M, height=3.8, pool=True, intensity=8.5, lrange=22.0)
    wx, wy, wz = g.point((15.0, by, -8.5))
    add_plinth_pad(s, reg, (wx, wy, wz), speed=22.0, radius=1.5, M=M)
    # Compact crate cluster (3 crates instead of heavy prefab stack to keep box budget lean)
    for cxo, czo, cs, cyw in ((-9.2, -7.2, 1.35, 12), (-7.6, -7.8, 1.15, -18), (-8.6, -7.5, 1.05, 35)):
        cy_base = by if cs > 1.1 else by + 1.33
        add_m(g, mf.box(cs, cs, cs).rotate(y=cyw).move(cxo, cy_base - 0.02, czo), M, "cedar", collide="box")
    tg.loot((0.0, 20.05, 0.0))
    tg.loot((7.5, 12.55, -2.0))
    g.loot((0.0, by + 0.05, -9.0))
    g.loot((-12.0, by + 3.65, 10.0))


def build_sw_fogbell_terraces(s, t, reg, M):
    """SW (-86, -68): Vaulted Bronze Storm-Bell Belfry (y=18.2 m) + Stepped Terraces + Collapsed Aqueduct Ramp."""
    cx, cz, by = -86.0, -68.0, 4.0
    g = s.group((cx, 0.0, cz), yaw=-28.0)
    reg.add(cx, cz, 30.0, "sw_fogbell")

    add_m(g, mf.slab(44.0, 40.0, 1.4).move(0, by, 0), M, "flagstone", collide="box")
    t2_y = by + 3.6
    add_m(g, mf.box(26.0, 3.8, 22.0).move(-5.0, by - 0.20, -5.0), M, "sandstone", collide="box")
    add_m(g, mf.slab(25.4, 21.4, 0.16).move(-5.0, t2_y + 0.08, -5.0), M, "flagstone", collide="box")
    t2_top = t2_y + 0.08

    t3_y = t2_top + 3.52
    add_m(g, mf.box(16.0, 3.72, 14.0).move(-8.0, t2_top - 0.20, -7.0), M, "sandstone_dark", collide="box")
    add_m(g, mf.slab(15.4, 13.4, 0.16).move(-8.0, t3_y + 0.08, -7.0), M, "flagstone", collide="box")
    t3_top = t3_y + 0.08

    # Butt-jointed ramps linking Tier 1 -> Tier 2 -> Tier 3
    add_ramp_flight(g, (17.5, by, -5.0), (8.04, t2_top, -5.0), 4.2, M, route_on=g, ground_sub=False)
    add_ramp_flight(g, (9.0, t2_top, 2.8), (0.04, t3_top, -1.0), 3.2, M, route_on=g, ground_sub=False)
    add_m(g, mf.slab(3.8, 4.5, 0.45).move(9.0, t2_top, 2.8), M, "flagstone", collide="box", hung=True)
    add_ramp_flight(g, (11.0, by, 17.0), (4.0, t2_top, 6.04), 3.2, M, wall_key="sandstone", route_on=g, ground_sub=False)

    # Vaulted Storm-Bell Belfry Pavilion on Tier 3 (columns start inside Tier 3, penetrate upper cedar deck -> 0 floating!)
    bg = g.group((-8.0, t3_top, -7.0))
    for sx in (-4.8, 4.8):
        for sz in (-4.2, 4.2):
            add_m(bg, mf.box(1.5, 7.10, 1.5).move(sx, -0.20, sz), M, "sandstone", collide="box")
    add_m(bg, mf.slab(12.2, 11.0, 0.60).move(0, 7.0, 0), M, "cedar", collide="box", hung=True)
    for sx in (-3.6, 3.6):
        add_m(bg, mf.beam((sx, 6.85, -2.4), (sx, 12.2, 0.0), 0.42, 0.42), M, "timber_dark", collide="box")
        add_m(bg, mf.beam((sx, 6.85, 2.4), (sx, 12.2, 0.0), 0.42, 0.42), M, "timber_dark", collide="box")
    add_m(bg, mf.box(8.4, 0.55, 0.65).move(0, 11.9, 0.0), M, "iron_dark", collide="box")
    add_m(bg, mf.cylinder(0.24, 1.8, seg=8).move(0, 10.4, 0.0), M, "iron_dark", collide="mesh")
    bell = mf.lathe([(1.85, 0.0), (1.45, 0.6), (1.15, 1.8), (0.95, 2.4), (0.4, 2.7), (0.0, 2.7)], seg=12).move(0, 8.2, 0.0)
    add_m(bg, bell, M, "brass", collide="mesh")
    add_m(bg, mf.box(9.5, 1.22, 0.42).move(0, 6.94, 5.1), M, "sandstone", collide="box")
    add_m(bg, mf.box(4.5, 1.22, 0.42).move(-3.0, 6.94, -5.1), M, "sandstone", collide="box")

    add_peek_wall(g, (-16.0, 12.0), (-4.0, 14.0), by, 1.26, 0.60, M, seed=401, bevel=0.04)
    add_peek_wall(g, (12.5, 17.8), (20.0, 12.5), by, 2.85, 0.65, M, mat_key="teal_iron", seed=402)
    add_peek_wall(g, (-16.0, 3.0), (-6.0, 5.0), t2_top, 1.25, 0.55, M, seed=403)
    add_lantern(g, (12.0, by, 4.0), M, height=3.8, pool=True, intensity=8.5, lrange=22.0)
    wx, wy, wz = g.point((-12.0, by, 14.5))
    add_plinth_station(s, reg, (wx, wy, wz), M)

    bg.loot((0.0, 7.05, 2.5))
    g.loot((-8.0, t3_top + 0.05, -7.0))  # center of Tier 3 undercroft (wide clear of all 4 belfry piers!)
    g.loot((4.0, t2_top + 0.05, -11.0))
    g.loot((12.0, by + 0.05, -12.0))


def build_ne_anvil_crane_yard(s, t, reg, M):
    """NE (+88, +68): Cantilevered Teal-Iron Derrick Crane (y=22 m) + Twin Walk-In Sandstone Workshops."""
    cx, cz, by = 88.0, 68.0, 6.0
    g = s.group((cx, 0.0, cz), yaw=-22.0)
    reg.add(cx, cz, 30.0, "ne_crane")

    add_m(g, mf.slab(46.0, 42.0, 1.4).move(0, by, 0), M, "flagstone", collide="box")

    # Workshop A (sunk 0.06 m into plaza slab so mf.wall bottom face never blocks doors!)
    add_m(g, mf.room(13.0, 10.0, 4.26, 0.35, doors=[("n", 0.0, 3.4, 2.6), ("w", 0.0, 3.2, 2.6)],
                     windows=[("s", -2.5, 2.2, 1.3, 1.2), ("e", 0.0, 2.4, 1.3, 1.2)], floor=False).move(-10.0, by - 0.06, -9.0),
          M, "sandstone", collide="mesh")
    roof_y = by + 4.20
    add_m(g, mf.slab(13.6, 10.6, .25).move(-10.0, roof_y, -9.0), M, "sandstone_dark")
    for z in (-14.16, -3.84):
        add_m(g, mf.box(13.58, 1.22, .25).move(-10.0, roof_y-.04, z), M, "sandstone_dark")
    add_m(g, mf.box(.25, 1.22, 10.05).move(-16.66, roof_y-.04, -9.0), M, "sandstone_dark")
    for a, b in ((-14.04, -9.25), (-4.95, -3.97)):
        add_m(g, mf.box(.25, 1.22, b-a).move(-3.34, roof_y-.04, (a+b)/2), M, "sandstone_dark")
    add_m(g, mf.slab(4.39, 3.2, .50).move(-.99, roof_y+.05, -5.58), M, "flagstone")
    add_m(g, mf.box(1.25, 3.87, 1.25).move(-1.0, by-.10, -5.4), M, "sandstone")
    g.route((-.95, roof_y+.05, -6.0), (-7.1, roof_y, -6.0), width=1.95)
    g.route((-10.0, by, -1.5), (-10.0, by, -8.5), width=2.4)
    g.route((-18.5, by, -9.0), (-11.0, by, -9.0), width=2.4)
    add_ramp_flight(g, (-1.0, by, -17.5), (-1.0, roof_y, -7.2), 3.4, M, route_on=g, ground_sub=False, route_width=1.55)
    g.route((-1.0, roof_y-.14, -7.55), (-1.0, roof_y+.05, -6.0), width=1.45)

    # Workshop B (2-storey walk-in, sunk 0.06 m; upper floor slab sits cleanly inside wall envelope -> 0 floating!)
    add_m(g, mf.room(12.0, 11.0, 4.26, 0.35, doors=[("s", 0.0, 3.4, 2.6), ("w", 0.0, 3.2, 2.6)],
                     windows=[("n", 0.0, 2.6, 1.4, 1.2), ("e", 0.0, 2.4, 1.4, 1.2)], floor=False).move(10.5, by - 0.06, 9.5),
          M, "concrete", collide="mesh")
    add_m(g, mf.room(12.0, 11.0, 4.26, 0.35, doors=[("w", 0.0, 3.0, 2.6)],
                     windows=[("s", 0.0, 2.6, 1.4, 1.2), ("n", 0.0, 2.6, 1.4, 1.2)], floor=False).move(10.5, by + 4.14, 9.5),
          M, "sandstone", collide="mesh")
    add_m(g, mf.slab(12.2, 11.2, 0.30).move(10.5, by + 4.20, 9.5), M, "cedar", collide="box")
    add_m(g, mf.roof_flat(12.6, 11.6, parapet=1.18).move(10.5, by + 8.40, 9.5), M, "teal_iron", collide="box")
    g.route((10.5, by, 2.0), (10.5, by, 9.0), width=2.4)
    g.route((2.5, by, 9.5), (10.0, by, 9.5), width=2.4)

    # Iconic Cantilevered Teal-Iron Derrick Crane Gantry (y=by .. y=22.0 m)
    cg = g.group((0.0, by, 2.0), yaw=25.0)
    for sx in (-2.7, 2.7):
        for sz in (-2.7, 2.7):
            add_m(cg, mf.box(0.65, 16.0, 0.65).move(sx, -0.20, sz), M, "teal_iron", collide="box")
            add_m(cg, mf.box(1.5, 1.4, 1.5).move(sx, -0.20, sz), M, "concrete", collide="box")
    for hy in (4.5, 10.0):
        for sz in (-2.7, 2.7):
            add_m(cg, mf.beam((-2.7, hy, sz), (2.7, hy + 5.2, sz), 0.26, 0.26), M, "iron_dark", collide="mesh")
            add_m(cg, mf.beam((2.7, hy, sz), (-2.7, hy + 5.2, sz), 0.26, 0.26), M, "iron_dark", collide="mesh")
        for sx in (-2.7, 2.7):
            add_m(cg, mf.beam((sx, hy, -2.7), (sx, hy + 5.2, 2.7), 0.26, 0.26), M, "iron_dark", collide="mesh")
    boom_y = 16.0
    add_m(cg, mf.slab(6.8, 24.0, 0.55).move(0, boom_y, -3.5), M, "teal_iron", collide="box")
    add_m(cg, mf.slab(5.8, 23.0, 0.14).move(0, boom_y + 0.12, -3.5), M, "cedar", collide="box")
    add_m(cg, mf.box(5.2, 2.6, 4.0).move(0, boom_y + 0.04, 6.2), M, "concrete", collide="box")
    for sx in (-2.4, 2.4):
        add_m(cg, mf.beam((sx, boom_y - 0.1, 0.0), (sx, boom_y + 5.8, 1.2), 0.36, 0.36), M, "iron_dark", collide="box")
        add_m(cg, mf.beam((sx, boom_y + 5.7, 1.2), (sx, boom_y + 0.1, -14.6), 0.26, 0.26), M, "brass", collide="box")
        add_m(cg, mf.beam((sx, boom_y + 5.7, 1.2), (sx, boom_y + 2.4, 6.6), 0.26, 0.26), M, "brass", collide="box")
        add_m(cg, mf.box(0.32, 1.15, 18.0).move(sx * 1.25, boom_y + 0.04, -5.0), M, "iron_dark", collide="box")
    # Solid crossbeam joining the twin A-frame apexes (grounds the apex lantern solidly!)
    add_m(cg, mf.box(5.4, 0.42, 0.42).move(0, boom_y + 5.55, 1.2), M, "iron_dark", collide="box")
    add_lantern(cg, (0.0, boom_y + 5.95, 1.2), M, height=1.1, pool=False)

    # Zero-coplanar custom storm containers!
    add_storm_container(g, (-12.5, by, 10.5), 18.0, M, body_key="teal_iron", open_end=True)
    add_storm_container(g, (13.0, by, -11.0), -12.0, M, body_key="sail_vermilion", open_end=False)
    add_peek_wall(g, (-2.0, 14.0), (5.0, 15.0), by, 1.26, 0.60, M, seed=501, bevel=0.04)
    add_peek_wall(g, (6.0, -14.0), (14.0, -4.0), by, 1.26, 0.60, M, seed=502)
    add_lantern(g, (-2.0, by, -14.0), M, height=3.8, pool=True, intensity=8.5, lrange=22.0)

    wx, wy, wz = g.point((-16.5, by, 1.5))
    add_plinth_station(s, reg, (wx, wy, wz), M)

    cg.loot((0.0, boom_y + 0.18, -9.5))
    g.loot((-10.0, by + 4.25, -9.0))
    g.loot((10.5, by + 8.45, 9.5))
    g.loot((0.0, by + 0.05, 2.0))


def build_se_condenser_steps(s, t, reg, M):
    """SE (+86, -72): Ziggurat Mist-Collector Terraces (y=4, 10, 15.7 m) + Undercroft Colonnade + Twin Pylons."""
    cx, cz, by = 86.0, -72.0, 4.0
    g = s.group((cx, 0.0, cz), yaw=24.0)
    reg.add(cx, cz, 30.0, "se_condenser")

    add_m(g, mf.slab(44.0, 40.0, 1.4).move(0, by, 0), M, "flagstone", collide="box")

    t2_y = 10.0
    # Six perimeter piers (placed wide so N-S & E-W colonnade routes pass straight down the open center!)
    for sx in (-11.5, 11.5):
        for sz in (-9.5, 0.0, 9.5):
            add_m(g, mf.box(2.4, 6.0, 2.4).move(sx, by - 0.20, sz), M, "sandstone", collide="box")
    add_m(g, mf.slab(27.0, 22.5, 0.75).move(0, t2_y, 0), M, "flagstone", collide="box")
    g.route((-15.0, by, 4.5), (15.0, by, 4.5), width=3.6)
    g.route((0.0, by, -14.0), (0.0, by, 14.0), width=4.0)

    t3_y = 15.6
    add_m(g, mf.box(15.0, 5.8, 13.5).move(4.5, t2_y - 0.20, -3.0), M, "sandstone_dark", collide="box")
    add_m(g, mf.slab(14.4, 12.9, 0.16).move(4.5, t3_y + 0.08, -3.0), M, "cistern_tile", collide="box")
    t3_top = t3_y + 0.08

    add_m(g, mf.box(2.9, 5.85, 2.0).move(-16.5, 3.90, 3.5), M, "sandstone_dark")
    add_m(g, mf.slab(4.0, 4.8, 0.52).move(-15.45, t2_y + 0.03, 5.92), M, "flagstone", collide="box")
    add_ramp_flight(g, (-16.5, by, -11.5), (-16.5, t2_y, 3.5), 3.8, M, route_on=g, ground_sub=False)
    add_ramp_flight(g, (-13.3, t2_y, -1.8), (-3.02, t3_top, -1.8), 3.4, M, route_on=g, ground_sub=False)

    for idx, (px, pz) in enumerate(((10.2, -8.2), (10.2, 2.2))):
        add_m(g, mf.box(2.8, 8.2, 2.8).move(px, t3_top - 0.25, pz), M, "teal_iron", collide="box")
        for hy in (2.2, 4.4, 6.4):
            add_m(g, mf.box(3.8, 0.35, 3.8).move(px, t3_top + hy, pz), M, "sandstone", collide="box")
        add_m(g, mf.box(1.5, 1.5, 1.5).move(px, t3_top + 7.9, pz), M, "amber_glow", collide=None)
        add_m(g, mf.cone(1.8, 1.6, seg=6).move(px, t3_top + 9.4, pz), M, "brass", collide="mesh")
        if idx == 0:
            g.light((px, t3_top + 8.6, pz), "#ffaa3c", intensity=10.0, range=28.0)

    add_peek_wall(g, (-11.0, -9.0), (-4.0, -9.5), t2_y, 1.26, 0.55, M, mat_key="teal_iron", seed=601)
    add_peek_wall(g, (-9.0, 9.5), (4.0, 9.5), t2_y, 1.26, 0.55, M, seed=602)
    add_peek_wall(g, (2.0, 14.5), (14.0, 12.5), by, 2.85, 0.65, M, mat_key="sandstone_dark", seed=603)
    add_peek_wall(g, (-16.0, 14.0), (-6.0, 15.0), by, 1.26, 0.60, M, seed=604)
    wx, wy, wz = g.point((-16.5, by, 12.0))
    add_plinth_pad(s, reg, (wx, wy, wz), speed=22.0, radius=1.5, M=M)

    g.loot((4.5, t3_top + 0.05, -3.0))
    g.loot((-6.5, t2_y + 0.05, 3.0))
    g.loot((0.0, by + 0.05, 0.0))
    g.loot((14.0, by + 0.05, -14.0))


# ============================================================================
# 6. FOUR OUTER CORNER WATCH-TERRACES + VIADUCTS + DENSE STRUCTURED COVER
# ============================================================================

def build_corner_watch_terraces(s, t, reg, M):
    corners = [
        ("nw_cloudwatch", -146.0,  130.0, 8.0,  135.0, "sail_vermilion", 15.5, "bastion"),
        ("ne_galepier",    146.0,  130.0, 8.0, -135.0, "sail_saffron",   16.5, "gantry"),
        ("sw_raingate",   -146.0, -130.0, 7.0,   45.0, "sail_saffron",   15.0, "gatehouse"),
        ("se_stormcairn",  146.0, -130.0, 7.0,  -45.0, "sail_vermilion", 16.0, "cairn"),
    ]
    for idx, (tag, cx, cz, by, yaw, sail_key, th, kind) in enumerate(corners):
        g = s.group((cx, 0.0, cz), yaw=yaw)
        reg.add(cx, cz, 26.0, tag)
        add_m(g, mf.slab(32.0, 26.0, 1.5).move(0, by, 0), M, "flagstone", collide="box")
        if kind == "bastion":
            add_m(g, mf.box(10.0, th - by - 0.15, 9.0).move(-5.0, by - 0.20, -3.0), M, "sandstone", collide="box")
            add_m(g, mf.slab(11.0, 10.0, 0.5).move(-5.0, th, -3.0), M, "flagstone", collide="box")
            add_m(g, mf.box(9.0, 1.24, 0.45).move(-5.0, th - 0.04, 1.8), M, "sandstone_dark", collide="box")
            add_sail_frame(g, (7.0, by, -5.0), 18.0, 7.5, 11.0, M, sail_key=sail_key, embed=0.20)
        elif kind == "gantry":
            # Stop piers cleanly INSIDE cedar deck slab (th - 0.30) -> 0 coplanar!
            for sx in (-4.5, 4.5):
                for sz in (-4.0, 4.0):
                    add_m(g, mf.box(1.4, th - by - 0.10, 1.4).move(sx, by - 0.20, sz - 2.0), M, "teal_iron", collide="box")
            add_m(g, mf.slab(12.5, 11.0, 0.55).move(0, th, -2.0), M, "cedar", collide="box")
            add_m(g, mf.box(10.5, 1.24, 0.42).move(0, th - 0.04, 3.3), M, "iron_dark", collide="box")
            add_m(g, mf.box(4.5, 2.85, 0.50).move(3.5, th - 0.04, -5.5), M, "sail_saffron", collide="box")
        elif kind == "gatehouse":
            add_m(g, mf.room(11.5, 9.0, 4.14, 0.35, doors=[("n", 0.0, 3.2, 2.6), ("e", 0.0, 3.0, 2.6)],
                             windows=[("w", 0.0, 2.4, 1.3, 1.2)], floor=False).move(-4.0, by - 0.06, -3.0),
                  M, "sandstone", collide="mesh")
            add_m(g, mf.roof_flat(12.6, 10.04, parapet=1.20, slab_t=0.30).move(-4.0, by + 4.12, -3.0), M, "sandstone_dark", collide="box")
            g.route((-4.0, by, 4.0), (-4.0, by, -2.5), width=2.2)
            # Adjacent stepped tower (offset by 0.6 m so never shares side wall plane with gatehouse -> 0 coplanar!)
            add_m(g, mf.box(6.0, th - by, 6.0).move(8.2, by - 0.20, -4.0), M, "sandstone_dark", collide="box")
            add_m(g, mf.box(5.5, 1.20, 0.42).move(8.2, th - 0.24, -1.2), M, "brass", collide="box")
        else:
            add_m(g, mf.box(12.0, 4.2, 10.0).move(0, by - 0.20, -3.0), M, "sandstone_dark", collide="box")
            add_m(g, mf.box(7.5, th - by, 7.0).move(1.5, by - 0.20, -4.2), M, "sandstone", collide="box")
            add_m(g, mf.box(6.5, 1.22, 0.42).move(1.5, th - 0.24, -0.9), M, "teal_iron", collide="box")
            add_sail_frame(g, (-8.5, by, -3.5), -15.0, 7.0, 10.5, M, sail_key=sail_key, embed=0.20)

        add_peek_wall(g, (-13.0, 7.5), (-3.0, 9.0), by, 1.26, 0.60, M, seed=700 + idx * 10)
        add_peek_wall(g, (4.0, 9.5), (13.0, 7.0), by, 2.85, 0.65, M, mat_key="sandstone_dark", seed=701 + idx * 10)
        add_lantern(g, (11.0, by, 1.0), M, height=3.6, pool=(idx % 2 == 0), intensity=8.0, lrange=20.0)
        g.loot((0.0, by + 0.05, 5.5))
        if kind in ("bastion", "gantry"):
            g.loot((-5.0 if kind == "bastion" else 0.0, th + 0.05, -2.5))
        elif kind == "gatehouse":
            g.loot((-4.0, by + 4.18, -3.0))
        else:
            g.loot((1.5, th - 0.15, -4.2))


def build_cardinal_viaducts_and_lane_cover(s, t, reg, M):
    """Cardinal aqueduct spans + rich terraced cover architecture across ALL open lanes (exposure <= 25%, noCover <= 25%!)."""
    # 1. North Viaduct: ends cleanly at z=87.0 -> butt-joins North Landing slab z in [87.04, 95.04] (0 coplanar!)
    add_arches_span(s, (0.0, 23.0), (0.0, 87.0), 12.0, 6.4, M, t, piers=4, cover_fins=True, route=True)
    add_m(s, mf.slab(14.0, 8.0, 0.70).move(4.0, 12.0, 91.04), M, "flagstone", collide="box")
    for sx in (-1.5, 9.5):
        gy = float(t.height_at(sx, 91.04))
        add_m(s, mf.box(2.2, 11.7 - gy, 2.2).move(sx, gy - 0.25, 91.04), M, "sandstone_dark", collide="box")
    add_ramp_flight(s, (8.0, 12.0, 95.08), (8.0, 4.0, 112.0), 4.0, M, t=t, route_on=s)

    # 2. South Viaduct: (0, -23) -> (0, -84) at y=12.0 m, then clean ramp up to Overlook (0, 14.0, -98.96)
    add_arches_span(s, (0.0, -23.0), (0.0, -84.0), 12.0, 6.4, M, t, piers=4, cover_fins=True, route=True)
    add_ramp_flight(s, (0.0, 12.0, -84.04), (0.0, 14.0, -98.96), 5.0, M, t=t, route_on=s)

    # 3. West Aqueduct Causeway + 10 m wind-gap
    add_arches_span(s, (-23.0, 0.0), (-62.0, 0.0), 12.0, 6.4, M, t, piers=3, cover_fins=True, route=True)
    add_arches_span(s, (-72.0, 0.0), (-114.0, 0.0), 12.0, 6.4, M, t, piers=3, cover_fins=True, route=True)
    gy_w = float(t.height_at(-132.0, 0.0))
    add_ramp_flight(s, (-114.04, 12.0, 0.0), (-132.0, gy_w, 0.0), 4.4, M, t=t, route_on=s)

    # 4. East Aqueduct Causeway + asymmetric 10 m wind-gap
    add_arches_span(s, (23.0, 0.0), (60.0, 0.0), 12.0, 6.4, M, t, piers=3, cover_fins=True, route=True)
    add_arches_span(s, (70.0, 0.0), (114.0, 0.0), 12.0, 6.4, M, t, piers=3, cover_fins=True, route=True)
    gy_e = float(t.height_at(132.0, 0.0))
    add_ramp_flight(s, (114.04, 12.0, 0.0), (132.0, gy_e, 0.0), 4.4, M, t=t, route_on=s)

    # Mid-lane health stations
    add_plinth_station(s, reg, (-67.0, float(t.height_at(-67.0, 16.0)), 16.0), M)
    add_plinth_station(s, reg, (65.0, float(t.height_at(65.0, -16.0)), -16.0), M)

    # ---- STRUCTURED TERRACED COVER COMPOUNDS (Dense, readable architectural cover every ~20-28 m -> L3/C1/C2!) ----
    clusters = [
        # Inner ring pockets (r ~ 55-75 m)
        (-48,  46,  25, "sail"),   ( 48,  46, -25, "baffle"),
        (-48, -46, -30, "baffle"), ( 48, -46,  30, "sail"),
        (-28,  58,  10, "weir"),   ( 28,  58, -10, "weir"),
        (-28, -58, -10, "weir"),   ( 28, -58,  10, "weir"),
        # Cardinal flank lanes
        (-92,  26,  12, "baffle"), ( 92,  26, -15, "crate"),
        (-92, -26, -18, "crate"),  ( 92, -26,  15, "baffle"),
        (-46,  82,  40, "ruin"),   ( 46,  82, -35, "ruin"),
        (-46, -78, -40, "ruin"),   ( 46, -78,  35, "ruin"),
        (-56,  20, -15, "weir"),   ( 56, -20,  15, "weir"),
        (-56, -22,  15, "crate"),  ( 56,  22, -15, "crate"),
        # Mid-outer transition lanes
        (-122,  96,  32, "ruin"),  ( 122,  96, -32, "crate"),
        (-122, -96, -28, "crate"), ( 122, -96,  28, "ruin"),
        (-120,  34, -20, "ruin"),  ( 120, -34,  20, "ruin"),
        (-120, -34,  20, "baffle"),( 120,  34, -20, "baffle"),
        (-62,  112,  25, "crate"), ( 62,  112, -25, "baffle"),
        (-62, -108, -25, "baffle"),( 62, -108,  25, "crate"),
        (-124,  66,  10, "weir"),  ( 124,  66, -10, "weir"),
        (-124, -66, -10, "weir"),  ( 124, -66,  10, "weir"),
        # Outer West & East flank corridors
        (-152,  66,  18, "sail"),  ( 152,  66, -18, "baffle"),
        (-152, -66, -15, "baffle"),( 152, -66,  15, "sail"),
        (-176,  52,  5,  "weir"),  ( 176,  52, -5,  "weir"),
        (-176, -52, -5,  "weir"),  ( 176, -52,  5,  "weir"),
        (-176, 102,  8,  "baffle"),( 176, 102, -8,  "baffle"),
        (-176,-102, -8,  "baffle"),( 176,-102,  8,  "baffle"),
        # Outer North & South flank corridors
        (-96,  144,  10, "baffle"),( 96,  144, -10, "sail"),
        (-96, -142, -12, "sail"),  ( 96, -142,  12, "baffle"),
        (-60,  158,  20, "ruin"),  ( 60,  158, -20, "ruin"),
        (-60, -156, -22, "ruin"),  ( 60, -156,  22, "ruin"),
        (-102, 112, -20, "weir"),  ( 102, 112,  20, "weir"),
        (-102,-112,  20, "weir"),  ( 102,-112, -20, "weir"),
        # Perimeter ridge cover pockets (near bounds ±175 -> rich final-zone cover everywhere!)
        (-176,  160, 45, "ruin"),  ( 176,  160,-45, "ruin"),
        (-176, -160,-45, "ruin"),  ( 176, -160, 45, "ruin"),
        (  -6,  168,  0, "baffle"),(   8, -172,  0, "baffle"),
        (-126,  168, 12, "weir"),  ( 126,  168,-12, "weir"),
        (-126, -168,-12, "weir"),  ( 126, -168, 12, "weir"),
        ( -36,  172, -8, "weir"),  (  36,  172,  8, "weir"),
        ( -36, -172,  8, "weir"),  (  36, -172, -8, "weir"),
        (-180,  132, 15, "weir"),  ( 180,  132,-15, "weir"),
        (-180, -132,-15, "weir"),  ( 180, -132, 15, "weir"),
    ]
    for idx, (cx, cz, yaw, kind) in enumerate(clusters):
        if not reg.is_clear(cx, cz, 4.0):
            continue
        sample_ys = [float(t.height_at(cx + ox, cz + oz)) for ox in (-6, 0, 6) for oz in (-6, 0, 6)]
        pad_y = max(sample_ys) + 0.10
        bot_y = min(sample_ys) - 0.25
        cg = s.group((cx, 0.0, cz), yaw=yaw)
        reg.add(cx, cz, 9.0, f"cluster_{idx}")

        # Paved flagstone base slab grounded cleanly to bot_y (0 floating!)
        add_m(cg, mf.box(13.5, pad_y - bot_y, 11.5).move(0, bot_y, 0), M, "flagstone", collide="box")

        if kind == "sail":
            add_sail_frame(cg, (0, pad_y, -2.2), 0.0, 6.2, 8.8, M,
                           sail_key="sail_vermilion" if idx % 2 == 0 else "sail_saffron", embed=0.18)
            add_peek_wall(cg, (-5.6, 3.2), (2.4, 4.2), pad_y, 1.26, 0.58, M, seed=800 + idx)
            add_peek_wall(cg, (4.8, -3.5), (5.6, 3.4), pad_y, 3.10, 0.65, M, mat_key="sandstone_dark", seed=850 + idx)
        elif kind == "baffle":
            add_m(cg, mf.box(8.0, 4.1, 1.1).move(-1.2, pad_y - 0.18, -2.5), M, "sandstone", collide="box")
            add_m(cg, mf.box(3.4, 5.6, 1.5).move(3.72, pad_y - 0.22, -2.12), M, "teal_iron", collide="box")
            add_peek_wall(cg, (-5.8, 2.8), (4.2, 3.6), pad_y, 1.26, 0.58, M, seed=800 + idx)
            add_peek_wall(cg, (-5.8, -3.5), (-5.2, 2.2), pad_y, 2.80, 0.58, M, mat_key="sandstone_dark", seed=850 + idx)
        elif kind == "crate":
            add_m(cg, mf.box(7.2, 3.5, 1.0).move(1.5, pad_y - 0.18, -2.6), M, "concrete", collide="box")
            for cxo, czo, cs, cyw in ((-3.5, -1.6, 1.4, 10), (-1.9, -2.1, 1.25, -15), (-2.8, -1.8, 1.1, 25)):
                cyb = pad_y if cs > 1.2 else pad_y + 1.38
                add_m(cg, mf.box(cs, cs, cs).rotate(y=cyw).move(cxo, cyb - 0.02, czo), M, "cedar", collide="box")
            add_peek_wall(cg, (-5.4, 3.4), (5.0, 2.8), pad_y, 1.26, 0.58, M, seed=800 + idx)
        elif kind == "weir":
            # Sweeping L-shaped terraced storm-catchment weir wall (breaks long sightlines + multi-angle hang-and-peek!)
            add_peek_wall(cg, (-6.2, -3.4), (5.8, -2.6), pad_y, 3.40, 0.72, M, mat_key="sandstone", seed=810 + idx)
            add_peek_wall(cg, (-6.0, -3.0), (-5.2, 4.4), pad_y, 1.26, 0.62, M, mat_key="sandstone_dark", seed=820 + idx)
            add_peek_wall(cg, (1.5, 3.6), (6.0, 2.6), pad_y, 1.26, 0.60, M, mat_key="teal_iron", seed=830 + idx)
        else:  # ruin
            add_m(cg, mf.box(5.0, 4.9, 2.4).move(-2.5, pad_y - 0.18, -2.0), M, "sandstone_dark", collide="box")
            add_m(cg, mf.box(5.8, 3.1, 1.1).move(2.6, pad_y - 0.18, -1.8), M, "sandstone", collide="box")
            add_peek_wall(cg, (-5.6, 3.0), (5.4, 3.8), pad_y, 1.26, 0.60, M, seed=800 + idx)

        # Well-spaced loot caches (plus guaranteed loot near East/West flanks!)
        if idx % 3 == 0 or (abs(cx) >= 145 and abs(cz) == 66):
            cg.loot((0.0, pad_y + 0.05, 0.8))

    # Extra cardinal aqueduct loot (clear of center fins!)
    for pos in [
        (0.0, 12.05, 52.0), (0.0, 12.05, -52.0),
        (-42.0, 12.05, 0.0), (-92.0, 12.05, 0.0),
        (42.0, 12.05, 0.0), (92.0, 12.05, 0.0),
    ]:
        s.loot(pos)


# ============================================================================
# 7. NATURAL PERIMETER CALDERA WALLS, BOUNDARY CLOSURE & ALPINE DRESSING
# ============================================================================

def build_basalt_shelves(s, terrain, registry, materials):
    """Exposed caldera strata form shelter and climbable ledges between terraces."""
    # x, z, bearing, length, width, height. The four districts follow distinct fault directions.
    faults = [
        (-166.1, -172.9, -2, 28, 6.4, 3.8),
        (-5.4, -166.5, -2, 32, 3.3, 6.5),
        (-100.9, -161.6, 30, 32, 6.4, 4.7),
        (-49.9, -156.9, -30, 37, 4.4, 6.1),
        (-140.8, -155.9, -30, 32, 3.3, 4.4),
        (-71.6, -146.5, -2, 37, 3.3, 4.5),
        (-160.2, -137.5, 30, 32, 4.4, 7.1),
        (-109.4, -131.8, -2, 37, 3.3, 5.9),
        (-69.4, -127.3, 30, 37, 6.4, 7.5),
        (-5.9, -126.2, -2, 21, 3.3, 7.3),
        (-171.2, -112.4, -2, 28, 3.3, 7.0),
        (-52.3, -111.8, -30, 21, 6.4, 4.9),
        (-137.3, -108.0, 30, 32, 5.1, 6.3),
        (-47.5, -91.5, -30, 32, 3.3, 5.4),
        (-77.3, -90.9, -30, 37, 5.1, 7.6),
        (-136.2, -85.8, -2, 37, 4.4, 7.2),
        (-15.1, -82.9, -30, 21, 3.3, 5.5),
        (-166.2, -72.8, -2, 37, 3.3, 6.1),
        (-20.5, -61.8, -30, 37, 4.4, 6.8),
        (-50.6, -61.7, -30, 21, 5.1, 6.4),
        (-100.5, -47.8, -30, 21, 5.1, 5.8),
        (-144.7, -37.9, -30, 28, 3.3, 7.1),
        (-36.2, -36.7, -2, 37, 3.3, 7.7),
        (-79.6, -21.7, 30, 37, 6.4, 4.0),
        (-116.2, -17.8, 30, 37, 4.4, 5.1),
        (149.6, -168.0, -35, 37, 3.3, 4.8),
        (113.6, -157.3, -35, 37, 4.4, 4.0),
        (88.5, -150.7, -8, 25, 3.3, 6.5),
        (47.8, -145.5, -66, 32, 6.4, 3.7),
        (160.2, -137.9, -66, 32, 6.4, 6.2),
        (83.1, -131.6, -35, 37, 6.4, 6.0),
        (132.7, -118.5, -66, 37, 5.1, 5.4),
        (165.5, -111.9, -8, 16, 5.1, 4.3),
        (79.9, -111.3, -35, 37, 4.4, 3.6),
        (45.2, -96.2, -8, 32, 3.3, 7.4),
        (155.3, -88.4, -66, 32, 6.4, 4.6),
        (128.9, -80.9, -8, 37, 4.4, 6.5),
        (15.0, -75.7, -66, 32, 6.4, 5.4),
        (175.4, -71.6, -66, 16, 5.1, 5.1),
        (38.7, -66.1, -66, 25, 6.4, 4.1),
        (113.9, -60.6, -35, 21, 6.4, 4.2),
        (95.4, -52.5, -8, 25, 5.1, 7.7),
        (57.7, -52.2, -66, 37, 6.4, 4.9),
        (70.3, -46.2, -66, 37, 4.4, 5.9),
        (27.8, -41.6, -35, 37, 6.4, 6.4),
        (179.2, -41.6, -35, 16, 6.4, 5.9),
        (143.1, -37.9, -8, 21, 6.4, 4.8),
        (25.0, -33.0, -35, 28, 4.4, 3.8),
        (89.2, -17.3, -8, 37, 6.4, 4.8),
        (47.9, -11.4, -8, 28, 4.4, 7.4),
        (-69.8, 3.2, 74, 37, 3.3, 5.0),
        (-102.1, 11.7, 21, 32, 5.1, 4.0),
        (-39.5, 24.5, 74, 32, 5.1, 7.1),
        (-89.6, 37.1, 21, 37, 3.3, 4.4),
        (-60.4, 43.1, 74, 28, 6.4, 4.6),
        (-14.5, 43.5, 74, 32, 4.4, 3.6),
        (-95.5, 48.4, 21, 37, 5.1, 6.0),
        (-146.2, 48.9, 47, 37, 6.4, 7.6),
        (-179.4, 53.7, 74, 32, 6.4, 5.7),
        (-54.6, 72.3, 47, 32, 5.1, 4.9),
        (-144.5, 79.4, 21, 37, 4.4, 5.8),
        (-26.4, 86.4, 47, 28, 5.1, 4.4),
        (-14.8, 87.5, 47, 28, 3.3, 7.2),
        (-137.0, 101.4, 74, 32, 5.1, 6.5),
        (-115.1, 103.8, 47, 32, 3.3, 5.2),
        (-85.9, 108.4, 47, 37, 5.1, 4.4),
        (-156.3, 113.6, 74, 37, 6.4, 3.7),
        (-92.4, 131.7, 21, 25, 3.3, 6.7),
        (-71.9, 139.4, 47, 32, 5.1, 4.5),
        (-125.0, 144.4, 47, 37, 6.4, 6.0),
        (-176.8, 147.7, 47, 21, 6.4, 6.7),
        (-47.2, 156.8, 47, 28, 3.3, 7.2),
        (-25.5, 158.0, 74, 32, 6.4, 6.5),
        (-100.4, 161.5, 21, 16, 3.3, 5.5),
        (-162.2, 166.8, 47, 37, 6.4, 7.8),
        (80.3, 12.4, 12, 32, 6.4, 5.6),
        (44.6, 13.1, 26, 25, 6.4, 6.5),
        (105.6, 32.5, 62, 32, 4.4, 4.6),
        (20.3, 44.4, 62, 37, 6.4, 4.4),
        (128.9, 46.9, 26, 37, 4.4, 5.4),
        (60.4, 51.5, 62, 37, 6.4, 5.0),
        (178.0, 58.1, 62, 32, 4.4, 7.5),
        (129.4, 73.4, 26, 28, 6.4, 4.3),
        (24.0, 74.5, 12, 37, 5.1, 6.6),
        (153.8, 82.6, 12, 16, 5.1, 4.7),
        (103.0, 87.1, 62, 32, 6.4, 7.5),
        (27.9, 92.9, 12, 16, 4.4, 5.3),
        (59.7, 96.6, 26, 37, 5.1, 4.5),
        (145.6, 101.6, 12, 37, 5.1, 6.8),
        (165.1, 118.5, 12, 28, 5.1, 5.8),
        (9.6, 118.7, 26, 28, 3.3, 6.9),
        (110.1, 118.9, 62, 25, 3.3, 6.9),
        (124.0, 129.1, 62, 37, 5.1, 6.3),
        (79.9, 132.3, 62, 37, 3.3, 4.7),
        (35.2, 136.9, 12, 25, 6.4, 6.6),
        (84.3, 142.1, 62, 21, 6.4, 4.0),
        (53.3, 149.4, 62, 37, 4.4, 7.7),
        (154.2, 151.8, 62, 37, 5.1, 7.6),
        (112.7, 159.6, 12, 37, 4.4, 7.6),
        (10.1, 164.5, 12, 37, 6.4, 4.9),
    ]
    rng = np.random.default_rng(792)
    profile = np.array([[-.50, 0], [.50, 0], [.44, .43], [.28, .83],
                        [.10, .91], [-.11, 1.0], [-.36, .72], [-.46, .31]])
    for x, z, yaw, length, width, height in faults:
        angle = math.radians(yaw)
        along = np.array([math.cos(angle), -math.sin(angle)])
        across = np.array([math.sin(angle), math.cos(angle)])
        samples = np.array([-0.50, -0.36, -0.14, 0.12, 0.39, 0.50]) * length
        height_factors = np.array([.17, .77, 1.0, .80, .66, .20]) * rng.uniform(.85, 1.12, len(samples))
        vertices = []
        for offset, factor in zip(samples, height_factors):
            center = np.array([x, z]) + along * offset + across * rng.uniform(-.55, .55)
            foot = center + profile[:, :1] * across * width
            floor = terrain.height_at(foot[:, 0], foot[:, 1])
            elevations = floor.min() - 1.12 + profile[:, 1] * (height * factor + 1.12)
            vertices.extend(np.column_stack((foot[:, 0], elevations, foot[:, 1])))
        count = len(profile)
        faces = []
        for level in range(len(samples) - 1):
            for index in range(count):
                a = level * count + index
                b = level * count + (index + 1) % count
                faces.extend(((a, b + count, b), (a, a + count, b + count)))
        stop = (len(samples) - 1) * count
        for index in range(1, count - 1):
            faces.extend(((0, index, index + 1), (stop, stop + index + 1, stop + index)))
        shelf = mf.from_triangles(vertices, faces, smooth=False)
        # The profile is clockwise when seen from the positive local X axis.
        if shelf.N[shelf.I[0, 0], 1] > 0:
            shelf.flip()
        tint_mesh(shelf, int(abs(x * 51 + z * 13)), .035,
                  grad=((.71, .74, .80), (1.16, 1.11, 1.04)))
        add_m(s, shelf, materials, "basalt_cliff", collide="mesh")
        for offset in samples[1:-1]:
            spot = np.array([x, z]) + along * offset
            registry.add(*spot, width * .62, "basalt_shelf")


def build_perimeter_and_dressing(s, t, reg, M):
    """Visible volcanic basalt-and-masonry caldera boundary + wind-bent alpine pines & basalt outcrops (G5/C2)."""
    # Weathered retaining faces rise from inside the rim. Each joint is a natural break.
    for side in (-1, 1):
        for axis in (0, 1):
            edge = side * (201.8 if axis == 0 else 191.8)
            for index, along in enumerate(range(-177, 178, 29)):
                x, z = (edge, along) if axis == 0 else (along, edge)
                gy = float(t.height_at(x, z))
                width = 26.8 if index % 3 else 23.0
                depth = 7.5 if index % 2 else 10.0
                height = 6.4 + 2.0 * math.sin(along * .047 + side)
                dx = depth/2 if axis == 0 else width/2
                dz = width/2 if axis == 0 else depth/2
                foot = min(float(t.height_at(x+ox, z+oz))
                           for ox in (-dx, 0, dx) for oz in (-dz, 0, dz)) - gy - 0.75
                profile = [(-width/2, foot), (width/2, foot), (width/2-2, height*.70),
                           (width*.23, height), (-width*.22, height*.88), (-width/2+1.4, height*.70)]
                face = mf.extrude_xy(profile, depth).rotate(y=90 if axis == 0 else 0).move(x, gy, z)
                tint_mesh(face, 913 + index + 15 * axis + 32 * (side > 0), 0.05,
                          grad=((.72, .73, .72), (.95, .95, .91)))
                add_m(s, face, M, "basalt_cliff", collide="mesh", layer="player")

    # Flush non-grabbable player-only sky-rim curtains right at bounds edge (G5!)
    s.box_collider((0.0, 50.0, 190.8), (404.0, 140.0, 1.2), layer="player", name="rim_n")
    s.box_collider((0.0, 50.0, -190.8), (404.0, 140.0, 1.2), layer="player", name="rim_s")
    s.box_collider((200.8, 50.0, 0.0), (1.2, 140.0, 384.0), layer="player", name="rim_e")
    s.box_collider((-200.8, 50.0, 0.0), (1.2, 140.0, 384.0), layer="player", name="rim_w")

    # Dramatic volcanic basalt rock spires & outcrops across open sightline corridors
    spire_spots = [
        (-168,  84, 15, 4.0), ( 168,  84, 16, 4.2),
        (-168, -84, 14, 3.8), ( 168, -84, 15, 4.0),
        (-76,  166, 17, 4.6), (  76,  166, 18, 4.8),
        (-76, -166, 15, 4.2), (  76, -166, 16, 4.4),
        (-136,  42, 11, 3.2), ( 136, -42, 12, 3.4),
        (-78,  104, 10, 3.0), (  78, -104, 10, 3.0),
        (-78, -104, 10, 3.0), (  78,  104, 10, 3.0),
        (-152,  26, 11, 3.2), ( 152, -26, 11, 3.2),
        (-152, -26, 11, 3.2), ( 152,  26, 11, 3.2),
    ]
    for idx, (rx, rz, rh, rr) in enumerate(spire_spots):
        if not reg.is_clear(rx, rz, rr + 1.5):
            continue
        gy = float(t.height_at(rx, rz))
        sp = mf.rock_spire(height=rh + 1.5, radius=rr, seed=600 + idx, lean=0.08).move(rx, gy - 0.35, rz)
        tint_mesh(sp, seed=600 + idx, amt=0.06)
        add_m(s, sp, M, "basalt_cliff", collide="mesh")
        reg.add(rx, rz, rr + 2.0, f"spire_{idx}")

    # Sculpted Alpine Grass / Lichen Terrace Pads (second natural ground material -> C2!)
    grass_spots = [
        (-52, 24, 18, 12, 15), (52, -24, 18, 12, -18),
        (-112, 52, 20, 14, 30), (112, 48, 20, 14, -25),
        (-112, -50, 20, 14, -22), (112, -52, 20, 14, 28),
        (-36, 108, 18, 12, 10), (36, 106, 18, 12, -14),
        (-42, -96, 18, 12, -12), (44, -96, 18, 12, 16),
        (-146, 88, 18, 12, 20), (146, 88, 18, 12, -20),
        (-146, -88, 18, 12, -20), (146, -88, 18, 12, 20),
    ]
    for idx, (gx, gz, gw, gd, gyaw) in enumerate(grass_spots):
        if not reg.is_clear(gx, gz, 5.0):
            continue
        gy = float(t.height_at(gx, gz))
        mound = mf.cylinder(gw * 0.42, 1.35, seg=10, r_top=gw * 0.34).scale(1.0, 1.0, gd / gw).rotate(y=gyaw).move(gx, gy - 1.05, gz)
        tint_mesh(mound, seed=710 + idx, amt=0.05)
        add_m(s, mound, M, "storm_grass", collide="mesh")

    build_basalt_shelves(s, t, reg, M)

    # Wind-bent alpine pines (uniform shadows per material, NO vis_range per T1!)
    avoid = reg.avoid_list()
    pine_spots = mf.scatter(
        t, count=38, min_dist=14.0, slope_max=26.0, y_range=(1.5, 22.0),
        avoid=avoid, seed=404, scale=(0.85, 1.30), rect=(BX0 + 14, BZ0 + 14, BX1 - 14, BZ1 - 14)
    )
    if pine_spots:
        for p in pine_spots:
            p["pos"] = (p["pos"][0], p["pos"][1] - 0.25, p["pos"][2])
        for vi in range(2):
            sub = pine_spots[vi::2]
            if not sub:
                continue
            trunk, crown = mf.tree_pine(height=10.5 + vi * 2.0, seed=50 + vi)
            s.instances(trunk, M["timber_dark"], sub, collide="mesh", shadows=mat_shadows("timber_dark"))
            s.instances(crown, M["pine_leaves"], sub, collide=None, shadows=mat_shadows("pine_leaves"))

    # Grounded basalt boulders (use collide="mesh" merged instead of 150 separate OBBs to keep box count well below 1500!)
    rock_spots = mf.scatter(
        t, count=145, min_dist=9.5, slope_max=34.0, y_range=(0.5, 24.0),
        avoid=avoid, seed=505, scale=(0.85, 2.0), align=0.25, rect=(BX0 + 10, BZ0 + 10, BX1 - 10, BZ1 - 10)
    )
    if rock_spots:
        for p in rock_spots:
            p["pos"] = (p["pos"][0], p["pos"][1] - 0.22, p["pos"][2])
        for vi in range(3):
            sub = rock_spots[vi::3]
            if not sub:
                continue
            rk = mf.rock(size=1.85, seed=80 + vi, detail=1, flatness=0.65, faceted=True)
            tint_mesh(rk, seed=80 + vi, amt=0.06)
            s.instances(rk, M["basalt_cliff"], sub, collide="mesh", shadows=mat_shadows("basalt_cliff"))


# ============================================================================
# 8. 24 FFA SPAWNS (Min spacing >= 45 m, 0 mutual LOS < 80 m, all >= 8 m clear!)
# ============================================================================

def place_ffa_spawns(s, reg):
    # Feet heights were sampled from the collision mesh and the authored decks.
    starts = [
        # Corner watch terraces
        (-138.0, 8.055, 127.0, 135),
        (146.0, 8.055, 136.0, 180),
        (-137.0, 7.055, -125.0, 60),
        (144.0, 7.055, -138.0, 285),
        # Ground flanks
        (-166.0, 5.305, 64.0, 85),
        (166.0, 6.628, 64.0, 270),
        (-166.0, 5.223, -64.0, 95),
        (166.0, 3.62, -64.0, 270),
        # Sail-Harp and Sluice aprons
        (-16.0, 4.055, 112.0, 170),
        (24.0, 4.055, 106.0, 190),
        (-24.0, 2.055, -108.0, 10),
        (26.0, 2.055, -110.0, 345),
        # Mid-compounds
        (-76.0, 6.055, 66.0, 130),
        (76.0, 6.055, 74.0, 165),
        (-74.0, 4.055, -72.0, 80),
        (74.0, 4.055, -76.0, 0),
        # Eye Plaza and east/west aqueducts
        (-26.0, 0.315, 6.0, 105),
        (28.0, 0.315, -12.0, 275),
        (-92.0, 12.055, 0.0, 90),
        (92.0, 12.055, 0.0, 270),
        # North/south viaducts and launch aprons
        (2.0, 12.055, 60.0, 230),
        (-2.0, 12.055, -62.0, 0),
        (-148.0, 24.135, -8.0, 90),
        (148.0, 24.135, 8.0, 270),
    ]
    for x, y, z, yaw in starts:
        s.spawn((x, y, z), yaw=yaw)
        reg.add(x, z, 5.5, "ffa_spawn")


# ============================================================================
# Main Scene Assembly
# ============================================================================

def build_scene(do_ao=True, do_preview=True, do_check=True, do_install=False):
    os.makedirs(MAP_DIR, exist_ok=True)
    s = mf.Scene(SLUG, title=TITLE, creator=CREATOR, env="clear_day")

    s.env.sun(azimuth=art.SUN[0], elevation=art.SUN[1], color="#fff1c8", intensity=0.98, shadows=True, shadowStrength=0.62)
    s.env.ambient(sky="#a6dcd4", equator="#b8abd0", ground="#9a78a2", intensity=0.98)
    s.env.fog(density=0.0, color="#fff0a6", enabled=False)
    s.env.reflections(intensity=1.0)
    s.env.data["reflections"]["probe"] = [0.0, 130.0, 0.0]
    s.env.light_pool(max=6, distance=65.0)
    s.env.sky(mode="panorama", panorama="sky/panorama.jpg", energy=1.0, yaw=0.0, sunGlow=0.0, sunRadius=0.7, zenith="#2496ab", horizon="#fff0a6", nadir="#93a9dc", hazeColor="#fff0a6", clouds=0.0)

    # Set the fight rectangle before building the terrain and its backdrop.
    s.bounds(BX0, BZ0, BX1, BZ1)
    s.kill_floor(-14.0)
    s.team_launch(pods=False)
    s.camera_far(730.0)

    s.host_preset(
        "STORM RUN",
        mode="revive",
        teams=2,
        max_players=12,
        walk=2.2,
        fling=2.6,
        damage=2.5,
        vehicles=False,
    )

    M = make_materials()
    t = build_terrain()
    # Keep the same detailed interior grid and coarsen the backdrop. The rock
    # beyond the edge guard is scenery, so it contributes no walkable collision.
    inner = (BX0 - 10, BZ0 - 10, BX1 + 10, BZ1 + 10)
    near = lambda X, Z: 1 - smoothstep(0.0, 14.0, np.maximum(np.abs(X) - BX1, np.abs(Z) - BZ1))  # noqa: E731
    ground, cliffs = ck.terrain_meshes(ck.pad_grid(t), 0.035, 1.6, near, 32.0, None, 0, 0.09)
    print("  ground %d + cliffs %d triangles" % (ground.nt, cliffs.nt))
    add_m(s, ground, M, "basalt_ground", collide=None)
    add_m(s, cliffs, M, "basalt_cliff", collide=None)
    collision = t.mesh(2, ao=False, inner=inner, outer_lod=4)
    x, _, z = collision.P[collision.I].mean(axis=1).T
    inside = (x >= BX0 - 5) & (x <= BX1 + 5) & (z >= BZ0 - 5) & (z <= BZ1 + 5)
    add_m(s, collision.select(inside), M, "basalt_ground", collide="mesh", visible=False)

    reg = FootprintRegistry()
    build_barometer_spire(s, t, reg, M)
    build_team_deck(s, t, reg, M, side=-1)
    build_team_deck(s, t, reg, M, side=+1)
    build_north_sail_harp(s, t, reg, M)
    build_south_sluice_cisterns(s, t, reg, M)
    build_nw_windmill_bastion(s, t, reg, M)
    build_sw_fogbell_terraces(s, t, reg, M)
    build_ne_anvil_crane_yard(s, t, reg, M)
    build_se_condenser_steps(s, t, reg, M)
    build_corner_watch_terraces(s, t, reg, M)
    build_cardinal_viaducts_and_lane_cover(s, t, reg, M)

    place_ffa_spawns(s, reg)
    build_perimeter_and_dressing(s, t, reg, M)

    second_coat(s, t, reg, M, do_ao)


# ============================================================================
# THE SECOND COAT: everything below only adds
# ============================================================================
INK, CORAL, LEMON, CREAM, MINT, BLUE, ROSE, NIGHT, ORANGE, SKYB = "#141433", "#ff6a5e", "#ffe15c", "#fff4d8", "#7fe0c2", "#3346c4", "#ff9fa8", "#23256b", "#ff9a3d", "#4f63e0"
MOUTH = math.radians(215.0)                                       # the whale looks south-west
D = np.array([math.sin(MOUTH), 0.0, math.cos(MOUTH)])
SIDE = np.array([math.cos(MOUTH), 0.0, -math.sin(MOUTH)])
UP = np.array([0.0, 1.0, 0.0])
WC = np.array([4.0, 80.0, 6.0]); WL = 88.0                         # middle and length of the whale
ST = np.array([[0.00, 8.6, 8.0, 0.0], [0.07, 12.0, 10.8, 0.2], [0.22, 15.2, 13.6, 0.4], [0.42, 15.0, 13.2, 0.4], [0.62, 11.6, 10.2, 1.8], [0.80, 7.8, 7.4, 4.2], [1.00, 5.7, 5.7, 6.6]])


def body(u, phi, k=0.0):
    """Point on the skin. u: mouth 0 .. tail 1, phi: 0 at the belly, pi on the back. k: metres outward."""
    w, h, y = (np.interp(u, ST[:, 0], ST[:, j]) for j in (1, 2, 3)); s_ = np.sin(phi); c = -np.cos(phi); flat = np.where(c < 0, 0.92, 1.0)
    return WC + np.multiply.outer(WL * (0.5 - u), D) + np.multiply.outer((w + k) * s_, SIDE) + np.multiply.outer(y + (h * flat + k) * c, UP)


def spine(u):
    return WC + np.multiply.outer(WL * (0.5 - np.asarray(u, float)), D) + np.multiply.outer(np.interp(u, ST[:, 0], ST[:, 3]), UP)


def quad_grid(P, close=False):
    """(n, m, 3) grid to one quad per cell with its own corners: (cells, 4, 3)."""
    Q = np.roll(P, -1, 1) if close else P[:, 1:]; A = P if close else P[:, :-1]
    return np.stack([A[:-1], A[1:], Q[1:], Q[:-1]], 2)


def cells_mesh(Q, N, col, uv=None):
    n = len(Q); V = Q.reshape(-1, 3); I = (np.arange(n)[:, None, None] * 4 + np.array([[0, 1, 2], [0, 2, 3]])).reshape(-1, 3); f = np.cross(V[I[:, 1]] - V[I[:, 0]], V[I[:, 2]] - V[I[:, 0]]); NN = N.reshape(-1, 3); I = np.where(((f * NN[I[:, 0]]).sum(1) < 0)[:, None], I[:, ::-1], I)
    m = mf.Mesh(V, I, NN, V[:, [0, 1]] / 3.0 if uv is None else uv); m.C[:, :3] = np.float32(np.repeat(col, 4, 0)); return m


def whale(s, c):
    r = np.random.default_rng(17); nu, nf = 18, 24; U = np.linspace(0, 1, nu + 1) ** 0.92; F = np.linspace(0, 2 * np.pi, nf + 1)[:-1]
    P = np.array([[body(u, f) for f in F] for u in U]); N = np.array([[body(u, f, 1.0) - body(u, f) for f in F] for u in U]); N /= np.linalg.norm(N, axis=2, keepdims=True); Q, QN = quad_grid(P, True), quad_grid(N, True)
    pal = [rgb(k) for k in (BLUE, SKYB, BLUE, CORAL, LEMON, MINT, ROSE, NIGHT, ORANGE)]; plain = ([], [], []); art_ = ([], [], [], []); patch = {}
    for i in range(nu):
        for j in range(nf):
            belly = min(j + 0.5, nf - j - 0.5) / nf < 0.17; back = abs(j + 0.5 - nf / 2) / nf < 0.12; key = (i // 2, (j + (i // 2) % 2) // 3)
            if belly:
                plain[0].append(Q[i, j]); plain[1].append(QN[i, j]); plain[2].append(rgb(CREAM if j % 2 else ROSE) * (0.96 + 0.06 * (i % 2))); continue
            k = patch.setdefault(key, (int(r.integers(len(pal))), r.random()))
            if k[1] < 0.24:
                a, b = i % 2, (j + (i // 2) % 2) % 3; cell = 5 + int(k[1] * 1000) % 3; art_[0].append(Q[i, j]); art_[1].append(QN[i, j]); art_[2].append(rgb("#ffffff")); art_[3].append(c.uv(cell, np.array([b, b, b + 1, b + 1]) / 3 * 0.5 + 0.2, np.array([a, a + 1, a + 1, a]) / 2))
            else:
                plain[0].append(Q[i, j]); plain[1].append(QN[i, j]); plain[2].append((rgb(BLUE) if back and k[1] < 0.8 else pal[k[0]]) * r.uniform(0.95, 1.03))
    c.B("cloth", cells_mesh(np.array(plain[0]), np.array(plain[1]), np.array(plain[2]))); c.parts.setdefault("mural", []).append(cells_mesh(np.array(art_[0]), np.array(art_[1]), np.array(art_[2]), np.concatenate(art_[3])))
    # the throat: a lit tunnel from lip to tail
    ur = np.linspace(0, 1, 17); rad = np.interp(ur, [0, 0.12, 0.8, 1], [7.6, 6.8, 5.6, 5.0]); T = np.array([[spine(u) + q * (math.sin(f) * SIDE - math.cos(f) * UP) for f in F[::2]] for u, q in zip(ur, rad)]); TN = np.array([[-(math.sin(f) * SIDE - math.cos(f) * UP) for f in F[::2]] for _ in ur]); tq, tn = quad_grid(T, True).reshape(-1, 4, 3), quad_grid(TN, True).reshape(-1, 4, 3)
    c.B("cloth", cells_mesh(tq, tn, np.array([rgb(CORAL) * (0.72 if (k // 12) % 2 else 0.92) for k in range(len(tq))])))
    for u, q, col in zip(ur[1::3], rad[1::3], (LEMON, ROSE, LEMON, MINT, LEMON, ROSE)):
        ring = [spine(u) + (q - 0.12) * (math.sin(f) * SIDE - math.cos(f) * UP) for f in np.linspace(0, 2 * np.pi, 15)]
        for a, b in zip(ring[:-1], ring[1:]):
            c.rod(a, b, 0.14, col, 3, key="glow")
    for e, (u, inner) in enumerate(((0.0, rad[0]), (1.0, rad[-1]))):                             # gums and the tail hole
        A = np.array([body(u, f) for f in F]); B = np.array([spine(u) + inner * (math.sin(f) * SIDE - math.cos(f) * UP) for f in F]); c.B("cloth", cells_mesh(quad_grid(np.stack([A, B]), True).reshape(-1, 4, 3), np.tile((D if e == 0 else -D), (len(F), 4, 1)), np.tile(rgb(CORAL if e == 0 else NIGHT), (len(F), 1))))
        ring = np.r_[A, A[:1]]
        for a, b in zip(ring[:-1], ring[1:]):
            c.rod(a, b, 0.62 if e == 0 else 0.35, ROSE if e == 0 else LEMON, 5)
    for k in range(20):                                                                          # teeth
        f = 2 * math.pi * (k + 0.5) / 20; b0 = spine(0) + (rad[0] + 0.25) * (math.sin(f) * SIDE - math.cos(f) * UP) + D * 0.2; n = -(math.sin(f) * SIDE - math.cos(f) * UP); c.rod(b0, b0 + D * (2.0 + 0.8 * (k % 3 == 0)) + n * 0.9, 0.80, CREAM if k % 7 else LEMON, 4, r1=0.05)
    outer = mf.Mesh(P[::2, ::2].reshape(-1, 3), None, None, None); cp = P[::2, ::2]; n, m = cp.shape[:2]; I = np.array([q for i in range(n - 1) for j in range(m) for q in ((i * m + j, (i + 1) * m + j, (i + 1) * m + (j + 1) % m), (i * m + j, (i + 1) * m + (j + 1) % m, i * m + (j + 1) % m))]); s.add(mf.Mesh(cp.reshape(-1, 3), I), M_["sail_vermilion"], collide="mesh", visible=False, two_sided=True)
    cp = T[::2]; n, m = cp.shape[:2]; I = np.array([q for i in range(n - 1) for j in range(m) for q in ((i * m + j, (i + 1) * m + j, (i + 1) * m + (j + 1) % m), (i * m + j, (i + 1) * m + (j + 1) % m, i * m + (j + 1) % m))]); s.add(mf.Mesh(cp.reshape(-1, 3), I), M_["sail_vermilion"], collide="mesh", visible=False, two_sided=True)
    for (i0, j0), k in patch.items():                                                            # big stitches along the patches
        if k[1] < 0.62 and 0 < i0 < nu // 2:
            i, j = i0 * 2, j0 * 3 - i0 % 2
            for q in (0.6, 1.5, 2.4):
                f = 2 * math.pi * (j + q) / nf; u0, u1 = np.interp(i, range(nu + 1), U) - 0.010, np.interp(i, range(nu + 1), U) + 0.010; c.rod(body(u0, f + 0.02, 0.12), body(u1, f - 0.02, 0.12), 0.13, INK, 3)
    for side in (-1, 1):                                                                         # one button eye, one real eye that has seen things
        f = math.pi - side * 1.30; p = body(0.185, f); n = unit(body(0.185, f, 1.0) - p); E = frame(p + n * 0.1, n)
        if side > 0:
            c.B("paint", mf.sphere(3.3, 14, 9).scale(1, 1, 0.45).transform(E), CREAM); c.B("paint", mf.sphere(1.6, 10, 7).scale(1, 1, 0.5).transform(E).move(*(n * 1.0 + D * 0.7 - UP * 0.3)), INK); c.bead(p + n * 2.05 + D * 0.1 + UP * 0.5, 0.42, CREAM); lid = mf.sphere(3.55, 14, 9).scale(1, 1, 0.47).transform(E); keep = (lid.P[lid.I].mean(1) - p) @ UP > 0.9; c.B("paint", lid.select(keep), CORAL)
        else:
            c.B("paint", mf.cylinder(3.0, 0.5, 14).rotate(x=90).transform(E), LEMON)
            for a in (0.78, -0.78):
                w = (E[:3, 0] * math.cos(a) + E[:3, 1] * math.sin(a)) * 1.9; c.rod(p + n * 0.75 - w, p + n * 0.75 + w, 0.32, INK, 4)
    for side in (-1, 1):                                                                         # fins on battens, tail flukes: you can land on them
        root0, root1 = body(0.30, math.pi / 2 * side * 0.80), body(0.46, math.pi / 2 * side * 0.80); out = SIDE * side; tip = root0 + out * 19 - UP * 8.0 - D * 12; tip1 = root1 + out * 13 - UP * 6.0 - D * 11; G = np.array([[root0 * (1 - a) + tip * a + (root1 * (1 - a) + tip1 * a - root0 * (1 - a) - tip * a) * b + UP * 2.2 * math.sin(math.pi * a) for b in (0, 0.5, 1)] for a in np.linspace(0, 1, 6)])
        fin(s, c, G, (CORAL, CREAM)); b0 = body(0.86, math.pi * 0.86 * side, -0.4); b1 = body(0.99, math.pi * 0.86 * side, -0.4); t0 = b1 - D * 9 + out * 17 + UP * 8; G = np.array([[b0 * (1 - a) + (t0 + D * 3) * a + ((b1 - D * 1.5) * (1 - a) + (t0 - D * 4.5) * a - b0 * (1 - a) - (t0 + D * 3) * a) * b + UP * 2.4 * math.sin(math.pi * a) for b in (0, 0.5, 1)] for a in np.linspace(0, 1, 5)]); fin(s, c, G, (BLUE, LEMON))
    hole = body(0.24, math.pi)                                                                   # it is blowing confetti
    for k in range(9):
        a = 2 * math.pi * k / 9; o = np.array([math.sin(a), 0, math.cos(a)]); q = [hole + UP * (13 * math.sin(math.pi * 0.62 * t) + 0.2) + o * (7.5 * t ** 1.7) for t in np.linspace(0, 1, 7)]; col = (MINT, CREAM, SKYB)[k % 3]
        for x, y in zip(q[:-1], q[1:]):
            c.rod(x, y, 0.17, col, 3, key="glow")
        for t in (4, 5, 6):
            c.bead(q[t] + r.normal(0, 0.9, 3), 0.42, (CORAL, LEMON, BLUE, ROSE)[int(r.integers(4))])
    for u in (0.20, 0.76):                                                                       # two decks slung under the belly
        p = spine(u); p = np.array([p[0], (61.0 if u < 0.5 else 64.0), p[2]]); deck(s, c, p, math.degrees(MOUTH) + 90, 9.0, 6.5, CORAL if u < 0.5 else BLUE, [body(u - 0.045, 0.5), body(u - 0.045, -0.5), body(u + 0.045, -0.5), body(u + 0.045, 0.5)])


def fin(s, c, G, cols):
    Q = quad_grid(G).reshape(-1, 4, 3); n = unit(np.cross(G[1, 0] - G[0, 0], G[0, 1] - G[0, 0])); c.B("cloth", cells_mesh(Q, np.tile(n, (len(Q), 4, 1)), np.array([rgb(cols[(k // 2) % 2]) for k in range(len(Q))])))
    for i in range(len(G)):
        c.rod(G[i, 0], G[i, 1], 0.16, INK, 4); c.rod(G[i, 1], G[i, 2], 0.16, INK, 4)
    for a, b in zip(G[:-1, 0], G[1:, 0]):
        c.rod(a, b, 0.24, INK, 4)
    a, b = G.shape[:2]; I = np.array([q for i in range(a - 1) for j in range(b - 1) for k in [i * b + j] for q in ((k, k + 1, k + b + 1), (k, k + b + 1, k + b))]); s.add(mf.Mesh(G.reshape(-1, 3), I), M_["sail_vermilion"], collide="mesh", visible=False, two_sided=True)


def deck(s, c, p, yaw, w, d, col, hang, cell=7):
    """A slung deck: slab, two painted screens to hide behind, a crate, four ropes."""
    a = math.radians(yaw); f = np.array([math.sin(a), 0, math.cos(a)]); r = np.array([math.cos(a), 0, -math.sin(a)]); q = lambda x, h, z: p + r * x + UP * h + f * z  # noqa: E731
    c.slab(p, (w, 0.35, d), "#e9b98f", yaw=yaw, under=col); c.slab(q(0, 0.80, d / 2 - 0.15), (w, 1.25, 0.28), col, yaw=yaw); c.slab(q(-w * 0.27, 0.80, 0.15 - d / 2), (w * 0.46, 1.25, 0.28), col, yaw=yaw); c.panel(q(0, 0.80, d / 2 + 0.01), f, w - 0.1, 1.2, cell); c.panel(q(-w * 0.27, 0.80, -d / 2 - 0.01), -f, w * 0.45, 1.2, 5); c.slab(q(w * 0.28, 0.85, -0.6), (1.4, 1.35, 1.4), LEMON, yaw=yaw + 20)
    for x, h in zip((q(-w / 2 + 0.1, 0.1, -d / 2 + 0.1), q(w / 2 - 0.1, 0.1, -d / 2 + 0.1), q(w / 2 - 0.1, 0.1, d / 2 - 0.1), q(-w / 2 + 0.1, 0.1, d / 2 - 0.1)), sorted(hang, key=lambda h: 0) if len(hang) == 4 else hang):
        near = min(hang, key=lambda h: np.linalg.norm((h - x)[[0, 2]])); c.rod(x, near, 0.06, INK, 3)
    for k in range(5):                                                                           # a fringe of pennants
        a0 = q(-w / 2 + w * k / 5, -0.15, d / 2); a1 = q(-w / 2 + w * (k + 1) / 5, -0.15, d / 2); c.B("cloth", mf.Mesh([a0, a1, (a0 + a1) / 2 - UP * 1.3], [[0, 1, 2]], None, [[0, 0], [1, 0], [0.5, 1]]), (CREAM, col)[k % 2]); a0, a1 = a0 - f * d, a1 - f * d; c.B("cloth", mf.Mesh([a0, a1, (a0 + a1) / 2 - UP * 1.3], [[0, 1, 2]], None, [[0, 0], [1, 0], [0.5, 1]]), (col, CREAM)[k % 2])


def puffer(s, c, x, z, y, k, ground):
    """A pufferfish balloon with a deck on ropes: cover halfway up."""
    col, belly = [(CORAL, CREAM), (LEMON, CREAM), (MINT, LEMON), (ROSE, CREAM)][k % 4]; R = 4.6; p = np.array([x, y + 12.0, z]); face = unit([-x + 0.1, 0, -z]); yaw = math.degrees(math.atan2(face[0], face[2])); E = frame(p, face); m = mf.sphere(R, 14, 10).scale(1, 0.92, 1); stripe = np.floor((np.arctan2(m.P[:, 0], m.P[:, 2]) + math.pi) / (2 * math.pi) * 14).astype(int) % 2
    m.C[:, :3] = np.where((m.P[:, 1] < -0.25 * R)[:, None], rgb(belly), np.where(stripe[:, None] > 0, rgb(col), rgb(col) * 0.86)); c.B("cloth", m.move(*p), None, collider=mf.icosphere(R * 0.97, 1).move(*p)); r = np.random.default_rng(k)
    for i in range(16):
        y_ = 0.95 - 1.5 * (i + 0.5) / 16; a = i * 2.39996; d = np.array([math.sqrt(max(0, 1 - y_ * y_)) * math.sin(a), y_, math.sqrt(max(0, 1 - y_ * y_)) * math.cos(a)]); c.rod(p + d * R * 0.92, p + d * (R + 1.35), 0.30, INK if i % 3 else CREAM, 3, r1=0.03)
    for e in (-1, 1):
        q = p + E[:3, 2] * R * 0.80 + E[:3, 0] * e * 1.75 + UP * 1.0; c.B("paint", mf.sphere(1.10, 9, 6).move(*q), "#ffffff"); c.B("paint", mf.sphere(0.52, 7, 5).move(*(q + E[:3, 2] * 0.75 - UP * 0.1 - E[:3, 0] * e * 0.2)), INK); f0 = p + E[:3, 0] * e * R * 0.95; c.B("cloth", mf.Mesh([f0 + UP * 1.2, f0 - UP * 1.2, f0 + E[:3, 0] * e * 3.0 + UP * 2.2 - E[:3, 2], f0 + E[:3, 0] * e * 3.2 - UP * 0.4 - E[:3, 2]], [[0, 1, 2], [1, 3, 2]], None, None), belly)
    c.B("paint", mf.torus(0.85, 0.28, 10, 5).rotate(x=90).transform(frame(p + E[:3, 2] * R * 0.97 - UP * 0.7, E[:3, 2])), CORAL if col != CORAL else BLUE); deck(s, c, np.array([x, y, z]), yaw, 6.5, 5.5, col, [p + np.array([a, -1.9, b]) for a, b in ((2.4, 2.4), (2.4, -2.4), (-2.4, 2.4), (-2.4, -2.4))], 6 + k % 2)
    for i in range(6):                                                                           # anchor chain with flags
        t0, t1 = i / 6, (i + 1) / 6; a, b = np.array([x, y - 0.2, z]), np.array([x + 2.5, ground, z + 1.5]); c.rod(a + (b - a) * t0, a + (b - a) * t1, 0.05, INK, 3)
        if i % 2:
            h = a + (b - a) * t0; c.B("cloth", mf.Mesh([h, h - UP * 0.9, h + E[:3, 0] * 1.7 - UP * 0.45], [[0, 1, 2]], None, None), (CORAL, LEMON, BLUE)[i % 3])


def ghosts(c, p0, p1, k):
    """Sheets on a washing line. They look at you."""
    c.cable(p0, p1, 0.7, 0.035, 6, rgb(INK)); d = p1 - p0; L = float(np.linalg.norm(d)); t = d / L; n = max(2, int(L / 4.2)); f = unit(np.cross(t, UP))
    for i in range(n):
        u = (i + 0.5) / n; top = p0 + d * u - UP * (0.7 * 4 * u * (1 - u) + 0.03); w, h = 1.25, 2.9 + 0.35 * ((i + k) % 3); col = (CREAM, CREAM, ROSE, MINT, LEMON)[(i * 2 + k) % 5]; c.cloth(top - t * w, top + t * w, h, col, 1.4, 0.24, 10 * k + i, 6, 3, -0.12)
        for sgn in (-1, 1):
            for e, (ox, oy, rx, ry) in enumerate(((-0.42, -0.85, 0.20, 0.30), (0.42, -0.85, 0.20, 0.30), (0.02, -1.55, 0.17, 0.27 + 0.10 * (i % 2)))):
                a = np.linspace(0, 2 * math.pi, 9)[:-1]; o = top + t * ox + UP * oy + f * sgn * 0.17; V = np.concatenate([[o], o + np.outer(np.cos(a) * rx, t) + np.outer(np.sin(a) * ry, UP)]); c.B("cloth", mf.Mesh(V, [[0, 1 + q, 1 + (q + 1) % 8] for q in range(8)], None, None), INK)


def second_coat(s, t, reg, M, do_ao):
    global M_
    M_ = M; H = lambda x, z: np.asarray(t.height_at(x, z), float)  # noqa: E731
    out_dir = os.path.join(ck.HERE, "build", SLUG); os.makedirs(out_dir, exist_ok=True)
    from mapforge.raycast import BVH
    solid = lambda: BVH(np.concatenate([(it.collider or it.mesh).P[(it.collider or it.mesh).I] for it in s.items if it.visible or it.collide == "mesh"]).astype(np.float32))  # noqa: E731
    old = BVH(np.concatenate([it.mesh.P[it.mesh.I] for it in s.items if it.visible]).astype(np.float32)); top = lambda x, z, y=150.0: y - float(old.intersect(np.array([[x, y, z]], float), np.array([[0, -1.0, 0]]), 400.0)[0][0])  # noqa: E731
    past = [it for it in s.items if it.visible]; names = {id(it): s.mats[it.mat].name for it in past}; M3 = c3.pages(); flat = c3.flat_paint(); c3.light(s)   # third coat: see coat_cloud3.py
    c = ck.Coat(s, mural=M3["boards"], mural_cells=(2, 4)); c.mat["paint"] = flat; c.mat["cloth"] = mf.Material("coat_cloth_fabric", tint="#ffffff", roughness=0.92, metallic=0.0, cull="off")
    ck.merge_variants(s, [(M["sandstone_dark"], M["sandstone"]), (M["cistern_tile"], M["flagstone"]), (M["iron_dark"], M["teal_iron"]), (M["brass"], M["teal_iron"]), (M["timber_dark"], M["cedar"]), (M["sail_saffron"], M["sail_vermilion"])])
    shots = json.load(open(os.path.join(ck.LANE, "ranking", "shots", SLUG + ".json"))); view = [(np.asarray(q["position"], float), q["yaw"]) for q in shots["shots"]]
    eyes = view + ck.eyes_of(s)
    whale(s, c)
    for k, (x, z, y) in enumerate(((-58, 36, 27), (60, -40, 29), (-48, -66, 33), (48, 62, 33), (-112, 24, 36), (112, -24, 36), (22, 92, 36), (-26, -86, 32))):
        puffer(s, c, x, z, y, k, top(x + 2.5, z + 1.5))
    for k, (x, z) in enumerate(((-122, 98), (131, 88), (-122, -98), (122, -98), (-60, 168), (60, -168), (172, 60), (-172, -60))):   # moorings, dressed over all
        y = top(x, z); p = np.array([x, y + 8.0, z]); c.rod([x, y - 0.6, z], p, 0.22, CORAL if k % 2 else BLUE, 5, "box"); c.bead(p + UP * 0.4, 0.5, LEMON); u = 0.25 + 0.5 * ((D @ [-x, 0, -z]) > 0); a = body(u, 0.35 * (1 if SIDE @ [x, 0, z] > 0 else -1)); q = c.cable(a, p, 9.0, 0.06, 16, rgb(INK)); L = ck.sagging(a, p, 9.0, 44)
        for j in range(3, 43, 2):
            v0, v1 = L[j], L[j] + (L[j + 1] - L[j]) * 0.75; c.B("cloth", mf.Mesh([v0, v1, (v0 + v1) / 2 - UP * 2.3], [[0, 1, 2]], None, [[0, 0], [1, 0], [0.5, 1]]), (CORAL, CREAM, BLUE, LEMON, MINT)[(j // 2 + k) % 5])
    # ghost laundry across the view of the free-for-all spawns
    marks = [np.asarray(q["position"], float) for q in s.ffa + [w for v in s.teams.values() for w in v] + s.caches + s.pads + s.stations + [s.warmup_pt]]; done = []; routes = [(np.asarray(q["start"], float), np.asarray(q["end"], float), q["width"]) for q in s.check_routes]

    def free(x, z, y, h):
        if any(math.hypot(x - m[0], z - m[2]) < 6.5 for m in marks) or abs(x) > 194 or abs(z) > 184:
            return False
        for a, b, w in routes:
            u = np.clip(((np.array([x, 0, z]) - a) * [1, 0, 1]) @ ((b - a) * [1, 0, 1]) / max(((b - a) * [1, 0, 1]) @ ((b - a) * [1, 0, 1]), 1e-6), 0, 1)
            if np.linalg.norm((a + (b - a) * u - [x, 0, z])[[0, 2]]) < w / 2 + 1.5:
                return False
        o = np.array([[x + dx, y + 0.4, z + dz] for dx in (-0.5, 0.5) for dz in (-0.5, 0.5)]); return not (old.intersect(o, np.tile([0, 1.0, 0], (4, 1)), h)[1] >= 0).any()
    for p, yaw in eyes[:8] + ck.eyes_of(s)[:len(s.ffa)]:
        a = math.radians(yaw); f = np.array([math.sin(a), 0, math.cos(a)]); r = np.array([math.cos(a), 0, -math.sin(a)])
        for d, sh in ((13, 0), (17, 3), (17, -3), (22, 0), (22, 7), (22, -7), (28, 0)):
            e = [p + f * (d + 3 * w) + r * (sh + 6.8 * w) for w in (-1, 1)]; g = [p[1] + 4 - float(old.intersect((q + [0, 4, 0])[None], np.array([[0, -1.0, 0]]), 40.0)[0][0]) for q in e]
            if any(np.linalg.norm(((e[0] + e[1]) / 2 - q)[[0, 2]]) < 30 for q in done):
                break
            if all(free(q[0], q[2], y, 7.0) for q, y in zip(e, g)) and abs(g[0] - g[1]) < 3 and max(g) < p[1] + 2.5:
                P = [np.array([q[0], y + 6.0, q[2]]) for q, y in zip(e, g)]
                for q, y in zip(P, g):
                    c.rod([q[0], y - 0.3, q[2]], q + UP * 0.4, 0.13, (CORAL, BLUE)[len(done) % 2], 5, "box"); c.bead(q + UP * 0.7, 0.28, LEMON)
                ghosts(c, P[0], P[1], len(done)); done.append((e[0] + e[1]) / 2); break
    print("  ghost laundry: %d lines" % len(done))
    for k in range(4):                                                                           # streamers from the crown of the spire
        for sg in (-1, 1):
            a = math.radians(45 + 90 * k + 16 * sg); p = np.array([9.0 * math.sin(a), 36.8, 9.0 * math.cos(a)]); q = np.array([33 * math.sin(a), 15.5, 33 * math.cos(a)]); L = ck.sagging(p, q, 2.4, 12); c.cable(p, q, 2.4, 0.04, 6, rgb(INK))
            for j in range(0, 12):
                v = L[j]; c.B("cloth", mf.Mesh([v, L[j] + (L[min(j + 1, 12)] - v) * 0.8, v * 0.5 + L[min(j + 1, 12)] * 0.5 - UP * 1.6], [[0, 1, 2]], None, None), (CREAM, CORAL, LEMON, BLUE)[(j + k) % 4])
    c.line("SWALLOWED", [(-100, 34, -136), (-66, 58, -92), (-38, 76, -54)] + [tuple(spine(u)) for u in (0.0, 0.2, 0.4, 0.6, 0.8, 1.0)] + [(46, 87, 66), (66, 74, 94), (84, 52, 120)], CORAL, 4.2, 20.0, 5, first=6, r=0.25)
    c.line("TRADE WIND", [(-140, 35, 0), (-96, 47, -14), (-48, 58, -10), (0, 60.4, 0), (48, 58, 10), (96, 47, 14), (140, 35, 0)], BLUE, 4.2, 22.0, 5, first=8, r=0.25)
    th = np.radians(np.linspace(20, 20 + 540, 34)); r = np.linspace(60, 32, 34); y = np.linspace(54, 20, 34); c.line("LOW PRESSURE", [(q * math.sin(a), h, q * math.cos(a)) for a, q, h in zip(th, r, y)], LEMON, 4.2, 22.0, 5, first=6, r=0.25)
    ink3 = []; c3.terrain(s, t, M3, ink3); c.parts.setdefault("paint", []).extend(ink3); c3.repaint(s, t, c, M3, past, names, eyes, flat); c3.tame(s)
    c.flush(("paint", "cloth", "mural", "mirror")); c.flush(("glow", "air")); c3.plain(s)
    bad = ck.clearance(c); print("clearance:", "PASS" if not bad else "\n  ".join(["FAIL"] + bad)); sky = os.path.join(out_dir, "panorama.jpg")
    if "--keep-sky" not in sys.argv or not os.path.exists(sky):
        art.paint_sky(sky)
    out, errors = ck.finish(s, SLUG, sky, split=True)
    from mapforge.mapdata import MapData
    for row in ck.line_check(c, MapData(out).collision_bvh()):
        print(" ", row)
    same = ck.only_added(os.path.join(ck.LANE, SLUG, "backup", "forge-cloudweir.20261222_1810"), out)
    more = [dict(name="b0-plaza", position=[-30, 2.0, -34], yaw=40, pitch=-38, fov=90), dict(name="b1-mouth", position=[-70, 62, -86], yaw=40, pitch=-8, fov=80), dict(name="b2-deck", position=[-128, 27, -8], yaw=88, pitch=-12, fov=90), dict(name="b3-high", position=[120, 66, 96], yaw=232, pitch=4, fov=85)]
    json.dump(dict(shots, shots=shots["shots"] + [dict(q, kind="view") for q in more]), open(os.path.join(ck.LANE, SLUG, "shots.json"), "w"))
    if "--look" in sys.argv:
        ck.previews(out, shots["shots"] + more, os.path.join(ck.LANE, SLUG, "proof", "look"), 800, 450, [a[7:] for a in sys.argv if a.startswith("--only=")] or None)
    if "--install" in sys.argv:
        if errors or bad or not same:
            sys.exit("not installed: the checks above failed")
        ck.install(out, SLUG)


if __name__ == "__main__":
    build_scene(do_ao="--no-ao" not in sys.argv)
