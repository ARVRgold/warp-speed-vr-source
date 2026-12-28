"""coat_print: the third coat of the outdoor maps. Four things the second coat lacked.

  Cut          cut paper: flat colored shapes with an ink plate behind them, stacked a centimeter apart on a face, with real relief for
               speaker cones, teeth and lids. Triangles instead of pixels: the edge stays sharp however close you stand.
  Ground       cuts the visible ground along lines (no overlays, nothing floats, nothing flickers) so that every piece can have its own
               print, laid in its own grid.
  toon, hull   a light ramp in a tiny texture (the picture of the light is flat steps, not a gradient) and an ink line round a silhouette.
  page         a painted texture, any size, with coat_ink's brushes.

Everything here is paint: no collider, no box, no gameplay row is touched."""
import hashlib
import math

import numpy as np

import coat_ink_o as ink
import coatkit as ck
from coatkit import mf, rgb, tg, unit

UP = np.array([0.0, 1.0, 0.0])


# ================================================================================================= textures
def page(name, fn, size, tile=1.0, code="", mat=None, **kw):
    """A Material whose color picture is fn() -> array (H, W, 3) in 0..1. size = (W, H). code: text that names this version of the painting."""
    W, H = size

    def gen(size=0, seed=0, rev="", **_):
        a = np.asarray(fn(), float); assert a.shape[:2] == (H, W), (a.shape, size)
        one = np.ones((16, 16)); al = np.ones((H, W)) if a.shape[2] == 3 else a[..., 3]
        return dict(albedo=a[..., :3], height=one * 0.5, rough=one, metal=one * 0, ao=one, alpha=al)
    SIZE = size; tg.GENERATORS[name] = gen; rev = hashlib.sha1((code + repr(SIZE)).encode()).hexdigest()[:10]; o = dict(roughness=1.0, metallic=0.0, normal=0.0); o.update(kw)
    return mf.Material(mat or "coat_" + name, gen=name, params=dict(rev=rev), tile=tile, mapping="uv", size=max(size), **o)


class Wrap(ink.Ink):
    """An Ink canvas that repeats: whatever leaves on one side comes in on the other. wrap = "x", "y" or "xy"."""
    wrap = "xy"

    def mask(self, *polys):
        from PIL import Image, ImageDraw
        m = Image.new("L", (self.W, self.H), 0); d = ImageDraw.Draw(m)
        for p in polys:
            q = self.px(p); xs, ys = [a for a, _ in q], [b for _, b in q]
            for i in (-1, 0, 1) if "x" in self.wrap else (0,):
                for j in (-1, 0, 1) if "y" in self.wrap else (0,):
                    if min(xs) + i * self.W < self.W and max(xs) + i * self.W > 0 and min(ys) + j * self.H < self.H and max(ys) + j * self.H > 0:
                        d.polygon([(a + i * self.W, b + j * self.H) for a, b in q], fill=255)
        return m

    def stroke(self, pts, width, color=ink.BLACK, wob=0.35, taper=False):
        from PIL import Image, ImageDraw
        p = np.asarray(pts, float); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
        if s[-1] <= 0:
            return
        base = np.max(width); n = max(2, int(s[-1] / max(base * 0.16, 0.006))); t = np.linspace(0, s[-1], n); x, y = np.interp(t, s, p[:, 0]), np.interp(t, s, p[:, 1]); w = np.interp(t / s[-1], np.linspace(0, 1, np.size(width)), np.atleast_1d(np.asarray(width, float)))
        k = max(2, int(s[-1] / 0.35)); w = w * (1 + wob * np.interp(t / s[-1], np.linspace(0, 1, k + 1), self.R.uniform(-1, 1, k + 1)))
        if taper:
            w = w * np.clip(np.minimum(t, s[-1] - t) / (0.3 * s[-1]), 0.12, 1)
        m = Image.new("L", (self.W, self.H), 0); d = ImageDraw.Draw(m)
        for a, b, r in zip(x * self.kx, self.H - y * self.ky, np.maximum(w / 2, 0.004)):
            rx, ry = r * self.kx, r * self.ky
            for A in {a % self.W, a % self.W - self.W, a % self.W + self.W} if "x" in self.wrap else {a}:
                for B in {b % self.H, b % self.H - self.H, b % self.H + self.H} if "y" in self.wrap else {b}:
                    if A + rx > 0 and A - rx < self.W and B + ry > 0 and B - ry < self.H:
                        d.ellipse([A - rx, B - ry, A + rx, B + ry], fill=255)
        self.lay(m, color)


# ================================================================================================= cut paper
def oval(x, y, rx, ry=None, n=20, turn=0.0, a0=0.0, a1=360.0):
    return [tuple(q) for q in ink.oval(x, y, rx, ry, turn, n, a0, a1)]


def soft(pts, n=4):
    return [tuple(q) for q in ink.smooth(pts, n)]


def grow(pts, w, miter=2.2):
    """The outline moved outward by w (inward when negative)."""
    p = np.asarray(pts, float); a = 0.5 * np.sum(p[:, 0] * np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1) * p[:, 1]); p = p if a > 0 else p[::-1]
    keep = np.linalg.norm(p - np.roll(p, 1, 0), axis=1) > 1e-6; p = p[keep]; e = np.roll(p, -1, 0) - p; e /= np.linalg.norm(e, axis=1, keepdims=True); n = np.stack([e[:, 1], -e[:, 0]], 1); m = n + np.roll(n, 1, 0); l = np.linalg.norm(m, axis=1, keepdims=True); m = m / np.maximum(l, 1e-6); k = 1 / np.maximum((m * n).sum(1, keepdims=True), 1.0 / miter)
    return [tuple(q) for q in p + m * k * w]


class Cut(object):
    """Shapes on a face. Local axes as you see them standing in front: x right, y up, z toward you (meters)."""
    INK, LINE, STEP, q = "#15102a", 0.045, 0.006, 0.82                                       # q: how round the circles are

    def __init__(self, center, facing, up=UP):
        f = unit(facing); u = np.asarray(up, float); r = unit(np.cross(f, u)); u = unit(np.cross(r, f)); self.M = np.stack([r, u, f], 1); self.o = np.asarray(center, float); self.z = 0.0; self.P, self.N, self.C, self.I, self.n, self.slip = [], [], [], [], 0, (0.0, 0.0)

    def raw(self, V, T, N, col):
        """V: (n, 3) local, T: triangles, N: local normals (one or per vertex)."""
        V, T = np.asarray(V, float), np.asarray(T, int).reshape(-1, 3); W = V @ self.M.T + self.o; N = np.broadcast_to(np.asarray(N, float), V.shape) @ self.M.T; f = np.cross(W[T[:, 1]] - W[T[:, 0]], W[T[:, 2]] - W[T[:, 0]]); bad = (f * N[T].mean(1)).sum(1) < 0; T = np.where(bad[:, None], T[:, ::-1], T)
        c = np.asarray(rgb(col) if isinstance(col, str) or np.ndim(col) == 1 else col, float); self.P.append(W); self.N.append(N); self.C.append(np.broadcast_to(c, V.shape)); self.I.append(T + self.n); self.n += len(V)

    def flat(self, pts, col, z=None, holes=()):
        z = self.z if z is None else z; q, t = mf.prims.triangulate(pts, holes) if len(pts) > 4 or holes else (np.asarray(pts, float), [(0, k, k + 1) for k in range(1, len(pts) - 1)]); self.raw(np.c_[q, np.full(len(q), z)], t, (0, 0, 1.0), col)

    def shape(self, pts, col, line=None, inkc=None, up=1):
        """A piece of paper with its ink plate. up: how many steps the stack grows."""
        line = self.LINE if line is None else line
        if line > 0:
            self.flat(grow(pts, line), inkc or self.INK, self.z)
        self.flat([(x + self.slip[0], y + self.slip[1]) for x, y in pts] if line > 0 else pts, col, self.z + self.STEP); self.z += self.STEP * (2 if up else 0)

    def rect(self, x, y, w, h, col, line=None, **kw):
        self.shape([(x - w / 2, y - h / 2), (x + w / 2, y - h / 2), (x + w / 2, y + h / 2), (x - w / 2, y + h / 2)], col, line, **kw)

    def disc(self, x, y, r, col, line=None, ry=None, n=None, turn=0.0, **kw):
        self.shape(oval(x, y, r, ry, n or max(7, min(26, int((11 + 13 * r) * self.q))), turn), col, line, **kw)

    def stroke(self, pts, w, col=None, z=None, closed=False):
        """A brush line. w: one width or one for every point."""
        p = np.asarray(pts, float); w = np.broadcast_to(np.asarray(w, float), (len(p),)); d = np.roll(p, -1, 0) - np.roll(p, 1, 0) if closed else np.gradient(p, axis=0); d /= np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-9); n = np.stack([-d[:, 1], d[:, 0]], 1) * w[:, None] / 2; m = len(p); V = np.concatenate([p + n, p - n]); k = np.arange(m if closed else m - 1); j = (k + 1) % m
        self.raw(np.c_[V, np.full(2 * m, self.z if z is None else z)], np.concatenate([np.stack([k, j, j + m], 1), np.stack([k, j + m, k + m], 1)]), (0, 0, 1.0), col or self.INK)

    def block(self, pts, h, col, side=None, line=None):
        """A tooth, a key, a brick: a shape that stands h out of the face, with ink sides."""
        line = self.LINE * 0.8 if line is None else line; z = self.z
        if line > 0:
            self.flat(grow(pts, line), self.INK, z)
        p = np.asarray(pts, float); a = 0.5 * np.sum(p[:, 0] * np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1) * p[:, 1]); p = p if a > 0 else p[::-1]
        for a, b in zip(p, np.roll(p, -1, 0)):
            e = b - a; l = np.linalg.norm(e)
            if l > 1e-6:
                self.raw([(*a, z), (*b, z), (*b, z + h), (*a, z + h)], [(0, 1, 2), (0, 2, 3)], (e[1] / l, -e[0] / l, 0), side or self.INK)
        self.flat(p, col, z + h)

    def lathe(self, x, y, prof, cols, n=18, turn=0.0, squash=1.0):
        """Rings: prof = [(radius, z)], one color per band between them. Radius 0 closes a dome."""
        a = np.arange(n) / n * 2 * math.pi + math.radians(turn); cs = np.stack([np.cos(a), np.sin(a) * squash], 1)
        for (r0, z0), (r1, z1), c in zip(prof[:-1], prof[1:], cols):
            nz_ = np.array([-(z1 - z0), (r1 - r0)]); nz_ = nz_ if nz_[1] < 0 or (abs(nz_[1]) < 1e-9) else -nz_; l = max(np.linalg.norm(nz_), 1e-9); nr, nzz = (-nz_ / l) if nz_[1] < 0 else (nz_ / l); N = np.c_[cs * nr, np.full(n, nzz)]
            if r1 <= 1e-6:
                V = np.r_[np.c_[cs * r0 + [x, y], np.full(n, z0)], [[x, y, z1]]]; self.raw(V, [(k, (k + 1) % n, n) for k in range(n)], np.r_[N, [[0, 0, 1.0]]], c); continue
            V = np.r_[np.c_[cs * r0 + [x, y], np.full(n, z0)], np.c_[cs * r1 + [x, y], np.full(n, z1)]]; self.raw(V, [t for k in range(n) for j in [(k + 1) % n] for t in ((k, j, n + j), (k, n + j, n + k))], np.r_[N, N], c)

    def speaker(self, x, y, r, rim, cone, cap, cone2=None, n=18, h=0.09, bolts=0, cap2="#fff6e2", look=(0, 0), line=None):
        """A loudspeaker that looks at you. The cone sinks, the cap bulges, the rim stands out."""
        n = max(9, int(round(n * self.q))); z = self.z; I = self.INK; line = self.LINE if line is None else line; self.lathe(x, y, [(r + line, z), (r * 0.98, z + h), (r * 0.79, z + h)], [I, rim], n)
        self.lathe(x, y, [(r * 0.79, z + h), (r * 0.75, z + h * 0.88)], [I], n); m = max(10, n - 4); self.lathe(x, y, [(r * 0.77, z + h * 0.9), (r * 0.56, z + h * 0.45), (r * 0.36, z + h * 0.12)] if cone2 and cone2 != cone else [(r * 0.77, z + h * 0.9), (r * 0.36, z + h * 0.12)], [cone, cone2] if cone2 and cone2 != cone else [cone], m); u, v = x + look[0] * r * 0.10, y + look[1] * r * 0.10; k_ = max(8, n - 8); self.lathe(u, v, [(r * 0.42, z + h * 0.45), (r * 0.35, z + h * 0.75), (0, z + h * 1.35)], [I, cap], k_)
        self.flat(oval(u - 0.13 * r + look[0] * r * 0.05, v + 0.13 * r, r * 0.085, n=6), cap2, z + h * 1.42 + 0.004)
        for k in range(bolts):
            a = 2 * math.pi * (k + 0.5) / bolts; self.flat(oval(x + r * 0.89 * math.cos(a), y + r * 0.89 * math.sin(a), r * 0.045, n=5), I, z + h + 0.006)
        self.z = z + h * 0.2; return z + h

    def lid(self, x, y, r, col, open_=0.35, tilt=0.0, z=None, h=0.05, lashes=0):
        """An eyelid over a round eye: the part of the circle above a tilted line. open_ -1..1: where the line lies."""
        t = math.asin(max(-0.98, min(0.98, open_))); a = np.linspace(t, math.pi - t, 12); c, s = math.cos(math.radians(tilt)), math.sin(math.radians(tilt)); T = lambda q: [(x + u * c - v * s, y + u * s + v * c) for u, v in q]  # noqa: E731
        z0 = self.z; self.z = z0 if z is None else z; q = [(1.08 * r * math.cos(k), 1.08 * r * math.sin(k)) for k in a]; self.shape(T(q), col, self.LINE, up=0)
        top = self.z + self.STEP * 1.6
        for k in range(lashes):
            b = a[0] + (a[-1] - a[0]) * (k + 0.5) / lashes; p0, p1 = (1.10 * r * math.cos(b), 1.10 * r * math.sin(b)), (1.42 * r * math.cos(b), 1.42 * r * math.sin(b)); d = np.array([-math.sin(b), math.cos(b)]) * r * 0.075; self.flat(T([np.array(p0) - d, np.array(p1), np.array(p0) + d]), self.INK, top)
        self.z = z0

    def teeth(self, x0, x1, y, h, n, col="#fff0d2", side=1, sharp=True, out=0.05, odd=None, bend=0.0, gap=0.10, skip=()):
        """A row of teeth from x0 to x1 that grow down (side 1) or up (-1). bend: how much lower the middle hangs."""
        f = lambda x: y - bend * (1 - ((x - (x0 + x1) / 2) / ((x1 - x0) / 2)) ** 2); w = (x1 - x0) / n  # noqa: E731
        for k in range(n):
            if k in skip:
                continue
            a, b = x0 + w * (k + gap / 2), x0 + w * (k + 1 - gap / 2); H = h * (1.0 if sharp else (1.0, 0.88, 1.06)[k % 3]) * side; c = odd[1] if odd and k in odd[0] else col
            q = [(a, f(a)), (b, f(b)), ((a + b) / 2, f((a + b) / 2) - H)] if sharp else [(a, f(a)), (b, f(b)), (b - 0.02 * w, f(b) - H * 0.82), (b - 0.22 * w, f(b) - H), (a + 0.22 * w, f(a) - H), (a + 0.02 * w, f(a) - H * 0.82)]; self.block(q, out, c)

    def bone(self, p0, p1, w, col="#fff0d2"):
        p0, p1 = np.asarray(p0, float), np.asarray(p1, float); d = unit(np.r_[p1 - p0, 0])[:2]; n = np.array([-d[1], d[0]]); z = self.z
        for c, e, dz in ((self.INK, self.LINE, 0), (col, 0.0, self.STEP)):
            r = w * 0.62 + e; self.flat([tuple(p0 + n * (w / 2 + e)), tuple(p1 + n * (w / 2 + e)), tuple(p1 - n * (w / 2 + e)), tuple(p0 - n * (w / 2 + e))], c, z + dz)
            for p, s in ((p0, -1), (p1, 1)):
                for k in (-1, 1):
                    self.flat(oval(*(p + n * k * w * 0.48 + d * s * w * 0.15), r, n=8), c, z + dz + 0.002)
        self.z = z

    def star(self, x, y, r, col, n=5, k=0.45, turn=90.0, line=None):
        self.shape([(x + (r if i % 2 == 0 else r * k) * math.cos(math.radians(turn) + math.pi * i / n), y + (r if i % 2 == 0 else r * k) * math.sin(math.radians(turn) + math.pi * i / n)) for i in range(2 * n)], col, line)

    def bolt(self, x, y, s, col, flip=1, line=None):
        self.shape([(x + flip * u * s, y + v * s) for u, v in ((-0.10, 0.5), (0.32, 0.5), (0.10, 0.10), (0.36, 0.10), (-0.22, -0.55), (-0.02, -0.08), (-0.30, -0.08))], col, line)

    def mesh(self):
        P = np.concatenate(self.P); m = mf.Mesh(P, np.concatenate(self.I), np.concatenate(self.N), np.zeros((len(P), 2))); m.C[:, :3] = np.float32(np.concatenate(self.C)); return m


# ================================================================================================= the ground, cut
def cross_line(T, A, n, c, sel, eps=1e-4):
    """Cuts triangles T (m, 3, 3) with vertex attributes A (m, 3, k) along the plane n.p = c (n of two numbers: an upright plane in x, z). Only those in sel."""
    d = (T[..., 0] * n[0] + T[..., 2] * n[1] if len(n) == 2 else T @ np.asarray(n, float)) - c; d = np.where(np.abs(d) < eps, 0.0, d); go = sel & (d.min(1) < 0) & (d.max(1) > 0); src = np.arange(len(T))
    if not go.any():
        return T, A, src
    g = np.flatnonzero(go); D = d[g]; s = np.sign(D); two = (s == 0).any(1); lone = np.where(two, np.argmin(np.abs(s), 1), np.argmax(s * -np.sign(s.sum(1, keepdims=True)), 1)); r = np.stack([lone, (lone + 1) % 3, (lone + 2) % 3], 1); k = np.arange(len(g))[:, None]; P, B, D = T[g][k, r], A[g][k, r], D[k, r]

    def mix(i, j, q):
        t = (D[q, i] / (D[q, i] - D[q, j]))[:, None]; return P[q, i] + (P[q, j] - P[q, i]) * t, B[q, i] + (B[q, j] - B[q, i]) * t
    outT, outA, outS = [T[~go]], [A[~go]], [src[~go]]; q = np.flatnonzero(two)
    if len(q):                                                                                # through a corner: two triangles
        p, b = mix(1, 2, q); outT += [np.stack([P[q, 0], P[q, 1], p], 1), np.stack([P[q, 0], p, P[q, 2]], 1)]; outA += [np.stack([B[q, 0], B[q, 1], b], 1), np.stack([B[q, 0], b, B[q, 2]], 1)]; outS += [g[q], g[q]]
    q = np.flatnonzero(~two)
    if len(q):
        p, b = mix(0, 1, q); w, e = mix(0, 2, q); outT += [np.stack([P[q, 0], p, w], 1), np.stack([p, P[q, 1], P[q, 2]], 1), np.stack([p, P[q, 2], w], 1)]; outA += [np.stack([B[q, 0], b, e], 1), np.stack([b, B[q, 1], B[q, 2]], 1), np.stack([b, B[q, 2], e], 1)]; outS += [g[q]] * 3
    return np.concatenate(outT), np.concatenate(outA), np.concatenate(outS)


def seal(T, A, eps=2e-3):
    """A cut that stops at a neighbor leaves a corner in the middle of the neighbor's edge. Splits those neighbors, so that no pixel of sky shines through."""
    for _ in range(3):
        K = np.round(T.reshape(-1, 3) / 1e-3).astype(np.int64); _, inv = np.unique(K, axis=0, return_inverse=True); I = inv.reshape(-1, 3); n = I.max() + 1; e = np.stack([I, np.roll(I, -1, 1)], -1); key = lambda q: q[..., 0] * n + q[..., 1]  # noqa: E731
        open_ = ~np.isin(key(e), key(e[..., ::-1]).ravel()); ti, ci = np.nonzero(open_)
        if not len(ti):
            break
        pts, first = np.unique(e[ti, ci].ravel(), return_index=True); pos = np.stack([T[ti, ci], T[ti, (ci + 1) % 3]], 1).reshape(-1, 3)[first]; order = np.argsort(pos[:, 0]); pos = pos[order]; pts = pts[order]; hit = {}
        for t, c in zip(ti, ci):
            a, b = T[t, c], T[t, (c + 1) % 3]; lo, hi = np.searchsorted(pos[:, 0], [min(a[0], b[0]) - eps, max(a[0], b[0]) + eps]); q = pos[lo:hi]; d = b - a; L2 = d @ d
            if L2 < 1e-8 or hi <= lo:
                continue
            s = (q - a) @ d / L2; off = np.linalg.norm(q - a - s[:, None] * d, axis=1); ok = (s * math.sqrt(L2) > 2 * eps) & ((1 - s) * math.sqrt(L2) > 2 * eps) & (off < eps)
            if ok.any():
                hit.setdefault(t, {})[c] = np.unique(np.round(s[ok], 6))
        if not hit:
            break
        nT, nA, nS = [], [], []; keep = np.ones(len(T), bool)
        for t, rows in hit.items():
            keep[t] = False; P, B = [], []
            for c in range(3):
                P.append(T[t, c]); B.append(A[t, c])
                for s in rows.get(c, ()):
                    P.append(T[t, c] + (T[t, (c + 1) % 3] - T[t, c]) * s); B.append(A[t, c] + (A[t, (c + 1) % 3] - A[t, c]) * s)
            while len(P) > 3:                                                                 # take the best ear, never a flat one
                m = len(P); best = max(range(m), key=lambda k: np.linalg.norm(np.cross(P[k] - P[k - 1], P[(k + 1) % m] - P[k - 1])) / (np.linalg.norm(P[k] - P[k - 1]) ** 2 + np.linalg.norm(P[(k + 1) % m] - P[k]) ** 2 + np.linalg.norm(P[(k + 1) % m] - P[k - 1]) ** 2 + 1e-12)); q = [best - 1, best, (best + 1) % m]; nT.append([P[k] for k in q]); nA.append([B[k] for k in q]); nS.append(t); P.pop(best); B.pop(best)
            nT.append(P); nA.append(B); nS.append(t)
        T, A = np.concatenate([T[keep], np.array(nT)]), np.concatenate([A[keep], np.array(nA)])
    return T, A


def soup(T, N, uv, col, tol=1e-4):
    """Triangles with corner normals, uv and colors -> a Mesh with shared corners."""
    P = T.reshape(-1, 3); K = np.concatenate([np.round(P / 1e-3), np.round(N.reshape(-1, 3) * 50), np.round(uv.reshape(-1, 2) * 4096), np.round(col.reshape(-1, 3) * 255)], 1).astype(np.int64); _, first, inv = np.unique(K, axis=0, return_index=True, return_inverse=True); I = inv.reshape(-1, 3)
    I = I[(I[:, 0] != I[:, 1]) & (I[:, 1] != I[:, 2]) & (I[:, 0] != I[:, 2])]; m = mf.Mesh(P[first], I, N.reshape(-1, 3)[first], uv.reshape(-1, 2)[first]); m.C[:, :3] = np.float32(col.reshape(-1, 3)[first]); f = m.face_normals(); m.I = np.where((f[:, 1] < 0)[:, None], m.I[:, ::-1], m.I).astype(np.int32); return m


# ================================================================================================= the light in steps, the line round a thing
SUNNY = unit([-0.55, 0.62, 0.35])


def toon(m, row=0, light=SUNNY, rows=4, k=1.0, lift=0.0):
    """Puts the light into the uv: across = how much a corner looks at the light, up = which ramp."""
    u = 0.5 + 0.5 * k * (m.N @ np.float32(light)) + lift; m.UV = np.stack([np.clip(u, 0.01, 0.99), np.full(len(u), 1 - (row + 0.5) / rows)], 1).astype(np.float32); return m


def ramp(steps, W=256, H=256):
    """steps: one list per row of [(u where it starts, color)]."""
    a = np.zeros((H, W, 3)); h = H // len(steps); u = (np.arange(W) + 0.5) / W
    for r, st in enumerate(steps):
        c = np.zeros((W, 3))
        for (u0, col) in st:
            k = np.clip((u - u0) * W / 2.0 + 0.5, 0, 1)[:, None]; c = c * (1 - k) + rgb(col) * k
        a[r * h:(r + 1) * h] = c[None]
    return a


def hull(m, w, col="#15102a", away=None):
    """The same body, w bigger and inside out: from anywhere you see it as an ink line round the silhouette."""
    q = m.copy(); key = np.round(q.P / 1e-3).astype(np.int64); _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); inv = inv.reshape(-1); N = np.zeros((len(first), 3)); fn = np.cross(q.P[q.I[:, 1]] - q.P[q.I[:, 0]], q.P[q.I[:, 2]] - q.P[q.I[:, 0]]).astype(float)
    for k in range(3):
        np.add.at(N, inv[q.I[:, k]], fn)
    N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9); P = q.P[first] + N * w; I = inv[q.I][:, ::-1]; I = I[(I[:, 0] != I[:, 1]) & (I[:, 1] != I[:, 2]) & (I[:, 0] != I[:, 2])]; o = mf.Mesh(P, I, -N, np.zeros((len(P), 2))); o.C[:, :3] = np.float32(rgb(col)); return o


def paint_by(m, fn):
    """One flat color per triangle: fn(normal (n, 3), center (n, 3)) -> (n, 3)."""
    N, c = m.face_normals(), m.P[m.I].mean(1); col = np.asarray(fn(N, c), float); P = m.P[m.I].reshape(-1, 3); q = mf.Mesh(P, np.arange(len(P)).reshape(-1, 3), np.repeat(N, 3, 0), np.zeros((len(P), 2))); q.C[:, :3] = np.float32(np.repeat(col, 3, 0)); return weld(q)


def weld(m):
    K = np.concatenate([np.round(m.P / 5e-4), np.round(m.N * 60), np.round(m.UV * 4096), np.round(m.C * 255)], 1).astype(np.int64); _, first, inv = np.unique(K, axis=0, return_index=True, return_inverse=True); q = mf.Mesh(m.P[first], inv.reshape(-1)[m.I], m.N[first], m.UV[first]); q.C[:] = m.C[first]; return q
