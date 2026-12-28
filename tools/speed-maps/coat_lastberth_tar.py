"""LAST BERTH's ground: pictures that grow out of the tar (real silhouettes on ink splashes, no rectangles), kraken arms printed across
the yard from the wreck to every start, and sand cut in lino.

    python3 coat_lastberth_tar.py <sheet.png> <sand.png>     # look at the art without building the map

Atlas (cutout, 2048 x 1024): four pictures of 1024 x 384 (laid long, like road markings), then an endless strip of arm, 2048 x 256, 24 m long and 3 m wide.
"""
import math

import numpy as np
from PIL import Image

import coatkit as ck
from coat_lastberth_art import BLOOD, BONE, CYAN, EMBER, GOLD, INK, RED, WINE, cut
from coat_quarry_art import disc, q
from coatkit import Brush, nz, rgb, smooth, tg

WIDE, HIGH, ROW = 2048, 1024, 384
TEAL, DARKTEAL = "#1b7f86", "#0d3a48"


# ------------------------------------------------------------------------------------------------ marks
def splash(b, cx, cy, rx, ry, col, seed, spikes=16, reach=0.42, drops=26, box=(0.012, 0.012, 0.988, 0.488)):
    """A bucket of paint thrown at the ground: a wobbly body, fingers that end in drops, spatter further out. Never touches the cell's edge."""
    r = np.random.default_rng(seed); t = np.linspace(0, 2 * math.pi, 420, endpoint=False); k = 1 + 0.07 * np.sin(3 * t + r.uniform(0, 6)) + 0.05 * np.sin(7 * t + r.uniform(0, 6)) + 0.025 * np.sin(17 * t + r.uniform(0, 6)); ends = []
    for a in np.sort(r.uniform(0, 2 * math.pi, spikes)):
        h, w = r.uniform(0.12, reach), r.uniform(0.028, 0.060); d = np.abs((t - a + math.pi) % (2 * math.pi) - math.pi); k += h * np.exp(-(d / w) ** 1.3); ends.append((a, 1 + h * 1.02))
    P = lambda a, s: (float(np.clip(cx + rx * s * math.cos(a), box[0] + 0.012, box[2] - 0.012)), float(np.clip(cy + ry * s * math.sin(a), box[1] + 0.012, box[3] - 0.012)))  # noqa: E731
    b.poly(q([P(a, s) for a, s in zip(t, k)]), col)
    for a, s in ends:
        x, y = P(a, s); disc(b, x, y, r.uniform(0.006, 0.0115), col)
    for _ in range(drops):
        a = r.uniform(0, 2 * math.pi); x, y = P(a, r.uniform(1.12, 1.55)); disc(b, x, y, r.choice([0.0035, 0.005, 0.008]), col)


def arm(b, pts, w0, w1, col, suck, ink=0.010, side=1, hatch=None):
    """A tapering arm with suckers along one edge (as in the murals, rounder)."""
    p = np.array(ck.spline([(x, y, 0) for x, y in pts], 0.008))[:, :2]; t = np.linspace(0, 1, len(p)); tan = np.gradient(p, axis=0); tan /= np.maximum(np.linalg.norm(tan, axis=1, keepdims=True), 1e-9); nn = np.stack([-tan[:, 1], tan[:, 0]], 1) * side; W = w0 + (w1 - w0) * t ** 0.85
    for extra, c in ((ink, INK), (0, col)):
        for i in range(len(p) - 1):                                          # quads and discs: a coil that crosses itself stays whole
            a, z = W[i] + extra, W[i + 1] + extra; b.poly(q([p[i] + nn[i] * a, p[i + 1] + nn[i + 1] * z, p[i + 1] - nn[i + 1] * z, p[i] - nn[i] * a]), c)
        for i in range(0, len(p), 3):
            disc(b, *p[i], W[i] + extra, c)
        disc(b, *p[-1], W[-1] + extra, c)
    if hatch:
        for i in range(2, len(p) - 2, 3):
            b.line(q([p[i] - nn[i] * W[i] * 0.95, p[i + 1] - nn[i + 1] * W[i] * (0.38 + 0.18 * (i % 2))]), hatch, 0.0042)
    k = 0.0
    for i in range(2, len(p) - 1):
        k += np.linalg.norm(p[i] - p[i - 1])
        if k > W[i] * 0.92:
            k = 0.0; c = p[i] + nn[i] * W[i] * 0.46; disc(b, *c, W[i] * 0.42, INK); disc(b, *c, W[i] * 0.34, suck); disc(b, *c, W[i] * 0.15, INK)


# ------------------------------------------------------------------------------------------------ four pictures (y in widths, 0..0.5)
def p_lantern(w, h, back):
    """Something with a lamp, swimming in its own ink."""
    b = Brush(w, h, back); splash(b, 0.57, 0.255, 0.345, 0.185, INK, 3, 18, 0.40)
    for k in range(22):                                                      # light, cut in wedges
        a = 2 * math.pi * k / 22 + 0.1; r0, r1, d = 0.080, 0.150 if k % 2 else 0.112, 0.062; b.poly(q([(0.165 + r0 * math.cos(a - d), 0.20 + r0 * math.sin(a - d)), (0.165 + r1 * math.cos(a), 0.20 + r1 * math.sin(a)), (0.165 + r0 * math.cos(a + d), 0.20 + r0 * math.sin(a + d))]), CYAN if k % 2 else TEAL)
    b.poly(b.round(q([(0.83, 0.25), (0.90, 0.17), (0.975, 0.085), (0.945, 0.25), (0.975, 0.425), (0.90, 0.335)])), RED, INK, 0.010); b.poly(q([(0.86, 0.25), (0.945, 0.145), (0.918, 0.25), (0.945, 0.365)]), WINE)
    b.poly(b.round(q([(0.27, 0.23), (0.40, 0.09), (0.60, 0.05), (0.78, 0.12), (0.88, 0.25), (0.78, 0.39), (0.60, 0.465), (0.38, 0.46), (0.25, 0.39), (0.40, 0.31)])), RED, INK, 0.012); inside = lambda x, y: ((x - 0.60) / 0.27) ** 2 + ((y / 2 - 0.255) / 0.185) ** 2 < 1  # noqa: E731
    cut(b, lambda x, y: (0.25 + 0.75 * smooth(0.45, 0.95, y)) * inside(x, y), WINE, 0.017, -8, seed=3); b.poly(q([(0.27, 0.235), (0.47, 0.235), (0.575, 0.30), (0.45, 0.375), (0.27, 0.385), (0.40, 0.31)]), "#05040a")
    for k in range(6):
        x = 0.272 + 0.043 * k; b.poly(q([(x, 0.222), (x + 0.036, 0.230), (x + 0.016, 0.306 + 0.02 * (k % 2))]), BONE, INK, 0.004); b.poly(q([(x + 0.006, 0.394), (x + 0.040, 0.386), (x + 0.022, 0.318 - 0.015 * (k % 2))]), BONE, INK, 0.004)
    disc(b, 0.515, 0.155, 0.052, BONE, INK, 0.010); disc(b, 0.500, 0.160, 0.022, INK); b.line(q([(0.45, 0.085), (0.585, 0.135)]), INK, 0.016); an = [(0.47, 0.085), (0.37, 0.022), (0.23, 0.045), (0.175, 0.14)]; b.line(q(an), INK, 0.024); b.line(q(an), RED, 0.012)
    disc(b, 0.165, 0.20, 0.066, INK); disc(b, 0.165, 0.20, 0.056, CYAN); disc(b, 0.165, 0.20, 0.031, "#eafffb"); return b


def p_maw(w, h, back):
    """The yard opens its mouth. Something down there has eyes."""
    b = Brush(w, h, back); r = np.random.default_rng(8); t = np.linspace(0, 2 * math.pi, 46, endpoint=False)
    for a in np.r_[r.uniform(-0.5, 0.5, 4), r.uniform(2.65, 3.65, 4), r.uniform(0.9, 2.2, 5), r.uniform(4.0, 5.4, 5)]:       # cracks run away from it
        p = np.array([0.5 + 0.40 * math.cos(a), 0.25 + 0.155 * math.sin(a)]); d = np.array([math.cos(a), math.sin(a) * 0.7]); d /= np.linalg.norm(d); L = [p]
        for k in range(5):
            d2 = d + r.normal(0, 0.45, 2); L.append(np.clip(L[-1] + d2 / np.linalg.norm(d2) * r.uniform(0.020, 0.034), 0.015, (0.985, 0.485)))
        L = np.array(L); n = np.stack([-np.gradient(L[:, 1]), np.gradient(L[:, 0])], 1); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9); W = np.linspace(0.015, 0.001, len(L))[:, None]; b.poly(q(np.concatenate([L + n * W, (L - n * W)[::-1]])), INK)
    ring = lambda rx, ry, j, s: [(0.5 + rx * math.cos(a) * (1 + j * z), 0.25 + ry * math.sin(a) * (1 + 1.4 * j * z)) for a, z in zip(t, np.random.default_rng(s).uniform(-1, 1, len(t)))]  # noqa: E731
    b.poly(q(ring(0.445, 0.205, 0.045, 1)), INK); b.poly(q(ring(0.428, 0.190, 0.040, 1)), RED); b.poly(q(ring(0.392, 0.158, 0.030, 2)), BLOOD); b.poly(q(ring(0.355, 0.126, 0.018, 3)), INK)
    for k in range(26):                                                      # gum cuts
        a = 2 * math.pi * (k + 0.5) / 26; b.line(q([(0.5 + 0.415 * math.cos(a), 0.25 + 0.180 * math.sin(a)), (0.5 + 0.385 * math.cos(a), 0.25 + 0.155 * math.sin(a))]), INK, 0.004)
    for s in (-1, 1):
        for k in range(11):                                                  # teeth all the way round, long in the middle
            u = (k - 5 + (0.5 if s > 0 else 0.0)) / 5.6; a = math.acos(max(-1, min(1, u))); x, y = 0.5 + 0.372 * u, 0.25 + s * 0.142 * math.sin(a); L = (0.040 + 0.060 * math.sin(a)) * (0.80 if (k + (s > 0)) % 2 else 1.0); b.poly(q([(x - 0.031, y), (x + 0.031, y), (x + 0.010 * (1 if k % 2 else -1), y - s * L)]), BONE, INK, 0.007)
    for s in (-1, 1):
        disc(b, 0.5 + s * 0.085, 0.250, 0.022, GOLD, INK, 0.004); disc(b, 0.5 + s * 0.085, 0.250, 0.008, INK)
    return b


def p_eye(w, h, back):
    """The tar looks back. A slit that lies flat, like every squid's."""
    b = Brush(w, h, back); splash(b, 0.5, 0.25, 0.375, 0.180, INK, 12, 22, 0.24, 30); L = lambda k, dy=0.0: b.round(q([(0.5 - 0.425 * k, 0.262 + dy), (0.5 - 0.24 * k, 0.25 - 0.150 * k + dy), (0.5, 0.25 - 0.195 * k + dy), (0.5 + 0.24 * k, 0.25 - 0.150 * k + dy), (0.5 + 0.425 * k, 0.238 + dy), (0.5 + 0.24 * k, 0.25 + 0.145 * k + dy), (0.5, 0.25 + 0.185 * k + dy), (0.5 - 0.24 * k, 0.25 + 0.145 * k + dy)]))  # noqa: E731
    b.poly(L(1.0), TEAL, INK, 0.012); b.poly(L(0.80), DARKTEAL, INK, 0.006); b.poly(L(0.72), BONE, INK, 0.012); r = np.random.default_rng(9)
    for k in range(15):                                                      # suckers round the lid
        a = 2 * math.pi * (k + 0.5) / 15; x, y = 0.5 + 0.348 * math.cos(a) * (1 - 0.06 * abs(math.sin(a))), 0.25 + 0.166 * math.sin(a); disc(b, x, y, 0.0175, INK); disc(b, x, y, 0.0140, CYAN); disc(b, x, y, 0.0060, INK)
    for s in (-1, 1):
        for k in range(7):                                                   # it has not slept
            y = 0.25 + 0.022 * (k - 3); x = 0.5 + s * (0.292 - 0.006 * (k - 3) ** 2); m = 0.5 + s * 0.235; b.line(q([(x, y), (m, y + r.uniform(-0.012, 0.012)), (0.5 + s * r.uniform(0.165, 0.195), 0.25 + 0.016 * (k - 3) + r.uniform(-0.01, 0.01))]), BLOOD, 0.0052)
    disc(b, 0.5, 0.25, 0.146, INK, ry=0.118); disc(b, 0.5, 0.25, 0.134, GOLD, ry=0.107)
    for k in range(30):
        a = 2 * math.pi * k / 30; d = 0.075; b.poly(q([(0.5 + 0.132 * math.cos(a - d), 0.25 + 0.105 * math.sin(a - d)), (0.5 + 0.132 * math.cos(a + d), 0.25 + 0.105 * math.sin(a + d)), (0.5 + 0.075 * math.cos(a), 0.25 + 0.060 * math.sin(a))]), RED if k % 2 else EMBER)
    b.poly(b.round(q([(0.398, 0.25), (0.43, 0.216), (0.5, 0.228), (0.57, 0.216), (0.602, 0.25), (0.57, 0.284), (0.5, 0.272), (0.43, 0.284)])), INK); disc(b, 0.440, 0.205, 0.017, "#ffffff"); return b


def p_coil(w, h, back):
    """It found somebody."""
    b = Brush(w, h, back); splash(b, 0.5, 0.25, 0.33, 0.190, INK, 47, 18, 0.34); t = np.linspace(0, 1, 40); a = 0.55 + t * 3.75 * math.pi; R = 0.345 * (1 - t) ** 0.9 + 0.105
    arm(b, [(0.875, 0.415), (0.845, 0.395)] + [(0.5 + rr * 1.12 * math.cos(z), 0.245 + rr * 0.44 * math.sin(z)) for rr, z in zip(R, a)], 0.047, 0.012, TEAL, CYAN, 0.010, -1, DARKTEAL); splash(b, 0.905, 0.425, 0.050, 0.036, INK, 52, 9, 0.45, 8)          # it comes up out of the ink
    b.poly(b.round(q([(0.425, 0.20), (0.45, 0.145), (0.50, 0.128), (0.55, 0.145), (0.575, 0.20), (0.565, 0.255), (0.545, 0.275), (0.545, 0.315), (0.455, 0.315), (0.455, 0.275), (0.435, 0.255)])), BONE, INK, 0.012)
    for s in (-1, 1):
        disc(b, 0.5 + s * 0.034, 0.215, 0.024, INK); disc(b, 0.5 + s * 0.034, 0.217, 0.008, RED)
    b.poly(q([(0.5, 0.243), (0.512, 0.264), (0.488, 0.264)]), INK)
    for i in range(5):
        b.line(q([(0.468 + 0.016 * i, 0.283), (0.468 + 0.016 * i, 0.312)]), INK, 0.004)
    return b


def strip(w, h, back):
    """The arm without end: suckers below, cut shading above, ink on both sides (x repeats)."""
    b = Brush(w, h, back); x = np.linspace(-0.1, 1.1, 700); k = 2 * math.pi; f = 0.25; y = lambda v: v * f                     # noqa: E731  (v in cell heights, y in widths)
    top, bot = 0.165 + 0.014 * np.sin(3 * k * x) + 0.010 * np.sin(8 * k * x + 1), 0.835 + 0.014 * np.sin(4 * k * x + 2) + 0.010 * np.sin(9 * k * x)
    P = lambda a, c: [(u, v) for u, v in zip(x, a)] + [(u, v) for u, v in zip(x[::-1], c[::-1])]                                # noqa: E731
    b.poly(P(top - 0.075, bot + 0.075), INK); r = np.random.default_rng(5)
    for _ in range(46):                                                      # ink that ran and dripped
        u, s = r.uniform(0, 1), r.choice([-1, 1]); L = r.uniform(0.012, 0.050)
        for o in (-1, 0, 1):
            v = (0.090 if s < 0 else 0.910); b.line([(u + o, v), (u + o + 0.004, v + s * L)], INK, r.uniform(0.004, 0.009)); disc(b, u + o + 0.004, y(v + s * L), 0.0050, INK)
    b.poly(P(top, bot), TEAL); b.poly(P(top, top * 0 + 0.44 + 0.02 * np.sin(5 * k * x)), DARKTEAL)
    for i in range(-3, 75):                                                  # knife cuts from the dark back into the belly
        u = i / 72; L = 0.10 + 0.085 * math.sin(k * 3 * u) + 0.05 * (i % 2); b.poly([(u, 0.42), (u + 0.0085, 0.42), (u + 0.020, 0.45 + L)], DARKTEAL); b.poly([(u + 0.004, 0.20), (u + 0.0085, 0.20), (u + 0.014, 0.24 + L * 0.8)], TEAL)
    for i in range(-1, 11):
        u = (i + 0.5) / 10; z = 0.0365 if i % 2 else 0.0315; c = y(0.665); disc(b, u, c, z, INK); disc(b, u, c, z * 0.84, CYAN if i % 5 == 0 else "#7fd9cf"); disc(b, u, c, z * 0.52, INK); disc(b, u, c, z * 0.30, TEAL)
    return b


# ------------------------------------------------------------------------------------------------ years on the ground
def cutout(fn, w, h, seed, loop=False, chips=-1.6):
    """Paint, hole and wear. Painted on black and on white (the difference is the hole), chipped, sprayed at the rim, color bled outward."""
    d, l = (fn(w, h, c).array() for c in ("#000000", "#ffffff")); al = np.clip(1 - (l - d).mean(-1), 0, 1); y, x = np.mgrid[0:h, 0:w] / float(h); W = int(round(w / h)); per = (lambda f: f * W) if loop else (lambda f: None); sm = lambda v, n: np.stack([_box(v[..., k], n, loop) for k in range(3)], -1) if v.ndim == 3 else _box(v, n, loop)  # noqa: E731
    P, A = d.copy(), al.copy()
    for n in (3, 7, 15, 31):
        m = A < 0.35; P2, A2 = sm(P, n), sm(A, n); P = np.where(m[..., None], P2, P); A = np.where(m, A2, A)
    col = P / np.maximum(A, 1e-3)[..., None]
    n1, n2 = nz.fbm2(x * 7, y * 7, 5, seed=seed, period=per(7)), nz.fbm2(x * 34, y * 34, 3, seed=seed + 1, period=per(34)); n3 = nz.fbm2(x * 3, y * 3, 3, seed=seed + 2, period=per(3))
    soft = sm(al, 13); speck = np.random.default_rng(seed).random((h // 3 + 1, w // 3 + 1)).repeat(3, 0).repeat(3, 1)[:h, :w]; dust = (speck < 0.50 * smooth(0.02, 0.5, soft) * smooth(-0.35, 0.25, n1)) & (al < 0.5)          # overspray
    k = al * (1 - smooth(0.50 - 0.22 * chips, 0.55 - 0.22 * chips, n1 + 0.45 * n2)); k = np.maximum(k, dust * 0.9); lum = col @ np.array([0.3, 0.59, 0.11])
    a = col * 1.04 - lum[..., None] * 0.04; a = a * 1.06                         # sand trodden into it
    a = np.where((sm(k, 25) < 1e-6)[..., None], rgb(INK), np.round(np.clip(a, 0, 1) * 85) / 85); return np.concatenate([a, np.clip(k, 0, 1)[..., None]], -1)          # what nobody sees costs nothing in the file


def _box(v, n, loop):
    """Mean over n x n pixels."""
    r = n // 2
    for ax in (0, 1):
        q0 = np.pad(v, [(r + 1, r) if i == ax else (0, 0) for i in (0, 1)], "wrap" if loop and ax else "edge").cumsum(ax); v = (np.take(q0, np.arange(n, q0.shape[ax]), ax) - np.take(q0, np.arange(0, q0.shape[ax] - n), ax)) / n
    return v


PICS = (p_maw, p_eye, p_coil, p_lantern)


def atlas():
    out = np.zeros((HIGH, WIDE, 4)); fit = lambda a, w, h: np.stack([np.asarray(Image.fromarray(a[..., k].astype(np.float32)).resize((w, h), Image.LANCZOS)) for k in range(4)], -1).clip(0, 1)  # noqa: E731
    for i, fn in enumerate(PICS):
        r, c = divmod(i, 2); out[r * ROW:r * ROW + ROW, c * 1024:c * 1024 + 1024] = fit(cutout(fn, 1024, 512, 70 + 7 * i), 1024, ROW)
    for i in (0, 1):
        out[2 * ROW:, i * 1024:i * 1024 + 1024] = fit(cutout(strip, 2048, 512, 131 + 9 * i, True, -1.6), 1024, 256)
    return out


def material(mf):
    def gen(size=0, seed=0, rev="", **_):
        a = atlas(); one = np.ones((HIGH, WIDE)); return dict(albedo=a[..., :3], height=one * 0.5, rough=one * 0.82, metal=one * 0, ao=one, alpha=a[..., 3])
    tg.GENERATORS["lb_tar"] = gen
    return mf.Material("coat_tar_decal", gen="lb_tar", params=dict(rev=ck.source_hash(splash, arm, strip, cutout, _box, atlas, disc, cut, *PICS)), tile=1.0, size=WIDE, roughness=0.85, metallic=0.0, normal=0.0, transparency="cutout", alpha_cutoff=0.45, emission_map=False, jpg=False)


# ------------------------------------------------------------------------------------------------ sand
def _tidal(size=1024, seed=0, rev="", light="#776d9e", dark="#584e8c", **_):
    """12 m of beach as a lino print: ripples whose line swells and dies, a light cut beside every dark one, things the tide forgot."""
    X, Y = nz.grid(size); w1, w2 = nz.tile_fbm(size, 2, 3, seed=5), nz.tile_fbm(size, 5, 3, seed=6); ph = Y * 11 + 0.95 * w1 + 0.30 * w2 + 0.35 * np.sin(2 * math.pi * X); n = nz.tile_fbm(size, 3, 4, seed=9); g = nz.tile_fbm(size, 90, 2, seed=2)
    tone = np.clip(0.30 + 0.62 * n, 0.0, 0.62); d = np.abs(ph - np.round(ph)) * 2; px = size / 11 / 2; line = np.clip((tone - d) * px / 1.6 + 0.5, 0, 1) * (tone > 0.02); e = ph - 0.5 * tone - 0.10; d2 = np.abs(e - np.round(e)) * 2; hi = np.clip((0.40 * tone - d2) * px / 1.6 + 0.5, 0, 1) * (tone > 0.10)
    a = np.ones((size, size, 3)) * rgb(light); a = a * (1 + 0.10 * w1 + 0.05 * g)[..., None]; a = a * (1 - line[..., None]) + rgb(dark) * line[..., None]; a = a * (1 - 0.75 * hi[..., None]) + rgb("#9084b6") * 0.75 * hi[..., None]
    b = Brush(size, size, "#000000"); r = np.random.default_rng(4); K = 1 / 12.0                                                    # in meters
    for cx, cy, an, s in ((3.0, 2.6, 0.5, 1.0), (9.2, 7.9, 2.5, 0.85)):                                                             # what is left of a fish
        c_, s_ = math.cos(an), math.sin(an); T = lambda u, v: ((cx + s * (u * c_ - v * s_)) * K, (cy + s * (u * s_ + v * c_)) * K)  # noqa: E731,B023
        b.line([T(-0.9, 0), T(0.9, 0)], "#ffffff", 0.10 * K * s); b.poly([T(-1.45, 0), T(-0.95, -0.34), T(-0.72, 0), T(-0.95, 0.34)], "#ffffff"); b.disc(*T(-1.08, -0.06), 0.075 * K * s, "#000000"); b.poly([T(0.85, 0), T(1.35, -0.42), T(1.18, 0), T(1.35, 0.42)], "#ffffff")
        for k in range(6):
            u = -0.52 + 0.24 * k; z = 0.42 - 0.050 * k; b.line([T(u + 0.14, -z), T(u, 0), T(u + 0.14, z)], "#ffffff", 0.075 * K * s)
    for k in range(9):                                                                                                              # an arm lay here and pulled itself away
        t = k / 8.0; z = 0.46 * (1 - 0.72 * t); b.disc((5.2 + 3.6 * t) * K, (4.9 - 2.6 * math.sin(t * 2.4)) * K, z * K, "#000000", "#ffffff", 0.085 * K * (1.2 - 0.6 * t)); b.disc((5.2 + 3.6 * t) * K, (4.9 - 2.6 * math.sin(t * 2.4)) * K, 0.35 * z * K, "#ffffff")
    for cx, cy, rr in ((1.6, 9.4, 0.52), (6.3, 10.3, 0.40), (10.7, 1.5, 0.44)):                                                       # shells
        for k in range(7):
            v = math.pi * (0.10 + 0.8 * k / 6); b.line([(cx * K, cy * K), ((cx + rr * math.cos(v)) * K, (cy - rr * math.sin(v)) * K)], "#ffffff", 0.07 * K)
    m = b.array().mean(-1) * smooth(-0.55, -0.15, nz.tile_fbm(size, 24, 3, seed=8)); a = a * (1 - 0.62 * m[..., None]) + rgb("#352c63") * 0.62 * m[..., None]
    one = np.ones((size, size)); return dict(albedo=np.clip(a, 0, 1), height=np.clip(0.62 - 0.40 * line + 0.20 * hi + 0.08 * g - 0.25 * m, 0, 1), rough=one * 0.62, metal=one * 0, ao=one, alpha=one)


def sand_material(mf):
    """The same name (footsteps, impacts) and the same place in the material table as the plain sand."""
    tg.GENERATORS["lb_tidal"] = _tidal
    return mf.Material("sand_soil_tidal", gen="lb_tidal", params=dict(rev=ck.source_hash(_tidal)), tile=12, mapping=mf.mat.sand("x_probe").mapping, size=1024, metallic=0.0, normal=0.42, bump=0.5)


def _haul(size=512, seed=0, rev="", **_):
    """6 m of haul road: tar that dried, cracked and was driven flat. Plates of three tones, ink in the cracks, one light cut edge each."""
    X, Y = nz.grid(size); wx, wy = nz.tile_fbm(size, 4, 3, seed=3), nz.tile_fbm(size, 4, 3, seed=4); n = 6; f1, f2, cid = nz.worley2(X * n + 0.35 * wx, Y * n + 0.35 * wy, 11, period=n, jitter=0.85); g = nz.tile_fbm(size, 60, 2, seed=2); d = f2 - f1; w = 0.045 + 0.030 * nz.tile_fbm(size, 3, 3, seed=8)
    crack = np.clip((w - d) / 0.030 + 0.5, 0, 1); up = np.roll(crack, (3, 2), (0, 1)) * (1 - crack); tone = nz.rand01((np.asarray(cid) * 7919.0).astype(np.int64), seed=5); pal = np.array([rgb(c) for c in ("#5f5689", "#685e92", "#574e80")]); a = pal[np.clip((tone * 3).astype(int), 0, 2)] * (1 + 0.06 * g)[..., None]
    a = a * (1 - 0.55 * up[..., None]) + rgb("#8a7fb0") * 0.55 * up[..., None]; a = a * (1 - crack[..., None]) + rgb("#352c5c") * crack[..., None]; one = np.ones((size, size)); return dict(albedo=np.clip(a, 0, 1), height=np.clip(0.7 - 0.5 * crack + 0.05 * g, 0, 1), rough=one * 0.9, metal=one * 0, ao=one, alpha=one)


def haul_material(mf):
    tg.GENERATORS["lb_haul"] = _haul
    return mf.Material("gravel_soil_haul", gen="lb_haul", params=dict(rev=ck.source_hash(_haul)), tile=6, mapping=mf.mat.dirt("x_probe2").mapping, size=512, metallic=0.0, normal=0.20, bump=0.3)


# ------------------------------------------------------------------------------------------------ laying it down
class Ground(object):
    """Paint draped over what is there: one connected sheet per picture or arm, corners lifted until nothing pokes through."""
    def __init__(self, coat, old, height, marks, bounds):
        self.c, self.b, self.h, self.marks, self.box = coat, old, height, np.array(marks, float).reshape(-1, 3), bounds; self.taken = np.zeros((1, 2)) + 1e9; self.tris = 0

    def look(self, x, z):
        """Top of whatever lies within reach of the sand at (x, z): height and steepness (nan where a prop stands or water is)."""
        y0 = np.asarray(self.h(x, z), float).reshape(-1) + 1.3; o = np.column_stack([x.reshape(-1), y0, z.reshape(-1)]); t, tri, _, _ = self.b.intersect(o, np.tile([0, -1.0, 0], (len(o), 1)), 2.2); y = y0 - t; y[(tri < 0) | (np.abs(self.b.fn[tri][:, 1]) < 0.86) | (t < 0.75)] = np.nan
        return y.reshape(x.shape)

    def fit(self, X, Z, step=0.28, whole=False, gap=0.55, own=None):
        """Which cells of a sheet lie calmly, away from pads and other paint (own: the middle of a picture it may run under)."""
        y = self.look(X, Z); n, m = (X.shape[0] - 1) // 2, (X.shape[1] - 1) // 2; ok = np.zeros((n, m), bool); near = np.zeros(X.shape, bool); P0 = np.stack([X, Z], -1)
        for q0 in self.marks:
            near |= np.linalg.norm(P0 - q0[[0, 2]], axis=-1) < 2.7
        if not whole:
            other = self.taken if own is None else self.taken[np.linalg.norm(self.taken - own, axis=1) > 6.0]; d = P0.reshape(-1, 1, 2) - other[None]; near |= (np.abs(d).max(-1) < gap).any(1).reshape(X.shape)
        for i in range(n):
            for j in range(m):
                c = y[2 * i:2 * i + 3, 2 * j:2 * j + 3]; ok[i, j] = np.isfinite(c).all() and max(np.abs(np.diff(c, axis=0)).max(), np.abs(np.diff(c, axis=1)).max()) < step and not near[2 * i:2 * i + 3, 2 * j:2 * j + 3].any()
        return y, ok

    def sheet(self, X, Z, U, V, lift, step=0.28, whole=False, tint=0.95, gap=0.55, own=None):
        """X, Z: (2n+1, 2m+1) fine samples; every second one is a corner. Returns True when it was laid. whole: all cells or none."""
        y, ok = self.fit(X, Z, step, whole, gap, own); n, m = ok.shape; P0 = np.stack([X, Z], -1)
        if not ok.any() or whole and not ok.all():
            return False
        yy = np.where(np.isfinite(y), y, -1e3); y2 = np.where(np.isfinite(y), y, np.asarray(self.h(X, Z)))[::2, ::2].copy(); used = np.zeros((n + 1, m + 1), bool)
        for i, j in zip(*np.nonzero(ok)):
            used[i:i + 2, j:j + 2] = True
        for _ in range(8):                                                   # raise corners round every sample that would show through
            f = np.empty_like(y); f[::2, ::2] = y2; f[1::2, ::2] = (y2[1:] + y2[:-1]) / 2; f[::2, 1::2] = (y2[:, 1:] + y2[:, :-1]) / 2; f[1::2, 1::2] = np.minimum(y2[1:, 1:] + y2[:-1, :-1], y2[1:, :-1] + y2[:-1, 1:]) / 2; low = np.maximum(yy - f, 0); pad = np.pad(low, 1); y2 += np.maximum.reduce([pad[1 + a:1 + a + low.shape[0], 1 + b:1 + b + low.shape[1]] for a in (-1, 0, 1) for b in (-1, 0, 1)])[::2, ::2] * 0.6
        idx = np.cumsum(used.reshape(-1)).reshape(used.shape) - 1; P = np.stack([X[::2, ::2], y2 + lift, Z[::2, ::2]], -1)[used]; I = np.array([t for i, j in zip(*np.nonzero(ok)) for t in ((idx[i, j], idx[i, j + 1], idx[i + 1, j + 1]), (idx[i, j], idx[i + 1, j + 1], idx[i + 1, j]))]); fc = np.cross(P[I[:, 1]] - P[I[:, 0]], P[I[:, 2]] - P[I[:, 0]]); I[fc[:, 1] < 0] = I[fc[:, 1] < 0][:, ::-1]
        from mapforge import Mesh
        k = Mesh(P, I, np.tile([0, 1.0, 0], (len(P), 1)), np.stack([U[::2, ::2], V[::2, ::2]], -1)[used]); k.C[:, :3] = tint; self.c.parts.setdefault("tar", []).append(k); self.tris += len(I); cells = np.repeat(np.repeat(ok, 2, 0), 2, 1); self.taken = np.concatenate([self.taken, P0[:-1, :-1][cells]]); return True

    def picture(self, p, yaw, cell, dist, sizes=((9.0, 6.4), (8.0, 5.0), (8.0, 4.0), (6.4, 3.6)), lift=0.030, nx=4, ny=3):
        """In front of a start; painted long, like road markings, so that it stands up when seen from a rider's height. Returns its far edge."""
        a = math.radians(yaw); f, r = np.array([math.sin(a), math.cos(a)]), np.array([math.cos(a), -math.sin(a)]); c, row = cell % 2, cell // 2
        for w, h in sizes:
            for d in dist:
                o = np.array([p[0], p[2]]) + f * d
                if (np.linalg.norm(self.taken - o, axis=1) < 7.0).any():
                    continue
                A, B = np.meshgrid(np.linspace(0, 1, 2 * nx + 1), np.linspace(0, 1, 2 * ny + 1), indexing="ij"); G = o + (A[..., None] - 0.5) * w * r + (B[..., None] - 0.5) * h * f; e = 0.004
                if self.sheet(G[..., 0], G[..., 1], (c + e + A * (1 - 2 * e)) / 2, 1 - (row + 1 - e - B * (1 - 2 * e)) * ROW / HIGH, lift, whole=True):
                    return o + f * h * 0.5, o
        return None

    def arm(self, pts, w0, w1, lift=0.018, seg=2.8, tint=0.9, u0=0.0, own=None, dive=6.5):
        """From the wreck (w0 wide) to its tip (w1). Where something stands it dives into the sand and comes up behind it: every stretch ends in a point,
        only the tip runs on under the picture it belongs to (own: the middle of that picture)."""
        L = ck.spline([(x, 0, z) for x, z in pts], 0.25)[:, [0, 2]]; s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(L, axis=0), axis=1))]; n = max(2, int(round(s[-1] / seg))); t = np.linspace(0, s[-1], 2 * n + 1); C = np.stack([np.interp(t, s, L[:, k]) for k in (0, 1)], 1); T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); N = np.stack([-T[:, 1], T[:, 0]], 1); W = w0 + (w1 - w0) * (t / t[-1]) ** 1.3
        u = u0 + np.r_[0, np.cumsum(np.diff(t) / (8 * (W[1:] + W[:-1]) / 2))]; k = np.linspace(-0.5, 0.5, 3); G = C[:, None] + N[:, None] * (W[:, None] * k)[..., None]; ok = self.fit(G[..., 0], G[..., 1], own=own)[1][:, 0] & (np.abs(G) < self.box).all(-1).all(-1)[:-1].reshape(n, 2).all(1); laid = False; a = 0
        while a < n:
            b = a
            while b < n and ok[b]:
                b += 1
            if b - a >= 4:
                q_ = slice(2 * a, 2 * b + 1); d0 = t[q_] - t[2 * a]; d1 = t[2 * b] - t[q_]; r_ = min(dive, d0[-1] * 0.45); w = W[q_] * np.sqrt(np.clip(d0 / r_, 0, 1)) * (1.0 if b == n else np.sqrt(np.clip(d1 / r_, 0, 1))) + 0.04; g = C[q_][:, None] + N[q_][:, None] * (w[:, None] * k)[..., None]
                laid |= self.sheet(g[..., 0], g[..., 1], np.repeat(u[q_][:, None], 3, 1), np.tile(0.125 + k * 0.246, (len(w), 1)), lift, tint=tint, own=own)
            a = b + 1
        return laid


if __name__ == "__main__":
    import sys
    a = atlas(); g = np.tile(_tidal()["albedo"], (1, 2, 1)); Image.fromarray((np.clip(a[..., :3] * a[..., 3:] + g * (1 - a[..., 3:]), 0, 1) * 255).astype(np.uint8)).save(sys.argv[1]); Image.fromarray((np.concatenate([np.tile(_haul()["albedo"], (2, 2, 1)), g[:, :1024]], 1) * 255).astype(np.uint8)).save(sys.argv[2])
