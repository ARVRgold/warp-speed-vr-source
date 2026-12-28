"""build_floor4_sky - what lies behind the rooms of ON AIR: skies in paper bands, the town, seas of cloud, the tower, and the landmarks between them.
All of it is drawn into the sky room of a room (never solid) and stays within 170 m of every eye."""
import math

import numpy as np

import build_floor4_air as air
import pitkit as pk
from pitkit import frame, mf, octa, rgb, rod, unit  # noqa: F401

RED, WHITE, WEAK, GRAB, SODIUM, ICE, STREET = "#f0506a", "#fff0e0", "#ff3a2a", "#ffd21e", "#ffa94a", "#9fc4ff", -42.0
SUN_AT = 122.0                                                               # where the sun comes up, seen from everywhere
NIGHT = ((-90, "#8a3a3a"), (-30, "#7a3050"), (-9, "#a8446a"), (-2, "#ff8a4a"), (2.5, "#f06a5a"), (6, "#c04a7a"), (10.5, "#8a3f96"), (16, "#5a36a0"), (24, "#3c2f98"), (36, "#2a2680"), (54, "#1e1d68"), (90, None))
CLOUD = ((-90, "#6a54b4"), (-30, "#7a62c4"), (-8, "#a884dc"), (0, "#ffcfc0"), (3.5, "#f8a8c0"), (8, "#d88ac8"), (14, "#a870cc"), (22, "#7a58c0"), (33, "#5644a8"), (50, "#3d358e"), (90, None))
DAWN = ((-90, "#e89ab8"), (-30, "#f0a8b4"), (-8, "#ffc09a"), (0, "#ffe08a"), (4, "#ffc46a"), (9, "#ff9a6a"), (15, "#ff6f96"), (23, "#e060b4"), (33, "#a868d0"), (46, "#5f9adc"), (62, "#38bcd8"), (90, None))
MOOD = {"01": "n", "02": "n", "03": "n", "04": "n", "05": "n", "06": "c", "07": "c", "08": "d", "09": "d", "10": "d"}


def dirs(az, el):
    a, e = np.radians(az), np.radians(el); return np.stack([np.cos(e) * np.sin(a), np.sin(e) * np.ones_like(a), np.cos(e) * np.cos(a)], -1)


def dome(k, c, R, bands, sun=None, n=48):
    """The sky: bands of paper, torn by hand, one color each; toward the sun they turn gold."""
    az = np.linspace(0, 360, n, endpoint=False); wob = lambda j, e: e + (0 if abs(e) > 80 else 0.16 * min(12, abs(e) + 4) * (np.sin(np.radians(az * (2 + j % 3) + 57 * j)) + 0.5 * np.sin(np.radians(az * (5 + j % 2) + 131 * j)))) * np.ones(n)                       # noqa: E731
    for j, ((e0, col), (e1, _)) in enumerate(zip(bands[:-1], bands[1:])):
        a, b = c + R * dirs(az, wob(j, e0)), c + R * dirs(az, wob(j + 1, e1)); w = (np.arange(n) + 1) % n; P = np.stack([a, a[w], b[w], b], 1).reshape(-1, 3); I = (np.arange(n)[:, None, None] * 4 + np.array([[0, 1, 2], [0, 2, 3]])).reshape(-1, 3); C = np.tile(rgb(col), (n, 1))
        if sun is not None:
            d = np.cos(np.radians(az - sun)); t = np.clip(d * 1.25 - 0.45, 0, 1)[:, None] * max(0.0, 1 - abs((e0 + e1) / 2 - 8) / 34); C = C * (1 - t) + rgb("#ffe6a0") * t; q = np.clip(-d, 0, 1)[:, None] * 0.30; C = C * (1 - q) + rgb("#b070d0") * q
        m = mf.Mesh(P, I, unit4(c - P), np.zeros((len(P), 2))); m.C[:, :3] = np.float32(np.stack([C, C[w], C[w], C], 1).reshape(-1, 3).clip(0, 1)); k.B("glow", m)


def unit4(v):
    return v / np.maximum(np.linalg.norm(v, axis=1, keepdims=True), 1e-9)


def ring(k, cell, c, R, y0, h, n, tint, turn=0.0, only=None):
    """A painted strip round the eye: n cards, every second one mirrored. only: (from, to) in degrees."""
    u0, v0, u1, v1 = k.cells_[cell]; e_ = (u1 - u0) * 0.008; u0, u1 = u0 + e_, u1 - e_; P, UV, I = [], [], []; m = 5
    for i in range(n):
        a0, a1 = turn + 360.0 * i / n, turn + 360.0 * (i + 1) / n
        if only and not any(only[0] <= (a0 + a1) / 2 + s <= only[1] for s in (-360, 0, 360)):
            continue
        for q in range(m):
            b = len(P); s, t = q / m, (q + 1) / m; e = [math.radians(a0 + (a1 - a0) * v) for v in (s, t)]; U = [u0 + (u1 - u0) * v for v in ((s, t) if i % 2 == 0 else (1 - s, 1 - t))]
            P += [(c[0] + R * math.sin(e[0]), y0, c[2] + R * math.cos(e[0])), (c[0] + R * math.sin(e[1]), y0, c[2] + R * math.cos(e[1])), (c[0] + R * math.sin(e[1]), y0 + h, c[2] + R * math.cos(e[1])), (c[0] + R * math.sin(e[0]), y0 + h, c[2] + R * math.cos(e[0]))]; UV += [(U[0], v0), (U[1], v0), (U[1], v1), (U[0], v1)]; I += [(b, b + 1, b + 2), (b, b + 2, b + 3)]
    if P:
        P = np.array(P, float); q = np.array(c, float) - P; q[:, 1] = 0; k.B("cut", mf.Mesh(P, np.array(I), unit4(q), np.array(UV)), tint)


def star4(p, c, r):
    """A star with four points, turned to the eye."""
    n = unit(np.asarray(c, float) - p); u = unit(np.cross([0, 1.0, 0.01], n)); v = np.cross(n, u); a = np.arange(8) * math.pi / 4; q = np.where(np.arange(8) % 2, 0.28, 1.0) * r; P = np.concatenate([[p], p + q[:, None] * (np.cos(a)[:, None] * u + np.sin(a)[:, None] * v)]); return mf.Mesh(P, np.array([(0, 1 + i, 1 + (i + 1) % 8) for i in range(8)]), np.tile(n, (9, 1)), np.zeros((9, 2)))


def stars(k, c, R, n, low, seed=5, energy=1.0):
    g = np.random.default_rng(seed)
    for _ in range(n):
        e = math.degrees(math.asin(g.uniform(math.sin(math.radians(low)), 0.99))); p = np.asarray(c, float) + R * dirs(np.array(g.uniform(0, 360)), np.array(e)); k.glow(star4(p, c, float(g.choice([0.35, 0.5, 0.85], p=[0.6, 0.3, 0.1]))), ("#fff4d8", "#d8e4ff", "#ffd8c0")[int(g.integers(0, 3))], energy)


def facing(k, cell, c, az, el, R, w, h, tint=(1, 1, 1), spin=0.0):
    p = np.asarray(c, float) + R * dirs(np.array(float(az)), np.array(float(el))); k.card(cell, p, unit(np.asarray(c, float) - p), w, h, tint=tint, spin=spin)


# =============================================================================================== the town
def lidded(w, h, d):
    """A box without its underside, which nobody ever sees."""
    m = mf.box(w, h, d); I = m.I[m.N[m.I[:, 0], 1] > -0.5]; u, i = np.unique(I, return_inverse=True); return mf.Mesh(m.P[u], i.reshape(-1, 3), m.N[u], m.UV[u])


def lid(w, d):
    """Only the top of a flat roof."""
    m = lidded(w, 0.05, d); I = m.I[m.N[m.I[:, 0], 1] > 0.5]; u, i = np.unique(I, return_inverse=True); return mf.Mesh(m.P[u], i.reshape(-1, 3), m.N[u], m.UV[u])


def house(k, x, z, w, d, top, tint=(1, 1, 1), yaw=0.0, y0=STREET, roof="#2c2670", rim="#5a4ac0", seed=0):
    """A house from the street up to its roof: fronts with windows, a roof with a light edge."""
    with k.here(x, z, yaw, 0.0):
        o = 2.4 * (int(abs(x * 3.1 + z * 5.7) + seed) % 10); H = round((top - y0) / 2.4) * 2.4; P, I, UV, N = [], [], [], []
        for a, b, L, n in (((-w / 2, d / 2), (w / 2, d / 2), w, (0, 0, 1)), ((w / 2, d / 2), (w / 2, -d / 2), d, (1, 0, 0)), ((w / 2, -d / 2), (-w / 2, -d / 2), w, (0, 0, -1)), ((-w / 2, -d / 2), (-w / 2, d / 2), d, (-1, 0, 0))):
            i = len(P); P += [(a[0], y0, a[1]), (b[0], y0, b[1]), (b[0], top, b[1]), (a[0], top, a[1])]; l = max(1, round(L / 2.4)) * 2.4; UV += [(o, 0), (o + l, 0), (o + l, H), (o, H)]; N += [n] * 4; I += [(i, i + 1, i + 2), (i, i + 2, i + 3)]; o += 7.2
        P = np.array(P, float); I = np.array(I); f = np.cross(P[I[:, 1]] - P[I[:, 0]], P[I[:, 2]] - P[I[:, 0]]); nn = np.array(N, float)[I[:, 0]]; I = np.where(((f * nn).sum(1) < 0)[:, None], I[:, ::-1], I); m = mf.Mesh(P, I, np.array(N, float), np.array(UV)); k.B("city", m, tint)
        t = np.asarray(tint, float); rim or k.glow(lid(w - 0.1, d - 0.1).move(0, top - 0.10, 0), rgb(roof) * t); rim and k.glow(lidded(w + 0.5, 0.7, d + 0.5).move(0, top - 0.1, 0), rgb(rim) * t); rim and k.glow(lid(w - 0.5, d - 0.5).move(0, top + 0.6, 0), rgb(roof) * t)


# landmarks outside of all rooms: every sky shows those that are near enough. kind, x, z, height of the foot, direction it looks at, ...
MARKS = [("board", -106, -140, 6.0, 135, "ad_cat", 14.0), ("board", -64, -187, 9.0, 5, "ad_soda", 15.0), ("board", -58, -131, 13.0, 185, "ad_grin", 15.0), ("board", -6, -194, 17.0, 350, "ad_pigeon", 16.0), ("board", 41, -121, 17.0, 262, "ad_shoe", 16.0), ("board", -66, -96, 5.0, 100, "ad_radio", 17.0), ("board", 46, -84, 8.0, 268, "ad_shush", 16.0),
         ("dish", 31, -153, 14.0, 246, 8.5), ("dish", -118, -170, 5.0, 60, 5.0), ("tank", -30, -196, 10.0, 0, 3.6), ("tank", -112, -186, 8.0, 0, 3.2), ("tank", -62, -124, 9.0, 0, 3.0), ("dish", -66, -58, 8.0, 100, 6.0), ("tank", 34, -64, 2.0, 0, 3.4)]


# what the rooms stand on: houses from the street up to their floors (x, z, width, depth, height of the top)
SUPPORT = [(-89.5, -167.5, 13, 35, -0.36), (-79, -159, 7, 12, 6.85), (-69, -159, 7, 12, 7.25), (-58, -159, 7, 12, 7.65), (-44, -159, 11, 12, 8.35), (-26, -160, 24, 24, 8.45), (-0.5, -157, 26, 30, 12.45), (9.5, -101, 8, 8, 0.36), (-13, -70, 8, 8, 5.36)] + [(x, z, 8, 8, -4.45) for x, z in ((-2.5, -107.7), (-4, -83.1), (4, -58.5), (6.4, -50.4))] + [(x, z, 6.4, 6.4, -4.45) for x, z in ((12, -71), (-6, -128.6), (-44, -92), (-41.2, -53))]


def landmark(k, m):
    kind, x, z, y, yaw = m[:5]
    with k.here(x, z, yaw, y):
        if kind == "board":
            board(k, m[5], m[6], 3.0)
        elif kind == "tank":
            r = m[5]; k.B("props", barrel(k, r, r * 1.5, 14).move(0, 3.2, 0), (0.95, 0.9, 1.1)); k.glow(mf.disc(r * 1.01, 14).flip().move(0, 3.2, 0), "#1c1546"); k.P(mf.lathe([(r * 1.12, 0.0), (0.0, r * 0.75)], 14, cap_ends=False).move(0, 3.2 + r * 1.5, 0), "#5a4a9a"); [k.P(mf.beam((a * r * 0.6, 3.3, b * r * 0.6), (a * r * 0.8, 0, b * r * 0.8), 0.35, 0.35), "#2a2560") for a in (-1, 1) for b in (-1, 1)]; k.glow(octa((0, 3.4 + r * 2.3, 0), 0.35), WEAK, 1.3)
        else:
            with k.here(0, 0, 0, 0.0):
                dish(k, m[5], 28.0, m[5] * 0.75)


def barrel(k, r, h, n=14):
    """The side of a wooden tank with its picture once round it."""
    u0, v0, u1, v1 = k.cells_["tank"]; a = np.arange(n + 1) * 2 * math.pi / n; P = np.concatenate([np.stack([r * np.sin(a), np.full(n + 1, y), r * np.cos(a)], 1) for y in (0.0, h)]); N = np.tile(np.stack([np.sin(a), 0 * a, np.cos(a)], 1), (2, 1)); t = np.linspace(0, 1, n + 1); UV = np.concatenate([np.stack([u0 + (u1 - u0) * t, np.full(n + 1, v)], 1) for v in (v0, v1)]); I = np.array([q for i in range(n) for q in ((i, i + 1, i + n + 2), (i, i + n + 2, i + n + 1))]); return mf.Mesh(P, I, N, UV)


def dish(k, r, tilt=35.0, h=2.0, tint=(1, 1, 1), n=20, foot=True):
    """A big ear: looks along +z, tilted up."""
    if foot:
        k.T("iron", mf.cylinder(r * 0.16, h, 8).move(0, 0, -r * 0.12), "#4a4a8a"); [k.T("iron", mf.beam((s * r * 0.42, 0, -r * 0.12), (0, h * 0.8, -r * 0.12), 0.05 * r, 0.05 * r), "#4a4a8a") for s in (-1, 1)]
    with k.here(0, 0, 0, h, pitch=-tilt):
        u0, v0, u1, v1 = k.cells_["dish"]; t = np.arange(n) * 2 * math.pi / n; R_ = (0.0, 0.42, 0.74, 1.0); D = lambda q: 0.30 * r * q * q                 # noqa: E731
        P = np.concatenate([np.stack([q * r * np.cos(t), q * r * np.sin(t), np.full(n, D(q))], 1) for q in R_]); UV = np.concatenate([np.stack([(u0 + u1) / 2 + (u1 - u0) / 2 * q * 0.98 * np.cos(t), (v0 + v1) / 2 + (v1 - v0) / 2 * q * 0.98 * np.sin(t)], 1) for q in R_]); w = lambda i: (i + 1) % n                                          # noqa: E731
        I = np.array([x for j in range(3) for i in range(n) for x in ((j * n + i, j * n + w(i), (j + 1) * n + w(i)), (j * n + i, (j + 1) * n + w(i), (j + 1) * n + i))]); N = unit4(np.concatenate([np.stack([-0.6 * q * np.cos(t), -0.6 * q * np.sin(t), np.ones(n)], 1) for q in R_])); f = np.cross(P[I[:, 1]] - P[I[:, 0]], P[I[:, 2]] - P[I[:, 0]]); I = np.where(((f * N[I[:, 2]]).sum(1) < 0)[:, None], I[:, ::-1], I); I = I[np.linalg.norm(f, axis=1) > 1e-9]
        k.B("props", mf.Mesh(P, I, N, UV), tint); k.P(mf.Mesh(P - [0, 0, 0.06 * r], I[:, ::-1], -N, np.zeros((len(P), 2))), "#6a78b8"); k.T("white", mf.torus(r, 0.035 * r, n, 5).rotate(x=90).move(0, 0, D(1.0)))
        tip = np.array([0, 0, 0.92 * r]); [k.T("iron", rod((0.78 * r * math.cos(a), 0.78 * r * math.sin(a), D(0.78)), tip, 0.018 * r), "#4a4a8a") for a in (math.pi / 2, math.pi * 7 / 6, math.pi * 11 / 6)]; k.T("red", mf.cylinder(0.09 * r, 0.20 * r, 8).rotate(x=90).move(*(tip - [0, 0, 0.1 * r])), "#ff5a4a"); k.glow(octa(tip + [0, 0, 0.12 * r], 0.05 * r), WEAK, 1.4)


def board(k, cell, w, legs=2.5, neon=None, lamps=3, back=True):
    """A billboard: looks along +z, the lower edge of its frame lies at the height legs. Without colliders."""
    h = w / 2; k.T("black", mf.box(w + 0.5, h + 0.5, 0.24).move(0, legs, -0.14)); k.card(cell, (0, legs + 0.25 + h / 2, 0), (0, 0, 1), w, h); c = "#4a4688"
    if back:
        for x in np.linspace(-w * 0.42, w * 0.42, max(2, int(w / 4.5))):
            k.T("iron", mf.beam((x, 0, -0.35), (x, legs + h, -0.35), 0.18, 0.18), c); k.T("iron", rod((x, 0, -h * 0.55), (x, legs + h * 0.85, -0.35), 0.08), c); k.T("iron", rod((x, 0, -h * 0.55), (x, 0.15, -0.35), 0.08), c)
        k.T("iron", mf.box(w, 0.14, 0.14).move(0, legs * 0.5, -0.35), c)
    for x in np.linspace(-w * 0.34, w * 0.34, lamps) if lamps else ():
        y = legs + h + 0.5; k.T("iron", rod((x, y, -0.1), (x, y + 0.35, w * 0.075), 0.03), c); k.T("iron", mf.box(0.55, 0.16, 0.3).move(x, y + 0.24, w * 0.075), "#d8b04a"); k.glow(mf.box(0.45, 0.04, 0.22).move(x, y + 0.20, w * 0.075), "#ffe6b0", 1.2)
    if neon:
        q = 0.42; k.neon([(-w / 2 - q, legs - 0.14, 0), (w / 2 + q, legs - 0.14, 0), (w / 2 + q, legs + h + 0.64, 0), (-w / 2 - q, legs + h + 0.64, 0)], neon, 0, 0, (0, 0, 1), True, 0.045, 0.02)


def footprints(k):
    return [(r.lo[0], r.lo[1], r.hi[0], r.hi[1], r.y + r.low, r.y) for r in (k.rooms[q] for q in k.real)]


def town(k, key, c, R, near=6.0):
    """The houses of the town stand on one grid in the world, so that every room sees the same ones."""
    F = footprints(k); r = k.rooms[key]; P = 19.0; lm = [(m[1], m[2], m[3], (m[6] * 0.9 if m[0] == "board" else m[5] * 2.4)) for m in MARKS]; T = np.array([0.0, 0.0]); C2 = np.array([c[0], c[2]]); way = T - C2; L = np.linalg.norm(way)
    for i in range(-12, 8):
        for j in range(-17, 6):
            g = np.random.default_rng(9000 + i * 131 + j * 17); x, z = P * i + 5 + g.uniform(-1.2, 1.2), P * j + 3 + g.uniform(-1.2, 1.2); w, d = g.uniform(11.5, 15.5, 2); q = np.array([x, z]) - C2; D = np.linalg.norm(q)
            under = [low for a, b, e, f, low, _ in F if x + w / 2 > a - 1.5 and x - w / 2 < e + 1.5 and z + d / 2 > b - 1.5 and z - d / 2 < f + 1.5]
            if D > R * 0.80 or any(abs(x - a) < (w + p) / 2 + 0.5 and abs(z - b) < (d + q) / 2 + 0.5 for a, b, p, q, _ in SUPPORT) or any(abs(x - a) < (w + s) / 2 and abs(z - b) < (d + s) / 2 for a, b, _, s in lm) or math.hypot(x, z) < 16:
                continue
            top = float(g.uniform(-26, -5)) + (float(g.uniform(8, 26)) if g.random() < 0.20 else 0); s = float(q @ way) / L; off = abs(q[0] * way[1] - q[1] * way[0]) / L
            if s > 0 and off < 13 + s * 0.05:                                # keep the view of the tower free
                top = min(top, -9.0)
            top = min([top] + [low - 7.0 for low in under]); f = float(np.clip((D - 25) / (R * 0.55), 0, 1)); house(k, x, z, float(w), float(d), top, (1.0 - 0.18 * f, 0.95 - 0.38 * f, 1.0 - 0.02 * f)); u = g.random()
            if top > r.y - 26 and D < R * 0.6:
                if u < 0.30:
                    k.glow(rod((x, top, z), (x, top + 7, z), 0.14), "#1c1850"); k.glow(octa((x, top + 7, z), 0.40), WEAK, 1.4)
                elif u < 0.52:
                    k.glow(mf.lathe([(1.7, 1.6), (1.7, 4.4), (0.0, 5.8)], 8).move(x - 2, top + 0.6, z + 1), "#1c1850"); [k.glow(rod((x - 2 + e * 1.2, top + 0.6, z + 1), (x - 2 + e * 1.2, top + 2.4, z + 1), 0.14), "#1c1850") for e in (-1, 1)]
                elif u < 0.75:
                    k.glow(mf.box(w * 0.4, 2.6, d * 0.35).move(x, top + 0.6, z), "#3a3288"); k.glow(mf.box(1.2, 1.5, 0.1).move(x, top + 0.8, z + d * 0.175 + 0.06), "#ffd98a")


def streets(k, c, R, busy=1.0):
    """Far below: the ground glows, the streets are rivers of lamps."""
    y = STREET; k.glow(mf.disc(R * 0.97, 32).move(c[0], y - 0.5, c[2]), "#7a2f50"); P = 19.0; g = np.random.default_rng(77); Q = {"#241a4a": [], "#fff6d0": [], "#ff2f5a": []}
    for i in range(-13, 9):
        for ax in (0, 1):
            v = P * i + (5 if ax == 0 else 3) - P / 2; o = v - c[0 if ax == 0 else 2]
            if abs(o) < R * 0.8:
                h = math.sqrt((R * 0.86) ** 2 - o * o); e = "#ffb04a" if (i + ax) % 2 else "#ff7a5a"; k.glow((mf.box(2.6, 0.05, 2 * h) if ax == 0 else mf.box(2 * h, 0.05, 2.6)).move(v if ax == 0 else c[0], y + 0.12 * ax, c[2] if ax == 0 else v), e)
                for lane in (-1, 1):                                         # and little cars in them: white lights come, red lights go
                    H = min(h - 4.0, 85.0); t = -H if abs(o) < 85 else H
                    while t < H:
                        t += float(g.uniform(6.0, 22.0)) / busy; q = [(0.0, 0.0, 0.55, 1.15, "#241a4a")] + [(x, 0.95, 0.17, 0.20, "#fff6d0") for x in (-0.33, 0.33)] + [(x, -1.0, 0.17, 0.15, "#ff2f5a") for x in (-0.33, 0.33)]
                        for j, (x, z, w, l, col) in enumerate(q):
                            u, d = lane * (0.68 + x), t + lane * z; m = np.array([(-w, -l), (w, -l), (w, l), (-w, l)]) + (u, d); m = m if ax == 0 else m[::-1, ::-1]; Q[col].append(np.stack([m[:, 0] + (v if ax == 0 else c[0]), np.full(4, y + 0.12 * ax + (0.11 if j == 0 else 0.17)), m[:, 1] + (c[2] if ax == 0 else v)], 1))
    for col, L in Q.items():
        k.glow(mf.Mesh(np.concatenate(L), (np.arange(len(L))[:, None, None] * 4 + np.array([[0, 2, 1], [0, 3, 2]])).reshape(-1, 3), np.tile([0, 1.0, 0], (4 * len(L), 1)), np.zeros((4 * len(L), 2))), col, 1.0 if col == "#241a4a" else 1.3)


# =============================================================================================== clouds
def puff3(k, x, y, z, r, cols, sq=0.62, seed=0, n=9):
    """A round cloud in three steps of light, open below."""
    a = np.arange(n) * 2 * math.pi / n + seed; E = (90, 52, 20, -14)
    for j in range(3):
        u, v = math.radians(E[j]), math.radians(E[j + 1]); A = np.stack([x + r * math.cos(u) * np.sin(a), np.full(n, y + r * sq * math.sin(u)), z + r * math.cos(u) * np.cos(a)], 1); B = np.stack([x + r * math.cos(v) * np.sin(a), np.full(n, y + r * sq * math.sin(v)), z + r * math.cos(v) * np.cos(a)], 1); w = (np.arange(n) + 1) % n; P = np.stack([B, B[w], A[w], A], 1).reshape(-1, 3); I = (np.arange(n)[:, None, None] * 4 + np.array([[0, 1, 2], [0, 2, 3]] if j else [[0, 1, 2]])).reshape(-1, 3); N = unit4((P - [x, y, z]) * [1, 1 / sq, 1]); m = mf.Mesh(P, I, N, np.zeros((len(P), 2))); k.glow(m, cols[j])


def clump(k, x, y, z, r, cols, seed=0, n=5):
    g = np.random.default_rng(seed + 7); puff3(k, x, y, z, r, cols, seed=seed)
    for i in range(n - 1):
        a = 2 * math.pi * i / (n - 1) + g.uniform(-0.4, 0.4); q = r * g.uniform(0.75, 1.05); puff3(k, x + q * math.sin(a), y - r * 0.12, z + q * math.cos(a), r * g.uniform(0.48, 0.72), cols, seed=i)


def sea(k, c, y, R, cols, floor, r0, seed=3, n=46, tall=0.0, gap=None):
    """A sea of clouds: a floor in rings of paper, round backs out of it, painted banks at its end."""
    q = (0.0, 0.22, 0.45, 0.70, 0.985)
    for i in range(4):
        a = np.arange(33) * 2 * math.pi / 32; P = np.concatenate([np.stack([c[0] + R * v * np.sin(a), np.full(33, y - 0.02), c[2] + R * v * np.cos(a)], 1) for v in q[i:i + 2]]); I = np.array([t for j in range(32) for t in ((j, 33 + j, 34 + j), (j, 34 + j, j + 1))]); k.glow(mf.Mesh(P, I, np.tile([0, 1.0, 0], (66, 1)), np.zeros((66, 2))), floor[i])
    g = np.random.default_rng(seed)
    for i in range(n):
        a, t = g.uniform(0, 2 * math.pi), r0 + (R * 0.72 - r0) * math.sqrt((i + 0.5) / n); s = 3.2 + 7.5 * t / R * g.uniform(0.7, 1.3); x, z = c[0] + t * math.sin(a), c[2] + t * math.cos(a)
        if gap and gap(x, z, s * 1.6):
            continue
        clump(k, x, y - 0.4, z, s * (1 + tall * g.random()), cols, seed=i, n=3 if i % 2 else 4)


# =============================================================================================== the tower
def tower(k, x, z, y0, y1, w, dim=1.0, waves=True, disc=True):
    """The transmitter: red and white, lamps on it, a stage on its top. w: its width at the foot of the picture."""
    s = w / 15.0; n = 11; W = lambda t: w * (1.0 - 0.52 * t) / 2; at = lambda t, q: np.array([x + (-1, 1, 1, -1)[q % 4] * W(t), y0 + (y1 - y0) * t, z + (-1, -1, 1, 1)[q % 4] * W(t)]); r = 0.052 * w                                                # noqa: E731
    for i in range(n):
        c = rgb((RED, WHITE)[i % 2]) * dim; d = c * 0.72; t0, t1 = i / n, (i + 1) / n
        for q in range(4):
            k.glow(mf.beam(tuple(at(t0, q)), tuple(at(t1, q)), r * 1.5, r * 1.5), c if q in (0, 3) else d); k.glow(rod(at(t0, q), at(t1, q + 1), r * 0.5), d); k.glow(rod(at(t0, q + 1), at(t1, q), r * 0.5), d); k.glow(rod(at(t1, q), at(t1, q + 1), r * 0.55), c)
    for t in (3 / n, 6 / n, 9 / n):                                          # platforms with a wreath of lamps
        q = W(t) * 1.5; k.glow(mf.box(2 * q, 0.5 * s, 2 * q).move(x, y0 + (y1 - y0) * t, z), "#3a3080"); [k.glow(octa((x + a * q, y0 + (y1 - y0) * t + 0.4 * s, z + b * q), 0.55 * s), WEAK, 1.4) for a in (-1, 1) for b in (-1, 1)]
    for t, a, q in ((0.44, 200, 4.2), (0.62, 250, 3.4), (0.72, 160, 3.0), (0.36, 280, 3.8)):       # ears on its side
        e = np.array([math.sin(math.radians(a)), 0, math.cos(math.radians(a))]); p = np.array([x, y0 + (y1 - y0) * t, z]) + e * (W(t) * 1.25); k.glow(k._disc(p + e * 0.9 * s, e, q * s, 12), "#d8e4ff", dim); k.glow(k._disc(p + e * 1.0 * s, e, q * 0.55 * s, 10), "#a8bce8", dim); k.glow(octa(p + e * 1.5 * s, 0.3 * s), WEAK, 1.3)
    if disc:
        R = 20.0 * s * 0.985; k.glow(mf.lathe([(R * 0.24, -5.0 * s), (R, -1.1 * s), (R, 0.0)], 24, cap_ends=False).move(x, y1 - 0.2, z), "#4a3a98", dim); a = np.arange(24) * math.pi / 12; under = lambda q, v, d: np.array([x + q * math.sin(v), y1 - 0.2 - (5.0 - 3.9 * (q / R - 0.24) / 0.76) * s - d * s, z + q * math.cos(v)])                                                    # noqa: E731
        [k.glow(mf.beam(tuple(under(R * 0.25, v, 0.15)), tuple(under(R * 0.985, v, 0.15)), 0.5 * s, 0.5 * s), "#7a66d8", dim) for v in a[::2]]; [k.glow(rod(under(R * q, v, 0.2), under(R * q, v + math.pi / 12, 0.2), 0.22 * s), "#7a66d8", dim) for q in (0.55, 0.97) for v in a]; [k.glow(octa(under(R * 0.76, v + math.pi / 12, 0.5), 0.55 * s), ("#ffe08a", "#7fe8f0")[i % 2], 1.2) for i, v in enumerate(a[::2])]
        [k.glow(octa((x + R * math.sin(v), y1 - 0.8 * s, z + R * math.cos(v)), 0.42 * s), ("#ffe08a", "#ff7ab8")[i % 2], 1.2) for i, v in enumerate(a)]
        for a, h, q in ((20, 3.5, 18.2), (85, 4.5, 17.6), (176, 5.5, 17.6), (212, 3.5, 17.8), (248, 5.0, 17.6), (294, 4.0, 17.6)):
            e = math.radians(a); k.glow(mf.box(2.5 * s, h * s, 2.3 * s).rotate(y=a).move(x + q * s * math.sin(e), y1 - 0.2, z + q * s * math.cos(e)), "#2c2468", dim)
        top = np.array([x, y1, z]); k.glow(mf.beam(tuple(top), tuple(top + [0, 20 * s, 0]), 1.2 * s, 1.2 * s), WHITE, dim); [k.glow(mf.box(1.3 * s, 2.2 * s, 1.3 * s).move(x, y1 + (4.4 * i + 2) * s, z), RED, dim) for i in range(4)]; tip = top + [0, 21 * s, 0]; k.glow(octa(tip, 1.1 * s), WEAK, 1.5); k.halo(tip, 9 * s, WEAK, 0.45)
        if waves:                                                            # it is on the air
            c = k.wave_to if getattr(k, "wave_to", None) is not None else np.array([x, y1, z - 100.0]); n_ = unit(np.array([c[0] - x, 0, c[2] - z])); u = np.cross([0, 1.0, 0], n_)
            for i, q in enumerate((9, 15, 21)):
                for g in (-1, 1):
                    A = np.radians(np.linspace(-32, 32, 8)); L = [tip + (g * u * math.cos(v) + np.array([0, 1.0, 0]) * math.sin(v)) * q * s for v in A]; [k.glow(rod(a, b, (0.55 - 0.10 * i) * s), "#ffe9a8", 1.0 - 0.15 * i) for a, b in zip(L[:-1], L[1:])]


def tower_for(k, key, c, R):
    """The tower from this room: at its place if that is near enough, otherwise nearer and smaller, in the same direction and size."""
    r = k.rooms[key]; e = np.array([c[0], r.y + 1.6, c[2]]); d = np.array([-c[0], 0, -c[2]]); L = float(np.linalg.norm(d)); s = min(1.0, (R - 22) / max(L, 1.0)); q = e + d * s; top = e[1] + (95.0 - e[1]) * s; k.wave_to = e; tower(k, q[0], q[2], e[1] - (e[1] - STREET) * s, top, 15.0 * s, 1.0)


# =============================================================================================== one sky per room
def sky(k, key):
    r = k.far(key); m = MOOD[key]; long_ = max(r.hi[0] - r.lo[0], r.hi[1] - r.lo[1]) / 2; R = min(138.0, 166.0 - long_); c = np.array([(r.lo[0] + r.hi[0]) / 2, r.y + 2.0, (r.lo[1] + r.hi[1]) / 2])
    if m == "n":
        dome(k, c, R, NIGHT); stars(k, c, R * 0.985, 110, 20); facing(k, "moon", c, 232, 34, R * 0.96, 24, 24); ring(k, "bank:1", c, R * 0.965, c[1] + 6, 19, 6, (0.62, 0.42, 0.78), 20); ring(k, "skyline", c, R * 0.94, c[1] - 24, 34, 6, (0.80, 0.58, 0.98), 0); ring(k, "skyline", c, R * 0.84, c[1] - 34, 31, 6, (0.95, 0.80, 1.0), 25)
        streets(k, c, R, 1.0 if key == "05" else 0.45); town(k, key, c, R); near = [q for q in MARKS if math.hypot(q[1] - c[0], q[2] - c[2]) < R * 0.62 + long_ * 0.4]
        [house(k, x, z, w_ - 0.12, d_ - 0.12, y, (1, 0.96, 1), rim=None) for x, z, w_, d_, y in SUPPORT if math.hypot(x - c[0], z - c[2]) < R * 0.9]
        for q in near:
            landmark(k, q); s = q[6] * 0.62 if q[0] == "board" else q[5] * 1.9; house(k, q[1], q[2], max(s, 9.0), max(s, 9.0), q[3] - 0.65, (1, 0.95, 1), q[4])
        for x, z, a, h in ((-30, -210, 20, 60), (60, -130, -24, 70), (-120, -110, 28, 64)):
            if math.hypot(x - c[0], z - c[2]) < R * 0.8:
                p = np.array([x, -8.0, z]); k.light_beam(p, p + unit([math.sin(math.radians(a)), 1.5, 0.3]) * h, 1.0, 6.0, "#ffe6c0", 0.20)
        [facing(k, "birds", c, a, e, R * 0.7, 9, 9, (0.8, 0.75, 1.0)) for a, e in ((40, 16), (300, 22))]
    elif m == "c":
        y = r.y - 7.0 if key == "06" else 14.0; W = ("#fff4ea", "#dcc4f0", "#a88cd8"); fl = ("#8a70cc", "#9a80d4", "#b496e0", "#d0b0e8"); dome(k, c, R, CLOUD, None); stars(k, c, R * 0.985, 80, 26, energy=0.9); facing(k, "moon", c, 250, 30, R * 0.96, 20, 20, (0.95, 0.88, 1.0)); f = [(a, b, e, d) for a, b, e, d, *_ in footprints(k)[4:8]]; gap = lambda x, z, s: any(a - s < x < e + s and b - s < z < d + s for a, b, e, d in f)                      # noqa: E731
        ring(k, "bank:0", c, R * 0.95, y - 6, 34, 6, (1.0, 0.86, 0.90), 10); ring(k, "bank:1", c, R * 0.82, y - 9, 30, 6, (0.92, 0.82, 0.98), 40); sea(k, c, y, R, W, fl, 22, n=44, gap=gap)
        if key == "07":                                                      # it gets lighter as you climb: islands of cloud on the way
            for i, (a, q, h, s) in enumerate(((200, 44, 34, 7), (285, 52, 45, 9), (120, 46, 52, 8), (330, 60, 60, 10), (170, 60, 66, 9), (60, 48, 40, 7), (240, 58, 74, 8))):
                x, z = c[0] + q * math.sin(math.radians(a)), c[2] + q * math.cos(math.radians(a)); clump(k, x, h, z, s, ("#fff4ea", "#f0cfe4", "#b89ade") if h > 50 else W, seed=20 + i, n=5)
            ring(k, "bank:0", c, R * 0.90, 34, 30, 6, (1.0, 0.80, 0.84), 70); ring(k, "bank:1", c, R * 0.86, 46, 26, 6, (1.0, 0.84, 0.86), 15)
        [facing(k, "birds", c, a, e, R * 0.6, 8, 8) for a, e in ((330, 14), (100, 20))]; facing(k, "balloon", c, 300, 20, R * 0.42, 7, 7); facing(k, "balloon", c, 80, 31, R * 0.6, 7, 7)
    else:
        y = {"08": r.y - 8.0, "09": r.y - 7.0, "10": r.y - 11.0}[key]; W = ("#fff8ea", "#ffd0c4", "#e09ac8"); fl = ("#f0a8c8", "#f6b8c4", "#ffcab8", "#ffe0a8"); dome(k, c, R, DAWN, SUN_AT); key == "10" and facing(k, "sun", c, SUN_AT, 13.0, R * 0.975, 44, 44); stars(k, c, R * 0.985, 26 if key != "10" else 14, 40, energy=0.9)
        f = [(a, b, e, d) for a, b, e, d, *_ in footprints(k)[6:10]]; gap = lambda x, z, s: any(a - s < x < e + s and b - s < z < d + s for a, b, e, d in f)                                                          # noqa: E731
        ring(k, "bank:0", c, R * 0.95, y - 5, 30, 6, (1.0, 0.86, 0.80), 34); ring(k, "bank:1", c, R * 0.80, y - 9, 25, 6, (1.0, 0.92, 0.90), 5); sea(k, c, y, R, W, fl, 24 if key != "10" else 34, n=44, gap=gap if key != "10" else None, tall=0.4)
        [facing(k, "puff:%d" % (i % 2), c, a, e, R * (0.9 - 0.05 * i), 26, 13, (1.0, 0.92, 0.92)) for i, (a, e) in enumerate(((30, 24), (75, 33), (190, 28), (235, 22), (290, 30), (340, 38)))]; [facing(k, "birds", c, a, e, R * 0.6, 8, 8) for a, e in ((200, 14), (30, 19))]; [facing(k, "balloon", c, a, e, R * q, 7, 7) for a, e, q in ((320, 18, 0.40), (170, 26, 0.55), (250, 15, 0.6))]
    if key != "10":
        tower_for(k, key, c, R)
