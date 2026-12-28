"""Pictures for MULTISTOREY's second coat: seven painted decks, the gangs on the pillars, eight big pictures, the street and the sky.
Everything is drawn here with PIL and numpy; no words, no numbers, no logos."""
import math

import numpy as np
from PIL import Image, ImageDraw

from mapforge import noise as nz
from mapforge import texgen as tg

INK = "#120d18"; BONE = "#fff0d2"; ACID = "#b6ff1e"; GOLD = "#ffb31c"
#        drowned    toll       market     slalom     gig        burnt      roof
MAIN = ["#12d0b4", "#ffd01a", "#f7341f", "#2673ff", "#ff34a4", "#ff7c14", "#a6f01e"]
DEEP = ["#063f4c", "#33230a", "#4a0714", "#0a1a58", "#350a42", "#1d1413", "#123a16"]
PALE = ["#b8fff0", "#fff3b0", "#ffd9c4", "#cfe4ff", "#ffd0ee", "#ffe0a8", "#ecffb8"]


def rgb(c):
    return np.array([int(c[i:i + 2], 16) / 255.0 for i in (1, 3, 5)]) if isinstance(c, str) else np.asarray(c, float)


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def mix(a, b, k):
    return a * (1 - k[..., None]) + np.asarray(b, float) * k[..., None]


# ================================================================================================= painted decks, 12 x 12 m a tile
def _bays(x, z, worn):
    """The white bay lines stay where the parked cars stand: 3 m wide bays at z 6..11."""
    line = (np.abs((x + 1.5) % 3 - 1.5) < 0.075) & (z > 6.0) & (z < 11.0); line |= (np.abs(z - 11.0) < 0.06) & (np.abs((x + 1.5) % 3 - 1.5) < 0.55)
    return line * smooth(0.30, 0.42, worn)


def deck(size=512, k=1, seed=60, rev=1, **_):
    X, Y = nz.grid(size); x, z = X * 12.0, (1 - Y) * 12.0; f = tg.n01(size, 48, 3, seed + k); m = tg.n01(size, 3, 5, seed + 20 + k, warp=0.5); w = tg.n01(size, 9, 5, seed + 40 + k, warp=0.4) * 0.65 + 0.35 * f
    A, D, L = rgb(MAIN[k]), rgb(DEEP[k]), rgb(PALE[k]); a = np.ones((size, size, 3)) * A; edge = 24.0 / size
    aa = lambda d: smooth(edge * 0.6, -edge * 0.6, d)                       # noqa: E731  1 inside (d < 0), one pixel soft
    bay = (z > 5.5) & (z < 11.5)
    if k == 0:                                                              # waves on waves
        R = 1.5; col = np.ones_like(a) * D
        for row in range(-1, 18):
            zc = 12.0 + 0.75 - row * 0.75; xo = 0.75 * (row % 2)
            d = np.hypot((x - xo + R / 2) % R - R / 2, z - zc)
            inside = d < 0.80
            c = np.where((d < 0.22)[..., None], L, np.where((d < 0.40)[..., None], A, np.where((d < 0.58)[..., None], A * 0.45 + D * 0.55, np.where((d < 0.70)[..., None], L * 0.55 + A * 0.45, D))))
            col = np.where((inside & (z < zc + 0.02))[..., None], c, col)
        a = col
    elif k == 1:                                                            # toll: tape stripes in the bays, claw marks down the lane
        s = ((x + z) % 1.5) / 1.5; a = np.where(bay[..., None], np.where((s < 0.5)[..., None], D, A), a)
        for (cx, cz) in ((1.5, 2.6), (4.6, 1.5), (7.5, 3.2), (10.6, 1.9)):  # three-toed tracks
            for t in (-0.42, 0.0, 0.42):
                u, v = x - cx, z - cz; c_, s_ = math.cos(t + 1.45), math.sin(t + 1.45); p, q = u * c_ + v * s_, -u * s_ + v * c_; a = mix(a, D, aa(np.hypot((p - 0.55) / 0.55, q / 0.15) * 0.15 - 0.15))
            a = mix(a, D, aa(np.hypot(x - cx, z - cz) - 0.27))
    elif k == 2:                                                            # market: tiles in the bays, cat paws in the lane
        chk = (np.floor(x / 1.5) + np.floor((z - 5.5) / 1.5)) % 2 == 0; a = np.where(bay[..., None], np.where(chk[..., None], A * 0.98, rgb("#ffe3c0")), a)
        for (cx, cz, t) in ((1.2, 1.4, 0.35), (2.9, 3.4, 0.1), (5.3, 1.6, -0.2), (7.1, 3.7, 0.2), (9.3, 1.8, 0.4), (11.0, 3.8, 0.0)):
            u, v = (x - cx + 6) % 12 - 6, z - cz; c_, s_ = math.cos(t), math.sin(t); p, q = u * c_ + v * s_, -u * s_ + v * c_; pad = np.hypot(p / 0.50, (q + 0.10) / 0.40) - 1
            for (dx, dq) in ((-0.52, 0.42), (-0.19, 0.66), (0.19, 0.66), (0.52, 0.42)):
                pad = np.minimum(pad, np.hypot((p - dx) / 0.17, (q - dq) / 0.21) - 1)
            a = mix(a, rgb("#ffe3c0"), aa(pad * 0.3))
        s = np.abs((z - 0.25)) < 0.10; a = np.where((s | (np.abs(z - 5.1) < 0.10))[..., None], rgb(GOLD), a)
    elif k == 3:                                                            # slalom: long racing stripes, chevrons in the bays
        for (zc, h, c) in ((1.0, 0.34, L), (1.75, 0.13, rgb("#ff8a1e")), (4.1, 0.13, rgb("#ff8a1e")), (4.85, 0.34, L)):
            a = mix(a, c, aa(np.abs(z - zc) - h))
        s = ((x + 1.35 * np.abs(z - 8.5)) % 2.0) / 2.0; a = np.where(bay[..., None], np.where((s < 0.5)[..., None], A * 0.98, D), a)
        s = ((x + 1.1 * np.abs(z - 2.92)) % 4.0); a = np.where(((np.abs(z - 2.92) < 0.8) & (s < 0.75))[..., None], L, a)
    elif k == 4:                                                            # gig: a leopard coat over everything
        r = np.random.default_rng(seed); pts = []
        for i in range(8):
            for j in range(8):
                pts.append(((i + 0.5 * (j % 2) + r.uniform(-0.2, 0.2)) * 1.5, (j + r.uniform(-0.2, 0.2)) * 1.5, r.uniform(0.48, 0.72), r.uniform(0, 6.28), r.uniform(0.7, 1.0)))
        wob = 0.10 * (tg.n01(size, 22, 2, seed + 3) - 0.5)
        for (cx, cz, q, t, e) in pts:
            u, v = (x - cx + 6) % 12 - 6, (z - cz + 6) % 12 - 6; c_, s_ = math.cos(t), math.sin(t); p, o = u * c_ + v * s_, (-u * s_ + v * c_) / e; d = np.hypot(p, o) + wob; an = np.arctan2(o, p); gap = (np.abs((an - 0.6) % 2.4 - 1.2) < 0.95) if q > 0.58 else np.abs((an) % 3.1 - 1.55) < 1.25
            a = mix(a, rgb("#8c1fd0"), aa(d - q * 0.62)); a = mix(a, rgb(INK), aa(np.abs(d - q * 0.80) - q * 0.23) * gap)
    elif k == 5:                                                            # burnt: black plates, fire in the cracks
        r = np.random.default_rng(seed + 9); n = 34; c = r.uniform(0, 12, (n, 2)); c = np.concatenate([c + [i * 12, j * 12] for i in (-1, 0, 1) for j in (-1, 0, 1)]); wx, wz = x + 0.35 * (tg.n01(size, 7, 3, 5) - 0.5), z + 0.35 * (tg.n01(size, 7, 3, 6) - 0.5)
        d = np.stack([np.hypot(wx - p[0], wz - p[1]) for p in c]); o = np.argsort(d, 0)[:2]; d1, d2 = np.take_along_axis(d, o, 0); g = d2 - d1; tone = r.uniform(0.7, 1.35, len(c))[o[0]]
        a = np.ones_like(a) * rgb("#3a2b30") * (tone * (0.8 + 0.4 * f))[..., None]; hot = smooth(0.30, 0.05, g) * (0.45 + 0.75 * m); a = mix(a, rgb("#ff5a0c"), np.clip(hot * 1.5, 0, 1)); a = mix(a, rgb("#ffc93a"), smooth(0.16, 0.04, g) * smooth(0.35, 0.6, m))
        ash = smooth(0.62, 0.78, tg.n01(size, 5, 4, seed + 70)); a = mix(a, rgb("#8d7f80"), ash * 0.35)
    else:                                                                   # roof: the skin of something with scales
        R = 1.2; col = np.ones_like(a) * D
        for row in range(-1, 24):
            zc = 12.0 + 0.6 - row * 0.6; xo = 0.6 * (row % 2); u = (x - xo + R / 2) % R - R / 2; idx = np.floor((x - xo + R / 2) / R).astype(int) % 10
            d = np.maximum(np.abs(u) * 1.02, np.hypot(u, (z - zc) * 0.86)); t = nz.rand01(idx, np.full_like(idx, row % 20), seed=5)
            c = np.where((t > 0.93)[..., None], rgb("#ff4fae"), A * (0.72 + 0.34 * t)[..., None]); c = np.where((d > 0.52)[..., None], D * 1.0, c); c = np.where(((d < 0.42) & (d > 0.33) & (u < 0))[..., None], c * 0.5 + L * 0.5, c)
            col = np.where(((d < 0.60) & (z < zc + 0.02))[..., None], c, col)
        a = col
    if k in (1, 2, 3, 4, 5):
        a = mix(a, rgb("#fff6e6"), _bays(x, z, w) * 0.95)
    # wear: scuffed through to concrete, tire marks, oil and dirt; never so much that the color goes
    raw = np.array([0.52, 0.50, 0.50]) * (0.8 + 0.35 * f)[..., None]; a = mix(a, raw, smooth(0.70, 0.80, w) * 0.55 * (k != 5)); a = a * (0.80 + 0.22 * m + 0.12 * f)[..., None]
    if k in (1, 2, 3, 4, 6):
        for (zc, amp, ph) in ((2.2, 0.5, 0.3), (3.9, 0.35, 2.0)):
            d = np.abs(z - zc - amp * np.sin(2 * math.pi * x / 12 + ph)); a = mix(a, a * 0.55, smooth(0.16, 0.06, d) * smooth(0.40, 0.62, tg.n01(size, 6, 3, seed + int(zc * 9))) * 0.8)
    joint = np.minimum(np.abs((x + 3) % 6 - 3), np.abs((z + 3) % 6 - 3)); a = a * (1 - 0.35 * smooth(0.05, 0.02, joint))[..., None]
    return tg.out(np.clip(a, 0, 1), None, 0.72, 0.0, 1.0)


# ================================================================================================= drawing kit
class Pic(object):
    """A picture in unit coordinates (0, 0 top left), drawn three times too large, with fat ink lines."""
    def __init__(self, w, h, bg, ss=3):
        self.w, self.h, self.S = w * ss, h * ss, w * ss; self.im = Image.new("RGB", (self.w, self.h), bg); self.d = ImageDraw.Draw(self.im); self.ss = ss; self.asp = h / float(w)

    def p(self, q):
        return [(self.S * a, self.S * b) for a, b in q]

    def poly(self, q, c, o=0.012, ink=INK):
        self.d.polygon(self.p(q), fill=c)
        if o:
            L = self.p(list(q) + [q[0]]); self.d.line(L, fill=ink, width=max(1, int(self.S * o)), joint="curve"); r = self.S * o / 2
            for (a, b) in L:
                self.d.ellipse([a - r, b - r, a + r, b + r], fill=ink)

    def line(self, q, c=INK, o=0.012):
        L = self.p(q); self.d.line(L, fill=c, width=max(1, int(self.S * o)), joint="curve"); r = self.S * o / 2
        for (a, b) in L:
            self.d.ellipse([a - r, b - r, a + r, b + r], fill=c)

    def oval(self, x, y, rx, ry=None, c=BONE, o=0.012, ink=INK, rot=0.0, n=40):
        ry = ry or rx; t = np.linspace(0, 2 * math.pi, n + 1)[:-1]; c_, s_ = math.cos(math.radians(rot)), math.sin(math.radians(rot))
        self.poly([(x + rx * math.cos(a) * c_ - ry * math.sin(a) * s_, y + rx * math.cos(a) * s_ + ry * math.sin(a) * c_) for a in t], c, o, ink)

    def rays(self, x, y, n, c, r0=0.0, r1=1.6, turn=0.0):
        for q in range(n):
            a, b = 2 * math.pi * q / n + turn, 2 * math.pi * (q + 0.5) / n + turn; self.d.polygon(self.p([(x + r0 * math.cos(a), y + r0 * math.sin(a)), (x + r1 * math.cos(a), y + r1 * math.sin(a)), (x + r1 * math.cos(b), y + r1 * math.sin(b)), (x + r0 * math.cos(b), y + r0 * math.sin(b))]), fill=c)

    def teeth(self, a, b, n, h, c=BONE, o=0.008, bend=0.0):
        """Teeth along a line from a to b; positive h points down."""
        for q in range(n):
            t0, t1 = q / n, (q + 0.92) / n; f = lambda t: (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t + bend * 4 * t * (1 - t)); u, v = f(t0), f(t1); m = f((t0 + t1) / 2)                              # noqa: E731
            self.poly([u, v, (m[0], m[1] + h * (1.0 if q % 2 == 0 else 0.72))], c, o)

    def out(self, w, h):
        return np.asarray(self.im.resize((w, h), Image.LANCZOS), np.float64) / 255.0


def grime(a, seed, chip=0.75, runs=0.35, dots=0.30):
    """Sprayed on concrete: halftone toward the bottom, a few chips, thin runs."""
    H, W = a.shape[:2]; n = max(H, W); Y = np.linspace(0, 1, H)[:, None] * np.ones((1, W)); X = np.linspace(0, W / float(H), W)[None] * np.ones((H, 1)); g = lambda f, o, s: tg.n01(n, f, o, seed + s)[:H, :W]                                # noqa: E731
    m, f = g(4, 5, 0), g(60, 2, 9); q = 46.0; u, v = (X * 0.88 + Y * 0.48) * q, (-X * 0.48 + Y * 0.88) * q; dot = np.hypot(u % 1 - 0.5, v % 1 - 0.5) < 0.62 * np.sqrt(np.clip(dots * smooth(0.35, 1.0, Y) * (0.6 + 0.8 * m), 0, 1))
    a = np.where(dot[..., None], a * 0.74, a); a = a * (0.90 + 0.14 * m + 0.06 * f)[..., None]; run = np.repeat(g(30, 3, 40)[:1], H, 0); a = mix(a, a * 0.62, smooth(0.66, 0.88, run) * runs)
    return mix(a, np.array([0.45, 0.43, 0.44]), smooth(chip, chip + 0.06, tg.n01(n, 10, 5, seed + 50, warp=0.5)[:H, :W]) * 0.75)


def wave(x0, x1, y, amp, n, ph=0.0, m=40):
    t = np.linspace(0, 1, m); return [(x0 + (x1 - x0) * q, y + amp * math.sin(2 * math.pi * n * q + ph)) for q in t]


# ================================================================================================= the gangs on the pillars
def _pillar(k):
    """One post unrolled: 2.9 m round, 5.5 m high. The face is painted twice, so that it looks at you from both sides."""
    P = Pic(256, 512, MAIN[k] if k < 7 else "#efe2c6", 4); H = 2.0; A, D, L = (MAIN[k], DEEP[k], PALE[k]) if k < 7 else ("#efe2c6", "#1c1420", "#fff6e0")
    for cx in (0.25, 0.75):
        if k == 0:                                                          # a drowned one: lamp, round eyes, all jaw
            for q in range(5):
                P.d.polygon(P.p(wave(cx - 0.25, cx + 0.25, 1.72 + 0.07 * q, 0.02, 2, q) + [(cx + 0.25, 2.0), (cx - 0.25, 2.0)]), fill=[D, "#0a6a72", D, "#0a6a72", D][q])
            P.line([(cx, 0.62), (cx - 0.02, 0.42), (cx + 0.05, 0.25), (cx + 0.11, 0.27)], INK, 0.022); P.oval(cx + 0.12, 0.31, 0.062, c="#ffd23a", o=0.012); P.oval(cx + 0.12, 0.31, 0.028, c="#fffbe0", o=0)
            P.oval(cx, 0.92, 0.215, 0.36, c="#0b8f8c"); P.poly([(cx - 0.20, 0.98), (cx + 0.20, 0.98), (cx + 0.23, 1.12), (cx + 0.14, 1.36), (cx - 0.14, 1.36), (cx - 0.23, 1.12)], "#0b8f8c"); P.poly([(cx - 0.17, 0.99), (cx + 0.17, 0.99), (cx + 0.16, 1.18), (cx - 0.16, 1.18)], "#150a1c")
            P.teeth((cx - 0.17, 0.99), (cx + 0.17, 0.99), 6, 0.12); P.teeth((cx - 0.17, 1.19), (cx + 0.17, 1.19), 7, -0.15)
            for s in (-1, 1):
                P.oval(cx + s * 0.095, 0.77, 0.082, 0.088, c=BONE); P.oval(cx + s * 0.085, 0.785, 0.030, c=INK, o=0); P.line([(cx + s * 0.02, 0.65), (cx + s * 0.18, 0.66 - 0.03)], INK, 0.022)
        elif k == 1:                                                        # a toll troll: one brow, tusks, a striped belt
            for q in range(8):
                x0 = cx - 0.25 + 0.0625 * q
                if q % 2:
                    P.d.polygon(P.p([(x0, 1.60), (x0 + 0.0625, 1.60), (x0 + 0.125, 2.0), (x0 + 0.0625, 2.0)]), fill=INK)
            P.line([(cx - 0.25, 1.60), (cx + 0.25, 1.60)], INK, 0.025)
            for q in range(-3, 4):                                          # hair
                P.poly([(cx + 0.055 * q - 0.04, 0.47), (cx + 0.075 * q, 0.16 + 0.03 * abs(q)), (cx + 0.055 * q + 0.04, 0.47)], "#ff5a1e")
            P.poly([(cx - 0.20, 0.44), (cx + 0.20, 0.44), (cx + 0.235, 1.10), (cx + 0.19, 1.44), (cx - 0.19, 1.44), (cx - 0.235, 1.10)], "#ffb414"); P.poly([(cx - 0.19, 0.58), (cx + 0.19, 0.58), (cx + 0.17, 0.68), (cx, 0.64), (cx - 0.17, 0.68)], INK, 0)
            for s in (-1, 1):
                P.oval(cx + s * 0.09, 0.735, 0.062, 0.058, c=BONE); P.oval(cx + s * 0.08, 0.74, 0.024, c="#d8161c", o=0)
            P.oval(cx, 0.90, 0.075, 0.095, c="#ff7a1e"); P.poly([(cx - 0.17, 1.06), (cx + 0.17, 1.06), (cx + 0.15, 1.28), (cx - 0.15, 1.28)], "#35090c"); P.teeth((cx - 0.10, 1.07), (cx + 0.10, 1.07), 4, 0.075)
            for s in (-1, 1):
                P.poly([(cx + s * 0.155, 1.28), (cx + s * 0.085, 1.28), (cx + s * 0.135, 0.95)], BONE)
        elif k == 2:                                                        # a market cat with a gold tooth and a bell
            P.poly([(cx - 0.19, 0.62), (cx - 0.21, 0.22), (cx - 0.05, 0.46)], "#ffe3c0"); P.poly([(cx + 0.19, 0.62), (cx + 0.21, 0.22), (cx + 0.05, 0.46)], "#ffe3c0"); P.poly([(cx - 0.17, 0.52), (cx - 0.18, 0.33), (cx - 0.09, 0.46)], "#ff7a5a", 0); P.poly([(cx + 0.17, 0.52), (cx + 0.18, 0.33), (cx + 0.09, 0.46)], "#ff7a5a", 0)
            P.oval(cx, 0.80, 0.225, 0.36, c="#ffe3c0")
            for s in (-1, 1):
                P.oval(cx + s * 0.10, 0.68, 0.072, 0.082, c=GOLD); P.oval(cx + s * 0.10, 0.68, 0.016, 0.066, c=INK, o=0)
                for q in (-1, 0, 1):
                    P.line([(cx + s * 0.09, 0.86 + 0.02 * q), (cx + s * 0.235, 0.84 + 0.055 * q)], INK, 0.009)
            P.poly([(cx - 0.035, 0.79), (cx + 0.035, 0.79), (cx, 0.835)], "#e02a4a", 0.008); P.poly([(cx - 0.17, 0.90), (cx, 0.935), (cx + 0.17, 0.90), (cx + 0.12, 1.05), (cx, 1.09), (cx - 0.12, 1.05)], "#3a0610"); P.teeth((cx - 0.15, 0.91), (cx + 0.15, 0.91), 7, 0.065, bend=0.02); P.poly([(cx + 0.035, 0.935), (cx + 0.085, 0.93), (cx + 0.06, 1.02)], GOLD, 0.008)
            P.poly([(cx - 0.25, 1.20), (cx + 0.25, 1.20), (cx + 0.25, 1.30), (cx - 0.25, 1.30)], "#177f78", 0.010); P.oval(cx, 1.36, 0.075, c=GOLD); P.line([(cx - 0.05, 1.37), (cx + 0.05, 1.37)], INK, 0.012); P.oval(cx, 1.40, 0.014, c=INK, o=0)
            for q in range(4):
                P.oval(cx - 0.17 + 0.11 * q, 1.72 + 0.09 * (q % 2), 0.035, c="#ffe3c0", o=0)
        elif k == 3:                                                        # a racing hound, bones only
            P.poly([(cx - 0.17, 0.52), (cx - 0.225, 0.20), (cx - 0.07, 0.40)], BONE); P.poly([(cx + 0.17, 0.52), (cx + 0.225, 0.20), (cx + 0.07, 0.40)], BONE)
            P.poly([(cx - 0.16, 0.42), (cx + 0.16, 0.42), (cx + 0.19, 0.62), (cx + 0.10, 0.80), (cx + 0.095, 1.12), (cx + 0.05, 1.20), (cx - 0.05, 1.20), (cx - 0.095, 1.12), (cx - 0.10, 0.80), (cx - 0.19, 0.62)], BONE)
            for s in (-1, 1):
                P.oval(cx + s * 0.095, 0.60, 0.058, 0.070, c=INK, o=0, rot=s * 20); P.oval(cx + s * 0.09, 0.605, 0.020, c="#ff8a1e", o=0)
            P.poly([(cx - 0.05, 1.02), (cx + 0.05, 1.02), (cx, 1.10)], INK, 0); P.teeth((cx - 0.095, 1.14), (cx + 0.095, 1.14), 5, 0.085)
            P.line([(cx, 1.28), (cx, 1.98)], BONE, 0.045)
            for q in range(5):
                y = 1.36 + 0.13 * q; b = 0.19 - 0.018 * q; P.line([(cx - b, y + 0.07), (cx - b * 0.75, y), (cx, y - 0.02), (cx + b * 0.75, y), (cx + b, y + 0.07)], BONE, 0.030)
        elif k == 4:                                                        # a screamer with a green mohawk
            for q in range(-2, 3):
                P.poly([(cx + 0.045 * q - 0.04, 0.50), (cx + 0.07 * q, 0.08 + 0.05 * abs(q)), (cx + 0.045 * q + 0.04, 0.50)], ACID)
            P.oval(cx, 0.86, 0.215, 0.42, c="#ffd0ee"); P.oval(cx, 1.03, 0.125, 0.20, c="#2c0636"); P.oval(cx, 1.13, 0.080, 0.085, c="#a32bd8", o=0); P.teeth((cx - 0.085, 0.885), (cx + 0.085, 0.885), 4, 0.05)
            for s in (-1, 1):
                e = (cx + s * 0.105, 0.67); P.line([(e[0] - 0.05, e[1] - 0.055), (e[0] + 0.05, e[1] + 0.055)], INK, 0.026); P.line([(e[0] + 0.05, e[1] - 0.055), (e[0] - 0.05, e[1] + 0.055)], INK, 0.026); P.line([(cx + s * 0.02, 0.585), (cx + s * 0.18, 0.53)], INK, 0.022)
                P.oval(cx + s * 0.205, 0.94, 0.022, c=GOLD, o=0.008)
            P.poly([(cx - 0.25, 1.40), (cx + 0.25, 1.40), (cx + 0.25, 1.52), (cx - 0.25, 1.52)], INK, 0)
            for q in range(4):
                P.poly([(cx - 0.22 + 0.125 * q, 1.40), (cx - 0.16 + 0.125 * q, 1.40), (cx - 0.19 + 0.125 * q, 1.30)], BONE, 0.006)
            P.poly([(cx - 0.05, 1.62), (cx + 0.09, 1.62), (cx + 0.01, 1.76), (cx + 0.08, 1.76), (cx - 0.07, 1.98), (cx - 0.02, 1.81), (cx - 0.09, 1.81)], ACID)
        elif k == 5:                                                        # a matchstick man, lit
            P.d.rectangle([P.S * (cx - 0.25), P.S * 1.02, P.S * (cx + 0.25), P.S * 2.0], fill="#e8b878"); P.d.rectangle([P.S * (cx - 0.25), P.S * 0, P.S * (cx + 0.25), P.S * 1.02], fill="#2a1a1a")
            for q in range(6):
                P.line([(cx - 0.21 + 0.085 * q, 1.12 + 0.05 * (q % 3)), (cx - 0.20 + 0.085 * q, 1.95)], "#b97f45", 0.008)
            P.d.polygon(P.p([(cx - 0.25, 1.02)] + [(cx - 0.25 + 0.5 * t / 10.0, 1.05 + (0.11 if t % 2 else 0.02)) for t in range(11)] + [(cx + 0.25, 1.02)]), fill="#2a1a1a")
            P.poly([(cx - 0.21, 0.86), (cx - 0.24, 0.52), (cx - 0.15, 0.62), (cx - 0.13, 0.26), (cx - 0.03, 0.44), (cx + 0.03, 0.06), (cx + 0.11, 0.42), (cx + 0.17, 0.28), (cx + 0.19, 0.60), (cx + 0.245, 0.50), (cx + 0.21, 0.86)], "#ff5a0c"); P.poly([(cx - 0.14, 0.86), (cx - 0.12, 0.58), (cx - 0.03, 0.66), (cx + 0.03, 0.36), (cx + 0.09, 0.64), (cx + 0.15, 0.56), (cx + 0.15, 0.86)], "#ffd23a", 0)
            P.oval(cx, 0.86, 0.200, 0.235, c="#c8142a")
            for s in (-1, 1):
                P.oval(cx + s * 0.08, 0.80, 0.056, 0.062, c=BONE); P.oval(cx + s * 0.07, 0.81, 0.022, c=INK, o=0); P.line([(cx + s * 0.015, 0.755), (cx + s * 0.155, 0.695)], INK, 0.026)
            P.poly([(cx - 0.13, 0.91), (cx + 0.13, 0.91), (cx + 0.08, 1.02), (cx - 0.08, 1.02)], "#2a0508"); P.teeth((cx - 0.12, 0.915), (cx + 0.12, 0.915), 6, 0.05)
        elif k == 6:                                                        # the builders who never went home: skulls in helmets
            P.poly([(cx - 0.20, 0.62), (cx - 0.18, 0.38), (cx - 0.08, 0.26), (cx + 0.08, 0.26), (cx + 0.18, 0.38), (cx + 0.20, 0.62)], "#ff4fae"); P.poly([(cx - 0.24, 0.60), (cx + 0.24, 0.60), (cx + 0.24, 0.67), (cx - 0.24, 0.67)], "#ff4fae"); P.line([(cx, 0.27), (cx, 0.58)], INK, 0.014)
            P.poly([(cx - 0.18, 0.68), (cx + 0.18, 0.68), (cx + 0.19, 0.90), (cx + 0.11, 1.02), (cx + 0.11, 1.22), (cx - 0.11, 1.22), (cx - 0.11, 1.02), (cx - 0.19, 0.90)], BONE); P.poly([(cx, 0.92), (cx + 0.03, 1.0), (cx - 0.03, 1.0)], INK, 0)
            for s in (-1, 1):
                P.oval(cx + s * 0.085, 0.84, 0.058, 0.066, c=INK, o=0); P.oval(cx + s * 0.085, 0.85, 0.018, c=ACID, o=0)
            for q in range(5):
                P.line([(cx - 0.08 + 0.04 * q, 1.08), (cx - 0.08 + 0.04 * q, 1.22)], INK, 0.010)
            P.poly([(cx - 0.21, 1.34), (cx + 0.21, 1.34), (cx + 0.21, 1.98), (cx - 0.21, 1.98)], "#ff8a1e")
            for s in (-1, 1):
                P.line([(cx + s * 0.11, 1.36), (cx + s * 0.11, 1.96)], "#fff6a0", 0.045)
            P.line([(cx - 0.20, 1.68), (cx + 0.20, 1.68)], "#fff6a0", 0.045)
        else:                                                               # the oil devil at the pumps
            P.poly([(cx, 0.24), (cx + 0.10, 0.52), (cx + 0.20, 0.80), (cx + 0.20, 1.00), (cx + 0.12, 1.16), (cx - 0.12, 1.16), (cx - 0.20, 1.00), (cx - 0.20, 0.80), (cx - 0.10, 0.52)], "#1c1420")
            for s in (-1, 1):
                P.poly([(cx + s * 0.11, 0.56), (cx + s * 0.22, 0.36), (cx + s * 0.18, 0.70)], "#e8162c"); P.oval(cx + s * 0.075, 0.80, 0.055, 0.060, c="#ffe23a", o=0); P.oval(cx + s * 0.065, 0.81, 0.020, c=INK, o=0)
            P.poly([(cx - 0.13, 0.92), (cx + 0.13, 0.92), (cx + 0.07, 1.06), (cx - 0.07, 1.06)], "#e8162c", 0); P.teeth((cx - 0.12, 0.92), (cx + 0.12, 0.92), 6, 0.05, o=0.004)
            for q in range(5):
                P.poly([(cx - 0.25 + 0.10 * q, 1.45), (cx - 0.15 + 0.10 * q, 1.45), (cx - 0.20 + 0.10 * q, 1.62 + 0.14 * (q % 2))], "#1c1420", 0)
            P.d.rectangle([P.S * (cx - 0.25), P.S * 1.38, P.S * (cx + 0.25), P.S * 1.46], fill="#1c1420"); P.d.rectangle([P.S * (cx - 0.25), P.S * 1.84, P.S * (cx + 0.25), P.S * 2.0], fill="#e8162c")
    a = P.out(256, 512); a = grime(a, 300 + k, 0.80, 0.25, 0.18); y = np.linspace(1, 0, 512)[:, None] * 5.5
    return a * (0.70 + 0.30 * smooth(0.0, 0.45, y * np.ones((1, 256))))[..., None]


def columns(size=1024, seed=11, rev=1, **_):
    a = np.zeros((size, size, 3))
    for k in range(8):
        a[(k // 4) * 512:(k // 4 + 1) * 512, (k % 4) * 256:(k % 4 + 1) * 256] = _pillar(k)
    return tg.out(np.clip(a, 0, 1), None, 0.8, 0.0, 1.0)


# ================================================================================================= the big pictures: 4 x 2 cells of 512
def _big(k):
    P = Pic(512, 512, DEEP[k] if k < 7 else "#2a1060", 3); A, D, L = MAIN[k % 7], DEEP[k % 7], PALE[k % 7]
    if k == 0:                                                              # drowned: the angler and its lamp
        P.rays(0.72, 0.20, 16, "#0b6f78"); P.oval(0.72, 0.20, 0.17, c="#1aa79c", o=0); P.oval(0.72, 0.20, 0.10, c="#ffd23a"); P.oval(0.72, 0.20, 0.052, c="#fffbe0", o=0); P.line([(0.33, 0.34), (0.40, 0.14), (0.56, 0.08), (0.69, 0.13)], INK, 0.024)
        P.poly([(0.88, 0.50), (0.99, 0.30), (0.965, 0.55), (0.99, 0.82), (0.87, 0.64)], A); P.poly([(0.45, 0.28), (0.60, 0.17), (0.66, 0.35)], A); P.poly([(0.50, 0.86), (0.62, 0.98), (0.68, 0.80)], A)
        P.poly([(0.06, 0.56), (0.12, 0.38), (0.28, 0.27), (0.52, 0.25), (0.74, 0.36), (0.90, 0.54), (0.80, 0.74), (0.58, 0.88), (0.34, 0.93), (0.14, 0.86), (0.05, 0.72)], A, 0.018)
        P.poly([(0.05, 0.56), (0.30, 0.52), (0.52, 0.58), (0.56, 0.68), (0.46, 0.80), (0.24, 0.84), (0.07, 0.74)], "#170a20", 0.014)
        P.teeth((0.07, 0.56), (0.52, 0.585), 8, 0.15, bend=-0.035); P.teeth((0.09, 0.755), (0.50, 0.77), 9, -0.15, bend=0.06); P.oval(0.40, 0.42, 0.085, c=BONE); P.oval(0.385, 0.43, 0.034, c=INK, o=0)
        for (x, y) in ((0.66, 0.50), (0.74, 0.58), (0.63, 0.62), (0.71, 0.70), (0.80, 0.50)):
            P.line([(x - 0.03, y - 0.03), (x + 0.005, y), (x - 0.03, y + 0.03)], D, 0.014)
        for (x, y, r) in ((0.15, 0.20, 0.028), (0.22, 0.12, 0.018), (0.10, 0.10, 0.013), (0.90, 0.92, 0.024)):
            P.oval(x, y, r, c="#7ff2e0", o=0.008)
    elif k == 1:                                                            # toll: a troll with the barrier between its teeth
        P.rays(0.5, 0.55, 18, "#5c3d08")
        for q in range(-4, 5):
            P.poly([(0.5 + 0.072 * q - 0.055, 0.30 + 0.012 * q * q), (0.5 + 0.115 * q, 0.02 + 0.014 * q * q), (0.5 + 0.072 * q + 0.055, 0.30 + 0.012 * q * q)], "#ff5a1e")
        for s in (-1, 1):
            P.poly([(0.5 + s * 0.33, 0.44), (0.5 + s * 0.48, 0.34), (0.5 + s * 0.45, 0.58), (0.5 + s * 0.33, 0.62)], "#ffb414"); P.oval(0.5 + s * 0.44, 0.60, 0.035, c=GOLD, o=0.010)
        P.poly([(0.17, 0.30), (0.34, 0.22), (0.66, 0.22), (0.83, 0.30), (0.87, 0.62), (0.76, 0.92), (0.24, 0.92), (0.13, 0.62)], A, 0.018); P.poly([(0.20, 0.36), (0.80, 0.36), (0.77, 0.45), (0.5, 0.41), (0.23, 0.45)], INK, 0)
        for s in (-1, 1):
            P.oval(0.5 + s * 0.15, 0.485, 0.078, 0.070, c=BONE); P.oval(0.5 + s * 0.13, 0.49, 0.030, c="#d8161c", o=0.006)
        P.oval(0.5, 0.60, 0.085, 0.075, c="#ff9a1e"); P.poly([(0.24, 0.69), (0.76, 0.69), (0.70, 0.86), (0.30, 0.86)], "#35090c", 0.014); P.teeth((0.26, 0.695), (0.74, 0.695), 8, 0.075); P.teeth((0.31, 0.855), (0.69, 0.855), 7, -0.065)
        n = 9
        for q in range(n):                                                  # the barrier
            t0, t1 = q / n, (q + 1) / n; f = lambda t: (0.02 + 0.96 * t, 0.83 - 0.12 * t); a, b = f(t0), f(t1); P.poly([(a[0], a[1] - 0.032), (b[0], b[1] - 0.032), (b[0], b[1] + 0.032), (a[0], a[1] + 0.032)], ["#e8162c", BONE][q % 2], 0.010)
        for s in (-1, 1):
            P.poly([(0.5 + s * 0.24, 0.87), (0.5 + s * 0.155, 0.87), (0.5 + s * 0.215, 0.615)], BONE)
    elif k == 2:                                                            # market: the fat cat with the gold tooth
        P.rays(0.5, 0.5, 20, "#7a1020"); P.oval(0.5, 0.5, 0.47, c="#ffb31c", o=0.014); P.oval(0.5, 0.5, 0.42, c=A, o=0.010)
        for s in (-1, 1):
            P.poly([(0.5 + s * 0.34, 0.46), (0.5 + s * 0.39, 0.10), (0.5 + s * 0.12, 0.27)], "#ffe3c0", 0.018); P.poly([(0.5 + s * 0.31, 0.36), (0.5 + s * 0.33, 0.19), (0.5 + s * 0.19, 0.27)], "#ff7a5a", 0)
        P.oval(0.5, 0.57, 0.375, 0.335, c="#ffe3c0", o=0.018)
        for x in (-0.09, 0.0, 0.09):
            P.poly([(0.5 + x - 0.022, 0.245), (0.5 + x + 0.022, 0.245), (0.5 + x * 0.8, 0.36)], "#c8142a", 0)
        for s in (-1, 1):
            P.oval(0.5 + s * 0.165, 0.485, 0.098, 0.100, c=GOLD, o=0.014); P.oval(0.5 + s * 0.165, 0.485, 0.022, 0.082, c=INK, o=0)
            for q in (-1, 0, 1):
                P.line([(0.5 + s * 0.15, 0.645 + 0.02 * q), (0.5 + s * 0.46, 0.62 + 0.07 * q)], INK, 0.009)
        P.poly([(0.455, 0.595), (0.545, 0.595), (0.5, 0.65)], "#e02a4a", 0.010); P.poly([(0.22, 0.66), (0.36, 0.71), (0.5, 0.69), (0.64, 0.71), (0.78, 0.66), (0.71, 0.80), (0.5, 0.86), (0.29, 0.80)], "#3a0610", 0.014); P.teeth((0.26, 0.69), (0.74, 0.69), 9, 0.085, bend=0.012); P.poly([(0.575, 0.705), (0.645, 0.70), (0.612, 0.82)], GOLD, 0.010)
    elif k == 3:                                                            # slalom: the hound that ran itself to the bones
        for q in range(9):
            y = 0.10 + 0.10 * q; P.line([(0.0, y), (0.30 + 0.12 * (q % 3), y)], "#1f49c8", 0.026); P.line([(0.70 - 0.1 * (q % 2), y + 0.05), (1.0, y + 0.05)], "#1f49c8", 0.014)
        P.oval(0.52, 0.52, 0.46, 0.40, c=A, o=0.014); b = 0.036
        for pts in ([(0.30, 0.45), (0.16, 0.62), (0.03, 0.60)], [(0.33, 0.50), (0.24, 0.72), (0.12, 0.80)], [(0.66, 0.46), (0.78, 0.66), (0.93, 0.70)], [(0.62, 0.50), (0.70, 0.74), (0.83, 0.84)], [(0.27, 0.40), (0.12, 0.33), (0.03, 0.38)]):
            P.line(pts, INK, b + 0.022); P.line(pts, BONE, b)
        P.line([(0.27, 0.41), (0.42, 0.34), (0.58, 0.36), (0.70, 0.42), (0.78, 0.34)], INK, b + 0.030); P.line([(0.27, 0.41), (0.42, 0.34), (0.58, 0.36), (0.70, 0.42), (0.78, 0.34)], BONE, b + 0.006)
        for q in range(6):
            x = 0.42 + 0.052 * q; P.line([(x, 0.37), (x - 0.035, 0.47), (x + 0.0, 0.565 - 0.012 * q)], INK, 0.036); P.line([(x, 0.37), (x - 0.035, 0.47), (x + 0.0, 0.565 - 0.012 * q)], BONE, 0.018)
        P.poly([(0.72, 0.24), (0.66, 0.08), (0.80, 0.17)], BONE); P.poly([(0.72, 0.22), (0.80, 0.15), (0.99, 0.29), (0.98, 0.36), (0.84, 0.38), (0.74, 0.36)], BONE, 0.014); P.poly([(0.76, 0.39), (0.86, 0.40), (0.96, 0.43), (0.94, 0.47), (0.80, 0.46)], BONE, 0.012); P.teeth((0.84, 0.375), (0.97, 0.355), 5, 0.045, o=0.006); P.oval(0.80, 0.25, 0.034, c=INK, o=0); P.oval(0.805, 0.25, 0.013, c="#ff8a1e", o=0); P.oval(0.972, 0.305, 0.020, c=INK, o=0)
        P.poly([(0.66, 0.34), (0.76, 0.42), (0.72, 0.47), (0.62, 0.39)], "#ff8a1e", 0.010)
    elif k == 4:                                                            # gig: the singer, all mouth
        P.rays(0.5, 0.62, 22, "#7a1fb8")
        for q in range(-4, 5):
            P.poly([(0.5 + 0.055 * q - 0.05, 0.30), (0.5 + 0.105 * q, 0.01 + 0.012 * q * q), (0.5 + 0.055 * q + 0.05, 0.30)], ACID)
        P.oval(0.5, 0.60, 0.355, 0.385, c=A, o=0.018); P.oval(0.5, 0.735, 0.225, 0.205, c="#240430", o=0.016); P.oval(0.5, 0.865, 0.135, 0.070, c="#a32bd8", o=0); P.teeth((0.335, 0.60), (0.665, 0.60), 7, 0.075, bend=-0.055); P.teeth((0.36, 0.89), (0.64, 0.89), 6, -0.055, bend=0.05)
        for s in (-1, 1):
            e = (0.5 + s * 0.165, 0.405); P.line([(e[0] - 0.07, e[1] - 0.065), (e[0] + 0.07, e[1] + 0.065)], INK, 0.036); P.line([(e[0] + 0.07, e[1] - 0.065), (e[0] - 0.07, e[1] + 0.065)], INK, 0.036); P.line([(0.5 + s * 0.05, 0.325), (0.5 + s * 0.29, 0.265)], INK, 0.026); P.oval(0.5 + s * 0.35, 0.68, 0.030, c=GOLD, o=0.010)
        P.line([(0.13, 0.99), (0.30, 0.83)], INK, 0.062); P.line([(0.13, 0.99), (0.30, 0.83)], "#4c4a58", 0.040); P.oval(0.325, 0.805, 0.070, c="#d8d4e4")
        for q in range(-1, 2):
            P.line([(0.27 + 0.0, 0.805 + 0.035 * q), (0.38, 0.805 + 0.035 * q)], INK, 0.006)
    elif k == 5:                                                            # burnt: the match that laughs
        P.rays(0.5, 0.52, 16, "#4a1c10"); P.poly([(0.40, 0.80), (0.60, 0.80), (0.63, 1.02), (0.37, 1.02)], "#e8b878"); P.poly([(0.39, 0.80), (0.61, 0.80), (0.62, 0.90), (0.56, 0.86), (0.50, 0.93), (0.45, 0.86), (0.385, 0.91)], "#2a1a1a", 0)
        P.poly([(0.13, 0.72), (0.05, 0.42), (0.17, 0.52), (0.16, 0.22), (0.31, 0.37), (0.36, 0.06), (0.50, 0.26), (0.61, 0.01), (0.69, 0.33), (0.83, 0.17), (0.83, 0.48), (0.96, 0.38), (0.87, 0.72), (0.70, 0.90), (0.30, 0.90)], "#ff5a0c", 0.018)
        P.poly([(0.21, 0.72), (0.18, 0.54), (0.28, 0.58), (0.29, 0.38), (0.42, 0.45), (0.50, 0.24), (0.60, 0.43), (0.72, 0.34), (0.73, 0.56), (0.83, 0.52), (0.79, 0.72), (0.65, 0.86), (0.35, 0.86)], "#ffd23a", 0)
        P.oval(0.5, 0.655, 0.255, 0.225, c="#d0142a", o=0.018); P.poly([(0.29, 0.67), (0.71, 0.67), (0.65, 0.82), (0.5, 0.86), (0.35, 0.82)], "#2a0508", 0.012); P.teeth((0.30, 0.675), (0.70, 0.675), 8, 0.065); P.teeth((0.37, 0.835), (0.63, 0.835), 6, -0.05, bend=0.02)
        for s in (-1, 1):
            P.oval(0.5 + s * 0.105, 0.575, 0.070, 0.062, c=BONE, o=0.012); P.oval(0.5 + s * 0.09, 0.58, 0.026, c=INK, o=0); P.line([(0.5 + s * 0.02, 0.535), (0.5 + s * 0.20, 0.465)], INK, 0.030)
    elif k == 6:                                                            # the face behind the mask: drawn by the first painter, kept (cell 6 is filled from the old atlas)
        pass
    else:                                                                   # street: the oil devil
        P.rays(0.5, 0.58, 16, "#4a1f9c"); P.poly([(0.10, 0.93), (0.22, 0.86), (0.50, 0.84), (0.78, 0.86), (0.90, 0.93), (0.72, 0.985), (0.28, 0.985)], "#ff34a4", 0.012); P.poly([(0.17, 0.92), (0.30, 0.885), (0.70, 0.885), (0.83, 0.92), (0.68, 0.955), (0.32, 0.955)], "#12d0b4", 0)
        P.poly([(0.50, 0.03), (0.60, 0.24), (0.75, 0.44), (0.81, 0.62), (0.76, 0.80), (0.62, 0.90), (0.38, 0.90), (0.24, 0.80), (0.19, 0.62), (0.25, 0.44), (0.40, 0.24)], "#1a1020", 0.016)
        for s in (-1, 1):
            P.poly([(0.5 + s * 0.19, 0.37), (0.5 + s * 0.36, 0.14), (0.5 + s * 0.29, 0.52)], "#ff2a34", 0.014); P.oval(0.5 + s * 0.12, 0.53, 0.082, 0.090, c="#ffe23a", o=0); P.oval(0.5 + s * 0.10, 0.54, 0.030, c=INK, o=0); P.line([(0.5 + s * 0.03, 0.455), (0.5 + s * 0.22, 0.395)], "#ff2a34", 0.022)
        P.poly([(0.29, 0.67), (0.71, 0.67), (0.62, 0.83), (0.38, 0.83)], "#ff2a34", 0); P.teeth((0.30, 0.675), (0.70, 0.675), 8, 0.075, o=0.006); P.teeth((0.39, 0.825), (0.61, 0.825), 5, -0.055, o=0.006)
    return grime(P.out(512, 512), 500 + k, 0.80, 0.22, 0.22)


OLD_MURAL = []                                                              # the first painter's 2 x 2 atlas, set by the coat
CELL = dict(angler=0, troll=1, cat=2, hound=3, singer=4, match=5, mask=6, devil=7)


def murals(size=2048, rev=1, **_):
    a = np.zeros((1024, 2048, 3))
    for k in range(8):
        c = _big(k) if k != 6 else OLD_MURAL[0][:512, :512]
        a[(k // 4) * 512:(k // 4 + 1) * 512, (k % 4) * 512:(k % 4 + 1) * 512] = c
    return tg.out(np.clip(a, 0, 1), None, 0.85, 0.0, 1.0)


def _spill(size, seed):
    """What seven floors of paint do to a street: thrown buckets, drips, claw prints, skate marks and chalk drawings. Tileable; returns colors and a mask."""
    S = size * 3; im = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im); r = np.random.default_rng(seed); col = lambda c, a=255: tuple(int(255 * v) for v in rgb(c)) + (a,)                                       # noqa: E731
    W = [(i * S, j * S) for i in (-1, 0, 1) for j in (-1, 0, 1)]
    def poly(q, c):
        for (i, j) in W:
            d.polygon([(a * S + i, b * S + j) for a, b in q], fill=c)
    def dot(x, y, a, c, ry=None):
        for (i, j) in W:
            d.ellipse([(x - a) * S + i, (y - (ry or a)) * S + j, (x + a) * S + i, (y + (ry or a)) * S + j], fill=c)
    def line(q, c, w):
        for (i, j) in W:
            L = [(a * S + i, b * S + j) for a, b in q]; d.line(L, fill=c, width=int(w * S), joint="curve")
    pale, pink, mint, ink = col("#f4ecff"), col("#ffb4e6"), col("#b0f6ff"), col("#1a1230")
    for (x, y, R, c) in ((0.20, 0.24, 0.115, pale), (0.71, 0.62, 0.135, pink), (0.33, 0.80, 0.085, mint), (0.86, 0.13, 0.070, pale)):                                 # buckets
        n = 13; dot(x, y, R * 0.80, c)
        for k in range(n):
            a = 2 * math.pi * (k + r.uniform(-0.25, 0.25)) / n; L = R * r.uniform(0.95, 1.75); u = np.array([math.cos(a), math.sin(a)]); v = np.array([-u[1], u[0]]); o = np.array([x, y]); w0, w1 = R * r.uniform(0.20, 0.34), R * r.uniform(0.05, 0.12)
            m = o + u * (R * 0.70 + (L - R * 0.70) * 0.35); poly([tuple(o + u * R * 0.55 + v * w0), tuple(m + v * w1 * 1.1), tuple(o + u * L + v * w1), tuple(o + u * L - v * w1), tuple(m - v * w1 * 1.1), tuple(o + u * R * 0.55 - v * w0)], c); e = o + u * L; dot(e[0], e[1], w1 * 1.25, c)
            if r.random() < 0.6:
                e = o + u * (L + R * r.uniform(0.2, 0.5)); dot(e[0], e[1], w1 * r.uniform(0.5, 1.0), c)
    for k in range(70):
        dot(r.random(), r.random(), 0.0025 + 0.006 * r.random() ** 2, [pale, pink, mint][k % 3])
    for k, (off, rad) in enumerate(((0.0, 0.44), (0.030, 0.44))):                                       # skate marks
        a = np.linspace(0.2, 1.75, 24); line([(0.50 + off + rad * math.cos(v), 0.02 + rad * math.sin(v)) for v in a], ink, 0.007)
    for k in range(7):                                                                                  # something with three toes walked through the wet paint
        x, y, a = 0.50 + 0.022 * (-1) ** k + 0.05 * math.sin(k), (0.06 + k / 7.0) % 1.0, math.pi / 2 + 0.3 * math.cos(k)
        dot(x, y, 0.013, pale)
        for q in (-0.6, 0.0, 0.6):
            u = np.array([math.cos(a + q), math.sin(a + q)]); v = np.array([-u[1], u[0]]); o = np.array([x, y]); poly([tuple(o + v * 0.007), tuple(o + u * 0.040), tuple(o - v * 0.007)], pale)
    sk = [(0.115, 0.56), (0.105, 0.50), (0.135, 0.455), (0.19, 0.455), (0.22, 0.50), (0.21, 0.56), (0.185, 0.575), (0.185, 0.61), (0.14, 0.61), (0.14, 0.575), (0.115, 0.56)]; line(sk, pink, 0.008)      # chalk: a skull, a bolt, a crown
    for q in (0.142, 0.184):
        line([(q - 0.012, 0.505), (q + 0.012, 0.53)], pink, 0.007); line([(q + 0.012, 0.505), (q - 0.012, 0.53)], pink, 0.007)
    line([(0.93, 0.80), (0.89, 0.875), (0.925, 0.875), (0.895, 0.95)], mint, 0.010); line([(0.52, 0.40), (0.51, 0.34), (0.545, 0.37), (0.565, 0.33), (0.585, 0.37), (0.62, 0.34), (0.61, 0.40), (0.52, 0.40)], mint, 0.008)
    a = np.asarray(im.resize((size, size), Image.LANCZOS), np.float64) / 255.0; return a[..., :3], a[..., 3]


def asphalt(size=512, seed=26, rev=2, **_):
    """Wet tar, 9 m a tile: neutral and light enough to take the color of the spilled neon, with cracks and a patch."""
    X, Y = nz.grid(size); f = tg.n01(size, 60, 3, seed); m = tg.n01(size, 3, 5, seed + 1, warp=0.5); k = tg.n01(size, 12, 4, seed + 2); v = 0.46 * (0.78 + 0.30 * m + 0.24 * f + 0.10 * k)
    r = np.random.default_rng(seed); n = 9; c = r.uniform(0, 1, (n, 2)); c = np.concatenate([c + [i, j] for i in (-1, 0, 1) for j in (-1, 0, 1)]); wx, wy = X + 0.05 * (tg.n01(size, 9, 3, 4) - 0.5), Y + 0.05 * (tg.n01(size, 9, 3, 5) - 0.5)
    d = np.sort(np.stack([np.hypot(wx - p[0], wy - p[1]) for p in c]), 0)[:2]; crack = smooth(0.010, 0.003, d[1] - d[0]) * smooth(0.45, 0.60, k); v = v * (1 - 0.55 * crack); wet = smooth(0.52, 0.72, m); a = np.dstack([v * (1 - 0.10 * wet), v * (1 - 0.04 * wet), v * (1 + 0.22 * wet)])
    c, w = _spill(size, seed); g = tg.n01(size, 40, 3, seed + 9); w = w * smooth(0.18, 0.42, g + 0.25 * f) * (1 - 0.8 * crack) * 0.92; a = a * (1 - w[..., None]) + c * (0.80 + 0.20 * f)[..., None] * w[..., None]      # worn by tires
    return tg.out(np.clip(a, 0, 1), 0.5 * f - 0.5 * crack, 0.85 - 0.35 * wet, 0.0, 1.0)


# ================================================================================================= the sky
def sky(path, base):
    """The blue hour of the first coat, turned up: ultraviolet overhead, a hot pink seam under the clouds, and a halftone in the rain."""
    im = np.asarray(Image.open(base).convert("RGB"), np.float64) / 255.0; H, W = im.shape[:2]; lum = im @ np.array([0.3, 0.55, 0.15]); g = np.clip(lum / 0.34, 0, 1.6); e = (0.5 - (np.arange(H) + 0.5) / H) * 180.0; E = e[:, None] * np.ones((1, W)); X = np.arange(W)[None] * np.ones((H, 1)); Y = np.arange(H)[:, None] * np.ones((1, W))
    stops = [(0.0, "#0d0730"), (0.18, "#1a0f58"), (0.38, "#3a1a8c"), (0.60, "#7a2aa8"), (0.85, "#ff4a9a"), (1.15, "#ff9a5a"), (1.6, "#ffe0a0")]; t = [q for q, _ in stops]; c = np.array([rgb(q) for _, q in stops]); a = np.stack([np.interp(g, t, c[:, i]) for i in range(3)], -1)
    u, v = (X * 0.88 + Y * 0.48) / 9.0, (-X * 0.48 + Y * 0.88) / 9.0; dot = np.hypot(u % 1 - 0.5, v % 1 - 0.5) < 0.60 * np.sqrt(np.clip((g - 0.15) * smooth(1, 14, E) * smooth(62, 30, E), 0, 1)); a = np.where(dot[..., None], a * 1.28 + [0.03, 0.0, 0.03], a)
    a = np.where((E < 0)[..., None], np.maximum(im * [0.9, 0.6, 1.3], 0) * 0.9 + rgb("#1a0f58") * 0.25, a); return Image.fromarray((np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8)).save(path, quality=93)


if __name__ == "__main__":                                                  # a contact sheet to look at
    import os
    import sys
    out = sys.argv[1]; os.makedirs(out, exist_ok=True); im8 = lambda a: Image.fromarray((np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8))                                                # noqa: E731
    OLD_MURAL.append(np.ones((1024, 1024, 3)) * 0.4)
    if "decks" in sys.argv or len(sys.argv) == 2:
        s = Image.new("RGB", (4 * 516, 2 * 516))
        for k in range(7):
            s.paste(im8(deck(512, k)["albedo"]), ((k % 4) * 516, (k // 4) * 516))
        s.paste(im8(asphalt()["albedo"]), (3 * 516, 516)); s.save(os.path.join(out, "decks.png"))
    if "columns" in sys.argv or len(sys.argv) == 2:
        im8(columns()["albedo"]).save(os.path.join(out, "columns.png"))
    if "murals" in sys.argv or len(sys.argv) == 2:
        im8(murals()["albedo"]).save(os.path.join(out, "murals.png"))
    if "sky" in sys.argv or len(sys.argv) == 2:
        sky(os.path.join(out, "sky.png"), os.path.join(os.path.dirname(os.path.abspath(__file__)), "build/multistorey/sky_multistorey.jpg"))
