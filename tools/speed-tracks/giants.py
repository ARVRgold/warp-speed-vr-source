"""Big creatures cut from paper for the race tracks: flat tones, a black line round every body. They stand far off the line; nothing here is solid.
Each is built in its own space: x to the right for whoever looks at it, y up, z toward them."""
import math

import numpy as np

import trackkit as tk
from trackkit import mf

INK = "#120c14"
rgb = lambda c: np.asarray(tk.rgb(c)[:3], float)  # noqa: E731


def unit(v):
    v = np.asarray(v, float); return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)


def ball(c, r, n=10, m=6, rx=0.0, ry=0.0, rz=0.0):
    """An egg: center, three radii."""
    a, b = np.arange(n) * 2 * math.pi / n, np.linspace(0, math.pi, m + 1)[1:-1]; P = [(0, 1.0, 0)] + [(math.sin(q) * math.cos(p), math.cos(q), math.sin(q) * math.sin(p)) for q in b for p in a] + [(0, -1.0, 0)]; P = np.array(P); k = len(b); I = [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)]
    for j in range(k - 1):
        for i in range(n):
            x, y = 1 + j * n + i, 1 + j * n + (i + 1) % n; I += [(x, x + n, y + n), (x, y + n, y)]
    e = 1 + (k - 1) * n; I += [(len(P) - 1, e + (i + 1) % n, e + i) for i in range(n)]; r = np.broadcast_to(np.asarray(r, float), (3,)); M = mf.rot_euler(rx, ry, rz)[:3, :3] if (rx or ry or rz) else np.eye(3)
    return mf.Mesh((P * r) @ M.T + np.asarray(c, float), np.array(I), unit(P / r) @ M.T, np.zeros((len(P), 2)))


def tube(P, R, n=7, k=3):
    """A bent pipe through the points P, its radius from the list R, closed at both ends."""
    P = np.asarray(mf.catmull_rom([tuple(p) for p in P], k)); R = np.interp(np.linspace(0, 1, len(P)), np.linspace(0, 1, len(R)), R); d = unit(np.gradient(P, axis=0)); a = np.arange(n) * 2 * math.pi / n; V, N = [], []; up = np.array([0, 0, 1.0]); u = unit(np.cross(up, d[0]) if abs(d[0] @ up) < 0.95 else np.cross([1.0, 0, 0], d[0]))
    for p, q, r in zip(P, d, R):
        u = unit(u - (u @ q) * q); w = np.cross(q, u); e = np.outer(np.cos(a), u) + np.outer(np.sin(a), w); V.append(p + e * r); N.append(e)
    m = len(P); I = [t for i in range(m - 1) for j in range(n) for x, y in [(i * n + j, i * n + (j + 1) % n)] for t in ((x, y, y + n), (x, y + n, x + n))]; V, N = np.concatenate(V), np.concatenate(N); V = np.concatenate([V, P[:1], P[-1:]]); N = np.concatenate([N, -d[:1], d[-1:]]); I += [(m * n, (j + 1) % n, j) for j in range(n)] + [(m * n + 1, (m - 1) * n + j, (m - 1) * n + (j + 1) % n) for j in range(n)]
    return mf.Mesh(V, np.array(I), N, np.zeros((len(V), 2)))


def cone(a, b, r, n=5):
    a, b = np.asarray(a, float), np.asarray(b, float); return tube([a, a + (b - a) * 0.5, b], [r, r * 0.55, r * 0.04], n, 1)


def out(m):
    """Turns every triangle the way its normals point."""
    T = m.P[m.I].astype(float); f = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); w = (f * m.N[m.I].mean(1)).sum(1) < 0; m.I = np.array(m.I); m.I[w] = m.I[w][:, ::-1]; return m


def grow(P, w):
    """The same outline, w wider all round."""
    P = np.asarray(P, float); A = np.roll(P, 1, 0); B = np.roll(P, -1, 0); d0, d1 = unit(P - A), unit(B - P); n0, n1 = np.stack([d0[:, 1], -d0[:, 0]], 1), np.stack([d1[:, 1], -d1[:, 0]], 1); b = unit(n0 + n1); k = np.clip((b * n1).sum(1), 0.45, 1); return P + b * (w / k)[:, None]


def area(P):
    P = np.asarray(P, float); Q = np.roll(P, -1, 0); return float((P[:, 0] * Q[:, 1] - Q[:, 0] * P[:, 1]).sum() / 2)


def weld(m):
    """The colors are flat and nothing lights them: corners that share place and color become one, whatever their normals say."""
    k = np.concatenate([np.round(np.asarray(m.P, float) * 200), np.round(np.asarray(m.C, float) * 200)], 1).astype(np.int64); _, i, inv = np.unique(k, axis=0, return_index=True, return_inverse=True); r = mf.Mesh(m.P[i], inv.reshape(-1)[m.I], np.tile([0, 1.0, 0], (len(i), 1)), np.zeros((len(i), 2))); r.C[:] = m.C[i]; return r


class Giant(object):
    def __init__(self, at, look, scale=1.0, light=(-0.6, 0.6, 0.5), line=1.6, tones=((0.36, 0.30, 0.44), (0.70, 0.62, 0.70))):
        f = np.asarray(look, float) - np.asarray(at, float); f[1] = 0; f = unit(f); self.o, self.k, self.line, self.tones = np.asarray(at, float), scale, line, tones; self.M = np.stack([np.cross([0, 1.0, 0], f), [0, 1.0, 0], f], 1); self.paint, self.lamp = [], []; self.L = unit(light)

    def world(self, m, flip=False):
        r = out(mf.Mesh(self.o + (m.P.astype(float) * self.k) @ self.M.T, np.array(m.I), m.N.astype(float) @ self.M.T, m.UV)); r.C[:] = m.C
        if flip:
            r.I = r.I[:, ::-1].copy(); r.N = -r.N
        return r

    def solid(self, m, col, line=None, cut=(-0.05, 0.42)):
        """A body in three flat tones with an ink line. col: a color, or a function of the triangles' centers that gives one color each."""
        m = out(m); line = self.line if line is None else line
        if line:
            h = mf.Mesh(m.P + m.N * line, np.array(m.I), m.N, m.UV * 0); h.C[:, :3] = np.float32(rgb(INK)); self.paint.append(self.world(h, True))
        r = mf.Mesh(m.P[m.I].reshape(-1, 3), np.arange(3 * m.nt).reshape(-1, 3), m.N[m.I].reshape(-1, 3), np.zeros((3 * m.nt, 2))); c = m.P[m.I].mean(1); C = col(c) if callable(col) else np.tile(rgb(col), (m.nt, 1)); k = unit(m.N[m.I].astype(float).mean(1)) @ self.L
        C = C * np.array([self.tones[0], self.tones[1], (1, 1, 1)])[(k > cut[0]).astype(int) + (k > cut[1])]; r.C[:, :3] = np.float32(np.repeat(C, 3, 0)); self.paint.append(self.world(r)); return m

    def sheet(self, P, col, z, line=0.0, lamp=False, tilt=None):
        """A flat piece of paper that looks at the pilots, with a black edge. z: a number, or a function of x and y."""
        P = np.asarray(P, float); P = P if area(P) > 0 else P[::-1]; zz = z if callable(z) else lambda x, y: z
        if line:
            self.sheet(grow(P, line), INK, lambda x, y: zz(x, y) - 0.5)
        pts, tri = mf.prims.triangulate([tuple(map(float, q)) for q in P]); pts = np.asarray(pts, float); V = np.column_stack([pts, [zz(x, y) for x, y in pts]]); m = mf.Mesh(V, np.array(tri), np.tile([0, 0, 1.0], (len(V), 1)), np.zeros((len(V), 2))); m.C[:, :3] = np.float32(rgb(col)); (self.lamp if lamp else self.paint).append(self.world(m))

    def bar(self, a, b, w, col, z, w1=None):
        a, b = np.array(a, float), np.array(b, float); d = unit(b - a); n = np.array([-d[1], d[0]]) / 2; w1 = w if w1 is None else w1; self.sheet([a - n * w, b - n * w1, b + n * w1, a + n * w], col, z)

    def disc(self, x, y, r, col, z, n=16, sq=1.0, **k):
        a = np.arange(n) * 2 * math.pi / n; self.sheet(np.stack([x + r * np.cos(a), y + r * sq * np.sin(a)], 1), col, z, **k)

    def done(self, add, paint, glow, **k):
        """add: the track's own add; paint: a plain material, glow: one that shines."""
        g = weld(mf.concat(self.paint)); add(paint, g, bake=False, refine=False, **k); n = g.nt
        if self.lamp:
            h = weld(mf.concat(self.lamp)); add(glow, h, refine=False, **k); n += h.nt
        return n
