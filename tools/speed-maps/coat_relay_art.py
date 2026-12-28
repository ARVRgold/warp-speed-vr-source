#!/usr/bin/env python3
"""RELAY, second coat: the pictures. STRUCK: straw bleached to sulfur by ten thousand strikes, lightning ferns (Lichtenberg figures) burned into it,
and at the starts the animals the lightning caught: a stag with aerials for antlers, a hare, a crow, a hand. All drawn here, no letters.

  python3 coat_relay_art.py <folder>   writes the sheets as pictures to look at"""
import math
import os
import sys

import numpy as np
from PIL import Image

import coatkit_b as ck
from coat_hull_art import Mask, blur, curve, noise
from coatkit_b import nz, rgb, smooth

COLS, ROWS, SHEET = 4, 2, (2048, 1024)
CELLS = dict(fern=(0, 0, 2, 2), stag=(2, 0, 1, 1), hare=(3, 0, 1, 1), crow=(2, 1, 1, 1), hand=(3, 1, 1, 1))              # column, row, columns, rows of 512 px
CHAR, HOT, VIOLET, STRAW = "#17101f", "#fff3c8", "#8a63e8", "#e4c341"


def bolt(m, p, a, L, w, r, depth=0, bend=0.30, bound=None):
    """One arm of a lightning fern: a jittery walk that throws side arms, each thinner than the last."""
    n = max(3, int(L / 0.016)); p = np.array(p, float); P = [p.copy()]; a0 = a
    for i in range(n):
        a = a0 + 0.55 * (a - a0) + r.normal(0, bend); p = p + 0.016 * np.array([math.cos(a), math.sin(a)]); P.append(p.copy())
        if bound is not None and not bound(p):
            break
        if depth < 4 and r.random() < (0.40, 0.34, 0.26, 0.16)[depth] and L > 0.03:
            bolt(m, p, a + r.choice([-1, 1]) * r.uniform(0.45, 0.95), L * (1 - i / n) * r.uniform(0.35, 0.75), w * (1 - 0.8 * i / n) * 0.60, r, depth + 1, bend, bound)
    if len(P) > 2:
        m.taper(np.array(P), w, max(w * 0.18, 0.0012))


def fern(n=1024):
    """The burn round a mast: arms run out from the middle and fork until they are hair. A white-hot core is left in the thick ones."""
    m, q = Mask(n, n), Mask(n, n); r = np.random.default_rng(12); k = 11
    for i in range(k):
        a = 2 * math.pi * (i + r.uniform(-0.25, 0.25)) / k; L = r.uniform(0.33, 0.46); s = r.integers(1 << 30); bolt(m, (0.5 + 0.02 * math.cos(a), 0.5 + 0.02 * math.sin(a)), a, L, 0.034, np.random.default_rng(s)); bolt(q, (0.5 + 0.02 * math.cos(a), 0.5 + 0.02 * math.sin(a)), a, L, 0.0075, np.random.default_rng(s))
    S, Q = m.array(), q.array(); y, x = (np.mgrid[0:n, 0:n] + 0.5) / n; d = np.hypot(x - 0.5, y - 0.5); g = np.random.default_rng(3).random((n, n)); w = noise(n, n, 4, 5)
    soot = np.clip(blur(S, 7) * 1.35 + 1.1 * smooth(0.24, 0.06, d + 0.05 * w), 0, 1); al = np.maximum(S > 0.45, soot > 0.30 + 0.62 * (0.5 * g + 0.5 * blur(g, 1.2))) * (d < 0.495)
    col = np.ones((n, n, 3)) * rgb(CHAR); col = col * (1 + 0.5 * w + 0.5 * (g - 0.5))[..., None]; hot = (Q > 0.62) * smooth(0.36, 0.08, d); vio = smooth(0.16, 0.60, blur(Q, 2)) * smooth(0.36, 0.08, d) * 0.8; col = col * (1 - 0.75 * vio[..., None]) + rgb(VIOLET) * 0.75 * vio[..., None]; col = col * (1 - hot[..., None]) + rgb(HOT) * hot[..., None]
    return np.clip(col, 0, 1), al.astype(float)


def struck(m, veins, seed, eye=()):
    """A charred shape on the straw, lightning still running in it, singed round the edge."""
    S = m.array(); h, w = S.shape; g = np.random.default_rng(seed).random((h, w)); n = noise(w, h, 6, seed + 1); y, x = (np.mgrid[0:h, 0:w] + 0.5) / h; edge = np.minimum(np.minimum(x, 1 - x), np.minimum(y, 1 - y))
    halo = blur(S, 11) * 0.95 * smooth(0.0, 0.06, edge); al = np.maximum(S > 0.45, halo > 0.20 + 0.72 * (0.55 * g + 0.45 * blur(g, 1.0))); V = veins.array() * (blur(S, 2.2) > 0.80); near = blur(V, 3.5)
    col = np.ones((h, w, 3)) * rgb(CHAR) * (1 + 0.6 * n + 0.4 * (g - 0.5))[..., None]; rim = (S > 0.45) & (blur(S, 4) < 0.70); col[rim] = rgb("#4a2f7c") * 0.9; glow = np.clip(near * 1.9, 0, 1)[..., None] * (S > 0.45)[..., None]; col = col * (1 - 0.8 * glow) + rgb(VIOLET) * 0.8 * glow; col = np.where(V[..., None] > 0.42, rgb(HOT), col)
    for (ex, ey, er) in eye:
        d = np.hypot(x - ex, y - ey); col[d < er] = rgb(HOT); col[d < er * 0.45] = rgb(CHAR)
    return np.clip(col, 0, 1), al.astype(float)


def inside(m):
    S = m.array(); h = S.shape[0]; return lambda p: 0 <= p[0] < 1 and 0 <= p[1] < 1 and S[int(p[1] * h), int(p[0] * h)] > 0.5


def run(m, q, starts, seed, w=0.010):
    """Lightning inside a shape."""
    r = np.random.default_rng(seed); ok = inside(m)
    for (x, y, a, L) in starts:
        bolt(q, (x, y), math.radians(a), L, w, np.random.default_rng(r.integers(1 << 30)), 1, 0.32, ok)


def stag(w=512, h=512):
    m, q = Mask(w, h), Mask(w, h)
    m.poly(m.round([(0.20, 0.55), (0.30, 0.47), (0.50, 0.49), (0.61, 0.42), (0.665, 0.29), (0.72, 0.27), (0.76, 0.33), (0.725, 0.46), (0.70, 0.60), (0.58, 0.68), (0.40, 0.67), (0.25, 0.69)], 8)); m.poly(m.round([(0.66, 0.30), (0.71, 0.235), (0.80, 0.27), (0.885, 0.325), (0.875, 0.365), (0.79, 0.365), (0.72, 0.385)], 7))
    for pts, a, b in (((( 0.66, 0.60), (0.70, 0.73), (0.80, 0.78), (0.775, 0.90)), 0.060, 0.018), (((0.60, 0.62), (0.60, 0.78), (0.56, 0.93)), 0.060, 0.018), (((0.27, 0.62), (0.22, 0.76), (0.28, 0.84), (0.235, 0.955)), 0.085, 0.018), (((0.34, 0.62), (0.38, 0.77), (0.345, 0.86), (0.385, 0.95)), 0.075, 0.018)):
        m.taper(curve(pts, 8), a, b)
    m.taper(curve([(0.205, 0.56), (0.16, 0.55), (0.135, 0.60)], 6), 0.035, 0.012); m.poly([(0.655, 0.275), (0.575, 0.235), (0.60, 0.29), (0.67, 0.315)])
    r = np.random.default_rng(8)                                                                    # antlers: two aerials that branch like the thing that hit them
    for (x, y, a, L) in ((0.70, 0.245, -112, 0.25), (0.735, 0.245, -66, 0.24)):
        bolt(m, (x, y), math.radians(a), L, 0.026, np.random.default_rng(int(r.integers(1 << 30))), 0, 0.20)
        for t in (0.35, 0.65, 0.92):
            c = np.array([x + L * t * math.cos(math.radians(a)), y + L * t * math.sin(math.radians(a))]); u = np.array([-math.sin(math.radians(a)), math.cos(math.radians(a))]) * (0.085 - 0.045 * t); m.line([c - u, c + u], 0.011)
    run(m, q, [(0.72, 0.30, 110, 0.5), (0.62, 0.45, 160, 0.42), (0.58, 0.55, 175, 0.36), (0.64, 0.60, 75, 0.3), (0.30, 0.60, 100, 0.3), (0.35, 0.62, 80, 0.3)], 4); return struck(m, q, 71, [(0.785, 0.300, 0.014)])


def hare(w=512, h=512):
    """Flat out, all four feet off the ground."""
    m, q = Mask(w, h), Mask(w, h)
    m.poly(m.round([(0.16, 0.52), (0.22, 0.40), (0.36, 0.37), (0.52, 0.42), (0.66, 0.43), (0.73, 0.49), (0.70, 0.57), (0.54, 0.60), (0.40, 0.62), (0.24, 0.63)], 8)); m.poly(m.round([(0.68, 0.45), (0.74, 0.385), (0.83, 0.395), (0.895, 0.455), (0.875, 0.50), (0.78, 0.515), (0.71, 0.53)], 8))
    for a, b in (((0.755, 0.405), (0.50, 0.215)), ((0.785, 0.395), (0.585, 0.155))):
        a, b = np.array(a), np.array(b); u = (b - a) / np.linalg.norm(b - a); n = np.array([-u[1], u[0]]); m.poly(m.round([a - n * 0.012, a + u * 0.16 - n * 0.040, b, a + u * 0.18 + n * 0.024, a + n * 0.016], 6))
    for pts, a, b in ((((0.66, 0.54), (0.78, 0.63), (0.93, 0.645)), 0.055, 0.020), (((0.60, 0.57), (0.70, 0.70), (0.84, 0.745)), 0.055, 0.020), (((0.25, 0.55), (0.17, 0.70), (0.045, 0.715)), 0.100, 0.024), (((0.33, 0.58), (0.27, 0.75), (0.13, 0.815)), 0.095, 0.024)):
        m.taper(curve(pts, 8), a, b)
    m.disc(0.150, 0.475, 0.042)
    run(m, q, [(0.80, 0.44, 175, 0.55), (0.60, 0.50, 170, 0.45), (0.40, 0.45, 160, 0.3), (0.28, 0.56, 120, 0.3), (0.32, 0.60, 115, 0.3), (0.66, 0.55, 40, 0.28), (0.76, 0.40, -140, 0.26)], 6); return struck(m, q, 73, [(0.815, 0.440, 0.015)])


def tall(pic, v0, v1):
    """Pulls the used rows over the whole cell: the ground shortens it again."""
    a, m = pic; n = len(m); y0, y1 = int(v0 * n), int(v1 * n); f = lambda q, k: np.asarray(Image.fromarray(np.float32(q[y0:y1])).resize((n, n), k), float)  # noqa: E731
    return np.dstack([f(a[..., i], Image.BICUBIC) for i in range(3)]), f(np.asarray(m, float), Image.BILINEAR)


def crow(w=512, h=512):
    """Wings up, every feather a spike."""
    m, q = Mask(w, h), Mask(w, h)
    m.poly(m.round([(0.44, 0.40), (0.50, 0.34), (0.56, 0.40), (0.585, 0.56), (0.54, 0.72), (0.50, 0.78), (0.46, 0.72), (0.415, 0.56)], 8)); m.poly(m.round([(0.445, 0.38), (0.455, 0.235), (0.515, 0.165), (0.585, 0.205), (0.565, 0.38)], 7)); m.poly([(0.555, 0.175), (0.735, 0.165), (0.575, 0.230)]); m.poly([(0.570, 0.225), (0.700, 0.225), (0.565, 0.262)])
    for sg in (-1, 1):
        X = lambda p, s=sg: [(0.5 + s * a, b) for a, b in p]  # noqa: E731
        m.poly(m.round(X([(0.03, 0.42), (0.14, 0.30), (0.27, 0.19), (0.38, 0.15), (0.36, 0.26), (0.24, 0.42), (0.07, 0.58)]), 8))
        for k in range(8):
            t = k / 7; a = np.array([0.36 - 0.27 * t, 0.17 + 0.32 * t]); e = np.array([0.475 - 0.27 * t, 0.17 + 0.56 * t + 0.05 * math.sin(3 * t)]); m.poly(X([a + [-0.045, -0.02], a + [0.02, -0.035], e, a + [-0.03, 0.05]]))
    for k in range(7):
        b = math.radians(90 + 17 * (k - 3)); l = 0.17 if k % 2 else 0.135; m.poly([(0.5 - 0.035, 0.70), (0.5 + 0.035, 0.70), (0.5 + l * math.cos(b) + 0.002, 0.70 + l * math.sin(b)), (0.5 + l * math.cos(b) - 0.002, 0.70 + l * math.sin(b))])
    run(m, q, [(0.50, 0.45, 215, 0.45), (0.50, 0.45, -35, 0.45), (0.50, 0.40, 90, 0.5), (0.52, 0.27, 95, 0.3), (0.28, 0.32, 130, 0.25), (0.72, 0.32, 50, 0.25)], 9); return tall(struck(m, q, 77, [(0.530, 0.212, 0.016)]), 0.11, 0.89)


def hand(w=512, h=512):
    """The one that caught it. It opened again afterward, and there was a crow's eye in it."""
    m, q = Mask(w, h), Mask(w, h)
    m.poly(m.round([(0.33, 0.56), (0.36, 0.46), (0.50, 0.43), (0.64, 0.46), (0.68, 0.58), (0.63, 0.74), (0.59, 0.80), (0.42, 0.80), (0.37, 0.72)], 8)); m.poly([(0.43, 0.76), (0.58, 0.76), (0.625, 0.83), (0.575, 0.885), (0.545, 0.845), (0.505, 0.905), (0.47, 0.85), (0.43, 0.880), (0.395, 0.825)])
    for pts, a in ((((0.385, 0.52), (0.33, 0.33), (0.315, 0.19)), 0.068), (((0.465, 0.48), (0.45, 0.25), (0.455, 0.10)), 0.074), (((0.55, 0.48), (0.575, 0.26), (0.595, 0.125)), 0.072), (((0.625, 0.53), (0.69, 0.36), (0.735, 0.235)), 0.060), (((0.375, 0.66), (0.26, 0.57), (0.165, 0.455)), 0.074)):
        m.taper(curve(pts, 8), a, a * 0.72); m.disc(*pts[-1], a * 0.36)
    run(m, q, [(0.505, 0.60, 262, 0.52), (0.49, 0.60, 245, 0.45), (0.52, 0.60, 285, 0.48), (0.54, 0.62, 300, 0.45), (0.47, 0.64, 212, 0.45), (0.505, 0.68, 92, 0.3)], 15, 0.012); return tall(struck(m, q, 79, [(0.505, 0.635, 0.040)]), 0.05, 0.92)


def sheet(size=0, seed=0, rev="", **_):
    W, H = SHEET; out, al = np.zeros((H, W, 3)), np.zeros((H, W)); pics = dict(fern=fern, stag=stag, hare=hare, crow=crow, hand=hand)
    for k, (c, r, cw, ch) in CELLS.items():
        a, m = pics[k](); y, x = r * 512, c * 512; out[y:y + ch * 512, x:x + cw * 512] = a; al[y:y + ch * 512, x:x + cw * 512] = m
    out[al < 0.5] = rgb(CHAR) * 0.9 + 0.1 * rgb("#6a5320"); one = np.ones((H, W)); return dict(albedo=np.clip(out, 0, 1), height=one * 0.5, rough=one * 0.9, metal=one * 0, ao=one, alpha=al)


def uv(name, u, v, inset=0.002):
    c, r, cw, ch = CELLS[name]; u = inset + np.asarray(u, float) * (1 - 2 * inset); v = inset + np.asarray(v, float) * (1 - 2 * inset); return np.stack([(c + u * cw) / COLS, 1 - (r + (1 - v) * ch) / ROWS], -1)


# ================================================================================================= the moor
def straw(size=1024, seed=5, rev="", **_):
    """Moor, 11 m a tile: long straw combed flat by the storm, whorls where the wind turned, burnt roots showing through, a violet bell here and there."""
    n = 1024; y, x = (np.mgrid[0:n, 0:n] + 0.5) / n; wx, wy = 0.050 * nz.tile_fbm(n, 2, 3, 0.5, 11, 0.0), 0.075 * nz.tile_fbm(n, 2, 3, 0.5, 12, 0.0); X, Y = x + wx, y + wy; ix, iy = lambda q: np.floor(q * n).astype(int) % n, None
    strand = lambda fu, fv, s: _aniso(n, X, Y, fu, fv, s)  # noqa: E731
    a = strand(13, 140, 21); b = strand(19, 230, 22); c = strand(7, 50, 23); lump = nz.tile_fbm(n, 4, 4, 0.55, 24, 0.5); cut = lambda q, at: smooth(at - 0.022, at + 0.022, q)  # noqa: E731
    h = 0.55 * a + 0.30 * b + 0.30 * c; col = np.ones((n, n, 3)) * rgb("#b0963e"); mix = lambda col, c, k: col * (1 - k[..., None]) + rgb(c) * k[..., None]  # noqa: E731
    col = mix(col, "#cdb655", cut(h, 0.07)); col = mix(col, "#e6d58c", cut(0.7 * a + 0.35 * b, 0.40)); col = mix(col, "#866a2c", cut(-h, 0.10)); col = mix(col, "#4d3a35", cut(-(0.62 * a + 0.42 * b + 0.30 * lump), 0.50)); col *= (1 + 0.20 * lump + 0.05 * b)[..., None]
    r = np.random.default_rng(31)
    for k in range(60):                                                                             # bells
        cx, cy = r.random(2)
        if lump[int(cy * n), int(cx * n)] > 0.05:
            continue
        for j in range(5):
            px, py = cx + r.normal(0, 0.007), cy + r.normal(0, 0.007); dx, dy = (x - px + 0.5) % 1 - 0.5, (y - py + 0.5) % 1 - 0.5; col[np.hypot(dx, dy * 1.4) < r.uniform(0.0018, 0.0034)] = rgb("#9a5fe0") * r.uniform(0.75, 1.15)
    one = np.ones((n, n)); return dict(albedo=np.clip(col, 0, 1), height=np.clip(0.5 + 0.5 * h, 0, 1), rough=one * 0.92, metal=one * 0, ao=one, alpha=one)


def _aniso(n, X, Y, fu, fv, seed):
    """Noise pulled out along one direction; whole numbers of waves, so it tiles."""
    r = np.random.default_rng(seed); G = r.uniform(-1, 1, (fv, fu)); u, v = (X % 1) * fu, (Y % 1) * fv; i, j = np.floor(u).astype(int), np.floor(v).astype(int); s, t = u - i, v - j; s, t = s * s * (3 - 2 * s), t * t * (3 - 2 * t); g = lambda a, b: G[b % fv, a % fu]  # noqa: E731
    return (g(i, j) * (1 - s) + g(i + 1, j) * s) * (1 - t) + (g(i, j + 1) * (1 - s) + g(i + 1, j + 1) * s) * t


def boards(size=512, seed=9, rev="", **_):
    """Painted deck boards, 4 m a tile, eight wide: near white, so that the paint takes its color from the mesh; grain, nail heads, paint walked off the edges."""
    n = 512; y, x = (np.mgrid[0:n, 0:n] + 0.5) / n; i = np.floor(x * 8).astype(int); fx = x * 8 - i; end = (y * 2 + 0.37 * i) % 1; j = np.floor(y * 2 + 0.37 * i).astype(int) % 2; tone = nz.rand01(i, j, seed=9); g = _aniso(n, y, x, 5, 170, 41); w = nz.tile_fbm(n, 9, 5, 0.6, 42, 0.3)
    v = 0.80 + 0.16 * (tone - 0.5) + 0.07 * g; e = np.minimum(np.minimum(fx, 1 - fx) / 8, np.minimum(end, 1 - end) / 2); v = np.where(w + 0.9 * smooth(0.022, 0.0, e) > 0.62, v * 0.62, v); v = np.where(e < 0.0042, 0.13, v); nail = np.hypot(np.minimum(np.abs(fx - 0.22), np.abs(fx - 0.78)) / 8, np.minimum(np.abs(end - 0.05), np.abs(end - 0.95)) / 2); v = np.where(nail < 0.0040, 0.24, v)
    one = np.ones((n, n)); return dict(albedo=np.clip(np.dstack([v, v * 0.985, v * 0.955]), 0, 1), height=one * 0.5, rough=one * 0.85, metal=one * 0, ao=one, alpha=one)


if __name__ == "__main__":
    to = sys.argv[1]; os.makedirs(to, exist_ok=True); g = straw()["albedo"]; s = sheet(); a = s["alpha"][..., None]; back = np.concatenate([g, g], 1); Image.fromarray(np.uint8((s["albedo"] * a + back * (1 - a)) * 255)).save(os.path.join(to, "relay_sheet.png")); Image.fromarray(np.uint8(g * 255)).save(os.path.join(to, "relay_straw.png"))
