"""UNDERPASS: the storm drains of a drowned city, and somebody lives, paints and plays down here. RECORD 2, track 1 (hardcore, 170 BPM).
    ./run.sh build_underpass.py --fast --fly | --fly | --install          --shots 330,790 (single pictures from the pilot's eye)
    no lock needed:  --line (the line and its plan)   --look --shots 330,790 (pictures of the last build; the builder must not have changed since)

World: x east, z north, the flood stands at y = 0 and everything below it is drains. Light code: sodium orange = straight on, mint = a bend.
The giant moth in the cistern is painted across the whole forest of columns: it only fits together from the hole behind the waterfall.
Pictures and textures are painted in underpass_art.py."""
import json
import math
import os
import sys

import numpy as np

import trackkit as tk
from trackkit import V, mf, moved
from mapforge import prims

import underpass_art as art
from underpass_art import ACID, BONE, COBALT, INK, MINT, ORANGE, PINK, SODIUM, VIOLET

t = tk.Track("underpass", "UNDERPASS", song="underpass", bpm=170, tagline="somebody lives down here, and they paint", far=1000)
rng = np.random.default_rng(1970)

# =============================================================================================== the line
TOP, DRAIN, WATER = 17.0, -16.0, -80.0
CLIMB = 104.0                                                                # how far the shaft lifts you
BA, BR, BT, WEAVE = 44.0, 125.0, 60.0, 38.0                                             # the bulge that the shortcut pipe skips; the weave through the columns
pen = t.pen(0, TOP, 0, heading=0)


def dive(run, fall, R=54.0):
    """A drop with round shoulders: an arc down, a slope, an arc back to level."""
    lo, hi = 0.05, 0.80
    for _ in range(40):
        q = (lo + hi) / 2; lo, hi = (q, hi) if 2 * R * (1 - math.cos(q)) + (run - 2 * R * math.sin(q)) * math.tan(q) < fall else (lo, q)
    a, x = R * math.sin(q), np.linspace(0, run, int(run / 7) + 1); y = np.where(x < a, R - np.sqrt(np.maximum(R * R - x * x, 0)), np.where(x > run - a, fall - R + np.sqrt(np.maximum(R * R - (run - x) ** 2, 0)), R * (1 - math.cos(q)) + (x - a) * math.tan(q))); print("  a drop of %.0f m at %.0f degrees" % (fall, math.degrees(q)))
    for u, v in zip(np.diff(x), np.diff(y)):
        pen.straight(float(u), -float(v))
    return pen


pen.straight(205, 0).mark("eye").straight(12, -3).straight(48, -30).mark("drain").arc(62, 90, 0).mark("jets").straight(96, 0).mark("bulge")
pen.arc(BR, -BA, 0).arc(BT, 2 * BA, 0).arc(BR, -BA, 0).mark("bulge_end").straight(44, 0).mark("hall").straight(186, 0).mark("hall_end").arc(70, 90, -3).mark("throat").straight(66, 0).mark("curtain")
pen.straight(20, 0); dive(98, 49).mark("low").straight(42, 0).mark("weave").arc(80, -WEAVE, 0).arc(80, 2 * WEAVE, 0).arc(80, -WEAVE, 0).mark("weave_end").straight(46, 0).mark("portal")
pen.straight(26, 3).mark("station").straight(126, 5).mark("station_end").arc(75, 45, 2).mark("tubes").straight(196, 0).mark("tubes_end")
pen.straight(70, 1).mark("shaft").arc(50, 405, CLIMB).mark("shaft_end").straight(130, 5).mark("mouth"); dive(84, 33).mark("basin").go(0, TOP, -330, heading=0, r=72).mark("canal").straight(330, TOP - pen.y)
pen.pts.pop()
t.line(pen)
S, L = t.s, t.length
B0, B1 = S("bulge"), S("bulge_end")
t.gates = [92, 192, 318, B0 + 10, B1 - 15, S("hall") + 4, S("hall") + 107, S("hall_end") + 16, S("throat") - 8, S("curtain") - 11, S("curtain") + 76, S("weave") + 92, S("weave_end") + 24, S("portal") + 52, S("tubes") - 14,
           S("tubes_end") + 32, S("shaft") + 30, S("shaft") + 92, S("shaft") + 154, S("shaft") + 262, S("shaft") + 345, S("mouth") - 8, S("basin") + 72, S("basin") + 222, S("canal") - 56, S("canal") + 34, S("canal") + 134, L - 96]
t.radius(180, S("hall") - 20, 10.5); t.radius(S("hall") - 19, S("hall_end") - 8, 12.0); t.radius(S("hall_end") - 7, S("curtain") + 4, 10.5); t.radius(S("curtain") + 5, S("portal") - 6, 13.5); t.radius(S("portal") - 5, S("station") + 5, 10.5); t.radius(S("station") + 6, S("tubes_end") - 2, 12.5); t.radius(S("tubes_end") - 1, S("shaft") - 30, 10.5); t.radius(S("shaft") - 29, S("shaft_end") + 30, 11.7); t.radius(S("shaft_end") + 31, S("mouth") + 6, 10.5)
if "--line" in sys.argv:
    t.plan(); sys.exit()

# =============================================================================================== air, sky, materials
SKY = os.path.join(tk.STAGE, t.slug, "sky-%s.png" % art.rev(art.sky))
if not os.path.exists(SKY):
    art.sky(SKY)
t.sky("#0d0b18", "#b0502c", "#120c12", light=0.55, floor=(0.022, 0.026, 0.032), panorama=SKY); t.fog("#1c1420", 0.0012); t.sun(285, 16, "#ff9a5a", 0.42, glow=0.0)
t.racers_light("#8a7a78", "#7a6660", "#3a5a54", 0.7); t.ground_y = WATER + 0.5; t.cell = 230.0; t.exposure = 1.4; t.par = 41.0          # the pace the game expects of record 2


def M(name, gen, **k):
    fn = gen if callable(gen) else None; return t.mat(name, gen, **k, **(dict(rev=art.rev(fn)) if fn else {}))


brick = M("brick", art.wet_brick, tile=8.0, size=1024, relief=0.5); slab = M("slab", art.slab, tile=9.0, relief=0.5); tiles = M("tiles", art.tiles, tile=4.8, relief=0.0); flat = M("flat", art.flat_paint, tile=9.0, size=256, relief=0.0)
rust = t.mat("rust", "rusted_metal", tile=5.0, color="#8d8a84", rust="#8a4420", rust_amount=0.5); water = M("water", art.black_water, tile=26.0, size=1024, relief=0.0); front = M("front", art.front, tile=20.0, size=1024, relief=0.0); eel = M("eel", art.eel_body, kind="cut", tile=8.0, relief=0.0)
lace = M("lace", art.holes, kind="cut", tile=8.0, relief=0.0); pics = M("pics", art.pictures, kind="cut", tile=art.PM, size=art.SIZE, relief=0.0); glow = t.mat("glow", kind="glow", emit=1.3); haze = t.mat("haze", kind="beam")
neon = tk.Mat(); neon.name, neon.kind, neon.m, neon.emit = "neon", "glow", pics.m, 0.5                                  # the same pictures, shining by themselves on moving things
for q in t.mats.values():                                                     # unshaded materials never read roughness or occlusion: leave those maps out (half the memory)
    if q.m.unshaded and q.m.gen:
        q.m.textures = lambda f=q.m.textures: {k: v for k, v in f().items() if k != "orm"}


LINE, HELPERS = {}, ("paint", "bar", "pipe", "strip", "place", "put_at", "shine")
VIS = 0.0                                                                    # how far the section now being built can be seen (tunnels hide each other)


def add(mat, mesh, tint=None, **k):
    if VIS:
        k.setdefault("vis", VIS)
    n = len(t.items); t.add(mat, mesh, tint=tint, **k); f = sys._getframe(1); f = f.f_back if f.f_code.co_name in HELPERS else f
    for it in t.items[n:]:
        LINE[id(it)] = f.f_lineno


def paint(mesh, tint=1.0, **k):
    """Fluorescent paint: shines by itself, no lamp needed."""
    add(pics, mesh, tint, bake=False, **k)


# =============================================================================================== props
def cbox(w, h, d, bevel=0.0):
    return mf.box(w, h, d, bevel).move(0, -h / 2, 0)


def veil(x, z, half, y0, y1, a, yaw=0.0, flare=1.0):
    """An upright sheet of light or water whose sides fade to nothing. a = how solid its middle is, at the bottom and the top."""
    c, s_ = math.cos(math.radians(yaw)), math.sin(math.radians(yaw)); a = (a, a) if np.ndim(a) == 0 else a; P, A = [], []
    for y, w, k in ((y0, half * flare, a[0]), (y1, half, a[1])):
        for q in (-1, -0.45, 0.45, 1):
            P.append((x + q * w * c, y, z + q * w * s_)); A.append(k if abs(q) < 1 else 0.0)
    m = mf.Mesh(P, [(i + a_, i + b_, i + c_) for i in range(3) for a_, b_, c_ in ((0, 1, 5), (0, 5, 4))], [(-s_, 0, c)] * 8); m.C[:, 3] = np.float32(A); return m


def shaft_of(x, z, half, y0, y1, a, flare=1.6, n=3):
    """A soft column of light seen from any side."""
    return mf.concat([veil(x, z, half, y0, y1, a, 180.0 * k / n + 17, flare) for k in range(n)])


def octa(points, r):
    """Many bulbs as one mesh: eight triangles each."""
    P = np.asarray(points, float).reshape(-1, 3); q = np.array([(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)], float); f = np.array([(0, 2, 4), (4, 2, 1), (1, 2, 5), (5, 2, 0), (4, 3, 0), (1, 3, 4), (5, 3, 1), (0, 3, 5)])
    X = (P[:, None] + q[None] * (np.broadcast_to(np.asarray(r, float).reshape(-1, 1, 1), (len(P), 1, 1)))).reshape(-1, 3); m = mf.Mesh(X, (f[None] + 6 * np.arange(len(P))[:, None, None]).reshape(-1, 3), np.tile(q, (len(P), 1)), np.zeros((len(X), 2)))
    g = m.P[m.I]; n = np.cross(g[:, 1] - g[:, 0], g[:, 2] - g[:, 0]); bad = (n * (g.mean(1) - np.repeat(P, 8, 0))).sum(1) < 0; m.I[bad] = m.I[bad][:, ::-1]
    return m


def facing(m, d):
    """Turns every triangle toward direction d."""
    g = m.P[m.I]; n = np.cross(g[:, 1] - g[:, 0], g[:, 2] - g[:, 0]); bad = n @ np.asarray(d, float) < 0; m.I[bad] = m.I[bad][:, ::-1]; m.recompute_normals(); return m


def plate(poly, z=0.0, holes=(), front=-1, depth=0.0):
    """A flat cut-out in the xy plane that faces the pilot (-z); depth gives it an edge."""
    pts, tri = prims.triangulate([tuple(map(float, q)) for q in poly], [[tuple(map(float, q)) for q in h] for h in holes]); pts = np.asarray(pts, float)
    m = facing(mf.Mesh(np.c_[pts, np.full(len(pts), z)], tri, np.tile([0, 0, float(front)], (len(pts), 1)), pts.copy()), (0, 0, front)); m.UV = np.float32(m.P[:, :2])
    return m if depth <= 0 else mf.concat([m, edges(poly, depth, z + 0.01)] + [edges(h, depth, z + 0.01, True) for h in holes])


def pic(name, w, h, cx=0.0, cy=0.0, flip=False, nx=1, ny=1):
    """A picture from the sheet, upright, facing -z, middle at (cx, cy)."""
    u0, v0, u1, v1 = art.cell(name); u0, u1 = (u1, u0) if flip else (u0, u1); X, Y = np.meshgrid(np.linspace(0, 1, nx + 1), np.linspace(0, 1, ny + 1), indexing="ij"); X, Y = X.reshape(-1), Y.reshape(-1)
    return facing(mf.Mesh(np.stack([cx + (X - 0.5) * w, cy + (Y - 0.5) * h, 0 * X], 1), prims._grid_indices(nx, ny), np.tile([0, 0, -1.0], (len(X), 1)), np.stack([u0 + X * (u1 - u0), v0 + Y * (v1 - v0)], 1)), (0, 0, -1))


def pair(name, w, h, cy=0.0):
    """A picture and its mirror image: whole creatures from half a drawing (body on the middle line)."""
    return mf.concat([pic(name, w, h, w / 2, cy), pic(name, w, h, -w / 2, cy, flip=True)])


def facade(m):
    """Triangles of a box without its bottom."""
    n = m.face_normals(); m.I = m.I[n[:, 1] > -0.9]; return m


def sq(x, y, w, h=None):
    h = w if h is None else h; return [(x - w / 2, y - h / 2), (x + w / 2, y - h / 2), (x + w / 2, y + h / 2), (x - w / 2, y + h / 2)]


def ngon(x, y, r, n=6):
    a = (np.arange(n) + 0.5) * 2 * math.pi / n; return np.stack([x + r * np.cos(a), y + r * np.sin(a)], 1)


def wire(q, r=0.1):
    """A thin three-sided cable."""
    m = mf.tube(q, r, 3, False); q = np.asarray(q, float); g = m.P[m.I].astype(float); c = g.mean(1); k = np.argmin(((c[:, None] - (q[:-1] + q[1:])[None] / 2) ** 2).sum(2), 1); d = tk.unit(q[k + 1] - q[k]); v = c - q[k]; v -= d * (v * d).sum(1)[:, None]; n = np.cross(g[:, 1] - g[:, 0], g[:, 2] - g[:, 0]); bad = (n * v).sum(1) < 0; m.I[bad] = m.I[bad][:, ::-1]; return m


def edges(loop, depth, z0=0.0, hole=False):
    """The rim of a cut-out plate: faces away from the plate, or into the hole."""
    q = np.asarray(loop, float); n = len(q); j = (np.arange(n) + 1) % n; i = np.arange(n); m = mf.Mesh(np.concatenate([np.c_[q, np.full(n, z0)], np.c_[q, np.full(n, z0 + depth)]]), np.concatenate([np.stack([i, j, i + n], 1), np.stack([j, j + n, i + n], 1)])); g = m.P[m.I]; w = np.cross(g[:, 1] - g[:, 0], g[:, 2] - g[:, 0]); c = q.mean(0); bad = ((g.mean(1)[:, :2] - c) * w[:, :2]).sum(1) * (-1 if hole else 1) < 0; m.I[bad] = m.I[bad][:, ::-1]
    m = m.flat(); m.recompute_normals(); u = np.abs(m.N); m.UV = np.float32(np.where(u[:, :1] > u[:, 1:2], m.P[:, [2, 1]], m.P[:, [0, 2]])); return m


def drop(m, mask):
    """The mesh without the triangles in mask."""
    m = m.copy(); m.I = m.I[~mask]; return m


def carve(m, hole, rounds=3):
    """Opens a hole of any shape in a mesh: triangles on its edge are split until the edge is smooth, those inside are dropped."""
    P, N, UV, C, I = (np.asarray(q, float) for q in (m.P, m.N, m.UV, m.C, m.I)); I = I.astype(np.int64)
    for r in range(rounds + 1):
        q = np.stack([P[I[:, 0]], P[I[:, 1]], P[I[:, 2]], P[I].mean(1), (P[I[:, 0]] + P[I[:, 1]]) / 2, (P[I[:, 1]] + P[I[:, 2]]) / 2, (P[I[:, 2]] + P[I[:, 0]]) / 2], 1); h = np.asarray(hole(q.reshape(-1, 3))).reshape(-1, 7); c = h.sum(1); mixed = (c > 0) & (c < 7)
        if r == rounds:
            I = I[~h[:, 3]]; break
        J = I[mixed]; a, b, d = J[:, 0], J[:, 1], J[:, 2]; k = len(P); n = len(J); mid = lambda A: np.concatenate([(A[a] + A[b]) / 2, (A[b] + A[d]) / 2, (A[d] + A[a]) / 2])  # noqa: E731,B023
        P, N, UV, C = (np.concatenate([A, mid(A)]) for A in (P, N, UV, C)); ab, bd, da = k + np.arange(n), k + n + np.arange(n), k + 2 * n + np.arange(n); I = np.concatenate([I[c == 0], np.stack([a, ab, da], 1), np.stack([ab, b, bd], 1), np.stack([da, bd, d], 1), np.stack([ab, bd, da], 1)])
    out = mf.Mesh(P, I, tk.unit(N), UV); out.C[:] = np.float32(C); return tk.compact(out)


def local(P, s0, s1):
    """(s, lat, vert) of world points near this stretch of the line."""
    q = np.arange(s0, s1, 1.0); C, F, U, Rt = t.at(q), t.fwd(q), t.up(q), t.right(q); k = np.concatenate([np.argmin(((P[i:i + 4000, None] - C[None]) ** 2).sum(2), 1) for i in range(0, len(P), 4000)]); d = P - C[k]
    return q[k], (d * Rt[k]).sum(1), (d * U[k]).sum(1)


def reach_of(prof, a):
    """Distance from the middle to the wall of a cross-section in direction a (radians, 0 = right, counterclockwise)."""
    q = np.asarray(prof, float); b = np.unwrap(np.arctan2(q[:, 1], q[:, 0])); r = np.hypot(q[:, 0], q[:, 1]); return np.interp((np.asarray(a, float) - b[0]) % (2 * math.pi) + b[0], np.append(b, b[0] + 2 * math.pi), np.append(r, r[0]))


def onwall(prof, deg, inset=0.0):
    a = np.radians(np.asarray(deg, float)); r = reach_of(prof, a) - inset; return np.stack([r * np.cos(a), r * np.sin(a)], -1)


def inside(prof, lat, vert, grow=0.0):
    return np.hypot(lat, vert) < reach_of(prof, np.arctan2(vert, lat)) + grow


def rib(prof, thick=0.6, depth=1.2):
    """A raised ring of masonry round a tunnel: its face and its inner side."""
    q = np.asarray(prof, float); r = np.hypot(q[:, 0], q[:, 1])[:, None]; a, b = q * (1 + 0.04), q * (1 - thick / r); n = len(q); i = np.arange(n); j = (i + 1) % n; z = lambda p, k: np.c_[p, np.full(n, k)]  # noqa: E731
    face = facing(mf.Mesh(np.concatenate([z(a, -depth / 2), z(b, -depth / 2)]), np.concatenate([np.stack([i, j, i + n], 1), np.stack([j, j + n, i + n], 1)]), np.tile([0, 0, -1.0], (2 * n, 1)), np.concatenate([a, b])), (0, 0, -1)); face.UV = np.float32(face.P[:, :2])
    u = np.concatenate([[0], np.cumsum(np.linalg.norm(np.roll(b, -1, 0) - b, axis=1))])[:n]; m = mf.Mesh(np.concatenate([z(b, -depth / 2), z(b, depth / 2)]), np.concatenate([np.stack([i, j, i + n], 1), np.stack([j, j + n, i + n], 1)]), np.concatenate([np.c_[-b / np.hypot(b[:, 0], b[:, 1])[:, None], 0 * i]] * 2), np.concatenate([np.stack([u, 0 * u], 1), np.stack([u, 0 * u + depth], 1)]))
    g = m.P[m.I]; nn = np.cross(g[:, 1] - g[:, 0], g[:, 2] - g[:, 0]); bad = (nn[:, :2] * g.mean(1)[:, :2]).sum(1) > 0; m.I[bad] = m.I[bad][:, ::-1]; return mf.concat([face, m])


def bar(mat, s0, s1, lat, vert, w, h, tint, step=8):
    add(mat, mf.concat([t.loft(s0, s1, sq(lat, vert, w, h), step=step), t.put(plate(sq(lat, vert, w, h)), s0), t.put(plate(sq(lat, vert, w, h), front=1), s1)]), tint, refine=False)


def pipe(s0, s1, lat, vert, r, tint, mat=None, n=6):
    add(mat or rust, t.loft(s0, s1, ngon(lat, vert, r, n), step=8), tint, refine=False)


def strip(s0, s1, lat, vert, h, kind, tint, step=6):
    """A strip of railing, grate, chain-link or ladder along the line, standing up."""
    m = t.loft(s0, s1, [(lat, vert), (lat, vert + h)], step=step, closed=False); k = art.STRIP[kind]; m.UV[:, 1] = np.float32(k * 2 + 0.03 + m.UV[:, 1] / h * 1.94); m.UV[:, 0] *= 2.0 / h; add(lace, m, tint, refine=False)


def beamline(a, b, r):
    return mf.tube([a, b], r, 5, False)


def shine(s0, s1, vert, col, w=2.4, step=2.6, lat=0.0, keep=0.75, k=0.55):
    """The light of the lamps lying on black water: a broken ladder of dashes."""
    c, m = tk.rgb(col) * k, []
    for s in np.arange(s0, s1, step):
        if rng.random() < keep:
            a, b = w * rng.uniform(0.35, 1.0), rng.uniform(0.10, 0.26); x = lat + rng.uniform(-0.5, 0.5) * w; m.append(facing(mf.Mesh([(x - a, 0, 0), (x, 0, -b), (x + a, 0, 0.1), (x, 0, b)], [(0, 1, 2), (0, 2, 3)]), (0, 1, 0)).transform(_frame(s, vert)))
    if m:
        add(glow, mf.concat(m), c, refine=False, soft=True)


def _frame(s, vert):
    F = np.eye(4); F[:3, :3] = t.frame(s); F[:3, 3] = t.off(s, 0, vert); return F


chase = [[], [], [], []]                                                     # lamps that run ahead of you, one group a beat
S_OUT = []                                                                   # sodium lamps already placed


def sodium(s, prof=None, vert=11.6, level=1.0, w=3.0, col=SODIUM, reach=36, lat=0.0, at=11.0, tube=True):
    """The lamp over the line: housing, burning tube, light, and a bulb that joins the chase."""
    add(rust, t.put(cbox(w + 0.7, 0.5, 1.1), s, lat, vert + 0.35), "#7d7468", refine=False)
    if tube:
        add(glow, t.put(cbox(w, 0.26, 0.5), s, lat, vert), col, refine=False)
    t.lamp(t.off(s, lat, vert - 1.2), col, level=level, at=at, reach=reach); S_OUT.append(s)


def runner(P, r=0.3):
    for k, p in enumerate(np.asarray(P, float)):
        chase[k % 4].append((*p, r))


# =============================================================================================== cross-sections
a_ = np.radians(np.arange(0, 181, 22.5)); EGG = np.concatenate([np.stack([12.5 * np.cos(a_), 1.0 + 12.5 * np.sin(a_)], 1), [(-12.1, -3.4), (-10.7, -7.4), (-8.3, -10.8), (-4.9, -13.2), (4.9, -13.2), (8.3, -10.8), (10.7, -7.4), (12.1, -3.4)]])
FINE = np.stack([np.interp(np.linspace(0, len(EGG), 40, endpoint=False), np.arange(len(EGG) + 1), np.append(EGG[:, k], EGG[0, k])) for k in (0, 1)], 1)
RIB = rib(EGG, 0.55, 1.3)


def drain(s0, s1, tint=1.0, ribs=13.0, cut=None, prof=EGG, step=5.0, rib_tint="#a89a94", stream=True):
    """One stretch of egg-shaped brick tunnel with ribs and a black stream."""
    m = t.loft(s0, s1, prof, step=step, inside=True)
    if cut is not None:
        m = carve(m, cut, 2)
    add(brick, m, tint)
    for s in np.arange(s0 + ribs / 2, s1 - 1, ribs):
        q = t.put(RIB, s)
        if cut is not None:
            q = drop(q, cut(q.P[q.I].mean(1).astype(float)))
        add(slab, q, rib_tint, refine=False)
    if stream:
        add(water, t.loft(s0, s1, [(-4.6, -12.7), (4.6, -12.7)], step=10, closed=False), 1.5)


def roomlet(s, side, kind, w=7.6, h=5.4, lat=11.75, vert=0.6, level=1.0):
    """A hole in the wall with somebody's room behind it."""
    lay = lambda m, dx=0.0: t.put(m, s, side * (lat - dx), vert, ry=90 * side)  # noqa: E731
    paint(lay(pic("room%d" % kind, w, h)), 1.15); add(slab, lay(mf.concat([cbox(w + 1.4, 0.7, 0.9).move(0, h / 2 + 0.3, 0), cbox(w + 1.4, 0.7, 1.5).move(0, -h / 2 - 0.3, -0.2), cbox(0.7, h, 0.9).move(-w / 2 - 0.3, 0, 0), cbox(0.7, h, 0.9).move(w / 2 + 0.3, 0, 0)])), "#c0b0a0", refine=False)
    col = ("#ffb060", "#7affd8", "#ff8ab8", "#ffd070")[kind]; t.lamp(t.off(s, side * (lat - 4.0), vert), col, level=level, at=6, reach=24)


# =============================================================================================== 1. the flooded street and the broken overpass
HZ = 205.0                                                                   # the headwall with the eye
outer = lambda s: (s - S("mouth")) % L < (S("eye") - S("mouth")) % L  # noqa: E731


def away(p, need):
    """True when a point (seen from above) stands at least `need` meters from the outdoor part of the line."""
    q = t.P[[k for k in range(0, t.n, 3) if outer(k)]] if not hasattr(away, "q") else away.q; away.q = q; return np.min(np.hypot(q[:, 0] - p[0], q[:, 2] - p[2])) >= need


xs, zs = np.concatenate([np.arange(-420, -60, 60.0), np.arange(-60, 61, 15.0), np.arange(90, 331, 40.0)]), np.append(np.arange(-760, HZ - 10, 26.0), HZ); X, Z = np.meshgrid(xs, zs, indexing="ij"); P = np.stack([X, 0 * X, Z], -1).reshape(-1, 3)
add(water, facing(mf.Mesh(P, prims._grid_indices(len(xs) - 1, len(zs) - 1), np.tile([0, 1.0, 0], (len(P), 1)), P[:, [0, 2]]), (0, 1, 0)), 1.25, refine=False)


def fronted(w, h, d, nx, seed):
    """The four walls of a house: the printed front laid so that its windows fall where the lit ones hang."""
    m = facade(mf.box(w, h, d)); T = m.P[m.I].astype(float); n = m.face_normals(); P, U, I = [], [], []
    for q, e in zip(T, n):
        if e[1] > 0.9:
            uv = np.stack([q[:, 0] * 0.05, 0 * q[:, 0] + 0.15 + 0.001 * q[:, 2]], 1)
        else:
            u = (q[:, 0] + w / 2) / w * nx if abs(e[2]) > 0.5 else (q[:, 2] + d / 2) / d * max(1, round(d / 4.6)); uv = np.stack([u / 4 * 20.0 + 5.0 * (seed % 4) + (10.0 if e[2] > 0.5 else 0.0), ((q[:, 1] - 6.0) / 5.2 / 4) * 20.0 + 5.0 * (seed // 4 % 4)], 1)
        I.append((len(P), len(P) + 1, len(P) + 2)); P += list(q); U += list(uv)
    r = mf.Mesh(np.array(P), np.array(I), np.repeat(n, 3, 0), np.array(U)); return r


def house(w, h, d, seed):
    """A drowned house, front toward -z, standing in the flood: walls, ledges, windows (a few lit), something on the roof."""
    r = np.random.default_rng(seed); col = ("#ff9478", "#7fd6c4", "#ffc862", "#b094f0", "#ff86a8", "#9ed07a", "#f0b088")[seed * 3 % 7]; out = [(front, fronted(w, h, d, max(2, int(w / 4.4)), seed), np.asarray(tk.rgb(col)[:3]) * 1.5)]; top = [mf.box(w + 0.9, 0.9, d + 0.9).move(0, h - 0.2, 0), mf.box(w + 0.5, 0.5, d + 0.5).move(0, 4.2, 0)]
    nx, ny = max(2, int(w / 4.4)), int((h - 6) / 5.2); z = -d / 2 - 0.12; lit = []
    for j in range(ny):
        for i in range(nx):
            x, y = (i + 0.5) / nx * w - w / 2, 8.6 + j * 5.2
            if r.random() < 0.24:
                lit.append(pic("win%d" % r.integers(4), 2.5, 3.3, x, y).move(0, 0, z))
            else:
                r.random()                                                    # dark windows are part of the print now
    if r.random() < 0.5:                                                     # a water tank on legs
        x = r.uniform(-w / 4, w / 4); out.append((rust, mf.concat([mf.cylinder(2.0, 3.4, 9).move(x, h + 2.4, 0), mf.cone(2.3, 1.4, 9).move(x, h + 5.8, 0)] + [mf.box(0.3, 2.6, 0.3).move(x + a, h, b) for a, b in ((-1.3, -1.3), (1.3, -1.3), (1.3, 1.3), (-1.3, 1.3))]), "#b0a090"))
    else:
        out.append((rust, mf.concat([mf.box(0.16, 7, 0.16).move(w / 4, h, 0), mf.box(2.6, 0.12, 0.12).move(w / 4, h + 6.2, 0), mf.box(1.8, 0.12, 0.12).move(w / 4, h + 5.2, 0)]), "#5a5450"))
    out += [(slab, mf.concat(top), "#e8dcc8")]
    if seed < 100 and seed % 3 == 1:                                          # some houses look back at you, mouth in the flood
        e = min(5.6, w * 0.27); lit = [q for q in lit if q.P[:, 1].max() < 4 or q.P[:, 1].min() > 16.6]; lit += [pic("heye%d" % (seed // 3 % 2), e, e, sx * w * 0.23, 13.6, flip=False).move(0, 0, z - 0.35) for sx in (-1, 1)] + [pic("hmouth%d" % (seed // 3 % 2), w * 0.66, w * 0.27, 0, 3.4 + w * 0.135).move(0, 0, z - 0.3)]
    return out, lit


def place(rows, lit, p, yaw, dim=1.0):
    for mat, m, c in rows:
        add(mat, moved(m, *p, ry=yaw), (tk.rgb(c) if isinstance(c, str) else c) * dim)
    if lit:
        paint(moved(mf.concat(lit), *p, ry=yaw), 1.0)


k = 0
for side in (-1, 1):
    s = S("basin") + 26.0
    while s < L + 176:
        w, h, d = rng.uniform(15, 25), rng.uniform(24, 50), 15.0; canal = s > S("canal") - 20; lat = (39 if canal else 31) + d / 2 + rng.uniform(0, 2.5); c = t.at(s) + t.right(s) * side * lat; f = t.fwd(s); yaw = math.degrees(math.atan2(f[0], f[2])) + 90 * side; k += 1
        if away(c, lat - 4) and away(c + t.fwd(s) * w / 2, lat - 7) and away(c - t.fwd(s) * w / 2, lat - 7):
            place(*house(w, h, d, k), (c[0], -3.0, c[2]), yaw, 1.25 if canal else 1.0)
            if canal:                                                         # the street hangs in shade: every house gets a light at its foot, each its own color
                q = c - t.right(s) * side * (d / 2 + 6.5); t.lamp((q[0], 9.0, q[2]), ("#ffb060", "#7affd8", "#ff8ab8", "#ffd070", "#b8a0ff")[k % 5], level=0.8, at=9, reach=34, aim=(c[0], 16.0, c[2]), half=85)
        s += w + rng.uniform(0.4, 5.0)
for k in range(34):                                                          # a second, taller row behind: only shapes and a few lights
    s = rng.uniform(S("mouth") + 60, L + 160); side = rng.choice([-1, 1]); c = t.at(s) + t.right(s) * side * rng.uniform(80, 150)
    if away(c, 66) and c[2] < HZ - 14 and c[0] < 300:
        m, lit = house(rng.uniform(18, 30), rng.uniform(52, 92), 20, 100 + k); f = t.fwd(s); place([q for q in m if q[0] is not flat], lit, (c[0], -3, c[2]), math.degrees(math.atan2(f[0], f[2])) + 90 * side, 0.55)

# quays, railings, lamp posts, moored boats
QX = 32.0
for sx in (-1, 1):
    add(slab, [facing(mf.Mesh([(sx * QX, -2, z), (sx * QX, 6.5, z), (sx * QX, 6.5, z + 26), (sx * QX, -2, z + 26)], [(0, 1, 2), (0, 2, 3)], None, [(z, -2), (z, 6.5), (z + 26, 6.5), (z + 26, -2)]), (-sx, 0, 0)) for z in np.arange(-316, HZ - 20, 26)] + [cbox(9, 0.7, HZ + 316).move(sx * (QX + 4), 6.5, (HZ - 316) / 2)], "#a89c90")
    for z in np.arange(-312, HZ - 24, 24.0):
        q = facing(mf.Mesh([(sx * (QX + 0.6), 6.8, z), (sx * (QX + 0.6), 9.0, z), (sx * (QX + 0.6), 9.0, z + 24), (sx * (QX + 0.6), 6.8, z + 24)], [(0, 1, 2), (0, 2, 3)], None, [(z, 2.05), (z, 3.95), (z + 24, 3.95), (z + 24, 2.05)]), (-sx, 0, 0)); add(lace, q, "#8a8078", refine=False)



def boat(col=ORANGE, lamp=True):
    """A small rowing boat, bow toward +z, a lamp on a stick."""
    q = np.array([(0, 3.2), (0.9, 1.6), (1.05, -0.6), (0.75, -2.6), (-0.75, -2.6), (-1.05, -0.6), (-0.9, 1.6)]); n = len(q); i = np.arange(n); j = (i + 1) % n; lo = np.c_[q[:, 0] * 0.72, np.full(n, -0.35), q[:, 1] * 0.9]; hi = np.c_[q[:, 0], np.where(q[:, 1] > 2, 1.25, 0.85), q[:, 1]]; hull = mf.Mesh(np.concatenate([lo, hi]), np.concatenate([np.stack([i, j, i + n], 1), np.stack([j, j + n, i + n], 1)])); g = hull.P[hull.I]; nn = np.cross(g[:, 1] - g[:, 0], g[:, 2] - g[:, 0]); bad = (nn * (g.mean(1) * [1, 0, 1])).sum(1) < 0; hull.I[bad] = hull.I[bad][:, ::-1]; hull = hull.flat(); hull.recompute_normals(); b = hull.copy(); b.I = b.I[:, ::-1]; b.N = -b.N; b.P[:, [0, 2]] *= 0.95; hull = mf.concat([hull, b])
    deck_ = facing(mf.Mesh(np.c_[q[:, 0] * 0.9, np.full(n, 0.3), q[:, 1] * 0.92], [(0, a, a + 1) for a in range(1, n - 1)]), (0, 1, 0)); return [(flat, hull, col), (flat, deck_, "#3a2a20"), (flat, cbox(1.7, 0.12, 0.5).move(0, 0.65, -0.6), BONE)] + ([(rust, beamline((0, 0.3, 1.5), (0, 3.6, 1.7), 0.09), "#8a7a60"), (glow, octa([(0, 3.7, 1.7)], 0.42), SODIUM)] if lamp else [])


def put_at(rows, p, yaw=0.0, **k):
    for mat, m, c in rows:
        add(mat, moved(m, *p, ry=yaw), c, refine=False, **k)


# the overpass: portal frames, deck slabs with two holes torn in it, lamps and posters
DECK0, DECK1 = -318.0, 100.0; HOLES_ = ((-150, -104), (22, 62)); FRAMES = np.arange(-306, 110, 34.0)
gone = lambda z: any(a < z < b for a, b in HOLES_)  # noqa: E731
for z in np.arange(DECK0, DECK1 - 1, 11.0):
    if gone(z + 5.5):
        continue
    add(slab, cbox(36, 2.4, 11.02).move(0, 42.4, z + 5.5), "#9a9088"); add(slab, [cbox(0.8, 1.9, 11.0).move(sx * 17.6, 44.4, z + 5.5) for sx in (-1, 1)], "#b0a498", refine=False)
for a, b in HOLES_ + ((DECK1, DECK1 + 30),):                                 # torn ends: broken teeth of concrete, bent rods, one slab still hanging
    for z, sg in ((a, 1), (b, -1)):
        if z > DECK1:
            continue
        x = -17.5
        while x < 17:
            w = rng.uniform(2, 5); ln = rng.uniform(1.5, 6.5); m = mf.box(w, 2.2, ln).rotate(sg * rng.uniform(4, 14), rng.uniform(-6, 6), 0); add(slab, m.move(x + w / 2, 41.2, z + sg * ln * 0.4), "#8a807a", refine=False)
            for _ in range(2):
                q = np.array([x + rng.uniform(0, w), 42.2, z + sg * ln * 0.8]); add(rust, mf.tube([q, q + [rng.uniform(-0.5, 0.5), -0.6, sg * 2.0], q + [rng.uniform(-1, 1), -3.0 - rng.uniform(0, 2), sg * 2.8]], 0.12, 4, False), "#b07a58", refine=False)
            x += w
add(slab, moved(cbox(15, 1.8, 24), 10.5, 41.0, DECK1 + 11.0, rx=14, rz=5), "#9a8f86")
for k, z in enumerate(FRAMES):
    if gone(z) and k % 2:
        continue
    add(slab, [mf.cylinder(2.3, 40.0, 10, caps=False).move(sx * 22.2, -1, z) for sx in (-1, 1)] + [cbox(52, 3.0, 4.2, 0.4).move(0, 39.7, z)], "#a0968c"); add(slab, [mf.cylinder(3.4, 3.0, 10).move(sx * 22.2, -1.2, z) for sx in (-1, 1)], "#6a7a68", refine=False)
    for sx in (-1, 1):
        for j in range(2):
            paint(pic("post%d" % ((k + j + (sx > 0)) % 4), 3.0, 4.1, sx * 22.2, 11.4 + 4.6 * j).move(0, 0, z - 2.42), 0.95, vis=330)
        t.lamp((sx * 17.5, 34.5, z + 1), SODIUM, level=1.15, at=15, reach=48); add(rust, cbox(1.4, 0.6, 2.4).move(sx * 17.5, 37.7, z - 3.2), "#6a6058", refine=False); add(glow, cbox(1.0, 0.3, 2.0).move(sx * 17.5, 37.3, z - 3.2), SODIUM, refine=False); runner([(sx * 19.6, 20, z - 1.2)], 0.45)
    for sx in (-1, 1):                                                       # creepers of cable from frame to frame, with bulbs
        if k + 1 < len(FRAMES):
            u = np.linspace(0, 1, 9); q = np.stack([np.full(9, sx * 18.6), 37.6 - 6 * 4 * u * (1 - u) * 0.6, z + 34 * u], 1); add(rust, wire(q, 0.09), "#4a4440", refine=False, vis=300); add(glow, octa(q[1:-1], 0.24), (SODIUM, MINT)[k % 2], refine=False, vis=300)
for z in np.arange(-320, 190, 20.0):                                         # buoys: the closest things to the line, and they mark the lane
    for sx in (-1, 1):
        add(flat, mf.lathe([(1.1, -0.4), (1.25, 0.5), (0.5, 2.6), (0.35, 3.4), (0.0, 3.5)], 8).move(sx * 13.5, 0, z), (ORANGE, BONE)[int(z / 20) % 2], refine=False, vis=340); add(glow, octa([(sx * 13.5, 3.9, z)], 0.42), (SODIUM, MINT)[sx > 0], refine=False)
        t.lamp((sx * 13.5, 5.0, z), (SODIUM, MINT)[sx > 0], level=0.45, at=5, reach=16)
for z in np.arange(-318, 200, 5.0):
    for x, col in ((-13.5, SODIUM), (13.5, MINT), (-17.5, SODIUM), (17.5, SODIUM)):
        if rng.random() < 0.55:
            a = rng.uniform(0.5, 2.0); add(glow, facing(mf.Mesh([(x - a, 0.1, z), (x, 0.1, z - 0.3), (x + a, 0.1, z), (x, 0.1, z + 0.3)], [(0, 1, 2), (0, 2, 3)]), (0, 1, 0)), tk.rgb(col) * 0.5, refine=False, vis=300)
for k in range(16):
    z, sx = -300 + 31 * k, rng.choice([-1, 1]); put_at(boat((ORANGE, PINK, MINT, BONE)[k % 4], k % 2 == 0), (sx * 28.5, 0, z), rng.uniform(-14, 14), vis=300)

# the headwall: the drain is the pupil of a giant eye
EYE = float(t.at(S("eye"))[1]); HOLE = [(13.6 * math.cos(q), EYE + 13.6 * math.sin(q)) for q in np.linspace(0, 2 * math.pi, 28, endpoint=False)]
gx, gy = np.arange(-84, 85, 12.0), np.arange(-4, 75, 12.0)
for i in range(len(gx) - 1):
    for j in range(len(gy) - 1):                                             # laid in blocks, so the lamps can draw on it
        a, b, c, d = gx[i], gx[i + 1], gy[j], gy[j + 1]
        if a >= -24 and b <= 24 and d <= 45:
            continue
        add(brick, facing(mf.Mesh([(a, c, HZ), (b, c, HZ), (b, d, HZ), (a, d, HZ)], [(0, 1, 2), (0, 2, 3)], None, [(a, c), (b, c), (b, d), (a, d)]), (0, 0, -1)), "#b8a8a0")
add(brick, plate([(-24, -4), (24, -4), (24, 44), (-24, 44)], HZ, [HOLE]), "#b8a8a0")
paint(pair("eye", 44, 56, EYE + 34 - 28).move(0, 0, HZ - 1.2), 1.05, soft=True); add(slab, [tk.ring_pipe(14.2, 1.1, 32, 6).move(0, EYE, HZ - 0.8), cbox(170, 2.6, 4).move(0, 75, HZ - 1)], "#c0b0a0"); add(glow, tk.ring_pipe(13.3, 0.22, 40, 4).move(0, EYE, HZ - 1.6), SODIUM, refine=False)
for x, y in ((-40, 34), (40, 34), (-20, 52), (20, 52), (-62, 40), (62, 40)):
    t.lamp((x, y, HZ - 16), SODIUM, level=0.8, at=16, reach=44, aim=(x * 0.9, y - 6, HZ), half=80)
t.lamp((0, EYE, HZ + 6), SODIUM, level=1.4, at=12, reach=36)
t.wall(L - 318, L - 1, x0=-20.0, x1=20.0, y0=-12.4, y1=21.0); t.wall(0, S("eye") - 14, x0=-20.0, x1=20.0, y0=-12.4, y1=21.0); t.wall(S("eye") - 13.5, S("eye") - 1, r=13.2)

# =============================================================================================== 2. the storm drain
VIS = 330.0; E0, E1 = S("eye") - 0.5, S("hall") - 0.2; PR = 9.0                # the shortcut pipe's radius
PO, PD = t.at(B0), tk.unit(t.at(B1) - t.at(B0)); PRt = tk.unit(np.cross([0, 1, 0], PD)); PL = float(np.linalg.norm(t.at(B1) - t.at(B0)))
in_pipe = lambda P: np.hypot((P - PO) @ PRt, P[:, 1] - PO[1]) < PR  # noqa: E731
q_ = lambda P: (((P - PO) @ PD) > 4) & (((P - PO) @ PD) < PL - 4) & in_pipe(P)  # noqa: E731
PLUM, SEA, BRASS = tk.rgb("#ffc4c8"), tk.rgb("#b4f0e4"), tk.rgb("#ffe0a8"); drain(E0, B0 + 2, PLUM, rib_tint="#f0a878"); drain(B0 + 2, B0 + 92, SEA, cut=q_, prof=FINE, step=2.0, ribs=12, rib_tint="#7fd0c0"); drain(B0 + 92, B1 - 92, SEA, rib_tint="#7fd0c0"); drain(B1 - 92, B1 - 2, SEA, cut=q_, prof=FINE, step=2.0, ribs=12, rib_tint="#7fd0c0"); drain(B1 - 2, E1 + 0.4, BRASS, rib_tint="#f0a878")
RATS = 0
for s0, s1 in ((E0, B0 - 8), (B1 + 6, E1 - 8)):                               # the rat band marches along the right wall, two between every pair of ribs
    for k, s in enumerate(np.arange(s0 + 26 if s0 == E0 else math.ceil((s0 - (B1 - 2)) / 13) * 13 + B1 - 2, s1, 13.0)):
        if any(abs(s - q) < 10.5 for q in (S("drain") + 24, S("jets") - 14, S("jets") + 30, S("jets") + 82)):
            continue
        for ds in (-2.95, 2.95):
            paint(t.put(pic("rat%d" % (RATS % 5), 5.3, 6.6, flip=True), s + ds, 11.55, -1.3, ry=90), 1.05, soft=True); RATS += 1
print("  %d rats in the band" % RATS)
n, a = int(PL / 3), np.linspace(0, 2 * math.pi, 25)[:-1]; G = np.stack([PO + PD * d + (PRt[None] * np.cos(a)[:, None] + V(0, 1, 0)[None] * np.sin(a)[:, None]) * PR for d in np.linspace(0, PL, n + 1)]); m = t._skin(G, np.linspace(0, PL, n + 1), True, True, 40.0, 1.0)


def in_main(P):
    s, lat, vert = local(np.asarray(P, float), B0 - 6, B1 + 6); return inside(EGG, lat, vert)


add(rust, carve(m, in_main, 2), "#c8a088"); edge = [[], []]
for q in a:                                                                  # where the pipe breaks through the brick: a thick lip, painted orange
    w = PO + (PRt * math.cos(q) + V(0, 1, 0) * math.sin(q)) * PR + PD * np.linspace(0, PL, 400)[:, None]; k = np.flatnonzero(~in_main(w)); edge[0].append(w[k[0]]); edge[1].append(w[k[-1]])
for e, col in zip(edge, (ORANGE, BONE)):
    add(flat, mf.tube(e + [e[0]], 0.75, 6, False), col, refine=False)
R_PIPE = np.stack([PRt, V(0, 1, 0), PD], 1); PM_ = lambda m, d, lat=0.0, vert=0.0: m.copy().transform(np.block([[R_PIPE, (PO + PD * d + PRt * lat + V(0, vert, 0))[:, None]], [np.zeros((1, 3)), np.ones((1, 1))]]))  # noqa: E731
for d in np.arange(46, PL - 40, 12.0):
    if in_main(PM_(tk.ring_pipe(8.75, 0.32, 24, 5), d).P).mean() > 0.0:
        continue
    add(rust, PM_(tk.ring_pipe(8.75, 0.32, 24, 5), d), "#b87a50", refine=False); add(glow, PM_(cbox(0.8, 0.3, 2.2), d + 6, 0, 8.6), ORANGE, refine=False); t.lamp(PO + PD * (d + 6) + V(0, 7.2, 0), ORANGE, level=0.9, at=8, reach=22)

OUT0, OUT1 = S("drain") - 8, S("jets")                                      # the first bend turns right: its outside is the left wall
for s in np.arange(E0 + 16, E1 - 6, 24.0):
    bend = OUT0 < s < OUT1 - 6 or B0 + 30 < s < B1 - 24
    if bend:                                                                 # mint lamps low on the outside wall: a bend announces itself
        add(rust, t.put(cbox(0.7, 1.0, 3.4), s, -11.9, -4.6), "#5a625c", refine=False); add(glow, t.put(cbox(0.4, 0.5, 2.8), s, -11.4, -4.6), MINT, refine=False); t.lamp(t.off(s, -9.8, -3.6), MINT, level=1.1, at=9, reach=30); t.lamp(t.off(s + 12, -9.4, 5.4), MINT, level=0.6, at=9, reach=26); sodium(s, level=0.32)
    else:
        sodium(s, level=1.0)
for s0, s1, c in ((E0 + 40, OUT0 + 10, SODIUM), (OUT0, OUT1, MINT), (OUT1, B0 + 30, SODIUM), (B0 + 30, B1 - 20, MINT), (B1 - 20, E1, SODIUM)):
    shine(s0, s1, -12.55, c)
EELS = (S("drain") + 6, E1 - 26)                                             # the eel: tail in the first bend, head at the hall
sway = lambda s: 176 + 9 * np.sin((s - EELS[0]) / 24)  # noqa: E731
wide = lambda s: 17.5 * np.interp(s, [EELS[0], EELS[0] + 60, EELS[1]], [0.12, 1.0, 1.0])  # noqa: E731
m = t.loft(EELS[0], EELS[1], lambda s: onwall(EGG, np.linspace(sway(s) - wide(s), sway(s) + wide(s), 5), 0.45), step=4, closed=False); u, v = m.UV[:, 0].copy(), m.UV[:, 1].copy()
s_, la, ve = local(m.P.astype(float), EELS[0] - 3, EELS[1] + 3); q = np.degrees(np.arctan2(ve, la)) % 360; m.UV = np.float32(np.stack([u / 17.0 * 8, 8 * np.clip(0.5 - (q - sway(s_)) / (2 * wide(s_)), 0, 1)], 1)); add(eel, m, 0.95, bake=False)
hh, hl = 9.4, 14.2; m = t.loft(EELS[1] - 0.3, EELS[1] - 0.3 + hl, lambda s: onwall(EGG, np.linspace(sway(EELS[1]) - 21, sway(EELS[1]) + 23, 6), 0.5), step=3, closed=False); c = art.cell("eelhead"); s_, la, ve = local(m.P.astype(float), EELS[1] - 4, EELS[1] + hl + 4); q = np.degrees(np.arctan2(ve, la)) % 360
m.UV = np.float32(np.stack([c[0] + np.clip(m.UV[:, 0] / hl, 0, 1) * (c[2] - c[0]), c[3] - np.clip((q - sway(EELS[1]) + 21) / 44, 0, 1) * (c[3] - c[1])], 1)); paint(m)
for k, s in enumerate((S("drain") + 24, S("jets") - 14, S("jets") + 30, S("jets") + 82)):
    roomlet(s, 1, (0, 2, 1, 3)[k])
for s0, s1, lat, vert, r, c in ((E0, B0 + 10, 11.6, 5.2, 0.42, "#c08a5a"), (E0, B0 + 10, 11.0, 6.9, 0.30, "#7a8a80"), (B1 - 20, E1, 11.6, 5.2, 0.42, "#c08a5a"), (B0 + 94, B1 - 94, 11.3, -5.6, 0.45, "#8a7a6a")):
    pipe(s0, s1, lat, vert, r, c)
strip(S("jets") + 4, B0 - 4, 9.6, -9.6, 2.0, "rail", "#a89880")
t.wall(S("eye"), B0 - 1, r=11.8); t.wall(B1 + 1, S("hall") + 1.4, r=11.8)


def apart(s):
    """How far the middle of the shortcut pipe lies to the right of the line at s."""
    p, f, r = t.at(s), t.fwd(s), t.right(s); return float((PO + PD * (((p - PO) @ f) / (PD @ f)) - p) @ r)


STEPS = np.linspace(B0 - 0.5, B1 + 0.5, 26)                                   # the open side follows the pipe's far wall
for a, b in zip(STEPS[:-1], STEPS[1:]):
    t.wall(a, b - 0.01, x0=-9.8, x1=max(9.8, max(apart(np.clip(q, B0, B1)) for q in (a, b)) + 8.2), y0=-9.5, y1=9.6)

# =============================================================================================== 3. the sluice hall
H0, H1 = S("hall"), S("hall_end"); HALL = tk.rect(54, -13.5, 29, 6)
add(brick, t.loft(H0, H1, HALL, inside=True, step=6), "#ffd8b0"); add(water, t.loft(H0, H1, [(-26, -13.3), (26, -13.3)], step=12, closed=False), 1.5)
HP = [tuple(q) for q in HALL]; EP = [tuple(q) for q in EGG]
add(brick, t.put(plate(HP, 0, [EP], front=1), H0 + 0.1), "#a89a94"); add(brick, t.put(plate(HP, 0, [EP]), H1 - 0.1), "#c0b0a8"); add(slab, t.put(rib(EGG * 1.02, 0.6, 1.4), H1 - 0.8), "#c8b8a8", refine=False)
for s in np.arange(H0 + 14, H1 - 4, 26.0):                                    # buttresses, roof trusses, lamps
    for sx in (-1, 1):
        add(slab, t.put(cbox(3.0, 36, 3.0).move(0, 0, 0), s, sx * 25.5, 5.5), "#a09488"); t.lamp(t.off(s + 13, sx * 19, 20), SODIUM, level=1.35, at=16, reach=50); add(rust, t.put(mf.cone(1.9, 1.5, 9), s + 13, sx * 19, 21.5), "#6a7a70", refine=False); add(glow, t.put(octa([(0, 0, 0)], 0.7), s + 13, sx * 19, 21.4), SODIUM, refine=False); add(rust, t.put(beamline((0, 0, 0), (0, 6, 0), 0.09), s + 13, sx * 19, 23), "#4a4440", refine=False)
    add(rust, [t.put(cbox(50, 1.1, 0.9), s, 0, 26.4), t.put(cbox(50, 0.7, 0.7), s, 0, 23.2)] + [t.put(mf.beam((x, 23.2, 0), (x + 5, 26.4, 0), 0.4), s) for x in np.arange(-24, 21, 9.0)], "#8a7a70", refine=False)
for sx in (-1, 1):                                                           # catwalks and their railings
    add(slab, t.loft(H0 + 1, H1 - 1, sq(sx * 24.2, -3.2, 5.4, 0.6), step=12), "#9a8e84"); strip(H0 + 2, H1 - 2, sx * 21.7, -2.9, 2.2, "rail", "#b8a890", step=12); pipe(H0, H1, sx * 25.6, 12, 0.9, ("#c08a5a", "#6a8a80")[sx > 0], n=7); pipe(H0, H1, sx * 25.8, 14.4, 0.5, "#8a7a6a")
for s, c in ((H0 + 6, SODIUM), (H1 - 60, SODIUM)):
    shine(s, s + 54, -13.1, c, 5.0, 1.6)
SL1, SL2 = H0 + 52, H0 + 152                                                  # two gates that chop on the beat
FRAME = [(-18.4, -13.4), (18.4, -13.4), (18.4, 14), (-18.4, 14)]
for s, col in ((SL1, "#b8a898"), (SL2, "#b8a898")):
    add(slab, t.put(plate([(-26.8, -13.4), (26.8, -13.4), (26.8, 28.8), (-26.8, 28.8)], 0, [FRAME], depth=4.8), s - 3.4), col); add(slab, t.put(plate([(-26.8, -13.4), (26.8, -13.4), (26.8, 28.8), (-26.8, 28.8)], 0, [FRAME], front=1), s + 1.4), col)
    add(flat, t.put(mf.concat([cbox(1.1, 27.4, 0.5).move(sx * 18.9, 0.3, 0) for sx in (-1, 1)] + [cbox(38.9, 1.1, 0.5).move(0, 14.5, 0)]), s - 3.7), ORANGE, refine=False)
    for sx in (-1, 1):
        t.lamp(t.off(s - 11, sx * 9, 13), "#8fe8ff", level=0.9, at=12, reach=30); t.lamp(t.off(s - 12, sx * 20, 6), SODIUM, level=0.9, at=12, reach=32)
        paint(t.put(pic("post%d" % (1 if sx > 0 else 2), 4.6, 6.3), s - 3.9, sx * 22.7, 4.5), 1.0)
SPLASH = lambda w, z=0.0: octa([(x, rng.uniform(-0.2, 0.9), z + rng.uniform(-0.8, 0.8)) for x in np.linspace(-w / 2, w / 2, int(w / 1.5))], 0.62)  # noqa: E731


def gate_leaf(w, h, up=False):
    """A sluice gate: iron slab, the poster's planks and slanted blocks on its face, a glowing lower edge."""
    f = pic("leaf", w, h).move(0, 0, -0.95); f = moved(f, rz=180) if up else f; y = (h / 2 + 0.15) * (1 if up else -1)
    return [(neon, facing(f, (0, 0, -1)), 1.0), (rust, cbox(w, h, 1.8), "#6a625c"), (glow, cbox(w - 0.6, 0.34, 1.9).move(0, y, 0), "#ff3a1e")]


def leaf_part(s, lat, w, h, vert, travel, phase, up=False):
    return t.part(gate_leaf(w, h, up), "shoot", s=s, lat=lat, vert=vert, slide=(0, 1, 0), d0=travel, d1=0.0, phase=phase, period=4, shapes=[tk.box((0, 0, 0), (w / 2, h / 2, 0.9))])


t.hazard("SLUICE GATES", SL1, [leaf_part(SL1, -9.1, 18.0, 27.0, 0.2, 25.0, 0), leaf_part(SL1, 9.1, 18.0, 27.0, 0.2, 25.0, 2)], sound="hz_sluice", reach=2)
t.hazard("SLUICE JAWS", SL2, [leaf_part(SL2, 0, 36.2, 13.6, 7.4, 14.0, 0), leaf_part(SL2, 0, 36.2, 14.4, -6.6, -13.0, 2, up=True)], sound="hz_sluice", reach=2)
gear = lambda r, n, w=1.4: mf.concat([plate(np.concatenate([[(r * k_ * math.cos(b), r * k_ * math.sin(b)) for b, k_ in ((q - 0.28 * 2 * math.pi / n, 0.90), (q - 0.18 * 2 * math.pi / n, 1.06), (q + 0.18 * 2 * math.pi / n, 1.06), (q + 0.28 * 2 * math.pi / n, 0.90))] for q in np.arange(n) * 2 * math.pi / n]), -w / 2, [[(r * 0.62 * math.cos(q), r * 0.62 * math.sin(q)) for q in np.arange(16) * math.pi / 8]], depth=w)] + [moved(cbox(r * 1.4, r * 0.16, w * 0.7), rz=q) for q in (0, 60, 120)] + [tk.moved(mf.cylinder(r * 0.2, w * 1.3, 10), 0, 0, -w * 0.65, rx=90)])  # noqa: E731
for s, sx, r, n, a in ((SL1 + 9, 1, 7.0, 16, 22.5), (SL1 + 9, -1, 7.0, 16, -22.5), (SL2 + 9, 1, 7.0, 16, -22.5), (SL2 + 9, -1, 7.0, 16, 22.5), (SL1 - 26, 1, 5.2, 12, 30), (SL2 - 26, -1, 5.2, 12, -30)):   # the gears that work them, one tooth a beat
    t.mover(t.part([(rust, gear(r, n), ("#c08050", "#8a9a90")[r > 6])], "turn", s=s, lat=sx * 24.4, vert=8.0, rot=(0, 90 * sx, 0), a1=a))
paint(t.put(pair("crab", 23, 23, 0), H1 - 1.6, 0, 16.6), 1.05)               # the crab holds the way out
CAB = H0 + 104; add(slab, t.put(cbox(9, 7.5, 6), CAB, 23.4, 12.0, ry=90), "#b09a88"); paint(t.put(pic("room3", 8.4, 6.0), CAB, 20.2, 12.0, ry=90), 1.2); t.lamp(t.off(CAB, 14, 12), "#ffd070", level=1.0, at=8, reach=26)
add(slab, t.put(cbox(9, 7.5, 6), CAB, -23.4, 12.0, ry=-90), "#b09a88"); paint(t.put(pic("room1", 8.4, 6.0), CAB, -20.2, 12.0, ry=-90), 1.2); t.lamp(t.off(CAB, -14, 12), "#7affd8", level=1.0, at=8, reach=26)
for s, h in ((H0 + 30, 0), (H0 + 126, 1)):                                    # washing lines from wall to wall
    u = np.linspace(-1, 1, 15); q = np.stack([u * 21, 19.0 + 3.0 * u ** 2, 0 * u], 1); add(rust, t.put(wire(q, 0.07), s), "#a09080", refine=False)
    for k, (x, y, _) in enumerate(q[2:-2]):
        w = 1.9; m = mf.Mesh([(x - w / 2, y, 0), (x + w / 2, y, 0), (x + w / 2 - 0.2, y - 2.6 - k % 3 * 0.5, 0.2), (x - w / 2 + 0.1, y - 2.5, 0.3)], [(0, 1, 2), (0, 2, 3)], [(0, 0, -1)] * 4); add(flat, t.put(facing(m, (0, 0, -1)), s), (PINK, BONE, COBALT, ACID, ORANGE, BONE, MINT)[(k + h * 3) % 7], refine=False)
for a, b, x, y in ((H0 + 1.5, SL1 - 4.6, 20.5, 22), (SL1 - 4.5, SL1 + 2.4, 17.5, 13), (SL1 + 2.5, SL2 - 4.6, 20.5, 22), (SL2 - 4.5, SL2 + 2.4, 17.5, 13), (SL2 + 2.5, H1 - 2.1, 20.5, 22)):
    t.wall(a, b, x0=-x, x1=x, y0=-12.4, y1=y)

# =============================================================================================== 4. the throat: dark, then the light of something huge
T0, T1 = H1, S("curtain"); VIS = 330.0
drain(T0, T1 + 1.0, "#c8a8f0"); add(slab, t.put(rib(EGG * 1.13, 1.7, 1.8), T1 + 1.2), "#c0c8b8", refine=False); add(slab, t.put(rib(EGG * 1.13, 1.7, 1.8), T1 + 1.0, 0, 0, ry=180), "#c0c8b8", refine=False)
for s in np.arange(T0 + 12, S("throat") - 6, 24.0):
    sodium(s, level=0.30); t.lamp(t.off(s + 6, -9.6, 2), MINT, level=1.05, at=9, reach=30)
ARROW = [(-1.5, -1.9), (0.3, -1.9), (1.9, 0), (0.3, 1.9), (-1.5, 1.9), (0.1, 0)]
for k, s in enumerate(np.arange(T0 + 8, S("throat") + 2, 7.4)):               # arrows run along the outside wall, one lights up each beat
    m = facing(plate([(x, y) for x, y in ARROW], 0), (0, 0, -1)); add(glow, t.put(m, s, -11.7, 1.0, ry=-90), tk.rgb(MINT) * 0.55, refine=False)
ar = [[], [], [], []]
for k, s in enumerate(np.arange(T0 + 8, S("throat") + 2, 7.4)):
    ar[k % 4].append(t.put(plate([(x * 1.12, y * 1.12) for x, y in ARROW], 0), s, -11.45, 1.0, ry=-90))
for k in range(4):
    t.mover(t.part([(glow, mf.concat(ar[k]), "#c8ffe8")], "hold", pivot=(0, 0, 0), world=True, period=4, window=(k, k + 1) if k < 3 else (3, 4)))
roomlet(T0 + 30, 1, 2, vert=0.4); roomlet(T0 + 74, 1, 1, vert=0.4)
for s, c, lv in ((T1 - 46, "#b070ff", 0.55), (T1 - 26, "#ff70b0", 0.9), (T1 - 8, "#8fffd8", 1.6)):
    t.lamp(t.off(s, 0, 7), c, level=lv, at=10, reach=30)
shine(T0 + 4, S("throat"), -12.55, MINT); shine(S("throat"), T1, -12.55, PINK, 3.4, 2.0)
t.wall(H1 - 2, T1 + 7, r=11.8)
# =============================================================================================== 5. the cistern
VIS = 520.0; C0 = t.at(S("curtain")); D = float(C0[2] - t.at(S("portal"))[2]); SP, VH = -21.0, 17.0      # length; spring line and rise of the vaults
FIRST = len(t.items); ROWS = (-108.0, -78.0, -48.0, -18.0, 18.0, 48.0, 78.0, 108.0); BAYS = np.linspace(0, D, 13); HALF = 108.0
W = lambda m: moved(m, C0[0], 0, C0[2], ry=180)                               # room coordinates: x = right of the flight, y = world height, z = distance from the waterfall  # noqa: E731
WP = lambda u, y, d: np.array([C0[0] - u, y, C0[2] - d])  # noqa: E731
RL = [(C0[0] - p[0], p[1], C0[2] - p[2]) for p in t.P[int(S("curtain")):int(S("portal")) + 1:2]]; RL = np.array(RL)
near = lambda u, d: float(np.min(np.hypot(RL[:, 0] - u, RL[:, 2] - d)))  # noqa: E731


def vault_bay(u0, u1, d0, d1, n=8, k=1):
    """One groined bay seen from below: four curved triangles between the spring points."""
    out = []; b = np.linspace(-1, 1, n + 1); h = SP + VH * np.sqrt(np.clip(1 - b * b, 0, 1)); cu, cd, hu, hd = (u0 + u1) / 2, (d0 + d1) / 2, (u1 - u0) / 2, (d1 - d0) / 2
    for sg in (-1, 1):
        for swap in (0, 1):
            f = np.linspace(0, 1, k + 1)[None]; o = sg * (np.abs(b)[:, None] * (1 - f) + f); q = np.repeat(b[:, None], k + 1, 1); x, z = (cu + o * hu, cd + q * hd) if not swap else (cu + q * hu, cd + o * hd); P = np.stack([x, np.repeat(h[:, None], k + 1, 1), z], -1).reshape(-1, 3)
            m = mf.Mesh(P, prims._grid_indices(n, k), None, P[:, [0, 2]] if not swap else P[:, [2, 0]]); g = m.P[m.I]; ar_ = np.linalg.norm(np.cross(g[:, 1] - g[:, 0], g[:, 2] - g[:, 0]), axis=1); m.I = m.I[ar_ > 1e-3]; out.append(facing(m, (0, -1, 0)))
    return mf.concat(out)


shell = []                                                                   # (mesh in room coordinates) everything the moth can be painted on
vaults = mf.concat([vault_bay(u0, u1, d0, d1) for u0, u1 in zip(ROWS[:-1], ROWS[1:]) for d0, d1 in zip(BAYS[:-1], BAYS[1:])]); add(brick, W(vaults), "#d0c4bc", refine=False)


def sheet(o, a, b, na, nb, n, hole=None):
    """A flat wall in blocks: corner o, sides a and b, facing n; hole(P) = True where it is open."""
    X, Y = np.meshgrid(np.linspace(0, 1, na + 1), np.linspace(0, 1, nb + 1), indexing="ij"); X, Y = X.reshape(-1, 1), Y.reshape(-1, 1); P = V(o) + V(a) * X + V(b) * Y; m = facing(mf.Mesh(P, prims._grid_indices(na, nb), None, np.c_[X * np.linalg.norm(a), Y * np.linalg.norm(b)]), n); return carve(m, hole) if hole else m


HWALL = -4.0 - WATER; PY = float(t.at(S("portal"))[1]); round_ = lambda y, r: (lambda P: np.hypot(P[:, 0], P[:, 1] - y) < r)  # noqa: E731
end = sheet((-HALF, WATER, D), (2 * HALF, 0, 0), (0, HWALL, 0), 24, 9, (0, 0, -1), round_(PY, 12.4)); front = sheet((-HALF, WATER, 0), (2 * HALF, 0, 0), (0, HWALL, 0), 12, 5, (0, 0, 1), lambda P: inside(EGG, P[:, 0], P[:, 1] - C0[1], 1.0)); sides = [sheet((sx * HALF, WATER, 0), (0, 0, D), (0, HWALL, 0), 30, 7, (-sx, 0, 0)) for sx in (-1, 1)]
for m, c in ((end, "#c8bcb4"), (front, "#a89c94"), (sides[0], "#b8aca4"), (sides[1], "#b8aca4")):
    add(brick, W(m), c, refine=False)
COLS = [(u, d) for u in ROWS[1:-1] for d in BAYS[1:-1] if near(u, d) > 14.6]
GOLD3 = S("low") + 4; g_ = t.off(GOLD3, 20, 5); COLS = [c for c in COLS if math.hypot(C0[0] - g_[0] - c[0], C0[2] - g_[2] - c[1]) > 12.5]
SHAFT = [(3.05, 4.0), (2.85, 14.0), (2.85, 25.0), (2.85, 36.0), (2.9, 46.0), (3.05, 54.4)]
CAPS, ARCHES = [], []
for u, d in COLS:
    m = mf.lathe(SHAFT, 10).move(u, WATER, d); m.C[:, :3] *= np.float32(np.array([0.62, 0.95, 0.80]) + (np.array([1.0, 0.94, 0.90]) - np.array([0.62, 0.95, 0.80])) * np.clip((m.P[:, 1:2] - WATER - 4) / 14, 0, 1)); add(brick, W(m), 1.1, refine=False)
    CAPS.append(mf.lathe([(3.05, 54.4), (3.7, 55.2), (3.5, 56.2), (5.2, 58.8), (5.2, 59.4)], 10).move(u, WATER, d)); add(slab, W(mf.concat([mf.lathe([(4.7, 0), (4.7, 1.5), (3.9, 2.4), (3.05, 4.0)], 10).move(u, WATER, d), mf.lathe([(3.05, 54.4), (3.7, 55.2), (3.5, 56.2), (5.2, 58.8), (5.2, 59.4), (0.0, 59.5)], 10).move(u, WATER, d)])), "#a8a498", refine=False)
for d in BAYS[1:-1]:                                                         # stone ribs over the nave
    q = np.linspace(-1, 1, 13); P = np.stack([18 * q, SP + VH * np.sqrt(1 - q * q) - 0.5, np.full(13, d)], 1); ARCHES.append(prims.sweep([(-0.9, -0.6), (0.9, -0.6), (0.9, 0.6), (-0.9, 0.6)], P, True, False)); add(slab, W(ARCHES[-1]), "#a8a090", refine=False)

# the moth: thrown from the hole behind the waterfall onto columns, walls and vaults, wherever the light of a projector there would land
EY = V(0, C0[1] + 0.9, 7.0); solid = tk.BVH(np.concatenate([m.P[m.I] for m in [vaults, end] + sides + CAPS + ARCHES + [mf.lathe([(3.05, 0), (2.85, 14), (2.85, 46), (3.05, 58)], 10).move(u, WATER, d) for u, d in COLS]]).astype(np.float32)); ALPHA = art.moth(1024, 742)[..., 3]; cu0, cv0, cu1, cv1 = art.cell("moth")
mid = 0.158 * 0.80 * (D - EY[2]); wall_at = lambda a, b, n: sheet((a, WATER, D), (b - a, 0, 0), (0, HWALL, 0), n, 9, (0, 0, -1), round_(PY, 12.9))  # noqa: E731
targets = [wall_at(-mid, mid, 10), wall_at(-HALF, -mid, 7), wall_at(mid, HALF, 7)] + [sheet((sx * HALF, WATER, 0), (0, 0, D), (0, HWALL, 0), 30, 7, (-sx, 0, 0)) for sx in (-1, 1)] + [mf.lathe([(3.05, y) if y in (0, 54) else (2.86, y) for y in range(0, 57, 6)], 10).move(u, WATER, d) for u, d in COLS if d > 25] + [m for m in CAPS if m.P[:, 2].mean() > 25] + [vault_bay(u0, u1, d0, d1, 8, 3) for u0, u1 in zip(ROWS[:-1], ROWS[1:]) for d0, d1 in zip(BAYS[:-1], BAYS[1:]) if d0 > 25]


def on_moth(P):
    """Where a point lies in the picture as the projector throws it, and whether paint lands there."""
    q = P - EY; dep = np.maximum(q[:, 2], 1.0); fx, fy = np.abs(q[:, 0] / dep) / 0.80, (0.13 - q[:, 1] / dep) / (0.80 * 742 / 1024); return fx, fy, (q[:, 2] > 12) & (fx <= 1) & (fy >= 0) & (fy <= 1) & (ALPHA[np.clip((fy * 741).astype(int), 0, 741), np.clip((fx * 1023).astype(int), 0, 1023)] > 0.5)


def dark(P):
    v = P - EY; r = np.linalg.norm(v, axis=1); return solid.occluded(np.repeat(EY[None], len(P), 0), v / r[:, None], r - 1.2)


moth = []
for nth, m in enumerate(targets):
    T = m.P[m.I].astype(float); n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); n *= np.sign((n * m.N[m.I[:, 0]]).sum(1))[:, None]; m = m.copy(); keep = ((EY - T.mean(1)) * n).sum(1) > 0; w = np.array([(1, 0, 0), (0, 1, 0), (0, 0, 1), (.34, .33, .33), (.5, .5, 0), (0, .5, .5), (.5, 0, .5)]); keep &= on_moth(np.einsum("kc,tcx->tkx", w, T).reshape(-1, 3))[2].reshape(-1, 7).any(1); m.I = m.I[keep]
    if not m.nt:
        continue
    m = carve(m, dark, 4 if nth < 3 else 3 if nth < 5 else 2)
    if m.nt:
        P = m.P.astype(float); fx, fy, _ = on_moth(P); q = P - EY; dep = np.maximum(q[:, 2], 1.0); moth.append(mf.Mesh(EY + q * (1 - (0.55 + 0.0024 * dep) / dep)[:, None], m.I, None, np.stack([cu0 + fx * (cu1 - cu0), cv1 - np.clip(fy, 0, 1) * (cv1 - cv0)], 1))); k = (fx[m.I] <= 1).all(1) & (fy[m.I] > -0.02).all(1) & (fy[m.I] < 1.02).all(1); moth[-1].I = moth[-1].I[k]
        if nth == 0:                                                         # the body over the way out: its own, sharper picture
            b0, b1, b2, b3 = art.cell("body"); k = (fy[m.I] >= art.BODY[1]).all(1) & (fy[m.I] <= sum(art.BODY[1:])).all(1) & (fx[m.I] <= 0.16).all(1); q = moth[-1].copy(); q.UV = np.float32(np.stack([b0 + (fy - art.BODY[1]) / art.BODY[2] * (b2 - b0), b3 - fx / 0.16 * (b3 - b1)], 1)); moth[-1].I = moth[-1].I[~k]; q.I = q.I[k] if len(k) == len(q.I) else q.I; moth.append(q)
moth = tk.compact(mf.concat(moth)); print("  the moth: %d triangles" % moth.nt); paint(W(moth), 1.0)
for u, y, d, c, lv in ((-60, -46, 200, ACID, 0.55), (60, -46, 200, ACID, 0.55), (-86, -42, 150, ORANGE, 0.7), (86, -42, 150, ORANGE, 0.7), (-40, -58, 300, PINK, 0.8), (40, -58, 300, PINK, 0.8), (0, -44, 326, PINK, 0.7), (-88, -40, 260, MINT, 0.6), (88, -40, 260, MINT, 0.6)):
    t.lamp(WP(u, y, d), c, level=lv, at=22, reach=70)                         # paint that glows lights its neighbors

for d in np.arange(24, D, 52.0):
    for u, c in ((-66, "#5a78ff"), (0, "#ff9a70"), (66, "#5a78ff")):
        t.lamp(WP(u, -44, d), c, level=0.58 if u else 0.42, at=26, reach=84)
    for u in (-33, 33):
        t.lamp(WP(u, WATER + 5, d + 26), "#38c8a0", level=0.75, at=16, reach=60)
# daylight wells, falling water, floating lanterns
WELLS = [(-33, 72), (33, 104), (-63, 163), (33, 226), (63, 286), (-33, 316)]
for k, (u, d) in enumerate(WELLS):
    add(glow, W(facing(mf.Mesh([(u + 4.6 * math.cos(q), SP + VH - 1.0, d + 4.6 * math.sin(q)) for q in np.arange(10) * math.pi / 5], [(0, i, i + 1) for i in range(1, 9)]), (0, -1, 0))), "#d8ffe8", refine=False); add(slab, W(moved(tk.ring_pipe(5.2, 0.8, 16, 4), u, SP + VH - 1.0, d, rx=90)), "#8a9a8c", refine=False)
    add(haze, W(shaft_of(u, d, 5.2, WATER, SP + VH - 1.5, (0.05, 0.26))), "#8fe8c8"); t.lamp(WP(u, SP + VH - 3, d), "#b8ffe0", level=1.25, at=34, reach=110, aim=WP(u, WATER, d), half=26); t.lamp(WP(u, WATER + 5, d), "#7fe8c0", level=0.7, at=9, reach=34)
POURS = [(0.0, 3.4, 15.5, 3.0), (-23.0, 216.0, 3.4, 3.4), (33.0, 226.0, 2.4, 2.4), (-33.0, 72.0, 2.2, 2.2)]     # middle, half width, half depth: the waterfall you fly through and three more
for u, d, w, dp in POURS:
    m = []
    for _ in range(int(9 + w * (2.2 if w > 9 else 1.0))):
        m.append(veil(u + rng.uniform(-w, w), d + rng.uniform(-dp, dp) * 0.5, rng.uniform(0.25, 1.1), WATER, SP + VH - 1, rng.uniform(0.08, 0.30), rng.uniform(-24, 24) + (0 if w > 9 else rng.uniform(0, 180)), 1.25))
    add(haze, W(mf.concat(m)), "#c8fff0"); foam = [(u + rng.uniform(-w, w) * 1.25, WATER + rng.uniform(-0.1, 0.8), d + rng.uniform(-dp, dp) * 1.3) for _ in range(int(16 + 2 * w))]; add(flat, W(octa(foam, rng.uniform(0.5, 1.5, len(foam)))), "#d8fff4", refine=False, bake=False)
for k in range(4):                                                           # white water, seen falling: four sheets of streaks that follow each other down
    m = []
    for u, d, w, dp in POURS:
        for _ in range(int(7 + w * 1.6)):
            x, z, h, ln, y = -u + rng.uniform(-w, w), -d + rng.uniform(-dp, dp), rng.uniform(0.05, 0.17), rng.uniform(3, 9), rng.uniform(-9, 9); m += [mf.Mesh([(x - h, z, y), (x + h, z, y), (x + h * 0.5, z, y + ln), (x - h * 0.5, z, y + ln)], [(0, 1, 2), (0, 2, 3)][::1], [(0, 1, 0)] * 4)]
    m = mf.concat(m); b = m.copy(); b.I = b.I[:, ::-1]; TOPY, BOT = 6.0, WATER + 8; way = [(C0[0], TOPY, C0[2]), (C0[0], BOT, C0[2]), (C0[0] + 1.0, BOT, C0[2] + 1.0), (C0[0] + 1.0, TOPY, C0[2] + 1.0)]; tot = 2 * (TOPY - BOT) + 2 * math.sqrt(2); b.P[:, 1] += 0.03; m = mf.concat([m, b]); v_ = tot / 12
    t.mover(t.part([(glow, m, "#e8fff8")], "path", path=way, world=True, d1=v_, period=12, phase=3 * k, window=(0.6, (TOPY - BOT) / v_)))
# (a path turns its load so that +z runs along it: the streaks above are drawn lying down, height along z, distance along y)
for s in np.arange(S("low") - 14, S("portal") - 4, 7.0):                       # lanterns on the water: the line, drawn in light
    for sx in (-1, 1):
        p = t.off(s, sx * 5.2, 0); p[1] = WATER + 0.55; add(glow, octa([p], 0.5), SODIUM, refine=False)
for s in np.arange(S("low") - 6, S("portal"), 30.0):
    p = t.off(s, 0, 0); p[1] = WATER + 4; t.lamp(p, SODIUM, level=0.75, at=11, reach=42)
for u, d in COLS:
    if abs(u) == 18 and near(u, d) < 24:
        for y in (-34, -56):
            z = u - np.sign(u) * 3.3; add(rust, W(cbox(0.8, 0.9, 1.5).move(z, y + 0.9, d)), "#6a6058", refine=False); add(glow, W(cbox(0.7, 0.9, 1.2).move(z - np.sign(u) * 0.1, y, d)), SODIUM, refine=False); t.lamp(WP(u - np.sign(u) * 7.0, y, d - 3.0), SODIUM, level=1.0, at=9, reach=38)

# who lives here: huts tied to the columns, rope walks, boats, and the band on its raft
HUTS = [c for c in COLS if 16 < near(*c) < 34 and c[1] > 100][::2][:7]
for k, (u, d) in enumerate(HUTS):
    y = WATER + (13, 19, 16, 22)[k % 4]; add(slab, W(mf.concat([cbox(9, 0.5, 9).move(u, y - 0.3, d), cbox(7.4, 5.2, 7.4).move(u, y + 2.6, d)])), ("#8a5038", "#4a7068", "#8a7a3a")[k % 3], refine=False); add(rust, W(moved(cbox(9.4, 0.3, 9.8), u, y + 5.7, d, rz=(-7, 6)[k % 2])), "#b08868", refine=False); paint(W(mf.concat([pic("win%d" % (k % 4), 2.6, 3.2, u - 1.8, y + 2.7).move(0, 0, d - 3.85), pic("win%d" % ((k + 1) % 4), 2.6, 3.2, u + 1.8, y + 2.7).move(0, 0, d - 3.85)])))
    t.lamp(WP(u, y + 2, d - 8), SODIUM, level=0.7, at=6, reach=24); q = facing(mf.Mesh([(u + 4.4, WATER, d - 3), (u + 4.4, y, d - 3), (u + 4.4, y, d - 1), (u + 4.4, WATER, d - 1)], [(0, 1, 2), (0, 2, 3)], None, [(0, 6.2), (y - WATER, 6.2), (y - WATER, 7.9), (0, 7.9)]), (1, 0, 0)); add(lace, W(q), "#b8a080", refine=False)
for (u0, d0), (u1, d1) in zip(HUTS[:-1], HUTS[1:]):
    a, b = V(u0, WATER + 26, d0), V(u1, WATER + 26, d1); m_ = (a + b) / 2
    if np.linalg.norm(b - a) < 75:
        q = a + (b - a) * np.linspace(0, 1, 11)[:, None]; q[:, 1] -= 6 * 4 * np.linspace(0, 1, 11) * (1 - np.linspace(0, 1, 11)) * 0.5
        if min(np.min(np.linalg.norm(RL - x, axis=1)) for x in q) > 13:
            add(rust, W(wire(q, 0.1)), "#6a6058", refine=False); add(glow, W(octa(q[1:-1], 0.34)), (SODIUM, PINK, MINT)[int(d0) % 3], refine=False)
RD, RU = 98.5 + 118, 4.0                                                     # the raft lies inside the curve of the weave
add(slab, W(mf.concat([cbox(26, 1.2, 17).move(RU, WATER + 0.7, RD)] + [cbox(8, 1.4, 6).move(RU, WATER + 2.0, RD + 3.5)])), "#8a6a50"); add(flat, W(mf.concat([mf.cylinder(1.2, 17, 8).rotate(90, 0, 0).move(RU + x, WATER + 0.4, RD - 8.5) for x in (-11, 0, 11)])), "#2f6a62", refine=False)
for x, z, n in ((-9.6, 4, 3), (-5.4, 5, 2), (5.4, 5, 2), (9.6, 4, 3)):        # the wall of amplifiers
    for j in range(n):
        y = WATER + 1.4 + 3.1 * j; add(flat, W(facade(mf.box(3.9, 2.9, 2.2)).move(RU + x, y, RD + z)), "#2a2630", refine=False); add(flat, W(mf.concat([moved(prims.disc(1.1, 12), RU + x + q, y + 1.45, RD + z - 1.16, rx=-90) for q in (-0.0,)])), "#6a5a50", refine=False); add(glow, W(cbox(0.3, 0.3, 0.1).move(RU + x + 1.5, y + 2.6, RD + z - 1.2)), PINK, refine=False)
for k, (x, z, h, y) in enumerate(((-4.8, -4.0, 9.0, 1.3), (4.8, -4.2, 9.0, 1.3), (0, 0.6, 8.2, 2.7))):
    t.mover(t.part([(neon, W(pic("punk%d" % k, h * 224 / 392, h, 0, h / 2)).move(-C0[0], 0, -C0[2]), 1.35)], "pump", pivot=WP(RU + x, WATER + y, RD + z), world=True, d0=0.0, d1=0.9, period=2, phase=0.5 * (k % 2)))
for x, c in ((-12, PINK), (12, MINT)):
    a = V(RU + x, WATER + 1.6, RD - 2); b = V(RU - x * 1.6, WATER + 44, RD - 26); m = tk.beam(a, b, 0.5, 5.0, 8, 0.30); add(haze, W(m), c); add(rust, W(cbox(1.4, 1.2, 1.4).move(*a)), "#4a4650", refine=False)
for x, y, z, c, lv in ((0, 9, -9, "#ffd0a0", 1.5), (-8, 6, -7, PINK, 1.2), (8, 6, -7, MINT, 1.2)):
    t.lamp(WP(RU + x, WATER + y, RD + z), c, level=lv, at=7, reach=36)
u = np.linspace(0, 1, 13)
for x in (-12.6, 12.6):
    add(rust, W(beamline((RU + x, WATER + 1, RD + 7), (RU + x, WATER + 15, RD + 7), 0.16)), "#6a6058", refine=False)
q = np.stack([RU - 12.6 + 25.2 * u, WATER + 15 - 3.2 * 4 * u * (1 - u) * 0.8, np.full(13, RD + 7)], 1); add(glow, W(octa(q, 0.36)), SODIUM, refine=False)
for k in range(11):
    b, r = rng.uniform(-2.6, 0.6), rng.uniform(19, 27); u_, d_ = RU + r * math.cos(b), RD + r * math.sin(b)
    if near(u_, d_) > 13 and all(math.hypot(u_ - c[0], d_ - c[1]) > 7 for c in COLS):
        for mat, m, c in boat((ORANGE, PINK, MINT, ACID, COBALT)[k % 5], True):
            add(mat, W(moved(m, u_, WATER, d_, ry=rng.uniform(0, 360))), c, refine=False)
LAST = len(t.items); MIRROR = t.items[FIRST:LAST]
rip = []
for _ in range(620):                                                         # ripples: what tells the eye that the lower half is a reflection
    k = rng.integers(0, len(RL)); u_, d_ = RL[k, 0] + rng.normal() * 34, RL[k, 2] + rng.uniform(-10, 10)
    if abs(u_) < HALF - 3 and 2 < d_ < D - 2:
        a, b = rng.uniform(1.2, 5.5), rng.uniform(0.07, 0.20); m = facing(mf.Mesh([(u_ - a, WATER + 0.06, d_), (u_ + rng.uniform(-a, a) * 0.4, WATER + 0.06, d_ - b), (u_ + a, WATER + 0.06, d_ + b * 0.5), (u_, WATER + 0.06, d_ + b)], [(0, 1, 2), (0, 2, 3)]), (0, 1, 0)); m.C[:, :3] = np.float32(tk.rgb(("#05080a", "#05080a", "#1c4a4a", "#4a8a80", "#6a4a34")[rng.integers(5)])); rip.append(m)
add(flat, W(mf.concat(rip)), bake=False, soft=True, refine=False)
t.wall(T1 + 2.5, S("low") - 6, x0=-14.0, x1=14.0, y0=-900, y1=13.0); t.wall(S("low") - 5.5, S("portal") - 16, y0=-10.6, y1=40, x0=-70.0, x1=70.0); t.wall(S("portal") - 15.5, S("station") + 1.4, r=11.8)

# =============================================================================================== 6. the drowned station
VIS = 330.0; G0, G1, Q0, Q1 = S("station"), S("station_end"), S("tubes"), S("tubes_end"); drain(S("portal"), G0 + 0.5, "#ffb0b8", ribs=9)
add(slab, W(tk.ring_pipe(13.0, 1.1, 32, 6).move(0, PY, D - 0.6)), "#d0b8a8"); add(glow, W(tk.ring_pipe(12.0, 0.25, 40, 4).move(0, PY, D - 1.3)), PINK, refine=False); t.lamp(t.off(S("portal") + 14, 0, 6), SODIUM, level=1.4, at=9, reach=30)
q = np.radians(np.arange(0, 181, 15.0)); STN = np.concatenate([[(-23, -14.2), (23, -14.2)], np.stack([23 * np.cos(q), 2.0 + 13.5 * np.sin(q)], 1)])
m = t.loft(G0, G1, STN, inside=True, step=7); add(tiles, m, "#bab2a7"); SP_ = [tuple(p) for p in STN]
add(tiles, t.put(plate(SP_, 0, [EP], front=1), G0 + 0.1), "#b8b0a0"); add(water, t.loft(G0, G1, [(-13.4, -13.7), (13.4, -13.7)], step=10, closed=False), 1.6)
for sx in (-1, 1):                                                           # platforms: edge stripe, coping, benches, thin columns, globes
    add(slab, t.loft(G0, G1, sq(sx * 18.3, -10.2, 9.8, 8.0), step=14), "#b0a89c"); add(flat, t.loft(G0, G1, sq(sx * 13.7, -6.0, 0.8, 0.5), step=14), ACID, refine=False)
    bar(flat, G0, G1, sx * 22.7, 3.4, 0.4, 1.3, PINK, 14); bar(flat, G0, G1, sx * 22.7, -4.4, 0.4, 0.7, "#1a4a48", 14)
    for k, s in enumerate(np.arange(G0 + 9, G1 - 3, 14.0)):
        add(rust, t.put(mf.cylinder(0.42, 18.0, 7, False).move(0, -6.2, 0), s, sx * 19.0, 0), "#3a8a80", refine=False); add(rust, t.put(mf.cylinder(0.8, 0.9, 7).move(0, -6.2, 0), s, sx * 19.0, 0), "#c0a060", refine=False)
        add(glow, t.put(octa([(0, 0, 0)], 0.85), s + 7, sx * 18.2, 5.2), "#ffe6b0", refine=False); add(rust, t.put(beamline((0, 0, 0), (0, 5.6, 0), 0.08), s + 7, sx * 18.2, 5.8), "#4a4440", refine=False); t.lamp(t.off(s + 7, sx * 16.4, 4.0), "#ffd89a", level=0.66, at=10, reach=30)
        if k % 2:
            add(flat, t.put(mf.concat([mf.box(0.9, 0.3, 5).move(0, 1.0, 0), mf.box(0.25, 1.5, 5).move(sx * 0.6, 1.2, 0), mf.box(0.7, 1.0, 0.4).move(0, 0, -1.8), mf.box(0.7, 1.0, 0.4).move(0, 0, 1.8)]), s, sx * 21.0, -6.2), ("#c04a2a", "#2a6a8a")[k % 4 == 1], refine=False)
for sx, flip in ((-1, False), (1, True)):                                    # a shoal of masks swims along the tiles, the way you fly
    for k, s in enumerate(np.arange(G0 + 14, G1 - 8, 17.5)):
        y, sz = (-0.4, 0.9, -0.9, 0.5)[k % 4], (11.5, 13.0, 10.0, 12.0)[k % 4]; paint(t.put(pic("fish%d" % ((k + (sx > 0)) % 2), sz, sz * 200 / 384, flip=flip), s, sx * 22.1, y, ry=90 * sx, rz=0), 1.05)
shine(G0 + 4, G1, -13.5, "#ffd89a", 6.0, 1.7)
for s in (G0 + 40, G0 + 104):
    add(rust, t.put(cbox(9, 2.6, 0.5), s, 0, 11.6), "#16181e", refine=False); add(glow, t.put(mf.concat([facing(plate([(x + p * 0.72, y * 0.72) for p, y in ARROW], -0.3), (0, 0, -1)).move(0, 11.6, 0) for x in (-2.4, 0.3, 3.0)]), s, 0, 0), MINT, refine=False)
t.wall(G0 + 1.5, Q0 - 2.1, x0=-16.4, x1=16.4, y0=-8.5, y1=11.4)

# =============================================================================================== 7. two tubes, one train at a time
q = np.radians(np.linspace(-46.5, 140.0, 10)); TW = np.stack([9.5 + 12.4 * np.cos(q), 12.4 * np.sin(q)], 1); TWIN = np.concatenate([TW, [(-x, y) for x, y in TW[-2::-1]]]); TP = [tuple(p) for p in TWIN]
add(brick, t.loft(G1 - 0.3, Q0 + 0.3, STN, inside=True, step=6), "#c8b8ff"); add(slab, t.put(rib(STN, 0.8, 1.6), G1), "#b8c0b0", refine=False); add(water, t.loft(G1, Q0, [(-22.6, -13.8), (22.6, -13.8)], step=8, closed=False), 1.5)
add(brick, t.loft(Q0, Q1 - 0.4, TWIN, inside=True, step=6), "#c8b8ff"); add(tiles, t.put(plate(SP_, 0, [TP]), Q0 + 0.1), "#d0c8b8"); rt = rib(TWIN, 0.5, 1.2)
for s in np.arange(Q0 + 7.0, Q1 - 1, 12.0):
    add(slab, t.put(rt, s), "#a89c90", refine=False)
for sx in (-1, 1):
    for x in (-2.5, 2.5):
        bar(rust, Q0 + 46, Q1 - 46, sx * 9.5 + x, -8.5, 0.35, 0.45, "#d0c8c0", 14)
    for s in np.arange(Q0 + 48, Q1 - 48, 4.0):
        add(flat, t.put(cbox(7.4, 0.3, 1.1), s, sx * 9.5, -8.8), "#4a3a30", refine=False)
    for a, b in ((Q0 + 1, Q0 + 46), (Q1 - 46, Q1 - 1)):                       # the cuttings the train dives into
        add(flat, t.loft(a, b, [(sx * 9.5 - 6.2, -8.9), (sx * 9.5 + 6.2, -8.9)], step=45, closed=False), "#050608", bake=False, refine=False)
        for j in range(9):                                                    # painted steps lead down into the dark
            u = (j + 0.5) / 9; g = a + (b - a) * u; n = 0.2 + 0.8 * (u if a < Q0 + 2 else 1 - u); add(flat, facing(t.loft(g - 1.1, g + 1.1, [(sx * 9.5 - 5.6 * n, -8.84), (sx * 9.5 + 5.6 * n, -8.84)], step=3, closed=False), (0, 1, 0)), np.asarray(tk.rgb((MINT, PINK)[sx > 0])[:3]) * (0.12 + 0.55 * n * n), bake=False, refine=False)
        bar(flat, a, b, sx * 9.5 - 6.4, -8.7, 0.5, 0.6, ORANGE, 24); bar(flat, a, b, sx * 9.5 + 6.4, -8.7, 0.5, 0.6, ORANGE, 24)
    for s in np.arange(G1 + 8, Q1 - 2, 18.0):
        if abs(s - Q0) < 3:
            continue
        bend = s < Q0; col = MINT if bend and sx < 0 else "#7fdcff"; add(rust, t.put(cbox(0.6, 0.9, 3.0), s, sx * 21.0, 1.8), "#5a605c", refine=False); add(glow, t.put(cbox(0.3, 0.45, 2.5), s, sx * 20.6, 1.8), col, refine=False); t.lamp(t.off(s, sx * 17.5, 2.6), col, level=1.05 if bend else 0.9, at=9, reach=28)
for s in np.arange(G1 + 14, Q0 - 6, 22.0):
    sodium(s, vert=13.6, level=0.6)
for s in np.arange(Q0 + 16, Q1, 24.0):
    for sx in (-1, 1):
        sodium(s, vert=11.2, level=0.55, w=2.0, at=9, lat=sx * 9.5)
bar(slab, Q0 + 2, Q1 - 2, 0, -8.6, 3.6, 1.0, "#a09488", 14)
for sx, col in ((-1, MINT), (1, PINK)):                                       # the two tubes wear two colors
    for y, h in ((4.0, 0.9), (5.4, 0.35)):
        lt = reach_of(np.stack([12.4 * np.cos(np.radians(np.arange(0, 360, 10))), 12.4 * np.sin(np.radians(np.arange(0, 360, 10)))], 1), math.asin(y / 12.4)) * math.cos(math.asin(y / 12.4)) - 0.35; m = t.loft(Q0 + 1, Q1 - 1, [(sx * (9.5 + lt), y - h / 2), (sx * (9.5 + lt - 0.12 * h), y + h / 2)], step=14, closed=False); m = mf.concat([facing(q, -sx * t.right(Q0 + 60)) for q in (m,)]); add(glow, m, tk.rgb(col) * 0.8, refine=False)
CARL, CARH, NC = 21.0, 12.0, 3                                               # car length and height, cars a train
fc = pic("face", 11.0, 12.4).move(0, 0, -0.08); fc = moved(fc, ry=180)        # the train runs toward +z of its own frame
sd = mf.concat([moved(pic("side", CARL - 0.6, 10.6, flip=sx < 0), sx * 5.32, 0.2, 0, ry=-90 * sx) for sx in (-1, 1)])


def car(first):
    b = facade(cbox(10.5, CARH, CARL - 0.8)); rows = [(flat, b, "#5a4a8a"), (neon, sd, 1.0), (rust, mf.concat([cbox(3.4, 0.8, 4.6).move(0, CARH / 2 + 0.4, z) for z in (-6, 1.5)] + [cbox(9.0, 0.3, 0.5).move(0, CARH / 2 + 0.1, z) for z in (-9.4, -2.2, 5.2, 9.0)]), "#c0b8b0"), (glow, mf.concat([cbox(0.35, 0.35, CARL - 1.2).move(sx * 5.2, CARH / 2 + 0.1, 0) for sx in (-1, 1)]), PINK)]
    if first:
        rows += [(neon, moved(fc, 0, 0.1, CARL / 2 - 0.3), 1.1)] + [(haze, tk.beam((x, -2.1, CARL / 2), (x * 1.15, -3.4, CARL / 2 + 46), 1.0, 5.0, 8, 0.30), "#ffd98a") for x in (-3.0, 3.0)]
    return rows


TRAIN, trains = 48.0, []
for sx, ph in ((1, 0.0), (-1, 24.0)):
    up_ = lambda s: -1.9 - 15.5 * (1 - tk.smoothstep(Q0 + 2, Q0 + 50, s)) - 15.5 * tk.smoothstep(Q1 - 50, Q1 - 2, s)  # noqa: E731
    live = [t.off(s, sx * 9.5, float(up_(s))) for s in np.arange(Q1 - 2, Q0 + 1, -6.0)]; ln = float(np.sum(np.linalg.norm(np.diff(live, axis=0), axis=1))); back = 13.2 * TRAIN - ln; dn = (back - ln) / 2; pts = live + [live[-1] - V(0, dn, 0), live[0] - V(0, dn, 0)]
    per = float(np.sum(np.linalg.norm(np.roll(pts, -1, 0) - np.array(pts), axis=1))); v_ = per / TRAIN
    for k in range(NC):
        trains.append(t.part(car(k == 0), "path", path=pts, world=True, d1=v_, period=TRAIN, phase=ph - k * CARL / v_, window=(0.0, ln / v_), shapes=[tk.box((0, 0, 0), (5.4, 6.3, CARL / 2))], name="car"))
    BUSY = (ln + NC * CARL) / v_                                              # signals over the tubes: red while a train owns the track
    q = np.radians(np.linspace(-40.0, 138.0, 22)); arch = t.put(mf.tube([(sx * (9.5 + 12.9 * math.cos(b)), 12.9 * math.sin(b), 0) for b in q], 0.42, 5, False), Q0 - 0.9)
    for col, win in (("#ff2a1a", (TRAIN - 10, BUSY - 4)), ("#38ff9a", (BUSY - 4, TRAIN - 10))):       # the mouth itself is the signal: red while a train owns the tube
        t.mover(t.part([(glow, mf.concat([arch, t.put(octa([(sx * 3.4, 12.3, 0)], 1.25), Q0 - 1.6)]), col)], "hold", pivot=(0, 0, 0), world=True, period=TRAIN, phase=ph, window=win))
add(rust, t.put(mf.concat([cbox(10.6, 3.6, 0.7).move(0, 12.3, 0), cbox(0.5, 3, 0.5).move(0, 14.4, 0)]), Q0 - 0.6), "#14161c", refine=False)
trains.append(t.part((), "hold", s=Q0, vert=-30, period=TRAIN / 2, name="horn"))   # the last part sets how often the horn blows
t.hazard("THE TRAIN", (Q0 + Q1) / 2, trains, sound="hz_train", reach=84, solid=True, cue="hz_train_horn", cue_beat=TRAIN / 2 - 5)
t.wall(Q0 - 2, Q1 + 0.4, x0=-20.4, x1=20.4, y0=-8.5, y1=8.6)

# =============================================================================================== 8. up the overflow shaft
VIS = 340.0; U0, U1 = S("shaft"), S("shaft_end"); q = t.P[int(U0) + 40:int(U1) - 40]; q = np.linalg.lstsq(np.c_[2 * q[:, 0], 2 * q[:, 2], np.ones(len(q))], q[:, 0] ** 2 + q[:, 2] ** 2, rcond=None)[0]; print("  shaft: turns on a radius of %.1f m" % math.sqrt(q[2] + q[0] ** 2 + q[1] ** 2)); CC = V(q[0], t.at(U0)[1], q[1]); RS, RC = 66.0, 20.0; YB, YT = CC[1] - 17.0, float(t.at(U1)[1]) + 24.0
rad = lambda P: np.hypot(P[:, 0] - CC[0], P[:, 2] - CC[2])  # noqa: E731
P12 = tk.circle(12.4, 16); XP = [tuple(p) for p in P12]


def in_tun(P):
    a = local(P, Q1, U0 + 10); b = local(P, U1 - 10, S("mouth")); return (inside(EGG, a[1], a[2]) & (a[0] > Q1 + 1) & (a[0] < U0 + 8)) | (inside(P12, b[1], b[2]) & (b[0] > U1 - 8))


add(brick, t.put(plate([(-22, -9.2), (22, -9.2), (22, 12.6), (-22, 12.6)], 0, [[(x * 0.985, y) for x, y in ngon(0, -0.6, 11.9, 16)]]), Q1 - 0.5), "#a89c94")
s0 = U0 - 44; m = t.loft(Q1, U0 + 2, EGG, step=5, inside=True); add(brick, carve(m, lambda P: rad(P) < RS), 1.0)
for s in np.arange(Q1 + 6, U0 - 48, 12.0):
    add(slab, t.put(RIB, s), "#a89a94", refine=False)
for s in (Q1 + 12, Q1 + 30):
    sodium(s, level=1.0)
add(water, t.loft(Q1, U0 - 50, [(-4.6, -12.7), (4.6, -12.7)], step=10, closed=False), 1.5)
for prof, sa, sb in ((EGG, Q1 + 2, U0), (P12, S("mouth") - 2, U1)):           # lips where the tunnels open into the shaft
    ring = []
    for q in np.linspace(0, 360, 33)[:-1]:
        lt, vt = onwall(prof, q); w = np.array([t.off(s, lt, vt) for s in np.linspace(sa, sb, 160)]); k = np.flatnonzero(rad(w) < RS); ring.append(w[k[0]] if len(k) else w[-1])
    add(slab, mf.tube(ring + [ring[0]], 0.95, 6, False), "#d8c0b0", refine=False)
wall_ = mf.lathe([(RS, y) for y in np.arange(YB, YT + 1, (YT - YB) / 16)], 60).move(CC[0], 0, CC[2]); wall_.I = wall_.I[:, ::-1]; wall_.N = -wall_.N; add(brick, carve(wall_, in_tun), "#ffc8a0")
core = mf.lathe([(RC, y) for y in np.arange(YB, YT - 21, 11.0)] + [(RC + 1.5, YT - 18), (RC + 5, YT - 14), (RC + 6, YT - 12.5), (RC + 4.5, YT - 11.6), (RC - 3, YT - 16)], 28).move(CC[0], 0, CC[2]); add(slab, core, "#8a8e86")
add(water, facing(mf.Mesh([(CC[0] + RS * math.cos(q), YB + 0.5, CC[2] + RS * math.sin(q)) for q in np.arange(24) * math.pi / 12], [(0, i, i + 1) for i in range(1, 23)], None, [(RS * math.cos(q), RS * math.sin(q)) for q in np.arange(24) * math.pi / 12]), (0, 1, 0)), 1.6)
for q in np.arange(0, 360, 30.0):                                             # the roof: iron spokes, a grate, and the orange night behind it
    add(rust, mf.beam((CC[0] + 6 * math.cos(math.radians(q)), YT - 1, CC[2] + 6 * math.sin(math.radians(q))), (CC[0] + RS * math.cos(math.radians(q)), YT - 1, CC[2] + RS * math.sin(math.radians(q))), 1.3, 1.8), "#5a4a40", refine=False)
for r in (20, 36, 52):
    add(rust, moved(tk.ring_pipe(r, 0.5, 36, 4), CC[0], YT - 1, CC[2], rx=90), "#5a4a40", refine=False)
for q in np.arange(0, 360, 60.0):
    t.lamp(CC + V(40 * math.cos(math.radians(q)), YT - 8 - CC[1], 40 * math.sin(math.radians(q))), "#ff8a4a", level=1.0, at=22, reach=66); t.lamp(CC + V(42 * math.cos(math.radians(q)), -10, 42 * math.sin(math.radians(q))), MINT, level=0.9, at=14, reach=46)
for k, s in enumerate(np.arange(U0 - 24, U1 + 22, 13.0)):                      # the light climbs with you, on the wall and on the core
    add(rust, t.put(cbox(0.7, 0.9, 3.4), s, -15.5, 5.6), "#6a6058", refine=False); add(glow, t.put(cbox(0.4, 0.5, 2.8), s, -15.0, 5.6), SODIUM, refine=False)
    if k % 2 == 0:
        t.lamp(t.off(s, -2, 9), SODIUM, level=1.15, at=16, reach=52)
    if k % 3 == 0 and U0 < s < U1:
        t.lamp(t.off(s, 19, 0), MINT, level=1.1, at=11, reach=40)
m = t.loft(U0 - 16, U1 + 10, sq(-14.9, -12.4, 3.4, 0.7), step=6); add(slab, m, "#a09488", refine=False); strip(U0 - 14, U1 + 8, -13.4, -12.0, 2.0, "rail", "#c0a880", step=6)
for k, s in enumerate(np.arange(U0 + 12, U1 - 4, 25.0)):                       # hands, painted one above the other, climbing
    paint(t.put(pic("hand", 13.4, 13.4), s, -15.0, -1.4 + (1.2 if k % 2 else -0.8), ry=-90, rz=(16, -14)[k % 2]), tk.rgb((PINK, MINT, ACID, ORANGE, COBALT)[k % 5]) * 1.08)
m = []
for k in range(60):                                                          # wet streaks on the core
    q, y, h = rng.uniform(0, 2 * math.pi), rng.uniform(YB + 6, YT - 40), rng.uniform(5, 22); e = 0.007 * rng.uniform(0.6, 2.4); r = RC + 0.35; m.append(facing(mf.Mesh([(CC[0] + r * math.cos(q + a), yy, CC[2] + r * math.sin(q + a)) for a, yy in ((-e, y), (e, y), (e * 0.5, y + h), (-e * 0.5, y + h))], [(0, 1, 2), (0, 2, 3)]), (math.cos(q), 0, math.sin(q))))
add(glow, mf.concat(m), tk.rgb("#8fe8d0") * 0.42, refine=False)
for k in range(3):
    m = []
    for j in range(46):
        q, y, h, ln = rng.uniform(0, 2 * math.pi), rng.uniform(-14, 14), rng.uniform(0.10, 0.28), rng.uniform(3, 8); r = RC + rng.uniform(1.6, 4.6); c = V(r * math.cos(q), r * math.sin(q)); e = V(-math.sin(q), math.cos(q)) * h; m.append(facing(mf.Mesh([(*(c - e), y), (*(c + e), y), (*(c + e * 0.5), y + ln), (*(c - e * 0.5), y + ln)], [(0, 1, 2), (0, 2, 3)]), (math.cos(q), math.sin(q), 0)))
    a, b = YT - 14, YB + 14; tot = 2 * (a - b) + 2 * math.sqrt(2); v_ = tot / 24; t.mover(t.part([(glow, mf.concat(m), "#d8fff0")], "path", path=[(CC[0], a, CC[2]), (CC[0], b, CC[2]), (CC[0] + 1, b, CC[2] + 1), (CC[0] + 1, a, CC[2] + 1)], world=True, d1=v_, period=24, phase=4 * k, window=(0, (a - b) / v_)))
m = t.loft(U0 + 4, U1 - 6, [(29.5, -4.5), (29.5, 6.5)], step=5, closed=False); m = facing(m, (0, 1, 0)); g = m.P[m.I]; n = np.cross(g[:, 1] - g[:, 0], g[:, 2] - g[:, 0]); c = g.mean(1) - CC; bad = n[:, 0] * c[:, 0] + n[:, 2] * c[:, 2] < 0; m.I[bad] = m.I[bad][:, ::-1]
s_, la, ve = local(m.P.astype(float), U0 + 2, U1 - 4); m.UV = np.float32(np.stack([m.UV[:, 0] * 0.41 / 11 * 8 if np.ptp(m.UV[:, 0]) > 250 else m.UV[:, 0] / 11 * 8, np.where(ve > 1, 8.0, 0.0)], 1)); add(eel, m, 1.0, bake=False)      # the eel winds up the tower with you
for k in range(6):                                                           # orange dusk falling through the grate
    q = 2 * math.pi * k / 6 + 0.3; r = (38, 50, 30)[k % 3]; add(haze, shaft_of(CC[0] + r * math.cos(q), CC[2] + r * math.sin(q), 4.2, YB, YT - 2, (0.01, 0.13), 1.5), "#ff9a58")
SK = U0 + 196; arm, shp = [], []                                              # the skimmer: four arms sweep the shaft like the hands of a clock
for q in (0, 90, 180, 270):
    c, s_ = math.cos(math.radians(q)), math.sin(math.radians(q)); shp.append(tk.capsule((RC * c, 0, RC * s_), (62 * c, 0, 62 * s_), 1.35)); L_ = 62 - RC; mm = 0.5 * (62 + RC); A_ = lambda m: moved(m, mm * c, 0, mm * s_, ry=-q)  # noqa: E731,B023
    arm += [(rust, A_(mf.concat([cbox(L_, 0.7, 0.7).move(0, 0.9, 0), cbox(L_, 0.7, 0.7).move(0, -0.7, -0.9), cbox(L_, 0.7, 0.7).move(0, -0.7, 0.9)] + [mf.beam((x, -0.7, -0.9), (x + 3.5, 0.9, 0), 0.3) for x in np.arange(-L_ / 2, L_ / 2 - 3, 7.0)] + [mf.beam((x, -0.7, 0.9), (x + 3.5, 0.9, 0), 0.3) for x in np.arange(-L_ / 2, L_ / 2 - 3, 7.0)])), "#d08040"), (glow, A_(mf.concat([octa([(x, 0.0, z) for x in np.arange(-L_ / 2 + 4, L_ / 2, 8.0) for z in (-1.4, 1.4)], 0.42), octa([(L_ / 2, 0, 0)], 1.2)])), "#ff3a1e")]
arm.append((rust, mf.lathe([(RC - 1, -2.4), (RC + 0.8, -2.2), (RC + 2.4, -1.4), (RC + 2.4, 1.4), (RC + 0.8, 2.2), (RC - 1, 2.4)], 24), "#a06a40"))
t.hazard("SKIMMER ARMS", SK, t.part(arm, "spin", pivot=(CC[0], float(t.at(SK)[1]), CC[2]), world=True, axis=(0, 1, 0), a1=-11.25, shapes=shp), sound="hz_wheel", reach=18)
t.wall(Q1 + 0.5, U0 - 26, r=11.8); t.wall(U0 - 25.5, U0 - 2, x0=-11.0, x1=22.0, y0=-11.5, y1=20); t.wall(U0 - 1.5, U0 + 200, x0=-12.6, x1=25.0, y0=-9.6, y1=20.0); t.wall(U0 + 200.5, U1 - 14, x0=-12.6, x1=22.0, y0=-9.6, y1=17.5); t.wall(U1 - 13.5, U1 + 2, x0=-11.8, x1=16.0, y0=-9.6, y1=14.0)

# =============================================================================================== 9. the turbine, the spillway, and out
X0, X1 = U1 - 2, S("mouth"); m = t.loft(X0, X1, P12, step=5, inside=True); add(brick, carve(m, lambda P: rad(P) < RS), "#ff9a78")
for s in np.arange(U1 + 48, X1 - 1, 9.0):
    add(rust, t.put(tk.ring_pipe(12.0, 0.45, 28, 5), s), ("#e8b45a", "#5ac8b0")[int(round((s - U1 - 48) / 9)) % 2], refine=False)
for s in np.arange(U1 + 56, X1 - 4, 18.0):
    sodium(s, vert=11.3, level=1.0)
TB = U1 + 85; bl, sh = [], []
for q in (0, 120, 240):
    b = mf.Mesh([(-0.9, 1.5, -0.9), (0.9, 1.5, 0.9), (2.9, 10.9, 1.5), (-2.6, 11.4, -1.5)], [(0, 1, 2), (0, 2, 3)]); b = facing(b, (0, 0, -1)); e = b.copy(); e.P[:, 2] += 0.25; e = facing(e, (0, 0, 1)); bl += [moved(b, rz=q), moved(e, rz=q)]; r = math.radians(q); sh += [tk.capsule((0, 0, 0), (-11 * math.sin(r) + x * math.cos(r), 11 * math.cos(r) + x * math.sin(r), 0), 0.9) for x in (-1.6, 0.2, 2.0)]
edge_ = mf.concat([moved(cbox(5.4, 0.35, 0.5).move(0.1, 10.9, 0), rz=q) for q in (0, 120, 240)])
t.hazard("TURBINE", TB, t.part([(rust, mf.concat(bl), "#e0a060"), (rust, mf.concat([tk.moved(mf.cylinder(2.0, 3.0, 12), 0, 0, -1.5, rx=90), tk.moved(mf.cone(2.0, 2.2, 12), 0, 0, -1.4, rx=-90)]), "#8a8a80"), (glow, edge_, "#ff3a1e")], "spin", s=TB, a1=22.5, shapes=sh + [tk.capsule((0, 0, -2), (0, 0, 2), 2.0)]), sound="hz_wheel", reach=3)
for sg in (-1, 1):
    t.lamp(t.off(TB - 9, sg * 5, 6), "#ffd0a0", level=1.1, at=8, reach=24)
t.wall(U1 + 2.5, X1 + 2.9, r=11.4)
VIS = 0.0; MY = float(t.at(X1)[1]); add(brick, t.put(plate([(-52, -54), (52, -54), (52, 32), (-52, 32)], 0, [XP], front=1), X1 + 0.1), "#b8aca4"); add(slab, t.put(tk.ring_pipe(13.0, 1.2, 28, 6), X1 + 0.6), "#c8b8a8")
Y1 = S("basin") + 12
trough = lambda s: [(-15.5, 1.0), (-15.5, -13.4), (15.5, -13.4), (15.5, 1.0)]  # noqa: E731
add(slab, t.loft(X1, Y1 - 14, trough, step=4, closed=False, inside=False), "#a8a098"); add(water, t.loft(X1, Y1 - 6, [(-13.0, -13.0), (13.0, -13.0)], step=3, closed=False), 2.2)
m = []
for _ in range(150):                                                         # white water racing down the chute
    s, x, a, b = rng.uniform(X1, Y1 - 4), rng.uniform(-13, 13), rng.uniform(0.15, 0.5), rng.uniform(1.5, 5); m.append(facing(mf.Mesh([(x - a, -12.7, -b), (x + a, -12.7, -b * 0.6), (x + a * 0.6, -12.7, b), (x - a * 0.4, -12.7, b * 0.7)], [(0, 1, 2), (0, 2, 3)]), (0, 1, 0)).transform(_frame(s, 0)))
add(glow, mf.concat(m), "#a8e8d8", refine=False, soft=True); q = t.at(Y1 - 2); f = t.fwd(Y1 - 2); r_ = t.right(Y1 - 2)
foam = [q * [1, 0, 1] + r_ * rng.uniform(-17, 17) + f * rng.uniform(-9, 20) + V(0, rng.uniform(-0.2, 1.2), 0) for _ in range(70)]; add(flat, octa(foam, rng.uniform(0.6, 2.2, 70)), "#a8d8cc", refine=False, soft=True, bake=False)
for sx in (-1, 1):
    for s in np.arange(X1 + 6, Y1 - 12, 11.0):
        add(rust, t.put(mf.cylinder(0.25, 4.2, 6).move(0, 1, 0), s, sx * 15.5, 0), "#5a5048", refine=False); add(glow, t.put(octa([(0, 5.6, 0)], 0.7), s, sx * 15.5, 0), (SODIUM, MINT)[sx > 0], refine=False); t.lamp(t.off(s, sx * 13.5, 4), SODIUM, level=0.9, at=10, reach=34)
for s in np.arange(Y1 + 14, S("canal") + 6, 21.0):                             # street lamps standing in the flood, leaning
    for sx in (-1, 1):
        c = t.at(s) + t.right(s) * sx * 21.0; c[1] = 0
        if away(c, 19.4):
            tl = rng.uniform(-5, 5); f = t.fwd(s); yaw = math.degrees(math.atan2(f[0], f[2])); put_at([(rust, mf.concat([mf.cylinder(0.32, 15, 6, False).move(0, -1, 0), mf.beam((0, 14, 0), (-sx * 3.4, 15.2, 0), 0.3), cbox(1.8, 0.4, 0.9).move(-sx * 3.6, 15.2, 0)]), "#6a625a"), (glow, cbox(1.5, 0.25, 0.7).move(-sx * 3.6, 14.9, 0), SODIUM), (glow, octa([(0, 1.0, 0)], 0.01), SODIUM)], c, yaw); t.lamp(c + V(0, 14, 0) - t.right(s) * sx * 3.6, SODIUM, level=1.05, at=11, reach=40)
for s in np.arange(Y1 + 6, S("canal"), 5.0):
    for sx in (-1, 1):
        if rng.random() < 0.7:
            p = t.at(s) + t.right(s) * (sx * 15.8 + rng.uniform(-1.4, 1.4)); a = rng.uniform(0.5, 2.0); f, r_ = t.fwd(s) * [1, 0, 1], t.right(s); add(glow, facing(mf.Mesh([p * [1, 0, 1] + V(0, 0.1, 0) + r_ * x + f * z for x, z in ((-a, 0), (0, -0.3), (a, 0), (0, 0.3))], [(0, 1, 2), (0, 2, 3)]), (0, 1, 0)), tk.rgb(SODIUM) * 0.55, refine=False)
for k in range(12):
    s = Y1 + 24 + 22 * k; c = t.at(s) + t.right(s) * (-1) ** k * 24; c[1] = 0
    if away(c, 20):
        put_at(boat((PINK, ORANGE, MINT, BONE)[k % 4], True), c, rng.uniform(0, 360))
for s in (S("basin") + 60, S("basin") + 118, S("basin") + 196, S("basin") + 262):   # bunting and bulbs from roof to roof
    u = np.linspace(-1, 1, 17); q = np.stack([u * 27, 21 + 5.0 * u ** 2, 0 * u], 1); add(rust, t.put(wire(q, 0.08), s), "#4a4440", refine=False); add(glow, t.put(octa(q[1:-1], 0.34), s), (SODIUM, PINK, MINT, SODIUM)[int(s) % 4], refine=False)
t.wall(X1 + 3, Y1 - 14, x0=-14.0, x1=14.0, y0=-12.2, y1=60.0); RK = S("basin") + 147; t.wall(Y1 - 13.5, RK - 12, x0=-18.4, x1=18.4, y0=-13.0, y1=21.0); t.wall(RK - 11.9, RK + 12, x0=-18.4, x1=18.4, y0=-13.0, y1=17.4); t.wall(RK + 12.1, L - 318.5, x0=-18.4, x1=18.4, y0=-13.0, y1=21.0)

# =============================================================================================== the other hazards
SJ = B0 - 52; JL = 15.5                                                       # burst valves: a jet from the left, a jet from the right
def jet(sx, vert, ph):  # noqa: E302
    m = mf.lathe([(0.0, 0.0), (0.55, 0.0), (0.8, JL * 0.5), (1.25, JL), (0.0, JL + 0.6)], 9); m = moved(m, rz=-90 if sx < 0 else 90); tip = octa([(rng.uniform(0, 1.8), rng.uniform(-1.6, 1.6), rng.uniform(-1.6, 1.6)) for _ in range(14)] + [(-rng.uniform(0, 9), 1.15 * math.cos(q), 1.15 * math.sin(q)) for q in rng.uniform(0, 6.3, 12)], np.append(rng.uniform(0.4, 0.95, 14), rng.uniform(0.15, 0.4, 12))); tip.P[:, 0] *= -sx; tip.I = tip.I[:, ::-1] if sx > 0 else tip.I; tip = tip.move(-sx * JL, 0, 0); m.C[:, :3] *= np.float32(0.75 + 0.25 * np.clip(np.abs(m.P[:, :1]) / JL, 0, 1));
    return t.part([(glow, m, "#8fe8dc"), (glow, tip, "#f0fffa")], "shoot", s=SJ, lat=sx * 13.2, vert=vert, slide=(-sx, 0, 0), d0=-JL - 3, d1=0.0, phase=ph, period=4, shapes=[tk.capsule((0, 0, 0), (-sx * JL, 0, 0), 1.35)])


t.hazard("BURST VALVES", SJ, [jet(-1, 1.7, 0), jet(1, -1.7, 2)], sound="hz_waterfall", reach=3)
for sx, v_ in ((-1, 1.7), (1, -1.7)):
    add(rust, t.put(moved(mf.pipe(2.5, 1.5, 1.4, 12), rz=90 * sx), SJ, sx * 11.9, v_), "#e08040", refine=False); add(glow, t.put(moved(tk.ring_pipe(2.7, 0.18, 14, 4), ry=90), SJ, sx * 10.9, v_), "#ff3a1e", refine=False); t.lamp(t.off(SJ - 5, sx * 7, v_), "#b8fff0", level=0.9, at=6, reach=20)
FD = PL / 2; blades, sh = [], []                                              # the slow fan that blocks half the pipe
for q in (0, 180):
    pts = [(0, 0)] + [(8.4 * math.cos(b), 8.4 * math.sin(b)) for b in np.radians(np.linspace(q - 42, q + 42, 8))]; blades += [plate(pts, -0.3), plate(pts, 0.3, front=1)]; sh += [tk.capsule((0, 0, 0), (7.9 * math.cos(b), 7.9 * math.sin(b), 0), 0.95) for b in np.radians((q - 34, q - 17, q, q + 17, q + 34))]
fan = tk.Part([(rust, mf.concat(blades), "#e09050"), (rust, tk.moved(mf.cylinder(1.4, 2.2, 10), 0, 0, -1.1, rx=90), "#6a6a64"), (glow, mf.concat([mf.beam((1.5 * math.cos(b), 1.5 * math.sin(b), -0.45), (8.3 * math.cos(b), 8.3 * math.sin(b), -0.45), 0.24) for b in np.radians((-42, 42, 138, 222))]), "#ff3a1e")], "spin", PO + PD * FD, R_PIPE, (0, 0, 1), (0, 1, 0), 0, 4, 0, 11.25, 0, 0, None, None, sh, "fan")
ISLE = []                                                                     # solid ground between the pipe and the bend: 16 m from the line, so it starts 3.5 m behind the brick
q = t.P[int(B0):int(B1) + 1] - PO; lie = np.abs(q @ PRt); lon = np.abs(q @ PD - PL / 2)
for h in (12.0, 20.0, 27.0, 33.0):
    w = float(lie[lon < h + 10].min()) - 16.0 - PR - 1.5
    if w > 3:
        ISLE.append((h, w / 2))
print("  the ground between bend and pipe:", ["%.0f m long, %.0f m wide" % (2 * h, 2 * w) for h, w in ISLE], "shortcut %.0f m against %.0f m" % (PL, B1 - B0))
hard = [tk.Part((), "hold", PO + PD * PL / 2, R_PIPE, (0, 0, 1), (0, 1, 0), 0, 4, 0, 0, 0, 0, None, None, [tk.box((-(PR + 1.5 + w), 0, 0), (w, 10, h)) for h, w in ISLE], "brick")]
t.hazard("SLOW FAN", B0 - 26, [fan] + hard, sound="hz_wheel", reach=2, solid=True)   # announced on the straight before the pipe: rivals who plan for it in the bend hold their offset and drift into the wall


def basket(s, ph, side):
    """A rescue basket on a long rope from the vault: orange wire, a lamp, somebody's rubber duck."""
    ln = float(SP + 6 - t.at(s)[1]); rope = [beamline((0, 0, 0), (0, -ln + 5.6, 0), 0.16)] + [beamline((0, -ln + 5.6, 0), (x, -ln + 2.2, z), 0.12) for x in (-2.4, 2.4) for z in (-2.4, 2.4)]; hoop = [cbox(5.4, 0.45, 0.45).move(0, -ln + y, z) for y in (2.2, 0.2, -2.0) for z in (-2.6, 2.6)] + [cbox(0.45, 0.45, 5.4).move(x, -ln + y, 0) for y in (2.2, 0.2, -2.0) for x in (-2.6, 2.6)] + [cbox(0.4, 4.4, 0.4).move(x, -ln, z) for x in (-2.6, 0, 2.6) for z in (-2.6, 2.6)] + [cbox(5.2, 0.3, 5.2).move(0, -ln - 2.1, 0)]
    return t.part([(rust, mf.concat(rope), "#c0b090"), (glow, mf.concat(hoop), tk.rgb(ORANGE) * 0.80), (glow, octa([(0, -ln + 5.4, 0)], 0.9), "#fff0c0"), (flat, mf.concat([mf.sphere(1.3, 8, 6).move(0, -ln - 0.9, 0), mf.sphere(0.8, 8, 6).move(0, -ln + 0.7, -0.7)]), ACID)], "swing", s=s, lat=side, vert=ln, level=True, a1=23, period=8, phase=ph, shapes=[tk.box((0, -ln, 0), (2.9, 2.7, 2.9)), tk.capsule((0, -8, 0), (0, -ln + 2, 0), 0.35)])


SB1, SB2 = S("weave") + 44, S("weave") + 150
t.hazard("RESCUE BASKET", SB1, basket(SB1, 0, 0.0), sound="hz_reel", reach=3); t.hazard("RESCUE BASKETS", SB2, [basket(SB2, 1, -2.0), basket(SB2 + 9, 5, 2.0)], sound="hz_reel", reach=13)
for s in (SB1, SB2):
    t.lamp(t.off(s - 9, 0, 9), "#ffd0a0", level=0.9, at=10, reach=30)
SC = G0 + 95; ck = [moved(pic("clock", 7.6, 7.6), 0, -10.2, -0.62), moved(pic("clock", 7.6, 7.6), 0, -10.2, 0.62, ry=180)]
t.hazard("STATION CLOCK", SC, t.part([(neon, mf.concat(ck), 1.0), (rust, mf.concat([tk.moved(mf.cylinder(3.9, 1.1, 20, False), 0, -10.2, -0.55, rx=90), cbox(0.5, 6.8, 0.5).move(0, -3.2, 0)]), "#c0503a"), (glow, tk.ring_pipe(4.1, 0.17, 28, 4).move(0, -10.2, 0), "#ff3a1e")], "swing", s=SC, vert=11.6, a1=58, period=8, shapes=[tk.capsule((0, -10.2, -0.3), (0, -10.2, 0.3), 3.8), tk.capsule((0, 0, 0), (0, -7, 0), 0.4)]), sound="hz_reel", reach=4); add(rust, t.put(cbox(6, 1.4, 2.2), SC, 0, 13.2), "#5a5a54", refine=False)
SR = S("basin") + 147; f, r_ = t.fwd(SR), t.right(SR); y0 = 0.0                # the trash rake: a trolley drags its comb across the street and back
A0, A1 = t.at(SR) - r_ * 21, t.at(SR) + r_ * 21; A0[1] = A1[1] = 34.0; way = [A0, A1, A1 + V(0, 0.4, 0), A0 + V(0, 0.4, 0)]
comb = mf.concat([cbox(1.6, 1.4, 9).move(0, 0, 0), cbox(0.9, 10.5, 0.9).move(0, -6, -2.6), cbox(0.9, 10.5, 0.9).move(0, -6, 2.6), cbox(1.2, 1.2, 8.4).move(0, -11, 0)] + [moved(mf.cone(0.42, 15.5, 6), 0, -11.5, z, rx=180) for z in np.linspace(-3.7, 3.7, 6)])
trash = mf.concat([cbox(1.7, 1.5, 1.3).rotate(20, 30, 10).move(0.8, -21, -2), mf.cylinder(0.8, 1.8, 8).rotate(70, 10, 0).move(-0.5, -18, 1.2), tk.ring_pipe(1.2, 0.35, 12, 5).move(0.6, -23.5, 1.5)])
t.hazard("TRASH RAKE", SR, t.part([(rust, comb, "#d08850"), (flat, trash, PINK), (glow, mf.concat([octa([(0, -26.6, z) for z in np.linspace(-3.7, 3.7, 6)], 0.5), cbox(1.5, 0.35, 8.6).move(0, -10.2, 0)]), "#ff3a1e"), (glow, octa([(0, 1.4, 0)], 0.9), SODIUM)], "path", path=way, world=True, d1=5.3, shapes=[tk.box((0, -12, 0), (1.0, 11, 4.4)), tk.box((0, -24, 0), (0.6, 3.0, 4.0))]), sound="hz_crusher", reach=2)
q = [t.at(SR) + r_ * x for x in (-25, 25)]
for p in q:
    p = p * [1, 0, 1]; add(rust, [mf.beam(p + f * -3 + V(0, -2, 0), p + V(0, 36.4, 0), 1.3), mf.beam(p + f * 3 + V(0, -2, 0), p + V(0, 36.4, 0), 1.3), mf.beam(p + f * -2 + V(0, 12, 0), p + f * 2 + V(0, 12, 0), 0.8)], "#a87a50"); add(glow, octa([p + V(0, 38.4, 0)], 0.9), "#ff3a1e", refine=False)
a, b = (p * [1, 0, 1] + V(0, 36.2, 0) for p in q); add(rust, [mf.beam(a, b, 1.6, 2.2), mf.beam(a + V(0, 4, 0), b + V(0, 4, 0), 0.8)] + [mf.beam(a + (b - a) * k / 8 + V(0, 4 * (k % 2), 0), a + (b - a) * (k + 1) / 8 + V(0, 4 * ((k + 1) % 2), 0), 0.5) for k in range(8)], "#a87a50", refine=False)
for sg in (-1, 1):
    t.lamp(t.at(SR) + r_ * sg * 12 - f * 12 + V(0, 12, 0), "#ffd0a0", level=1.1, at=13, reach=40)

t.field("THE FALLS", WP(0, C0[1], 4), 20, push=(0, -15, 0), sound="hz_waterfall"); t.field("DOWNPOUR", WP(-23, -68, 216), 15, push=(0, -24, 0), sound="hz_waterfall")

# =============================================================================================== rings, gold, pedals, moments
buoy = [mf.concat([t._skin(np.stack([np.stack([(16.35 + 1.25 * math.cos(b)) * np.full(7, 1.0) * np.cos(q), (16.35 + 1.25 * math.cos(b)) * np.sin(q), np.full(7, 1.05 * math.sin(b))], 1) for b in np.arange(7) * 2 * math.pi / 6], 1), np.linspace(0, 12, 7), False, False, 60.0, 1.0) for q in [np.linspace(a, a + math.pi / 4, 7) for a in np.arange(k, 8, 2) * math.pi / 4 + math.pi / 8]]) for k in (0, 1)]
for m in buoy:
    c = m.P[m.I].mean(1); r = np.hypot(c[:, 0], c[:, 1]); o = np.c_[c[:, :2] / r[:, None] * (r - 16.35)[:, None], c[:, 2]]; g = m.P[m.I]; n = np.cross(g[:, 1] - g[:, 0], g[:, 2] - g[:, 0]); bad = (n * o).sum(1) < 0; m.I[bad] = m.I[bad][:, ::-1]; r = np.hypot(m.P[:, 0], m.P[:, 1]); nn = np.c_[m.P[:, :2] / r[:, None] * (r - 16.35)[:, None], m.P[:, 2]]; m.N = np.float32(tk.unit(nn))
rope = [mf.tube([(18.4 * math.cos(a), 18.4 * math.sin(a), 0) if j % 2 else (17.7 * math.cos(a), 17.7 * math.sin(a), 0) for j, a in enumerate(np.linspace(b - 0.30, b + 0.30, 5))], 0.14, 4, False) for b in np.arange(8) * math.pi / 4 + math.pi / 4]
t.ring_art([(flat, buoy[0], tk.rgb("#ff6a1a") * 1.5), (flat, buoy[1], tk.rgb(BONE) * 1.5), (flat, mf.concat(rope), "#e8d8a8"), (glow, tk.ring_pipe(15.12, 0.17, 48, 4), MINT)])
bolts = octa([(9.0 * math.cos(q), 9.0 * math.sin(q), -0.75) for q in np.arange(10) * math.pi / 5], 0.42); hinge = [cbox(2.6, 2.2, 1.3).move(10.8, 0, 0), cbox(1.6, 1.4, 1.1).move(-10.6, 0, 0)]
t.gold_art([(flat, tk.ring_pipe(8.8, 1.15, 28, 6), tk.rgb("#d89a20") * 1.35), (flat, mf.concat(hinge), "#b87a18"), (glow, tk.ring_pipe(7.35, 0.17, 36, 4), "#ffd23a"), (glow, bolts, "#fff2c0")])
t.gold(B0 + 60, 14.2, 0.0); t.gold(H0 + 81, 13.0, 12.5); t.gold(GOLD3, 20, 5); t.gold(G0 + 56, -10.5, 4.0); t.gold(U0 + 303, 17, 4); t.gold(S("canal") + 84, -10.0, 11.0)
for s in (140, B0 + 134, S("curtain") - 40, S("weave_end") - 4, U0 + 60, S("basin") + 184):
    t.pedals(s)
t.warp(L - 320, 150); t.moment(S("eye") - 6, "hz_gust", "INTO THE EYE"); t.moment(S("curtain") + 3, "hz_waterfall", "THROUGH THE FALLS"); t.moment(Q0 - 40, "hz_train_horn", "PICK A TUBE"); t.moment(U0 + 6, "hz_wheel", "UP THE DRAIN"); t.moment(S("mouth") - 2, "hz_waterfall", "OVER THE SPILLWAY")
for k in range(4):                                                           # the running lamps, one group a beat
    if chase[k]:
        a = np.array(chase[k]); t.mover(t.part([(glow, octa(a[:, :3], a[:, 3] * 1.2), "#ffe0a0")], "hold", pivot=(0, 0, 0), world=True, period=4, window=(k, k + 1)))

# =============================================================================================== the still water of the cistern: its light first, its mirror image after
_bake = t._bake


def bake_and_mirror():
    pool = W(facing(mf.Mesh([(-HALF, WATER, 0), (HALF, WATER, 0), (HALF, WATER, D), (-HALF, WATER, D)], [(0, 1, 2), (0, 2, 3)]), (0, 1, 0))); n = len(t.items); t.add(flat, pool, tint="#101c20", refine=False, bake=False); _bake(); del t.items[n:]; k = 0
    for it in MIRROR:
        if it.mat.kind == "beam":
            continue
        m = it.mesh.copy(); m.P[:, 1] = 2 * WATER - m.P[:, 1]; m.N[:, 1] *= -1; m.I = m.I[:, ::-1].copy(); m.C[:, :3] *= np.float32([0.36, 0.44, 0.46]); q = tk._Item(); q.mat, q.mesh, q.soft, q.vis, q.refine, q.bake = it.mat, m, True, it.vis, False, False; t.items.append(q); k += m.nt
    print("  mirror image: %d triangles" % k)


t._bake = bake_and_mirror
BULGE, ROOM = (S("bulge") - 2, S("bulge_end") + 2), (S("low") - 6, S("portal") - 14)      # the shortcut pipe runs beside the bulge, and free columns stand in the cistern: there the soft wall lies behind scenery on purpose
_walls = t._check_walls; t._check_walls = lambda Q, c, say: _walls(*(lambda k: (Q[k], c[k]))(~(((Q > BULGE[0]) & (Q < BULGE[1])) | ((Q > ROOM[0]) & (Q < ROOM[1])))), say)
MEDALS = dict(bronze=73.0, silver=65.5, gold=58.5, raceGold=199.0)      # seconds, all runs of 22 Dec: gold = strong pilot's best lap - 1 %, silver 1.12 x gold, bronze 1.25 x gold (as on SOUNDHOLE); race: strong pilot + 2 %
memo = os.path.join(tk.STAGE, t.slug, "look.json")


def medals():
    """Measured medal times instead of the kit's guess from the lap length."""
    if MEDALS:
        path = os.path.join(t.out, "track.json"); d = json.load(open(path)); m = dict(MEDALS); d["raceGold"] = m.pop("raceGold"); d["medals"] = m; json.dump(d, open(path, "w"), separators=(",", ":"))


def backs():
    """Which lines of this file made surfaces the pilot sees from behind (they are holes in the game), and how much of the picture they fill."""
    one = [it for it in t.items if it.mat.kind != "beam"]; T = np.concatenate([it.mesh.P[it.mesh.I] for it in one]).astype(np.float32); who = np.concatenate([np.full(it.mesh.nt, k) for k, it in enumerate(one)]); b = tk.BVH(T); n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); hits = {}
    for s in np.arange(0, L, 8.0):
        F = t.frame(s); d = rng.normal(size=(2500, 3)); d[:, 2] = np.abs(d[:, 2]) + 0.4; d = tk.unit(d @ F.T); o = np.repeat((t.off(s, rng.uniform(-6, 6), rng.uniform(-5, 5)))[None], len(d), 0); _, tri, _, _ = b.intersect(o, d, 600.0); g = tri >= 0; g[g] = (n[tri[g]] * d[g]).sum(1) > 0
        for k in who[tri[g]]:
            if one[k].mat.kind in ("paint", "gloss", "glow"):
                e = hits.setdefault((LINE[id(one[k])], one[k].mat.name), [0, s, s]); e[0] += 1; e[2] = s
    for k, v in sorted(hits.items(), key=lambda q: -q[1][0])[:30]:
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
        by = {}
        for it in t.items:
            by[LINE[id(it)]] = by.get(LINE[id(it)], 0) + it.mesh.nt
        print("  %d triangles;" % sum(by.values()), ", ".join("line %d: %d" % q for q in sorted(by.items(), key=lambda q: -q[1])[:28]))
        if "--backs" in sys.argv:
            backs()
        t.check(); sys.exit()
    if "--look" in sys.argv:
        q = json.load(open(memo)); t._still, t.gate_ids, t.gold_ids = q["still"], q["gate"], q["gold"]
        for p, c in zip(t._parts(), q["parts"]):
            p.chunks = c
    else:
        t.build(triangles=142000); json.dump(dict(still=t._still, gate=t.gate_ids, gold=t.gold_ids, parts=[p.chunks for p in t._parts()]), open(memo, "w")); medals()
    if "--shots" in sys.argv:
        for q in sys.argv[sys.argv.index("--shots") + 1].split(","):
            s = float(q); t.shot("s%04d" % s, t.off(s, 0, 0.9), t.at(s + 28), 76, s / 46, 960, 640)
    if "--fly" in sys.argv:
        t.fly(28, W=960, H=640)
    if "--look" not in sys.argv:
        ok = t.check()
        if "--install" in sys.argv:
            t.install() if ok else print("  NOT INSTALLED")
