"""build_floor10_garage - the one big place floor 10 lies in, seen from every open room of it. It is modeled once, at the scale of the players
(1 m of the room outside is 56 m here), and drawn for each room from where that room stands: near things keep their true size and place, far things
are pulled in along the line of sight, so directions stay true and the game's camera reaches everything. All of it shines by itself: its light is
painted into the corners (warm bulb, blue window, violet shadow).
G coordinates: origin in the middle of the floor, x east, y up, z north, 252 m to each wall, ceiling at 190."""
import math

import numpy as np

import build_floor10_home as hm
import pitkit as pk
from pitkit import mf, rgb, unit

H, TOP, S = 252.0, 190.0, 56.0
BULB, WIN = np.array([36.0, 128.0, 48.0]), np.array([246.0, 92.0, -36.0])     # where the light comes from
AMP = (-20.0, 8.0, 226.0)                                                    # middle of the amplifier's foot; 72 x 34 x 52
DESK = 42.0                                                                  # height of amplifier's top and of the table at the wall
TABLE = (62.0, 206.0)                                                        # middle of the table's top
KIT = (-87.0, 220.0)                                                        # middle of the drum riser
SHELF = 62.0                                                                 # height of the long shelf on the west wall
UP = np.array([0, 1.0, 0])


def grid(o, u, v, step=36.0, uv=1.0, at=(0, 0)):
    """A flat face from corner o along u and v, cut small enough to be bent and shaded; it looks along u x v."""
    o, u, v = (np.asarray(q, float) for q in (o, u, v)); a, b = np.linalg.norm(u), np.linalg.norm(v); nu, nv = max(1, int(math.ceil(a / step))), max(1, int(math.ceil(b / step))); s, t = (q.ravel() for q in np.meshgrid(np.linspace(0, 1, nu + 1), np.linspace(0, 1, nv + 1), indexing="ij"))
    P = o + s[:, None] * u + t[:, None] * v; I = np.array([q for i in range(nu) for j in range(nv) for c in [i * (nv + 1) + j] for q in ((c, c + nv + 1, c + nv + 2), (c, c + nv + 2, c + 1))]); n = unit(np.cross(u, v))
    f = np.cross(P[I[0, 1]] - P[I[0, 0]], P[I[0, 2]] - P[I[0, 0]]); I = I if f @ n > 0 else I[:, ::-1]; return mf.Mesh(P, I, np.tile(n, (len(P), 1)), np.stack([s * a * uv + at[0], t * b * uv + at[1]], 1))


def box(c, s, step=60.0, skip="", uv=1.0, yaw=0.0):
    """A box standing on c (middle of its foot), sides w, h, d; skip: letters of sides left out (n s e w t b)."""
    x, y, z = c; w, h, d = s; X, Y, Z = np.array([w, 0, 0.0]), np.array([0, h, 0.0]), np.array([0, 0, d * 1.0]); a = np.array([-w / 2, 0, -d / 2]); F = {"s": (a, X, Y, -1), "n": (a + Z, X, Y, 1), "w": (a, Z, Y, -1), "e": (a + X, Z, Y, 1), "t": (a + Y, X, Z, 1), "b": (a, X, Z, -1)}; out = []
    for q, (o, u, v, _) in F.items():
        if q in skip:
            continue
        n = {"s": (0, 0, -1), "n": (0, 0, 1), "w": (-1, 0, 0), "e": (1, 0, 0), "t": UP, "b": -UP}[q]; m = grid(o, u, v, step, uv)
        if np.cross(u, v) @ np.asarray(n, float) < 0:
            m = grid(o + u, -u, v, step, uv)
        out.append(m)
    m = mf.concat(out); return m.rotate(y=yaw).move(x, y, z) if yaw else m.move(x, y, z)


def turned(profile, seg, p, tilt=(0, 0), yaw=0.0):
    """A turned shape (radius, height rows) at p."""
    m = mf.lathe(profile, seg); m = m.rotate(x=tilt[0], z=tilt[1]) if any(tilt) else m; m = m.rotate(y=yaw) if yaw else m; return m.move(*p)


def pipe(pts, r, n=5):
    return mf.tube(mf.catmull_rom(np.asarray(pts, float), 5), r, n)


# =============================================================================================== what stands there: (name, material, mesh, color, shine)
FRAMES = None


class Far(hm.Pen):
    """Writes down what build_floor10_home draws, 56 times as big."""
    fine = 0.6

    def __init__(self):
        super().__init__(); self.T, self.name = [], ""

    def add(self, mat, m, color, shine=0.0):
        m = m.copy(); m.P = np.float32(m.P * S); self.T.append((self.name + ('+' if self.lift else ''), mat, bend(m), color, shine))

    def ink(self, m, color, style):
        self.add("fskin", FRAMES.skinned(m, style), np.minimum(rgb(color) * 1.12, 1.0))

    def shine(self, m, color, e):
        self.add("far", m, color, e)

    def card(self, cell, c, n, w, h, up, spin, tint):
        n = unit(n); u = np.asarray(up, float); u = unit(u - n * float(u @ n)); r = np.cross(u, n); a = math.radians(spin); r, u = r * math.cos(a) + u * math.sin(a), u * math.cos(a) - r * math.sin(a); g = grid(np.asarray(c, float) - r * w / 2 - u * h / 2, r * w, u * h, 0.5); q = np.concatenate([[0], np.cumsum([1])]); del q
        s = np.stack([(g.P - g.P[0]) @ r / w, (g.P - g.P[0]) @ u / h], 1); u0, v0, u1, v1 = CELLS[cell]; g.UV = np.float32(s * [u1 - u0, v1 - v0] + [u0, v0]); f = np.cross(g.P[g.I[0, 1]] - g.P[g.I[0, 0]], g.P[g.I[0, 2]] - g.P[g.I[0, 0]]); g.I = g.I if f @ n > 0 else g.I[:, ::-1].copy(); g.N[:] = np.float32(n); self.add(SHEET[cell], g, "#ffffff", 0.30)

    def B(self, mat, m, color, uv=1.0):
        m = m.transform(self.M); m.UV = np.float32(m.P[:, [0, 2]] * S); self.add(mat, m, color)


CELLS, SHEET = {}, {}


def bend(m, most=115.0):
    """Cut the long edges, so that far things can be drawn nearer without breaking. All faces cut an edge at the same place."""
    P, N, UV, C, I = (np.asarray(q, float) for q in (m.P, m.N, m.UV, m.C, m.I)); I = I.astype(int)
    for _ in range(5):
        e = np.sort(np.concatenate([I[:, [0, 1]], I[:, [1, 2]], I[:, [2, 0]]]), 1); L = np.linalg.norm(P[e[:, 0]] - P[e[:, 1]], axis=1); u, inv = np.unique(e, axis=0, return_inverse=True); inv = inv.reshape(-1); lng = np.zeros(len(u), bool); lng[inv] = L > most
        if not lng.any():
            break
        ids = np.full(len(u), -1); ids[lng] = len(P) + np.arange(lng.sum()); a, b = u[lng, 0], u[lng, 1]; P, N, UV, C = (np.concatenate([q, (q[a] + q[b]) / 2]) for q in (P, N, UV, C)); n = len(I); E = ids[inv].reshape(3, n).T; J = []
        for (x, y, z), (p, q, r) in zip(I, E):
            k = (p >= 0) * 1 + (q >= 0) * 2 + (r >= 0) * 4; J += {0: lambda: [(x, y, z)], 1: lambda: [(x, p, z), (p, y, z)], 2: lambda: [(x, y, q), (x, q, z)], 4: lambda: [(x, y, r), (r, y, z)], 3: lambda: [(x, p, z), (p, y, q), (p, q, z)], 6: lambda: [(x, y, q), (x, q, r), (r, q, z)], 5: lambda: [(x, p, r), (p, y, z), (p, z, r)], 7: lambda: [(x, p, r), (p, y, q), (r, q, z), (p, q, r)]}[k]()
        I = np.array(J)
    r = mf.Mesh(P, I, N, UV); r.C[:] = np.float32(C); return r


def things():
    """Everything, once: the walls by hand, the rest from build_floor10_home. Names: a room leaves out what it stands on or builds itself."""
    F = Far(); W = []; add = lambda name, mat, mesh, color, shine=0.0: W.append((name, mat, mesh, color, shine))                                           # noqa: E731
    add("north", "fwall", grid((H, 0, H), (-2 * H, 0, 0), (0, TOP, 0)), "#f0985c"); add("west", "fwall", grid((-H, 0, H), (0, 0, -2 * H), (0, TOP, 0)), "#34b8ae")
    for a, b, c, d in ((-H, -112, 0, TOP), (40, H, 0, TOP), (-112, 40, 0, 52), (-112, 40, 138, TOP)):
        add("east", "fwall", grid((H, c, a), (0, 0, b - a), (0, d - c, 0), at=(a, c)), "#8260cc")
    add("top", "fboards", grid((-H, TOP, -H), (2 * H, 0, 0), (0, 0, 2 * H), 63.0), "#74509a")
    [add("south", "fwall", grid((a, 0, -H), (b - a, 0, 0), (0, TOP, 0)), "#6450bc") for a, b in ((-H, -190), (190, H))]; add("south", "fwall", grid((-190, 150, -H), (380, 0, 0), (0, TOP - 150, 0)), "#6450bc")
    add("window", "fwin", grid((H + 4, 52, -112), (0, 0, 152), (0, 86, 0), 38.0), "#ffffff", 1.0)

    def name(n):
        F.name, F.fine = n, 0.4 if n in ("trophies", "pedals", "bike", "cables", "keys", "mike") else 0.6; return True      # small from everywhere: fewer corners
    hm.room(F, name); return W + F.T


def shade(P, N, color, shine, own=None):
    """Painted light: the bulb, the window, the violet dark. shine: how much a thing glows by itself (1 = its own color, no light needed)."""
    c = rgb(color) if color is not None else own; v = BULB - P; d = np.linalg.norm(v, axis=1); k = np.clip((N * v).sum(1) / d * 0.75 + 0.25, 0, 1) / (1 + (d / 190.0) ** 2); w = WIN - P; e = np.linalg.norm(w, axis=1); q = np.clip((N * w).sum(1) / e * 0.8 + 0.2, 0, 1) / (1 + (e / 170.0) ** 2)
    E = np.array([0.30, 0.22, 0.46]) + k[:, None] * np.array([1.75, 1.12, 0.62]) + q[:, None] * np.array([0.22, 0.42, 0.95]); E = E * (1.0 - 0.35 * np.clip(-N[:, 1:2], 0, 1)) * (1.0 - 0.38 * np.exp(-np.maximum(P[:, 1:2], 0) / 7.0) * (1 - np.clip(N[:, 1:2], 0, 1))); s = min(1.0, shine); return np.clip(c * (E * (1 - s) + s) * (1 + 0.35 * max(0.0, shine - 1)), 0, 1.6)


CACHE = []


def without(m, lo, hi):
    """The mesh without what lies inside a box: triangles at its border are cut."""
    T = m.P[m.I].astype(float); near = ((T.max(1) > lo) & (T.min(1) < hi)).all(1)
    if not near.any():
        return m
    A = np.concatenate([np.asarray(q, float) for q in (m.P, m.N, m.UV, m.C)], 1); V, I = [A], [m.I[~near].astype(int)]; n = len(A)
    for t in m.I[near]:
        p = A[t]
        for ax, v, s in [(a, lo[a], -1) for a in range(3)] + [(a, hi[a], 1) for a in range(3)]:      # the part beyond each side stays, the rest goes on to the next side
            d = (p[:, ax] - v) * s; out, rest = [], []
            for i in range(len(p)):
                a, b, da, db = p[i], p[(i + 1) % len(p)], d[i], d[(i + 1) % len(p)]; (out if da > 0 else rest).append(a)
                if (da > 0) != (db > 0):
                    c = a + (b - a) * da / (da - db); out.append(c); rest.append(c)
            if len(out) > 2:
                V.append(np.array(out)); I.append(np.array([(n, n + i, n + i + 1) for i in range(1, len(out) - 1)])); n += len(out)
            if len(rest) < 3:
                break
            p = np.array(rest)
    V = np.concatenate(V); r = mf.Mesh(V[:, :3], np.concatenate(I), V[:, 3:6], V[:, 6:8]); r.C[:] = np.float32(V[:, 8:]); return r


def facing(m, lo, hi):
    """The mesh without the triangles that turn their back to every point of the box lo..hi: no eye in there can see them."""
    P, I = np.asarray(m.P, float), np.asarray(m.I, int); a, b, c = P[I[:, 0]], P[I[:, 1]], P[I[:, 2]]; n = np.cross(b - a, c - a); d = np.maximum(n * lo, n * hi).sum(1) - (n * a).sum(1); own = (n * np.asarray(m.N, float)[I].sum(1)).sum(1) >= 0
    keep = (d > 0) | ~own                                                    # a triangle whose normal says otherwise stays
    if keep.all():
        return m
    u, inv = np.unique(I[keep], return_inverse=True); q = mf.Mesh(m.P[u], inv.reshape(-1, 3), m.N[u], m.UV[u]); q.C[:] = np.float32(np.asarray(m.C)[u]); return q


class View(object):
    """The place seen from one room. at: where in G the middle of the room's floor level lies; to: that point in the world; r0: true size within; far: nothing is farther away."""
    def __init__(self, at, to, r0, far=165.0):
        self.C, self.W, self.r0, self.R = np.asarray(at, float), np.asarray(to, float), float(r0), float(far)

    eyes = None     # (low, high) in the world: where the eyes of the players can be; what turns its back to all of it is left out
    cut = None      # (low, high) in the world: the place of the next room, which must stay empty

    def warp(self, P):
        d = np.asarray(P, float) - self.C; r = np.linalg.norm(d, axis=1); s = self.R - self.r0; f = np.where(r > self.r0, self.r0 + s * (1 - np.exp(-(r - self.r0) / s)), r); return self.W + d * (f / np.maximum(r, 1e-6))[:, None]

    def put(self, k, mat, mesh, color, shine=0.0, dim=1.0, lift=0.0):
        m = mesh.copy(); P, N = np.asarray(m.P, float), np.asarray(m.N, float); N = N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9); m.C[:, :3] = np.float32(shade(P, N, color, shine, np.asarray(m.C[:, :3], float)) * dim); Q = self.warp(P); m.P = np.float32(self.W + (Q - self.W) * (1 - lift) if lift else Q); m.tags = None; m = m if self.eyes is None else facing(m, *self.eyes); len(m.I) and k.B(mat, m if self.cut is None else without(m, *self.cut))

    def lamp(self):
        return self.warp(BULB[None])[0]


def apron(k, view, out, hole, y, mat, color, dim=1.0, uv=1.0):
    """A flat ground round a room's own floor: rectangle `out` without the rectangle `hole` (x0, z0, x1, z1 in G), finer near the middle."""
    cx, cz = (view.C[0], view.C[2]) if not hole else ((hole[0] + hole[2]) / 2, (hole[1] + hole[3]) / 2); S_ = [s * q for s in (-1, 1) for q in (0, 22, 46, 75, 112, 160, 220, 290, 370, 470)]; X, Z = ([v for v in sorted({round(c + q, 3) for q in S_}) if a + 1 < v < b - 1] for c, a, b in ((cx, out[0], out[2]), (cz, out[1], out[3])))
    p, I = pk.tessellate([(out[0], out[1]), (out[2], out[1]), (out[2], out[3]), (out[0], out[3])], [[(hole[0], hole[1]), (hole[2], hole[1]), (hole[2], hole[3]), (hole[0], hole[3])][::-1]] if hole else [], [(1.0, 0.0, v) for v in X] + [(0.0, 1.0, v) for v in Z]); P = np.stack([p[:, 0], np.full(len(p), float(y)), p[:, 1]], 1); view.put(k, mat, mf.Mesh(P, I[:, ::-1], np.tile(UP, (len(P), 1)), p * uv), color, 0.0, dim)


def draw(k, view, skip=(), hole=None, floor=True, dim=1.0, only=None, boost=None, sink=None):
    """All of it into the part that is current (k.far first). hole: (x0, z0, x1, z1) in G: where the room itself has a floor."""
    if not CACHE:
        globals()["FRAMES"] = k.frames; CELLS.update(k.cells_); SHEET.update(k.sheet_of); CACHE.extend(things())
    for name, mat, mesh, color, shine in CACHE:
        up = name.endswith("+"); name = name.rstrip("+")
        if name in skip or (only and name not in only):
            continue
        if sink and name in sink:
            mesh = mesh.copy(); mesh.P = mesh.P - np.float32([0, sink[name], 0])
        view.put(k, mat, mesh, color, max(shine, (boost or {}).get(name, 0.0)), dim, 0.03 if up or mat in ("screen", "cut") and name == "walls" else 0.006 if mat in ("screen", "cut") else 0.02 if name in ("walls", "shelf", "south", "window", "switch") and mat != "fwin" else 0.0)
    if floor:
        apron(k, view, (-H, -H, H, H), hole, 0.0, "fboards", "#c87a44", dim)
    if not only or "bulb" in only:
        q = view.lamp(); k.halo(q, 16, "#ffd890", 0.55, unit(view.W - q)); k.halo(q, 48, "#ff9a4a", 0.20, unit(view.W - q))
