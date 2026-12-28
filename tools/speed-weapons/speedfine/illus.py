"""Flat illustration canvases for the four v0.3.0 guns: draw bold shapes in millimetres with PIL at high resolution, then sample
color (linear), coverage and relief (mm) at any texel. All artwork is drawn by code; no images, fonts or letters."""
import numpy as np
from PIL import Image, ImageDraw
from scipy.interpolate import CubicSpline
from scipy.ndimage import map_coordinates

from fine.noise import srgb


def curve(points, n=None, closed=False):
    """Smooth curve through the points, about 1.6 samples per mm."""
    p = np.asarray(points, float)
    if closed: p = np.vstack([p, p[:1]])
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; n = n or max(12, int(s[-1] * 1.6))
    return CubicSpline(s, p, axis=0, bc_type='periodic' if closed else 'natural')(np.linspace(0, s[-1], n))


def bez(p0, p1, p2, p3, n=40):
    t = np.linspace(0, 1, n)[:, None]; p0, p1, p2, p3 = (np.asarray(p, float) for p in (p0, p1, p2, p3))
    return (1 - t) ** 3 * p0 + 3 * (1 - t) ** 2 * t * p1 + 3 * (1 - t) * t * t * p2 + t ** 3 * p3


def spiral(center, r0, r1, a0, turns, n=70):
    """From radius r0 at angle a0 (degrees) winding `turns` (negative: clockwise) into radius r1."""
    t = np.linspace(0, 1, n); a = np.radians(a0) + 2 * np.pi * turns * t; r = r0 + (r1 - r0) * t ** .85
    return np.stack([center[0] + r * np.cos(a), center[1] + r * np.sin(a)], 1)


def turn(p, deg, about=(0, 0)):
    a = np.radians(deg); q = np.asarray(p, float) - about
    return np.stack([q[..., 0] * np.cos(a) - q[..., 1] * np.sin(a), q[..., 0] * np.sin(a) + q[..., 1] * np.cos(a)], -1) + about


class Illus:
    """Canvas over u in [u0, u0+w], v in [v0, v0+h] (mm, v up). Colors are '#rrggbb'. relief is mm above the ground."""
    def __init__(self, u0, v0, w, h, ppm=12, ss=2):
        self.u0, self.v0, self.w, self.h, self.ppm, self.k = u0, v0, w, h, ppm, ppm * ss; self.ss = ss
        size = (int(round(w * self.k)), int(round(h * self.k)))
        self.rgb = Image.new('RGB', size); self.a = Image.new('L', size); self.r = Image.new('L', size, 128)
        self.d = [ImageDraw.Draw(i) for i in (self.rgb, self.a, self.r)]; self.done = None

    def _px(self, p): p = np.asarray(p, float); return np.stack([(p[..., 0] - self.u0) * self.k, (self.v0 + self.h - p[..., 1]) * self.k], -1)

    def _put(self, draw, color, relief):
        self.done = None
        if color is None: draw(self.d[1], 0); return
        draw(self.d[0], color); draw(self.d[1], 255)
        if relief is not None: draw(self.d[2], int(np.clip(128 + relief * 100, 0, 255)))

    def poly(self, pts, color, relief=None):
        q = [tuple(x) for x in self._px(pts)]; self._put(lambda d, c: d.polygon(q, fill=c), color, relief); return self

    def disc(self, c, r, color, relief=None, ry=None):
        q = self._px(c); a, b = r * self.k, (ry or r) * self.k
        self._put(lambda d, f: d.ellipse([q[0] - a, q[1] - b, q[0] + a, q[1] + b], fill=f), color, relief); return self

    def stroke(self, path, width, color, relief=None):
        """Round-ended stroke of half-width `width` (a number or an array along the path)."""
        p = np.asarray(path, float); w = np.broadcast_to(np.asarray(width, float), (len(p),)) if np.ndim(width) == 0 else np.interp(np.linspace(0, 1, len(p)), np.linspace(0, 1, len(width)), width)
        q = self._px(p); r = np.maximum(w * self.k, .5); t = np.gradient(q, axis=0); n = np.stack([-t[:, 1], t[:, 0]], 1) / np.maximum(np.linalg.norm(t, axis=1), 1e-9)[:, None]
        L, R = q + n * r[:, None], q - n * r[:, None]

        def go(d, c):
            for i in range(len(q)):
                d.ellipse([q[i, 0] - r[i], q[i, 1] - r[i], q[i, 0] + r[i], q[i, 1] + r[i]], fill=c)
                if i: d.polygon([tuple(L[i - 1]), tuple(L[i]), tuple(R[i]), tuple(R[i - 1])], fill=c)
        self._put(go, color, relief); return self

    def outline(self, pts, width, color, relief=None): p = np.asarray(pts, float); return self.stroke(np.vstack([p, p[:2]]), width, color, relief)

    def sample(self, u, v, blur=0.0):
        """(linear rgb, coverage 0..1, relief mm) at model points; outside the canvas coverage is 0."""
        if self.done is None:
            size = (self.rgb.width // self.ss, self.rgb.height // self.ss)
            a = np.asarray(self.a.resize(size, Image.BOX), np.float32) / 255
            srgb8 = np.asarray(self.rgb, np.float32) / 255; lin = srgb(srgb8); m = np.asarray(self.a, np.float32)[..., None] / 255
            pre = (lin * m).reshape(size[1], self.ss, size[0], self.ss, 3).mean((1, 3))
            rel = (np.asarray(self.r.resize(size, Image.BOX), np.float32) - 128) / 100
            self.done = (pre, a, rel)
        pre, a, rel = self.done; x = (np.asarray(u) - self.u0) * self.ppm - .5; y = (self.v0 + self.h - np.asarray(v)) * self.ppm - .5
        s = lambda im: map_coordinates(im, [y, x], order=1, mode='constant', cval=0.0).astype(np.float32)  # noqa: E731
        A = s(a); C = np.stack([s(pre[..., i]) for i in range(3)], -1) / np.maximum(A, 1e-3)[..., None]
        return C, A, s(rel)

    def preview(self, bg='#7a1512', scale=1.0):
        im = Image.new('RGB', self.rgb.size, bg); im.paste(self.rgb, (0, 0), self.a)
        return im.resize((int(im.width / self.ss * scale), int(im.height / self.ss * scale)), Image.LANCZOS)
