"""Floor 8, HEAVY MEDIEVAL: what lies outside, in cut paper. sA: the kingdom at sunset (rooms 01 to 03): a lake, an army, a castle of amplifiers, HOARD ROCK's mountain
in the north. sB: the birch wood of the elves at night. sC: smoke rings behind the rose window. sD: dusk over the canyon of organ pipes. sF: the morning after."""
import math

import numpy as np

from build_floor8_art import mf
from pitkit import rgb, rod, unit
import build_floor8_art as art
import build_floor4_sky as s4
import build_floor5_sky as s5
from build_floor5_sky import dirs, painted

RED, GOLD, WINE, TEAL, LILAC = "#d83048", "#f4b83c", "#7a1c48", "#1fa8a4", "#b8a0e8"


def at(c, az, r, y=0.0):
    a = math.radians(az); return np.array([c[0] + r * math.sin(a), c[1] + y, c[2] + r * math.cos(a)])


def ring8(k, cell, c, R, y0, h, n, tint=(1, 1, 1), turn=0.0, only=None):
    s4.ring(k, cell, c, R, y0, h, n, tint, turn, only)


def ring_hole(k, cell, c, R, y0, h, n, tint, turn, az, half, y1, gap=(999, 999)):
    """A painted ring with a hole at its foot (up to y1) where the tunnel of the mine goes through."""
    u0, v0, u1, v1 = k.cells_[cell]; e_ = (u1 - u0) * 0.008; u0, u1 = u0 + e_, u1 - e_; m = 12; P, UV, I = [], [], []
    for i in range(n):
        for q in range(m):
            a0, a1 = turn + 360.0 * (i + q / m) / n, turn + 360.0 * (i + (q + 1) / m) / n; w = abs(((a0 + a1) / 2 - az + 180) % 360 - 180)
            if gap[0] < ((a0 + a1) / 2) % 360 < gap[1]:
                continue
            lo = y1 if w < half + 180.0 / n / m else y0; s, t = q / m, (q + 1) / m; U = [u0 + (u1 - u0) * v for v in ((s, t) if i % 2 == 0 else (1 - s, 1 - t))]; V = v0 + (v1 - v0) * (lo - y0) / h; b = len(P); r0, r1 = math.radians(a0), math.radians(a1)
            P += [(c[0] + R * math.sin(r0), lo, c[2] + R * math.cos(r0)), (c[0] + R * math.sin(r1), lo, c[2] + R * math.cos(r1)), (c[0] + R * math.sin(r1), y0 + h, c[2] + R * math.cos(r1)), (c[0] + R * math.sin(r0), y0 + h, c[2] + R * math.cos(r0))]; UV += [(U[0], V), (U[1], V), (U[1], v1), (U[0], v1)]; I += [(b, b + 1, b + 2), (b, b + 2, b + 3)]
    P = np.array(P, float); N = np.array(c, float) - P; N[:, 1] = 0; k.B("cut", mf.Mesh(P, np.array(I), N / np.linalg.norm(N, axis=1)[:, None], np.array(UV)), tint)


def shade(P, N, sun, lit, dark):
    """Paper color for an outdoor thing: two tones, the sun decides which."""
    s = np.asarray(sun, float) / np.linalg.norm(sun); w = np.clip((np.asarray(N) @ s) * 1.6 + 0.35, 0, 1)[:, None]; return rgb(dark) * (1 - w) + rgb(lit) * w


def paper(k, mesh, sun, lit, dark):
    """A far solid thing without a lamp: colors by its direction to the sun."""
    m = mesh.copy() if hasattr(mesh, "copy") else mesh; k.B("glow", colored(m, shade(m.P, m.N, sun, lit, dark)))


def colored(m, C):
    m.C[:, :3] = np.float32(np.clip(C, 0, 1)); return m


def stack(k, x, z, y0, y1, w, sun=None, lit="#e8a8d0", dark=None, roof=None, cell="cone", yaw=0.0, cones=True, facing=(0, 0, -1), tone=(1, 1, 1), cloth="#e8586a", side=0):
    """A tower that is a stack of amplifiers: stone cabinets a little askew, cloth and a cone on the side one sees, a roof of shingles or battlements."""
    n = max(1, int(round((y1 - y0) / (w * 0.92)))); h = (y1 - y0) / n; r = np.random.default_rng(int(abs(x * 7 + z * 3)) % 999); f = np.array(facing, float); yaw = math.degrees(math.atan2(f[0], f[2])) + yaw
    for i in range(n):
        s = (1.0, 0.93, 0.97)[i % 3] - 0.006 * i; a = yaw + r.uniform(-3, 3); art.boxy(k, (x, y0 + (i + 0.5) * h, z), (w * s, h * 0.96, w * s), ("ashlar", lit), a, ("slabs", lit))
        with k.here(x, z, a, y0 + i * h):
            k.P(mf.box(w * s * 0.9, h * 0.06, w * s * 0.9).move(0, h * 0.98, 0), "#2c1c50")
            if side and y0 + i * h > -9:                                  # lit windows on the side that looks south
                [k.card("lit:%d" % ((i + j) % 3), (side * (w * s / 2 + 0.05), h * 0.5, u * w), (side, 0, 0), w * 0.17, w * 0.21) for j, u in enumerate((-0.24, 0.2)) if (i + j) % 4 != 3]
            if cones:
                e = w * s * 0.40; q = h * 0.08; P = [(-e, q, w * s / 2 + 0.06), (e, q, w * s / 2 + 0.06), (e, h * 0.90, w * s / 2 + 0.06), (-e, h * 0.90, w * s / 2 + 0.06)]; k.skin(P, [(0, 1, 2), (0, 2, 3)], ("grille", cloth), lambda c: np.tile([0, 0, 1.0], (len(c), 1)), uv=np.array(P)[:, :2] * 0.3); k.round_card(cell, (0, h * 0.49, w * s / 2 + 0.16), (0, 0, 1), min(w * s, h) * 0.38, 18, tone)
                [k.P(mf.box(0.05 * w, h * 0.84, 0.05 * w).move(u * w * s * 0.41, h * 0.49, w * s / 2 + 0.08), GOLD) for u in (-1, 1)]; [k.P(mf.box(w * s * 0.86, 0.05 * w, 0.05 * w).move(0, v * h, w * s / 2 + 0.08), GOLD) for v in (0.07, 0.91)]
    if roof:
        art.roof(k, x, z, y1 + 0.1, w * 0.62, w * 1.5, ("scales", roof[0]), 10, None, 0.2 * w)
    else:
        art.boxy(k, (x, y1 + w * 0.08, z), (w * 1.16, w * 0.16, w * 1.16), ("ashlar", lit), yaw, ("slabs", lit)); [art.boxy(k, (x + (i - 1) * w * 0.44, y1 + w * 0.28, z + (j - 1) * w * 0.44), (w * 0.26, w * 0.24, w * 0.26), ("ashlar", lit), 0, ("slabs", lit)) for i in range(3) for j in range(3) if i != 1 or j != 1]


def flag(k, p, h, w, c, toward=(1, 0, 0.3)):
    p = np.asarray(p, float); d = unit(np.asarray(toward, float)); k.glow(rod(tuple(p), tuple(p + [0, h, 0]), 0.03 * h ** 0.5), "#3a2458", 1.0); a, b, t = p + [0, h * 0.98, 0], p + [0, h * 0.62, 0], p + d * w + [0, h * 0.74, 0]; k.glow(flat3([a, b, t]), c, 1.0)


def flat3(P):
    P = np.asarray(P, float); n = np.cross(P[1] - P[0], P[2] - P[0]); n = n / max(np.linalg.norm(n), 1e-9); I = [(0, i, i + 1) for i in range(1, len(P) - 1)]; return mf.Mesh(np.concatenate([P, P]), np.array(I + [(a + len(P), c + len(P), b + len(P)) for a, b, c in I]), np.concatenate([np.tile(n, (len(P), 1)), np.tile(-n, (len(P), 1))]), np.zeros((2 * len(P), 2)))


def tilt(z, x):
    a, b = math.radians(z), math.radians(x); return np.array([[math.cos(a), -math.sin(a), 0, 0], [math.sin(a), math.cos(a), 0, 0], [0, 0, 1, 0], [0, 0, 0, 1.0]]) @ np.array([[1, 0, 0, 0], [0, math.cos(b), -math.sin(b), 0], [0, math.sin(b), math.cos(b), 0], [0, 0, 0, 1.0]])


def disk_(k, c, r0, r1, y, cols, n=40, wob=0.05, seed=1):
    s5.plane(k, (c[0], 0, c[2]) if len(c) == 3 else c, r0, r1, y, cols, n, wob, seed)


def smoke_rings(k, p, n=6, r=3.0, up=(0.5, 1.0, 0.0), c0="#ffd0e8", c1="#b080d8", a=7.0):
    """HOARD ROCK sleeps: his smoke comes in rings."""
    p = np.asarray(p, float); u = np.asarray(up, float); u /= np.linalg.norm(u)
    for i in range(n):
        t = i / max(n - 1, 1); q = p + u * a * i * (1 + 0.12 * i); m = mf.torus(r * (0.55 + 1.1 * t), r * (0.22 - 0.10 * t), 26, 7).transform(tilt(12 * math.sin(i * 2.0), 10 * math.cos(i))).move(*q); w = np.clip(m.N[:, 1] * 0.5 + 0.5, 0, 1)[:, None]; k.B("glow", colored(m, rgb(c1) * (1 - w) + rgb(c0) * w))


# =============================================================================================== sA: sunset
def sA(k, m):
    c = (4.0, 0.0, 62.0); sun = dirs(278, 17)[0] if np.ndim(dirs(278, 17)) == 2 else dirs(278, 17)
    s5.dome(k, c, 134, ((-90, "#2a5a78"), (-6, "#f0a070"), (2, "#ffb45c"), (6, "#ff8a5a"), (11, "#f4607c"), (18, "#d8488e"), (27, "#a83a98"), (38, "#6c3498"), (52, "#40308a"), (90, None)), sun=278, gold="#ffe48a", away="#6a50c0", n=54)
    s4.facing(k, "sun", c, 278, 9.5, 126, 31, 31); s4.facing(k, "flock", c, 300, 17, 116, 24, 12); s4.facing(k, "flock", c, 24, 24, 116, 17, 8, (1.0, 0.8, 0.9))
    ring8(k, "bank8", c, 129, -6, 20, 6, (1.0, 0.92, 0.92), 12); ring8(k, "mounts", c, 122, -19, 35, 5, (1.05, 0.86, 0.92), 20, (30, 330)); s4.facing(k, "rockhome", c, 8, 8.5, 118, 62, 47, (1.0, 0.92, 1.0))
    smoke_rings(k, at(c, 8, 114, 43), 5, 5.0, (0.5, 0.8, 0), "#ffd0d8", "#c060a0", 6.0); ring8(k, "mounts", c, 108, -27, 24, 6, (0.80, 0.52, 0.80), 50, (40, 325))
    # the lake below the bridge, and the meadow of the siege
    lake(k, (4.0, 40.0), 118, -19.0, sun)
    camp(k, c, sun); keep(k, sun); islands(k, sun)


def lake(k, c, R, y, sun):
    """Water in torn bands; a road of light runs to the sun."""
    az = np.linspace(0, 360, 49)[:-1]; rr = (0.0, 14, 30, 52, 80, R); cols = ("#1d5a78", "#256a86", "#3a7a98", "#8a6aa8", "#e8887a")
    for i in range(5):
        w = 1 + 0.05 * np.sin(np.radians(az * 5 + 70 * i)) * (0 < i); w2 = 1 + 0.05 * np.sin(np.radians(az * 5 + 70 * (i + 1))) * (i < 4); A = np.stack([c[0] + rr[i] * w * np.sin(np.radians(az)), np.full(48, y), c[1] + rr[i] * w * np.cos(np.radians(az))], 1); B = np.stack([c[0] + rr[i + 1] * w2 * np.sin(np.radians(az)), np.full(48, y), c[1] + rr[i + 1] * w2 * np.cos(np.radians(az))], 1); j = (np.arange(48) + 1) % 48; P = np.stack([A, A[j], B[j], B], 1).reshape(-1, 3); I = (np.arange(48)[:, None, None] * 4 + np.array([[0, 1, 2], [0, 2, 3]])).reshape(-1, 3); k.B("glow", painted(P, I, np.tile(rgb(cols[i]), (len(P), 1))))
    r = np.random.default_rng(8)
    for i in range(46):
        d = r.uniform(16, 118); a = 278 + r.normal(0, 4.0 + 90.0 / d); q = at((c[0], 0, c[1]), a, d, y + 0.06); L = r.uniform(0.8, 3.4) * (0.5 + d / 60); t = np.array([math.cos(math.radians(278)), 0, -math.sin(math.radians(278))]); e = np.array([t[2], 0, -t[0]]) * 0.10 * (1 + d / 30); k.glow(flat3([q - t * L, q - e, q + t * L, q + e]), ("#ffe08a", "#ffb86a", "#ff9a8a")[i % 3], 1.0)


def camp(k, c, sun):
    """West of the wall: the besiegers. A meadow, tents in rows, fires, a cat's banner."""
    y = -13.08; P = np.array([(-17.2, y, 60), (-17.2, y, 125), (-60, y - 0.5, 146), (-118, y - 1, 130), (-124, y - 1, 60), (-70, y - 1, 44), (-30, y - 0.5, 49)], float); q = P.mean(0); n = len(P); k.B("glow", painted(np.concatenate([[q], P]), [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)], np.array([rgb("#d8785a")] + [rgb(v) for v in ("#c8705a", "#a85a70", "#c0607a", "#f0986a", "#f8a868", "#d8785a", "#b8606a")])))
    ring8(k, "camp", (12.0, 0.0, 93.0), 104, y - 3, 13, 5, (1.05, 0.9, 0.9), 247, (238, 312)); r = np.random.default_rng(12); cols = ((RED, "#8a1c48"), ("#ffe0b0", "#c07a8a"), (GOLD, "#b0603a"), ("#e86a8a", "#8a2c68"), (TEAL, "#1a5a78"))
    for i in range(20):
        x, z = -26 - 60 * r.random() ** 0.8, 58 + 72 * ((i * 0.618) % 1); s = r.uniform(1.6, 3.0); a, b = cols[i % 5]; m = mf.cylinder(s, s * 1.5, 8, False, 0.05).move(x, y + s * 0.75 - 0.2, z); C = np.where((np.floor(np.arctan2(m.P[:, 0] - x, m.P[:, 2] - z) / 0.785 + 8.01) % 2 == 0)[:, None], rgb(a), rgb(b)); k.B("glow", colored(m, C * (0.72 + 0.28 * np.clip(-m.N[:, :1] * 1.4, 0, 1)))); flag(k, (x, y + s * 1.4, z), s * 0.9, s * 0.8, a)
    for x, z in ((-29, 70), (-34, 90), (-28, 108), (-46, 80), (-44, 118)):   # camp fires
        k.glow(mf.cylinder(0.5, 1.8, 6, False, 0.02).move(x, y + 0.9, z), "#ff8a3a", 1.0); k.glow(mf.cylinder(0.26, 1.2, 5, False, 0.02).move(x, y + 0.65, z), "#ffe07a", 1.0); k.halo((x, y + 1.2, z), 3.0, "#ff9a4a", 0.35, (1, 0.2, 0))


def keep(k, sun):
    """The castle: east of the wall and behind the gate of room 03. Too tall for its rock."""
    L = "#e0a8dc"; roof, r2 = (RED, "#8a1c5a"), (TEAL, "#1c5a80")
    for x, z, y1, w, rf, f, cl in ((30, 70, 19, 8, roof, (-1, 0, 0.1), "#e8586a"), (32, 85, 12, 7, None, (-1, 0, 0), "#f0b040"), (34, 98, 28, 10, r2, (-1, 0, -0.1), "#9a6ae0"), (30, 114, 15, 8, None, (-1, 0, -0.2), "#e8586a"), (47, 79, 37, 12, roof, (-1, 0, 0.1), "#f0b040"), (51, 107, 45, 13, None, (-1, 0, -0.2), "#28a8a4"), (66, 92, 56, 15, roof, (-1, 0, 0), "#e8586a")):
        stack(k, x, z, -19.6, y1, w, sun, L, None, rf, facing=f, cloth=cl, side=-1 if z in (70, 79, 92) else 0); flag(k, (x, y1 + (w * 1.5 if rf else w * 0.3), z), w * 0.55, w * 0.6, RED if rf is roof else GOLD, (0.4, 0, 1))
    for (x0, z0, x1, z1), h in (((29, 60, 29, 67), 6), ((30, 74, 32, 82), 6), ((32, 88, 33, 94), 7), ((33, 103, 31, 110), 7), ((30, 118, 28, 130), 6)):       # curtain walls between the towers
        a, b = np.array([x0, z0], float), np.array([x1, z1], float); q, d = (a + b) / 2, b - a; art.boxy(k, (q[0], h / 2 - 8, q[1]), (2.4, h + 16, np.linalg.norm(d)), ("ashlar", "#a878c8"), math.degrees(math.atan2(d[0], d[1])), ("slabs", "#d8a0c0")); art.merlons(k, a, b, h, int(np.linalg.norm(d) / 1.8), ("ashlar", "#b888d0"), 0.95, 1.0, 1.0)
    for x, z, y1, w, rf, cl in ((-9.5, 58, 19, 7, r2, "#f0b040"), (22, 58, 25, 8, roof, "#e8586a")):                 # two towers beside the gate house, behind the gate of room 01
        stack(k, x, z, -19.6, y1, w, sun, L, None, rf, facing=(0, 0, -1), cloth=cl); stack(k, x, z, y1 - w * 1.9, y1, w * 1.01, sun, L, None, None, facing=(0, 0, 1), cloth=cl) if False else flag(k, (x, y1 + w * 1.5, z), 4.0, 4.0, GOLD, (1, 0, 0.2))
    x0, x1, z0, z1, y0, y1 = 0.4, 9.6, 44.95, 62.05, -16.0, 14.0; V = lambda *q: np.array(q, float)                                                                                # noqa: E731
    for P, n in (*[(V((x, a, z0), (x, a, z1), (x, b, z1), (x, b, z0)), (s, 0, 0)) for x, s in ((x0, -1), (x1, 1)) for a, b in ((y0, -1.8), (4.4, y1))], (V((x0, 4.4, z0), (x1, 4.4, z0), (x1, y1, z0), (x0, y1, z0)), (0, 0, -1)), (V((x0, 4.4, z1), (x1, 4.4, z1), (x1, y1, z1), (x0, y1, z1)), (0, 0, 1)), (V((x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)), (0, 1, 0))):
        k.skin(P, [(0, 1, 2), (0, 2, 3)], ("ashlar", "#c890c8"), lambda c, n=n: np.tile(np.array(n, float), (len(c), 1)))                                                         # the outside of the gate house: seen from outside only


def islands(k, sun):
    """Rocks in the lake with one small, much too tall tower each."""
    for x, z, s, h in ((-46, 14, 6, 17), (-30, -26, 4, 9), (48, 6, 7, 22), (66, 40, 5, 12)):
        m = mf.rock(s * 2, int(s * 3), 1, 0.5, 0.3).move(x, -19.5, z); k.B("glow", colored(m, shade(m.P, m.N, sun, "#d880b8", "#4a3488"))); f = np.array([4 - x, 0, 24 - z], float); f /= np.linalg.norm(f); stack(k, x, z, -18 + s * 0.35, -18 + s * 0.35 + h, s * 0.62, sun, "#e8a8d0", None, (RED, "#8a1c5a"), facing=tuple(f), cloth=("#f0b040", "#9a6ae0")[int(s) % 2]); flag(k, (x, -18 + s * 0.35 + h + s * 0.8, z), s * 0.4, s * 0.4, GOLD)


# =============================================================================================== sB: the wood at night
def sB(k, m):
    c = (12.0, 0.0, 141.0)
    s5.dome(k, c, 120, ((-90, "#0a2c38"), (-8, "#1a6a78"), (6, "#1c6684"), (16, "#1c5082"), (28, "#1e3c78"), (42, "#1c2c66"), (60, "#161f50"), (90, None)), n=40); s4.stars(k, c, 112, 90, 24, 5)
    s4.facing(k, "moon", c, 215, 44, 108, 24, 24); k.halo(tuple(at(c, 215, 100 * math.cos(math.radians(44)), 100 * math.sin(math.radians(44)))), 24, "#c8f0ff", 0.30, tuple(-dirs(215, 44).reshape(-1)))
    ring_hole(k, "wood", c, 58, -14, 50, 3, (0.62, 0.86, 0.96), 40, 0, 6, -6.0, (156, 214)); ground(k, c, 33, 62, -12.6, -13.0, "#123e48", (150, 214))


def wood(k, y):
    """The painted wood right behind the trees belongs to room 04 itself: so it is there too when one looks in from the castle. South stands the wall."""
    c = (12.0, 0.0, 141.0); ring_hole(k, "wood", (c[0], 0, c[2]), 34, -13 - y, 33, 3, (0.95, 1.0, 1.0), 95, 0, 9, -6.0 - y, (121, 239)); ground(k, c, 17.2, 34.4, -12.2 - y, -12.6 - y, "#1c5a58", (134, 226))


def ground(k, c, r0, r1, y0, y1, col, gap=(999, 999)):
    a = np.linspace(0, 360, 25)[:-1]; a = a[~((a > gap[0] - 8) & (a + 15 < gap[1] + 8))]; e = a + 15
    if True:
        at_ = lambda r, y, v: np.stack([c[0] + r * np.sin(np.radians(v)), np.full(len(v), y), c[2] + r * np.cos(np.radians(v))], 1); P = np.stack([at_(r0, y0, a), at_(r0, y0, e), at_(r1, y1, e), at_(r1, y1, a)], 1).reshape(-1, 3); I = (np.arange(len(a))[:, None, None] * 4 + np.array([[0, 1, 2], [0, 2, 3]])).reshape(-1, 3); k.B("glow", painted(P, I, np.tile(rgb(col), (len(P), 1))))                 # noqa: E731


# =============================================================================================== sC: behind the rose window
def sC(k, m):
    c = (12.0, 0.0, 332.0)                                                  # north of the window only: a larger one cut through the mine
    s5.dome(k, c, 56, ((-90, "#3a2a70"), (-4, "#ff9a6a"), (8, "#e0508a"), (20, "#8a3a9a"), (40, "#3a2a7a"), (90, None)), n=32)


# =============================================================================================== sD: dusk over the canyon
def sD(k, m):
    c = (12.0, 0.0, 318.0)
    s5.dome(k, c, 150, ((-90, "#3a1c68"), (-20, "#5a2c88"), (-7, "#a03c98"), (0, "#ff7a9a"), (4, "#ffa07a"), (8, "#f0609a"), (15, "#b844a4"), (25, "#7a3aa8"), (37, "#4a3098"), (54, "#2c2470"), (90, None)), sun=262, gold="#ffd08a", away="#5a48b8", n=54); s4.stars(k, c, 142, 130, 30, 7)
    s4.facing(k, "flock", c, 250, 14, 130, 30, 15, (0.8, 0.6, 1.0)); s4.facing(k, "moon", c, 78, 26, 138, 20, 20, (1.0, 0.92, 1.0)); ring8(k, "bank8", c, 140, -34, 24, 6, (0.86, 0.62, 0.90), 5); ring8(k, "mounts", c, 132, -30, 40, 5, (0.80, 0.62, 1.0), 0); ring8(k, "bank8", c, 112, -46, 22, 5, (0.70, 0.46, 0.86), 30); cloudsea(k, c); hover(k)


def sE(k, m):
    """The dusk of 08 once more for the hole in the mountain (09). What would stand in the hall of 10 north of it is drawn nearer along the line of sight, so it looks the same from inside."""
    put = k.B; E, z0, d = np.array([22.4, -3.8, 351.0]), 369.0, 5.6

    def cut(mat, mesh, *a, **kw):
        if mesh is not None and mesh.nt:
            P = mesh.P = mesh.P.copy(); w = P[:, 2] > z0; z = P[w, 2]; n = z0 + d * (1 - np.exp((z0 - z) / 40.0)); P[w] = E + (P[w] - E) * ((n - E[2]) / (z - E[2]))[:, None]; T_ = P[mesh.I]; mesh.I = mesh.I[~((T_[:, :, 0].max(1) < 22.45) & (T_[:, :, 2].max(1) > z0))]; f = w & (P[:, 0] < 22.45); P[f, 0] = 22.45      # west of the hole's own wall nobody looks
            if not len(mesh.I):
                return
        put(mat, mesh, *a, **kw)
    k.B = cut
    try:
        sD(k, m)
    finally:
        del k.B


class north_of:
    """with north_of(k, z): nothing that is built reaches south of z."""
    def __init__(self, k, z):
        self.k, self.z = k, z

    def __enter__(self):
        put, skin, hollow, z = self.k.B, self.k.skin, self.k.hollow, self.z

        def cut(mat, mesh, *a, **kw):
            if mesh is not None and mesh.nt:
                P = mesh.P = mesh.P.copy(); mesh.I = mesh.I[P[mesh.I][:, :, 2].max(1) > z + 0.01]; P[:, 2] = np.maximum(P[:, 2], z)
                if not len(mesh.I):
                    return
            return put(mat, mesh, *a, **kw)

        def cut_skin(P, I, look, toward, uv=None, *a, **kw):
            P = np.array(P, float); I = np.asarray(I).reshape(-1, 3); I = I[P[I][:, :, 2].max(1) > z + 0.01]; P[:, 2] = np.maximum(P[:, 2], z)
            return skin(P, I, look, toward, uv, *a, **kw) if len(I) else None
        self.k.B, self.k.skin = cut, cut_skin; self.k.hollow = lambda lo, hi: hollow((lo[0], lo[1], max(lo[2], z)), hi)

    def __exit__(self, *e):
        del self.k.B, self.k.skin, self.k.hollow


def hover(k):
    """What the hole in the mountain (09) looks out on: a castle of cabinets that floats, held up by its own sound."""
    x, z, y, sun = 66.0, 363.0, 15.0, s5.unit(np.array([-0.85, 0.35, -0.1])) if hasattr(s5, "unit") else np.array([-0.92, 0.36, -0.12]); f = (-1.0, 0.0, 0.0)
    m = mf.rock(13.0, 30, 1, 0.5, 0.3); P = m.P; low = P[:, 1] < P[:, 1].mean(); P[low, 1] = P[:, 1].mean() - (P[:, 1].mean() - P[low, 1]) * 1.7; m = m.move(x, y - 5.0 - float(P[:, 1].mean()), z); k.B("glow", colored(m, shade(m.P, m.N, sun, "#ff9ac0", "#5a3aa8")))
    stack(k, x + 1.0, z, y - 5.0, y + 11.0, 5.2, sun, "#ffb0d0", None, (RED, "#8a1c5a"), facing=f, cloth="#f0b040"); stack(k, x - 1.0, z - 5.2, y - 5.0, y + 5.0, 3.6, sun, "#ffb0d0", None, (TEAL, "#1c5a78"), facing=f, cloth="#e8586a"); stack(k, x - 0.6, z + 5.0, y - 5.0, y + 3.4, 3.4, sun, "#ffb0d0", None, (TEAL, "#1c5a78"), facing=f, cloth="#9a6ae0")
    for i, r in enumerate((5.0, 6.6, 8.4)):                                  # rings of sound below it
        t = np.linspace(0, 2 * math.pi, 33); q = np.stack([x + r * np.cos(t), np.full(33, y - 13.5 - 2.0 * i), z + r * np.sin(t)], 1); k.P(mf.tube([tuple(v) for v in q], 0.16, 5), "#fff0c0") if False else k.glow(mf.tube([tuple(v) for v in q], 0.16, 5), "#ffe0a0", 1.0)


def cloudsea(k, c):
    """Far below the flight: a floor of clouds in rings, lit from the west."""
    for R_, y, tint, n in ((86, -44, (0.62, 0.40, 0.82), 5), (60, -48, (0.54, 0.34, 0.76), 4), (36, -52, (0.46, 0.28, 0.70), 3)):
        ring8(k, "bank8", c, R_, y - 8, 16, n, tint, R_)
    s5.plane(k, (c[0], c[2]), 0.5, 116, -50.0, ("#5a2c8a", "#6a349a", "#8a44a8", "#a854b0"), 40, 0.08, 4)


# =============================================================================================== sF: the morning after
def sF(k, m):
    c = (12.0, -4.0, 500.0)
    s5.dome(k, c, 150, ((-90, "#7a5ab0"), (-8, "#ffc0a0"), (4, "#ffd9a0"), (10, "#ffc0b0"), (18, "#ffb0c8"), (30, "#d8a8e0"), (44, "#a0b0f0"), (62, "#80b0f4"), (90, None)), sun=28, gold="#fff4c0", away="#a090e0", n=48)
    s4.facing(k, "sun", c, 28, 21, 138, 46, 46); k.halo(tuple(at(c, 28, 125 * math.cos(math.radians(21)), 125 * math.sin(math.radians(21)))), 52, "#fff0b0", 0.45, tuple(-dirs(28, 21).reshape(-1))); s4.facing(k, "flock", c, 4, 30, 130, 30, 15, (1.2, 0.9, 1.0)); s4.facing(k, "flock", c, 52, 36, 130, 22, 11, (1.2, 0.9, 1.0))
    ring8(k, "bank8", c, 142, -2, 30, 6, (1.05, 1.0, 1.0), 0); ring8(k, "mounts", c, 130, -8, 36, 5, (1.10, 0.95, 1.0), 10); ring8(k, "bank8", c, 112, -14, 22, 5, (1.05, 0.98, 1.05), 36)
