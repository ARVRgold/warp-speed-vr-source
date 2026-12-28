#!/usr/bin/env python3
"""THE HULL's fourth coat, outside: NIGHT WATCH. Runs build_hull.py with the second and third coat and prints the night round the ship (pictures: coat_hull4_art.py):

  the sky      paper clouds that open in scalloped rings round the moon, the fires of the works and the city in flat steps under them
  the sea      black, cut with long lens strokes; a path of bone cuts under the moon
  the yards    paved with the plates of dead ships; the dock floor carries the edges of the water that stood in it
  the ship     both sides are one fish, nose to tail, with its bones showing
  THE HERON    a night heron as high as a hill stands in the roads on two crane masts, a freighter crosswise in its beak

Nothing here has a collider; gameplay, gig places, boxes and collision come out of the old builder unchanged (compare_play.py).
  coat_hull4.py [--dry] [--check] [--look[=a,b]]        put.py installs"""
import json
import math
import os
import sys

import numpy as np

import coat_hull3 as c3
import coat_hull4_art as art
import coatbase_b as cb
from coatkit_b import mf, nz, rgb
from coatkit_c import unit
from coatshapes_c import ball, turned

SLUG = "hull"; HERE = cb.HERE; LANE = os.path.join(cb.LANE, SLUG); UP = np.array([0, 1.0, 0]); INK, BONE = art.INK, art.BONE; SEA = -2.0; TOTAL = 149900


def cross(m):
    return np.cross(m.P[m.I[:, 1]].astype(float) - m.P[m.I[:, 0]], m.P[m.I[:, 2]].astype(float) - m.P[m.I[:, 0]])


def orient(m, N=None):
    n = m.N[m.I].astype(float).mean(1) if N is None else np.asarray(N, float); f = (cross(m) * n).sum(1) * c3.WIND < 0; m.I[f] = m.I[f][:, ::-1]; return m


def mesh(P, I, N, uv=None, col=None):
    P, I = np.asarray(P, float), np.asarray(I); N = np.broadcast_to(np.asarray(N, float), P.shape).copy(); m = mf.Mesh(P, I, N, np.zeros((len(P), 2)) if uv is None else uv); m.C[:, :3] = np.float32(1.0 if col is None else col); return orient(m)


def put(S, m, key):
    t, b = cb.size_of([m]); S.t += t; S.b += b; S.s.add(m, S.MAT[key], collide=None, shadows=False, hung=True); return m


# ================================================================================================= the sea
REP = 12


def off(az, a0):
    return np.abs((np.asarray(az) - a0 + 180) % 360 - 180)


def inks(az, r):
    """The color of the strokes: green, bone under the moon, orange under the fires."""
    c = np.ones((len(az), 3)) * np.array([0.30, 0.92, 0.86]) * (0.60 + 0.30 * art.smooth(200, 900, r))[:, None]
    for (a0, hw, _), col in zip(art.FIRES, ([1.9, 0.72, 0.20],) * 3 + ([1.2, 0.42, 1.0],)):
        k = (np.exp(-(off(az, a0) / (0.75 * hw)) ** 2) * art.smooth(260, 1200, r) * 0.9)[:, None]; c = c * (1 - k) + np.array(col) * k
    k = (np.exp(-(off(az, 90) / 15.0) ** 2) * art.smooth(255, 420, r))[:, None]; return c * (1 - k) + np.array([1.75, 1.75, 1.45]) * k


def sea(S):
    it, = S.items("sea"); old = it.mesh; a = np.unique(np.concatenate([np.arange(0, 360, 6.0), [math.degrees(math.atan2(x, z)) % 360 for x in (-246, 246) for z in (-127, 127)]])); a = np.append(a, 360.0); n = len(a) - 1; s, c = np.sin(np.radians(a)), np.cos(np.radians(a)); box = np.minimum(246 / np.maximum(np.abs(s), 1e-6), 127 / np.maximum(np.abs(c), 1e-6))
    t = np.concatenate([[1.0], 1.10 * (19.0 / 1.10) ** np.linspace(0, 1, 13)]); T_, A = np.meshgrid(t, np.radians(a), indexing="ij"); k = art.smooth(1.0, 2.6, T_); R = T_ * (box[None] * (1 - k) + 200.0 * k); P = np.stack([R * np.sin(A), np.full(R.shape, SEA), R * np.cos(A)], -1).reshape(-1, 3); w = n + 1
    UV = np.stack([np.broadcast_to(a / 360 * REP / 2, T_.shape), REP / math.pi * (1 - T_ ** -0.5) / 0.5], -1).reshape(-1, 2); I = np.array([q for i in range(len(t) - 1) for j in range(n) for b in [i * w + j] for q in ((b, b + 1, b + w + 1), (b, b + w + 1, b + w))]); r = np.hypot(P[:, 0], P[:, 2]); I = I[np.argsort(-r[I].mean(1), kind="stable")]
    it.mesh = mesh(P, I, UP, UV, inks(np.degrees(np.arctan2(P[:, 0], P[:, 2])) % 360, r)); S.t += it.mesh.nt - old.nt; S.b += cb.size_of([it.mesh])[1] - cb.size_of([old])[1]
    q = np.random.default_rng(6); V, I, C = [], [], []                                        # the moon's path: loose cuts, closer together the farther out
    for k in range(96):
        x = 262 * (3100 / 262) ** ((k + q.uniform(0, 1)) / 96); z = q.normal(0, 1) * (26 + 0.045 * x); L, w_ = (7 + 0.050 * x) * q.uniform(0.5, 1.4), (0.9 + 0.016 * x) * q.uniform(0.6, 1.3); y = SEA + 0.10 + 0.0004 * x; i = len(V); V += [(x, y, z - L), (x + w_ * 0.5, y, z - L * 0.1), (x, y, z + L), (x - w_ * 0.5, y, z + L * 0.2)]; I += [(i, i + 1, i + 2), (i, i + 2, i + 3)]; C += [rgb("#f6efd2") if k % 4 else rgb("#9fd8b8")] * 4
    m = put(S, mesh(V, I, UP, None, np.array(C)), "glow"); print("  sea: %d triangles (was %d), moon path %d" % (it.mesh.nt, old.nt, m.nt))


# ================================================================================================= the ship's sides
def coarse(m, q):
    """A flat wall without a tear, in as few plates as the paint needs."""
    P = m.P.astype(float); x0, x1, y0, y1 = P[:, 0].min(), P[:, 0].max(), P[:, 1].min(), P[:, 1].max()
    if np.ptp(P[:, 2]) > 0.02 or x1 - x0 < 40:
        return None
    A = np.linalg.norm(cross(m), axis=1).sum() / 2
    if abs(A - (x1 - x0) * (y1 - y0)) > 0.02 * A:
        return None
    K = np.linalg.lstsq(np.column_stack([P[:, :2], np.ones(len(P))]), m.UV.astype(float), rcond=None)[0]; n = max(1, int(round((x1 - x0) / 17.0))); X, Y = np.meshgrid(np.linspace(x0, x1, n + 1), np.linspace(y0, y1, 3), indexing="ij"); V = np.stack([X.ravel(), Y.ravel(), np.full(X.size, P[0, 2])], 1); I = np.array([t for i in range(n) for j in range(2) for b in [i * 3 + j] for t in ((b, b + 3, b + 4), (b, b + 4, b + 1))]); r = mesh(V, I, (0, 0, q), np.column_stack([V[:, :2], np.ones(len(V))]) @ K, np.median(m.C[:, :3], 0)); r.tags = m.tags; return r


def sides(S):
    """The plates that stood for bones go, the fish is cut into the hull itself."""
    gone = 0
    for it in S.items("iron"):
        m = it.mesh; T = m.P[m.I]; c = T.mean(1); z = np.abs(T[:, :, 2]); k = (z.min(1) > 23.94) & (z.max(1) < 24.6) & (c[:, 0] > -140) & (c[:, 0] < 108.5) & (c[:, 1] > 1.4) & (c[:, 1] < 17.2) & (np.abs(m.C[m.I][:, :, :3].mean(1) - np.array([0.96, 0.91, 0.76])).max(1) < 0.05)
        if k.any():
            gone += int(k.sum()); S.swap(it, m.select(~k))
    for it in S.items("glow"):
        m = it.mesh; c = m.P[m.I].mean(1); k = (np.abs(np.abs(c[:, 2]) - 24.46) < 0.15) & (np.abs(c[:, 0] + 126.5) < 1.6) & (np.abs(c[:, 1] - 12.0) < 1.6)
        if k.any():
            gone += int(k.sum()); S.swap(it, m.select(~k))
    a = b = 0
    for it in S.items("hull"):
        for q in (-1, 1):
            m = it.mesh; c, n = c3.mids(m); k = (n[:, 2] * q > 0.75) & (c[:, 2] * q > 17.5) & (c[:, 2] * q < 24.1) & (c[:, 0] > -150.05) & (c[:, 0] < 165.05) & (c[:, 1] > -8.5) & (c[:, 1] < 18.05)
            if k.sum() > 20:
                w = coarse(m, q) if k.all() else None; m, k = (w, np.ones(w.nt, bool)) if w is not None else (m, k)
                m, x, y = c3.tattoo(m, k, lambda P: P[:, [0, 1]], art.fish({-1: -96.0, 1: 12.0}[q]), lambda col: S.ink("hull", col, 0.95), 0.35); S.swap(it, m); a += x; b += y
    print("  fish: %d plates and eyes off, %d -> %d triangles on the sides" % (gone, a, b))


# ================================================================================================= the heron
class Giant(object):
    """Built in its own space: x to the right for whoever stands in the yard, y up, z toward them."""
    def __init__(self, at, look, scale=1.0):
        f = np.asarray(look, float) - np.asarray(at, float); f[1] = 0; f = unit(f); self.o, self.k = np.asarray(at, float), scale; self.M = np.stack([np.cross(UP, -f), UP, f], 1); self.glow, self.ink = [], []; self.L = unit([-0.75, 0.55, 0.30])

    def world(self, m):
        r = mf.Mesh(self.o + (m.P.astype(float) * self.k) @ self.M.T, m.I.copy(), m.N.astype(float) @ self.M.T, m.UV); r.C[:] = m.C; return orient(r)

    def solid(self, m, line=2.0, dark=(0.40, 0.50, 0.60), mid=(0.72, 0.80, 0.84), cut=(-0.05, 0.40)):
        """A body in three flat tones with an ink line round it."""
        if line:
            h = mf.Mesh(m.P + m.N * line, m.I.copy(), m.N, m.UV * 0); h = self.world(h); h.I = h.I[:, ::-1].copy(); h.C[:, :3] = np.float32(rgb(INK)); self.ink.append(h)
        r = mf.Mesh(m.P[m.I].reshape(-1, 3), np.arange(3 * m.nt).reshape(-1, 3), m.N[m.I].reshape(-1, 3), np.zeros((3 * m.nt, 2))); r.C[:] = m.C[m.I].reshape(-1, 4); k = unit(m.N[m.I].astype(float).mean(1)) @ self.L; r.C[:, :3] *= np.float32(np.repeat(np.array([dark, mid, (1, 1, 1)])[(k > cut[0]).astype(int) + (k > cut[1])], 3, 0)); self.glow.append(self.world(r)); return m

    def sheet(self, P, col, z, line=0.0):
        """A flat piece of paper that looks at the yard, with a black edge."""
        P = art.arr(P); P = P if art.a3.area(P) > 0 else P[::-1]
        if line:
            self.sheet(art.grow(P, line), INK, z - 0.6)
        c = P.mean(0); V = np.column_stack([np.concatenate([[c], P]), np.full(len(P) + 1, z)]); k = len(P); m = mf.Mesh(V, np.array([(0, 1 + i, 1 + (i + 1) % k) for i in range(k)]), np.tile([0, 0, 1.0], (k + 1, 1)), np.zeros((k + 1, 2))); m.C[:, :3] = np.float32(rgb(col)); self.glow.append(self.world(m))

    def bar(self, a, b, w, col, z):
        a, b = np.array(a, float), np.array(b, float); d = unit(b - a); n = np.array([-d[1], d[0]]) * w / 2; self.sheet([a - n, b - n, b + n, a + n], col, z)

    def tube(self, P, R, cols, n=8, line=2.0, k=3):
        """A thick bent pipe through P; cols go along it."""
        P = np.asarray(mf.catmull_rom([tuple(p) for p in P], k)); s = np.linspace(0, len(R) - 1, len(P)); R = np.interp(s, np.arange(len(R)), R); d = np.gradient(P, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True); a = np.arange(n) * 2 * math.pi / n; ez = np.array([0, 0, 1.0]); V, N = [], []
        for p, q, r in zip(P, d, R):
            u = unit(np.cross(ez, q)); w = np.cross(q, u); e = np.outer(np.cos(a), u) + np.outer(np.sin(a), w); V.append(p + e * r); N.append(e)
        m_ = len(P); I = np.array([t for i in range(m_ - 1) for j in range(n) for x, y in [(i * n + j, i * n + (j + 1) % n)] for t in ((x, y, y + n), (x, y + n, x + n))]); m = mf.Mesh(np.concatenate(V), I, np.concatenate(N), np.zeros((m_ * n, 2))); T = m.P[m.I]; f = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); w = (f * m.N[m.I].mean(1)).sum(1) < 0; m.I[w] = m.I[w][:, ::-1]
        r = mf.Mesh(m.P[m.I].reshape(-1, 3), np.arange(3 * m.nt).reshape(-1, 3), m.N[m.I].reshape(-1, 3), np.zeros((3 * m.nt, 2))); c = np.array([rgb(cols[int(i * len(cols) / (m_ - 1))]) for i in range(m_ - 1)]); r.C[:, :3] = np.float32(np.repeat(np.repeat(c, 2 * n, 0), 3, 0)); return self.solid(r, line)

    def done(self, S):
        g, h = c3.weld(mf.concat(self.glow)), c3.weld(mf.concat(self.ink)); put(S, g, "glow"); put(S, h, "ink"); return g.nt + h.nt


def heron(S, at=(455.0, SEA - 3.0, -345.0), look=(-20.0, 0, 20.0), scale=1.0):
    """THE NIGHT HERON. Looks left, toward the moon."""
    g = Giant(at, look, scale); PALE, SHADE, NAVY, BLUE, PINK, HOT, RED = "#e4e2c6", "#9cc4ae", "#1b2a4e", "#2e4f86", "#ff3f86", "#ff8a1e", "#d8351f"

    def mast(x0, y0, x1, y1, w0, w1, z, n):
        """A crane's mast as a leg: two rails and a zigzag, red and white by turns, a second one behind it."""
        a, b = np.array([x0, y0], float), np.array([x1, y1], float); d = unit(b - a); s = np.array([d[1], -d[0]]); f = lambda t, q: a + (b - a) * t + s * q * (w0 + (w1 - w0) * t) / 2  # noqa: E731
        for zz, dim in ((z - w0 * 0.8, 1), (z, 0)):
            for k in range(n):
                c = (RED, PALE)[k % 2] if not dim else ("#6a1c1a", "#6c7a74")[k % 2]; t0, t1 = k / n, (k + 1) / n
                if not dim:
                    for q in (-1, 1):
                        self_ = f(t0, q); g.bar(self_, f(t1, q), 5.4, INK, zz - 0.8)
                for q in (-1, 1):
                    g.bar(f(t0, q), f(t1, q), 2.7, c, zz)
                g.bar(f(t0, -1 if k % 2 else 1), f(t1, 1 if k % 2 else -1), 1.7, c, zz - 0.3); g.bar(f(t1, -1), f(t1, 1), 1.7, c, zz - 0.3)
    for (x, z, kx, hx) in ((34, 14, 44, 30), (-14, -8, -2, 12)):
        mast(x, -1, kx, 60, 9.5, 8.0, z, 7); mast(kx, 60, hx, 122, 8.5, 12.0, z, 6); g.solid(ball((kx, 60, z), (8.0, 8.0, 8.0), 8, 5, HOT), 1.6)
        for q, L in ((-1, 30), (-0.35, 34), (0.5, 26)):                                       # toes, half under water
            g.sheet([(x - 3, -0.5), (x + q * L, -1.5), (x + q * L * 0.9, 2.0), (x + 3, 7)], RED, z + 4, 1.4)
        for w, h, c in ((46, 3.0, BONE), (30, 1.8, "#58c8ac")):                               # rings on the water
            for q in (-1, 1):
                g.sheet([(x + q * w * 0.45, -0.6), (x + q * w * 0.9, 0.2), (x + q * w * 1.5, -0.4), (x + q * w * 0.95, -0.6 + 0.1 * h)], c, z + 16)
    # tail, body, wing
    for k, (dx, dy, c) in enumerate(((0, 0, NAVY), (-6, -9, BLUE), (-14, -16, NAVY))):
        g.sheet([(74 + dx, 140 + dy), (118 + dx, 116 + dy), (129 + dx, 101 + dy), (112 + dx, 103 + dy), (66 + dx, 120 + dy)], c, -2 + 2 * k, 1.8)
    body = ball((26, 140, 0), (30.0, 27.0, 66.0), 14, 9, lambda q: np.where((q[:, 1] < -0.05)[:, None], rgb(PALE), np.where((q[:, 1] < 0.45)[:, None], rgb(SHADE), rgb(BLUE))), d=(-0.88, 0.40, 0)); g.solid(body, 2.4)

    def feather(x, y, L, w, ang, c, z, vane=None):
        d = np.array([math.cos(ang), math.sin(ang)]); s = np.array([-d[1], d[0]]); p = np.array([x, y], float); P = [p - s * w * 0.42, p + d * L * 0.55 - s * w * 0.56, p + d * L * 0.86 - s * w * 0.40, p + d * L, p + d * L * 0.84 + s * w * 0.44, p + d * L * 0.5 + s * w * 0.52, p + s * w * 0.42]; g.sheet(P, c, z, 1.3)
        if vane:
            g.sheet([p + d * L * 0.12 - s * 0.7, p + d * L * 0.88, p + d * L * 0.12 + s * 0.7], vane, z + 0.5)
    for row, (n, x0, y0, x1, y1, L, w, c, v, z) in enumerate(((6, 30, 124, 84, 116, 54, 15, NAVY, "#5f86c0", 33), (6, 10, 134, 74, 128, 40, 15, BLUE, None, 36), (5, 0, 148, 58, 141, 30, 16, "#2f8f86", None, 39), (4, -4, 160, 38, 156, 24, 16, "#7cc6a4", None, 42))):
        for i in range(n):
            t = i / (n - 1); feather(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, L * (0.72 + 0.34 * t), w, math.radians(-62 + 34 * t), c, z + 0.9 * (n - i) * 0.2, v)
    # chest plumes, neck, head
    for i in range(5):
        x, y = -34 + 7 * i, 137 - 4.4 * i; g.sheet([(x - 5, y + 14), (x + 5, y + 10), (x + 3 + i, y - 20 - 3 * (i % 2)), (x - 1, y - 8)], PALE if i % 2 else "#c9d6ba", 25 - i, 1.2)
    g.tube([(-14, 146, 0), (-40, 154, 0), (-56, 172, 0), (-50, 192, 0), (-33, 205, 0), (-27, 221, 0), (-38, 234, 0)], [23, 19, 14.5, 12, 11, 11, 12], [PALE, SHADE, PALE, PALE, SHADE, PALE], 9)
    for k, (x, y) in enumerate(((-59, 167), (-61, 177), (-56, 188), (-44, 199), (-34, 209))):  # dark strokes down the throat
        g.sheet([(x - 1, y + 6), (x + 5, y + 2), (x + 2, y - 7), (x - 1.5, y - 2)], NAVY, 14.5)
    g.solid(ball((-46, 240, 0), (15.0, 14.0, 23.0), 12, 7, lambda q: np.where((q[:, 1] > 0.12)[:, None], rgb(NAVY), rgb(PALE)), d=(-0.98, 0.10, 0)), 2.2)
    for k, (x1, y1, w, c) in enumerate(((22, 266, 6.0, PINK), (34, 247, 6.5, HOT), (30, 226, 5.5, PINK), (6, 279, 6.0, HOT), (-14, 284, 6.5, PINK), (-34, 282, 6.0, HOT))):  # the crest of a punk
        x0, y0 = (-28, 247 - 3 * k) if k < 3 else (-32 - 8 * (k - 3), 252); d = unit(np.array([x1 - x0, y1 - y0], float)); s = np.array([-d[1], d[0]]); m = np.array([x0, y0]) + (np.array([x1, y1]) - (x0, y0)) * 0.55 + s * (-6 if k < 3 else 2); g.sheet([np.array([x0, y0]) - s * w, m - s * w * 0.75, (x1, y1), m + s * w * 0.75, np.array([x0, y0]) + s * w], c, 3 - 3 * k, 1.5)
    # the beak and what is in it: a freighter, held by the middle
    tip = np.array([-150.0, 224.0]); g.sheet([(-60, 249), (-84, 246), (-126, 237), tip + (0, 6), (-122, 230), (-84, 233), (-58, 238)], "#26324a", 6, 1.8); g.sheet([(-60, 233), (-86, 225), (-124, 217), tip + (6, -6), (-120, 213), (-82, 216), (-58, 224)], "#3a4a66", 4, 1.8); g.sheet([(-62, 245), (-84, 242), (-118, 235.5), (-84, 239)], "#8fb4c8", 7)
    c, a = np.array([-112.0, 225.0]), math.radians(62); ax, ay = np.array([math.cos(a), math.sin(a)]), np.array([-math.sin(a), math.cos(a)]); F = lambda P: [c + p[0] * ax + p[1] * ay for p in P]  # noqa: E731
    g.sheet(F([(-50, 9), (-56, 13), (-46, -7), (-38, -10), (38, -10), (44, -4), (47, 10)]), "#8e2219", 13, 1.8); g.sheet(F([(-52, 2), (-56, 13), (-50, 9), (47, 10), (45, 2)]), "#22263a", 14); g.sheet(F([(-49.6, 1.2), (-50.4, 3.4), (45.6, 3.4), (45.1, 1.2)]), BONE, 14.6)
    g.sheet(F([(24, 10), (24, 26), (42, 26), (42, 10)]), BONE, 12.5, 1.6); g.sheet(F([(29, 26), (30, 39), (37, 39), (38, 26)]), HOT, 12, 1.5); g.sheet(F([(29.6, 32), (29.9, 36), (37.2, 36), (37.6, 32)]), INK, 12.6)
    for k in range(4):
        g.sheet(F([(25.8 + 4 * k, 18), (28.2 + 4 * k, 18), (28.2 + 4 * k, 21), (25.8 + 4 * k, 21)]), "#ffd04a", 13.2)
    for k, cc in enumerate((HOT, "#2f8f86", PINK, "#ffc42e", "#2f8f86")):                     # boxes, some already on their way down
        x = 16 - 11 * k; g.sheet(F([(x, 10), (x, 17), (x + 9, 17), (x + 9, 10)]), cc, 12.2, 1.2)
    for (x, y, t, cc) in ((-158, 176, 0.5, HOT), (-141, 148, -0.7, PINK), (-163, 118, 1.2, "#ffc42e")):
        u = np.array([math.cos(t), math.sin(t)]); v = np.array([-u[1], u[0]]); o = np.array([x, y], float); g.sheet([o - u * 5 - v * 3.4, o + u * 5 - v * 3.4, o + u * 5 + v * 3.4, o - u * 5 + v * 3.4], cc, 12, 1.2)
    e = F([(-41, 5.2)])[0]                                                                    # a dead eye on the bow
    for q in (1, -1):
        d = np.array([math.cos(a + q * 0.8), math.sin(a + q * 0.8)]) * 4.6; g.bar(e - d, e + d, 1.9, BONE, 15.4)
    # its eye
    g.sheet(art.oval(-55, 243.5, 7.6, 7.2, 14), INK, 15.8); g.sheet(art.oval(-55, 243.5, 6.0, 5.6, 14), "#ff4a1e", 16.3); g.sheet(art.oval(-56, 243.5, 2.3, 3.6, 10), INK, 16.8); g.sheet(art.oval(-57.6, 245.4, 1.1, 1.1, 6), BONE, 17.2); g.sheet([(-65, 247), (-46, 253.5), (-45, 250), (-64, 244)], INK, 17.0)
    n = g.done(S)
    for (x, y, z) in ((44, 60, 14), (-2, 60, -8)):                                            # the red lamps every crane mast has
        p = g.o + g.M @ np.array([x, y + 10, z + 9.0]) * g.k; S.G["glow"](S.G["octa"](p, 2.4), rgb("#ff3a20")); S.G["halo"](p, 17.0, rgb("#ff3a20"), 0.5)
    print("  heron: %d triangles at %s" % (n, np.round(g.o)))


# ================================================================================================= into the scene
def outside(S):
    n = 0; cx, _, cz = S.G["VAULT"]
    for it in S.items("tide", "paint"):                                      # the stencils on the yards and the dock floor make room for the plates: two pictures on one floor are none
        T = it.mesh.P[it.mesh.I].astype(float); c = T.mean(1); k = (np.ptp(T[:, :, 1], axis=1) < 0.02) & ~((np.abs(c[:, 0] - cx) < 12) & (np.abs(c[:, 2] - cz) < 10)) & (((c[:, 1] > 0.005) & (c[:, 1] < 0.038) & ((np.abs(np.abs(c[:, 2]) - S.G["DU"] - 1.5) > 0.7) | (np.abs(c[:, 1] - 0.03) > 0.002))) | ((c[:, 1] > -17.995) & (c[:, 1] < -17.94)))
        if k.any() and it.collide is None:
            n += int(k.sum()); S.swap(it, it.mesh.select(~k))
    print("  stencils lifted from the yards and the dock floor: %d triangles" % n); sides(S); c3.lean(S, 20.0, ("hull",)); sea(S); heron(S)


def coat(G):
    M = G["MAT"]; tg = G["tg"]; tg.GENERATORS.update(hull4_sea=art.sea, hull4_plates=art.plates, hull4_slab=art.slab, hull4_pressed=art.pressed, hull4_moon=art.moon, hull4_side=c3.rm.plate); rev = cb.hashlib.sha1(open(art.__file__, "rb").read()).hexdigest()[:10]; G["paint_sky"] = lambda path, W=2048, H=1024: art.sky(path, (G["MOON_AZ"], G["MOON_EL"]), W, H)
    M["ink"] = mf.Material("ink_line_far", unshaded=True, tint="#ffffff"); G["UNLIT"] = tuple(G["UNLIT"]) + ("ink",); real = c3.c1.coat

    def second(G_):                                                           # after the second coat has set its own pictures, before the third one measures them
        real(G_); old = {k: np.asarray(M[k].mean_albedo()[:3], float) for k in ("slab", "dirt", "hull", "scrap")}
        for k, gen, tile, size in (("slab", "hull4_slab", 30.0, 1024), ("dirt", "hull4_plates", 26.0, 1024), ("scrap", "hull4_pressed", 4.4, 512), ("hull", "hull4_side", 15.0, 512)):
            M[k].gen, M[k].params, M[k].tile, M[k].size, M[k]._tex = gen, dict(rev=rev), tile, size, None
        M["sea"].gen, M["sea"].params, M["sea"].unshaded, M["sea"].normal, M["sea"].tile, M["sea"]._tex = "hull4_sea", dict(rev=rev), True, 0.0, 1.0, None; M["moon"].gen, M["moon"].params, M["moon"]._tex = "hull4_moon", dict(rev=rev), None
        k = old["hull"] / np.asarray(M["hull"].mean_albedo()[:3], float); print("  drawn side plate: corners x %s; ground %s" % (np.round(k, 2), {q: np.round(v, 2) for q, v in old.items()}))
        for it in G["s"].items:
            if it.visible and G["s"].mats[it.mat] is M["hull"]:
                it.mesh.C[:, :3] = np.float32(it.mesh.C[:, :3] * k)
            if it.visible and G["s"].mats[it.mat] in (M["dirt"], M["slab"]):  # the ground has its own inks: only the lamps color it now
                it.mesh.C[:, :3] = np.float32(1.55 if G["s"].mats[it.mat] is M["dirt"] else 1.25)
    c3.c1.coat = second; c3.TOTAL = TOTAL; c3.EXTRA = (("iron", 9.0), ("scrap", 8.0), ("roof", 9.0), ("ply", 7.0)); c3.MORE.append(outside); c3.coat(G); coat.S = c3.coat.S


def lod(r, P):
    d = np.hypot(P[:, 0], P[:, 2]); return REP / (4 * math.pi * np.maximum(d, 100.0)) if r["name"] == "night_sea_water" else 1.0


def shown(r, md, I, d):
    p = md.P[I].astype(float); return (np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]) * d).sum(1) * c3.WIND < 0 if r["name"] == "ink_line_far" else True


coat.lod, coat.shown = lod, shown


def trim(G, out):
    keep, small = [r["color"] for r in json.load(open(os.path.join(out, "map.json")))["materials"] if r["name"] == "night_sea_water"], cb.shrink; cb.shrink = lambda o, files, size: small(o, [f for f in files if f not in keep], size); c3.trim(G, out); cb.shrink = small; mp = os.path.join(out, "map.json"); man = json.load(open(mp)); drop = set(); FLAT = {"night_sea_water": 0.9, "hull_plate_metal": 0.72}
    for r in man["materials"]:
        if r["name"] in FLAT:
            for k in ("roughnessMap", "metallicMap", "occlusionMap", "normal"):
                drop.add(r.get(k) or ""); r[k] = ""
            r["roughness"], r["metallic"] = FLAT[r["name"]], 0.0
    json.dump(man, open(mp, "w"), separators=(",", ":")); used = {r.get(k) for r in man["materials"] for k in ("color", "normal", "roughnessMap", "metallicMap", "occlusionMap", "emissionMap")}
    for f in drop - used - {""}:
        os.remove(os.path.join(out, f))
    print("  third coat: textures %.1f MB, %d materials" % (cb.textures_mb(out), len(man["materials"])))


if __name__ == "__main__":
    args = list(sys.argv[1:]); draw = any(a.startswith("--draw=") for a in args); sys.argv = [sys.argv[0]] + (args if draw else ["--no-preview"] + [a for a in args if a == "--check"])
    G = cb.run(SLUG, __file__, coat, trim, subs=[("lod = np.minimum(dist[g] * px * sc / cosv ** 0.5, 0.5)", "lod = np.minimum(dist[g] * px * sc * COAT.lod(r, P[g]) / cosv ** 0.5, 0.5)"), ('a[:, :3] *= vc[g, :3]', 'a[:, :3] *= vc[g, :3]; keep[g] &= COAT.shown(r, md, I[g], d[q[g]])')]); look = [a for a in args if a.startswith("--look")]
    if look:
        only = look[0].partition("=")[2]; shots = [dict(q, width=960, height=540) for q in json.load(open(os.path.join(LANE, "shots-outside.json")))["shots"] if not only or any(q["name"].startswith(o) for o in only.split(","))]; G["draw"](shots, 1.0)
