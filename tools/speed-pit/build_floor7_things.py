"""build_floor7_things - DEAD ON TOUR: graves, trees, lanterns, the van, hearses, houses, the crowd. Everything stands at the origin of `with k.here(...)`, +z is its front."""
import math

import numpy as np

import pitkit as pk
from pitkit import frame, mf, octa, rgb, rod, unit  # noqa: F401
from build_floor7_sky import painted

UP = np.array([0, 1.0, 0]); GRAB, GLOW, PLUM, INK = "#ffd21e", "#7dff3a", "#4a2f66", "#1c1430"


def flat3(pts, n):
    """A flat outline in space that looks along n."""
    P = np.asarray(pts, float); n = unit(np.asarray(n, float)); u = unit(P[1] - P[0]); v = np.cross(n, u); q = np.stack([(P - P[0]) @ u, (P - P[0]) @ v], 1); p, I = pk.tessellate([tuple(a) for a in q]); X = P[0] + p[:, :1] * u + p[:, 1:] * v; T = X[I]; I = I if np.cross(T[0, 1] - T[0, 0], T[0, 2] - T[0, 0]) @ n > 0 else I[:, ::-1]; return mf.Mesh(X, I, np.tile(n, (len(X), 1)), p)


def face(k, pts, n, c):
    k.P(flat3(pts, n), c)


def hull(k, side, w, c, skip=(), roof=None, taper=0.0):
    """A body drawn from its side: side = [(z, y), ...] around; width w. skip: numbers of edges left open. roof: another color for what looks up."""
    m = np.mean(side, 0); ws = lambda y: w / 2 - taper * max(0.0, y - m[1])  # noqa: E731
    for e in (-1, 1):
        face(k, [(e * ws(y), y, z) for z, y in side], (e, taper * 0.8, 0), c)
    for i, ((a, b), (d, h)) in enumerate(zip(side, side[1:] + side[:1])):
        if i in skip or math.dist((a, b), (d, h)) < 1e-3:
            continue
        n = np.array([0, d - a, -(h - b)]); n = n if n @ np.array([0, (b + h) / 2 - m[1], (a + d) / 2 - m[0]]) > 0 else -n; face(k, [(-ws(b), b, a), (ws(b), b, a), (ws(h), h, d), (-ws(h), h, d)], n, roof if roof and n[1] > 0.7 * np.linalg.norm(n) else c)


def wheels(k, w, zs, r=0.40, hub="#e8e0f0"):
    for e in (-1, 1):
        for z in zs:
            k.T("rubber", mf.cylinder(r, 0.24, 12).rotate(z=90).move(e * w / 2 + 0.12, r, z)); k.T("white", mf.cylinder(r * 0.52, 0.27, 8).rotate(z=90).move(e * w / 2 + 0.135, r, z), hub)


STONES = ("#c0b8d8", "#a8b8c8", "#d0b8b0", "#b0c0a8", "#c8c0a0")


def tomb(k, x, z, yaw=0.0, kind=0, q=0, s=1.0, lean=0.0, tip=0.0, tint=None, solid=True, y=None, plain=False):
    """A gravestone; kind: 0 round, 1 shoulders, 2 needle, 3 heart, 4 guitar, 5 amplifier, 6 broken, 7 pick."""
    c = tint or STONES[(kind * 3 + q) % 5]
    with k.here(x, z, yaw, k.gy(x, z) if y is None else y, pitch=tip, roll=lean, scale=s):
        top, w = 1.05, 0.82
        if kind == 0:
            o = pk.shape("arch", 0.82, 1.10, n=8)
        elif kind == 1:
            o = [(-0.44, 0), (-0.44, 0.74), (-0.30, 0.80), (-0.26, 1.08), (0, 1.22), (0.26, 1.08), (0.30, 0.80), (0.44, 0.74), (0.44, 0)]
        elif kind == 2:
            k.T("tin", mf.box(0.80, 0.30, 0.80), c); k.T("tin", mf.lathe([(0.36, 0.30), (0.24, 1.86), (0.0, 2.20)], 4, smooth=False).rotate(y=45), c); o = None; top = 2.1; w = 0.7
        elif kind == 3:
            t = np.linspace(-math.pi, math.pi, 20, endpoint=False); o = [(0.50 * math.sin(a) ** 3, 0.72 + 0.44 * math.cos(a) - 0.17 * math.cos(2 * a) - 0.06 * math.cos(3 * a)) for a in t]; k.T("tin", mf.box(0.7, 0.24, 0.34), c); w = 0.9
        elif kind == 4:
            o = [(-0.40, 0.0), (-0.46, 0.34), (-0.30, 0.58), (-0.36, 0.84), (-0.10, 0.90), (-0.08, 1.62), (-0.15, 1.92), (0.15, 1.92), (0.08, 1.62), (0.10, 0.90), (0.36, 0.84), (0.30, 0.58), (0.46, 0.34), (0.40, 0.0)]; top = 1.8
        elif kind == 5:
            k.boxed(0.95, 0.72, 0.42, "grille", tint=(0.9, 0.85, 1.1)); k.boxed(0.95, 0.40, 0.42, "radio", y=0.74, tint=(1.1, 1.0, 1.2)); o = None; top = 1.15; w = 0.95
        elif kind == 6:
            o = [(-0.42, 0), (-0.42, 0.50), (-0.22, 0.66), (-0.10, 0.52), (0.12, 0.78), (0.26, 0.70), (0.42, 0.88), (0.42, 0)]; top = 0.75
        else:
            o = [(-0.14, 0.0), (-0.40, 0.55), (-0.46, 0.95), (-0.28, 1.12), (0.28, 1.12), (0.46, 0.95), (0.40, 0.55), (0.14, 0.0)]
        if o is not None:
            m = mf.extrude_xy(o, 0.20); k.T("tin", m, c); (kind in (2, 6) or plain) or k.card("tomb:%d" % (q % 8), (0, 0.62 if kind != 4 else 0.42, 0.10), (0, 0, 1), 0.50, 0.50, tint=rgb(c) * 1.25, off=0.012)
        if solid:
            k.block((0, top / 2, 0), (w, top, 0.34 if kind != 2 else 0.7), "stone tomb")


def mound(k, x, z, yaw=0.0, L=2.0, w=0.95, tint="#6a4a5a", h=0.26, hand=False):
    """Fresh earth in front of a stone."""
    with k.here(x, z, yaw, k.gy(x, z)):
        P = [(0.0, h, 0.0)] + [(w / 2 * 0.62 * math.copysign(abs(math.cos(a)) ** 0.6, math.cos(a)), h * 0.86, L / 2 * 0.70 * math.copysign(abs(math.sin(a)) ** 0.6, math.sin(a))) for a in np.arange(8) * math.pi / 4 + 0.39] + [(w / 2 * math.copysign(abs(math.cos(a)) ** 0.6, math.cos(a)), -0.05, L / 2 * math.copysign(abs(math.sin(a)) ** 0.6, math.sin(a))) for a in np.arange(8) * math.pi / 4 + 0.39]
        I = [(0, 1 + (i + 1) % 8, 1 + i) for i in range(8)] + [t for i in range(8) for t in ((1 + i, 1 + (i + 1) % 8, 9 + (i + 1) % 8), (1 + i, 9 + (i + 1) % 8, 9 + i))]; k.P(mf.from_triangles(np.array(P), np.array(I), smooth=False), tint)


def open_grave(k, x, z, yaw=0.0, L=2.1, w=1.0, glow=GLOW, power=3.0):
    """A dark hole with a rim of earth; something green shines out of it. Flat: one can walk over it."""
    with k.here(x, z, yaw, k.gy(x, z)):
        k.B("dark", mf.plane(w, L).move(0, 0.035, 0)); k.glow(mf.plane(w * 0.55, L * 0.72).move(0, 0.045, 0), rgb(glow) * 0.22); g = np.random.default_rng(int(abs(x * 7 + z * 13)))
        for i in range(12):                                                  # clods round the hole
            t = i / 12 * 2 * math.pi; px, pz = (w / 2 + 0.12) * math.copysign(min(1, abs(math.cos(t)) * 1.4), math.cos(t)), (L / 2 + 0.12) * math.copysign(min(1, abs(math.sin(t)) * 1.4), math.sin(t)); r = g.uniform(0.13, 0.24); k.P(octa((px, 0.04, pz), r, r * 0.7), ("#6a4a5a", "#7a5668", "#5a3f54")[i % 3])
        k.light_beam((0, 0.05, 0), (0, 1.5, 0), w * 0.42, w * 0.62, glow, 0.20); power and k.lamp((0, 0.5, 0), glow, power, 4.0)


def pumpkin(k, x, z, yaw=0.0, r=0.26, y=0.0, lit=True, tint="#ff8a2a"):
    """It grins, it shines."""
    with k.here(x, z, yaw, y):
        n = 8; P = [(0, 0, 0), (0, r * 1.45, 0)] + [(r * f * (1.0 if i % 2 else 0.90) * math.sin(i * math.pi / n), h * r, r * f * (1.0 if i % 2 else 0.90) * math.cos(i * math.pi / n)) for f, h in ((0.72, 0.10), (1.0, 0.72), (0.66, 1.42)) for i in range(2 * n)]; m = 2 * n; I = []
        for j in range(2):
            for i in range(m):
                a, b, c, d = 2 + j * m + i, 2 + j * m + (i + 1) % m, 2 + (j + 1) * m + (i + 1) % m, 2 + (j + 1) * m + i; I += [(a, b, c), (a, c, d)]
        I += [(1, 2 + 2 * m + i, 2 + 2 * m + (i + 1) % m) for i in range(m)]; k.P(mf.from_triangles(np.array(P), np.array(I), smooth=False), tint); k.T("moss", mf.box(0.07, r * 0.45, 0.07).rotate(z=14).move(0, r * 1.40, 0))
        if lit:
            z_ = r * 1.02; e = "#ffe06a"; [k.glow(flat3([(m_ * r * 0.56, r * 0.86, z_ * 0.86), (m_ * r * 0.16, r * 0.80, z_), (m_ * r * 0.40, r * 1.18, z_ * 0.86)], (0, 0, 1)), e, 1.2) for m_ in (1, -1)]; k.glow(flat3([(-r * 0.58, r * 0.60, z_ * 0.88), (-r * 0.2, r * 0.36, z_ * 1.0), (r * 0.2, r * 0.36, z_ * 1.0), (r * 0.58, r * 0.60, z_ * 0.88), (r * 0.2, r * 0.52, z_), (-r * 0.2, r * 0.52, z_)], (0, 0, 1)), e, 1.2); k.halo((0, r * 0.7, z_ + 0.05), r * 2.0, "#ffa83a", 0.24)


def limb(k, p, d, L, r, seed, depth, tint, out):
    """A crooked arm of a tree: a few bent pieces, then two smaller ones."""
    g = np.random.default_rng(seed); q = [np.asarray(p, float)]; d = unit(np.asarray(d, float))
    for _ in range(3):
        d = unit(d + g.uniform(-0.42, 0.42, 3) * [1, 0.5, 1]); q.append(q[-1] + d * L / 3)
    k.P(mf.sweep([(math.cos(a), math.sin(a)) for a in np.arange(5) * 2 * math.pi / 5], np.array(q), scale=np.linspace(r, r * 0.52, 4)) if False else tube_(q, r, r * 0.5), tint); out.append((q[-1], d))
    if depth:
        for i in range(2):
            limb(k, q[-1 - i], d + g.uniform(-0.9, 0.9, 3) * [1, 0.55, 1] + [0, 0.12, 0], L * g.uniform(0.55, 0.75), r * 0.5, seed * 3 + i + 1, depth - 1, tint, out)


def tube_(pts, r0, r1, n=5):
    """A tapering tube along points."""
    pts = [np.asarray(p, float) for p in pts]; m = len(pts); P, N, I = [], [], []; side = unit(np.cross(pts[1] - pts[0], [0.21, 0.13, 0.97]))
    for j, p in enumerate(pts):
        d = unit(pts[min(j + 1, m - 1)] - pts[max(j - 1, 0)]); side = unit(side - d * (side @ d)); b = np.cross(d, side); r = r0 + (r1 - r0) * j / (m - 1)
        for i in range(n):
            a = 2 * math.pi * i / n; v = math.cos(a) * side + math.sin(a) * b; P.append(p + r * v); N.append(v)
    for j in range(m - 1):
        for i in range(n):
            a, b, c, d = j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i; I += [(a, b, c), (a, c, d)]
    P, I, N = np.array(P), np.array(I), np.array(N); T = P[I]; f = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); I = np.where(((f * N[I[:, 0]]).sum(1) < 0)[:, None], I[:, ::-1], I); I = np.concatenate([I, [((m - 1) * n, (m - 1) * n + i, (m - 1) * n + i + 1) for i in range(1, n - 1)]]); return mf.Mesh(P, I, N, np.zeros((len(P), 2)))


def tree(k, x, z, h=6.5, seed=1, tint=PLUM, eyes=False, solid=True, depth=2, y=None):
    """A bare tree that has something against you."""
    y = k.gy(x, z) if y is None else y; out = []
    with k.here(x, z, 0, y):
        g = np.random.default_rng(seed); q = [np.array([0, -0.1, 0]), np.array([g.uniform(-0.2, 0.2), h * 0.18, g.uniform(-0.2, 0.2)]), np.array([g.uniform(-0.4, 0.4), h * 0.36, g.uniform(-0.4, 0.4)]), np.array([g.uniform(-0.6, 0.6), h * 0.52, g.uniform(-0.6, 0.6)])]; r = h * 0.052; k.P(tube_(q, r * 1.35, r * 0.75, 6), tint)
        for i in range(5):                                                   # roots
            a = i * 1.257 + g.uniform(-0.3, 0.3); k.P(tube_([(math.cos(a) * r * 0.6, r * 1.2, math.sin(a) * r * 0.6), (math.cos(a) * r * 2.0, r * 0.35, math.sin(a) * r * 2.0), (math.cos(a) * r * 3.4, -0.08, math.sin(a) * r * 3.4)], r * 0.62, r * 0.16, 4), tint)
        for i in range(4):
            a = i * 1.571 + g.uniform(-0.4, 0.4); limb(k, q[2 + (i % 2)], (math.cos(a), 0.75, math.sin(a)), h * g.uniform(0.32, 0.42), r * 0.58, seed * 11 + i, depth - 1, tint, out)
        if eyes:                                                             # an owl, or two buttons
            [k.glow(mf.cylinder(0.07, 0.03, 8).rotate(x=90).move(m * 0.11, h * 0.34, r * 1.25), "#ffe06a", 1.2) for m in (1, -1)]
        solid and k.block((0, h * 0.25, 0), (r * 2.0, h * 0.5, r * 2.0), "wood tree")
    return out


def lantern(k, x, z, yaw=0.0, h=4.2, color="#ffb23a", power=26, reach=13, arm=1.1, y=None, solid=True, tint="#3a3560", beam=True):
    """A street lamp whose neck gave up a little."""
    y = k.gy(x, z) if y is None else y
    with k.here(x, z, yaw, y):
        k.T("iron", mf.cylinder(0.17, 0.36, 8), tint); k.T("iron", mf.cylinder(0.075, h, 7), tint); k.T("iron", mf.cylinder(0.12, 0.10, 8).move(0, h * 0.42, 0), tint); q = [(0, h - 0.05, 0), (0, h + 0.36, 0.22), (0, h + 0.40, arm * 0.66), (0, h + 0.14, arm)]; k.T("iron", tube_(q, 0.06, 0.045), tint); k.T("iron", tube_([(0, h - 0.5, 0.02), (0, h - 0.10, arm * 0.36), (0, h + 0.30, arm * 0.40)], 0.03, 0.03, 4), tint)
        p = np.array([0, h - 0.28, arm]); k.T("iron", mf.lathe([(0.30, 0.30), (0.20, 0.42), (0.05, 0.50)], 6, smooth=False).move(*p), tint); k.glow(mf.lathe([(0.12, -0.10), (0.25, 0.26), (0.24, 0.30)], 6, smooth=False).move(*p), color, 1.25); k.T("iron", mf.cylinder(0.14, 0.05, 6).move(0, h - 0.42, arm), tint); k.halo(p + [0, 0.08, 0], 0.95, color, 0.36)
        beam and k.light_beam(p - [0, 0.12, 0], (0, 0.1, arm), 0.22, 1.5, color, 0.12); k.lamp(p - [0, 0.18, 0], color, power, reach); solid and k.block((0, h / 2, 0), (0.24, h, 0.24), "metal post")


def fence(k, p0, p1, h=1.5, tint="#3a3560", solid=False, gap=0.34, y=None, skip=0):
    """Iron fence with spear heads; it follows the ground."""
    p0, p1 = np.asarray(p0, float), np.asarray(p1, float); L = float(np.linalg.norm(p1 - p0)); d = (p1 - p0) / L; g = np.random.default_rng(int(abs(p0[0] * 5 + p0[1] * 3)) + 1); G = (lambda p: k.gy(p[0], p[1])) if y is None else (lambda p: y); n = max(1, int(round(L / 2.4))); R = math.degrees(math.atan2(d[0], d[1]))
    for i in range(n + 1):
        p = p0 + d * L * i / n; k.T("iron", mf.box(0.13, h + 0.12, 0.13).rotate(y=R).move(p[0], G(p), p[1]), tint); k.T("iron", octa((p[0], G(p) + h + 0.22, p[1]), 0.10, 0.14), tint)
        if i < n:
            q = p0 + d * L * (i + 1) / n; a, b = np.array([p[0], G(p), p[1]]), np.array([q[0], G(q), q[1]]); [k.T("iron", mf.beam(tuple(a + UP * v), tuple(b + UP * v), 0.05, 0.05), tint) for v in (h * 0.22, h * 0.86)]; m = int(round(L / n / gap))
            for j in range(1, m):
                if skip and g.random() < 0.12:
                    continue
                e = a + (b - a) * j / m; t = g.uniform(-0.03, 0.03); k.T("iron", mf.beam(tuple(e + UP * 0.05), tuple(e + UP * h + np.array([d[0], 0, d[1]]) * t), 0.035, 0.035), tint); k.T("iron", octa(e + UP * (h + 0.04) + np.array([d[0], 0, d[1]]) * t, 0.05, 0.11), tint)
    if solid:
        c = (p0 + p1) / 2
        with k.here(c[0], c[1], R, min(G(p0), G(p1))):
            k.block((0, h / 2, 0), (0.12, h, L), "metal fence")


def coffin(k, L=1.9, w=0.66, h=0.42, tint="#a0522d", lid=True, y=0.0, trim="#ffc04a", glow=None):
    """Lies along z, head at -z."""
    o = [(-w * 0.30, -L / 2), (w * 0.30, -L / 2), (w / 2, -L * 0.20), (w * 0.28, L / 2), (-w * 0.28, L / 2), (-w / 2, -L * 0.20)]; k.T("wood", mf.prism(o, h, y0=y), tint)
    if lid:
        k.T("wood", mf.prism([(a * 1.08, b * 1.03) for a, b in o], 0.07, y0=y + h), tint); k.T("brass", mf.box(0.05, 0.03, L * 0.5).move(0, y + h + 0.07, 0.05), trim); k.T("brass", mf.box(w * 0.5, 0.03, 0.05).move(0, y + h + 0.07, -L * 0.14), trim)
    if glow:
        k.glow(mf.prism([(a * 1.02, b * 1.01) for a, b in o], 0.03, y0=y + h - 0.02), glow, 1.1)
    for e in (-1, 1):
        [k.T("brass", mf.box(0.05, 0.06, 0.26).move(e * (w * 0.42), y + h * 0.5, q), trim) for q in (-L * 0.24, L * 0.16)]


def van(k, x, z, yaw=0.0, y=0.0, solid=True, lamps=True, steam=False):
    """The tour van, seen from outside."""
    with k.here(x, z, yaw, y):
        w, L = 2.1, 5.0; side = [(-L / 2, 0.42), (L / 2, 0.42), (L / 2 + 0.04, 0.98), (L / 2 - 0.32, 1.20), (L / 2 - 1.02, 2.26), (-L / 2 + 0.12, 2.32)]; hull(k, side, w, "#ff7a3a", roof="#ffd86a")
        [k.card("bus", (e * w / 2, 1.42, -0.52), (e, 0, 0), 3.72, 1.70) for e in (-1, 1)]; n = unit(np.array([0, 0.70, 1.06])); q = lambda a, b, c, d, o: [np.array(p) + n * o for p in ((a, 1.26, L / 2 - 0.36), (b, 1.26, L / 2 - 0.36), (d, 2.16, L / 2 - 0.95), (c, 2.16, L / 2 - 0.95))]                    # noqa: E731
        face(k, q(-0.92, 0.92, -0.84, 0.84, 0.015), n, "#2f4a8a"); face(k, q(-0.6, -0.25, -0.2, 0.15, 0.03), n, "#8ac8e8"); wheels(k, w, (-1.55, 1.50)); [k.T("steel", mf.box(w + 0.1, 0.18, 0.13).move(0, 0.44, e * (L / 2 + 0.04))) for e in (-1, 1)]
        for e in (-1, 1):
            p = (e * 0.72, 0.80, L / 2 + 0.05); k.glow(mf.cylinder(0.17, 0.06, 12).rotate(x=90).move(*p), "#fff2b8", 1.2 if lamps else 0.5); k.glow(mf.box(0.24, 0.16, 0.05).move(e * 0.82, 0.88, -L / 2 - 0.03), "#ff3a3a", 1.0)
            if lamps:
                k.halo((p[0], p[1], p[2] + 0.12), 0.7, "#ffe69a", 0.5); k.light_beam(p, (e * 1.0, 0.45, L / 2 + 6.5), 0.14, 1.1, "#ffe69a", 0.26)
        k.boxed(1.1, 0.5, 0.7, "tourcase:0", 0.25, 2.30, 0.3); k.boxed(0.8, 0.4, 0.6, "tourcase:1", -0.45, 2.31, -1.1); k.T("wood", rod((0.2, 2.42, -1.9), (0.5, 2.42, -0.4), 0.05)); [k.T("steel", rod((e * 0.92, 2.42, -2.0), (e * 0.92, 2.42, 0.9), 0.03)) for e in (-1, 1)]
        if lamps:
            k.lamp((0, 0.9, L / 2 + 1.2), "#ffe69a", 14, 9)
        solid and k.block((0, 1.2, 0), (w + 0.1, 2.4, L + 0.2), "metal van")


def hearse(k, x, z, yaw=0.0, y=0.0, solid=True, horn=True, glow="#ffb86a", low=False, tint="#3a3068"):
    """A long black car with curtains; somebody inside left the light on. Its horn is the size of a tuba."""
    with k.here(x, z, yaw, y):
        w, L = 1.95, 5.6; side = [(-L / 2, 0.40), (L / 2, 0.40), (L / 2 + 0.06, 0.80), (L / 2 - 0.10, 1.02), (L / 2 - 1.55, 1.12), (L / 2 - 2.05, 1.72), (-L / 2 + 0.35, 1.78), (-L / 2 - 0.05, 1.10)]; hull(k, side, w, tint, roof="#54489a"); s = "#d8d0f0"
        for e in (-1, 1):
            x0 = e * (w / 2 + 0.012); k.glow(flat3([(x0, 1.12, -2.30), (x0, 1.12, -0.50), (x0, 1.66, -0.50), (x0, 1.66, -2.20)], (e, 0, 0)), glow, 0.95); k.glow(flat3([(x0, 1.12, -0.30), (x0, 1.12, 0.95), (x0, 1.64, 0.68), (x0, 1.64, -0.30)], (e, 0, 0)), "#8ab8e8", 0.6)
            for q in (-2.18, -1.40, -0.62):                                  # curtains
                k.T("velvet", flat3([(x0 * 1.008, 1.66, q - 0.24), (x0 * 1.008, 1.66, q + 0.24), (x0 * 1.008, 1.14, q + 0.05), (x0 * 1.008, 1.14, q - 0.05)], (e, 0, 0)))
            k.T("steel", mf.box(0.03, 0.06, L - 0.3).move(e * (w / 2 + 0.01), 0.72, 0), s); p = (e * 0.70, 0.76, L / 2 + 0.06); k.glow(mf.cylinder(0.15, 0.06, 10).rotate(x=90).move(*p), "#fff2b8", 1.0); k.glow(mf.box(0.14, 0.34, 0.05).move(e * 0.86, 0.78, -L / 2 - 0.05), "#ff3a4a", 0.9); k.T("steel", mf.wedge(0.12, 0.34, 0.9).rotate(y=180).move(e * 0.90, 1.08, -L / 2 + 0.42), s)
        wheels(k, w, (-1.75, 1.75), 0.37, "#fff6e2"); [k.T("steel", mf.box(w + 0.06, 0.16, 0.12).move(0, 0.42, e * (L / 2 + 0.05)), s) for e in (-1, 1)]; k.T("steel", mf.box(0.9, 0.26, 0.06).move(0, 0.62, L / 2 + 0.05), s)
        if not low:
            [k.T("steel", rod((-0.75, 1.92, q), (0.75, 1.92, q), 0.03), s) for q in (-2.0, 0.2)]; [k.T("steel", rod((e * 0.75, 1.92, -2.0), (e * 0.75, 1.92, 0.2), 0.03), s) for e in (-1, 1)]; g = np.random.default_rng(int(abs(z)))
            [k.P(octa((g.uniform(-0.6, 0.6), 1.95 + g.uniform(0, 0.10), g.uniform(-1.85, 0.05)), 0.15, 0.11), ("#ff7ab0", "#ffc04a", "#c08aff", "#fff6e2")[i % 4]) for i in range(12)]
        if horn:                                                             # yellow is what one shoots or grabs here: the horn
            q = np.array([0, 1.22, L / 2 - 0.72]); k.T("brass", mf.lathe([(0.05, 0.0), (0.08, 0.28), (0.17, 0.48), (0.36, 0.60), (0.34, 0.60), (0.10, 0.46)], 10).rotate(x=90).move(q[0], q[1] + 0.13, q[2] - 0.20), GRAB); k.T("brass", mf.torus(0.13, 0.04, 10, 5).rotate(z=90).move(0, q[1] + 0.13, q[2] - 0.24), GRAB); k.T("rubber", mf.sphere(0.13, 8, 5).move(0, q[1] + 0.13, q[2] - 0.42)); k.T("iron", mf.box(0.08, 0.16, 0.08).move(0, q[1] - 0.14, q[2]))
        solid and (k.block((0, 0.72, 0), (w, 1.0, L), "metal car"), k.block((0, 1.45, -0.85), (w, 0.75, L - 2.3), "metal car"))


def crowd(k, p0, p1, y, h=1.7, q=0, start=0.0, share=None, tint=(1, 1, 1), y1=None):
    """A strip of the crowd standing from p0 to p1 (x, z). start, share: which part of the picture (1 = 17 people)."""
    u0, v0, u1, v1 = k.cells_["crowd:%d" % q]; p0, p1 = np.asarray(p0, float), np.asarray(p1, float); L = float(np.linalg.norm(p1 - p0)); share = L / (h * 8 * 0.92) if share is None else share; y1 = y if y1 is None else y1; a = 0.0; P, I, UV = [], [], []
    while a < share - 1e-6:                                                  # the picture goes round
        s = (start + a) % 1.0; b = min(share, a + 1.0 - s); X = [(p0 + (p1 - p0) * t / share) for t in (a, b)]; Y = [y + (y1 - y) * t / share for t in (a, b)]; c = len(P); P += [(X[0][0], Y[0], X[0][1]), (X[1][0], Y[1], X[1][1]), (X[1][0], Y[1] + h, X[1][1]), (X[0][0], Y[0] + h, X[0][1])]; U = [u0 + (u1 - u0) * v for v in (s, s + b - a)]; UV += [(U[0], v0), (U[1], v0), (U[1], v1), (U[0], v1)]; I += [(c, c + 1, c + 2), (c, c + 2, c + 3)]; a = b
    k.B("cut", mf.Mesh(np.array(P), np.array(I), np.tile([0, 0, 1.0], (len(P), 1)), np.array(UV)), tint)


def win(k, q, x, y, w=1.0, h=1.4, z=0.0, frame_="#3a1f4a", sill=True, light=0.0):
    """A lit window in a front."""
    k.card("win:%d" % (q % 8), (x, y + h / 2, z), (0, 0, 1), w, h, off=0.05); k.P(mf.box(w + 0.24, 0.12, 0.16).move(x, y + h, z + 0.06), frame_)
    if sill:
        k.P(mf.box(w + 0.30, 0.10, 0.24).move(x, y - 0.12, z + 0.10), frame_)
    if light:
        k.lamp((x, y + h * 0.5, z + 0.8), "#ffb85a", light, 6.0)


def awning(k, x, y, w, cols=("#ff6a3a", "#fff0d8"), deep=1.05, drop=0.55, n=None):
    """Striped cloth over a shop window."""
    n = n or max(3, int(round(w / 0.42)))
    for i in range(n):
        a, b = x - w / 2 + w * i / n, x - w / 2 + w * (i + 1) / n; c = cols[i % 2]; nn = unit(np.array([0, deep, drop])); k.P(flat3([(a, y - drop, deep), (b, y - drop, deep), (b, y, 0.04), (a, y, 0.04)], nn), c); m = (a + b) / 2; k.P(flat3([(a, y - drop - 0.14, deep), (m, y - drop - 0.24, deep), (b, y - drop - 0.14, deep), (b, y - drop, deep), (a, y - drop, deep)], (0, 0, 1)), c); k.P(flat3([(a, y - drop, deep - 0.01), (b, y - drop, deep - 0.01), (b, y - 0.02, 0.03), (a, y - 0.02, 0.03)], -nn), rgb(c) * 0.55)
    k.T("iron", rod((x - w / 2, y - drop, deep - 0.03), (x + w / 2, y - drop, deep - 0.03), 0.03))


def hill(k, c, R, hs, color, az0=0.0, az1=360.0, n=40, seed=1, y=-2.0, rough=0.35, tint=None):
    """A ridge far away, torn from paper. hs: (low, high)."""
    az = np.linspace(az0, az1, n + 1); g = np.random.default_rng(seed); f = sum(np.sin(np.radians(az * w) + g.uniform(0, 6.3)) * a for w, a in ((1.0 if az1 - az0 < 359 else 2, 0.5), (3, 0.3), (7, rough * 0.5), (13, rough * 0.35))); f = (f - f.min()) / (np.ptp(f) + 1e-9); H = hs[0] + (hs[1] - hs[0]) * f; ends = np.clip(np.minimum(az - az0, az1 - az) / 12, 0, 1) if az1 - az0 < 359 else 1.0; H = y + (H - y) * ends; H[-1] = H[0] if az1 - az0 > 359 else H[-1]
    s, co = np.sin(np.radians(az)), np.cos(np.radians(az)); A = np.stack([c[0] + R * s, np.full(n + 1, y), c[1] + R * co], 1); B = np.stack([c[0] + R * s, H, c[1] + R * co], 1); P = np.stack([A[:-1], A[1:], B[1:], B[:-1]], 1).reshape(-1, 3); I = (np.arange(n)[:, None, None] * 4 + np.array([[0, 1, 2], [0, 2, 3]])).reshape(-1, 3); k.B("glow", painted(P, I, np.tile(rgb(color), (len(P), 1)), np.tile([0, 0, 1.0], (len(P), 1)) * 0 + pk.unit_rows(np.array([c[0], 0, c[1]]) - P * [1, 0, 1]))); return lambda a_: float(np.interp((a_ - az0) % 360 + az0, az, H))


def card_at(k, cell, c, az, el, R, w, h, spin=0.0, tint=(1, 1, 1), mat=None):
    """A picture in the sky that looks at c."""
    from build_floor7_night import dirs
    c = np.asarray(c, float); p = c + R * dirs(az, el); n = unit(c - p); k.quad(mat or k.sheet_of[cell], p, n, w, h, (0, 1, 0), k.cells_[cell], tint, spin)


def stars(k, c, R, n, low, seed=5, skip=None, energy=1.0):
    from build_floor7_sky import star4
    from build_floor7_night import dirs
    g = np.random.default_rng(seed)
    for _ in range(n):
        e = math.degrees(math.asin(g.uniform(math.sin(math.radians(low)), 0.995))); a = g.uniform(0, 360)
        if skip and abs((a - skip[0] + 180) % 360 - 180) * math.cos(math.radians(e)) < skip[2] and abs(e - skip[1]) < skip[2]:
            continue
        k.glow(star4(np.asarray(c, float) + R * dirs(a, e), np.asarray(c, float), float(g.choice([0.45, 0.7, 1.15], p=[0.6, 0.3, 0.1]))), ("#fff4d8", "#d8e4ff", "#ffd8c0")[int(g.integers(0, 3))], energy)


def cloud(k, c, az, el, R, w, col, rim=None, seed=0, n=7):
    """A flat cloud cut from paper, seen from c."""
    from build_floor7_night import dirs
    c = np.asarray(c, float); p = c + R * dirs(az, el); f = unit(c - p); u = unit(np.cross([0, 1.0, 0.001], f)); v = np.cross(f, u); g = np.random.default_rng(seed); t = np.linspace(0, math.pi, 22); top = 0.20 * w * (0.55 + 0.45 * np.sin(t)) * (1 + 0.22 * np.abs(np.sin(t * n / 2 + seed)) + 0.05 * g.normal(size=22)); X = -np.cos(t) * w / 2; low = -0.05 * w * np.sin(t) * (1 + 0.5 * np.sin(5 * t + seed))
    for s, col_, off in ((1.05, rim, 0.0), (1.0, col, 0.6)) if rim else ((1.0, col, 0.0),):
        O = np.concatenate([np.stack([X * s, top * np.sin(t) ** 0.4 * (s + 0.05 * (s > 1))], 1), np.stack([X, low], 1)[::-1][1:-1]]); q, I = pk.tessellate([tuple(a) for a in O]); k.B("glow", painted(p + f * off + q[:, :1] * u + q[:, 1:] * v, I, np.tile(rgb(col_), (len(q), 1)), np.tile(f, (len(q), 1))))


def bench(k, x, z, yaw=0.0, w=1.8, tint="#8a5a3a", y=None):
    with k.here(x, z, yaw, k.gy(x, z) if y is None else y):
        [k.T("wood", mf.box(w, 0.05, 0.13).move(0, 0.46, -0.16 + 0.16 * i), tint) for i in range(3)]; [k.T("wood", mf.box(w, 0.12, 0.05).move(0, 0.66 + 0.18 * i, -0.27 - 0.03 * i), tint) for i in range(2)]; [k.T("iron", mf.box(0.07, 0.92, 0.07).move(e * (w / 2 - 0.15), 0, -0.26)) for e in (-1, 1)]; [k.T("iron", mf.box(0.07, 0.46, 0.07).move(e * (w / 2 - 0.15), 0, 0.14)) for e in (-1, 1)]; k.block((0, 0.45, -0.06), (w, 0.9, 0.5), "wood bench")


def sofa(k, x, z, yaw=0.0, w=2.2, tint="#8a3a7a", y=0.0, trim="#ffc04a"):
    """High back: good to duck behind."""
    with k.here(x, z, yaw, y):
        k.T("velvet", mf.box(w, 0.44, 0.85, 0.06), tint); k.T("velvet", mf.box(w, 1.18, 0.26, 0.08).move(0, 0.06, -0.42), tint); [k.T("velvet", mf.box(0.24, 0.70, 0.90, 0.07).move(e * (w / 2 + 0.02), 0.04, 0), tint) for e in (-1, 1)]; [k.T("brass", octa((-w / 2 + w * (i + 0.5) / 5, 0.90, -0.27), 0.035), trim) for i in range(5)]; k.T("wood", mf.box(w * 0.5, 0.16, 0.12, 0.04).move(0, 1.20, -0.42), "#c8803a"); k.block((0, 0.6, -0.42), (w + 0.2, 1.24, 0.34), "wood sofa"); k.block((0, 0.25, 0.05), (w + 0.2, 0.5, 0.8), "wood sofa")


def barrel(k, x, z, y=None, tint="#d8302e", r=0.33, h=0.95, solid=True):
    with k.here(x, z, (x * 37) % 360, k.gy(x, z) if y is None else y):
        k.T("red", mf.lathe([(r, 0), (r, h * 0.30), (r * 1.06, h * 0.33), (r, h * 0.36), (r, h * 0.64), (r * 1.06, h * 0.67), (r, h * 0.70), (r, h)], 10, smooth=False), tint); k.T("red", mf.disc(r, 10).move(0, h, 0), rgb(tint) * 0.8); k.T("mustard", mf.lathe([(r * 1.015, h * 0.42), (r * 1.015, h * 0.58)], 10), GRAB); solid and k.block((0, h / 2, 0), (r * 1.8, h, r * 1.8), "metal barrel")
