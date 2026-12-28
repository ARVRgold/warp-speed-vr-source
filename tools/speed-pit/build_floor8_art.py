"""Floor 8, HEAVY MEDIEVAL: the things a kingdom of volume is built from. Every shape is made here: amplifier cabinets and towers, battlements, fire bowls, banners,
bells, organ pipes, birches, mushrooms, crowns, gold heaps. Coordinates are those of the room one is in (x, z of the world, y from the room's floor)."""
import math

import numpy as np

import build_floor5_life as life
from pitkit import frame, octa, rgb, rod, unit  # noqa: F401
from pitkit import mf as _mf


class Centered(object):
    """The shapes of the forge, but boxes and cylinders have their middle at 0 (there they stand on it)."""
    def __getattr__(self, name):
        return getattr(_mf, name)

    @staticmethod
    def box(w, h, d, bevel=0.0):
        return _mf.box(w, h, d, bevel).move(0, -h / 2, 0)

    @staticmethod
    def cylinder(r, h, seg=16, caps=True, r_top=None):
        return _mf.cylinder(r, h, seg, caps, r_top).move(0, -h / 2, 0)


mf = Centered()

RED, GOLD, WINE, TEAL, LILAC, MOSS, PINK, NIGHT, BONE = "#d83048", "#f4b83c", "#7a1c48", "#1fa8a4", "#9a7ae0", "#4f9a4a", "#ff6ab0", "#2c2050", "#fff0d8"
IRON, WOOD, FIRE = "#5a5278", "#b8743c", "#ff9a3a"
sin, cos, pi = math.sin, math.cos, math.pi


def polar(c, r, a):
    return c[0] + r * sin(math.radians(a)), c[1] + r * cos(math.radians(a))


# ---------------------------------------------------------------------------------------------- pieces
def round_wall(k, x, z, y0, y1, r, look, n=12, rows=None, r1=None, a0=0.0, a1=360.0, inside=False, collide=None, smooth=True, C=None):
    """A round wall with a room surface: a tower, a trunk, a pipe chest. a0..a1: degrees from north, clockwise."""
    inside or abs(a1 - a0) < 359 or k.hollow((x - r, y0, z - r), (x + r, y1, z + r)); A = np.radians(np.linspace(a0, a1, n + 1)); Y = np.linspace(y0, y1, rows or max(2, int((y1 - y0) / 2.5) + 1)); r1 = r if r1 is None else r1; R_ = lambda y: r + (r1 - r) * (y - y0) / max(y1 - y0, 1e-6)                                 # noqa: E731
    k.grid(lambda a, y: (x + R_(y) * np.sin(a), y, z + R_(y) * np.cos(a)), A, Y, look, (lambda m: ([x, 0, z] - m) * [1, 0, 1]) if inside else (lambda m: (m - [x, 0, z]) * [1, 0, 1]), uv=lambda a, y: (a * max(r, r1), y), smooth=smooth, collide=collide, C=C)


def lathe_wall(k, x, z, prof, look, n=12, collide=None, smooth=True):
    """A turned shape with a room surface: prof = [(r, y), ...] from below."""
    p = np.asarray(prof, float); r = p[:, 0].max(); k.hollow((x - r, p[:, 1].min(), z - r), (x + r, p[:, 1].max(), z + r)); A = np.radians(np.linspace(0, 360, n + 1)); t = np.arange(len(p)); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    k.grid(lambda a, i: (x + np.interp(i, t, p[:, 0]) * np.sin(a), np.interp(i, t, p[:, 1]), z + np.interp(i, t, p[:, 0]) * np.cos(a)), A, t, look, lambda m: (m - [x, 0, z]) * [1, 0, 1] + [0, 0.02, 0], uv=lambda a, i: (a * max(p[:, 0].max(), 0.4) * 0.8, np.interp(i, t, s)), smooth=smooth, collide=collide)


def roof(k, x, z, y, r, h, look=("scales", RED), n=12, flag=GOLD, eave=0.35):
    """A pointed roof of shingles, a ball and a flag on it."""
    lathe_wall(k, x, z, [(r + eave, y - 0.25), (r * 0.62, y + h * 0.36), (r * 0.26, y + h * 0.72), (0.04, y + h)], look, n); k.grid(lambda a, q: (x + q * np.sin(a), y - 0.25 + 0 * a, z + q * np.cos(a)), np.linspace(0, 2 * pi, n + 1), (r * 0.9, r + eave), ("planks", "#8a5a68"), lambda m: np.tile([0, -1.0, 0], (len(m), 1)), smooth=False)
    k.P(mf.sphere(0.16 * max(1, r / 2), 8, 6).move(x, y + h + 0.1, z), GOLD)
    if flag:
        pennon(k, (x, y + h, z), 1.1 * max(1, r / 2), flag)


def pennon(k, p, s, color, toward=(1, 0, 0.35)):
    p = np.asarray(p, float); d = unit(np.asarray(toward, float)); k.P(rod(tuple(p), tuple(p + [0, 1.5 * s, 0]), 0.035 * s ** 0.5), IRON); a = p + [0, 1.45 * s, 0]; k.P(life.flat_([a, a + d * 0.55 * s + [0, -0.10 * s, 0], a + d * 1.2 * s + [0, -0.30 * s, 0], a + d * 0.5 * s + [0, -0.44 * s, 0], a + [0, -0.62 * s, 0]], None) if False else fan_([a, a + d * 0.55 * s + [0, -0.10 * s, 0], a + d * 1.2 * s + [0, -0.30 * s, 0], a + d * 0.5 * s + [0, -0.48 * s, 0], a + [0, -0.62 * s, 0]]), color)


def fan_(P):
    """A flat cloth seen from both sides."""
    P = np.asarray(P, float); n = np.cross(P[1] - P[0], P[2] - P[0]); n = n / max(np.linalg.norm(n), 1e-9); m = len(P); I = np.array([(0, i, i + 1) for i in range(1, m - 1)]); return mf.Mesh(np.concatenate([P + n * 0.004, P - n * 0.004]), np.concatenate([I, I[:, ::-1] + m]), np.concatenate([np.tile(n, (m, 1)), np.tile(-n, (m, 1))]), np.zeros((2 * m, 2)))


def cut_card(k, cell, center, normal, w, h, outline, up=(0, 1, 0), tint=(1, 1, 1), both=False, off=0.012):
    """A picture cut to a shape: outline in 0..1 of the cell."""
    u0, v0, u1, v1 = k.cells_[cell]; F = frame(center, normal, up); q = np.asarray(outline, float); c = q.mean(0); q = np.concatenate([[c], q]); m = len(q); sheet = k.sheet_of[cell]
    for s in ((1, -1) if both else (1,)):
        P = np.stack([(q[:, 0] - 0.5) * w, (q[:, 1] - 0.5) * h, np.full(m, off * s)], 1); P = P @ F[:3, :3].T + F[:3, 3]; nr = F[:3, 2] * s; I = np.array([(0, i, i % (m - 1) + 1) for i in range(1, m)]); T = P[I]
        if (np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]) @ nr).sum() < 0:
            I = I[:, ::-1]
        k.B(sheet, mf.Mesh(P, I, np.tile(nr, (m, 1)), np.stack([u0 + (u1 - u0) * q[:, 0], v0 + (v1 - v0) * q[:, 1]], 1)), tint)


BANNER = [(0.05, 0.995), (0.95, 0.995), (0.95, 0.145), (0.72, 0.205), (0.5, 0.012), (0.28, 0.205), (0.05, 0.145)]


def banner(k, p, normal, h, q=0, both=False, pole=True, tint=(1, 1, 1)):
    """A long banner without a word on it; p: middle of its upper edge."""
    p = np.asarray(p, float); w = h * 0.5; cut_card(k, "banner:%d" % (q % 4), tuple(p - [0, h / 2, 0]), normal, w, h, BANNER, tint=tint, both=both, off=0.03)
    if pole:
        n = unit(np.asarray(normal, float)); s = np.array([n[2], 0, -n[0]]); a, b = p + n * 0.05 - s * w * 0.58, p + n * 0.05 + s * w * 0.58; k.P(rod(tuple(a), tuple(b), 0.045 * max(1, h / 3)), GOLD); [k.P(octa(tuple(e), 0.09 * max(1, h / 3)), GOLD) for e in (a, b)]


def flame(k, p, s=1.0, color=FIRE, power=14.0, reach=11.0, n=3, halo=1.0, n_=(0, 0, 1)):
    """A fire as paper flames, with its light."""
    p = np.asarray(p, float); r = np.random.default_rng(int(abs(p[0] * 13 + p[2] * 7)) % 997)
    for i in range(n):
        a = i * 2 * pi / n + r.uniform(0, 1); q = p + [0.16 * s * cos(a), 0, 0.16 * s * sin(a)]; h = s * r.uniform(0.7, 1.0); k.glow(mf.cylinder(0.20 * s, h, 5, False, 0.01).move(q[0], q[1] + h / 2, q[2]), color, 1.0)
    k.glow(mf.cylinder(0.16 * s, 0.62 * s, 5, False, 0.01).move(p[0], p[1] + 0.31 * s, p[2]), "#ffe88a", 1.2)
    if halo:
        k.halo(tuple(p + [0, 0.4 * s, 0]), 1.5 * s * halo, color, 0.40, n_)
    if power:
        k.lamp(tuple(p + [0, 0.7 * s, 0]), "#ffb060", power, reach)


def firebowl(k, x, z, top=1.25, y=0.0, s=1.0, power=16.0, reach=12.0, solid=True, halo=1.0):
    """An iron bowl on three legs, its rim at `top`."""
    [k.P(rod((x + 0.42 * s * sin(a), y, z + 0.42 * s * cos(a)), (x + 0.20 * s * sin(a), y + top - 0.18 * s, z + 0.20 * s * cos(a)), 0.035 * s), IRON) for a in np.arange(3) * 2.094 + 0.4]
    k.P(mf.lathe([(0.10 * s, top - 0.36 * s), (0.36 * s, top - 0.22 * s), (0.46 * s, top), (0.38 * s, top), (0.28 * s, top - 0.12 * s)], 10).move(x, y, z), "#7a6aa8"); [k.P(octa((x + 0.46 * s * sin(a), y + top, z + 0.46 * s * cos(a)), 0.05 * s), GOLD) for a in np.arange(4) * pi / 2]
    flame(k, (x, y + top - 0.10 * s, z), 0.85 * s, power=power, reach=reach, halo=halo)
    if solid:
        k.block((x, y + top / 2, z), (0.8 * s, top, 0.8 * s), "metal bowl")


def torch(k, p, normal, s=1.0, power=12.0, reach=10.0):
    p = np.asarray(p, float); n = unit(np.asarray(normal, float)); q = p + n * 0.34 * s; k.P(rod(tuple(p + [0, -0.30 * s, 0]), tuple(q), 0.035 * s), IRON); k.P(mf.cylinder(0.07 * s, 0.30 * s, 7, True, 0.14 * s).move(q[0], q[1] + 0.10 * s, q[2]), "#7a6aa8"); flame(k, q + [0, 0.22 * s, 0], 0.55 * s, power=power, reach=reach, n_=tuple(n))


def amp(k, x, z, yaw=0.0, y=0.0, w=1.2, h=1.1, d=0.7, tint="#c83a50", cones=1, knobs=True, solid=True, cloth="#e8c890", pitch=0.0, roll=0.0, cell="cone", sheet=(1, 1, 1)):
    """A cabinet: a box with corners of iron, cloth or cones in front, the knobs above."""
    with k.here(x, z, yaw, y, pitch, roll):
        k.P(mf.box(w, h, d, min(0.05, w * 0.05)).move(0, h / 2, 0), tint); top = 0.20 * min(1.0, h) if knobs else 0.0; m = 0.06 * min(w, h); fw, fh = w - 2 * m, h - 2 * m - top; P = [(-fw / 2, m, d / 2 + 0.012), (fw / 2, m, d / 2 + 0.012), (fw / 2, m + fh, d / 2 + 0.012), (-fw / 2, m + fh, d / 2 + 0.012)]
        k.skin(P, [(0, 1, 2), (0, 2, 3)], ("grille", cloth), lambda c: np.tile([0, 0, 1.0], (len(c), 1)), collide="none" if False else None)
        if knobs:
            k.card("knobs", (0, h - m - top * 0.42, d / 2 + 0.014), (0, 0, 1), min(fw, top * 0.9 * 4), min(fw / 4, top * 0.9))
        c = {1: [(0, 0.5)], 2: [(-0.26, 0.5), (0.26, 0.5)], 3: [(0, 0.22), (0, 0.72)], 4: [(-0.25, 0.26), (0.25, 0.26), (-0.25, 0.74), (0.25, 0.74)]}.get(cones, []); r = {1: 0.42 * min(fw, fh), 2: min(0.23 * fw, 0.42 * fh), 3: min(0.42 * fw, 0.23 * fh), 4: min(0.22 * fw, 0.22 * fh)}.get(cones, 0)
        [k.round_card(cell, (u * fw, m + v * fh, d / 2 + 0.03), (0, 0, 1), r, 18, sheet) for u, v in c]; [k.P(octa((sx * w / 2, sy, d / 2), 0.07 * min(w, 1.6)), GOLD) for sx in (-1, 1) for sy in (0.04, h - 0.04)]
        if solid:
            k.block((0, h / 2, 0), (w, h, d), "wood amplifier")
        k.hollow((-w / 2, 0, -d / 2), (w / 2, h, d / 2))


def wallamp(k, p, normal, r, tint=(1, 1, 1), rim=GOLD, n=22, cell="cone"):
    """A loudspeaker let into a wall."""
    n_ = unit(np.asarray(normal, float)); k.round_card(cell, tuple(np.asarray(p, float) + n_ * 0.05), tuple(n_), r, n, tint); F = frame(p, tuple(n_)); k.T("white", mf.torus(r * 1.02, r * 0.07, n, 6).transform(np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, 0], [0, 0, 0, 1.0]])).transform(F), rim)


def merlons(k, a, b, y, n, look, w=1.0, h=0.85, t=0.55, solid=False, top=None):
    """Teeth on a wall from a to b (x, z)."""
    a, b = np.asarray(a, float), np.asarray(b, float); d = (b - a) / np.linalg.norm(b - a); yaw = math.degrees(math.atan2(d[1], -d[0])) if False else math.degrees(math.atan2(d[0], d[1])) - 90
    for i in range(n):
        q = a + (b - a) * (i + 0.5) / n; boxy(k, (q[0], y + h / 2, q[1]), (w, h, t), look, yaw, top, solid)


def boxy(k, c, size, look, yaw=0.0, top=None, solid=False, name="stone", skip=()):
    """A block of a room surface, turned as one likes."""
    w, h, d = np.asarray(size, float) / 2; V = np.array([(sx * w, sy * h, sz * d) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]); F = {"-x": (0, 1, 3, 2), "+x": (4, 5, 7, 6), "-y": (0, 1, 5, 4), "+y": (2, 3, 7, 6), "-z": (0, 2, 6, 4), "+z": (1, 3, 7, 5)}
    with k.here(c[0], c[2], yaw, c[1]):
        k.hollow((-w, -h, -d), (w, h, d))
        for part, l in ((("-x", "+x", "-z", "+z", "-y"), look), (("+y",), top or look)):
            I = [t for f in part if f not in skip for q in [F[f]] for t in ((q[0], q[1], q[2]), (q[0], q[2], q[3]))]; I and k.skin(V, I, l, lambda m: m)
        if solid:
            k.block((0, 0, 0), size, name)


def barrel(k, x, z, y=0.0, s=1.0, tint="#c8803e", solid=True, lid=True):
    k.P(mf.lathe([(0.34 * s, 0), (0.43 * s, 0.28 * s), (0.45 * s, 0.50 * s), (0.43 * s, 0.72 * s), (0.34 * s, 1.0 * s)], 12).move(x, y, z), tint); [k.P(mf.torus(r * s, 0.028 * s, 14, 5).move(x, y + h * s, z), IRON) for r, h in ((0.41, 0.20), (0.41, 0.80))]
    if lid:
        k.round_card("lid", (x, y + 0.985 * s, z), (0, 1, 0), 0.36 * s, 12)
    if solid:
        k.block((x, y + 0.5 * s, z), (0.80 * s, s, 0.80 * s), "wood barrel")


def crate(k, x, z, y=0.0, s=1.0, yaw=0.0, solid=True):
    with k.here(x, z, yaw, y):
        k.P(mf.box(s * 0.98, s * 0.98, s * 0.98).move(0, s / 2, 0), WOOD); [k.card("crate", (n[0] * s * 0.495, s / 2, n[2] * s * 0.495), n, s, s) for n in ((0, 0, 1), (0, 0, -1), (1, 0, 0), (-1, 0, 0))]; k.card("crate", (0, s * 0.992, 0), (0, 1, 0), s, s, up=(0, 0, 1))
        if solid:
            k.block((0, s / 2, 0), (s, s, s), "wood crate")


def bell(k, p, s=1.0, tint=GOLD, rope=1.0, solid=False):
    """p: where it hangs from."""
    x, y, z = p; k.T("white", mf.lathe([(0.02, -0.10 * s), (0.22 * s, -0.12 * s), (0.30 * s, -0.36 * s), (0.36 * s, -0.75 * s), (0.56 * s, -1.0 * s), (0.50 * s, -1.0 * s), (0.30 * s, -0.75 * s)][::-1], 14).move(x, y, z), tint); k.P(mf.sphere(0.11 * s, 8, 6).move(x, y - 1.02 * s, z), IRON); k.P(mf.torus(0.09 * s, 0.03 * s, 10, 5).transform(np.array([[1, 0, 0, x], [0, 0, 1, y - 0.03 * s], [0, 1, 0, z], [0, 0, 0, 1.0]])), IRON)
    if rope:
        k.P(rod((x, y, z), (x, y + rope, z), 0.03 * s ** 0.5), IRON)


def pipe(k, x, z, y0, y1, r, tint, mouth=None, n=10, dim=1.0, toward=None):
    """An organ pipe as cut paper: a bright stripe toward the flight, dark sides, violet mist below, evening red above. mouth: height of its mouth; toward: where it looks (x, z)."""
    k.hollow((x - r, y0, z - r), (x + r, y1 + 0.2, z + r)); c = rgb(tint) if isinstance(tint, str) else np.asarray(tint, float); d = unit(np.array([(toward or (12, z))[0] - x, 0, (toward or (12, z))[1] - z], float)); a0 = math.atan2(d[0], d[2]); A = a0 + (np.arange(n) + 0.5) * 2 * pi / n; mist, red = rgb("#45227e"), rgb("#ff9aa0"); Y = [y0, min(-9.0, y1 - 2), min(3.0, y1 - 1), y1]; P, C = [], []
    for i in range(n):
        a, b = A[i - 1], A[i]; f = cos((a + b) / 2 - a0); s_ = -sin((a + b) / 2); t = 1.22 if f > 0.93 else 0.98 if f > 0.45 else 0.76 if f > -0.1 else 0.55; w = max(0.0, s_ - 0.35) * 0.8
        if f < -0.75:
            continue
        for j in range(3):
            for (q, yy) in ((a, Y[j]), (b, Y[j]), (b, Y[j + 1]), (a, Y[j]), (b, Y[j + 1]), (a, Y[j + 1])):
                g = min(1.0, max(0.0, (yy + 30.0) / 24.0)); up = min(1.0, max(0.0, (yy - 2.0) / 26.0)); P.append((x + r * sin(q), yy, z + r * cos(q))); C.append(((c * t) * (1 - 0.42 * w) + red * 0.42 * w) * dim * g * (1 - 0.25 * up) + red * dim * 0.25 * up * g * t + mist * (1 - g))
    P = np.array(P); I = np.arange(len(P)).reshape(-1, 3); T = P[I]; N = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); bad = (N * (T.mean(1) - [x, 0, z]) * [1, 0, 1]).sum(1) < 0; I = np.where(bad[:, None], I[:, ::-1], I); m = _mf.Mesh(P, I, np.tile([0, 1.0, 0], (len(P), 1)), np.zeros((len(P), 2))); m.C[:, :3] = np.float32(np.clip(np.array(C), 0, 1)); k.B("glow", m)
    q = a0 + np.linspace(-1.75, 1.75, max(5, n - 2)); ring = np.concatenate([np.stack([x + rr * np.sin(q), np.full(len(q), yy), z + rr * np.cos(q)], 1) for rr, yy in ((r * 1.10, y1 - 0.42 * r), (r * 1.10, y1))]); e = len(q); I = np.array([t for i in range(e - 1) for t in ((i, i + 1, e + i + 1), (i, e + i + 1, e + i))]); k.glow(_mf.Mesh(ring, I, np.tile([0, 1.0, 0], (2 * e, 1)), np.zeros((2 * e, 2))), tuple(np.clip(rgb("#ffcf6a") * (0.72 + 0.28 * dim) * dim ** 0.5, 0, 1)), 1.0)
    if mouth is not None and toward is not None:
        # painted like the pipes of old organs: bands of diamonds, arrows and rings
        s_ = int(abs(x * 7 + z * 13)); C2 = ("#ffe8b0", "#5a2aa0", "#ff5a9a", "#ffcf6a", "#2a9ab0")[s_ % 5]; f_ = [i for i in range(n) if cos((A[i - 1] + A[i]) / 2 - a0) > -0.15]; at_ = lambda i, u, yy: (x + 1.018 * r * (sin(A[i - 1]) * (1 - u) + sin(A[i]) * u), yy, z + 1.018 * r * (cos(A[i - 1]) * (1 - u) + cos(A[i]) * u)); h = min(1.5, 1.1 * r)     # noqa: E731
        for j, yb in enumerate((mouth + 2.4 * r, mouth + 2.4 * r + 4.2, mouth - 1.5 * r - h)):
            if yb + h > y1 - 0.6 * r or yb < -14:
                continue
            for i in f_:
                kind = (s_ + j) % 3; shapes = ([(0.0, 0.5), (0.5, 0.0), (1.0, 0.5), (0.5, 1.0)],) if kind == 0 else ([(0, 0.0), (0.5, 0.35), (0.5, 0.65), (0, 0.3)], [(0.5, 0.35), (1, 0.0), (1, 0.3), (0.5, 0.65)]) if kind == 1 else ([(0, 0.0), (1, 0.0), (1, 0.22), (0, 0.22)], [(0, 0.5), (1, 0.5), (1, 0.6), (0, 0.6)])
                for sh in shapes:
                    Q = np.array([at_(i, u, yb + v * h) for u, v in sh]); nn = np.cross(Q[1] - Q[0], Q[2] - Q[0]); Q = Q if nn @ (Q.mean(0) - [x, Q[:, 1].mean(), z]) > 0 else Q[::-1]; f = cos((A[i - 1] + A[i]) / 2 - a0); k.glow(_mf.Mesh(Q, np.array([(0, 1, 2), (0, 2, 3)]), np.tile([0, 1.0, 0], (4, 1)), np.zeros((4, 2))), tuple(np.clip(rgb(C2) * dim * (1.0 if f > 0.93 else 0.86 if f > 0.45 else 0.68), 0, 1)), 1.0)
        q = np.array([x, mouth, z]) + d * r * 1.0; s = np.array([d[2], 0, -d[0]]); w = r * 0.60; o = d * 0.10; k.glow(fan_([q - s * w - [0, r * 0.5, 0] + o, q + s * w - [0, r * 0.5, 0] + o, q + s * w + [0, r * 0.45, 0] + o, q - s * w + [0, r * 0.45, 0] + o]), "#1c0c40", 1.0); k.glow(fan_([q - s * w * 1.12 + [0, r * 0.45, 0] + o * 1.3, q + s * w * 1.12 + [0, r * 0.45, 0] + o * 1.3, q + s * w * 0.6 + [0, r * 1.25, 0] + o * 1.3, q + [0, r * 1.7, 0] + o * 1.3, q - s * w * 0.6 + [0, r * 1.25, 0] + o * 1.3]), tuple(np.clip(c * 0.55 * dim + 0.08, 0, 1)), 1.0); k.glow(fan_([q - s * w * 1.12 - [0, r * 0.72, 0] + o * 1.3, q + s * w * 1.12 - [0, r * 0.72, 0] + o * 1.3, q + s * w * 1.12 - [0, r * 0.5, 0] + o * 1.3, q - s * w * 1.12 - [0, r * 0.5, 0] + o * 1.3]), "#ffcf6a", 1.0)


def birch(k, x, z, y0, y1, r, tint="#c8ece0", n=9, solid=False, lean=0.0, flare=1.7):
    """A silver birch: paper bark, wide at its foot."""
    lathe_wall(k, x, z, [(r * flare, y0), (r * 1.15, y0 + min(2.2, (y1 - y0) * 0.12)), (r, y0 + (y1 - y0) * 0.4), (r * 0.82, y1)], ("bark", tint), n)
    if solid:
        k.block((x, (y0 + min(y1, y0 + 6)) / 2, z), (r * 2.2, min(y1 - y0, 6), r * 2.2), "wood birch")


def crown_(k, x, z, y, r, tint="#3f9a7a", seed=0, squash=0.62, n=10, lift=0.0):
    """A bunch of leaves, like a cloud."""
    k.hollow((x - r * 1.15, y - r * squash * 1.15, z - r * 1.15), (x + r * 1.15, y + r * squash * 1.15, z + r * 1.15)); q = np.random.default_rng(seed); A = np.linspace(0, 2 * pi, n + 1); E = np.radians((-88, -50, -10, 28, 62, 88)); f = {(i % n, j): q.uniform(0.86, 1.14) for i in range(n + 1) for j in range(len(E))}
    X = np.array([[[x + r * f[(i % n, j)] * cos(e) * sin(a), y + squash * r * f[(i % n, j)] * sin(e), z + r * f[(i % n, j)] * cos(e) * cos(a)] for j, e in enumerate(E)] for i, a in enumerate(A)]); P = X.reshape(-1, 3); m = len(E); I = [t for i in range(n) for j in range(m - 1) for s in [i * m + j] for t in ((s, s + m, s + m + 1), (s, s + m + 1, s + 1))]; uv = np.stack([np.repeat(A * r * 0.8, m), np.tile(E * r * squash * 1.2, n + 1)], 1); C = np.clip(0.95 + 0.25 * (P[:, 1] - y) / (r * squash), 0.72, 1.2)[:, None]; k.skin(P, I, ("leaves", tint), lambda c: c - [x, y - lift, z], uv, smooth=True, C=C)


def mushroom(k, x, z, s=1.0, y=0.0, cap=PINK, stem=BONE, glow=None, seed=0, solid=True, spots=6):
    """A mushroom as tall as a person, or a house. Its underside glows."""
    q = np.random.default_rng(seed); k.P(mf.lathe([(0.20 * s, 0), (0.13 * s, 0.35 * s), (0.12 * s, 0.75 * s), (0.17 * s, 0.98 * s)], 9).move(x, y, z), stem); k.T("white", mf.lathe([(0.62 * s, 0.93 * s), (0.66 * s, 1.00 * s), (0.54 * s, 1.24 * s), (0.30 * s, 1.40 * s), (0.02, 1.45 * s)], 14).move(x, y, z), cap); k.glow(mf.lathe([(0.60 * s, 0.94 * s), (0.17 * s, 0.98 * s)], 14).move(x, y, z), glow or "#ffd0a0", 1.0) if False else k.P(mf.lathe([(0.17 * s, 0.98 * s), (0.62 * s, 0.93 * s)], 14).move(x, y, z), "#ffe8c0")
    for i in range(spots):
        a, e = i * 2.4 + q.uniform(0, 1), q.uniform(0.25, 0.9); rr = 0.64 * s * cos(e * 1.2) * 0.96; h = (1.02 + 0.40 * sin(e * 1.35)) * s; p = np.array([x + rr * sin(a), y + h, z + rr * cos(a)]); n = unit(np.array([sin(a) * cos(e), sin(e) + 0.25, cos(a) * cos(e)])); F = frame(tuple(p), tuple(n)); k.P(mf.sphere(q.uniform(0.05, 0.09) * s, 7, 5).scale(1, 1, 0.35).transform(F), BONE)
    if glow:
        k.lamp((x, y + 0.80 * s, z + 0.3 * s), glow, 5.0 * s, 4.0 + 2.5 * s); k.halo((x, y + 0.9 * s, z), 0.9 * s, glow, 0.22)
    if solid:
        k.block((x, y + 0.6 * s, z), (0.5 * s, 1.2 * s, 0.5 * s), "wood mushroom")


def lights(k, a, b, n=9, sag=0.8, cols=("#ffe08a", "#ffb04a", "#ff8ab0"), r=0.10, lamps=1, power=8.0, reach=8.0):
    """A string of paper lanterns from a to b."""
    a, b = np.asarray(a, float), np.asarray(b, float); p = [a + (b - a) * t - np.array([0, 4 * sag * t * (1 - t), 0]) for t in np.linspace(0, 1, n + 2)]; k.P(mf.tube([tuple(q) for q in p], 0.018, 4, False), NIGHT)
    for i, q in enumerate(p[1:-1]):
        k.glow(octa(tuple(q - [0, r * 1.3, 0]), r, r * 1.35), cols[i % len(cols)], 1.1)
    for i in range(lamps):
        q = p[int((i + 0.5) * len(p) / lamps)]; k.lamp(tuple(q - [0, 0.5, 0]), cols[i % len(cols)], power, reach)


def crownthing(k, x, z, y, s, tint=GOLD, yaw=0.0, pitch=0.0, roll=0.0, gem=RED, solid=False):
    """A crown for a head as large as a cart."""
    with k.here(x, z, yaw, y, pitch, roll):
        n = 7; A = np.linspace(0, 2 * pi, 2 * n + 1); top = np.array([1.0 if i % 2 else 0.42 for i in range(2 * n + 1)]) * s * 0.9; B = np.stack([s * np.sin(A), 0 * A, s * np.cos(A)], 1); T = np.stack([1.14 * s * np.sin(A), top, 1.14 * s * np.cos(A)], 1)
        for q, f in ((1.0, 1), (0.93, -1)):
            P = np.concatenate([B * [q, 1, q], T * [q, 1, q]]); m = 2 * n + 1; I = [t for i in range(2 * n) for t in ((i, i + 1, m + i + 1), (i, m + i + 1, m + i))]; N = np.concatenate([np.stack([np.sin(A), 0 * A, np.cos(A)], 1)] * 2) * f; TT = P[np.array(I)]; bad = (np.cross(TT[:, 1] - TT[:, 0], TT[:, 2] - TT[:, 0]) * N[np.array(I)[:, 0]]).sum(1) < 0; I = np.where(bad[:, None], np.array(I)[:, ::-1], np.array(I)); k.P(mf.Mesh(P, I, N, np.zeros((len(P), 2))), tint)
        k.P(mf.torus(s * 1.0, s * 0.08, 22, 6).move(0, 0.06 * s, 0), "#c87a2a"); k.P(mf.torus(s * 1.045, s * 0.035, 22, 5).move(0, 0.40 * s, 0), "#c87a2a"); [k.P(mf.sphere(0.045 * s, 7, 5).move(1.03 * s * sin(a), 0.24 * s, 1.03 * s * cos(a)), BONE) for a in A[0:-1:2]]; [k.P(octa((1.16 * s * sin(a), 0.98 * s * 0.9, 1.16 * s * cos(a)), 0.10 * s), gem) for a in A[1::2]]; [k.P(octa((1.03 * s * sin(a), 0.24 * s, 1.03 * s * cos(a)), 0.09 * s), (TEAL, RED)[i % 2]) for i, a in enumerate(A[1::2])]
        if solid:
            k.block((0, 0.4 * s, 0), (1.9 * s, 0.8 * s, 1.9 * s), "metal crown")


def goblet(k, x, z, y, s, tint=GOLD, pitch=0.0, roll=0.0, yaw=0.0, solid=False):
    with k.here(x, z, yaw, y, pitch, roll):
        k.T("white", mf.lathe([(0.34 * s, 0), (0.30 * s, 0.06 * s), (0.07 * s, 0.14 * s), (0.06 * s, 0.46 * s), (0.20 * s, 0.56 * s), (0.38 * s, 0.80 * s), (0.40 * s, 1.15 * s), (0.36 * s, 1.15 * s), (0.30 * s, 0.82 * s), (0.02, 0.66 * s)], 14), tint); [k.P(octa((0.39 * s * sin(a), 0.92 * s, 0.39 * s * cos(a)), 0.07 * s), (RED, TEAL, LILAC)[i % 3]) for i, a in enumerate(np.arange(6) * pi / 3)]; k.glow(mf.cylinder(0.30 * s, 0.01, 14).move(0, 0.98 * s, 0), "#6a1a4a", 1.0); [k.P(mf.torus(rr * s, 0.022 * s, 16, 5).move(0, yy * s, 0), "#c87a2a") for rr, yy in ((0.385, 1.14), (0.375, 0.78), (0.09, 0.30), (0.32, 0.05))]
        if solid:
            k.block((0, 0.55 * s, 0), (0.8 * s, 1.1 * s, 0.8 * s), "metal goblet")


def axguitar(k, x, z, y, L, yaw=0.0, pitch=0.0, roll=0.0, tint=RED, solid=False):
    """A guitar as tall as a house, its body two blades."""
    with k.here(x, z, yaw, y, pitch, roll):
        t = 0.10 * L; body = [(-0.05, 0.06), (-0.20, 0.30), (-0.17, 0.44), (-0.05, 0.34), (0.05, 0.34), (0.17, 0.44), (0.20, 0.30), (0.05, 0.06), (0.17, -0.02), (0.13, -0.16), (0, -0.10), (-0.13, -0.16), (-0.17, -0.02)]; body = [(-0.045, 0.30), (-0.20, 0.36), (-0.24, 0.20), (-0.19, 0.02), (-0.06, 0.05), (0.06, 0.05), (0.19, 0.02), (0.24, 0.20), (0.20, 0.36), (0.045, 0.30)]
        k.T("white", mf.extrude_xy([(u * L, v * L) for u, v in body], t * 0.6), tint)
        for s in (-1, 1):
            q = [(s * 0.20, 0.36), (s * 0.29, 0.30), (s * 0.31, 0.18), (s * 0.27, 0.06), (s * 0.19, 0.02), (s * 0.24, 0.20)]; k.P(mf.extrude_xy([(u * L, v * L) for u, v in (q if s < 0 else q[::-1])], t * 0.22), "#e8f0ff")
        k.P(mf.box(0.055 * L, 0.66 * L, t * 0.5).move(0, 0.60 * L, t * 0.12), "#d89a58"); [k.P(mf.box(0.058 * L, 0.008 * L, t * 0.10).move(0, (0.40 + 0.055 * i) * L, t * 0.38), BONE) for i in range(9)]; k.T("white", mf.extrude_xy([(-0.035 * L, 0.92 * L), (0.035 * L, 0.92 * L), (0.07 * L, 1.08 * L), (0, 1.03 * L), (-0.07 * L, 1.08 * L)], t * 0.5), tint)
        [k.P(mf.box(0.13 * L, 0.022 * L, t * 0.2).move(0, v * L, t * 0.36), NIGHT) for v in (0.14, 0.24)]; [k.P(rod((u * L, 0.09 * L, t * 0.52), (u * L * 0.8, 0.96 * L, t * 0.46), 0.0022 * L), BONE) for u in (-0.018, -0.006, 0.006, 0.018)]
        if solid:
            k.block((0, 0.5 * L, 0), (0.5 * L, L, t), "wood guitar")


def heap(k, x, z, r, h, y=0.0, seed=0, look=("hoard", "#ffd060"), n=14, solid=False):
    """A heap of gold."""
    k.hollow((x - r, y - 0.1, z - r), (x + r, y + h, z + r))
    q = np.random.default_rng(seed); A = np.linspace(0, 2 * pi, n + 1); f = q.uniform(0.86, 1.14, n); f = np.r_[f, f[0]]; t = (1.0, 0.72, 0.44, 0.18, 0.0); v = (0.0, 0.34, 0.68, 0.93, 1.0)
    k.grid(lambda a, i: (x + r * np.interp(i, range(5), t) * np.interp(a, A, f) * np.sin(a), y + h * np.interp(i, range(5), v), z + r * np.interp(i, range(5), t) * np.interp(a, A, f) * np.cos(a)), A, np.arange(5), look, lambda c: np.tile([0, 1.0, 0], (len(c), 1)), uv=lambda a, i: (r * np.interp(i, range(5), t) * np.sin(a), r * np.interp(i, range(5), t) * np.cos(a)))
    if solid:
        k.block((x, y + h * 0.35, z), (r * 1.1, h * 0.7, r * 1.1), "metal gold")


def crystals(k, x, z, y=0.0, s=1.0, seed=0, tint="#5af0c0", n=5, glow=True, up=(0, 1, 0), power=8.0, solid=False):
    """Grown light: six-sided points."""
    q = np.random.default_rng(seed); u = unit(np.asarray(up, float)); F = frame((x, y, z), tuple(u)); C = rgb(tint)
    for i in range(n):
        a = i * 2.4; d = 0.0 if i == 0 else q.uniform(0.18, 0.42) * s; h = s * (1.5 if i == 0 else q.uniform(0.6, 1.1)); r = 0.16 * s * (1.2 if i == 0 else 0.8); e = np.array([cos(a) * d, sin(a) * d, 0]); t = e * 0.9 + [0, 0, h]; m = mf.cylinder(r, h * 0.75, 6, False, r * 0.9).move(0, h * 0.375, 0).merge(mf.cylinder(r * 0.9, h * 0.25, 6, False, 0.005).move(0, h * 0.875, 0)) if False else None
        ax_ = unit(np.asarray(t - e)); G = frame(tuple(e), tuple(ax_)); A = np.arange(6) * pi / 3; ring = lambda rr, zz: np.stack([rr * np.cos(A), rr * np.sin(A), np.full(6, zz)], 1)                                                    # noqa: E731
        P = np.concatenate([ring(r, 0), ring(r * 0.94, h * 0.72), [[0, 0, h]]]); T = [t_ for j in range(6) for t_ in ((j, (j + 1) % 6, 6 + (j + 1) % 6), (j, 6 + (j + 1) % 6, 6 + j), (6 + j, 6 + (j + 1) % 6, 12))]; V = P[np.array(T)].reshape(-1, 3); N = np.cross(V[1::3] - V[0::3], V[2::3] - V[0::3]); N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9); w = np.repeat(np.clip(0.62 + 0.42 * N[:, 0] + 0.25 * N[:, 1], 0.30, 1.15), 3)[:, None]; m = mf.Mesh(V, np.arange(len(V)).reshape(-1, 3), np.repeat(N, 3, 0), np.zeros((len(V), 2))).transform(G).transform(F); m.C[:, :3] = np.float32(np.clip(C * w + 0.16 * (w > 0.95), 0, 1)); k.B("glow", m)
    if glow:
        k.lamp((x + u[0] * s, y + u[1] * s, z + u[2] * s), tint, power * s, 5 + 3 * s); k.halo((x + u[0] * 0.7 * s, y + u[1] * 0.7 * s, z + u[2] * 0.7 * s), 1.4 * s, tint, 0.25)
    if solid:
        k.block((x, y + 0.6 * s, z), (0.9 * s, 1.2 * s, 0.9 * s), "stone crystal")


def armor(k, x, z, yaw=0.0, y=0.0, s=1.0, tint="#b8b8e0", plume=RED, pose=0, solid=True):
    """An empty suit of armor on a stand; its visor is a loudspeaker's grille."""
    with k.here(x, z, yaw, y, 0, 0, s):
        k.P(mf.cylinder(0.34, 0.16, 12).move(0, 0.08, 0), "#7a4a58"); [k.P(mf.cylinder(0.085, 0.72, 8, True, 0.11).move(q * 0.13, 0.52, 0), tint) for q in (-1, 1)]; k.T("white", mf.lathe([(0.17, 0.84), (0.25, 0.98), (0.31, 1.24), (0.28, 1.42), (0.12, 1.50)], 12), tint); [k.P(mf.sphere(0.135, 9, 6).move(q * 0.33, 1.38, 0), tint) for q in (-1, 1)]; [k.P(rod((q * 0.36, 1.32, 0), (q * 0.42, 1.02, 0.10), 0.07), tint) for q in (-1, 1)]; [k.P(rod((q * 0.42, 1.02, 0.10), (q * 0.20, 0.92, 0.32), 0.065), tint) for q in (-1, 1)]
        k.T("white", mf.lathe([(0.15, 1.50), (0.19, 1.58), (0.19, 1.74), (0.13, 1.88), (0.02, 1.93)], 12), tint); k.P(mf.box(0.27, 0.05, 0.05).move(0, 1.70, 0.175), NIGHT); [k.P(mf.box(0.03, 0.09, 0.03).move(u, 1.60, 0.185), NIGHT) for u in (-0.07, 0, 0.07)]; k.P(mf.tube([(0, 1.92, 0), (0, 2.06, -0.05), (0, 2.02, -0.22), (0, 1.84, -0.30)], 0.05, 6), plume)
        if solid:
            k.block((0, 0.95, 0), (0.75, 1.9, 0.6), "metal armor")


def ghost(k, x, z, h=1.8, r=0.5, seed=0, tint="#8ad8d0", y=0.0, solid=True):
    """A dust sheet over something one can only guess."""
    q = np.random.default_rng(seed); n = 14; A = np.linspace(0, 2 * pi, n + 1); w = [1 + 0.10 * sin(5 * a + seed) + 0.05 * sin(9 * a) for a in A[:-1]]; w = np.array(w + [w[0]]); t = np.array([(1.12, 0.0), (0.96, 0.10), (0.80, 0.45), (0.70, 0.74), (0.46, 0.90), (0.20, 0.99), (0.0, 1.0)]); m = len(t); X = np.array([[[x + r * a_ * (1 + (w[i] - 1) * (1 - b * 0.8)) * sin(A[i]), y + h * b * (1 + 0.012 * sin(3 * A[i])), z + r * a_ * (1 + (w[i] - 1) * (1 - b * 0.8)) * cos(A[i])] for a_, b in t] for i in range(n + 1)]).reshape(-1, 3); I = np.array([t_ for i in range(n) for j in range(m - 1) for s in [i * m + j] for t_ in ((s, s + m, s + m + 1), (s, s + m + 1, s + 1))]); T = X[I]; f = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); bad = (f * (T.mean(1) - [x, y + h * 0.4, z])).sum(1) < 0; I = np.where(bad[:, None], I[:, ::-1], I); me = mf.Mesh(X, I, np.zeros_like(X) + [0, 1.0, 0], np.zeros((len(X), 2))); me.recompute_normals(); k.T("white", me, tint); del q
    if solid:
        k.block((x, y + h / 2, z), (r * 1.5, h, r * 1.5), "cloth sheet")
