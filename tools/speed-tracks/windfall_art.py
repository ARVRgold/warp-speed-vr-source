"""Painted pictures for WINDFALL, all drawn here: stained glass sails, fans with faces, the dam's eyes, storm cows, solar flowers, the moon on its chain,
the tornado's grin, tulip fields, the cyclone in the sky. Zine and woodcut rules: petrol ink, few flat colors, dots. No words, no numbers, no logos."""
import hashlib
import inspect
import math
import multiprocessing
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

KIT = "/home/you/ashfall/tools/mapforge"
if KIT not in sys.path:
    sys.path.insert(0, KIT)
from mapforge import noise as nz, texgen as tg  # noqa: E402

INK, BONE, RED, CORAL, BLOOD, JADE, MINT, BOTTLE, COBALT, SKY, CORN, GRASS, PEACH, SLATE = (
    "#06161c", "#fbf1da", "#ff3d22", "#ff7a5c", "#9a1420", "#18a582", "#a9f0d2", "#0b4640", "#2148e0", "#6f9bff", "#ffc21a", "#6cc832", "#ffd3b4", "#2c6a68")
PM, SIZE = 100.0, 2048                                                       # atlas pictures carry UVs times PM with tile = PM: the preview then picks the right mip
TWO = 2 * math.pi


def rev(fn):
    """Changes when a picture's code changes, so the texture cache cannot serve an old one."""
    src = open(__file__).read(); mark = "# what the valley " + "is made of"
    return hashlib.sha1((src.split(mark)[0] if fn is pictures else inspect.getsource(fn)).encode()).hexdigest()[:10]


def _c(h, k=1.0, a=255):
    return tuple(int(min(255, 255 * v * k)) for v in tg.rgb(h)[:3]) + (a,)


class Sheet(object):
    """A see-through sheet. Units: x 0..1 across, y 0..h/w down. Drawn at `ss` times the size."""

    def __init__(self, w, h, bg=None, ss=3):
        self.w, self.h, self.k, self.H = w, h, ss * w, h / w
        self.im = Image.new("RGBA", (w * ss, h * ss), _c(bg) if bg else (0, 0, 0, 0)); self.d = ImageDraw.Draw(self.im)

    def pts(self, p):
        return [(float(x) * self.k, float(y) * self.k) for x, y in p]

    def poly(self, p, fill, line=None, width=0.012):
        q = self.pts(p)
        if fill:
            self.d.polygon(q, fill=_c(fill) if fill != "cut" else (0, 0, 0, 0))
        if line:
            self.line(list(p) + [p[0]], line, width / 2)

    def oval(self, x, y, rx, ry, fill, line=None, width=0.012, turn=0.0, n=72):
        a = np.arange(n) * TWO / n; c, s = math.cos(turn), math.sin(turn); u, v = np.cos(a) * rx, np.sin(a) * ry
        self.poly(np.stack([x + u * c - v * s, y + u * s + v * c], 1), fill, line, width)

    def line(self, p, fill, width, w1=None):
        """A brush stroke with round ends that can taper; width = its half width."""
        f = _c(fill) if fill != "cut" else (0, 0, 0, 0); p = np.asarray(p, float); d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
        n = max(2, int(d[-1] / max(min(width, 0.01) * 0.35, 0.0012))); u = np.linspace(0, d[-1], n); x, y = np.interp(u, d, p[:, 0]), np.interp(u, d, p[:, 1]); w = np.linspace(width, width if w1 is None else w1, n) * self.k
        for a, b, r in zip(x * self.k, y * self.k, w):
            self.d.ellipse([a - r, b - r, a + r, b + r], fill=f)

    def box(self, x, y, w, h, r, fill, line=None, width=0.012):
        q = [v * self.k for v in (x, y, x + w, y + h)]
        self.d.rounded_rectangle(q, r * self.k, fill=_c(fill) if fill else None, outline=_c(line) if line else None, width=int(width * self.k))

    def dots(self, x0, y0, x1, y1, fill, pitch=0.02, r0=0.0, r1=0.5, axis="y", mask=None):
        """Halftone: dots that grow from r0 to r1 (in pitches) along the axis, only where there is paint already."""
        f = _c(fill); under = np.asarray(self.im)[..., 3] > 0
        for j in range(int((y1 - y0) / pitch) + 1):
            y = y0 + (j + 0.5) * pitch
            for i in range(int((x1 - x0) / pitch) + 1):
                x = x0 + (i + 0.5 * (j % 2)) * pitch; u = (y - y0) / max(y1 - y0, 1e-6) if axis == "y" else (x - x0) / max(x1 - x0, 1e-6)
                r = pitch * (r0 + (r1 - r0) * min(max(u, 0), 1)); iy, ix = min(int(y * self.k), under.shape[0] - 1), min(int(x * self.k), under.shape[1] - 1)
                if r < pitch * 0.06 or not under[iy, ix] or (mask is not None and not mask(x, y)):
                    continue
                self.d.ellipse([(x - r) * self.k, (y - r) * self.k, (x + r) * self.k, (y + r) * self.k], fill=f)

    def done(self):
        return np.asarray(self.im.resize((self.w, self.h), Image.LANCZOS), float) / 255.0


def bleed(a):
    """Colors run on under the see-through parts, so the edges carry no dark fringe."""
    c, w = a[..., :3] * a[..., 3:4], a[..., 3:4].copy(); out, have = a[..., :3].copy(), (a[..., 3:4] > 0.02).astype(float); lv = [(c, w)]
    while min(lv[-1][0].shape[:2]) > 2:
        c, w = lv[-1]; lv.append(tuple((q[::2, ::2] + q[1::2, ::2] + q[::2, 1::2] + q[1::2, 1::2]) / 4 for q in (c, w)))
    c, w = lv[-1]
    for c1, w1 in lv[-2::-1]:
        c = c1 + c.repeat(2, 0).repeat(2, 1) * (1 - np.minimum(w1 * 4, 1)); w = w1 + w.repeat(2, 0).repeat(2, 1) * (1 - np.minimum(w1 * 4, 1))
    fill = c / np.maximum(w, 1e-5); r = a.copy(); r[..., :3] = out * have + fill * (1 - have)
    return r


def arc(x, y, rx, ry, a0, a1, n=30):
    q = np.radians(np.linspace(a0, a1, n)); return np.stack([x + rx * np.cos(q), y + ry * np.sin(q)], 1)


def burst(s, x, y, r, a, b, n=18, turn=0.0):
    for k in range(n):
        q0, q1 = turn + TWO * k / n, turn + TWO * (k + 1) / n
        s.poly([(x, y), (x + r * math.cos(q0), y + r * math.sin(q0)), (x + r * math.cos(q1), y + r * math.sin(q1))], a if k % 2 else b)


def spiky(x, y, r0, r1, n, turn=0.0):
    a = turn + np.arange(2 * n) * math.pi / n; r = np.where(np.arange(2 * n) % 2, r0, r1); return np.stack([x + r * np.cos(a), y + r * np.sin(a)], 1)


BOLT = np.array([(0.52, 0.0), (0.16, 0.54), (0.44, 0.50), (0.26, 1.0), (0.84, 0.36), (0.54, 0.40), (0.80, 0.0)])


def bolt(s, x, y, w, h, fill, line=INK, width=0.02, turn=0.0):
    q = (BOLT - 0.5) * [w, h]; c, n = math.cos(turn), math.sin(turn); s.poly(np.stack([x + q[:, 0] * c - q[:, 1] * n, y + q[:, 0] * n + q[:, 1] * c], 1), fill, line, width)


def teeth(s, x, y, w, h, n, col=BONE, up=False, jag=0.35):
    for k in range(n):
        a, b = x - w / 2 + w * k / n, x - w / 2 + w * (k + 1) / n; m = (a + b) / 2 + (0.1 * w / n if k % 2 else -0.1 * w / n); hh = h * (1 - jag * (k % 2)); sg = -1 if up else 1
        s.poly([(a + 0.08 * w / n, y), (b - 0.08 * w / n, y), (m, y + sg * hh)], col, INK, min(0.010, 0.10 * w / n))


def eye(s, x, y, rx, ry, iris, look=(0.0, 0.0), lid=0.0, angry=0.0, side=1, ink=0.016):
    """One comic eye. lid 0 = open, 1 = shut; angry = slant of the brow (side: +1 right eye, -1 left eye)."""
    s.oval(x, y, rx, ry, BONE, INK, ink * 2)
    if lid < 0.95:
        r = min(rx, ry) * 0.62; s.oval(x + look[0] * rx * 0.5, y + look[1] * ry * 0.5, r, r, iris, INK, ink); s.oval(x + look[0] * rx * 0.6, y + look[1] * ry * 0.6, r * 0.45, r * 0.45, INK); s.oval(x + look[0] * rx * 0.6 - r * 0.35, y + look[1] * ry * 0.6 - r * 0.4, r * 0.2, r * 0.2, BONE)
    return s


# ------------------------------------------------------------------------------------------------ the picture sheet
def quill(s, x, y, r, col, line=INK, turn=0.0, turns=1.7, w0=0.020, w1=0.006, sg=1):
    """A wind curl: a brush stroke that rolls up, thick outside, thin inside."""
    a = np.linspace(0, turns * TWO, 90); q = r * (1 - 0.86 * a / a[-1]); p = np.stack([x + q * np.cos(turn + sg * a), y + q * np.sin(turn + sg * a)], 1)
    if line:
        s.line(p, line, w0 * 1.9, w1 * 2.2)
    s.line(p, col, w0, w1); return p


def glass_ring(s, cx, cy, r0, r1, n, cols, turn=0.0, lead=0.011, petal=False):
    """One ring of a rose window: panes between two circles with lead round each."""
    for k in range(n):
        a0, a1 = turn + TWO * k / n, turn + TWO * (k + 1) / n
        if petal:
            m = (a0 + a1) / 2; w = (a1 - a0) / 2; q = np.linspace(-1, 1, 15); p = [(cx + r0 * math.cos(m), cy + r0 * math.sin(m))] + [(cx + (r0 + (r1 - r0) * (0.55 + 0.45 * (1 - u * u) ** 0.5)) * math.cos(m + u * w * 0.94), cy + (r0 + (r1 - r0) * (0.55 + 0.45 * (1 - u * u) ** 0.5)) * math.sin(m + u * w * 0.94)) for u in q]
        else:
            q = np.linspace(a0, a1, 9); p = [(cx + r1 * math.cos(u), cy + r1 * math.sin(u)) for u in q] + [(cx + r0 * math.cos(u), cy + r0 * math.sin(u)) for u in q[::-1]]
        s.poly(p, cols[k % len(cols)], INK, lead * 2)


def rose(w, h, k):
    """A rose window that is also the hub of a windmill. In the middle the wind itself: cheeks full, or mouth open."""
    s = Sheet(w, h, ss=2); c = 0.5; s.oval(c, c, 0.497, 0.497, INK); s.oval(c, c, 0.470, 0.470, BONE); s.oval(c, c, 0.448, 0.448, INK)
    glass_ring(s, c, c, 0.345, 0.440, 24, (RED, CORN, COBALT, BONE) if k == 0 else (COBALT, MINT, RED, CORN), 0.0); glass_ring(s, c, c, 0.215, 0.345, 12, (COBALT, JADE) if k == 0 else (RED, CORN), 0.13, 0.012, True); s.oval(c, c, 0.225, 0.225, INK)
    if k == 0:                                                               # puffed cheeks
        s.oval(c, c, 0.208, 0.208, MINT); s.dots(0.3, 0.42, 0.7, 0.72, JADE, 0.017, 0.0, 0.6, mask=lambda x, y: math.hypot(x - c, y - c) < 0.20)
        for sg in (-1, 1):
            s.oval(c + sg * 0.118, 0.560, 0.078, 0.070, CORAL, INK, 0.016); s.line(arc(c + sg * 0.082, 0.468, 0.044, 0.030, 200, 340), INK, 0.009); s.line([(c + sg * 0.150, 0.405), (c + sg * 0.040, 0.430)], INK, 0.013, 0.007)
        s.oval(c, 0.590, 0.034, 0.030, INK); s.oval(c, 0.592, 0.017, 0.015, RED)
        for i in range(5):
            q = math.radians(-150 + 30 * i); s.poly([(c + 0.18 * math.cos(q - 0.16), c + 0.18 * math.sin(q - 0.16)), (c + 0.18 * math.cos(q + 0.16), c + 0.18 * math.sin(q + 0.16)), (c + 0.285 * math.cos(q), c + 0.285 * math.sin(q))], RED, INK, 0.013)
    else:                                                                    # a howl
        s.oval(c, c, 0.208, 0.208, BONE); s.dots(0.5, 0.3, 0.72, 0.72, PEACH, 0.017, 0.0, 0.62, "x", mask=lambda x, y: math.hypot(x - c, y - c) < 0.20)
        for sg in (-1, 1):
            s.poly([(c + sg * 0.030, 0.445), (c + sg * 0.165, 0.375), (c + sg * 0.150, 0.470), (c + sg * 0.075, 0.490)], CORN, INK, 0.016); s.oval(c + sg * 0.090, 0.445, 0.017, 0.022, INK)
        s.oval(c, 0.590, 0.110, 0.088, INK); s.oval(c, 0.632, 0.062, 0.036, RED); teeth(s, c, 0.515, 0.165, 0.045, 5)
    return s.done()


def sail(w, h, k):
    """A windmill sail made like a church window: panes in lead, a lancet as long as a street."""
    s = Sheet(w, h, ss=2); H = h / w; r = np.random.default_rng(40 + k); pal = ((RED, CORN, BONE, CORAL, RED, COBALT), (COBALT, MINT, BONE, JADE, CORN, SKY))[k]
    def half(v):                                                             # half width at v = 0 (hub) .. 1 (tip)
        return 0.17 + 0.29 * min(1, v / 0.16) ** 0.8 if v < 0.16 else 0.46 * (1 - ((v - 0.16) / 0.84) ** 2.6) + 0.02
    V_ = np.linspace(0, 1, 120); y = lambda v: H * (1 - v) * 0.985 + H * 0.007  # noqa: E731
    out = [(0.5 - half(v), y(v)) for v in V_] + [(0.5 + half(v), y(v)) for v in V_[::-1]]; s.poly(out, INK); rows = 13; cuts = np.linspace(0.02, 0.97, rows + 1)
    for i in range(rows):
        a, b = cuts[i], cuts[i + 1]; ha, hb = half(a) - 0.055, half(b) - 0.055; sk = r.uniform(-0.10, 0.10)
        if hb < 0.06:
            s.poly([(0.5 - ha, y(a) - 0.02), (0.5 + ha, y(a) - 0.02), (0.5, y(b))], pal[0]); break
        c0, c1 = pal[int(r.integers(6))], pal[int(r.integers(6))]; c1 = pal[2] if c1 == c0 else c1; m0, m1 = 0.5 + sk, 0.5 - sk; g = 0.022
        if i % 3 == 1:                                                       # a diamond in the row
            m = (y(a) + y(b)) / 2; s.poly([(0.5 - ha, y(a) - g), (0.5 + ha, y(a) - g), (0.5 + hb, y(b) + g), (0.5 - hb, y(b) + g)], c0); s.poly([(0.5, y(a) - g), (0.5 + ha * 0.86, m), (0.5, y(b) + g), (0.5 - ha * 0.86, m)], c1, INK, 0.060)
        else:
            s.poly([(0.5 - ha, y(a) - g), (m0 - g, y(a) - g), (m1 - g, y(b) + g), (0.5 - hb, y(b) + g)], c0); s.poly([(m0 + g, y(a) - g), (0.5 + ha, y(a) - g), (0.5 + hb, y(b) + g), (m1 + g, y(b) + g)], c1)
            if i % 3 == 0:
                s.line([(0.5 - ha, y(a) - (y(a) - y(b)) * 0.5), (m0, y(a) - (y(a) - y(b)) * 0.72)], INK, 0.026)
    for i in range(24):                                                      # light caught in the glass
        v = r.uniform(0.08, 0.85); x = 0.5 + r.uniform(-0.6, 0.6) * half(v); s.line([(x, y(v)), (x + 0.05, y(v) - 0.12)], "#ffffff", 0.013, 0.004)
    return s.done()


def lancet(w, h, k):
    """The saints of this church: a plug, a skull with a windmill for a halo, a fist that caught a bolt."""
    s = Sheet(w, h, ss=2); H = h / w; top = 0.56; q = np.linspace(0, 1, 24)
    def frame(g):
        return [(g, H - g), (g, top)] + [(g + (0.5 - g) * (1 - math.cos(u * math.pi / 2)) ** 0.9, top - (top - g * 1.1) * math.sin(u * math.pi / 2)) for u in q[1:]] + [(1 - g - (0.5 - g) * (1 - math.cos(u * math.pi / 2)) ** 0.9, top - (top - g * 1.1) * math.sin(u * math.pi / 2)) for u in q[::-1][1:]] + [(1 - g, H - g)]
    s.poly(frame(0.0), INK); s.poly(frame(0.05), BONE); s.poly(frame(0.085), INK); base = (COBALT, RED, JADE)[k]; lite = (SKY, CORAL, MINT)[k]
    im = s.im.copy(); d = Sheet(w, h, ss=2); burst(d, 0.5, 0.95, 3.4, base, lite, 22, 0.07)
    for y in np.arange(0.45, H, 0.43):
        d.line([(0, y), (1, y + 0.05)], INK, 0.011)
    for a in np.arange(0.3, 6.3, 0.571):
        d.line([(0.5, 0.95), (0.5 + 3 * math.cos(a), 0.95 + 3 * math.sin(a))], INK, 0.010)
    m = Image.new("L", im.size, 0); ImageDraw.Draw(m).polygon(s.pts(frame(0.115)), fill=255); im.paste(d.im, (0, 0), m); s.im = im; s.d = ImageDraw.Draw(im); cy = 0.98
    if k == 0:
        s.oval(0.5, cy, 0.300, 0.300, CORN, INK, 0.036); s.box(0.335, cy - 0.13, 0.33, 0.33, 0.07, BONE, INK, 0.036); s.box(0.395, cy - 0.31, 0.055, 0.19, 0.01, INK); s.box(0.55, cy - 0.31, 0.055, 0.19, 0.01, INK); s.line([(0.42, cy + 0.02), (0.44, cy + 0.02)], INK, 0.026); s.line([(0.56, cy + 0.02), (0.58, cy + 0.02)], INK, 0.026); s.line(arc(0.5, cy + 0.08, 0.07, 0.05, 15, 165), INK, 0.014); s.line([(0.5, cy + 0.20), (0.5, cy + 0.6), (0.28, cy + 0.85), (0.70, cy + 1.10), (0.45, H - 0.18)], INK, 0.050); s.line([(0.5, cy + 0.20), (0.5, cy + 0.6), (0.28, cy + 0.85), (0.70, cy + 1.10), (0.45, H - 0.18)], RED, 0.026)
    elif k == 1:
        for i in range(8):
            a = TWO * i / 8 + 0.2; s.poly([(0.5 + 0.18 * math.cos(a - 0.2), cy + 0.18 * math.sin(a - 0.2)), (0.5 + 0.37 * math.cos(a - 0.05), cy + 0.37 * math.sin(a - 0.05)), (0.5 + 0.35 * math.cos(a + 0.36), cy + 0.35 * math.sin(a + 0.36))], CORN if i % 2 else BONE, INK, 0.022)
        s.oval(0.5, cy - 0.02, 0.215, 0.205, BONE, INK, 0.034); s.box(0.385, cy + 0.12, 0.23, 0.14, 0.03, BONE, INK, 0.030); s.box(0.405, cy + 0.08, 0.19, 0.09, 0, BONE)
        for sg in (-1, 1):
            s.oval(0.5 + sg * 0.085, cy, 0.056, 0.064, INK); s.box(0.5 + sg * 0.05 - 0.008, cy + 0.15, 0.016, 0.10, 0, INK)
        s.poly([(0.5, cy + 0.055), (0.525, cy + 0.10), (0.475, cy + 0.10)], INK); s.poly([(0.30, cy + 0.42), (0.70, cy + 0.42), (0.80, H - 0.15), (0.20, H - 0.15)], COBALT, INK, 0.036); s.line([(0.5, cy + 0.44), (0.5, H - 0.16)], CORN, 0.022)
    else:
        bolt(s, 0.5, cy - 0.12, 0.42, 0.80, CORN, INK, 0.036, 0.35); s.box(0.27, cy - 0.10, 0.46, 0.36, 0.10, BONE, INK, 0.036)
        for i in range(4):
            s.box(0.275 + i * 0.113, cy - 0.12, 0.108, 0.21, 0.05, BONE, INK, 0.026)
        s.box(0.25, cy + 0.08, 0.31, 0.11, 0.055, BONE, INK, 0.026); s.box(0.32, cy + 0.27, 0.36, 0.60, 0.03, RED, INK, 0.036)
        for i in range(3):
            s.poly(spiky(0.40 + i * 0.10, cy + 0.38, 0.020, 0.048, 4), CORN, INK, 0.012)
    return s.done()


def fan(w, h, k):
    """The fans: every one of them came for the band."""
    s = Sheet(w, h); c = 0.5; body = (RED, COBALT, CORN, MINT)[k]; dark = (BLOOD, "#122a92", "#d8761a", JADE)[k]; s.oval(c, c, 0.497, 0.497, INK); s.oval(c, c, 0.462, 0.462, BONE); s.oval(c, c, 0.428, 0.428, INK); s.oval(c, c, 0.412, 0.412, dark)
    for i in range(4):                                                       # the blades behind the wire
        a = TWO * i / 4 + 0.35; p = [(c, c)] + [(c + 0.40 * math.cos(a + u), c + 0.40 * math.sin(a + u)) for u in np.linspace(0, 0.92, 9)]; s.poly(p, body)
    for r_ in (0.345, 0.265):
        s.oval(c, c, r_, r_, None, BONE, 0.010)
    for i in range(20):
        a = TWO * i / 20; s.line([(c + 0.2 * math.cos(a), c + 0.2 * math.sin(a)), (c + 0.44 * math.cos(a), c + 0.44 * math.sin(a))], BONE, 0.0048)
    if k == 0:                                                               # screaming with joy
        for sg in (-1, 1):
            s.line([(c + sg * 0.27, 0.36), (c + sg * 0.11, 0.30), (c + sg * 0.26, 0.26)], INK, 0.030)
        s.oval(c, 0.615, 0.225, 0.190, INK); s.oval(c, 0.715, 0.135, 0.075, CORAL); s.box(c - 0.145, 0.435, 0.29, 0.062, 0.015, BONE)
    elif k == 1:                                                             # starstruck
        for sg in (-1, 1):
            s.oval(c + sg * 0.165, 0.385, 0.135, 0.135, INK); s.poly(spiky(c + sg * 0.165, 0.385, 0.052, 0.115, 5, -math.pi / 2), CORN)
        s.poly(np.concatenate([arc(c, 0.60, 0.215, 0.20, 0, 180), [(c - 0.215, 0.60)]]), INK); s.poly(np.concatenate([arc(c, 0.76, 0.11, 0.05, 180, 360), arc(c, 0.60, 0.185, 0.185, 55, 125)]), RED); s.box(c - 0.175, 0.608, 0.35, 0.044, 0.008, BONE)
    elif k == 2:                                                             # throat gone, still singing
        for sg in (-1, 1):
            s.oval(c + sg * 0.155, 0.375, 0.100, 0.120, BONE, INK, 0.040); s.oval(c + sg * 0.130, 0.395, 0.036, 0.046, INK); s.line([(c + sg * 0.275, 0.200), (c + sg * 0.080, 0.235)], INK, 0.026)
        s.box(c - 0.21, 0.565, 0.42, 0.225, 0.06, INK); teeth(s, c, 0.580, 0.37, 0.085, 6); teeth(s, c, 0.775, 0.37, 0.085, 6, up=True)
    else:                                                                    # tongue out
        s.line([(c - 0.265, 0.36), (c - 0.085, 0.36)], INK, 0.032); s.oval(c + 0.165, 0.37, 0.110, 0.125, BONE, INK, 0.040); s.oval(c + 0.150, 0.385, 0.040, 0.050, INK); s.line(arc(c, 0.520, 0.215, 0.130, 5, 175), INK, 0.026); s.box(c - 0.02, 0.625, 0.155, 0.235, 0.075, RED, INK, 0.036); s.line([(c + 0.058, 0.66), (c + 0.058, 0.77)], INK, 0.010)
    return s.done()


def weep(w, h):
    """The dam's eye. It has seen all the water it ever wants to see."""
    s = Sheet(w, h, ss=2); H = h / w; cy = H * 0.52; lid = np.concatenate([arc(0.5, cy, 0.47, H * 0.44, 180, 360, 50), arc(0.5, cy, 0.47, H * 0.36, 0, 180, 50)]); s.poly(lid, INK); inner = np.concatenate([arc(0.5, cy, 0.435, H * 0.375, 180, 360, 50), arc(0.5, cy, 0.435, H * 0.295, 0, 180, 50)]); s.poly(inner, BONE); r = np.random.default_rng(4)
    for i in range(16):
        a = r.uniform(0, TWO); p = [(0.5 + 0.42 * math.cos(a), cy + H * 0.32 * math.sin(a))]
        for j in range(3):
            p.append((p[-1][0] * 0.82 + 0.09 + r.uniform(-0.02, 0.02), p[-1][1] * 0.82 + cy * 0.18 + r.uniform(-0.02, 0.02)))
        s.line(p, RED, 0.0065, 0.002)
    s.oval(0.5, cy + 0.01, 0.200, 0.200, INK); s.oval(0.5, cy + 0.01, 0.180, 0.180, JADE)
    for i in range(20):
        a = TWO * i / 20; s.poly([(0.5 + 0.08 * math.cos(a - 0.10), cy + 0.01 + 0.08 * math.sin(a - 0.10)), (0.5 + 0.08 * math.cos(a + 0.10), cy + 0.01 + 0.08 * math.sin(a + 0.10)), (0.5 + 0.172 * math.cos(a), cy + 0.01 + 0.172 * math.sin(a))], MINT if i % 2 else BOTTLE)
    s.oval(0.5, cy + 0.01, 0.092, 0.092, INK); s.oval(0.44, cy - 0.055, 0.036, 0.036, "#ffffff"); s.poly(np.concatenate([arc(0.5, cy, 0.47, H * 0.44, 180, 360, 50), arc(0.5, cy - H * 0.16, 0.47, H * 0.17, 0, 180, 50)]), SLATE, INK, 0.018)
    a = np.asarray(s.im).copy(); m = Image.new("L", s.im.size, 0); ImageDraw.Draw(m).polygon(s.pts(lid), fill=255); a[np.asarray(m) == 0] = 0; s.im = Image.fromarray(a); return s.done()


def cow(w, h, k):
    """The face of a storm cow. Mild steel horns, a ring in the nose, a tag in the ear."""
    s = Sheet(w, h, ss=2); H = h / w; c = 0.5; fur = (SLATE, BONE)[k]; spot = (BONE, SLATE)[k]
    for sg in (-1, 1):
        s.poly([(c + sg * 0.15, 0.20), (c + sg * 0.30, 0.17), (c + sg * 0.40, 0.015), (c + sg * 0.335, 0.225), (c + sg * 0.19, 0.31)], BONE, INK, 0.024); s.oval(c + sg * 0.345, 0.345, 0.145, 0.070, fur, INK, 0.026, turn=sg * 0.35); s.oval(c + sg * 0.350, 0.352, 0.090, 0.036, CORAL, turn=sg * 0.35)
    for x, y, q in ((0.30, 0.42, 0.13), (0.70, 0.42, 0.13), (0.42, 0.25, 0.13), (0.58, 0.25, 0.13), (0.27, 0.57, 0.11), (0.73, 0.57, 0.11)):
        s.oval(x, y, q + 0.013, q + 0.013, INK)
    for x, y, q in ((0.30, 0.42, 0.13), (0.70, 0.42, 0.13), (0.42, 0.25, 0.13), (0.58, 0.25, 0.13), (0.27, 0.57, 0.11), (0.73, 0.57, 0.11), (0.5, 0.45, 0.24)):
        s.oval(x, y, q, q, fur)
    s.oval(0.655, 0.385, 0.135, 0.125, spot); s.dots(0.18, 0.35, 0.5, 0.75, (BOTTLE, PEACH)[k], 0.022, 0.0, 0.6, mask=lambda x, y: x < 0.42)
    for sg in (-1, 1):
        if k == 0:                                                           # bored to the bone
            s.oval(c + sg * 0.155, 0.40, 0.080, 0.072, BONE, INK, 0.022); s.oval(c + sg * 0.140, 0.430, 0.030, 0.034, INK); s.poly(np.concatenate([arc(c + sg * 0.155, 0.40, 0.086, 0.078, 180, 360), [(c + sg * 0.155 + 0.086, 0.418), (c + sg * 0.155 - 0.086, 0.418)]]), CORAL, INK, 0.016)
        else:                                                                # cold hands
            s.oval(c + sg * 0.155, 0.385, 0.090, 0.110, BONE, INK, 0.024); s.oval(c + sg * 0.155, 0.385, 0.024, 0.028, INK); s.line([(c + sg * 0.245, 0.235), (c + sg * 0.090, 0.205)], INK, 0.014)
    y = 0.665; s.oval(c, y, 0.265, 0.160, CORAL, INK, 0.028); s.dots(0.25, y - 0.05, 0.75, y + 0.16, RED, 0.022, 0.0, 0.55, mask=lambda x, z: ((x - c) / 0.24) ** 2 + ((z - y) / 0.135) ** 2 < 1)
    for sg in (-1, 1):
        s.oval(c + sg * 0.115, y - 0.035, 0.036, 0.046, INK, turn=sg * 0.3)
    s.oval(c, y + 0.055, 0.075, 0.072, None, INK, 0.044); s.oval(c, y + 0.055, 0.075, 0.072, None, CORN, 0.020)
    if k == 0:
        s.line([(c + 0.10, y + 0.115), (c + 0.33, y + 0.17)], INK, 0.016); s.line([(c + 0.10, y + 0.115), (c + 0.33, y + 0.17)], GRASS, 0.008); s.poly(spiky(c + 0.355, y + 0.175, 0.026, 0.056, 8), BONE, INK, 0.012); s.oval(c + 0.355, y + 0.175, 0.020, 0.020, CORN)
    s.box(c - 0.445, 0.36, 0.085, 0.115, 0.015, CORN, INK, 0.016); bolt(s, c - 0.402, 0.418, 0.045, 0.080, INK, None)
    return s.done()


def jar(w, h):
    """A bolt in a jar, not amused. The picture goes once round the glass, front and back alike."""
    s = Sheet(w, h, MINT, ss=2); H = h / w; s.dots(0, 0, 1, H, JADE, 0.040, 0.0, 0.62)
    s.poly([(0.05, 0), (0.12, 0), (0.12, H), (0.05, H)], "#e6fff4"); s.poly([(0.90, 0), (0.93, 0), (0.93, H), (0.90, H)], "#e6fff4"); s.oval(0.52, H * 0.50, 0.36, H * 0.40, "#fff3b0"); bolt(s, 0.52, H * 0.50, 0.58, H * 0.86, CORN, INK, 0.040)
    for sg in (-1, 1):
        s.oval(0.50 + sg * 0.075, H * 0.38, 0.050, 0.058, BONE, INK, 0.022); s.oval(0.50 + sg * 0.060, H * 0.39, 0.018, 0.022, INK); s.line([(0.50 + sg * 0.14, H * 0.38 - 0.105), (0.50 + sg * 0.025, H * 0.38 - 0.060)], INK, 0.016)
    s.box(0, 0, 1, H * 0.035, 0, INK); s.box(0, H * 0.965, 1, H * 0.035, 0, INK); return s.done()


def iris(w, h, k):
    """The heart of a solar flower: an eyeball with cells for an iris."""
    s = Sheet(w, h, ss=2); c = 0.5; s.oval(c, c, 0.495, 0.495, INK); s.oval(c, c, 0.455, 0.455, BONE); s.dots(0, 0.45, 1, 1, PEACH, 0.034, 0.0, 0.66, mask=lambda x, y: math.hypot(x - c, y - c) < 0.44)
    y = 0.53; s.oval(c, y, 0.300, 0.300, INK); s.oval(c, y, 0.272, 0.272, (RED, CORN)[k])
    for i in range(18):
        a = TWO * i / 18; s.line([(c + 0.13 * math.cos(a), y + 0.13 * math.sin(a)), (c + 0.265 * math.cos(a), y + 0.265 * math.sin(a))], (CORN, RED)[k], 0.013, 0.004)
    s.oval(c, y, 0.135, 0.135, INK); s.oval(c - 0.10, y - 0.12, 0.052, 0.052, "#ffffff"); s.oval(c + 0.09, y + 0.10, 0.022, 0.022, "#ffffff")
    if k == 0:                                                               # a heavy lid
        p = np.concatenate([arc(c, c, 0.462, 0.462, 192, 348, 50), arc(c, 0.36, 0.435, 0.075, 8, 172, 40)]); s.poly(p, GRASS, INK, 0.026)
        for i in range(5):
            x = c + (i - 2) * 0.16; s.line([(x, 0.40 - 0.09 * abs(i - 2) ** 1.4 * 0.4), (x + (i - 2) * 0.035, 0.485 - 0.05 * abs(i - 2))], INK, 0.015, 0.006)
    return s.done()


def petal(w, h):
    """One petal: a solar panel in a cream frame."""
    s = Sheet(w, h, ss=2); H = h / w; out = [(0.20, H * 0.99), (0.80, H * 0.99), (0.985, H * 0.42), (0.80, H * 0.09), (0.5, H * 0.008), (0.20, H * 0.09), (0.015, H * 0.42)]; s.poly(out, INK); g = lambda k: [(0.5 + (x - 0.5) * k, H * 0.5 + (y - H * 0.5) * (1 - (1 - k) * 0.55)) for x, y in out]  # noqa: E731
    s.poly(g(0.90), BONE); s.poly(g(0.76), INK); s.poly(g(0.70), COBALT); a = np.asarray(s.im).copy(); cob = np.abs(a[..., :3].astype(int) - np.array(_c(COBALT)[:3])).sum(2) < 9; yy, xx = np.mgrid[0:a.shape[0], 0:a.shape[1]] / float(s.k)
    shine = (xx * 0.6 + yy * 0.5) % 0.62; a[cob & (shine > 0.40)] = _c(SKY); a[cob & (shine > 0.50) & (shine < 0.56)] = _c(BONE); gx, gy = (xx * 5) % 1, (yy * 5) % 1; a[cob & ((gx < 0.10) | (gy < 0.10))] = _c("#0a1c6a"); s.im = Image.fromarray(a); s.d = ImageDraw.Draw(s.im); return s.done()


def moon(w, h):
    """Winched up twice a day, and it has opinions."""
    s = Sheet(w, h, ss=2); c = 0.5; s.oval(c, c, 0.495, 0.495, INK); s.oval(c, c, 0.468, 0.468, BONE); s.dots(0.4, 0, 1, 1, SKY, 0.026, 0.0, 0.66, "x", mask=lambda x, y: math.hypot(x - c, y - c) < 0.46)
    for x, y, r in ((0.24, 0.26, 0.070), (0.80, 0.34, 0.050), (0.72, 0.80, 0.075), (0.16, 0.62, 0.042), (0.44, 0.12, 0.036), (0.33, 0.86, 0.034)):
        s.oval(x, y, r, r * 0.86, "#d9cbb4", INK, 0.015); s.line(arc(x, y, r * 0.62, r * 0.5, 180, 300), INK, 0.004)
    for sg in (-1, 1):
        s.oval(c + sg * 0.160, 0.455, 0.105, 0.095, "#ffffff", INK, 0.022); s.oval(c + sg * 0.185 - 0.02, 0.490, 0.036, 0.040, INK); s.poly(np.concatenate([arc(c + sg * 0.160, 0.455, 0.112, 0.102, 180, 360), [(c + sg * 0.160 + 0.112, 0.468), (c + sg * 0.160 - 0.112, 0.468)]]), "#b7c4e8", INK, 0.018); s.line([(c + sg * 0.275, 0.345 + 0.02 * sg), (c + sg * 0.060, 0.355)], INK, 0.018, 0.010); s.line(arc(c + sg * 0.160, 0.560, 0.080, 0.035, 20, 160), INK, 0.007)
    s.line([(c, 0.50), (c + 0.035, 0.60), (c - 0.015, 0.615)], INK, 0.011); x = np.linspace(-0.13, 0.13, 30); s.line(np.stack([c + x, 0.735 - 0.040 * np.cos(x * 12)], 1), INK, 0.018); s.poly([(c + 0.07, 0.715), (c + 0.13, 0.735), (c + 0.125, 0.79), (c + 0.080, 0.785)], CORAL, INK, 0.012)
    return s.done()


def grin(w, h):
    """What the tornado thinks of its leash."""
    s = Sheet(w, h, ss=2); H = h / w
    for sg, r_ in ((-1, 0.150), (1, 0.122)):
        x, y = 0.5 + sg * 0.215, 0.225; s.oval(x, y, r_, r_, BONE, INK, 0.030); s.oval(x - sg * 0.045, y + 0.030, r_ * 0.44, r_ * 0.44, RED, INK, 0.018); s.oval(x - sg * 0.050, y + 0.034, r_ * 0.18, r_ * 0.18, INK); s.poly([(x + sg * 0.20, y - 0.215), (x - sg * 0.150, y - 0.080), (x - sg * 0.120, y - 0.020), (x + sg * 0.205, y - 0.130)], INK)
    y0 = 0.425; m = np.concatenate([arc(0.5, y0 - 0.02, 0.460, 0.075, 180, 0, 40)[::-1] * [1, 1], arc(0.5, y0 - 0.01, 0.460, H - y0 - 0.03, 0, 180, 40)]); m = np.concatenate([np.stack([np.linspace(0.04, 0.96, 30), y0 + 0.055 * np.sin(np.linspace(0, math.pi, 30))], 1), arc(0.5, y0, 0.460, H - y0 - 0.02, 0, 180, 40)]); s.poly(m, INK); n = 9
    for k in range(n):
        a, b = 0.075 + 0.85 * k / n, 0.075 + 0.85 * (k + 1) / n; c = (a + b) / 2; top = y0 + 0.055 * math.sin((c - 0.04) / 0.92 * math.pi) + 0.012; low = y0 + (H - y0 - 0.055) * math.sqrt(max(0, 1 - ((c - 0.5) / 0.445) ** 2)); col = CORN if k == 6 else BONE
        s.poly([(a + 0.006, top), (b - 0.006, top), (c, top + (low - top) * 0.60)], col)
        if 0 < k < n - 1:
            s.poly([(a - 0.040, low - 0.010), (b - 0.055, low - 0.010), (c - 0.047, low - (low - top) * 0.50)], BONE)
    return s.done()


def junk(w, h, k):
    """What the wind took: a sofa, a guitar, a hen, a garden shed."""
    s = Sheet(w, h); H = h / w
    if k == 0:
        s.box(0.06, H * 0.10, 0.88, H * 0.55, 0.09, RED, INK, 0.030); s.box(0.02, H * 0.36, 0.17, H * 0.45, 0.07, RED, INK, 0.030); s.box(0.81, H * 0.36, 0.17, H * 0.45, 0.07, RED, INK, 0.030); s.box(0.17, H * 0.50, 0.33, H * 0.26, 0.04, CORAL, INK, 0.026); s.box(0.50, H * 0.50, 0.33, H * 0.26, 0.04, CORAL, INK, 0.026)
        for x in (0.10, 0.86):
            s.box(x, H * 0.80, 0.05, H * 0.17, 0.01, INK)
        for x in (0.27, 0.44, 0.61, 0.78):
            s.oval(x - 0.02, H * 0.28, 0.014, 0.014, INK)
        s.line([(0.62, H * 0.74), (0.66, H * 0.86), (0.70, H * 0.78)], CORN, 0.010)
    elif k == 1:
        s.line([(0.5, 0.20), (0.5, H * 0.62)], INK, 0.085); s.line([(0.5, 0.20), (0.5, H * 0.62)], "#b86a34", 0.052); s.poly([(0.36, 0.02), (0.66, 0.08), (0.62, 0.36), (0.38, 0.36)], RED, INK, 0.040); b = [(0.5, H * 0.52), (0.72, H * 0.50), (0.95, H * 0.44), (0.80, H * 0.68), (0.97, H * 0.96), (0.52, H * 0.88), (0.05, H * 0.985), (0.20, H * 0.70), (0.03, H * 0.52), (0.30, H * 0.56)]; s.poly(b, COBALT, INK, 0.050); s.box(0.38, H * 0.64, 0.24, 0.10, 0.02, BONE, INK, 0.024); s.box(0.38, H * 0.75, 0.24, 0.10, 0.02, BONE, INK, 0.024)
        for x in (0.45, 0.5, 0.55):
            s.line([(x, 0.1), (x, H * 0.80)], BONE, 0.006)
    elif k == 2:
        s.oval(0.46, H * 0.60, 0.34, H * 0.27, BONE, INK, 0.030); s.poly([(0.18, H * 0.55), (0.02, H * 0.16), (0.14, H * 0.24), (0.17, H * 0.08), (0.36, H * 0.42)], BONE, INK, 0.030); s.poly([(0.58, H * 0.52), (0.62, H * 0.20), (0.84, H * 0.20), (0.80, H * 0.62)], BONE); s.oval(0.73, H * 0.24, 0.13, 0.13, BONE, INK, 0.028); s.poly([(0.62, H * 0.13), (0.64, 0.01), (0.71, 0.075), (0.76, 0.0), (0.80, 0.075), (0.88, 0.03), (0.85, H * 0.15)], RED, INK, 0.024); s.poly([(0.85, H * 0.22), (0.99, H * 0.27), (0.85, H * 0.32)], CORN, INK, 0.022); s.oval(0.76, H * 0.23, 0.050, 0.055, "#ffffff", INK, 0.018); s.oval(0.77, H * 0.24, 0.014, 0.014, INK); s.poly([(0.28, H * 0.50), (0.60, H * 0.52), (0.44, H * 0.80), (0.14, H * 0.74)], PEACH, INK, 0.026)
        for x in (0.40, 0.55):
            s.line([(x, H * 0.85), (x - 0.03, H * 0.97)], INK, 0.020); s.line([(x - 0.09, H * 0.97), (x + 0.05, H * 0.97)], INK, 0.016)
    else:
        s.poly([(0.10, H * 0.42), (0.90, H * 0.42), (0.86, H * 0.98), (0.14, H * 0.98)], GRASS, INK, 0.030)
        for x in np.arange(0.22, 0.85, 0.11):
            s.line([(x, H * 0.44), (x, H * 0.96)], INK, 0.006)
        s.poly([(0.01, H * 0.46), (0.5, 0.02), (0.99, H * 0.46)], RED, INK, 0.034); s.box(0.36, H * 0.56, 0.28, H * 0.42, 0.01, INK); s.oval(0.46, H * 0.68, 0.030, 0.036, BONE); s.oval(0.55, H * 0.68, 0.030, 0.036, BONE); s.oval(0.467, H * 0.685, 0.011, 0.014, INK); s.oval(0.557, H * 0.685, 0.011, 0.014, INK); s.oval(0.5, H * 0.28, 0.07, 0.07, BONE, INK, 0.022)
    return s.done()


def poster(w, h, k):
    """Bills on the walls. Pictures only."""
    s = Sheet(w, h, (JADE, PEACH, COBALT)[k]); H = h / w
    if k == 0:                                                               # a dog of a wind
        s.dots(0, 0, 1, H, BOTTLE, 0.050, 0.0, 0.60)
        for i in range(8):
            y = 0.16 + i * 0.098; w_ = 0.38 - i * 0.040; x = 0.54 + 0.035 * math.sin(i * 1.7); s.oval(x, y, w_ + 0.016, 0.066, INK); s.oval(x, y, w_, 0.050, BONE if i % 2 else MINT)
        for sg in (-1, 1):
            s.oval(0.54 + sg * 0.12, 0.27, 0.060, 0.064, "#ffffff", INK, 0.020); s.oval(0.54 + sg * 0.11, 0.28, 0.020, 0.022, INK)
        s.box(0.33, 0.52, 0.38, 0.070, 0.03, RED, INK, 0.022); s.line([(0.40, 0.56), (0.18, 0.86), (0.24, 1.08)], INK, 0.018); s.box(0.12, 1.03, 0.30, 0.22, 0.08, BONE, INK, 0.030); s.line([(0.22, 1.03), (0.22, 1.16)], INK, 0.010); s.line([(0.31, 1.03), (0.31, 1.16)], INK, 0.010); s.box(0.15, 1.24, 0.24, 0.30, 0.02, COBALT, INK, 0.030)
    elif k == 1:                                                             # milking time
        s.dots(0, 0, 1, H, CORAL, 0.050, 0.62, 0.0); s.oval(0.5, 0.20, 0.52, 0.26, SLATE, INK, 0.034); s.oval(0.5, 0.42, 0.24, 0.17, CORAL, INK, 0.030)
        for x in (0.40, 0.60):
            s.box(x - 0.045, 0.52, 0.09, 0.17, 0.045, CORAL, INK, 0.026)
        bolt(s, 0.40, 0.86, 0.13, 0.30, CORN, INK, 0.024); s.box(0.52, 0.60, 0.30, 0.20, 0.08, BONE, INK, 0.028); s.box(0.72, 0.62, 0.26, 0.15, 0.02, RED, INK, 0.028); s.box(0.24, 1.02, 0.36, 0.30, 0.05, MINT, INK, 0.032); s.box(0.21, 0.98, 0.42, 0.06, 0.02, BONE, INK, 0.024)
    else:                                                                    # crossed pipes
        burst(s, 0.5, 0.66, 1.5, COBALT, "#1a38b4", 20)
        for sg in (-1, 1):
            for i in range(5):
                x = 0.5 + sg * (0.30 - i * 0.075); L_ = 0.62 - i * 0.075; s.line([(x + sg * 0.12, 0.34), (x + sg * 0.12 - sg * L_ * 0.62, 0.34 + L_)], INK, 0.048); s.line([(x + sg * 0.12, 0.34), (x + sg * 0.12 - sg * L_ * 0.62, 0.34 + L_)], (CORN, BONE)[i % 2], 0.028)
        s.oval(0.5, 0.80, 0.23, 0.21, BONE, INK, 0.034); s.box(0.38, 0.95, 0.24, 0.15, 0.03, BONE, INK, 0.030); s.box(0.40, 0.90, 0.20, 0.10, 0.0, BONE)
        for sg in (-1, 1):
            s.oval(0.5 + sg * 0.09, 0.81, 0.060, 0.066, INK)
        s.poly([(0.5, 0.87), (0.525, 0.92), (0.475, 0.92)], INK); [s.line([(x, 0.98), (x, 1.08)], INK, 0.010) for x in (0.44, 0.5, 0.56)]
    s.box(0, 0, 1, H, 0.0, None, INK, 0.030); return s.done()


def claw(w, h):
    """A breaking wave, cut from paper: foam with fingers, blue ribs behind."""
    s = Sheet(w, h, ss=2); H = h / w; n = 5
    for k in range(-1, n + 1):
        x0 = (k + 0.1) / n; W = 1.0 / n; back = [(x0 - 0.35 * W, H), (x0 + 0.10 * W, H * 0.52), (x0 + 0.45 * W, H * 0.24), (x0 + 0.85 * W, H * 0.16), (x0 + 1.12 * W, H * 0.28), (x0 + 1.18 * W, H * 0.44), (x0 + 0.98 * W, H * 0.34), (x0 + 0.80 * W, H * 0.42), (x0 + 0.86 * W, H * 0.72), (x0 + 1.30 * W, H)]; s.poly(back, COBALT, INK, 0.007)
        for j in range(3):
            u = 0.16 * j; s.line([(x0 + (0.02 + u) * W, H), (x0 + (0.22 + u) * W, H * 0.62), (x0 + (0.50 + u * 0.6) * W, H * 0.30)], SKY, 0.0042, 0.0016)
        foam = [(0.36, 0.34), (0.52, 0.23), (0.72, 0.17), (0.94, 0.20), (1.10, 0.29), (1.20, 0.42), (1.20, 0.56), (1.08, 0.48), (0.95, 0.43), (0.82, 0.47)]
        for grow, col in ((0.0040, INK), (0.0, BONE)):
            for i, (u, v) in enumerate(foam):
                s.oval(x0 + u * W, H * v, 0.0155 + 0.003 * (i % 2) + grow, 0.0155 + 0.003 * (i % 2) + grow, col)
        for u, v in ((1.25, 0.60), (1.10, 0.56), (0.96, 0.52), (1.32, 0.34)):
            s.oval(x0 + u * W, H * v, 0.0062, 0.0062, BONE, INK, 0.0040)
    s.box(0, H * 0.93, 1, H * 0.1, 0, COBALT); return s.done()


def tuft(w, h):
    """Grass that will not be told, with daisies."""
    s = Sheet(w, h, ss=2); H = h / w; r = np.random.default_rng(6)
    for lay, col in enumerate((BOTTLE, "#2f9a3c", GRASS)):
        for i in range(74):
            x = r.uniform(-0.01, 1.01); y = H * r.uniform((0.05, 0.28, 0.45)[lay], (0.40, 0.55, 0.70)[lay]); b = 0.0075; q = r.uniform(-0.030, 0.045); s.poly([(x - b, H), (x + q * 0.45 - b * 0.7, (H + y) / 2), (x + q, y), (x + q * 0.45 + b * 0.7, (H + y) / 2), (x + b, H)], col, INK if lay else None, 0.0030)
    for i in range(9):
        x = (i + r.uniform(0.2, 0.8)) / 9; y = H * r.uniform(0.18, 0.42); s.line([(x, y), (x - 0.01, H)], INK, 0.0030); s.poly(spiky(x, y, 0.008, 0.021, 9, r.uniform(0, 1)), BONE, INK, 0.0032); s.oval(x, y, 0.0075, 0.0075, CORN)
    return s.done()


def nag(w, h):
    """The head of an oil pump: a horse that worked itself to the bone. Looks to the left; the grass has moved in."""
    s = Sheet(w, h, ss=2); H = h / w; sk = [(0.96, H * 0.20), (0.80, H * 0.05), (0.62, H * 0.03), (0.42, H * 0.20), (0.20, H * 0.46), (0.05, H * 0.66), (0.035, H * 0.80), (0.13, H * 0.86), (0.30, H * 0.80), (0.50, H * 0.70), (0.66, H * 0.72), (0.86, H * 0.86), (0.965, H * 0.62)]; s.poly(sk, "#d8cbb0", INK, 0.032); s.dots(0.3, 0.0, 1, H, "#a8845e", 0.030, 0.0, 0.62, mask=lambda x, y: y > H * 0.30 + 0.25 * (0.5 - x))
    s.poly([(0.16, H * 0.92), (0.34, H * 0.875), (0.52, H * 0.785), (0.68, H * 0.80), (0.86, H * 0.93), (0.70, H * 0.985), (0.40, H * 0.985)], "#d8cbb0", INK, 0.028); s.oval(0.665, H * 0.30, 0.110, 0.100, INK); s.oval(0.150, H * 0.665, 0.048, 0.036, INK, turn=-0.6); s.poly([(0.72, H * 0.52), (0.92, H * 0.46), (0.90, H * 0.60), (0.76, H * 0.64)], INK)
    for k in range(8):
        x = 0.13 + k * 0.050; y = H * (0.848 - 0.021 * k); s.box(x, y - 0.012, 0.038, 0.066, 0.010, BONE, INK, 0.012)
    r = np.random.default_rng(2)
    for cx, cy, n, q in ((0.665, H * 0.33, 16, 0.20), (0.80, H * 0.17, 12, 0.12), (0.82, H * 0.60, 8, 0.10)):
        for i in range(n):
            a = math.radians(-90 + r.uniform(-62, 62)); L_ = q * r.uniform(0.55, 1.0); x = cx + r.uniform(-0.05, 0.05); s.line([(x, cy), (x + 0.5 * L_ * math.cos(a), cy + 0.6 * L_ * math.sin(a)), (x + L_ * math.cos(a) * 1.1, cy + 0.85 * L_ * math.sin(a))], INK, 0.017, 0.007); s.line([(x, cy), (x + 0.5 * L_ * math.cos(a), cy + 0.6 * L_ * math.sin(a)), (x + L_ * math.cos(a) * 1.1, cy + 0.85 * L_ * math.sin(a))], GRASS, 0.009, 0.003)
    s.poly(spiky(0.60, H * 0.17, 0.020, 0.050, 9), BONE, INK, 0.012); s.oval(0.60, H * 0.17, 0.018, 0.018, CORN); return s.done()


def cock(w, h):
    """The weathercock: mohawk, spurs, no idea where the wind comes from."""
    s = Sheet(w, h); H = h / w; s.line([(0.5, H * 0.60), (0.5, H)], INK, 0.022); s.line([(0.06, H * 0.82), (0.94, H * 0.82)], INK, 0.020); s.poly([(0.0, H * 0.82), (0.15, H * 0.74), (0.15, H * 0.90)], RED, INK, 0.018); s.poly([(0.84, H * 0.74), (1.0, H * 0.70), (0.93, H * 0.82), (1.0, H * 0.94), (0.84, H * 0.90)], RED, INK, 0.018)
    for i, (x, y) in enumerate(((0.99, 0.08), (0.96, 0.24), (0.93, 0.40))):
        s.poly([(0.60, H * 0.50), (0.72, H * (y + 0.02)), (x, H * y), (0.80, H * (y + 0.16)), (0.66, H * 0.60)], (RED, CORN, COBALT)[i], INK, 0.022)
    s.poly([(0.22, H * 0.30), (0.36, H * 0.20), (0.46, H * 0.40), (0.72, H * 0.42), (0.66, H * 0.62), (0.44, H * 0.68), (0.28, H * 0.56)], CORN, INK, 0.028); s.oval(0.29, H * 0.24, 0.105, 0.105, CORN, INK, 0.028)
    for i in range(5):
        a = math.radians(-165 + i * 35); s.poly([(0.29 + 0.09 * math.cos(a - 0.3), H * 0.24 + 0.09 * math.sin(a - 0.3)), (0.29 + 0.09 * math.cos(a + 0.3), H * 0.24 + 0.09 * math.sin(a + 0.3)), (0.29 + 0.24 * math.cos(a), H * 0.24 + 0.24 * math.sin(a))], RED, INK, 0.018)
    s.poly([(0.20, H * 0.23), (0.045, H * 0.27), (0.20, H * 0.31)], RED, INK, 0.018); s.oval(0.27, H * 0.225, 0.036, 0.040, "#ffffff", INK, 0.014); s.oval(0.262, H * 0.228, 0.012, 0.014, INK); return s.done()


def ouch(w, h, k):
    """Drum skins that did not ask for this."""
    s = Sheet(w, h, ss=2); c = 0.5; s.oval(c, c, 0.497, 0.497, INK); s.oval(c, c, 0.462, 0.462, (BONE, CORN, CORAL)[k]); s.dots(0, 0.4, 1, 1, (PEACH, "#f08a1a", RED)[k], 0.036, 0.0, 0.66, mask=lambda x, y: math.hypot(x - c, y - c) < 0.45)
    if k == 0:
        for sg in (-1, 1):
            s.line([(c + sg * 0.29, 0.30), (c + sg * 0.10, 0.40), (c + sg * 0.29, 0.48)], INK, 0.032)
        x = np.linspace(-0.22, 0.22, 60); s.line(np.stack([c + x, 0.70 + 0.045 * np.sin(x * 52)], 1), INK, 0.026)
    elif k == 1:
        for sg in (-1, 1):
            s.oval(c + sg * 0.17, 0.38, 0.115, 0.135, BONE, INK, 0.036); s.oval(c + sg * 0.17, 0.30, 0.036, 0.042, INK)
        s.box(c - 0.20, 0.60, 0.40, 0.17, 0.05, INK); [s.box(c - 0.185 + i * 0.075, 0.615, 0.068, 0.14, 0.012, BONE) for i in range(5)]; s.line([(c - 0.19, 0.685), (c + 0.19, 0.685)], INK, 0.010)
    else:
        for sg in (-1, 1):
            s.line([(c + sg * 0.27, 0.28), (c + sg * 0.09, 0.46)], INK, 0.030); s.line([(c + sg * 0.09, 0.28), (c + sg * 0.27, 0.46)], INK, 0.030)
        s.oval(c, 0.68, 0.105, 0.125, INK); s.oval(c, 0.745, 0.060, 0.045, BONE)
    return s.done()


def barn(w, h):
    """The dairy's front: windows for eyes, a door for a mouth."""
    s = Sheet(w, h, ss=2); H = h / w; s.poly([(0.02, H), (0.02, H * 0.46), (0.16, H * 0.20), (0.5, 0.012), (0.84, H * 0.20), (0.98, H * 0.46), (0.98, H)], RED, INK, 0.026)
    for x in np.arange(0.08, 0.97, 0.07):
        s.line([(x, H * (0.42 if 0.2 < x < 0.8 else 0.56)), (x, H)], BLOOD, 0.0042)
    s.line([(0.03, H * 0.46), (0.17, H * 0.215), (0.5, 0.035), (0.83, H * 0.215), (0.97, H * 0.46)], BONE, 0.016)
    for sg in (-1, 1):
        s.box(0.5 + sg * 0.225 - 0.095, H * 0.36, 0.19, H * 0.20, 0.01, INK, BONE, 0.020); s.oval(0.5 + sg * 0.215, H * 0.47, 0.034, 0.040, CORN); s.line([(0.5 + sg * 0.33, H * 0.27), (0.5 + sg * 0.12, H * 0.325)], INK, 0.018)
    s.box(0.24, H * 0.68, 0.52, H * 0.34, 0.03, INK, BONE, 0.022); teeth(s, 0.5, H * 0.70, 0.46, H * 0.115, 6); s.oval(0.5, H * 0.20, 0.050, 0.050, INK, BONE, 0.016); return s.done()


def gust(w, h):
    """A road sign for the wind: curls that point the way."""
    s = Sheet(w, h, ss=2); H = h / w; s.box(0, 0, 1, H, 0.03, INK); s.box(0.012, 0.012, 0.976, H - 0.024, 0.025, BONE)
    for k in range(3):
        x = 0.05 + k * 0.315; s.poly([(x + 0.15, H * 0.14), (x + 0.285, H * 0.50), (x + 0.15, H * 0.86)], (RED, RED, COBALT)[k], INK, 0.014); s.line([(x + 0.005, H * 0.5), (x + 0.165, H * 0.5)], INK, 0.036); s.line([(x + 0.005, H * 0.5), (x + 0.165, H * 0.5)], (RED, RED, COBALT)[k], 0.024)
    return s.done()


def braid(w, h):
    """Red and cream tape, the way riggers mark a rope."""
    s = Sheet(w, h, INK); H = h / w; n = 14
    for k in range(-2, n + 2):
        x = k / n; s.poly([(x, H * 0.90), (x + 0.5 / n, H * 0.90), (x + 0.5 / n + H * 0.7, H * 0.10), (x + H * 0.7, H * 0.10)], RED); s.poly([(x + 0.55 / n, H * 0.90), (x + 0.95 / n, H * 0.90), (x + 0.95 / n + H * 0.7, H * 0.10), (x + 0.55 / n + H * 0.7, H * 0.10)], BONE)
    return s.done()


def gulp(w, h):
    """The bell at the back of the throat has a face too."""
    s = Sheet(w, h); H = h / w; s.oval(0.5, H * 0.55, 0.47, H * 0.43, CORAL, INK, 0.036); s.dots(0, H * 0.4, 1, H, RED, 0.05, 0.0, 0.62, mask=lambda x, y: ((x - 0.5) / 0.43) ** 2 + ((y - H * 0.55) / (H * 0.39)) ** 2 < 1)
    for sg in (-1, 1):
        s.oval(0.5 + sg * 0.17, H * 0.44, 0.13, 0.16, BONE, INK, 0.036); s.oval(0.5 + sg * 0.15, H * 0.47, 0.045, 0.055, INK)
    s.oval(0.5, H * 0.75, 0.10, 0.085, INK); s.oval(0.5, H * 0.78, 0.055, 0.035, BLOOD); return s.done()


CELLS = [("rose0", 400, 400), ("rose1", 400, 400), ("sail0", 150, 700), ("sail1", 150, 700), ("lancet0", 150, 390), ("lancet1", 150, 390), ("lancet2", 150, 390), ("fan0", 230, 230), ("fan1", 230, 230), ("fan2", 230, 230), ("fan3", 230, 230),
         ("weep", 440, 260), ("cow0", 330, 300), ("cow1", 330, 300), ("jar", 220, 220), ("iris0", 240, 240), ("iris1", 240, 240), ("petal", 110, 200), ("moon", 400, 400), ("grin", 500, 360), ("junk0", 240, 150), ("junk1", 120, 280), ("junk2", 200, 190), ("junk3", 190, 230),
         ("poster0", 220, 300), ("poster1", 220, 300), ("poster2", 220, 300), ("claw", 900, 150), ("tuft", 900, 130), ("nag", 340, 280), ("cock", 200, 240), ("ouch0", 220, 220), ("ouch1", 220, 220), ("ouch2", 220, 220), ("barn", 330, 270), ("gust", 420, 110), ("braid", 768, 40), ("gulp", 170, 220)]


def _pack():
    """Tallest first, each at the highest free place, 6 px between neighbors."""
    at, top = {}, np.full(SIZE, 3)
    for name, w, h in sorted(CELLS, key=lambda c: (-c[2], -c[1])):
        y, x = min((int(top[x:x + w + 6].max()), x) for x in range(3, SIZE - w - 2, 4))
        if y + h + 3 > SIZE:
            raise SystemExit("the picture sheet is full at %s (y %d)" % (name, y))
        at[name] = (x, y, w, h); top[x:x + w + 6] = y + h + 6
    return at


AT = _pack()


def cell(name, inset=1.0):
    """(u0, v0, u1, v1) of a picture, v up, times PM."""
    x, y, w, h = AT[name]; return ((x + inset) / SIZE * PM, (1 - (y + h - inset) / SIZE) * PM, (x + w - inset) / SIZE * PM, (1 - (y + inset) / SIZE) * PM)


def _one(name):
    w, h = AT[name][2:]; f = globals()[name.rstrip("0123456789")]
    return name, f(w, h, int(name[-1])) if name[-1].isdigit() else f(w, h)


def pictures(size=SIZE, rev=""):
    a = np.zeros((SIZE, SIZE, 4))
    with multiprocessing.get_context("fork").Pool(6) as pool:
        for name, q in pool.imap_unordered(_one, list(AT)):
            x, y, w, h = AT[name]; a[y:y + h, x:x + w] = q
    a = bleed(a); return tg.out(a[..., :3], None, 0.9, alpha=a[..., 3])


# ------------------------------------------------------------------------------------------------
# what the valley is made of
def _steps(v, cuts, tones, soft=0.012):
    """Flat printed tones: v is cut at `cuts`, with a thin soft edge."""
    r = np.full(v.shape, float(tones[0]))
    for c, a in zip(cuts, tones[1:]):
        r = r + (a - r) * tg.smooth(c - soft, c + soft, v)
    return r


def _screen(size, n, dark):
    """A halftone screen turned by 45 degrees: 1 where there is ink. dark = how much ink, 0 to 1."""
    X, Y = nz.grid(size); u, v = (X + Y) * n, (X - Y) * n; d = np.hypot(u - np.floor(u) - 0.5, v - np.floor(v) - 0.5); r = 0.62 * np.sqrt(np.clip(dark, 0, 1)); return tg.smooth(0.05, -0.05, d - r)


def _col(h):
    return np.asarray(tg.rgb(h)[:3], float)


def _lay(a, k, h):
    """Prints color h over picture a where k is 1."""
    k = np.asarray(k, float)[..., None]; return a * (1 - k) + _col(h) * k


def tulips(size=1024, rev=""):
    """Bulb fields from the air, 120 m a tile: strips of one color each, rows of heads, ditches between. x runs along the rows, which the wind has bent."""
    X, Y = nz.grid(size); bend = 0.018 * np.sin(TWO * X) + 0.010 * np.sin(TWO * (2 * X + 0.3)); R = 12; y = (Y + bend) * R; r = np.floor(y).astype(int) % R; v = y - np.floor(y)
    pal = [_col(q) for q in ("#ff4a2a", "#ff8a6a", "#fbe6c8", "#e02a2a", "#ff6a48", "#c81e34", "#ffb48e", "#ff4a2a", "#f7f0dc", "#ef3a30", "#ff7a4a", "#b81838")]; a = np.stack(pal)[r]; n = tg.n01(size, 6, 5, 11, warp=0.6)
    rows = 7; w = (v - 0.12) / 0.80 * rows; q = w - np.floor(w); c = X * 150 + 0.5 * (np.floor(w) % 2); cu = c - np.floor(c); head = np.hypot((cu - 0.5) * 0.9, q - 0.46); a = a * (0.90 + 0.14 * n)[..., None]; a = _lay(a, tg.smooth(0.40, 0.48, head) * 0.85, "#7a1a22"); a = _lay(a, 0.65 * tg.smooth(0.20, 0.12, np.hypot((cu - 0.42) * 0.9, q - 0.36)), "#fff6e0")
    a = _lay(a, 0.60 * tg.smooth(0.62, 0.66, n) * (tg.smooth(0.40, 0.48, head)), "#2f8a3c"); ditch = np.minimum(v, 1 - v); a = _lay(a, tg.smooth(0.120, 0.100, ditch), "#4aa838"); a = _lay(a, tg.smooth(0.060, 0.045, ditch), INK); return tg.out(a, None, 0.9)


def scales(size=1024, rev=""):
    """The lake, 90 m a tile: water as old woodcuts print it, rows of round scales, some with a foam rim. Deep green."""
    n0 = tg.n01(size, 3, 5, 21, warp=0.8); X, Y = nz.grid(size); X = X + 0.004 * np.sin(TWO * (3 * Y + X)); C, R = 10, 20; best = np.full((size, size), -1.0); a = np.ones((size, size, 3)) * _col(BOTTLE); cols = [_col(q) for q in ("#0b4640", "#0f6656", "#17876e", "#0d564c")]
    for k in range(-1, 5):                                                   # rows from the back to the front
        rr = np.floor(Y * R).astype(int) - k; cy = (rr + 1.0) / R; cx0 = X * C + 0.5 * (rr % 2); ci = np.floor(cx0).astype(int); dx = (cx0 - ci - 0.5) / C; dy = (Y - cy); d = np.hypot(dx, dy) / (0.5 / C) / 1.03; inside = (d < 1) & (dy <= 0); u = rr
        inside &= (u > best) | (best < -0.5) if False else inside
        tone = nz.rand01(rr % R, ci % C, seed=7); ring = (d * 4.2) % 1; band = np.floor(d * 4.2).astype(int); c = np.stack(cols)[(band + (tone * 4).astype(int)) % 4]; c = _lay(c, tg.smooth(0.16, 0.10, np.minimum(ring, 1 - ring)), INK); foam = tone > 0.72; c = _lay(c, foam * tg.smooth(0.76, 0.79, d) * tg.smooth(1.0, 0.96, d), MINT); c = _lay(c, (tone > 0.90) * tg.smooth(0.50, 0.53, d) * tg.smooth(0.74, 0.70, d), BONE); c = _lay(c, tg.smooth(0.955, 0.985, d), INK)
        a = np.where(inside[..., None], c, a)
    a = a * (0.86 + 0.26 * n0)[..., None]; glint = tg.smooth(0.70, 0.71, n0); return tg.out(a * (1 - 0.0 * glint[..., None]), None, 0.9)


def surf(size=1024, rev=""):
    """The tide, 110 m a tile: cobalt combed in long hooks, cream foam that tears into fingers. x runs along the crests."""
    X, Y = nz.grid(size); n = tg.n01(size, 4, 5, 31, warp=0.9); w = 0.045 * np.sin(TWO * (2 * X + 0.6 * np.sin(TWO * Y))) + 0.030 * np.sin(TWO * (3 * X + Y)) + 0.05 * (n - 0.5); y = (Y + w) * 7; r = np.floor(y).astype(int) % 7; v = y - np.floor(y); a = np.stack([_col(q) for q in ("#1a36b8", "#2148e0", "#16309c", "#2a5cf0", "#1c3cc4", "#2148e0", "#122a88")])[r]
    for f, h, k in ((3, 0.055, "#0c1c66"), (6, 0.030, "#6f9bff")):
        q = (v * f + 0.25 * np.sin(TWO * (X * 5 + r * 0.37))) % 1; a = _lay(a, 0.8 * tg.smooth(h * 2.2, h, np.abs(q - 0.5)) * (v > 0.25), k)
    lip = 0.16 + 0.10 * np.sin(TWO * (X * 9 + r * 0.31)) + 0.05 * np.sin(TWO * (X * 23 + r * 0.7)); on = tg.smooth(-0.22, 0.10, nz.fbm2(X * 5, np.floor(y) % 7 * 3.7, 3, seed=33, period=5)); lip = lip * on; on = tg.smooth(0.10, 0.16, on); a = _lay(a, on * tg.smooth(lip + 0.055, lip + 0.035, v), INK); a = _lay(a, on * tg.smooth(lip + 0.02, lip, v), BONE); a = _lay(a, on * tg.smooth(0.05, 0.03, np.abs(v - lip * 0.45)) * (np.sin(TWO * (X * 30)) > 0.2), SKY)
    f1, _, cid = nz.tile_worley(size, 26, 34); a = _lay(a, (nz.rand01(cid, seed=3) > 0.80) * tg.smooth(0.016, 0.010, f1), BONE); return tg.out(a, None, 0.9)


def stone(size=1024, rev=""):
    """Cut stone, 32 m a tile, neutral: big blocks, engraved shade that follows the light, moss in the joints, chips. Tinted by the vertex color."""
    X, Y = nz.grid(size); R, C = 10, 5; r = np.floor(Y * R).astype(int); x = X * C + 0.5 * (r % 2); c = np.floor(x).astype(int) % C; u, v = x - np.floor(x), Y * R - r; e = np.minimum(np.minimum(u, 1 - u) * R / C, np.minimum(v, 1 - v)); tone = nz.rand01(r, c, seed=5); n = tg.n01(size, 4, 6, 41, warp=0.7); m = tg.n01(size, 18, 3, 42)
    val = _steps(0.42 * tone + 0.42 * n + 0.16 * m, (0.36, 0.50, 0.64), (0.66, 0.76, 0.85, 0.94)); a = np.dstack([val, val * 0.985, val * 0.945]); hatch = np.abs(((X * 3 + Y * 5) * 22) % 1 - 0.5); shade = np.clip(1.7 * (0.50 - n) + 0.35 * (v < 0.30), 0, 1); a = _lay(a, 0.60 * tg.smooth(0.46 * shade + 0.02, 0.46 * shade - 0.05, hatch) * (shade > 0.08), "#4a5a58")
    a = _lay(a, 0.6 * tg.smooth(0.20, 0.16, e) * (v > 0.5), "#ffffff"); a = _lay(a, tg.smooth(0.075, 0.050, e), "#26403e"); a = _lay(a, 0.75 * tg.smooth(0.60, 0.64, n) * tg.smooth(0.16, 0.10, e + 0.05 * m), "#5aa04a"); crack = tg.smooth(0.950, 0.978, nz.tile_ridged(size, 4, 5, seed=45)) * tg.smooth(0.45, 0.6, tg.n01(size, 3, 3, 46)); a = _lay(a, 0.9 * crack, INK); return tg.out(a, None, 0.9)


def flesh(size=1024, rev=""):
    """The throat, 30 m a tile: wet red muscle in hoops, white shines, dots in the hollows. x runs down the gullet."""
    X, Y = nz.grid(size); n = tg.n01(size, 4, 5, 51, warp=0.8); w = 0.030 * np.sin(TWO * (3 * Y + X)) + 0.020 * np.sin(TWO * (5 * Y)) + 0.03 * (n - 0.5); q = (X + w) * 5; v = q - np.floor(q); hill = 0.5 - 0.5 * np.cos(TWO * v); val = 0.72 * hill + 0.28 * n; a = np.stack([_col(c) for c in ("#8a0f22", "#c41e2a", "#f03a2c", "#ff6a4a")])[(val > 0.30).astype(int) + (val > 0.55) + (val > 0.80)]
    a = _lay(a, 0.75 * _screen(size, 44, np.clip(1.5 * (0.46 - val), 0, 0.62)), "#4a0716"); shine = tg.smooth(0.070, 0.045, np.abs(v - 0.40 - 0.05 * np.sin(TWO * Y * 4))) * tg.smooth(0.15, 0.45, np.sin(TWO * (Y * 7 + np.floor(q) * 0.37)) * np.sin(TWO * (Y * 3 + 0.2))); a = _lay(a, shine, "#fff0dc"); a = _lay(a, tg.smooth(0.060, 0.035, np.minimum(v, 1 - v)), "#2a0410")
    f1, f2, cid = nz.tile_worley(size, 16, 53); bud = (nz.rand01(cid, seed=6) > 0.86); a = _lay(a, bud * tg.smooth(0.026, 0.021, f1), "#2a0410"); a = _lay(a, bud * tg.smooth(0.019, 0.015, f1), "#ff9a7a"); return tg.out(a, None, 0.9)


def storm(size=1024, rev=""):
    """The skin of the weather, 60 m a tile: bands of slate, jade and cream that run along x, cut by ink like a woodblock print."""
    X, Y = nz.grid(size); n = tg.n01(size, 3, 5, 61, warp=1.1); w = 0.060 * np.sin(TWO * (X + 0.3 * np.sin(TWO * Y))) + 0.028 * np.sin(TWO * (2 * X - Y)) + 0.07 * (n - 0.5); y = (Y + w) * 9; r = np.floor(y).astype(int) % 9; v = y - np.floor(y); a = np.stack([_col(c) for c in ("#2c6a68", "#3f8f84", "#d8f0dc", "#1d5452", "#5fb8a0", "#fbf1da", "#2c6a68", "#8fd8bc", "#17474a")])[r]
    f = (v * 4 + 0.35 * np.sin(TWO * (X * 3 + r * 0.41))) % 1; a = _lay(a, 0.55 * tg.smooth(0.10, 0.05, np.abs(f - 0.5)) * tg.smooth(-0.1, 0.3, np.sin(TWO * (X * 4 + r * 0.29))), INK); a = _lay(a, 0.50 * _screen(size, 46, np.clip(0.75 * v, 0, 0.55)), "#123c40"); thick = 0.055 + 0.045 * np.sin(TWO * (X * 2 + r * 0.23)); a = _lay(a, tg.smooth(thick + 0.02, thick, np.minimum(v, 1 - v)), INK); return tg.out(a, None, 0.9)


def timber(size=512, rev=""):
    """Tarred boards, 8 m a tile, along x. Neutral, tinted."""
    X, Y = nz.grid(size); r = np.floor(Y * 6).astype(int); v = Y * 6 - r; tone = nz.rand01(r, seed=2); g = nz.fbm2(X * 3, Y * 46, 4, seed=63, period=None) if False else np.sin(TWO * (Y * 40 + 0.8 * np.sin(TWO * (X + tone)) + 0.3 * np.sin(TWO * 3 * X))); n = tg.n01(size, 5, 4, 64); val = 0.74 + 0.16 * tone + 0.10 * (n - 0.5); a = np.ones((size, size, 3)) * val[..., None] * [1.0, 0.95, 0.88]; a = _lay(a, 0.45 * tg.smooth(0.72, 0.86, g), INK); a = _lay(a, tg.smooth(0.075, 0.045, np.minimum(v, 1 - v)), INK); q = (X + tone) % 1; a = _lay(a, tg.smooth(0.008, 0.005, np.abs(q - 0.5)), INK)
    for d in (0.03, -0.03):
        a = _lay(a, tg.smooth(0.016, 0.011, np.hypot(q - 0.5 - d, (v - 0.5) / 6)), INK)
    return tg.out(a, None, 0.9)


def iron(size=512, rev=""):
    """Old paint on old steel, 6 m a tile: chipped to red lead, scratched. Neutral, tinted."""
    n = tg.n01(size, 5, 5, 71, warp=0.6); g = tg.n01(size, 24, 4, 72); val = 0.84 + 0.12 * n + 0.08 * (g - 0.5); a = np.ones((size, size, 3)) * val[..., None]; q = 0.62 * n + 0.38 * g; a = _lay(a, 0.9 * tg.smooth(0.650, 0.662, q), INK); a = _lay(a, tg.smooth(0.668, 0.680, q), "#c8603a"); return tg.out(a, None, 0.9)


def flat_paint(size=256, rev=""):
    n = tg.n01(size, 5, 5, 2); g = tg.n01(size, 40, 2, 3); return tg.out(np.ones((size, size, 3)) * (0.85 + 0.15 * n + 0.05 * (g - 0.5))[..., None], None, 0.9)


def slates(size=512, rev=""):
    """Roof slates like fish scales, 12 m a tile. Neutral, tinted."""
    X, Y = nz.grid(size); a = np.ones((size, size, 3)) * 0.5; C, R = 8, 10
    for k in (0, 1):                                                         # the row itself, then the tails of the row above
        rr = np.floor(Y * R).astype(int) + k; top = (rr + 1.0) / R; cx = X * C + 0.5 * (rr % 2); ci = np.floor(cx).astype(int); dx = (cx - ci - 0.5); dy = (top - Y) * R; edge = 0.9 + 0.62 * np.sqrt(np.clip(1 - (dx * 1.98) ** 2, 0, 1)); inside = (dy >= 0) & (dy < edge); tone = nz.rand01(rr % R, ci % C, seed=8); c = np.ones((size, size, 3)) * (0.72 + 0.28 * tone)[..., None]; c = _lay(c, tg.smooth(edge - 0.16, edge - 0.10, dy), INK); c = _lay(c, tg.smooth(0.47, 0.485, np.abs(dx)), INK); a = np.where(inside[..., None], c, a)
    return tg.out(a, None, 0.9)


def mud(size=1024, rev=""):
    """Where the oil was, 80 m a tile: black pools with a rainbow skin, moss that takes the place back, small daisies."""
    X, Y = nz.grid(size); n = tg.n01(size, 3, 6, 81, warp=1.0); m = tg.n01(size, 22, 3, 82); val = 0.75 * n + 0.25 * m; a = np.stack([_col(c) for c in ("#1f5a34", "#2f7a3a", "#4c9c3a", "#7cc040")])[(val > 0.42).astype(int) + (val > 0.54) + (val > 0.66)]; a = _lay(a, 0.6 * _screen(size, 58, np.clip(1.5 * (0.52 - val), 0, 0.6)), "#0c2c26"); p = tg.n01(size, 4, 4, 85, warp=0.7); a = _lay(a, tg.smooth(0.585, 0.592, p), "#c8e060"); a = _lay(a, tg.smooth(0.600, 0.607, p), "#0a0e18")
    q = (p * 26 + 0.4 * n) % 1; film = tg.smooth(0.655, 0.67, p) * tg.smooth(0.16, 0.08, np.abs(q - 0.5)); hue = (np.floor(p * 26 + 0.4 * n) % 4).astype(int); a = np.where((film > 0.5)[..., None], np.stack([_col(c) for c in (CORAL, SKY, "#7af0c0", CORN)])[hue], a); f1, _, cid = nz.tile_worley(size, 18, 86); up_ = (nz.rand01(cid, seed=4) > 0.62) * (p < 0.57); a = _lay(a, up_ * tg.smooth(0.0085, 0.0070, f1), INK); a = _lay(a, up_ * tg.smooth(0.0068, 0.0055, f1), BONE); a = _lay(a, up_ * tg.smooth(0.0026, 0.0018, f1), CORN); return tg.out(a, None, 0.9)


# ------------------------------------------------------------------------------------------------ the sky
def sky(path, W=2048, H=1024):
    """Column 0 looks north, a quarter further is east. We are in the eye of a cyclone: a cream hole overhead, jade arms that wind out of it, a warm gap along the horizon."""
    ss = 2; w, h = W * ss, H * ss; az = (np.arange(w) + 0.5) / w * TWO; el = 90 - (np.arange(h) + 0.5) / h * 180; A, E = np.meshgrid(az.astype(np.float32), el.astype(np.float32)); r = np.maximum(90 - E, 0.5); rn = np.clip(r / 90, 0, 1.2); e = np.radians(E); D = np.stack([np.sin(A) * np.cos(e), np.sin(e), np.cos(A) * np.cos(e)], 2)
    f = np.zeros((h, w), np.float32); k_ = 4; q = D[::k_, ::k_]; lo = nz.fbm3(q[..., 0] * 2.2 + 3, q[..., 1] * 2.2, q[..., 2] * 2.2, 5, seed=17); im = Image.fromarray(lo.astype(np.float32)); f = np.asarray(im.resize((w, h), Image.BICUBIC)); f = np.nan_to_num(f)
    th = A * 3 + 5.2 * np.log(np.maximum(r, 3) / 90.0) * 1.35 + 2.6 * f; v = 0.5 + 0.5 * np.sin(th) + 0.42 * f + 0.10 * np.sin(th * 3 + 1.0); dark = tg.smooth(0.10, 0.78, rn); val = v * 0.62 + 0.48 * (1 - dark) + 0.02
    tones = [_col(c) for c in ("#0f4c48", "#177a68", "#38b08e", "#86dcb8", "#cdf4da", BONE)]; cuts = (0.20, 0.36, 0.53, 0.70, 0.86); C = np.ones((h, w, 3)) * tones[0]
    gy, gx = np.gradient(val); slope = np.hypot(gy, gx / np.maximum(np.cos(e), 0.08)) + 1e-6
    for c, tn in zip(cuts, tones[1:]):
        C = np.where((val > c)[..., None], tn, C)
    for c, wd in zip(cuts, (2.6, 5.0, 4.2, 3.4, 2.4)):                       # ink where two tones meet, thicker on the arms
        line = np.abs(val - c) / slope < wd * (0.65 + 0.6 * np.sin(A * 5 + r * 0.21)); C = np.where((line & (r > 9))[..., None], _col("#083430"), C)
    rows = 180 / 0.62; rr = E / 180 * rows; jj = np.floor(rr); cc = np.degrees(A) / 0.62 + 0.5 * (jj % 2); dot = np.hypot(cc - np.floor(cc) - 0.5, rr - jj - 0.5); step = np.clip((0.40 - val) * 2.2, 0, 0.75) * (E < 62); C = _lay(C, 0.55 * tg.smooth(0.06, -0.06, dot - 0.62 * step), "#06302e")
    warm = tg.smooth(17.0, 4.0, E + 5.0 * f); W0 = np.stack([_col(c) for c in ("#ffb489", "#ffd0a6", "#ffe8c8")]); band = np.clip(((14 - E) / 5.0 + 0.6 * f), 0, 2.99).astype(int); edge = E < 11.5 + 6.5 * f + 1.6 * np.sin(A * 9 + 1) + 0.8 * np.sin(A * 23); C = np.where(edge[..., None], W0[band], C); rim = np.abs(E - (11.5 + 6.5 * f + 1.6 * np.sin(A * 9 + 1) + 0.8 * np.sin(A * 23))) < 0.42; C = np.where(rim[..., None], _col("#083430"), C); del warm
    im = Image.fromarray((np.clip(C, 0, 1) * 255).astype(np.uint8)).convert("RGBA"); d = ImageDraw.Draw(im); px = w / 360.0; rg = np.random.default_rng(9)
    def stroke(p, col, a, b):
        p = np.asarray(p, float); L_ = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]); n = max(2, int(L_[-1] / 1.5)); u = np.linspace(0, L_[-1], n); x, y, wd = np.interp(u, L_, p[:, 0]), np.interp(u, L_, p[:, 1]), np.linspace(a, b, n)
        for i, j, k in zip(x, y, wd):
            for sh in (-w, 0, w):
                if -30 < i + sh < w + 30:
                    d.ellipse([i + sh - k, j - k, i + sh + k, j + k], fill=_c(col))
    for i in range(30):                                                      # scrolls under the cloud wall, as if the wind had a signature
        a0 = rg.uniform(0, 360); e0 = rg.uniform(14, 33); R = rg.uniform(1.6, 4.2); sg = rg.choice([-1, 1]); t_ = np.linspace(0, 1.75 * TWO, 80); q = R * (1 - 0.88 * t_ / t_[-1]); cx, cy = a0 * px, (90 - e0) * px; p = np.stack([cx + sg * q * np.cos(t_ - 1.57) * px, cy + q * np.sin(t_ - 1.57) * px], 1); tail = np.stack([cx - sg * np.linspace(R * 3.4, 0, 20) * px, cy - R * px + 0.35 * R * px * np.linspace(1, 0, 20) ** 2], 1); p = np.concatenate([tail, p]); stroke(p, "#083430", 7.5, 4.0); stroke(p, BONE if i % 3 else CORAL, 4.2, 1.6)
    C = np.asarray(im, float)[..., :3] / 255; n1 = f; ridge = 1.6 + 3.4 * np.clip(n1 + 0.35, 0, 1) + 0.5 * np.sin(A * 31) * np.sin(A * 7); C = np.where((E < ridge + 0.35)[..., None] & (E > -2)[..., None], _col("#083430"), C); C = np.where((E < ridge)[..., None], _col("#e8896a"), C); r2 = 0.6 + 2.2 * np.clip(0.4 - n1, 0, 1); C = np.where((E < r2)[..., None], _col("#f2a884"), C); hz = tg.smooth(0.5, -0.6, E)[..., None]; C = C * (1 - hz) + _col("#ffd0ac") * hz
    C = C.reshape(H, ss, W, ss, 3).mean((1, 3)); os.makedirs(os.path.dirname(path), exist_ok=True); Image.fromarray((np.clip(C, 0, 1) * 255 + 0.5).astype(np.uint8)).save(path); return path


if __name__ == "__main__":                                                  # python3 windfall_art.py <folder> [pics] [sky] [stuff]: look at the sheets
    out = sys.argv[1]; os.makedirs(out, exist_ok=True); want = sys.argv[2:] or ["pics", "sky", "stuff"]; im = lambda q, n: Image.fromarray((np.clip(q, 0, 1) * 255).astype(np.uint8)).save(os.path.join(out, n))  # noqa: E731
    if "sky" in want:
        sky(os.path.join(out, "sky.png"))
    if "pics" in want:
        a = pictures(); bg = np.array([0.45, 0.50, 0.55]); k = a["alpha"][..., None]; im(a["albedo"] * k + bg * (1 - k), "pictures.png")
    if "stuff" in want:
        g = lambda f: f()["albedo"]; sm = lambda f: np.concatenate([f()["albedo"]] * 2, 1) if False else np.tile(f()["albedo"], (2, 2, 1))  # noqa: E731
        im(np.concatenate([np.concatenate([g(tulips), g(scales), g(surf), g(stone)], 1), np.concatenate([g(flesh), g(storm), g(mud), np.concatenate([np.concatenate([g(timber), g(iron)], 1), np.concatenate([g(slates), np.tile(g(flat_paint), (2, 2, 1))], 1)])], 1)]), "stuff.png")
