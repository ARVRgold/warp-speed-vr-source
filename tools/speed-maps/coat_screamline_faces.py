"""The faces of SCREAMLINE's rides: one eye, one weeping face, one grin. Cut out of the paper, so the cloth, the balloon or the boards show through.
They take the place of the old spray marks in the same material.   coat_screamline_faces.py <out.png>"""
import math

import numpy as np
from PIL import Image

import coat_ampsky_art as pr
import coatkit as ck
from coat_screamline_art import cell, worn
from coat_screamline_print import CREAM, GOLD, INK, ORANGE, PINK, SEA, TEAL, VERM, VIOLET
from coatkit import smooth, tg

SIZE = 1024
CELLS = {"eye": (0, 0, 512, 512), "sad": (512, 0, 512, 512), "grin": (0, 512, 1024, 512)}


def f_eye(w, h, back):
    """Awake since the last season."""
    b = pr.Print(w, h, back); c = (0.5, 0.52)
    for k in range(15):                                                  # lashes, a sunburst gone wrong
        a = math.radians(-172 + 164 * k / 14); L = 0.475 if k % 2 == 0 else 0.42; b.poly([(c[0] + 0.33 * math.cos(a - 0.10), c[1] + 0.33 * math.sin(a - 0.10)), (c[0] + L * math.cos(a), c[1] + L * math.sin(a)), (c[0] + 0.33 * math.cos(a + 0.10), c[1] + 0.33 * math.sin(a + 0.10))], INK)
    b.disc(c[0], c[1] + 0.045, 0.375, VIOLET, INK, 0.016); b.dots(lambda x, y: 0.75 * smooth(0.66, 0.95, y) * (math.hypot(x - c[0], y - c[1] - 0.045) < 0.355), INK, 0.026); b.disc(*c, 0.355, CREAM, INK, 0.026)
    for a in (12, 38, 148, 172, 205, -22):                               # red veins
        q = math.radians(a); p = [(c[0] + r * math.cos(q + t), c[1] + r * math.sin(q + t)) for r, t in ((0.335, 0), (0.29, 0.07), (0.265, -0.03), (0.225, 0.05))]; b.line(p, VERM, 0.012); b.line([p[1], (c[0] + 0.25 * math.cos(q + 0.20), c[1] + 0.25 * math.sin(q + 0.20))], VERM, 0.009)
    i = (0.5, 0.565); b.disc(*i, 0.205, GOLD, INK, 0.022); b.dots(lambda x, y: 0.9 * smooth(0.10, 0.20, math.hypot(x - i[0], y - i[1])) * (math.hypot(x - i[0], y - i[1]) < 0.188), ORANGE, 0.024); b.star(*i, 0.150, INK, 8, 0.62); b.disc(*i, 0.092, INK); b.disc(i[0] - 0.075, i[1] - 0.085, 0.036, CREAM)
    t = np.linspace(math.pi, 2 * math.pi, 22); lid = [(c[0] + 0.368 * math.cos(a), c[1] + 0.368 * math.sin(a)) for a in t]; low = [(c[0] + x, c[1] - 0.115 + 0.075 * (1 - (x / 0.36) ** 2) - 0.03 * x) for x in np.linspace(0.355, -0.355, 16)]; b.poly(lid + low, VERM, INK, 0.022); b.dots(lambda x, y: 0.8 * smooth(0.40, 0.17, y) * (math.hypot(x - c[0], y - c[1]) < 0.340 and y < c[1] - 0.10 + 0.05 * (1 - ((x - c[0]) / 0.36) ** 2)), "#9c1420", 0.026); b.line(low, INK, 0.030)
    return b


def f_sad(w, h, back):
    """A balloon that knows it will not come down again."""
    b = pr.Print(w, h, back)
    for e in (-1, 1):
        x = 0.5 + e * 0.235; b.disc(x, 0.350, 0.150, CREAM, INK, 0.020); q = [(x + u, 0.335 + 0.070 * math.cos(u / 0.150 * 1.25)) for u in np.linspace(-0.145, 0.145, 14)]; t = np.linspace(math.pi, 2 * math.pi, 16); b.poly([(x + 0.150 * math.cos(a), 0.350 + 0.150 * math.sin(a)) for a in t] + q[::-1], VIOLET, INK, 0.018)
        for u in (-0.115, -0.045, 0.030, 0.100):                         # lashes, wet
            b.line([(x + u, 0.340 + 0.066 * math.cos(u / 0.15 * 1.25)), (x + u * 1.35, 0.445 + 0.02 * math.cos(u * 9))], INK, 0.016)
        b.line([(x - e * 0.140, 0.095), (x - e * 0.02, 0.135), (x + e * 0.130, 0.215)], INK, 0.040); b.disc(0.5 + e * 0.360, 0.590, 0.070, PINK, None); b.dots(lambda X, Y, e=e: 0.55 * (math.hypot(X - 0.5 - e * 0.36, Y - 0.59) < 0.066), VERM, 0.026)
    for x, y, r in ((0.700, 0.560, 0.052), (0.735, 0.760, 0.040), (0.245, 0.640, 0.044)):
        b.poly([(x, y - 2.3 * r), (x + 0.62 * r, y - 0.7 * r), (x + r, y + 0.25 * r), (x + 0.6 * r, y + r), (x - 0.6 * r, y + r), (x - r, y + 0.25 * r), (x - 0.62 * r, y - 0.7 * r)], SEA, INK, 0.014, True); b.disc(x - 0.35 * r, y + 0.2 * r, 0.22 * r, CREAM)
    m = [(0.5 + u, 0.800 - 0.115 * math.cos(u / 0.21 * 1.45)) for u in np.linspace(-0.215, 0.215, 18)]; b.line(m, INK, 0.042)
    for u in np.linspace(-0.165, 0.165, 6):                              # sewn shut
        y = 0.800 - 0.115 * math.cos(u / 0.21 * 1.45); b.line([(0.5 + u - 0.018, y - 0.050), (0.5 + u + 0.018, y + 0.050)], INK, 0.018)
    return b


def f_grin(w, h, back):
    """Smiles because the paint does."""
    b = pr.Print(w, h, back); up = lambda x: 0.105 + 0.150 * (1 - ((x - 0.5) / 0.46) ** 2) * 0.55; lo = lambda x: 0.105 + 0.360 * (1 - abs((x - 0.5) / 0.46) ** 2.4); X = np.linspace(0.045, 0.955, 40); out = [(x, up(x) - 0.052) for x in X] + [(x, lo(x) + 0.026) for x in X[::-1]]; b.poly(out, VERM, INK, 0.012)  # noqa: E731
    b.dots(lambda x, y: 0.8 * smooth(0.36, 0.48, y) * (0.06 < x < 0.94 and lo(x) + 0.004 < y < lo(x) + 0.020), "#8c1220", 0.013); X = np.linspace(0.075, 0.925, 40); b.poly([(x, up(x)) for x in X] + [(x, lo(x) - 0.020) for x in X[::-1]], INK)
    b.poly([(0.30, 0.375), (0.42, 0.300), (0.5, 0.318), (0.58, 0.300), (0.70, 0.375), (0.60, 0.425), (0.5, 0.440), (0.40, 0.425)], "#a02850", None, 0, True); b.line([(0.5, 0.330), (0.5, 0.425)], INK, 0.006); n = 11; W = np.linspace(0.095, 0.905, n + 1)
    for k in range(n):
        a, z = W[k] + 0.004, W[k + 1] - 0.004; m = (a + z) / 2; L = 0.108 + 0.018 * math.sin(k * 2.7) - 0.06 * abs((m - 0.5) / 0.45) ** 2
        if k == 7:                                                       # one is gone
            continue
        b.poly([(a, up(a) + 0.002), (z, up(z) + 0.002), (z - 0.005, up(z) + L * 0.85), (m, up(m) + L), (a + 0.005, up(a) + L * 0.85)], GOLD if k == 3 else CREAM, INK, 0.006)
    for k in range(1, n - 1):
        a, z = W[k] + 0.006, W[k + 1] - 0.006; m = (a + z) / 2; L = 0.075 - 0.030 * abs((m - 0.5) / 0.4)
        if k != 4:
            b.poly([(a, lo(a) - 0.022), (z, lo(z) - 0.022), (m, lo(m) - 0.022 - L)], CREAM, INK, 0.006)
    for e in (-1, 1):
        x = 0.5 + e * 0.462; b.line([(x, 0.030), (x + e * 0.012, 0.105), (x - e * 0.012, 0.160)], INK, 0.014)
    return b


ART = (("eye", f_eye, 91), ("sad", f_sad, 92), ("grin", f_grin, 93))


def atlas():
    out = np.zeros((SIZE, SIZE, 4))
    for name, fn, seed in ART:
        x, y, w, h = CELLS[name]; out[y:y + h, x:x + w] = worn(cell(fn, w, h), seed, 0, 0.12, False)
    return out


def _gen(size=0, seed=0, rev="", **_):
    a = atlas(); one = np.ones((SIZE, SIZE)); return dict(albedo=a[..., :3], height=one * 0.5, rough=one * 0.8, metal=one * 0, ao=one, alpha=a[..., 3])


def register(G):
    """The old spray paint material carries the faces now."""
    inks(); tg.GENERATORS["sl_faces"] = G["CUSTOM"]["sl_faces"] = _gen; m = G["spray"]; m.gen, m.params, m.size = "sl_faces", dict(code=ck.source_hash(f_eye, f_sad, f_grin, worn, cell, pr.Print) + repr((INK, CREAM, GOLD, VERM, VIOLET))), SIZE


def inks():
    pr.INK, pr.CREAM, pr.YEL = INK, CREAM, GOLD


if __name__ == "__main__":
    import sys
    inks(); a = atlas(); g = np.array([0.30, 0.18, 0.50]) * (np.indices((SIZE, SIZE)).sum(0) // 32 % 2 * 0.1 + 0.9)[..., None]; Image.fromarray((np.clip(a[..., :3] * a[..., 3:] + g * (1 - a[..., 3:]), 0, 1) * 255).astype(np.uint8)).save(sys.argv[1])
