"""CEASEFIRE: the day all armies gave up and threw the biggest street party ever. Up the parade between tanks with flower beds in their barrels, down a
missile silo that is a slide now, across the war room (tea cups), up past the balloon herd, through a bomber full of mirror balls, out of its bomb bay
over the whole lap, through the wall the crowd is tearing down, the can-can of the boots, the jet carousel, home under a dove made of scrap."""
import json
import math
import os
import sys

import numpy as np

import trackkit as tk
from trackkit import V, mf, moved

BPM = 136
t = tk.Track("ceasefire", "CEASEFIRE", song="ceasefire", bpm=BPM, tagline="the day all armies gave up", far=1500)
rng = np.random.default_rng(1108)
LINE_Y, WAR = 26.0, -84.0                                                    # height of the start, floor of the war room
_part = t.part


def part(meshes, *a, **k):
    """Same as t.part, with all meshes of one material joined (fewer draw calls)."""
    rows, by = [], {}
    for q in meshes or ():
        m = q[1].copy(); m = tk.tinted(m, q[2]) if len(q) > 2 and q[2] is not None else m
        if id(q[0]) not in by:
            by[id(q[0])] = len(rows); rows.append((q[0], []))
        rows[by[id(q[0])]][1].append(m)
    return _part([(a_, mf.concat(ms)) for a_, ms in rows], *a, **k)


t.part = part

# =============================================================================================== the line
pen = t.pen(0, LINE_Y, 0, heading=0)
pen.straight(126.8, 0).mark("parade")                                        # between the stands, then a weave between the rolling tanks
pen.arc(135, 29.8, 0).arc(135, -61.4, 2).arc(135, 31.6, 2).mark("parade_end")
pen.arc(97.8, 88, 19.6).straight(26, 5).mark("lip")                          # up to the daisy
pen.straight(24, -6).straight(24, -15.5).straight(80.1, -72.1).straight(24, -15.5).straight(24, -5).mark("silo_end")      # no dive is steeper than 42 degrees: a pilot can look down 40
pen.straight(24, 0).mark("war").arc(98, 84, 0).straight(24, 0).mark("war_end")       # the round hall under the ground
pen.straight(24, 5).straight(24, 13).straight(132, 82).mark("tube_end")      # up the second tube
pen.straight(92.7, 41).arc(85, 70.8, 44.6).straight(4, 1.6).mark("herd").arc(85, -44.8, 21.2).straight(8, 1.4).mark("tail")      # the balloon herd
pen.straight(212, 1).mark("bay")                                             # the bomber
pen.straight(24, -6).straight(24, -15.5).straight(86.3, -77.8).straight(24, -15.5).straight(24, -5).mark("bottom")
pen.straight(34, 0).mark("wall_in").arc(64, -58, 0).arc(64, 58, 0).mark("wall_mid").arc(64, 58, 0).arc(64, -58, 0).mark("wall_out")
pen.straight(36, 0).arc(120, 50, -4).straight(120, -4).mark("cancan").straight(40, 0).arc(110, -34, 0).straight(30, 0).mark("jets")
pen.arc(88, 146, 4).mark("jets_end").straight(56, 14).mark("fort")            # up over the pillow fort, eye to eye with the dove
pen.arc(130, 38, 32).straight(74, 26).mark("crest").straight(24, 2)
pen.straight(24, -6).straight(62, -46).straight(24, -8).mark("low")
pen.go(0, LINE_Y, -200, 0, r=130.0).mark("yard").straight(200, 0)
pen.pts.pop()
t.line(pen, round_y=17.0)
S, L = t.s, t.length
if "--line" in sys.argv:
    p = t.P; T = t.T
    a, b = T[(np.arange(t.n) - 8) % t.n], T[(np.arange(t.n) + 8) % t.n]; rad = 16 / np.maximum(np.arccos(np.clip((a * b).sum(1), -1, 1)), 1e-5); print("tightest", rad.min().round(1), "at", int(rad.argmin()), "steepest", np.degrees(np.arcsin(T[:, 1])).min().round(1), np.degrees(np.arcsin(T[:, 1])).max().round(1))
    for i, j in tk._runs(rad < 46):
        print("  tight %d-%d %.0f" % (i, j, rad[i:j + 1].min()))
    q = np.arange(0, t.n, 4); P = p[q]
    for i, s in enumerate(q):
        g = np.abs(q - s); g = np.minimum(g, L - g); d = np.linalg.norm(P - P[i], axis=1); d[g < 140] = 1e9
        if d.min() < 42:
            print("  near", s, int(q[d.argmin()]), d.min().round(1))
    for k, v in sorted(t.marks.items(), key=lambda q: q[1]):
        print("  %-10s %5.0f" % (k, v), t.at(v).round(0), "heading %.0f" % (math.degrees(math.atan2(*t.fwd(v)[[0, 2]])) % 360))
    t.plan(); sys.exit()

import ceasefire_art as art                                                  # noqa: E402
from ceasefire_art import AQUA, CORAL, CREAM, FLAMINGO, INK, KHAKI, MINT, MUSTARD, NAVY, OLIVE, PINE, PLUM, TEAL, TOMATO  # noqa: E402
import ceasefire_kit as kit                                                  # noqa: E402
from ceasefire_kit import bent, bloom, both, carve, cbox, facing, grid_mesh, octa, on, path_bar, pic, pipe_along, place, plate, sag, shell, struts, two, upright  # noqa: E402

UPR, TAU = V(0, 1, 0), 2 * math.pi
NEON = "#19ffe0"

# =============================================================================================== air, light, materials
SKY = os.path.join(tk.STAGE, t.slug, "sky-%s.png" % art.rev(art.sky))
if not os.path.exists(SKY):
    art.sky(SKY)
t.sky("#f5688f", "#ffd9b8", "#157f76", light=0.78, floor=(0.17, 0.17, 0.16), panorama=SKY); t.fog("#ffc2b0", 0.00040); t.sun(250, 40, "#fff0d0", 1.20, glow=0.0); t.racers_light("#f0a0b0", "#c89890", "#3a7a74", 1.0)
t.cell = 520.0; t.exposure = 1.0; t.par = 41.0; t.roof = 210.0
t.gate_colour, t.gate_dark, t.gold_colour = "19ffe0", "17121f", "ffb51f"


def M(name, gen, **k):
    return t.mat(name, gen, **k, rev=art.rev(gen))


camo = M("camo", art.camo, tile=26.0, size=512, relief=0.0); steel = M("plate", art.plate, tile=16.0, size=512, relief=0.15); flat = M("flat", art.flat_paint, tile=9.0, size=256, relief=0.0); conc = M("conc", art.concrete, tile=36.0, size=1024, relief=0.15)
meadow = M("meadow", art.meadow, tile=90.0, size=1024, relief=0.0); mud = M("mud", art.mud, tile=60.0, size=1024, relief=0.10); balls = M("balls", art.balls, tile=18.0, size=512, relief=0.0); quilt = M("quilt", art.quilt, tile=16.0, size=512, relief=0.15); scrap = M("scrap", art.scrap, tile=32.0, size=1024, relief=0.15); water = M("water", art.water, tile=26.0, size=512, relief=0.0); mirror = M("mirror", art.mirror, tile=8.0, size=512, relief=0.0)
disco = M("disco", art.disco, kind="glow", tile=12.0, size=512, relief=0.0, emit=0.9)
pics = M("pics", art.pictures, kind="cut", tile=art.PM, size=art.SIZE, relief=0.0); glow = t.mat("glow", kind="glow", emit=1.3); haze = t.mat("haze", kind="beam")
neon = tk.Mat(); neon.name, neon.kind, neon.m, neon.emit = "neon", "glow", pics.m, 0.5
for q in t.mats.values():                                                    # unshaded materials never read roughness or occlusion: leave those maps out (half the memory)
    if q.m.unshaded and q.m.gen:
        q.m.textures = lambda f=q.m.textures: {k: v for k, v in f().items() if k != "orm"}
PAINT = {"flat": 9.0, "glow": 9.0, "neon": 0.0, "pics": 0.0}                    # materials that a moving part draws from the picture sheet, and their tile
_bake, _shift, RANGE = t._bake_part, t._append, {}


def on_sheet(m, tile):
    """A mesh in plain paint, moved to the patch of plain paint on the picture sheet: every triangle shifted by whole tiles, the big ones shrunk to one tile."""
    I = m.I.reshape(-1).astype(int); T = (m.UV[I] / tile).reshape(-1, 3, 2).astype(float); lo = T.min(1, keepdims=True); T = (T - lo) / np.maximum((T - lo).max((1, 2), keepdims=True), 1.0) + lo % 1.0
    u0, v0, u1, v1 = art.cell("paint", 2.0); uv = np.reshape(T, (-1, 2)) / 2.0 * [u1 - u0, v1 - v0] + [u0, v0]; key, at, inv = np.unique(np.round(np.c_[I, uv], 4), axis=0, return_index=True, return_inverse=True)
    q = mf.Mesh(m.P[I][at], inv.reshape(-1, 3), m.N[I][at], uv[at]); q.C = m.C[I][at].copy(); q.C[:, :3] *= 1.08; return q


def bake_part(p):
    """The light first, then everything that can be on the picture sheet becomes one mesh: one draw call instead of three or four."""
    _bake(p); rest, sheet = [], []
    for mat, m in p.meshes:
        k = PAINT.get(mat.name); (rest if k is None else sheet).append((mat, m) if k is None else on_sheet(m, k) if k else m)
    p.meshes = ([(pics, mf.concat(sheet))] if sheet else []) + rest


def append(sc, out):
    """Moving parts are not drawn from very far away."""
    _shift(sc, out); f = os.path.join(out, "map.json"); man = json.load(open(f))
    for p in t._parts():
        for c in p.chunks:
            man["chunkVisibilityRanges"][c] = float(RANGE.get(id(p), 0.0))
    json.dump(man, open(f, "w"), separators=(",", ":"))


t._bake_part, t._append = bake_part, append
COUNT, HELPERS = {}, ("paint", "put", "add", "prop", "propat")


def add(mat, mesh, tint=None, **k):
    n = len(t.items); t.add(mat, mesh, tint=tint, **k); f = sys._getframe(1)
    while f.f_code.co_name in HELPERS:
        f = f.f_back
    for it in t.items[n:]:
        COUNT[id(it)] = f.f_lineno


def paint(mesh, tint=1.0, **k):
    """A picture that keeps its own colors."""
    add(pics, mesh, tint, bake=False, **k)


def put(mat, mesh, s, lat=0.0, vert=0.0, tint=None, ry=0.0, rz=0.0, rx=0.0, level=True, **k):
    add(mat, t.put(mesh, s, lat, vert, level=level, rx=rx, ry=ry, rz=rz), tint, **k)


def prop(rows, x, y, z, yaw=0.0, k=1.0, pitch=0.0, roll=0.0, vis=0.0, soft=False):
    """A prop of the kit in the world; it looks toward azimuth yaw + 180 (yaw 0: south)."""
    for r in place(rows, x, y, z, yaw, pitch, roll, k):
        if r[0] in ("pics", "neon"):
            paint(r[1], 1.0 if r[2] is None else r[2], vis=vis, soft=soft)
        else:
            add(t.mats[r[0]], r[1], r[2], refine=False, vis=vis, soft=soft)


def propat(rows, s, lat, vert=None, turn=0.0, **k):
    """The same beside the line: on the ground when vert is None; turn 0 looks back at the pilot who comes."""
    p = t.off(s, lat, 0) if vert is None else t.off(s, lat, 0) + V(0, vert, 0); f = t.fwd(s); prop(rows, p[0], 0.0 if vert is None else p[1], p[2], math.degrees(math.atan2(f[0], f[2])) + turn, **k)


def live(rows):
    """Prop rows for a moving part: pictures shine a little, so that no light has to be baked for them."""
    return [((neon if r[0] in ("pics", "neon") else t.mats[r[0]]), r[1], r[2] if len(r) > 2 else None) for r in rows]


def look_at_line(p, s):
    """The yaw that turns a picture (which faces -z) from p toward the line at s."""
    d = t.at(s) - V(p); return math.degrees(math.atan2(-d[0], -d[2]))


def line_distance(P, s0, s1, step=1.0):
    P = np.asarray(P, float).reshape(-1, 3); Q = t.at(np.arange(s0, s1, step)); d = np.full(len(P), 1e9)
    for q in Q:
        d = np.minimum(d, np.linalg.norm(P - q, axis=1))
    return d


def flat_distance(X, Z, s0, s1, step=3.0):
    """Horizontal distance to a stretch of the line."""
    Q = t.at(np.arange(s0, s1, step)); d = np.full(np.shape(X), 1e9)
    for q in Q:
        d = np.minimum(d, np.hypot(X - q[0], Z - q[2]))
    return d


def quads(X, Z, y, size):
    """Flat squares with their middles at X, Z."""
    k = size / 2; P = np.stack([np.stack([X + a * k, np.full(len(X), y), Z + b * k], 1) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], 1).reshape(-1, 3); i = np.arange(len(X))[:, None] * 4; I = np.concatenate([i + [0, 2, 1], i + [0, 3, 2]]); return facing(mf.Mesh(P, I, np.tile([0, 1.0, 0], (len(P), 1)), P[:, [0, 2]].copy()), (0, 1, 0))


# =============================================================================================== the ground: no man's land gone to seed, a parade ground trodden into it
gx, gz = np.meshgrid(np.arange(-1395, 1440, 90.0), np.arange(-1575, 1440, 90.0)); gx, gz = gx.reshape(-1), gz.reshape(-1); k = np.hypot(gx - 60, gz + 150) < 1420; ground = quads(gx[k], gz[k], 0.0, 90.0)


def props_sheet():
    """--props: every model of the kit on the meadow, to be looked at one by one."""
    add(meadow, ground, refine=False); X = 60.0
    row = [kit.tank(OLIVE, 0), kit.tank(FLAMINGO, 1, TEAL), kit.tank(TEAL, 2, MUSTARD), place(kit.whale(0), 0, 14, 0), place(kit.whale(1, cols=(MINT, "#5fcfae")), 0, 14, 0), place(kit.whale(2, cols=(MUSTARD, "#f59a1a")), 0, 14, 0), place(kit.boot(), 0, 32, 0), kit.cup(0), kit.cup(1, MINT, NAVY), kit.missile() + place(kit.hat(4, 9), 1, 32, 0, roll=-14), place(kit.jet(), 0, 8, 0), place(kit.guitar(24, TOMATO), 0, 26, 0), place(bloom(14, 11), 0, 18, 0), kit.duck_pool(10), place([("quilt", kit.pillow(22, 14, 8), FLAMINGO)], 0, 9, 0)]
    for i, r in enumerate(row):
        prop(r, 300 + (i % 5) * 46 - 92, 0, -20 + (i // 5) * 62, yaw=(-25, 20, 0, 25, -20)[i % 5])
    t.build(); e = V(300, 62, -130)
    t.shot("props", e, V(300, 10, 40), fov=62, W=1800, H=1200, ss=2)


if "--props" in sys.argv:
    props_sheet(); sys.exit()

# =============================================================================================== rings, extras
t.gates = [0, 72, 146, 221, 312, 432, 520, 598, 668, 766, 850, 962, 1060, 1140, 1214, 1286, 1374, 1448, 1512, 1608, 1700, 1778, 1862, 1968, 2227, 2306, 2384, 2478, 2556, 2636, 2738, 2850, 2925, 3004, 3082, 3158, 3236, 3330, 3448, 3530, 3620, 3700]
t.radius(585, 812, 10.6); t.radius(813, 1000, 13.0); t.radius(1001, 1205, 10.6); t.radius(1500, 1800, 10.6)
GROUND = lambda pts: (lambda s: np.array([(x, y - t.at(s)[1]) for x, y in pts], float))      # noqa: E731  (lat, height above the meadow)


def group(rows, move="pump", centre=None, **k):
    """World-placed prop rows as one moving part."""
    c = np.mean([r[1].P.mean(0) for r in rows], 0) if centre is None else V(centre); return t.part([(a, m.copy().move(*(-c)), col) for a, m, col in live(rows)], move, pivot=c, world=True, **k)


def beside(rows, s, lat, h=0.0, turn=0.0, k=1.0, roll=0.0):
    """Prop rows moved into the world beside the line, h metres over the meadow."""
    p = t.off(s, lat, 0); f = t.fwd(s); return place(rows, p[0], h, p[2], math.degrees(math.atan2(f[0], f[2])) + turn, 0.0, roll, k)


HOP = dict(slide=(0, 1, 0), d0=0.0, d1=2.4, period=4)
# =============================================================================================== the parade
road = lambda s: 40.0 + 7.0 * np.sin(s / 31.0) + 4.0 * np.sin(s / 13.0 + 1.0)   # noqa: E731
PIPES = ((640, 760), (1070, 1180))                                            # where the slide and the bottle go through the ground
holes_ = lambda P: np.any([line_distance(P, *q) < 14.6 for q in PIPES], axis=0)   # noqa: E731
near_ = np.array([flat_distance(np.array([x]), np.array([z]), 640, 1180)[0] < 120 for x, z in zip(gx[k], gz[k])]); fx, fz = (np.repeat(q[near_], 25) + 18.0 * o for q, o in ((gx[k], np.tile(np.repeat(np.arange(-2, 3), 5), near_.sum())), (gz[k], np.tile(np.arange(-2, 3), 5 * near_.sum()))))
add(meadow, mf.concat([quads(gx[k][~near_], gz[k][~near_], 0.0, 90.0), carve(quads(fx, fz, 0.0, 18.0), holes_, 4)]), refine=False)
road_ = road
for a, b in ((L - 370, L + 455), (1905, 2640)):
    road = lambda s, a=a, b=b: road_(s) * math.sqrt(min(1.0, max(0.0, (s - a) / 60.0), max(0.0, (b + 1 - s) / 60.0)) + 0.001)      # noqa: E731
    wide = lambda s: max(0.5, road(s) * (1 + 0.12 * math.sin(s / 9.0)))        # noqa: E731
    add(mud, t.loft(a, b, lambda s: GROUND([(-road(s), 0.5), (wide(s), 0.5)])(s), step=9.0, closed=False), refine=False)
    for sg in (-1, 1):
        add(flat, t.loft(a, b, lambda s, sg=sg: GROUND(sorted([(sg * (road(s) if sg < 0 else wide(s)), 0.7), (sg * ((road(s) if sg < 0 else wide(s)) + 2.4), 0.2)]))(s), step=9.0, closed=False), PINE, refine=False)
COL, FACE = (OLIVE, FLAMINGO, MUSTARD, TEAL, CORAL, "#8a7ad8", MINT), 0
hop = [[], [], []]
for i, s in enumerate(np.arange(168, 420, 28.0)):                             # three columns that jump to the beat, outer ones big
    hop[1] += beside(kit.tank(COL[i * 3 % 7], i % 3, COL[(i + 2) % 7]), s + 9, 0.0, k=0.80) if abs(s + 9 - 255) > 12 else []
    for sg in (-1, 1):
        if abs(s - 255) > 34:
            hop[(i + (sg > 0)) % 2 * 2] += beside(kit.tank(COL[(i * 2 + (sg > 0)) % 7], (i + (sg > 0)) % 3, COL[(i + 4) % 7]), s, sg * 25.0, k=1.18, turn=sg * 7)
for rows, ph in ((hop[0], 0), (hop[1] + hop[2], 2)):
    t.mover(group(rows, phase=ph, **HOP))
band = [[], []]
for i, s in enumerate((60, 108, 156, 304, 338, 372, 406)):                   # the band, taller than the tanks
    for sg in (-1, 1):
        w = 27.0; band[(i + (sg > 0)) % 2] += beside([("pics", pic("bandit%d" % ((i * 2 + (sg > 0)) % 3), w * 270 / 386, w, 0, w / 2), 1.0)], s, sg * 43.0, 0.3, turn=sg * 24)
crowds = [[], []]
for a, b in ((70, 172), (292, 420), (L - 182, L - 60)):                        # stands of sandbags, the guests on them hop in two halves
    for sg in (-1, 1):
        n = max(1, int((b - a) / 34))
        for k in range(n):
            s0, s1 = a + (b - a) * k / n, a + (b - a) * (k + 1) / n
            for r_, (lat, y) in enumerate(((52, 3.0), (60, 11.0), (68, 19.0))):
                A, B = t.off(s0, sg * lat, 0) * [1, 0, 1], t.off(s1, sg * lat, 0) * [1, 0, 1]; h = np.linalg.norm(B - A) * 230 / 1500 * 2.0; m = upright(A + [0, y, 0], B + [0, y, 0], h, "crowd"); u0, _, u1, _ = art.cell("crowd"); f = 0.5 * ((k + r_) % 2); m.UV[:, 0] = u0 + (u1 - u0) * (f + 0.5 * (m.UV[:, 0] - u0) / (u1 - u0)); crowds[(k + r_) % 2].append(("pics", m, 1.0))
                if r_:
                    C, D = A - B, 0; del C, D; P = [A + [0, y - 8, 0], B + [0, y - 8, 0], B + [0, y + 0.4, 0], A + [0, y + 0.4, 0]]; add(camo, both(facing(mf.Mesh(P, [(0, 1, 2), (0, 2, 3)], np.tile(t.right(s0) * -sg, (4, 1)), [(0, 0), (np.linalg.norm(B - A), 0), (np.linalg.norm(B - A), 8.4), (0, 8.4)]), t.right(s0) * -sg)), (OLIVE, KHAKI)[r_ % 2], refine=False)
    for sg in (-1, 1):
        q = np.linspace(a, b, 4); add(camo, both(t.loft(a, b, lambda s, sg=sg: GROUND([(sg * 77.0, 0.0), (sg * 77.0, 20.0), (sg * 67.6, 20.0)])(s), step=34, closed=False, inside=sg > 0)), OLIVE, refine=False)
    for s0, face_ in ((a, -1), (b, 1)):
        for sg in (-1, 1):
            m = plate([(sg * x, y) for x, y in ((51.5, 0), (77, 0), (77, 20), (67.6, 20), (67.6, 12), (59.6, 12), (59.6, 3.4), (51.5, 3.4))], 0.0, front=face_); X = np.eye(4); X[:3, :3] = t.frame(s0, True); X[:3, 3] = t.at(s0) * [1, 0, 1]; add(camo, both(facing(m, (0, 0, face_)).transform(X)), CORAL, refine=False)
for i in (0, 1):
    t.mover(group(band[i], phase=2 * i, slide=(0, 1, 0), d0=0, d1=3.0, period=4)); t.mover(group(crowds[i], phase=1 + 2 * i, slide=(0, 1, 0), d0=0, d1=1.8, period=4))
for s in (84, 132, 180, 322, 370, 414):                                      # pennants over the road
    A, B = t.off(s, -47, 0) * [1, 0, 1] + [0, 52, 0], t.off(s, 47, 0) * [1, 0, 1] + [0, 52, 0]; P = sag(A, B, 5.0, 6); u0, v0, u1, v1 = art.cell("bunting"); G = np.stack([P, P - [0, 7.0, 0]], 1); uv = np.stack([np.stack([u0 + (u1 - u0) * np.linspace(0, 1, 7), np.full(7, v)], 1) for v in (v1, v0)], 1).reshape(-1, 2); paint(grid_mesh(G, uv=uv), soft=True)
    add(flat, struts([A * [1, 0, 1], B * [1, 0, 1]], [A + [0, 2, 0], B + [0, 2, 0]], 0.7, 5), TOMATO, refine=False); add(flat, octa([A + [0, 3, 0], B + [0, 3, 0]], 1.8), MUSTARD, refine=False)

# two very big tanks sweep their flower beds across the road
BS, BL = 255.0, 34.0
for sg in (-1, 1):
    big = kit.tank((FLAMINGO, MUSTARD)[sg > 0], (1, 0)[sg > 0], (TEAL, TOMATO)[sg > 0], barrel=0.1); big = [r for r in big]; propat(big, BS + 4, sg * 47.0, turn=sg * 52, k=2.15)
rows = []
for sg in (-1, 1):
    b = moved(mf.lathe([(2.1, 0), (1.7, BL - 7), (2.7, BL - 6.6), (2.7, BL - 3)], 12), rz=sg * 90); q = place(bloom(6.2, 9, (CREAM, FLAMINGO)[sg > 0], (MUSTARD, TOMATO)[sg > 0], seed=3), 0, 0, 0, yaw=-sg * 90) + place(bloom(6.2, 9, (CREAM, FLAMINGO)[sg > 0], (MUSTARD, TOMATO)[sg > 0], seed=3), 0, 0, 0)
    m = [("camo", facing(b, None), (FLAMINGO, MUSTARD)[sg > 0]), ("flat", mf.sphere(3.6, 14, 8), INK), ("flat", moved(mf.disc(2.68, 12).move(0, BL - 3.1, 0), rz=sg * 90), INK)] + [("flat", moved(mf.cylinder(2.2, 1.6, 12, False), -sg * y, 0, 0, rz=sg * 90), INK) for y in (9, 17)] + place(bloom(6.0, 9, (CREAM, "#ffd0dc")[sg > 0], (MUSTARD, TOMATO)[sg > 0], seed=3, cup=0.2), -sg * (BL - 2), 0, -3.4)
    del q; rows.append(t.part(live(m), "swing", BS, sg * 36.0, sg * -3.2, level=True, axis=(0, 1, 0), a1=34.0, period=8, phase=2 * sg, shapes=[tk.capsule((0, 0, 0), (-sg * (BL - 3), 0, 0), 2.3), tk.capsule((-sg * (BL - 2), 0, -3.0), (-sg * (BL - 2), 0, 0.0), 5.0)]))
t.hazard("FLOWER BARRELS", BS, rows, sound="hz_crusher", reach=20, cue="hz_crusher", cue_beat=0.0)

# the drum major's baton
TB = 386.0; ro = [("flat", struts([(0, y0_, 0)], [(0, y1_, 0)], 0.85, 7), CREAM) for y0_, y1_ in ((-9.6, -7.6), (-7.6, -4.6), (-4.6, -1.6), (-1.6, 3.4), (3.4, 6.4), (6.4, 9.6), (-11.5, -9.6), (9.6, 11.5))] + [("flat", struts([(0, y, 0)], [(0, y + 1.4, 0)], 1.0, 7), TOMATO) for y in (-9, -6, -3, 2, 5, 8)] + [("flat", mf.sphere(2.3, 12, 7).move(0, y, 0), MUSTARD) for y in (-12, 12)] + [("neon", pic("smiley0", 5.0, 5.0).move(0, 0, -1.2), 1.1)]
t.hazard("TWIRLING BATON", TB, t.part(live(ro), "spin", TB, a1=30.0, shapes=[tk.capsule((0, -12, 0), (0, 12, 0), 1.6)]), sound="hz_reel", reach=3)

# =============================================================================================== the daisy: a missile silo that is a slide
FS, UNDER = 594.0, 0.0
tube_y = lambda s: float(t.at(s)[1])                                          # noqa: E731
GS = next(s for s in range(620, 800) if tube_y(s) < 0)                       # where the stem goes into the ground
STRIPE = (TOMATO, CREAM, MUSTARD, CREAM, TEAL, CREAM)
for i in range(12):                                                          # the slide: helter-skelter stripes that turn on the way down
    a0 = TAU * i / 12
    add(steel, t.loft(FS, 800, lambda s, a0=a0: np.stack([np.cos(q) * 13.6, np.sin(q) * 13.6], 1) if (q := np.linspace(a0, a0 + TAU / 12, 3) + (s - FS) * 0.026) is not None else None, step=5.0, closed=False), STRIPE[i % 6], vis=520)
add(flat, t.loft(FS + 1, GS + 26, tk.circle(15.6, 20), step=7.0), "#3f9a4a"); add(flat, t.loft(FS + 8, GS + 20, lambda s: np.stack([np.cos(q) * 16.2, np.sin(q) * 16.2], 1) if (q := np.linspace(0.3, 0.75, 3)) is not None else None, step=7.0, closed=False, inside=True), "#7ad06a", refine=False)
q = np.arange(36) * TAU / 36; add(flat, t.put(facing(plate(np.c_[np.cos(q), np.sin(q)] * 16.4, 0.0, [np.c_[np.cos(q), np.sin(q)] * 13.45], front=-1), (0, 0, -1)), FS + 0.3), INK, refine=False)
head = [("flat", moved(tk.ring_pipe(17.0, 3.1, 30, 7), 0, 0, 0), MUSTARD), ("flat", mf.concat([mf.sphere(1.5, 8, 5).move(17.4 * math.cos(q), 17.4 * math.sin(q), -2.6) for q in np.arange(18) * TAU / 18]), "#d9741f"), ("flat", tk.ring_pipe(14.2, 0.5, 30, 4).move(0, 0, -1.4), INK)] + kit.petals(18.6, 47.0, 13, 11.8, "#cbbb98", "#d49a9a")
t.mover(t.part(live(head), "swing", FS, axis=(0, 0, 1), a1=5.0, period=8))
t.wall(FS, 808, r=12.0)
for i, s in enumerate(np.arange(FS + 20, 806, 20.0)):
    put(flat, tk.ring_pipe(13.75, 0.6, 28, 5), s, tint=INK, level=False, refine=False, vis=420); put(glow, tk.ring_pipe(13.2, 0.24, 28, 4), s + 1.2, tint=(NEON, "#ffd070")[i % 2], level=False, vis=420); t.lamp(t.off(s + 6, 0, 8), ("#aef8ea", "#ffdca0")[i % 2], level=0.95, at=8, reach=27)
for s, sg in ((650, -1), (676, 1)):                                          # leaves
    p = t.off(s, sg * 15, 0); n = 7; u = np.linspace(0, 1, n); w = 11.0 * np.sin(np.pi * u ** 0.8) + 0.2; sp = p + np.stack([(t.right(s) * sg)[0] * u * 46, 14 * np.sin(u * 2.4), (t.right(s) * sg)[2] * u * 46], 1); f = t.fwd(s) * [1, 0, 1]
    G = np.stack([sp - np.outer(w, f) + [0, 1.5, 0], sp, sp + np.outer(w, f) + [0, 1.5, 0]], 1); m = grid_mesh(G, out=np.tile([0, 1.0, 0], (3 * n, 1))); add(flat, both(facing(m, None)), "#58bf58", refine=False)
P0 = t.at(GS); rim = mf.lathe([(46, -1), (38, 5), (30, 9), (24, 9.5), (21, 6)], 28).move(P0[0] + 6, 0, P0[2]); add(mud, carve(rim, lambda P: line_distance(P, GS - 40, GS + 40) < 15.4, 3), CREAM, refine=False)
for sg in (-1, 1):                                                           # the silo's two lids, thrown open
    q = place([("conc", cbox(44, 5, 30, 0.8), CREAM), ("flat", cbox(45, 1.2, 31).move(0, 0, 0), MUSTARD)], 0, 0, 0, roll=0, pitch=0); propat(q, GS - 6, sg * 44, 12.0 - tube_y(GS - 6), turn=0, roll=sg * 58)
for x, z, k, c, tp in ((92, 560, 1.5, CREAM, TOMATO), (170, 588, 1.9, MINT, NAVY), (226, 560, 1.4, FLAMINGO, TEAL), (96, 440, 1.3, MUSTARD, TOMATO), (236, 452, 1.7, CREAM, TEAL)):      # rockets with nothing to do
    prop(kit.missile(c, tp) + place(kit.hat(3.6, 9, tp, CREAM), 1.0, 31.6, 0, roll=-13), x, 0, z, yaw=look_at_line((x, 30, z), 540) + 0, k=k)
PS = 716.0; n = 10; rows = []
for i in range(n):                                                           # a cocktail umbrella with a slice missing
    g = 52.0; a0, a1 = math.radians(g + (360 - 2 * g) * i / n), math.radians(g + (360 - 2 * g) * (i + 1) / n); f = lambda r, a, z: (r * math.sin(a), r * math.cos(a), z)  # noqa: E731
    m = mf.Mesh([f(0, 0, 0.0), f(12.6, a0, 3.0), f(12.0, (a0 + a1) / 2, 3.2), f(12.6, a1, 3.0)], [(0, 1, 2), (0, 2, 3)], np.tile([0, 0, -1.0], (4, 1)), [(0, 0), (5, 0), (6, 3), (5, 6)]); rows += [("glow", facing(m, (0, 0, -1)), ("#e8402c", "#f4dfb4")[i % 2])]; b = m.copy().move(0, 0, 0.25); rows += [("flat", facing(b, (0, 0, 1)), "#8a3a4a")]
rows += [("flat", struts([(0, 0, 0)] * (n + 1), [(12.8 * math.sin(math.radians(52 + 256 * i / n)), 12.8 * math.cos(math.radians(52 + 256 * i / n)), 2.8) for i in range(n + 1)], 0.24, 4), INK), ("flat", mf.sphere(1.9, 10, 6), MUSTARD), ("flat", struts([(0, 0, 0)], [(0, 0, 9)], 0.5, 6), KHAKI)]
t.hazard("PARASOL", PS, t.part(live(rows), "spin", PS, a1=22.5, shapes=[tk.disc(12.6, 1.6, 1.8, 52.0)]), sound="hz_reel", reach=4)

# =============================================================================================== the war room: snacks only
C0 = V(352, 0, 450); HR, FLOOR, WTOP = 100.0, WAR, -37.0; hall = lambda m: m.move(C0[0], 0, C0[2])  # noqa: E731
mouths = lambda P: (line_distance(P, 760, 822) < 14.6) | (line_distance(P, 985, 1040) < 14.6)      # noqa: E731
inside_ = lambda m: carve(hall(m), mouths, 4)                                 # noqa: E731
add(conc, inside_(shell([HR] * 6, np.linspace(FLOOR, WTOP, 6), n=60, inside=True)), "#8f9ad0", vis=420)
rf = [(HR, WTOP), (92, -32), (72, -26), (40, -22), (0.01, -20)]; add(camo, hall(shell([p[0] for p in rf], [p[1] for p in rf], n=40, inside=True)), "#6a70c8", vis=420); m = t.items[-1].mesh; m.UV[:] = np.float32(m.P[:, [0, 2]])
d = mf.disc(HR, 40).move(0, FLOOR, 0); d.UV[:] = d.P[:, [0, 2]]; add(balls, hall(d), vis=420)
for y, r_, col in ((FLOOR + 9.0, 1.4, TOMATO), (WTOP - 1, 1.6, MUSTARD)):
    add(flat, inside_(shell([HR - 0.4, HR - r_, HR - r_, HR - 0.4], [y - 1.2, y - 1.0, y + 1.0, y + 1.2], n=60, inside=True)), col, refine=False, vis=420)
seat = lambda az, r_: V(C0[0] + r_ * math.sin(math.radians(az)), 0, C0[2] + r_ * math.cos(math.radians(az)))  # noqa: E731
for i, az in enumerate((6, 46, 86, 160, 200, 240, 280)):                      # the big boards, and the staff under them
    p = seat(az, HR - 1.6); paint(moved(pic("board%d" % (i % 3), 38.0, 25.0), p[0], -57.0, p[2], ry=az), vis=420); q = seat(az, HR - 0.9); add(flat, moved(cbox(41, 28, 0.6), q[0], -57, q[2], ry=az), INK, refine=False, vis=420); t.lamp(V(*seat(az, HR - 16)) + V(0, -44, 0), "#ffe0b0", level=0.9, at=15, reach=40)
u0, v0, u1, v1 = art.cell("crowd")
for i in range(15):
    az0, az1 = 24 * i, 24 * (i + 1); A, B = seat(az0, HR - 5), seat(az1, HR - 5); mid = (A + B) / 2 + V(0, -78, 0)
    if line_distance([mid], 780, 1030)[0] > 17:
        m = upright(A + V(0, FLOOR + 2, 0), B + V(0, FLOOR + 2, 0), 10.5, "crowd"); m.UV[:, 0] = u0 + (u1 - u0) * ((i % 2) * 0.5 + 0.5 * (m.UV[:, 0] - u0) / (u1 - u0)); paint(m, vis=420)
tb = [(2, FLOOR), (8, FLOOR), (5, -73), (23, -71.5), (23, -69), (0.01, -69)]; add(steel, hall(mf.lathe(tb[1:], 36)), FLAMINGO, refine=False, vis=420); add(flat, hall(mf.cylinder(23.4, 1.4, 36, False).move(0, -71, 0)), INK, refine=False, vis=420)
for i, (r_, y, h, c) in enumerate(((13, -69, 9, CREAM), (9.5, -60, 8, FLAMINGO), (6.5, -52, 7, MINT))):      # the cake; its candles are rockets
    add(flat, hall(mf.lathe([(r_, y), (r_, y + h * 0.9), (r_ * 0.95, y + h), (0.01, y + h)], 24)), c, refine=False, vis=420); add(flat, hall(mf.concat([mf.sphere(1.5, 8, 5).move(r_ * math.sin(q), y + h - 0.4, r_ * math.cos(q)) for q in np.arange(12) * TAU / 12])), (TOMATO, CREAM, TOMATO)[i], refine=False, vis=420)
for i in range(5):
    prop(kit.missile((TOMATO, TEAL, MUSTARD)[i % 3], CREAM, face=False), C0[0] + 5 * math.sin(i * TAU / 5), -45, C0[2] + 5 * math.cos(i * TAU / 5), k=0.26, vis=420); add(glow, octa([V(C0[0] + 5 * math.sin(i * TAU / 5), -34.4, C0[2] + 5 * math.cos(i * TAU / 5))], 1.3), "#ffe27a", vis=420)
for i in range(7):
    a = i * TAU / 7 + 0.3; prop(kit.cup(i % 2, (CREAM, MINT, FLAMINGO)[i % 3], (TOMATO, NAVY, TEAL)[i % 3]), C0[0] + 18.0 * math.sin(a), -68.5, C0[2] + 18.0 * math.cos(a), yaw=math.degrees(a) + 180, k=0.62, vis=420)
add(glow, hall(mf.torus(46, 1.7, 48, 6).move(0, -31.5, 0)), "#fff0c0", vis=420); add(flat, hall(mf.torus(46, 2.6, 48, 5).move(0, -30.2, 0)), INK, refine=False, vis=420)
for i in range(8):
    p = seat(45 * i, 46); t.lamp(p + V(0, -36, 0), "#fff0c8", level=1.0, at=22, reach=80)
HS = np.arange(809, 980, 15.0)


def reach_of(s, side, c, R):
    """How far to one side the line may be left before a circle round c is met (from inside)."""
    p, r = t.at(s), t.right(s) * side
    for x in np.arange(4, 120, 0.5):
        q = p + r * x
        if math.hypot(q[0] - c[0], q[2] - c[2]) > R:
            return x
    return 120.0


def before(s, side, c, R):
    """How far to one side the line may be left before a round thing at c is met (from outside)."""
    p, r = t.at(s), t.right(s) * side
    for x in np.arange(4, 120, 0.5):
        q = p + r * x
        if math.hypot(q[0] - c[0], q[2] - c[2]) < R:
            return x
    return 120.0


for s in HS:
    e = min(s + 15, 988.5); t.wall(s, e, x0=-min(reach_of(q, -1, C0, HR - 4) for q in (s, e)), x1=min(min(reach_of(q, 1, C0, HR - 4), before(q, 1, C0, 24.5)) for q in (s, e)), y0=-9.0 if 875 < s < 940 else -22.0, y1=20.0)

# tea cups on a merry-go-round of their own
CS, CR = 906.0, 15.0; cc = t.off(CS, -CR, 0); n = 24; ring = np.stack([cc[0] + CR * np.sin(np.arange(n) * TAU / n), np.full(n, cc[1] - 4.8), cc[2] + CR * np.cos(np.arange(n) * TAU / n)], 1); way = float(np.linalg.norm(np.roll(ring, -1, 0) - ring, axis=1).sum())
add(steel, mf.lathe([(9, FLOOR), (4.5, FLOOR + 4), (3.5, FLOOR + 10), (22.0, cc[1] - 10.8), (22.4, cc[1] - 9.8), (0.01, cc[1] - 9.6)], 28).move(cc[0], 0, cc[2]), MUSTARD, refine=False, vis=420); add(flat, mf.cylinder(22.6, 0.8, 28, False).move(cc[0], cc[1] - 10.9, cc[2]), INK, refine=False, vis=420)
t.hazard("TEA CUPS", CS, [t.part(live(place(kit.cup(i % 2, (CREAM, MINT, FLAMINGO)[i], (TOMATO, NAVY, TEAL)[i], r=4.6, h=8.0), 0, 0, 0, yaw=90) + [("flat", mf.cylinder(1.1, 4.8, 8, False).move(0, -5.0, 0), INK)]), "path", path=ring, d1=7.0, phase=way / 7.0 * i / 3, shapes=[tk.capsule((0, 2.0, 0), (0, 6.0, 0), 4.2)]) for i in range(3)], sound="hz_wheel", reach=19)

# =============================================================================================== the soda bottle: up its neck and out like the cork
B0, B1 = 1003.0, 1202.0; m = t.loft(B0 - 14, B1, tk.circle(13.6, 26), step=6.0, inside=True); k = np.clip((m.P[:, 1] + 58) / 98, 0, 1); m.C[:, :3] = np.float32(kit.base.mix("#c4402a", "#ffb45a", k ** 0.8)); add(flat, m, vis=460); add(flat, t.loft(B0 - 14, B0 + 34, tk.circle(15.2, 26), step=8.0), "#ff9a3a", vis=420); put(flat, tk.ring_pipe(14.6, 1.3, 32, 6), B0 - 14, tint=TOMATO, level=False, vis=420)
g_ = np.random.default_rng(5); 


def on_wall(m, s, a, r_, k):
    """Something flat laid on the inside of a round tube at angle a, facing the middle."""
    X = np.stack([t.fwd(s), np.cross(-(t.right(s) * math.cos(a) + t.up(s) * math.sin(a)), t.fwd(s)), t.right(s) * math.cos(a) + t.up(s) * math.sin(a)], 1); q = m.copy().scale(k); q.P = np.float32(q.P @ X.T + t.off(s, r_ * math.cos(a), r_ * math.sin(a))); q.N = np.float32(q.N @ X.T); return facing(q, None)


for i in range(170):                                                          # bubbles on the glass
    s, a = B0 - 6 + (B1 - B0 + 2) * ((i * 0.618034) % 1), g_.uniform(0, TAU); paint(on_wall(pic("bubble", 2, 2), s, a, 13.0, 0.5 + 2.3 * g_.random() ** 2.2), vis=460)
for i, s in enumerate(np.arange(B0 + 2, B1 - 6, 16.0)):                       # ridges of the glass
    put(flat, tk.ring_pipe(13.6, 0.42, 28, 5), s, tint=(INK, "#ffd98f")[i % 2], level=False, refine=False, vis=460)
for i, s in enumerate(np.arange(B0 + 14, B1 - 8, 21.0)):                      # some of them grin
    a = (0.25, 2.7, 1.6, -0.5, 3.6)[i % 5]; paint(on_wall(pic("smiley%d" % (i % 2), 2, 2), s, a, 12.9, 3.4), vis=460)
u = np.arange(B0 - 6, B1 + 13, 3.0); a = 0.9 + 0.016 * (u - B0); straw = t.off(u, np.cos(a) * 12.7, np.sin(a) * 12.7)
for i in range(0, len(u) - 2, 2):                                            # the straw
    add(flat, struts([straw[i], straw[i + 1]], [straw[i + 1], straw[i + 2]], 0.9, 6), (TOMATO, CREAM)[(i // 2) % 2], refine=False, vis=460)
for s in np.arange(B0 + 4, B1 - 4, 24.0):
    t.lamp(t.off(s, 0, 8), "#ffe0b8", level=1.0, at=8, reach=30)
t.wall(B0 - 14, B1, r=12.0)
BR = lambda s: float(np.interp(B1 - s, (0, 20, 34, 48, 58, 400), (15.4, 15.8, 18.0, 22.6, 24.0, 24.0)))      # noqa: E731
add(flat, t.loft(1062, B1, lambda s: tk.circle(BR(s), 26), step=5.0), "#f07a1a"); add(flat, t.loft(1108, 1138, lambda s: tk.circle(BR(s) + 0.5, 26), step=5.0), CREAM); add(flat, t.loft(1141, 1143.5, lambda s: tk.circle(BR(s) + 0.6, 26), step=1.3), TOMATO, refine=False)
add(flat, t.loft(1150, 1172, lambda s: np.stack([np.cos(q) * (BR(s) + 0.35), np.sin(q) * (BR(s) + 0.35)], 1) if (q := np.linspace(1.9, 2.3, 3)) is not None else None, step=5.0, closed=False, inside=True), "#ffd9a0", refine=False)
for d, r_, th, c in ((0.5, 15.6, 1.9, "#ffb060"), (11, 16.0, 1.5, "#ffb060")):
    put(flat, tk.ring_pipe(r_, th, 32, 6), B1 - d, tint=c, level=False, refine=False)
p = t.off(1123, 0, 0); m = moved(pic("smiley0", 25, 25), 0, 0, 0); X = np.eye(4); X[:3, :3] = t.frame(1123); fw, upv, rt = t.fwd(1123), t.up(1123), t.right(1123)
for dr, col in ((-rt, 0), (rt, 1), (upv, 0)):                                # a face on the label, three times round
    q = np.linspace(-0.52, 0.52, 7); u0, v0, u1, v1 = art.cell("smiley%d" % col); sd = np.cross(dr, fw); G = np.stack([[p + fw * z + (dr * math.cos(b) + sd * math.sin(b)) * (BR(1123) + 1.0) for b in q] for z in (-12.5, 12.5)]); uv = np.array([[(u0 + (u1 - u0) * i / 6, v) for i in range(7)] for v in (v0, v1)]).reshape(-1, 2); paint(facing(grid_mesh(G, uv=uv, out=np.tile(dr, (14, 1))), None))
foam = []
for i in range(46):                                                          # foam round the lip and in the air
    a = i * 2.39996; k = i / 46; rr = 19.0 + 9 * k ** 0.6 + 3 * math.sin(i * 1.7); foam.append(mf.icosphere(4.8 - 3.2 * k + 0.8 * math.sin(i * 2.3), 1).move(*t.off(B1 - 6 + 34 * k + 4 * math.sin(i * 1.1), rr * math.cos(a), rr * math.sin(a) + 7 * k)))
m = mf.concat(foam); m.C[:, :3] = np.float32(kit.base.mix("#ffc890", "#fffaf0", np.clip((m.N[:, 1] + 0.6) / 1.2, 0, 1))); add(flat, m, bake=False, refine=False)
cap = [("flat", mf.lathe([(16.4, 0), (16.8, 3.0), (15.4, 5.2), (0.01, 5.8)], 28), TOMATO), ("flat", mf.concat([mf.cylinder(1.6, 4.0, 6).move(16.6 * math.sin(q), -0.6, 16.6 * math.cos(q)) for q in np.arange(21) * TAU / 21]), "#d9d4e0"), ("flat", moved(mf.disc(16.2, 28), rx=180), CREAM), ("pics", moved(pic("smiley1", 20, 20), 0, 6.3, 0, rx=90), 1.0)]
t.mover(t.part(live(cap), "pump", 1226, -30.0, 24.0, level=True, rot=(-62, 24, 18), slide=(0, 1, 0), d0=0, d1=7.0, period=4))

# =============================================================================================== the herd: barrage balloons that sleep in
WC = ((FLAMINGO, "#ff86a6"), (MINT, "#5fcfae"), (MUSTARD, "#f59a1a"), ("#b7a3e8", "#9a84d8"), (CORAL, "#e8604a"), (CREAM, "#ffd9c0")); herd = [[], []]
for i, (s, lat, vert, k, tn) in enumerate(((1236, 40, -6, 1.0, 14), (1262, -44, 12, 1.25, -18), (1300, 48, 26, 1.15, 26), (1340, -40, -14, 1.0, -8), (1372, 46, -4, 1.45, 18), (1402, -48, 18, 1.3, -24), (1436, 36, 26, 0.9, 10), (1452, -38, -16, 1.05, -16), (1476, 60, -14, 1.2, 30), (1330, 92, 40, 1.5, 34), (1420, -104, 30, 1.6, -30))):
    p = t.off(s, lat, 0) + V(0, vert, 0); f = t.fwd(s); herd[i % 2] += place(kit.whale(i % 3, cols=WC[i % 6]), p[0], p[1], p[2], math.degrees(math.atan2(f[0], f[2])) + tn, 0, 0, k); g = V(p[0] + 14 * math.sin(i), 0, p[2] + 14 * math.cos(i))
    add(flat, path_bar(sag(p - V(0, 9 * k, 0), g, 6, 6), 0.35), INK, refine=False); add(steel, mf.lathe([(5, 0), (4, 3.5), (2, 4), (2, 6)], 10).move(*g), COL[i % 7], refine=False)
for i in (0, 1):
    t.mover(group(herd[i], "swing", axis=(0.4, 0, 1.0), a1=2.2, period=16, phase=8 * i))
WS = 1330.0
t.hazard("SLEEPWALKER", WS, t.part(live(kit.whale(1, 38.0, 9.4, (TOMATO, CREAM))), "pump", WS, 0.0, 0.0, slide=(0, 1, 0), d0=-27.0, d1=-2.5, period=8, shapes=[tk.capsule((0, 0, -9.0), (0, 0, 9.0), 8.8)]), sound="hz_roller", reach=17, cue="hz_roller", cue_beat=0.0)

# =============================================================================================== the bomber: only disco on board
T0, T1 = 1500.0, 1694.0


def holed(name, W, hy, R, H=None, z=0.0, hx=0.5, front=-1, n=44):
    """A picture with a round opening cut out of its middle; the opening (centre hx, hy from below, in parts of the picture) sits at the origin."""
    H = H or W; x0, y0 = -hx * W, -hy * H; m = plate([(x0, y0), (x0 + W, y0), (x0 + W, y0 + H), (x0, y0 + H)], z, [[(R * math.cos(q), R * math.sin(q)) for q in np.arange(n) * TAU / n]], front=front); u0, v0, u1, v1 = art.cell(name); m.UV = np.float32(np.stack([u0 + (m.P[:, 0] - x0) / W * (u1 - u0), v0 + (m.P[:, 1] - y0) / H * (v1 - v0)], 1)); return m


TF = 51.0; paint(t.put(holed("tailface", TF, 0.40, 13.7), T0, level=True)); add(flat, t.put(facing(moved(mf.concat([plate([(25.0 * math.cos(q), 5.1 + 25.0 * math.sin(q)) for q in np.arange(36) * TAU / 36], 0.7, [[(22 * math.cos(q), 5.1 + 22 * math.sin(q)) for q in np.arange(36) * TAU / 36]], front=1)]), 0, 0, 0), (0, 0, 1)), T0, level=True), INK, refine=False); add(flat, t.put(facing(plate([(26.6 * math.cos(q), 5.1 + 26.6 * math.sin(q)) for q in np.arange(48) * TAU / 48], 0.2, [[(22 * math.cos(q), 5.1 + 22 * math.sin(q)) for q in np.arange(36) * TAU / 36]]), (0, 0, -1)), T0, level=True), INK, refine=False)
fw_ = t.fwd(T0); lean = 29.0 * fw_[1] / math.hypot(fw_[0], fw_[2]) + 0.6; print("bomber leans", round(lean, 1))      # the hull follows the climbing line, the face stands upright: a collar between them
col_ = moved(mf.cylinder(23.8, 1.0, 32, False), rx=90); col_.P[:, 2] = np.where(np.abs(col_.P[:, 2]) > 0.5, 2.0 * lean + 1.0, 0.25); col_.P[:, 1] += 5.1; add(steel, t.put(facing(col_, None), T0, level=True), CORAL, refine=False)
add(steel, t.loft(T0 + lean, T0 + 30, lambda s: tk.circle(float(np.interp(s, (T0, T0 + 4, T0 + 14, T0 + 30), (23.6, 23.6, 20.0, 15.3))), 28) + [0, float(np.interp(s, (T0, T0 + 30), (5.1, 0.0)))], step=4.0), CORAL); add(steel, t.loft(T0 + 30, T1, tk.circle(15.3, 28), step=9.0), CORAL)
add(flat, t.put(facing(plate([(23.6 * math.cos(q), 5.1 + 23.6 * math.sin(q)) for q in np.arange(32) * TAU / 32], 0.8, [[(13.8 * math.cos(q), 13.8 * math.sin(q)) for q in np.arange(32) * TAU / 32]], front=-1), (0, 0, -1)), T0, level=True), CORAL, refine=False)
for a, b, col in ((1548, 1552, INK), (1552, 1566, MUSTARD), (1566, 1570, INK), (1640, 1643, INK), (1643, 1650, TEAL), (1650, 1653, INK)):
    add(flat, t.loft(a, b, tk.circle(15.6, 28), step=7.0), col, refine=False)
FL_ = -11.7; hw = math.sqrt(13.7 ** 2 - FL_ ** 2); q0 = math.atan2(FL_, hw); up_ = np.linspace(q0, math.pi - q0, 22)
add(steel, t.loft(T0 + 1, T1, np.stack([np.cos(up_) * 13.7, np.sin(up_) * 13.7], 1), step=8.0, closed=False), "#6a58d8", vis=520); add(disco, t.loft(T0 - 1.4, T1, [(-hw, FL_), (hw, FL_)], step=8.0, closed=False), vis=520)
thr_ = moved(mf.cylinder(13.98, 1.0, 40, False), rx=90); thr_.P[:, 2] = np.where(np.abs(thr_.P[:, 2]) > 0.5, np.clip(1.6 - 0.24 * thr_.P[:, 1], 0.3, 5.0), 0.1); thr_ = facing(thr_, None); thr_.flip(); add(flat, t.put(thr_, T0, level=True), NAVY, refine=False, vis=520)
q = np.linspace(math.pi - q0, TAU + q0, 14); add(flat, t.put(facing(plate([(13.9 * math.cos(v), 13.9 * math.sin(v)) for v in q], 0.9), (0, 0, -1)), T0, level=True), NAVY, refine=False)
SPOT = (TOMATO, NEON, MUSTARD, "#ff7ad0", AQUA)
q = np.arange(T0 + 6, T1 - 2, 4.0); a = np.tile([0.5, 1.0, 1.57, 2.14, 2.64], len(q)); sq_ = np.repeat(q, 5) + np.tile([0, 2, 0, 2, 0], len(q)); P = t.off(sq_, np.cos(a) * 13.3, np.sin(a) * 13.3)
for j in range(5):
    add(glow, octa(P[j::5], 0.42), SPOT[j], refine=False, vis=420)
for i, s in enumerate(np.arange(T0 + 14, T1, 18.0)):                          # ribs, portholes, lamps
    rib = np.stack([np.cos(up_) * 13.2, np.sin(up_) * 13.2], 1); add(flat, pipe_along(t.off(np.full(22, s), rib[:, 0], rib[:, 1]), 0.62, 6), FLAMINGO, refine=False, vis=520); t.lamp(t.off(s, 0, 7), SPOT[i % 5], level=1.25, at=9, reach=34); t.lamp(t.off(s + 9, 0, -6), "#fff0d0", level=0.5, at=8, reach=24)
    for sg in (-1, 1):
        for r_, f_, c, e in ((13.15, 1, MUSTARD, "#bff4ff"), (15.55, -1, INK, "#fff0b0")):      # portholes, inside and out, square to the round hull
            q = math.radians(13.5); w = facing(moved(mf.disc(2.5, 16), rz=sg * (90 + 13.5) if f_ > 0 else -sg * (90 - 13.5)), None); put(glow, w, s + 9, sg * r_ * math.cos(q), r_ * math.sin(q), e, vis=520 if f_ > 0 else 0); put(flat, moved(moved(tk.ring_pipe(2.7, 0.45, 18, 4), ry=90), rz=sg * 13.5), s + 9, sg * r_ * math.cos(q), r_ * math.sin(q), c, refine=False, vis=520 if f_ > 0 else 0)
dance = [[], []]; u0, v0, u1, v1 = art.cell("crowd")
for i, s in enumerate(np.arange(T0 + 10, T1 - 24, 24.0)):                     # the guests on both sides of the floor
    for sg in (-1, 1):
        A, B = t.off(s, sg * 8.7, -10.9), t.off(s + 24, sg * 8.7, -10.9); m = upright(A, B, 4.6, "crowd"); f = ((i * 3 + (sg > 0)) % 4) / 4 * 0.85; m.UV[:, 0] = u0 + (u1 - u0) * (f + 0.27 * (m.UV[:, 0] - u0) / (u1 - u0)); m.UV[:, 1] = v0 + (v1 - v0) * (0.16 + 0.84 * (m.UV[:, 1] - v0) / (v1 - v0)); dance[(i + (sg > 0)) % 2].append(("pics", m, 1.15))
for i in (0, 1):
    t.mover(group(dance[i], "pump", slide=(0, 1, 0), d0=0, d1=1.0, period=2.5 if False else 4, phase=2 * i))
t.wall(T0, T1, r=12.2)
for sg in (-1, 1):                                                           # wings, tail, engines
    f3 = lambda P, th, m=1.0: facing(moved(kit.prims.extrude_xy([(sg * x, z) for x, z in P], th), rx=90), None)  # noqa: E731
    X = lambda m, s, y: t.put(m, s, 0, y, level=True)                          # noqa: E731
    add(steel, X(f3([(14, 22), (14, -20), (92, -4), (96, 0), (92, 12)], 3.4), 1604, 1.0), CREAM); add(flat, X(f3([(76, 15.2), (76, -7.6), (92.4, -4.4), (96.6, 0), (92.4, 12.6)], 3.9), 1604, 1.0), TOMATO, refine=False); add(flat, X(f3([(44, 18.2), (44, -14.2), (52, -12.6), (52, 17.4)], 3.9), 1604, 1.0), TOMATO, refine=False)
    add(steel, X(f3([(15, 12), (16, -10), (46, -4), (46, 8)], 2.4), 1530, 4.0), CREAM); add(flat, X(f3([(36, 9.6), (36, -6.6), (46.5, -4.5), (46.5, 8.5)], 2.8), 1530, 4.0), TOMATO, refine=False)
    for j, x in enumerate((30.0, 62.0)):
        n_ = moved(mf.lathe([(0.1, -17), (2.6, -13), (4.4, -2), (4.4, 10), (3.2, 13), (0.01, 13.2)], 14), rx=90); add(steel, t.put(facing(n_, None), 1618, sg * x, -1.0, level=True), (MUSTARD, TEAL)[j], refine=False)
        bl = [("flat", facing(moved(kit.prims.extrude_xy([(-0.8, 1), (0.8, 1), (2.0, 7), (1.2, 12.5), (-1.2, 12.5), (-2.0, 7)], 0.5), rz=q), None), INK if q else TOMATO) for q in (0, 120, 240)] + [("flat", moved(mf.cone(2.6, 5.0, 12), rx=90), CREAM)]
        t.mover(t.part(live(bl), "spin", 1632, sg * x, -1.0, level=True, a1=sg * 60.0))
fin = facing(moved(kit.prims.extrude_xy([(-14, 18), (16, 13), (18, 46), (4, 50)], 2.4), ry=-90), None); put(steel, fin, 1530, 0, 0, CREAM); put(flat, facing(moved(kit.prims.extrude_xy([(0.2, 40), (18.2, 38), (18.4, 46.6), (4, 50.6)], 2.9), ry=-90), None), 1530, 0, 0, TOMATO, refine=False)
paint(t.put(facing(moved(pic("smiley1", 15, 15), 1.6, 30, 4, ry=-90), (1, 0, 0)), 1530, level=True)); paint(t.put(facing(moved(pic("smiley1", 15, 15), -1.6, 30, 4, ry=90), (-1, 0, 0)), 1530, level=True))
XB = np.eye(4); XB[:3, :3] = t.frame(T1, True); XB[:3, 3] = t.at(T1); t.wall(T1, T1 + 66, x0=-12.6, x1=12.6, y1=12.2); nose = lambda m: m.transform(XB)      # noqa: E731  the hull goes on while the line falls out of it
arcs = np.linspace(math.radians(-22), math.radians(202), 22)
for r_, ins, mt, col in ((15.3, False, steel, CORAL), (13.7, True, steel, "#6a58d8")):
    Z = np.linspace(-0.5, 82, 8); G = np.stack([np.stack([r_ * np.cos(arcs), r_ * np.sin(arcs), np.full(22, z)], 1) for z in Z]); o = np.tile(np.stack([np.cos(arcs), np.sin(arcs), 0 * arcs], 1), (8, 1)) * (-1 if ins else 1); add(mt, nose(facing(grid_mesh(G, out=o), None)), col)
cone = moved(mf.lathe([(15.3, 0), (15.2, 14), (13.0, 26), (8.6, 35), (3.0, 40), (0.05, 41)], 28), rx=90); add(steel, nose(facing(cone, None).move(0, 0, 82)), CORAL); add(flat, nose(moved(tk.ring_pipe(15.4, 0.9, 32, 5), 0, 0, 82)), INK, refine=False)
add(flat, nose(facing(moved(mf.disc(15.2, 28), 0, 0, 81.6, rx=-90), (0, 0, -1))), MUSTARD, refine=False)
for x in (-7.5, 7.5):
    paint(nose(moved(pic("arrow", 15, 7.5), x, -1, 81.2, rz=-90)))
for k in range(4):
    a = math.radians(38 + 35 * k); add(glow, nose(facing(moved(plate([(-3.4, -5), (3.4, -5), (2.4, 5), (-2.4, 5)], 0, front=1), 13.2 * math.cos(a), 13.2 * math.sin(a), 102, rx=-68, rz=math.degrees(a) - 90), None)), "#c8f6ff", refine=False)
for sg in (-1, 1):                                                           # the bay doors hang open
    add(flat, nose(struts([(sg * 14.5 * math.cos(arcs[0]), 14.5 * math.sin(arcs[0]), 0)], [(sg * 14.5 * math.cos(arcs[0]), 14.5 * math.sin(arcs[0]), 82)], 1.3, 6)), INK, refine=False); add(steel, nose(cbox(1.4, 15, 74, 0.3).move(sg * 15.2, -13.6, 40)), MUSTARD); add(flat, nose(mf.concat([cbox(1.7, 15.2, 2.2).move(sg * 15.2, -13.6, z) for z in (8, 26, 44, 62)])), INK, refine=False)


def ball(r):
    """A mirror ball on its cable, the hook at the origin."""
    m = mf.sphere(r, 20, 12); m.UV[:] = np.float32(m.UV / np.maximum(np.abs(m.UV).max(0), 1e-6) * [24.0, 12.0]); return [("mirror", m.move(0, -13.0, 0), tk.rgb("#ffffff") * 1.15), ("flat", struts([(0, 0, 0)], [(0, -13 + r, 0)], 0.35, 6), INK), ("flat", mf.cylinder(1.7, 1.5, 12).move(0, -13.6 + r, 0), MUSTARD)]


for i, s in enumerate((1560, 1656)):
    t.hazard("MIRROR BOMB", s, t.part(live(ball(4.4)), "swing", s, 0, 13.2, a1=44.0 * (1, -1)[i], period=8, shapes=[tk.capsule((0, -13.01, 0), (0, -12.99, 0), 4.4), tk.capsule((0, 0, 0), (0, -9, 0), 0.5)]), sound="hz_animatronic", reach=5)
    fan_ = [("haze", b_, None) for b_ in [tk.beam((0, 0, 0), (11 * math.cos(q), 11 * math.sin(q), 5), 0.3, 2.2, 6, 0.30) for q in np.arange(6) * TAU / 6]]; t.mover(t.part([(haze, r[1], tk.rgb(SPOT[k % 5])) for k, r in enumerate(fan_)], "spin", s + 6, 0, 0, a1=11.25))

# =============================================================================================== the wall: it comes down a little more every lap
W0, W1 = t.at(1967), t.at(2226); WM = (W0 + W1) / 2; WF = tk.unit((W1 - W0) * [1, 0, 1]); WR = np.cross(UPR, WF); WY = float(WM[1]); AX = float((t.at(2097) - WM) @ WR); AZ = float((t.at(2097) - WM) @ WF)
XW = np.eye(4); XW[:3, 0], XW[:3, 1], XW[:3, 2], XW[:3, 3] = WR, UPR, WF, WM * [1, 0, 1]; wl = lambda m: m.copy().transform(XW)      # noqa: E731  wall frame: x right, y up from the meadow, z the way we fly
R1, R2, R3, TH = 17.6, 9.2, 17.2, 7.0                                        # the old hole, the lap 2 hole, the lap 3 hole, thickness
LAP2, LAP3, EVER = 200.0, 352.0, 4000.0                                      # beats after GO at which the second and the third hole open (88 s, 155 s): laps of 66 to 100 s reach the wall at 37 to 56, 103 to 156, 169 to 256 s
rw = np.random.default_rng(4); ragged = lambda R, n, j, sd: [(R + np.random.default_rng(sd + i).uniform(-j, j)) * np.array([math.cos(TAU * i / n), math.sin(TAU * i / n)]) for i in range(n)]      # noqa: E731
shift = lambda P, x, y: [(p[0] + x, p[1] + y) for p in P]                     # noqa: E731
xs = np.linspace(-128, 104, 30); top = 62 + 3.0 * np.sin(xs / 9.0) + rw.uniform(-2.5, 2.5, 30); top[(np.abs(xs - AX) < 16)] += 4; top[(xs > 60)] -= (xs[xs > 60] - 60) * 0.55; top[xs < -100] -= (-100 - xs[xs < -100]) * 0.9
sky_ = [(-128.0, 0.0), (104.0, 0.0)] + [(float(x), float(y)) for x, y in zip(xs, top)][::-1]; H1, H3 = shift(ragged(R1 + 0.5, 30, 0.5, 100), AX, WY), shift(ragged(R3 + 0.4, 30, 0.4, 200), 0.0, WY)
for z, f_ in ((-TH / 2, -1), (TH / 2, 1)):
    add(conc, wl(plate(sky_, z, [H1, H3], front=f_)), "#e8dccf")
add(conc, wl(facing(kit.prims.extrude_xy(sky_, TH, [H1, H3], caps=False), None)), "#d8b8a8")
for x, y, w, h, nm in ((-103, 24, 40, 31.4, "mural1"), (45, 26, 44, 34.5, "mural0"), (84, 17, 17, 23.4, "poster0"), (-30, 13, 18, 18.0, "smiley0"), (-28, 52, 15, 15.0, "smiley1"), (24, 54, 13, 17.9, "poster3"), (72, 38, 0.1, 0.1, "poster2")):
    if w > 1:
        paint(wl(moved(pic(nm, w, h), x, y, -TH / 2 - 0.3)))
for x, y, w, h, nm in ((-100, 28, 20, 27.5, "poster1"), (40, 28, 20, 27.5, "poster2"), (72, 24, 24, 24, "smiley0"), (-29, 34, 18, 24.7, "poster0")):
    paint(wl(moved(pic(nm, w, h, front=1), x, y, TH / 2 + 0.3)))
edge = lambda R, z, f_: holed("bricks", R / 0.318, 0.5, R, z=z, front=f_, n=30)      # noqa: E731
paint(wl(edge(R1, -TH / 2 - 0.5, -1).move(AX, WY, 0))); paint(wl(edge(R1, TH / 2 + 0.5, 1).move(AX, WY, 0)))
wi = [(xs[i], top[i] - 0.5) for i in range(0, 30, 6)] + [(xs[-1], top[-1])]
for a, b in zip(wi[:-1], wi[1:]):
    paint(wl(upright((a[0], a[1], 0), (b[0], b[1], 0), 5.0, "wire")), soft=True)


def crowd_strip(a, b, h, k=0, share=0.3):
    """Guests between two points in the world."""
    m = upright(a, b, h, "crowd"); u0, _, u1, _ = art.cell("crowd"); m.UV[:, 0] = u0 + (u1 - u0) * ((k * 0.37) % (1 - share) + share * (m.UV[:, 0] - u0) / (u1 - u0)); return ("pics", m, 1.05)


wp = lambda x, y, z: on(XW, x, y, z)                                          # noqa: E731
mob = [[], []]
for k, (x0, x1, y, z) in enumerate(((-122, -84, 0.4, -14), (-40, -20, 0.4, -12), (-14, 16, 0.4, -17), (18, 52, 0.4, -13), (56, 98, 0.4, -16), (-116, -80, 0.4, 15), (-36, 6, 0.4, 16), (12, 60, 0.4, 14), (-126, -90, 0.4, -25), (-30, 12, 0.4, -29), (16, 60, 0.4, -26))):
    mob[k % 2].append(crowd_strip(wp(x0, y, z), wp(x1, y, z), 11.0, k, min(0.9, (x1 - x0) / 72.0)))
for k, (x0, x1) in enumerate(((-26, -8), (6, 22), (30, 58))):
    y = float(min(np.interp([x0, x1], xs, top))) - 0.8; mob[k % 2].append(crowd_strip(wp(x0, y, 0.4), wp(x1, y, 0.4), 8.0, k + 5, 0.32))
for i in (0, 1):
    t.mover(group(mob[i], phase=2 * i, slide=(0, 1, 0), d0=0, d1=2.2, period=4))
piece = lambda m: m.copy()                                                    # noqa: E731  parts of the wall live in its own frame
rotw = (0.0, math.degrees(math.atan2(WF[0], WF[2])), 0.0); at_wall = dict(pivot=wp(0, WY, 0), rot=rotw, world=True)
outer = [plate(ragged(R3 + 1.0, 30, 0.2, 200), z, [ragged(R2 + 0.3, 22, 0.35, 300)], front=f_) for z, f_ in ((-TH / 2 - 0.1, -1), (TH / 2 + 0.1, 1))] + [facing(kit.prims.extrude_xy(ragged(R2 + 6, 22, 0.1, 300), TH, [ragged(R2 + 0.3, 22, 0.35, 300)], caps=False), None)]
inner = [plate(ragged(R2 + 1.0, 22, 0.2, 300), z, [ragged(2.6, 9, 0.7, 400)], front=f_) for z, f_ in ((-TH / 2 - 0.4, -1), (TH / 2 + 0.4, 1))] + [facing(kit.prims.extrude_xy(ragged(4.4, 9, 0.1, 400), TH, [ragged(2.6, 9, 0.7, 400)], caps=False), None)]; crack = []
for i in range(11):                                                          # ink cracks run out from the peep hole
    a = TAU * i / 11 + 0.2; r_ = np.array([2.4, 5.0, 8.0, 11.5 + 3 * (i % 3)]); q = a + np.array([0, 0.16, -0.05, 0.12]) * (1 if i % 2 else -1); w = np.array([0.55, 0.42, 0.30, 0.05]); L_ = [(r_[j] * math.cos(q[j]) - w[j] * math.sin(q[j]), r_[j] * math.sin(q[j]) + w[j] * math.cos(q[j])) for j in range(4)]; R_ = [(r_[j] * math.cos(q[j]) + w[j] * math.sin(q[j]), r_[j] * math.sin(q[j]) - w[j] * math.cos(q[j])) for j in range(4)]; crack.append(plate(R_ + L_[::-1], -TH / 2 - 0.7))
ringshape = lambda R, r_, n=10: [tk.capsule((R * math.cos(TAU * i / n), R * math.sin(TAU * i / n), 0), (R * math.cos(TAU * (i + 1) / n), R * math.sin(TAU * (i + 1) / n), 0), r_) for i in range(n)]      # noqa: E731
plugs = [                                                                     # what still fills the short cut in laps 1 and 2
    t.part([(conc, mf.concat(outer), "#e8dccf")], "hold", window=(0.0, LAP3), period=EVER, shapes=ringshape(13.4, 3.9), **at_wall),
    t.part([(conc, mf.concat(inner), "#f4c8b0"), (flat, mf.concat(crack), INK)], "hold", window=(0.0, LAP2), period=EVER, shapes=[tk.box((0, 0, 0), (7.0, 7.0, 3.4))], **at_wall)]
bx = lambda x0, x1, y0, y1: tk.box(((x0 + x1) / 2, (y0 + y1) / 2 - WY, 0), ((x1 - x0) / 2, (y1 - y0) / 2, TH / 2))      # noqa: E731
sh = []
for c, R in ((AX, R1), (0.0, R3)):                                           # round each hole: beams above and below, corners
    k = R * 0.72; sh += [bx(c - R, c + R, 0, WY - R), bx(c - R, c + R, WY + R, 60)] + [bx(c + sx * R if sx < 0 else c + k, c - k if sx < 0 else c + R, WY - R if sy < 0 else WY + k, WY - k if sy < 0 else WY + R) for sx in (-1, 1) for sy in (-1, 1)]
sh += [bx(-128, AX - R1, 0, 58), bx(AX + R1, -R3, 0, 60), bx(R3, 70, 0, 58), bx(70, 104, 0, 42)]
t.hazard("THE WALL", 2097, plugs + [t.part((), "hold", shapes=sh, **at_wall)], sound="hz_crusher", reach=8, solid=True)
for w0, w1, R in ((LAP2, LAP3, R2), (LAP3, EVER, R3)):                        # what each hole looks like once it is there
    t.mover(t.part([(neon, mf.concat([edge(R, -TH / 2 - 0.9, -1), edge(R, TH / 2 + 0.9, 1)]), 0.95)], "hold", window=(w0, w1), period=EVER, **at_wall))
lump = lambda sd, n, sx: mf.concat([moved(cbox(q[0], q[1], q[2]), q[3] * sx, q[1] * 0.4 - WY, q[4] * 8, rx=q[5], ry=q[6] * 9) for q in np.random.default_rng(sd).uniform((3, 2, 3, -1, -1.6, -25, 0), (9, 6, 8, 1, 1.6, 25, 20), (n, 7))])      # noqa: E731
for w0, sd in ((LAP2, 21), (LAP3, 22)):
    t.mover(t.part([(conc, lump(sd, 12, 17), "#e8c4b0")], "hold", window=(w0, EVER), period=EVER, **at_wall))
add(conc, wl(lump(23, 16, 20).move(AX, WY, 0)), "#e8c4b0", refine=False)


def crane(x, z, h, arm, col):
    """A tower crane in the wall's frame; its hook is at (arm, h - 3)."""
    c = [(-1.8, -1.8), (1.8, -1.8), (1.8, 1.8), (-1.8, 1.8)]; A, B, r_ = [], [], []
    for i in range(4):
        A.append((x + c[i][0], 0, z + c[i][1])); B.append((x + c[i][0], h, z + c[i][1])); r_.append(0.5); n = int(h / 9)
        for k in range(n):
            A.append((x + c[i][0], h * k / n, z + c[i][1])); B.append((x + c[(i + 1) % 4][0], h * (k + 1) / n, z + c[(i + 1) % 4][1])); r_.append(0.28)
    a, b = V(x, h, z), V(arm[0], h, arm[1]); d = tk.unit(b - a); end = b + d * 5; n = int(np.linalg.norm(end - a) / 6); sd = np.cross(UPR, d) * 1.6
    for o in (sd, -sd, V(0, 4.0, 0)):
        A.append(a + o); B.append(end + o); r_.append(0.42)
    for k in range(n):
        p, q = a + (end - a) * k / n, a + (end - a) * (k + 1) / n; A += [p + sd, p - sd, p + sd]; B += [(p + q) / 2 + V(0, 4, 0), (p + q) / 2 + V(0, 4, 0), q - sd]; r_ += [0.25] * 3
    A += [a - d * 20, a + V(0, 13, 0), a + V(0, 13, 0), a]; B += [a, end - d * 8 + V(0, 4, 0), a - d * 19, a + V(0, 13, 0)]; r_ += [0.9, 0.3, 0.3, 0.8]
    add(flat, wl(struts(A, B, r_, 4)), col, refine=False); add(conc, wl(moved(cbox(7, 7, 7), *(a - d * 19 - V(0, 3, 0)))), "#e8c4b0", refine=False); add(flat, wl(cbox(5, 5, 5, 0.6).move(x, h + 1, z)), CREAM, refine=False)


GP = WY + 34.5; crane(AX - 34, 24, GP + 4, (AX, AZ - 10), MUSTARD); crane(34, 20, WY + 62, (4, -11), TOMATO)
GS_ = 2088.0
t.hazard("WRECKING GUITAR", GS_, t.part(live(kit.guitar(43.0, TOMATO)), "swing", pivot=wp(AX, GP, AZ - 9.5), rot=rotw, world=True, axis=(0, 0, 1), a1=36.0, period=8, shapes=[tk.capsule((0, -35.0, 0), (0, -30.0, 0), 6.2), tk.capsule((0, -28, 0), (0, 0, 0), 1.2)]), sound="hz_animatronic", reach=6)
t.mover(t.part(live(kit.guitar(40.0, AQUA)), "strike", pivot=wp(4, WY + 58, -11), rot=rotw, world=True, axis=(1, 0, 0), a0=62.0, a1=-9.0, period=4, phase=1.0))
for x, z, tn, c, f_ in ((-52, -34, 160, OLIVE, 0), (-80, -36, 200, FLAMINGO, 2), (30, -36, 175, TEAL, 1)):      # tanks lend a hand
    p = wp(x, 0, z); prop(kit.tank(c, f_, CREAM), p[0], 0, p[2], rotw[1] + tn)

# =============================================================================================== the can-can of the boots
KS, HIP, LL = 2430.0, 25.5, 16.0; rows = []                                   # under the boots a lane stays open
for i, lat in enumerate((-18.4, -9.2, 0.0, 9.2, 18.4)):
    rows.append(t.part(live(kit.boot((TOMATO, MUSTARD, TEAL, MUSTARD, TOMATO)[i], leg=LL, stripes=((CREAM, NAVY), (CREAM, TEAL))[i % 2])), "swing", KS, lat, HIP, level=True, axis=(1, 0, 0), a1=62.0, period=4, phase=(0, 1, 0, 1, 0)[i], shapes=[tk.capsule((0, -4, 0), (0, -26, 0), 3.4), tk.capsule((0, -LL - 11, -8.5), (0, -LL - 11, 1.0), 3.3)]))
t.hazard("CAN-CAN BOOTS", KS, rows, sound="hz_animatronic", reach=28)
h0 = t.at(KS)[1] + HIP
for sg in (-1, 1):
    put(flat, mf.cylinder(2.4, h0 + 4, 12, False), KS, sg * 27, -t.at(KS)[1], TOMATO, refine=False); put(flat, mf.concat([mf.cylinder(2.7, 3.0, 12, False).move(0, y, 0) for y in np.arange(6, h0, 10)]), KS, sg * 27, -t.at(KS)[1], CREAM, refine=False)
put(flat, cbox(62, 5.0, 5.0, 0.8), KS, 0, HIP + 2.0, NAVY, refine=False); put(flat, cbox(70, 1.6, 9.0), KS, 0, HIP + 5.4, MUSTARD, refine=False); put(glow, octa([(x, 0, z) for x in np.arange(-28, 29, 4.0) for z in (-3.2, 3.2)], 0.9), KS, 0, HIP + 2.0, "#fff0b0")
fr = [mf.lathe([(4.4, -3.5), (3.4, 1.0)], 10).move(x, 0, 0) for x in (-18.4, -9.2, 0.0, 9.2, 18.4)]; put(flat, mf.concat([both(f) for f in fr]), KS, 0, HIP + 0.6, FLAMINGO, refine=False)
arch_ = [(-31, 0), (31, 0), (31, 6), (20, 15), (8, 19), (0, 26), (-8, 19), (-20, 15), (-31, 6)]; put(flat, plate(arch_, -2.0, depth=4.0), KS, 0, HIP + 6, TOMATO, refine=False); put(flat, facing(plate(arch_, 2.1, front=1), (0, 0, 1)), KS, 0, HIP + 6, TOMATO, refine=False); put(pics, two("smiley0", 15, 15, 0, 11, 5.2), KS, 0, HIP + 6, 1.0, bake=False); put(glow, octa([(x, y + 0.6, -2.4) for x, y in arch_[2:]], 1.2), KS, 0, HIP + 6, "#fff0b0")
for sg in (-1, 1):
    mob2 = [crowd_strip(t.off(s, sg * 42, 0) * [1, 0, 1] + [0, y, 0], t.off(s + 38, sg * 42, 0) * [1, 0, 1] + [0, y, 0], 12.0, int(s) + sg, 0.5) for s, y in ((2362, 3), (2400, 3), (2438, 3))]; t.mover(group(mob2, phase=1 + sg, slide=(0, 1, 0), d0=0, d1=2.0, period=4))

# =============================================================================================== the carousel of jets
JC, JR, JV = 2736.0, 60.0, 5.0; jc = t.off(JC, 24.0, 0) * [1, 0, 1]; jy = float(t.at(JC)[1]); n = 48; loop = np.stack([jc[0] + JR * np.sin(np.arange(n) * TAU / n), np.full(n, jy), jc[2] + JR * np.cos(np.arange(n) * TAU / n)], 1); jw = float(np.linalg.norm(np.roll(loop, -1, 0) - loop, axis=1).sum()); CTOP = jy + 27.0
q = np.arange(2600, 2870, 0.5); d = np.hypot(t.at(q)[:, 0] - jc[0], t.at(q)[:, 2] - jc[2]) - JR; cross = [float(q[i]) for i in np.nonzero(np.sign(d[1:]) != np.sign(d[:-1]))[0]]; print("jets cross the line at", cross)
JCOL = (TEAL, FLAMINGO, OLIVE, MUSTARD, "#8a7ad8", TOMATO); jets = [[], []]
for i in range(6):
    m = place(kit.jet(JCOL[i], CREAM), 0, 0, 0, yaw=180) + [("flat", mf.cylinder(0.55, 25, 8, False).move(0, 2.4, 0), CREAM)]; ph = jw / JV * i / 6; hull_ = [tk.capsule((0, 0, -9.5), (0, 0, 9.5), 2.9), tk.box((0, 0, -4.5), (10.0, 0.5, 3.2))]
    jets[0].append(t.part(live(m), "path", path=loop, d1=JV, phase=ph, shapes=hull_)); jets[1].append(t.part((), "path", path=loop, d1=JV, phase=ph, shapes=hull_))
for i, s in enumerate(cross[:2]):
    t.hazard("FIGHTER JETS", s, jets[i], sound="hz_roller", reach=14)
roof = []; seg = 24
for i in range(seg):
    a0, a1 = TAU * i / seg, TAU * (i + 1) / seg; f = lambda r_, a, y: (r_ * math.sin(a), y, r_ * math.cos(a))  # noqa: E731
    c = (TOMATO, CREAM)[i % 2]; P = [f(4, a0, 24), f(4, a1, 24), f(70, a1, 3.5), f(70, a0, 3.5)]; nn = tk.unit(V(math.sin((a0 + a1) / 2), 3.0, math.cos((a0 + a1) / 2))); roof.append(("flat", facing(mf.Mesh(P, [(0, 1, 2), (0, 2, 3)], np.tile(nn, (4, 1)), [(0, 0), (1, 0), (16, 66), (0, 66)]), nn), c)); P = [f(4, a0, 23), f(4, a1, 23), f(70, a1, 2.5), f(70, a0, 2.5)]; roof.append(("glow", facing(mf.Mesh(P, [(0, 1, 2), (0, 2, 3)], np.tile(-nn, (4, 1)), [(0, 0), (1, 0), (16, 66), (0, 66)]), -nn), ("#b83a30", "#d9a878")[i % 2]))
    am = (a0 + a1) / 2; o = tk.unit(V(math.sin(am), 0, math.cos(am)))
    for sg, cc_ in ((1, (MUSTARD, TEAL)[i % 2]), (-1, ("#b07a20", "#0f6a66")[i % 2])):
        k = 0.08 * sg; val = [f(70 + k, a0, 3.6), f(70 + k, a1, 3.6), f(70.4 + k, a1, -1.0), f(70.4 + k, am, -5.0), f(70.4 + k, a0, -1.0)]
        roof.append(("flat", facing(mf.Mesh(val, [(0, 1, 2), (0, 2, 4), (4, 2, 3)], np.tile(o * sg, (5, 1)), [(0, 0), (9, 0), (9, 4), (4, 8), (0, 4)]), o * sg), cc_))
roof.append(("glow", octa([f(r_, TAU * i / seg, 23.0 - (r_ - 4) * 20.5 / 66 - 0.8) for i in range(0, seg, 2) for r_ in (16, 28, 40, 52, 64)], 0.8), "#fff3c4"))      # strings of bulbs under it
roof += [("glow", octa([f(70.6, TAU * (i + 0.5) / 48, 3.2) for i in range(48)], 1.0), "#fff0b0"), ("flat", mf.lathe([(5, 23), (7, 25), (3, 31), (0.01, 33)], 14), MUSTARD), ("flat", moved(mf.disc(7.5, 14), 0, 22.6, 0, rx=180), TOMATO)] + place(kit.jet(TOMATO, CREAM), 0, 48, 0, pitch=-70, k=1.25)
t.mover(t.part(live(roof), "spin", pivot=V(jc[0], CTOP - 3.0, jc[2]), world=True, axis=(0, 1, 0), a1=math.degrees(JV / JR)))
add(steel, mf.lathe([(16, 0), (16, 5), (9, 7), (6.2, 12), (6.2, CTOP + 14)], 20).move(*jc), MUSTARD); add(flat, mf.concat([mf.cylinder(6.6, 2.4, 20, False).move(jc[0], y, jc[2]) for y in np.arange(14, CTOP, 9.0)]), TOMATO, refine=False); add(steel, mf.lathe([(72, 0), (72, 2.4), (14, 3.0)], 40).move(*jc), "#a884c4", refine=False); add(flat, mf.cylinder(72.6, 1.2, 40, False).move(jc[0], 0.9, jc[2]), INK, refine=False)
for i, a in enumerate(np.arange(6) * TAU / 6):
    paint(moved(pic("smiley%d" % (i % 2), 9.5, 9.5), 0, 21, -7.0).rotate(0, math.degrees(a), 0).move(*jc))

# =============================================================================================== the pillow fort
QC = (FLAMINGO, MINT, CREAM, "#b7a3e8", CORAL, "#ffe08a", AQUA); g_ = np.random.default_rng(77); n_p = 0
for i, s in enumerate(np.arange(2908, 3100, 27.0)):
    y = float(t.at(s)[1]); a = math.degrees(math.atan2(*t.fwd(s)[[0, 2]]))
    for lat, hi in ((0, min(float(t.at(s + q)[1]) for q in (-15, 0, 15)) - 19.6), (-34.5, y + (3, 16, 6, 20)[i % 4]), (34.5, y + (18, 5, 22, 8)[i % 4])):
        n = max(1, int(round(hi / 13.0))); h = hi / n
        for k in range(n):
            if lat == 0 and k < n - 2:
                continue
            w, d = (30, 30) if lat == 0 else (27, 30); m = moved(kit.pillow(w * g_.uniform(0.96, 1.08), d * g_.uniform(0.96, 1.08), h * 1.12, 6), rx=90); p = t.off(s, lat, 0); add(quilt, moved(m, p[0] + g_.uniform(-1.5, 1.5), h * (k + 0.5), p[2] + g_.uniform(-1.5, 1.5), ry=a + g_.uniform(-9, 9)), QC[(i * 3 + k + (lat > 0) * 2 + (lat == 0)) % 7], refine=False); n_p += 1
print("pillows", n_p)
for s, tl in ((2945, 0), (3043, 1)):
    t.wall(s - 10, s + 10, x0=-17.0, x1=17.0, y0=-12.5, y1=21.0)                                          # mattress gates
    for sg in (-1, 1):
        put(quilt, kit.pillow(9, 44, 14, 6), s, sg * 21.5, 3, (TOMATO, TEAL)[tl], rz=sg * 3, refine=False)
    put(quilt, moved(kit.pillow(60, 9, 20, 6), 0, 0, 0), s, 0, 26.0, (MUSTARD, FLAMINGO)[tl], rz=(4, -5)[tl], refine=False)
PF = 2966.0; rows = []
for sg in (-1, 1):                                                           # somebody always starts
    m = place([("quilt", kit.pillow(12, 16, 6.5, 6), (CREAM, FLAMINGO)[sg > 0])], 0, 24.5, 0) + [("flat", struts([(0, 0, 0)], [(0, 18, 0)], 1.2, 6), (TEAL, TOMATO)[sg > 0]), ("flat", mf.sphere(2.6, 10, 6).move(0, 17.0, 0), (MINT, MUSTARD)[sg > 0])]
    rows.append(t.part(live(m), "hammer", PF, sg * 24.0, -1.5 + sg * 3.5, level=True, axis=(0, 0, 1), a0=-sg * 6.0, a1=sg * 88.0, period=4, phase=1 + sg, shapes=[tk.capsule((0, 21.5, 0), (0, 27.5, 0), 5.0), tk.capsule((0, 0, 0), (0, 18, 0), 1.2)]))
t.hazard("PILLOW FIGHT", PF, rows, sound="hz_gust", reach=7, cue="hz_gust", cue_beat=0.0)
fe = []
for i in range(90):                                                          # feathers
    s = 2930 + 190 * g_.random(); a = g_.uniform(0, TAU); r_ = g_.uniform(9, 26); p = t.off(s, r_ * math.cos(a), r_ * math.sin(a) + 4); w = g_.uniform(0.5, 0.9); m = plate([(-0.2, -3.2), (0.2, -3.2), (w, -0.6), (w * 0.7, 1.8), (0, 3.0), (-w * 0.7, 1.8), (-w, -0.6)]); b = m.copy(); b = facing(plate([(-0.2, -3.2), (0.2, -3.2), (w, -0.6), (w * 0.7, 1.8), (0, 3.0), (-w * 0.7, 1.8), (-w, -0.6)], 0.05, front=1), (0, 0, 1)); fe.append(moved(mf.concat([m, b]), *p, rx=g_.uniform(-60, 60), ry=g_.uniform(0, 360), rz=g_.uniform(-80, 80)))
t.mover(group([("flat", mf.concat(fe), "#fff6e2")], "swing", axis=(1, 0.4, 0), a1=2.0, period=16))


def drawers(w):
    """The flag of the day: underpants with hearts, w wide, hanging from y = 0."""
    h = w * 0.86; P = [(-0.5 * w, 0), (0.5 * w, 0), (0.55 * w, -h), (0.10 * w, -h * 0.96), (0, -h * 0.52), (-0.10 * w, -h * 0.96), (-0.55 * w, -h)]; rows = []; q = np.linspace(0, TAU, 17)[:-1]; ht = np.stack([0.95 * np.sin(q) ** 3, (13 * np.cos(q) - 5 * np.cos(2 * q) - 2 * np.cos(3 * q) - np.cos(4 * q)) / 16], 1) * w * 0.062
    for f_ in (-1, 1):
        o = f_ * 0.5; rows += [("flat", facing(plate(P, o, front=f_), (0, 0, f_)), "#f6e8c8"), ("flat", facing(plate([(-0.505 * w, 0.6), (0.505 * w, 0.6), (0.512 * w, -h * 0.12), (-0.512 * w, -h * 0.12)], o * 1.5, front=f_), (0, 0, f_)), TOMATO)] + [("flat", facing(plate([(x * w + a, -y * h + b) for a, b in ht], o * 1.5, front=f_), (0, 0, f_)), TOMATO) for x, y in ((-0.30, 0.30), (0.02, 0.32), (0.33, 0.29), (-0.33, 0.66), (0.34, 0.68), (-0.38, 0.88))]
    B = [(1.035 * x, y * 1.03 + (0.9 if y == 0 else -0.6)) for x, y in P]; rows.append(("flat", kit.prims.extrude_xy(B, 0.6), INK)); return rows


FP = 3080.0; p = t.off(FP, -25, 0); y = float(t.at(FP)[1]); add(flat, mf.cylinder(1.3, y + 58, 10, True, 0.9).move(p[0], 0, p[2]), TOMATO, refine=False); add(flat, octa([(p[0], y + 60, p[2])], 2.6), MUSTARD, refine=False)
t.mover(t.part(live(drawers(34.0)), "swing", FP, -7.0, 55.0, level=True, axis=(0.2, 1, 0), a1=9.0, period=8))

# =============================================================================================== the way home: camp, pools, a bouncing bomb
BB = 3392.0; hopm = lambda x0, x1, h, n: [(x0 + (x1 - x0) * u, 6.6 + h * 4 * u * (1 - u)) for u in np.arange(n) / n]      # noqa: E731
Pb = [t.off(BB, x, 0) * [1, 0, 1] + [0, y, 0] for x, y in hopm(-46, 46, t.at(BB)[1] - 6.6, 16) + hopm(46, 0, 9, 7) + hopm(0, -46, 9, 7)]; bw = float(np.linalg.norm(np.roll(Pb, -1, 0) - np.array(Pb), axis=1).sum())
bm = [("flat", kit.egg(6.3, 6.3, 6.3, 16, 10, (TOMATO, CREAM, TEAL, CREAM, MUSTARD, CREAM, AQUA, CREAM)), None), ("flat", moved(mf.cylinder(1.6, 1.6, 10), 0, 5.7, 0), INK), ("flat", pipe_along([(0, 7, 0), (0.6, 8.6, 0), (2.0, 9.6, 0)], 0.35, 5), KHAKI), ("glow", octa([(2.2, 9.9, 0)], 1.1), "#ffe27a"), ("neon", kit.on_ball("smiley1", 8.6, 8.6, 6.3, 6.3, 6.3, 0, 6, 1.03).rotate(0, 90, 0), 1.0), ("neon", kit.on_ball("smiley1", 8.6, 8.6, 6.3, 6.3, 6.3, 0, 6, 1.03).rotate(0, -90, 0), 1.0)]
t.hazard("BOUNCY BOMB", BB, [t.part(live(bm), "path", path=Pb, d1=8.0, phase=bw / 8.0 * i / 3, shapes=[tk.capsule((0, -0.01, 0), (0, 0.01, 0), 6.2)]) for i in range(3)], sound="hz_roller", reach=8)
for i, (s, lat, r_, nm, c) in enumerate(((3250, 34, 15, "duck", TOMATO), (3290, -36, 17, "flamingo", AQUA), (3352, 40, 16, "flamingo", MUSTARD), (3450, -34, 15, "duck", FLAMINGO), (3490, 36, 17, "flamingo", TOMATO), (2300, 52, 16, "flamingo", TOMATO), (2540, -46, 17, "duck", TEAL), (1850, 60, 18, "flamingo", MUSTARD), (1890, -52, 16, "duck", TOMATO), (500, -52, 17, "flamingo", TOMATO), (540, 60, 15, "duck", AQUA))):
    p = t.off(s, lat, 0); prop(kit.duck_pool(r_, nm, c), p[0], 0, p[2], look_at_line(p, s - 60), vis=900)
for i, (s, lat, k) in enumerate(((3262, -44, 1.0), (3310, 48, 1.3), (3332, -52, 1.1), (3420, 52, 1.2), (3440, 74, 1.0), (3500, -50, 1.3), (3530, 58, 1.1), (3552, -40, 0.9), (3370, -78, 1.4), (3470, -80, 1.2), (450, 56, 1.1), (470, -40, 1.0), (520, 40, 1.2), (2330, -48, 1.2), (2370, 84, 1.4), (2560, 44, 1.1), (2600, -52, 1.3), (1960, 48, 1.2), (1930, -40, 1.1), (3580, 88, 1.3), (3600, -92, 1.4))):      # the camp: striped tents
    p = t.off(s, lat, 0); c = (TOMATO, TEAL, MUSTARD, "#8a7ad8")[i % 4]; tent = []
    for j in range(10):
        a0, a1 = TAU * j / 10, TAU * (j + 1) / 10; R_ = 11.0; o = tk.unit(V(math.sin((a0 + a1) / 2), 0.7, math.cos((a0 + a1) / 2))); tent.append(("flat", facing(mf.Mesh([(R_ * math.sin(a0), 6, R_ * math.cos(a0)), (R_ * math.sin(a1), 6, R_ * math.cos(a1)), (0, 17, 0)], [(0, 1, 2)], np.tile(o, (3, 1)), [(0, 0), (6, 0), (3, 12)]), o), (c, CREAM)[j % 2])); o = tk.unit(o * [1, 0, 1]); tent.append(("flat", facing(mf.Mesh([(R_ * 0.92 * math.sin(a0), 0, R_ * 0.92 * math.cos(a0)), (R_ * 0.92 * math.sin(a1), 0, R_ * 0.92 * math.cos(a1)), (R_ * math.sin(a1), 6, R_ * math.cos(a1)), (R_ * math.sin(a0), 6, R_ * math.cos(a0))], [(0, 1, 2), (0, 2, 3)], np.tile(o, (4, 1)), [(0, 0), (6, 0), (6, 6), (0, 6)]), o), (CREAM, c)[j % 2]))
    prop(tent + [("flat", struts([(0, 16, 0)], [(0, 23, 0)], 0.35, 4), INK), ("flat", octa([(0, 23.4, 0)], 1.1), MUSTARD)], p[0], 0, p[2], 20 * i, k=k, vis=900)

# =============================================================================================== the dove, built from everybody's scrap
DS = L - 92.0; DV = t.at(DS) * [1, 0, 1]; dv = lambda m: m.move(*DV)           # noqa: E731
body = kit.egg(27, 23, 44, 26, 14); body = moved(body, 0, 84, 8, rx=8); add(scrap, dv(body)); neck = pipe_along([(0, 90, -16), (0, 99, -29), (0, 108, -34), (0, 114, -36)], np.array([20.5, 19.0, 17.5, 16.0]), 18); add(scrap, dv(neck)); head = mf.sphere(17.5, 24, 14).scale(1, 0.95, 1.05); add(scrap, dv(moved(head, 0, 121, -36)))
for y, z, r_, tilt in ((101, -30.6, 19.2, 44), (106.5, -33.2, 18.2, 30)):
    add(flat, dv(moved(tk.ring_pipe(r_, 1.1, 28, 5), 0, y, z, rx=90 - tilt * 0.6)), (TOMATO, MUSTARD)[y > 104], refine=False)
for k, (y0, sc, col) in enumerate(((117.5, 0.62, MUSTARD), (113.0, 0.38, "#e08a18"))):      # a beak, a little open
    bk = moved(facing(mf.lathe([(7.6, 0), (6.8, 5), (4.4, 11), (2.0, 16), (0.05, 19)], 14), None).scale(1, 1, sc), 0, 0, 0, rx=-90 + (8, -6)[k]); add(flat, dv(facing(bk.move(0, y0, -48), None)), col, refine=False)
add(flat, dv(mf.concat([mf.sphere(1.0, 8, 5).move(sg * 2.6, 121.0, -56) for sg in (-1, 1)])), INK, refine=False)
for sg in (-1, 1):
    e = moved(mf.cylinder(7.8, 3.6, 22, False), rx=-90); add(flat, dv(moved(e, sg * 10.6, 127.0, -47.5, ry=sg * -26)), INK, refine=False); q = moved(pic("doveye", 16.8, 16.8, 0, 0, flip=sg > 0), 0, 0, -3.9); paint(dv(moved(q, sg * 10.6, 127.0, -47.5, ry=sg * -26)))
crest = [facing(moved(plate([(-2.4, 0), (2.4, 0), (1.6, 9), (0, 14), (-1.6, 9)], -0.4, depth=0.8), 0, 136, -34, rx=30, rz=z), None) for z in (-32, 0, 32)]; add(scrap, dv(mf.concat(crest)), refine=False)
br = np.array([(9, 113.0, -62), (0, 114.6, -62.5), (-14, 114.0, -63), (-28, 110.0, -62), (-42, 103.0, -60)], float); add(flat, dv(pipe_along(br, np.array([0.8, 1.2, 1.2, 1.0, 0.6]), 6)), "#6a4a2a", refine=False); lf = []
for i in range(13):                                                          # the olive branch hangs out of one side
    u = 0.38 + 0.62 * i / 12; p = np.array([np.interp(u, np.linspace(0, 1, 5), br[:, k]) for k in range(3)]); sd = 1 if i % 2 else -1; m = plate([(-0.4, 0), (0.4, 0), (2.4, 4), (2.2, 7.5), (0, 11.5), (-2.2, 7.5), (-2.4, 4)], -0.3, depth=0.6); lf.append(moved(m, *(p + [0, 0, -0.6]), rz=(48 if sd > 0 else 172) + 9 * math.sin(i)))
add(flat, dv(mf.concat(lf)), "#4fae4a", refine=False); add(flat, dv(mf.concat([mf.sphere(2.2, 10, 6).move(*(np.array([np.interp(u, np.linspace(0, 1, 5), br[:, k]) for k in range(3)]) + [0, -3.0, -1.0])) for u in (0.45, 0.62, 0.86)])), OLIVE, refine=False)
for sg in (-1, 1):                                                           # legs in striped socks, on tank tracks
    hip, kn, ft = V(sg * 15, 68, 10), V(sg * 27, 38, 20), V(sg * 31, 7, 4); add(scrap, dv(struts([hip], [kn], 5.0, 10)), refine=False); sk = [kn + (ft - kn) * u for u in np.linspace(0, 1, 9)]
    for i in range(8):
        add(flat, dv(struts([sk[i]], [sk[i + 1]], 3.8, 10)), (TOMATO, CREAM)[i % 2], refine=False)
    add(scrap, dv(mf.sphere(6.0, 12, 7).move(*kn)), refine=False)
    for r in place(kit.track_loop(30.0, 8.5, 8.0), sg * 32, 0, 2):
        (paint if r[0] == "pics" else lambda m, c: add(flat, m, c, refine=False))(dv(r[1]), r[2])


def feather(Lf, w, tip=None):
    """One plate of the plumage along +y from the origin, front toward -z: [(mat, mesh, tint)]."""
    o = [(-w * 0.32, 0), (w * 0.32, 0), (w * 0.5, Lf * 0.45), (w * 0.47, Lf * 0.80), (w * 0.34, Lf * 0.92), (w * 0.10, Lf), (-w * 0.10, Lf), (-w * 0.34, Lf * 0.92), (-w * 0.47, Lf * 0.80), (-w * 0.5, Lf * 0.45)]; e = 0.8; rim = [(x * (1 + 2 * e / w), y * (1 + 1.2 * e / Lf) - 0.2) for x, y in o]; rows = [("scrap", plate(o, -0.5), None), ("flat", kit.prims.extrude_xy(rim, 0.7), INK), ("scrap", facing(plate(o, 0.5, front=1), (0, 0, 1)), "#c8b8c8")]
    return rows + ([("flat", plate([(-w * 0.485, Lf * 0.70), (w * 0.485, Lf * 0.70), (w * 0.47, Lf * 0.80), (w * 0.34, Lf * 0.92), (w * 0.10, Lf), (-w * 0.10, Lf), (-w * 0.34, Lf * 0.92), (-w * 0.47, Lf * 0.80)], -0.8), tip)] if tip else [])


for sg in (-1, 1):                                                           # wings: three rows of plates each, they beat slowly
    rows = []
    for n, r0, r1, a0, a1, w, z, tips in ((10, 46, 126, -14, 46, 17.0, 2.2, ("#f2b8c4", CREAM, "#b8d8e8")), (9, 34, 76, -22, 50, 17.0, 0.6, None), (7, 22, 44, -28, 58, 15.0, -1.0, None)):
        for i in range(n):
            u = i / (n - 1); an = a0 + (a1 - a0) * u; ln = r1 * (0.66 + 0.34 * math.sin(math.pi * (0.22 + 0.62 * u))); q = feather(ln, w, tips[i % 3] if tips else None); rows += place(q, 0, 0, z + 0.12 * i, roll=-sg * (90 - an))
    rows += [("scrap", mf.sphere(9, 14, 8).scale(1.2, 1, 0.8), None), ("flat", tk.ring_pipe(6, 1.0, 18, 4).move(0, 0, -7.4), INK), ("flat", moved(mf.disc(5.6, 18), 0, 0, -7.5, rx=-90), MUSTARD)]
    t.mover(t.part(live(rows), "swing", pivot=DV + V(sg * 23, 92, 0), world=True, axis=(0, 0, 1), a1=sg * 11.0, period=16))
tail = []
for i in range(7):
    tail += place(feather(46, 13, ("#f2b8c4", CREAM, "#b8d8e8")[i % 3]), 0, 80, 44 + 0.3 * abs(i - 3), roll=(i - 3) * 13.0, pitch=52)
for r in tail:
    add(t.mats[r[0]], dv(moved(r[1], 0, 0, 0)), r[2], refine=False)

# =============================================================================================== the skyline: what else ran aground here
prop(kit.battleship(), -270, -1.0, 40, yaw=-28, k=1.25); prop(kit.battleship(col="#c7a5c8"), 610, -1.0, -330, yaw=52, k=1.35)
p = t.off(3400, -112, 0); prop(kit.tub(), p[0], 0, p[2], look_at_line(p, 3270)); p = t.off(2330, 128, 0); prop(kit.tub(28, FLAMINGO), p[0], 0, p[2], look_at_line(p, 2210))
prop(kit.submarine(), -110, 0, -985, yaw=-48, k=1.1); prop(kit.submarine(col=TEAL), 60, 0, 700, yaw=62, k=1.2)
g_ = np.random.default_rng(31)
for a, b, n in ((428, 585, 22), (1890, 2620, 74), (3215, 3590, 52)):          # poppies and daisies as tall as houses
    for i in range(n):
        s = a + (b - a) * (i + g_.random()) / n; lat = (-1, 1)[i % 2] * g_.uniform(50, 118); p = t.off(s, lat, 0); h = g_.uniform(9, 19)
        if flat_distance(p[0], p[2], 0, L).min() > 40 and not (2590 < s < 2620 and lat > 0) and abs((p - WM) @ WF) > 34:
            paint(moved(pic(("poppies", "daisies")[int(g_.integers(2))], h, h, 0, h / 2 - 0.3), p[0], 0, p[2], ry=look_at_line(p, s - 40)), soft=True, vis=1000)
for s, x, y in ((352, -17.0, 5.0), (2267, 15.0, 8.0), (2517, -16.0, 5.0), (3489, 17.0, 6.0)):      # mortars that blow the confetti rings
    p = t.off(s, x, y); g = V(p[0], 0, p[2]); add(steel, mf.lathe([(4.6, 0), (4.2, 3), (2.6, 4), (2.4, 11), (3.2, 11.6), (3.3, 13), (2.7, 13.05), (2.7, 12.5)], 12).move(*g), (FLAMINGO, TEAL, MUSTARD, CORAL)[int(s) % 4], refine=False); add(flat, mf.disc(3.1, 12).move(*(g + [0, 12.6, 0])), INK, refine=False); r_ = np.random.default_rng(int(s)); H = p[1] - 17
    bits = [("glow", octa([(r_.uniform(-1, 1) * (1.0 + 4.0 * u), H * u - H, r_.uniform(-1, 1) * (1.0 + 4.0 * u)) for u in r_.random(16)], 0.42), c) for c in (TOMATO, CREAM, AQUA, MUSTARD)]; t.mover(t.part(live(bits), "shoot", pivot=g + V(0, 12, 0), world=True, slide=(0, 1, 0), d0=-0.5, d1=H, period=4, window=(0.0, 2.0)))

# =============================================================================================== rings
turn = lambda m, q: m.rotate(0, 0, q)                                          # noqa: E731
links = [turn(cbox(3.6, 1.0, 2.6).move(0, 16.3, 0), q) for q in np.arange(0, 360, 15.0)]; dz = lambda r_, n_, z: plate([((r_ if j % 2 else r_ * 0.55) * math.cos(math.pi * j / n_), (r_ if j % 2 else r_ * 0.55) * math.sin(math.pi * j / n_)) for j in range(2 * n_)], z)      # noqa: E731
fl_ = [(2.6, INK, 0.05), (2.1, CREAM, 0.0)]; dais = [(flat, mf.concat([turn(dz(r_, 7, z - 1.7).move(0, 17.0, 0), q) for q in np.arange(30, 390, 60.0)]), c) for r_, c, z in fl_] + [(flat, mf.concat([turn(facing(moved(mf.disc(0.85, 8), 0, 17.0, -1.85, rx=-90), (0, 0, -1)), q) for q in np.arange(30, 390, 60.0)]), MUSTARD)]
t.ring_art([(flat, tk.ring_pipe(16.4, 0.85, 48, 5), INK), (flat, mf.concat(links[::2]), "#9aa0b4"), (flat, mf.concat(links[1::2]), TOMATO)] + dais + [(glow, tk.ring_pipe(15.22, 0.24, 48, 4), NEON)])
cf = np.random.default_rng(3); pc = [moved(cbox(1.5, 0.9, 0.16), 0, 0, 0, rx=cf.uniform(0, 90), ry=cf.uniform(0, 180)).move(*(V(math.cos(a), math.sin(a), 0) * cf.uniform(8.7, 11.2) + [0, 0, cf.uniform(-1.6, 1.6)])) for a in np.arange(44) * TAU / 44]
t.gold_art([(flat, tk.ring_pipe(7.95, 0.58, 30, 6), tk.rgb("#e0a020") * 1.35), (glow, tk.ring_pipe(7.35, 0.17, 32, 4), "#ffd23a")] + [(glow, mf.concat(pc[i::4]), (TOMATO, CREAM, AQUA, "#ff7ad0")[i]) for i in range(4)])

# =============================================================================================== things to take on the way
for s, x, y in ((352, -17.0, 5.0), (1250, 17.0, 6.0), (1411, -14.0, -11.0), (2267, 15.0, 8.0), (2517, -16.0, 5.0), (3120, 0.0, 15.0), (3489, 17.0, 6.0)):
    t.gold(s, x, y)
for s in (180, 480, 1176, 1820, 2596, 3283, 3660):
    t.pedals(s)
t.warp(L - 178, L - 6); t.warp(1520, 1700)
t.moment(66, "hz_animatronic", "EVERYBODY QUIT"); t.moment(586, "hz_gust", "DOWN THE DAISY"); t.moment(812, "hz_train_horn", "WAR ROOM, SNACKS ONLY"); t.moment(1490, "hz_reel", "NO BOMBS, ONLY DISCO"); t.moment(1716, "hz_gust", "MIND THE GAP"); t.moment(1985, "hz_crusher", "TEAR IT DOWN"); t.moment(2908, "hz_gust", "THE PILLOW FORT"); t.moment(3078, "hz_gust", "HOME TO THE DOVE")



def fit_walls():
    """Pulls the box walls in until none lies behind the art (sleeves, lips and ribs stick out into the open)."""
    S_ = np.arange(0, L, 3.0); clr = t._clearance(); a = np.arange(clr.shape[1]) * 2 * math.pi / clr.shape[1]
    for i, s in enumerate(S_):
        w = t._wall_at(s)
        if w is None or w["r"] > 0:
            continue
        for q, c in zip(a, clr[i]):
            x, y = math.cos(q), math.sin(q); dx = (w["x1"] if x > 0 else w["x0"]) / x if abs(x) > 1e-6 else 1e9; dy = (w["y1"] if y > 0 else w["y0"]) / y if abs(y) > 1e-6 else 1e9
            if min(dx, dy) < 75 and min(dx, dy) - c > 2.0:
                if abs(y) > 0.45:
                    w["y1" if y > 0 else "y0"] = round(float((c + 1.5) * y), 2)
                else:
                    w["x1" if x > 0 else "x0"] = round(float((c + 1.5) * x), 2)


def ledger(top=16):
    """Where the triangles go."""
    n = {}
    for it in t.items:
        q = COUNT.get(id(it), 0); n[q] = n.get(q, 0) + it.mesh.nt
    src = open(__file__).read().split("\n"); print("  triangles by line: " + "; ".join("%d %s" % (v, src[q - 1].strip()[:46]) for q, v in sorted(n.items(), key=lambda r: -r[1])[:top]))


def wall_faults():
    """Where a soft wall lies behind the art: the ray that fails, per stretch."""
    S_ = np.arange(0, L, 3.0); clr = t._clearance(); a = np.arange(clr.shape[1]) * 2 * math.pi / clr.shape[1]; last = -99
    for i, s in enumerate(S_):
        w = t._wall_at(s)
        if w is None or s - last < 24:
            continue
        with np.errstate(divide="ignore"):
            d = np.full(len(a), w["r"]) if w["r"] > 0 else np.minimum(np.where(np.cos(a) > 1e-6, w["x1"] / np.cos(a), np.where(np.cos(a) < -1e-6, w["x0"] / np.cos(a), 1e9)), np.where(np.sin(a) > 1e-6, w["y1"] / np.sin(a), np.where(np.sin(a) < -1e-6, w["y0"] / np.sin(a), 1e9)))
        k = np.where(d < 70, d - clr[i], -9); j = int(k.argmax())
        if k[j] > 2.5:
            last = s; print("    wall fault s %.0f at %.0f deg: wall %.1f, art %.1f" % (s, math.degrees(a[j]), d[j], clr[i][j]))


MEDALS = dict(bronze=87.0, silver=78.0, gold=70.0, raceGold=218.5)          # seconds, engine run of Dec 24: strong pilot 70.5 best lap, 214.4 race; gold = best lap - 1 %, silver 1.12 x, bronze 1.25 x gold, raceGold = race + 2 %


def medals():
    """Measured medal times instead of the kit's guess from the lap length."""
    if MEDALS is None:
        return
    path = os.path.join(t.out, "track.json"); d = json.load(open(path)); m = dict(MEDALS); d["raceGold"] = m.pop("raceGold"); d["medals"] = m; json.dump(d, open(path, "w"), separators=(",", ":"))


def pictures_of(args):
    for q in [a for a in args if a.startswith("--at=")]:                     # --at=640,1200:0:0:40  full-size pictures: s : lat : vert : degrees to the right : degrees up : seconds after GO
        for k in q[5:].split(","):
            v = [float(x) for x in k.split(":")]; tm = v[5] if len(v) > 5 else v[0] / 46.0; v += [0.0] * 5; F = t.frame(v[0]); a, b = math.radians(v[3]), math.radians(v[4]); e = t.off(v[0], v[1], v[2] + 0.8); t.shot("at-%s" % k.replace(":", "_"), e, e + F @ V(math.sin(a) * math.cos(b), math.sin(b), math.cos(a) * math.cos(b)) * 20, t=tm, ss=2)
    for q in [a for a in args if a.startswith("--eye=")]:                    # --eye=name:x:y:z:lookx:looky:lookz
        for k in q[6:].split(","):
            v = k.split(":"); w = [float(x) for x in v[1:]]; t.shot("eye-" + v[0], w[:3], w[3:6], 60, 10.0, 1500, 950, 2)


# =============================================================================================== build
for h in t.hazards:                                                          # how far away moving things are drawn
    for p in h["parts"]:
        RANGE[id(p)] = dict(PARASOL=240, **{"TEA CUPS": 240, "MIRROR BOMB": 320, "FLOWER BARRELS": 700, "TWIRLING BATON": 700, "SLEEPWALKER": 900, "CAN-CAN BOOTS": 600, "FIGHTER JETS": 620, "PILLOW FIGHT": 600, "BOUNCY BOMB": 520}).get(h["name"], 900.0)
for p in t.movers:
    P = np.concatenate([m.P for _, m in p.meshes]); RANGE[id(p)] = RANGE.get(id(p)) or float(np.clip(24.0 * np.linalg.norm(P.max(0) - P.min(0)), 300.0, 900.0))
if __name__ == "__main__":
    fit_walls(); ledger(); t.build(); medals()
    if "--look" not in sys.argv:                                             # --look: pictures only, no rules checked
        t.check(); wall_faults()
    pictures_of(sys.argv)
    if "--fly" in sys.argv:
        t.fly(24, W=640, H=400); t.overview()
    for q in [a for a in sys.argv if a.startswith("--to=")]:                 # --to=<project>: install into another copy of the game (a test copy)
        tk.GAME = q[5:]; tk.TRACKS = os.path.join(tk.GAME, "Assets/StreamingAssets/PlayableR23/Tracks"); t.install()
    if "--install" in sys.argv:
        t.install()
