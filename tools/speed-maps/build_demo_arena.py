"""DEMO ARENA ("Quarry Light") - the mapforge reference map.

A sunken sandstone quarry at golden hour: terraced strata walls, a creek with an arched footbridge, a two-storey
pump house with interior stairs, a stone sniper tower reached by a jump pad, shipping-container cover, scaffold,
pines on the terraces. ~150 m play area, 16 FFA spawns, 2 teams x 8, 26 loot sites.

Third coat (0.3.0): everything is printed now, nothing is photographed. The floor is a disco floor cut into the ground, the crates are creatures, the
quarry walls hold a crowd. See coat_print.py (cut paper, cut ground), coat_quarry3*.py. The old parts are hidden, their colliders untouched.

Second coat (0.3.0): dusk after the last bus. Someone stole a mirror ball the size of a house and hung it from a quarry crane,
inside a flown stage ring, over a light-up dance floor. The old arena underneath is untouched: this script still builds it line by
line (it is a copy of mapforge/examples/demo_arena.py), then coat() only adds. See coatkit.py.

    coat_heavy.sh python3 build_demo_arena.py [--ao] [--keep-sky] [--look] [--install]
"""
import json
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.expanduser("~/ashfall/tools/mapforge"))
import mapforge as mf  # noqa: E402
import coatkit as ck  # noqa: E402
import coat_quarry_art as art  # noqa: E402
import coat_print as cp  # noqa: E402
import coat_quarry3 as q3  # noqa: E402
import coat_quarry3_set as third  # noqa: E402
import coat_quarry3_walls as w3  # noqa: E402
import coat_quarry3_rooms as rooms  # noqa: E402
from coatkit import frame, rgb, smooth, spline, tangents, unit  # noqa: E402

SEED = 7
s = mf.Scene("demo-arena", title="Quarry Light", creator="mapforge A2", env="golden_hour")
s.host_preset('QUARRY SCRAMBLE', mode='respawn', teams=0, max_players=6, walk=1.15, fling=1.35, damage=1.25)
SKY = "ql_sky.jpg"
s.env.sky(mode="panorama", panorama=SKY, sunGlow=0.0, energy=1.0, yaw=0.0, zenith=(0.02, 0.12, 0.16), horizon=(0.80, 0.30, 0.44), nadir=(0.11, 0.07, 0.19), clouds=0.0)
s.env.sun(azimuth=250, elevation=36, color="#ffb29e", intensity=1.02, shadows=True, shadowStrength=0.72)
s.env.ambient(sky="#5aa6b4", equator="#777aa6", ground="#5a3463", intensity=1.12)
s.env.fog(density=0.0, color=(0.80, 0.30, 0.44), enabled=False)
s.env.reflections(1.0); s.env.data["reflections"]["probe"] = [5.0, 90.0, -5.0]
s.env.light_pool(max=6, distance=60)

# ----------------------------------------------------------------------------- materials (one palette: desert_dusk)
grass = mf.mat.sand(color="#86a9ae", dark="#6d8f9b", ripples=0.22, tile=9, name="quarry_dirt", roughness=1.0, normal=0.35)
cliff = mf.mat.cliff_strata(tile=26, colors=("#386c7a", "#5f99a0", "#2c5060", "#dc7d96", "#47808a"), name="cliff_stone")
water = mf.mat.water(color="#7a2f62", deep="#1f1a3c", name="creek_water")
conc = mf.mat.concrete(color="#a9b3b4", stains=0.6, seams=1, tile=4)
conc_dark = conc.variant("concrete_dark", tint="#7f9298")
planks = mf.mat.wood_planks(color="#8a5a52", tile=1.6, name="wood_deck")
bark = mf.mat.bark(name="wood_bark", size=256)
leaves = mf.mat.leaves(color="#a8325f", dark="#4a1840", light="#ff6f8e", name="leaves_grass")
needles = mf.mat.leaves(color="#1c5a5c", dark="#0c2c36", light="#3f9a8c", name="needles_grass")
stone = mf.mat.stone_blocks(color="#8b9aa2", mortar="#3b4750", tile=3.0, name="tower_stone")
rockm = mf.mat.rock(color="#5f7e88", dark="#2c4350", light="#a07f98", tile=5, name="boulder_stone")
steel = mf.mat.brushed_steel(name="rail_metal", tile=2, size=256)
cont = mf.mat.corrugated(color="#d9d6d0", rust=0.3, tile=2.4, name="container_metal")
cont_red, cont_blue, cont_teal = cont.variant("container_metal_red", tint="#ff3f7f"), \
    cont.variant("container_metal_blue", tint="#1d6f7a"), cont.variant("container_metal_teal", tint="#ffb93a")
roofing = mf.mat.corrugated(color="#7d7368", rust=0.5, tile=2.0, name="roof_metal")
crate = mf.mat.wood_planks(color="#a07a6c", planks=3, tile=1.2, name="crate_wood", size=256)
hazard = mf.mat.hazard(name="hazard_metal", size=256)

# ----------------------------------------------------------------------------- terrain: quarry bowl + rim mountains
t = mf.Terrain(size=360, res=1.5)
t.fbm(amp=1.2, scale=40, seed=SEED)                                            # gentle floor undulation
t.add(lambda X, Z: 30 * t.ring_mask(78, 112) * (0.75 + 0.25 * mf.noise.fbm2(X / 70, Z / 70, 3, seed=SEED + 1)))
t.terrace(step=5.5, sharpness=0.8, amount=0.85, mask=t.ring_mask(76, 120))     # quarry benches
t.ridged(amp=55, scale=150, seed=SEED + 2, mask=t.ring_mask(120, 175))         # skyline beyond the rim
t.erode(8, talus=1.1)
t.river([(-200, -34), (-70, -24), (0, -28), (70, -20), (200, -30)], width=9, depth=2.6, bank=7,
        paint=(0.95, 0.86, 0.66))
# building lots and the warm-up yard
t.flatten_rect(4, 4, 30, 26, height=0.6, falloff=8)
t.flatten((-40, 35), 9, height=0.8, falloff=8)
t.flatten((-24, 35), 3, height=0.8, falloff=5)
t.flatten((0, -60), 9, height=0.4, falloff=8)
t.road([(-70, 10), (-30, 0), (0, -14), (16, -16), (40, 0), (70, 24)], width=5, falloff=4, paint=(0.82, 0.74, 0.6))
t.paint_radial((-40, 35), 8, (0.85, 0.78, 0.66), falloff=4)
s.bounds(-85, -85, 85, 85)
# collision: exactly the old one. The picture: a crack-free adaptive mesh with a fifth of the triangles (3 cm where people stand),
# added by coat() because the colored light pools are painted into it.
s.add(t.mesh(1, ao=False, inner=(-125, -125, 125, 125), outer_lod=4), grass, collide="mesh", visible=False)
s.add(t.skirt(lod=2), cliff, collide=None, shadows=False)
s.add(t.water(-1.7).scale(0.6, 1, 0.6, about=(0, -1.7, 0)), water, collide=None, shadows=False)
H = t.height_at

# ----------------------------------------------------------------------------- arched footbridge over the creek
bx = 12.0
path = mf.catmull_rom([(bx, H(bx, -40) + 0.05, -40), (bx, 1.3, -32), (bx, 2.2, -27), (bx, 1.3, -22), (bx, H(bx, -15) + 0.05, -15)], 6)
deck = mf.sweep([(-2.0, -0.35), (2.0, -0.35), (2.0, 0.0), (-2.0, 0.0)], path, smooth=False)
s.add(deck, planks, collide="mesh")
for side in (-1.85, 1.85):
    s.add(mf.railing(path + [side, 0, 0], 1.0, post_spacing=1.5), steel, collide=None, vis_range=90)
for z in (-32, -22):
    s.add(mf.box(4.6, 3.0, 1.2, bevel=0.06).move(bx, -2.4, z), stone, collide="box")    # stone piers
# stepping stones further west
for i, (x, z) in enumerate([(-46, -34), (-44, -30.5), (-47, -27), (-45, -23.5)]):
    s.add(mf.rock(2.2, seed=40 + i, flatness=0.45).move(x, -1.9, z), rockm, collide="mesh", shadows=False)

# ----------------------------------------------------------------------------- pump house (2 storeys, interior)
ph = s.group((17, 0.6, 15), yaw=8); house = []
W_, D_, HT = 14.0, 10.0, 3.6
for f in range(2):
    y = f * HT
    doors = [("s", -3, 1.6), ("w", 1, 1.4)] if f == 0 else [("e", -2, 1.4)]
    wins = [("n", -4, 2.2, 1.3, 1.0), ("n", 3, 2.2, 1.3, 1.0), ("s", 3, 2.6, 1.3, 1.0), ("e", 2, 1.8, 1.3, 1.0)]
    house.append(ph.group((0, y, 0)).add(mf.room(W_, D_, HT, 0.3, doors=doors, windows=wins, floor=(f == 0), floor_t=0.3),
                            conc if f == 0 else conc_dark))
# upper floor with a stairwell along the north wall (x -7..-1.6, z 3.2..5)
upper = [ph.add(mf.slab(8.4, D_, 0.25).move(2.8, HT, 0), planks, collide="box"),
         ph.add(mf.slab(5.4, D_ - 1.8, 0.25).move(-4.3, HT, -0.9), planks, collide="box")]
stairs_ = ph.add(mf.stairs(1.6, HT, 5.0).rotate(y=90).move(-4.2, 0, D_ / 2 - 0.9), conc_dark, collide="mesh")
ph.add(mf.roof_flat(W_ + 0.6, D_ + 0.6, parapet=0.9, t=0.3).move(0, 2 * HT + 0.25, 0), conc_dark, collide="box")
ph.add(mf.box(2.4, 0.6, 2.4, bevel=0.05).move(3, 2 * HT + 0.25, -1), steel, collide="box")    # roof vent block
ph.add(mf.ladder(2 * HT + 1.2).move(W_ / 2 + 0.55, 0, 3.5), steel, collide=None)
ph.add(mf.tube([(W_ / 2 + 0.5, 0.2, -4.6), (W_ / 2 + 0.5, 2 * HT, -4.6), (W_ / 2 - 1.0, 2 * HT + 0.9, -4.6)], 0.18, 8), steel, collide=None)
ph.loot((3, 0.05, -1)); ph.loot((-3, 0.05, 2)); ph.loot((3, HT + 0.3, 1)); ph.loot((-2, 2 * HT + 0.3, 2))
ph.health_station((5.5, 0.05, 3.0), radius=1.0)

# ----------------------------------------------------------------------------- stone sniper tower + jump pad
tw = s.group((-40, 0.8, 35))
tw.add(mf.lathe([(4.2, -1.0), (4.0, 0.0), (3.3, 17.0), (3.8, 17.4), (3.8, 18.0)], 18), stone, collide="mesh")
tw.add(mf.slab(9.0, 9.0, 0.4).move(0, 18.4, 0), planks, collide="box")
ring_path = [(4.3 * math.sin(a), 18.4, 4.3 * math.cos(a)) for a in np.linspace(0, 2 * np.pi, 17)]
tw.add(mf.railing(ring_path, 1.05, post_spacing=1.8), steel, collide=None)
for a in (45, 135, 225, 315):   # open-top lookout (the jump pad drops you in from above): four lantern posts
    px_, pz_ = 4.0 * math.sin(math.radians(a)), 4.0 * math.cos(math.radians(a))
    tw.add(mf.beam((px_, 18.4, pz_), (px_, 20.2, pz_), 0.22), planks, collide="box")
    tw.add(mf.box(0.4, 0.4, 0.4).move(px_, 20.2, pz_), mf.mat.neon("#ffc46b", 1.6, name="lantern_glow"), collide=None)
    s.light(tw.point((px_, 20.4, pz_)), "#ffb15a", intensity=1.5, range=9)
for y in range(3, 17, 3):
    r = 4.0 - 0.7 * y / 17
    for a in (0, 120, 240):
        tw.add(mf.box(1.3, 0.35, 0.6, bevel=0.04).rotate(y=a).move(r * math.sin(math.radians(a)), y, r * math.cos(math.radians(a))),
               stone, collide="box")
tw.loot((1.8, 18.65, 1.8)); tw.loot((-2.0, 18.65, -1.5))
s.jump_pad((-40 + 16, H(-24, 35) + 0.05, 35), normal=(-0.174, 0.985, 0), speed=24)   # lands on the lookout

# ----------------------------------------------------------------------------- containers, crates, barriers
rng = np.random.default_rng(SEED)
cont_spots = [(-18, -8, 15), (-22, -4, 105), (32, -40, 80), (-60, 2, 70), (50, 42, 10), (-10, 52, 95),
              (55, -52, 30), (-28, -52, 160), (42, 24, 95), (-58, -46, 45)]
cmats = [cont_red, cont_blue, cont_teal]
cont_items = []
for i, (x, z, yaw) in enumerate(cont_spots):
    y = float(min(H(x - 2, z), H(x + 2, z), H(x, z - 1), H(x, z + 1)))
    box = mf.box(6.06, 2.6, 2.44, bevel=0.05).rotate(y=yaw).move(x, y, z)
    cont_items.append((s.add(box, cmats[i % 3], collide="box"), yaw, i))
    if i % 3 == 0:  # stacked pair, loot on the top one
        cont_items.append((s.add(mf.box(6.06, 2.6, 2.44, bevel=0.05).rotate(y=yaw + 90).move(x, y + 2.6, z), cmats[(i + 1) % 3], collide="box"), yaw + 90, i + 4))
        s.loot((x, y + 5.25, z))
    else:
        s.loot((x, y + 2.65, z))
for k, (x, z) in enumerate([(-6, 22), (34, -6), (-30, 14), (24, 46), (-48, -10), (60, -10)]):
    y = H(x, z)
    for j in range(3):
        sz = rng.uniform(1.0, 1.4)
        s.add(mf.box(sz, sz, sz, bevel=0.05).rotate(y=rng.uniform(0, 90)).move(x + rng.uniform(-1.5, 1.5), y - 0.05, z + rng.uniform(-1.5, 1.5)),
              crate, collide="box")
    s.loot((x + 2.5, y + 0.05, z))
barrier = mf.extrude_xy([(-0.35, 0), (0.35, 0), (0.15, 1.0), (-0.15, 1.0)], 3.0)
for x, z, yaw in [(-12, -46, 10), (-8, -46, -5), (26, -48, 20), (-70, 20, 80), (70, 6, 100), (0, 34, 0), (4, 34, 0)]:
    s.add(barrier.copy().rotate(y=yaw).move(x, H(x, z) - 0.05, z), conc, collide="bbox")

# broken stone walls + rubble: mid-field cover that breaks the long lanes across the quarry floor
ruins = [((-34, -2), (-24, 4)), ((24, -18), (32, -14)), ((-14, 40), (-4, 44)), ((44, 52), (52, 44)),
         ((-56, 34), (-50, 44)), ((-30, -62), (-20, -66)), ((36, -62), (46, -58)), ((58, 20), (64, 30)),
         ((-66, -10), (-62, -2)), ((10, 60), (20, 62))]
ruin_items = []
for i, ((x0, z0), (x1, z1)) in enumerate(ruins):
    ruin_items.append(len(s.items)); mf.prefabs.ruin_wall(s, (x0, H(x0, z0) - 0.3, z0), (x1, H(x1, z1) - 0.3, z1), height=3.6 + (i % 3) * 0.8, seed=20 + i, mat=stone)

# scaffold climbing frame by the pump house, with a hazard-striped landing
s.add(mf.scaffold(6, 9, 3, levels=3).move(-6, H(-6, 4), 4), steel, collide="mesh")
s.add(mf.slab(3.0, 3.0, 0.08).move(-6, H(-6, 4) + 9.05, 4), hazard, collide=None)
s.loot((-6, H(-6, 4) + 9.1, 4))

# ----------------------------------------------------------------------------- gameplay
s.kill_floor(-12)
s.warmup((0, H(0, -60) + 0.05, -60))
# FFA spawns tucked behind cover: the outward side of every container / ruin wall, facing the centre;
# farthest-point sampling keeps the 16 chosen ones spread out
anchors = [(x, z, 4.8) for x, z, _ in cont_spots] + [((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, 2.6) for a, b in ruins]
cands = []
for ax, az, off in anchors:
    d = math.hypot(ax, az) or 1.0
    x, z = ax + ax / d * off, az + az / d * off
    if abs(z + 27) < 9:      # never in the creek
        continue
    cands.append((x, z))
chosen = [cands[0]]
while len(chosen) < min(16, len(cands)):
    best = max(cands, key=lambda c: min(math.hypot(c[0] - q[0], c[1] - q[1]) for q in chosen))
    chosen.append(best)
for x, z in chosen:
    s.spawn((x, H(x, z) + 0.05, z), yaw=math.degrees(math.atan2(-x, -z)))
for team, sx in ((1, -1), (2, 1)):
    for k in range(8):
        z = -42 + k * 12
        x = sx * (66 + 4 * (k % 2))
        if abs(z + 27) < 8:
            z += 9
        s.team_spawn(team, (x, H(x, z) + 0.05, z), yaw=90 if sx < 0 else 270)
for x, z in [(-20, -20), (40, -30), (0, 8), (-62, -24), (62, 52), (-62, 56)]:
    s.loot((x, H(x, z) + 0.05, z))
s.health_station((-28, H(-28, -14) + 0.05, -14))
s.jump_pad((50, H(50, -10) + 0.05, -10), speed=20)
s.team_launch(pods=False)

# ----------------------------------------------------------------------------- vegetation and rocks
keep_out = [(17, 15, 14), (-40, 35, 10), (bx, -28, 10), (0, -60, 12), (-6, 4, 6)] + [(x, z, 5) for x, z, _ in cont_spots]
keep_out += [((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, 8) for a, b in ruins]
keep_out += [(p["position"][0], p["position"][2], 7.0) for p in s.ffa + [q for pts in s.teams.values() for q in pts]]
keep_out += [(p["position"][0], p["position"][2], 2.5) for p in s.caches]
pt, pn = mf.tree_pine(12, seed=3)
pt2, pn2 = mf.tree_pine(9, seed=8)
rt, rc = mf.tree_round(8, seed=5)
pines = mf.scatter(t, 70, min_dist=10, slope_max=32, y_range=(6, 60), avoid=keep_out, seed=11, scale=(0.8, 1.3))
pines += mf.scatter(t, 14, min_dist=14, slope_max=20, y_range=(-0.5, 3), avoid=keep_out + [(0, 0, 45)], seed=12)
s.instances(pt, bark, pines[::2], collide="mesh", shadows=True)
s.instances(pn, needles, pines[::2], collide=None, shadows=True)
s.instances(pt2, bark, pines[1::2], collide="mesh", shadows=True)
s.instances(pn2, needles, pines[1::2], collide=None, shadows=True)
rounds = mf.scatter(t, 12, min_dist=16, slope_max=12, y_range=(-0.5, 3), avoid=keep_out + [(0, 0, 30)], seed=13)
s.instances(rt, bark, rounds, collide="mesh")
s.instances(rc, leaves, rounds, collide=None)
rock_places = mf.scatter(t, 26, min_dist=12, slope_max=40, y_range=(-1, 12), avoid=keep_out, seed=14, scale=(0.7, 1.6))
for i, p in enumerate(rock_places):
    s.add(mf.boulder_cluster(3, 2.2, (0.8, 2.6), seed=60 + i).place(**p), rockm, collide="mesh", shadows=False)

# ============================================================================= the second coat: everything below only adds
PINK, HOT, CREAM, MINT, TEAL, GOLD, CORAL, INK, PLUM, WHITE = "#ff2f7c", "#ff5f9f", "#fbe6c8", "#8be8c8", "#1fb8ac", "#ffc02e", "#ff7a5c", "#10151c", "#40164a", "#fff6e2"
ORANGE, STEEL = "#e8622c", "#39434c"
coat = ck.Coat(s, mural=rooms.material(), mural_cells=(2, 4)); third.light(s)
coat.mat["paint"] = mf.Material("coat_paint_metal", roughness=0.95, metallic=0.0)                  # same name (the boxes carry it), no picture: flat color
C = np.array([5.0, 31.0, -5.0]); R = 8.5                                                    # the ball
RY, RR = 38.0, 27.0                                                                          # the stage ring
lamps = []


def on_ring(az, r=RR, y=RY):
    return np.array([C[0] + r * math.sin(math.radians(az)), y, C[2] + r * math.cos(math.radians(az))])


def walls():
    """Murals on the walls and the pump house, creatures on the crates, bulbs along the bridge."""
    T3.walls(ruin_items, ruins); T3.crates(cont_items, cont_spots)
    a = math.radians(8.0); f = lambda x, z: np.array([x * math.cos(a) + z * math.sin(a), 0, -x * math.sin(a) + z * math.cos(a)])  # noqa: E731
    for d, cell in ((f(0, -1), 7), (f(-1, 0), 4), (f(0, 1), 3), (f(1, 0), 2)):
        coat.repaint_all(house, d, cell, outer=0.12, tint=1.0)
    for side in (-1.85, 1.85):                                                               # bulbs along the bridge
        for k in range(2, len(path) - 2, 2):
            coat.bead(np.array(path[k]) + [side, 1.12, 0], 0.10, (GOLD, PINK)[k // 2 % 2])


def ball():
    r = np.random.default_rng(8); core = mf.sphere(R * 0.975, 24, 14).move(*C) if hasattr(mf, "sphere") else mf.icosphere(R * 0.975, 3).move(*C); coat.B("paint", core, "#161a22", collider=mf.icosphere(R * 1.0, 2).move(*C))
    P, N, col, GP, gc = [], [], [], [], []; n = 23
    for i in range(n):
        a0, a1 = -math.pi / 2 + math.pi * i / n, -math.pi / 2 + math.pi * (i + 1) / n; am = (a0 + a1) / 2; m = max(5, int(round(2 * n * math.cos(am))))
        for j in range(m):
            t = 2 * math.pi * (j + 0.5 * (i % 2)) / m; hw, hh = math.pi / m * 0.94, (a1 - a0) / 2 * 0.94; g = np.array([[math.cos(am + v * hh) * math.sin(t + u * hw), math.sin(am + v * hh), math.cos(am + v * hh) * math.cos(t + u * hw)] for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))]); nn = unit(g.mean(0) + r.normal(0, 0.045, 3)); x = r.random()
            if x < 0.03:
                continue
            q = C + R * g
            if x < (0.17 if am > -0.3 else 0.34):
                GP.append(q); gc.append(rgb((WHITE, WHITE, HOT, MINT, GOLD)[r.integers(5)]))
            else:
                P.append(q); N.append(np.repeat(nn[None], 4, 0)); col.append(rgb((WHITE, "#d8f4ee", "#ffd9e6", "#c9d6e8")[r.integers(4)]) * r.uniform(0.72, 1.0))
    for q, c, key in ((P, col, "mirror"), (GP, gc, "glow")):
        n4 = len(q); V = np.array(q).reshape(-1, 3); I = (np.arange(n4)[:, None, None] * 4 + np.array([[0, 1, 2], [0, 2, 3]])).reshape(-1, 3); f_ = np.cross(V[I[:, 1]] - V[I[:, 0]], V[I[:, 2]] - V[I[:, 0]]); out_ = (f_ * (V[I[:, 0]] - C)).sum(1) > 0; I = np.where(out_[:, None], I, I[:, ::-1])
        m = mf.Mesh(V, I, np.array(N).reshape(-1, 3) if key == "mirror" else None, V[:, :2]); m.C[:, :3] = np.float32(np.repeat(np.array(c), 4, 0)); coat.parts.setdefault(key, []).append(m)
    for k in range(4):                                                                       # the grab that stole it
        t = math.radians(20 + 90 * k); q = [C + (R + 0.45 + 0.5 * (j == 0)) * np.array([math.cos(b) * math.sin(t), math.sin(b), math.cos(b) * math.cos(t)]) for j, b in enumerate(np.radians([84, 66, 48, 30, 14, 2]))]
        for j, (a, b) in enumerate(zip(q[:-1], q[1:])):
            coat.rod(a, b, 0.52 - 0.06 * j, ORANGE, 5, "box", r1=0.52 - 0.06 * (j + 1))
        coat.rod(q[-1], q[-1] + (C + R * 0.96 * unit(q[-1] - C) - q[-1]) * 1.0 - [0, 0.9, 0], 0.22, INK, 4, r1=0.05)
    coat.soft(C, 17.0, HOT, 0.30, n=16); top = C + [0, R + 1.0, 0]; coat.B("paint", mf.cylinder(1.5, 1.6, 10).move(top[0], top[1] - 0.6, top[2]), ORANGE, "mesh"); coat.lamp(C + [0, -R - 3, 0], HOT, 60, 26)
    for az, c in ((45, PINK), (135, MINT), (225, GOLD), (315, WHITE)):                       # four followspots make it blaze
        p = on_ring(az, RR - 1, RY - 0.8); q = C + unit(p - C) * R; coat.bead(p, 0.42, c); coat.soft(p, 1.8, c, 0.5); coat.beam(p, q, 0.35, 3.2, c, 0.26, 2); coat.slab(p + unit(p - C) * 0.7, (0.9, 0.9, 1.3), INK, yaw=az, solid=False)


def crane():
    base = np.array([-93.5, 22.0, 54.0]); y = 58.0; mast = np.array([base[0], y, base[2]]); d = unit([C[0] - base[0], 0, C[2] - base[2]]); far = float(np.hypot(C[0] - base[0], C[2] - base[2])); w = 3.0
    coat.truss(base, mast, w, ORANGE, 3.6, 0.11); s._box_row((base + mast) / 2, (w, y - base[1], w), frame(base, d)[:3, :3], "world", "coat_paint_metal")
    tip, tail = mast + d * (far + 16), mast - d * 30; coat.truss(tail, tip, 2.4, ORANGE, 3.4, 0.085, 3); s._box_row((tail + tip) / 2, (2.4, 2.2, float(np.linalg.norm(tip - tail))), frame(tail, d)[:3, :3], "world", "coat_paint_metal")
    apex = mast + [0, 11, 0]; coat.truss(mast, apex, 1.8, ORANGE, 3.0, 0.09)
    for q in (mast + d * 45, mast + d * 95, tail + d * 2):
        coat.rod(apex, q + [0, 1.0, 0], 0.07, STEEL, 3)
    coat.slab(tail + d * 4 - [0, 2.2, 0], (3.4, 3.4, 5.0), INK, yaw=math.degrees(math.atan2(d[0], d[2]))); coat.slab(mast + d * 3.4 - [0, 2.4, 0], (2.4, 2.6, 2.8), CREAM, yaw=math.degrees(math.atan2(d[0], d[2]))); coat.bead(apex + [0, 0.6, 0], 0.7, PINK); coat.soft(apex + [0, 0.6, 0], 4.5, PINK, 0.5)
    for q in range(6, int(far) + 14, 5):
        coat.bead(mast + d * q - [0, 1.35, 0], 0.26, (GOLD, WHITE)[q % 2])
    hook = mast + d * far - [0, 1.5, 0]
    for k in (-0.5, 0.5):
        coat.rod(hook + [k, 0, 0], C + [k, R + 1.6, 0], 0.09, STEEL, 4)
    return hook


def ring(hook):
    n = 8; P = [on_ring(22.5 + 45 * k) for k in range(n)]
    for a, b in zip(P, P[1:] + P[:1]):
        coat.truss(a, b, 1.5, "#c9d2d4", 2.1, 0.06); d = b - a; s._box_row((a + b) / 2, (1.4, 1.4, float(np.linalg.norm(d))), frame(a, d)[:3, :3], "world", "coat_paint_metal")
        for t in (0.25, 0.5, 0.75):
            q = a + d * t - [0, 1.1, 0]; coat.bead(q, 0.24, (PINK, GOLD, MINT)[int(t * 4) % 3])
    for p in P:
        coat.rod(p + [0, 0.7, 0], hook, 0.045, STEEL, 3)
    return P


def cones(M, w, h, z, r, tint, seg=9):
    """Speaker cones on a front face (x across, y up)."""
    a = np.arange(seg) / seg * 2 * math.pi
    for x in (-w, w):
        for rad, dz, c in ((r, 0.0, tint), (r * 0.55, 0.03, INK)):
            V = np.concatenate([[[x, h, z + dz + 0.02]], np.stack([x + rad * np.cos(a), h + rad * np.sin(a), 0 * a + z + dz + 0.02], 1)]) @ M[:3, :3].T + M[:3, 3]; I = np.array([[0, 1 + k, 1 + (k + 1) % seg] for k in range(seg)]); m = mf.Mesh(V, I, None, V[:, :2])
            if m.N[0] @ M[:3, 2] < 0:
                m.flip()
            coat.B("paint", m, c)


def rig():
    """What hangs from the ring: speaker arrays and four stages in the air. All solid, all reachable cover."""
    for az, n, c in ((67.5, 7, PINK), (157.5, 7, GOLD), (202.5, 6, MINT), (292.5, 7, PINK)):
        p = on_ring(az, RR * 0.93, RY - 2.4); out = unit((p - C) * [1, 0, 1]); pos = p.copy(); tilt = 0.0
        for e in (-1.2, 1.2):
            coat.rod(p + np.cross(out, [0, 1, 0]) * e + [0, 0.5, 0], p + np.cross(out, [0, 1, 0]) * e + [0, 2.6, 0], 0.05, STEEL, 3)
        for k in range(n):
            tilt = 2.2 * k + 0.5 * k * k; d = unit(out - [0, math.tan(math.radians(tilt)), 0]); M = frame(pos, d); coat.B("paint", mf.box(3.6, 1.16, 1.9, 0).move(0, -0.58, 0).transform(M), INK if k % 3 else c, "box"); cones(M, 0.92, 0, 0.95, 0.46, CREAM if k % 3 else INK); pos = pos - M[:3, 1] * 1.22
    for az, y, c in ((0, 19.5, PINK), (90, 15.0, GOLD), (180, 20.5, MINT), (247.5, 14.5, PINK)):
        p = on_ring(az, RR * 0.96 if az % 45 else RR * 0.924, y); yaw = az; M = frame(p, [math.sin(math.radians(az)), 0, math.cos(math.radians(az))]); q = lambda x, h, z: M[:3, 3] + M[:3, 0] * x + M[:3, 1] * h + M[:3, 2] * z  # noqa: E731
        coat.slab(p, (7.0, 0.35, 6.0), "#a56cf5", yaw=yaw, under=c); coat.slab(q(0, 0.75, 2.85), (7.0, 1.15, 0.3), CREAM, yaw=yaw); coat.slab(q(0, 0.75, -2.85), (3.0, 1.15, 0.3), CREAM, yaw=yaw)
        u = cp.Cut(q(0, 0.75, 3.01), M[:3, 2]); third.board(u, 6.95, 1.12, c); T3.cut(u); u = cp.Cut(q(0, 0.75, -3.01), -M[:3, 2]); third.board(u, 2.95, 1.12, c); T3.cut(u); coat.slab(q(-2.3, 0.85, 0.2), (1.5, 1.35, 1.3), INK, yaw=yaw + 12); cones(frame(q(-2.3, 0.85, 0.2), M[:3, 2]) , 0.0, 0.1, -0.64, 0.45, c)
        for x, z in ((-3.4, -2.9), (3.4, -2.9), (3.4, 2.9), (-3.4, 2.9)):
            coat.rod(q(x, 0.2, z), [q(x, 0, z)[0], RY - 0.6, q(x, 0, z)[2]] if True else None, 0.045, STEEL, 3)
        e = [q(x, -0.22, z) for x, z in ((-3.5, -3), (3.5, -3), (3.5, 3), (-3.5, 3))]
        for a, b in zip(e, e[1:] + e[:1]):
            coat.rod(a, b, 0.07, c, 3, key="glow")
        coat.beam(p - [0, 0.3, 0], (p[0], H(p[0], p[2]) + 0.1, p[2]), 0.8, 4.6, c, 0.13, 2); pass
    for az in (22.5, 112.5, 247.5, 337.5):                                                    # long drapes, soft: you fly through cloth
        p = on_ring(az, RR, RY - 0.9); t = unit(np.cross(p - C, [0, 1, 0]) * [1, 0, 1]); coat.cloth(p - t * 2.4, p + t * 2.4, 11.0, CREAM, 1.3, 0.45, int(az), 6, 12, 0.25, rows=[PINK, CREAM] * 3)


def rim():
    """The bowl becomes a big top: strings of bulbs from the grab to the rim, neon on the benches, a broken record against the cliff."""
    for k in range(9):
        az = 12 + 40 * k; r = 97.0; x, z = r * math.sin(math.radians(az)), r * math.cos(math.radians(az)); y = H(x, z); p = np.array([x, y + 7.0, z]); coat.rod([x, y - 1, z], p, 0.16, ORANGE, 5, "box"); col = [(PINK, GOLD), (MINT, WHITE), (GOLD, WHITE)][k % 3]; a = C + [0, R + 2.6, 0]; coat.bulbs(a, p, 7.0, col, 3.3, 0.21); coat.bead(p + [0, 0.4, 0], 0.4, col[0]); coat.soft(p + [0, 0.4, 0], 2.6, col[0], 0.4)
        c = ck.sagging(a, p, 7.0, 34)
        for j in range(8, 33, 2):                                                             # bunting between the bulbs
            q0, q1 = c[j], c[j] + (c[j + 1] - c[j]) * 0.62; m = mf.Mesh([q0, q1, (q0 + q1) / 2 - [0, 1.5, 0]], [[0, 1, 2]], None, [[0, 0], [1, 0], [0.5, 1]]); coat.B("cloth", m, (PINK, CREAM, TEAL, GOLD)[(j // 2 + k) % 4])
    az = 74; c = np.array([91.5 * math.sin(math.radians(az)), 14.0, 91.5 * math.cos(math.radians(az))]); f = unit(-c * [1, 0, 1] + [0, 34, 0]); M = frame(c, f); big = 12.0; seg = 44; a = np.linspace(0, 2 * math.pi, seg + 1); bite = lambda t: 1.0 - 0.22 * math.exp(-((t - 1.15) / 0.13) ** 2) - 0.34 * math.exp(-((t - 1.42) / 0.10) ** 2) - 0.12 * math.exp(-((t - 4.4) / 0.08) ** 2)  # noqa: E731
    for r0, r1, col, key in ((0.30, 0.34, INK, "paint"), (0.34, 0.52, "#171d26", "paint"), (0.52, 0.55, "#3f5a66", "paint"), (0.55, 0.74, "#10151c", "paint"), (0.74, 0.765, "#3f5a66", "paint"), (0.765, 0.97, "#171d26", "paint"), (0.97, 1.0, PINK, "glow"), (0.05, 0.22, CORAL, "paint"), (0.22, 0.30, CREAM, "paint")):
        V = np.array([M[:3, 3] + big * rr * bite(t) ** (1 if rr > 0.5 else 0) * (math.cos(t) * M[:3, 0] + math.sin(t) * M[:3, 1]) + M[:3, 2] * 0.18 for t in a for rr in (r0, r1)]); I = np.array([w for k in range(seg) for w in ((2 * k, 2 * k + 1, 2 * k + 3), (2 * k, 2 * k + 3, 2 * k + 2))]); m = mf.Mesh(V, I, None, V[:, :2])
        if m.N[0] @ M[:3, 2] < 0:
            m.flip()
        coat.B(key, m, col if key == "paint" else rgb(col))
    s._box_row(c, (big * 1.72, big * 1.72, 0.3), M[:3, :3], "world", "coat_paint_metal")
    for t0 in (0.9, 0.9 + math.pi):                                                           # light sliding over the grooves
        V = np.array([M[:3, 3] + big * rr * (math.cos(t) * M[:3, 0] + math.sin(t) * M[:3, 1]) + M[:3, 2] * 0.22 for t, rr in ((t0 - 0.13, 0.36), (t0 + 0.13, 0.36), (t0 + 0.13, 0.95), (t0 - 0.13, 0.95))]); m = ck.quads_mesh(V[None], np.array([[*rgb("#9fe6e0"), 0.34]])); coat.parts.setdefault("air", []).append(m)


def gear():
    """Dead stage gear on the ground: solid, away from spawns, pads and lanes, and off the open middle."""
    for k, (x, z, yaw, c) in enumerate(((-44, -18, 60, PINK), (48, 8, 250, MINT), (-54, 16, 95, GOLD), (28, 62, 190, PINK), (8, -50, 10, GOLD), (72, 64, 230, MINT), (-46, 60, 150, PINK), (-10, 14, 120, GOLD), (74, -66, 315, PINK), (-74, -66, 45, MINT), (38, 40, 200, GOLD), (-36, -44, 30, MINT))):
        y = float(min(H(x + a, z + b) for a in (-1, 1) for b in (-1, 1))) - 0.05
        for w, h, d, dx, by, tw in ((2.0, 1.5, 1.4, 0, 0, 0), (1.8, 1.3, 1.3, 0.15, 1.5, 14), (1.9, 1.35, 1.35, 2.3, 0, -20)):
            q = np.array([x, y + by + h / 2, z]) + frame([0, 0, 0], [math.sin(math.radians(yaw)), 0, math.cos(math.radians(yaw))])[:3, 0] * dx; M = frame(q, [math.sin(math.radians(yaw + tw)), 0, math.cos(math.radians(yaw + tw))]); coat.slab(q, (w, h, d), INK, yaw=yaw + tw); cc = c if by else (VIOLET, TEAL, CORAL, "#4a6af5")[(k + (dx > 1)) % 4]
            for e, (ax, wd, off) in enumerate(((M[:3, 2], w, d / 2), (-M[:3, 2], w, d / 2), (M[:3, 0], d, w / 2), (-M[:3, 0], d, w / 2))):
                u = cp.Cut(q + ax * (off + 0.004), ax)
                if e < 2:
                    third.face(u, wd, h, cc, GOLD if cc != GOLD else PINK, k + e + int(dx * 3))
                else:
                    third.cr.paper(u, wd, h, cc, 0.045)
                T3.cut(u)
            u = cp.Cut(q + [0, h / 2 + 0.004, 0], (0, 1, 0), M[:3, 2]); third.cr.paper(u, w, d, cc, 0.045); T3.cut(u)
        pts = [np.array([x, y + 2.2, z])] + [np.array([x + 1.4 * j * math.sin(yaw + 0.6 * j), 0, z + 1.4 * j * math.cos(yaw + 0.6 * j)]) for j in range(1, 6)]
        for p in pts[1:]:
            p[1] = H(p[0], p[2]) + 0.06
        for a, b in zip(pts[:-1], pts[1:]):
            coat.rod(a, b, 0.045, INK, 3)


def lines():
    coat.line("THE NEEDLE DROP", [(-37, 23.5, 32), (-22, 19, 19), (-6, 16.5, 5), (6, 16, -7), (20, 17.5, -20), (38, 22, -36), (58, 30, -54)], HOT, 4.6, 17.0, 5, first=12)
    th = np.radians(np.linspace(150, 150 + 500, 30)); r = np.interp(np.linspace(0, 1, 30), [0, 0.10, 0.24, 0.80, 0.90, 1.0], [46, 32, 18, 17.5, 30, 48]); y = np.interp(np.linspace(0, 1, 30), [0, 0.24, 0.5, 0.80, 1.0], [10, 13, 25, 33, 35])
    coat.line("THE GROOVE", [(C[0] + a * math.sin(t), b, C[2] + a * math.cos(t)) for t, a, b in zip(th, r, y)], MINT, 4.2, 18.0, 5, first=4)


VIOLET = "#8d4fe6"
ck.merge_variants(s, [(cont_red, cont), (cont_blue, cont), (cont_teal, cont), (conc_dark, conc)])
T3 = third.Third(globals()); walls(); IN = rooms.Rooms(T3, ph, house, upper, stairs_); IN.build(); ball(); HOOK = crane(); ring(HOOK); rig(); rim(); gear(); lines()
T3.trees(pines[::2] + pines[1::2], rounds, [it for it in s.items if s.mats[it.mat].name in ("wood_bark", "leaves_grass", "needles_grass")])
T3.rocks([it for it in s.items if s.mats[it.mat].name == "boulder_stone"], rock_places); third.old(T3)
IN.lights(s)                                                                                 # the old pair hung half a meter under the ceilings and burned a white hole into them
coat.parts.setdefault("paint", []).extend(q3.ground(s, t, H, T3.M)); T3.flush(); coat.flush(("paint", "cloth", "mural", "mirror"))
if "--ao" in sys.argv:                                                                        # off: baked shade is gray dirt on the prints
    s.bake_ao(rays=16, radius=3.5, strength=0.8)
IN.finish(s, T3.M)
coat.dots(C, 900, R + 1.0, 118.0, (WHITE, WHITE, HOT, MINT, GOLD), 0.24, 0.0088, 0.50, 0.30, 3, skip=lambda p: p[1] < 1.6)
for k in range(9):                                                                            # shafts from the ball to the floor
    a = math.radians(40 * k + 11); d = unit([math.sin(a) * 0.72, -1.0, math.cos(a) * 0.72]); q = C + d * R; e = q + d * ((q[1] - 0.3) / -d[1]); coat.beam(q, e, 0.25, 0.9, (WHITE, HOT, MINT)[k % 3], 0.17, 2)
coat.flush(("glow", "air"))

bad = ck.clearance(coat)
print("clearance:", "PASS" if not bad else "\n  ".join(["FAIL"] + bad))
os.makedirs(os.path.join(ck.HERE, "build", "demo-arena"), exist_ok=True); sky_path = os.path.join(ck.HERE, "build", "demo-arena", SKY)
if "--keep-sky" not in sys.argv or not os.path.exists(sky_path):
    art.paint_sky(sky_path)
T3.count(); third.plain(s)
out, errors = ck.finish(s, "demo-arena", sky_path, split=True)
from mapforge.mapdata import MapData  # noqa: E402
for row in ck.line_check(coat, MapData(out).collision_bvh()):
    print(" ", row)
same = ck.only_added(os.path.join(ck.LANE, "demo-arena", "backup", "forge-demo-arena.20261222_1810"), out)
BEAUTY = [dict(name="b0-floor", position=[30, 2.0, -8], yaw=275, pitch=-22, fov=90), dict(name="b1-tower", position=[-36, 21.5, 31], yaw=128, pitch=0, fov=90), dict(name="b2-air", position=[62, 34, -58], yaw=312, pitch=8, fov=90), dict(name="b3-creek", position=[-30, 2.0, -40], yaw=45, pitch=-20, fov=90)]
shots = json.load(open(os.path.join(ck.LANE, "ranking", "shots", "demo-arena.json"))); shots["shots"] = shots["shots"] + [dict(q, kind="view") for q in BEAUTY]; json.dump(shots, open(os.path.join(ck.LANE, "demo-arena", "shots.json"), "w"))
if "--look" in sys.argv:
    only = [a[7:] for a in sys.argv if a.startswith("--only=")]; ck.previews(out, shots["shots"], os.path.join(ck.LANE, "demo-arena", "proof", "look"), 800, 450, only or None)
if "--install" in sys.argv:
    if errors or bad or not same:
        sys.exit("not installed: the checks above failed")
    ck.install(out, "demo-arena")
