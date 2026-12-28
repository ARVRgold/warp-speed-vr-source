"""WINDFALL: a storm tamed by punks. The lap starts among the fans, flies through windmill cathedrals that stand in a lake, over the crest of a dam
that has a face, into its mouth and down its throat, out of a tap into a mosh pit of solar flowers, up through a dairy where storm clouds are milked
for lightning, down to a tide mill that works a moon on a chain, past the last oil pumps, and back up round a tornado on a leash."""
import json
import math
import os
import sys

import numpy as np

import trackkit as tk
from trackkit import V, mf, moved

t = tk.Track("windfall", "WINDFALL", song="windfall", bpm=144, tagline="a storm on a leash", far=1600)
LAKE, VALE, SEA = 100.0, 0.0, -6.0                                           # water behind the dam, valley floor, the tide
START_Y = 127.0
UPR = V(0, 1, 0)

# =============================================================================================== the line
pen = t.pen(0, START_Y, 0, heading=0)
pen.straight(150, 0).mark("fans_end").arc(150, 42, 0).mark("nave1").straight(110, 0).mark("nave1_end")       # the fans; the first cathedral
pen.arc(120, -38, 6).straight(60, 4).arc(120, 60, -2).mark("nave2").straight(105, 0).mark("nave2_end")        # open water; the ruined one
pen.arc(150, 32, 8).straight(40, -3).mark("crest")                                                             # along the top of the dam, over the edge
pen.straight(118, -103).mark("basin").arc(70, 52, -17).arc(70, 120, -1).mark("face_view").straight(118, 0).mark("mouth")       # down its shoulder, round, and there is the face
pen.straight(40, 0).arc(78, -180, 0).straight(56, 0).mark("tap")                                              # throat, runner wheel, out of the tap
pen.straight(70, 8).arc(95, 48, 14).arc(105, -56, 10).straight(40, 4).mark("flowers_end").arc(88, 98, 22)     # the solar flowers
pen.straight(60, 14).mark("dairy").arc(150, -30, 12).arc(150, 44, 4).straight(90, -5).mark("dairy_end")        # up among the clouds
pen.straight(100, -70).mark("sea").arc(88, 34, -15).arc(88, 40, -2).straight(170, 0).mark("mill_end").arc(110, 34, 3)          # down to the tide
TR, TT = 70.0, 450.0
pen.straight(100, 0).mark("pumps").arc(140, -30, 0)                                                           # the pump graveyard
pen.go(TR + 24, 24, -258 - TR, 270, r=125.0, turns="lsr").straight(24, 0).mark("twister")
TWIST = V(pen.x, 0, pen.z + TR); pen.arc(TR, TT, START_Y + 3 - pen.y).mark("top")                             # once and a quarter round the tornado
pen.go(0, START_Y, -215, 0, r=150.0).mark("yard").straight(215, 0)
pen.pts.pop()
t.line(pen)
S, L = t.s, t.length
print("twister", TWIST.round(1), "ends", round(pen.x, 1), round(pen.z, 1))
if "--line" in sys.argv:
    t.plan(); sys.exit()

import windfall_art as art                                                   # noqa: E402
from windfall_art import BLOOD, BONE, BOTTLE, COBALT, CORAL, CORN, GRASS, INK, JADE, MINT, PEACH, RED, SKY, SLATE  # noqa: E402
from windfall_kit import at, cbox, carve, facing, grid_mesh, ink, inside, lumps, mix, octa, on, path_bar, pic, pipe_along, plate, pointed, quads, ring_skin, sag, shade, shell, struts, two, upright  # noqa: E402,F401
import windfall_kit as kit                                                   # noqa: E402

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

# =============================================================================================== rings, extras
t.gates = [0, 80, 160, 226, 312, 392, 480, 566, 700, 790, 868, 985, 1062, 1140, 1228, 1342, 1404, 1506, 1572, 1658, 1752, 1812, 1902, 1990, 2080, 2166, 2226, 2322, 2380, 2478, 2560, 2646, 2738, 2852, 2946, 3056, 3176, 3238, 3346, 3440, 3530, 3650, 3740, 3856, 3950, 4046, 4150]
t.radius(255, 375, 12.0); t.radius(630, 745, 13.0); t.radius(1326, 1735, 10.6)
for s, x, y in ((436, -17.0, 6.0), (1100, 16.0, -4.0), (2034, 15.0, 9.0), (2602, -14.0, 10.0), (3000, 15.0, 8.0), (3695, 16.0, 2.0)):
    t.gold(s, x, y)
for s in (520, 1020, 1705, 2120, 2900, 3486):
    t.pedals(s)
t.warp(2480, 2642); t.warp(4046, L - 6)
t.moment(246, "hz_gust", "THE WIND CHURCH"); t.moment(862, "hz_waterfall", "DAM FACE"); t.moment(1340, "hz_crusher", "DOWN THE HATCH"); t.moment(1735, "hz_sluice", "OUT OF THE TAP"); t.moment(2196, "hz_lightning", "THUNDER DAIRY"); t.moment(2486, "hz_gust", "MOONFALL"); t.moment(3440, "hz_gust", "TWISTER ON A LEASH")

# =============================================================================================== air, light, materials
SKYFILE = os.path.join(tk.STAGE, t.slug, "sky-%s.png" % art.rev(art.sky))
if not os.path.exists(SKYFILE):
    art.sky(SKYFILE)
t.sky("#dcf0e6", "#ffdcbc", "#9a5a48", light=0.86, floor=(0.075, 0.085, 0.080), panorama=SKYFILE); t.fog("#ffd4b0", 0.00044); t.sun(166, 46, "#fff0d2", 1.10, glow=0.0); t.racers_light("#e6f2ea", "#f4d4b4", "#7a6a5c", 1.0)
t.cell = 520.0; t.exposure = 1.0; t.par = 43.0; t.roof = 190.0


def M(name, gen, **k):
    return t.mat(name, gen, **k, rev=art.rev(gen))


stone = M("stone", art.stone, tile=32.0, size=1024, relief=0.0); timber = M("timber", art.timber, tile=8.0, relief=0.0); iron = M("iron", art.iron, tile=6.0, relief=0.15); flat = M("flat", art.flat_paint, tile=9.0, size=256, relief=0.0); slate = M("slate", art.slates, tile=18.0, relief=0.0)
tulips = M("tulips", art.tulips, tile=130.0, size=1024, relief=0.0); lake = M("lake", art.scales, tile=110.0, size=1024, relief=0.0); surf = M("surf", art.surf, tile=110.0, size=1024, relief=0.0); mud = M("mud", art.mud, tile=60.0, size=512, relief=0.0); flesh = M("flesh", art.flesh, tile=34.0, size=1024, relief=0.0); storm = M("storm", art.storm, tile=60.0, size=1024, relief=0.0)
pics = M("pics", art.pictures, kind="cut", tile=art.PM, size=art.SIZE, relief=0.0); glow = t.mat("glow", kind="glow", emit=1.3); haze = t.mat("haze", kind="beam")
neon = tk.Mat(); neon.name, neon.kind, neon.m, neon.emit = "neon", "glow", pics.m, 0.5                      # pictures that shine
hull = tk.Mat(); hull.name, hull.kind, hull.m, hull.emit = "hull", "hull", flat.m, 0.0                      # ink lines: outside the bake, same draw call as flat paint
for q in t.mats.values():                                                    # unshaded materials never read roughness or occlusion: leave those maps out (half the memory)
    if q.m.unshaded and q.m.gen:
        q.m.textures = lambda f=q.m.textures: {k: v for k, v in f().items() if k != "orm"}
COUNT, HELPERS = {}, ("paint", "put", "add", "solid", "lay")


def add(mat, mesh, tint=None, **k):
    n = len(t.items); t.add(mat, mesh, tint=tint, **k); f = sys._getframe(1)
    while f.f_code.co_name in HELPERS:
        f = f.f_back
    for it in t.items[n:]:
        COUNT[id(it)] = f.f_lineno


def paint(mesh, tint=1.0, **k):
    """A picture that keeps its own colors: fluorescent paint."""
    add(pics, mesh, tint, bake=False, **k)


def put(mat, mesh, s, lat=0.0, vert=0.0, tint=None, ry=0.0, rz=0.0, rx=0.0, level=True, **k):
    add(mat, t.put(mesh, s, lat, vert, level=level, rx=rx, ry=ry, rz=rz), tint, **k)


def solid(mat, mesh, tint=None, line=0.35, **k):
    """A thing with an ink line round it."""
    k.setdefault("refine", False); add(mat, mesh, tint, **k); add(hull, ink(mesh, line), INK, soft=True, refine=False, **{a: b for a, b in k.items() if a == "vis"})


def spot(s, lat=0.0, y=0.0, yaw=0.0):
    """A level frame beside the line: lat meters to the right of it, at height y, z along the track."""
    p = t.off(s, lat, 0); m = np.eye(4); m[:3, :3] = t.frame(s, True) @ tk.rot_euler(0, yaw, 0)[:3, :3]; m[:3, 3] = (p[0], y, p[2]); return m


def ground(x, y, z, yaw=0.0):
    m = tk.rot_euler(0, yaw, 0).copy(); m[:3, 3] = (x, y, z); return m


def lay(mat, mesh, m, tint=None, **k):
    add(mat, mesh.copy().transform(m), tint, **k)


def toward(p, s):
    """The yaw that turns a picture (which faces -z) from p toward the line at s."""
    d = t.at(s) - V(p); return math.degrees(math.atan2(-d[0], -d[2]))


def line_distance(P, s0, s1, step=1.0):
    P = np.asarray(P, float).reshape(-1, 3); Q = t.at(np.arange(s0, s1, step)); d = np.full(len(P), 1e9)
    for q in Q:
        d = np.minimum(d, np.linalg.norm(P - q, axis=1))
    return d


def clear_of(x, z, s0=0.0, s1=None):
    """Distance on the map from a spot to the line."""
    q = np.arange(s0, L if s1 is None else s1, 6.0); P = t.at(q); return np.hypot(P[:, 0] - x, P[:, 2] - z).min()


# =============================================================================================== the lie of the land: a lake on a table, a valley below, the sea in its corner
RIM = [(486, 1500), (478, 1100), (492, 900), (462, 790), (446, 724), (446, 380), (446, 340), (446, 322), (446, 294), (440, 262), (412, 190), (418, 90), (396, 10), (340, -58), (262, -84), (196, -112), (128, -136), (60, -146), (-20, -150), (-90, -166), (-200, -170), (-420, -236), (-760, -236), (-1550, -300)]
TABLE = RIM + [(-1550, 1500)]
_sx = np.array([-1600, 330, 400, 452, 480, 520, 620, 760, 900, 1050, 1700.0]); _sz = np.array([-470, -470, -455, -395, -300, -232, -205, -196, -170, -196, -150.0])
shore = lambda x: np.interp(x, _sx, _sz) + 7 * np.sin(np.asarray(x) * 0.045) + 4 * np.sin(np.asarray(x) * 0.11 + 1)  # noqa: E731
MUD = [(486, -300), (456, -232), (430, -196), (380, -150), (350, -100), (240, -110), (120, -152), (-60, -176), (-190, -210), (-230, -330), (-160, -440), (0, -500), (460, -500), (470, -400)]
gx, gz = (q.reshape(-1) for q in np.meshgrid(np.arange(-1470, 1960, 60.0), np.arange(-1470, 1480, 60.0))); far = np.hypot(gx - 250, gz - 120) < 1480
deep = lambda x, z, m=45: np.all([inside(TABLE, x + a * m, z + b * m) for a in (-1, 1) for b in (-1, 1)], axis=0)  # noqa: E731
high = np.any([inside(TABLE, gx + a * 31, gz + b * 31) for a in (-1, 0, 1) for b in (-1, 0, 1)], axis=0)
add(lake, carve(quads(gx[far & high], gz[far & high], LAKE, 60.0), lambda P: ~inside(TABLE, P[:, 0], P[:, 2]), 4), refine=False)
low = far & ~deep(gx, gz) & (gz + 30 > shore(gx)) & ~np.all([inside(MUD, gx + a * 32, gz + b * 32) for a in (-1, 1) for b in (-1, 1)], axis=0);  _bank = lambda x: np.interp(x, np.arange(330, 1500, 30.0), shore(np.arange(330, 1500, 30.0)))  # noqa: E731
add(tulips, kit.trim(quads(gx[low], gz[low], VALE, 60.0), lambda P: P[:, 2] - _bank(P[:, 0]) - 0.05), refine=False)
wet = far & (gz - 32 < np.max([shore(gx + q) for q in (-32, -16, 0, 16, 32)], axis=0) + 14); sea = quads(gx[wet], gz[wet], SEA, 60.0); add(surf, sea, refine=False)
mx, mz = (q.reshape(-1) for q in np.meshgrid(np.arange(-240, 500, 30.0), np.arange(-510, -80, 30.0))); k = np.any([inside(MUD, mx + a * 16, mz + b * 16) for a in (-1, 0, 1) for b in (-1, 0, 1)], axis=0) & ~deep(mx, mz, 20)
_e = [(V(x0, 0, z0), V(x1, 0, z1)) for (x0, z0), (x1, z1) in zip(MUD, MUD[1:] + MUD[:1])]


def in_mud(P):
    """How far inside the graveyard's border, and on dry land."""
    d = np.full(len(P), 1e9)
    for A, B in _e:
        f = np.clip(((P[:, 0] - A[0]) * (B - A)[0] + (P[:, 2] - A[2]) * (B - A)[2]) / ((B - A) ** 2).sum(), 0, 1); q = A + f[:, None] * (B - A); d = np.minimum(d, np.hypot(P[:, 0] - q[:, 0], P[:, 2] - q[:, 2]))
    return np.minimum(np.where(inside(MUD, P[:, 0], P[:, 2]), d, -d), P[:, 2] - _bank(P[:, 0]) - 0.05)


add(mud, kit.trim(quads(mx[k], mz[k], VALE + 0.35, 30.0), in_mud), refine=False)
for A, B in _e:                                                              # an ink line along the border
    n = tk.unit(np.cross(B - A, [0, 1.0, 0])); m = max(2, int(np.linalg.norm(B - A) / 9)); c = A + np.linspace(0, 1, m + 1)[:, None] * (B - A); c[:, 1] = VALE + 0.62; w = 0.55 + 0.35 * np.sin(np.arange(m + 1) * 2.1 + A[0]); dry = c[:, 2] > shore(c[:, 0]) + 1; c, w = c[dry], w[dry, None]
    if len(c) > 1:
        add(flat, facing(grid_mesh(np.stack([c - n * w, c + n * w], 1)), (0, 1, 0)), INK, refine=False)

xs = np.arange(330, 1500, 30.0)
for a, b in zip(xs[:-1], xs[1:]):                                            # the bank, and a breaker on it
    A, B = V(a, -8, float(shore(a))), V(b, -8, float(shore(b))); add(flat, facing(mf.Mesh([A, B, B + [0, 8.4, 0], A + [0, 8.4, 0]], [(0, 1, 2), (0, 2, 3)], [(0, 0, -1)] * 4, [(0, 0), (30, 0), (30, 8), (0, 8)]), (0, 0, -1)), "#7a4a34", refine=False)
    paint(upright(A + [0, 1.0, -7], B + [0, 1.0, -7], 6.4, "claw"), soft=True)


SKIN = {}


def cliff(poly, y0, y1, seed=3, bulge=9.0):
    """A rock wall under a rim line: ledges, folds, a talus foot. The land is on the right-hand side of the line as you walk along it."""
    P = np.asarray(poly, float); d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); near = lambda q: 14.0 if abs(q[0] - 250) < 520 and abs(q[1] - 100) < 560 else 60.0  # noqa: E731
    S_, s = [0.0], 0.0
    while s < d[-1]:
        s += near([np.interp(s, d, P[:, 0]), np.interp(s, d, P[:, 1])]); S_.append(min(s, d[-1]))
    S_ = np.array(S_); X, Z = np.interp(S_, d, P[:, 0]), np.interp(S_, d, P[:, 1]); tx, tz = np.gradient(X), np.gradient(Z); n = np.stack([-tz, tx], 1); n /= np.maximum(np.linalg.norm(n, axis=1), 1e-6)[:, None]; r = np.random.default_rng(seed); Y = np.array([y1, y1 - 7, y1 - 9, y1 - 34, y1 - 37, y1 - 64, y1 - 67, y0 + 10, y0]); out = np.array([0, 1.0, 3.0, 4.5, 8.0, 9.0, 12.5, 14.0, 21.0]) / 14.0 * bulge
    fold = 3.2 * np.sin(S_ * 0.21) + 2.4 * np.sin(S_ * 0.097 + 1); G = np.zeros((len(Y), len(S_), 3))
    for i, y in enumerate(Y):
        o = out[i] + (fold + r.uniform(-1.6, 1.6, len(S_))) * min(1, i / 2.0) * 0.8; G[i] = np.stack([X + n[:, 0] * o, np.full(len(S_), y), Z + n[:, 1] * o], 1)
    SKIN[tuple(poly[0])] = (S_, Y, G) if bulge else SKIN[tuple(poly[0])]; m = grid_mesh(G, uv=np.stack([np.tile(S_, len(Y)), np.repeat(Y, len(S_))], 1)); return m, np.stack([X, Z], 1), n


i0 = RIM.index((446, 724)); i1 = RIM.index((446, 380))
for poly in (RIM[:i0 + 1], RIM[i1:]):
    m, _, n = cliff(poly, VALE - 2, LAKE); d = np.asarray(m.N, float); w, _, nn = cliff(poly, VALE - 2, LAKE, bulge=0.0); out = np.tile(nn, (9, 1)); m = m if (d[:, 0] * out[:, 0] + d[:, 2] * out[:, 1]).sum() > 0 else m.flip()
    g = m.P[m.I]; c = g.mean(1); m = shade(m, "#5f9a86", "#e4dcb8", VALE, LAKE, 5); m = carve(m, lambda P: line_distance(P, 1670, 1750) < 15.2, 4); add(stone, m, refine=False)
    q = np.asarray(poly, float); w = np.linalg.norm(q - [250, 100], axis=1) < 700
    for a, b, ok in zip(q[:-1], q[1:], w[:-1] | w[1:]):
        if ok:
            u = b - a; u = u / np.linalg.norm(u); add(stone, mf.prims.beam((a[0], LAKE + 0.4, a[1]), (b[0], LAKE + 0.4, b[1]), 3.4, 2.6) if hasattr(mf, "prims") else struts([(a[0], LAKE + 0.4, a[1])], [(b[0], LAKE + 0.4, b[1])], 2.2, 4), "#fbeccb", refine=False)

# =============================================================================================== the dam and its face
ZM, YM, CREST = float(t.at(S("mouth"))[2]), float(t.at(S("mouth"))[1]), 107.0
arch_ = lambda z: 26.0 * ((np.asarray(z, float) - 552) / 172) ** 2 + 443.0  # noqa: E731
face_x = lambda z, y: arch_(z) + 17.0 * np.clip(1 - np.asarray(y, float) / CREST, 0, 1) ** 1.6  # noqa: E731
zz, yy = np.arange(378, 727, 8.0), np.concatenate([[-2], np.arange(6, 106, 9.0), [CREST]]); G = np.stack([np.stack([face_x(zz, y), np.full(len(zz), y), zz], 1) for y in yy]); w = grid_mesh(G, uv=np.stack([np.tile(zz, len(yy)), np.repeat(yy, len(zz))], 1)); w = w if w.N[:, 0].sum() > 0 else w.flip()
MW, MH, MY = 37.0, 17.6, YM - 0.5                                            # half width, half height, middle of the open mouth
gape = lambda P: ((P[:, 2] - ZM) / MW) ** 2 + ((P[:, 1] - MY) / MH) ** 2 < 1  # noqa: E731
add(stone, carve(w, gape, 4), "#fff0d0")
top = grid_mesh(np.stack([np.stack([arch_(zz) - q, np.full(len(zz), CREST), zz], 1) for q in (0.0, 13.0)])); add(stone, facing(top, (0, 1, 0)), "#fff0d0", refine=False); back = grid_mesh(np.stack([np.stack([arch_(zz) - 13.0, np.full(len(zz), y), zz], 1) for y in (LAKE - 1, CREST)])); add(stone, facing(back, (-1, 0, 0)), "#cfe0c8", refine=False)
for q, y, h in ((0.0, CREST, 2.6), (13.0, CREST, 2.6)):                      # the parapet
    P = np.stack([arch_(zz) - q, np.full(len(zz), y + h / 2), zz], 1); add(stone, struts(P[:-1], P[1:], 1.7, 4), "#ffdca8", refine=False)
for z_ in (375.0, 727.0):                                                     # a tower where dam and cliff meet
    a_ = np.linspace(0, 2 * math.pi, 15); H_ = [(-2, 26.0), (10, 23.5), (CREST - 6, 21.0), (CREST - 3, 24.5), (CREST + 7, 24.5), (CREST + 7.1, 21.0)]; G = np.stack([np.stack([463 + r * np.cos(a_), np.full(15, y), z_ + r * np.sin(a_)], 1) for y, r in H_]); m = grid_mesh(G, uv=np.stack([np.tile(a_ * 22.92, len(H_)), np.repeat([y for y, _ in H_], 15)], 1))
    m = m if (m.N[:, 0] * (m.P[:, 0] - 463) + m.N[:, 2] * (m.P[:, 2] - z_)).sum() > 0 else m.flip(); add(stone, shade(m, "#5f9a86", "#ffe9c4", -2, CREST, 5), refine=False)
    G = np.stack([np.stack([463 + r * np.cos(a_), np.full(15, y), z_ + r * np.sin(a_)], 1) for y, r in ((CREST + 6, 27.5), (CREST + 21, 15.0), (CREST + 52, 0.4))]); m = grid_mesh(G); m = m if m.N[:, 1].sum() > 0 else m.flip(); add(slate, m, "#ff5a48", refine=False); m = grid_mesh(np.stack([np.stack([463 + r * np.cos(a_), np.full(15, CREST + 6.0), z_ + r * np.sin(a_)], 1) for r in (23.0, 27.5)])); add(flat, facing(m, (0, -1, 0)), "#7a2018", refine=False); k_ = [(26.5, CREST + 6.0, 1.1), (21.6, CREST - 6.0, 0.9)]
    for r, y, w_ in k_:
        P = np.stack([463 + r * np.cos(a_), np.full(15, y), z_ + r * np.sin(a_)], 1); add(flat, struts(P[:-1], P[1:], w_, 4), INK, refine=False)
fy = lambda z, y, d=0.6: V(float(face_x(z, y)) + d, y, z)                    # a spot on the face; noqa: E731
b_ = np.linspace(0, 2 * math.pi, 49)[:-1]; lipP = np.stack([face_x(ZM + MW * np.cos(b_), MY + MH * np.sin(b_)) + 0.8, MY + MH * np.sin(b_), ZM + MW * np.cos(b_)], 1)
SF = next(s for s in np.arange(S("mouth") - 60, S("mouth") + 60, 0.5) if t.at(s)[0] < face_x(ZM, YM)); SC = SF + 34.0       # the lips; where the cavity has become a round throat
rows = [];
for u in np.linspace(0, 1, 7):                                               # the mouth: wide as the grin outside, round as the throat inside
    c = t.off(np.full(48, SC), 13.4 * np.cos(b_), 13.4 * np.sin(b_)); k = u ** 0.8; rows.append(lipP * (1 - k) + c * k)
cave = ring_skin(np.array(rows), 70.0).flip(); cave.UV[:, 1] *= 136.0 / cave.UV[:, 1].max(); add(flesh, cave); pl = np.concatenate([lipP, lipP[:2]]); lip = pipe_along(pl + [1.0, 0, 0], 3.3, 8); add(flat, lip, RED, refine=False); add(hull, ink(lip, 0.7), INK, soft=True)
ang = np.linspace(0.16, math.pi - 0.16, 10)
for sg in (1, -1):                                                           # teeth that stand still, along both lips
    for i, q in enumerate(ang):
        if abs(math.cos(q)) * MW < 14.5:
            continue                                                          # the middle ones chew
        p = V(face_x(ZM + MW * math.cos(q), MY) - 2.4, MY + sg * MH * 0.94 * math.sin(q), ZM + MW * 0.95 * math.cos(q)); h = 9.5 if i % 2 else 7.5; solid(flat, cbox(3.0, h, 6.4, 1.0).move(p[0], p[1] - sg * h * 0.36 + 0, p[2]), BONE, 0.45)
for sg in (-1, 1):                                                           # eyes, brows, tears
    z = ZM + sg * 39.0; y = 71.0; m = moved(pic("weep", 66, 39, flip=sg > 0, nx=12, ny=6), ry=-90).move(0, y, z); m.P[:, 0] = face_x(m.P[:, 2], m.P[:, 1]) + 2.8; paint(m, refine=False); q = np.linspace(0, 2 * math.pi + 0.25, 40); ey, ez = y - 0.5 + 19.6 * np.sin(q), z + 33.5 * np.cos(q); solid(stone, pipe_along(np.stack([face_x(ez, ey) + 2.2, ey, ez], 1), 2.6, 7), "#ffd9a0", 0.5)
    a, c = fy(ZM + sg * 12, 101, 7), fy(ZM + sg * 74, 88, 6); solid(iron, mf.concat([struts([a], [c], 4.2, 7), octa([a, c], 4.9)]), RED, 0.8)
nose = plate([(-8.5, 0), (8.5, 0), (5.5, 30), (-5.5, 30)], -11, depth=12); nose = moved(nose, ry=-90).move(float(face_x(ZM, 48)) - 1, 43, ZM); solid(stone, nose, "#ffd9a0", 0.6)
for sg in (-1, 1):
    add(flat, moved(mf.cylinder(2.6, 0.5, 14), rz=-90).move(float(face_x(ZM, 48)) + 10.0, 47.5, ZM + sg * 4.0), INK, refine=False)


def fall(z, w, y0, y1, d=1.4, wave=0.0):
    """A sheet of water that runs down the face."""
    y = np.linspace(y1, y0, 9); G = np.stack([np.stack([face_x(z + x, y) + d, y, np.full(9, z + x)], 1) for x in np.linspace(-w / 2, w / 2, 4)], 1); m = grid_mesh(G, uv=np.stack([np.tile(np.linspace(0, w, 4), 9), np.repeat(y * 0.6, 4)], 1)); return m if m.N[:, 0].sum() > 0 else m.flip()


for k, sg in enumerate((-1, 1)):                                             # it cries in bars: left, right
    z = ZM + sg * 41; w = fall(z, 11, 1, 55); foam = mf.concat([fall(z + q, 1.5, 1, 55, 1.7) for q in (-5.2, -1.4, 3.0, 5.2)]); drop = lumps([(float(face_x(z, 3)) + 5, 1.5, z - 5, 4.2), (float(face_x(z, 3)) + 7, 1.5, z + 1, 5.4), (float(face_x(z, 3)) + 5, 1.5, z + 6, 4.0)]); t.mover(t.part([(lake, w, "#ffffff"), (flat, foam, BONE), (flat, drop, BONE), (hull, ink(drop, 0.5), INK)], "hold", world=True, pivot=(0, 0, 0), period=8, window=(4 * k, 4 * k + 3.6)))
for z, w in ((572, 9), (662, 14), (690, 10), (396, 8)):                      # the spillway beside the dive never stops
    add(lake, fall(z, w, 0, CREST + 1), "#d8fff0", refine=False); add(flat, mf.concat([fall(z + q, 1.2, 0, CREST + 1, 1.7) for q in np.linspace(-w / 2, w / 2, 4)]), BONE, refine=False); p = float(face_x(z, 0)); solid(flat, lumps([(p + 4, 0, z - w * 0.4, 5), (p + 6, 0, z + w * 0.1, 6), (p + 4, 0, z + w * 0.5, 4.6)]), BONE, 0.5, soft=True)
for z in np.arange(584, 660, 15.0):                                          # ribs under the way down
    y = np.linspace(-1, CREST - 8, 9); add(stone, pipe_along(np.stack([face_x(z, y) + 0.6, y, np.full(9, z)], 1), 1.5, 5), "#ffd9a0", refine=False)
tz = np.linspace(-1, 1, 5); G = []
for q in np.r_[np.linspace(0, 0.8, 11), 0.86, 0.91, 0.95, 0.975, 0.99, 0.997]:                                              # the tongue: out over the lip and down to the basin
    s = SF + 26 - 96 * q; w = 9.5 * (1 - 0.15 * q) * math.sqrt(max(0.004, 1 - max(0, (q - 0.8) / 0.2) ** 2)); y = (YM - 13.6) * (1 - tk.smoothstep(0.12, 0.62, q)) + 1.2 + 1.6 * math.sin(q * 9) * q; y = max(y, 1.3); c = t.at(s); r_ = t.right(s); G.append([V(c[0], 0, c[2]) + r_ * (x * w) + V(0, y - 1.3 * (1 - abs(x)) ** 2 + 0.6, 0) for x in tz])
tongue = grid_mesh(np.array(G)); tongue = tongue if tongue.N[:, 1].sum() > 0 else tongue.flip(); add(flesh, tongue, "#ffb0a0", refine=False, soft=True); P_ = np.array(G)[2:]; add(flat, path_bar(np.concatenate([P_[:, 0], P_[::-1, -1]]), 0.7, 4), INK, refine=False, soft=True)
GX = 940.0; gy = float(t.at(GX)[1]); NZ = 19.0                                # three organ pipes under the dive that let off steam in turn
M_ = spot(GX, 0, 0)
for i, (x, c) in enumerate(((-11.0, RED), (0.0, CORN), (11.0, RED))):
    p_ = mf.lathe([(7.0, 0), (5.0, 4), (4.4, 9), (4.4, gy - NZ - 8), (5.4, gy - NZ - 5), (5.4, gy - NZ - 1.5), (4.6, gy - NZ), (3.6, gy - NZ)], 16).move(x, 0, 0); lay(iron, p_, M_, c, refine=False); add(hull, ink(p_, 0.45).transform(M_), INK, soft=True); lay(flat, mf.disc(4.0, 16).move(x, gy - NZ - 0.5, 0), M_, INK, refine=False); lay(iron, mf.concat([mf.torus(4.9, 0.8, 16, 5).move(x, y, 0) for y in np.arange(12, gy - NZ - 12, 13.0)]), M_, BONE, refine=False); lay(pics, moved(pic("ouch%d" % i, 9.4, 9.4), x, gy - NZ - 9.0, -5.0, rx=20), M_, 1.0, bake=False, refine=False)
lay(iron, struts([(-26, 12, 3), (-26, 24, 3)], [(26, 12, 3), (26, 24, 3)], 1.6, 6), M_, COBALT, refine=False); lay(iron, struts([(-26, -1, 3), (26, -1, 3)], [(-26, 27, 3), (26, 27, 3)], 1.8, 6), M_, COBALT, refine=False); lay(iron, octa([(sg * 26, y, 3) for sg in (-1, 1) for y in (12, 24, 27)], 2.5), M_, CORN, refine=False)
for x in (-19, 19):
    lay(iron, mf.concat([mf.torus(4.4, 0.7, 16, 5), struts([(-4, 0, 0), (0, 0, -4)], [(4, 0, 0), (0, 0, 4)], 0.5, 4)]).rotate(90, 0, 0).move(x, 18, -0.5), M_, RED, refine=False)


def geyser(x, top_=15.0):
    """A jet of water with a head of foam, from the nozzle up through the dive."""
    c = mf.lathe([(3.4, -NZ), (3.8, -8), (4.3, 4), (4.6, top_ - 4)], 12); f = lumps([(0, top_ - 1, 0, 5.4), (-4.2, top_ - 4, 0.5, 4.0), (4.2, top_ - 4, 0.5, 4.0), (0, top_ - 4.5, -3.6, 3.8), (0, top_ - 4.5, 3.8, 3.8)]); r = mf.concat([struts([(3.4 * math.cos(q), -NZ, 3.4 * math.sin(q))], [(4.6 * math.cos(q), top_ - 5, 4.6 * math.sin(q))], 0.6, 4) for q in np.arange(6) * 1.047 + 0.3]); return [(lake, c, "#e8fff4"), (flat, r, BONE), (flat, f, BONE), (hull, ink(f, 0.45), INK)]


rows = []
for x, a in ((-11.0, 0.0), (11.0, 2.7), (0.0, 5.4)):
    rows.append(t.part(geyser(x), "hold", GX, x, 0, level=True, period=8, window=(a, a + 2.4), shapes=[tk.capsule((0, -NZ, 0), (0, 13.0, 0), 4.4)]))
    sp = lumps([(0, -NZ + 2, 0, 3.4), (-2.6, -NZ + 5, 0, 2.2), (2.4, -NZ + 6, 0.5, 2.4), (0.4, -NZ + 8.5, 0, 1.7)]); rows.append(t.part([(flat, sp, BONE), (hull, ink(sp, 0.35), INK)], "hold", GX, x, 0, level=True, period=8, window=((a - 1.0) % 8, (a - 0.02) % 8)))
t.hazard("BLOWHOLES", GX, rows, sound="hz_waterfall", reach=6, cue="hz_sluice", cue_beat=0.0)


def axe(R, face_, col):
    """A rotor of three guitars round a fan's face, looks toward -z."""
    b = mf.concat([two("junk1", R * 0.44, R * 0.98, 0, 0, 0.5).move(0, R * 0.60, 0).rotate(0, 0, 120.0 * i) for i in range(3)]); return [(pics, b, 1.0), (pics, pic("fan%d" % face_, R * 0.42, R * 0.42).move(0, 0, -1.8), 1.0), (flat, moved(mf.cylinder(R * 0.2, 3.0, 16), rx=90).move(0, 0, -1.6), col)]


rg = np.random.default_rng(5); AXES = [(t.off(q, l, 0)[[0, 2]], h, R, k) for q, l, h, R, k in ((1010, -50, 46, 30, 0), (1076, -52, 40, 28, 1), (1138, -50, 44, 30, 2), (1196, -56, 38, 27, 3), (1122, 68, 50, 34, 1))]
for i, (p_, h, R, k) in enumerate(AXES):
    yaw = toward(V(p_[0], h, p_[1]), (960, 1010, 1080, 1130, 1030)[i]); solid(flat, struts([(p_[0], -1, p_[1])], [(p_[0], h, p_[1])], 1.9, 7), (RED, BONE)[i % 2], 0.4); f = V(p_[0], h, p_[1]) - tk.rot_euler(0, yaw, 0)[:3, :3] @ V(0, 0, 4.0); t.mover(t.part(axe(R, k, INK), "spin", world=True, pivot=f, rot=(0, yaw, 0), a1=(45.0, -45.0)[i % 2]))
for i in range(44):                                                          # the rest of the wind farm, far out
    x, z = rg.uniform(640, 1500), rg.uniform(380, 1250)
    if clear_of(x, z) < 110 or math.hypot(x - 250, z - 120) > 1450:
        continue
    h = rg.uniform(44, 62); yaw = math.degrees(math.atan2(x - 430, z - 620)) + rg.uniform(-14, 14); q0 = rg.uniform(0, 120); add(flat, struts([(x, 0, z)], [(x, h, z)], 1.4, 4), BONE, refine=False); m = mf.concat([plate([(-1.4, 2), (1.8, 2), (4.0, 9), (0.4, 33)], 0).rotate(0, 0, q0 + 120 * j) for j in range(3)] + [plate([(3.4 * math.cos(q), 3.4 * math.sin(q)) for q in np.arange(6) * 1.047], -0.3)]).rotate(0, yaw, 0).move(x, h, z); add(flat, m, (RED, COBALT, CORN)[i % 3], refine=False)


def molars(sg):
    """The front teeth of one jaw. They chew: up and down in turn."""
    b = [cbox(5.6, 13.0, 3.4, 1.1).move(x, sg * 6.5, 0) for x in np.arange(-2, 3) * 5.9]; m = mf.concat(b); gum = cbox(29.5, 4.0, 3.2, 0.9).move(0, sg * 13.4, 1.2); return [(flat, m, BONE), (hull, mf.concat([ink(q, 0.4) for q in b]), INK), (flat, gum, RED), (hull, ink(gum, 0.5), INK)]


CH = SF + 9.0                                                                # behind the lips, so an open jaw is out of sight
t.hazard("DAM TEETH", CH, [t.part(molars(sg), "pump", CH, 0, 0, level=True, slide=(0, 1, 0), d0=sg * 12.0, d1=-sg * 1.6, period=8, phase=(0, 4)[sg > 0], shapes=[tk.box((0, sg * 8.0, 0), (15, 8.0, 1.7))]) for sg in (-1, 1)], sound="hz_crusher", reach=3, cue="hz_crusher", cue_beat=0.0)

# =============================================================================================== the throat, the runner wheel, the tap
METAL, TAP = 1558.0, 1748.0
gul = lambda s: tk.circle(13.5 + 0.55 * math.cos((s - SC) * 2 * math.pi / 34.0), 26)  # noqa: E731
tube = t.loft(SC, METAL, gul, step=4.0, inside=True, crease=60); tube.UV[:, 1] *= 102.0 / tube.UV[:, 1].max(); add(flesh, tube, vis=420)
for i, s in enumerate(np.arange(SC + 10, METAL - 4, 17.0)):
    put(flat, tk.ring_pipe(13.9, 1.35, 28, 6), s, tint=("#ffb0a0", "#ff8a80")[i % 2], level=False, refine=False); t.lamp(t.off(s + 8, 0, 6), "#ffd0b0" if i % 2 else "#48f0b8", level=0.8 if i % 2 else 0.62, at=9, reach=26)


def stuck(name, w, h, s, turn_=0.0, r=12.9):
    """A picture that lies against the wall of a tube, turned round it."""
    m = pic(name, w, h, nx=4); X = m.P[:, 0].copy(); q = np.radians(turn_) + m.P[:, 1] / r; m.P = np.stack([-r * np.cos(q), r * np.sin(q), X], 1); m = facing(m, (math.cos(math.radians(turn_)), -math.sin(math.radians(turn_)), 0)); paint(t.put(m, s, 0, 0, level=False))


for i, (nm, w, h, a) in enumerate((("junk0", 14, 8.8, 8), ("junk3", 8.4, 10.2, 168), ("junk2", 9.5, 9.0, 52), ("fan1", 9, 9, 200), ("junk1", 7, 14, 20), ("cow1", 11, 10, 150), ("fan0", 8, 8, 74), ("junk0", 12, 7.5, 186), ("nag", 12, 9.9, 12), ("poster1", 7.4, 10, 172))):      # what the dam has had for lunch
    stuck(nm, w, h, SC + 19 + 21.0 * i, a)
for i, a_ in enumerate(np.arange(METAL, TAP - 4, 9.5)):                        # the steel part: striped like a sock
    add(iron, t.loft(a_, min(a_ + 9.5, TAP - 2), tk.circle(13.7, 24), step=9.6, inside=True), ("#4a78ff", "#fff2d4")[i % 2], vis=420)
for i, s in enumerate(np.arange(METAL, TAP - 4, 19.0)):
    put(iron, tk.ring_pipe(13.6, 0.9, 28, 5), s, tint=(RED, CORN)[i % 2], level=False, refine=False); put(flat, octa([(12.7 * math.cos(q), 12.7 * math.sin(q), 0) for q in np.arange(10) * 0.6283], 0.55), s - 0.8, tint=INK, level=False, refine=False); t.lamp(t.off(s + 9, 0, 7), "#fff0d8", level=0.95, at=9, reach=30)
    stuck("gust", 13.0, 3.4, s + 9.5, 180.0 * (i % 2) + 14)
t.wall(SF - 2, TAP - 4, r=12.4)
bell = mf.lathe([(0.02, -16.4), (2.6, -16.0), (4.3, -13.6), (4.3, -11.2), (2.6, -8.0), (1.7, -4.0), (2.2, 0.8)], 14); UV_ = 1450.0
t.hazard("GAG REFLEX", UV_, t.part([(flat, bell, CORAL), (hull, ink(bell, 0.4), INK), (neon, pic("gulp", 7.6, 9.8).move(0, -12.4, -5.2), 1.05)], "swing", UV_, 0, 13.6, a1=34.0, period=8, shapes=[tk.capsule((0, -2, 0), (0, -7.5, 0), 2.2), tk.sphere((0, -12.4, 0), 4.3) if hasattr(tk, "sphere") else tk.capsule((0, -11.6, 0), (0, -12.8, 0), 4.3)]), sound="hz_roller", reach=5, cue="hz_gust", cue_beat=0.0)


def vane(q, w=34.0):
    """One bent blade of the runner wheel, from the hub to the rim."""
    r = np.linspace(2.2, 12.6, 6); a = np.radians(q + np.outer(np.linspace(-0.5, 0.5, 5), np.full(6, w)) + (r - 2.2) * 2.6); G = np.stack([r * np.sin(a), r * np.cos(a), np.outer(np.linspace(-1.7, 1.7, 5), np.ones(6))], 2); m = grid_mesh(G); f = facing(m.copy(), (0, 0, -1)); b = facing(m.copy(), (0, 0, 1)).move(0, 0, 0.25); return mf.concat([f, b]), mf.concat([path_bar(G[0], 0.26, 4), path_bar(G[-1], 0.26, 4), path_bar(G[:, -1], 0.26, 4)])


RW = 1613.0; vs = [vane(q) for q in (85, 127.5, 170, 212.5, 255)]; hub_ = mf.lathe([(0.02, -3.4), (1.6, -2.6), (2.9, -0.4), (2.9, 2.2)], 16); hub_ = hub_.rotate(90, 0, 0)
t.hazard("RUNNER WHEEL", RW, t.part([(iron, mf.concat([v[0] for v in vs]), CORN), (flat, mf.concat([v[1] for v in vs]), INK), (iron, tk.ring_pipe(12.9, 0.42, 30, 5), RED), (neon, pic("ouch1", 6.4, 6.4).move(0, 0, -3.0), 1.1), (flat, moved(mf.cylinder(3.0, 3.0, 16), 0, 0, -1.4, rx=90), INK)], "spin", RW, a1=22.5, shapes=[dict(kind="disc", r=12.8, h=1.7, hub=2.9, gap=62.0)]), sound="hz_shredder", reach=4)
T0 = 1688.0; add(iron, t.loft(T0, TAP, tk.circle(16.0, 24), step=8.0), "#fff2d4")                                             # the tap
for s, r, th, c in ((T0 + 22, 16.4, 1.6, COBALT), (TAP - 26, 16.4, 1.6, COBALT), (TAP - 1.5, 15.4, 2.3, RED)):
    m = tk.ring_pipe(r, th, 32, 7); put(iron, m, s, tint=c, level=False, refine=False); put(hull, ink(m, 0.5), s, tint=INK, level=False, soft=True)
VS = TAP - 40; m = mf.lathe([(7.5, 15.2), (7.0, 19), (3.6, 21), (3.2, 32)], 14); put(iron, m, VS, tint="#fff2d4", refine=False); wheel = mf.concat([mf.torus(13.0, 1.7, 24, 7), struts([(-12, 0, 0), (0, 0, -12)], [(12, 0, 0), (0, 0, 12)], 1.3, 6), mf.cylinder(3.6, 3.4, 12).move(0, -1.4, 0)])
t.mover(t.part([(iron, wheel, RED), (hull, ink(wheel, 0.5), INK)], "turn", VS, 0, 33.5, level=True, axis=(0, 1, 0), a1=45.0))
q = t.at(TAP + 3); solid(flat, lumps([(q[0] + 3, 0, q[2] - 9, 6), (q[0] + 9, 0, q[2] + 1, 8), (q[0] + 2, 0, q[2] + 9, 5.5)]), BONE, 0.5, soft=True); add(lake, mf.disc(30, 28).move(q[0] + 14, 0.5, q[2]).transform(np.eye(4)), "#ffffff", refine=False)

# =============================================================================================== the solar flowers
def bloom(R=15.0, k=0, n=11):
    """A head that looks toward -z: an eyeball, a wreath of solar panels, a red cup behind."""
    ps = mf.concat([moved(pic("petal", R * 0.50, R * 0.74), 0, R * 0.70, 0.4, rx=-13 if i % 2 else 9).rotate(0, 0, 360.0 / n * i).move(0, 0, 0.5 * (i % 2)) for i in range(n)]); cup = moved(mf.cone(R * 0.46, R * 0.34, 12, True), rx=90).move(0, 0, 0.6); return [(pics, ps, 1.0), (pics, pic("iris%d" % k, R * 0.86, R * 0.86).move(0, 0, -0.9), 1.0), (flat, moved(mf.cylinder(R * 0.44, 1.2, 16), rx=90).move(0, 0, -0.7), INK), (iron, cup, (RED, "#3f9a34")[k])]


def stem(a, b, bend, r=1.25):
    u = np.linspace(0, 1, 7)[:, None]; a, b = V(a), V(b); P = a + (b - a) * u + V(bend) * (np.sin(u * math.pi)); return pipe_along(P, np.linspace(r * 1.25, r * 0.75, 7), 5)


def leaf(w, l):
    return mf.concat([plate([(0, 0), (l * 0.35, w * 0.5), (l * 0.8, w * 0.35), (l, 0.1 * w), (l * 0.6, -w * 0.25), (l * 0.2, -w * 0.25)], z, front=f) for z, f in ((-0.1, -1), (0.1, 1))])


def flower(x, z, y, yaw, R=15.0, k=0, nod=None, vis=0.0):
    """A solar flower on its stalk. nod: phase of its head on the beat (then the head is a moving part)."""
    M_ = ground(x, y, z, yaw) @ at(0, 0, 0, 0, 0, 0); b = M_[:3, :3] @ V(0, 0, 3.5); g = V(x, 0, z) + b * 2.2; top_ = V(x, y, z) + b; st = stem(g, top_, V(b[2], 0, -b[0]) * 1.2, 1.3 * R / 15); add(flat, st, "#3f9a34", refine=False, vis=vis); add(hull, ink(st, 0.28), INK, soft=True, vis=vis)
    if y > 24:
        for i, h in enumerate((0.36, 0.55)):
            lf = moved(leaf(7.5, 15.0), rz=24).rotate(0, 180 * i + 20, 0).move(*(g + (top_ - g) * h)); add(flat, lf, GRASS, refine=False, vis=vis)
    if nod is None:
        for mt, m, c in bloom(R, k):
            add(mt, m.transform(M_), c, bake=mt is not pics, refine=False)
    else:
        t.mover(t.part(bloom(R, k), "swing", world=True, pivot=(x, y, z), rot=(0, yaw, 0), axis=(1, 0, 0), a1=17.0, period=2, phase=nod))


rf = np.random.default_rng(31); n_ = 0
for i, s in enumerate(np.arange(1772, 2150, 12.5)):
    sg = 1 if i % 2 else -1; lat = sg * rf.uniform(25, 34) if i % 3 else sg * rf.uniform(42, 66); h = float(t.at(s)[1]) + rf.uniform(-15, 9) - (4 if abs(lat) < 36 else -4); p = t.off(s, lat, 0)
    if abs(s - 1856) < 26 or clear_of(p[0], p[2]) < 23:
        continue
    flower(p[0], p[2], max(h, 13), toward(V(p[0], h, p[2]), s - 78), 15.0 if abs(lat) < 40 else 17.0, i % 2, nod=(i % 4) * 0.5 if abs(lat) < 40 and i % 2 == 0 else None)
for i in range(150):                                                         # and the rest of the crowd, out in the tulips
    x, z = rf.uniform(500, 1130), rf.uniform(-150, 420); y = rf.uniform(13, 30)
    if inside(TABLE, x, z) or clear_of(x, z) < 52 or z < float(shore(x)) + 30:
        continue
    n_ += 1
    if n_ > 46:
        break
    M_ = ground(x, y, z, toward(V(x, y, z), 1900 if z > 60 else 2150)); add(flat, struts([(x, 0, z)], [(x, y, z)], 0.9, 4), "#3f9a34", refine=False); k = n_ % 2
    for mt, m, c in bloom(12.0, k, 7)[:2]:
        add(mt, m.transform(M_), c, bake=False, refine=False)
HB = 1856.0; hy = float(t.at(HB)[1]); LX = 26.0; HL = math.hypot(hy, LX); PH = math.degrees(math.atan2(LX, hy))


def basher(k):
    st = stem((0, 0, 3.4), (0, HL, 2.4), (0, 0, 0), 1.5); return [(q[0], q[1].move(0, HL, 0), q[2]) for q in bloom(17.0, k)] + [(flat, st, "#3f9a34"), (hull, ink(st, 0.3), INK), (flat, moved(leaf(8, 17), rz=24).move(0, HL * 0.55, 3), GRASS), (flat, moved(leaf(8, 17), rz=24).rotate(0, 180, 0).move(0, HL * 0.40, 3), GRASS)]


t.hazard("HEADBANGERS", HB, [t.part(basher(j), "strike", HB, sg * (LX + 6.5), -hy, level=True, a0=-sg * 9.0, a1=sg * PH, period=8, phase=4 * j, shapes=[tk.box((0, HL, 0), (9.6, 9.6, 1.6)), tk.capsule((0, HL * 0.5, 3), (0, HL - 9, 3), 1.3)]) for j, sg in enumerate((-1, 1))], sound="hz_animatronic", reach=5, cue="hz_gust", cue_beat=0.0)

# =============================================================================================== the thunder dairy
def cloud_cow(k=0, face_=True):
    """A storm cow, 40 m of weather. Looks toward -z, udder below. Returns rows for add or part."""
    B = [(0, 0, 8, 12.5), (-8, 3, 3, 8.5), (8, 2, 4, 8.5), (0, 9, 6, 8.5), (-4, 7, 17, 10), (5, 5, 19, 11), (0, -3, 20, 11), (-7, 1, 27, 9), (6, 2, 30, 8.5), (0, 6, 34, 6.5)]; spots = {3, 5, 7}; light, dark = ("#8fd8bc", "#12403f"), (BONE, "#e09a80"); hi, lo = (light, dark)[k]; m = lumps(B); out = []
    c = np.asarray(m.P, float); own = np.stack([np.linalg.norm(c - [x, y, z], axis=1) - r for x, y, z, r in B]).__abs__().argmin(0); m = shade(m, lo, hi, -14, 15, 6); sp = np.isin(own, list(spots)); alt = mix((BONE, "#1f5a58")[k], (BONE, "#2c6a68")[k], np.zeros(len(c))); m.C[sp, :3] = np.float32(alt[sp] * (0.72 + 0.28 * np.clip((c[sp, 1:2] + 6) / 16, 0, 1))); out += [(flat, m, None), (hull, ink(m, 0.75), INK)]
    if face_:
        out.append((pics, two("cow%d" % k, 25, 22.7, 0, 1.0, 0.5).move(0, 0, -6.5), 1.0))
    ta = np.array([(0, 8, 39), (1, 13, 43), (-1, 17, 46), (2, 22, 47)], float); out += [(flat, path_bar(ta, 0.7, 5), INK), (flat, moved(plate(art.BOLT_XY, -0.4, depth=0.8).scale(7, 10, 1), 2, 25, 47), CORN)]; return out


def udder(w=1.0):
    u = mf.sphere(6.2, 16, 9).scale(w, 0.80, 0.9); return [(flat, shade(u, "#ff8a70", "#ffc4a8"), None), (hull, ink(u, 0.45), INK)]


def teat(x):
    q = mf.lathe([(0.02, -8.6), (1.25, -8.2), (1.5, -6.6), (1.2, -4.0), (1.7, 0.0)], 9).move(x, 0, 0); return [(flat, q, CORAL), (hull, ink(q, 0.3), INK)]


def jug(r=4.2, h=10.0):
    """A jar with a bolt in it. Origin in the middle of its foot."""
    u0, v0, u1, v1 = art.cell("jar"); A = np.linspace(0, 2 * math.pi, 15); G = np.stack([np.stack([r * np.sin(A + math.pi), np.full(15, y), r * np.cos(A + math.pi)], 1) for y in (0, h)]); m = facing(grid_mesh(G, uv=np.array([[(u0 + (u1 - u0) * ((1.5 - i / 7.0) % 1.0001), v0 + (v1 - v0) * j) for i in range(15)] for j in (0, 1)]).reshape(-1, 2)), None); I = m.I; P, U, N = m.P[I].reshape(-1, 3), m.UV[I].reshape(-1, 2), m.N[I].reshape(-1, 3)
    for a in range(0, len(U), 3):                                            # no triangle may run over the seam of the picture
        u = U[a:a + 3, 0]
        if u.max() - u.min() > (u1 - u0) * 0.5:
            u[u > (u0 + u1) / 2] -= 0.0; u[u < (u0 + u1) / 2 - (u1 - u0) * 0.35] = u1
    g = mf.Mesh(P, np.arange(len(P)).reshape(-1, 3), N, U); lid = mf.lathe([(r + 0.6, h), (r + 0.6, h + 1.7), (0.02, h + 1.9)], 14); foot = mf.lathe([(r + 0.5, 0.0), (r + 0.5, 0.8), (r, 0.9)], 14); return [(neon, g, 1.05), (flat, mf.concat([lid, foot]), RED), (hull, ink(lid, 0.3), INK)]


def spread(rows, m, **k):
    for mt, q, c in rows:
        add(mt, q.transform(m), c, bake=mt is not pics and mt is not neon, refine=False, soft=k.get("soft", False) or mt is hull, vis=k.get("vis", 0.0))


def stall(s, lat, y, w=30.0, d=16.0, jars=(), tint="#c87a4a"):
    """A milking platform on stilts, with jars."""
    M_ = spot(s, lat, y); deck = cbox(w, 1.6, d).move(0, -0.8, 0); lay(timber, deck, M_, tint, refine=False); A, B, r = [], [], []; n = max(2, int(y / 16))
    for x in (-w * 0.42, w * 0.42):
        for z in (-d * 0.4, d * 0.4):
            A.append((x, -y - 1, z)); B.append((x, -1, z)); r.append(1.0)
        for j in range(n):
            a = -y + y * j / n; b = -y + y * (j + 1) / n; A.append((x, a, -d * 0.4)); B.append((x, b, d * 0.4)); r.append(0.45)
    for j in range(n):
        a = -y + y * j / n; b = -y + y * (j + 1) / n; q = 1 if j % 2 else -1; A.append((-q * w * 0.42, a, -d * 0.4)); B.append((q * w * 0.42, b, -d * 0.4)); r.append(0.45)
    lay(timber, struts(A, B, r, 4), M_, tint, refine=False); lay(pics, upright((-w / 2, -1.7, -d / 2 - 0.15), (w / 2, -1.7, -d / 2 - 0.15), 1.9, "braid"), M_, 1.0, bake=False, refine=False)
    for x, sc in jars:
        spread(jug(4.0 * sc, 9.5 * sc), M_ @ at(x, 0, 0))


def tether(a, b, drop=4.0):
    q = sag(a, b, drop, 9); add(flat, path_bar(q, 0.45, 4), INK, refine=False); add(iron, octa(q[1:-1], 1.0), CORN, refine=False)


art.BOLT_XY = [((x - 0.5), (0.5 - y)) for x, y in art.BOLT]
HERD = ((2150, 42, -2, 0), (2190, -40, 6, 1), (2232, 46, 10, 1), (2318, -44, 4, 0), (2352, 42, 3, 0), (2400, -42, 8, 1), (2458, 44, 6, 1), (2500, -46, 12, 0))
for i, (s, lat, v, k) in enumerate(HERD):
    p = t.off(s, lat, v); M_ = ground(p[0], p[1], p[2], toward(p, s - 70)); spread(cloud_cow(k), M_); U_ = M_ @ at(0, -13.5, 20); spread(udder() + teat(-3.2) + teat(3.2), U_); f = on(M_, 0, -10, -2); tether(f, V(f[0] + (4 if i % 2 else -4), 0, f[2] - 6), 0.0); add(iron, mf.torus(3.0, 0.8, 14, 5).rotate(90, 0, 0).move(*f), CORN, refine=False)
    y = float(p[1]) - 40; q = on(U_, 0, 0, 0); stall(s + 4, lat + (6 if lat > 0 else -6), y, 24, 16, ((-5.5, 1.0), (5.5, 1.0)) if i % 2 else ((0, 1.35),), ("#c87a4a", "#a8d8b8")[i % 2])


def spark(a, b, seed, n=9, amp=2.2, w=0.8):
    r = np.random.default_rng(seed); a, b = V(a), V(b); u = np.linspace(0, 1, n + 1)[:, None]; P = a + (b - a) * u; P[1:-1] += r.uniform(-amp, amp, (n - 1, 3)) * [1, 0.4, 0.6]; return pipe_along(P, w * np.r_[0.6, np.full(n - 1, 1.0), 0.4], 4)


for i, s in enumerate((2272, 2424)):
    M_ = spot(s, 0, float(t.at(s)[1]) + 33); spread(cloud_cow(i), M_ @ at(0, 6, -20)); wide = M_ @ at(0, -6.5, 0); spread(udder(2.5) + [q for x in (-10.5, -3.2, 3.2, 10.5) for q in teat(x)], wide); y = float(t.at(s)[1]) - 25; stall(s, 0, y, 34, 16, ((-10.5, 0.8), (-3.2, 0.8), (3.2, 0.8), (10.5, 0.8)))
    bolts = []
    for j, xs_ in enumerate(((-10.5, -3.2), (3.2, 10.5))):
        for q in range(3):
            bolts.append(t.part([(glow, mf.concat([spark((x, 17.0, 0), (x, -15.0, 0), 30 * i + 7 * q + int(x) % 5, w=0.95) for x in xs_]), "#fff6b0"), (flat, mf.concat([spark((x, 17.0, 0.9), (x, -15.0, 0.9), 30 * i + 7 * q + int(x) % 5, w=1.7) for x in xs_]), "#ff9a1a")], "hold", s, level=True, period=8, window=(4 * j + q * 0.7, 4 * j + q * 0.7 + 0.7)))
        bolts.append(t.part((), "hold", s, level=True, period=8, window=(4 * j, 4 * j + 2.1), shapes=[tk.capsule((x, 17, 0), (x, -15, 0), 3.7) for x in xs_])); bolts.append(t.part([(glow, octa([(x, 15.5, 0) for x in xs_], 2.0), "#fff6b0")], "hold", s, level=True, period=8, window=((4 * j - 1.0) % 8, (4 * j) % 8 if j else 8.0)))
    t.hazard("MILKING TIME", s, bolts, sound="hz_lightning", reach=4, cue="hz_lightning", cue_beat=0.0)


def house(M_, w, d, h, rise, wall, roof, front="barn", mat=None):
    """A house with a gable to the front."""
    prof = [(-w / 2, 0), (w / 2, 0), (w / 2, h), (0, h + rise), (-w / 2, h)]; lay(mat or timber, mf.concat([plate(prof, sg * d / 2, front=sg) for sg in (-1, 1)] + [mf.extrude_xy(prof, d, (), z0=-d / 2, caps=False)]), M_, wall, refine=False); o = 2.2; R_ = []
    for sg in (-1, 1):
        a, b = V(0, h + rise + 0.8, 0), V(sg * (w / 2 + o), h - o * rise / (w / 2) + 0.8, 0); z0, z1 = V(0, 0, -d / 2 - o), V(0, 0, d / 2 + o); n = tk.unit(V(sg * rise, w / 2, 0)); L_ = np.linalg.norm(b - a); q = mf.Mesh([a + z0, b + z0, b + z1, a + z1], [(0, 1, 2), (0, 2, 3)], [n] * 4, [(0, 0), (0, -L_), (d + 2 * o, -L_), (d + 2 * o, 0)]); R_.append(facing(q, n)); u = q.copy().move(0, -0.04, 0); R_.append(facing(u, -n))
    lay(slate, mf.concat(R_), M_, roof, refine=False); e = [(-w / 2 - o, h - o * rise / (w / 2) + 0.4), (0, h + rise + 0.4), (w / 2 + o, h - o * rise / (w / 2) + 0.4)]; lay(flat, mf.concat([path_bar([(x, y, z) for x, y in e], 0.6, 4) for z in (-d / 2 - o, d / 2 + o)]), M_, INK, refine=False)
    if front:
        H_ = (h + rise) * 1.02; lay(pics, pic(front, w * 1.03, H_, 0, H_ / 2 - 0.3).move(0, 0, -d / 2 - 0.4), M_, 1.0, bake=False, refine=False)


for s, lat, yaw, w in ((2120, -92, 20, 46), (2300, 96, -25, 40), (2392, -100, 30, 52)):
    p = t.off(s, lat, 0); house(ground(p[0], 0, p[2], toward(V(p[0], 0, p[2]), s - 90)), w, w * 1.3, w * 0.40, w * 0.42, "#ff6a4a", "#58a894"); solid(iron, mf.lathe([(8, 0), (8, 44), (6.5, 49), (0.02, 52)], 14).move(p[0] + 36, 0, p[2] + 16), "#e8f4e0", 0.5)

# =============================================================================================== the moon on its chain, the tide, the mill
def ball_face(name, R, m=13):
    """Half a ball that carries a round picture as seen from the front (-z)."""
    u0, v0, u1, v1 = art.cell(name); g = np.linspace(-1, 1, m); X, Y = np.meshgrid(g, g, indexing="ij"); X, Y = X * np.sqrt(1 - Y ** 2 / 2), Y * np.sqrt(1 - g[:, None] ** 2 / 2); Z = -np.sqrt(np.clip(1 - X ** 2 - Y ** 2, 0, 1)); D = np.stack([X, Y, Z], 2).reshape(-1, 3); q = 0.985
    return facing(mf.Mesh(D * R, kit.prims._grid_indices(m - 1, m - 1), D, np.stack([u0 + (X.reshape(-1) * q + 1) / 2 * (u1 - u0), v0 + (Y.reshape(-1) * q + 1) / 2 * (v1 - v0)], 1)), None)


def breaker(w, h, reps=1):
    """A wave cut from paper: the strip picture, bent back and drowned at both ends."""
    u0, v0, u1, v1 = art.cell("claw"); P, U, I = [], [], []; n = 7
    for k in range(reps):
        for j in range(n):
            q = []
            for a in (j / n, (j + 1) / n):
                x = (k + a) / reps * 2 - 1; q.append((x * w / 2, -1.02 * h * abs(x) ** 5, 9.0 * x * x, u0 + (u1 - u0) * a))
            b = len(P); P += [(q[0][0], q[0][1], q[0][2]), (q[1][0], q[1][1], q[1][2]), (q[1][0], q[1][1] + h, q[1][2]), (q[0][0], q[0][1] + h, q[0][2])]; U += [(q[0][3], v0), (q[1][3], v0), (q[1][3], v1), (q[0][3], v1)]; I += [(b, b + 1, b + 2), (b, b + 2, b + 3)]
    return facing(mf.Mesh(P, I, np.tile([0, 0, -1.0], (len(P), 1)), U), (0, 0, -1))


MR = 46.0; MO = V(806, 88, -560); my = toward(MO, 2540); half = mf.sphere(MR, 26, 16); half.I = half.I[(half.P[half.I].mean(1)[:, 2] > -0.5)]; half = tk.compact(half); links = mf.concat([mf.torus(3.0, 0.9, 10, 5).rotate(90, 90 * (i % 2), 0).scale(1, 1.35, 1).move(0, MR + 3 + 6.0 * i, 0) for i in range(16)])
t.mover(t.part([(pics, ball_face("moon", MR), 1.0), (flat, half, "#cfd6e8"), (iron, links, CORN), (hull, ink(mf.sphere(MR, 26, 16), 0.9), INK)], "pump", world=True, pivot=MO, rot=(0, my, 0), slide=(0, 1, 0), d0=-13.0, d1=9.0, period=16))
R_ = tk.rot_euler(0, my, 0)[:3, :3]; tops = []
for sg in (-1, 1):                                                           # two masts and a pulley: somebody winds the tide up and down
    p = MO * [1, 0, 1] + R_ @ V(sg * 78, 0, 14); T_ = V(p[0], 184, p[2]) - R_ @ V(sg * 46, 0, 0); A, B = [], []
    for a in (-1, 1):
        for b in (-1, 1):
            A.append(p + [a * 9, SEA - 1, b * 9]); B.append(T_ + [a * 2, 0, b * 2])
    n = 9; J = [(A[i] + (B[i] - A[i]) * j / n) for i in range(4) for j in range(n + 1)]; J = np.array(J).reshape(4, n + 1, 3); add(iron, struts(A, B, 1.4, 5), RED, refine=False); add(iron, struts([J[i, j] for j in range(n) for i in range(4)], [J[(0, 0, 3, 3)[i] if j % 2 else (1, 2, 1, 2)[i], j + 1] for j in range(n) for i in range(4)], 0.55, 4), "#ffb48a", refine=False); tops.append(T_)
add(iron, struts([tops[0]], [tops[1]], 3.2, 6), RED, refine=False); pul = moved(mf.cylinder(9, 3, 18), rx=90).move(0, 0, -1.5).rotate(0, my, 0).move(MO[0], 184, MO[2]); solid(iron, pul, CORN, 0.6)
for i, (x, z, w) in enumerate(((812, -300, 220), (800, -380, 330), (740, -455, 420), (700, -610, 640), (640, -760, 900))):      # breakers that heave when the moon goes up
    h = 17.0 + 4.5 * i; n = max(1, round(w / (6 * h)))
    if clear_of(x, z, 2560, 3000) < 26 and i == 0:
        x, z = 812, -420
    m = breaker(w, h, n); t.mover(t.part([(pics, m, 1.0)], "pump", world=True, pivot=(x, SEA - 2.5, z), slide=(0, 1, 0), d0=-h * 0.3, d1=0.5, period=16, phase=-1.0 * i))
DS = 2796.0; dy = float(t.at(DS)[1])
for i, (ds, ph) in enumerate(((-20, 0), (0, -1), (20, -2))):                 # three kettledrums in the surf
    M_ = spot(DS + ds, 3.0, 0); drum = mf.lathe([(0.02, -11.5), (7, -10.5), (10.4, -6), (10.8, 0)], 20); T_ = M_ @ at(0, dy - 14.6, 4, 0, -38, 0); lay(iron, drum, T_, (COBALT, RED, JADE)[i], refine=False); add(hull, ink(drum, 0.5).transform(T_), INK, soft=True); lay(pics, moved(pic("ouch%d" % i, 21.2, 21.2), rx=90).move(0, 0.4, 0), T_, 1.0, bake=False, refine=False); lay(flat, mf.torus(10.8, 0.7, 24, 5), T_, BONE, refine=False); lay(timber, struts([(-7, SEA, 9), (7, SEA, 9), (0, SEA, -4)], [(-4, dy - 21, 6), (4, dy - 21, 6), (0, dy - 22.5, 1.5)], 1.1, 5), M_, "#7a5038", refine=False)
HX, HV = 37.0, 4.0


def hammer(col):
    head = moved(mf.cylinder(5.2, 11, 16), 0, -5.5, 0).move(-34, 0, 0); cap = mf.concat([mf.cylinder(5.6, 1.6, 16).move(-34, y, 0) for y in (-5.6, 4.1)]); arm = struts([(-31, 0, 0)], [(7, 0, 0)], 1.2, 6); return [(iron, head, col), (hull, ink(head, 0.5), INK), (iron, cap, BONE), (timber, arm, "#d88a58"), (hull, ink(arm, 0.35), INK)]


t.hazard("DRUM FILL", DS, [t.part(hammer((RED, CORN, COBALT)[i]), "strike", DS + ds, HX, HV, level=True, a0=-47.0, a1=13.0, period=8, phase=ph, shapes=[tk.capsule((-34, -5, 0), (-34, 5, 0), 5.2), tk.capsule((-29, 0, 0), (4, 0, 0), 1.2)]) for i, (ds, ph) in enumerate(((-20, 0), (0, -1), (20, -2)))], sound="hz_crusher", reach=26, cue="hz_crusher", cue_beat=0.0)
M_ = spot(DS, 58, 0); house(M_ @ at(0, 6, 0, 90), 66, 34, 34, 20, "#f4dcb4", "#ff6a4a", None); lay(timber, struts([(-17.4, 6, z) for z in np.arange(-33, 34, 11.0)] + [(-17.4, 14 + 13 * j, -33) for j in range(3)], [(-17.4, 40, z) for z in np.arange(-33, 34, 11.0)] + [(-17.4, 14 + 13 * j, 33) for j in range(3)], 0.9, 4), M_, "#5a3426", refine=False); lay(timber, struts([(x, SEA - 1, z) for x in (-15, 0, 15) for z in np.arange(-30, 31, 15.0)], [(x, 7, z) for x in (-15, 0, 15) for z in np.arange(-30, 31, 15.0)], 1.5, 5), M_, "#5a3426", refine=False); lay(timber, struts([(-22, dy + HV, -28)], [(-22, dy + HV, 28)], 1.8, 6), M_, "#5a3426", refine=False); lay(iron, octa([(-22, dy + HV, -28), (-22, dy + HV, 28)], 2.6), M_, CORN, refine=False); lay(pics, pic("barn", 33, 30, 0, 21).move(0, 0, -34.2), M_, 1.0, bake=False, refine=False)
for z in (-22, 0, 22):
    lay(pics, moved(pic("lancet%d" % (int(z / 22) + 1), 8.5, 20), ry=90).move(-17.7, 25, z + 5.5), M_, 1.0, bake=False, refine=False)
WR = 27.0; pad = mf.concat([cbox(17, 9, 1.2).move(0, WR - 3, 0).rotate(22.5 * i, 0, 0) for i in range(16)]); rim_ = mf.concat([mf.torus(WR, 1.1, 32, 5).rotate(0, 0, 90).move(x, 0, 0) for x in (-8, 8)]); sp_ = struts([(x, WR * math.cos(q), WR * math.sin(q)) for x in (-8, 8) for q in np.arange(4) * math.pi / 4], [(x, -WR * math.cos(q), -WR * math.sin(q)) for x in (-8, 8) for q in np.arange(4) * math.pi / 4], 1.0, 4); axle = moved(mf.cylinder(3.0, 24, 12), rz=90).move(12, 0, 0)
p = t.off(DS + 58, 56, 0); t.mover(t.part([(timber, mf.concat([pad, sp_, axle]), "#d88a58"), (iron, rim_, RED), (hull, ink(rim_, 0.4), INK)], "spin", DS + 58, 56, SEA + 19 - dy, level=True, axis=(1, 0, 0), a1=-22.5))
for s, lat, w, h in ((2676, -46, 84, 14), (2742, -54, 108, 18), (2860, -46, 96, 16), (2930, -52, 90, 15)):      # surf on the open side
    p = t.off(s, lat, 0); m = breaker(w, h); t.mover(t.part([(pics, m, 1.0)], "pump", world=True, pivot=(p[0], SEA - 2, p[2]), rot=(0, toward(p, s - 60), 0), slide=(0, 1, 0), d0=-h * 0.32, d1=0.0, period=8, phase=s / 60.0))

# =============================================================================================== the pump graveyard
def nag(rust="#c8583a"):
    """An oil pump: a frame that stands still and a beam that nods. The head is at x = -21."""
    fr = struts([(-6, 0, -5), (-6, 0, 5), (9, 0, -5), (9, 0, 5), (-4, 6, -4), (-4, 6, 4), (-8, 0.6, 0)], [(0, 17, -1.2), (0, 17, 1.2), (0, 17, -1.2), (0, 17, 1.2), (6, 6, -4), (6, 6, 4), (24, 0.6, 0)], [1.0, 1.0, 1.0, 1.0, 0.6, 0.6, 1.4], 5); fr = mf.concat([fr, octa([(24, 0.6, 0), (-8, 0.6, 0)], 1.9), octa([(-6, 0, -5), (-6, 0, 5), (9, 0, -5), (9, 0, 5)], 1.35)]); w = moved(mf.cylinder(5.4, 2.0, 16), rx=90).move(17, 6.5, -3.4); beam = cbox(33, 2.6, 2.6).move(-1.0, 0, 0); hd = [pic("nag", 17.0, 14.0).move(-21, -1.6, -0.9), pic("nag", 17.0, 14.0, front=1).move(-21, -1.6, 0.9)]
    hd = [hd[0], facing(mf.Mesh(hd[0].P * [1, 1, 1] + [0, 0, 1.8], hd[0].I, -hd[0].N, hd[0].UV), (0, 0, 1))]; neck = cbox(7, 5.5, 1.3).move(-15.5, 0.2, 0); cw = cbox(6, 7, 4, 0.6).move(15, -1.5, 0); arm = struts([(14, 0, -2.6)], [(17, -10, -2.6)], 0.6, 4); return [(iron, mf.concat([fr]), rust), (hull, ink(fr, 0.3), INK), (iron, w, "#8a3a2c"), (hull, ink(w, 0.4), INK)], [(iron, mf.concat([beam, neck, arm]), rust), (hull, ink(beam, 0.35), INK), (iron, cw, "#5a7a4a"), (hull, ink(cw, 0.4), INK), (pics, mf.concat(hd), 1.0)]


def tufts(x, z, w, yaw=0.0, h=7.0, y=0.2):
    m = upright((-w / 2, 0, 0), (w / 2, 0, 0), h, "tuft", max(1, int(w / 60))); u0, _, u1, _ = art.cell("tuft"); f = min(1.0, w / 48.0); m.UV[:, 0] = np.float32(u0 + (m.UV[:, 0] - u0) * f) if w < 48 else m.UV[:, 0]; paint(m.transform(ground(x, y, z, yaw)), soft=True, vis=520)


GRAVE = ((3012, -40, 40, -14, 0), (3042, 54, 200, 20, 0), (3084, -44, 10, 24, 1), (3160, 44, 150, -22, 0), (3196, -52, 330, 12, 0), (3222, 58, 180, 26, 1), (3262, 46, 220, -18, 0), (3340, 50, 160, 18, 0), (3352, -46, 20, -20, 1), (3392, 48, 250, 24, 0), (3412, -58, 40, 16, 0))
for i, (s, lat, yaw, tilt, fell) in enumerate(GRAVE):
    p = t.off(s, lat, 0)
    if inside(TABLE, p[0], p[2]) or clear_of(p[0], p[2]) < 33:
        continue
    wet_ = p[2] < float(shore(p[0])) + 12; M_ = ground(p[0], (SEA - 3 if wet_ else -0.5) if not fell else (SEA + 1 if wet_ else 5.0), p[2], yaw) @ (at(0, 0, 0, 0, 0, 0) if not fell else at(0, 0, 0, 0, 72 if i % 2 else -70, 6)); f, b = nag(("#c8583a", "#a84a3a", "#d87a48")[i % 3]); k = 1.25; Z = np.diag([k, k, k, 1.0]); spread(f, M_ @ Z); spread(b, M_ @ Z @ at(0, 17, 0, 0, 0, tilt))
    for j in range(0 if wet_ else 3):
        tufts(p[0] + (j - 1) * 13, p[2] + 7 * math.sin(i + 2 * j), 30, yaw + 40 * j, 8.0)
for i, s in enumerate(np.arange(2980, 3440, 23.0)):
    for sg in (-1, 1):
        p = t.off(s, sg * (22 + 9 * ((i * 5) % 3)), 0)
        if not inside(TABLE, p[0], p[2]) and p[2] > float(shore(p[0])) + 6:
            tufts(p[0], p[2], 34, toward(p, s - 40), 5.5 + (i % 3))
for s, tint in ((3202, "#c8583a"),):                                         # two derricks that fell into each other's arms
    M_ = spot(s, 0, 0); A, B, r = [], [], []
    for sg in (-1, 1):
        F = [V(sg * (36 + a * 7), -1, b * 7) for a in (-1, 1) for b in (-1, 1)]; T_ = [V(sg * (2 + a * 2.0) - sg * 2, 50 + a * 1.5 * sg, b * 2.2 + sg * 2.3) for a in (-1, 1) for b in (-1, 1)]; A += F; B += T_; r += [1.1] * 4; n = 7
        for j in range(n):
            for (a, b) in ((0, 1), (1, 3), (3, 2), (2, 0)):
                q0, q1 = F[a] + (T_[a] - F[a]) * j / n, F[b] + (T_[b] - F[b]) * (j + 1) / n; A.append(q0); B.append(q1); r.append(0.42)
    lay(iron, struts(A, B, r, 4), M_, tint, refine=False)
    for z, y in ((-2.5, 49.0), (2.5, 50.0)):                                 # where they met, something grows
        lay(pics, upright((-9, y, z), (9, y, z), 8, "tuft"), M_, 1.0, bake=False, refine=False, soft=True)
N1 = 3116.0; ny = float(t.at(N1)[1]); PV = 17 * 1.0
f, b = nag("#e0683e"); f2, b2 = nag("#d8483a"); rows = []
for j, (ds, sg) in enumerate(((-6, 1), (6, -1))):
    M_ = spot(N1 + ds, sg * 20.5, ny - 17.0 + 0.5, 0 if sg > 0 else 180); spread(f, M_)
    if ny - 17 > 0:
        lay(stone, cbox(34, ny - 15.5, 14).move(8, -(ny - 15.5) / 2 + 0.3, 0), M_, "#c8b088", refine=False)
    rows.append(t.part(b if sg > 0 else b2, "swing", N1 + ds, sg * 20.5, 0.5, level=True, rot=(0, 0 if sg > 0 else 180, 0), a1=26.0, period=8, phase=0, shapes=[tk.box((-21, -1.6, 0), (7.4, 5.2, 1.2)), tk.capsule((-14, 0, 0), (4, 0, 0), 1.5)]))
t.hazard("DEAD HORSES", N1, rows, sound="hz_coaster", reach=9, cue="hz_reel", cue_beat=2.0)
N2 = 3292.0; ny = float(t.at(N2)[1]); f, b = nag("#b84a34"); k = 1.5; Z = np.diag([k, k, k, 1.0]); M_ = spot(N2, -36, 0, 180); spread(f, M_ @ Z); py = 17 * k - ny
t.hazard("LAST NAG STANDING", N2, t.part([(q[0], q[1].scale(k), q[2]) for q in b], "strike", N2, -36, py, level=True, rot=(0, 180, 0), a0=-21.0, a1=19.0, period=8, shapes=[tk.box((-21 * k, -1.6 * k, 0), (7.4 * k, 5.0 * k, 1.6)), tk.capsule((-14 * k, 0, 0), (0, 0, 0), 2.2)]), sound="hz_coaster", reach=4, cue="hz_reel", cue_beat=0.0)

# =============================================================================================== the twister on its leash
fr_ = lambda y: np.interp(y, [-2, 6, 24, 50, 80, 110, 140, 165, 185, 200, 212], [6, 8, 13, 19, 25, 31, 39, 52, 78, 118, 175])  # noqa: E731
wob = lambda y: np.stack([4.0 * np.sin(np.asarray(y) * 0.045), 4.0 * np.cos(np.asarray(y) * 0.038 + 1)], -1) * np.clip((150 - np.asarray(y)) / 60, 0, 1)[..., None] * np.clip(np.asarray(y) / 30, 0, 1)[..., None]  # noqa: E731
yy = np.concatenate([np.arange(-2, 160, 9.0), [165, 175, 185, 193, 200, 207, 212]]); aa = np.linspace(0, 2 * math.pi, 33)


def funnel(yy, grow=0.0, n=33):
    a = np.linspace(0, 2 * math.pi, n); W_ = wob(yy); r = fr_(yy)[:, None] * (1 + 0.045 * np.sin(3 * a + yy[:, None] * 0.07)) + 0.9 * np.sin(yy[:, None] * 0.55) + grow; return np.stack([W_[:, :1] + r * np.sin(a), np.broadcast_to(yy[:, None], r.shape), W_[:, 1:] + r * np.cos(a)], 2)


G = funnel(yy); tw = grid_mesh(G, uv=np.stack([np.tile(np.arange(33) / 32.0 * 180, len(yy)), np.repeat(yy * 0.85, 33)], 1)); d = tw.P * [1, 0, 1]; tw = tw if (tw.N * d).sum() > 0 else tw.flip()
coil_ = []
for k in range(3):                                                           # ribbons of ink and cream wound round it
    y = np.linspace(3, 178, 64); a = y * 0.085 + k * 2.094; r = fr_(y) * 1.03 + 1.0; W_ = wob(y); coil_.append((np.stack([W_[:, 0] + r * np.sin(a), y, W_[:, 1] + r * np.cos(a)], 1), (BONE, INK, MINT)[k]))
t.mover(t.part([(storm, tw, "#f0f0f0")] + [(flat, pipe_along(P, np.linspace(0.7, 2.6, 64), 5), c) for P, c in coil_], "spin", world=True, pivot=TWIST, axis=(0, 1, 0), a1=30.0))
CY = 86.0; cr = float(fr_(CY)) + 3.0; cw = wob(CY); col = mf.torus(cr, 3.4, 36, 8).scale(1, 1.35, 1).move(TWIST[0] + cw[0], CY, TWIST[2] + cw[1]); solid(iron, col, RED, 0.7, soft=True)
for i in range(16):
    q = TWO_ = 2 * math.pi * i / 16; m = moved(mf.cone(1.9, 7.5, 8, True), rx=90).move(0, 0, cr + 2.6).rotate(0, math.degrees(q), 0).move(TWIST[0] + cw[0], CY, TWIST[2] + cw[1]); add(iron, m, "#dfe8ee", refine=False, soft=True)
for az, y0, w in ((104, 106, 1.25), (330, 58, 1.15), (215, 112, 1.25)):       # wherever you are, it is looking
    u0, v0, u1, v1 = art.cell("grin"); H_ = 36 * w; W_ = 50 * w; g = np.linspace(-0.5, 0.5, 13); ys = np.linspace(y0 - H_ / 2, y0 + H_ / 2, 7); G = np.zeros((7, 13, 3))
    for i, y in enumerate(ys):
        r = float(fr_(y)) * 1.05 + 3.4; a = math.radians(az) - g * W_ / (float(fr_(y0)) + 3.4); c = wob(y); G[i] = np.stack([TWIST[0] + c[0] + r * np.sin(a), np.full(13, y), TWIST[2] + c[1] + r * np.cos(a)], 1)
    m = grid_mesh(G, uv=np.array([[(u0 + (u1 - u0) * j / 12, v0 + (v1 - v0) * i / 6) for j in range(13)] for i in range(7)]).reshape(-1, 2)); paint(m, soft=True)


def splat(s_, y, name, w, h, roll, seed):
    """Something the twister threw at the cliff: flat as a stamp in the middle of its own cracks. s_ runs along the rim from the dam."""
    S_, Y, G = SKIN[tuple(RIM[i1])]; X, Z = (np.stack([np.interp(np.arange(len(S_)), np.arange(len(S_)), G[i, :, k]) for i in range(len(Y))]) for k in (0, 2)); q = np.random.default_rng(seed)

    def skin(m, d):
        c, e = math.cos(math.radians(roll)), math.sin(math.radians(roll)); a, b = m.P[:, 0] * c - m.P[:, 1] * e + s_, m.P[:, 0] * e + m.P[:, 1] * c + y; a = np.clip(a, S_[0], S_[-1]); r = np.interp(-b, -Y, np.arange(len(Y))); i = np.minimum(r.astype(int), len(Y) - 2); f = r - i
        at_ = lambda A, g: np.array([np.interp(g_, S_, A[i_]) * (1 - f_) + np.interp(g_, S_, A[i_ + 1]) * f_ for g_, i_, f_ in zip(g, i, f)]); x, z = at_(X, a), at_(Z, a); dx, dz = at_(X, a + 3) - at_(X, a - 3), at_(Z, a + 3) - at_(Z, a - 3); n = np.stack([-dz, 0 * dx, dx], 1); n /= np.linalg.norm(n, axis=1)[:, None]; mid = np.array([x.mean(), 0, z.mean()])
        n = n if (n * (t.at(3489) - mid)).sum() > 0 else -n; m.P[:] = np.stack([x, b, z], 1) + n * d; m.N[:] = n; f3 = m.P[m.I]; g3 = np.cross(f3[:, 1] - f3[:, 0], f3[:, 2] - f3[:, 0]); bad = (g3 * n[m.I[:, 0]]).sum(1) < 0; m.I[bad] = m.I[bad][:, ::-1]; return m
    k = 11; a_ = np.linspace(0, 2 * math.pi, 2 * k + 1)[:-1]; r_ = np.where(np.arange(2 * k) % 2, 0.50, q.uniform(0.74, 1.12, 2 * k)); rim = np.stack([np.cos(a_) * w * r_, np.sin(a_) * h * r_, 0 * a_], 1); rows = [rim * u for u in (0.02, 0.2, 0.35, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0)]; star = grid_mesh(np.array([np.concatenate([r, r[:1]]) for r in rows])); add(flat, skin(star, 1.3), INK, refine=False)
    paint(skin(pic(name, w, h, nx=10, ny=10), 2.1), refine=False)


SPLATS = ((908, 64, "cow1", 30, 27, 14), (952, 38, "junk3", 27, 33, -20), (1000, 76, "junk0", 40, 25, 14), (1046, 44, "junk2", 36, 34, 28), (1102, 70, "junk1", 22, 52, -48), (1158, 42, "cow0", 42, 38, 168))
for k_, q_ in enumerate(SPLATS):
    splat(*q_, seed=40 + k_)
HYD = TWIST + V(math.sin(math.radians(226)), 0, math.cos(math.radians(226))) * 134; hy_ = mf.lathe([(15, 0), (15, 3), (11, 3.4), (11, 25), (13, 25.6), (13, 29), (10.5, 30), (9, 36), (4.5, 40), (3.4, 40.2), (3.4, 44), (0.02, 44.2)], 18); solid(iron, hy_.move(*HYD), RED, 0.8)      # a dog needs a hydrant
for a in (0, 90, 180, 270):
    q = moved(mf.cylinder(4.6, 5.5, 12), rx=90).move(0, 0, 9.5); c = moved(mf.cylinder(5.3, 1.6, 6), rx=90).move(0, 0, 15.0); solid(iron, q.rotate(0, a + 30, 0).move(HYD[0], 17.5, HYD[2]), RED, 0.5); solid(iron, c.rotate(0, a + 30, 0).move(HYD[0], 17.5, HYD[2]), CORN, 0.5)
u = tk.unit((TWIST - HYD) * [1, 0, 1]); A = V(TWIST[0] + cw[0], CY, TWIST[2] + cw[1]) - u * (cr + 3); B = HYD + V(0, 34, 0) + u * 9; P = sag(A, B, 7, 26)
for i in range(26):                                                          # the leash
    a, b = P[i], P[i + 1]; f = tk.unit(b - a); R3 = tk.look_rotation(f, (0, 1, 0)); m = mf.torus(1.9, 0.62, 10, 5).scale(1.0, 1.0, 1.55); m = m.rotate(0, 0, 90 * (i % 2)); X = np.eye(4); X[:3, :3] = R3; X[:3, 3] = (a + b) / 2; add(iron, m.transform(X), CORN if i % 2 else "#dfe8ee", refine=False, soft=True)
J_ = (("junk0", 13, 8.2), ("junk3", 9, 11), ("junk2", 9.5, 9), ("junk1", 6.5, 15), ("cow1", 14, 12.7))
for ring, (y, R, a1, n) in enumerate(((40, 38, 26.0, 5), (72, 47, 20.0, 5), (112, 50, 23.0, 5))):              # what it has eaten so far
    m = [two(J_[(i + ring) % 5][0], J_[(i + ring) % 5][1] * 1.3, J_[(i + ring) % 5][2] * 1.3, 0, 0, 0.4).rotate(0, 0, 25 * math.sin(i * 2.1 + ring)).move(0, 5 * math.sin(i * 1.7), R).rotate(0, 360 / n * i, 0) for i in range(n)]; t.mover(t.part([(pics, mf.concat(m), 1.0)], "spin", world=True, pivot=TWIST + V(0, y, 0), axis=(0, 1, 0), a1=a1))


def swirl(r0, r1, a0, turn, w0, w1, n=16):
    """An arm of a small storm, flat, facing the pilot."""
    u = np.linspace(0, 1, n); r = r0 + (r1 - r0) * u; a = a0 + turn * u; w = w0 + (w1 - w0) * u; G = np.stack([np.stack([(r + w) * np.sin(a), (r + w) * np.cos(a), 0 * u], 1), np.stack([(r - w) * np.sin(a), (r - w) * np.cos(a), 0 * u], 1)], 1); m = grid_mesh(G); return mf.concat([facing(m.copy(), (0, 0, -1)), facing(m.copy(), (0, 0, 1)).move(0, 0, 0.2)])


def pup(k):
    names = (("junk0", 9.4, 5.9), ("junk3", 6.6, 8.0), ("cow1", 9.0, 8.2)) if k == 0 else (("junk2", 8.0, 7.6), ("junk1", 4.6, 10.6), ("junk0", 9.4, 5.9)); out = []
    for i in range(3):
        q = 2.0944 * i; out.append((neon, two(names[i][0], names[i][1], names[i][2], 0, 0, 0.3).rotate(0, 0, -math.degrees(q) * 1.0).move(9.0 * math.sin(q), 9.0 * math.cos(q), -0.6), 1.1)); out.append((flat, swirl(2.0, 9.2, q + 1.1, 1.0, 0.45, 1.5), (BONE, MINT, "#8fd8bc")[i])); out.append((flat, swirl(2.0, 9.4, q + 1.1, 1.02, 0.75, 1.9).move(0, 0, 0.35), INK))
    b = moved(mf.cone(3.2, 9.0, 12, False), rx=90).move(0, 0, 0); out += [(flat, b, "#8fd8bc"), (neon, pic("ouch%d" % (k * 2), 6.2, 6.2).move(0, 0, -0.9), 1.1)]; return out


for k, s in enumerate((3590.0, 3798.0)):
    t.hazard("TWISTER PUP", s, t.part(pup(k), "spin", s, 0, 0, a1=(30.0, -30.0)[k], shapes=[tk.capsule((0, 0, -0.5), (0, 0, 2), 2.7)] + [tk.capsule((9.0 * math.sin(q) - 0.01, 9.0 * math.cos(q), -0.6), (9.0 * math.sin(q) + 0.01, 9.0 * math.cos(q), 0.4), 3.3) for q in (0, 2.0944, 4.1888)]), sound="hz_gust", reach=4, cue="hz_gust", cue_beat=0.0)

# =============================================================================================== the wind church: windmills built as cathedrals, standing in the lake
HUBY, REACH = 74.0, 65.0                                                     # hub over the water, length of a sail


def sails(rose_, k, n=4):
    """Four church windows that turn. The hub is the rose."""
    out, bars, sh = [], [], []; L0 = REACH - 13.5
    for i in range(n):
        q = 360.0 / n * i; w = two("sail%d" % k, 11.6, L0, 0, 0, 0.5).move(0, 13.0 + L0 / 2, 0).rotate(0, 0, q); out.append(w); bars.append(struts([(0, 10, 0.9)], [(0, 13.5 + L0 * 0.55, 0.9)], 0.9, 5).rotate(0, 0, q)); a = math.radians(-q); sh.append(tk.capsule((17 * math.sin(a), 17 * math.cos(a), 0), ((REACH - 4) * math.sin(a), (REACH - 4) * math.cos(a), 0), 4.0))
    hub = moved(mf.cylinder(14.3, 2.6, 32), rx=90).move(0, 0, -1.3); return [(neon, mf.concat(out), 1.12), (neon, pic("rose%d" % rose_, 27.6, 27.6).move(0, 0, -1.7), 1.1), (flat, mf.concat(bars), INK), (flat, hub, INK)], sh


ARCH = pointed(17.6, 36, 54); FRONT = [(-37, -2), (37, -2), (37, 54), (24, 64), (24, 82), (0, 112), (-24, 82), (-24, 64), (-37, 54)]
VAULT = pointed(19.0, 40, 60, 5)


def tower(x, z, h, M_, tint="#fff0d0", w=15.0, roof=RED):
    """A square tower with a steep hat and a weathercock."""
    b = cbox(w, h, w, 1.2).move(x, h / 2 - 1, z); lay(stone, b, M_, tint, refine=False); hat = mf.cone(w * 0.86, w * 2.9, 4, True).rotate(0, 45, 0).move(x, h - 1, z); lay(slate, hat, M_, roof, refine=False); add(hull, ink(hat, 0.6).transform(M_), INK, soft=True); lay(flat, mf.concat([cbox(w + 1.8, 1.6, w + 1.8).move(x, y, z) for y in (h * 0.38, h * 0.68, h - 1)]), M_, "#ffb070", refine=False); lay(flat, struts([(x, h + w * 2.8, z)], [(x, h + w * 2.9 + 5, z)], 0.4, 4), M_, INK, refine=False)
    lay(pics, two("cock", 13, 15.6, x, h + w * 2.9 + 11, 0.3).move(0, 0, z), M_, 1.0, bake=False, refine=False)
    for y in (h * 0.53, h * 0.84):
        for a in (0, 90, 180, 270):
            lay(pics, pic("lancet%d" % (int(y + a) % 3), 5.4, 14.0).move(0, 0, -w / 2 - 0.25).rotate(0, a, 0).move(x, y - 1, z), M_, 1.0, bake=False, refine=False)


def facade(M_, z, front, tint="#fff0d0", d=4.0):
    lay(stone, plate(FRONT, z, [[(-17.6, -1.0)] + ARCH + [(17.6, -1.0)]], front=front), M_, tint, refine=False)
    hole = [(-17.6, -1.0)] + ARCH + [(17.6, -1.0)]; lay(stone, mf.extrude_xy(FRONT, d, [hole], z0=z if front < 0 else z - d, caps=False), M_, tint, refine=False)
    for k, (g, c, r) in enumerate(((1.2, INK, 1.0), (3.4, RED, 1.5), (5.4, INK, 0.5))):          # bands round the portal
        q = [(-17.6 - g, -1)] + [(x * (17.6 + g) / 17.6, 36 + (y - 36) * (18 + g * 1.1) / 18) for x, y in ARCH] + [(17.6 + g, -1)]; lay(flat, path_bar([(x, y, z + front * 0.5) for x, y in q], r, 4), M_, c, refine=False)
    lay(flat, path_bar([(x, y, z + front * 0.3) for x, y in FRONT[2:]], 1.0, 4), M_, INK, refine=False)


def nave(M_, z0, z1, bays, tint="#ffe6c0", ruin=False):
    """Walls, ribs, vault and buttresses between the two fronts."""
    w = (z1 - z0) / bays
    for i in range(bays + 1):
        z = z0 + w * i; pts = [(-18.4, -1)] + [(x * 0.965, y - 0.5) for x, y in VAULT] + [(18.4, -1)]; lay(stone, path_bar([(x, y, z) for x, y in pts], 1.5, 6), M_, "#ffd29a", refine=False)
        for sg in (-1, 1):                                                   # flying buttresses with their feet in the water
            lay(stone, cbox(4, 46, 5, 0.6).move(sg * 40, 21, z), M_, tint, refine=False); lay(slate, mf.cone(3.6, 9, 4, True).rotate(0, 45, 0).move(sg * 40, 44, z), M_, RED, refine=False); q = [(sg * (39 - 19 * u), 30 + 16 * math.sin(u * 1.45), z) for u in np.linspace(0, 1, 6)]; lay(stone, path_bar(q, 1.3, 5), M_, tint, refine=False); lay(stone, octa([q[-1]], 1.7), M_, tint, refine=False)
    for i in range(bays):
        a, b = z0 + w * i, z0 + w * (i + 1)
        for sg in (-1, 1):
            if not ruin or (i * 2 + (sg > 0)) % 5 in (0, 3):
                top_ = 40 if not ruin else 40 - 9 * (i % 2)
                q = [(a, -1), (b, -1), (b, top_), (a, top_ + (0 if not ruin else 7))]
                for x, f in ((19.0, -sg), (21.0, sg)):
                    m = facing(mf.Mesh([(sg * x, y, z) for z, y in q], [(0, 1, 2), (0, 2, 3)], [(f, 0, 0)] * 4, q), (f, 0, 0)); lay(stone, m, M_, tint, refine=not ruin and f == -sg)
                if ruin:                                                     # the broken edges
                    for (z0_, y0_), (z1_, y1_), n_ in ((q[0], q[3], (0, 0, -1)), (q[1], q[2], (0, 0, 1)), (q[3], q[2], (0, 1, 0))):
                        lay(stone, facing(mf.Mesh([(sg * 19, y0_, z0_), (sg * 21, y0_, z0_), (sg * 21, y1_, z1_), (sg * 19, y1_, z1_)], [(0, 1, 2), (0, 2, 3)], [n_] * 4, [(0, y0_), (2, y0_), (2, y1_), (0, y1_)]), n_), M_, tint, refine=False)
                for f, x in ((-sg, 18.8), (sg, 21.2)):
                    m = moved(pic("lancet%d" % ((i + (sg > 0)) % 3), 10.5, 27.3), ry=-90 if f > 0 else 90); lay(neon, m.move(sg * x, 21 if not ruin else 18, (a + b) / 2), M_, 1.05, bake=False, refine=False)
        if not ruin:
            V_ = np.array(VAULT); G = np.stack([np.c_[V_, np.full(len(V_), z)] for z in (a, b)]); m = grid_mesh(G); m = facing(m, None); inn = m if (m.N[:, 1].sum() < 0) else m.flip(); lay(stone, inn, M_, "#ffcf9a")
    if not ruin:
        lay(slate, mf.concat([facing(mf.Mesh([(sg * 23, 39, z0), (sg * 23, 39, z1), (0, 78, z1), (0, 78, z0)], [(0, 1, 2), (0, 2, 3)], [(sg, 0.5, 0)] * 4, [(z0, 0), (z1, 0), (z1, 45), (z0, 45)]), (sg * 0.86, 0.5, 0)) for sg in (-1, 1)]), M_, RED, refine=False)


C1 = 262.0; M1 = spot(C1, 0, LAKE); Z1 = 100.0
facade(M1, 0, -1); facade(M1, Z1, 1); lay(stone, plate(FRONT, Z1 - 4, [[(-17.6, -1.0)] + ARCH + [(17.6, -1.0)]], front=-1), M1, "#ffd9a8"); lay(stone, plate(FRONT, 4, [[(-17.6, -1.0)] + ARCH + [(17.6, -1.0)]], front=1), M1, "#ffd9a8", refine=False); nave(M1, 4, Z1 - 4, 6)
for sg in (-1, 1):
    tower(sg * 47, 8, 112, M1); tower(sg * 32, Z1 + 2, 70, M1, w=11.0, roof="#58a894")
for i in range(11):                                                          # organ pipes fan out over the way out
    q = math.radians(-62 + 12.4 * i); x, y = 21.5 * math.sin(q), 38 + 21.5 * math.cos(q); h = 11 + 9 * abs(math.sin(i * 1.3)); lay(iron, struts([(x, y - 2, Z1 - 5.5)], [(x + h * math.sin(q) * 0.5, y + h * 0.8, Z1 - 5.5)], 1.7, 8), M1, (CORN, BONE)[i % 2], refine=False)
for i in range(4):
    t.lamp(on(M1, 0, 47, 16 + 24 * i), ("#ffd890", "#ff9a7a", "#a0c0ff", "#b8ffe0")[i], level=0.95, at=20, reach=62)
t.wall(C1 + 1, C1 + Z1 - 1, x0=-17.4, x1=17.4, y0=LAKE + 1 - START_Y, y1=20.0)
H1 = C1 - 5.5; rows, sh = sails(0, 0); vy = LAKE + HUBY - float(t.at(H1)[1])
t.hazard("CHURCH SAILS", H1, t.part(rows, "spin", H1, 0, vy, level=True, a1=22.5, phase=2.0, shapes=sh), sound="hz_wheel", reach=5)
C2 = 642.0; M2 = spot(C2, 0, LAKE); Z2 = 96.0                                 # the older one: the roof went first
facade(M2, 0, -1, "#d8ecd0"); lay(stone, plate(FRONT, 4, [[(-17.6, -1.0)] + ARCH + [(17.6, -1.0)]], front=1), M2, "#c8dcc0", refine=False); nave(M2, 4, Z2, 6, "#d8ecd0", True); tower(-47, 8, 104, M2, "#d8ecd0", roof=COBALT); b = cbox(15, 58, 15, 1.2).move(47, 28, 8); lay(stone, b, M2, "#d8ecd0", refine=False)
for x, z, r in ((47, 8, 0), (-19, 30, 20), (20, 62, -15), (47, 13, 40)):
    lay(pics, upright((-9, 0, 0), (9, 0, 0), 7, "tuft"), M2 @ at(x, 57 if x == 47 else 40, z, 90 if abs(x) < 25 else r), 1.0, bake=False, refine=False, soft=True)
H2 = C2 - 5.5; rows, sh = sails(1, 1); vy = LAKE + HUBY - float(t.at(H2)[1])
t.hazard("CHURCH SAILS", H2, t.part(rows, "spin", H2, 0, vy, level=True, a1=-22.5, phase=2.0, shapes=sh), sound="hz_wheel", reach=5)
t.wall(C2 + 1, C2 + Z2, x0=-17.0, x1=17.0, y0=LAKE + 1 - 137.0, y1=30.0)


def far_church(x, z, yaw, k, turn):
    M_ = ground(x, LAKE, z, yaw); lay(stone, mf.concat([plate(FRONT, 0, front=-1), mf.extrude_xy(FRONT, 80, (), z0=0, caps=False)]), M_, ("#fff0d0", "#d8ecd0", "#ffd9b8")[k], refine=False); lay(flat, path_bar([(px, py, -0.4) for px, py in FRONT[2:]], 1.2, 4), M_, INK, refine=False); lay(flat, plate([(-13, -1)] + pointed(13, 30, 46) + [(13, -1)], -0.5), M_, INK, refine=False); tower(-47, 8, 108, M_, roof=(RED, COBALT, "#58a894")[k]); tower(47, 8, 108, M_, roof=(RED, COBALT, "#58a894")[k]); rows, _ = sails(k % 2, k % 2); p = on(M_, 0, HUBY, -5.5); t.mover(t.part(rows, "spin", world=True, pivot=p, rot=(0, yaw, 0), a1=turn))


far_church(-40, 560, 15, 2, 15.0); far_church(-260, 330, -30, 1, -15.0); far_church(330, 800, 35, 0, 15.0)
for i, (s, lat) in enumerate(((400, 30), (430, -34), (470, 34), (500, -30), (540, 32), (585, -34), (605, 34), (775, -32), (800, 30), (836, -30))):      # weathercocks on buoys mark the water
    M_ = spot(s, lat, LAKE); b = mf.lathe([(0.02, -2), (5, -1), (5.5, 1.5), (2.2, 6), (0.7, 7), (0.6, 24), (0.02, 24.2)], 12); lay(iron, b, M_, (RED, COBALT, CORN)[i % 3], refine=False); add(hull, ink(b, 0.35).transform(M_), INK, soft=True); lay(pics, two("cock", 15, 18, 0, 33, 0.3), M_ @ at(0, 0, 0, 25 * math.sin(i * 2.2)), 1.0, bake=False, refine=False)

def rim_at(u, i):
    """A spot on the rim line: segment i, fraction u; and the direction out of the rock."""
    a, b = np.array(RIM[i], float), np.array(RIM[i + 1], float); d = (b - a) / np.linalg.norm(b - a); return a + (b - a) * u, np.array([-d[1], d[0]])


i2 = RIM.index((412, 190))
for k, (i, u, w) in enumerate(((i2 + 1, 0.55, 40), (i2 + 2, 0.5, 40), (i2 + 3, 0.62, 42), (i2 + 4, 0.75, 40), (i2 + 6, 0.35, 40))):      # tour posters, forty meters wide
    q, n = rim_at(u, i); n = n if not inside(TABLE, *(q + n * 5)) else -n; p = q + n * 15; M_ = ground(p[0], 0, p[1], math.degrees(math.atan2(-n[0], -n[1]))); h = w * 1.36; paint(pic("poster%d" % (k % 3), w, h, 0, 92 - h / 2).transform(M_)); lay(flat, struts([(-w / 2 - 2, 92.5, 0), (-w / 2 - 2, 92 - h, 0)], [(w / 2 + 2, 92.5, 0), (w / 2 + 2, 92 - h, 0)], 1.3, 5), M_, INK, refine=False); lay(iron, struts([(-w * 0.4, 92.5, 0), (w * 0.4, 92.5, 0)], [(-w * 0.4, 101, 16), (w * 0.4, 101, 16)], 0.8, 4), M_, RED, refine=False)
for i, u in ((i2 + 1, 0.05), (i2 + 3, 0.05), (i2 + 4, 0.25)):                # and pipes where the lake runs over
    q, n = rim_at(u, i); n = n if not inside(TABLE, *(q + n * 5)) else -n; M_ = ground(q[0], 0, q[1], math.degrees(math.atan2(-n[0], -n[1]))); lay(iron, tk.moved(mf.lathe([(5.4, 0), (5.4, 18), (6.6, 18.2), (6.6, 20.5), (4.6, 20.5)], 14), 0, 86, 0, rx=-90), M_, CORN, refine=False); lay(flat, moved(plate([(4.7 * math.cos(q), 4.7 * math.sin(q)) for q in np.arange(14) * 0.4488], 0), 0, 86, -20.0), M_, INK, refine=False)
    y = np.array([85.5, 84, 78, 66, 48, 26, 0]); o = np.array([-20, -23.5, -27, -30, -32, -33.5, -34.0]); G = np.stack([np.stack([np.full(7, x), y, o - 1.2 * (abs(x) < 2)], 1) for x in (-4.2, 0, 4.2)], 1); m = grid_mesh(G, uv=np.stack([np.tile([0, 4, 8], 7), np.repeat(y * 0.6, 3)], 1)); m = m if m.N[:, 2].sum() < 0 else m.flip(); lay(lake, m, M_, "#d8fff0", refine=False); lay(flat, mf.concat([path_bar(np.stack([np.full(7, x), y, o - 0.5], 1), 0.6, 4) for x in (-4.2, -1.4, 2.0, 4.2)]), M_, BONE, refine=False); solid(flat, lumps([(-5, 0, -34, 5), (1, 0, -37, 6.4), (6, 0, -33, 4.6)]).transform(M_), BONE, 0.5, soft=True)

# =============================================================================================== the start: a pier full of fans
for a_, b_z in ((-212, 150),):
    lay(timber, mf.concat([cbox(27, 1.4, 12.0).move(0, 0, z) for z in np.arange(a_ + 6, b_z, 12.6)]).rotate(0, 0, 0), ground(0, LAKE + 5, 0), "#e8a878", refine=False)
    zp = np.arange(a_ + 34, b_z, 24.0); lay(timber, struts([(x, -9 if z > -150 else -106, z) for z in zp for x in (-11, 11)] + [(-11, -32, a_ + 34), (11, -32, a_ + 34)], [(x * 1.0, 0, z) for z in zp for x in (-11, 11)] + [(-11, 0, a_ + 6), (11, 0, a_ + 6)], 1.1, 5), ground(0, LAKE + 5, 0), "#8a5038", refine=False)
    for sg in (-1, 1):
        paint(upright((sg * 13.7, LAKE + 4.2, a_), (sg * 13.7, LAKE + 4.2, b_z), 1.7, "braid", 9))
FANS = []
for sg in (-1, 1):
    for g in range(4):                                                       # blocks of fans that jump in turn: the wave goes along the pier
        z0 = -96 + 60 * g; rows = []
        for r_ in range(3):
            for j in range(5 - (r_ == 1)):
                x = sg * (33 + 10.5 * r_ + 1.2 * math.sin(3 * j + g)); y = LAKE + 15 + 9.5 * r_ + 1.5 * math.sin(5 * j + r_); z = z0 + 11.0 * (j - 2 + 0.5 * (r_ == 1)); k = (j * 3 + r_ * 2 + g + (sg > 0)) % 4; R = 11.5 + 1.5 * math.sin(7 * j + 2 * r_ + g); yaw = sg * 38.0
                rows.append((pics, pic("fan%d" % k, R, R).rotate(0, yaw, 0).move(x, y, z), 1.0)); rows.append((flat, moved(mf.cylinder(R * 0.49, 1.6, 14), rx=90).move(0, 0, 0.15).rotate(0, yaw, 0).move(x, y, z), INK)); rows.append((flat, struts([(x, LAKE - 4, z + 1.2)], [(x, y - R * 0.3, z + 1.2)], 0.75, 5), (RED, COBALT, CORN, "#58a894")[k]))
        t.mover(t.part(rows, "pump", world=True, pivot=(0, 0, 0), slide=(0, 1, 0), d0=0.0, d1=3.4, period=4, phase=-0.5 * g))
    for r_ in range(3):
        add(timber, cbox(9.6, 2.0, 250).move(sg * (34.5 + 10.5 * r_), LAKE + 1.5 + 3.0 * r_, -8), "#c87a4a", refine=False); paint(upright((sg * (29.6 + 10.5 * r_), LAKE + 0.8 + 3.0 * r_, -133), (sg * (29.6 + 10.5 * r_), LAKE + 0.8 + 3.0 * r_, 117), 1.9, "braid", 8))
for i, (z, sg) in enumerate(((-128, 1), (-128, -1), (124, 1), (124, -1))):
    M_ = ground(sg * 27, LAKE, z); lay(iron, struts([(0, -8, 0)], [(0, 46, 0)], 1.3, 6), M_, RED, refine=False); paint(moved(pic("poster%d" % (i % 3), 13, 17.7), 0, 36, -1.7).transform(M_)); lay(flat, mf.concat([struts([(-7, y, -1.4)], [(7, y, -1.4)], 0.6, 4) for y in (27, 45)] + [plate([(-6.4, 27.4), (6.4, 27.4), (6.4, 44.6), (-6.4, 44.6)], 1.5, front=1)]), M_, INK, refine=False)

# =============================================================================================== rings
turn = lambda m, q: m.rotate(0, 0, q)                                          # noqa: E731
def vanes(poly, z, col, off, n=6):
    return (glow, mf.concat([turn(facing(plate(poly, sg * z, front=sg), (0, 0, sg)), 360.0 / n * i + off) for sg in (-1, 1) for i in range(n)]), tk.rgb(col))


sail_ = [(-3.4, 15.9), (3.2, 15.9), (4.6, 17.6), (6.4, 21.8), (2.2, 20.4), (-1.6, 18.2)]; sail_k = [(-4.0, 15.9), (3.6, 15.9), (5.2, 17.4), (7.6, 22.9), (1.9, 21.2), (-2.2, 18.6)]
t.ring_art([(flat, tk.ring_pipe(16.2, 0.80, 44, 6), tk.rgb(COBALT) * 1.15), vanes(sail_, 0.32, RED, 0), vanes(sail_, 0.32, BONE, 30), (flat, vanes(sail_k, 0.2, INK, 0, 12)[1], INK), (flat, tk.ring_pipe(17.1, 0.20, 44, 3), INK), (flat, tk.ring_pipe(15.42, 0.16, 44, 3), INK), (glow, tk.ring_pipe(15.16, 0.22, 44, 4), "#fff4c0")])
arrow = mf.concat([plate([(-0.35, 8.2), (0.35, 8.2), (0.35, 10.2), (1.5, 10.2), (0, 13.0), (-1.5, 10.2), (-0.35, 10.2)], -0.3, depth=0.6), plate([(-0.35, 8.2), (0.35, 8.2), (0.35, 10.2), (1.5, 10.2), (0, 13.0), (-1.5, 10.2), (-0.35, 10.2)], 0.3, front=1)])
t.gold_art([(flat, tk.ring_pipe(7.95, 0.62, 30, 6), tk.rgb("#e8a010") * 1.3), (glow, tk.ring_pipe(7.35, 0.17, 32, 4), "#ffd23a"), (glow, mf.concat([turn(arrow.copy(), q) for q in np.arange(0, 360, 90.0)]), "#ffc21a"), (flat, tk.ring_pipe(8.7, 0.16, 30, 3), INK)])
t.gate_colour, t.gate_dark, t.gold_colour = "ffd23a", "0b2a6a", "ffc229"

# =============================================================================================== wind that helps
def curls(s, push, n, w, seed):
    """Drawn gusts, like the ones in the sky: a straight stroke that ends in a snail."""
    q = np.random.default_rng(seed); d = tk.unit(V(push)); u = tk.unit(np.cross([0, 1.0, 0], d)); out = []; c = V(0, 0, 0)
    for k in range(n):
        a = 2 * math.pi * (k + 0.5 * q.uniform(-0.6, 0.6)) / n; r = q.uniform(0.75, 1.1) * w; o = c + u * math.cos(a) * r + UPR * math.sin(a) * r * 0.8 + d * q.uniform(-16, 16); side = u * math.cos(a) + UPR * math.sin(a); L_ = q.uniform(15, 24); h = np.linspace(0, 3.3 * math.pi, 28); R = 2.9 * (1 - h / h[-1] * 0.86); w2 = np.cross(d, side) * (1 if k % 2 else -1); P = [o - d * L_, o - d * L_ * 0.6, o - d * L_ * 0.25, o] + [o + d * min(2.0, 0.8 * b) + side * (R[0] - R_ * math.cos(b)) + w2 * R_ * math.sin(b) for b, R_ in zip(h[1:], R[1:])]; out.append(pipe_along(P, np.r_[0.04, 0.2, 0.34, 0.42, np.linspace(0.32, 0.22, 27)], 4))
    return mf.concat(out)


for k, (s, up, a, r) in enumerate(((66, 0.0, 9.0, 24), (2110, 0.45, 9.0, 24), (3935, 0.0, 9.0, 24))):
    d = t.dir(s) if hasattr(t, "dir") else t.frame(s) @ V(0, 0, 1); push = tk.unit(d + UPR * up) * a; m = curls(s, push, 7, 15.5, 70 + k); t.field("TAILWIND", t.at(s), 30, push=push, sound="hz_gust", phase=0, period=8, on=4, meshes=[(flat, m, BONE), (hull, ink(m, 0.22), INK)])

# =============================================================================================== how the preview treats one-sided paint: its back is simply not there, as in the game (ink lines live from that)
_surface = tk.Look._surface


def surface(self, S_, tri, bu, bv, d, dist, px):
    c, mt = _surface(self, S_, tri, bu, bv, d, dist, px); k = [i for i, r in enumerate(self.rows) if r["name"].startswith("flat")]; bk = np.isin(mt, k) & (np.abs(c[:, :3] - [1.0, 0.0, 1.0]).max(1) < 1e-6); c[bk, 3] = -2.0; return c, mt


tk.Look._surface = surface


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


MEDALS = dict(bronze=99.0, silver=89.0, gold=80.0, raceGold=258.0)          # seconds, set by the lead on Dec 24 from the engine run (strong pilot: best lap 78.4, race 249.5)


def medals():
    """Measured medal times instead of the kit's guess from the lap length."""
    path = os.path.join(t.out, "track.json"); d = json.load(open(path)); m = dict(MEDALS); d["raceGold"] = m.pop("raceGold"); d["medals"] = m; json.dump(d, open(path, "w"), separators=(",", ":"))


HOME = "/home/you/ashfall/campaign/speed/record4/windfall"
COURSE = 'New("windfall", "WINDFALL", 4, 144, "a storm on a leash"),'


def pack():
    """The folder the record lane copies into the game: Tracks/windfall and Soundscape/Encore/windfall, as they were tested."""
    import shutil
    import uuid
    if t.errors:
        raise SystemExit("not packed: fix the errors above")
    stage = os.path.join(t.out, "..", "stage"); shutil.rmtree(stage, ignore_errors=True); PR = "Assets/StreamingAssets/PlayableR23"; tk.GAME = stage; tk.TRACKS = os.path.join(stage, PR, "Tracks"); os.makedirs(tk.TRACKS); t.install()
    enc = os.path.join(stage, PR, "Soundscape/Encore"); os.makedirs(enc); song = os.path.join(HOME, "song/windfall"); shutil.copytree(song, os.path.join(enc, "windfall"))
    for q in ["windfall"] + ["windfall/" + f for f in sorted(os.listdir(song))]:
        g = uuid.uuid5(uuid.NAMESPACE_URL, "speed:v030:audio:%s/Soundscape/Encore/%s" % (PR, q)).hex; open(os.path.join(enc, q + ".meta"), "w").write("fileFormatVersion: 2\nguid: %s\n%sDefaultImporter:\n  externalObjects: {}\n  userData: \n  assetBundleName: \n  assetBundleVariant: \n" % (g, "folderAsset: yes\n" if q == "windfall" else ""))
    new, dst = os.path.join(HOME, "install.new"), os.path.join(HOME, "install"); shutil.rmtree(new, ignore_errors=True); os.makedirs(os.path.join(new, "Soundscape")); shutil.move(os.path.join(tk.TRACKS), os.path.join(new, "Tracks")); shutil.move(enc, os.path.join(new, "Soundscape/Encore")); open(os.path.join(new, "course-line.txt"), "w").write(COURSE + "\n"); shutil.rmtree(stage)
    if os.path.isdir(dst):
        os.rename(dst, dst + ".old")
    os.rename(new, dst); shutil.rmtree(dst + ".old", ignore_errors=True); print("  packed", dst)


def view(k):
    """One full-size picture from the line."""
    v = [float(x) for x in k.split(":")] + [0.0] * 5; F = t.frame(v[0]); a, b = math.radians(v[3]), math.radians(v[4]); e = t.off(v[0], v[1], v[2] + 0.8); t.shot("at-%s" % k.replace(":", "_"), e, e + F @ V(math.sin(a) * math.cos(b), math.sin(b), math.cos(a) * math.cos(b)) * 20, t=v[0] / 46.0, ss=2)


# =============================================================================================== build
if __name__ == "__main__":
    fit_walls(); ledger(); t.build(); MEDALS and medals(); t.check(); wall_faults()
    views = [k for a in sys.argv if a.startswith("--at=") for k in a[5:].split(",")]   # --at=640,1200:0:0:40  full-size pictures: s : lat : vert : degrees to the right : degrees up
    if views:                                                                # one build, four painters
        import multiprocessing as mp
        t.look()
        with mp.get_context("fork").Pool(4) as pool:
            pool.map(view, views, chunksize=1)
    if "--fly" in sys.argv:
        t.fly(24, W=640, H=400); t.overview()
    for q in [a for a in sys.argv if a.startswith("--to=")]:                 # --to=<project>: install into another copy of the game (a test copy)
        tk.GAME = q[5:]; tk.TRACKS = os.path.join(tk.GAME, "Assets/StreamingAssets/PlayableR23/Tracks"); t.install()
    if "--pack" in sys.argv:                                                 # fill record4/windfall/install: track, song, .meta files, the course line
        pack()
    if "--install" in sys.argv:
        t.install()
