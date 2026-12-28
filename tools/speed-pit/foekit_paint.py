"""foekit_paint: print-shop paint on a surface. The atlas is a set of texels; each knows its place P, normal N, zone, part, shade.

Order of printing:   coats (flat colors)  ->  f.under hook (patterns)  ->  drawn shade (dots, solid shadow, highlight, rim, grime)
                     ->  f.over hook (drawings, stitches, decals)  ->  ink (borders, contacts, creases, edges)  ->  scuffs
Colors are '#rrggbb' or 0..1 triples, in screen (gamma) space. Lengths are meters. Masks are arrays 0..1, one value per texel."""
import os
os.environ.setdefault('NUMBA_NUM_THREADS', '4')
import numpy as np
from numba import njit, prange
from scipy.ndimage import distance_transform_edt, gaussian_filter, map_coordinates
from scipy.spatial import cKDTree
from foekit_sdf import spline
from foekit_comic import Comic, path, shaggy, ellipse, star, ribbon

INK = '#0e0a14'
DRAWN = np.array([.22, .84, .50]); DRAWN = DRAWN / np.linalg.norm(DRAWN)                                                          # the light in the drawing


def rgb(c): return np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)], float) / 255 if isinstance(c, str) else np.asarray(c, float)
def mix(a, b, t): return rgb(a) + (rgb(b) - rgb(a)) * t
def hexc(c): return '#%02x%02x%02x' % tuple(int(round(v * 255)) for v in np.clip(rgb(c), 0, 1))
def ss(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def darker(c, k=.55, cool=.35):
    """The shade ink of a color: darker, more saturated, leaning to violet."""
    a = rgb(c); m = a.max(); b = a * k; b = b * (1 + .25 * (b - b.mean()) / max(m, .05)); v = np.array([.62, .42, 1.]) * b.max(); return np.clip(b * (1 - cool * .5) + v * cool * .5 * k, 0, 1)


def lighter(c, k=.55): a = rgb(c); return np.clip(a + (np.array([1, .98, .90]) - a) * k, 0, 1)


class Coat:
    """How one zone is printed.
    color, shade, hi, rim     flat color, color of the drawn shadow, of the highlight, of the bounce light on the lower side (None = off)
    dots, solid, light        strength of the halftone, share of solid shadow, strength of the highlight (0..1)
    line                      ink line width of this zone's borders (1 = normal, 0 = none);  crease: ink in folds
    shine                     game highlight (0 matte .. 1 wet);  glow 0..1 lights by itself;  scuff, grime 0..1 wear
    ao                        how much corners darken"""
    def __init__(self, color, shade=None, hi=None, rim=None, dots=.8, solid=.5, light=.6, line=1., crease=1., shine=0., glow=0., scuff=.2, grime=.3, ao=1.):
        self.color, self.shade, self.hi, self.rim = rgb(color), darker(color) if shade is None else rgb(shade), lighter(color) if hi is None else rgb(hi), None if rim is None else rgb(rim); self.dots, self.solid, self.light, self.line, self.crease, self.shine, self.glow, self.scuff, self.grime, self.ao = dots, solid, light, line, crease, shine, glow, scuff, grime, ao


# ------------------------------------------------------------------------------------------------ raster and noise
@njit(cache=True)
def _raster(uv, F, W, H, tri, bary):
    best = np.full((H, W), 1e9)
    for f in range(len(F)):
        ax, ay, bx, by, cx, cy = uv[F[f, 0], 0], uv[F[f, 0], 1], uv[F[f, 1], 0], uv[F[f, 1], 1], uv[F[f, 2], 0], uv[F[f, 2], 1]; D = (bx - ax) * (cy - ay) - (cx - ax) * (by - ay)
        if abs(D) < 1e-9: continue
        x0, x1 = max(0, int(min(ax, bx, cx) - 1.5)), min(W - 1, int(max(ax, bx, cx) + 1.5)); y0, y1 = max(0, int(min(ay, by, cy) - 1.5)), min(H - 1, int(max(ay, by, cy) + 1.5))
        la, lb, lc = np.hypot(cx - bx, cy - by) / abs(D), np.hypot(ax - cx, ay - cy) / abs(D), np.hypot(bx - ax, by - ay) / abs(D)
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                px, py = x + .5, y + .5; u = ((px - ax) * (cy - ay) - (cx - ax) * (py - ay)) / D; v = ((bx - ax) * (py - ay) - (px - ax) * (by - ay)) / D; w = 1 - u - v
                o = max(-w / la, max(-u / lb, -v / lc))                                                                          # pixels outside the triangle
                if o < 1.2 and o < best[y, x]:
                    if best[y, x] <= 0: continue
                    best[y, x] = max(o, 0.); tri[y, x] = f; w, u, v = max(w, 0.), max(u, 0.), max(v, 0.); s = w + u + v; bary[y, x, 0] = w / s; bary[y, x, 1] = u / s; bary[y, x, 2] = v / s


@njit(cache=True, fastmath=True)
def _h(ix, iy, iz, s):
    n = (ix * 374761393 + iy * 668265263 + iz * 2147483647 + s * 1274126177) & 0xffffffff; n = ((n ^ (n >> 13)) * 1274126177) & 0xffffffff; return ((n ^ (n >> 16)) & 0xffff) / 65535.


@njit(parallel=True, cache=True, fastmath=True)
def _noise(P, octs, seed, out):
    for i in prange(len(P)):
        t, a, tot, x, y, z = 0., 1., 0., P[i, 0] + 100., P[i, 1] + 100., P[i, 2] + 100.
        for o in range(octs):
            ix, iy, iz = int(np.floor(x)), int(np.floor(y)), int(np.floor(z)); fx, fy, fz = x - ix, y - iy, z - iz; fx = fx * fx * (3 - 2 * fx); fy = fy * fy * (3 - 2 * fy); fz = fz * fz * (3 - 2 * fz); s = seed + o * 17; v = 0.
            for k in range(8):
                a0, b0, c0 = k & 1, (k >> 1) & 1, k >> 2; v += _h(ix + a0, iy + b0, iz + c0, s) * (fx if a0 else 1 - fx) * (fy if b0 else 1 - fy) * (fz if c0 else 1 - fz)
            t += v * a; tot += a; a *= .5; x *= 2.03; y *= 2.03; z *= 2.03
        out[i] = t / tot


def noise(P, freq=1., octaves=2, seed=0):
    """Value noise 0..1 at points; freq = blobs per meter."""
    o = np.empty(len(P)); _noise(np.ascontiguousarray(P * freq, np.float64), octaves, seed, o); return o


# ------------------------------------------------------------------------------------------------ the texels of an atlas
class Texels:
    def __init__(self, foe, W, SS):
        self.foe, self.W, self.SS, self.S = foe, W, SS, W * SS; S = self.S; g = foe.geo; tri = np.full((S, S), -1, np.int32); bary = np.zeros((S, S, 3), np.float32); _raster(g['uvp'] * SS, g['F'], S, S, tri, bary); self.idx = np.flatnonzero(tri >= 0); t = tri.ravel()[self.idx]; b = bary.reshape(-1, 3)[self.idx].astype(float); F = g['F'][t]; self.tri = t
        f = lambda a: sum(a[F[:, k]] * b[:, k:k + 1] for k in range(3)); self.P = f(g['V']); self.N = f(g['N']); self.st = f(g['st']); self.part = g['fpart'][t]; self.N /= np.maximum(np.linalg.norm(self.N, axis=1, keepdims=True), 1e-9)       # noqa: E731
        self.x, self.y = (self.idx % S).astype(float), (self.idx // S).astype(float); self.zone = g['fzone'][t].copy(); self.names = list(foe.zonelist); self.texel = 1. / g['ppm'] / SS / g['dens'][self.part]; self.n = len(t)      # texel size in meters, per texel
        self.conc = np.zeros(self.n); self.pen = foe.pen
        for k, p in enumerate(foe.uniq):
            if p.sculpt is None: continue
            m = np.flatnonzero(self.part == k); S_ = p.sculpt; c = m[(self.x[m] % SS == 0) & (self.y[m] % SS == 0)] if SS > 1 else m; Q = S_.snap(self.P[c], 2, S_.res * 2.); G = S_.grad(Q, S_.res * .4); G /= np.maximum(np.linalg.norm(G, axis=1, keepdims=True), 1e-9)
            w = max(self.pen * 1.6, S_.res * .8); cv = -sum(S_(Q + w * s * e) for e in np.eye(3) for s in (-1, 1)) / 6 / w; val = np.c_[Q - self.P[c], G - self.N[c], cv]
            if SS > 1:                                                                                                           # exact at every final texel, blended between them
                H = np.zeros((S // SS, S // SS, 8)); iy, ix = (self.y[c] // SS).astype(int), (self.x[c] // SS).astype(int); H[iy, ix, :7] = val; H[iy, ix, 7] = 1; q = [self.y[m] / SS, self.x[m] / SS]; up = np.stack([map_coordinates(H[..., i], q, order=1, mode='nearest') for i in range(8)], 1); up[:, :7] /= np.maximum(up[:, 7:], 1e-6); up[up[:, 7] < 1e-3] = 0; val = up
            self.P[m] += val[:, :3]; self.N[m] += val[:, 3:6]; self.N[m] /= np.maximum(np.linalg.norm(self.N[m], axis=1, keepdims=True), 1e-9); self.conc[m] = val[:, 6]
            if p.zone is None: zt = np.array([foe.zonelist.index(o[3]) if o[3] != '-' else 0 for o in S_.ops]); self.zone[m] = zt[S_(self.P[m], True)[1]]
        self.rgb = np.zeros((self.n, 3)); self.shine = np.zeros(self.n); self.occ = foe.texel_ao(self); self.lam = self.N @ DRAWN; self.inkw = np.zeros(self.n); self._deco = []

    def fresh(self):
        """The same texels with a clean sheet (for the next skin)."""
        import copy
        t = copy.copy(self); t.rgb, t.shine, t._deco = np.zeros((self.n, 3)), np.zeros(self.n), []; return t

    # ---- masks
    def at(self, *names):
        """Mask of zones or parts by name."""
        z = [i for i, n in enumerate(self.names) if n in names]; p = [i for i, q in enumerate(self.foe.uniq) if q.name in names]; assert z or p, 'no zone or part called %s (zones %s)' % (names, self.names); return (np.isin(self.zone, z) | np.isin(self.part, p)).astype(float)

    def edge(self, d): return np.clip(.5 - d / self.texel, 0, 1)                                                                   # 1 where d (meters) < 0, soft over one texel
    def line(self, d, w): return np.clip(.5 + (w - np.abs(d)) / self.texel, 0, 1)                                                  # a line of half width w where d = 0
    def noise(self, freq, octaves=2, seed=0): return noise(self.P, freq, octaves, seed)

    def along(self, pts, n=80):
        """Coordinates round a curve: meters along it, distance from it, angle round it (0 = up)."""
        q = spline(pts, n); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; _, k = cKDTree(q).query(self.P, workers=4); k = np.clip(k, 1, n - 2); t = q[k + 1] - q[k - 1]; t /= np.linalg.norm(t, axis=1, keepdims=True); d = self.P - q[k]; a = (d * t).sum(1); r = d - t * a[:, None]; up = np.array([0, 1., 0]) - t * t[:, 1:2]; up = np.where(np.linalg.norm(up, axis=1, keepdims=True) < .2, np.array([0, 0, 1.]), up); sd = np.cross(t, up)
        return s[k] + a, np.linalg.norm(r, axis=1), np.arctan2((r * sd).sum(1), (r * up).sum(1))

    # ---- printing
    def fill(self, m, color):
        """Prints a flat color where the mask is 1."""
        self.rgb += (rgb(color) - self.rgb) * np.asarray(m, float)[:, None]; return m

    def tint(self, m, mul): self.rgb *= 1 + (rgb(mul) - 1) * np.asarray(m, float)[:, None]

    def screen(self, tone, pitch=None, deg=45, kind='dot', coord=None):
        """Halftone mask of a tone 0..1. pitch in final texels. kind 'line' with coord = any smooth field in meters gives engraver's lines."""
        p = (pitch or self.foe.pitch) * self.SS; a = np.radians(deg)
        if kind == 'line':
            c = (coord / self.texel if coord is not None else self.x * np.cos(a) + self.y * np.sin(a)) / p; d = np.abs(c - np.floor(c) - .5) * 2; return np.clip(.5 + (tone - (1 - d)) * p * .5, 0, 1) * (tone > .03)
        u, v = (self.x * np.cos(a) + self.y * np.sin(a)) / p, (-self.x * np.sin(a) + self.y * np.cos(a)) / p; r = np.hypot(u - np.floor(u) - .5, v - np.floor(v) - .5); R = np.sqrt(np.clip(tone, 0, 1.05)) * .72; return np.clip(.5 + (R - r) * p, 0, 1) * (tone > .07)

    def dots(self, m, tone, color, pitch=None, deg=45): self.fill(np.asarray(m) * self.screen(np.asarray(tone) * np.ones(self.n), pitch, deg), color)

    def hatch(self, m, tone, color=INK, pitch=5., coord=None, deg=60): self.fill(np.asarray(m) * self.screen(np.asarray(tone) * np.ones(self.n), pitch, deg, 'line', coord), color)

    def bands(self, coord, period, share=.5, wob=0., seed=0, freq=12):
        """Stripes across a coordinate (meters): mask of the colored half. wob = unsteady hand in meters."""
        c = coord + (wob * (self.noise(freq, 2, seed) - .5) * 2 if wob else 0); w = np.mod(c / period, 1.) * period; h = period * share; return self.edge(-np.minimum(w, h - w))

    # ---- strokes: brush lines through space, printed where the surface passes close by
    def stroke(self, pts, w=None, color=INK, taper=(.3, .3), wob=.25, on=None, smooth=True, closed=False, depth=3., tip=.1, seed=None, face=None):
        """Brush line along 3D points lying on or near the surface. w = half width in meters (number or list); taper: shares that thin out at both ends;
        depth: how far off the surface (in widths) it still prints; face: only where the normal looks along this direction."""
        w = self.pen if w is None else w; p = np.asarray(pts, float); wm = float(np.max(w)); L = np.linalg.norm(np.diff(p, axis=0), axis=1).sum(); n = max(4, int(L / max(wm * .3, 1e-5)) + 2); q = spline(p, n, closed) if smooth else np.stack([np.interp(np.linspace(0, 1, n), np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))] / max(L, 1e-9), p[:, i]) for i in range(3)], 1)
        q = self._drop(q, wm * 12); u = np.linspace(0, 1, n); r = np.interp(u, np.linspace(0, 1, np.size(w)), np.ravel(w)); rng = np.random.default_rng(seed if seed is not None else int(abs(p.sum()) * 1e4) % 99991)
        if not closed:
            if taper[0]: r = r * (tip + (1 - tip) * np.clip(u / taper[0], 0, 1) ** .7)
            if taper[1]: r = r * (tip + (1 - tip) * np.clip((1 - u) / taper[1], 0, 1) ** .8)
        k = max(3, int(L / (wm * 9)) + 2); r = r * (1 + wob * np.interp(u, np.linspace(0, 1, k), rng.uniform(-1, 1, k))); self._deco.append((q, r, rgb(color), on, face)); return q

    def _drop(self, q, reach):
        """Moves points onto the nearest painted surface point."""
        if not hasattr(self, '_tree'): st = max(1, self.n // 220000); self._pick = np.arange(0, self.n, st); self._tree = cKDTree(self.P[self._pick])
        d, k = self._tree.query(q, distance_upper_bound=reach, workers=4); ok = np.isfinite(d); o = q.copy(); o[ok] = self.P[self._pick[k[ok]]]; g = np.stack([gaussian_filter(o[:, i] - q[:, i], 2, mode='nearest') for i in range(3)], 1) if len(q) > 8 else o - q; return q + g

    def flush(self):
        """Prints the waiting strokes (in order, grouped by color)."""
        i = 0
        while i < len(self._deco):
            j = i
            while j < len(self._deco) and np.allclose(self._deco[j][2], self._deco[i][2]) and self._deco[j][3] is self._deco[i][3] and self._deco[j][4] is self._deco[i][4]: j += 1
            q = np.concatenate([d[0] for d in self._deco[i:j]]); r = np.concatenate([d[1] for d in self._deco[i:j]]); c, on, face = self._deco[i][2:]; m = self.cover(q, r)
            if on is not None: m = m * (self.at(*([on] if isinstance(on, str) else on)) if not isinstance(on, np.ndarray) else on)
            if face is not None: m = m * (self.N @ np.asarray(face, float) > .15)
            self.fill(m, c); i = j
        self._deco = []

    def cover(self, q, r):
        """Coverage 0..1 of balls of radius r at points q."""
        out = np.zeros(self.n)
        if not len(q): return out
        rm = float(r.max()); R = rm + 1.5 * float(self.texel.max()); lo, hi = q.min(0) - R, q.max(0) + R; m = np.flatnonzero(((self.P > lo) & (self.P < hi)).all(1))
        if not len(m): return out
        d, k = cKDTree(q).query(self.P[m], distance_upper_bound=R, workers=4); ok = np.isfinite(d); rr = np.zeros(len(m)); rr[ok] = r[k[ok]]; out[m[ok]] = np.clip(.5 + (np.maximum(rr[ok], .55 * self.texel[m[ok]] * self.SS) - d[ok]) / self.texel[m[ok]], 0, 1); return out

    def stitch(self, pts, gap=None, length=None, w=None, color='#f4e6c8', back=INK, cross=False, on=None, seed=1, closed=False, slant=.25):
        """A sewn seam: short threads across the line, each on a dark bed. cross = X stitches."""
        w = w or self.pen * .8; gap = gap or w * 7; length = length or w * 8; p = np.asarray(pts, float); L = np.linalg.norm(np.diff(p, axis=0), axis=1).sum(); n = max(2, int(L / gap)); q = self._drop(spline(p, n * 6 + 1, closed), w * 14); d = np.gradient(q, axis=0); d /= np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-9); st = max(1, self.n // 220000); _ = st; _, k = self._tree.query(q); nn = self.N[self._pick[k]]; sd = np.cross(nn, d); rng = np.random.default_rng(seed)
        T = []
        for i in range(3, len(q), 6):
            j = rng.uniform(-.18, .18); a = sd[i] * length / 2 + d[i] * length * (slant + j) / 2; T.append((q[i] - a, q[i] + a))
            if cross: a = sd[i] * length / 2 - d[i] * length * (slant + .35 + j) / 2; T.append((q[i] - a, q[i] + a))
        for a, b in T: self.stroke([a, b], w * 1.9, back, taper=(0, 0), wob=.1, on=on)
        for a, b in T: self.stroke([a, b], w, color, taper=(.1, .1), wob=.15, on=on)
        return q

    def spots(self, count, r, color, on=None, seed=0, squash=1.):
        """Round blots scattered over the surface (freckles, rivets, bullet holes)."""
        rng = np.random.default_rng(seed); m = np.ones(self.n, bool) if on is None else self.at(*([on] if isinstance(on, str) else on)) > .5; c = np.flatnonzero(m); w = self.texel[c] ** 2; k = c[np.searchsorted(np.cumsum(w) / w.sum(), rng.random(count))]; rr = np.broadcast_to(r, 2); q = self.P[k]; self.fill(self.cover(q, rng.uniform(rr[0], rr[-1], count)) * m, color); return q

    def fur(self, on, gap, length, colors=(INK,), w=None, flow=(0, -1, 0), seed=0, curl=.3, open_=.35):
        """Short hair strokes all over a zone, one about every `gap` meters, combed along flow (a vector or f(P) -> vectors), in turn in the colors. Printed in one go."""
        rng = np.random.default_rng(seed); m = self.at(*([on] if isinstance(on, str) else on)) > .5; c = np.flatnonzero(m & (self.occ > open_)); c = rng.permutation(c)[:200000]; _, k = np.unique((self.P[c] / gap).astype(int), axis=0, return_index=True); c = c[k]; P, N = self.P[c], self.N[c]; g = np.asarray(flow(P) if callable(flow) else np.broadcast_to(np.asarray(flow, float), P.shape), float); g = g - N * (g * N).sum(1)[:, None]; l = np.linalg.norm(g, axis=1); ok = l > .25; P, N, g = P[ok], N[ok], g[ok] / l[ok][:, None]
        n = len(P); s = np.cross(N, g) * (curl * rng.choice([-1, 1], n))[:, None]; L = length * rng.uniform(.65, 1.25, n)[:, None]; w = w or self.pen * .42; u = np.linspace(0, 1, max(5, int(length * 1.25 / (w * .7)))); q = P[:, None] + L[:, None] * (g[:, None] * u[None, :, None] + s[:, None] * u[None, :, None] ** 2); q = q - N[:, None] * (L[:, None] * .10 * u[None, :, None] ** 2); r = w * np.minimum(1, .35 + u * 6) * (1 - .8 * u); which = rng.integers(0, len(colors), n); self.flush()
        for i, col in enumerate(colors): e = which == i; self.fill(self.cover(q[e].reshape(-1, 3), np.tile(r, int(e.sum()))) * m, col)

    def decal(self, at, normal, size, draw, up=(0, 1, 0), on=None, depth=None, ppm=6, flip=False, bend=0., back=False):
        """A flat drawing pressed onto the surface. size = width (or (w, h)) in meters; draw(cv) paints on a Comic canvas (see foekit_comic) 100 units wide,
        (0, 0) in the middle, u to the right as you look at it, v up; what it does not touch stays clear. bend wraps it round a curved surface (0..1).
        flip mirrors the drawing. depth = how deep it reaches; on = zone or part names; back: also on surfaces that look away."""
        w, h = (size, size) if np.isscalar(size) else size; n = np.asarray(normal, float); n = n / np.linalg.norm(n); up = np.asarray(up, float); up = up - n * (up @ n); up = up / np.linalg.norm(up); right = np.cross(up, -n); d = self.P - np.asarray(at, float); a, b, c = d @ right, d @ up, d @ n; dp = depth or max(w, h) * .6
        if bend: a = a * (1 + bend * .5 * (a / w * 2) ** 2)
        m = (np.abs(a) < w * .5) & (np.abs(b) < h * .5) & (np.abs(c) < dp)
        if not back: m &= (self.N @ n) > .08
        if on is not None: m &= self.at(*([on] if isinstance(on, str) else on)) > .5
        m = np.flatnonzero(m)
        if not len(m): return
        self.flush(); key = '#010203'; cv = Comic(-50, -50 * h / w, 100, 100 * h / w, ink=INK, ground=key, ppm=ppm, seed=3); draw(cv); k = (cv.rgb == np.array([1, 2, 3], np.uint8)).all(-1) & (cv.ink < 128); col = np.where((cv.ink > 127)[..., None], (rgb(INK) * 255).astype(np.uint8), cv.rgb).astype(float) / 255; al = (~k).astype(float)
        s = float(np.median(self.texel[m])) / w * 100 * ppm * .45; al2 = gaussian_filter(al, s); u = ((a[m] / w * 100) * (-1 if flip else 1) + 50) * ppm - .5; v = (50 * h / w - b[m] / w * 100) * ppm - .5; A = map_coordinates(al2, [v, u], order=1, mode='constant'); C = np.stack([map_coordinates(gaussian_filter(col[..., i] * al, s), [v, u], order=1, mode='constant') for i in range(3)], 1) / np.maximum(A, 1e-3)[:, None]
        A = np.clip(A * 1.02, 0, 1)[:, None]; self.rgb[m] += (np.clip(C, 0, 1) - self.rgb[m]) * A; return m

    # ---- the automatic passes
    def coats(self):
        for i, z in enumerate(self.names):
            m = self.zone == i
            if m.any(): c = self.foe.coat_of(z); self.rgb[m] = c.color; self.shine[m] = c.shine
        self._c = [self.foe.coat_of(z) for z in self.names]

    def par(self, k): return np.array([float(getattr(c, k)) for c in self._c])[self.zone]                                          # a coat number per texel

    def shade(self):
        """The drawn shadow: solid in the depths, dots at its border; highlight and bounce light."""
        col = np.stack([c.color for c in self._c])[self.zone]; sh = np.stack([c.shade for c in self._c])[self.zone]; hi = np.stack([c.hi for c in self._c])[self.zone]; mul = np.clip(sh / np.maximum(col, .06), 0, 1.6); own = np.abs(self.rgb - col).max(1) < .02
        n2 = self.noise(9 / self.foe.size, 2, 5) - .5; occ = np.clip((1 - self.occ) * self.par('ao') - .16, 0, 1) * 1.5; low = np.clip(-self.lam * .55 - .02, 0, 1); tone = np.clip(low + occ + .16 * n2 * (low + occ > .02), 0, 1.2); dk = np.where(own[:, None], sh, np.clip(self.rgb * mul, 0, 1)); f = self.par('dots'); sol = self.par('solid')
        self.tone = tone; m = np.maximum(self.screen(np.clip(tone * 1.25, 0, .86) * np.minimum(1, f * 1.2)), ss(.80, .84, tone + (sol - .5) * .5) * (sol > 0)) * (f > 0); self.rgb += (dk - self.rgb) * m[:, None]
        H = np.array([.30, .78, .55]); H /= np.linalg.norm(H); s = self.N @ H + .05 * n2; g = self.par('light'); a = ss(.955, .965, s) * (g > .45) * (tone < .3); b = self.screen(np.clip((s - .80) * 3.4, 0, .55) * g, None, 45) * (tone < .3); lum = self.rgb.max(1); lt = np.where(own[:, None], hi, self.rgb + (np.array([1, .98, .92]) - self.rgb) * (.12 + .45 * ss(.25, .8, lum))[:, None]); self.rgb += (lt - self.rgb) * np.clip(np.maximum(a * g, b), 0, 1)[:, None]
        for i, c in enumerate(self._c):
            if c.rim is None: continue
            B = np.array([-.62, -.55, -.10]); B /= np.linalg.norm(B); q = np.maximum(self.N @ B, self.N @ (B * (-1, 1, 1))); self.fill((self.zone == i) * ss(.80, .83, q + .10 * n2) * (self.occ > .45), c.rim)
        gr = self.par('grime'); y = self.P[:, 1] / self.foe.size; k = np.clip(gr * (1.0 - y * 3.2) + .5 * gr * (self.noise(5 / self.foe.size, 3, 9) - .55) * 4, 0, 1); self.dots(gr > 0, np.clip(k * .55, 0, .6), np.clip(self.rgb * (.55, .48, .52), 0, 1), deg=20)

    def width(self, P, N=None, k=1.):
        """Hand pressure: line half width at places, heavier on the side away from the light."""
        w = self.pen * k * (.62 + .75 * noise(P, 7 / self.foe.size, 2, 77)); return w if N is None else w * (1 + .55 * np.clip(-(N @ DRAWN), -.4, 1))

    def inkwork(self):
        """Zone borders, contacts between parts, edges of hard pieces, creases."""
        self.flush(); g = self.foe.geo; ln = self.par('line'); m = np.zeros(self.n)
        if len(g['border']): q = g['border']; m = np.maximum(m, self.cover(q, self.width(q)))
        if len(g['edges']): q = g['edges']; m = np.maximum(m, self.cover(q[:, :3], self.width(q[:, :3], k=.62) * q[:, 3]))
        for k, (pts, own) in enumerate(self.foe.contact_points()):
            sel = np.flatnonzero(self.part == k)
            if not len(pts) or not len(sel): continue
            R = self.pen * 1.7 * own; d, _ = cKDTree(pts).query(self.P[sel], distance_upper_bound=R * 1.6 + 2 * self.texel[sel].max(), workers=4); ok = np.isfinite(d); s = sel[ok]; w = np.maximum(self.width(self.P[s], self.N[s], 1.15 * own), .8 * self.texel[s] * self.SS); m[s] = np.maximum(m[s], np.clip(.5 + (w - d[ok]) / self.texel[s], 0, 1))
        cr = self.par('crease'); th = .115 + .10 * (self.noise(8 / self.foe.size, 2, 31) - .5); m = np.maximum(m, ss(th, th + .035, self.conc) * (cr > 0) * np.minimum(cr, 1)); self.inkm = m * (ln > 0); self.fill(self.inkm * np.clip(ln, 0, 1), INK); self.shine *= 1 - .7 * self.inkm

    def wear(self):
        """Scuffs: chips on raised edges and where things rub, and dry brush."""
        s = self.par('scuff'); k = self.noise(30 / self.foe.size, 3, 40); e = np.clip(-self.conc * 3.2, 0, .32); m = ss(.80, .84, k + e + (s - .5) * .22) * (s > 0) * (self.inkm < .5); self.rgb += ((self.rgb * .35 + .62 * np.array([1, .96, .88])) - self.rgb) * (m * .75)[:, None]

    # ---- picture
    def image(self):
        S, W, SS = self.S, self.W, self.SS; a = np.zeros((S * S, 4), np.float32); a[self.idx, :3] = np.clip(self.rgb, 0, 1); a[self.idx, 3] = np.clip(self.shine, 0, 1); w = np.zeros(S * S, np.float32); w[self.idx] = 1; a = a.reshape(S, S, 4); w = w.reshape(S, S)
        if SS > 1: q = lambda z: z.reshape(W, SS, W, SS, -1).sum((1, 3)); a = q(a * w[..., None]); w = q(w)[..., 0]                    # noqa: E731
        a = a / np.maximum(w, 1e-6)[..., None]; iy, ix = distance_transform_edt(w <= 0, return_distances=False, return_indices=True); a = a[iy, ix]; self.used = float((w > 0).mean()); return np.clip(np.round(a[::-1] * 255), 0, 255).astype(np.uint8)
