"""Shape helpers for the WINDFALL track (the general ones come from STAR JAR and STATIC)."""
import math

import numpy as np

import trackkit as tk
from trackkit import V, mf, moved
from mapforge import prims

import windfall_art as art
from windfall_art import INK


def cbox(w, h, d, bevel=0.0):
    return mf.box(w, h, d, bevel).move(0, -h / 2, 0)


def at(x, y=0.0, z=0.0, yaw=0.0, pitch=0.0, roll=0.0):
    m = tk.rot_euler(pitch, yaw, roll).copy(); m[:3, 3] = (x, y, z); return m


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
    """A picture seen from both sides: one layer, because cut-out materials have no back (two layers would mirror the outline)."""
    return pic(name, w, h, cx, cy)


def upright(A, B, h, name, n=1):
    """A strip picture (railing, foam, stripes) standing on the edge from A to B, h high, seen from both sides (cut materials are)."""
    A, B = np.asarray(A, float), np.asarray(B, float); u0, v0, u1, v1 = art.cell(name); P, U, I = [], [], []
    for k in range(n):
        a, b = A + (B - A) * k / n, A + (B - A) * (k + 1) / n; q = len(P); P += [a, b, b + [0, h, 0], a + [0, h, 0]]; U += [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]; I += [(q, q + 1, q + 2), (q, q + 2, q + 3)]
    d = tk.unit(np.cross(B - A, [0, 1.0, 0])); return mf.Mesh(P, I, np.tile(d, (len(P), 1)), U)


def sq(x, y, w, h=None):
    h = w if h is None else h; return [(x - w / 2, y - h / 2), (x + w / 2, y - h / 2), (x + w / 2, y + h / 2), (x - w / 2, y + h / 2)]


def carve(m, hole, rounds=3, split_only=False):
    """Opens a hole of any shape in a mesh: triangles on its edge are split until the edge is smooth, those inside are dropped."""
    P, N, UV, C, I = (np.asarray(q, float) for q in (m.P, m.N, m.UV, m.C, m.I)); I = I.astype(np.int64)
    for r in range(rounds + 1):
        q = np.stack([P[I[:, 0]], P[I[:, 1]], P[I[:, 2]], P[I].mean(1), (P[I[:, 0]] + P[I[:, 1]]) / 2, (P[I[:, 1]] + P[I[:, 2]]) / 2, (P[I[:, 2]] + P[I[:, 0]]) / 2], 1); h = np.asarray(hole(q.reshape(-1, 3))).reshape(-1, 7); c = h.sum(1); mixed = (c > 0) & (c < 7)
        if r == rounds:
            I = I if split_only else I[~h[:, 3]]; break
        J = I[mixed]; a, b, d = J[:, 0], J[:, 1], J[:, 2]; k = len(P); n = len(J); mid = lambda A: np.concatenate([(A[a] + A[b]) / 2, (A[b] + A[d]) / 2, (A[d] + A[a]) / 2])  # noqa: E731,B023
        P, N, UV, C = (np.concatenate([A, mid(A)]) for A in (P, N, UV, C)); ab, bd, da = k + np.arange(n), k + n + np.arange(n), k + 2 * n + np.arange(n); I = np.concatenate([I[c == 0], np.stack([a, ab, da], 1), np.stack([ab, b, bd], 1), np.stack([da, bd, d], 1), np.stack([ab, bd, da], 1)])
    out = mf.Mesh(P, I, tk.unit(N), UV); out.C[:] = np.float32(C); return tk.compact(out)


def trim(m, f, rounds=4):
    """Cuts a flat mesh exactly along the line f(P) = 0 and keeps the side where f > 0. Near the line the triangles are made small first, so that a bent line stays bent."""
    big = carve(m, lambda P: np.asarray(f(P)) < 0, rounds, True); A = np.concatenate([big.P, big.N, big.UV, big.C], 1).astype(float); q = np.asarray(f(A[:, :3]), float); T = []; c = (q[big.I] > 0).sum(1); T.append(A[big.I[c == 3]].reshape(-1, A.shape[1]))
    for tri in np.asarray(big.I)[(c > 0) & (c < 3)]:
        poly = []
        for a, b in zip(tri, np.roll(tri, -1)):
            if q[a] > 0:
                poly.append(A[a])
            if (q[a] > 0) != (q[b] > 0):
                k = q[a] / (q[a] - q[b]); poly.append(A[a] + (A[b] - A[a]) * k)
        T += [np.stack([poly[0], poly[i], poly[i + 1]]) for i in range(1, len(poly) - 1)]
    A = np.concatenate(T); out = mf.Mesh(A[:, :3], np.arange(len(A)).reshape(-1, 3), tk.unit(A[:, 3:6]), A[:, 6:8]); out.C[:] = np.float32(A[:, 8:]); return tk.compact(out)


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


def mix(a, b, k):
    k = np.asarray(k, float)[..., None]; return tk.rgb(a) * (1 - k) + tk.rgb(b) * k

def ring_skin(G, crease=35.0, uv=1.0):
    """Skin over rows x points x 3; the points close, the rows need not."""
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(G.mean(1), axis=0), axis=1))]); return tk.Track._skin(None, G, d, True, False, crease, uv)


def pipe_along(P, r, n=8, uv=1.0):
    """A round pipe through points; r may change along it."""
    P = np.asarray(P, float); T = tk.unit(np.gradient(P, axis=0)); h = np.array([0.0, 1.0, 0.0]) if np.abs(T[:, 1]).max() < 0.95 else np.array([1.0, 0.0, 0.0]) if np.abs(T[:, 0]).max() < 0.95 else np.array([0.3, 0.5, 0.8]); U = tk.unit(np.cross(T, h)); W = np.cross(T, U); a = np.arange(n) * 2 * math.pi / n; R = np.broadcast_to(np.asarray(r, float).reshape(-1, 1, 1), (len(P), 1, 1))
    return ring_skin(P[:, None] + (U[:, None] * np.cos(a)[None, :, None] + W[:, None] * np.sin(a)[None, :, None]) * R, 60.0, uv)


def shell(R, Y, a0=0.0, a1=360.0, n=64, inside=False, u0=0.0, u1=None, v0=None, v1=None):
    """A surface of revolution round the y axis: radii R at heights Y, azimuths a0..a1 (0 = north, 90 = east). u runs with falling azimuth, so pictures read the right way from outside."""
    A = np.linspace(a0, a1, n + 1); R, Y = np.asarray(R, float), np.asarray(Y, float); a = np.radians(A); P = np.stack([R[:, None] * np.sin(a), np.broadcast_to(Y[:, None], (len(Y), n + 1)), R[:, None] * np.cos(a)], 2); run = np.concatenate([[0], np.cumsum(np.hypot(np.diff(R), np.diff(Y)))])
    u1 = math.radians(a1 - a0) * R.mean() if u1 is None else u1; v = run if v0 is None else v0 + (v1 - v0) * (Y - Y[0]) / (Y[-1] - Y[0]); k = np.linspace(1, 0, n + 1); UV = np.stack([np.broadcast_to(u0 + (u1 - u0) * k, (len(Y), n + 1)), np.broadcast_to(v[:, None], (len(Y), n + 1))], 2).reshape(-1, 2)
    m = grid_mesh(P, uv=UV); m.N = np.float32(m.N); out = P.reshape(-1, 3) * [1, 0, 1]
    if a1 - a0 >= 360:                                                      # one normal on both sides of the seam
        N = m.N.reshape(len(Y), n + 1, 3); q = tk.unit(N[:, 0] + N[:, -1]); N[:, 0] = N[:, -1] = q; m.N = np.float32(N.reshape(-1, 3))
    if ((m.N * out).sum() < 0) != inside:
        m.flip()
    f = m.P[m.I]; c = np.cross(f[:, 1] - f[:, 0], f[:, 2] - f[:, 0]); bad = (c * m.N[m.I].mean(1)).sum(1) < 0; m.I[bad] = m.I[bad][:, ::-1]
    return m


def ink(m, w=0.35):
    """The ink line round a solid: the same shape a little fatter and inside out, so only its rim shows."""
    P = np.asarray(m.P, float); key = np.round(P * 50).astype(np.int64); _, idx, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); inv = inv.reshape(-1); I = inv[m.I]; Q = P[idx]; f = Q[I]; n = np.cross(f[:, 1] - f[:, 0], f[:, 2] - f[:, 0]); N = np.zeros_like(Q)
    ref = (n * np.asarray(m.N, float)[m.I].mean(1)).sum(1) < 0; n[ref] *= -1
    for c in range(3):
        np.add.at(N, I[:, c], n)
    N = tk.unit(N); J = I.copy(); J[~ref] = J[~ref][:, ::-1]; ok = (J[:, 0] != J[:, 1]) & (J[:, 1] != J[:, 2]) & (J[:, 0] != J[:, 2]); return mf.Mesh(Q + N * w, J[ok], -N, np.zeros((len(Q), 2)))


def pointed(hw, spring, apex, n=8):
    """A gothic arch: points from the left springing over the tip to the right one."""
    h = apex - spring; c = (h * h - hw * hw) / (2 * hw); R = c + hw; a = np.linspace(0, math.acos(c / R), n + 1); left = [(c - R * math.cos(q), spring + R * math.sin(q)) for q in a]; return left + [(-x, y) for x, y in left[:-1][::-1]]


def lumps(rows, sub=1):
    """A cloud: many balls (x, y, z, r) in one mesh; faces deep inside another ball are left out."""
    out = []
    for i, (x, y, z, r) in enumerate(rows):
        q = mf.icosphere(r, sub).move(x, y, z); c = np.asarray(q.P, float)[q.I].mean(1); hid = np.zeros(len(c), bool)
        for j, (a, b, d, e) in enumerate(rows):
            if j != i:
                hid |= ((c - [a, b, d]) ** 2).sum(1) < (e * 0.93) ** 2
        q.I = q.I[~hid]
        if len(q.I):
            out.append(tk.compact(q))
    return mf.concat(out)


def shade(m, low, high, y0=None, y1=None, bands=0):
    """Colors from low to high by height, in printed steps if bands > 0."""
    y = np.asarray(m.P, float)[:, 1]; y0 = y.min() if y0 is None else y0; y1 = y.max() if y1 is None else y1; k = np.clip((y - y0) / (y1 - y0), 0, 1); k = np.round(k * bands) / bands if bands else k; m = m.copy(); m.C[:, :3] = np.float32(mix(low, high, k)); return m


def inside(poly, x, z):
    """Which points lie inside a polygon of (x, z)."""
    x, z = np.asarray(x, float), np.asarray(z, float); r = np.zeros(x.shape, bool); n = len(poly)
    for i in range(n):
        (a, b), (c, d) = poly[i], poly[(i + 1) % n]
        if b != d:
            r ^= ((b > z) != (d > z)) & (x < (c - a) * (z - b) / (d - b) + a)
    return r


def quads(X, Z, y, size):
    """Flat squares with their middles at X, Z."""
    k = size / 2; P = np.stack([np.stack([X + a * k, np.full(len(X), y), Z + b * k], 1) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], 1).reshape(-1, 3); i = np.arange(len(X))[:, None] * 4; I = np.concatenate([i + [0, 2, 1], i + [0, 3, 2]]); return facing(mf.Mesh(P, I, np.tile([0, 1.0, 0], (len(P), 1)), P[:, [0, 2]].copy()), (0, 1, 0))
