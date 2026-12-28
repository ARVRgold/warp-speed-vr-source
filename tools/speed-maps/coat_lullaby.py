"""LULLABY, second coat: the nursery at three in the morning.

The music box stands in a crib the size of a stadium. Over it hangs a mobile of hand-sewn monsters, each as big as a bus,
and the dancer has found a mohawk and a pair of boots. Everything here is added on top of the old map (build_lullaby.py)."""
import json
import math
import os
import sys

sys.path.insert(0, os.path.expanduser("~/ashfall/tools/mapforge"))
import numpy as np
import mapforge as mf

import coat_lullaby_art as art
import coatkit_c as ck
from coatkit_c import frame, rgb, smooth, unit
from coatshapes_c import ball, cel, draped, pool, spikes, turned

SLUG = "lullaby"
INK, PLUM, GRAPE, LILAC, MIST, MILK, PINK, CHERRY, WINE, BUTTER = art.INK, art.PLUM, art.GRAPE, art.LILAC, art.MIST, art.MILK, art.PINK, art.CHERRY, art.WINE, art.BUTTER
UP = np.array([0, 1.0, 0])
W, D, RIM, TABLE, PART_X, DECK_Y = 105.0, 75.0, 19.0, -40.0, 69.0, 13.5
SALON, WORKS = ("#fff0e2", "#ff9db4"), ("#b797ff", "#6c49c6")
BUTTONS = [(1.0, .34, .50), (1.0, 1.0, .92), (.66, .62, 1.0), (1.0, .92, .72)]
BEADS = [(.96, .16, .34), (1.0, .85, .45), (.68, .56, .98), (1.0, 1.0, 1.0)]
CHECK = [("#ffe6e6", "#f77d98", "#d8204c"), ("#e9e2ff", "#9a8df6", "#4a3bd0")]


# ================================================================================================= floors of the old build
def tiles(x0, z0, x1, z1, y, nx, nz, color):
    """Loose quads, so that every tile has its own color. color(i, j) -> rgb."""
    X, Z = np.linspace(x0, x1, nx + 1), np.linspace(z0, z1, nz + 1); Q = np.array([[(X[i], y, Z[j]), (X[i], y, Z[j + 1]), (X[i + 1], y, Z[j + 1]), (X[i + 1], y, Z[j])] for i in range(nx) for j in range(nz)])
    return ck.quads_mesh(Q, np.array([color(i, j) for i in range(nx) for j in range(nz)]), Q.reshape(-1, 3)[:, [0, 2]])


def gingham(x0, z0, x1, z1, y, k):
    c = [rgb(q) for q in CHECK[k]]; r = np.random.default_rng(3); nx, nz = max(1, round(abs(x1 - x0) / 2.57)), max(1, round(abs(z1 - z0) / 2.57))
    return tiles(x0, z0, x1, z1, y, nx, nz, lambda i, j: c[i % 2 + j % 2] * r.uniform(0.94, 1.0))


def boards(x0, z0, x1, z1, width, length, colors):
    c = [rgb(q) for q in colors]; r = np.random.default_rng(5); nx, nz = round((x1 - x0) / length), round((z1 - z0) / width); tone = r.uniform(0.90, 1.0, (nx, nz))
    return tiles(x0, z0, x1, z1, 0.0, nx, nz, lambda i, j: c[j % 2] * tone[i, j])


def bolster(w, h, L, k):
    """A long cushion in fat stripes, along z, bottom at y = 0."""
    c = [rgb(q) for q in (("#e01f4e", "#ffb0bd"), ("#4a3bd0", "#b9adff"))[k]]; n = max(2, round(L / 1.9)); z = np.linspace(-L / 2, L / 2, n + 1); a = [(-w / 2, 0), (-w / 2, h * .72), (-w * .33, h), (w * .33, h), (w / 2, h * .72), (w / 2, 0)]; P, N, C, U = [], [], [], []
    for i in range(n):
        for (x0, y0), (x1, y1) in zip(a[:-1], a[1:]):
            P += [(x0, y0, z[i]), (x0, y0, z[i + 1]), (x1, y1, z[i + 1]), (x1, y1, z[i])]; e = unit([-(y1 - y0), x1 - x0, 0]); N += [e] * 4; C += [c[i % 2]] * 4; U += [(z[i], y0 + x0), (z[i + 1], y0 + x0), (z[i + 1], y1 + x1), (z[i], y1 + x1)]
    I = (np.arange(len(P) // 4)[:, None, None] * 4 + np.array([[0, 1, 2], [0, 2, 3]])).reshape(-1, 3); P, N = np.array(P), np.array(N); f = np.cross(P[I[:, 1]] - P[I[:, 0]], P[I[:, 2]] - P[I[:, 0]]); I = np.where(((f * N[I[:, 0]]).sum(1) < 0)[:, None], I[:, ::-1], I); m = mf.Mesh(P, I, N, np.array(U)); m.C[:, :3] = np.float32(np.array(C)); out = [m]
    for e in (-1, 1):
        V = np.array([(x, y, e * L / 2) for x, y in a]); J = np.array([(0, j, j + 1) for j in range(1, 5)]); J = J if np.cross(V[1] - V[0], V[2] - V[0])[2] * e > 0 else J[:, ::-1]; q = mf.Mesh(V, J, np.tile([0, 0, float(e)], (6, 1)), V[:, :2]); q.C[:, :3] = np.float32(c[0]); out.append(q)
    return mf.concat(out)


def button_top(x, y, z):
    """Rim and four holes: every stack of coins is a stack of buttons now."""
    out = [mf.torus(2.15, 0.12, 14, 3).move(x, y, z).color(1.0, .95, .85)]
    for e, f in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        out.append(mf.disc(0.34, 6).move(x + e * 0.62, y + 0.02, z + f * 0.62).color(.14, .06, .22))
    return out


# ================================================================================================= felt
def felt(color, k=0.30):
    return lambda q: rgb(color) * (1.0 - k + (k + 0.02) * smooth(-0.8, 0.6, q[:, 1:2]))


class Doll(object):
    """Something sewn, drawn in its own frame (x right, y up, looks along +z), then hung in the air. Solid through coarse copies of its parts."""
    def __init__(self, c, at, yaw, pitch=0.0, size=1.0):
        self.c, self.solid, self.mark = c, [], {k: len(v) for k, v in c.parts.items()}; a, b = math.radians(yaw), math.radians(pitch); f = np.array([math.sin(a) * math.cos(b), -math.sin(b), math.cos(a) * math.cos(b)]); M = frame((0, 0, 0), f); self.R = M[:3, :3]; self.R = self.R if np.linalg.det(self.R) > 0 else self.R @ np.diag([-1.0, 1, 1]); self.t, self.size = np.asarray(at, float), size

    def ball(self, p, r, col, n=14, m=8, d=UP, solid=True, **kw):
        """r: radii along x, y, z of the doll (for d = up)."""
        q = (r[0], r[2], r[1]) if d is UP else r; self.c.B("cloth", ball(p, q, n, m, felt(col) if isinstance(col, str) else col, d=d, **kw))
        if solid:
            self.solid.append(ball(p, np.array(q) * 0.99, 8, 5, INK, d=d))

    def add(self, key, mesh, col=None, solid=False):
        if col is not None:
            mesh.C[:, :3] = np.float32(rgb(col))
        self.c.parts.setdefault(key, []).append(mesh)
        if solid:
            self.solid.append(mesh.copy())
        return mesh

    def on(self, o, r, x, y, lift=0.15, back=False):
        k = 1 - ((x - o[0]) / r[0]) ** 2 - ((y - o[1]) / r[1]) ** 2; z = r[2] * math.sqrt(max(k, 0.0)) + lift; return np.array([x, y, o[2] + (-z if back else z)])

    def button(self, p, d, r, col, holes=INK, n=14):
        d = unit(d); self.add("paint", turned(p, d, [(-0.1 * r, r), (0.18 * r, r), (0.26 * r, 0.86 * r), (0.16 * r, 0.70 * r), (0.16 * r, 0)], n, [col, col, WINE if col != WINE else INK, col])); M = frame(p, d)
        for e, f in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            q = M[:3, 3] + r * 0.26 * (e * M[:3, 0] + f * M[:3, 1]); self.add("paint", turned(q, d, [(0.18 * r, 0.13 * r), (0.18 * r, 0)], 6, [holes]))
        for e in (-1, 1):
            self.rod(M[:3, 3] + d * 0.22 * r + r * 0.26 * (e * M[:3, 0] + M[:3, 1]), M[:3, 3] + d * 0.22 * r - r * 0.26 * (e * M[:3, 0] + M[:3, 1]), 0.05 * r, MILK, 3)

    def rod(self, a, b, r, col, sides=5, key="cloth", r1=None):
        self.c.rod(a, b, r, col, sides, None, key, r1)

    def grin(self, o, r, x0, x1, top, low, col=INK, n=8, lift=0.12, back=False):
        """A mouth laid on a round face; top and low are functions of 0..1."""
        u = np.linspace(0, 1, n + 1); X = x0 + (x1 - x0) * u; P = [self.on(o, r, x, f(v), lift, back) for x, v in zip(X, u) for f in (top, lambda w: (top(w) + low(w)) / 2, low)]; I = [q for k in range(n) for j in (0, 1) for b in [3 * k + j] for q in ((b, b + 1, b + 4), (b, b + 4, b + 3))]
        V = np.array(P); f = np.cross(V[I[2][1]] - V[I[2][0]], V[I[2][2]] - V[I[2][0]]); I = np.array(I) if (f[2] > 0) != back else np.array(I)[:, ::-1]; self.add("cloth", mf.Mesh(V, I, np.tile([0, 0.1, -1.0 if back else 1.0], (len(V), 1)), np.zeros((len(V), 2))), col)

    def seam(self, pts, w=0.9, r=0.13, col=MILK):
        """Big careless stitches across a cut."""
        p = np.asarray(pts, float)
        for a, b in zip(p[:-1], p[1:]):
            self.rod(a, b, r * 0.7, INK, 3)
        for k in range(1, len(p) - 1):
            t = unit(p[k + 1] - p[k - 1]); s = unit(np.cross(t, unit(p[k] - p.mean(0) + [0, 0, 3.0]))); self.rod(p[k] - s * w / 2, p[k] + s * w / 2, r, col, 3)

    def limb(self, path, r, cols, step=1.6, sides=7, solid=True):
        """A stuffed striped tube."""
        q = ck.spline(path, step); n = len(q); rad = r if np.ndim(r) else [r, r]; g = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(rad)), rad)
        for k in range(n - 1):
            self.rod(q[k], q[k + 1], g[k], cols[k % len(cols)] if not callable(cols) else cols(k / (n - 1), k), sides, r1=g[k + 1])
        if solid:
            self.solid.append(mf.tube([tuple(v) for v in ck.spline(path, 4 * step)], float(np.mean(rad)), 4))
        return q

    def hang(self, up_to, tops):
        """Moves everything drawn since the start into the world and ties it to the bar above."""
        for k, rows in self.c.parts.items():
            for m in rows[self.mark.get(k, 0):]:
                m.P = np.float32((np.asarray(m.P, float) * self.size) @ self.R.T + self.t); m.N = np.float32(np.asarray(m.N, float) @ self.R.T)
        for m in self.solid:
            m.P = np.float32((np.asarray(m.P, float) * self.size) @ self.R.T + self.t); m.N = np.float32(np.asarray(m.N, float) @ self.R.T)
        self.c.s.add(mf.concat(self.solid), self.c.mat["cloth"], collide="mesh", visible=False)
        for p in tops:
            q = self.R @ (np.asarray(p, float) * self.size) + self.t; self.c.rod(q, [q[0], up_to, q[2]], 0.13, MIST, 4)


def bat(c, at, yaw, pitch, top):
    """One button for an eye, and hungry."""
    d = Doll(c, at, yaw, pitch); O, R = (0, 0, 0), (6.6, 7.2, 5.4); d.ball(O, R, CHERRY, 18, 11)
    d.button(d.on(O, R, 0, 2.7, 0.2), (0, 0.18, 1), 2.9, MILK); half = [(4.6, 3.4), (8.6, 9.6), (15.5, 11.2), (24.5, 8.2), (21.2, 3.0), (20.4, -3.4), (15.6, 0.2), (12.4, -5.4), (8.8, -0.8), (4.6, -4.4)]
    for e in (-1, 1):
        m = mf.extrude_xy([(e * x, y) for x, y in (half if e > 0 else half[::-1])], 0.9); m.P[:, 2] += np.float32(-0.5 + 0.016 * np.maximum(np.abs(m.P[:, 0]) - 5, 0) ** 2 - 1.2); m.recompute_normals(smooth=False) if hasattr(m, "recompute_normals") else None; d.add("cloth", m, WINE, solid=True); z = lambda x: -1.15 + 0.016 * max(abs(x) - 5, 0) ** 2  # noqa: E731
        for x, y in ((15.5, 11.2), (24.5, 8.2), (20.4, -3.4), (12.4, -5.4)):
            q = [np.array([e * (5.2 + (x - 5.2) * u), 1.6 + (y - 1.6) * u, 0]) for u in (0, 0.5, 1)]; [d.rod(a + [0, 0, z(a[0])], b + [0, 0, z(b[0])], 0.34, CHERRY, 5) for a, b in zip(q[:-1], q[1:])]
        for k in range(7):
            x = e * (7 + 2.3 * k); y = 8.0 + 2.2 * math.sin(k * 0.55) - 0.1 * k; d.rod([x - 0.5, y - 0.9, z(x) + 0.15], [x + 0.5, y + 0.5, z(x) + 0.15], 0.14, MILK, 3)
        d.add("cloth", spikes([[e * 3.4, 5.4, 0]], [[e * 0.35, 1, -0.05]], [6.2], [2.0], CHERRY, WINE, 7), solid=True); d.add("cloth", spikes([[e * 3.5, 6.0, 0.9]], [[e * 0.35, 1, 0.0]], [4.2], [1.2], PINK, PINK, 5)); d.limb([(e * 2.2, -6.4, 0.5), (e * 2.5, -9.4, 1.0), (e * 3.1, -10.6, 2.4)], [0.55, 0.45], [INK, INK], 1.4, 5, False)
    d.grin(O, R, -3.7, 3.7, lambda u: -1.7 - 1.3 * math.sin(math.pi * u), lambda u: -1.7 - 4.0 * math.sin(math.pi * u), INK, 8, 0.35)
    P = np.array([d.on(O, R, x, -1.75 - 1.3 * math.sin(math.pi * (x + 3.7) / 7.4), 0.5) for x in (-2.5, -1.4, 0.0, 1.4, 2.5)]); d.add("cloth", spikes(P, np.tile([0, -1.0, 0.05], (5, 1)), np.array([2.4, 1.2, 1.4, 1.2, 2.4]), 0.55, MILK, MILK, 5)); d.seam([d.on(O, R, 4.4 + 0.6 * math.sin(v), 4.2 - 1.3 * v, 0.1) for v in range(6)]); d.hang(top, [(0, 7, 0), (15.5, 11, 0.6), (-15.5, 11, 0.6)])


def cat(c, at, yaw, pitch, top):
    """It keeps a secret: the mouth is a zipper."""
    d = Doll(c, at, yaw, pitch); H, R = (0, 5.2, 1.2), (7.8, 6.4, 5.8); d.ball((0, -5.2, -0.4), (5.6, 7.6, 4.8), LILAC, 16, 9); d.ball(H, R, LILAC, 18, 10); d.ball((0, -5.6, 2.0), (3.9, 5.4, 3.4), MIST, 12, 7, solid=False)
    for e in (-1, 1):
        lean = 0.42 if e > 0 else 0.75; d.add("cloth", spikes([[e * 4.6, 9.4, 0.6]], [[e * lean, 1, -0.05]], [5.6 if e > 0 else 4.2], [2.7], LILAC, GRAPE, 4), solid=True); d.add("cloth", spikes([[e * 4.7, 9.9, 1.7]], [[e * lean, 1, 0]], [3.6], [1.6], PINK, PINK, 4))
        d.limb([(e * 4.4, -2.6, 1.0), (e * 7.0, -6.2, 2.0), (e * 7.6, -9.4, 3.2)], [1.7, 1.5, 1.9], [LILAC, LILAC, GRAPE], 1.7, 7); d.ball((e * 7.6, -9.8, 3.4), (2.0, 1.7, 2.0), GRAPE, 9, 6, solid=False); d.ball((e * 3.6, -15.3, 4.6), (2.1, 2.0, 1.6), GRAPE, 9, 6, solid=False); d.limb([(e * 2.8, -10.6, 0.6), (e * 3.4, -14.2, 1.8), (e * 3.6, -15.2, 4.2)], [2.0, 1.7, 2.0], [GRAPE, LILAC], 1.8, 7)
        for j in (-1, 0, 1):
            d.rod(d.on(H, R, e * 5.0, 4.0 + j * 0.7, 0.0), np.array([e * 11.4, 4.0 + j * 1.9, 5.4]), 0.10, INK, 3)
    d.button(d.on(H, R, -3.1, 7.2, 0.1), (-0.22, 0.12, 1), 2.1, BUTTER); q = d.on(H, R, 3.1, 7.2, 0.35); [d.rod(q + [-1.4, s * 1.4, 0], q + [1.4, -s * 1.4, 0], 0.30, INK, 5) for s in (-1, 1)]
    d.ball(d.on(H, R, 0, 5.2, 0.2), (0.95, 0.65, 0.6), CHERRY, 8, 5, solid=False); Y = lambda u: 2.9 - 0.9 * math.sin(math.pi * u); d.grin(H, R, -5.0, 5.0, lambda u: Y(u) + 0.55, lambda u: Y(u) - 0.55, INK, 10, 0.12)  # noqa: E731
    for k in range(17):
        u = (k + 0.5) / 17; p = d.on(H, R, -5.0 + 10.0 * u, Y(u), 0.30); d.rod(p + [0, 0.02 if k % 2 else -0.52, 0], p + [0, 0.52 if k % 2 else -0.02, 0], 0.17, BUTTER, 4, "paint")
    p = d.on(H, R, 5.0, Y(1.0), 0.45); d.rod(p, p + [0.7, -2.0, 0.1], 0.42, BUTTER, 4, "paint"); d.limb([(0, -10.5, -3.6), (-3.8, -13.2, -6.4), (-9.4, -10.6, -7.0), (-11.6, -4.6, -5.6), (-9.0, -0.4, -4.6)], [1.3, 1.2, 1.1, 0.9], [LILAC, INK], 1.7, 6)
    d.seam([(d.on((0, -5.6, 2.0), (3.9, 5.4, 3.4), 0.5 * math.sin(v * 1.7), -2.4 - 1.25 * v, 0.1)) for v in range(6)], 1.1); e = [np.array([6.6, 12.6, 1.4]), np.array([8.4, 11.0, 2.0]), np.array([8.8, 7.6, 2.4]), np.array([7.6, 7.0, 2.4]), np.array([6.9, 9.8, 2.2])]; [d.rod(a, b, 0.20, BUTTER, 5, "paint") for a, b in zip(e[:-1], e[1:])]; d.hang(top, [(0, 11.4, 0.6)])


def sheep(c, at, yaw, pitch, top):
    """Counted once too often."""
    d = Doll(c, at, yaw, pitch); r = np.random.default_rng(4); k = np.arange(17) + 0.5; y = 1 - 2 * k / 17; a = k * 2.39996; q = np.stack([np.sqrt(1 - y * y) * np.cos(a) * 6.0, y * 4.4, np.sqrt(1 - y * y) * np.sin(a) * 7.0 - 2.0], 1)
    for p in q:
        d.ball(p, (3.5, 3.3, 3.5), MILK, 9, 6, solid=False)
    d.solid.append(ball((0, 0, -2), (9.0, 10.0, 7.4), 10, 6, INK)); H, R = (0, 2.8, 8.6), (3.9, 4.8, 3.6); d.ball(H, R, "#efe2ff", 14, 9); d.ball((0, -0.6, 10.2), (2.6, 2.6, 2.4), "#efe2ff", 12, 7)
    for e in (-1, 1):
        d.add("paint", turned(d.on(H, R, e * 1.75, 3.9, 0.05), (e * 0.32, 0.1, 1), [(0, 1.45), (0.12, 1.3), (0.02, 0)], 10, [INK])); d.add("glow", turned(d.on(H, R, e * 1.75, 3.9, 0.30), (e * 0.32, 0.1, 1), [(0, 0.55), (0.05, 0)], 8, [CHERRY])); d.add("cloth", spikes([[e * 3.2, 4.2, 7.8]], [[e, -0.25, -0.1]], [4.4], [1.1], PLUM, PLUM, 5))
        d.rod(d.on(H, R, e * 0.42, 1.7, 0.75), d.on(H, R, e * 0.9, 0.9, 1.35), 0.32, INK, 4)
        for z in (-6.4, 2.4):
            d.limb([(e * 3.4, -5.6, z), (e * 3.8, -9.4, z + 0.3), (e * 3.9, -13.0, z + 0.9)], [1.05, 0.95, 1.1], lambda u, i: PLUM if u < 0.45 else (CHERRY, MILK)[i % 2], 1.35, 6); d.ball((e * 3.9, -13.6, z + 1.5), (1.4, 1.0, 2.0), INK, 8, 5, solid=False)
    G = (0, -0.6, 10.2); Q = (2.6, 2.6, 2.4); d.grin(G, Q, -1.9, 1.9, lambda u: -1.5, lambda u: -2.35, INK, 6, 0.08)
    for x in (-1.5, -0.9, -0.3, 0.3, 0.9, 1.5):
        p = d.on(G, Q, x, -1.55, 0.14); d.rod(p, p - UP * 0.72, 0.24, MILK, 4)
    b = np.linspace(-0.35, 1.9, 9); d.add("cloth", spikes([[0, 2.8 + 4.5 * math.cos(v), 8.6 - 3.4 * math.sin(v)] for v in b], [[0, math.cos(v) + 0.12, -math.sin(v) + 0.10] for v in b], 4.6 - 0.9 * np.abs(b - 0.6), 1.0, CHERRY, "#ff5a78", 5)); d.seam([(-3.4 + 0.2 * v, 5.4 - 1.0 * v, 11.2 + 0.25 * v) for v in range(4)], 0.8, 0.10, CHERRY); d.hang(top, [(0, 7.0, -4.0), (0, 7.0, 2.0)])


def spider(c, at, yaw, pitch, top):
    """Eight legs, eight socks, none of them washed."""
    d = Doll(c, at, yaw, pitch); d.ball((0, 1.8, -5.6), (7.2, 7.6, 7.2), BUTTER, 16, 10); H, R = (0, -0.6, 3.6), (5.6, 5.0, 4.6); d.ball(H, R, BUTTER, 16, 10)
    for y in (-1.6, 1.4, 4.4):                                                                # ink bands round the back
        g = math.sqrt(1 - ((y - 1.8) / 7.6) ** 2); a = np.linspace(math.pi * 0.95, math.pi * 2.05, 9); p = [np.array([7.32 * g * math.cos(v), y, -5.6 + 7.32 * g * math.sin(v)]) for v in a]; [d.rod(u, w, 0.62, INK, 5) for u, w in zip(p[:-1], p[1:])]
    for x, y, rr, col in ((-2.3, 1.2, 1.7, MILK), (2.3, 1.2, 1.7, MILK), (-4.4, 0.4, 0.75, CHERRY), (4.4, 0.4, 0.75, CHERRY), (-1.0, 3.4, 0.7, CHERRY), (1.2, 3.5, 0.9, CHERRY)):
        p = d.on(H, R, x, y, 0.05); d.button(p, (p - H) * [1, 0.6, 1.6], rr, col, n=12 if rr > 1 else 8)
    d.grin(H, R, -3.7, 3.7, lambda u: -1.7 - 0.5 * math.sin(math.pi * u), lambda u: -1.7 - 2.9 * math.sin(math.pi * u), INK, 8, 0.12)
    for k in range(6):
        x = -2.7 + 1.08 * k; u = (x + 3.7) / 7.4; p = d.on(H, R, x, -1.75 - 0.5 * math.sin(math.pi * u), 0.20); d.rod(p, p + [0, -(1.0 if k != 2 else 0.6), 0.05], 0.42, MILK, 4)
    for e in (-1, 1):
        for k, (z, f) in enumerate(((5.0, 0.75), (2.2, 0.25), (-0.4, -0.25), (-3.0, -0.8))):
            u = unit([e, 0, f]); o = np.array([e * 4.2, -0.6, z]); d.limb([o, o + u * 5.0 + UP * 5.4, o + u * 10.4 + UP * (3.0 - 0.5 * k), o + u * 12.2 - UP * (6.0 + 1.0 * (k % 2)), o + u * 13.4 - UP * (8.2 + 1.0 * (k % 2))], [0.80, 0.72, 0.9, 1.0], lambda w, i: INK if w < 0.52 else ((CHERRY, MILK), (GRAPE, PINK))[k % 2][i % 2], 1.9, 6, k % 2 == 0); d.ball(o + u * 13.5 - UP * (8.5 + 1.0 * (k % 2)), (1.25, 1.0, 1.25), INK, 7, 4, solid=False)
    d.seam([(0.8 * math.sin(v), 7.4 - 0.16 * v * v, -2.6 - 1.0 * v + 3.2) for v in range(5)], 1.2); d.hang(top, [(0, 9.2, -5.6), (0, 4.2, 3.6)])


def bunny(c, at, yaw, top):
    """Two heads, one heart, no agreement."""
    d = Doll(c, at, yaw); O, R = (0, 0, 0), (8.4, 9.4, 6.6); d.ball(O, R, PINK, 20, 12)
    for g in (-1, 1):
        d.ball((0, -1.4, g * 2.4), (5.6, 6.4, 4.8), MILK, 14, 8, solid=False); d.limb([(g * 6.6, 3.6, 0), (g * 10.4, 0.2, g * 1.6), (g * 11.6, -4.0, g * 3.4)], [2.2, 1.9, 2.4], [PINK], 2.4, 8); d.ball((g * 11.7, -4.4, g * 3.6), (2.5, 2.2, 2.4), MILK, 9, 6, solid=False); d.limb([(g * 3.8, -7.4, 0), (g * 5.0, -12.2, 0.2 * g), (g * 5.4, -14.8, g * 2.2)], [2.9, 2.5, 2.7], [PINK], 2.6, 8); d.ball((g * 5.5, -15.4, g * 3.6), (2.5, 2.9, 1.7), MILK, 10, 6, solid=False)
        H, Q = np.array([g * 6.2, 12.6, g * 0.8]), (6.2, 5.8, 5.4); lean = unit([g * 0.30, 1, 0]); d.ball(H, Q, PINK, 18, 10); E = lambda x, y, l=0.1: d.on(H, Q, H[0] + x, H[1] + y, l, g < 0)  # noqa: E731,E741
        for e in (-1, 1):
            root = H + lean * 4.6 + np.array([e * 2.6, 0, 0]); bent = e * g < 0; P = [root, root + lean * 5.0 + [e * 0.8, 0, 0], root + lean * (7.6 if bent else 10.2) + [e * (3.4 if bent else 1.4), 0, 0], root + lean * (5.2 if bent else 14.6) + [e * (6.4 if bent else 1.8), 0, g * 0.8]]; d.limb(P, [1.5, 1.9, 1.8, 0.9], [PINK], 1.9, 8); d.limb([p + [0, 0, g * 0.75] for p in P[:3]], [0.8, 1.2, 1.0], [CHERRY], 2.4, 6, False)
        q = E(-2.4 * g, 1.2); d.button(q, (-0.36 * g, 0.1, g), 1.75, BUTTER if g > 0 else MILK); q = E(2.4 * g, 1.2, 0.35); [d.rod(q + [-1.25, s * 1.25, 0], q + [1.25, -s * 1.25, 0], 0.27, INK, 5) for s in (-1, 1)]
        d.ball(E(0, -0.7, 0.2), (0.95, 0.65, 0.55), CHERRY, 8, 5, solid=False); d.grin(H, Q, H[0] - 2.9, H[0] + 2.9, lambda u: H[1] - 2.0 - 0.4 * math.sin(math.pi * u), lambda u: H[1] - 2.0 - 2.2 * math.sin(math.pi * u), INK, 8, 0.1, g < 0)
        for x in (-0.55, 0.55):
            p = E(x, -2.4, 0.3); d.rod(p, p - UP * 1.7, 0.60, MILK, 4)
        heart = [(2.6 * math.sin(t) ** 3, 0.165 * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))) for t in np.linspace(0, 2 * math.pi, 22, endpoint=False)]; m = mf.extrude_xy([(x - 1.6, y + 0.9) for x, y in heart], 0.9); m.move(0, 0, g * 7.2); d.add("cloth", m, CHERRY); d.seam([(-1.6 + 0.4 * math.sin(v * 2.0), 2.4 - 0.9 * v, g * 7.75) for v in range(5)], 1.0, 0.12, MILK)
    d.seam([(0.3 * math.sin(v * 2), 9.6 - 1.5 * v, 0.6 + 6.0 * math.sqrt(max(0, 1 - ((9.6 - 1.5 * v) / 9.8) ** 2))) for v in range(5)], 1.6, 0.16); d.hang(top, [(-6.2, 18.0, -0.8), (6.2, 18.0, 0.8)])


# ================================================================================================= the mobile and the crib
def mobile(c):
    s = c.s; Y = 94.0
    for yaw, L in ((45, 52), (135, 52), (225, 52), (315, 52), (0, 46), (90, 46), (180, 46), (270, 46)):
        a = math.radians(yaw); f = np.array([math.sin(a), 0, math.cos(a)]); o = np.array([0, Y, 0]); n = int(L / 4)
        for k in range(1, n):
            p, q = o + f * L * k / n + UP * 5.0 * math.sin(math.pi * k / n), o + f * L * (k + 1) / n + UP * 5.0 * math.sin(math.pi * (k + 1) / n); c.rod(p, q, 1.25, (CHERRY, MILK)[k % 2], 7, "box")
        c.B("paint", ball(o + f * L, 2.3, 9, 6, BUTTER), collider=ball(o + f * L, 2.3, 6, 4, INK))
    m = turned([0, Y - 3, 0], UP, [(0, 0), (0, 5.4), (2, 7.2), (8, 7.2), (10, 5.4), (13, 2.2), (17, 2.2), (17, 0)], 16, [INK, GRAPE, [CHERRY, MILK], GRAPE, GRAPE, BUTTER, BUTTER]); c.B("paint", m, solid="mesh")
    p = [np.array(q, float) for q in ((0, Y + 13, 0), (0, 132, 10), (0, 150, 70), (0, 146, 150), (0, 118, 214), (0, 92, 236))]; q = ck.spline(p, 9.0)
    for k, (u, v) in enumerate(zip(q[:-1], q[1:])):
        c.rod(u, v, 4.2, MILK if k % 4 else CHERRY, 9)
    bat(c, (-32.5, 47, 32.5), 300, 14, Y); bat_side = Y; spider(c, (32.5, 49, -32.5), 120, 14, bat_side); cat(c, (32.5, 50, 32.5), 40, 14, Y); sheep(c, (-32.5, 48, -32.5), 220, 14, Y); bunny(c, (0, 66, 0), 90, Y)
    star = [((2.4 if j % 2 == 0 else 1.05) * math.sin(math.pi * j / 5), (2.4 if j % 2 == 0 else 1.05) * math.cos(math.pi * j / 5)) for j in range(10)]; moon = [(2.4 * math.cos(t), 2.4 * math.sin(t)) for t in np.linspace(-2.2, 2.2, 10)] + [(-0.8 + 1.9 * math.cos(t), 1.9 * math.sin(t)) for t in np.linspace(1.9, -1.9, 8)]
    for k in range(12):
        a = math.radians(15 + 30 * k); rad = (24, 38, 17)[k % 3]; p = np.array([rad * math.sin(a), 78 - 7 * (k % 4), rad * math.cos(a)]); m = mf.extrude_xy(star if k % 3 else moon, 0.5).rotate(y=15 + 30 * k).move(*p); c.glow(m, BUTTER if k % 2 else MILK); c.rod(p + UP * 2, [p[0], Y + 1.0, p[2]], 0.09, MIST, 3)
    for k, (x, y, z) in enumerate(((20, 23, 0), (-20, 23, 0), (42, 31, 0), (-42, 31, 0), (0, 25, 22), (0, 25, -22), (0, 29, 41), (0, 29, -41))):
        block(c, np.array([x, y, z], float), 90 if z == 0 else 0, k, Y)


def block(c, p, yaw, k, top):
    """A wooden building block on a string, big enough to hide a jetpack behind."""
    col = (CHERRY, BUTTER, LILAC, MILK)[(k // 2) % 4]; w, h, d = 8.0, 4.2, 4.4; m = mf.box(w, h, d, bevel=0.22).move(0, -h / 2, 0).rotate(y=yaw).move(*p); c.B("paint", m, col); c.s._box_row(p, (w, h, d), frame(p, [math.sin(math.radians(yaw)), 0, math.cos(math.radians(yaw))])[:3, :3], "world", c.mat["paint"].name); a = math.radians(yaw); f = np.array([math.sin(a), 0, math.cos(a)])
    for g in (-1, 1):
        c.panel(p + f * g * (d / 2 + 0.04), f * g, 7.2, 3.6, (0, 3, 2, 1)[(k + (g > 0)) % 4], tint=1.0)
    c.panel(p - UP * (h / 2 + 0.04), -UP, 7.2, 3.6, 6 if k % 2 else 5); c.bead(p + UP * (h / 2 + 0.2), 0.7, BUTTER); c.rod(p + UP * h / 2, [p[0], top, p[2]], 0.14, MIST, 4)


def crib(c):
    """Far away and huge: bars, rail, a quilt for a floor, a bottle, blocks, somebody's cup. Nobody gets there."""
    X, Z, y0, y1 = 330.0, 262.0, -44.0, 104.0
    for x0, z0, x1, z1 in ((-X, Z, X, Z), (X, Z, X, -Z), (X, -Z, -X, -Z), (-X, -Z, -X, Z)):
        L = math.hypot(x1 - x0, z1 - z0); n = round(L / 58.0); a, b = np.array([x0, 0, z0]), np.array([x1, 0, z1])
        for k in range(1, n):
            p = a + (b - a) * k / n; c.rod(p + UP * y0, p + UP * y1, 5.4, MILK, 8); m = c.parts["paint"][-1]; m.C[:, :3] = np.where(m.P[:, 1:2] < 0, rgb("#a98af0"), rgb(MILK)); c.B("paint", ball(p + UP * (y1 - 34), (8.0, 8.0, 8.0), 10, 6, (CHERRY, LILAC, BUTTER)[k % 3])) if k % 2 else None
        c.rod(a + UP * y1, b + UP * y1, 9.5, MILK, 8); c.rod(a + UP * (y0 + 6), b + UP * (y0 + 6), 8.0, "#a98af0", 6); c.rod(a + UP * y0, a + UP * (y1 + 16), 12.0, CHERRY, 10); c.B("paint", ball(a + UP * (y1 + 28), 19.0, 14, 9, BUTTER))
    nx, nz = 9, 14; w, h = 2 * X / nx, 2 * Z / nz
    for i in range(nx):
        for j in range(nz):
            m = np.array([-X + (i + 0.5) * w, TABLE, -Z + (j + 0.5) * h])
            if (i * 3 + j) % 4 == 0:
                c.panel(m, UP, w, h, 5, tint=0.95)
            else:
                q = np.array([[m + [-w / 2, 0, -h / 2], m + [-w / 2, 0, h / 2], m + [w / 2, 0, h / 2], m + [w / 2, 0, -h / 2]]]); c.B("cloth", ck.quads_mesh(q, np.array([rgb((PINK, GRAPE, MIST, CHERRY, LILAC)[(i * 2 + j * 3) % 5])])))
    c.B("cloth", ball((-70, TABLE + 14, 196), (120, 46, 30), 20, 9, felt(MILK, 0.35)))                              # the pillow
    g = np.array([-212.0, TABLE, -40.0]); c.B("paint", turned(g, UP, [(0, 0), (0, 25), (4, 28), (66, 28), (78, 19), (80, 19)], 20, [MIST, MIST, "#fffaf2", "#fffaf2", MIST])); c.B("paint", turned(g, UP, [(78, 21), (92, 21), (92, 13), (98, 10), (106, 8.5), (113, 5), (115, 0)], 20, [CHERRY, CHERRY, BUTTER, BUTTER, BUTTER, "#ffc24a"]))   # the bottle
    for k in range(5):
        c.B("paint", turned(g, UP, [(12 + 11 * k, 28.4), (13.6 + 11 * k, 28.4)], 6, [GRAPE], a0=0.2 - (0.5 if k % 2 else 0.9), a1=0.2 + 0.1))
    for p, yaw, e, k in (((186, 0, -86), 24, 46, 0), ((228, 0, -52), -12, 40, 1), ((204, 46, -72), 52, 38, 3)):                      # building blocks
        a = math.radians(yaw); p = np.array(p, float) + UP * TABLE; c.B("paint", mf.box(e, e, e, bevel=1.4).rotate(y=yaw).move(*p), (LILAC, BUTTER, CHERRY)[k % 3])
        for q in range(4):
            f = np.array([math.sin(a + q * math.pi / 2), 0, math.cos(a + q * math.pi / 2)]); c.panel(p + UP * e / 2 + f * (e / 2 + 0.2), f, e * 0.88, e * 0.5, (k + q) % 4)
    q = np.array([176.0, TABLE, 96.0]); c.B("cloth", mf.box(74, 12, 60, bevel=1.2).rotate(y=12).move(*q), GRAPE); c.B("cloth", mf.box(64, 11, 54, bevel=1.2).rotate(y=-8).move(*(q + UP * 12)), CHERRY); cup = turned(q + UP * 23, UP, [(0, 0), (0, 12), (3, 13), (24, 18), (32, 18.5), (32, 17), (28, 16.6)], 24, [MILK, MILK, MILK, [CHERRY, MILK], MILK, MILK]); c.B("paint", cup); c.B("paint", turned(q + UP * 23, UP, [(28.2, 16.7), (28.2, 0)], 18, ["#fffaf2"])); c.B("paint", mf.tube([tuple(q + [17 + u, 23 + v, 0]) for u, v in ((-1, 27), (8, 28), (14, 20), (10, 9), (-3, 6))], 2.0, 7), CHERRY)


# ================================================================================================= walls
def gallery(c, a, b, y0, y1, facing, cells, k0=0, lift=0.04, seg=3, tint=1.0):
    """A row of pictures along a wall, each twice as wide as it is high."""
    a, b, f = np.asarray(a, float), np.asarray(b, float), unit(facing); h = y1 - y0; n = max(1, round(float(np.linalg.norm(b - a)) / (2 * h))); w = float(np.linalg.norm(b - a)) / n; u = unit(b - a)
    for k in range(n):
        c.panel(a + u * w * (k + 0.5) + UP * (y0 + y1) / 2 + f * lift, f, w, h, cells[(k + k0) % len(cells)], seg=seg, tint=tint)


def wallpaper(c):
    """Inside of the case: painted boards, a frieze of pictures at eye height, striped paper up to the rim. Under each lifted tray: what lives under the bed."""
    pics = [0, 3, 2, 6, 1, 4]; r = np.random.default_rng(9)
    for n, (a, b, f) in enumerate((((-W, D), (W, D), (0, 0, -1)), ((W, -D), (-W, -D), (0, 0, 1)), ((-W, -D), (-W, D), (1, 0, 0)), ((W, D), (W, -D), (-1, 0, 0)))):
        a, b, f = np.array([a[0], 0, a[1]], float), np.array([b[0], 0, b[1]], float), np.array(f, float); L = float(np.linalg.norm(b - a)); u = (b - a) / L; cut = 36.0 if n < 2 else 100.0      # where the lifted tray begins or ends
        low = (0.0, cut) if n < 2 else (cut, L); rest = (cut, L) if n < 2 else (0.0, cut); Q, C = [], []
        for k in range(int(L / 2.5)):
            p, q = a + u * k * 2.5, a + u * (k + 1) * 2.5; Q.append([p + f * 0.02, q + f * 0.02, q + f * 0.02 + UP * 1.6, p + f * 0.02 + UP * 1.6]); C.append(rgb((MILK, "#8a5fe6")[k % 2]))
        m = ck.quads_mesh(np.array(Q), np.array(C)); m.N[:] = np.float32(f); t = np.cross(m.P[m.I[0][1]] - m.P[m.I[0][0]], m.P[m.I[0][2]] - m.P[m.I[0][0]]); m.I = m.I if t @ f > 0 else m.I[:, ::-1]; c.B("paint", m)
        for y, h, d, col in ((1.55, 0.26, 0.20, CHERRY), (7.6, 0.30, 0.16, MILK), (RIM - 0.9, 0.55, 0.14, CHERRY)):
            e = (a + b) / 2 + f * d / 2 + UP * y; c.B("paint", mf.box(L if f[2] else d, h, d if f[2] else L).move(*e), col)
        at = lambda s: a + u * s  # noqa: E731
        gallery(c, at(rest[0]), at(rest[1]), 1.6, 7.6, f, pics, n * 2); gallery(c, at(rest[0]), at(rest[1]), 7.6, 13.0, f, [7], 0, seg=2); gallery(c, at(rest[0]), at(rest[1]), 13.0, 18.4, f, [7], 0, seg=2)
        gallery(c, at(low[0]), at(low[1]), 1.6, 7.0, f, [6], 0); gallery(c, at(low[0]), at(low[1]), 7.0, 12.4, f, [7], 0, seg=2, tint=0.8); gallery(c, at(low[0]), at(low[1]), 13.5, 18.4, f, pics, n + 3)
        for k in range(5):                                                                    # and they blink
            s = low[0] + (k + 0.5 + r.uniform(-0.25, 0.25)) * (low[1] - low[0]) / 5; o = at(s) + UP * r.uniform(7.6, 11.4) + f * 0.1; w = r.uniform(0.30, 0.62)
            for e in (-1, 1):
                p = o + u * e * w * 1.5; c.B("glow", turned(p, f, [(0, w), (0.05, 0)], 9, [(BUTTER, "#ff7a90", MILK)[k % 3]], squash=0.72)); c.B("paint", turned(p + f * 0.06, f, [(0, w * 0.42), (0.02, 0)], 6, [INK], squash=1.5))
        s = np.arange(4.0, L - 3, 12.0)
        for g, z in zip(s[:-1], s[1:]):
            if not low[0] - 6 < g < low[1]:
                c.bulbs(at(g) + f * 0.35 + UP * 8.1, at(z) + f * 0.35 + UP * 8.1, 1.1, [BUTTER, CHERRY, MILK, LILAC], 2.4, 0.15)
    for g in (-1, 1):                                                                         # the two partitions, both sides
        for z0, z1 in ((-74.8, -50.0), (-42.0, -5.2), (5.2, 42.0), (50.0, 74.8)):
            for e in (-1, 1):
                x = g * PART_X + e * 0.80; under = e == g and g * z0 < -24 * 1 and False; a, b = np.array([x, 0, z0]), np.array([x, 0, z1]); gallery(c, a, b, 1.0, 7.2, (e, 0, 0), [6] if under else [2, 0, 5, 3, 1, 4], int(z0) % 6 + e, seg=2)


def grin(c):
    """Each comb is a mouth: gums and teeth along its bed."""
    for g in (-1, 1):
        a = 0 if g > 0 else 180
        for k in range(26):
            x = -26.6 + 2.13 * k; h = 2.5 + 0.35 * math.sin(k * 2.3); col = BUTTER if k in (7, 18) else "#e8ddff" if k % 5 == 2 else MILK
            if k == 11:
                continue
            c.B("paint", mf.box(1.86, h, 0.30, bevel=0.14).move(x, 2.42, 30.80).rotate(y=a), col)
        c.B("paint", mf.box(57.4, 0.62, 0.42, bevel=0.16).move(0, 4.86, 30.76).rotate(y=a), CHERRY)


# ================================================================================================= toys on the floor
def crayon(c, p, yaw, k, L=6.4, r=0.62):
    a = math.radians(yaw); f = np.array([math.sin(a), 0, math.cos(a)]); col = (CHERRY, "#ffd81c", GRAPE, "#ff7a90", LILAC)[k % 5]; p = np.asarray(p, float) + UP * r - f * L / 2; m = turned(p, f, [(0, 0), (0, r), (0.5, r), (0.8, r), (L * .70, r), (L * .74, r), (L * .78, r), (L * .80, r * .82), (L * .97, r * .30), (L, 0)], 9, [WINE, col, INK, MILK if k % 2 else col, INK, col, col, col, col]); c.B("paint", m, solid="mesh")


def bricks(c, p, yaw, k):
    """Three studded bricks somebody will step on."""
    r = np.random.default_rng(k); y = 0.0; p = np.asarray(p, float)
    for j in range(2 + k % 2):
        w, h, d = (4.2, 1.5, 2.1); t = yaw + (0, 14, -22)[j]; a = math.radians(t); q = np.array([math.cos(a), 0, -math.sin(a)]); f = np.array([math.sin(a), 0, math.cos(a)]); o = p + UP * y + (q * r.uniform(-0.5, 0.5) if j else 0); col = (CHERRY, "#ffd81c", GRAPE, MILK, LILAC)[(k + 2 * j) % 5]; c.B("paint", mf.box(w, h, d, bevel=0.10).rotate(y=t).move(*o), col); c.s._box_row(o + UP * (h / 2 + 0.12), (w, h + 0.24, d), np.stack([q, UP, f], 1), "world", c.mat["paint"].name)
        for u in range(4) if j == 1 + k % 2 else ():
            for v in range(2):
                c.B("paint", turned(o + q * (u - 1.5) * 1.04 + f * (v - 0.5) * 1.04 + UP * (h - 0.02), UP, [(0, 0.34), (0.26, 0.34), (0.26, 0)], 7, [col, col]))
        y += h


def duck(c, p, yaw, k, h=1.25):
    """Bath duck, back from a concert."""
    a = math.radians(yaw); f = np.array([math.sin(a), 0, math.cos(a)]); q = np.array([math.cos(a), 0, -math.sin(a)]); p = np.asarray(p, float); hair = (CHERRY, GRAPE, INK)[k % 3]; at = lambda x, y, z: p + (q * x + UP * y + f * z) * h  # noqa: E731
    b = lambda o, r, n, m, col, d=UP: c.B("cloth", ball(o, np.array(r) * h, n, m, felt(col, 0.16), d=d, up=f))  # noqa: E731
    b(at(0, 0.95, 0), (1.18, 1.62, 1.0), 12, 7, "#ffe11c"); b(at(0, 2.45, 0.72), (0.90, 0.90, 0.86), 11, 7, "#ffe11c"); c.B("cloth", spikes([at(0, 1.35, -1.25)], [UP * 0.7 - f], [1.15 * h], [0.55 * h], "#ffe11c", "#ffe11c", 6))
    for g in (-1, 1):
        b(at(g * 1.06, 1.12, -0.12), (0.26, 0.86, 0.52), 8, 5, "#ffb40a"); c.B("paint", turned(at(g * 0.36, 2.62, 1.47), f + q * g * 0.25, [(0, 0.34 * h), (0.09 * h, 0.32 * h), (0.09 * h, 0)], 9, [INK, "#3b2a78"]))
    c.B("paint", mf.box(1.4 * h, 0.10 * h, 0.10 * h).rotate(y=yaw).move(*at(0, 2.72, 1.44)), INK); c.B("paint", mf.box(0.62 * h, 0.16 * h, 0.62 * h, bevel=0.05).rotate(y=yaw).move(*at(0, 2.10, 1.66)), CHERRY); v = np.linspace(-0.5, 1.5, 7)
    c.B("cloth", spikes([at(0, 2.45 + 0.80 * math.cos(w), 0.72 - 0.80 * math.sin(w)) for w in v], [UP * math.cos(w) - f * math.sin(w) for w in v], 0.95 * h, 0.17 * h, hair, hair, 4)); M = np.stack([q, UP, f], 1); c.s._box_row(at(0, 0.98, -0.05), np.array([2.0, 1.9, 2.8]) * h, M, "world", "coat_cloth_fabric"); c.s._box_row(at(0, 2.45, 0.75), np.array([1.4, 1.5, 1.5]) * h, M, "world", "coat_cloth_fabric")


def chatter(c, p, yaw, k, h=1.2):
    """Wind-up teeth on two shoes."""
    a = math.radians(yaw); f = np.array([math.sin(a), 0, math.cos(a)]); q = np.array([math.cos(a), 0, -math.sin(a)]); p = np.asarray(p, float); hinge = p + UP * 1.25 * h - f * 1.2 * h; M = frame((0, 0, 0), UP, f)
    for up in (0, 1):
        t = math.radians(-24 if up else 4); R = lambda v: hinge + (v - hinge) @ (np.eye(3) + math.sin(t) * (K := np.array([[0, -q[2], q[1]], [q[2], 0, -q[0]], [-q[1], q[0], 0]])) + (1 - math.cos(t)) * K @ K).T  # noqa: E731,B023
        o = p + UP * (1.42 if up else 0.46) * h; g = turned(o, UP, [(0, 0.95 * h), (0, 1.72 * h), (0.62 * h, 1.72 * h), (0.62 * h, 0.95 * h), (0, 0.95 * h)], 11, [CHERRY, CHERRY, CHERRY, WINE], a0=0.0, a1=math.pi, up=f); g.P = np.float32(np.array([R(v) for v in g.P.astype(float)])); g.recompute_normals(smooth=False); c.B("paint", g, None); lift = (-0.50 if up else 0.52) * h
        for j in range(7):
            b = math.pi * (j + 0.5) / 7; d = q * math.cos(b) + f * math.sin(b); w = mf.box(0.54 * h, 0.62 * h, 0.36 * h).rotate(y=math.degrees(math.atan2(d[0], d[2]))).move(*(o + d * 1.40 * h + UP * (lift + (0.0 if not up else 0.0)))); w.P = np.float32(np.array([R(v) for v in w.P.astype(float)])); c.B("paint", w, "#ffd81c" if j == 2 + k % 3 else MILK)
    for g in (-1, 1):
        c.B("cloth", ball(p + (q * 0.62 * g + UP * 0.26 + f * 0.55) * h, np.array([0.42, 0.78, 0.30]) * h, 9, 5, INK, up=f)); c.rod(p + (q * 0.62 * g + UP * 0.2) * h, p + (q * 0.62 * g + UP * 0.6) * h, 0.14 * h, BUTTER, 5)
    e = p + (q * 1.72 + UP * 0.8) * h; c.rod(p + (q * 1.2 + UP * 0.8) * h, e, 0.10 * h, BUTTER, 5); [c.B("paint", turned(e + f * 0.36 * s * h, q, [(-0.06 * h, 0), (-0.06 * h, 0.36 * h), (0.06 * h, 0.36 * h), (0.06 * h, 0)], 8, [BUTTER])) for s in (-1, 1)]; c.s._box_row(p + UP * 1.15 * h + f * 0.35 * h, np.array([3.3, 2.3, 3.0]) * h, np.stack([q, UP, f], 1), "world", c.mat["paint"].name)


def washing(c, a, b, sag=2.0, n=6, k0=0):
    """Baby socks and a bib with a skull stain, drying across the hall. Solid enough to hide behind."""
    P = c.cable(a, b, sag, 0.05, 14, rgb(INK)); u = unit((np.asarray(b, float) - a) * [1, 0, 1]); f = np.cross(u, UP)
    for k in range(n):
        o = P[int(len(P) * (k + 0.8) / (n + 0.6))] - UP * 0.1; cols = ((CHERRY, MILK), (GRAPE, PINK), (BUTTER, CHERRY), (MILK, LILAC))[(k + k0) % 4]; w, h = 1.25, 0.72
        for j in range(5):
            q = np.array([[o + u * (-w) - UP * j * h, o + u * w - UP * j * h, o + u * w - UP * (j + 1) * h, o + u * (-w) - UP * (j + 1) * h]]); m = ck.quads_mesh(q, np.array([rgb(cols[j % 2])])); m.N[:] = np.float32(f); c.B("cloth", m)
        foot = [(-w, -5 * h), (w, -5 * h), (w + 1.9, -5 * h - 0.5), (w + 2.5, -5 * h - 1.3), (w + 1.9, -5 * h - 2.0), (0, -5 * h - 2.0), (-w, -5 * h - 1.2)]; V = np.array([o + u * x + UP * y for x, y in foot]); m = mf.Mesh(V, np.array([(0, j, j + 1) for j in range(1, len(V) - 1)]), np.tile(f, (len(V), 1)), np.zeros((len(V), 2))); c.B("cloth", m, cols[1]); c.s._box_row(o - UP * 2.8 + u * 0.4, (3.2, 5.6, 0.16), np.stack([u, UP, np.cross(u, UP)], 1), "world", "coat_cloth_fabric")
        for g in (-0.8, 0.8):
            c.rod(o + u * g * w + UP * 0.35, o + u * g * w - UP * 0.35, 0.10, BUTTER, 4)


def bunting(c, a, b, sag, n, k0=0):
    P = c.cable(a, b, sag, 0.035, max(6, n // 2), rgb(INK)); L = np.linspace(0, len(P) - 1, n + 1); q = np.stack([np.interp(L, np.arange(len(P)), P[:, i]) for i in range(3)], 1)
    for k in range(n):
        o, e = q[k], q[k + 1]; m = (o + e) / 2; u = (e - o) * 0.42; V = np.array([m - u, m + u, m - UP * 1.15]); c.B("cloth", mf.Mesh(V, [[0, 1, 2]], None, np.zeros((3, 2))), (CHERRY, MILK, BUTTER, GRAPE, PINK)[(k + k0) % 5])


def dancer(c):
    """Mohawk, boots, spiked collar. SC and the numbers are those of build_dais_and_dancer()."""
    SC, H = 1.63, 2.2; y0 = H + 2.1; w = lambda x, y, z: np.array([x * SC, H + (y0 + y - H) * SC, z * SC])  # noqa: E731
    a = np.linspace(-0.75, 1.75, 11); P = [w(0, 15.3 + 1.12 * math.cos(v), 1.05 * math.sin(v)) for v in a]; c.B("cloth", spikes(P, [[0, math.cos(v) + 0.1, math.sin(v)] for v in a], (2.5 - 0.7 * np.abs(a - 0.2)) * SC, 0.34 * SC, CHERRY, "#ff6a86", 5), solid="mesh")
    a = np.arange(12) * math.pi / 6; c.B("paint", spikes([w(0.50 * math.sin(v), 13.55, 0.50 * math.cos(v)) for v in a], [[math.sin(v), 0.1, math.cos(v)] for v in a], 0.42 * SC, 0.10 * SC, BUTTER, BUTTER, 4)); c.B("paint", turned(w(0, 13.35, 0), UP, [(0, 0.56 * SC), (0.4 * SC, 0.56 * SC)], 14, [INK]))
    for o, d, toe in ((w(0, 2.7, 0), -UP, np.array([0, 0, -1.0])), (w(0.46, 12.35, 6.9), unit(w(0.5, 10.9, 8.6) - w(0.45, 12.8, 6.4)), unit([0, 0.75, 0.65]))):
        L = 2.75 * SC; r = SC; c.B("paint", turned(o, d, [(0, 0.30 * r), (0, 0.86 * r), (0.22 * r, 0.90 * r), (0.5 * r, 0.80 * r), (1.5 * r, 0.62 * r), (L, 0.66 * r), (L, 0)], 12, [INK, CHERRY, INK, "#3a2368", INK, INK], up=toe), solid="mesh"); e = o + d * (L - 0.34 * r); M = frame(e, toe, -d); m = mf.box(1.36 * r, 0.78 * r, 1.9 * r, bevel=0.22 * r).move(0, -0.39 * r, 0.55 * r); m.P = np.float32(m.P @ M[:3, :3].T + e); m.recompute_normals(smooth=False); c.B("paint", m, INK, solid="mesh"); m = mf.box(1.5 * r, 0.30 * r, 2.2 * r).move(0, -0.62 * r, 0.48 * r); m.P = np.float32(m.P @ M[:3, :3].T + e); m.recompute_normals(smooth=False); c.B("paint", m, MILK)
        for k in range(4):
            q = o + d * (0.75 + 0.42 * k) * r + toe * 0.76 * r; s = M[:3, 0] * 0.34 * r; c.rod(q - s, q + s + d * 0.2 * r, 0.06 * r, CHERRY, 4)


# ================================================================================================= all of it
def second_coat(s, MAT, LEGS, DRUMS, BARRELS):
    from mapforge.raycast import BVH
    LANE = os.path.join(ck.LANE, SLUG); out_dir = os.path.join(ck.HERE, "build", SLUG); os.makedirs(out_dir, exist_ok=True); r = np.random.default_rng(31)
    old = BVH(np.concatenate([(it.collider or it.mesh).P[(it.collider or it.mesh).I] for it in s.items if it.visible or it.collide == "mesh"]).astype(np.float32)); c = ck.Coat(s, mural=art.mural_material(mf), mural_cells=(2, 4)); c.mat["snowart"] = art.decal_material(mf)
    hoop0 = c.hoop; c.hoop = lambda p, d, R, color, seg=14, r=0.2, rim=INK: hoop0(p, d, R, color, seg, r, rgb(rim))  # noqa: E731
    ck.merge_variants(s, [(MAT[k], MAT["wood_white"]) for k in ("walnut", "satinwood")] + [(MAT[k], MAT["metal_white"]) for k in ("brass", "steel")] + [(q, MAT["velvet_white"]) for q in MAT["velvet"]] + [(MAT["pearl"], MAT["porcelain"])])
    for it in s.items:                                                                         # what glows by itself becomes one material
        for q, col in zip(MAT["gem"], ("#ff3f66", "#6f80ff")):
            if it.mat == s.material(q):
                it.mesh.C[:, :3] = np.float32(rgb(col) * (0.78 + 0.22 * it.mesh.N[:, 1:2])); it.mat = s.material(c.mat["glow"]); it.shadows = False
    for l in s.env.data["lights"]:
        q = np.asarray(l["color"][:3], float); l["color"][:3] = [float(v) for v in rgb("#ff7a90" if q[0] > q[2] else "#a99bff")]
    marks = [np.asarray(q["position"], float) for q in s.ffa + [w for v in s.teams.values() for w in v] + s.pads + s.stations + [s.warmup_pt]]; loot = [np.asarray(q["position"], float) for q in s.caches]; routes = [(np.asarray(q["start"], float), np.asarray(q["end"], float), q["width"]) for q in s.check_routes]
    shots = json.load(open(os.path.join(ck.LANE, "ranking", "shots", SLUG + ".json"))); view = [(np.asarray(q["position"], float), q["yaw"]) for q in shots["shots"]]; eyes = view + ck.eyes_of(s)

    def floor(x, z, y):
        """Height of the calm ground under a point at eye height y, or None."""
        t, tri, _, _ = old.intersect(np.array([[x, y, z]], float), np.array([[0, -1.0, 0]]), 6.0); return None if tri[0] < 0 else y - float(t[0])

    def free(x, z, y, rad, gap=6.6):
        if abs(x) > W - 1 - rad or abs(z) > D - 1 - rad or any(np.linalg.norm(np.array([x, y - 1, z]) - m) < gap + rad for m in marks) or any(np.linalg.norm(np.array([x, y - 1, z]) - m) < 3.4 + rad for m in loot):
            return None
        for a, b, w in routes:
            e = (b - a) * [1, 0, 1]; u = np.clip(((np.array([x, 0, z]) - a) * [1, 0, 1]) @ e / max(e @ e, 1e-6), 0, 1)
            if abs(a[1] - y) < 5 and np.linalg.norm((a + (b - a) * u - [x, 0, z])[[0, 2]]) < w / 2 + 0.9 + rad:
                return None
        h = [floor(x + rad * u, z + rad * v, y) for u, v in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1), (.7, .7), (-.7, .7), (.7, -.7), (-.7, -.7))]
        return None if None in h or max(h) - min(h) > 0.12 or min(abs(h[0]), abs(h[0] - DECK_Y)) > 0.1 else h[0]
    # ---- the old things in new clothes
    wallpaper(c); ck.wall_murals(c, eyes, {MAT["wood_white"]: "stone", MAT["iron"]: "sheet", MAT["metal_white"]: "sheet"}, stone=(5, 0, 2, 3), sheet=(1, 4, 2, 0), least=7, reach=60.0, min_w=2.6, min_h=0.85, max_w=26.0, tint=1.0, most=90, skip=[(*q["center"], 0.4) for q in s.scoreboards])
    for g, cell in ((-1, 0), (1, 0)):                                                          # the pocket mirror: whoever looks in, somebody else looks back
        a = np.linspace(0, 2 * math.pi, 29)[:-1]; q = np.concatenate([[[0, 0]], np.stack([np.cos(a), np.sin(a)], 1)]); V = np.array([44.5, 4.5, -21.8]) + np.stack([q[:, 0] * 3.72, q[:, 1] * 3.72, 0 * q[:, 0] + 0.25 * g], 1); I = np.array([(0, 1 + j, 1 + (j + 1) % 28) for j in range(28)]); I = I if g > 0 else I[:, ::-1]
        m = mf.Mesh(V, I, np.tile([0, 0, float(g)], (29, 1)), c.uv(cell, 0.5 + 0.25 * g * q[:, 0], 0.5 + 0.5 * q[:, 1]).reshape(-1, 2)); m.C[:, :3] = 0.95; c.parts.setdefault("mural", []).append(m)
    q = np.array([math.cos(math.radians(13)), 0, -math.sin(math.radians(13))]); w = np.array([-q[2], 0, q[0]])   # the long block beside the drum: a toy box with a picture on every side
    for g in (-1, 1):
        o = np.array([21.3284 * g, 0.60, 65.0966 * g])
        for e in (-1, 1):
            c.panel(o + q * e * 4.385, q * e, 1.72, 1.0, 0 if e * g < 0 else 3)
            for j in range(4):
                c.panel(o + q * (j - 1.5) * 2.08 + w * e * 1.03, w * e, 2.08, 1.04, (2, 1, 4, 5)[(j + (e > 0) + (g > 0)) % 4])
    for p in LEGS:                                                                             # bed posts, striped like candy
        for j in range(8):
            y = 12.38 * j / 8; c.B("paint", turned([p[0], y, p[2]], UP, [(0, 0.63), (12.38 / 8, 0.63)], 9, [[(CHERRY, MILK)[((q + j) // 3) % 2] for q in range(9)]]))
    for p in DRUMS:
        for j in range(16):
            cel(c, turned([-28 + 3.5 * j, p[1], p[2]], [1, 0, 0], [(0, 6.5), (3.5, 6.5)], 36, [[(CHERRY, MILK, MILK, GRAPE, MILK, MILK)[((q + 2 * j) // 3) % 6] for q in range(36)]]), (208.0, 40.0), dark=(0.68, 0.56, 0.94))
        c.B("paint", turned([-28, p[1], p[2]], [1, 0, 0], [(0, 6.3), (56, 6.3)], 12, [PLUM]))              # what throws the shadow
    for p in BARRELS:
        c.B("paint", turned([p[0], 0.48, p[2]], UP, [(0, 6.3), (1.0, 6.3), (7.9, 6.3), (8.9, 6.3)], 32, [BUTTER, [(CHERRY, CHERRY, MILK, MILK)[q % 4] for q in range(32)], BUTTER]))
    grin(c); dancer(c); a = np.linspace(0, 2 * math.pi, 49)                                      # a round rug under the dancer
    rug = np.array([[(q0 * math.sin(u), 0.05, q0 * math.cos(u)), (q1 * math.sin(u), 0.05, q1 * math.cos(u)), (q1 * math.sin(v), 0.05, q1 * math.cos(v)), (q0 * math.sin(v), 0.05, q0 * math.cos(v))] for q0, q1 in ((13.4, 17.2), (17.2, 23.0), (23.0, 24.2)) for u, v in zip(a[:-1], a[1:])]); cols = [rgb(q) for row in ([BUTTER, CHERRY], [GRAPE, GRAPE, MILK, MILK], [CHERRY, CHERRY]) for q in (row * 48)[:48]]; c.B("cloth", ck.quads_mesh(rug, np.array(cols)))
    # ---- drawings on the floor in front of every spawn
    b = BVH(np.concatenate([it.mesh.P[it.mesh.I] for it in s.items if it.visible] + [m.P[m.I] for m in c.parts["cloth"]]).astype(np.float32)); put = []
    for p, w in eyes:
        a = math.radians(w); f = np.array([math.sin(a), 0, math.cos(a)]); g = np.array([math.cos(a), 0, -math.sin(a)])
        for d, o in [(d, o) for d in (5.5, 7.0, 8.5, 10.5, 13.0) for o in (0, 2.0, -2.0, 3.6, -3.6)]:
            v = p + f * d + g * o
            if any(np.linalg.norm(v - q) < 8.5 for q in put):
                break
            if draped(c, b, v - UP * 0.4, w, 8.0, 4.0, (0, 4, 1, 3, 5, 2, 6, 4)[len(put) % 8], 4, 2, step=0.10, lift=0.045):
                put.append(v); break
            if draped(c, b, v - UP * 0.4, w, 5.2, 2.6, (3, 0, 2, 1)[len(put) % 4], 2, 1, step=0.10, lift=0.045):
                put.append(v); break
    print("  drawings on the floor: %d" % len(put))
    lanes = [(g * x, 1.65, g * z, 90.0 * g) for g in (-1, 1) for x in (81.5, 88.5, 95.5) for z in (-64, -30, -14, 4, 16, 34, 62)] + [(g * x, DECK_Y + 1.65, -g * z, 90.0 * g) for g in (-1, 1) for x in (97.5, 90.5, 83.5) for z in (34, 42, 56, 68)]
    hall = [(x, 1.65, z, r.uniform(0, 360)) for x in range(-62, 63, 11) for z in (-68, -62, -41, -26, -20, -10, 10, 20, 26, 41, 62, 68)]; hall = [hall[k] for k in r.permutation(len(hall))]
    for x, y, z, w in lanes + hall:                                                           # and wherever there is room for one more
        big = abs(x) < PART_X
        if len(put) < 84 and all(np.linalg.norm(np.array([x, y, z]) - q) > 10.0 for q in put) and draped(c, b, np.array([x, y - 0.4, z]), w, 8.0 if big else 7.2, 4.0 if big else 3.6, (4, 3, 6, 0, 5, 1, 2)[len(put) % 7], 3, 2, step=0.10, lift=0.045):
            put.append(np.array([x, y, z]))
    print("  with the lanes and the hall: %d" % len(put))
    n = 0                                                                                      # spilled milk
    for p, w in eyes:
        for g, d in ((26, 8), (-28, 11), (10, 17)):
            x, z = p[0] + d * math.sin(math.radians(w + g)), p[2] + d * math.cos(math.radians(w + g)); t = np.linspace(0, 2 * math.pi, 15)[:-1]; R = 1.7 * (1 + 0.22 * np.sin(2 * t + x) + 0.16 * np.sin(3 * t + z)); q = np.stack([x + 1.4 * R * np.cos(t), z + R * np.sin(t)], 1); h, tri, _, _ = b.intersect(np.array([[u, p[1], v] for u, v in q] + [[x, p[1], z]]), np.tile([0, -1.0, 0], (15, 1)), 6.0); y = p[1] - h
            if n < 24 and (tri >= 0).all() and np.ptp(y) < 0.08 and all(np.linalg.norm(np.array([x, p[1], z]) - q) > 5.5 for q in put):
                put.append(np.array([x, p[1], z])); pool(c, x, z, y.max() + 0.03, 1.7, 1.4, x, [(1.0, "#b79cf0", (0, 0)), (0.90, "#f3eaff", (0, 0)), (0.42, "#ffd3e2", (0.22, 0.20)), (0.26, "#fffaf2", (0.22, 0.20))]); n += 1
    print("  puddles: %d" % n)
    # ---- toys
    toys = [("crayon", 3.3, 12), ("bricks", 2.5, 12), ("duck", 2.1, 10), ("chatter", 2.3, 8)]; have = dict.fromkeys([t[0] for t in toys], 0); spots = []; make = dict(crayon=crayon, bricks=bricks, duck=duck, chatter=chatter); turn = 0
    for p, yaw in view + [(q[0], q[1]) for q in ck.eyes_of(s)]:
        a = math.radians(yaw); f = np.array([math.sin(a), 0, math.cos(a)]); q = np.array([math.cos(a), 0, -math.sin(a)]); got = 0
        for d, g in ((10, 4.5), (11, -5.0), (13, 7.5), (15, -3.5), (16, -9), (18, 4), (21, 10), (22, -7), (26, 2)):
            v = p + f * d + q * g; k = [t for t in toys[turn % 4:] + toys[:turn % 4] if have[t[0]] < t[2]]
            if not k or got == 2:
                break
            for name, rad, _ in k:
                y = free(v[0], v[2], p[1], rad) if all(math.hypot(v[0] - e[0], v[2] - e[1]) > 6.5 + rad / 2 for e in spots) else None
                if y is not None:
                    make[name](c, (v[0], y - 0.02, v[2]), yaw + 180 + r.uniform(-45, 45) if name != "crayon" else r.uniform(0, 360), have[name]); have[name] += 1; spots.append((v[0], v[2])); got += 1; turn += 1; break
    print("  toys:", have)
    # ---- lines across the room
    for g in (1, -1):
        washing(c, [-73.0 * g, 21.0, 28.4 * g], [-31.0 * g, 13.6, 50.0 * g], 1.6, 7, 0 if g > 0 else 2); bunting(c, [-69 * g, 9.9, -20 * g], [-28 * g, 8.8, -31.5 * g], 1.6, 22); bunting(c, [-69 * g, 9.9, 20 * g], [-28 * g, 8.8, 31.5 * g], 1.6, 22, 2); bunting(c, [-30 * g, 14.0, 58 * g], [-12 * g, 18.6, 74.4 * g], 1.4, 12, 1); bunting(c, [30 * g, 14.0, 58 * g], [10 * g, 18.6, 74.4 * g], 1.4, 12, 3); bunting(c, [48 * g, 21.4, 58.5 * g], [68.4 * g, 9.9, 30 * g], 2.4, 18, 1)
        c.bulbs([-69 * g, 10.2, 0], [-20 * g, 23.0, 0], 3.4, [BUTTER, MILK], 2.2, 0.20); c.bulbs([-69 * g, 9.9, -34 * g], [-69 * g, 9.9, -6 * g], 0.8, [CHERRY, BUTTER, LILAC], 2.0, 0.17); c.bulbs([-69 * g, 9.9, 6 * g], [-69 * g, 9.9, 24 * g], 0.8, [CHERRY, BUTTER, LILAC], 2.0, 0.17)
        for x, z, col in ((-88, 60, PINK), (-88, 38, LILAC)):
            c.lamp((x * g, 9.0, z * g), col, 9.0, 24.0)
        for x, y, z, col in ((-46, 7.5, 30, BUTTER), (0, 6.5, 26.5, PINK), (46, 7.5, 33, LILAC), (-20, 7, 66, BUTTER), (22, 7, 66, PINK), (-88, 8, -38, BUTTER)):
            c.lamp((x * g, y, z * g), col, 6.0, 18.0)
    mobile(c); crib(c)
    t = np.radians(np.arange(0, 360, 15)); c.line("ROUND AND ROUND", [(29 * math.sin(u), 45 + 5 * math.sin(2 * u), 29 * math.cos(u)) for u in t], CHERRY, 4.4, 26.0, 8, closed=True, r=0.24)
    c.line("SLEEPWALK", [(-101, 23, 60), (-84, 25, 48), (-64, 27, 36), (-44, 30, 21), (-22, 38, 8), (0, 41, 0), (22, 38, -8), (44, 30, -21), (64, 27, -36), (84, 25, -48), (101, 23, -60)], BUTTER, 4.4, 26.0, 8, first=8, r=0.24)
    c.line("TEETHING", [(84 * math.sin(u), 31 + 2.5 * math.cos(2 * u), 51 * math.cos(u)) for u in t], LILAC, 4.4, 34.0, 10, closed=True, r=0.24)
    if "--dry" in sys.argv:                                                                   # shapes only, seconds and little memory: counts and clearance
        for k, rows in sorted(c.parts.items()):
            print("  %-8s %6d" % (k, sum(m.nt for m in rows)))
        c.flush(tuple(c.parts)); print("  triangles:", sum(it.mesh.nt for it in s.items if it.visible)); by = {}
        for it in s.items:
            by[s.mats[it.mat].name] = by.get(s.mats[it.mat].name, 0) + it.mesh.nt * bool(it.visible)
        print("  ", sorted(by.items(), key=lambda q: -q[1])); print("clearance:", ck.clearance(c) or "PASS"); return
    c.flush(("paint", "cloth", "mural"))
    if "--no-ao" not in sys.argv:                                                             # shade between things is violet here
        rows = [it for it in s.items if it.visible]; before = [it.mesh.C[:, :3].copy() for it in rows]; s.bake_ao(rays=14, radius=3.2, strength=0.62, floor=0.45)
        for it, q in zip(rows, before):
            k = np.clip((it.mesh.C[:, :3] / np.maximum(q, 1e-4)).mean(1, keepdims=True), 0, 1); it.mesh.C[:, :3] = q * (k + (1 - k) * np.float32([0.62, 0.40, 0.86]))
    c.flush(("mirror", "snowart", "glow", "air")); bad = ck.clearance(c); print("clearance:", "PASS" if not bad else "\n  ".join(["FAIL"] + bad)); sky = os.path.join(out_dir, "panorama.jpg")
    if "--keep-sky" not in sys.argv or not os.path.exists(sky):
        art.paint_sky(sky)
    out, errors = ck.finish(s, SLUG, sky)
    from mapforge.mapdata import MapData
    for row in ck.line_check(c, MapData(out).collision_bvh()):
        print(" ", row)
    same = ck.only_added(os.path.join(LANE, "backup", "forge-lullaby.20261222_1900"), out)
    more = [dict(name="b0-over", position=[-92, 44, 66], yaw=126, pitch=6, fov=88), dict(name="b1-under", position=[-46, 6, 6], yaw=80, pitch=-38, fov=88), dict(name="b2-deck", position=[-97, 15.2, 44], yaw=112, pitch=-10, fov=88), dict(name="b3-dancer", position=[17, 24, -24], yaw=324, pitch=-4, fov=80), dict(name="b4-bunny", position=[46, 58, -6], yaw=278, pitch=-6, fov=80)]
    json.dump(dict(shots, shots=shots["shots"] + [dict(q, kind="view") for q in more]), open(os.path.join(LANE, "shots.json"), "w"))
    if "--look" in sys.argv:
        ck.previews(out, shots["shots"] + more, os.path.join(LANE, "proof", "look"), 800, 450, [a[7:] for a in sys.argv if a.startswith("--only=")] or None)
    if "--install" in sys.argv:
        if errors or bad or not same:
            sys.exit("not installed: the checks above failed")
        ck.install(out, SLUG)
