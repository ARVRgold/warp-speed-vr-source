"""The print shop of SCREAMLINE's full coat: the sunset cut out of paper, the promenade of waves, and the paint of the rides.
Four inks: ink violet, vermilion, gold, cream; teal and pink only as accents. Everything is flat color, an ink line and halftone.

  coat_screamline_print.py sky <out.jpg>     the panorama
  coat_screamline_print.py tex <out.png>     the wall papers side by side"""
import math

import numpy as np
from PIL import Image

import coatkit as ck
from coatkit import Sky, nz, rgb, smooth, tg

INK, NIGHT, VIOLET, PLUM = "#160c2a", "#2a1650", "#5a2a8e", "#7a2a7c"
CREAM, GOLD, ORANGE, VERM, PINK, ROSE = "#ffeec4", "#ffb92a", "#ff7a1c", "#ee2f1c", "#ff4f7c", "#d8347e"
TEAL, SEA = "#0f8a86", "#58cdb4"
SUN = (263.0, 17.0, 5.6)                                             # azimuth, elevation, radius: the light of the map comes from here
MOON = (74.0, 17.0, 7.4)


# ------------------------------------------------------------------------------------------------ sky
def edge(az, a0, a1, y0, amp, step, r, sharp=1.0):
    """A cut paper edge: straight snips between a0 and a1, both ends run out into points."""
    n = max(3, int((a1 - a0) / step)); x = np.linspace(a0, a1, n + 1); x[1:-1] += r.uniform(-0.3, 0.3, n - 1) * step; y = r.uniform(0.25, 1.0, n + 1) * amp * np.sin(np.linspace(0, math.pi, n + 1)) ** (0.6 * sharp); y[0] = y[-1] = 0; return y0 + np.interp(az, x, y)


def band(s, a0, a1, el, up, down, seed, body, dark, lit, line=0.34, step=7.0, tilt=0.0, k=1.0):
    """One cloud: a long strip of paper. Lit from below by the sun, ink line round it."""
    r = np.random.default_rng(seed); mid = (a0 + a1) / 2; x = ((s.az - mid + 180) % 360) - 180 + mid; on = (x > a0) & (x < a1); base = el + tilt * (x - mid) / max(a1 - a0, 1)
    hi, lo = edge(x, a0, a1, 0.0, up, step, r) + base, base - (edge(x, a0, a1, 0.0, down, step * 1.35, r)); e = s.el; d = np.minimum(hi - e, e - lo); aa = 0.10
    m = np.clip(d / aa + 0.5, 0, 1) * on; full = np.clip((d + line) / aa + 0.5, 0, 1) * (x > a0 - 0.8) * (x < a1 + 0.8) * (hi - lo > -line * 0.6); t = np.clip((e - lo) / np.maximum(hi - lo, 0.3), 0, 1)
    s.paint(INK, full * k); s.paint(body, m * k); s.paint(dark, m * k * s.halftone(0.95 * smooth(0.40, 1.0, t), 1.05)); s.paint(lit, m * k * s.halftone(0.9 * smooth(0.55, 0.05, t), 0.9)); s.paint(lit, m * k * np.clip((0.30 - (e - lo)) / 0.1 + 0.5, 0, 1))


def paint_sky(path):
    """The last evening of the season. West: gold, vermilion, pink. East: violet, ink, a cold moon. The hour and the place of the sun are the old map's."""
    s = Sky(); e = s.el; w = smooth(0.10, 0.92, s.side(SUN[0])); W = w[..., None]; g = s.angle(*SUN[:2]); m = s.angle(*MOON[:2])
    west = [(-90, "#1c0f38"), (0, "#ffc648"), (5, "#ffa02a"), (11, "#ff7424"), (18, "#fb4c34"), (26, "#ea3560"), (35, "#b92c80"), (46, "#742a8c"), (60, "#3f1d70"), (75, "#24124c"), (90, "#180c38")]
    east = [(-90, "#160c30"), (0, "#e0609a"), (4, "#c04a98"), (10, "#8e3a98"), (19, "#5f2c8c"), (30, "#3f2076"), (45, "#2a1658"), (62, "#1c0f42"), (90, "#140a30")]
    # the sheet of paper: flat steps of color with dots where one ink runs into the next
    q = 5.2; f = e / q + 0.22 * s.fbm(3, 1.1, 1.0, 2); lo = np.floor(f); t = f - lo; flat = lambda k: np.stack([np.interp(k * q, [a[0] for a in stops], [rgb(a[1])[c] for a in stops]) for c in range(3)], -1)  # noqa: E731
    A = []
    for stops in (west, east):
        A.append((flat(lo), flat(lo + 1)))
    a, b = (A[0][i] * W + A[1][i] * (1 - W) for i in (0, 1)); s.c = a.copy(); s.paint(b, s.halftone(0.98 * smooth(0.30, 1.0, t), 1.15)); up = (e > 14).astype(float)
    # rays: broad cuts of lighter paper that fan out of the sun, only dots
    an = np.degrees(np.arctan2((((s.az - SUN[0] + 180) % 360) - 180) * np.cos(np.radians(e)), e - SUN[1])); ray = sum(np.clip((w_ - np.abs(an - c_)) / 0.4 + 0.5, 0, 1) for c_, w_ in ((-97, 7), (-71, 4), (-52, 9), (-24, 5), (-6, 8), (21, 4), (38, 10), (63, 5), (84, 8))) * smooth(86, 20, g) * smooth(SUN[2] + 0.6, SUN[2] + 5, g) * (e > 0.3); s.paint("#ffd66a", ray * s.halftone(0.42 * smooth(80, 14, g), 1.3)); del up
    # stars: snipped out, on the night side and overhead
    r = np.random.default_rng(6)
    for _ in range(150):
        az, el = r.uniform(0, 360), np.degrees(np.arcsin(r.uniform(0.36, 0.99))); z = r.choice([0.45, 0.65, 1.05], p=[0.6, 0.3, 0.1]); u = np.abs((((s.az - az + 180) % 360) - 180) * np.cos(np.radians(e))); v = np.abs(e - el); s.paint(CREAM, np.clip((z ** 0.5 - u ** 0.5 - v ** 0.5) / 0.10 + 0.5, 0, 1) * np.maximum(smooth(0.42, 0.18, w), smooth(48, 58, e)))
    # the moon over the land: cold, chipped, printed in one ink
    disc = lambda c, q, aa=0.12: np.clip((q - c) / aa + 0.5, 0, 1)  # noqa: E731
    s.paint("#c9b0ff", s.halftone(0.42 * smooth(MOON[2] + 11, MOON[2] + 0.5, m), 1.1) * (m > MOON[2])); s.paint(INK, disc(m, MOON[2] + 0.5)); s.paint("#f2f3cf", disc(m, MOON[2])); mx, my = (((s.az - MOON[0] + 180) % 360) - 180) * math.cos(math.radians(MOON[1])) / MOON[2], (e - MOON[1]) / MOON[2]
    s.paint("#9fc4a4", disc(m, MOON[2]) * s.halftone(0.9 * smooth(0.15, 1.15, mx * 0.75 - my * 0.55 + 0.35), 0.8))
    for cx, cy, cr in ((-0.30, 0.30, 0.24), (0.28, -0.34, 0.17), (0.40, 0.36, 0.11), (-0.42, -0.36, 0.12), (0.02, -0.05, 0.08)):
        d = np.hypot(mx - cx, my - cy); s.paint(INK, np.clip((0.028 - np.abs(d - cr)) / 0.014 + 0.5, 0, 1) * (m < MOON[2])); s.paint("#7fa88c", np.clip((cr - d) / 0.02 + 0.5, 0, 1) * s.halftone(0.7 * smooth(-cr, cr, mx - cx - (my - cy)), 0.62))
    # the sun: a coin of cream paper
    s.paint("#fff6cf", s.halftone(0.85 * smooth(SUN[2] + 7.5, SUN[2] + 0.4, g), 0.95) * (g > SUN[2])); s.paint(INK, disc(g, SUN[2] + 0.42)); s.paint("#fff3c2", disc(g, SUN[2])); s.paint(GOLD, disc(g, SUN[2]) * s.halftone(0.95 * smooth(SUN[1] + 2.0, SUN[1] - SUN[2], e), 0.8))
    # clouds: strips of paper, thin and long, hot at the sun, violet at the moon. The low ones cut across the sun
    hot = (("#c22a6a", "#6a1f78", "#ffb347"), ("#e23a3c", "#94245e", "#ffd35a"), ("#8c2a86", "#46206e", "#ff7d56"), ("#5a2784", "#2c1656", "#f0569a")); cold = (("#4a2784", "#24124c", "#c070d8"), ("#38206e", "#1c0f42", "#8c5ad0"), ("#5c2c86", "#2c1656", "#e070b0"))
    rows = [(196, 254, 10.0, 1.7, 1.1, 1, hot[1]), (247, 292, 13.4, 1.1, 0.8, 2, hot[1]), (268, 338, 8.4, 1.8, 1.1, 3, hot[1]), (214, 262, 22.5, 2.4, 1.4, 4, hot[0]), (270, 326, 20.0, 2.6, 1.5, 5, hot[0]), (178, 232, 17.0, 2.2, 1.4, 6, hot[2]), (228, 304, 31.5, 3.4, 1.9, 7, hot[2]), (300, 372, 28.0, 3.2, 1.8, 8, hot[3]), (150, 214, 29.0, 3.0, 1.7, 9, hot[3]),
            (236, 286, 43.5, 3.2, 1.8, 10, hot[3]), (318, 356, 14.0, 1.8, 1.1, 11, hot[2]), (96, 160, 20.5, 2.4, 1.4, 12, cold[2]), (4, 58, 21.0, 2.2, 1.3, 13, cold[2]), (84, 132, 9.4, 1.6, 1.0, 14, cold[2]), (14, 66, 8.6, 1.5, 1.0, 15, cold[2]), (28, 110, 36.0, 3.0, 1.8, 16, cold[0]), (112, 176, 44.0, 3.2, 1.8, 17, cold[1]), (330, 398, 47.0, 3.2, 1.8, 18, cold[1])]
    for a0, a1, el, up_, dn, seed, (body, dark, lit) in sorted(rows, key=lambda q_: -q_[2]):
        band(s, a0, a1, el, up_ * 1.75, dn * 1.6, 40 + seed, body, dark, lit, tilt=(-1) ** seed * 1.2)
    # gulls going home, a hand of ink ticks near the sun
    for az, el, z in ((240, 26.8, 1.5), (243.5, 28.0, 1.1), (246, 26.2, 0.9), (279, 26.5, 1.2), (283, 28.4, 0.9), (286, 25.6, 0.8), (226, 13.2, 0.9), (301, 15.0, 1.0)):
        u = (((s.az - az + 180) % 360) - 180) * np.cos(np.radians(e)) / z; v = (e - el) / z; arch = 0.55 * np.sqrt(np.clip(np.abs(u), 0, 1)) * (1.25 - np.abs(u)); s.paint(INK, np.clip((0.13 * (1.15 - np.abs(u)) - np.abs(v - arch)) * z / 0.10 + 0.5, 0, 1) * (np.abs(u) < 1))
    # the far shore: two rows of dark paper on the land side
    a = np.radians(s.az[0]); land = np.clip(smooth(206, 176, s.az[0]) * smooth(-16, 14, s.az[0]) + smooth(326, 348, s.az[0]), 0, 1); r = np.random.default_rng(3)
    for h, col, dot, seed in ((3.6, "#7a2f8c", "#b04c9c", 1), (2.1, "#34195e", "#5a2c84", 2)):
        x = np.linspace(0, 360, 61); y = r.uniform(0.35, 1.0, 61) * h; y[-1] = y[0]; top = np.interp(s.az[0], x, y) * land + 0.0; s.paint(INK, ((e < top + 0.28) & (e > -0.2) & (top > 0.25)).astype(float)); k = np.clip((top - e) / 0.10 + 0.5, 0, 1) * (e > -0.2) * (top > 0.25); s.paint(col, k); s.paint(dot, k * s.halftone(0.8 * smooth(0.0, h, e), 0.8))
    del a
    # under the horizon: what the sea and the pools mirror
    low = s.ramp([(-90, "#140a30"), (-30, "#241248"), (-12, "#3c1a62"), (-3, "#6a2a70"), (0, "#a83c66")]) * (1 - 0.45 * W) + s.ramp([(-90, "#241038"), (-30, "#5a1f50"), (-12, "#b03a40"), (-3, "#f07a30"), (0, "#ffb040")]) * 0.45 * W; s.paint(low, (e < 0) * 1.0); s.save(path)


# ------------------------------------------------------------------------------------------------ wall papers. Vertex colors carry the ink, so they are pale
def _dots(X, Y, tone, n, size, soft=1.4):
    """Halftone on a tile that repeats; n rows, every second one shifted."""
    v = Y * n; row = np.floor(v); u = X * n + 0.5 * (row % 2); r = np.hypot(u - np.floor(u) - 0.5, v - row - 0.5); return np.clip((np.sqrt(np.clip(tone, 0, 1)) * 0.68 - r) * size / n / soft + 0.5, 0, 1) * (tone > 0.01)


def _promenade(size=1024, seed=0, rev=0, **_):
    """Nine metres of seaside pavement: two broad waves, night plum and rose plum, laid in small stones; ink between them, dots in the trough. Gum, cracks."""
    X, Y = nz.grid(size); a, b, line, dot = (tg.rgb(c) for c in ("#3d2356", "#673c6c", "#1c0f30", "#87527f")); y = Y + 0.17 * np.sin(2 * np.pi * X) + 0.022 * np.sin(2 * np.pi * (3 * X + 0.2)); f = y - np.floor(y); up = (f < 0.5)[..., None]; h = np.where(f < 0.5, f, f - 0.5) * 2
    A = np.where(up, a, b) * np.ones((size, size, 3)); A = tg.mix(A, np.where(up, tg.rgb("#5a3568"), dot) * np.ones_like(A), 0.90 * _dots(X, Y, 0.70 * smooth(0.45, 1.0, h), 40, size, 0.9)); F1, F2 = nz.tile_worley(size, 40, seed + 3)[:2]; gap = np.clip(1.5 - (F2 - F1) * size / 40 * 0.9, 0, 1); m = tg.n01(size, 4, 5, seed + 1, warp=0.6); pave = tg.smooth(0.30, 0.55, tg.n01(size, 3, 4, seed + 2, warp=0.8)); A = A * (1 - 0.34 * gap * pave)[..., None]
    cr = tg._cracks(size, seed + 7, density=4, width=0.0022); d = np.minimum(h, 1 - h) * 0.5 * size; A = tg.mix(A, line * np.ones_like(A), np.clip(10.0 - d, 0, 1)); A = A * (0.86 + 0.18 * m)[..., None] * (1 - 0.7 * cr)[..., None]; r = np.random.default_rng(seed + 9)
    for _ in range(26):                                               # gum
        cx, cy, q = r.uniform(0, 1), r.uniform(0, 1), r.uniform(0.0022, 0.0042); dx, dy = np.abs(X - cx), np.abs(Y - cy); A = tg.mix(A, tg.rgb("#a878a6" if r.random() < 0.6 else "#1c0f30") * np.ones_like(A), np.clip((q - np.hypot(np.minimum(dx, 1 - dx), np.minimum(dy, 1 - dy))) * size + 0.5, 0, 1) * 0.85)
    return tg.out(np.clip(A, 0, 1), 0.5 - 0.3 * gap * pave - 0.6 * cr + 0.1 * m, 0.82, 0.0, 1 - 0.25 * cr)


def _enamel(size=512, seed=0, rev=0, **_):
    """Ride paint: thick and pale, chips with an ink rim, one broad band of dots where the brush ran dry."""
    X, Y = nz.grid(size); m = tg.n01(size, 3, 5, seed, warp=0.5); n = tg.n01(size, 9, 4, seed + 1, warp=0.7); chip = tg.smooth(0.73, 0.75, n); rim = tg.smooth(0.70, 0.72, n) * (1 - chip); A = np.ones((size, size, 3)) * tg.rgb("#fbf4e6") * (0.90 + 0.11 * m)[..., None]
    A = A * (1 - 0.20 * _dots(X, Y, 0.55 * tg.smooth(0.50, 0.85, tg.n01(size, 2, 4, seed + 4, warp=0.8)), 40, size))[..., None]; run = tg.smooth(0.55, 0.9, tg.norm(nz.fbm2(X * 12, Y * 1.0, 4, seed=seed + 2, period=12))) * tg.smooth(0.40, 0.75, tg.n01(size, 3, 4, seed + 3)); A = A * (1 - 0.20 * run)[..., None]; A = tg.mix(A, tg.rgb("#4a2c4e") * np.ones_like(A), chip * 0.75 + rim * 0.0); A = A * (1 - 0.55 * rim)[..., None]
    return tg.out(np.clip(A, 0, 1), m * 0.1 - chip * 0.5, 0.50 + 0.3 * chip, 0.0, 1 - 0.1 * chip)


def _cloth(size=512, seed=0, rev=0, **_):
    """Tent cloth: cream, folds drawn as dry brush, a sewn patch or two."""
    X, Y = nz.grid(size); m = tg.n01(size, 3, 4, seed, warp=0.6); fold = tg.norm(nz.fbm2(X * 8, Y * 1.0, 3, seed=seed + 3, period=8)); A = np.ones((size, size, 3)) * tg.rgb("#fff3dc") * (0.90 + 0.10 * m)[..., None]; A = A * (1 - 0.22 * _dots(X, Y, 0.7 * tg.smooth(0.52, 0.95, fold), 36, size))[..., None]; A = A * (1 - 0.18 * tg.smooth(0.86, 0.88, fold))[..., None]; r = np.random.default_rng(seed + 11)
    for _ in range(3):
        cx, cy, w, h = r.uniform(0.15, 0.85), r.uniform(0.15, 0.85), r.uniform(0.05, 0.09), r.uniform(0.05, 0.09); d = np.maximum(np.abs(X - cx) / w, np.abs(Y - cy) / h); A = A * (1 - 0.12 * (d < 1))[..., None]; A = A * (1 - 0.5 * (np.abs(d - 1) < 0.05) * (np.mod((X + Y) * 60, 1) < 0.6))[..., None]
    return tg.out(np.clip(A, 0, 1), m * 0.2 + fold * 0.3, 0.85, 0.0, 1.0)


def _awning(size=256, seed=0, rev=0, **_):
    """One red and one cream stripe on two metres."""
    X, Y = nz.grid(size); s = np.sin(X * 2 * np.pi); t = np.clip(s * size / 20 + 0.5, 0, 1); A = tg.mix(np.ones((size, size, 3)) * tg.rgb("#e02a1a"), np.ones((size, size, 3)) * tg.rgb("#ffedc6"), t); m = tg.n01(size, 3, 4, seed, warp=0.6); A = A * (1 - 0.8 * np.clip(1.6 - np.abs(s) * size / 13, 0, 1))[..., None]; A = A * (0.88 + 0.13 * m)[..., None]; A = A * (1 - 0.24 * _dots(X, Y, 0.75 * tg.smooth(0.55, 1.0, np.abs(np.mod(Y, 1) - 0.5) * 2), 20, size))[..., None]; return tg.out(np.clip(A, 0, 1), m * 0.2, 0.84, 0.0, 1.0)


def _chess(size=256, seed=0, rev=0, **_):
    X, Y = nz.grid(size); k = (np.floor(X * 4) + np.floor(Y * 4)) % 2; ex, ey = np.abs(np.mod(X * 4, 1) - 0.5), np.abs(np.mod(Y * 4, 1) - 0.5); m = tg.n01(size, 4, 5, seed, warp=0.5); chip = tg.smooth(0.66, 0.70, tg.n01(size, 8, 5, seed + 1, warp=0.8)); A = tg.mix(np.ones((size, size, 3)) * tg.rgb("#2a1a4a"), np.ones((size, size, 3)) * tg.rgb("#ffe9bc"), k[..., None]); A = A * (0.84 + 0.18 * m)[..., None]; A = tg.mix(A, tg.rgb("#7a4a6c") * np.ones_like(A), chip * 0.7); A = A * (1 - 0.35 * tg.smooth(0.465, 0.49, np.maximum(ex, ey)))[..., None]; return tg.out(np.clip(A, 0, 1), m * 0.2 - chip * 0.2, 0.62, 0.0, 1.0)


def _planks(size=512, seed=0, rev=0, **_):
    """Eight boards, neutral, so that every pier and tower takes its own ink. Grain is drawn, not photographed; black gaps, two nails a board."""
    X, Y = nz.grid(size); n = 8; row = np.floor(Y * n); f = Y * n - row; tone = np.modf(np.abs(np.sin(row * 78.233 + 1.7)) * 43758.5453)[0]; warp = 0.09 * tg.n01(size, 3, 3, seed + 2); g = np.sin((f + warp * 3 + 0.22 * np.sin(2 * np.pi * (X + tone))) * 2 * np.pi * 2.5 + row * 2.1); m = tg.n01(size, 4, 4, seed, warp=0.5); A = np.ones((size, size, 3)) * (0.74 + 0.20 * tone + 0.08 * m)[..., None]
    A = A * (1 - 0.30 * np.clip((g - 0.86) * 9, 0, 1))[..., None]; A = A * (1 - 0.14 * _dots(X, Y, 0.55 * smooth(0.55, 0.0, f), 56, size))[..., None]; end = np.abs(np.mod(X + tone * 0.77, 1.0) - 0.5); A = A * (1 - 0.80 * np.clip((0.0035 - end) * size + 0.5, 0, 1))[..., None]; gap = np.clip((0.045 - np.minimum(f, 1 - f)) * size / n * 0.8 + 0.4, 0, 1); A = A * (1 - 0.82 * gap)[..., None]
    nail = np.clip((0.0052 - np.hypot(np.abs(end - 0.018), (np.abs(f - 0.5) - 0.26) / n)) * size + 0.5, 0, 1); A = A * (1 - 0.6 * nail)[..., None]; return tg.out(np.clip(A, 0, 1), 0.6 - 0.7 * gap + 0.1 * g, 0.75, 0.0, 1 - 0.3 * gap)


def _lino(size=512, seed=0, rev=0, **_):
    """The black hill: rock cut in linoleum. Violet gouges along the slope on ink."""
    X, Y = nz.grid(size); a = tg.n01(size, 3, 5, seed, warp=0.8); b = tg.n01(size, 5, 4, seed + 3, warp=0.6); lines = np.sin((Y * 15 + 2.6 * a + 0.8 * b) * 2 * np.pi); w = tg.smooth(0.35, 0.75, b); cut = np.clip((lines - (0.86 - 0.95 * w)) * 5, 0, 1); A = tg.mix(np.ones((size, size, 3)) * tg.rgb("#38225f"), np.ones((size, size, 3)) * tg.rgb("#8450b0"), cut); cr = tg._cracks(size, seed + 7, density=4, width=0.010); A = A * (1 - 0.75 * cr)[..., None]; return tg.out(np.clip(A, 0, 1), a * 0.5 + 0.2 * cut - 0.5 * cr, 0.85, 0.0, 1 - 0.3 * cr)


def _basin(size=256, seed=0, rev=0, **_):
    """The dry log flume: old pool paint with a scale pattern."""
    X, Y = nz.grid(size); n = 3; row = np.floor(Y * n * 2); fy = Y * n * 2 - row; u = X * n + 0.5 * (row % 2); fx = np.mod(u, 1) - 0.5; best = np.full_like(X, 9.0); up = np.zeros_like(X)
    for k in (0, 1):                                                  # fish scales: every row covers the one below
        ox = fx if k == 0 else np.where(fx > 0, fx - 0.5, fx + 0.5); oy = fy + k; d = np.hypot(ox * 2, oy); hit = (d < 1.0) & (best > 8); best = np.where(hit, d, best); up = np.where(hit, k, up)
    best = np.where(best > 8, 1.0, best); m = tg.n01(size, 4, 5, seed, warp=0.6); A = tg.mix(np.ones((size, size, 3)) * tg.rgb("#1c8f8c"), np.ones((size, size, 3)) * tg.rgb("#12626e"), _dots(X, Y, 0.9 * smooth(0.45, 1.0, best), 24, size)); A = A * (1 - 0.65 * np.clip((best - 0.94) * 22, 0, 1))[..., None]; chip = tg.smooth(0.64, 0.67, tg.n01(size, 6, 5, seed + 4, warp=0.9)); A = tg.mix(A * (0.84 + 0.2 * m)[..., None], tg.rgb("#6d5a86") * np.ones_like(A), chip * 0.8); cr = tg._cracks(size, seed + 7, density=5, width=0.006); A = A * (1 - 0.5 * cr)[..., None]; return tg.out(np.clip(A, 0, 1), m * 0.2 - chip * 0.3 - cr * 0.4, 0.7, 0.0, 1 - 0.2 * cr)


PAPERS = dict(sp_promenade=_promenade, sp_enamel=_enamel, sp_cloth=_cloth, sp_awning=_awning, sp_chess=_chess, sp_planks=_planks, sp_lino=_lino, sp_basin=_basin)


def register(G):
    """New paper on the base map's own materials; tiles and names stay, the geometry never learns of it."""
    tg.GENERATORS.update(PAPERS); G["CUSTOM"].update(PAPERS); code = ck.source_hash(_dots, *PAPERS.values())
    for name, gen, tile, size, bump in (("ground_m", "sp_promenade", 9.0, 1024, 0.35), ("steel", "sp_enamel", 5.0, 512, 0.25), ("canvas", "sp_cloth", 6.0, 512, 0.2), ("stripes", "sp_awning", 2.0, 256, 0.15), ("checker", "sp_chess", 2.0, 256, 0.2), ("timber", "sp_planks", 2.4, 512, 0.4), ("rock_m", "sp_lino", 16.0, 512, 0.5), ("conc", "sp_basin", 3.0, 256, 0.25)):
        m = G[name]; m.gen, m.params, m.tile, m.size, m.bump = gen, dict(rev=code), tile, size, bump
    for name in ("steel", "canvas", "stripes", "checker", "conc", "rock_m"):      # paper is flat: no bump map to carry
        G[name].normal = 0.0
    G["steel"].metallic = 0.0


if __name__ == "__main__":
    import sys
    if sys.argv[1] == "sky":
        paint_sky(sys.argv[2])
    else:
        T = [np.asarray(Image.fromarray((np.clip(np.asarray(f(512 if n != "sp_promenade" else 1024)["albedo"]), 0, 1) * 255).astype(np.uint8)).resize((512, 512))) for n, f in PAPERS.items()]; Image.fromarray(np.concatenate([np.concatenate(T[:4], 1), np.concatenate(T[4:], 1)])).save(sys.argv[2])
