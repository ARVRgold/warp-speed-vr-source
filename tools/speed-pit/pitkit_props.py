"""pitkit_props - things that lie, hang and stand in THE PIT. Every method draws in the coordinates of the innermost `with k.here(x, z, yaw)`
(origin on the room's floor level, +z = the front); right after k.into("04") these are the map's x and z with y from the room's level."""
import math

import numpy as np

import roomkit as rk
from roomkit import mf, rgb, unit, rod, octa, frame, look_rotation, colored
from mapforge import prims

HUES = ("#e2a21c", "#6f8a2f", "#b8492a", "#ff3d94", "#1fa79a", "#7a5bd0", "#e8dcc0", "#d8402e", "#4a8fe0")


class Things(object):
    # ------------------------------------------------------------------------------------------- pictures
    def card(self, cell, center, normal, w, h, up=(0, 1, 0), tint=(1, 1, 1), off=0.012, spin=0.0, mat=None):
        self.quad(mat or self.sheet_of[cell], center, normal, w, h, up, self.cells_[cell], tint, spin, off)

    def round_card(self, cell, center, normal, r, seg=14, tint=(1, 1, 1), up=(0, 1, 0), mat=None):
        self._round(cell, center, normal, r, seg, tint, up)

    def _round(self, cell, center, normal, r, seg, tint, up):
        n = unit(np.asarray(normal, float)); u_ = np.asarray(up, float); u_ = unit(u_ - n * float(u_ @ n)) if abs(float(u_ @ n)) < 0.95 else unit(np.cross(n, [1.0, 0, 0])); r_ = np.cross(u_, n); u0, v0, u1, v1 = self.cells_[cell]; a = np.arange(seg) * 2 * np.pi / seg; c = np.asarray(center, float)
        P = np.concatenate([[c], c + r * (np.cos(a)[:, None] * r_ + np.sin(a)[:, None] * u_)]); UV = np.concatenate([[[0.5, 0.5]], np.stack([0.5 + 0.5 * np.cos(a), 0.5 + 0.5 * np.sin(a)], 1)]) * [u1 - u0, v1 - v0] + [u0, v0]; m = mf.Mesh(P, np.array([(0, 1 + i, 1 + (i + 1) % seg) for i in range(seg)]), np.tile(n, (seg + 1, 1)), UV)
        if np.cross(P[1] - P[0], P[2] - P[0]) @ n < 0:
            m.I = m.I[:, ::-1].copy()
        self.B(self.sheet_of[cell], m, tint)

    def boxed(self, w, h, d, cell, x=0.0, y=0.0, z=0.0, tint=(1, 1, 1), collide=None, ry=0.0, rx=0.0, rz=0.0):
        """A box with the same picture on every side (its underside is left out)."""
        m = self.fit(mf.box(w, h, d), cell); f = m.P[m.I]; m = m.select(np.cross(f[:, 1] - f[:, 0], f[:, 2] - f[:, 0])[:, 1] > -1e-6) if not (rx or rz) else m
        if rx or ry or rz:
            m = m.move(0, -h / 2, 0).rotate(x=rx, y=ry, z=rz).move(0, h / 2, 0)
        self.B(self.sheet_of[cell], m.move(x, y, z), tint, collide)

    def paint(self, cell, center, normal, h, spin=0.0, tint=1.0, aspect=None, off=0.02, up=(0, 1, 0)):
        """Graffiti, a splat, a sock on a nail: a cutout of height h on a wall, floor or ceiling."""
        u0, v0, u1, v1 = self.decals[cell]; self.decal(center, normal, h, cell, up, spin, tint, off, aspect or (u1 - u0) / (v1 - v0))

    # ------------------------------------------------------------------------------------------- big pieces with room surfaces
    def mass(self, x0, y0, z0, x1, y1, z1, side, top=None, bottom=None, solid=True, name="block", step=1.0, skip=(), under=False):
        """A block of masonry, a stage, a gallery: gridded so that light and shadow fall on it. side, top: (material, color)."""
        r = self.cur; M = self.M; c = np.array([(x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2]); s = np.array([x1 - x0, y1 - y0, z1 - z0])
        faces = [("+x", (1, 0, 0), 2, 1), ("-x", (-1, 0, 0), 2, 1), ("+z", (0, 0, 1), 0, 1), ("-z", (0, 0, -1), 0, 1), ("+y", (0, 1, 0), 0, 2)] + ([("-y", (0, -1, 0), 0, 2)] if under or bottom else [])
        for nm, n, a, b in faces:
            if nm in skip:
                continue
            n = np.array(n, float); us, vs = rk.lines(-s[a] / 2, s[a] / 2, step), rk.lines(-s[b] / 2, s[b] / 2, step); U, V = np.meshgrid(us, vs, indexing="ij"); P = np.zeros(U.shape + (3,)); P[..., a] = U; P[..., b] = V; P = (P + c + n * s / 2).reshape(-1, 3); nu, nv = U.shape
            I = np.array([t for i in range(nu - 1) for j in range(nv - 1) for q in [i * nv + j] for t in ((q, q + nv, q + nv + 1), (q, q + nv + 1, q + 1))]); f = np.cross(P[I[0, 1]] - P[I[0, 0]], P[I[0, 2]] - P[I[0, 0]]); I = I if f @ n > 0 else I[:, ::-1]
            uv = np.stack([P[:, a], P[:, b]], 1); look = side if nm[1] != "y" else (top or side) if nm == "+y" else (bottom or side); m = mf.Mesh(P, I, np.tile(n, (len(P), 1)), uv)
            self._skin(m.transform(M) if M is not None else m, look, r, collide=None)
        if solid:
            self.block(tuple(c), tuple(s), name)

    def slope(self, p0, p1, width, look=("planks", "#b98a58"), side=("tin", "#6a5a48"), thick=0.18, rails=False):
        """A straight ramp from p0 (foot) to p1 (top): middle of its walking line."""
        p0, p1 = np.asarray(p0, float), np.asarray(p1, float); d = p1 - p0; L = float(np.linalg.norm(d)); al = d / L; r = unit(np.cross([0, 1.0, 0], al)); up = np.cross(al, r); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = r, up, al, (p0 + p1) / 2; old = self.M; self.M = M if old is None else old @ M
        self.mass(-width / 2, -thick, -L / 2, width / 2, 0, L / 2, side, look, side, True, "metal ramp", under=True); self.M = old
        if rails:
            for s in (-1, 1):
                self.rail(p0 + r * s * width / 2, p1 + r * s * width / 2)

    def steps(self, p0, p1, width, tread=("checker", "#a89a80"), style="iron", rise=0.24, rails=True, closed=False):
        """A flight from p0 (foot) to p1 (top edge). You walk on a smooth slope."""
        p0, p1 = np.asarray(p0, float), np.asarray(p1, float); flat = p1 - p0; H = float(flat[1]); flat[1] = 0; run = float(np.linalg.norm(flat)); d = flat / run; r = np.cross([0, 1.0, 0], d); n = max(2, int(round(H / rise))); P, I, N, UV = [], [], [], []

        def q(a, b, c, e, nn, uv):
            k = len(P); P.extend([a, b, c, e]); UV.extend(uv); N.extend([nn] * 4); I.extend([(k, k + 1, k + 2), (k, k + 2, k + 3)] if np.cross(b - a, c - a) @ nn > 0 else [(k, k + 2, k + 1), (k, k + 3, k + 2)])
        h = r * width / 2; go, up = run / n, H / n
        for i in range(n):
            a = p0 + d * go * i + [0, up * i, 0]; b = a + [0, up, 0]; c = b + d * go; q(a - h, a + h, b + h, b - h, -d, [(0, 0), (width, 0), (width, up), (0, up)]); q(b - h, b + h, c + h, c - h, np.array([0, 1.0, 0]), [(0, up), (width, up), (width, up + go), (0, up + go)])
        self.B(tread[0], mf.Mesh(np.array(P), np.array(I), np.array(N), np.array(UV)), tread[1]); al = unit(p1 - p0); L = float(np.linalg.norm(p1 - p0)); nn = np.cross(al, r); nn = nn if nn[1] > 0 else -nn
        for sg in (-1, 1):
            self.T(style, mf.beam(tuple(p0 + r * sg * (width / 2 + 0.03) - nn * 0.10), tuple(p1 + r * sg * (width / 2 + 0.03) - nn * 0.10), 0.08, 0.42))
        M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2] = r, nn, al; M[:3, 3] = (p0 + p1) / 2 - nn * (0.15 - up * 0.32); old = self.M; self.M = M if old is None else old @ M; self.block((0, 0, 0), (width, 0.30, L + 0.1), "metal stair"); self.M = old
        mid = (p0 + p1) / 2 - nn * 0.32; self.T(style, mf.beam(tuple(mid - al * L / 2), tuple(mid + al * L / 2), width - 0.1, 0.10))
        if rails:
            for sg in ((-1, 1) if rails is True else (rails,)):
                self.rail(p0 + r * sg * (width / 2 + 0.03), p1 + r * sg * (width / 2 + 0.03), style=style)

    def rail(self, p0, p1, h=1.05, style="iron", post=1.6, solid=True, tint=(1, 1, 1), kick=True):
        """Pipe railing with a kick board."""
        p0, p1 = np.asarray(p0, float), np.asarray(p1, float); L = float(np.linalg.norm(p1 - p0)); n = max(1, int(round(L / post))); up = np.array([0, 1.0, 0]); f = (p1 - p0) / L
        self.T(style, mf.beam(tuple(p0 + up * h), tuple(p1 + up * h), 0.09, 0.09), tint); self.T(style, rod(p0 + up * h * 0.55, p1 + up * h * 0.55, 0.03), tint)
        if kick:
            self.T(style, mf.beam(tuple(p0 + up * 0.09), tuple(p1 + up * 0.09), 0.04, 0.17), tint)
        for k in range(n + 1):
            p = p0 + (p1 - p0) * k / n; self.T(style, mf.box(0.08, h, 0.08).move(*p), tint)
        if solid:
            R = look_rotation(tuple(f), (0, 1, 0)); c = (p0 + p1) / 2 + up * (h + 0.05) / 2; M = np.eye(4); M[:3, :3] = np.asarray(R)[:3, :3]; M[:3, 3] = c; old = self.M; self.M = M if old is None else old @ M; self.block((0, 0, 0), (0.10, h + 0.05, L), "metal rail"); self.M = old

    def pillar(self, x, z, h, r=0.32, look=("brick", "#b8763c"), y=0.0, sides=8, cap="iron", base=0.46):
        """A column with a room surface on it, so that light and shadow run over it."""
        us = np.linspace(0, 2 * math.pi, sides + 1); vs = rk.lines(0, h, 1.0); P = np.array([(x + r * math.cos(a), y + v, z + r * math.sin(a)) for a in us for v in vs]); N = np.array([(math.cos(a), 0, math.sin(a)) for a in us for v in vs]); UV = np.array([(a * r, v) for a in us for v in vs]); nv = len(vs)
        I = np.array([t for i in range(sides) for j in range(nv - 1) for q in [i * nv + j] for t in ((q, q + nv + 1, q + nv), (q, q + 1, q + nv + 1))]); f = np.cross(P[I[0, 1]] - P[I[0, 0]], P[I[0, 2]] - P[I[0, 0]]); I = I if f @ N[I[0, 0]] > 0 else I[:, ::-1]; m = mf.Mesh(P, I, N, UV); self._skin(m if self.M is None else m.transform(self.M), look, self.cur, collide=None)
        if cap:
            self.T(cap, mf.box(2 * base, 0.30, 2 * base).move(x, y, z)); self.T(cap, mf.box(2 * base, 0.26, 2 * base).move(x, y + h - 0.26, z))
        self.block((x, y + h / 2, z), (2 * r * 0.95, h, 2 * r * 0.95), "stone column")

    def bars(self, p0, p1, h, step=0.16, style="iron", tint=(1, 1, 1), solid=True, r=0.022):
        """Upright bars between two points of a sill."""
        p0, p1 = np.asarray(p0, float), np.asarray(p1, float); L = float(np.linalg.norm(p1 - p0)); n = max(1, int(L / step))
        for i in range(1, n):
            p = p0 + (p1 - p0) * i / n; self.T(style, rod(p, p + [0, h, 0], r), tint)
        for v in (0.02, h - 0.02):
            self.T(style, mf.beam(tuple(p0 + [0, v, 0]), tuple(p1 + [0, v, 0]), 0.07, 0.07), tint)

    # ------------------------------------------------------------------------------------------- boxes, bags, cases
    def crate(self, w=1.0, h=1.0, d=1.0, x=0.0, y=0.0, z=0.0, ry=0.0, tint=(1, 1, 1), solid=True, style="wood"):
        """A wooden crate with battens."""
        with self.here(x, z, ry, y):
            self.bx(style, w, h, d, 0, 0, 0, tint)
            for s in (-1, 1):
                for v in (0.0, h - 0.12):
                    self.bx("ply", w + 0.05, 0.12, 0.05, 0, v, s * (d / 2 + 0.005), tint)
                self.bx("ply", 0.12, h - 0.24, 0.05, s * (w / 2 - 0.07), 0.12, d / 2 + 0.005, tint); self.bx("ply", 0.12, h - 0.24, 0.05, s * (w / 2 - 0.07), 0.12, -d / 2 - 0.005, tint)
            if solid:
                self.block((0, h / 2, 0), (w, h, d), "wood crate")

    def cartons(self, w, h, d, seed=0, solid=True, cell="box", big=0.62):
        """A stack of cartons that fills w x h x d (cover: h 1.1 or 2.0). cell: "box" or "suitcase"."""
        g = np.random.default_rng(seed); kinds = 3 if cell == "box" else 5; y = 0.0
        while y < h - 0.12:
            v = min(float(g.uniform(0.32, big)) if cell == "box" else float(g.uniform(0.22, 0.34)), h - y); v = h - y if h - y - v < 0.2 else v; x = -w / 2; top = y + v > h - 0.1
            while x < w / 2 - 0.05:
                u = min(float(g.uniform(0.5, 0.95)), w / 2 - x); u = w / 2 - x if w / 2 - x - u < 0.35 else u; dd = d * float(g.uniform(0.86, 1.0)); self.boxed(u - 0.02, v - 0.008, dd, "%s:%d" % (cell, g.integers(0, kinds)), x + u / 2, y, (d - dd) / 2 * float(g.choice([-1, 1])), ry=float(g.uniform(-9, 9)) if top else 0.0); x += u
            y += v
        if solid:
            self.block((0, h / 2, 0), (w, h, d), "wood cartons")

    def suitcase(self, w=0.75, h=0.5, d=0.24, q=0, x=0.0, y=0.0, z=0.0, ry=0.0, rx=0.0, rz=0.0):
        with self.here(x, z, ry, y, rx, rz):
            self.boxed(w, h, d, "suitcase:%d" % (q % 5)); self.T("black", rod((-0.10, h, 0), (-0.10, h + 0.06, 0), 0.018)); self.T("black", rod((0.10, h, 0), (0.10, h + 0.06, 0), 0.018)); self.T("black", rod((-0.12, h + 0.06, 0), (0.12, h + 0.06, 0), 0.024))

    def tourcase(self, w=1.4, h=0.75, d=0.8, q=0, x=0.0, y=0.0, z=0.0, ry=0.0, solid=True):
        with self.here(x, z, ry, y):
            self.boxed(w, h, d, "tourcase:%d" % (q % 3), 0, 0.08, 0)
            for sx in (-1, 1):
                for sz in (-1, 1):
                    self.P(mf.box(0.12, 0.09, 0.10).move(sx * (w / 2 - 0.15), 0, sz * (d / 2 - 0.12)), "#2b2734")
            if solid:
                self.block((0, (h + 0.08) / 2, 0), (w, h + 0.08, d), "wood case")

    def bag(self, x, y, z, r=0.42, tint="#37314a", squash=0.8, turn=0.0):
        """A tied bag: a round thing with a knot."""
        m = mf.lathe([(0.0, 0.0), (0.78 * r, 0.05 * r), (r, 0.45 * r), (0.86 * r, 0.95 * r), (0.42 * r, 1.28 * r), (0.14 * r, 1.42 * r)], 9)
        m.P[:, 1] *= squash; self.inked(m.rotate(y=turn).move(x, y, z), rgb(tint)); t = y + 1.42 * r * squash
        for a in (0.4, 2.6, 4.4):
            c, s = math.cos(a + turn), math.sin(a + turn); p = np.array([[x, t - 0.03, z], [x + r * 0.34 * c - r * 0.13 * s, t + r * 0.24, z + r * 0.34 * s + r * 0.13 * c], [x + r * 0.34 * c + r * 0.13 * s, t + r * 0.20, z + r * 0.34 * s - r * 0.13 * c]]); q = mf.Mesh(np.concatenate([p, p]), np.array([[0, 1, 2], [3, 5, 4]]), None, np.zeros((6, 2))); q.UV = np.float32(self.frames.skin.uv(("flat",), np.full(6, 0.5), np.full(6, 0.5))); q.C[:, :3] = np.float32(rgb(tint) * 1.2); self.B("trim", q)

    def heap(self, x, z, rx, rz, h, seed=0, tint="#8a6a4a", y=0.0, solid=True, stuff=10, back=None):
        """A mound of lost things: a hill with the bags surface, and real things stuck in it. back: yaw its flat side leans at (against a wall)."""
        g = np.random.default_rng(seed); n, m = 14, 5; ph = g.uniform(0, 6.28, 4)

        def top(a, t):
            w = 1 + 0.10 * np.sin(3 * a + ph[0]) + 0.07 * np.sin(5 * a + ph[1]); f = np.cos(np.clip(t, 0, 1) * math.pi / 2) ** 0.8; return np.array([x + rx * w * t * np.sin(a), y + h * f * (1 + 0.10 * np.sin(2 * a + ph[2]) * t) - 0.02, z + rz * w * t * np.cos(a)])
        P = [top(0, 0)] + [top(2 * math.pi * i / n, (j + 1) / m) for j in range(m) for i in range(n)]; P = np.array(P); P[1 + (m - 1) * n:, 1] = y - 0.03; I = [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)] + [t for j in range(m - 1) for i in range(n) for a, b, c, d in [(1 + j * n + i, 1 + j * n + (i + 1) % n, 1 + (j + 1) * n + i, 1 + (j + 1) * n + (i + 1) % n)] for t in ((a, c, d), (a, d, b))]; I = np.array(I)
        T = P[I]; fn = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); I = I if fn[:, 1].sum() > 0 else I[:, ::-1]; N = np.zeros_like(P); fn = fn if fn[:, 1].sum() > 0 else -fn; np.add.at(N, I.ravel(), np.repeat(fn, 3, 0)); N = rk.unit_rows(N); k = 0.5 * h / max(rx, rz); UV = np.stack([P[:, 0] * (1 + k), P[:, 2] * (1 + k) + P[:, 1] * 0.7], 1); mesh = mf.Mesh(P, I, N, UV); mesh = mesh if self.M is None else mesh.transform(self.M); col = mesh.copy() if solid else None; it = self._skin(mesh, ("bags", tint), self.cur, collide="mesh" if solid else None, solid=col)
        for i in range(stuff):
            a, t = g.uniform(0, 6.28), g.uniform(0.15, 0.80); p = top(a, t); q = int(g.integers(0, 6)); yaw = float(g.uniform(0, 360)); c = HUES[int(g.integers(0, len(HUES)))]
            if q <= 1:
                self.bag(p[0], p[1] - 0.16, p[2], float(g.uniform(0.26, 0.44)), ("#37314a", "#4a4a3a", "#5a3a4a")[int(g.integers(0, 3))], 0.8, yaw)
            elif q == 2:
                self.suitcase(0.7, 0.46, 0.22, int(g.integers(0, 5)), p[0], p[1] - 0.12, p[2], yaw, float(g.uniform(-40, 40)), float(g.uniform(-25, 25)))
            elif q == 3:
                self.closed_umbrella(p + [0, -0.1, 0], (float(g.uniform(-0.6, 0.6)), 1.0, float(g.uniform(-0.6, 0.6))), c)
            elif q == 4:
                with self.here(p[0], p[2], yaw, p[1] - 0.10, float(g.uniform(-20, 20)), float(g.uniform(-20, 20))):
                    self.boxed(0.55, 0.42, 0.5, "box:%d" % g.integers(0, 3))
            else:
                self.hat(p[0], p[1], p[2], c)
        return it

    def hat(self, x, y, z, tint="#b8492a"):
        self.inked(mf.lathe([(0.24, 0.0), (0.23, 0.03), (0.13, 0.04), (0.12, 0.17), (0.0, 0.20)], 9).move(x, y, z), rgb(tint))

    def closed_umbrella(self, p, up=(0, 1, 0), tint="#ff3d94", L=0.85):
        """Furled, handle up along `up`."""
        p = np.asarray(p, float); M = np.eye(4); u = unit(up); M[:3, :3] = np.asarray(look_rotation(tuple(np.cross(u, [0.3, 0.1, 0.9])), tuple(u)))[:3, :3]; M[:3, 1] = u; a = unit(np.cross(u, [0.31, 0.2, 0.93])); M[:3, 0] = a; M[:3, 2] = np.cross(a, u); M[:3, 3] = p
        self.inked(mf.lathe([(0.012, 0.0), (0.02, 0.06), (0.055, 0.16), (0.075, 0.62), (0.02, 0.70)], 6).transform(M), rgb(tint)); q = p + u * 0.66; self.T("wood", rod(q, q + u * (L - 0.66), 0.018)); e = q + u * (L - 0.66); self.T("wood", rod(e, e + a * 0.10 + u * 0.05, 0.022)); self.T("wood", rod(e + a * 0.10 + u * 0.05, e + a * 0.13 - u * 0.05, 0.022))

    def open_umbrella(self, p, up=(0, 1, 0), r=0.62, q=0, stick=0.75):
        """Open, its top along `up`: eight fields, a picture from above and a plain color below."""
        p = np.asarray(p, float); u = unit(up); a = unit(np.cross(u, [0.31, 0.2, 0.93])); b = np.cross(a, u); t = np.arange(8) * 2 * math.pi / 8; ring = lambda k, h: p + u * h + r * k * (np.cos(t)[:, None] * a + np.sin(t)[:, None] * b)                                # noqa: E731
        P = np.concatenate([[p + u * r * 0.42], ring(0.55, r * 0.30), ring(1.0, 0.0)]); u0, v0, u1, v1 = self.cells_["canopy:%d" % (q % 3)]; uv = np.concatenate([[[0.5, 0.5]], *[np.stack([0.5 + 0.485 * k * np.cos(t), 0.5 + 0.485 * k * np.sin(t)], 1) for k in (0.55, 1.0)]]) * [u1 - u0, v1 - v0] + [u0, v0]
        I = [(0, 1 + i, 1 + (i + 1) % 8) for i in range(8)] + [x for i in range(8) for j in [(i + 1) % 8] for x in ((1 + i, 9 + i, 9 + j), (1 + i, 9 + j, 1 + j))]; m = mf.Mesh(P, np.array(I), None, uv); f = m.P[m.I]
        if (np.cross(f[:, 1] - f[:, 0], f[:, 2] - f[:, 0]) @ u).sum() < 0:
            m.I = m.I[:, ::-1].copy()
        m = mf.Mesh(m.P[m.I].reshape(-1, 3), np.arange(len(m.I) * 3).reshape(-1, 3), None, m.UV[m.I].reshape(-1, 2)); f = m.P[m.I]; m.N = np.float32(np.repeat(rk.unit_rows(np.cross(f[:, 1] - f[:, 0], f[:, 2] - f[:, 0])), 3, 0)); un = mf.Mesh(m.P.copy() - np.float32(u * 0.006), m.I[:, ::-1].copy(), -m.N, m.UV.copy()); self.B(self.sheet_of["canopy:0"], m, (1, 1, 1)); self.B(self.sheet_of["canopy:0"], un, (0.62, 0.55, 0.70))
        self.T("wood", rod(p + u * r * 0.40, p - u * stick, 0.016)); self.T("black", rod(p + u * r * 0.40, p + u * r * 0.55, 0.014))

    # ------------------------------------------------------------------------------------------- furniture of the lost and found
    def rack(self, w=2.0, h=2.0, d=0.5, seed=0, solid=True, style="iron", both=False):
        """Steel shelving full of lost things (a picture per bay, real uprights and boards)."""
        n = max(1, int(round(h / 0.95))); v = h / n
        for i in range(n):
            self.card("shelfstuff:%d" % ((seed + i) % 2), (0, v * (i + 0.5), d / 2 - 0.05), (0, 0, 1), w - 0.05, v - 0.02)
            if both:
                self.card("shelfstuff:%d" % ((seed + i + 1) % 2), (0, v * (i + 0.5), -d / 2 + 0.05), (0, 0, -1), w - 0.05, v - 0.02)
        for i in range(n + 1):
            self.bx(style, w + 0.04, 0.05, d, 0, min(v * i, h - 0.05), 0)
        for x in (-1, 1):
            self.bx(style, 0.08, h + 0.06, d + 0.03, x * w / 2, 0, 0)
        if solid:
            self.block((0, h / 2, 0), (w + 0.08, h, d), "metal rack")

    def clothes_rack(self, w=2.2, h=1.75, seed=0, tint=None):
        """A rail of coats nobody came back for (you can walk through it)."""
        g = np.random.default_rng(seed)
        for x in (-w / 2, w / 2):
            self.T("steel", rod((x, 0, 0), (x, h, 0), 0.03)); self.bx("steel", 0.06, 0.06, 0.6, x, 0, 0)
        self.T("steel", rod((-w / 2, h, 0), (w / 2, h, 0), 0.03)); x = -w / 2 + 0.16
        while x < w / 2 - 0.12:
            c = HUES[int(g.integers(0, len(HUES)))] if tint is None else tint; L = float(g.uniform(0.75, 1.15)); t = float(g.uniform(0.10, 0.15)); self.inked(mf.box(t, L, 0.46).move(0, -L, 0).rotate(z=float(g.uniform(-4, 4))).move(x, h - 0.10, 0), rgb(c), "soft"); x += t + 0.05

    def stand(self, umbrellas=5, seed=0, tint="#b8492a"):
        """An umbrella stand."""
        g = np.random.default_rng(seed); self.inked(mf.lathe([(0.20, 0.0), (0.26, 0.55), (0.24, 0.55), (0.18, 0.06)], 9, cap_ends=False), rgb(tint))
        for i in range(umbrellas):
            a = i * 2 * math.pi / max(umbrellas, 1); self.closed_umbrella((0.10 * math.cos(a), 0.06, 0.10 * math.sin(a)), (0.22 * math.cos(a), 1, 0.22 * math.sin(a)), HUES[int(g.integers(0, len(HUES)))])

    def carousel(self, pts, w=1.4, h=0.42, skirt=0.55, look=("slats", "#5a5262"), side=("tin", "#c9a23a")):
        """A closed belt with sloped sides: you can run over it. pts: (x, z) round the loop."""
        p = np.asarray(pts, float); n = len(p); t = np.roll(p, -1, 0) - np.roll(p, 1, 0); t /= np.linalg.norm(t, axis=1, keepdims=True); o = np.stack([t[:, 1], -t[:, 0]], 1); run = np.r_[0, np.cumsum(np.linalg.norm(np.roll(p, -1, 0) - p, axis=1))]
        for (e0, y0, e1, y1, lk) in ((-w / 2, h, w / 2, h, look), (w / 2, h + 0.03, w / 2 + skirt, 0.0, side), (-w / 2 - skirt, 0.0, -w / 2, h + 0.03, side)):
            P, I, UV = [], [], []
            for i in range(n):
                j = (i + 1) % n; c = len(P)
                for a, u in ((i, run[i]), (j, run[i + 1])):
                    for e, y in ((e0, y0), (e1, y1)):
                        q = p[a] + o[a] * e; P.append((q[0], y, q[1])); UV.append((e, u) if lk is look else (u, e))
                I += [(c, c + 2, c + 3), (c, c + 3, c + 1)]
            P = np.array(P); I = np.array(I); f = np.cross(P[I[:, 1]] - P[I[:, 0]], P[I[:, 2]] - P[I[:, 0]]); I = I if f[:, 1].sum() > 0 else I[:, ::-1]; f = f if f[:, 1].sum() > 0 else -f; N = np.zeros_like(P); np.add.at(N, I.ravel(), np.repeat(f, 3, 0)); m = mf.Mesh(P, I, rk.unit_rows(N), np.array(UV)); self._skin(m if self.M is None else m.transform(self.M), lk, self.cur, collide="mesh")

    def cart(self, x=0.0, y=0.0, z=0.0, ry=0.0, rx=0.0, rz=0.0, tint="#98a6b4"):
        """An honest shopping cart."""
        with self.here(x, z, ry, y, rx, rz):
            B = [(-0.26, 0.45, -0.42), (0.26, 0.45, -0.42), (0.30, 0.45, 0.40), (-0.30, 0.45, 0.40)]; T = [(-0.32, 0.92, -0.50), (0.32, 0.92, -0.50), (0.28, 0.86, 0.50), (-0.28, 0.86, 0.50)]
            for i in range(4):
                j = (i + 1) % 4
                for a, b in ((B[i], B[j]), (T[i], T[j]), (B[i], T[i])):
                    self.P(rod(a, b, 0.024), tint)
                for u in (0.33, 0.67):
                    f = lambda A, C: tuple(np.array(A) * (1 - u) + np.array(C) * u); self.P(rod(f(B[i], B[j]), f(T[i], T[j]), 0.013), tint); self.P(rod(f(B[i], T[i]), f(B[j], T[j]), 0.013), tint)           # noqa: E731
            self.P(rod((-0.34, 1.0, -0.62), (0.34, 1.0, -0.62), 0.032), "#ff3d94")
            for s in (-1, 1):
                self.P(rod((s * 0.32, 0.92, -0.5), (s * 0.34, 1.0, -0.62), 0.022), tint); self.P(rod((s * 0.28, 0.14, 0.42), (s * 0.28, 0.45, 0.35), 0.024), tint); self.P(rod((s * 0.28, 0.14, -0.42), (s * 0.28, 0.45, -0.38), 0.024), tint); [self.P(mf.cylinder(0.075, 0.05, 7).rotate(z=90).move(s * 0.28 + 0.025, 0.075, q), "#2b2734") for q in (0.42, -0.42)]

    def washer(self, w=0.95, h=1.0, d=0.85, tint=(1, 1, 1), solid=True):
        self.bx("white", w, h, d, 0, 0, 0, tint); self.card("washer", (0, h / 2, d / 2), (0, 0, 1), w * 0.94, h * 0.94, off=0.02)
        if solid:
            self.block((0, h / 2, 0), (w, h, d), "metal washer")

    def counter(self, w, h=1.1, d=0.7, look=("planks", "#b8763c"), top=("planks", "#6a3f2a"), solid=True):
        """A long counter: cover you can shoot over."""
        self.mass(-w / 2, 0, -d / 2, w / 2, h - 0.08, d / 2, look, None, solid=solid, name="wood counter"); self.mass(-w / 2 - 0.08, h - 0.08, -d / 2 - 0.08, w / 2 + 0.08, h, d / 2 + 0.08, top, top, solid=False, under=True)

    def belt(self, pts, w=1.0, side="mustard", legs=2.4, thick=0.22, solid=True, closed=False):
        """A conveyor along points (x, y, z): a dark ribbed belt between two rails."""
        P = [np.asarray(p, float) for p in pts]; n = len(P)
        for i in range(n if closed else n - 1):
            a, b = P[i], P[(i + 1) % n]; d = b - a; L = float(np.linalg.norm(d)); al = d / L; r = unit(np.cross([0, 1.0, 0], al)); up = np.cross(al, r); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = r, up, al, a; old = self.M; self.M = M if old is None else old @ M
            m = max(1, int(round(L / 1.25))); us = np.linspace(0, L, m + 1); Q = np.array([(s * w / 2, 0, u) for u in us for s in (-1, 1)]); I = np.array([t for j in range(m) for q in [2 * j] for t in ((q, q + 2, q + 3), (q, q + 3, q + 1))]); self.B("slats", mf.Mesh(Q, I, np.tile([0, 1.0, 0], (len(Q), 1)), np.stack([Q[:, 0], Q[:, 2]], 1)), "#5a5262")
            for s in (-1, 1):
                self.inked(mf.box(0.09, thick + 0.06, L).move(s * (w / 2 + 0.045), -thick, L / 2), rgb(self._stuff(side)))
            self.P(mf.box(w, 0.06, L).move(0, -thick, L / 2), "#8a5a3a")
            if solid:
                self.block((0, -thick / 2, L / 2), (w + 0.18, thick + 0.04, L), "metal belt")
            self.M = old
            if legs and a[1] > 0.5:
                for t in np.arange(legs / 2, L, legs):
                    q = a + al * t
                    for s in (-1, 1):
                        e = q + r * s * (w / 2); self.T("iron", mf.box(0.09, max(q[1] - thick, 0.05), 0.09).move(e[0], 0, e[2]))

    def _stuff(self, name):
        import pitkit_paint as paint
        return paint.STUFF[name][0] if name in paint.STUFF else name

    def truss(self, p0, p1, w=0.34, style="steel", tint=(1, 1, 1)):
        """A lighting truss: four chords and a zigzag."""
        p0, p1 = np.asarray(p0, float), np.asarray(p1, float); L = float(np.linalg.norm(p1 - p0)); d = (p1 - p0) / L; a = unit(np.cross(d, [0, 1.0, 0.01])); b = np.cross(d, a); n = max(2, int(L / 0.8)); C = [a * s * w / 2 + b * t * w / 2 for s, t in ((1, 1), (-1, 1), (-1, -1), (1, -1))]
        for c in C:
            self.T(style, rod(p0 + c, p1 + c, 0.035), tint)
        for i in range(n):
            u0, u1 = p0 + d * L * i / n, p0 + d * L * (i + 1) / n
            for j in range(4):
                self.T(style, rod(u0 + C[(j + i) % 4 if j % 2 else j], u1 + C[(j + 1) % 4], 0.018), tint) if (i + j) % 2 else None

    def pipe(self, pts, r=0.12, tint="#b5532a", flange=3.0, solid=False, seg=7):
        """A pipe through points, with rings where it is joined."""
        P = [np.asarray(p, float) for p in pts]
        for a, b in zip(P[:-1], P[1:]):
            L = float(np.linalg.norm(b - a)); M = np.eye(4); u = (b - a) / L; s = unit(np.cross(u, [0.31, 0.2, 0.93])); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = s, u, np.cross(s, u), a; old = self.M; self.M = M if old is None else old @ M; self.inked(mf.cylinder(r, L, seg, False), rgb(self._stuff(tint)))
            for v in ([0.0] + list(np.arange(flange, L - 0.4, flange)) + [L]) if flange else ():
                self.inked(mf.cylinder(r * 1.35, 0.12, seg, True).move(0, v - 0.06, 0), rgb(self._stuff(tint)) * 0.75)
            if solid:
                self.block((0, L / 2, 0), (2 * r, L, 2 * r), "metal pipe")
            self.M = old

    def cable(self, a, b, sag=0.3, r=0.018, tint="#2b2734", n=6):
        a, b = np.asarray(a, float), np.asarray(b, float); q = [a + (b - a) * t - [0, sag * 4 * t * (1 - t), 0] for t in np.linspace(0, 1, n + 1)]
        for p, s in zip(q[:-1], q[1:]):
            self.P(rod(p, s, r), tint)

    def line(self, a, b, cells, sag=0.25, size=0.5, seed=0):
        """A washing line with cutouts on it."""
        g = np.random.default_rng(seed); a, b = np.asarray(a, float), np.asarray(b, float); self.cable(a, b, sag, 0.012); d = unit(b - a); n = np.cross(d, [0, 1.0, 0])
        for i, c in enumerate(cells):
            t = (i + 0.7) / (len(cells) + 0.4); p = a + (b - a) * t - [0, sag * 4 * t * (1 - t) + size * 0.47, 0]
            for s in (-1, 1):
                self.paint(c, p, n * s, size, float(g.uniform(-9, 9)) * s, off=0.004)

    def curtain(self, a, b, h, color="#a3243c", folds=1.6, deep=0.10, hem=0.0):
        """Heavy cloth between two floor points (its front is on the left of the way from a to b)."""
        a, b = np.asarray(a, float), np.asarray(b, float); d = b - a; L = float(np.linalg.norm(d)); d = d / L; n = np.cross([0, 1.0, 0], d) * -1; q = max(4, int(round(L * folds))) * 2; t = np.linspace(0, 1, q + 1); w = np.where(np.arange(q + 1) % 2, deep, -deep); lo = a + np.outer(t * L, d) + np.outer(w * 1.25, n) + [0, hem, 0]; hi = a + np.outer(t * L, d) + np.outer(w * 0.7, n) + [0, h, 0]; P, I, UV, N = [], [], [], []
        for i in range(q):
            c = len(P); P += [lo[i], lo[i + 1], hi[i + 1], hi[i]]; f = np.cross(lo[i + 1] - lo[i], hi[i] - lo[i]); f = unit(f); s = 1 if f @ n > 0 else -1; N += [f * s] * 4; I += [(c, c + 1, c + 2), (c, c + 2, c + 3)] if s > 0 else [(c, c + 2, c + 1), (c, c + 3, c + 2)]; u0 = (i % 8) / 8; UV += [(u0, 0), (u0 + 0.125, 0), (u0 + 0.125, 1), (u0, 1)]
        uv = np.array(UV); m = mf.Mesh(np.array(P), np.array(I), np.array(N), self.frames.skin.uv(("folds",), uv[:, 0], uv[:, 1])); m.C[:, :3] = np.float32(rgb(color) * 1.16); self.B("trim", m)

    def vent(self, p, n, w=0.9, h=0.9, up=(0, 1, 0)):
        self.card("grille", p, n, w, h, up, off=0.03)

    def poster(self, cell, p, n, w, h, spin=0.0, frame_="black"):
        """A picture in a thick frame."""
        n = unit(n); u = np.array([0, 1.0, 0]) if abs(n[1]) < 0.9 else np.array([0, 0, 1.0])
        if frame_:
            M = frame(np.asarray(p, float) + n * 0.02, n, u); self.T(frame_, mf.box(w + 0.16, h + 0.16, 0.05).move(0, -(h + 0.16) / 2, 0).rotate(z=-spin).transform(M))
        self.card(cell, p, n, w, h, u, off=0.052 if frame_ else 0.015, spin=spin)

    # ------------------------------------------------------------------------------------------- lamps
    def bell_lamp(self, x, y, z, top, color="#ffb23a", power=7.0, reach=11.0, r=0.34, half=75.0, shade="moss", beam=0.0, spill=0.10):
        """A big tin bell on a chain: a pool of light below, darkness above."""
        p = np.array([x, y, z], float); self.T("black", rod((x, top, z), p + [0, r * 0.9, 0], 0.016)); self.T(shade, mf.lathe([(r, 0.0), (r * 0.92, r * 0.25), (r * 0.42, r * 0.62), (0.07, r * 0.92)], 10, cap_ends=False).move(*p)); self.glow(mf.disc(r * 0.88, 9).flip().move(x, y + 0.03, z), color, 1.2); self.halo(p - [0, 0.05, 0], r * 2.4, color, 0.26)
        self.lamp(p - [0, 0.14, 0], color, power, reach, p - [0, 3.0, 0], half); self.lamp(p - [0, 0.22, 0], color, power * spill, reach * 0.8)
        if beam:
            self.light_beam(p - [0, 0.05, 0], p - [0, beam, 0], r * 0.8, r * 0.8 + beam * 0.42, color, 0.13)

    def cage_lamp(self, p, n, color="#ffb23a", power=3.0, reach=7.0, size=1.0):
        """Bulkhead lamp: an oval of light behind three bars."""
        p, n = np.asarray(p, float), unit(np.asarray(n, float)); up = np.array([0, 1.0, 0]) if abs(n[1]) < 0.9 else np.array([1.0, 0, 0]); s = np.cross(up, n); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = s, up, n, p; k = size
        self.T("iron", mf.box(0.24 * k, 0.40 * k, 0.06).move(0, -0.20 * k, 0.03).transform(M)); g = mf.sphere(1.0, 8, 4); g.P *= np.float32([0.085 * k, 0.15 * k, 0.09 * k]); self.glow(g.transform(M).move(*(n * 0.08)), color, 1.2)
        for v in (-0.07, 0.07):
            for a, b in (((-0.11, v, 0.05), (-0.08, v, 0.17)), ((-0.08, v, 0.17), (0.08, v, 0.17)), ((0.08, v, 0.17), (0.11, v, 0.05))):
                self.T("iron", rod(*[p + (s * q[0] + up * q[1]) * k + n * q[2] for q in (a, b)], 0.012))
        self.halo(p + n * 0.16, 0.62 * k, color, 0.30, n); self.lamp(p + n * 0.30, color, power, reach)

    def tube_lamp(self, a, b, color="#e8ffd8", power=3.0, reach=7.0, n=(0, -1, 0), lamps=2, housing=True):
        """A long tube with a tin back."""
        a, b, n = np.asarray(a, float), np.asarray(b, float), unit(np.asarray(n, float)); d = unit(b - a); L = float(np.linalg.norm(b - a))
        if housing:
            M = np.eye(4); s = np.cross(d, -n); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = s, -n, d, (a + b) / 2; self.T("iron", mf.box(0.20, 0.07, L + 0.12).transform(M))
        self.glow(rod(a + n * 0.055, b + n * 0.055, 0.042), color, 1.25)
        for i in range(lamps):
            p = a + (b - a) * (i + 0.5) / lamps + n * 0.25; self.lamp(p, color, power / lamps, reach); self.halo(p - n * 0.15, 0.8, color, 0.16, n)

    def flood(self, p, aim, color="#ffffff", power=10.0, reach=16.0, half=26.0, beam=0.7, size=0.26, a=0.16):
        """A stage light on a yoke, with its beam."""
        p, q = np.asarray(p, float), np.asarray(aim, float); d = unit(q - p); M = frame(p, d, (0, 1, 0) if abs(d[1]) < 0.95 else (0, 0, 1)); M = np.array(M); rot = M.copy(); m = mf.lathe([(size * 0.55, -0.42), (size * 0.62, -0.30), (size, 0.0), (size * 1.06, 0.05)], 9, cap_ends=False); m = m.rotate(x=90).transform(rot); self.T("black", m); self.T("black", mf.box(size * 1.0, size * 1.0, 0.05).move(0, -size * 0.5, -0.42).transform(rot)); self.glow(self._disc(p + d * 0.01, d, size * 0.92), color, 1.3); self.halo(p + d * 0.08, size * 2.6, color, 0.40, d)
        self.lamp(p + d * 0.12, color, power, reach, q, half)
        if beam:
            L = float(np.linalg.norm(q - p)) * beam; self.light_beam(p + d * 0.05, p + d * L, size * 0.8, size * 0.8 + L * math.tan(math.radians(half * 0.62)), color, a)

    @staticmethod
    def _disc(p, n, r, seg=9):
        n = unit(n); a = unit(np.cross(n, [0.13, 1.0, 0.07])); b = np.cross(n, a); t = np.arange(seg) * 2 * math.pi / seg; P = np.concatenate([[p], p + r * (np.cos(t)[:, None] * a + np.sin(t)[:, None] * b)]); m = mf.Mesh(P, np.array([(0, 1 + i, 1 + (i + 1) % seg) for i in range(seg)]), np.tile(n, (seg + 1, 1)), np.zeros((seg + 1, 2)))
        if np.cross(P[1] - P[0], P[2] - P[0]) @ n < 0:
            m.I = m.I[:, ::-1].copy()
        return m

    def neon(self, pts, color="#ff3d94", power=2.5, reach=6.0, n=(0, 0, 1), closed=False, r=0.028, wall=0.07):
        """A neon line along points on a wall (n looks off the wall)."""
        P = [np.asarray(p, float) + unit(n) * wall for p in pts]; P = P + P[:1] if closed else P
        for a, b in zip(P[:-1], P[1:]):
            self.glow(rod(a, b, r), color, 1.25)
        c = np.mean(P, 0); R = max(np.linalg.norm(p - c) for p in P); self.halo(c, R * 1.7, color, 0.20, n)
        if power:
            self.lamp(c + unit(n) * 0.45, color, power, reach)

    def bulbs(self, a, b, n=8, color="#ffcf7a", sag=0.4, power=1.2, reach=5.0, every=3, hues=None):
        """A string of bulbs."""
        a, b = np.asarray(a, float), np.asarray(b, float); self.cable(a, b, sag, 0.012)
        for i in range(n):
            t = (i + 0.5) / n; p = a + (b - a) * t - [0, sag * 4 * t * (1 - t) + 0.07, 0]; c = color if not hues else hues[i % len(hues)]; self.glow(octa(p, 0.045, 0.06), c, 1.3); self.halo(p, 0.24, c, 0.30)
            if i % every == every // 2:
                self.lamp(p - [0, 0.12, 0], c, power, reach)
