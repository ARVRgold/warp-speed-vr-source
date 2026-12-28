"""Painted things for CLOUDWEIR's second coat: a loud lemon-and-mint morning above the weather, and the mural atlas (2 x 4 cells)."""
import math

import numpy as np

import coatkit as ck
from coatkit import Brush, Sky, rgb, smooth, weather
from coat_quarry_art import bone, disc, q, rays, record  # shared drawing helpers

INK, CORAL, LEMON, CREAM, MINT, BLUE, ROSE, NIGHT, ORANGE = "#141433", "#ff6a5e", "#ffe15c", "#fff4d8", "#7fe0c2", "#3346c4", "#ff9fa8", "#23256b", "#ff9a3d"
SUN = (118.0, 34.0)


def paint_sky(path):
    s = Sky(); e = s.el; g = s.angle(*SUN); d = s.dir(*SUN)
    s.c = s.ramp([(-90, "#6f7fc9"), (-25, "#93a9dc"), (-6, "#ffd9b0"), (0, "#fff0a6"), (10, "#fdf0a0"), (22, "#c9eeb4"), (36, "#84dcc0"), (55, "#46bfb9"), (90, "#2496ab")])
    # sunburst: the rays are print, not light; they fade into dots
    up = np.array([0, 1.0, 0]); a = np.cross(up, d); a /= np.linalg.norm(a); b = np.cross(d, a); ang = np.arctan2(s.x * b[0] + s.y * b[1] + s.z * b[2], s.x * a[0] + s.y * a[1] + s.z * a[2]); ray = np.clip(np.sin(ang * 14) * 0.5 * np.maximum(g, 4) / 0.6 + 0.5, 0, 1); far = smooth(95, 20, g) * smooth(-2, 6, e)
    s.paint("#fff9cf", 0.62 * ray * smooth(62, 25, g) * smooth(-2, 6, e)); s.paint("#fff9cf", 0.75 * ray * s.halftone(far * 0.8, 1.7) * smooth(20, 45, g))
    s.paint("#fff8d2", smooth(17, 9.5, g)); s.paint(INK, np.clip((7.6 - g) / 0.12 + 0.5, 0, 1)); s.paint("#ffd63d", np.clip((7.25 - g) / 0.12 + 0.5, 0, 1)); s.paint("#ff8f4a", np.clip((7.25 - g) / 0.12 + 0.5, 0, 1) * s.halftone(smooth(32, 27, e) * 0.9, 0.62))
    for k in (-1, 1):                                                                        # the sun has been up all night: two tired eyes and a mouth
        ex = SUN[0] + k * 2.9; m = np.hypot((s.az - ex) * math.cos(math.radians(SUN[1])), (e - SUN[1] - 0.9)); s.paint(INK, np.clip((1.35 - m) / 0.1 + 0.5, 0, 1)); s.paint(CREAM, np.clip((1.12 - m) / 0.1 + 0.5, 0, 1)); s.paint(INK, np.clip((0.5 - np.hypot((s.az - ex) * math.cos(math.radians(SUN[1])) - 0.15, e - SUN[1] - 0.55)) / 0.1 + 0.5, 0, 1)); s.paint("#ffd63d", np.clip((1.05 - m) / 0.1 + 0.5, 0, 1) * (e > SUN[1] + 1.05)); s.paint(INK, (m < 1.3) * (np.abs(e - SUN[1] - 1.05) < 0.12))
    mx = (s.az - SUN[0]) * math.cos(math.radians(SUN[1])); s.paint(INK, (np.abs(mx) < 2.6) * np.clip((0.2 - np.abs(e - SUN[1] + 2.6 + 0.35 * np.sin(mx * 3.0))) / 0.1 + 0.5, 0, 1))
    r = np.random.default_rng(12)

    def lump(az, el, R, hot, base):
        i0, i1 = np.searchsorted(-s.el[:, 0], [-(el + R * 1.25), -(el - R * 1.25)]); w = R * 1.3 / max(math.cos(math.radians(el)), 0.2); n = int(w / 360 * s.W) + 2; c0 = int(az / 360 * s.W); J = np.arange(c0 - n, c0 + n) % s.W; I = np.arange(max(i0, 0), min(i1, s.H)); ix = np.ix_(I, J); da = (s.az[ix] - az + 180) % 360 - 180; X, Y = da * np.cos(np.radians(s.el[ix])), s.el[ix] - el; m = np.hypot(X, Y); cut = np.clip((s.el[ix] - base) / 0.12 + 0.5, 0, 1); T = s.c[ix]

        def put(color, k):
            nonlocal T
            k = np.clip(k * cut, 0, 1)[..., None]; T = T * (1 - k) + rgb(color) * k
        put(INK, (R + 0.20 - m) / 0.12 + 0.5); put(hot, (R - m) / 0.12 + 0.5); lx = np.sign(((SUN[0] - az + 180) % 360) - 180) * 0.30; l = np.hypot(X - lx * R, Y - 0.34 * R) / R; body = np.clip((R - m) / 0.12 + 0.5, 0, 1)
        put(CREAM, body * np.clip((0.70 - l) / 0.03, 0, 1)); step = 0.85; row = np.floor(s.el[ix] / step); u = s.az[ix] * math.cos(math.radians(round(el))) / step + (row % 2) * 0.5; dot = np.hypot((u - np.floor(u) - 0.5), (s.el[ix] / step - row - 0.5)); tone = np.clip((1.05 - l) / 0.38, 0, 1); put(CREAM, body * np.clip((np.sqrt(tone) * 0.66 - dot) / 0.12 + 0.5, 0, 1) * (tone > 0.01)); s.c[ix] = T
    for az, el, w, h, hot in ((20, 24, 34, 15, CORAL), (72, 17, 26, 11, ROSE), (163, 20, 30, 13, ROSE), (205, 27, 40, 19, CORAL), (262, 19, 28, 12, ROSE), (305, 25, 38, 17, CORAL), (345, 40, 14, 4.5, ROSE), (238, 47, 15, 4.5, ROSE), (150, 52, 13, 4, CORAL), (52, 50, 15, 4.5, ROSE)):
        L = []
        for k in range(int(w * 1.1)):
            u = r.uniform(-1, 1); top = h * (1 - abs(u) ** 1.7) * r.uniform(0.15, 1.0); R = (0.10 + 0.13 * (1 - abs(u))) * h * r.uniform(0.75, 1.35) + 0.7; L.append((top, az + u * w / 2 / math.cos(math.radians(el)), el - h * 0.35 + top, R))
        for top, x, y, R in sorted(L, reverse=True):
            lump(x % 360, y, R, hot, el - h * 0.45)
    sea = s.billow(31, 5.0, 3.2, 3)                                                           # the sea of cloud below
    lo = smooth(-1.5, -5.0, e); s.paint("#fff4d8", lo * 0.9); s.paint(ROSE, lo * smooth(0.62, 0.40, sea) * 0.8); s.paint("#8fa0dc", lo * smooth(0.46, 0.30, sea) * 0.8)
    a = np.radians(s.az)
    for amp, base, col, seed in ((3.4, 5.0, "#b8a3dc", 3), (2.6, 2.0, "#7c78c9", 9)):          # far peaks sticking out of it
        ridge = sum(np.abs(np.sin(a * k + p)) / k ** 0.6 for k, p in zip((2, 5, 9, 17, 29), np.random.default_rng(seed).uniform(0, 6.28, 5))); s.paint(col, np.clip((base + amp * (ridge - 1.2) - e) / 0.12 + 0.5, 0, 1) * smooth(-4, -2, e))
    s.save(path)


# ------------------------------------------------------------------------------------------------ murals
def m_gale(w, h):
    """The north wind as a skull with puffed cheeks."""
    b = Brush(w, h, BLUE); rays(b, 0.22, 0.25, 18, BLUE, "#2a39ab")
    for k in range(7):
        t = np.linspace(0, 1, 30); y0 = 0.05 + 0.065 * k; pts = [(0.44 + 0.56 * u, 0.25 + (y0 - 0.25) * (0.25 + 1.0 * u) + 0.018 * math.sin(9 * u + k)) for u in t]; b.line(q(pts), INK, 0.034); b.line(q(pts), (MINT, CREAM, LEMON)[k % 3], 0.022)
    b.poly(b.round(q([(0.04, 0.20), (0.12, 0.05), (0.27, 0.04), (0.37, 0.13), (0.385, 0.22), (0.42, 0.27), (0.36, 0.37), (0.28, 0.45), (0.14, 0.45), (0.06, 0.36)])), CREAM, INK, 0.013); b.dots(lambda x, y: 0.8 * smooth(0.55, 0.95, y) * (0.09 < x < 0.33), ROSE, 0.014, (0.08, 0.5, 0.34, 0.86))
    disc(b, 0.155, 0.19, 0.047, INK); disc(b, 0.285, 0.18, 0.043, INK); disc(b, 0.165, 0.185, 0.015, LEMON); disc(b, 0.293, 0.176, 0.014, LEMON); b.poly(q([(0.235, 0.225), (0.262, 0.268), (0.215, 0.268)]), INK); disc(b, 0.375, 0.32, 0.048, INK); disc(b, 0.375, 0.32, 0.028, CORAL); disc(b, 0.12, 0.34, 0.036, CORAL); disc(b, 0.12, 0.34, 0.018, CREAM)
    for x, y in ((0.08, 0.10), (0.16, 0.06), (0.24, 0.05)):
        b.poly(q([(x - 0.03, y + 0.03), (x - 0.02, y - 0.09), (x + 0.03, y + 0.01)]), CORAL, INK, 0.006)
    return b


def m_birds(w, h):
    """Four crows on a wire in party boots."""
    b = Brush(w, h, LEMON); b.dots(lambda x, y: 0.6 * smooth(0.25, 1.0, y), ORANGE, 0.02); disc(b, 0.78, 0.20, 0.17, CORAL); b.line(q([(0, 0.40), (0.5, 0.425), (1, 0.395)]), INK, 0.010)
    for k, (x, s, up) in enumerate(((0.13, 1, 0.0), (0.37, -1, 0.02), (0.62, 1, 0.022), (0.87, -1, 0.008))):
        y = 0.275 + up; X = lambda pts: [(x + s * u, y + v) for u, v in pts]  # noqa: E731,B023
        for u in (-0.018, 0.022):
            b.line(q(X([(u, 0.05), (u, 0.115)])), INK, 0.008); b.poly(q(X([(u - 0.014, 0.095), (u + 0.012, 0.095), (u + 0.030, 0.128), (u + 0.030, 0.140), (u - 0.014, 0.140)])), (CORAL, BLUE)[k % 2], INK, 0.004)
        b.poly(b.round(q(X([(-0.13, 0.075), (-0.06, -0.03), (0.0, -0.10), (0.045, -0.135), (0.085, -0.10), (0.075, -0.02), (0.05, 0.05), (0.0, 0.075), (-0.06, 0.06)]))), NIGHT, INK, 0.008); b.poly(q(X([(0.080, -0.115), (0.155, -0.085), (0.085, -0.072)])), ORANGE, INK, 0.005)
        disc(b, x + s * 0.055, y - 0.092, 0.017, CREAM, INK, 0.004); disc(b, x + s * 0.059, y - 0.092, 0.007, INK); b.poly(b.round(q(X([(-0.075, 0.055), (-0.02, -0.03), (0.03, -0.035), (0.02, 0.03), (-0.03, 0.055)]))), BLUE, INK, 0.005)
        if k in (1, 2):
            for j in range(4):
                b.poly(q(X([(0.005 + 0.018 * j, -0.13 - 0.004 * j), (-0.005 + 0.022 * j, -0.19), (0.022 + 0.018 * j, -0.135)])), CORAL if k == 1 else MINT, INK, 0.004)
        else:
            b.poly(q(X([(0.01, -0.135), (0.048, -0.215), (0.082, -0.128)])), MINT if k else CORAL, INK, 0.005); disc(b, x + s * 0.048, y - 0.218, 0.010, CREAM, INK, 0.003)
    return b


def m_jaws(w, h):
    """An anglerfish of cloud, lamp on a wire."""
    b = Brush(w, h, "#2fae9f"); rays(b, 0.88, 0.09, 22, "#2fae9f", "#29a093"); b.dots(lambda x, y: 0.7 * smooth(0.5, 1.0, y), BLUE, 0.021)
    b.poly(q([(0.78, 0.25), (0.99, 0.09), (0.95, 0.27), (0.99, 0.43)]), CORAL, INK, 0.012); b.poly(b.round(q([(0.10, 0.20), (0.24, 0.08), (0.46, 0.04), (0.66, 0.09), (0.83, 0.25), (0.68, 0.41), (0.46, 0.465), (0.24, 0.44), (0.13, 0.36), (0.30, 0.285)])), CORAL, INK, 0.014)
    b.poly(q([(0.12, 0.215), (0.31, 0.215), (0.42, 0.285), (0.30, 0.355), (0.14, 0.355), (0.25, 0.285)]), INK)
    for k in range(5):
        x = 0.135 + 0.047 * k; b.poly(q([(x, 0.208), (x + 0.036, 0.210), (x + 0.020, 0.262 + 0.012 * (k % 2))]), CREAM, INK, 0.003); b.poly(q([(x + 0.01, 0.362), (x + 0.044, 0.358), (x + 0.028, 0.305 - 0.010 * (k % 2))]), CREAM, INK, 0.003)
    disc(b, 0.385, 0.145, 0.056, CREAM, INK, 0.010); disc(b, 0.375, 0.150, 0.026, INK); disc(b, 0.367, 0.140, 0.008, CREAM); an = [(0.42, 0.05), (0.33, -0.0), (0.20, 0.015), (0.11, 0.085)]; b.line(q(an), INK, 0.014); disc(b, 0.10, 0.10, 0.075, "#8feacb"); disc(b, 0.10, 0.10, 0.045, LEMON, INK, 0.008)
    for k in range(4):
        b.line(q([(0.52 + 0.06 * k, 0.14 + 0.012 * k), (0.55 + 0.06 * k, 0.25), (0.52 + 0.06 * k, 0.37 - 0.012 * k)]), INK, 0.009)
    b.poly(q([(0.42, 0.045), (0.50, -0.02), (0.60, 0.065)]), BLUE, INK, 0.009)
    return b


def m_dial(w, h):
    """The barometer has a face and it does not like you."""
    b = Brush(w, h, CORAL); rays(b, 0.5, 0.25, 20, CORAL, "#ec5650"); b.dots(lambda x, y: 0.6 * smooth(0.18, 0.5, abs(x - 0.5)), "#b8324c", 0.02); disc(b, 0.5, 0.25, 0.235, INK); disc(b, 0.5, 0.25, 0.215, "#e8b23c"); disc(b, 0.5, 0.25, 0.19, CREAM, INK, 0.007)
    for k in range(25):
        a = math.radians(-120 + 10 * k); r0 = 0.158 if k % 4 else 0.142; b.line(q([(0.5 + r0 * math.sin(a), 0.25 - r0 * math.cos(a)), (0.5 + 0.178 * math.sin(a), 0.25 - 0.178 * math.cos(a))]), INK if k < 17 else CORAL, 0.006 if k % 4 else 0.011)
    for s in (-1, 1):
        disc(b, 0.5 + s * 0.062, 0.215, 0.035, "#ffffff", INK, 0.007); disc(b, 0.5 + s * 0.056, 0.222, 0.013, INK); b.line(q([(0.5 + s * 0.108, 0.158), (0.5 + s * 0.028, 0.188)]), INK, 0.014); b.poly(b.round(q([(0.5 + s * 0.27, 0.20), (0.5 + s * 0.34, 0.11), (0.5 + s * 0.42, 0.13), (0.5 + s * 0.47, 0.21), (0.5 + s * 0.43, 0.29), (0.5 + s * 0.33, 0.29)])), CREAM, INK, 0.010)
        z = [(0.0, 0.0), (0.05, 0.0), (0.02, 0.055), (0.055, 0.055), (-0.02, 0.17), (0.003, 0.085), (-0.03, 0.085)]; b.poly(q([(0.5 + s * 0.38 + u, 0.295 + v) for u, v in z]), LEMON, INK, 0.007)
    teeth = np.linspace(0.42, 0.58, 9); b.poly(q([(0.41, 0.295), (0.59, 0.295), (0.575, 0.355), (0.425, 0.355)]), INK)
    for x0, x1 in zip(teeth[:-1], teeth[1:]):
        b.poly(q([(x0 + 0.002, 0.302), (x1 - 0.002, 0.302), (x1 - 0.003, 0.324), (x0 + 0.003, 0.324)]), CREAM); b.poly(q([(x0 + 0.004, 0.329), (x1 - 0.004, 0.329), (x1 - 0.004, 0.349), (x0 + 0.004, 0.349)]), CREAM)
    b.poly(q([(0.493, 0.262), (0.40, 0.10), (0.512, 0.245)]), CORAL, INK, 0.005); disc(b, 0.5, 0.252, 0.017, INK)
    return b


def m_laundry(w, h):
    """Ghosts pegged out to dry."""
    b = Brush(w, h, "#5a63d8"); b.dots(lambda x, y: 0.6 * smooth(0.9, 0.0, y), "#8d93f0", 0.02); b.poly(b.round(q([(-0.05, 0.42), (0.2, 0.36), (0.45, 0.41), (0.7, 0.35), (1.05, 0.40), (1.05, 0.56), (-0.05, 0.56)])), MINT, INK, 0.009); line = [(x, 0.055 + 0.03 * math.sin(math.pi * x)) for x in np.linspace(-0.02, 1.02, 20)]; b.line(q(line), INK, 0.008)
    for k, (x, c) in enumerate(((0.15, CREAM), (0.385, CORAL), (0.62, CREAM), (0.85, LEMON))):
        y = 0.055 + 0.03 * math.sin(math.pi * x); L = 0.31 + 0.02 * (k % 2); n = 5; hem = [(x + 0.088 - 0.176 * j / (2 * n), y + L + (0.028 if j % 2 else -0.008)) for j in range(2 * n + 1)]; b.poly(q([(x - 0.075, y), (x + 0.075, y), (x + 0.095, y + 0.18)] + hem + [(x - 0.095, y + 0.18)]), c, INK, 0.009)
        for s in (-1, 1):
            disc(b, x + s * 0.032, y + 0.105, 0.019, INK, None, 0, 0.026); b.line(q([(x + s * 0.066, y - 0.022), (x + s * 0.066, y + 0.022)]), ORANGE, 0.012)
        disc(b, x + 0.004, y + 0.172, 0.016 + 0.006 * (k % 2), INK, None, 0, 0.022)
        if k == 1:
            b.line(q([(x - 0.06, y + 0.24), (x + 0.05, y + 0.24)]), INK, 0.004)
            for j in range(5):
                b.line(q([(x - 0.05 + 0.02 * j, y + 0.228), (x - 0.05 + 0.02 * j, y + 0.252)]), INK, 0.004)
    return b


def m_sails(w, h):
    """Bones and lightning, for sheet steel."""
    b = Brush(w, h, MINT); b.dots(lambda x, y: 0.5 * smooth(0.9, 0.2, y), "#4cc4a8", 0.021)
    for k, x in enumerate((0.12, 0.31, 0.5, 0.69, 0.88)):
        if k % 2:
            z = [(0.02, -0.20), (0.075, -0.20), (0.03, -0.03), (0.075, -0.03), (-0.045, 0.21), (-0.01, 0.045), (-0.055, 0.045)]; b.poly(q([(x + u, 0.25 + v) for u, v in z]), CORAL, INK, 0.011)
        else:
            t = 0.5 + 0.35 * (k - 2); p0, p1 = (x - 0.055 * math.sin(t) * 2, 0.10), (x + 0.055 * math.sin(t) * 2, 0.40); bone(b, p0, p1, 0.044)
    return b


def m_scales(w, h):
    b = Brush(w, h, NIGHT); n = 16
    for j in range(9, -2, -1):
        for i in range(-1, n + 1):
            x, y = (i + 0.5 * (j % 2)) / n + 0.5 / n, j * 0.052; c = (BLUE, "#4f63e0", MINT, BLUE, CORAL, "#4f63e0", LEMON)[(i * 5 + j * 3) % 7]; disc(b, x, y + 0.02, 0.040, c, INK, 0.006); disc(b, x, y + 0.028, 0.015, INK)
    return b


def m_stripe(w, h):
    b = Brush(w, h, CREAM)
    for k in range(-3, 12):
        x = k * 0.125; b.poly(q([(x, 0), (x + 0.0625, 0), (x + 0.0625 + 0.25, 0.5), (x + 0.25, 0.5)]), CORAL if k % 2 else BLUE)
    b.dots(lambda x, y: 0.45 * smooth(0.4, 1.0, y), INK, 0.02)
    return b


CELLS = [(m_gale, lambda a: weather(a, 21, "block", "#9a8f86", 0.36)), (m_birds, lambda a: weather(a, 22, "block", "#9a8f86", 0.36)), (m_jaws, lambda a: weather(a, 23, "block", "#9a8f86", 0.36)), (m_dial, lambda a: weather(a, 24, "block", "#9a8f86", 0.36)),
         (m_laundry, lambda a: weather(a, 25, "block", "#9a8f86", 0.36)), (m_sails, lambda a: weather(a, 26, "sheet", "#7b5a4c", 0.28)), (m_scales, lambda a: weather(a, 27, "sheet", "#7b5a4c", 0.28)), (m_stripe, lambda a: weather(a, 28, "none", "#7b5a4c", 0.30))]


def mural_material(mf):
    rev = ck.atlas_texture("cw_murals", CELLS, 2, 4, (2048, 2048), open(__file__).read())
    return mf.Material("coat_mural_stone", gen="cw_murals", params=dict(rev=rev), tile=1.0, size=2048, roughness=1.0, metallic=0.0, normal=0.0)


# ------------------------------------------------------------------------------------------------ paving
def _paving(size=1024, seed=0, rev="", **_):
    """12 m of old sandstone slabs, eight by eight, with a painted one wherever a slab once broke. Tones are dark enough that the morning sun does not bleach them."""
    r = np.random.default_rng(4); b = Brush(size, size, "#5d4a5a"); n = 8; k = 1.0 / n; g = 0.0045; plain = ("#a89272", "#9c8468", "#b29a76", "#a48a7c", "#978a80", "#ad9470"); acc = {"c": "#c2483f", "b": "#33479e", "m": "#4f9f86", "l": "#c39a2c", "w": "#cbbd9c", "i": "#231c33"}; height = np.zeros((size, size)); s = size / n
    spots = {(0, 1): 0, (0, 5): 3, (1, 3): 1, (1, 7): 5, (2, 0): 2, (2, 4): 4, (2, 5): 6, (3, 2): 3, (3, 6): 0, (4, 0): 6, (4, 4): 5, (4, 7): 1, (5, 2): 4, (5, 5): 2, (6, 1): 5, (6, 6): 3, (7, 3): 6, (7, 4): 0, (7, 7): 4}
    for i in range(n):
        for j in range(n):
            x, y = i * k + g, j * k + g; w = k - 2 * g; q = lambda a, c: (x + a * w, y + c * w); h = spots.get((i, j)); pal = [("c", "w"), ("b", "w"), ("m", "i"), ("l", "b"), ("w", "c"), ("i", "l"), ("b", "m")][(i * 3 + j) % 7]; A, B = acc[pal[0]], acc[pal[1]]; height[int(j * s + 5):int((j + 1) * s - 5), int(i * s + 5):int((i + 1) * s - 5)] = 0.6 + r.uniform(-0.05, 0.05)
            b.poly([q(0.03, 0), q(0.97, 0), q(1, 0.03), q(1, 0.97), q(0.97, 1), q(0.03, 1), q(0, 0.97), q(0, 0.03)], A if h is not None else plain[int(r.integers(len(plain)))])
            if h is None:                                                                        # a corner of dots, sometimes a crack
                if r.random() < 0.45:
                    cx, cy = int(r.integers(2)), int(r.integers(2))
                    for u in range(7):
                        for v in range(7):
                            z = 0.036 * max(0.0, 1 - math.hypot(u, v) / 6.5)
                            if z > 0.006:
                                px, py = 0.05 + u * 0.085, 0.05 + v * 0.085; b.disc(*q(1 - px if cx else px, 1 - py if cy else py), z * w, "#84705f")
                if r.random() < 0.30:
                    a = r.uniform(0.1, 0.9, 2); pts = [q(a[0], 0)] + [q(a[0] + (a[1] - a[0]) * z + r.uniform(-0.06, 0.06), z) for z in (0.2, 0.42, 0.63, 0.85)] + [q(a[1], 1)]; b.line(pts, "#5d4a5a", 0.0022)
                continue
            o = q(0.5, 0.5)
            if h == 0:                                                                           # wind
                t = np.linspace(0, 4.6 * math.pi, 60); b.line([q(0.5 + 0.030 * a * math.cos(a), 0.5 + 0.030 * a * math.sin(a)) for a in t], B, 0.10 * w)
            elif h == 1:                                                                         # an eye
                b.poly(b.round([q(0.06, 0.5), q(0.5, 0.16), q(0.94, 0.5), q(0.5, 0.84)]), B, acc["i"], 0.003); b.disc(*o, 0.19 * w, acc["b"] if B != acc["b"] else acc["c"]); b.disc(*o, 0.09 * w, acc["i"])
            elif h == 2:                                                                         # quarter rings
                for c0 in ((0, 0), (1, 1)):
                    for rr, col in ((0.62, B), (0.46, A), (0.30, B), (0.14, A)):
                        a = np.linspace(0, math.pi / 2, 14) + (math.pi if c0[0] else 0); b.poly([q(*c0)] + [q(c0[0] + rr * math.cos(z), c0[1] + rr * math.sin(z)) for z in a], col)
            elif h == 3:                                                                         # bolt
                b.poly([q(0.62, 0.06), q(0.22, 0.56), q(0.46, 0.56), q(0.36, 0.94), q(0.80, 0.40), q(0.54, 0.40)], B, acc["i"], 0.003)
            elif h == 4:                                                                         # fish bones
                b.line([q(0.20, 0.5), q(0.82, 0.5)], B, 0.06 * w); b.disc(*q(0.20, 0.5), 0.13 * w, B); b.disc(*q(0.17, 0.47), 0.035 * w, A); b.poly([q(0.78, 0.5), q(0.94, 0.30), q(0.94, 0.70)], B)
                for z in (0.40, 0.52, 0.64):
                    b.line([q(z, 0.5 - (0.80 - z) * 0.62), q(z + 0.05, 0.5), q(z, 0.5 + (0.80 - z) * 0.62)], B, 0.05 * w)
            elif h == 5:                                                                         # star
                b.poly([q(0.5 + (0.44 if z % 2 == 0 else 0.18) * math.sin(math.pi * z / 8), 0.5 - (0.44 if z % 2 == 0 else 0.18) * math.cos(math.pi * z / 8)) for z in range(16)], B); b.disc(*o, 0.09 * w, A)
            else:                                                                                # check
                for u in range(4):
                    for v in range(4):
                        if (u + v) % 2:
                            b.poly([q(u / 4, v / 4), q((u + 1) / 4, v / 4), q((u + 1) / 4, (v + 1) / 4), q(u / 4, (v + 1) / 4)], B)
    a = b.array(); yy, xx = np.mgrid[0:size, 0:size] / size * 2 * math.pi; stain = sum(m * np.sin(p * xx + f) * np.cos(o * yy + f * 1.7) for p, o, f, m in ((1, 2, 0.3, 1.0), (3, 1, 2.1, 0.8), (2, 5, 4.0, 0.6), (7, 4, 1.2, 0.4), (5, 9, 5.1, 0.35))); a = a * (1.0 + 0.045 * stain)[..., None]; a = a * (1 + r.normal(0, 0.018, (size, size, 1)))
    from PIL import Image, ImageFilter
    height = np.asarray(Image.fromarray((height * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.6)), float) / 255; one = np.ones((size, size)); return dict(albedo=np.clip(a, 0, 1), height=height, rough=one * 0.72, metal=one * 0, ao=one, alpha=one)


def paving_material(mf):
    """Same place in the material table and the same name (footsteps, impacts) as the plain slabs it covers."""
    from mapforge import texgen as tg
    tg.GENERATORS["cw_paving"] = _paving
    return mf.Material("flagstone_stone", gen="cw_paving", params=dict(rev=ck.source_hash(_paving)), tile=12.0, mapping="uv", size=1024, roughness=0.95, metallic=0.0, normal=0.35, bump=0.4)


if __name__ == "__main__":
    import sys
    from PIL import Image
    A = np.concatenate([np.concatenate([p(f(1024, 512).array()) for f, p in CELLS[k:k + 2]], 1) for k in (0, 2, 4, 6)]); Image.fromarray((A * 255).astype(np.uint8)).save(sys.argv[1])
