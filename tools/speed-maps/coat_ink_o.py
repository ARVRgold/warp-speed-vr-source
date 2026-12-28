"""coat_ink_o: snapshot of coat_ink.py (Dec 23, 01:00) for the outdoor maps, so that neither lane edits the other one's file.
coat_ink: the print shop of the three indoor maps. A canvas in METERS (x right, y up, like standing in front of the wall), drawn large and
scaled down: flat shapes, a thick uneven black line round everything, halftone that stays inside its shape. Nothing else is in the style."""
import math

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter

from coatkit_b import rgb

BLACK, BONE = "#0c0a12", "#f3e9d2"


def smooth(pts, n=10, closed=True):
    """Catmull-Rom through the points."""
    p = np.asarray(pts, float); m = len(p)
    if not closed:
        p = np.concatenate([[2 * p[0] - p[1]], p, [2 * p[-1] - p[-2]]]); idx = range(1, m)
    else:
        idx = range(m)
    t = np.linspace(0, 1, n, endpoint=False)[:, None]; out = []
    for i in idx:
        a, b, c, d = (p[(i - 1) % len(p)], p[i % len(p)], p[(i + 1) % len(p)], p[(i + 2) % len(p)]) if closed else (p[i - 1], p[i], p[i + 1], p[i + 2])
        out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    out = np.concatenate(out); return out if closed else np.concatenate([out, p[-2:-1]])


def oval(cx, cy, rx, ry=None, turn=0.0, n=40, a0=0.0, a1=360.0):
    ry = rx if ry is None else ry; t = np.radians(np.linspace(a0, a1, n, endpoint=abs(a1 - a0) < 359.9)); c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn)); x, y = rx * np.cos(t), ry * np.sin(t)
    return np.stack([cx + x * c - y * s, cy + x * s + y * c], 1)


def jag(pts, amp, step, seed=0, lean=0.5):
    """Fur, feathers, flames: spikes along a closed outline, pointing outward."""
    p = np.asarray(pts, float); q = np.concatenate([p, p[:1]]); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; n = max(4, int(s[-1] / step)); r = np.random.default_rng(seed); t = (np.arange(n) + r.uniform(-0.2, 0.2, n)) / n * s[-1]
    at = lambda v: np.stack([np.interp(np.mod(v, s[-1]), s, q[:, k]) for k in range(2)], 1)                                              # noqa: E731
    a = at(t); b = at(t + lean * step); d = at(t + lean * step + 0.02) - at(t + lean * step - 0.02); nrm = np.stack([d[:, 1], -d[:, 0]], 1) / np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-6)
    area = 0.5 * np.sum(q[:-1, 0] * q[1:, 1] - q[1:, 0] * q[:-1, 1]); nrm *= np.sign(area) or 1; tip = b + nrm * (amp * r.uniform(0.6, 1.3, n))[:, None]
    return np.stack([a, tip], 1).reshape(-1, 2)


def tube(pts, widths, n=10):
    """The outline of a limb: a curve through the points with a changing width."""
    c = smooth(pts, n, False); w = np.interp(np.linspace(0, 1, len(c)), np.linspace(0, 1, len(widths)), widths); d = np.gradient(c, axis=0); nr = np.stack([-d[:, 1], d[:, 0]], 1) / np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-9)
    e = d[-1] / np.linalg.norm(d[-1]); b = -d[0] / np.linalg.norm(d[0]); cap = lambda p, u, r, s: [p + r * (math.cos(a) * s * np.array([-u[1], u[0]]) + math.sin(a) * u) for a in np.linspace(0, math.pi, 8)[1:-1]]    # noqa: E731
    return np.concatenate([c + nr * w[:, None] / 2, cap(c[-1], e, w[-1] / 2, 1), (c - nr * w[:, None] / 2)[::-1], cap(c[0], b, w[0] / 2, 1)])


class Ink(object):
    def __init__(self, w, h, back=BONE, ppm=100.0, ss=2, seed=0, size=None):
        W, H = size or (int(round(w * ppm)), int(round(h * ppm))); self.w, self.h, self.out, self.ss = w, h, (W, H), ss; self.W, self.H = W * ss, H * ss; self.kx, self.ky = self.W / w, self.H / h
        self.im = Image.new("RGB", (self.W, self.H), self.col(back)); self.R = np.random.default_rng(seed); self.line = 0.07; self.clip = None; self.lines, self.slip, self.paper, self.spin = False, None, BONE, 0

    @staticmethod
    def col(c):
        return tuple(int(round(float(v) * 255)) for v in np.clip(rgb(c), 0, 1))

    def px(self, pts):
        return [(float(x) * self.kx, self.H - float(y) * self.ky) for x, y in pts]

    def mask(self, *polys):
        m = Image.new("L", (self.W, self.H), 0); d = ImageDraw.Draw(m)
        for p in polys:
            d.polygon(self.px(p), fill=255)
        return m

    def lay(self, mask, color):
        if self.clip is not None:
            mask = ImageChops.multiply(mask, self.clip)
        self.im.paste(self.col(color), (0, 0, self.W, self.H), mask)

    def screen(self, tone, step=0.085, angle=32.0, soft=0.0):
        """Halftone mask of the whole canvas. tone(x, y) -> 0..1 (arrays, meters)."""
        y, x = np.mgrid[0:self.H, 0:self.W].astype(np.float32); x = (x + 0.5) / self.kx; y = self.h - (y + 0.5) / self.ky; a = math.radians(angle); u, v = (x * math.cos(a) + y * math.sin(a)) / step, (-x * math.sin(a) + y * math.cos(a)) / step
        cu, cv = np.floor(u) + 0.5, np.floor(v) + 0.5; cx, cy = (cu * math.cos(a) - cv * math.sin(a)) * step, (cu * math.sin(a) + cv * math.cos(a)) * step; t = np.clip(tone(cx, cy), 0, 1)
        if self.lines:                                                       # an engraver's shade: lines that swell instead of dots
            return Image.fromarray((np.clip((np.clip(tone((u * math.cos(a) - cv * math.sin(a)) * step, (u * math.sin(a) + cv * math.cos(a)) * step), 0, 1) * 0.46 - np.abs(v - cv)) * step * self.kx + 0.5, 0, 1) * 255 * (t > 0.02)).astype(np.uint8))
        r = np.sqrt(t) * 0.72; return Image.fromarray((np.clip((r - np.hypot(u - cu, v - cv)) * step * self.kx + 0.5, 0, 1) * 255 * (t > 0.01)).astype(np.uint8))

    # ---- shapes
    def fill(self, pts, color, line=None, ink=BLACK, shade=None, wob=0.35):
        """shade = (color, angle the shadow falls toward, how much 0..1[, dot size])."""
        pts = np.asarray(pts, float); m = self.mask(pts)
        if self.slip is not None and (self.line if line is None else line) > 0:                # the color plate does not sit where the black plate sits
            f = min(1.0, float(np.ptp(pts, axis=0).min()) / 0.7); self.lay(m, self.paper); m = self.mask(pts + np.array(self.slip) * f)
        self.lay(m, color)
        if shade is not None:
            c, ang, much = shade[:3]; d = np.array([math.cos(math.radians(ang)), math.sin(math.radians(ang))]); q = pts @ d; lo, hi = q.min(), q.max(); step = shade[3] if len(shade) > 3 else 0.085
            self.lay(ImageChops.multiply(m, self.screen(lambda x, y: np.clip(((x * d[0] + y * d[1] - lo) / (hi - lo) - (1 - much)) / max(much, 1e-3), 0, 1) ** 1.2 * 1.1, step)), c)
        line = self.line if line is None else line
        if line > 0:
            self.stroke(np.concatenate([pts, pts[:1]]), line, ink, wob=wob)
        return m

    def stroke(self, pts, width, color=BLACK, wob=0.35, taper=False):
        """A brush line. width: number or list along the line; wob: how uneven the hand is."""
        p = np.asarray(pts, float); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
        if s[-1] <= 0:
            return
        base = np.max(width); n = max(2, int(s[-1] / max(base * 0.16, 0.006))); t = np.linspace(0, s[-1], n); x, y = np.interp(t, s, p[:, 0]), np.interp(t, s, p[:, 1]); w = np.interp(t / s[-1], np.linspace(0, 1, np.size(width)), np.atleast_1d(np.asarray(width, float)))
        k = max(2, int(s[-1] / 0.35)); w = w * (1 + wob * np.interp(t / s[-1], np.linspace(0, 1, k + 1), self.R.uniform(-1, 1, k + 1)))
        if taper:
            w = w * np.clip(np.minimum(t, s[-1] - t) / (0.3 * s[-1]), 0.12, 1)
        m = Image.new("L", (self.W, self.H), 0); d = ImageDraw.Draw(m)
        for a, b, r in zip(x * self.kx, self.H - y * self.ky, np.maximum(w / 2, 0.004)):
            d.ellipse([a - r * self.kx, b - r * self.ky, a + r * self.kx, b + r * self.ky], fill=255)
        self.lay(m, color)

    def disc(self, x, y, r, color, line=None, ry=None, turn=0.0, **kw):
        self.fill(oval(x, y, r, ry, turn, max(40, int(36 * r))), color, line, **kw)

    def limb(self, pts, widths, color, line=None, **kw):
        q = tube(pts, widths); self.fill(q, color, line, **kw); return q

    def dots(self, tone, color, step=0.085, angle=32.0):
        self.lay(self.screen(tone, step, angle), color)

    def rays(self, cx, cy, n, r0, r1, color, seed=0, share=0.5, turn=0.0):
        r = np.random.default_rng(seed)
        for i in range(n):
            a = (i + turn) / n * 2 * math.pi; h = math.pi / n * share * 2 * r.uniform(0.8, 1.2) / 2 * 1.0; R = r1 * r.uniform(0.93, 1.0) if r1 < 50 else r1
            self.lay(self.mask([(cx + r0 * math.cos(a - h * 0.6), cy + r0 * math.sin(a - h * 0.6)), (cx + R * math.cos(a - h), cy + R * math.sin(a - h)), (cx + R * math.cos(a + h), cy + R * math.sin(a + h)), (cx + r0 * math.cos(a + h * 0.6), cy + r0 * math.sin(a + h * 0.6))]), color)

    def eye(self, x, y, r, iris="#ffcf2e", look=(0.0, 0.0), lid=0.0, ball=BONE, slit=False, turn=0.0, lash=0, lidc=BLACK, line=None):
        line = r * 0.16 if line is None else line; self.disc(x, y, r, ball, line); ix, iy = x + look[0] * r * 0.45, y + look[1] * r * 0.45; m = self.mask(oval(x, y, r * 0.95)); keep = self.clip; self.clip = m if keep is None else ImageChops.multiply(m, keep)
        self.disc(ix, iy, r * 0.58, iris, r * 0.10); self.disc(ix, iy, r * (0.14 if slit else 0.30), BLACK, 0, ry=r * (0.50 if slit else 0.30), turn=turn); self.disc(ix + r * 0.2, iy + r * 0.24, r * 0.12, "#ffffff", 0)
        if lid > 0:
            c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn)); y0 = r * (1 - 2 * lid); q = [(-1.2 * r, y0 - 0.0), (1.2 * r, y0), (1.2 * r, 1.4 * r), (-1.2 * r, 1.4 * r)]; self.fill([(x + a * c - b * s, y + a * s + b * c) for a, b in q], lidc, r * 0.14)
        self.clip = keep; self.stroke(np.concatenate([oval(x, y, r), oval(x, y, r)[:1]]), line)
        for i in range(lash):
            a = math.radians(40 + 100 * i / max(lash - 1, 1)); self.stroke([(x + r * math.cos(a), y + r * math.sin(a)), (x + 1.45 * r * math.cos(a), y + 1.45 * r * math.sin(a))], [line * 1.4, line * 0.3])

    def teeth(self, path, n, size, color=BONE, side=1, line=0.035, sharp=True, seed=0, gap=0.04, closed=False):
        """Teeth along a line; side 1 = to the left of the way."""
        c = smooth(path, 12, closed) if len(path) > 2 else np.asarray(path, float); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]; r = np.random.default_rng(seed); at = lambda t: np.array([np.interp(t, s, c[:, 0]), np.interp(t, s, c[:, 1])])      # noqa: E731
        for i in range(n):
            a, b = at((i + gap) / n * s[-1]), at((i + 1 - gap) / n * s[-1]); d = b - a; nr = np.array([-d[1], d[0]]) / max(np.linalg.norm(d), 1e-6) * side; q = (size if np.isscalar(size) else np.interp(i / max(n - 1, 1), np.linspace(0, 1, len(size)), size)) * r.uniform(0.75, 1.15)
            self.fill([a, b, (a + b) / 2 + nr * q + d * r.uniform(-0.15, 0.15)] if sharp else np.concatenate([[a, b], [b + nr * q * 0.75 - d * 0.02, b + nr * q - d * 0.2, a + nr * q + d * 0.2, a + nr * q * 0.75 + d * 0.02]]), color, line)

    def cap(self, x, y, w, turn=0.0, color=BONE, cross=True, mark="#ff4f3f"):
        """The nurse's cap every creature of the night shift wears. (x, y) = middle of its lower edge."""
        c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn)); T = lambda q: [(x + (a * c - b * s) * w, y + (a * s + b * c) * w) for a, b in q]                            # noqa: E731
        self.fill(T([(-0.5, 0.02), (-0.62, 0.42), (-0.3, 0.52), (0, 0.44), (0.3, 0.52), (0.62, 0.42), (0.5, 0.02), (0.25, -0.05), (-0.25, -0.05)]), color, shade=("#c9bfa8", -60, 0.4, 0.06)); self.fill(T([(-0.52, 0.0), (0.52, 0.0), (0.54, 0.13), (-0.54, 0.13)]), color)
        if cross:                                                            # a moon, not a cross: this hospital has its own sign
            m = self.mask(T(oval(0, 0.29, 0.12))); k = self.mask(T(oval(0.07, 0.33, 0.105))); self.lay(ImageChops.subtract(m, k), mark)

    def rough(self, color, band=0.10, seed=1):
        """The edge of a painted panel: the wall shows through in a torn brush edge."""
        r = np.random.default_rng(seed); n = 160; t = np.linspace(0, 1, n); f = lambda: np.interp(t, np.linspace(0, 1, 46), r.uniform(0.15, 1.0, 46)) * band                                         # noqa: E731
        a, b, c, d = f(), f(), f(), f(); w, h = self.w, self.h; q = np.concatenate([np.stack([t * w, a], 1), np.stack([w - b, t * h], 1), np.stack([(1 - t) * w, h - c], 1), np.stack([d, (1 - t) * h], 1)]); self.lay(ImageChops.invert(self.mask(q)), color)

    def array(self, grain=0.05, seed=0):
        a = np.asarray((self.im.rotate(180) if self.spin else self.im).resize(self.out, Image.LANCZOS), np.float64) / 255.0
        if grain > 0:                                                        # the roller did not cover everything
            r = np.random.default_rng(seed + 7); n = np.asarray(Image.fromarray(r.normal(128, 60, (self.out[1] // 3 + 1, self.out[0] // 14 + 1)).clip(0, 255).astype(np.uint8)).resize(self.out, Image.BICUBIC), float) / 255 - 0.5; f = np.asarray(Image.fromarray(r.normal(128, 50, (self.out[1], self.out[0])).clip(0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.8)), float) / 255 - 0.5
            a = np.clip(a * (1 + grain * 1.2 * n + grain * 1.6 * f)[..., None] + (grain * 0.25 * np.clip(f * 6 + n - 0.55, 0, 1))[..., None], 0, 1)
        return a


class Sheet(object):
    """Packs paintings of different sizes into a few textures. paintings: name -> (width m, height m, function(ink), back color[, pixels per meter]).
    pages: [(name, W, H)]; the last ones are filled first with whatever is flat enough."""
    def __init__(self, pages, paintings, ppm=86.0, pad=3):
        self.pages, self.todo, self.pad, self.at = {n: (W, H) for n, W, H in pages}, paintings, pad, {}; free = {n: [] for n in self.pages}; used = {n: 0 for n in self.pages}; size = lambda q: (int(round(q[0] * (q[4] if len(q) > 4 else ppm))), int(round(q[1] * (q[4] if len(q) > 4 else ppm))))      # noqa: E731
        order = sorted(paintings, key=lambda q: (-size(paintings[q])[1], -size(paintings[q])[0]))
        for n in order:
            w, h = size(paintings[n]); W2, H2 = w + 2 * pad, h + 2 * pad; best = None
            for pg in self.pages:                                            # the shelf that fits best
                for s in free[pg]:
                    if s[1] >= H2 and s[2] + W2 <= self.pages[pg][0] and (best is None or s[1] - H2 < best[0]):
                        best = (s[1] - H2, pg, s)
            if best is None or best[0] > 0.45 * H2:
                for pg in self.pages:
                    if used[pg] + H2 <= self.pages[pg][1]:
                        s = [used[pg], H2, 0]; free[pg].append(s); used[pg] += H2; best = (0, pg, s); break
            assert best is not None, "no room for %s (%d x %d), used %s" % (n, w, h, used)
            _, pg, s = best; self.at[n] = (pg, s[2] + pad, s[0] + pad, w, h); s[2] += W2
        self.used = used

    def one(self, n):
        pg, x, y, w, h = self.at[n]; q = self.todo[n]; b = Ink(q[0], q[1], q[3], size=(w, h), seed=list(self.at).index(n)); q[2](b); return n, np.float32(b.array(seed=len(n)))

    def paint(self, page, workers=5):
        """All paintings of one page, a few at a time."""
        import multiprocessing as mp
        W, H = self.pages[page]; out = np.zeros((H, W, 3), np.float32); p = self.pad; names = [n for n, q in self.at.items() if q[0] == page]
        with mp.get_context("fork").Pool(workers) as pool:
            for n, a in pool.imap_unordered(self.one, names):
                pg, x, y, w, h = self.at[n]; out[y - p:y + h + p, x - p:x + w + p] = np.pad(a, ((p, p), (p, p), (0, 0)), "edge")
        return out.astype(np.float64)

    def uv(self, name, u, v, flip=False):
        """u, v in 0..1, v up."""
        pg, x, y, w, h = self.at[name]; W, H = self.pages[pg]; u = 1 - np.asarray(u) if flip else np.asarray(u); return np.stack([(x + u * w) / W, 1 - (y + (1 - np.asarray(v)) * h) / H], -1)


class Strips(object):
    """Bands that repeat along the wall: strips: name -> (height m, pixels, function(ink)). One texture, `per` meters wide, white takes the tint."""
    def __init__(self, W, H, strips, per=5.0, pad=3):
        self.W, self.H, self.per, self.todo, self.pad, self.at = W, H, per, strips, pad, {}; y = 0
        for n, q in strips.items():
            self.at[n] = (y + pad, q[1]); y += q[1] + 2 * pad
        assert y <= H, "strips need %d of %d rows" % (y, H)

    def paint(self):
        out = np.ones((self.H, self.W, 3)); p = self.pad
        for i, (n, (y, h)) in enumerate(self.at.items()):
            q = self.todo[n]; b = Ink(self.per, q[0], "#ffffff", size=(self.W, h), seed=40 + i); q[2](b); a = b.array(0.035, i); out[y - p:y + h + p] = np.pad(a, ((p, p), (0, 0), (0, 0)), "edge")
        return out

    def uv(self, name, along, v, flip=False):
        """along in meters, v in 0..1 up."""
        y, h = self.at[name]; return np.stack([(-1 if flip else 1) * np.asarray(along) / self.per, 1 - (y + (1 - np.asarray(v)) * h) / self.H], -1)


def inkify(path, size=None, levels=5, edge=0.55, color=1.35):
    """An old prop texture goes through the same print shop: fewer tones, stronger color, black lines where the picture has an edge."""
    im = Image.open(path); alpha = im.getchannel("A") if im.mode == "RGBA" else None; a = np.asarray(im.convert("RGB").filter(ImageFilter.MedianFilter(5)), float) / 255; L = a @ [0.3, 0.55, 0.15]; g = np.maximum(a.max(2), 1e-3)
    hue = a / g[..., None]; m = hue.min(2, keepdims=True); hue = np.clip(1 - (1 - hue) * color, 0, 1) if color != 1 else hue; q = np.floor(g * levels + 0.5) / levels; q = 0.65 * q + 0.35 * g; del m
    s = np.asarray(Image.fromarray((L * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.1)), float) / 255; gx, gy = np.gradient(s); e = np.hypot(gx, gy); e = np.clip((e - 0.045) / 0.05, 0, 1); e = np.asarray(Image.fromarray((e * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3)), float) / 255
    o = np.clip(hue * q[..., None] * 1.06, 0, 1) * (1 - edge * e)[..., None] + np.array([0.047, 0.039, 0.07]) * (edge * e)[..., None]; out = Image.fromarray((np.clip(o, 0, 1) * 255).astype(np.uint8))
    if alpha is not None:
        out.putalpha(alpha)
    if size and out.width > size:
        out = out.resize((size, int(size * out.height / out.width)), Image.LANCZOS)
    out.save(path, **({"quality": 92} if path.endswith(".jpg") else {}))
