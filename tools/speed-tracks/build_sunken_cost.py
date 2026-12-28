"""SUNKEN COST: a lap under the sea. Between two half buried grand pianos whose lids clap, through a forest of cassette tape, by a torn hole into a drowned liner,
down its grand staircase, over the ballroom where jellyfish waltz under a swinging chandelier, out by a porthole as big as a house, over the edge of the trench
beside BIG WALTER, into THE ANGLER (he is hungry, there is a disco in him) and out by his gill, up the wall of sound, across the jelly disco, home through a storm of cutlery."""
import json
import math
import os
import sys

import numpy as np

import trackkit as tk
from trackkit import V, mf, moved

BPM = 138
t = tk.Track("sunken-cost", "SUNKEN COST", song="sunken_cost", bpm=BPM, tagline="a hungry flooded ballroom", far=1200)
LINE_Y, SHIP_Y, DEEP_Y = 27.0, 17.0, -135.0                                  # height of the start, of the ballroom line, of the line on the trench floor

# =============================================================================================== the line
pen = t.pen(0, LINE_Y, 0, heading=0)
pen.straight(150, 0).mark("beach")                                           # under the pier, over the sand
pen.arc(140, 34, 0).arc(140, -62, 2).mark("forest").arc(140, 40, 4).straight(90, 3).arc(130, -36, 0).mark("reels").arc(120, 104, 2)      # the weave through the tape
pen.straight(46, 0).mark("tear").arc(92, 40, -1).mark("lobby").straight(20, -1)
pen.straight(74, 14.0 - 34.0 + 3).mark("ballroom").straight(196, 0).mark("porthole")       # down the stairs, over the dance floor
pen.straight(30, -4).straight(24, -14).straight(158, -132).straight(26, -12).mark("bottom")
pen.go(748, DEEP_Y, 330, 180, r=112).mark("lure").straight(196, 0).mark("lips")
pen.straight(108, 3).mark("belly").arc(76, 62, 4).mark("gill").straight(30, 6)
pen.arc(150, 34, 34).arc(150, -66, 74).arc(150, 40, 56).mark("reef_top").straight(30, 12).mark("jelly")
pen.arc(130, -48, 6).straight(150, 0).mark("cutlery")                        # over the dance floor, then right round through the storm of forks
pen.arc(116, 40, 10).mark("storm").go(0, LINE_Y, -205, 0, r=112).mark("home").straight(205, 0)
pen.pts.pop()
t.line(pen, round_y=17.0)
S, L = t.s, t.length


def line_report():
    p, T = t.P, t.T; a, b = T[(np.arange(t.n) - 8) % t.n], T[(np.arange(t.n) + 8) % t.n]; rad = 16 / np.maximum(np.arccos(np.clip((a * b).sum(1), -1, 1)), 1e-5)
    print("tightest %.1f at %d, steepest %.1f down, %.1f up" % (rad.min(), rad.argmin(), np.degrees(np.arcsin(T[:, 1])).min(), np.degrees(np.arcsin(T[:, 1])).max()))
    for i, j in tk._runs(rad < 60):
        print("  tight %d-%d %.0f" % (i, j, rad[i:j + 1].min()))
    q = np.arange(0, t.n, 4); P = p[q]
    for i, s in enumerate(q):
        g = np.abs(q - s); g = np.minimum(g, L - g); d = np.linalg.norm(P - P[i], axis=1); d[g < 140] = 1e9
        if d.min() < 60 and i % 6 == 0:
            print("  near", s, int(q[d.argmin()]), d.min().round(1))
    for k, v in sorted(t.marks.items(), key=lambda q: q[1]):
        print("  %-10s %5.0f" % (k, v), t.at(v).round(0), "heading %.0f" % (math.degrees(math.atan2(*t.fwd(v)[[0, 2]])) % 360))
    t.plan()


if "--line" in sys.argv:
    line_report(); sys.exit()

import sunken_cost_art as art                                                # noqa: E402
from sunken_cost_art import AQUA, BRASS, CORAL, CREAM, DEEP, GOLD, INK, LEMON, MINT, NAVY, PINK, PLUM, RED, ROSE, SAND, TEAL, VIOLET, WINE  # noqa: E402,F401
import sunken_cost_kit as kit                                                # noqa: E402
from sunken_cost_kit import actor, both, carve, cbox, facing, grid_mesh, ink, inked, octa, path_bar, pic, pipe_along, place, plate, ribbon, sag, shell, struts, two, upright  # noqa: E402,F401

UPR, TAU = V(0, 1, 0), 2 * math.pi
kit.see_like_the_game("--magenta" in sys.argv)
# =============================================================================================== air, light, materials
SKY = os.path.join(tk.STAGE, t.slug, "sky-%s.png" % art.rev(art.sky))
if not os.path.exists(SKY):
    art.sky(SKY)
FOG = "#0a4468"
t.sky("#8fece0", "#1f8a9c", "#0c3a58", light=0.62, floor=(0.16, 0.21, 0.27), panorama=SKY); t.fog(FOG, 0.0019); t.sun(215, 62, "#e8ffe8", 0.95, glow=0.0); t.racers_light("#a8f0e8", "#5fa8b8", "#3a5a78", 0.9)
t.cell = 520.0; t.exposure = 1.0; t.par = 41.0; t.roof = 170.0
t.gate_colour, t.gate_dark, t.gold_colour = "ff3f9e", "0e1020", "ffc229"


def M(name, gen, **k):
    return t.mat(name, gen, **k, rev=art.rev(gen))


sand = M("sand", art.sand, tile=64.0, size=1024, relief=0.0); rock = M("rock", art.rock, tile=84.0, size=512, relief=0.0); hull = M("hull", art.hull, tile=40.0, size=512, relief=0.0); damask = M("damask", art.damask, tile=20.0, size=512, relief=0.0); parquet = M("parquet", art.parquet, tile=32.0, size=512, relief=0.0); planks = M("planks", art.planks, tile=12.0, size=512, relief=0.0)
tape = M("tape", art.tape, tile=8.0, size=256, relief=0.0); flesh = M("flesh", art.flesh, tile=40.0, size=512, relief=0.0); disco = M("disco", art.disco, kind="glow", tile=40.0, size=512, relief=0.0, emit=0.6); coral = M("coral", art.coral, tile=14.0, size=512, relief=0.0); mirror = M("mirror", art.mirror, tile=12.0, size=256, relief=0.0); coffer = M("coffer", art.coffer, tile=18.0, size=256, relief=0.0); flat = M("flat", art.flat_paint, tile=9.0, size=256, relief=0.0)
pics = M("pics", art.pictures, kind="cut", tile=art.PM, size=art.SIZE, relief=0.0); cast = M("cast", art.cast, kind="glow", tile=art.PM, size=2048, relief=0.0, emit=0.05); glow = t.mat("glow", kind="glow", emit=1.3); haze = t.mat("haze", kind="beam")
neon = tk.Mat(); neon.name, neon.kind, neon.m, neon.emit = "neon", "glow", pics.m, 0.5
inkm = tk.Mat(); inkm.name, inkm.kind, inkm.m, inkm.emit = "ink", "ink", glow.m, 0.0      # outlines: the glow material with black vertices, never baked
for q in t.mats.values():                                                    # unshaded materials never read roughness or occlusion: leave those maps out
    if q.m.unshaded and q.m.gen:
        q.m.textures = lambda f=q.m.textures: {k: v for k, v in f().items() if k != "orm"}
MATS = dict(t.mats, neon=neon, ink=inkm)
FAST_LOOK = "--look" in sys.argv
_part, _bake, _shift, RANGE = t.part, t._bake_part, t._append, {}
PAINT = {"flat": 9.0, "glow": 9.0, "neon": 0.0, "pics": 0.0}                    # what a moving part draws from the picture sheet, and its tile


WHERE = {}


def part(rows, *a, **k):
    """Same as t.part for prop rows, with all meshes of one material joined."""
    out, by = [], {}
    for r in rows or ():
        mat = r[0] if isinstance(r[0], tk.Mat) else neon if r[0] in ("pics", "neon") else MATS[r[0]]; m = r[1].copy(); m = tk.tinted(m, r[2]) if len(r) > 2 and r[2] is not None else m
        if id(mat) not in by:
            by[id(mat)] = len(out); out.append((mat, []))
        out[by[id(mat)]][1].append(m)
    p = _part([(a_, mf.concat(ms)) for a_, ms in out], *a, **k); f = sys._getframe(1); f = f.f_back if f.f_code.co_name == "group" else f; WHERE[id(p)] = f.f_lineno; return p


t.part = part


def on_sheet(m, tile):
    """A mesh in plain paint, moved to the patch of plain paint on the picture sheet."""
    I = m.I.reshape(-1).astype(int); T = (m.UV[I] / tile).reshape(-1, 3, 2).astype(float); lo = T.min(1, keepdims=True); T = (T - lo) / np.maximum((T - lo).max((1, 2), keepdims=True), 1.0) + lo % 1.0
    u0, v0, u1, v1 = art.cell("paint", 2.0); uv = np.reshape(T, (-1, 2)) / 2.0 * [u1 - u0, v1 - v0] + [u0, v0]; key, at, inv = np.unique(np.round(np.c_[I, uv], 4), axis=0, return_index=True, return_inverse=True)
    q = mf.Mesh(m.P[I][at], inv.reshape(-1, 3), m.N[I][at], uv[at]); q.C = m.C[I][at].copy(); q.C[:, :3] *= 1.08; return q


def bake_part(p):
    """The light first, then paint goes to the picture sheet and outlines go to the creatures' skin: two draw calls at most for nearly every part."""
    _bake(p); rest, sheet, skin = [], [], []
    for mat, m in p.meshes:
        k = PAINT.get(mat.name)
        if mat.name in ("ink", "cast"):
            q = m.copy(); skin.append(q)
            if mat.name == "ink":
                q.UV[:] = 50.0; q.C[:, :3] = 0.0
        elif k is None:
            rest.append((mat, m))
        else:
            sheet.append(on_sheet(m, k) if k else m)
    p.meshes = ([(pics, mf.concat(sheet))] if sheet else []) + ([(cast, mf.concat(skin))] if skin else []) + rest


def append(sc, out):
    """Moving parts are not drawn from very far away."""
    _shift(sc, out); f = os.path.join(out, "map.json"); man = json.load(open(f))
    for p in t._parts():
        for c in p.chunks:
            man["chunkVisibilityRanges"][c] = float(RANGE.get(id(p), 0.0))
    json.dump(man, open(f, "w"), separators=(",", ":"))


t._bake_part, t._append = bake_part, append
COUNT, HELPERS = {}, ("paint", "put", "add", "prop", "propat", "aboard", "shipprop")


def add(mat, mesh, tint=None, **k):
    n = len(t.items); mat = MATS[mat] if isinstance(mat, str) else mat
    if mat.kind == "ink" or mat is cast or mat is neon:
        k["bake"] = False; k["refine"] = False
    t.add(mat, mesh, tint=tint, **k); f = sys._getframe(1)
    while f.f_code.co_name in HELPERS:
        f = f.f_back
    for it in t.items[n:]:
        COUNT[id(it)] = f.f_lineno


def paint(mesh, tint=1.0, **k):
    """A picture that keeps its own colors."""
    add(pics, mesh, tint, bake=False, **k)


def prop(rows, x=0.0, y=0.0, z=0.0, yaw=0.0, k=1.0, pitch=0.0, roll=0.0, vis=0.0, soft=False, dim=None):
    """A prop of the kit in the world; it looks toward azimuth yaw + 180 (yaw 0: south). dim: painted pictures darker (deep water)."""
    for r in place(rows, x, y, z, yaw, pitch, roll, k):
        if r[0] in ("pics", "neon"):
            paint(r[1], (1.0 if r[2] is None else r[2]) if dim is None else dim, vis=vis, soft=soft)
        else:
            add(r[0], r[1], r[2], refine=False, vis=vis, soft=soft)


def heading(s):
    f = t.fwd(s); return math.degrees(math.atan2(f[0], f[2]))


def beside(rows, s, lat, h=0.0, turn=0.0, k=1.0, roll=0.0, pitch=0.0):
    """Prop rows moved into the world beside the line, standing at height h; turn 0 looks back at the pilot who comes."""
    p = t.off(s, lat, 0); return place(rows, p[0], h, p[2], heading(s) + turn, pitch, roll, k)


def group(rows, move="pump", centre=None, **k):
    """World-placed prop rows as one moving part."""
    c = np.mean([r[1].P.mean(0) for r in rows], 0) if centre is None else V(centre); return part([(r[0], r[1].copy().move(*(-c)), r[2] if len(r) > 2 else None) for r in rows], move, pivot=c, world=True, **k)


def look_at_line(p, s):
    """The yaw that turns a picture (which faces -z) from p toward the line at s."""
    d = t.at(s) - V(p); return math.degrees(math.atan2(-d[0], -d[2]))


def line_distance(P, s0, s1, step=1.0):
    P = np.asarray(P, float).reshape(-1, 3); Q = t.at(np.arange(s0, s1, step)); d = np.full(len(P), 1e9)
    for q in Q:
        d = np.minimum(d, np.linalg.norm(P - q, axis=1))
    return d


def flat_distance(X, Z, s0=0.0, s1=None, step=6.0):
    """Horizontal distance to a stretch of the line."""
    Q = t.at(np.arange(s0, L if s1 is None else s1, step)); d = np.full(np.shape(X), 1e9)
    for q in Q:
        d = np.minimum(d, np.hypot(X - q[0], Z - q[2]))
    return d


def deep(m, lo=0.30, y0=-150.0, y1=-5.0):
    """Darker the deeper it lies."""
    m = m.copy(); m.C[:, :3] *= np.float32(lo + (1 - lo) * tk.smoothstep(y0, y1, m.P[:, 1]))[:, None]; return m


rng = np.random.default_rng(1213)
# =============================================================================================== the sea bed, and the trench that opens in it
FLOOR = -178.0
TS = np.concatenate([[1243.9], np.arange(1244, 2645, 14.0)]); wide = lambda s, tab: np.interp(s, [q[0] for q in tab], [q[1] for q in tab])      # noqa: E731
RIGHT = ((1244, 78), (1300, 88), (1400, 92), (1560, 82), (1650, 76), (1790, 112), (1990, 128), (2095, 72), (2150, 66), (2200, 62), (2260, 56), (2400, 52), (2500, 48), (2600, 44), (2645, 36))
LEFT = ((1244, 78), (1300, 115), (1400, 170), (1560, 190), (1650, 190), (1790, 185), (1990, 165), (2100, 150), (2150, 130), (2200, 104), (2260, 88), (2400, 68), (2500, 60), (2600, 54), (2645, 46))
floor_at = lambda s: float(np.clip(t.at(s)[1] - 38.0, FLOOR, 0.0)) if s > 1700 else FLOOR      # noqa: E731
wob = np.random.default_rng(4).uniform(-1, 1, (len(TS), 14))
rows_ = []
for i, s in enumerate(TS):
    p, r = t.at(s), t.right(s) * [1, 0, 1]; r = r / np.linalg.norm(r); R_, L_, D = wide(s, RIGHT), wide(s, LEFT), floor_at(s); D = min(D, -1.0); j = wob[i]; first = i == 0; k_ = min(1.0, -D / 60.0); j = j * np.where(np.isin(np.arange(14), (6, 7, 8)) & (1755 < s < 2215), 0.0, 1.0)
    bt = (5.0 if i % 3 == 0 else -2.5) * k_; prof = [(-L_, 2.0), (-L_ + 5 + 3 * j[0], 0.10 * D), (-L_ + 9 + bt + 5 * j[1] * k_, 0.34 * D), (-L_ + 24 * k_ + bt + 5 * j[2] * k_, 0.42 * D + 5 * j[3] * k_), (-L_ + 26 * k_ + bt + 6 * j[4] * k_, 0.78 * D), (-L_ + 44 * k_ + 6 * j[5], D), (-0.35 * L_, D + 5 * j[6] * k_), (0, D + 2 * j[7] * k_), (0.35 * R_, D + 4 * j[8] * k_), (R_ - 26 * k_ + 4 * j[9], D), (R_ - 15 * k_ - bt + 4 * j[10] * k_, 0.72 * D), (R_ - 13 * k_ - bt + 3 * j[11] * k_, 0.40 * D), (R_ - 6 + 3 * j[12], 0.14 * D), (R_, 2.0)]
    rows_.append([p * [1, 0, 1] + r * x + [0, 2.0 if first else y, 0] for x, y in prof])
TG = np.array(rows_); RIML, RIMR = TG[:, 0], TG[:, -1]; POLY = np.concatenate([RIMR, RIML[::-1]])[:, [0, 2]]


def in_trench(P, grow=0.0):
    """Which points lie inside the trench, seen from above."""
    x, z = np.asarray(P, float)[:, 0], np.asarray(P, float)[:, -1]; a, b = POLY, np.roll(POLY, -1, 0); c = np.zeros(len(x), bool)
    for (x0, z0), (x1, z1) in zip(a, b):
        if z0 != z1:
            c ^= ((z0 > z) != (z1 > z)) & (x < (x1 - x0) * (z - z0) / (z1 - z0) + x0)
    return c


up_ = lambda G: np.tile([0, 1.0, 0], (G.shape[0] * G.shape[1], 1))             # noqa: E731
for a, b, mat, tint in ((0, 5, rock, "#86a4e4"), (5, 9, sand, "#5f8cc8"), (9, 13, rock, "#9a90e0")):
    G = TG[:, a:b + 1]; mid = np.repeat(TG[:, 7:8], G.shape[1], 1) + [0, 40, 0]; run_ = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(G[:, 0 if a == 0 else -1] * [1, 0, 1], axis=0), axis=1))]); uv = None if mat is sand else np.stack([np.repeat(run_, G.shape[1]), G[:, :, 1].reshape(-1)], 1); m = grid_mesh(G, uv=G[:, :, [0, 2]].reshape(-1, 2) if mat is sand else uv, out=(mid - G).reshape(-1, 3)); patch = 0.86 + 0.26 * np.sin(m.P[:, 0] / 37.0 + m.P[:, 1] / 29.0) * np.sin(m.P[:, 2] / 31.0 - m.P[:, 1] / 41.0); m.C[:, :3] *= np.float32(patch)[:, None]; add(mat, deep(m, 0.46), tint, refine=False)
for R_, sg in ((RIML, -1), (RIMR, 1)):                                       # the lip
    o = np.stack([t.right(s) * [1, 0, 1] * sg for s in TS]); o /= np.linalg.norm(o, axis=1)[:, None]; G = np.stack([R_ + [0, 0.2, 0], R_ + o * 5 + [0, 2.6, 0], R_ + o * 13 + [0, -0.6, 0]], 1); add(rock, grid_mesh(G, out=up_(G)), "#a8b4d8", refine=False)

# =============================================================================================== the ship: her own axes, x = starboard, z = toward the stern (the way the race flies)
O = t.at(982) * [1, 0, 1]; YAW = 120.0; SX, SZ = V(-0.5, 0, -0.8660254), V(0.8660254, 0, -0.5); BOW, STERN, DECK = -186.0, 291.0, 64.0
board = lambda m: moved(m, O[0], 0, O[2], ry=YAW)                             # noqa: E731
at_ship = lambda x, y, z: O + SX * x + SZ * z + V(0, y, 0)                    # noqa: E731
to_ship = lambda P: np.stack([(np.asarray(P, float) - O) @ SX, np.asarray(P, float)[:, 1], (np.asarray(P, float) - O) @ SZ], 1)      # noqa: E731


def half(z, y=64.0):
    """Half width of the hull."""
    a = np.clip((-80.0 - np.asarray(z, float)) / (-80.0 - BOW), 0, 1); return 34.0 * np.sqrt(np.maximum(1 - a ** 2.3, 0.0)) * (1 - 0.50 * a * (1 - np.clip(np.asarray(y, float) / DECK, 0, 1)))


def in_ship(P):
    q = to_ship(np.c_[np.asarray(P)[:, 0], np.zeros(len(P)), np.asarray(P)[:, -1]]); return (np.abs(q[:, 0]) < half(q[:, 2], 0) - 1.0) & (q[:, 2] > BOW + 2) & (q[:, 2] < STERN)


# =============================================================================================== the sand
gx, gz = np.meshgrid(np.arange(-560, 1101, 45.0), np.arange(-900, 1251, 45.0), indexing="ij"); near = flat_distance(gx.reshape(-1), gz.reshape(-1), step=9.0).reshape(gx.shape); rough = tk.smoothstep(60, 240, near)
gy = -1.2 + (0.9 + 7.0 * rough) * np.sin(gx / 61.0 + 0.8 * np.sin(gz / 90.0)) * np.sin(gz / 83.0 + 1.1) + 13.0 * tk.smoothstep(260, 600, near) * (0.5 + 0.5 * np.sin(gx / 140.0 + gz / 170.0))
G = np.stack([gx, gy, gz], 2); bed = grid_mesh(G, uv=np.stack([gx, gz], 2).reshape(-1, 2), out=up_(G)); bed = carve(bed, lambda P: in_trench(P) | in_ship(P), 3); add(sand, bed, "#7fb4c4", refine=False)
ground = lambda x, z: float(np.clip(gy[np.clip(int(round((x + 560) / 45)), 0, gx.shape[0] - 1), np.clip(int(round((z + 900) / 45)), 0, gx.shape[1] - 1)], -3, 20))      # noqa: E731

# =============================================================================================== rings, extras
t.gates = [0, 92, 184, 270, 356, 446, 540, 634, 716, 808, 899, 992, 1095, 1199, 1290, 1384, 1484, 1576, 1672, 1764, 1860, 1955, 2054, 2150, 2242, 2332, 2424, 2518, 2612, 2706, 2812, 2904, 2998, 3092, 3186, 3280, 3374, 3482]
t.radius(870, 1330, 15.0); t.radius(1960, 2180, 14.5); t.radius(0, 869, 17.5); t.radius(1331, 1959, 17.5); t.radius(2181, L - 1, 17.5)

# =============================================================================================== under the pier: the start
for sg in (-1, 1):
    a, b = -196.0, 113.0; q = np.linspace(a, b, 9); add(planks, both(t.loft(a, b, sorted([(sg * 47.0, 39.0), (sg * 34.0, 39.0)]), step=39, closed=False), 1.2), "#c08a5c", refine=False); add(planks, both(t.loft(a, b, [(sg * 34.0, 38.0), (sg * 34.0, 42.0)], step=39, closed=False), 0.5), "#8a5a3a", refine=False); posts = []
    for i, s in enumerate(q):
        p = [t.off(s, sg * lat, 0) for lat in (35.5, 46.0)]; posts += [kit.post(p[0][0], p[0][2], -4, 66, 1.8), kit.post(p[1][0], p[1][2], -4, 66, 1.4, 6)]; add(flat, mf.cylinder(2.2, 2.4, 8, False).move(p[0][0], 13, p[0][2]), RED, refine=False); add(flat, mf.cylinder(2.2, 2.4, 8, False).move(p[0][0], 17.4, p[0][2]), CREAM, refine=False)
        if i % 2 == 0:
            add(planks, struts([p[0] * [1, 0, 1] + [0, 30, 0]], [p[1] * [1, 0, 1] + [0, 62, 0]], 0.9, 4), "#8a5a3a", refine=False)
    add(planks, mf.concat(posts), "#c89464", refine=False); add("ink", ink(mf.concat(posts[::2]), 0.35), refine=False)
    for i in range(len(q) - 1):                                              # lanterns between the posts
        A, B = t.off(q[i], sg * 33.6, 0) * [1, 0, 1] + [0, 60, 0], t.off(q[i + 1], sg * 33.6, 0) * [1, 0, 1] + [0, 60, 0]; P = sag(A, B, 9.0, 6); add(flat, path_bar(P, [0.22], 3), INK, refine=False); add(glow, octa(P[1:-1], 1.25), (LEMON, PINK, AQUA)[i % 3], bake=False)
for i in (1, 4, 6, 8):                                                       # beams across, a string of lamps under each
    s = np.linspace(-196.0, 113.0, 9)[i]; A, B = t.off(s, -37, 0) * [1, 0, 1] + [0, 63.0, 0], t.off(s, 37, 0) * [1, 0, 1] + [0, 63.0, 0]; m = struts([A], [B], 1.9, 4); m.UV = m.UV[:, ::-1].copy(); add(planks, m, "#b88458", refine=False); P = sag(A - [0, 2, 0], B - [0, 2, 0], 6.5, 10); add(flat, path_bar(P, [0.2], 3), INK, refine=False); add(glow, octa(P[1:-1], 1.15), LEMON, bake=False)
crowds = [[], []]; cu0, cv0, cu1, cv1 = art.cell("fans")


def crowd(A, B, h, k):
    """Half a strip of guests between two points, standing on them."""
    m = upright(A, B, h, "fans"); f = 0.5 * (k % 2); m.UV[:, 0] = cu0 + (cu1 - cu0) * (f + 0.5 * (m.UV[:, 0] - cu0) / (cu1 - cu0)); return ("pics", m, 1.0)


for a, b in ((-186.0, -52.0), (40.0, 136.0)):                                # stands grown over with coral, the whole sea in them
    for sg in (-1, 1):
        n = int(round((b - a) / 33.0))
        for k in range(n):
            s0, s1 = a + (b - a) * k / n, a + (b - a) * (k + 1) / n
            for r_, (lat, y) in enumerate(((52, 2.0), (61, 11.5), (70, 21.0))):
                A, B = t.off(s0, sg * lat, 0) * [1, 0, 1] + [0, y, 0], t.off(s1, sg * lat, 0) * [1, 0, 1] + [0, y, 0]; crowds[(k + r_) % 2].append(crowd(A, B, 11.0, k + r_ + (sg > 0)))
        for r_, (lat, y) in enumerate(((52, 2.6), (61, 12.1), (70, 21.6))):
            add(planks, both(t.loft(a, b, (lambda s, lat=lat, y=y, sg=sg: np.array([(sg * (lat - 1.2), 0 if y < 5 else y - 9.5), (sg * (lat - 1.2), y), (sg * (lat + 8.6), y)]) - [0, float(t.at(s)[1])]), step=70, closed=False), 0.3), ("#a83a5c", "#1f7f8c", "#b87a28")[r_], refine=False)
for i in (0, 1):
    t.mover(group(crowds[i], phase=1 + 2 * i, slide=(0, 1, 0), d0=-0.6, d1=1.8, period=4))
prop(kit.pig(), 88, 12, 232, look_at_line((88, 12, 232), 100), roll=-13, pitch=8); prop(kit.coins(44, 25, 9, 3), 60, -2, 214, 0); prop(kit.coins(26, 20, 7, 4), 104, -2, 222, 0)
t.mover(part(kit.fishfist(), "pump", 208.0, -50.0, 11.0, rot=(0, -24, 0), level=True, slide=(0, 1, 0), d0=0, d1=9.0, period=4))

# =============================================================================================== two grand pianos, half buried, that clap
PS = 313.0; lids = []
for sg in (-1, 1):
    body, lid, (hx, hy) = kit.grand(sg, 2 if sg > 0 else 0); p = t.off(PS - 22, sg * 42.0, 0); prop(body, p[0], -1.5, p[2], heading(PS)); F = t.frame(PS, True); c = p * [1, 0, 1] + V(0, hy - 1.5, 0) + F @ V(hx, 0, 0)
    lids.append(part(lid, "strike", pivot=c, rot=(0, heading(PS), 0), world=True, axis=(0, 0, 1), a0=sg * 14.0, a1=sg * 143.0, period=8, phase=0 if sg > 0 else 4, shapes=[tk.box((sg * 20, 0.6, 21), (19.5, 1.2, 21))]))
t.hazard("PIANO LIDS", PS, lids, sound="hz_crusher", reach=24, cue="hz_animatronic", cue_beat=7.0)

# =============================================================================================== the forest of tape
g_ = np.random.default_rng(77); clumps = []
for i, s in enumerate(np.arange(372, 872, 17.0)):
    for sg in (-1, 1):
        if abs(s - 566) > 16:
            lat = g_.uniform(34, 52) if (i + (sg > 0)) % 2 else g_.uniform(62, 104); clumps.append((s + g_.uniform(-6, 6), sg * lat))
for i, (s, lat) in enumerate(clumps):
    p = t.off(s, lat, 0) * [1, 0, 1]
    if in_trench(p[None])[0] or np.abs(to_ship(p[None])[0, 0]) < 44 and to_ship(p[None])[0, 2] > BOW - 8 or flat_distance(p[0], p[2], 0, L).min() < 29:
        continue
    rows = []
    for j in range(3):
        a = TAU * j / 3 + g_.uniform(0, 1); r_ = g_.uniform(2.5, 9); h = g_.uniform(44, 84) if abs(lat) > 58 else g_.uniform(38, 66); P, m = kit.strand(h, i * 7 + j); off = V(r_ * math.sin(a), 0, r_ * math.cos(a)); rows.append(("tape", m.move(*off), (1.0, 1.15, 0.85)[j]))
        if j == 0 and i % 2 == 0:
            q = P[7 + i % 4] + off; rows.append(("pics", moved(two("cassette%d" % (1 + i % 4 // 2), 13.0, 8.2), q[0], q[1], q[2], ry=look_at_line(p, s - 50), rz=(-14, 11, 24, -8)[i % 4]), 1.0))
    t.mover(part(rows, "swing", pivot=p, world=True, axis=(math.cos(i * 1.7), 0, math.sin(i * 1.7)), a1=3.4, period=8, phase=i * 1.3 % 8))
CS = 566.0; cw = kit.cassette_wall(); cp = t.at(CS)                            # the cassette: its window is the way through
for r in cw:
    add(flat, t.put(r[1], CS, 0, 0, level=True), r[2], refine=False)
m_ = kit.reel_wheel(17.5); t.mover(part(place(m_, 0, 0, 0), "turn", CS, 33.0, 0, level=True, axis=(0, 0, 1), a1=30.0, period=4))
t.hazard("REWIND", CS, part(place(m_, 0, 0, 0) + place(kit.pencil(47.0, 1.9), 0, 0, -3.2), "turn", CS, -33.0, 0, level=True, axis=(0, 0, 1), a1=-45.0, shapes=[tk.capsule((-5, 0, -3), (46, 0, -3), 2.0)]), sound="hz_reel", reach=5)
for s, lat, h, r_ in ((430, 37, 62, 14), (430, -37, 62, 14), (672, 38, 64, 15), (672, -38, 64, 15)):      # reels on poles, tape hung between them over the lane
    p = t.off(s, lat, 0); add(planks, mf.cylinder(1.5, h, 7, False, 1.2).move(p[0], -2, p[2]), "#a8744c", refine=False); t.mover(part(place(kit.reel_wheel(r_)), "spin", s, lat, h - float(p[1]), level=True, a1=(20, -20)[lat > 0], period=4))
for s, h, r_ in ((430, 62, 14), (672, 64, 15)):
    A, B = (t.off(s, lat, 0) * [1, 0, 1] + [0, h - r_ * 0.9, 0] for lat in (-37, 37)); P = sag(A, B, 2.5, 12); add(tape, ribbon(P, t.fwd(s), 4.6), refine=False, soft=True)
PF = 742.0; rows = []
for i, (x, y, ph) in enumerate(((-5.4, 2.4, 0), (5.6, -2.4, 4))):            # puffer punks, they swell on the beat
    c_ = ("#ff8a2a", "#ff5aa0")[i]; rows.append(part(kit.punk(7.4, True, c_), "hammer", PF, x, y, rot=(0, (-7, 7)[i], 0), a0=0, a1=8, window=(0, 4), period=8, phase=ph, shapes=[tk.capsule((0, 0, -0.01), (0, 0, 0.01), 7.6)])); t.mover(part(kit.punk(4.4, False, c_), "hold", PF, x, y, rot=(0, (-7, 7)[i], 0), window=(4, 8), period=8, phase=ph))
t.hazard("PUFFER PUNKS", PF, rows, sound="hz_gust", reach=7, cue="hz_gust", cue_beat=0.0)
for i, s in enumerate(np.arange(236, 880, 11.0)):                            # what grows and crawls on the sand
    for sg in (-1, 1):
        lat = sg * g_.uniform(20, 66); p = t.off(s, lat, 0)
        if flat_distance(p[0], p[2], 0, L).min() < 17 or in_ship(p[None])[0] or abs(s - PS) < 40 and abs(lat) > 16:
            continue
        nm, w, h = (("weeds0", 11, 11), ("weeds1", 13, 13), ("weeds2", 12, 16), ("weeds0", 8, 8), ("snail", 10, 8.2), ("weeds2", 9, 12), ("turtle", 12, 8), ("weeds1", 10, 10), ("crab", 11, 8))[int(g_.integers(9))]; k = g_.uniform(0.8, 1.25); paint(moved(pic(nm, w * k, h * k, 0, h * k / 2 - 0.6), p[0], ground(p[0], p[2]) - 0.4, p[2], ry=look_at_line(p, s - 46)), soft=True, vis=520)
t.gold(403, -15.0, 4.0)
p = t.off(196, -66, 0); prop(kit.duck(21.0), p[0], 12.0, p[2], look_at_line(p, 120), pitch=-10, roll=13)      # everything sinks here, the duck too
p = t.off(262, -84, 0); prop([r for r in place(kit.bottle(64.0, 12.0), 0, 0, 0, pitch=0, roll=-58)], p[0], 7.0, p[2], look_at_line(p, 160) + 6)
for s, lat, nm, w in ((122, -44, "weeds0", 15), (140, -58, "crab", 14), (156, -38, "weeds1", 14), (168, 48, "weeds2", 13), (182, -46, "snail", 13), (214, -38, "weeds0", 13), (236, -58, "weeds2", 14), (150, 56, "seahorse", 9)):
    p = t.off(s, lat, 0); h = w * {"weeds2": 1.32, "crab": 0.73, "snail": 0.82, "seahorse": 1.65}.get(nm, 1.0); paint(moved(pic(nm, w, h, 0, h / 2 - 0.6), p[0], ground(p[0], p[2]) - 0.4, p[2], ry=look_at_line(p, s - 50)), soft=True, vis=560)

# =============================================================================================== the liner, outside
HULL_ = "#4a62c8"; tear = lambda P: line_distance(P, 868, 938) < 17.2 + 1.5 * np.sin(5.0 * np.arctan2(P[:, 1] - 38.0, (P - O) @ SZ + 72.0)) + 0.9 * np.sin(11.0 * np.arctan2(P[:, 1] - 38.0, (P - O) @ SZ + 72.0) + 1)      # noqa: E731


def skin(ys, side, z0=BOW, z1=STERN, step=13.0, off=0.0):
    """The hull between heights, on one side, in ship's axes."""
    a = np.arange(BOW, -76.0, 6.5) if step < 20 else np.arange(BOW, -76.0, 14.0); z = np.concatenate([a, np.arange(-76.0, STERN, step), [STERN]]); z = z[(z >= z0) & (z <= z1)]; G = np.array([[(side * (half(q, y) + off), y, q) for y in ys] for q in z], float); out = np.tile([side, 0, 0.0], (G.shape[0] * G.shape[1], 1)); return grid_mesh(G, out=out, uv=np.stack([np.repeat(z, len(ys)), np.tile(ys, len(z))], 1))


for ys, col in (((-9.0, 2.0, 13.0), "#e0405a"), ((13.0, 24.0, 35.0, 46.0, 56.0), HULL_), ((56.0, 58.6), GOLD), ((58.6, 64.0, 67.0), "#f4e6c8")):
    add(hull, carve(board(skin(ys, 1)), tear, 4), col, refine=False); add(hull, board(skin(ys, -1, step=40.0)), col, refine=False)
z_ = np.concatenate([np.arange(BOW, -76, 13.0), [-76, 40, 170, STERN]]); G = np.stack([np.stack([-half(z_), np.full(len(z_), DECK), z_], 1), np.stack([half(z_), np.full(len(z_), DECK), z_], 1)], 1); add(planks, board(grid_mesh(G, out=up_(G), uv=G[:, :, [0, 2]].reshape(-1, 2))), "#d0a070", refine=False)
stem = [(0, y, BOW - 0.3) for y in (-9, 20, 45, 68)]; add(flat, board(path_bar(stem, [1.3], 6)), GOLD, refine=False)
for y in (-9.0, 67.0):                                                       # ink along keel line and rail
    add(flat, board(path_bar([(half(z, y) + 0.2, y, z) for z in np.concatenate([np.arange(BOW, -76, 9.0), [-76, STERN]])], [0.8], 4)), INK, refine=False)
rim = []                                                                     # the tear: petals of steel bent outward
for i, a in enumerate(np.linspace(0, TAU, 29)[:-1]):
    best = None
    for r_ in np.arange(8.0, 46.0, 0.8):
        z, y = -72.0 + r_ * math.cos(a) * 1.5, 38.0 + r_ * math.sin(a); q = at_ship(half(z, y), y, z)
        if not tear(q[None])[0]:
            best = (z, y); break
    rim.append(best)
rim = np.array(rim); g_ = np.random.default_rng(5); n = len(rim)
for i in range(n):
    p, q = rim[i], rim[(i + 1) % n]; c = np.array([-72.0, 38.0]); A, B = (V(half(*v), v[1], v[0]) for v in (p, q)); m = (p + q) / 2; o = tk.unit(m - c); ln = g_.uniform(5, 11); T_ = V(half(*m) + ln, m[1] + o[1] * ln * 0.55, m[0] + o[0] * ln * 0.55); tri_ = mf.Mesh([A, B, T_], [(0, 1, 2)], [(1, 0, 0)] * 3, [(0, 0), (4, 0), (2, ln)]); tri_.recompute_normals(); add(hull, board(both(tri_, 0.5)), HULL_ if i % 2 else "#7a8ae0", refine=False); add(flat, board(path_bar([A, T_, B], [0.36], 3)), INK, refine=False)


def on_hull(name, w, h, z, y, off=0.6, n=6):
    """A picture laid on the starboard side."""
    m = pic(name, w, h, nx=n, ny=3); zz, yy = z + m.P[:, 0], y + m.P[:, 1]; m.P = np.float32(np.stack([half(zz, yy) + off, yy, zz], 1)); m.N[:] = (1, 0, 0); return facing(m, None)


for y in (27.0, 50.0):                                                       # lit portholes along the side we pass
    for i, z in enumerate(np.arange(-164.0, 288.0, 13.0)):
        q = at_ship(half(z, y), y, z)
        if line_distance(q[None], 868, 938)[0] > 27 and z > -112:
            paint(board(on_hull("porthole%d" % (i * 7 % 3), 7.4, 7.4, z, y, 0.35, 1)), 1.15, vis=700)
for (z, y, r_, tilt) in ((-36.0, 57.0, 26.0, 28.0), (-33.5, 21.0, 24.0, -24.0)):      # plasters over the cracks
    for r in place(kit.plaster(r_, r_ * 0.30), half(z, y) + 0.6, y, z, yaw=-90, roll=tilt):
        add(r[0], board(r[1]), r[2], refine=False)
for z0, z1, w, y0, y1 in ((-96.0, 236.0, 27.0, 64.0, 79.0), (-74.0, 206.0, 22.5, 79.0, 92.0)):      # the upper decks
    add(hull, board(cbox(2 * w, y1 - y0, z1 - z0).move(0, (y0 + y1) / 2, (z0 + z1) / 2)), "#f4e6c8", refine=False); add(flat, board(cbox(2 * w + 3, 1.4, z1 - z0 + 3).move(0, y1, (z0 + z1) / 2)), GOLD, refine=False)
    for i, z in enumerate(np.arange(z0 + 9, z1 - 4, 14.0)):
        paint(board(moved(pic("porthole%d" % (i * 5 % 3), 7.0, 7.0), w + 0.3, (y0 + y1) / 2, z, ry=-90)), 1.15, vis=700)
for i, z in enumerate((-26.0, 62.0, 150.0)):
    for r in place(kit.funnel(46.0, 12.5), 0, 91.0, z, roll=(9, 0, -4)[i], pitch=(-6, 0, 5)[i]):
        add(r[0], board(r[1]), r[2], refine=False)
paint(board(on_hull("eyes1", 46.0, 24.4, -139.0, 43.0, 0.8, 10)), 1.08)
mouth = [V(half(z, y) + 0.7, y, z) for z, y in ((-160, 20.5), (-152, 24.5), (-142, 26.2), (-131, 25.2), (-121, 21.0))]; add(flat, board(pipe_along(mouth, 1.0, 5)), INK, refine=False)
mast = [V(0, 64, -150), V(2, 100, -152), V(9, 122, -156)]; add(planks, board(path_bar(mast, [1.5], 6)), "#c08a5c", refine=False); q = mast[1]; t.mover(part([(r[0], r[1], r[2]) for r in ([("flat", facing(kit.both(plate([(0, 0), (30, 3), (26, 10), (31, 18), (0, 18)], 0), 0.3), None), INK)] + place([("pics", two("radio", 13, 16, 0, 0, 1.6), 1.0)], 14, 9.4, 0))], "swing", pivot=at_ship(*(mast[2] - [0, 19, 0])), rot=(0, YAW - 90, 0), world=True, axis=(0, 1, 0), a1=16.0, period=4))

# =============================================================================================== the liner, inside: lobby, stairs, ballroom
rows_in = []


def aboard(mat, m, tint=None, **k):
    add(mat, board(m), tint, **dict(dict(refine=False, vis=520), **k))


def shipprop(rows, x, y, z, yaw=0.0, k=1.0, roll=0.0, pitch=0.0):
    for r in place(rows, x, y, z, yaw, pitch, roll, k):
        paint(board(r[1]), 1.05 if r[2] is None else r[2], vis=520) if r[0] in ("pics", "neon") else aboard(r[0], r[1], r[2])


def wall_x(x, y0, y1, z0, z1, nz=8, ny=4):
    """A wall along the ship, seen from the middle."""
    z, y = np.linspace(z0, z1, nz + 1), np.linspace(y0, y1, ny + 1); G = np.array([[(x, b, a) for b in y] for a in z]); return grid_mesh(G, uv=np.array([[(a, b) for b in y] for a in z]).reshape(-1, 2), out=np.tile([-np.sign(x), 0, 0.0], (len(z) * len(y), 1)))


def level_(x0, x1, z0, z1, y, up=1.0, n=(4, 8)):
    x, z = np.linspace(x0, x1, n[0] + 1), np.linspace(z0, z1, n[1] + 1); G = np.array([[(a, y, b) for a in x] for b in z]); return grid_mesh(G, uv=G[:, :, [0, 2]].reshape(-1, 2), out=np.tile([0, up, 0.0], (G.shape[0] * G.shape[1], 1)))


LB, LF, TOP = -96.0, 22.0, 58.0                                               # the lobby from bow to stairs, its floor at 19
inner = lambda P: line_distance(P, 868, 946) < 17.6                           # noqa: E731
for x in (-31.0, 31.0):
    lo_, mid_ = wall_x(x, 19.0, 27.0, LB, 30, 10, 2), wall_x(x, 27.0, TOP, LB, 30, 10, 5); aboard(planks, carve(board(lo_), inner, 3), "#b86a48") if False else add(planks, carve(board(lo_), inner, 3) if x > 0 else board(lo_), "#b0603c", refine=True, vis=520); add(damask, carve(board(mid_), inner, 3) if x > 0 else board(mid_), "#ffffff", refine=True, vis=520)
    tm = wall_x(x * 0.992, 26.0, 28.6, -38 if x > 0 else LB, 30, 3 if x > 0 else 6, 1)
    u0, v0, u1, v1 = art.cell("trim"); tm.UV = np.float32(np.stack([u0 + (u1 - u0) * ((tm.UV[:, 0] - tm.UV[:, 0].min()) / 33.0 % 1.0001), v0 + (v1 - v0) * (tm.UV[:, 1] - 26.0) / 2.6], 1)); aboard(flat, wall_x(x * 0.990, 26.2, 28.2, -38 if x > 0 else LB, 30, 2, 1), GOLD)
aboard(parquet, level_(-31, 31, LB, LF, 19.0), "#ffffff", refine=True); aboard(coffer, level_(-31, 31, LB, 30, TOP, -1.0), "#ffffff"); bw = grid_mesh(np.array([[(x, y, LB) for y in (19, 38, TOP)] for x in (-31, 0, 31)], float), out=np.tile([0, 0, 1.0], (9, 1))); aboard(damask, bw)
shipprop([("pics", pic("portrait", 27.0, 32.7), 1.12)], -30.2, 41.0, -8.0, yaw=-90); [shipprop([("pics", pic("poster%d" % i, 11.5, 16.1), 1.1)], -30.4, 40.0, z, yaw=-90) for i, z in ((0, -48.0), (1, -33.0))]; [shipprop([("pics", pic("poster%d" % i, 11.5, 16.1), 1.1)], 30.4, 40.0, z, yaw=90) for i, z in ((2, -22.0), (3, 6.0))]
for sg in (-1, 1):                                                           # curtains round the great picture, lamps, doormen
    shipprop([("pics", pic("drape", 11.0, 30.0, flip=sg < 0), 1.08)], -29.4, 42.0, -8.0 + sg * 19.0, yaw=-90)
arch = [(-26.0, 19.0), (26.0, 19.0), (26.0, 40.0), (22.0, 50.0), (13.0, 55.0), (0, 56.5), (-13.0, 55.0), (-22.0, 50.0), (-26.0, 40.0)]; ring_ = [(x * 1.07, 19.0 + (y - 19.0) * 1.055 if y > 19 else y) for x, y in arch]
out_ = [(-32.5, 18.0), (-32.5, 60.5), (32.5, 60.5), (32.5, 18.0)] + [(x, y) for x, y in arch[1:]][:0]; band_ = lambda A_, B_: A_[2:] + A_[:0]      # noqa: E731
wallp = [(-32.5, 19.0), (-26.0, 19.0)] + arch[:1:-1] + [(26.0, 19.0), (32.5, 19.0), (32.5, 60.5), (-32.5, 60.5)]
for f in (-1, 1):
    aboard(damask, plate(wallp, 26.0 + f * 1.6, front=f), "#ffffff"); fr = [(-26.0, 19.0)] + arch[:1:-1] + [(26.0, 19.0), (28.6, 19.0)] + ring_[2:] + [(-28.6, 19.0)]; aboard(flat, plate(fr, 26.0 + f * 2.2, front=f), GOLD)
aboard(flat, facing(moved(mf.concat([path_bar([(x, y, 26.0) for x, y in [(-26.0, 19.0)] + arch[:1:-1] + [(26.0, 19.0)]], [1.7], 6)]), 0, 0, 0), None), BRASS)
NS, SW = 10, 23.0; ST0, ST1 = 22.0, 82.0                                      # the grand staircase
for i in range(NS):
    y1, z0, z1 = 19.0 * (1 - i / NS), ST0 + (ST1 - ST0) * i / NS, ST0 + (ST1 - ST0) * (i + 1) / NS; w = SW + 6.0 * (i / NS) ** 2
    if i < NS - 1:                                                           # the last tread is the dance floor itself
        aboard(flat, level_(-w, w, z0, z1 + 0.6, y1 - 1.9, n=(2, 1)), ("#e8d2b4", "#d8bc9c")[i % 2]); aboard(flat, level_(-w, w, z1 - 0.1, z1 + 0.6, y1 - 1.80, n=(1, 1)), INK)
    aboard(flat, facing(mf.Mesh([(-w, y1 - 1.9, z0), (w, y1 - 1.9, z0), (w, y1, z0), (-w, y1, z0)], [(0, 1, 2), (0, 2, 3)], [(0, 0, 1)] * 4, [(0, 0), (9, 0), (9, 1), (0, 1)]), (0, 0, 1)), "#8a5a4a"); aboard(damask, level_(-9, 9, z0, z1 + 0.6, y1 - 1.72, n=(1, 1)), "#ff7a86"); [aboard(flat, level_(sg * 9 - 0.6, sg * 9 + 0.6, z0, z1 + 0.6, y1 - 1.66, n=(1, 1)), GOLD) for sg in (-1, 1)]
for sg in (-1, 1):                                                           # banisters, lamps, and what stands beside the stairs
    A = [V(sg * (SW + 6 * u * u + 0.4), 19.0 * (1 - u) + 5.2, ST0 + (ST1 - ST0) * u) for u in np.linspace(0, 1, 7)]; aboard(flat, pipe_along(A, 0.9, 6), GOLD); B = np.array(A[:-1] + [(np.array(A[i]) + A[i + 1]) / 2 for i in range(6)]); aboard(flat, struts(B - [0, 6.4, 0], B, 0.5, 5), CREAM); side_ = np.array([[(sg * (SW + 6 * u * u + 0.4), y, ST0 + (ST1 - ST0) * u) for y in (-0.5, 19.0 * (1 - u) + 0.6)] for u in np.linspace(0, 1, 7)]); aboard(planks, both(grid_mesh(side_), 0.8), "#b0603c")
    shipprop(kit.lamp_globe(12.0, 2.3), sg * 30.0, 0, ST1 + 4); t.lamp(at_ship(sg * 24, 15, ST1 + 4), "#ffd890", 0.7, at=14, reach=46)
B0, B1, BX = 28.0, STERN - 1.0, 32.6                                          # the ballroom
for sg in (-1, 1):
    aboard(planks, wall_x(sg * BX, 0.0, 6.0, B0, B1, 10, 1), "#b0603c"); aboard(damask, wall_x(sg * BX, 6.0, 40.0, B0, B1, 12, 3), "#ffffff", refine=True)
    q = np.linspace(0, math.pi / 2, 7); z = np.linspace(B0, B1, 11); G = np.array([[(sg * BX * math.cos(a), 40 + 20.0 * math.sin(a), b) for a in q] for b in z]); aboard(coffer, grid_mesh(G, uv=np.array([[(BX * 1.33 * a, b) for a in q] for b in z]).reshape(-1, 2), out=(np.array([0, 20, 0]) - G * [1, 1, 0]).reshape(-1, 3)), "#ffffff")
    aboard(flat, wall_x(sg * (BX - 0.5), 39.0, 41.2, B0, B1, 2, 1), GOLD)
    for i, z in enumerate(np.arange(100.0, 285.0, 30.0)):                    # tall windows between gold pilasters
        shipprop([("pics", pic("glass%d" % ((i + (sg > 0)) % 3), 14.0, 27.3), 1.35)], sg * (BX - 0.3), 26.0, z, yaw=sg * 90); t.lamp(at_ship(sg * 23, 25, z), ("#7fd8ff", "#7ff0d0", "#b0a0ff")[(i + (sg > 0)) % 3], 1.25, at=11, reach=40)
        for f in (-1, 1):
            shipprop([("pics", pic("drape", 7.0, 28.0, flip=(f > 0) == (sg > 0)), 1.0)], sg * (BX - 0.9), 26.6, z + f * 8.0, yaw=sg * 90)
        aboard(flat, cbox(1.6, 40, 3.0).move(sg * (BX - 0.6), 20, z - 15.0), GOLD); shipprop(kit.lamp_globe(5.0, 1.3), sg * (BX - 3.2), 14.0, z - 15.0) if i % 2 else None
    aboard(planks, cbox(7.4, 7.0, 180.0).move(sg * (BX - 3.6), 3.2, 196.0), "#8a3a44"); aboard(flat, cbox(8.0, 0.9, 181.0).move(sg * (BX - 3.6), 7.0, 196.0), GOLD)
aboard(parquet, level_(-BX, BX, B0, B1, 0.0, n=(4, 14)), "#ffffff", refine=True)
hop = [[], []]
for sg in (-1, 1):                                                           # everybody at the side of the floor
    for i in range(4 if sg > 0 else 3):
        z0 = 108.0 + 45.0 * i if sg > 0 else (108.0, 153.0, 264.0)[i]; z1 = z0 + (45.0 if sg > 0 or i < 2 else 22.0); A, B = at_ship(sg * (BX - 6.6), 7.2, z0), at_ship(sg * (BX - 6.6), 7.2, z1); m = upright(A, B, (z1 - z0) / 5.68 * 1.15, "fans"); hop[i % 2].append(("pics", m, 1.0))
for i in (0, 1):
    t.mover(group(hop[i], phase=2 * i, slide=(0, 1, 0), d0=-0.4, d1=1.5, period=4))
aboard(planks, cbox(17.0, 5.0, 52.0, 0.6).move(-24.0, 2.0, 230.0), "#7a2a50"); aboard(flat, cbox(17.8, 1.0, 53.0).move(-24.0, 4.9, 230.0), GOLD)      # the stage: Pearl sings, the band has been dead for a hundred years
t.mover(part(kit.diva(), "swing", pivot=at_ship(-24.0, 5.4, 234.0), rot=(0, YAW - 34, 0), world=True, axis=(0, 0, 1), a1=4.0, period=8))
for i, (z, x) in enumerate(((212.0, -22.0), (218.0, -29.0), (250.0, -22.0))):
    t.mover(part([("pics", two("bones%d" % i, 9.6, 14.6, 0, 7.3, 0.3), 1.05)], "pump", pivot=at_ship(x, 5.4, z), rot=(0, YAW - 30, 0), world=True, d0=0, d1=1.6, period=2 if i == 1 else 4, phase=i))
PH = 18.4; circ = lambda r_, n=40: [(r_ * math.cos(a), PH + r_ * math.sin(a)) for a in np.arange(n) * TAU / n]      # noqa: E731
shp = [(-34.0, -9.0), (34.0, -9.0), (34.0, 67.0), (-34.0, 67.0)]; aboard(hull, plate(shp, STERN + 1.0, [circ(17.6)], front=1), HULL_, vis=0); vault = [(-BX, 0.0), (BX, 0.0), (BX, 40.0)] + [(BX * math.cos(a), 40 + 20 * math.sin(a)) for a in np.linspace(0, math.pi, 13)[1:-1]] + [(-BX, 40.0)]; aboard(damask, plate(vault, B1, [circ(17.6)], front=-1), "#ffffff", refine=True)
for z, f in ((B1 - 0.4, -1), (STERN + 1.6, 1)):                              # the porthole as big as a house
    aboard(flat, mf.torus(19.6, 2.2, 44, 8).rotate(90, 0, 0).scale(1, 1, 0.6).move(0, PH, z), BRASS); aboard(flat, plate(circ(22.6), z - f * 0.25, [circ(21.6)], front=f), INK); aboard(flat, plate(circ(17.95), z - f * 0.2, [circ(17.35)], front=f), INK); aboard(flat, mf.concat([facing(moved(mf.disc(0.95, 8), 19.6 * math.cos(a), PH + 19.6 * math.sin(a), z + f * 1.45, rx=90 * f), (0, 0, f)) for a in (np.arange(12) + 0.5) * TAU / 12]), INK)
aboard(flat, tk.ring_pipe(17.7, 0.5, 40, 5).scale(1, 1, 3.0).move(0, PH, STERN), GOLD)
door = [("flat", mf.torus(17.0, 1.7, 36, 6).rotate(90, 0, 0), BRASS), ("glow", tk.ring_pipe(15.6, 0.3, 36, 4), AQUA)] + [("flat", struts([(-15.5 * c_, -15.5 * s_, 0)], [(15.5 * c_, 15.5 * s_, 0)], 0.6, 5), BRASS) for c_, s_ in ((1, 0), (0, 1))]; door.append(("flat", both(facing(moved(mf.disc(16.2, 30), rx=90), (0, 0, 1)), 0.3), "#8fe6f0")); door += [("flat", both(plate([(-9, -2), (-5, -4), (5, 9), (1, 11)], 0.0), 0.7), "#e8ffff"), ("flat", both(plate([(-3, -6), (-1.4, -6.8), (8, 5), (6.4, 6)], 0.0), 0.7), "#e8ffff")]; [aboard(r[0], moved(r[1].move(17.0, 0, 0), 20.5, PH, STERN + 3.0, ry=-24), r[2], vis=0) for r in door]
CH = 1168.0; zc = 186.0; t.hazard("CHANDELIER", CH, part(kit.chandelier(39.0, 8.6), "swing", pivot=at_ship(0, 58.0, zc), rot=(0, YAW, 0), world=True, axis=(0, 0, 1), a1=26.0, period=8, shapes=[tk.capsule((0, -42.0, 0), (0, -34.0, 0), 6.6)]), sound="hz_reel", reach=9)
WZ = 1237.0; wc = t.at(WZ); q = np.arange(24) * TAU / 24; loop_ = [wc + SX * 12.5 * math.cos(a) + SZ * 12.5 * math.sin(a) + V(0, -0.5, 0) for a in q]; way = 24 * 2 * 12.5 * math.sin(math.pi / 24)
t.hazard("WALTZ", WZ, [part(kit.couple(4.0, i), "path", path=loop_, d1=4.0, phase=way / 4.0 * i / 3, shapes=[tk.capsule((0, -3.0, 0), (0, 3.4, 0), 4.2)]) for i in range(3)], sound="hz_animatronic", reach=18)
for i, (z, r_) in enumerate(((116.0, 11.0), (150.0, 13.0))):   # couples who stay on the floor
    c = at_ship((8, -8, 6)[i], 4.4, z); lp = [c + SX * r_ * math.cos(a) + SZ * r_ * 0.8 * math.sin(a) for a in q]; n = 1; w_ = np.linalg.norm(np.roll(np.array(lp), -1, 0) - np.array(lp), axis=1).sum(); [t.mover(part(kit.couple(3.1, i + j), "path", path=lp, d1=(3.0, -3.0, 3.0)[i], phase=w_ / 3.0 * j / n)) for j in range(n)]
for sg in (-1, 1):
    bo = actor("bouncer", "all", 4.4); lo_ = bo[0][1].P.min(0); t.mover(part(place(bo, 0, -lo_[1], 0), "swing", pivot=at_ship(sg * 27.4, 19.0, 17.0), rot=(0, YAW - sg * 30, 0), world=True, axis=(0, 0, 1), a1=5.0, period=4, phase=1 - sg))
for z, y in ((-60, 46), (-25, 48), (8, 46), (52, 44), (92, 46), (130, 48), (172, 40), (214, 48), (256, 44)):
    t.lamp(at_ship(0, y, z), "#ffe0b8", 1.0, at=20, reach=74)

for s in np.arange(888.0, 1286.0, 12.0):
    t.wall(s + (0.1 if s > 888 else 0), min(s + 12.0, 1287.0), x0=-60, x1=60, y0=-40, y1=60)

g_ = np.random.default_rng(19)                                              # and all of it is under water: weeds, starfish, bubbles, light through the windows
for i in range(46):
    sg = (-1, 1)[i % 2]; z = g_.uniform(84, 280); x = sg * g_.uniform(19.5, 24.0); nm, sz = (("weeds0", 6.5), ("weeds2", 6.0), ("weeds1", 7.0), ("weeds0", 8.0))[int(g_.integers(4))]
    if sg < 0 and 198 < z < 262:
        continue
    shipprop([("pics", pic(nm, sz, sz * (1.32 if nm == "weeds2" else 1), 0, sz * 0.5 - 0.4), 1.05)], x, 0, z, yaw=sg * g_.uniform(8, 40))
for z, y, sg, k, rl in ((96, 18, -1, 5, 20), (127, 9.5, 1, 6, -30), (156, 34, -1, 5, 50), (187, 11, 1, 5, 10), (246, 36, 1, 6, -20), (276, 12, -1, 5, 70), (-20, 33, 1, 6, 15), (12, 30, -1, 5, 40)):
    shipprop([("pics", moved(pic("star", k, k), rz=rl), 1.1)], sg * (BX - 1.4 if z > 28 else 29.6), y, z, yaw=sg * 90)
for z, x, w in ((-70, -20, 9), (-44, 21, 8), (-10, -22, 9), (6, 24, 7)):
    shipprop([("pics", pic("weeds0", w, w, 0, w * 0.46), 1.05)], x, 19.0, z, yaw=(-30, 30)[x > 0])
for i, (x, z, h) in enumerate(((-19, 104, 34), (18, 134, 38), (-17, 176, 36), (19, 206, 38), (17, 268, 34), (-19, 268, 30), (-21, -30, 34), (22, -58, 34))):      # strings of bubbles, they rise without end
    y0 = 19.0 if z < 22 else 0.0; q = [moved(pic("bubble", 2.2 + 1.5 * g_.random(), 2.2 + 1.5 * g_.random()), g_.uniform(-1.6, 1.6), 4.0 * j + g_.uniform(0, 2.0), g_.uniform(-1.6, 1.6), ry=0) for j in range(int(h / 4))]; t.mover(part([("pics", mf.concat(q), 1.25)], "shoot", pivot=at_ship(x, y0, z), rot=(0, YAW, 0), world=True, slide=(0, 1, 0), d0=0.0, d1=4.0, period=4))

# =============================================================================================== down the trench: Walter, hammerheads, vents
WK = 5.0; wj = kit.joint("whale", "tail2", WK, True); wp = np.array([(560, -62, 700), (640, -88, 705), (735, -104, 660), (800, -110, 570), (832, -108, 470), (836, -96, 380), (812, -80, 310), (776, -66, 330), (762, -58, 410), (742, -52, 490), (690, -44, 560), (610, -42, 625), (545, -46, 672)], float)
u = np.arange(len(wp)); uu = np.linspace(0, len(wp), 53)[:-1]; wrap = lambda c: np.interp(uu, np.arange(-3, len(wp) + 4), np.concatenate([c[-3:], c, c[:4]])); wp = np.stack([wrap(wp[:, k]) for k in range(3)], 1)      # noqa: E731
for _ in range(6):
    wp = (np.roll(wp, 1, 0) + 2 * wp + np.roll(wp, -1, 0)) / 4
t.mover(part(kit.eyes_for(actor("whale", "front", WK, ahead=True, tint="#e8f0ff"), WK, (2.42, -0.18, 7.68), 0.86, 104), "path", path=wp, d1=6.0, phase=2.0)); hip = kit.egg(10.0, 7.6, 9.0, 14, 8); hip.C[:, :3] = np.float32(np.where(hip.P[:, 1:2] > -1.5, tk.rgb("#2a62ea"), tk.rgb("#5a66d8")) * (0.80 + 0.25 * np.clip(hip.N[:, 1:2], -0.6, 1))); t.mover(part([("cast", r[1].move(*(-wj)), None) for r in actor("whale", "tail", WK, ahead=True, tint="#e8f0ff")] + [("glow", hip.move(0, 1.2, 0.5), None)], "path", path=wp, d1=6.0, phase=2.0 + wj[2] / 6.0))
for p in t.movers[-2:]:
    RANGE[id(p)] = 1100.0
HS = 1436.0; hc = t.off(HS, 27.0, 0); F = t.frame(HS); q = np.arange(28) * TAU / 28; hp = [hc + F @ V(-27.0 * math.cos(a), 0, 27.0 * math.sin(a)) for a in q]; way = np.linalg.norm(np.roll(np.array(hp), -1, 0) - np.array(hp), axis=1).sum(); hk = 7.0
t.hazard("HAMMERHEADS", HS, [part(actor("hammer", "all", hk, ahead=True), "path", path=hp, d1=-5.0 if False else 5.0, phase=way / 5.0 * i / 3, shapes=[tk.capsule((0, 0, -9), (0, 0, 8), 3.4)]) for i in range(3)], sound="hz_train", reach=26)
OP = 1716.0; ox = ((-9.5, 0), (1.0, 2), (10.5, 4)); g_ = np.random.default_rng(41); blow = []
fy = lambda s, lat=0.0: floor_at(s) + 1.0                                      # noqa: E731
for x, ph in ox:                                                             # organ pipes on the floor, each blows a column of bubbles
    p = t.off(OP, x, 0) * [1, 0, 1]; m = mf.lathe([(2.2, -4), (5.4, 7), (5.4, 24), (6.6, 26), (4.6, 26.2)], 14).move(p[0], FLOOR, p[2]); add(flat, m, BRASS, refine=False); add("ink", ink(m, 0.5)); add(flat, mf.disc(4.7, 14).move(p[0], FLOOR + 26, p[2]), INK, refine=False); H = float(t.off(OP, x, 0)[1]) - FLOOR - 26; bb = []
    for i in range(30):
        a, r_, y = g_.uniform(0, TAU), g_.uniform(0, 3.4), g_.uniform(-H, 24); bb.append(("pics", moved(pic("bubble", 5.5, 5.5), r_ * math.sin(a), y, r_ * math.cos(a), ry=heading(OP) + g_.uniform(-30, 30)), 1.25))
    bb += [("glow", octa([(g_.uniform(-3.4, 3.4), g_.uniform(-H, 24), g_.uniform(-3.4, 3.4)) for _ in range(26)], 0.8), "#bff6ff")]
    blow.append(part(bb, "shoot", pivot=t.off(OP, x, 0), world=True, slide=(0, 1, 0), d0=-H - 26.0, d1=0.0, period=6, phase=-ph, shapes=[tk.capsule((0, -H, 0), (0, 21, 0), 3.8)]))
t.hazard("ORGAN VENTS", OP, blow, sound="hz_sluice", reach=6, cue="hz_gust", cue_beat=5.0)
for s, lat, n, h, yw in ((1640, 48, 5, 58, 0), (1660, -52, 7, 70, 0), (1745, 46, 5, 50, 0), (1752, -50, 5, 64, 0), (1520, 44, 5, 46, 0), (1600, -70, 7, 60, 0)):
    t.lamp(t.off(s + 10, lat * 0.55, 0) * [1, 0, 1] + [0, FLOOR + 40, 0], "#ffc070", 1.5, at=26, reach=70)
    for r in beside(kit.organ(n, h, 3.4, "#ffb45a"), s, lat, FLOOR + 1.0, turn=(-18, 18)[lat < 0] + yw):
        add(r[0], r[1], r[2], refine=False)
LIVE = (PINK, LEMON, AQUA, "#9a5cff", CORAL)
for i in range(120):                                                         # living light on the walls and the floor of the deep
    s = g_.uniform(1330, 2010); sg = (-1, 1)[i % 2]; w = wide(s, LEFT if sg < 0 else RIGHT); lat = sg * w * g_.uniform(0.34, 0.74); p = t.off(s, lat, 0)
    if line_distance(p[None], 1290, 2200, 8)[0] < 30 or 1960 < s and abs(lat) < 70:
        continue
    nm, sz = (("weeds0", 13), ("weeds1", 15), ("weeds2", 15), ("weeds0", 17))[i % 4]; paint(moved(pic(nm, sz, sz * (1.32 if nm == "weeds2" else 1), 0, sz * 0.5 - 1), p[0], fy(s) + 1.0, p[2], ry=look_at_line(p, s - 60)), 1.15, soft=True, vis=620)
    if i % 7 == 0:
        c = LIVE[i // 7 % 5]; t.lamp(p * [1, 0, 1] + [0, FLOOR + 16, 0], c, 1.2, at=16, reach=62); prop(kit.horn(g_.uniform(14, 30), g_.uniform(6, 9), c, i // 7 % 2), p[0], FLOOR + 1, p[2] + 6, look_at_line(p, s - 50), vis=900)

g_ = np.random.default_rng(77); dark_ = {}                                  # and somebody looks at you out of every crack
for i, s in enumerate(np.arange(1345, 1960, 8.6)):
    sg = (-1, 1)[i % 2]; w = wide(s, LEFT if sg < 0 else RIGHT); f0 = floor_at(s); D = -min(f0, -1.0); u = g_.uniform(0.35, 0.93); inn = np.interp(u, (0, 0.10, 0.34, 0.42, 0.78, 1.0), (0, 5, 9, 24, 26, 44) if sg < 0 else (0, 5, 11, 13, 15, 26)) * min(1.0, D / 60.0); lat = sg * (w - inn - 7.0); p = t.off(s, lat, 0); y = f0 * u; k = g_.uniform(0.8, 1.7)
    d = t.at(s - 70) - V(p[0], y, p[2]); m = moved(pic("eyes%d" % (0, 1, 2, 1, 0, 3)[i % 6], 9.0 * k, 4.8 * k), rx=float(np.clip(math.degrees(math.atan2(d[1], math.hypot(d[0], d[2]))), -30, 30))); dark_.setdefault(i % 5, []).append(("pics", moved(m, p[0], y, p[2], ry=math.degrees(math.atan2(-d[0], -d[2]))), 1.15))
for i, rows in dark_.items():
    t.mover(group(rows, "hold", window=(0.0, 15.4), period=16, phase=-3.2 * i)); RANGE[id(t.movers[-1])] = 420.0
pl_ = [V(*t.off(s, g_.uniform(-46, 46), g_.uniform(-24, 34))) for s in np.arange(1330, 2000, 3.4)]; pl_ = [p for p in pl_ if line_distance(p[None], 1290, 2010, 6)[0] > 21]      # and small lights that drift there
for i in range(3):
    add(glow, octa(np.array(pl_[i::3]), 0.55), (AQUA, "#b8fff0", PINK)[i], bake=False)

# =============================================================================================== the red carpet: he is an agent, after all
C0, C1 = 1782.0, 1986.0
carpet = lambda x0, x1, y, step=26: t.loft(C0, C1, lambda s: np.array([(x0, FLOOR + y - float(t.at(s)[1])), (x1, FLOOR + y - float(t.at(s)[1]))]), step=step, closed=False)      # noqa: E731
add(damask, carpet(-17, 17, 5.2), 1.0, refine=False, bake=False); [add(flat, carpet(*sorted((sg * 17, sg * 19.4)), 5.6), GOLD, refine=False, bake=False) for sg in (-1, 1)]; add(planks, mf.concat([both(t.loft(C0, C1, lambda s, sg=sg: np.array([(sg * 19.4, FLOOR - 3 - float(t.at(s)[1])), (sg * 19.4, FLOOR + 5.6 - float(t.at(s)[1]))]), step=60, closed=False), 0.4) for sg in (-1, 1)]), "#6a3a8a", refine=False)
for sg in (-1, 1):                                                           # brass posts, a velvet rope, a bulb on every post
    P = [t.off(s, sg * 21.0, 0) * [1, 0, 1] + [0, FLOOR, 0] for s in np.arange(C0, C1 - 8, 17.0)]; add(flat, mf.concat([mf.lathe([(1.8, 0), (0.7, 1.2), (0.6, 13), (1.4, 14)], 7).move(*p) for p in P]), GOLD, refine=False); add(glow, octa(np.array(P) + [0, 16.4, 0], 2.2), LEMON, bake=False)
    for a, b in zip(P[:-1], P[1:]):
        add(glow, path_bar(sag(a + [0, 12.6, 0], b + [0, 12.6, 0], 3.2, 5), [0.62], 4), "#d02048", bake=False)
    for a in P[::3]:
        t.lamp(a + [0, 18, 0], "#ffd070", 1.1, at=14, reach=52)
press = [[], []]
for sg in (-1, 1):                                                           # the press and the fans behind the rope
    for k in range(5):
        s0, s1 = 1800 + 34 * k, 1834 + 34 * k; A, B = (t.off(s, sg * 27.0, 0) * [1, 0, 1] + [0, FLOOR + 0.4, 0] for s in (s0, s1)); press[k % 2].append(crowd(A, B, 12.0, k + (sg > 0)))
for i in (0, 1):
    t.mover(group(press[i], phase=2 * i, slide=(0, 1, 0), d0=-0.6, d1=1.8, period=4))
for k in range(4):                                                           # flash bulbs, one after the other
    P = [t.off(1804 + 40 * j + 10 * k, (-1, 1)[(j + k) % 2] * 25.5, 0) * [1, 0, 1] + [0, FLOOR + 11 + 2 * (j % 2), 0] for j in range(4)]; c = np.mean(P, 0); st = []
    for p in P:
        d = np.array(p) - c; st += [("glow", octa([d], 1.6), "#ffffff"), ("glow", struts([d - [0, 6, 0], d - [6, 0, 0], d - [3.4, 3.4, 0], d - [-3.4, 3.4, 0]], [d + [0, 6, 0], d + [6, 0, 0], d + [3.4, 3.4, 0], d + [-3.4, 3.4, 0]], 0.42, 3), "#fffbe0")]
    t.mover(part(st, "hold", pivot=c, world=True, window=(0.0, 0.35), period=2, phase=-0.5 * k))

# =============================================================================================== THE ANGLER
AK = 18.0; AO = t.at(1987) + V(0, 1.0, 0) - V(0, 0, 5.3 * AK); fishm = lambda m: m.move(*AO)      # noqa: E731
gut_ = ((2008, 17.0, 17.4, 16.6), (2030, 18.6, 20.0, 17.0), (2056, 29.0, 29.0, 19.6), (2090, 33.0, 32.0, 20.4), (2128, 31.0, 28.0, 20.0), (2152, 21.0, 21.0, 18.0), (2172, 17.4, 17.4, 17.2), (2192, 17.4, 17.4, 17.4))
gut = lambda s: [float(np.interp(s, [q[0] for q in gut_], [q[k] for q in gut_])) for k in (1, 2, 3)]      # noqa: E731
bodym, high_ = kit.dentist(actor("angler", "body", AK, ahead=True, tint="#e6ecff")[0][1], AK, False, 3.0); bodym = fishm(bodym); [add(MATS[r[0]], r[1].move(*AO), r[2], refine=False, soft=True) for r in high_]; jet = lambda P: line_distance(P, 1940, 2260) < 18.0                                         # noqa: E731
A_, D_ = t.at(np.arange(2090, 2260, 1.0)), t.fwd(np.arange(2090, 2260, 1.0)); BVH = tk.BVH
hit = BVH(bodym.P[bodym.I].astype(np.float32)).intersect(A_, D_, 1.05)[1] >= 0; OUT = float(2090 + np.flatnonzero(hit).max()) if hit.any() else 2170.0; print("  leaves the angler at s", OUT)
SG_ = np.arange(2008.0, OUT + 8, 2.0)


def in_gut(P):
    P = np.asarray(P, float); Q = t.at(SG_); i = np.array([np.argmin(((Q - p) ** 2).sum(1)) for p in P]); s_ = SG_[i]; v = P - Q[i]; x, y = (v * t.right(s_)).sum(1), (v * t.up(s_)).sum(1); a = np.abs((v * t.fwd(s_)).sum(1)); g = np.array([gut(q) for q in s_]); return ((x / (g[:, 0] * 1.10)) ** 2 + (y / (np.where(y > 0, g[:, 1], g[:, 2]) * 1.10)) ** 2 < 1.0) & (a < 3.0)


bodym = carve(bodym, lambda P: jet(P) | in_gut(P), 2); q = bodym.P[bodym.I]; w_ = np.array([(a, b, 4 - a - b) for a in range(5) for b in range(5 - a)]) / 4.0; sm = np.einsum("kj,njd->nkd", w_, q); bodym = tk.compact(mf.Mesh(bodym.P, bodym.I[~in_gut(sm.reshape(-1, 3)).reshape(len(q), -1).any(1)], bodym.N, bodym.UV, bodym.C)); add(cast, bodym, refine=False, soft=False); jp = kit.joint("angler", "jaw", AK, True); jawm, low_ = kit.dentist(actor("angler", "jaw", AK, ahead=True, tint="#e6ecff")[0][1], AK, True, 3.0); jawm = jawm.move(*(-jp)); low_ = [(r[0], r[1].move(*(-jp)), r[2]) for r in low_]
q = jawm.P[jawm.I].astype(float); w_ = np.array([(a, b, 3 - a - b) for a in range(4) for b in range(4 - a)]) / 3.0; sm = np.einsum("kj,njd->nkd", w_, q).reshape(-1, 3); inside_ = np.zeros(len(q), bool)      # nothing of the jaw shows inside the gullet, open or shut
for a in (5.0, -6.0, -17.0, -29.0):
    c_, s_ = math.cos(math.radians(a)), math.sin(math.radians(a))
    for sg in (1, -1):
        w = sm @ np.array([[1, 0, 0], [0, c_, sg * s_], [0, -sg * s_, c_]]) + AO + jp; far = w[:, 2] < t.at(2014.0)[2]; r_ = np.zeros(len(w), bool); r_[far] = in_gut(w[far]); inside_ |= r_.reshape(len(q), -1).any(1)
jawm = tk.compact(mf.Mesh(jawm.P, jawm.I[~inside_], jawm.N, jawm.UV, jawm.C))
t.hazard("THE BITE", 2008, part([("cast", jawm, None)] + low_, "strike", pivot=AO + jp, world=True, axis=(1, 0, 0), a0=5.0, a1=-29.0, period=8, phase=0, shapes=[tk.box((0, -43, 60), (27, 8, 9)), tk.box((0, -31, 27), (17, 12, 22))]), sound="hz_crusher", reach=32, cue="hz_animatronic", cue_beat=7.0)
lp = kit.joint("angler", "rod0", AK, True); lure = actor("angler", "lure", AK, ahead=True)[0][1].move(*(-lp)); t.mover(part([("cast", lure, 1.15)], "swing", pivot=AO + lp, rot=(20, 0, 0), world=True, axis=(0, 1, 0), a1=9.0, period=8)); RANGE[id(t.movers[-1])] = 1100.0
t.lamp(AO + V(0, 78, 150), "#ffb040", 2.2, at=34, reach=170)
for sg in (-1, 1):
    e = kit.eyeball(15.0, GOLD, VIOLET, 0.55); t.mover(part(e, "swing", pivot=AO + V(sg * 1.28, 3.10, 4.05) * AK, rot=(4, 180 + sg * 10, 0), world=True, axis=(0, 1, 0), a1=12.0, period=16)); RANGE[id(t.movers[-1])] = 1100.0

# =============================================================================================== inside him
def gutline(s, n=22, k=1.0):
    w, u_, d_ = gut(s); a = np.arange(n) * TAU / n - math.pi / 2; lump = 1 + (0.05 * np.sin(3 * a + s * 0.11) + 0.04 * np.sin(5 * a - s * 0.17)) * min(1.0, max(0.0, (w - 17.4) / 8)); x, y = np.cos(a), np.sin(a); return np.stack([x * w * lump * k, np.where(y > 0, y * u_, y * d_) * lump * k], 1)


GE = OUT + 9.0
gs_ = np.append(np.arange(2008.0, GE - 3, 6.0), GE); gm = np.stack([t.at(s) + np.concatenate([gutline(s, 26), gutline(s, 26)[:1]]) @ np.stack([t.right(s), t.up(s)]) for s in gs_]); add(flesh, grid_mesh(gm, uv=np.array([[(j * 160.0 / 26, s - 2008.0) for j in range(27)] for s in gs_]).reshape(-1, 2), out=(t.at(gs_)[:, None] - gm).reshape(-1, 3)), "#ffffff", vis=420); add(flesh, t.loft(OUT - 14, GE, lambda s: gutline(s, 18, 1.18), step=8), "#ff9ac8", refine=False)
thr = []; aa = np.arange(29) * TAU / 28 - math.pi / 2                          # the back of his mouth: a funnel from cheek to cheek
for s, x_, u_, d_ in ((2011.0, 17.2, 17.6, 16.8), (2008.0, 22.5, 21.0, 22.0), (2002.0, 31.0, 23.4, 33.0), (1994.0, 36.5, 24.0, 43.0)):
    c_, s_ = np.cos(aa), np.sin(aa); thr.append(t.at(s) + np.stack([x_ * c_, np.where(s_ > 0, u_, d_) * s_], 1) @ np.stack([t.right(s), t.up(s)]))
thr = np.array(thr); m = grid_mesh(thr, uv=np.array([[(j * 160.0 / 28, 9.0 * i) for j in range(29)] for i in range(4)]).reshape(-1, 2), out=(t.at(1985.0) - thr).reshape(-1, 3)); m.C[:, :3] = np.repeat(np.float32([tk.rgb(c) for c in ("#f04aa0", "#b838b0", "#7a2aa8", "#4a1a80")]), 29, 0); add(flesh, m, None, refine=False, soft=False)
for s, k, c in ((GE, 1.09, PINK), (GE - 5.5, 1.20, "#c02a78"), (2009, 1.05, PINK)):      # lips of the gill, and of the throat
    q = gutline(s, 26, k); add(flat, t.put(kit.ring_skin(np.array([[(x * (1 + r_ * math.cos(b)), y * (1 + r_ * math.cos(b)), 2.6 * math.sin(b)) for x, y in q] for b in np.linspace(0, TAU, 8) for r_ in (0.085,)]), 60.0), s, level=False), c, refine=False)
for i, s in enumerate((2062.0, 2078.0, 2094.0, 2110.0, 2126.0, 2140.0)):     # ribs
    q = gutline(s, 26, 0.965); q = q[3:-2]; m = t.put(pipe_along(np.c_[q, 0 * q[:, :1]], np.array([1.7 * (0.6 + 0.4 * math.sin(math.pi * j / (len(q) - 1))) for j in range(len(q))]), 7), s); add(flat, m, CREAM, vis=420); add("ink", ink(m, 0.3), vis=420)
DF = 2066.0, 2136.0; dfl = lambda du: t.loft(DF[0], DF[1], lambda s: np.array([(-20.0, -18.2), (0, -18.2), (20.0, -18.2)]), step=8, closed=False)      # noqa: E731
for i in (0, 1):                                                             # the dance floor blinks on the beat
    m = dfl(0); m.UV[:] += np.float32((0, 20.0 * i)); c = m.P.mean(0); t.mover(part([("disco", m.move(*(-c)), 1.25)], "hold", pivot=c, world=True, window=(0, 1) if i == 0 else (1, 2), period=2))
for sg in (-1, 1):
    add(flat, t.loft(DF[0], DF[1], sorted([(sg * 20.0, -18.0), (sg * 22.4, -17.4)]), step=8, closed=False), GOLD, refine=False, vis=420)


def ingut(rows, s, lat, vert, turn=0.0, k=1.0, roll=0.0):
    p = t.off(s, lat, vert)
    for r in place(rows, p[0], p[1], p[2], heading(s) + turn, 0, roll, k):
        if r[0] in ("pics", "neon"):
            paint(r[1], 1.0 if r[2] is None else r[2], vis=420)
        else:
            add(r[0], r[1], r[2], refine=False, vis=420)


ingut([("pics", pic("bar", 30, 15, 0, 7.5), 1.15), ("planks", cbox(33, 5.0, 3.4, 0.4).move(0, 2.5, -7), "#a0482c"), ("flat", cbox(34, 0.8, 4.4).move(0, 5.2, -7), GOLD)] + [("flat", mf.lathe([(1.4, 0), (0.4, 0.5), (0.4, 3.0), (1.3, 3.4), (1.2, 4.0), (0.05, 4.1)], 8).move(x, 0, -11.5), RED) for x in (-12, -4, 4, 12)], 2090, -27.0, -17.6, turn=-78)
ingut(inked([("flat", cbox(15, 12.4, 26, 1.2).move(0, 6.8, 13.4), GOLD), ("flat", cbox(15.3, 4.4, 26.2, 1.0).move(0, 3.4, 13.4), RED)], 0.4) + [("pics", pic("bus", 15.6, 13.0, 0, 6.8).move(0, 0, -0.1), 1.1)], 2106, 25.0, -18.6, turn=16, roll=-7)
ingut(kit.boat(24.0), 2127, -23.0, -17.4, turn=-28)
for i, (s, lat, v, sz, yw) in enumerate(((2050, -20.6, 6.5, 11, -46), (2064, 22.6, 8.5, 12, 48), (2088, 27.0, 5.0, 13, 62), (2078, -26.0, 10.5, 11, -60))):
    ingut([("neon", pic("neon%d" % i, sz, sz), 1.6)], s, lat, v, turn=yw)
hr, cn = actor("heart", "all", 8.2), actor("heart", "cone", 8.2); hq = t.off(2150, -21.0, 1.0); hq = t.at(2096) + t.fwd(2096) * 62.0 + V(0, -10, 0); yh = 180.0 + 184.0
lo_ = hr[0][1].P; t.mover(part(hr + cn, "pump", pivot=hq, rot=(0, yh - 180.0, 0), world=True, slide=(0, 0, 1), d0=0, d1=3.4, period=2))
for sg in (-1, 1):
    m = []
    for k in range(3):
        A, B = (t.off(s, sg * 17.5, -17.8) for s in (2068 + 22 * k, 2090 + 22 * k)); m.append(crowd(A, B, 7.6, k + (sg > 0)))
    t.mover(group(m, phase=1 + sg, slide=(0, 1, 0), d0=-0.4, d1=1.5, period=4))
UV_ = 2098.0; ub = [("flat", struts([(0, 0, 0)], [(0, -24, 0)], [1.5], 7), "#ff7ab0"), ("mirror", mf.sphere(5.4, 20, 12).move(0, -28.5, 0), "#ffffff"), ("ink", ink(mf.sphere(5.4, 14, 8).move(0, -28.5, 0), 0.35), None), ("flat", mf.sphere(3.0, 10, 6).move(0, -22.5, 0), PINK)]
t.hazard("UVULA BALL", UV_, part(ub, "swing", UV_, 0.0, 28.0, axis=(0, 0, 1), a1=34.0, period=4, shapes=[tk.capsule((0, -14, 0), (0, -28.5, 0), 5.0)]), sound="hz_reel", reach=6)
for s, x, y, c, lv in ((2030, 0, 8, "#ff6aa8", 1.3), (2056, -10, 14, "#ffd070", 1.3), (2072, 14, 4, AQUA, 1.0), (2090, -14, 2, "#ff5ab0", 1.2), (2106, 12, 16, "#ffe080", 1.2), (2124, -10, 6, "#a070ff", 1.3), (2146, 0, 6, "#ff7ab8", 1.2), (2166, 0, 4, "#ffb0d0", 1.0)):
    t.lamp(t.off(s, x, y), c, lv, at=15, reach=54)
for a, b, r_ in ((2010, 2034, 16.8), (2034.1, 2054, 18.4), (2150.1, GE, 16.8)):
    t.wall(a, b, r=r_)
t.wall(2054.1, 2150, x0=-20.0, x1=20.0, y0=-16.5, y1=22.0)

# =============================================================================================== the wall of sound
g_ = np.random.default_rng(58); beat_ = {}
IN_L, IN_R = ((0, 0), (0.10, 5), (0.34, 9), (0.42, 24), (0.78, 26), (1.0, 44)), ((0, 0), (0.14, 6), (0.40, 13), (0.72, 15), (1.0, 26))
for i, s in enumerate(np.arange(2204, 2606, 6.4)):
    sg = (-1, 1)[i % 2]; w = wide(s, LEFT if sg < 0 else RIGHT); f0 = floor_at(s); D = -min(f0, -1.0); k_ = min(1.0, D / 60.0); u = (0.12, 0.62, 0.38, 0.84, 0.24, 0.72, 0.50, 0.95)[(i // 2) % 8] + g_.uniform(-0.05, 0.05); r_ = g_.uniform(7.0, 13.0); inn = np.interp(u, *zip(*(IN_L if sg < 0 else IN_R))) * k_; lat = sg * max(w - inn - r_ * 1.9 - 8.0, 23.0 + r_); y = f0 * u; p = t.off(s, lat, 0); c = LIVE[(i * 3 + i // 5) % 5]; big = i % 11 == 5; rows = kit.amp(20, 27, 12, ("#5a3ac0", "#b02a80")[i // 11 % 2]) if big else kit.horn(24, r_, c, (i // 2) % 2, wall=True)
    d = t.at(s - 26) - V(p[0], y, p[2]); q = place(rows, p[0], y - (13 if big else 0), p[2], math.degrees(math.atan2(-d[0], -d[2])), 0 if big else float(np.clip(math.degrees(math.atan2(d[1], math.hypot(d[0], d[2]))), -24, 24)))
    beat_.setdefault((i // 16, i % 4 // 2), []).extend(q)
    if i % 3 == 0:
        t.lamp(V(p[0], y, p[2]) + d * 0.42, c, 1.7, at=17, reach=74)
for (k, ph), rows in beat_.items():
    t.mover(group(rows, phase=2 * ph, slide=(0, 1, 0), d0=0.0, d1=2.6, period=4))
for i in range(90):
    s = g_.uniform(2196, 2600); sg = (-1, 1)[i % 2]; w = wide(s, LEFT if sg < 0 else RIGHT); lat = sg * w * g_.uniform(0.25, 0.66); p = t.off(s, lat, 0); f0 = floor_at(s); nm, sz = (("weeds0", 12), ("weeds1", 14), ("weeds2", 14))[i % 3]; paint(moved(pic(nm, sz, sz * (1.32 if nm == "weeds2" else 1), 0, sz * 0.5 - 1), p[0], f0 + 0.6, p[2], ry=look_at_line(p, s - 50)), 1.12, soft=True, vis=560)
MS = 2283.0; mr = []                                                         # morays shoot out of their holes
for sg, y, ph in ((1, 3.0, 0), (-1, -4.0, 4)):
    k = 13.0; rows = kit.eel(sg, -26.0, 66.0, 3.9, ("#ff6a3a", "#1ec8b0")[sg < 0], ("#7a2ad0", "#3a38c8")[sg < 0]); w = 48.0; hole = t.off(MS, sg * (w + 2), y); rk = moved(mf.lathe([(16, 0), (13, 7), (8.5, 9), (7.4, 8)], 12), rz=sg * 90); mm = t.put(rk, MS, sg * (w + 12), y); add(rock, mm, "#8f8ad8", refine=False); add(flat, t.put(facing(moved(mf.disc(8.2, 12), rz=sg * 90), (-sg, 0, 0)), MS, sg * (w + 4.8), y), INK, refine=False)
    mr.append(part(rows, "shoot", MS, 0.0, y, slide=(-sg, 0, 0), d0=-sg * 0 - (w + 34.0), d1=2.0 - 2.4 * k + 24.0, period=8, phase=ph, shapes=[tk.capsule((sg * -2.0 * k, 0, 0), (sg * 9.0, 0, 0), 3.8)]))
t.hazard("MORAYS", MS, mr, sound="hz_train", reach=6, cue="hz_animatronic", cue_beat=7.0)
BD = 2471.0; bp = t.off(BD, -38.0, -22.0); prop(kit.horn(20, 17, "#ff3f9e", 1), bp[0], floor_at(BD), bp[2], look_at_line(bp, BD - 24)); arcs = [("glow", path_bar([t.frame(BD) @ V(r_ * math.sin(a), r_ * math.cos(a) - 14, 0) + [0, 0, 0] for a in np.linspace(-0.9, 0.9, 9)], [0.5], 4), c) for r_, c in ((12, PINK), (18, LEMON), (24, AQUA))]
t.field("BASS DROP", t.at(BD), 26, push=V(0, 1, 0) * 15 + t.right(BD) * 5, sound="hz_dish", phase=0, period=8, on=3)
t.mover(part([(glow, m, tk.rgb(c)) for _, m, c in arcs], "hold", pivot=t.at(BD), world=True, window=(0, 3), period=8, phase=0))  # a field's own meshes would be drawn at the world origin in the game

# =============================================================================================== the jelly disco: a giant clam stands open on the edge of the reef
JS = 2768.0; JC = t.at(JS) * [1, 0, 1]; JY = float(t.at(JS)[1]) - 20.5; bowl, back = kit.clam(66.0); ry_ = heading(JS)
for r in place(bowl, JC[0], JY, JC[2], ry_):
    add(r[0], r[1], r[2], refine=False)
bp = t.off(JS + 6, -58.0, 0)
for r in place(back, bp[0], JY - 6, bp[2], look_at_line(bp, JS - 34)):
    add(r[0], r[1], r[2], refine=False)
stem = mf.lathe([(30, -46), (17, -36), (13, -28), (22, -21)], 14); add(coral, moved(stem, JC[0], JY, JC[2]), "#c04a9a", refine=False)
for i in (0, 1):
    m = mf.disc(66.0 * 0.985, 40); m.UV[:] = np.float32(m.P[:, [0, 2]]) + np.float32((0, 20.0 * i)); t.mover(part([("disco", m, 1.25)], "hold", pivot=V(JC[0], JY + 0.1, JC[2]), rot=(0, ry_, 0), world=True, window=(0, 1) if i == 0 else (1, 2), period=2)); RANGE[id(t.movers[-1])] = 900.0
q = np.arange(48) * TAU / 48; add(glow, octa(np.stack([JC[0] + 71 * np.sin(q), np.full(48, JY + 6.6), JC[2] + 71 * np.cos(q)], 1), 1.5), LEMON, bake=False)
disco_ = [[], []]
for i, (a, y, r_) in enumerate(((-34, 24, 9), (-14, 34, 11), (8, 38, 12), (28, 30, 10), (46, 20, 8), (-50, 16, 8))):      # its own loudspeakers
    disco_[i % 2] += place(kit.horn(20, r_, LIVE[i % 5], i % 2, wall=True), bp[0] + 0, JY + y, bp[2], look_at_line(bp, JS - 34)) if False else place([(r[0], r[1].move(a * 1.05, y + 12, -14.0), r[2]) for r in kit.horn(20, r_, LIVE[i % 5], i % 2, wall=True)], bp[0], JY - 6, bp[2], look_at_line(bp, JS - 34))
for i in (0, 1):
    t.mover(group(disco_[i], phase=2 * i, slide=(0, 1, 0), d0=0, d1=2.2, period=4))
djp = t.off(JS + 4, -40.0, 0); prop(inked([("flat", cbox(24, 7, 8, 0.8).move(0, 3.5, 0), "#4a2ab0")], 0.4) + [("pics", pic("crab", 20, 14.6, 0, 13.0).move(0, 0, 1.0), 1.1), ("pics", pic("reel", 6, 6, -7, 3.6).move(0, 0, -4.2), 1.0), ("pics", pic("reel", 6, 6, 7, 3.6).move(0, 0, -4.2), 1.0), ("neon", pic("neon2", 6, 6, 0, 3.6).move(0, 0, -4.3), 1.4)], djp[0], JY + 0.2, djp[2], look_at_line(djp, JS - 30))
CG = 2768.0; cc = t.at(CG) + V(0, -1.0, 0); F = t.frame(CG); q = np.arange(26) * TAU / 26; lp_ = [cc + F @ V(20.0 * math.sin(a), 1.5 * math.sin(2 * a), 14.0 * math.cos(a)) for a in q]; way = np.linalg.norm(np.roll(np.array(lp_), -1, 0) - np.array(lp_), axis=1).sum(); conga = [("#c86aff", "#5a2ad8", PINK, "eyes0"), (LEMON, "#ff8a2a", RED, "eyes3"), (AQUA, "#2a6af0", LEMON, "eyes1"), (PINK, "#b02ad0", AQUA, "eyes2"), ("#ff9a3a", "#e0306a", LEMON, "eyes0")]
t.hazard("CONGA LINE", CG, [part(place(kit.jelly(5.0, *conga[i], 0.8 * i), yaw=180), "path", path=lp_, d1=4.0, phase=way / 4.0 * (i * 0.105), shapes=[tk.capsule((0, -2.6, 0), (0, 2.6, 0), 3.0)]) for i in range(5)], sound="hz_animatronic", reach=19)
for i in range(3):                                                           # and those who dance on the floor
    a0 = TAU * i / 3; c = JC + V(26 * math.sin(a0), JY + 4.4, 26 * math.cos(a0)); lp_ = [c + V(15 * math.sin(a), 0, 15 * math.cos(a)) for a in q]; t.mover(part(place(kit.jelly(4.6, *conga[(i + 1) % 5], 1.1 * i), yaw=180), "path", path=lp_, d1=(5.0, -5.0, 5.0)[i], phase=3.0 * i))
MJ = t.at(JS) + V(0, 46.0, 0); cap = kit.dome(21.0, 0.86, 26, 7); sk = mf.lathe([(20.9, 0.2), (18.0, -2.6), (9.0, -1.0), (0.05, 1.0)], 26); tn = [("mirror", cap, "#ffffff"), ("flat", sk, "#ff8ac8"), ("ink", ink(cap, 0.55), None), ("glow", octa([(21.3 * math.sin(a), -0.4, 21.3 * math.cos(a)) for a in np.arange(20) * TAU / 20], 1.1), PINK)]; g_ = np.random.default_rng(9)
for i in range(8):
    a = TAU * i / 8; r0 = 15.0; P = np.array([(r0 * math.sin(a) + 2.2 * math.sin(u * 1.1 + i), -2 - 3.6 * u, r0 * math.cos(a) + 2.2 * math.cos(u * 1.3 + i)) for u in range(7)]); tn += [("flat", path_bar(P, [0.35], 4), "#ff8ac8"), ("glow", octa(P[1:], 0.9), LIVE[i % 5])]
t.mover(part(tn, "pump", pivot=MJ, world=True, slide=(0, 1, 0), d0=0.0, d1=5.0, period=4)); RANGE[id(t.movers[-1])] = 1100.0
eyes_ = moved(pic("eyes1", 24.0, 12.8), 0, 9.0, -21.0, rx=16); t.mover(part([("pics", eyes_, 1.1)], "pump", pivot=MJ, rot=(0, heading(JS - 60), 0), world=True, slide=(0, 1, 0), d0=0.0, d1=5.0, period=4)); RANGE[id(t.movers[-1])] = 1100.0
for i, a in enumerate((0, 90, 180, 270)):
    t.lamp(JC + V(34 * math.sin(math.radians(a)), JY + 16, 34 * math.cos(math.radians(a))), (PINK, AQUA, LEMON, "#a070ff")[i], 1.3, at=20, reach=80)

# =============================================================================================== the storm in the cutlery drawer: it turns round a plug hole
SC = t.off(3040, 113.0, 0) * [1, 0, 1]; LVL = 60.0; g_ = np.random.default_rng(66)


def swim(name, w, h, r_, y, a, roll=0.0):
    """A piece of cutlery on its way round the storm's axis, head first, seen from the lane."""
    m = moved(pic(name, w, h), rz=-90 + roll); return ("pics", moved(m, 0, y, r_).rotate(0, math.degrees(a), 0) if False else moved(m, 0, y, -r_).rotate(0, math.degrees(a), 0), 1.05)


for lo, hi, y0, y1, n, a1, ph in ((62, 90, -44, 40, 96, 13.0, 0), (137, 176, -34, 44, 110, 5.0, 3), (92, 134, 30, 58, 56, 9.0, 1)):
    rows = []
    for i in range(n):
        nm, w, h = (("forkfish0", 4.6, 16.4), ("forkfish1", 4.6, 16.4), ("forkfish2", 3.9, 16.7), ("dish", 8.5, 8.5))[(0, 1, 0, 2, 1, 0, 3)[i % 7]]; k = g_.uniform(0.75, 1.3); a = TAU * (i * 0.381966); rows.append(swim(nm, w * k, h * k, g_.uniform(lo, hi), g_.uniform(y0, y1), a, g_.uniform(-16, 16)))
    t.mover(part(rows, "spin", pivot=V(SC[0], LVL, SC[2]), world=True, axis=(0, 1, 0), a1=a1, phase=ph)); RANGE[id(t.movers[-1])] = 640.0
drain = [("flat", mf.lathe([(36, -1), (35, 3), (30, 4.2), (27.5, 2.0)], 30), "#b8c8e0"), ("flat", mf.disc(27.6, 28).move(0, 2.1, 0), "#7c90b8"), ("flat", mf.concat([mf.disc(3.0, 10).move(r_ * math.sin(a), 2.5, r_ * math.cos(a)) for r_, m_ in ((9, 6), (19, 12)) for a in np.arange(m_) * TAU / m_] + [mf.disc(3.0, 10).move(0, 2.5, 0)]), INK)]; prop(inked(drain[:1], 0.6) + drain[1:], SC[0], ground(SC[0], SC[2]) + 0.5, SC[2])
sw = []                                                                      # the whirl over it, a few white lines only
for i in range(4):
    u = np.linspace(0, 1, 26); a = TAU * (i / 4 + 1.5 * u); r_ = 8 + 34 * u ** 1.5; sw.append(("glow", path_bar(np.stack([r_ * np.sin(a), 4 + 66 * u, r_ * np.cos(a)], 1), [0.45], 3), ("#c8fff4", AQUA)[i % 2]))
t.mover(part(sw, "spin", pivot=V(SC[0], 0, SC[2]), world=True, axis=(0, 1, 0), a1=24.0)); RANGE[id(t.movers[-1])] = 640.0
plug = [("flat", mf.lathe([(9, 0), (11.5, 6), (12.5, 6.4), (12.5, 8.6), (0.05, 9.2)], 20), "#2b2450"), ("flat", moved(tk.ring_pipe(3.4, 0.8, 14, 5), 0, 12.0, 0), "#cfd8ea")] + [("flat", moved(tk.ring_pipe(1.7, 0.5, 8, 4).scale(0.72, 1.25, 1), 0, 16.8 + 3.3 * j, 0, ry=90 * (j % 2)), "#cfd8ea") for j in range(17)] + [("pics", kit.bent("eyes2", 15, 8.0, 12.7, 4.4, 5), 1.05)]; t.mover(part(inked(plug[:1], 0.4) + plug[1:], "swing", pivot=V(SC[0], 96, SC[2]), rot=(0, heading(2960) + 25, 0), world=True, axis=(0, 0, 1), a1=6.0, period=8) if False else part([(r[0], r[1].move(0, -72, 0), r[2]) for r in inked(plug[:1], 0.4) + plug[1:]], "swing", pivot=V(SC[0], 122, SC[2]), rot=(0, heading(2960) + 25, 0), world=True, axis=(0, 0, 1), a1=7.0, period=8))
plate_ = lambda r_, y, c="#eef2f8": [("flat", mf.lathe([(r_ * 0.42, y), (r_ * 0.55, y + 0.8), (r_, y + r_ * 0.16), (r_ * 0.98, y + r_ * 0.20), (r_ * 0.52, y + 2.0), (0.05, y + 1.7)], 18), c)]      # noqa: E731
pile = [];
for i, (r_, c) in enumerate(((36, AQUA), (34, PINK), (35, LEMON), (31, "#7a7af0"), (33, AQUA), (28, PINK))):
    q = place(plate_(r_, 0, ("#f4f6fa", c)[i % 2]), (0, 2.4, -2, 1.6, -3, 1)[i], 5.2 * i, (0, -1, 2, 0, 1, -1)[i], roll=(0, 2, -3, 2, -2, 5)[i]); pile += q; m = place([("flat", mf.lathe([(r_ * 0.86, r_ * 0.150 + 0.25), (r_ * 0.93, r_ * 0.168 + 0.25)], 18), c)], (0, 2.4, -2, 1.6, -3, 1)[i], 5.2 * i + 0.2, (0, -1, 2, 0, 1, -1)[i], roll=(0, 2, -3, 2, -2, 5)[i]); pile += [("flat", facing(m[0][1], (0, 1, 0)), (c, "#f4f6fa")[i % 2])]
cup = [("flat", mf.lathe([(9, 0), (10, 2), (16, 7), (21, 17), (22.5, 28), (21.6, 28.6), (20.0, 24), (0.05, 22)], 18), "#fff6e4"), ("flat", moved(tk.ring_pipe(8.0, 2.0, 16, 6).scale(0.85, 1.1, 1), 27.5, 16, 0), "#fff6e4"), ("flat", mf.lathe([(20.4, 18.0), (21.7, 21.0)], 18).scale(1.012, 1, 1.012), PINK)]
for s, lat, rows, k in ((2950, -76, inked(pile, 0.5), 1.0), (3050, -70, inked(cup, 0.5) + [("pics", kit.bent("eyes1", 22, 11.7, 21.8, 15.0, 6), 1.05)], 1.15), (3130, -84, inked(pile[:8], 0.5), 0.85), (3196, -70, inked(cup, 0.5) + [("pics", kit.bent("eyes0", 22, 11.7, 21.8, 15.0, 6), 1.05)], 0.9)):
    p = t.off(s, lat, 0); prop(rows, p[0], ground(p[0], p[2]) - 1.0, p[2], look_at_line(p, s - 70), roll=(0, -9, 4, 12)[int(s) % 4], k=k)
FS = 2957.0; frk = []
for sg, ph in ((1, 0), (-1, 4)):                                             # two forks that are hungry
    an = sg * 52.0; F = t.frame(FS); d = V(-math.sin(math.radians(an)), -math.cos(math.radians(an)), 0); frk.append(part(place(kit.fork(66.0, 16.0, 0 if sg > 0 else 2), 0, 0, 0), "shoot", FS, 0.0, 0.0, rot=(0, 0, -an), slide=tuple(d), d0=-46.0, d1=7.0, period=8, phase=ph, shapes=[tk.box((0, 14.0, 0), (8.0, 14.0, 1.6))]))
t.hazard("HUNGRY FORKS", FS, frk, sound="hz_crusher", reach=6, cue="hz_dish", cue_beat=7.0)
SP = 3140.0; t.hazard("TEASPOON", SP, part(place(kit.spoon(40.0, 14.0), 0, 0, 0), "spin", SP, 25.0, -5.0, a1=22.5, shapes=[tk.capsule((0, 4, 0), (0, 26, 0), 1.6), tk.capsule((0, 29.0, 0), (0, 34.0, 0), 6.6)]), sound="hz_dish", reach=4)

# =============================================================================================== home, toward the light
lh = V(-86, 0, -258); prop(kit.lighthouse(82.0), lh[0], -5, lh[2], look_at_line(lh, 3270), roll=7.0); top_ = lh + V(-11.3, 90, 0)
bm = [("haze", tk.beam((0, 0, sg * 7), (0, -4, sg * 120), 3.0, 17.0, 12, 0.34), "#fff3b0") for sg in (-1, 1)]; t.mover(part(bm, "spin", pivot=top_, world=True, axis=(0, 1, 0), a1=11.25)); RANGE[id(t.movers[-1])] = 900.0
prop(kit.treasure(), 58, -1.5, -300, look_at_line((58, 0, -300), 3260), k=1.35, roll=-5); prop(kit.coins(24, 21, 6, 12), 74, -2, -262, 0)
for s, lat, k in ((3236, -58, 1.0), (3300, 66, 1.2), (3420, -72, 0.9)):       # anchors nobody weighed
    p = t.off(s, lat, 0); an = [("flat", facing(kit.prims.extrude_xy([(-1.6, 0), (1.6, 0), (1.6, 34), (-1.6, 34)], 3.0), None), "#3a4a8c"), ("flat", facing(kit.prims.extrude_xy([(-9, 27), (9, 27), (9, 30), (-9, 30)], 3.0), None), "#3a4a8c"), ("flat", tk.ring_pipe(3.6, 1.0, 14, 5).move(0, 38, 0), "#3a4a8c"), ("flat", pipe_along([(14.5 * math.sin(a), 15 - 15 * math.cos(a), 0) for a in np.linspace(-1.35, 1.35, 11)], np.array([0.5, 1.3, 1.7, 1.9, 2.0, 2.0, 2.0, 1.9, 1.7, 1.3, 0.5]), 7), "#3a4a8c")]; prop(inked(an, 0.45), p[0], -4, p[2], look_at_line(p, s - 60), roll=(-22, 18, -12)[int(s) % 3], k=k)
for i, s in enumerate(np.arange(3190, 3560, 9.0)):
    for sg in (-1, 1):
        lat = sg * g_.uniform(20, 78); p = t.off(s, lat, 0)
        if flat_distance(p[0], p[2], 0, L).min() < 17 or s > L - 200 and abs(lat) < 60 or np.hypot(p[0] - SC[0], p[2] - SC[2]) < 40:
            continue
        nm, w, h = (("weeds0", 12, 12), ("weeds2", 13, 17), ("weeds1", 13, 13), ("snail", 11, 9), ("star", 6, 6), ("turtle", 13, 8.7), ("seahorse", 9, 15), ("weeds2", 10, 13))[int(g_.integers(8))]; k = g_.uniform(0.85, 1.3); paint(moved(pic(nm, w * k, h * k, 0, h * k / 2 - 0.6), p[0], ground(p[0], p[2]) - 0.3, p[2], ry=look_at_line(p, s - 46)), soft=True, vis=540)
g2 = np.random.default_rng(91)                                               # small fish shaped like notes, in shoals that cross high over the lane or beside it
for j, (s, lat, y, n, rr, d1) in enumerate(((90, 0, 24, 14, 40, 3.0), (470, 24, 20, 12, 34, -3.0), (1130, 0, 18, 10, 20, 2.6), (1560, -46, 6, 14, 36, 3.0), (1850, 40, 12, 12, 30, -3.0), (2440, 0, 26, 12, 26, 3.0), (3340, 0, 28, 14, 40, 3.0))):
    c = t.at(s) + V(0, y, 0) + t.right(s) * lat; q = np.arange(20) * TAU / 20; loop_ = [c + V(rr * math.sin(a), 3 * math.sin(3 * a), rr * math.cos(a)) for a in q]; rows = []
    for i in range(n):
        m = pic("note%d" % ((i + j) % 3), 4.4, 3.5); m = moved(m, ry=90); rows.append(("pics", m.move(g2.uniform(-5, 5), g2.uniform(-4, 4), g2.uniform(-14, 14)), 1.1))
    t.mover(part(rows, "path", path=loop_, d1=d1)) if d1 > 0 else t.mover(part([(r[0], r[1].rotate(0, 180, 0), r[2]) for r in rows], "path", path=loop_, d1=d1))

# =============================================================================================== rings
def buoy(n0, n1):
    a = np.radians(np.linspace(n0, n1, 5)); G = np.array([[((17.0 + 1.55 * math.cos(b)) * math.cos(q), (17.0 + 1.55 * math.cos(b)) * math.sin(q), 1.25 * math.sin(b)) for b in np.arange(9) * TAU / 8] for q in a]); C_ = np.array([[(17.0 * math.cos(q), 17.0 * math.sin(q), 0)] * 9 for q in a]); return facing(grid_mesh(G, out=(G - C_).reshape(-1, 3)), None)


def lit(m, c, up=0.30):
    """Paint for things that shine by themselves: lighter toward the top and the pilot, darker below."""
    m = m.copy(); k = 0.80 + up * np.clip(m.N @ tk.unit(V(-0.30, 0.75, -0.60)), -0.6, 1.0); m.C[:, :3] = np.float32(tk.rgb(c) * k[:, None]); return m


bands = [buoy(k * 45 - 14, k * 45 + 14) for k in range(8)]; between = [buoy(k * 45 + 14, k * 45 + 31) for k in range(8)]; ropes = []
for k in range(8):
    a = np.radians(np.linspace(k * 45 + 10, k * 45 + 35, 5)); ropes.append(path_bar([((18.5 + 1.5 * math.sin(math.pi * i / 4)) * math.cos(q), (18.5 + 1.5 * math.sin(math.pi * i / 4)) * math.sin(q), 0) for i, q in enumerate(a)], [0.42], 4))
t.ring_art([(glow, lit(mf.concat(bands), "#ffffff"), None), (glow, lit(mf.concat(between), "#ff2a62"), None), (inkm, ink(mf.concat(bands + between), 0.42)), (glow, lit(mf.concat(ropes), "#ffd86a"), None), (glow, tk.ring_pipe(15.22, 0.26, 48, 4), "#ffe9a0")])
wheel = [(glow, lit(tk.ring_pipe(8.35, 0.95, 32, 7), "#ffb51e", 0.45), None), (inkm, ink(tk.ring_pipe(8.35, 0.95, 24, 6), 0.26)), (glow, tk.ring_pipe(7.32, 0.16, 32, 4), "#fff0a0")]; hd = []
for k in range(8):
    a = TAU * (k + 0.5) / 8; m = moved(mf.lathe([(0.45, 0), (0.42, 0.9), (0.80, 1.7), (0.62, 2.9), (0.72, 3.5), (0.05, 3.9)], 7), 0, 9.0, 0).rotate(0, 0, math.degrees(a)); hd.append(m)
t.gold_art(wheel + [(glow, lit(mf.concat(hd), "#ffc93a", 0.45), None), (inkm, ink(mf.concat(hd), 0.22)), (glow, octa([(9.4 * math.cos(TAU * k / 8), 9.4 * math.sin(TAU * k / 8), -0.8) for k in range(8)], 0.5), "#fff6c8")])

# =============================================================================================== things to take on the way
for s, x, y in ((1045, 14.0, 8.0), (1530, 17.0, -4.0), (1812, -15.0, -9.0), (2377, -17.0, -7.0), (2560, 14.0, 10.0), (3045, 19.0, 6.0)):
    t.gold(s, x, y)
for s in (228, 676, 1330, 2190, 2560, 2660, 3236):
    t.pedals(s)
t.warp(L - 188, L - 6); t.warp(1762, 1956); t.warp(1024, 1210)
t.moment(66, "hz_gust", "ALL HANDS BELOW DECK"); t.moment(500, "hz_reel", "THE TAPE FOREST"); t.moment(872, "hz_crusher", "LATE FOR THE BALL"); t.moment(1284, "hz_gust", "OVER THE EDGE"); t.moment(1770, "hz_animatronic", "HE BOUGHT YOU DINNER"); t.moment(2036, "hz_gust", "YOU ARE DINNER"); t.moment(2196, "hz_dish", "THE WALL OF SOUND"); t.moment(2660, "hz_animatronic", "JELLY DISCO"); t.moment(2915, "hz_dish", "MIND THE CUTLERY")



def pictures_of(args):
    for q in [a for a in args if a.startswith("--at=")]:                     # --at=640,1200:0:0:40  full-size pictures: s : lat : vert : degrees to the right : degrees up : seconds after GO
        for k in q[5:].split(","):
            v = [float(x) for x in k.split(":")]; tm = v[5] if len(v) > 5 else (v[0] % L) / 46.0; v += [0.0] * 5; F = t.frame(v[0]); a, b = math.radians(v[3]), math.radians(v[4]); e = t.off(v[0], v[1], v[2] + 0.8); t.shot("at-%s" % k.replace(":", "_"), e, e + F @ V(math.sin(a) * math.cos(b), math.sin(b), math.cos(a) * math.cos(b)) * 20, t=tm, W=1600, H=900, ss=2 if "--fine" in args else 1)
    for q in [a for a in args if a.startswith("--eye=")]:                    # --eye=name:x:y:z:lookx:looky:lookz
        for k in q[6:].split(","):
            v = k.split(":"); w = [float(x) for x in v[1:]]; t.shot("eye-" + v[0], w[:3], w[3:6], 60, 10.0, 1500, 950, 1)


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


def ledger(top=16):
    """Where the triangles go."""
    n = {}
    for it in t.items:
        q = COUNT.get(id(it), 0); n[q] = n.get(q, 0) + it.mesh.nt
    src = open(__file__).read().split("\n"); print("  triangles by line: " + "; ".join("%d %s" % (v, src[q - 1].strip()[:46]) for q, v in sorted(n.items(), key=lambda r: -r[1])[:top])); q = {}; [q.__setitem__(WHERE.get(id(p), 0), q.get(WHERE.get(id(p), 0), 0) + sum(m.nt for _, m in p.meshes)) for p in t._parts()]; print("  MOVERS_AT " + "; ".join("%d L%d %s" % (v, w, src[w - 1].strip()[:40]) for w, v in sorted(q.items(), key=lambda r: -r[1])[:22])); q = {}; [q.__setitem__(COUNT.get(id(i), 0), q.get(COUNT.get(id(i), 0), 0) + len(i.mesh.P)) for i in t.items]; [q.__setitem__(WHERE.get(id(p), 0), q.get(WHERE.get(id(p), 0), 0) + sum(len(m.P) for _, m in p.meshes)) for p in t._parts()]; print("  CORNERS " + "; ".join("%d L%d %s" % (v, w, src[w - 1].strip()[:30]) for w, v in sorted(q.items(), key=lambda r: -r[1])[:26])); print("  movers: %d parts, %d triangles" % (len(t._parts()), sum(m.nt for p in t._parts() for _, m in p.meshes)))


for p in t._parts():                                                         # what swims a route waits on it, not under the start line, until the game moves it for the first time
    if p.move == "path":
        p.pivot = V(p.path[0])
for p in t._parts():                                                         # how far away moving things are drawn
    P = np.concatenate([m.P for _, m in p.meshes]) if p.meshes else np.zeros((1, 3)); RANGE[id(p)] = RANGE.get(id(p)) or float(np.clip(24.0 * np.linalg.norm(P.max(0) - P.min(0)), 300.0, 900.0))
STILL = 84000                                                                # triangles that stand still, after the light has split the ones it needs
MEDALS = dict(bronze=83.0, silver=74.5, gold=66.5, raceGold=213.5)           # seconds, engine run of Dec 28: strong pilot 67.1 best lap, 209.3 race; gold = best lap - 1 %, silver 1.12 x, bronze 1.25 x gold, race + 2 %


def medals():
    """Measured medal times instead of the kit's guess from the lap length."""
    if MEDALS is None:
        return
    path = os.path.join(t.out, "track.json"); d = json.load(open(path)); m = dict(MEDALS); d["raceGold"] = m.pop("raceGold"); d["medals"] = m; json.dump(d, open(path, "w"), separators=(",", ":"))


def slim():
    """The big picture sheets keep only what the lap shows: the game folder must stay under 18 MB. Rewrites tx_*cast*.jpg and tx_*pictures*.png in the build folder; no picture on the track changes."""
    from PIL import Image, ImageDraw, ImageFilter
    rows = json.load(open(os.path.join(t.out, "map.json")))["materials"]; done = []
    for name in ("cast", "pics"):
        k = [i for i, r in enumerate(rows) if r["name"] == name][0]; path = os.path.join(t.out, rows[k]["color"]); im = Image.open(path); im.load(); W = im.size[0]; mask = Image.new("L", im.size); dr = ImageDraw.Draw(mask)
        for mat, _, A, I in tk.Look._read(os.path.join(t.out, "geometry.bytes")):
            if mat == k:
                q = A[:, 6:8].astype(float) * rows[k]["uvScale"][0]; q -= np.floor(q.min(0) + 1e-3); q[:, 1] = 1 - q[:, 1]
                for a in q[I] * W:
                    dr.polygon([tuple(p) for p in a], fill=255, outline=255)
        used = np.asarray(mask) > 0; near = np.asarray(mask.filter(ImageFilter.MaxFilter(25))) > 0; a = np.asarray(im).astype(float).copy(); fill = np.zeros((W, W, 3)); B = 64      # 12 pixels round everything stay for the smaller mip levels
        for y in range(0, W, B):
            for x in range(0, W, B):
                u = near[y:y + B, x:x + B]; c = a[y:y + B, x:x + B, :3]; fill[y:y + B, x:x + B] = c[u].mean(0) if u.any() else a[..., :3][used].mean(0)
        a[..., :3] = np.where(near[..., None], a[..., :3], fill); size = os.path.getsize(path)
        if name == "cast":
            Image.fromarray(a.astype(np.uint8), "RGB").save(path, quality=86, optimize=True)
        else:
            a[..., 3] = np.where(near, np.round(a[..., 3] / 17) * 17, 0); a[..., :3] = np.round(a[..., :3] / 255 * 63) * 255 / 63; Image.fromarray(np.uint8(np.round(a)), "RGBA").save(path, optimize=True)
        done.append("%s %.2f -> %.2f MB (%d%% used)" % (name, size / 1e6, os.path.getsize(path) / 1e6, 100 * used.mean()))
    print("  slim: " + ", ".join(done) + "; game folder %.2f MB" % (sum(os.path.getsize(os.path.join(t.out, f)) for f in os.listdir(t.out)) / 1e6))


# =============================================================================================== build
if __name__ == "__main__":
    fit_walls(); ledger(); t.build(triangles=STILL); slim(); medals()
    if "--look" not in sys.argv:                                             # --look: pictures only, no rules checked
        t.check(); wall_faults()
    pictures_of(sys.argv)
    if "--fly" in sys.argv:
        t.fly(24, W=640, H=400); t.overview()
    for q in [a for a in sys.argv if a.startswith("--to=")]:                 # --to=<project>: install into another copy of the game (a test copy)
        tk.GAME = q[5:]; tk.TRACKS = os.path.join(tk.GAME, "Assets/StreamingAssets/PlayableR23/Tracks"); t.install()
