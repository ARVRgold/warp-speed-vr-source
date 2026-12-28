"""MIDNIGHT MONSTERS drawing kit (0.3.1): a comic inker in code.

`Comic` is one side of a gun as a flat poster in model millimetres: u = z (toward the muzzle), v = y (up). An art file draws on it; the
painter (monster_paint.py) wraps it over the real mesh. Two plates, as in print: a color plate and an ink plate on top. All shapes come from
code; no images, fonts or letters.

The five calls that make most of a drawing:
    cv.shape(points, fill, tone=.., rim=..)   closed form: brush contour (heavy on the shadow side), halftone that follows the form, hot rim
    cv.brush(path, width)                     one ink (or colored) stroke with pressure
    cv.inside(mask): ...                      everything drawn inside stays inside (stripes on a body)
    cv.at((z, y), scale, degrees, flip): ...  draw in local coordinates and place it
    shaggy(points, ...)                       turns a smooth outline into fur
Points may carry a third value 1 = sharp corner. Every call returns a mask you can reuse.
"""
from contextlib import contextmanager
import numpy as np
from PIL import Image, ImageDraw
from scipy.interpolate import CubicSpline
from scipy.ndimage import distance_transform_edt, gaussian_filter, zoom

LIGHT = np.array([-.45, .72, .53])          # from the upper rear, toward the viewer
MIN_LINE = .5                               # half width (mm) no ink line goes under: thinner lines shimmer in the headset


# ------------------------------------------------------------------------------------------------ curves
def rgb(c): return tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)) if isinstance(c, str) else tuple(int(v) for v in c)


def blend(a, b, t): a, b = np.array(rgb(a), float), np.array(rgb(b), float); return tuple(int(v) for v in a + (b - a) * t)


def _spline(p, closed, step):
    p = np.asarray(p, float)
    if len(p) < 3 and not closed:
        n = max(2, int(np.linalg.norm(p[-1] - p[0]) / step)); return p[0] + np.linspace(0, 1, n)[:, None] * (p[-1] - p[0])
    if closed: p = np.vstack([p, p[:1]])
    d = np.linalg.norm(np.diff(p, axis=0), axis=1); keep = np.r_[True, d > 1e-6]; p = p[keep]; d = np.linalg.norm(np.diff(p, axis=0), axis=1); s = np.r_[0, np.cumsum(np.sqrt(d))]
    n = max(8, int(d.sum() / step)); return CubicSpline(s, p, axis=0, bc_type='periodic' if closed else 'natural')(np.linspace(0, s[-1], n))


def path(points, closed=False, step=.8):
    """Smooth curve through the points; a third value of 1 makes a sharp corner there."""
    q = [tuple(p) for p in points]; corner = [len(p) > 2 and p[2] == 1 for p in q]; p = np.array([x[:2] for x in q], float)
    if not any(corner): return _spline(p, closed, step)
    if closed:
        k = corner.index(True); p = np.roll(p, -k, 0); corner = corner[k:] + corner[:k]; p = np.vstack([p, p[:1]]); corner = corner + [True]
    out = []; a = 0
    for i in range(1, len(p)):
        if corner[i] or i == len(p) - 1: out.append(_spline(p[a:i + 1], False, step)); a = i
    return np.vstack(out)


def resample(p, step):
    p = np.asarray(p, float); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; n = max(2, int(round(s[-1] / step)) + 1); t = np.linspace(0, s[-1], n)
    return np.stack([np.interp(t, s, p[:, 0]), np.interp(t, s, p[:, 1])], 1)


def normals(p, closed=False):
    t = np.roll(p, -1, 0) - np.roll(p, 1, 0) if closed else np.gradient(p, axis=0); n = np.stack([-t[:, 1], t[:, 0]], 1); return n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)


def area(p): return .5 * np.sum(p[:, 0] * np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1) * p[:, 1])


def shaggy(points, tuft=7.0, pitch=8.0, lean=.5, seed=0, closed=True, where=None, jitter=.45):
    """Fur: a smooth outline broken into curved tufts. lean leans the tips along the path (+ forward, - back); where(u, v, nu, nv) -> 0..1 scales them."""
    p = path(points, closed, .5); rng = np.random.default_rng(seed)
    if closed and area(p) < 0: p = p[::-1]
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; n = -normals(p, closed); cuts = [0.0]
    while cuts[-1] < s[-1] - pitch * .6: cuts.append(cuts[-1] + pitch * (1 + jitter * (rng.random() * 2 - 1)))
    cuts[-1] = s[-1]; at = lambda x, a: np.array([np.interp(x, s, a[:, 0]), np.interp(x, s, a[:, 1])]); out = []                 # noqa: E731
    for a, b in zip(cuts[:-1], cuts[1:]):
        A, B = at(a, p), at(b, p); m = (a + b) / 2; nn = at(m, n); q = at(m, p); k = 1.0 if where is None else float(where(q[0], q[1], nn[0], nn[1])); L = tuft * k * (1 + jitter * (rng.random() * 1.6 - .8)); d = B - A
        tip = (A + B) / 2 + nn * L + d * lean * (1 + .4 * rng.random()); t = np.linspace(0, 1, 7)[:, None]
        if L < .6: out.append(np.stack([np.interp(np.linspace(a, b, 5)[:-1], s, p[:, 0]), np.interp(np.linspace(a, b, 5)[:-1], s, p[:, 1])], 1)); continue
        c1 = A + nn * L * .25 + d * (.45 if lean > 0 else .12); c2 = B + nn * L * .30 - d * (.12 if lean > 0 else .45)
        out += [((1 - t) ** 2 * A + 2 * (1 - t) * t * c1 + t * t * tip)[:-1], ((1 - t) ** 2 * tip + 2 * (1 - t) * t * c2 + t * t * B)[:-1]]
    return np.vstack(out)


def horn(base, tip, width, bend=0.0, n=26, power=.8):
    """Outline of a claw, tooth, horn or spike: `width` at the base, a point at the tip, bowed sideways by `bend` mm."""
    a, b = np.asarray(base, float), np.asarray(tip, float); d = b - a; L = np.linalg.norm(d); nn = np.array([-d[1], d[0]]) / L; t = np.linspace(0, 1, n)[:, None]; c = (a + b) / 2 + nn * bend * 2
    mid = (1 - t) ** 2 * a + 2 * (1 - t) * t * c + t * t * b; w = width / 2 * (1 - t) ** power; m = normals(mid); return np.vstack([mid + m * w, (mid - m * w)[::-1]])


def ribbon(p, w):
    """Closed outline of a band along a path; w = half width (number or values spread along it)."""
    p = np.asarray(p, float); w = np.interp(np.linspace(0, 1, len(p)), np.linspace(0, 1, np.size(w)), np.ravel(w))[:, None]; m = normals(p); return np.vstack([p + m * w, (p - m * w)[::-1]])


def ellipse(c, a, b=None, deg=0, n=70):
    t = np.linspace(0, 2 * np.pi, n, endpoint=False); b = a if b is None else b; r = np.radians(deg); x, y = a * np.cos(t), b * np.sin(t); return np.stack([c[0] + x * np.cos(r) - y * np.sin(r), c[1] + x * np.sin(r) + y * np.cos(r)], 1)


def star(c, r0, r1, n, seed=0, deg=0, jitter=.25, squash=1.0):
    """Impact burst."""
    rng = np.random.default_rng(seed); out = []
    for i in range(n):
        for k, r in ((0, r1), (.5, r0)): a = np.radians(deg) + 2 * np.pi * (i + k + (rng.random() - .5) * jitter) / n; q = r * (1 + jitter * (rng.random() - .5) * 1.6); out.append((c[0] + q * np.cos(a), c[1] + q * np.sin(a) * squash))
    return np.array(out)


# ------------------------------------------------------------------------------------------------ canvas
class Mask:
    """A boolean crop of the canvas: rows y0.., columns x0.. ."""
    def __init__(self, y0, x0, m): self.y0, self.x0, self.m = y0, x0, m

    @property
    def sl(self): return slice(self.y0, self.y0 + self.m.shape[0]), slice(self.x0, self.x0 + self.m.shape[1])


class Comic:
    def __init__(self, u0, v0, w, h, ink='#0b0910', ground='#0b0910', ppm=8, seed=1):
        self.u0, self.v0, self.w, self.h, self.k = float(u0), float(v0), float(w), float(h), float(ppm); self.H, self.W = int(round(h * ppm)), int(round(w * ppm)); self.inkcol = rgb(ink); self.rng = np.random.default_rng(seed)
        self.rgb = np.empty((self.H, self.W, 3), np.uint8); self.rgb[:] = rgb(ground); self.ink = np.zeros((self.H, self.W), np.uint8); self.flake = np.zeros((self.H, self.W), np.uint8); self.lift = np.zeros((self.H, self.W), np.uint8)
        self.clips = []; self.T = [(np.eye(2), np.zeros(2), 1.0)]; self.pitch = 2.6; self.light = LIGHT / np.linalg.norm(LIGHT)

    # -- placement
    @contextmanager
    def at(self, origin, scale=1.0, deg=0.0, flip=False):
        """Local coordinates: what is drawn inside is scaled, turned (counterclockwise) and mirrored (flip) about its (0, 0), then put at origin."""
        r = np.radians(deg); M = np.array([[np.cos(r), -np.sin(r)], [np.sin(r), np.cos(r)]]) @ np.diag([-1.0 if flip else 1.0, 1.0]) * scale; A, b, s = self.T[-1]
        self.T.append((A @ M, A @ np.asarray(origin, float) + b, s * scale))
        try: yield self
        finally: self.T.pop()

    def world(self, p): A, b, _ = self.T[-1]; return np.asarray(p, float)[..., :2] @ A.T + b

    @property
    def scale(self): return self.T[-1][2]

    @contextmanager
    def inside(self, *masks):
        """Clips everything drawn in the block to these masks."""
        self.clips += list(masks)
        try: yield self
        finally: del self.clips[len(self.clips) - len(masks):]

    @contextmanager
    def outside(self, *masks):
        self.clips += [(m,) for m in masks]
        try: yield self
        finally: del self.clips[len(self.clips) - len(masks):]

    # -- masks
    def _px(self, p): return np.stack([(p[..., 0] - self.u0) * self.k, (self.v0 + self.h - p[..., 1]) * self.k], -1)

    def _box(self, q, pad=2):
        x0, y0 = np.floor(q.min(0) - pad).astype(int); x1, y1 = np.ceil(q.max(0) + pad).astype(int); x0, x1 = np.clip([x0, x1], 0, self.W); y0, y1 = np.clip([y0, y1], 0, self.H); return y0, x0, max(0, y1 - y0), max(0, x1 - x0)

    def _clip(self, M):
        for c in self.clips:
            inv = isinstance(c, tuple); c = c[0] if inv else c; a = np.zeros(M.m.shape, bool); y0, x0 = max(M.y0, c.y0), max(M.x0, c.x0); y1, x1 = min(M.y0 + M.m.shape[0], c.y0 + c.m.shape[0]), min(M.x0 + M.m.shape[1], c.x0 + c.m.shape[1])
            if y1 > y0 and x1 > x0: a[y0 - M.y0:y1 - M.y0, x0 - M.x0:x1 - M.x0] = c.m[y0 - c.y0:y1 - c.y0, x0 - c.x0:x1 - c.x0]
            M = Mask(M.y0, M.x0, M.m & (~a if inv else a))
        return M

    def mask(self, pts, world=False):
        """Mask of a closed outline (already smooth: pass path(...) or points of a helper)."""
        q = self._px(np.asarray(pts, float) if world else self.world(pts)); y0, x0, h, w = self._box(q)
        if h == 0 or w == 0: return Mask(0, 0, np.zeros((0, 0), bool))
        im = Image.new('L', (w, h)); ImageDraw.Draw(im).polygon([tuple(a) for a in q - (x0, y0)], fill=1); return Mask(y0, x0, np.asarray(im, bool))

    def union(self, *ms):
        ms = [m for m in ms if m.m.size]; y0, x0 = min(m.y0 for m in ms), min(m.x0 for m in ms); y1, x1 = max(m.y0 + m.m.shape[0] for m in ms), max(m.x0 + m.m.shape[1] for m in ms); a = np.zeros((y1 - y0, x1 - x0), bool)
        for m in ms: a[m.y0 - y0:m.y0 - y0 + m.m.shape[0], m.x0 - x0:m.x0 - x0 + m.m.shape[1]] |= m.m
        return Mask(y0, x0, a)

    def all(self): return Mask(0, 0, np.ones((self.H, self.W), bool))

    def rect(self, z0, z1, y0, y1): return self.mask(np.array([(z0, y0), (z1, y0), (z1, y1), (z0, y1)], float), world=True)

    def _track(self, p, r):
        """Mask of a stroke with half widths r (px) along world points p."""
        q = self._px(p); y0, x0, h, w = self._box(q, float(r.max()) + 2)
        if h == 0 or w == 0: return Mask(0, 0, np.zeros((0, 0), bool))
        im = Image.new('L', (w, h)); d = ImageDraw.Draw(im); q = q - (x0, y0); n = normals(q); L, R = q + n * r[:, None], q - n * r[:, None]
        for i in range(len(q)):
            if r[i] > 1: d.ellipse([q[i, 0] - r[i], q[i, 1] - r[i], q[i, 0] + r[i], q[i, 1] + r[i]], fill=1)
            if i: d.polygon([tuple(L[i - 1]), tuple(L[i]), tuple(R[i]), tuple(R[i - 1])], fill=1)
        return Mask(y0, x0, np.asarray(im, bool))

    # -- plates
    def put(self, M, color=None, flake=0, lift=1):
        """Fills a mask: a color on the color plate (and takes the ink off there), or ink when color is None."""
        M = self._clip(M)
        if not M.m.size: return M
        s = M.sl; m = M.m
        if color is None: self.ink[s][m] = 255; self.lift[s][m] = 255
        else: self.rgb[s][m] = rgb(color); self.ink[s][m] = 0; self.flake[s][m] = int(255 * flake); self.lift[s][m] = 110 * lift
        return M

    def fill(self, points, color, flake=0, closed_path=True): return self.put(self.mask(path(points, True) if closed_path else points), color, flake)

    def _uv(self, M):
        h, w = M.m.shape; return self.u0 + (M.x0 + np.arange(w)[None] + .5) / self.k, self.v0 + self.h - (M.y0 + np.arange(h)[:, None] + .5) / self.k

    def screen(self, M, tone, color=None, pitch=None, deg=38.0, kind='dot'):
        """Halftone: prints `color` (None = ink) at local coverage `tone` (0..1, a number, an array of the mask's shape, or f(u, v)). kind dot or line."""
        M = self._clip(M)
        if not M.m.size: return M
        u, v = self._uv(M); t = tone(u, v) if callable(tone) else tone; p = (pitch or self.pitch); a = np.radians(deg); x, y = (u * np.cos(a) + v * np.sin(a)) * 2 * np.pi / p, (-u * np.sin(a) + v * np.cos(a)) * 2 * np.pi / p
        c = .5 + .25 * (np.cos(x) + np.cos(y)) if kind == 'dot' else .5 + .5 * np.cos(x); lim = np.where(np.asarray(t) < .06, -1, t) if kind == 'dot' else t
        on = Mask(M.y0, M.x0, M.m & (np.broadcast_to(1 - c, M.m.shape) < lim)) if kind == 'dot' else Mask(M.y0, M.x0, M.m & (np.broadcast_to(c, M.m.shape) < lim))
        s = on.sl
        if color is None: self.ink[s][on.m] = 255
        else: self.rgb[s][on.m] = rgb(color); self.ink[s][on.m] = 0
        return on

    # -- strokes
    def brush(self, pts, w=1.2, color=None, taper=(.3, .45), wob=.12, smooth=True, flake=0, tip=.12):
        """A stroke with pressure: half width w (number or values along it), thinning to a point over the first/last fractions `taper`."""
        p = resample(self.world(path(pts) if smooth else np.asarray(pts, float)), .7); n = len(p); t = np.linspace(0, 1, n); ww = np.interp(t, np.linspace(0, 1, np.size(w)), np.ravel(w)) * self.scale
        e = np.ones(n); a, b = taper
        if a > 0: e = np.minimum(e, tip + (1 - tip) * np.clip(t / a, 0, 1) ** .7)
        if b > 0: e = np.minimum(e, tip + (1 - tip) * np.clip((1 - t) / b, 0, 1) ** .8)
        nz = gaussian_filter(self.rng.standard_normal(n + 24), 4)[12:-12] * 3.2; r = np.maximum(ww * e * (1 + wob * nz), .16) * self.k; return self.put(self._track(p, r), color, flake)

    def contour(self, P, line, wob=.22, heavy=1.0):
        """The brush line round a closed outline (world points): heavy on the shadow side, thin where the light falls."""
        p = resample(np.vstack([P, P[:1]]), .6); n = normals(p, False); n = n if area(P) < 0 else -n; f = np.clip(-(n @ (self.light[:2] / np.linalg.norm(self.light[:2]))), -1, 1); f = gaussian_filter(f, 3, mode='wrap')
        nz = gaussian_filter(self.rng.standard_normal(len(p)), 6, mode='wrap') * 4; r = line * self.scale * (.62 + .62 * heavy * np.clip(f, 0, 1) + .12 * f) * (1 + wob * nz * .5); return self._track(p, np.maximum(r, min(MIN_LINE, line)) * self.k)

    # -- forms
    def form(self, M, R):
        """Soft inflated normal of a mask: (nx, ny, nz, depth mm). R = how far in from the edge the form rounds over."""
        f = max(1, int(self.k / 3)); m = M.m[::f, ::f]; pad = 2; D = distance_transform_edt(np.pad(m, pad))[pad:-pad, pad:-pad] * f / self.k; x = np.clip(D / R, 0, 1); h = np.sqrt(np.maximum(0, 1 - (1 - x) ** 2)) * R; h = gaussian_filter(h, max(.6, R * .10 * self.k / f)); gy, gx = np.gradient(h, f / self.k)
        q = np.sqrt(gx * gx + gy * gy + 1); up = lambda a: _grow(a / q if a is not D else a, M.m.shape, f)                                    # noqa: E731
        return up(-gx), up(gy), _grow(1 / q, M.m.shape, f), _grow(D, M.m.shape, f)

    def shape(self, pts, fill, line=1.5, tone=None, depth=.5, R=None, hi=None, rim=None, rimw=2.2, flake=0, feather=0.0, smooth=True, pitch=None, wob=.22, deep=None, heavy=1.0, solid=None, drop=None):
        """A closed inked form. tone: halftone color of the shaded side (depth 0..1 = how far the shade reaches); deep: solid color of the darkest
        part; feather: length (mm) of tapering ink strokes combed in from the shadow edge; hi: highlight color; rim: hot light along the edge that
        faces away from the main light (smooth forms only); drop: (color, du, dv) a hard color shadow behind the form; R: roundness (mm)."""
        P = self.world(path(pts, True) if smooth else np.asarray(pts, float)); M = self.mask(P, world=True)
        if not M.m.size or not M.m.any(): return M
        if drop is not None: q = P + np.array(drop[1:]) * self.scale; self.put(self.mask(q, world=True), drop[0]); self.put(self.contour(q, line * .8, wob, 1.0), drop[0])
        if line: self.put(self.contour(P, line, wob, heavy))
        self.put(M, fill, flake)
        if tone is not None or hi is not None or rim is not None or deep is not None or solid is not None:
            box = min(np.ptp(P[:, 0]), np.ptp(P[:, 1])); nx, ny, nz, D = self.form(M, R * self.scale if R else max(3.0, box * .38)); L = self.light; lit = nx * L[0] + ny * L[1] + nz * L[2]
            if tone is not None: a = L[2] + .25 - (1 - depth) * .55; self.screen(M, np.clip((a - lit) / .62, 0, .93), tone, pitch)
            if deep is not None: a = L[2] - .35 - (1 - depth) * .5; self.put(Mask(M.y0, M.x0, M.m & (lit < a)), deep, flake)
            if solid is not None: a = L[2] - .55 - (1 - depth) * .4; self.put(Mask(M.y0, M.x0, M.m & (lit < a)))
            if hi is not None: self.put(Mask(M.y0, M.x0, M.m & (lit > .93) & (D > 1.2 * self.scale)), hi, 0)
            if rim is not None: r = -(nx * L[0] + ny * L[1]) / np.linalg.norm(L[:2]); self.put(Mask(M.y0, M.x0, M.m & (r > .42) & (D < rimw * self.scale * np.clip((r - .35) * 2.4, 0, 1)) & (D > .1)), rim, 0)
        if feather: self.feather(P, M, feather * self.scale)
        return M

    def feather(self, P, M, length, pitch=2.7, color=None, side=None, power=.7, thick=.46):
        """Ink combed in from the edge that faces `side` (default: away from the light): thick at the outline, drawn out to points."""
        f = max(1, int(self.k / 5)); p = resample(np.vstack([P, P[:1]]), .5); q = (self._px(p) - (M.x0, M.y0)) / f; h, w = M.m[::f, ::f].shape; im = np.full((h, w), -1, np.int32); x, y = q[:, 0].astype(int), q[:, 1].astype(int); ok = (x >= 0) & (y >= 0) & (x < w) & (y < h)
        if not ok.any(): return
        im[y[ok], x[ok]] = np.flatnonzero(ok); D, (iy, ix) = distance_transform_edt(im < 0, return_indices=True); near = im[iy, ix]; D = D * f / self.k
        n = normals(p); n = n if area(P) < 0 else -n; d = -self.light[:2] if side is None else np.asarray(side, float); d = d / np.linalg.norm(d); face = np.clip(gaussian_filter(n @ d, 6, mode='wrap'), 0, 1) ** power; s = np.arange(len(p)) * .5 / pitch
        jit = self.rng.random(int(s[-1]) + 3); cell = np.floor(s).astype(int); L = length * face * (.45 + .75 * jit[cell]); fr = np.abs(s - cell - .5 + .18 * (jit[cell + 1] - .5)); on = (L[near] > 1.2) & (fr[near] < thick * np.clip(1 - D / np.maximum(L[near], .1), 0, 1) ** .75 + .0)
        on = np.kron(on, np.ones((f, f), bool)) if f > 1 else on; on = on[:M.m.shape[0], :M.m.shape[1]]; on = np.pad(on, ((0, M.m.shape[0] - on.shape[0]), (0, M.m.shape[1] - on.shape[1]))); self.put(Mask(M.y0, M.x0, M.m & on), color)

    # -- props
    def tooth(self, base, tip, width, bend=0, fill='#fff3d6', tone='#c9a05a', line=1.0, gum=None): return self.shape(horn(base, tip, width, bend), fill, line, tone=tone, depth=.35, R=width * .5, smooth=False, pitch=2.0)

    def claw(self, base, tip, width, bend=4, fill='#fff3d6', tone='#d08a3a', line=1.3, hi='#ffffff'):
        M = self.shape(horn(base, tip, width, bend, power=.7), fill, line, tone=tone, depth=.5, R=width * .45, smooth=False); return M

    def stripe(self, a, b, w, bend=0, color=None, wob=.2, n=3):
        """Tiger stripe: a fat brush mark pointed at both ends."""
        a, b = np.asarray(a, float), np.asarray(b, float); d = b - a; nn = np.array([-d[1], d[0]]) / max(np.linalg.norm(d), 1e-6); return self.brush([a, (a + b) / 2 + nn * bend, b], [w * .7, w, w * .75], color, taper=(.42, .5), wob=wob, tip=.02)

    def rays(self, c, r0, r1, n, w, color=None, a0=0, a1=360, seed=0, jitter=.5):
        """Speed or shock lines out of a point: fat at the far end."""
        rng = np.random.default_rng(seed)
        for i in range(n):
            a = np.radians(a0 + (a1 - a0) * (i + .5 + jitter * (rng.random() - .5)) / n); d = np.array([np.cos(a), np.sin(a)]); s = r0 * (1 + .35 * rng.random()); ww = w * (.5 + .9 * rng.random()) * r1 * np.pi / 180; m = np.array([-d[1], d[0]])
            self.put(self.mask(np.array([np.asarray(c) + d * s, np.asarray(c) + d * r1 + m * ww, np.asarray(c) + d * r1 - m * ww])), color)

    def speed(self, z0, z1, y0, y1, n, w=1.4, color=None, slant=0.0, seed=0, taper=(.05, .9)):
        """Long horizontal speed lines in a box; slant = rise over the full length (mm)."""
        rng = np.random.default_rng(seed)
        for i in range(n):
            y = y0 + (y1 - y0) * (i + .2 + .6 * rng.random()) / n; a = z0 + (z1 - z0) * .45 * rng.random() ** 1.6; b = z1 - (z1 - z0) * .3 * rng.random(); self.brush([(a, y), ((a + b) / 2, y + slant * .5), (b, y + slant)], w * (.5 + .9 * rng.random()), color, taper=taper, wob=.05)

    def krackle(self, pts, r, color=None, seed=0, n=None):
        """Clusters of round energy dots along a path."""
        rng = np.random.default_rng(seed); p = resample(path(pts), r * .8)
        for q in p:
            for _ in range(2): self.put(self.mask(ellipse(q + rng.normal(0, r * .9, 2), r * (.25 + .85 * rng.random() ** 1.4))), color)

    def stitches(self, pts, gap=6, L=5, w=.9, color=None):
        p = resample(path(pts), gap); n = normals(p)
        for i, (q, m) in enumerate(zip(p, n)): self.brush([q - m * L / 2 + n[i][::-1] * .6, q + m * L / 2], w, color, taper=(.15, .15), smooth=False)

    # -- coats: patterns that fill a mask
    def fur(self, M, direction, length=9, w=.9, pitch=7, color=None, seed=0, density=1.0, curl=.25):
        """Tapering hair strokes over a mask. direction: degrees, or f(u, v) -> degrees."""
        rng = np.random.default_rng(seed); h, k = M.m.shape; u, v = self._uv(M); step = pitch
        with self.inside(M):
            for vv in np.arange(v.min(), v.max(), step):
                for uu in np.arange(u.min(), u.max(), step):
                    a, b = uu + rng.random() * step, vv + rng.random() * step; i, j = int((self.v0 + self.h - b) * self.k) - M.y0, int((a - self.u0) * self.k) - M.x0
                    if rng.random() > density or not (0 <= i < h and 0 <= j < k) or not M.m[i, j]: continue
                    t = np.radians((direction(a, b) if callable(direction) else direction) + rng.normal(0, 9)); d = np.array([np.cos(t), np.sin(t)]); L = length * (.6 + .8 * rng.random()); m = np.array([-d[1], d[0]]) * L * curl * rng.choice([-1, 1]); A = np.array([a, b])
                    p = np.array([A, A + d * L * .5 + m * .5, A + d * L]); T = self.T; self.T = [(np.eye(2), np.zeros(2), 1.0)]; self.brush(p, w * (.7 + .6 * rng.random()), color, taper=(.12, .85), wob=.05); self.T = T

    def scales(self, M, size=8, fill=None, tone=None, line=.9, rim=None, deg=0, seed=0):
        """Overlapping scales: rows of arcs. fill: None keeps the ground, a color, or f(u, v, random) -> color."""
        M = self._clip(M); u, v = self._uv(M); a = np.radians(deg); U, V = (u * np.cos(a) + v * np.sin(a)) / size, (-u * np.sin(a) + v * np.cos(a)) / (size * .52); rng = np.random.default_rng(seed); lut = rng.random(4096); best = None
        U, V = np.broadcast_to(U, M.m.shape), np.broadcast_to(V, M.m.shape); r0 = np.floor(V); col = np.zeros(M.m.shape + (3,), np.uint8); edge = np.full(M.m.shape, 9.0, np.float32); dy = np.zeros(M.m.shape, np.float32); done = np.zeros(M.m.shape, bool); rid = np.zeros(M.m.shape, np.float32)
        for dr in (1, 0, -1, -2):                                              # nearer rows cover the ones behind them
            row = r0 + dr; off = np.mod(row, 2) * .5; c = np.round(U - off) + off; x, y = (U - c) * 2, (V - row) * .52 * 2 - .6; d = np.sqrt(x * x + np.where(y > 0, y * .0 + y * y * .3, y * y)); hit = (d < 1.12) & ~done; edge[hit] = (1.12 - d[hit]) * size / 2; dy[hit] = y[hit]; rid[hit] = lut[((c[hit] * 2 * 131 + row[hit] * 977).astype(int)) % 4096]; done |= hit
        if fill is not None:
            if callable(fill): q = fill(np.broadcast_to(u, M.m.shape)[M.m], np.broadcast_to(v, M.m.shape)[M.m], rid[M.m]); self.rgb[M.sl][M.m] = q
            else: self.rgb[M.sl][M.m] = rgb(fill)
            self.ink[M.sl][M.m] = 0
        if tone is not None: self.screen(M, np.clip(.62 - .75 * (edge / (size * .5)) * (dy < 0) - .5 * (dy < -.4) + .35 * (dy > -.1), 0, .85), tone)
        if rim is not None: self.put(Mask(M.y0, M.x0, M.m & (edge < line + 1.1) & (edge > line * .7) & (dy < -.2)), rim)
        self.put(Mask(M.y0, M.x0, M.m & (edge < line))); return M

    def flames(self, z0, z1, y, height, color, tone=None, line=1.2, n=9, seed=0, lean=.5, core=None):
        """A row of flame tongues rising from the line y."""
        rng = np.random.default_rng(seed); w = (z1 - z0) / n; top = []
        for i in range(n):
            a = z0 + i * w; H = height * (.55 + .6 * rng.random()); tip = a + w * (.5 + lean); top += [(a, y, 1), (a + w * .12, y + H * .45), (tip, y + H, 1), (a + w * .82, y + H * .38)]
        out = path([(z0, y - height * .4, 1)] + top + [(z1, y, 1), (z1, y - height * .4, 1)], True); M = self.shape(out, color, line, tone=tone, depth=.4, smooth=False)
        if core is not None:
            with self.inside(M): self.put(self.mask(np.stack([out[:, 0] - lean * 2, y + (out[:, 1] - y) * .55], 1)), core)
        return M

    def tentacle(self, pts, w, fill, tone=None, rim=None, suckers=None, line=1.5, flake=0, side=1):
        p = resample(path(pts), 1.0); ww = np.interp(np.linspace(0, 1, len(p)), np.linspace(0, 1, np.size(w)), np.ravel(w)); M = self.shape(ribbon(p, ww), fill, line, tone=tone, rim=rim, R=float(np.max(ww)), smooth=False, flake=flake)
        if suckers is not None:
            n = normals(p) * side; s = 3.0
            with self.inside(M):
                while s < len(p) - 4:
                    i = int(s); r = ww[i] * .34
                    if r > .8: q = p[i] + n[i] * ww[i] * .55; self.put(self.mask(ellipse(q, r + .7))); self.put(self.mask(ellipse(q, r)), suckers); self.put(self.mask(ellipse(q, r * .4)))
                    s += max(3.0, r * 3.0)
        return M

    # -- output
    def paw(self, c, s=1.0, deg=0, fill='#ff2a7f', tone='#a30d58', hi=None, claw='#fff0d2', claw_tone='#d08a3a', spread=1.0, claws=1.0, line=2.0):
        """A hand or paw seen from above, about 95 x 70 mm at s=1, claws pointing to +u; claws scales their length (0 = none)."""
        with self.at(c, s, deg):
            for y, a, L in ((-25, -30, 25), (-9, -10, 33), (9, 8, 34), (25, 27, 27)):
                r = np.radians(a * spread); d = np.array([np.cos(r), np.sin(r)]); q = np.array([20, y * .8]) + d * 16
                if claws: self.claw(q + d * 8, q + d * (12 + L * claws) + np.array([0, -7]), 12, 4.5, fill=claw, tone=claw_tone, line=1.6)
            self.shape([(-34, -20), (-10, -27), (14, -27), (24, -12), (26, 0), (24, 13), (14, 27), (-10, 27), (-34, 20)], fill, line, tone=tone, R=16)
            for y, a in ((-25, -30), (25, 27), (-9, -10), (9, 8)):
                r = np.radians(a * spread); d = np.array([np.cos(r), np.sin(r)]); self.shape(ellipse(np.array([20, y * .8]) + d * 9, 15, 10.5, a * spread), fill, line * .95, tone=tone, hi=hi, R=9, smooth=False)
            for y in (-13, 0, 13): self.stripe((-6, y), (12, y * .9), 1.7, 0)

    def tread(self, pts, w, color=None, pitch=11.0, gap=.34, skew=.75, seed=0, grit=.5):
        """A tire track of total width w along a path: two rows of slanted blocks round a center rib, with lugs on both shoulders."""
        p = resample(self.world(path(pts)), 1.0); n = normals(p); L = len(p) - 1; rng = np.random.default_rng(seed); w = w * self.scale; ms = []
        at = lambda s, o: np.array([np.interp(s, np.arange(L + 1), p[:, i]) + o * np.interp(s, np.arange(L + 1), n[:, i]) for i in (0, 1)])                                                    # noqa: E731
        for s in np.arange(-pitch, L + pitch, pitch):
            b = pitch * (1 - gap); k = skew * w * .32
            for sg, off in ((1, 0), (-1, pitch / 2)):
                j = rng.normal(0, grit, 8); q = [(s + off, .055 * w), (s + off + b, .055 * w), (s + off + b + k, .34 * w), (s + off + k, .34 * w)]; ms.append(np.array([at(a + j[i], sg * (o + j[i + 4] * .5)) for i, (a, o) in enumerate(q)]))
                q = [(s + off + k, .39 * w), (s + off + b * .8 + k, .39 * w), (s + off + b * .8 + k, .5 * w), (s + off + k, .5 * w)]; ms.append(np.array([at(a + j[i], sg * (o + j[i + 4] * .8)) for i, (a, o) in enumerate(q)]))
        ms += [ribbon(np.array([at(s, 0) for s in np.arange(a, min(a + pitch * 1.7, L), 1.0)]), .022 * w) for a in np.arange(0, L - 4, pitch * 2)]
        for q in ms: self.put(self.mask(q, world=True), color)

    def vertebrae(self, pts, w, n=9, fill='#fff0d2', tone='#d99a62', line=1.3):
        """A row of back or tail bones along a path; w = size (number or values along it)."""
        p = resample(path(pts), 1.0); nn = normals(p); ww = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, np.size(w)), np.ravel(w)); gap = len(p) / n
        for i in range(n):
            k = min(len(p) - 1, int((i + .5) * gap)); m = nn[k]; t = np.array([m[1], -m[0]]); q = p[k]; a = ww[i]; f = lambda x, y: tuple(q + t * x * gap * .5 + m * y * a)                     # noqa: E731,B023
            self.shape([f(-.84, .40), f(-.5, .30), f(-.42, .62), f(-.62, 1.12) + (1,), f(-.05, 1.0), f(.18, .42), f(.5, .28), f(.84, .42), f(.84, -.42), f(.5, -.30), f(.30, -.80), f(-.08, -.88), f(-.22, -.34), f(-.5, -.28), f(-.84, -.40)], fill, line, tone=tone, R=a * .7); self.brush([f(-.45, .0), f(.45, .02)], line * .8, taper=(.3, .4)); self.brush([f(-.36, .86), f(-.12, .42)], line * .7, taper=(.2, .6))

    def rib(self, pts, w, fill='#fff0d2', tone='#d99a62', line=1.4):
        """One curved bone, thicker at its two ends."""
        p = resample(path(pts), 1.0); t = np.linspace(0, 1, len(p)); return self.shape(ribbon(p, w * (.72 + .5 * np.abs(2 * t - 1) ** 3)), fill, line, tone=tone, R=w, smooth=False)

    def preview(self, box=None, scale=1.0):
        a = np.where((self.ink > 127)[..., None], np.array(self.inkcol, np.uint8), self.rgb)
        if box: z0, z1, y0, y1 = box; a = a[int((self.v0 + self.h - y1) * self.k):int((self.v0 + self.h - y0) * self.k), int((z0 - self.u0) * self.k):int((z1 - self.u0) * self.k)]
        im = Image.fromarray(a); return im.resize((int(im.width * scale), int(im.height * scale)), Image.LANCZOS)


def _grow(a, shape, f):
    if f == 1: return a.astype(np.float32)
    y = (np.arange(shape[0]) + .5) / f - .5; x = (np.arange(shape[1]) + .5) / f - .5; y0 = np.clip(np.floor(y).astype(int), 0, a.shape[0] - 1); x0 = np.clip(np.floor(x).astype(int), 0, a.shape[1] - 1); y1 = np.minimum(y0 + 1, a.shape[0] - 1); x1 = np.minimum(x0 + 1, a.shape[1] - 1)
    fy = np.clip(y - y0, 0, 1)[:, None].astype(np.float32); fx = np.clip(x - x0, 0, 1)[None].astype(np.float32); a = a.astype(np.float32); return (a[y0][:, x0] * (1 - fx) + a[y0][:, x1] * fx) * (1 - fy) + (a[y1][:, x0] * (1 - fx) + a[y1][:, x1] * fx) * fy
