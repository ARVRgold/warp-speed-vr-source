"""Painted things for AMP SKY's second coat: a gig poster in four inks. The sky at the blue hour with sound rings and a moon
that is a speaker cone, one atlas (three wide pictures, six square ones, two endless bands), stage boards, a field full of heads."""
import math

import numpy as np
from PIL import Image, ImageDraw

import coatkit as ck
from coatkit import Brush, Sky, nz, rgb, smooth, tg, weather

INK, NAVY, DEEP, CYAN, ICE, CREAM = "#120e30", "#1c1a5c", "#2146d8", "#14bdf0", "#a6f0f4", "#fff0cc"
MAG, YEL, RED, PINK, PLUM = "#ff2c86", "#ffd21c", "#ff4a2a", "#ff94c2", "#8a1c8e"


# ------------------------------------------------------------------------------------------------ sky
def arm_mask(s, az, h, w, lean, kind):
    """A raised arm on the horizon: forearm, fist or horns or open hand. Returns a soft 0..1 mask."""
    x = (((s.az - az + 180) % 360) - 180); e = s.el; aa = 0.10; f = lambda d: np.clip(-d / aa + 0.5, 0, 1)  # noqa: E731

    def cap(x0, y0, x1, y1, r0, r1):
        dx, dy = x1 - x0, y1 - y0; t = np.clip(((x - x0) * dx + (e - y0) * dy) / (dx * dx + dy * dy), 0, 1); return f(np.hypot(x - x0 - t * dx, e - y0 - t * dy) - (r0 + (r1 - r0) * t))
    X, Y = lean * h, h; m = cap(0, -2, X, Y, w, w * 0.72); m = np.maximum(m, cap(X, Y + 0.3 * w, X + 0.06 * w, Y + 1.5 * w, w * 1.05, w * 1.12))
    fingers = {"fist": (), "horns": (-0.95, 0.95), "open": (-1.05, -0.38, 0.32, 1.0), "point": (0.3,), "two": (-0.55, 0.45)}[kind]
    for d in fingers:
        m = np.maximum(m, cap(X + d * w, Y + 1.8 * w, X + d * w * (1.55 if kind != "two" else 1.8), Y + (4.4 - 0.5 * abs(d)) * w, w * 0.30, w * 0.26))
    if kind in ("fist", "horns", "point", "two"):
        for d in (-0.8, -0.25, 0.3, 0.85):
            m = np.maximum(m, cap(X + d * w, Y + 1.8 * w, X + d * w, Y + 2.35 * w, w * 0.32, w * 0.32))
    return np.maximum(m, cap(X - 0.9 * w, Y + 0.6 * w, X - (2.1 if kind == "open" else 0.2) * w, Y + (2.5 if kind == "open" else 1.5) * w, w * 0.34, w * 0.28))


MOON = (8.0, 27.0, 10.5)                                            # azimuth, elevation, radius


def paint_sky(path):
    """The blue hour, printed. Everything that glows on the ground will look warmer for it."""
    s = Sky(); e = s.el; g = s.angle(*MOON[:2]); R = MOON[2]
    s.c = s.ramp([(-90, "#0c0a30"), (-2, "#16124a"), (-0.4, "#fff3c4"), (3, "#e2fbe0"), (8, "#8deef0"), (16, "#2fcdf2"), (27, "#1598f0"), (41, "#2258e0"), (57, "#2a2cae"), (74, "#1d1672"), (90, "#130c4c")])
    # sound: rings that leave the moon, thick near it, thinner with every beat
    for k in range(13):
        r0 = R + 5.5 + 9.6 * k + 0.12 * k * k; w = 2.5 - 0.10 * k; band = np.clip((w - np.abs(g - r0)) / 0.10 + 0.5, 0, 1); ink = ICE if k % 2 else "#5ee0ff"
        tone = 0.62 * (1 - k / 15.0) * smooth(-2, 10, e) * (1 - 0.45 * smooth(50, 90, e)); s.paint(ink, band * s.halftone(np.full_like(g, 1.0) * tone, 1.15) * 0.85); s.paint(ink, 0.75 * np.clip((0.22 - np.abs(g - r0 - w)) / 0.10 + 0.5, 0, 1) * smooth(4, 14, e) * (1 - k / 14.0))
    # stars cut out of the paper, high up
    r = np.random.default_rng(8)
    for _ in range(120):
        az, el = r.uniform(0, 360), np.degrees(np.arcsin(r.uniform(0.62, 0.99))); u = np.abs((((s.az - az + 180) % 360) - 180) * np.cos(np.radians(e))); v = np.abs(e - el); z = r.choice([0.5, 0.7, 1.15], p=[0.55, 0.3, 0.15]); s.paint(CREAM if r.random() < 0.75 else PINK, np.clip((z ** 0.5 - u ** 0.5 - v ** 0.5) / 0.10 + 0.5, 0, 1) * smooth(36, 44, e))
    # the moon is a loudspeaker
    rim = lambda q, aa=0.12: np.clip((q - g) / aa + 0.5, 0, 1)  # noqa: E731
    s.paint(INK, rim(R + 0.9)); s.paint(CREAM, rim(R)); s.paint(INK, rim(R - 1.5)); s.paint(YEL, rim(R - 1.9)); a = np.degrees(np.arctan2((((s.az - MOON[0] + 180) % 360) - 180) * math.cos(math.radians(MOON[1])), e - MOON[1]))
    s.paint("#ff9a1c", rim(R - 1.9) * s.halftone(0.75 * smooth(3.0, R - 1.5, g), 0.75)); s.paint(INK, rim(R - 1.9) * np.clip((0.10 - np.abs(np.mod(g, 1.75) - 0.9)) / 0.08 + 0.5, 0, 1)); s.paint(INK, rim(3.9)); s.paint(MAG, rim(3.5)); s.paint(PINK, rim(3.5) * np.clip((1.3 - np.hypot(g - 1.9, ((a - 45 + 180) % 360 - 180) * 0.03)) / 0.12 + 0.5, 0, 1)); s.paint(INK, rim(0.9))
    for k in range(8):
        b = k * 45 + 22.5; d = np.hypot(g - (R - 0.72), (((a - b + 180) % 360) - 180) * math.radians(1) * (R - 0.72)); s.paint(INK, np.clip((0.42 - d) / 0.1 + 0.5, 0, 1))
    # clouds: hot magenta, lit cream from below, printed a little out of register
    for k, (base, h, dark, mid, lit, seed) in enumerate(((34.0, 8.0, "#5a1ca8", "#c22aa8", "#ff6ab0", 11), (22.0, 8.5, "#a01c9c", MAG, "#ffb0b8", 12), (11.5, 5.5, "#e02a86", "#ff5c8e", CREAM, 13))):
        rr = np.random.default_rng(seed); lo = np.full_like(s.az, 99.0); hi = np.full_like(s.az, -99.0); n = 26 + 8 * k
        for i in range(n):
            a0 = (i + rr.uniform(0, 1)) / n * 360; rad = rr.uniform(5, 13) * (1 - 0.18 * k)
            if math.sin(math.radians(a0) * 3 + seed) + 0.8 * math.sin(math.radians(a0) * 5 + 2.0 * seed) > (0.35, 0.45, 0.6)[k] or abs((a0 - MOON[0] + 180) % 360 - 180) < R + 5 + rad:   # whole lumps are missing, never half ones
                continue
            d = ((s.az - a0 + 180) % 360) - 180; c = np.sqrt(np.clip(1 - (d / rad) ** 2, 0, 1)); on = np.abs(d) < rad; amp = rr.uniform(0.35, 1.0); y0 = base + rr.uniform(-1.2, 1.2); hi = np.where(on, np.maximum(hi, y0 + h * 0.55 * c * amp), hi); lo = np.where(on, np.minimum(lo, y0 - h * 0.16 * c * amp), lo)
        t = (e - lo) / np.maximum(hi - lo, 0.5); m = np.clip((e - lo) / 0.12 + 0.5, 0, 1) * np.clip((hi - e) / 0.12 + 0.5, 0, 1)
        s.paint(mid, m); s.paint(dark, m * s.halftone(0.95 * smooth(0.35, 1.0, t), 1.25 - 0.15 * k)); s.paint(lit, m * s.halftone(0.95 * smooth(0.42, 0.0, t), 1.0 - 0.1 * k)); s.paint(lit, m * np.clip((0.34 - (e - lo)) / 0.1, 0, 1)); s.paint(INK if k == 9 else dark, m * np.clip((0.24 - (hi - e)) / 0.08, 0, 1))
    # the ones at the back: three rows of arms on the horizon
    rr = np.random.default_rng(4)
    for row, (n, h0, h1, w, col, dot) in enumerate(((46, 9.0, 17.0, 0.95, "#e8307e", "#ff7fae"), (40, 6.0, 13.0, 1.15, "#6a2ac0", "#a04ae0"), (34, 3.0, 9.0, 1.35, "#1d1766", "#3436a8"))):
        m = np.zeros_like(s.az)
        for i in range(n):
            m = np.maximum(m, arm_mask(s, (i + rr.uniform(0.1, 0.9)) / n * 360, rr.uniform(h0, h1), w * rr.uniform(0.85, 1.2), rr.uniform(-0.22, 0.22), rr.choice(["fist", "horns", "open", "open", "point", "two"])))
        q = np.pad(m, ((2, 2), (0, 0)), mode="edge"); q = np.concatenate([q[:, -2:], q, q[:, :2]], 1)                    # arms a finger wide have no room for dots: soft edge, smooth fade
        m = sum(w1 * w2 * q[2 + i:q.shape[0] - 2 + i, 2 + j:q.shape[1] - 2 + j] for i, w1 in ((-1, 0.22), (0, 0.56), (1, 0.22)) for j, w2 in ((-1, 0.22), (0, 0.56), (1, 0.22)))
        s.paint(col, m); s.paint(dot, m * (0.95 * smooth(h1 + 3, 1.0, e) if row < 2 else 0.8 * smooth(5, 13, e)))
    low = s.ramp([(-90, "#15104a"), (-30, "#1d1766"), (-12, "#2c2298"), (-4, "#4a3cc8"), (0, "#7a5cf0")]); s.paint(low, (e < 0.0) * 1.0); s.paint(MAG, (e < 0) * s.halftone(0.42 * smooth(-16, -1, e), 0.9)); s.paint(YEL, (e < 0) * s.halftone(0.10 * smooth(-10, -1, e), 1.7)); s.save(path)


# ------------------------------------------------------------------------------------------------ the atlas: three inks and black, badly registered
class Print(Brush):
    """Brush whose y also counts in widths; the color plates sit a little off the ink plate."""
    off = (0.0045, 0.0035)

    def P(self, pts):
        return [(float(x) * self.w, float(y) * self.w) for x, y in pts]

    def poly(self, pts, fill, ink=None, w=0.006, rnd=False):
        pts = self.round(pts) if rnd else pts
        if ink is not None:
            q = [(x + self.off[0], y + self.off[1]) for x, y in pts]; self.d.polygon(self.P(q), fill=self.col(fill)); p = self.P(pts); self.d.line(p + p[:2], fill=self.col(ink), width=max(1, int(w * self.w)), joint="curve")
        else:
            self.d.polygon(self.P(pts), fill=self.col(fill))

    def disc(self, x, y, r, fill, ink=None, w=0.006, ry=None):
        X, Y, R, S = x * self.w, y * self.w, r * self.w, (ry or r) * self.w; a, b = (self.off[0] * self.w, self.off[1] * self.w) if ink is not None else (0, 0); self.d.ellipse([X - R + a, Y - S + b, X + R + a, Y + S + b], fill=self.col(fill))
        if ink is not None:
            self.d.ellipse([X - R, Y - S, X + R, Y + S], outline=self.col(ink), width=max(1, int(w * self.w)))

    def burst(self, cx, cy, n, a, c, r=1.6, phase=0.0, wob=0.0, seed=1):
        rr = np.random.default_rng(seed)
        for k in range(n):
            t0, t1 = 2 * math.pi * (k + phase + wob * rr.uniform(-1, 1)) / n, 2 * math.pi * (k + phase + 0.5) / n; self.poly([(cx, cy), (cx + r * math.cos(t0), cy + r * math.sin(t0)), (cx + r * math.cos(t1), cy + r * math.sin(t1))], a if k % 2 else c)

    def star(self, x, y, r, col, n=8, k=0.42, ink=None, turn=0.0, w=0.006):
        self.poly([(x + (r if i % 2 == 0 else r * k) * math.cos(math.pi * i / n + turn), y + (r if i % 2 == 0 else r * k) * math.sin(math.pi * i / n + turn)) for i in range(2 * n)], col, ink, w)

    def bone(self, p0, p1, w=0.02, col=CREAM):
        p0, p1 = np.array(p0, float), np.array(p1, float); d = p1 - p0; n = np.array([-d[1], d[0]]) / max(np.linalg.norm(d), 1e-6) * w * 0.55
        for c, k in ((INK, 1.7), (col, 1.0)):
            self.line([p0, p1], c, w * k)
            for p in (p0, p1):
                for s in (-1, 1):
                    self.disc(*(p + s * n), w * 0.70 * k ** 0.6, c)

    def zig(self, x0, x1, y, h, n, col, ink=None, w=0.006):
        """A row of teeth hanging from y (h > 0 down)."""
        for i in range(n):
            a, b = x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n; self.poly([(a, y), (b, y), ((a + b) / 2, y + h)], col, ink, w)


def eye(b, x, y, r, iris=CYAN, look=(0.0, 0.0), lid=None, tilt=0.0):
    b.disc(x, y, r, CREAM, INK, 0.012); b.disc(x + look[0] * r, y + look[1] * r, r * 0.58, iris, INK, 0.008); b.disc(x + look[0] * r, y + look[1] * r, r * 0.28, INK); b.disc(x + look[0] * r - 0.18 * r, y + look[1] * r - 0.2 * r, r * 0.12, CREAM)
    if lid is not None:
        t = np.linspace(math.pi, 2 * math.pi, 14); c, q = math.cos(tilt), math.sin(tilt); pts = [(1.06 * r * math.cos(a), 1.06 * r * math.sin(a)) for a in t] + [(1.1 * r, 0.0), (-1.1 * r, 0.0)]; b.poly([(x + u * c - v * q, y + u * q + v * c - r * 0.25) for u, v in pts], lid, INK, 0.010)


def skull(b, cx, cy, s, gape=0.0, eyes=YEL):
    P = lambda pts: [(cx + x * s, cy + y * s) for x, y in pts]  # noqa: E731
    b.poly(P([(-0.25, 0.20 + gape), (0.25, 0.20 + gape), (0.23, 0.46 + gape), (0.12, 0.53 + gape), (-0.12, 0.53 + gape), (-0.23, 0.46 + gape)]), CREAM, INK, 0.030 * s, True)
    if gape:
        b.poly(P([(-0.24, 0.16), (0.24, 0.16), (0.20, 0.30 + gape), (-0.20, 0.30 + gape)]), INK)
    b.poly(P([(-0.50, -0.12), (-0.44, -0.46), (0.0, -0.66), (0.44, -0.46), (0.50, -0.12), (0.36, 0.10), (0.27, 0.23), (-0.27, 0.23), (-0.36, 0.10)]), CREAM, INK, 0.032 * s, True)
    for e in (-1, 1):
        b.disc(cx + e * 0.215 * s, cy - 0.10 * s, 0.150 * s, INK); b.disc(cx + e * 0.215 * s, cy - 0.10 * s, 0.075 * s, eyes)
    b.poly(P([(0, 0.0), (0.055, 0.115), (-0.055, 0.115)]), INK)
    for k in range(6):
        x = -0.20 + 0.08 * k; b.line(P([(x, 0.15), (x, 0.24)]), INK, 0.016 * s); b.line(P([(x, 0.25 + gape), (x, 0.33 + gape)]), INK, 0.016 * s)


def m_choir(w, h):
    """Three singers, one note, none of them on it."""
    b = Print(w, h, DEEP); b.burst(0.5, 0.60, 34, DEEP, CYAN, wob=0.2)
    b.dots(lambda x, y: 0.55 * smooth(0.45, 1.0, y), NAVY, 0.018)
    for k, (x, skin, hair, H, s) in enumerate(((0.19, YEL, MAG, 0.20, 0.92), (0.81, PINK, CYAN, 0.20, 0.92), (0.50, CREAM, RED, 0.225, 1.12))):
        y = 0.30 + 0.01 * k; n = 9 if k == 2 else 7
        for i in range(n):                                          # hair like a fan of knives
            a = math.radians(-90 + (i - (n - 1) / 2) * (13 if k == 2 else 19)); L = (H + (0.02 if i % 2 else 0.0)) * s; b.poly([(x + 0.085 * s * math.cos(a - 0.22), y - 0.03 + 0.12 * s * math.sin(a - 0.22)), (x + L * math.cos(a), y - 0.02 + L * math.sin(a)), (x + 0.085 * s * math.cos(a + 0.22), y - 0.03 + 0.12 * s * math.sin(a + 0.22))], hair, INK, 0.008)
        for e in (-1, 1):
            b.disc(x + e * 0.118 * s, y - 0.02, 0.026 * s, skin, INK, 0.008); b.star(x + e * 0.128 * s, y + 0.022, 0.016 * s, CREAM, 5, 0.5, INK, 0.3, 0.004)
        b.poly([(x + u * s, y + v * s) for u, v in ((-0.115, -0.05), (-0.085, -0.125), (0.0, -0.15), (0.085, -0.125), (0.115, -0.05), (0.105, 0.07), (0.07, 0.17), (0.0, 0.205), (-0.07, 0.17), (-0.105, 0.07))], skin, INK, 0.011, True)
        b.poly([(x + u * s, y + v * s) for u, v in ((-0.062, 0.02), (0.0, -0.012), (0.062, 0.02), (0.070, 0.09), (0.045, 0.165), (0.0, 0.18), (-0.045, 0.165), (-0.070, 0.09))], INK, None, 0, True); b.poly([(x + u * s, y + v * s) for u, v in ((-0.045, 0.14), (0.0, 0.105), (0.045, 0.14), (0.02, 0.172), (-0.02, 0.172))], RED if k != 2 else MAG, None, 0, True)
        for i in range(5):
            b.poly([(x + (-0.050 + 0.020 * i) * s, y + 0.010 * s), (x + (-0.034 + 0.020 * i) * s, y + 0.010 * s), (x + (-0.036 + 0.020 * i) * s, y + 0.038 * s), (x + (-0.048 + 0.020 * i) * s, y + 0.038 * s)], CREAM)
        for e in (-1, 1):                                           # eyes screwed shut
            b.line([(x + e * 0.080 * s, y - 0.085 * s), (x + e * 0.030 * s, y - 0.060 * s), (x + e * 0.080 * s, y - 0.040 * s)], INK, 0.013 * s)
    b.line([(0.268, 0.29), (0.300, 0.34), (0.285, 0.36), (0.262, 0.32)], CREAM, 0.006); return b


def m_strings(w, h):
    """He has been dead for years and still does not tune."""
    b = Print(w, h, MAG); b.burst(0.42, 0.27, 30, MAG, "#ff5a9c", wob=0.25, seed=2); b.dots(lambda x, y: 0.5 * smooth(0.5, 0.0, y), PLUM, 0.018)
    b.poly([(-0.02, 0.09), (1.02, 0.05), (1.02, 0.47), (-0.02, 0.43)], INK)
    for k in range(6):                                              # frets
        x = 0.07 + 0.175 * k; b.line([(x, 0.075), (x, 0.445)], "#4a40a0", 0.012); b.disc(x + 0.087, 0.255, 0.014, YEL)
    t = np.linspace(-0.02, 1.02, 90)
    for k in range(6):
        y = 0.115 + 0.055 * k; amp = 0.011 * (k in (2, 3)) + 0.002; b.line([(x, y + (y - 0.25) * 0.1 * x + amp * math.sin(x * 42 + k) * math.exp(-((x - 0.42) / 0.30) ** 2)) for x in t], (ICE, CREAM, YEL, CREAM, ICE, CREAM)[k], 0.0055 + 0.0012 * k)
    for x, y, r, c in ((0.30, 0.22, 0.10, YEL), (0.30, 0.22, 0.062, CREAM)):
        b.star(x, y, r, c, 9, 0.45, INK, 0.2, 0.007)
    b.poly([(0.285, 0.150), (0.405, 0.175), (0.310, 0.275)], CYAN, INK, 0.010, True)
    wrist = (0.80, 0.16); b.bone((1.06, 0.02), (0.80, 0.135), 0.036); b.bone((1.06, 0.10), (0.815, 0.185), 0.030)
    for k, (a, c, d) in enumerate((((0.665, 0.120), (0.520, 0.105), (0.385, 0.175)), ((0.660, 0.165), (0.505, 0.180), (0.400, 0.235)), ((0.670, 0.212), (0.530, 0.255), (0.455, 0.330)), ((0.695, 0.250), (0.600, 0.320), (0.545, 0.395)))):
        b.bone(wrist, a, 0.024); b.bone(a, c, 0.025); b.bone(c, d, 0.021)
    b.bone((0.77, 0.12), (0.640, 0.045), 0.024); b.bone((0.640, 0.045), (0.505, 0.050), 0.022); b.disc(0.80, 0.16, 0.034, CREAM, INK, 0.010)
    for k in range(5):
        b.poly([(0.862 + 0.022 * k, 0.052 - 0.010 * k), (0.878 + 0.022 * k, 0.045 - 0.010 * k), (0.880 + 0.026 * k, 0.000 - 0.010 * k)], YEL, INK, 0.005)
    return b


def m_tape(w, h):
    """The tape that ate the band."""
    b = Print(w, h, CYAN); b.dots(lambda x, y: 0.75 * smooth(0.9, 0.1, y), "#6fe4ff", 0.024); b.dots(lambda x, y: 0.6 * smooth(0.55, 1.0, y), DEEP, 0.020)
    body = [(0.17, 0.055), (0.83, 0.055), (0.865, 0.085), (0.865, 0.385), (0.83, 0.415), (0.17, 0.415), (0.135, 0.385), (0.135, 0.085)]; b.poly([(x + 0.016, y + 0.018) for x, y in body], INK); b.poly(body, YEL, INK, 0.014); b.poly([(0.185, 0.085), (0.815, 0.085), (0.815, 0.290), (0.185, 0.290)], CREAM, INK, 0.008)
    for k, c in enumerate((MAG, RED, CYAN)):
        b.poly([(0.185, 0.100 + 0.014 * k), (0.815, 0.100 + 0.014 * k), (0.815, 0.109 + 0.014 * k), (0.185, 0.109 + 0.014 * k)], c)
    b.poly([(0.27, 0.155), (0.73, 0.155), (0.755, 0.180), (0.755, 0.250), (0.73, 0.275), (0.27, 0.275), (0.245, 0.250), (0.245, 0.180)], INK)
    for x, lk in ((0.345, (0.25, 0.2)), (0.655, (-0.25, 0.2))):
        b.star(x, 0.215, 0.090, CREAM, 12, 0.86, INK, 0.0, 0.010); eye(b, x, 0.215, 0.066, MAG, lk)
    for e in (-1, 1):
        b.poly([(0.5 + e * 0.235, 0.110), (0.5 + e * 0.075, 0.150), (0.5 + e * 0.070, 0.172), (0.5 + e * 0.235, 0.140)], INK)
    b.poly([(0.27, 0.415), (0.31, 0.310), (0.69, 0.310), (0.73, 0.415)], INK); b.zig(0.315, 0.685, 0.312, 0.045, 9, CREAM, INK, 0.005); b.zig(0.285, 0.715, 0.415, -0.040, 10, CREAM, INK, 0.005)
    p = np.array(ck.spline([(0.50, 0.375, 0), (0.47, 0.445, 0), (0.33, 0.465, 0), (0.19, 0.448, 0), (0.07, 0.40, 0), (0.05, 0.26, 0), (0.10, 0.13, 0), (0.03, 0.02, 0)], 0.01))[:, :2]
    for c, ww in ((INK, 0.050), (MAG, 0.034), (PINK, 0.008)):
        b.line([tuple(v) for v in p], c, ww)
    p[:, 0] = 1 - p[:, 0]
    for c, ww in ((INK, 0.050), (MAG, 0.034), (PINK, 0.008)):
        b.line([tuple(v) for v in p[14:]], c, ww)
    for x, y in ((0.155, 0.075), (0.845, 0.075), (0.155, 0.395), (0.845, 0.395)):
        b.disc(x, y, 0.012, CREAM, INK, 0.005)
    return b


def s_skull(w, h):
    b = Print(w, h, YEL); b.burst(0.5, 0.52, 24, YEL, "#ffb41c", wob=0.15); n = 9
    for i in range(n):
        a = math.radians(-90 + (i - 4) * 15); L = 0.52 - 0.012 * abs(i - 4); b.poly([(0.5 + 0.20 * math.cos(a - 0.17), 0.46 + 0.24 * math.sin(a - 0.17)), (0.5 + L * math.cos(a), 0.50 + L * math.sin(a)), (0.5 + 0.20 * math.cos(a + 0.17), 0.46 + 0.24 * math.sin(a + 0.17))], MAG if i % 2 else RED, INK, 0.014)
    skull(b, 0.5, 0.56, 0.60, 0.10, CYAN); t = np.linspace(math.pi * 1.08, math.pi * 1.92, 24); b.line([(0.5 + 0.345 * math.cos(a), 0.52 + 0.36 * math.sin(a)) for a in t], INK, 0.062); b.line([(0.5 + 0.345 * math.cos(a), 0.52 + 0.36 * math.sin(a)) for a in t], CYAN, 0.034)
    for e in (-1, 1):
        b.poly([(0.5 + e * u, v) for u, v in ((0.285, 0.38), (0.40, 0.36), (0.445, 0.50), (0.40, 0.65), (0.285, 0.63))], CYAN, INK, 0.018, True); b.disc(0.5 + e * 0.365, 0.505, 0.050, DEEP, INK, 0.010)
    return b


def s_cone(w, h):
    """The speaker looks back."""
    b = Print(w, h, RED); b.dots(lambda x, y: 0.6 * smooth(0.4, 1.0, y), MAG, 0.040)
    for r, c in ((0.46, INK), (0.43, CREAM), (0.375, INK), (0.36, YEL)):
        b.disc(0.5, 0.46, r, c)
    for k in range(30):
        a = 2 * math.pi * k / 30; b.poly([(0.5 + 0.355 * math.cos(a), 0.46 + 0.355 * math.sin(a)), (0.5 + 0.355 * math.cos(a + 0.105), 0.46 + 0.355 * math.sin(a + 0.105)), (0.5 + 0.17 * math.cos(a + 0.05), 0.46 + 0.17 * math.sin(a + 0.05))], "#ff8a1c")
    for k in range(8):
        a = 2 * math.pi * (k + 0.5) / 8; b.disc(0.5 + 0.403 * math.cos(a), 0.46 + 0.403 * math.sin(a), 0.017, INK)
    b.disc(0.5, 0.46, 0.205, CREAM, INK, 0.016); b.disc(0.52, 0.47, 0.130, CYAN, INK, 0.014); b.disc(0.52, 0.47, 0.066, INK); b.disc(0.485, 0.43, 0.030, CREAM); b.poly([(0.27, 0.42), (0.33, 0.27), (0.50, 0.215), (0.67, 0.27), (0.73, 0.42), (0.50, 0.335)], "#d8341c", INK, 0.018, True)
    b.poly([(-0.02, 0.86), (1.02, 0.86), (1.02, 1.02), (-0.02, 1.02)], INK); b.zig(-0.02, 1.02, 0.86, 0.10, 10, CREAM, INK, 0.010); return b


def s_tube(w, h):
    """Something is still warm in there."""
    b = Print(w, h, PLUM); b.burst(0.5, 0.42, 20, PLUM, "#a82ca4", wob=0.1); b.disc(0.5, 0.42, 0.40, MAG); b.dots(lambda x, y: 0.75 * smooth(0.24, 0.44, math.hypot(x - 0.5, y - 0.42)) * (math.hypot(x - 0.5, y - 0.42) < 0.47), PLUM, 0.032)
    glass = [(0.30, 0.76), (0.265, 0.50), (0.27, 0.28), (0.36, 0.12), (0.46, 0.075), (0.50, 0.035), (0.54, 0.075), (0.64, 0.12), (0.73, 0.28), (0.735, 0.50), (0.70, 0.76)]; b.poly(glass, YEL, INK, 0.020, True)
    gh = [(0.36, 0.66), (0.345, 0.42), (0.40, 0.25), (0.50, 0.19), (0.60, 0.25), (0.655, 0.42), (0.64, 0.66), (0.585, 0.60), (0.53, 0.67), (0.47, 0.60), (0.415, 0.67)]; b.poly(gh, CREAM, RED, 0.018, True)
    for e in (-1, 1):
        b.disc(0.5 + e * 0.066, 0.36, 0.040, INK, None, 0, 0.058); b.disc(0.5 + e * 0.060, 0.345, 0.012, CREAM); b.line([(0.5 + e * 0.17, 0.70), (0.5 + e * 0.215, 0.46), (0.5 + e * 0.17, 0.27)], RED, 0.012)
    b.disc(0.5, 0.49, 0.042, INK, None, 0, 0.060); b.line([(0.315, 0.52), (0.305, 0.34), (0.375, 0.19)], CREAM, 0.022)
    b.poly([(0.26, 0.74), (0.74, 0.74), (0.72, 0.87), (0.28, 0.87)], INK, INK, 0.02); b.poly([(0.28, 0.775), (0.72, 0.775), (0.715, 0.80), (0.285, 0.80)], CYAN)
    for k in range(5):
        b.line([(0.33 + 0.085 * k, 0.86), (0.33 + 0.085 * k, 0.955)], INK, 0.034); b.line([(0.33 + 0.085 * k, 0.87), (0.33 + 0.085 * k, 0.945)], CREAM, 0.015)
    return b


def s_cat(w, h):
    """Third floor, no windows, four in the morning."""
    b = Print(w, h, CYAN); b.burst(0.5, 0.70, 22, CYAN, "#58dcfa", wob=0.2); b.disc(0.78, 0.20, 0.13, YEL, INK, 0.012)
    b.poly([(0.10, 1.02), (0.16, 0.80), (0.30, 0.72), (0.70, 0.72), (0.84, 0.80), (0.90, 1.02)], INK)
    for e in (-1, 1):
        b.poly([(0.5 + e * u, v) for u, v in ((0.12, 0.27), (0.31, 0.055), (0.345, 0.42))], INK, INK, 0.02); b.poly([(0.5 + e * u, v) for u, v in ((0.19, 0.27), (0.285, 0.145), (0.305, 0.36))], MAG)
    b.poly([(0.15, 0.50), (0.20, 0.32), (0.36, 0.235), (0.64, 0.235), (0.80, 0.32), (0.85, 0.50), (0.76, 0.75), (0.62, 0.88), (0.38, 0.88), (0.24, 0.75)], NAVY, INK, 0.022, True)
    for e in (-1, 1):
        b.poly([(0.5 + e * u, v) for u, v in ((0.055, 0.46), (0.13, 0.335), (0.265, 0.345), (0.275, 0.43), (0.17, 0.49))], YEL, INK, 0.014, True); b.poly([(0.5 + e * (0.165 + 0.016 * math.cos(a)), 0.415 + 0.055 * math.sin(a)) for a in np.linspace(0, 6.28, 12)], INK)
        for k in range(3):
            b.line([(0.5 + e * 0.20, 0.575 + 0.022 * k), (0.5 + e * 0.47, 0.525 + 0.055 * k)], CREAM, 0.009)
    b.poly([(0.33, 0.56), (0.50, 0.50), (0.67, 0.56), (0.655, 0.72), (0.58, 0.83), (0.42, 0.83), (0.345, 0.72)], INK, None, 0, True); b.poly([(0.39, 0.76), (0.50, 0.66), (0.61, 0.76), (0.55, 0.825), (0.45, 0.825)], MAG, None, 0, True)
    for x in (0.395, 0.605):
        b.poly([(x - 0.028, 0.555), (x + 0.028, 0.555), (x, 0.665)], CREAM)
    b.poly([(0.46, 0.485), (0.54, 0.485), (0.50, 0.535)], MAG, INK, 0.010); b.line([(0.195, 0.10), (0.255, 0.20), (0.235, 0.215), (0.178, 0.12)], CREAM, 0.013); b.line([(0.70, 0.27), (0.62, 0.36)], PINK, 0.012)
    for k in range(3):
        b.line([(0.675 + 0.02 * k - 0.012, 0.30 - 0.022 * k + 0.018 - 0.012), (0.675 + 0.02 * k - 0.055 + 0.055, 0.30 - 0.022 * k + 0.045)], PINK, 0.009)
    return b


def s_heart(w, h):
    """Plugged in."""
    b = Print(w, h, DEEP); b.dots(lambda x, y: 0.6 * smooth(1.0, 0.2, y), NAVY, 0.036); rr = np.random.default_rng(3)
    for c, k in ((RED, 1.0), (YEL, 0.72)):
        pts = [(0.12, 0.62)] + [(0.10 + 0.80 * (i + 0.5 * (j == 1) + 0.25) / 7, (0.10 if j else 0.36) + (0.04 * rr.uniform(-1, 1)) + (1 - k) * 0.35) for i in range(7) for j in (0, 1)] + [(0.90, 0.62), (0.5, 0.80)]; b.poly(pts, c, INK, 0.014)
    t = np.linspace(0, 2 * math.pi, 60); X, Y = 0.5 + 0.0235 * 16 * np.sin(t) ** 3 * 0.92, 0.545 - 0.0235 * (13 * np.cos(t) - 5 * np.cos(2 * t) - 2 * np.cos(3 * t) - np.cos(4 * t)) * 0.92; b.poly(list(zip(X, Y)), MAG, INK, 0.024)
    b.poly([(0.245, 0.45), (0.28, 0.345), (0.36, 0.315), (0.30, 0.40), (0.285, 0.50)], PINK, None, 0, True)
    b.line([(0.50, 0.42), (0.455, 0.52), (0.535, 0.60), (0.485, 0.70)], INK, 0.018)
    for x, y in ((0.478, 0.47), (0.495, 0.56), (0.510, 0.65)):
        b.line([(x - 0.05, y - 0.012), (x + 0.05, y + 0.012)], INK, 0.013)
    p = np.array(ck.spline([(0.79, 0.28, 0), (0.90, 0.17, 0), (0.95, 0.30, 0), (0.90, 0.55, 0), (0.94, 0.78, 0), (0.75, 0.93, 0), (0.50, 0.90, 0), (0.30, 0.955, 0), (0.05, 0.88, 0), (-0.03, 0.93, 0)], 0.01))[:, :2]; b.line([tuple(v) for v in p], INK, 0.052); b.line([tuple(v) for v in p], YEL, 0.026)
    b.line([(0.62, 0.45), (0.70, 0.37)], INK, 0.046); b.line([(0.62, 0.45), (0.70, 0.37)], CREAM, 0.024); b.line([(0.70, 0.37), (0.80, 0.27)], INK, 0.100); b.line([(0.71, 0.36), (0.79, 0.28)], CYAN, 0.066); return b


def s_bat(w, h):
    b = Print(w, h, MAG); b.disc(0.5, 0.42, 0.36, YEL); b.dots(lambda x, y: 0.7 * smooth(0.18, 0.40, math.hypot(x - 0.5, y - 0.42)) * (math.hypot(x - 0.5, y - 0.42) < 0.35), "#ff9a1c", 0.034)
    for e in (-1, 1):
        b.poly([(0.5 + e * u, v) for u, v in ((0.05, 0.44), (0.16, 0.30), (0.30, 0.20), (0.36, 0.14), (0.40, 0.25), (0.485, 0.42), (0.47, 0.60), (0.40, 0.50), (0.335, 0.62), (0.265, 0.53), (0.20, 0.69), (0.135, 0.60), (0.06, 0.70))], INK, INK, 0.012); b.line([(0.5 + e * 0.10, 0.44), (0.5 + e * 0.355, 0.175)], DEEP, 0.012)
        for x, y in ((0.40, 0.48), (0.265, 0.51), (0.135, 0.58)):
            b.line([(0.5 + e * 0.345, 0.20), (0.5 + e * x, y)], DEEP, 0.010)
        b.poly([(0.5 + e * u, v) for u, v in ((0.03, 0.31), (0.115, 0.16), (0.135, 0.36))], INK, INK, 0.012); b.poly([(0.5 + e * u, v) for u, v in ((0.070, 0.30), (0.105, 0.225), (0.115, 0.33))], MAG)
    b.poly([(0.36, 0.46), (0.40, 0.32), (0.50, 0.28), (0.60, 0.32), (0.64, 0.46), (0.60, 0.66), (0.50, 0.77), (0.40, 0.66)], NAVY, INK, 0.018, True)
    for e in (-1, 1):
        eye(b, 0.5 + e * 0.063, 0.415, 0.050, CYAN, (-0.2 * e, 0.2))
    b.poly([(0.425, 0.52), (0.575, 0.52), (0.55, 0.60), (0.45, 0.60)], INK, None, 0, True)
    for x in (0.46, 0.54):
        b.poly([(x - 0.018, 0.522), (x + 0.018, 0.522), (x, 0.585)], CREAM)
    for e in (-1, 1):                                               # it brought its own sticks
        b.line([(0.5 - e * 0.32, 0.93), (0.5 + e * 0.26, 0.76)], INK, 0.046); b.line([(0.5 - e * 0.32, 0.93), (0.5 + e * 0.26, 0.76)], CREAM, 0.026); b.disc(0.5 + e * 0.28, 0.752, 0.028, CREAM, INK, 0.010)
    return b


def b_crowd(w, h):
    """The front row. Endless: the left edge meets the right one."""
    b = Print(w, h, YEL); H = h / w; b.dots(lambda x, y: 0.7 * smooth(0.0, 0.8, y), RED, 0.0085); r = np.random.default_rng(6); n = 22; cols = (MAG, CYAN, CREAM, RED, "#7a3cf0", ICE)

    def at(x, f):
        for d in (-1, 0, 1):
            if -0.08 < x + d < 1.08:
                f(x + d)
    for i in range(n):
        x = (i + 0.5) / n + r.uniform(-0.008, 0.008); y = r.uniform(0.022, 0.050); c = cols[r.integers(6)]; k = r.integers(3); ln = r.uniform(-0.012, 0.012)

        def arm(u):
            b.line([(u, H + 0.01), (u + ln, y + 0.018)], INK, 0.0150); b.line([(u, H + 0.01), (u + ln, y + 0.018)], c, 0.0100); b.disc(u + ln, y + 0.012, 0.0085, c, INK, 0.0022)
            for q in ((-1, 1) if k == 0 else (-1.1, -0.35, 0.35, 1.1) if k == 1 else ()):
                b.line([(u + ln + q * 0.0060, y + 0.008), (u + ln + q * 0.0085, y - 0.012)], INK, 0.0062); b.line([(u + ln + q * 0.0060, y + 0.008), (u + ln + q * 0.0085, y - 0.012)], c, 0.0034)
        at(x, arm)
    for i in range(18):
        x = (i + 0.2) / 18 + r.uniform(-0.006, 0.006); y = H - r.uniform(0.028, 0.040); c = cols[(i * 5 + 1) % 6]; kind = i % 4; hair = cols[(i * 3 + 2) % 6]

        def head(u):
            if kind == 0:
                for j in range(5):
                    a = math.radians(-90 + (j - 2) * 20); b.poly([(u + 0.011 * math.cos(a - 0.3), y + 0.011 * math.sin(a - 0.3)), (u + 0.036 * math.cos(a), y + 0.036 * math.sin(a)), (u + 0.011 * math.cos(a + 0.3), y + 0.011 * math.sin(a + 0.3))], hair, INK, 0.0018)
            elif kind == 1:
                b.disc(u, y - 0.004, 0.0225, hair, INK, 0.0022)
            b.poly([(u - 0.026, H + 0.01), (u - 0.020, y + 0.020), (u + 0.020, y + 0.020), (u + 0.026, H + 0.01)], INK); b.disc(u, y, 0.0170, c, INK, 0.0026, 0.0195)
            if kind != 3:
                for e in (-1, 1):
                    b.disc(u + e * 0.0065, y - 0.003, 0.0035, INK)
                b.disc(u, y + 0.0095, 0.0055, INK)
            else:
                b.poly([(u - 0.015, y - 0.007), (u + 0.015, y - 0.007), (u + 0.012, y + 0.001), (u - 0.012, y + 0.001)], INK); b.line([(u - 0.008, y + 0.010), (u + 0.008, y + 0.010)], INK, 0.0028)
        at(x, head)
    return b


def b_keys(w, h):
    """A grin made of piano."""
    b = Print(w, h, MAG); H = h / w; n = 28; b.dots(lambda x, y: 0.5, PINK, 0.008); y0, y1 = 0.018, H - 0.018
    b.poly([(-0.01, y0), (1.01, y0), (1.01, y1), (-0.01, y1)], INK)
    for i in range(n):
        x0, x1 = i / n + 0.0014, (i + 1) / n - 0.0014; c = {5: YEL, 16: CYAN, 23: YEL}.get(i, CREAM); b.poly([(x0, y0 + 0.003), (x1, y0 + 0.003), (x1, y1 - 0.007), (x1 - 0.004, y1 - 0.003), (x0 + 0.004, y1 - 0.003), (x0, y1 - 0.007)], c)
    for i in range(n):
        if i % 7 not in (2, 6):
            x = (i + 1) / n; b.poly([(x - 0.0095, y0), (x + 0.0095, y0), (x + 0.0095, y0 + 0.052), (x - 0.0095, y0 + 0.052)], INK); b.poly([(x - 0.0060, y0 + 0.004), (x - 0.0025, y0 + 0.004), (x - 0.0025, y0 + 0.044), (x - 0.0060, y0 + 0.044)], NAVY)
    return b


# (painter, x, y, w, h) in pixels of a 2048 atlas, top left first. 0-2 wide, 3-8 square, 9-10 bands
CELLS = [(m_choir, 0, 0, 1024, 512), (m_strings, 0, 512, 1024, 512), (m_tape, 0, 1024, 1024, 512), (s_skull, 1024, 0, 512, 512), (s_cone, 1536, 0, 512, 512), (s_tube, 1024, 512, 512, 512), (s_cat, 1536, 512, 512, 512), (s_heart, 1024, 1024, 512, 512), (s_bat, 1536, 1024, 512, 512), (b_crowd, 0, 1536, 2048, 256), (b_keys, 0, 1792, 2048, 256)]
SIZE = 2048


def atlas():
    out = np.zeros((SIZE, SIZE, 3))
    for k, (fn, x, y, w, h) in enumerate(CELLS):
        a = fn(w, h).array(); out[y:y + h, x:x + w] = weather(a, 40 + k, "none", "#c9c2d8", 0.12 if h < 300 else 0.24)
    return out


def mural_material(mf):
    import hashlib
    def gen(size=0, seed=0, rev="", **_):  # noqa: E306
        one = np.ones((SIZE, SIZE)); return dict(albedo=atlas(), height=one * 0.5, rough=one * 0.8, metal=one * 0, ao=one, alpha=one)
    tg.GENERATORS["as_murals"] = gen; return mf.Material("coat_mural_metal", gen="as_murals", params=dict(rev=hashlib.sha1(open(__file__).read().encode()).hexdigest()[:10]), tile=1.0, size=2048, roughness=1.0, metallic=0.0, normal=0.0)


# ------------------------------------------------------------------------------------------------ surfaces: pale, so that the vertex colors do the inking
def _boards(size=1024, seed=0, rev=0, **_):
    """Stage ply, eight metres of it: sheets 2 x 1 m screwed down, painted, danced on, taped, painted again."""
    X, Y = nz.grid(size); x, y = X * 8.0, Y * 8.0; row = np.floor(y); u = x + 1.0 * np.mod(row, 2); col = np.floor(u / 2.0); fx, fy = np.mod(u, 2.0), np.mod(y, 1.0); aa = 8.0 / size
    seam = np.clip((0.018 - np.minimum(np.minimum(fx, 2 - fx), np.minimum(fy, 1 - fy))) / aa + 0.5, 0, 1); tone = np.modf(np.abs(np.sin((np.mod(col, 4) * 12.9898 + row * 78.233)) * 43758.5453))[0]
    m = tg.n01(size, 4, 5, seed, warp=0.6); fine = tg.n01(size, 36, 3, seed + 1); grain = tg.norm(nz.fbm2(X * 6, Y * 90, 3, seed=seed + 2, period=6)); a = np.ones((size, size, 3)) * (0.86 + 0.08 * tone + 0.07 * m + 0.05 * grain)[..., None]
    scr = np.zeros_like(x)
    for sx in (0.12, 1.0, 1.88):
        for sy in (0.10, 0.90):
            scr = np.maximum(scr, np.clip((0.022 - np.hypot(fx - sx, fy - sy)) / aa + 0.5, 0, 1))
    wear = tg.smooth(0.66, 0.74, tg.n01(size, 7, 5, seed + 5, warp=0.9)) * tg.smooth(0.25, 0.6, grain); im = Image.new("L", (size * 2, size * 2), 0); d = ImageDraw.Draw(im); r = np.random.default_rng(seed + 7); k = size * 2 / 8.0
    for _ in range(130):                                            # boot scuffs: short arcs
        cx, cy, rad, a0, L, w = r.uniform(0, 8), r.uniform(0, 8), r.uniform(0.15, 0.9), r.uniform(0, 360), r.uniform(12, 70), r.uniform(0.012, 0.04)
        for ox in (-8, 0, 8):
            for oy in (-8, 0, 8):
                d.arc([(cx + ox - rad) * k, (cy + oy - rad) * k, (cx + ox + rad) * k, (cy + oy + rad) * k], a0, a0 + L, fill=int(r.uniform(90, 210)), width=max(1, int(w * k)))
    sc = np.asarray(im.resize((size, size), Image.LANCZOS), float) / 255 * (0.35 + 0.65 * tg.smooth(0.35, 0.6, fine)); im = Image.new("RGBA", (size * 2, size * 2), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for c in ("#8de8ff", "#ff86b8", "#ffe27a", "#ffffff"):          # old spills and drips under the wear
        for _ in range(7):
            cx, cy, n = r.uniform(0, 8), r.uniform(0, 8), r.integers(3, 9)
            for j in range(n):
                rr = r.uniform(0.02, 0.11); px, py = cx + r.normal(0, 0.28), cy + r.normal(0, 0.28)
                for ox in (-8, 0, 8):
                    for oy in (-8, 0, 8):
                        d.ellipse([(px + ox - rr) * k, (py + oy - rr) * k, (px + ox + rr) * k, (py + oy + rr) * k], fill=ck.Brush.col(c) + (215,))
    sp = np.asarray(im.resize((size, size), Image.LANCZOS), float) / 255; a = a * (1 - sp[..., 3:]) + sp[..., :3] * sp[..., 3:]
    a = tg.mix(a, tg.rgb("#b89a72") * (0.8 + 0.3 * grain[..., None]), wear * 0.75); a = a * (1 - 0.42 * sc)[..., None]; a = a * (1 - 0.62 * seam)[..., None] * (1 - 0.6 * scr)[..., None] * (0.93 + 0.09 * fine)[..., None]
    return tg.out(np.clip(a, 0, 1), 0.5 + 0.2 * grain - 0.6 * seam - 0.3 * scr - 0.2 * wear, 0.62 + 0.2 * wear + 0.1 * m, 0.0, 1 - 0.3 * seam)


def _pale_tolex(size=512, seed=0, rev=0, **_):
    g = tg.norm(nz.tile_worley(size, 40, seed)[0]); m = tg.n01(size, 5, 5, seed + 1, warp=0.5); sc = tg.smooth(0.64, 0.74, tg.n01(size, 8, 5, seed + 2, warp=0.8)); a = np.ones((size, size, 3)) * ((0.74 + 0.20 * g) * (0.88 + 0.16 * m))[..., None]; a = tg.mix(a, tg.rgb("#d9c8b0") * np.ones_like(a), sc * 0.6); return tg.out(a, g * 0.7 - sc * 0.2, 0.62 + 0.15 * g, 0.0, 0.9 + 0.1 * g)


def _pale_grille(size=512, seed=0, rev=0, **_):
    """Basket weave, threads as thick as a finger: reads as cloth from ten metres."""
    X, Y = nz.grid(size); w = 12; bx = (np.floor(X * w) + np.floor(Y * w)) % 2; tx, ty = np.sin(Y * w * 3 * 2 * np.pi) * 0.5 + 0.5, np.sin(X * w * 3 * 2 * np.pi) * 0.5 + 0.5; h = np.where(bx > 0, tx, ty); m = tg.n01(size, 4, 4, seed); a = np.ones((size, size, 3)) * ((0.52 + 0.46 * tg.smooth(0.2, 0.7, h)) * (0.88 + 0.16 * m))[..., None]; return tg.out(a, h * 0.6 + m * 0.2, 0.92, 0.0, 0.85 + 0.15 * h)


def _heads(size=1024, seed=0, rev=0, **_):
    """The field from the stage: heads, shoulders, hands. 20 m of it."""
    S = size * 2; im = Image.new("RGB", (S, S), Brush.col("#1b1560")); d = ImageDraw.Draw(im); r = np.random.default_rng(seed + 3); n, rows = 15, 22; c, cy = S / n, S / rows; cols = [CREAM, PINK, YEL, MAG, CYAN, RED, "#8a4cff", ICE]
    for j in range(rows + 2):
        for i in range(-1, n + 1):
            q = np.random.default_rng((j % rows) * 100 + (i % n)); x, y = (i + 0.5 * (j % 2) + q.uniform(-0.2, 0.2)) * c, j * cy + q.uniform(-0.12, 0.12) * c; body, skin, hair = (cols[t] for t in q.integers(0, 8, 3)); E = lambda u, v, a, b, col: d.ellipse([x + (u - a) * c, y + (v - b) * c, x + (u + a) * c, y + (v + b) * c], fill=Brush.col(col))  # noqa: E731
            E(0, 0.16, 0.54, 0.27, INK); E(0, 0.15, 0.47, 0.21, rgb(body) * 0.75)
            if q.random() < 0.55:
                e = -1 if q.random() < 0.5 else 1; E(e * 0.42, -0.10, 0.13, 0.13, INK); E(e * 0.42, -0.10, 0.09, 0.09, skin)
            E(0, 0.0, 0.29, 0.29, INK); E(0, 0.0, 0.235, 0.235, skin)
            if q.random() < 0.6:
                d.polygon([(x - 0.07 * c, y - 0.30 * c), (x + 0.07 * c, y - 0.30 * c), (x + 0.06 * c, y + 0.24 * c), (x - 0.06 * c, y + 0.24 * c)], fill=Brush.col(hair), outline=Brush.col(INK))
            else:
                E(0, 0.05, 0.20, 0.17, hair)
    a = np.asarray(im.resize((size, size), Image.LANCZOS), float) / 255; X = tg.n01(size, 3, 4, seed + 9); a = a * (0.78 + 0.3 * X[..., None]); one = np.ones((size, size)); return tg.out(np.clip(a, 0, 1), one * 0.5, 0.9, 0.0)


def register(mf, G):
    """New paper on the base map's own surfaces. G: the namespace of build_amp_sky."""
    fns = (_boards, _pale_tolex, _pale_grille, _heads); code = ck.source_hash(*fns); tg.GENERATORS.update(as_boards=_boards, as_tolex=_pale_tolex, as_grille=_pale_grille, as_heads=_heads)
    for m, gen, tile, size, bump in ((G["deck_m"], "as_boards", 8.0, 1024, 0.35), (G["tolex"], "as_tolex", 2.5, 256, 0.5), (G["grille"], "as_grille", 2.4, 256, 0.8), (G["field"], "as_heads", 20.0, 512, 0.0)):
        m.gen, m.params, m.tile, m.size, m.bump = gen, dict(rev=code), tile, size, bump
    G["rim_rock"].params.update(color="#d8d0ea", dark="#8a80b4", light="#fff4e0")


if __name__ == "__main__":
    import sys
    if sys.argv[1] == "sky":
        paint_sky(sys.argv[2])
    elif sys.argv[1] == "tex":
        T = [np.asarray(f(512)["albedo"]) for f in (_boards, _heads, _pale_tolex, _pale_grille)]; Image.fromarray((np.clip(np.concatenate([np.concatenate(T[:2], 1), np.concatenate(T[2:], 1)]), 0, 1) * 255).astype(np.uint8)).save(sys.argv[2])
    else:
        Image.fromarray((np.clip(atlas(), 0, 1) * 255).astype(np.uint8)).save(sys.argv[2])
