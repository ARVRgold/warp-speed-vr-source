#!/usr/bin/env python3
"""THE HULL, fourth coat, outside: the pictures. NIGHT WATCH: a night cut in lino. A sky of paper clouds that open in scalloped rings round the moon, a black sea of lens cuts, a yard paved with the
plates of dead ships, a fish as long as the ship. All drawn here, no letters, no numbers.

  python3 coat_hull4_art.py <folder> [names]   writes them as pictures to look at"""
import math
import os
import sys

import numpy as np
from PIL import Image

import coatkit_c as ck  # noqa: F401  (puts mapforge on the path)
from mapforge import noise as nz, texgen as tg

import coat_hull3_art as a3
from coat_hull3_art import arr, box, grow, oval

INK, BONE, RED, TEAL, MINT, ORANGE, GOLD = "#0a0c12", "#f0e4c4", "#c2341f", "#12766c", "#46c8a0", "#f0761f", "#ffc42e"
FIRES = ((24, 30, 11.0), (330, 24, 8.0), (168, 24, 7.5), (268, 34, 5.0))                 # azimuth, half width, height of the glow over the works; the last one is the city


def rgb(c):
    return np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)], float) / 255 if isinstance(c, str) else np.asarray(c, float)


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


# ================================================================================================= the sky
def bellies(phi, width, bulge, seed):
    """How far the puffs of one cloud ring reach toward the moon, 0..bulge, by the angle round the moon; cut with a knife: short straight pieces."""
    q = np.random.default_rng(seed); n = max(5, int(round(360 / width))); w = q.uniform(0.55, 1.5, n); k = np.concatenate([[0], np.cumsum(w / w.sum() * 360)]); X, Y = [], []
    for a, b in zip(k[:-1], k[1:]):
        d = q.uniform(0.45, 1.0) * bulge * min(1.4, (b - a) / width); T = np.concatenate([[0, 0.03], np.sort(np.linspace(0.12, 0.88, 8) + q.uniform(-0.03, 0.03, 8)), [0.97]]); sk = q.uniform(0.75, 1.35); two = q.random() > 0.5; cut = q.uniform(0.35, 0.65)
        for t in T:
            u = t ** sk; v = math.sqrt(max(0.0, 1 - (2 * u - 1) ** 2)) ** 0.9 * (1 - (0.40 * math.exp(-((t - cut) / 0.06) ** 2) if two else 0)); X.append(a + (b - a) * t); Y.append(d * v)
    return np.interp((phi + q.uniform(0, 360)) % 360, np.array(X + [360.0]), np.array(Y + [Y[0]]))


def sky(path, moon=(90.0, 22.5), W=2048, H=1024):
    ss = 3; w, h = W * ss, H * ss // 2; A, E = np.meshgrid(((np.arange(w) + 0.5) / w * 360).astype(np.float32), (90 - (np.arange(h) + 0.5) / h * 90).astype(np.float32)); a, e = np.radians(A), np.radians(E)
    D = np.stack([np.sin(a) * np.cos(e), np.sin(e), np.cos(a) * np.cos(e)], -1).astype(np.float32); ma, me = math.radians(moon[0]), math.radians(moon[1]); m = np.array([math.sin(ma) * math.cos(me), math.sin(me), math.cos(ma) * math.cos(me)]); r_ = np.array([-math.cos(ma), 0, math.sin(ma)]); u_ = np.cross(m, r_); u_ *= np.sign(u_[1])
    dist = np.degrees(np.arccos(np.clip(D @ m, -1, 1))); phi = np.degrees(np.arctan2(D @ u_, D @ r_)) % 360; del D
    img = np.ones((h, w, 3), np.float32) * rgb("#071019").astype(np.float32)
    for (R, c) in ((23, "#0e2a30"), (19.0, "#174446"), (15.4, "#2d6e64")):                 # rings of light round the moon, flat inks
        img[dist < R * (1 + 0.03 * np.sin(np.radians(phi * 7)))] = rgb(c)
    q = np.random.default_rng(5)
    for k in range(260):                                                                     # stars: four cuts each
        az, el = q.uniform(0, 360), math.degrees(math.asin(q.uniform(0.10, 0.99))); s = q.uniform(0.18, 0.60) * (1.5 if k % 13 == 0 else 1); c = 1 / max(0.12, math.cos(math.radians(el))); i0, i1 = int((az - 2 * s * c) / 360 * w), int((az + 2 * s * c) / 360 * w) + 1; j0, j1 = int((90 - el - 2 * s) / 90 * h), int((90 - el + 2 * s) / 90 * h) + 1
        if i0 < 0 or i1 >= w or j0 < 0 or j1 >= h or dist[(j0 + j1) // 2, (i0 + i1) // 2] < 16.5:
            continue
        x, y = np.abs((A[j0:j1, i0:i1] - az) / c) / s, np.abs(E[j0:j1, i0:i1] - el) / s; img[j0:j1, i0:i1][(np.sqrt(x) + np.sqrt(y)) < 1.0] = rgb(BONE)
    glow, town = np.zeros((h, w), np.int8), np.zeros((h, w), np.int8)                        # how many steps of firelight, of the city's
    wob = 1 + 0.08 * np.sin(np.radians(A * 11)) + 0.06 * np.sin(np.radians(A * 27 + E * 50))
    for n, (az, hw, hh) in enumerate(FIRES):
        x = (A - az + 180) % 360 - 180
        for k, f in enumerate((1.75, 1.25, 0.85, 0.48)):
            v = (x / (hw * f * wob)) ** 2 + (E / (hh * f * wob)) ** 2 < 1; glow = np.maximum(glow, v * (k + 1)) if n < 3 else glow; town = np.maximum(town, v * (k + 1)) if n == 3 else town
    city = town > glow; glow = np.maximum(glow, town); FIRE = np.array([rgb(c) for c in ("#000000", "#4c1c24", "#97341f", "#e8661c", "#ffb02c")], np.float32); CITY = np.array([rgb(c) for c in ("#000000", "#2c1a40", "#5a2560", "#a83a78", "#ee6a84")], np.float32)
    lit = lambda c, g, k: np.where((g > 0)[..., None], np.where(city[..., None], CITY[g], FIRE[g]) * k + (1 - k) * c, c)  # noqa: E731
    img = lit(img, glow, 0.92)
    #        base   gap to its back  puff width (degrees round the moon)  bulge   ink
    RINGS = [(21.0, 11.0, 34, 3.6, "#5fa58c"), (30.0, 12.0, 30, 5.0, "#2f7a70"), (41.0, 15.0, 26, 6.2, "#1b565a"), (55.0, 19.0, 24, 7.6, "#133a42"), (72.0, 25.0, 25, 9.4, "#184446"), (95.0, 30.0, 26, 11.0, "#0f2c38"), (121.0, 34.0, 32, 12.0, "#143640"), (150.0, 40.0, 60, 11.0, "#0d2430")]
    dots = lambda g: (lambda u, v: np.hypot(u - np.floor(u) - 0.5, v - np.floor(v) - 0.5))((A * np.cos(np.radians(np.clip(E, 0, 68))).round(1) + E) / g * 0.7071, (A * np.cos(np.radians(np.clip(E, 0, 68))).round(1) - E) / g * 0.7071)  # noqa: E731
    H_ = dots(1.7)
    for n, (base, thick, width, bulge, col) in enumerate(RINGS):
        q = np.random.default_rng(40 + n); pp = np.arange(3600) / 10.0; slow = base * (0.09 * np.sin(np.radians(pp * 2 + q.uniform(0, 360))) + 0.06 * np.sin(np.radians(pp * 3 + q.uniform(0, 360)))) * (0.4 if n == 0 else 1.0)
        near = base + slow - bellies(pp, width, bulge, 60 + n); far = base + slow + thick * (0.72 + 0.55 * np.sin(np.radians(pp * (2 + n % 3) + q.uniform(0, 360)))) + bellies(pp, width * 0.8, bulge * 0.6, 90 + n); j = np.minimum((phi * 10).astype(int), 3599); N, F = near[j], far[j]; d = dist - N; back = F - dist; on = (d > 0) & (back > 0); c = rgb(col)
        paint = lit(np.ones((h, w, 3), np.float32) * c.astype(np.float32), glow, 0.86); img[on] = paint[on]
        s = smooth(0.0, 1.0, np.clip(d / (bulge * 1.9 + 1), 0, 1)); dot = on & (H_ < 0.60 * np.sqrt(0.75 * s)); img[dot] = paint[dot] * 0.62                                                                   # dots, dense away from the moon
        for k in range(4):                                                                   # long cuts that follow the puffs and run out
            o = bulge * (0.42 + 0.50 * k) + 0.35 * np.sin(np.radians(pp * 17 + k * 80)); t = (0.34 - 0.05 * k) * (1 + base / 90) * np.clip(1.2 * np.sin(np.radians(pp * q.integers(5, 10) + q.uniform(0, 360))) + 0.2 + 0.6 * np.sin(np.radians(pp * q.integers(13, 23) + q.uniform(0, 360))), 0, 1.3); g = on & (np.abs(d - o[j]) < t[j]); img[g] = np.clip(paint[g] * 1.55 + 0.02, 0, 1)
        lw = (0.45 + 0.80 * math.exp(-base / 45)) * np.clip(0.75 + 0.6 * np.sin(np.radians(pp * 9 + n * 37)), 0.2, 1.3); lip = on & (d > 0.45) & (d < (0.45 + lw)[j]); rim = np.clip(rgb("#dff0c8") * (0.55 + 0.55 * math.exp(-base / 40)), 0, 1); img[lip] = rim
        img[(np.abs(d) < 0.38) & (back > -0.2)] = rgb("#04070b"); img[(np.abs(back) < 0.26) & (d > 0)] = rgb("#04070b")
    img = soften(img).reshape(H // 2, ss, W, ss, 3).mean((1, 3)); a2 = (np.arange(W) + 0.5) / W * 360; e2 = -(np.arange(H // 2) + 0.5) / (H // 2) * 90; low = far_sea(a2)[None] * (0.35 + 0.65 * smooth(-40, -8, e2))[:, None, None]
    out = np.concatenate([img, np.broadcast_to(low, (H // 2, W, 3))]); Image.fromarray((np.clip(out, 0, 1) * 255 + 0.5).astype(np.uint8)).save(path, quality=92, subsampling=0)


def soften(a, k=(0.06, 0.24, 0.40, 0.24, 0.06)):
    for ax in (1, 0):
        b = np.zeros_like(a)
        for i, w in zip(range(-2, 3), k):
            b += np.float32(w) * (np.roll(a, i, 1) if ax == 1 else a[np.clip(np.arange(len(a)) - i, 0, len(a) - 1)])
        a = b
    return a


def far_sea(az, moon=90.0):
    """The sea at the horizon, by azimuth."""
    c = np.ones((np.size(az), 1)) * rgb("#0a1c24")
    for n, (f, hw, _) in enumerate(FIRES):
        k = np.exp(-(((np.asarray(az) - f + 180) % 360 - 180) / (0.8 * hw)) ** 2)[:, None]; c = c * (1 - 0.6 * k) + rgb("#5a2414" if n < 3 else "#3a1840") * 0.6 * k
    k = np.exp(-(((np.asarray(az) - moon + 180) % 360 - 180) / 16.0) ** 2)[:, None]; return c * (1 - 0.55 * k) + rgb("#2c5a52") * 0.55 * k


# ================================================================================================= tiles
def sea(size=1024, rev="", **_):
    """Calm oily water cut in lino: broad crests with a gouged under side, long lens strokes between them, a bright lip on the big ones. The vertex color says which ink. 2 : 1, repeats both ways."""
    W, H = size, size // 2; ss = 2; X, Y = np.meshgrid((np.arange(W * ss) + 0.5) / (W * ss) * 2, (np.arange(H * ss) + 0.5) / (H * ss)); img = np.ones((H * ss, W * ss)) * 0.13; r = np.random.default_rng(3); rows = 8; two = 2 * math.pi; warp = 0.020 * np.sin(two * X) + 0.012 * np.sin(two * (1.5 * X + 0.3)) + 0.006 * np.sin(two * 4 * X)
    for k in range(rows):
        y0 = (k + 0.5) / rows; x = r.uniform(0, 2); end = x + 2
        while x < end - 0.05:
            L = min(r.choice([0.16, 0.30, 0.50, 0.70]) * r.uniform(0.8, 1.25), end - x - 0.02); t = r.uniform(0.040, 0.066) * (0.45 + 0.75 * min(1, L / 0.4)); yc = y0 + r.uniform(-0.018, 0.018); u = ((X - x) % 2) / L; v = (Y + warp - yc + 0.5) % 1 - 0.5; f = np.clip(np.minimum(u / 0.35, (1 - u) / 0.65), 0, 1) ** 0.8; w = v - 0.010 * np.sin(u * 7 + k); on = (u < 1) & (np.abs(w) < t * f * 0.5); img[on] = r.choice([0.42, 0.56, 0.56, 0.74])
            teeth = np.abs((u * L * 26) % 1 - 0.5) * 2; cut = on & (w > t * f * (0.02 + 0.42 * teeth)); img[cut] = 0.13               # the gouge bites into the under side
            if L > 0.28:
                img[(u < 1) & (np.abs(w + 0.58 * t * f + 0.006) < 0.0050 * f)] = 0.98
            x += L + r.uniform(0.02, 0.08)
    a = img.reshape(H, ss, W, ss).mean((1, 3)); return tg.out(np.dstack([a, a, a]), None, 0.9)


def quilt(n, size, seed, least, most):
    """Cuts the tile into rectangles: a list of (x, y, w, h) in 0..1, and which one each pixel belongs to. Repeats at the edges because the first cuts do."""
    r = np.random.default_rng(seed); todo, done = [(0.0, 0.0, 1.0, 1.0)], []
    while todo:
        x, y, w, h = todo.pop(0); a = w * h
        if (a < most and r.random() < 0.55) or a < least * 1.9 or min(w, h) < 0.16:
            done.append((x, y, w, h)); continue
        c = r.uniform(0.34, 0.66)
        todo += [(x, y, w * c, h), (x + w * c, y, w * (1 - c), h)] if w > h * r.uniform(0.8, 1.2) else [(x, y, w, h * c), (x, y + h * c, w, h * (1 - c))]
    return done


def plates(size=1024, rev="", seed=11, **_):
    """The yards, 26 m a tile: plates cut out of dead ships and laid in the mud, each with a piece of the paint it had: bars, dots, checks, a corner of a star. Dark, two inks and a little bone."""
    n = size; y, x = (np.mgrid[0:n, 0:n] + 0.5) / n; r = np.random.default_rng(seed); wx, wy = 0.0014 * np.sin(2 * math.pi * (3 * y + 0.2)), 0.0014 * np.sin(2 * math.pi * (2 * x + 0.6)); X, Y = (x + wx) % 1, (y + wy) % 1; img = np.ones((n, n, 3)) * rgb("#0a1012"); f = nz.tile_fbm(n, 30, 3, 0.5, 5, 0.0)
    pal = [("#64201a", "#84301e"), ("#3a1a34", "#4c2444"), ("#64201a", "#48160f"), ("#7a2c1a", "#5e2014"), ("#6e3a1a", "#5a2c14"), ("#173a40", "#122c32"), ("#4a1a26", "#38121e")]
    for k, (a, b, w, h) in enumerate(quilt(n, size, seed, 0.022, 0.07)):
        g = 0.0042; u, v = X - a, Y - b; on = (u > g) & (u < w - g) & (v > g) & (v < h - g); c0, c1 = (rgb(c) for c in pal[int(r.integers(len(pal)))]); img[on] = c0; e = np.minimum(np.minimum(u, w - u), np.minimum(v, h - v)); kind = r.integers(0, 9); s = math.radians(r.choice([0, 45, 90, 135])); d = u * math.cos(s) + v * math.sin(s)
        if kind == 0:
            img[on & ((d / 0.034) % 1 < 0.5)] = c1
        elif kind == 1:
            p, q = (u + v) / 0.017, (u - v) / 0.017; k_ = np.clip(v / h, 0, 1) if r.random() < 0.5 else np.clip(u / w, 0, 1); img[on & (np.hypot(p % 1 - 0.5, q % 1 - 0.5) < 0.62 * np.sqrt(k_ * 0.7))] = c1
        elif kind == 2:
            img[on & ((np.floor(u / 0.03) + np.floor(v / 0.03)) % 2 == 0)] = c1
        elif kind == 3:                                                                      # a stretch of water line
            c = h * r.uniform(0.35, 0.65); img[on & (v > c)] = c1; img[on & (np.abs(v - c) < 0.006)] = rgb("#b9ad8c")
        elif kind == 4:                                                                      # a piece of a big ring
            R = np.hypot(u - w * r.choice([0, 1]), v - h * r.choice([0, 1])); q = min(w, h); img[on & (np.abs(R - 0.72 * q) < 0.10 * q)] = rgb("#a89c7e") if r.random() < 0.6 else rgb("#a03a20")
        elif kind == 5:                                                                      # one point of a star
            img[on & (np.abs(u - w / 2) < 0.42 * w * v / h)] = c1 if r.random() < 0.5 else rgb("#8a5a1c")
        else:
            img[on & (d % 0.05 < 0.0022)] = c1 * 0.7
        riv = on & (np.abs(e - 0.0095) < 0.0016) & (((np.where(np.minimum(u, w - u) < np.minimum(v, h - v), v, u)) * 70 % 1) < 0.30); img[riv] = rgb("#0a1012"); lit = on & (e < 0.0068) & ((v < 0.0068 + 0) | (u < 0.0068)); img[lit] = np.clip(img[lit] * 1.7 + 0.03, 0, 1)
    img *= (1 + 0.14 * f)[..., None]; one = np.ones((n, n)); return dict(albedo=np.clip(img, 0, 1), height=one * 0.5, rough=one * 0.85, metal=one * 0, ao=one, alpha=one)


def slab(size=1024, rev="", seed=5, **_):
    """The dock floor and the quays, 24 m a tile: poured slabs in two dark inks; the water that stood here left its edge behind, line in line, like a map of hills."""
    n = size; y, x = (np.mgrid[0:n, 0:n] + 0.5) / n; r_ = np.floor(y * 4).astype(int); k = np.array([3, 2, 3, 2])[r_]; u = x * k + 0.31 * r_; iu = np.floor(u).astype(int) % k; fu, fv = u % 1, (y * 4) % 1; e = np.minimum(np.minimum(fu, 1 - fu) / k, np.minimum(fv, 1 - fv) / 4); tone = nz.rand01(iu, r_, seed=31)
    a = np.where((tone > 0.55)[..., None], rgb("#332c5e"), np.where((tone > 0.2)[..., None], rgb("#2b2652"), rgb("#3b346a"))); m = nz.tile_fbm(n, 3, 3, 0.5, 34, 0.5); q = (m + 0.6) / 1.2 * 9; line = np.abs(q - np.round(q)) / np.maximum(np.hypot(np.gradient(q, axis=0), np.gradient(q, axis=1)), 1e-6); lev = np.round(q).astype(int); pool = q < 2.6
    a = np.where(pool[..., None], rgb("#221e44"), a); w = np.where(lev == 3, 4.2, np.where(lev % 2 == 0, 1.6, 0.9)) * n / 1024; on = (line < w) & (lev < 7); a[on] = np.where((lev == 3)[..., None], rgb("#8f86b8"), rgb("#554c8c"))[on]
    p, s = (x + y) * 52, (x - y) * 52; d = np.hypot(p % 1 - 0.5, s % 1 - 0.5); sh = np.clip((2.6 - q) / 2.0, 0, 1) * pool; a[(d < 0.6 * np.sqrt(sh * 0.7))] = rgb("#181534"); a = np.where((e < 0.0034)[..., None], rgb("#081014"), a); f = nz.tile_fbm(n, 30, 3, 0.5, 6, 0.0); a = a * (1 + 0.12 * f)[..., None]
    one = np.ones((n, n)); return dict(albedo=np.clip(a, 0, 1), height=one * 0.5, rough=one * 0.8, metal=one * 0, ao=one, alpha=one)


def pressed(size=512, seed=45, rev="", **_):
    """Pressed cars, 4.4 m a tile: flat strips of car paint with ink between them, a bright fold here and there, a wheel, a lamp."""
    X, Y = nz.grid(size); w = 0.040 * nz.tile_fbm(size, 4, 2, seed=seed + 1); y = (Y + w) % 1; r = np.random.default_rng(seed); e = np.cumsum(r.uniform(0.6, 1.7, 11)); e = np.concatenate([[0], e / e[-1]]); k = np.clip(np.searchsorted(e, y, side="right") - 1, 0, 10); hgt = e[k + 1] - e[k]; t = (y - e[k]) / hgt; s = X * 2 + nz.rand01(k, seed=seed + 3) * 2; seg = np.floor(s).astype(int) % 2; c = nz.rand01(k, seg, seed=seed + 4)
    pal = np.array([rgb(q) for q in ("#a8301e", "#1d6a70", "#c89022", "#b8ab8c", "#2c5a3e", "#3a3a78", "#a8501e", "#4a5058", "#8a2a4a", "#1d6a70")]); a = pal[np.minimum((c * 10).astype(int), 9)]; zig = 0.5 + 0.26 * np.abs(((X * (5 + k % 4) + 0.3 * k) % 1) * 2 - 1); a = np.where((t < zig * 0.55)[..., None], a * 0.62, a); lit = (t > 0.80) & (t < 0.90); a = np.where(lit[..., None], np.clip(a * 1.5 + 0.06, 0, 1), a)
    ink = (np.minimum(t, 1 - t) * hgt < 0.0085) | (np.minimum(s % 1, 1 - s % 1) < 0.010); a = np.where(ink[..., None], rgb("#0c0a10"), a); hub = np.hypot((s % 1 - 0.3) / 2, (t - 0.42) * hgt); wh = (c > 0.72) & (hub < 0.036); a = np.where(wh[..., None], np.where((hub < 0.014)[..., None], rgb("#b8ab8c"), rgb("#0c0a10")), a)
    return tg.out(a * 0.92, None, 0.75)


def moon(size=512, rev="", **_):
    """The big moon as a print: bone paper, two flat seas, craters of one black arc and one light one, dots toward the dark side."""
    n = size; y, x = 1 - (np.mgrid[0:n, 0:n][0] + 0.5) / n, (np.mgrid[0:n, 0:n][1] + 0.5) / n; X, Y = x * 2 - 1, y * 2 - 1; R = np.hypot(X, Y); a = np.ones((n, n, 3)) * rgb("#f3ecd0"); f = nz.tile_fbm(n, 2, 3, 0.45, 21, 0.6); a[f > 0.10] = rgb("#c3cfae"); a[f > 0.26] = rgb("#93ad94"); a[np.abs(f - 0.10) < 0.010] = rgb("#1a2a28"); q = np.random.default_rng(4)
    for c, s in (((-0.36, 0.42), 0.17), ((0.30, -0.52), 0.13), ((0.52, 0.30), 0.085), ((-0.62, -0.16), 0.075), ((-0.10, -0.24), 0.10), ((0.12, 0.70), 0.06), ((-0.40, -0.62), 0.09), ((0.74, -0.14), 0.05), ((0.10, 0.18), 0.05)):
        c = np.array(c); d = np.hypot(X - c[0], Y - c[1]); t = (X - c[0]) * -0.7 + (Y - c[1]) * 0.7
        a[d < s] = rgb("#dcd9b8"); a[(d < s) & (np.hypot(X - c[0] - 0.25 * s, Y - c[1] + 0.25 * s) > 0.86 * s)] = rgb("#7d977f"); a[(np.abs(d - s) < 0.010) & (t > -0.2 * s)] = rgb("#10191c")
    p, u = (X + Y) * 26, (X - Y) * 26; k = np.clip((X * 0.55 - Y * 0.75 - 0.15) * 1.1, 0, 1); a[np.hypot(p % 1 - 0.5, u % 1 - 0.5) < 0.62 * np.sqrt(k * 0.55)] *= 0.55; a[R > 0.966] = rgb("#0a1012"); return tg.out(a, None, 0.9)


# ================================================================================================= the fish on the ship's side: x bow (-150) to stern (165), y -9 to 18
def curl(P, k=4):
    P = arr(P); Q = np.concatenate([[2 * P[0] - P[1]], P, [2 * P[-1] - P[-2]]]); t = np.arange(k)[:, None] / k
    return np.concatenate([0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3) for a, b, c, d in zip(Q, Q[1:], Q[2:], Q[3:])] + [P[-1:]])


def fish(hole):
    """One fish, nose at the bow. Its skin is open: spine, ribs, skull. hole: x of the tear in this side, where the ribs are short."""
    back = curl([(-149, 3.4), (-143, 9.5), (-130, 15.2), (-112, 19.5), (-60, 22.5), (0, 22), (50, 18.6), (88, 13.6), (112, 10.8)], 2); tail = [(128, 13.2), (146, 24), (161, 25), (150, 8.6), (158, -11), (143, -11), (127, 3.0)]; belly = curl([(112, 5.6), (84, 0.6), (40, -4.0), (-10, -6.4), (-60, -6.6), (-104, -4.2), (-128, -1.4), (-139, 0.6)], 2)
    body = np.concatenate([back, tail, belly, [(-133, 3.0)]]); S = [(box(-152, 168, -10, 30), "#141a2c"), (box(-152, 168, -10, -1.0), "#7a1c16")]
    for x, w in ((-96, 15), (-20, 22), (62, 13)):                                             # fins hang out below
        S += [(arr([(x, -1.0), (x + w * 0.9, -3.5), (x + w * 1.55, -11), (x + w * 0.7, -8.2)]), INK), (arr([(x + 1.6, -1.6), (x + w * 0.84, -3.9), (x + w * 1.28, -9.2), (x + w * 0.72, -7.3)]), ORANGE)]
    S += [(grow(body, 1.1), INK), (body, TEAL)]
    back2 = np.concatenate([curl([(-150, 8), (-130, 12.8), (-108, 16.0), (-60, 18.8), (0, 18.2), (52, 15.0), (90, 11.6), (118, 10.2)], 2), [(150, 30), (-150, 30)]]); S += [(back2, "#0c4f52")]
    S += [(arr([(127, 10.6), (147, 21.5), (156, 22.4), (133, 9.8)]), ORANGE), (arr([(127, 6.2), (145, -8.8), (153, -8.8), (133, 6.6)]), ORANGE)]
    sp = lambda x: 8.0 + 2.2 * math.sin((x + 110) / 215 * 3.0 + 0.2)  # noqa: E731                      # the spine
    X = np.arange(-104, 118, 12.3); f = lambda x: math.sin(math.pi * (0.16 + 0.76 * (x + 104) / 210))  # noqa: E731
    for i, x in enumerate(X[:-2]):
        L = 1.0 + 12.5 * f(x); l2 = 0.6 + 7.5 * f(x)
        if abs(x + 3 - hole) < 12:
            L = 2.5
        y = sp(x); P = [(x + 0.4, y - 0.8), (x + 4.4, y - 0.8 - 0.55 * L), (x + 11.0, y - 0.8 - L)]; Q = [(x + 0.4, y + 0.8), (x + 3.6, y + 0.8 + 0.5 * l2), (x + 9.0, y + 0.8 + l2)]
        for R in (P, Q):
            R = arr(R); g = lambda a, b, c: arr([R[0] + (-a, 0), R[1] + (-b, 0), R[2] + (-c, 0), R[2] + (c, 0), R[1] + (b, 0), R[0] + (a, 0)]); S += [(g(2.7, 2.35, 1.1), INK), (g(1.8, 1.5, 0.35), BONE)]
    for x0, x1 in zip(X[:-1], X[1:]):
        k = 1.0 - 0.35 * (x0 + 104) / 215; a, b = sp(x0), sp(x1); v = arr([(x0 + 0.5, a - 2.6 * k), (x0 + 4.0, a - 1.2 * k), (x1 - 3.4, b - 1.2 * k), (x1 - 0.4, b - 2.6 * k), (x1 - 0.4, b + 2.6 * k), (x1 - 3.4, b + 1.2 * k), (x0 + 4.0, a + 1.2 * k), (x0 + 0.5, a + 2.6 * k)]); S += [(grow(v, 0.62), INK), (v, BONE)]
    skull = arr([(-107, 13.6), (-105, 8.6), (-108, 3.8), (-117, 1.4), (-126, 2.6), (-134, 5.2), (-146.4, 4.6), (-143.4, 8.0), (-134, 12.6), (-122, 15.9), (-112, 16.2)]); jaw = arr([(-113, 0.4), (-122, 0.2), (-131, 2.0), (-140, 1.6), (-133, -0.8), (-121, -2.6), (-111, -2.2)]); S += [(grow(skull, 0.9), INK), (grow(jaw, 0.9), INK), (skull, BONE), (jaw, BONE)]
    for i in range(6):                                                                       # teeth in the gap
        x = -143 + 3.3 * i; S += [(arr([(x, 4.9 + 0.1 * i), (x + 2.2, 4.8 + 0.1 * i), (x + 1.3, 2.9)]), BONE)]
    S += [(oval(-124.5, 9.6, 5.0, 4.6, 14), INK), (oval(-124.5, 9.6, 3.9, 3.5, 14), GOLD), (oval(-125.4, 9.6, 1.7, 2.6, 10), INK), (oval(-126.3, 10.8, 0.7, 0.7, 6), BONE), (oval(-139.4, 7.4, 0.8, 0.5, 6), INK)]
    S += [(arr([(-114, 13.0), (-109.6, 9.0), (-112.4, 4.6), (-111, 8.8)]), INK), (arr([(-117.6, 13.6), (-113.8, 9.2), (-116.2, 4.4), (-115, 9.0)]), INK)]
    return S


def board(shapes, x0, x1, y0, y1, k=8):
    from PIL import ImageDraw
    im = Image.new("RGB", (int((x1 - x0) * k), int((y1 - y0) * k)), "#888888"); d = ImageDraw.Draw(im)
    for p, c in shapes:
        d.polygon([((a - x0) * k, (y1 - b) * k) for a, b in p], fill=c)
    return im


if __name__ == "__main__":
    f = sys.argv[1]; os.makedirs(f, exist_ok=True); only = sys.argv[2:]
    for n, g in (("sea", sea), ("plates", plates), ("slab", slab), ("pressed", pressed), ("moon", moon)):
        if not only or n in only:
            d = g(); Image.fromarray(np.uint8(np.clip(d["albedo"], 0, 1) * 255)).save(os.path.join(f, n + ".png")); print(n, d["albedo"].shape, np.round(d["albedo"].mean((0, 1)), 3))
    if not only or "fish" in only:
        board(fish(-96), -155, 170, -10, 18, 6).save(os.path.join(f, "fish.png"))
    if not only or "sky" in only:
        sky(os.path.join(f, "sky.jpg"))
