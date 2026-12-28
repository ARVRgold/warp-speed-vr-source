"""build_floor10_toys - what the mice made of small things: matches as street lamps, tapes and batteries as cover, plugs, picks, popcorn; and two pens
that draw the furniture of build_floor10_home as giants stand there: Giant (with the light of its room) and Moving (for ground that slides by)."""
import math

import numpy as np

import build_floor10_home as hm
import build_floor9_parts as pt
from build_floor9_parts import fan
from pitkit import frame, mf, octa, rgb, rod, unit

UP3 = np.array([0, 1.0, 0])
STEEL, INK, PAPER = "#d8e0ff", "#2a1f4a", "#fff0dc"


# =============================================================================================== pens for giants
class Giant(hm.Pen):
    """build_floor10_home in the current frame of the kit, s times as big, lit like the room."""
    def __init__(self, k, s=56.0, fine=1.0):
        super().__init__(); self.k, self.s, self.fine = k, float(s), fine

    def _big(self, m):
        m = m.copy(); m.P = np.float32(np.asarray(m.P) * self.s); m.tags = None; return m

    def ink(self, m, color, style):
        m = self._big(self.k.frames.skinned(m, style)); m.C[:, :3] = np.float32(rgb(color) * 1.16); self.k.bins.setdefault(("trim", None, self.k.group), []).append(self.k._in(m))

    def shine(self, m, color, e):
        self.k.B("glow", self._big(m)) if color is None else self.k.glow(self._big(m), color, e) if e >= 0.5 else self.ink(m, color, "plain")

    def card(self, cell, c, n, w, h, up, spin, tint):
        s = self.s; self.k.quad(self.k.sheet_of[cell], np.asarray(c, float) * s, n, w * s, h * s, up, self.k.cells_[cell], np.ones(3) * tint * 0.92, spin)

    def B(self, mat, m, color, uv=1.0):
        m = self._big(m.transform(self.M)); m.UV = np.float32(m.P[:, [0, 2]] * uv); self.k.B(mat, m, rgb(color))


class Moving(Giant):
    """The same with its light painted on: for parts that slide past, whose light must not stand still."""
    LIGHT, DIM, WARM = unit(np.array([0.35, 0.80, 0.30])), np.array([0.34, 0.25, 0.50]), np.array([0.86, 0.66, 0.42])

    def paint(self, m, color, shine=0.0):
        P, N = np.asarray(m.P, float), np.asarray(m.N, float); N = N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9); a = np.clip(N @ self.LIGHT * 0.7 + 0.3, 0, 1)[:, None]; E = self.DIM + a * self.WARM; E = E * (1.0 - 0.45 * np.exp(-np.maximum(P[:, 1:2], 0) / 1.6) * (1 - np.clip(N[:, 1:2], 0, 1)))
        m.C[:, :3] = np.float32(np.clip((np.asarray(rgb(color)) if color is not None else 1.0) * (E * (1 - shine) + shine), 0, 1.4)); return m

    def ink(self, m, color, style):
        self.k.B("fskin", self.paint(self._big(self.k.frames.skinned(m, style)), np.minimum(rgb(color) * 1.12, 1.0)))

    def shine(self, m, color, e):
        self.k.B("glow", self._big(m)) if color is None else self.k.glow(self._big(m), color, e) if e >= 0.5 else self.ink(m, color, "plain")

    def B(self, mat, m, color, uv=1.0):
        m = self._big(m.transform(self.M)); m.UV = np.float32(m.P[:, [0, 2]] * uv); self.k.B(mat, self.paint(m, color))


def toon(k, mesh, color, light=(0.35, 0.85, 0.30), dark="#6a4a9a", deep=0.55):
    """Smooth and round, two soft tones, no ink on it: for what should look like rubber or fur."""
    m = mesh.copy(); N = np.asarray(m.N, float); N = N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9); L = unit(np.asarray(light, float)); a = np.clip(N @ L * 0.65 + 0.45, 0, 1)[:, None]; c = rgb(color); m.C[:, :3] = np.float32(np.clip(c * (deep + (1.08 - deep) * a) + rgb(dark) * 0.16 * (1 - a), 0, 1.15)); m.tags = None; k.B("far", m)


# =============================================================================================== long things
def _along(p0, p1):
    a, b = np.asarray(p0, float), np.asarray(p1, float); L = float(np.linalg.norm(b - a)); d = (b - a) / L; M = frame(a, d, (0, 1, 0) if abs(d[1]) < 0.9 else (1, 0, 0)); return L, d, lambda m: m.rotate(x=90).transform(M)


def _solid(k, p0, p1, w, name):
    a, b = np.asarray(p0, float), np.asarray(p1, float); L = float(np.linalg.norm(b - a)); old = k.M; M = frame((a + b) / 2, (b - a) / L, (0, 1, 0)); k.M = M if old is None else old @ M; k.block((0, 0, 0), (w, w, L), name); k.M = old


def stick(k, p0, p1, r=0.40, color="#ffd49a", tip="#fff0d0", solid=True, n=9):
    """A drumstick, its tip at p1."""
    L, _, Z = _along(p0, p1); k.P(Z(mf.lathe([(0, 0), (r * 0.9, 0.03), (r, 0.3), (r, L * 0.70), (r * 0.48, L - 1.7 * r)], n)), color); k.P(Z(mf.lathe([(r * 0.40, L - 1.8 * r), (r * 0.80, L - 1.0 * r), (r * 0.62, L - 0.25 * r), (0, L)], n)), tip); [k.P(Z(mf.lathe([(r * 1.02, q), (r * 1.02, q + 0.22)], n)), "#ff5a6a") for q in (L * 0.12, L * 0.12 + 0.5)]; solid and _solid(k, p0, p1, 1.7 * r, "wood stick")


def jack(k, x, z, yaw=0.0, y=None, s=1.35, color="#ff4a6a", pitch=0.0, solid=True, cable=None):
    """The plug of a guitar cable. It points to +z of its yaw; cable: points it goes on to, in the outer frame."""
    r = 0.42 * s; y = r if y is None else y
    with k.here(x, z, yaw, y, pitch):
        Z = lambda m: m.rotate(x=90)                                                                                                                    # noqa: E731
        k.P(Z(mf.lathe([(0.0, -1.3 * s), (0.22 * s, -1.28 * s), (0.30 * s, -0.4 * s), (0.42 * s, -0.3 * s), (0.42 * s, 1.5 * s), (0.36 * s, 1.62 * s), (0, 1.62 * s)], 12)), color); [k.P(Z(mf.torus(0.425 * s, 0.035 * s, 12, 4).move(0, q * s, 0)), INK) for q in (0.1, 0.4, 0.7)]
        k.T("steel", Z(mf.lathe([(0.34 * s, 1.60 * s), (0.34 * s, 1.95 * s), (0.18 * s, 1.97 * s), (0.18 * s, 3.55 * s)], 10)), STEEL); k.P(Z(mf.lathe([(0.185 * s, 3.55 * s), (0.185 * s, 3.68 * s)], 10)), INK); k.T("steel", Z(mf.lathe([(0.18 * s, 3.68 * s), (0.12 * s, 3.80 * s), (0.19 * s, 4.02 * s), (0.0, 4.30 * s)], 10)), STEEL)
        solid and (k.block((0, 0, 0.1 * s), (0.78 * s, 0.80 * s, 3.0 * s), "rubber plug"), k.block((0, 0, 2.9 * s), (0.36 * s, 0.36 * s, 2.7 * s), "metal plug"))
    if cable:
        a = math.radians(yaw); c = math.cos(math.radians(pitch)); b = np.array([x - 1.2 * s * math.sin(a) * c, y + 1.2 * s * math.sin(math.radians(pitch)), z - 1.2 * s * math.cos(a) * c]); W = mf.catmull_rom(np.concatenate([[b, b + (b - np.array([x, y, z])) * 0.6], np.asarray(cable, float)]), 5); k.P(mf.tube(W, 0.24 * s, 7), color)


def match(k, x, z, y=0.0, h=3.0, color="#ffb84a", lit=True, power=14.0, reach=10.0, solid=True, foot="#ff5fae"):
    """A match in a lump of gum: the street lamp of the mice."""
    k.P(mf.lathe([(0.42, 0), (0.36, 0.20), (0.14, 0.34), (0, 0.35)], 8).move(x, y, z), foot); k.P(mf.box(0.17, h, 0.17).rotate(y=20).move(x, y, z), "#ffd8a0"); H = mf.lathe([(0.11, h - 0.05), (0.24, h + 0.12), (0.20, h + 0.40), (0, h + 0.56)], 8).move(x, y, z); solid and k.block((x, y + 1.0, z), (0.4, 2.0, 0.4), "wood match")
    if lit:
        k.glow(H, color, 1.25); k.halo((x, y + h + 0.25, z), 1.5, color, 0.42); power and k.lamp((x, y + h + 0.1, z), color, power, reach); pt.pool(k, x, z, 2.6, color, 0.30, y + 0.035)
    else:
        k.P(H, "#e8443a")


def popcorn(k, x, z, y=0.0, r=0.62, seed=0, solid=True):
    g = np.random.default_rng(seed + 5)
    for i in range(4):
        a = i * 1.7 + seed; q = r * (0.62 if i else 0.72); p = (x + (0.55 * r * math.sin(a) if i else 0), y + q * 0.86 + (0 if i else 0.35 * r), z + (0.55 * r * math.cos(a) if i else 0)); k.P(mf.sphere(q, 7, 5).move(*p), ("#fff4d8", "#ffe8a8", "#fff8e8", "#ffd890")[int(g.integers(0, 4))])
    solid and k.block((x, y + r * 0.6, z), (r * 1.7, r * 1.2, r * 1.7), "cloth popcorn")


# =============================================================================================== cover
def cassette(k, x, z, yaw=0.0, y=0.0, tint="#ffb42a", label=PAPER, up=False, solid=True, lean=0.0):
    """A tape: 5.6 x 3.6 x .9 m, lying or standing."""
    with k.here(x, z, yaw, y, -90 + lean if up else 0):
        o = 1.8 if up else 0.0; M = lambda m: m.move(0, 0, -o)                                                                                          # noqa: E731
        k.P(M(mf.box(5.6, 0.86, 3.6)), tint); k.P(M(mf.box(3.9, 0.14, 0.9).move(0, 0.80, 1.36)), tint); k.glow(M(fan([(-2.4, 0.875, -1.45), (2.4, 0.875, -1.45), (2.4, 0.875, 0.75), (-2.4, 0.875, 0.75)], UP3)), label, 0.88)
        k.glow(M(fan([(-1.6, 0.89, -0.55), (1.6, 0.89, -0.55), (1.6, 0.89, 0.35), (-1.6, 0.89, 0.35)], UP3)), "#3a2458", 0.9); k.glow(M(fan([(-2.4, 0.89, -1.20), (2.4, 0.89, -1.20), (2.4, 0.89, -0.92), (-2.4, 0.89, -0.92)], UP3)), tint, 0.95)
        for s in (-1, 1):
            k.glow(M(fan([(s * 1.0 + 0.40 * math.sin(t), 0.90, -0.10 + 0.40 * math.cos(t)) for t in np.arange(12) * math.pi / 6], UP3)), "#fff4e8", 0.95); k.glow(M(fan([(s * 1.0 + (0.26 if i % 2 else 0.15) * math.sin(t), 0.91, -0.10 + (0.26 if i % 2 else 0.15) * math.cos(t)) for i, t in enumerate(np.arange(12) * math.pi / 6)], UP3)), "#3a2458", 0.95); [k.T("steel", mf.cylinder(0.12, 0.04, 6).move(s * 2.6, 0.86, q - o), STEEL) for q in (-1.6, 1.6)]
    if solid:
        with k.here(x, z, yaw, y):
            k.block((0, 1.8 if up else 0.43, 0.45 if up else 0), (5.6, 3.6 if up else 0.86, 0.9 if up else 3.6), "plastic tape")


def battery(k, x, z, yaw=0.0, y=0.0, color="#3ab07a", r=0.52, L=3.2, up=False, solid=True):
    """A battery: lies as cover, stands as a pillar."""
    with k.here(x, z, yaw, y):
        Z = (lambda m: m) if up else (lambda m: m.move(0, -L / 2, 0).rotate(x=90).move(0, r, 0)); k.P(Z(mf.cylinder(r, L * 0.68, 14)), INK); k.P(Z(mf.cylinder(r * 1.005, L * 0.30, 14).move(0, L * 0.68, 0)), color); k.T("steel", Z(mf.cylinder(r * 0.34, 0.14, 8).move(0, L * 0.98, 0)), STEEL); k.P(Z(mf.lathe([(r * 1.012, L * 0.62), (r * 1.012, L * 0.67)], 14)), PAPER)
        for w, h in ((0.44, 0.12), (0.12, 0.44)):                            # its plus sign
            c = (0, L * 0.83, r + 0.012) if up else (0, 2 * r + 0.012, L * 0.33); k.glow(mf.box(w, h, 0.01).move(c[0], c[1] - h / 2, c[2]) if up else mf.box(w, 0.01, h).move(*c), "#fff4e0", 1.0)
        solid and k.block((0, L / 2, 0) if up else (0, r, 0), (1.7 * r, L, 1.7 * r) if up else (1.8 * r, 1.9 * r, L), "metal battery")


def die(k, x, z, yaw=0.0, y=0.0, s=1.05, color="#fff0dc", dot="#ff4a5a", n=(5, 3, 2), solid=True):
    D = {1: ((0, 0),), 2: ((-1, 1), (1, -1)), 3: ((-1, 1), (0, 0), (1, -1)), 4: ((-1, 1), (1, 1), (-1, -1), (1, -1)), 5: ((-1, 1), (1, 1), (0, 0), (-1, -1), (1, -1)), 6: ((-1, 1), (1, 1), (-1, 0), (1, 0), (-1, -1), (1, -1))}
    with k.here(x, z, yaw, y):
        k.P(mf.box(s, s, s), color); h = s / 2 + 0.008
        for q, nn, uu, vv in ((n[0], (0, 1, 0), (1, 0, 0), (0, 0, 1)), (n[1], (0, 0, -1), (1, 0, 0), (0, 1, 0)), (n[2], (1, 0, 0), (0, 0, 1), (0, 1, 0)), (n[1], (-1, 0, 0), (0, 0, 1), (0, 1, 0)), (n[2], (0, 0, 1), (1, 0, 0), (0, 1, 0))):
            nn, uu, vv = (np.array(v, float) for v in (nn, uu, vv)); c = np.array([0, s / 2, 0]) + nn * h; [k.glow(fan([c + uu * (a * 0.27 * s + 0.095 * s * math.sin(t)) + vv * (b * 0.27 * s + 0.095 * s * math.cos(t)) for t in np.arange(6) * math.pi / 3], nn), dot, 0.92) for a, b in D[q]]
        solid and k.block((0, s / 2, 0), (s, s, s), "plastic die")


def spool(k, x, z, y=0.0, r=0.72, h=1.15, color="#ff5fae", solid=True):
    """Thread on a reel: chest high."""
    k.P(mf.lathe([(r, 0), (r, 0.14), (r * 0.74, 0.20), (r * 0.80, h * 0.5), (r * 0.74, h - 0.20), (r, h - 0.14), (r, h), (r * 0.25, h + 0.01), (r * 0.25, h - 0.1), (0, h - 0.1)], 14).move(x, y, z), "#ffd49a"); k.P(mf.lathe([(r * 0.80, 0.17), (r * 0.90, h * 0.5), (r * 0.80, h - 0.17)], 14).move(x, y, z), color); [k.P(mf.torus(r * 0.90, 0.028, 14, 3).move(x, y + h * q, z), INK) for q in (0.34, 0.5, 0.66)]; solid and k.block((x, y + h / 2, z), (1.75 * r, h, 1.75 * r), "wood spool")


def cap(k, x, z, y=0.0, r=0.78, color="#ff4a5a", h=0.24, solid=False, yaw=0.0):
    """A bottle cap, wavy edge down."""
    n = 11; E = [((r if i % 2 else r * 0.88) * math.sin(math.pi * i / n), (r if i % 2 else r * 0.88) * math.cos(math.pi * i / n)) for i in range(2 * n)]; k.P(mf.prism(E[::-1], h).move(x, y, z), color); k.P(mf.lathe([(r * 0.80, 0), (r * 0.72, 0.05), (0, 0.055)], 14).move(x, y + h, z), PAPER); solid and k.block((x, y + h / 2, z), (1.6 * r, h, 1.6 * r), "metal cap")


def yarn(k, x, z, y=0.0, r=1.4, color="#ff5fae", solid=True, tail=None):
    k.P(mf.sphere(r, 12, 8).move(x, y + r, z), color); [k.P(mf.torus(r * 1.005, r * 0.045, 16, 3).rotate(x=a, y=b).move(x, y + r, z), tuple(rgb(color) * 0.72)) for a, b in ((70, 0), (62, 60), (75, 120), (20, 30), (12, 80))]; solid and k.block((x, y + r * 0.9, z), (1.5 * r, 1.8 * r, 1.5 * r), "cloth yarn"); tail and k.P(mf.tube(mf.catmull_rom(np.asarray(tail, float), 5), r * 0.075, 5), color)


def marble(k, x, z, y=0.0, r=0.55, color="#5ac8ff", power=8.0, reach=8.0, solid=True):
    """A glass marble with a light in it."""
    k.glow(mf.sphere(r, 12, 8).move(x, y + r, z), color, 0.95); k.glow(mf.sphere(r * 0.3, 6, 4).move(x - r * 0.4, y + r * 1.55, z - r * 0.55), "#ffffff", 1.2); k.halo((x, y + r, z), r * 3.2, color, 0.34); power and k.lamp((x, y + r * 2.3, z), color, power, reach); solid and k.block((x, y + r, z), (1.5 * r, 2 * r, 1.5 * r), "glass marble")


def tuft(k, x, z, y=0.0, h=1.6, color="#ff5aa8", seed=0, n=5):
    """Long wool of the rug, as grass."""
    g = np.random.default_rng(seed); P, I = [], []
    for i in range(n):
        a = i * 2.399 + g.uniform(0, 1); l = h * g.uniform(0.65, 1.1); s, c = math.sin(a), math.cos(a); b = 0.12 + 0.05 * h; o = 0.18 * g.uniform(0.2, 1); q = len(P); e = l * g.uniform(0.25, 0.5)
        P += [(x + s * o - c * b, y, z + c * o + s * b), (x + s * o + c * b, y, z + c * o - s * b), (x + s * (o + e * 0.4) + c * b * 0.8, y + l * 0.62, z + c * (o + e * 0.4) - s * b * 0.8), (x + s * (o + e * 0.4) - c * b * 0.8, y + l * 0.62, z + c * (o + e * 0.4) + s * b * 0.8), (x + s * (o + e), y + l, z + c * (o + e))]; I += [(q, q + 1, q + 2), (q, q + 2, q + 3), (q + 3, q + 2, q + 4)]
    P = np.array(P, float); m = mf.Mesh(P, np.array(I), np.tile(unit(np.array([0, 0.85, -0.5])), (len(P), 1)), np.zeros((len(P), 2))); w = 0.55 + 0.6 * np.clip((P[:, 1:2] - y) / h, 0, 1); m.C[:, :3] = np.float32(rgb(color) * w); k.B("glow", m)


def pane(k, p, n, w=0.7, h=0.8, color="#ffd070", frame_="#fff0dc", arch=False, bar=True):
    """A lit window (or door) flat on something; p: the middle of its foot."""
    p, n = np.asarray(p, float), unit(np.asarray(n, float)); u = unit(np.cross(UP3, n)); v = np.cross(n, u); T = [(-w / 2, 0), (w / 2, 0), (w / 2, h - (w / 2 if arch else 0))] + ([(w / 2 * math.cos(t), h - w / 2 + w / 2 * math.sin(t)) for t in np.linspace(0.4, math.pi - 0.4, 5)] if arch else []) + [(-w / 2, h - (w / 2 if arch else 0))]; f = 0.09
    c = np.array([0, h / 2]); k.P(fan([p + n * 0.015 + u * (a * (1 + 2 * f / w)) + v * (c[1] + (b - c[1]) * (1 + 2 * f / h)) for a, b in T], n), frame_); k.glow(fan([p + n * 0.03 + u * a + v * b for a, b in T], n), color, 1.0)
    if bar:
        k.glow(fan([p + n * 0.04 + u * a + v * b for a, b in ((-0.03, 0), (0.03, 0), (0.03, h * 0.98), (-0.03, h * 0.98))], n), frame_, 0.8); k.glow(fan([p + n * 0.04 + u * a + v * b for a, b in ((-w / 2, h * 0.5 - 0.03), (w / 2, h * 0.5 - 0.03), (w / 2, h * 0.5 + 0.03), (-w / 2, h * 0.5 + 0.03))], n), frame_, 0.8)


def round_card(k, cell, c, n, r, up=(0, 1, 0), tint=0.95, mat=None, seg=24):
    """A round picture: the disc that fits into its cell."""
    n = unit(np.asarray(n, float)); u = np.asarray(up, float); u = unit(u - n * float(u @ n)); a = np.cross(u, n); t = np.arange(seg) * 2 * math.pi / seg; u0, v0, u1, v1 = k.cells_[cell]; c = np.asarray(c, float); P = np.concatenate([[c], c + r * (np.cos(t)[:, None] * a + np.sin(t)[:, None] * u)]); q = np.concatenate([[[0, 0]], np.stack([np.cos(t), np.sin(t)], 1)]) * 0.49 + 0.5; I = np.array([(0, 1 + i, 1 + (i + 1) % seg) for i in range(seg)]); I = I if np.cross(P[1] - c, P[2] - c) @ n > 0 else I[:, ::-1]
    m = mf.Mesh(P, I, np.tile(n, (len(P), 1)), np.stack([u0 + (u1 - u0) * q[:, 0], v0 + (v1 - v0) * q[:, 1]], 1)); k.B(mat or k.sheet_of[cell], m, np.ones(3) * tint)


def inset(k, cell, m=0.02):
    """The picture without the last thread of its edge."""
    u0, v0, u1, v1 = k.cells_[cell]; return u0 + (u1 - u0) * m, v0 + (v1 - v0) * m, u1 - (u1 - u0) * m, v1 - (v1 - v0) * m


def ribbon(k, x, z, y, h, color, seed=0, n=5, w=0.5, both=True):
    """A water plant: broad leaves that sway."""
    g = np.random.default_rng(seed)
    for i in range(n):
        a = i * 2.399 + g.uniform(0, 1); l = h * g.uniform(0.6, 1.05); t = np.linspace(0, 1, 6); s, c = math.sin(a), math.cos(a); o = 0.15 * l * t + 0.35 * np.sin(t * 5 + i) * t; W = w * np.array([0.45, 0.9, 1.0, 0.85, 0.55, 0.05]); C = np.stack([x + s * (0.2 + o), y + l * t, z + c * (0.2 + o)], 1); S = np.array([c, 0, -s]); P = np.concatenate([C - S * W[:, None], C + S * W[:, None]]); I = [q for j in range(5) for q in ((j, j + 1, j + 7), (j, j + 7, j + 6))]
        m = mf.Mesh(P, np.array(I), np.tile(unit(np.array([s, 0.5, c])), (12, 1)), np.zeros((12, 2))); m.C[:, :3] = np.float32(rgb(color) * (0.50 + 0.62 * np.r_[t, t][:, None])); k.B("glow", m)


def sheen(k, a, b, y0, y1, color="#c8f0ff", alpha=0.16):
    """A reflection on glass that stands from a to b (x, z)."""
    a, b = np.array([a[0], 0, a[1]], float), np.array([b[0], 0, b[1]], float); P, C, I = [], [], []
    for i, (u, w) in enumerate(((0.18, 0.05), (0.26, 0.02), (0.62, 0.07), (0.73, 0.02))):
        q = len(P); L = b - a; sl = 0.22; P += [a + L * u + UP3 * y0, a + L * (u + w) + UP3 * y0, a + L * (u + w + sl) + UP3 * y1, a + L * (u + sl) + UP3 * y1]; C += [(*rgb(color), 0.0), (*rgb(color), 0.0), (*rgb(color), alpha), (*rgb(color), alpha)]; I += [(q, q + 1, q + 2), (q, q + 2, q + 3)]
    m = mf.Mesh(np.array(P), np.array(I), None, np.zeros((len(P), 2))); m.C[:] = np.float32(C); k.beams.append(k._in(m))


def arrow(k, x, z, yaw, s=1.0, color="#ffd21e", y=0.03, pitch=0.0, e=1.05):
    """A shining arrow on the ground, it points to +z of its yaw."""
    with k.here(x, z, yaw, y, pitch):
        [k.glow(fan([(0, 0, 0.45 * s), (0, 0, 1.0 * s), (q * 0.9 * s, 0, 0.05 * s), (q * 0.9 * s, 0, -0.5 * s)], UP3), color, e) for q in (-1, 1)]


def scarf(k, pts, w=3.4, colors=("#ffb42a", "#ff5a6a"), y=0.03, each=3.0, fringe=True):
    """A knitted scarf that lies on the ground as a road: pts (x, z), stripes across, wool at both ends."""
    W = mf.catmull_rom(np.array([(a, 0, b) for a, b in pts], float), 8); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(W, axis=0), axis=1))]; n = max(2, int(round(s[-1] / each)) * 2); C = np.array([[np.interp(t, s, W[:, j]) for j in (0, 2)] for t in np.linspace(0, s[-1], n + 1)]); T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); R = np.stack([T[:, 1], -T[:, 0]], 1); L = np.linspace(0, s[-1], n + 1)
    for i in range(n):
        P = [(C[j, 0] + R[j, 0] * e * w / 2, y + (0.035 if abs(e) < 1 else 0.0), C[j, 1] + R[j, 1] * e * w / 2) for j in (i, i + 1) for e in (-1, -0.92, 0, 0.92, 1)]; I = [q for j in range(4) for q in ((j, j + 5, j + 6), (j, j + 6, j + 1))]; P = np.array(P); I = np.array(I); I = I if np.cross(P[I[0, 1]] - P[I[0, 0]], P[I[0, 2]] - P[I[0, 0]])[1] > 0 else I[:, ::-1]
        k._skin(mf.Mesh(P if k.M is None else P @ k.M[:3, :3].T + k.M[:3, 3], I, np.tile(UP3, (10, 1)), np.array([(e * w / 2, L[j]) for j in (i, i + 1) for e in (-1, -0.92, 0, 0.92, 1)], float)), ("knit", colors[(i // 2) % len(colors)]), k.cur, collide=None)
    if fringe:
        for j, d in ((0, -1), (n, 1)):
            for q in np.linspace(-0.46, 0.46, 9):
                a = C[j] + R[j] * q * w; b = a + T[j] * d * 1.1 + R[j] * 0.12 * math.sin(q * 40); u = R[j] * 0.10; k.glow(fan([(a[0] - u[0], y + 0.02, a[1] - u[1]), (a[0] + u[0], y + 0.02, a[1] + u[1]), (b[0] + u[0] * 1.6, y + 0.02, b[1] + u[1] * 1.6), (b[0] - u[0] * 1.6, y + 0.02, b[1] - u[1] * 1.6)], UP3), colors[0 if j == 0 else ((n - 1) // 2) % len(colors)], 0.8)
