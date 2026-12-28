"""WINDSEAM's second coat: high noon, and the vulture is home.

A cobalt sky with bone thunderheads, a sand floor raked into one great swirl, candy strata on the escarpment, a scrap-iron vulture
hunched on the rim of the scrolls. Only adds to the old map (build_windseam.py calls it)."""
import math
import os

import numpy as np
from PIL import Image

import coatkit_b as ck
import mapforge as mf
from mapforge import noise as nz

SUN_AZ, SUN_EL = 152.0, 47.0
INK, BONE, CORAL, GOLD, TEAL, OX, PINK, COBALT, ACID = "#151033", "#fff0cd", "#ff6b45", "#ffc24d", "#27b7a6", "#7d1f30", "#ff3f8e", "#2a5fd0", "#f4ff4a"
smooth = ck.smooth


# ================================================================================================= sky
def paint_sky(path):
    """Flat blues with halftone seams, white wind strokes, thunderheads built from cut discs, a tattooed sun."""
    k = ck.Sky(); el, az = k.el, k.az; warp = k.fbm(4, 1.7, 1.5, 4); fine = k.fbm(5, 6.0, 2.0, 3)
    tones = ["#f9dfae", "#ffc48f", "#a9dbdc", "#5fb4e6", "#2f84de", "#1f5fcb", "#1846a8", "#133585", "#0f2866"]; pal = np.array([ck.rgb(c) for c in tones])
    f = np.interp(el + 2.6 * warp * smooth(2, 25, el) + 0.4 * fine, [-3, 2.2, 5.5, 11, 20, 32, 47, 64, 82], np.arange(9)); f = np.clip(f, 0, 7.999); n = np.floor(f).astype(int)
    k.c = pal[n]; k.paint(pal[n + 1], k.halftone(smooth(0.40, 1.0, f - n) * 0.95, 1.15))
    a = k.angle(SUN_AZ, SUN_EL); d0 = k.dir(SUN_AZ, SUN_EL); right = ck.unit(np.cross([0, 1.0, 0], d0)); up = np.cross(d0, right)
    k.paint("#8ed3f2", k.halftone(smooth(40, 7, a) * 0.8, 1.15, 0.3))
    for seed, e0, e1, thr, col in ((21, 26, 44, 0.40, "#cfeaf4"), (22, 48, 80, 0.52, "#7fb8ee"), (23, 12, 24, 0.50, "#f3f0dc")):      # long strokes of high wind
        bar = k.fbm(seed, 1.3, 9.0, 5); gate = smooth(e0 - 5, e0 + 2, el) * smooth(e1 + 6, e1 - 3, el); m = smooth(thr, thr + 0.03, bar * 1.2 - (1 - gate)); k.paint(col, m * smooth(9, 14, a))
    th = np.arctan2(k.x * up[0] + k.y * up[1] + k.z * up[2], k.x * right[0] + k.y * right[1] + k.z * right[2])
    for N, r0, r1, col, off in ((16, 6.2, 12.4, "#fff3c9", 0.0), (16, 6.2, 9.8, INK, 0.5)):                                              # the sun's teeth
        u = (th / (2 * np.pi) * N + off) % 1.0 - 0.5; t = np.clip((a - r0) / (r1 - r0), 0, 1); k.paint(col, np.clip((0.40 * (1 - t) - np.abs(u + 0.12 * np.sin(t * 5))) * 2 * math.pi * a / N / 0.12 + 0.5, 0, 1) * (a > r0 - 0.3) * (a < r1))
    for R, c in ((6.6, INK), (6.1, "#fff6d6")):
        k.paint(c, np.clip((R - a) / 0.1 + 0.5, 0, 1))
    k.paint("#ffce5a", k.halftone(smooth(2.0, 6.2, a) * 0.6, 0.55) * (a < 5.8))
    r = np.random.default_rng(77)
    for ca, w, h, base in ((10, 46, 40, 11.0), (52, 30, 24, 9.0), (88, 52, 45, 10.0), (124, 22, 15, 9.0), (188, 34, 24, 9.0), (226, 56, 49, 11.0), (266, 26, 22, 9.0), (302, 50, 38, 10.0), (342, 26, 20, 9.0)):
        cloud(k, ca, base, w, h, r)
    k.paint("#f6c9a0", k.halftone(smooth(5.5, 0.0, el) * 0.7, 0.8) * (el > -1)); k.paint("#d98a6a", smooth(0.3, -0.6, el)); k.save(path)


def cloud(k, az0, base, w, h, r):
    """One thunderhead: discs from the back row to the front, each with an ink edge, a bone face and a halftone belly."""
    W, H = k.W, k.H; ox, oy = W / 360.0, H / 180.0; blobs = []; lean = r.uniform(-0.15, 0.15)
    top = lambda u: h * max(0.0, 1 - abs(u) ** 1.5) * (0.62 + 0.38 * math.sin(3.1 * u + az0) ** 2)  # noqa: E731
    for u in np.linspace(-0.98, 0.98, max(7, int(w / 2.2))):
        H_ = top(u); n = max(1, int(H_ / 4.2)); s = 0.55 + 0.45 * min(1, H_ / 14)
        for j in range(n + 1):
            v = j / max(n, 1); blobs.append((v + r.uniform(-0.05, 0.05), az0 + (u * w / 2 + lean * v * h) + r.uniform(-1, 1), base + 1.0 + v * H_, (2.4 + 2.4 * (1 - 0.45 * v)) * s * r.uniform(0.75, 1.35)))
    blobs.sort(key=lambda b: -b[0]); sun = np.array([math.sin(math.radians(SUN_AZ - az0)), 0.8]); sun /= np.linalg.norm(sun)
    floor = base - 0.2; ex = lambda e: 1 / max(math.cos(math.radians(e)), 0.3)  # noqa: E731
    def disc(a, e, R, col, tone=None, cut=0.0):
        q = ex(e); i0, i1 = max(0, int((90 - e - R - 1) * oy)), min(H, int((90 - e + R + 1) * oy) + 1); j = np.arange(int((a - (R + 1) * q) * ox), int((a + (R + 1) * q) * ox) + 1); E = 90 - (np.arange(i0, i1) + 0.5) / oy; A = (j + 0.5) / ox; dx, dy = np.meshgrid((A - a) / q, E - e)
        m = np.clip((R - np.hypot(dx, dy)) / 0.13 + 0.5, 0, 1) * np.clip((E[:, None] - floor - cut) / 0.13 + 0.5, 0, 1)
        if tone is not None:
            s_ = 0.62; X, Y = np.meshgrid(A * math.cos(math.radians(14)), E); p, q_ = (X * 0.94 + Y * 0.34) / s_, (Y * 0.94 - X * 0.34) / s_; g = np.hypot(p - np.round(p), q_ - np.round(q_)); m = m * np.clip((0.70 * np.sqrt(np.clip(tone(dx / R, dy / R), 0, 1)) - g) / 0.18 + 0.5, 0, 1)
        jj = j % W; sl = k.c[i0:i1][:, jj]; k.c[i0:i1, jj] = sl * (1 - m[..., None]) + ck.rgb(col) * m[..., None]
    for v, a, e, R in blobs:
        disc(a, e, R + 0.42, "#1b2f7c", cut=-0.35)
    for v, a, e, R in blobs:
        disc(a, e, R + 0.16, "#7f8fd0"); disc(a, e, R, "#f3cdb4" if v < 0.35 else "#ffe9c8"); disc(a + 0.22 * R * sun[0], e + 0.24 * R * sun[1], R * 0.80, "#fff7e2")
        disc(a, e, R, "#e5877a" if v < 0.45 else "#a9b4e4", lambda x, y: 0.62 * smooth(0.0, 1.15, -(x * sun[0] + y * sun[1]) + 0.35 * (0.5 - v)))


# ================================================================================================= flat pictures
def poly_r(b, pts, col, ink=None, w=0.006):
    b.poly([(x, y) for x, y in pts], col, ink, w)


def star(cx, cy, r0, r1, n, ph=0.0, asp=1.0):
    return [(cx + (r0 if k % 2 else r1) * math.cos(ph + math.pi * k / n), cy + (r0 if k % 2 else r1) * math.sin(ph + math.pi * k / n) * asp) for k in range(2 * n)]


def b_burst(w, h):
    b = ck.Brush(w, h, CORAL); a = w / h
    for k in range(22):
        t0, t1 = 2 * math.pi * k / 22, 2 * math.pi * (k + 0.5) / 22; b.poly([(0.36, 0.55), (0.36 + 2 * math.cos(t0), 0.55 + 2 * a * math.sin(t0)), (0.36 + 2 * math.cos(t1), 0.55 + 2 * a * math.sin(t1))], GOLD)
    b.dots(lambda x, y: 0.5 * smooth(0.25, 0.9, math.hypot(x - 0.36, (y - 0.55) / a)), OX, 0.018); b.disc(0.36, 0.55, 0.165, INK); b.disc(0.36, 0.55, 0.145, BONE); b.disc(0.40, 0.52, 0.075, INK); b.disc(0.425, 0.475, 0.022, BONE); b.poly([(0.20, 0.30), (0.54, 0.40), (0.54, 0.47), (0.19, 0.42)], INK); return b


def b_teeth(w, h):
    b = ck.Brush(w, h, TEAL); b.dots(lambda x, y: 0.7 * smooth(0.2, 1.0, y), "#11566a", 0.017)
    for k in range(12):
        x = -0.02 + k * 0.088; b.poly([(x, -0.02), (x + 0.086, -0.02), (x + 0.043 + 0.01 * (-1) ** k, 0.36 + 0.10 * math.sin(k * 1.9))], BONE, INK, 0.008); b.poly([(x + 0.04, 1.02), (x + 0.126, 1.02), (x + 0.08, 0.66 + 0.09 * math.sin(k * 2.3))], BONE, INK, 0.008)
    b.line([(0, 0.52), (0.18, 0.47), (0.36, 0.55), (0.55, 0.48), (0.74, 0.56), (1, 0.5)], PINK, 0.03); return b


def b_zig(w, h):
    b = ck.Brush(w, h, BONE)
    for k, (c, wd) in enumerate(((INK, 0.075), (CORAL, 0.05), (TEAL, 0.05), (INK, 0.02), (GOLD, 0.05))):
        y0 = 0.10 + 0.20 * k; b.line([(-0.05 + 0.11 * j, y0 + (0.12 if j % 2 else -0.06)) for j in range(12)], c, wd)
    b.dots(lambda x, y: 0.35 * smooth(0.8, 0.0, x), OX, 0.02); return b


def b_feather(w, h):
    b = ck.Brush(w, h, COBALT); b.dots(lambda x, y: 0.6 * smooth(0.0, 1.0, 1 - y), "#16297a", 0.018)
    for i, (x0, y0, L, an, c) in enumerate(((0.02, 0.85, 0.62, -22, BONE), (0.30, 0.95, 0.66, -30, CORAL), (0.55, 0.92, 0.55, -18, BONE), (-0.05, 0.42, 0.5, -16, GOLD), (0.62, 0.42, 0.42, -28, GOLD))):
        ca, sa = math.cos(math.radians(an)), math.sin(math.radians(an)); f = lambda u, v: (x0 + L * (u * ca - v * sa), y0 + L * (u * sa + v * ca) * w / h)  # noqa: E731
        b.poly(b.round([f(0, 0), f(0.25, -0.10), f(0.7, -0.12), f(1.0, 0.0), f(0.72, 0.10), f(0.25, 0.085)]), c, INK, 0.008); b.line([f(-0.12, 0), f(0.93, 0)], INK, 0.007)
        for u in (0.3, 0.45, 0.6, 0.75):
            b.line([f(u, 0), f(u - 0.08, -0.095)], INK, 0.005); b.line([f(u, 0), f(u - 0.08, 0.085)], INK, 0.005)
        b.poly([f(0.52, -0.115), f(0.60, -0.118), f(0.66, 0), f(0.58, 0.095), f(0.50, 0.095), f(0.58, 0)], INK)
    return b


def b_check(w, h):
    b = ck.Brush(w, h, INK); f = lambda x, y: (x + 0.035 * math.sin(y * 5.5 + 1), y + 0.10 * math.sin(x * 6.0))  # noqa: E731
    for i in range(-1, 11):
        for j in range(-1, 6):
            if (i + j) % 2:
                e = [f(x / 9.0, y / 4.5) for x, y in ((i, j), (i + .5, j), (i + 1, j), (i + 1, j + 1), (i + .5, j + 1), (i, j + 1))]; b.poly(e, PINK if i < 3 else (CORAL if i < 6 else GOLD))
    b.dots(lambda x, y: 0.4 * smooth(0.5, 1.0, y), INK, 0.016); return b


def b_skull(w, h):
    b = ck.Brush(w, h, GOLD); b.dots(lambda x, y: 0.75 * smooth(0.1, 0.55, abs(x - 0.5)), CORAL, 0.02); q = lambda P: [(x, y * 2) for x, y in P]  # noqa: E731
    for s in (-1, 1):                                                                          # a longhorn that kept its horns
        H = [(0.5 + s * x, y) for x, y in ((0.07, 0.14), (0.20, 0.17), (0.33, 0.13), (0.42, 0.02), (0.46, 0.05), (0.38, 0.20), (0.22, 0.25), (0.08, 0.22))]; b.poly(b.round(q(H)), BONE, INK, 0.009)
    b.poly(b.round(q([(0.40, 0.12), (0.5, 0.095), (0.60, 0.12), (0.61, 0.22), (0.565, 0.36), (0.55, 0.45), (0.5, 0.47), (0.45, 0.45), (0.435, 0.36), (0.39, 0.22)])), BONE, INK, 0.010)
    for s in (-1, 1):
        b.poly(b.round(q([(0.5 + s * 0.025, 0.225), (0.5 + s * 0.085, 0.18), (0.5 + s * 0.085, 0.245), (0.5 + s * 0.045, 0.265)])), INK); b.disc(0.5 + s * 0.02, 0.82, 0.011, INK); b.disc(0.5 + s * 0.058, 0.43, 0.011, PINK)
    b.poly(q([(0.47, 0.135), (0.5, 0.115), (0.53, 0.135), (0.515, 0.20), (0.5, 0.215), (0.485, 0.20)]), PINK, INK, 0.005); return b


def b_wave(w, h):
    b = ck.Brush(w, h, "#f7d9a0")
    for k, c in enumerate((OX, CORAL, GOLD, BONE, TEAL, "#155a70")):
        y0 = 0.10 + 0.155 * k; b.poly([(x, y0 + 0.10 * math.sin(6.5 * x + 0.8 * k) + 0.04 * math.sin(15 * x)) for x in np.linspace(-0.02, 1.02, 40)] + [(1.02, 1.05), (-0.02, 1.05)], c); b.line([(x, y0 + 0.10 * math.sin(6.5 * x + 0.8 * k) + 0.04 * math.sin(15 * x)) for x in np.linspace(-0.02, 1.02, 40)], INK, 0.006)
    b.dots(lambda x, y: 0.3 * smooth(0.6, 1.0, y), INK, 0.018); return b


def b_target(w, h):
    b = ck.Brush(w, h, INK)
    for k, (r_, c) in enumerate(((0.44, BONE), (0.36, PINK), (0.28, INK), (0.20, GOLD), (0.125, INK))):   # rings that slide off center, like a wobbling record
        b.disc(0.5 - 0.012 * k + 0.003 * k * k, 0.5 + 0.017 * k, r_, c)
    for k in range(9):
        x = 0.03 + 0.12 * k; b.line([(x, 0.02), (x + 0.03 * math.sin(k), 0.12)], TEAL, 0.012); b.line([(x + 0.03, 0.98), (x, 0.88)], TEAL, 0.012)
    b.disc(0.503, 0.665, 0.062, CORAL); b.line([(0.500, 0.60), (0.506, 0.75)], INK, 0.006)               # a mouth that screams the note
    for x, y0, L in ((0.425, 0.42, 0.13), (0.463, 0.355, 0.17), (0.503, 0.335, 0.15), (0.543, 0.355, 0.19), (0.581, 0.42, 0.11)):
        b.poly([(x - 0.021, y0), (x + 0.021, y0), (x + 0.004, y0 + L)], BONE)
    for x, y0, L in ((0.440, 0.745, 0.12), (0.566, 0.745, 0.13)):
        b.poly([(x - 0.019, y0), (x + 0.019, y0), (x - 0.003, y0 - L)], BONE)
    return b


BOARDS = [b_burst, b_teeth, b_zig, b_feather, b_check, b_skull, b_wave, b_target]


def _boards(size=0, seed=0, rev="", **_):
    out = np.zeros((2048, 2048, 3))
    for k, fn in enumerate(BOARDS):
        r, c = k // 2, k % 2; out[r * 512:(r + 1) * 512, c * 1024:(c + 1) * 1024] = ck.weather(fn(1024, 512).array(), 70 + k, "none", "#d9b48c", 0.40)
    one = np.ones((2048, 2048)); return dict(albedo=np.clip(out, 0, 1), height=one * 0.5, rough=one * 0.9, metal=one * 0, ao=one, alpha=one)


def _swirl(size=1024, seed=0, rev="", **_):
    """Three raked bands of sand; u runs along the rake."""
    n = 1024; y, x = np.mgrid[0:n, 0:n] / n; v = 1 - y; r = np.random.default_rng(4); wav = lambda k, s: sum(np.sin(2 * np.pi * (f * x + r.random())) / f ** 0.8 for f in range(k, k + s))  # noqa: E731
    out = np.zeros((n, n, 3))
    for b, (base, alt) in enumerate((("#fbca7e", "#f2ab5e"), ("#f3a06a", "#e27f52"), ("#ffe6b4", "#f8cc8c"))):
        w = ((v * 3 - b + 0.020 * wav(2, 8)) % 3.0); inside = (w >= 0) & (w < 1); a = np.broadcast_to(ck.rgb(base), (n, n, 3)).copy()
        s = 0.020; q0, q1 = (x * 0.866 + v * 0.5) / s, (-x * 0.5 + v * 0.866) / s; dd = np.hypot(q0 - np.round(q0), q1 - np.round(q1)); a[dd < 0.58 * np.sqrt(np.clip(smooth(0.35, 1.0, w), 0, 1))] = ck.rgb(alt)
        for k, c0 in enumerate((0.22, 0.40, 0.60, 0.80)):                                       # the rake's teeth, lifted now and then
            on = np.sin(2 * np.pi * (x * (2 + k) + r.random())) + 0.55 * np.sin(2 * np.pi * (x * 5 + r.random())); m = np.abs(w - c0 - 0.03 * wav(1, 5)) < 0.020 * np.clip(on + 0.5, 0, 1); a[m] = ck.rgb("#c9624a")
        a[w < 0.085 + 0.035 * wav(3, 7)] = ck.rgb("#8f2f3c"); hi = (w > 0.085 + 0.035 * wav(3, 7)) & (w < 0.15 + 0.035 * wav(4, 5)); a[hi] = ck.rgb("#fff3d0"); out[inside] = a[inside]
    out *= (1 + 0.05 * nz.fbm2(x * 60, v * 60, 3, seed=8))[..., None]; one = np.ones((n, n)); return dict(albedo=np.clip(out, 0, 1), height=one * 0.5, rough=one * 0.95, metal=one * 0, ao=one, alpha=one)


def _strata(size=1024, seed=0, rev="", **_):
    """The escarpment as a stack of cut paper."""
    n = 1024; y, x = np.mgrid[0:n, 0:n] / n; v = 1 - y; r = np.random.default_rng(6); wav = lambda k, s: sum(np.sin(2 * np.pi * (f * x + r.random())) / f ** 0.9 for f in range(k, k + s))  # noqa: E731
    cols = ["#7d1f38", "#f0603f", "#ffd694", "#c93a45", "#4a1c48", "#ff9a4c", "#fff0cd", "#d64a42", "#22a79c", "#f7b063", "#9c2a40", "#ff7d50"]; th = np.array([1.3, 1.0, 0.45, 1.2, 0.8, 1.0, 0.35, 1.3, 0.22, 0.9, 1.1, 0.8]); e = np.r_[0, np.cumsum(th)] / th.sum(); out = np.zeros((n, n, 3))
    for b, c in enumerate(cols):
        h = e[b + 1] - e[b]; w = ((v - e[b] + 0.0055 * wav(2, 9)) % 1.0) / h; inside = w < 1; col = ck.rgb(c); a = np.broadcast_to(col, (n, n, 3)).copy(); s = 0.016; q0, q1 = (x * 0.866 + v * 0.5) / s, (-x * 0.5 + v * 0.866) / s; dd = np.hypot(q0 - np.round(q0), q1 - np.round(q1)); a[dd < 0.60 * np.sqrt(np.clip(smooth(0.75, 0.0, w), 0, 1))] = col * [0.72, 0.66, 0.78]
        N = 60; cc = x * N + 0.4 * np.sin(w * 7); cell = np.floor(cc).astype(int) % N; ln = r.uniform(0.15, 0.6, N)[cell]; g = (np.abs(cc - np.floor(cc) - 0.5) < 0.30 * np.clip(1 - (1 - w) / ln, 0, 1)) & (r.random(N)[cell] < 0.6); a[g] = np.clip(col * 1.18 + 0.05, 0, 1); a[w < 0.10 + 0.02 * wav(5, 5) / 2] = ck.rgb("#2a1038") if b != 8 else ck.rgb("#145a63"); out[inside] = a[inside]
    one = np.ones((n, n)); return dict(albedo=np.clip(out, 0, 1), height=one * 0.5, rough=one * 0.95, metal=one * 0, ao=one, alpha=one)


def materials():
    from mapforge import texgen as tg
    import hashlib
    import inspect
    tg.GENERATORS.update(windseam_boards=_boards, windseam_swirl=_swirl, windseam_strata=_strata); rev = lambda *f: hashlib.sha1("".join(inspect.getsource(g) for g in f).encode()).hexdigest()[:10]  # noqa: E731
    mk = lambda name, gen, r_, size: mf.Material(name, gen=gen, params=dict(rev=r_), tile=1.0, size=size, roughness=1.0, metallic=0.0, normal=0.0)  # noqa: E731
    return mk("coat_mural_stone", "windseam_boards", rev(_boards, *BOARDS), 2048), mk("raked_sand", "windseam_swirl", rev(_swirl), 1024), mk("painted_ironstone", "windseam_strata", rev(_strata), 1024)


# ================================================================================================= ground and escarpment
def land(author, sand, strata, coat):
    """The floor is raked into one spiral round the scrolls; the walls are cut paper. Collision stays."""
    s, T = author.scene, author.t; old = author.tag["land"]; n0 = sum(i.mesh.nt for i in old)
    for i in old:
        s.items.remove(i)
    X, Z, H = T.X, T.Z, np.asarray(T.h, float); r = np.hypot(X, Z); th = np.arctan2(X, Z); F0 = r / 8.2 + 0.62 * nz.fbm2(X / 46, Z / 46, 3, seed=9) + 0.10 * nz.fbm2(X / 15, Z / 15, 2, seed=10); F = F0 + 3 * th / (2 * np.pi)
    edge = np.maximum(np.abs(X), np.abs(Z)); near = smooth(232, 222, edge); C = np.ones(X.shape + (3,)); m = smooth(150, 212, edge)[..., None]; C = C * (1 - m) + np.array([1.0, 0.80, 0.76]) * m; w = smooth(0.1, 0.6, nz.fbm2(X / 70, Z / 70, 3, seed=11))[..., None]; C = C * (1 - 0.8 * w) + np.array([1.0, 0.84, 0.72]) * 0.8 * w
    shade = shade_map(s, T); C = C * shade; far = smooth(230, 300, edge); C *= (1 - 0.25 * far)[..., None]
    tol = 1.8 * (0.24 / 1.8) ** near; J = ck.adaptive(H, T.res, tol, np.dstack([C, F0 * near * 0.9]), 0.34, tile=8); idx = J[..., 0] * H.shape[1] + J[..., 1]; P = np.stack([X, H, Z], -1).reshape(-1, 3); f = np.cross(P[idx[:, 1]] - P[idx[:, 0]], P[idx[:, 2]] - P[idx[:, 0]]); idx[f[:, 1] < 0] = idx[f[:, 1] < 0][:, ::-1]
    f = np.cross(P[idx[:, 1]] - P[idx[:, 0]], P[idx[:, 2]] - P[idx[:, 0]]); f /= np.linalg.norm(f, axis=1, keepdims=True); steep = f[:, 1] < math.cos(math.radians(38)); steep |= (edge.reshape(-1)[idx] > 226).all(1); N = np.asarray(T.normals()).reshape(-1, 3); Cf = C.reshape(-1, 3); out = []
    tri = idx[~steep]; t3 = th.reshape(-1)[tri]; F3 = F.reshape(-1)[tri] + np.where((np.ptp(t3, axis=1) > math.pi)[:, None] & (t3 < 0), 3.0, 0.0); key = tri.astype(np.int64) * 4 + np.where(F3 > F.reshape(-1)[tri] + 1, 1, 0); used, first, inv = np.unique(key.reshape(-1), return_index=True, return_inverse=True); v = tri.reshape(-1)[first]
    m = mf.Mesh(P[v], inv.reshape(-1, 3), N[v], np.stack([(P[v, 0] * 0.8 + P[v, 2] * 0.6) / 15.0, F3.reshape(-1)[first] / 3], 1)); m.C[:, :3] = (Cf[v] * 1.0).astype(np.float32); out.append(s.add(m, sand, collide=None, shadows=False))
    tri = idx[steep]; used, inv = np.unique(tri.reshape(-1), return_inverse=True); q = P[used]; h = q[:, 1] + 3.4 * nz.fbm2(q[:, 0] / 46, q[:, 2] / 46, 2, seed=12) + 1.3 * nz.fbm2(q[:, 0] / 15, q[:, 2] / 15, 2, seed=13)
    m = mf.Mesh(q, inv.reshape(-1, 3), N[used], np.stack([(q[:, 0] + q[:, 2]) / 26.0, h / 40.0], 1)); k = smooth(-2, 70, q[:, 1])[:, None]; m.C[:, :3] = ((np.array([0.86, 0.74, 0.82]) * (1 - k) + np.array([1.12, 1.06, 0.98]) * k)).astype(np.float32); out.append(s.add(m, strata, collide=None, shadows=False))
    print("land: %d -> %d floor + %d wall triangles" % (n0, out[0].mesh.nt, out[1].mesh.nt)); return out


def shade_map(s, T):
    from mapforge.raycast import BVH
    tri = np.concatenate([i.mesh.P[i.mesh.I] for i in s.items if i.visible and i.shadows]); sun = np.asarray(s.env.sun_dir(), float); P = np.stack([T.X, T.h + 0.25, T.Z], -1).reshape(-1, 3); ld = T.mesh(1, False); hit = np.zeros(len(P))
    for t in (BVH(tri), BVH(ld.P[ld.I] - [0, 0.35, 0])):
        hit = np.maximum(hit, np.asarray(t.occluded(P + sun * 0.3, np.broadcast_to(sun, P.shape), 420.0), float))
    hit = hit.reshape(T.X.shape); k = np.array([1, 4, 6, 4, 1]) / 16.0
    for ax in (0, 1):
        hit = np.apply_along_axis(lambda a: np.convolve(np.pad(a, 2, mode="edge"), k, "valid"), ax, hit)
    return 1 - hit[..., None] * np.array([0.30, 0.26, 0.10])


# ================================================================================================= old walls, new paint
DISTRICT = dict(sieve=("#0f4f63", "#2fc0ae", "#fff0cf"), kiln=("#7a1c2e", "#ff7446", "#ffd25a"), cinder=("#43204f", "#f2508a", "#fff0cf"), needle=("#1c2c6c", "#5c93ea", "#fff4d8"))


def district(x, z):
    return "sieve" if x < -57 and -92 < z < 92 else "kiln" if x > 49 and -84 < z < 104 else "cinder" if z < 0 else "needle"


def dye(author, G):
    """Every quarter of the yard gets its own two colors: dark feet, bright shoulders. A player always knows where home is."""
    s = author.scene; n = 0; base = ck.rgb("#c9b69b"); hero = {id(i) for i, _, _ in author.tag["shell"]}
    for it in s.items:
        name = s.mats[it.mat].name
        if not it.visible or id(it) in hero or name not in ("ash-concrete", "fired-concrete", "bone-ceramic-concrete", "teal-metal", "amber-metal", "graphite-metal"):
            continue
        P = it.mesh.P; c = (P.min(0) + P.max(0)) / 2; d = district(c[0], c[2]); lo, hi, cap = (ck.rgb(v) for v in DISTRICT[d]); y0 = P[:, 1].min(); H = float(np.ptp(P[:, 1])); tint = np.array(s.mats[it.mat].tint[:3])
        if math.hypot(c[0], c[2]) < 60:
            lo, hi = ck.rgb("#5d1a3a"), ck.rgb("#ff8a4e")
        if name == "bone-ceramic-concrete":
            col = np.broadcast_to(cap, P.shape)
        elif name == "teal-metal":
            col = np.broadcast_to(ck.rgb("#35d0bd"), P.shape); base_ = ck.rgb("#c2bdac")
        elif name == "amber-metal":
            col = np.broadcast_to(ck.rgb("#ffc23f"), P.shape)
        elif name == "graphite-metal":
            col = np.broadcast_to(ck.rgb("#3a2f63"), P.shape)
        else:
            k = np.clip((P[:, 1] - y0) / max(min(H, 9.0), 0.01), 0, 1)[:, None] ** 0.9 if H > 0.9 else np.full((len(P), 1), 0.75); col = lo * (1 - k) + hi * k
        it.mesh.C[:, :3] *= np.clip(col / (tint * (ck.rgb("#c2bdac") if "metal" in name else base)) * 0.98, 0, 2.2).astype(np.float32); n += 1
    print("dyed %d pieces" % n)


def stripe_shells(author):
    """The scrolls: bone and ink-blue staves outside, a throat inside that goes from oxblood to gold."""
    base = ck.rgb("#c9b69b")
    for it, sec, k in author.tag["shell"]:
        y, x, z, rx, rz, a0, a1 = [0.5 * (p + q) for p, q in zip(sec[k], sec[k + 1])]; m = it.mesh; c = m.P[m.I].mean(1); d = c[:, [0, 2]] - [x, z]; ang = np.degrees(np.arctan2(d[:, 1] / rz, d[:, 0] / rx)); mid = 0.5 * (a0 + a1); ang = (ang - mid + 180) % 360 - 180 + mid; j = np.clip(np.floor((ang - a0) / (a1 - a0) * 16), 0, 15).astype(int)
        fn = m.face_normals(); inside = (fn[:, [0, 2]] * d).sum(1) < 0; t = k / 5.0; tint = np.array(author.scene.mats[it.mat].tint[:3]); out = np.where((j % 2 == 0)[:, None], ck.rgb("#fff1cf"), ck.rgb("#2b56c4") if x < 0 else ck.rgb("#e8443f")); out = out * (0.72 + 0.28 * min(1, t * 1.6))
        throat = ck.rgb("#5c1034") * (1 - t) + ck.rgb("#ffb43c") * t; inn = np.where((j % 2 == 0)[:, None], throat, throat * [0.86, 0.72, 0.80]); col = np.where(inside[:, None], inn, out) / (tint * base); V = m.C; V[m.I[:, 0], :3] = col; V[m.I[:, 1], :3] = col; V[m.I[:, 2], :3] = col


def top_board(coat, it, yaw, cell, flip=False, tint=1.0):
    """The upward faces of one box get a board stretched over them, long side along the box."""
    m = it.mesh; sel = m.face_normals()[:, 1] > 0.98
    if not sel.any():
        return False
    y = m.P[m.I[:, 0], 1]; sel &= y > y[sel].max() - 0.05
    if it.collide and it.collider is None:
        it.collider = m.copy()
    art = m.select(sel); it.mesh = m.select(~sel); a = math.radians(yaw); ax, az = np.array([math.cos(a), -math.sin(a)]), np.array([math.sin(a), math.cos(a)]); q = art.P[:, [0, 2]]; u, v = q @ az, q @ ax
    if np.ptp(u) < np.ptp(v):
        u, v = v, u
    art.UV = coat.uv(cell, (u - u.min()) / max(np.ptp(u), 1e-6), (v - v.min()) / max(np.ptp(v), 1e-6), flip).astype(np.float32); art.C[:, :3] = tint; coat.parts.setdefault("mural", []).append(art); return True


def paint_walls(author, coat, sxz):
    """Boards on the roofs (seen from the air), under the player's feet, and on every wall end that a start looks at."""
    s = author.scene; n = [0, 0, 0]
    for k, (it, d, yaw, w, L, (x, z), h) in enumerate(author.tag["roof"]):
        top_board(coat, it, yaw, (k * 3 + k // 5) % 8, k % 2 == 1); n[0] += 1
    for k, (it, yaw, (x, z)) in enumerate(author.tag["slab"]):
        top_board(coat, it, yaw + 90, (0, 4, 7, 2, 5, 1, 6, 3)[k % 8]); n[1] += 1
    near = lambda c: float(np.hypot(sxz[:, 0] - c[0], sxz[:, 1] - c[2]).min())  # noqa: E731
    for k, (it, d, yaw) in enumerate(author.tag["support"]):
        c = it.mesh.P.mean(0); a = math.radians(yaw); f = np.array([math.sin(a), 0, math.cos(a)])
        for sg in (1, -1):
            if near(c + f * sg * 4) < 62 and (k + sg) % 5:
                n[2] += coat.repaint(it, f * sg, (k * 5 + 3 * (sg > 0)) % 8, k % 2 == 0) is not None
    for k, (it, yaw, h, (x, z)) in enumerate(author.tag["relay"]):
        if h > 2 or near((x, 0, z)) < 26:
            a = math.radians(yaw); f = np.array([math.sin(a), 0, math.cos(a)])
            for sg in (1, -1):
                n[2] += coat.repaint(it, f * sg, (k * 3 + (sg > 0)) % 8, k % 3 == 0) is not None
    print("boards: %d roofs, %d start slabs, %d wall faces" % tuple(n))


def bare_walls(author, coat, starts):
    """What a player really sees on arrival: rays from every start find the biggest walls that are still plain, and those get a board."""
    from mapforge.raycast import BVH
    s = author.scene; land_ = {id(i) for i in author.tag["land"]} | {id(i) for i, _, _ in author.tag["shell"]}; wx, wz = s.warmup_pt["position"][0], s.warmup_pt["position"][2]; done = 0
    for it in s.items:                                                                         # the slab under the first steps
        P = it.mesh.P
        if it.visible and it.mesh.nt and abs(np.ptp(P[:, 0]) - 17.6) < 0.2 and abs(np.ptp(P[:, 2]) - 20.0) < 0.2 and abs(P[:, 0].mean() - wx) < 1:
            print("warm-up slab:", top_board(coat, it, 0, 0)); break
    items = [i for i in s.items if i.visible and i.mesh.nt]; T = [i.mesh.P[i.mesh.I] for i in items]; own = np.concatenate([np.full(len(t), k) for k, t in enumerate(T)]); extra = [m.P[m.I] for m in coat.parts.get("mural", [])]; b = BVH(np.concatenate(T + extra)); own = np.r_[own, np.full(sum(map(len, extra)), -1)]; votes = {}
    for p, yaw in starts:
        az = np.radians(yaw + np.linspace(-52, 52, 53)); D = np.concatenate([np.stack([np.sin(az) * math.cos(e), np.full(len(az), math.sin(e)), np.cos(az) * math.cos(e)], 1) for e in np.radians([0.5, 3, 7, 12])]); t, tri = b.intersect(np.tile(np.asarray(p, float) + [0, 1.6, 0], (len(D), 1)), D, 60.0)[:2]
        for d_, k in zip(np.asarray(t), np.asarray(tri)):
            if k >= 0 and own[k] >= 0 and 2.5 < d_ < 60 and id(items[own[k]]) not in land_ and abs(b.fn[k][1]) < 0.42:
                f = np.array([b.fn[k][0], 0, b.fn[k][2]]); f /= np.linalg.norm(f); key = (int(own[k]), int(round(math.degrees(math.atan2(f[0], f[2])) / 10.0)) % 36); votes.setdefault(key, [0, f])[0] += 1
    for (k, _), (n, f) in sorted(votes.items(), key=lambda v: (-v[1][0], v[0])):
        if n < 5 or done >= 260:
            break
        it = items[k]; m = it.mesh; sel = m.face_normals() @ f > 0.88
        if not sel.any():
            continue
        q = m.P[m.I[sel]].reshape(-1, 3); w = np.ptp(q @ np.cross(f, [0, 1.0, 0])); h = np.ptp(q[:, 1])
        if h < 1.0 or w < 1.6 or w * h < 5:
            continue
        cell = (2, 1, 6, 4)[(k + done) % 4] if w > 2.6 * h else (k * 5 + done) % 8; art = coat.repaint(it, f, cell, bool(k % 2), min_dot=0.88)
        if art is not None:                                                                    # keep only a breath of the wall's own dye
            art.C[:, :3] = 0.30 * art.C[:, :3] + 0.70; done += 1
    print("bare walls in front of starts, now painted:", done)


# ================================================================================================= the vulture
O = np.array([-64.5, 53.4, 42.2]); FW = np.array([64.5, 0, -42.2]) / math.hypot(64.5, 42.2); UP = np.array([0, 1.0, 0]); SD = np.cross(UP, FW)


def V(f, u, s=0.0):
    """Forward, up, side -> world. Forward looks down into the court."""
    return O + FW * f + UP * u + SD * s


def skin(coat, path, radii, n, tint, key="paint", solid=True, up=UP, caps=True):
    """A soft tube through world points; radii (across, up). tint: function (ring 0..1, angle array) -> colors, or a color."""
    P = np.asarray(path, float); T = ck.tangents(P); a = np.arange(n) / n * 2 * math.pi; rows = []
    for k, (p, t) in enumerate(zip(P, T)):
        x = ck.unit(np.cross(up, t)) if abs(np.dot(up, t)) < 0.985 else ck.unit(np.cross(FW, t)); y = np.cross(t, x); rw, rh = radii[k] if np.ndim(radii[k]) else (radii[k], radii[k]); rows.append(p + np.outer(np.cos(a) * rw, x) + np.outer(np.sin(a) * rh, y))
    W = np.concatenate(rows); m = len(P); I = [q for i in range(m - 1) for j in range(n) for A, B in [(i * n + j, i * n + (j + 1) % n)] for q in ((A, B, B + n), (A, B + n, A + n))]
    if caps:
        W = np.concatenate([W, [P[0], P[-1]]]); I += [(j, m * n, (j + 1) % n) for j in range(n)] + [((m - 1) * n + j, (m - 1) * n + (j + 1) % n, m * n + 1) for j in range(n)]
    I = np.array(I); f = np.cross(W[I[:, 1]] - W[I[:, 0]], W[I[:, 2]] - W[I[:, 0]]); cen = P[np.argmin(np.linalg.norm(W[I].mean(1)[:, None] - P[None], axis=2), 1)]; bad = (f * (W[I].mean(1) - cen)).sum(1) < 0; I[bad] = I[bad][:, ::-1]
    M = mf.Mesh(W, I, None, np.zeros((len(W), 2))); M.recompute_normals(True)
    if callable(tint):
        C = np.concatenate([np.broadcast_to(tint(k / (m - 1), a), (n, 3)) for k in range(m)] + ([tint(0, a)[:1] if np.ndim(tint(0, a)) > 1 else np.asarray(tint(0, a))[None], tint(1, a)[:1] if np.ndim(tint(1, a)) > 1 else np.asarray(tint(1, a))[None]] if caps else []))
    else:
        C = tint
    coat.B(key, M, C)
    if solid:
        coat.s.add(M.copy(), coat.mat["paint"], collide="mesh", visible=False, two_sided=True, hung=True)
    return M


def feather(coat, root, along, face, L, w, cols, seed, thick=0.5, solid=True):
    """A plate of old roofing cut like a feather: dark at the root, a pale band, a torn tip."""
    r = np.random.default_rng(seed); d = ck.unit(along); nn = ck.unit(np.asarray(face, float) - d * np.dot(face, d)); s = np.cross(d, nn); ts = np.array([0, 0.18, 0.45, 0.70, 0.86, 1.0]); ws = np.array([0.45, 0.85, 1.0, 0.92, 0.62, 0.04]) * w / 2 * r.uniform(0.92, 1.08, 6); bend = 0.045 * L * ts ** 2
    mid = np.array([root + d * L * t + nn * b for t, b in zip(ts, bend)]); lf, rt = mid - s * ws[:, None] - nn * 0.10 * w * (ws / w)[:, None], mid + s * (ws * r.uniform(0.86, 1.0, 6))[:, None] - nn * 0.10 * w * (ws / w)[:, None]; base, body, band, tip = (ck.rgb(c) for c in cols); col = [base, body, body * 1.08, band, tip, tip]
    P, C, I = [], [], []
    for sg in (1, -1):
        o = len(P); off = nn * sg * thick / 2
        for k in range(6):
            P += [lf[k] + off, mid[k] + off * 1.5, rt[k] + off]; c = col[k] * (1.0 if sg > 0 else 0.72); C += [c * 0.86, c * 1.14, c]
        for k in range(5):
            for j in (0, 1):
                q = [o + 3 * k + j, o + 3 * k + j + 1, o + 3 * k + j + 4, o + 3 * k + j + 3]; I += [(q[0], q[1], q[2]), (q[0], q[2], q[3])] if sg > 0 else [(q[0], q[2], q[1]), (q[0], q[3], q[2])]
    P, I, C = np.array(P), np.array(I), np.array(C); f = np.cross(P[I[0, 1]] - P[I[0, 0]], P[I[0, 2]] - P[I[0, 0]]); I = I[:, ::-1] if f @ nn < 0 else I; rim = []
    for e in (0, 2):
        for k in range(5):
            a, b = 3 * k + e, 3 * k + 3 + e; rim += [(a, b, b + 18), (a, b + 18, a + 18)]
    rim = np.array(rim); f = np.cross(P[rim[:, 1]] - P[rim[:, 0]], P[rim[:, 2]] - P[rim[:, 0]]); out = P[rim].mean(1) - mid[2]; out -= np.outer(out @ d, d); bad = (f * out).sum(1) < 0; rim[bad] = rim[bad][:, ::-1]
    n1 = len(P); P2 = np.concatenate([P, P]); C2 = np.concatenate([C, C * 0.8]); I2 = np.concatenate([I, rim + n1]); m = mf.Mesh(P2, I2, None, np.zeros((len(P2), 2))); m.recompute_normals(True); coat.B("paint", m, C2)
    if solid:
        coat.s.add(m.copy(), coat.mat["paint"], collide="mesh", visible=False, hung=True)


def disc(coat, c, nn, r, col, n=14, key="glow", sq=1.0, turn=0.0):
    M = ck.frame(c, nn); a = np.arange(n) / n * 2 * math.pi; q = np.outer(np.cos(a) * r, M[:3, 0]) + np.outer(np.sin(a) * r * sq, M[:3, 1]); P = np.concatenate([c + q, [c]]); I = np.array([(j, (j + 1) % n, n) for j in range(n)]); I = I[:, ::-1] if np.cross(P[1] - P[0], P[n] - P[0]) @ nn < 0 else I
    coat.B(key, mf.Mesh(P, I, np.tile(ck.unit(nn), (n + 1, 1)), np.zeros((n + 1, 2))), col)


def vulture(coat):
    dark, blue, edge = ck.rgb("#20184a"), ck.rgb("#3b3aa0"), ck.rgb("#6a7be6"); r = np.random.default_rng(5)
    body = [V(-21, 3), V(-16, 7), V(-9, 14), V(-2, 24), V(3, 33), V(7.5, 39.5), V(10.5, 42)]
    skin(coat, body, [(3, 2), (8, 6), (12.2, 10.5), (12.8, 11.2), (10.5, 9.5), (6.0, 5.6), (3.0, 3.0)], 14, lambda t, a: np.where((np.floor(a / (2 * math.pi) * 14 + 0.5) % 2 == 0)[:, None], dark * (0.9 + 0.5 * t), blue * (0.7 + 0.5 * t)))
    for s in (-1, 1):                                                                          # trousers, shins, toes round the rim
        skin(coat, [V(-6, 12, 6.5 * s), V(-3.5, 6.5, 6.2 * s), V(-1.2, 3.4, 5.8 * s)], [(4.4, 4.4), (3.0, 3.0), (1.5, 1.5)], 8, "#2b2364"); skin(coat, [V(-1.4, 4.2, 5.8 * s), V(0.2, 1.2, 5.6 * s)], [1.15, 1.25], 7, "#f0a63a")
        for o in (-1.9, 0.0, 1.9):
            skin(coat, [V(0.0, 1.2, (5.6 + 0.4 * o) * s), V(2.4, 1.9, (5.6 + 0.9 * o) * s), V(4.3, 0.2, (5.6 + 1.15 * o) * s), V(4.6, -2.2, (5.6 + 1.2 * o) * s)], [0.95, 0.9, 0.75, 0.6], 6, "#f0a63a"); skin(coat, [V(4.5, -1.8, (5.6 + 1.2 * o) * s), V(4.4, -4.0, (5.6 + 1.2 * o) * s), V(3.2, -5.4, (5.6 + 1.2 * o) * s)], [0.72, 0.45, 0.06], 5, INK)
    P0, SK = "#ff8f7c", ck.rgb("#ff9a86"); neck = ck.spline([V(8.0, 39.5), V(13.5, 42.2), V(19.5, 41.0), V(25.5, 42.2), V(30.2, 46.8), V(32.4, 51.8), V(33.8, 56.6)], 1.9); n = len(neck)
    skin(coat, neck, [(3.3 - 1.0 * k / n + (0.22 if k % 2 else -0.12),) * 2 for k in range(n)], 9, lambda t, a: SK * (0.80 if int(round(t * (n - 1))) % 2 else 1.06))
    for k in range(18):                                                                        # the ruff: bone spikes round the root of the neck
        a = 2 * math.pi * k / 18; ax = ck.unit(V(13.5, 42.2) - V(8, 39.5)); x, y = SD, np.cross(ax, SD); q = np.cos(a) * x + np.sin(a) * y; feather(coat, V(10.6, 40.8) + q * 2.2, q * 1.0 + ax * (0.45 if k % 2 else 0.12), ax, 7.6 if k % 2 else 6.2, 2.7, (BONE, BONE, "#ffe0a8", "#ffd58c"), 40 + k, 0.35, solid=False)
    c0, c1 = V(18.6, 41.1), V(21.2, 41.2); skin(coat, [c0, c1], [3.45, 3.45], 12, INK, caps=False); ax = ck.unit(c1 - c0)                                 # a studded collar, of course
    for k in range(11):
        a = 2 * math.pi * k / 11; q = np.cos(a) * SD + np.sin(a) * np.cross(ax, SD); c = (c0 + c1) / 2; coat.rod(c + q * 3.3, c + q * 5.6, 0.75, "#dfe6ee", 5, r1=0.04)
    head = [V(29.8, 55.2), V(31.6, 56.8), V(34.6, 57.6), V(37.8, 56.8), V(40.4, 55.2)]; skin(coat, head, [(1.6, 1.8), (3.5, 3.9), (4.1, 4.5), (3.4, 3.7), (2.3, 2.5)], 12, lambda t, a: SK * (0.92 + 0.2 * np.sin(a))[:, None] if False else np.outer(0.92 + 0.16 * np.sin(a), SK))
    skin(coat, [V(39.6, 55.8), V(43.4, 56.0), V(47.0, 54.6), V(49.4, 51.4), V(49.6, 47.8)], [(2.35, 2.2), (2.0, 1.9), (1.55, 1.6), (0.95, 1.05), (0.08, 0.08)], 9, lambda t, a: np.outer(np.ones(len(a)), ck.rgb("#ffc24d") * (1 - t ** 3) + ck.rgb("#3a1430") * t ** 3)); skin(coat, [V(39.4, 53.0), V(43.6, 52.2), V(46.2, 51.0)], [(1.9, 1.0), (1.4, 0.8), (0.3, 0.2)], 7, "#e08a2c")
    for s in (-1, 1):                                                                          # one eye is watching; the other was sewn shut
        nn = ck.unit(SD * s + FW * 0.52 + UP * 0.10); c = V(36.0, 57.9, 3.55 * s); disc(coat, c + nn * 0.35, nn, 2.45, INK, 16, "paint"); disc(coat, c + nn * 0.55, nn, 2.0, ACID if s < 0 else BONE, 16)
        M = ck.frame(c + nn * 0.75, nn)
        if s < 0:
            disc(coat, c + nn * 0.75, nn, 1.1, INK, 12, "glow", 1.0)
        else:
            for q in (1, -1):
                d = ck.unit(M[:3, 0] + q * M[:3, 1]); coat.rod(c + nn * 0.75 - d * 1.5, c + nn * 0.75 + d * 1.5, 0.26, INK, 4)
        coat.rod(V(33.4, 60.8, 3.0 * s) + nn * 0.6, V(39.0, 58.6, 2.7 * s) + nn * 1.3, 0.62, "#d8504e", 5, r1=0.5)
    for k, (f, u, L) in enumerate(((39.0, 58.6, 5.0), (37.2, 60.4, 7.6), (35.0, 61.6, 9.6), (32.6, 61.6, 10.4), (30.4, 60.2, 9.4), (28.9, 57.6, 7.8), (28.2, 54.4, 6.2), (27.0, 51.0, 4.8))):   # mohawk
        a = math.radians(66 + 13.5 * k); feather(coat, V(f, u) - FW * 0.6 * math.cos(a) - UP * 0.6, FW * math.cos(a) + UP * math.sin(a), SD, L, 3.3, (INK, PINK, PINK, ACID), 90 + k, 0.7)
    for s in (-1, 1):                                                                          # wings drawn up round its ears, hanging like a coat
        arm = ck.spline([V(2, 35, 7.0 * s), V(-3, 43, 17 * s), V(-4, 47, 25.5 * s), V(-1, 44, 33 * s), V(3.0, 36, 38.5 * s), V(5.5, 28, 40.5 * s)], 1.0); m = len(arm); skin(coat, arm[::4], [(3.6 - 2.5 * k / len(arm[::4]),) * 2 for k in range(len(arm[::4]))], 8, "#2b2364")
        for k in range(13):
            t = 0.10 + 0.90 * k / 12; p = arm[int(t * (m - 1))]; L = 15 + 20 * math.sin(math.pi * min(1, 0.18 + 0.72 * t)) ** 1.2; d = -UP + SD * s * (0.02 + 0.36 * t ** 2) - FW * (0.30 - 0.18 * t); feather(coat, p - UP * 0.4 - FW * 0.5, d, FW, L * r.uniform(0.93, 1.07), 5.4, ("#20184a", "#33349a" if k % 2 else "#2a2a82", "#5f7bf0", CORAL if k % 3 else GOLD), 200 + k + 50 * (s > 0), 0.6)
        for k in range(10):
            t = 0.05 + 0.90 * k / 9; p = arm[int(t * (m - 1))]; d = -UP + SD * s * (0.05 + 0.30 * t ** 2) + FW * 0.10; feather(coat, p + FW * 2.0 + UP * 0.8, d, FW, 10.5 - 2.5 * t, 5.0, ("#4a4cc4", "#4a4cc4", "#8fa2ff", BONE), 300 + k + 50 * (s > 0), 0.4, solid=False)
    for k in range(5):
        a = math.radians((k - 2) * 15); feather(coat, V(-18, 5.5, (k - 2) * 1.6), -FW * math.cos(a) * 0.8 - UP * 0.62 + SD * math.sin(a), UP, 19 - abs(k - 2) * 2, 5.2, ("#20184a", "#2a2a82", "#5f7bf0", CORAL), 400 + k, 0.6)
    tip = V(49.4, 48.4); mic = np.array([tip[0] + 1.5, 33.0, tip[2] - 1.0]); coat.cable(tip, mic + [0, 9.0, 0], 0.0, 0.11, 4, "#1a1236"); coat.rod(mic + [0, 9.2, 0], mic + [0, 1.6, 0], 0.72, "#26204c", 8, solid="box", r1=1.25); coat.rod(mic + [0, 1.7, 0], mic + [0, 0.9, 0], 1.75, GOLD, 10)                    # it stole the microphone
    skin(coat, [mic + [0, 1.4, 0], mic + [0, 0.4, 0], mic - [0, 1.2, 0], mic - [0, 2.7, 0], mic - [0, 3.4, 0]], [1.5, 2.3, 2.6, 1.9, 0.4], 10, lambda t, a: np.where((np.arange(len(a)) % 2 == int(round(t * 4)) % 2)[:, None], ck.rgb("#dfe6ee"), ck.rgb("#8b93ad")), up=FW); return mic


# ================================================================================================= smaller company
def iron_sheet(coat, c, L, W, yaw, pitch, roll, cell, seed):
    """A roof sheet that never landed: bent in three, painted on top. Solid: cover in the air and a place to stand."""
    r = np.random.default_rng(seed); M = np.asarray(mf.rot_euler(pitch, yaw, roll), float)[:3, :3]; x = np.array([-0.5, -0.17, 0.17, 0.5]) * L; h = np.array([0.05, 0.0, 0.02, 0.0]) * L + np.array([0, 0, 0, r.uniform(0.05, 0.14) * L]); u = (x - x[0]) / L; P, UV = [], []
    for z in (-W / 2, W / 2):
        P += [(a, b, z) for a, b in zip(x, h)]; UV += [(a, 0.0 if z < 0 else 1.0) for a in u]
    P = np.array(P); I = np.array([t for k in range(3) for t in ((k, k + 4, k + 5), (k, k + 5, k + 1))]); f = np.cross(P[I[0, 1]] - P[I[0, 0]], P[I[0, 2]] - P[I[0, 0]]); I = I if f[1] > 0 else I[:, ::-1]; UV = np.array(UV); solid = []
    top = mf.Mesh(P @ M.T + c, I, None, coat.uv(cell, UV[:, 0], UV[:, 1])); top.recompute_normals(True); coat.B("mural", top, "#ffffff"); solid.append(top); low = mf.Mesh((P - [0, 0.32, 0]) @ M.T + c, I[:, ::-1], None, np.zeros((8, 2))); low.recompute_normals(True); coat.B("paint", low, ("#5b2a6e", "#1d6f78", "#a8324a")[seed % 3]); solid.append(low)
    ring = [0, 1, 2, 3, 7, 6, 5, 4]; Q = np.concatenate([P[ring], P[ring] - [0, 0.32, 0]]); J = np.array([t for k in range(8) for t in ((k, (k + 1) % 8, 8 + (k + 1) % 8), (k, 8 + (k + 1) % 8, 8 + k))]); f = np.cross(Q[J[:, 1]] - Q[J[:, 0]], Q[J[:, 2]] - Q[J[:, 0]]); bad = (f * Q[J].mean(1)).sum(1) < 0; J[bad] = J[bad][:, ::-1]; m = mf.Mesh(Q @ M.T + c, J, None, np.zeros((16, 2))); coat.B("paint", m, "#fff0cd"); solid.append(m)
    coat.s.add(mf.concat([q.copy() for q in solid]), coat.mat["paint"], collide="mesh", visible=False, hung=True)


def saguaro(coat, x, y, z, H, seed, solid=True):
    """A cactus with a studded belt and a flower where the mohawk goes."""
    r = np.random.default_rng(seed); g = ["#1f9e86", "#2cb38f", "#178a80"][seed % 3]; w = 0.085 * H + 0.12; st = lambda t, a: np.where((np.arange(len(a)) % 2 == 0)[:, None], ck.rgb(g), ck.rgb(g) * 0.62) * (0.75 + 0.4 * t)  # noqa: E731
    skin(coat, [(x, y - 0.3, z), (x, y + 0.5 * H, z), (x, y + 0.92 * H, z), (x, y + H, z)], [w * 0.85, w, w * 0.9, w * 0.35], 8, st, solid=solid, up=FW, caps=False); b = r.uniform(0, 6.28)
    for k in range(int(r.integers(1, 3))):
        a = b + k * 2.7; d = np.array([math.cos(a), 0, math.sin(a)]); h = H * r.uniform(0.34, 0.55); o = np.array([x, y + h, z]); L = H * r.uniform(0.20, 0.36); e = o + d * (w + 0.13 * H); skin(coat, [o, e + [0, 0.02 * H, 0], e + [0, L * 0.6, 0] + d * 0.02 * H, e + [0, L, 0]], [w * 0.55, w * 0.62, w * 0.6, w * 0.2], 6, st, solid=False, up=UP, caps=False)
    for k in range(5):
        a = b + k * 1.257; coat.rod([x, y + H * 0.99, z], [x + 0.10 * H * math.cos(a), y + H * 1.09, z + 0.10 * H * math.sin(a)], 0.05 * w + 0.03, PINK if k % 2 else ACID, 3, r1=0.09 * w + 0.05)
    coat.rod([x, y + 0.26 * H, z], [x, y + 0.31 * H, z], w * 1.08, INK, 8)
    for k in range(5):
        a = b + 1.257 * k; q = np.array([math.cos(a), 0, math.sin(a)]); c = np.array([x, y + 0.285 * H, z]); coat.rod(c + q * w * 1.05, c + q * (w * 1.05 + 0.13), 0.07, "#eef2f6", 3, r1=0.01)


def windsock(coat, x, y, z, H, seed, solid=True):
    """Everything here leans the way the wind went."""
    c = [(CORAL, BONE), (PINK, INK), (GOLD, OX), (TEAL, BONE)][seed % 4]; r = np.random.default_rng(seed); coat.rod([x, y - 0.4, z], [x, y + H, z], 0.10, "#33285e", 5, solid="box" if solid else None); d = ck.unit(np.array([0.92, 0, -0.38]) + r.uniform(-0.12, 0.12, 3) * [1, 0, 1]); p = np.array([x, y + H - 0.35, z]); L = 0.42 * H; n = 6; q = [p + d * L * t - [0, 0.24 * L * t * t + 0.03 * L * math.sin(6 * t + seed), 0] for t in np.linspace(0, 1, n)]
    for k in range(n - 1):
        coat.rod(q[k], q[k + 1], 0.13 * L * (1 - 0.10 * k), c[k % 2], 7, r1=0.13 * L * (1 - 0.10 * (k + 1)), key="cloth")
    return p


def longhorn(coat, x, y, z, yaw, seed, H=2.3):
    """A skull on a post, still wearing its horns."""
    a = math.radians(yaw); F, S = np.array([math.sin(a), 0, math.cos(a)]), np.array([math.cos(a), 0, -math.sin(a)]); o = np.array([x, y + H, z]); coat.rod([x, y - 0.3, z], o + [0, 0.1, 0], 0.085, "#5b2a3a", 4)
    skin(coat, [o + F * 0.05 + [0, 0.62, 0], o + F * 0.22 + [0, 0.42, 0], o + F * 0.30 + [0, 0.05, 0], o + F * 0.36 - [0, 0.42, 0]], [(0.26, 0.16), (0.36, 0.22), (0.23, 0.18), (0.16, 0.10)], 7, BONE, solid=False, up=F)
    for s in (-1, 1):
        skin(coat, [o + S * s * 0.25 + [0, 0.50, 0], o + S * s * 0.85 + [0, 0.55, 0], o + S * s * 1.30 + [0, 0.85, 0], o + S * s * 1.38 + [0, 1.30, 0]], [0.13, 0.12, 0.08, 0.01], 5, lambda t, a: np.outer(np.ones(len(a)), ck.rgb(BONE) * (1 - t) + ck.rgb(CORAL) * t), solid=False, up=F); disc(coat, o + F * 0.44 + S * s * 0.15 + [0, 0.33, 0], F + S * s * 0.5, 0.095, ACID if seed % 2 else PINK, 6)


def flags(coat, p0, p1, sag, seed):
    """Used-car pennants, one after the other, all blown the same way."""
    p = coat.cable(p0, p1, sag, 0.03, 6, "#33285e"); L = float(np.linalg.norm(np.subtract(p1, p0))); n = int(L / 1.5); q = ck.sagging(p0, p1, sag, n); c = [CORAL, BONE, TEAL, GOLD, PINK]; P, I, C = [], [], []
    for k in range(1, n):
        a, b = q[k] - (q[k] - q[k - 1]) * 0.36, q[k] + (q[k] - q[k - 1]) * 0.36; e = q[k] + [0.42, -0.95, -0.18]; o = len(P); P += [a, b, e]; I.append((o, o + 1, o + 2)); C += [ck.rgb(c[(k + seed) % 5])] * 3
    m = mf.Mesh(np.array(P), np.array(I), None, np.zeros((len(P), 2))); coat.B("cloth", m, np.array(C))


# ================================================================================================= placement
def dress(author, coat, old_bvh):
    s, T = author.scene, author.t; rng = np.random.default_rng(31); lamps = []; spawns = [(np.array(p["position"]), p["yaw"]) for p in s.ffa] + [(np.array(s.warmup_pt["position"]), s.warmup_pt["yaw"])]; team = [(np.array(p["position"]), p["yaw"]) for v in s.teams.values() for p in v]; near = np.array([[p[0], p[2]] for p, _ in spawns + team])
    g = lambda q_: np.array([[p["position"][0], p["position"][2]] for p in q_]) if len(q_) else np.zeros((1, 2)) + 1e6  # noqa: E731
    loot, pads, stat = g(s.caches), g(s.pads), g(s.stations); routes = [(np.array(r["start"])[[0, 2]], np.array(r["end"])[[0, 2]], max(2.6, r.get("width", 5.0) / 2 + 0.3)) for r in s.check_routes]; dist = lambda A, x, z: float(np.hypot(A[:, 0] - x, A[:, 1] - z).min()); spots = []; ang = np.linspace(0, 2 * math.pi, 13)[:-1]  # noqa: E731

    def free(x, z, r, solid=True, room=1.7):
        """Bare sand with open sky, and still a way round."""
        if max(abs(x), abs(z)) > 206 or dist(near, x, z) < r + (6.4 if solid else 2.4) or dist(loot, x, z) < r + 2.6 or dist(pads, x, z) < r + 10 or dist(stat, x, z) < r + 3 or any(math.hypot(x - a, z - b) < r + c + 0.5 for a, b, c in spots):
            return False
        for a, b, half in routes:
            q = np.array([x, z]); u = np.clip(((q - a) @ (b - a)) / max((b - a) @ (b - a), 1e-6), 0, 1)
            if np.linalg.norm(q - a - (b - a) * u) < r + half:
                return False
        P = np.array([[x, 70.0, z]] + [[x + q * math.cos(a), 70.0, z + q * math.sin(a)] for q in ((r, r + room) if solid else (r,)) for a in ang]); d, hit = old_bvh.intersect(P, np.tile([0, -1.0, 0], (len(P), 1)), 200)[:2]; y = 70.0 - d; gy = np.array([author.land_y(p[0], p[2]) for p in P]); return bool((np.abs(y - gy) < 0.45).all())
    gy = lambda x, z, r=0.3: min(author.land_y(x + r * math.cos(a), z + r * math.sin(a)) for a in ang[::3])  # noqa: E731
    import stonewood_coat as sw
    n = dict(cactus=0, sock=0, horn=0, amp=0); tall = []

    def put(kind, x, z, yaw, seed):
        y = gy(x, z)
        if kind == "cactus":
            H = 3.0 + 3.6 * np.random.default_rng(seed).random(); saguaro(coat, x, y, z, H, seed); spots.append((x, z, 0.8))
            for k in range(2):
                a = seed * 1.7 + 2.4 * k; q = (x + 1.8 * math.cos(a), z + 1.8 * math.sin(a))
                if free(*q, 0.35, False):
                    saguaro(coat, q[0], gy(*q), q[1], 0.9 + 0.5 * k, seed + 7 + k, False)
        elif kind == "sock":
            H = 7.0 + 2.5 * np.random.default_rng(seed).random(); tall.append(windsock(coat, x, y, z, H, seed)); spots.append((x, z, 0.6))
        elif kind == "horn":
            longhorn(coat, x, y, z, yaw, seed); spots.append((x, z, 0.9))
        else:
            sw.amp(coat, x, y - 0.15, z, yaw, seed, 2); spots.append((x, z, 1.5))
        n[kind] += 1
    kinds = ("cactus", "amp", "sock", "horn"); need = dict(cactus=0.8, sock=0.35, horn=0.35, amp=1.35)
    for i, (p, yaw) in enumerate(spawns):
        k = i; got = 0; used = []
        for d in (9, 11, 13.5, 16.5, 20, 25, 31):
            for o in (14, -14, 24, -24, 36, -36, 50, -50):
                a = math.radians(yaw + o); x, z = p[0] + d * math.sin(a), p[2] + d * math.cos(a); kd = kinds[(k + got) % 4]
                if got < 3 and all(abs(o - q) > 18 for q in used) and free(x, z, need[kd], kd != "horn"):
                    put(kd, x, z, yaw + o + 180, 100 + 5 * i + got); used.append(o); got += 1
        for d in (7, 9, 11, 14, 18, 23):                                                          # crowded starts: skulls only, nothing to bump into
            for o in (18, -18, 30, -30, 44, -44, 60, -60, 78, -78):
                a = math.radians(yaw + o); x, z = p[0] + d * math.sin(a), p[2] + d * math.cos(a)
                if got < 2 and all(abs(o - q) > 18 for q in used) and free(x, z, 0.35, False):
                    put("horn", x, z, yaw + o + 180, 160 + 5 * i + got); used.append(o); got += 1
        if got < 2:
            print("  start %d: %d pieces" % (i, got))
    for x, z in mf.poisson_disk((-204, -204, 204, 204), 15.0, 1500, seed=8):
        kd = kinds[int(rng.choice(4, p=(0.52, 0.10, 0.22, 0.16)))]
        if n[kd] < dict(cactus=64, sock=40, horn=34, amp=20)[kd] and free(x, z, need[kd], kd != "horn"):
            put(kd, x, z, math.degrees(math.atan2(near[np.argmin(np.hypot(near[:, 0] - x, near[:, 1] - z)), 0] - x, near[np.argmin(np.hypot(near[:, 0] - x, near[:, 1] - z)), 1] - z)), 600 + sum(n.values()))
    m = 0; roofs = [(np.array([x, h + it.mesh.P[:, 1].min() * 0 + author.land_y(x, z) + 0.6, z]), w, L, yaw) for it, d, yaw, w, L, (x, z), h in author.tag["roof"]]; order = np.argsort([dist(near, c[0], c[2]) for c, *_ in roofs]); seen = set()
    for i in order:                                                                            # flags from roof to roof, over the lanes
        c = roofs[i][0]
        for j in np.argsort([np.linalg.norm(c - q[0]) for q in roofs])[1:4]:
            e = roofs[j][0]; L = np.linalg.norm(c - e); key = (min(i, j), max(i, j))
            if key in seen or not 16 < L < 38 or m >= 44 or abs(c[0]) < 26 and abs(c[2]) > 118:
                continue
            seen.add(key); d = (e - c) / L; a, b = c + d * roofs[i][1] * 0.45 + [0, 1.6, 0], e - d * roofs[j][1] * 0.45 + [0, 1.6, 0]; flags(coat, a, b, 1.1, m); m += 1
            break
    print("placed", n, "flag lines", m); return spawns, team, lamps


def air(author, coat, team, old):
    """Sheets the wind never put down, and three ways through the sky."""
    for i, (x, y, z, L, cell) in enumerate(((60, 26, -104, 14, 0), (-58, 30, -112, 13, 5), (104, 34, -62, 15, 2), (-118, 32, -66, 14, 7), (130, 28, 30, 13, 6), (-140, 34, 58, 15, 0), (78, 42, 62, 14, 5), (52, 30, 116, 14, 4), (-60, 28, 122, 13, 1), (158, 40, 108, 15, 3), (160, 36, -118, 14, 1), (-160, 38, -128, 15, 6), (-164, 30, 142, 13, 2), (20, 52, -70, 15, 7), (30, 58, 74, 14, 3), (96, 62, 2, 16, 4), (-20, 66, -34, 14, 5), (62, 78, -40, 15, 0))):
        y = ck.shy(x, z, y, L * 0.4, [team[:len(team) // 2], team[len(team) // 2:]], old, 20.0); r = np.random.default_rng(50 + i); iron_sheet(coat, np.array([x, y, z], float), L, L * 0.55, r.uniform(0, 360), r.uniform(-9, 9), r.uniform(-8, 8), cell, 50 + i)
    a = np.radians(np.linspace(205, 205 + 560, 34)); k = np.linspace(0, 1, 34); cx, cz = -62.0, 40.0; rad = 66 + 6 * np.sin(k * 9); hh = 26 + 96 * k ** 0.85; coat.line("THE THERMAL", np.stack([np.clip(cx + rad * np.sin(a), -186, 200), hh, np.clip(cz + rad * np.cos(a), -200, 186)], 1), ACID, R=4.8, every=42, dart=10)
    coat.line("THE GULCH", [(20, 20, -186), (8, 17, -140), (-3, 13, -90), (3, 14, -48), (0, 15, -16), (-2, 15, 14), (3, 16, 48), (8, 15, 92), (-6, 18, 140), (-20, 21, 186)], PINK, R=4.6, every=38, dart=9)
    coat.line("TAIL WIND", [(196, 26, 96), (150, 34, 70), (104, 42, 40), (62, 54, 22), (26, 62, 26), (-6, 64, 10), (-44, 62, -22), (-92, 52, -44), (-140, 40, -40), (-192, 30, -14)], "#ffffff", R=4.8, every=38, dart=9)


def env(author):
    s = author.scene; e = s.env; e.sky(mode="panorama", panorama="sky/windseam-noon.jpg", sunGlow=0.0, energy=1.0); e.sun(azimuth=SUN_AZ, elevation=SUN_EL, color="#fff0d0", intensity=1.12, shadowStrength=.70); e.ambient(sky="#a3b6e6", equator="#c09a94", ground="#b0705a", intensity=1.0); e.fog(density=0.0, color="#f6c9a0"); e.data["reflections"]["probe"] = [1, 14, -50]


def finish(author, look, install):
    import json
    import sys
    from mapforge.mapdata import MapData
    env(author); s = author.scene; old = MapData(os.path.join(ck.LANE, "windseam", "backup", "forge-windseam.20261222_2000")).collision_bvh(); board, sand, strata = materials(); coat = ck.Coat(s, mural=board, mural_cells=(2, 4))
    author.scene.mats[[k for k, m in enumerate(s.mats) if m.name == "ironstone"][0]].params.update(colors=("#8e2a3a", "#ff6b45", "#5a2048", "#fbd9a0", "#d8433a")); team = [(np.array(p["position"]), p["yaw"]) for v in s.teams.values() for p in v]; sxz = np.array([[p["position"][0], p["position"][2]] for p in s.ffa] + [[p[0], p[2]] for p, _ in team] + [[s.warmup_pt["position"][0], s.warmup_pt["position"][2]]])
    dye(author, None); stripe_shells(author); paint_walls(author, coat, sxz); bare_walls(author, coat, [(np.array(p["position"], float), p["yaw"]) for p in s.ffa] + team + [(np.array(s.warmup_pt["position"], float), s.warmup_pt["yaw"])]); mic = vulture(coat); starts, team, lamps = dress(author, coat, old); air(author, coat, team, old)
    if os.environ.get("COAT_COUNT"):
        print(sorted(((v, k) for k, v in coat.count.items()), reverse=True)[:30]); print(sorted(((i.mesh.nt, s.mats[i.mat].name) for i in s.items if i.visible), reverse=True)[:30])
    coat.flush(("paint", "cloth", "mural")); land(author, sand, strata, coat); s.bake_ao(rays=10, radius=3.6, strength=.60); coat.flush(("glow", "air")); ck.slim(s, ("concrete-stock", "ash-concrete", "fired-concrete", "bone-ceramic-concrete", "graphite-metal", "teal-metal", "amber-metal", "ironstone"), tol=0.05); ck.pack(s)
    sky = os.path.join(ck.HERE, "build", "windseam", "sky-%s.jpg" % ck.source_hash(paint_sky, cloud)); os.makedirs(os.path.join(os.path.dirname(sky), "forge-windseam", "sky"), exist_ok=True)
    if not os.path.exists(sky):
        paint_sky(sky)
    out, errors = ck.finish(s, "windseam", sky, boost=1.4, cell=-1)
    for p_ in ck.clearance(coat):
        print("  CLEARANCE", p_)
    for row in ck.line_check(coat, MapData(out).collision_bvh()):
        print(" ", row)
    if look:
        ck.previews(out, json.load(open(os.path.join(ck.HERE, "windseam_shots.json"))), os.path.join(ck.LANE, "windseam", "look"), W=960, H=540)
    if "--check" in sys.argv:
        s.check(out=os.path.join(ck.LANE, "windseam", "check"))
    if install and not errors:
        ck.install(out, "windseam")


if __name__ == "__main__":
    import sys
    paint_sky(sys.argv[1])
