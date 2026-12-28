"""Painted pictures for STAR JAR, all drawn here: the star and its moods, the plasma vessel, ice, concrete, fields of solar panels, the penguin band, the sky.
Zine rules: ink outline, few flat colors, halftone dots. No words, no numbers, no logos."""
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

INK, BONE, PINK, ROSE, WINE, ORANGE, YELLOW, LIME, ICE, SKYBLUE, DEEP, VIOLET, COPPER = (
    "#140a1e", "#f6ecd2", "#ff2e88", "#ff7ab0", "#7a1250", "#ff8a1f", "#ffe11f", "#b8dc1e", "#c8f6ff", "#4fd0f0", "#123a6e", "#3a1e66", "#e0763a")
PM, SIZE = 100.0, 2048                                                       # atlas pictures carry UVs times PM with tile = PM: the preview then picks the right mip
TWO = 2 * math.pi


def rev(fn):
    """Changes when a picture's code changes, so the texture cache cannot serve an old one."""
    src = open(__file__).read(); mark = "# what the plant " + "is made of"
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
def door(w, h):
    """The furnace face round the way in: goggles, soot, a mouth that is the hole (center 0.5, 0.60, radius 0.262)."""
    s = Sheet(w, h, ss=2); H = h / w; cx, cy, R = 0.5, 0.60, 0.262
    s.poly(spiky(cx, 0.53, 0.40, 0.495, 22, 0.07), PINK, INK, 0.018); s.oval(cx, 0.53, 0.415, 0.415, VIOLET, INK, 0.022)
    s.dots(0.08, 0.5, 0.92, H, INK, 0.021, 0.05, 0.50, mask=lambda x, y: math.hypot(x - cx, y - 0.53) < 0.40)
    for sg in (-1, 1):
        x, y = cx + sg * 0.185, 0.245; s.oval(x, y, 0.150, 0.150, INK); s.oval(x, y, 0.128, 0.128, COPPER); s.oval(x, y, 0.104, 0.104, INK); s.oval(x, y, 0.094, 0.094, YELLOW)
        s.dots(x - 0.1, y - 0.1, x + 0.1, y + 0.1, ORANGE, 0.018, 0.0, 0.55, mask=lambda u, v, x=x, y=y: math.hypot(u - x, v - y) < 0.092)
        s.oval(x - sg * 0.030, y + 0.022, 0.036, 0.036, INK); s.oval(x - sg * 0.030 - 0.012, y + 0.008, 0.010, 0.010, BONE)
        for k in range(10):
            q = TWO * k / 10; s.oval(x + 0.117 * math.cos(q), y + 0.117 * math.sin(q), 0.008, 0.008, INK)
        s.line([(cx + sg * 0.33, 0.075), (cx + sg * 0.055, 0.170)], INK, 0.026, 0.016)
    s.line([(cx - 0.045, 0.245), (cx + 0.045, 0.245)], INK, 0.022)
    s.oval(cx, cy, R + 0.060, R + 0.060, INK); s.oval(cx, cy, R + 0.046, R + 0.046, PINK)
    for k in range(24):
        q = TWO * (k + 0.5) / 24; u = np.array([math.cos(q), math.sin(q)]); n = np.array([-u[1], u[0]]); b, t_ = np.array([cx, cy]) + u * (R + 0.030), np.array([cx, cy]) + u * (R - (0.050 if k % 2 else 0.030)); s.poly([tuple(b - n * 0.034), tuple(b + n * 0.034), tuple(t_)], BONE, INK, 0.012)
    s.oval(cx, cy, R - 0.052, R - 0.052, "cut")
    m = Image.new("L", s.im.size, 0); a = np.asarray(s.im).copy(); yy, xx = np.mgrid[0:a.shape[0], 0:a.shape[1]] / float(s.k); hole = np.hypot(xx - cx, yy - cy) < R - 0.052; a[hole] = 0; del m; s.im = Image.fromarray(a)
    return s.done()


def penguin(w, h, k):
    """The house band of the cold room: a singer, a guitarist and a drummer who never noticed they froze."""
    s = Sheet(w, h); H = h / w; hair = (PINK, LIME, ORANGE)[k]; cx = 0.5
    for i in range(7):                                                       # the mohawk
        q = math.radians(-150 + i * 20); b = (cx + 0.15 * math.cos(q), 0.42 + 0.17 * math.sin(q)); L = 0.27 + 0.05 * (i % 2); e = (cx + L * math.cos(q) * 1.15, 0.36 + (L + 0.05) * math.sin(q)); n = np.array([-math.sin(q), math.cos(q)]) * 0.055
        s.poly([(b[0] - n[0], b[1] - n[1]), (b[0] + n[0], b[1] + n[1]), e], hair, INK, 0.022)
    s.oval(cx - 0.13, H - 0.055, 0.12, 0.045, ORANGE, INK, 0.022); s.oval(cx + 0.13, H - 0.055, 0.12, 0.045, ORANGE, INK, 0.022)
    s.oval(cx, 0.86, 0.325, 0.44, INK); s.oval(cx, 0.94, 0.225, 0.325, BONE); s.dots(0.2, 0.75, 0.8, 1.26, SKYBLUE, 0.034, 0.0, 0.55, "x", lambda x, y: ((x - cx) / 0.215) ** 2 + ((y - 0.94) / 0.31) ** 2 < 1)
    s.oval(cx, 0.46, 0.225, 0.205, INK)
    for sg in (-1, 1):
        s.oval(cx + sg * 0.095, 0.45, 0.090, 0.098, BONE); s.oval(cx + sg * 0.078, 0.465, 0.033, 0.040, INK)
        s.line([(cx + sg * 0.21, 0.335), (cx + sg * 0.02, 0.405)], hair, 0.018)
    s.poly([(cx - 0.095, 0.545), (cx + 0.095, 0.545), (cx, 0.70 if k == 0 else 0.635)], ORANGE, INK, 0.022)
    if k == 0:
        s.oval(cx, 0.580, 0.045, 0.035, WINE); s.line([(0.80, 0.98), (0.62, 0.69)], INK, 0.032); s.oval(0.625, 0.690, 0.062, 0.062, "#9aa4b4", INK, 0.020); s.line([(0.16, 0.80), (0.05, 0.52)], INK, 0.050, 0.028)
    if k == 1:
        s.line([(0.20, 1.06), (0.93, 0.70)], INK, 0.036); s.line([(0.24, 1.04), (0.92, 0.71)], COPPER, 0.017)
        s.poly([(0.05, 1.18), (0.22, 0.86), (0.36, 0.95), (0.55, 0.88), (0.46, 1.04), (0.58, 1.17), (0.33, 1.15)], PINK, INK, 0.030); s.oval(0.32, 1.03, 0.040, 0.040, INK); s.line([(0.84, 0.90), (0.80, 0.76)], INK, 0.040)
    if k == 2:
        s.oval(cx, 1.13, 0.40, 0.165, YELLOW, INK, 0.030); s.oval(cx, 1.03, 0.40, 0.100, BONE, INK, 0.026)
        for sg in (-1, 1):
            s.line([(cx + sg * 0.33, 0.84), (cx + sg * 0.10, 1.01)], INK, 0.028); s.line([(cx + sg * 0.38, 0.60), (cx + sg * 0.12, 1.00)], BONE, 0.013)
    return s.done()


def poster(w, h, k):
    """Bills on the walls of the plant. Pictures only."""
    s = Sheet(w, h, (YELLOW, PINK, ICE, LIME)[k]); H = h / w
    if k == 0:                                                               # the star in its jar
        burst(s, 0.5, 0.72, 1.4, YELLOW, ORANGE, 24); s.box(0.20, 0.30, 0.60, 0.92, 0.14, VIOLET, INK, 0.036); s.box(0.24, 0.16, 0.52, 0.15, 0.03, BONE, INK, 0.034); s.poly(spiky(0.5, 0.79, 0.155, 0.255, 13), PINK, INK, 0.020); s.oval(0.5, 0.79, 0.150, 0.150, YELLOW, INK, 0.016)
        for sg in (-1, 1):
            s.oval(0.5 + sg * 0.055, 0.77, 0.024, 0.030, INK); s.line([(0.5 + sg * 0.105, 0.705), (0.5 + sg * 0.025, 0.740)], INK, 0.010)
        s.line(arc(0.5, 0.90, 0.075, 0.05, 200, 340), INK, 0.012); s.line([(0.275, 0.44), (0.275, 0.86)], BONE, 0.016, 0.008)
    elif k == 1:                                                             # a fist with a plug
        s.dots(0, 0, 1, H, WINE, 0.052, 0.0, 0.62); s.box(0.30, 0.86, 0.40, 0.60, 0.04, INK); s.box(0.25, 0.52, 0.50, 0.42, 0.10, BONE, INK, 0.036)
        for i in range(4):
            s.box(0.255 + i * 0.124, 0.50, 0.118, 0.24, 0.055, BONE, INK, 0.028)
        s.box(0.22, 0.74, 0.34, 0.12, 0.06, BONE, INK, 0.028); s.box(0.38, 0.28, 0.24, 0.23, 0.04, YELLOW, INK, 0.030); s.box(0.43, 0.12, 0.045, 0.17, 0.01, INK); s.box(0.525, 0.12, 0.045, 0.17, 0.01, INK)
    elif k == 2:                                                             # a bolt that split the frame
        s.dots(0, 0, 1, H, SKYBLUE, 0.050, 0.62, 0.0); s.oval(0.5, H * 0.5, 0.40, 0.40, DEEP, INK, 0.030); bolt(s, 0.5, H * 0.5, 0.62, 1.10, YELLOW, INK, 0.040, 0.10)
    else:                                                                    # a sunflower in dark glasses
        burst(s, 0.5, 0.56, 1.4, LIME, "#8fb512", 20); s.line([(0.5, 0.7), (0.47, H)], INK, 0.050); s.line([(0.5, 0.7), (0.47, H)], "#2f8a3a", 0.028)
        s.poly(spiky(0.5, 0.56, 0.24, 0.43, 16), YELLOW, INK, 0.024); s.oval(0.5, 0.56, 0.215, 0.215, "#6a2a18", INK, 0.024); s.line([(0.29, 0.50), (0.71, 0.50)], INK, 0.018)
        for sg in (-1, 1):
            s.box(0.5 + sg * 0.100 - 0.085, 0.49, 0.17, 0.115, 0.045, INK); s.line([(0.5 + sg * 0.10 - 0.04, 0.575), (0.5 + sg * 0.10 + 0.01, 0.515)], BONE, 0.008)
        s.line(arc(0.5, 0.64, 0.085, 0.055, 15, 165), BONE, 0.014)
    s.box(0, 0, 1, H, 0.0, None, INK, 0.030)
    return s.done()


def hub(w, h, k):
    """The nose of a wind turbine, and what somebody painted on it."""
    s = Sheet(w, h); s.oval(0.5, 0.5, 0.495, 0.495, INK); r = 0.462
    if k == 0:                                                               # laughing
        s.oval(0.5, 0.5, r, r, YELLOW); s.dots(0, 0.35, 1, 1, ORANGE, 0.038, 0.0, 0.62, mask=lambda x, y: math.hypot(x - 0.5, y - 0.5) < r - 0.02)
        for sg in (-1, 1):
            s.line(arc(0.5 + sg * 0.19, 0.42, 0.105, 0.115, 190, 350), INK, 0.028)
        m = np.concatenate([arc(0.5, 0.53, 0.29, 0.29, 0, 180), [(0.21, 0.53)]]); s.poly(m, INK); s.poly(np.concatenate([arc(0.5, 0.80, 0.16, 0.075, 180, 360), arc(0.5, 0.53, 0.262, 0.258, 55, 125)]), PINK); s.box(0.265, 0.545, 0.47, 0.062, 0.01, BONE)
    elif k == 1:                                                             # dizzy
        s.oval(0.5, 0.5, r, r, BONE)
        for sg in (-1, 1):
            a = np.linspace(0, 2.6 * TWO, 160); q = 0.128 * a / a[-1]; s.line(np.stack([0.5 + sg * 0.185 + q * np.cos(a), 0.40 + q * np.sin(a)], 1), PINK if sg > 0 else VIOLET, 0.013)
        x = np.linspace(0.24, 0.76, 60); s.line(np.stack([x, 0.70 + 0.035 * np.sin((x - 0.24) * 38)], 1), INK, 0.022); s.poly([(0.56, 0.71), (0.70, 0.71), (0.67, 0.86), (0.60, 0.86)], PINK, INK, 0.020)
    else:                                                                    # bared teeth
        s.oval(0.5, 0.5, r, r, PINK); s.dots(0, 0.3, 1, 1, WINE, 0.038, 0.0, 0.6, mask=lambda x, y: math.hypot(x - 0.5, y - 0.5) < r - 0.02)
        for sg in (-1, 1):
            s.poly([(0.5 + sg * 0.08, 0.42), (0.5 + sg * 0.34, 0.27), (0.5 + sg * 0.33, 0.45), (0.5 + sg * 0.16, 0.49)], YELLOW, INK, 0.026); s.oval(0.5 + sg * 0.20, 0.42, 0.030, 0.040, INK)
        s.box(0.19, 0.58, 0.62, 0.24, 0.07, INK); teeth(s, 0.5, 0.595, 0.56, 0.115, 7); teeth(s, 0.5, 0.808, 0.56, 0.115, 7, up=True)
    return s.done()


def sunflower(w, h):
    """They follow the star, not the sun."""
    s = Sheet(w, h); H = h / w; s.line([(0.5, 0.5), (0.53, H * 0.6), (0.48, H)], INK, 0.050); s.line([(0.5, 0.5), (0.53, H * 0.6), (0.48, H)], "#2f9a44", 0.030)
    for sg, y in ((-1, H * 0.72), (1, H * 0.60)):
        s.poly([(0.51, y + 0.08), (0.51 + sg * 0.17, y - 0.10), (0.51 + sg * 0.42, y - 0.08), (0.51 + sg * 0.22, y + 0.06)], "#5cc040", INK, 0.026)
    s.poly(spiky(0.5, 0.48, 0.27, 0.475, 15, 0.1), YELLOW, INK, 0.026); s.dots(0, 0.40, 1, 1, ORANGE, 0.045, 0.0, 0.62, mask=lambda x, y: math.hypot(x - 0.5, y - 0.48) < 0.30)
    s.oval(0.5, 0.48, 0.245, 0.245, "#6a2a18", INK, 0.030); s.line([(0.27, 0.42), (0.73, 0.42)], INK, 0.022)
    for sg in (-1, 1):
        s.box(0.5 + sg * 0.108 - 0.094, 0.405, 0.188, 0.125, 0.05, INK); s.line([(0.5 + sg * 0.108 - 0.045, 0.500), (0.5 + sg * 0.108 + 0.01, 0.440)], BONE, 0.010)
    s.line(arc(0.5, 0.575, 0.09, 0.06, 15, 165), BONE, 0.016)
    return s.done()


def gauge(w, h):
    s = Sheet(w, h); s.oval(0.5, 0.5, 0.49, 0.49, INK); s.oval(0.5, 0.5, 0.45, 0.45, COPPER); s.oval(0.5, 0.5, 0.385, 0.385, INK); s.oval(0.5, 0.5, 0.36, 0.36, BONE)
    for k in range(9):
        q = math.radians(150 + k * 30); a, b = (0.27, 0.335); s.line([(0.5 + a * math.cos(q), 0.5 + a * math.sin(q)), (0.5 + b * math.cos(q), 0.5 + b * math.sin(q))], PINK if k > 5 else INK, 0.016)
    s.line([(0.5, 0.5), (0.5 + 0.28 * math.cos(math.radians(20)), 0.5 + 0.28 * math.sin(math.radians(20)))], PINK, 0.022, 0.008); s.oval(0.5, 0.5, 0.055, 0.055, INK)
    return s.done()


def warning(w, h, k):
    """Signs that need no words."""
    s = Sheet(w, h); s.poly([(0.5, 0.02), (0.985, 0.88), (0.015, 0.88)], YELLOW, INK, 0.075); c = (0.5, 0.60)
    if k == 0:                                                               # a star is loose
        s.poly(spiky(c[0], c[1], 0.115, 0.225, 9, -math.pi / 2), INK); s.oval(c[0], c[1], 0.075, 0.075, YELLOW)
    else:                                                                    # high voltage, low patience
        bolt(s, c[0], c[1] - 0.02, 0.36, 0.52, INK, None)
    return s.done()


def chevrons(w, h):
    s = Sheet(w, h, INK); H = h / w
    for k in range(3):
        x = 0.06 + k * 0.32; s.poly([(x, 0.10 * H), (x + 0.13, 0.10 * H), (x + 0.28, H / 2), (x + 0.13, 0.90 * H), (x, 0.90 * H), (x + 0.15, H / 2)], (YELLOW, YELLOW, PINK)[k])
    return s.done()


def stripes(w, h):
    s = Sheet(w, h, INK); H = h / w; n = 12
    for k in range(-2, n + 2):
        x = k / n; s.poly([(x, H), (x + 0.5 / n, H), (x + 0.5 / n + H * 0.8, 0), (x + H * 0.8, 0)], YELLOW)
    s.box(0, 0, 1, H * 0.09, 0, INK); s.box(0, H * 0.91, 1, H * 0.1, 0, INK)
    return s.done()


def crowd(w, h):
    """The front rows, from behind the barrier: mohawks, horns, fists."""
    s = Sheet(w, h, ss=2); H = h / w; r = np.random.default_rng(12); n = 26
    for row, (col, y0) in enumerate((("#3a1e66", 0.40), (INK, 0.58))):
        for k in range(n):
            x = (k + 0.5 * row + r.uniform(-0.2, 0.2)) / n; y = H * y0 + r.uniform(-0.012, 0.012); q = 0.013 + r.uniform(0, 0.003); s.poly([(x - 0.024, H), (x - 0.020, y + 0.024), (x + 0.020, y + 0.024), (x + 0.024, H)], col); s.oval(x, y, q, q * 1.15, col); kind = r.random()
            if kind < 0.40:
                for j in range(5):
                    a = math.radians(-160 + j * 35); s.poly([(x + 0.008 * math.cos(a + 0.7), y - 0.004 + 0.010 * math.sin(a + 0.7)), (x + 0.008 * math.cos(a - 0.7), y - 0.004 + 0.010 * math.sin(a - 0.7)), (x + 0.028 * math.cos(a), y + 0.032 * math.sin(a))], (PINK, LIME, ORANGE, SKYBLUE)[r.integers(4)] if row else col)
            if kind > 0.55:
                sg = r.choice([-1, 1]); t_ = y - r.uniform(0.035, 0.055); s.line([(x + sg * 0.018, y + 0.028), (x + sg * 0.024, t_)], col, 0.0048); s.oval(x + sg * 0.024, t_, 0.0078, 0.0086, col)
                if kind > 0.8:
                    for j in (-1, 1):
                        s.line([(x + sg * 0.024 + j * 0.005, t_), (x + sg * 0.024 + j * 0.007, t_ - 0.017)], col, 0.0024)
    s.box(0, H * 0.86, 1, H * 0.14, 0, "#5a5468"); s.box(0, H * 0.86, 1, H * 0.035, 0, BONE)
    for k in range(40):
        s.line([(k / 40, H * 0.9), (k / 40, H)], INK, 0.0016)
    return s.done()


def icicles(w, h):
    s = Sheet(w, h, ss=2); H = h / w; r = np.random.default_rng(3); x = 0.0; s.box(0, 0, 1, H * 0.14, 0, ICE)
    while x < 1:
        q = r.uniform(0.014, 0.040); L = H * r.uniform(0.35, 0.98) * (0.5 + q / 0.08); s.poly([(x, 0), (x + q, 0), (x + q * 0.55, min(L, H * 0.98))], ICE, None); s.poly([(x + q * 0.55, 0), (x + q, 0), (x + q * 0.55, min(L, H * 0.98))], SKYBLUE); s.line([(x, H * 0.10), (x + q * 0.55, min(L, H * 0.98))], INK, 0.0022); s.line([(x + q, H * 0.10), (x + q * 0.55, min(L, H * 0.98))], INK, 0.0022); x += q
    return s.done()


def flame(w, h):
    s = Sheet(w, h); H = h / w; t_ = np.linspace(0, 1, 24)
    for k, (c, g) in enumerate(((INK, 1.0), (PINK, 0.88), (ORANGE, 0.62), (YELLOW, 0.36))):
        y = H - 0.02 - t_ * (H - 0.06) * g; wd = 0.44 * g * (1 - t_) ** 0.75 * (0.62 + 0.5 * np.sin(np.minimum(t_ * 5.0, 3.1)) * 0.76); m = 0.5 + 0.17 * np.sin(t_ * 5.6) * t_ * g; s.poly(np.concatenate([np.stack([m - wd, y], 1), np.stack([m + wd, y], 1)[::-1]]), c)
    return s.done()


def skull(w, h):
    """On the cooling tower, thirty meters tall: a grinning light bulb of a skull."""
    s = Sheet(w, h, ss=2); H = h / w; s.oval(0.5, 0.42, 0.42, 0.40, BONE, INK, 0.040); s.box(0.27, 0.66, 0.46, 0.34, 0.06, BONE, INK, 0.040); s.box(0.285, 0.62, 0.43, 0.20, 0.0, BONE); s.dots(0.5, 0.05, 0.95, 1.0, ROSE, 0.034, 0.0, 0.62, "x", lambda x, y: math.hypot((x - 0.5) / 0.385, (y - 0.42) / 0.365) < 1 or (abs(x - 0.5) < 0.19 and 0.66 < y < 0.95))
    for sg in (-1, 1):
        s.oval(0.5 + sg * 0.185, 0.43, 0.125, 0.135, INK, turn=sg * 0.2); s.poly(spiky(0.5 + sg * 0.180, 0.44, 0.030, 0.075, 8), PINK)
    s.poly([(0.5, 0.56), (0.555, 0.655), (0.445, 0.655)], INK)
    for k in range(6):
        s.box(0.305 + k * 0.066, 0.75, 0.056, 0.17, 0.012, BONE, INK, 0.014)
    s.line([(0.30, 0.835), (0.70, 0.835)], INK, 0.010)
    for k in range(3):
        s.box(0.33, 1.035 + k * 0.075, 0.34, 0.058, 0.02, ("#9a94a8", "#7a7488", "#9a94a8")[k], INK, 0.018)
    s.line([(0.20, 0.24), (0.31, 0.14)], BONE, 0.02)
    return s.done()


def windows(w, h):
    s = Sheet(w, h, "#2a1440"); H = h / w; r = np.random.default_rng(8)
    for j in range(4):
        for i in range(8):
            q = r.random(); s.box(0.02 + i * 0.122, H * (0.05 + j * 0.24), 0.095, H * 0.17, 0.006, YELLOW if q < 0.4 else PINK if q < 0.55 else "#4a2a6e", INK, 0.008)
    return s.done()


def _face(s, x, k, y=0.5, q=1.0):
    """The star in one of its moods, on the unrolled ball: 0 asleep, 1 woken, 2 furious, 3 howling."""
    E, W = 0.052 * q, 0.045 * q
    if k == 0:
        for sg in (-1, 1):
            s.line(arc(x + sg * 0.052 * q, y - 0.030, W * 0.72, 0.022, 10, 170), INK, 0.0050); [s.line([(x + sg * 0.052 * q + u * W * 0.6, y - 0.012 + 0.010 * (1 - u * u)), (x + sg * 0.052 * q + u * W * 0.8, y + 0.006 + 0.010 * (1 - u * u))], INK, 0.0030) for u in (-0.8, 0, 0.8)]
        s.oval(x, y + 0.062, 0.015, 0.019, INK); s.oval(x, y + 0.066, 0.009, 0.010, WINE)
    elif k == 1:
        eye(s, x - 0.052 * q, y - 0.030, W * 0.80, E * 0.62, PINK, (0.5, 0.1), ink=0.0035); eye(s, x + 0.052 * q, y - 0.030, W * 0.80, E * 0.85, PINK, (0.0, 0.1), ink=0.0035); s.line([(x - 0.095 * q, y - 0.068), (x - 0.012, y - 0.066)], INK, 0.0070); s.line([(x + 0.015, y - 0.095), (x + 0.095 * q, y - 0.105)], INK, 0.0070, 0.004)
        u = np.linspace(-0.045, 0.045, 20); s.line(np.stack([x + u, y + 0.070 + 0.006 * np.sin(u * 140)], 1), INK, 0.0055)
    elif k == 2:
        for sg in (-1, 1):
            eye(s, x + sg * 0.054 * q, y - 0.028, W * 0.85, E * 0.66, "#ff1e3c", (-sg * 0.4, 0.2), ink=0.0040); s.poly([(x + sg * 0.112 * q, y - 0.112), (x + sg * 0.008, y - 0.050), (x + sg * 0.012, y - 0.024), (x + sg * 0.112 * q, y - 0.072)], INK)
        s.box(x - 0.075 * q, y + 0.042, 0.150 * q, 0.068, 0.018, INK); teeth(s, x, y + 0.047, 0.134 * q, 0.031, 6); teeth(s, x, y + 0.105, 0.134 * q, 0.031, 6, up=True)
    else:
        for sg in (-1, 1):
            s.poly([(x + sg * 0.020, y - 0.022), (x + sg * 0.100 * q, y - 0.080), (x + sg * 0.092 * q, y - 0.020), (x + sg * 0.050, y - 0.004)], BONE, INK, 0.0100); s.oval(x + sg * 0.060 * q, y - 0.030, 0.0085, 0.0110, INK); s.line([(x + sg * 0.108 * q, y - 0.105), (x + sg * 0.012, y - 0.046)], INK, 0.0085, 0.005)
        s.oval(x, y + 0.078, 0.070 * q, 0.062, INK); s.oval(x, y + 0.110, 0.042, 0.022, PINK); teeth(s, x, y + 0.026, 0.100 * q, 0.028, 5)


def starface(w, h, k):
    """One mood of the star, cut out: a yellow blaze with an orange, ink-edged mane."""
    s = Sheet(w * 4, h); cy = h / (w * 8); s.poly(spiky(0.125, cy, 0.0985, 0.1235, 26, 0.12), ORANGE, INK, 0.0036); s.oval(0.125, cy, 0.0995, 0.0995, YELLOW)
    s.dots(0.02, cy, 0.23, cy + 0.10, ORANGE, 0.0072, 0.0, 0.62, mask=lambda x, y: math.hypot(x - 0.125, y - cy) < 0.093); _face(s, 0.125, k, cy - 0.006, 0.86); return s.done()[:, :w]


CELLS = [("door", 760, 700), ("skull", 420, 520), ("penguin0", 250, 325), ("penguin1", 250, 325), ("penguin2", 250, 325), ("poster0", 240, 330), ("poster1", 240, 330), ("poster2", 240, 330), ("poster3", 240, 330), ("hub0", 256, 256), ("hub1", 256, 256), ("hub2", 256, 256),
         ("sunflower", 220, 390), ("gauge", 180, 180), ("warning0", 220, 200), ("warning1", 220, 200), ("chevrons", 400, 200), ("stripes", 768, 56), ("crowd", 1500, 210), ("icicles", 1100, 180), ("flame", 160, 300), ("windows", 400, 200)] + [("starface%d" % k, 400, 400) for k in range(4)]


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
# what the plant is made of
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


def plasma(size=1024, rev=""):
    """Plasma as a comic draws it: ribbons that braid along x, ink between them, white-hot hearts. y goes round."""
    X, Y = nz.grid(size); w = 0.035 * np.sin(TWO * (2 * X + Y)) + 0.022 * np.sin(TWO * (3 * X - 2 * Y) + 1) + 0.012 * nz.tile_fbm(size, 6, 4, seed=1); q = (Y * 5 + w * 5) % 1; k = np.floor(Y * 5 + w * 5).astype(int) % 5
    a = np.ones((size, size, 3)) * _col(PINK); a = _lay(a, k == 1, ORANGE); a = _lay(a, k == 2, "#d81a78"); a = _lay(a, k == 3, YELLOW); a = _lay(a, k == 4, "#ff5a5a")
    edge = np.minimum(q, 1 - q); swell = 0.05 + 0.035 * np.sin(TWO * (X * 3 + k * 0.23)); hot = tg.smooth(0.10, 0.04, np.abs(q - 0.42 - 0.12 * np.sin(TWO * (X * 2 + k * 0.37)))) * tg.smooth(-0.2, 0.5, np.sin(TWO * (X * 2 + k * 0.31))); a = _lay(a, hot, "#fff6c8")
    ink = _screen(size, 40, 0.5 * tg.smooth(0.55, 0.95, q)); a = _lay(a, ink * 0.55, WINE); a = _lay(a, tg.smooth(swell + 0.02, swell, edge), "#3a0a38"); return tg.out(a, None, 0.9)


def vessel(size=1024, rev=""):
    """The wall of the plasma vessel, 24 m a tile: graphite tiles in staggered rows, scorched, bolted, a few replaced in loud colors. x runs along the tube."""
    X, Y = nz.grid(size); R, C = 12, 8; r = np.floor(Y * R).astype(int); x = X * C + 0.5 * (r % 2); c = np.floor(x).astype(int) % C; u, v = x - np.floor(x), Y * R - r; e = np.minimum(np.minimum(u, 1 - u) * 1.5, np.minimum(v, 1 - v)); tone = nz.rand01(r, c, seed=5); n = tg.n01(size, 5, 5, 6, warp=0.7)
    val = _steps(0.55 * tone + 0.45 * n, (0.35, 0.52, 0.68), (0.36, 0.46, 0.56, 0.68)); a = np.dstack([val * 1.02, val * 0.80, val * 1.10])
    loud = nz.rand01(r, c, seed=9); a = np.where((loud > 0.93)[..., None], _col(ROSE) * (0.85 + 0.2 * n[..., None]), a); a = np.where((loud < 0.05)[..., None], _col(COPPER) * (0.85 + 0.2 * n[..., None]), a)
    scorch = _screen(size, 48, np.clip(1.5 * (n - 0.55), 0, 0.7)); a = _lay(a, scorch * 0.6, "#2a1230"); lip = tg.smooth(0.17, 0.13, e) * (v > 0.5); a = _lay(a, lip * 0.5, "#ffd0e8"); a = _lay(a, tg.smooth(0.095, 0.065, e), "#1a0a22")
    for bx, by in ((0.16, 0.24), (0.84, 0.24), (0.16, 0.76), (0.84, 0.76)):
        a = _lay(a, tg.smooth(0.052, 0.040, np.hypot((u - bx) * 1.5, v - by)), "#1a0a22")
    return tg.out(a, None, 0.9)


def concrete(size=1024, rev=""):
    """Poured concrete, 40 m a tile: shutter seams, long rust weeps, ink cracks, dots in the shade."""
    X, Y = nz.grid(size); n = tg.n01(size, 4, 6, 12, warp=0.7); m = tg.n01(size, 16, 4, 13); val = _steps(0.7 * n + 0.3 * m, (0.38, 0.52, 0.64), (0.60, 0.70, 0.79, 0.88)); a = np.dstack([val * 1.02, val * 0.97, val * 0.93])
    a = _lay(a, 0.55 * _screen(size, 64, np.clip(1.6 * (0.52 - n), 0, 0.6)), "#8a7088")
    row = Y * 8; col = X * 6 + 0.5 * (np.floor(row) % 2); seam = np.minimum(np.abs(row - np.round(row)) / 8, np.where(True, np.abs(col - np.round(col)) / 6, 1)); a = _lay(a, 0.75 * tg.smooth(0.0032, 0.0018, seam), "#5a4a5e")
    weep = nz.fbm2(X * 26, Y * 2, 3, seed=14, period=2) * 0.5 + 0.5; a = _lay(a, 0.40 * tg.smooth(0.62, 0.72, weep) * tg.smooth(0.3, 0.6, n), "#b8703a"); crack = tg.smooth(0.945, 0.975, nz.tile_ridged(size, 4, 5, seed=15)) * tg.smooth(0.45, 0.6, tg.n01(size, 3, 3, 16)); a = _lay(a, 0.9 * crack, INK)
    return tg.out(a, None, 0.9)


def yard(size=1024, rev=""):
    """The yard, 64 m a tile: plum asphalt in torn sheets, yellow paint, pink puddles that hold the sky's light."""
    X, Y = nz.grid(size); n = tg.n01(size, 3, 6, 22, warp=0.9); m = tg.n01(size, 30, 3, 23); val = _steps(0.75 * n + 0.25 * m, (0.40, 0.54, 0.66), (0.30, 0.37, 0.45, 0.54)); a = np.dstack([val * 1.02, val * 0.76, val * 1.16])
    f1, f2, cid = nz.tile_worley(size, 5, 24); slab = tg.smooth(0.030, 0.014, f2 - f1); a = a * (0.90 + 0.22 * nz.rand01(cid, seed=2))[..., None]; a = _lay(a, 0.9 * slab, INK); p = tg.n01(size, 4, 4, 25, warp=0.6); pud = tg.smooth(0.675, 0.685, p); a = _lay(a, tg.smooth(0.655, 0.665, p), INK); a = _lay(a, pud, "#c8d42a"); a = _lay(a, tg.smooth(0.74, 0.75, p), "#f0ee6a")
    a = _lay(a, 0.5 * _screen(size, 56, np.clip(1.5 * (0.5 - n), 0, 0.55)), "#1e0e2e"); return tg.out(a, None, 0.9)


def fields(size=1024, rev=""):
    """Solar panels to the horizon, 90 m a tile: rows of cobalt glass that mirror the yellow sky, clover between them."""
    X, Y = nz.grid(size); R = 5; r = np.floor(Y * R).astype(int); v = Y * R - r; C = 7; x = X * C; c = np.floor(x).astype(int); u = x - c; panel = (v > 0.20) & (v < 0.86) & (u > 0.035) & (u < 0.965); pv, pu = (v - 0.20) / 0.66, (u - 0.035) / 0.93
    n = tg.n01(size, 5, 5, 31, warp=0.6); g = _steps(n, (0.42, 0.58), (0.36, 0.47, 0.60), 0.02); a = np.dstack([g * 0.86, g * 1.32, g * 0.36]); a = _lay(a, 0.55 * _screen(size, 60, np.clip(1.4 * (0.5 - n), 0, 0.5)), "#1c4a2a")
    a = _lay(a, (v > 0.10) & (v < 0.24) & (u > 0.02) & (u < 1.0), "#1a1038"); tone = nz.rand01(r, c, seed=3); glass = _col("#1c3f9a") * (0.8 + 0.35 * tone[..., None]); gl = (pu + pv * 0.5 + 0.35 * tone + 0.03 * n) % 1; glass = np.where((gl > 0.62)[..., None], _col("#3a78d8"), glass); glass = np.where(((gl > 0.80) & (gl < 0.90))[..., None], _col("#ffe95a"), glass)
    a = np.where(panel[..., None], glass, a); cellu, cellv = (pu * 8) % 1, (pv * 5) % 1; a = _lay(a, 0.75 * panel * (np.minimum(np.minimum(cellu, 1 - cellu), np.minimum(cellv, 1 - cellv)) < 0.055), "#0c1440"); rim = panel & ((pu < 0.022) | (pu > 0.978) | (pv < 0.035) | (pv > 0.965)); a = _lay(a, rim, BONE); return tg.out(a, None, 0.9)


def ice(size=1024, rev=""):
    """Walls of the cold room, 36 m a tile: broken blocks of ice, white lips, ink cracks, dots of deep blue."""
    X, Y = nz.grid(size); f1, f2, cid = nz.tile_worley(size, 6, 41); n = tg.n01(size, 5, 5, 42, warp=0.8); tone = nz.rand01(cid, seed=4); slant = ((X * 2 + Y * 3 + 0.4 * tone) % 1); val = 0.50 * tone + 0.30 * n + 0.28 * slant
    stops = [_col(q) for q in ("#175a94", "#2a86c0", "#54bce4", "#9ce6f8", "#e6fcff")]; k = np.clip(np.floor(val * 5.2 - 0.4).astype(int), 0, 4); a = np.stack(stops)[k]; a = _lay(a, 0.7 * _screen(size, 52, np.clip(1.5 * (0.46 - val), 0, 0.6)), "#0e3a78")
    e = f2 - f1; a = _lay(a, tg.smooth(0.115, 0.095, e) * tg.smooth(0.35, 0.5, n), "#f4ffff"); a = _lay(a, tg.smooth(0.045, 0.030, e), "#0c1c48"); crack = tg.smooth(0.955, 0.98, nz.tile_ridged(size, 6, 4, seed=44)); a = _lay(a, 0.8 * crack, "#f4ffff"); return tg.out(a, None, 0.9)


def frozen(size=1024, rev=""):
    """The frozen lake on the floor, 60 m a tile: skate marks, white pressure cracks, trapped bubbles, something dark below."""
    X, Y = nz.grid(size); n = tg.n01(size, 3, 6, 51, warp=1.0); m = tg.n01(size, 9, 4, 52); val = 0.7 * n + 0.3 * m; stops = [_col(q) for q in ("#0e2f6a", "#16509a", "#2280c4", "#46b4e0")]; k = (val > 0.40).astype(int) + (val > 0.52) + (val > 0.64); a = np.stack(stops)[k]
    a = _lay(a, 0.6 * _screen(size, 60, np.clip(1.6 * (0.5 - val), 0, 0.6)), "#0a1c50"); f1, f2, cid = nz.tile_worley(size, 4, 53); w = (f2 - f1) + 0.03 * (m - 0.5); a = _lay(a, tg.smooth(0.040, 0.024, w), "#f2ffff"); a = _lay(a, tg.smooth(0.012, 0.004, w), "#0a1c50")
    for k, (r, p, h) in enumerate(((3, 0.1, 0.0035), (5, 0.55, 0.0025), (4, 0.8, 0.0030))):
        d = np.abs((Y + 0.09 * np.sin(TWO * (X * (1 + k) + p)) + p) * r % 1 - 0.5) / r; a = _lay(a, 0.8 * tg.smooth(h, h * 0.4, d) * tg.smooth(0.3, 0.55, np.sin(TWO * (X * 2 + p * 3)) * 0.5 + 0.5), "#c8f6ff")
    g1, _, gid = nz.tile_worley(size, 22, 54); a = _lay(a, tg.smooth(0.020, 0.012, np.abs(g1 - 0.16 * nz.rand01(gid, seed=1))) * (nz.rand01(gid, seed=2) > 0.7), "#d8faff"); return tg.out(a, None, 0.9)


def copper(size=512, rev=""):
    """Coil winding, 8 m a tile: flat cable in lanes along x, taped every so often. Neutral, tinted by the vertex color."""
    X, Y = nz.grid(size); lane = (Y * 6) % 1; n = tg.n01(size, 5, 5, 61, warp=0.5); val = np.where(lane < 0.62, 0.95, 0.74) + 0.10 * (n - 0.5); val = np.where((lane > 0.18) & (lane < 0.27), 1.10, val); val = np.where((lane < 0.075) | (lane > 0.925), 0.12, val); a = np.ones((size, size, 3)) * val[..., None] * 0.9
    t_ = (X * 2) % 1; tape = (t_ > 0.40) & (t_ < 0.60); a = np.where(tape[..., None], _col("#f0e8d8") * (0.86 + 0.16 * n[..., None]), a); a = _lay(a, (np.abs(t_ - 0.40) < 0.012) | (np.abs(t_ - 0.60) < 0.012), INK); a = _lay(a, 0.35 * _screen(size, 28, np.clip(1.3 * (0.5 - n), 0, 0.5)), INK); return tg.out(a, None, 0.9)


def paint_iron(size=512, rev=""):
    """Thick old paint on steel, 6 m a tile. Neutral, tinted by the vertex color."""
    n = tg.n01(size, 5, 5, 71, warp=0.6); g = tg.n01(size, 24, 4, 72); val = 0.86 + 0.12 * n + 0.06 * (g - 0.5); a = np.ones((size, size, 3)) * val[..., None]; q = 0.62 * n + 0.38 * g; a = _lay(a, 0.55 * tg.smooth(0.665, 0.685, q), "#4a2a34"); return tg.out(a, None, 0.9)


def flat_paint(size=256, rev=""):
    n = tg.n01(size, 5, 5, 2); g = tg.n01(size, 40, 2, 3); return tg.out(np.ones((size, size, 3)) * (0.84 + 0.16 * n + 0.06 * (g - 0.5))[..., None], None, 0.9)


def glass(size=1024, rev=""):
    """The jar from outside, one quarter of the way round (x) by its height (y): violet glass, the star's light, its shadow face, long highlights."""
    X, Y = np.meshgrid((np.arange(size) + 0.5) / size, (np.arange(size) + 0.5) / size); cx, cy = 0.5, 0.60; d = np.hypot((X - cx) * 1.12, Y - cy); a = np.ones((size, size, 3)) * _col("#4a1a6e"); a = _lay(a, d < 0.50, "#8a1a78"); a = _lay(a, d < 0.41, "#d42478"); a = _lay(a, d < 0.33, "#ff5a5a")
    a = _lay(a, 0.75 * _screen(size, 40, np.clip(1.0 - (d - 0.26) * 4.0, 0, 0.55) * (d > 0.33)), PINK); s = Sheet(size, size, ss=2); s.poly(spiky(cx, cy, 0.215, 0.315, 17, 0.1), ORANGE, INK, 0.014); s.oval(cx, cy, 0.215, 0.215, YELLOW, INK, 0.012)
    for sg in (-1, 1):
        s.oval(cx + sg * 0.082, cy - 0.030, 0.045, 0.052, INK); s.oval(cx + sg * 0.070, cy - 0.022, 0.014, 0.018, YELLOW); s.line([(cx + sg * 0.150, cy - 0.128), (cx + sg * 0.030, cy - 0.078)], INK, 0.015, 0.010)
    s.box(cx - 0.105, cy + 0.062, 0.21, 0.080, 0.02, INK); teeth(s, cx, cy + 0.066, 0.19, 0.038, 6, YELLOW); teeth(s, cx, cy + 0.138, 0.19, 0.038, 6, YELLOW, up=True)
    for x in (0.045, 0.955):
        s.box(x - 0.020, -0.1, 0.040, 1.2, 0, COPPER, INK, 0.012)
    s.line([(0.135, 0.17), (0.125, 0.82)], BONE, 0.016, 0.010); s.line([(0.180, 0.22), (0.176, 0.48)], BONE, 0.009, 0.006); f = s.done(); k = f[..., 3:4]; a = a * (1 - k) + f[..., :3] * k; return tg.out(a, None, 0.9)


# ------------------------------------------------------------------------------------------------ the sky
def sky(path, ray_az=8.0, W=2048, H=1024):
    """Column 0 looks north, a quarter further is east. Acid yellow with printed rays from behind the reactor, paper clouds with ink edges, a violet city along the horizon."""
    az = (np.arange(W) + 0.5) / W * 360; el = 90 - (np.arange(H) + 0.5) / H * 180; A, E = np.meshgrid(az, el); a, e = np.radians(A), np.radians(E); D = np.stack([np.sin(a) * np.cos(e), np.sin(e), np.cos(a) * np.cos(e)], 2)
    up = np.clip(E / 75, 0, 1); C = _col("#fff07a") * (1 - tg.smooth(0, 0.30, up))[..., None] + _col("#ffe11f") * tg.smooth(0, 0.30, up)[..., None]; k = tg.smooth(0.22, 0.95, up)[..., None]; C = C * (1 - k) + _col("#a8cc18") * k
    q = math.radians(ray_az); sun = np.array([math.sin(q) * math.cos(0.12), math.sin(0.12), math.cos(q) * math.cos(0.12)]); r1 = np.array([math.cos(q), 0, -math.sin(q)]); r2 = np.cross(sun, r1); far = np.degrees(np.arccos(np.clip(D @ sun, -1, 1))); th = np.arctan2(D @ r2, D @ r1); ray = tg.smooth(-0.02, 0.02, np.sin(th * 17)) * tg.smooth(6, 16, far) * tg.smooth(150, 60, far); C = _lay(C, 0.55 * ray * (E > -1), "#d6d21c")
    rows = 180 / 0.75; rr = E / 180 * rows; jj = np.floor(rr); cc = A / 0.75 + 0.5 * (jj % 2); dot = np.hypot(cc - np.floor(cc) - 0.5, rr - jj - 0.5); C = _lay(C, 0.50 * tg.smooth(0.06, -0.06, dot - 0.60 * np.clip((E - 14) / 60, 0, 0.75)) * tg.smooth(82, 56, E), "#7fae1c")
    rg = np.random.default_rng(5); air = Image.new("RGBA", (W * 2, H * 2), (0, 0, 0, 0))                                            # clouds cut from paper: a flat foot, fat heads, an ink edge, pink underneath
    im = Image.new("RGBA", (W * 2, H * 2), (0, 0, 0, 0)); d = ImageDraw.Draw(im); px = lambda az_, el_: ((az_ % 360) / 360 * W * 2, (90 - el_) / 180 * H * 2)  # noqa: E731
    for ca, ce, wd in ((58, 22, 46), (118, 13, 56), (170, 33, 40), (212, 15, 60), (268, 26, 48), (322, 15, 44), (28, 45, 34), (300, 47, 34), (120, 52, 34), (215, 55, 30)):
        im = Image.new("RGBA", (W * 2, H * 2), (0, 0, 0, 0)); d = ImageDraw.Draw(im); n = int(rg.integers(5, 8)); heads = [(ca + wd * ((i + 0.5) / n - 0.5) + rg.uniform(-1, 1), wd * (0.13 + 0.12 * math.sin(math.pi * (i + 0.5) / n)) * rg.uniform(0.85, 1.2)) for i in range(n)]
        for grow, col, dy in ((0.75, INK, 0), (0.0, BONE, 0), (-0.9, "#ffb0cc", -1.6)):
            for shift in (-360, 0, 360):
                for x, r_ in heads:
                    r_ = r_ + grow if grow >= 0 else r_ * 0.80; cx_, cy_ = px(0, ce + r_ * 0.25 + dy)[0] + (x + shift) / 360 * W * 2, px(0, ce + r_ * 0.25 + dy)[1]; k_ = W * 2 / 360; d.ellipse([cx_ - r_ * k_ * 1.15, cy_ - r_ * k_, cx_ + r_ * k_ * 1.15, cy_ + r_ * k_], fill=_c(col))
        y = px(0, ce - wd * 0.035)[1]
        for shift in (-360, 0, 360):                                         # the flat foot
            x0, x1 = (ca - wd * 0.70 + shift) / 360 * W * 2, (ca + wd * 0.70 + shift) / 360 * W * 2; d.rectangle([x0, y, x1, y + wd * 0.40 * W * 2 / 360], fill=(0, 0, 0, 0)); d.rectangle([x0 + wd * 0.115 * W / 180, y - 0.40 * W / 180, x1 - wd * 0.115 * W / 180, y + 0.30 * W / 180], fill=_c(INK))
        air.alpha_composite(im)
    f = np.asarray(air.resize((W, H), Image.LANCZOS), float) / 255; k = f[..., 3:4]; C = C * (1 - k) + f[..., :3] * k
    n1 = nz.fbm3(D[..., 0] * 2.6 + 5, D[..., 1] * 0, D[..., 2] * 2.6, 4, seed=13); hill = 2.6 + 4.0 * n1; C = _lay(C, tg.smooth(-0.15, 0.15, hill - E), "#c86ab0")                                                       # far hills
    im = Image.new("RGBA", (W * 2, H * 2), (0, 0, 0, 0)); d = ImageDraw.Draw(im); x = 0.0; k_ = W * 2 / 360; base = H                                                             # the city
    while x < 360:
        w = rg.uniform(1.0, 3.2); dens = 0.5 + 0.5 * math.sin(math.radians(x * 2 + 40)); h = rg.uniform(0.8, 2.2) + dens * rg.uniform(0, 5.0) * (rg.random() < 0.6); d.rectangle([x * k_, base - h * k_, (x + w) * k_, base + 3 * k_], fill=_c(VIOLET if rg.random() < 0.6 else "#5a2a80"))
        if rg.random() < 0.3:
            d.line([((x + w / 2) * k_, base - h * k_), ((x + w / 2) * k_, base - (h + 1.4) * k_)], fill=_c(VIOLET), width=4)
        for i in np.arange(x + 0.25, x + w - 0.2, 0.42):
            for j in np.arange(0.4, h - 0.25, 0.50):
                if rg.random() < 0.38:
                    d.rectangle([i * k_, base - (j + 0.20) * k_, (i + 0.18) * k_, base - j * k_], fill=_c(YELLOW if rg.random() < 0.7 else ROSE))
        x += w * rg.uniform(0.8, 1.15)
    f = np.asarray(im.resize((W, H), Image.LANCZOS), float) / 255; k = f[..., 3:4]; C = C * (1 - k) + f[..., :3] * k; hz = tg.smooth(0.2, -0.8, E)[..., None]; C = C * (1 - hz) + _col("#8fa85e") * hz
    os.makedirs(os.path.dirname(path), exist_ok=True); Image.fromarray((np.clip(C, 0, 1) * 255 + 0.5).astype(np.uint8)).save(path); return path


if __name__ == "__main__":                                                  # python3 star_jar_art.py <folder> [pics] [sky] [stuff]: look at the sheets
    out = sys.argv[1]; os.makedirs(out, exist_ok=True); want = sys.argv[2:] or ["pics", "sky", "stuff"]; im = lambda q, n: Image.fromarray((np.clip(q, 0, 1) * 255).astype(np.uint8)).save(os.path.join(out, n))  # noqa: E731
    if "sky" in want:
        sky(os.path.join(out, "sky.png"))
    if "pics" in want:
        a = pictures(); bg = np.array([0.45, 0.50, 0.55]); k = a["alpha"][..., None]; im(a["albedo"] * k + bg * (1 - k), "pictures.png")
    if "stuff" in want:
        g = lambda f: f()["albedo"]; up = lambda q: q.repeat(2, 0).repeat(2, 1)  # noqa: E731
        im(np.concatenate([np.concatenate([g(plasma), g(vessel), g(concrete), g(yard)], 1), np.concatenate([g(fields), g(ice), g(frozen), np.concatenate([np.concatenate([g(copper), g(paint_iron)], 1), np.zeros((512, 1024, 3))])], 1)]), "stuff.png"); im(g(glass), "star.png")
