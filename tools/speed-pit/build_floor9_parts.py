"""build_floor9_parts - what a city is made of, floor 9 of THE PIT (BLOCK PARTY): houses that lean in, windows with people, cars, neon shapes,
lamps and their light on wet streets, fire escapes, water tanks. All built from the kit's own pieces."""
import math

import numpy as np

import pitkit as pk
from pitkit import frame, mf, octa, rgb, rod, unit  # noqa: F401

GRAB, WEAK, PINK, ORANGE, MINT, GOLD, CREAM, VIOLET, SKYB, RED = "#ffd21e", "#ff3d94", "#ff5fae", "#ff9a3a", "#7dffd0", "#ffc23a", "#fff0d0", "#a070ff", "#5ac8ff", "#ff4a5a"
UP3 = np.array([0, 1.0, 0])


# =============================================================================================== flat things
def fan(P, n):
    """A flat outline as one face that looks along n."""
    P = np.asarray(P, float); n = unit(np.asarray(n, float)); I = np.array([(0, i, i + 1) for i in range(1, len(P) - 1)]); f = sum(np.cross(P[b] - P[a], P[c] - P[a]) for a, b, c in I); I = I if f @ n > 0 else I[:, ::-1]; return mf.Mesh(P, I, np.tile(n, (len(P), 1)), np.zeros((len(P), 2)))


def both(k, P, n, c, d=None, t=0.012):
    """A thin thing seen from both sides: cloth, a leaf. The two faces lie a finger apart."""
    n = unit(np.asarray(n, float)); P = np.asarray(P, float); k.P(fan(P, n), c); k.P(fan(P - n * t, -n), rgb(c) * 0.55 if d is None else d)


def shape(P, n, holes=()):
    """Any flat outline (may be hollowed or bent in), triangles by the kit: P is (x, y) in the plane z = 0, n = +1 or -1."""
    P = [tuple(map(float, q)) for q in P]; V, I = pk.mf.triangulate(P, list(holes)) if hasattr(pk.mf, "triangulate") else (None, None); V, I = np.asarray(V, float), np.asarray(I, int); Q = np.c_[V[:, 0], V[:, 1], np.zeros(len(V))]; f = np.cross(Q[I[:, 1]] - Q[I[:, 0]], Q[I[:, 2]] - Q[I[:, 0]])[:, 2]; I = np.where((f * n < 0)[:, None], I[:, ::-1], I); return mf.Mesh(Q, I, np.tile([0, 0, float(n)], (len(Q), 1)), np.zeros((len(Q), 2)))


def soft(k, x, z, yaw, L, w, color, a=0.4, y=0.03):
    """Light that lies in wet asphalt: a streak without edges."""
    c = rgb(color); P, C, I = [], [], []; s, t = math.sin(math.radians(yaw)), math.cos(math.radians(yaw)); q = ((-0.5, 0.0), (-0.32, 0.7), (0.0, 1.0), (0.3, 0.55), (0.5, 0.0))
    for v, e in q:
        for u, f in ((-0.5, 0.0), (-0.2, 0.8), (0.2, 0.8), (0.5, 0.0)):
            P.append((x + s * v * L + t * u * w, y, z + t * v * L - s * u * w)); C.append((*c, a * e * f))
    for i in range(4):
        for j in range(3):
            b = i * 4 + j; I += [(b, b + 1, b + 5), (b, b + 5, b + 4)]
    P, I = np.array(P, float), np.array(I); I = I if np.cross(P[I[0, 1]] - P[I[0, 0]], P[I[0, 2]] - P[I[0, 0]])[1] > 0 else I[:, ::-1]; m = mf.Mesh(P, I, np.tile(UP3, (len(P), 1)), np.zeros((len(P), 2))); m.C[:] = np.float32(C); k.B("beam", m)


def wet(k, x, z, yaw, L, w, color, a=0.42, y=0.03, seed=0):
    """A lamp in the wet street: the soft streak and three broken strokes of clean color in it."""
    soft(k, x, z, yaw, L, w, color, a, y); g = np.random.default_rng(int(seed + abs(x) * 7 + abs(z) * 13)); s, t = math.sin(math.radians(yaw)), math.cos(math.radians(yaw)); c = rgb(color) * 0.55 + 0.45 * rgb("#fff4e0")
    for v, l, u in ((-0.24, 0.16, 0.05), (-0.02, 0.24, -0.05), (0.22, 0.10, 0.08)):
        v += g.uniform(-0.04, 0.04); b = w * g.uniform(0.05, 0.09); Q = [(u * w - b, v * L - l * L / 2), (u * w + b, v * L - l * L / 2 + 0.05), (u * w + b * 0.7, v * L + l * L / 2), (u * w - b * 0.8, v * L + l * L / 2 - 0.05)]; k.glow(fan([(x + s * q + t * p, y + 0.006, z + t * q - s * p) for p, q in Q], UP3), np.clip(c * 0.8, 0, 1))


def pool(k, x, z, r, color, a=0.35, y=0.035):
    """A round pool of light."""
    n = 12; t = np.arange(n) * 2 * math.pi / n; P = np.concatenate([[(x, y, z)], np.stack([x + r * 0.5 * np.sin(t), 0 * t + y, z + r * 0.5 * np.cos(t)], 1), np.stack([x + r * np.sin(t), 0 * t + y, z + r * np.cos(t)], 1)]); I = [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)] + [q for i in range(n) for q in ((1 + i, 1 + n + i, 1 + n + (i + 1) % n), (1 + i, 1 + n + (i + 1) % n, 1 + (i + 1) % n))]; C = np.ones((len(P), 4)); C[:, :3] = rgb(color); C[:, 3] = np.r_[a, np.full(n, a * 0.62), np.zeros(n)]
    I = np.array(I); I = I if np.cross(P[I[0, 1]] - P[I[0, 0]], P[I[0, 2]] - P[I[0, 0]])[1] > 0 else I[:, ::-1]; m = mf.Mesh(P, I, np.tile(UP3, (len(P), 1)), np.zeros((len(P), 2))); m.C[:] = np.float32(C); k.B("beam", m)


def steam(k, x, z, y=0.0, h=3.0, r=0.7, color="#e8dcff", a=0.30):
    """Warm air out of a lid."""
    k.light_beam((x, y, z), (x + 0.12 * h, y + h, z + 0.05 * h), r * 0.35, r, color, a, 0.0, 2)


# =============================================================================================== houses
def face(k, a, b, y0, y1, look, tilt=(0.0, 0.0), step=2.6, solid=True, thick=0.6, both=False):
    """A wall from a to b (x, z); standing in front of it a is on the left. tilt: how far its upper edge hangs over (x, z)."""
    a, b = np.array([a[0], y0, a[1]], float), np.array([b[0], y0, b[1]], float); L = float(np.linalg.norm(b - a)); u = (b - a) / L; H = y1 - y0; T = np.array([tilt[0], H, tilt[1]], float); n = unit(np.cross(u, T)); nu, nv = max(1, int(round(L / step))) + 1, max(1, int(round(H / step))) + 1
    U, V = np.meshgrid(np.linspace(0, L, nu), np.linspace(0, 1, nv), indexing="ij"); U, V = U.ravel(), V.ravel(); P = a + U[:, None] * u + V[:, None] * T; I = np.array([t for i in range(nu - 1) for j in range(nv - 1) for q in [i * nv + j] for t in ((q, q + nv, q + nv + 1), (q, q + nv + 1, q + 1))]); f = np.cross(P[I[0, 1]] - P[I[0, 0]], P[I[0, 2]] - P[I[0, 0]]); I = I if f @ n > 0 else I[:, ::-1]
    m = mf.Mesh(P, I, np.tile(n, (len(P), 1)), np.stack([U + a[0] + a[2], V * H], 1)); k._skin(m if k.M is None else m.transform(k.M), look, k.cur, collide=None)
    if solid:                                                                # the solid part leans like the wall
        M = frame((a + b) / 2 + T / 2 - n * thick / 2, n, unit(T)); old = k.M; k.M = M if old is None else old @ M; k.block((0, 0, 0), (L, float(np.linalg.norm(T)), thick), "stone house"); k.M = old
    return a, u, T, n, L, H


def ledge(w, h, d, ends=True):
    """A window sill: a box without the side at the wall (nobody ever sees it); far away also without its two ends."""
    m = mf.box(w, h, d); P, I = np.asarray(m.P), np.asarray(m.I).reshape(-1, 3); n = np.cross(P[I[:, 1]] - P[I[:, 0]], P[I[:, 2]] - P[I[:, 0]]); n = n / np.linalg.norm(n, axis=1)[:, None]; I = I[(n[:, 2] > -0.5) & (ends | (np.abs(n[:, 0]) < 0.5))]; use, new = np.unique(I, return_inverse=True)
    return mf.Mesh(P[use], new.reshape(-1, 3), np.asarray(m.N)[use], np.asarray(m.UV)[use])


def windows(k, F, seed=0, lit=0.55, w=1.15, h=1.5, pitch=2.6, floor=3.2, first=1.0, last=0.9, sills=4, skip=None, tint=(1, 1, 1), margin=0.5, only=None, ends=True):
    """Windows on a wall that `face` returned: people, curtains, dark glass."""
    a, u, T, n, L, H = F; g = np.random.default_rng(seed + 17); c = max(1, int((L - 2 * margin + 0.6) / pitch)); o = (L - (c - 1) * pitch) / 2; y = first; row = 0; t_ = unit(T)
    while y + h < H - last + 0.6:
        for i in range(c):
            s = o + i * pitch; p = a + u * s + T * (y + h / 2) / H; r = g.random(); q = int(g.integers(0, 20)) if r < lit * 0.72 else int(g.integers(20, 24)) if r < lit else int(g.integers(24, 32)); v = g.random()
            if skip and skip(s, y):
                continue
            k.card("win:%d" % (q if only is None else only[(i + row * 3) % len(only)]), p, n, w, h, up=t_, off=0.035, tint=np.array(tint) * (0.86 + 0.14 * v))
            if row < sills:
                with k.here():
                    M = frame(p - t_ * (h / 2 + 0.10) + n * 0.10, n, t_); k.P(ledge(w + 0.34, 0.12, 0.24, ends).transform(M), "#d8c8f0")
        y += floor; row += 1


def house(k, x0, z0, x1, z1, y0, y1, color, tilt=(0, 0), faces="nsew", lit=0.55, seed=0, roof="#5a4a9a", solid=True, sills=3, first=1.0, floor=3.2, pitch=2.6, trim=None, wins=None, step=2.6, look="front"):
    """A town house: painted fronts, windows, a cornice, a roof. Only the fronts in `faces` are built."""
    E = {"n": ((x0, z1), (x1, z1)), "s": ((x1, z0), (x0, z0)), "e": ((x1, z1), (x1, z0)), "w": ((x0, z0), (x0, z1))}; wins = faces if wins is None else wins; trim = trim or "#f0d8ff"
    for q in faces:
        F = face(k, *E[q], y0, y1, (look, color), tilt, step, solid=False); q in wins and windows(k, F, seed * 7 + ord(q), lit, first=first, floor=floor, pitch=pitch, sills=sills, ends=False)
    dx, dz = tilt; c = np.array([(x0 + x1) / 2 + dx, y1, (z0 + z1) / 2 + dz]); w, d = x1 - x0, z1 - z0
    with k.here(c[0], c[2], 0, y1):
        for q in faces:
            k.P({"n": mf.box(w + 0.5, 0.42, 0.34).move(0, -0.36, d / 2 + 0.06), "s": mf.box(w + 0.5, 0.42, 0.34).move(0, -0.36, -d / 2 - 0.06), "e": mf.box(0.34, 0.42, d + 0.5).move(w / 2 + 0.06, -0.36, 0), "w": mf.box(0.34, 0.42, d + 0.5).move(-w / 2 - 0.06, -0.36, 0)}[q], trim)
    roof and k.P(fan([(c[0] - w / 2, y1, c[2] - d / 2), (c[0] + w / 2, y1, c[2] - d / 2), (c[0] + w / 2, y1, c[2] + d / 2), (c[0] - w / 2, y1, c[2] + d / 2)], UP3), roof)
    if solid:
        k.block(((x0 + x1) / 2 + dx / 2, (y0 + y1) / 2, (z0 + z1) / 2 + dz / 2), (x1 - x0, y1 - y0, z1 - z0), "stone house")


def tower(k, x, z, w, d, y0, top, tint=(1, 1, 1), yaw=0.0, tilt=(0, 0), seed=0, rim="#7a5ae0", roof="#2a2468", hat=None, mat="blocks"):
    """A house of the far town: shines by itself, a thousand windows, two triangles a side."""
    s = 2.0; H = max(1, round((top - y0) / s)) * s; g = np.random.default_rng(seed + 5); t = np.asarray(tint, float) if not isinstance(tint, str) else rgb(tint)
    with k.here(x, z, yaw, 0.0):
        o = s * int(g.integers(0, 8)); v = s * int(g.integers(0, 8)); P, I, UV, N = [], [], [], []
        for a, b, L, n in (((-w / 2, d / 2), (w / 2, d / 2), w, (0, 0, 1)), ((w / 2, d / 2), (w / 2, -d / 2), d, (1, 0, 0)), ((w / 2, -d / 2), (-w / 2, -d / 2), w, (0, 0, -1)), ((-w / 2, -d / 2), (-w / 2, d / 2), d, (-1, 0, 0))):
            i = len(P); P += [(a[0], y0, a[1]), (b[0], y0, b[1]), (b[0] + tilt[0], top, b[1] + tilt[1]), (a[0] + tilt[0], top, a[1] + tilt[1])]; l = max(1, round(L / s)) * s; UV += [(o, v), (o + l, v), (o + l, v + H), (o, v + H)]; N += [n] * 4; I += [(i, i + 1, i + 2), (i, i + 2, i + 3)]; o += 3 * s
        P, N, I = np.array(P, float), np.array(N, float), np.array(I); f = np.cross(P[I[:, 1]] - P[I[:, 0]], P[I[:, 2]] - P[I[:, 0]]); I = np.where(((f * N[I[:, 0]]).sum(1) < 0)[:, None], I[:, ::-1], I); k.B(mat, mf.Mesh(P, I, N, np.array(UV)), t)
        with k.here(tilt[0], tilt[1], 0, 0.0):
            k.glow(mf.box(w + 0.5, 0.6, d + 0.5).move(0, top - 0.1, 0), rgb(rim) * t); k.glow(mf.box(w - 0.5, 0.05, d - 0.5).move(0, top + 0.5, 0), rgb(roof) * t)
            if hat == "tank":
                r = min(w, d) * 0.20; k.glow(mf.lathe([(r, 0), (r, r * 1.6), (0, r * 2.5)], 8).move(w * 0.18, top + r * 0.9, 0), "#171540"); [k.glow(rod((w * 0.18 + e * r * 0.7, top, 0), (w * 0.18 + e * r * 0.7, top + r, 0), 0.12), "#171540") for e in (-1, 1)]
            elif hat == "spire":
                r = min(w, d) * 0.38; k.glow(mf.lathe([(r, 0), (r * 0.8, r * 0.8), (r * 0.16, r * 2.2), (0.0, r * 4.4)], 6).move(0, top + 0.4, 0), rgb("#4a3aa8") * t); k.glow(octa((0, top + 0.4 + r * 4.4, 0), 0.5), WEAK, 1.4)
            elif hat == "mast":
                k.glow(rod((0, top, 0), (0, top + 9, 0), 0.14), "#171540"); k.glow(octa((0, top + 9, 0), 0.42), WEAK, 1.4)


# =============================================================================================== cars
CAR = {  # outline of the side (z forward, y), height of the glass line, windows as (z0, z1), wheels, half width, flat roof (z0, z1, y)
    "wagon": ([(-2.3, 0.30), (2.3, 0.30), (2.36, 0.72), (2.2, 0.92), (1.15, 1.00), (0.62, 1.50), (-2.18, 1.50), (-2.34, 0.95)], 0.98, ((-2.0, -1.0), (-0.9, -0.1), (0.0, 0.72)), (-1.45, 1.45), 0.92, (-2.2, 0.62, 1.50)),
    "van": ([(-2.5, 0.34), (2.4, 0.34), (2.46, 0.95), (2.1, 1.20), (1.62, 2.02), (-2.44, 2.10), (-2.52, 0.9)], 1.24, ((0.55, 1.72),), (-1.6, 1.55), 1.0, (-2.44, 1.6, 2.06)),
    "bubble": ([(-1.5, 0.30), (1.5, 0.30), (1.62, 0.70), (1.30, 0.98), (0.72, 1.42), (0.0, 1.56), (-0.8, 1.44), (-1.40, 1.02), (-1.62, 0.66)], 0.98, ((-1.05, -0.08), (0.04, 0.98)), (-0.98, 0.98), 0.80, (-0.7, 0.6, 1.5)),
    "sedan": ([(-2.3, 0.30), (2.3, 0.30), (2.38, 0.70), (2.2, 0.90), (1.10, 0.98), (0.50, 1.44), (-0.95, 1.46), (-1.62, 1.02), (-2.3, 0.94), (-2.4, 0.66)], 0.96, ((-1.30, -0.30), (-0.20, 0.72)), (-1.45, 1.45), 0.92, (-1.0, 0.5, 1.45)),
    "pickup": ([(-2.5, 0.40), (2.4, 0.40), (2.46, 0.90), (2.3, 1.08), (1.35, 1.14), (0.90, 1.70), (-0.30, 1.72), (-0.44, 1.10), (-2.5, 1.10)], 1.14, ((-0.14, 1.04),), (-1.6, 1.55), 0.96, (-0.3, 0.9, 1.7)),
    "bus": ([(-5.2, 0.36), (5.1, 0.36), (5.2, 1.0), (5.06, 2.70), (4.8, 2.86), (-5.0, 2.86), (-5.2, 2.60)], 1.30, tuple((-4.7 + 1.55 * i, -3.45 + 1.55 * i) for i in range(6)), (-3.4, 3.3), 1.22, (-5.1, 4.9, 2.86))}


def car(k, kind, x, z, yaw=0.0, tint="#e8443a", y=0.0, solid=True, lamps=True, inside=None, roll=0.0, stripe=None):
    """A car that has stood here since Tuesday. Looks along +z."""
    side, glass, wins, wheels, hw, (r0, r1, ry) = CAR[kind]; P = np.array(side, float); top = P[:, 1].max(); wid = np.where(P[:, 1] > glass, hw - 0.16 * (P[:, 1] - glass) / max(top - glass, 0.1), hw); c = rgb(tint); n = len(P)
    with k.here(x, z, yaw, y, roll=roll):
        S = shape(P, 1); idx = np.array([int(np.argmin(np.linalg.norm(P - q[:2], axis=1))) for q in S.P])
        for s in (-1, 1):
            Q = np.array([(s * wid[i], P[i, 1], P[i, 0]) for i in idx]); I = S.I; f = np.cross(Q[I[:, 1]] - Q[I[:, 0]], Q[I[:, 2]] - Q[I[:, 0]])[:, 0]; I = np.where((f * s < 0)[:, None], I[:, ::-1], I); k.P(mf.Mesh(Q, I, np.tile([float(s), 0.12, 0], (len(Q), 1)), np.zeros((len(Q), 2))), c * 0.92)
        for i in range(1, n):
            j = (i + 1) % n; a, b = P[i], P[j]; Q = np.array([(-wid[i], a[1], a[0]), (wid[i], a[1], a[0]), (wid[j], b[1], b[0]), (-wid[j], b[1], b[0])]); d = b - a; nn = np.array([0, d[0], -d[1]]); nn = nn if nn @ ((Q.mean(0) - [0, top * 0.5, 0]) * [0, 1, 1]) > 0 else -nn; glassy = min(a[1], b[1]) > glass - 0.12 and abs(d[1]) > 0.30; k.P(fan(Q, nn), "#232a68" if glassy else c * (1.0 if nn[1] > 0.3 else 0.84))
            if glassy:
                m = Q * [0.84, 1, 1]; e = m.mean(0); k.glow(fan(e + (m - e) * [1, 0.80, 0.80] + unit(nn) * 0.012, nn), inside or ("#3d4ea8" if nn[2] > 0 else "#33408e"))
        for a, b in wins:
            for s in (-1, 1):
                y0, y1 = glass + 0.04, top - 0.12; X = lambda v: s * (hw - 0.16 * (v - glass) / max(top - glass, 0.1) + 0.012); q0, q1 = (a + 0.06, b - 0.04); cut = 0.0 if kind == "bus" or b < 0.5 else 0.42; k.glow(fan([(X(y0), y0, a), (X(y0), y0, b), (X(y1), y1, q1 - cut), (X(y1), y1, q0)], (s, 0.12, 0)), inside or "#2f3a86"); inside or k.glow(fan([(X(y0) + s * 0.004, y0 + 0.02, a + 0.12), (X(y0) + s * 0.004, y0 + 0.02, a + 0.26), (X(y1) + s * 0.004, y1 - 0.02, a + 0.50), (X(y1) + s * 0.004, y1 - 0.02, a + 0.36)], (s, 0.12, 0)), "#6a7ad8")          # noqa: B023,E731
        for w in wheels:
            for s in (-1, 1):
                k.T("rubber", mf.cylinder(0.36, 0.22, 10).move(0, -0.11, 0).rotate(z=90).move(s * (hw - 0.05), 0.36, w)); k.P(mf.disc(0.19, 8).rotate(z=-90 * s).move(s * (hw + 0.067), 0.36, w), "#e8e0f8")
        z1, z0 = P[:, 0].max(), P[:, 0].min(); stripe and [k.P(fan([(s * (hw + 0.008), 0.62, z0 + 0.1), (s * (hw + 0.008), 0.62, z1 - 0.12), (s * (hw + 0.008), 0.76, z1 - 0.16), (s * (hw + 0.008), 0.76, z0 + 0.1)], (s, 0, 0)), stripe) for s in (-1, 1)]
        for s in (-1, 1):
            k.glow(mf.box(0.36, 0.20, 0.06).move(s * (hw - 0.26), 0.60, z1 - 0.03), "#fff0c0" if lamps else "#8a86b8", 1.15); k.glow(mf.box(0.26, 0.16, 0.06).move(s * (hw - 0.22), 0.66, z0 + 0.03), "#ff3a4a" if lamps else "#8a2a48", 1.1)
        [k.T("steel", mf.box(hw * 2 + 0.06, 0.16, 0.14).move(0, 0.34, e)) for e in (z0 - 0.03, z1 + 0.03)]
        if solid:
            if kind in ("van", "bus", "wagon"):
                k.block((0, ry / 2, (r0 + r1) / 2), (hw * 2 - 0.12, ry, r1 - r0), "metal car"); r1 < z1 - 0.3 and k.block((0, glass / 2, (r1 + z1) / 2), (hw * 2, glass, z1 - r1), "metal car")
            else:
                k.block((0, glass / 2, (z0 + z1) / 2), (hw * 2, glass, z1 - z0), "metal car"); k.block((0, ry / 2, (r0 + r1) / 2), (hw * 2 - 0.3, ry, r1 - r0), "metal car")


# =============================================================================================== neon shapes without words: outlines in a 1 x 1 field, middle (0, 0)
def _o(cx, cy, rx, ry=None, a0=0, a1=360, n=16):
    t = np.radians(np.linspace(a0, a1, n + (0 if a1 - a0 >= 360 else 1), endpoint=a1 - a0 < 360)); ry = rx if ry is None else ry; return [(cx + rx * math.cos(a), cy + ry * math.sin(a)) for a in t]


SHAPES = {
    "down": [([(0.12, 0.5), (0.12, -0.08), (0.34, -0.08), (0.0, -0.5), (-0.34, -0.08), (-0.12, -0.08), (-0.12, 0.5)], 1)],
    "arrow": [([(-0.5, 0.12), (0.08, 0.12), (0.08, 0.34), (0.5, 0.0), (0.08, -0.34), (0.08, -0.12), (-0.5, -0.12)], 1)],
    "note": [(_o(-0.26, -0.34, 0.15, 0.12), 1), ([(-0.11, -0.34), (-0.11, 0.42), (0.40, 0.50), (0.40, -0.22)], 0), (_o(0.25, -0.24, 0.15, 0.12), 1), ([(-0.11, 0.24), (0.40, 0.32)], 0)],
    "moon": [(_o(0, 0, 0.46, None, 50, 310, 16) + _o(0.20, 0.0, 0.36, None, 280, 80, 10), 1), ([(0.24, 0.10), (0.30, 0.0), (0.24, -0.10), (0.18, 0.0)], 1)],
    "heart": [([(0, -0.46), (-0.40, -0.06), (-0.46, 0.20), (-0.32, 0.40), (-0.12, 0.38), (0, 0.20), (0.12, 0.38), (0.32, 0.40), (0.46, 0.20), (0.40, -0.06)], 1)],
    "bolt": [([(0.12, 0.5), (-0.30, -0.06), (-0.02, -0.06), (-0.14, -0.5), (0.30, 0.10), (0.02, 0.10)], 1)],
    "glass": [([(-0.42, 0.40), (0.42, 0.40), (0.0, -0.06)], 1), ([(0.0, -0.06), (0.0, -0.44)], 0), ([(-0.22, -0.46), (0.22, -0.46)], 0), (_o(0.12, 0.22, 0.09), 1), ([(-0.05, 0.10), (0.36, 0.56)], 0)],
    "fish": [(_o(-0.08, 0, 0.36, 0.22, 20, 340, 14) + [(0.50, -0.24), (0.42, 0.0), (0.50, 0.24)], 1), (_o(-0.26, 0.06, 0.035, None, n=6), 1)],
    "eye": [([(-0.5, 0.0), (-0.25, 0.22), (0.0, 0.29), (0.25, 0.22), (0.5, 0.0), (0.25, -0.22), (0.0, -0.29), (-0.25, -0.22)], 1), (_o(0, 0, 0.16, n=12), 1)],
    "shoe": [([(-0.44, 0.38), (-0.10, 0.36), (0.02, 0.10), (0.42, -0.04), (0.48, -0.26), (-0.44, -0.26)], 1), ([(-0.44, -0.36), (0.50, -0.36)], 0), ([(-0.02, 0.18), (0.10, 0.26)], 0), ([(0.08, 0.10), (0.20, 0.18)], 0)],
    "hand": [([(-0.20, -0.5), (-0.24, -0.10), (-0.42, 0.10), (-0.32, 0.18), (-0.20, 0.06), (-0.20, 0.46), (-0.08, 0.46), (-0.06, 0.12), (0.02, 0.50), (0.14, 0.50), (0.12, 0.12), (0.24, 0.40), (0.34, 0.36), (0.24, -0.10), (0.20, -0.5)], 1)],
    "cone": [([(-0.30, 0.06), (0.30, 0.06), (0.0, -0.5)], 1), (_o(0, 0.20, 0.27, 0.24, 0, 180, 9), 0), ([(-0.15, 0.06), (0.10, -0.32)], 0), ([(0.15, 0.06), (-0.10, -0.32)], 0)],
    "drum": [(_o(0, 0.18, 0.42, 0.13, n=14), 1), ([(-0.42, 0.18), (-0.34, -0.36)], 0), ([(0.42, 0.18), (0.34, -0.36)], 0), (_o(0, -0.36, 0.34, 0.10, 180, 360, 8), 0), ([(-0.40, 0.10), (-0.18, -0.42), (0.0, 0.05), (0.18, -0.42), (0.40, 0.10)], 0), ([(-0.36, 0.52), (0.05, 0.22)], 0), ([(0.36, 0.52), (-0.02, 0.24)], 0)]}


def neon(k, name, p, n, size, color, power=6.0, reach=9.0, r=None, wall=0.12, color2=None, board=None, halo=0.24):
    """A shape made of light tubes, `size` meters high, its middle at p, looking along n. board: a dark plate behind it."""
    p, n = np.asarray(p, float), unit(np.asarray(n, float)); r = r or max(0.03, size * 0.016); u = unit(np.cross(UP3, n)); v = np.cross(n, u)
    if board:
        q = size * 0.62; k.P(mf.box(2 * q, 2 * q, 0.10).move(0, -q, -0.05).transform(frame(p, n)), board)
    for i, (Q, closed) in enumerate(SHAPES[name]):
        W = [p + n * wall + u * a * size + v * b * size for a, b in Q]; W = W + W[:1] if closed else W; c = color if i == 0 or not color2 else color2
        for a, b in zip(W[:-1], W[1:]):
            d = unit(b - a) * r * 0.6; k.glow(rod(a - d, b + d, r), np.clip(rgb(c) * 0.75 + 0.25, 0, 1), 1.1)
    halo and k.halo(p + n * wall, size * 0.95, color, halo, n)
    power and k.lamp(p + n * max(0.8, size * 0.4), color, power, reach)


def sign(k, q, p, n, w, color="#ffcf7a", power=5.0, reach=8.0, side=False):
    """A shining box with a picture that says what the shop sells."""
    p, n = np.asarray(p, float), unit(np.asarray(n, float)); M = frame(p, n); h = w / 2; k.T("black", mf.box(w + 0.16, h + 0.16, 0.26).move(0, -(h + 0.16) / 2, -0.14).transform(M)); k.card(q if isinstance(q, str) else "sg:%d" % q, p, n, w, h); side and k.card(q if isinstance(q, str) else "sg:%d" % q, p - n * 0.28, -n, w, h); power and k.lamp(p + n * 1.0, color, power, reach)


def shop(k, x, z, yaw, y=0.0, w=6.0, q=0, door=0, tint="#c8344a", stripe="#fff0e0", glow="#ffd98a", win=None, h=3.0, power=7.0, solid=False):
    """The ground floor of a house: a lit window, a door, an awning, a sign. Looks along +z, its wall lies at z = 0."""
    with k.here(x, z, yaw, y):
        a, b = -w / 2 + 0.25, w / 2 - 1.6; k.T("black", mf.box(b - a + 0.2, 1.9, 0.08).move((a + b) / 2, 0.45, 0.02)); m = max(1, int(round((b - a) / 1.7))); s = (b - a) / m; [k.card((win or ("win:%d" % ((q * 5 + 3 * i + 1) % 20))), (a + s * (i + 0.5), 1.4, 0.07), (0, 0, 1), s - 0.06, 1.75) for i in range(m)]; k.card("door9:%d" % door, (w / 2 - 0.85, 1.12, 0.05), (0, 0, 1), 1.1, 2.24); k.P(mf.box(1.4, 0.14, 0.5).move(w / 2 - 0.85, 0, 0.2), "#b8a8e0")
        n = max(3, int(w / 0.8)); s = w / n                                  # the awning
        for i in range(n):
            c = tint if i % 2 else stripe; P = [(-w / 2 + s * i, h, 0.06), (-w / 2 + s * (i + 1), h, 0.06), (-w / 2 + s * (i + 1), h - 0.55, 1.25), (-w / 2 + s * i, h - 0.55, 1.25)]; both(k, P, (0, 1, 0.45), c); k.P(fan([P[3], P[2], (P[2][0], h - 0.85, 1.27), ((P[2][0] + P[3][0]) / 2, h - 0.95, 1.27), (P[3][0], h - 0.85, 1.27)], (0, 0, 1)), c); k.P(fan([P[3], P[2], (P[2][0], h - 0.85, 1.25), ((P[2][0] + P[3][0]) / 2, h - 0.95, 1.25), (P[3][0], h - 0.85, 1.25)], (0, 0, -1)), rgb(c) * 0.5)
        sign(k, q, (-0.3, h + 0.95, 0.30), (0, 0, 1), min(3.0, w * 0.55), glow, 0); power and k.lamp((0, 1.7, 1.6), glow, power, 8.0); solid and k.block((0, h / 2, -0.2), (w, h, 0.4), "stone shop")


# =============================================================================================== things of the street
def lamp9(k, x, z, y=0.0, yaw=0.0, h=5.2, color="#ffb45a", power=26.0, reach=14.0, arm=1.3, solid=True, spill=True, tint="#3a3f8a"):
    """A street lamp with a crooked neck: like a trombone that listens."""
    with k.here(x, z, yaw, y):
        k.T("iron", mf.lathe([(0.24, 0), (0.20, 0.5), (0.09, 0.7), (0.075, h)], 7, cap_ends=False), tint); Q = [(0, h, 0), (0, h + 0.5, 0.18), (0, h + 0.72, arm * 0.55), (0, h + 0.55, arm)]; [k.T("iron", rod(a, b, 0.07), tint) for a, b in zip(Q[:-1], Q[1:])]; k.T("iron", mf.lathe([(0.40, 0.0), (0.16, 0.34), (0.0, 0.40)], 8, cap_ends=False).move(0, h + 0.22, arm), tint); k.glow(mf.disc(0.40, 8).flip().move(0, h + 0.22, arm), "#ffd9a0"); k.glow(mf.sphere(0.21, 8, 5).move(0, h + 0.18, arm), "#fff2d0", 1.3); k.halo((0, h + 0.15, arm), 1.5, color, 0.40); k.lamp((0, h, arm), color, power, reach); solid and k.block((0, h / 2, 0), (0.3, h, 0.3), "metal lamp")
        if spill:
            pool(k, 0, arm, 2.3, color, 0.30)


def bin9(k, x, z, y=0.0, tint="#7a8ac8", lid=True, solid=True, yaw=0.0):
    """A trash can. Something in it breathes."""
    with k.here(x, z, yaw, y):
        k.T("steel", mf.lathe([(0.36, 0), (0.42, 0.95), (0.45, 0.98)], 10, cap_ends=False), tint); [k.T("steel", mf.torus(0.40 + 0.02 * i, 0.025, 10, 3).move(0, 0.25 + 0.35 * i, 0), tint) for i in (0, 1)]; lid and k.T("steel", mf.lathe([(0.50, 0.0), (0.46, 0.08), (0.0, 0.18)], 10, cap_ends=False).move(0, 0.98, 0), "#98a8e0"); k.T("black", mf.disc(0.40, 10).move(0, 0.92, 0)); solid and k.block((0, 0.5, 0), (0.8, 1.0, 0.8), "metal can")


def tank9(k, x, z, y, r=2.2, h=3.2, legs=2.4, tint=(1, 1, 1), hat="#6a5ad0", solid=True, rim="#c08a6a"):
    """A water tank on legs with a pointed hat. y: the roof it stands on."""
    import build_floor4_sky as heaven
    k.B("props", heaven.barrel(k, r, h, 16).move(x, y + legs, z), tint); k.T("black", mf.disc(r, 16).flip().move(x, y + legs, z)); k.T("rust", mf.cylinder(r + 0.12, 0.2, 16).move(x, y + legs + h - 0.16, z), rim); hat and k.P(mf.lathe([(r * 1.16, 0.0), (r * 0.5, r * 0.42), (0.0, r * 0.80)], 14, cap_ends=False).move(x, y + legs + h, z), hat); hat and k.T("black", mf.disc(r * 1.16, 14).flip().move(x, y + legs + h, z))
    for a in (45, 135, 225, 315):
        s, t = math.sin(math.radians(a)), math.cos(math.radians(a)); k.T("iron", mf.beam((x + s * r * 0.75, y + legs, z + t * r * 0.75), (x + s * r * 0.92, y, z + t * r * 0.92), 0.2, 0.2)); solid and k.block((x + s * r * 0.84, y + legs / 2, z + t * r * 0.84), (0.3, legs, 0.3), "metal leg")
    solid and k.block((x, y + legs + h / 2, z), (r * 1.72, h, r * 1.72), "wood tank")


def laundry(k, a, b, sag=0.5, size=0.95, seed=0, n=None, tint=1.0):
    """A line across a street and everything a family wears."""
    a, b = np.asarray(a, float), np.asarray(b, float); k.cable(a, b, sag, 0.014, "#e8e0ff"); L = float(np.linalg.norm(b - a)); n = n or max(2, int(L / (size * 1.05))); d = unit((b - a) * [1, 0, 1]); nn = np.cross(UP3, d); g = np.random.default_rng(seed)
    for i in range(n):
        t = (i + 0.5) / n; p = a + (b - a) * t - [0, sag * 4 * t * (1 - t), 0]; s = size * float(g.uniform(0.85, 1.15)); k.decal(p - [0, s * 0.49, 0], nn, s, "cloth:%d" % ((i * 5 + seed) % 6), (0, 1, 0), float(g.uniform(-5, 5)), np.array([1.0, 1, 1]) * tint, 0.0, 1.0); k.decal(p - [0, s * 0.49, 0], -nn, s, "cloth:%d" % ((i * 5 + seed) % 6), (0, 1, 0), float(g.uniform(-5, 5)), np.array([0.9, 0.86, 1]) * tint, 0.01, 1.0)


def light(k, x, z, yaw, y=0.0, h=3.4, on="red", solid=True, face_=True, tint="#ffd23a"):
    """The post of a traffic light; the light itself is a Prop of the script (mark `light`)."""
    with k.here(x, z, yaw, y):
        k.T("iron", mf.lathe([(0.20, 0), (0.16, 0.4), (0.08, 0.6), (0.08, h)], 7, cap_ends=False), "#3a3f8a"); solid and k.block((0, h / 2, 0), (0.3, h, 0.3), "metal post")
        if face_:
            k.P(mf.box(0.46, 1.25, 0.36).move(0, h - 0.1, 0.0), tint); [k.glow(mf.disc(0.15, 10).rotate(x=90).move(0, h + 0.95 - 0.38 * i, 0.19), c if n == on else "#3a2a50", 1.2) for i, (n, c) in enumerate((("red", "#ff3a4a"), ("yellow", "#ffc23a"), ("green", "#5affa0")))]


def stairs(k, p0, p1, width, tread, rails=True, tint="#4a4a98"):
    """The kit's flight with a closed underside."""
    k.steps(p0, p1, width, tread, rails=rails); a, b = np.asarray(p0, float), np.asarray(p1, float); n = unit(np.cross(b - a, np.cross(UP3, b - a))); n = n if n[1] > 0 else -n; k.T("iron", mf.beam(tuple(a - n * 0.035), tuple(b - n * 0.035), width + 0.04, 0.05), tint)


def skylight(k, x, z, y=0.0, yaw=0.0, w=3.0, d=1.8, h=0.95, color="#ffc46a", seed=0, power=20.0, solid=True):
    """A glass roof on a roof: somebody has a light on down there. Chest high: cover."""
    with k.here(x, z, yaw, y):
        k.P(mf.box(w, h - 0.35, d), "#5a4ab8"); k.P(mf.box(w + 0.14, 0.10, d + 0.14).move(0, h - 0.42, 0), "#d8c0ff"); a, b, t, u = w / 2, d / 2, h - 0.32, h + 0.15; c = rgb(color)
        for s in (-1, 1):
            k.glow(fan([(-a, t, s * b), (a, t, s * b), (a, u, 0), (-a, u, 0)], (0, 1, s)), c * (1.0 if s > 0 else 0.92), 1.05); k.glow(fan([(s * a, t, -b), (s * a, t, b), (s * a, u, 0)], (s, 0, 0)), c * 0.86)
            for i in range(5):
                q = -a + w * i / 4; k.T("black", rod((q, t + 0.012, s * b), (q, u + 0.02, 0), 0.026))
        k.T("black", rod((-a, u + 0.02, 0), (a, u + 0.02, 0), 0.035)); g = np.random.default_rng(seed); q = g.uniform(-0.5, 0.3) * a; m = lambda e, v: (q + e, t + (u - t) * v, b * (1 - v) + 0.012)                          # noqa: E731
        k.glow(fan([m(0, 0.02), m(0.5, 0.02), m(0.42, 0.55), m(0.08, 0.55)], (0, 1, 1)), "#7a2a4a"); k.glow(fan([m(0.25 + 0.16 * math.sin(i), 0.72 + 0.16 * math.cos(i)) for i in np.arange(8) * math.pi / 4], (0, 1, 1)), "#7a2a4a")
        k.halo((0, u + 0.2, 0), w * 0.8, color, 0.22, (0, 1, 0)); k.lamp((0, u + 1.0, 0), color, power, 9.0); solid and k.block((0, h / 2, 0), (w, h, d), "glass skylight")


def skylight_flat(k, x, z, y=0.0, yaw=0.0, w=3.0, d=1.8, color="#ffc46a", power=20.0):
    """The same window let into the roof: as high as a doorstep, nobody who comes down on a rope gets stuck on it."""
    with k.here(x, z, yaw, y):
        k.P(mf.box(w, 0.11, d), "#5a4ab8"); k.P(mf.box(w + 0.12, 0.05, d + 0.12).move(0, 0.08, 0), "#d8c0ff"); a, b, t, u = w / 2 - 0.12, d / 2 - 0.12, 0.135, 0.20; c = rgb(color)
        for s in (-1, 1):
            k.glow(fan([(-a, t, s * b), (a, t, s * b), (a, u, 0), (-a, u, 0)], (0, 1, s * 0.1)), c * (1.0 if s > 0 else 0.92), 1.05); k.glow(fan([(s * a, t, -b), (s * a, t, b), (s * a, u, 0)], (s, 0.1, 0)), c * 0.86)
            for i in range(5):
                q = -a + 2 * a * i / 4; k.T("black", rod((q, t + 0.012, s * b), (q, u + 0.015, 0), 0.02))
        k.T("black", rod((-a, u + 0.015, 0), (a, u + 0.015, 0), 0.025)); k.halo((0, u + 0.2, 0), w * 0.8, color, 0.22, (0, 1, 0)); k.lamp((0, u + 1.0, 0), color, power, 9.0); k.block((0, 0.09, 0), (w, 0.18, d), "glass skylight")


def roundel(k, x, z, y, rings, n=32, star=None):
    """Painted rings on a floor: rows of (inner radius, outer radius, color)."""
    for i, (r0, r1, c) in enumerate(rings):
        t = np.arange(n + 1) * 2 * math.pi / n; e = y + 0.012 + 0.002 * i; P = lambda r: np.stack([x + r * np.sin(t), 0 * t + e, z + r * np.cos(t)], 1)                                                              # noqa: E731,B023
        if r0 <= 0.01:
            k.P(fan(P(r1)[:-1], UP3), c)
        else:
            A, B = P(r0), P(r1); V = np.stack([A[:-1], B[:-1], B[1:], A[1:]], 1).reshape(-1, 3); I = (np.arange(n)[:, None, None] * 4 + np.array([[0, 1, 2], [0, 2, 3]])).reshape(-1, 3); k.P(mf.Mesh(V, I, np.tile(UP3, (len(V), 1)), np.zeros((len(V), 2))), c)


def tree(k, x, z, y=0.0, h=5.0, seed=0, leaf="#2f9a78", lamps=True, solid=True):
    """A town tree in its square of earth, with lamps in it: somebody loves it."""
    g = np.random.default_rng(seed); k.P(mf.box(1.5, 0.12, 1.5).move(x, y, z), "#6a4a8a"); top = np.array([x + 0.2, y + h * 0.55, z]); k.P(mf.lathe([(0.20, 0), (0.13, h * 0.35), (0.10, h * 0.6)], 7, cap_ends=False).move(x, y, z), "#8a4a5a")
    for i in range(5):
        a = i * 1.3; r = h * (0.20 if i else 0.0); q = h * g.uniform(0.17, 0.23); k.P(mf.sphere(q, 9, 6).scale(1.15, 0.86, 1.15).move(x + r * math.sin(a), y + h * (0.62 + 0.09 * (i % 3)), z + r * math.cos(a)), rgb(leaf) * g.uniform(0.82, 1.15))
    if lamps:
        for i in range(9):
            a = i * 0.7; r = h * 0.36; k.glow(octa((x + r * math.sin(a), y + h * (0.55 + 0.05 * (i % 4)), z + r * math.cos(a)), 0.06), (GOLD, PINK, MINT)[i % 3], 1.3)
        k.lamp(top - [0, 0.6, 0], "#ffd08a", 8.0, 6.0)
    solid and k.block((x, y + h * 0.3, z), (0.4, h * 0.6, 0.4), "wood tree")


def cone9(k, x, z, y=0.0, solid=False):
    k.P(mf.lathe([(0.22, 0.04), (0.05, 0.62), (0.0, 0.64)], 8, cap_ends=False).move(x, y, z), ORANGE); k.P(mf.lathe([(0.165, 0.0), (0.125, 0.14)], 8, cap_ends=False).move(x, y + 0.26, z), CREAM); k.P(mf.box(0.52, 0.05, 0.52).move(x, y, z), "#c85a2a")


def plant(k, x, z, y=0.0, h=1.0, pot="#d8502e", seed=0, leaf="#3aa870"):
    g = np.random.default_rng(seed); k.P(mf.lathe([(0.17, 0), (0.25, 0.36), (0.27, 0.40)], 8, cap_ends=False).move(x, y, z), pot); k.T("black", mf.disc(0.268, 8).move(x, y + 0.40, z))
    for i in range(7):
        a = i * 0.9 + g.uniform(-0.2, 0.2); r = h * g.uniform(0.35, 0.6); t = h * g.uniform(0.6, 1.0); s, c = math.sin(a), math.cos(a); m = np.array([x + s * r * 0.6, y + 0.36 + t * 0.75, z + c * r * 0.6]); e = np.array([x + s * r, y + 0.36 + t * 0.62, z + c * r]); b = np.array([x, y + 0.36, z]); w = np.array([c, 0, -s]) * h * 0.09; col = rgb(leaf) * g.uniform(0.8, 1.15)
        both(k, [b, m - w, e, m + w], (s * 0.3, 1.0, c * 0.3), col)


def chair(k, x, z, yaw, y=0.0, tint="#ff5fae"):
    """A garden chair, folded out."""
    with k.here(x, z, yaw, y):
        [k.T("steel", rod(a, b, 0.025)) for s in (-0.28, 0.28) for a, b in (((s, 0, 0.25), (s, 0.45, -0.22)), ((s, 0, -0.28), (s, 0.45, 0.25)), ((s, 0.42, -0.22), (s, 1.05, -0.45)))]
        for i in range(4):
            c = tint if i % 2 else CREAM; q = (-0.28 + 0.14 * i, -0.14 + 0.14 * i)
            both(k, [(q[0], 0.44, 0.25), (q[1], 0.44, 0.25), (q[1], 0.44, -0.22), (q[0], 0.44, -0.22)], (0, 1, 0), c); both(k, [(q[0], 0.46, -0.23), (q[1], 0.46, -0.23), (q[1], 1.04, -0.44), (q[0], 1.04, -0.44)], (0, 0.3, 1), c)


def balcony(k, p, yaw, w=2.6, d=0.95, tint="#5a62c0", stuff=0):
    """An iron balcony of a fire escape on a wall at p (its middle, at the wall)."""
    with k.here(p[0], p[2], yaw, p[1]):
        k.T("iron", mf.box(w, 0.08, d).move(0, -0.08, d / 2), tint); [k.T("iron", rod((x, 0, d - 0.03), (x, 0.95, d - 0.03), 0.016), tint) for x in np.linspace(-w / 2, w / 2, 7)]; [k.T("iron", rod(a, b, 0.03), tint) for a, b in (((-w / 2, 0.95, 0), (-w / 2, 0.95, d)), ((-w / 2, 0.95, d), (w / 2, 0.95, d)), ((w / 2, 0.95, d), (w / 2, 0.95, 0)), ((-w / 2, 0.0, 0.05), (-w / 2, 0.95, 0.05)), ((w / 2, 0.0, 0.05), (w / 2, 0.95, 0.05)))]
        stuff and plant(k, w * 0.3, d * 0.5, 0, 0.8, seed=stuff, pot=("#d8502e", "#4a8ae0", "#ffc23a")[stuff % 3])


def ladder(k, p0, p1, w=0.5, tint="#5a62c0", n=None):
    p0, p1 = np.asarray(p0, float), np.asarray(p1, float); d = p1 - p0; r = unit(np.cross(d, [0.0, 0, 1.0]) if abs(d[2]) < abs(d[0]) + 1e-6 and abs(d[0]) > 0.05 else np.array([1.0, 0, 0])); r = np.array([0, 0, 1.0]) if abs(d[0]) > 0.05 else r; [k.T("iron", rod(p0 + r * s * w / 2, p1 + r * s * w / 2, 0.03), tint) for s in (-1, 1)]; n = n or int(np.linalg.norm(d) / 0.42); [k.T("iron", rod(p0 + d * (i + 0.5) / n - r * w / 2, p0 + d * (i + 0.5) / n + r * w / 2, 0.02), tint) for i in range(n)]


def stall9(k, x, z, yaw=0.0, y=0.0, w=4.6, d=4.0, h=3.3, tint="#e8443a", stripe="#fff0e0", q=0, goods=0):
    """A market stall with a flat roof one can stand on. Its counter looks along +z."""
    with k.here(x, z, yaw, y):
        for a in (-1, 1):
            for b in (-1, 1):
                k.P(mf.box(0.14, h - 0.2, 0.14).move(a * (w / 2 - 0.12), 0, b * (d / 2 - 0.12)), "#ffe0a0"); k.block((a * (w / 2 - 0.12), h / 2 - 0.1, b * (d / 2 - 0.12)), (0.2, h - 0.2, 0.2), "wood post")
        k.mass(-w / 2 + 0.3, 0, d / 2 - 1.1, w / 2 - 0.3, 1.05, d / 2 - 0.4, ("tin", tint), ("tin", "#ffe8c0"), name="wood counter"); k.mass(-w / 2 + 0.2, 0, -d / 2 + 0.1, w / 2 - 0.2, 1.05, -d / 2 + 0.6, ("tin", "#5a3a9a"), ("tin", "#ffe8c0"), name="wood shelf"); k.card("sg:%d" % ((q + 3) % 8), (0, 0.52, -d / 2 + 0.06), (0, 0, -1), 1.8, 0.9)      # open above the counter: nobody hides behind a stall, one is seen (and hit) right through it
        for i in range(9):                                                   # the shelf at the back: jars and little boxes, low enough to look over
            a = -1.8 + 0.45 * i; c = ("#ffc23a", "#ff5fae", "#7dffd0", "#e8443a", "#5a8aff")[(i * 2 + goods) % 5]; hi = 0.18 + 0.05 * ((i * 3 + goods) % 3); k.P(mf.cylinder(0.12, hi, 7).move(a, 1.05, -d / 2 + 0.35) if (i + goods) % 2 else mf.box(0.26, hi, 0.24).move(a, 1.05, -d / 2 + 0.35), c)
        for i, c in enumerate(("#ff8a5a", "#ffd23a", "#ff5fae") if goods else ("#7dffd0", "#ffd23a", "#ff8a5a")):      # paper lamps under the roof
            k.glow(mf.sphere(0.19, 8, 6).scale(1, 0.8, 1).move(-1.3 + 1.3 * i, h - 0.62, -d / 2 + 0.5), c, 1.1)
        k.mass(-w / 2, h - 0.2, -d / 2, w / 2, h, d / 2, ("tin", tint), ("planks", "#ffd0a0"), ("tin", stripe), solid=True, name="wood roof", under=True, step=2.0)
        for (ax, az), (ux, uz), L, n in (((-w / 2, d / 2 + 0.02), (1, 0), w, (0, 0, 1)), ((w / 2, -d / 2 - 0.02), (-1, 0), w, (0, 0, -1)), ((w / 2 + 0.02, d / 2), (0, -1), d, (1, 0, 0)), ((-w / 2 - 0.02, -d / 2), (0, 1), d, (-1, 0, 0))):
            m = max(3, int(L / 0.62)); e = L / m
            for i in range(m):                                               # the awning hangs down all round in tongues
                a, b = e * i, e * (i + 1); P = [(ax + ux * t, v, az + uz * t) for t, v in ((a, h + 0.03), (b, h + 0.03), (b, h - 0.36), ((a + b) / 2, h - 0.50), (a, h - 0.36))]; both(k, P, n, tint if i % 2 else stripe)
        sign(k, q, (0, h - 0.30, d / 2 + 0.34), (0, 0, 1), 1.5, "#ffd08a", 0); k.lamp((0, h - 0.5, 0.4), "#ffd08a", 12.0, 7.0); k.glow(mf.sphere(0.14, 7, 5).move(0, h - 0.42, 0.4), "#fff0c8", 1.3); k.halo((0, h - 0.42, 0.4), 0.9, "#ffb45a", 0.35)
        for i, c in enumerate(("#ffc23a", "#ff5fae", "#7dffd0", "#e8443a", "#ffc23a")):
            k.P(mf.sphere(0.13, 7, 5).move(-1.2 + 0.6 * i, 1.18, d / 2 - 0.75), c)


def scaffold9(k, x, z, y0, y1, w=4.4, d=4.4, tint="#ff7a5a"):
    """A platform on pipes: the highest place on the roofs."""
    X, Z = (x - w / 2 + 0.12, x + w / 2 - 0.12), (z - d / 2 + 0.12, z + d / 2 - 0.12)
    for a in X:
        for b in Z:
            k.T("iron", mf.box(0.13, y1 - y0, 0.13).move(a, y0, b), tint); k.block((a, (y0 + y1) / 2, b), (0.2, y1 - y0, 0.2), "metal pole")
    n = max(1, int((y1 - y0) / 2.6)); e = (y1 - y0 - 0.2) / n
    for i in range(n):
        u, v = y0 + e * i + 0.1, y0 + e * (i + 1)
        for b in Z:
            k.T("iron", rod((X[i % 2], u, b), (X[1 - i % 2], v, b), 0.035), tint)
        for a in X:
            k.T("iron", rod((a, u, Z[i % 2]), (a, v, Z[1 - i % 2]), 0.035), tint)
    k.mass(x - w / 2, y1 - 0.18, z - d / 2, x + w / 2, y1, z + d / 2, ("tin", tint), ("planks", "#ffd0a0"), ("tin", "#7a3a9a"), solid=True, name="wood platform", under=True, step=1.6)


def conga(k, x, z, y0, y1, r=4.0, a="#c8443a", b="#e86a3a", seed=0, solid=True):
    """A house that is a conga drum: staves with windows in them, brass hoops, a skin on top one can stand on."""
    H = y1 - y0; n = 18; PR = [(0.78, 0.0), (0.92, 0.22), (1.05, 0.50), (1.06, 0.68), (1.0, 1.0)]; g = np.random.default_rng(seed + 60); at = lambda i, q, v: (x + q * r * math.sin(2 * math.pi * i / n), y0 + v * H, z + q * r * math.cos(2 * math.pi * i / n))          # noqa: E731
    rad = lambda v: float(np.interp(v, [q[1] for q in PR], [q[0] for q in PR]))                                                                          # noqa: E731
    for i in range(n):
        m = 2 * math.pi * (i + 0.5) / n; N = (math.sin(m), 0.0, math.cos(m))
        for (q0, v0), (q1, v1) in zip(PR[:-1], PR[1:]):
            k.P(fan([at(i, q0, v0), at(i + 1, q0, v0), at(i + 1, q1, v1), at(i, q1, v1)], N), rgb(a if i % 2 else b) * (0.92 + 0.08 * (v0 > 0.4)))
        for j in range(int(H / 3.0) - 2):                                    # people live in it, and nobody sleeps
            if (i + j) % 2 == 0:
                v = (2.2 + 3.0 * j) / H; q = rad(v) * r * math.cos(math.pi / n) + 0.05; k.card("win:%d" % int(g.integers(0, 26)), (x + q * N[0], y0 + v * H, z + q * N[2]), N, 0.95, 1.3)
    for v, t in ((0.06, 0.16), (0.36, 0.13), (0.86, 0.20), (0.985, 0.14)):
        k.T("brass", mf.torus(rad(v) * r + 0.05, t, n, 4).move(x, y0 + v * H, z))
    for i in range(n):                                                       # the cords that tighten the skin
        p, q = at(i, rad(0.96) + 0.03, 0.965), at(i + 0.5, rad(0.88) + 0.03, 0.88); k.T("leather", rod(p, q, 0.05), "#fff0d0"); k.T("leather", rod(q, at(i + 1, rad(0.96) + 0.03, 0.965), 0.05), "#fff0d0")
    top = [at(i, 0.985, 1.0) for i in range(n)]; k.P(fan([(p[0], y1 + 0.01, p[2]) for p in top], UP3), "#ffe8c0"); k.P(fan([(x + (p[0] - x) * 0.42, y1 + 0.02, z + (p[2] - z) * 0.42) for p in top], UP3), "#f0c088")
    if solid:
        for t in (0, 45):
            with k.here(x, z, t, 0.0):
                k.block((0, (y0 + y1) / 2, 0), (r * 1.80, H, r * 0.92), "wood drum"); k.block((0, (y0 + y1) / 2, 0), (r * 0.92, H, r * 1.80), "wood drum")


def ape(k, h=48.0, body="#3a2a78", rim="#ff7ac0", skin="#c87a98", eyes=True, arms=True, mat="glow"):
    """KING CONGA from far away, sitting among his drums: big paper shapes that shine a little. Origin between his feet, looks along +z."""
    s = h / 10.0; c, d = rgb(body), rgb(body) * 0.72; put = lambda m, q: k.glow(m, q)                                                                   # noqa: E731

    def blob(x, y, z, rx, ry, rz, q, n=12):
        put(mf.sphere(1.0, n, max(6, n * 2 // 3)).scale(rx * s, ry * s, rz * s).move(x * s, y * s, z * s), q)
    blob(0, 3.4, 0, 2.5, 3.0, 1.9, d); blob(0, 5.4, 0.2, 3.0, 1.7, 1.8, c); blob(0, 4.0, 1.0, 1.7, 1.9, 1.2, rgb(skin) * 0.72); blob(0, 7.9, 0.5, 1.35, 1.35, 1.25, c); blob(0, 9.0, 0.3, 0.7, 0.8, 0.7, c); blob(0, 7.45, 1.30, 1.05, 0.72, 0.62, skin); blob(0, 8.25, 1.25, 0.95, 0.30, 0.50, d)
    [blob(e * 1.35, 8.0, 0.3, 0.32, 0.45, 0.2, rgb(skin) * 0.8, 8) for e in (-1, 1)]; [blob(e * 1.9, 0.8, 1.2, 0.9, 0.8, 1.6, d) for e in (-1, 1)]
    put(mf.lathe([(0.62 * s, 0), (0.86 * s, 0.55 * s), (0.80 * s, 1.15 * s)], 14, cap_ends=False).move(0, 9.05 * s, 0.3 * s), "#e8443a"); put(mf.disc(0.80 * s, 14).move(0, 10.20 * s, 0.3 * s), "#ffe8c0"); [put(mf.torus(q * s, 0.05 * s, 14, 4).move(0, v * s, 0.3 * s), "#ffc23a") for q, v in ((0.82, 9.55), (0.82, 10.12))]      # his hat is a drum
    for e in (-1, 1):                                                        # the bow tie
        put(fan([(e * 0.08 * s, 6.55 * s, 2.02 * s), (e * 0.95 * s, 6.95 * s, 1.95 * s), (e * 0.95 * s, 6.10 * s, 1.95 * s)], (0, 0, 1)), "#ff4a9a")
    put(mf.sphere(0.16 * s, 8, 6).move(0, 6.53 * s, 2.02 * s), "#ff8ac0")
    if eyes:
        for e in (-1, 1):
            put(mf.sphere(0.24 * s, 10, 7).move(e * 0.42 * s, 8.05 * s, 1.58 * s), "#fff4c8"); put(mf.sphere(0.11 * s, 8, 6).move(e * 0.40 * s, 8.03 * s, 1.76 * s), "#1a1030")
    if arms:
        for e in (-1, 1):
            blob(e * 3.1, 4.6, 0.6, 0.85, 1.7, 0.9, c); blob(e * 3.3, 2.6, 1.5, 0.8, 1.6, 0.85, d); blob(e * 3.2, 1.2, 2.2, 0.95, 0.7, 1.0, rgb(skin) * 0.85)
