"""SCRAPHEAP: a junkyard city at dusk, between towers of stacked cars, run by machines that never clock off. RECORD 2, track 2 (crust punk, 160 BPM).
    ./run.sh build_scrapheap.py --fast --fly | --fly | --install          --shots 330,790 (single pictures from the pilot's eye)
    no lock needed:  --line (the line and its plan)   --count (triangles by line of this file)   --backs (holes, things too near, the check without a bake)
                     --look --shots 330,790 (pictures of the last build; the builder must not have changed since)

World: x east, z north, the yard is flat at y = 0. The sun stands low in the west (azimuth 285): walls on your right are lit in the canyon, and you
fly straight at it when you leave the sorting tower. Cars are 1.8 times life size, so they read at 60 m/s. Pictures are painted in scrapheap_art.py."""
import json
import math
import os
import sys

import numpy as np

import trackkit as tk
from trackkit import V, mf, moved
from mapforge import prims, texgen as tg

import giants
import scrapheap_art as art
from scrapheap_art import BODY, BONE, BX, KINDS, ORANGE, TEAL, WR, YELLOW

t = tk.Track("scrapheap", "SCRAPHEAP", song="scrapheap", bpm=160, tagline="machines that never clock off", far=1200)
rng = np.random.default_rng(1984)

# =============================================================================================== the line
ROAD = 17.0
BA, BR = 45.0, 90.0                                                          # the bulge round the derailed train: the shortcut goes straight through it
pen = t.pen(0, ROAD, 0, heading=0)


def ramp(run, rise, R=70.0):
    """A climb or a drop with round shoulders: an arc, a slope, an arc back to level."""
    lo, hi = 0.02, 0.80; fall = abs(rise); sg = 1 if rise > 0 else -1
    for _ in range(40):
        q = (lo + hi) / 2; lo, hi = (q, hi) if 2 * R * (1 - math.cos(q)) + (run - 2 * R * math.sin(q)) * math.tan(q) < fall else (lo, q)
    a, x = R * math.sin(q), np.linspace(0, run, int(run / 7) + 1); y = np.where(x < a, R - np.sqrt(np.maximum(R * R - x * x, 0)), np.where(x > run - a, fall - R + np.sqrt(np.maximum(R * R - (run - x) ** 2, 0)), R * (1 - math.cos(q)) + (x - a) * math.tan(q))); print("  %s %.0f m at %.0f degrees" % ("up" if sg > 0 else "down", fall, math.degrees(q)))
    for u, v in zip(np.diff(x), np.diff(y)):
        pen.straight(float(u), float(v) * sg)
    return pen


pen.straight(186, 0).mark("gate").straight(136).mark("canyon").arc(105, 36).arc(105, -72).arc(105, 36).mark("canyon_end").straight(104).mark("bulge")
pen.arc(BR, -BA).arc(BR, 2 * BA).arc(BR, -BA).mark("bulge_end").straight(20).arc(85, -90).mark("turn_end").straight(112).mark("crusher").straight(54).mark("conveyor")
ramp(222, 60, 110).mark("tower_top"); pen.straight(30).mark("exit").straight(142, 2).mark("crane").arc(95, -75, 1).mark("edge")
pen.straight(20, 0); ramp(146, -66, 80).mark("low").straight(56, 0).arc(95, -56).mark("alley").straight(150).arc(110, -34).arc(110, 38).mark("rise"); ramp(84, 13).mark("plane").straight(160, 0).mark("nose")
pen.straight(14, 0); ramp(76, -13, 90).mark("river").arc(105, 34).straight(112).mark("river_mid").arc(105, -60).arc(105, 26).mark("river_end").go(0, ROAD, -335, heading=0, r=84, turns="rsl").mark("road").straight(335, ROAD - pen.y)
pen.pts.pop()
t.line(pen)
S, L = t.s, t.length
B0, B1 = S("bulge"), S("bulge_end")
if "--line" in sys.argv:
    t.plan(); sys.exit()

# =============================================================================================== air, sky, materials
SUN = 285.0
SKY = os.path.join(tk.STAGE, t.slug, "sky-%s.png" % art.rev(art.sky))
if not os.path.exists(SKY):
    art.sky(SKY, SUN)
t.sky("#2f6a72", "#d8703a", "#6a3826", light=0.62, floor=(0.045, 0.050, 0.055), panorama=SKY); t.fog("#c25c2a", 0.00085); t.sun(SUN, 13, "#ffb060", 1.15, glow=0.0)
t.racers_light("#8aa4a6", "#c08a60", "#5a3e30", 0.95); t.ground_y = 0.6; t.cell = 420.0; t.exposure = 1.0; t.par = 41.0          # the pace the game expects of record 2


def M(name, gen, **k):
    fn = gen if callable(gen) else None; return t.mat(name, gen, **k, **(dict(rev=art.rev(fn)) if fn else {}))


skins = M("skins", art.skins, tile=art.PM, size=art.SIZE, relief=0.0); lace = M("lace", art.holes, kind="cut", tile=16.0, size=1024, relief=0.0); yard = M("yard", art.yard, tile=56.0, size=1024, relief=0.0); lane = M("lane", art.lane, tile=38.0, size=1024, relief=0.0)
heap = M("heap", art.heap, tile=26.0, size=1024, relief=0.0); tires = M("tires", art.tires, tile=22.0, size=1024, relief=0.0); tin = M("tin", art.sheet_iron, tile=8.0, relief=0.0); flat = M("flat", art.flat_paint, tile=9.0, size=256, relief=0.0)
iron = t.mat("iron", "rusted_metal", tile=6.0, color="#9a948a", rust="#8a4420", rust_amount=0.42); glow = t.mat("glow", kind="glow", emit=1.25); haze = t.mat("haze", kind="beam"); melt = M("melt", art.slag, kind="glow", tile=21.0, emit=1.5, relief=0.0)
LINE, HELPERS = {}, ("put_at", "along", "lamp_post", "bank", "mound", "tower", "boom", "chev", "pile_row", "stack_at", "bales_at", "boxes_at", "machine", "road", "spill", "rings_of", "worm", "done")


def add(mat, mesh, tint=None, **k):
    n = len(t.items); t.add(mat, mesh, tint=tint, **k); f = sys._getframe(1)
    while f.f_code.co_name in HELPERS:
        f = f.f_back
    for it in t.items[n:]:
        LINE[id(it)] = f.f_lineno


# =============================================================================================== props
def cbox(w, h, d, bevel=0.0):
    return mf.box(w, h, d, bevel).move(0, -h / 2, 0)


def open_box(m):
    """A box without its bottom."""
    n = m.face_normals(); m.I = m.I[n[:, 1] > -0.9]; return m


def facing(m, d):
    """Turns every triangle toward direction d."""
    g = m.P[m.I]; n = np.cross(g[:, 1] - g[:, 0], g[:, 2] - g[:, 0]); bad = n @ np.asarray(d, float) < 0; m.I[bad] = m.I[bad][:, ::-1]; m.recompute_normals(); return m


def octa(points, r):
    """Many bulbs as one mesh: eight triangles each."""
    P = np.asarray(points, float).reshape(-1, 3); q = np.array([(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)], float); f = np.array([(0, 2, 4), (4, 2, 1), (1, 2, 5), (5, 2, 0), (4, 3, 0), (1, 3, 4), (5, 3, 1), (0, 3, 5)])
    X = (P[:, None] + q[None] * (np.broadcast_to(np.asarray(r, float).reshape(-1, 1, 1), (len(P), 1, 1)))).reshape(-1, 3); m = mf.Mesh(X, (f[None] + 6 * np.arange(len(P))[:, None, None]).reshape(-1, 3), np.tile(q, (len(P), 1)), np.zeros((len(X), 2)))
    g = m.P[m.I]; n = np.cross(g[:, 1] - g[:, 0], g[:, 2] - g[:, 0]); bad = (n * (g.mean(1) - np.repeat(P, 8, 0))).sum(1) < 0; m.I[bad] = m.I[bad][:, ::-1]
    return m


def plate(poly, z=0.0, holes=(), front=-1):
    """A flat cut-out in the xy plane that faces the pilot (-z)."""
    pts, tri = prims.triangulate([tuple(map(float, q)) for q in poly], [[tuple(map(float, q)) for q in h] for h in holes]); pts = np.asarray(pts, float)
    m = facing(mf.Mesh(np.c_[pts, np.full(len(pts), z)], tri, np.tile([0, 0, float(front)], (len(pts), 1)), pts.copy()), (0, 0, front)); m.UV = np.float32(m.P[:, :2]); return m


def sheet(name, a, b, c, d, u0=0.0, u1=1.0, v0=0.0, v1=1.0):
    """A picture from the skins sheet on the quad a (bottom left), b (bottom right), c (top right), d (top left), as you look at it."""
    x0, y0, x1, y1 = art.cell(name); U = [(x0 + (x1 - x0) * u, y0 + (y1 - y0) * v) for u, v in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))]; P = np.array([a, b, c, d], float); n = -np.cross(P[1] - P[0], P[2] - P[0]); return mf.Mesh(P, [(0, 2, 1), (0, 3, 2)], np.repeat(tk.unit(n)[None], 4, 0), U)


def crate(w, h, d, front, side=None, top="dark", back=None, floor=False):
    """A box standing on y = 0 with pictures on its faces (front looks at -z); a bottom only when it hangs in the air."""
    side, back = side or front, back or front; x, z = w / 2, d / 2
    return mf.concat(([facing(sheet("dark", (-x, 0, -z), (x, 0, -z), (x, 0, z), (-x, 0, z)), (0, -1, 0))] if floor else []) + [sheet(front, (-x, 0, -z), (x, 0, -z), (x, h, -z), (-x, h, -z)), sheet(back, (x, 0, z), (-x, 0, z), (-x, h, z), (x, h, z)), sheet(side, (x, 0, -z), (x, 0, z), (x, h, z), (x, h, -z)), sheet(side, (-x, 0, z), (-x, 0, -z), (-x, h, -z), (-x, h, z)), sheet(top, (-x, h, -z), (x, h, -z), (x, h, z), (-x, h, z))])


K, HALF = 1.8, 0.88                                                          # size of the cars against life; half their width
PAINT = [tk.rgb(c) for c in ("#d8532c", "#e2a62e", "#efe4c8", "#4f9a94", "#86b4c0", "#c4452e", "#d88a4a", "#7f9a5a", "#efe4c8", "#e8c060", "#5a6a78", "#c87a84", "#b8b2a4")]


def car(kind, crush=0.0, seed=0, sides=(1,), treads=False, wheels=True):
    """One car, 8 m long, wheels on y = 0, front at +x; side 1 faces -z, side 2 faces +z. White paint: tint it with `painted`."""
    b = BODY[kind]; low, cab = b["low"], b["cab"]; belt = 0.98; roof = max(p[1] for p in cab); asp = 288.0 / 672.0 * 2 * BX
    hw = lambda x, y: HALF * (1 - 0.25 * np.clip((y - belt) / (roof - belt), 0, 1)) * (1 - 0.07 * np.clip((np.abs(x) - 1.75) / 0.45, 0, 1))  # noqa: E731
    out = []; x0, y0, x1, y1 = art.cell(kind)
    for sd in sides:
        z = -1 if sd == 1 else 1
        for poly in (low, cab):
            pts, tri = prims.triangulate(poly); pts = np.asarray(pts, float); P = np.c_[pts, z * hw(pts[:, 0], pts[:, 1])]; m = mf.Mesh(P, tri, np.tile([0, 0, float(z)], (len(P), 1)), np.stack([x0 + (pts[:, 0] + BX) / (2 * BX) * (x1 - x0), y0 + pts[:, 1] / asp * (y1 - y0)], 1)); out.append(facing(m, (0, 0, z)))
    q = np.array(art.outline(kind)); d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]); d /= d[-1]; w = hw(q[:, 0], q[:, 1]); n = len(q); x0, y0, x1, y1 = art.cell("top" + kind)
    P = np.concatenate([np.c_[q, -w], np.c_[q, w]]); U = np.concatenate([np.c_[x0 + d * (x1 - x0), np.full(n, y0)], np.c_[x0 + d * (x1 - x0), np.full(n, y1)]]); i = np.arange(n - 1); m = mf.Mesh(P, np.concatenate([np.stack([i, i + n, i + 1], 1), np.stack([i + 1, i + n, i + n + 1], 1)]), None, U); g = m.P[m.I]; f = np.cross(g[:, 1] - g[:, 0], g[:, 2] - g[:, 0]); c = g.mean(1) - np.array([0, 0.6, 0]); bad = (f * c).sum(1) < 0; m.I[bad] = m.I[bad][:, ::-1]; m.recompute_normals(); out.append(m)
    dx, dy, _, _ = art.cell("dark"); out.append(facing(mf.Mesh([(x, min(p[1] for p in low) + 0.02, z * float(hw(x, 0.3)) * 0.99) for x, z in ((min(p[0] for p in low), -1), (max(p[0] for p in low), -1), (max(p[0] for p in low), 1), (min(p[0] for p in low), 1))], [(0, 1, 2), (0, 2, 3)], None, np.tile([dx + 1, dy + 1], (4, 1))), (0, -1, 0))); up_ = out[-1].copy(); up_.I = up_.I[:, ::-1].copy(); up_.recompute_normals(); out.append(up_); body = mf.concat(out); body.C[:, 3] = 1.0; rim = []
    if wheels:
        x0, y0, x1, y1 = art.cell("wheel%d" % (seed % 2)); a = (np.arange(8) + 0.5) * math.pi / 4; ring = np.stack([np.cos(a), np.sin(a)], 1)
        for sd in sides:
            z = -1 if sd == 1 else 1
            for wx in b["wheels"]:
                P = np.c_[wx + WR * ring[:, 0], WR + WR * ring[:, 1], np.full(8, z * (HALF + 0.03))]; m = mf.Mesh(P, [(0, k, k + 1) for k in range(1, 7)], np.tile([0, 0, float(z)], (8, 1)), np.stack([(x0 + x1) / 2 + ring[:, 0] * (x1 - x0) * 0.49, (y0 + y1) / 2 + ring[:, 1] * (y1 - y0) * 0.49], 1)); rim.append(facing(m, (0, 0, z)))
                if treads:
                    dx, dy, _, _ = art.cell("dark"); P2 = P.copy(); P2[:, 2] -= z * 0.24; k = np.arange(8); j = (k + 1) % 8; m = mf.Mesh(np.concatenate([P, P2]), np.concatenate([np.stack([k, j, k + 8], 1), np.stack([j, j + 8, k + 8], 1)]), None, np.tile([dx + 1, dy + 1], (16, 1))); g = m.P[m.I]; f = np.cross(g[:, 1] - g[:, 0], g[:, 2] - g[:, 0]); bad = (f * (g.mean(1) - np.array([wx, WR, z * HALF]))).sum(1) < 0; m.I[bad] = m.I[bad][:, ::-1]; m.recompute_normals(); rim.append(m)
        rim = mf.concat(rim); rim.C[:, 3] = 0.5; body = mf.concat([body, rim])       # alpha marks the wheels until the paint is on
    P = body.P.astype(float)
    if crush > 0:                                                            # pressed flat from above: every point moves by a smooth function of its place, so nothing tears
        x, y, z = P.T.copy(); r = np.random.default_rng(seed); a, c, e, f_ = r.uniform(0, 6.3, 4); up = np.clip(y / 1.4, 0, 1); P[:, 1] = y * (1 - crush) + up * crush * (0.30 * np.sin(2.3 * x + a) + 0.18 * np.sin(5.1 * x + 2.0 * z + c)) * 0.75; P[:, 0] = x + crush * 0.22 * np.sin(4 * y + 1.5 * z + e) + crush * 0.10 * np.sin(6 * x + c); P[:, 2] = z * (1 + 0.16 * crush) + crush * 0.16 * np.sin(1.9 * x + f_)
        P[:, 1] = np.maximum(P[:, 1], 0.0)
    body.P = np.float32(P * K); body.recompute_normals(); return body


_cars = {}


def painted(kind, tint, crush=0.0, seed=0, flip=False, **k):
    """A finished car in this color (glass, ink and rust come from the picture)."""
    key = (kind, round(crush, 2), seed, flip, tuple(sorted(k.items())))
    if key not in _cars:
        m = car(kind, crush, seed, **k)
        if flip:                                                             # the same side, driving the other way
            m = m.mirror("x"); m.recompute_normals()
        _cars[key] = m
    m = _cars[key].copy(); wh = m.C[:, 3] < 0.75; m.C[:, 3] = 1.0; m.C[:, :3] = np.where(wh[:, None], 1.0, np.float32(tint)); return m


def pile_picture(size=1024, rev=""):
    """Four columns of stacked cars seen from the side, sixteen layers of 2.3 m, taken from the real models: the far version of every tower."""
    W_, L_ = 9.2, 2.3; r = np.random.default_rng(77); ms = []
    for col in range(4):
        y = 0.0
        while y < 16 * L_ - 0.1:
            two = r.random() < 0.38
            for h in ((1.15, 1.15) if two else (L_,)):
                kind = KINDS[r.integers(4)] if not two else KINDS[r.integers(2)]; m = painted(kind, PAINT[r.integers(len(PAINT))] * r.uniform(0.75, 1.05), 0.52 if two else 0.0, int(r.integers(6)), bool(r.integers(2))); m.P[:, 1] *= h * 1.03 / float(m.P[:, 1].max()); ms.append(m.move(W_ * (col + 0.5) + r.uniform(-0.45, 0.45), y, r.uniform(-0.25, 0.25))); y += h
    m = mf.concat(ms); T = m.P[m.I].astype(np.float32); b = tk.BVH(T); g = (np.arange(size) + 0.5) / size * 4 * W_; X, Y = np.meshgrid(g, g[::-1]); O = np.stack([X.ravel(), Y.ravel(), np.full(size * size, -30.0)], 1); h, tri, bu, bv = b.intersect(O, np.tile([0, 0, 1.0], (len(O), 1)), 80.0); hit = tri >= 0; w = np.stack([1 - bu - bv, bu, bv], 1)[:, :, None]; I = m.I[np.maximum(tri, 0)]
    uv = (m.UV[I] * w).sum(1) / art.PM; vc = (m.C[I] * w).sum(1)[:, :3]; A = art.skins()["albedo"]; n = A.shape[0]; A2 = A.reshape(n // 2, 2, n // 2, 2, 3).mean((1, 3)); n //= 2; c = A2[np.clip(((1 - uv[:, 1]) * n).astype(int), 0, n - 1), np.clip((uv[:, 0] * n).astype(int), 0, n - 1)] * vc; z = -30 + h; c = c * (0.80 + 0.20 * np.clip((-z - 1.0) / 0.8, 0, 1))[:, None]
    H = hit.reshape(size, size); cs = np.cumsum(H, 1) > 0; cr = np.cumsum(H[:, ::-1], 1)[:, ::-1] > 0; col = (np.arange(size) * 4 // size); fill = np.zeros_like(H)
    for k in range(4):                                                       # what shows between two cars of one column is the dark inside of the pile
        q = H[:, col == k]; fill[:, col == k] = (np.cumsum(q, 1) > 0) & (np.cumsum(q[:, ::-1], 1)[:, ::-1] > 0)
    a = np.where(H[..., None], c.reshape(size, size, 3), np.array([0.075, 0.075, 0.085])); return tg.out(np.clip(a, 0, 1), None, 0.9, alpha=(H | fill).astype(float))


import hashlib, inspect  # noqa: E401,E402
piles = t.mat("piles", pile_picture, kind="cut", tile=36.8, size=1024, relief=0.0, rev=art.rev(art.skins) + hashlib.sha1((inspect.getsource(pile_picture) + inspect.getsource(car) + inspect.getsource(painted)).encode()).hexdigest()[:8])


for q in t.mats.values():
    if q.m.unshaded and q.m.gen:                                             # unshaded materials never read roughness or occlusion: leave those maps out (half the memory)
        q.m.textures = lambda f=q.m.textures: {k: v for k, v in f().items() if k != "orm"}


def yaw_of(d):
    return math.degrees(math.atan2(d[0], d[2]))


def put_at(rows, c, yaw=0.0, scale=1.0, **k):
    """Meshes built around their own foot, turned and set down in the world: [(material, mesh, tint)]."""
    for r in rows:
        add(r[0], moved(r[1], *c, ry=yaw, scale=scale), r[2] if len(r) > 2 else None, **k)


def far_from_line(c, need, up=True):
    """True when an upright thing at c stands at least `need` meters beside every bit of the line that passes lower than 45 m (or all of it)."""
    P = t.P if up else t.P[t.P[:, 1] < 45]; return np.min(np.hypot(P[:, 0] - c[0], P[:, 2] - c[2])) >= need


def tower(c, yaw, cols=1, layers=8, deep=4.6, col0=None, tint=1.0, far=False, **k):
    """A far tower: pictures of stacked cars on four sides."""
    w, h, u = cols * 9.2, layers * 2.3, 9.2 * (rng.integers(4) if col0 is None else col0); x, z = w / 2, deep / 2; n = 1 if far else max(1, int(h / 12)); out = []
    for (ax, az), (bx, bz), wd, uo in (((-x, -z), (x, -z), w, u), ((x, z), (-x, z), w, u + 9.2), ((x, -z), (x, z), deep, u + 2.3), ((-x, z), (-x, -z), deep, u + 11.5)):
        Y = np.linspace(0, h, n + 1); P = np.concatenate([np.stack([np.full(n + 1, ax), Y, np.full(n + 1, az)], 1), np.stack([np.full(n + 1, bx), Y, np.full(n + 1, bz)], 1)]); i = np.arange(n); nn = tk.unit(V(az - bz, 0, bx - ax) * 1.0); m = mf.Mesh(P, np.concatenate([np.stack([i, i + 1, i + n + 1], 1), np.stack([i + 1, i + n + 2, i + n + 1], 1)]), None, np.concatenate([np.stack([np.full(n + 1, uo), Y], 1), np.stack([np.full(n + 1, uo + wd), Y], 1)])); mid = V((ax + bx) / 2, 0, (az + bz) / 2); out.append(facing(m, mid))
    add(piles, moved(mf.concat(out), *c, ry=yaw), tint, refine=False, **k); add(flat, moved(facing(mf.Mesh([(-x * 0.9, 0, -z * 0.9), (x * 0.9, 0, -z * 0.9), (x * 0.9, 0, z * 0.9), (-x * 0.9, 0, z * 0.9)], [(0, 1, 2), (0, 2, 3)]), (0, 1, 0)), c[0], c[1] + h - 1.2, c[2], ry=yaw), "#4a4038", refine=False, **k)


def boom(a, b, w, tint="#d8a030", w1=None, mat=None):
    """A lattice boom from a to b: four strips of lattice."""
    a, b = V(a), V(b); L_ = np.linalg.norm(b - a); f = (b - a) / L_; R = tk.look_rotation(f, (0, 1, 0) if abs(f[1]) < 0.95 else (1, 0, 0)); w1 = w if w1 is None else w1; out = []
    for ax, sg in ((0, 1), (0, -1), (1, 1), (1, -1)):
        o = 1 - ax; P = []
        for z, q in ((0, w), (L_, w1)):
            for e in (-1, 1):
                p = [0, 0, z]; p[ax] = sg * q / 2; p[o] = e * q / 2; P.append(a + R @ np.array(p, float))
        u = L_ * 4.0 / max(w, w1); m = mf.Mesh(P, [(0, 1, 3), (0, 3, 2)], None, [(0, 0.05), (0, 3.95), (u, 0.05), (u, 3.95)]); out.append(facing(m, R[:, ax] * sg))
    add(mat or lace, mf.concat(out), tint, refine=False)


def lattice(w, h, L_, tint=None):
    """The same boom as a mesh around the origin, along +z (for things that move)."""
    out = []
    for ax, sg in ((0, 1), (0, -1), (1, 1), (1, -1)):
        o = 1 - ax; P = []
        for z in (0, L_):
            for e in (-1, 1):
                p = [0, 0, z]; p[ax] = sg * (w, h)[ax] / 2; p[o] = e * (w, h)[o] / 2; P.append(p)
        m = mf.Mesh(P, [(0, 1, 3), (0, 3, 2)], None, [(0, 0.05), (0, 3.95), (L_ * 4 / h, 0.05), (L_ * 4 / h, 3.95)]); n = [0, 0, 0]; n[ax] = sg; out.append(facing(m, n))
    return mf.concat(out)


def cable(a, b, r=0.18):
    a, b = V(a), V(b); return mf.beam(a, b, r * 2)


def lamp_post(c, yaw, h=22.0, color="#ffc070", level=1.5, reach=70.0, arm=4.0):
    """A floodlight mast, already lit; the lamps lean toward -z."""
    a = math.radians(yaw); d = V(-math.sin(a), 0, -math.cos(a)); put_at([(iron, open_box(mf.box(0.9, h, 0.9)), "#8a7a6a"), (iron, moved(mf.box(5.6, 1.6, 0.9), 0, h, -0.4, rx=-18), "#5a5048"), (glow, mf.concat([moved(mf.box(1.5, 1.1, 0.2), x, h + 0.2, -1.0, rx=-18) for x in (-1.85, 0, 1.85)]), color)], c, yaw, refine=False); t.lamp(V(c) + V(0, h + 0.5, 0) + d * arm, color, level=level, at=16, reach=reach)


def stack_at(c, z_out, top, seed, low=0.0, sides=(1,), lean=0.0, wheels=True):
    """One column of real cars: side toward -z_out. c = the foot, z_out = direction away from the pilots. Returns the height it reached."""
    r = np.random.default_rng(seed); yaw = yaw_of(z_out); y = low; n = 0
    while y < top:
        press = r.random() < 0.42; kind = KINDS[r.integers(4)]; k = 0.42 + 0.14 * r.random() if press else 0.0; m = painted(kind, PAINT[r.integers(len(PAINT))] * r.uniform(0.78, 1.08), round(k * 12) / 12, int(r.integers(5)), bool(r.integers(2)), sides=sides, wheels=wheels and not press); h = {"saloon": 1.34, "wagon": 1.42, "pickup": 1.40, "van": 1.82}[kind] * K * (1 - k) + (0.25 if press else 0)
        q = moved(m, r.uniform(-0.55, 0.55), 0, r.uniform(-0.35, 0.35), ry=r.uniform(-5, 5), rz=r.uniform(-2.0, 2.0)); add(skins, moved(q, c[0] + lean * y * z_out[0], y, c[2] + lean * y * z_out[2], ry=yaw), refine=False); y += h; n += 1
    x, z0, z1 = 3.35, -0.95, 1.5; dark = sheet("dark", (-x, 0, z0), (x, 0, z0), (x, 1, z0), (-x, 1, z0)); dark.P[:, 1] = np.where(dark.P[:, 1] > 0.5, max(low + 0.4, y - 1.6), low)   # between two cars you look into the dark inside of the pile, not through it
    if abs(lean) < 1e-6:
        add(skins, moved(dark, c[0], 0, c[2], ry=yaw), "#5a4468", refine=False)
    return y


def bales_at(c, z_out, top, seed):
    """A column of cars that went through the press."""
    r = np.random.default_rng(seed); yaw = yaw_of(z_out); y = 0.0
    while y < top:
        h = r.uniform(3.4, 4.2); add(skins, moved(crate(r.uniform(7.2, 8.6), h, 3.8, "bale%d" % r.integers(3), top="bale%d" % r.integers(3)), c[0], y, c[2], ry=yaw + r.uniform(-7, 7)), float(r.uniform(0.85, 1.25)), refine=False); y += h
    return y


def boxes_at(c, z_out, top, seed):
    """A column of old containers."""
    r = np.random.default_rng(seed); yaw = yaw_of(z_out); y = 0.0
    while y < top:
        q = yaw + r.uniform(-4, 4); add(tin, moved(open_box(mf.box(8.5, 4.7, 4.4)), c[0], y, c[2], ry=q), PAINT[r.integers(len(PAINT))] * r.uniform(0.7, 0.95), refine=False); add(iron, moved(facing(mf.concat([mf.Mesh([(x0, y0, -2.34), (x1, y0, -2.34), (x1, y1, -2.34), (x0, y1, -2.34)], [(0, 1, 2), (0, 2, 3)]) for x0, x1, y0, y1 in ((-4.25, -3.9, 0, 4.7), (3.9, 4.25, 0, 4.7), (-4.25, 4.25, 4.3, 4.7))]), (0, 0, -1)), c[0], y, c[2], ry=q), "#6a5a4c", refine=False, vis=260); y += 4.7
    return y


def pile_row(s0, s1, sg, lat, height, seed=0, step=8.9, back=True, need=None, mix=(0.20, 0.17)):
    """A wall of car stacks along the line. sg: +1 right, -1 left. lat, height: numbers or functions of s."""
    lat_ = lat if callable(lat) else lambda s: lat; hg = height if callable(height) else lambda s: height; s, last, k = s0, None, 0
    while s < s1:
        c = t.at(s) + t.right(s) * sg * (lat_(s) + 1.6); c[1] = 0
        if last is not None and np.linalg.norm(c - last) < step:
            s += 0.5; continue
        out = t.right(s) * sg; out[1] = 0; h = hg(s)
        if h > 1 and far_from_line(c, (need or lat_(s)) - 0.6, False):
            q = np.random.default_rng(seed * 77 + k).random(); (bales_at if q < mix[0] else boxes_at if q < sum(mix) else stack_at)(c, out, h, seed * 1000 + k)
            if back:
                b = c + out * 5.2; b[1] = 0
                if far_from_line(b, 18, False):
                    tower(b, yaw_of(out), 1, max(2, int(h / 2.3) + int(rng.integers(-1, 3))), 3.4)
        last = c; k += 1; s += 0.5


def mound(c, rx, rz, h, yaw=0.0, mat=None, tint=1.0, seed=0, n=14, rings=5, **k):
    """A heap: rough cone with a rounded top."""
    r = np.random.default_rng(seed + 9); a = np.arange(n) * 2 * math.pi / n; P, UV = [], []; rs = np.linspace(1, 0, rings + 1)
    for j, q in enumerate(rs):
        b = 1 + (0.16 * np.sin(2 * a + seed) + 0.10 * np.sin(5 * a + seed * 2) + r.uniform(-0.06, 0.06, n)) * (q > 0); y = h * (1 - q ** 1.35) * (1 + r.uniform(-0.05, 0.05, n) * (0 < q < 1)); P.append(np.stack([np.cos(a) * q * rx * b, y, np.sin(a) * q * rz * b], 1))
        sl = (1 - q) * math.hypot((rx + rz) / 2, h); UV.append(np.stack([a / (2 * math.pi) * max(1, round((rx + rz) * math.pi / 26)) * 26, np.full(n, sl)], 1))
    P = np.stack(P); UV = np.stack(UV); P = np.concatenate([P, P[:, :1]], 1); UV = np.concatenate([UV, UV[:, :1] + [max(1, round((rx + rz) * math.pi / 26)) * 26, 0]], 1); m = mf.Mesh(P.reshape(-1, 3), prims._grid_indices(rings, n), None, UV.reshape(-1, 2)); m.recompute_normals(); g = m.P[m.I]; f = np.cross(g[:, 1] - g[:, 0], g[:, 2] - g[:, 0]); bad = f[:, 1] < 0; m.I[bad] = m.I[bad][:, ::-1]; m.recompute_normals(); add(mat or heap, moved(m, *c, ry=yaw), tint, **k)


def bank(s0, s1, sg, lat, width, height, mat=None, tint=1.0, seed=0, step=9.0, soft=False):
    """A long slope of scrap beside the line, foot at `lat`, rising outward."""
    r = np.random.default_rng(seed + 5); n = max(2, int((s1 - s0) / step)); S_ = np.linspace(s0, s1, n + 1); hg = height if callable(height) else lambda s: height; lt = lat if callable(lat) else lambda s: lat; q = [(0.0, 0.0), (0.24, 0.42), (0.52, 0.80), (0.78, 1.0), (1.0, 0.55)]; G, UV = [], []
    for i, s in enumerate(S_):
        end = min(1.0, 3.2 * min(i, n - i) / n + 0.05) if n > 3 else 1.0; o = t.right(s) * sg; o[1] = 0; o = tk.unit(o); c = t.at(s) * [1, 0, 1]; G.append([c + o * (lt(s) + width * a + r.uniform(-0.6, 0.6) * (0 < j)) + V(0, hg(s) * b * end * r.uniform(0.86, 1.14) - 0.3 * (j == 0), 0) for j, (a, b) in enumerate(q)]); d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(np.array(G[-1]), axis=0), axis=1))]); UV.append(np.stack([np.full(len(q), s), d], 1))
    m = mf.Mesh(np.array(G).reshape(-1, 3), prims._grid_indices(n, len(q) - 1), None, np.array(UV).reshape(-1, 2)); g = m.P[m.I]; f = np.cross(g[:, 1] - g[:, 0], g[:, 2] - g[:, 0]); bad = f[:, 1] < 0; m.I[bad] = m.I[bad][:, ::-1]; m.recompute_normals(); add(mat or heap, m, tint, soft=soft)


def chev(s, sg, lat, vert, w=17.0, h=8.5, right=True, post=True):
    """A big arrow board on the outside of a bend, facing the pilots."""
    p = t.off(s, sg * lat, vert); f = t.at(s - 42) + V(0, vert, 0) - p; yaw = yaw_of(-f); m = sheet("chev", (-w / 2, -h / 2, 0), (w / 2, -h / 2, 0), (w / 2, h / 2, 0), (-w / 2, h / 2, 0), *((0, 1) if right else (1, 0))); add(skins, moved(m, *p, ry=yaw), 1.25, refine=False)
    if post:
        add(iron, [moved(open_box(mf.box(0.8, p[1] + h / 2, 0.8)), p[0] + x * math.cos(math.radians(yaw)), 0, p[2] - x * math.sin(math.radians(yaw)), ry=yaw).move(0, 0, 0) for x in (-w * 0.38, w * 0.38)], "#6a5a4c", refine=False)
    t.lamp(p + tk.unit(f) * 9 + V(0, -3, 0), "#ffd890", level=1.1, at=9, reach=30)


def W(P0, R0, P):
    """Points of a local frame (x right, y up, z ahead) in the world."""
    return V(P0) + np.asarray(P, float) @ np.asarray(R0, float).T


UPX = V(0, 1, 0)
SUND = t.sun_dir
C0, CE, TE, CR, CV, TT, EX, KR, ED, LO, AL, RI, PA, PN, RV, RM, RE, RD = (S(q) for q in ("canyon", "canyon_end", "turn_end", "crusher", "conveyor", "tower_top", "exit", "crane", "edge", "low", "alley", "rise", "plane", "nose", "river", "river_mid", "river_end", "road"))
H_BALL, H_LEAN, H_CRUSH, H_HOIST, H_SHRED, H_BUS, H_CLAW, H_SEAT, H_SLAG, H_LADLE, H_STACK = 292.0, CE + 88, CR + 24, CV + 104, TT + 16, EX + 118, AL + 112, PA + 108, RM - 10, RE + 138, RD + 112
t.gates = [70, 134, 196, 352, 440, CE - 16, B0 + 14, B0 + 262, B1 + 80, TE + 22, CV + 6, CV + 140, EX + 17, KR + 26, ED - 19, ED + 86, LO + 58, AL + 8, AL + 152, RI - 46, RI + 24, PA + 5, PN - 13, RV + 4, RM - 112, RM + 42, RE - 18, RE + 40, H_LADLE + 46, RE + 284, RD - 154, RD - 74, RD + 8, H_STACK + 49, L - 89]
t.gates = sorted(set(round(float(g), 1) for g in t.gates))
if "--gates" in sys.argv:
    print("rings", t.gates); print("gaps ", np.round(np.diff(t.gates + [L])).tolist()); sys.exit()
t.radius(0, C0 - 1, 14.0); t.radius(C0, B1 + 60, 13.0); t.radius(H_CRUSH - 112, H_CRUSH + 26, 11.5); t.radius(H_CRUSH + 27, EX + 6, 10.8); t.radius(ED + 40, LO - 1, 12.0); t.radius(LO, RI, 12.0); t.radius(RE + 21, RD - 30, 12.5); t.radius(RI + 1, PN + 4, 10.8); t.radius(PN + 5, RE + 20, 11.0)

# =============================================================================================== the ground
g = 60.0; xs, zs = np.arange(-1560, 960, g), np.arange(-1320, 1740, g); near, wide = [], []
Q = t.P[t.P[:, 1] < 45]
for x in xs:
    for z in zs:
        n = 3 if np.min(np.hypot(Q[:, 0] - x - g / 2, Q[:, 2] - z - g / 2)) < 78 else 1; u, v = np.meshgrid(np.linspace(x, x + g, n + 1), np.linspace(z, z + g, n + 1), indexing="ij"); P = np.stack([u, 0 * u, v], -1).reshape(-1, 3); m = mf.Mesh(P, prims._grid_indices(n, n), np.tile([0, 1.0, 0], (len(P), 1)), P[:, [0, 2]]); (near if n > 1 else wide).append(facing(m, (0, 1, 0)))
near, wide = mf.concat(near), mf.concat(wide)
for m in (near, wide):
    q = m.P.astype(float); k = 0.92 + 0.10 * np.sin(q[:, 0] * 0.021 + 1.3 * np.sin(q[:, 2] * 0.013)) + 0.10 * np.sin(q[:, 2] * 0.027 + 1.1 * np.sin(q[:, 0] * 0.017)); zone = np.sin(q[:, 0] * 0.0075 + 1.7 * np.sin(q[:, 2] * 0.0052 + 0.8)) * np.sin(q[:, 2] * 0.0068 + 1.2 * np.sin(q[:, 0] * 0.0047)); w_ = tk.smoothstep(-0.55, 0.55, zone)[:, None]; m.C[:, :3] *= np.float32((np.array([1.42, 1.02, 0.92]) * (1 - w_) + np.array([1.30, 1.24, 1.22]) * w_) * k[:, None])      # wide fields of warmer and paler dirt
wide.C[:, :3] *= 1.35; add(yard, near); add(yard, wide, refine=False)


def road(s0, s1, half=9.5, tint="#fff2dc"):
    """The machines' road under the line: printed slabs, crawler prints, arrows, teeth along both edges, beacons. It shows the way through every bend."""
    n = max(1, int(math.ceil((s1 - s0) / 11.0))); S_ = np.linspace(s0, s1, n + 1); G = []
    for s in S_:
        c, r = t.at(s), tk.unit(t.right(s) * [1, 0, 1]); G.append([c * [1, 0, 1] + r * x + V(0, 0.55, 0) for x in (-half, 0, half)])
    m = mf.Mesh(np.array(G).reshape(-1, 3), prims._grid_indices(n, 2), np.tile([0, 1.0, 0], (3 * n + 3, 1)), np.array([(u, s - 38.0 * math.floor(s0 / 38.0)) for s in S_ for u in (0, 19.0, 38.0)])); add(lane, facing(m, (0, 1, 0)), tint)
    for s in np.arange(s0 + 4, s1, 34.0):
        for sg in (-1, 1):
            c = t.at(s) + t.right(s) * sg * (half + 1.2); c[1] = 0; add(flat, moved(open_box(mf.box(0.9, 1.6, 0.9)), *c), "#3a3430", refine=False, vis=330); add(glow, octa([c + V(0, 2.0, 0)], 0.62), "#ffb838" if sg < 0 else "#ff6a24", refine=False, vis=560)


OILS = [tk.rgb(c)[:3] for c in ("#120c18", "#5a2a9c", "#d8307e", "#ff8a24", "#ffd640", "#2fd0b4", "#141028")]


def rings_of(c, r, seed, n=14, cols=OILS, yaw=0.0, sq=1.0, y=0.7, **k):
    """A pool of oil: the whole rainbow in rings that wander, black in the middle, one streak of sun."""
    g = np.random.default_rng(seed); q = np.arange(n) * 2 * math.pi / n; p = g.uniform(0, 6.3, 3); f = np.linspace(1.0, 0.16, len(cols)); a = math.radians(yaw); P, I, C = [], [], []
    ring = [np.stack([w * np.cos(q) * (1 + b * (0.17 * np.sin(2 * q + p[0]) + 0.11 * np.sin(3 * q + p[1]))), w * sq * np.sin(q) * (1 + b * (0.17 * np.sin(2 * q + p[0]) + 0.09 * np.sin(4 * q + p[2])))], 1) * r for w, b in zip(f, np.linspace(1, 1.5, len(cols)))]
    for i, col in enumerate(cols):
        o = len(P); P += [tuple(e) for e in ring[i]]; C += [col] * n
        if i + 1 < len(cols):
            P += [tuple(e) for e in ring[i + 1]]; C += [col] * n; I += [v for j in range(n) for v in ((o + j, o + (j + 1) % n, o + n + (j + 1) % n), (o + j, o + n + (j + 1) % n, o + n + j))]
        else:
            I += [(o, o + j, o + j + 1) for j in range(1, n - 1)]
    P = np.array(P); X = np.stack([P[:, 0] * math.cos(a) + P[:, 1] * math.sin(a), np.full(len(P), y), -P[:, 0] * math.sin(a) + P[:, 1] * math.cos(a)], 1) + np.asarray(c, float) * [1, 0, 1]; m = facing(mf.Mesh(X, np.array(I), None, P), (0, 1, 0)); m.C[:, :3] = np.float32(np.array(C) * 0.92); add(glow, m, refine=False, **k)


def spill(s, x, a, b, seed):
    """What a machine lost on the road."""
    c = t.at(s) + tk.unit(t.right(s) * [1, 0, 1]) * x; rings_of(c, b, seed, 12, OILS[::1], yaw_of(t.fwd(s)) + 90, a / b, 0.72, vis=430)


road(RD - 6 - L, C0 + 0.0); road(C0, CR - 6); road(LO - 34, RI + 26)
for k, s in enumerate(list(np.arange(RD + 20, L - 8, 46)) + list(np.arange(16, CR - 30, 46))):
    x = rng.uniform(-6, 6); a, b = rng.uniform(2.4, 4.0), rng.uniform(2.6, 5.4); rng.uniform(size=27); rng.random()
    if k % 3 == 0:
        spill(s, x * 0.8, a, b, k)

# =============================================================================================== the yard road: finish straight, start straight
pile_row(RD - 10, L - 30, 1, 20, lambda s: 9 + 8 * abs(math.sin(s * 0.031)) + 6 * (int(s / 40) % 3 == 0), 1, mix=(0.32, 0.25)); pile_row(14, 158, 1, 19.5, lambda s: 17 + 7 * math.sin(s * 0.06), 2, mix=(0.40, 0.34))
pile_row(RD + 30, L - 40, -1, 24, lambda s: 5 + 5 * (int(s / 34) % 3 != 0) + 9 * (int(s / 34) % 5 == 0), 3, mix=(0.30, 0.25)); pile_row(14, 158, -1, 19.5, lambda s: 10 + 5 * math.sin(s * 0.05 + 2), 4, mix=(0.40, 0.30))
for k, s in enumerate(np.arange(RD + 44, L - 20, 62.0)):
    lamp_post(t.off(s, -19.5, 0) * [1, 0, 1], yaw_of(t.right(s) * -1), 27, level=1.2)
for k, (s, sg) in enumerate(((L - 210, 1), (L - 92, -1), (96, 1))):               # the yard's own posters, on frames
    c = t.off(s, sg * 27, 0) * [1, 0, 1]; yaw = yaw_of(tk.unit(c - t.off(s - 95, 0, 0)) * [1, 0, 1]); put_at([(skins, sheet("post%d" % k, (-9, 12, 0), (9, 12, 0), (9, 36, 0), (-9, 36, 0)), 1.1), (tin, facing(sheet("dark", (-9, 12, 0.2), (9, 12, 0.2), (9, 36, 0.2), (-9, 36, 0.2)), (0, 0, 1)), "#8a7a68"), (iron, mf.concat([open_box(mf.box(0.9, 37, 0.9)).move(x, 0, 1.0) for x in (-7, 7)]), "#6a5a4c")], c, yaw, refine=False); t.lamp(V(c) - V(math.sin(math.radians(yaw)), 0, math.cos(math.radians(yaw))) * 16 + V(0, 20, 0), "#ffe0b0", level=0.9, at=16, reach=44)

# two crane machines guard the way in: cabs with lamp eyes, booms crossed over the road
GT = S("gate") + 6


def machine(c, yaw, tint, boom_to, scale=1.0, hook=10.0, light=True):
    """A crawler crane that looks at you. The boom starts behind the cab and ends at a world point."""
    q = scale; put_at([(tires, mf.concat([open_box(mf.box(4.6, 5.0, 19)).move(x, 0, 1) for x in (-6.4, 6.4)]), "#b0a498"), (iron, open_box(mf.box(9, 3.2, 12)).move(0, 3.6, 1), "#5a4a40"), (skins, crate(15, 14, 13, "cab", "white", "white", floor=True).move(0, 6.4, 0), tint), (tin, open_box(mf.box(13, 8.5, 10)).move(0, 6.4, 11), tint), (iron, moved(mf.cylinder(1.0, 7, 8), -4.5, 14.5, 13), "#4a4038"), (iron, mf.box(16.6, 1.0, 14.4).move(0, 20.4, 0), "#3a3430")], c, yaw, q)
    a = math.radians(yaw); R = tk.look_rotation((math.sin(a), 0, math.cos(a)), UPX); foot = V(c) + R @ (V(0, 20, 6) * q); boom(foot, boom_to, 3.6 * q, tint, 2.6 * q); tail = V(c) + R @ (V(0, 27, 17) * q); add(iron, [cable(tail, V(boom_to)), cable(tail, V(c) + R @ (V(0, 14, 14) * q), 0.4)], "#2a2624", refine=False)
    if hook:
        e = V(boom_to); add(iron, [cable(e, e - V(0, hook, 0)), moved(mf.box(1.8, 2.2, 1.2), *(e - V(0, hook + 2, 0)))], "#2a2624", refine=False)
    if light:
        f = R @ V(0, 0, -1); t.lamp(V(c) + V(0, 14 * q, 0) + f * 15 * q, "#ffb050", level=1.1, at=9, reach=34)
    return R


for sg in (-1, 1):
    c = t.off(GT, sg * 27.5, 0) * [1, 0, 1]; machine(c, sg * 17.0, ("#d8532c", "#e2a62e")[sg > 0], t.off(GT + 4, -sg * 13, 41), 1.18, 0)
    add(glow, octa([t.off(GT + 4, -sg * 13, 42.5)], 1.1), "#ff3a1e", refine=False)

# =============================================================================================== the canyon of stacks
lit = lambda s: 26 + 7 * math.sin(s * 0.043) + 5 * math.sin(s * 0.11)  # noqa: E731
shade = lambda s: 11 + 4 * math.sin(s * 0.05 + 1) + (13 if int(s / 45) % 4 == 1 else 0)  # noqa: E731
pile_row(GT + 34, B0 + 4, 1, 17.0, lit, 5, mix=(0.31, 0.23)); pile_row(GT + 34, B0 - 4, -1, 17.0, shade, 6, mix=(0.31, 0.24))
for s in np.arange(C0 + 10, B0, 58.0):
    lamp_post(t.off(s, -15.2, 0) * [1, 0, 1], yaw_of(-t.right(s)), 20, level=1.3)
for s, sg, r in ((C0 + 62, -1, True), (C0 + 150, 1, False), (C0 + 176, 1, False), (CE - 40, -1, True)):
    chev(s, sg, 20.2, 1.5 if sg < 0 else -1.0, 13, 6.5, r)
for s in np.arange(C0 + 18, CE + 20, 34.0):                                    # wires with rags and lamps across the canyon
    u = np.linspace(-1, 1, 9); q = np.stack([u * 17, 23.6 + 3.4 * u ** 2 + (int(s) % 3), 0 * u], 1); add(iron, [t.put(mf.beam(a, b, 0.16), s) for a, b in zip(q[:-1], q[1:])], "#2a2624", refine=False, vis=300); add(glow, t.put(octa(q[1:-1:2] - [0, 0.7, 0], 0.5), s), ("#ffc040", "#ff6a24")[int(s) % 2], refine=False, vis=420)
t.wall(GT + 30, B0 - 20, x0=-15.4, x1=15.4, y0=-15.5, y1=22.5)

# hazard 1: the wrecking ball hangs from a crane that stands behind the stacks
BL = 25.0; top = t.off(H_BALL, 0, BL); c = t.off(H_BALL + 16, 34, 0) * [1, 0, 1]
boom(c + V(0, 0, 0), c + V(0, 34, 0), 4.6, "#e2a62e"); boom(c + V(0, 34, 0), top + V(0, 1.2, 0), 3.2, "#e2a62e", 2.2); add(skins, moved(crate(8, 8, 8, "cab", "white", "white", floor=True), *(c + V(0, 34, 0)), ry=200), "#e2a62e")


def onball(x, y, r):
    return np.stack([x, y, -np.sqrt(np.maximum(r * r - x * x - y * y, 0.01))], -1)


def smear(xs, lo, hi, r, rows=1):
    """Paint on the front of a ball of radius r, between two curves over the same x."""
    xs, lo, hi = (np.asarray(q, float) for q in (xs, lo, hi)); n = len(xs); P = np.concatenate([onball(xs, lo + (hi - lo) * k / rows, r) for k in range(rows + 1)]); m = mf.Mesh(P, [q for k in range(rows) for i_ in range(n - 1) for a in (k * n + i_,) for q in ((a, a + 1, a + n + 1), (a, a + n + 1, a + n))]); return facing(m, (0, 0, -1))


def angry_ball(r=3.3):
    """The wrecking ball has a face, and it is not pleased to see you: lamps for eyes, a crack over one brow, a bite that is all points."""
    b = mf.sphere(r, 20, 13); b.C[:, :3] *= np.float32(1 - np.clip(0.55 - b.P[:, 1:2] / (2.2 * r), 0, 1) * [[0.55, 0.62, 0.45]]); line = mf.sphere(r + 0.15, 20, 13).flip(); eyes, ink, bite = [], [line], []
    for sx in (-1, 1):
        u = np.linspace(-1, 1, 11); x = sx * 1.22 + u * 0.92; top = 0.62 + 0.42 * sx * u; low = 0.62 - 0.86 * np.sqrt(1 - u ** 2); ink.append(smear(sx * 1.22 + u * 1.10, 0.62 - 1.04 * np.sqrt(1 - u ** 2) - 0.03, np.maximum(0.62 + 0.42 * sx * u * 1.12, 0.58 - 1.04 * np.sqrt(1 - u ** 2)) + 0.16, r + 0.06, 2)); eyes.append(smear(x, low, np.maximum(top, low + 0.01), r + 0.10, 2))
        v = np.linspace(-1, 1, 7); ink.append(smear(sx * 0.98 + v * 0.24, 0.30 - 0.30 * np.sqrt(1 - v ** 2), 0.30 + 0.24 * np.sqrt(1 - v ** 2), r + 0.14)); w = np.linspace(0.12, 2.35, 9); ink.append(smear(sx * w[::sx], (0.30 + 0.48 * w)[::sx], (0.30 + 0.48 * w + 0.52 * (1 - 0.55 * np.abs(w - 1.2) / 1.2))[::sx], r + 0.16))
    x = np.linspace(-2.1, 2.1, 17); mid = -1.25 + 0.16 * x ** 2; gape = 0.72 * np.sqrt(np.maximum(1 - (x / 2.12) ** 2, 0)); ink.append(smear(x, mid - gape, mid + gape, r + 0.06, 2)); red = smear(x[3:-3], (mid - gape * 0.84)[3:-3], (mid - gape * 0.1)[3:-3], r + 0.075)
    for k in range(8):
        a, c = -1.82 + 0.455 * k, -1.82 + 0.455 * (k + 1); m_ = (a + c) / 2; q = lambda z: (-1.25 + 0.16 * z * z, 0.72 * math.sqrt(max(1 - (z / 2.12) ** 2, 0)) * 0.95)  # noqa: E731
        bite.append(facing(mf.Mesh(onball(np.array([a, c, m_]), np.array([sum(q(a)), sum(q(c)), q(m_)[0] + 0.02]), r + 0.12), [(0, 1, 2)]), (0, 0, -1)))
        if k:
            e = a; bite.append(facing(mf.Mesh(onball(np.array([e - 0.22, e + 0.22, e]), np.array([q(e - 0.22)[0] - q(e - 0.22)[1], q(e + 0.22)[0] - q(e + 0.22)[1], q(e)[0] - 0.06]), r + 0.12), [(0, 1, 2)]), (0, 0, -1)))
    zig = np.array([(1.5, 2.75), (1.05, 2.42), (1.35, 2.15), (0.85, 1.72)])
    for a, c in zip(zig[:-1], zig[1:]):
        d = c - a; n = np.array([-d[1], d[0]]) / np.hypot(*d) * 0.07; T = np.array([a - n, a + n, c + n, c - n]); ink.append(facing(mf.Mesh(onball(T[:, 0], T[:, 1], r + 0.07), [(0, 1, 2), (0, 2, 3)]), (0, 0, -1)))
    return [(flat, b, "#8fe0da"), (glow, mf.concat(ink), giants.INK), (glow, mf.concat(eyes), "#ffce2e"), (glow, red, "#a01c1c"), (glow, mf.concat(bite), "#f0dcb4")]


ball = [(q[0], q[1].move(0, -BL, 0), q[2]) for q in angry_ball()] + [(flat, mf.concat([moved(moved(mf.cone(0.8, 1.9, 6), 0, 3.0, 0), 0, 0, 0, rz=q).move(0, -BL, 0) for q in (60, 105, 150, 210, 255, 300)]), "#ffe2b0"), (iron, mf.beam((0, 0, 0), (0, -BL + 3, 0), 0.5), "#5a504a"), (glow, tk.ring_pipe(3.66, 0.13, 28, 4).move(0, -BL, 0), "#ff4a1e")]
t.hazard("WRECKING BALL", H_BALL, t.part(ball, "swing", H_BALL, 0, BL, a1=36, period=8, shapes=[tk.capsule((0, -BL, 0), (0, -BL + 0.2, 0), 3.7), tk.capsule((0, -8, 0), (0, -BL, 0), 0.4)]), sound="hz_reel", reach=4)


def leaner(sg, phase, ahead):
    """A stack that sways across the road like a metronome."""
    r = np.random.default_rng(40 + sg); y, ms = 0.0, []
    while y < 23.5:
        press = r.random() < 0.35; kind = KINDS[r.integers(4)]; k = 0.5 if press else 0.0; m = painted(kind, PAINT[r.integers(len(PAINT))], k, int(r.integers(5)), bool(r.integers(2)), sides=(1, 2)); h = {"saloon": 1.34, "wagon": 1.42, "pickup": 1.40, "van": 1.82}[kind] * K * (1 - k) + (0.25 if press else 0); ms.append(moved(m, r.uniform(-0.4, 0.4), y, 0)); y += h
    return t.part([(skins, mf.concat(ms)), (iron, mf.concat([mf.box(0.5, y + 1.5, 0.4).move(x, 0, z) for x in (-3.4, 3.4) for z in (-1.9, 1.9)]), "#4a4038"), (glow, octa([(x, y + 2.0, 0) for x in (-3.4, 0, 3.4)], 0.65), "#ff4a1e")], "swing", H_LEAN + ahead, sg * 18.4, -float(t.at(H_LEAN)[1]) + 0.6, level=True, rot=(0, 0, sg * 20), a1=27 * sg, phase=phase, period=16, shapes=[tk.box((0, y / 2, 0), (4.1, y / 2, 1.7))])


t.hazard("CREAKERS", H_LEAN, [leaner(1, 0, 0), leaner(-1, 8, 9)], sound="hz_crusher", reach=13)

# =============================================================================================== the mountain with the train in it: round it or through it
PO, PE = t.at(B0), t.at(B1); PL = float(np.linalg.norm(PE - PO)); PD = (PE - PO) / PL; PR = tk.unit(np.cross(UPX, PD)); RP = np.stack([PR, UPX, PD], 1); TW, TH = 10.2, 9.6; lie = (t.P[int(B0):int(B1) + 1] - PO) @ PR; near_side = -1 if lie.mean() < 0 else 1; dev = float(np.max(np.abs(lie)))
PO = PO - PR * near_side * 4.0; lie = lie + near_side * 4.0; lon = (t.P[int(B0):int(B1) + 1] - PO) @ PD                # the wagons lie 4 m aside, so the bend clears both ends of them
put_train = lambda m: m.transform(np.block([[RP, PO[:, None]], [np.zeros((1, 3)), np.ones((1, 1))]]))  # noqa: E731
T0, T1 = 56.0, PL - 56.0; NW = 3; WL = (T1 - T0 - 5.0 * (NW - 1)) / NW; TM = (T0 + T1) / 2
print("  shortcut %.0f m against %.0f m, the bend swings out %.0f m" % (PL, B1 - B0, dev))
prof = np.array([(-TW, -TH + 1.4), (-TW + 1.4, -TH), (TW - 1.4, -TH), (TW, -TH + 1.4), (TW, TH - 1.4), (TW - 1.4, TH), (-TW + 1.4, TH), (-TW, TH - 1.4)])
for k in range(NW):                                                           # wagons on their side: ribs, a torn door in the roof side, wheels in the air
    z0 = T0 + k * (WL + 5.0); z1 = z0 + WL; col = ("#c4452e", "#4f9a94", "#d88a4a", "#b8b2a4")[k]; n = 6; Z = np.linspace(z0, z1, n + 1)
    for scale, fl in ((1.0, False), (0.955, True)):
        G = np.stack([np.c_[prof * scale, np.full(8, z)] for z in Z]); G2 = np.concatenate([G, G[:, :1]], 1); per = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(G2[0], axis=0), axis=1))]); ms = []
        for i in range(n):
            for j in range(8):
                if (j in (5, 6) and i in (1, 2)) or (j == 3 and i == 4 and k % 2 == 0) or (j == 5 and i == 4):
                    continue
                m = mf.Mesh([G2[i, j], G2[i, j + 1], G2[i + 1, j + 1], G2[i + 1, j]], [(0, 1, 2), (0, 2, 3)], None, [(Z[i], per[j]), (Z[i], per[j + 1]), (Z[i + 1], per[j + 1]), (Z[i + 1], per[j])]); mid = (G2[i, j] + G2[i, j + 1]) / 2 * [1, 1, 0]; ms.append(facing(m, mid * (-1 if fl else 1)))
        add(tin, put_train(mf.concat(ms)), tk.rgb(col) * (1.15 if fl else 1.0))
    for z in (z0, z1):                                                       # end frames: this is what you aim at
        m = mf.concat([mf.beam((*a, 0), (*b, 0), 1.3) for a, b in zip(prof, np.roll(prof, -1, 0))]).move(0, 0, z); add(iron, put_train(m), "#b89a78" if k else "#e2a62e", refine=False)
    for z in np.linspace(z0, z1, 5)[1:-1]:
        add(iron, put_train(mf.concat([mf.beam((*(a * 0.94), 0), (*(b * 0.94), 0), 0.6) for a, b in zip(prof, np.roll(prof, -1, 0))]).move(0, 0, z)), "#6a5a50", refine=False)
    if k == 1:
        for z in (z0 + 7, z1 - 7):                                            # bogies stick out toward the bend
            for y in (-5.5, 5.5):
                m = tk.moved(mf.cylinder(3.0, 1.0, 14), near_side * (TW + 0.6), y, z, rz=-90 * near_side); add(iron, put_train(m), "#5a4a40", refine=False)
    t.lamp(PO + PD * (z0 + WL * 0.5) + PR * 0 + V(0, 7.5, 0), "#ffb050", level=1.3, at=9, reach=34); add(glow, put_train(mf.box(3.2, 0.4, 1.0).move(0, 8.7, z0 + WL * 0.5)), "#ffc060", refine=False)
RF = 17 + TH                                                                  # the roof of the wagons
zs_ = np.linspace(T0 - 8, T1 + 8, 21); rr = np.random.default_rng(12)


def hill(rows, uv, tint=1.0):
    """A surface from rows of points, scrap outside, dark from below."""
    G = np.array(rows); m = mf.Mesh(G.reshape(-1, 3), prims._grid_indices(G.shape[0] - 1, G.shape[1] - 1), None, np.array(uv).reshape(-1, 2)); f = np.cross(m.P[m.I][:, 1] - m.P[m.I][:, 0], m.P[m.I][:, 2] - m.P[m.I][:, 0]); bad = f[:, 1] < 0; m.I[bad] = m.I[bad][:, ::-1]; m.recompute_normals(); add(heap, m, tint); q = m.copy().flip(); q.P[:, 1] = np.maximum(q.P[:, 1] - 0.25, 0); add(heap, q, 0.4, refine=False)


for sd in (-1, 1):                                                            # the mountain leans on both flanks of the train and falls away at its ends
    G, UV = [], []
    for i, z in enumerate(zs_):
        e = min(1.0, min(i, 20 - i) / 4.0); room = float(np.interp(z, lon, np.abs(lie))) - 17.0 if sd == near_side else 46.0; wd = max(TW + 3.0, min(room, 58.0)); hi = (RF + 1 + 5 * math.sin(i * 1.1) ** 2) * e ** 0.8 * (float(np.clip((room - TW - 1) / 8, 0, 1)) if sd == near_side else 1.0); q = (wd - TW) / 14          # no thin fin where bend and train are still close
        row = [(TW + 0.35, hi), (TW + 0.35 + (wd - TW) * 0.42, hi * (0.50 + 0.22 * min(1, q))), (TW + 0.35 + (wd - TW) * 0.78, hi * 0.30), (wd + 0.35, 0.0)]
        G.append([PO * [1, 0, 1] + PD * z + PR * sd * x + V(0, max(0.0, y + (rr.uniform(-1.0, 1.0) if 0 < j < 3 and y > 3 else 0)), 0) for j, (x, y) in enumerate(row)]); d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(np.array(G[-1]), axis=0), axis=1))]); UV.append(np.stack([np.full(len(row), z), d], 1))
    hill(G, UV, 1.05)
G, UV = [], []
for i, z in enumerate(zs_[3:-3]):                                             # and what fell on the roof
    e = min(1.0, min(i, 14 - i) / 2.0); hj = (RF + 1 + 5 * math.sin((i + 3) * 1.1) ** 2) * min(1.0, min(i + 3, 17 - i) / 4.0) ** 0.8; row = [(-TW - 0.4, max(hj, RF - 1.2)), (-TW * 0.5, RF + 0.2 + 5.5 * e + rr.uniform(-1, 1) * e), (TW * 0.45, RF + 0.2 + 6.5 * e + rr.uniform(-1, 1) * e), (TW + 0.4, max(hj, RF - 1.2))]; G.append([PO * [1, 0, 1] + PD * z + PR * x + V(0, y, 0) for x, y in row]); UV.append([(z, x + 60) for x, _ in row])
hill(G, UV, 1.0)
for k in range(26):                                                          # cars that slid down its flank
    z = rr.uniform(T0 + 16, T1 - 16); w_ = np.interp(z, lon, np.abs(lie)) - 19; x = rr.uniform(0.45, 0.95); h_ = 27 * (1 - x) ** 0.9
    if w_ < 16:
        continue
    c = PO * [1, 0, 1] + PD * z + PR * near_side * (TW + (w_ - TW) * x) + V(0, h_, 0); add(skins, moved(painted(KINDS[rr.integers(4)], PAINT[rr.integers(len(PAINT))], round(rr.uniform(0, 0.4) * 6) / 6, int(rr.integers(5)), bool(rr.integers(2)), sides=(1, 2)), *c, ry=yaw_of(-PR * near_side) + rr.uniform(-40, 40) + 180, rx=-26, rz=rr.uniform(-12, 12)), refine=False)
hard = []
for h in (24.0, 44.0, 62.0):                                                 # solid ground between the bend and the wagons
    w_ = float(np.abs(lie)[np.abs(lon - TM) < h + 8].min()) - 17.0 - TW - 1.0
    if w_ > 3:
        hard.append(tk.box((near_side * (TW + 1.0 + w_ / 2), 8, 0), (w_ / 2, 24, h)))
hard.append(tk.box((0, TH + 12, 0), (TW, 10, (T1 - T0) / 2 - 8))); hard.append(tk.box((-near_side * (TW + 13), 6, 0), (12, 22, (T1 - T0) / 2 - 8)))
door = t.part([(tin, cbox(9.4, 17.0, 1.0), "#e2a62e"), (skins, mf.concat([sheet("stripes", (-4.7, y, -0.56), (4.7, y, -0.56), (4.7, y + 1.4, -0.56), (-4.7, y + 1.4, -0.56)) for y in (-8.5, 7.1)]), 1.2), (glow, cbox(0.4, 16, 0.5).move(-4.7, 0, -0.5), "#ff4a1e"), (glow, cbox(0.4, 16, 0.5).move(4.7, 0, -0.5), "#ff4a1e")], "pump", pivot=PO + PD * (T0 + 2 * WL + 7.5), world=True, slide=PR, d0=-5.0, d1=5.0, period=8, shapes=[tk.box((0, 0, 0), (4.7, 8.5, 0.6))]); door.rot = RP; door.pivot = PO + PD * (T0 + 2 * WL + 7.5)
t.hazard("BOXCAR DOOR", CE + 40, [door, tk.Part((), "hold", PO + PD * TM, RP, (0, 0, 1), (0, 1, 0), 0, 4, 0, 0, 0, 0, None, None, hard, "scrap")], sound="hz_crusher", reach=2, solid=True)
out_side = near_side                                                         # the outer wall of the bend stands on the side the bend swings to
pile_row(B0 + 2, B1 + 8, out_side, 17.0, lambda s: (12 if out_side < 0 else 27) + 5 * math.sin(s * 0.07) + (10 if int(s / 40) % 4 == 2 else 0), 8)
for s in np.arange(B0 + 30, B1, 62.0):
    lamp_post(t.off(s, out_side * 15.2, 0) * [1, 0, 1], yaw_of(t.right(s) * out_side), 20, level=1.2)
for s in (B0 + 116, B0 + 150, B0 + 182):
    chev(s, out_side, 20.2, 1.5, 13, 6.5, out_side < 0)

# =============================================================================================== the turn to the crusher
pile_row(B1 + 14, TE - 6, 1, 19.0, lambda s: 20 + 6 * math.sin(s * 0.09), 9); mound(t.off(B1 + 86, -46, 0) * [1, 0, 1], 28, 28, 17, seed=3)
for s in (B1 + 74, B1 + 104, B1 + 134):
    chev(s, 1, 17.0, 0.0, 15, 7.5, False)
for s in (TE + 20, TE + 66):
    for sg in (-1, 1):
        lamp_post(t.off(s, sg * 17.5, 0) * [1, 0, 1], yaw_of(t.right(s) * sg), 24, level=1.4)
pile_row(TE + 4, CR - 24, 1, 21, lambda s: 9 + 3 * math.sin(s * .2), 10); pile_row(TE + 4, CR - 24, -1, 21, lambda s: 15 + 4 * math.sin(s * .16), 11)

# =============================================================================================== the crusher: two walls with faces take turns
FC = lambda s: (t.at(s), t.frame(s, True))  # noqa: E731


def place(mat, m, s, lat=0.0, vert=0.0, tint=None, **k):
    """A prop hung on the line, upright."""
    add(mat, t.put(m, s, lat, vert, level=True), tint, **k)


HC, YC = H_CRUSH, float(t.at(H_CRUSH)[1])
for sg in (-1, 1):                                                            # the two halves of the press, a face on each
    place(skins, crate(20, 20, 26, "white", "white", "white"), HC, sg * 29.0, 4 - YC + 14, ("#d8532c", "#c4452e")[sg > 0]); place(iron, open_box(mf.box(21, 18, 27)), HC, sg * 29.0, -YC, "#6a5a4e"); place(iron, mf.box(24, 3.0, 30), HC, sg * 29.0, 38 - YC, "#4a4038", refine=False)
    place(tin, open_box(mf.box(15, 11, 18)), HC + 2, sg * 28.0, 41 - YC, "#e2a62e", refine=False)
    for z in (15.2,):
        place(iron, moved(mf.cylinder(1.6, 40, 10), 0, 0, 0), HC + z, sg * 20.0, -YC, "#8a7a6c", refine=False)
    t.lamp(t.off(HC - 24, sg * 20, 10), "#ffb050", level=1.5, at=13, reach=40); t.lamp(t.off(HC, sg * 6, 11), "#ff8a3a", level=1.2, at=10, reach=32)
place(iron, cbox(44, 6.5, 28), HC, 0, 19.4, "#5a4a40"); FL = 0.6 - YC; FZ = -17.6                                                    # the way in is a mouth: a head as wide as the road, eyes that watch the plates
head = [(-37, FL), (-37, 30), (-31, 40), (31, 40), (37, 30), (37, FL), (20, FL), (20, 15.6), (-20, 15.6), (-20, FL)]
place(tin, plate(head, FZ), HC, 0, 0, tk.rgb("#e0502a") * 1.5); place(iron, mf.concat([mf.beam((*a, FZ), (*b, FZ), 1.5) for a, b in zip(head[:5], head[1:6])]), HC, 0, 0, "#3a2c26")
brow = lambda sg: [(-sg * 7.5, 6.2), (sg * 7.5, 1.4), (sg * 5.6, -3.6), (-sg * 1.5, -5.0), (-sg * 6.6, -2.6)]  # noqa: E731
for sg in (-1, 1):
    ey = brow(-sg); c0 = V(sg * 17.0, 27.0, 0); place(glow, moved(plate(ey, 0), *(c0 + V(0, 0, FZ - 0.7))), HC, 0, 0, "#ffd23a", refine=False); place(flat, mf.concat([mf.beam((*(c0 + V(a[0], a[1], 0))[:2], FZ - 1.0), (*(c0 + V(b[0], b[1], 0))[:2], FZ - 1.0), 0.9) for a, b in zip(ey, ey[1:] + ey[:1])] + [mf.beam((sg * 27, 38.0, FZ - 1.6), (sg * 7.5, 30.0, FZ - 1.6), 3.0)]), HC, 0, 0, "#2a201c", refine=False)
    t.mover(t.part([(glow, plate([(-1.5, -2.6), (1.5, -2.6), (1.9, 0), (1.5, 2.2), (-1.5, 2.2), (-1.9, 0)], FZ - 1.3), "#1a1210")], "pump", HC, sg * 17.0, 26.4, level=True, slide=(1, 0, 0), d0=2.4, d1=-2.4, period=8))
fang = lambda x, y, w, h: plate([(x - w / 2, y), (x + w / 2, y), (x + w * 0.05, y + h)], FZ - 0.7)  # noqa: E731
place(glow, mf.concat([fang(x, 16.0, 4.6, -3.7) for x in np.linspace(-17.5, 17.5, 8)] + [fang(x, FL + 0.4, 4.6, 3.4) for x in (-17.5, -12.5, 12.5, 17.5)]), HC, 0, 0, "#f0dcae", refine=False)
for sg in (-1, 1):
    t.lamp(t.off(HC - 36, sg * 17, 25), "#ffb868", level=2.1, at=22, reach=46)
place(skins, mf.concat([sheet("stripes", (x, 16.1, -14.15), (x + 22, 16.1, -14.15), (x + 22, 19.4, -14.15), (x, 19.4, -14.15)) for x in (-22, 0)]), HC, 0, 0, 1.25, refine=False)
place(iron, open_box(mf.box(27, 2.0, 34)), HC, 0, -YC, "#4a4038")


def jaw(sg, ph):
    """A steel wall 24 m high with a row of teeth; its open edge stops 10 m from the line, its bite goes 2 m past it."""
    w = 13.0; face = mf.concat([sheet("stripes", (-w / 2, -8.9, -6.55), (w / 2, -8.9, -6.55), (w / 2, -6.7, -6.55), (-w / 2, -6.7, -6.55)), sheet("stripes", (-w / 2, 8.0, -6.55), (w / 2, 8.0, -6.55), (w / 2, 10.2, -6.55), (-w / 2, 10.2, -6.55))]); teeth = [moved(moved(mf.cone(1.35, 3.0, 5), 0, 0, 0, rz=90 * sg), -sg * w / 2, y, z) for y in (-6.4, -2.1, 2.1, 6.4) for z in (-3.6, 3.6)]; teeth = mf.concat(teeth)
    return t.part([(iron, cbox(w, 23, 13).move(0, 0.4, 0), "#a07a5c"), (skins, face, 1.2), (iron, teeth, "#e8dcc4"), (glow, mf.concat([cbox(0.5, 22, 0.6).move(-sg * (w / 2 + 0.05), 0.4, z) for z in (-6.3, 6.3)]), "#ff4a1e"), (iron, mf.concat([moved(mf.cylinder(1.3, 16, 10), sg * w / 2, y, 0, rz=-90 * sg) for y in (-5, 5)]), "#d8d0c0")], "pump", s=HC, lat=0, vert=0, level=True, slide=(sg, 0, 0), d0=10.9 + w / 2 + 2.0, d1=-1.2 + w / 2 + 2.0, phase=ph, period=8, shapes=[tk.box((0, 0.4, 0), (w / 2, 11.5, 6.5))] + [tk.box((-sg * (w / 2 + 1.0), 0, 0), (1.0, 7.4, 4.6))])


t.hazard("THE CRUSHER", HC, [jaw(-1, 0), jaw(1, 4)], sound="hz_crusher", reach=8, cue="hz_crusher", cue_beat=0)
for k, (s, sg) in enumerate(((TE + 44, -1), (TE + 44, 1), (TE + 88, -1), (TE + 88, 1))):   # presses that stamp cars flat beside the way in, on every beat
    f = t.right(s) * sg; c = t.off(s, sg * 27.0, 0) * [1, 0, 1]; yaw = yaw_of(f)
    if not far_from_line(c, 22, False):
        continue
    put_at([(iron, mf.concat([open_box(mf.box(14, 6, 10)), mf.box(2, 27, 3).move(-7.6, 0, 0), mf.box(2, 27, 3).move(7.6, 0, 0), mf.box(18, 5, 6).move(0, 25, 0)]), "#8a5a40"), (skins, sheet("stripes", (-9, 25.4, -3.1), (9, 25.4, -3.1), (9, 27.8, -3.1), (-9, 27.8, -3.1)), 1.2), (skins, crate(8, 1.6, 4, "bale%d" % (k % 3)).move(0, 6, 0), 1.0), (glow, octa([(0, 31.5, 0)], 0.9), "#ff3a1e")], c, yaw, refine=False)
    q = t.part([(iron, cbox(11.6, 4.0, 8).move(0, 0, 0), "#c8a890"), (iron, mf.cylinder(1.1, 14, 10).move(0, 2, 0), "#d8d0c0")], "shoot", pivot=c + V(0, 19, 0), world=True, slide=(0, 1, 0), d0=0, d1=-9.3, phase=k, period=4); q.rot = tk.look_rotation(f * [1, 0, 1], UPX); t.mover(q)
t.wall(TE + 6, CV - 6, x0=-13.0, x1=13.0, y0=-14.0, y1=12.6)

# =============================================================================================== the conveyor: an open gallery that climbs into the sorting tower
G0, G1 = CV - 4, TT - 6
belt = lambda s: [(-12.6, -11.9), (12.6, -11.9)]  # noqa: E731
add(tires, t.loft(G0, G1, belt, step=9, closed=False), "#c8b8a8"); add(iron, t.loft(G0, G1, [(12.6, -11.9), (13.9, -9.0), (13.9, -6.2)], step=9, closed=False, inside=False), "#c08a50"); add(iron, t.loft(G0, G1, [(-13.9, -6.2), (-13.9, -9.0), (-12.6, -11.9)], step=9, closed=False), "#c08a50"); add(iron, t.loft(G0, G1, [(-14.6, -6.1), (-14.6, -13.2), (14.6, -13.2), (14.6, -6.1)], step=12, closed=False, inside=True), "#6a5040"); add(iron, [t.loft(G0, G1, [(a, -6.15), (b, -6.15)], step=12, closed=False) for a, b in ((-14.7, -13.8), (13.8, 14.7))], "#c08a50")
add(iron, t.put(plate([(-14.6, -6.1), (-14.6, -13.2), (14.6, -13.2), (14.6, -6.1), (13.8, -6.1), (13.8, -9.0), (12.6, -11.9), (-12.6, -11.9), (-13.8, -9.0), (-13.8, -6.1)]), G0), "#e2a62e")
for sg in (-1, 1):
    u0 = G0; add(lace, t.loft(G0, G1, [(sg * 14.2, -6.2), (sg * 14.2, 10.2)][::sg], step=9, closed=False), "#d8a048", refine=False)
    add(iron, t.loft(G0, G1, [(sg * 14.2 - 0.7, 10.0), (sg * 14.2 + 0.7, 10.0), (sg * 14.2 + 0.7, 11.6), (sg * 14.2 - 0.7, 11.6)], step=12), "#8a6a50", refine=False)
for it in t.items[-4:]:                                                       # the lattice strip is 4 m of texture high: stretch it over the 16 m side
    if it.mat is lace:
        q = it.mesh.UV.copy(); lo, hi = q[:, 1].min(), q[:, 1].max(); it.mesh.UV[:, 1] = 0.05 + (q[:, 1] - lo) / (hi - lo) * 3.9; it.mesh.UV[:, 0] = q[:, 0] * 0.42
for k, s in enumerate(np.arange(G0 + 2, G1, 19.0)):
    ribs = [(-14.2, 11.0), (-8.0, 14.6), (8.0, 14.6), (14.2, 11.0)]; add(iron, t.put(mf.concat([mf.beam((*a, 0), (*b, 0), 0.9) for a, b in zip(ribs[:-1], ribs[1:])] + [mf.beam((x, -13, 0), (x, 11, 0), 0.9) for x in (-14.4, 14.4)]), s), "#a87a50", refine=False); add(glow, t.put(cbox(3.0, 0.4, 0.8), s, 0, 13.9), "#ffc060", refine=False); t.lamp(t.off(s, 0, 12.6), "#ffb860", level=1.15, at=13, reach=40)
    y = float(t.off(s, 0, -13)[1])
    if y > 6:
        c = t.off(s, 0, -13); add(iron, [open_box(mf.box(2.4, y, 2.4)).move(*(t.off(s, sg * 11, -13) * [1, 0, 1])) for sg in (-1, 1)] + ([cable(t.off(s, -11, -13) * [1, 0.1, 1], t.off(s, 11, -13) * [1, 0.95, 1], 0.6)] if y > 18 else []), "#7a5a44", refine=False)
for k in range(5):                                                            # tin sheets on the roof, with gaps for the sun
    a = G0 + 22 + k * 42; add(tin, [t.loft(a, a + 19, [(-8, 15.3), (8, 15.3)], step=10, closed=False), t.loft(a, a + 19, [(8, 15.24), (-8, 15.24)], step=10, closed=False)], ("#c4452e", "#4f9a94", "#b8b2a4", "#e2a62e", "#86b4c0")[k])
way = [t.off(s, 0, -11.7) for s in np.arange(G0 + 3, G1 - 2, 10.0)] + [t.off(s, 0, -16.5) for s in np.arange(G1 - 2, G0 + 3, -12.0)]
_wl = float(np.sum(np.linalg.norm(np.diff(np.array(way + way[:1]), axis=0), axis=1))); NB = 9
for k in range(NB):                                                           # cars ride the belt up to the shredder, tail first
    r = np.random.default_rng(300 + k); m = painted(KINDS[k % 4], PAINT[(k * 5) % len(PAINT)], (0, 0.33, 0.17)[k % 3], k % 5, False, sides=(1, 2), wheels=True); d1 = _wl / round(_wl / 7.0); t.mover(t.part([(skins, moved(m, 0, 0, 0, ry=90).move(r.uniform(-7, 7), 0, 0))], "path", path=way, world=True, d1=d1, phase=k * round(_wl / 7.0) / NB))


def hoist(sg, ph):
    """A car on a chain that plunges from the roof."""
    body = painted("van" if sg > 0 else "saloon", PAINT[1 if sg > 0 else 0], 0.0, 1, sg > 0, sides=(1, 2), treads=True).move(0, -1.3, 0)
    return t.part([(skins, body), (iron, mf.concat([mf.beam((x, 0.9, 0), (0, 6.0, 0), 0.3) for x in (-3.0, 3.0)] + [mf.beam((0, 6.0, 0), (0, 30, 0), 0.55)]), "#2a2624"), (iron, cbox(2.0, 1.8, 1.6).move(0, 6.4, 0), "#e2a62e"), (glow, octa([(0, 8.0, 0)], 0.8), "#ff4a1e")], "pump", s=H_HOIST, lat=sg * 3.3, vert=0.6, level=True, d0=19.0, d1=0.0, phase=ph, period=8, shapes=[tk.box((0, 0, 0), (4.2, 1.7, 1.7)), tk.capsule((0, 3, 0), (0, 14, 0), 0.5)])


t.hazard("CHAIN HOIST", H_HOIST, [hoist(-1, 0), hoist(1, 4)], sound="hz_reel", reach=3); place(iron, cbox(27, 2.4, 3.4), H_HOIST, 0, 17.6, "#5a4a40", refine=False); t.lamp(t.off(H_HOIST - 9, 0, 9), "#ffd090", level=1.4, at=9, reach=30)
t.wall(CV - 5.9, TT - 10, x0=-12.4, x1=12.4, y0=-10.2, y1=12.8)

# =============================================================================================== the sorting tower and the shredder in its head
TC = t.at(TT + 14); YT = float(TC[1]); FT = t.frame(TT + 14, True)
X0, X1 = TT - 7, EX + 1; HW, HB, HT = 20.0, 17.0, 26.0


def shell(poly_hole, s, front):
    """An end wall of the tower's head with a hole in it."""
    return t.put(plate([(-HW, -HB), (HW, -HB), (HW, HT), (-HW, HT)], 0, [poly_hole], front=front), s, level=True)


hole = [(12.6 * math.cos(a), 12.6 * math.sin(a)) for a in np.arange(16) * math.pi / 8 + math.pi / 16]
maw = [((11.4 + (1.6 if k % 2 else 0)) * math.cos(a), (11.4 + (1.6 if k % 2 else 0)) * math.sin(a)) for k, a in enumerate(np.arange(32) * math.pi / 16)]
add(tin, shell(hole, X0, -1), "#c4452e"); add(tin, shell(maw, X1, 1), "#e2a62e"); add(tin, shell(maw, X1 - 0.3, -1), "#5a4030", refine=False); add(tin, t.loft(X0, X1, lambda s: [(-HW, -HB), (HW, -HB), (HW, HT), (-HW, HT)], step=12), "#c4452e"); add(iron, t.loft(X0, X1, tk.circle(13.2, 16), step=7, inside=True), "#a8744c")
add(iron, t.put(tk.ring_pipe(13.4, 1.0, 28, 6), X0 - 0.3), "#e2a62e", refine=False); add(iron, [t.put(moved(moved(mf.cone(1.5, 5.6, 4), 0, 11.8, 0, rx=0), 0, 0, 0, rz=q), X1 + 0.6) for q in np.arange(16) * 22.5 + 11.25], "#f0e0c0", refine=False)
put_at([(tin, open_box(mf.box(34, YT - HB, 30)), "#a85a3c"), (iron, mf.concat([open_box(mf.box(3, YT - HB + 1, 3)).move(x, 0, z) for x in (-18, 18) for z in (-16, 16)]), "#5a4a40"), (iron, mf.concat([mf.box(38, 2.2, 34).move(0, y, 0) for y in (18, 36, 54) if y < YT - HB - 4]), "#6a5a4c"), (tin, mf.concat([open_box(mf.box(12, 9, 14)).move(-7, YT + HT, 0)]), "#4f9a94"), (iron, mf.cylinder(1.8, 26, 10).move(11, YT + HT, -6), "#5a4a40"), (iron, mf.cylinder(1.8, 20, 10).move(15, YT + HT, 4), "#5a4a40"), (glow, octa([(11, YT + HT + 27, -6), (15, YT + HT + 21, 4)], 1.2), "#ff3a1e")], TC * [1, 0, 1], yaw_of(t.fwd(TT + 14)))
add(skins, t.put(sheet("stripes", (-20, 0, 0), (20, 0, 0), (20, 3, 0), (-20, 3, 0)), X0 - 0.6, 0, 18, level=True), 1.2, refine=False)
for y in np.arange(12, YT - 20, 14.0):                                        # lit windows down the shaft: the machines are at work
    for x in (-9, 0, 9):
        for z, r_ in ((-15.2, 0), (15.2, 180)):
            if rng.random() < 0.7:
                q = moved(sheet("white", (-1.7, 0, 0), (1.7, 0, 0), (1.7, 2.6, 0), (-1.7, 2.6, 0)), 0, 0, 0); add(glow, moved(moved(mf.box(3.4, 2.6, 0.3), x, y, z), *(TC * [1, 0, 1]), ry=yaw_of(t.fwd(TT + 14))), "#ffae40" if rng.random() < .7 else "#c86a28", refine=False)
for s in (TT - 2, TT + 14, TT + 28):
    for sg in (-1, 1):
        t.lamp(t.off(s, sg * 6, 7), "#ff9a4a", level=1.3, at=9, reach=26)


def cutter(k, z):
    """A ring of short teeth with one long blade that crosses the middle."""
    sg = 1 if k % 2 else -1; short = [moved(moved(mf.cone(1.0, 3.0, 4), 0, -12.6, 0, rx=0), 0, 0, 0, rz=q) for q in np.arange(1, 12) * 30.0]; short = mf.concat([m for m in short]); e = -1.4 if k == 1 else 3.6; blade = mf.Mesh([(-2.2, 12.6, 0), (2.2, 12.6, 0), (0.9, e + 0.4, 0), (-0.9, e - 0.5, 0)], [(0, 1, 2), (0, 2, 3)]); f = facing(moved(blade, 0, 0, -0.35), (0, 0, -1)); b = facing(moved(blade, 0, 0, 0.35), (0, 0, 1))
    side = mf.concat([mf.beam((-2.2, 12.6, 0), (-0.9, e - 0.5, 0), 0.7), mf.beam((2.2, 12.6, 0), (0.9, e + 0.4, 0), 0.7)])
    return t.part([(iron, short, "#e8d8b8"), (iron, mf.concat([f, b]), "#d8a060"), (glow, side, "#ff4a1e"), (iron, tk.ring_pipe(12.7, 0.6, 24, 4), "#5a4a40")], "spin", s=H_SHRED + z, a1=sg * 22.5, phase=k * 5.3, shapes=[tk.capsule((0, 13, 0), (0, 6, 0), 1.9), tk.capsule((0, 6, 0), (0, e + 1.0, 0), 1.35)])


t.hazard("THE SHREDDER", H_SHRED, [cutter(k, z) for k, z in enumerate((-8.0, 0.0, 8.0))], sound="hz_shredder", reach=10)
t.wall(TT - 9.9, EX + 1.5, r=12.0)

# =============================================================================================== the top: the whole yard, the sun, and the magnet crane with a bus
JH, JL = 27.0, 88.0                                                           # the jib runs this far above the line; from the mast to the magnet
PB, FB = t.at(H_BUS), t.fwd(H_BUS); FB = tk.unit(FB * [1, 0, 1]); MB = PB + FB * JL; YB = float(PB[1]); mast = V(MB[0], 0, MB[2]); print("  the crane's mast stands %.0f m from the line" % np.min(np.hypot(t.P[:, 0] - MB[0], t.P[:, 2] - MB[2])))
boom(mast, mast + V(0, YB + JH - 3, 0), 6.4, "#e2a62e"); put_at([(iron, open_box(mf.box(20, 5, 20)), "#6a5a4e"), (flat, mf.concat([open_box(mf.box(6, 5, 6)).move(x, 5, z) for x in (-6, 6) for z in (-6, 6)]), "#8a8074")], mast, 20)
bus = mf.concat([sheet("busside", (-9.0, 0, -2.4), (9.0, 0, -2.4), (9.0, 6.4, -2.4), (-9.0, 6.4, -2.4)), sheet("busside", (9.0, 0, 2.4), (-9.0, 0, 2.4), (-9.0, 6.4, 2.4), (9.0, 6.4, 2.4), 1, 0), sheet("busface", (9.0, 0, -2.4), (9.0, 0, 2.4), (9.0, 6.4, 2.4), (9.0, 6.4, -2.4)), sheet("busface", (-9.0, 0, 2.4), (-9.0, 0, -2.4), (-9.0, 6.4, -2.4), (-9.0, 6.4, 2.4)), facing(sheet("white", (-9.0, 6.4, -2.4), (9.0, 6.4, -2.4), (9.0, 6.4, 2.4), (-9.0, 6.4, 2.4)), (0, 1, 0)), facing(sheet("dark", (-9.0, 0, -2.4), (9.0, 0, -2.4), (9.0, 0, 2.4), (-9.0, 0, 2.4)), (0, -1, 0))])
drop_ = -JH - 3.2; mag = mf.concat([mf.cylinder(5.6, 2.2, 20).move(0, drop_ + 6.6, 0), mf.cylinder(2.4, 2.2, 12).move(0, drop_ + 8.8, 0)]); at_tip = lambda m: m.move(0, 0, -JL)  # noqa: E731
PART_BUS = t.part([(lace, mf.concat([moved(lattice(3.8, 4.4, JL + 4), 0, 0, 0, ry=180), lattice(3.8, 4.4, 34)]), "#e2a62e"), (iron, mf.box(9, 8, 8).move(0, -8, 30), "#6a5a50"), (skins, crate(8, 7.5, 9, "cab", "white", "white", floor=True).move(0, -9.5, -2), "#e2a62e"), (iron, mf.concat([mf.beam((0, 2, 4), (0, 17, 2), 1.0), mf.beam((0, 17, 2), (0, 2, -60), 0.36), mf.beam((0, 17, 2), (0, 2, 32), 0.36)]), "#3a3430"),
                   (iron, mf.concat([mf.beam((x, -2, -JL), (x * 1.6, drop_ + 10.8, -JL), 0.32) for x in (-2, 2)]), "#2a2624"), (iron, at_tip(mag), "#c8b8a8"), (glow, at_tip(tk.moved(tk.ring_pipe(5.65, 0.32, 28, 4), 0, drop_ + 7.0, 0, rx=90)), "#40f0ff"), (skins, at_tip(bus.copy().move(0, drop_, 0)), "#e8482c"), (glow, octa([(0, 18, 2), (0, 3, -JL - 3)], 1.1), "#ff3a1e")],
                  "swing", pivot=(MB[0], YB + JH, MB[2]), world=True, axis=(0, 1, 0), a1=17.5, period=16, phase=0, shapes=[tk.box((0, drop_ + 3.2, -JL), (9.0, 3.2, 2.4)), tk.capsule((-3.6, drop_ + 7.7, -JL), (3.6, drop_ + 7.7, -JL), 2.0), tk.capsule((0, drop_ + 10, -JL), (0, -2, -JL), 0.6)])
PART_BUS.rot = tk.look_rotation(FB, UPX)
t.hazard("MAGNET CRANE", H_BUS, PART_BUS, sound="hz_magnet", reach=9, cue="hz_magnet", cue_beat=2)
for b0 in (4.0, 12.0):                                                       # where the magnet rests at each end of its swing, it pulls
    p, R = PART_BUS.pose(b0); q = p + R @ V(0, drop_ + 5, -JL); arcs = []
    for a in np.arange(3) * 120.0 + b0 * 9:
        u = np.linspace(0, 1, 6); z = np.stack([np.cos(np.radians(a)) * (5 + 9 * u), -1 - 7 * u + 2.2 * (np.arange(6) % 2), np.sin(np.radians(a)) * (5 + 9 * u)], 1); arcs += [mf.beam(z[i], z[i + 1], 0.34) for i in range(5)]
    t.field("MAGNET", q, 44, pull=15.0, sound="hz_magnet", phase=-(b0 - 2.5), period=16, on=5.0, meshes=[(glow, mf.concat(arcs), "#58f4ff")])

# =============================================================================================== the tire mountain
SL0, SL1 = ED + 2, LO + 6
under = lambda s: 14.6 + 1.5 * math.sin(s * 0.09)  # noqa: E731
G, UV = [], []; rt = np.random.default_rng(61); lats = [-64, -40, -23, -10, 0, 10, 23, 40, 64]; SS = np.linspace(SL0, SL1, 23)
for i, s in enumerate(SS):                                                    # the slope lies 15 m under the dive and rises to both sides
    c, o = t.at(s), tk.unit(t.right(s) * [1, 0, 1]); row = []
    for x in lats:
        ax = abs(x); y = c[1] - under(s) + (0.0 if ax < 12 else (ax - 12) * 0.42 if ax < 41 else 12.2 - (ax - 40) * 0.9) + (rt.uniform(-1.0, 1.0) if ax > 12 else 0); row.append(c * [1, 0, 1] + o * x + V(0, max(0.0, y), 0))
    G.append(row); UV.append([(s, x * 1.15) for x in lats])
m = mf.Mesh(np.array(G).reshape(-1, 3), prims._grid_indices(len(SS) - 1, len(lats) - 1), None, np.array(UV, float).reshape(-1, 2)); m = facing(m, (0, 1, 0)); m.recompute_normals(); add(tires, m, "#fff0e4")
q0 = np.array(G[0]); f0 = tk.unit(t.fwd(SL0) * [1, 0, 1])                      # its back: a cliff of tires under the edge
base = q0 * [1, 0, 1] - f0 * np.linspace(26, 26, len(lats))[:, None]; P = np.concatenate([base, q0]); n = len(lats); m = mf.Mesh(P, [(i, i + 1, i + n) for i in range(n - 1)] + [(i + 1, i + n + 1, i + n) for i in range(n - 1)], None, np.concatenate([np.c_[np.array(lats) * 1.0, np.zeros(n)], np.c_[np.array(lats) * 1.0, q0[:, 1]]])); add(tires, facing(m, -f0), np.array([2.5, 1.9, 1.8]))
for sg, i_ in ((-1, 0), (1, -1)):                                             # and its flanks
    e = np.array([r[i_] for r in G]); o = tk.unit(t.right(SL0) * [1, 0, 1]) * sg; b = e * [1, 0, 1] + o * (e[:, 1:2] * 0.7); n = len(e); m = mf.Mesh(np.concatenate([b, e]), [(i, i + 1, i + n) for i in range(n - 1)] + [(i + 1, i + n + 1, i + n) for i in range(n - 1)], None, np.concatenate([np.c_[SS, np.zeros(n)], np.c_[SS, e[:, 1] * 1.2]])); add(tires, facing(m, o + V(0, 0.5, 0)), np.array([2.5, 1.9, 1.8]))


for x_, i_ in ((-1, 0), (1, -1)):                                             # the two back corners
    a, b = q0[i_], base[i_]; o = tk.unit(t.right(SL0) * [1, 0, 1]) * x_; c = a * [1, 0, 1] + o * a[1] * 0.7; add(tires, facing(mf.Mesh([a, b, c], [(0, 1, 2)], None, [(0, a[1]), (20, 0), (0, 0)]), o - f0), np.array([2.5, 1.9, 1.8]))


def tire(r=2.6, w=1.7, seg=9):
    """One big tire lying on its side, axis up."""
    prof = [(r * 0.54, w * 0.1), (r * 0.92, 0.0), (r, w * 0.5), (r * 0.92, w), (r * 0.54, w * 0.9)]; m = mf.lathe(prof + prof[:1], seg); c = m.P[m.I].mean(1); g = m.P[m.I]; n = np.cross(g[:, 1] - g[:, 0], g[:, 2] - g[:, 0]); rad = np.hypot(c[:, 0], c[:, 2]); o = np.c_[c[:, 0] / rad * (rad - r * 0.76), c[:, 1] - w / 2, c[:, 2] / rad * (rad - r * 0.76)]; bad = (n * o).sum(1) < 0; m.I[bad] = m.I[bad][:, ::-1]; m.recompute_normals(); q = np.hypot(m.P[:, 0], m.P[:, 2]) / r; m.C[:, :3] *= np.where((q > 0.88) & (q < 0.96), 1.75, np.where(q > 0.96, 0.8, 0.45))[:, None]; return m


TR = tire()
WALLS = [tk.rgb(c)[:3] for c in ("#f0dfb8", "#e04a28", "#f2ae2a", "#2fa89a", "#5a4e64", "#5a4e64", "#4a4056")]


def ring_mesh(prof, cols, seg=8):
    """A turned ring from (radius, height) points, one flat color a span."""
    q = np.arange(seg) * 2 * math.pi / seg; P, I, C = [], [], []; c = np.array(prof, float).mean(0)
    for (r0, y0), (r1, y1), col in zip(prof, prof[1:], cols):
        o = len(P); P += [(r0 * math.cos(a), y0, r0 * math.sin(a)) for a in q] + [(r1 * math.cos(a), y1, r1 * math.sin(a)) for a in q]; C += [col] * (2 * seg); I += [v for j in range(seg) for v in ((o + j, o + (j + 1) % seg, o + seg + (j + 1) % seg), (o + j, o + seg + (j + 1) % seg, o + seg + j))]
    m = mf.Mesh(np.array(P, float), np.array(I), None, np.zeros((len(P), 2))); T = m.P[m.I]; e = T.mean(1); rad = np.hypot(e[:, 0], e[:, 2]); n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); w = (n * np.c_[e[:, 0] / rad * (rad - c[0]), e[:, 1] - c[1], e[:, 2] / rad * (rad - c[0])]).sum(1) < 0; m.I[w] = m.I[w][:, ::-1]; m.recompute_normals(); m.C[:, :3] = np.float32(np.array(C)); return m


DARK, TREAD = tk.rgb("#2c2636")[:3], tk.rgb("#46404e")[:3]


def lying(col, r=2.6, w=1.7):
    """A tire on its side, its wall painted, nothing under it."""
    m = ring_mesh([(r * 0.50, w * 0.62), (r * 0.56, w * 0.94), (r * 0.80, w), (r, w * 0.78), (r, 0.0)], [DARK * 0.6, col, DARK, TREAD]); return m


for k in range(64):                                                           # real tires where you pass close
    s = rt.uniform(SL0 + 6, SL1 + 16); x = rt.choice([-1, 1]) * rt.uniform(9, 36); c = t.at(s); o = tk.unit(t.right(s) * [1, 0, 1]); y = max(0.2, c[1] - under(s) + max(0, abs(x) - 12) * 0.42); slope = math.degrees(math.asin(-float(t.fwd(s)[1]))); p = c * [1, 0, 1] + o * x + V(0, y - 0.3, 0); stand = rt.random() < 0.3
    add(flat, moved(TR if stand else lying(WALLS[k % 7]), *p, ry=yaw_of(t.fwd(s)), rx=slope + rt.uniform(-22, 22) + (72 if stand else 0), scale=rt.uniform(0.75, 1.35)), ("#7a6c74", "#6a5e68", "#8a7a80")[k % 3] if stand else 1.35, refine=False)
for sg in (-1, 1):                                                            # stacks of tires stand along the ride like bollards, a lamp on each
    for i_, s in enumerate(np.arange(SL0 + 14, SL1 + 4, 24.0)):
        c = t.at(s) + t.right(s) * sg * 14.5; y0 = max(0.0, c[1] - under(s) + 1.0) - 1.2; add(flat, [moved(lying(WALLS[(i_ + j) % 4] if j != 1 else WALLS[4]), c[0] + rt.uniform(-.3, .3), y0 + 1.7 * j, c[2] + rt.uniform(-.3, .3)) for j in range(3)], 1.3, refine=False); add(glow, octa([(c[0], y0 + 6.4, c[2])], 0.8), ("#ffb838", "#ff6a24")[sg > 0], refine=False); t.lamp((c[0], y0 + 7.5, c[2]), "#ffb050", level=0.8, at=8, reach=26)


def worm(x, s0, humps, r=4.6, sg=1, wall=0):
    """A worm made of tires dives in and out of the hill beside the ride. At the end it stands up and looks back at whoever comes down."""
    top = lambda s: max(0.0, float(t.at(s)[1]) - under(s) + (max(0, min(abs(x), 41) - 12) * 0.42) - (max(0, abs(x) - 41) * 0.9))  # noqa: E731
    pts, s = [], s0
    for h, w in humps:
        pts += [(s + w * a, h * b - 5.0) for a, b in ((0, 0), (0.16, 0.62), (0.5, 1.12), (0.84, 0.62))]; s += w
    pts += [(s, -5.0), (s + 5, 5.0), (s + 7.5, 13.0), (s + 5.5, 20.0)]; P = np.array(mf.catmull_rom([tuple((t.at(q) * [1, 0, 1] + tk.unit(t.right(q) * [1, 0, 1]) * x + V(0, top(q) + h, 0))) for q, h in pts], 8)); d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); gap = r * 0.80; n = int(d[-1] / gap); out = []; far_y = [top(q) for q in np.interp(np.linspace(0, 1, len(P)), np.linspace(0, 1, len(pts)), [q for q, _ in pts])]
    for i in range(n):
        q = np.array([np.interp(i * gap, d, P[:, k]) for k in range(3)]); e = np.array([np.interp(i * gap + 0.5, d, P[:, k]) for k in range(3)]) - q
        if q[1] < np.interp(i * gap, d, far_y) - r * 0.9:
            continue                                                          # deep in the hill
        k_ = r * (0.80 + 0.20 * min(1.0, i / 6)); w = r * 0.74; m = ring_mesh([(k_ * 0.52, -w * 0.40), (k_ * 0.86, -w * 0.50), (k_, -w * 0.34), (k_, w * 0.34), (k_ * 0.86, w * 0.50), (k_ * 0.52, w * 0.40)], [WALLS[(i + wall) % 4] if i % 2 == 0 else TREAD * 1.1, DARK, WALLS[(i // 2 + wall) % 4] * 0.86 if i % 2 == 0 else TREAD * 0.8, DARK, WALLS[(i + wall) % 4] if i % 2 == 0 else TREAD * 1.1]); R = tk.look_rotation(tk.unit(e), V(0.13, 0.2, 0.97)); m.P = np.float32(m.P.astype(float)[:, [0, 2, 1]] @ R.T + q); T = m.P[m.I]; m.I = np.array(m.I)[:, ::-1]; m.recompute_normals(); out.append(m)
    add(flat, mf.concat(out), 1.35, refine=False); h = P[-1]; eye = t.at(s - 70); f = tk.unit(eye - h); R = tk.look_rotation(-f, UPX); at_ = lambda m: mf.Mesh(m.P.astype(float) @ R.T + h, m.I, None, m.UV)  # noqa: E731
    G = lambda m, col, mat=flat: add(mat, at_(m), col, refine=False)  # noqa: E731
    G(giants.out(giants.ball((0, 0, 0.6), (r * 1.18, r * 1.12, r * 0.9), 10, 6)), "#5a4c68"); G(plate([(r * 0.95 * math.cos(a), -r * 0.30 + r * 0.50 * math.sin(a)) for a in np.arange(14) * math.pi / 7], -r * 0.80), "#d8283a", glow)
    G(mf.concat([plate([(u - 0.62, v), (u + 0.62, v), (u, v - k * 1.7)], -r * 0.84) for u, v, k in [(x_, -r * 0.30 + r * 0.50 * math.sqrt(max(0, 1 - (x_ / (r * 0.95)) ** 2)), 1) for x_ in np.linspace(-r * 0.66, r * 0.66, 5)] + [(x_, -r * 0.30 - r * 0.50 * math.sqrt(max(0, 1 - (x_ / (r * 0.95)) ** 2)), -1) for x_ in np.linspace(-r * 0.5, r * 0.5, 4)]]), "#fff0c8", glow)
    for e_ in (-1, 1):
        G(plate([(e_ * r * 0.52 + r * 0.40 * math.cos(a), r * 0.66 + r * 0.40 * math.sin(a)) for a in np.arange(10) * math.pi / 5], -r * 0.86), "#ffd83a", glow); G(plate([(e_ * r * 0.42 + r * 0.14 * math.cos(a), r * 0.60 + r * 0.20 * math.sin(a)) for a in np.arange(6) * math.pi / 3], -r * 0.92), "#1a1018", glow); G(plate([(e_ * r * 0.06, r * 0.78), (e_ * r * 1.04, r * 1.24), (e_ * r * 1.04, r * 0.96), (e_ * r * 0.10, r * 0.56)], -r * 0.95), "#1a1018", glow)
    t.lamp(h + f * 12, "#ffd070", level=1.4, at=9, reach=34)


worm(-29.0, SL0 + 34, ((13, 34), (11, 30)), 4.6, wall=0); worm(31.0, SL0 + 78, ((12, 32),), 4.2, wall=2)
for k in range(6):                                                            # tires that got away: they hop down beside you and come round again under the hill
    x = (-11.5, 12.0, -17.0, 18.0, -13.5, 14.5)[k]; pts = []
    for j, s in enumerate(np.linspace(SL0 + 16, SL1 + 46, 25)):
        c = t.at(s); o = tk.unit(t.right(s) * [1, 0, 1]); y = max(0.0, c[1] - under(s) + max(0, abs(x) - 12) * 0.42) + 2.6 + 7.0 * abs(math.sin(j * math.pi / 4)); pts.append(c * [1, 0, 1] + o * x + V(0, y, 0))
    pts += [pts[-1] - V(0, 14, 0), pts[0] - V(0, 34, 0)]; t.mover(t.part([(flat, moved(moved(TR, 0, -0.85, 0), rz=90), "#544e4a"), (skins, moved(mf.concat([sheet("wheel1", (-1.4, -1.4, z), (1.4, -1.4, z), (1.4, 1.4, z), (-1.4, 1.4, z)) for z in (-0.5,)]), ry=-90), 1.0)], "path", path=pts, world=True, d1=15.0, phase=k * 5.7))
for s in (SL1 + 40, SL1 + 66, SL1 + 92):
    chev(s, 1, 20.6, 0.0, 13, 6.5, False)
t.moment(ED + 4, "hz_gust", "DOWN THE TIRES")

# =============================================================================================== claw alley: containers, bales, a gantry with two claws
pile_row(LO + 26, AL - 8, 1, 19, lambda s: 17 + 5 * math.sin(s * 0.08), 21, mix=(0.32, 0.30)); pile_row(LO + 26, RI - 10, -1, 17.5, lambda s: 8 + 4 * math.sin(s * 0.07) + (12 if int(s / 38) % 5 == 2 else 0), 22, mix=(0.35, 0.3)); pile_row(AL - 2, RI - 6, 1, 17.5, lambda s: 14 + 7 * math.sin(s * 0.055), 23, mix=(0.34, 0.32))
for s in np.arange(LO + 40, RI + 10, 56.0):
    lamp_post(t.off(s, -15.6, 0) * [1, 0, 1], yaw_of(-t.right(s)), 19, level=1.3)
t.wall(LO + 30, RI - 6, x0=-15.6, x1=15.6, y0=-12.6, y1=29)
for x in (-18.5, 18.5):
    for z in (-7, 7):
        place(iron, open_box(mf.box(2.0, 44, 2.0)), H_CLAW + z, x, -float(t.at(H_CLAW)[1]), "#e2a62e")
YG = 44 - float(t.at(H_CLAW)[1]); place(iron, mf.concat([mf.box(43, 3.4, 2.4).move(0, 0, z) for z in (-7, 7)]), H_CLAW, 0, YG, "#e2a62e"); place(skins, sheet("stripes", (-21, YG + 0.4, -8.3), (21, YG + 0.4, -8.3), (21, YG + 3.0, -8.3), (-21, YG + 3.0, -8.3)), H_CLAW, 0, 0, 1.2, refine=False)


def claw(sg, ph):
    """Six steel fingers on a chain, a grin on the head. It grabs one side of the lane, then the other."""
    fing = []
    for a in np.arange(6) * 60.0 + 30:
        q = [(1.6, 3.4), (4.6, 1.8), (5.0, -1.4), (3.4, -4.4), (1.2, -5.6)]; ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a)); P = [(r * ca, y, r * sa) for r, y in q]; fing += [mf.beam(P[i], P[i + 1], (1.5, 1.4, 1.1, 0.7)[i]) for i in range(4)]
    head = mf.concat([mf.cylinder(2.6, 3.0, 12, True, 1.8).move(0, 3.0, 0), mf.cylinder(1.0, 3, 8).move(0, 6, 0)])
    return t.part([(iron, mf.concat(fing), "#e8a83a"), (iron, head, "#8a6a50"), (iron, mf.concat([mf.beam((x, 8.6, 0), (x, 36, 0), 0.4) for x in (-0.8, 0.8)]), "#2a2624"), (glow, octa([(x, 4.6, -2.5) for x in (-1.1, 1.1)], 0.62), "#ffd040"), (iron, cbox(6, 2.6, 13).move(0, 30.0, 0), "#6a5a50")], "pump", s=H_CLAW, lat=sg * 3.7, vert=0.2, level=True, d0=16.5, d1=0.0, phase=ph, period=8, shapes=[tk.capsule((0, 1.4, 0), (0, -1.6, 0), 4.9), tk.capsule((0, 5, 0), (0, 16, 0), 0.8)])


t.hazard("THE CLAW", H_CLAW, [claw(-1, 2), claw(1, 6)], sound="hz_reel", reach=7); t.lamp(t.off(H_CLAW - 12, 0, 16), "#ffe0a0", level=1.5, at=14, reach=46)

# =============================================================================================== the gutted airliner, propped over the furnace channel
QA, QB = PA + 2, PN - 2; RH = 12.6; NP = 16; NS = 20; Z = np.linspace(QA, QB, NS + 1); FP = t.frame((QA + QB) / 2); PM_, YP = t.at((QA + QB) / 2), float(t.at((QA + QB) / 2)[1])
ang = (np.arange(NP) + 0.5) * 2 * math.pi / NP - math.pi / 2; ring_ = np.stack([np.cos(ang), np.sin(ang)], 1)
GR = np.stack([np.stack([t.off(z, RH * a, RH * b) for a, b in ring_]) for z in Z])
gone = set()                                                                  # skin that is missing: the belly over the fire, two rents in the roof
for i in range(NS):
    for j in range(NP):
        up = math.sin((ang[j] + ang[(j + 1) % NP] + (2 * math.pi if j == NP - 1 else 0)) / 2)
        if (up < -0.80 and i in (3, 4, 5, 9, 10, 11, 15, 16, 17)) or (up > 0.75 and i in (6, 7, 13)) or (up > 0.93 and i in (5, 14)) or (i in (0, NS - 1) and (j * 7 + i) % 5 == 0) or (up < -0.5 and i in (4, 10, 16) and j % 2):
            gone.add((i, j))
out_, in_, win, seat_ = [], [], [], []
for i in range(NS):
    for j in range(NP):
        if (i, j) in gone:
            continue
        a, b, c, d = GR[i, j], GR[i, (j + 1) % NP], GR[i + 1, (j + 1) % NP], GR[i + 1, j]; mid = (a + b + c + d) / 4; cen = (t.at(Z[i]) + t.at(Z[i + 1])) / 2; o = mid - cen; lat_ = float(o @ t.right(Z[i])) / RH; vert_ = float(o[1]) / RH
        m = mf.Mesh([a, b, c, d], [(0, 1, 2), (0, 2, 3)], None, [(Z[i], j * 4.9), (Z[i], j * 4.9 + 4.9), (Z[i + 1], j * 4.9 + 4.9), (Z[i + 1], j * 4.9)]); m = facing(m, o); band = abs(vert_) < 0.30; m.C[:, :3] = np.float32(tk.rgb("#d8482a" if -0.30 < vert_ < 0.05 else "#e2a62e" if -0.5 < vert_ < 0 else "#efe6d2")); out_.append(m)
        if abs(vert_) < 0.62 and abs(lat_) > 0.6:                              # side panels with windows, two decks
            lo_, hi_ = (a, b) if a[1] < b[1] else (b, a); lo2, hi2 = (d, c) if a[1] < b[1] else (c, d); k_ = 0.965; pull = lambda p: p + (min((t.at(Z[i]), t.at(Z[i + 1])), key=lambda w: np.linalg.norm(w - p)) - p) * (1 - k_)  # noqa: E731
            q = [pull(lo_), pull(lo2), pull(hi2), pull(hi_)]
            q = q if np.cross(q[1] - q[0], q[2] - q[0]) @ (q[0] - cen) > 0 else [q[1], q[0], q[3], q[2]]
            for e in (0, 1):
                p0, p1 = q[0] + (q[1] - q[0]) * e / 2, q[0] + (q[1] - q[0]) * (e + 1) / 2; p3, p2 = q[3] + (q[2] - q[3]) * e / 2, q[3] + (q[2] - q[3]) * (e + 1) / 2; in_.append(sheet("cabin", p0, p1, p2, p3)); w0 = (p0 + p1 + p2 + p3) / 4; w0 = w0 + (cen - w0) * 0.012; ex, ey = tk.unit(p1 - p0), tk.unit(p3 - p0); h = np.linalg.norm(p3 - p0); w0 = w0 + ey * h * 0.03; r = 0.92; seat_.append((w0, ex, ey, tk.unit(cen - w0))); win.append((lat_, mf.Mesh([w0 + ex * r * math.cos(u) + ey * r * 1.25 * math.sin(u) for u in np.arange(8) * math.pi / 4 + math.pi / 8], [(0, k, k + 1) for k in range(1, 7)])))
        else:
            q = m.copy(); q.P = np.float32(np.array([p + (w - p) * 0.035 for p, w in zip((a, b, c, d), (t.at(Z[i]), t.at(Z[i]), t.at(Z[i + 1]), t.at(Z[i + 1])))])); in_.append(("rib", facing(q, -o)))
add(flat, mf.concat(out_)); add(skins, mf.concat([m for m in in_ if not isinstance(m, tuple)]), 1.1); q = mf.concat([m[1] for m in in_ if isinstance(m, tuple)]); q.C[:, :3] = np.float32(tk.rgb("#8a8274")); add(iron, q)
edge = []
for i in range(NS):                                                           # torn edges: the skin is 40 cm thick
    for j in range(NP):
        if (i, j) in gone:
            j2 = (j + 1) % NP; cc = (GR[i, j] + GR[i + 1, j2]) / 2
            for (a, b), nb in (((GR[i, j], GR[i, j2]), (i - 1, j)), ((GR[i + 1, j], GR[i + 1, j2]), (i + 1, j)), ((GR[i, j], GR[i + 1, j]), (i, (j - 1) % NP)), ((GR[i, j2], GR[i + 1, j2]), (i, (j + 1) % NP))):
                if nb not in gone and 0 <= nb[0] < NS:
                    w = [min((t.at(Z[i]), t.at(Z[i + 1])), key=lambda v: np.linalg.norm(v - p)) for p in (a, b)]; edge.append(facing(mf.Mesh([a, b, b + (w[1] - b) * 0.036, a + (w[0] - a) * 0.036], [(0, 1, 2), (0, 2, 3)]), cc - (a + b) / 2))
for i, sg in ((0, -1), (NS, 1)):
    for j in range(NP):
        a, b, w = GR[i, j], GR[i, (j + 1) % NP], t.at(Z[i]); edge.append(facing(mf.Mesh([a, b, b + (w - b) * 0.036, a + (w - a) * 0.036], [(0, 1, 2), (0, 2, 3)]), t.fwd(Z[i]) * sg))
add(iron, mf.concat(edge), "#c8a070", refine=False)
for k, z in enumerate(np.linspace(QA + 14, QB - 22, 15)):                      # oxygen masks still hang from the ceiling
    x = (-5.2, 4.6, -3.4, 6.0)[k % 4]; y = 12.0 - (3.4, 2.6, 4.2)[k % 3]; add(iron, t.put(mf.beam((x, 11.6, 0), (x, y, 0), 0.10), z), "#e8e0c8", refine=False, vis=150); add(glow, t.put(octa([(x, y - 0.3, 0)], 0.42), z), "#ffd23a", refine=False, vis=150)
sunny = 1 if float(t.right((QA + QB) / 2) @ SUND) > 0 else -1
for sd, col in ((sunny, "#ffb030"), (-sunny, "#c8562a")):
    ms = [facing(m, -t.right((QA + QB) / 2) * sd) for l_, m in win if l_ * sd > 0]; add(glow, mf.concat(ms), col, refine=False)
HEADS = ([(-.35, -1.04), (-.69, -.74), (-.34, -.52), (-.44, -.10), (-.40, .30), (-.30, .52), (-.44, .92), (-.16, .66), (-.10, 1.04), (.06, .68), (.24, .98), (.30, .52), (.40, .30), (.44, -.10), (.34, -.52), (.69, -.74), (.35, -1.04)],          # a mohawk
         [(-.35, -1.04), (-.69, -.74), (-.30, -.52), (-.48, -.16), (-.50, .22), (-.60, .84), (-.22, .48), (.22, .48), (.60, .84), (.50, .22), (.48, -.16), (.30, -.52), (.69, -.74), (.35, -1.04)],                                                            # ears
         [(-.35, -1.04), (-.69, -.74), (-.22, -.64), (-.26, -.34), (-.50, -.12), (-.58, .28), (-.40, .66), (0, .82), (.40, .66), (.58, .28), (.50, -.12), (.26, -.34), (.22, -.64), (.69, -.74), (.35, -1.04)])                                             # a bare skull
rs = np.random.default_rng(66); dark_, eyes_ = [], []
for w0, ex, ey, n_ in seat_:                                                   # the passengers never got off: they stand behind the glass and look at you
    if rs.random() > 0.62:
        continue
    k_ = int(rs.integers(3)); fl, x0, y0 = rs.choice((-1, 1)), rs.uniform(-.10, .10), rs.uniform(-.16, .04); at2 = lambda x, y, d: w0 + ex * (x * fl + x0) + ey * (y + y0) + n_ * d  # noqa: E731
    H_ = HEADS[k_]; m_ = len(H_); dark_.append(facing(mf.Mesh([at2(0, -.30, .05)] + [at2(x - (x0 * fl if y < -.70 else 0), y - (y0 if y < -.70 else 0), .05) for x, y in H_], [(0, i + 1, (i + 1) % m_ + 1) for i in range(m_)]), n_))
    for sx in (-1, 1):                                                         # mean eyes, the outer corner up
        big = 1.25 if k_ == 2 else 1.0; q = [(sx * .06, -.04), (sx * .20, -.12 * big), (sx * .36 * min(big, 1.1), .14), (sx * .14, .10)]; eyes_.append(facing(mf.Mesh([at2(x, y + .06, .09) for x, y in q], [(0, 1, 2), (0, 2, 3)]), n_))
add(flat, mf.concat(dark_), "#140d1c", refine=False); add(glow, mf.concat(eyes_), "#f4ff9a", refine=False); print("  %d of %d windows have a passenger" % (len(dark_), len(seat_)))
for i, z in enumerate(np.linspace(QA + 8, QB - 8, 9)):                         # light through the sunny windows, and ribs
    p = t.off(z, sunny * 11.6, 2.5); d_ = -SUND * 21 - t.right(z) * sunny * 3; d_ = d_ * min(1.0, 6.0 / max(0.1, -float(d_ @ t.right(z)) * sunny)); add(haze, tk.beam(p, p + d_, 1.0, 1.5, 10, 0.13), "#ffb860"); t.lamp(t.off(z, sunny * 8.5, 3), "#ffb050", level=1.0, at=7, reach=30)
for z in Z[1:-1:2]:
    add(iron, t.put(tk.ring_pipe(11.9, 0.36, 16, 4), z), "#5e564c", refine=False)
for i in (0, NS):                                                             # torn metal at both ends
    ms = []
    for k in range(NP):
        a0 = ang[k]; r = 3.0 + 3.5 * ((k * 5) % 7) / 7; sg = -1 if i == 0 else 1; p = lambda u, rr_, dz: t.off(Z[i], rr_ * math.cos(u), rr_ * math.sin(u)) + t.fwd(Z[i]) * dz * sg  # noqa: E731
        ms.append(mf.Mesh([p(a0 - 0.196, RH, 0), p(a0 + 0.196, RH, 0), p(a0 + 0.10, RH + 1.6, r)], [(0, 1, 2)]))
    m = mf.concat(ms); m.recompute_normals(); add(flat, [facing(m, t.fwd(Z[i])), facing(m.copy(), -t.fwd(Z[i])).move(*(-0.12 * t.fwd(Z[i])))], "#d8ccb8", refine=False)
fin = t.frame(QA + 10, True); c = t.off(QA + 10, 0, RH - 1.2); tail_ = sheet("tail", (0, 0, 0), (26, 0, 0), (34, 28, 0), (18, 28, 0)); tail_ = moved(tail_, 0, 0, 10, ry=90)
for m in (facing(tail_, (-1, 0, 0)).move(-0.3, 0, 0), facing(tail_.copy(), (1, 0, 0)).move(0.3, 0, 0)):
    q = m.copy(); Mx = np.eye(4); Mx[:3, :3] = fin; Mx[:3, 3] = c; add(skins, q.transform(Mx), 1.15, refine=False)
fe = [(0, 0), (26, 0), (34, 28), (18, 28)]; ms = [mf.beam((0, y0, 10 - x0), (0, y1, 10 - x1), 0.72, 0.72) for (x0, y0), (x1, y1) in (((0, 0), (18, 28)), ((26, 0), (34, 28)), ((18, 28), (34, 28)))]; Mx = np.eye(4); Mx[:3, :3] = fin; Mx[:3, 3] = c; add(flat, mf.concat(ms).transform(Mx), "#efe6d2", refine=False)
for sg in (-1, 1):                                                            # tail planes, wings, an engine still hanging on
    for z0, root, tipc, span, sweep, y in ((QA + 14, 16, 7, 26, 12, 4.0), (QA + 92, 34, 11, 62, 34, -5.0)):
        if sg > 0 and span > 40:
            span, sweep = 30, 17; tipc = 22                                    # the right wing broke off halfway
        a, b = t.off(z0, sg * RH * 0.94, y), t.off(z0 - root, sg * RH * 0.94, y); r_ = t.right(z0) * sg; f_ = t.fwd(z0); c_ = a + r_ * span - f_ * sweep + V(0, span * 0.05, 0); d_ = c_ - f_ * tipc
        th = V(0, 1.5, 0); m = mf.concat([facing(mf.Mesh([a + th, b + th * 0.3, d_, c_], [(0, 1, 2), (0, 2, 3)]), (0, 1, 0)), facing(mf.Mesh([a - th, b - th * 0.3, d_ - V(0, .3, 0), c_ - V(0, .3, 0)], [(0, 1, 2), (0, 2, 3)]), (0, -1, 0)), facing(mf.Mesh([a + th, c_, c_ - V(0, .3, 0), a - th], [(0, 1, 2), (0, 2, 3)]), f_), facing(mf.Mesh([b + th * 0.3, d_, d_ - V(0, .3, 0), b - th * 0.3], [(0, 1, 2), (0, 2, 3)]), -f_), facing(mf.Mesh([c_, d_, d_ - V(0, .3, 0), c_ - V(0, .3, 0)], [(0, 1, 2), (0, 2, 3)]), r_)]); m.UV = np.float32(m.P[:, [0, 2]]); add(flat, m, "#d8ccb4")
e = t.off(QA + 74, -34, -8.5); add(flat, [t.put(moved(mf.cylinder(3.6, 11, 14, False), rx=90), QA + 66, -36, -7.6)], "#d8482a"); add(iron, [facing(t.put(moved(mf.disc(3.5, 14), rx=90), QA + z, -36, -7.6), t.fwd(QA + z) * d) for z, d in ((66.4, -1), (76.8, 1))], "#4a4440", refine=False)
for z in np.linspace(QA + 6, QB - 6, 7):                                      # trestles stand on both banks
    for sg in (-1, 1):
        a = t.off(z, sg * 7.5, -10.8); b = t.off(z, sg * 21.0, 0) * [1, 0, 1]; add(iron, [mf.beam(b, a, 1.5), mf.beam(t.off(z + 6, sg * 21, 0) * [1, 0, 1], a, 1.0)], "#8a5a40", refine=False)


def seats(sg, ph):
    """A row of seats that hangs from the roof by its belts."""
    ms = []
    for x in (-2.6, 0, 2.6):
        ms += [moved(mf.box(2.2, 0.7, 2.0), x, -15.2, 0.2), moved(mf.box(2.2, 3.2, 0.6), x, -14.9, 1.1, rx=8)]
    return t.part([(flat, mf.concat(ms), "#2f8a88"), (iron, mf.concat([mf.beam((x, 0, 0), (x, -14.6, 0.4), 0.22) for x in (-3.2, 3.2)] + [cbox(8.4, 0.5, 1.6).move(0, -15.5, 0.2)]), "#4a4038"), (glow, octa([(x, -15.9, -0.4) for x in (-4.1, 4.1)], 0.5), "#ff4a1e")], "swing", s=H_SEAT, lat=sg * 1.0, vert=12.6, a1=36, phase=ph, period=8, shapes=[tk.box((0, -14.0, 0.5), (4.2, 1.9, 1.5)), tk.capsule((-3.2, -1, 0), (-3.2, -13, 0.4), 0.2), tk.capsule((3.2, -1, 0), (3.2, -13, 0.4), 0.2)])


t.hazard("LOOSE SEATS", H_SEAT, seats(1, 0), sound="hz_reel", reach=4)
t.wall(PA + 1.8, PN - 1.6, r=11.4)
for s in np.arange(RI + 8, PA - 6, 20.0):                                      # the ramp of bales up to the tail
    y = float(t.at(s)[1]) - 13.5; put_at([(skins, crate(20, max(2.5, y), 19.5, "bale%d" % (int(s) % 3), top="bale1"), 1.05)], t.at(s) * [1, 0, 1], yaw_of(t.fwd(s)))

# =============================================================================================== the furnace channel
F0, FX, F1 = PA + 24, RM - 6, RM + 92                                          # at FX the line banks away left; the channel runs straight on to the smelter's mouth
YM = 1.4


def channel(s):
    """(center on the ground, right) of the slag channel."""
    q = min(s, FX); o = tk.unit(t.right(q) * [1, 0, 1]); return t.at(q) * [1, 0, 1] + tk.unit(t.fwd(q) * [1, 0, 1]) * max(0.0, s - FX), o


def flat_strip(s0, s1, l0, l1, y0, y1=None, step=8.0, up=(0, 1, 0)):
    """A strip along the channel between two offsets, each edge at its own height."""
    S_ = np.linspace(s0, s1, max(2, int((s1 - s0) / step) + 1)); n = len(S_) - 1; f = [channel(s) for s in S_]; P = np.concatenate([np.stack([c + o * l0 + V(0, y0, 0) for c, o in f]), np.stack([c + o * l1 + V(0, y0 if y1 is None else y1, 0) for c, o in f])]); i = np.arange(n); m = mf.Mesh(P, np.concatenate([np.stack([i, i + 1, i + n + 1], 1), np.stack([i + 1, i + n + 2, i + n + 1], 1)]), None, P[:, [0, 2]])
    return facing(m, up) if up is not None else m


def inward(m, sg):
    """Turn every face toward the middle of the channel."""
    g = m.P[m.I]; nn = np.cross(g[:, 1] - g[:, 0], g[:, 2] - g[:, 0]); n = len(m.P) // 2; S_ = np.linspace(F0, F1, n); want = np.array([-channel(S_[k % n])[1] * sg for k in m.I[:, 0]]); bad = (nn * want).sum(1) < 0; m.I[bad] = m.I[bad][:, ::-1]; m.recompute_normals(); return m


add(melt, flat_strip(F0, F1, -13.5, 13.5, YM), 1.0)
for sg in (-1, 1):                                                            # stone banks, bright where the melt touches them
    add(flat, flat_strip(F0, F1, sg * 13.4, sg * 17.0, 3.6), "#6a5a50"); add(glow, inward(flat_strip(F0, F1, sg * 13.4, sg * 13.4, 1.2, 3.6, up=None), sg), "#c8380c", refine=False)
    add(flat, inward(flat_strip(F0, F1, sg * 17.0, sg * 17.01, 3.6, 0.2, up=None), -sg), "#4a3e38", refine=False)
for s in np.arange(F0 + 10, F1, 15.0):
    c, o = channel(s); t.lamp(c + V(0, 7, 0) + o * rng.uniform(-5, 5), "#ff6a1c", level=1.25, at=11, reach=46)
for k, (s, sg, h, r_) in enumerate(((RV + 34, 1, 74, 5.2), (RV + 66, 1, 58, 4.2), (RM + 22, 1, 88, 6.0), (RM + 58, 1, 66, 4.6), (RV + 96, -1, 50, 4.4), (RE + 10, -1, 62, 4.8))):   # chimneys along the river, bands and fire at the lip
    c, o = channel(s) if s < RM + 70 else (t.at(s) * [1, 0, 1], tk.unit(t.right(s) * [1, 0, 1])); c = c + o * sg * (30 + 3 * (k % 3))
    if not far_from_line(c, 24, False):
        continue
    put_at([(tin, mf.lathe([(r_ * 1.35, 0), (r_ * 1.05, h * 0.22), (r_, h)], 14), ("#c4452e", "#b8a890")[k % 2])] + [(iron, moved(mf.lathe([(r_ * f1, 0), (r_ * f1, 2.4)], 14), 0, y, 0), "#4a4038") for y, f1 in ((h * 0.25, 1.09), (h * 0.55, 1.06), (h - 2.4, 1.1))] + [(glow, moved(mf.disc(r_ * 0.98, 14), 0, h - 0.6, 0), "#ff7a1c"), (glow, octa([(r_ + 0.8, h * 0.8, 0), (-r_ - 0.8, h * 0.8, 0)], 0.9), "#ff3a1e")], c, k * 30.0)
    dr = V(0.75, 0, -0.35); u = np.linspace(0, 1, 9); mid = c + np.outer(u * 78, dr) + np.outer(h + 70 * u ** 0.8, UPX); wd = r_ * (0.9 + 3.6 * u ** 0.9); side = tk.unit(np.cross(t.fwd(s), UPX)); P = np.concatenate([mid - side * wd[:, None], mid + side * wd[:, None]]); n = 8; i = np.arange(n); vv = np.linspace(0, 1, 9); U = np.concatenate([np.stack([40 * u, np.full(9, 12.1)], 1), np.stack([40 * u, np.full(9, 15.9)], 1)]); add(lace, mf.Mesh(P, np.concatenate([np.stack([i, i + 1, i + n + 1], 1), np.stack([i + 1, i + n + 2, i + n + 1], 1)]), np.tile([0, 0.4, 0.9], (18, 1)), U), "#5a2c22", refine=False, soft=True, bake=False)
bank(RV - 60, RM - 8, 1, 19, 24, 11, seed=3); bank(RV - 60, RM + 6, -1, 19, 24, 9, seed=4)
c, o = channel(RM + 44); mound(c + o * 40, 24, 32, 13, seed=41)
# the smelter at the end of the channel: a face that drools slag
c = channel(RM + 108)[0]; yaw = yaw_of(t.fwd(FX)); print("  the smelter stands %.0f m from the line" % np.min(np.hypot(t.P[:, 0] - c[0], t.P[:, 2] - c[2])))
R_ = tk.look_rotation(t.fwd(FX) * [1, 0, 1], UPX)
put_at([(skins, crate(46, 46, 34, "cab", "white", "white"), "#c4452e"), (iron, open_box(mf.box(56, 7, 42)), "#4a4038"), (iron, mf.concat([mf.box(50, 3, 38).move(0, 46, 0), mf.box(52, 2.4, 3).move(0, 22.0, -18)]), "#3a3430"), (tin, mf.concat([mf.cylinder(7, 34, 14, True, 5).move(-12, 46, 4), mf.cylinder(5, 24, 14, True, 4).move(11, 46, 2)]), "#b8a890"), (glow, mf.concat([moved(mf.disc(4.8, 14), -12, 80.1, 4), moved(mf.disc(3.8, 14), 11, 70.1, 2)]), "#ff8a2a"), (melt, facing(mf.Mesh([(-10, 6.5, -17.6), (10, 6.5, -17.6), (13, 1.65, -34), (-13, 1.65, -34)], [(0, 1, 2), (0, 2, 3)], None, [(0, 0), (20, 0), (20, 18), (0, 18)]), (0, 1, -0.6)), 1.15)], c, yaw)
ey = [(-6.2, 4.6), (6.2, 0.8), (4.6, -3.2), (-1.4, -4.2), (-5.4, -2.0)]; mouth = [(-17, 11.5)] + [(x, y) for k, x in enumerate(np.linspace(-15, 15, 13)) for y in ((18.5 if k % 2 else 13.5),)] + [(17, 11.5)] + [(x, y) for k, x in enumerate(np.linspace(14, -14, 11)) for y in ((8.0 if k % 2 == 0 else 12.0),)]
put_at([(glow, mf.concat([moved(plate(ey if sg < 0 else [(-x, y) for x, y in ey][::-1], 0), sg * 11, 31, -17.9) for sg in (-1, 1)]), "#ffd23a"), (glow, mf.concat([moved(plate([(1.7 * math.cos(q), 1.9 * math.sin(q)) for q in np.arange(8) * math.pi / 4], 0), sg * 9.6, 30.2, -18.7) for sg in (-1, 1)]), "#1a1210"), (glow, plate(mouth, -17.9), "#ff8a1e"), (glow, plate([(x * 0.86, 12.6 + (y - 12.6) * 0.55) for x, y in mouth], -18.6), "#ffd050")], c, yaw, refine=False)
for x in (-14, 0, 14):
    t.lamp(c + R_ @ V(x, 9, -30), "#ff7a2a", level=1.8, at=16, reach=70)


def burst(sg, ph):
    """Slag jumps out of the channel: a ragged fountain with a crown of tongues, left, then right."""
    H_ = 19.0; r = np.random.default_rng(9 + sg); n = 10; prof_ = [(3.6, -H_), (2.7, -13), (2.2, -8.5), (2.5, -5), (1.9, -2.4), (2.6, -0.2), (1.2, 1.3), (0.02, 2.0)]; P = []
    for j, (q, y) in enumerate(prof_):
        a = np.arange(n) * 2 * math.pi / n + 0.22 * j; k = 1 + 0.24 * ((np.arange(n) + j) % 2) * (0 < j < 6); P.append(np.stack([np.cos(a) * q * k, y + r.uniform(-0.5, 0.5, n) * (0 < j < 7), np.sin(a) * q * k], 1))
    P = np.concatenate([np.array(P), np.array(P)[:, :1]], 1); I = prims._grid_indices(len(prof_) - 1, n); pp = P.reshape(-1, 3)[I]; ms = {}
    for f, tri in zip(range(len(I)), pp):                                       # flat facets in four heats, like a cut-paper flame
        h = (tri[:, 1].mean() + H_) / H_; c = ("#d8420e", "#ff7a18", "#ffae24", "#ffe070")[int(np.clip(h * 3.0 + ((f // 2 + f // (2 * n)) % 2) * 0.9, 0, 3))]; ms.setdefault(c, []).append(facing(mf.Mesh(tri, [(0, 1, 2)]), tri.mean(0) * [1, 0, 1] + V(0, 0.2 * (h > 1), 0)))
    out = [(glow, mf.concat(v), c) for c, v in ms.items()]; tong = []
    for k in range(7):
        a = k * 2 * math.pi / 7 + r.uniform(-.2, .2); tong.append(moved(moved(mf.cone(0.85, r.uniform(3.0, 4.6), 4), 0, 1.6, 0, rz=0), 0, -0.6, 0, rx=math.degrees(math.sin(a)) * 0.9, rz=math.degrees(math.cos(a)) * 0.9))
    out.append((glow, mf.concat(tong), "#ffb428")); u = r.uniform(0, 6.3, 16); q = r.uniform(3.0, 5.2, 16); out.append((glow, octa(np.stack([np.cos(u) * q, r.uniform(-7, 3.4, 16), np.sin(u) * q], 1), r.uniform(0.22, 0.6, 16)), "#ffd850"))
    return t.part(out, "shoot", s=H_SLAG, lat=sg * 3.2, vert=1.0, level=True, d0=-17.0, d1=0.0, phase=ph, period=8, shapes=[tk.capsule((0, -H_, 0), (0, 0.4, 0), 2.7)])


t.hazard("SLAG BURST", H_SLAG, [burst(-1, 0), burst(1, 4)], sound="hz_sluice", reach=4)
for sg in (-1, 1):
    add(iron, moved(tk.ring_pipe(4.0, 0.7, 14, 4), *(t.off(H_SLAG, sg * 4.4, 0) * [1, 0, 1] + V(0, 1.9, 0)), rx=90), "#3a302a", refine=False)

# hazard: the ladle
LH = 30.0; pot = mf.lathe([(0.01, -3.4), (2.6, -3.3), (3.5, -1.0), (3.9, 2.6), (4.3, 2.8), (4.3, 3.6), (3.4, 3.6), (3.2, 2.4)], 14)
t.hazard("THE LADLE", H_LADLE, t.part([(iron, pot.move(0, -LH, 0), "#8a5a44"), (glow, moved(mf.disc(3.35, 14), 0, -LH + 2.7, 0), "#ffc83a"), (glow, tk.moved(tk.ring_pipe(3.95, 0.28, 18, 4), 0, -LH - 0.2, 0, rx=90), "#ff5a1c"), (glow, moved(mf.cone(0.7, 9.0, 6), 3.9, -LH + 3.0, 0, rz=180), "#ffa020"), (iron, mf.concat([mf.beam((sx * 4.2, -LH + 2.6, 0), (0, -LH + 11, 0), 0.5) for sx in (-1, 1)] + [mf.beam((0, -LH + 11, 0), (0, 0, 0), 0.5)]), "#2a2624")], "swing", H_LADLE, 0, LH, level=True, a1=27, period=8, phase=2, shapes=[tk.capsule((0, -LH + 1.0, 0), (0, -LH - 0.4, 0), 4.0), tk.capsule((3.9, -LH + 2.6, 0), (3.9, -LH - 5.6, 0), 0.6), tk.capsule((0, -LH + 8, 0), (0, -6, 0), 0.4)]), sound="hz_reel", reach=5)
for sg in (-1, 1):
    place(iron, mf.concat([open_box(mf.box(2.4, 46, 2.4)).move(0, 0, z) for z in (-6, 6)]), H_LADLE, sg * 25, -float(t.at(H_LADLE)[1]), "#c04a2c")
place(iron, mf.concat([mf.box(54, 3.2, 2.2).move(0, 0, z) for z in (-6, 6)] + [mf.box(7, 3.6, 15).move(0, 2.4, 0)]), H_LADLE, 0, LH - 0.4, "#c04a2c"); t.lamp(t.off(H_LADLE, 0, -4), "#ff8a30", level=1.3, at=10, reach=40)

# =============================================================================================== the last turn: round a tower of buses, then home
q = t.P[int(RE + 190):int(RD)]; bc = V((q[:, 0].min() + 0) + 84, 0, q[:, 2].min() + 84); print("  the bus tower stands %.0f m from the line" % np.min(np.hypot(t.P[:, 0] - bc[0], t.P[:, 2] - bc[2])))
busm = moved(bus, 0, 0, 0, scale=1.55)
for k in range(9):                                                            # buses laid crosswise like logs
    for o in (-10.5, 10.5):
        m = moved(busm, 0, 0, o); add(skins, moved(m, bc[0], k * 9.9 * 1.0, bc[2], ry=(k % 2) * 90 + 12), PAINT[(k * 3 + (o > 0) * 5) % len(PAINT)], refine=False)
add(iron, moved(mf.cylinder(1.2, 18, 8), bc[0], 89, bc[2]), "#5a4a40", refine=False); add(glow, octa([bc + V(0, 109, 0)], 2.0), "#ff3a1e", refine=False)
for k, a in enumerate(np.arange(4) * 90 + 57):
    mound(bc + V(38 * math.cos(math.radians(a)), 0, 38 * math.sin(math.radians(a))), 20, 17, 11, a, tires if k % 2 else heap, seed=30 + k)
bank(H_LADLE + 30, RD - 14, -1, 21, 22, 6.5, seed=8)
for k, s in enumerate(np.arange(H_LADLE + 40, RD - 20, 26.0)):                 # tires and drums along the inside of the bend
    c = t.off(s, -16.8, 0) * [1, 0, 1]; add(flat, [moved(TR, c[0], 1.7 * j, c[2]) for j in range(1 + k % 3)], "#5a5048", refine=False)
pile_row(H_LADLE + 24, RD - 12, 1, 19.0, lambda s: 15 + 8 * math.sin(s * 0.045) ** 2 + 4 * math.sin(s * 0.13), 31, mix=(0.32, 0.28))
for s in np.arange(RD - 226, RD - 40, 44.0):
    chev(s, 1, 17.0, 0.0, 15, 7.5, False)
road(RM + 80, RD - 6)
pile_row(RM + 116, H_LADLE - 14, 1, 19.0, lambda s: 9 + 4 * math.sin(s * 0.09), 33, mix=(0.42, 0.30)); pile_row(RM + 88, H_LADLE - 14, -1, 19.0, lambda s: 13 + 7 * math.sin(s * 0.05), 34, mix=(0.42, 0.30))
for s in (RM + 104, RM + 134):
    chev(s, 1, 20.6, 0.0, 13, 6.5, False)
for s in (RE + 30, RE + 80):
    lamp_post(t.off(s, 16.5, 0) * [1, 0, 1], yaw_of(t.right(s)), 20, level=1.3)
SR = H_STACK; f, r_ = t.fwd(SR), t.right(SR); A0, A1 = t.at(SR) - r_ * 30, t.at(SR) + r_ * 30; A0[1] = A1[1] = 44.0; way = [A0, A1, A1 + V(0, 0.4, 0), A0 + V(0, 0.4, 0)]
hung = painted("wagon", PAINT[3], 0.0, 2, False, sides=(1, 2), treads=True); trol = [(iron, cbox(5, 2.4, 10), "#8a6a50"), (iron, mf.concat([mf.beam((x, -1, 0), (x * 0.4, -21.5, 0), 0.3) for x in (-2, 2)] + [cbox(7.4, 0.7, 0.9).move(0, -21.8, 0)]), "#2a2624"), (skins, moved(hung, 0, -27.0, 0), 1.0), (glow, octa([(-3.7, -21.2, 0), (3.7, -21.2, 0)], 0.6), "#ff4a1e")]
way_l = 2 * 60.8
t.hazard("CAR LIFT", SR, [t.part(trol, "path", path=way, world=True, d1=way_l / 32.0, phase=ph, rot=(0, -90, 0), shapes=[tk.box((0, -25.4, 0), (4.1, 1.7, 1.7)), tk.capsule((0, -20, 0), (0, -3, 0), 0.7)]) for ph in (0, 16)], sound="hz_reel", reach=3)
for sg in (-1, 1):
    place(iron, mf.concat([open_box(mf.box(2.2, 48, 2.2)).move(0, 0, z) for z in (-6, 6)]), SR, sg * 34, -ROAD, "#e2a62e")
place(iron, mf.concat([mf.box(74, 2.6, 1.8).move(0, 0, z) for z in (-6, 6)]), SR, 0, 45.4 - ROAD, "#e2a62e"); place(skins, sheet("stripes", (-24, 45.6 - ROAD, -7.0), (24, 45.6 - ROAD, -7.0), (24, 47.8 - ROAD, -7.0), (-24, 47.8 - ROAD, -7.0)), SR, 0, 0, 1.2, refine=False)

# =============================================================================================== the city of scrap behind it all
blocks = 0; rc = np.random.default_rng(88); far_ = t.P
SH = -tk.unit(SUND * [1, 0, 1]); SW = np.cross(UPX, SH); shades, fires = [], {}


DOG = V(-915, 0, 335); DOG_EYE = t.at(ED + 40)


def dog(at, look, k):
    """The yard dog: as high as a hill, made of what the yard could not sell. It lies at the end of the tire dive and waits; one eye is a headlamp, the other a hubcap."""
    g = giants.Giant(at, look, k, light=(0.75, 0.55, 0.35), line=1.7); rust, bone, tan, plum, teal = (giants.rgb(c) for c in ("#c8502a", "#f0dfb8", "#e29a44", "#6a3450", "#2f9a90")); r = np.random.default_rng(4); seeds = r.uniform((-60, 0, -90), (60, 120, 60), (34, 3)); pick = r.integers(0, 10, 34)
    hide = lambda c: np.array([rust, rust, tan, rust, plum, tan, rust, teal, rust, tan])[pick[np.argmin(np.linalg.norm(c[:, None] - seeds[None], axis=2), 1)]]; legs = lambda c: np.where(c[:, 1:2] < 12, bone, hide(c))  # noqa: E731
    g.solid(giants.ball((0, 40, -52), (50, 41, 62), 14, 8), hide); g.solid(giants.ball((0, 38, 2), (35, 40, 28), 12, 7), lambda c: np.where((np.abs(c[:, :1]) < 17) & (c[:, 2:] > 8), bone, hide(c)))
    for q in (-1, 1):
        g.solid(giants.ball((q * 50, 21, -50), (19, 25, 34), 10, 6), hide); g.solid(giants.ball((q * 56, 7, -14), (13, 7.5, 18), 9, 5), bone); g.solid(giants.tube([(q * 29, 46, 2), (q * 34, 26, 14), (q * 33, 6, 30)], [13, 11, 9.5], 8, 2), legs); g.solid(giants.ball((q * 34, 7.5, 44), (14.5, 8.5, 18), 10, 6), bone)
        for x in (-6, 0, 6):
            g.bar((q * 34 + x, 1.5), (q * 34 + x * 0.8, 8.5), 1.3, giants.INK, 62.4)
    tail = [(-44, 34, -96), (-74, 46, -92), (-84, 70, -84), (-72, 88, -80)]; g.solid(giants.tube(tail, [9, 7, 5, 2], 6, 2), hide)
    g.solid(giants.tube([(0, 58, -14), (0, 74, 2), (0, 86, 10)], [30, 27, 25], 9, 2), hide)                                # neck
    a = np.arange(14) * 2 * math.pi / 14; ring = np.stack([33 * np.cos(a), 62 + 9 * np.sin(a) * -0.9, 4 + 27 * np.sin(a)], 1); g.solid(giants.tube(list(ring) + [ring[0]], [5.2], 6, 1), "#2a2030")      # a collar of black rubber and spikes
    for p in ring:
        if p[2] > -8:
            n = giants.unit((p - [0, 62, 2]) * [1, 0.2, 1]); g.solid(giants.cone(p + n * 3, p + n * 15, 3.6, 4), bone, 1.0)
    g.disc(0, 42, 9.5, "#f2ae2a", 36, 12, line=1.6); g.disc(0, 42, 6.0, "#c8502a", 36.6, 5)
    head = lambda c: np.where((c[:, :1] > 2) & (c[:, 1:2] > 88), plum, np.where((np.abs(c[:, :1]) < 6.5) & (c[:, 1:2] > 84), bone, rust))  # noqa: E731
    g.solid(giants.ball((0, 98, 14), (37, 28, 26), 14, 8), head); g.solid(giants.ball((0, 66, 32), (24, 10, 21), 12, 6), bone)          # skull, lower jaw
    g.sheet([(-21, 73), (21, 73), (17, 66), (-17, 66)], "#7a1428", 52.0); g.solid(giants.ball((0, 82, 40), (22, 12, 18), 12, 6), bone)                                                                      # mouth, muzzle
    for q in (-1, 1):
        g.solid(giants.ball((q * 17, 74, 40), (12.5, 13, 15), 9, 6), bone); g.solid(giants.cone((q * 20, 66, 53), (q * 23, 87, 57), 4.8, 5), "#fff4d8", 1.2); g.solid(giants.cone((q * 8, 67, 54), (q * 8, 76, 56), 3.0, 4), "#fff4d8", 1.0)
        for i in range(3):
            g.disc(q * (13 + 4 * (i % 2)), 78 - 4 * i, 1.0, giants.INK, 57.5, 6)
    g.solid(giants.ball((0, 90, 57), (9.5, 6.5, 6), 9, 5), "#2a2030", 0); g.disc(-3, 92.5, 2.2, "#fff0d0", 63.6, 8, 0.6)
    g.solid(giants.cone((-30, 114, 8), (-52, 146, 2), 14, 5), rust); g.sheet([(-36, 118), (-28, 124), (-47, 141)], plum, 15); g.solid(giants.tube([(28, 116, 8), (43, 132, 6), (58, 122, 14), (62, 106, 20)], [12, 11, 8, 2], 6, 2), plum)      # one ear up, one ear folded
    g.disc(-17, 103, 11.5, giants.INK, 40.6, 14); g.disc(-17, 103, 9.8, "#ffe23a", 41.2, 14, lamp=True); g.disc(-16, 101, 3.9, giants.INK, 41.9, 10, 1.3); g.disc(-20.5, 107, 1.9, "#ffffff", 42.2, 7, lamp=True)
    g.disc(17, 102, 11.5, giants.INK, 40.6, 14); g.disc(17, 102, 9.8, "#d8d0c0", 41.2, 14)
    for i in range(5):
        g.disc(17 + 5.6 * math.cos(i * 1.2566 + 0.5), 102 + 5.6 * math.sin(i * 1.2566 + 0.5), 2.0, giants.INK, 41.8, 6)
    g.disc(17, 102, 2.6, "#c8502a", 41.9, 8); g.bar((-33, 121), (-5, 109), 7.5, giants.INK, 43.5, 5.0); g.bar((33, 115), (5, 109), 7.0, giants.INK, 43.5, 5.0)
    for p, q in (((-6, 124), (6, 118)), ((-3, 118), (9, 112))):              # stitches on the forehead
        g.bar(p, q, 1.5, giants.INK, 37)
    links = [(60 + 13 * i, 40 - 20 * math.sin(math.pi * (i + 0.5) / 7) * 1.0 - 2.6 * i + 4, 16 + 2 * i) for i in range(7)]
    for i, (x, y, z) in enumerate(links):                                     # the chain
        g.sheet([(x + (10 if i % 2 == 0 else 8) * math.cos(b), y + (5.5 if i % 2 == 0 else 2.6) * math.sin(b)) for b in np.arange(10) * math.pi / 5], giants.INK, z + (i % 2)); g.sheet([(x + (7.6 if i % 2 == 0 else 5.8) * math.cos(b), y + (3.4 if i % 2 == 0 else 1.0) * math.sin(b)) for b in np.arange(10) * math.pi / 5], "#d8c8a0" if i % 2 else "#8a7890", z + (i % 2) + 0.4)
    g.solid(giants.tube([(152, -4, 30), (152, 30, 30)], [7, 6], 6, 1), "#e2a62e"); return g.done(add, flat, glow)


print("  the yard dog: %d triangles, %.0f m from the line" % (dog(DOG, DOG_EYE, 1.6), np.min(np.hypot(t.P[:, 0] - DOG[0], t.P[:, 2] - DOG[2]))))
LAKES = []; rl = np.random.default_rng(15)                                   # oil stands in every hollow of the yard: from the tower you see the whole rainbow
for s, sg, w_ in [(s, sg, 1) for s in np.arange(1330, 2010, 52.0) for sg in (-1, 1)] + [(s, sg, 0) for s in np.arange(30, L, 236.0) for sg in (-1, 1)] + [(s, sg, 0) for s in np.arange(148, L, 236.0) for sg in (1, -1)]:
    for _ in range(1):
        r = rl.uniform(15, 29) if w_ else rl.uniform(12, 22); c = t.at(s) * [1, 0, 1] + tk.unit(t.right(s) * [1, 0, 1]) * sg * (rl.uniform(r + 36, r + 190) if w_ else rl.uniform(r + 34, r + 80))
        if far_from_line(c, r + 32, False) and all(np.linalg.norm(c - q[0]) > r + q[1] + 46 for q in LAKES) and np.linalg.norm(c - DOG) > 250 and len(LAKES) < 24:
            LAKES.append((c, r)); rings_of(c, r, int(s) + 7 * sg, 12, OILS, rl.uniform(0, 180), rl.uniform(0.6, 0.95))
print("  %d lakes of oil" % len(LAKES)); clear = lambda c: any(np.linalg.norm(c - q) < r + 13 for q, r in LAKES) or np.linalg.norm((c - DOG) * [1, 0, 1]) < 235  # noqa: E731
for s, sg, lat, col, k in ((948, -1, 43, "#4f9a94", 1.15), (1080, -1, 44, "#e2a62e", 1.0), (2396, -1, 46, "#d8532c", 1.3), (2452, 1, 48, "#4f9a94", 1.15), (3262, -1, 47, "#e2a62e", 1.25), (3480, 1, 50, "#d8532c", 1.2)):      # machines with nothing to do watch the race
    c = t.off(s, sg * lat, 0) * [1, 0, 1]
    if far_from_line(c, 34, False):
        machine(c, yaw_of(tk.unit((c - t.at(s - 95)) * [1, 0, 1])), col, c + tk.unit(t.right(s) * [1, 0, 1]) * sg * 26 + V(0, 38, 0), k, 9, False)
    else:
        print("  no room for the machine at s %d" % s)


def shadow(c, w, h):
    """A long evening shadow on the ground: it ends before the road."""
    ln = 0.0
    while ln < min(h * 3.6, 110.0) and far_from_line(c + SH * (ln + 12), 27, False):
        ln += 9.0
    if ln > 12:
        a, b = c - SW * w / 2, c + SW * w / 2; e = SH * ln; shades.append(facing(mf.Mesh([p * [1, 0, 1] + V(0, 0.9, 0) for p in (a, b, b * 1.0 + e - SW * w * 0.08, a + e + SW * w * 0.08)], [(0, 1, 2), (0, 2, 3)], None, [(p[0], p[2]) for p in (a, b, b + e, a + e)]), (0, 1, 0)))


for gx in np.arange(-1330, 640, 54.0):
    for gz in np.arange(-900, 1400, 54.0):
        c = V(gx + rc.uniform(-14, 14), 0, gz + rc.uniform(-14, 14)); d = np.min(np.hypot(far_[:, 0] - c[0], far_[:, 2] - c[2])); yard_in = -700 < c[0] < -30 and -330 < c[2] < 830
        if d < 46 or rc.random() < (0.24 if d < 190 else 0.42) or d > 430 or clear(c):
            continue
        kind = rc.random()
        if kind < 0.60:
            n = int(rc.integers(1, 4)); h = int(rc.integers(5, 15) * (0.75 if yard_in else 1.0)); tower(c, rc.choice([0, 90]) + rc.uniform(-12, 12), n, h, rc.uniform(5, 14), tint=1.25, far=d > 130); blocks += 1; shadow(c, 5 + n * 4.5, h * 2.3)
            if rc.random() < 0.42:
                fires.setdefault(("#ffb030", "#ff5a1c", "#ffb030", "#40e8f0")[rc.integers(4)], []).append(c + V(0, h * 2.3 + 1.4, 0))
        elif kind < 0.82:
            mound(c, rc.uniform(15, 30), rc.uniform(15, 30), rc.uniform(9, 22), seed=int(rc.integers(99)), n=10 if d < 110 else 8, rings=3 if d < 110 else 2, mat=(heap, heap, tires)[rc.integers(3)], refine=False, tint=1.2); shadow(c, 22, 14)
        else:
            for j in range(int(rc.integers(1, 4))):
                add(tin, moved(open_box(mf.box(22, 4.7 * rc.integers(1, 4), 4.6)), c[0], 0, c[2] + 5.4 * j, ry=rc.uniform(-6, 6)), PAINT[rc.integers(len(PAINT))] * 0.85, refine=False)
add(yard, mf.concat(shades), "#5a3a30", refine=False)
for col, q in fires.items():
    add(glow, octa(q, 1.5), col, refine=False)
print("  %d far towers, %d shadows" % (blocks, len(shades)))
for k, (x, z, h, a, l_) in enumerate(((-250, 420, 78, 200, 60), (-420, 640, 92, 120, 70), (-180, 160, 64, 300, 52), (-560, 130, 84, 60, 64), (150, 560, 86, 250, 66), (-820, 300, 90, 100, 60), (170, 40, 72, 285, 56), (-330, -330, 80, 20, 62))):   # cranes at work all over the yard: they turn on the beat
    c = V(x, 0, z)
    if np.min(np.hypot(t.P[:, 0] - x, t.P[:, 2] - z)) < l_ * 0.35 + 26:
        print("  crane %d stands in the way" % k); continue
    boom(c, c + V(0, h, 0), 4.2, ("#c4452e", "#e2a62e")[k % 2]); jib = [(lace, mf.concat([lattice(2.8, 3.2, l_), moved(lattice(2.8, 3.2, l_ * 0.32), ry=180)]), ("#c4452e", "#e2a62e")[k % 2]), (iron, mf.concat([mf.box(4, 5, 4).move(0, -3, 0), mf.box(5, 5, 6).move(0, -4, -l_ * 0.28), mf.beam((0, 1, 0), (0, 10, 0), 0.8), mf.beam((0, 10, 0), (0, 1, l_ * 0.85), 0.3), mf.beam((0, 1, l_ * 0.8), (0, -22, l_ * 0.8), 0.3)]), "#4a4038"), (skins, moved(painted(KINDS[k % 4], PAINT[k], 0, k % 5, sides=(1, 2)), 0, -25, l_ * 0.8), 1.0), (glow, octa([(0, 10.5, 0), (0, 2, l_)], 1.0), "#ff3a1e")]
    t.mover(t.part(jib, "swing", pivot=(x, h, z), world=True, rot=(0, a, 0), axis=(0, 1, 0), a1=34, period=32, phase=k * 5))
mound(V(-250, 0, 640), 60, 52, 44, seed=5, n=18, rings=6); mound(V(-380, 0, 380), 48, 40, 30, seed=6, n=16); mound(V(-140, 0, 330), 34, 30, 22, seed=7); mound(V(-300, 0, 300), 40, 30, 20, mat=tires, seed=8)

# =============================================================================================== rings, gold, pedals, moments
tr = [mf.concat([t._skin(np.stack([np.stack([(16.9 + 1.55 * math.cos(b)) * np.cos(q), (16.9 + 1.55 * math.cos(b)) * np.sin(q), np.full(len(q), 1.15 * math.sin(b))], 1) for b in np.arange(7) * 2 * math.pi / 6], 1), np.linspace(0, 100, len(q)), False, False, 60.0, 1.0) for q in [np.linspace(0, 2 * math.pi, 33)]])]
m = tr[0]; c = m.P[m.I].mean(1); r = np.hypot(c[:, 0], c[:, 1]); o = np.c_[c[:, :2] / r[:, None] * (r - 16.9)[:, None], c[:, 2]]; g_ = m.P[m.I]; n = np.cross(g_[:, 1] - g_[:, 0], g_[:, 2] - g_[:, 0]); bad = (n * o).sum(1) < 0; m.I[bad] = m.I[bad][:, ::-1]; m.recompute_normals()
lugs = mf.concat([moved(moved(mf.box(2.0, 1.1, 2.6), 0, 18.1, 0), rz=a) for a in np.arange(20) * 18.0]); band = facing(mf.Mesh(np.concatenate([np.stack([rr_ * np.cos(np.arange(40) * math.pi / 20), rr_ * np.sin(np.arange(40) * math.pi / 20), np.full(40, z)], 1) for rr_, z in ((16.0, -1.22), (17.1, -1.32))]), np.concatenate([[(k, (k + 1) % 40, k + 40), ((k + 1) % 40, (k + 1) % 40 + 40, k + 40)] for k in range(40)])), (0, 0, -1))
t.ring_art([(flat, m, "#3a3634"), (flat, lugs, "#2c2826"), (flat, band, "#f6ecd6"), (glow, tk.ring_pipe(15.14, 0.20, 48, 4), "#2af0ff"), (glow, octa([(16.55 * math.cos(q), 16.55 * math.sin(q), -1.5) for q in np.arange(8) * math.pi / 4], 0.62), "#2af0ff")])
sp = mf.concat([moved(mf.beam((0, 8.7, 0), (0, 11.4, 0), 1.3, 0.7), rz=a) for a in np.arange(5) * 72.0]); nuts = octa([(8.35 * math.cos(q), 8.35 * math.sin(q), -0.95) for q in np.arange(10) * math.pi / 5], 0.45)
t.gold_art([(flat, tk.ring_pipe(8.35, 0.95, 30, 6), tk.rgb("#f0b020") * 1.4), (flat, sp, tk.rgb("#d8901c") * 1.3), (glow, tk.ring_pipe(7.35, 0.18, 36, 4), "#ffd83a"), (glow, nuts, "#fff2c0"), (flat, tk.ring_pipe(11.7, 0.5, 30, 4), "#c87a18")])
q = PO + PD * 45.0; S_ = np.arange(B0, B0 + 90, 0.5); sg_ = float(S_[np.argmin([abs((q - t.at(s)) @ t.fwd(s)) for s in S_])]); t.gold(sg_, float((q - t.at(sg_)) @ t.right(sg_)), 0.0, 7.2);      # it marks the way into the train
t.gold((H_BALL + 60 + C0 + 118) / 2, -6, 13); t.gold(KR + 66, 15, 6); t.gold(LO + 107, -8, 11.5); t.gold(RM + 90, -7, 12.5); t.gold(RD - 114, -14, 9)
for s in (100, C0 + 74, B0 + 150, EX + 62, AL + 60, RV + 32, RD - 34):
    t.pedals(s)
t.warp(H_STACK + 20, 150); t.moment(GT - 4, "hz_crusher", "PAST THE GUARDS"); t.moment(HC - 16, "hz_crusher", "THROUGH THE CRUSHER"); t.moment(EX + 2, "hz_magnet", "TOP OF THE HEAP"); t.moment(PA + 2, "hz_gust", "LAST FLIGHT"); t.moment(PN, "hz_sluice", "OVER THE FURNACE")


# =============================================================================================== build
MEDALS = dict(bronze=84.5, silver=76.0, gold=68.0, raceGold=232.0)      # seconds, all runs of 22 Dec: gold = strong pilot's best lap - 1 %, silver 1.12 x gold, bronze 1.25 x gold (as on SOUNDHOLE); race: strong pilot + 2 %
memo = os.path.join(tk.STAGE, t.slug, "look.json")


def medals():
    """Measured medal times instead of the kit's guess from the lap length."""
    if MEDALS:
        path = os.path.join(t.out, "track.json"); d = json.load(open(path)); m = dict(MEDALS); d["raceGold"] = m.pop("raceGold"); d["medals"] = m; json.dump(d, open(path, "w"), separators=(",", ":"))


def backs():
    """Which lines of this file made surfaces the pilot sees from behind (they are holes in the game), and which stand too near or before the soft wall."""
    one = [it for it in t.items if it.mat.kind != "beam"]; T = np.concatenate([it.mesh.P[it.mesh.I] for it in one]).astype(np.float32); who = np.concatenate([np.full(it.mesh.nt, k) for k, it in enumerate(one)]); b = tk.BVH(T); n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); hits = {}
    for s in np.arange(0, L, 8.0):
        F = t.frame(s); d = rng.normal(size=(2500, 3)); d[:, 2] = np.abs(d[:, 2]) + 0.4; d = tk.unit(d @ F.T); o = np.repeat((t.off(s, rng.uniform(-6, 6), rng.uniform(-5, 5)))[None], len(d), 0); _, tri, _, _ = b.intersect(o, d, 600.0); g = tri >= 0; g[g] = (n[tri[g]] * d[g]).sum(1) > 0
        for k in who[tri[g]]:
            if one[k].mat.kind in ("paint", "gloss", "glow"):
                e = hits.setdefault((LINE[id(one[k])], one[k].mat.name), [0, s, s]); e[0] += 1; e[2] = s
    for k, v in sorted(hits.items(), key=lambda q: -q[1][0])[:26]:
        print("  back of line %d (%s): %d rays, s %.0f to %.0f" % (*k, *v))
    one = [it for it in t.items if not it.soft]; T = np.concatenate([it.mesh.P[it.mesh.I] for it in one]).astype(np.float32); who = np.concatenate([np.full(it.mesh.nt, LINE[id(it)]) for it in one]); b = tk.BVH(T); hits = {}; a = np.arange(24) * math.pi / 12; GS = t.gate_s()
    for s in np.arange(0, L, 3.0):
        F = t.frame(s); d = (F[:, 0][None] * np.cos(a)[:, None] + F[:, 1][None] * np.sin(a)[:, None]); r, tri, _, _ = b.intersect(np.repeat(t.at(s)[None], 24, 0), d, 80.0); need = t.radius_at(s) + 0.9 if np.min(np.abs(GS - s)) < 2 else 7.0; w = t._wall_at(s)
        for k in np.flatnonzero(tri >= 0):
            lim = 0.0
            if w is not None:
                lim = w["r"] if w["r"] > 0 else min(w["x1"] / math.cos(a[k]) if math.cos(a[k]) > 1e-6 else w["x0"] / math.cos(a[k]) if math.cos(a[k]) < -1e-6 else 1e9, w["y1"] / math.sin(a[k]) if math.sin(a[k]) > 1e-6 else w["y0"] / math.sin(a[k]) if math.sin(a[k]) < -1e-6 else 1e9); lim = lim - 2.5 if lim < 70 else 0
            for why, m_ in (("close", need), ("in front of the soft wall", lim)):
                if r[k] < m_:
                    e = hits.setdefault((why, int(who[tri[k]])), [99.0, s, s, 0.0]); e[2] = s; e[0], e[3] = (r[k], math.degrees(a[k])) if r[k] < e[0] else (e[0], e[3])
    for k, v in sorted(hits.items(), key=lambda q: q[1][1]):
        print("  %s: line %d at %.1f m, s %.0f to %.0f, direction %.0f" % (*k, v[0], v[1], v[2], v[3]))


if __name__ == "__main__":
    if "--count" in sys.argv or "--backs" in sys.argv:                       # quick looks at the raw scene: no bake, no lock
        by, bm = {}, {}
        for it in t.items:
            by[LINE[id(it)]] = by.get(LINE[id(it)], 0) + it.mesh.nt; bm[it.mat.name] = bm.get(it.mat.name, 0) + it.mesh.nt
        print("  %d triangles, moving %d;" % (sum(by.values()), sum(q.nt for p in t._parts() for _, q in p.meshes)), ", ".join("line %d: %d" % q for q in sorted(by.items(), key=lambda q: -q[1])[:24])); print("  ", bm)
        if "--backs" in sys.argv:
            backs(); t.check()
        sys.exit()
    if "--look" in sys.argv:
        q = json.load(open(memo)); t._still, t.gate_ids, t.gold_ids = q["still"], q["gate"], q["gold"]
        for p, c in zip(t._parts(), q["parts"]):
            p.chunks = c
    else:
        t.roof = 158.0                                                             # the dog and the towers stand taller; the map's height stays as it was
        t.build(triangles=147000); json.dump(dict(still=t._still, gate=t.gate_ids, gold=t.gold_ids, parts=[p.chunks for p in t._parts()]), open(memo, "w")); medals()
    if "--shots" in sys.argv:
        for q in sys.argv[sys.argv.index("--shots") + 1].split(","):
            s, _, a = q.partition(":"); s = float(s); lat, up = (float(x) for x in (a.split("/") if a else (0, 0))); t.shot("s%04d%s" % (s, "x" if a else ""), t.off(s, lat, 0.9 + up), t.at(s + 28), 76, s / 46, 960, 640)
    if "--fly" in sys.argv:
        t.fly(28, W=960, H=640)
    if "--over" in sys.argv:
        t.overview(1200, 800)
    if "--look" not in sys.argv:
        ok = t.check()
        if "--install" in sys.argv:
            t.install() if ok else print("  NOT INSTALLED")
