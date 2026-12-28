"""CONGA LINE: the night KING CONGA found the beat and the whole city fell in behind him. Down a boulevard of dancing houses, into the subway beside the
night express, through a laundromat as big as a cathedral, down main street with the taxis in line, up round the tower and through a neon hand, over the
roofs, between KING CONGA's palms, past his face (he winks), and home over the bridge that two harbor cranes swing as a jump rope."""
import json
import math
import os
import sys
import time

import numpy as np

import trackkit as tk
from trackkit import V, mf, moved

BPM = 132
t = tk.Track("conga-line", "CONGA LINE", song="conga_line", bpm=BPM, tagline="the whole city dances behind him", far=1500)
LINE_Y = 36.0                                                                # height of the start over the street
_part = t.part


def part(meshes, *a, **k):
    """Same as t.part, with all meshes of one material joined (fewer draw calls)."""
    rows, by = [], {}
    for q in meshes or ():
        m = q[1].copy(); m = tk.tinted(m, q[2]) if len(q) > 2 and q[2] is not None else m
        if id(q[0]) not in by:
            by[id(q[0])] = len(rows); rows.append((q[0], []))
        rows[by[id(q[0])]][1].append(m)
    f = sys._getframe(1)
    while f.f_code.co_name in ("group", "flip"):
        f = f.f_back
    p = _part([(a_, mf.concat(ms)) for a_, ms in rows], *a, **k); WHERE[id(p)] = f.f_lineno; return p


t.part = part
WHERE = {}                                                                   # line of this file that made a moving part

# =============================================================================================== the line
pen = t.pen(0, LINE_Y, 0, heading=0)
pen.straight(168, 0).mark("lip")                                             # the boulevard
pen.straight(24, -5).straight(24, -14.5).straight(44, -34).straight(24, -14.5).straight(24, -5).mark("deep")      # down the subway steps
pen.arc(84, 90, 0).mark("station").straight(192, 0).mark("door")             # beside the express
pen.straight(188, 16).mark("rinse").arc(84, 90, 41).mark("street")           # the laundromat, out through its last drum
pen.straight(186, 0).mark("tower").arc(80, -270, 84).mark("roofs")            # main street; round the tower
pen.straight(24, 0)
pen.go(0, 66, 300, 0, r=92.0, turns="rsr").mark("square")                    # over the roofs, into the square
pen.straight(90, 0).mark("belly").arc(104, 32, 26).arc(104, -32, 29).mark("ear")
pen.straight(18, 5).arc(94, -180, -30).mark("bay")                           # round behind him
R_ = -pen.x / 2; run = pen.z + 190.0; y = pen.y
pen.straight(run * 0.36, -(y - 34) * 0.78).straight(run * 0.64, -(y - 34) * 0.22).mark("quay")
pen.arc(R_, -180, LINE_Y - 34).straight(190, 0)
pen.pts.pop()
t.line(pen, round_y=17.0)
S, L = t.s, t.length
if "--line" in sys.argv:
    p = t.P; T = t.T
    a, b = T[(np.arange(t.n) - 8) % t.n], T[(np.arange(t.n) + 8) % t.n]; rad = 16 / np.maximum(np.arccos(np.clip((a * b).sum(1), -1, 1)), 1e-5); pitch = np.degrees(np.arcsin(T[:, 1])); print("tightest", rad.min().round(1), "at", int(rad.argmin()), "steepest", pitch.min().round(1), pitch.max().round(1))
    for i, j in tk._runs(rad < 60):
        print("  tight %d-%d %.0f" % (i, j, rad[i:j + 1].min()))
    q = np.arange(0, t.n, 4); P = p[q]
    for i, s in enumerate(q):
        g = np.abs(q - s); g = np.minimum(g, L - g); d = np.linalg.norm(P - P[i], axis=1); d[g < 140] = 1e9
        if d.min() < 60 and i % 4 == 0:
            print("  near", s, int(q[d.argmin()]), d.min().round(1))
    for k, v in sorted(t.marks.items(), key=lambda q: q[1]):
        print("  %-10s %5.0f" % (k, v), t.at(v).round(0), "heading %.0f" % (math.degrees(math.atan2(*t.fwd(v)[[0, 2]])) % 360))
    t.plan(); sys.exit()

import conga_line_art as art                                                 # noqa: E402
from conga_line_art import BLUE, CREAM, CYAN, INK, LILAC, MAGENTA, MINT, NIGHT, ORANGE, PLUM, ROSE, TEAL, TOMATO, VIOLET, YELLOW  # noqa: E402
import conga_line_kit as kit                                                 # noqa: E402
from conga_line_kit import both, carve, cbox, facing, lid, octa, panel, path_bar, pic, place, plate, sag, shell, struts, two, upright  # noqa: E402

UPR, TAU = V(0, 1, 0), 2 * math.pi

# =============================================================================================== air, light, materials
SKY = os.path.join(tk.STAGE, t.slug, "sky-%s.png" % art.rev(art.sky))
if not os.path.exists(SKY):
    art.sky(SKY)
t.sky("#5a3ac0", "#d060c0", "#5a3aa0", light=0.62, floor=(0.30, 0.25, 0.36), panorama=SKY); t.fog("#5a2f9e", 0.00042); t.sun(208, 40, "#ffe2c0", 0.80, glow=0.0); t.racers_light("#8a70d0", "#c07ac0", "#7a4aa0", 1.0)
t.cell = 520.0; t.exposure = 1.0; t.par = 42.0; t.roof = 230.0
t.gate_colour, t.gate_dark, t.gold_colour = "3affd0", "17101f", "ffc21f"


def M(name, gen, **k):
    return t.mat(name, gen, **k, rev=art.rev(gen))


flat = M("flat", art.flat_paint, tile=9.0, size=256, relief=0.0); brick = M("brick", art.brick, tile=12.0, size=512, relief=0.0); tiles = M("tiles", art.tiles, tile=12.0, size=512, relief=0.0); street = M("street", art.street, tile=64.0, size=1024, relief=0.0); city = M("city", art.city, tile=72.0, size=1024, relief=0.0)
bay = M("bay", art.bay, tile=90.0, size=512, relief=0.0); foam = M("foam", art.foam, tile=14.0, size=512, relief=0.0); vinyl = M("vinyl", art.vinyl, tile=8.0, size=512, relief=0.0); kong_ = M("kong", art.kong_skin, tile=kit.SKIN, size=2048, relief=0.0)
pics = M("pics", art.pictures, kind="cut", tile=art.PM, size=art.SIZE, relief=0.0); glow = t.mat("glow", kind="glow", emit=1.2); haze = t.mat("haze", kind="beam"); ink = t.mat("ink", kind="glow", emit=0.0)
neon = tk.Mat(); neon.name, neon.kind, neon.m, neon.emit = "neon", "glow", pics.m, 0.5
MATS = dict(t.mats, neon=neon)
for q in t.mats.values():                                                    # unshaded materials never read roughness or occlusion: leave those maps out (half the memory)
    if q.m.unshaded and q.m.gen:
        q.m.textures = lambda f=q.m.textures: {k: v for k, v in f().items() if k != "orm"}
PAINT = {"flat": 9.0, "glow": 9.0, "neon": 0.0, "pics": 0.0}                    # materials that a moving part draws from the picture sheet, and their tile
_bake, _shift, RANGE = t._bake_part, t._append, {}


def on_sheet(m, tile):
    """A mesh in plain paint, moved to the patch of plain paint on the picture sheet: every triangle shifted by whole tiles, the big ones shrunk to one tile.
    Small ones take one point of the paint, so that their corners can be shared."""
    I = m.I.reshape(-1).astype(int); T = (m.UV[I] / tile).reshape(-1, 3, 2).astype(float); lo = T.min(1, keepdims=True); T = (T - lo) / np.maximum((T - lo).max((1, 2), keepdims=True), 1.0) + lo % 1.0; q = m.P[m.I]; T[np.linalg.norm(q - np.roll(q, 1, 1), axis=2).max(1) < 16.0] = 1.0
    u0, v0, u1, v1 = art.cell("paint", 2.0); uv = np.reshape(T, (-1, 2)) / 2.0 * [u1 - u0, v1 - v0] + [u0, v0]; key, at, inv = np.unique(np.round(np.c_[m.P[I], m.N[I], m.C[I][:, :3], uv], 3), axis=0, return_index=True, return_inverse=True)
    q = mf.Mesh(m.P[I][at], inv.reshape(-1, 3), m.N[I][at], uv[at]); q.C = m.C[I][at].copy(); q.C[:, :3] *= 1.08; return q


def bake_part(p):
    """The light first, then everything that can be on the picture sheet becomes one mesh: one draw call instead of three or four."""
    if p.name == "fireworks":                                                # pure light, one color each: they keep the glowing paint
        return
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
COUNT, HELPERS = {}, ("paint", "put", "add", "prop", "propat", "still")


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


def still(rows, vis=0.0, soft=False, refine=False):
    """Rows that already stand in the world."""
    for r in rows:
        if r[0] in ("pics", "neon"):
            paint(r[1], 1.0 if r[2] is None else r[2], vis=vis, soft=soft)
        else:
            add(MATS[r[0]], r[1], r[2], refine=refine, vis=vis, soft=soft)


def prop(rows, x, y, z, yaw=0.0, k=1.0, pitch=0.0, roll=0.0, **kw):
    """A prop of the kit in the world; it looks toward azimuth yaw + 180 (yaw 0: south)."""
    still(place(rows, x, y, z, yaw, pitch, roll, k), **kw)


def beside(rows, s, lat, h=0.0, turn=0.0, k=1.0, roll=0.0, rel=False):
    """Prop rows moved into the world beside the line, h metres over the street (rel: over the line). turn 0 looks back at the pilot who comes, -90 to the right, 90 to the left."""
    p = t.off(s, lat, 0); f = t.fwd(s); return place(rows, p[0], h + (t.at(s)[1] if rel else 0.0), p[2], math.degrees(math.atan2(f[0], f[2])) + turn, 0.0, roll, k)


def propat(rows, s, lat, h=0.0, turn=0.0, k=1.0, rel=False, **kw):
    still(beside(rows, s, lat, h, turn, k, rel=rel), **kw)


def live(rows):
    """Prop rows for a moving part: pictures shine a little, so that no light has to be baked for them."""
    return [((neon if r[0] in ("pics", "neon") else MATS[r[0]]), r[1], r[2] if len(r) > 2 else None) for r in rows]


def group(rows, move="pump", centre=None, **k):
    """World-placed prop rows as one moving part."""
    c = np.mean([r[1].P.mean(0) for r in rows], 0) if centre is None else V(centre); return t.part([(a, m.copy().move(*(-c)), col) for a, m, col in live(rows)], move, pivot=c, world=True, **k)


def flip(A, B, phase=0.0, move="hold", period=2, **k):
    """Two poses that take turns on every beat; both ride on the same movement when there is one."""
    for i, rows in enumerate((A, B)):
        if rows:
            for h in range(int(period) // 2):
                t.mover(group(rows, move, window=(i + 2 * h, i + 2 * h + 1), period=period, phase=phase, **k))


def flat_distance(X, Z, s0, s1, step=3.0):
    """Horizontal distance to a stretch of the line."""
    Q = t.at(np.arange(s0, s1, step)); d = np.full(np.shape(X), 1e9)
    for q in Q:
        d = np.minimum(d, np.hypot(X - q[0], Z - q[2]))
    return d


def line_distance(P, s0, s1, step=1.0):
    P = np.asarray(P, float).reshape(-1, 3); Q = t.at(np.arange(s0, s1, step)); d = np.full(len(P), 1e9)
    for q in Q:
        d = np.minimum(d, np.linalg.norm(P - q, axis=1))
    return d


def look_at_line(p, s):
    """The yaw that turns a picture (which faces -z) from p toward the line at s."""
    d = t.at(s) - V(p); return math.degrees(math.atan2(-d[0], -d[2]))


def pick(m, keep):
    """The mesh without the triangles of the vertices left out."""
    at = np.cumsum(keep) - 1; m = m.copy(); m.I = at[m.I[keep[m.I].all(1)]]; m.P, m.N, m.UV, m.C = m.P[keep], m.N[keep], m.UV[keep], m.C[keep]; return m


def rim_(x, h, z, w, d):
    """The edge of a roof as one square band: outside, top, inside."""
    w, d, a, b = w / 2 + 0.7, d / 2 + 0.7, h - 0.5, h + 1.7; X, F, N = [], [], []
    for i in range(4):
        c0, c1 = [V((-1, 1, 1, -1)[k % 4], 0, (-1, -1, 1, 1)[k % 4]) for k in (i, i + 1)]; o = V((0, 1, 0, -1)[i], 0, (-1, 0, 1, 0)[i]); q = lambda c, y, e: V(x + c[0] * (w - e), y, z + c[2] * (d - e))      # noqa: E731,B023
        for f_, n_ in (((q(c0, a, 0), q(c1, a, 0), q(c1, b, 0), q(c0, b, 0)), o), ((q(c0, b, 0), q(c1, b, 0), q(c1, b, 1.4), q(c0, b, 1.4)), V(0, 1, 0)), ((q(c0, b, 1.4), q(c1, b, 1.4), q(c1, a, 1.4), q(c0, a, 1.4)), -o)):
            k = len(X); X += list(f_); N += [n_] * 4; t_ = [(k, k + 1, k + 2), (k, k + 2, k + 3)]; F += t_ if np.dot(np.cross(f_[1] - f_[0], f_[2] - f_[0]), n_) > 0 else [(p_, r_, q_) for p_, q_, r_ in t_]
    X = np.array(X); return mf.Mesh(X, F, np.array(N, float), X[:, [0, 2]])


def crowd(A, B, s0, s1, lat, h=0.0, size=6.0, turn=None, rel=False, seed=0):
    """Guests along the line from s0 to s1, looking at it; the two poses go into the lists A and B."""
    w = size * 1160 / 216; n = max(1, int(round((s1 - s0) / w)))
    for i in range(n):
        s = s0 + (s1 - s0) * (i + 0.5) / n; tn = (-90 if lat < 0 else 90) if turn is None else turn
        for q, C in enumerate((A, B)):
            C += beside([("pics", pic("crowd%d" % ((q + i + seed) % 2), (s1 - s0) / n, size, 0, size / 2, flip=(i + seed) % 3 == 1), 1.0)], s, lat, h, tn, rel=rel)


HX, HZ = t.at(0)[[0, 2]]
WATER = -4.0; COAST = -112.0
# =============================================================================================== the ground: wet streets full of paper, and the bay
hole = lambda P: (line_distance(P * [1, 0, 1] + [0, 0, 0], 196, 300) < 20.5) | (line_distance(P * [1, 0, 1], 846, 990) < 22.8) | ((P[:, 0] > 257) & (P[:, 0] < 485) & (P[:, 2] > 346) & (P[:, 2] < 436))      # noqa: E731  (where the subway goes down and the laundry comes up)
gx, gz = np.meshgrid(np.arange(COAST + 32, 1180, 64.0), np.arange(-620, 1000, 64.0)); gx, gz = gx.reshape(-1), gz.reshape(-1)
near_ = (np.hypot(gx - 0, gz - 240) < 120) | ((gx > 210) & (gx < 640) & (np.abs(gz - 370) < 120)); sheets = [lid(x - 32, x + 32, z - 32, z + 32, 0.0, 4 if n else 2, 4 if n else 2) for x, z, n in zip(gx, gz, near_)]
add(street, mf.concat([carve(m, hole, 3) if n else m for m, n in zip(sheets, near_)]), refine=True)
gx, gz = np.meshgrid(np.arange(-1300, COAST, 90.0), np.arange(-1000, 1300, 90.0)); add(bay, mf.concat([lid(x - 45, min(x + 45, COAST), z - 45, z + 45, WATER) for x, z in zip(gx.reshape(-1), gz.reshape(-1))]), refine=False)
add(brick, panel((COAST, -620), (COAST, 1000), WATER - 2, 0.0, 30, 1, inward=True), "#c86a9a", refine=False); add(flat, cbox(3.0, 1.4, 1620).move(COAST, 0.4, 190), CREAM, refine=False)

# =============================================================================================== the boulevard: every house dances
W_ = 27.0; walk = [[], []]
for sg, x0, za, zb in ((-1, -34.0, -172.0, 152.0), (1, 34.0, -253.0, 152.0)):
    n = int(round((zb - za) / W_)); half = [[[], [], []], [[], [], []]]
    for j in range(n):
        z = za + (zb - za) * (j + 0.5) / n; i = (j * 3 + (sg > 0) * 4) % 10; h = (62, 47, 74, 55, 68, 44, 80, 58)[(j * 5 + (sg > 0) * 3) % 8]; fc = {2: 0, 6: 1, 10: 2, 13: 0}.get(j) if sg < 0 else {0: 1, 4: 2, 8: 0, 12: 1}.get(j); rf = ("tank", "crowd", "neon", "hat", "crowd")[(j * 2 + (sg > 0)) % 5]; rf = "hat" if fc is not None else rf
        R, A, B = kit.house(W_ - 0.6, h, 26.0, i, 40 * (sg > 0) + j, fc, rf); q = half[j % 2]
        for dst, src in zip(q, (R, A, B)):
            dst += place(src, x0, 0, z, 90.0 * sg)
    for p_, (R, A, B) in enumerate(half):                                    # they bow over the street and back, the windows ride along
        sway = dict(centre=(x0, 0, 0), axis=(0, 0, 1), a1=2.6, period=4, phase=p_ * 2 + (sg > 0)); t.mover(group(R, "swing", **sway)); flip(A, B, move="swing", **sway)
    crowd(walk[0], walk[1], L - 178 if sg < 0 else L - 190, L + 160, sg * 30.0, 0.2, 5.2)
crowd(walk[0], walk[1], L - 178, L + 160, -27.0, 0.0, 4.2, seed=1); crowd(walk[0], walk[1], L - 186, L + 160, 27.0, 0.0, 4.2, seed=1)
flip(walk[0], walk[1])
hop = [[], []]                                                               # the conga line of taxis down the middle, hop by hop
for j, z in enumerate(np.arange(-240, 168, 13.0)):
    for k_, x in enumerate((-9.0, 9.0)):
        hop[(j + k_) % 2] += place(kit.taxi(j + k_ * 2, k=1.18, roof=(j + k_) % 2 == 0), x + (2.0 if j % 2 else -2.0), 0, z, 180.0)
for i, q in enumerate(hop):
    t.mover(group(q, "pump", phase=2 * i, period=4, d0=0.0, d1=2.6))
for z in np.arange(-236, 160, 44.0):
    t.lamp((0, 26, z), "#ffb070", 0.62, 26, 120); t.lamp((-22, 9, z + 22), "#ff5aa0", 0.45, 16, 70); t.lamp((22, 9, z + 22), "#ffb84a", 0.45, 16, 70)
for j, z in enumerate((-168, -118, -68, -18, 34, 84)):                        # lanterns and washing over the street, higher than the rings
    nm, hh, y = (("garland", 6.4, 76), ("laundry", 9.5, 80))[j % 2]; q = sag(V(-34, y, z), V(34, y - 2, z + 8), 6.0, 2); [paint(upright(q[i] - [0, hh, 0], q[i + 1] - [0, hh, 0], hh, nm), soft=True) for i in range(2)]

# =============================================================================================== down the subway: the hood, the shaft
def egg_(s, n=28):
    """Cross-section of the subway: a round shaft that opens into the wide station."""
    k = tk.smoothstep(326.0, 392.0, s); e = tk.smoothstep(620.0, 650.0, s); a, b, cy, m = 20.5 + 14.0 * k, 20.5 + 2.5 * k + 7.0 * e, 5.5 * k + 7.0 * e, 2.0 + 2.2 * k; q = (np.arange(n) + 0.5) * TAU / n - math.pi / 2; c, z = np.cos(q), np.sin(q); return np.stack([a * np.sign(c) * np.abs(c) ** (2 / m), cy + b * np.sign(z) * np.abs(z) ** (2 / m)], 1)


TUBE0 = 216.0
bands = [TUBE0] + list(np.arange(228, 652, 12.0)) + [651.0]
for i, (a, b) in enumerate(zip(bands[:-1], bands[1:])):
    col = (MAGENTA, "#ff7a3a", VIOLET, "#ff5a6a")[i % 4] if a < 330 else ("#1fb8b0", "#1a9fb8")[i % 2]; add(tiles, t.loft(a, b, egg_, step=6.0, inside=True), col)
for i, a in enumerate(np.arange(TUBE0, 300, 12.0)):
    add(flat, t.loft(a, a + 12.0, lambda s: egg_(s) * 1.06, step=6.0), (MAGENTA, YELLOW)[i % 2], refine=False)


def toward(m, d):
    """The sheet turned so that it faces d."""
    m = m.copy()
    if (m.N * np.float32(d)).sum() < 0:
        m.flip()
    return m


def endwall(prof, R, s, col, d):
    """A wall across a hall with a round hole at the line, seen by the pilot who comes (d = -1) or by one who looks back (1)."""
    q = np.arange(40) * TAU / 40; put(tiles, plate([tuple(p) for p in prof], 0.0, holes=[[(R * math.cos(a), R * math.sin(a)) for a in q]], front=d), s, 0, 0, col, level=False, refine=False)


def egg_ball(r, deep):
    """The back of an eye: half a ball behind it."""
    return facing(moved(mf.lathe([(r * math.cos(a), deep * math.sin(a)) for a in np.linspace(0, math.pi / 2, 6)], 22), rx=90), None)


def eye_(r, look=(0, 0), iris=MINT, lid_=VIOLET, shut=0.3):
    """A big comic eye that looks toward -z."""
    d = lambda q, z, c, x=0.0, y=0.0: ("flat", facing(moved(mf.disc(q, 26), x, y, z, rx=-90), (0, 0, -1)), c)      # noqa: E731
    a = np.radians(np.linspace(180, 0, 20)); y0 = r * (1 - 2 * shut); top = [(r * 1.0 * math.cos(q), r * 1.0 * math.sin(q)) for q in a if r * math.sin(q) >= y0]
    return [("flat", egg_ball(r * 1.10, r * 0.95), lid_), ("flat", facing(moved(mf.cylinder(r * 1.12, r * 0.5, 26, False), rx=-90), None), INK), d(r * 1.12, -r * 0.5, INK), d(r, -r * 0.52, CREAM), d(r * 0.56, -r * 0.54, iris, look[0] * r * 0.4, look[1] * r * 0.4), d(r * 0.36, -r * 0.56, INK, look[0] * r * 0.4, look[1] * r * 0.4), d(r * 0.13, -r * 0.58, "#ffffff", look[0] * r * 0.4 - r * 0.18, look[1] * r * 0.4 + r * 0.18)] + ([("flat", plate(top, -r * 0.60), lid_), ("flat", path_bar([(top[0][0], y0, -r * 0.60), (top[-1][0], y0, -r * 0.60)], r * 0.05, 4), INK)] if len(top) > 2 else [])


# the subway has a mouth: lips, teeth, eyes over it
F0 = TUBE0 + 0.5
put(flat, tk.ring_pipe(22.6, 2.4, 40, 8), F0, 0, 0, MAGENTA, level=False); put(flat, tk.ring_pipe(25.0, 1.0, 40, 5), F0 + 1.0, 0, 0, INK, level=False); put(glow, octa([(23.0 * math.cos(a), 23.0 * math.sin(a), -2.4) for a in np.arange(28) * TAU / 28], 0.9), F0, 0, 0, "#fff0b0", level=False)
for a in np.radians(np.linspace(38, 142, 8)):
    put(flat, moved(cbox(5.0, 6.2, 1.8, 0.4), 0, 22.4, 0).rotate(0, 0, math.degrees(a) - 90), F0 + 0.6, 0, 0, CREAM, level=False)
for sg in (-1, 1):
    for r in eye_(9.0, (sg * -0.3, 0.55), (CYAN, YELLOW)[sg > 0], ORANGE, 0.26):
        put(MATS[r[0]], r[1], F0, sg * 10.5, 32.5, r[2], level=True, refine=False)
for a in np.arange(TUBE0 + 14, 452, 14.0):                                    # neon hoops that run ahead, one color after the other
    i = int(round((a - TUBE0) / 14)); put(glow, facing(path_bar(np.c_[np.r_[egg_(a), egg_(a)[:1]] * [[0.985, 0.985]], np.zeros(29)], 0.46, 3), None), a, 0, 0, (CYAN, MAGENTA, YELLOW)[i % 3], level=False)

# =============================================================================================== the station and the night express
FLOOR = -17.0
for sg in (-1, 1):                                                           # platforms with guests, posters, lamps
    add(tiles, toward(t.loft(400, 646, [(sg * 34.0, FLOOR + 3.4), (sg * 27.6, FLOOR + 3.4)], step=8.0, closed=False), (0, 1, 0)), "#ffe0a0"); add(flat, both(t.loft(400, 646, [(sg * 27.6, FLOOR + 3.4), (sg * 27.4, FLOOR - 1)][::sg], step=8.0, closed=False)), YELLOW, refine=False)
add(tiles, t.loft(384, 650, [(-27.6, FLOOR + 0.5), (-9, FLOOR + 0.5), (9, FLOOR + 0.5), (27.6, FLOOR + 0.5)], step=8.0, closed=False), "#8a3ad0")
for sg in (-1, 1):                                                           # a frieze and a skirting that lead the eye
    for y0, y1, c in ((13.0, 16.0, MAGENTA), (16.0, 17.2, YELLOW), (FLOOR + 3.6, FLOOR + 5.0, ORANGE)):
        add(flat, t.loft(396, 646, [(sg * 33.9, y0), (sg * 33.9, y1)][::sg], step=8.0, closed=False), c, refine=False)
plat = [[], []]
for sg in (-1, 1):
    crowd(plat[0], plat[1], 408, 640, sg * 29.2, FLOOR + 3.4, 5.4, rel=True, seed=int(sg > 0))
flip(plat[0], plat[1])
for i, s in enumerate(np.arange(414, 640, 25.0)):
    for sg in (-1, 1):
        k = (i * 3 + (sg > 0)) % 4; propat([("pics", pic("poster%d" % k, 9.6, 13.2), 1.0)], s, sg * 33.6, 4.5, -90 if sg < 0 else 90, rel=True)
cone = [[], []]
for i, s in enumerate(np.arange(426.5, 640, 25.0)):                          # towers of loudspeakers between the posters, their cones jump at you on the beat
    for sg in (-1, 1):
        k = (i + (sg > 0)) % 2; yaw = -90 if sg < 0 else 90; col = (VIOLET, TOMATO, "#ff9a2a", "#e84ab0")[(i + 2 * (sg > 0)) % 4]
        propat([("flat", cbox(11.0, 20.0, 3.4, 0.6).move(0, 10.0, 0), col)] + [("flat", moved(mf.disc(q, 14), x, y, -1.76, rx=-90), INK) for x, y, q in ((0, 6.2, 5.0), (0, 14.4, 3.4))] + [("flat", mf.box(0.9, 0.9, 0.3).move(x, y, -1.7), YELLOW) for x in (-4.6, 4.6) for y in (1.0, 19.0)], s, sg * 32.2, FLOOR + 3.4, yaw, rel=True)
        for y, q in ((6.2, 4.3), (14.4, 2.8)):
            cone[k] += beside([("pics", pic("drumhead", 2 * q, 2 * q, 0, y).move(0, 0, -2.0), 1.0)], s, sg * 32.2, FLOOR + 3.4, yaw, rel=True)
for k in (0, 1):
    A_, B_ = [], []
    for q, m, c in cone[k]:
        A_.append((q, m, c)); B_.append((q, m.copy().move(*(tk.unit(m.N.mean(0)) * 1.7)), c))
    flip(A_, B_, phase=k)
for i, s in enumerate(np.arange(430, 640, 42.0)):                            # paper chains under the vault
    a, b = t.off(s, -27.0, 21.0), t.off(s + 3, 27.0, 21.0); q = sag(a, b, 3.0, 2); [paint(upright(q[j] - [0, 5.0, 0], q[j + 1] - [0, 5.0, 0], 5.0, ("garland", "laundry")[i % 2]), soft=True) for j in range(2)]
for s in np.arange(352, 648, 28.0):
    p = t.off(s, 0, 17); t.lamp(p, "#ffe8c0", 0.42, 24, 90)
    for x in (-13.0, 13.0):
        put(glow, moved(mf.box(1.2, 0.7, 13.0), 0, 0, 0), s, x, 20.5 + 7 * tk.smoothstep(620, 650, s), "#fff4c8", level=False)
for s in (258, 292, 326):
    t.lamp(t.off(s, 0, 8), "#ff8ad0", 0.7, 20, 70)
RAIL, UPV = 21.0, FLOOR + 5.6


def rail(s):
    """Where the express runs: along the left wall, then over the lane with a jump, along the right wall."""
    k = tk.smoothstep(502.0, 588.0, s); return t.off(s, -RAIL + 2 * RAIL * k, UPV + (0.0 - UPV) * math.sin(math.pi * min(max((s - 502.0) / 86.0, 0), 1)) ** 1.5)


way = [rail(s) for s in np.arange(352, 646, 6.0)]; e0, e1 = way[0], way[-1]; d0, d1 = tk.unit(way[1] - way[0]), tk.unit(way[-1] - way[-2]); low = -96.0
way += [e1 + d1 * 30, e1 + d1 * 60 + V(0, -14, 10), V(e1[0] + 70, low, e1[2] + 34), V(e1[0] + 20, low - 4, e1[2] + 60)] + [V(e1[0] + (e0[0] - 40 - e1[0]) * u, low - 4, e1[2] + 60 + (e0[2] - 60 - e1[2] - 60) * u) for u in np.linspace(0.12, 0.9, 7)] + [e0 - d0 * 62 + V(0, -30, 0), e0 - d0 * 30 + V(0, -4, 0)]
way = np.array(way); wl = float(np.linalg.norm(np.roll(way, -1, 0) - way, axis=1).sum()); VT = 30.0; print("express loop %.0f m, %.1f beats" % (wl, wl / VT))
cars = []
for i in range(5):
    off = -(31.0 + 37.5 * (i - 1)) if i else 0.0                             # metres behind the engine
    ph = off / VT; L_ = 24.0 if i == 0 else 36.0; hull_ = [tk.box((0, 0, 0), (5.3, 5.3, L_ / 2))]
    if i == 0:
        cars.append(t.part(live(place(kit.loco(), 0, 0, 0, 180)), "path", path=way, d1=VT, phase=ph, shapes=hull_))
    else:
        for q in (0, 1):
            a, b = kit.coach(q); cars.append(t.part(live(a + b), "path", path=way, d1=VT, phase=ph, period=2, window=((q + i) % 2, (q + i) % 2 + 1), shapes=hull_))
t.hazard("NIGHT EXPRESS", 545.0, cars, sound="hz_train_horn", reach=26, cue="hz_train_horn")
for x in (-1, 1):                                                            # its rails, on trestles where they cross the lane's floor
    R_l = np.array([rail(s) + t.right(s) * x * 3.4 - V(0, 5.9, 0) for s in np.arange(352, 646, 7.0)]); keep = (np.arange(352, 646, 7.0) < 506) | (np.arange(352, 646, 7.0) > 584)
    for a, b in ((0, int(keep.argmin())), (len(keep) - int(keep[::-1].argmin()), len(keep))):
        add(flat, path_bar(R_l[a:b], 0.45, 4), CREAM, refine=False)
for s, sd in ((352.0, -1), (644.0, 1)):                                       # the holes it comes from and goes to
    p = rail(s); f = t.fwd(s); yaw = math.degrees(math.atan2(f[0], f[2])); prop([("flat", facing(moved(mf.disc(8.6, 24), 0, 0, -0.4, rx=-90), (0, 0, -1)), INK), ("flat", facing(moved(mf.disc(8.6, 24), 0, 0, 0.4, rx=90), (0, 0, 1)), INK), ("flat", tk.ring_pipe(8.8, 0.9, 26, 5), YELLOW)], *p, yaw=yaw)

# =============================================================================================== the laundromat: its doors are two washing machines as tall as a church
def bigwasher(s, w, i):
    """The front of a machine with a real hole at the line."""
    h = w * 340 / 300; m = pic("washer%d" % i, w, h, 0, h * (0.60 - 0.5), nx=14, ny=16); R = 0.300 * w; m = carve(m, lambda P: np.hypot(P[:, 0], P[:, 1]) < R, 3); put(pics, m, s, 0, 0, 1.0, bake=False, level=False); put(flat, tk.ring_pipe(R * 1.07, R * 0.085, 44, 7), s - 0.6, 0, 0, (ORANGE, VIOLET)[i], level=False); put(glow, octa([(R * 1.07 * math.cos(a), R * 1.07 * math.sin(a), -R * 0.09) for a in np.arange(24) * TAU / 24], 0.55), s - 0.6, 0, 0, "#fff0b0", level=False); return R


DOOR, REND = 652.0, 838.0
bigwasher(DOOR, 60.0, 0); bigwasher(REND, 64.0, 1); endwall(egg_(650.0) * 1.02, 19.0, DOOR + 0.4, "#1a9fb8", -1)
nave = np.array([(-34, -21.6), (34, -21.6), (34, 22), (31, 32), (25, 41), (16, 49), (6, 54.5), (0, 56), (-6, 54.5), (-16, 49), (-25, 41), (-31, 32), (-34, 22)], float)
for k, (a, b) in enumerate(((653, 700), (700, 746), (746, 792), (792, 837))):
    add(tiles, t.loft(a, b, nave, step=11.6, inside=True, crease=50), ("#8a4af0", "#e0409a")[k % 2])
endwall(nave * 1.01, 20.0, REND + 0.3, "#8a4af0", -1)
fo = lambda s: np.array([(x, -20.7 + 1.9 * math.sin(s / 7.0 + x * 0.22) + 1.3 * math.sin(s / 4.1 - x * 0.31)) for x in np.linspace(-34, 34, 13)])      # noqa: E731
add(foam, t.loft(653, 837, fo, step=5.0, closed=False), "#f4ecff")
for s in np.arange(653, 838, 23.0):                                          # ribs of the vault, in neon
    put(flat, path_bar(np.c_[nave[1:] * 0.985, np.zeros(12)], 1.0, 5), s, 0, 0, VIOLET, level=False, refine=False); put(glow, path_bar(np.c_[nave[1:] * 0.955, np.zeros(12)], 0.34, 4), s, 0, 0, (CYAN, MAGENTA)[int(round((s - 653) / 23)) % 2], level=False)
drums = []; yaws = {-1: -90.0, 1: 90.0}
for sg in (-1, 1):
    for k in range(9):
        for r_ in range(2):
            i = (k + r_ + (sg > 0)) % 2; R, dr, cy, _ = kit.washer(18.4, i, 3.0); s = 664.0 + 20.3 * k; f0 = beside(R, s, sg * 31.0, -21.6 + 21.6 * r_, yaws[sg], rel=True); still(f0); drums.append((dr, s, sg, -21.6 + 21.6 * r_ + cy, i))
for q in range(8):                                                           # every drum of the hall turns an eighth on every half beat
    rows = []
    for dr, s, sg, y, i in drums:
        rows += beside([(a, moved(m, rz=45.0 * q * (1 if i else -1)), c) for a, m, c in dr], s, sg * 30.85, y, yaws[sg], rel=True)
    t.mover(group(rows, "hold", window=(q * 0.5, q * 0.5 + 0.5), period=4))
g_ = np.random.default_rng(8)
for q in range(4):                                                           # bubbles, soft: you fly through them
    rows = []
    for i in range(16):
        s = g_.uniform(660, 832); a = g_.uniform(0, TAU); r_ = g_.uniform(10, 27); p = t.off(s, r_ * math.cos(a), 6 + r_ * math.sin(a)); w = g_.uniform(2.2, 6.0); rows += [("pics", moved(pic("bubble", w, w), *p, ry=look_at_line(p, s - 40)), 1.0)]
    t.mover(group(rows, "pump", phase=q, period=4, d0=-2.0, d1=3.0))
for s in np.arange(664, 836, 28.0):
    t.lamp(t.off(s, 0, 30), "#e8f0ff", 0.50, 30, 110); t.lamp(t.off(s, 0, -6), "#ff9ad8", 0.28, 20, 60)
# two doors that swing over the lane, one after the other
WD = 712.0; rows = []
for sg in (-1, 1):
    m = [("flat", tk.ring_pipe(10.6, 1.5, 28, 6), (ORANGE, VIOLET)[sg > 0]), ("flat", tk.ring_pipe(8.6, 0.7, 26, 5), INK), ("neon", two("suds%d" % (sg > 0), 17.0, 17.0, 0, 0, 0.5), 1.0), ("flat", cbox(5, 2.4, 2.4, 0.4).move(-sg * 11.6, 0, 0), INK)]
    rows.append(t.part(live([(a, b.copy().move(-sg * 15.0, 0, 0), c) for a, b, c in m]), "strike", WD + sg * 9.0, sg * 26.0, sg * 2.0, axis=(0, 1, 0), a0=sg * 86.0, a1=sg * 0.0, period=4, phase=1 + sg, shapes=[tk.box((-sg * 15.0, 0, 0), (9.0, 9.0, 1.0)), tk.box((-sg * 15.0, 0, 0), (12.0, 4.6, 1.2)), tk.box((-sg * 15.0, 0, 0), (4.6, 12.0, 1.2))]))
t.hazard("WASHER DOORS", WD, rows, sound="hz_shutter", reach=22, cue="hz_reel")
for sg in (-1, 1):                                                           # the machines they belong to
    beside_ = beside([("flat", cbox(5, 44, 5, 0.8), INK), ("flat", tk.ring_pipe(1.0, 0.1, 6, 4), INK)], WD + sg * 9.0, sg * 28.5, -18.0 + 22, 0, rel=True); still(beside_)
SC = 806.0; sock = []
for i in range(3):                                                           # spin cycle: three socks tied together
    c = (TOMATO, CYAN, YELLOW)[i]; q = [("flat", kit.pipe_along([(0, 0, 0), (0, 9, 0), (0, 19, 0), (0.8, 23.0, 0), (4.5, 26.0, 0), (9.0, 26.6, 0)], np.array([1.4, 2.5, 2.7, 3.1, 3.0, 1.7]), 10), c), ("flat", tk.ring_pipe(2.75, 0.55, 14, 4).rotate(90, 0, 0).move(0, 11, 0), CREAM), ("flat", tk.ring_pipe(2.85, 0.55, 14, 4).rotate(90, 0, 0).move(0, 15, 0), CREAM)]; sock += place(q, roll=120.0 * i)
sock.append(("flat", mf.sphere(3.0, 12, 8), MAGENTA))
t.hazard("SPIN CYCLE", SC, t.part(live(sock), "spin", SC, 0, 0, axis=(0, 0, 1), a1=30.0, shapes=[tk.capsule((0, 0, 0), (-23.0 * math.sin(TAU * i / 3), 23.0 * math.cos(TAU * i / 3), 0), 2.9) for i in range(3)]), sound="hz_fan", reach=5)
# the hose out: up to the street
for i, a in enumerate(np.arange(839, 966, 9.0)):
    b = min(a + 9.0, 966); add(tiles, t.loft(a, b, tk.circle(19.4, 22), step=4.5, inside=True), (CYAN, "#8ad8ff", VIOLET, "#b0a0ff")[i % 4])
    put(glow, tk.ring_pipe(18.9, 0.4, 28, 3), a + 0.5, 0, 0, (MAGENTA, YELLOW, MINT)[i % 3], level=False)
add(flat, t.loft(905, 966, tk.circle(20.6, 22), step=10.0), MAGENTA, refine=False); put(flat, tk.ring_pipe(20.4, 1.8, 36, 6), 966, 0, 0, YELLOW, level=False, refine=False)
for s in (860, 900, 940):
    t.lamp(t.off(s, 0, 9), "#a0d8ff", 0.7, 18, 70)
# what stands on top of all this in the open: the laundromat itself
y_ = 44.0; still([("brick", mf.concat([panel((256, 345), (486, 345), 0, y_, 12, 3), panel((486, 345), (486, 437), 0, y_, 5, 3), panel((486, 437), (256, 437), 0, y_, 12, 3), panel((256, 437), (256, 345), 0, y_, 5, 3)]), TEAL), ("flat", lid(256, 486, 345, 437, y_, 6, 3), PLUM), ("flat", cbox(234, 2.4, 3).move(371, y_, 344.6), YELLOW)], refine=True)
prop([("neon", two("washer0", 44, 50, 0, 25, 0.8), 1.0)], 340, y_ + 2, 352); prop([("neon", two("washer1", 44, 50, 0, 25, 0.8), 1.0)], 402, y_ + 2, 352)

# =============================================================================================== main street: taxis in line, traffic lights that walk
X1, Z0, Z1 = float(t.at(1070)[0]), 300.0, 96.0; TC = t.off(1164, -80, 0) * [1, 0, 1]      # the axis of the tower
sA, sB = [], []
for sg in (-1, 1):                                                           # sg +1 = east (left of the pilot), -1 = west
    for j, z in enumerate(np.arange(Z0 - 4, Z1 - 70 if sg < 0 else 214, -W_)):
        i = (j * 3 + (sg > 0) * 5 + 2) % 10; h = (58, 70, 49, 64, 82, 53, 66, 46)[(j * 3 + (sg > 0) * 2) % 8]; fc = {1: 2, 5: 0}.get(j) if sg < 0 else {2: 1}.get(j); R, A, B = kit.house(W_ - 0.6, h, 24.0, i, 200 + 40 * (sg > 0) + j, fc, "hat" if fc is not None else ("crowd", "neon", "tank")[(j + (sg > 0)) % 3])
        for dst, src in ((None, R), (sA, A), (sB, B)):
            q = place(src, X1 + sg * 35.0, 0, z, 90.0 * sg); still(q, refine=False) if dst is None else dst.extend(q)
crowd(sA, sB, 984, 1160, -31.0, 0.2, 5.4); crowd(sA, sB, 984, 1096, 31.0, 0.2, 5.4)
flip(sA, sB)
hop = [[], []]
for j, z in enumerate(np.arange(318, 60, -13.0)):
    for k_, x in enumerate((-12.5, 0.0, 12.5)):
        if k_ == 1:
            hop[j % 2] += place(kit.taxi(j, k=1.15, roof=j % 2 == 0), X1 + (1.6 if j % 2 else -1.6), 0, z, 0.0)
        elif j % 2 == 0:
            hop[(j // 2) % 2] += place(kit.hydrant(j // 2 + k_, 1.35), X1 + x * 1.45, 0, z, 0.0)
for i, q in enumerate(hop):
    t.mover(group(q, "pump", phase=2 * i + 1, period=4, d0=0.0, d1=2.6))
for z in np.arange(296, 90, -40.0):
    t.lamp((X1, 24, z), "#ffb070", 0.62, 26, 120); t.lamp((X1 - 20, 8, z - 20), "#ff5aa0", 0.45, 16, 70); t.lamp((X1 + 20, 8, z - 20), "#5ad0ff", 0.45, 16, 70)


def walker(s, phase, on):
    """A traffic light on legs as long as a street is wide. It stands over the lane and shifts from foot to foot."""
    y = float(t.at(s)[1]); HIP = 25.0; Ln = HIP + y - 5.6; legs = []; c1, c2 = ((TOMATO, CREAM), (CYAN, CREAM))[on % 2]
    for sg in (-1, 1):
        rows = kit.striped((0, 0, 0), (0, -Ln * 0.52, 0), 2.3, (c1, c2), 5) + kit.striped((0, -Ln * 0.52, 0), (0, -Ln, 0), 2.0, (c1, c2), 5) + [("flat", mf.sphere(3.2, 10, 6).move(0, -Ln * 0.52, 0), c1)] + place(kit.shoe(1.5, (YELLOW, MAGENTA)[on % 2]), 0, -Ln, 0, 0, 0, 0, 1.0)
        legs.append(t.part(live(rows), "swing", s, sg * 13.0, HIP, level=True, axis=(0, 0, 1), a1=27.0, period=4, phase=phase, shapes=[tk.capsule((0, 0, 0), (0, -Ln, 0), 2.7), tk.capsule((0, -Ln - 2.5, -8), (0, -Ln - 2.5, 3), 3.2)]))
    t.hazard("TRAFFIC LIGHTS", s, legs, sound="hz_animatronic", reach=13)
    st, _ = kit.lamp_head(0); body = st + [("flat", cbox(31, 6, 7, 1.0).move(0, 0.4, 0), "#2a2150"), ("flat", cbox(32.4, 1.6, 8).move(0, 0.8, 0), YELLOW), ("flat", mf.cylinder(3.0, 5, 10).move(0, -1, 0), INK)]; body = place([(a, m.copy().move(0, 5.0 if i < len(st) else 0.0, 0), c) for i, (a, m, c) in enumerate(body)])
    hat = place(kit.hatbig(0.62, (MAGENTA, VIOLET)[on % 2], YELLOW), 0, 35.6, 0, roll=6); arms = []
    for sg in (-1, 1):                                                       # arms in the air, gloves
        arms += [("flat", path_bar([(sg * 5.5, 24, 0), (sg * 15, 17 + 3 * sg, 0), (sg * 19, 31 + 3 * sg, 0)], 1.1, 6), INK), ("flat", mf.sphere(3.0, 10, 7).move(sg * 19.4, 33.5 + 3 * sg, 0), CREAM), ("flat", mf.concat([struts([(sg * 19.4, 34 + 3 * sg, 0)], [(sg * 19.4 + a, 39.5 + 3 * sg, 0)], 0.95, 6) for a in (-3.2, 0, 3.2)]), CREAM)]
    kw = dict(s=s, lat=0, vert=HIP, level=True, axis=(0, 0, 1), a1=-7.0, period=4, phase=phase); t.mover(t.part(live(body + hat + arms), "swing", **kw))
    for j in range(3):                                                       # its three lamps wake one after the other
        _, lm = kit.lamp_head(j); lm = [(a, m.copy().move(0, 5.0, 0), c) for a, m, c in lm]
        for h in (0, 1) if j == 0 else (0,):
            w = {0: (h * 3, h * 3 + 1), 1: (1, 2), 2: (2, 3)}[j]; t.mover(t.part(live(lm), "swing", window=w, **kw))


walker(1030, 0.0, 0); walker(1126, 2.0, 1)

# =============================================================================================== the jukebox tower: records and dance floors in turn, the lane winds round it
PITCH, RR, RD = 22.0, 47.0, 40.0; spin_ = [[], []]; cA, cB = [], []; NF = 7
for k in range(NF):
    y = PITCH * k; disc_ = [("vinyl", shell([RD - 1, RR - 0.7, RR, RR, RR - 0.7, RD - 1], [0, 0, 0.8, 5.2, 6.0, 6.0], 0, 360, 48), None), ("glow", moved(tk.ring_pipe(RR + 0.1, 0.45, 48, 4), 0, 3.0, 0, rx=90), (CYAN, MAGENTA, YELLOW)[k % 3])]
    spin_[k % 2] += [(a, m.copy().move(0, y, 0), c) for a, m, c in disc_]; bg = ("#ffcf4a", "#ff7ab8", "#6ae8ff", "#ffa04a", "#c79bff", "#7affc8", "#ffcf4a")[k]; h = PITCH - 6.0
    add(glow, shell([RD, RD], [y + 6.0, y + PITCH], 0, 360, 40).move(*TC), bg); add(flat, struts([(RD * 1.012 * math.sin(a), y + 6, RD * 1.012 * math.cos(a)) for a in np.arange(20) * TAU / 20], [(RD * 1.012 * math.sin(a), y + PITCH, RD * 1.012 * math.cos(a)) for a in np.arange(20) * TAU / 20], 0.55, 4).move(*TC), INK, refine=False)
    n = 4; hh = 12.4
    for q, C in enumerate((cA, cB)):
        for i in range(n):
            u0, v0, u1, v1 = art.cell("crowd%d" % ((q + k) % 2)); m = shell([RD + 0.9, RD + 0.9], [y + 6.0, y + 6.0 + hh], 360.0 / n * i + 23 * k, 360.0 / n * (i + 1) + 23 * k, 10); uv = m.UV.astype(float); uu = (uv[:, 0] - uv[:, 0].min()) / np.ptp(uv[:, 0]); vv = (uv[:, 1] - uv[:, 1].min()) / np.ptp(uv[:, 1]); m.UV = np.float32(np.stack([u0 + (u1 - u0) * uu, v0 + (v1 - v0) * vv], 1)); C.append(("pics", m.move(*TC), 1.0))
for i, rows in enumerate(spin_):
    t.mover(t.part(live(rows), "spin", pivot=TC, world=True, axis=(0, 1, 0), a1=(9.0, -9.0)[i]))
flip(cA, cB, centre=TC)
TOP = PITCH * NF; lab = [("vinyl", shell([RR + 8, RR + 8.6, RR + 8.6, RR + 8, 19], [0, 0.8, 5.2, 6, 6.05], 0, 360, 56), None), ("pics", moved(pic("label", 40, 40, nx=2, ny=2), 0, 6.2, 0, rx=90), 1.0), ("glow", moved(tk.ring_pipe(RR + 8.8, 0.6, 56, 4), 0, 3.0, 0, rx=90), YELLOW)]
t.mover(t.part(live(lab), "spin", pivot=TC + V(0, TOP, 0), world=True, axis=(0, 1, 0), a1=12.0))
still([(a, m.copy().move(*(TC + V(0, TOP, 0))), c) for a, m, c in [("flat", mf.cylinder(5, 13, 14).move(46, 4, 30), TOMATO), ("flat", kit.pipe_along([(46, 15, 30), (30, 17, 24), (12, 14, 14), (6, 9.5, 8)], 1.5, 8), CREAM), ("flat", cbox(6, 4, 9, 0.6).move(5, 8.6, 7), INK)]])
for a in np.arange(0, 360, 45.0):
    for y in (24, 68, 112):
        t.lamp(TC + V(58 * math.sin(math.radians(a)), y, 58 * math.cos(math.radians(a))), ("#ffb060", "#ff70c0")[int(a / 45) % 2], 0.6, 20, 80)
# window cleaners' lifts
WS = 1292.0; rows = []
for i, lat in enumerate((-7.0, 7.0)):
    q = kit.lift(14.0, i) + [("neon", kit.strip("crowd%d" % i, 13.0, 9.4, 0, 5.6, 0.16 + 0.3 * i, 0.16 + 0.3 * i + 0.257), 1.0), ("neon", kit.strip("crowd%d" % i, 13.0, 9.4, 0, 5.6, 0.16 + 0.3 * i, 0.16 + 0.3 * i + 0.257, front=1).move(0, 0, 0.3), 1.0)]
    rows.append(t.part(live(q), "pump", WS, lat, -4.0, level=True, d0=-19.0, d1=17.0, period=4, phase=2 * i, shapes=[tk.box((0, 1.4, 0), (7.2, 2.4, 2.6)), tk.box((0, 5.0, 0), (6.4, 4.6, 0.8))]))
    for x in (-6.4, 6.4):
        put(flat, struts([(x, -16, 0)], [(x, 60, 0)], 0.16, 3), WS, lat + x, 0, INK, refine=False, soft=True)
t.hazard("WINDOW CLEANERS", WS, rows, sound="hz_hammer", reach=5)
put(flat, struts([(-46, 60, 0), (-46, 60, 0), (-46, 52, 0)], [(24, 60, 0), (24, 60, 0), (6, 60, 0)], 0.9, 5), WS, 0, 0, YELLOW, refine=False)


# the neon hand: forefinger over the lane, thumb under it, they snap
def finger(L_, w, col, neon_):
    """A glove finger along +x from the origin, a tube of light round it."""
    a = np.radians(np.linspace(-90, 90, 9)); o = [(0, -w / 2)] + [(L_ - w / 2 + w / 2 * math.cos(q), w / 2 * math.sin(q)) for q in a] + [(0, w / 2)] + [(-w * 0.35, w * 0.3), (-w * 0.35, -w * 0.3)]; e = 0.7; rim = [(x * 0.965 + 0.4, y * 0.80) for x, y in o]; r = [("flat", plate([(x + (e if x > 0 else -e), y * (1 + 2 * e / w)) for x, y in o], -1.4, depth=2.8), INK), ("flat", facing(plate([(x + (e if x > 0 else -e), y * (1 + 2 * e / w)) for x, y in o], 1.4, front=1), (0, 0, 1)), INK)]
    for f_ in (-1, 1):
        r += [("flat", facing(plate(o, f_ * 1.6, front=f_), (0, 0, f_)), col), ("glow", path_bar([(x, y, f_ * 2.2) for x, y in rim[:-2]], 0.6, 5), neon_)]
    return r


HS = 1408.0; hs = [("flat", facing(kit.prims.extrude_xy([(-13, -14), (4, -15), (10, -9), (11, 4), (7, 14), (-13, 13)], 3.0), None), YELLOW), ("flat", facing(kit.prims.extrude_xy([(-13.8, -15), (4.4, -16), (11, -9.6), (12, 4.4), (7.6, 15), (-13.8, 14)], 2.4), None), INK), ("flat", facing(kit.prims.extrude_xy([(-24, -11), (-13, -13), (-13, 12), (-24, 10)], 5.0), None), CREAM)]
hs += [("glow", path_bar([(-12, 12, z), (6.6, 13, z), (10.2, 3.6, z), (9.2, -8.6, z), (3.6, -14, z), (-12, -13, z)], 0.6, 5), CYAN) for z in (-2.2, 2.2)] + [("glow", path_bar([(-14, -10, z), (-14, 9, z)], 0.6, 5), MAGENTA) for z in (-3.1, 3.1)]
for a, L_ in ((52, 27), (72, 25), (92, 20)):
    hs += [(k_, moved(m, rz=a).move((2.0, -4.5, -10.5)[(a - 52) // 20], 11.5, 0), c) for k_, m, c in finger(L_, 7.0, YELLOW, CYAN)]
propat(hs, HS, -26.0, 0.0, 0.0, rel=True)
rows = [t.part(live(finger(31.0, 7.2, YELLOW, MAGENTA)), "strike", HS, -19.0, 9.0, level=True, axis=(0, 0, 1), a0=26.0, a1=-19.0, period=4, shapes=[tk.capsule((0, 0, 0), (27.4, 0, 0), 3.7)]), t.part(live(finger(27.0, 8.0, YELLOW, MAGENTA)), "strike", HS, -19.0, -11.0, level=True, axis=(0, 0, 1), a0=-24.0, a1=16.0, period=4, shapes=[tk.capsule((0, 0, 0), (23.0, 0, 0), 4.1)])]
t.hazard("FINGER SNAP", HS, rows, sound="hz_shutter", reach=5)

# =============================================================================================== the town: printed blocks everywhere the lane does not go
g_ = np.random.default_rng(17); TINT = ("#ff9ac8", "#d0a8ff", "#ffb890", "#a8b8ff", "#ffa8dc", "#ffd49a", "#9adcff"); roofs = []; zone = lambda x, z, x0, x1, z0, z1, m=0.0: x0 - m < x < x1 + m and z0 - m < z < z1 + m      # noqa: E731
S_ = np.arange(0, L, 4.0); PL = t.at(S_); up_ = np.array([(s < 216 or s > 960) for s in S_]); nb = 0
for bx in np.arange(-86, 1180, 62.0):
    for bz in np.arange(-560, 980, 62.0):
        x, z = bx + g_.uniform(-3, 3), bz + g_.uniform(-3, 3); w, d = g_.uniform(38, 50), g_.uniform(38, 50); half = max(w, d) * 0.62
        if zone(x, z, 250, 492, 340, 442, 28) or zone(x, z, -112, 135, 185, 640, half) or zone(x, z, -64, 64, -300, 190, half) or zone(x, z, X1 - 62, X1 + 62, 20, 330, half) or math.hypot(x - TC[0], z - TC[2]) < 60 + half or x - w / 2 < COAST + 6:
            continue
        r_ = np.hypot(PL[:, 0] - x, PL[:, 2] - z); near = r_ < half + 26; dist = float(r_[up_].min()); h = g_.uniform(46, 118) * (1.0 + 0.35 * min(1.0, max(0.0, (dist - 160) / 400)))
        if (near & up_).any():
            h = min(h, float(PL[near & up_, 1].min()) - 26.0 - g_.uniform(0, 14))
            if h < 10:
                continue
        elif dist < 130:
            h = min(h, float(PL[up_][r_[up_] < 135, 1].mean()) + g_.uniform(-34, 26)); h = max(h, 18.0)
        w, h, d, m = kit.block(w, h, d, int(g_.integers(1e6)), 2 if dist < 200 else 1); col = TINT[int(g_.integers(7))]; n_ = m.N; lit_ = 0.80 + 0.22 * n_[:, 2] - 0.10 * n_[:, 0]; warm = np.where(n_[:, 2:3] > 0.5, [[1.10, 0.86, 0.92]], [[0.90, 0.94, 1.12]]); m.C[:, :3] = np.float32(lit_[:, None] * warm * (1.02 + 0.36 * np.clip(m.P[:, 1:2] / 60.0, 0, 1))); m = m.move(x, 0, z); nv_ = len(m.P) // 4; keep_ = np.concatenate([np.full(nv_, bool((((PL[up_] - m.P[nv_ * f_:nv_ * f_ + nv_].mean(0)) * m.N[nv_ * f_]).sum(1) > 0).any())) for f_ in range(4)]); m = pick(m, keep_); add(city, m, col, refine=False, bake=False); add(flat, lid(x - w / 2, x + w / 2, z - d / 2, z + d / 2, h), "#5a3aa0", refine=False); add(flat, rim_(x, h, z, w, d), (CREAM, YELLOW, ROSE)[nb % 3], refine=False) if dist < 210 else None; nb += 1
        if dist < 150:
            roofs.append((dist, x, h, z, w, d, bool((near & up_).any())))
print("blocks", nb, "roofs near the lane", len(roofs))
rA, rB = [], []
for n, (dist, x, h, z, w, d, under) in enumerate(roofs):                            # a party on every roof
    s = float(S_[np.where(up_, np.hypot(PL[:, 0] - x, PL[:, 2] - z), 1e9).argmin()]); yaw = look_at_line((x, h, z), s - 50); k = (4, 5, 2)[n % 3] if under else n % 6
    if k in (0, 3):
        prop(kit.tank(1.25, (TOMATO, "#e02a4a")[k == 3], hat=k == 0), x + w * 0.22, h, z + d * 0.2, 0, vis=900)
    if k in (0, 2, 4):
        for q, C in enumerate((rA, rB)):
            for f in (0, 90):
                C += place([("pics", pic("crowd%d" % q, w * 0.92, w * 0.92 * 216 / 1160, 0, w * 0.086), 1.0)], x, h + 0.2, z, yaw + (f - 45 if k == 4 else f * 2), k=1.0)[: 1 if k != 4 else 2]
    if k == 1:
        q = int(g_.integers(6)); e = w * 0.62; prop([("neon", two("neon%d" % q, e, e * 200 / 190, 0, 6 + e / 2, 0.8), 1.0), ("flat", struts([(-e * 0.4, 0, 0.4), (e * 0.4, 0, 0.4)], [(-e * 0.4, 8, 0.4), (e * 0.4, 8, 0.4)], 0.5, 4), INK)], x, h, z, yaw)
    if k == 5:                                                               # a pool with a light in it
        prop([("glow", lid(-w * 0.34, w * 0.34, -d * 0.26, d * 0.26, 0.9), "#3ad8ff"), ("flat", mf.concat([cbox(w * 0.76, 1.6, 1.6).move(0, 0.8, sg * d * 0.28) for sg in (-1, 1)] + [cbox(1.6, 1.6, d * 0.58).move(sg * w * 0.36, 0.8, 0) for sg in (-1, 1)]), CREAM), ("pics", moved(kit.strip("crowd0", 14, 4.6, 0, 2.6, 0.1, 0.5), 0, 0.6, 1), 1.0)], x, h, z, yaw)
    if k == 2:                                                               # a pigeon with a gold chain
        for q, C in enumerate((rA, rB)):
            C += place([("pics", two("pigeon%d" % q, 17, 15.2, 0, 7.4), 1.0)], x - w * 0.2, h + 0.6, z - d * 0.3, yaw)
flip(rA, rB)

# =============================================================================================== over the roofs: the ball on the crane, the blimp
BS = 1822.0; PV = 46.0; p = t.off(BS, 50, 0); yb = float(t.at(BS)[1]); f = t.fwd(BS); yaw = math.degrees(math.atan2(f[0], f[2])); H_ = yb + PV + 1.0
prop(kit.crane(H_, 58.0, YELLOW), p[0], 0, p[2], yaw + 90.0)
t.hazard("DISCO BALL", BS, t.part(live([(a, m.copy().move(0, -PV, 0), c) for a, m, c in kit.discoball(8.4)] + [("flat", struts([(0, 0, 0)], [(0, -PV + 8, 0)], 0.45, 5), INK)]), "swing", BS, 0, PV, level=True, axis=(0, 0, 1), a1=30.0, period=8, shapes=[tk.capsule((0, -PV - 0.01, 0), (0, -PV + 0.01, 0), 8.4)]), sound="hz_animatronic", reach=9)
spot = t.off(BS, 0, 0)
for i in range(2):                                                           # light it throws about: spots that go round
    r_ = np.random.default_rng(i); t.mover(t.part([(glow, octa([V(math.sin(a) * math.cos(b), math.sin(b), math.cos(a) * math.cos(b)) * q for a, b, q in zip(r_.uniform(0, TAU, 26), r_.uniform(-0.9, 0.7, 26), r_.uniform(24, 60, 26))], 0.75), (CREAM, CYAN, ROSE)[i])], "spin", pivot=spot + V(0, 0, 0), world=True, axis=(0.1, 1, 0.1), a1=(8.0, -8.0)[i]))
BL = t.off(2030, 50, 10); t.mover(t.part(live(place(kit.blimp(), 0, 0, 0, look_at_line(BL, 1900))), "pump", pivot=BL, world=True, period=4, d0=-3.0, d1=3.0))

# =============================================================================================== KING CONGA's square
KC = kit.Kong(4.2); M0 = KC.clip("dance", 0.0); M1 = KC.clip("drumb", 0.35); TURN = 38.0
Mb = M1.copy(); KC.borrow(Mb, KC.clip("sit", 0.0), "body", ["head"])          # shoulders of the drummer, head up
KC.reach(Mb, "L", (-0.55, -0.43, 0.71), (0.655, -0.26, 0.71), (0.69, -0.18, 0.70)); KC.reach(Mb, "R", (0.20, -0.52, 0.83), (-0.70, -0.06, 0.72), (-0.52, -0.10, 0.85))
palm = {q: KC.own((Mb[KC.ix["ixa" + q]][:3, 3] + Mb[KC.ix["mda" + q]][:3, 3] + Mb[KC.ix["hand" + q]][:3, 3]) / 3) for q in "LR"}; PALM = 52.0; KP = V(-57.0, PALM - (palm["L"][1] + palm["R"][1]) / 2, 445.0)
kw_ = lambda rows, piv=(0, 0, 0): place([(a, m.copy().move(*V(piv)), c) for a, m, c in rows], *KP, yaw=-TURN)      # noqa: E731
KROT = tk.rot_euler(0, -TURN, 0)[:3, :3]; kpt = lambda p: KROT @ V(p) + KP      # noqa: E731
print("KING CONGA stands at", KP.round(1), "palms at", kpt(palm["R"]).round(1), kpt(palm["L"]).round(1))
arms = {q: KC.kids("fore" + q) for q in "LR"}; names = lambda ids: [KC.f.bones[i] for i in ids]      # noqa: E731
head = names(KC.kids("head")); body = [b for b in KC.f.bones if b not in head and b not in names(arms["L"]) and b not in names(arms["R"])]
elbows = [("kong", kit.knit(14.4, 16, 11).move(*KC.own(Mb[KC.ix["fore" + q]][:3, 3])), 1.0) for q in "LR"]
trunk = KC.mesh(Mb, body); elbows += [("flat", kit.lining(trunk, KC.own(Mb[KC.ix["fore" + q]][:3, 3]), 26.0), "#c8482e") for q in "LR"]
t.mover(t.part(live(KC.rows(trunk, 1.0, 3.4) + elbows), "hold", pivot=KP, rot=(0, -TURN, 0), world=True))
rows = []
for q, sx in (("L", -1), ("R", 1)):
    e = Mb[KC.ix["fore" + q]][:3, 3]; h = Mb[KC.ix["hand" + q]][:3, 3]; k = (Mb[KC.ix["ixb" + q]][:3, 3] + Mb[KC.ix["mdb" + q]][:3, 3]) / 2; m = KC.mesh(Mb, names(arms[q]), e); eo, ho, ko = KC.own(e), KC.own(h) - KC.own(e), KC.own(k) - KC.own(e); ax = np.cross(ho, UPR); side = tk.unit(np.cross(ko - ho, UPR)); tipp = ko + tk.unit(ko - ho) * 9.0
    rows.append(t.part(live(KC.rows(m, 1.0, 2.5, 9.0)), "strike", pivot=kpt(eo), rot=(0, -TURN, 0), world=True, axis=ax, a0=(38.0, 44.0)[sx > 0], a1=0.0, period=4, phase=(0.0, 2.0)[sx > 0], shapes=[tk.capsule((0, 0, 0), ho, 6.0), tk.capsule(ho + side * 5.0, tipp + side * 6.0, 5.0), tk.capsule(ho - side * 5.0, tipp - side * 6.0, 5.0)]))
t.hazard("BONGO SOLO", float(t.s("square")) + 72.0, rows, sound="hz_hammer", reach=42, cue="hz_hammer")
nk = Mb[KC.ix["head"]][:3, 3]; no = KC.own(nk); wink = Mb.copy(); sh = KC.clip("idle", 26 / 20.0); KC.borrow(wink, sh, "head", ["lidL", "lowL"]); KC.borrow(wink, KC.clip("spawn", 25 / 20.0), "head", ["jaw", "mouL", "mouR"]); smile = KC.borrow(Mb.copy(), KC.clip("dance", 5 / 20.0), "head", ["jaw", "mouL", "mouR", "browL", "browR"])
nod = dict(pivot=kpt(no), rot=(0, -TURN + 14.0, 0), world=True, axis=(0.55, 0, 1), a1=5.0, period=8); moods = [n for q in ("jaw", "mouL", "mouR", "browL", "browR", "lidL", "lidR", "lowL", "lowR") for n in names(KC.kids(q))]      # he nods to the beat, and he winks
t.mover(t.part(live(KC.rows(KC.mesh(Mb, head, nk, but=moods), 1.0, 2.6)), "swing", **nod))
for Mh, w in ((smile, (0, 5)), (wink, (5, 8))):
    m = KC.mesh(Mh, moods, nk, 0.004); t.mover(t.part(live(KC.rows(m, 0.6, 2.4)), "swing", window=w, **nod))
drum_y = PALM - 5.0
for sg in (-1, 1):                                                           # his bongos: two water towers
    w = kpt(palm["R" if sg < 0 else "L"]); w = V(w[0] + sg * 8.0, 0, w[2] - 5.0); R_ = 18.0; h0 = drum_y - 27.0
    prop([("flat", mf.lathe([(R_ * 0.78, h0), (R_, h0 + 14), (R_ * 0.97, drum_y)], 24), (TOMATO, "#e02a4a")[sg > 0]), ("flat", mf.lathe([(2, h0 - 9), (R_ * 0.78, h0)], 24), ORANGE), ("pics", moved(pic("drumhead", 2.04 * R_, 2.04 * R_, nx=2, ny=2), 0, drum_y + 0.2, 0, rx=90), 1.0), ("flat", moved(tk.ring_pipe(R_ * 1.0, 1.1, 28, 5), 0, drum_y - 0.6, 0, rx=90), YELLOW), ("flat", moved(tk.ring_pipe(R_ * 0.95, 0.9, 28, 5), 0, h0 + 10, 0, rx=90), INK), ("flat", struts([(R_ * 0.72 * math.cos(a), 0, R_ * 0.72 * math.sin(a)) for a in np.arange(6) * TAU / 6 + 0.3] + [(R_ * 0.72 * math.cos(a), 1, R_ * 0.72 * math.sin(a)) for a in np.arange(6) * TAU / 6 + 0.3], [(R_ * 0.68 * math.cos(a), h0 + 1, R_ * 0.68 * math.sin(a)) for a in np.arange(6) * TAU / 6 + 0.3] + [(R_ * 0.70 * math.cos(a), h0 * 0.9, R_ * 0.70 * math.sin(a)) for a in np.arange(6) * TAU / 6 + 0.3 + TAU / 6], [1.1] * 6 + [0.4] * 6, 5), INK), ("glow", octa([(R_ * 1.06 * math.cos(a), drum_y - 0.6, R_ * 1.06 * math.sin(a)) for a in np.arange(18) * TAU / 18], 0.8), "#fff0b0"), ("pics", kit.bent("hydrant%d" % (sg > 0), 19, 20, R_ + 0.6, h0 + 14.0, 8), 1.0)], *w)
prop([("vinyl", shell([64, 64, 60, 1], [0.0, KP[1] - 0.6, KP[1] - 0.2, KP[1] - 0.1], 0, 360, 48), None), ("glow", octa([(64.5 * math.cos(a), KP[1] * 0.55, 64.5 * math.sin(a)) for a in np.arange(56) * TAU / 56], 1.0), "#fff0b0")], KP[0], 0, KP[2])
DC = (MAGENTA, BLUE, ORANGE, VIOLET, TEAL, "#c8246a"); fA, fB = [], []         # the dance floor of the city
for i, x in enumerate(np.arange(COAST + 14, 136, 16.0)):
    for j, z in enumerate(np.arange(216, 640, 16.0)):
        if math.hypot(x - KP[0], z - KP[2]) > 58 and not hole(V(x, 0, z)[None])[0] and not hole(V(x, 0, z - 8)[None])[0]:
            q = lid(x - 7.6, x + 7.6, z - 7.6, z + 7.6, 0.35); k = (i * 2 + j * 3) % 6; fA.append(("glow", q, tk.rgb(DC[k]) * 0.92)); fB.append(("glow", q, tk.rgb(DC[(k + 3 + (i + j) % 2) % 6]) * 0.92))
qA, qB = [], []
for j, z in enumerate((258, 292, 326)):                                       # the dancers on it
    for i, x in enumerate((-92, -56, 56, 92)):
        for q, C in enumerate((qA, qB)):
            C += place([("pics", pic("crowd%d" % ((q + i + j) % 2), 38, 9.6, 0, 4.8, flip=(i + j) % 2 == 0), 1.0)], x + 6 * (j % 2), 0.4, z, 0.0)
for a in np.arange(-150, 160, 24.0):
    for q, C in enumerate((qA, qB)):
        r_ = 78 if abs(a) > 60 else 74; p = KP + V(r_ * math.sin(math.radians(a + 142)), 0, r_ * math.cos(math.radians(a + 142))); C += place([("pics", pic("crowd%d" % q, 34, 9.0, 0, 4.5), 1.0)], p[0], 0.4, p[2], math.degrees(math.atan2(KP[0] - p[0], KP[2] - p[2])))
flip(fA + qA, fB + qB); eA, eB = [], []
for x, z, h, yaw, i in ((120, 290, 82, 90, 0), (121, 344, 104, 90, 5), (122, 398, 76, 90, 8), (122, 452, 96, 90, 1), (122, 506, 66, 90, 6), (122, 560, 88, 90, 9)):      # tall fronts on the east side of the square
    R, A, B = kit.house(52.0, h, 30.0, i, 300 + i, {0: 1, 8: 0}.get(i), {0: "hat", 8: "hat"}.get(i, "crowd"), shop=True); still(place(R, x, 0, z, yaw)); eA += place(A, x, 0, z, yaw); eB += place(B, x, 0, z, yaw)
flip(eA, eB)
for x, y, z, c in ((0, 30, 250, "#ff80c0"), (0, 60, 330, "#ffb060"), (-60, 40, 330, "#ff60b0"), (60, 40, 330, "#60c0ff"), (60, 60, 440, "#ffb060"), (40, 110, 420, "#ffc890"), (-110, 60, 400, "#8080ff")):
    t.lamp((x, y, z), c, 0.75, 44, 190)

# =============================================================================================== the bay behind him: a conga line of ships, a lighthouse that keeps time
for i, a in enumerate((-126, -113, -100, -58, -45, -32, -19)):              # nose to stern in a wide bow, the lighthouse is the gap
    a = math.radians(a); x, z = -60 + 330 * math.sin(a), 520 + 330 * math.cos(a); t.mover(group(place(kit.tug(i, 6.0), x, WATER, z, look_at_line(V(x, 0, z), 2600) + (12 if i % 2 else -12)), "pump", phase=2.0 * (i % 2), period=4, d0=-4.0, d1=11.0))
LH = V(-330, 0, 590); q = kit.striped((0, WATER, 0), (0, 104, 0), 13.0, (TOMATO, CREAM), 7, 18); prop(q + [("flat", mf.lathe([(30, WATER - 2), (26, 4), (15, 8)], 14), PLUM), ("flat", mf.cylinder(17, 3.0, 18).move(0, 104, 0), INK), ("glow", mf.cylinder(9, 13, 14, False).move(0, 107, 0), "#fff0a0"), ("flat", mf.lathe([(14, 120), (11, 126), (0.01, 137)], 16), MAGENTA)], *LH); yaw = look_at_line(LH + V(0, 80, 0), 2560)
prop([("pics", kit.bent("blimp", 24, 18.4, 13.6, 78, 8), 1.0)], *LH, yaw=yaw)
t.mover(t.part([(haze, tk.beam((0, 0, 8), (0, 34, 150), 4.5, 15.0, 12, 0.5), "#fff0a0"), (haze, tk.beam((0, 0, -8), (0, 34, -150), 4.5, 15.0, 12, 0.5), "#ff9ad0")], "spin", pivot=LH + V(0, 113, 0), world=True, axis=(0, 1, 0), a1=22.5))

# =============================================================================================== the bridge: it dances on two long legs, two cranes turn a rope over it
BX = float(t.at(3100)[0]); BA, BB = 2782.0, 3476.0; deck = [([], []) for _ in range(8)]; AX_ = 150.0; hopd = [[], []]
for j, s in enumerate(np.arange(BA, BB, 17.0)):
    p = t.at(s + 8.5); f = t.fwd(s + 8.5); y = p[1] - 21.0; pit = -math.degrees(math.asin(f[1])); c = (MAGENTA, ORANGE, VIOLET, YELLOW)[j % 4]; g0 = deck[j % 8]
    rows = [("flat", cbox(38, 2.4, 16.6), "#3a2a80"), ("glow", lid(-18, 18, -7.9, 7.9, 1.25), tk.rgb(c) * 0.86), ("glow", lid(-1.2, 1.2, -5, 5, 1.32), CREAM)] + [("flat", cbox(1.6, 3.4, 16.8).move(sg * 18.6, 0.8, 0), CREAM) for sg in (-1, 1)] + [("glow", octa([(sg * 18.6, 3.2, z) for sg in (-1, 1) for z in (-5.5, 0.0, 5.5)], 0.9), (CYAN, "#fff0a0")[j % 2])] + [("flat", path_bar([(sg * 18.6, 2, 0), (sg * 20.2, 9, 0), (sg * 18.8, 14, 0)], 0.48, 3), CREAM) for sg in (-1, 1)] + [("glow", octa([(sg * 18.4, 15, 0)], 1.9), (MAGENTA, YELLOW, CYAN)[j % 3]) for sg in (-1, 1)]
    g0[0].extend(place(rows, p[0], y, p[2], 180.0, pit))
    if j % 2 == 0:
        g0[0].extend(place(kit.taxi(j // 2, k=1.1, roof=j % 4 < 2), p[0] + (6 if j % 4 else -6), y + 1.3, p[2], 0.0, -pit))
for i, (rows, _) in enumerate(deck):
    if rows:
        t.mover(group(rows, "swing", centre=(BX, AX_, 150.0), axis=(0, 0, 1), a1=3.0, period=4, phase=i * 0.5))
TOW = (2872.0, 3338.0); tops = []
for n, s in enumerate(TOW):                                                  # the towers: striped stockings, sneakers in the water, a belt, a face, a hat
    p = t.at(s); top = p[1] + 44.0; c = (TOMATO, TEAL)[n]
    for sg in (-1, 1):
        x = p[0] + sg * 28.0; q = kit.striped((x, WATER + 6, p[2]), (x, top, p[2]), 4.4, (c, CREAM), 13, 12); still(q, refine=False); prop(kit.shoe(2.6, (YELLOW, MAGENTA)[n]), x, WATER + 8.0, p[2], 180.0)
    prop([("flat", mf.box(74, 9, 13, 1.4), PLUM), ("flat", mf.box(76, 2.2, 14).move(0, 3.4, 0), YELLOW), ("flat", mf.box(9, 7, 2).move(0, 1, -7.4), CREAM), ("flat", mf.box(9, 7, 2).move(0, 1, 7.4), CREAM), ("flat", mf.box(52, 44, 16, 3.0).move(0, 9, 0), c), ("pics", pic("houseface%d" % (2 - n), 44, 40, 0, 31).move(0, 0, -8.2), 1.0), ("pics", pic("houseface%d" % (2 - n), 44, 40, 0, 31, front=1).move(0, 0, 8.2), 1.0)] + place(kit.hatbig(2.1, (MAGENTA, CYAN)[n], YELLOW), 0, 53, 0, roll=(7, -6)[n]), p[0], top, p[2]); tops.append(V(p[0], top + 34, p[2]))
ends = [V(BX, t.at(BA)[1] - 14, t.at(BA)[2] + 30)] + tops + [V(BX, t.at(BB)[1] - 14, t.at(BB)[2] - 6)]
for a, b, dr in zip(ends[:-1], ends[1:], (6.0, 62.0, 4.0)):
    for sg in (-1, 1):
        q = sag(a + V(sg * 27, 0, 0), b + V(sg * 27, 0, 0), dr, 20); add(flat, path_bar(q, 1.0, 6), MAGENTA, refine=False); add(glow, octa(q[1:-1] - [0, 1.8, 0], 1.1), "#fff0a8")
JS = 3118.0; jy = float(t.at(JS)[1]); JR = 17.5; JH = 46.0; q = np.linspace(-1, 1, 23); rope = np.stack([q * JH, -JR * (1 - np.abs(q) ** 2.4), 0 * q], 1); rows = [("flat", path_bar(rope[i:i + 2], 1.15, 7), (YELLOW, TOMATO)[(i // 2) % 2]) for i in range(22)] + [("flat", struts([(sg * JH, 0, 0)], [(sg * (JH + 7), 0, 0)], 1.8, 8), CREAM) for sg in (-1, 1)]
t.hazard("JUMP ROPE", JS, t.part(live(rows), "spin", JS, 0, 2.0, level=True, axis=(1, 0, 0), a1=90.0, shapes=[tk.capsule(rope[i], rope[i + 1], 1.2) for i in range(2, 20)]), sound="hz_fan", reach=19, cue="hz_reel")
for sg in (-1, 1):                                                           # the harbor cranes that turn it
    p = t.at(JS) + V(-sg * 68.0, 0, 0); a, b, r_ = [], [], []; Hc = jy + 14.0
    for sx in (-1, 1):
        for sz in (-1, 1):
            a.append((sx * 11, WATER - 2, sz * 11)); b.append((sx * 5, Hc - 10, sz * 5)); r_.append(1.3); a.append((sx * 11, WATER + 4, sz * 11)); b.append((-sx * 6.5, (Hc - 10) * 0.6, sz * 7.6)); r_.append(0.6); a.append((sx * 11, WATER + 4, sz * 11)); b.append((sx * 7.6, (Hc - 10) * 0.6, -sz * 6.5)); r_.append(0.6)
    col = (YELLOW, CYAN)[sg > 0]; still(place([("flat", struts(a, b, r_, 5), TOMATO)], p[0], 0, p[2])); yaw = look_at_line((p[0], jy, p[2] + 0.0), JS - 60)
    still(place([("flat", mf.box(20, 18, 18, 1.6), col), ("pics", pic("craneface%d" % (sg > 0), 19, 18, 0, 9).move(0, 0, -9.3), 1.0), ("flat", cbox(23, 2.0, 21).move(0, 18.6, 0), INK), ("flat", mf.cylinder(2.2, 8, 10).move(5, 19, 3), TOMATO)] + place(kit.hatbig(0.8, MAGENTA, YELLOW), -3, 19.4, 0, roll=8), p[0], Hc - 12, p[2], yaw))
    hx = p[0] + sg * 14.0; still([("flat", path_bar([(p[0] + sg * 8, Hc - 6, p[2]), (hx, Hc - 2, p[2]), (hx + sg * 1.5, jy + 2, p[2])], 1.7, 7), INK), ("flat", mf.sphere(3.4, 12, 8).move(hx + sg * 2, jy + 2, p[2]), CREAM)])
US = 3398.0; uy = float(t.at(US)[1]); u_ = np.linspace(0, 1, 15); arc_ = np.stack([-62 + 124 * u_, WATER - 9 + (uy - WATER + 9) * 4 * u_ * (1 - u_), 0 * u_], 1); back = np.stack([np.linspace(58, -58, 9), np.full(9, WATER - 22.0), np.zeros(9)], 1); c = t.at(US) * [1, 0, 1]
way2 = np.concatenate([arc_, back]) * [-1, 1, 1] + c; w2 = float(np.linalg.norm(np.roll(way2, -1, 0) - way2, axis=1).sum()); V2 = w2 / 16.0
t.hazard("LEAPING TUGS", US, [t.part(live(place(kit.tug(i, 1.15), 0, -5, 0, 180)), "path", path=way2, d1=V2, phase=8.0 * i, shapes=[tk.capsule((0, 0, -7), (0, 0, 7), 6.0)]) for i in range(2)], sound="hz_train_horn", reach=8)
for i, (s, lat) in enumerate(((2840, -70), (2950, 74), (3010, -66), (3230, 72), (3280, -64), (3440, -76))):      # more boats, they bob
    p = t.off(s, lat, 0); t.mover(group(place(kit.tug(i, 1.7), p[0], WATER, p[2], look_at_line(p, s - 60)), "pump", phase=i % 4, period=4, d0=0.0, d1=4.0))
for z in np.arange(480, -200, -85.0):
    t.lamp((BX, max(66, t.at(3118)[1]), z), "#ffc8f0", 0.85, 40, 150)

def streaks(C, D, r0, r1, w, drop=0.0):
    """Rays of a firework: a long thin diamond for each direction."""
    m = octa(np.zeros((len(D), 3)), 1.0); q = m.P.reshape(len(D), 6, 3); a = tk.unit(np.cross(D, V(0.3, 1, 0.2))); b = np.cross(D, a); m.P = np.float32((C + D[:, None] * ((r0 + r1) / 2) + q[..., :1] * a[:, None] * w + q[..., 1:2] * b[:, None] * w + q[..., 2:] * D[:, None] * ((r1 - r0) / 2) - V(0, drop, 0)).reshape(-1, 3)); m.N = np.float32((q[..., :1] * a[:, None] + q[..., 1:2] * b[:, None] + q[..., 2:] * D[:, None]).reshape(-1, 3)); return m


# fireworks over the bay, one bar long each: a bud, a flower, falling sparks
for i, (x, y, z, r_, c) in enumerate(((-360, 170, 250, 92, "#ff5ad0"), (-420, 200, -10, 104, "#ffd24a"), (-330, 165, -230, 84, "#4affe0"), (60, 230, 800, 100, "#ffb04a"), (420, 220, -250, 84, "#ff7ad8"))):
    q = np.arange(24) + 0.5; ph_ = np.arccos(1 - 2 * q / 24); th = math.pi * (1 + 5 ** 0.5) * q; D = np.stack([np.cos(th) * np.sin(ph_), np.cos(ph_), np.sin(th) * np.sin(ph_)], 1); C_ = V(x, y, z)
    for k, (a, b, w, fall) in enumerate(((0.10, 0.55, 2.0, 0.0), (0.45, 1.25, 2.6, 0.04), (1.05, 1.40, 2.1, 0.22))):
        rows = [("glow", streaks(C_, D, a * r_, b * r_, w, fall * r_), c)] + ([("glow", octa(C_ + D[::2] * r_ * b * 0.55, 1.5), "#fff6d8")] if k < 2 else []); t.mover(t.part(live(rows), "hold", pivot=(0, 0, 0), world=True, period=8, window=((i * 3 + k) % 8, (i * 3 + k) % 8 + 1), name="fireworks"))

# =============================================================================================== the bend home: the quay, a grandstand of houses, two congas at the line
hA, hB = [], []; HC = V(BX / 2, 0, -190.0)
for i, a in enumerate(np.arange(100, 262, 15.5)):                            # fronts in a half circle, looking inward
    r_ = 128.0; p = HC + V(r_ * math.sin(math.radians(a)), 0, r_ * math.cos(math.radians(a)))
    if p[0] < COAST + 14 or (p[0] > 26 and p[2] > -256):
        continue
    R, A, B = kit.house(33.0, (66, 84, 58, 92, 72)[i % 5], 24.0, (i * 3) % 10, 400 + i, {2: 1, 5: 2}.get(i), {2: "hat", 5: "hat"}.get(i, "crowd")); q = lambda rr: place(rr, p[0], 0, p[2], a)      # noqa: E731,B023
    still(q(R)); hA += q(A); hB += q(B)
crowd(hA, hB, 3560, 3720, -26.0, 0.2, 6.0)
flip(hA, hB)
TG = 3608.0; bar = 29.0; tx_ = np.linspace(0, bar, 8)                         # the toll gate at the end of the bridge: its barrier dances over the short side of the bend, on the long side the road is free
rows = [("flat", path_bar([(tx_[i], 0, 0), (tx_[i + 1], 0, 0)], 1.25, 7), (CREAM, TOMATO)[i % 2]) for i in range(7)] + [("flat", mf.sphere(3.0, 12, 8), YELLOW), ("glow", octa([(x, 1.7, 0) for x in tx_[1:]], 0.7), "#fff0a8")] + [("flat", mf.sphere(2.3, 10, 7).move(bar + 1.4, 0, 0), CREAM), ("flat", mf.concat([struts([(bar + 1.8, 0, 0)], [(bar + 5.0, y, z)], 0.75, 6) for y, z in ((2.2, 0), (0.7, -1.4), (0.7, 1.4), (-1.4, 0))]), CREAM)]
t.hazard("TOLL GATE", TG, t.part(live(rows), "strike", TG, -28.0, 0.0, level=True, axis=(0, 0, 1), a0=64.0, a1=0.0, period=4, shapes=[tk.capsule((0, 0, 0), (bar + 3.0, 0, 0), 2.0)]), sound="hz_hammer", reach=4, cue="hz_reel")
b_ = t.off(TG, -35.0, 0.0); yaw = look_at_line((b_[0], 0, b_[2]), TG - 60)
still(place([("flat", mf.box(13, b_[1] - 6.0, 13, 1.0), MAGENTA), ("flat", mf.box(16, 1.6, 16, 0.4).move(0, b_[1] - 6.0, 0), CREAM), ("flat", mf.box(12, 13, 11, 1.4).move(0, b_[1] - 4.4, 0), CYAN), ("pics", pic("craneface0", 11.4, 11.4, 0, b_[1] + 2.0).move(0, 0, -5.7), 1.0)] + place(kit.hatbig(0.62, YELLOW, TOMATO), 0, b_[1] + 8.6, 0, roll=-9), b_[0], 0, b_[2], yaw))
CD = L - 26.0; dr = [[], []]
for sg in (-1, 1):                                                           # two congas as tall as the houses beside the line, gloves drum on them
    c1, c2 = ((MAGENTA, YELLOW), (CYAN, TOMATO))[sg > 0]; y0 = 0.0; h = 46.0; wedge = []
    prop([("flat", mf.lathe([(6.2, 0), (6.0, 3), (8.6, 16), (10.4, 28), (10.0, 38), (9.2, h)], 20), c1), ("flat", moved(tk.ring_pipe(9.5, 1.0, 24, 5), 0, h - 0.5, 0, rx=90), INK), ("pics", moved(pic("drumhead", 18.6, 18.6), 0, h + 0.1, 0, rx=90), 1.0), ("flat", moved(tk.ring_pipe(10.6, 0.8, 24, 5), 0, 30, 0, rx=90), YELLOW), ("flat", moved(tk.ring_pipe(7.4, 0.8, 24, 5), 0, 9, 0, rx=90), YELLOW), ("pics", kit.bent("hydrant%d" % (sg > 0), 12.5, 13.2, 10.6, 25, 6), 1.0)] + [("flat", struts([(9.6 * math.cos(a), h - 4, 9.6 * math.sin(a))], [(10.7 * math.cos(a), 31, 10.7 * math.sin(a))], 0.4, 4), CREAM) for a in np.arange(8) * TAU / 8], *(t.off(CD, sg * 27.0, 0) * [1, 0, 1]))
    for q in (0, 1):
        gl = [("flat", mf.sphere(3.0, 10, 7).scale(1, 0.6, 1.2), CREAM), ("flat", mf.concat([struts([(x, 0, -2)], [(x * 1.3, -0.2, -6.0)], 0.95, 6) for x in (-2.0, 0, 2.0)]), CREAM), ("flat", mf.cylinder(1.9, 6, 9).move(0, 0.8, 1.4), c2)]; dr[q] += beside(gl, CD + (-3 if q else 3), sg * 27.0 + (3.4 if q else -3.4), h + 2.0, 0.0)
for q in (0, 1):
    t.mover(group(dr[q], "pump", phase=q, period=2, d0=0.0, d1=8.0))

# =============================================================================================== rings: a marquee, eight little congas round it
turn = lambda m, q: m.rotate(0, 0, q)                                          # noqa: E731
dm = [("flat", mf.lathe([(0.9, 0), (1.35, 1.9), (1.25, 3.0)], 8)), ("skin", mf.disc(1.2, 8).move(0, 3.02, 0))]; at8 = np.arange(22.5, 382, 45.0)
t.ring_art([(flat, tk.ring_pipe(16.5, 0.6, 48, 5), INK), (glow, tk.ring_pipe(15.45, 0.55, 48, 5), "#3affd0")] + [(glow, octa([(16.75 * math.cos(a), 16.75 * math.sin(a), z) for a in np.arange(32) * TAU / 32 for z in (-0.75, 0.75)], 0.46), "#fff6d0")] + [(flat, mf.concat([turn(dm[0][1].copy().move(0, 16.9, 0), q) for q in at8[i::2]]), (MAGENTA, YELLOW)[i]) for i in (0, 1)] + [(flat, mf.concat([turn(dm[1][1].copy().move(0, 16.9, 0), q) for q in at8]), CREAM)])
t.gold_art([(flat, tk.ring_pipe(8.0, 0.62, 30, 6), tk.rgb("#e0a020") * 1.35), (glow, tk.ring_pipe(7.35, 0.18, 32, 4), "#ffd23a"), (glow, mf.concat([turn(plate([(0, 9.0), (0.9, 10.4), (0, 12.4), (-0.9, 10.4)], z), q) for q in np.arange(0, 360, 45.0) for z in (0.0,)] + [turn(facing(plate([(0, 9.0), (0.9, 10.4), (0, 12.4), (-0.9, 10.4)], 0.1, front=1), (0, 0, 1)), q) for q in np.arange(0, 360, 45.0)]), "#fff0a0")])
t.radius(0, 200, 19.0); t.radius(201, 400, 15.0); t.radius(401, 651, 15.0); t.radius(652, 838, 16.0); t.radius(839, 978, 14.5); t.radius(979, 1163, 18.0); t.radius(1164, 1560, 17.0); t.radius(1561, 2230, 20.0); t.radius(2231, 2400, 19.0); t.radius(2401, 2700, 18.0); t.radius(2701, 3480, 19.0); t.radius(3481, 3911, 19.0)
t.gates = [0, 98, 196, 290, 384, 478, 584, 674, 762, 862, 957, 1060, 1156, 1310, 1426, 1550, 1650, 1748, 1876, 1970, 2060, 2152, 2244, 2362, 2500, 2598, 2696, 2794, 2892, 2984, 3076, 3170, 3268, 3362, 3456, 3549, 3640, 3730, 3820]

# =============================================================================================== things to take on the way
for s, x, y in ((1230, -18.0, 4.0), (1510, -17.0, 5.0), (1920, 18.0, -14.0), (2452, -22.0, -8.0), (2943, 20.0, 9.0), (3583, -18.0, -4.0)):
    t.gold(s, x, y)
for s in (148, 434, 890, 1700, 2110, 2650, 3670):
    t.pedals(s)
t.warp(L - 178, L + 160 - L); t.warp(1570, 1790); t.warp(2850, 3070); t.warp(3180, 3370)
t.moment(56, "hz_animatronic", "THE WHOLE STREET IS UP"); t.moment(206, "hz_gust", "MIND THE MOUTH"); t.moment(470, "hz_train_horn", "NIGHT EXPRESS"); t.moment(648, "hz_reel", "WASH DAY"); t.moment(980, "hz_animatronic", "TAXIS IN LINE"); t.moment(1186, "hz_fan", "ROUND THE JUKEBOX"); t.moment(1580, "hz_gust", "OVER THE ROOFS"); t.moment(2240, "hz_hammer", "KING CONGA"); t.moment(2780, "hz_gust", "THE BRIDGE DANCES TOO"); t.moment(3480, "hz_train_horn", "HOME TO THE BOULEVARD")


def fit_walls():
    """Pulls the box walls in until none lies behind the art (platforms, lips and ribs stick out into the open)."""
    clr = t._clearance(); a = np.arange(clr.shape[1]) * 2 * math.pi / clr.shape[1]
    for i, s in enumerate(np.arange(0, L, 3.0)):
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


t.wall(L - 186, 176, x0=-25.0, x1=25.0, y0=-28.0)
t.wall(216, 340, r=19.5); t.wall(341, 400, x0=-24.0, x1=24.0, y0=-13.0, y1=22.0); t.wall(401, 650, x0=-26.5, x1=26.5, y0=-13.0, y1=26.0); t.wall(650, 654, r=16.8); t.wall(655, 833, x0=-27.5, x1=27.5, y0=-14.0, y1=34.0); t.wall(834, 842, r=16.8); t.wall(842, 859, r=18.4); t.wall(860, 884, r=17.2); t.wall(885, 966, r=18.4); t.wall(985, 1160, x0=-26.0, x1=26.0, y0=-13.0)


def ledger(top=16):
    """Where the triangles go."""
    n = {}
    for it in t.items:
        q = COUNT.get(id(it), 0); n[q] = n.get(q, 0) + it.mesh.nt
    src = open(__file__).read().split("\n"); print("  still triangles by line: " + "; ".join("%d %s" % (v, src[q - 1].strip()[:46]) for q, v in sorted(n.items(), key=lambda r: -r[1])[:top])); ps = sorted(((sum(m.nt for _, m in p.meshes), WHERE.get(id(p), 0)) for p in t._parts()), reverse=True); by = {}
    for a, q in ps:
        by[q] = by.get(q, 0) + a
    print("  movers %d, triangles %d: %s" % (len(ps), sum(a for a, _ in ps), "; ".join("%d %s" % (v, src[q - 1].strip()[:50]) for q, v in sorted(by.items(), key=lambda r: -r[1])[:14])))


def wall_faults():
    """Where a soft wall lies behind the art: the ray that fails, per stretch."""
    clr = t._clearance(); a = np.arange(clr.shape[1]) * 2 * math.pi / clr.shape[1]; last = -99
    for i, s in enumerate(np.arange(0, L, 3.0)):
        w = t._wall_at(s)
        if w is None or s - last < 24:
            continue
        with np.errstate(divide="ignore"):
            d = np.full(len(a), w["r"]) if w["r"] > 0 else np.minimum(np.where(np.cos(a) > 1e-6, w["x1"] / np.cos(a), np.where(np.cos(a) < -1e-6, w["x0"] / np.cos(a), 1e9)), np.where(np.sin(a) > 1e-6, w["y1"] / np.sin(a), np.where(np.sin(a) < -1e-6, w["y0"] / np.sin(a), 1e9)))
        k = np.where(d < 70, d - clr[i], -9); j = int(k.argmax())
        if k[j] > 2.5:
            last = s; print("    wall fault s %.0f at %.0f deg: wall %.1f, art %.1f" % (s, math.degrees(a[j]), d[j], clr[i][j]))


PRINT_VIEWS = ((250, 38), (85, 38))                                               # yaw, pitch of the map print (tools/map-prints/view.py); what it sees stays


def unseen():
    """Takes out what nobody can ever see: every triangle is looked at from all along the lane (middle and edges of the tube) and from the
    angle of the map print. Occluders are only the still, solid things; a big moving thing also hides parts of itself."""
    t0 = time.time(); solid = [it for it in t.items if not it.soft and it.mat.kind in ("paint", "gloss", "glow")]; T = lambda ms: np.concatenate([m.P[m.I] for m in ms]).astype(np.float32); world = tk.BVH(T([it.mesh for it in solid]))      # noqa: E731
    cams = np.concatenate([[t.off(s, x, y) for x, y in ((0, 0), (14, 4), (-14, 4), (6, 12), (-6, -11))] for s in np.arange(0, L, 9.0)]); rng = np.random.default_rng(3); cams = cams[rng.permutation(len(cams))]
    sky = [-tk.unit(V(math.cos(math.radians(p)) * math.sin(math.radians(y)), -math.sin(math.radians(p)), math.cos(math.radians(p)) * math.cos(math.radians(y)))) for y, p in PRINT_VIEWS]

    def seen(poses, two, own=None, frames=None, mine=None, cams=cams):
        """poses: the triangles (n, 3, 3) at one or more moments; two: which show both sides; own: a tree of the thing itself with the frame of each moment."""
        out = np.zeros(len(two), bool); b = np.array([(1, 1, 1), (2.6, .2, .2), (.2, 2.6, .2), (.2, .2, 2.6)]) / 3.0
        for k, W in enumerate(poses):
            e = np.linalg.norm(W - np.roll(W, 1, 1), axis=2).max(1); C = W.mean(1); N = tk.unit(np.cross(W[:, 1] - W[:, 0], W[:, 2] - W[:, 0])); S = np.einsum("kj,njd->nkd", b, W)
            fine = np.array([(i, j, 7 - i - j) for i in range(8) for j in range(8 - i)]) / 7.0 * 0.97 + 0.01
            for q in list(sky) + list(cams):
                far = len(q) == 3 and np.linalg.norm(q) < 1.01; left = np.flatnonzero(~out)
                if not len(left):
                    break
                d = np.broadcast_to(q, (len(left), 3)) if far else q - C[left]; f = (d * N[left]).sum(1); left = left[(f > -0.05 * e[left]) | two[left]]
                if not far:                                                  # small things far away are smaller than a pixel
                    left = left[np.linalg.norm(q - C[left], axis=1) < np.clip(e[left] * 420.0, 160.0, 1400.0)]
                for grp, Q in ((left[e[left] <= 14.0], None), (left[e[left] > 14.0], fine)):
                    if not len(grp):
                        continue
                    A = S[grp] if Q is None else np.einsum("kj,njd->nkd", Q, W[grp]); d = np.broadcast_to(q, A.shape) * 3000.0 if far else q - A; ln = np.linalg.norm(d, axis=2, keepdims=True); d = d / ln; o = (A + d * 0.12).reshape(-1, 3); D = d.reshape(-1, 3); far_ = np.maximum(ln.reshape(-1) - 0.3, 0.01)
                    hit = world.occluded(o, D, far_)
                    if own is not None:
                        pos, R = frames[k]; free = ~hit; h2 = np.zeros(len(hit), bool); h2[free] = own.occluded((o[free] - pos) @ R + 0.0, D[free] @ R, far_[free]); hit |= h2 & ~np.repeat(mine[grp], A.shape[1])
                    out[grp[(~hit).reshape(A.shape[:2]).any(1)]] = True
        return out

    def weld(m):
        _, at, inv = np.unique(np.round(np.c_[m.P, m.N, m.C[:, :3], m.UV], 3), axis=0, return_index=True, return_inverse=True); inv = inv.reshape(-1); m = m.copy(); m.I = inv[m.I]; m.P, m.N, m.UV, m.C = m.P[at], m.N[at], m.UV[at], m.C[at]; return m

    def trim(m, keep):
        m = m.copy(); m.I = m.I[keep]; u = np.unique(m.I); at = np.zeros(len(m.P), int); at[u] = np.arange(len(u)); m.I = at[m.I]; m.P, m.N, m.UV, m.C = m.P[u], m.N[u], m.UV[u], m.C[u]; return m

    n0 = [sum(len(it.mesh.P) for it in t.items), sum(len(m.P) for p in t.movers for _, m in p.meshes)]; its = [it for it in t.items if it.mat.kind != "beam"]; W = T([it.mesh for it in its]).astype(float); two = np.concatenate([np.full(it.mesh.nt, it.mat.kind == "cut") for it in its]); ok = seen([W], two); at = 0
    for it in its:
        k = ok[at:at + it.mesh.nt]; at += it.mesh.nt
        if not k.all():
            it.mesh = trim(it.mesh, k) if k.any() else None
    t.items[:] = [it for it in t.items if it.mesh is not None]
    for it in t.items:
        it.mesh = weld(it.mesh)
    # moving things: hazards stay whole, and so does whatever travels or spins
    ps = [p for p in t.movers if p.move in ("hold", "swing", "pump") and all(mt.kind != "beam" for mt, _ in p.meshes)]; big = [p for p in ps if any(mt.name == "kong" for mt, _ in p.meshes)]; frames = lambda p: [p.pose(p.period * q - p.phase) for q in (0.0, 0.25)]; tris = lambda p: T([m for _, m in p.meshes]).astype(float)      # noqa: E731
    sides = lambda p, f: np.concatenate([np.full(m.nt, f(mt)) for mt, m in p.meshes]); rest = [p for p in ps if p not in big]; got = {}      # noqa: E731
    X = [np.concatenate([tris(p) @ fr[1].T + fr[0] for p in rest for fr in [frames(p)[k]]]) for k in (0, 1)]; ok = seen(X, np.concatenate([sides(p, lambda mt: mt.kind == "cut") for p in rest]), cams=cams[::2]); at = 0
    for p in rest:
        n = sum(m.nt for _, m in p.meshes); got[id(p)] = ok[at:at + n]; at += n
    for p in big:                                                            # the king hides a good part of himself; his ink line is never tested against his own skin
        fr = frames(p)[:1 if p.move == "hold" else 2]; got[id(p)] = seen([tris(p) @ R.T + pos for pos, R in fr], sides(p, lambda mt: mt.kind == "cut"), tk.BVH(T([m for mt, m in p.meshes if mt.name == "kong"])), fr, sides(p, lambda mt: mt.name == "ink"), cams[::2])
    for p in ps:
        ok, at, rows = got[id(p)], 0, []
        for mt, m in p.meshes:
            k = ok[at:at + m.nt]; at += m.nt
            if k.any():
                rows.append((mt, trim(m, k)))
        p.meshes = rows or p.meshes
    n1 = [sum(len(it.mesh.P) for it in t.items), sum(len(m.P) for p in t.movers for _, m in p.meshes)]; print("  never seen: points of still things %d -> %d, of moving things %d -> %d, %.0f s" % (n0[0], n1[0], n0[1], n1[1], time.time() - t0))


def slim():
    """The two big sheets and the sky, saved smaller: the king's skin at quality 77, flat comic colors in 32 steps, the sky in 256 colors."""
    from PIL import Image
    d = json.load(open(os.path.join(t.out, "map.json"))); src = lambda k: t.mats[k].m.textures()["color"]; out = lambda f: os.path.join(t.out, os.path.basename(f))      # noqa: E731
    f = src("kong"); Image.open(f).convert("RGB").save(out(f), "JPEG", quality=77, subsampling=2, optimize=True)
    for k in ("street", "city", "bay", "brick"):
        f = src(k); Image.open(f).convert("RGB").save(out(f), "JPEG", quality=80, subsampling=0, optimize=True)
    f = src("pics"); a = np.asarray(Image.open(f).convert("RGBA")); q = a.copy(); q[..., :3] = np.clip((a[..., :3].astype(int) + 4) // 8 * 8, 0, 255); q[a[..., 3] == 0] = 0; A = a[..., 3].astype(int); q[..., 3] = np.where(A > 250, 255, np.where(A < 5, 0, np.minimum((A + 8) // 16 * 16, 255))); Image.fromarray(q).save(out(f), "PNG", optimize=True)
    f = [q for q in os.listdir(t.out) if q.startswith("sky-") and q.endswith(".png")][0]; a = Image.open(t.pano if t.pano else out(f)).convert("RGB"); assert a.size == Image.open(out(f)).size; a.quantize(256, method=Image.Quantize.MEDIANCUT, dither=0).convert("RGB").save(out(f), "PNG", optimize=True)
    n = sum(os.path.getsize(os.path.join(t.out, q)) for q in os.listdir(t.out)); print("  folder %.1f MB (%d files)" % (n / 1e6, len(os.listdir(t.out))))


MEDALS = dict(bronze=87.5, silver=78.5, gold=70.0, raceGold=225.0)      # seconds, from the strong pilot of the first engine run (best lap 74.1, race 230.0)


def medals():
    """Measured medal times instead of the kit's guess from the lap length."""
    if MEDALS is None:
        return
    path = os.path.join(t.out, "track.json"); d = json.load(open(path)); m = dict(MEDALS); d["raceGold"] = m.pop("raceGold"); d["medals"] = m; json.dump(d, open(path, "w"), separators=(",", ":"))


def see_hulls(look):
    """The preview paints the back of a one-sided surface magenta; the ink hull is meant to be seen from behind only, so there it lets the ray through."""
    k = [i for i, r in enumerate(look.rows) if r["name"].endswith("ink")]; old = look._surface

    def surface(*a):
        c, mt = old(*a); c[np.isin(mt, k) & (c[:, 0] == 1) & (c[:, 1] == 0) & (c[:, 2] == 1), 3] = -2.0; return c, mt
    look._surface = surface


def snap(job):
    if getattr(t, "_look", None) is None:
        see_hulls(t.look())
    name, eye, at, fov, tm, W, H, ss = job; t.shot(name, eye, at, fov, tm, W, H, ss); return name


def pictures_of(args):
    """--fly: 24 along the line. --wide: 1600 x 900. --at=s:lat:vert:right:up:seconds,...  --eye=name:x:y:z:lookx:looky:lookz[:seconds],...  Three at a time."""
    jobs = []
    for q in [a for a in args if a.startswith("--at=")]:
        for k in q[5:].split(","):
            v = [float(x) for x in k.split(":")]; tm = v[5] if len(v) > 5 else v[0] / 46.0; v += [0.0] * 5; F = t.frame(v[0]); a, b = math.radians(v[3]), math.radians(v[4]); e = t.off(v[0], v[1], v[2] + 0.8); jobs.append(("at-%s" % k.replace(":", "_"), e, e + F @ V(math.sin(a) * math.cos(b), math.sin(b), math.cos(a) * math.cos(b)) * 20, 76.0 if "--wide" not in args else 70.0, tm, *((1600, 900) if "--wide" in args else (1280, 800)), 1 if "--fast" in args else 2))
    for q in [a for a in args if a.startswith("--eye=")]:
        for k in q[6:].split(","):
            v = k.split(":"); w = [float(x) for x in v[1:]]; jobs.append(("eye-" + v[0], w[:3], w[3:6], 60.0, w[6] if len(w) > 6 else 10.0, 1500, 950, 1 if "--fast" in args else 2))
    n = 24
    if "--fly" in args:
        jobs += [("fly-%02d" % k, t.off(L * k / n, 0, 0.9), t.at(L * k / n + 28), 76.0, L * k / n / 46.0, 640, 400, 1 if "--fast" in args else 2) for k in range(n)]
    if not jobs:
        return
    import multiprocessing
    from PIL import Image, ImageDraw
    with multiprocessing.get_context("fork").Pool(3) as pool:
        print("  pictures:", " ".join(pool.imap_unordered(snap, jobs)))
    if "--fly" in args:
        sheet = Image.new("RGB", (2560, 2400))
        for k in range(n):
            im = Image.open(os.path.join(t.shots, "fly-%02d.png" % k)); d = ImageDraw.Draw(im); d.rectangle([0, 0, 92, 15], fill=(0, 0, 0)); d.text((4, 2), "%02d  s %.0f" % (k, L * k / n), fill=(255, 255, 0)); sheet.paste(im, (k % 4 * 640, k // 4 * 400))
        sheet.save(os.path.join(t.shots, "fly-sheet.jpg"), quality=90)


def remember():
    """Which chunk belongs to which part, so that pictures can be made later without building again (--again)."""
    json.dump(dict(parts=[p.chunks for p in t._parts()], gate=t.gate_ids, gold=t.gold_ids, still=t._still, moving=t._moving), open(os.path.join(tk.STAGE, t.slug, "chunks.json"), "w"))


def recall():
    d = json.load(open(os.path.join(tk.STAGE, t.slug, "chunks.json"))); ps = t._parts(); assert len(ps) == len(d["parts"]), "the scene has changed, build first"
    for p, c in zip(ps, d["parts"]):
        p.chunks = c
    t.gate_ids, t.gold_ids, t._still, t._moving = d["gate"], d["gold"], d["still"], d["moving"]


# =============================================================================================== build
for h in t.hazards:                                                          # how far away moving things are drawn
    for p in h["parts"]:
        RANGE[id(p)] = {"BONGO SOLO": 1100.0, "NIGHT EXPRESS": 420.0, "WASHER DOORS": 320.0, "SPIN CYCLE": 320.0, "DISCO BALL": 900.0, "JUMP ROPE": 800.0}.get(h["name"], 650.0)
for p in t.movers:
    P = np.concatenate([m.P for _, m in p.meshes]); size = float(np.linalg.norm(P.max(0) - P.min(0))); RANGE[id(p)] = RANGE.get(id(p)) or float(np.clip(12.0 * size, 260.0, 1200.0))
if __name__ == "__main__":
    if "--again" in sys.argv:
        recall(); pictures_of(sys.argv)
    else:
        fit_walls(); ledger()
        if "--fast" not in sys.argv or "--cull" in sys.argv:
            unseen()
        t.build(60000); medals(); slim(); remember()
        if "--look" not in sys.argv:                                         # --look: pictures only, no rules checked
            t.check(); wall_faults()
        if any(a.startswith(("--at", "--eye", "--fly")) for a in sys.argv):  # in a fresh process: workers must start before the first ray is shot
            import subprocess
            subprocess.run([sys.executable, __file__, "--again"] + [a for a in sys.argv[1:] if not a.startswith("--to")], env=dict(os.environ, OMP_NUM_THREADS="3"), check=True)
    for q in [a for a in sys.argv if a.startswith("--to=")]:                 # --to=<project>: install into another copy of the game (a test copy)
        tk.GAME = q[5:]; tk.TRACKS = os.path.join(tk.GAME, "Assets/StreamingAssets/PlayableR23/Tracks"); t.install()
