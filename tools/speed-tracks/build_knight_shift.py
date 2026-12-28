"""KNIGHT SHIFT: a castle that works nights. Over the troll bridge toward a gate that is a helmet, under the toll barrier, round the round table (a record, a lance for a needle, knights
who bang their heads), down the mine of the dwarves, out through the waterfall to the elves (hair salon under mushrooms), up a canyon of organ pipes beside a dragon, round the library in
the wizard's tower, between the teeth of the big one who snores on his gold, home along the battlements into the morning, past the drum kit. The people are those of level 7, HEAVY MEDIEVAL."""
import json
import math
import os
import sys

import numpy as np
from PIL import Image

import trackkit as tk
from trackkit import V, mf, moved

BPM = 150
t = tk.Track("knight-shift", "KNIGHT SHIFT", song="knight_shift", bpm=BPM, tagline="a castle that works nights", far=1500)
_part, PARTS = t.part, {}


def part(meshes, *a, **k):
    """Same as t.part, with all meshes of one material joined (fewer draw calls)."""
    rows, by = [], {}
    for q in meshes or ():
        m = q[1].copy(); m = tk.tinted(m, q[2]) if len(q) > 2 and q[2] is not None else m
        if id(q[0]) not in by:
            by[id(q[0])] = len(rows); rows.append((q[0], []))
        rows[by[id(q[0])]][1].append(m)
    p = _part([(a_, mf.concat(ms)) for a_, ms in rows], *a, **k); f = sys._getframe(1)
    while f.f_code.co_name in ("group", "live"):
        f = f.f_back
    PARTS[id(p)] = f.f_lineno; return p


t.part = part

# =============================================================================================== the line
pen = t.pen(0, 30.0, 0, heading=0)
pen.straight(92, 0).mark("troll")                                            # the bridge, then a weave between the camps
pen.arc(95, 36, 2).arc(95, -72, 4).arc(95, 36, 2).mark("camp_end").straight(32, 0).mark("gate").straight(48, 0).mark("gate_end")
pen.straight(56, 1).mark("hall").arc(64, 90, 1).straight(66, 0).mark("hall_end")      # a quarter round the table
pen.straight(24, -5).straight(24, -14.5).straight(66, -53).straight(24, -14.5).straight(24, -5).mark("mine")      # never steeper than 40 degrees
pen.arc(100, -50, 0).straight(30, 0).mark("forge").arc(100, 50, 0).straight(30, 1).mark("falls").straight(30, 2)
pen.arc(94, -90, 2).mark("elves").straight(40, 3).arc(94, -90, 5).mark("forest_end")
pen.straight(30, 3).arc(130, -26, 14).arc(130, 52, 30).arc(130, -52, 24).arc(130, 26, 10).straight(108, 8).mark("tower").arc(60, 270, 64).mark("tower_end")
pen.straight(20, 2).arc(92, 78, -10).straight(66, -26).mark("cave").straight(40, -10).arc(92, -58, -5).mark("teeth").straight(70, -2).mark("cave_end")
pen.arc(110, -20, 2).straight(110, 6).mark("wall").arc(130, 24, 2).arc(130, -48, 0).arc(130, 24, -2).mark("wall_end")
pen.straight(200, -8).mark("towers").straight(246, -20).mark("uturn").arc(85, -180, -13).mark("yard").straight(190, 0)
pen.pts.pop()
t.line(pen, round_y=17.0)
L = t.length; SG = np.arange(0, L, 2.0)

import knight_shift_art as art                                              # noqa: E402
from knight_shift_art import BONE, EMBER, GOLD, INK, LILAC, MOSS, NIGHT, PINK, RED, SLATE, STONE, TEAL, WINE  # noqa: E402
import knight_shift_kit as kit                                              # noqa: E402
from knight_shift_kit import actor, amp, both, box_uv, carve, cbox, dish, drum, egg, facing, grid_mesh, light, octa, path_bar, pic, logs, pipe_along, place, plate, sag, shell, struts, two, upright  # noqa: E402

UPR, TAU = V(0, 1, 0), 2 * math.pi
NEON = "#35ffd0"

# =============================================================================================== air, light, materials
SKY = os.path.join(tk.STAGE, t.slug, "sky-%s.png" % art.rev(art.sky))
if not os.path.exists(SKY):
    art.sky(SKY)
t.sky("#1c4c74", "#5a9aa8", "#1a4a5c", light=0.62, floor=(0.12, 0.13, 0.19), panorama=SKY); t.fog("#2a6a80", 0.00055); t.sun(202, 36, "#e8c4f0", 0.95, glow=0.0); t.racers_light("#8aa0d0", "#7a7ab0", "#3a5070", 1.0)
t.cell = 1150.0; t.exposure = 1.0; t.par = 41.0; t.roof = 330.0
t.gate_colour, t.gate_dark, t.gold_colour = "35ffd0", "140f24", "ffc02e"


def M(name, gen, **k):
    return t.mat(name, gen, **k, rev=art.rev(gen))


STONES = dict(kind="paint", size=512, relief=0.0)
ashlar = M("ashlar", art.ashlar, tile=22.0, **STONES); rock = M("rock", art.rock, tile=46.0, **STONES); planks = M("planks", art.planks, tile=18.0, **STONES); tin = M("tin", art.tin, tile=22.0, **STONES); leaves = M("leaves", art.leaves, tile=24.0, **STONES); turf = M("turf", art.turf, tile=70.0, **STONES)
hoard = M("hoard", art.hoard, tile=40.0, **STONES); scales = M("scales", art.scales, tile=20.0, **STONES); bark = M("bark", art.bark, tile=42.0, **STONES); books = M("books", art.books, tile=30.0, **STONES); river = M("river", art.river, tile=74.0, **STONES); flat = M("flat", art.flat_paint, tile=9.0, size=256, relief=0.0); grille = M("grille", art.grille, tile=5.0, size=256, relief=0.0)
pics = M("pics", art.pictures, kind="cut", tile=art.PM, size=art.SIZE, relief=0.0); cast = M("cast", art.cast, kind="glow", tile=art.PM, size=art.SIZE, relief=0.0, emit=0.0); glow = t.mat("glow", kind="glow", emit=1.2); haze = t.mat("haze", kind="beam")
neon = tk.Mat(); neon.name, neon.kind, neon.m, neon.emit = "neon", "glow", pics.m, 0.35
KEY = dict(t.mats, neon=neon, guest=neon)
for q in t.mats.values():                                                    # unshaded materials never read roughness or occlusion: leave those maps out (half the memory)
    if q.m.unshaded and q.m.gen:
        q.m.textures = lambda f=q.m.textures: {k: v for k, v in f().items() if k != "orm"}
PAINT = {"flat": 9.0, "glow": 9.0, "neon": 0.0, "pics": 0.0}                    # materials that a moving part draws from the picture sheet, and their tile
_bake, _shift, RANGE = t._bake_part, t._append, {}


def weld(mat, m):
    """After the bake nothing reads the normals of unshaded paint, nor the grain of plain paint: without them most corners of a mesh are one vertex (72 bytes each)."""
    if not mat.m.unshaded:
        return m
    m.N[:] = (0, 1, 0)
    if mat.name in ("flat", "glow"):
        m.UV[:] = 0
    m.C[:] = np.round(m.C * 24) / 24 if mat.name == "flat" else m.C; return tk.compact(m)


def on_sheet(m):
    """A mesh in plain paint, moved to the patch of plain paint on the picture sheet."""
    u0, v0, u1, v1 = art.cell("paint", 2.0); q = m.copy(); q.UV[:] = ((u0 + u1) / 2, (v0 + v1) / 2); q.C[:, :3] *= 1.02; return q


def bake_part(p):
    """The light first, then everything that can be on the picture sheet becomes one mesh: one draw call instead of three or four."""
    _bake(p); rest, sheet = [], []
    for mat, m in p.meshes:
        k = PAINT.get(mat.name); (rest if k is None else sheet).append((mat, m) if k is None else on_sheet(m) if k else m)
    p.meshes = [(a, weld(a, m)) for a, m in ([(pics, mf.concat(sheet))] if sheet else []) + rest]


def bake():
    _light()
    for it in t.items:
        it.mesh = weld(it.mat, it.mesh)


_light, t._bake = t._bake, bake


def append(sc, out):
    """Moving parts are not drawn from very far away."""
    for q in (q for q in os.listdir(out) if q.startswith("tx_trk_cast")):     # the sheet with the people is the largest picture: a third less at the same look
        Image.open(os.path.join(out, q)).convert("RGB").save(os.path.join(out, q), quality=82, optimize=True)
    for q in (q for q in os.listdir(out) if q.startswith("tx_trk_pictures")):
        im = Image.open(os.path.join(out, q)); im.load(); im.save(os.path.join(out, q), optimize=True)
    _shift(sc, out); f = os.path.join(out, "map.json"); man = json.load(open(f))
    for p in t._parts():
        for c in p.chunks:
            man["chunkVisibilityRanges"][c] = float(RANGE.get(id(p), 0.0))
    json.dump(man, open(f, "w"), separators=(",", ":"))


t._bake_part, t._append = bake_part, append
COUNT, HELPERS = {}, ("paint", "put", "add", "prop", "propat")


def add(mat, mesh, tint=None, **k):
    v = k.get("vis", 0.0); k["vis"] = 520.0 if 0 < v <= 520 and mat.name in ("flat", "glow", "pics", "planks") else 900.0 if v and mat.name in ("flat", "cast") else 0.0      # only where it saves much: every step is several meshes more
    n = len(t.items); t.add(mat, mesh, tint=tint, **k); f = sys._getframe(1)
    while f.f_code.co_name in HELPERS:
        f = f.f_back
    for it in t.items[n:]:
        COUNT[id(it)] = f.f_lineno


def put(mat, mesh, s, lat=0.0, vert=0.0, tint=None, ry=0.0, rz=0.0, rx=0.0, level=True, **k):
    add(mat, t.put(mesh, s, lat, vert, level=level, rx=rx, ry=ry, rz=rz), tint, **k)


SELF = ("pics", "neon", "cast", "guest")                                      # these keep their own colors: no light is baked onto them


def prop(rows, x=0.0, y=0.0, z=0.0, yaw=0.0, k=1.0, pitch=0.0, roll=0.0, vis=0.0, soft=False, bake=False, refine=False):
    """A prop of the kit in the world; it looks toward azimuth yaw + 180 (yaw 0: south). bake: pictures take the light of the place too."""
    for r in place(rows, x, y, z, yaw, pitch, roll, k):
        add(KEY[r[0]], r[1], r[2], refine=refine, vis=vis, soft=soft, **(dict(bake=bake) if r[0] in SELF else {}))


def heading(s):
    f = t.fwd(s); return math.degrees(math.atan2(f[0], f[2]))


def propat(rows, s, lat, y=None, turn=0.0, **k):
    """The same beside the line, y in the world (None: at the height of the line); turn 0 looks back at the pilot who comes."""
    p = t.off(s, lat, 0); prop(rows, p[0], p[1] if y is None else y, p[2], heading(s) + turn, **k)


def live(rows):
    """Prop rows for a moving part: pictures shine a little, so that no light has to be baked for them."""
    return [((neon if r[0] in ("pics", "neon", "guest") else KEY[r[0]]), r[1], r[2] if len(r) > 2 else None) for r in rows]


def group(rows, move="pump", centre=None, **k):
    """World-placed prop rows as one moving part."""
    c = np.mean([r[1].P.mean(0) for r in rows], 0) if centre is None else V(centre); return t.part([(a, m.copy().move(*(-c)), col) for a, m, col in live(rows)], move, pivot=c, world=True, **k)


def beside(rows, s, lat, y=0.0, turn=0.0, k=1.0, roll=0.0, pitch=0.0):
    """Prop rows moved into the world beside the line, y in the world."""
    p = t.off(s, lat, 0); return place(rows, p[0], y, p[2], heading(s) + turn, pitch, roll, k)


def look_at_line(p, s):
    """The yaw that turns a picture (which faces -z) from p toward the line at s."""
    d = t.at(s) - V(p); return math.degrees(math.atan2(-d[0], -d[2]))


def line_distance(P, s0, s1, step=1.0):
    P = np.asarray(P, float).reshape(-1, 3); Q = t.at(np.arange(s0, s1, step)); d = np.full(len(P), 1e9)
    for q in Q:
        d = np.minimum(d, np.linalg.norm(P - q, axis=1))
    return d


def near_line(X, Z, s0, s1, step=6.0):
    """Horizontal distance to a stretch of the line and the height of the line there."""
    d = np.full(np.shape(X), 1e9); y = np.zeros(np.shape(X))
    for q in t.at(np.arange(s0, s1, step)):
        e = np.hypot(X - q[0], Z - q[2]); y = np.where(e < d, q[1], y); d = np.minimum(d, e)
    return d, y


def sleeve(mat, s0, s1, r=21.0, col="#8a6ad0", step=14, n=18):
    """A short tunnel through a wall, seen from inside and from outside."""
    add(mat, box_uv(t.loft(s0, s1, tk.circle(r, n), step=step, inside=True)), col); [add(mat, box_uv(t.loft(a, b, tk.circle(r + 0.5, n), step=step * 1.5)), col, refine=False) for a, b in ([(s0, s1)] if s1 - s0 < 62 else [(s0, s0 + 24), (s1 - 40, s1)])]      # from outside only its ends are seen
    for s in (s0, s1):
        put(mat, tk.ring_pipe(r + 0.9, 1.5, n, 5), s, tint=col, level=False, refine=False)


ss = lambda a, b, x: tk.smoothstep(a, b, x)                                  # noqa: E731
mix = lambda a, b, k: a + (b - a) * k                                        # noqa: E731

# =============================================================================================== the land
HC, HR, HF = V(64.0, 0, 451.0), 92.0, 10.0                                   # the great hall: middle, inner radius, floor
TC, TR = V(45.0, 0, 871.0), 83.0                                             # the wizard's tower
MC = V(-178.0, 0, 716.0)                                                     # the mountain
LAKE = -20.0


def land(X, Z):
    """Height of the ground: a lake in the south with the bridge over it, the castle rock, a deep green valley in the east, a canyon that climbs west, hills all round."""
    n = lambda k, a, b: np.sin(X / k + a) * np.cos(Z / (k * 0.83) + b)       # noqa: E731
    r = np.hypot(X - 150, Z - 330); h = 6 + 3.0 * n(57, 0.4, 1.1) + 2.0 * n(23, 2.0, 0.2) + ss(560, 1050, r) * (46 + 34 * n(170, 1.0, 2.0) + 16 * n(70, 0.0, 1.0)); h = h + ss(880, 1010, Z) * ss(150, 260, X) * 42 + ss(700, 860, X) * 30
    west, east = -152.0 + 6 * np.sin(Z / 40), 96.0 + 26 * np.sin(Z / 71 + 1.2) + ss(-150, -420, Z) * 160; bay = ss(west - 16, west + 6, X) * (1 - ss(east - 8, east + 20, X)) * (1 - ss(310, 336, Z + 0.06 * np.abs(X))) * ss(-900, -640, Z); bay = np.maximum(bay, ss(-520, -380, X) * (1 - ss(180, 420, X)) * (1 - ss(-420, -330, Z)) * ss(-900, -700, Z)); h = mix(h, -46.0, bay)
    isle = 1 - ss(30, 58, np.hypot(X + 85, Z + 190)); h = np.where(isle > 0, np.maximum(h, mix(-46.0, -9.0, isle)), h)
    d, y = near_line(X, Z, 1096, 1490); h = np.minimum(h, mix(y - 43 + 3 * n(21, 0, 0), np.maximum(h, 2.0), np.maximum(ss(66, 140, d), (1 - ss(500, 508, X)) * (1 - ss(655, 700, Z))))); d, y = near_line(X, Z, 1484, 1880); h = np.minimum(h, mix(y - 47, np.maximum(h, y + 14), ss(62, 96, d))); d, y = near_line(X, Z, 1880, 1925); h = np.minimum(h, mix(y - 36, 1e3, ss(40, 90, d)))
    k = 1 - ss(84, 128, np.hypot(X - TC[0], Z - TC[2])); h = mix(h, 14.0, k * 0.9); return mix(h, 3.0, 1 - ss(104, 135, np.hypot(X - HC[0], Z - HC[2])))


def height(x, z):
    return float(land(np.array([float(x)]), np.array([float(z)]))[0])


def axis_cells(a, b, fine, lo, hi, grow=1.35):
    q = list(np.arange(a, b + 1, fine)); w = fine
    while q[-1] < hi:
        w *= grow; q.append(q[-1] + w)
    w = fine
    while q[0] > lo:
        w *= grow; q.insert(0, q[0] - w)
    return np.array(q)


GX, GZ = axis_cells(-270, 740, 34.0, -1150, 1500, 1.42), axis_cells(-300, 1000, 34.0, -1350, 1500, 1.42); gx, gz = np.meshgrid(GX, GZ, indexing="ij"); gy = land(gx.reshape(-1), gz.reshape(-1)).reshape(gx.shape); G = np.stack([gx, gy, gz], 2)
earth = grid_mesh(G, out=np.tile([0, 1.0, 0], (gx.size, 1))); earth = facing(earth, None); earth.UV = np.float32(np.stack([gx.reshape(-1), gz.reshape(-1)], 1)); f = earth.P[earth.I]; nn = tk.unit(np.cross(f[:, 1] - f[:, 0], f[:, 2] - f[:, 0])); c_ = f.mean(1)
under = (f[:, :, 1].max(1) < LAKE - 6) & (c_[:, 2] < 345); steep = (np.abs(nn[:, 1]) < 0.72) & ~under; woods = (near_line(c_[:, 0], c_[:, 2], 1080, 1500, 12.0)[0] < 175)


def cut_mesh(m, sel):
    q = mf.Mesh(m.P, m.I[sel], m.N, m.UV); q.C[:] = m.C; return tk.compact(q)


shafts = lambda P: (line_distance(P, 634, 1108, 2.0) < 25.5) & (P[:, 1] < 70) | (line_distance(P, 815, 1066, 3.0) < 56) & (P[:, 1] < -8)  # noqa: E731    where the mine goes in and out
for mat, sel, tint in ((turf, ~steep & ~under & ~woods, "#5cc0a8"), (turf, ~steep & ~under & woods, "#48d890"), (rock, steep, "#6a8ac8")):
    m = cut_mesh(earth, sel)
    if mat is rock:
        m = box_uv(m)
    q = m.P.astype(float); w = np.clip(0.5 + 0.5 * np.sin(q[:, 0] / 83 + 1.3 * np.sin(q[:, 2] / 61)) * np.cos(q[:, 2] / 97 + np.sin(q[:, 0] / 45)), 0, 1)[:, None]; m.C[:, :3] = np.float32((1 - w) * tk.rgb("#a8b0f0") + w * tk.rgb("#ffffff"))
    add(mat, carve(m, shafts, 2), tint, refine=False)
wx, wz = np.meshgrid(np.arange(-700, 700, 140.0), np.arange(-1050, 360, 140.0)); w = np.stack([wx.reshape(-1), wz.reshape(-1)], 1); lake = []
for x, z in w:
    if min(height(x + a, z + b) for a in (0, 70, 140) for b in (0, 70, 140)) < LAKE:
        lake.append(facing(mf.Mesh([(x, LAKE, z), (x + 140, LAKE, z), (x + 140, LAKE, z + 140), (x, LAKE, z + 140)], [(0, 1, 2), (0, 2, 3)], [UPR] * 4, [(x, z), (x + 140, z), (x + 140, z + 140), (x, z + 140)]), (0, 1, 0)))
add(river, mf.concat(lake), "#ffffff", refine=False)

# =============================================================================================== what to catch: gold rings (s, right, up), pedal rows, words
GOLDS = [(226, -18.5, 2.0), (502, 21.0, -5.0), (1168, 8.0, 19.0), (1444, 0.0, -20.0), (2392, -13.0, 8.0), (3122, 0.0, 22.0)]
PEDALS = [135, 700, 1260 + 92, 1727, 2204, 3027, 3622]
MOMENTS = [(300, "hz_crusher", "PAY THE TROLL"), (440, "hz_tonearm", "THE ROUND TABLE IS A RECORD"), (850, "hz_crusher", "DWARF AND BASS"), (1100, "hz_waterfall", "ELF CARE"), (1460, "hz_gust", "FLY WITH THE DRAGONS"), (1890, "hz_reel", "QUIET IN THE LIBRARY"), (2470, "hz_gust", "DO NOT WAKE HIM"), (2720, "hz_train_horn", "GOOD MORNING CASTLE"), (3480, "hz_roller", "DRUM SOLO")]

# =============================================================================================== 1. the troll bridge, the camps on both shores
t.gates = [0, 90, 180, 270, 362, 455, 550, 645, 745, 840, 932, 1030, 1122, 1214, 1306, 1398, 1490, 1585, 1680, 1775, 1870, 1965, 2060, 2155, 2250, 2345, 2440, 2590, 2690, 2785, 2882, 2980, 3075, 3170, 3290, 3385, 3480, 3575, 3670, 3770]
FAR = {}
lamp = lambda p, c="#ffc070", level=1.0, at=16, reach=60: t.lamp(V(p), c, level=level, at=at, reach=reach)  # noqa: E731
BT = 8.5                                                                     # top of the bridge
BZ0, BZ1 = -232.0, 338.0
deck = np.array([(x, BT + 0.4 * math.cos(x / 14 * 1.4), 0) for x in (-14, -5, 5, 14)])
G_ = np.stack([deck + [0, 5.0 * math.sin((z - BZ0) / (BZ1 - BZ0) * 5 * math.pi) ** 2 * 0 + 0, z] for z in np.linspace(BZ0, BZ1, 20)]); m = grid_mesh(G_, out=np.tile([0, 1.0, 0], (80, 1))); m.UV = np.float32(np.stack([m.P[:, 2], m.P[:, 0]], 1)); add(planks, facing(m, None), "#d08a58")
prop(kit.drumtower(25.0, BT - 32, 32.6, "#7a4ae0", 24, lugs=8) + [("ashlar", kit.ring_merlons(23.0, BT + 1.4, 12, 5, 4, 3), "#c0b4f4")], 0, 0, BZ0 - 14)      # the bridge begins at a drum in the lake
for sg in (-1, 1):                                                           # stone sides with arches, a wall to sit on
    edge = [(BZ0, BT + 3.2), (BZ0, -30)]; zs = np.linspace(BZ0, BZ1, 11)
    for a, b in zip(zs[:-1], zs[1:]):
        c, w = (a + b) / 2, (b - a) / 2 - 6.0; edge += [(a + 6.0, -30)] + [(c - w * math.cos(q), -22 + 23.5 * math.sin(q)) for q in np.linspace(0, math.pi, 9)] + [(b - 6.0, -30)]
    edge += [(BZ1, -30), (BZ1, BT + 3.2)]; m = plate(edge[::-1], 0.0); m = moved(m, sg * 14.6, 0, 0, ry=-90 * sg); m = moved(plate([(q[0] * sg, q[1]) for q in edge], 0.0), sg * 14.6, 0, 0, ry=-90 * sg)
    add(ashlar, box_uv(m), "#a8a0d8"); m = m.copy().move(-1.2 * sg, 0, 0); m.flip(); add(ashlar, box_uv(m), "#5a58a0", refine=False); add(ashlar, box_uv(mf.box(1.0, 4.2, BZ1 - BZ0).move(sg * 13.6, BT - 0.4, (BZ0 + BZ1) / 2)), "#a8a0d8"); add(ashlar, box_uv(mf.box(2.2, 1.0, BZ1 - BZ0).move(sg * 14.2, BT + 2.6, (BZ0 + BZ1) / 2)), "#c8b8f0")
    for a, b in zip(zs[:-1], zs[1:]):                                        # the inside of each arch
        c, w = (a + b) / 2, (b - a) / 2 - 6.0; q = np.concatenate([[0.0], np.linspace(0, math.pi, 9), [math.pi]]); y_ = -22 + 23.5 * np.sin(q); y_[[0, -1]] = -30.0; z_ = c - w * np.cos(q)
        G_ = np.stack([np.stack([np.full(11, x_), y_, z_], 1) for x_ in (sg * 14.6, sg * 13.4)]); add(ashlar, box_uv(facing(grid_mesh(G_, out=(V(0, -24, c) - G_ * [0, 1, 1]).reshape(-1, 3)), None)), "#8078b8", refine=False)
piers = np.linspace(BZ0, BZ1, 11)
for i, z in enumerate(piers[1:-1]):
    add(ashlar, box_uv(mf.concat([mf.box(30.6, 10, 11).move(0, -31, z), mf.box(29.0, 26, 9).move(0, -26, z)])), "#7a78b8", refine=False)
    for sg in (-1, 1):                                                       # posts: carved heads look at the pilot, lanterns hang from chains between them
        if i % 2 == 0 and (z < 40 or sg < 0) and i < 7:
            prop(kit.prow(40.0, (TEAL, RED, LILAC)[i // 2 % 3]), sg * 17.6, BT - 9, z, yaw=0, k=1.0, vis=900); lamp((sg * 17, BT + 16, z - 10), "#ffc070", 1.1, 12, 50)
for sg in (-1, 1):
    for i in range(0, 8, 2):
        if sg > 0 and i > 2:
            continue
        a, b = V(sg * 17.2, BT + 22, piers[1 + i]), V(sg * 17.2, BT + 22, piers[3 + i]); C = sag(a, b, 13.0, 10); add(flat, path_bar(C, 0.42, 4), "#6a70a0", refine=False, vis=800)
        for j in (3, 5, 7):
            prop(kit.lantern(1.9, ("#ffc860", "#ff9a4a", "#ffc860")[j % 3]), *C[j], vis=700)
        lamp(C[5] - V(sg * 3, 4, 0), "#ffb860", 1.0, 11, 45)
# the pylon in the middle of the lake is a guitar neck: the line goes round it on the right; its strings carry the bridge
NZ = 212.0
prop(kit.headstock(1.0, RED, frets=13, neck=118.0, w=17.0), 0, BT - 26, NZ, yaw=0)
add(ashlar, box_uv(mf.concat([mf.box(40, 30, 26).move(0, -16, NZ), mf.box(46, 14, 32).move(0, -30, NZ)])), "#8a84c8")
top = V(0, BT - 26 + 118 + 20, NZ)
for i in range(6):                                                           # six strings each way, from the nut to the bridge: south to both edges, north to the left one only (the line is on the right)
    sg = 1 if i % 2 else -1; a = V((i - 2.5) * 2.2, top[1] - 4 * i + 6, NZ); add(glow, struts([a, a], [V(sg * 27.0, BT + 1, NZ - 172 - 17 * i), V(-24.0 - 2 * i, BT + 1, NZ + 60 + 9 * i)], 0.30, 4), ("#ffe0a0", "#7af0e0")[i % 2], refine=False)
    for q in ((sg * 21.0, NZ - 172 - 17 * i), (-20.0 - i, NZ + 60 + 9 * i)):
        add(ashlar, box_uv(mf.box(abs(q[0]) - 4, 4, 5).move(math.copysign(abs(q[0]) / 2 + 6, q[0]), BT - 1.6, q[1])), "#8a84c8", refine=False)
lamp((0, 60, NZ - 34), "#ffd0a0", 1.1, 34, 110); lamp((10, 100, NZ - 30), "#ff9ad0", 1.0, 30, 90)

# ---- shores: tents, campfires, cats with catapults that have run out of stones
rng = np.random.default_rng(5)
TC_ = (RED, TEAL, "#e8a030", LILAC, "#ff86b8")
for i, (x, z, r) in enumerate([(-196, 20, 17), (-232, 66, 22), (-190, 128, 15), (-240, 150, 20), (-200, 214, 18), (-262, 236, 24), (-206, 288, 16), (-250, 310, 20), (150, 60, 17), (182, 112, 22), (146, 168, 16), (206, 190, 20), (164, 236, 18), (214, 262, 22)]):
    prop(kit.tent(r, r * 1.55, TC_[i % 5], flag=TC_[(i + 2) % 5]), x, height(x, z) - 0.6, z, yaw=rng.uniform(0, 45), vis=900); lamp((x + (22 if x < 0 else -22), height(x, z) + 9, z - 8), "#ff9a4a", 1.0, 16, 60)
    if i % 2 == 0:
        prop(kit.fire(12.0), x + (24 if x < 0 else -24), height(x, z), z - 8, vis=700)
CATS = [(-178.0, 92.0, 60.0), (132.0, 130.0, -70.0), (138.0, 282.0, -110.0)]
for i, (x, z, yaw) in enumerate(CATS):
    prop(actor("catapult", 540, "tell_lob", 0.6, 15.0, without=("arm",), lit=kit.MOONLIT, care={"chead": 3}), x, height(x, z) - 0.4, z, yaw=yaw + 180, vis=900)
    rows = [place(actor("catapult", 260, "tell_lob", 0.9, 15.0, only=("arm",), lit=kit.MOONLIT), x, height(x, z) - 0.4, z, yaw + 180), place(actor("catapult", 260, "do_lob", 0.35, 15.0, only=("arm",), lit=kit.MOONLIT), x, height(x, z) - 0.4, z, yaw + 180)]
    for r_, w in zip(rows, ((1.0, 0.0), (0.0, 1.0))):                      # wound up for seven beats, thrown on one
        t.mover(group(r_, "hold", window=(0.0, 1.0) if w[0] == 0.0 else (1.0, 8.0), period=8, phase=-2.0 * i))
    a = V(x, height(x, z) + 24, z); f = V(math.sin(math.radians(yaw)), 0, math.cos(math.radians(yaw))); far_ = 300.0; u = np.linspace(0, 1, 17); arc = a[None] + f[None] * (far_ * u)[:, None] + V(0, 1, 0)[None] * (90 * 4 * u * (1 - u) * 0.8 - 30 * u)[:, None]; back = arc[-1][None] * (1 - u[1:-1, None]) + a[None] * u[1:-1, None] + V(0, -90, 0)[None] * np.sin(u[1:-1, None] * math.pi)
    P_ = np.concatenate([arc, back]); way = np.linalg.norm(np.roll(P_, -1, 0) - P_, axis=1).sum(); d1 = way / 16.0
    for j in range(1):                                                      # a sofa leaves on the beat and comes down in the other camp
        p = t.part(live(kit.sofa((RED, TEAL, LILAC, "#e8a030")[i], 1.9)), "path", path=P_, d1=d1, phase=-2.0 * i + 8.0 * j, rot=(20, 0, 0)); t.mover(p); RANGE[id(p)] = 700.0

# ---- the toll: a troll the size of a tower, a barrier that comes down on the beat
TS = 316.0
tp = t.off(TS, 52.0, 0); TK_ = 27.0; TY = height(tp[0] + 20, tp[2]) if False else -34.0
add(rock, box_uv(kit.heap(46, 26, 3)[0][1]).move(tp[0] + 14, -40.0, tp[2] + 8), "#6a80c0", refine=False)
trow = lambda u, n, **k: place(actor("tolltroll", n, "toll", u, TK_, lit=kit.MOONLIT, **k), tp[0] + 14, -16.0, tp[2] + 10, heading(TS) + 34)  # noqa: E731
for r in trow(0.5, 3400, without=("boom", "armR"), care={"head": 3.0, "handL": 1.5}):
    add(KEY[r[0]], r[1], refine=False, bake=False)
for k_, (u_, w) in enumerate(((0.25, (1.5, 4.0)), (0.5, (0.0, 1.5)))):
    t.mover(group(trow(u_, 1100, only=("armR",), without=("boom",)), "hold", window=w, period=4))
bp = t.off(TS, 19.5, 0)
prop([("ashlar", kit.block(9, 46, 9), "#b8a8f0"), ("ashlar", kit.block(12, 5, 12, y=46), "#e0c8ff"), ("tin", kit.drum(6.0, 51, 60, n=14), RED), ("flat", mf.lathe([(6.4, 50.4), (6.6, 51.4), (6.2, 52)], 14), GOLD), ("flat", mf.lathe([(6.2, 59.4), (6.6, 60), (0.1, 62)], 14), GOLD)], bp[0], bp[1] - 57 + 1, bp[2] + 6, yaw=heading(TS))
bar = [("flat", mf.concat([mf.cylinder(1.7, 4.1, 8, False).rotate(0, 0, 90).move(-3.2 - 8.2 * i, 0, 0) for i in range(5)]), RED), ("flat", mf.concat([mf.cylinder(1.7, 4.1, 8, False).rotate(0, 0, 90).move(-7.3 - 8.2 * i, 0, 0) for i in range(5)]), BONE), ("flat", egg(2.6, 2.6, 2.6, 8, 6).move(-44, 0, 0), GOLD), ("tin", kit.block(12, 9, 7, 6, -4.5), RED), ("glow", octa([(-7.0 - 8.2 * i, 2.2, 0) for i in range(5)], 0.9), "#ffd070")] + [("flat", path_bar([(-14, 0, 0), (-14, -9, 0)], 0.3, 4), GOLD)] + place(kit.lantern(1.5, "#ff6a5a"), -26, -1.5, 0) + place(kit.lantern(1.5, "#ffc860"), -14, -1.5, 0)
t.hazard("TOLL BARRIER", TS, t.part(live(bar), "strike", TS, 19.5, 0.5, level=True, axis=(0, 0, 1), a0=-58.0, a1=0.0, period=4, shapes=[tk.capsule((-3, 0, 0), (-43, 0, 0), 1.8)]), sound="hz_crusher", reach=3, cue="hz_crusher", cue_beat=1.0)

# =============================================================================================== 2. the gate: a helmet that opens its visor on the beat
GO = V(0.0, 0.0, 400.0); GR = 55.0; GY = 38.0                                # middle of the helmet; its face looks south; the line goes in through the mouth


def helm_at(a, y, out=0.0):
    """A point of the helmet: a = degrees from the face (south), y = height."""
    q = np.radians(a); r = GR * np.interp(y, [-12, 40, 78, 100, 114, 121], [0.96, 1.0, 1.02, 0.86, 0.5, 0.02]) + out; k = 1 + 0.13 * np.exp(-(np.asarray(a) / 26.0) ** 2) * np.interp(y, [60, 112], [1, 0]); return np.stack([GO[0] + np.sin(q) * r, np.broadcast_to(y, np.shape(r * q)), GO[2] - np.cos(q) * r * k * 1.02], -1)


az_, hy_ = np.linspace(-150, 150, 31), np.array([-12, 8, 22, 40, 56, 70, 78, 88, 100, 108, 114, 118, 121.0]); A_, Y_ = np.meshgrid(az_, hy_); H_ = helm_at(A_, Y_); hm = grid_mesh(H_, out=(H_ - (GO + V(0, 40, 0))).reshape(-1, 3)); hm = box_uv(facing(hm, None))
mouth = lambda P: (np.hypot(P[:, 0] / 1.0, P[:, 1] - GY) < 20.5) & (P[:, 2] < GO[2])  # noqa: E731
slit = lambda P: (np.abs(P[:, 1] - (83.5 + np.abs(P[:, 0]) * 0.10)) < 4.6) & (np.abs(P[:, 0]) > 5.5) & (np.abs(P[:, 0]) < 40) & (P[:, 2] < GO[2])  # noqa: E731
in_hall = lambda P: np.hypot(P[:, 0] - HC[0], P[:, 2] - HC[2]) < 98.5  # noqa: E731
add(tin, carve(hm, lambda P: mouth(P) | slit(P) | in_hall(P), 4), "#7f92d8", refine=True)
back_ = helm_at(A_[4:10], Y_[4:10], -0.5); bk_ = carve(facing(grid_mesh(back_, out=(back_ - GO - V(0, 40, 0)).reshape(-1, 3)), None), lambda P: mouth(P) | slit(P) | in_hall(P), 3); bk_.flip(); add(flat, bk_, "#120a24", refine=False)  # nobody sees the steel from within
inner = helm_at(A_[4:11], Y_[4:11], -3.4); add(flat, carve(facing(grid_mesh(inner, out=(inner - GO - V(0, 40, 0)).reshape(-1, 3)), None), lambda P: mouth(P) | in_hall(P), 3), "#120a24", refine=False)
for sg in (-1, 1):                                                           # what looks out of it: two eyes that follow the beat
    e = [("glow", egg(6.2, 3.4, 2.0, 10, 6), "#ffb23a"), ("glow", egg(2.4, 3.2, 1.2, 8, 5).move(0, 0, -1.8), "#fff4c0")]; c = helm_at(sg * 22.0, 85.5, -4.5); t.mover(t.part(live(e), "swing", pivot=c, rot=(0, -sg * 22, 0), world=True, axis=(0, 1, 0), a1=0.0, period=8, window=(0.0, 7.4)))
    bw = [helm_at(a, 91.5 + 0.02 * abs(a) ** 1.6 * 0.9, 2.0) for a in np.linspace(sg * 4, sg * 52, 8)]; add(flat, pipe_along(bw, [1.2, 2.6, 3.0, 3.0, 2.8, 2.4, 1.8, 0.9], 7), GOLD, refine=False)
    add(tin, pipe_along([p for p in (helm_at(sg * a, 76.0, 1.0) for a in np.linspace(0, 150, 16)) if np.hypot(p[0] - HC[0], p[2] - HC[2]) > 96], 2.0, 6), "#ffcf5a", refine=False)
    hp = [helm_at(sg * 84, 92, -4), helm_at(sg * 86, 96, 16), V(sg * 88, 108, 396), V(sg * 104, 132, 388), V(sg * 104, 162, 376), V(sg * 90, 188, 366)]; prop(kit.horn_pipe(hp, 10.5, 0.8, 12, "#f0d8b0", 6), refine=False)
    prop([("flat", mf.torus(12.0, 2.4, 18, 6), GOLD), ("flat", egg(9, 9, 5, 14, 7), "#c89020")], *helm_at(sg * 84, 92, -1), roll=90)
    for j, (y, n) in enumerate(((66, 4), (60, 4), (54, 3), (30, 3), (24, 4))):   # breathing holes in rows, as on a stove
        for i in range(n):
            q = helm_at(sg * (31 + 7.0 * i + (3.5 if j % 2 else 0)), y, 0.35); add(flat, moved(facing(mf.disc(1.9, 8).rotate(-90, 0, 0), None), *q, ry=-sg * (31 + 7 * i)), INK, refine=False, soft=True)
add(tin, pipe_along([helm_at(0, y, 1.2) for y in (60, 66, 72, 80, 90, 100, 108, 114, 118)], [1.5, 2.8, 3.0, 3.0, 3.0, 3.0, 2.8, 2.4, 1.4], 7), "#ffcf5a", refine=False)
add(tin, moved(tk.ring_pipe(22.6, 2.7, 30, 7), 0, GY, 338.6), "#ffcf5a", refine=False); add(flat, octa([(24.6 * math.cos(q), GY + 24.6 * math.sin(q), 336.4) for q in np.arange(16) * TAU / 16], 1.5), "#fff0cf", refine=False)
plume = np.array([[0, 120 + 16 * math.sin(u * math.pi) + 8 * (1 - u), 366 + 92 * u - 14 * math.sin(u * 9) * 0.2] for u in np.linspace(0, 1, 13)]); cr = [("leaves", facing(both(upright(plume[i] - V(0, 14, 0), plume[i + 1] - V(0, 14, 0), 1, "paint"), 0.1), None), RED) for i in ()]
for i in range(12):                                                          # the crest: a comb of loudspeaker cloth and bristles
    a, b = plume[i], plume[i + 1]; add(flat, struts([a - V(0, 20, 0)], [a + V(0, 14 + 3 * math.sin(i * 1.7), 9)], 3.4, 5), (RED, "#ff6a5a")[i % 2], refine=False)
add(flat, mf.lathe([(5, 116), (7, 120), (3, 126)], 10).move(0, 0, 384), GOLD, refine=False)

# the throat: a short tunnel of iron ribs, warm light at its end
sleeve(tin, 343, 423, 19.8, "#8a5a86", 11, 20); t.wall(343, 421, r=18.6)
for s in (349, 365, 381, 397):
    put(flat, tk.ring_pipe(19.2, 0.9, 26, 5), s, tint=GOLD, level=False, refine=False, vis=500); lamp(t.off(s, 0, 9), "#ffb060", 1.05, 11, 34)
PS = 388.0
bars = [("flat", mf.concat([struts([(x, -1.6 + 2.4 * abs(i % 2), 0)], [(x, 21, 0)], 0.85, 5) for i, x in enumerate(np.linspace(-15, 15, 9))]), "#3a4470"), ("flat", mf.concat([mf.cone(1.7, 4.6, 6, False).rotate(180, 0, 0).move(x, 1.0 + 2.4 * abs(i % 2), 0) for i, x in enumerate(np.linspace(-15, 15, 9))]), GOLD), ("flat", mf.concat([cbox(33, 1.2, 1.7).move(0, y, 0) for y in (4.6, 10.0, 15.4)]), "#56629a"), ("glow", octa([(x, y, -1.2) for x in np.linspace(-15, 15, 9)[::2] for y in (4, 9.4, 14.8)], 0.75), "#ffb050")]
t.hazard("PORTCULLIS", PS, t.part(live(bars), "shoot", PS, 0, 0, d0=17.5, d1=0.0, slide=(0, 1, 0), period=4, shapes=[tk.box((0, 9.0, 0), (17.5, 11.0, 0.9))]), sound="hz_crusher", reach=2, cue="hz_crusher", cue_beat=0.4)
br = [("planks", box_uv(mf.box(30, 2.2, 34).move(0, -2.2, -17)), "#c86a58"), ("flat", mf.concat([cbox(31, 1.0, 2.0).move(0, 0.6, -z) for z in (3, 12, 21, 31)]), GOLD), ("flat", octa([(sg * 13, 0.8, -z) for sg in (-1, 1) for z in (7, 16, 26)], 1.0), BONE)]
t.mover(t.part(live(br), "strike", pivot=(0, 15.0, 340.0), world=True, axis=(1, 0, 0), a0=9.0, a1=0.0, period=4))

# =============================================================================================== 3. the great hall: a drum from outside, a record player inside
HT = 104.0
hall_out = shell([99, 100, 100, 100, 99], [-14, 8, 24, 56, 118], n=44)
ENTRY, EXIT = V(0.0, 38.6, 385.0), V(130.0, 39.8, 515.0)
door = lambda P: (np.hypot(P[:, 0], P[:, 1] - 38.4) < 22.6) & (P[:, 2] < 432) | (np.hypot(P[:, 2] - 515.0, P[:, 1] - 39.4) < 22.6) & (P[:, 0] > 90)  # noqa: E731
cH = lambda m: m.move(*HC)                                                   # noqa: E731
add(tin, carve(cH(hall_out), lambda P: door(P) | (line_distance(P, 600, 700) < 23.0), 4), "#c23a5a")
for y in (4, 112):
    add(tin, cH(mf.lathe([(99, y - 6), (105, y - 5), (105, y + 5), (99, y + 6)], 44)), "#ffcf5a", refine=False)
for i in range(16):
    a = 22.5 * i + 11
    if line_distance([HC + V(101 * math.sin(math.radians(a)), 38, 101 * math.cos(math.radians(a)))], 340, 680)[0] < 34:
        continue
    add(flat, cH(moved(mf.concat([cbox(5, 20, 6).move(0, 78, 101), cbox(5, 20, 6).move(0, 26, 101), cbox(1.6, 100, 1.6).move(0, 58, 104.5)]), ry=a)), GOLD, refine=False)
skin_ = mf.lathe([(100, 114), (70, 117), (30, 118), (0.05, 118)], 40); skin_.UV = np.float32(skin_.P[:, [0, 2]]); add(flat, cH(skin_), "#ffeccc")
for i in range(2):                                                           # two sticks the length of a street play it: heard and seen all over the castle
    L_ = 112.0; st = place(kit.stick(L_, 4.6, "#ffb45a"), 0, 0, 0, pitch=90)
    t.mover(t.part(live(st), "strike", pivot=HC + V((-54, 60)[i], 136, -96 + 26 * i), rot=(0, (22, -26)[i], 0), world=True, axis=(1, 0, 0), a0=-24.0, a1=7.6, period=4, phase=2.0 * i))
# inside
add(ashlar, carve(cH(box_uv(shell([HR] * 4, [HF, 24, 56, HT], n=40, inside=True), 1.0)), lambda P: (np.hypot(P[:, 0], P[:, 1] - 38.4) < 21.4) & (P[:, 2] < 432) | (np.hypot(P[:, 2] - 515.0, P[:, 1] - 39.4) < 21.6) & (P[:, 0] > 90), 4), "#80609a", refine=True)
fl = mf.disc(HR, 40); fl = cH(fl.move(0, HF, 0)); fl.UV = np.float32(fl.P[:, [0, 2]]); add(planks, fl, "#b0605a")
ce = facing(mf.lathe([(HR, HT - 2), (60, HT + 6), (0.05, HT + 9)], 36), (0, -1, 0)); ce.UV = np.float32(ce.P[:, [0, 2]]); add(planks, cH(ce), "#7a4668")
for i in range(8):
    a = 45 * i; add(planks, cH(moved(mf.box(5.0, 6.0, 2 * HR).move(0, HT - 12 + (i % 4) * 0.05, 0), ry=a / 2 + 11)) if i < 8 else None, "#8a4a4a", refine=False, vis=600) if i % 2 == 0 else None
cols_ = [a for a in np.arange(12) * 30.0 + 15 if min(abs((a - q + 180) % 360 - 180) for q in (225, 45)) > 14]
for i, a in enumerate(cols_):
    p = HC + V(math.sin(math.radians(a)), 0, math.cos(math.radians(a))) * (HR - 3.0); prop([("ashlar", kit.drum(3.6, HF, HT, n=10), "#ffc890"), ("flat", mf.lathe([(5.8, HF), (5.4, HF + 5), (3.7, HF + 8)], 10), GOLD), ("flat", mf.lathe([(3.7, HT - 18), (6.4, HT - 8), (6.4, HT - 5)], 10), GOLD)], p[0], 0, p[2], vis=600)
WIN = {105: "rose", 285: "rose", 330: "lancet0", 0: "lancet1", 75: "lancet2", 135: "lancet0", 165: "lancet1", 195: "lancet2", 255: "lancet0", 300: "lancet1"}
for a, w in WIN.items():
    d = V(math.sin(math.radians(a)), 0, math.cos(math.radians(a))); big = w == "rose"; p = HC + d * (HR - 0.8); q = pic(w, 44, 44) if big else pic(w, 15, 45); add(neon, moved(q, p[0], 62 if big else 58, p[2], ry=a), 1.0, vis=700)
    add(flat, moved(tk.ring_pipe(22.4, 1.2, 28, 5) if big else plate([(-9, -24), (9, -24), (9, 16), (0, 27), (-9, 16)], 0.6), p[0], 62 if big else 58, p[2], ry=a), GOLD, refine=False, vis=600); lamp(HC + d * (HR - 24) + V(0, 58, 0), ("#ffb0d8", "#9ae0ff")[big], 0.9, 24, 80)
    if not big:
        add(pics, moved(pic("banner%d" % (int(a) // 30 % 4), 13, 26), *(HC + V(math.sin(math.radians(a + 15)), 0, math.cos(math.radians(a + 15))) * (HR - 8.0) + V(0, 60, 0)), ry=a + 15), 1.0, vis=600, bake=False)
for i in range(6):
    a = math.radians(60 * i + 15); lamp(HC + V(74 * math.sin(a), 30, 74 * math.cos(a)), "#ffa850", 1.25, 26, 90)
lamp(HC + V(0, 90, 0), "#ffd090", 1.4, 44, 150)
# the round table: a record that turns under a lance
TY_ = 19.0; prop([("planks", mf.lathe([(16, HF), (13, HF + 4), (12, TY_ - 2.4)], 16), "#8a3a5a"), ("tin", mf.lathe([(41, TY_ - 3.0), (43, TY_ - 1.6), (43, TY_ - 0.3), (40, TY_)], 40), "#ffcf5a")], *HC)
gr = [mf.lathe([(r0, 0.0), (r1, 0.0)][::-1], 40) for r0, r1 in ((40.5, 31), (29.8, 22), (20.8, 14.2))]; gr = [facing(g, (0, 1, 0)) for g in gr]
rec = [("flat", mf.concat([g.copy().move(0, 0.25, 0) for g in gr]), "#2c1c4a"), ("flat", facing(mf.lathe([(40.5, 0.0), (0.05, 0.0)], 40), (0, 1, 0)), "#5a4490"), ("glow", mf.concat([facing(plate([(r * math.sin(q0 + 0.012 * j * 9), r * math.cos(q0 + 0.012 * j * 9)) for r, j in ((14.6, 0), (14.6, 1), (40, 1.7), (40, 0.2))]), None).rotate(90, 0, 0).move(0, 0.55, 0) for q0 in (0.0, math.pi)]), "#8a6ae0"), ("pics", moved(pic("shield1", 27, 27), 0, 0.7, 0, rx=90), 1.25), ("flat", mf.lathe([(1.6, 0.4), (1.6, 3.4), (0.05, 4.4)], 10), GOLD)]
for q in rec:
    q[1].N[:] = np.where(np.abs(q[1].N[:, 1:2]) > 0.5, np.abs(q[1].N), q[1].N)
for i in range(6):                                                           # mugs and drum sticks ride round on it
    a = TAU * i / 6; rec += place([("flat", mf.lathe([(2.0, 0), (2.2, 4.4), (1.8, 4.4)], 10), (GOLD, TEAL, RED)[i % 3]), ("flat", mf.disc(1.9, 10).move(0, 4.3, 0), BONE), ("flat", moved(mf.torus(1.4, 0.36, 10, 4), 2.6, 2.2, 0, rx=0), GOLD)], 35 * math.sin(a), 0.5, 35 * math.cos(a), yaw=60 * i, k=1.35)
t.mover(t.part(live(rec), "spin", pivot=HC + V(0, TY_ + 0.1, 0), world=True, axis=(0, 1, 0), a1=15.0))
# knights on the far side of it bang their heads: body still, head on the beat
KN = [(88, "knight_a"), (115, "knight_c"), (142, "knight_d"), (169, "knight_a"), (196, "knight_c")]
for i, (a, n) in enumerate(KN):
    d = V(math.sin(math.radians(a)), 0, math.cos(math.radians(a))); R_ = 57.0; p = HC + d * R_; K_ = 15.0; yaw = a; J = actor.__globals__["Actor"].get(n); hd = J.joint("head", "taunt", 0.5)
    prop([("planks", kit.block(17, 9, 13), "#a84a5a"), ("planks", kit.block(17, 34, 3, z=6), "#c85a5a"), ("flat", mf.concat([egg(2.2, 2.2, 2.2, 8, 5).move(sg * 7.6, 35.5, 6) for sg in (-1, 1)]), GOLD)], p[0], HF, p[2], yaw=yaw, vis=600)
    prop(actor(n, 470, "sit", 0.5, K_, without=("head",), lit=kit.TORCH), p[0], HF + 1.0, p[2], yaw=yaw, bake=False, vis=600)
    hs = J.joint("head", "sit", 0.5); hp = place([("flat", mf.octa if False else octa([(0, 0, 0)], 0.01), GOLD)], 0, 0, 0); M_ = tk.rot_euler(0, yaw, 0)[:3, :3]; piv = V(p[0], HF + 1.0, p[2]) + M_ @ (V(-hs[0], hs[1], -hs[2]) * K_)
    head = actor(n, 400, "sit", 0.5, K_, only=("head",), about=hs, lit=kit.TORCH); t.mover(t.part(live(head), "strike", pivot=piv, rot=(0, yaw, 0), world=True, axis=(1, 0, 0), a0=16.0, a1=-34.0, period=2 if False else 4, phase=float(i % 2) * 2))
# the lance: pivot on a drum by the wall, needle on the record; it lifts and drops with the beat
AS = 591.0
q0 = t.off(AS, -21.0, 0); q1 = HC + tk.unit((q0 - HC) * [1, 0, 1]) * 33.0; q1[1] = TY_ + 1.4; piv = V(q0[0], 45.0, q0[2]); f = q1 - piv; flat_ = math.hypot(f[0], f[2]); down = math.degrees(math.atan2(-f[1], flat_)); yawA = math.degrees(math.atan2(f[0], f[2])); LA = math.hypot(flat_, f[1])
lance = [("flat", mf.concat([pipe_along(np.array([(0, 0, a), (0, 0, b)]), [r0, r1], 9) for a, b, r0, r1 in ((0 + 10 * i, 10 + 10 * i, 1.75 - 0.13 * i, 1.75 - 0.13 * (i + 1)) for i in range(0, int(LA // 10), 2))]), RED), ("flat", mf.concat([pipe_along(np.array([(0, 0, a), (0, 0, min(b, LA - 4))]), [r0, r1], 9) for a, b, r0, r1 in ((10 + 10 * i, 20 + 10 * i, 1.62 - 0.13 * i, 1.62 - 0.13 * (i + 1)) for i in range(0, int(LA // 10), 2))]), BONE), ("tin", both(facing(moved(mf.lathe([(1.8, 0), (5.6, -5.5), (6.4, -6.4)], 14), rx=90), None), 0.3).move(0, 0, 13), "#ffcf5a"), ("tin", kit.block(7, 6, 10, 0, -5, LA - 7), "#8aa0e0"), ("glow", octa([(0, -4.6, LA - 3)], 1.3), "#ffe07a"), ("pics", moved(pic("banner0", 9, 15, 0, -8), 0, 0, 0, ry=90).move(0.0, -0.8, 24), 1.0)]
prop([("tin", kit.drum(7.0, HF, 41, n=16), "#8a3ad0"), ("flat", mf.lathe([(7.3, 38), (8.0, 41), (0.1, 41.2)], 16), GOLD), ("tin", kit.drum(3.0, 41, 46, n=10), "#ffcf5a"), ("flat", mf.lathe([(7.3, HF), (8.2, HF + 3), (7.0, HF + 4)], 16), GOLD)], piv[0], 0, piv[2], vis=700)
t.hazard("TONE ARM", AS, t.part(live(lance), "strike", pivot=piv, rot=(0, yawA, 0), world=True, axis=(1, 0, 0), a0=-13.0, a1=down, period=4, shapes=[tk.capsule((0, 0, 3), (0, 0, LA - 3), 1.9)]), sound="hz_tonearm", reach=5, cue="hz_tonearm", cue_beat=1.0)
t.wall(422, 602, x0=-24.0, x1=30.0, y0=-19.0, y1=50.0)
for s_ in (402.5, 414.5, 601.0):                                       # frames round the doors, a sleeve through the wall
    put(tin, tk.ring_pipe(22.4, 3.0, 30, 7), s_ if s_ != 414.5 else 422.0, tint="#ffcf5a", level=False, refine=False, vis=700)
sleeve(tin, 600, 660, 21.0, "#8a5a86", 12); t.wall(602.5, 656, r=19.4)
def collar(s, r0, r1):
    """A flat ring round the line, seen by who comes along it."""
    q_ = np.linspace(0, 2 * math.pi, 25); G_ = np.stack([t.off(np.full(25, s), r_ * np.cos(q_), r_ * np.sin(q_)) for r_ in (r0, r1)]); return facing(grid_mesh(G_), t.at(s - 6.0) - t.at(s))


for s_ in np.arange(610.0, 680.0, 1.0):                                       # a collar behind the wall closes the crack beside the sleeve
    G_ = collar(s_, 21.2, 31.0).P
    if np.hypot(G_[:, 0] - HC[0], G_[:, 2] - HC[2]).min() > HR + 1.0:
        print("  collar of the hall at s %.0f" % s_); add(flat, collar(s_, 21.2, 31.0), "#2a1838", refine=False); break
for s_ in (622.0, 646.0 + 14):
    put(flat, tk.ring_pipe(20.2, 0.9, 26, 5), s_, tint=GOLD, level=False, refine=False, vis=500); lamp(t.off(s_ - 10, 0, 9), "#ffb060", 1.05, 11, 34)

# =============================================================================================== 4. down the mine: a shaft in timber, a cavern where the anvils keep time, molten gold
def hollow(s0, s1, prof, step=12.0, n=16, rough=0.10, seed=1.0, col="#7a5a90", mat=None, refine=True):
    """A cave along the line: prof(s) -> half width, height above, depth below; walls uneven."""
    q = np.arange(n) * TAU / n

    def sec(s):
        w, u, d = prof(s); c, e = np.cos(q), np.sin(q); r = 1 + rough * (np.sin(s / 17.0 + 3 * q + seed) + 0.7 * np.sin(s / 9.0 - 2 * q + 2 * seed)); return np.stack([np.sign(c) * np.abs(c) ** 0.85 * w * r, np.where(e > 0, u, d) * np.sign(e) * np.abs(e) ** 0.85 * r], 1)
    m = t.loft(s0, s1, sec, step=step, inside=True, crease=20.0); add(mat or rock, box_uv(m), col, refine=refine); return sec


MINE_P = lambda s: (np.interp(s, [634, 660, 800, 836, 880, 1000, 1040, 1068], [21.5, 23, 23, 38, 44, 44, 34, 22]), np.interp(s, [634, 660, 800, 850, 1000, 1068], [21.5, 23, 23, 33, 34, 22]), np.interp(s, [634, 660, 800, 850, 1010, 1068], [21.5, 22, 22, 27, 27, 22]))  # noqa: E731
hollow(654, 822, MINE_P, step=15, n=14, rough=0.045, seed=0.4, col="#6a4a78"); hollow(822, 1068, MINE_P, step=12, n=18, rough=0.055, seed=2.0, col="#7c5684")
t.wall(656.5, 815, r=19.4); t.wall(815, 1040, x0=-24.0, x1=24.0, y0=-19.0, y1=24.0); t.wall(1040, 1070, r=19.4)
timber = lambda w, u, d: [(-w, -d), (-w * 0.93, u * 0.55), (-w * 0.55, u), (w * 0.55, u), (w * 0.93, u * 0.55), (w, -d)]  # noqa: E731
for i, s in enumerate(range(662, 816, 22)):                                  # frames of the shaft: beams, ropes, a lamp at every one
    P = np.array([(x, y, 0) for x, y in timber(19.4, 18.8, 17.5)]); put(planks, logs(P[:-1], P[1:], 1.35), s, tint=("#c8804a", "#b06a4a")[i % 2], level=False, refine=False, vis=500)
    for sg in (-1, 1):
        for r in kit.lantern(2.2, ("#ffb040", "#ff8a3a")[i % 2]):
            put(KEY[r[0]], r[1], s, sg * 16.6, 13.6, tint=r[2], vis=450)
    lamp(t.off(s, (-1) ** i * 9, 9), "#ff9a48", 1.7, 12, 44)
for sg in (-1, 1):                                                           # two rows of loudspeakers let into the rock, they glow in the bass
    for s in (700, 744, 788):
        c = t.off(s, sg * 20.8, 0); put(flat, moved(tk.ring_pipe(8.6, 1.3, 20, 5), ry=90), s, sg * 21.4, -1, tint=GOLD, level=False, refine=False, vis=450)
        t.mover(t.part([(neon, moved(kit.dish("cone", 8.2), ry=90 * sg), None)], "pump", s, sg * 21.6, -1.0, slide=(1, 0, 0), d0=0, d1=-1.5 * sg, period=4, phase=2.0 * (sg > 0)))
for i, s in enumerate(np.arange(846, 1040, 24.0)):                            # the cavern: props of wood, chains with lamps
    w, u, d = MINE_P(s); P = np.array([(x, y, 0) for x, y in timber(w * 0.90, u * 0.86, d * 0.95)]); put(planks, logs(P[:-1], P[1:], 1.8), s, tint=("#c8804a", "#a8644a")[i % 2], level=True, refine=False, vis=520)
    sg = (-1) ** i
    for r in kit.lantern(3.2, "#ffb040"):
        put(KEY[r[0]], r[1], s, sg * 13, u * 0.86 - 1, tint=r[2], vis=450)
    lamp(t.off(s, sg * 14, 14), "#ffa050", 1.3, 14, 52); lamp(t.off(s + 8, -sg * 22, -12), ("#ff6a4a", "#5ae0c0")[i % 2], 0.9, 11, 40)
g_ = np.random.default_rng(3)
for i in range(16):                                                          # crystals that hold a tone: teal and pink against the ember light
    s = 838 + 12.2 * i; sg = (-1) ** i; w, u, d = MINE_P(s); c = t.off(s, sg * w * 0.90, -d * 0.35 + 9 * math.sin(i * 1.9)); rows = []
    m = kit.crystal([g_.uniform(-3.5, 3.5, 3) for _ in range(4)], [(g_.uniform(-38, 38), 0, sg * 90 + g_.uniform(-40, 40)) for _ in range(4)], g_.uniform(4.5, 10, 4), 1.7); add(glow, light(m.move(*c), (("#1a8a90", "#8affe0"), ("#a02a90", "#ff9ad0"), ("#4a4ad0", "#a8c8ff"))[i % 3] + ((0.4, 0.7, -0.5), 0.5)), None, refine=False, vis=520)
# the river of gold along the floor, black edges, islands
FL_ = lambda s: -MINE_P(s)[2] * 0.80                                         # noqa: E731
mg = t.loft(836, 1052, lambda s: [(MINE_P(s)[0] * 0.45 * (1 + 0.2 * math.sin(s / 13)) + 6 * math.sin(s / 21), FL_(s)), (-MINE_P(s)[0] * 0.45 * (1 + 0.2 * math.sin(s / 11 + 1)) + 6 * math.sin(s / 21), FL_(s))], step=9, closed=False); mg = facing(mg, (0, 1, 0)); add(glow, mg, "#ff9a1e", refine=False)
for sh, c in ((0.55, "#ffd84a"), (0.22, "#fff2a0")):
    m = t.loft(840, 1048, lambda s, k=sh: [(MINE_P(s)[0] * 0.42 * k * (1 + 0.3 * math.sin(s / 7)) + 6 * math.sin(s / 21) + 3 * math.sin(s / 9), FL_(s) + 0.5 * (1 - k) + 0.3), (-MINE_P(s)[0] * 0.42 * k * (1 + 0.3 * math.sin(s / 6 + 1)) + 6 * math.sin(s / 21) + 3 * math.sin(s / 9), FL_(s) + 0.5 * (1 - k) + 0.3)], step=9, closed=False); add(glow, facing(m, (0, 1, 0)), c, refine=False)
for s, sg in ((862, 1), (912, -1), (962, 1), (1012, -1)):
    p = t.off(s, sg * 30, 0); prop(kit.heap(13, 12, s), p[0], p[1] - MINE_P(s)[2] * 0.86, p[2], vis=520)

# the smithy: two hammers with faces, one on every other beat, each covers half of the way
AN, HAMMERS = 884.0, []
for sg in (-1, 1):
    s = AN + sg * 9; c = t.off(s, sg * 6.5, -22.0); L_ = 27.0
    prop([("tin", kit.block(12, 4.5, 9, y=5.4), "#6a78b0"), ("tin", kit.block(6, 5, 6, y=0.8), "#4a5688"), ("tin", kit.block(11, 2.4, 9, y=-1), "#6a78b0"), ("flat", kit.block(12.4, 0.9, 9.4, y=9.0), "#c8d4ff")], c[0], c[1] - 1.5, c[2], yaw=heading(s), vis=520)
    rows = place(kit.hammer(L_, 8.6, ("#ff5a4a", "#4ac8c0")[sg > 0]), 0, 0, 0)
    HAMMERS.append(t.part(live(rows), "strike", s, sg * 24.0, -1.0, level=True, axis=(0, 0, 1), a0=sg * 12.0, a1=sg * 116.0, period=4, phase=2.0 * (sg > 0), shapes=[tk.capsule((-3.5, L_ - 2, 0), (3.5, L_ - 2, 0), 5.0), tk.capsule((0, 3, 0), (0, L_, 0), 1.4)]))
    prop([("ashlar", kit.block(10, 30, 12), "#a080c0"), ("tin", mf.concat([moved(kit.drum(5.0, -7, 7, n=12), rx=90), moved(mf.disc(5.0, 12), rx=-90).move(0, 0, -7)]).move(0, 27, 0), GOLD)], *(t.off(s, sg * 29.0, -28.0)), yaw=heading(s), vis=520)
    sp = [("glow", octa([(g_.uniform(-13, 13), g_.uniform(0, 11), g_.uniform(-7, 7)) for _ in range(16)], 0.7), "#ffe07a"), ("glow", struts(np.zeros((9, 3)), [(12 * math.cos(q), 3 + 9 * abs(math.sin(q * 1.7)), 9 * math.sin(q)) for q in np.arange(9) * TAU / 9], 0.24, 3), "#fff0b0")]
    t.mover(t.part(live(sp), "hold", pivot=c + V(0, 9.0, 0), world=True, period=4, phase=2.0 * (sg > 0), window=(1.0, 1.6)))

t.hazard("ANVILS", AN, HAMMERS, sound="hz_crusher", reach=14, cue="hz_crusher", cue_beat=1.0)

# two ladles, two curtains of gold: left four beats, right four beats
GP = 978.0
for i, sg in enumerate((-1, 1)):
    lad = [("tin", mf.lathe([(0.1, -9), (6.0, -8.4), (8.6, -4), (9.2, 3), (9.8, 4)], 16), "#5a6498"), ("flat", mf.torus(9.6, 0.8, 18, 5).move(0, 3.6, 0), GOLD), ("glow", mf.disc(9.0, 16).move(0, 2.6, 0), "#ffc83a"), ("pics", bent_ if False else kit.bent("face0", 13, 11, 9.4, -2.5), 1.0)]
    t.mover(t.part(live(lad), "swing", GP - 1.0, sg * 17.0, 24.0, level=True, axis=(0, 0, 1), a1=sg * 26.0, period=8, phase=(0.0, 4.0)[i]))
    parts = []
    for j in range(2):                                                       # two frames of falling metal take turns on every half beat
        x = np.linspace(-1, 1, 7); H_ = 46.0; rows = []
        for k in range(3):
            w = (7.2, 5.0, 2.4)[k]; ys = np.linspace(0, -H_, 9); L0 = np.array([(-w * (0.70 + 0.30 * (-y / H_)) + 0.7 * math.sin(y / 3.1 + 3.14 * j + k), y, -0.35 * k - 0.4) for y in ys]); R0 = np.array([(w * (0.70 + 0.30 * (-y / H_)) + 0.7 * math.sin(y / 2.7 + 3.14 * j + 2 * k), y, -0.35 * k - 0.4) for y in ys]); g1 = grid_mesh(np.stack([L0, R0], 1)); g2 = g1.copy(); g2.P[:, 2] *= -1; rows.append(("glow", mf.concat([facing(g1, (0, 0, -1)), facing(g2, (0, 0, 1))]), ("#ff8a1a", "#ffc030", "#fff0a0")[k]))
        rows.append(("glow", octa([(g_.uniform(-9, 9), -H_ + g_.uniform(0, 7), g_.uniform(-5, 5)) for _ in range(10)], 0.8), "#ffe07a"))
        t.mover(t.part(live(rows), "hold", GP, sg * 7.6, 20.0, level=True, period=8, phase=(0.0, 4.0)[i], window=(0.0, 4.0))) if j == 0 else None
    t.hazard("GOLD POUR", GP, t.part((), "hold", GP, sg * 7.6, 0.0, level=True, period=8, phase=(0.0, 4.0)[i], window=(0.0, 4.0), shapes=[tk.box((0, 0, 0), (7.5, 26, 1.0))]), sound="hz_sluice", reach=3, cue="hz_sluice", cue_beat=(0.0, 4.0)[i]) if False else None
t.hazard("GOLD POUR", GP, [t.part((), "hold", GP, sg * 7.6, 0.0, level=True, period=8, phase=(0.0, 4.0)[i], window=(0.0, 4.0), shapes=[tk.box((0, 0, 0), (7.5, 26, 1.0))]) for i, sg in enumerate((-1, 1))], sound="hz_sluice", reach=3, cue="hz_sluice", cue_beat=0.0)

# the train of the dwarves keeps up with you for the length of the cavern
RL = -27.0
rail = [t.off(s, RL - (4 if s > 1035 or s < 845 else 0), np.interp(s, [820, 860, 1030, 1066], [-10, -17, -17, -10])) for s in np.arange(822, 1064, 8.0)]; rail = np.array(rail); ret = [t.off(s, -62, -24) for s in np.arange(1056, 826, -16.0)]; WAY = np.concatenate([rail, ret])
tie = np.array(rail); side = np.array([t.right(s) * [1, 0, 1] for s in np.arange(822, 1064, 8.0)]); side = tk.unit(side)
for sg in (-1, 1):
    add(tin, path_bar(tie + side * 2.6 * sg - V(0, 0.4, 0), 0.5, 4), "#c8d0f0", refine=False, vis=520)
add(planks, logs(tie - side * 4.4 - V(0, 1.3, 0), tie + side * 4.4 - V(0, 1.3, 0), 0.7), "#b8744a", refine=False, vis=520); add(planks, struts(tie[2:-2:2] - V(0, 1.3, 0), tie[2:-2:2] - V(0, 13, 0), 1.0, 4), "#8a5444", refine=False, vis=520)
way = np.linalg.norm(np.roll(WAY, -1, 0) - WAY, axis=1).sum(); D1 = 15.0
for i in range(3):                                                           # carts with faces, a dwarf in each
    c = ("#ff6a5a", "#4ac8c0", "#e8a030", "#9a7aff")[i]; q = [("tin", box_uv(mf.box(8.4, 6.2, 11.5).move(0, 1.4, 0)), c), ("flat", mf.concat([cbox(9.4, 1.2, 12.5).move(0, 7.6, 0), cbox(9.4, 1.0, 12.5).move(0, 2.0, 0)]), GOLD), ("flat", mf.box(7.4, 0.3, 10.5).move(0, 7.75, 0), INK), ("flat", mf.concat([moved(mf.cylinder(1.6, 1.0, 8), sx * 4.4 - 0.5 * sx, 1.5, sz * 3.6, rz=90 * sx) for sx in (-1, 1) for sz in (-1, 1)]), "#3a4470"), ("pics", mf.concat([pic("face0", 7.6, 5.4, 0, 4.7).move(0, 0, -5.95), pic("face0", 7.6, 5.4, 0, 4.7, front=1).move(0, 0, 5.95)]), 1.0)]
    q += place(actor("shortfuse", 500, ("ride", "idle", "taunt", "ride")[i], 0.4, 10.0, lit=kit.MINE, flip=False), 0, 4.6, 0)
    t.mover(t.part(live(q), "path", path=WAY, d1=D1, phase=(way / D1) * 0.5 - 1.05 * i))
# gears in the wall turn a tooth on every beat
for i, (s, sg) in enumerate(((930, 1), (1030, 1), (948, -1))):
    w = MINE_P(s)[0]; teeth = 12; R_ = 13.0; poly = []
    for j in range(teeth):
        a = TAU * j / teeth; poly += [((R_ if k in (1, 2) else R_ - 2.6) * math.cos(a + d_), (R_ if k in (1, 2) else R_ - 2.6) * math.sin(a + d_)) for k, d_ in enumerate((-0.16, -0.10, 0.10, 0.16))]
    gear = [("tin", box_uv(facing(kit.prims.extrude_xy(poly, 5.0), None)), ("#ffb84a", "#7a90e0", "#ff7a5a")[i]), ("flat", mf.concat([facing(m_, None) for m_ in [moved(mf.cylinder(3.6, 4.4, 10), rx=90)]]), GOLD)]
    t.mover(t.part(live(place(gear, 0, 0, 0, yaw=90)), "turn", s, sg * (w * 0.93), 4.0, level=True, axis=(1, 0, 0), a1=30.0 * sg))

# =============================================================================================== 5. out through the waterfall: the elves run a hair salon in the wood
CS = 1067.0; cF, cR, cO = tk.unit(t.fwd(CS) * [1, 0, 1]), tk.unit(t.right(CS) * [1, 0, 1]), t.at(CS)
uu, vv = np.linspace(-150, 150, 17), np.array([-52, -36, -20, 0, 20, 36, 50, 62.0]); G_ = np.zeros((len(vv), len(uu), 3))
for i, v in enumerate(vv):
    for j, u in enumerate(uu):
        b = 6 * math.sin(u / 19 + v / 13) + 4 * math.sin(u / 9 - v / 17) + (v + 52) * 0.05 - 0.0016 * u * u; b = b * float(ss(36, 70, math.hypot(u, v))); G_[i, j] = cO + cR * u + V(0, v, 0) - cF * (b + 2.0)
cl = grid_mesh(G_, out=np.tile(cF, (G_.shape[0] * G_.shape[1], 1))); add(rock, carve(box_uv(facing(cl, cF)), lambda P: line_distance(P, CS - 8, CS + 8) < 22.0, 3), "#5a86c0"); add(rock, moved(mf.torus(24.0, 5.0, 22, 6), 0, 0, 0, rx=90).transform(np.block([[t.frame(CS), (cO - cF)[:, None]], [np.zeros((1, 3)), np.ones((1, 1))]])), "#7a9ad8", refine=False)
fall_at = lambda u, v, f=0.0: cO + cR * u + V(0, v, 0) + cF * (4.5 + f)       # noqa: E731
for i, (u, w, v0, v1) in enumerate(((-35, 21, -50, 60), (35, 21, -50, 60), (0, 50, 27, 60))):      # the water parts over the door: two falls at the sides, a low lip above; it runs in two frames
    for j in range(2):
        nx, ny = max(1, int(w / 18)), max(1, int((v1 - v0) / 26)); rows = []
        for a in range(nx):
            for b in range(ny):
                q = pic("water", w / nx, (v1 - v0) / ny, u - w / 2 + (a + 0.5) * w / nx, v0 + (b + 0.5 - 0.5 * j) * (v1 - v0) / ny if b or not j else v0 + (b + 0.25) * (v1 - v0) / ny, front=1); rows.append(q)
        m = mf.concat(rows); m = moved(m, ry=heading(CS)); t.mover(t.part([(neon, m, 1.0)], "hold", pivot=fall_at(0, 0, 0.6 * (u != 0)), world=True, period=1.0, window=(0.5 * j, 0.5 * j + 0.5)))
add(rock, box_uv(mf.concat([moved(mf.box(w, 5, 9), *fall_at(u, v, -3), ry=heading(CS)) for u, w, v in ((-35, 26, 60), (35, 26, 60), (0, 56, 26), (0, 48, 60))])), "#7a9ad8", refine=False)
t.field("UNDER THE FALLS", fall_at(0, 4, 3), 15.0, push=(0, -26.0, 0), sound="hz_waterfall")
for s, l, v in ((1078, 0, 10), (1100, -22, 6), (1100, 22, 6)):
    lamp(t.off(s, l, v), "#9affe8", 1.1, 16, 60)
# the brook under the line
bk = lambda s: 14 + 4 * math.sin(s / 17)                                     # noqa: E731
m = t.loft(1070, 1440, lambda s: [(bk(s), -40.4), (-bk(s), -40.4)], step=14, closed=False); m = facing(m, (0, 1, 0)); m.UV = np.float32(m.P[:, [0, 2]]); add(river, m, "#9affd8", refine=False)
WC = V(524.0, 0, 724.0); GRD = -92.0                                         # the clearing inside the bend


def ground(x, z):
    return height(x, z)


rng = np.random.default_rng(12); trees = []
for s in np.arange(1096, 1440, 13.0):                                        # birches along both sides, tall as towers, never a wall
    sg = 1 if int(s / 13) % 2 else -1; lat = sg * rng.uniform(31, 40) if rng.random() < 0.55 else sg * rng.uniform(48, 78); p = t.off(s, lat, 0)
    if line_distance([[p[0], t.at(s)[1], p[2]]], 1070, 1470)[0] < 29 or math.hypot(p[0] - WC[0], p[2] - WC[2]) < 46:
        continue
    trees.append((p[0], p[2], rng.uniform(5.0, 7.6), s))
for i, (x, z, r, s) in enumerate(trees):
    h = rng.uniform(120, 160); g0 = ground(x, z) - 3; rows, P = kit.birch(h, r, i, ("#8fd0cc", "#a8d4e8", "#80c4bc")[i % 3]); prop(rows, x, g0, z)
    prop(kit.crown_of(rng.uniform(26, 38), i, ("#38e0b8", "#50f098", "#30b8d0")[i % 3], 0.42, 9), x + P[-1][0], g0 + h * 0.97, z + P[-1][2]); q = V(x, g0 + h * 0.62, z)
    if i % 2:
        prop(kit.crown_of(rng.uniform(13, 18), i + 50, ("#28b878", "#1fa890")[i % 2], 0.5, 8), q[0] + 8, q[1] + 30, q[2] + 4)
for i in range(0, len(trees) - 2, 1):                                        # strings of lanterns from tree to tree
    a, b = trees[i], trees[i + 1]; ya, yb = t.at(a[3])[1] + 27, t.at(b[3])[1] + 27; A, B = V(a[0], ya, a[1]), V(b[0], yb, b[1])
    if not 20 < np.linalg.norm(A - B) < 95:
        continue
    C = sag(A, B, 5.0, 6); add(flat, path_bar(C, 0.22, 3), "#2a3a6a", refine=False, vis=500, soft=True)
    for j in (1, 3, 5):
        for r in place(kit.lantern(1.7, ("#ffd070", "#ff9ae0", "#8affd0")[(i + j) % 3]), *C[j]):
            add(KEY[r[0]], r[1], r[2], refine=False, vis=480, soft=True)
    lamp(C[3] - V(0, 5, 0), ("#ffd890", "#ffa8e0", "#9affd8")[i % 3], 0.75, 14, 46)
# far wood: a painted edge all round, no hard end of the world
bx = [WC + V(math.sin(a), 0, math.cos(a)) * V(228, 0, 206) for a in np.radians(np.arange(-20, 215, 23.5))]
for a, b in zip(bx[:-1], bx[1:]):
    add(pics, upright(V(a[0], -96, a[2]), V(b[0], -96, b[2]), 112, "wood"), "#6ad8c0", refine=False, bake=False)

g_ = np.random.default_rng(77); fly_, caps, stems = [], [], []
for s in np.arange(1086, 1446, 24.0):                                        # small mushrooms that shine, in families along the brook; fireflies over them
    sg = 1 if int(s / 24) % 2 else -1; c = t.off(s, sg * g_.uniform(19, 27), 0)
    for j in range(3):
        x, z = c[0] + g_.uniform(-7, 7), c[2] + g_.uniform(-7, 7); h = g_.uniform(4, 10); y = ground(x, z) - 0.5; stems.append(mf.lathe([(h * 0.13, 0), (h * 0.09, h)], 5).move(x, y, z)); caps.append((mf.lathe([(h * 0.42, h * 0.86), (h * 0.34, h * 1.12), (0.02, h * 1.28)], 7).move(x, y, z), facing(mf.disc(h * 0.42, 7).move(x, y + h * 0.86, z), (0, -1, 0)), (j + int(s)) % 3))
    fly_ += [(c[0] + g_.uniform(-16, 16), t.at(s)[1] + g_.uniform(-26, 18), c[2] + g_.uniform(-16, 16)) for _ in range(5)]
for k_, (a, b) in enumerate((("#ff7ad8", "#ffd0f4"), ("#5affd8", "#d8fff4"), ("#ffc050", "#fff0c0"))):
    add(glow, mf.concat([q[0] for q in caps if q[2] == k_]), a, refine=False, vis=520); add(glow, mf.concat([q[1] for q in caps if q[2] == k_]), b, refine=False, vis=520)
add(bark, mf.concat(stems), "#c8f0e0", refine=False, vis=520); add(glow, octa([p for p in fly_ if line_distance([p], 1080, 1460)[0] > 17], 0.55), "#e8ff9a", refine=False, vis=520, soft=True)

# the salon: hoods that are mushrooms, elves under them; the biggest in the middle of the bend
SAL = [(WC[0], WC[2], 88.0, 44.0, PINK, "sulk", 40.0, 150.0)] + [(t.off(s, l, 0)[0], t.off(s, l, 0)[2], h, r, c, "sulk", k_, None) for s, l, h, r, c, k_ in ((1150, 50, 62, 27, "#ff9a4a", 25.0), (1262, 57, 66, 29, "#9a7aff", 26.0), (1362, 54, 60, 27, RED, 25.0), )]
for i, (x, z, h, r, c, clip, k_, yw) in enumerate(SAL):
    g0 = ground(x, z) - 1; sn = float(SG[np.argmin(np.hypot(*(t.at(SG)[:, [0, 2]] - [x, z]).T) + 1e3 * ((SG < 1070) | (SG > 1450)))]) - (24 if i else 0); yaw = look_at_line((x, 0, z), sn) if yw is None else yw
    f = V(math.sin(math.radians(yaw)), 0, math.cos(math.radians(yaw))); prop(kit.dryer_mushroom(h, r, c), x + f[0] * r * 0.30, g0, z + f[2] * r * 0.30, yaw=yaw, vis=0)
    e = actor("elfesteem", 950 if i == 0 else 640, "sulk", 0.5, k_, without=("bow", "arrow"), lit=kit.WOODS, care={"head": 3.0}); lo = min(q_[1].P[:, 1].min() for q_ in e); prop(e, x - f[0] * r * 0.42, g0 + h * 0.10 - lo * 0, z - f[2] * r * 0.42, yaw=yaw, vis=900)
    prop([("flat", mf.lathe([(r * 0.30, 0), (r * 0.42, h * 0.05), (r * 0.40, h * 0.10), (0.05, h * 0.105)], 14), RED)], x - f[0] * r * 0.42, g0, z - f[2] * r * 0.42, vis=900); lamp((x - f[0] * r * 0.4, g0 + h * 0.62, z - f[2] * r * 0.4), "#ffb070", 1.3, r * 0.8, r * 3.0)

# the scissors: they open and close on the beat; when they are open you go through the middle, when they are shut you go round
SC = 1262.0
for sg in (-1, 1):
    pass
bl = [t.part(live([(a, m if sg < 0 else moved(facing(mf.Mesh(m.P * [-1, 1, 1], m.I, m.N * [-1, 1, 1], m.UV), None)), c) for a, m, c in kit.scissors(45.0, (PINK, "#2ac8b0")[sg > 0])]), "strike", SC + 1.6 * sg, 0.0, -25.0, level=True, axis=(0, 0, 1), a0=33.0 * sg, a1=1.5 * sg, period=4, shapes=[tk.capsule((0, 3, 0), (0, 41, 0), 1.7)]) for sg in (-1, 1)]
t.hazard("SCISSORS", SC, bl, sound="hz_shredder", reach=5, cue="hz_shredder", cue_beat=1.0)
prop([("flat", egg(3.4, 3.4, 3.6, 12, 7), GOLD), ("planks", mf.lathe([(2.6, -46), (2.0, -4), (0.1, -3)], 8), "#c8804a")], *t.off(SC, 0, -25.0), yaw=heading(SC), vis=700)

SP_ = [(6.5 * math.cos(q) * (1 + 0.5 * (i % 2)), 5.5 * math.sin(q) * (1 + 0.5 * (i % 2))) for i, q in enumerate(np.arange(8) * TAU / 8)]


# two hair dryers blow along the line: a push for those who go close
def dryer(k=1.0, col=PINK):
    """A hair dryer the size of a truck: blows toward +z."""
    out = [("tin", facing(moved(mf.lathe([(0.1, -15), (6.0, -14), (9.0, -9), (9.2, 2), (7.0, 9), (6.4, 17), (7.2, 18)], 18), rx=90), None), col), ("flat", moved(mf.torus(7.0, 0.8, 18, 5), 0, 0, 18, rx=90), GOLD), ("glow", moved(mf.disc(6.4, 16), 0, 0, 15.5, rx=90), "#ff8a3a"), ("flat", kit.block(5.4, 20, 7.4, 0, -27, -4), "#5a3a8a"), ("flat", kit.block(6.2, 4, 8.2, 0, -30, -4), GOLD), ("flat", mf.concat([moved(tk.ring_pipe(q, 0.5, 14, 4), 0, 0, 16.4) for q in (2.2, 4.4)]), INK)]
    return out if k == 1.0 else place(out, k=k)


for i, (s, sg) in enumerate(((1330, 1), (1372, -1))):
    F_ = t.frame(s, True); p = t.off(s, sg * 24.5, -3); prop(dryer(1.0, (PINK, "#2ac8b0")[i]), *p, yaw=heading(s) - sg * 14, vis=700); prop([("bark", mf.lathe([(5.0, -44), (2.6, -34), (2.2, -27)], 8), "#f4e4cc")], *(p - V(0, 0, 0)), vis=700)
    d = F_ @ V(-sg * 0.24, 0, 1.0); at_ = p + d * 34; t.field("HAIR DRYERS", at_, 17.0, push=d * 30.0, sound="hz_gust", phase=0.0, period=8, on=6, meshes=[(glow, struts([-d * 16 + V(q, w, 0) for q, w in SP_], [-d * 16 + V(q, w, 0) + d * (22 + 9 * (j % 3)) for j, (q, w) in enumerate(SP_)], 0.13, 3), ("#ffd0f0", "#c0fff0")[i])])

# moths that carry a lamp fly from tree to tree
for i, (s, l, v, r) in enumerate(((1130, 20, 14, 15), (1200, -26, 8, 13), (1246, 24, 12, 14), (1306, -24, 12, 15), (1392, 24, 10, 14), (1410, -28, 4, 13))):
    c = t.off(s, l, v); P_ = np.array([c + V(r * math.sin(a), 3.5 * math.sin(3 * a + i), r * math.cos(a) * 1.4) for a in np.linspace(0, TAU, 17)[:-1]]); way = np.linalg.norm(np.roll(P_, -1, 0) - P_, axis=1).sum()
    for j, up_ in enumerate((38.0, -16.0)):                                  # wings up, wings down
        w = art.cell("moth"); half = []
        for sg in (-1, 1):
            q = pic("moth", 13.0, 13.0); k_ = q.P[:, 0] * sg > -0.01; q = mf.Mesh([(0, -6.5, 0), (sg * 6.5, -6.5, 0), (sg * 6.5, 6.5, 0), (0, 6.5, 0)], [(0, 1, 2), (0, 2, 3)], [(0, 0, -1)] * 4, [((w[0] + w[2]) / 2, w[1]), ((w[2] if sg > 0 else w[0]), w[1]), ((w[2] if sg > 0 else w[0]), w[3]), ((w[0] + w[2]) / 2, w[3])]); q = moved(q, rx=90); q = moved(q, rz=sg * up_); half.append(both(q, 0.06))
        t.mover(t.part([(neon, mf.concat(half), 1.0), (glow, egg(1.5, 1.5, 3.4, 8, 5).move(0, -1.0, 0), ("#ffe07a", "#8affd0")[i % 2])], "path", path=P_, d1=way / 16.0, window=(0.5 * j, 0.5 * j + 0.5), period=1.0))

# =============================================================================================== 6. the canyon is an organ; dragons fly it with you
CY0, CY1 = 1470.0, 1872.0
g_ = np.random.default_rng(8); PIPE = ("#58e0f0", "#9a8aff", "#ff8ac0", "#ffd060", "#70f8b8")
for sg in (-1, 1):
    for i, s in enumerate(np.arange(CY0, CY1, 21.0)):
        lat = sg * (41 + 5 * math.sin(s / 31 + sg)) - (14 if sg < 0 else 0); p = t.off(s, lat, 0); y0 = p[1] - 52; k_ = 0.5 + 0.5 * math.sin(s / 27.0 + sg * 0.8) * math.cos(s / 61.0); h = 62 + 62 * k_; r = 6.0 + 1.6 * (i % 2); c = PIPE[(i + (sg > 0) * 2) % 5]
        if math.hypot(p[0] - TC[0], p[2] - TC[2]) < 124:                     # the tower stands there
            continue
        if sg > 0 and 1572 < s < 1664:                                       # a gap in the row: somebody sits there
            continue
        rows = kit.organ_pipe(r, h, c, 10); yaw = look_at_line(p, s - 14)
        if i % 3 == 1:
            t.mover(group(place(rows, p[0], y0, p[2], yaw), "pump", d0=-7.0, d1=7.0, period=4, phase=float(i % 4)))
        else:
            prop(rows, p[0], y0, p[2], yaw=yaw)
        for j, dl in ((0, 13), (1, 25)):                                     # smaller ones behind, a wall like a mountain
            q = t.off(s + 10 * (1 - 2 * j), lat + sg * dl, 0); h2 = h * (0.72, 0.95)[j] + 22; prop([("tin", kit.drum(7.5, 0, h2, n=8), PIPE[(i + j + 1) % 5]), ("flat", mf.cylinder(8.0, 2.6, 8, False).move(0, h2 - 2.6, 0), GOLD), ("flat", mf.disc(8.0, 8).move(0, h2, 0), INK)], q[0], y0, q[2])
    for i, s in enumerate(np.arange(CY0 + 16, CY1 - 20, 46)):
        lamp(t.off(s, sg * 17, (-10, 16)[(i + (sg > 0)) % 2]), ("#8affe8", "#ffa8e0", "#ffe090")[(i + (sg > 0)) % 3], 1.9, 22, 90)
sm = t.loft(1440, 1890, lambda s: [(24 + 5 * math.sin(s / 19), -43.0), (-24 + 5 * math.sin(s / 23), -43.0)], step=18, closed=False); sm = facing(sm, (0, 1, 0)); sm.UV = np.float32(sm.P[:, [0, 2]]); add(river, sm, "#8ae0ff", refine=False)

for i, (s, sg) in enumerate(((1500, -1), (1560, 1), (1600, -1), (1690, 1), (1740, -1), (1800, 1))):      # what they play goes up over the canyon: notes in the colors of the pipes
    a = t.off(s, sg * 35, -30); b = a + V(0, 112, 0) + t.right(s) * sg * 14; P_ = np.array([a + (b - a) * u + t.right(s) * 6 * math.sin(u * 9 + i) for u in np.linspace(0, 1, 9)] + [b + V(0, 0, 0) + t.right(s) * sg * 60, a + t.right(s) * sg * 60]); way = np.linalg.norm(np.roll(P_, -1, 0) - P_, axis=1).sum()
    t.mover(t.part(live(place(kit.note(i, 8.5, PIPE[(i + 2) % 5]), yaw=heading(s))), "path", path=P_, d1=way / 16.0, phase=-1.0 * i, period=16.0, window=(0.0, 16.0 * 118 / way), rot=(0, 0, 0)))

# five pipes stand in the way: they rise one after the other, a scale that runs over the canyon
OP = 1537.0
rows = []
for i in range(5):
    pr = kit.organ_pipe(2.7, 58.0, PIPE[i], 10); pr = [(a, m.copy().move(0, -58.0, 0), c) for a, m, c in pr] + [("glow", mf.torus(2.8, 0.45, 12, 4).move(0, 0.2, 0), "#fff0b0"), ("flat", mf.disc(2.75, 10).move(0, 0.1, 0), INK)]
    rows.append(t.part(live(pr), "pump", OP + 2.5 * (i % 2), -12.4 + 6.2 * i, 0.0, level=True, d0=-24.0, d1=5.0, period=4, phase=-0.8 * i, shapes=[tk.capsule((0, -56, 0), (0, -2.6, 0), 2.8)]))
t.hazard("ORGAN PIPES", OP, rows, sound="hz_animatronic", reach=5, cue="hz_animatronic", cue_beat=0.0)

# one dragon sits on the pipes and breathes over the way, two beats on, six beats off
DF = 1632.0
dp = t.off(DF + 8, 46.0, -4.0); dy = heading(DF) - 96                         # looks left over the line
prop([("ashlar", kit.block(24, 60, 24), "#8a9ae0"), ("flat", kit.block(27, 3, 27, y=60), GOLD)], dp[0], dp[1] - 64, dp[2], yaw=dy)
AK = 5.4
sit = lambda n, u, **k: place(actor("ashley", n, "breathe", u, AK, lit=kit.MOONLIT, **k), dp[0], dp[1] - 1.0, dp[2], dy + 180)  # noqa: E731
prop(sit(1500, 0.5, without=("neck3",)), bake=False)
for u_, w in ((0.5, (7.4, 2.6)), (0.08, (2.6, 7.4))):                        # head and neck: draws breath, blows
    t.mover(group(sit(700, u_, only=("neck3",), care={"jaw": 2.0}), "hold", window=w, period=8))
M_ = tk.rot_euler(0, dy, 0)[:3, :3]; J = kit.Actor.get("ashley").joint("jaw", "breathe", 0.5); mo = dp + V(0, -1, 0) + M_ @ (V(J[0], J[1], J[2]) * AK); aim = t.off(DF, -20, 2.0); fd = aim - mo; fl = np.linalg.norm(fd); fy = math.degrees(math.atan2(fd[0], fd[2])); fp = math.degrees(math.asin(-fd[1] / fl))
for j in range(2):
    fr = [("neon", moved(two("flame", 7 + 2.0 * i, 13 + 2.4 * i, 0, 0, 0.05), 0, 0, 8 + i * 9.0, rx=90, rz=(0, 90)[k_] + 14 * j + 37 * i), 1.3) for i in range(6) for k_ in (0, 1)] + [("glow", facing(moved(mf.lathe([(0.3, 0), (2.4 + j, 14), (4.2 - j, 34), (2.2, 48), (0.1, 58)], 8), rx=90), None), "#ffd860"), ("glow", octa([(g_.uniform(-7, 7), g_.uniform(-6, 7), g_.uniform(10, 60)) for _ in range(14)], 0.8), "#ffb040")]
    t.mover(t.part(live(fr), "hold", pivot=mo, rot=(fp, fy, 0), world=True, period=0.5, window=(0.25 * j, 0.25 * j + 0.25))) if False else None
    p = t.part(live(fr), "hold", pivot=mo, rot=(fp, fy, 0), world=True, period=8, window=(0.0, 2.0)); t.mover(p) if j == 0 else None
t.hazard("DRAGON FIRE", DF, t.part((), "hold", pivot=mo, rot=(fp, fy, 0), world=True, period=8, window=(0.0, 2.0), shapes=[tk.capsule((0, 0, 6), (0, 0, 62), 6.4)]), sound="hz_lightning", reach=8, cue="hz_lightning", cue_beat=0.0)

# the others fly beside you: body and wings, six frames, one stroke on every second beat; the way back is high over the wood
WS_ = np.arange(1452, 1884, 12.0); out_ = np.array([t.off(s, -28.5 - 2 * math.sin(s / 40), 8 + 4 * math.sin(s / 33)) for s in WS_]); a, b = out_[-1], out_[0]; c0 = (a + b) / 2
back = np.array([a * (1 - u) + b * u + V(0, 78 * math.sin(math.pi * u) ** 0.8, 74 * math.sin(math.pi * u)) for u in np.linspace(0, 1, 34)[1:-1]]); FW = np.concatenate([out_, back]); way = np.linalg.norm(np.roll(FW, -1, 0) - FW, axis=1).sum(); D1 = way / round(way / 18.6)
WINGS = ("wingAL", "wingAR"); ABT = V(0, 1.5, -1.5)


def flyer(path, way, d1, phase, k=3.6, lit=kit.MOONLIT, frames=4, beats=2.0, side=0.0):
    """A dragon on a path: a rigid body and its wings in frames, a stroke every `beats` beats."""
    t.mover(t.part(live(actor("ashley", 1200, "fly", 0.3, k, without=WINGS, lit=lit, flip=False, about=ABT, care={"head": 2.5})), "path", path=path, d1=d1, phase=phase))
    for f in range(frames):
        t.mover(t.part(live(actor("ashley", 380, "fly", (f + 0.5) / frames, k, only=WINGS, lit=lit, flip=False, about=ABT)), "path", path=path, d1=d1, phase=phase, period=beats, window=(beats * f / frames, beats * (f + 1) / frames)))


N_ = 2
for i in range(N_):
    ph = round(way / D1 * i / N_ / 2) * 2.0; flyer(FW, way, D1, ph)

# =============================================================================================== 7. the wizard's tower: a spiral up through his library
T0, T1 = 1866.0, 2269.0
TF, TH = 18.0, 160.0                                                         # floor and ceiling
tC = lambda m: m.move(*TC)                                                   # noqa: E731
lean = lambda y: 9.0 * np.sin((np.asarray(y, float) - 20) / 46.0)            # noqa: E731    out of plumb, but only outside
ys_ = np.array([-30, 10, 40, 72, 104, 136, 168.0]); q_ = np.radians(np.linspace(0, 360, 37)); Gt = []
for i, y in enumerate(ys_):                                                  # storeys that do not quite sit on each other
    for y1, r in ((y, 90 - 0.6 * i + (1.6 if i % 2 else 0)),) if i in (0, len(ys_) - 1) else ((y - 0.01, 90 - 0.6 * (i - 1) + (1.6 if (i - 1) % 2 else 0)), (y, 90 - 0.6 * i + (1.6 if i % 2 else 0))):
        k_ = i if y1 == y else i - 1; Gt.append(np.stack([lean(24 * k_) * 0.30 + r * np.sin(q_), np.full(37, y1), r * np.cos(q_)], 1))
doors = lambda P: line_distance(P, 1816, 1885) < 21.5                        # noqa: E731
doors2 = lambda P: line_distance(P, 2250, 2392) < 24.8                       # noqa: E731


def left2(P):
    """The wall of the tower on the left of the way out: open much wider there, the loggia looks over the lake."""
    P = np.asarray(P, float).reshape(-1, 3); S = np.arange(2262.0, 2394.0, 3.0); Q = t.at(S); d = np.linalg.norm(P[:, None] - Q[None], axis=2); k = d.argmin(1); r_ = np.array([t.right(s) for s in S])[k]; lat = ((P - Q[k]) * r_).sum(1); return (d.min(1) < 42.0) & (lat < -2.0) & (k > 0) & (k < len(S) - 1)


wall_ = tC(facing(grid_mesh(np.array(Gt), out=(np.array(Gt) * [1, 0, 1]).reshape(-1, 3)), None)); add(ashlar, carve(box_uv(wall_), lambda P: doors(P) | doors2(P) | left2(P), 3), "#8f86d8")
for i, y in enumerate(ys_[1:-1]):
    r = 91.5 - 0.6 * i; add(tin, carve(tC(mf.torus(r, 2.2, 28, 5).move(lean(24 * (i + 1)) * 0.30, y, 0)), lambda P: doors(P) | doors2(P) | left2(P), 2), "#ffcf5a", refine=False)
for i in range(22):                                                          # small windows with light in them
    a = 360 * i / 22 + 8; y = (58, 90, 122, 26)[i % 4] + 3; d = V(math.sin(math.radians(a)), 0, math.cos(math.radians(a)))
    if min(line_distance([TC + d * 97 + V(0, y, 0)], 1820, 1885)[0], line_distance([TC + d * 97 + V(0, y, 0)], 2250, 2300)[0]) < 34:
        continue
    prop([("neon", pic("lit%d" % (i % 3), 11, 13), 1.3), ("flat", plate([(-7, -8), (7, -8), (7, 6), (0, 11), (-7, 6)], 0.4), INK)], *(TC + d * 94.0 + V(lean(24 * 2) * 0.3, y, 0)), yaw=a + 180, vis=900)
# the hat: brim, cone, a tip that fell over, stars that shine
hy = np.array([164, 166, 172, 196, 226, 256, 280, 292]); hr = np.array([128, 130, 98, 74, 50, 28, 12, 1.0]); hx = np.array([4, 4, 4, 2, -4, -18, -42, -58.0]); hz = np.array([0, 0, 0, -2, -8, -18, -24, -22.0]); qh = np.radians(np.arange(28) * 360 / 28)
Gh = np.stack([np.stack([hx[i] + hr[i] * np.sin(qh), hy[i] + (6 * np.sin(2 * qh + 0.6) if i < 2 else 0 * qh) + (hr[i] * 0.45 * np.sin(qh) if i > 4 else 0), hz[i] + hr[i] * np.cos(qh)], 1) for i in range(len(hy))]); hat = grid_mesh(Gh[1:], closed=True); hat = facing(hat, None)
c_ = (hat.P[hat.I].mean(1) - [0, 200, 0]); n_ = np.cross(hat.P[hat.I][:, 1] - hat.P[hat.I][:, 0], hat.P[hat.I][:, 2] - hat.P[hat.I][:, 0])
if (n_ * c_).sum() < 0:
    hat.I = hat.I[:, ::-1].copy(); hat.N *= -1
add(scales, tC(box_uv(hat)), "#7a5ae8"); under_ = facing(grid_mesh(np.stack([Gh[1] + [0, -0.05, 0], np.stack([4 + 84 * np.sin(qh), 0 * qh + 164, 84 * np.cos(qh)], 1)]), closed=True), (0, -1, 0)); add(flat, tC(under_), "#4a36a0", refine=False); add(tin, tC(mf.lathe([(99, 170), (101, 172), (92, 184), (90, 184)], 30).move(4, 0, 0)), "#ffcf5a", refine=False)
g_ = np.random.default_rng(21); star = lambda r: both(plate([(r * (1 if k % 2 == 0 else 0.42) * math.sin(math.pi * k / 5), r * (1 if k % 2 == 0 else 0.42) * math.cos(math.pi * k / 5)) for k in range(10)][::-1]), 0.4)  # noqa: E731
for i in range(16):
    a = 360 * i / 16 + g_.uniform(-8, 8); j = g_.uniform(2.3, 5.2); u = j - int(j); r = np.interp(j, range(8), hr) + 2.0; p = V(np.interp(j, range(8), hx) + r * math.sin(math.radians(a)), np.interp(j, range(8), hy), np.interp(j, range(8), hz) + r * math.cos(math.radians(a))); add(glow, tC(moved(star(g_.uniform(4.5, 8)), *p, ry=a + 180, rx=30)), ("#ffe07a", "#8affea")[i % 2], refine=False)
# inside: books up to the roof
IN = lambda P: doors(P) | (line_distance(P, 2250, 2392) < 22.6)                                  # noqa: E731
wl = shell([TR] * 7, np.linspace(TF, TH, 7), n=44, inside=True); add(books, carve(tC(wl), IN, 3), "#e8c0a8"); c_ = wl.copy(); c_ = cut_mesh(c_, line_distance(c_.P[c_.I].mean(1), 2245, 2320, 3.0) < 62.0); c_ = carve(c_, IN, 2); c_.flip(); r_ = (c_.P - TC) * [1, 0, 1]; c_.P = np.float32(c_.P + 1.2 * tk.unit(r_)); add(ashlar, box_uv(c_), "#6a5ab0", refine=False); rim = [y for y in np.arange(TF + 22, TH, 24.0)]
for y in rim:                                                                # galleries run round, open where the way goes through the wall
    m = tC(mf.lathe([(TR, y - 1.6), (TR - 5.5, y - 1.2), (TR - 5.5, y + 0.6), (TR, y + 0.8)][::-1], 44)); m = facing(m, None); lip = lambda P, y=y: V(TC[0], y, TC[2]) + tk.unit((P - TC) * [1, 0, 1]) * (TR - 5.5); hole = lambda P: IN(P) | (line_distance(lip(P), T0, T1, 3.0) < 17.0)  # noqa: E731
    m = carve(m, hole, 2); add(planks, m, "#b8623a", refine=False, vis=600); m = cut_mesh(m, line_distance(lip(m.P[m.I].mean(1)), T0, T1, 3.0) < 21.0); m.flip(); m.P = np.float32(m.P + 0.35 * m.N); add(planks, m, "#7a4030", refine=False, vis=600)      # their ends are open
for i in range(8):
    a = math.radians(45 * i + 10); p = TC + V(math.sin(a), 0, math.cos(a)) * (TR - 1.6)
    if abs(((45 * i + 10) - 137 + 180) % 360 - 180) > 24:
        prop([("planks", box_uv(mf.box(4.0, TH - TF, 4.0).move(0, TF, 0)), "#8a4a3a")], p[0], 0, p[2], yaw=45 * i + 10, vis=600)
fl = facing(mf.disc(TR, 36).move(0, TF, 0), (0, 1, 0)); fl.UV = np.float32(fl.P[:, [0, 2]]); add(planks, tC(fl), "#6a4a8a"); ce = facing(mf.lathe([(TR + 1.5, TH - 0.3), (40, TH + 7), (0.05, TH + 9)], 30), (0, -1, 0)); ce.UV = np.float32(ce.P[:, [0, 2]]); add(planks, tC(ce), "#4a3a86")
add(glow, tC(octa([(r * math.sin(a), TH - 1.2 + (TR - r) * 0.12, r * math.cos(a)) for r, a in zip(g_.uniform(10, 76, 40), g_.uniform(0, TAU, 40))], 0.9)), "#fff0b0", refine=False, vis=600)      # a sky of his own
# the cauldron, what floats over it
prop([("tin", mf.lathe([(8, TF), (22, TF + 5), (31, TF + 16), (30, TF + 27), (33, TF + 30), (31, TF + 32), (28, TF + 30)], 26), "#5a6498"), ("flat", mf.torus(32.4, 1.7, 28, 6).move(0, TF + 30.5, 0), GOLD), ("glow", facing(mf.disc(28.6, 26).move(0, TF + 28, 0), (0, 1, 0)), "#46e08a"), ("pics", mf.concat([moved(kit.bent("face0", 26, 22, 32.0, TF + 16.5), ry=q) for q in (0, 120, 240)]), 1.0)], *TC)
for j in range(2):                                                           # it boils on the beat
    bub = [("glow", mf.concat([egg(r, r * 0.8, r, 8, 5).move(x, 0, z) for x, z, r in zip(g_.uniform(-19, 19, 6), g_.uniform(-19, 19, 6), g_.uniform(1.8, 4.6, 6))]), "#a8ffb8")]; t.mover(t.part(live(bub), "pump", pivot=TC + V(0, TF + 25, 0), world=True, slide=(0, 1, 0), d0=-1.0, d1=5.0, period=4, phase=2.0 * j))
for i in range(5):                                                           # notes of steam climb the shaft
    t.mover(t.part(live([("glow", both(kit.rune(i, 6.0, 0.10), 0.0) if False else kit.rune(i, 6.0, 0.10), ("#8affc8", "#ffe07a", "#ff9ae8", "#8ad8ff", "#c8ff9a")[i])]), "path", path=[TC + V(20 * math.sin(a * 2 + i), 56 + 92 * a / TAU, 20 * math.cos(a * 2 + i)) for a in np.linspace(0, TAU, 12)] + [TC + V(0, 40, 0)], d1=9.0, phase=6.0 * i, period=1.0))
for i, (R_, ax, c) in enumerate(((30, (0.2, 1, 0.1), "#ffcf5a"), (23, (1, 0.3, 0.2), "#ff8a7a"), (16, (0.3, 0.2, 1), "#7ae0f0"))):      # his orrery: rings that turn into each other
    t.mover(t.part(live([("flat", mf.torus(R_, 1.3, 30, 5), c), ("glow", egg(3.4, 3.4, 3.4, 10, 6).move(R_, 0, 0), "#fff0b0"), ("flat", egg(2.8, 2.8, 2.8, 8, 5).move(-R_, 0, 0), RED)]), "spin", pivot=TC + V(0, 104, 0), rot=(24 * i, 0, 18 * i), world=True, axis=ax, a1=(11.25, -15.0, 22.5)[i]))
prop([("pics", kit.dish("drumhead", 8.0, 0.0), 1.2), ("pics", moved(kit.dish("drumhead", 8.0, 0.0), ry=180), 1.2)], TC[0], 104, TC[2], yaw=40, vis=600)
for i, s in enumerate(np.arange(1885, 2262, 36.0)):
    lamp(t.off(s, (-14, 16)[i % 2], 8), ("#ffc070", "#ffa0d8", "#ffd890")[i % 3], 1.7, 17, 75)
lamp(TC + V(0, 60, 0), "#6affa8", 1.6, 26, 100); lamp(TC + V(0, 120, 0), "#ffd8a0", 1.7, 40, 130)
t.wall(1887, 2245, x0=-21.0, x1=21.0, y0=-19.0, y1=22.0)
sleeve(tin, 1812, 1888); sleeve(tin, 2240, 2268); add(tin, box_uv(t.loft(2241.2, 2267, tk.circle(24.6, 18), step=8)), "#8a6ad0", refine=False); add(tin, collar(2241.2, 21.3, 24.6), "#6a4ab0", refine=False); t.wall(1814, 1886, r=18.8); t.wall(2246, 2270, r=18.8); t.wall(2270, 2384, x0=-60.0, x1=19.0, y0=-19.0, y1=40.0)
for s in (1829.0, 1847.0, 1882.0, 2256.0):
    put(flat, tk.ring_pipe(20.6, 0.9, 26, 5), s, tint=GOLD, level=False, refine=False, vis=500); lamp(t.off(s, 0, 8), "#ffb870", 1.1, 11, 36)
for s in (1822.0, 1868.0, 2268.0):
    put(tin, tk.ring_pipe(23.0, 3.4, 30, 7), s, tint="#ffcf5a", level=False, refine=False)

# books flap on the beat: a cover shuts on the left, then one on the right
FB = 2012.0
for i, sg in enumerate((-1, 1)):
    bk_ = [(a, (m.copy() if sg < 0 else facing(mf.Mesh(m.P * [-1, 1, 1], m.I, m.N * [-1, 1, 1], m.UV), None)), c) for a, m, c in kit.book(21.6, 30.0, 2.2, (RED, "#2a9ad0")[i])]; s = FB + 6 * sg
    fixed = [(a, m, c) for a, m, c in bk_[:3]]; F = t.frame(s, True)
    prop([("tin", kit.drum(1.6, -17, 17, n=8), "#ffcf5a"), ("flat", kit.block(2.2, 30, 20, sg * 1.0, -15, 10), (RED, "#2a9ad0")[i]), ("flat", kit.block(1.6, 27, 18, sg * -0.8, -13.5, 10), "#f6ead0")], *t.off(s, sg * 20.6, 0), yaw=heading(s) + 180, vis=600)
    t.hazard("FLAPPING BOOKS", s, t.part(live(bk_), "strike", s, sg * 20.6, 0.0, level=True, axis=(0, 1, 0), a0=sg * 82.0, a1=0.0, period=4, phase=2.0 * i, shapes=[tk.box((-sg * 10.8, 0, 0), (10.6, 15, 1.2))]), sound="hz_animatronic", reach=8, cue="hz_animatronic", cue_beat=1.0) if False else None
    BOOKS = globals().setdefault("BOOKS_", []); BOOKS.append(t.part(live(bk_), "strike", s, sg * 20.6, 0.0, level=True, axis=(0, 1, 0), a0=-sg * 82.0, a1=0.0, period=4, phase=2.0 * i, shapes=[tk.box((-sg * 10.8, 0, 0), (10.6, 15, 1.2))]))
t.hazard("FLAPPING BOOKS", FB, BOOKS_, sound="hz_animatronic", reach=9, cue="hz_animatronic", cue_beat=1.0)  # noqa: F821

# bees that cast spells fly a figure of eight across the way
SB = 2108.0
a_ = np.linspace(0, TAU, 25)[:-1]; EIGHT = np.array([t.off(SB, 13 * math.sin(a), 8 * math.sin(2 * a)) for a in a_]); way = np.linalg.norm(np.roll(EIGHT, -1, 0) - EIGHT, axis=1).sum(); D1 = way / 8.0; bees = []
for i in range(2):
    BW = ("wingL", "wingR"); bees.append(t.part(live(actor("spellingbee", 900, "fly", 0.25, 9.5, without=BW, lit=kit.TORCH, flip=False, about=(0, 0.5, 0), care={"head": 2.5})), "path", path=EIGHT, d1=D1, phase=4.0 * i, shapes=[tk.capsule((0, -1, 0), (0, 1, 0), 3.8)]))
    for f in range(2):
        bees.append(t.part(live(actor("spellingbee", 120, "fly", 0.25 + 0.5 * f, 9.5, only=BW, lit=kit.TORCH, flip=False, about=(0, 0.5, 0))), "path", path=EIGHT, d1=D1, phase=4.0 * i, period=0.5, window=(0.25 * f, 0.25 * f + 0.25)))
t.hazard("SPELLING BEES", SB, bees, sound="hz_reel", reach=5, cue="", cue_beat=0.0)

# the way out skims the wall of the tower: a loggia, a wall on the right, the morning on the left
qa = np.radians(np.linspace(-112, 104, 13)); half_ = [(22.0 * math.cos(q), 22.0 * math.sin(q)) for q in qa]; m = t.loft(2266, 2388, half_, step=12, closed=False, crease=30.0); c_ = facing(m, None); g3 = c_.P[c_.I].mean(1); si = np.array([2266 + 6 * i for i in range(21)]); cen = t.at(si)[np.argmin(np.linalg.norm(g3[:, None] - t.at(si)[None], axis=2), 1)]; g4 = c_.P[c_.I]; nn_ = np.cross(g4[:, 1] - g4[:, 0], g4[:, 2] - g4[:, 0])
if ((cen - g3) * nn_).sum() < 0:
    c_.flip()
add(ashlar, c_, "#b88ad8"); d_ = c_.copy(); d_.flip(); d_.P = np.float32(d_.P + 1.8 * d_.N); add(ashlar, d_, "#8f86d8", refine=False)
for i, s in enumerate(np.arange(2292, 2386, 23.0)):                          # its pillars, a lamp in each bay
    a, b = t.off(s, 22 * math.cos(qa[0]), 22 * math.sin(qa[0])), t.off(s, 22 * math.cos(qa[-1]), 22 * math.sin(qa[-1])); a2, b2 = t.off(s, -19.5, -14), t.off(s, -19.5, 14); add(ashlar, pipe_along(np.array([a, a2, (a2 + b2) / 2, b2, b]), [2.4, 1.9, 1.6, 1.9, 2.4], 8), "#d8c0f8", refine=False)
    put(flat, tk.ring_pipe(21.6, 0.7, 26, 4), s - 11.5, tint=GOLD, level=False, refine=False, vis=600) if False else None; lamp(t.off(s, 8, 10), ("#ffb070", "#ff90b8")[i % 2], 1.3, 13, 50)
    prop([("neon", pic("lancet%d" % (i % 3), 11, 30), 1.1)], *t.off(s - 11, 20.6, 1.0), yaw=heading(s - 11) + 90, vis=600)
for sg, vv_ in ((0, 0), (-1, -1)):
    add(tin, pipe_along(t.off(np.arange(2266, 2390, 12.0), np.full(11, half_[sg][0]), np.full(11, half_[sg][1])), 1.7, 6), "#ffcf5a", refine=False)

# =============================================================================================== 8. the hoard: the big one snores on his gold, the way goes between his teeth
MP = V(-168.0, 0.0, 702.0); RC = V(-122.0, 72.0, 688.0); RR = V(92.0, 66.0, 88.0)      # the mountain, the middle of the cavern, its radii
q_ = np.arange(26) * TAU / 26; my = np.array([-6, 22, 50, 82, 116, 150, 182, 210, 232.0]); mr = np.array([200, 184, 166, 142, 112, 82, 52, 24, 1.0])
Gm = np.stack([np.stack([MP[0] + r * (1 + 0.10 * np.sin(3 * q_ + j * 0.5) + 0.05 * np.sin(7 * q_ - j)) * np.sin(q_), np.full(26, y) + 5 * np.sin(5 * q_ + j) * (r > 5), MP[2] + r * (1 + 0.10 * np.sin(3 * q_ + j * 0.5) + 0.05 * np.sin(7 * q_ - j)) * np.cos(q_) * 0.96], 1) for j, (y, r) in enumerate(zip(my, mr))])
mt = grid_mesh(Gm, closed=True); c_ = mt.P[mt.I].mean(1) - (MP + V(0, 60, 0)); g3 = mt.P[mt.I]; n_ = np.cross(g3[:, 1] - g3[:, 0], g3[:, 2] - g3[:, 0]); mt.I = mt.I[:, ::-1].copy() if (n_ * c_).sum() < 0 else mt.I; mt.N = np.float32(mt.N * np.sign((mt.N * (mt.P - (MP + V(0, 60, 0)))).sum(1, keepdims=True) + 1e-9)); holes = lambda P: line_distance(P, 2424, 2700, 2.0) < 24.0  # noqa: E731
low = box_uv(mt); hi_ = low.P[low.I].mean(1)[:, 1] > 168; add(rock, carve(cut_mesh(low, ~hi_), holes, 3), "#6a7ac0"); add(turf, cut_mesh(low, hi_), "#d8e8ff")
rm = mf.sphere(1.0, 26, 15); w_ = 1 + 0.05 * np.sin(rm.P[:, 0] * 7 + 1) + 0.05 * np.sin(rm.P[:, 1] * 6) + 0.05 * np.sin(rm.P[:, 2] * 8 + 2); rm.P = np.float32(rm.P * RR * w_[:, None] + RC); d_ = rm.P[:, [0, 2]] - MP[[0, 2]]; an_ = np.arctan2(d_[:, 0], d_[:, 1] / 0.96); rr_ = np.linalg.norm(d_ / [1, 0.96], axis=1); most = np.interp(rm.P[:, 1], my, mr) * (1 + 0.10 * np.sin(3 * an_ + np.interp(rm.P[:, 1], my, np.arange(9.0)) * 0.5) - 0.05) - 7.0; f_ = np.minimum(1, most / np.maximum(rr_, 1e-3)); print("  the cavern is pulled in by at most %.0f m to stay inside the mountain" % ((1 - f_) * rr_).max()); rm.P[:, [0, 2]] = np.float32(MP[[0, 2]] + d_ * f_[:, None]); rm.recompute_normals(smooth=True); rm = facing(rm, None); rm.flip(); rm = box_uv(rm); add(rock, carve(rm, lambda P: line_distance(P, 2424, 2662, 2.0) < 21.5, 3), "#8a5a8c")
CV0, CV1 = 2432.0, 2652.0
inside_ = lambda s: np.linalg.norm((t.at(s) - RC) / (RR * 0.97)) < 1         # noqa: E731
s_in = next(s for s in np.arange(2420, 2560, 1.0) if inside_(s)); s_out = next(s for s in np.arange(2700, 2560, -1.0) if inside_(s))
sleeve(rock, 2430, s_in + 20, 21.0, "#7a5a90", 12); sleeve(rock, s_out - 20, 2692, 21.0, "#7a5a90", 12)
print("  cavern from s %.0f to %.0f" % (s_in, s_out))
t.wall(2432, s_in + 19, r=18.5); t.wall(s_in + 19.5, s_out - 19.5, x0=-23.0, x1=23.0, y0=-12.0, y1=24.0); t.wall(s_out - 19, 2690, r=18.5)
for s in (2434.0, 2690.0):                                                   # lips of stone
    put(rock, tk.ring_pipe(30.0, 9.5, 26, 8), s, tint=("#7a6ab8", "#7a6ab8")[s > 2500], level=False, refine=False)
# the mouth of the mountain has eyes, brows and teeth
CM = 2434.0; F_ = t.frame(CM, True); mo = lambda x, y, z=0.0: t.at(CM) + F_ @ V(x, y, z)  # noqa: E731
for i, x in enumerate(np.linspace(-17, 17, 7)):
    h_ = 11 + 3 * math.cos(x / 9); add(rock, box_uv(moved(mf.cone(4.0, h_, 6, True), rx=180)).move(*mo(x, 25.5 - abs(x) * 0.35, -4)), "#c8d0ff", refine=False)
for sg in (-1, 1):
    prop([("glow", egg(9.0, 6.4, 3.0, 12, 7), "#ffb23a"), ("glow", egg(2.6, 6.0, 1.4, 8, 5).move(0, 0, -2.7), "#5a1a30"), ("rock", moved(mf.box(26, 6, 9, 1.0), 0, 6, 0, rz=-sg * 16), "#5a6ab0"), ("rock", box_uv(moved(mf.cone(8, 30, 6), sg * 14, 12, 2, rz=-sg * 24)), "#8a9ae0")], *mo(sg * 24, 44, 4), yaw=heading(CM), refine=False)
lamp(mo(0, 34, -26), "#ffb060", 1.3, 26, 90); lamp(mo(0, 4, -12), "#ff9a60", 1.0, 14, 50)

# ---- HOARD ROCK. Only as much of him as the cavern shows: head, neck, a hand, the end of the tail; the gold covers the rest
JS = 2545.0; HK = 11.0; YA = heading(JS) - 90.0; HA = kit.Actor.get("hoardrock"); JJ = HA.joint("jaw", "sleep", 0.5); Rh = tk.rot_euler(0, YA, 0)[:3, :3]; X0 = t.at(JS)
OFF = X0 - Rh @ (V(0, 0, 15.7) * HK); OFF[1] = 0.0                           # the line crosses 2 units in front of the joint of the jaw
hrow = lambda n, **k: place(actor("hoardrock", n, "sleep", 0.5, HK, lit=kit.TORCH, **k), OFF[0], 0, OFF[2], YA + 180)  # noqa: E731
lowr = hrow(1300, only=("jaw",), care={"jaw": 1.0}); P_ = lowr[0][1].P; near = line_distance(P_ * [1, 0, 1] + [0, X0[1], 0], JS - 40, JS + 40, 2.0) < 11.0; HY = X0[1] - 13.0 - P_[near][:, 1].max(); OFF[1] = HY
JW = OFF + Rh @ (V(*JJ) * HK)                                                # the joint in the world
up = actor("hoardrock", 3000, "sleep", 0.5, HK, only=("head",), without=("jaw", "glasses"), about=JJ, lit=kit.TORCH, care={"eyeL": 2.0, "eyeR": 2.0}); Pu = up[0][1].P.astype(float); Rw = tk.rot_euler(0, YA + 180, 0)[:3, :3]


def lowest(a):
    """How low the upper teeth hang over the way when the head is thrown back by a degrees."""
    R = Rw @ tk.rot_axis(V(1, 0, 0), a)[:3, :3]; W = Pu @ R.T + JW; k = (line_distance(W * [1, 0, 1] + [0, X0[1], 0], JS - 45, JS + 45, 2.0) < 7.5) & (np.linalg.norm(Pu, axis=1) > 1.4 * HK); return W[k][:, 1].min() - X0[1] if k.any() else 99.0


ang = np.arange(-75, 76, 1.0); low_ = np.array([lowest(a) for a in ang]); print("  jaw: joint %s, lowest teeth by angle: %s" % (np.round(JW, 1), " ".join("%d:%.0f" % (a, l) for a, l in zip(ang[::10], low_[::10]))))
sgn = 1 if low_[ang == 40][0] > low_[ang == -40][0] else -1; w_ = [(a, lowest(sgn * a)) for a in np.arange(5, 80, 1.0)]; A0 = next(a for a, l in w_ if l > -4.0); A1 = next((a for a, l in w_ if l > 11.5), 70.0); A0, A1 = 46.0, 71.0; print("  he snores between %.0f and %.0f degrees" % (A0, A1))
for r in lowr:
    add(KEY[r[0]], r[1].copy().move(0, HY, 0), refine=False, bake=False)
for r in hrow(1100, only=("neck3",), without=("head",)):
    add(KEY[r[0]], r[1].copy().move(0, HY, 0), refine=False, bake=False)
mid = sgn * (A0 + A1) / 2; amp_ = (A1 - A0) / 2; Rm = tk.rot_euler(0, YA + 180, 0)[:3, :3] @ tk.rot_axis(V(1, 0, 0), mid)[:3, :3]
near = line_distance((Pu @ (Rw @ tk.rot_axis(V(1, 0, 0), sgn * A0)[:3, :3]).T + JW) * [1, 0, 1] + [0, X0[1], 0], JS - 45, JS + 45, 2.0) < 7.5; near &= np.linalg.norm(Pu, axis=1) > 1.4 * HK; yb = Pu[near][:, 1].min(); zc = Pu[near][:, 2]; xc = np.abs(Pu[:, 0]).max()
snore = t.part(live(up), "swing", pivot=JW, world=True, axis=(1, 0, 0), a1=amp_, period=8, shapes=[tk.box((0, yb + 7.0, (zc.min() + zc.max()) / 2), (xc * 0.9, 7.0, (zc.max() - zc.min()) / 2 + 1))]); snore.rot = Rm
t.hazard("HE SNORES", JS, snore, sound="hz_sluice", reach=26, cue="hz_sluice", cue_beat=0.0); print("  his head is %.0f m wide, he is hit box %.0f..%.0f" % (2 * xc, zc.min(), zc.max()))
for i in range(3):                                                           # what he snores: low notes that climb out of his nose
    a = t.off(2516 + 3 * i, -12 + 3 * i, 20); P_ = np.array([a + V(5 * math.sin(u * 7 + i), 34 * u, 0) + t.right(2516) * (-22 * u) for u in np.linspace(0, 1, 7)] + [a - V(0, 60, 0)]); way = np.linalg.norm(np.roll(P_, -1, 0) - P_, axis=1).sum()
    t.mover(t.part(live(place(kit.note(i, 3.0 + 1.0 * i, ("#8ae8ff", "#c8a8ff", "#a8ffd8")[i]), yaw=heading(2516))), "path", path=P_, d1=way / 16.0, phase=-1.4 * i, period=16.0, window=(0.0, 16.0 * 44 / way), rot=(0, 0, 0)))
# gold: a floor, hills, heaps against the walls
a_ = np.arange(24) * TAU / 24; FY = JW[1] - 4 - 16.0
gf = np.stack([np.stack([RC[0] + RR[0] * rr * np.sin(a_), FY + 5 * np.sin(3 * a_ + rr * 5) * rr + (16 * rr ** 4 if rr > 0.8 else 0), RC[2] + RR[2] * rr * np.cos(a_)], 1) for rr in (0.02, 0.35, 0.68, 0.99)]); m = grid_mesh(gf, closed=True); m = facing(m, None); g3 = m.P[m.I]; m = facing(m, (0, 1, 0)); m.UV = np.float32(m.P[:, [0, 2]] * 0.9); add(hoard, m, "#ffcc50")
g_ = np.random.default_rng(31)
for i, (s, l, r, h) in enumerate(((2482, -34, 24, 26), (2498, 36, 28, 34), (2590, -40, 26, 26), (2606, 34, 22, 30), (2570, 52, 30, 44))):
    p = t.off(s, l, 0); prop(kit.heap(r, h, i, 14), p[0], FY - 2, p[2], refine=False)
    prop(kit.amp(13, 15, 8, (RED, TEAL, "#9a4ad8", "#e8a030", RED)[i], 1, 1), p[0] + g_.uniform(-6, 6), FY + h * 0.62, p[2] + g_.uniform(-6, 6), yaw=look_at_line((p[0], 0, p[2]), s - 20), roll=g_.uniform(-16, 16), refine=False, vis=600)
for i, (n_, u_, s, l, y, yw, k_, tr) in enumerate((("handL", 0.5, 2596, 30, 9, 40, 8.0, 900), ("tail5", 0.5, 2484, -30, 14, 200, 9.0, 700))):       # a hand he sleeps on, the end of his tail
    q = actor("hoardrock", tr, "sleep", u_, k_, only=(n_,), lit=kit.TORCH); c = q[0][1].P.mean(0); q = [(a, m.copy().move(*(-c)), col) for a, m, col in q]; p = t.off(s, l, 0); prop(q, p[0], FY + y, p[2], yaw=heading(s) + yw, bake=False)
for s, l, v, c, lv in ((2470, 0, 14, "#ffc060", 1.4), (2505, -22, 14, "#ff9a50", 1.5), (2530, 20, 20, "#ffd080", 1.5), (2560, -26, 14, "#ffb060", 1.5), (2590, 8, 18, "#ffc870", 1.4), (2620, 0, 12, "#ffa060", 1.2), (2520, 0, -12, "#ffd860", 1.2), (2575, 0, -12, "#ffd860", 1.2)):
    lamp(t.off(s, l, v), c, lv, 20, 80)
P_ = [RC + V(g_.uniform(-0.62, 0.62) * RR[0], RR[1] * 0.80, g_.uniform(-0.62, 0.62) * RR[2]) for _ in range(12)]; add(rock, kit.stalactites(P_, 22, 5, 4), "#9a6a9c", refine=False, vis=600)

# =============================================================================================== 9. home along the battlements, into the morning
W0, W1, WT, WW = 2724.0, 3452.0, -19.5, 13.5                                 # from, to, top below the line, half width
for sg in (-1, 1):
    m = t.loft(W0, W1, [(sg * WW, WT), (sg * (WW + 1.5), WT - 14), (sg * (WW + 3.0), -84)], step=26, closed=False, inside=sg < 0); add(ashlar, box_uv(facing(m, None)), "#8a86d0")
m = t.loft(W0, W1, [(WW, WT), (-WW, WT)], step=18, closed=False); m = facing(m, (0, 1, 0)); m.UV = np.float32(m.P[:, [0, 2]]); add(ashlar, m, "#b8a4d8")
e0 = t.loft(W0 - 0.1, W0 + 0.1, [(0, 0), (0, 1)], closed=False); del e0
mer = [m for s in np.arange(W0 + 4, W1, 12.5) for sg in (-1, 1) for m in (t.put(mf.box(3.0, 6.0, 6.4), s, sg * (WW - 0.6), WT, level=True),)]; mer = mf.concat(mer); q_ = mer.P[mer.I]; mer = cut_mesh(mer, np.cross(q_[:, 1] - q_[:, 0], q_[:, 2] - q_[:, 0])[:, 1] > -1.0); add(ashlar, box_uv(mer), "#c0b4f4", refine=False)      # nobody sees them from below
for end, s in ((0, W0), (1, W1)):
    ring_ = kit.ring_merlons(17.5, WT + 0.5, 10, 5, 5, 3); c = t.at(s); prop([("ashlar", kit.drum(19, -86, WT + 0.5, n=16), "#8a86d0"), ("ashlar", cut_mesh(ring_, ring_.P[ring_.I].mean(1)[:, 2] * (1, -1)[end] < 9.0), "#c0b4f4"), ("ashlar", mf.disc(19.0, 16).move(0, WT + 0.5, 0), "#b8a4d8")], c[0], c[1], c[2], yaw=heading(s))
gy_ = lambda p: min(height(p[0], p[2]), 6.0) - 3                             # noqa: E731


def tower_at(rows_of, s, lat, top, **k):
    """A tower beside the battlements: rows_of(h) -> prop h high; its top `top` above the line; it looks back at the pilot who comes."""
    p = t.off(s, lat, 0); y0 = gy_(p); prop(rows_of(p[1] + top - y0), p[0], y0, p[2], yaw=look_at_line((p[0], 0, p[2]), s - 50), **k); return p


def amp_tower(w, d, col, s, lat, top, rows=3, cols=1, phase=0.0, lampc="#ffb070"):
    """An amplifier as a tower; its upper cones pump on the beat."""
    p = t.off(s, lat, 0); y0 = gy_(p); hc = w / cols * rows * 1.02 + 0.2 * w; H = p[1] + top - y0; yaw = look_at_line((p[0], 0, p[2]), s - 50); cones = []; rows_ = place(kit.amp(w, hc, d, col, rows, cols, live_=cones), 0, H - hc, 0) + [("ashlar", kit.block(w * 0.94, H - hc, d * 0.94), "#8a86d0"), ("tin", kit.block(w * 1.08, 3.2, d * 1.08, y=H), GOLD), ("tin", box_uv(mf.concat([mf.box(4.0, 5.0, 3.0).move(x, H + 3.2, z) for x in np.linspace(-w / 2 + 2, w / 2 - 2, 4) for z in (-d / 2 + 1.5, d / 2 - 1.5)])), col)]
    prop(rows_, p[0], y0, p[2], yaw=yaw); q = place(place(cones, 0, H - hc, 0), p[0], y0, p[2], yaw); f = V(math.sin(math.radians(yaw)), 0, math.cos(math.radians(yaw)))
    t.mover(group(q, "pump", slide=-f, d0=0, d1=1.7, period=4, phase=phase)); lamp(V(p[0], p[1] + top - hc * 0.6, p[2]) - f * (d / 2 + 16), lampc, 1.35, 17, 70); return p


HEAD_ = lambda neck, w, col: (lambda h: kit.headstock(1.0, col, 11, h - 2.7 * w, w))  # noqa: E731
DRUM_ = lambda r, hd, col: (lambda h: [("ashlar", kit.drum(r * 0.90, 0, h - hd, n=16), "#8a86d0")] + kit.drumtower(r, h - hd, hd * 0.97, col, 16))  # noqa: E731
amp_tower(27, 20, RED, 2792, -40, 34, 3, 1, 0.0, "#ffb070"); tower_at(DRUM_(17, 26, TEAL), 2800, 40, 6)
tower_at(HEAD_(100, 13, "#9a4ad8"), 2872, 38, 72); tower_at(DRUM_(15, 22, "#e8a030"), 2880, -38, 2)
amp_tower(25, 18, "#7a4ae0", 2938, -36, 44, 3, 1, 2.0, "#ff90c0"); amp_tower(25, 18, TEAL, 2938, 36, 44, 3, 1, 0.0, "#ffc080")
tower_at(DRUM_(18, 28, RED), 3040, 42, 10); tower_at(HEAD_(100, 14, TEAL), 3096, -40, 80); amp_tower(30, 20, "#e8a030", 3150, 42, 30, 2, 1, 2.0, "#ffa0a8")
amp_tower(34, 20, RED, 3318, -44, 40, 2, 1, 0.0, "#ffb080"); tower_at(DRUM_(20, 28, "#9a4ad8"), 3330, 46, 14); tower_at(HEAD_(100, 13, RED), 3410, 40, 74); amp_tower(24, 18, TEAL, 3428, -38, 30, 2, 1, 2.0, "#ff9ab8")
for s in np.arange(2716, 3440, 48.0):                                        # torches on the wall
    near_ = min(t.gates, key=lambda g: abs(g - s)); s = s if abs(s - near_) > 13 else near_ + (13 if s >= near_ else -13)
    for sg in (-1, 1):
        p = t.off(s, sg * (WW + 4.4), WT + 3); prop([("planks", mf.cylinder(0.8, 9, 6), "#a8643a"), ("planks", mf.box(5, 1.2, 1.2).move(-sg * 2.4, 2, 0), "#a8643a"), ("flat", mf.lathe([(0.9, 8), (2.2, 10.5), (1.6, 10.6)], 8), GOLD)] + place(kit.fire(8.0), 0, 9.5, 0), *p, yaw=heading(s), vis=500)
    lamp(t.off(s, 0, WT + 13), "#ff9a50", 1.2, 13, 50)

# sofas come over the wall, one every four beats
FS = 2836.0; P_ = np.array([t.off(FS, x, y) for x, y in [(62 - 124 * u, 26 * 4 * u * (1 - u) - 25.5) for u in np.linspace(0, 1, 15)] + [(-62, -46), (-30, -60), (30, -60), (62, -46)]]); way = np.linalg.norm(np.roll(P_, -1, 0) - P_, axis=1).sum(); D1 = way / 12.0
t.hazard("FLYING SOFAS", FS, [t.part(live(place(kit.sofa((RED, TEAL, "#e8a030")[i], 1.55), roll=(12, -18, 24)[i])), "path", path=P_, d1=D1, phase=4.0 * i, shapes=[tk.capsule((-3.4, -1, 0), (3.4, -1, 0), 4.2)]) for i in range(3)], sound="hz_roller", reach=8, cue="", cue_beat=0.0)
for sg, s in ((1, FS - 4),):
    p = t.off(s, 62, 0); prop([("ashlar", kit.drum(17, 0, 60, n=14), "#8a86d0"), ("ashlar", kit.ring_merlons(15.6, 60, 9, 4.6, 4.4, 3), "#c0b4f4"), ("ashlar", mf.disc(16.6, 14).move(0, 59.6, 0), "#b8a4d8")], p[0], p[1] - 26 - 60, p[2])
    prop(actor("catapult", 900, "do_lob", 0.4, 12.5, lit=kit.DAYBREAK, care={"chead": 3}), p[0] + 2, p[1] - 26, p[2], yaw=heading(s) + 60, bake=False, vis=700)

# the axe of axes hangs between two amplifiers
AX = 2934.0; L_ = 36.0
half = [(0.6, 4), (7, 11.5), (11.5, 10.5), (13.6, 0), (11.5, -10.5), (7, -11.5), (0.6, -4)]; blade = half + [(-x, y) for x, y in reversed(half)]
axe = [("tin", box_uv(both(plate(blade, 0.0), 1.6)), "#d8e4ff"), ("flat", both(plate([(x * 1.10, y * 1.09) for x, y in blade], 0.0), 0.7), "#3a2a7a"), ("planks", box_uv(mf.box(3.0, L_ + 14, 2.6).move(0, -14, 0)), "#c8643a"), ("glow", struts([(x, -10, -1.6) for x in (-0.8, 0, 0.8)], [(x, L_, -1.6) for x in (-0.8, 0, 0.8)], 0.14, 3), "#8affea"), ("flat", mf.concat([cbox(3.4, 0.6, 3.2).move(0, y, 0) for y in (15, 19, 22.5, 25.5, 28, 30)]), GOLD), ("pics", mf.concat([pic("face0", 13, 9.6, 0, 0).move(0, 0, -1.65), pic("face0", 13, 9.6, 0, 0, front=1).move(0, 0, 1.65)]), 1.0), ("flat", mf.torus(3.0, 0.9, 12, 5).rotate(90, 0, 0).move(0, L_ + 2, 0), GOLD)]
axe = [(a, m.copy().move(0, -L_, 0), c) for a, m, c in axe]
t.wall(2920, 2950, x0=-22.0, x1=22.0, y0=-17.0, y1=34.0)
t.hazard("AXE OF AXES", AX, t.part(live(axe), "swing", AX, 0.0, L_ + 1.0, level=True, axis=(0, 0, 1), a1=44.0, period=8, shapes=[tk.capsule((-6.5, -L_, 0), (6.5, -L_, 0), 7.6), tk.capsule((0, -L_ + 8, 0), (0, 0, 0), 1.4)]), sound="hz_animatronic", reach=5, cue="", cue_beat=0.0)
p0 = t.off(AX, -30, L_ + 3); p1 = t.off(AX, 30, L_ + 3); add(tin, box_uv(kit.logs([p0], [p1], 2.4)), "#ffcf5a", refine=False)

# two sticks as long as a tree play a drum on the wall: left, right
DS = 3232.0
c = t.off(DS, 0, WT); prop(kit.drumtower(12.0, 0, 6.5, "#e8a030", 20, lugs=10), c[0], c[1], c[2], yaw=heading(DS))
for i, sg in enumerate((-1, 1)):
    st = place(kit.stick(39.0, 2.0, ("#ffb45a", "#ff8a5a")[i]), 0, 0, 0); ang_ = math.degrees(math.atan2(24.0 - 2.5, 33.0)); s = DS + 5 * sg
    globals().setdefault("STICKS_", []).append(t.part(live(st), "strike", s, sg * 24.0, 20.0, level=True, axis=(0, 0, 1), a0=sg * 52.0, a1=sg * (180 - ang_), period=4, phase=2.0 * i, shapes=[tk.capsule((0, 2, 0), (0, 38, 0), 2.2)]))
    prop([("tin", mf.sphere(3.4, 10, 7), "#ffcf5a"), ("ashlar", kit.block(9, 70, 9, y=-72), "#8a86d0"), ("ashlar", kit.block(11, 3, 11, y=-4), "#c0b4f4")], *t.off(s, sg * 27.0, 20.0), yaw=heading(s))
t.hazard("DRUM STICKS", DS, STICKS_, sound="hz_crusher", reach=8, cue="hz_crusher", cue_beat=1.0)  # noqa: F821

# runes go up as fireworks, straight through the way
FW_ = 3340.0; rows = []
for i, x in enumerate((0.0, -10.5, 10.5)):
    P_ = [t.off(FW_, x, y) for y in (-17, 0, 20, 45, 70)] + [t.off(FW_, x + (20 if x >= 0 else -20), y) for y in (70, 20, -17)]; P_ = np.array(P_); way = np.linalg.norm(np.roll(P_, -1, 0) - P_, axis=1).sum(); c = ("#ffe07a", "#ff7ac0", "#7affd8")[i]
    m = [("glow", moved(kit.rune(i, 3.6, 0.13), rx=0, rz=0), "#fff6d0"), ("glow", facing(mf.lathe([(0.1, -22), (1.0, -8), (1.9, -3), (0.1, 0)], 7), None).move(0, -2.0, 0), c)]; m = [(a, moved(q, rx=90), col) for a, q, col in m]
    rows.append(t.part(live(m), "path", path=P_, d1=way / 8.0, phase=-2.6 * i, period=8.0, window=(0.0, 8.0 * 87 / way), rot=(0, 0, 0), shapes=[tk.capsule((0, 0, -7), (0, 0, 1), 2.6)]))
    g_ = np.random.default_rng(i); burst = [("glow", mf.concat([kit.rune(j, 5.0, 0.12).move(17 * math.cos(q), 17 * math.sin(q), 0) for j, q in enumerate(np.arange(7) * TAU / 7)] + [struts([(6 * math.cos(q), 6 * math.sin(q), 0) for q in np.arange(14) * TAU / 14], [(26 * math.cos(q), 26 * math.sin(q), 0) for q in np.arange(14) * TAU / 14], 0.4, 3)]), c)]
    b0 = 8.0 * 87 / way; t.mover(t.part(live(burst), "hold", FW_, x * 2.2, 76.0, level=True, phase=-2.6 * i, period=8.0, window=(b0, b0 + 1.6)))
    prop([("tin", kit.drum(2.6, 0, 5, n=10), (RED, TEAL, "#e8a030")[i]), ("flat", mf.disc(2.6, 10).move(0, 5.0, 0), INK)], *t.off(FW_, x, WT), yaw=0)
t.hazard("RUNE ROCKETS", FW_, rows, sound="hz_lightning", reach=3, cue="", cue_beat=0.0)

# ---- the castle inside the wall: more towers, a roof over the shaft of the mine
bx_ = kit.block(118, 78, 66, 172, -8, 517); in_h = lambda P: np.hypot(P[:, 0] - HC[0], P[:, 2] - HC[2]) < 98.0  # noqa: E731
add(tin, carve(bx_, lambda P: in_h(P) | (line_distance(P, 634, 822) < 28.5), 4), "#7a4ae0"); add(tin, box_uv(mf.concat([mf.box(70, 4, 70).move(198, 69, 517)])), "#ffcf5a", refine=False)
for yaw, x, z, w in ((0, 182, 483.5, 84), (180, 172, 550.5, 100)):
    for i in range(2):
        prop([("grille", box_uv(plate([(-20, 0), (20, 0), (20, 40), (-20, 40)], -0.6)), "#e8c890"), ("pics", kit.dish("cone", 18.0).move(0, 20, -1.2), 1.0), ("flat", facing(tk.ring_pipe(18.4, 1.4, 24, 5).move(0, 20, -1.2), None), INK)], x + (i - 0.5) * w * 0.5, 20, z, yaw=yaw)
for x, z, kind, a, b, c, yaw in ((-92, 492, "drum", 26, 74, TEAL, 0), (-70, 590, "head", 15, 120, "#e8a030", 20), (10, 600, "drum", 22, 58, "#9a4ad8", 0), (112, 610, "head", 14, 104, RED, -10), (240, 420, "drum", 24, 66, "#e8a030", 0), (206, 350, "head", 14, 96, TEAL, -30), (300, 470, "drum", 20, 50, RED, 0), (-104, 372, "amp", 40, 66, "#9a4ad8", 20)):
    y0 = height(x, z) - 4
    prop({"drum": lambda: [("ashlar", kit.drum(a * 0.9, 0, b * 0.5, n=12), "#8a86d0")] + kit.drumtower(a, b * 0.5, b * 0.5, c, 14), "head": lambda: kit.headstock(1.0, c, 11, b, a), "amp": lambda: kit.amp(a, b, a * 0.7, c, 3, 2)}[kind](), x, y0, z, yaw=yaw)
for A, B in (((-92, 492), (-70, 590)), ((-70, 590), (10, 600)), ((10, 600), (112, 610)), ((206, 350), (240, 420)), ((240, 420), (300, 470)), ((40, 352), (206, 350)), ((-104, 372), (-92, 492)), ((-158, 372), (-104, 372))):      # walls between them
    A, B = V(A[0], 0, A[1]), V(B[0], 0, B[1]); L_ = np.linalg.norm(B - A); yw = math.degrees(math.atan2((B - A)[0], (B - A)[2])); c = (A + B) / 2; add(ashlar, box_uv(moved(mf.box(9, 34, L_), c[0], -4, c[2], ry=yw)), "#8a86d0", refine=False); add(ashlar, kit.merlons(A + V(0, 30, 0), B + V(0, 30, 0), 6, 6, 9.4, 6.5), "#c0b4f4", refine=False)

# =============================================================================================== 10. round the drum kit and home over the bridge
DK = V(-85.0, -10.0, -190.0); KK = 34.0; DY_ = 40.0
prop([("rock", box_uv(mf.lathe([(60, -30), (54, -12), (47, -3), (44, 0), (0.05, 0.5)], 20)), "#6a7ac0"), ("tin", mf.lathe([(41, 0), (43, 1.0), (43, 5), (40, 6)], 26), "#ffcf5a"), ("planks", box_uv(facing(mf.disc(40.5, 26).move(0, 5.8, 0), (0, 1, 0))), "#c8643a")], *DK)
kr = lambda n, u, **k: place(actor("drumkit", n, "play", u, KK, lit=kit.DAYBREAK, **k), DK[0], DK[1] + 5.8, DK[2], DY_)  # noqa: E731
arms = tuple(b for b in ("arm0L", "arm0R"))
for r in kr(2900, 0.0, without=arms, care={"kit": 1.0, "eyeL": 2.0, "eyeR": 2.0}):
    add(KEY[r[0]], r[1], refine=False, bake=False)
for f in range(4):
    t.mover(group(kr(400, (f + 0.5) / 4, only=arms), "hold", period=2.0, window=(0.5 * f, 0.5 * f + 0.5)))
for a, c in ((200, "#ff8ab8"), (320, "#ffc070"), (80, "#8ad8ff")):
    p = DK + V(62 * math.sin(math.radians(a)), 52, 62 * math.cos(math.radians(a))); lamp(p, c, 1.3, 26, 90)


def longship(col, sail, k=1.0):
    """A ship with a dragon's head, shields along its side and a sail."""
    z = np.linspace(-30, 30, 9); w = 7.5 * np.sqrt(np.maximum(0.0004, 1 - (z / 30.0) ** 2)); y = 3.0 + 7.0 * (np.abs(z) / 30) ** 2.6; q = np.radians(np.linspace(-90, 90, 7)); G = np.stack([np.stack([wi * np.sin(q), yi - (yi + 4.0) * np.cos(q) ** 0.8, np.full(7, zi)], 1) for zi, wi, yi in zip(z, w, y)]); hull = grid_mesh(G, out=(G - [0, 6, 0]).reshape(-1, 3)); top = grid_mesh(G[:, [0, 6]], out=np.tile([0, 1.0, 0], (18, 1)))
    out = [("planks", facing(hull, None), col), ("planks", facing(top, (0, 1, 0)).move(0, -0.05, 0), "#8a4a3a"), ("planks", mf.cylinder(0.7, 40, 6), "#a8643a"), ("pics", both(pic(sail, 26, 24, 0, 25), 0.2).move(0, 0, -1), 1.0), ("planks", kit.logs([(-14, 37.5, -1)], [(14, 37.5, -1)], 0.6), "#a8643a")]
    return place(out + place(kit.prow(29.0, col), 0, -7, -27) + [("pics", mf.concat([moved(kit.dish("shield%d" % (i % 4), 2.7, 0.10), sg * (7.7 * math.sqrt(1 - (zz / 31) ** 2) + 0.6), 4.4, zz, ry=-90 * sg) for i, zz in enumerate(np.linspace(-20, 20, 6)) for sg in (-1, 1)]), 1.0)], k=k)


for i, (x, z, yaw, col, sail) in enumerate(((-104, 24, 200, TEAL, "tapestry"), (72, -120, 150, RED, "tapestry"))):
    c = V(x, LAKE + 1.5, z); t.mover(group(place(longship(col, sail, 1.25), *c, yaw), "swing", centre=c, axis=(math.sin(math.radians(yaw)), 0, math.cos(math.radians(yaw))), a1=5.0, period=8, phase=2.0 * i))

# ---- the south shore: a knight of stone as tall as a hill plays to the morning; the whole camp has come
KS = V(-128.0, 0, -470.0); KG = 74.0; y0 = LAKE - 12.0; HJ = kit.Actor.get("knight_a").joint("head", "do_trick", 0.4)
STONE_L = ("#9a88e0", "#ffe0d8", (0.45, 0.45, -0.77), 0.75)
prop(actor("knight_a", 1500, "do_trick", 0.4, KG, without=("head",), lit=STONE_L), KS[0], y0, KS[2], yaw=180, bake=False)
t.mover(t.part(live(actor("knight_a", 700, "do_trick", 0.4, KG, only=("head",), about=HJ, lit=STONE_L)), "strike", pivot=V(KS[0], y0, KS[2]) + V(HJ[0], HJ[1], HJ[2]) * KG, rot=(0, 180, 0), world=True, axis=(1, 0, 0), a0=10.0, a1=-26.0, period=4)); RANGE[id(t.movers[-1])] = 1200.0
for i, (x, z, r) in enumerate(((-300, -330, 19), (-342, -404, 23), (-216, -520, 20), (-40, -512, 22), (34, -440, 18), (74, -372, 21), (-262, -372, 15), (96, -290, 17))):      # the camp has come over the water: tents on drums that float, a lamp on each
    prop([("tin", kit.drum(r, 0, 6.4, n=12), TC_[(i + 1) % 5]), ("flat", mf.lathe([(r * 1.05, 5.4), (r * 1.05, 7.0), (0.05, 7.1)], 12), "#f2dcb0")] + place(kit.tent(r * 0.80, r * 1.35, TC_[i % 5], flag=TC_[(i + 3) % 5]), 0, 7.2, 0), x, LAKE - 2.0, z, yaw=17 * i); lamp((x, LAKE + 16, z + r + 8), "#ffb060", 1.2, 14, 60)
for i, (x, z, r) in enumerate(((-238, -40, 20), (-286, -96, 24), (-246, -150, 17), (-300, -196, 22), (-250, -236, 19), (-322, -20, 21))):      # and the west meadow is full of those who sleep late
    prop(kit.tent(r, r * 1.5, TC_[(i + 2) % 5], flag=TC_[i % 5]), x, height(x, z) - 0.6, z, yaw=23 * i); lamp((x + 26, height(x, z) + 9, z), "#ff9a4a", 1.1, 16, 60)
    if i % 2 == 0:
        prop(kit.fire(12.0), x + 28, height(x, z), z, vis=700)
for i, (x, z, w, h, c) in enumerate(((-262, -430, 46, 70, RED), (-40, -430, 46, 70, TEAL), (-300, -470, 40, 100, "#9a4ad8"), (0, -470, 40, 100, "#e8a030"))):       # his amplifiers
    p = V(x, height(x, z) - 3, z); yw = look_at_line((x, 0, z), 3400); cones = []; prop(kit.amp(w, h, 26, c, 2 if i < 2 else 3, 1, live_=cones), *p, yaw=yw); f = V(math.sin(math.radians(yw)), 0, math.cos(math.radians(yw))); t.mover(group(place(cones, *p, yw), "pump", slide=-f, d0=0, d1=2.4, period=4, phase=2.0 * (i % 2)))

# =============================================================================================== 11. rings, gold, pedals, warps, words
ends = [("flat", egg(1.5, 1.5, 2.0, 10, 6).move(sg * 2.6, 16.6, 0), GOLD) for sg in (-1, 1)] + [("flat", moved(mf.cone(0.8, 4.4, 6, True), sg * 4.0, 17.2, 0, rz=-sg * 38), BONE) for sg in (-1, 1)]
t.ring_art([(flat, tk.ring_pipe(16.4, 0.95, 44, 6), "#4a3a8a"), (flat, octa([(17.15 * math.cos(a), 17.15 * math.sin(a), sg * 0.45) for a in np.arange(24) * TAU / 24 + 0.13 for sg in (-1, 1)], 0.55), "#aeb8f4")] + [(flat, m, c) for _, m, c in ends] + [(flat, mf.concat([moved(cbox(2.6, 2.2, 2.2), 16.4 * math.cos(a), 16.4 * math.sin(a), 0, rz=math.degrees(a)) for a in np.radians((0, 180, 225, 315))]), GOLD), (glow, tk.ring_pipe(15.24, 0.27, 48, 4), NEON)])
t.gold_art([(flat, tk.ring_pipe(7.95, 0.62, 30, 6), tk.rgb("#e0a020") * 1.35), (flat, octa([(7.95 * math.cos(a), 7.95 * math.sin(a), sg * 0.5) for a in np.arange(14) * TAU / 14 for sg in (-1, 1)], 0.42), "#fff0b0"), (glow, tk.ring_pipe(7.35, 0.17, 32, 4), "#ffd23a"), (flat, octa([(8.9 * math.cos(a), 8.9 * math.sin(a), 0) for a in np.arange(6) * TAU / 6 + 0.26], 0.8), RED)])
t.radius(2440, 2660, 11.5); t.radius(1870, 2262, 14.0)
for s, lat, v in GOLDS:
    t.gold(s, lat, v)
for s in PEDALS:
    t.pedals(s)
t.warp(3712, 3896); t.warp(3002, 3190); t.warp(1690, 1870); t.warp(2215 + 90, 2425) if False else None
for s, snd, w in MOMENTS:
    t.moment(s, snd, w)
FAR.update({"PORTCULLIS": 420.0, "TONE ARM": 420.0, "ANVILS": 460.0, "GOLD POUR": 460.0, "SCISSORS": 520.0, "ORGAN PIPES": 620.0, "FLAPPING BOOKS": 420.0, "SPELLING BEES": 420.0, "HE SNORES": 460.0, "TOLL BARRIER": 700.0})
# runes burst over the lake at the start and over the wall
for i, (x, y, z, r) in enumerate(((-120, 128, 90, 24), (118, 150, 150, 28), (-30, 170, 300, 30), (-250, 140, -40, 26), (60, 140, -150, 26))):
    c = ("#ffe07a", "#ff7ac0", "#7affd8", "#8ab8ff", "#ffa05a")[i]; yaw = look_at_line((x, y, z), 0 if z > 0 else 3560)
    for k_, (q0, w) in enumerate(((0.55, (0.0, 1.0)), (1.0, (1.0, 3.0)))):
        b = [("glow", mf.concat([kit.rune(j, r * 0.17, 0.12).move(r * q0 * math.cos(q), r * q0 * math.sin(q), 0) for j, q in enumerate(np.arange(6) * TAU / 6)] + [struts([(r * q0 * 0.3 * math.cos(q), r * q0 * 0.3 * math.sin(q), 0) for q in np.arange(9) * TAU / 9 + 0.2], [(r * q0 * 0.85 * math.cos(q), r * q0 * 0.85 * math.sin(q), 0) for q in np.arange(9) * TAU / 9 + 0.2], 0.35, 3)]), c)]
        t.mover(t.part(live(b), "hold", pivot=(x, y, z), rot=(0, yaw, 0), world=True, period=8.0, phase=-1.7 * i, window=w)); RANGE[id(t.movers[-1])] = 800.0

# =============================================================================================== build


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


def ledger(top=60):
    """Where the bytes go (72 a vertex, 12 a triangle)."""
    n = {}; cost = lambda m: (m.nv * 72 + m.nt * 12) / 1024.0                 # noqa: E731
    for it in t.items:
        q = COUNT.get(id(it), 0); a = n.setdefault(q, [0, 0]); a[0] += cost(it.mesh); a[1] += it.mesh.nt
    for p in t._parts():
        q = PARTS.get(id(p), 0); a = n.setdefault(q, [0, 0]); a[0] += sum(cost(m) for _, m in p.meshes); a[1] += sum(m.nt for _, m in p.meshes)
    src = open(__file__).read().split("\n"); print("  still %d triangles, moving %d, %.1f MB; by line (KB, triangles):" % (sum(it.mesh.nt for it in t.items), sum(m.nt for p in t._parts() for _, m in p.meshes), sum(a[0] for a in n.values()) / 1024)); print("\n".join("    %5.0f %6d  %d %s" % (v[0], v[1], q, src[q - 1].strip()[:110]) for q, v in sorted(n.items(), key=lambda r: -r[1][0])[:top]))


def debug_snore():
    p, c = snore, V(0, 0, 0)
    for b in (0, 2, 4, 6):
        pos, R = p.pose(b); q = (X0 - pos) @ R; print("    beat %d: the line is at %s, box %s +- %s" % (b, q.round(1), np.round(p.shapes[0]["a"], 1), np.round(p.shapes[0]["b"], 1)))


def who(spots):
    """What stands next to the line at these places."""
    b = t._solid_bvh(); its, ends = SOLID; src = open(__file__).read().split("\n"); a = np.arange(48) * TAU / 48
    for s in spots:
        F = t.frame(s); D = F[:, 0][None] * np.cos(a)[:, None] + F[:, 1][None] * np.sin(a)[:, None]; d, tri, _, _ = b.intersect(np.repeat(t.at(s)[None], 48, 0), D, 60.0); d = np.where(tri >= 0, d, 1e9); seen = {}
        for k in np.argsort(d)[:14]:
            if d[k] < 24:
                q = its[int(np.searchsorted(ends, tri[k], "right"))]; seen.setdefault(COUNT.get(id(q), 0), (d[k], math.degrees(a[k]), q.mat.name))
        print("    who %.0f: " % s + "; ".join("%.1f m at %.0f deg %s line %d %s" % (v[0], v[1], v[2], n, src[n - 1].strip()[:70]) for n, v in list(seen.items())[:3]))


def pick(spots):
    """Which item lies under a point of a picture: s:lat:vert:right:up:x:y with x, y from 0 to 1."""
    b = t._solid_bvh(); its, ends = SOLID; src = open(__file__).read().split("\n")
    for k in spots:
        v = [float(x) for x in k.split(":")]; F = t.frame(v[0]); a, c = math.radians(v[3]), math.radians(v[4]); f = F @ V(math.sin(a) * math.cos(c), math.sin(c), math.cos(a) * math.cos(c)); r = tk.unit(np.cross(UPR, f)); u = np.cross(f, r); h = math.tan(math.radians(38)); e = t.off(v[0], v[1], v[2] + 0.8); d = tk.unit(f + r * (2 * v[5] - 1) * h * 16 / 9 + u * (1 - 2 * v[6]) * h); dd, tri, _, _ = b.intersect(e[None], d[None], 2000.0); out = []
        if tri[0] >= 0:
            q = its[int(np.searchsorted(ends, tri[0], "right"))]; n = COUNT.get(id(q), 0); out.append("%.0f m %s line %d %s" % (dd[0], q.mat.name, n, src[n - 1].strip()[:90])); hit = e + d * dd[0]; j = int(np.argmin(np.linalg.norm(t.at(SG) - hit, axis=1))); out.append("near s %.0f, %.1f m off" % (SG[j], np.linalg.norm(t.at(SG[j]) - hit)))
        print("    pick %s: " % k + "; ".join(out))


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


TOP = 3500 + sum(it.mesh.nt for it in t.items)
MEDALS = dict(bronze=90.0, silver=80.5, gold=72.0, raceGold=230.5)                                                                # seconds, from the engine run


def medals():
    """Measured medal times instead of the kit's guess from the lap length."""
    if MEDALS is None:
        return
    path = os.path.join(t.out, "track.json"); d = json.load(open(path)); m = dict(MEDALS); d["raceGold"] = m.pop("raceGold"); d["medals"] = m; json.dump(d, open(path, "w"), separators=(",", ":"))


def as_the_game():
    """--real: the pictures hide the backs of one-sided faces as the game does (else they are pink)."""
    from mapforge.raycast import BVH
    L = tk.Look; render, moving = L.render, L._moving

    def front(self, S, o):
        if S is None:
            return None
        f = S["P"][S["I"]].astype(float); two_ = np.array([r["cull"] == 2 for r in self.rows])[S["M"]]; k = two_ | ((np.cross(f[:, 1] - f[:, 0], f[:, 2] - f[:, 0]) * (f[:, 0] - o)).sum(1) <= 0); R = dict(S, I=S["I"][k], M=S["M"][k]); R["b"] = BVH(R["P"][R["I"]]); return R

    def seen(self, shot, *a, **k):
        o = np.array(shot["position"], float); keep = self.still; self.still = [front(self, S, o) for S in keep]; self._moving = lambda time_: [front(self, S, o) for S in moving(self, time_)]
        try:
            return render(self, shot, *a, **k)
        finally:
            self.still = keep; del self._moving
    L.render = seen


def pictures_of(args):
    ss_ = 1 if "--quick" in args else 2
    for q in [a for a in args if a.startswith("--at=")]:                     # --at=640,1200:0:0:40  full-size pictures: s : lat : vert : degrees to the right : degrees up : seconds after GO
        for k in q[5:].split(","):
            v = [float(x) for x in k.split(":")]; tm = v[5] if len(v) > 5 else v[0] / 46.0; v += [0.0] * 5; F = t.frame(v[0]); a, b = math.radians(v[3]), math.radians(v[4]); e = t.off(v[0], v[1], v[2] + 0.8); t.shot("at-%s" % k.replace(":", "_"), e, e + F @ V(math.sin(a) * math.cos(b), math.sin(b), math.cos(a) * math.cos(b)) * 20, t=tm, W=1600, H=900, ss=ss_)
    for q in [a for a in args if a.startswith("--eye=")]:                    # --eye=name:x:y:z:lookx:looky:lookz[:fov[:time]]
        for k in q[6:].split(","):
            v = k.split(":"); w = [float(x) for x in v[1:]]; t.shot("eye-" + v[0], w[:3], w[3:6], w[6] if len(w) > 6 else 60, w[7] if len(w) > 7 else 10.0, 1500, 950, ss_)


for h in t.hazards:                                                          # how far away moving things are drawn
    for p in h["parts"]:
        RANGE[id(p)] = FAR.get(h["name"], 900.0)
for p in t.movers:
    P = np.concatenate([m.P for _, m in p.meshes]); RANGE[id(p)] = RANGE.get(id(p)) or float(np.clip(20.0 * np.linalg.norm(P.max(0) - P.min(0)), 300.0, 800.0))
if __name__ == "__main__":
    its = [it for it in t.items if not it.soft]; SOLID = its, np.cumsum([it.mesh.nt for it in its]); fit_walls(); t.build(triangles=TOP); ledger(); medals()
    if "--look" not in sys.argv:                                             # --look: pictures only, no rules checked
        t.check(); wall_faults()
    for q in [a for a in sys.argv if a.startswith("--who=")]:
        who([float(x) for x in q[6:].split(",")])
    for q in [a for a in sys.argv if a.startswith("--pick=")]:
        pick(q[7:].split(","))
    if "--snore" in sys.argv:
        debug_snore()
    if "--real" in sys.argv:
        as_the_game()
    pictures_of(sys.argv)
    if "--fly" in sys.argv:
        t.fly(24, W=640, H=400); t.overview()
    for q in [a for a in sys.argv if a.startswith("--to=")]:                 # --to=<project>: install into another copy of the game (a test copy)
        tk.GAME = q[5:]; tk.TRACKS = os.path.join(tk.GAME, "Assets/StreamingAssets/PlayableR23/Tracks"); t.install()
    if "--install" in sys.argv:
        t.install()
