"""Shape helpers, props and the cast of the KNIGHT SHIFT track. A prop is a list of (material key, mesh, tint) round its own origin; it looks toward -z (at the pilot) and stands on y = 0
unless it says otherwise. The cast: trolls, dragons, knights, elves, dwarves of level 7 (foe.bytes: skinned meshes with clips), posed, made of fewer triangles, painted from one sheet."""
import hashlib
import heapq
import inspect
import json
import math
import os
import struct

import numpy as np

import trackkit as tk
from trackkit import V, mf, moved
from mapforge import prims

import knight_shift_art as art
from knight_shift_art import BONE, EMBER, GOLD, INK, LILAC, MOSS, NIGHT, PINK, RED, SLATE, STONE, TEAL, WINE  # noqa: F401
import star_jar_kit as base
from star_jar_kit import carve, cbox, facing, grid_mesh, octa, on, path_bar, pipe_along, plate, ring_skin, sag, shell, struts  # noqa: F401
import ceasefire_kit as cf
from ceasefire_kit import both, egg, painted, place, turned  # noqa: F401

base.art = art; cf.art = art                                                # pic, two, upright now cut from this track's sheet
pic, two, upright, bent, on_ball = base.pic, base.two, base.upright, cf.bent, cf.on_ball
TAU = 2 * math.pi
CACHE = os.path.join(tk.STAGE, "knight-shift", "cast")


# =============================================================================================== the cast
def _globals(R, T, S, parent):
    """Bone matrices of the world from local turns (x, y, z, w), places and sizes: frames x bones."""
    x, y, z, w = np.moveaxis(np.asarray(R, float), -1, 0); M = np.zeros(R.shape[:2] + (4, 4)); M[..., 3, 3] = 1
    M[..., 0, 0], M[..., 0, 1], M[..., 0, 2] = 1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w); M[..., 1, 0], M[..., 1, 1], M[..., 1, 2] = 2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w); M[..., 2, 0], M[..., 2, 1], M[..., 2, 2] = 2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)
    M[..., :3, :3] *= np.asarray(S, float)[..., None, :]; M[..., :3, 3] = T
    for k, p in enumerate(parent):
        if p >= 0:
            M[:, k] = M[:, p] @ M[:, k]
    return M


class Actor(object):
    """One person or beast of the level."""
    ALL = {}

    def __init__(self, name):
        d = art.PIT + ("Props/" if os.path.isdir(art.PIT + "Props/" + name) else "Foes/") + name; self.path = os.path.join(d, "foe.bytes"); b = open(self.path, "rb").read(); self.name = name; self.sum = hashlib.sha1(b).hexdigest()[:8]
        _, _, nv, ni, nb, nc, _ = struct.unpack_from("<7I", b, 0); o = 28; dt = np.dtype([("p", "<f4", 3), ("n", "<f4", 3), ("t", "<f4", 2), ("c", "u1", 4), ("b", "u1", 4), ("w", "u1", 4)]); v = np.frombuffer(b, dt, nv, o); o += 44 * nv
        self.P, self.N, self.UV, self.B, self.W = v["p"].astype(float), v["n"].astype(float), v["t"].astype(float), v["b"].astype(int), v["w"] / 255.0; self.F = np.frombuffer(b, "<u4", ni, o).reshape(-1, 3).astype(np.int64); o += 4 * ni; self.bones, self.parent, lp, lr = [], [], [], []
        for _ in range(nb):
            self.bones.append(b[o:o + 24].rstrip(b"\0").decode()); q = struct.unpack_from("<i7f", b, o + 24); self.parent.append(q[0]); lp.append(q[1:4]); lr.append(q[4:]); o += 56
        self.bind = _globals(np.array(lr)[None], np.array(lp)[None], np.ones((1, nb, 3)), self.parent)[0]; self.inv = np.linalg.inv(self.bind); self.clips = {}
        for _ in range(nc):
            n = b[o:o + 24].rstrip(b"\0").decode(); T, _, f, e = struct.unpack_from("<fIII", b, o + 24); o += 40; a = np.frombuffer(b, "<f4", f * nb * 10, o).reshape(f, nb, 10); o += 40 * f * nb + 24 * e; self.clips[n] = (T, a)
        self.main = self.B[np.arange(nv), self.W.argmax(1)]

    @classmethod
    def get(cls, name):
        if name not in cls.ALL:
            cls.ALL[name] = cls(name)
        return cls.ALL[name]

    def under(self, *names):
        """Numbers of these bones and everything that hangs on them."""
        k = [i for i, b in enumerate(self.bones) if b in names]; out = set(k)
        for i, p in enumerate(self.parent):
            if p in out:
                out.add(i)
        return out

    def matrices(self, clip, u=0.0, turn=None):
        """Bones at u (0..1) of a clip. turn: {bone: (rx, ry, rz)} bends more, in the axes of the model, round the bone's own joint."""
        T, a = self.clips[clip]; x = u * (len(a) - 1); i = int(x); j = min(i + 1, len(a) - 1); k = x - i; q0, q1 = a[i:i + 1].astype(float), a[j:j + 1].astype(float); sg = np.where((q0[..., :4] * q1[..., :4]).sum(-1, keepdims=True) < 0, -1.0, 1.0); q = q0 * (1 - k) + q1 * np.concatenate([np.tile(sg, 4), np.ones(sg.shape[:2] + (6,))], -1) * k; q[..., :4] /= np.linalg.norm(q[..., :4], axis=-1, keepdims=True)
        M = _globals(q[..., :4], q[..., 4:7], q[..., 7:], self.parent)[0]
        for b, r in (turn or {}).items():
            i = self.bones.index(b); c = M[i, :3, 3].copy(); X = np.eye(4); X[:3, :3] = tk.rot_euler(*r)[:3, :3]; X[:3, 3] = c - X[:3, :3] @ c
            for k in self.under(b):
                M[k] = X @ M[k]
        return M

    def joint(self, bone, clip, u=0.0, turn=None):
        return self.matrices(clip, u, turn)[self.bones.index(bone), :3, 3]

    def posed(self, verts, clip, u=0.0, turn=None):
        X = self.matrices(clip, u, turn) @ self.inv; P1 = np.c_[self.P[verts], np.ones(len(verts))]; N1 = self.N[verts]; P = np.zeros((len(verts), 3)); N = P.copy()
        for k in range(4):
            A = X[self.B[verts, k]]; w = self.W[verts, k:k + 1]; P += np.einsum("nij,nj->ni", A[:, :3], P1) * w; N += np.einsum("nij,nj->ni", A[:, :3, :3], N1) * w
        return P, tk.unit(N)


def _slim(P, F, W, target, care):
    """Fewer triangles by letting corners slide onto their neighbors (quadric error); seams of the skin stay closed because a corner only moves along its own seam. care: how dear a corner is."""
    key = np.round(P * 5000).astype(np.int64); _, pid = np.unique(key, axis=0, return_inverse=True); pid = pid.reshape(-1); n = pid.max() + 1; pos = np.zeros((n, 3)); pos[pid] = P; dear = np.zeros(n); np.maximum.at(dear, pid, care); wt = np.zeros((n, W.shape[1])); wt[pid] = W
    F = [list(map(int, f)) for f in F if len({pid[f[0]], pid[f[1]], pid[f[2]]}) == 3]; G = [[int(pid[c]) for c in f] for f in F]; alive = [True] * len(F); at = [set() for _ in range(n)]; Q = [[0.0] * 10 for _ in range(n)]; pos_ = pos.tolist()

    def normal(a, b, c):
        ux, uy, uz = b[0] - a[0], b[1] - a[1], b[2] - a[2]; vx, vy, vz = c[0] - a[0], c[1] - a[1], c[2] - a[2]; return uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx
    edges = {}
    for i, g in enumerate(G):
        a, b, c = (pos_[k] for k in g); x, y, z = normal(a, b, c); L = math.sqrt(x * x + y * y + z * z) + 1e-15; x, y, z = x / L, y / L, z / L; d = -(x * a[0] + y * a[1] + z * a[2]); w = L * 0.5; q = [x * x * w, x * y * w, x * z * w, x * d * w, y * y * w, y * z * w, y * d * w, z * z * w, z * d * w, d * d * w]
        for k in range(3):
            at[g[k]].add(i); r = Q[g[k]]
            for j in range(10):
                r[j] += q[j]
            e = (min(g[k], g[(k + 1) % 3]), max(g[k], g[(k + 1) % 3])); edges[e] = edges.get(e, 0) + 1
    rim = [False] * n
    for (a, b), c in edges.items():
        if c != 2:
            rim[a] = rim[b] = True
    count = len(F); stamp = [0] * n; heap = []; dear = dear.tolist(); wl = wt

    def cost(a, b):
        p = pos_[b]; x, y, z = p; q = Q[a]; e = q[0] * x * x + 2 * q[1] * x * y + 2 * q[2] * x * z + 2 * q[3] * x + q[4] * y * y + 2 * q[5] * y * z + 2 * q[6] * y + q[7] * z * z + 2 * q[8] * z + q[9]; o = pos_[a]; l2 = (o[0] - x) ** 2 + (o[1] - y) ** 2 + (o[2] - z) ** 2
        return (max(e, 0.0) + l2 * l2 * 0.004 + l2 * 0.10 * float(np.abs(wl[a] - wl[b]).sum()) * l2 ** 0.5) * dear[a]

    def push(a):
        nb = {k for i in at[a] for k in G[i]} - {a}
        for b in nb:
            if rim[a] and not (rim[b] and edges.get((min(a, b), max(a, b)), 1) != 2):
                continue
            heapq.heappush(heap, (cost(a, b), a, b, stamp[a], stamp[b]))
    for a in range(n):
        push(a)
    while count > target and heap:
        _, a, b, sa, sb = heapq.heappop(heap)
        if stamp[a] != sa or stamp[b] != sb or not at[a] or not at[b]:
            continue
        both_ = at[a] & at[b]
        if not both_:
            continue
        to = {}; ok = True                                                   # which corner of b each corner of a becomes
        for i in both_:
            wa, wb = F[i][G[i].index(a)], F[i][G[i].index(b)]
            if to.get(wa, wb) != wb:
                ok = False
            to[wa] = wb
        rest = at[a] - both_
        if not ok or any(F[i][G[i].index(a)] not in to for i in rest):
            continue
        na = {k for i in at[a] for k in G[i]}; nb = {k for i in at[b] for k in G[i]}
        if len((na & nb) - {a, b}) > len(both_):
            continue
        pb = pos_[b]
        for i in rest:
            p = [pos_[k] for k in G[i]]; o = normal(*p); q = [pb if G[i][k] == a else p[k] for k in range(3)]; m = normal(*q); lo, lm = math.sqrt(o[0] ** 2 + o[1] ** 2 + o[2] ** 2), math.sqrt(m[0] ** 2 + m[1] ** 2 + m[2] ** 2)
            if lm < 1e-12 or o[0] * m[0] + o[1] * m[1] + o[2] * m[2] < 0.25 * lo * lm:
                ok = False; break
        if not ok:
            continue
        for i in both_:
            alive[i] = False; count -= 1
            for k in G[i]:
                at[k].discard(i)
        for i in rest:
            k = G[i].index(a); F[i][k] = to[F[i][k]]; G[i][k] = b; at[b].add(i)
        at[a] = set()
        for j in range(10):
            Q[b][j] += Q[a][j]
        dear[b] = max(dear[a], dear[b]); stamp[b] += 1; stamp[a] += 1; push(b)
        for k in {k for i in at[b] for k in G[i]} - {b}:
            push(k)
    return np.array([f for f, z in zip(F, alive) if z], np.int64)


def slim(name, tris, only=None, without=(), care=None, clip=None, u=0.0):
    """The corners and triangles of an actor, or of the part of him that hangs on the bones `only`, at most `tris`. care: {bone: how dear}. Kept on disk."""
    A = Actor.get(name); keep = np.ones(len(A.bones), bool) if only is None else np.isin(np.arange(len(A.bones)), sorted(A.under(*only))); keep[sorted(A.under(*without))] = False
    k = hashlib.sha1(json.dumps([A.sum, tris, only, list(without), care, clip, u, hashlib.sha1(inspect.getsource(_slim).encode()).hexdigest()], sort_keys=True).encode()).hexdigest()[:14]; f = os.path.join(CACHE, "%s-%s.npy" % (name, k))
    if not os.path.exists(f):
        os.makedirs(CACHE, exist_ok=True); m = A.main[A.F]; own = keep[m].sum(1) >= 2; F = A.F[own]; dear = np.ones(len(A.bones))
        for b, w in (care or {}).items():
            dear[sorted(A.under(b))] = w
        P = A.P if clip is None else A.posed(np.arange(len(A.P)), clip, u)[0]; W = np.zeros((len(A.P), len(A.bones)))
        for j in range(4):
            np.add.at(W, (np.arange(len(A.P)), A.B[:, j]), A.W[:, j])
        used, inv = np.unique(F, return_inverse=True); G = _slim(P[used], inv.reshape(-1, 3), W[used], tris, dear[A.main[used]]) if len(F) > tris else inv.reshape(-1, 3); np.save(f, used[G]); print("  slim %s %s: %d -> %d" % (name, only or "", len(F), len(G)))
    return np.load(f)


def actor(name, tris, clip, u=0.0, k=1.0, only=None, without=(), care=None, turn=None, about=None, lit=None, hull=0.0, flip=True, base_clip=None, base_u=0.0):
    """Prop rows of an actor in a pose, k times as large. flip: they look toward +z in the level, here toward -z. about: a point of the model that becomes the origin.
    lit: (sky color, light color, light direction, how deep the shade is); hull: thickness of an ink outline in metres."""
    A = Actor.get(name); F = slim(name, tris, only, without, care, base_clip, base_u); used, inv = np.unique(F, return_inverse=True); P, N = A.posed(used, clip, u, turn); P = P - (0 if about is None else np.asarray(about, float)); u0, v0, sc = art.uv_box(name); m = mf.Mesh(P * k, inv.reshape(-1, 3), N, np.asarray(A.UV[used]) * sc + [u0, v0]); g = m.P[m.I]; c = np.cross(g[:, 1] - g[:, 0], g[:, 2] - g[:, 0])
    if (c * m.N[m.I].mean(1)).sum() < 0:
        m.I = m.I[:, ::-1].copy()
    if flip:
        m = moved(m, ry=180)
    key_, at_ = np.unique(np.round(m.P * 200 / k), axis=0, return_inverse=True); n_ = np.zeros((len(key_), 3)); np.add.at(n_, at_.reshape(-1), np.asarray(m.N, float)); m.N[:] = tk.unit(n_)[at_.reshape(-1)]                # one normal a place: softer light, fewer vertices
    key = "cast" if name in art.CAST else "guest"; rows = [(key, light(m, lit), None)]
    if hull > 0:
        h = m.copy(); h.P = np.float32(h.P + h.N * hull); h.flip(); h.C[:, :3] = 0.10 * np.float32([0.9, 0.6, 1.2]); rows.append((key, h, None))
    return rows


MOONLIT = ("#8fb4d8", "#fff0e4", (-0.25, 0.75, -0.6), 0.55)                    # how the cast stands in the light of its place: shade, light, from where, floor of the shade
TORCH = ("#c08ab8", "#ffe2a8", (0.2, 0.8, -0.5), 0.6)
MINE = ("#c0706a", "#ffd9a0", (0.1, 0.7, -0.6), 0.6)
WOODS = ("#7ac8c4", "#fff4d0", (0.3, 0.8, -0.5), 0.6)
DAYBREAK = ("#a884d0", "#ffd2b0", (0.0, 0.45, -0.9), 0.6)


def light(m, lit):
    """Two flat tones with a hard edge between them, as a comic does it, laid into the vertex colors."""
    if lit is None:
        return m
    shade, sun, d, _ = lit; n = tk.unit(m.N.astype(float)); w = tk.smoothstep(-0.10, 0.30, n @ tk.unit(V(d)))[:, None]; m.C[:, :3] = np.float32(tk.rgb(shade) * (1 - w) + tk.rgb(sun) * 1.12 * w); return m


def warmed(rows, lit, yaw=0.0):
    """The same light for painted props that are not baked."""
    out = []
    for key, m, c in rows:
        q = light(m.copy(), lit); q.C[:, :3] *= m.C[:, :3]; out.append((key, q, c))
    return out


# =============================================================================================== shapes
def box_uv(m, k=1.0):
    """Texture metres from the place of each triangle: walls get their courses level."""
    I = m.I.reshape(-1); P = m.P[I].astype(float); n = np.repeat(tk.unit(np.cross(P[1::3] - P[0::3], P[2::3] - P[0::3])), 3, 0); a = np.abs(n); uv = np.where((a[:, 1] > 0.75)[:, None], P[:, [0, 2]], np.where((a[:, 0] > a[:, 2])[:, None], P[:, [2, 1]], P[:, [0, 1]])) * k; q = mf.Mesh(P, np.arange(len(I)).reshape(-1, 3), m.N[I], uv); q.C[:] = m.C[I]; return tk.compact(q)


def block(w, h, d, x=0.0, y=0.0, z=0.0, bevel=0.0):
    """A stone block standing on y, middle at x, z; texture runs level."""
    return box_uv(mf.box(w, h, d, bevel).move(x, y, z))


def drum(r, y0, y1, r1=None, n=20, a0=0.0, a1=360.0, inside=False):
    """The wall of a round tower; texture in metres."""
    return shell([r, r if r1 is None else r1], [y0, y1], a0, a1, n, inside)


def cone_roof(r, y, h, n=16, over=1.0):
    return shell([r + over, r * 0.52, 0.02], [y - over * 0.6, y + h * 0.42, y + h], n=n)


def merlons(A, B, w=5.0, h=5.5, t=4.0, gap=5.0):
    """Battlements from A to B."""
    A, B = V(A), V(B); L = np.linalg.norm(B - A); n = max(1, int(L / (w + gap))); f = (B - A) / L; yaw = math.degrees(math.atan2(f[0], f[2])); out = []
    for i in range(n):
        out.append(moved(mf.box(t, h, w), *(A + (B - A) * (i + 0.5) / n), ry=yaw))
    return box_uv(mf.concat(out))


def ring_merlons(r, y, n=14, w=4.6, h=5.0, t=3.4):
    return box_uv(mf.concat([moved(mf.box(w, h, t).move(0, y, r), ry=360 * i / n) for i in range(n)]))


CONE_COL = dict(RED="#d23a52", TEAL="#1f9a9c", GOLD="#e8a030", LILAC="#8a62d8", NIGHT="#3a3470", MOSS="#3f9a5a")


def amp(w, h, d, col=RED, rows=2, cols=1, live_=None, knobs=True, cloth="#e8c890", k=1.0):
    """An amplifier as a house: cloth front with cones, a gold strip with knobs, corners of brass. Front toward -z. live_: list that receives the cones, so that they can pump on the beat."""
    e = 0.055 * w; top = h * (0.80 if knobs else 0.94); out = [("tin", block(w, h, d), col), ("grille", box_uv(plate([(-w / 2 + e, e), (w / 2 - e, e), (w / 2 - e, top), (-w / 2 + e, top)], -d / 2 - 0.25)), cloth), ("flat", mf.concat([cbox(e * 1.5, e * 1.5, e * 1.5).move(sx * (w / 2 - e * 0.6), y, -d / 2 + e * 0.4) for sx in (-1, 1) for y in (e * 0.7, h - e * 0.7)]), GOLD)]
    if knobs:
        out.append(("pics", pic("knobs", w - 2 * e, h * 0.15, 0, h * 0.89).move(0, 0, -d / 2 - 0.3), 1.0))
    H = (top - e) / rows; R = min(H, (w - 2 * e) / cols) * 0.46; out += [("flat", facing(moved(mf.concat([tk.ring_pipe(R * 1.02, R * 0.07, 22, 4).move((c + 0.5 - cols / 2) * (w - 2 * e) / cols, e + (r + 0.5) * H, 0) for r in range(rows) for c in range(cols)]), 0, 0, -d / 2 - 0.4), None), INK)]
    cones = [("pics", moved(dish("cone", R), (c + 0.5 - cols / 2) * (w - 2 * e) / cols, e + (r + 0.5) * H, -d / 2 - 0.5), 1.0) for r in range(rows) for c in range(cols)]
    (out if live_ is None else live_).extend(cones); return out


def dish(name, r, deep=0.16, n=20):
    """A round picture on a shallow cone, looking toward -z: loudspeakers, drum heads, shields."""
    u0, v0, u1, v1 = art.cell(name); q = np.arange(n) * TAU / n; R = [0.0, 0.30, 1.0]; Z = [deep * r * 0.45, deep * r, 0.0]; P = [(0, 0, Z[0])]; U = [((u0 + u1) / 2, (v0 + v1) / 2)]; I = []
    for j in (1, 2):
        for a in q:
            P.append((R[j] * r * math.cos(a), R[j] * r * math.sin(a), Z[j])); U.append(((u0 + u1) / 2 + (u1 - u0) / 2 * R[j] * math.cos(a) * 0.985, (v0 + v1) / 2 + (v1 - v0) / 2 * R[j] * math.sin(a) * 0.985))
    for i in range(n):
        j = (i + 1) % n; I += [(0, 1 + i, 1 + j), (1 + i, 1 + n + i, 1 + n + j), (1 + i, 1 + n + j, 1 + j)]
    return facing(mf.Mesh(P, I, np.tile([0, 0, -1.0], (len(P), 1)), U), (0, 0, -1))


def drumtower(r, y, h, col=RED, n=18, head="#f2e2c4", lugs=6):
    """A drum the size of a house, standing: shell, two hoops, lugs, a skin on top."""
    a = np.arange(lugs) * TAU / lugs; out = [("tin", drum(r, y, y + h, n=n), col), ("flat", mf.concat([mf.lathe([(r * 1.0, -h * 0.035), (r * 1.06, -h * 0.03), (r * 1.06, h * 0.03), (r * 0.98, h * 0.035)], n).move(0, q, 0) for q in (y + h * 0.05, y + h)]), GOLD), ("flat", mf.disc(r * 1.0, n).move(0, y + h * 1.028, 0), head)]
    out.append(("flat", struts([(r * 1.045 * math.sin(q), y + h * 0.08, r * 1.045 * math.cos(q)) for q in a], [(r * 1.045 * math.sin(q), y + h * 0.97, r * 1.045 * math.cos(q)) for q in a], r * 0.022, 3), GOLD)); out.append(("flat", mf.concat([moved(cbox(r * 0.12, h * 0.34, r * 0.09).move(0, y + h * q, r * 1.03), ry=math.degrees(b)) for b in a for q in (0.5,)]), "#f4d890")); return out


def stick(L, r=1.6, col="#e8b46a"):
    """A drumstick from the origin (its grip) up to its tip at L."""
    return [("planks", mf.lathe([(0.02, 0), (r * 0.8, 0), (r, L * 0.04), (r, L * 0.62), (r * 0.52, L * 0.90)], 8), col), ("flat", egg(r * 1.15, r * 1.15, r * 1.9, 9, 6).rotate(90, 0, 0).move(0, L * 0.93, 0), BONE)]


def headstock(k=1.0, col="#8a3ad0", frets=9, neck=70.0, w=9.0):
    """A tower that is the neck of a guitar: finger board with frets toward -z, on top a head with horns and pegs. neck = its height below the head."""
    out = [("planks", block(w, neck, w * 0.62), "#c8783c"), ("planks", box_uv(plate([(-w * 0.46, 0), (w * 0.46, 0), (w * 0.42, neck), (-w * 0.42, neck)], -w * 0.36)), "#4a2a4a"), ("flat", mf.concat([cbox(w * 0.92, 0.7, 0.7).move(0, neck * (1 - 0.94 ** (i * 1.9 + 0.6)) * 1.05, -w * 0.38) for i in range(frets)]), GOLD)]
    out.append(("flat", octa([(0, neck * (1 - 0.94 ** (i * 1.9 + 1.6)) * 1.05, -w * 0.38) for i in range(2, frets, 2)], w * 0.10), BONE)); H = [(-0.46, 0), (0.46, 0), (0.70, 0.5), (0.95, 1.6), (1.35, 2.35), (0.62, 2.05), (0.0, 2.55), (-0.62, 2.05), (-1.35, 2.35), (-0.95, 1.6), (-0.70, 0.5)]
    out += [("flat", facing(prims.extrude_xy([(x * w, y * w) for x, y in H], w * 0.42), None).move(0, neck, 0), col), ("flat", facing(prims.extrude_xy([(x * w * 1.07, (y - 1.2) * w * 1.05 + 1.2 * w) for x, y in H], w * 0.24), None).move(0, neck, 0), INK)]
    for i in range(3):
        for sg in (-1, 1):
            y = neck + w * (0.55 + 0.52 * i); x = sg * w * (0.86 + 0.13 * i); out += [("flat", struts([(sg * w * 0.5, y, 0)], [(x + sg * w * 0.30, y, 0)], w * 0.07, 4), GOLD), ("flat", egg(w * 0.24, w * 0.20, w * 0.13, 6, 4).move(x + sg * w * 0.42, y, 0), BONE), ("flat", moved(mf.cylinder(w * 0.10, w * 0.30, 6), sg * w * 0.32, y, -w * 0.34, rx=0), GOLD)]
    return out if k == 1.0 else place(out, k=k)


def horn_pipe(P, r0, r1, n=10, col="#c8642a", rings=6):
    """A horn through points: thick at the foot, a point at the end, rings of gold round it."""
    P = np.asarray(P, float); d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); u = np.linspace(0, d[-1], 26 if rings else 7); Q = np.stack([np.interp(u, d, P[:, k]) for k in range(3)], 1); R = r0 + (r1 - r0) * (u / d[-1]) ** 0.9; out = [("bark", pipe_along(Q, R, n), col)]
    for i in range(1, rings):
        j = int(26 * i / (rings + 1)); out.append(("flat", pipe_along(Q[j:j + 2], [R[j] * 1.13, R[j] * 1.10], n), GOLD))
    return out


def prow(h=40.0, col=TEAL, k=1.0):
    """A carved dragon head on a long neck, as on a longship: looks toward -z."""
    u = np.linspace(0, 1, 9); P = np.stack([0 * u, h * (u * 0.92), h * (0.20 * np.sin(u * math.pi * 0.95) - 0.16 * u ** 3)], 1); r = h * (0.095 - 0.035 * u); out = [("scales", pipe_along(P, r, 8), col)]; T = P[-1]
    hd = [("flat", egg(h * 0.070, h * 0.062, h * 0.115, 10, 5).move(0, 0, -h * 0.04), col), ("flat", egg(h * 0.050, h * 0.032, h * 0.095, 8, 5).move(0, h * 0.004, -h * 0.155), col), ("flat", egg(h * 0.040, h * 0.018, h * 0.080, 7, 4).move(0, -h * 0.052, -h * 0.135), RED)]
    for sg in (-1, 1):
        hd += [("flat", octa([(sg * h * 0.052, h * 0.040, -h * 0.085)], h * 0.024), GOLD), ("flat", octa([(sg * h * 0.060, h * 0.042, -h * 0.100)], h * 0.012), INK)] + horn_pipe([(sg * h * 0.04, h * 0.05, 0), (sg * h * 0.09, h * 0.11, h * 0.05), (sg * h * 0.10, h * 0.17, h * 0.03), (sg * h * 0.07, h * 0.20, -h * 0.02)], h * 0.022, h * 0.004, 6, GOLD, 0) + [("flat", octa([(sg * h * 0.030, -h * 0.020, -h * (0.12 + 0.03 * j)) for j in range(4)], h * 0.010), BONE)]
    out += place(hd, *T); out.append(("flat", octa([P[i] + [0, 0, r[i] * 1.25] for i in range(2, len(P))], h * 0.030), GOLD)); return out if k == 1.0 else place(out, k=k)


def sofa(col=RED, k=1.0):
    """What a siege throws when it has run out of stones: 9 m wide, middle at the origin."""
    out = [("quilt", mf.box(9.0, 2.2, 4.4).move(0, -1.8, 0), col), ("quilt", mf.box(9.0, 4.6, 1.5, 0.4).move(0, -1.2, 1.7), col)] + [("quilt", mf.box(1.6, 3.4, 4.6).move(sg * 4.6, -1.8, 0), col) for sg in (-1, 1)] + [("quilt", mf.box(3.6, 1.0, 3.2).move(sg * 1.9, 0.35, -0.5), GOLD) for sg in (-1, 1)]
    out = [("flat",) + r[1:] for r in out]; return out + [("flat", mf.concat([mf.cylinder(0.32, 1.2, 6).move(sx * 3.8, -2.9, sz * 1.6) for sx in (-1, 1) for sz in (-1, 1)]), INK), ("flat", octa([(x, 1.6, 0.90) for x in (-2.8, -0.9, 0.9, 2.8)], 0.26), GOLD)] if k == 1.0 else place(sofa(col), k=k)


def tent(r, h, col=RED, n=8, flag=GOLD):
    """A camp tent with a pole and a pennon."""
    u0, v0, u1, v1 = art.cell("tent"); P, U, I, N = [], [], [], []
    for i in range(n):
        a, b = TAU * i / n, TAU * (i + 1) / n; m = tk.unit(V(math.sin((a + b) / 2), 0.7, math.cos((a + b) / 2)))
        for (q, y, ra) in ((a, h * 0.34, r), (b, h * 0.34, r), (0, h, 0.0)):
            P.append((ra * math.sin(q), y, ra * math.cos(q))); N.append(m)
        s0, s1 = u0 + (u1 - u0) * (i % 2) / 2, u0 + (u1 - u0) * (i % 2 + 1) / 2; U += [(s0, v0 + (v1 - v0) * 0.4), (s1, v0 + (v1 - v0) * 0.4), ((s0 + s1) / 2, v1)]; k = len(P) - 3; I.append((k, k + 1, k + 2)); m = tk.unit(m * [1, 0, 1])
        for (q, y, ra) in ((a, 0, r * 0.90), (b, 0, r * 0.90), (b, h * 0.34, r), (a, h * 0.34, r)):
            P.append((ra * math.sin(q), y, ra * math.cos(q))); N.append(m)
        U += [(s0, v0), (s1, v0), (s1, v0 + (v1 - v0) * 0.4), (s0, v0 + (v1 - v0) * 0.4)]; k = len(P) - 4; I += [(k, k + 1, k + 2), (k, k + 2, k + 3)]
    return [("pics", facing(mf.Mesh(P, I, N, U), None), col), ("flat", struts([(0, h * 0.97, 0)], [(0, h * 1.28, 0)], r * 0.025, 4), INK), ("flat", both(plate([(0, h * 1.12), (r * 0.62, h * 1.18), (0, h * 1.27)]), 0.05), flag)]


def fire(h, w=None):
    """Two crossed flames."""
    w = h * 0.73 if w is None else w; return [("neon", moved(two("flame", w, h, 0, h / 2, 0.02), ry=a), 1.25) for a in (0, 90)]


def logs(A, B, r):
    """Square timbers from A to B with their ends closed, r = half the thickness."""
    out = []
    for a, b in zip(np.asarray(A, float).reshape(-1, 3), np.asarray(B, float).reshape(-1, 3)):
        d = b - a; L = np.linalg.norm(d); m = box_uv(mf.box(2 * r, 2 * r, L).move(0, -r, 0)); m.UV[:] = m.UV[:, ::-1].copy(); m = moved(m, rx=-math.degrees(math.asin(d[1] / L)), ry=0); out.append(moved(m, *((a + b) / 2), ry=math.degrees(math.atan2(d[0], d[2]))))
    return mf.concat(out)


def crystal(points, turns, L, r):
    """Long crystals: eight triangles each, pointing where they are turned."""
    out = []
    for p, (x, y, z), q in zip(points, turns, L):
        m = octa([(0, 0, 0)], 1.0); m.P = np.float32(m.P * [r, q, r] + [0, q * 0.7, 0]); out.append(moved(m, *p, rx=x, ry=y, rz=z))
    return facing(mf.concat(out), None)


def lantern(k=1.0, col="#ffc860"):
    """A hanging lantern, hook at the origin."""
    return [("flat", mf.lathe([(0.02, -0.72), (1.0, -0.7), (0.05, 0)], 6).scale(k), INK), ("glow", mf.lathe([(0.6, -2.4), (0.8, -0.7)], 6).scale(k), col), ("flat", mf.lathe([(0.02, -2.8), (0.75, -2.5), (0.6, -2.3)], 6).scale(k), INK)]


def birch(h, r, seed=0, col="#cfeee6"):
    """A silver birch: trunk with a wide foot, eyes in the bark."""
    g = np.random.default_rng(seed); u = np.array([0, 0.04, 0.1, 0.25, 0.5, 0.75, 1.0]); lean = g.uniform(-1, 1, 2) * h * 0.035; P = np.stack([lean[0] * np.sin(u * 2.6), h * u, lean[1] * np.sin(u * 2.2)], 1); R = r * (1 - 0.42 * u) * (1 + 1.0 * np.exp(-u * 22)); return [("bark", pipe_along(P, R, 9), col)], P


def crown_of(r, seed=0, col="#1f8f86", squash=0.55, n=10):
    """A ball of leaves, a little out of shape."""
    m = mf.sphere(r, n, max(5, n // 2 + 1)); g = np.random.default_rng(seed); q = tk.unit(m.P.astype(float)); w = 1 + 0.10 * np.sin(q[:, 0] * 5 + g.uniform(0, 6)) + 0.09 * np.sin(q[:, 1] * 6 + g.uniform(0, 6)) + 0.08 * np.sin(q[:, 2] * 5 + g.uniform(0, 6)); m.P = np.float32(m.P * w[:, None] * [1, squash, 1]); m.recompute_normals(smooth=True); u = np.arctan2(q[:, 0], q[:, 2]); m.UV = np.float32(np.stack([u * r * 0.9, m.P[:, 1]], 1)); return [("leaves", facing(m, None), col)]


def dryer_mushroom(h=34.0, r=17.0, cap=PINK, stem="#f4e4cc", face_=True):
    """A mushroom that is a hood dryer: the hot side glows; room for a head under it."""
    out = [("bark", mf.lathe([(r * 0.34, 0), (r * 0.20, h * 0.14), (r * 0.17, h * 0.55), (r * 0.24, h * 0.86)], 12), stem), ("flat", mf.lathe([(r * 1.02, h * 0.80), (r * 1.04, h * 0.86), (r * 0.92, h * 1.02), (r * 0.62, h * 1.16), (r * 0.25, h * 1.23), (0.02, h * 1.24)], 20), cap), ("flat", mf.lathe([(r * 0.99, h * 0.775), (r * 1.06, h * 0.80), (r * 1.02, h * 0.835)], 20), GOLD), ("glow", facing(mf.lathe([(r * 0.2, h * 0.90), (r * 1.0, h * 0.773)], 20), (0, -1, 0)), "#ff9a4a")]
    out += [("flat", moved(mf.disc(r * 0.17 * (1 + 0.4 * (i % 2)), 10).move(0, 0.12, 0), 0, 0, 0, rx=38).move(0, h * 1.055, r * 0.80).rotate(0, 51 * i + 20, 0), BONE) for i in range(7)] + [("flat", mf.torus(r * 0.55, r * 0.05, 14, 4).move(0, h * 1.17, 0), GOLD), ("flat", moved(mf.cylinder(r * 0.10, r * 0.5, 8), 0, h * 1.20, 0), INK)]
    return out + ([("pics", bent("face1", r * 1.05, r * 0.90, r * 1.075, h * 0.955), 1.0)] if face_ else [])


def scissors(L=44.0, col=TEAL):
    """One blade with its ring: the pivot at the origin, the point at +y, the edge toward +x."""
    b = [(-1.6, -2.0), (1.4, -2.0), (2.6, 3.0), (1.6, L * 0.45), (0.0, L), (-1.9, L * 0.5), (-2.4, 3.0)]; out = [("tin", box_uv(facing(prims.extrude_xy(b, 1.3), None)), "#e8f4ff"), ("flat", facing(prims.extrude_xy([(x * 1.35 - 0.1, y * 1.02) for x, y in b], 0.8), None), INK)]
    g = np.array([(0, -1, 0), (-1.8, -6, 0), (-3.6, -11, 0)]); out += [("flat", pipe_along(g, [1.5, 1.4, 1.5], 7), col), ("flat", tk.ring_pipe(5.2, 1.35, 20, 6).scale(0.8, 1.15, 1).move(-6.0, -16.5, 0), col)]; return out


def book(w=16.0, h=22.0, d=1.6, col=RED):
    """One cover of a flying book with half its pages: spine at the origin along y, opens to +x, its outside looks toward -z."""
    return [("flat", box_uv(mf.box(w, h, d * 0.4).move(w / 2, -h / 2, 0)), col), ("flat", mf.box(w * 0.93, h * 0.92, d * 0.8).move(w * 0.465, -h * 0.46, d * 0.6), "#f6ead0"), ("flat", mf.concat([cbox(w * 0.14, h * 0.14, d * 0.5).move(w * 0.92, sg * h * 0.42, -d * 0.02) for sg in (-1, 1)]), GOLD), ("pics", pic("shield1", w * 0.5, w * 0.5, w * 0.5, 0).move(0, 0, -d * 0.24), 1.0), ("flat", mf.concat([cbox(w * 0.66, h * 0.018, 0.1).move(w * 0.48, h * (0.32 - 0.09 * j), d * 1.02) for j in range(8)]), "#a08ab0")]


def hammer(L=30.0, head=9.0, col="#5a6a9a"):
    """A smith's hammer: grip at the origin, head at +y, strikes toward -x and +x."""
    return [("planks", mf.lathe([(1.5, 0), (1.3, L * 0.5), (1.6, L)], 8), "#c87a3a"), ("tin", box_uv(mf.box(head * 1.7, head, head, 0.9).move(0, L - head / 2, 0)), col), ("flat", mf.concat([cbox(1.2, head * 1.06, head * 1.06).move(sg * head * 0.55, L, 0) for sg in (-1, 1)]), GOLD), ("pics", mf.concat([pic("face0", head * 1.35, head * 1.0, 0, L).move(0, 0, -head / 2 - 0.1), pic("face0", head * 1.35, head * 1.0, 0, L, front=1).move(0, 0, head / 2 + 0.1)]), 1.0)]


def rune(k=0, s=10.0, w=0.09):
    """A sign that is no letter: strings, dots and a hook, as a chord in light. Middle at the origin."""
    T = [[((-.5, -1), (-.5, 1)), ((0, -1), (0, .7)), ((.5, -1), (.5, 1)), ((-.5, .2), (.5, .6)), ((-.5, -.5), (0, -.2))], [((0, -1), (0, 1)), ((-.6, .1), (0, .8)), ((.6, .1), (0, .8)), ((-.6, -.6), (.6, -.6)), ((-.6, -.6), (-.6, -.2))], [((-.5, -1), (.5, 0)), ((.5, 0), (-.5, 1)), ((.0, -1), (.0, 1)), ((.5, -.9), (.5, -.4))], [((-.5, -1), (-.5, 1)), ((-.5, 1), (.5, .3)), ((.5, .3), (-.5, -.3)), ((.1, -1), (.6, -.4)), ((.35, .8), (.65, .8))]][k % 4]; D = [[(0, 1), (.5, -.2)], [(.6, .5), (-.6, .5)], [(-.5, 0), (.6, .8)], [(.55, 0), (-.1, 0)]][k % 4]
    return mf.concat([struts([(a[0] * s, a[1] * s, 0) for a, _ in T], [(b[0] * s, b[1] * s, 0) for _, b in T], s * w, 3), octa([(x * s, y * s, 0) for x, y in D], s * w * 2.0)])


def note(k=0, s=10.0, col=TEAL):
    """A note of music cut from thick board, black edge round it: k odd = two notes under one beam. Middle at the origin, readable from both sides."""
    disc = lambda x, y, e: [(x + (0.36 * s + e) * math.cos(q) - 0.10 * s * math.sin(q), y + (0.25 * s + e) * math.sin(q) + 0.09 * s * math.cos(q)) for q in np.arange(9) * TAU / 9]; bar = lambda x0, y0, x1, y1, e: [(x0 - e, y0 - e), (x1 + e, y0 - e), (x1 + e, y1 + e), (x0 - e, y1 + e)]  # noqa: E731
    def shape(e, d):
        if k % 2:
            P = [disc(-0.62 * s, -0.75 * s, e), disc(0.42 * s, -0.60 * s, e), bar(-0.40 * s, -0.7 * s, -0.27 * s, 0.75 * s, e), bar(0.64 * s, -0.55 * s, 0.77 * s, 0.95 * s, e), [(-0.40 * s - e, 0.58 * s - e), (0.77 * s + e, 0.80 * s - e), (0.77 * s + e, 1.10 * s + e), (-0.40 * s - e, 0.88 * s + e)]]
        else:
            P = [disc(-0.20 * s, -0.75 * s, e), bar(0.02 * s, -0.7 * s, 0.15 * s, 0.95 * s, e), [(0.02 * s - e, 1.0 * s + e), (0.02 * s - e, 0.55 * s - e), (0.62 * s + e, 0.05 * s - e), (0.72 * s + e, 0.35 * s + e)]]
        return mf.concat([facing(prims.extrude_xy(p, d * (1 + 0.04 * i)), None) for i, p in enumerate(P)])
    return [("flat", shape(0.0, s * 0.22), col), ("flat", shape(s * 0.075, s * 0.10), INK)]


def organ_pipe(r, h, col, n=10):
    """An organ pipe with a mouth toward -z, open on top."""
    m = [("tin", drum(r, 0, h, n=n), col), ("flat", mf.concat([mf.cylinder(r * 1.07, r * 0.35, n, False).move(0, y, 0) for y in (h - r * 0.35, r * 1.2)]), GOLD), ("flat", mf.disc(r * 1.07, n).move(0, h, 0), INK)]
    return m + [("flat", plate([(-r * 0.52, r * 2.6), (r * 0.52, r * 2.6), (0, r * 4.4)], -r * 1.03), INK), ("flat", cbox(r * 1.2, r * 0.22, r * 0.5).move(0, r * 2.45, -r * 0.95), BONE)]


def stalactites(P, L, r, seed=0):
    g = np.random.default_rng(seed); return box_uv(mf.concat([mf.cone(r * g.uniform(0.7, 1.2), L * g.uniform(0.6, 1.3), 5, False).rotate(180, g.uniform(0, 90), 0).move(*p) for p in P]))


def heap(r, h, seed=0, n=16, col="#ffcc4a"):
    """A hill of gold."""
    g = np.random.default_rng(seed); a = np.arange(n) * TAU / n; f = [1 + 0.10 * math.sin(2 * q + seed) + 0.08 * math.sin(3 * q + 2 * seed) for q in a]; G = np.stack([np.stack([rr * r * np.array(f) * np.sin(a), np.full(n, h * hh), rr * r * np.array(f) * np.cos(a)], 1) for rr, hh in ((1.0, -0.05), (0.72, 0.36), (0.44, 0.72), (0.16, 0.96), (0.01, 1.0))]); m = grid_mesh(G, closed=True, uv=np.stack([G[..., 0], G[..., 2]], 2).reshape(-1, 2) if False else None, out=np.tile([0, 1.0, 0], (n * 5 + 5, 1))); m.UV = np.float32(m.P[:, [0, 2]] * 1.15); del g; return [("hoard", facing(m, None), col)]
