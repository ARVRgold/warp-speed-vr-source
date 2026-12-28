"""build_floor10_things - what floor 10 is built of: round and flat pieces with room surfaces (light and shadow run over them), and the small things of
the place, all in the coordinates of the innermost `with k.here(...)`."""
import math

import numpy as np

import build_floor9_parts as pt
from build_floor9_parts import fan, pool, shape, soft  # noqa: F401
from pitkit import frame, mf, octa, rgb, rod, unit  # noqa: F401

GRAB, WEAK, PINK, ORANGE, MINT, GOLD, CREAM, VIOLET, SKYB, RED = "#ffd21e", "#ff3d94", "#ff5fae", "#ff9a3a", "#7dffd0", "#ffc23a", "#fff0d0", "#a070ff", "#5ac8ff", "#ff4a5a"
FIVE = ("#ff5a4a", "#ffb42a", "#3ae08a", "#4aa8ff", "#c86aff")                # the five cables of the band: low end, echo, hook, power chord, beat
UP3 = np.array([0, 1.0, 0])


# =============================================================================================== surfaces
def skin(k, mesh, look, solid=True):
    k._skin(mesh if k.M is None else mesh.transform(k.M), look, k.cur, collide="mesh" if solid else None)


def patch(P, nu, nv, uv, n=None, out=None):
    """Rows of points (nu x nv) as one surface; out: a point it looks away from."""
    P = np.asarray(P, float).reshape(-1, 3); I = np.array([t for i in range(nu - 1) for j in range(nv - 1) for q in [i * nv + j] for t in ((q, q + nv, q + nv + 1), (q, q + nv + 1, q + 1))]); T = P[I]; f = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); ok = np.linalg.norm(f, axis=1) > 1e-9; I, f, T = I[ok], f[ok], T[ok]; want = np.asarray(n, float) if n is not None else T.mean(1) - np.asarray(out, float)
    if (f * want).sum() < 0:
        I, f = I[:, ::-1], -f
    N = np.zeros_like(P); np.add.at(N, I.ravel(), np.repeat(f, 3, 0)); q = np.linalg.norm(N, axis=1); N[q < 1e-9] = (0, 1, 0); return mf.Mesh(P, I, N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9), np.asarray(uv, float).reshape(-1, 2))


def lines(a, b, step):
    return np.linspace(a, b, max(1, int(math.ceil((b - a) / step))) + 1)


def wall(k, r, h, look, x=0.0, y=0.0, z=0.0, seg=20, step=2.0, r1=None, arc=(0, 360), inside=False, solid=True):
    """The side of a drum, a mug, a tin: a round wall."""
    r1 = r if r1 is None else r1; A = np.radians(np.linspace(arc[0], arc[1], seg + 1)); V = lines(0, h, step); P = [(x + (r + (r1 - r) * v / h) * math.sin(a), y + v, z + (r + (r1 - r) * v / h) * math.cos(a)) for a in A for v in V]; uv = [(a * max(r, r1), v) for a in A for v in V]
    m = patch(P, len(A), len(V), uv, out=(x, y + h / 2, z)); m = m if not inside else m.flip() if hasattr(m, "flip") else m; skin(k, m, look, solid)


def disc(k, r, look, x=0.0, y=0.0, z=0.0, seg=20, step=2.4, r0=0.0, down=False, solid=True, rise=0.0):
    """A round top."""
    A = np.radians(np.linspace(0, 360, seg + 1)); R = lines(r0, r, step); P = [(x + q * math.sin(a), y + rise * (1 - (q / r) ** 2), z + q * math.cos(a)) for a in A for q in R]; uv = [(q * math.sin(a), q * math.cos(a)) for a in A for q in R]; skin(k, patch(P, len(A), len(R), uv, n=(0, -1 if down else 1, 0)), look, solid)


def drum(k, r, h, shell, head, hoop="#e8b04a", x=0.0, y=0.0, z=0.0, seg=20, solid=True, lugs=8, under=False):
    """A drum that stands: shell, skin on top, hoops and lugs. r, h in meters."""
    wall(k, r, h, shell, x, y, z, seg, solid=solid); disc(k, r + 0.01, head, x, y + h, z, seg, solid=solid); under and disc(k, r, head, x, y + 0.1, z, seg, down=True, solid=False)
    for v in (0.0, h - 0.55):
        k.T("brass", mf.lathe([(r + 0.02, 0), (r + 0.30, 0), (r + 0.30, 0.55), (r + 0.02, 0.55)], seg).move(x, y + v, z), hoop)
    for i in range(lugs):
        a = 2 * math.pi * (i + 0.5) / lugs; p = np.array([x + (r + 0.30) * math.sin(a), y, z + (r + 0.30) * math.cos(a)]); k.T("steel", mf.cylinder(0.13, h - 1.0, 6).move(p[0], p[1] + 0.5, p[2]), hoop); k.T("steel", mf.box(0.6, min(2.2, h * 0.4), 0.5).move(0, h / 2 - min(2.2, h * 0.4) / 2, 0).rotate(y=math.degrees(a)).move(*p), hoop)


def tube(k, pts, r, color, n=6, style="cable", samples=5, solid=False, mat=None):
    """A cable: round, soft bends. solid: a row of boxes one can walk over."""
    W = mf.catmull_rom(np.asarray(pts, float), samples); k.P(mf.tube(W, r, n), color)
    if solid:
        for a, b in zip(W[:-1], W[1:]):
            d = b - a; L = float(np.linalg.norm(d))
            if L > 0.05:
                M = frame((a + b) / 2, d / L, (0, 1, 0)); old = k.M; k.M = M if old is None else old @ M; k.block((0, 0, 0), (2 * r * 0.8, 2 * r * 0.9, L), "rubber cable"); k.M = old
    return W


def domino(k, x, y, z, yaw=0.0, a=3, b=5, lie=False, w=1.35, h=2.7, d=0.46, solid=True, tint="#2a1f4a"):
    """A domino, bigger than a door."""
    D = {0: (), 1: ((0, 0),), 2: ((-1, 1), (1, -1)), 3: ((-1, 1), (0, 0), (1, -1)), 4: ((-1, 1), (1, 1), (-1, -1), (1, -1)), 5: ((-1, 1), (1, 1), (0, 0), (-1, -1), (1, -1)), 6: ((-1, 1), (1, 1), (-1, 0), (1, 0), (-1, -1), (1, -1))}
    with k.here(x, z, yaw, y, -90 if lie else 0):
        q = (lambda m: m.move(0, 0, 0) if not lie else m.move(0, -h / 2, -d))
        k.P(q(mf.box(w, h, d)), tint); s = 1; k.glow(q(mf.box(w * 0.86, 0.07, 0.03).move(0, h / 2 - 0.035, d / 2 + 0.01)), "#fff0dc", 0.9)
        for c, n in ((h * 0.25, a), (h * 0.75, b)):
            for u, v in D[n]:
                k.glow(q(fan([(u * w * 0.27 + 0.13 * math.cos(t), c + v * h * 0.135 + 0.13 * math.sin(t), s * (d / 2 + 0.012)) for t in np.arange(0, 6.28, 0.785)], (0, 0, 1))), "#fff0dc", 0.95)
    if solid:
        with k.here(x, z, yaw, y):
            k.block((0, (d if lie else h) / 2, 0), (w, d if lie else h, h if lie else d), "plastic domino")


def pencil(k, p0, p1, r=0.4, color="#ffc02a", solid=False):
    """A pencil from its rubber to its point."""
    a, b = np.asarray(p0, float), np.asarray(p1, float); L = float(np.linalg.norm(b - a)); d = (b - a) / L; M = frame(a, d, (0, 1, 0) if abs(d[1]) < 0.9 else (1, 0, 0)); Z = lambda m: m.rotate(x=90).transform(M)                               # noqa: E731
    k.P(Z(mf.cylinder(r, L - 3.2 * r - 1.6 * r - r, 6).move(0, 1.6 * r + r, 0)), color); k.P(Z(mf.cylinder(r * 1.04, r, 8).move(0, 1.6 * r, 0)), "#b8c0d8"); k.P(Z(mf.cylinder(r * 0.96, 1.6 * r, 8)), "#ff7a9a"); k.P(Z(mf.lathe([(r, 0), (r * 0.30, 2.3 * r), (0.0, 2.32 * r)], 6).move(0, L - 3.2 * r, 0)), "#f0c890"); k.P(Z(mf.lathe([(r * 0.30, 0), (0.0, 0.9 * r)], 6).move(0, L - 0.9 * r, 0)), "#3a2a5a")
    if solid:
        old = k.M; M2 = frame((a + b) / 2, d, (0, 1, 0)); k.M = M2 if old is None else old @ M2; k.block((0, 0, 0), (2 * r * 0.9, 2 * r * 0.9, L), "wood pencil"); k.M = old


def matchbox(k, x, z, yaw=0.0, y=0.0, w=5.4, h=1.05, d=3.4, tint="#e8443a", stripe="#ffd21e", solid=True, cell=None):
    """A matchbox lying down: just right to duck behind."""
    with k.here(x, z, yaw, y):
        k.P(mf.box(w, h, d), tint); k.glow(fan([(-w * 0.38, h + 0.012, -d * 0.34), (w * 0.38, h + 0.012, -d * 0.34), (w * 0.38, h + 0.012, d * 0.34), (-w * 0.38, h + 0.012, d * 0.34)], UP3), stripe, 0.85)
        k.glow(fan([(1.0 * math.sin(t) * (0.7 if i % 2 else 1.25), h + 0.024, 1.0 * math.cos(t) * (0.7 if i % 2 else 1.25)) for i, t in enumerate(np.arange(16) * math.pi / 8)], UP3), tint, 0.95); k.P(mf.box(w * 1.004, h * 0.62, 0.05).move(0, h * 0.19, d / 2 + 0.005), "#6a3a4a"); k.P(mf.box(w * 1.004, h * 0.62, 0.05).move(0, h * 0.19, -d / 2 - 0.005), "#6a3a4a"); solid and k.block((0, h / 2, 0), (w, h, d), "wood matchbox")


def coin(k, x, z, y=0.0, r=0.66, h=0.11, color="#ffc23a", n=1, seed=0, solid=True):
    """Coins, a stack of them is cover."""
    g = np.random.default_rng(seed)
    for i in range(n):
        dx, dz = (g.uniform(-0.09, 0.09, 2) * r) if n > 1 else (0, 0); c = color if n == 1 else ("#ffc23a", "#e88a4a", "#d8d8f0")[int(g.integers(0, 3))]; k.P(mf.cylinder(r, h * 0.94, 18).move(x + dx, y + i * h, z + dz), c)
        if i == n - 1:
            k.glow(pt.fan([(x + dx + r * 0.62 * math.sin(t), y + (i + 1) * h - h * 0.05, z + dz + r * 0.62 * math.cos(t)) for t in np.arange(5) * 4 * math.pi / 5], UP3), "#a8641e", 0.9) if False else k.P(mf.torus(r * 0.80, r * 0.05, 16, 4).move(x + dx, y + (i + 1) * h - h * 0.06, z + dz), "#fff0b0")
    solid and k.block((x, y + n * h / 2, z), (2 * r * 0.86, n * h, 2 * r * 0.86), "metal coins")


def pick(k, x, z, yaw=0.0, y=0.0, s=1.6, color="#ff5fae", pitch=0.0, h=0.10):
    """A guitar pick as big as a table."""
    P = [(s * 0.5 * math.sin(t) * (1 - 0.32 * math.cos(t)), s * 0.55 * math.cos(t)) for t in np.linspace(0, 2 * math.pi, 15)[:-1]]
    with k.here(x, z, yaw, y, pitch):
        k.P(mf.prism([(u, -v) for u, v in P], h), color)


def knob(k, x, z, y=0.0, r=0.75, h=1.15, color="#2a1f4a", cap="#fff0dc", turn=30.0, solid=True, n=14):
    """A knob: cover at chest height."""
    with k.here(x, z, turn, y):
        P = [(r * (1.0 if i % 2 else 0.90) * math.sin(math.pi * i / n), r * (1.0 if i % 2 else 0.90) * math.cos(math.pi * i / n)) for i in range(2 * n)]; k.P(mf.lathe([(r * 1.22, 0), (r * 1.18, h * 0.16), (r * 0.98, h * 0.20)], 16), color); k.P(mf.prism(P[::-1], h * 0.80).move(0, h * 0.20, 0), color); k.glow(mf.box(r * 0.16, 0.03, r * 0.8).move(0, h, r * 0.42), cap, 1.0)
    solid and k.block((x, y + h / 2, z), (2 * r * 0.95, h, 2 * r * 0.95), "plastic knob")


def ball(k, x, z, y=0.0, r=1.12, color="#fff4e0", solid=True, seam=True):
    k.P(mf.sphere(r, 14, 9).move(x, y + r, z), color); seam and k.P(mf.torus(r * 1.004, 0.02, 20, 3).rotate(x=66, z=20).move(x, y + r, z), "#d8b8c8")
    solid and k.block((x, y + r * 0.9, z), (r * 1.5, r * 1.8, r * 1.5), "plastic ball")


def screw(k, x, z, yaw=0.0, L=2.6, r=0.20, tint="#c8d0f0", y=0.0):
    """A screw that lies about."""
    with k.here(x, z, yaw, y):
        k.T("steel", mf.lathe([(0.02, 0), (r * 0.7, L * 0.24), (r * 0.8, L * 0.9), (r * 2.0, L), (r * 1.9, L + r * 0.6), (0, L + r * 0.7)], 8).rotate(x=90).move(0, r * 1.4, 0), tint); [k.T("steel", mf.torus(r * 0.86, r * 0.16, 10, 4).rotate(x=80).move(0, r * 1.4, L * q), tint) for q in np.arange(0.24, 0.86, 0.13)]


def gate(k, w=2.4, h=2.6, out=True, glow=MINT, tint="#2a1f4a", dots=(3, 5), solid=True):
    """One side of a doorway as mice build it: two dominoes and a pencil across. The door is in the plane z = 0; this side is +z."""
    c = GRAB if out else glow
    for s in (-1, 1):
        x = s * (w / 2 + 0.36); k.P(mf.box(0.68, h + 0.35, 0.46).move(x, 0, 0.25), tint); solid and k.block((x, h / 2 + 0.15, 0.25), (0.68, h + 0.35, 0.46), "plastic frame")
        for v, n in ((h * 0.28, dots[0]), (h * 0.80, dots[1])):
            for u, e in {3: ((-1, 1), (0, 0), (1, -1)), 5: ((-1, 1), (1, 1), (0, 0), (-1, -1), (1, -1)), 2: ((-1, 1), (1, -1)), 4: ((-1, 1), (1, 1), (-1, -1), (1, -1)), 6: ((-1, 1), (1, 1), (-1, 0), (1, 0), (-1, -1), (1, -1)), 1: ((0, 0),)}[n]:
                k.glow(fan([(x + u * 0.18 + 0.075 * math.cos(t), v + e * 0.26 + 0.075 * math.sin(t), 0.492) for t in np.arange(0, 6.28, 1.05)], (0, 0, 1)), "#fff0dc", 0.95)
        k.glow(mf.box(0.05, h, 0.03).move(s * (w / 2 + 0.03), 0, 0.47), c, 1.2)
    pencil(k, (-w / 2 - 1.5, h + 0.62, 0.26), (w / 2 + 1.9, h + 0.62, 0.26), 0.27, GRAB if out else "#ff7a9a"); solid and k.block((0, h + 0.36, 0.25), (w + 2.0, 0.5, 0.46), "wood frame"); k.P(mf.box(w + 1.4, 0.30, 0.40).move(0, h, 0.22), tint); k.glow(mf.box(w, 0.05, 0.03).move(0, h - 0.02, 0.44), c, 1.2)
    k.lamp((0, h - 0.2, 1.2), c, 10.0 if out else 6.0, 8.0); k.halo((0, h + 0.1, 0.6), 0.9, c, 0.25)
    if out:
        pt.neon(k, "down", (0, h + 2.0, 0.40), (0, 0, 1), 1.5, GRAB, 6.0, 8.0, r=0.05, wall=0.05)


def bulbs(k, pts, colors, r=0.22, wire="#3a2a6a", power=0.0, drop=0.25, n=None, halo=0.5, lit=True):
    """A string of fairy lights along pts."""
    W = mf.catmull_rom(np.asarray(pts, float), 6); k.P(mf.tube(W, 0.05, 4), wire); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(W, axis=0), axis=1))]; n = n or max(2, int(s[-1] / 2.6))
    for i in range(n):
        p = np.array([np.interp((i + 0.5) / n * s[-1], s, W[:, j]) for j in range(3)]); c = colors[i % len(colors)]; k.P(mf.cylinder(r * 0.45, r * 0.7, 6).move(p[0], p[1] - r * 0.7, p[2]), "#3a2a5a"); (k.glow if lit else k.P)(mf.lathe([(0.0, -1.5 * r), (r * 0.72, -0.8 * r), (r * 0.62, -0.1 * r), (r * 0.35, 0.3 * r), (0.0, 0.32 * r)], 7).move(p[0], p[1] - r * 0.9, p[2]), *((c, 1.4) if lit else (rgb(c) * 0.35,)))
        lit and halo and k.halo((p[0], p[1] - r * 1.3, p[2]), r * 4.2, c, halo * 0.7); power and k.lamp((p[0], p[1] - r * 2, p[2]), c, power, 9.0)
