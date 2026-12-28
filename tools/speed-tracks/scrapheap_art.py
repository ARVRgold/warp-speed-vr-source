"""Painted pictures for SCRAPHEAP, all drawn here: sun-bleached cars with ink lines, machine faces, scrap, the burnt orange sky.
Rules: near-white paint (the tint decides the color), black ink, halftone shade, rust. No words, no numbers, no logos, no real makes.
    python3 scrapheap_art.py <folder>        look at the sheets"""
import hashlib
import inspect
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

from mapforge import noise as nz, texgen as tg

INK, BONE, YELLOW, ORANGE, RED, TEAL, RUST, GLASS = "#0d1013", "#f3ead6", "#ffd21f", "#ff7a1c", "#d8331f", "#1f6a6c", "#8a4420", "#16242a"
PM = 100.0                                                                   # atlas pictures carry UVs times PM with tile = PM: the preview then picks the right mip
SIZE = 2048


def rev(*fns):
    """Changes when this picture's code changes, so the texture cache cannot serve an old one."""
    src = open(__file__).read(); mark = "# what the yard " + "is made of"; return hashlib.sha1((src.split(mark)[0] if skins in fns else "".join(inspect.getsource(f) for f in fns)).encode()).hexdigest()[:10]


def _c(h, k=1.0, a=255):
    return tuple(int(min(255, 255 * v * k)) for v in tg.rgb(h)[:3]) + (a,)


class Sheet(object):
    """A see-through sheet. Units: x 0..1 across, y 0..h/w down. Drawn at `ss` times the size."""

    def __init__(self, w, h, bg=None, ss=3):
        self.w, self.h, self.k, self.H = w, h, ss * w, h / w; self.im = Image.new("RGBA", (w * ss, h * ss), _c(bg) if bg else (0, 0, 0, 0)); self.d = ImageDraw.Draw(self.im)

    def poly(self, p, fill, line=None, width=0.012):
        q = [(float(x) * self.k, float(y) * self.k) for x, y in p]
        if fill:
            self.d.polygon(q, fill=_c(fill))
        if line:
            self.d.line(q + q[:2], fill=_c(line), width=max(1, int(width * self.k)), joint="curve")

    def rect(self, x0, y0, x1, y1, fill, line=None, width=0.012):
        self.poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], fill, line, width)

    def oval(self, x, y, rx, ry, fill, line=None, width=0.012, turn=0.0, a0=0, a1=360, n=64):
        a = np.radians(np.linspace(a0, a1, n, endpoint=a1 - a0 < 360)); c, s = math.cos(turn), math.sin(turn); u, v = np.cos(a) * rx, np.sin(a) * ry; self.poly(np.stack([x + u * c - v * s, y + u * s + v * c], 1), fill, line, width)

    def line(self, p, fill, width, w1=None):
        p = np.asarray(p, float); d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]); n = max(2, int(d[-1] / 0.003)); u = np.linspace(0, d[-1], n); x, y = np.interp(u, d, p[:, 0]), np.interp(u, d, p[:, 1]); w = np.linspace(width, width if w1 is None else w1, n) * self.k / 2; f = _c(fill)
        for a, b, r in zip(x * self.k, y * self.k, w):
            self.d.ellipse([a - r, b - r, a + r, b + r], fill=f)

    def dots(self, x0, y0, x1, y1, fill, pitch=0.02, r0=0.0, r1=0.5, axis="y", mask=None):
        """Halftone: dots that grow from r0 to r1 (in pitches) along the axis."""
        f = _c(fill)
        for j in range(int((y1 - y0) / pitch) + 1):
            y = y0 + (j + 0.5) * pitch
            for i in range(int((x1 - x0) / pitch) + 1):
                x = x0 + (i + 0.5 * (j % 2)) * pitch; u = (y - y0) / max(y1 - y0, 1e-6) if axis == "y" else (x - x0) / max(x1 - x0, 1e-6); r = pitch * (r0 + (r1 - r0) * min(max(u, 0), 1))
                if r > pitch * 0.08 and (mask is None or mask(x, y)):
                    self.d.ellipse([(x - r) * self.k, (y - r) * self.k, (x + r) * self.k, (y + r) * self.k], fill=f)

    def done(self):
        return np.asarray(self.im.resize((self.w, self.h), Image.LANCZOS), float) / 255.0


def inside(poly):
    """Point-in-polygon test for the halftone masks."""
    q = np.asarray(poly, float); a, b = q, np.roll(q, -1, 0)

    def f(x, y):
        c = (a[:, 1] > y) != (b[:, 1] > y); d = np.where(np.abs(b[:, 1] - a[:, 1]) < 1e-9, 1e-9, b[:, 1] - a[:, 1]); return bool((c & (x < (b[:, 0] - a[:, 0]) * (y - a[:, 1]) / d + a[:, 0])).sum() % 2)
    return f


# ------------------------------------------------------------------------------------------------ the cars
# Side outlines in meters, the front to the right (+x), the ground at 0. Four bodies of our own: a saloon, a long wagon, a pickup, a box van.
BODY = dict(
    saloon=dict(low=[(-2.14, 0.30), (2.10, 0.28), (2.22, 0.50), (2.16, 0.76), (0.92, 0.94), (-1.28, 0.97), (-2.12, 0.92), (-2.22, 0.58)], cab=[(0.92, 0.94), (0.28, 1.43), (-0.86, 1.45), (-1.28, 0.97)],
                win=[[(0.74, 0.96), (0.24, 1.34), (-0.14, 1.36), (-0.14, 0.97)], [(-0.24, 0.97), (-0.24, 1.36), (-0.82, 1.36), (-1.10, 0.98)]], doors=(0.62, -0.19, -0.98), wheels=(1.36, -1.32)),
    wagon=dict(low=[(-2.18, 0.30), (2.12, 0.28), (2.24, 0.50), (2.18, 0.78), (1.02, 0.95), (-2.20, 0.98), (-2.26, 0.58)], cab=[(1.02, 0.95), (0.44, 1.44), (-1.86, 1.50), (-2.20, 0.98)],
               win=[[(0.84, 0.98), (0.40, 1.36), (0.02, 1.37), (0.02, 0.98)], [(-0.08, 0.98), (-0.08, 1.37), (-0.86, 1.39), (-0.86, 0.99)], [(-0.96, 0.99), (-0.96, 1.39), (-1.76, 1.41), (-1.98, 1.00)]], doors=(0.72, -0.03, -0.91), wheels=(1.38, -1.42)),
    pickup=dict(low=[(-2.24, 0.40), (2.10, 0.34), (2.24, 0.56), (2.18, 0.90), (1.00, 1.02), (-0.50, 1.02), (-2.26, 0.99), (-2.30, 0.66)], cab=[(1.00, 1.02), (0.50, 1.56), (-0.36, 1.58), (-0.50, 1.02)],
                win=[[(0.82, 1.05), (0.46, 1.47), (-0.28, 1.49), (-0.36, 1.05)]], doors=(0.70, -0.50), wheels=(1.40, -1.40)),
    van=dict(low=[(-2.12, 0.30), (2.02, 0.28), (2.16, 0.46), (2.10, 1.02), (-2.18, 1.06), (-2.20, 0.50)], cab=[(2.10, 1.02), (1.62, 1.84), (-2.06, 1.90), (-2.18, 1.06)],
             win=[[(1.92, 1.08), (1.54, 1.70), (0.98, 1.72), (0.98, 1.08)], [(0.84, 1.10), (0.84, 1.68), (-0.02, 1.70), (-0.02, 1.10)], [(-0.16, 1.10), (-0.16, 1.70), (-1.00, 1.72), (-1.00, 1.10)], [(-1.14, 1.10), (-1.14, 1.72), (-1.90, 1.74), (-1.98, 1.10)]], doors=(1.84, 0.92, -0.08), wheels=(1.34, -1.34)))
KINDS = ("saloon", "wagon", "pickup", "van")
BX, WR = 2.40, 0.36                                                          # half the length a side picture covers; wheel radius


def outline(kind):
    """The way over the top: (x, y) points from under the rear bumper to under the front bumper."""
    b = BODY[kind]; low, cab = b["low"], b["cab"]; rear = [low[0]] + low[:0:-1]; q = []
    for p in rear:                                                           # rear bumper up to the window, over the roof, down the hood
        if p == cab[3]:
            q += [cab[3], cab[2], cab[1]]
        else:
            q.append(p)
    if cab[3] not in rear:
        raise ValueError(kind)
    return q


def _rust(s, rng, n, x0, y0, x1, y1, ok, big=0.05):
    for _ in range(n):
        x, y = rng.uniform(x0, x1), rng.uniform(y0, y1); r = rng.uniform(0.25, 1.0) * big
        if not ok(x, y):
            continue
        a = np.sort(rng.uniform(0, 2 * math.pi, 11)); k = rng.uniform(0.55, 1.15, 11); p = np.stack([x + r * np.cos(a) * k * 1.4, y + r * np.sin(a) * k], 1); s.poly(p, "#a35a2c"); s.poly(np.stack([x + r * np.cos(a) * k * 0.9, y + r * np.sin(a) * k * 0.62], 1), "#5f2f1a")


def car_side(w, h, kind):
    b = BODY[kind]; s = Sheet(w, h, INK); m = 1 / (2 * BX); f = lambda q: [((x + BX) * m, s.H - y * m) for x, y in q]  # noqa: E731
    rng = np.random.default_rng(100 + KINDS.index(kind)); low, cab = f(b["low"]), f(b["cab"]); s.poly(low, BONE); s.poly(cab, BONE); il, ic = inside(low), inside(cab); wy = s.H - WR * m
    s.dots(0, s.H - 0.62 * m, 1, s.H - 0.22 * m, "#6d6a64", 0.0125, 0.0, 0.62, "y", il); s.rect(0.03, s.H - 0.40 * m, 0.97, s.H - 0.36 * m, "#3a3836")
    belt = max(p[1] for p in b["low"]) - 0.17; s.line(f([(-2.1, belt), (2.1, belt - 0.06)]), "#8f8a80", 0.006); s.line(f([(-2.1, belt - 0.025), (2.1, belt - 0.085)]), INK, 0.0035)
    _rust(s, rng, 9, 0.05, s.H - 0.75 * m, 0.95, s.H - 0.30 * m, il, 0.030); _rust(s, rng, 5, 0.1, s.H - 1.0 * m, 0.9, s.H - 0.7 * m, il, 0.022)
    for q in b["win"]:
        q = f(q); s.poly(q, GLASS, INK, 0.010); x0, x1 = min(p[0] for p in q), max(p[0] for p in q); y0, y1 = min(p[1] for p in q), max(p[1] for p in q); iw = inside(q); s.dots(x0, y0, x1, y1, "#46707a", 0.0135, 0.62, 0.0, "y", iw)
        g = x0 + (x1 - x0) * rng.uniform(0.25, 0.5); d = (y1 - y0) * 0.55; s.poly([(g, y0 + 0.012), (g + 0.018, y0 + 0.012), (g + 0.018 - d, y1 - 0.012), (g - d, y1 - 0.012)] if iw(g + 0.01 - d, y1 - 0.016) else [(g, y0 + 0.014), (g + 0.016, y0 + 0.014), (g + 0.004, y0 + 0.05), (g - 0.012, y0 + 0.05)], "#dfeee8")
    c = b["win"][-1 if kind != "van" else 1]; cx, cy = np.mean(f(c), 0); s.line([(cx - 0.02, cy - 0.02), (cx, cy), (cx + 0.028, cy - 0.024)], BONE, 0.003); s.line([(cx - 0.01, cy + 0.03), (cx, cy), (cx + 0.03, cy + 0.02)], BONE, 0.003)
    sill, top = 0.36, belt + 0.14
    for x in b["doors"]:
        s.line(f([(x, top), (x - 0.02, sill)]), INK, 0.0055)
    for x in b["doors"][:-1]:
        s.line(f([(x - 0.62, belt + 0.02), (x - 0.42, belt + 0.02)]), INK, 0.010)
    if kind == "pickup":
        s.line(f([(-0.56, 1.0), (-0.56, 0.45)]), INK, 0.008); s.line(f([(-2.2, 0.93), (-0.6, 0.95)]), INK, 0.007)
    if kind == "van":
        for y in (1.79, 1.0):
            s.line(f([(-2.0, y), (1.5, y - 0.03)]), "#8f8a80", 0.007)
    front, rear = max(p[0] for p in b["low"]), min(p[0] for p in b["low"]); s.poly(f([(front - 0.16, 0.74), (front - 0.02, 0.72), (front - 0.01, 0.58), (front - 0.16, 0.58)]), "#ffcf7a", INK, 0.005); s.poly(f([(rear + 0.14, 0.82), (rear + 0.03, 0.82), (rear + 0.02, 0.62), (rear + 0.14, 0.62)]), "#e0402a", INK, 0.005)
    for x, sg in ((front, 1), (rear, -1)):
        s.poly(f([(x - sg * 0.42, 0.50), (x, 0.50), (x, 0.38), (x - sg * 0.42, 0.38)]), "#b9b6ac", INK, 0.006)
    for x in b["wheels"]:
        s.oval((x + BX) * m, wy, 0.47 * m, 0.47 * m, INK); s.rect((x + BX - 0.47) * m, wy, (x + BX + 0.47) * m, s.H, INK)
    s.poly(low, None, INK, 0.013); s.poly(cab, None, INK, 0.013); return s.done()


def car_top(w, h, kind):
    """The strip over the top, rear bumper on the left, front bumper on the right."""
    q = np.array(outline(kind)); d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]); d /= d[-1]; s = Sheet(w, h, BONE); H = s.H; rng = np.random.default_rng(200 + KINDS.index(kind)); cab = BODY[kind]["cab"]; at = lambda p: d[[tuple(r) for r in q].index(p)]  # noqa: E731
    rw0, rw1, ws0, ws1 = at(cab[3]), at(cab[2]), at(cab[1]), at(cab[0]); s.dots(0, 0, 1, H * 0.30, "#8a857a", 0.016, 0.55, 0.0, "y"); s.dots(0, H * 0.72, 1, H, "#8a857a", 0.016, 0.0, 0.55, "y"); _rust(s, rng, 10, rw1, 0.02, ws0, H - 0.02, lambda x, y: True, 0.040); _rust(s, rng, 6, ws1, 0.03, 0.9, H - 0.03, lambda x, y: True, 0.030)
    for a, b in ((rw0, rw1), (ws0, ws1)):
        s.rect(a + 0.004, 0.05 * H, b - 0.004, 0.95 * H, GLASS, INK, 0.012); s.dots(a + 0.01, 0.08 * H, b - 0.01, 0.92 * H, "#46707a", 0.016, 0.5, 0.05, "x" if a > 0.4 else "y"); s.line([(a + 0.018, 0.30 * H), (b - 0.018, 0.18 * H)], "#dfeee8", 0.010)
    c = np.array([(ws0 + ws1) / 2, 0.66 * H])
    for a in rng.uniform(0, 6.3, 7):
        s.line([c, c + 0.055 * np.array([math.cos(a), math.sin(a)])], BONE, 0.0035)
    if kind == "pickup":                                                     # the open bed
        a, b = d[2] + 0.012, rw0; s.rect(a, 0.10 * H, b - 0.012, 0.90 * H, "#2a2826", INK, 0.012)
        for k in range(6):
            y = (0.20 + 0.12 * k) * H; s.line([(a + 0.01, y), (b - 0.022, y)], "#5a544c", 0.006)
    s.line([(ws1 + 0.012, 0.22 * H), (0.80, 0.25 * H)], INK, 0.006); s.line([(ws1 + 0.012, 0.78 * H), (0.80, 0.75 * H)], INK, 0.006); s.line([(ws1 + 0.03, 0.50 * H), (0.80, 0.50 * H)], "#8f8a80", 0.008)
    g = d[-3]; s.rect(g, 0.06 * H, d[-2] + 0.01, 0.94 * H, "#22211f")          # the face: grille, lamps, bumper
    for k in range(9):
        y = (0.30 + 0.05 * k) * H; s.line([(g + 0.008, y), (d[-2] - 0.004, y)], "#a8a498", 0.004)
    for y in (0.16, 0.84):
        s.oval((g + d[-2]) / 2, y * H, 0.036, 0.036, "#ffe0a0", INK, 0.008)
    s.rect(d[-2] + 0.004, 0.0, 1.0, H, "#b9b6ac", INK, 0.008); r = d[2]; s.rect(d[1], 0.0, r, H, "#6a665e")
    for y in (0.14, 0.86):
        s.rect(d[1] + 0.006, (y - 0.10) * H, r - 0.004, (y + 0.10) * H, "#e0402a", INK, 0.006)
    s.rect(d[1] + 0.008, 0.40 * H, r - 0.008, 0.60 * H, "#d8d0b8", INK, 0.005); s.rect(0, 0, d[1], H, "#b9b6ac", INK, 0.008); s.rect(0.003, 0.003, 0.997, H - 0.003, None, INK, 0.014); return s.done()


def wheel(w, h, kind):
    s = Sheet(w, h, "#1b1a1a"); s.oval(0.5, 0.5, 0.50, 0.50, "#24211f"); s.oval(0.5, 0.5, 0.44, 0.44, "#383330"); s.oval(0.5, 0.5, 0.41, 0.41, "#24211f"); s.oval(0.5, 0.5, 0.30, 0.30, "#c9c2b0", INK, 0.02)
    for k in range(6 if kind else 9):
        a = 2 * math.pi * k / (6 if kind else 9); s.oval(0.5 + 0.20 * math.cos(a), 0.5 + 0.20 * math.sin(a), 0.062 if kind else 0.036, 0.062 if kind else 0.036, INK)
    s.oval(0.5, 0.5, 0.10, 0.10, "#8a5a34" if kind else "#e8e2d0", INK, 0.02); s.dots(0.2, 0.5, 0.8, 0.82, INK, 0.05, 0.0, 0.45, "y", lambda x, y: (x - .5) ** 2 + (y - .5) ** 2 < 0.084); return s.done()


def bus_side(w, h):
    s = Sheet(w, h, BONE); H = s.H; rng = np.random.default_rng(31); s.dots(0, 0.60 * H, 1, H, "#6d6a64", 0.012, 0.0, 0.62, "y"); s.rect(0, 0.50 * H, 1, 0.60 * H, "#c9b896"); s.line([(0, 0.50 * H), (1, 0.50 * H)], INK, 0.006); s.line([(0, 0.60 * H), (1, 0.60 * H)], INK, 0.006)
    for row, (y0, y1) in enumerate(((0.07, 0.24), (0.31, 0.47))):
        for k in range(9):
            x0 = 0.035 + k * 0.104
            if row and k == 8:
                continue
            broken = rng.random() < 0.25; s.rect(x0, y0 * H, x0 + 0.088, y1 * H, INK if broken else GLASS, INK, 0.007); s.dots(x0 + 0.004, y0 * H, x0 + 0.084, y1 * H, "#46707a", 0.011, 0.0 if broken else 0.6, 0.0, "y"); s.poly([(x0 + 0.05, (y0 + 0.015) * H), (x0 + 0.062, (y0 + 0.015) * H), (x0 + 0.03, (y1 - 0.015) * H), (x0 + 0.018, (y1 - 0.015) * H)], "#dfeee8" if not broken else "#33454a")
    s.rect(0.875, 0.31 * H, 0.955, 0.92 * H, GLASS, INK, 0.007); s.line([(0.915, 0.31 * H), (0.915, 0.92 * H)], INK, 0.006)
    _rust(s, rng, 26, 0.02, 0.62 * H, 0.98, 0.95 * H, lambda x, y: True, 0.026); _rust(s, rng, 9, 0.02, 0.02 * H, 0.98, 0.60 * H, lambda x, y: True, 0.014)
    for x in (0.17, 0.76):
        s.oval(x, H, 0.075, 0.075, INK); s.oval(x, H * 0.985, 0.052, 0.052, "#2a2624"); s.oval(x, H * 0.985, 0.030, 0.030, "#c9c2b0", INK, 0.005)
    s.rect(0.002, 0.002, 0.998, H - 0.002, None, INK, 0.010); return s.done()


def bus_face(w, h):
    s = Sheet(w, h, BONE); H = s.H; s.rect(0.08, 0.08 * H, 0.92, 0.26 * H, GLASS, INK, 0.02); s.rect(0.08, 0.38 * H, 0.92, 0.62 * H, GLASS, INK, 0.02); s.dots(0.1, 0.38 * H, 0.9, 0.62 * H, "#46707a", 0.035, 0.6, 0.0, "y"); s.line([(0.5, 0.38 * H), (0.5, 0.62 * H)], INK, 0.02); s.line([(0.25, 0.58 * H), (0.38, 0.42 * H)], "#dfeee8", 0.03); s.rect(0.18, 0.29 * H, 0.82, 0.355 * H, INK)
    for x in (0.18, 0.82):
        s.oval(x, 0.77 * H, 0.085, 0.085, "#ffe0a0", INK, 0.022)
    s.rect(0.32, 0.72 * H, 0.68, 0.82 * H, INK); s.rect(0.02, 0.88 * H, 0.98, 0.95 * H, "#b9b6ac", INK, 0.02); _rust(s, np.random.default_rng(3), 6, 0.05, 0.64 * H, 0.95, 0.9 * H, lambda x, y: True, 0.05); s.rect(0.006, 0.006, 0.994, H - 0.006, None, INK, 0.026); return s.done()


def bale(w, h, seed):
    """A car after the press: crumpled bands of different paint, folded along ink creases."""
    n = max(w, h); s = Sheet(w, h, "#6a625a"); rng = np.random.default_rng(seed); cols = ("#c8512c", "#d8a030", "#d8ccb0", "#3f7f7c", "#7a9aa0", "#7a3324", "#4a4a48", "#b98a5a", "#a8a498"); y = -0.05
    while y < s.H:
        d = rng.uniform(0.05, 0.13); x = -0.05; z = [(q, y + rng.uniform(-0.022, 0.022)) for q in np.linspace(-0.05, 1.05, 12)]
        while x < 1.0:
            q = rng.uniform(0.14, 0.42); c = cols[rng.integers(len(cols))]; k = [(np.clip(a, x, x + q), b) for a, b in z if x - 0.1 <= a <= x + q + 0.1]
            if len(k) > 1:
                s.poly(k + [(a, b + d + 0.03) for a, b in k[::-1]], c); s.line([(x, y - 0.01), (x + rng.uniform(-0.02, 0.02), y + d + 0.02)], INK, 0.009)
            x += q
        s.line(z, INK, 0.011, 0.007); s.line([(a, b + 0.012) for a, b in z], "#f0e6d0", 0.0045); y += d
    s.dots(0, 0, 1, s.H, INK, 0.026, 0.05, 0.50, "y")
    for _ in range(3):
        x, y = rng.uniform(0.15, 0.85), rng.uniform(0.15, s.H - 0.15); s.oval(x, y, 0.075, 0.045, "#1b1a1a", INK, 0.01, rng.uniform(-0.5, 0.5)); s.oval(x, y, 0.036, 0.022, "#c9c2b0", INK, 0.008)
    for x in (0.27, 0.73):
        s.rect(x - 0.012, 0, x + 0.012, s.H, "#2a2826")                       # two steel straps
    s.rect(0.004, 0.004, 0.996, s.H - 0.004, None, INK, 0.022); return s.done()


def cab_face(w, h):
    """The front of a machine: a cabin whose windows look at you, a radiator full of teeth."""
    s = Sheet(w, h, BONE); H = s.H; rng = np.random.default_rng(8); s.dots(0, 0.60 * H, 1, H, "#6d6a64", 0.024, 0.0, 0.6, "y")
    for sg in (-1, 1):                                                       # eyes: slanted windows, lamps lit behind them
        X = lambda x, sg=sg: 0.5 + sg * x  # noqa: E731
        q = [(X(0.05), 0.33 * H), (X(0.44), 0.16 * H), (X(0.45), 0.44 * H), (X(0.09), 0.50 * H)]; s.poly(q, "#ffc23a", INK, 0.030); s.dots(0, 0.14 * H, 1, 0.5 * H, ORANGE, 0.030, 0.62, 0.0, "y", inside(q)); s.oval(X(0.25), 0.375 * H, 0.055, 0.085, INK); s.poly([(X(0.0), 0.25 * H), (X(0.47), 0.06 * H), (X(0.48), 0.145 * H), (X(0.0), 0.335 * H)], INK)
    s.rect(0.10, 0.60 * H, 0.90, 0.88 * H, INK)
    for k in range(8):
        x = 0.10 + 0.1 * k; s.poly([(x + 0.008, 0.605 * H), (x + 0.092, 0.605 * H), (x + 0.05, 0.755 * H)], "#d8ccb0"); s.poly([(x - 0.042 if k else x, 0.876 * H), (x + 0.042, 0.876 * H), (x, 0.745 * H)] if k else [(0.102, 0.876 * H), (0.142, 0.876 * H), (0.102, 0.745 * H)], "#c8bca0")
    _rust(s, rng, 12, 0.02, 0.5 * H, 0.98, H, lambda x, y: not (0.08 < x < 0.92 and 0.58 * H < y < 0.9 * H), 0.05); _rust(s, rng, 5, 0.02, 0.0, 0.98, 0.14 * H, lambda x, y: True, 0.04)
    for x in (0.045, 0.955):
        for y in (0.06, 0.55, 0.94):
            s.oval(x, y * H, 0.016, 0.016, INK)
    s.rect(0.006, 0.006, 0.994, H - 0.006, None, INK, 0.026); return s.done()


def chevrons(w, h):
    s = Sheet(w, h, YELLOW); H = s.H; rng = np.random.default_rng(12)
    for k in range(-1, 5):
        x = k * 0.27; s.poly([(x, 0), (x + 0.135, 0), (x + 0.135 + H * 0.42, H / 2), (x + 0.135, H), (x, H), (x + H * 0.42, H / 2)], INK)
    _rust(s, rng, 12, 0, 0, 1, H, lambda x, y: y < 0.12 * H or y > 0.86 * H or x < 0.06 or x > 0.94, 0.045); s.rect(0.004, 0.004, 0.996, H - 0.004, None, INK, 0.018); return s.done()


def stripes(w, h):
    s = Sheet(w, h, YELLOW); H = s.H; rng = np.random.default_rng(13); n = max(4, int(round(1 / H)) * 2)
    for k in range(-2, n + 2):
        x = k / n * 1.0; s.poly([(x, 0), (x + 0.5 / n, 0), (x + 0.5 / n + H, H), (x + H, H)], INK)
    _rust(s, rng, 14, 0, 0, 1, H, lambda x, y: True, 0.022); return s.done()


def cabin(w, h):
    """One wall panel of the airliner from inside: torn lining, ribs, a window with the sunset in it, a locker above."""
    s = Sheet(w, h, "#c8b89a"); H = s.H; s.dots(0, 0, 1, H, "#4a4038", 0.030, 0.10, 0.50, "y"); s.rect(0, 0, 1, 0.20 * H, "#a89878", INK, 0.012); s.rect(0.36, 0.13 * H, 0.64, 0.155 * H, INK)
    for x in (0.04, 0.96):
        s.rect(x - 0.045, 0, x + 0.045, H, "#5a5046", INK, 0.012)
        for k in range(9):
            s.oval(x, (0.06 + 0.11 * k) * H, 0.012, 0.012, "#a89a84")
    s.poly([(0.14, H), (0.22, 0.82 * H), (0.34, 0.86 * H), (0.47, 0.78 * H), (0.60, 0.87 * H), (0.78, 0.80 * H), (0.88, H)], "#241f1c", INK, 0.010); s.oval(0.5, 0.47 * H, 0.215, 0.165 * H / max(H, 1e-6) * 1.35, "#e8dcc0", INK, 0.014); return s.done()


def tail_art(w, h):
    """The tail of the dead airliner: a flat stylized bird with a cross for an eye, stripes flying off its wing. No airline ever had it."""
    s = Sheet(w, h, "#d8482a"); H = s.H; s.dots(0, 0, 1, H, "#7a1e18", 0.028, 0.0, 0.5, "y")
    for k, c in enumerate((YELLOW, BONE, "#2a8a88")):
        s.poly([(0.0, (0.86 - 0.10 * k) * H), (0.62, (0.60 - 0.055 * k) * H), (0.62, (0.55 - 0.055 * k) * H), (0.0, (0.79 - 0.10 * k) * H)], c)
    s.poly([(0.42, 0.66 * H), (0.70, 0.60 * H), (0.88, 0.40 * H), (0.99, 0.37 * H), (0.88, 0.32 * H), (0.80, 0.22 * H), (0.66, 0.26 * H), (0.58, 0.42 * H), (0.34, 0.14 * H), (0.40, 0.40 * H)], INK); s.line([(0.76, 0.27 * H), (0.83, 0.34 * H)], BONE, 0.018); s.line([(0.83, 0.27 * H), (0.76, 0.34 * H)], BONE, 0.018); return s.done()


def poster(w, h, kind):
    """Painted boards round the yard: a fist with a wrench, a howling dog, a wheel on fire. Two colors and ink."""
    a, b = ((ORANGE, BONE), (YELLOW, TEAL), ("#2a8a88", ORANGE))[kind]; s = Sheet(w, h, a); H = s.H; cx, cy = 0.5, 0.52 * H
    for k in range(16):
        q, d = 2 * math.pi * k / 16, 2 * math.pi / 64; s.poly([(cx, cy), (cx + 1.4 * math.cos(q - d), cy + 1.4 * math.sin(q - d)), (cx + 1.4 * math.cos(q + d), cy + 1.4 * math.sin(q + d))], b)
    if kind == 0:
        s.line([(0.5, 0.98 * H), (0.5, 0.60 * H)], INK, 0.26); s.oval(0.5, 0.50 * H, 0.20, 0.17, INK)
        for k in range(4):
            s.oval(0.36 + 0.092 * k, 0.40 * H, 0.052, 0.065, INK); s.line([(0.36 + 0.092 * k, 0.44 * H), (0.36 + 0.092 * k, 0.52 * H)], a, 0.012)
        s.line([(0.12, 0.50 * H), (0.88, 0.50 * H)], INK, 0.085); s.line([(0.14, 0.50 * H), (0.86, 0.50 * H)], BONE, 0.050); s.oval(0.90, 0.50 * H, 0.095, 0.095, INK); s.oval(0.90, 0.50 * H, 0.072, 0.072, BONE); s.poly([(0.90, 0.46 * H), (1.0, 0.44 * H), (1.0, 0.56 * H), (0.90, 0.54 * H)], a, INK, 0.012); s.oval(0.10, 0.50 * H, 0.080, 0.080, INK); s.oval(0.10, 0.50 * H, 0.058, 0.058, BONE); s.oval(0.10, 0.50 * H, 0.028, 0.028, INK)
        for k in range(3):
            s.line([(0.42 + 0.08 * k, 0.72 * H), (0.42 + 0.08 * k, 0.90 * H)], a, 0.012)
    elif kind == 1:
        s.poly([(0.10, H), (0.20, 0.66 * H), (0.34, 0.52 * H), (0.30, 0.34 * H), (0.40, 0.42 * H), (0.52, 0.34 * H), (0.80, 0.10 * H), (0.90, 0.16 * H), (0.70, 0.36 * H), (0.94, 0.30 * H), (0.92, 0.38 * H), (0.70, 0.52 * H), (0.66, 0.70 * H), (0.80, H)], INK); s.poly([(0.68, 0.36 * H), (0.76, 0.27 * H), (0.76, 0.35 * H)], BONE); s.poly([(0.78, 0.35 * H), (0.84, 0.32 * H), (0.80, 0.27 * H)], BONE); s.line([(0.50, 0.42 * H), (0.57, 0.40 * H)], BONE, 0.022)
        for k in range(5):
            s.poly([(0.30 + 0.09 * k, (0.66 + 0.006 * k) * H), (0.36 + 0.09 * k, (0.66 + 0.006 * k) * H), (0.32 + 0.09 * k, 0.76 * H)], BONE)
        s.line([(0.24, 0.655 * H), (0.70, 0.675 * H)], RED, 0.030)
    else:
        for k in range(9):
            q = -math.pi / 2 + (k - 4) * 0.42; r = 0.46 - 0.05 * abs(k - 4) + 0.05 * (k % 2); s.poly([(cx + 0.27 * math.cos(q - 0.24), cy + 0.27 * math.sin(q - 0.24)), (cx + r * math.cos(q + 0.10), cy + 0.03 + r * math.sin(q + 0.10)), (cx + 0.27 * math.cos(q + 0.24), cy + 0.27 * math.sin(q + 0.24))], YELLOW, INK, 0.016)
        s.oval(cx, cy + 0.06, 0.30, 0.30, INK); s.oval(cx, cy + 0.06, 0.155, 0.155, BONE)
        for k in range(5):
            q = 2 * math.pi * k / 5 - math.pi / 2; s.oval(cx + 0.092 * math.cos(q), cy + 0.06 + 0.092 * math.sin(q), 0.030, 0.030, INK)
        s.oval(cx, cy + 0.06, 0.034, 0.034, RED, INK, 0.012)
    s.dots(0, 0.78 * H, 1, H, INK, 0.030, 0.0, 0.42, "y"); _rust(s, np.random.default_rng(40 + kind), 9, 0, 0, 1, H, lambda x, y: min(x, 1 - x) < 0.08 or min(y, H - y) < 0.06, 0.035); s.rect(0.006, 0.006, 0.994, H - 0.006, None, INK, 0.024); return s.done()


def dial(w, h):
    s = Sheet(w, h, INK); s.oval(0.5, 0.5, 0.49, 0.49, "#b9b6ac"); s.oval(0.5, 0.5, 0.43, 0.43, BONE, INK, 0.02); s.oval(0.5, 0.5, 0.40, 0.40, RED, None, a0=-60, a1=20); s.poly([(0.5, 0.5), (0.5 + 0.4 * math.cos(math.radians(-60)), 0.5 + 0.4 * math.sin(math.radians(-60))), (0.9, 0.5 + 0.137)], RED); s.oval(0.5, 0.5, 0.30, 0.30, BONE)
    for k in range(13):
        q = math.radians(140 + 260 * k / 12); s.line([(0.5 + 0.40 * math.cos(q), 0.5 + 0.40 * math.sin(q)), (0.5 + 0.32 * math.cos(q), 0.5 + 0.32 * math.sin(q))], INK, 0.022)
    s.line([(0.40, 0.60), (0.76, 0.28)], INK, 0.045, 0.012); s.oval(0.5, 0.5, 0.06, 0.06, INK); return s.done()


AT = dict(saloon=(0, 0, 672, 288), wagon=(672, 0, 672, 288), pickup=(1344, 0, 672, 288), van=(0, 288, 672, 288), topsaloon=(672, 288, 672, 288), topwagon=(1344, 288, 672, 288), toppickup=(0, 576, 672, 288), topvan=(672, 576, 672, 288),
          wheel0=(1344, 576, 288, 288), wheel1=(1632, 576, 288, 288), busside=(0, 864, 1344, 384), busface=(1344, 864, 256, 384), cab=(1600, 864, 448, 448), bale0=(0, 1248, 400, 400), bale1=(400, 1248, 400, 400), bale2=(800, 1248, 400, 400), chev=(1200, 1312, 400, 200), stripes=(1200, 1512, 848, 128),
          dial=(1600, 1312, 200, 200), cabin=(1800, 1312, 200, 200), post0=(0, 1648, 300, 400), post1=(300, 1648, 300, 400), post2=(600, 1648, 300, 400), tail=(900, 1648, 512, 400), white=(1412, 1648, 64, 64), dark=(1476, 1648, 64, 64))


def cell(name, inset=1.5):
    """(u0, v0, u1, v1) of a picture, v upward, times PM."""
    x, y, w, h = AT[name]; q = inset; return ((x + q) / SIZE * PM, (1 - (y + h - q) / SIZE) * PM, (x + w - q) / SIZE * PM, (1 - (y + q) / SIZE) * PM)


def _draw(name, w, h):
    if name in KINDS:
        return car_side(w, h, name)
    if name[:3] == "top":
        return car_top(w, h, name[3:])
    k = int(name[-1]) if name[-1].isdigit() else 0
    if name in ("white", "dark"):
        return np.ones((h, w, 4)) * (np.array(tg.rgb(BONE if name == "white" else "#1b1a1a")[:3].tolist() + [1.0]))
    return dict(wheel=lambda: wheel(w, h, k), busside=lambda: bus_side(w, h), busface=lambda: bus_face(w, h), cab=lambda: cab_face(w, h), bale=lambda: bale(w, h, 50 + k), chev=lambda: chevrons(w, h), stripes=lambda: stripes(w, h), dial=lambda: dial(w, h), cabin=lambda: cabin(w, h), post=lambda: poster(w, h, k), tail=lambda: tail_art(w, h))[name.rstrip("0123456789")]()


def skins(size=SIZE, rev=""):
    a = np.zeros((SIZE, SIZE, 3)); a[:] = tg.rgb("#8a857a")[:3]
    for name, (x, y, w, h) in AT.items():
        a[y:y + h, x:x + w] = _draw(name, w, h)[..., :3]
    n = nz.tile_fbm(SIZE, 10, 5, seed=5); g = nz.tile_fbm(SIZE, 90, 2, seed=6); lum = a.mean(2); k = 1 + (0.13 * n + 0.10 * g) * tg.smooth(0.25, 0.6, lum); a = a * k[..., None]; return tg.out(np.clip(a, 0, 1), None, 0.9)


# ------------------------------------------------------------------------------------------------
# what the yard is made of
def _blob(x, y, r, n=44, seed=0, wob=0.16, sq=1.0, turn=0.0):
    """A lazy closed outline round (x, y)."""
    q = np.arange(n) * 2 * math.pi / n; g = np.random.default_rng(seed); p = g.uniform(0, 6.3, 3); k = r * (1 + wob * np.sin(2 * q + p[0]) + 0.62 * wob * np.sin(3 * q + p[1]) + 0.36 * wob * np.sin(5 * q + p[2])); a, b = k * np.cos(q), k * np.sin(q) * sq; return [(x + u * math.cos(turn) - v * math.sin(turn), y + u * math.sin(turn) + v * math.cos(turn)) for u, v in zip(a, b)]


OIL = ("#0f0c14", "#5a2a9c", "#d8307e", "#ff7a24", "#ffd640", "#2fd0b4", "#24489c", "#0d0b16")            # the rainbow of a drop of oil on water, from the rim inward


def _print(size, ss, bg):
    """A picture that repeats: (image, draw function that draws a shape in every neighbor it reaches)."""
    n = size * ss; im = Image.new("RGB", (n, n), _c(bg)[:3]); d = ImageDraw.Draw(im)

    def poly(p, col):
        x, y = [q[0] for q in p], [q[1] for q in p]
        for sx in (-1, 0, 1):
            for sy in (-1, 0, 1):
                if max(x) + sx > 0 and min(x) + sx < 1 and max(y) + sy > 0 and min(y) + sy < 1:
                    d.polygon([((a + sx) * n, (b + sy) * n) for a, b in p], fill=_c(col)[:3])
    return im, poly


def _dots(a, size, n, amount, ink):
    """Halftone over a finished picture: amount 0..1 where the dots grow."""
    X, Y = nz.grid(size); u, v = (X + Y) * n, (X - Y) * n; d = np.hypot(u - np.floor(u) - 0.5, v - np.floor(v) - 0.5); k = tg.smooth(0.06, -0.06, d - 0.60 * np.sqrt(np.clip(amount, 0, 1)))[..., None]; return a * (1 - k) + tg.rgb(ink)[:3] * k


def _tread(poly, line, w, col, step=0.0125):
    """The print of a crawler or a big tire along a row of points: slanted bars left and right of a bare middle."""
    P = np.asarray(line, float); d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
    for s in np.arange(0, d[-1], step):
        c, f = np.array([np.interp(s, d, P[:, k]) for k in (0, 1)]), np.array([np.interp(s, d, T[:, k]) for k in (0, 1)]); r = np.array([-f[1], f[0]])
        for sg in (-1, 1):
            a, b = c + r * sg * w * 0.08, c + r * sg * w * 0.5 - f * step * 0.9; poly([tuple(a), tuple(b), tuple(b + f * step * 0.52), tuple(a + f * step * 0.52)], col)


def yard(size=1024, rev=""):
    """The yard's ground as a print, 56 m a tile: torn fields of rust, ocher and plum with ink edges, rust that blooms like flowers, crawler prints that cross, drops of oil with the rainbow in them, nuts and washers."""
    im, poly = _print(size, 2, "#b8693a"); r = np.random.default_rng(24)
    for k, (x, y, q, c) in enumerate(((0.20, 0.24, 0.23, "#cf8a44"), (0.72, 0.16, 0.20, "#93473a"), (0.52, 0.60, 0.25, "#d79a50"), (0.10, 0.74, 0.19, "#8a4040"), (0.86, 0.66, 0.18, "#c27038"), (0.36, 0.92, 0.15, "#7c3c44"))):
        z = _blob(x, y, q, 34, 40 + k, 0.20); poly(_blob(x, y, q + 0.0065, 34, 40 + k, 0.20), "#3a1a1c"); poly(z, c)
    t = np.linspace(-0.05, 1.05, 90); two = 2 * math.pi
    for x0, amp, ph, w in ((0.30, 0.07, 0.4, 0.052), (0.44, 0.07, 0.4, 0.052), (0.80, 0.05, 3.0, 0.038)):
        _tread(poly, np.stack([x0 + amp * np.sin(two * t + ph), t], 1), w, "#4a2324", 0.0145)
    _tread(poly, np.stack([t, 0.42 + 0.06 * np.sin(two * t + 1.0)], 1), 0.044, "#4a2324", 0.0145)
    for k, (x, y, q) in enumerate(((0.13, 0.12, 0.060), (0.62, 0.36, 0.075), (0.90, 0.88, 0.056), (0.24, 0.60, 0.050), (0.57, 0.83, 0.040))):     # rust in bloom: petals round petals
        for m, (f, c) in enumerate(((1.10, "#3a1a1c"), (1.0, "#e2632a"), (0.70, "#f59a38"), (0.42, "#8e2f24"), (0.18, "#ffd07a"))):
            a = np.arange(60) * two / 60; b = q * f * (1 + 0.13 * np.abs(np.sin(a * 3.5 + m * 0.7)) - 0.05); poly([(x + b_ * math.cos(a_), y + b_ * math.sin(a_)) for a_, b_ in zip(a, b)], c)
    for k, (x, y, q) in enumerate(((0.80, 0.42, 0.058), (0.40, 0.16, 0.042), (0.08, 0.44, 0.036), (0.70, 0.95, 0.046))):
        for m, c in enumerate(OIL):
            poly(_blob(x, y, q * (1 - m * 0.125), 40, 80 + k, 0.20 + 0.02 * m), c)
        poly(_blob(x - q * 0.36, y - q * 0.40, q * 0.10, 12, k, 0.1, 0.5, -0.6), "#fff0c8")
    for _ in range(64):                                                      # what falls off machines
        x, y, q, a = r.uniform(), r.uniform(), r.uniform(0.0045, 0.0085), r.uniform(0, 6.3); c = ("#efe0bc", "#e8b040", "#58a8a0", "#d84a2c")[r.integers(4)]
        if r.random() < 0.5:
            hexa = lambda s_: [(x + s_ * math.cos(a + b), y + s_ * math.sin(a + b)) for b in np.arange(6) * math.pi / 3]; poly(hexa(q * 1.35), "#22100f"); poly(hexa(q), c); poly(hexa(q * 0.42), "#22100f")  # noqa: E731
        else:
            u, v = np.array([math.cos(a), math.sin(a)]) * q * 2.2, np.array([-math.sin(a), math.cos(a)]) * q * 0.42; o = np.array([x, y])
            for g, c_ in ((1.6, "#22100f"), (1.0, c)):
                poly([tuple(o - u - v * g), tuple(o + u - v * g), tuple(o + u + v * g), tuple(o - u + v * g)], c_)
    a = np.asarray(im.resize((size, size), Image.LANCZOS), float) / 255; f = tg.n01(size, 3, 3, 21); a = _dots(a, size, 44, 0.42 * tg.smooth(0.52, 0.80, f), "#5a2a26"); return tg.out(np.clip(a * (0.94 + 0.12 * tg.n01(size, 5, 4, 22))[..., None], 0, 1), None, 0.9)


def lane(size=1024, rev=""):
    """The road the machines use: u runs across it (19 m), v ahead (38 m). Bone slabs with ink seams, crawler prints down both sides, worn arrows, hazard teeth along the edges, a patch from another car, oil. Repeats along v."""
    im, poly = _print(size, 2, "#dcc79c"); r = np.random.default_rng(91); X = lambda m: m / 19.0; Y = lambda m: 1 - m / 38.0  # noqa: E731
    box = lambda x0, y0, x1, y1, c: poly([(X(x0), Y(y0)), (X(x1), Y(y0)), (X(x1), Y(y1)), (X(x0), Y(y1))], c)  # noqa: E731
    for x0, y0, x1, y1, c in ((1.2, 0, 9.5, 9.5, "#d2b888"), (9.5, 9.5, 17.8, 19, "#e8d8b2"), (1.2, 19, 9.5, 28.5, "#c9a578"), (9.5, 28.5, 17.8, 38, "#d6bd8e"), (10.6, 20.6, 16.6, 27.2, "#c96a3c"), (2.4, 11.0, 7.2, 17.4, "#7fa79c")):
        box(x0, y0, x1, y1, c)
    for x0, y0, x1, y1 in ((10.6, 20.6, 16.6, 27.2), (2.4, 11.0, 7.2, 17.4)):   # the patches are bolted on
        for u, v in [(x, y) for x in np.linspace(x0 + 0.5, x1 - 0.5, 5) for y in (y0 + 0.45, y1 - 0.45)]:
            poly(_blob(X(u), Y(v), X(0.20), 10, 1, 0.0, 0.5), "#231412")
        for a, b, c, d in ((x0, y0, x1, y0), (x0, y1, x1, y1), (x0, y0, x0, y1), (x1, y0, x1, y1)):
            box(min(a, c) - 0.11, min(b, d) - 0.11, max(a, c) + 0.11, max(b, d) + 0.11, "#231412")
    for y in (0.0, 9.5, 19.0, 28.5):                                          # seams and cracks
        x = np.linspace(1.2, 17.8, 22); q = y + 0.10 * r.standard_normal(22); q[-1] = q[0]; w = 0.10 + 0.07 * r.random(22); poly([(X(a), Y(b + c)) for a, b, c in zip(x, q, w)] + [(X(a), Y(b - c)) for a, b, c in zip(x[::-1], q[::-1], w[::-1])], "#33201a")
    y = np.linspace(0, 38, 50); q = 9.5 + 0.14 * np.sin(y * 2 * math.pi / 38 * 3); poly([(X(a - 0.10), Y(b)) for a, b in zip(q, y)] + [(X(a + 0.10), Y(b)) for a, b in zip(q[::-1], y[::-1])], "#33201a")
    for k in range(9):
        x, y, a = r.uniform(3, 16), r.choice([0.0, 9.5, 19.0, 28.5]), r.choice([-1, 1]) * r.uniform(1.1, 2.0); P = [np.array([x, y])]
        for _ in range(int(r.integers(4, 8))):
            a += r.uniform(-0.6, 0.6); P.append(P[-1] + np.array([math.cos(a), math.sin(a)]) * r.uniform(0.5, 1.1))
        for i in range(len(P) - 1):
            d = P[i + 1] - P[i]; nn = np.array([-d[1], d[0]]) / np.linalg.norm(d); w0, w1 = (0.13 * (1 - j / len(P)) for j in (i, i + 1)); poly([(X(p[0]), Y(p[1])) for p in (P[i] - nn * w0, P[i + 1] - nn * w1, P[i + 1] + nn * w1, P[i] + nn * w0)], "#33201a")
    for x0 in (4.6, 14.4):                                                    # crawlers went by, again and again
        for s in np.arange(0, 38, 38 / 32.0):
            if r.random() < 0.12:
                continue
            for sg in (-1, 1):
                a, b = x0 + sg * 0.22, x0 + sg * 1.55; poly([(X(a), Y(s)), (X(b), Y(s - 0.75)), (X(b), Y(s - 0.75 + 0.50)), (X(a), Y(s + 0.50))], "#4c332a")
    for s0 in (4.0, 23.0):                                                    # arrows in the middle
        z = [(-1.7, 0), (0, 3.6), (1.7, 0), (1.7, 2.9), (0, 6.5), (-1.7, 2.9)]; big = [(-2.05, -0.75), (0, 2.95), (2.05, -0.75), (2.05, 3.05), (0, 7.4), (-2.05, 3.05)]
        poly([(X(9.5 + a), Y(s0 + b)) for a, b in big], "#231412"); poly([(X(9.5 + a), Y(s0 + b)) for a, b in z], "#f2ae1c")
        for _ in range(16):
            u = r.uniform(-1.6, 1.6); v = r.uniform(0.5, 3.4) + (1.7 - abs(u)) * 2.0; poly(_blob(X(9.5 + u), Y(s0 + v), X(r.uniform(0.07, 0.22)), 9, int(r.integers(99)), 0.3, 0.6), "#dcc79c")
    for x, y, q, m0 in ((12.6, 13.6, 1.15, 7), (6.2, 32.6, 1.5, 9), (15.4, 2.6, 0.7, 4)):   # oil
        for m, c in enumerate(OIL):
            poly(_blob(X(x), Y(y), X(q * (1 - m * 0.125)), 32, m0, 0.20 + 0.02 * m, 0.5), c)
    for sg, a, b in ((1, 0.0, 1.2), (-1, 19.0, 17.8)):                        # teeth
        box(min(a, b), 0, max(a, b), 38, "#231412")
        for s in np.arange(0, 38, 1.9):
            poly([(X(a), Y(s)), (X(b - sg * 0.12), Y(s + 0.95)), (X(a), Y(s + 1.55))], "#f2ae1c" if sg > 0 else "#e4542a")
        box(min(b, b + sg * 0.14), 0, max(b, b + sg * 0.14), 38, "#231412")
    a = np.asarray(im.resize((size, size), Image.LANCZOS), float) / 255; f = tg.n01(size, 4, 3, 92); u = (np.arange(size) + 0.5) / size; edge = np.clip(np.abs(u - 0.5) * 2.4 - 0.55, 0, 1)[None]; a = _dots(a, size, 60, 0.36 * tg.smooth(0.42, 0.85, f * 0.75 + 0.45 * edge), "#8a5a3c"); return tg.out(np.clip(a * (0.95 + 0.10 * tg.n01(size, 6, 4, 93))[..., None], 0, 1), None, 0.9)


def heap(size=1024, rev=""):
    """A slope of scrap: hundreds of overlapping panels, wheels, pipes, springs, each with an ink edge and a lit side."""
    k = 2; n = size * k; im = Image.new("RGB", (n, n), (30, 26, 24)); d = ImageDraw.Draw(im); rng = np.random.default_rng(33); cols = [tuple(int(255 * v) for v in tg.rgb(c)[:3]) for c in ("#a8502c", "#7a4a30", "#c89a48", "#cbbfa4", "#4a7a78", "#6f7f80", "#5a3a2c", "#8a8378", "#3a3836", "#b06a3a")]; ink = (13, 16, 19)

    def at(fn, x, y):
        for sx in (-n, 0, n):
            for sy in (-n, 0, n):
                if -260 < x + sx < n + 260 and -260 < y + sy < n + 260:
                    fn(x + sx, y + sy)
    for i in range(1500):
        x, y = rng.uniform(0, n), rng.uniform(0, n); s = (1.55 - i / 1500) * rng.uniform(0.6, 1.3); q = rng.uniform(0, 6.3); c = cols[rng.integers(len(cols))]; sh = rng.uniform(0.55, 1.1); c = tuple(int(min(255, v * sh)) for v in c); kind = rng.random()
        if kind < 0.60:
            a, b = rng.uniform(50, 130) * s, rng.uniform(24, 70) * s; P = np.array([(-a, -b), (a * rng.uniform(.6, 1), -b), (a, b * rng.uniform(.3, 1)), (-a * rng.uniform(.5, 1), b)]); R = np.array([[math.cos(q), -math.sin(q)], [math.sin(q), math.cos(q)]]); P = P @ R.T

            def f(u, v, P=P, c=c):
                z = [(u + r[0], v + r[1]) for r in P]; d.polygon([(r[0] + 10, r[1] + 14) for r in z], fill=ink); d.polygon(z, fill=c); d.line(z + z[:1], fill=ink, width=5); d.line([tuple(np.array(z[0]) * .93 + np.array(z[2]) * .07), tuple(np.array(z[1]) * .93 + np.array(z[3]) * .07)], fill=tuple(int(min(255, r * 1.35 + 18)) for r in c), width=6)
            at(f, x, y)
        elif kind < 0.76:
            r = rng.uniform(34, 62) * s; e = rng.uniform(0.55, 1.0)

            def f(u, v, r=r, e=e):
                d.ellipse([u - r + 7, v - r * e + 10, u + r + 7, v + r * e + 10], fill=ink); d.ellipse([u - r, v - r * e, u + r, v + r * e], fill=(44, 40, 38), outline=ink, width=4); w = r * 0.55; d.ellipse([u - w, v - w * e, u + w, v + w * e], fill=(176, 166, 146), outline=ink, width=4); w = r * 0.2; d.ellipse([u - w, v - w * e, u + w, v + w * e], fill=ink)
            at(f, x, y)
        else:
            a = rng.uniform(80, 200) * s; w = int(rng.uniform(8, 20) * s); u1, v1 = a * math.cos(q), a * math.sin(q)

            def f(u, v, u1=u1, v1=v1, w=w, c=c):
                d.line([(u - u1, v - v1), (u + u1, v + v1)], fill=ink, width=w + 9); d.line([(u - u1, v - v1), (u + u1, v + v1)], fill=c, width=w); d.line([(u - u1, v - v1 - w * .25), (u + u1, v + v1 - w * .25)], fill=tuple(int(min(255, r * 1.3 + 14)) for r in c), width=max(2, w // 4))
            at(f, x, y)
    a = np.asarray(im.resize((size, size), Image.LANCZOS), float) / 255; a = a * (0.80 + 0.4 * tg.n01(size, 4, 4, 34))[..., None]; return tg.out(np.clip(a, 0, 1), None, 0.9)


def tires(size=1024, rev=""):
    """A hill of tires as a print, 22 m a tile: fat black rings with a lit side cut in, bone and colored walls, violet dusk in the holes."""
    im, poly = _print(size, 2, "#0d0a14"); r = np.random.default_rng(35); wall = ("#4a4252", "#4a4252", "#3c3646", "#5a4e58", "#4a4252", "#e8d8b0", "#d8492a", "#e8a42a", "#2f9a90", "#3c3646")

    def el(x, y, q, e, a, c, k0=0.0, k1=1.0, n=30):
        b = np.linspace(k0, k1, n) * 2 * math.pi; u, v = q * np.cos(b), q * e * np.sin(b); return [(x + p * math.cos(a) - w * math.sin(a), y + p * math.sin(a) + w * math.cos(a)) for p, w in zip(u, v)]
    P = [(r.uniform(), r.uniform()) for _ in range(430)]
    for x, y in P:
        q, e, a = r.uniform(0.050, 0.070), r.uniform(0.62, 0.98), r.uniform(0, 3.1); w = wall[r.integers(len(wall))]; poly(el(x + 0.004, y + 0.007, q * 1.10, e, a, 0), "#0d0a14"); poly(el(x, y, q, e, a, 0), "#2a2532")
        for i in range(18):                                                  # the lugs
            b = i / 18; z = el(x, y, q, e, a, 0, b, b + 0.022, 3); z2 = el(x, y, q * 0.90, e, a, 0, b, b + 0.022, 3); poly(z + z2[::-1], "#0d0a14")
        poly(el(x, y, q * 0.86, e, a, 0), w); lit = el(x, y, q * 0.98, e, a, 0, 0.55 - a / 6.283, 0.86 - a / 6.283, 14) + el(x, y, q * 0.90, e, a, 0, 0.55 - a / 6.283, 0.86 - a / 6.283, 14)[::-1]; poly(lit, "#c8a68c"); poly(el(x, y, q * 0.60, e, a, 0), "#0d0a14"); poly(el(x + 0.003, y + 0.006, q * 0.50, e, a, 0), "#2c2146")
    a = np.asarray(im.resize((size, size), Image.LANCZOS), float) / 255; return tg.out(np.clip(a * 1.12, 0, 1), None, 0.9)


def sheet_iron(size=512, rev=""):
    """Corrugated sheet, eight waves a tile, pale paint gone to rust along the edges and the nails. Waves run across u."""
    Y, X = np.mgrid[0:size, 0:size] / size; w = 0.5 + 0.5 * np.cos(X * 8 * 2 * math.pi); a = np.repeat((0.60 + 0.30 * w)[..., None], 3, 2) * np.array([1.0, 0.97, 0.90]); st = tg.smooth(0.52, 0.78, tg.n01(size, 22, 2, 51)[:1].repeat(size, 0) * 0.55 + tg.n01(size, 4, 5, 52) * 0.45); a = a * (1 - 0.72 * st[..., None]) + 0.72 * st[..., None] * tg.rgb("#8a4a26")[:3] * (0.6 + 0.6 * w[..., None])
    seam = 1 - tg.smooth(0.0, 0.018, np.minimum((Y * 2) % 1, 1 - (Y * 2) % 1)); a = a * (1 - 0.7 * seam[..., None]); return tg.out(np.clip(a, 0, 1), None, 0.8)


def flat_paint(size=256, rev=""):
    n = tg.n01(size, 5, 5, 2); g = tg.n01(size, 40, 2, 3); return tg.out(np.ones((size, size, 3)) * (0.82 + 0.18 * n + 0.08 * (g - 0.5))[..., None], None, 0.9)


def slag(size=512, rev=""):
    """Molten metal under a broken crust: plates of black skin drift on yellow, orange along their edges."""
    f = nz.tile_fbm(size, 5, 4, seed=61, warp=0.7); r = 1 - np.abs(f) * 5.2; g = nz.tile_fbm(size, 11, 3, seed=62, warp=0.5); r2 = 1 - np.abs(g) * 6.0; h = np.clip(np.maximum(r, 0.72 * r2), 0, 1); a = tg.ramp(h, [(0.0, "#5a1608"), (0.25, "#a82a0a"), (0.50, "#ff5a10"), (0.75, "#ffa81e"), (1.0, "#fff2a0")]); return tg.out(np.clip(a, 0, 1), None, 0.6)


def holes(size=1024, rev=""):
    """Four strips, bottom to top, each a quarter of the tile (tile 16 m, so a strip is 4 m high): crane lattice, chain-link, railing and grate, halftone smoke."""
    k = size * 2; im = Image.new("L", (k, k), 0); d = ImageDraw.Draw(im); q = k // 4; y0 = 3 * q
    for y in (y0, k - 34):
        d.rectangle([0, y, k, y + 33], fill=255)
    for i in range(4):
        x = i * q; d.line([(x, k - 17), (x + q // 2, y0 + 17), (x + q, k - 17)], fill=255, width=26); d.rectangle([x + q // 2 - 9, y0, x + q // 2 + 9, k], fill=255)
    y1 = 2 * q
    for i in range(-20, 44):
        x = i * k // 40; d.line([(x, y1), (x + q, y1 + q)], fill=255, width=9); d.line([(x + q, y1), (x, y1 + q)], fill=255, width=9)
    for i in range(4):
        d.rectangle([i * q + 4, y1, i * q + 28, y1 + q], fill=255)
    d.rectangle([0, y1, k, y1 + 20], fill=255); d.rectangle([0, y1 + q - 21, k, y1 + q - 1], fill=255); y2 = q
    for i in range(8):
        d.rectangle([i * q // 2 + 20, y2 + 8, i * q // 2 + 40, y2 + q], fill=255)
    for y in (y2 + 8, y2 + q // 3, y2 + 2 * q // 3):
        d.rectangle([0, y, k, y + 20], fill=255)
    pitch = k / 64.0
    for j in range(16):
        for i in range(64):
            v = (j + 0.5) / 16; r = pitch * 0.62 * math.sin(math.pi * v) ** 0.8 * (0.75 + 0.35 * math.sin(i * 2 * math.pi / 64 * 3) * math.sin(v * 5)); x, y = (i + 0.5 * (j % 2)) * pitch, (j + 0.5) * pitch
            if r > 2:
                d.ellipse([x - r, y - r, x + r, y + r], fill=255); d.ellipse([x - r + k, y - r, x + r + k, y + r], fill=255); d.ellipse([x - r - k, y - r, x + r - k, y + r], fill=255)
    a = np.asarray(im.resize((size, size), Image.LANCZOS), float) / 255; c = np.ones((size, size, 3)) * (0.75 + 0.25 * tg.n01(size, 12, 3, 5))[..., None]; return tg.out(c, None, 0.9, alpha=a)


STRIP = dict(lattice=0, link=1, rail=2, smoke=3)


# ------------------------------------------------------------------------------------------------ the sky
def sky(path, sun_az=285.0, sun_el=11.0, W=2048, H=1024, ss=2):
    """Burnt orange, printed: a great yellow sun cut into bands, ink dots that thicken toward the top, torn clouds lit from below, smoke columns,
    two rows of car stacks and cranes along the horizon. Column 0 looks north (+z), a quarter further is east."""
    w, h = W * ss, H * ss; az = (np.arange(w) + 0.5) / w * 360.0; el = 90 - (np.arange(h) + 0.5) / h * 180.0; A, E = np.meshgrid(az, el); dA = (A - sun_az + 180) % 360 - 180; rng = np.random.default_rng(71)
    near = np.exp(-(dA / 62.0) ** 2); e = np.clip(E, 0, 90); base = tg.ramp(np.clip(e / 90.0, 0, 1) ** 0.70, [(0.0, "#f2832a"), (0.12, "#ee6a1e"), (0.28, "#d24a1c"), (0.45, "#8e3322"), (0.62, "#463030"), (0.80, "#1c3036"), (1.0, "#10242c")]); hot = tg.ramp(np.clip(e / 90.0, 0, 1) ** 0.70, [(0.0, "#ffb63a"), (0.14, "#ff9a26"), (0.30, "#f8701c"), (0.48, "#b8421e"), (0.66, "#5a3430"), (0.82, "#203438"), (1.0, "#10242c")]); a = base * (1 - near[..., None]) + hot * near[..., None]
    n = 1024; F = nz.tile_fbm(n, 6, 6, seed=72, warp=0.6); u = (A / 360 * n * 1).astype(int) % n; v = (np.clip(e, 0, 90) / 90 * n * 2.6).astype(int) % n; c = F[v, u]; G = nz.tile_fbm(n, 14, 4, seed=73)[v, u]; band = np.exp(-((E - 21) / 9.0) ** 2) * 0.55 + np.exp(-((E - 40) / 12.0) ** 2) * 0.35; k = c + 0.35 * G + band * 0.42 - 0.30; cl = tg.smooth(0.0, 0.02, k) * (E > 6); low = np.roll(k, -int(h / 180 * 1.3), 0); under = cl * tg.smooth(0.02, -0.02, low)
    dark = tg.ramp(np.clip(e / 60.0, 0, 1), [(0.0, "#a8401c"), (0.4, "#74301f"), (1.0, "#2a2a2e")]); a = a * (1 - 0.80 * cl[..., None]) + dark * 0.80 * cl[..., None]; lit = tg.rgb("#ffb040")[:3] * near[..., None] + tg.rgb("#f07a30")[:3] * (1 - near[..., None]); a = a * (1 - 0.85 * under[..., None]) + lit * 0.85 * under[..., None]
    rad = np.hypot(dA * np.cos(np.radians(sun_el)), E - sun_el); a = a + (np.array([1.0, 0.72, 0.22]) * (np.exp(-(rad / 17.0) ** 2) * 0.34)[..., None]); R = 9.2; rays = (np.degrees(np.arctan2(E - sun_el, dA)) / 360 * 28) % 1 < 0.5; a = a + (np.array([1.0, 0.62, 0.12]) * (0.10 * rays * tg.smooth(46, 11, rad) * (E > 0))[..., None])
    disc = rad < R; cut = np.zeros_like(disc)
    for q, th in ((3.6, 0.42), (5.4, 0.66), (7.2, 0.92)):
        cut |= np.abs((sun_el - E) - q) < th
    a[disc & ~cut] = tg.rgb("#ffe32a")[:3]; a[disc & ~cut & (E < sun_el)] = tg.rgb("#ffd21f")[:3]; a[disc & cut] = tg.rgb("#ff8a20")[:3]
    pt = 0.92; j = np.floor(E / pt * 1.1547); x = A / pt + 0.5 * (j % 2); cx = (np.floor(x) + 0.5 - x) * pt; cy = ((j + 0.5) / 1.1547 * pt - E); r = np.hypot(cx, cy); size = pt * (0.60 * tg.smooth(15, 72, E) ** 0.75) * (1 - 0.6 * near * tg.smooth(50, 16, E)); dot = (r < size * tg.smooth(80, 56, E)) & (E > 15) & (E < 80); a[dot] = a[dot] * 0.52 + tg.rgb("#0e2026")[:3] * 0.36
    im = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)); d = ImageDraw.Draw(im); px = w / 360.0; X = lambda q: q * px; Y = lambda q: h / 2 - q * px  # noqa: E731

    def shape(p, col):
        for sh in (-w, 0, w):
            d.polygon([(X(x_) + sh, Y(y_)) for x_, y_ in p], fill=_c(col)[:3])
    q_ = Image.new("L", (w, h), 0); sh_ = Image.new("L", (w, h), 0); dq, ds = ImageDraw.Draw(q_), ImageDraw.Draw(sh_)
    for az0, top, lean in ((322, 46, 26), (236, 36, 22), (24, 42, 24), (96, 34, 20), (158, 48, 27), (196, 28, 16)):       # smoke: billows that widen, lean with the wind and dissolve into dots
        sd = -1 if ((az0 - sun_az + 180) % 360 - 180) > 0 else 1
        for q in np.linspace(0, 1, 90):
            r_ = 0.35 + 7.0 * q ** 1.25; cx_, cy_ = az0 + lean * q ** 1.4 + 0.5 * math.sin(q * 15), top * q
            for m_ in range(5):
                o, z = rng.uniform(-0.62, 0.62, 2) * r_, r_ * rng.uniform(0.36, 0.60)
                for sx in (-w, 0, w):
                    x_, y_ = X(cx_ + o[0]) + sx, Y(cy_ + o[1] * 0.8); dq.ellipse([x_ - z * px, y_ - z * px, x_ + z * px, y_ + z * px], fill=int(255 - 200 * q)); z2 = z * 0.70; x2 = x_ + sd * z * 0.24 * px; ds.ellipse([x2 - z2 * px, y_ - z2 * px - z * 0.2 * px, x2 + z2 * px, y_ + z2 * px - z * 0.2 * px], fill=0 if o[0] * sd < -0.05 * r_ else 255)
    q_ = np.asarray(q_, float) / 255; lit_ = np.asarray(sh_, float)[..., None] / 255 * (q_ > 0)[..., None]; dens = tg.smooth(0.22, 0.62, q_); keep = (q_ > 0) & (r < pt * 0.72 * dens + (dens > 0.93) * 9); a = np.asarray(im, float) / 255; body = tg.rgb("#5c2c22")[:3] * q_[..., None] + a * 0.55 * (1 - q_[..., None]); sun_ = tg.rgb("#e2702a")[:3]; body = body * (1 - 0.62 * lit_) + sun_ * 0.62 * lit_; a[keep] = body[keep]; im = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)); d = ImageDraw.Draw(im)

    def stack(x0, wd, ht, col, seed):
        q = np.random.default_rng(seed); y = 0.0
        while y < ht:
            o = q.uniform(-0.10, 0.10) * wd; c_ = 0.42 * wd * 0.62; cab = q.uniform(-0.12, 0.05) * wd; b = [(-0.5, 0.0), (0.5, 0.0), (0.5, 0.36), (0.24, 0.52), (0.10, 0.95), (-0.24, 0.95), (-0.36, 0.55), (-0.5, 0.50)]; shape([(x0 + o + (p_ * wd if abs(p_) > .4 else p_ * wd + cab), y + z_ * c_) for p_, z_ in b], col)
            for g in (-0.30, 0.30):
                shape([(x0 + o + g * wd + 0.095 * wd * math.cos(b_), y + 0.0 + 0.10 * wd * math.sin(b_)) for b_ in np.linspace(0, 6.28, 9)], col)
            y += c_ * 0.93

    def crane(x0, ht, jib, sg, col):
        shape([(x0 - 0.16, 0), (x0 + 0.16, 0), (x0 + 0.10, ht), (x0 - 0.10, ht)], col); shape([(x0 - sg * jib * 0.30, ht - 0.12), (x0 + sg * jib, ht - 0.05), (x0 + sg * jib, ht + 0.12), (x0 - sg * jib * 0.30, ht + 0.16)], col); shape([(x0 - 0.05, ht), (x0 + 0.05, ht), (x0, ht + 1.6)], col); shape([(x0, ht + 1.6), (x0 + sg * jib * 0.85, ht + 0.1), (x0 + sg * jib * 0.85, ht + 0.02), (x0, ht + 1.45)], col); shape([(x0 + sg * jib * 0.72, ht), (x0 + sg * jib * 0.74, ht), (x0 + sg * jib * 0.74, ht - 2.2), (x0 + sg * jib * 0.72, ht - 2.2)], col); shape([(x0 + sg * jib * 0.73 + 0.4 * math.cos(b), ht - 2.4 + 0.16 * math.sin(b)) for b in np.linspace(0, 6.28, 9)], col); shape([(x0 - sg * jib * 0.30, ht + 0.1), (x0 - sg * jib * 0.18, ht + 0.1), (x0 - sg * jib * 0.18, ht - 0.6), (x0 - sg * jib * 0.30, ht - 0.6)], col)
    for col, lo, hi, cnt, wd in (("#c2561f", 1.2, 4.8, 96, 1.25), ("#7c3820", 0.6, 3.4, 120, 1.7)):
        for i in range(cnt):
            x0 = rng.uniform(0, 360); ht = rng.uniform(lo, hi) * (0.55 + 0.6 * abs(math.sin(math.radians(x0 * 3 + 40)))); stack(x0, wd * rng.uniform(0.8, 1.15), ht, col, 1000 + i)
        for i in range(8):
            crane(rng.uniform(0, 360), rng.uniform(5.0, 8.5) if lo > 1 else rng.uniform(4.0, 6.5), rng.uniform(3.5, 6), 1 if i % 2 else -1, col)
        shape([(0, -2), (360, -2), (360, 0.35)] + [(x_, 0.35 + 0.35 * math.sin(x_ * 0.31) + 0.25 * math.sin(x_ * 0.93)) for x_ in np.arange(360, -1, -2)], col)
    d.rectangle([0, h // 2 + 6 * ss, w, h], fill=_c("#6a3420")[:3]); im = im.resize((W, H), Image.LANCZOS); os.makedirs(os.path.dirname(path), exist_ok=True); im.save(path)


if __name__ == "__main__":
    out = sys.argv[1]; os.makedirs(out, exist_ok=True); save = lambda a, n: Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).save(os.path.join(out, n))  # noqa: E731
    import multiprocessing
    stuff = lambda: save(np.concatenate([np.concatenate([f(512)["albedo"] for f in (yard, heap, tires)], 1), np.concatenate([sheet_iron(512)["albedo"], slag(512)["albedo"], np.repeat(holes(512)["alpha"][..., None], 3, 2)], 1)]), "stuff.png")  # noqa: E731
    jobs = dict(skins=lambda: save(skins()["albedo"], "skins.png"), stuff=stuff, sky=lambda: sky(os.path.join(out, "sky.png"))); only = sys.argv[2:] or list(jobs); ps = [multiprocessing.get_context("fork").Process(target=jobs[k]) for k in only]; [p.start() for p in ps]; [p.join() for p in ps]
