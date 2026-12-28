"""Printed pictures for SOUNDHOLE, cut out and stuck on the giant instruments: the drum that bites, the guitar's face, the choir in the
organ, the night under the piano lid, eyes in the speakers. Same two printing plates as TAPE DECK, plus a pair of scissors.
No words, no letters, no numbers, no logos.
    /home/you/miniconda3/envs/warp_art/bin/python soundhole_art.py <folder> [name ...]     look at single pictures
    /home/you/miniconda3/envs/warp_art/bin/python soundhole_art.py --install               the sheet and its table for the game"""
import math
import os
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import tape_deck_art as td
from tape_deck_art import CREAM, INK, MINT, ORANGE, PINK, RED, TEAL, VIOLET, YELLOW, COBALT, Sheet, bat, bolt, curve, ell, eye, ghost, star, teeth, turned

two = 2 * math.pi
HERE = os.path.dirname(os.path.abspath(__file__))
SKY = os.path.join(HERE, "../../Assets/Ashfall/Integration/Playable/Speed/Skyjack")
SIZE, PAD = 4096, 8


class Cut(Sheet):
    """A sheet that remembers which part of the paper is printed; the rest is cut away. border: ink left around the cut, in picture widths."""

    def __init__(self, w, h, border=0.012, ss=2):
        super().__init__(w, h, INK, ss); self.m = Image.new("L", self.c.size, 0); self.dm = ImageDraw.Draw(self.m); self.border = border; self.gone = []

    def fill(self, p, color, line=0.0, vary=0.35):
        self.dm.polygon(self._q(p), fill=255); super().fill(p, color, line, vary)

    def stroke(self, p, w, color=INK, vary=0.35, ends=False):
        super().stroke(p, w, color, vary, ends); q = np.asarray(p, float)
        if len(q) > 1:
            self.dm.line(self._q(q), fill=255, width=max(1, int(w * self.k * (0.55 if ends else 0.9))), joint="curve")

    def hole(self, p):
        self.gone.append(p)

    def cut(self, seed=0, wear=0.42):
        rgb = self.done(seed, wear=wear); m = self.m; r = int(self.border * self.k)
        if r > 0:                                                            # grown with round corners: blur, then keep all that got a trace of it
            m = Image.fromarray(np.maximum(np.asarray(m), np.asarray(m.filter(ImageFilter.GaussianBlur(r / 1.28)).point(lambda v: 255 if v > 24 else 0))))
        d = ImageDraw.Draw(m)
        for p in self.gone:
            d.polygon(self._q(p), fill=0)
        a = np.asarray(m, np.float32).reshape(self.h, self.ss, self.w, self.ss).mean((1, 3)) / 255.0
        return np.dstack([rgb, a])


def polar(a, r, x=0.5, y=0.5):
    """a in degrees, 0 = up, clockwise."""
    a = np.radians(np.asarray(a, float)); return np.stack([x + np.sin(a) * r, y - np.cos(a) * r], -1)


def ring_of_teeth(s, r_out, r_in, n, rng, color=CREAM, w=0.006, a0=0.0, a1=360.0, deep=1.0):
    step = (a1 - a0) / n
    for k in range(n):
        a = a0 + step * k; r = r_out + (r_in - r_out) * deep * rng.uniform(0.62, 1.0); m = a + step * (0.5 + rng.uniform(-0.12, 0.12)); p = np.concatenate([polar(np.linspace(a + step * 0.03, a + step * 0.97, 5), r_out), polar([m + step * 0.07, m - step * 0.07], r)]); s.fill(p, color, w)
        q = polar([a + step * 0.62, a + step * 0.90, m + step * 0.05], [r_out, r_out, r]); s.fill(q, "#c9ab7a")


def flame(s, x, y, w, h, lean, colors=(RED, ORANGE, YELLOW), line=0.012):
    for k, c in enumerate(colors):
        q = 1 - 0.30 * k; hh = h * (1 - 0.27 * k); s.fill(curve([(x - w * 0.5 * q, y), (x - w * 0.55 * q, y - hh * 0.38), (x - w * 0.10 * q + lean * 0.35, y - hh * 0.62), (x + lean, y - hh), (x + w * 0.18 * q + lean * 0.4, y - hh * 0.60), (x + w * 0.52 * q, y - hh * 0.42), (x + w * 0.46 * q, y)], 9), c, line if k == 0 else line * 0.5)


# ================================================================================================ the guitar and the drum
def drum(s):
    """The front head of the kick drum: a yellow beast with its mouth open. The hole is the way through."""
    rng = np.random.default_rng(4); s.fill(ell(0.5, 0.5, 0.497, n=120), YELLOW); s.dots(ell(0.5, 0.5, 0.49), ORANGE, lambda X, Y: (np.hypot(X - 0.44, Y - 0.40) - 0.33) * 3.4, 0.015)
    for a in (-168, -150, -132, 132, 150, 168):                               # whiskers of ink under the lip
        s.stroke([polar(a, 0.415), polar(a + (3 if a < 0 else -3), 0.485)], 0.012, INK, 0.2, True)
    gum = curve([polar(a, 0.385 + 0.016 * math.sin(math.radians(a * 7))) for a in range(0, 360, 12)], 6); s.fill(gum, "#c4126a", 0.014); s.fill(ell(0.5, 0.5, 0.352, n=90), "#4a0a2c", 0.012)
    s.fill(np.concatenate([polar(np.linspace(150, 210, 14), 0.352), polar(np.linspace(205, 155, 12), 0.290)]), PINK, 0.010)
    ring_of_teeth(s, 0.364, 0.300, 17, rng, a0=-142, a1=142); ring_of_teeth(s, 0.364, 0.305, 4, rng, a0=152, a1=208, deep=0.8)
    for q in (-1, 1):
        x, y = polar(46 * q, 0.415); eye(s, x, y, 0.074, PINK if q < 0 else TEAL, (-0.5 * q, 0.55), veins=9); b = polar([q * 19, q * 30, q * 44, q * 60], [0.405, 0.452, 0.486, 0.478]); s.stroke(curve(b, 8, False), 0.036, INK, 0.2, True)
        s.fill(curve(polar([q * 6, q * 12, q * 15, q * 9], [0.425, 0.447, 0.418, 0.405]), 6), INK)
        for a, r in ((78, 0.44), (86, 0.462), (95, 0.436), (104, 0.458)):
            s.fill(ell(*polar(q * a, r), 0.009), ORANGE, 0.005)
    z = polar([-24, -14, -4, 6, 16, 26], [0.462, 0.470, 0.460, 0.470, 0.462, 0.468]) * [1, 1]; z = polar([171, 176, 181, 186, 191], [0.448, 0.462, 0.446, 0.462, 0.448]); s.stroke(z, 0.010, INK, 0)
    s.stroke(ell(0.5, 0.5, 0.488, n=140), 0.018, INK, 0); s.hole(ell(0.5, 0.5, 0.300, n=100))


def soundmouth(s):
    """Lips and fangs around the guitar's hole."""
    rng = np.random.default_rng(8); lip = []
    for a in range(0, 360, 10):
        up = abs((a + 180) % 360 - 180); r = 0.452 + 0.030 * math.cos(math.radians(2 * a)) * -1; r += 0.030 * math.exp(-((up - 26) / 13.0) ** 2) - 0.042 * math.exp(-(up / 9.0) ** 2); lip.append(polar(a, r))
    lip = curve(lip, 6); s.fill(lip, RED, 0.018); s.dots(lip, "#8f1226", lambda X, Y: (np.hypot(X - 0.44, Y - 0.38) - 0.36) * 3.8, 0.016)
    for a0, a1, r in ((-62, -34, 0.430), (36, 50, 0.440), (150, 168, 0.436)):
        s.stroke(polar(np.linspace(a0, a1, 14), r), 0.020, "#ffb0a0", 0, True)
    s.fill(ell(0.5, 0.5, 0.385, n=90), "#4a0a2c", 0.014); ring_of_teeth(s, 0.388, 0.300, 22, rng, a0=-150, a1=150, w=0.007); ring_of_teeth(s, 0.388, 0.312, 4, rng, a0=158, a1=202, w=0.007, deep=0.8)
    for x, y0, ln in ((0.285, 0.875, 0.055), (0.74, 0.865, 0.075), (0.64, 0.925, 0.045)):
        s.fill(curve([(x - 0.012, y0), (x + 0.012, y0), (x + 0.016, y0 + ln), (x, y0 + ln + 0.018), (x - 0.016, y0 + ln)], 6), RED, 0.008)
    s.hole(ell(0.5, 0.5, 0.296, n=100))


def big_eye(iris, look, lid, tilt, lashes):
    def draw(s):
        for a in lashes:
            p = polar(a, 0.40); e = polar(a * 1.12, 0.485); n = np.array([math.cos(math.radians(a)), math.sin(math.radians(a))]) * 0.020; s.fill(np.array([p - n, e, p + n]), INK)
        s.fill(ell(0.5, 0.5, 0.405), INK); eye(s, 0.5, 0.5, 0.375, iris, look, veins=14, line=0.030); a = np.linspace(math.pi, two, 40); yy = 0.5 - 0.375 + 0.75 * lid; low = [(0.5 + 0.40, yy + tilt), (0.5 - 0.40, yy - tilt)]; top = np.stack([0.5 + np.cos(a) * 0.40, 0.5 + np.sin(a) * 0.40], 1); p = np.concatenate([top, low]); s.fill(p, VIOLET, 0.020); s.dots(p, "#40189a", lambda X, Y: (0.36 - Y) * 3.4, 0.022)
        s.stroke([(0.10, yy - tilt), (0.90, yy + tilt)], 0.034, INK, 0.1)
    return draw


def floor(s):
    """A tattoo on the guitar's back, read as you dive in: a winged heart, a dagger, a snake that means it."""
    H = s.H; x0 = 0.5
    s.fill(np.array([(x0 - 0.035, 0.10), (x0 + 0.035, 0.10), (x0 + 0.050, 1.12), (x0, 1.34), (x0 - 0.050, 1.12)]), "#dfe7ee", 0.014); s.fill(np.array([(x0 + 0.004, 0.10), (x0 + 0.035, 0.10), (x0 + 0.050, 1.12), (x0 + 0.004, 1.33)]), "#8fa2b8"); s.stroke([(x0, 0.30), (x0, 1.26)], 0.008, INK, 0)
    s.fill(curve([(x0 - 0.20, 0.235), (x0, 0.20), (x0 + 0.20, 0.235), (x0 + 0.215, 0.275), (x0, 0.262), (x0 - 0.215, 0.275)], 8), YELLOW, 0.012); s.fill(ell(x0, 0.085, 0.052), PINK, 0.012); s.fill(ell(x0 - 0.016, 0.070, 0.014), "#ffd0e4")
    for k in range(4):
        s.fill([(x0 - 0.036, 0.135 + 0.022 * k), (x0 + 0.036, 0.128 + 0.022 * k), (x0 + 0.036, 0.142 + 0.022 * k), (x0 - 0.036, 0.149 + 0.022 * k)], INK)
    for q in (-1, 1):                                                        # wings: three rows of feathers
        for row, (n, r0, r1, col) in enumerate(((7, 0.18, 0.485, CREAM), (6, 0.16, 0.36, "#ffd98a"), (5, 0.12, 0.25, ORANGE))):
            for k in range(n):
                a = math.radians(-58 + 92 * k / (n - 1)); d = np.array([q * math.cos(a), math.sin(a)]); m = np.array([-d[1], d[0]]); c = np.array([x0 + q * 0.06, 0.62]); w = 0.040 - 0.004 * row; ln = r1 * (1 - 0.10 * abs(k - n * 0.35) / n * 2)
                s.fill(curve([c + d * r0 - m * w, c + d * ln * 0.86 - m * w * 1.05, c + d * ln, c + d * ln * 0.88 + m * w * 1.05, c + d * r0 + m * w], 8), col, 0.009); s.stroke([c + d * r0, c + d * ln * 0.84], 0.005, INK, 0.2, True)
    a = np.linspace(0, two, 110, endpoint=False); k_ = 0.0142; heart = np.stack([x0 + k_ * 16 * np.sin(a) ** 3, 0.64 - k_ * (13 * np.cos(a) - 5 * np.cos(2 * a) - 2 * np.cos(3 * a) - np.cos(4 * a))], 1); s.fill(heart, PINK, 0.018); s.dots(heart, "#a80e58", lambda X, Y: (X - 0.44) * 3 + (Y - 0.60) * 2.4, 0.014); s.stroke(curve([(0.315, 0.60), (0.325, 0.535), (0.375, 0.50)], 8, False), 0.018, "#ffd0e4", 0, True)
    eye(s, x0, 0.63, 0.085, YELLOW, (0, -0.5), slit=True, veins=8)
    for q in (-1, 1):
        for k in range(4):
            u = 0.735 + 0.030 * k; s.stroke([(x0 - 0.075 + 0.016 * k, u), (x0 + 0.075 - 0.016 * k, u + 0.012)], 0.007, CREAM, 0) if q > 0 else None
    t = np.linspace(0, 1, 260); P = np.stack([x0 + (0.13 + 0.05 * t) * np.cos(2.35 * two * t + 0.5) * (1 - 0.15 * t), 0.86 + 0.40 * t], 1); W = 0.030 + 0.030 * np.sin(np.clip(t * 1.15, 0, 1) * math.pi) ** 0.8
    behind = np.sin(2.35 * two * t + 0.5) < 0                                # the coil passes behind the blade, then in front of it
    for want in (True, False):
        if not want:
            s.fill(np.array([(x0 - 0.047, 0.84), (x0 + 0.047, 0.84), (x0 + 0.050, 1.12), (x0, 1.34), (x0 - 0.050, 1.12)]), "#dfe7ee", 0.010); s.fill(np.array([(x0 + 0.004, 0.84), (x0 + 0.047, 0.84), (x0 + 0.050, 1.12), (x0 + 0.004, 1.33)]), "#8fa2b8"); s.stroke([(x0, 0.84), (x0, 1.26)], 0.008, INK, 0)
        for color, ex in ((INK, 0.022), (TEAL, 0.0)):
            for k in range(len(P) - 1):
                if behind[k] == want:
                    s.stroke(P[k:k + 2], W[k] + ex, color, 0)
        for k in range(8, len(P) - 14, 9):
            if behind[k] == want:
                n = P[k + 1] - P[k]; n = np.array([-n[1], n[0]]) / np.linalg.norm(n); s.fill(np.array([P[k] - n * W[k] * 0.5, P[k + 4] - n * W[k] * 0.5, P[k + 2] + n * W[k] * 0.12]), INK); s.fill(ell(*(P[k + 6] + n * W[k] * 0.20), 0.006), YELLOW)
    e = P[-1]; d = (P[-1] - P[-8]) / np.linalg.norm(P[-1] - P[-8]); n = np.array([-d[1], d[0]]); h = curve(turned(np.array([(-0.04, -0.040), (0.03, -0.066), (0.10, -0.044), (0.135, 0), (0.10, 0.044), (0.03, 0.066), (-0.04, 0.040)]), e[0], e[1], math.degrees(math.atan2(d[1], d[0]))), 8); s.fill(h, TEAL, 0.014)
    for q in (-1, 1):
        eye(s, *(e + d * 0.045 + n * q * 0.034), 0.024, RED, (0.3 * d[0], 0.3 * d[1]), slit=True)
    t0 = e + d * 0.13; s.stroke([t0, t0 + d * 0.05], 0.010, PINK, 0); s.stroke([t0 + d * 0.045, t0 + d * 0.085 + n * 0.025], 0.008, PINK, 0); s.stroke([t0 + d * 0.045, t0 + d * 0.085 - n * 0.025], 0.008, PINK, 0)
    for x, y, r in ((0.12, 0.20, 0.060), (0.88, 0.22, 0.050), (0.16, 1.16, 0.050), (0.86, 1.22, 0.064), (0.26, 1.36, 0.034), (0.76, 0.08, 0.032)):
        s.fill(star(x, y, r, r * 0.42, 5, 8), YELLOW, 0.010)
    for x, y, k, a in ((0.10, 1.00, 0.070, 14), (0.91, 0.99, 0.070, -14)):
        s.fill(bolt(x, y, k, a), RED, 0.010)


def rose(s, x, y, r, col=RED, dark="#8f1226"):
    s.fill(ell(x, y, r), col, r * 0.12); s.dots(ell(x, y, r * 0.95), dark, lambda X, Y: (np.hypot(X - x + r * 0.3, Y - y + r * 0.3) / r - 0.6) * 1.2, r * 0.18)
    for k, (q, w) in enumerate(((0.78, 250), (0.56, 230), (0.34, 280))):
        s.stroke(ell(x, y, r * q, None, 40 * k, 10, 10 + w), r * 0.09, INK, 0.2, True)


# ================================================================================================ small things set into the fretboard
def set_in(kind):
    def draw(s):
        P, D = "#fdf3dc", "#8fd8cb"
        if kind == "skull":
            h = curve([(0.5, 0.10), (0.78, 0.17), (0.88, 0.42), (0.80, 0.62), (0.68, 0.68), (0.66, 0.88), (0.34, 0.88), (0.32, 0.68), (0.20, 0.62), (0.12, 0.42), (0.22, 0.17)], 8); s.fill(h, P, 0.03); s.dots(h, D, lambda X, Y: (Y - 0.40) * 1.4, 0.045)
            for q in (-1, 1):
                s.fill(ell(0.5 + q * 0.19, 0.45, 0.115, 0.13), INK); s.fill(ell(0.5 + q * 0.19, 0.46, 0.035), YELLOW)
            s.fill([(0.5, 0.56), (0.44, 0.66), (0.56, 0.66)], INK)
            for x in (0.42, 0.50, 0.58):
                s.stroke([(x, 0.74), (x, 0.87)], 0.022, INK, 0)
        elif kind == "bolt":
            b = bolt(0.5, 0.5, 0.42, 6); s.fill(b, YELLOW, 0.035); s.dots(b, ORANGE, lambda X, Y: (Y - 0.30) * 1.3, 0.045)
        elif kind == "eye":
            e = curve([(0.05, 0.5), (0.27, 0.24), (0.5, 0.17), (0.73, 0.24), (0.95, 0.5), (0.73, 0.76), (0.5, 0.83), (0.27, 0.76)], 8); s.fill(e, P, 0.035); s.fill(ell(0.5, 0.5, 0.235), TEAL, 0.025); s.fill(ell(0.5, 0.5, 0.105), INK); s.fill(ell(0.42, 0.41, 0.05), "#ffffff")
        elif kind == "star":
            p = star(0.5, 0.53, 0.44, 0.19, 5); s.fill(p, P, 0.035); s.dots(p, D, lambda X, Y: (Y - 0.35) * 1.5, 0.045)
        elif kind == "bat":
            s.fill(bat(0.5, 0.5, 0.46), VIOLET, 0.03)
            for q in (-1, 1):
                s.fill(ell(0.5 + q * 0.055, 0.45, 0.026), YELLOW)
        elif kind == "ghost":
            g = ghost(0.5, 0.50, 0.44); s.fill(g, P, 0.035); s.dots(g, D, lambda X, Y: (Y - 0.40) * 1.5, 0.045)
            for q in (-1, 1):
                s.fill(ell(0.5 + q * 0.115, 0.33, 0.05, 0.08), INK)
            s.fill(ell(0.5, 0.52, 0.06, 0.09), INK)
        elif kind == "heart":
            a = np.linspace(0, two, 90, endpoint=False); h = np.stack([0.5 + 0.026 * 16 * np.sin(a) ** 3, 0.46 - 0.026 * (13 * np.cos(a) - 5 * np.cos(2 * a) - 2 * np.cos(3 * a) - np.cos(4 * a))], 1); s.fill(h, PINK, 0.035); s.dots(h, "#a80e58", lambda X, Y: (X - 0.4) * 1.6 + (Y - 0.4) * 1.2, 0.045); s.stroke([(0.54, 0.24), (0.45, 0.42), (0.56, 0.54), (0.49, 0.72)], 0.035, INK, 0.2)
        else:
            m = np.concatenate([ell(0.46, 0.5, 0.40, None, 0, 50, 310, 50), ell(0.60, 0.5, 0.315, None, 0, 292, 68, 40)]); s.fill(m, YELLOW, 0.035); s.dots(m, ORANGE, lambda X, Y: (Y - 0.35) * 1.4, 0.045); s.fill(star(0.72, 0.42, 0.15, 0.06, 5), P, 0.025)
    return draw


# ================================================================================================ the choir: faces without skin, so every pipe wears its own metal
def singer(kind):
    def brow(s, q, x0, y0, x1, y1, w=0.055):
        s.stroke(curve([(0.5 + q * x0, y0), (0.5 + q * (x0 + x1) / 2, (y0 + y1) / 2 - 0.02), (0.5 + q * x1, y1)], 8, False), w, INK, 0.2, True)

    def round_mouth(s, x, y, rx, ry, n, tongue=PINK, inside="#4a0a2c", lip=RED, up=True, seed=1):
        rng = np.random.default_rng(seed); s.fill(ell(x, y, rx * 1.20, ry * 1.18), lip, 0.022); s.fill(ell(x, y, rx, ry), inside, 0.014); t = curve([(x - rx * 0.62, y + ry * 0.72), (x - rx * 0.30, y + ry * 0.28), (x, y + ry * 0.36), (x + rx * 0.30, y + ry * 0.28), (x + rx * 0.62, y + ry * 0.72), (x, y + ry * 0.97)], 8); s.fill(t, tongue, 0.010); s.stroke([(x, y + ry * 0.45), (x, y + ry * 0.85)], 0.008, INK, 0, True)
        for k in range(n):
            a0, a1 = math.pi + math.pi * (0.10 + 0.80 * k / n), math.pi + math.pi * (0.10 + 0.80 * (k + 1) / n); m = (a0 + a1) / 2; ln = rng.uniform(0.45, 0.62); s.fill(np.array([(x + math.cos(a0) * rx, y + math.sin(a0) * ry), (x + math.cos(m) * rx * (1 - ln), y + math.sin(m) * ry * (1 - ln)), (x + math.cos(a1) * rx, y + math.sin(a1) * ry)]) if up else np.array([(x + math.cos(a0) * rx, y + math.sin(a0) * ry), (x + math.cos(a0) * rx * 0.72, y + math.sin(a0) * ry * 0.72), (x + math.cos(a1) * rx * 0.72, y + math.sin(a1) * ry * 0.72), (x + math.cos(a1) * rx, y + math.sin(a1) * ry)]), CREAM, 0.010)

    def cheeks(s, y, r=0.085, col=PINK):
        for q in (-1, 1):
            for k in range(3):
                a = 0.5 + q * (0.33 + 0.045 * k); s.stroke([(a - q * 0.02, y - 0.035), (a + q * 0.012, y + 0.035)], 0.018, col, 0, True)

    def draw(s):
        if kind == 0:                                                        # the one who holds the high note
            for q in (-1, 1):
                s.stroke(ell(0.5 + q * 0.21, 0.31, 0.115, 0.095, 0, 200, 340), 0.045, INK, 0.1, True)
                for k in range(3):
                    a = math.radians(215 + 55 * k); s.stroke([(0.5 + q * 0.21 + math.cos(a) * 0.115, 0.31 + math.sin(a) * 0.095), (0.5 + q * 0.21 + math.cos(a) * 0.17, 0.31 + math.sin(a) * 0.15)], 0.020, INK, 0, True)
                brow(s, q, 0.10, 0.13, 0.34, 0.09)
            round_mouth(s, 0.5, 0.70, 0.17, 0.235, 5, seed=1); cheeks(s, 0.50)
        elif kind == 1:                                                      # rolls its eyes, two gold teeth
            for q in (-1, 1):
                eye(s, 0.5 + q * 0.19, 0.30, 0.150, TEAL if q < 0 else PINK, (0.2 * q, -0.85), veins=8); brow(s, q, 0.06, 0.14, 0.36, 0.05)
            round_mouth(s, 0.5, 0.72, 0.25, 0.185, 7, up=False, seed=2); s.fill(ell(0.5, 0.50, 0.035, 0.025), INK)
        elif kind == 2:                                                      # the growler
            for q in (-1, 1):
                p = curve([(0.5 + q * 0.06, 0.33), (0.5 + q * 0.20, 0.23), (0.5 + q * 0.38, 0.22), (0.5 + q * 0.30, 0.38), (0.5 + q * 0.14, 0.40)], 8); s.fill(p, YELLOW, 0.022); s.fill(ell(0.5 + q * 0.19, 0.315, 0.042), INK); brow(s, q, 0.02, 0.29, 0.40, 0.12, 0.085)
            up = curve([(0.14, 0.60), (0.32, 0.55), (0.5, 0.60), (0.68, 0.55), (0.86, 0.60)], 8, False); low = curve([(0.14, 0.60), (0.28, 0.88), (0.5, 0.94), (0.72, 0.88), (0.86, 0.60)], 8, False); s.fill(np.concatenate([up, low[::-1]]), "#4a0a2c", 0.030); s.fill(curve([(0.34, 0.88), (0.5, 0.76), (0.66, 0.88), (0.5, 0.925)], 8), PINK, 0.010); teeth(s, up, low, 8, CREAM, 0.010, 0.40)
        elif kind == 3:                                                      # one eye, and it is wide open
            eye(s, 0.5, 0.29, 0.225, PINK, (0.0, 0.25), veins=12); s.stroke(curve([(0.22, 0.12), (0.5, 0.015), (0.78, 0.12)], 8, False), 0.060, INK, 0.2, True); round_mouth(s, 0.5, 0.765, 0.135, 0.170, 4, lip=VIOLET, seed=5); cheeks(s, 0.62, col=ORANGE)
        elif kind == 4:                                                      # a skull that remembers the words
            for q in (-1, 1):
                s.fill(ell(0.5 + q * 0.19, 0.30, 0.140, 0.155, 10 * q), INK); s.fill(ell(0.5 + q * 0.18, 0.32, 0.036), YELLOW)
            s.fill([(0.5, 0.42), (0.435, 0.535), (0.5, 0.505), (0.565, 0.535)], INK); m = curve([(0.24, 0.62), (0.5, 0.585), (0.76, 0.62), (0.70, 0.90), (0.5, 0.945), (0.30, 0.90)], 8); s.fill(m, INK, 0.02)
            for k in range(6):
                x = 0.285 + 0.075 * k; s.fill([(x, 0.615), (x + 0.065, 0.61), (x + 0.060, 0.705), (x + 0.006, 0.71)], CREAM); s.fill([(x + 0.012, 0.835), (x + 0.060, 0.84), (x + 0.056, 0.905 - 0.010 * abs(k - 2.5)), (x + 0.014, 0.905 - 0.010 * abs(k - 2.5))], CREAM)
        elif kind == 5:                                                      # weeps ink
            for q in (-1, 1):
                x = 0.5 + q * 0.20; s.fill(curve([(x - 0.06, 0.33), (x + 0.06, 0.33), (x + 0.045, 0.62), (x + 0.005, 0.70 + 0.05 * q), (x - 0.045, 0.60)], 8), INK); eye(s, x, 0.29, 0.125, VIOLET, (0, -0.4), veins=6, lid=0.30, tilt=-0.35 * q); brow(s, q, 0.08, 0.06, 0.36, 0.15)
            round_mouth(s, 0.5, 0.775, 0.120, 0.165, 4, lip=PINK, seed=7)
        elif kind == 6:                                                      # the tenor with the moustache
            for q in (-1, 1):
                eye(s, 0.5 + q * 0.17, 0.27, 0.115, COBALT, (-0.3 * q, 0.1), veins=0); brow(s, q, 0.05, 0.10, 0.34, 0.13, 0.07); s.fill(curve([(0.5, 0.505), (0.5 + q * 0.17, 0.465), (0.5 + q * 0.34, 0.53), (0.5 + q * 0.45, 0.415), (0.5 + q * 0.40, 0.60), (0.5 + q * 0.20, 0.615), (0.5, 0.565)], 9), INK)
            round_mouth(s, 0.5, 0.775, 0.180, 0.150, 5, up=False, seed=9)
        else:                                                                # three eyes, fangs, no manners
            eye(s, 0.5, 0.155, 0.095, YELLOW, (0, 0.5), slit=True, veins=5)
            for q in (-1, 1):
                eye(s, 0.5 + q * 0.22, 0.34, 0.120, RED, (-0.4 * q, 0.3), slit=True, veins=6); s.stroke([(0.5 + q * 0.06, 0.30), (0.5 + q * 0.38, 0.19)], 0.055, INK, 0.2, True)
            up = curve([(0.20, 0.56), (0.5, 0.62), (0.80, 0.56)], 10, False); low = curve([(0.20, 0.56), (0.32, 0.86), (0.5, 0.93), (0.68, 0.86), (0.80, 0.56)], 5, False); low = np.stack([np.interp(np.linspace(0, 1, len(up)), np.linspace(0, 1, len(low)), low[:, j]) for j in (0, 1)], 1); s.fill(np.concatenate([up, low[::-1]]), "#4a0a2c", 0.028)
            for q in (-1, 1):
                s.fill([(0.5 + q * 0.22, 0.585), (0.5 + q * 0.15, 0.80), (0.5 + q * 0.09, 0.605)], CREAM, 0.012); s.fill([(0.5 + q * 0.09, 0.920), (0.5 + q * 0.05, 0.80), (0.5 + q * 0.005, 0.928)], CREAM, 0.010)
            s.fill(curve([(0.41, 0.84), (0.5, 0.78), (0.59, 0.84), (0.60, 0.97), (0.5, 0.995), (0.40, 0.97)], 8), PINK, 0.012); s.stroke([(0.5, 0.83), (0.5, 0.955)], 0.008, INK, 0, True)
    return draw


# ================================================================================================ speakers, the horn, the harp
def cone(iris, look, lid):
    def draw(s):
        s.fill(ell(0.5, 0.5, 0.485, n=90), INK); s.ring(0.5, 0.5, 0.455, 0.016, "#4a4650"); eye(s, 0.5, 0.5, 0.40, iris, look, veins=13, line=0.028)
        if lid:
            a = np.linspace(math.pi, two, 40); yy = 0.5 - 0.40 + 0.80 * lid; p = np.concatenate([np.stack([0.5 + np.cos(a) * 0.425, 0.5 + np.sin(a) * 0.425], 1), [(0.925, yy + 0.04), (0.075, yy - 0.04)]]); s.fill(p, "#2a2038", 0.02); s.stroke([(0.07, yy - 0.04), (0.93, yy + 0.04)], 0.030, INK, 0)
    return draw


def grin(s):
    H = s.H; up = curve([(0.03, 0.10), (0.25, 0.055), (0.5, 0.075), (0.75, 0.055), (0.97, 0.10)], 12, False); low = curve([(0.03, 0.10), (0.18, H - 0.075), (0.5, H - 0.035), (0.82, H - 0.075), (0.97, 0.10)], 12, False)
    s.fill(np.concatenate([up + [0, -0.030], (low + [0, 0.028])[::-1]]), PINK, 0.014); s.fill(np.concatenate([up, low[::-1]]), "#4a0a2c", 0.014); s.fill(curve([(0.32, H - 0.085), (0.42, H - 0.19), (0.5, H - 0.17), (0.58, H - 0.19), (0.68, H - 0.085), (0.5, H - 0.050)], 8), RED, 0.010); teeth(s, up, low, 11, CREAM, 0.007, 0.42)


def lips(s):
    """A kiss around the horn's mouthpiece."""
    out = curve([(0.015, 0.52), (0.13, 0.27), (0.33, 0.055), (0.44, 0.035), (0.5, 0.085), (0.56, 0.035), (0.67, 0.055), (0.87, 0.27), (0.985, 0.52), (0.83, 0.79), (0.63, 0.945), (0.5, 0.965), (0.37, 0.945), (0.17, 0.79)], 12); s.fill(out, PINK, 0.016); s.dots(out, "#a80e58", lambda X, Y: np.where(Y < 0.5, (Y - 0.10) * 1.6 * np.clip((0.49 - Y) * 9, 0, 1), (Y - 0.72) * 3.0), 0.018)
    for p, w in (([(0.17, 0.33), (0.27, 0.19), (0.38, 0.115)], 0.030), ([(0.62, 0.105), (0.70, 0.145)], 0.022), ([(0.30, 0.86), (0.42, 0.915), (0.55, 0.925)], 0.028)):
        s.stroke(curve(p, 8, False), w, "#ffd0e4", 0, True)
    for a in (-150, -128, -52, -30, 30, 52, 128, 150):
        s.stroke([polar(a, 0.335), polar(a, 0.395)], 0.010, INK, 0.2, True)
    s.stroke(ell(0.5, 0.5, 0.315, n=100), 0.022, INK, 0); s.hole(ell(0.5, 0.5, 0.305, n=100))


def swallowed(kind):
    """What the brass serpent had for lunch."""
    def draw(s):
        b = "#fff6dc"
        if kind == "fish":
            s.stroke([(0.24, 0.52), (0.80, 0.50)], 0.050, INK, 0); s.stroke([(0.24, 0.52), (0.80, 0.50)], 0.026, b, 0)
            for k in range(7):
                x = 0.36 + 0.062 * k; h = 0.17 - 0.017 * k
                for q in (-1, 1):
                    p = curve([(x, 0.51), (x + 0.02, 0.51 + q * h * 0.6), (x + 0.06, 0.51 + q * h)], 6, False); s.stroke(p, 0.044, INK, 0); s.stroke(p, 0.022, b, 0)
            s.fill(np.array([(0.79, 0.50), (0.96, 0.33), (0.90, 0.50), (0.96, 0.68)]), b, 0.016); h = curve([(0.04, 0.55), (0.12, 0.40), (0.25, 0.36), (0.34, 0.44), (0.34, 0.60), (0.24, 0.68), (0.13, 0.65)], 8); s.fill(h, b, 0.020); s.fill(ell(0.21, 0.47, 0.042), INK); s.fill([(0.04, 0.56), (0.17, 0.565), (0.08, 0.61)], INK)
        elif kind == "boot":
            p = curve([(0.32, 0.08), (0.58, 0.08), (0.60, 0.52), (0.70, 0.60), (0.90, 0.68), (0.93, 0.82), (0.30, 0.82), (0.30, 0.52)], 7); s.fill(p, "#33205c", 0.022); s.dots(p, VIOLET, lambda X, Y: 0.8 - np.hypot(X - 0.42, Y - 0.30) * 2.4, 0.028); s.fill([(0.27, 0.80), (0.95, 0.80), (0.94, 0.89), (0.66, 0.89), (0.63, 0.86), (0.50, 0.86), (0.49, 0.93), (0.28, 0.93)], INK)
            for k in range(6):
                y = 0.18 + 0.068 * k; s.stroke([(0.47, y), (0.60, y + 0.02)], 0.026, CREAM, 0); s.fill(ell(0.45, y, 0.014), YELLOW)
            for k in range(4):
                x = 0.36 + 0.09 * k; s.fill([(x, 0.79), (x + 0.03, 0.73), (x + 0.06, 0.79)], "#c9d4e0", 0.008)
            s.stroke([(0.30, 0.13), (0.60, 0.13)], 0.030, PINK, 0)
        elif kind == "guitar":
            c = curve([(0.27, 0.58), (0.36, 0.63), (0.43, 0.57), (0.47, 0.66), (0.42, 0.72), (0.47, 0.80), (0.38, 0.93), (0.20, 0.93), (0.09, 0.82), (0.10, 0.68), (0.18, 0.62)], 8); k_ = np.array([(0.36, 0.70), (0.83, 0.18), (0.87, 0.22), (0.41, 0.75)]); s.fill(k_, "#5a2c18", 0.018); s.fill(c, RED, 0.020); s.dots(c, "#8f1226", lambda X, Y: (Y - 0.68) * 2.4, 0.024); s.fill(ell(0.27, 0.79, 0.075), INK); s.stroke([(0.17, 0.87), (0.86, 0.19)], 0.010, CREAM, 0); s.fill(np.array([(0.81, 0.15), (0.90, 0.05), (0.98, 0.13), (0.90, 0.24)]), INK, 0.015)
            for x, y in ((0.86, 0.07), (0.92, 0.03), (0.97, 0.18)):
                s.fill(ell(x, y, 0.022), YELLOW, 0.008)
            z = [(0.62, 0.36), (0.66, 0.47), (0.58, 0.50), (0.68, 0.62)]; s.stroke(z, 0.026, INK, 0)
        else:                                                                # an earlier pilot
            for a in range(-60, 61, 20):
                p = polar([a - 9, a, a + 9], [0.33, 0.49, 0.33], 0.5, 0.50); s.fill(p, "#b4e03a", 0.014)
            td_head = curve([(0.5, 0.17), (0.72, 0.22), (0.82, 0.40), (0.78, 0.58), (0.68, 0.66), (0.66, 0.84), (0.34, 0.84), (0.32, 0.66), (0.22, 0.58), (0.18, 0.40), (0.28, 0.22)], 9); s.fill(td_head, b, 0.022); s.dots(td_head, "#c79a5a", lambda X, Y: (np.hypot(X - 0.42, Y - 0.38) - 0.24) * 2.2, 0.026)
            s.fill(ell(0.36, 0.47, 0.105, 0.115), INK); eye(s, 0.64, 0.47, 0.095, PINK, (0.4, 0.4), veins=6); s.fill([(0.5, 0.56), (0.45, 0.65), (0.55, 0.65)], INK)
            for x in (0.40, 0.46, 0.53, 0.60):
                s.stroke([(x, 0.73), (x, 0.84)], 0.016, INK, 0)
            s.stroke([(0.35, 0.73), (0.65, 0.73)], 0.016, INK, 0)
    return draw


def flames(s):
    """A band that runs around the toms; its ends meet."""
    H = s.H; rng = np.random.default_rng(6); s.fill([(0, H), (0, H - 0.030), (1, H - 0.030), (1, H)], RED); n = 9; xs = [(k + 0.5) / n for k in range(n)]; hs = [rng.uniform(0.62, 0.94) for _ in xs]; ls = [rng.uniform(-0.02, 0.05) for _ in xs]
    for order in (0, 1):
        for k in range(-1, n + 1):
            j = k % n
            if j % 2 == order:
                flame(s, xs[j] + (k - j) / n, H - 0.010, 0.150, H * hs[j], ls[j], line=0.007)
    s.fill([(0, H), (0, H - 0.020), (1, H - 0.020), (1, H)], INK)


def siren(s):
    """The figurehead of the harp: bones to the waist, scales below it."""
    H = s.H; b = "#fff6dc"
    tail = curve([(0.36, 0.98), (0.64, 0.98), (0.66, 1.22), (0.55, 1.48), (0.60, 1.66), (0.72, 1.76), (0.62, 1.80), (0.44, 1.70), (0.38, 1.48), (0.33, 1.22)], 9); s.fill(np.array([(0.60, 1.68), (0.96, 1.62), (0.84, 1.80), (0.92, 1.96), (0.66, 1.84), (0.56, 1.98), (0.50, 1.80)]), PINK, 0.018); s.fill(tail, TEAL, 0.022); s.dots(tail, "#0b5a5e", lambda X, Y: (X - 0.44) * 3.2, 0.026)
    for r in range(8):
        for k in range(3):
            y = 1.06 + 0.070 * r; x = 0.415 + 0.075 * k + (0.036 if r % 2 else 0) + (0.0 if r < 5 else 0.010 * (r - 4)); s.stroke(ell(x, y, 0.034, None, 0, 10, 170, 14), 0.010, INK, 0)
    for q in (-1, 1):                                                        # the hair, then the arms that hold on to the column
        for k in range(4):
            x = 0.5 + q * (0.13 + 0.045 * k); s.fill(curve([(0.5 + q * 0.05, 0.12), (x + q * 0.05, 0.20 + 0.02 * k), (x + q * 0.03, 0.45), (x + q * 0.10, 0.62 + 0.05 * k), (x - q * 0.01, 0.55 + 0.05 * k), (x - q * 0.035, 0.36)], 8), PINK if k % 2 else "#c4126a", 0.014)
        for a_, b_ in (((0.5 + q * 0.16, 0.60), (0.5 + q * 0.37, 0.74)), ((0.5 + q * 0.37, 0.74), (0.5 + q * 0.24, 0.93))):
            s.stroke([a_, b_], 0.062, INK, 0); s.stroke([a_, b_], 0.034, b, 0)
            for e in (a_, b_):
                s.fill(ell(*e, 0.032), b, 0.012)
    s.stroke([(0.5, 0.50), (0.5, 1.00)], 0.080, INK, 0); s.stroke([(0.5, 0.50), (0.5, 1.00)], 0.046, b, 0)
    for k in range(5):
        y = 0.60 + 0.066 * k; w = 0.175 - 0.018 * k
        for q in (-1, 1):
            p = curve([(0.5, y), (0.5 + q * w, y + 0.005), (0.5 + q * w * 0.80, y + 0.050)], 8, False); s.stroke(p, 0.050, INK, 0); s.stroke(p, 0.026, b, 0)
    s.fill(curve([(0.33, 0.95), (0.5, 0.985), (0.67, 0.95), (0.64, 1.06), (0.5, 1.10), (0.36, 1.06)], 8), YELLOW, 0.016)
    head = curve([(0.5, 0.055), (0.65, 0.10), (0.71, 0.22), (0.67, 0.34), (0.61, 0.38), (0.59, 0.49), (0.41, 0.49), (0.39, 0.38), (0.33, 0.34), (0.29, 0.22), (0.35, 0.10)], 9); s.fill(head, b, 0.020); s.dots(head, "#c79a5a", lambda X, Y: (np.hypot(X - 0.45, Y - 0.20) - 0.15) * 3, 0.024)
    for q in (-1, 1):
        s.fill(ell(0.5 + q * 0.093, 0.265, 0.062, 0.068), INK); s.fill(ell(0.5 + q * 0.093, 0.27, 0.020), MINT)
    s.fill([(0.5, 0.325), (0.472, 0.372), (0.528, 0.372)], INK); s.fill(ell(0.5, 0.435, 0.040, 0.038), INK); s.fill(np.array([(0.34, 0.09), (0.36, -0.0), (0.43, 0.05), (0.5, -0.0), (0.57, 0.05), (0.64, 0.0), (0.66, 0.09), (0.5, 0.065)]) + [0, 0.012], YELLOW, 0.014)


# ================================================================================================ under the lid
def lid(s):
    """Old harpsichords have a painting under the lid. This one has a night at sea."""
    H = s.H; rng = np.random.default_rng(12); s.fill([(0, 0), (1, 0), (1, H), (0, H)], "#26166e"); mx, my, mr = 0.44, 0.30, 0.165
    s.rays(mx, my, 17, "#33209a", 1.3, 0.1); s.dots(None, "#170a48", lambda X, Y: np.clip(np.hypot(X - mx, Y - my) * 1.25 - 0.28, 0, 0.75), 0.0125)
    for r, c in ((0.275, "#4a2fc4"), (0.225, "#7a4fe8")):
        s.fill(ell(mx, my, r, n=120), c); s.dots(ell(mx, my, r, n=120), "#33209a" if r > 0.25 else "#4a2fc4", lambda X, Y, r=r: (np.hypot(X - mx, Y - my) / r - 0.70) * 2.4, 0.0125)
    for _ in range(90):
        x, y = rng.uniform(0.01, 0.99), rng.uniform(0.01, H * 0.72)
        if math.hypot(x - mx, y - my) > 0.25:
            r = rng.uniform(0.003, 0.010); s.fill(star(x, y, r, r * 0.3, 4), CREAM)
    m = ell(mx, my, mr, n=120); s.fill(m, "#ffe9a8", 0.010); s.dots(m, "#e0a23c", lambda X, Y: (np.hypot(X - mx + 0.05, Y - my + 0.05) - 0.13) * 6, 0.0105)
    for x, y, r in ((-0.09, -0.09, 0.017), (0.10, -0.08, 0.012), (0.115, 0.045, 0.019), (0.02, -0.135, 0.010), (-0.12, 0.04, 0.012)):
        s.fill(ell(mx + x, my + y, r, r * 0.8), "#e0a23c", 0.004)
    for q in (-1, 1):                                                        # it is singing too
        x = mx + q * 0.062; s.stroke(ell(x, my - 0.018, 0.034, 0.026, 0, 195, 345), 0.013, INK, 0.1, True); s.stroke(curve([(x - 0.040, my - 0.068 - q * 0.006), (x, my - 0.080), (x + 0.040, my - 0.068 + q * 0.006)], 6, False), 0.011, INK, 0.2, True)
        for k in range(3):
            a = math.radians(218 + 52 * k); s.stroke([(x + math.cos(a) * 0.034, my - 0.018 + math.sin(a) * 0.026), (x + math.cos(a) * 0.050, my - 0.018 + math.sin(a) * 0.044)], 0.006, INK, 0, True)
        s.fill(ell(mx + q * 0.108, my + 0.040, 0.018, 0.012), "#ff9a8a")
    s.fill(ell(mx, my + 0.078, 0.046, 0.054), RED, 0.008); s.fill(ell(mx, my + 0.078, 0.036, 0.044), "#4a0a2c", 0.005); s.fill(ell(mx, my + 0.103, 0.022, 0.014), PINK)
    for k in range(4):
        x = mx - 0.022 + 0.0148 * k; s.fill([(x - 0.007, my + 0.044), (x, my + 0.063), (x + 0.007, my + 0.044)], CREAM, 0.0025)

    def cloud(x, y, w, c="#8f7bf0", d="#5a3fd0"):
        n = 5; top = [(x - w + 2 * w * k / n + w / n * (1 - math.cos(t)), y - math.sin(t) * w * 0.26 * (1 - 0.5 * abs(k - 2) / 2)) for k in range(n) for t in np.linspace(0, math.pi, 9)[:-1]]; p = np.array(top + [(x + w, y), (x + w * 0.8, y + w * 0.10), (x - w * 0.8, y + w * 0.10), (x - w, y)]); s.fill(p, c, 0.008); s.dots(p, d, lambda X, Y: (Y - y) / w * 4 + 1.0, 0.0105)
    for a in ((0.13, 0.14, 0.10), (0.80, 0.10, 0.12), (0.92, 0.33, 0.075), (0.66, 0.235, 0.055), (0.07, 0.36, 0.055)):
        cloud(*a)
    for x, y, k, a in ((0.24, 0.235, 0.060, -8), (0.20, 0.33, 0.036, 10), (0.66, 0.13, 0.044, 12), (0.71, 0.36, 0.060, 6), (0.80, 0.245, 0.032, -12), (0.30, 0.09, 0.028, 0)):
        s.fill(bat(x, y, k, a), INK)
        for q in (-1, 1):
            s.fill(ell(x + q * 0.12 * k, y - 0.10 * k, 0.06 * k), YELLOW)
    z = np.array([(0.935, 0.375), (0.905, 0.435), (0.930, 0.440), (0.895, 0.505), (0.918, 0.508), (0.880, 0.590)]); s.stroke(z, 0.018, INK, 0); s.stroke(z, 0.009, YELLOW, 0)

    def wave(y, amp, n, col, dot, seed, off):
        pts = []; r2 = np.random.default_rng(seed)
        for k in range(n + 1):
            x = (k + off) / n - 0.05; a = amp * r2.uniform(0.7, 1.15); w = 1.0 / n; pts += [(x, y), (x + w * 0.30, y - a * 0.55), (x + w * 0.62, y - a), (x + w * 0.86, y - a * 0.80), (x + w * 0.80, y - a * 0.52), (x + w * 0.66, y - a * 0.50), (x + w * 0.74, y - a * 0.10)]
        c = curve(pts, 5, False); p = np.concatenate([c, [(1.1, H + 0.05), (-0.1, H + 0.05)]]); s.fill(p, col, 0.010); s.dots(p, dot, lambda X, Y: (Y - y) * 3.4 + 0.18, 0.0125)
        for k in range(n):
            x = (k + off) / n - 0.05 + 0.62 / n; s.stroke(curve([(x - 0.24 / n, y - amp * 0.60), (x, y - amp * 0.80), (x + 0.12 / n, y - amp * 0.72)], 6, False), 0.007, CREAM, 0, True)
    wave(0.545, 0.050, 9, "#1e6fd0", "#143f96", 1, 0.2)
    hull = curve([(0.545, 0.480), (0.60, 0.498), (0.70, 0.498), (0.765, 0.465), (0.745, 0.535), (0.70, 0.568), (0.60, 0.566), (0.565, 0.535)], 7)   # a ship with a grand piano's lid for a sail
    s.stroke([(0.655, 0.50), (0.655, 0.27)], 0.012, INK, 0); s.fill(curve([(0.665, 0.285), (0.735, 0.340), (0.755, 0.455), (0.665, 0.470)], 8), RED, 0.009); s.fill(curve([(0.645, 0.300), (0.585, 0.370), (0.572, 0.462), (0.645, 0.470)], 8), CREAM, 0.009); s.fill(np.array([(0.655, 0.270), (0.715, 0.252), (0.655, 0.236)]), PINK, 0.006); s.fill(hull, "#6a2a18", 0.010)
    for k in range(5):
        s.fill(ell(0.602 + 0.030 * k, 0.525, 0.009), YELLOW, 0.004)
    q = ell(0.708, 0.392, 0.024); s.fill(q, CREAM, 0.004); s.fill(ell(0.700, 0.390, 0.006), INK); s.fill(ell(0.717, 0.390, 0.006), INK); s.fill([(0.700, 0.408), (0.716, 0.408), (0.714, 0.420), (0.702, 0.420)], CREAM, 0.003)
    wave(0.605, 0.060, 7, TEAL, "#0b5a5e", 2, 0.55)

    def arm(pts, w0, w1, n=60):
        P = curve(pts, 14, False); W = np.linspace(w0, w1, len(P))
        for color, ex in ((INK, 0.016), (PINK, 0.0)):
            for k in range(len(P) - 1):
                s.stroke(P[k:k + 2], W[k] + ex, color, 0)
        for k in range(4, len(P) - 3, 5):
            d = P[k + 1] - P[k]; d = np.array([-d[1], d[0]]) / np.linalg.norm(d); s.fill(ell(*(P[k] + d * W[k] * 0.22), W[k] * 0.21), "#ffd9c2", 0.0035)
    arm([(0.10, 0.80), (0.115, 0.62), (0.075, 0.50), (0.105, 0.425), (0.160, 0.435), (0.160, 0.485), (0.125, 0.490)], 0.062, 0.012); arm([(0.27, 0.82), (0.250, 0.66), (0.300, 0.56), (0.355, 0.555), (0.365, 0.605), (0.330, 0.615)], 0.054, 0.011); arm([(0.95, 0.80), (0.925, 0.68), (0.965, 0.59), (0.935, 0.535), (0.885, 0.560), (0.900, 0.600)], 0.056, 0.011)
    wave(0.665, 0.050, 6, "#1f49b8", "#132a78", 3, 0.1)


PICTURES = {                                                                 # name: (draw, w, h, border)
    "lid": (lid, 2048, 1408, 0), "drum": (drum, 1024, 1024, 0), "soundmouth": (soundmouth, 1024, 1024, 0.012), "floor": (floor, 1024, 1472, 0.014),
    "eye_a": (big_eye(YELLOW, (0.45, 0.45), 0.34, 0.08, (-62, -40, -18, 6, 30, 54)), 512, 512, 0.02), "eye_b": (big_eye(TEAL, (-0.45, 0.45), 0.34, -0.08, (-54, -30, -6, 18, 40, 62)), 512, 512, 0.02),
    "lips": (lips, 768, 768, 0.012), "siren": (siren, 512, 1024, 0.022), "grin": (grin, 1024, 448, 0.012), "flames": (flames, 1024, 256, 0),
}
PICTURES.update({"cone_%s" % n: (cone(c, l, d), 512, 512, 0) for n, c, l, d in (("a", PINK, (0.35, 0.10), 0.0), ("b", YELLOW, (-0.3, 0.35), 0.30), ("c", TEAL, (0.0, 0.5), 0.0))})
PICTURES.update({"singer_%d" % k: (singer(k), 512, 512, 0.022) for k in range(8)})
PICTURES.update({"swallowed_%s" % k: (swallowed(k), 512, 512, 0.022) for k in ("fish", "boot", "guitar", "pilot")})
PICTURES.update({"inlay_%s" % k: (set_in(k), 256, 256, 0.03) for k in ("skull", "bolt", "eye", "star", "bat", "ghost", "heart", "moon")})


def make(name):
    draw, w, h, border = PICTURES[name]; s = Cut(w - 2 * PAD, h - 2 * PAD, border); draw(s); a = s.cut(len(name) * 7 + ord(name[-1])); h_, w_ = a.shape[:2]
    if name == "lid":                                                        # the plate slips: nothing may come around from the other side
        a[:18] = a[18:19]; a[:, :18] = a[:, 18:19]
    if name == "flames":
        a = np.concatenate([a[:, -PAD:], a, a[:, :PAD]], 1); return name, np.pad(a, ((PAD, PAD), (0, 0), (0, 0)), "edge")
    return name, np.pad(a, ((PAD, PAD), (PAD, PAD), (0, 0)), "edge" if border == 0 and name == "lid" else "constant")


def layout():
    """Shelves, tallest first."""
    order = sorted(PICTURES, key=lambda n: (-PICTURES[n][2], -PICTURES[n][1], n)); shelves, out = [], {}
    for n in order:
        w, h = PICTURES[n][1:3]
        for sh in shelves:                                                   # each shelf is a list of free boxes
            for k, (x, y, fw, fh) in enumerate(sh):
                if w <= fw and h <= fh:
                    out[n] = (x, y, w, h); sh[k:k + 1] = [b for b in ((x + w, y, fw - w, fh), (x, y + h, w, fh - h)) if b[2] > 0 and b[3] > 0]; break
            if n in out:
                break
        if n not in out:
            y = max([q[1] + q[3] for q in out.values()], default=0); y = (y + 3) // 4 * 4; assert y + h <= SIZE, (n, y, h); out[n] = (0, y, w, h); shelves.append([(w, y, SIZE - w, h)])
    return out


def bleed(a, n=24):
    """Colors run on under the cut edge, so smaller copies of the sheet do not turn gray there."""
    rgb, m = a[..., :3].copy(), a[..., 3] > 0.02
    for _ in range(n):
        acc, cnt = np.zeros_like(rgb), np.zeros(m.shape, np.float32)
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            mm = np.roll(m, (dy, dx), (0, 1)); acc += np.roll(rgb, (dy, dx), (0, 1)) * mm[..., None]; cnt += mm
        new = ~m & (cnt > 0); rgb[new] = acc[new] / cnt[new][:, None]; m |= new
    rgb[~m] = td.tg.rgb(INK)[:3]; return np.dstack([rgb, a[..., 3]])


def install():
    place = layout(); sheet = np.zeros((SIZE, SIZE, 4), np.float32)
    with ProcessPoolExecutor(6) as pool:
        for name, a in pool.map(make, sorted(PICTURES, key=lambda n: -PICTURES[n][1] * PICTURES[n][2])):
            x, y, w, h = place[name]; sheet[y:y + h, x:x + w] = bleed(a) if name != "lid" else a
    Image.fromarray((np.clip(sheet, 0, 1) * 255 + 0.5).astype(np.uint8), "RGBA").save(os.path.join(SKY, "Resources/SoundholePrints.png"), optimize=False)
    rows = "\n".join("            { \"%s\", new Rect(%d, %d, %d, %d) }," % ((n,) + (place[n][0] + PAD, SIZE - place[n][1] - place[n][3] + PAD, place[n][2] - 2 * PAD, place[n][3] - 2 * PAD)) for n in sorted(place))
    open(os.path.join(SKY, "SkyjackWorld.Prints.Table.cs"), "w").write("""#if UNITY_6000_0_OR_NEWER
using System.Collections.Generic;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed
{
    // Written by tools/speed-tracks/soundhole_art.py --install: where each picture lies on Resources/SoundholePrints.png (pixels, from below).
    internal sealed partial class SkyjackWorld
    {
        const float PrintSheet = %d;
        static readonly Dictionary<string, Rect> PrintAt = new Dictionary<string, Rect>
        {
%s
        };
    }
}
#endif
""" % (SIZE, rows))
    print("installed", len(place), "pictures, lowest edge", max(q[1] + q[3] for q in place.values()))


if __name__ == "__main__":
    if sys.argv[1] == "--install":
        install()
    else:
        os.makedirs(sys.argv[1], exist_ok=True); names = sys.argv[2:] or list(PICTURES)
        with ProcessPoolExecutor(6) as pool:
            for n_, a_ in pool.map(make, names):
                bg = np.array([0.55, 0.70, 0.78]); im = a_[..., :3] * a_[..., 3:] + bg * (1 - a_[..., 3:]); Image.fromarray((np.clip(im, 0, 1) * 255).astype(np.uint8)).save(os.path.join(sys.argv[1], n_ + ".png"))
        print("ok", len(names))
