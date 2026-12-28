"""Painted things for SODIUM KNOT's second coat: a sky of glowing smog and searchlights over an ultraviolet night, eight
sprayed murals (2 x 4 cells), and the road and concrete in paint that lets sodium light and ultraviolet do the coloring."""
import math

import numpy as np

import coatkit as ck
from coatkit import Brush, Sky, nz, rgb, smooth, tg, weather
from coat_quarry_art import bone, disc, q

INK, NIGHT, VIOLET, UV, LILAC, GLARE = "#0a0614", "#1d0f3c", "#4a1fa8", "#8a3cff", "#cfa8ff", "#fff3b0"
AMBER, SODIUM, RUSTY, SMOKE, BONE = "#ffb01f", "#ff7a12", "#a83408", "#3a1c3a", "#f4ead2"


# ------------------------------------------------------------------------------------------------ sky
def paint_sky(path, moon=(80.0, 21.0)):
    """Smog lit from below by ten thousand lamps, cut by searchlights; ultraviolet where the light gives up."""
    s = Sky(); e = s.el; r = np.random.default_rng(21); ar = np.radians(s.az); g = s.angle(*moon)
    s.c = s.ramp([(-90, "#120726"), (-3, "#2a0f34"), (-0.5, "#ff9a1c"), (1.0, "#ffcf4a"), (5, "#ffa21e"), (11, "#ff6a14"), (18, "#c93a26"), (26, "#7d2470"), (36, "#44209c"), (50, "#25126a"), (70, "#110838"), (90, "#07041a")])
    # stars, only high up
    for _ in range(170):
        az, el = r.uniform(0, 360), np.degrees(np.arcsin(r.uniform(0.55, 0.995))); d = np.hypot((((s.az - az + 180) % 360) - 180) * np.cos(np.radians(e)), e - el); z = r.choice([0.14, 0.18, 0.30]); s.paint(LILAC if r.random() < 0.7 else GLARE, np.clip((z - d) / 0.08 + 0.5, 0, 1) * smooth(33, 44, e))
    # searchlights: from the horizon up, behind the smog; two of them cross
    for az, lean, w, top, a in ((22, 14, 2.2, 64, 0.50), (58, -19, 2.0, 60, 0.42), (118, 24, 2.5, 66, 0.52), (150, -15, 2.1, 58, 0.45), (205, 18, 2.4, 63, 0.50), (239, -21, 2.2, 61, 0.48), (286, 12, 2.0, 57, 0.42), (322, -17, 2.4, 65, 0.50)):
        t = np.clip(e / top, 0, 1); c = az + lean * t * 1.15; d = np.abs(((s.az - c + 180) % 360) - 180) * np.cos(np.radians(np.clip(e, 0, 80))); half = w * (0.30 + 1.25 * t); s.paint(GLARE, a * np.clip((half - d) / 0.25 + 0.5, 0, 1) * (1 - t) ** 0.55 * smooth(-0.5, 1.5, e)); s.paint(AMBER, 0.6 * a * np.clip((half * 0.45 - d) / 0.25 + 0.5, 0, 1) * (1 - t) * smooth(-0.5, 1.5, e))
    # the moon: a sodium lamp somebody left on
    s.paint(AMBER, 0.85 * s.halftone(0.62 * smooth(24, 9.5, g), 1.7) * (g > 9.2)); s.paint("#ffd860", np.clip((9.2 - g) / 0.14 + 0.5, 0, 1)); s.paint("#fff6c8", np.clip((8.3 - g) / 0.12 + 0.5, 0, 1)); mu, mv = (((s.az - moon[0] + 180) % 360) - 180) * math.cos(math.radians(moon[1])), e - moon[1]
    for x, y, rad in ((-3.4, 2.6, 1.7), (2.8, 3.7, 1.0), (3.9, -1.2, 1.9), (-1.4, -3.7, 1.4), (-5.6, -1.4, 0.9), (0.9, 0.5, 0.8), (1.4, -5.6, 0.8)):
        d = np.hypot(mu - x, mv - y); s.paint("#ffcf52", np.clip((rad - d) / 0.12 + 0.5, 0, 1)); s.paint("#e8961c", np.clip((rad - d) / 0.12 + 0.5, 0, 1) * np.clip((np.hypot(mu - x - 0.35, mv - y + 0.35) - rad * 0.86) / 0.12 + 0.5, 0, 1))
    # smog: three banks of round billows, lit from under, dark on top, torn into streaks
    for k, (base, h, dark, mid, lit, seed) in enumerate(((21.0, 8.5, "#2a1258", "#6a2a86", "#ff8a2a", 31), (14.0, 7.5, "#5a1c50", "#b83a34", "#ffb43a", 32), (6.5, 5.5, "#a8341c", "#f0701a", "#ffe07a", 33))):
        rr = np.random.default_rng(seed); lo = np.full_like(s.az, 99.0); hi = np.full_like(s.az, -99.0); n = 30 + 8 * k
        for i in range(n):
            a0 = (i + rr.uniform(0, 1)) / n * 360; rad = rr.uniform(5, 12) * (1 - 0.16 * k); d = ((s.az - a0 + 180) % 360) - 180; c = np.sqrt(np.clip(1 - (d / rad) ** 2, 0, 1)); on = np.abs(d) < rad; amp = rr.uniform(0.35, 1.0); y0 = base + rr.uniform(-1.4, 1.4); hi = np.where(on, np.maximum(hi, y0 + h * 0.55 * c * amp), hi); lo = np.where(on, np.minimum(lo, y0 - h * 0.22 * c * amp), lo)
        gone = smooth(-0.30, 0.05, s.fbm(seed + 9, 1.3)); t = (e - lo) / np.maximum(hi - lo, 0.5); m = np.clip((e - lo) / 0.12 + 0.5, 0, 1) * np.clip((hi - e) / 0.12 + 0.5, 0, 1) * (gone > 0.42) * np.clip((g - 9.0) / 0.2, 0, 1) ** (0 if k else 1)
        s.paint(mid, m); s.paint(dark, m * smooth(0.45, 0.62, t + 0.18 * s.fbm(seed + 5, 5.0))); s.paint(lit, m * s.halftone(0.85 * smooth(0.55, 0.05, t), 1.05 - 0.12 * k)); s.paint(lit, m * np.clip((0.40 - (e - lo)) / 0.1, 0, 1)); s.paint(LILAC if k == 0 else lit, m * 0.85 * np.clip((0.20 - (hi - e)) / 0.08, 0, 1))
    # the city: black blocks with their lights on, masts, wires
    rr = np.random.default_rng(5); az = 0.0
    while az < 360:
        w, h = rr.uniform(1.6, 5.2), rr.uniform(1.4, 6.8) * (1.25 if rr.random() < 0.2 else 1); x = s.az - az; m = (x >= 0) & (x < w); s.paint("#160a26", m * np.clip((h - e) / 0.1 + 0.5, 0, 1)); s.paint(SODIUM, 0.55 * m * np.clip((h - e) / 0.1 + 0.5, 0, 1) * np.clip((0.14 - x) / 0.06, 0, 1) * (e > 0))
        cx, cy = np.floor(x / 0.42), np.floor(e / 0.55); pick = (np.sin(cx * 12.99 + cy * 78.23 + az) * 43758.5) % 1; s.paint(GLARE if rr.random() < 0.6 else UV, m * (e < h - 0.5) * (e > 0.7) * (pick < 0.20) * ((x / 0.42 % 1) > 0.35) * ((e / 0.55 % 1) > 0.40) * 0.95)
        if rr.random() < 0.18:
            s.paint("#160a26", (np.abs(x - w / 2) < 0.09) * (e < h + 2.6) * (e > 0)); s.paint("#ff3048", np.clip((0.24 - np.hypot(x - w / 2, e - h - 2.7)) / 0.08 + 0.5, 0, 1))
        az += w * rr.uniform(0.75, 1.25)
    s.paint("#120726", (e < 0.0) * 1.0); s.save(path)


# ------------------------------------------------------------------------------------------------ murals: sprayed, loud, a little sorry
def burst(b, cx, cy, n, a, c, r=1.4, phase=0.0, wob=0.0, seed=1):
    rr = np.random.default_rng(seed)
    for k in range(n):
        t0, t1 = 2 * math.pi * (k + phase + wob * rr.uniform(-1, 1)) / n, 2 * math.pi * (k + phase + 0.5) / n; b.poly(q([(cx, cy), (cx + r * math.cos(t0), cy + r * math.sin(t0)), (cx + r * math.cos(t1), cy + r * math.sin(t1))]), a if k % 2 else c)


def flames(b, y0, h, n, cols, seed=1, ink=0.008):
    rr = np.random.default_rng(seed)
    for j, c in enumerate(cols):
        k = 1 - 0.27 * j; pts = [(-0.03, 0.53)]
        for i in range(n):
            x = (i + 0.5) / n; w = 0.5 / n; tip = y0 - h * k * rr.uniform(0.6, 1.0); lean = rr.uniform(0.2, 0.9) * w; pts += [(x - w, y0 + 0.02), (x - w * 0.55, y0 - h * k * 0.30), (x + lean, tip), (x + w * 0.35, y0 - h * k * 0.28)]
        pts += [(1.03, y0 + 0.02), (1.03, 0.53)]; b.poly(q(pts), c, INK, ink)


def drip(b, x, y, L, w, col):
    b.line(q([(x, y), (x, y + L)]), col, w); disc(b, x, y + L, w * 0.75, col)


def ghost(b, cx, cy, k, sheet=BONE, eyes=GLARE):
    """A bed sheet with headlights for eyes and its thumb out."""
    body = [(-0.115, 0.30), (-0.135, 0.08), (-0.105, -0.09), (0.0, -0.165), (0.105, -0.09), (0.135, 0.06), (0.16, 0.30), (0.10, 0.262), (0.045, 0.305), (-0.01, 0.262), (-0.06, 0.305)]; P = lambda p: [(cx + x * k, cy + y * k) for x, y in p]  # noqa: E731
    b.poly(b.round(q(P([(0.09, 0.00), (0.20, -0.045), (0.285, -0.055), (0.29, 0.02), (0.20, 0.055), (0.11, 0.115)]))), sheet, INK, 0.012 * k); b.poly(q(P([(0.262, -0.045), (0.268, -0.145), (0.305, -0.145), (0.312, -0.03)])), sheet, INK, 0.010 * k); b.poly(b.round(q(P([(0.245, -0.055), (0.325, -0.055), (0.335, 0.00), (0.325, 0.045), (0.25, 0.045)]))), sheet, INK, 0.010 * k)
    for j in range(3):
        b.line(q(P([(0.288, -0.022 + 0.022 * j), (0.330, -0.022 + 0.022 * j)])), INK, 0.006 * k)
    b.poly(b.round(q(P(body))), sheet, INK, 0.014 * k)
    for x, y0, y1 in ((-0.075, 0.10, 0.25), (-0.02, 0.13, 0.24), (0.055, 0.09, 0.25), (0.10, 0.13, 0.24)):
        b.line(q(P([(x, y0), (x * 1.12, y1)])), "#a894b8", 0.008 * k)
    for x in (-0.048, 0.048):
        disc(b, cx + x * k, cy - 0.045 * k, 0.041 * k, INK); disc(b, cx + x * k, cy - 0.045 * k, 0.031 * k, AMBER); disc(b, cx + x * k, cy - 0.045 * k, 0.020 * k, eyes)
    b.poly(b.round(q(P([(-0.035, 0.035), (0.0, 0.018), (0.035, 0.035), (0.028, 0.080), (-0.028, 0.080)]))), INK)


def m_ghost(w, h):
    b = Brush(w, h, VIOLET); burst(b, 0.42, 0.22, 22, VIOLET, "#3a1690", wob=0.12); b.dots(lambda x, y: 0.7 * smooth(0.45, 1.0, y), SODIUM, 0.022); b.poly(q([(0.0, 0.50), (0.40, 0.33), (0.46, 0.33), (1.0, 0.50)]), INK)
    for k in range(4):
        t0, t1 = 0.02 + 0.26 * k, 0.14 + 0.26 * k; f = lambda t: (0.43 + 0.06 * t ** 1.6, 0.335 + 0.17 * t ** 1.6)  # noqa: E731
        (x0, y0), (x1, y1) = f(t0), f(min(t1, 1)); b.poly(q([(x0 - 0.004 - 0.01 * t0, y0), (x0 + 0.004 + 0.01 * t0, y0), (x1 + 0.004 + 0.012 * t1, y1), (x1 - 0.004 - 0.012 * t1, y1)]), AMBER)
    ghost(b, 0.40, 0.245, 1.32)
    for x, L in ((0.10, 0.12), (0.135, 0.06), (0.86, 0.15), (0.90, 0.08)):
        drip(b, x, -0.01, L, 0.020, AMBER)
    return b


def m_moth(w, h):
    """Every lamp has one. This one ate the others."""
    b = Brush(w, h, SODIUM); burst(b, 0.5, 0.24, 26, SODIUM, AMBER); disc(b, 0.5, 0.24, 0.17, GLARE); up = [(0.03, 0.04), (0.14, -0.13), (0.33, -0.20), (0.45, -0.17), (0.41, -0.02), (0.25, 0.055), (0.05, 0.075)]; lo = [(0.04, 0.075), (0.20, 0.085), (0.32, 0.15), (0.26, 0.235), (0.13, 0.22), (0.05, 0.14)]
    for e in (-1, 1):
        for pts, c in ((lo, NIGHT), (up, VIOLET)):
            b.poly(b.round(q([(0.5 + e * x, 0.235 + y) for x, y in pts])), c, INK, 0.013)
        for x, y, r in ((0.30, -0.085, 0.052), (0.19, 0.145, 0.034)):
            disc(b, 0.5 + e * x, 0.235 + y, r, BONE, INK, 0.008); disc(b, 0.5 + e * x, 0.235 + y, r * 0.66, SODIUM, INK, 0.006); disc(b, 0.5 + e * x, 0.235 + y, r * 0.30, INK)
        for k in range(4):
            b.line(q([(0.5 + e * (0.08 + 0.035 * k), 0.235 + 0.03 - 0.02 * k), (0.5 + e * (0.15 + 0.07 * k), 0.235 - 0.10 - 0.012 * k)]), UV, 0.007)
        t = np.linspace(0, 1, 9); b.line(q([(0.5 + e * (0.012 + 0.10 * a), 0.115 - 0.095 * a ** 0.6) for a in t]), INK, 0.010)
        for a in t[2:]:
            b.line(q([(0.5 + e * (0.012 + 0.10 * a), 0.115 - 0.095 * a ** 0.6), (0.5 + e * (0.030 + 0.10 * a), 0.140 - 0.095 * a ** 0.6)]), INK, 0.005)
    b.poly(b.round(q([(0.47, 0.15), (0.53, 0.15), (0.545, 0.27), (0.515, 0.42), (0.485, 0.42), (0.455, 0.27)])), BONE, INK, 0.012); disc(b, 0.5, 0.145, 0.045, BONE, INK, 0.011); disc(b, 0.482, 0.142, 0.013, INK); disc(b, 0.518, 0.142, 0.013, INK); b.poly(q([(0.494, 0.166), (0.506, 0.166), (0.5, 0.156)]), INK)
    for k in range(4):
        b.line(q([(0.468 + 0.004 * k, 0.235 + 0.045 * k), (0.532 - 0.004 * k, 0.235 + 0.045 * k)]), INK, 0.010)
    return b


def m_rider(w, h):
    """He has right of way."""
    b = Brush(w, h, NIGHT); fl = (SODIUM, AMBER, GLARE); flames(b, 0.36, 0.33, 9, fl, 4, 0.008); b.poly(q([(0, 0.41), (1, 0.41), (1, 0.52), (0, 0.52)]), INK)
    for k in range(5):
        b.poly(q([(0.02 + 0.22 * k, 0.455), (0.12 + 0.22 * k, 0.455), (0.11 + 0.22 * k, 0.472), (0.01 + 0.22 * k, 0.472)]), AMBER)
    car = [(0.10, 0.39), (0.09, 0.31), (0.17, 0.27), (0.33, 0.255), (0.41, 0.165), (0.60, 0.160), (0.69, 0.250), (0.87, 0.275), (0.925, 0.32), (0.915, 0.39)]; b.poly(q(car), VIOLET, INK, 0.014); b.poly(q([(0.365, 0.255), (0.425, 0.185), (0.505, 0.183), (0.505, 0.258)]), INK); b.poly(q([(0.525, 0.183), (0.59, 0.180), (0.655, 0.252), (0.525, 0.258)]), INK)
    b.poly(q([(0.09, 0.335), (0.55, 0.300), (0.30, 0.335), (0.48, 0.345), (0.20, 0.365), (0.10, 0.36)]), AMBER, INK, 0.006)
    for x in (0.245, 0.765):
        disc(b, x, 0.385, 0.066, INK); disc(b, x, 0.385, 0.036, BONE, INK, 0.007); disc(b, x, 0.385, 0.013, INK)
    disc(b, 0.905, 0.315, 0.020, GLARE, INK, 0.006); disc(b, 0.465, 0.195, 0.040, BONE, INK, 0.009); disc(b, 0.452, 0.195, 0.011, INK); disc(b, 0.481, 0.195, 0.011, INK); bone(b, (0.395, 0.27), (0.305, 0.165), 0.018)
    for k in range(3):
        b.line(q([(0.452 + 0.012 * k, 0.219), (0.452 + 0.012 * k, 0.230)]), INK, 0.004)
        b.line(q([(0.285 + 0.018 * k, 0.150), (0.268 + 0.022 * k, 0.095 - 0.012 * (k == 1))]), BONE, 0.010)
    return b


def m_snake(w, h):
    """The road, on its day off."""
    b = Brush(w, h, AMBER); burst(b, 0.80, 0.16, 20, AMBER, "#ffc648"); b.dots(lambda x, y: 0.6 * smooth(0.5, 1.0, y), SODIUM, 0.022); p = np.array(ck.spline([(-0.06, 0.40, 0), (0.12, 0.43, 0), (0.26, 0.33, 0), (0.20, 0.17, 0), (0.33, 0.075, 0), (0.48, 0.17, 0), (0.45, 0.34, 0), (0.58, 0.425, 0), (0.70, 0.32, 0), (0.68, 0.18, 0), (0.80, 0.13, 0)], 0.008))[:, :2]
    t = np.gradient(p, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True); n = np.stack([-t[:, 1], t[:, 0]], 1)
    for wd, c in ((0.060, INK), (0.047, NIGHT)):
        for i in range(0, len(p) - 1):
            b.poly(q([p[i] + n[i] * wd, p[i + 1] + n[i + 1] * wd, p[i + 1] - n[i + 1] * wd, p[i] - n[i] * wd]), c)
        for v in p[::2]:
            disc(b, *v, wd, c)
    for e in (-1, 1):
        b.line(q([v + m * 0.036 * e for v, m in zip(p, n)]), BONE, 0.006)
    for i in range(6, len(p) - 14, 15):
        b.line(q(p[i:i + 8]), AMBER, 0.013)
    hd = [(0.755, 0.075), (0.86, 0.055), (0.955, 0.125), (0.965, 0.17), (0.88, 0.215), (0.77, 0.200), (0.735, 0.135)]; b.poly(b.round(q(hd)), NIGHT, INK, 0.013)
    for y in (0.098, 0.160):
        disc(b, 0.862, y, 0.026, GLARE, INK, 0.007); b.poly(q([(0.858, y - 0.022), (0.868, y - 0.022), (0.868, y + 0.022), (0.858, y + 0.022)]), INK)
    b.line(q([(0.955, 0.150), (0.985, 0.155)]), "#ff2f48", 0.012); b.line(q([(0.985, 0.155), (1.01, 0.135)]), "#ff2f48", 0.009); b.line(q([(0.985, 0.155), (1.01, 0.178)]), "#ff2f48", 0.009); return b


def m_possum(w, h):
    """Queen of the hard shoulder."""
    b = Brush(w, h, UV); burst(b, 0.5, 0.30, 18, UV, "#7430e0"); cx, cy = 0.5, 0.29
    for e in (-1, 1):
        disc(b, cx + e * 0.155, cy - 0.095, 0.058, INK); disc(b, cx + e * 0.155, cy - 0.095, 0.036, "#ff9ab0")
    b.poly(b.round(q([(cx - 0.20, cy - 0.06), (cx - 0.10, cy - 0.145), (cx + 0.10, cy - 0.145), (cx + 0.20, cy - 0.06), (cx + 0.165, cy + 0.07), (cx + 0.055, cy + 0.17), (cx - 0.055, cy + 0.17), (cx - 0.165, cy + 0.07)])), BONE, INK, 0.014)
    for e in (-1, 1):
        b.poly(b.round(q([(cx + e * 0.03, cy - 0.02), (cx + e * 0.085, cy - 0.085), (cx + e * 0.155, cy - 0.05), (cx + e * 0.13, cy + 0.02), (cx + e * 0.07, cy + 0.03)])), "#5a4a6a"); disc(b, cx + e * 0.088, cy - 0.022, 0.031, INK); disc(b, cx + e * 0.088, cy - 0.022, 0.022, GLARE); disc(b, cx + e * 0.083, cy - 0.020, 0.010, INK)
    b.poly(q([(cx - 0.115, cy + 0.075), (cx + 0.115, cy + 0.075), (cx + 0.055, cy + 0.150), (cx - 0.055, cy + 0.150)]), INK)
    for k in range(9):
        x = cx - 0.096 + 0.024 * k; b.poly(q([(x - 0.010, cy + 0.075), (x + 0.010, cy + 0.075), (x, cy + 0.112)]), BONE)
    disc(b, cx, cy + 0.060, 0.026, "#ff6a80", INK, 0.008)
    for e in (-1, 0, 1):                                                                       # the crown is made of cones
        x, y = cx + e * 0.082, cy - 0.135 + 0.018 * abs(e); b.poly(q([(x - 0.040, y), (x - 0.008, y - 0.125), (x + 0.008, y - 0.125), (x + 0.040, y)]), SODIUM, INK, 0.010); b.poly(q([(x - 0.028, y - 0.040), (x - 0.018, y - 0.080), (x + 0.018, y - 0.080), (x + 0.028, y - 0.040)]), BONE)
    for e in (-1, 1):
        for k in range(3):
            b.line(q([(cx + e * 0.07, cy + 0.055 + 0.008 * k), (cx + e * 0.27, cy + 0.025 + 0.035 * k)]), INK, 0.005)
    for x, y in ((0.12, 0.13), (0.88, 0.13), (0.14, 0.40), (0.86, 0.40)):
        bone(b, (x - 0.05, y - 0.03), (x + 0.05, y + 0.03), 0.020); bone(b, (x - 0.05, y + 0.03), (x + 0.05, y - 0.03), 0.020)
    return b


def m_arrows(w, h):
    """Curve ahead. And behind."""
    b = Brush(w, h, INK)
    for k in range(-1, 9):
        x = k * 0.125; c = (AMBER, SODIUM, AMBER, UV)[k % 4]; b.poly(q([(x, 0.02), (x + 0.060, 0.02), (x + 0.150, 0.25), (x + 0.060, 0.48), (x, 0.48), (x + 0.090, 0.25)]), c)
    return b


def m_lamps(w, h):
    """Headlights in the rear mirror."""
    b = Brush(w, h, NIGHT); b.dots(lambda x, y: 0.5 * (1 - y), VIOLET, 0.024)
    for j in range(4):
        for i in range(-1, 6):
            x, y = (i + 0.5 * (j % 2)) * 0.2 + 0.1, 0.070 + 0.122 * j
            for e in (-1, 1):
                disc(b, x + e * 0.036, y, 0.036, INK); disc(b, x + e * 0.036, y, 0.029, SODIUM); disc(b, x + e * 0.036, y, 0.021, GLARE if (i + j) % 5 else "#ff3048")
            b.line(q([(x - 0.070, y - 0.050), (x - 0.012, y - 0.026)]), INK, 0.013); b.line(q([(x + 0.070, y - 0.050), (x + 0.012, y - 0.026)]), INK, 0.013)
    return b


def m_teeth(w, h):
    b = Brush(w, h, SODIUM); flames(b, 0.20, 0.17, 12, (AMBER, GLARE), 7, 0.006); b.poly(q([(0, 0.165), (1, 0.165), (1, 0.40), (0, 0.40)]), INK)
    for k in range(13):
        x = k / 12; b.poly(q([(x - 0.044, 0.160), (x + 0.044, 0.160), (x, 0.300)]), BONE, INK, 0.008); b.poly(q([(x + 0.0417 - 0.044, 0.405), (x + 0.0417 + 0.044, 0.405), (x + 0.0417, 0.275)]), BONE, INK, 0.008)
    b.line(q([(0, 0.160), (1, 0.160)]), UV, 0.026); b.poly(q([(0, 0.395), (1, 0.395), (1, 0.52), (0, 0.52)]), UV)
    for k in range(-1, 14):
        b.poly(q([(k * 0.0833, 0.52), (k * 0.0833 + 0.042, 0.52), (k * 0.0833 + 0.090, 0.408), (k * 0.0833 + 0.048, 0.408)]), INK)
    return b


CELLS = [(m_ghost, lambda a: weather(a, 61, "none", "#8a8294", 0.30)), (m_moth, lambda a: weather(a, 62, "none", "#8a8294", 0.30)), (m_rider, lambda a: weather(a, 63, "none", "#8a8294", 0.30)), (m_snake, lambda a: weather(a, 64, "none", "#8a8294", 0.30)),
         (m_possum, lambda a: weather(a, 65, "none", "#8a8294", 0.30)), (m_arrows, lambda a: weather(a, 66, "none", "#8a8294", 0.20)), (m_lamps, lambda a: weather(a, 67, "none", "#8a8294", 0.20)), (m_teeth, lambda a: weather(a, 68, "none", "#8a8294", 0.20))]


def mural_material(mf):
    rev = ck.atlas_texture("sk_murals", CELLS, 2, 4, (2048, 2048), open(__file__).read())
    return mf.Material("coat_mural_metal", gen="sk_murals", params=dict(rev=rev), tile=1.0, size=2048, roughness=1.0, metallic=0.0, normal=0.0)


# ------------------------------------------------------------------------------------------------ the base map's surfaces: pale paper, black ink. The lamps do the coloring
def _road(size=512, seed=0, paper="#d9d0e6", ink="#150a2e", rev=0, **_):
    """Thirteen metres of freeway: fat arrows down the middle lane, tire tread down the other two, everything driven over for years."""
    X, Y = nz.grid(size); m = tg.n01(size, 4, 5, seed, warp=0.6); fine = tg.n01(size, 30, 3, seed + 1); grit = tg.smooth(0.60, 0.82, tg.n01(size, 44, 2, seed + 5)); cr = tg._cracks(size, seed + 7, density=6, width=0.006); x, v = X * 13.0, Y * 13.0
    a = tg.rgb(paper) * (0.80 + 0.20 * m[..., None]) * (0.90 + 0.14 * fine[..., None]); a = a * (1 - 0.16 * grit[..., None]); aa = 0.035; step = lambda d: np.clip(d / aa + 0.5, 0, 1)  # noqa: E731
    arrow = step(1.05 - np.abs(np.mod(x + np.abs(v - 6.6) * 1.15, 6.5) - 2.2)) * step(1.62 - np.abs(v - 6.6)); tread = np.zeros_like(x)
    for c in (2.75, 10.35):
        d = v - c; lug = step(0.30 - np.abs(np.mod(x + np.abs(d) * 0.9, 1.3) - 0.65)); tread = np.maximum(tread, lug * step(1.20 - np.abs(d)) * step(np.abs(d) - 0.13)); tread = np.maximum(tread, step(0.06 - np.abs(np.abs(d) - 1.36)))
    wear = tg.smooth(0.22, 0.52, tg.n01(size, 6, 4, seed + 15, warp=0.8)); ink_ = np.maximum(arrow * (0.25 + 0.75 * wear), tread * (0.10 + 0.86 * tg.smooth(0.28, 0.60, tg.n01(size, 4, 4, seed + 19, warp=0.6))))
    line = np.maximum(step(0.11 - np.abs(v - 4.55)), step(0.11 - np.abs(v - 8.65))); rim = np.maximum(step(0.24 - np.abs(v - 4.55)), step(0.24 - np.abs(v - 8.65))) * (1 - line); edge = np.maximum(step(0.62 - v), step(v - 12.38)) * step(0.55 - np.abs(np.mod(x + v, 2.166) - 1.08))
    ink_ = np.maximum(ink_, np.maximum(rim * 0.8, edge) * (0.4 + 0.6 * wear)); patch = tg.smooth(0.62, 0.66, tg.n01(size, 2, 2, seed + 12, warp=0.3)); a = a * (1 - 0.18 * patch[..., None]); a = tg.mix(a, tg.rgb(ink) * np.ones_like(a), ink_ * 0.94); a = a * (1 - 0.45 * cr[..., None])
    return tg.out(a, m * 0.2 + fine * 0.2 - cr * 0.6 + 0.1 * ink_, 0.80 - 0.25 * ink_, 0.0, 1 - 0.25 * cr)


def _lot(size=512, seed=0, paper="#d2c8e0", ink="#1a0d36", rev=0, **_):
    """The ground under a freeway, printed: ink dots that swell into oil and shrink to nothing."""
    X, Y = nz.grid(size); m = tg.n01(size, 5, 5, seed, warp=0.7); fine = tg.n01(size, 28, 3, seed + 1); cr = tg._cracks(size, seed + 7, density=5, width=0.004); a = tg.rgb(paper) * (0.80 + 0.20 * m[..., None]) * (0.92 + 0.12 * fine[..., None]); n = 26
    u, v = X * n, Y * n; row = np.floor(v); u = u + 0.5 * np.mod(row, 2); tone = tg.n01(size, 2, 3, seed + 21, warp=0.8); r = 0.66 * tg.smooth(0.40, 0.86, tone); d = np.hypot(np.mod(u, 1) - 0.5, np.mod(v, 1) - 0.5); dot = np.clip((r - d) / 0.07 + 0.5, 0, 1) * (r > 0.03)
    a = tg.mix(a, tg.rgb(ink) * np.ones_like(a), dot * 0.90); a = a * (1 - 0.6 * cr[..., None]); return tg.out(a, m * 0.2 + fine * 0.25 - cr * 0.6, 0.88 - 0.3 * dot, 0.0, 1 - 0.25 * cr)


def register(mf, G):
    """New paper on the base map's own surfaces. G: the namespace of build_sodium_knot."""
    code = ck.source_hash(_road, _lot); tg.GENERATORS.update(sk2_road=_road, sk2_lot=_lot); G["road_m"].gen, G["road_m"].params = "sk2_road", dict(rev=code); G["lot_m"].gen, G["lot_m"].params, G["lot_m"].tile = "sk2_lot", dict(rev=code), 20.0
    G["conc"].params.update(color="#e9e0f2", stain="#5a2a6a"); G["steel"].params.update(color="#f4ecdf", chip="#4a1f3a"); G["scrap"].params.update(color="#efe6e0", rust=0.35); G["spray"].params.update(code=str(G["spray"].params.get("code")) + "coat2")


if __name__ == "__main__":
    import sys
    from PIL import Image
    if sys.argv[1] == "sky":
        paint_sky(sys.argv[2])
    elif sys.argv[1] == "tex":
        T = [np.asarray(f(512)["albedo"]) for f in (_road, _lot)]; T = [np.tile(t, (2, 2, 1)) for t in T]; L = np.concatenate(T, 1); k = np.array([1.5, 0.92, 0.18]); u = np.array([0.43, 0.33, 0.90]); Image.fromarray((np.clip(np.concatenate([L, L * k * 1.2, L * u * 1.2], 0)[::2, ::2], 0, 1) * 255).astype(np.uint8)).save(sys.argv[2])
    else:
        A = np.concatenate([np.concatenate([p(f(1024, 512).array()) for f, p in CELLS[k:k + 2]], 1) for k in (0, 2, 4, 6)]); Image.fromarray((A * 255).astype(np.uint8)).save(sys.argv[2])
