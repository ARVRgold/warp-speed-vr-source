"""Painted things for LULLABY's second coat: the nursery at 3 a.m. Wallpaper in the light of a night-light (the sky), the mural
atlas (2 x 4 cells), a child's crayon drawings for the floor (cutouts), the quilt the music box stands on."""
import math

import numpy as np
from PIL import Image

import coatkit_c as ck
from coatkit_c import Brush, Sky, rgb, smooth, weather
from coat_starwell_art import Cut, bolt, bone, disc, eye, q, rays
from mapforge import noise as nz

INK, PLUM, GRAPE, LILAC, MIST, MILK, PINK, CHERRY, WINE, BUTTER = "#1d0b2e", "#3a1a5c", "#6b45b4", "#ab8cf2", "#d9cbfb", "#fff4e8", "#ffb3c4", "#ef1f4b", "#9c0f3a", "#ffd873"
LAMP = (208.0, 24.0)


# ================================================================================================= sky
def _sheet(s, az, el, size, turn=0.0):
    """Flat coordinates (degrees / size, y up) round a direction, and where they are valid."""
    d = s.dir(az, el); right = ck.unit(np.cross([0, 1.0, 0], d)); up = np.cross(d, right); f = s.x * d[0] + s.y * d[1] + s.z * d[2]; k = 57.29578 / np.maximum(f, 0.2) / size; X, Y = (s.x * right[0] + s.y * right[1] + s.z * right[2]) * k, (s.x * up[0] + s.y * up[1] + s.z * up[2]) * k; c, w = math.cos(math.radians(turn)), math.sin(math.radians(turn))
    return X * c + Y * w, Y * c - X * w, f > 0.55


def _in(P, X, Y):
    """Even-odd test, soft edge comes from the grain of the dots."""
    P = np.asarray(P, float); ins = np.zeros(X.shape, bool)
    for (x0, y0), (x1, y1) in zip(P, np.roll(P, -1, 0)):
        if y0 != y1:
            ins ^= ((Y >= min(y0, y1)) & (Y < max(y0, y1))) & (X < (Y - y0) * (x1 - x0) / (y1 - y0) + x0)
    return ins


SHEEP = [(-1.0, 0.05), (-0.92, 0.38), (-0.70, 0.36), (-0.62, 0.62), (-0.35, 0.52), (-0.18, 0.74), (0.08, 0.56), (0.32, 0.70), (0.45, 0.48), (0.62, 0.42), (0.60, 0.05), (0.48, -0.22), (0.20, -0.32), (-0.05, -0.24), (-0.35, -0.36), (-0.62, -0.26), (-0.85, -0.22)]
HEAD = [(0.42, 0.30), (0.62, 0.52), (0.88, 0.46), (1.12, 0.14), (1.08, -0.08), (0.86, -0.10), (0.60, 0.04)]
BAT = [(0, 0.22), (0.10, 0.40), (0.16, 0.20), (0.45, 0.42), (0.98, 0.34), (0.80, 0.10), (0.74, -0.16), (0.55, 0.0), (0.38, -0.20), (0.22, -0.02), (0, -0.34)]
BAT = BAT + [(-x, y) for x, y in BAT[-2:0:-1]]


def paint_sky(path):
    """The wall behind the crib: striped paper, sheep that jump and are not sorry, and a plug-in moon that throws bats on the ceiling."""
    s = Sky(); e = s.el; A = np.radians(s.az); g = s.angle(*LAMP); warm = smooth(125, 10, g); dark = smooth(95, 175, g)
    s.c = s.ramp([(-90, "#2a1145"), (-6, "#3a1a5c"), (0, "#8a66d8"), (18, "#9a77e6"), (38, "#8260cf"), (52, "#5a3aa0"), (68, "#371c68"), (90, "#200c3c")])
    stripe = (np.floor(s.az / 7.5).astype(int) % 2 == 0) & (e > 0) & (e < 47); s.paint("#7f5cd0", stripe * 0.80)
    thin = np.abs((s.az / 7.5) % 1.0 - 0.5) < 0.05; s.paint(MIST, (thin & stripe) * 0.45)
    s.paint(PINK, 0.75 * s.halftone(np.clip(warm * 1.15 - 0.25, 0, 1) * smooth(60, 10, np.abs(e)) * 0.62, 1.25)); s.paint(INK, 0.55 * s.halftone(dark * 0.62 * smooth(-2, 6, e), 1.4))
    # motifs in rows, half a step apart: sheep in the air, bats, milk teeth
    for row, (el, n, off) in enumerate(((11.0, 16, 0.0), (24.5, 16, 0.5), (37.0, 14, 0.0))):
        for k in range(n):
            az = (k + off) * 360.0 / n; lit = 1 - 0.45 * float(smooth(95, 170, np.degrees(np.arccos(np.clip(s.dir(az, el) @ s.dir(*LAMP), -1, 1))))); sheep = (k + row) % 2 == 0
            if np.degrees(np.arccos(np.clip(s.dir(az, el) @ s.dir(*LAMP), -1, 1))) < 15:
                continue
            X, Y, ok = _sheet(s, az, el, 5.6 if sheep else 4.4, (-14 if (k // 2) % 2 else 12) if sheep else 0)
            if not ok.any():
                continue
            if sheep:
                fl = 1 if (k // 2) % 2 else -1; X = X * fl
                for grow, col in ((1.16, INK), (1.0, MILK)):
                    s.paint(col, (ok & _in(np.asarray(SHEEP) * grow, X, Y)) * lit if col != INK else (ok & _in(np.asarray(SHEEP) * grow, X, Y)) * 0.9)
                for x0, x1 in ((-0.62, -0.95), (-0.38, -0.62), (0.18, 0.46), (0.38, 0.78)):
                    s.paint(INK, (ok & _in([(x0 - 0.07, -0.22), (x0 + 0.08, -0.22), (x1 + 0.06, -0.72), (x1 - 0.08, -0.70)], X, Y)) * 0.95)
                s.paint(INK, (ok & _in(HEAD, X, Y)) * 0.97); s.paint(CHERRY, (ok & _in([(0.50, 0.46), (0.44, 0.86), (0.60, 0.62), (0.66, 0.98), (0.76, 0.62), (0.92, 0.84), (0.90, 0.46)], X, Y)) * lit)
                s.paint(MILK, (ok & (np.hypot(X - 0.86, Y - 0.24) < 0.085)) * lit); s.paint(INK, ok & (np.hypot(X - 0.89, Y - 0.24) < 0.035))
            else:
                s.paint(INK, (ok & _in(np.asarray(BAT) * 1.12, X, Y)) * 0.9); s.paint(CHERRY if (k + row) % 4 == 1 else GRAPE, (ok & _in(np.asarray(BAT) * 0.93, X, Y)) * lit)
                for sx in (-1, 1):
                    s.paint(BUTTER, (ok & (np.hypot(X - sx * 0.065, Y - 0.12) < 0.035)))
    # picture rail with a frieze of teeth, then the ceiling with what the lamp throws on it
    s.paint(INK, smooth(46.4, 46.6, e) * smooth(50.9, 50.7, e)); s.paint(MILK, smooth(47.0, 47.2, e) * smooth(48.0, 47.8, e) * 0.95); tri = np.abs((s.az / 4.5) % 1 - 0.5) * 2; s.paint(MILK, ((e > 48.4) & (e < 48.4 + 2.0 * tri)) * 0.95)
    r = np.random.default_rng(5)
    for k in range(34):
        az, el, z = r.uniform(0, 360), np.degrees(np.arcsin(r.uniform(0.80, 0.995))), r.uniform(1.6, 3.6); X, Y, ok = _sheet(s, az, el, z, r.uniform(0, 360)); lit = 0.45 + 0.5 * float(smooth(120, 40, np.degrees(np.arccos(np.clip(s.dir(az, el) @ s.dir(*LAMP), -1, 1)))))
        P = [((1.0 if j % 2 == 0 else 0.42) * math.sin(math.pi * j / 5), (1.0 if j % 2 == 0 else 0.42) * math.cos(math.pi * j / 5)) for j in range(10)]; s.paint(BUTTER if k % 3 else PINK, (ok & (e > 52) & _in(P, X, Y)) * lit)
    # the night-light: a crescent with a bad tooth, plugged into the wall
    X, Y, ok = _sheet(s, *LAMP, 1.0); f = g < 45
    for k, (R, c, w) in enumerate(((34, PINK, 0.30), (24, "#ffcf9a", 0.42), (16, BUTTER, 0.55))):
        s.paint(c, w * s.halftone(smooth(R, R * 0.35, g) * 0.80, (1.5, 1.15, 0.9)[k]) * (e > 0))
    cres = lambda b: ok & f & (np.hypot(X, Y) < 9.0 + b) & (np.hypot(X - 4.6, Y - 1.6) > 7.0 - b)  # noqa: E731
    s.paint(INK, cres(0.65)); s.paint("#ffe9a6", cres(0.0)); s.paint("#ffc65a", cres(0.0) * s.halftone(smooth(1.0, -9.0, X + 0.4 * Y) * 0.55, 0.62)); s.paint(INK, ok & f & (np.hypot((X + 4.6) / 1.25, (Y - 2.4) / 0.62) < 1)); s.paint(CHERRY, ok & f & (np.hypot(X + 4.3, Y - 2.4) < 0.42))
    s.paint(INK, ok & f & cres(-0.2) & _in([(-6.8, -2.0), (-3.2, -3.4), (-1.4, -3.6), (-2.2, -5.2), (-4.6, -4.8)], X, Y)); s.paint(MILK, ok & f & _in([(-4.9, -2.7), (-3.9, -3.1), (-4.0, -4.1), (-4.7, -3.8)], X, Y)); s.paint(MILK, ok & f & _in([(-3.2, -4.8), (-2.4, -5.0), (-2.8, -3.9)], X, Y))
    s.paint(INK, (ok & f & (np.abs(X + 0.5) < 0.45) & (Y < -8.6) & (e > 0)) * 0.9)                # its cable
    # skirting board along the horizon, scuffed
    s.paint(INK, smooth(3.4, 3.2, e) * (e > -8)); s.paint(MILK, smooth(2.8, 2.6, e) * smooth(-7, -6.8, e) * (0.62 + 0.38 * warm)); s.paint(LILAC, ((e > 1.2) & (e < 1.7)) * 0.9); s.paint("#3a1a5c", smooth(-3.0, -7.0, e)); del A; s.save(path, 0.006)


# ================================================================================================= murals (y counted in widths: 0..0.5)
def stitch(b, pts, c=MILK, w=0.007, L=0.017, gap=0.013):
    """A dashed line."""
    p = np.asarray(pts, float); s_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; at = lambda d: (np.interp(d, s_, p[:, 0]), np.interp(d, s_, p[:, 1])); d = 0.004  # noqa: E731
    while d + L < s_[-1]:
        b.line(q([at(d), at(d + L)]), c, w); d += L + gap


def button(b, x, y, r, c, ink=INK):
    disc(b, x, y, r, c, ink, r * 0.16); disc(b, x, y, r * 0.66, c, ink, r * 0.07)
    for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        disc(b, x + u * r * 0.22, y + v * r * 0.22, r * 0.11, ink)


def m_bear(w, h):
    """Bear, half of him already honest."""
    b = Brush(w, h, CHERRY); rays(b, 0.5, 0.27, 19, CHERRY, "#d2123c"); b.dots(lambda x, y: 0.55 * smooth(0.30, 0.55, abs(x - 0.5)), WINE, 0.02)
    for e in (-1, 1):
        disc(b, 0.5 + e * 0.155, 0.095, 0.070, LILAC if e < 0 else MILK, INK, 0.012); disc(b, 0.5 + e * 0.155, 0.10, 0.036, PINK if e < 0 else INK)
    face = [(0.29, 0.26), (0.31, 0.13), (0.41, 0.062), (0.5, 0.05), (0.59, 0.062), (0.69, 0.13), (0.71, 0.26), (0.67, 0.38), (0.58, 0.455), (0.5, 0.465), (0.42, 0.455), (0.33, 0.38)]; b.poly(b.round(q(face)), LILAC, INK, 0.014)
    half = [p for p in b.round([(x, y) for x, y in face], 14) if p[0] >= 0.5]; half = sorted(half, key=lambda p: math.atan2(p[1] - 0.26, p[0] - 0.4999)); b.poly(q([(0.5, 0.05)] + half + [(0.5, 0.465)]), MILK, INK, 0.012); b.dots(lambda x, y: 0.55 * smooth(0.46, 0.30, x) * (((x - 0.5) / 0.20) ** 2 + ((y / 2 - 0.26) / 0.20) ** 2 < 1) * (x < 0.49), GRAPE, 0.013, (0.29, 0.1, 0.49, 0.94))
    button(b, 0.41, 0.225, 0.040, BUTTER); disc(b, 0.595, 0.225, 0.050, INK, None, 0, 0.056); disc(b, 0.595, 0.232, 0.015, CHERRY); disc(b, 0.5, 0.315, 0.030, INK, None, 0, 0.022); b.poly(q([(0.51, 0.375), (0.665, 0.355), (0.635, 0.405), (0.51, 0.425)]), INK)
    for k in range(5):
        x = 0.517 + 0.028 * k; b.poly(q([(x, 0.374 - 0.004 * k), (x + 0.023, 0.371 - 0.004 * k), (x + 0.022, 0.418 - 0.005 * k), (x + 0.001, 0.421 - 0.004 * k)]), MILK)
    b.line(q([(0.5, 0.335), (0.5, 0.375), (0.445, 0.392), (0.40, 0.375)]), INK, 0.010); stitch(b, [(0.5, 0.055), (0.505, 0.20)], INK, 0.008, 0.012, 0.012)
    for k in range(6):
        y = 0.085 + 0.022 * k; b.line(q([(0.484, y), (0.518, y + 0.006)]), INK, 0.006)
    for x, y in ((0.12, 0.13), (0.88, 0.13), (0.11, 0.38), (0.89, 0.38)):
        bone(b, (x - 0.05, y + 0.03), (x + 0.05, y - 0.03), 0.020, MILK)
    return b


def m_bat(w, h):
    """Bat with dummy."""
    b = Brush(w, h, "#7b55cb"); b.dots(lambda x, y: 0.62 * smooth(0.15, 0.62, math.hypot(x - 0.5, (y - 0.5) * 0.5)), PLUM, 0.021); disc(b, 0.5, 0.25, 0.215, BUTTER, INK, 0.010); b.dots(lambda x, y: 0.5 * smooth(0.42, 0.62, y) * (math.hypot(x - 0.5, (y - 0.5) * 0.5) < 0.20), "#f2a24a", 0.013, (0.28, 0.4, 0.72, 0.94))
    for e in (-1, 1):
        w_ = [(0.5 + e * 0.08, 0.20), (0.5 + e * 0.17, 0.10), (0.5 + e * 0.30, 0.055), (0.5 + e * 0.46, 0.085), (0.5 + e * 0.42, 0.20), (0.5 + e * 0.43, 0.32), (0.5 + e * 0.345, 0.265), (0.5 + e * 0.28, 0.36), (0.5 + e * 0.20, 0.285), (0.5 + e * 0.10, 0.36)]; b.poly(q(w_), INK, INK, 0.008)
        for p in ((0.46, 0.085), (0.43, 0.32), (0.28, 0.36)):
            b.line(q([(0.5 + e * 0.17, 0.10), (0.5 + e * p[0], p[1])]), GRAPE, 0.007)
        b.poly(q([(0.5 + e * 0.02, 0.13), (0.5 + e * 0.075, 0.025), (0.5 + e * 0.10, 0.15)]), INK); b.poly(q([(0.5 + e * 0.045, 0.11), (0.5 + e * 0.072, 0.06), (0.5 + e * 0.085, 0.12)]), PINK)
    disc(b, 0.5, 0.225, 0.120, INK); eye(b, 0.452, 0.19, 0.044, CHERRY, (0.3, 0.5)); eye(b, 0.548, 0.19, 0.044, CHERRY, (-0.3, 0.5), GRAPE); b.poly(b.round(q([(0.43, 0.285), (0.47, 0.262), (0.5, 0.275), (0.53, 0.262), (0.57, 0.285), (0.53, 0.312), (0.5, 0.302), (0.47, 0.312)])), PINK, INK, 0.007); disc(b, 0.5, 0.288, 0.020, CHERRY, INK, 0.006); disc(b, 0.5, 0.345, 0.036, INK); disc(b, 0.5, 0.345, 0.032, MILK); disc(b, 0.5, 0.345, 0.019, INK)
    for e in (-1, 1):
        b.poly(q([(0.5 + e * 0.052, 0.300), (0.5 + e * 0.072, 0.292), (0.5 + e * 0.063, 0.335)]), MILK)
    for x, y in ((0.07, 0.43), (0.93, 0.43), (0.23, 0.45), (0.77, 0.45), (0.05, 0.06), (0.95, 0.05)):
        b.poly(q([(x + (0.026 if k % 2 == 0 else 0.011) * math.sin(math.pi * k / 5), y - (0.026 if k % 2 == 0 else 0.011) * math.cos(math.pi * k / 5)) for k in range(10)]), MILK, INK, 0.004)
    return b


def sheep(b, x, y, s, flip, hair, dead=False):
    P = lambda pts: q([(x + flip * u * s, y - v * s) for u, v in pts])  # noqa: E731
    for x0, x1 in ((-0.62, -0.95), (-0.36, -0.60), (0.20, 0.48), (0.42, 0.80)):
        b.line(P([(x0, -0.15), (x1, -0.74)]), INK, 0.17 * s)
    b.poly(b.round(P(SHEEP), 6), MILK, INK, 0.10 * s); b.poly(b.round(P([(0.50, 0.46), (0.56, 0.44)] + HEAD[1:]), 6), INK)
    for k in range(5):
        a = -0.6 + 0.42 * k; b.poly(P([(0.60 + 0.07 * k, 0.40), (0.66 + 0.30 * math.sin(a), 0.98 + 0.12 * math.cos(3 * a)), (0.72 + 0.07 * k, 0.42)]), hair, INK, 0.03 * s)
    if dead:
        b.line(P([(0.78, 0.32), (0.94, 0.16)]), MILK, 0.05 * s); b.line(P([(0.78, 0.16), (0.94, 0.32)]), MILK, 0.05 * s)
    else:
        disc(b, x + flip * 0.86 * s, y - 0.24 * s, 0.105 * s, MILK); disc(b, x + flip * 0.90 * s, y - 0.24 * s, 0.045 * s, INK)
    b.line(P([(-0.6, 0.12), (-0.42, 0.26), (-0.26, 0.10)]), MIST, 0.05 * s); b.line(P([(-0.10, 0.28), (0.08, 0.40), (0.22, 0.22)]), MIST, 0.05 * s)


def m_sheep(w, h):
    """Four of them. One did not clear the fence."""
    b = Brush(w, h, PLUM); b.dots(lambda x, y: 0.65 * smooth(1.0, 0.25, y), "#54309a", 0.021); b.poly(q([(0, 0.40), (0.25, 0.375), (0.55, 0.395), (1, 0.37), (1, 0.52), (0, 0.52)]), CHERRY, INK, 0.010); b.dots(lambda x, y: 0.6 * smooth(0.80, 1.0, y), WINE, 0.016, (0, 0.80, 1, 1))
    for k in range(3):
        x = 0.44 + 0.055 * k; b.poly(q([(x, 0.43), (x, 0.235), (x + 0.016, 0.215), (x + 0.032, 0.235), (x + 0.032, 0.43)]), MILK, INK, 0.007)
    for y in (0.275, 0.350):
        b.poly(q([(0.41, y), (0.62, y - 0.006), (0.62, y + 0.022), (0.41, y + 0.028)]), MILK, INK, 0.006)
    sheep(b, 0.13, 0.31, 0.105, 1, CHERRY); sheep(b, 0.375, 0.12, 0.105, 1, BUTTER); sheep(b, 0.665, 0.13, 0.105, 1, PINK); sheep(b, 0.86, 0.385, 0.100, -1, LILAC, True)
    t = np.linspace(0, 1, 40); arc_ = [(0.13 + 0.62 * u, 0.20 - 0.19 * math.sin(math.pi * min(1, u * 1.05))) for u in t]; stitch(b, arc_[4:-2], BUTTER, 0.005, 0.010, 0.014); return b


def m_bunny(w, h):
    """Two heads are better."""
    b = Brush(w, h, MILK); rays(b, 0.5, 0.42, 23, MILK, "#ffd9dc"); b.dots(lambda x, y: 0.6 * smooth(0.26, 0.55, abs(x - 0.5)), PINK, 0.02)
    for e, c in ((-1, LILAC), (1, CHERRY)):
        cx = 0.5 + e * 0.165
        for j, t in ((-1, -0.10), (1, 0.12)):
            ex = cx + j * 0.045; tip = (ex + e * 0.02 + t * 0.35 + (0.05 * e if j == e else 0), 0.025 if j != e else 0.07); b.poly(b.round(q([(ex - 0.032, 0.18), ((ex + tip[0]) / 2 - 0.036, 0.10), (tip[0], tip[1]), ((ex + tip[0]) / 2 + 0.036, 0.10), (ex + 0.032, 0.18)])), c, INK, 0.011); b.line(q([(ex, 0.155), ((ex + tip[0]) / 2, 0.10), (tip[0] * 0.8 + ex * 0.2, tip[1] + 0.03)]), PINK if e < 0 else WINE, 0.017)
        b.poly(b.round(q([(cx - 0.105, 0.24), (cx - 0.075, 0.165), (cx, 0.140), (cx + 0.075, 0.165), (cx + 0.105, 0.24), (cx + 0.085, 0.315), (cx, 0.345), (cx - 0.085, 0.315)])), c, INK, 0.012)
        if e < 0:
            button(b, cx - 0.042, 0.225, 0.028, BUTTER); b.line(q([(cx + 0.02, 0.205), (cx + 0.065, 0.245)]), INK, 0.011); b.line(q([(cx + 0.065, 0.205), (cx + 0.02, 0.245)]), INK, 0.011)
        else:
            eye(b, cx - 0.040, 0.222, 0.033, BUTTER, (0.2, 0.3)); eye(b, cx + 0.042, 0.226, 0.026, LILAC, (-0.4, 0.2), WINE)
        b.poly(q([(cx - 0.012, 0.262), (cx + 0.012, 0.262), (cx, 0.276)]), INK); b.line(q([(cx - 0.05, 0.288), (cx - 0.02, 0.298), (cx, 0.284), (cx + 0.02, 0.298), (cx + 0.05, 0.288)]), INK, 0.007)
        for j in (0, 1):
            b.poly(q([(cx - 0.013 + 0.0135 * j, 0.294), (cx - 0.001 + 0.0135 * j, 0.294), (cx - 0.001 + 0.0135 * j, 0.322), (cx - 0.013 + 0.0135 * j, 0.322)]), MILK, INK, 0.003)
    b.poly(b.round(q([(0.33, 0.52), (0.345, 0.38), (0.42, 0.335), (0.5, 0.35), (0.58, 0.335), (0.655, 0.38), (0.67, 0.52)])), GRAPE, INK, 0.013); stitch(b, [(0.5, 0.35), (0.505, 0.42), (0.495, 0.5)], MILK, 0.009)
    for k in range(5):
        b.line(q([(0.478, 0.372 + 0.026 * k), (0.526, 0.378 + 0.026 * k)]), MILK, 0.006)
    bolt(b, 0.09, 0.26, 0.95, CHERRY); bolt(b, 0.91, 0.26, 0.95, CHERRY, INK, -1); return b


def m_milk(w, h):
    """Milk. Keep away from children."""
    b = Brush(w, h, INK); rays(b, 0.5, 0.25, 15, INK, PLUM); b.dots(lambda x, y: 0.6 * smooth(0.55, 1.05, y), CHERRY, 0.022)
    for p0, p1 in (((0.18, 0.41), (0.82, 0.10)), ((0.82, 0.41), (0.18, 0.10))):
        bone(b, p0, p1, 0.040, MILK, INK, 0.012)
    b.poly(b.round(q([(0.405, 0.46), (0.40, 0.24), (0.43, 0.185), (0.445, 0.15), (0.555, 0.15), (0.57, 0.185), (0.60, 0.24), (0.595, 0.46)]), 8), MILK, INK, 0.014); b.poly(q([(0.43, 0.125), (0.57, 0.125), (0.575, 0.165), (0.425, 0.165)]), CHERRY, INK, 0.011); b.poly(b.round(q([(0.455, 0.125), (0.47, 0.075), (0.485, 0.035), (0.515, 0.035), (0.53, 0.075), (0.545, 0.125)])), PINK, INK, 0.011)
    disc(b, 0.462, 0.30, 0.026, INK, None, 0, 0.030); disc(b, 0.538, 0.30, 0.026, INK, None, 0, 0.030); b.poly(q([(0.5, 0.33), (0.511, 0.352), (0.489, 0.352)]), INK)
    for k in range(5):
        b.line(q([(0.456 + 0.022 * k, 0.375), (0.456 + 0.022 * k, 0.415)]), INK, 0.008)
    b.line(q([(0.445, 0.395), (0.555, 0.395)]), INK, 0.006)
    for x, L in ((0.415, 0.03), (0.44, 0.06), (0.585, 0.045)):
        pass
    for x, y, r in ((0.12, 0.25, 0.022), (0.88, 0.25, 0.022), (0.30, 0.07, 0.014), (0.70, 0.07, 0.014), (0.30, 0.45, 0.018), (0.70, 0.45, 0.018)):
        b.poly(q([(x, y - 1.6 * r), (x + 0.95 * r, y + 0.2 * r), (x + 0.6 * r, y + r), (x - 0.6 * r, y + r), (x - 0.95 * r, y + 0.2 * r)]), MILK, INK, 0.005)
    return b


def m_quilt(w, h):
    """Grandmother's quilt: diamonds, teeth, one spider."""
    b = Brush(w, h, LILAC); n = 8; cw = 1.0 / n; pal = (CHERRY, GRAPE, MILK, "#8a64da", PINK, PLUM)
    for i in range(-1, n + 1):
        for j in range(-1, 5):
            for o in (0, 1):
                cx, cy = (i + 0.5 * o + 0.5) * cw, (j + 0.5 * o + 0.5) * cw; c = pal[(i * 2 + j * 3 + o) % len(pal)]; b.poly(q([(cx, cy - cw / 2), (cx + cw / 2, cy), (cx, cy + cw / 2), (cx - cw / 2, cy)]), c); k = 0.80
                for (u, v), (s_, t) in zip(((0, -1), (1, 0), (0, 1), (-1, 0)), ((1, 0), (0, 1), (-1, 0), (0, -1))):
                    stitch(b, [(cx + u * cw / 2 * k, cy + v * cw / 2 * k), (cx + s_ * cw / 2 * k, cy + t * cw / 2 * k)], MILK if c not in (MILK, PINK) else CHERRY, 0.0030, 0.008, 0.007)
                z = (i * 5 + j * 7 + o * 3) % 9
                if z == 0:
                    disc(b, cx, cy, 0.021, INK)
                    for a in range(8):
                        t = math.pi * (a + 0.5) / 4; b.line(q([(cx, cy), (cx + 0.030 * math.cos(t), cy + 0.022 * math.sin(t) - 0.008), (cx + 0.040 * math.cos(t), cy + 0.034 * math.sin(t))]), INK, 0.004)
                    disc(b, cx - 0.007, cy, 0.0045, CHERRY); disc(b, cx + 0.007, cy, 0.0045, CHERRY)
                elif z == 4:
                    b.poly(q([(cx - 0.018, cy - 0.018), (cx + 0.018, cy - 0.018), (cx + 0.014, cy + 0.006), (cx + 0.011, cy + 0.024), (cx + 0.004, cy + 0.008), (cx - 0.004, cy + 0.008), (cx - 0.011, cy + 0.024), (cx - 0.014, cy + 0.006)]), MILK if c not in (MILK, PINK) else INK)
    return b


def m_under(w, h):
    """What is under the bed: company."""
    b = Brush(w, h, "#140720"); b.dots(lambda x, y: 0.55 * smooth(0.75, 0.1, y), PLUM, 0.022); r = np.random.default_rng(4)
    for x, y, s_, c, gap in ((0.13, 0.20, 0.050, BUTTER, 1.25), (0.36, 0.30, 0.072, CHERRY, 1.3), (0.66, 0.18, 0.040, MILK, 1.35), (0.86, 0.31, 0.058, LILAC, 1.25), (0.55, 0.40, 0.026, BUTTER, 1.4), (0.245, 0.42, 0.024, PINK, 1.4), (0.92, 0.10, 0.022, CHERRY, 1.4)):
        for e in (-1, 1):
            u = x + e * s_ * gap * 0.62; a = e * 0.28; P = [(u + s_ * 0.62 * math.cos(t) * math.cos(a) - s_ * 0.46 * math.sin(t) * math.sin(a), y + s_ * 0.62 * math.cos(t) * math.sin(a) + s_ * 0.46 * math.sin(t) * math.cos(a)) for t in np.linspace(0, 6.28, 22)]; b.poly(q(P), c); b.poly(q([(u - 0.13 * s_, y), (u, y - 0.40 * s_), (u + 0.13 * s_, y), (u, y + 0.40 * s_)]), INK)
    t = np.linspace(0, 1, 13); x0, y0 = 0.255, 0.375; b.poly(q([(x0 + 0.21 * u, y0 + 0.05 * math.sin(math.pi * u) + (0.018 if k % 2 else -0.006)) for k, u in enumerate(t)] + [(x0 + 0.21 * u, y0 + 0.095 * math.sin(math.pi * u) + (0.0 if k % 2 else 0.018)) for k, u in reversed(list(enumerate(t)))]), MILK)
    for k in range(7):                                                                        # the fringe of the blanket
        pass
    b.poly(q([(0, 0), (1, 0), (1, 0.055), (0, 0.055)]), CHERRY, INK, 0.006)
    for k in range(40):
        x = 0.0125 + 0.025 * k; b.poly(q([(x - 0.011, 0.055), (x + 0.011, 0.055), (x + r.uniform(-0.006, 0.006), 0.085 + r.uniform(0, 0.012))]), CHERRY)
    stitch(b, [(0, 0.034), (1, 0.034)], MILK, 0.006); return b


def m_paper(w, h):
    """The wallpaper, close up."""
    b = Brush(w, h, "#9a78e6")
    for k in range(8):
        b.poly(q([(k / 8, 0), (k / 8 + 0.0625, 0), (k / 8 + 0.0625, 0.5), (k / 8, 0.5)]), "#8460d4"); b.line(q([(k / 8 + 0.0312, 0), (k / 8 + 0.0312, 0.5)]), MIST, 0.0035)
    for j in range(3):
        for i in range(5):
            x, y = (i + 0.5 * (j % 2)) * 0.25 + 0.0, 0.09 + 0.165 * j
            if (i + j) % 2:
                sheep(b, x, y, 0.062, 1 if j % 2 else -1, CHERRY)
            else:
                P = [(x + 0.055 * u, y - 0.055 * v) for u, v in BAT]; b.poly(q(P), INK, INK, 0.004); disc(b, x - 0.005, y - 0.006, 0.0025, BUTTER); disc(b, x + 0.005, y - 0.006, 0.0025, BUTTER)
    return b


CHIP = "#cbb6e8"
CELLS = [(m_bear, lambda a: weather(a, 61, "none", CHIP, 0.16)), (m_bat, lambda a: weather(a, 62, "none", CHIP, 0.16)), (m_sheep, lambda a: weather(a, 63, "none", CHIP, 0.16)), (m_bunny, lambda a: weather(a, 64, "none", CHIP, 0.16)),
         (m_milk, lambda a: weather(a, 65, "none", CHIP, 0.16)), (m_quilt, None), (m_under, None), (m_paper, lambda a: weather(a, 68, "none", "#f0e4ff", 0.22))]


def mural_material(mf):
    code = ck.source_hash(weather, stitch, button, sheep, Brush, eye, *[f for f, _ in CELLS]); ck.atlas_texture("ly_murals", CELLS, 2, 4, (2048, 2048), code)
    return mf.Material("coat_mural_metal", gen="ly_murals", params=dict(rev=code), tile=1.0, mapping="uv", size=2048, roughness=0.8, metallic=0.0, normal=0.0)


# ================================================================================================= crayon on the floor
class Crayon(Cut):
    """Wax on wood: every line is drawn three times and none of them agree."""
    def __init__(self, w, h, seed=0):
        Cut.__init__(self, w, h); self.r = np.random.default_rng(seed)

    def wax(self, pts, c, w=0.016, n=2, shake=0.004):
        p = np.asarray(pts, float); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; t = np.linspace(0, s[-1], max(3, int(s[-1] / 0.012))); P = np.stack([np.interp(t, s, p[:, k]) for k in (0, 1)], 1)
        for k in range(n):
            m = len(P); j = np.cumsum(self.r.normal(0, shake * 0.45, (m, 2)), 0); j -= np.linspace(0, 1, m)[:, None] * j[-1]; self.line(q(P + j * 0.7 + self.r.normal(0, shake * 0.5, 2)), c, w * (1.0 if k == 0 else 0.55))

    def scrub(self, pts, c, step=0.017, w=0.013, angle=35.0):
        """Coloring in, over the edge now and then."""
        P = np.asarray(pts, float); a = math.radians(angle); d, n = np.array([math.cos(a), math.sin(a)]), np.array([-math.sin(a), math.cos(a)]); u, v = P @ d, P @ n; lines = []
        for y in np.arange(v.min() + step * 0.4, v.max(), step):
            X = []
            for (u0, v0), (u1, v1) in zip(zip(u, v), zip(np.roll(u, -1), np.roll(v, -1))):
                if (v0 - y) * (v1 - y) < 0:
                    X.append(u0 + (u1 - u0) * (y - v0) / (v1 - v0))
            X.sort()
            for x0, x1 in zip(X[::2], X[1::2]):
                e = self.r.uniform(-0.006, 0.012, 2); lines.append((d * (x0 - e[0]) + n * y, d * (x1 + e[1]) + n * (y + self.r.uniform(-0.3, 0.6) * step)))
        for k, (p0, p1) in enumerate(lines):
            self.line(q([p0, p1]), c, w)
            if k + 1 < len(lines) and np.linalg.norm(p1 - lines[k + 1][k % 2 * 0 + 1]) < 0.09:
                self.line(q([p1, lines[k + 1][1]]), c, w * 0.8)


def ring_(x, y, r, n=22, ry=None):
    t = np.linspace(0, 2 * math.pi, n + 1); return [(x + r * math.cos(a), y + (ry or r) * math.sin(a)) for a in t]


def f_family(w, h):
    """My family. The tall one lives in the cupboard."""
    b = Crayon(w, h, 1); b.wax([(0.03, 0.45), (0.3, 0.44), (0.65, 0.455), (0.97, 0.44)], GRAPE, 0.018)
    for x, y0, H, c, k in ((0.14, 0.44, 0.27, CHERRY, 0), (0.31, 0.44, 0.23, LILAC, 1), (0.44, 0.44, 0.13, BUTTER, 2)):
        hd = y0 - H; b.wax([(x, y0 - H * 0.30), (x, hd + 0.035)], c, 0.018); b.wax([(x, y0 - H * 0.30), (x - 0.035, y0)], c); b.wax([(x, y0 - H * 0.30), (x + 0.035, y0)], c); b.wax([(x - 0.055, hd + 0.10 * (1.2 if k < 2 else 0.8)), (x, hd + 0.065), (x + 0.055, hd + 0.085)], c); b.scrub(ring_(x, hd, 0.034, 14), PINK); b.wax(ring_(x, hd, 0.036, 14), INK, 0.010); disc(b, x - 0.012, hd - 0.004, 0.005, INK); disc(b, x + 0.012, hd - 0.004, 0.005, INK); b.wax([(x - 0.015, hd + 0.012), (x, hd + 0.020), (x + 0.015, hd + 0.012)], INK, 0.006, 1)
    x = 0.74; b.scrub([(x - 0.075, 0.44), (x - 0.055, 0.13), (x, 0.045), (x + 0.055, 0.13), (x + 0.075, 0.44)], INK, 0.013, 0.015, 60)
    for e in (-1, 1):
        b.wax([(x + e * 0.05, 0.17), (x + e * 0.15, 0.23), (x + e * 0.165, 0.42)], INK, 0.018)
        for j in range(4):
            b.wax([(x + e * 0.165, 0.42), (x + e * (0.145 + 0.018 * j), 0.462)], INK, 0.007, 1)
        disc(b, x + e * 0.022, 0.115, 0.015, MILK); disc(b, x + e * 0.022, 0.118, 0.006, CHERRY)
    b.wax([(x - 0.04, 0.165), (x - 0.02, 0.18), (x, 0.165), (x + 0.02, 0.18), (x + 0.04, 0.165)], MILK, 0.010); return b


def f_house(w, h):
    """The house. It is on fire, and that is fine."""
    b = Crayon(w, h, 2); b.scrub([(0.33, 0.45), (0.33, 0.24), (0.67, 0.24), (0.67, 0.45)], LILAC); b.wax([(0.33, 0.45), (0.33, 0.24), (0.67, 0.24), (0.67, 0.45), (0.33, 0.45)], PLUM, 0.016); b.scrub([(0.29, 0.245), (0.5, 0.115), (0.71, 0.245)], CHERRY, angle=-20); b.wax([(0.28, 0.245), (0.5, 0.11), (0.72, 0.245), (0.28, 0.245)], WINE, 0.016)
    for x, y, s in ((0.36, 0.14, 1.0), (0.47, 0.095, 1.25), (0.60, 0.12, 1.05), (0.71, 0.18, 0.7)):
        for c, k in ((CHERRY, 1.0), (BUTTER, 0.55)):
            b.scrub([(x - 0.045 * s * k, y + 0.05 * s), (x - 0.05 * s * k, y - 0.01 * s * k), (x - 0.02 * s * k, y - 0.03 * s * k), (x, y - 0.09 * s * k), (x + 0.022 * s * k, y - 0.035 * s * k), (x + 0.05 * s * k, y - 0.02 * s * k), (x + 0.045 * s * k, y + 0.05 * s)], c, 0.011, 0.012, 80)
    b.scrub([(0.46, 0.45), (0.46, 0.34), (0.54, 0.34), (0.54, 0.45)], PLUM, 0.012, 0.012, 90)
    for x in (0.395, 0.605):
        b.scrub([(x - 0.03, 0.335), (x - 0.03, 0.28), (x + 0.03, 0.28), (x + 0.03, 0.335)], BUTTER); b.wax([(x - 0.032, 0.335), (x - 0.032, 0.278), (x + 0.032, 0.278), (x + 0.032, 0.335), (x - 0.032, 0.335)], PLUM, 0.010); b.wax([(x, 0.28), (x, 0.335)], PLUM, 0.007, 1)
    x, y = 0.12, 0.34; b.wax([(x, y + 0.03), (x, y + 0.07)], INK, 0.013); b.wax([(x, y + 0.07), (x - 0.03, 0.45)], INK, 0.012); b.wax([(x, y + 0.07), (x + 0.03, 0.45)], INK, 0.012); b.wax([(x - 0.05, y - 0.01), (x, y + 0.045), (x + 0.05, y - 0.01)], INK, 0.012); b.scrub(ring_(x, y, 0.030, 12), PINK); b.wax(ring_(x, y, 0.030, 12), INK, 0.009); b.wax([(x - 0.014, y + 0.008), (x, y + 0.016), (x + 0.014, y + 0.008)], INK, 0.006, 1); b.wax([(x + 0.05, y - 0.01), (x + 0.065, y - 0.055)], BUTTER, 0.012)
    b.wax([(0.03, 0.455), (0.5, 0.462), (0.97, 0.45)], GRAPE, 0.018); b.scrub(ring_(0.88, 0.10, 0.048, 16), BUTTER)
    for k in range(9):
        a = 2 * math.pi * k / 9; b.wax([(0.88 + 0.062 * math.cos(a), 0.10 + 0.062 * math.sin(a)), (0.88 + 0.092 * math.cos(a), 0.10 + 0.085 * math.sin(a))], BUTTER, 0.012, 1)
    return b


def f_monster(w, h):
    """He is nice. He only eats socks."""
    b = Crayon(w, h, 3); P = [(0.18, 0.44), (0.15, 0.30), (0.22, 0.17), (0.36, 0.09), (0.55, 0.08), (0.72, 0.14), (0.83, 0.27), (0.85, 0.44), (0.76, 0.385), (0.67, 0.45), (0.58, 0.39), (0.48, 0.45), (0.38, 0.39), (0.28, 0.45)]; b.scrub(P, CHERRY, 0.015, 0.015, 28); b.wax(P + P[:1], WINE, 0.018, 3)
    for k in range(7):
        x = 0.28 + 0.075 * k; y = 0.15 - 0.055 * math.sin(math.pi * (k + 0.5) / 7); b.wax([(x - 0.02, y + 0.01), (x, y - 0.065), (x + 0.022, y + 0.005)], PLUM, 0.015)
    for x, y, r in ((0.36, 0.20, 0.038), (0.50, 0.17, 0.050), (0.65, 0.21, 0.034)):
        b.scrub(ring_(x, y, r, 16), MILK, 0.010, 0.012); b.wax(ring_(x, y, r, 16), INK, 0.011); disc(b, x + 0.006, y + 0.006, r * 0.36, INK)
    M = [(0.30, 0.285), (0.50, 0.265), (0.71, 0.29), (0.66, 0.36), (0.50, 0.375), (0.35, 0.355)]; b.scrub(M, INK, 0.011, 0.013, 10)
    for k in range(8):
        x = 0.335 + 0.046 * k; b.scrub([(x - 0.017, 0.280), (x + 0.017, 0.280), (x, 0.325)], MILK, 0.008, 0.010, 90)
    return b


def f_spiral(w, h):
    b = Crayon(w, h, 4)
    for c, o, W in ((LILAC, 0.0, 0.020), (CHERRY, 2.1, 0.017), (PLUM, 4.2, 0.013)):
        t = np.linspace(0.5, 9.5 * math.pi, 240); b.wax([(0.5 + 0.0150 * a * math.cos(a + o) * 1.02, 0.25 + 0.0072 * a * math.sin(a + o)) for a in t], c, W, 1, 0.002)
    return b


def f_milk(w, h):
    """Spilled. Nobody is crying."""
    b = Cut(w, h); g = np.random.default_rng(8); n = 17; P = []
    for k in range(n):
        a = 2 * math.pi * k / n; m = (0.40 if k % 2 else 0.30) * g.uniform(0.86, 1.10); P.append((0.5 + 1.06 * m * math.cos(a), 0.25 + 0.56 * m * math.sin(a)))
    b.poly(b.round(q(P)), "#e7d9f6"); b.poly(b.round(q([(0.5 + (x - 0.5) * 0.955, 0.247 + (y - 0.25) * 0.93) for x, y in P])), "#fffaf2"); b.poly(b.round(q([(0.30, 0.17), (0.44, 0.125), (0.58, 0.13), (0.45, 0.155), (0.34, 0.20)])), "#ffffff")
    for k in range(16):
        a, d = g.uniform(0, 6.28), g.uniform(0.40, 0.47); disc(b, 0.5 + d * math.cos(a), 0.25 + 0.46 * d * math.sin(a), g.uniform(0.006, 0.016), "#fffaf2")
    return b


def f_jam(w, h):
    """Cherry jam. Probably."""
    b = Cut(w, h)
    for cx, cy, R, sd in ((0.36, 0.25, 0.205, 3), (0.70, 0.27, 0.13, 6)):
        g = np.random.default_rng(sd); n = 21; P = [(cx + 1.2 * R * (1.0 if k % 2 else 0.62) * g.uniform(0.80, 1.12) * math.cos(2 * math.pi * k / n), cy + 0.95 * R * (1.0 if k % 2 else 0.62) * g.uniform(0.80, 1.12) * math.sin(2 * math.pi * k / n)) for k in range(n)]; b.poly(b.round(q(P)), "#b80f38"); b.poly(b.round(q([(cx + (x - cx) * 0.80, cy + (y - cy) * 0.78 - 0.005) for x, y in P])), CHERRY); disc(b, cx - R * 0.25, cy - R * 0.28, R * 0.13, PINK, None, 0, R * 0.07)
        for k in range(18):
            a, d = g.uniform(0, 6.28), R * g.uniform(1.15, 1.5); x, y = cx + d * math.cos(a), cy + 0.8 * d * math.sin(a)
            if 0.03 < x < 0.97 and 0.03 < y < 0.47:
                disc(b, x, y, g.uniform(0.004, 0.012), CHERRY)
    for k in range(4):                                                                        # paw prints leading away
        x, y = 0.60 + 0.10 * k, 0.09 + 0.025 * (k % 2); disc(b, x, y, 0.016, CHERRY, None, 0, 0.013)
        for a in (-0.7, 0, 0.7):
            disc(b, x + 0.024 * math.cos(a), y + 0.024 * math.sin(a), 0.006, CHERRY)
    return b


def f_cat(w, h):
    """The cat, as she sees herself."""
    b = Crayon(w, h, 7); H = [(0.30, 0.26), (0.29, 0.05), (0.40, 0.125), (0.5, 0.11), (0.60, 0.125), (0.71, 0.05), (0.70, 0.26), (0.63, 0.39), (0.5, 0.44), (0.37, 0.39)]; b.scrub(H, PLUM, 0.014, 0.015, 50); b.wax(H + H[:1], INK, 0.018, 3)
    for e in (-1, 1):
        b.scrub(ring_(0.5 + e * 0.095, 0.225, 0.046, 16, 0.040), BUTTER, 0.009, 0.011); b.wax([(0.5 + e * 0.095, 0.188), (0.5 + e * 0.095, 0.262)], INK, 0.016)
        for j in (-1, 0, 1):
            b.wax([(0.5 + e * 0.10, 0.325 + 0.012 * j), (0.5 + e * 0.36, 0.315 + 0.05 * j)], INK, 0.009, 1)
    b.scrub([(0.475, 0.285), (0.525, 0.285), (0.5, 0.315)], PINK, 0.008, 0.010); b.wax([(0.5, 0.315), (0.5, 0.345), (0.45, 0.375), (0.41, 0.355)], MILK, 0.011); b.wax([(0.5, 0.345), (0.55, 0.375), (0.59, 0.355)], MILK, 0.011); b.scrub([(0.44, 0.368), (0.468, 0.366), (0.455, 0.405)], MILK, 0.007, 0.009, 90); b.scrub([(0.532, 0.366), (0.56, 0.368), (0.545, 0.405)], MILK, 0.007, 0.009, 90)
    b.wax([(0.42, 0.085), (0.5, 0.015), (0.58, 0.085)], CHERRY, 0.016); b.wax([(0.45, 0.095), (0.5, 0.04), (0.55, 0.095)], CHERRY, 0.013); return b


DECALS = [f_family, f_monster, f_house, f_cat, f_milk, f_jam, f_spiral, f_monster]


def _decals(size=1024, seed=0, rev="", **_):
    out = np.zeros((size, size, 4)); cw, ch = size // 2, size // 4
    for k, fn in enumerate(DECALS):
        a = fn(cw, ch).rgba(); a = a[:, ::-1] if k == 7 else a; x, y = np.arange(cw)[None], np.arange(ch)[:, None]; m = nz.fbm2(x / 5.0 + 9 * k, y / 5.0, 3, seed=k)
        if k not in (4, 5):
            a[..., 3] *= m > -0.30                                                           # wax skips over the grain
        a[[0, -1]] = a[[0, -1]] * [1, 1, 1, 0]; a[:, [0, -1]] = a[:, [0, -1]] * [1, 1, 1, 0]; r, c = divmod(k, 2); out[r * ch:(r + 1) * ch, c * cw:(c + 1) * cw] = a
    one = np.ones((size, size)); return dict(albedo=out[..., :3], height=one * 0.5, rough=one * 0.7, metal=one * 0, ao=one, alpha=out[..., 3])


def decal_material(mf):
    from mapforge import texgen as tg
    tg.GENERATORS["ly_decals"] = _decals
    return mf.Material("coat_crayon_wood", gen="ly_decals", params=dict(rev=ck.source_hash(_decals, Cut, Crayon, *dict.fromkeys(DECALS))), tile=1.0, size=1024, roughness=0.8, metallic=0.0, normal=0.0, transparency="cutout", alpha_cutoff=0.45, cull="off")


if __name__ == "__main__":
    import sys
    out = sys.argv[1]; what = sys.argv[2:] or ["sky", "murals", "decals"]
    if "sky" in what:
        paint_sky(out + "/ly_sky.jpg")
    if "murals" in what:
        cells = [f(1024, 512).array() for f, _ in CELLS]; cells = [p(c) if p else c for c, (_, p) in zip(cells, CELLS)]
        Image.fromarray((np.concatenate([np.concatenate(cells[k:k + 2], 1) for k in (0, 2, 4, 6)]) * 255).astype(np.uint8)).save(out + "/ly_murals.jpg", quality=92)
    if "decals" in what:
        d = _decals(); a = d["alpha"][..., None]; Image.fromarray(((d["albedo"] * a + rgb("#f2d9cc") * (1 - a)) * 255).astype(np.uint8)).save(out + "/ly_decals.png")
