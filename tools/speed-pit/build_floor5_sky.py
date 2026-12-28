"""build_floor5_sky - what lies outside in DEEP CUTS: the night over the pier, the sea behind the windows of the ship, the morning at the end."""
import math

import numpy as np

import pitkit as pk
import build_floor5_sea as sea
from pitkit import mf, rgb, unit, unit_rows


def dirs(az, el):
    a, e = np.radians(np.asarray(az, float)), np.radians(np.asarray(el, float)); return np.stack([np.sin(a) * np.cos(e), np.sin(e) * np.ones_like(a), np.cos(a) * np.cos(e)], -1)


def painted(P, I, C, N=None):
    """Triangles with a color at every corner, shown as painted (no lamp needed)."""
    P, I = np.asarray(P, float), np.asarray(I); N = np.tile([0, 1.0, 0], (len(P), 1)) if N is None else np.asarray(N, float); T = P[I]; bad = (np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]) * N[I[:, 0]]).sum(1) < 0; I = np.where(bad[:, None], I[:, ::-1], I); m = mf.Mesh(P, I, N, np.zeros((len(P), 2))); m.C[:, :3] = np.float32(np.clip(C, 0, 1)); return m


def dome(k, c, R, bands, sun=None, gold="#ffe6a0", away="#b070d0", n=48):
    """The sky in bands of paper torn by hand, one color each; toward the sun they turn gold. Seen from inside."""
    az = np.linspace(0, 360, n, endpoint=False); c = np.asarray(c, float); wob = lambda j, e: e + (0 if abs(e) > 80 or j == 0 else 0.16 * min(12, abs(e) + 4) * (np.sin(np.radians(az * (2 + j % 3) + 57 * j)) + 0.5 * np.sin(np.radians(az * (5 + j % 2) + 131 * j)))) * np.ones(n)                       # noqa: E731
    for j, ((e0, col), (e1, _)) in enumerate(zip(bands[:-1], bands[1:])):
        a, b = c + R * dirs(az, wob(j, e0) * np.ones(n)), c + R * dirs(az, wob(j + 1, e1) * np.ones(n)); w = (np.arange(n) + 1) % n; P = np.stack([a, a[w], b[w], b], 1).reshape(-1, 3); I = (np.arange(n)[:, None, None] * 4 + np.array([[0, 1, 2], [0, 2, 3]])).reshape(-1, 3); C = np.tile(rgb(col), (n, 1))
        if sun is not None:
            d = np.cos(np.radians(az - sun)); t = np.clip(d * 1.25 - 0.45, 0, 1)[:, None] * max(0.0, 1 - abs((e0 + e1) / 2 - 8) / 34); C = C * (1 - t) + rgb(gold) * t; q = np.clip(-d, 0, 1)[:, None] * 0.30; C = C * (1 - q) + rgb(away) * q
        k.B("glow", painted(P, I, np.stack([C, C[w], C[w], C], 1).reshape(-1, 3), unit_rows(c - P)))


def star4(p, c, r):
    f = unit(np.asarray(c, float) - p); u = unit(np.cross([0, 1.0, 0.001], f)); v = np.cross(f, u); t = np.arange(8) * math.pi / 4; q = np.where(np.arange(8) % 2 == 0, r, r * 0.28); P = np.concatenate([[p], p + (np.cos(t) * q)[:, None] * u + (np.sin(t) * q)[:, None] * v]); return mf.Mesh(P, np.array([(0, 1 + i, 1 + (i + 1) % 8) for i in range(8)]), np.tile(f, (9, 1)), np.zeros((9, 2)))


def round_(p, to, r, n=28):
    """A flat round disc that looks at a point."""
    p = np.asarray(p, float); f = unit(np.asarray(to, float) - p); u = unit(np.cross([0, 1.0, 0.001], f)); v = np.cross(f, u); t = np.arange(n) * 2 * math.pi / n; P = np.concatenate([[p], p + r * (np.cos(t)[:, None] * u + np.sin(t)[:, None] * v)]); return mf.Mesh(P, np.array([(0, 1 + i, 1 + (i + 1) % n) for i in range(n)]), np.tile(f, (n + 1, 1)), np.zeros((n + 1, 2)))


def plane(k, c, r0, r1, y, cols, n=48, wob=0.10, seed=1):
    """A sea seen from above: rings of paper around c, from r0 outward."""
    az = np.linspace(0, 360, n, endpoint=False); R = np.geomspace(max(r0, 0.5), r1, len(cols) + 1)
    for j, col in enumerate(cols):
        q = lambda i: R[i] * (1 + (0 if i in (0, len(cols)) else wob) * np.sin(np.radians(az * (3 + i % 3) + 71 * i * seed)))                                # noqa: E731
        a, b = q(j), q(j + 1); s, co = np.sin(np.radians(az)), np.cos(np.radians(az)); A = np.stack([c[0] + a * s, np.full(n, y), c[1] + a * co], 1); B = np.stack([c[0] + b * s, np.full(n, y), c[1] + b * co], 1); w = (np.arange(n) + 1) % n; P = np.stack([A, B, B[w], A[w]], 1).reshape(-1, 3)
        k.B("glow", painted(P, (np.arange(n)[:, None, None] * 4 + np.array([[0, 1, 2], [0, 2, 3]])).reshape(-1, 3), np.tile(rgb(col), (4 * n, 1))))


def glitter(k, c, az, r0, r1, y, cols, n=60, seed=3, wide=7.0):
    """The road of light on the water under a moon or a sun."""
    g = np.random.default_rng(seed); d = dirs(az, 0.0); s = np.array([d[2], 0, -d[0]])
    for i in range(n):
        t = (i + g.uniform(0, 1)) / n; r = r0 * (r1 / r0) ** t; p = np.array([c[0], y, c[1]]) + d * r + s * g.normal() * math.radians(wide) * r * 0.5; w, h = r * g.uniform(0.018, 0.075), r * g.uniform(0.004, 0.011); P = np.array([p - s * w, p + d * h, p + s * w, p - d * h]); k.B("glow", painted(P, [[0, 1, 2], [0, 2, 3]], np.tile(rgb(cols[int(g.integers(0, len(cols)))]), (4, 1))))


def aquarium(k, x, z0, z1, deep, y0, y1, cols, look=("sand", "#d8c890"), ground=0.8, seed=21, n=22, rise=5.5):
    """The sea behind a wall in the east: a bed, a round back in torn bands of light, a lid. Closed all around."""
    c, rz = (z0 + z1) / 2, (z1 - z0) / 2; t = np.linspace(0, math.pi, n); X, Z = x + deep * np.sin(t) ** 0.7, c - rz * np.cos(t); F = sea.dunes(ground, 7, seed); H = np.linspace(0, 1, len(cols) + 1); yy = [y0 - 1.5 if j == 0 else y0 + (y1 - y0) * (h + (0 if j == len(cols) else 0.035 * (np.sin(t * (3 + j % 3) * 2 + 2 * j) + 0.5 * np.sin(t * 11 + j)))) for j, h in enumerate(H)]
    for j, col in enumerate(cols):
        a, b = yy[j] * np.ones(n), yy[j + 1] * np.ones(n); P = np.stack([np.stack([X[:-1], a[:-1], Z[:-1]], 1), np.stack([X[1:], a[1:], Z[1:]], 1), np.stack([X[1:], b[1:], Z[1:]], 1), np.stack([X[:-1], b[:-1], Z[:-1]], 1)], 1).reshape(-1, 3); I = (np.arange(n - 1)[:, None, None] * 4 + np.array([[0, 2, 1], [0, 3, 2]])).reshape(-1, 3); k.B("glow", painted(P, I, np.tile(rgb(col), (len(P), 1)), np.tile([-1.0, 0, 0], (len(P), 1))))
    S = np.linspace(0, 1, 9); P, I = [], []                                  # the bed: strips from the wall to the back
    for s in S:
        x_, z_ = x + (X - x) * s, c + (Z - c) * (0.985 + 0.015 * s); P.append(np.stack([x_, y0 + F(x_, z_) + rise * s ** 2.2, z_], 1))
    I = [(a * n + i, b * n + j, e * n + l) for r in range(8) for q in range(n - 1) for (a, i, b, j, e, l) in ((r, q, r, q + 1, r + 1, q + 1), (r, q, r + 1, q + 1, r + 1, q))]; P = np.concatenate(P); m = mf.Mesh(P, np.array(I), np.tile([0, 1.0, 0], (len(P), 1)), P[:, [0, 2]]); T = P[m.I]; up = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])[:, 1].mean() > 0; m.I = m.I if up else m.I[:, ::-1]; m = m.recompute_normals() or m; k.pk_skin(m, look)
    P = np.concatenate([[[x, y1, c]], np.stack([X, np.full(n, y1), Z], 1)]); k.B("glow", painted(P, [(0, 1 + i, 2 + i) for i in range(n - 1)], np.tile(rgb(cols[-1]), (len(P), 1)), np.tile([0, -1.0, 0], (len(P), 1))))


def night(k):
    """01: the last hour of the night. A moon, the town on the other side of the bay, a road of light."""
    c = np.array([0, 0.7, 0.0]); R = 86.0; dome(k, c, R, [(-2, "#2c5a86"), (3, "#2a4a80"), (9, "#253c74"), (18, "#1f2f66"), (31, "#1a2456"), (48, "#161b47"), (90, "#121539")], n=36)
    plane(k, (0, 0), 11.5, 85.8, 0.50, ["#0f2f4c", "#123a5a", "#16456a", "#1c5078", "#265c86"], n=36); g = np.random.default_rng(4)
    for _ in range(70):
        e = math.degrees(math.asin(g.uniform(math.sin(math.radians(9)), 0.99))); k.glow(star4(c + 82 * dirs(g.uniform(0, 360), e), c, float(g.choice([0.4, 0.6, 1.0], p=[0.6, 0.3, 0.1]))), ("#fff4d8", "#d8e4ff", "#ffd8c0")[int(g.integers(0, 3))], 0.95)
    p = c + 80 * dirs(24, 27); k.glow(round_(p, c, 7.2), "#fff2cc"); [k.glow(round_(p + unit(c - p) * 0.2 + np.array(q) * 1.0, c, r, 12), "#ecd9a4") for q, r in (((-2.4, 1.6, 0), 1.5), ((1.8, -2.2, 0), 1.0), ((2.6, 2.6, 0), 0.7), ((-1.0, -3.4, 0), 0.8))]; k.glow(round_(p - unit(c - p) * 0.4, c, 9.0), "#35508c"); k.glow(round_(p - unit(c - p) * 0.8, c, 11.6), "#2a4078"); glitter(k, (0, 0), 24, 14, 80, 0.56, ["#fff2cc", "#e8d8a0", "#9fc0d8"], 70)
    for i in range(46):                                                      # the town far away: dark boxes with lit windows
        az = 80 + i * 5.2 + g.uniform(-1.5, 1.5); h, w = g.uniform(1.6, 6.5) * (1.5 if i % 7 == 3 else 1), g.uniform(3.0, 6.0); d = dirs(az, 0.0); q = d * 84 + [0, 0.45, 0]; s = np.array([d[2], 0, -d[0]]); P = np.array([q - s * w / 2, q + s * w / 2, q + s * w / 2 + [0, h, 0], q - s * w / 2 + [0, h, 0]]); k.B("glow", painted(P, [[0, 2, 1], [0, 3, 2]], np.tile(rgb("#16284e"), (4, 1)), np.tile(-d, (4, 1))))
        for _ in range(int(h * 1.4)):
            u, v = g.uniform(-0.4, 0.4) * w, g.uniform(0.15, 0.9) * h; z = q - d * 0.4 + s * u + [0, v, 0]; P = np.array([z - s * 0.22, z + s * 0.22, z + s * 0.22 + [0, 0.4, 0], z - s * 0.22 + [0, 0.4, 0]]); k.B("glow", painted(P, [[0, 2, 1], [0, 3, 2]], np.tile(rgb(("#ffd070", "#ffb050", "#ffe8b0", "#ff8a9a")[int(g.integers(0, 4))]), (4, 1)), np.tile(-d, (4, 1))))


def morning(k):
    """The ride: the sun comes up, the sea is gold, the pier is full of people. The camera of the game sees 200 m: the land slides 116 m along the rider (z 190 to 306), so the dome has its middle between them and nothing is ever farther than 194 m."""
    c = np.array([60.0, 1.5, 248.0]); R = 136.0; dome(k, c, R, [(-2, "#ffc27a"), (4, "#ffae78"), (10, "#ff9a86"), (18, "#f28aa0"), (30, "#c886c0"), (48, "#8a86d0"), (90, "#6a80cc")], sun=0, gold="#fff0b0", away="#7a6ac8", n=40)
    plane(k, (60, 248), 0.5, 135.8, -0.5, ["#1a8094", "#1e8a9a", "#1a8296", "#2492a0", "#3a9ea4", "#6ab4a8", "#b8cca0"], n=40, seed=2); p = c + 131 * dirs(0, 5.5); k.glow(round_(p, c, 13), "#fff8d8"); k.glow(round_(p - unit(c - p) * 0.6, c, 17), "#ffe9a0"); k.glow(round_(p - unit(c - p) * 1.2, c, 23), "#ffd48a"); glitter(k, (60, 248), 0, 5, 126, -0.44, ["#fff6cc", "#ffe49a", "#ffd07a"], 120, 5, 9.0)
