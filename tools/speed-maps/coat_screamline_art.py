"""Painted things for SCREAMLINE's second coat: one atlas of old fairground pictures, sun-bleached, chipped, walked on for years.
Three wide pictures, six square ones, two endless trims. Everything has real holes in it (alpha), so the asphalt or the wall shows through.

  coat_screamline_art.py <out.png>     the atlas on a checkered gray, to look at"""
import math

import numpy as np
from PIL import Image

import coatkit as ck
import coat_ampsky_art as pr                                        # the same brush as AMP SKY, other inks
from coatkit import nz, rgb, smooth, tg

INK, CREAM, OX, RED, MUS, TEAL, SEA, PINK, SKY, PLUM, ORA = "#1d1420", "#f8e8c4", "#a81f2c", "#e0392e", "#f4b52c", "#17807f", "#5cc4ae", "#ff4d90", "#93d6da", "#57245c", "#f07a22"
SIZE = 2048
CELLS = [(None, 0, 0, 1024, 512), (None, 1024, 0, 1024, 512), (None, 0, 512, 1024, 512), (None, 1024, 512, 512, 512), (None, 1536, 512, 512, 512), (None, 0, 1024, 512, 512), (None, 512, 1024, 512, 512), (None, 1024, 1024, 512, 512), (None, 1536, 1024, 512, 512),
         (None, 0, 1536, 2048, 256), (None, 0, 1792, 2048, 256)]
RIDE, TONGUE, ARROW, MOON, HORSE, DUCK, CORN, SPILL, SPLAT, AWNING, GALLERY = range(11)


def hand(b, wrist, tip, spread=0.05, w=0.014, n=4):
    """Finger bones from a wrist toward a direction."""
    wx, wy = wrist; d = np.array([tip[0] - wx, tip[1] - wy], float); L = np.linalg.norm(d); d /= L; q = np.array([-d[1], d[0]])
    for k in range(n):
        e = (k - (n - 1) / 2) / max((n - 1) / 2, 1); m = np.array(wrist) + d * L * 0.45 + q * e * spread * 0.6; b.bone(wrist, m, w); b.bone(m, np.array(wrist) + d * L * (1.0 - 0.14 * abs(e)) + q * e * spread * 1.25, w * 0.9)
    b.bone(wrist, np.array(wrist) + d * L * 0.35 + q * spread * 1.5, w)


def w_ride(w, h, back):
    """The front car, seen by whoever stands on the rails."""
    b = pr.Print(w, h, RED); b.burst(0.5, 0.33, 26, RED, MUS, wob=0.12, seed=3); b.dots(lambda x, y: 0.55 * smooth(0.30, 0.02, y), OX, 0.018)
    b.poly([(0.36, 0.40), (0.64, 0.40), (0.92, 0.52), (0.08, 0.52)], INK)
    for k in range(4):
        y = 0.425 + 0.024 * k; g = (y - 0.40) / 0.12; b.poly([(0.38 - 0.30 * g, y), (0.62 + 0.30 * g, y), (0.62 + 0.33 * g, y + 0.010), (0.38 - 0.33 * g, y + 0.010)], ORA)
    for e in (-1, 1):
        b.line([(0.5 + e * 0.11, 0.40), (0.5 + e * 0.335, 0.52)], CREAM, 0.017)
    for e, hair, ey in ((-1, PINK, SEA), (1, SEA, PINK)):                  # two passengers, arms up, no hands on the bar
        x = 0.5 + e * 0.118; b.bone((x + e * 0.03, 0.27), (x + e * 0.115, 0.205), 0.026); b.bone((x + e * 0.115, 0.205), (x + e * 0.165, 0.105), 0.024); hand(b, (x + e * 0.165, 0.105), (x + e * 0.200, 0.020), 0.030, 0.011)
        b.bone((x - e * 0.02, 0.27), (x - e * 0.070, 0.165), 0.022); hand(b, (x - e * 0.070, 0.165), (x - e * 0.076, 0.030), 0.024, 0.010)
        for i in range(7):
            a = math.radians(-90 + (i - 3) * 17 + e * 12); b.poly([(x + 0.045 * math.cos(a - 0.3), 0.150 + 0.05 * math.sin(a - 0.3)), (x + (0.135 + 0.012 * (i % 2)) * math.cos(a), 0.155 + 0.125 * math.sin(a)), (x + 0.045 * math.cos(a + 0.3), 0.150 + 0.05 * math.sin(a + 0.3))], hair, INK, 0.006)
        pr.skull(b, x, 0.185, 0.165, 0.10, ey)
    b.poly([(0.285, 0.300), (0.32, 0.262), (0.68, 0.262), (0.715, 0.300), (0.705, 0.425), (0.655, 0.462), (0.345, 0.462), (0.295, 0.425)], TEAL, INK, 0.012, False); b.poly([(0.32, 0.262), (0.68, 0.262), (0.695, 0.280), (0.305, 0.280)], CREAM, INK, 0.006)
    for e in (-1, 1):
        pr.eye(b, 0.5 + e * 0.125, 0.330, 0.043, MUS, (-e * 0.2, 0.15), OX, e * 0.35)
    b.poly([(0.345, 0.378), (0.655, 0.378), (0.625, 0.448), (0.375, 0.448)], INK); b.zig(0.352, 0.648, 0.378, 0.034, 9, CREAM, INK, 0.004); b.zig(0.38, 0.62, 0.448, -0.028, 8, CREAM, INK, 0.004); b.poly([(0.482, 0.345), (0.518, 0.345), (0.5, 0.300)], OX, INK, 0.006)
    for x, y, r in ((0.07, 0.08, 0.030), (0.93, 0.08, 0.030), (0.12, 0.36, 0.022), (0.88, 0.36, 0.022)):
        b.star(x, y, r, CREAM, 5, 0.45, INK, -0.31, 0.006)
    return b


def w_tongue(w, h, back):
    """He sticks it out and people buy tickets for it."""
    b = pr.Print(w, h, TEAL); b.burst(0.27, 0.25, 30, TEAL, "#2a9c94", wob=0.2, seed=5); b.dots(lambda x, y: 0.6 * smooth(0.36, 0.52, y), PLUM, 0.018)
    p = np.array(ck.spline([(0.30, 0.335, 0), (0.46, 0.375, 0), (0.60, 0.300, 0), (0.74, 0.215, 0), (0.88, 0.270, 0), (1.06, 0.400, 0)], 0.01))[:, :2]; t = np.gradient(p, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; n = np.stack([-t[:, 1], t[:, 0]], 1); wd = np.linspace(0.052, 0.110, len(p))[:, None]
    b.poly(np.concatenate([p + n * (wd + 0.010), (p - n * (wd + 0.010))[::-1]]).tolist(), INK); b.poly(np.concatenate([p + n * wd, (p - n * wd)[::-1]]).tolist(), PINK)
    for k in range(6, len(p) - 4, 9):                                    # stripes across, like a slide
        b.poly([tuple(p[k] + n[k] * wd[k]), tuple(p[k + 4] + n[k + 4] * wd[k + 4]), tuple(p[k + 4] - n[k + 4] * wd[k + 4]), tuple(p[k] - n[k] * wd[k])], "#ff8db6")
    b.line([tuple(v) for v in p], OX, 0.007)
    for e, tip in ((-1, (0.035, -0.02)), (1, (0.455, -0.02))):            # horns
        x = 0.245 + e * 0.12; b.poly([(x - 0.045, 0.115), (x + e * 0.055, 0.050), tip, (x + e * 0.115, 0.060), (x + 0.050, 0.150)], CREAM, INK, 0.010, True)
    b.poly([(0.065, 0.20), (0.115, 0.085), (0.245, 0.045), (0.375, 0.085), (0.430, 0.20), (0.405, 0.345), (0.325, 0.445), (0.245, 0.500), (0.165, 0.445), (0.085, 0.345)], RED, INK, 0.013, True)
    for e in (-1, 1):
        b.poly([(0.245 + e * u, v) for u, v in ((0.195, 0.200), (0.268, 0.155), (0.245, 0.270), (0.185, 0.270))], RED, INK, 0.010, True); pr.eye(b, 0.245 + e * 0.082, 0.170, 0.052, MUS, (0.30, 0.25), OX, e * 0.4)
    b.poly([(0.245, 0.185), (0.285, 0.255), (0.205, 0.255)], OX, INK, 0.007, True)
    b.poly([(0.125, 0.275), (0.245, 0.300), (0.365, 0.275), (0.385, 0.330), (0.335, 0.415), (0.245, 0.440), (0.155, 0.415), (0.105, 0.330)], INK, INK, 0.010, True); b.zig(0.130, 0.360, 0.288, 0.036, 8, CREAM, INK, 0.004)
    k = 16; b.disc(*p[0], wd[0][0] + 0.007, INK); b.disc(*p[0], wd[0][0], PINK); b.poly(np.concatenate([p[:k] + n[:k] * wd[:k], (p[:k] - n[:k] * wd[:k])[::-1]]).tolist(), PINK); b.line([tuple(v) for v in p[:k]], OX, 0.007); b.poly([(0.215, 0.455), (0.275, 0.455), (0.245, 0.515)], INK)
    for i, c in ((34, MUS), (52, SKY)):                                   # two on their way down
        q = p[i] - n[i] * wd[i] * 1.25; b.poly([(q[0] - 0.040, q[1] + 0.022), (q[0] + 0.045, q[1] + 0.022), (q[0] + 0.036, q[1] + 0.046), (q[0] - 0.032, q[1] + 0.046)], c, INK, 0.006, True); b.bone((q[0] - 0.008, q[1] + 0.015), (q[0] - 0.036, q[1] - 0.060), 0.010); b.bone((q[0] + 0.008, q[1] + 0.015), (q[0] + 0.040, q[1] - 0.056), 0.010); pr.skull(b, q[0], q[1] - 0.012, 0.070, 0.08, RED)
    return b


def w_arrow(w, h, back):
    """This way. Whatever it is."""
    b = pr.Print(w, h, back); out = [(0.5, 0.012), (0.885, 0.262), (0.700, 0.262), (0.700, 0.488), (0.300, 0.488), (0.300, 0.262), (0.115, 0.262)]; c = np.array([0.5, 0.262]); q = np.array(out)
    k = lambda f, g: [(0.5 + (x - 0.5) * f, 0.262 + (y - 0.262) * (g if y < 0.262 else 1 - (1 - g) * 0.6)) for x, y in q]  # noqa: E731
    b.poly(out, INK); b.poly(k(0.955, 0.93), MUS); b.poly([(0.5, 0.068), (0.765, 0.240), (0.655, 0.240), (0.655, 0.462), (0.345, 0.462), (0.345, 0.240), (0.235, 0.240)], INK); b.poly([(0.5, 0.082), (0.735, 0.232), (0.645, 0.232), (0.645, 0.455), (0.355, 0.455), (0.355, 0.232), (0.265, 0.232)], RED)
    for i in range(3):
        y = 0.300 + 0.070 * i; b.poly([(0.355, y + 0.045), (0.5, y - 0.030), (0.645, y + 0.045), (0.645, y + 0.080), (0.5, y + 0.005), (0.355, y + 0.080)] if i < 2 else [(0.355, y + 0.045), (0.5, y - 0.030), (0.645, y + 0.045), (0.645, 0.455), (0.355, 0.455)], CREAM if i % 2 == 0 else OX)
    pts = np.array([(0.5, 0.040), (0.825, 0.250), (0.678, 0.250), (0.678, 0.475), (0.322, 0.475), (0.322, 0.250), (0.175, 0.250), (0.5, 0.040)])
    for a, z in zip(pts[:-1], pts[1:]):                                  # bulbs, some of them dead
        m = max(2, int(np.linalg.norm(z - a) / 0.043))
        for i in range(m):
            x, y = a + (z - a) * i / m; dead = (int(x * 971) + int(y * 677)) % 5 == 0; b.disc(x, y, 0.0125, INK); b.disc(x, y, 0.0095, OX if dead else CREAM)
    pr.eye(b, 0.5, 0.205, 0.062, SEA, (0.0, -0.32), None); return b


def s_moon(w, h, back):
    b = pr.Print(w, h, PLUM); b.burst(0.5, 0.55, 24, PLUM, "#6d3072", wob=0.15); r = np.random.default_rng(6)
    for _ in range(22):
        b.star(*r.uniform(0.04, 0.96, 2), r.uniform(0.012, 0.030), CREAM, 4, 0.30)
    b.disc(0.5, 0.56, 0.365, INK); b.disc(0.5, 0.56, 0.345, CREAM); b.dots(lambda x, y: 0.7 * smooth(0.20, 0.36, math.hypot(x - 0.42, y - 0.48)) * (math.hypot(x - 0.5, y - 0.56) < 0.335), MUS, 0.030)
    for x, y, q in ((0.27, 0.66, 0.040), (0.72, 0.42, 0.034), (0.36, 0.83, 0.030), (0.74, 0.72, 0.026)):
        b.disc(x, y, q, "#dcbf8a", "#a88a5c", 0.008)
    b.poly([(0.33, 0.265), (0.565, 0.225), (0.375, -0.02)], RED, INK, 0.018); b.poly([(0.345, 0.185), (0.487, 0.125), (0.455, 0.080), (0.352, 0.120)], CREAM); b.disc(0.372, 0.010, 0.040, MUS, INK, 0.012)      # a paper hat
    pr.eye(b, 0.385, 0.475, 0.082, SEA, (0.25, 0.10), PLUM, 0.15); b.line([(0.565, 0.490), (0.635, 0.445), (0.715, 0.480)], INK, 0.026)
    b.poly([(0.245, 0.590), (0.50, 0.655), (0.765, 0.575), (0.715, 0.735), (0.51, 0.815), (0.315, 0.750)], INK, INK, 0.018, True)
    for i in range(7):
        x = 0.292 + 0.064 * i; y = 0.622 + 0.030 * math.sin(math.pi * i / 6) - 0.012 * (i > 4); b.poly([(x, y), (x + 0.054, y + 0.004), (x + 0.048, y + 0.066), (x + 0.008, y + 0.066)], CREAM if i != 4 else MUS)
    b.poly([(0.41, 0.775), (0.52, 0.715), (0.62, 0.765), (0.52, 0.800)], PINK, None, 0, True); return b


def s_horse(w, h, back):
    """The one nobody wants to ride."""
    b = pr.Print(w, h, SEA); b.burst(0.5, 0.5, 26, SEA, "#7fd4be", wob=0.1); b.dots(lambda x, y: 0.6 * smooth(0.55, 1.0, y), TEAL, 0.032)
    b.poly([(0.655, -0.02), (0.735, -0.02), (0.735, 1.02), (0.655, 1.02)], INK); b.poly([(0.670, -0.02), (0.720, -0.02), (0.720, 1.02), (0.670, 1.02)], MUS)
    for i in range(12):
        y = -0.02 + 0.095 * i; b.poly([(0.670, y + 0.045), (0.720, y), (0.720, y + 0.030), (0.670, y + 0.075)], ORA)
    b.poly([(0.60, 0.42), (0.87, 0.52), (1.03, 0.78), (1.03, 1.03), (0.50, 1.03), (0.53, 0.78)], CREAM, INK, 0.020)
    for i in range(6):                                                    # mane of flames
        x, y = 0.60 + 0.062 * i, 0.235 + 0.070 * i; b.poly([(x - 0.045, y + 0.03), (x + 0.050, y - 0.150), (x + 0.075, y - 0.02), (x + 0.150, y - 0.075), (x + 0.070, y + 0.110)], PINK if i % 2 else RED, INK, 0.013, True)
    head = [(0.575, 0.165), (0.70, 0.235), (0.735, 0.375), (0.655, 0.500), (0.500, 0.560), (0.365, 0.660), (0.235, 0.735), (0.120, 0.720), (0.085, 0.635), (0.150, 0.555), (0.290, 0.440), (0.400, 0.270)]; b.poly(head, CREAM, INK, 0.020, True)
    b.poly([(0.17, 0.745), (0.34, 0.700), (0.52, 0.590), (0.60, 0.560), (0.52, 0.690), (0.36, 0.800), (0.20, 0.830)], CREAM, INK, 0.018, True)
    for i in range(7):
        x, y = 0.195 + 0.047 * i, 0.722 - 0.023 * i; b.poly([(x, y), (x + 0.038, y - 0.018), (x + 0.044, y + 0.030), (x + 0.010, y + 0.045)], CREAM, INK, 0.007)
    b.disc(0.535, 0.345, 0.078, INK); b.disc(0.535, 0.345, 0.036, MUS); b.poly([(0.135, 0.620), (0.215, 0.575), (0.225, 0.630), (0.160, 0.665)], INK, None, 0, True); b.poly([(0.590, 0.175), (0.560, 0.030), (0.665, 0.105), (0.700, 0.230)], CREAM, INK, 0.018, True)
    for a, z in (((0.39, 0.265), (0.505, 0.565)), ((0.275, 0.440), (0.345, 0.680)), ((0.335, 0.560), (0.505, 0.470))):
        b.line([a, z], INK, 0.050); b.line([a, z], OX, 0.028)
    for x, y in ((0.335, 0.560), (0.505, 0.470), (0.41, 0.32)):
        b.disc(x, y, 0.034, MUS, INK, 0.012); b.disc(x, y, 0.012, CREAM)
    for i, c in enumerate((RED, MUS, PINK)):                              # plume
        b.poly([(0.505, 0.190), (0.400 - 0.060 * i, 0.105 + 0.010 * i), (0.360 - 0.075 * i, -0.02 + 0.050 * i), (0.455 - 0.045 * i, 0.015 + 0.035 * i)], c, INK, 0.012, True)
    return b


def duck(b, x, y, s, col, dead=True, target=None, look=1):
    P = lambda pts: [(x + look * u * s, y + v * s) for u, v in pts]  # noqa: E731
    b.poly(P([(-0.56, -0.18), (-0.38, -0.06), (-0.10, -0.12), (0.16, -0.14), (0.40, 0.00), (0.42, 0.20), (0.22, 0.36), (-0.20, 0.36), (-0.44, 0.20)]), col, INK, 0.040 * s, True); b.poly(P([(0.40, -0.46), (0.68, -0.38), (0.66, -0.28), (0.40, -0.26)]), ORA, INK, 0.034 * s, True); b.disc(x + look * 0.26 * s, y - 0.40 * s, 0.25 * s, col, INK, 0.036 * s)
    b.poly(P([(-0.28, 0.02), (0.04, -0.02), (0.14, 0.10), (0.00, 0.22), (-0.22, 0.20)]), CREAM if target is None else target, INK, 0.030 * s, True); X, Y, q = x + look * 0.33 * s, y - 0.45 * s, 0.065 * s
    if dead:
        b.line([(X - q, Y - q), (X + q, Y + q)], INK, 0.040 * s); b.line([(X - q, Y + q), (X + q, Y - q)], INK, 0.040 * s)
    else:
        b.disc(X, Y, q * 1.2, CREAM, INK, 0.02 * s); b.disc(X + look * q * 0.3, Y, q * 0.55, INK)


def s_duck(w, h, back):
    b = pr.Print(w, h, back)
    for r, c in ((0.492, INK), (0.470, RED), (0.385, CREAM), (0.300, RED), (0.215, CREAM)):
        b.disc(0.5, 0.5, r, c)
    duck(b, 0.47, 0.60, 0.62, MUS)
    for x, y in ((0.205, 0.300), (0.770, 0.735), (0.300, 0.820)):          # they aimed for it
        b.star(x, y, 0.050, INK, 7, 0.40, None, 0.3); b.disc(x, y, 0.020, back)
    return b


def kernel(b, x, y, r, seed, eye=False):
    q = np.random.default_rng(seed); a0 = q.uniform(0, 6.28); lobes = [(x + 0.62 * r * math.cos(a0 + 2 * math.pi * k / 5), y + 0.62 * r * math.sin(a0 + 2 * math.pi * k / 5), r * q.uniform(0.42, 0.60)) for k in range(5)]
    for u, v, z in lobes:
        b.disc(u, v, z + 0.007, INK)
    for k, (u, v, z) in enumerate(lobes):
        b.disc(u, v, z, CREAM if k % 3 else "#ffd98a")
    b.disc(x, y, r * 0.55, CREAM)
    if eye:
        b.disc(x, y, r * 0.50, "#fffaf0", INK, 0.006); b.disc(x + 0.1 * r, y, r * 0.24, RED); b.disc(x + 0.1 * r, y, r * 0.11, INK)


def s_corn(w, h, back):
    """Extra butter, extra eyes."""
    b = pr.Print(w, h, MUS); b.burst(0.5, 0.60, 22, MUS, ORA, wob=0.12, seed=9); r = np.random.default_rng(21); b.bone((0.60, 0.42), (0.655, 0.24), 0.040); hand(b, (0.655, 0.24), (0.70, 0.045), 0.070, 0.024)
    for k in range(26):
        x = r.uniform(0.24, 0.76); kernel(b, x, 0.40 - 0.13 * math.sqrt(max(0, 1 - ((x - 0.5) / 0.29) ** 2)) * r.uniform(0.0, 1.0), r.uniform(0.045, 0.062), k, k % 7 == 3)
    box = [(0.215, 0.400), (0.785, 0.400), (0.715, 0.965), (0.285, 0.965)]; b.poly([(x + 0.02, y + 0.015) for x, y in box], INK); b.poly(box, CREAM, INK, 0.020)
    for i in range(4):
        u0, u1 = (i * 2 + 0.0) / 7, (i * 2 + 1.0) / 7; b.poly([(0.215 + 0.57 * u0, 0.400), (0.215 + 0.57 * u1, 0.400), (0.285 + 0.43 * u1, 0.965), (0.285 + 0.43 * u0, 0.965)], RED)
    b.zig(0.215, 0.785, 0.400, 0.045, 11, CREAM, INK, 0.006)
    for e in (-1, 1):
        pr.eye(b, 0.5 + e * 0.115, 0.590, 0.070, TEAL, (-e * 0.1, -0.35))
    b.poly([(0.36, 0.735), (0.5, 0.695), (0.64, 0.735), (0.655, 0.835), (0.5, 0.905), (0.345, 0.835)], INK, INK, 0.018, True); b.zig(0.375, 0.625, 0.728, 0.050, 6, CREAM, INK, 0.005); b.poly([(0.42, 0.865), (0.5, 0.815), (0.58, 0.865), (0.5, 0.890)], PINK, None, 0, True)
    for k in range(7):
        kernel(b, *((0.10, 0.62), (0.90, 0.55), (0.13, 0.88), (0.88, 0.86), (0.09, 0.30), (0.93, 0.27), (0.20, 0.13))[k], 0.040, 70 + k)
    return b


def s_spill(w, h, back):
    """Somebody dropped everything and ran."""
    b = pr.Print(w, h, back); r = np.random.default_rng(31)
    for k, (x, y, a, c) in enumerate(((0.60, 0.80, 20, PINK), (0.80, 0.62, -35, MUS), (0.88, 0.86, 60, SEA), (0.36, 0.20, 12, MUS), (0.70, 0.10, -20, PINK), (0.14, 0.36, 70, RED))):        # ticket stubs, blank
        q, s = math.cos(math.radians(a)), math.sin(math.radians(a)); T = lambda pts: [(x + u * q - v * s, y + u * s + v * q) for u, v in pts]; b.poly(T([(-0.082, -0.040), (0.082, -0.040), (0.082, 0.040), (-0.082, 0.040)]), c, INK, 0.010); b.line(T([(0.040, -0.034), (0.040, 0.034)]), INK, 0.006); b.star(*T([(-0.020, 0)])[0], 0.022, CREAM, 5, 0.45)  # noqa: E731,B023
    q, s = math.cos(math.radians(-38)), math.sin(math.radians(-38)); T = lambda pts: [(0.235 + u * q - v * s, 0.765 + u * s + v * q) for u, v in pts]  # noqa: E731
    b.poly(T([(-0.20, -0.105), (0.16, -0.155), (0.16, 0.155), (-0.20, 0.105)]), CREAM, INK, 0.016)
    for i in range(3):
        a, z = -0.9 + 0.72 * i, -0.9 + 0.72 * i + 0.36; b.poly(T([(-0.20, 0.105 * a), (0.16, 0.155 * a), (0.16, 0.155 * z), (-0.20, 0.105 * z)]), RED)
    b.poly(T([(0.16, -0.155), (0.205, 0.0), (0.16, 0.155), (0.120, 0.0)]), INK, None, 0, True)
    for k in range(46):
        t = r.uniform(0, 1) ** 0.8; a = math.radians(-38 + r.uniform(-34, 34)); d = 0.10 + 0.66 * t; x, y = 0.345 + d * math.cos(a), 0.680 + d * math.sin(a)
        if 0.05 < x < 0.95 and 0.05 < y < 0.95:
            kernel(b, x, y, r.uniform(0.026, 0.040), 200 + k, k % 11 == 5)
    b.bone((0.53, 0.93), (0.44, 0.83), 0.016); b.disc(0.40, 0.90, 0.066, RED, INK, 0.014); b.disc(0.380, 0.880, 0.018, CREAM); return b


def s_splat(w, h, back):
    """Three pots of paint and a pair of boots."""
    b = pr.Print(w, h, back); r = np.random.default_rng(44)
    for cx, cy, R, c in ((0.33, 0.33, 0.185, TEAL), (0.68, 0.60, 0.200, PINK), (0.27, 0.74, 0.135, MUS)):
        for _ in range(17):                                                # throws: thin tongues that let go of a drop
            a = r.uniform(0, 6.28); L = R * r.uniform(1.10, 1.62); q = R * r.uniform(0.10, 0.24) / R; T = [(cx + 0.80 * R * math.cos(a - q), cy + 0.80 * R * math.sin(a - q)), (cx + L * math.cos(a), cy + L * math.sin(a)), (cx + 0.80 * R * math.cos(a + q), cy + 0.80 * R * math.sin(a + q))]; b.poly(T, c)
            for g in (1.10, 1.24):
                if r.random() < 0.55:
                    b.disc(cx + L * g * math.cos(a + 0.03), cy + L * g * math.sin(a + 0.03), R * r.uniform(0.018, 0.060), c)
        n = 19; b.poly([(cx + R * z * math.cos(6.283 * k / n), cy + R * z * math.sin(6.283 * k / n)) for k, z in enumerate(r.uniform(0.78, 1.14, n))], c, None, 0, True); m = np.linspace(3.5, 4.7, 9); b.line([(cx + 0.66 * R * math.cos(v), cy + 0.66 * R * math.sin(v)) for v in m], CREAM, 0.010)
    for k in range(7):                                                    # and off they went
        x, y, a = 0.40 + 0.085 * k, 0.86 - 0.125 * k, math.radians(32); e = 1 if k % 2 else -1; x += 0.045 * e * math.cos(a); y += 0.045 * e * math.sin(a); q, s = math.cos(a), math.sin(a); col = PINK if k < 5 else OX
        if 0.04 < x < 0.96 and 0.05 < y < 0.95:
            T = lambda pts: [(x + u * q - v * s, y + u * s + v * q) for u, v in pts]; b.poly(T([(-0.030, 0.0), (-0.034, -0.055), (0.0, -0.088), (0.034, -0.055), (0.030, 0.0)]), col, None, 0, True); b.poly(T([(-0.026, 0.018), (0.026, 0.018), (0.024, 0.056), (-0.024, 0.056)]), col, None, 0, True)  # noqa: E731,B023
            for i in range(3):
                b.line(T([(-0.030, -0.052 + 0.020 * i), (0.030, -0.052 + 0.020 * i)]), back, 0.006)
    return b


def b_awning(w, h, back):
    """Scallops with a gold fringe; below them it is open."""
    b = pr.Print(w, h, back); H = 0.125; n = 20
    for i in range(n):
        x0, x1 = i / n, (i + 1) / n; c = RED if i % 2 else CREAM; m = (x0 + x1) / 2; t = np.linspace(0, math.pi, 12); b.poly([(x0, 0.018)] + [(m - 0.5 / n * math.cos(a), 0.062 + 0.036 * math.sin(a)) for a in t] + [(x1, 0.018)], c, INK, 0.0022); b.disc(m, 0.105, 0.0052, INK); b.disc(m, 0.105, 0.0038, MUS)
        b.star(m, 0.052, 0.012, MUS if i % 2 else TEAL, 5, 0.45, None, -0.31)
    b.poly([(-0.01, -0.01), (1.01, -0.01), (1.01, 0.020), (-0.01, 0.020)], INK); b.poly([(-0.01, 0.0), (1.01, 0.0), (1.01, 0.0165), (-0.01, 0.0165)], TEAL)
    for i in range(40):
        b.disc((i + 0.5) / 40, 0.0085, 0.0052, INK); b.disc((i + 0.5) / 40, 0.0085, 0.0040, CREAM if i % 4 else OX)
    return b if H else None


def b_gallery(w, h, back):
    """Ducks in a row."""
    b = pr.Print(w, h, PLUM); b.dots(lambda x, y: 0.5, "#6d3072", 0.010)
    for j, (y, c, q) in enumerate(((0.082, TEAL, 0.0), (0.103, SEA, 0.0125))):
        if j == 1:
            for i in range(10):
                x = 0.05 + 0.1 * i
                if i % 5 == 3:
                    pr.skull(b, x, 0.060, 0.085, 0.05, MUS)
                else:
                    duck(b, x, 0.072, 0.082, (MUS, PINK, CREAM, MUS, SKY)[i % 5], i % 3 != 1, (RED, CREAM, TEAL, RED, OX)[i % 5])
        t = np.linspace(0, 1, 321); e = [(v, y - 0.009 * abs(math.sin(math.pi * 40 * v + q * 125))) for v in t]; b.poly(e + [(1.01, 0.13), (-0.01, 0.13)], c, INK, 0.0025)
    b.poly([(-0.01, -0.01), (1.01, -0.01), (1.01, 0.012), (-0.01, 0.012)], INK)
    for i in range(20):
        b.poly([(i / 20, 0.0), ((i + 0.5) / 20, 0.0), ((i + 0.75) / 20, 0.0095), ((i + 0.25) / 20, 0.0095)], MUS)
    return b


# ------------------------------------------------------------------------------------------------ years
def worn(rgba, seed, edge=0.030, chips=0.5, square=True):
    """Bleached, dusted, chipped down to whatever is under it. edge: how far the torn rim reaches in (in cell heights)."""
    a, al = rgba[..., :3], rgba[..., 3]; h, w = al.shape; y, x = np.mgrid[0:h, 0:w] / float(h); W = w / float(h)
    n1, n2, n3 = nz.fbm2(x * 7, y * 7, 5, seed=seed), nz.fbm2(x * 34, y * 34, 3, seed=seed + 1), nz.fbm2(x * 2.2, y * 2.2, 3, seed=seed + 2); lum = a @ np.array([0.3, 0.59, 0.11])
    a = a * 0.90 + lum[..., None] * 0.10; a = a * (0.90 + 0.22 * n3[..., None] + 0.10 * n2[..., None]); dust = 0.16 * smooth(-0.1, 0.5, n1)[..., None]; a = a * (1 - dust) + rgb("#cbb79c") * dust
    r = np.random.default_rng(seed)
    for _ in range(5 if square else 2):                                     # heels, tires, dragged crates
        p, q = r.uniform(0, W), r.uniform(0, 1); an = r.uniform(-0.6, 0.6); d = np.abs((y - q) - (x - p) * math.tan(an)) * math.cos(an); a = a * (1 - 0.30 * smooth(0.020, 0.006, d + 0.006 * n2) * smooth(-0.2, 0.3, n1))[..., None]
    hole = smooth(0.50 - 0.22 * chips, 0.56 - 0.22 * chips, n1 + 0.45 * n2); k = al * (1 - hole)
    if square and edge:
        m = np.minimum.reduce([x, W - x, y, 1 - y]); k = k * smooth(0.0, 0.012, m - edge * np.clip(0.30 + 1.1 * n1 + 0.7 * n2, 0.02, 1.6))
    return np.concatenate([np.clip(a, 0, 1), np.clip(k, 0, 1)[..., None]], -1)


def cell(fn, w, h):
    """Painted once on black and once on white: the difference is the hole."""
    d, l = (fn(w, h, c).array() for c in ("#000000", "#ffffff")); al = np.clip(1 - (l - d).mean(-1), 0, 1); col = d / np.maximum(al, 0.05)[..., None]
    if al.min() < 0.5:                                                    # bleed the paint outward, so no dark rim at the edge
        P, A = d.copy(), al.copy()
        for q in (2, 4, 8, 16):
            box = lambda v: sum(np.roll(np.roll(v, i * q, 0), j * q, 1) for i in (-1, 0, 1) for j in (-1, 0, 1)) / 9.0  # noqa: E731,B023
            P2, A2 = box(P), box(A); m = (A < 0.5); P = np.where(m[..., None], P2, P); A = np.where(m, A2, A)
        col = np.where((al < 0.5)[..., None], P / np.maximum(A, 1e-3)[..., None], col)
    return np.concatenate([np.clip(col, 0, 1), al[..., None]], -1)


ART = ((w_ride, 0.030, 0.42, True), (w_tongue, 0.030, 0.42, True), (w_arrow, 0, 0.50, False), (s_moon, 0.026, 0.40, True), (s_horse, 0.026, 0.40, True), (s_duck, 0, 0.45, False), (s_corn, 0.026, 0.40, True), (s_spill, 0, 0.22, False), (s_splat, 0, 0.35, False), (b_awning, 0, 0.35, False), (b_gallery, 0, 0.35, False))


def atlas():
    out = np.zeros((SIZE, SIZE, 4))
    for k, ((fn, edge, chips, sq), (_, x, y, w, h)) in enumerate(zip(ART, CELLS)):
        out[y:y + h, x:x + w] = worn(cell(fn, w, h), 60 + 7 * k, edge, chips, sq)
    return out


def _gen(size=0, seed=0, rev="", **_):
    a = atlas(); one = np.ones((SIZE, SIZE)); return dict(albedo=a[..., :3], height=one * 0.5, rough=one * 0.82, metal=one * 0, ao=one, alpha=a[..., 3])


def material(G):
    """The atlas as a cutout material of the base map's own kind (like its spray paint)."""
    pr.INK, pr.CREAM, pr.YEL = INK, CREAM, MUS; tg.GENERATORS["sl_posters"] = G["CUSTOM"]["sl_posters"] = _gen; code = ck.source_hash(*[f[0] for f in ART], hand, duck, kernel, worn, cell, pr.Print, pr.skull, pr.eye) + repr((INK, CREAM, OX, RED, MUS, TEAL, SEA, PINK, SKY, PLUM, ORA))
    return G["custom_mat"]("fair_poster_decal", "sl_posters", 1.0, size=SIZE, params=dict(code=code), normal=0.0, transparency="cutout", alpha_cutoff=0.45, roughness=0.8, emission_map=False, jpg=False)


if __name__ == "__main__":
    import sys
    pr.INK, pr.CREAM, pr.YEL = INK, CREAM, MUS; a = atlas(); g = np.indices((SIZE, SIZE)).sum(0) // 32 % 2 * 0.06 + 0.40; Image.fromarray((np.clip(a[..., :3] * a[..., 3:] + g[..., None] * (1 - a[..., 3:]), 0, 1) * 255).astype(np.uint8)).save(sys.argv[1])
