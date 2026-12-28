"""Painted things for LAST BERTH's second coat: a black sun cut in lino over a red sky, and the hull murals (2 x 4 cells)."""
import math

import numpy as np

import coatkit as ck
from coatkit import Brush, Sky, rgb, smooth, weather
from coat_quarry_art import bone, disc, q, rays, skeleton

INK, BLOOD, RED, EMBER, BONE, CYAN, DEEP, RUST, WINE, GOLD = "#0b0812", "#b0142c", "#ff3b36", "#ff7d40", "#f3e4c8", "#38f0df", "#0f4552", "#8f3322", "#3b0d24", "#ffc04a"
SUN = (204.0, 33.0)


def paint_sky(path):
    s = Sky(); e = s.el; g = s.angle(*SUN); d = s.dir(*SUN); w = smooth(0.05, 1.0, s.side(SUN[0])); W = w[..., None]
    cold = s.ramp([(-90, "#07060d"), (-4, "#1a0b1c"), (0, "#7a1a30"), (7, "#8c1a32"), (18, "#5c1230"), (34, "#300d28"), (60, "#170a1e"), (90, "#0d0716")])
    hot = s.ramp([(-90, "#07060d"), (-4, "#2a0d1c"), (0, "#ff8a45"), (6, "#ff5a3a"), (16, "#d81f36"), (32, "#a01130"), (58, "#4a0c28"), (90, "#170818")]); s.c = cold * (1 - W) + hot * W
    up = np.array([0, 1.0, 0]); a = np.cross(up, d); a /= np.linalg.norm(a); b = np.cross(d, a); ang = np.arctan2(s.x * b[0] + s.y * b[1] + s.z * b[2], s.x * a[0] + s.y * a[1] + s.z * a[2])
    # the whole sky is cut in rings round the black sun: line width is the tone, the knife slips now and then
    slip = 0.55 * s.fbm(3, 2.4) + 0.12 * s.fbm(4, 9.0); step = 2.6; k = (g + slip) / step; tone = np.clip(0.80 - g / 105, 0.10, 0.75) * smooth(-1, 4, e); line = np.abs(k - np.round(k)) * 2; gap = smooth(-0.35, -0.10, s.fbm(8, 3.4)); s.paint("#e8283a", 0.55 * np.clip((tone * 0.62 - line) * step / 2 / 0.10 + 0.5, 0, 1) * gap * smooth(12, 16, g)); s.paint("#0d0716", 0.60 * np.clip((0.30 - np.abs(line - 0.86)) * step / 2 / 0.10, 0, 1) * gap * smooth(26, 60, g) * smooth(2, 12, e))
    # corona: petals of flame, then the disc
    r = np.random.default_rng(6); pet = sum(np.cos(n * ang + p) * m for n, p, m in zip((3, 5, 8, 13, 21, 34), r.uniform(0, 6.28, 6), (1.0, 0.8, 0.8, 0.6, 0.5, 0.35))); L = 8.2 + 2.6 * np.abs(pet) ** 1.25
    s.paint("#ff3a30", np.clip((L * 1.75 - g) / 0.25 + 0.5, 0, 1)); s.paint("#ff8a3e", np.clip((L * 1.28 - g) / 0.2 + 0.5, 0, 1)); s.paint("#ffe9b0", np.clip((L * 0.93 + 0.5 - g) / 0.16 + 0.5, 0, 1)); s.paint("#fffaf0", np.clip((7.75 - g) / 0.12 + 0.5, 0, 1)); s.paint("#07050b", np.clip((7.1 - g) / 0.10 + 0.5, 0, 1))
    s.paint(CYAN, 0.9 * np.clip((0.16 - np.abs(g - 6.55)) / 0.1, 0, 1) * smooth(0.2, 0.9, np.cos(ang + 2.2)))
    for k in range(60):                                                                      # far stars, only where it is dark
        az, el = r.uniform(0, 360), np.degrees(np.arcsin(r.uniform(0.35, 0.99))); q0 = np.hypot((((s.az - az + 180) % 360) - 180) * np.cos(np.radians(e)), e - el); s.paint("#ffd9b8", np.clip((r.choice([0.16, 0.22, 0.34]) - q0) / 0.08 + 0.5, 0, 1) * smooth(38, 60, g))
    for seed, f, lo, hi, thr in ((31, 1.25, 20, 52, 0.05), (57, 1.8, 5, 27, -0.02)):              # cloud: ink with knife-cut highlights
        n = s.fbm(seed, f, 6.0) + 0.28 * s.fbm(seed + 1, f * 3.3, 4.5); z = smooth(lo, lo + 6, e) * smooth(hi, hi - 13, e); d0 = n * 0.5 + 0.34 * z - 0.35 - thr * 0.4 - 0.55 * smooth(17.5, 10.5, g + 2.2 * s.fbm(seed + 9, 4.0)); m = np.clip(d0 / 0.010 + 0.5, 0, 1); s.paint("#0c0713", m)
        t2 = (np.roll(d0, -4, 0) + np.roll(d0, -9, 1)) / 2; rows = np.abs((e + 0.5 * s.fbm(seed + 5, 5.0)) / 1.05 % 1 - 0.5) * 2; lit = smooth(0.11, 0.0, d0) * (0.30 + 0.70 * w); s.paint("#e8283a", m * np.clip((lit * 0.85 - rows) / 0.12, 0, 1)); s.paint(EMBER, m * np.clip((lit * w * 0.50 - rows) / 0.12, 0, 1)); s.paint("#ff6a3a", np.clip((0.007 - np.abs(d0)) / 0.004, 0, 1) * (0.25 + 0.75 * w))
    for k in range(46):                                                                      # gulls that should have left
        t = r.uniform(0, 6.28); R = r.uniform(12, 34); az, el = SUN[0] + R * math.cos(t) / math.cos(math.radians(SUN[1])) * 1.4, SUN[1] + R * math.sin(t) * 0.72 + 3
        if el < 7:
            continue
        z = r.uniform(0.5, 1.25); X = (((s.az - az + 180) % 360) - 180) * math.cos(math.radians(el)); Y = e - el; near = np.hypot(X, Y) < 2.2 * z; X, Y = X * math.cos(t) + Y * math.sin(t) * 0.3, Y - X * 0.15 * math.sin(t); wing = 0.42 * z * np.abs(np.sin(np.clip(np.abs(X) / z, 0, 1) * math.pi)) ; s.paint("#07050b", np.clip((0.13 * z * (1.25 - np.abs(X) / z) - np.abs(Y - wing)) / 0.06 + 0.5, 0, 1) * (np.abs(X) < z) * near)
    ar = np.radians(s.az); hill = sum(np.sin(ar * k + p) / k ** 0.8 for k, p in zip((5, 9, 17, 29), r.uniform(0, 6.28, 4))); s.paint("#12081a", np.clip((0.9 + 0.5 * hill - e) / 0.12 + 0.5, 0, 1)); s.save(path)


# ------------------------------------------------------------------------------------------------ murals
def cut(b, tone, color, step=0.018, angle=0.0, box=(0, 0, 1, 1), wob=0.25, seed=1):
    """Lino hatching: parallel strokes whose width follows tone(x, y)."""
    c, s = math.cos(math.radians(angle)), math.sin(math.radians(angle)); n = int(1.4 / step); r = np.random.default_rng(seed)
    for i in range(-n, n):
        ph = r.uniform(0, 6.28); u = np.linspace(-1.2, 1.2, 160); v = i * step + wob * step * np.sin(u * 14 + ph); x = 0.5 + u * c - v * s; y = 0.25 + u * s + v * c; ok = (x > box[0]) & (x < box[2]) & (y * 2 > box[1]) & (y * 2 < box[3]); w = np.array([max(0.0, min(1.0, tone(a, t * 2))) if o else 0.0 for a, t, o in zip(x, y, ok)]) * step * 0.95
        for k in range(159):
            if w[k] > 0.0012 and w[k + 1] > 0.0012:
                h = np.array([-s, c]) / 2; b.poly(q([(x[k] + h[0] * w[k], y[k] + h[1] * w[k]), (x[k + 1] + h[0] * w[k + 1], y[k + 1] + h[1] * w[k + 1]), (x[k + 1] - h[0] * w[k + 1], y[k + 1] - h[1] * w[k + 1]), (x[k] - h[0] * w[k], y[k] - h[1] * w[k])]), color)


def arm(b, pts, w0, w1, col, suck=BONE, ink=0.012, n=60, side=1):
    p = np.array(ck.spline([(x, y, 0) for x, y in pts], 0.01))[:, :2]; t = np.linspace(0, 1, len(p)); tan = np.gradient(p, axis=0); tan /= np.maximum(np.linalg.norm(tan, axis=1, keepdims=True), 1e-9); nn = np.stack([-tan[:, 1], tan[:, 0]], 1); W = w0 + (w1 - w0) * t ** 0.9
    for extra, c in ((ink, INK), (0, col)):
        A, B = p + nn * (W + extra)[:, None], p - nn * (W + extra)[:, None]; b.poly(q(np.concatenate([A, B[::-1]])), c); disc(b, *p[-1], W[-1] + extra, c)
    for k in range(2, len(p) - 1, 5):
        c = p[k] + nn[k] * W[k] * 0.55 * side; disc(b, *c, W[k] * 0.36, suck, INK, 0.003); disc(b, *c, W[k] * 0.13, INK)


def m_kraken(w, h):
    b = Brush(w, h, BLOOD); rays(b, 0.5, 0.2, 24, BLOOD, "#95102a"); cut(b, lambda x, y: 0.75 * smooth(0.55, 1.0, y), INK, 0.016, 2)
    for k, pts in enumerate(([(0.42, 0.27), (0.30, 0.36), (0.16, 0.33), (0.07, 0.20), (0.13, 0.08), (0.21, 0.13), (0.17, 0.19)], [(0.58, 0.27), (0.70, 0.36), (0.84, 0.33), (0.93, 0.20), (0.87, 0.08), (0.79, 0.13), (0.83, 0.19)], [(0.44, 0.30), (0.36, 0.44), (0.22, 0.47), (0.06, 0.42), (0.02, 0.33)], [(0.56, 0.30), (0.64, 0.44), (0.78, 0.47), (0.94, 0.42), (0.98, 0.33)], [(0.48, 0.32), (0.46, 0.44), (0.38, 0.52)], [(0.52, 0.32), (0.54, 0.44), (0.62, 0.52)])):
        arm(b, pts, 0.042, 0.010, DEEP, CYAN, side=1 if k % 2 else -1)
    b.poly(b.round(q([(0.40, 0.31), (0.37, 0.20), (0.40, 0.07), (0.50, 0.02), (0.60, 0.07), (0.63, 0.20), (0.60, 0.31), (0.50, 0.345)])), DEEP, INK, 0.013); cut(b, lambda x, y: 0.7 * smooth(0.50, 0.62, x) * (((x - 0.5) / 0.115) ** 2 + ((y - 0.33) / 0.31) ** 2 < 0.95), INK, 0.013, 78, (0.38, 0.02, 0.62, 0.66))
    for s in (-1, 1):
        disc(b, 0.5 + s * 0.062, 0.205, 0.036, GOLD, INK, 0.009); b.poly(q([(0.5 + s * 0.062 - 0.026, 0.205), (0.5 + s * 0.062, 0.197), (0.5 + s * 0.062 + 0.026, 0.205), (0.5 + s * 0.062, 0.213)]), INK); b.line(q([(0.5 + s * 0.105, 0.150), (0.5 + s * 0.025, 0.178)]), INK, 0.014)
    return b


def m_mermaid(w, h):
    """A drowned dancer, bones above, scales below."""
    b = Brush(w, h, DEEP); cut(b, lambda x, y: 0.18 + 0.5 * smooth(0.0, 0.9, y), "#0a2c38", 0.018, 0, seed=4); disc(b, 0.60, 0.17, 0.145, "#1b7f86"); disc(b, 0.60, 0.17, 0.118, CYAN)
    tail = [(0.555, 0.30), (0.50, 0.40), (0.40, 0.45), (0.28, 0.43), (0.20, 0.35)]; arm(b, tail, 0.052, 0.018, RED, GOLD, 0.012); b.poly(b.round(q([(0.205, 0.36), (0.10, 0.36), (0.045, 0.27), (0.12, 0.29), (0.17, 0.20), (0.215, 0.22), (0.225, 0.33)])), RED, INK, 0.012)
    skeleton(b, 0.56, 0.29, 0.34, 0.10, ((-0.38, -0.44, -0.44, -0.78), (0.40, -0.30, 0.62, -0.52)), ((0, 0.05, 0, 0.05), (0, 0.05, 0, 0.05)), 1); arm(b, [(0.555, 0.285), (0.548, 0.31), (0.53, 0.35)], 0.056, 0.050, RED, GOLD, 0.008)
    for x, y, r in ((0.86, 0.38, 0.030), (0.90, 0.27, 0.018), (0.83, 0.20, 0.012), (0.12, 0.12, 0.022), (0.17, 0.06, 0.013), (0.92, 0.10, 0.024)):
        disc(b, x, y, r, "#1b7f86", CYAN, 0.005); disc(b, x - r * 0.3, y - r * 0.35, r * 0.2, "#ffffff")
    return b


def m_anchor(w, h):
    b = Brush(w, h, GOLD); rays(b, 0.5, 0.25, 21, GOLD, EMBER); cut(b, lambda x, y: 0.7 * smooth(0.30, 0.5, abs(x - 0.5)), RED, 0.017, 90, seed=6); disc(b, 0.5, 0.24, 0.20, BLOOD, INK, 0.012)
    for c, k in ((INK, 0.016), (BONE, 0.0)):
        b.line(q([(0.5, 0.10), (0.5, 0.42)]), c, 0.040 + 2 * k); t = np.linspace(0.12, math.pi - 0.12, 24); b.line(q([(0.5 + 0.155 * math.cos(a), 0.285 + 0.145 * math.sin(a)) for a in t]), c, 0.036 + 2 * k); b.line(q([(0.40, 0.155), (0.60, 0.155)]), c, 0.026 + 2 * k)
        for s in (-1, 1):
            b.poly(q([(0.5 + s * (0.153 - 0.05), 0.31 + k * 0), (0.5 + s * (0.158 + k), 0.225 - k), (0.5 + s * (0.153 + 0.052 + k), 0.325 + k * 0.6)]), c)
    disc(b, 0.5, 0.075, 0.034, INK); disc(b, 0.5, 0.075, 0.026, BONE); disc(b, 0.5, 0.075, 0.012, BLOOD); arm(b, [(0.66, 0.50), (0.60, 0.42), (0.47, 0.37), (0.42, 0.29), (0.54, 0.24), (0.585, 0.17), (0.47, 0.115), (0.40, 0.05)], 0.028, 0.008, DEEP, CYAN, 0.010)
    for x, y in ((0.13, 0.13), (0.87, 0.13), (0.13, 0.38), (0.87, 0.38)):
        bone(b, (x - 0.045, y - 0.045), (x + 0.045, y + 0.045), 0.020); bone(b, (x - 0.045, y + 0.045), (x + 0.045, y - 0.045), 0.020); disc(b, x, y, 0.034, BONE, INK, 0.006); disc(b, x - 0.012, y - 0.003, 0.009, INK); disc(b, x + 0.012, y - 0.003, 0.009, INK); b.line(q([(x - 0.010, y + 0.018), (x + 0.010, y + 0.018)]), INK, 0.005)
    return b


def m_lantern(w, h):
    """Something with a lamp."""
    b = Brush(w, h, INK); cut(b, lambda x, y: 0.55 * max(0.0, 1 - math.hypot(x - 0.17, (y - 0.36) / 2) / 0.55), CYAN, 0.015, 20, seed=9); body = [(0.27, 0.23), (0.40, 0.09), (0.60, 0.06), (0.78, 0.13), (0.88, 0.25), (0.78, 0.37), (0.60, 0.45), (0.38, 0.45), (0.25, 0.39), (0.40, 0.31)]
    b.poly(q([(0.84, 0.25), (0.99, 0.10), (0.955, 0.25), (0.99, 0.41)]), WINE, RED, 0.007); b.poly(b.round(q(body)), WINE, RED, 0.009); cut(b, lambda x, y: 0.8 * smooth(0.55, 0.85, y) * (((x - 0.60) / 0.25) ** 2 + ((y - 0.52) / 0.36) ** 2 < 1), RED, 0.013, -8, seed=3)
    b.poly(q([(0.27, 0.235), (0.47, 0.235), (0.56, 0.30), (0.45, 0.375), (0.27, 0.385), (0.40, 0.31)]), "#05040a")
    for k in range(6):
        x = 0.275 + 0.042 * k; b.poly(q([(x, 0.228), (x + 0.028, 0.232), (x + 0.012, 0.300 + 0.02 * (k % 2))]), BONE, INK, 0.003); b.poly(q([(x + 0.008, 0.388), (x + 0.034, 0.382), (x + 0.020, 0.325 - 0.015 * (k % 2))]), BONE, INK, 0.003)
    disc(b, 0.50, 0.155, 0.044, BONE, INK, 0.007); disc(b, 0.488, 0.160, 0.018, INK); an = [(0.46, 0.085), (0.36, 0.015), (0.22, 0.04), (0.17, 0.13)]; b.line(q(an), RED, 0.011); disc(b, 0.17, 0.18, 0.066, "#0f6a6a"); disc(b, 0.17, 0.18, 0.046, CYAN); disc(b, 0.17, 0.18, 0.026, "#eafffb")
    return b


def m_wave(w, h):
    """The big one, with fingers."""
    b = Brush(w, h, EMBER); rays(b, 0.72, 0.16, 20, EMBER, "#ff9550"); disc(b, 0.72, 0.16, 0.085, INK); disc(b, 0.72, 0.16, 0.10, INK, "#fff3d0", 0.012)
    for k, (c, y0) in enumerate((("#1b7f86", 0.0), (DEEP, 0.075), (INK, 0.15))):
        crest = [(-0.02, 0.52), (-0.02, 0.22 + y0), (0.08, 0.12 + y0), (0.22, 0.055 + y0), (0.36, 0.08 + y0), (0.44, 0.165 + y0), (0.38, 0.14 + y0), (0.30, 0.17 + y0), (0.29, 0.25 + y0), (0.36, 0.33 + y0 * 0.6), (0.52, 0.38 + y0 * 0.4), (0.75, 0.36 + y0 * 0.4), (1.02, 0.40 + y0 * 0.3), (1.02, 0.52)]; b.poly(b.round(q(crest)), c, INK, 0.011)
        for j in range(6):
            x = 0.27 + 0.030 * j; y = 0.065 + y0 + 0.018 * j; b.poly(b.round(q([(x, y), (x + 0.025, y + 0.004), (x + 0.040, y + 0.05), (x + 0.022, y + 0.075), (x + 0.018, y + 0.045)])), BONE if k < 2 else CYAN, INK, 0.004)
    cut(b, lambda x, y: 0.5 * smooth(0.6, 1.0, y), CYAN, 0.020, 4, (0, 0.6, 1, 1), 0.5, 7)
    return b


def m_teeth(w, h):
    b = Brush(w, h, RED); cut(b, lambda x, y: 0.4, "#c81e2e", 0.018, 35, seed=2)
    b.poly(q([(0, 0.17), (1, 0.17), (1, 0.36), (0, 0.36)]), INK)
    for k in range(11):
        x = k / 10; b.poly(q([(x - 0.052, 0.10), (x + 0.052, 0.10), (x, 0.285)]), BONE, INK, 0.010); b.poly(q([(x + 0.05 - 0.052, 0.43), (x + 0.05 + 0.052, 0.43), (x + 0.05, 0.245)]), BONE, INK, 0.010)
    b.poly(q([(0, 0), (1, 0), (1, 0.115), (0, 0.115)]), RED, INK, 0.010); b.poly(q([(0, 0.415), (1, 0.415), (1, 0.5), (0, 0.5)]), RED, INK, 0.010); return b


def m_suckers(w, h):
    b = Brush(w, h, DEEP)
    for j in range(4):
        for i in range(9):
            x, y = (i + 0.5 * (j % 2)) / 8, 0.06 + j * 0.128; r = 0.052 - 0.004 * (j % 2); disc(b, x, y, r, INK); disc(b, x, y, r * 0.86, CYAN if (i + j) % 4 == 0 else "#1b7f86"); disc(b, x, y, r * 0.56, INK); disc(b, x, y, r * 0.40, DEEP)
    return b


def m_stripes(w, h):
    b = Brush(w, h, BONE)
    for k in range(0, 9, 2):
        b.poly(q([(0, 0.0556 * k), (1, 0.0556 * k), (1, 0.0556 * (k + 1)), (0, 0.0556 * (k + 1))]), BLOOD)
    cut(b, lambda x, y: 0.45 * smooth(0.3, 1.0, y), INK, 0.017, 90, seed=5); return b


CELLS = [(m_kraken, lambda a: weather(a, 31, "none", "#7a4030", 0.40)), (m_mermaid, lambda a: weather(a, 32, "none", "#7a4030", 0.40)), (m_anchor, lambda a: weather(a, 33, "none", "#7a4030", 0.40)), (m_lantern, lambda a: weather(a, 34, "none", "#7a4030", 0.40)),
         (m_wave, lambda a: weather(a, 35, "none", "#7a4030", 0.40)), (m_teeth, lambda a: weather(a, 36, "sheet", "#7a4030", 0.32)), (m_suckers, lambda a: weather(a, 37, "sheet", "#7a4030", 0.32)), (m_stripes, lambda a: weather(a, 38, "sheet", "#7a4030", 0.32))]


def mural_material(mf):
    rev = ck.atlas_texture("lb_murals", CELLS, 2, 4, (1536, 1536), open(__file__).read())
    return mf.Material("coat_mural_metal", gen="lb_murals", params=dict(rev=rev), tile=1.0, size=1536, roughness=1.0, metallic=0.0, normal=0.0)


if __name__ == "__main__":
    import sys
    from PIL import Image
    A = np.concatenate([np.concatenate([p(f(1024, 512).array()) for f, p in CELLS[k:k + 2]], 1) for k in (0, 2, 4, 6)]); Image.fromarray((A * 255).astype(np.uint8)).save(sys.argv[1])
