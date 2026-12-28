"""SHAFT's second coat: the king is still waiting for his crown to come down.

A sky of hammered gold leaf, walls of banded malachite, black marble mended with gold, a labyrinth cut into the floor.
A skeleton king the size of a cathedral stands in the cloud behind the Well with his hands on its rim; his halo is a record.
One rule holds everywhere: what is gold cannot be held (the slippery stone of the old map, the king and the coins).
Only adds to the old map (build_shaft.py calls it)."""
import math
import os

import numpy as np
from PIL import Image

import coatkit_b as ck
import mapforge as mf
from mapforge import noise as nz

SUN_AZ, SUN_EL = 312.0, 33.0
INK, BONE, GOLD, LEAF, EMERALD, DEEP, JADE, OX, FOG = "#11100f", "#f6e8c6", "#ffc23a", "#ffdf85", "#19c98a", "#0a2a22", "#9ff0c4", "#8f1a2c", "#e3a03c"
KX, KY, KZ = -10.0, 30.0, -98.0                                                                    # the king's skull
WX, WZ = -10.0, -52.0                                                                              # the Well
smooth = ck.smooth


# ================================================================================================= sky
def paint_sky(path):
    """Leaf by leaf over black lacquer, rays cut round the sun, scale clouds in malachite with gold edges."""
    k = ck.Sky(); el, az = k.el, k.az; warp = k.fbm(4, 1.8, 1.4, 4); fine = k.fbm(5, 7.0, 2.0, 3); a = k.angle(SUN_AZ, SUN_EL)
    pal = np.array([ck.rgb(c) for c in ("#fff6cf", "#ffe48c", "#ffcb4c", "#f4ae2e", "#dc8c22", "#b96b1d", "#8f4c1b", "#5f3117")]); row = np.floor((el + 90) / 6.4).astype(int); mid = np.radians(row * 6.4 - 90 + 3.2); n = np.maximum(3, np.round(360 / 6.4 * np.cos(mid))).astype(int); r = np.random.default_rng(3)
    shift = r.random(64)[row]; u = (az / 360 * n + shift + 0.05 * warp); col = np.floor(u).astype(int) % n; tone = r.random((64, 80)); h = tone[row, col]; h2 = r.random((64, 80))[row, col]; fu, fv = u - np.floor(u), (el + 90) / 6.4 - row
    f = 1.0 + a / 34.0 + 0.030 * np.maximum(el - 30, 0) - 1.1 * smooth(16, 0, el) + 1.05 * (h - 0.5) + 0.40 * warp; f = np.clip(f, 0, 6.999); i = np.floor(f).astype(int); k.c = pal[i]; k.paint(pal[i + 1], k.halftone(smooth(0.45, 1.0, f - i) * 0.9, 1.1))
    seam = np.minimum(np.minimum(fu, 1 - fu) * 360 / n * np.cos(np.radians(el)), np.minimum(fv, 1 - fv) * 6.4); k.paint(pal[np.minimum(i + 2, 7)], np.clip((0.17 - seam) / 0.10, 0, 1) * (h2 > 0.35) * 0.38)
    flake = smooth(0.42, 0.46, 0.55 * fine + 0.75 * k.fbm(9, 3.4, 1.2, 5) + 0.22 * smooth(1.1, 0.0, seam) + 0.16 * smooth(35, 80, el) - 0.32 * smooth(60, 12, a) - 0.4 * smooth(14, 4, el)); k.paint("#fff0b4", smooth(0.02, 0.35, flake) * 0.8); k.paint("#0c211c", smooth(0.45, 0.75, flake))
    d0 = k.dir(SUN_AZ, SUN_EL); right = ck.unit(np.cross([0, 1.0, 0], d0)); up = np.cross(d0, right); th = np.arctan2(k.x * up[0] + k.y * up[1] + k.z * up[2], k.x * right[0] + k.y * right[1] + k.z * right[2]); N = 72; uu = (th / (2 * np.pi) + 0.5) * N; c_ = np.floor(uu).astype(int) % N; L = np.where(c_ % 2, 34, 22) + 12 * r.random(N)[c_]; t = np.clip((a - 11.5) / L, 0, 1)
    k.paint(INK, np.clip(((0.30 * (1 - t)) - np.abs(uu - np.floor(uu) - 0.5)) * 360 / N * np.sin(np.radians(np.clip(a, 1, 170))) / 0.12 + 0.5, 0, 1) * (a > 11.5) * (a < 11.5 + L))
    for R, c in ((10.4, INK), (9.9, "#fff9e0"), (8.3, INK), (8.0, "#ffd35a"), (6.4, "#fff9e0")):
        k.paint(c, np.clip((R - a) / 0.1 + 0.5, 0, 1))
    k.paint("#f0a92c", k.halftone(smooth(1.0, 6.4, a) * 0.55, 0.6) * (a < 6.2)); rr = np.random.default_rng(12)
    for ca, base, w, h_ in ((20, 7, 54, 15), (62, 13, 34, 11), (96, 6, 46, 18), (139, 9, 40, 12), (182, 5, 60, 10), (232, 8, 50, 17), (274, 14, 30, 9), (302, 5, 34, 9), (345, 9, 38, 14), (120, 40, 34, 9), (215, 46, 40, 10), (40, 52, 36, 8)):
        scales(k, ca, base, w, h_, rr)
    k.paint(FOG, smooth(4.0, -0.5, el)); k.paint("#7a5220", smooth(-25, -70, el)); k.save(path)


def scales(k, az0, base, w, h, r):
    """A cloud drawn as fish scales: every scale is a stack of rings, front row last."""
    W, H = k.W, k.H; ox, oy = W / 360.0, H / 180.0; blobs = []
    for v in np.linspace(1, 0, max(3, int(h / 2.6))):
        span = w / 2 * (1 - 0.75 * v ** 1.4) * r.uniform(0.85, 1.1); off = r.uniform(-1, 1) * w * 0.05
        for u in np.arange(-span, span + 0.1, 5.6 * (1 - 0.35 * v)):
            blobs.append((az0 + u + off + r.uniform(-0.8, 0.8), base + v * h + 1.1 * math.cos(u / span * 1.5) + r.uniform(-0.5, 0.5), (4.6 - 1.7 * v) * r.uniform(0.75, 1.2)))
    def disc(a, e, R, c):
        q = 1 / max(math.cos(math.radians(e)), 0.3); i0, i1 = max(0, int((90 - e - R - 1) * oy)), min(H, int((90 - e + R + 1) * oy) + 1); j = np.arange(int((a - (R + 1) * q) * ox), int((a + (R + 1) * q) * ox) + 1); E = 90 - (np.arange(i0, i1) + 0.5) / oy; A = (j + 0.5) / ox; dx, dy = np.meshgrid((A - a) / q, E - e)
        m = np.clip((R - np.hypot(dx, dy)) / 0.13 + 0.5, 0, 1) * np.clip((dy + 0.55 * R + 0.25 * R * (dx / R) ** 2) / 0.13 + 0.5, 0, 1); jj = j % W; sl = k.c[i0:i1][:, jj]; k.c[i0:i1, jj] = sl * (1 - m[..., None]) + ck.rgb(c) * m[..., None]
    for a, e, R in blobs:
        disc(a, e, R + 0.38, "#0a1a16")
    for a, e, R in blobs:
        for s, c in ((1.0, "#fff0b4"), (0.93, "#0b2b23"), (0.70, "#1c7a5a"), (0.63, "#0b2b23"), (0.42, "#f1b338"), (0.34, "#0b2b23")):
            disc(a, e + (1 - s) * R * -0.42, R * s, c)


# ================================================================================================= stone (all tileable)
def _worley(n, cells, seed, jit=0.9):
    r = np.random.default_rng(seed); P = r.random((cells, cells, 2)) * jit; y, x = (np.mgrid[0:n, 0:n] + 0.5) / n * cells; X, Y = np.floor(x).astype(int), np.floor(y).astype(int); f1, f2 = np.full((n, n), 9.0), np.full((n, n), 9.0); idx = np.zeros((n, n), int)
    return P, x, y, X, Y, f1, f2, idx


def _cracks(n, cells, seed, wob=0.10):
    """Distance to the nearest crack of a broken plate, in tiles."""
    P, x, y, X, Y, f1, f2, idx = _worley(n, cells, seed); w = nz.tile_fbm(n, 5, 4, 0.55, seed + 1, 0.0); v = nz.tile_fbm(n, 5, 4, 0.55, seed + 2, 0.0); x, y = x + wob * cells * w, y + wob * cells * v; X, Y = np.floor(x).astype(int), np.floor(y).astype(int)
    for i in (-2, -1, 0, 1, 2):
        for j in (-2, -1, 0, 1, 2):
            q = P[(Y + j) % cells, (X + i) % cells]; d = np.hypot(X + i + q[..., 0] - x, Y + j + q[..., 1] - y); c = ((Y + j) % cells) * cells + (X + i) % cells; near = d < f1; f2 = np.where(near, f1, np.minimum(f2, d)); idx = np.where(near, c, idx); f1 = np.where(near, d, f1)
    return (f2 - f1) / cells, idx


def _malachite(size=1024, seed=0, rev="", **_):
    """Veneer: ten courses of four blocks, each cut from another place of the same banded stone."""
    n = 1024; y, x = (np.mgrid[0:n, 0:n] + 0.5) / n; r = np.random.default_rng(7); row = np.floor(y * 10).astype(int); u = x * 4 + 0.5 * (row % 2); col = np.floor(u).astype(int) % 4; fu, fv = u - np.floor(u), y * 10 - row; dx, dy = np.minimum(fu, 1 - fu) * n / 4, np.minimum(fv, 1 - fv) * n / 10
    F = np.zeros((n, n)); A = nz.tile_fbm(n, 2, 3, 0.5, 11, 0.5); B = nz.tile_fbm(n, 3, 3, 0.5, 12, 0.6)
    for b in range(40):
        m = (row * 4 + col) == b; ax, ay = r.integers(0, n, 2); s = 1 if b % 2 else -1; q = np.roll(np.roll(A if b % 3 else B, ax, 1), ay, 0)[:, ::s]; F[m] = (q * r.uniform(2.2, 3.4) + r.random() * 3)[m]
    pal = [ck.rgb(c) for c in ("#0d3b2e", "#1a7a5a", "#0f5741", "#46b98a", "#14694d", "#0b3327", "#2a9870", "#8fdcb4")]; f = (F * 5.5) % 8; i = np.floor(f).astype(int); fr = f - i; out = np.array(pal)[i]; edge = np.minimum(fr, 1 - fr) / np.maximum(np.hypot(*np.gradient(F * 5.5)), 1e-3); out[edge < 0.9] *= 0.62
    fine = np.abs(((F * 22) % 1) - 0.5); out = out * (1 - 0.13 * (fine < 0.16))[..., None]; joint = np.minimum(dx, dy); tone = r.uniform(0.82, 1.10, 40)[row * 4 + col]; out *= tone[..., None]; hi = (dy < 5) & (fv < 0.5) & (joint > 1.6); out[hi] = np.clip(out[hi] * 1.3 + 0.05, 0, 1); out[joint < 1.8] = ck.rgb("#06170f")
    cr, _i = _cracks(n, 3, 5, 0.10); th = 0.0035 * np.clip(0.35 + nz.tile_fbm(n, 4, 3, 0.5, 31, 0.0) * 2.2, 0, 1.4); out[cr < th + 0.0016] = ck.rgb("#3a2208"); out[cr < th * 0.8] = ck.rgb("#ffc545"); one = np.ones((n, n))
    return dict(albedo=np.clip(out, 0, 1), height=one * 0.5, rough=one * 0.62, metal=one * 0, ao=one, alpha=one)


def _mended(size=1024, seed=0, rev="", **_):
    """Black marble that was smashed and put back together with gold."""
    n = 1024; cl = nz.tile_fbm(n, 3, 5, 0.55, 3, 0.8); v = np.abs(nz.tile_fbm(n, 4, 5, 0.55, 8, 1.0)); cr, idx = _cracks(n, 4, 17, 0.09); r = np.random.default_rng(2); base = ck.rgb("#23252b") * (r.uniform(0.7, 1.35, 16)[idx])[..., None]; out = base * (1 + 0.5 * cl)[..., None]; out[v < 0.012] = ck.rgb("#6e7480"); s = 11.0; yy, xx = np.mgrid[0:n, 0:n]; qx, qy = xx / (n / 96), yy / (n / 96)
    d = np.hypot(qx - np.round(qx), qy - np.round(qy)); out[d < 0.52 * np.sqrt(np.clip(smooth(0.055, 0.0, cr), 0, 1)) * 0.8] = ck.rgb("#6d4312"); w = 0.0052 * np.clip(0.55 + 1.6 * nz.tile_fbm(n, 5, 3, 0.5, 41, 0.0), 0.12, 1.5); out[cr < w + 0.002] = ck.rgb("#2a1605"); out[cr < w] = ck.rgb("#e39a24"); out[cr < w * 0.5] = ck.rgb("#ffdc79"); one = np.ones((n, n))
    return dict(albedo=np.clip(out, 0, 1), height=one * 0.5, rough=one * 0.5, metal=one * 0, ao=one, alpha=one)


def _labyrinth(size=1024, seed=0, rev="", **_):
    """Four by four slabs of bone; every slab carries two quarter turns of the same endless path."""
    n = 1024; y, x = (np.mgrid[0:n, 0:n] + 0.5) / n * 4; X, Y = np.floor(x).astype(int), np.floor(y).astype(int); fx, fy = x - X, y - Y; r = np.random.default_rng(19); k = r.integers(0, 2, (4, 4))[Y, X]; fx2 = np.where(k, 1 - fx, fx); d = np.minimum(np.abs(np.hypot(fx2, fy) - 0.5), np.abs(np.hypot(1 - fx2, 1 - fy) - 0.5)); wob = 0.006 * nz.tile_fbm(n, 24, 3, 0.5, 5, 0.0); d = d + wob
    tone = r.uniform(0.90, 1.05, (4, 4))[Y, X]; cl = nz.tile_fbm(n, 4, 5, 0.55, 6, 0.6); out = ck.rgb("#eedcb2") * (tone * (1 + 0.10 * cl))[..., None]; q0, q1 = (x * 0.866 + y * 0.5) * 22, (-x * 0.5 + y * 0.866) * 22; dd = np.hypot(q0 - np.round(q0), q1 - np.round(q1)); out[dd < 0.55 * np.sqrt(np.clip(smooth(0.30, 0.17, d) * 0.55, 0, 1))] = ck.rgb("#cdae78")
    out[d < 0.165] = ck.rgb("#12332a"); out[d < 0.142] = ck.rgb("#1f6b50"); out[(d < 0.142) & (np.abs(d - 0.105) < 0.008)] = ck.rgb("#12332a"); out[d < 0.034] = ck.rgb("#12332a"); out[d < 0.019] = ck.rgb("#f2b43c"); j = np.minimum(np.minimum(fx, 1 - fx), np.minimum(fy, 1 - fy)); out[j < 0.010] = out[j < 0.010] * 0.45; w = nz.tile_fbm(n, 9, 4, 0.6, 9, 0.4); worn = (w > 0.28) & (d < 0.165); out[worn] = out[worn] * 0.45 + ck.rgb("#eedcb2") * 0.55; one = np.ones((n, n))
    return dict(albedo=np.clip(out, 0, 1), height=one * 0.5, rough=one * 0.7, metal=one * 0, ao=one, alpha=one)


def _leaf(size=512, seed=0, rev="", **_):
    """Gold leaf: six by six sheets, laid by hand."""
    n = 512; y, x = (np.mgrid[0:n, 0:n] + 0.5) / n * 6; w = 0.05 * nz.tile_fbm(n, 6, 3, 0.5, 4, 0.0); v = 0.05 * nz.tile_fbm(n, 6, 3, 0.5, 5, 0.0); X, Y = np.floor(x + w).astype(int) % 6, np.floor(y + v).astype(int) % 6; fx, fy = (x + w) % 1, (y + v) % 1; r = np.random.default_rng(6); t = r.uniform(0.80, 1.10, (6, 6))[Y, X]; hue = r.random((6, 6))[Y, X][..., None]
    out = (ck.rgb("#ffcf55") * (1 - hue) + ck.rgb("#f2a92f") * hue) * (t * (1 + 0.16 * nz.tile_fbm(n, 5, 5, 0.6, 7, 0.8)))[..., None]; j = np.minimum(np.minimum(fx, 1 - fx), np.minimum(fy, 1 - fy)); out[j < 0.035] *= 0.72; tear = nz.tile_fbm(n, 7, 5, 0.6, 8, 0.6); out[tear > 0.52] = ck.rgb("#3b1c0c"); one = np.ones((n, n))
    return dict(albedo=np.clip(out, 0, 1), height=one * 0.5, rough=one * 0.42, metal=one * 0.30, ao=one, alpha=one)


def _root(size=1024, seed=0, rev="", **_):
    """What the city stands on: folded green-black beds with two seams of ore."""
    n = 1024; y, x = np.mgrid[0:n, 0:n] / n; F = y + 0.045 * nz.tile_fbm(n, 2, 4, 0.5, 3, 0.4) + 0.012 * nz.tile_fbm(n, 9, 3, 0.5, 4, 0.0); b = (F * 11) % 11; i = np.floor(b).astype(int) % 11; f = b - np.floor(b); pal = np.array([ck.rgb(c) for c in ("#143a30", "#1d5142", "#0f2c25", "#26664f", "#173f34", "#0c2720", "#1f5746", "#123329", "#2b7259", "#10302a", "#1a4a3c")]); out = pal[i]; out[f < 0.05] *= 0.45; out[(f > 0.05) & (f < 0.10)] *= 1.35
    s = 90; q0, q1 = (x * 0.866 + y * 0.5) * s, (-x * 0.5 + y * 0.866) * s; d = np.hypot(q0 - np.round(q0), q1 - np.round(q1)); m = d < 0.6 * np.sqrt(np.clip(smooth(0.55, 1.0, f), 0, 1)); out[m] *= 0.68; w = nz.tile_fbm(n, 6, 4, 0.55, 5, 0.0)
    for k in (3, 8):
        g = np.abs(b - k - 0.45 - 0.3 * w); out[(i >= k - 1) & (i <= k + 1) & (g < 0.05 + 0.07 * np.clip(w, 0, 1))] = ck.rgb("#e2a030")
    one = np.ones((n, n)); return dict(albedo=np.clip(out, 0, 1), height=one * 0.5, rough=one * 0.8, metal=one * 0, ao=one, alpha=one)


def _cloudsea(size=1024, seed=0, rev="", **_):
    """The cloud the city stands in: rows of ringed scales, bone on bronze."""
    n = 1024; y, x = (np.mgrid[0:n, 0:n] + 0.5) / n; out = np.ones((n, n, 3)) * ck.rgb("#b5762a"); R = 10; done = np.zeros((n, n), bool); r = np.random.default_rng(4); jit = r.uniform(-0.16, 0.16, (R * 2, R, 2)); rad = r.uniform(0.86, 1.14, (R * 2, R)); lap = 2 * R
    for j in range(lap + 2, -3, -1):                                                            # the lowest row lies on top
        for i in range(-1, R + 1):
            a, b = jit[j % lap, i % R]; q = rad[j % lap, i % R]; cx, cy = (i + 0.5 * (j % 2) + 0.5 + a) / R, (j + b) / lap; d = np.hypot((x - cx), (y - cy)) * R / 0.62 / q; m = (d < 1) & (y < cy + 0.02) & ~done
            c = np.zeros(m.sum(), int); dm = d[m]; cols = np.array([ck.rgb(v) for v in ("#5c3310", "#fff0c4", "#f3c873", "#fff0c4", "#e0a045", "#c27f2c")]); c = np.select([dm > 0.95, dm > 0.74, dm > 0.70, dm > 0.48, dm > 0.44], [0, 1, 0, 2, 0], 4); out[m] = cols[c]; done |= m
    one = np.ones((n, n)); return dict(albedo=np.clip(out, 0, 1), height=one * 0.5, rough=one, metal=one * 0, ao=one, alpha=one)


STONES = dict(shaft_malachite=_malachite, shaft_mended=_mended, shaft_labyrinth=_labyrinth, shaft_leaf=_leaf, shaft_root=_root, shaft_cloudsea=_cloudsea)


def restone(G):
    """The old materials keep their names and what they mean; the stone they are cut from is new."""
    from mapforge import texgen as tg
    tg.GENERATORS.update(STONES); rev = ck.source_hash(_worley, _cracks, *STONES.values())
    def to(m, gen, tile, size=1024, tint=(1, 1, 1, 1), rough=1.0, metal=0.0):
        m.gen, m.params, m.tile, m.size, m.tint, m.roughness, m.metallic, m.normal = gen, dict(rev=rev), tile, size, tuple(tint), rough, metal, 0.0
    to(G["stone_bone"], "shaft_malachite", 24.0); to(G["stone_grey"], "shaft_mended", 16.0); to(G["stone_floor"], "shaft_labyrinth", 14.0); to(G["rock_deep"], "shaft_root", 40.0); to(G["stone_smooth"], "shaft_leaf", 9.0, 512, rough=0.9, metal=1.0)
    for m, c in ((G["stone_ledge"], "#e3d0a2"), (G["stone_far"], "#6a451c"), (G["dark_iron"], "#8f1a2c")):
        m.gen, m.params, m.tint, m.normal = None, {}, tuple(ck.rgb(c)) + (1.0,), 0.0
    G["stone_inlay"].gen, G["stone_inlay"].params, G["stone_inlay"].tint = None, {}, tuple(ck.rgb("#f0b23a")) + (1.0,)


# ================================================================================================= pictures: gold leaf on black, cut with a needle
def q(pts):
    return [(x, y * 2) for x, y in pts]


def rays(b, cx, cy, col, n=40, r0=0.05, r1=1.2, w=0.35):
    for k in range(n):
        a = 2 * math.pi * (k + 0.5) / n; da = math.pi / n * w; b.poly(q([(cx + r0 * math.cos(a), cy + r0 * math.sin(a)), (cx + r1 * math.cos(a - da), cy + r1 * math.sin(a - da)), (cx + r1 * math.cos(a + da), cy + r1 * math.sin(a + da))]), col)


def head(b, x, y, s, col, tilt=0.0, crown=False):
    """A small skull that grins to the front."""
    c, d = math.cos(tilt), math.sin(tilt); g = lambda px, py: (x + s * (px * c - py * d), (y + s * (px * d + py * c)))  # noqa: E731
    dome = [(-0.50, -0.05), (-0.42, -0.42), (0, -0.60), (0.42, -0.42), (0.50, -0.05), (0.34, 0.20), (0.30, 0.44), (0, 0.50), (-0.30, 0.44), (-0.34, 0.20)]; b.poly(b.round(q([g(*p) for p in dome]), 6), col, INK, 0.003)
    for sg in (-1, 1):
        b.poly(b.round(q([g(sg * 0.22 + p, 0.02 + v) for p, v in ((-0.12, 0), (0, -0.13), (0.13, 0), (0, 0.12))]), 5), INK)
    b.poly(q([g(0, 0.12), g(-0.06, 0.25), g(0.06, 0.25)]), INK); b.line(q([g(-0.24, 0.33), g(0.24, 0.33)]), INK, 0.05 * s)
    for t in (-0.15, -0.05, 0.05, 0.15):
        b.line(q([g(t, 0.27), g(t, 0.41)]), INK, 0.028 * s)
    if crown:
        b.poly(q([g(-0.46, -0.40), g(-0.56, -0.86), g(-0.24, -0.62), g(0, -1.0), g(0.24, -0.62), g(0.56, -0.86), g(0.46, -0.40), g(0, -0.56)]), EMERALD, INK, 0.004)


def bones(b, x, y, s, col, arms, legs, crown=False, tilt=0.0):
    """A whole skeleton: chest at (x, y). arms and legs: pairs of (elbow, hand) and (knee, foot)."""
    P = lambda p: (x + s * p[0], y + s * p[1])  # noqa: E731
    b.line(q([P((0, -0.55)), P((0.03, 0.55))]), col, 0.07 * s)
    for k in range(5):
        v = -0.34 + 0.13 * k; w = 0.30 - 0.025 * abs(k - 1.5); b.line(q([P((-w, v + 0.07)), P((-w * 0.8, v - 0.02)), P((0, v)), P((w * 0.8, v - 0.02)), P((w, v + 0.07))]), col, 0.045 * s)
    b.poly(b.round(q([P((-0.26, 0.46)), P((0, 0.52)), P((0.26, 0.46)), P((0.14, 0.72)), P((-0.14, 0.72))]), 5), col)
    for sd, (e, h) in zip((-1, 1), arms):
        b.line(q([P((sd * 0.34, -0.38)), P(e), P(h)]), col, 0.06 * s); b.disc(*q([P(h)])[0], 0.055 * s, col); b.disc(*q([P(e)])[0], 0.042 * s, col)
    for sd, (e, h) in zip((-1, 1), legs):
        b.line(q([P((sd * 0.14, 0.60)), P(e), P(h)]), col, 0.07 * s); b.disc(*q([P(e)])[0], 0.052 * s, col); b.line(q([P(h), P((h[0] + 0.18, h[1] + 0.02))]), col, 0.05 * s)
    head(b, *P((0.02, -0.92)), 0.62 * s, col, tilt, crown)


def m_parade(w, h):
    """The dead go home from the show."""
    b = ck.Brush(w, h, INK); rays(b, 0.5, 0.52, "#3a2409", 36); b.disc(0.5, 1.02, 0.30, "#7a4a12"); b.dots(lambda x, y: 0.7 * smooth(0.55, 1.0, y), "#8a5718", 0.012)
    for i, (x, c) in enumerate(((0.12, GOLD), (0.36, BONE), (0.62, GOLD), (0.87, BONE))):
        y, s = 0.265 + 0.012 * (i % 2), 0.17; f = 1 if i % 2 else -1; arms = (((-0.55, -0.05), (-0.25, 0.22)), ((0.50, -0.02), (0.62, -0.34))) if i in (0, 2) else (((-0.62, -0.50), (-0.42, -0.95)), ((0.60, -0.45), (0.48, -0.92))); legs = (((-0.22, 0.98), (-0.42, 1.32)), ((0.30, 0.92), (0.16, 1.32))) if f > 0 else (((-0.30, 0.92), (-0.12, 1.32)), ((0.26, 0.98), (0.46, 1.30)))
        bones(b, x, y, s, c, arms, legs, i == 2, 0.12 * f)
        if i == 0:                                                                             # guitar
            b.line(q([(x - 0.06, y + 0.055), (x + 0.125, y - 0.075)]), EMERALD, 0.014); b.poly(b.round(q([(x - 0.115, y + 0.045), (x - 0.055, y + 0.005), (x - 0.02, y + 0.04), (x - 0.05, y + 0.10), (x - 0.11, y + 0.11)]), 6), EMERALD, INK, 0.004)
        elif i == 1:                                                                           # a drum over the head
            b.poly(b.round(q([(x - 0.10, y - 0.215), (x + 0.10, y - 0.215), (x + 0.10, y - 0.145), (x - 0.10, y - 0.145)]), 4), OX, GOLD, 0.005)
        elif i == 2:                                                                           # a bell
            b.poly(q([(x + 0.095, y - 0.075), (x + 0.075, y + 0.01), (x + 0.14, y + 0.01)]), JADE, INK, 0.004)
        else:
            b.line(q([(x - 0.07, y - 0.16), (x + 0.09, y - 0.16)]), GOLD, 0.008); b.poly(q([(x - 0.07, y - 0.16), (x + 0.085, y - 0.16), (x + 0.075, y - 0.02), (x + 0.02, y - 0.055), (x - 0.03, y - 0.02)]), EMERALD, INK, 0.004)
    b.line(q([(0, 0.497), (1, 0.497)]), GOLD, 0.012); return b


def m_moth(w, h):
    b = ck.Brush(w, h, "#0d3b2e"); rays(b, 0.5, 0.25, "#135c46", 48)
    for sg in (-1, 1):
        X = lambda p: q([(0.5 + sg * a, c) for a, c in p])  # noqa: E731
        b.poly(b.round(X([(0.02, 0.20), (0.16, 0.05), (0.40, 0.03), (0.46, 0.09), (0.36, 0.24), (0.20, 0.28), (0.03, 0.27)]), 8), GOLD, INK, 0.007); b.poly(b.round(X([(0.03, 0.26), (0.20, 0.28), (0.31, 0.36), (0.24, 0.46), (0.12, 0.43), (0.03, 0.33)]), 8), BONE, INK, 0.007)
        for R, c in ((0.052, INK), (0.040, EMERALD), (0.022, INK), (0.010, BONE)):
            b.disc(0.5 + sg * 0.27, 0.13 * 2, R, c)
        for R, c in ((0.036, INK), (0.024, OX), (0.010, GOLD)):
            b.disc(0.5 + sg * 0.17, 0.36 * 2, R, c)
        for k in range(7):
            b.line(X([(0.06 + 0.012 * k, 0.215 - 0.002 * k), (0.20 + 0.035 * k, 0.055 + 0.012 * k + 0.004 * k * k)]), "#8f5a14", 0.0035)
        b.line(X([(0.012, 0.11), (0.05, 0.045), (0.09, 0.03)]), INK, 0.006)
    b.poly(b.round(q([(0.47, 0.16), (0.53, 0.16), (0.525, 0.38), (0.5, 0.45), (0.475, 0.38)]), 8), INK); head(b, 0.5, 0.16, 0.10, BONE)
    for k in range(5):
        b.line(q([(0.478, 0.25 + 0.03 * k), (0.522, 0.25 + 0.03 * k)]), GOLD, 0.007)
    return b


def m_heart(w, h):
    b = ck.Brush(w, h, BONE); rays(b, 0.5, 0.29, "#e0c88e", 44)
    for k in range(9):
        a = -math.pi * (0.12 + 0.095 * k); L = 0.17 + 0.06 * (k % 2); c = (0.5 + 0.055 * math.cos(a), 0.17); e = (0.5 + (0.055 + L) * math.cos(a) * 0.75, 0.15 + L * math.sin(a) * 0.62); n = (-(e[1] - c[1]) * 0.17, (e[0] - c[0]) * 0.17); b.poly(b.round(q([(c[0] + n[0], c[1] + n[1]), e, (c[0] - n[0], c[1] - n[1])]), 8), (GOLD, OX, EMERALD)[k % 3], INK, 0.005)
    hp = [(0.5, 0.17), (0.56, 0.12), (0.645, 0.135), (0.665, 0.22), (0.60, 0.33), (0.5, 0.44), (0.40, 0.33), (0.335, 0.22), (0.355, 0.135), (0.44, 0.12)]; b.poly(b.round(q(hp), 8), OX, INK, 0.012); b.dots(lambda x, y: 0.8 * smooth(0.10, -0.06, x - 0.5 - 0.10) * 0 + 0.75 * smooth(0.52, 0.65, x) * (abs(x - 0.5) < 0.15) * (0.26 < y < 0.62), "#5d0d1d", 0.012)
    for x, y, a in ((0.43, 0.20, 0.5), (0.55, 0.26, -0.4), (0.47, 0.33, 0.2)):                                              # safety pins
        d = (math.cos(a) * 0.055, math.sin(a) * 0.055); n = (-d[1] * 0.28, d[0] * 0.28); b.line(q([(x - d[0], y - d[1]), (x + d[0], y + d[1])]), LEAF, 0.006); b.line(q([(x - d[0] + n[0], y - d[1] + n[1]), (x + d[0] + n[0], y + d[1] + n[1])]), LEAF, 0.006); b.disc(x - d[0] + n[0] / 2, 2 * (y - d[1] + n[1] / 2), 0.012, LEAF); b.disc(x - d[0] + n[0] / 2, 2 * (y - d[1] + n[1] / 2), 0.005, OX); b.disc(x + d[0] + n[0] / 2, 2 * (y + d[1] + n[1] / 2), 0.013, GOLD)
    for sg in (-1, 1):
        for k in range(3):
            c = 0.5 + sg * (0.27 + 0.085 * k); y = 0.25; s = 0.055 - 0.010 * k; b.poly(q([(c, y - s), (c + 0.6 * s, y), (c, y + s), (c - 0.6 * s, y)]), INK); b.poly(q([(c, y - s * 0.5), (c + 0.3 * s, y), (c, y + s * 0.5), (c - 0.3 * s, y)]), EMERALD)
    return b


def m_rats(w, h):
    """They were the only ones who bowed."""
    b = ck.Brush(w, h, GOLD); b.dots(lambda x, y: 0.85 * smooth(0.9, 0.1, y), "#e08a1e", 0.014); b.poly(q([(0, 0.44), (1, 0.44), (1, 0.51), (0, 0.51)]), INK)
    for x, s, f in ((0.17, 1.0, 1), (0.50, 1.28, -1), (0.83, 1.05, -1)):
        g = lambda p: [(x + f * s * a, 0.45 + s * c) for a, c in p]  # noqa: E731
        b.line(q(g([(-0.10, -0.02), (-0.16, -0.01), (-0.17, -0.08), (-0.13, -0.13), (-0.16, -0.18)])), INK, 0.011 * s); b.poly(b.round(q(g([(-0.11, 0.0), (-0.115, -0.09), (-0.05, -0.155), (0.02, -0.19), (0.085, -0.225), (0.145, -0.185), (0.10, -0.145), (0.075, -0.08), (0.085, 0.0)])), 7), INK)
        b.disc(*q(g([(0.035, -0.225)]))[0], 0.026 * s, INK); b.disc(*q(g([(0.035, -0.225)]))[0], 0.015 * s, OX); b.disc(*q(g([(0.098, -0.192)]))[0], 0.009 * s, EMERALD); b.poly(q(g([(0.035, -0.235), (0.025, -0.285), (0.055, -0.262), (0.075, -0.30), (0.092, -0.262), (0.122, -0.278), (0.11, -0.228)])), BONE, INK, 0.004)
        for t in (-0.02, 0.0, 0.02):
            b.line(q(g([(0.135, -0.182), (0.185, -0.19 + 1.4 * t)])), INK, 0.0025)
        b.line(q(g([(0.06, -0.10), (0.12, -0.12)])), INK, 0.014 * s); b.line(q(g([(0.12, -0.02), (0.12, -0.17)])), BONE, 0.012 * s); b.poly(b.round(q(g([(0.12, -0.18), (0.105, -0.205), (0.12, -0.24), (0.135, -0.205)])), 5), OX)
    return b


def m_snake(w, h):
    b = ck.Brush(w, h, "#0d1d1a"); t = np.linspace(0, 1, 220); x = 0.06 + 0.86 * t; y = 0.25 + 0.135 * np.sin(t * 4.2 * math.pi + 0.3) * (1 - 0.25 * t); p = np.stack([x, y], 1)
    for wd, c in ((0.090, "#d99a2b"), (0.076, INK), (0.066, EMERALD)):
        b.line(q(p), c, wd)
    d = np.gradient(p, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True); nn = np.stack([-d[:, 1], d[:, 0]], 1)
    for k in range(6, 208, 9):
        c = p[k]; s = 0.021; b.poly(q([c + d[k] * s, c + nn[k] * s * 0.9, c - d[k] * s, c - nn[k] * s * 0.9]), GOLD if k % 2 else INK)
    e = p[-1]; b.poly(b.round(q([(e[0] - 0.05, e[1] - 0.045), (e[0] + 0.03, e[1] - 0.05), (e[0] + 0.075, e[1] - 0.01), (e[0] + 0.03, e[1] + 0.005), (e[0] + 0.07, e[1] + 0.045), (e[0] - 0.01, e[1] + 0.055), (e[0] - 0.05, e[1] + 0.035)]), 6), EMERALD, INK, 0.006); b.disc(e[0] + 0.012, 2 * (e[1] - 0.022), 0.011, GOLD); b.disc(e[0] + 0.014, 2 * (e[1] - 0.022), 0.005, INK)
    for k in range(-3, 4):
        b.line(q([(0.03 + 0.15 * (k + 3), 0.47), (0.10 + 0.15 * (k + 3), 0.47)]), "#7a4a12", 0.006); b.line(q([(0.03 + 0.15 * (k + 3), 0.03), (0.10 + 0.15 * (k + 3), 0.03)]), "#7a4a12", 0.006)
    return b


def m_toast(w, h):
    """Two hands, two cups, one drop too many."""
    b = ck.Brush(w, h, OX); rays(b, 0.5, 0.17, "#6d1020", 30)
    for sg in (-1, 1):
        g = lambda p: [(0.5 + sg * a, c) for a, c in p]  # noqa: E731
        b.poly(b.round(q(g([(0.035, 0.09), (0.175, 0.125), (0.150, 0.225), (0.080, 0.235), (0.030, 0.19)])), 6), GOLD, INK, 0.008); b.line(q(g([(0.105, 0.22), (0.13, 0.33)])), GOLD, 0.022); b.poly(b.round(q(g([(0.075, 0.33), (0.19, 0.345), (0.185, 0.365), (0.07, 0.355)])), 4), GOLD, INK, 0.006)
        for a, c in ((0.07, 0.165), (0.105, 0.175), (0.14, 0.18)):
            b.disc(*q(g([(a, c)]))[0], 0.013, EMERALD, INK, 0.003)
        for k in range(4):
            y = 0.245 + 0.026 * k; b.line(q(g([(0.30 + 0.01 * k, y + 0.03), (0.21, y - 0.012 + 0.006 * k), (0.125, y - 0.002 * k), (0.085 + 0.012 * k, y + 0.012)])), INK, 0.026); b.line(q(g([(0.30 + 0.01 * k, y + 0.03), (0.21, y - 0.012 + 0.006 * k), (0.125, y - 0.002 * k), (0.085 + 0.012 * k, y + 0.012)])), BONE, 0.017)
        for v in (-0.012, 0.016):
            b.line(q(g([(0.31, 0.315 + v), (0.52, 0.42 + 2.4 * v)])), INK, 0.034); b.line(q(g([(0.31, 0.315 + v), (0.52, 0.42 + 2.4 * v)])), BONE, 0.024)
    r = np.random.default_rng(3)
    for k in range(15):
        a = r.uniform(-2.7, -0.45); L = r.uniform(0.04, 0.17); b.disc(0.5 + L * math.cos(a), 2 * (0.10 + 0.5 * L * math.sin(a)), r.uniform(0.004, 0.013), JADE if k % 3 else GOLD)
    return b


def m_motley(w, h):
    b = ck.Brush(w, h, INK); c = (EMERALD, INK, BONE, OX, INK, GOLD)
    for i in range(-1, 11):
        for j in range(-1, 6):
            x, y = 0.1 * i + 0.05 * (j % 2), 0.10 * j; b.poly(q([(x, y - 0.10), (x + 0.05, y), (x, y + 0.10), (x - 0.05, y)]), c[(i * 2 + j * 3) % 6]); b.poly(q([(x, y - 0.022), (x + 0.011, y), (x, y + 0.022), (x - 0.011, y)]), GOLD if (i + j) % 2 else INK)
    b.drips((0.13, 0.28, 0.41, 0.57, 0.72, 0.9), 0.0, GOLD, 5, 0.42, 0.010); return b


def m_coin(w, h):
    """Left half: the face of the coins. Right half: a round for the floors."""
    b = ck.Brush(w, h, INK); cx = 0.25
    for R, c in ((0.248, GOLD), (0.226, INK), (0.216, "#8a5a16"), (0.206, "#0d2b23")):
        b.disc(cx, 0.5, R, c)
    for k in range(40):
        a = 2 * math.pi * k / 40; b.disc(cx + 0.221 * math.cos(a), 0.5 + 0.442 * math.sin(a), 0.0055, LEAF)
    for k in range(24):
        a = 2 * math.pi * k / 24; b.line([(cx + 0.135 * math.cos(a), 0.5 + 0.27 * math.sin(a)), (cx + (0.195 if k % 2 else 0.175) * math.cos(a), 0.5 + (0.39 if k % 2 else 0.35) * math.sin(a))], "#d99a2b", 0.007)
    head(b, cx, 0.265, 0.225, GOLD, 0.0, True); cx = 0.75
    for R, c in ((0.248, INK), (0.240, GOLD), (0.228, INK), (0.220, "#1f6b50"), (0.168, INK), (0.160, BONE), (0.096, INK), (0.088, OX)):
        b.disc(cx, 0.5, R, c)
    for k in range(16):
        a = 2 * math.pi * k / 16; e = 2 * math.pi / 32; f = lambda t, rr: (cx + rr * math.cos(t), 0.5 + 2 * rr * math.sin(t))  # noqa: E731
        b.poly([f(a - e * 0.8, 0.172), f(a, 0.216), f(a + e * 0.8, 0.172)], GOLD); b.poly([f(a, 0.100), f(a + e * 0.75, 0.128), f(a, 0.157), f(a - e * 0.75, 0.128)], INK if k % 2 else EMERALD)
    for k in range(5):
        a = 2 * math.pi * k / 5 - math.pi / 2; b.line([(cx, 0.5), (cx + 0.07 * math.cos(a), 0.5 + 0.14 * math.sin(a))], GOLD, 0.012); b.disc(cx + 0.07 * math.cos(a), 0.5 + 0.14 * math.sin(a), 0.012, GOLD)
    head(b, cx, 0.25, 0.075, BONE); return b


CARDS = [m_parade, m_moth, m_heart, m_rats, m_snake, m_toast, m_motley, m_coin]
PARADE, MOTH, HEART, RATS, SNAKE, TOAST, MOTLEY, COIN = range(8)


def _cards(size=0, seed=0, rev="", **_):
    out = np.zeros((2048, 2048, 3))
    for k, fn in enumerate(CARDS):
        r, c = k // 2, k % 2; out[r * 512:(r + 1) * 512, c * 1024:(c + 1) * 1024] = ck.weather(fn(1024, 512).array(), 90 + k, "none", "#3d2a12", 0.35)
    one = np.ones((2048, 2048)); return dict(albedo=np.clip(out, 0, 1), height=one * 0.5, rough=one * 0.8, metal=one * 0, ao=one, alpha=one)


def materials():
    from mapforge import texgen as tg
    tg.GENERATORS["shaft_cards"] = _cards; mk = lambda name, gen, rev, size, tile: mf.Material(name, gen=gen, params=dict(rev=rev), tile=tile, size=size, roughness=1.0, metallic=0.0, normal=0.0)  # noqa: E731
    return mk("coat_mural_stone", "shaft_cards", ck.source_hash(_cards, head, bones, rays, *CARDS), 2048, 1.0), mk("coat_cloud_sea", "shaft_cloudsea", ck.source_hash(_cloudsea), 1024, 1.0)


# ================================================================================================= gold that cannot be held
def hard(coat, m, mat):
    """Stops people and bullets, gives no grip."""
    # The game draws its chain-link 0.25 m inside every one-sided players-only mesh (SpeedPlayEdge). So the players' copy is
    # one-sided and coarse: the wire stays hidden in the gold and costs few triangles.
    coat.s.add(ck.decimate(m.copy(), 0.20, 9.0), mat, collide="mesh", visible=False, two_sided=False, hung=True, layer="player")
    coat.s.add(m.copy(), mat, collide="mesh", visible=False, two_sided=True, hung=True, layer="bullets")


def gild(coat, m, C=None, solid=True, scale=9.0):
    """Gold leaf on a finished mesh (box-projected), colors darken it."""
    n = np.abs(m.N); ax = n.argmax(1); P = m.P; uv = np.where((ax == 0)[:, None], P[:, [2, 1]], np.where((ax == 1)[:, None], P[:, [0, 2]], P[:, [0, 1]])) / scale; m.UV = uv.astype(np.float32); m.C[:, :3] = np.float32(np.ones(3) if C is None else C); coat.parts.setdefault("leaf", []).append(m)
    if solid:
        hard(coat, m, coat.mat["leaf"])
    return m


def bone(coat, path, radii, n=6, tint=None, up=(0, 1, 0), solid=True):
    """One bone: a skin with its ends in shade."""
    import windseam_coat as wc
    keep = coat.parts.get("paint"); coat.parts["paint"] = []; m = wc.skin(coat, path, radii, n, "#ffffff", solid=False, up=up); coat.parts["paint"] = keep if keep is not None else []
    shade = 0.80 + 0.20 * np.clip(m.N[:, 1] * 0.7 + m.N[:, 2] * 0.6, -1, 1); C = np.outer(shade, ck.rgb(tint or "#ffffff")); return gild(coat, m, C, solid)


def _ell(P, c, r):
    k = np.linalg.norm((P - c) / r, axis=-1); return (k - 1) * min(r)


def _cap(P, a, b, r):
    a, b = np.asarray(a, float), np.asarray(b, float); d = b - a; t = np.clip(((P - a) @ d) / (d @ d), 0, 1); return np.linalg.norm(P - a - t[..., None] * d, axis=-1) - r


def _smin(a, b, k):
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1); return b * (1 - h) + a * h - k * h * (1 - h)


def _solid_skull(P):
    A = np.array; d = _ell(P, A([0, 8.0, -6]), (15.5, 15.0, 18)); d = _smin(d, _ell(P, A([0, -5.5, 4.5]), (9.6, 10.5, 9.0)), 3.0)
    for s in (-1, 1):
        d = _smin(d, _ell(P, A([s * 6.4, 4.6, 9.8]), (6.8, 2.5, 3.6)), 1.6); d = _smin(d, _cap(P, [s * 6.0, -5.6, 10.4], [s * 13.0, -3.0, 2.0], 2.3), 1.8); d = _smin(d, _cap(P, [s * 13.0, -3.0, 2.0], [s * 14.6, -1.0, -6.0], 1.6), 1.4)
    return _smin(d, _ell(P, A([0, -13.6, 7.0]), (7.8, 3.4, 6.4)), 1.8)


def _skull(P):
    A = np.array; d = _solid_skull(P); big = lambda a, b, k: -_smin(-a, -b, k)  # noqa: E731
    for s in (-1, 1):
        d = big(d, -_ell(P, A([s * 6.2, -0.6, 13.5]), (4.5, 4.0, 8.5)), 0.7); d = big(d, -_ell(P, A([s * 17.5, 1.5, 4.0]), (4.2, 7.5, 7.5)), 1.4); d = big(d, -_ell(P, A([s * 1.5, -8.0, 14.0]), (1.7, 3.2, 5.0)), 0.4); d = big(d, -_ell(P, A([s * 10.5, -10.5, 6.5]), (3.0, 4.0, 5.0)), 1.4)
    return d


def skull_mesh(rings=40, seg=60, front=1.55):
    """Shoots at the shape from outside and keeps the first hit; the net is finest round the face."""
    t = (np.linspace(0, 1, rings + 1) ** front) * math.pi; a = np.arange(seg) / seg * 2 * math.pi; D = np.array([[0, 0, 1.0]] + [[math.sin(u) * math.cos(v), math.sin(u) * math.sin(v), math.cos(u)] for u in t[1:-1] for v in a] + [[0, 0, -1.0]]); O = np.array([0, 0.5, -1.0]); R = np.full(len(D), 34.0)
    for _ in range(140):
        R = np.maximum(R - 0.75 * _skull(O + D * R[:, None]), 0.5)
    P = O + D * R[:, None]; I = [(0, 1 + j, 1 + (j + 1) % seg) for j in range(seg)]; last = len(D) - 1
    for i in range(rings - 2):
        for j in range(seg):
            A, B = 1 + i * seg + j, 1 + i * seg + (j + 1) % seg; I += [(A, A + seg, B + seg), (A, B + seg, B)]
    I += [(last, 1 + (rings - 2) * seg + (j + 1) % seg, 1 + (rings - 2) * seg + j) for j in range(seg)]; I = np.array(I); f = np.cross(P[I[:, 1]] - P[I[:, 0]], P[I[:, 2]] - P[I[:, 0]]); bad = (f * (P[I].mean(1) - O)).sum(1) < 0; I[bad] = I[bad][:, ::-1]
    m = mf.Mesh(P, I, None, np.zeros((len(P), 2))); m.recompute_normals(True); hollow = np.clip(-_solid_skull(P), 0, 9); light = np.clip(0.84 + 0.20 * m.N[:, 1] + 0.10 * m.N[:, 2], 0.55, 1.12); C = np.ones((len(P), 3)) * light[:, None]; k = smooth(0.35, 2.2, hollow)[:, None]; C = C * (1 - k) + ck.rgb("#5a2c0e") * k; k = smooth(1.8, 4.5, hollow)[:, None]; C = C * (1 - k) + ck.rgb("#0b120e") * k
    return m, C


def tooth(coat, c, w, h, d, yaw, col, up=True):
    m = mf.box(w, h, d, bevel=0.0).move(0, -h / 2, 0); k = 0.72; low = m.P[:, 1] < 0 if up else m.P[:, 1] > 0; m.P[low, 0] *= k; m.P[low, 2] *= k; m = m.rotate(y=yaw).move(*c); shade = np.where((m.P[:, 1] > c[1]) == up, 0.72, 1.0)[:, None]; coat.B("paint", m, ck.rgb(col)[None] * shade)


def king(coat):
    """He leans on the rim of the Well and looks at whoever just landed."""
    K = np.array([KX, KY, KZ]); W = lambda p: K + np.asarray(p, float)  # noqa: E731
    m, C = skull_mesh(); m = mf.Mesh(m.P, m.I, m.N, m.UV); m.C[:, :3] = np.float32(C); m = ck.decimate(m, 0.10, 0.16) or m; C = np.array(m.C[:, :3]); tilt = np.asarray(mf.rot_euler(7.0, 0, -5.0), float)[:3, :3]; T = lambda p: W(np.asarray(p, float) @ tilt.T)  # noqa: E731
    m = mf.Mesh(T(m.P), m.I, np.asarray(m.N) @ tilt.T, m.UV); gild(coat, m, C)
    for i, a in enumerate(np.radians(np.linspace(-66, 66, 11))):                                 # upper teeth, one of them a stone
        coat_c = T([7.3 * math.sin(a), -15.0, 6.6 + 6.0 * math.cos(a)]); tooth(coat, coat_c, 1.42, 3.0 - 0.8 * abs(math.sin(a)), 1.2, math.degrees(a), EMERALD if i == 7 else INK if i == 2 else BONE)
    U = [(-12.6, -7.5, -3), (-11.6, -15.5, -0.5), (-9.0, -21.8, 4.0), (-5.0, -24.6, 10.0), (0, -25.4, 12.4), (5.0, -24.6, 10.0), (9.0, -21.8, 4.0), (11.6, -15.5, -0.5), (12.6, -7.5, -3)]; bone(coat, ck.spline([T(p) for p in U], 3.4), [(1.7, 2.5)] * len(ck.spline([T(p) for p in U], 3.4)), 7)
    for i, a in enumerate(np.radians(np.linspace(-58, 58, 9))):
        tooth(coat, T([6.6 * math.sin(a), -20.4 - 0.4 * math.cos(a), 4.2 + 7.2 * math.cos(a)]), 1.35, 2.5, 1.1, math.degrees(a), "#ffd75e" if i == 3 else BONE, False)
    for s in (-1, 1):                                                                          # eyes: a coal in each socket
        e = T([s * 6.2, -0.9, 7.6]); coat.bead(e, 1.7, JADE); coat.bead(e + [0, 0, 0.9], 1.0, "#ffffff"); coat.soft(e + [0, 0, 4.4], 8.0, EMERALD, 0.42, normal=(0, 0.1, 1), n=12); coat.lamp(e + [0, 0, 9], EMERALD, 24, 28)
    # crown: slid over the left temple
    M = np.asarray(mf.rot_euler(-9.0, 0, 13.0), float)[:3, :3]; c0 = T([1.2, 14.6, -5.5]); g = lambda r_, a, y: c0 + M @ np.array([r_ * math.sin(a), y, 1.15 * r_ * math.cos(a)]); n = 32; A = np.arange(n) / n * 2 * math.pi  # noqa: E731
    spike = lambda j: (9.5 if j % 8 == 0 else 6.0 if j % 8 == 4 else 1.2 if j % 2 else 2.6)  # noqa: E731
    P = np.array([g(14.6, a, 0) for a in A] + [g(15.2, a, 4.6 + spike(j)) for j, a in enumerate(A)] + [g(13.5, a, 0) for a in A] + [g(14.2, a, 4.6 + spike(j)) for j, a in enumerate(A)]); I = []
    for j in range(n):
        e = (j + 1) % n; I += [(j, e, n + e), (j, n + e, n + j), (2 * n + j, 3 * n + e, 2 * n + e), (2 * n + j, 3 * n + j, 3 * n + e), (n + j, n + e, 3 * n + e), (n + j, 3 * n + e, 3 * n + j), (j, 2 * n + e, e), (j, 2 * n + j, 2 * n + e)]
    I = np.array(I); m = mf.Mesh(P, I, None, np.zeros((len(P), 2))); m.recompute_normals(True); o = (P - c0); out = np.r_[np.ones(2 * n), np.zeros(2 * n)]; gild(coat, m, np.where(out[:, None] > 0, 1.12, 0.5) * np.ones(3))
    for j in range(0, n, 4):
        a = A[j]; tall = j % 8 == 0; coat.bead(g(15.2, a, 5.6 + spike(j)), 1.25 if tall else 0.85, EMERALD if tall else "#ff5f5f"); coat.bead(g(15.3, a, 2.4), 1.15, JADE if j % 8 else "#ff5f5f", 1.5)
    for y in (0.5, 4.3):
        ring = [g(15.2, a, y) for a in np.linspace(0, 2 * math.pi, 25)[:-1]]; coat.tube(ring + ring[:1], 0.42, "#7a4a12", 4)
    # the halo: a record, one bite out of it, and the blades it threw
    H = W([0, 3.0, -21.0]); R0 = [4.2, 13.0, 14.0, 17.0, 17.7, 21.0, 21.7, 25.0, 25.7, 29.0, 29.7, 33.0, 33.7, 37.0, 38.2]; N = 56; B = np.arange(N) / N * 2 * math.pi; bite = {9, 10, 11, 12}; F = np.asarray(mf.rot_euler(-4.0, 6.0, 0), float)[:3, :3]; h = lambda r_, a, z=0.0: H + F @ np.array([r_ * math.cos(a), r_ * math.sin(a), z]); P, I, C = [], [], []  # noqa: E731
    for i in range(len(R0) - 1):
        for j in range(N):
            if j in bite and i >= 11 - (j in (10, 11)) * 2:
                continue
            a0, a1 = B[j], B[j] + 2 * math.pi / N; o_ = len(P); P += [h(R0[i], a0), h(R0[i + 1], a0), h(R0[i + 1], a1), h(R0[i], a1)]; I += [(o_, o_ + 1, o_ + 2), (o_, o_ + 2, o_ + 3)]; sh = max(0.0, math.cos(2 * (a0 - 0.9))) ** 6; base = ck.rgb(OX) * (1.25 if i == 0 else 1) if i < 1 else ck.rgb(GOLD) * 0.9 if i in (1, 13) else ck.rgb("#0e1512") if i % 2 else ck.rgb("#1d2b26"); C += [np.clip(base + (0.0 if i < 2 else 0.30) * sh * ck.rgb("#9ff0c4"), 0, 1)] * 4
    front = mf.Mesh(np.array(P), np.array(I), None, np.zeros((len(P), 2))); front.recompute_normals(False) if front.N is None else None; coat.B("cloth", front, np.array(C)); rear = front.copy(); rear.I = rear.I[:, ::-1].copy(); rear.P = rear.P - F[:, 2] * 0.02; rear.recompute_normals(False)
    for sheet in (front.copy(), rear):                                                         # two one-sided sheets: each side's wire hides behind the record
        coat.s.add(sheet, coat.mat["paint"], collide="mesh", visible=False, two_sided=False, hung=True, layer="player")
    for j in range(28):
        a = 2 * math.pi * (j + 0.5) / 28
        if 0.95 < a < 1.42:
            continue
        L = (62.0, 49.0)[j % 2]; w = 0.040 if j % 2 else 0.052; r1 = 40.0; V = np.array([h(r1, a - w * 0.55), h(r1 + 0.42 * (L - r1), a - w), h(L, a), h(r1 + 0.42 * (L - r1), a + w), h(r1, a + w * 0.55), h(r1, a, 0.9), h(r1 + 0.42 * (L - r1), a, 1.1)]); J = np.array([(0, 1, 6), (0, 6, 5), (1, 2, 6), (4, 5, 6), (4, 6, 3), (3, 6, 2)]); shade = np.array([0.55, 0.55, 0.8, 1.15, 1.15, 0.95, 1.0])[:, None]
        coat.B("cloth", mf.Mesh(V, J, None, np.zeros((7, 2))), (ck.rgb("#123d31") if j % 2 else ck.rgb("#1b1d20")) * shade * 1.25); coat.bead(h(L + 1.2, a), 0.8, GOLD if j % 2 else EMERALD)
    # neck, collarbones, ribs
    for i, y in enumerate(np.arange(-19, -118, -6.6)):
        z = -14 - 0.06 * abs(y) - 3 * math.sin(i * 0.35); bone(coat, [W([0, y, z]), W([0, y - 2.2, z]), W([0, y - 4.6, z])], [(3.0, 3.0), (4.3, 4.0), (3.1, 3.0)], 6, solid=i < 8); i % 1 == 0 and bone(coat, [W([0, y - 2, z - 2]), W([0, y - 4.4, z - 8.5])], [1.5, 0.5], 4, "#d9a85a", solid=False)
    for s in (-1, 1):
        S, E_, Wr = W([s * 37, -31, -10]), W([s * 49, -66, 10]), W([s * 27.0, -33.5, 27.5]); bone(coat, ck.spline([W([s * 2, -31, -2]), W([s * 16, -27, 0]), W([s * 28, -29, -6]), S], 6), [1.9] * len(ck.spline([W([s * 2, -31, -2]), W([s * 16, -27, 0]), W([s * 28, -29, -6]), S], 6)), 6)
        bone(coat, [S + [0, 4.5, 0], S + [s * 2, 1, 0], S + [s * 1, -5, 1], (S + E_) / 2, E_ + (S - E_) * 0.10, E_], [(2.0, 2.0), (5.4, 5.0), (3.4, 3.4), (2.6, 2.6), (3.6, 3.2), (4.2, 3.4)], 8)
        for o in (-1.9, 1.9):
            q_ = np.array([s * o * 0.5, o * 0.45, 0]); bone(coat, [E_ + q_ * 1.2, (E_ + Wr) / 2 + q_ * 1.9 + [s * 1.0, 0, 0], Wr + q_], [2.4, 1.6, 1.9], 7)
        for i in range(9):
            y = -37 - 8.6 * i; w = 25 + 4.5 * math.sin((i + 1) / 9 * math.pi); d = 13 + 4 * math.sin((i + 1) / 9 * math.pi); z0 = -17.0; an = np.radians(np.linspace(-84, 92 if i < 6 else 52, 9)); path = [W([s * w * math.cos(a), y - 5.0 * (math.sin(a) + 1) + 4, z0 + d + d * math.sin(a)]) for a in an]; bone(coat, path, [(1.0, 1.7)] * 9, 5, solid=i < 5)
    bone(coat, [W([0, -33, 9]), W([0, -44, 11.5]), W([0, -84, 13]), W([0, -92, 12])], [(3.6, 1.6), (2.8, 1.5), (2.6, 1.4), (0.8, 0.8)], 6)
    # hands: four fingers arch over the walk and rest on the inner lip, high enough to walk under
    for s in (-1, 1):
        hub = np.array([WX + s * 24.6, -3.0, WZ - 19.4]); rim = lambda r_, b_, y: np.array([WX + s * r_ * math.sin(math.radians(b_)), y, WZ + r_ * math.cos(math.radians(b_))])  # noqa: E731
        bone(coat, [W([s * 27.0, -33.5, 27.5]), hub + [s * 0.6, 0.4, -1.6], hub + [0, 1.4, 1.6]], [(3.0, 2.2), (5.0, 2.2), (4.4, 1.7)], 8, up=(s, 0.4, 0))
        for i, b_ in enumerate((113, 123, 133, 143)):
            k = (0.92, 1.0, 1.0, 0.86)[i]; kn = rim(27.0, b_ + (128 - b_) * 0.18, 1.0); pts = [hub + (kn - hub) * 0.15, kn + [0, 0.6, 0], rim(24.6, b_, 4.4 * k + 0.6), rim(21.0, b_ + 1, 4.2 * k + 0.3), rim(18.9, b_ + 1.5, 2.35)]
            for j in range(4):
                r_ = (1.25, 1.15, 1.0, 0.85)[j] * k; bone(coat, [pts[j], pts[j] + (pts[j + 1] - pts[j]) * 0.18, pts[j] + (pts[j + 1] - pts[j]) * 0.5, pts[j] + (pts[j + 1] - pts[j]) * 0.85, pts[j + 1]], [r_ * 0.9, r_ * 1.12, r_ * 0.74, r_ * 1.0, r_ * 0.8], 6, up=(0.2, 1, 0.1))
            if i == 2:
                ring = [pts[1] + (pts[2] - pts[1]) * 0.5 + 1.75 * (math.cos(a) * ck.unit(np.cross(pts[2] - pts[1], [0, 1, 0])) + math.sin(a) * ck.unit(np.cross(np.cross(pts[2] - pts[1], [0, 1, 0]), pts[2] - pts[1]))) for a in np.linspace(0, 2 * math.pi, 11)]; coat.tube(ring, 0.42, INK, 4); coat.bead(ring[3], 0.95, "#ff5f5f" if s > 0 else EMERALD)
        th = [hub + [0, -0.5, 0.8], rim(25.6, 100, -4.2), rim(24.7, 92, -2.9), rim(24.2, 86, -1.6)]
        for j in range(3):
            bone(coat, [th[j], (th[j] + th[j + 1]) / 2, th[j + 1]], [1.45 - 0.2 * j, 1.0 - 0.1 * j, 1.3 - 0.25 * j], 6)


def horns(coat):
    """On the far side somebody else came up through the cloud, for one reason only. Nobody can get there."""
    o = np.array([222.0, 0.0, 104.0]); s = 2.5; F = ck.unit([-222.0, 0, -100.0]); S = np.array([-F[2], 0, F[0]]); V = lambda a, y, f=0.0: o + S * a * s + np.array([0, y * s - 6, 0]) + F * f * s  # noqa: E731
    import windseam_coat as wc
    sh = lambda c: (lambda t, a: np.outer(0.75 + 0.35 * np.cos(a), ck.rgb(c)))  # noqa: E731
    def b(p, r, c=BONE, n=6):
        wc.skin(coat, p, [tuple(1.25 * s * np.array(v if np.ndim(v) else (v, v))) for v in r], n, sh(c), solid=False, up=F)
    b([V(-3, -120), V(-2.4, -40), V(-2.8, -6), V(-3.2, 0)], [2.4, 2.2, 2.8, 2.6]); b([V(3.4, -120), V(3.0, -40), V(3.2, -6), V(3.0, 0)], [2.8, 2.6, 3.2, 2.6])
    b([V(0, -2), V(0, 3), V(0, 9)], [(6.0, 2.2), (7.0, 2.6), (7.6, 2.4)], n=9)
    for i, (x, L) in enumerate(((-7.2, 1.0), (-2.5, 0), (2.5, 0), (7.2, 0.92))):
        b([V(x * 0.55, 6), V(x * 0.95, 18), V(x * 1.08, 23)], [2.0, 1.5, 2.2])
        if L:
            u = x * 1.08; k = 1 if x > 0 else -1; b([V(u, 23), V(u + 0.8 * k, 30 * L + 3), V(u + 1.2 * k, 37 * L + 2)], [2.0, 1.4, 1.9]); b([V(u + 1.2 * k, 37 * L + 2), V(u + 2.0 * k, 45 * L), V(u + 2.3 * k, 49 * L)], [1.7, 1.2, 1.6]); b([V(u + 2.3 * k, 49 * L), V(u + 2.8 * k, 55 * L), V(u + 2.9 * k, 58 * L)], [1.4, 1.1, 0.4]); ring = [V(u + 0.75 * k + 2.3 * math.cos(a), 31 * L, 2.1 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 13)]; coat.tube(ring, 0.8, GOLD, 4)
        else:
            u = x * 1.08; b([V(u, 23), V(u, 25, 5), V(u, 20, 9)], [2.0, 1.7, 1.8]); b([V(u, 20, 9), V(u * 0.95, 14, 9.5), V(u * 0.9, 11, 7.5)], [1.7, 1.5, 1.2])
    b([V(-6.5, 4, 1), V(-9.0, 12, 5), V(-5.0, 17, 9.5)], [2.2, 1.6, 1.9]); b([V(-5.0, 17, 9.5), V(1.0, 18, 11.5), V(4.0, 17.5, 11)], [1.7, 1.4, 1.2])
    for y in (-9, -13):
        coat.tube([V(8.0 * math.cos(a), y, 4.6 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 17)], 1.1, OX if y == -9 else GOLD, 4)
    for a in np.linspace(0, 2 * math.pi, 13)[:-1]:
        c = V(8.6 * math.cos(a), -9, 5.0 * math.sin(a)); coat.rod(c, c + (c - V(0, -9)) * 0.42, 1.2, LEAF, 4, r1=0.05)


# ================================================================================================= small company
def candles(coat, x, y, z, n, R, seed, solid=True):
    """A crowd of candles that has been burning for years."""
    r = np.random.default_rng(seed); top = 0.0
    for k in range(n):
        a = k * 2.4 + r.uniform(0, 0.6); d = R * math.sqrt((k + 0.3) / n); h = r.uniform(0.35, 1.0) * (1.6 - 0.9 * d / R); w = r.uniform(0.07, 0.15) * (1 + 0.5 * (k == 0)); p = np.array([x + d * math.cos(a), y, z + d * math.sin(a)]); h = h * (1.5 if k == 0 else 1); top = max(top, h)
        coat.rod(p, p + [0, h, 0], w, (BONE, BONE, "#1f2a26", OX, "#1b6a4e")[r.integers(5)], 5, r1=w * 0.85); coat.rod(p + [0, 0, 0], p + [0, 0.10, 0], w * 2.0, "#cdb88a", 5, r1=w * 0.95); coat.bead(p + [0, h + 0.16, 0], 0.055, "#fff0b0", 0.15); coat.bead(p + [0, h + 0.13, 0], 0.085, "#ff9d2e", 0.12)
    coat.soft([x, y + 0.75 * top + 0.2, z], 1.3 * R + 1.2, "#ffb347", 0.16)
    if solid:
        coat.s._box_row(np.array([x, y + top * 0.35, z]), (1.5 * R, top * 0.7, 1.5 * R), np.eye(3), "world", coat.mat["paint"].name)
    return np.array([x, y + top + 0.3, z])


_SMALL = {}


def skull(coat, x, y, z, s, yaw, tint=BONE, solid=False, tilt=0.0, gold=False):
    if not _SMALL:
        for key, a in (("lo", (12, 16)), ("hi", (22, 30))):
            m, C = skull_mesh(a[0], a[1], 1.25); _SMALL[key] = (np.array(m.P), np.array(m.I), np.array(m.N), C)
    P, I, N, C = _SMALL["hi" if s > 1.4 else "lo"]; M = np.asarray(mf.rot_euler(tilt, yaw, 0), float)[:3, :3]; k = s / 32.0; lift = np.array([0, 22.5 * k, 0]); m = mf.Mesh((P * k + lift) @ M.T + [x, y, z], I, N @ M.T, np.zeros((len(P), 2))); col = np.clip(C * ck.rgb(tint) * 1.22, 0, 1); T = lambda q_: (np.asarray(q_, float) * k + lift) @ M.T + [x, y, z]  # noqa: E731
    if gold:
        gild(coat, m, C, solid, 3.0)
    else:
        coat.B("bone", m, col); J = mf.box(17, 5.5, 17, bevel=0.0).move(0, -22.5, 2.0); fr = J.P[:, 2] > 0; J.P[fr, 0] *= 0.62; J.P = T(J.P); J.recompute_normals(False); coat.B("bone", J, ck.rgb(tint) * 0.95); V, Q, K_ = [], [], []
        for i in range(-1, 6):                                                                 # a dark gap, then six teeth in front of it
            x0, x1 = (-6.6, 6.6) if i < 0 else (-6.2 + 2.1 * i, -4.5 + 2.1 * i); f_ = lambda u: 12.6 - 0.06 * u * u + (0 if i < 0 else 0.35); o = len(V); V += [T((x0, -18.6 if i >= 0 else -20, f_(x0))), T((x1, -18.6 if i >= 0 else -20, f_(x1))), T((x1, -13.0, f_(x1))), T((x0, -13.0, f_(x0)))]; Q += [(o, o + 1, o + 2), (o, o + 2, o + 3)]; K_ += [ck.rgb(INK if i < 0 or i == int(10 * s) % 7 else "#fff6df")] * 4  # noqa: E731
        q_ = mf.Mesh(np.array(V), np.array(Q), None, np.zeros((len(V), 2))); n_ = np.cross(q_.P[1] - q_.P[0], q_.P[2] - q_.P[0]) @ M[:, 2]; q_.I = q_.I if n_ > 0 else q_.I[:, ::-1].copy(); q_.recompute_normals(False); coat.B("bone", q_, np.array(K_))
        if solid:
            coat.s.add(m.copy(), coat.mat["paint"], collide="mesh", visible=False, two_sided=True, hung=True)
    f = M @ np.array([0, 0, 1.0])
    for sg in (-1, 1):
        coat.bead(T((sg * 6.2, -0.6, 8.0)), 0.055 * s, JADE)
    return np.array([x, y + s * 1.4, z])


def coin(coat, c, R, yaw, pitch, roll):
    """Pocket change, falling for a very long time. Cover in the air: stops people and bullets, gives no grip."""
    M = np.asarray(mf.rot_euler(pitch, yaw, roll), float)[:3, :3]; n = 20; a = np.arange(n) / n * 2 * math.pi; ring = np.stack([np.cos(a), 0 * a, np.sin(a)], 1); t = 0.11 * R; c = np.asarray(c, float); P = np.concatenate([ring * R + [0, t, 0], ring * R - [0, t, 0]]); I = np.array([x for k in range(n) for e in [(k + 1) % n] for x in ((k, e, n + e), (k, n + e, n + k))]); f = np.cross(P[I[:, 1]] - P[I[:, 0]], P[I[:, 2]] - P[I[:, 0]]); bad = (f * P[I].mean(1)).sum(1) < 0; I[bad] = I[bad][:, ::-1]
    side = mf.Mesh(P @ M.T + c, I, None, np.zeros((2 * n, 2))); side.recompute_normals(True); gild(coat, side, np.where(np.arange(2 * n) % 2, 0.66, 1.1)[:, None] * np.ones(3), False, 3.0); sol = [side.copy()]
    for s in (1, -1):
        V = np.concatenate([[[0, s * t, 0]], ring * R + [0, s * t, 0]]); J = np.array([(0, 1 + k, 1 + (k + 1) % n) for k in range(n)]); f = np.cross(V[J[0, 1]] - V[J[0, 0]], V[J[0, 2]] - V[J[0, 0]]); J = J[:, ::-1] if f[1] * s < 0 else J; uv = coat.uv(COIN, 0.25 + 0.249 * np.r_[0, np.cos(a)], 0.5 + 0.498 * np.r_[0, s * np.sin(a)]); m = mf.Mesh(V @ M.T + c, J, None, uv); m.recompute_normals(True); coat.B("mural", m, "#ffffff"); sol.append(m.copy())
    hard(coat, mf.concat(sol), coat.mat["paint"])


def round_floor(coat, x, y, z, R, turn=0.0):
    n = 28; a = np.arange(n) / n * 2 * math.pi; V = np.concatenate([[[x, y, z]], np.stack([x + R * np.cos(a), np.full(n, y), z + R * np.sin(a)], 1)]); J = np.array([(0, 1 + (k + 1) % n, 1 + k) for k in range(n)]); uv = coat.uv(COIN, 0.75 + 0.249 * np.r_[0, np.cos(a + turn)], 0.5 + 0.498 * np.r_[0, np.sin(a + turn)]); m = mf.Mesh(V, J, np.tile([0, 1.0, 0], (n + 1, 1)), uv); coat.B("mural", m, "#ffffff")


def medal(coat, c, nn, R, side=0.0):
    """A painted round on a wall: the coin (side 0) or the floor wheel (side 0.5), lit by its own gold."""
    n = 24; a = np.arange(n) / n * 2 * math.pi; M = ck.frame(c, nn); u, v = np.r_[0, np.cos(a)], np.r_[0, np.sin(a)]; V = np.asarray(c, float) + R * (np.outer(-u, M[:3, 0]) + np.outer(v, M[:3, 1])) + M[:3, 2] * 0.06; J = np.array([(0, 1 + k, 1 + (k + 1) % n) for k in range(n)]); J = J if np.cross(V[1] - V[0], V[2] - V[0]) @ M[:3, 2] > 0 else J[:, ::-1]; m = mf.Mesh(V, J, np.tile(M[:3, 2], (n + 1, 1)), coat.uv(COIN, 0.25 + side + 0.249 * u, 0.5 + 0.498 * v)); coat.B("wheel", m, "#ffffff")


def runner(coat, x, y, z, yaw, w, d):
    """A length of the snake that runs along every path."""
    a = math.radians(yaw); f, s = np.array([math.sin(a), 0, math.cos(a)]), np.array([math.cos(a), 0, -math.sin(a)]); c = np.array([x, y, z]); V = np.array([c - s * w / 2 - f * d / 2, c + s * w / 2 - f * d / 2, c + s * w / 2 + f * d / 2, c - s * w / 2 + f * d / 2]); J = np.array([(0, 2, 1), (0, 3, 2)]); J = J if np.cross(V[2] - V[0], V[1] - V[0])[1] > 0 else J[:, ::-1]; coat.B("mural", mf.Mesh(V, J, np.tile([0, 1.0, 0], (4, 1)), coat.uv(SNAKE, np.array([0, 0, 1, 1.0]), np.array([0, 1, 1, 0.0]))), "#ffffff")


def carpet(coat, x, y, z, yaw, w, d, cell):
    a = math.radians(yaw); f, s = np.array([math.sin(a), 0, math.cos(a)]), np.array([math.cos(a), 0, -math.sin(a)]); c = np.array([x, y, z]); V = np.array([c - s * w / 2 - f * d / 2, c + s * w / 2 - f * d / 2, c + s * w / 2 + f * d / 2, c - s * w / 2 + f * d / 2]); J = np.array([(0, 2, 1), (0, 3, 2)]); J = J if np.cross(V[2] - V[0], V[1] - V[0])[1] > 0 else J[:, ::-1]; coat.B("mural", mf.Mesh(V, J, np.tile([0, 1.0, 0], (4, 1)), coat.uv(cell, np.array([0, 1, 1, 0.0]), np.array([0, 0, 1, 1.0]))), "#ffffff")
    for t in np.linspace(-0.5, 0.5, int(w / 0.55)):
        for e in (-1, 1):
            p = c + s * w * t + f * e * d / 2; coat.B("cloth", mf.Mesh(np.array([p - s * 0.13, p + s * 0.13, p + f * e * 0.42]), np.array([(0, 1, 2)]), np.tile([0, 1.0, 0], (3, 1)), np.zeros((3, 2))), GOLD)


def banner(coat, x, y, z, facing, w, h, c, seed):
    """Velvet with a gold hem and a ragged end."""
    n = np.array(facing, float); s = np.cross([0, 1.0, 0], n); p = np.array([x, y, z]) + n * 0.12; coat.cloth(p - s * w / 2, p + s * w / 2, h, c, 1.4, 0.10, seed, 5, 6, 0.0, rows=[GOLD, c, c, c, c, c]); coat.rod(p - s * (w / 2 + 0.25), p + s * (w / 2 + 0.25), 0.09, GOLD, 4)
    for k in range(5):
        q0 = p - s * w / 2 + s * w * k / 5 - [0, h, 0]; coat.B("cloth", mf.Mesh(np.array([q0, q0 + s * w / 5, q0 + s * w / 10 - np.array([0, 0.16 * w + 0.4, 0])]), np.array([(0, 1, 2)]), None, np.zeros((3, 2))), GOLD if k % 2 else c)


def dress(G, coat, old):
    import stonewood_coat as sw
    s = G["s"]; lamps = []; TX, TZ, TOP = G["TX"], G["TZ"], G["TOP"]; GX, GZ = G["GX"], G["GZ"]; P = lambda c, f, w, h, cell, tint=1.12: coat.panel(c, f, w, h, cell, tint)  # noqa: E731
    lamp = lambda p, k=2.4, r_=11, c="#ffb04a": lamps.append((np.array(p, float), c, k, r_))  # noqa: E731
    starts = [np.array(p["position"], float) for p in s.ffa] + [np.array(p["position"], float) for v in s.teams.values() for p in v] + [np.array(s.warmup_pt["position"], float)]; loot = [np.array(p["position"], float) for p in s.caches]
    def clear(x, y, z, r_, need=6.3):
        """Far enough from every start and every crate."""
        return all(math.hypot(x - p[0], z - p[2]) > r_ + need for p in starts if abs(p[1] - y) < 5) and all(math.hypot(x - p[0], z - p[2]) > r_ + 2.7 for p in loot if abs(p[1] - y) < 5)
    # ---- floors: a round under every arrival, two rugs, a wheel in the middle of the terrace
    round_floor(coat, 0, 0.034, 0, 11.1); round_floor(coat, 24.5, 0.034, 2.0, 5.0, 1.0); round_floor(coat, -25.0, 0.034, -2.0, 4.6, 2.0); round_floor(coat, 128, 0.03, 0, 8.0, 0.4); round_floor(coat, 0, 0.034, 44, 11.4, 0.7); round_floor(coat, -10, -147.95, -52, 13.5, 0.2); round_floor(coat, 77, -89.93, -5.5, 14.0, 0.9)
    carpet(coat, 4.6, 0.03, -26.4, 180, 9.6, 4.8, SNAKE); carpet(coat, 36.4, 0.03, -4.6, 90, 6.4, 3.4, RATS); carpet(coat, -48.0, 0.03, 0, 270, 7.6, 12.0, MOTLEY); carpet(coat, -20.5, 0.03, -28.8, 20, 6.0, 3.0, MOTH); carpet(coat, 120.5, 0.03, -14.0, 250, 9.0, 4.5, TOAST); carpet(coat, 139.0, 0.03, 9.0, 235, 9.0, 4.5, HEART)
    for x, z, yaw, w, d in [(16.2 + 9.2 * k, 0.0, 90, 4.0, 9.2) for k in range(3)] + [(-17.6 - 8.2 * k, 0.0, 270, 4.0, 8.2) for k in range(2)] + [(0.0, 17.2, 0, 4.0, 7.4), (-3.0, -17.6, 180, 4.0, 8.0), (-3.0, -25.6, 180, 4.0, 8.0)]:
        runner(coat, x, 0.026, z, yaw, w, d)
    round_floor(coat, -13.2, 60.03, 44, 5.4, 0.5); round_floor(coat, 0, 110.03, 60.5, 5.8, 0.3); round_floor(coat, TX, TOP + 0.03, TZ, 4.5, 0.9); round_floor(coat, -13.5, 20.03, 57.5, 4.6, 0.2); round_floor(coat, GX, 96.03, GZ, 9.6, 0.1)
    # ---- the Drop: gold rounds on every wall between the piers, all the way up
    for i, ad in enumerate(range(-135, 136, 30)):
        for j, y in enumerate((15.5, 30, 45, 72, 87, 103, 119, 134)):
            if (i + j) % 2 and y != 15.5 or (abs(ad) < 40 and 100 < y < 122) or (ad < -40 and 28 < y < 66) or (-60 < ad < -30 and y < 25) or (y > 90 and ad in (-105, -135)) or (ad == -135 and y < 82) or (ad == -105 and 60 < y < 92):
                continue
            a = math.radians(ad); n_ = -np.array([math.sin(a), 0, math.cos(a)]); r0 = 22.40 if y < 90 else 23.50; c = np.array([0, y, 44.0]) - n_ * r0; gate = abs(ad) == 135; c = c - np.array([math.cos(a), 0, -math.sin(a)]) * np.sign(ad) * ((1.05 if y < 90 else 1.45) if gate else 0.0)   # the wall folds in beside the gate
            medal(coat, c, n_, (3.6 if y < 90 else 2.9) if gate else 4.1, 0.0 if (i + j) % 4 else 0.5)
    # ---- walls: the colonnades are chapels now
    P((-28.76, 2.75, -18.0), (1, 0, 0), 10.6, 5.2, PARADE); P((-28.76, 2.75, -11.6), (1, 0, 0), 2.4, 5.2, MOTLEY); P((-28.76, 2.75, -24.4), (1, 0, 0), 2.4, 5.2, MOTLEY); P((29.0, 2.75, 19.96), (0, 0, -1), 10.6, 5.2, TOAST); P((21.9, 2.75, 19.96), (0, 0, -1), 2.6, 5.2, MOTLEY); P((36.1, 2.75, 19.96), (0, 0, -1), 2.6, 5.2, MOTLEY)
    P((-20.6, 5.75, -18.0), (1, 0, 0), 0.0001, 0.0001, MOTLEY) if False else None
    P((TX, 11.0, TZ + 3.56), (0, 0, 1), 6.3, 12.0, HEART); P((TX - 3.56, 40, TZ), (-1, 0, 0), 0.01, 0.01, HEART) if False else None; P((TX + 3.56, 14.0, TZ), (1, 0, 0), 6.0, 9.0, MOTH)
    for y, a, b_ in ((-32, PARADE, SNAKE), (-62, MOTH, TOAST)):                                  # the chasm's walls: a gallery for falling past
        P((112.0 - 0.05, y, -4.5), (-1, 0, 0), 38, 19, a); P((42.05, y, -4.5), (1, 0, 0), 19, 19, b_) if y == -62 else P((42.05, y, -4.5), (1, 0, 0), 14, 14, MOTLEY)
    for sx in (-1, 1):                                                                         # the Drop's gate
        P((sx * 12.8, 10.5, 44 - 21.2 - 3.13), (0, 0, -1), 4.3, 17.0, MOTLEY); P((sx * 12.8, 34.0, 44 - 21.2 - 3.13), (0, 0, -1), 4.6, 9.2, HEART if sx < 0 else MOTH); banner(coat, sx * 12.8, 61.0, 44 - 21.2 - 3.1, (0, 0, -1), 4.4, 19.0, OX if sx < 0 else "#0f5b44", 5 + sx)
    for sz in (-1, 1):
        P((151.0 - 2.28, 13, sz * 8.5), (-1, 0, 0), 4.0, 9.0, MOTLEY); banner(coat, 151.0 - 2.35, 24.5, sz * 8.5, (-1, 0, 0), 3.6, 6.2, OX, 12 + sz)
    P((151.0 - 2.63, 27.3, 0), (-1, 0, 0), 6.4, 3.2, PARADE); P((151.0 - 2.63, 27.3, -7.6), (-1, 0, 0), 6.4, 3.2, RATS); P((151.0 - 2.63, 27.3, 7.6), (-1, 0, 0), 6.4, 3.2, SNAKE)
    # ---- the two chapels: candles, bones, amplifiers, velvet over the columns
    for k, (x, z, yaw) in enumerate(((-24.6, -9.95, 200), (-24.6, -26.0, 340), (20.6, 13.9, 45), (37.4, 13.9, 315))):
        lamp((x, 1.8, z), 3.2, 12)
    for x, z, n, R, sd in ((-20.4, -13.6, 9, 0.7, 1), (-20.4, -22.4, 9, 0.7, 2), (24.2, 11.6, 9, 0.7, 3), (33.8, 11.6, 9, 0.7, 4), (13.8, 8.9, 11, 0.9, 5), (-13.8, 8.9, 11, 0.9, 6), (-11.6, -12.8, 11, 0.9, 7), (39.5, 9.4, 7, 0.6, 8), (39.5, -9.6, 7, 0.6, 9), (-28.4, 9.0, 9, 0.7, 10), (-28.0, -7.2, 7, 0.6, 11), (15.6, -29.6, 11, 0.9, 12), (28.6, -29.9, 7, 0.6, 13), (115.5, 9.6, 9, 0.8, 14), (115.5, -9.6, 9, 0.8, 15), (146.0, 8.6, 11, 0.9, 16), (134.0, -29.4, 9, 0.8, 17), (149.0, -25.6, 9, 0.8, 18), (126.0, 18.6, 9, 0.8, 19), (-60.0, 3.2, 7, 0.5, 20), (-60.0, -3.2, 7, 0.5, 21), (-34.0, 3.4, 7, 0.5, 22), (8.6, 29.8, 9, 0.7, 23), (-14.6, 35.0, 11, 0.9, 24), (16.6, 46.0, 11, 0.9, 25)):
        t = candles(coat, x, 0.0, z, n, R, sd, clear(x, 0, z, R)); lamp(t + [0, 0.2, 0], 2.6, 9)
    for x, y, z, s_, yaw in ((-8.6, 0.0, -29.7, 1.5, 200), (16.8, 0.0, -21.6, 2.2, 300), (22.6, 0.0, -8.0, 1.6, 250), (-20.8, 0.0, 9.2, 2.4, 110), (12.6, 0.0, 15.6, 1.5, 190), (-15.5, 0.0, 19.0, 1.6, 170), (118.6, 0.0, 14.4, 2.4, 240), (132.6, 0.0, -20.0, 1.7, 310), (154.5, 0.0, 0.0, 3.0, 270), (15.2, 0.0, 34.0, 2.2, 240), (-19.4, 0, 47.4, 1.6, 90), (60.0, -85.35, -9.0, 2.2, 60), (93.0, -83.85, 10.0, 2.6, 250), (84.0, -90, -20.0, 5.0, 320)):
        for dx, dz in ((0, 0), (3, 0), (-3, 0), (0, 3), (0, -3), (3, 3), (-3, -3), (3, -3), (-3, 3), (5, 0), (0, 5), (-5, 0), (0, -5)):
            if clear(x + dx, y, z + dz, 0.6 * s_) and (y != 0 or not any(abs(x + dx - a) < c_ and abs(z + dz - b) < d_ for a, b, c_, d_ in ((27, 0, 17, 3.4), (-22, 0, 9, 3.4), (0, 17, 3.4, 6), (-3, -21, 3.4, 9), (-46, 0, 17, 3.4)))):
                skull(coat, x + dx, y - 0.05, z + dz, s_, yaw, solid=True); break
        else:
            print("  no room for the skull at", x, z)
    r = np.random.default_rng(8)
    for x, y, z, yaw in [(math.sin(math.radians(a)) * 19, 6.25, math.cos(math.radians(a)) * 19, a + 180) for a in (45, 135, 225, 315)] + [(-9.0, 1.27, 9.4, 200), (9.0, 1.27, 5.2, 160), (-60.6, 1.0, 4.6, 300), (-60.6, 1.0, -4.6, 240), (TX, TOP, TZ - 4.0, 0), (42.0, 1.0, 12.4, 90), (42.0, 1.0, -12.0, 90), (22.0, 6.52, 14.0, 180), (36.0, 6.52, 14.0, 200), (-23.0, 6.52, -11.0, 90), (-23.0, 6.52, -25.0, 60), (-9.0, 1.27, 4.2, 80), (112.0, 1.0, 14.6, 270), (112.0, 1.0, -14.2, 270)]:
        for k in range(int(r.integers(1, 4)) if y > 2 else 1):
            skull(coat, x + 0.75 * k * math.cos(yaw), y, z + 0.55 * k * math.sin(yaw), r.uniform(0.62, 0.95) * (1.5 if y > 5 else 1), yaw + r.uniform(-40, 40), (BONE, "#e9cf97", "#cfe3c4")[r.integers(3)])
    for x, z, yaw, sd in ((15.6, -7.6, 285, 1), (-15.2, 13.8, 140, 2), (-24.0, 5.8, 100, 3), (31.0, -13.6, 10, 4), (124.4, 14.4, 215, 5), (144.6, -18.8, 295, 6), (-8.6, 24.6, 170, 7)):
        for d_ in (0, 1.5, 3, 4.5, 6):                                                         # step back until nobody lands on it
            a = math.radians(yaw + 180); q_ = (x + d_ * math.sin(a), z + d_ * math.cos(a))
            if clear(q_[0], 0, q_[1], 1.2):
                sw.amp(coat, q_[0], -0.1, q_[1], yaw, sd, 2); break
        else:
            print("  no room for the amplifier at", x, z)
    # ---- strings of light: over the terrace, up the Drop, along the jetty and the rims
    top = [np.array([math.sin(math.radians(a)) * 19, 6.4, math.cos(math.radians(a)) * 19]) for a in (45, 135, 225, 315)]; c = ["#ffd75e", "#ffb347", EMERALD]
    for a, b_ in ((top[0], top[1]), (top[1], top[2]), (top[2], top[3]), (top[3], top[0]), (top[0], (12.8, 22.0, 19.9)), (top[3], (-12.8, 22.0, 19.9)), (top[1], (TX - 3.6, 20, TZ + 3.6)), (top[2], (-21.0, 6.4, -18)), ((12.8, 26, 19.8), (-12.8, 26, 19.8)), ((-31, 1.2, 4.6), (-60, 1.2, 4.6)), ((-31, 1.2, -4.6), (-60, 1.2, -4.6)), ((TX + 3.5, 40, TZ + 3.6), (42, 1.3, 9))):
        coat.bulbs(a, b_, 0.10 * float(np.linalg.norm(np.subtract(a, b_))) if np.ndim(a) and a[1] != 1.2 else 0.15, c, 2.2, 0.15)
    t = np.linspace(0, 1, 170); an = np.radians(168 - 1500 * t); keep = np.abs(((np.degrees(an) + 180) % 360) - 180) < 150; H = 4 + 142 * t
    for k in np.nonzero(keep)[0]:
        p = np.array([20.9 * math.sin(an[k]), H[k], 44 + 20.9 * math.cos(an[k])]); coat.bead(p, 0.20, c[k % 3], 0.28)
        if k % 9 == 0:
            lamp(p * [0.94, 1, 1] + [0, 0, (44 - p[2]) * 0.06], 5.0, 20, "#ffb347" if k % 2 else "#4fe0a8")
    for y in (-20, -48, -78, -108, -136):                                                      # hoops of light down the Well
        a = np.radians(np.arange(0, 360, 12)); [coat.bead([WX + 17.8 * math.sin(v), y, WZ + 17.8 * math.cos(v)], 0.22, EMERALD if y % 4 else GOLD) for v in a]; lamp((WX, y, WZ), 5.0, 26, "#ffb347" if y % 4 == 0 else "#5fe8b4")
    for y, z in ((-88, -4), (-60, 14), (-60, -24)):
        lamp((77, y, z), 7.0, 40, "#5fe8b4")
    # ---- velvet and iron on the tall faces
    for x, y, z, f, w, h, col in ((TX, 62, TZ + 3.7, (0, 0, 1), 2.5, 34, OX), (-29.0, 6.3, -13.0, (1, 0, 0), 0, 0, OX), (-13.0, 0, 0, (0, 0, 1), 0, 0, OX)):
        if w:
            banner(coat, x, y, z + 0.35, f, w, h, col, int(y))
    return lamps


def air(coat, G, old):
    TX, TZ = G["TX"], G["TZ"]; team = [(np.array(p["position"]), p["yaw"]) for v in G["s"].teams.values() for p in v]; groups = [team[:len(team) // 2], team[len(team) // 2:]]
    for i, (x, y, z, R, pitch, roll) in enumerate(((-50, 26, 38, 5.0, 18, 8), (-54, 44, -30, 5.4, -14, 12), (-44, 70, 14, 5.0, 80, 0), (-40, 104, -26, 6.0, 10, -12), (16, 38, -46, 5.0, 74, 14), (30, 30, 36, 0, 0, 0), (62, 24, 30, 5.6, -12, 10), (86, 44, 48, 6.2, 16, -8), (74, 70, 6, 5.4, 82, 10), (102, 26, 46, 5.0, 12, 14), (134, 34, 40, 5.6, -10, -14), (148, 58, -44, 6.0, 14, 10), (112, 66, -58, 5.4, 70, 20), (70, 50, -62, 5.8, -14, 8), (54, 104, 40, 6.2, 12, 12), (4, 74, 2, 5.6, 14, -10), (118, 100, 8, 6.0, -12, 8), (14, 120, -36, 6.4, 78, 0), (-52, 128, 52, 6.0, 10, 10), (92, 12, -66, 5.0, 16, 6))):
        if R:
            y = ck.shy(x, z, y, R * 0.7, groups, old, 18.0); coin(coat, (x, y, z), R, 37.0 * i, pitch, roll)
    coat.line("PALLBEARERS", [(-58, 10, 12), (-52, 16, -22), (-42, 24, -52), (-26, 31, -71), (-8, 33, -74.5), (12, 34, -72), (34, 40, -62), (58, 48, -44), (86, 52, -26), (116, 48, -8), (138, 40, 16), (146, 34, 42), (124, 32, 60), (92, 34, 62), (64, 38, 50)], EMERALD, R=4.6, every=30, dart=7)
    coat.line("LAST CALL", [(WX, -128, WZ), (WX, -90, WZ), (WX, -50, WZ), (WX, -10, WZ), (WX, 24, WZ + 2), (WX + 6, 58, WZ + 14), (WX + 20, 92, WZ + 30), (24, 126, -4), (22, 156, 18), (6, 172, 38), (-22, 166, 50), (-50, 140, 40), (-58, 104, 8), (-50, 72, -20)], GOLD, R=4.8, every=30, dart=7)
    coat.line("THE LONG WAY HOME", [(TX + 16, 74, TZ + 4), (70, 62, -8), (92, 44, 8), (104, 26, 22), (88, 12, 34), (60, 10, 40), (44, 14, 28), (24, 17, 7), (0, 18, -6), (-24, 20, 6), (-48, 24, 24), (-56, 34, 46)], "#ffffff", R=4.4, every=28, dart=7)


def sea(coat, mat):
    """The cloud everything stands in, seen from every edge. It hides the feet of the city."""
    r = np.array([0, 60, 110, 170, 250, 360, 520, 760, 1100, 1500.0]); n = 36; a = np.arange(n) / n * 2 * math.pi; P = [[20.0, -174.0, 0.0]]; C = [np.ones(3)]
    for R in r[1:]:
        for b in a:
            x, z = 20 + R * math.sin(b), R * math.cos(b); P.append([x, -174 + 9 * float(nz.fbm2(np.array([x / 130]), np.array([z / 130]), 2, seed=4)[0]), z]); C.append(np.ones(3) * (0.86 + 0.2 * float(nz.fbm2(np.array([x / 210]), np.array([z / 210]), 2, seed=5)[0])))
    I = [(0, 1 + k, 1 + (k + 1) % n) for k in range(n)] + [t for i in range(len(r) - 2) for k in range(n) for A, B in [(1 + i * n + k, 1 + i * n + (k + 1) % n)] for t in ((A, A + n, B + n), (A, B + n, B))]; P, I = np.array(P), np.array(I); f = np.cross(P[I[:, 1]] - P[I[:, 0]], P[I[:, 2]] - P[I[:, 0]]); bad = f[:, 1] < 0; I[bad] = I[bad][:, ::-1]
    m = mf.Mesh(P, I, None, P[:, [0, 2]] / 420.0); m.recompute_normals(True); m.C[:, :3] = np.float32(np.array(C)); coat.s.add(m, mat, collide=None, shadows=False, hung=True)


def env(s):
    e = s.env; e.sun(azimuth=SUN_AZ, elevation=SUN_EL, color="#fff0c8", intensity=1.12, shadows=True, shadowStrength=.72); e.sky(mode="panorama", panorama="sky/shaft-leaf.jpg", sunGlow=0.0, energy=1.0); e.ambient(sky="#d8c48e", equator="#a9a07c", ground="#7a5a30", intensity=1.0); e.fog(density=0.0016, color=FOG); e.reflections(1.0); e.data["reflections"]["probe"] = [0, 60, -10]; e.light_pool(6, 70)


def finish(G, look, install):
    import json
    import sys
    import time
    from mapforge.mapdata import MapData
    t0 = time.time(); s = G["s"]; env(s); old = MapData(os.path.join(ck.LANE, "shaft", "backup", "forge-shaft.20261222_2000")).collision_bvh(); cards, cloud = materials(); coat = ck.Coat(s, mural=cards, mural_cells=(2, 4)); coat.mat["leaf"] = G["stone_smooth"]; coat.mat["bone"] = coat.mat["paint"]; coat.mat["wheel"] = coat.mat["mural"]
    king(coat); horns(coat); lamps = dress(G, coat, old); air(coat, G, old)
    if os.environ.get("COAT_COUNT"):
        print(sorted(((v, k) for k, v in coat.count.items()), reverse=True)[:30]); print(sorted(((i.mesh.nt, s.mats[i.mat].name) for i in s.items if i.visible), reverse=True)[:30]); print({k: sum(m.nt for m in v) for k, v in coat.parts.items()}); return
    coat.flush(("paint", "cloth", "mural", "leaf")); s.bake_ao(rays=12, radius=4.0, strength=.45, floor=.70); ck.bake_lamps(s, [i for i in s.items if i.visible], lamps, top=2.4); sea(coat, cloud); coat.flush(("bone", "wheel", "glow", "air")); ck.pack(s)
    sky = os.path.join(ck.HERE, "build", "shaft", "sky-%s.jpg" % ck.source_hash(paint_sky, scales)); os.makedirs(os.path.join(os.path.dirname(sky), "forge-shaft", "sky"), exist_ok=True)
    if not os.path.exists(sky):
        paint_sky(sky)
    out, errors = ck.finish(s, "shaft", sky, boost=1.4, cell=-1); print("built in %.0f s" % (time.time() - t0))
    for p_ in ck.clearance(coat):
        print("  CLEARANCE", p_)
    for row in ck.line_check(coat, MapData(out).collision_bvh()):
        print(" ", row)
    if look:
        ck.previews(out, json.load(open(os.path.join(ck.HERE, "shaft_shots.json"))), os.path.join(ck.LANE, "shaft", "look"), W=960, H=540)
    if "--check" in sys.argv:
        s.check(out=os.path.join(ck.LANE, "shaft", "check"))
    if install and not errors:
        ck.install(out, "shaft")


if __name__ == "__main__":
    import sys
    if sys.argv[1] == "sky":
        paint_sky(sys.argv[2])
    elif sys.argv[1] == "cards":
        Image.fromarray((_cards()["albedo"] * 255).astype(np.uint8)).resize((1024, 1024)).save(sys.argv[2])
    else:
        W = Image.new("RGB", (1536, 1024))
        for i_, f_ in enumerate(STONES.values()):
            W.paste(Image.fromarray((f_()["albedo"] * 255).astype(np.uint8)).resize((512, 512)), ((i_ % 3) * 512, (i_ // 3) * 512))
        W.save(sys.argv[2])
