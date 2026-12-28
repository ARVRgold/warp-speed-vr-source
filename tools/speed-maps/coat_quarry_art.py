"""Painted things for QUARRY LIGHT's second coat: the sky panorama and the mural atlas (2 x 4 cells, 1024 x 512 each)."""
import math

import numpy as np

import coatkit as ck
from coatkit import Brush, Sky, rgb, smooth, weather

INK, PINK, CREAM, PETROL, TEAL, GOLD, MINT, PLUM, CORAL = "#0b1016", "#ff2f7c", "#fbe6c8", "#0d3a44", "#1a9c93", "#ffc02e", "#8be8c8", "#40164a", "#ff7a5c"


def paint_sky(path):
    """The hour after the last bus: petrol overhead, a mint seam, a burning pink edge, torn paper clouds lit from below, cut-out stars."""
    s = Sky(); w = smooth(0.0, 0.95, s.side(262)); W = w[..., None]; e = s.el
    cold = s.ramp([(-90, "#120c1c"), (-6, "#3a1838"), (0, "#a8325f"), (9, "#c93a6d"), (16, "#7a3c6e"), (25, "#215f6b"), (38, "#0f4c58"), (56, "#083440"), (90, "#041d27")])
    hot = s.ramp([(-90, "#120c1c"), (-6, "#5a1838"), (0, "#ffb27a"), (9, "#ff8a72"), (16, "#ff3f86"), (23, "#d8498f"), (30, "#58a79a"), (40, "#1c7c7c"), (56, "#0a4650"), (90, "#041d27")])
    s.c = cold * (1 - W) + hot * W
    s.paint("#8be0c4", 0.55 * s.halftone(smooth(56, 24, e) * smooth(17, 25, e) * (0.25 + 0.75 * w) * 0.85, 1.6)); s.paint("#ff5f97", 0.75 * s.halftone(smooth(31, 13, e) * smooth(0, 5, e) * (0.75 - 0.45 * w), 1.6))
    r = np.random.default_rng(5)
    for k in range(90):                                                                      # stars cut with scissors
        az, el = r.uniform(0, 360), np.degrees(np.arcsin(r.uniform(0.5, 0.99))); size = r.choice([0.45, 0.6, 0.8, 1.5], p=[.45, .3, .19, .06]); da = (s.az - az + 180) % 360 - 180; X, Y = np.abs(da * np.cos(np.radians(s.el))), np.abs(e - el)
        near = (X < 3) & (Y < 3); q = np.zeros_like(X); q[near] = np.clip((size - (np.sqrt(X[near]) + np.sqrt(Y[near])) ** 2) / 0.10 + 0.5, 0, 1); s.paint("#fff3d6" if k % 4 else "#ff8fb5", q)
    for seed, f, lo, hi, thr, body, belly, rim in ((21, 1.35, 17, 46, 0.08, "#0c3a45", "#ff4f8d", "#04161d"), (43, 1.9, 8, 28, 0.0, "#2a1a3a", "#ff8a5e", "#12081a")):
        n = s.fbm(seed, f, 3.6) + 0.30 * s.fbm(seed + 1, f * 3.1, 2.8); z = smooth(lo, lo + 6, e) * smooth(hi, hi - 11, e); d = n * 0.5 + 0.34 * z - 0.36 - thr * 0.4 + 0.05 * w
        m = np.clip(d / 0.012 + 0.5, 0, 1); s.paint(rim, np.clip((d + 0.022) / 0.012 + 0.5, 0, 1) * 0.85); s.paint(body, m); low = np.roll(d, -17, 0)
        s.paint(belly, m * s.halftone(smooth(0.085, 0.0, low) * m * (0.35 + 0.75 * w), 1.1)); s.paint(belly, m * np.clip((0.012 - low) / 0.008, 0, 1) * (0.5 + 0.5 * w))
    a = np.radians(s.az)
    for amp, base, col, seed in ((3.0, 2.0, "#4a1f4a", 3), (2.2, 0.3, "#1c1230", 9)):       # cut paper hills
        q = sum(np.sin(a * k + p) / k ** 0.7 for k, p in zip((3, 7, 11, 19, 31, 53), np.random.default_rng(seed).uniform(0, 6.28, 6))); s.paint(col, np.clip((base + amp * 0.35 * q + 1.0 - e) / 0.12 + 0.5, 0, 1))
    s.paint("#1c1230", smooth(-1.0, -4.0, e)); s.save(path)


# ------------------------------------------------------------------------------------------------ murals (y counted in widths: 0..0.5)
def q(pts):
    return [(x, y * 2) for x, y in pts]


def rays(b, cx, cy, n, a, c, r=1.4, phase=0.0):
    for k in range(n):
        t0, t1 = 2 * math.pi * (k + phase) / n, 2 * math.pi * (k + phase + 0.5) / n; b.poly(q([(cx, cy), (cx + r * math.cos(t0), cy + r * math.sin(t0)), (cx + r * math.cos(t1), cy + r * math.sin(t1))]), a if k % 2 else c)


def disc(b, x, y, r, fill, ink=None, w=0.006, ry=None):
    b.disc(x, y * 2, r, fill, ink, w, ry)


def mirrorball(b, cx, cy, R, seed=3):
    r = np.random.default_rng(seed); disc(b, cx, cy, R * 1.05, INK); n = 11
    for i in range(n):
        a0, a1 = -math.pi / 2 + math.pi * i / n, -math.pi / 2 + math.pi * (i + 0.86) / n; m = max(3, int(2 * n * math.cos((a0 + a1) / 2) * 0.62))
        for j in range(m):
            t0, t1 = -math.pi / 2 + math.pi * j / m, -math.pi / 2 + math.pi * (j + 0.86) / m; f = lambda t, a: (cx + R * math.sin(t) * math.cos(a), cy + R * math.sin(a))  # noqa: E731
            lum = 0.5 + 0.5 * math.cos((t0 + t1) / 2 + 0.7) * math.cos((a0 + a1) / 2 + 0.5) + r.uniform(-0.35, 0.3); b.poly(q([f(t0, a0), f(t1, a0), f(t1, a1), f(t0, a1)]), "#ffffff" if lum > 0.95 else MINT if lum > 0.66 else TEAL if lum > 0.36 else PETROL)


def m_eye(w, h):
    b = Brush(w, h, PINK); rays(b, 0.5, 0.25, 15, PINK, "#e01a66"); b.dots(lambda x, y: 0.75 * abs(x - 0.5) ** 1.5 * 2.2, PLUM, 0.017)
    al = [(0.12, 0.27), (0.26, 0.13), (0.42, 0.07), (0.58, 0.07), (0.74, 0.13), (0.88, 0.25), (0.75, 0.36), (0.59, 0.42), (0.42, 0.42), (0.25, 0.37)]
    for k in range(9):                                                                       # lashes
        x = 0.18 + 0.08 * k; y = 0.25 - 0.18 * math.sin(math.pi * (x - 0.1) / 0.8); dx = (x - 0.5) * 0.34; b.poly(q([(x - 0.022, y + 0.02), (x + dx, y - 0.13), (x + 0.022, y + 0.02)]), INK)
    b.poly(b.round(q(al)), CREAM, INK, 0.022); b.dots(lambda x, y: 0.8 * smooth(0.62, 0.95, y) * (abs(x - 0.5) < 0.33 - 0.5 * abs(y - 0.55)), "#e9a48c", 0.013, (0.2, 0.5, 0.8, 0.84))
    for x, y in ((0.2, 0.26), (0.27, 0.31), (0.8, 0.25), (0.73, 0.32)):
        b.line(q([(x, y), ((x + 0.5) / 2, y - 0.012), (0.42 if x < 0.5 else 0.58, 0.25)]), CORAL, 0.006)
    disc(b, 0.5, 0.245, 0.172, INK); mirrorball(b, 0.5, 0.245, 0.150); disc(b, 0.5, 0.245, 0.052, INK); disc(b, 0.522, 0.215, 0.02, "#ffffff")
    for x, l in ((0.33, 0.11), (0.46, 0.06), (0.60, 0.075), (0.70, 0.13)):
        y = 0.40 if 0.4 < x < 0.62 else 0.375; b.line(q([(x, y), (x, y + l)]), INK, 0.030); b.line(q([(x, y), (x, y + l)]), MINT, 0.016)
    return b


def bone(b, p0, p1, w=0.013):
    p0, p1 = np.array(p0), np.array(p1); d = p1 - p0; n = np.array([-d[1], d[0]]) / max(np.linalg.norm(d), 1e-6) * w * 0.55
    for col, k in ((INK, 1.75), (CREAM, 1.0)):
        b.line(q([p0, p1]), col, w * k)
        for p in (p0, p1):
            for s in (-1, 1):
                disc(b, *(p + s * n), w * 0.72 * k ** 0.6, col)


def skeleton(b, x, y, s, lean, arms, legs, hat):
    P = lambda u, v: (x + s * (u * math.cos(lean) - v * math.sin(lean)), y + s * (u * math.sin(lean) + v * math.cos(lean)))  # noqa: E731
    pelvis, neck = P(0, 0.02), P(0, -0.42)
    for side, (kx, ky, fx, fy) in zip((-1, 1), legs):
        hip = P(side * 0.09, 0.05); bone(b, hip, P(kx, ky), 0.0125 * s / 0.3); bone(b, P(kx, ky), P(fx, fy), 0.0115 * s / 0.3); bone(b, P(fx, fy), P(fx + 0.10 * (1 if side > 0 else -1), fy + 0.01), 0.010 * s / 0.3)
    b.line(q([pelvis, neck]), INK, 0.05 * s); b.line(q([pelvis, neck]), CREAM, 0.028 * s); b.poly(b.round(q([P(-0.14, -0.02), P(0, 0.03), P(0.14, -0.02), P(0.09, 0.10), P(0, 0.08), P(-0.09, 0.10)])), CREAM, INK, 0.0045)
    for k in range(4):
        yy = -0.36 + 0.075 * k; r = (0.145, 0.165, 0.155, 0.12)[k]; arc = [P(r * math.cos(t), yy + 0.055 * math.sin(t)) for t in np.linspace(-0.35, math.pi + 0.35, 12)]; b.line(q(arc), INK, 0.052 * s); b.line(q(arc), CREAM, 0.030 * s)
    for side, (ex, ey, hx, hy) in zip((-1, 1), arms):
        sh = P(side * 0.16, -0.38); bone(b, sh, P(ex, ey), 0.0115 * s / 0.3); bone(b, P(ex, ey), P(hx, hy), 0.0105 * s / 0.3)
        for t in (-0.7, -0.2, 0.3, 0.8):
            a = math.atan2(hy - ey, hx - ex) + t; b.line(q([P(hx, hy), P(hx + 0.075 * math.cos(a), hy + 0.075 * math.sin(a))]), INK, 0.034 * s); b.line(q([P(hx, hy), P(hx + 0.075 * math.cos(a), hy + 0.075 * math.sin(a))]), CREAM, 0.018 * s)
    c = P(0, -0.60); disc(b, *c, 0.150 * s, CREAM, INK, 0.006); b.poly(q([P(-0.085, -0.52), P(0.085, -0.52), P(0.07, -0.40), P(-0.07, -0.40)]), CREAM, INK, 0.005)
    for u in (-0.062, 0.062):
        disc(b, *P(u, -0.60), 0.042 * s, INK); disc(b, *P(u, -0.60), 0.013 * s, PINK)
    b.poly(q([P(0, -0.565), P(0.02, -0.53), P(-0.02, -0.53)]), INK)
    for u in (-0.045, -0.015, 0.015, 0.045):
        b.line(q([P(u, -0.49), P(u, -0.42)]), INK, 0.008 * s)
    if hat == 0:
        b.poly(q([P(-0.10, -0.72), P(0.0, -0.98), P(0.10, -0.72)]), GOLD, INK, 0.005); disc(b, *P(0, -0.99), 0.03 * s, PINK, INK, 0.004)
    elif hat == 1:
        for k in range(5):
            b.poly(q([P(-0.07 + 0.035 * k - 0.025, -0.72), P(-0.09 + 0.045 * k, -0.92 - 0.03 * (k % 2)), P(-0.07 + 0.035 * k + 0.025, -0.72)]), PINK, INK, 0.004)
    else:
        b.poly(q([P(-0.10, -0.72), P(-0.10, -0.90), P(0.10, -0.90), P(0.10, -0.72)]), TEAL, INK, 0.005); b.poly(q([P(-0.17, -0.70), P(0.17, -0.70), P(0.17, -0.74), P(-0.17, -0.74)]), TEAL, INK, 0.005)


def m_conga(w, h):
    b = Brush(w, h, PETROL); rays(b, 0.5, 0.62, 26, "#0d3a44", "#125260"); b.dots(lambda x, y: 0.9 * smooth(0.45, 1.0, y), PINK, 0.019); disc(b, 0.5, 0.60, 0.40, PINK, None, 0, 0.18); b.dots(lambda x, y: 0.5 * smooth(1.0, 0.8, y) * (abs(x - 0.5) < 0.36), "#ff8fb5", 0.014, (0.1, 0.8, 0.9, 1))
    up = (-0.34, -0.55, -0.30, -0.80); L = [((-0.36, -0.48, -0.26, -0.80), (0.38, -0.40, 0.58, -0.50)), ((-0.40, -0.30, -0.60, -0.45), (0.33, -0.52, 0.30, -0.82)), (up, (0.34, -0.55, 0.32, -0.82)), ((-0.38, -0.38, -0.58, -0.48), (0.38, -0.32, 0.55, -0.18)), ((-0.36, -0.50, -0.24, -0.80), (0.36, -0.36, 0.20, -0.20))]
    G = [((-0.16, 0.30, -0.10, 0.60), (0.24, 0.20, 0.34, 0.44)), ((-0.26, 0.20, -0.36, 0.42), (0.14, 0.32, 0.10, 0.60)), ((-0.22, 0.26, -0.12, 0.60), (0.22, 0.26, 0.12, 0.60)), ((-0.14, 0.32, -0.16, 0.60), (0.28, 0.14, 0.20, 0.40)), ((-0.28, 0.16, -0.18, 0.40), (0.14, 0.32, 0.18, 0.60))]
    for k, x in enumerate((0.11, 0.30, 0.50, 0.70, 0.89)):
        skeleton(b, x, 0.32 + 0.012 * (k % 2), 0.295, (-0.10, 0.09, 0.0, -0.08, 0.10)[k], L[k], G[k], (0, 1, 2, 0, 1)[k])
    return b


def m_grin(w, h):
    b = Brush(w, h, GOLD); rays(b, 0.5, 0.25, 17, GOLD, "#f79a1c"); mouth = [(0.05, 0.10), (0.2, 0.15), (0.5, 0.17), (0.8, 0.15), (0.95, 0.10), (0.90, 0.30), (0.72, 0.43), (0.5, 0.465), (0.28, 0.43), (0.10, 0.30)]
    big = [(0.5 + (x - 0.5) * 1.07, 0.27 + (y - 0.27) * 1.20) for x, y in mouth]; b.poly(b.round(q(big)), PINK, INK, 0.014); b.poly(b.round(q(mouth)), INK)
    f = lambda x: 0.105 + 0.066 * math.sin(math.pi * (x - 0.05) / 0.9); g = lambda x: 0.105 + 0.350 * math.sin(math.pi * (x - 0.05) / 0.9) ** 0.62  # noqa: E731
    X = np.linspace(0.075, 0.925, 13)
    for i, (x0, x1) in enumerate(zip(X[:-1], X[1:])):                                        # top and bottom teeth, one gold, one missing
        t = min(0.115, (g((x0 + x1) / 2) - f((x0 + x1) / 2)) * 0.42); sharp = i in (2, 9)
        if i != 7:
            y0, y1 = f(x0) + 0.006, f(x1) + 0.006; tip = [((x0 + x1) / 2, y0 + t * 1.6)] if sharp else [(x1 - 0.005, y1 + t), ((x0 + x1) / 2, y1 + t + 0.010), (x0 + 0.005, y0 + t)]; b.poly(q([(x0 + 0.003, y0), (x1 - 0.003, y1)] + tip), "#ffffff" if i % 5 == 1 else MINT if i == 4 else CREAM, INK, 0.004)
        y0, y1 = g(x0) - 0.008, g(x1) - 0.008; b.poly(q([(x0 + 0.003, y0), (x1 - 0.003, y1), (x1 - 0.006, y1 - t * 0.8), (x0 + 0.006, y0 - t * 0.8)]), CREAM, INK, 0.004)
    ton = [(0.36, 0.44), (0.40, 0.335), (0.5, 0.31), (0.60, 0.335), (0.64, 0.44), (0.63, 0.60), (0.37, 0.60)]; b.poly(b.round(q(ton)), CORAL, INK, 0.010)
    for r in range(6):                                                                       # the tongue is a dance floor
        for c in range(6):
            if (r + c) % 2:
                y0, y1 = 0.345 + 0.028 * r, 0.345 + 0.028 * (r + 1); k0, k1 = 0.036 + 0.0014 * r, 0.036 + 0.0014 * (r + 1); b.poly(q([(0.5 + (c - 3) * k0, y0), (0.5 + (c - 2) * k0, y0), (0.5 + (c - 2) * k1, y1), (0.5 + (c - 3) * k1, y1)]), PLUM)
    b.dots(lambda x, y: 0.6 * smooth(0.24, 0.0, y), CORAL, 0.017, (0, 0, 1, 0.2)); b.drips((0.16, 0.24, 0.79, 0.86), 0.80, PINK, 4, 0.2, 0.014)
    return b


def record(b, x, y, r, label, seed=0):
    disc(b, x, y, r, INK)
    for k in range(5):
        disc(b, x, y, r * (0.92 - 0.11 * k), INK, ("#24343c", "#16242c")[k % 2], 0.0028)
    for a in (0.6, 0.6 + math.pi):                                                            # the shine
        b.poly(q([(x + r * 0.42 * math.cos(a - 0.16), y + r * 0.42 * math.sin(a - 0.16)), (x + r * 0.95 * math.cos(a - 0.16), y + r * 0.95 * math.sin(a - 0.16)), (x + r * 0.95 * math.cos(a + 0.16), y + r * 0.95 * math.sin(a + 0.16)), (x + r * 0.42 * math.cos(a + 0.16), y + r * 0.42 * math.sin(a + 0.16))]), "#4b6a72")
    disc(b, x, y, r * 0.38, label); disc(b, x, y, r * 0.07, INK)


def m_moth(w, h):
    b = Brush(w, h, "#123f4a"); b.dots(lambda x, y: 0.55 * smooth(0.1, 0.6, abs(x - 0.5)) + 0.1, TEAL, 0.021)
    for s in (-1, 1):
        X = lambda pts: [(0.5 + s * x, y) for x, y in pts]  # noqa: E731
        low = [(0.03, 0.27), (0.16, 0.25), (0.31, 0.31), (0.34, 0.42), (0.24, 0.47), (0.10, 0.42)]; top = [(0.03, 0.24), (0.10, 0.10), (0.26, 0.03), (0.47, 0.045), (0.455, 0.17), (0.36, 0.27), (0.18, 0.30)]
        b.poly(b.round(q(X(low))), CORAL, INK, 0.014); b.poly(b.round(q(X(top))), CREAM, INK, 0.016); b.poly(b.round(q(X([(0.06, 0.225), (0.12, 0.125), (0.26, 0.065), (0.43, 0.075), (0.41, 0.16), (0.33, 0.235), (0.18, 0.265)]))), PINK)
        for k in range(8):
            x, y = 0.445 - 0.004 * k, 0.075 + 0.018 * k; b.line(q(X([(x, y), (x - 0.045, y + 0.006)])), INK, 0.006)
        record(b, 0.5 + s * 0.27, 0.155, 0.082, GOLD); record(b, 0.5 + s * 0.215, 0.375, 0.050, MINT)
        for t in (0.0, 0.5, 1.0):
            b.line(q(X([(0.04, 0.25), (0.10 + 0.05 * t, 0.20 - 0.06 * t), (0.15 + 0.09 * t, 0.235 - 0.13 * t)])), INK, 0.006)
        ant = X([(0.012, 0.13), (0.05, 0.07), (0.10, 0.045), (0.13, 0.06)]); b.line(q(ant), INK, 0.016); b.line(q(ant), CREAM, 0.007)
    for k in range(6):
        disc(b, 0.5, 0.20 + 0.047 * k, 0.042 - 0.005 * k, GOLD if k % 2 else PLUM, INK, 0.006)
    disc(b, 0.5, 0.145, 0.040, CREAM, INK, 0.007)
    for s in (-1, 1):
        disc(b, 0.5 + s * 0.016, 0.142, 0.0125, INK)
    for k in (-1, 0, 1):
        b.line(q([(0.5 + 0.009 * k, 0.163), (0.5 + 0.009 * k, 0.177)]), INK, 0.004)
    return b


def m_hands(w, h):
    b = Brush(w, h, TEAL); b.poly(q([(0, 0.34), (0.2, 0.25), (0.45, 0.33), (0.7, 0.24), (1, 0.33), (1, 0.5), (0, 0.5)]), PETROL); b.dots(lambda x, y: 0.75 * smooth(0.75, 0.1, y), MINT, 0.019, (0, 0, 1, 0.62))
    for cx, cy, s, a, col in ((0.17, 0.33, 0.92, -0.20, CORAL), (0.50, 0.30, 1.12, 0.03, CREAM), (0.83, 0.33, 0.92, 0.20, PINK)):
        P = lambda u, v: (cx + s * (u * math.cos(a) - v * math.sin(a)), cy + s * (u * math.sin(a) + v * math.cos(a)))  # noqa: E731
        fing = [(-0.055, -0.03, -0.085, -0.17), (-0.020, -0.05, -0.028, -0.225), (0.018, -0.05, 0.028, -0.215), (0.053, -0.03, 0.080, -0.165), (0.06, 0.04, 0.128, -0.045)]
        for c2, k in ((INK, 0.050), (col, 0.036)):
            for x0, y0, x1, y1 in fing:
                b.line(q([P(x0, y0), P(x1, y1)]), c2, k * s)
            e = 0.009 if c2 == INK else 0.0; b.poly(b.round(q([P(-0.078 - e, -0.045 - e), P(0.078 + e, -0.045 - e), P(0.088 + e, 0.04), P(0.048 + e, 0.11), P(0.045 + e, 0.30), P(-0.045 - e, 0.30), P(-0.048 - e, 0.11), P(-0.085 - e, 0.04)])), c2)
        for x0, y0, x1, y1 in fing[:4]:
            tip = P(x1, y1 - 0.006); disc(b, *tip, 0.0135 * s, INK); m = P((x0 + x1) / 2, (y0 + y1) / 2); b.line(q([(m[0] - 0.010 * s, m[1]), (m[0] + 0.010 * s, m[1])]), INK, 0.004)
        c = P(0, 0.022); b.poly(b.round(q([P(-0.062, 0.022), P(-0.02, -0.014), P(0.02, -0.014), P(0.062, 0.022), P(0.02, 0.058), P(-0.02, 0.058)])), "#ffffff", INK, 0.007); disc(b, *c, 0.028 * s, PINK if col != PINK else GOLD); disc(b, *c, 0.013 * s, INK)
        for k in range(5):                                                                    # cable wrapped round the wrist
            y = 0.125 + 0.022 * k; b.line(q([P(-0.053, y), P(0.053, y + 0.012)]), INK, 0.011 * s); b.line(q([P(-0.050, y - 0.002), P(0.050, y + 0.010)]), GOLD if k % 2 else MINT, 0.005 * s)
    for x, y, s in ((0.335, 0.10, 1), (0.665, 0.10, -1)):
        z = [(0.0, -0.07), (0.035, -0.07), (0.012, -0.012), (0.036, -0.012), (-0.022, 0.085), (-0.004, 0.018), (-0.028, 0.018)]; b.poly(q([(x + s * u * 1.15, y + v * 1.15) for u, v in z]), GOLD, INK, 0.007)
    return b


def m_snake(w, h):
    b = Brush(w, h, MINT); b.dots(lambda x, y: 0.55 * smooth(0.3, 1.0, y), TEAL, 0.021); t = np.linspace(0, 1, 90); x = 0.03 + 0.80 * t; y = 0.27 + 0.135 * np.sin(t * 13.2 + 0.4) * (1 - 0.35 * t); r = 0.030 + 0.026 * np.sin(np.pi * np.clip(t * 1.05, 0, 1)) ** 0.7
    for X, Y, R in zip(x, y, r):
        disc(b, X, Y, R + 0.011, INK)
    for k, (X, Y, R) in enumerate(zip(x, y, r)):
        disc(b, X, Y, R, (PINK, PINK, PINK, CREAM, CREAM, CREAM, PETROL, PETROL, PETROL)[k % 9])
    for k in range(4, 88, 9):
        disc(b, x[k], y[k], r[k] * 0.36, GOLD, INK, 0.004)
    cx, cy = 0.868, 0.225; b.poly(b.round(q([(cx - 0.075, cy - 0.045), (cx + 0.02, cy - 0.095), (cx + 0.115, cy - 0.055), (cx + 0.10, cy + 0.0), (cx - 0.02, cy + 0.02), (cx - 0.075, cy + 0.03)])), PINK, INK, 0.012)
    b.poly(b.round(q([(cx - 0.07, cy + 0.035), (cx + 0.0, cy + 0.055), (cx + 0.09, cy + 0.10), (cx + 0.05, cy + 0.125), (cx - 0.04, cy + 0.10)])), PINK, INK, 0.012)
    for u in (0.03, 0.075):
        b.poly(q([(cx + u, cy + 0.000), (cx + u + 0.022, cy - 0.004), (cx + u + 0.012, cy + 0.052)]), "#ffffff", INK, 0.003)
    b.line(q([(cx + 0.02, cy + 0.045), (cx + 0.085, cy + 0.05), (cx + 0.125, cy + 0.035)]), GOLD, 0.010); b.line(q([(cx + 0.085, cy + 0.05), (cx + 0.125, cy + 0.07)]), GOLD, 0.010); disc(b, cx + 0.015, cy - 0.050, 0.024, GOLD, INK, 0.006); b.line(q([(cx + 0.015, cy - 0.066), (cx + 0.015, cy - 0.034)]), INK, 0.008)
    return b


def m_cones(w, h):
    b = Brush(w, h, CREAM); b.dots(lambda x, y: 0.35 * smooth(0.0, 1.0, y), CORAL, 0.021); rays(b, 0.5, 0.25, 9, CREAM, "#f5cfa6"); b.dots(lambda x, y: 0.55 * smooth(0.35, 1.0, y), CORAL, 0.019)
    for k, (x, r, c) in enumerate(((0.15, 0.125, PINK), (0.5, 0.205, TEAL), (0.85, 0.125, PINK))):
        for i, col in enumerate((INK, c, INK, GOLD if k == 1 else CREAM, INK, c, INK)):
            disc(b, x, 0.25, r * (1.08 - 0.155 * i), col)
        for j in range(12 if k == 1 else 8):
            a = 2 * math.pi * j / (12 if k == 1 else 8); disc(b, x + r * 0.975 * math.cos(a), 0.25 + r * 0.975 * math.sin(a), r * 0.045, CREAM)
    for s in (-1, 1):                                                                         # a skull looks out of the big one
        disc(b, 0.5 + s * 0.020, 0.243, 0.013, CREAM)
    b.line(q([(0.483, 0.272), (0.517, 0.272)]), CREAM, 0.006)
    for x, s in ((0.31, 1), (0.69, -1)):
        for j in range(3):
            y = 0.08 + 0.16 * j; b.poly(q([(x - s * 0.02, y), (x + s * 0.02, y + 0.045), (x - s * 0.002, y + 0.05), (x + s * 0.02, y + 0.10), (x - s * 0.026, y + 0.048), (x - s * 0.002, y + 0.043)]), PINK, INK, 0.004)
    return b


def m_melt(w, h):
    b = Brush(w, h, PLUM); n = 14
    f = lambda i, j: (i / n + 0.018 * math.sin(j * 0.9 + i * 0.5), 0.5 * j / 7 + 0.022 * math.sin(i * 0.75 + j * 0.3))  # noqa: E731
    for i in range(-1, n + 1):
        for j in range(-1, 8):
            if (i + j) % 2:
                b.poly(q([f(i, j), f(i + 1, j), f(i + 1, j + 1), f(i, j + 1)]), PINK if (i // 2 + j) % 3 else CORAL)
    r = np.random.default_rng(2)
    for x in np.linspace(0.02, 0.98, 17):
        l = r.uniform(0.06, 0.27); b.line(q([(x, -0.02), (x, l)]), INK, 0.046); b.line(q([(x, -0.02), (x, l)]), GOLD, 0.034); disc(b, x + 0.007, l - 0.006, 0.006, "#fff3d6")
    b.poly(q([(0, -0.01), (1, -0.01), (1, 0.045), (0, 0.045)]), GOLD)
    for x, y, s in ((0.18, 0.40, 0.055), (0.5, 0.415, 0.075), (0.80, 0.39, 0.055)):
        star = [(x + s * (1 if k % 2 == 0 else 0.42) * math.cos(-math.pi / 2 + k * math.pi / 5), y + s * (1 if k % 2 == 0 else 0.42) * math.sin(-math.pi / 2 + k * math.pi / 5)) for k in range(10)]; b.poly(q(star), CREAM, INK, 0.009)
    return b


CELLS = [(m_eye, lambda a: weather(a, 11, "block", "#8a8f96", 0.42)), (m_conga, lambda a: weather(a, 12, "block", "#8a8f96", 0.42)), (m_grin, lambda a: weather(a, 13, "block", "#8a8f96", 0.42)), (m_moth, lambda a: weather(a, 14, "block", "#8a8f96", 0.42)),
         (m_hands, lambda a: weather(a, 15, "block", "#8a8f96", 0.42)), (m_snake, lambda a: weather(a, 16, "sheet", "#6b4a3c", 0.30)), (m_cones, lambda a: weather(a, 17, "sheet", "#6b4a3c", 0.30)), (m_melt, lambda a: weather(a, 18, "sheet", "#6b4a3c", 0.30))]


def mural_material(mf):
    rev = ck.atlas_texture("ql_murals", CELLS, 2, 4, (2048, 2048), open(__file__).read())
    return mf.Material("coat_mural_stone", gen="ql_murals", params=dict(rev=rev), tile=1.0, size=2048, roughness=1.0, metallic=0.0, normal=0.0)


if __name__ == "__main__":
    import sys
    from PIL import Image
    A = np.concatenate([np.concatenate([p(f(1024, 512).array()) for f, p in CELLS[k:k + 2]], 1) for k in (0, 2, 4, 6)]); Image.fromarray((A * 255).astype(np.uint8)).save(sys.argv[1])
