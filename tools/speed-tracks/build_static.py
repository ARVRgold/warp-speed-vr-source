"""STATIC: pirate-radio masts on a storm headland, the last station still sending. RECORD 2, track 3 (post-punk, 150 BPM).
With --storm the same line and geometry become the B-side STATIC FULL STORM (RECORD 3)."""
import json
import math
import os
import sys

import numpy as np

import trackkit as tk
from trackkit import V, mf, moved
from mapforge import noise as nz, prims

import static_art as art
from static_art import AMBER, BONE, INK, LILAC, PLANKTON, RED, SLATE, STRIKE, VIOLET, YELLOW

STORM = "--storm" in sys.argv
t = tk.Track("static-full-storm" if STORM else "static", "STATIC FULL STORM" if STORM else "STATIC", song="static_full_storm" if STORM else "static", bpm=150,
             tagline="the masts are coming down" if STORM else "pirate radio in a storm", far=1700)
rng = np.random.default_rng(1983)
SEA, WARPY, MOOR, BASE, TOP = 0.0, 25.0, 44.0, 142.0, 172.0                  # heights: sea, line over the breakwater, moor, under side and upper side of the cloud

# =============================================================================================== the line
pen = t.pen(0, WARPY, 0, heading=0)


def ramp(run, rise, R=70.0):
    """A climb or a drop with round shoulders: an arc, a slope, an arc back to level."""
    lo, hi = 0.02, 0.85; fall = abs(rise); sg = 1 if rise > 0 else -1
    for _ in range(40):
        q = (lo + hi) / 2; lo, hi = (q, hi) if 2 * R * (1 - math.cos(q)) + (run - 2 * R * math.sin(q)) * math.tan(q) < fall else (lo, q)
    a, x = R * math.sin(q), np.linspace(0, run, int(run / 7) + 1); y = np.where(x < a, R - np.sqrt(np.maximum(R * R - x * x, 0)), np.where(x > run - a, fall - R + np.sqrt(np.maximum(R * R - (run - x) ** 2, 0)), R * (1 - math.cos(q)) + (x - a) * math.tan(q))); print("  %s %.0f m at %.0f degrees" % ("up" if sg > 0 else "down", fall, math.degrees(q)))
    for u, v in zip(np.diff(x), np.diff(y)):
        pen.straight(float(u), float(v) * sg)
    return pen


HR, TURN = 85.0, 478.0
pen.straight(135, 0).mark("road").arc(110, -48, 14).arc(130, 76, 24).mark("moor")
pen.straight(34, 3).arc(120, -40, 2).mark("w1").straight(98, 1).arc(110, 82, 2).mark("w2").straight(98, 1).arc(120, -42, 2).mark("slalom_end").straight(52, 3).mark("helix")
hx, hz, hh = pen.x, pen.z, math.radians(pen.h); MAST = (hx + math.cos(hh) * HR, hz - math.sin(hh) * HR)      # the tallest mast stands in the middle of the spiral
pen.arc(HR, TURN, 205 - pen.y).mark("moon").straight(112, 0).mark("dive"); ramp(196, -(pen.y - 92), 78).mark("low").arc(120, 34, -2).mark("dishes").straight(226, -4).mark("edge"); ramp(134, -60, 80).mark("wreck")
BR, BA = 90.0, 45.0                                                          # the line swings out round the bow half of the wreck; the shortcut goes straight on under its keel
pen.straight(54).mark("bulge").arc(BR, -BA).arc(BR, 2 * BA).arc(BR, -BA).mark("bulge_end").straight(44, -4).arc(88, 90, -7).mark("cave").straight(108, 0).arc(92, -90, 0).mark("chamber").straight(66, 0).mark("cave_end").straight(40, 1)
HEAD = pen.z - 22; print("cave exit", pen.x, pen.z, pen.h); pen.go(0, WARPY, HEAD, 0, r=74.0, turns="rsr").mark("breakwater").straight(-HEAD, 0)
pen.pts.pop()
t.line(pen)
S, L = t.s, t.length
if "--line" in sys.argv:
    t.plan(); print("mast", MAST); sys.exit()

# =============================================================================================== rings
def ring_list():
    w1, w2, h, d, b0, b1, c, ch, ce, bw = (S(q) for q in ("w1", "w2", "helix", "dishes", "bulge", "bulge_end", "cave", "chamber", "cave_end", "breakwater"))
    return [0, 104, 206, 306, 402, w1 - 8, 664, w2 - 12, 912, h - 12, h + 80, h + 160, h + 300, h + 388, h + 474, h + 560, h + 646, S("moon") + 12, S("dive") - 6, S("dive") + 106, d + 6, d + 136, S("edge") + 76, b0 + 6, b1 - 18, b1 + 96, c + 4, c + 154, ch - 6, ce + 26, ce + 118, bw - 142, bw - 40, bw + 60, bw + 190, bw + 330]


t.gates = ring_list()
t.radius(S("dive") + 4, S("low") - 20, 13); t.radius(S("cave") - 30, S("cave_end") + 10, 11)

# =============================================================================================== air, sky, materials
BAND, MOON_AZ, MOON_EL = 342.0, 148.0, 17.5
SKY = os.path.join(tk.STAGE, t.slug, "sky-%s%s.png" % (art.rev(art.sky), "-s" if STORM else ""))
if not os.path.exists(SKY):
    art.sky(SKY, BAND, MOON_AZ, MOON_EL, storm=STORM)
if STORM:
    t.sky("#25425e", "#3e6c82", "#101c2c", light=0.86, floor=(0.040, 0.056, 0.074), panorama=SKY); t.fog("#13263a", 0.00150); t.sun(BAND, 9, "#a0f0d8", 0.62, glow=0.0); t.racers_light("#6a90a8", "#4a6a80", "#16303a", 0.55)
else:
    t.sky("#4a3f86", "#8a72b8", "#1a1430", light=0.72, floor=(0.036, 0.032, 0.060), panorama=SKY); t.fog("#352b56", 0.00105); t.sun(BAND, 9, "#ffc24a", 1.0, glow=0.0); t.racers_light("#8f86c8", "#8a749a", "#3a3058", 0.8)
t.ground_y = SEA + 0.6; t.cell = 600.0; t.exposure = 1.15; t.par = 43.0 if STORM else 41.0      # the pace the game itself gives record 3 and record 2 (SkyjackCourses.All)


def M(name, gen, **k):
    return t.mat(name, gen, **k, rev=art.rev(gen))


slate = M("slate", art.slate, tile=30.0, size=1024, relief=0.35); moor = M("moor", art.moor, tile=48.0, size=1024, relief=0.0); cloud = M("cloud", art.cloud, tile=260.0, size=1024, relief=0.0); sea = M("sea", art.storm_sea, tile=64.0, size=1024, relief=0.0)
iron = M("iron", art.paint_iron, tile=5.0, relief=0.2); stone = M("stone", art.stones, tile=10.0, relief=0.3); tin = M("tin", art.tin, tile=4.0, relief=0.0); flat = M("flat", art.flat_paint, tile=9.0, size=256, relief=0.0)
pics = M("pics", art.pictures, kind="cut", tile=art.PM, size=art.SIZE, relief=0.0); glow = t.mat("glow", kind="glow", emit=1.3); haze = t.mat("haze", kind="beam"); belly = M("belly", art.curl, tile=100.0, size=512, relief=0.0); flash = M("flash", art.cloud, kind="glow", tile=260.0, size=1024, relief=0.0, emit=0.6)      # cloud lit from inside
neon = tk.Mat(); neon.name, neon.kind, neon.m, neon.emit = "neon", "glow", pics.m, 0.5                                  # the same pictures, shining by themselves on moving things
for q in t.mats.values():                                                     # unshaded materials never read roughness or occlusion: leave those maps out (half the memory)
    if q.m.unshaded and q.m.gen:
        q.m.textures = lambda f=q.m.textures: {k: v for k, v in f().items() if k != "orm"}


LINE, HELPERS, VIS, CLOUDS = {}, ("paint", "place", "bar", "lamp_post", "lattice", "shine", "cable"), 0.0, []


def add(mat, mesh, tint=None, **k):
    if VIS:
        k.setdefault("vis", VIS)
    n = len(t.items); t.add(mat, mesh, tint=tint, **k); f = sys._getframe(1)
    while f.f_code.co_name in HELPERS:
        f = f.f_back
    for it in t.items[n:]:
        LINE[id(it)] = f.f_lineno


def paint(mesh, tint=1.0, **k):
    """A picture that shines by itself: lit windows, signs, fluorescent paint."""
    add(pics, mesh, tint, bake=False, **k)


# =============================================================================================== props
def cbox(w, h, d, bevel=0.0):
    return mf.box(w, h, d, bevel).move(0, -h / 2, 0)


def at(x, y=0.0, z=0.0, yaw=0.0, pitch=0.0, roll=0.0):
    m = tk.rot_euler(pitch, yaw, roll).copy(); m[:3, 3] = (x, y, z); return m


def place(mat, mesh, X, tint=None, **k):
    """A prop built round its own origin, set down with a matrix."""
    add(mat, mesh.copy().transform(X), tint, **k)


def on(X, *p):
    return X[:3, :3] @ np.asarray(p, float) + X[:3, 3]


def octa(points, r):
    """Many bulbs as one mesh: eight triangles each."""
    P = np.asarray(points, float).reshape(-1, 3); q = np.array([(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)], float); f = np.array([(0, 2, 4), (4, 2, 1), (1, 2, 5), (5, 2, 0), (4, 3, 0), (1, 3, 4), (5, 3, 1), (0, 3, 5)])
    X = (P[:, None] + q[None] * (np.broadcast_to(np.asarray(r, float).reshape(-1, 1, 1), (len(P), 1, 1)))).reshape(-1, 3); m = mf.Mesh(X, (f[None] + 6 * np.arange(len(P))[:, None, None]).reshape(-1, 3), np.tile(q, (len(P), 1)), np.zeros((len(X), 2)))
    g = m.P[m.I]; n = np.cross(g[:, 1] - g[:, 0], g[:, 2] - g[:, 0]); bad = (n * (g.mean(1) - np.repeat(P, 8, 0))).sum(1) < 0; m.I[bad] = m.I[bad][:, ::-1]
    return m


def facing(m, d):
    """Turns every triangle toward direction d (or toward its own vertex normals when d is None)."""
    g = m.P[m.I]; n = np.cross(g[:, 1] - g[:, 0], g[:, 2] - g[:, 0]); bad = (n * m.N[m.I].mean(1)).sum(1) < 0 if d is None else n @ np.asarray(d, float) < 0; m.I[bad] = m.I[bad][:, ::-1]
    if d is not None:
        m.recompute_normals()
    return m


def struts(A, B, r, n=3):
    """Many straight bars at once, n sides each, no end caps."""
    A, B = np.asarray(A, float).reshape(-1, 3), np.asarray(B, float).reshape(-1, 3); k = len(A); f = B - A; L = np.linalg.norm(f, axis=1); f = f / np.maximum(L, 1e-9)[:, None]; h = np.where(np.abs(f[:, 1:2]) < 0.9, [[0, 1.0, 0]], [[1.0, 0, 0]]); u = tk.unit(np.cross(h, f)); v = np.cross(f, u); a = (np.arange(n) + 0.5) * 2 * math.pi / n
    o = u[:, None] * np.cos(a)[None, :, None] + v[:, None] * np.sin(a)[None, :, None]; R = np.broadcast_to(np.asarray(r, float).reshape(-1, 1, 1), (k, 1, 1)); P = np.concatenate([A[:, None] + o * R, B[:, None] + o * R], 1).reshape(-1, 3); N = np.concatenate([o, o], 1).reshape(-1, 3); w = np.tile(np.arange(n) * 0.6, (k, 1)); UV = np.concatenate([np.stack([w, 0 * w], 2), np.stack([w, np.tile(L[:, None], (1, n))], 2)], 1).reshape(-1, 2)
    i = np.arange(n); j = (i + 1) % n; q = np.concatenate([np.stack([i, j, i + n], 1), np.stack([j, j + n, i + n], 1)]); return facing(mf.Mesh(P, (q[None] + 2 * n * np.arange(k)[:, None, None]).reshape(-1, 3), N, UV), None)


def path_bar(P, r, n=3):
    P = np.asarray(P, float); return struts(P[:-1], P[1:], r, n)


def sag(a, b, drop, n=8):
    a, b = np.asarray(a, float), np.asarray(b, float); u = np.linspace(0, 1, n + 1)[:, None]; return a + (b - a) * u - np.array([0, 1.0, 0]) * drop * 4 * u * (1 - u)


def lattice(C, H, tints=(RED, BONE), band=2, n=4, phase=45.0, leg=0.34, thin=0.15, cross=True, vis=0.0, far_thin=None, skip=()):
    """A lattice tower through the middles C with half widths H: legs and rungs always, the thin diagonals only from near by (vis)."""
    C, H = np.asarray(C, float), np.asarray(H, float); a = np.radians(phase + 360.0 * np.arange(n) / n); k = math.sqrt(2) if n == 4 else 1.15; Q = C[:, None] + np.stack([np.cos(a), 0 * a, np.sin(a)], 1)[None] * (H * k)[:, None, None]; j = (np.arange(n) + 1) % n
    for c in (0, 1):
        big, small = [], []
        for i in range(len(C) - 1):
            if (i // band) % 2 != c or i in skip:
                continue
            big += [(Q[i, q], Q[i + 1, q], leg) for q in range(n)] + [(Q[i + 1, q], Q[i + 1, j[q]], thin * 1.15) for q in range(n)]; small += [(Q[i, q], Q[i + 1, j[q]], thin) for q in range(n)] + ([(Q[i, j[q]], Q[i + 1, q], thin) for q in range(n)] if cross else [])
        for rows, v in ((big, 0.0), (small, vis)):
            if rows:
                add(iron, struts([q[0] for q in rows], [q[1] for q in rows], [q[2] for q in rows]), tints[c], refine=False, **(dict(vis=v) if v else {}))
    return Q


def cable(a, b, drop=0.0, r=0.09, tint="#3a3350", n=6, **k):
    add(iron, path_bar(sag(a, b, drop, n), r), tint, refine=False, **k)


def plate(poly, z=0.0, holes=(), front=-1, depth=0.0):
    """A flat cut-out in the xy plane that faces the pilot (-z); depth gives it an edge."""
    pts, tri = prims.triangulate([tuple(map(float, q)) for q in poly], [[tuple(map(float, q)) for q in h] for h in holes]); pts = np.asarray(pts, float)
    m = facing(mf.Mesh(np.c_[pts, np.full(len(pts), z)], tri, np.tile([0, 0, float(front)], (len(pts), 1)), pts.copy()), (0, 0, front)); m.UV = np.float32(m.P[:, :2])
    return m if depth <= 0 else mf.concat([m, prims.extrude_xy(poly, depth, holes, z0=z + 0.01, caps=False)])


def pic(name, w, h, cx=0.0, cy=0.0, flip=False, nx=1, ny=1, front=-1):
    """A picture from the sheet, upright, facing -z, middle at (cx, cy)."""
    u0, v0, u1, v1 = art.cell(name); u0, u1 = (u1, u0) if flip != (front > 0) else (u0, u1); X, Y = np.meshgrid(np.linspace(0, 1, nx + 1), np.linspace(0, 1, ny + 1), indexing="ij"); X, Y = X.reshape(-1), Y.reshape(-1)
    return facing(mf.Mesh(np.stack([cx + (X - 0.5) * w, cy + (Y - 0.5) * h, 0 * X], 1), prims._grid_indices(nx, ny), np.tile([0, 0, float(front)], (len(X), 1)), np.stack([u0 + X * (u1 - u0), v0 + Y * (v1 - v0)], 1)), (0, 0, front))


def two(name, w, h, cx=0.0, cy=0.0, gap=0.3):
    """A picture seen from both sides."""
    return mf.concat([pic(name, w, h, cx, cy).move(0, 0, -gap / 2), pic(name, w, h, cx, cy, front=1).move(0, 0, gap / 2)])


def upright(A, B, h, name, n=1):
    """A strip picture (railing, foam, stripes) standing on the edge from A to B, h high, seen from both sides (cut materials are)."""
    A, B = np.asarray(A, float), np.asarray(B, float); u0, v0, u1, v1 = art.cell(name); P, U, I = [], [], []
    for k in range(n):
        a, b = A + (B - A) * k / n, A + (B - A) * (k + 1) / n; q = len(P); P += [a, b, b + [0, h, 0], a + [0, h, 0]]; U += [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]; I += [(q, q + 1, q + 2), (q, q + 2, q + 3)]
    d = tk.unit(np.cross(B - A, [0, 1.0, 0])); return mf.Mesh(P, I, np.tile(d, (len(P), 1)), U)


def sq(x, y, w, h=None):
    h = w if h is None else h; return [(x - w / 2, y - h / 2), (x + w / 2, y - h / 2), (x + w / 2, y + h / 2), (x - w / 2, y + h / 2)]


def bar(mat, s0, s1, lat, vert, w, h, tint, step=9, **k):
    add(mat, t.loft(s0, s1, sq(lat, vert, w, h), step=step), tint, refine=False, **k)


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


def grid_mesh(G, closed=False, uv=None, uvk=1.0, out=None):
    """A smooth skin over rows x points x 3; closed: the points run round. out: a function giving for each vertex the direction it should face."""
    if closed:
        G = np.concatenate([G, G[:, :1]], 1)
    r, k = G.shape[:2]; P = G.reshape(-1, 3); I = prims._grid_indices(r - 1, k - 1); f = P[I]; n = np.cross(f[:, 1] - f[:, 0], f[:, 2] - f[:, 0]); N = np.zeros_like(P)
    for c in range(3):
        np.add.at(N, I[:, c], n)
    N = N.reshape(r, k, 3)
    if closed:
        N[:, 0] += N[:, -1]; N[:, -1] = N[:, 0]
    N = tk.unit(N.reshape(-1, 3))
    if uv is None:
        a = np.concatenate([np.zeros((1, k)), np.cumsum(np.linalg.norm(np.diff(G, axis=0), axis=2), 0)]).mean(1); b = np.concatenate([np.zeros((r, 1)), np.cumsum(np.linalg.norm(np.diff(G, axis=1), axis=2), 1)], 1).mean(0); uv = np.stack(np.meshgrid(a, b, indexing="ij"), 2).reshape(-1, 2) * uvk
    m = mf.Mesh(P, I, N, uv)
    if out is not None and (N * out).sum() < 0:
        m.flip()
    return m


def tri_mesh(P2, height, keep, uvk=1.0, up=1.0):
    """A sheet over scattered points (x, z): triangles whose middle passes keep(x, z)."""
    from matplotlib.tri import Triangulation
    P2 = np.asarray(P2, float); T = Triangulation(P2[:, 0], P2[:, 1]).triangles; c = P2[T].mean(1); T = T[keep(c[:, 0], c[:, 1])]; y = height(P2[:, 0], P2[:, 1]) if callable(height) else height; P = np.stack([P2[:, 0], y, P2[:, 1]], 1); m = facing(mf.Mesh(P, T, np.tile([0, up, 0], (len(P), 1)), P2 * uvk), (0, up, 0)); m.recompute_normals(smooth=True)
    use = np.unique(m.I); new = np.full(len(m.P), -1); new[use] = np.arange(len(use)); C = m.C[use]; r = mf.Mesh(m.P[use], new[m.I], m.N[use], m.UV[use]); r.C[:] = C; return r


def inside(poly, x, z):
    """Which points lie inside a polygon (even-odd rule)."""
    x, z = np.asarray(x, float), np.asarray(z, float); q = np.asarray(poly, float); a, b = q, np.roll(q, -1, 0); r = np.zeros(x.shape, bool)
    for (x0, z0), (x1, z1) in zip(a, b):
        if z0 != z1:
            r ^= ((z0 > z) != (z1 > z)) & (x < (x1 - x0) * (z - z0) / (z1 - z0) + x0)
    return r


def edge_distance(poly, x, z, closed=True):
    x, z = np.asarray(x, float), np.asarray(z, float); q = np.asarray(poly, float); a = q if closed else q[:-1]; b = np.roll(q, -1, 0) if closed else q[1:]; d = np.full(x.shape, 1e9)
    for p0, p1 in zip(a, b):
        e = p1 - p0; u = np.clip(((x - p0[0]) * e[0] + (z - p0[1]) * e[1]) / max(e @ e, 1e-9), 0, 1); d = np.minimum(d, np.hypot(x - p0[0] - u * e[0], z - p0[1] - u * e[1]))
    return d


def resample(poly, step, closed=True):
    q = np.asarray(poly, float); q = np.concatenate([q, q[:1]]) if closed else q; d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]); n = int(round(d[-1] / step)); u = np.linspace(0, d[-1], n + 1); r = np.stack([np.interp(u, d, q[:, k]) for k in range(q.shape[1])], 1); return r[:-1] if closed else r


def mix(a, b, k):
    k = np.asarray(k, float)[..., None]; return tk.rgb(a) * (1 - k) + tk.rgb(b) * k


def wave_noise(x, y, scale, seed, octaves=4):
    return nz.fbm2(np.asarray(x, float) / scale + 31.7, np.asarray(y, float) / scale + 11.3, octaves, seed=seed)


def near_line(x, z, s0, s1, step=6.0):
    """(distance, height of the line there) seen from above, for many points."""
    q = np.arange(s0, s1, step); L_ = t.at(q); x, z = np.asarray(x, float), np.asarray(z, float); d2 = np.full(x.shape, 1e12); y = np.zeros(x.shape)
    for p in L_:
        d = (x - p[0]) ** 2 + (z - p[2]) ** 2; k = d < d2; d2 = np.where(k, d, d2); y = np.where(k, p[1], y)
    return np.sqrt(d2), y


def away(p, need, s0=0.0, s1=None):
    """True when a point stands at least `need` meters from the line."""
    return np.min(np.linalg.norm(t.P - np.asarray(p, float), axis=1)) >= need


# =============================================================================================== the headland
ROAD0, ROAD1 = S("moor") - 10, S("helix") + 20                               # the road along the cliff climbs to the moor here and runs to the foot of the tall mast
EDGE = [tuple(t.off(s, 21.5)[[0, 2]]) for s in range(118, 330, 14)] + [tuple(t.off(345, 17)[[0, 2]]), tuple(t.off(366, 6)[[0, 2]]), tuple(t.off(384, -10)[[0, 2]]), tuple(t.off(396, -30)[[0, 2]])]
COAST = np.array(EDGE + [(-128, 408), (-152, 500), (-136, 600), (-148, 690), (-118, 790), (-70, 870), (10, 930), (100, 990), (210, 1012), (330, 1000), (440, 960), (530, 900), (610, 800), (640, 700), (632, 600), (640, 500), (622, 410), (606, 330), (585, 268), (548, 256), (500, 262), (462, 240), (428, 200), (416, 130), (424, 50), (430, -20), (426, -80), (440, -128), (452, -170), (455, -214), (453, -262), (446, -306), (410, -346), (350, -372), (300, -396), (270, -404), (244, -405), (218, -403), (186, -390), (168, -340), (172, -270), (180, -190), (168, -90), (150, 0), (118, 66), (72, 92)], float)
COAST = resample(COAST, 9.0)
MOUTH0, MOUTH1 = t.at(S("cave")), t.at(S("cave_end"))
MASTS = [t.off(484, -27), t.off(694, 30), t.off(924, -29), t.off(1003, 34)]     # the smaller masts that carry the slalom's wires
FOOT = np.array([MAST[0], 0, MAST[1]])


SM = tk.smoothstep


def ground(x, z):
    """Height of the moor. Near the line it follows the road or the dish field, elsewhere it rolls."""
    x, z = np.asarray(x, float), np.asarray(z, float); y = MOOR + 1.0 + 7.0 * wave_noise(x, z, 170, 3) + 2.4 * wave_noise(x, z, 46, 4)
    d, h = near_line(x, z, ROAD0 - 60, ROAD1); w = tk.smoothstep(80, 14, d); y = y * (1 - w) + (h - 18.4) * w
    d, h = near_line(x, z, S("low") - 60, S("edge") + 40); w = tk.smoothstep(150, 34, d); y = y * (1 - w) + (np.minimum(h, 91) - 24.0 + 2.2 * wave_noise(x, z, 40, 5)) * w
    d = np.hypot(x - FOOT[0], z - FOOT[2]); w = tk.smoothstep(70, 24, d); y = y * (1 - w) + 55.0 * w
    south = tk.smoothstep(260, 120, z) * tk.smoothstep(90, 160, x); y = y * (1 - south) + (41 + 5.0 * wave_noise(x, z, 90, 6)) * south
    c = t.at(S("chamber") - 58); w = SM(62, 24, near_line(x, z, S("cave") + 20, S("cave_end") - 12)[0]); return y + w * np.maximum(43.5 - y, 0) + 19 * SM(74, 22, np.hypot(x - c[0], z - c[2]))      # a hill over the cave's great hall


FOOT[1] = 55.0


def in_cave(P, grow=0.0):
    """Points inside the bore of the sea cave."""
    q = t.at(np.arange(S("cave") - 26, S("cave_end") + 26, 4.0)); P = np.asarray(P, float); d = np.full(len(P), 1e9)
    for p in q:
        d = np.minimum(d, np.hypot(np.hypot(P[:, 0] - p[0], P[:, 2] - p[2]), P[:, 1] - p[1]))
    return d < 16.5 + grow


# the cliffs: rows from the lip down to the water, pushed out and in by the beds of the rock
n_ = len(COAST); d_ = np.roll(COAST, -1, 0) - np.roll(COAST, 1, 0); area = 0.5 * np.sum(COAST[:, 0] * np.roll(COAST[:, 1], -1) - np.roll(COAST[:, 0], -1) * COAST[:, 1]); OUT = tk.unit(np.stack([d_[:, 1], -d_[:, 0]], 1)) * (1 if area > 0 else -1)
top_y = ground(COAST[:, 0], COAST[:, 1]); run_ = np.arange(n_) * 9.0; FR = np.array([0.0, 0.05, 0.16, 0.30, 0.44, 0.58, 0.72, 0.86, 1.0]); G = np.zeros((len(FR), n_, 3)); lane = edge_distance(np.array([tuple(t.off(s, 0)[[0, 2]]) for s in range(100, 400, 8)]), COAST[:, 0], COAST[:, 1], closed=False) < 26
for r, f in enumerate(FR):
    y = top_y + (-3.5 - top_y) * f; a = 2 * math.pi * run_ / run_[-1]; bulge = 5.0 * nz.fbm3(COAST[:, 0] / 34, y / 13, COAST[:, 1] / 34, 4, seed=11) + 3.2 * (np.floor(3.0 * nz.fbm3(COAST[:, 0] / 60, y / 9, COAST[:, 1] / 60, 2, seed=12) + 0.5)) * 0.8; prof = np.interp(f, [0, 0.05, 0.2, 0.55, 0.85, 1], [0, 1.6, -0.6, 0.8, 4.0, 8.5]); push = np.where(lane, np.minimum(prof * 0.5 + bulge * 0.7, 4.0), prof + bulge) * (0 if r == 0 else 1); G[r] = np.stack([COAST[:, 0] + OUT[:, 0] * push, y, COAST[:, 1] + OUT[:, 1] * push], 1)
uv = np.stack([np.tile(np.append(run_, n_ * 9.0), (len(FR), 1)), np.concatenate([G[..., 1], G[:, :1, 1]], 1)], 2).reshape(-1, 2); cl = grid_mesh(G, closed=True, uv=uv); nx = np.tile(np.concatenate([OUT, OUT[:1]]), (len(FR), 1))
if (cl.N[:, 0] * nx[:, 0] + cl.N[:, 2] * nx[:, 1]).sum() < 0:
    cl.flip()
k = np.clip((cl.P[:, 1] + 3) / 48.0, 0, 1); cl.C[:, :3] = np.float32(mix("#6c62a8", "#c2b2dc", k) * (1 + 0.35 * tk.smoothstep(9, 1, cl.P[:, 1]))[:, None])
cl = carve(cl, lambda P: in_cave(P) & (np.asarray(P)[:, 2] < -100), 3); add(slate, cl)

# the moor on top
r_ = np.random.default_rng(21); pts = [tuple(q) for q in COAST] + [tuple(q - o * 7.0) for q, o in zip(COAST[::2], OUT[::2])]
for step, lo, hi in ((15.0, 0, 46), (30.0, 46, 1e9)):
    X, Z = np.meshgrid(np.arange(-170, 660, step), np.arange(-420, 1030, step), indexing="ij"); X, Z = X.reshape(-1) + r_.uniform(-0.28, 0.28, X.size) * step, Z.reshape(-1) + r_.uniform(-0.28, 0.28, Z.size) * step; ok = inside(COAST, X, Z); X, Z = X[ok], Z[ok]; ok = edge_distance(COAST, X, Z) > 9; X, Z = X[ok], Z[ok]
    d = np.minimum(np.minimum(near_line(X, Z, ROAD0 - 30, ROAD1)[0], near_line(X, Z, S("low") - 20, S("edge") + 30)[0]), np.hypot(X - FOOT[0], Z - FOOT[2]) - 20); ok = (d >= lo) & (d < hi); pts += list(zip(X[ok], Z[ok]))
turf = tri_mesh(pts, ground, lambda x, z: inside(COAST, x, z)); e = edge_distance(COAST, turf.P[:, 0], turf.P[:, 2]); turf.C[:, :3] = np.float32((1.45 + 0.35 * tk.smoothstep(16, 2, e))[:, None])
# the grass is combed in rings round everything that sends: each mast and each big dish has a field of its own, and pale tracks run where two fields meet
SENDERS = np.array([FOOT[[0, 2]]] + [m_[[0, 2]] for m_ in MASTS] + [(t.at(S("dishes") + a_) + tk.unit(np.cross((0, 1, 0), t.fwd(S("dishes") + a_))) * b_)[[0, 2]] for a_, b_ in ((-96, 60), (34, -64), (150, 58), (196, -52))] + [(-40, 770), (170, 900), (400, 880), (560, 720), (560, 470), (330, 700), (-70, 520), (330, 60), (380, -180), (300, -20)]); TINTS = np.array([(1.0, 1.0, 1.0), (1.06, 0.88, 1.14), (0.90, 1.0, 1.04), (1.08, 0.96, 0.86)])


def combed(m, half=2.2, line=0.75):
    """Cuts a sheet of ground into the fields of the senders. Returns (grass, tracks, black edges of the tracks)."""
    P, N, C = m.P.astype(float), m.N.astype(float), m.C[:, :3].astype(float); q = np.stack([P[:, 0] + 26 * wave_noise(P[:, 0], P[:, 2], 150, 71), P[:, 2] + 26 * wave_noise(P[:, 0] + 400, P[:, 2], 150, 72)], 1); D = np.linalg.norm(q[:, None] - SENDERS[None], axis=2); row = np.concatenate([P, N, C, q], 1); out = ([], [], [])

    def halve(poly, g):
        """(where g >= 0, where g < 0) of a convex polygon."""
        a, b = [], []; v = g(poly)
        for k in range(len(poly)):
            j = (k + 1) % len(poly); (a if v[k] >= 0 else b).append(poly[k])
            if (v[k] >= 0) != (v[j] >= 0):
                x = poly[k] + (poly[j] - poly[k]) * (v[k] / (v[k] - v[j])); a.append(x); b.append(x)
        return (np.array(a) if len(a) > 2 else None), (np.array(b) if len(b) > 2 else None)
    for tri in m.I:
        near = np.unique(np.argsort(D[tri], 1)[:, :3])
        for i in near:
            poly = row[tri]; others = [(j, tk.unit(SENDERS[j] - SENDERS[i]), (SENDERS[i] + SENDERS[j]) / 2) for j in near if j != i]
            for r_, bag in ((0.0, None), (half, out[1]), (half + line, out[2])):
                for j, d_, m_ in others:
                    if poly is not None:
                        poly, cut = halve(poly, lambda w: -((w[:, 9:11] - m_) @ d_) - r_)
                        if bag is not None and cut is not None:
                            bag.append((i, cut))
            if poly is not None:
                out[0].append((i, poly))
    res = []
    for n, rows in enumerate(out):
        V, U, I, c = [], [], [], []
        for i, w in rows:
            o = w[:, 9:11] - SENDERS[i]; a_ = np.arctan2(o[:, 0], o[:, 1]); mid_ = o.mean(0); a0 = math.atan2(mid_[0], mid_[1]); a_ = a0 + (a_ - a0 + math.pi) % (2 * math.pi) - math.pi; b_ = len(V); V += list(w[:, :6]); U += list(np.stack([a_ / (2 * math.pi) * 48 * 11, np.linalg.norm(o, axis=1) + 11.0 * (i % 5)], 1)); c += list(w[:, 6:9] * TINTS[i % 4]) if n == 0 else [(1.0, 1.0, 1.0)] * len(w); I += [(b_, b_ + k, b_ + k + 1) for k in range(1, len(w) - 1)]
        V, I = np.array(V), np.array(I); w = np.linalg.norm(np.cross(V[I[:, 1], :3] - V[I[:, 0], :3], V[I[:, 2], :3] - V[I[:, 0], :3]), axis=1); g = facing(mf.Mesh(V[:, :3], I[w > 0.02], V[:, 3:6], np.array(U)), (0, 1, 0)); g.C[:, :3] = np.float32(c); res.append(g)
    return res


grass, tracks, brims = combed(turf); print("  the moor: %d triangles, now %d and %d for the tracks" % (turf.nt, grass.nt, tracks.nt + brims.nt)); add(moor, grass); add(flat, tracks, "#e9d9b8" if not STORM else "#cfe6da"); add(flat, brims, "#1c1230")

# the sea: one sheet, finer near the line and in the cave, where it glows
CAVE_S = np.arange(S("cave") - 34, S("cave_end") + 40, 7.0); cave_pts = [tuple(t.off(s, l)[[0, 2]]) for s in CAVE_S for l in (-19, -12, -6, 0, 6, 12, 19)]
pts = list(cave_pts) + [tuple(q + o * 13) for q, o in zip(COAST[::3], OUT[::3])] + [tuple(q - o * 9) for q, o in zip(COAST[::3], OUT[::3])]
for step, box_ in ((34.0, (-190, 720, -620, 1080)), (130.0, (-1750, 2250, -2050, 2450))):
    X, Z = np.meshgrid(np.arange(box_[0], box_[1], step), np.arange(box_[2], box_[3], step), indexing="ij"); X, Z = X.reshape(-1), Z.reshape(-1); big = step > 100; d = edge_distance(COAST, X, Z); land = inside(COAST, X, Z); ok = (~land) & (d > 24) & ((X < -200) | (X > 730) | (Z < -630) | (Z > 1090) if big else True); X, Z = X[ok], Z[ok]
    d = np.min([np.hypot(X - p[0], Z - p[1]) for p in cave_pts[::3]], 0); pts += list(zip(X[d > 14] + r_.uniform(-0.2, 0.2, (d > 14).sum()) * step, Z[d > 14] + r_.uniform(-0.2, 0.2, (d > 14).sum()) * step))
CC = np.array([t.at(s)[[0, 2]] for s in CAVE_S]); near_cave = lambda x, z: np.min([np.hypot(x - p[0], z - p[1]) for p in CC], 0)  # noqa: E731
wet = tri_mesh(pts, lambda x, z: 0 * x, lambda x, z: ~(inside(COAST, x, z) & (edge_distance(COAST, x, z) > 14)) | (near_cave(x, z) < 20)); x, z = wet.P[:, 0], wet.P[:, 2]; a = math.radians(BAND); toward = np.clip(((x - 100) * math.sin(a) + (z - 300) * math.cos(a)) / 1300, 0, 1); shore = tk.smoothstep(40, 4, edge_distance(COAST, x, z)); pk = tk.smoothstep(24, 8, near_cave(x, z)) * tk.smoothstep(-90, -150, z)
c = mix("#b9b4e8", "#d8a86a" if not STORM else "#8fd8d0", toward * 0.8) * 1.25; c = c * (1 + 0.7 * shore)[:, None]; c = c * (1 - pk)[:, None] + tk.rgb(PLANKTON) * (1.9 * pk)[:, None]; wet.C[:, :3] = np.float32(c); add(sea, wet, soft=True)
lace = []
for k in range(0, n_ - 2, 2):                                                # foam round the foot of the cliffs
    a_, b_ = COAST[k] + OUT[k] * 8.5, COAST[(k + 2) % n_] + OUT[(k + 2) % n_] * 8.5; mid_ = (a_ + b_) / 2
    if in_cave(np.array([[mid_[0], 14.0, mid_[1]]]), 3)[0] or lane[k]:
        continue
    c_, d__ = b_ + OUT[(k + 2) % n_] * r_.uniform(9, 17), a_ + OUT[k] * r_.uniform(9, 17); u0, v0, u1, v1 = art.cell("foam"); f0 = r_.uniform(0, 0.6); u0, u1 = u0 + (u1 - u0) * f0, u0 + (u1 - u0) * (f0 + 0.38); lace.append(mf.Mesh([(a_[0], 1.2, a_[1]), (b_[0], 1.2, b_[1]), (c_[0], 0.9, c_[1]), (d__[0], 0.9, d__[1])], [(0, 1, 2), (0, 2, 3)], [(0, 1, 0)] * 4, [(u0, v1), (u1, v1), (u1, v0), (u0, v0)]))
add(pics, mf.concat(lace), "#c9bff0" if not STORM else "#b8e8f0", soft=True, bake=False, vis=520)
road_ = []                                                                   # the yellow road of light on the water toward the tear in the sky
f = np.array([math.sin(math.radians(BAND)), 0, math.cos(math.radians(BAND))]); g_ = np.array([f[2], 0, -f[0]])
for k in range(300):
    d = 60 + 1150 * r_.random() ** 1.2; w = (40 + 0.22 * d) * r_.normal() * 0.6; c = np.array([-250, 0.9, 560]) + f * d + g_ * w; lw = r_.uniform(4, 12) * (1 + d / 420); ln = r_.uniform(0.5, 1.2) * (1 + d / 260)
    if not inside(COAST, c[0], c[2]) and edge_distance(COAST, c[0], c[2]) > 26:
        road_.append(prims.quad(c - g_ * lw - f * ln, c - g_ * lw * 0.6 + f * ln, c + g_ * lw + f * ln, c + g_ * lw * 0.7 - f * ln))
add(glow, facing(mf.concat(road_), (0, 1, 0)), "#ffb83a" if not STORM else "#4fb8a8", refine=False, soft=True)

# =============================================================================================== the lid of cloud, with the eye round the tall mast and the thunder tunnel
MOON = V(math.sin(math.radians(MOON_AZ)) * math.cos(math.radians(MOON_EL + 14)), math.sin(math.radians(MOON_EL + 14)), math.cos(math.radians(MOON_AZ)) * math.cos(math.radians(MOON_EL + 14)))
BN = np.array([math.sin(math.radians(BAND)), math.cos(math.radians(BAND))]); BT = np.array([BN[1], -BN[0]]); EYE = np.array(MAST)
UNDER = dict(low="#4634a0", high="#8a6fe0", warm="#ff9a3c", hot="#ffd95e", dark="#2c2262", mid="#8d82da", light="#f2eeff", tun="#3a2f78", tunhi="#6d5cc0") if not STORM else dict(low="#1b4468", high="#3f86a6", warm="#3f8f8a", hot="#7fe0d0", dark="#11243c", mid="#5a86a6", light="#dff6ff", tun="#152c48", tunhi="#3a6a8c")
tear = lambda l: 860 + 75 * wave_noise(l, 0 * np.asarray(l, float), 260, 15) + 40 * wave_noise(l, 0 * np.asarray(l, float) + 9, 70, 16)  # noqa: E731
past = lambda x, z: tear(x * BT[0] + z * BT[1]) - (x * BN[0] + z * BN[1])     # meters of cloud left before the tear  # noqa: E731
billow = lambda x, z, sc, seed: np.clip(np.abs(wave_noise(x, z, sc, seed, 3)) * 2.2, 0, 1)  # noqa: E731
ds, dy_ = near_line(np.zeros(1), np.zeros(1), 0, 10)


def under_y(x, z):
    y = BASE + 9 - 24 * (1 - billow(x, z, 150, 17)) ** 1.5 * (0.5 + 0.8 * np.clip(wave_noise(x, z, 420, 18) + 0.5, 0, 1)) + 5 * billow(x, z, 42, 19); d = np.hypot(x - EYE[0], z - EYE[1]); w = tk.smoothstep(300, 165, d); return y * (1 - w) + (BASE + 2 + 3 * billow(x, z, 42, 19)) * w


def upper_y(x, z):
    y = TOP - 6 + 20 * (1 - billow(x, z, 170, 27)) ** 1.4 + 6 * (1 - billow(x, z, 48, 28)); d = near_line(x, z, S("helix") + 500, S("dive") + 60)[0]; far_ = tk.smoothstep(260, 800, np.hypot(x - EYE[0], z - EYE[1])); return np.minimum(y, 181 + 34 * tk.smoothstep(40, 160, d)) + 16 * far_ * (1 - billow(x, z, 300, 29))


def s_at(y0, a, b):
    q = np.arange(a, b, 0.5); return float(q[np.argmin(np.abs(t.at(q)[:, 1] - y0))])


TA, TB = S("dive") + 26, s_at(113, S("dive"), S("low")); q_ = np.arange(S("dive"), S("low"), 0.5); p_ = t.at(q_); crossings = [(s_at(BASE + 3, S("dive"), S("low")), BASE + 3), (float(q_[np.argmin(np.abs(p_[:, 1] - upper_y(p_[:, 0], p_[:, 2]) - 1))]), TOP)]; ovals = []      # the upper sheet lies higher here than its middle height
for s, h in crossings:                                                       # where the tunnel goes through a sheet, the sheet has a hole that the tunnel's outer skin covers
    f = t.fwd(s); p = t.at(s); fl = tk.unit(V(f[0], 0, f[2])); sd = np.array([fl[2], 0, -fl[0]]); a = np.arange(26) * 2 * math.pi / 26; w = 30.0; ovals.append(p[None] + np.cos(a)[:, None] * fl * w / max(abs(f[1]), 0.45) + np.sin(a)[:, None] * sd * w)
a = np.arange(56) * 2 * math.pi / 56; WELL = lambda r: np.stack([EYE[0] + r * np.sin(a), EYE[1] + r * np.cos(a)], 1)  # noqa: E731


def lid(which):
    r = np.random.default_rng(31 + which); pts = [tuple(q) for q in WELL((168, 156)[which])] + [tuple(q[[0, 2]]) for q in ovals[which]]; l = np.arange(-1500, 1501, 36.0); D = tear(l); E_ = BN[None] * D[:, None] + BT[None] * l[:, None]; E_ = E_[np.hypot(E_[:, 0] - 260, E_[:, 1] - 250) < 1500]; pts += [tuple(q) for q in E_]
    fine = 24.0 if which else 40.0
    for step, lo, hi in ((fine, 0, 260), (62.0, 260, 640), (130.0, 640, 1500)):
        X, Z = np.meshgrid(np.arange(-1300, 1800, step), np.arange(-1300, 1500, step), indexing="ij"); X, Z = X.reshape(-1) + r.uniform(-0.3, 0.3, X.size) * step, Z.reshape(-1) + r.uniform(-0.3, 0.3, Z.size) * step; d = np.minimum(np.hypot(X - EYE[0] - 60, Z - EYE[1] + 60), 1e9) if which else np.hypot(X - 220, Z - 420) * 0.55; ok = (d >= lo) & (d < hi) & (past(X, Z) > step * 0.6) & (np.hypot(X - EYE[0], Z - EYE[1]) > 170 + step * 0.3); o = ovals[which]; ok &= edge_distance(o[:, [0, 2]], X, Z) > step * 0.35; ok &= ~inside(o[:, [0, 2]], X, Z); pts += list(zip(X[ok], Z[ok]))
    o = ovals[which][:, [0, 2]]; c0 = o.mean(0); small = c0 + (o - c0) * 0.96; R = (168, 156)[which] * 0.992; m = tri_mesh(pts, (under_y, upper_y)[which], lambda x, z: (past(x, z) > 2) & (np.hypot(x - EYE[0], z - EYE[1]) > R) & ~inside(small, x, z) & (np.hypot(x - 260, z - 250) < 1700), up=(-1.0, 1.0)[which]); return m, E_


def shade_under(P, N):
    d = past(P[:, 0], P[:, 2]); warm = np.exp(-np.clip(d, 0, 9e3) / 250) * np.clip(0.55 + 0.9 * (N[:, 0] * BN[0] + N[:, 2] * BN[1]), 0.15, 1.3); c = mix(UNDER["low"], UNDER["high"], np.clip((BASE + 12 - P[:, 1]) / 26, 0, 1)); c = c * 1.15; k = np.clip(warm, 0, 1)[:, None]; hot = np.clip(warm * 1.6 - 0.9, 0, 1)[:, None]; return (c * (1 - k) + tk.rgb(UNDER["warm"]) * k) * (1 - hot) + tk.rgb(UNDER["hot"]) * hot


def shade_upper(P, N):
    k = np.clip((N @ MOON) * 1.15 - 0.05 + 0.10 * wave_noise(P[:, 0], P[:, 2], 60, 33), 0, 1); c = np.where((k < 0.5)[:, None], mix(UNDER["dark"], UNDER["mid"], np.clip(k * 2, 0, 1)), mix(UNDER["mid"], UNDER["light"], np.clip(k * 2 - 1, 0, 1))) * 1.22; d = past(P[:, 0], P[:, 2]); w = np.clip(np.exp(-np.clip(d, 0, 9e3) / 60) * np.clip(0.3 + N[:, 0] * BN[0] + N[:, 2] * BN[1], 0, 1), 0, 1)[:, None]; return c * (1 - w) + tk.rgb(UNDER["warm"]) * w


def vapor(m, col, mat=None, **k):
    """Cloud keeps the colors given here and takes no part in the light bake."""
    m.C[:, :3] = np.float32(np.asarray(col) * 1.18); n = len(t.items); add(mat or cloud, m, bake=False, refine=False, **k); CLOUDS.extend(t.items[n:])


low_, E0 = lid(0); hang = lambda m: np.float32(np.stack([m.P[:, 0] * BT[0] + m.P[:, 2] * BT[1], -(m.P[:, 0] * BN[0] + m.P[:, 2] * BN[1])], 1)); low_.UV = hang(low_) * 0.68; vapor(low_, shade_under(low_.P.astype(float), tk.unit(low_.N.astype(float)))); high_, E1 = lid(1); high_.UV = hang(high_); vapor(high_, shade_upper(high_.P.astype(float), tk.unit(high_.N.astype(float))))
rows = []                                                                    # the torn edge itself, a rolled lip that catches the yellow
for u, bul in ((0, 0), (0.2, 12), (0.5, 20), (0.8, 13), (1, 0)):
    y = under_y(E0[:, 0], E0[:, 1]) * (1 - u) + upper_y(E0[:, 0], E0[:, 1]) * u; o = bul * (0.6 + 1.1 * billow(E0[:, 0], E0[:, 1] + 300 * u, 60, 35)); rows.append(np.stack([E0[:, 0] + BN[0] * o, y, E0[:, 1] + BN[1] * o], 1))
m = grid_mesh(np.array(rows), out=np.tile([BN[0], 0, BN[1]], (len(rows) * len(E0), 1))); m.UV = np.float32(np.stack([m.P[:, 0] * BT[0] + m.P[:, 2] * BT[1], m.P[:, 1] * 1.5], 1)); k = np.clip((m.P[:, 1] - BASE) / 34, 0, 1); vapor(m, mix(UNDER["hot"], UNDER["warm"], k) * (1.1 - 0.25 * k)[:, None])
rows = []                                                                    # the eye: a well of cloud round the mast, moonlit at the lip
for u, r0 in ((0, 168), (0.10, 146), (0.24, 130), (0.42, 122), (0.62, 119), (0.80, 123), (0.93, 137), (1, 156)):
    q = WELL(r0); lump = (0 if u in (0, 1) else 13.0) * (nz.fbm3(np.cos(a) * 2.6, np.full(56, u * 2.4), np.sin(a) * 2.6, 4, seed=37)); q = EYE + (q - EYE) * (1 + lump / r0)[:, None]; yb, yt = under_y(*WELL(168).T), upper_y(*WELL(156).T); rows.append(np.stack([q[:, 0], yb * (1 - u) + yt * u, q[:, 1]], 1))
G = np.array(rows); inn = np.tile(np.stack([-np.sin(a), 0 * a, -np.cos(a)], 1), (len(rows), 1)).reshape(len(rows), 56, 3); inn = np.concatenate([inn, inn[:, :1]], 1).reshape(-1, 3); m = grid_mesh(G, closed=True, out=inn); P, N = m.P.astype(float), tk.unit(m.N.astype(float)); k = np.clip((P[:, 1] - BASE + 4) / 32, 0, 1)[:, None]; vapor(m, shade_under(P, N) * 1.2 * (1 - k) + shade_upper(P, tk.unit(N + [0, 0.35, 0])) * k)


# the thunder tunnel: one closed skin, inside and outside
def tube_rows():
    b = np.arange(30) * 2 * math.pi / 30; path = [(s, 18.8, 5.0, 1) for s in np.arange(TA, TB + 0.1, (TB - TA) / 24)] + [(TB + 5, 20.5, 3.5, 1), (TB + 8, 25, 2.5, 1), (TB + 7, 29.5, 4, 0)] + [(s, 34, 13.0, 0) for s in np.linspace(TB - 4, TA + 6, 17)] + [(TA - 7, 31, 7, 0), (TA - 9, 24, 5, 1)]
    G = np.stack([t.off(np.full(30, s), (r + w * (0.75 - 1.5 * billow(b * 0 + s * 1.0 + 40 * np.cos(b), 40 * np.sin(b) + (0 if i else 500), 34, 41 + i))) * np.cos(b), (r + w * (0.75 - 1.5 * billow(b * 0 + s * 1.0 + 40 * np.cos(b), 40 * np.sin(b) + (0 if i else 500), 34, 41 + i))) * np.sin(b)) for s, r, w, i in path]); return G, path, b


G, path, b = tube_rows(); G = np.concatenate([G, G[:1]]); m = grid_mesh(G, closed=True); mid_ = t.off(TA + 60, 0, 0); inner = np.zeros((len(G), 31, 3)); inner[2:20] = -(G[2:20] - np.stack([t.at(path[i][0]) for i in range(2, 20)])[:, None])[:, list(range(30)) + [0]]
if (m.N.reshape(len(G), 31, 3) * inner).sum() < 0:
    m.flip()
P, N = m.P.astype(float), tk.unit(m.N.astype(float)); row = np.repeat(np.arange(len(G)), 31); isin = (row <= 26) | (row >= len(G) - 2); lump = np.clip(0.5 + 1.4 * wave_noise(P[:, 0] + P[:, 1], P[:, 2], 26, 45), 0, 1); c_in = mix(UNDER["tun"], UNDER["tunhi"], lump) * 1.05; k = np.clip((P[:, 1] - BASE) / 30, 0, 1)[:, None]; c_out = shade_under(P, N) * (1 - k) + shade_upper(P, N) * k; end = np.clip((path[0][0] + 26 - np.interp(row, np.arange(len(path)), [q[0] for q in path])) / 26, 0, 1)[:, None] * (row <= 26)[:, None]; c_in = c_in * (1 - 0.75 * end) + shade_upper(P, tk.unit(N + [0, 0.6, 0])) * 0.75 * end
# the paper bellies of the lid, a quarter of the size: two pictures round the tunnel, and as long as they are wide
rad = np.linalg.norm(G - G.mean(1, keepdims=True), axis=2).mean(1); step = np.linalg.norm(np.diff(G, axis=0), axis=2).mean(1) * 2 * 260 / (math.pi * (rad[1:] + rad[:-1])); TUBE_UV = np.stack(np.meshgrid(np.concatenate([[0], np.cumsum(step)]), np.arange(31) * 2 * 260 / 30, indexing="ij")[::-1], 2); m.UV = np.float32(TUBE_UV.reshape(-1, 2))
vapor(m, np.where(isin[:, None], c_in, c_out)); t.wall(TA - 4, TB + 6, r=15.5)
TUBE, TPATH = G, path


def ball(seg, rings):
    """A whole round belly, radius 1, its curl round +y (a small ring round the black middle keeps the curl clean there): directions, triangles, and where each corner of each triangle lies in the picture."""
    U = [(0.0, 1.0, 0.0)] + [(math.sin(math.pi * k / rings) * math.sin(q), math.cos(math.pi * k / rings), math.sin(math.pi * k / rings) * math.cos(q)) for k in [0.024 * rings, *range(1, rings - 1)] for q in 2 * math.pi * (np.arange(seg) + 0.5 * (k % 2 == 1)) / seg] + [(0.0, -1.0, 0.0)]
    I = [(0, 1 + j, 1 + (j + 1) % seg) for j in range(seg)] + [(len(U) - 1, len(U) - 1 - seg + (j + 1) % seg, len(U) - 1 - seg + j) for j in range(seg)]
    for k in range(1, rings - 1):
        for j in range(seg):
            a_, b_, c_, d_ = 1 + (k - 1) * seg + j, 1 + (k - 1) * seg + (j + 1) % seg, 1 + k * seg + j, 1 + k * seg + (j + 1) % seg; I += [(a_, b_, c_), (b_, d_, c_)] if k % 2 == 0 else [(a_, b_, d_), (a_, d_, c_)]
    U, I = np.array(U), np.array(I); w = np.einsum("ij,ij->i", np.cross(U[I[:, 1]] - U[I[:, 0]], U[I[:, 2]] - U[I[:, 0]]), U[I].mean(1)) < 0; I[w] = I[w][:, ::-1]; x_ = np.arctan2(U[:, 0], U[:, 2]) / (2 * math.pi) % 1; X_ = x_[I]; pole = (I == 0) | (I == len(U) - 1); X_ = np.where(pole, np.nan, X_)
    X_ += (np.nanmax(X_, 1, keepdims=True) - X_ > 0.5); X_ = np.where(pole, np.nanmean(X_, 1, keepdims=True), X_); return U, I, np.stack([X_, np.arccos(np.clip(U[:, 1], -1, 1))[I] / math.pi], 2)


def bellies(balls, seen, ink, seed, seg=(18, 9), low=None, sunk=None, squash=1.0):
    """Round heads of paper cloud, each with one curl turned to where the pilots come from, moonlight on the far side and a black line round it."""
    q_ = np.random.default_rng(seed)
    for k, (c, rr) in enumerate(balls):
        U_, I_, W_ = ball(*(seg[:2] if k == 0 else seg[-2:])); d_ = tk.unit(tk.unit(seen - c) + q_.normal(size=3) * 0.22); e_ = tk.unit(np.cross([0.0, 1.0, 0.0], d_)); U_ = U_ @ np.stack([e_, d_, np.cross(e_, d_)]); W_ = (W_ + [q_.random(), 0]) * 100.0; w_ = np.einsum("ij,ij->i", np.cross(U_[I_[:, 1]] - U_[I_[:, 0]], U_[I_[:, 2]] - U_[I_[:, 0]]), U_[I_].mean(1)) < 0; I_[w_] = I_[w_][:, ::-1]; W_[w_] = W_[w_][:, ::-1]
        for hull in (False,) if os.environ.get("NOHULL") else (False, True):      # the preview shows the black shells pink: NOHULL=1 leaves them out
            P = U_ * (rr + (ink if hull else 0)) * [1, squash, 1] + c
            if low is not None:
                P[:, 1] = np.maximum(P[:, 1], low)
            g_ = P[I_]; hid = np.zeros(len(I_), bool) if low is None else (g_[:, :, 1] < low + 0.1).all(1)
            for j, (c2, r2) in enumerate(balls):
                if j != k:
                    hid |= (np.linalg.norm((g_ - c2) / [1, squash, 1], axis=2) < r2 * 0.985).all(1)
            if sunk is not None:
                hid |= (g_[:, :, 1] < upper_y(g_[:, :, 0].reshape(-1), g_[:, :, 2].reshape(-1)).reshape(-1, 3) - sunk).all(1)
            if hid.all():
                continue
            if hull:
                m = mf.Mesh(P, I_[~hid][:, ::-1], -U_, np.zeros((len(P), 2))); vapor(m, np.tile(tk.rgb("#0a0616"), (m.nv, 1)), mat=flat); continue
            f_ = I_[~hid].reshape(-1); N_ = U_[f_]; m = mf.Mesh(P[f_], np.arange(len(f_)).reshape(-1, 3), N_, W_[~hid].reshape(-1, 2)); lit = np.clip((N_ @ MOON) * 1.9 - 0.15, 0, 1)[:, None]; m.C[:, :3] = np.float32((tk.rgb(HEADS[0]) * (1 - lit) + tk.rgb(HEADS[1]) * lit) * 1.24); m = tk.compact(m); vapor(m, m.C[:, :3].copy(), mat=belly)


HEADS = ("#5a49b4", "#d9cfff") if not STORM else ("#2f7090", "#d2f4f4")
puffs, SPOT = [], []                                                                   # cloud heads that stand up out of the lid beside the moonlit straight and far off
for q, (s, lat, r) in enumerate([(S("moon") - 60, -62, 26), (S("moon") - 5, -48, 17), (S("moon") + 50, 46, 19), (S("moon") + 96, -40, 15), (S("dive") + 8, 50, 26), (S("dive") + 40, -66, 32), (S("dive") + 130, 88, 46), (S("dive") + 160, -104, 52)]):      # the last three keep clear of the thunder tunnel: a corner of them hung inside it
    p = t.off(s, lat); puffs.append((p[0], TOP - 2, p[2], r, q)); SPOT.append(s)
for q in range(15):
    a_ = math.radians(MOON_AZ - 105 + 15 * q + r_.uniform(-5, 5)); d = r_.uniform(420, 980); puffs.append((EYE[0] + d * math.sin(a_), TOP - 6, EYE[1] + d * math.cos(a_), r_.uniform(48, 105), 20 + q))
for x, y, z, r, q in puffs:
    if past(np.array([x]), np.array([z]))[0] < r * 1.2:
        continue
    # a head of round paper bellies; behind each one stands a slightly bigger black one turned inside out, so an ink line runs round it from every side
    r0_ = np.random.default_rng(700 + q); n_ = 5 if q < 8 else 4; turn = r0_.uniform(0, 6.28); balls = [(np.array([x, y + 0.10 * r, z]), r * 0.92)] + [(np.array([x + r * 0.95 * math.cos(turn + 6.28 * k / n_), y + r * r0_.uniform(-0.12, 0.16), z + r * 0.95 * math.sin(turn + 6.28 * k / n_)]), r * r0_.uniform(0.46, 0.70)) for k in range(n_)]; ink = float(np.clip(0.035 * r + 0.0016 * math.hypot(x - EYE[0], z - EYE[1]), 0.7, 3.4))
    keep_low = math.hypot(x - EYE[0], z - EYE[1]) < 330; bellies(balls, t.at(SPOT[q] - 85) + V(0, 0.4 * r, 0) if q < 8 else V(EYE[0], y + 60, EYE[1]), ink, 800 + q, (16, 9, 12, 7) if q < 8 else (12, 7, 8, 5), None if keep_low else TOP - 12, None, 0.9)

# the mouth of the thunder tunnel wears the same round heads as a collar: they cover the ragged ring of its outer skin and leave the hole itself free
for q, (ds_, n_, r_in, off_) in enumerate(((-3.0, 9, 21.0, 0.2), (13.0, 8, 27.0, 0.55))):
    s = TA + ds_; r0_ = np.random.default_rng(760 + q); balls = []
    for k in range(n_):
        a_ = off_ + 2 * math.pi * k / n_; rr = r0_.uniform(12.5, 16.5); balls.append((t.off(s, (r_in + rr) * math.cos(a_), (r_in + rr) * math.sin(a_)), rr))
    bellies(balls, t.at(s - 70), 0.9, 780 + q, (15, 8), None, 9)

# =============================================================================================== the yellow road: breakwater, cliff road, moor, and the ramp that winds up the tall mast
RW = 3.4                                                                     # half width of the yellow
SR0, SR1, SR2 = S("breakwater") - 24, L + S("helix") + 6, L + S("helix") + 556      # the road begins on the round head of the breakwater, leaves the ground at the tall mast and breaks off in the cloud
under = lambda s: 16.7 + 0.5 * SM(20, 110, (np.asarray(s, float) - SR0) % L + SR0 - L)      # how far the road lies below the line  # noqa: E731


def flatframe(s):
    p, f = t.at(s % L), t.fwd(s % L); f = tk.unit(V(f[0], 0, f[2])); return p, f, V(f[2], 0, -f[0])


def deck(s):
    return float(t.at(s % L)[1] - under(s))


def side(s, lat, y, ahead=0.0):
    """A world point beside the line, measured level: lat meters to the right, at height y."""
    p, f, r = flatframe(s); return V(p[0], y, p[2]) + r * lat + f * ahead


def sweep(s0, s1, prof, step=6.0, closed=False, uv=1.0, crease=35.0):
    """Sweeps a cross-section of (lat, absolute height) along the line without leaning. Its outside is on the left hand when you walk along the points."""
    n = max(1, int(math.ceil((s1 - s0) / step))); Q = np.linspace(s0, s1, n + 1); G = []
    for s in Q:
        p, f, r = flatframe(s); q = np.asarray(prof(s), float); G.append(np.stack([p[0] + r[0] * q[:, 0], q[:, 1], p[2] + r[2] * q[:, 0]], 1))
    G = np.array(G); m = t._skin(G, Q - s0, closed, False, crease, uv); g = m.P[m.I]; c = g.mean(1); n_f = np.cross(g[:, 1] - g[:, 0], g[:, 2] - g[:, 0]); a, b = G[0, 0], G[0, 1]; k = int(np.argmin(((c - (a + b + G[1, 0]) / 3) ** 2).sum(1))); _, _, r = flatframe(s0); d = b - a; want = -d[1] * r + V(0, 1, 0) * (d @ r)
    if n_f[k] @ want < 0:
        m.flip()
    return m


def edge_l(s):
    d = deck(s); q = s if s < L else s - L; y = -3.0 if (s < L or q < 405) else d - 4; return [(-8.6 - 0.16 * (d + 2 - y), y), (-8.6, d + 1.9), (-7.3, d + 1.9), (-7.3, d), (-RW, d)]


def edge_r(s):
    d = deck(s); q = s if s < L else s - L; e = 8.2 if s < L else 8.2 + 15.0 * SM(30, 116, q) * SM(352, 332, q); y = -3.0 if (s < L or q < 335) else d - 4; return [(RW, d), (e, d), (e + 0.12 * (d - y), y)]


add(stone, sweep(SR0, SR1, edge_l, 7), "#a69cc4"); add(stone, sweep(SR0, SR1, edge_r, 7), "#a69cc4")
YEL = tk.rgb(YELLOW) * 1.45


def yellow_road(s0, s1, dead=0.0):
    """The yellow with its black dashes, all in one plane."""
    for a, b in ((-RW, -0.75), (0.75, RW)):
        add(flat, sweep(s0, s1, lambda s: [(a, deck(s)), (b, deck(s))], 6), YEL)
    for c in (0, 1):
        rows = []
        for k in range(int(math.ceil((s1 - s0) / 6))):
            if k % 2 == c:
                a, b = s0 + 6 * k, min(s0 + 6 * k + 6, s1); P = [side(a, -0.75, deck(a)), side(a, 0.75, deck(a)), side(b, 0.75, deck(b)), side(b, -0.75, deck(b))]; rows.append(facing(mf.Mesh(P, [(0, 1, 2), (0, 2, 3)], [(0, 1, 0)] * 4, [(0, 0), (1.5, 0), (1.5, 6), (0, 6)]), (0, 1, 0)))
        add(flat, mf.concat(rows), (INK, YEL)[c], refine=False)


yellow_road(SR0, SR1); yellow_road(SR1, SR2)
add(iron, sweep(SR1 - 14, SR2, lambda s: [(-4.4, deck(s) - 1.5), (-4.4, deck(s) + 0.9), (-RW, deck(s) + 0.9), (-RW, deck(s))], 7), RED, refine=False); add(iron, sweep(SR1 - 14, SR2, lambda s: [(RW, deck(s)), (RW, deck(s) + 0.9), (4.4, deck(s) + 0.9), (4.4, deck(s) - 1.5)], 7), RED, refine=False)
add(iron, sweep(SR1 - 14, SR2, lambda s: [(4.4, deck(s) - 1.5), (0, deck(s) - 2.6), (-4.4, deck(s) - 1.5)], 7), "#54487c", refine=False)
s = SR2; q = side(s, 0, deck(s)); _, f, r = flatframe(s)                     # the broken end: bent bars and a barrier
add(iron, struts([q + r * x + [0, -1, 0] for x in np.linspace(-4, 4, 7)], [q + r * (x * 1.15) + f * w + [0, -h, 0] for x, w, h in zip(np.linspace(-4, 4, 7), (7, 11, 6, 12, 8, 10, 5), (2, 5, 1, 6, 2, 3, 1))], 0.17), "#8a6a5a", refine=False)
paint(upright(q - r * 4.2 - f * 3 + [0, 1.0, 0], q + r * 4.2 - f * 3 + [0, 1.0, 0], 1.6, "stripes"), 1.0)
studs = [side(s, x, deck(s) + 0.25) for s in np.arange(SR0 + 6, SR2 - 6, 15.0) for x in (-RW - 0.35, RW + 0.35)]; add(glow, octa(studs, 0.3), "#ffcf5a", refine=False, vis=420)
P_ = side(SR0, 0, 0)                                                         # the round head of the breakwater with its little light
m = mf.cylinder(9.4, deck(SR0) + 3, 14, True, 8.4); add(stone, moved(m, P_[0], -3, P_[2]), "#a69cc4"); add(iron, moved(mf.cylinder(0.9, 5.0, 8), P_[0] - 5, deck(SR0), P_[2] - 3), RED, refine=False); add(glow, octa([P_ + [-5, deck(SR0) + 5.8, -3]], 1.1), "#ff5a3a", refine=False)
add(stone, moved(mf.box(2.0, 2.5, 2.0), *side(SR0, -7.95, deck(SR0))), "#a69cc4", refine=False)
if not away(P_ + [-5, deck(SR0) + 6.8, -3], 8):
    print("  beacon of the breakwater too close")

lamps_ = []                                                                  # lamp posts on the sea side: they draw the road from far off
for s in np.arange(SR0 + 30, SR1 - 20, 46.0):
    s += 9 if min(abs((s - g + L / 2) % L - L / 2) for g in t.gates) < 6 else 0
    a = side(s, -7.95, deck(s) + 1.9); b = a + [0, 5.6, 0]; c = side(s, -5.9, deck(s) + 8.0); add(iron, struts([a, b], [b, c], [0.2, 0.14]), "#3f3666", refine=False); lamps_.append(c); add(iron, moved(mf.cone(0.95, 0.9, 6), *(c + [0, 0.1, 0])), "#3f3666", refine=False, vis=300); t.lamp(c - [0, 0.6, 0], AMBER, level=1.0, at=9, reach=30)
add(glow, octa(lamps_, 0.55), "#ffd08a", refine=False)
legs, feet = [], []                                                          # trestles under the first part of the ramp, then cables from the mast
for k, s in enumerate(np.arange(SR1 + 16, SR1 + 180, 24.0)):
    for x in (-3.6, 3.6):
        a = side(s, x, deck(s) - 1.6); g = side(s, x * 1.5, 0); g[1] = float(ground(g[0], g[2])) - 1; legs.append((a, g, 0.34))
    a, b = side(s, -4.6, deck(s) - 9), side(s, 4.6, deck(s) - 9)
    if a[1] > ground(a[0], a[2]) + 2:
        legs.append((a, b, 0.24)); legs.append((side(s, -3.7, deck(s) - 1.8), b, 0.18))
add(iron, struts(*[[q[i] for q in legs] for i in (0, 1)], [q[2] for q in legs]), "#8d80b8", refine=False)
ropes, lampions = [], []
for s in np.arange(SR1 + 190, SR2 - 10, 27.0):
    a = side(s, 4.4, deck(s) + 0.5); y = min(a[1] + 44, 250); b = V(FOOT[0], y, FOOT[2]) + tk.unit(V(a[0] - FOOT[0], 0, a[2] - FOOT[2])) * 5; ropes.append((a, b)); c = side(s, -4.4, deck(s) + 0.5); lampions += [a + (b - a) * u for u in (0.22, 0.44, 0.66)]
add(iron, struts([q[0] for q in ropes], [q[1] for q in ropes], 0.16), "#b9a6ff", refine=False); add(glow, octa(lampions, 0.5), "#ffb04a", refine=False, vis=500)

tops_ = [side(s, 7.9, deck(s) + 8.2) for s in np.arange(SR0 + 300, L + 20, 27.0)]; add(iron, struts([q - [0, 8.4, 0] for q in tops_], tops_, 0.16), "#8d80b8", refine=False); flags_ = [[], [], []]
for a, b in zip(tops_[:-1], tops_[1:]):
    w = sag(a, b, 1.5, 9); add(iron, path_bar(w, 0.07), "#c8bcec", refine=False, vis=260)
    for k in range(1, 9):
        d = tk.unit(b - a); o = V(-d[2], 0, d[0]) * 0.05; T3 = np.array([w[k] - d * 1.0, w[k] + d * 1.0, w[k] - [0, 2.3, 0]]); flags_[k % 3] += [facing(mf.Mesh(T3 + o * e_, [(0, 1, 2)], [o * e_] * 3, [(0, 0), (1, 0), (0.5, 1)]), o * e_) for e_ in (1, -1)]
for c in range(3):
    add(flat, mf.concat(flags_[c]), (YEL, RED, tk.rgb(BONE) * 1.1)[c], refine=False)

# ---- beside the road: tetrapods, huts, harbor
r_ = np.random.default_rng(77); pod = mf.concat([moved(mf.cone(0.75, 2.3, 5), 0, 0, 0, rx=a, ry=b) for a, b in ((0, 0), (110, 0), (110, 120), (110, 240))]); pods = []
for s in np.arange(SR0 + 8, L + 104, 4.6):
    for k in range(2):
        p = side(s, -12.8 - 3.2 * k - r_.uniform(0, 1.6), 0.4 + (1.7 if k == 0 else 0.2) + r_.uniform(-0.4, 0.6)); pods.append(moved(pod, *p, rx=r_.uniform(0, 360), ry=r_.uniform(0, 360), rz=r_.uniform(0, 360), scale=r_.uniform(1.15, 1.6)))
for k in range(0, len(pods), 24):
    add(stone, mf.concat(pods[k:k + 24]), "#9a90bc", refine=False, vis=460)


def hut(s, lat, w, d, h, tint, roof, wins, sign=None, yaw=0.0):
    """A little tin studio on the ledge: lit windows toward the coming pilots, an aerial on the roof."""
    p, f, r = flatframe(s); o = side(s, lat, deck(s)); X = np.eye(4); c, n = math.cos(math.radians(yaw)), math.sin(math.radians(yaw)); X[:3, 0], X[:3, 1], X[:3, 2], X[:3, 3] = r * c - f * n, V(0, 1, 0), f * c + r * n, o; place(tin, mf.box(w, h, d), X, tint)
    g = [(-w / 2 - 0.6, h), (w / 2 + 0.6, h), (0, h + 0.34 * w)]; place(tin, prims.extrude_xy(g, d + 1.4), X, roof)
    for k, (name, x, y, ww) in enumerate(wins):
        u0, v0, u1, v1 = art.cell(name); hh = ww * (v1 - v0) / (u1 - u0); paint(pic(name, ww, hh, x, y).move(0, 0, -d / 2 - 0.16).transform(X), 1.05, vis=320)
    t.lamp(on(X, 0, h * 0.5, -d / 2 - 3), AMBER, level=0.9, at=5, reach=18); place(iron, struts([(w * 0.3, h, 0), (w * 0.3 - 1.4, h + 5.2, 0), (w * 0.3 - 1.0, h + 4.2, 0)], [(w * 0.3, h + 6.4, 0), (w * 0.3 + 1.4, h + 5.2, 0), (w * 0.3 + 1.0, h + 4.2, 0)], 0.09), X, BONE, refine=False, vis=300)
    return X


hut(118, 15.4, 8.0, 7.0, 5.0, "#c9483a", "#4a3f78", [("win1", -1.5, 2.7, 3.4), ("door", 2.4, 1.75, 1.8)]); hut(162, 14.6, 6.4, 8.0, 5.6, "#d8cba8", "#8c2f2a", [("win0", 0, 2.9, 4.2)]); hut(206, 14.8, 9.0, 6.5, 4.6, "#7a68b8", "#2f2850", [("win3", -2.2, 2.4, 3.2), ("win2", 2.0, 2.4, 3.2)]); hut(252, 14.2, 6.6, 7.0, 5.4, "#c9483a", "#4a3f78", [("win2", -0.8, 2.7, 3.4)]); hut(296, 14.8, 8.4, 7.0, 5.2, "#d8cba8", "#3a3164", [("win1", -1.6, 2.7, 3.6), ("door", 2.7, 1.75, 1.8)])
for s, lat, name in ((88, 13.5, "post2"), (140, 19.4, "post0"), (184, 19.2, "post1"), (230, 19.4, "post3"), (274, 19.2, "post2")):      # posters on boards along the ledge
    p, f, r = flatframe(s); X = np.eye(4); X[:3, 0], X[:3, 1], X[:3, 2], X[:3, 3] = r, V(0, 1, 0), f, side(s, lat - 1.6, deck(s)); paint(pic(name, 4.4, 6.1, 0, 4.3).transform(X), 0.85, vis=380); place(iron, mf.concat([cbox(0.3, 7.4, 0.3).move(x, 3.7, 0.4) for x in (-2, 2)]), X, "#3f3666", refine=False, vis=380)


def boat(x, z, yaw, L_, tint, lit):
    """A moored fishing boat: hull, wheelhouse, one mast, one light."""
    q = np.linspace(-1, 1, 7); w = np.array([0.72, 0.95, 1.0, 1.0, 0.86, 0.52, 0.04]) * L_ * 0.17; sh = np.array([0.0, 0, 0, 0.05, 0.2, 0.5, 0.95]) * L_ * 0.09; H = L_ * 0.13; G = np.array([[(-a, H + b, u * L_ / 2), (-a * 0.72, -0.6, u * L_ * 0.46), (a * 0.72, -0.6, u * L_ * 0.46), (a, H + b, u * L_ / 2)] for u, a, b in zip(q, w, sh)]); X = at(x, 0.4, z, yaw)
    hull = facing(mf.Mesh(G.reshape(-1, 3), prims._grid_indices(6, 3), np.tile([0, 1.0, 0], (28, 1)), np.zeros((28, 2))), (0, -1, 0)); g = hull.P[hull.I]; n = np.cross(g[:, 1] - g[:, 0], g[:, 2] - g[:, 0]); c = g.mean(1); bad = (n * (c - [0, H * 1.5, 0])).sum(1) < 0; hull.I[bad] = hull.I[bad][:, ::-1]; hull.recompute_normals(); hull.box_uv(); place(tin, hull, X, tint); place(tin, facing(mf.Mesh(G[0], [(0, 1, 2), (0, 2, 3)], np.tile([0, 0, -1.0], (4, 1)), G[0][:, :2]), (0, 0, -1)), X, tint)
    D = G[:, [0, 3]] - [0, 0.02, 0]; place(tin, facing(mf.Mesh(D.reshape(-1, 3), prims._grid_indices(6, 1), np.tile([0, 1.0, 0], (14, 1)), D.reshape(-1, 3)[:, [0, 2]]), (0, 1, 0)), X, "#8a7ab0"); place(tin, mf.box(L_ * 0.2, L_ * 0.17, L_ * 0.24).move(0, H, -L_ * 0.18), X, BONE); place(iron, struts([(0, H, L_ * 0.1), (0, H + L_ * 0.42, L_ * 0.1), (0, H + L_ * 0.42, L_ * 0.1)], [(0, H + L_ * 0.5, L_ * 0.1), (0, H + L_ * 0.1, L_ * 0.48), (0, H + L_ * 0.12, -L_ * 0.45)], [0.16, 0.05, 0.05]), X, "#2f2850", refine=False)
    for ry in (0, 90, 180, 270):
        paint(pic(lit, L_ * 0.13, L_ * 0.11, 0, H + L_ * 0.105).move(0, 0, -L_ * (0.12 if ry % 180 == 0 else 0.10) - 0.12).rotate(0, ry, 0).move(0, 0, -L_ * 0.18).transform(X), 1.05, vis=280)
    add(glow, octa([on(X, 0, H + L_ * 0.52, L_ * 0.1)], 0.6), ("#ff5a3a", "#5affc0")[int(L_) % 2], refine=False)


boat(40, -330, 14, 21, "#c9483a", "win1"); boat(62, -262, 172, 17, "#4f6fc0", "win0"); boat(44, -188, 8, 24, "#3a3164", "win3"); boat(78, -120, 40, 19, "#d8a03a", "win2"); boat(96, -388, 100, 18, "#4f6fc0", "win1")
for x, z in ((24, -430), (-34, -262), (-42, -96), (-36, 30)):                # buoys with a lamp
    add(tin, moved(mf.cone(2.0, 4.6, 8), x, 0.2, z, rx=8), RED, refine=False); add(glow, octa([(x, 5.3, z + 0.6)], 0.6), "#ffcf5a", refine=False)


# ---- the sea fort: steel houses on legs, silhouetted against the yellow tear
def fort(x, z, yaw, y, w, k):
    X = at(x, 0, z, yaw); h = 0.62 * w; place(iron, struts([(a * w * 0.75, -4, b * w * 0.75) for a in (-1, 1) for b in (-1, 1)] + [(a * w * 0.62, y * 0.45, -w * 0.62) for a in (-1, 1)], [(a * w * 0.34, y, b * w * 0.34) for a in (-1, 1) for b in (-1, 1)] + [(-a * w * 0.38, y * 0.93, -w * 0.38) for a in (-1, 1)], [1.0] * 4 + [0.35] * 2, 5), X, "#4a3f78", refine=False)
    place(tin, mf.cylinder(w * 0.62, h, 8).rotate(0, 22.5, 0).move(0, y, 0), X, ("#8a3a44", "#5b4c98", "#7a68b8", "#8a3a44")[k]); place(iron, mf.cylinder(w * 0.74, 0.7, 8).rotate(0, 22.5, 0).move(0, y - 0.7, 0), X, "#2f2850"); place(iron, mf.cylinder(w * 0.68, 0.6, 8).rotate(0, 22.5, 0).move(0, y + h, 0), X, "#2f2850")
    for q in range(8):
        paint(pic("win%d" % ((q * 3 + k) % 4), w * 0.27, w * 0.25, 0, y + h * 0.52).move(0, 0, -w * 0.62 * math.cos(math.pi / 8) - 1.3).rotate(0, 45 * q, 0).transform(X), 1.1)
    place(iron, struts([(0, y + h, 0), (-3, y + h + 9, 0), (-2, y + h + 11, 0)], [(0, y + h + 15, 0), (3, y + h + 9, 0), (2, y + h + 11, 0)], [0.32, 0.16, 0.16]), X, BONE, refine=False); add(glow, octa([on(X, 0, y + h + 15.6, 0)], 0.9), "#ff4a30", refine=False); return X


FORT = [(-238, 300, 12, 25, 22, 0), (-282, 352, 40, 31, 26, 1), (-226, 372, -8, 21, 18, 2), (-300, 288, 25, 19, 17, 3)]
for q in FORT:
    fort(*q)
for a, b in ((0, 1), (0, 2), (1, 3)):
    (xa, za, _, ya, wa, _), (xb, zb, _, yb, wb, _) = FORT[a], FORT[b]; p0, p1 = V(xa, ya, za), V(xb, yb, zb); d = tk.unit((p1 - p0) * [1, 0, 1]); p0, p1 = p0 + d * wa * 0.6, p1 - d * wb * 0.6; add(iron, mf.beam(p0, p1, 1.6, 0.4), "#4a3f78", refine=False); add(iron, struts([p0 + [0, 1.6, 0]], [p1 + [0, 1.6, 0]], 0.12), BONE, refine=False)
X = at(-282, 31 + 16 + 1, 352, 40); X = at(-282, 48.0, 352, 163); paint(pic("skull", 17, 14.9, 0, 8.5), 1.0 if not STORM else 0.9); X = None

# =============================================================================================== the masts
def clear_of_line(a, b, need=12.0, n=60):
    """The straight piece from a to b keeps this distance from the line."""
    u = np.linspace(0, 1, n)[:, None]; P = np.asarray(a, float) * (1 - u) + np.asarray(b, float) * u; T_ = t.P[::3]; return min(np.sqrt(((P[k:k + 20, None] - T_[None]) ** 2).sum(2)).min() for k in range(0, n, 20)) >= need


WIRE_LAMPS = []


def guys(top, half, heights, reach, start=0.0, n=8, most=4, r=0.13, red=2, need=12.5):
    """Stay wires from the mast to the ground, only where they keep well away from the line."""
    A, B, got = [], [], 0
    for k in range(n):
        a_ = math.radians(start + 360.0 * ((k * 3) % n) / n); d = V(math.sin(a_), 0, math.cos(a_)); g = V(top[0], 0, top[2]) + d * reach
        if not inside(COAST, g[0], g[2]) or got >= most:
            continue
        g[1] = float(ground(g[0], g[2])) + 0.2; rows = [V(top[0], y, top[2]) + d * half for y in heights]
        if all(clear_of_line(q, g, need) for q in rows):
            got += 1; A += rows; B += [g] * len(rows); add(stone, moved(cbox(2.6, 2.2, 2.6), *g), "#8d80b8", refine=False, vis=380)
            for q in rows[:red]:
                WIRE_LAMPS.extend([q + (g - q) * u for u in (0.3, 0.6)])
    if A:
        add(iron, struts(A, B, r), "#c8bcec", refine=False)
    return got


BEACONS = []
for k, (p, top) in enumerate(zip(MASTS, (124.0, 118.0, 127.0, 121.0))):
    x, z = p[0], p[2]; y0 = float(ground(x, z)) - 0.5; Y = np.linspace(y0, top, 10); H = np.interp(Y, [y0, y0 + 12, top], [3.6, 2.5, 1.2]); lattice(np.stack([0 * Y + x, Y, 0 * Y + z], 1), H, band=1, leg=0.36, thin=0.17, vis=430, phase=45 + 20 * k); add(stone, moved(cbox(9, 2.0, 9), x, y0 + 0.6, z), "#8d80b8", refine=False)
    if k == 0:                                                               # four different heads, so that a pilot knows which one is next
        add(iron, moved(tk.ring_pipe(5.0, 0.42, 20, 5), x, top + 5, z, ry=60), BONE, refine=False); add(iron, moved(tk.ring_pipe(5.0, 0.42, 20, 5), x, top + 5, z, ry=150), BONE, refine=False); add(iron, moved(tk.ring_pipe(5.0, 0.42, 20, 5), x, top + 5, z, rx=90), RED, refine=False)
    if k == 1:
        for h_, w in ((-3, 11), (-8, 8), (-13, 5.5)):
            add(iron, struts([(x - w, top + h_, z - w * 0.4)], [(x + w, top + h_, z + w * 0.4)], 0.34), BONE, refine=False); add(iron, struts([(x + a * w, top + h_ - 1.6, z + a * w * 0.4) for a in (-1, -0.6, 0.6, 1)], [(x + a * w, top + h_ + 1.6, z + a * w * 0.4) for a in (-1, -0.6, 0.6, 1)], 0.2), YELLOW, refine=False)
    if k == 2:
        q = np.linspace(0, 1, 44); add(iron, path_bar(np.stack([x + (5.2 - 3.4 * q) * np.cos(q * 26), top - 10 + 17 * q, z + (5.2 - 3.4 * q) * np.sin(q * 26)], 1), 0.32), YELLOW, refine=False)
    if k == 3:
        for a_ in (20, 140, 260):
            add(tin, moved(mf.cone(3.4, 2.4, 12), x + 4.0 * math.sin(math.radians(a_)), top - 6, z + 4.0 * math.cos(math.radians(a_)), rx=-90, ry=a_), BONE, refine=False)
    BEACONS.append((x, top + (10.8 if k == 0 else 7.6 if k == 2 else 2.2), z)); add(iron, struts([(x, top - 1, z)], [(x, top + (10 if k == 0 else 7 if k == 2 else 1.6), z)], 0.2), BONE, refine=False)
    guys((x, 0, z), 1.6, (top - 6, top - 32), 52, start=25 * k, most=4)
# cables from mast to mast with pennants, above the slalom
for a, b in ((0, 1), (1, 2), (2, 3)):
    p, q = V(MASTS[a][0], 116, MASTS[a][2]), V(MASTS[b][0], 116, MASTS[b][2]); w = sag(p, q, 7, 22); add(iron, path_bar(w, 0.12), "#c8bcec", refine=False); rows = []
    for k in range(1, 22):
        d = tk.unit(w[k] - w[k - 1]); o = V(-d[2], 0, d[0]) * 0.06; T3 = np.array([w[k] - d * 1.5, w[k] + d * 1.5, w[k] - [0, 3.6, 0]]); rows += [facing(mf.Mesh(T3 + o * e_, [(0, 1, 2)], [o * e_] * 3, [(0, 0), (1, 0), (0.5, 1)]), o * e_) for e_ in (1, -1)]
    for c in range(3):
        add(flat, mf.concat([rows[j + e_] for j in range(2 * c, len(rows), 6) for e_ in (0, 1)]), (YEL, RED, tk.rgb(BONE) * 1.1)[c], refine=False, vis=600)

# ---- the tallest one
FX, FY, FZ = FOOT; YT = np.concatenate([np.arange(55, 262, 9.4), [262]]); HT = np.interp(YT, [55, 80, 190, 262], [11.5, 7.6, 4.6, 2.2]); lattice(np.stack([0 * YT + FX, YT, 0 * YT + FZ], 1), HT, band=2, leg=0.62, thin=0.27, vis=520, phase=45)
for a, b in ((-1, -1), (-1, 1), (1, -1), (1, 1)):
    add(stone, moved(mf.box(6, 5, 6), FX + a * 11.5, 52.5, FZ + b * 11.5), "#8d80b8", refine=False)


def platform(y, r, tint="#54487c"):
    a = np.arange(8) * math.pi / 4 + math.pi / 8; add(iron, moved(mf.cylinder(r, 0.9, 8).rotate(0, 22.5, 0), FX, y - 0.9, FZ), tint, refine=False); q = np.stack([FX + (r - 0.3) * np.cos(a), 0 * a + y, FZ + (r - 0.3) * np.sin(a)], 1)
    add(pics, mf.concat([upright(q[k], q[(k + 1) % 8], 1.7, "rail", 2) for k in range(8)]), 1.0, soft=True, vis=330); add(iron, struts([(FX, y - 8, FZ)] * 8, q - [0, 0.8, 0], 0.3), "#8d80b8", refine=False)


platform(84, 16); platform(99, 19); platform(140, 13); platform(158, 13); platform(196, 12); platform(236, 8)
X = at(FX, 99, FZ, 0); add(tin, moved(mf.cylinder(14.5, 9.5, 8).rotate(0, 22.5, 0), FX, 99, FZ), "#8a3a44"); add(tin, moved(mf.cylinder(17.4, 0.8, 8, True, 16.0).rotate(0, 22.5, 0), FX, 108.5, FZ), "#2f2850", refine=False)      # the studio, lit all round: the last station still sending
for q in range(8):
    f_ = 14.5 * math.cos(math.pi / 8) + 1.3; paint(mf.concat([pic("win%d" % ((q + j) % 4), 4.7, 4.3, x_, 4.6) for j, x_ in enumerate((-2.7, 2.7))]).move(0, 0, -f_).rotate(0, 45 * q, 0).transform(X), 1.15); paint(pic("dial", 10.4, 1.5, 0, 8.1).move(0, 0, -f_).rotate(0, 45 * q, 0).transform(X), 1.2); d = V(math.sin(math.radians(45 * q)), 0, math.cos(math.radians(45 * q))); t.lamp(V(FX, 103, FZ) + d * 24, AMBER, level=0.8, at=10, reach=44)
for a_, y, r in ((200, 122, 4.2), (320, 134, 3.6), (90, 140, 4.6), (255, 158, 3.6), (20, 162, 4.4), (150, 202, 4.0), (285, 206, 3.4)):      # small dishes and drums bolted to the mast
    d = V(math.sin(math.radians(a_)), 0, math.cos(math.radians(a_))); h_ = float(np.interp(y, YT, HT)); c = V(FX, y, FZ) + d * (h_ + 2.4); add(tin, moved(mf.cylinder(r, 1.6, 14), *c, rx=90, ry=a_), BONE, refine=False); add(iron, struts([V(FX, y, FZ)], [c], 0.4), "#8d80b8", refine=False); add(flat, moved(mf.cylinder(r * 0.45, 0.3, 10), *(c + d * 1.7), rx=90, ry=a_), RED, refine=False)
SKULL_YAW = 72.0; X = at(FX, 113.5, FZ, SKULL_YAW); sk = pic("skull", 27, 23.6, 0, 11.8).move(0, 0, -11.5).transform(X); paint(sk, 1.2)      # the radio skull looks at everyone who comes over the moor
place(iron, struts([(-12, 1, -11), (12, 1, -11), (-12, 1, -11), (-12, 20, -11), (-12, 10, -11), (12, 10, -11)], [(-12, 20, -11), (12, 20, -11), (12, 1, -11), (12, 20, -11), (-4, 10, 0), (4, 10, 0)], 0.4), X, "#54487c", refine=False); back = pic("skull", 27, 23.6, 0, 11.8, front=1).move(0, 0, -9.4).transform(X); add(pics, back, "#3a3164", bake=False, vis=300)
BEACONS.append((FX, 268.5, FZ)); add(iron, struts([(FX, 258, FZ)], [(FX, 267, FZ)], 0.5), BONE, refine=False)
guys((FX, 0, FZ), 5, (214, 176, 140), 150, start=10, n=12, most=5, r=0.2, need=13)
for y in (126.0, 240.0):                                                     # the station's signal: rings of yellow that run outward on the beat
    for k, r in enumerate((16.0, 27.0, 39.0, 52.0, 66.0)):
        t.mover(t.part([(glow, moved(tk.ring_pipe(r, 0.42 - 0.05 * k, 40, 3), rx=90), tk.rgb(YELLOW) * (1.15 - 0.17 * k))], "hold", pivot=(FX, y + 1.2 * k, FZ), world=True, period=4, window=(0.4 * k, 0.4 * k + 0.75)))

# ---- masts that stand in the clouds far off, and the beacons on every top
for x, z, top, h_ in ((640, 330, 250, 3.4), (150, 420, 226, 2.6), (560, 80, 236, 3.0)):
    if past(np.array([x]), np.array([z]))[0] > 40 and clear_of_line((x, 160, z), (x, top, z), 40):
        Y = np.linspace(158, top, 8); lattice(np.stack([0 * Y + x, Y, 0 * Y + z], 1), np.linspace(h_, 1.1, 8), band=1, leg=0.42, thin=0.2, cross=False); BEACONS.append((x, top + 2, z))
for c in (0, 1):
    t.mover(t.part([(glow, octa(BEACONS[c::2], 1.5), "#ff3a24")], "hold", pivot=(0, 0, 0), world=True, period=4, window=((0, 2.4), (2, 0.4))[c]))
if WIRE_LAMPS:
    add(glow, octa(WIRE_LAMPS, 0.45), "#ff5038", refine=False, vis=520)

# ---- the moor: standing stones, wind-bent trees, tufts
r_ = np.random.default_rng(99); rows = {"tree": [], "tuft": []}
for k in range(900):
    s = r_.uniform(405, S("helix") + 30) if k % 3 else r_.uniform(S("low"), S("edge") - 20); lat = r_.choice([-1, 1]) * (13 + 42 * r_.random() ** 1.6 if k % 3 else r_.uniform(4, 70)); p = side(s, lat, 0)
    if not inside(COAST, p[0], p[2]) or edge_distance(COAST, p[0], p[2]) < 6 or np.hypot(p[0] - FX, p[2] - FZ) < 26:
        continue
    p[1] = float(ground(p[0], p[2])) - 0.25; kind = "tree" if k % 24 == 0 and abs(lat) > 17 else "tuft"
    if kind == "tree" and len(rows["tree"]) >= 26 or kind == "tuft" and len(rows["tuft"]) > 330:
        continue
    f_, w = t.fwd(s), (r_.uniform(9, 13) if kind == "tree" else r_.uniform(2.2, 4.4)); yaw = math.degrees(math.atan2(f_[0], f_[2])) + r_.uniform(-25, 25); rows[kind].append(pic(kind, w, w * (0.79 if kind == "tree" else 0.59), 0, w * (0.39 if kind == "tree" else 0.27)).rotate(0, yaw, 0).move(*p))
for k in range(0, len(rows["tree"]), 9):
    add(pics, mf.concat(rows["tree"][k:k + 9]), "#1a1430", soft=True, bake=False, vis=520)
for k in range(0, len(rows["tuft"]), 60):
    add(pics, mf.concat(rows["tuft"][k:k + 60]), "#b8a070", soft=True, bake=False, vis=210)
for k in range(26):
    s = r_.uniform(410, 990); p = side(s, r_.choice([-1, 1]) * r_.uniform(17, 48), 0)
    if inside(COAST, p[0], p[2]) and np.hypot(p[0] - FX, p[2] - FZ) > 26 and min(np.hypot(p[0] - q[0], p[2] - q[2]) for q in MASTS) > 9:
        h_ = r_.uniform(2.5, 7.5); add(slate, moved(mf.cylinder(r_.uniform(1.0, 1.9), h_ + 1.5, 5, True, 0.6), p[0], float(ground(p[0], p[2])) - 1.2, p[2], rx=r_.uniform(-10, 10), ry=r_.uniform(0, 90), rz=r_.uniform(-10, 10)), "#a294cc", refine=False, vis=420)

# =============================================================================================== lightning: flat torn-paper bolts, a pale one in front of a black one
FLASH = "#fff3b0" if not STORM else "#d8fff0"                                # pale yellow, not white: it reads as a flash and is kind to the eyes


def zbolt(y0, y1, w, n=7, amp=0.55, seed=1, back=1.2, grow=0.45):
    """(pale mesh, ink mesh) of a zigzag from y1 down to a point at y0, seen from both sides."""
    q = np.random.default_rng(seed); y = np.linspace(y1, y0, 2 * n); x = np.zeros(2 * n); s_ = 1
    for k in range(1, 2 * n):
        x[k] = x[k - 1] + (s_ * w * amp * q.uniform(1.0, 1.7) if k % 2 else -s_ * w * amp * q.uniform(0.35, 0.8)); y[k] += (0.42 if k % 2 == 0 else -0.10) * (y1 - y0) / (2 * n)
        if q.random() < 0.5 and k % 2 == 0:
            s_ = -s_
    x -= x[-1] * np.linspace(0, 1, 2 * n) ** 0.7; th = np.linspace(1.0, 0.16, 2 * n); th[-1] = 0.03; out = []
    for g, z in ((0.0, 0.0), (grow, back)):
        h_ = w * th / 2 + g; P = np.concatenate([np.stack([x - h_, y + 0.25 * h_, 0 * x + z], 1), np.stack([x + h_, y - 0.25 * h_, 0 * x + z], 1)]); m = 2 * n; I = np.concatenate([[(k, k + 1, k + m), (k + 1, k + m + 1, k + m)] for k in range(m - 1)]); out.append(mf.concat([facing(mf.Mesh(P + [0, 0, 0.06 * d], I, np.tile([0, 0, float(d)], (len(P), 1)), P[:, :2]), (0, 0, d)) for d in (-1, 1)]))
    return out


def forked(P, r, seed, branch=0.5):
    """A jagged discharge along a chain of points, with twigs."""
    q = np.random.default_rng(seed); P = np.asarray(P, float); A, B, R = list(P[:-1]), list(P[1:]), [r] * (len(P) - 1)
    for k in range(1, len(P) - 1):
        if q.random() < branch:
            d = P[k + 1] - P[k]; e = d + q.normal(size=3) * np.linalg.norm(d) * 0.55; A += [P[k], P[k] + e * 0.6]; B += [P[k] + e * 0.6, P[k] + e * 1.1 + q.normal(size=3) * 0.8]; R += [r * 0.6, r * 0.35]
    return struts(A, B, R)


# ---- inside the thunder tunnel: one stretch of cloud after the other lights up, on every second beat
C_ = np.stack([t.at(TPATH[i][0]) for i in range(25)]); LITC = ("#5a49b4", "#cdbfff") if not STORM else ("#2f6c86", "#b8f4e8")
for k in range(4):
    rows = np.arange(6 * k, 6 * k + 7); G = TUBE[rows]; c = C_[rows][:, None]; v = G - c; d = np.linalg.norm(v, axis=2, keepdims=True); m = grid_mesh(c + v * (1 - 1.3 / d), closed=True, out=-np.concatenate([v, v[:, :1]], 1).reshape(-1, 3)); m.UV = np.float32(TUBE_UV[rows].reshape(-1, 2)); lump = np.clip(0.5 + 1.6 * wave_noise(m.P[:, 0] + m.P[:, 1], m.P[:, 2], 22, 61 + k), 0, 1); ends = np.repeat(np.sin(np.linspace(0.25, math.pi - 0.25, 7)), 31); m.C[:, :3] = np.float32(mix(*LITC, lump * ends) * (0.65 + 0.75 * ends)[:, None])
    q = np.random.default_rng(300 + k); a0 = 5 + 9 * k; walk = []                  # the bolt creeps along the wall
    for j, i in enumerate(np.linspace(6 * k + 0.4, 6 * k + 5.6, 12)):
        i0 = int(i); a0 += q.integers(-3, 4); g = TUBE[i0][a0 % 30] * (1 - i + i0) + TUBE[min(i0 + 1, 24)][a0 % 30] * (i - i0); cc = C_[i0] * (1 - i + i0) + C_[min(i0 + 1, 24)] * (i - i0); walk.append(cc + (g - cc) * 0.84)
    bm = forked(walk, 0.42, 310 + k, 0.7); t.mover(t.part([(flash, m), (glow, bm, FLASH)], "hold", pivot=(0, 0, 0), world=True, period=8, phase=0, window=(2 * k, 2 * k + 0.5)))
    t.mover(t.part([(glow, forked(walk, 0.2, 310 + k, 0.0), "#8f6cff" if not STORM else "#3fb89a")], "hold", pivot=(0, 0, 0), world=True, period=8, window=(2 * k + 0.5, 2 * k + 1.4)))

# ---- far strikes over the sea and the moor: on the beat, one at a time
FAR_ = 16 if not STORM else 8
for k, (x, z, yaw, w) in enumerate(((-760, 700, -60, 15), (1080, 250, 95, 15), (300, -1080, 180, 16), (-820, -300, -110, 15))):
    pale, dark = zbolt(4, 146, w, 6, 0.6, 400 + k, 1.5, 1.6); X = at(x, 0, z, yaw); pm = pale.copy().transform(X); r = 90.0; a = np.arange(20) * 2 * math.pi / 20; cl_ = mf.Mesh([(x, 140, z)] + [(x + r * math.cos(q), 141, z + r * math.sin(q)) for q in a], [(0, i + 1, (i + 1) % 20 + 1) for i in range(20)], [(0, -1, 0)] * 21); cl_.C[:, 3] = 0.0; cl_.C[np.abs(cl_.P[:, 0] - x) + np.abs(cl_.P[:, 2] - z) < 1, 3] = 0.75
    t.mover(t.part([(glow, pm, FLASH), (haze, cl_, "#c9b8ff" if not STORM else "#9af0dc")], "hold", pivot=(0, 0, 0), world=True, period=FAR_, window=(FAR_ / 4 * k, FAR_ / 4 * k + 0.5)))
    t.mover(t.part([(glow, pm, "#7a5be0" if not STORM else "#2f9a86")], "hold", pivot=(0, 0, 0), world=True, period=FAR_, window=(FAR_ / 4 * k + 0.5, FAR_ / 4 * k + 1.0)))


# =============================================================================================== the dish field
def dish(r, name, deep=0.26, seg=20):
    """A big radio ear with a painted face, open toward -z, its middle at the origin. (picture mesh, back mesh, rim, feed, lamp)"""
    u0, v0, u1, v1 = art.cell(name); a = np.arange(seg) * 2 * math.pi / seg; F, B = [], []
    for q in (0.0, 0.36, 0.7, 1.0):
        F.append(np.stack([q * r * np.cos(a), q * r * np.sin(a), 0 * a + deep * r * (1 - q * q)], 1))
    for q in (0.12, 0.6, 1.0):
        B.append(np.stack([q * r * np.cos(a), q * r * np.sin(a), 0 * a + deep * r * (1 - q * q) + (0.9 if q < 1 else 0.1)], 1))      # the back shell meets the rim
    f = grid_mesh(np.array(F), closed=True, out=np.tile([0, 0, -1.0], (4 * (seg + 1), 1))); f.UV = np.float32(np.stack([(u0 + u1) / 2 + f.P[:, 0] / r * (u1 - u0) * 0.495, (v0 + v1) / 2 + f.P[:, 1] / r * (v1 - v0) * 0.495], 1)); b = grid_mesh(np.array(B), closed=True, out=np.tile([0, 0, 1.0], (3 * (seg + 1), 1)))
    foc = (0, 0, -0.62 * r); feed = struts([(0.97 * r * math.cos(q), 0.97 * r * math.sin(q), 0) for q in np.radians((90, 210, 330))], [foc] * 3, 0.028 * r); return f, b, moved(tk.ring_pipe(r, 0.045 * r, seg, 4), z=0.25), feed, octa([foc], 0.10 * r)


def dish_rows(r, name, tint=1.05, back="#6f61a8", rim=RED):
    f, b, e, d, l = dish(r, name); return [(neon, f, tint * 1.6), (tin, b, back), (iron, e, rim), (iron, d, BONE), (glow, l, "#ff5a30")]


DISHES = [(20, -31, 11, 0, 4), (52, 33, 13, 1, 8), (86, -46, 14, 2, 12), (118, 62, 15, 0, 9), (150, -33, 12, 1, 5), (176, 40, 13, 2, 10), (214, -58, 15, 0, 13), (232, 46, 12, 1, 7), (-52, 52, 13, 2, 12)]
for k, (ds_, lat, r, which, rise) in enumerate(DISHES):                      # they nod together, as if they listened
    s = S("dishes") + ds_; p = side(s, lat, 0); g = float(ground(p[0], p[2])); hub = V(p[0], g + r * 0.95 + rise * 0.55, p[2]); q = t.at(s - 95); d = q - hub; yaw = math.degrees(math.atan2(-d[0], -d[2])); pit = -math.degrees(math.atan2(d[1] + 14, math.hypot(d[0], d[2]))) * 0.8
    add(iron, struts([(p[0] + a * r * 0.42, g - 1.5, p[2] + b * r * 0.42) for a in (-1, 1) for b in (-1, 1)], [hub - [0, r * 0.1, 0]] * 4, 0.5), "#8d80b8", refine=False); add(stone, moved(mf.box(r, 1.6, r), p[0], g - 1.0, p[2]), "#8d80b8", refine=False)
    t.mover(t.part([(m_, moved(q_, z=-0.32 * r), c_) for m_, q_, c_ in dish_rows(r, "dish%d" % which)] + [(iron, cbox(r * 0.5, r * 0.5, r * 0.24).move(0, 0, r * 0.2), "#54487c")], "swing", pivot=hub, world=True, rot=(-pit, yaw, 0), axis=(0, 1, 0), a1=9.0 * (1 if k % 2 else -1), period=16, phase=2 * k))
for s0_, lat in ((S("dishes") - 40, -17.5), (S("dishes") - 40, 17.5)):       # two rows of low lights lead through the field
    add(glow, octa([side(s, lat, ground(*side(s, lat, 0)[[0, 2]]) + 1.4) for s in np.arange(s0_, S("edge") - 6, 18.0)], 0.55), "#ffcf5a", refine=False)


# =============================================================================================== the relay ship: its bow thrown up on the rocks, its stern still sending
def hull(X, length, keel, sheer, beam, tints, n=12):
    """A hull along local +x, open at the broken end x = 0. keel, sheer, beam: functions of u = 0..1. Returns skin(u, f, side): a point on it."""
    prof_f, prof_w = np.array([0.0, 0.07, 0.26, 0.60, 0.90, 1.0]), np.array([0.0, 0.62, 0.90, 0.99, 1.0, 1.03]); U = np.linspace(0, 1, n + 1)

    def skin(u, f, sd):
        u, f = np.asarray(u, float), np.asarray(f, float); w = beam(u) * np.interp(f, prof_f, prof_w) * np.where(f < 0.6, 1 - 0.55 * SM(0.72, 1, u) * (1 - f / 0.6), 1.0); y = keel(u) + (sheer(u) - keel(u)) * f; return np.stack([u * length, y, sd * w], -1)
    for sd in (-1, 1):
        for a, b, c in ((0, 2, tints[0]), (2, 4, tints[1]), (4, 5, tints[2])):
            G = np.stack([skin(U, np.full(n + 1, prof_f[j]), sd) for j in range(a, b + 1)], 1); m = grid_mesh(G, out=np.tile([0.15, -0.1, float(sd)], (G.shape[0] * G.shape[1], 1))); m.UV = np.float32(m.P[:, :2]); place(iron, m, X, c)
    D = np.stack([skin(U, np.full(n + 1, 0.93), sd) for sd in (-1, 1)], 1); m = grid_mesh(D, out=np.tile([0, 1.0, 0], (2 * n + 2, 1))); m.UV = np.float32(m.P[:, [0, 2]]); place(tin, m, X, tints[3])
    for sd in (-1, 1):
        G = np.stack([skin(U, np.full(n + 1, f_), sd) - [0, 0, sd * 0.3] for f_ in (0.93, 1.0)], 1); m = grid_mesh(G, out=np.tile([0, 0, -float(sd)], (2 * n + 2, 1))); m.UV = np.float32(m.P[:, :2]); place(iron, m, X, tints[2])
    ring = np.concatenate([skin(np.zeros(6), prof_f, -1)[::-1], skin(np.zeros(6), prof_f, 1)[1:]]); ring[:, 0] += 0.8; c = ring.mean(0); m = mf.Mesh(np.concatenate([[c], ring]), [(0, i + 1, i + 2) for i in range(len(ring) - 1)] + [(0, len(ring), 1)], np.tile([-1.0, 0, 0], (len(ring) + 1, 1)), np.zeros((len(ring) + 1, 2))); place(flat, facing(m, (-1, 0, 0)), X, INK, bake=False)
    if beam(1.0) > 1:
        ring = np.concatenate([skin(np.ones(6), prof_f, -1)[::-1], skin(np.ones(6), prof_f, 1)[1:]]); m = mf.Mesh(np.concatenate([[ring.mean(0)], ring]), [(0, i + 1, i + 2) for i in range(len(ring) - 1)] + [(0, len(ring), 1)], np.tile([1.0, 0, 0], (len(ring) + 1, 1)), np.zeros((len(ring) + 1, 2))); place(iron, facing(m, (1, 0, 0)), X, tints[1])
    ribs = [skin(np.zeros(6) - 0.012 * (k + 1), prof_f, sd) * [1, 1, 0.96] for k in range(2) for sd in (-1, 1)]; place(iron, mf.concat([path_bar(q, 0.32) for q in ribs]), X, "#a0523a", refine=False); return skin


def grin(skin, X, u0_, u1_, f0, f1, sd, lift=1.2, n=9, m_=4):
    """The painted shark grin, laid over the plates."""
    a0, b0, a1, b1 = art.cell("bow"); U, F = np.meshgrid(np.linspace(0, 1, n + 1), np.linspace(0, 1, m_ + 1), indexing="ij"); P = skin(u0_ + (u1_ - u0_) * U.reshape(-1), f0 + (f1 - f0) * F.reshape(-1), sd) + [0.3, 0, sd * lift]; m = facing(mf.Mesh(P, prims._grid_indices(n, m_), np.tile([0, 0, float(sd)], (len(P), 1)), np.stack([a0 + U.reshape(-1) * (a1 - a0), b0 + F.reshape(-1) * (b1 - b0)], 1)), (0, 0, sd)); paint(m.transform(X), 1.15)


mid_b = t.at((S("bulge") + S("bulge_end")) / 2); WX, WZ, KEEL = mid_b[0] - 92, mid_b[2], 37.0; BOWX = at(WX, KEEL, WZ, pitch=9)
bow_ = hull(BOWX, 75, lambda u: 5 * u + 12 * np.clip((u - 0.70) / 0.30, 0, 1) ** 2, lambda u: 20 + 5 * u + 5 * u ** 3, lambda u: 9.5 * (1 - np.clip((u - 0.35) / 0.65, 0, 1) ** 2.2) + 0.25, ("#b8362c", "#3f3578", BONE, "#6f61a0"))
for sd in (1, -1):
    grin(bow_, BOWX, 0.46, 0.93, 0.16, 0.90, sd)
port = [on(BOWX, *(bow_(u, 0.74, sd) + [0, 0, sd * 0.05])) for u in np.linspace(0.06, 0.40, 6) for sd in (-1, 1)]; add(glow, octa(port, 0.85), "#ffb84a", refine=False)
place(tin, mf.box(13, 6.5, 12).move(40, 23.5, 0), BOWX, "#8a3a44"); place(iron, struts([(40, 30, 0), (40, 44, 0), (40, 50, 0), (40, 44, -6)], [(40, 55, 0), (72, 32, 0), (4, 24, 0), (40, 44, 6)], [0.6, 0.12, 0.12, 0.3]), BOWX, BONE, refine=False); add(glow, octa([on(BOWX, 40, 55.8, 0)], 0.9), "#ff4a30", refine=False)
place(flat, mf.concat([mf.box(0.4, 9 - k, 1.6).move(-0.4, 3 + 2 * k, z) for k, z in enumerate((-6, -3, 1, 5))]), BOWX, "#b8362c", refine=False); t.lamp(on(BOWX, -6, 8, 0), "#ff9a40", level=1.1, at=8, reach=26); add(glow, octa([on(BOWX, -0.6, 9, 3), on(BOWX, -0.6, 13, -4)], 0.8), "#ff9a40", refine=False)
for sd in (1, -1):
    t.lamp(V(WX + 50, 30, WZ + sd * 34), "#c8b8ff" if not STORM else "#8fe0d0", level=0.7, at=20, reach=60)


def crag(x, z, y0, y1, r0, r1, seed, tint="#c4b8f0", seg=9, rows=6):
    """A sea stack."""
    a = np.arange(seg) * 2 * math.pi / seg; G = []
    for k in range(rows):
        u = k / (rows - 1); y = y0 + (y1 - y0) * u; r = r0 + (r1 - r0) * u ** 0.7; q = r * (1 + 0.55 * nz.fbm3(np.cos(a) * 1.4 + seed, np.full(seg, u * 2.6), np.sin(a) * 1.4, 3, seed=seed)); G.append(np.stack([x + q * np.cos(a), y + 0 * a, z + q * np.sin(a)], 1))
    G.append(np.tile([[x, y1 + 0.6, z]], (seg, 1))); G = np.array(G); c = np.array([x, 0, z]); out = G - c; out[..., 1] = 0; out[-1] = [0, 1.0, 0]; m = grid_mesh(G, closed=True, out=np.concatenate([out, out[:, :1]], 1).reshape(-1, 3), uv=np.stack([np.tile(np.arange(seg + 1) * 2 * math.pi / seg * (r0 + r1) / 2, rows + 1), G[:, [0] * (seg + 1), 1].reshape(-1)], 1)); add(slate, m, tint, refine=False); FOAMY.append((x, z, r0))


FOAMY = []
crag(WX + 14, WZ, -4, KEEL + 3, 13, 9, 3); crag(WX + 66, WZ, -4, KEEL + 7, 10, 7.5, 4); crag(WX + 1, WZ + 12, -4, 15, 8, 4, 5); crag(WX + 73, WZ - 12, -4, 9, 7, 3, 6)
STX = at(mid_b[0] + 49, -1.0, WZ - 30, yaw=-64, roll=7, pitch=-9)            # the stern half
stern = hull(STX, 58, lambda u: 0 * u + 7 * np.clip((u - 0.8) / 0.2, 0, 1) ** 2, lambda u: 16 + 3 * u, lambda u: 9.5 * (1 - 0.35 * np.clip((u - 0.6) / 0.4, 0, 1) ** 2), ("#b8362c", "#3f3578", BONE, "#6f61a0"), 8)
for k, (w, h, d, x) in enumerate(((30, 5.4, 15, 34), (24, 5.0, 12.5, 35), (15, 4.6, 11, 32))):
    y = 16.5 + 5.2 * k; place(tin, mf.box(w, h, d).move(x, y, 0), STX, (BONE, "#c9bfae", BONE)[k])
    for sd in (0, 180):
        paint(mf.concat([pic("win%d" % ((j + k) % 4), 3.4, 3.1, (j - (w // 5 - 1) / 2) * 4.6, y + h * 0.5) for j in range(int(w // 5))]).move(0, 0, -d / 2 - 0.8).rotate(0, sd, 0).move(x, 0, 0).transform(STX), 1.1, vis=700)
    paint(mf.concat([pic("win%d" % k, 3.2, 2.9, x_, y + h * 0.5) for x_ in (-2.4, 2.4)]).move(0, 0, -w / 2 - 0.8).rotate(0, 90, 0).move(x, 0, 0).transform(STX), 1.1, vis=700)
place(iron, mf.cylinder(3.0, 11, 10, True, 2.6).move(46, 22, 0), STX, RED); place(iron, mf.cylinder(3.1, 2.4, 10, True, 3.0).move(46, 28.5, 0), STX, INK); lattice(np.stack([on(STX, 28, y, 0) for y in np.linspace(31, 66, 7)]), np.linspace(1.8, 0.7, 7), band=1, leg=0.3, thin=0.16, cross=False); SHIPTOP = on(STX, 28, 68, 0); add(glow, octa([SHIPTOP], 1.1), "#ff4a30", refine=False); place(iron, struts([(28, 62, 0), (28, 62, 0)], [(56, 20, 0), (3, 19, 0)], 0.12), STX, BONE, refine=False)
for k, r in enumerate((5.0, 9.0, 13.5)):                                     # it is still sending
    t.mover(t.part([(glow, moved(tk.ring_pipe(r, 0.3, 28, 3), rx=90), tk.rgb(YELLOW) * (1.1 - 0.2 * k))], "hold", pivot=SHIPTOP - [0, 1.5, 0], world=True, period=2, window=(0.5 * k, 0.5 * k + 0.6)))

# =============================================================================================== the sea cave
q = np.arange(S("cave") - 60, S("cave") + 60, 1.0); p = t.at(q); SIN = float(q[np.argmax(inside(COAST, p[:, 0], p[:, 2]))]); q = np.arange(S("cave_end") - 60, S("cave_end") + 60, 1.0); p = t.at(q); SOUT = float(q[np.argmin(inside(COAST, p[:, 0], p[:, 2]))])
BIG = lambda s: 10.0 * SM(S("cave") + 122, S("cave") + 160, s) * SM(S("chamber") + 4, S("chamber") - 34, s)  # noqa: E731
phi = np.radians(np.linspace(-72, 252, 25)); rows, SC_ = [], np.linspace(SIN - 11, SOUT + 11, int((SOUT - SIN + 22) / 5.0) + 1)
for s in SC_:
    p, f, r = flatframe(s); n1 = nz.fbm3(np.full(25, s / 17.0), 1.9 * np.cos(phi) + 5, 1.9 * np.sin(phi), 4, seed=71); n2 = np.floor(3 * nz.fbm3(np.full(25, s / 40.0), 1.2 * np.cos(phi) + 9, 3.4 * np.sin(phi), 2, seed=72) + 0.5); R_ = np.maximum(18.2 + BIG(s) + 6.0 * n1 + 1.3 * n2, 15.6); e_ = max(SM(SIN + 16, SIN + 4, s), SM(SOUT - 16, SOUT - 4, s)); R_ = R_ * (1 - e_) + 15.4 * e_; rows.append(p + r * (R_ * np.cos(phi))[:, None] + V(0, 1, 0) * (R_ * np.sin(phi) * (1 + 0.12 * (BIG(s) > 5)))[:, None])
G = np.array(rows); CAVE_G = G; ctr = np.stack([t.at(s) for s in SC_])[:, None]; m = grid_mesh(G, out=(ctr - G).reshape(-1, 3), uv=np.stack([np.repeat(SC_, 25), np.tile(phi * 20, len(SC_))], 1)); y = m.P[:, 1]; m.C[:, :3] = np.float32(mix("#b7a8e4" if not STORM else "#9ac0cc", "#7ad8d0", SM(9, 0, y) * 0.7)); add(slate, m); t.wall(SIN - 2, SOUT + 2, r=13.0)
for s, x in ((SIN - 24, 7), (SIN - 26, -9), (SOUT + 20, 6), (SOUT + 22, -8)):
    t.lamp(side(s, x, 3.0), PLANKTON, level=0.75, at=14, reach=46)
for k in (slice(0, 4), slice(len(SC_) - 4, len(SC_))):                      # the outside of the rock at both mouths
    v = tk.unit(CAVE_G[k] - ctr[k]); g = CAVE_G[k] + v * (1.6 + 2.6 * np.abs(nz.fbm3(CAVE_G[k][..., 0] / 7, CAVE_G[k][..., 1] / 7, CAVE_G[k][..., 2] / 7, 3, seed=73)))[..., None]; end_ = 0 if k.start == 0 else -1; g[end_] = CAVE_G[k][end_]; add(slate, grid_mesh(g, out=v.reshape(-1, 3)), "#9c90cc")
for s in np.arange(SIN + 4, SOUT - 2, 23.0):
    k = int(round((s - SIN) / 23)); t.lamp(side(s, 6 if k % 2 else -6, 1.2), PLANKTON, level=0.62, at=12, reach=42)
r_ = np.random.default_rng(5); boulders, spikes = [], []
for s_, sg in ((SIN - 5, -1), (SOUT + 5, 1)):                                # rocks round both mouths
    for a_ in np.linspace(-32, 212, 13):
        rr = 25.5 + r_.uniform(-0.5, 3.0); R_ = r_.uniform(5.5, 8.6); p = side(s_ + sg * r_.uniform(-3, 2), rr * math.cos(math.radians(a_)), 0); p[1] = t.at(s_)[1] + rr * math.sin(math.radians(a_)); m = mf.icosphere(1.0, 1); q = m.P.astype(float); m.P = np.float32(q * (1 + 0.5 * nz.fbm3(q[:, 0] * 1.3 + a_, q[:, 1] * 1.3, q[:, 2] * 1.3, 2, seed=81))[:, None] * R_ * [1, 0.85, 1] + p); m.recompute_normals(); m.box_uv(); boulders.append(m)
add(slate, mf.concat(boulders), "#9c90cc", refine=False)
for k in range(70):                                                          # stalactites, never lower than the soft wall
    s = r_.uniform(SIN + 4, SOUT - 4); i = int(np.argmin(np.abs(SC_ - s))); j = r_.integers(8, 17); p = CAVE_G[i, j]; c = t.at(SC_[i]); h_ = math.hypot(p[0] - c[0], p[2] - c[2]); ln = r_.uniform(2.5, 9.0)
    while ln > 1.6 and math.hypot(h_ - 0.2 * ln, max(p[1] - ln - c[1], 0)) < 13.2:
        ln -= 0.5
    if ln > 1.6:
        spikes.append(moved(mf.cone(0.22 * ln + 0.3, ln + 0.8, 5, False), p[0], p[1] + 0.8, p[2], rx=180))
add(slate, mf.concat(spikes), "#8f84c0", refine=False, vis=330)
WAVE = lambda s: 3.4 * math.sin(s * 0.55) * (0.25 + abs(math.sin(s * 0.047)) ** 2)  # noqa: E731
for sd in (-1, 1):                                                           # the wave of the station runs along both walls, drawn in plankton
    Q = np.arange(SIN + 6, SOUT - 5, 1.7); W = []
    for s in Q:
        i = int(np.argmin(np.abs(SC_ - s))); W.append(side(s, sd * (min(abs((CAVE_G[i, j] - t.at(SC_[i])) @ flatframe(SC_[i])[2]) for j in ((4, 5, 6) if sd > 0 else (18, 19, 20))) - 1.5), t.at(s)[1] - 2.5 + WAVE(s)))
    W = np.array(W); add(glow, path_bar(W, 0.13), "#1c8f7c", refine=False)
    for c in range(3):
        cut_ = [path_bar(W[k:k + 9], 0.26) for k in range(8 * c, len(W) - 8, 24)]; t.mover(t.part([(glow, mf.concat(cut_), PLANKTON)], "hold", pivot=(0, 0, 0), world=True, period=3, window=(c, c + 1.0)))
SK = S("chamber") - 58; hole = side(SK, -15, t.at(SK)[1] + 23.5); a = np.arange(12) * math.pi / 6      # the chamber: a shaft of moonlight, and the drowned sound system
add(glow, facing(mf.Mesh([hole] + [hole + [5.0 * math.cos(q), -0.3, 5.0 * math.sin(q)] for q in a], [(0, i + 1, (i + 1) % 12 + 1) for i in range(12)], [(0, -1, 0)] * 13), (0, -1, 0)), "#e8dcff" if not STORM else "#b8fff0", refine=False); add(haze, tk.beam(hole - [0, 0.5, 0], V(hole[0], 0.6, hole[2]), 4.4, 6.0, 12, 0.30), "#cfc0ff" if not STORM else "#9af0dc", soft=True); t.lamp(hole - [0, 5, 0], "#d8ccff", level=1.5, at=14, reach=52)
r_ = np.random.default_rng(15)
for k, (ds_, lat, w, n) in enumerate(((-86, 19.5, 5.4, 3), (-79, 21.0, 4.6, 4), (-70, 21.5, 6.0, 3), (-61, 21.0, 5.0, 4), (-52, 20.0, 5.6, 3))):
    s = S("chamber") + ds_; f = t.fwd(s); p = side(s, lat, -1.5); e = t.at(s - 34) - p; yaw = math.degrees(math.atan2(-e[0], -e[2])); y = -1.5
    for j in range(n):
        X = at(p[0] + r_.uniform(-0.4, 0.4), y, p[2] + r_.uniform(-0.4, 0.4), yaw + r_.uniform(-14, 14), roll=r_.uniform(-3, 3)); place(tin, mf.box(w, w * 0.96, w * 0.8), X, ("#3a3164", "#4a3f78", "#2f2850")[(k + j) % 3], refine=False); paint(pic("speaker", w * 0.92, w * 0.9, 0, w * 0.48).move(0, 0, -w * 0.4 - 0.12).transform(X), 1.0); y += w * 0.96
X = at(*side(S("chamber") - 70, 17.6, 0.6), yaw=yaw); paint(pic("dial", 12, 1.75, 0, 1.0).transform(X), 1.2)

# ---- where there is no road the sea draws one: ribbons of glowing plankton under the line
r_ = np.random.default_rng(61); ribbons = [[], []]
for s0_, s1_ in ((S("wreck") - 8, SIN - 10), (SOUT + 12, S("breakwater") - 34)):
    for lat, w_, c in ((-5.2, 0.9, 0), (5.2, 0.9, 0), (0.0, 1.5, 1), (-8.6, 0.4, 0), (8.6, 0.4, 0)):
        for k in range(int((s1_ - s0_) // 12)):
            if c == 1 and k % 2 or c == 0 and r_.random() < 0.22:
                continue
            Q = np.linspace(s0_ + 12 * k, s0_ + 12 * k + 12.0, 5); hw = w_ * np.array([0.15, 0.8, 1.0, 0.8, 0.15]) * r_.uniform(0.7, 1.2); x_ = lat + 1.3 * np.sin(Q * 0.11 + lat) * (c == 0); P = np.array([side(s, x + d * h_, 0.85) for s, x, h_ in zip(Q, x_, hw) for d in (-1, 1)]); ribbons[c].append(facing(mf.Mesh(P, prims._grid_indices(4, 1), np.tile([0, 1.0, 0], (10, 1)), np.zeros((10, 2))), (0, 1, 0)))
for c in (0, 1):
    add(glow, mf.concat(ribbons[c]), tk.rgb(PLANKTON) * (0.6, 1.15)[c], refine=False, soft=True)
crag(622, -122, -4, 12, 9, 4, 41); crag(500, -118, -4, 7, 7, 4, 42); crag(596, -206, -4, 19, 11, 4, 43); crag(556, -286, -4, 9, 8, 4, 44); crag(488, -322, -4, 24, 12, 5, 45); crag(655, -240, -4, 27, 14, 5, 46)
for x, y, z in ((622, 12, -122), (596, 19, -206), (488, 24, -322)):          # lamps on the stacks
    add(iron, struts([(x, y - 1, z)], [(x, y + 5, z)], 0.35), BONE, refine=False); add(glow, octa([(x, y + 6, z)], 1.0), "#ffb84a", refine=False); t.lamp((x, y + 5, z), AMBER, level=1.0, at=8, reach=26)
c = t.at(SIN); X = at(c[0] + 15, c[1] + 25, c[2] + 27, 228); paint(pic("waves", 17, 17), 1.1); t.items[-1].mesh.transform(X); place(iron, struts([(-6, -18, 6), (6, -18, 6), (-6, -5, 0.4), (6, -5, 0.4)], [(-6, 6, 0.4), (6, 6, 0.4), (-4, -9, 14), (4, -9, 14)], 0.45), X, "#54487c", refine=False)      # the station's sign over the mouth of the cave

for k, z in enumerate((-20, -62, -104, -150, -196)):                          # big horns on the cliff blare out over the sea
    i = int(np.argmin(np.hypot(COAST[:, 0] - 440, COAST[:, 1] - z))); o = V(OUT[i][0], 0, OUT[i][1]); p = V(COAST[i][0], (25, 32, 23, 30, 25)[k], COAST[i][1]) + o * 4.0; yaw = math.degrees(math.atan2(o[0], o[2])) + 14; R_ = (6.0, 7.5, 5.4, 7.0, 6.2)[k]; X = at(*p, yaw, pitch=-4); w = [(0.0, 1.0), (3.0, 1.2), (7.0, 2.6), (10.0, R_ * 0.62), (12.0, R_)]
    for sg, tint in ((1, BONE), (-1, RED)):
        a = np.arange(15) * 2 * math.pi / 15; G = np.array([np.stack([(r_k - (0.25 if sg < 0 else 0)) * np.cos(a), (r_k - (0.25 if sg < 0 else 0)) * np.sin(a), 0 * a + z_k], 1) for z_k, r_k in w]); v = np.stack([np.cos(a), np.sin(a), 0 * a - 0.4], 1) * sg; m = grid_mesh(G, closed=True, out=np.tile(np.concatenate([v, v[:1]]), (5, 1))); m.C[:, :3] *= np.float32(np.repeat((1.0 if sg > 0 else np.array([0.05, 0.10, 0.35, 0.8, 1.25])[:, None] * np.ones((1, 16))) if sg < 0 else np.ones((5, 16)), 1, 0).reshape(-1, 1)); place(iron, m, X, tk.rgb(tint) * 1.3)
    place(iron, tk.ring_pipe(R_, 0.3, 20, 4).move(0, 0, 12.0), X, "#2f2850", refine=False); place(flat, mf.sphere(1.3, 8, 6).move(0, 0, 4.4), X, YEL, refine=False); place(iron, struts([(0, -7, -2), (0, 6, -2)], [(0, -1.6, 7), (0, 1.6, 7)], 0.4), X, "#54487c", refine=False); t.lamp(on(X, 0, 2, 17), AMBER, level=0.9, at=8, reach=26)

# =============================================================================================== the lighthouse
LX, LZ = 74.0, -492.0; crag(LX, LZ, -4, 9, 24, 13, 12, rows=5, seg=12); crag(LX + 22, LZ - 9, -4, 5, 9, 4, 13); crag(LX - 17, LZ + 14, -4, 6, 8, 4, 14); H0, H1 = 8.0, 58.0
for k in range(5):                                                           # red and bone bands
    a, b = H0 + (H1 - H0) * k / 5, H0 + (H1 - H0) * (k + 1) / 5; ra, rb = 6.4 - 2.6 * k / 5, 6.4 - 2.6 * (k + 1) / 5; add(iron, moved(mf.cylinder(ra, b - a, 12, False, rb), LX, a, LZ), (RED, BONE)[k % 2] if not STORM else ("#3f8f8a", BONE)[k % 2])
add(iron, moved(mf.cylinder(5.6, 0.8, 12), LX, H1, LZ), "#2f2850"); add(iron, moved(mf.cone(4.2, 4.6, 12), LX, H1 + 7.4, LZ), "#2f2850"); add(glow, moved(mf.cylinder(2.5, 6.4, 10), LX, H1 + 0.9, LZ), "#ffd97a", refine=False); add(iron, struts([(LX + 3.4 * math.cos(q), H1 + 0.8, LZ + 3.4 * math.sin(q)) for q in np.arange(6) * math.pi / 3], [(LX + 3.4 * math.cos(q), H1 + 7.6, LZ + 3.4 * math.sin(q)) for q in np.arange(6) * math.pi / 3], 0.2), "#2f2850", refine=False); a = np.arange(12) * math.pi / 6; q = np.stack([LX + 5.4 * np.cos(a), 0 * a + H1 + 0.8, LZ + 5.4 * np.sin(a)], 1); add(pics, mf.concat([upright(q[k], q[(k + 1) % 12], 1.6, "rail") for k in range(12)]), 1.0, soft=True, vis=300)
for k, (y, a_) in enumerate(((22, 95), (34, 150), (45, 60), (28, 215))):     # its few lit windows
    rr = float(np.interp(y, (H0, H1), (6.4, 3.8))); paint(pic("win%d" % k, 3.0, 2.8).move(0, 0, -rr - 0.15).rotate(0, a_, 0).move(LX, y, LZ), 1.1)
t.mover(t.part([(haze, mf.concat([tk.beam((sx * 3.2, 0, 0), (sx * 210, -7, 0), 1.9, 12, 8, 0.34) for sx in (-1, 1)]), "#ffe9a0" if not STORM else "#b8ffe8")], "spin", pivot=(LX, H1 + 4, LZ), world=True, axis=(0, 1, 0), a1=11.25)); t.lamp((LX, H1 + 4, LZ), "#ffd97a", level=0.8, at=26, reach=90)
for k, (x, z, h_, r) in enumerate(((150, -590, 12, 9), (215, -590, 17, 10), (96, -604, 9, 8), (20, -600, 10, 7), (286, -500, 15, 10), (290, -455, 24, 11))):
    if near_line(np.array([x]), np.array([z]), 0, L)[0][0] > r + 13:
        crag(x, z, -4, h_, r, r * 0.45, 20 + k)
rows = []                                                                    # foam round every rock
for x, z, r in FOAMY:
    a = np.arange(10) * math.pi / 5; u0, v0, u1, v1 = art.cell("foam"); P, U, I = [], [], []
    for k in range(10):
        q0, q1 = a[k], a[k] + math.pi / 5; f0 = (k * 0.37) % 0.75; b_ = len(P); P += [(x + r * 0.9 * math.cos(q0), 1.2, z + r * 0.9 * math.sin(q0)), (x + r * 0.9 * math.cos(q1), 1.2, z + r * 0.9 * math.sin(q1)), (x + r * 1.55 * math.cos(q1), 0.9, z + r * 1.55 * math.sin(q1)), (x + r * 1.55 * math.cos(q0), 0.9, z + r * 1.55 * math.sin(q0))]; ua, ub = u0 + (u1 - u0) * f0, u0 + (u1 - u0) * (f0 + 0.22); U += [(ua, v1), (ub, v1), (ub, v0), (ua, v0)]; I += [(b_, b_ + 1, b_ + 2), (b_, b_ + 2, b_ + 3)]
    rows.append(facing(mf.Mesh(P, I, np.tile([0, 1.0, 0], (len(P), 1)), U), (0, 1, 0)))
add(pics, mf.concat(rows), "#c9bff0" if not STORM else "#b8e8f0", soft=True, bake=False, vis=520)

# =============================================================================================== hazards, all on the beat (150 a minute: 0.4 s each)
VIO = "#8f6cff" if not STORM else "#3fb89a"


def level_part(meshes, move, s, lat=0.0, vert=0.0, **k):
    return t.part(meshes, move, s=s, lat=lat, vert=vert, level=True, **k)


# HUMMING WIRE: two live wires turn between two posts like a skipping rope
SW = S("w1") + 84; q = np.linspace(-1, 1, 15); bow = 9.0 * np.cos(q * math.pi / 2) ** 0.8; rope, hot, shp = [], [], []
for sg in (-1, 1):
    W = np.stack([q * 14.6, sg * bow, 0 * q], 1); rope.append(path_bar(W, 0.40, 4)); hot += [W[k] for k in (3, 5, 7, 9, 11)]; shp += [tk.capsule(W[k], W[k + 2], 0.5) for k in range(1, 13, 2)]
t.hazard("HUMMING WIRE", SW, level_part([(glow, mf.concat(rope), "#ff3a28"), (glow, octa(hot, 0.85), "#fff3b0")], "spin", SW, axis=(1, 0, 0), a1=45.0 if not STORM else 60.0, shapes=shp), sound="hz_reel", reach=10, cue="hz_lightning", cue_beat=0.0)
for sg in (-1, 1):
    a = t.off(SW, sg * 15.6, 0); a = side(SW, sg * 15.6, a[1]); g = float(ground(a[0], a[2])); add(iron, struts([(a[0], g - 1, a[2]), a + [0, -9, 0], a + [0, -9, 0]], [a + [0, 2.4, 0], a + flatframe(SW)[1] * 6 - [0, a[1] - g, 0], a - flatframe(SW)[1] * 6 - [0, a[1] - g, 0]], [0.6, 0.3, 0.3], 5), YEL, refine=False); add(iron, mf.concat([moved(mf.cylinder(0.85, 1.5, 8), a[0], a[1] - 2.8 - 3.0 * j, a[2]) for j in range(4)]), INK, refine=False); add(tin, moved(mf.cylinder(1.0, 0.9, 10), a[0], a[1] - 0.45, a[2]), BONE, refine=False)

# LIGHTNING RODS: three rods across the way. The ball glows for two beats, then the bolt comes down on the beat and leaves the air charged until the next one
PR = 6 if not STORM else 4


def rod_field(name, s0_, lanes, low, high, rods_):
    """Bolts in lanes, one after the other. rods_: copper rods on the ground carry the balls."""
    out = []
    for k, lat in enumerate(lanes):
        pale, dark = zbolt(low + 1.4, high, 5.2, 9, 0.42, 21 + k); ph = -2.0 * k; out.append(level_part([(glow, pale, FLASH), (flat, dark, INK)], "hold", s0_, lat, period=PR, phase=ph, window=(0, 0.5)))
        pa = np.random.default_rng(50 + k); zz = np.stack([np.append(pa.normal(size=13) * 0.75, 0), np.linspace(high, low + 1.4, 14), np.append(pa.normal(size=13) * 0.75, 0)], 1); out.append(level_part([(glow, struts(zz[:-1], zz[1:], 0.42), VIO), (glow, struts(zz[:-1] * [-1, 1, 1], zz[1:] * [-1, 1, 1], 0.22), "#c9b8ff" if not STORM else "#b8fff0")], "hold", s0_, lat, period=PR, phase=ph, window=(0.5, 2.0)))
        out.append(level_part((), "hold", s0_, lat, period=PR, phase=ph, window=(0, 2.0), shapes=[tk.capsule((0, low, 0), (0, 40, 0), 1.9)]))
        for w0, w1, r in ((PR - 2, PR - 1, 1.35), (PR - 1, PR, 2.0)):
            out.append(level_part([(glow, mf.icosphere(r, 1), (VIO, "#fff3b0")[r > 1.5])], "hold", s0_, lat, low, period=PR, phase=ph, window=(w0, w1)))
        b = side(s0_, lat, t.at(s0_)[1] + low)
        if rods_:
            g = float(ground(b[0], b[2])); add(iron, struts([(b[0], g - 1, b[2])], [b], 0.5, 6), "#c97a4a", refine=False); add(iron, mf.concat([moved(tk.ring_pipe(1.3, 0.2, 10, 3), b[0], g + h_, b[2], rx=90) for h_ in (2, 3.6, 5.2)]), BONE, refine=False); add(stone, moved(cbox(4, 2, 4), b[0], g, b[2]), "#8d80b8", refine=False)
        add(flat, moved(mf.icosphere(1.15, 1), *b), "#c97a4a", refine=False)
    t.hazard(name, s0_, out, sound="hz_lightning", reach=3, cue="hz_lightning", cue_beat=0.0)


SL = S("w2") + 86; rod_field("LIGHTNING RODS", SL, (-6.4, 0.0, 6.4) if not STORM else (-5.2, 1.9), -9.4, 74, True)

# SPARK GAP: two pairs of copper balls in a frame that stands on the ramp; the spark jumps up high, then down low
SG = S("helix") + 236; frame_ = []
for v_, ph in ((3.0, 0.0), (-4.0, 2.0)):
    z_ = np.random.default_rng(80 + int(ph)); X_ = np.linspace(-13, 13, 14); Q = [np.stack([X_, v_ + (h_ * np.sin(np.linspace(0, math.pi, 14)) ** 0.5) + np.where(np.arange(14) % 2, 0.8, -0.8) * z_.uniform(0.6, 1.4, 14) * np.r_[0, np.ones(12), 0], z_.normal(size=14) * 0.5], 1) for h_ in (-2.2, 0.0, 2.2)]; bars = lambda r_k, k=(0, 1, 2): struts(np.concatenate([Q[j][:-1] for j in k]), np.concatenate([Q[j][1:] for j in k]), r_k, 3)      # noqa: E731,B023
    frame_ += [t.part([(glow, bars(0.42), FLASH)], "hold", s=SG, period=4, phase=-ph, window=(0, 0.5)), t.part([(glow, bars(0.30), VIO), (glow, bars(0.14, (1,)), "#d8ccff")], "hold", s=SG, period=4, phase=-ph, window=(0.5, 2.0)), t.part((), "hold", s=SG, period=4, phase=-ph, window=(0, 2.0), shapes=[tk.box((0, v_, 0), (13, 3.2, 0.8))]), t.part([(glow, mf.concat([moved(mf.icosphere(1.9, 1), sx * 14.6, v_, 0) for sx in (-1, 1)]), "#fff3b0")], "hold", s=SG, period=4, phase=-ph, window=(3, 4))]
    for sx in (-1, 1):
        add(flat, moved(mf.icosphere(1.55, 1), *t.off(SG, sx * 14.6, v_)), "#c97a4a", refine=False); add(flat, mf.concat([t.put(moved(mf.cylinder(r_k, 0.5, 9), rz=90), SG, sx * x_k + 0.25, v_) for x_k, r_k in ((17.3, 1.5), (18.3, 1.8), (19.3, 1.5), (20.2, 1.1))]), "#c97a4a", refine=False)
for sx in (-1, 1):
    add(iron, struts([t.off(SG, sx * 16.6, -15.5), t.off(SG, sx * 16.6, 3.0), t.off(SG, sx * 16.6, -4.0), t.off(SG, sx * 3.6, -16.4), t.off(SG, sx * 16.6, -8)], [t.off(SG, sx * 16.6, 10.5), t.off(SG, sx * 15.4, 3.0), t.off(SG, sx * 15.4, -4.0), t.off(SG, sx * 16.6, -15.5), t.off(SG, sx * 6, -16.2)], [0.55, 0.8, 0.8, 0.5, 0.35], 5), BONE, refine=False)
add(iron, struts([t.off(SG, -16.6, 10.5)], [t.off(SG, 16.6, 10.5)], 0.5, 5), BONE, refine=False); t.hazard("SPARK GAP", SG, frame_, sound="hz_lightning", reach=2, cue="hz_lightning", cue_beat=0.0)

# THE EARS: two dishes on long arms swing through the way against each other
SD = S("dishes") + 98; arms = []
for k, (ah, ph) in enumerate(((-5.0, 0.0), (5.0, 2.0) if not STORM else (5.0, 1.0))):
    rows_ = [(m_, moved(q_, y=-17.0), c_) for m_, q_, c_ in dish_rows(5.6, "dish%d" % (1 + k), 1.15)] + [(iron, struts([(-0.8, 0, 0.8), (0.8, 0, 0.8), (-0.8, -5, 0.8)], [(-0.5, -12.2, 0.8), (0.5, -12.2, 0.8), (0.65, -9.5, 0.8)], [0.3, 0.3, 0.2]), BONE)]
    arms.append(level_part(rows_, "swing", SD + ah, 0, 16.5, a1=44, period=4, phase=ph, shapes=[tk.capsule((0, -17, 0.6), (0.01, -17, 0.6), 5.4), tk.capsule((0, 0, 0.6), (0, -12, 0.6), 0.6)]))
    q = [side(SD + ah, x, t.at(SD)[1] + 16.5) for x in (-19, 19)]; add(iron, struts([q[0]], [q[1]], 0.6, 5), RED, refine=False); add(iron, octa(q, 1.0), RED, refine=False)
    for p in q:
        g = float(ground(p[0], p[2])) - 1; add(iron, struts([(p[0], g, p[2] - 5), (p[0], g, p[2] + 5), p - [0, 15, 3]], [p, p, p - [0, 15, -3]], [0.55, 0.55, 0.3], 5), RED, refine=False)
t.hazard("THE EARS", SD, arms, sound="hz_dish", reach=11)

# THE EYES: a radar head with two painted eyes turns on a tower in the middle of the way, at the edge of the cliff
SE = S("edge") - 16; rows_ = []
for sg in (-1, 1):
    rows_ += [(m_, moved(q_, sg * 8.6, 0, -0.6), c_) for m_, q_, c_ in dish_rows(4.7, "dish1", 1.2)]
rows_ += [(iron, struts([(-8.6, 0, 1.0)], [(8.6, 0, 1.0)], 0.6, 5), BONE), (flat, moved(mf.cylinder(1.9, 2.6, 12), 0, 0, 1.6, rx=-90), RED), (glow, octa([(0, 0, -1.6)], 0.8), "#ff5a30")]
g = side(SE, 0, 0); g[1] = float(ground(g[0], g[2])) - 1; drop_ = t.at(SE)[1] - g[1]
t.hazard("THE EYES", SE, [level_part(rows_, "spin", SE, axis=(0, 0, 1), a1=22.5 if not STORM else 30.0, shapes=[tk.capsule((sg * 8.6, 0, -0.4), (sg * 8.6, 0, 0.6), 4.6) for sg in (-1, 1)] + [tk.capsule((-8, 0, 1), (8, 0, 1), 0.8), tk.capsule((0, 0, -1), (0, 0, 2), 1.8)]), level_part([(iron, struts([(-3.4, -drop_, 6), (3.4, -drop_, 6), (0, -drop_, 0.5), (-2.4, -drop_ * 0.6, 4.6)], [(0, -1, 2.4), (0, -1, 2.4), (0, -1, 2.4), (2.4, -drop_ * 0.6, 4.6)], [0.5, 0.5, 0.5, 0.25], 5), "#8d80b8")], "hold", SE, shapes=[tk.capsule((0, -drop_, 3.4), (0, -1, 2.4), 1.4)])], sound="hz_dish", reach=5)

# THE ANCHOR swings under the keel, where the short way runs
SH_ = S("bulge") + 0.42 * (S("bulge_end") - S("bulge")); AX = V(mid_b[0] - 53, KEEL + 3.0, WZ); anc = [cbox(0.9, 7.0, 0.9).move(0, -12.5, 0), cbox(4.6, 0.8, 0.8).move(0, -9.6, 0)] + [mf.beam((0, -16, 0), (sg * 3.6, -13.6, 0), 0.9) for sg in (-1, 1)] + [moved(mf.cone(1.0, 2.0, 4), sg * 3.9, -14.0, 0, rz=-sg * 25) for sg in (-1, 1)]
t.hazard("THE ANCHOR", SH_, t.part([(iron, mf.concat(anc), "#ff7a4a"), (iron, struts([(0, 0, 0)], [(0, -9, 0)], 0.3), "#8d80b8"), (iron, moved(tk.ring_pipe(1.0, 0.28, 12, 4), 0, -8.2, 0), "#ff7a4a")], "swing", pivot=AX, world=True, a1=48, period=8, shapes=[tk.capsule((0, -9, 0), (0, -16, 0), 1.0), tk.capsule((-3.8, -14, 0), (3.8, -14, 0), 1.2)]), sound="hz_reel", reach=4, solid=True)


# BLOWHOLES: the sea breathes in through the floor of the cave and shoots up, left and right in turn
def jet(h, r, seed):
    q = np.random.default_rng(seed); a = np.arange(9) * 2 * math.pi / 9; G = [np.stack([w * r * np.cos(a) * q.uniform(0.85, 1.15, 9), 0 * a + y * h + q.uniform(-0.6, 0.6, 9) * (y > 0), w * r * np.sin(a)], 1) for y, w in ((0, 1.25), (0.25, 0.85), (0.6, 0.9), (0.85, 1.25), (0.97, 0.9), (1.02, 0.1))]; m = grid_mesh(np.array(G), closed=True); k = m.P * [1, 0, 1]
    if (m.N * k).sum() < 0:
        m.flip()
    y = np.clip(m.P[:, 1] / h, 0, 1); a = np.arctan2(m.P[:, 2], m.P[:, 0]); m.C[:, :3] = np.float32(mix("#0c5a5c", "#58f0d8", np.clip(y ** 1.5 + 0.28 * np.sin(a * 4.5 + y * 7), 0, 1)) * (0.7 + 0.5 * y[:, None])); return m


SB = S("cave") + 98; jets = []
for k, sg in enumerate((-1, 1)):
    drops = np.random.default_rng(90 + k).normal(size=(12, 3)) * [2.0, 1.6, 1.2] + [0, 26, 0]
    jets.append(level_part([(glow, jet(25, 3.0, k)), (glow, octa(drops, 0.42), "#d8fff4")], "pump", SB, sg * 3.7, -40.5, period=4, phase=2 * k, d0=0, d1=22, shapes=[tk.capsule((0, 0, 0), (0, 23, 0), 3.1)]))
    p = side(SB, sg * 3.7, 0.9); add(pics, moved(mf.concat([pic("foam", 8, 2.2, 0, 0).rotate(90, a_, 0) for a_ in (0, 60, 120)]), *p), "#aef7e6", soft=True, bake=False, vis=260); t.lamp(side(SB, sg * 4, 2), PLANKTON, level=0.9, at=12, reach=34)
t.hazard("BLOWHOLES", SB, jets, sound="hz_waterfall", reach=4)

# THE BELL: the bell of the lost ship, hung from the roof of the cave
SBL = S("cave_end") - 20; prof = [(0.5, 5.4), (1.7, 5.2), (2.3, 4.2), (2.7, 2.4), (3.5, 0.8), (4.1, 0.0)]; bell_ = mf.lathe(prof, 14); g_ = bell_.P[bell_.I]; n_f = np.cross(g_[:, 1] - g_[:, 0], g_[:, 2] - g_[:, 0])
if (n_f * (g_.mean(1) * [1, 0, 1])).sum() < 0:
    bell_.flip()
inner_ = bell_.copy().flip(); inner_.scale(0.93, 0.98, 0.93)
t.hazard("THE BELL", SBL, level_part([(iron, moved(bell_, y=-17.6), "#ffb03a"), (flat, moved(inner_, y=-17.6), "#3a2412"), (flat, moved(mf.cylinder(3.65, 0.6, 14, False, 3.55), y=-16.7), RED), (iron, moved(mf.sphere(1.1, 8, 6), 0, -17.9, 0), RED), (iron, struts([(0, -12.4, 0), (-1.2, 0, 0), (1.2, 0, 0)], [(0, -4, 0), (0, -6, 0), (0, -6, 0)], [0.35, 0.3, 0.3], 5), "#8d80b8")], "swing", SBL, 0, 15.6, a1=46, period=4, phase=1.0, shapes=[tk.capsule((0, -16.6, 0), (0, -14, 0), 3.6), tk.capsule((0, 0, 0), (0, -12, 0), 0.5)]), sound="hz_wheel", reach=5); t.lamp(t.off(SBL, 0, 8, -16), AMBER, level=1.2, at=14, reach=40)


# the big waves: claws of ink and foam, like a woodblock print
def breaker(w, h, sg, seed):
    """A curling wave, painted, its claws toward sg. Foot at y = 0."""
    q = np.random.default_rng(seed); W = h * 640 / 860 * 1.04; drops = np.stack([q.uniform(-0.1, 0.8, 22) * w * sg, h * q.uniform(0.90, 1.14, 22), q.uniform(-2.4, 2.4, 22)], 1); return [(neon, pic("breaker", W, h * 1.04, sg * 0.05 * w, h * 0.5, flip=sg < 0, nx=2, ny=3), 1.25 if not STORM else tk.rgb("#b4f0e4") * 1.2), (glow, octa(drops, q.uniform(0.12, 0.34, 22)), "#e6e0ff" if not STORM else "#c8fff0")]


def big_wave(name, s, waves, sound="hz_waterfall", reach=4):
    rows_ = []
    for lat, ah, w, h, sg, ph, top in waves:                                 # top: how high over the line the crest comes
        y0 = SEA - t.at(s)[1]; rows_.append(level_part(breaker(w, h, sg, int(s) + int(ph)), "pump", s + ah, lat, y0 - h - 1.5, d0=0, d1=h + 1.5 + top - (h + y0), period=4, phase=ph, shapes=[tk.box((0, h * 0.46, 0.2), (w * 0.52, h * 0.44, 1.6))]))
    t.hazard(name, s, rows_, sound=sound, reach=reach)


big_wave("BREAKERS", S("cave_end") + 192, [(7.2, -2.5, 13.6, 30.0, -1, 0.0, 6.0), (-7.2, 2.5, 13.6, 30.0, 1, 2.0, 6.0)])
big_wave("OVER THE WALL", S("breakwater") + 106, [(-6.4, 0.0, 17.5, 34.0, 1, 1.0, 6.0)] + ([(6.8, 2.0, 16.0, 33.0, -1, 3.0, 6.0)] if STORM else []))

# THE SPEAKER: a crane on the wall swings its loudspeaker through the way
SP = S("breakwater") + 246; w = 6.2; box_ = [(tin, cbox(w, w * 1.15, w * 0.7).move(0, -19.5, 0), "#4a3f78"), (neon, mf.concat([pic("speaker", w * 0.9, w * 0.88, 0, -19.1).move(0, 0, -w * 0.35 - 0.12), pic("speaker", w * 0.9, w * 0.88, 0, -19.1, front=1).move(0, 0, w * 0.35 + 0.12)]), 1.7), (iron, struts([(-2, -15.9, 0), (2, -15.9, 0), (0, -12.5, 0)], [(0, -12.5, 0), (0, -12.5, 0), (0, 0, 0)], [0.16, 0.16, 0.2]), BONE), (flat, cbox(w + 0.3, 0.7, w * 0.7 + 0.3).move(0, -16.3, 0), RED)]
t.hazard("THE SPEAKER", SP, level_part(box_, "swing", SP, 0, 19.0, a1=42, period=4, phase=0.0, shapes=[tk.box((0, -19.5, 0), (w / 2, w * 0.57, w * 0.35)), tk.capsule((0, 0, 0), (0, -15, 0), 0.4)]), sound="hz_reel", reach=4)
a, b, c = side(SP, 14.5, 4.0), side(SP, 14.5, 46.0), side(SP, -4.0, 45.5); lattice(np.stack([a + (b - a) * u for u in np.linspace(0, 1, 7)]), [1.7] * 7, (YELLOW, YELLOW), leg=0.32, thin=0.18, vis=420); add(iron, struts([b + [0, 0, 1.2], b + [0, 0, -1.2], b + [0, 4.5, 0], b + [0, 4.5, 0], b], [c + [0, 0, 0.6], c + [0, 0, -0.6], c, b + (b - c) * 0.42, b + (b - c) * 0.42], [0.42, 0.42, 0.22, 0.22, 0.4], 4), YELLOW, refine=False); add(stone, moved(cbox(6.0, 3.2, 6.0), *(b + (b - c) * 0.42 - [0, 2.2, 0])), "#8d80b8", refine=False); add(stone, moved(mf.box(9, 10, 12), a[0] + 0.8, -3, a[2]), "#a69cc4"); add(glow, octa([b + [0, 5.2, 0], c + [0, 0.8, 0]], 0.7), "#ff4a30", refine=False); paint(pic("post2", 3.2, 4.4, 0, 0).move(a[0], 16, a[2] - 2.0), 0.9, vis=380)

if STORM:                                                                     # the masts are coming down, and the sky burns above the clouds too
    rod_field("SKY FIRE", S("moon") + 72, (-1.9, 5.2), -14.0, 60, False)
    Y = np.linspace(0, 31, 9); H = np.linspace(1.5, 0.7, 9); a = np.radians(45 + 90 * np.arange(4)); Q = np.stack([H[:, None] * 1.41 * np.cos(a), np.tile(Y[:, None], (1, 4)), H[:, None] * 1.41 * np.sin(a)], 2); mast_ = []
    for c in (0, 1):
        A, B = [], []
        for i in range(c, 8, 2):
            for q in range(4):
                A += [Q[i, q], Q[i, q], Q[i + 1, q]]; B += [Q[i + 1, q], Q[i + 1, (q + 1) % 4], Q[i + 1, (q + 1) % 4]]
        mast_.append((glow, struts(A, B, 0.26), (tk.rgb(RED) * 0.8, tk.rgb(BONE) * 0.6)[c]))
    mast_.append((glow, octa([(0, 32, 0)], 1.1), "#ff4a30"))
    for s in (S("moor") + 56, S("wreck") + 14):                              # one from the left, one from the right, in turn
        t.hazard("FALLING MASTS", s, [level_part(mast_, "strike", s + 2.6 * sg, sg * 14.0, -14.0, axis=(0, 0, 1), a0=9.0 * sg, a1=48.0 * sg, period=4, phase=1.0 - sg, shapes=[tk.capsule((0, 1, 0), (0, 31, 0), 1.6)]) for sg in (-1, 1)], sound="hz_crusher", reach=5, cue="hz_reel", cue_beat=0.0)
        for sg in (-1, 1):
            b = side(s + 2.6 * sg, sg * 14.0, t.at(s)[1] - 14.4); low_y = float(ground(b[0], b[2])) if inside(COAST, b[0], b[2]) else -3.0
            if low_y > 0:
                add(stone, moved(mf.box(5, b[1] - low_y + 1, 5), b[0], low_y - 1, b[2]), "#8d80b8", refine=False)
            else:
                crag(b[0], b[2], -4, b[1] - 0.6, 6.5, 3.2, 61 + sg)
    r_ = np.random.default_rng(404); P, I, A = [], [], []                     # rain: thin slanting streaks beside the way, none in the cave or the tunnel
    for k in range(1500):
        s = r_.uniform(0, L)
        if S("dive") - 160 < s < TB + 20 or SIN - 20 < s < SOUT + 20 or S("helix") + 420 < s < S("dive"):
            continue
        p = t.off(s, r_.choice([-1, 1]) * r_.uniform(3.5, 26), r_.uniform(-9, 16)); d = V(0.10, -1.0, 0.05) * r_.uniform(1.8, 3.8); w_ = flatframe(s)[2] * 0.045; b_ = len(P); P += [p - d, p - w_, p + d, p + w_]; A += [0, 0.42, 0, 0.42]; I += [(b_, b_ + 1, b_ + 2), (b_, b_ + 2, b_ + 3)]
    m = mf.Mesh(P, I, np.tile([0, 0, -1.0], (len(P), 1)), np.zeros((len(P), 2))); m.C[:, 3] = np.float32(A); add(haze, m, "#c8fff0", soft=True)

# =============================================================================================== toys
hx_, dv = S("helix"), S("dive")
t.gold(256, 11.5, 5.0); t.gold(hx_ + 34, 13.0, 3.0); t.gold(hx_ + 431, 14.0, 4.0); t.gold(S("moon") + (62 if not STORM else 46), 0.0, 13.0); t.gold(S("low") + 26, -12.0, 3.0); t.gold(S("bulge") + 62, 24.0, 0.5); t.gold(S("breakwater") + 152, 12.0, 4.0)
for s, x, y in ((155, 0, 0), (S("moor") + 58, 5, 0), (hx_ + 120, 4, 1), (hx_ + 602, 3, 0), (S("dishes") + 62, 0, 0), (S("bulge_end") + 138, -3, 0), (L - 96, 0, 0)):
    t.pedals(s, x, y)
t.warp(SP + 16, L - 24)
t.moment(120, "hz_gust", ""); t.moment(S("moon") - 74, "hz_gust", "BREAK THE CLOUDS"); t.moment(dv + 18, "hz_lightning", "INTO THE THUNDER"); t.moment(S("edge") + 4, "hz_gust", "OFF THE EDGE"); t.moment(SIN - 24, "hz_waterfall", "UNDER THE HEADLAND"); t.moment(SOUT - 6, "hz_gust", "")

# wind: long pale streaks show where it blows
def streaks(at_, push, n, size, seed):
    q = np.random.default_rng(seed); d = tk.unit(V(push)); u = tk.unit(np.cross([0, 1.0, 0], d)); v = np.cross(d, u); P, I, A = [], [], []
    for k in range(n):
        c = u * q.uniform(-1, 1) * size * 0.5 + v * q.uniform(-0.8, 0.8) * size * 0.45 + d * q.uniform(-0.6, 0.6) * size * 0.5; ln = q.uniform(5, 11); w_ = q.uniform(0.10, 0.2); b_ = len(P); P += [c - d * ln, c - v * w_, c + d * ln * 0.6, c + v * w_]; A += [0, 0.5, 0, 0.5]; I += [(b_, b_ + 1, b_ + 2), (b_, b_ + 2, b_ + 3)]
    m = mf.Mesh(P, I, np.tile(-d, (len(P), 1)), np.zeros((len(P), 2))); m.C[:, 3] = np.float32(A); return m


WINDS = [(330, V(8, 0, 3), 30, 0), (S("moon") + 52, V(-6, 0, -4), 34, 4), (L - 140, V(8.5, 0, 0), 30, 2)]
for k, (s, push, rad, ph) in enumerate(WINDS):
    c = t.off(s % L, 0)
    for turn in ((1,) if not STORM else (1, -1)):                            # the full storm turns round every four bars
        t.field("GUST", c, rad, push=push * (1.0 if not STORM else 1.2 * turn), sound="hz_gust", phase=ph if not STORM else (0 if turn > 0 else 16), period=8 if not STORM else 32, on=4 if not STORM else 14, meshes=[(haze, streaks(c, push * turn, 26, rad * 1.5, 500 + k), "#e6e0ff" if not STORM else "#c8fff0")])

# =============================================================================================== rings: a hoop aerial with lamps and insulators; gold ones with little bolts
a = np.arange(8) * math.pi / 4 + math.pi / 8; A_ = np.stack([15.9 * np.cos(a), 15.9 * np.sin(a), 0 * a], 1); O_ = A_ * (18.0 / 15.9)
t.ring_art([(flat, tk.ring_pipe(15.95, 0.62, 40, 5), tk.rgb(YELLOW) * 1.35), (flat, struts(A_, O_, 0.42, 4), INK), (flat, mf.concat([moved(mf.cylinder(0.75, 0.5, 8), *(p * k_), rx=90) for p in A_ for k_ in (1.045, 1.10)]), tk.rgb(BONE) * 1.3), (flat, tk.ring_pipe(18.1, 0.24, 40, 3), INK), (glow, octa(O_ * 1.03, 0.62), "#ff5a30"), (glow, tk.ring_pipe(15.25, 0.18, 40, 4), "#fff0a0")])
bz = mf.concat([plate([(1.9 * (x - 0.5), 2.7 * (0.5 - y)) for x, y in art.BOLT][::-1], 0.12 * d, front=d) for d in (-1, 1)])
t.gold_art([(flat, tk.ring_pipe(7.9, 0.55, 28, 6), tk.rgb("#d89a20") * 1.35), (glow, tk.ring_pipe(7.35, 0.17, 32, 4), "#ffd23a"), (glow, mf.concat([moved(bz, 9.7 * math.sin(q), 9.7 * math.cos(q), 0, rz=-math.degrees(q)) for q in np.arange(6) * math.pi / 3]), "#fff0a0")])

# =============================================================================================== soft floors in the open: only what lies straight below counts there
FLOORS = [(S("breakwater") - 30, L - 1, -14.4), (1, 334, -14.4), (344, S("helix") - 6, -15.4), (S("low") - 6, S("edge") + 8, -19.0)]
for a, b, y in FLOORS:
    t.wall(a, b, y0=y)
_walls = t._check_walls


def check_walls(Q, c, say):
    """Tubes are checked by the kit. An open floor has no sides: it may not lie below the ground right under the line, and that is all."""
    fl = np.zeros(len(Q), bool)
    for a, b, y in FLOORS:
        fl |= (Q >= a) & (Q <= b)
    _walls(Q[~fl], c[~fl], say); down = c[:, 17:20].min(1)                   # rays at 255, 270 and 285 degrees
    for i, s in enumerate(Q):
        if fl[i] and abs(s - SL) > 5:
            y = -t._wall_at(s)["y0"]
            if y - down[i] > 2.5:
                say("soft floor lies %.1f m below the ground at s %d" % (y - down[i], s))


t._check_walls = check_walls

# =============================================================================================== build and look
memo = os.path.join(tk.STAGE, t.slug, "look.json"); _bake = t._bake


def bake_without_clouds():
    """The lid of cloud keeps its own colors; the headland gets the low yellow light and the violet sky as if the lid let them through."""
    rows = t.items[:]; mine = {id(q) for q in CLOUDS}; t.items = [q for q in rows if id(q) not in mine]; _bake(); t.items += [q for q in rows if id(q) in mine]


t._bake = bake_without_clouds
MEDALS = dict(bronze=92.0, silver=82.5, gold=73.5, raceGold=243.0) if STORM else dict(bronze=91.5, silver=82.0, gold=73.5, raceGold=246.0)      # seconds, all runs of 22 Dec: gold = strong pilot's best lap - 1 %, silver 1.12 x gold, bronze 1.25 x gold (as on SOUNDHOLE); race: strong pilot + 2 %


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


if __name__ == "__main__":
    if "--count" in sys.argv or "--backs" in sys.argv:
        by = {}
        for it in t.items:
            by[LINE[id(it)]] = by.get(LINE[id(it)], 0) + it.mesh.nt
        print("  %d triangles;" % sum(by.values()), ", ".join("line %d: %d" % q for q in sorted(by.items(), key=lambda q: -q[1])[:30]))
        if "--backs" in sys.argv:
            backs()
        t.check(); sys.exit()
    if "--look" in sys.argv:
        q = json.load(open(memo)); t._still, t.gate_ids, t.gold_ids = q["still"], q["gate"], q["gold"]
        for p, c in zip(t._parts(), q["parts"]):
            p.chunks = c
    else:
        t.build(triangles=124000); json.dump(dict(still=t._still, gate=t.gate_ids, gold=t.gold_ids, parts=[p.chunks for p in t._parts()]), open(memo, "w")); medals()
    if "--shots" in sys.argv:
        from PIL import Image, ImageDraw
        W_ = [q.split("@") for q in sys.argv[sys.argv.index("--shots") + 1].split(",")]; H_ = Image.new("RGB", (1440, 480 * ((len(W_) + 1) // 2)))      # s, or s@beat, or s@beat@degrees to the right
        for k, q in enumerate(W_):
            s = float(q[0]); b = float(q[1]) if len(q) > 1 and q[1] else s / 46 * 2.5 - 0.5; e = t.off(s, 0, 0.9); d = t.at(s + 28) - e; y_ = math.radians(float(q[2])) if len(q) > 2 else 0.0; d = V(d[0] * math.cos(y_) + d[2] * math.sin(y_), d[1], d[2] * math.cos(y_) - d[0] * math.sin(y_)); im = t.shot("s%04d" % s, e, e + d, 76, b * 0.4 + 0.2, 720, 480); ImageDraw.Draw(im).text((5, 4), "s %d beat %.1f" % (s, b), fill=(255, 255, 0)); H_.paste(im, (k % 2 * 720, k // 2 * 480))
        H_.save(os.path.join(t.shots, "pick.png")); print("  picked:", os.path.join(t.shots, "pick.png"))
    if "--fly" in sys.argv:
        t.fly(28, W=720, H=480)
    if "--over" in sys.argv:
        t.overview(1000, 700)
    if "--look" not in sys.argv:
        ok = t.check()
        if "--install" in sys.argv:
            t.install() if ok else print("  NOT INSTALLED")
