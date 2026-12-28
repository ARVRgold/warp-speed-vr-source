"""Painted things for SPILLWAY's second coat: a woodblock evening with ink rain, eight murals (2 x 4 cells) and the
base map's own surfaces in new ink: cream concrete, wave-scale roads, gorge walls cut as waves, a lake of marbled ink."""
import math

import numpy as np

import coatkit as ck
from coatkit import Brush, Sky, nz, rgb, smooth, tg, weather
from coat_quarry_art import disc, q

INK, NAVY, ULTRA, BLUE, CYAN, PALE = "#0c1030", "#18206a", "#2334b8", "#2f62ee", "#48d2ff", "#c4ecff"
TANG, APRICOT, CREAM, CORAL, RUSSET = "#ff7a1c", "#ffb25e", "#ffeccb", "#ff4f3e", "#a8380f"
SUN = (190.0, 30.0)


# ------------------------------------------------------------------------------------------------ sky
def paint_sky(path):
    """Tangerine below, a belt of rain cloud above it, and rain that falls as ink strokes across the light."""
    s = Sky(); e = s.el; g = s.angle(*SUN); w = smooth(0.0, 1.0, s.side(SUN[0])); W = w[..., None]; r = np.random.default_rng(12)
    north = s.ramp([(-90, "#101a5c"), (-1.6, "#22309a"), (-0.6, "#ff9a4a"), (0.5, "#ffd596"), (6, "#ffbc6c"), (15, "#ff9238"), (27, "#ff7120"), (40, "#e2521c"), (90, "#1a2170")])
    south = s.ramp([(-90, "#101a5c"), (-1.6, "#22309a"), (-0.6, "#ffd48c"), (0.5, "#fff0c6"), (7, "#ffe0a0"), (17, "#ffb75c"), (30, "#ff8a30"), (42, "#ee5f20"), (90, "#1a2170")]); s.c = north * (1 - W) + south * W
    grain = 0.5 + 0.5 * np.sin((e + 0.9 * s.fbm(3, 2.0, 3.0) + 0.25 * s.fbm(4, 7.0, 4.0)) * 5.2); s.paint(TANG, 0.10 * smooth(0.55, 0.9, grain) * smooth(2, 9, e))        # the grain of the block
    # the sun: one big flat disc with a bokashi edge
    s.paint("#fff6dc", 0.75 * np.clip((9.6 - g) / 0.2 + 0.5, 0, 1)); s.paint(CORAL, np.clip((8.6 - g) / 0.14 + 0.5, 0, 1)); s.paint("#ff8a4c", np.clip((8.6 - g) / 0.14 + 0.5, 0, 1) * smooth(33, 22, e))
    s.paint(CORAL, 0.8 * s.halftone(0.55 * smooth(26, 10, g) * smooth(4, 12, e), 1.5) * (g > 9.9))
    # cloud belt: three flat layers with round bellies, each darker and higher
    ar = np.radians(s.az)
    for k, (base, amp, col, edge, seed) in enumerate(((27.0, 6.5, "#4d74e6", "#a9d8ff", 5), (33.0, 6.0, "#2a43c4", "#5b8cf2", 6), (40.0, 5.5, "#1b2788", "#3450cc", 7))):
        rr = np.random.default_rng(seed); prof = np.full_like(s.az, 90.0); n = 34 - 4 * k
        swell = sum(np.sin(ar * f + p) / f ** 0.7 for f, p in zip((2, 3, 5), rr.uniform(0, 6.28, 3))) * 0.42
        for i in range(n):                                                                    # each belly is a disc hanging in the belt
            a0 = (i + rr.uniform(0.1, 0.9)) / n * 360; rad = rr.uniform(8, 15) * (1 - 0.1 * k); d = ((s.az - a0 + 180) % 360) - 180; h = np.sqrt(np.clip(1 - (d / rad) ** 2, 0, 1)); prof = np.where(np.abs(d) < rad, np.minimum(prof, base + 6 - rr.uniform(0.35, 1.0) * amp * h * 1.25), prof)
        prof = np.minimum(prof, base + 7.5) + 3.2 * swell + (5.0 if k == 0 else 3.0) * smooth(26, 8, np.abs(((s.az - SUN[0] + 180) % 360) - 180))
        m = np.clip((e - prof) / 0.12 + 0.5, 0, 1); s.paint(col, m); s.paint(edge, m * np.clip((0.62 - (e - prof)) / 0.10, 0, 1)); s.paint(edge, m * 0.8 * np.clip((0.16 - np.abs(e - prof - 1.7)) / 0.10, 0, 1) * smooth(-0.1, 0.2, s.fbm(seed + 20, 3.0)))
        s.paint((PALE, "#4d74e6", "#2a43c4")[k], m * s.halftone(0.50 * smooth(5.5, 0.5, e - prof), 1.15))
    s.paint("#141c66", smooth(48, 62, e)); s.paint(INK, 0.92 * smooth(60, 86, e))                # the dark strip every print has along its top
    n = s.fbm(41, 1.6, 3.0); s.paint("#2a43c4", 0.55 * np.clip((np.abs(((n * 5) % 1) - 0.5) * -1 + 0.07) / 0.04, 0, 1) * smooth(50, 58, e))
    # rain: three curtains of slanted strokes, thick where the cloud is torn, thin over the light in the north
    gust = smooth(-0.35, 0.45, s.fbm(51, 1.5)); hole = 0.45 + 0.55 * gust
    for step, width, period, lean, col, a, seed in ((1.05, 0.085, 15.0, 0.30, NAVY, 0.62, 3), (1.9, 0.13, 22.0, 0.33, ULTRA, 0.85, 4), (3.7, 0.17, 27.0, 0.27, "#fff4d8", 0.80, 5)):
        cells = int(round(360 / step)); rr = np.random.default_rng(seed); u = (s.az + e * lean) / 360 * cells; i = np.floor(u).astype(int) % cells; off, ph, ln, on = rr.uniform(-0.32, 0.32, cells), rr.uniform(0, 1, cells), rr.uniform(0.18, 0.62, cells), rr.uniform(0, 1, cells)
        t = (e / period + ph[i]) % 1; live = (t < ln[i]) & (on[i] < 0.35 + 0.65 * gust); taper = np.clip(np.minimum(t, ln[i] - t) * period / 1.6, 0, 1); s.paint(col, a * hole * live * np.clip((width * (0.35 + 0.65 * taper) - np.abs(u - np.floor(u) - 0.5 - off[i]) * step * np.cos(np.radians(e))) / 0.10 + 0.5, 0, 1) * smooth(0.8, 3.0, e) * smooth(56, 40, e))
    # far ridges, three plates of blue that get paler with distance
    for col, h0, amp, seed in (("#8f9ee8", 2.7, 1.5, 61), ("#5068d6", 1.7, 1.2, 62), ("#2b3cae", 0.8, 0.8, 63)):
        rr = np.random.default_rng(seed); hill = sum(np.abs(np.sin(ar * f / 2 + p)) / f ** 0.75 for f, p in zip((7, 13, 24, 41), rr.uniform(0, 6.28, 4))); s.paint(col, np.clip((h0 + amp * (1.35 - hill) * 1.5 - e) / 0.10 + 0.5, 0, 1)); s.paint(col, (e < 0.2) * 1.0)
    s.save(path)


# ------------------------------------------------------------------------------------------------ murals
def fade(b, y0, y1, c0, c1, n=40):
    """Bokashi: the ink wiped off the block from one edge to the other."""
    a, z = rgb(c0), rgb(c1)
    for k in range(n):
        t = k / (n - 1); b.poly(q([(0, y0 + (y1 - y0) * k / n), (1, y0 + (y1 - y0) * k / n), (1, y0 + (y1 - y0) * (k + 1.1) / n), (0, y0 + (y1 - y0) * (k + 1.1) / n)]), a * (1 - t) + z * t)


def rain(b, n, col, w=0.004, seed=1, L=(0.07, 0.2), lean=0.16):
    r = np.random.default_rng(seed)
    for _ in range(n):
        x, y, l = r.uniform(-0.05, 1.1), r.uniform(-0.1, 0.5), r.uniform(*L); b.poly(q([(x, y), (x + w, y), (x - l * lean + w * 0.3, y + l), (x - l * lean, y + l)]), col)


def swell(b, y0, h, n, phase, fill, lip, seed=0, ink=0.008):
    """A row of rollers with foam on the lip."""
    x = np.linspace(-0.02, 1.02, 240); t = (x * n + phase) % 1; y = y0 - h * (1 - np.abs(2 * t - 1) ** 1.7); pts = list(zip(x, y)); b.poly(q(pts + [(1.02, 0.52), (-0.02, 0.52)]), fill); b.line(q(pts), INK, ink * 2.4); b.line(q([(a, c + ink) for a, c in pts]), lip, ink * 1.5)
    for k in range(1, 4):
        b.line(q([(a, c + ink * 1.5 + k * h * 0.26) for a, c in zip(x, y)]), (BLUE if fill != BLUE else CYAN), ink * (0.75 - 0.13 * k))


def tear(b, x, y, s, fill=CYAN, ink=INK, w=0.007, shine=True):
    a = np.linspace(-0.5 * math.pi + 0.72, 1.5 * math.pi - 0.72, 26); pts = [(x + s * math.cos(t), y + s * math.sin(t)) for t in a] + [(x, y - s * 2.35)]; b.poly(q(pts), fill, ink, w)
    if shine:
        b.line(q([(x - s * 0.52, y + s * 0.05), (x - s * 0.36, y + s * 0.46)]), "#ffffff", s * 0.17)


def m_duck(w, h):
    """The one who likes the flood."""
    b = Brush(w, h, APRICOT); fade(b, 0, 0.34, TANG, CREAM); disc(b, 0.77, 0.17, 0.095, CORAL); rain(b, 90, ULTRA, 0.0045, 3); swell(b, 0.345, 0.045, 5, 0.3, BLUE, CREAM)
    for k in range(6):                                                                       # mohawk
        a = -2.35 + 0.31 * k; L = (0.10, 0.125, 0.14, 0.14, 0.125, 0.10)[k]; cx, cy = 0.40, 0.165; t = np.array([math.cos(a), math.sin(a)]); n = np.array([-t[1], t[0]]); p = np.array([cx, cy]); b.poly(q([p + t * 0.055 + n * 0.024, p + t * (0.055 + L), p + t * 0.055 - n * 0.024]), (ULTRA, CYAN)[k % 2], INK, 0.009)
    b.poly(b.round(q([(0.36, 0.25), (0.30, 0.30), (0.33, 0.395), (0.46, 0.425), (0.62, 0.40), (0.725, 0.30), (0.735, 0.225), (0.65, 0.275), (0.52, 0.265), (0.455, 0.235)])), "#ffc22e", INK, 0.013); disc(b, 0.395, 0.175, 0.083, "#ffc22e", INK, 0.013); b.poly(b.round(q([(0.45, 0.30), (0.50, 0.365), (0.60, 0.35), (0.655, 0.295), (0.56, 0.305)])), APRICOT, INK, 0.009)
    b.poly(q([(0.33, 0.165), (0.225, 0.185), (0.33, 0.200)]), CORAL, INK, 0.008); b.poly(q([(0.33, 0.200), (0.245, 0.215), (0.335, 0.226)]), RUSSET, INK, 0.007); disc(b, 0.385, 0.155, 0.030, "#ffffff", INK, 0.007); disc(b, 0.375, 0.157, 0.013, INK); b.line(q([(0.345, 0.105), (0.415, 0.128)]), INK, 0.013); swell(b, 0.425, 0.040, 4, 0.75, ULTRA, CREAM, ink=0.009); return b


def m_snorkel(w, h):
    """A fish that does not trust the water."""
    b = Brush(w, h, ULTRA); fade(b, 0, 0.5, BLUE, NAVY)
    for k in range(5):
        b.line(q([(x, 0.075 + 0.095 * k + 0.012 * math.sin(x * 26 + k * 1.7)) for x in np.linspace(-0.02, 1.02, 90)]), CYAN if k == 0 else ULTRA, 0.010 if k == 0 else 0.008)
    b.line(q([(0.335, 0.215), (0.300, 0.10), (0.305, 0.02)]), INK, 0.050); b.line(q([(0.335, 0.215), (0.300, 0.10), (0.305, 0.02)]), CORAL, 0.028)
    b.poly(q([(0.70, 0.26), (0.92, 0.12), (0.875, 0.26), (0.93, 0.41)]), CORAL, INK, 0.012); b.poly(b.round(q([(0.40, 0.17), (0.54, 0.055), (0.66, 0.16)])), CORAL, INK, 0.011)
    b.poly(b.round(q([(0.165, 0.275), (0.25, 0.165), (0.43, 0.115), (0.61, 0.165), (0.75, 0.262), (0.61, 0.375), (0.43, 0.425), (0.25, 0.38)])), TANG, INK, 0.014)
    for i in range(4):
        for j in range(5):
            x, y = 0.475 + 0.055 * i, 0.185 + 0.044 * j + 0.022 * (i % 2)
            if abs(y - 0.265) < 0.105 - 0.10 * max(0, x - 0.50):
                t = np.linspace(-1.35, 1.35, 10); b.line(q([(x + 0.026 * math.cos(a), y + 0.021 * math.sin(a)) for a in t]), RUSSET, 0.007)
    disc(b, 0.315, 0.245, 0.092, INK); disc(b, 0.315, 0.245, 0.075, PALE); disc(b, 0.300, 0.250, 0.036, "#ffffff", INK, 0.007); disc(b, 0.290, 0.254, 0.016, INK); b.line(q([(0.395, 0.225), (0.45, 0.20)]), INK, 0.014); b.line(q([(0.19, 0.335), (0.235, 0.318), (0.285, 0.345)]), INK, 0.013)
    for x, y, r in ((0.12, 0.21, 0.020), (0.085, 0.13, 0.013), (0.13, 0.07, 0.024), (0.83, 0.075, 0.018), (0.88, 0.45, 0.022)):
        disc(b, x, y, r, BLUE, PALE, 0.006)
    return b


def m_umbrella(w, h):
    """Broken in the first gust, carried on anyway."""
    b = Brush(w, h, CREAM); fade(b, 0, 0.5, CYAN, CREAM); rain(b, 170, ULTRA, 0.005, 9, (0.08, 0.24), 0.28); cx, cy = 0.48, 0.235
    b.line(q([(cx, cy - 0.02), (cx + 0.045, 0.43)]), INK, 0.022); t = np.linspace(0, math.pi, 14); b.line(q([(cx + 0.045 + 0.032 - 0.032 * math.cos(a), 0.43 + 0.030 * math.sin(a)) for a in t]), INK, 0.022)
    R = np.array([[-0.335, -0.035], [-0.235, -0.150], [-0.105, -0.205], [0.045, -0.212], [0.185, -0.172], [0.300, -0.075], [0.345, 0.055]]); P = np.array([cx, cy])
    for k in range(6):
        a, z = P + R[k], P + R[k + 1]; m = P + (R[k] + R[k + 1]) / 2 * 0.80; b.poly(q([P, a, m, z]), (CORAL, CREAM)[k % 2] if k != 4 else NAVY, INK, 0.010)
    for v in R:
        b.line(q([P, P + v * 1.05]), INK, 0.008); disc(b, *(P + v * 1.05), 0.010, INK)
    b.poly(q([(0.855, 0.02), (0.77, 0.20), (0.825, 0.20), (0.785, 0.36), (0.925, 0.155), (0.865, 0.155), (0.925, 0.02)]), TANG, INK, 0.010); swell(b, 0.485, 0.028, 7, 0.1, ULTRA, CREAM, ink=0.006); return b


def m_house(w, h):
    """Up to its nose in it."""
    b = Brush(w, h, TANG); fade(b, 0, 0.36, CORAL, APRICOT); rain(b, 70, NAVY, 0.004, 5)
    b.poly(q([(0.30, 0.20), (0.70, 0.20), (0.70, 0.52), (0.30, 0.52)]), CREAM, INK, 0.013); b.poly(q([(0.25, 0.215), (0.375, 0.045), (0.625, 0.045), (0.75, 0.215)]), ULTRA, INK, 0.013); b.poly(q([(0.58, 0.06), (0.58, 0.0), (0.635, 0.0), (0.635, 0.075)]), CORAL, INK, 0.010)
    for k in range(1, 4):
        y = 0.045 + 0.042 * k; b.line(q([(0.375 - 0.125 * k / 4 + 0.006, y), (0.625 + 0.125 * k / 4 - 0.006, y)]), NAVY, 0.007)
    for x in (0.405, 0.595):
        disc(b, x, 0.275, 0.050, "#ffffff", INK, 0.011); disc(b, x, 0.262, 0.017, INK); b.line(q([(x - 0.055, 0.214 + (0.022 if x < 0.5 else 0.0)), (x + 0.055, 0.214 + (0.0 if x < 0.5 else 0.022))]), INK, 0.015); tear(b, x + (0.030 if x > 0.5 else -0.030), 0.348, 0.017)
    b.poly(b.round(q([(0.445, 0.355), (0.50, 0.325), (0.555, 0.355), (0.565, 0.42), (0.435, 0.42)])), INK); b.poly(q([(0.465, 0.345), (0.495, 0.335), (0.480, 0.367)]), "#ffffff"); b.poly(q([(0.505, 0.335), (0.535, 0.345), (0.520, 0.367)]), "#ffffff")
    swell(b, 0.425, 0.034, 6, 0.0, CYAN, "#ffffff", ink=0.008); swell(b, 0.475, 0.030, 5, 0.5, BLUE, CREAM, ink=0.008)
    b.poly(q([(0.13, 0.44), (0.165, 0.33), (0.20, 0.44)]), NAVY, INK, 0.010); b.poly(q([(0.84, 0.455), (0.87, 0.365), (0.905, 0.455)]), NAVY, INK, 0.010); return b


def eye(b, x, y, r, look, iris, lid=0.0):
    t = np.linspace(0, math.pi, 22); up = [(x - r * 1.75 * math.cos(a), y - r * (1 - lid) * math.sin(a) ** 0.85) for a in t]; lo = [(x + r * 1.75 * math.cos(a), y + r * 0.80 * math.sin(a) ** 0.85) for a in t]; b.poly(q(up + lo), "#fff8ea", INK, 0.012); disc(b, x + look * r * 0.5, y, r * 0.66, iris, INK, 0.009); disc(b, x + look * r * 0.5, y, r * 0.32, INK); disc(b, x + look * r * 0.5 - r * 0.2, y - r * 0.24, r * 0.12, "#ffffff"); b.line(q(up), INK, 0.021)


def m_eyes(w, h):
    b = Brush(w, h, CORAL); b.dots(lambda x, y: 0.55 * smooth(0.2, 1.0, y), TANG, 0.022)
    for k, (x, y, r, l, c, d) in enumerate(((0.17, 0.135, 0.070, 0.6, BLUE, 0.0), (0.50, 0.105, 0.058, -0.5, TANG, 0.35), (0.825, 0.145, 0.075, -0.6, CYAN, 0.0), (0.33, 0.310, 0.062, 0.2, CYAN, 0.25), (0.665, 0.325, 0.066, -0.2, BLUE, 0.0), (0.045, 0.360, 0.050, 0.5, TANG, 0.4), (0.965, 0.375, 0.046, -0.5, TANG, 0.0))):
        for dx, L in ((-0.6, 0.10), (0.35, 0.17)):
            xx = x + dx * r; b.line(q([(xx, y + r * 0.55), (xx, y + r * 0.55 + L)]), INK, 0.028); b.line(q([(xx, y + r * 0.55), (xx, y + r * 0.55 + L)]), CYAN, 0.014); disc(b, xx, y + r * 0.55 + L, 0.018, CYAN, INK, 0.007)
        eye(b, x, y, r, l, c, d)
    return b


def m_scales(w, h):
    """Seigaiha, the sea the way the old printers cut it, in three inks."""
    b = Brush(w, h, NAVY); R = 0.125 / 2 * 1.15
    for j in range(-1, 18):
        for i in range(-1, 10):
            x, y = (i + 0.5 * (j % 2)) * 0.125, 0.035 + j * 0.0315; k = (i * 7 + j * 5) % 11; cols = (INK, CREAM, ULTRA, CREAM, TANG if k == 0 else BLUE, CREAM, NAVY) if k != 4 else (INK, CREAM, CORAL, CREAM, TANG, CREAM, CORAL)
            for c, f in zip(cols, (1.06, 1.0, 0.84, 0.62, 0.50, 0.28, 0.17)):
                disc(b, x, y, R * f, c)
    return b


def m_drops(w, h):
    b = Brush(w, h, ULTRA); fade(b, 0, 0.5, ULTRA, CYAN)
    for j in range(4):
        for i in range(-1, 10):
            x, y = (i + 0.5 * (j % 2)) / 8 + 0.02, 0.070 + 0.125 * j; tear(b, x, y + 0.012, 0.032 - 0.004 * (j % 2), (CREAM, TANG, CREAM, CORAL, CREAM)[(i * 2 + j) % 5], INK, 0.008, False)
    return b


def m_stripes(w, h):
    """Hazard stripes with a shark's idea of a good time under them."""
    b = Brush(w, h, TANG)
    for k in range(-3, 12):
        b.poly(q([(k * 0.125, 0.5), (k * 0.125 + 0.0625, 0.5), (k * 0.125 + 0.0625 + 0.21, 0), (k * 0.125 + 0.21, 0)]), NAVY)
    b.poly(q([(0, 0.155), (1, 0.155), (1, 0.345), (0, 0.345)]), INK)
    for k in range(13):
        x = k / 12; b.poly(q([(x - 0.043, 0.150), (x + 0.043, 0.150), (x, 0.262)]), CREAM, INK, 0.009); b.poly(q([(x + 0.0417 - 0.043, 0.352), (x + 0.0417 + 0.043, 0.352), (x + 0.0417, 0.238)]), CREAM, INK, 0.009)
    for y in (0.150, 0.352):
        b.line(q([(0, y), (1, y)]), CORAL, 0.026)
    return b


CELLS = [(m_duck, lambda a: weather(a, 51, "none", "#c9b896", 0.30)), (m_snorkel, lambda a: weather(a, 52, "none", "#c9b896", 0.30)), (m_umbrella, lambda a: weather(a, 53, "none", "#c9b896", 0.30)), (m_house, lambda a: weather(a, 54, "none", "#c9b896", 0.30)),
         (m_eyes, lambda a: weather(a, 55, "none", "#c9b896", 0.30)), (m_scales, lambda a: weather(a, 56, "none", "#c9b896", 0.22)), (m_drops, lambda a: weather(a, 57, "none", "#c9b896", 0.22)), (m_stripes, lambda a: weather(a, 58, "none", "#c9b896", 0.22))]


def mural_material(mf):
    rev = ck.atlas_texture("sw_murals", CELLS, 2, 4, (2048, 2048), open(__file__).read())
    return mf.Material("coat_mural_metal", gen="sw_murals", params=dict(rev=rev), tile=1.0, size=2048, roughness=1.0, metallic=0.0, normal=0.0)


# ------------------------------------------------------------------------------------------------ the base map's surfaces
def _scales(size=512, seed=0, a="#1b2470", b="#2f49cc", line="#f3e2c2", worn="#5a5a86", accent="#ff7a1c", n=4, wear=0.5, rev=0, **_):
    """Wave scales printed on a road and driven over for years. n scales across the tile."""
    X, Y = nz.grid(size); jx = nz.tile_fbm(size, 5, 3, seed=seed + 1) * 0.004; x, y = (X + jx) * n, (1 - Y + jx) * n * 4.0; best = np.full(X.shape, 9.0); pick = np.zeros(X.shape, int)
    for j in range(0, 4):                                                                    # the lowest row that covers a point wins
        row = np.floor(y) - j; off = 0.5 * np.mod(row, 2); cx = np.round(x - off) + off; d = np.hypot(x - cx, (y - row) * 0.25) / 0.56; hit = d < 1.0; best = np.where(hit, d, best); pick = np.where(hit, (np.mod(cx, n) * 13 + np.mod(row, 4 * n) * 7).astype(int), pick)
    d = np.where(best > 1, 1.0, best); ring = np.zeros(X.shape)
    for f in (0.93, 0.64, 0.34):
        ring = np.maximum(ring, tg.smooth(0.055, 0.030, np.abs(d - f)))
    m = tg.n01(size, 4, 5, seed + 2, warp=0.7); fine = tg.n01(size, 44, 3, seed + 3); c = tg.mix(tg.rgb(a) * np.ones(X.shape + (3,)), tg.rgb(b), np.clip(1.15 - d, 0, 1) * 0.9); c = tg.mix(c, tg.rgb(accent) * np.ones_like(c), ((pick % 23 == 0) & (best < 1)) * tg.smooth(0.95, 0.85, d) * 0.9)
    c = tg.mix(c, tg.rgb(line) * np.ones_like(c), ring * (0.55 + 0.45 * tg.smooth(0.30, 0.55, m))); lost = tg.smooth(0.70 - 0.25 * wear, 0.80 - 0.25 * wear, tg.n01(size, 3, 5, seed + 5, warp=1.0) + 0.12 * (fine - 0.5)); c = tg.mix(c, tg.rgb(worn) * (0.75 + 0.5 * m[..., None]), lost * 0.8)
    cr = tg._cracks(size, seed + 6, density=6, width=0.005); c = c * (0.86 + 0.24 * fine[..., None]) * (1 - 0.6 * cr[..., None]); return tg.out(c, 0.3 * m + 0.2 * fine + 0.15 * ring - 0.6 * cr, 0.82 - 0.2 * ring, 0.0, 1 - 0.3 * cr)


def _waves(size=512, seed=0, rev=0, **_):
    """Gorge walls as a printer would cut a storm: long combed swells with cream foam lines and now and then a coral one."""
    X, Y = nz.grid(size); wob = 0.050 * np.sin(2 * np.pi * (X + 0.10 * np.sin(2 * np.pi * Y))) + 0.018 * np.sin(2 * np.pi * (3 * X + Y)) + 0.05 * nz.tile_fbm(size, 2, 3, seed=seed); v = np.mod(Y + wob, 1.0) * 6; k = np.floor(v).astype(int) % 6; f = v - np.floor(v)
    pal = np.array([rgb(c) for c in ("#2334b8", "#18206a", "#2f62ee", "#1d2a92", "#ff7f48", "#2a43c4")]); low = np.array([rgb(c) for c in ("#3a5ae0", "#2334b8", "#7cc4ff", "#2f49cc", "#ffc07a", "#4d74e6")]); c = pal[k] * (1 - f[..., None]) + low[k] * f[..., None]
    comb = np.abs(((v * 4.0 + 0.5 * nz.tile_fbm(size, 4, 2, seed=seed + 1)) % 1) - 0.5) * 2; c = tg.mix(c, pal[k] * 0.72, tg.smooth(0.70, 0.92, comb) * 0.65); foam = tg.smooth(0.080, 0.045, np.minimum(f, 1 - f)); c = tg.mix(c, rgb(CREAM) * np.ones_like(c), foam * (0.35 + 0.65 * tg.smooth(0.35, 0.6, tg.n01(size, 4, 3, seed + 2))))
    g = tg.n01(size, 22, 4, seed + 3); m = tg.n01(size, 3, 5, seed + 4, warp=0.9); cr = tg._cracks(size, seed + 7, density=4, width=0.004); c = c * (0.78 + 0.22 * g + 0.20 * m)[..., None] * (1 - 0.35 * cr[..., None]); return tg.out(c, 0.45 * m + 0.25 * g + 0.4 * foam - 0.5 * cr, 0.9, 0.0, 1 - 0.3 * cr)


def _ink(size=512, seed=0, rev=0, **_):
    """The reservoir: marbled ink, the way it looks when you lay a sheet of paper on it."""
    n = nz.tile_fbm(size, 2, 2, seed=seed, warp=0.8) * 0.6 + 0.05 * nz.tile_fbm(size, 6, 2, seed=seed + 1); v = n * 26; f = np.abs(v - np.round(v)) * 2; k = np.round(v).astype(int) % 7; pal = np.array([rgb(c) for c in ("#161e74", "#1c2a98", "#141a62", "#2236b0", "#182280", "#263fc4", "#151c6a")]); c = pal[k]
    line = tg.smooth(0.72, 0.92, f); c = tg.mix(c, rgb("#9fd6ff") * np.ones_like(c), line * 0.75 * (k % 3 != 0)); c = tg.mix(c, rgb(TANG) * np.ones_like(c), line * 0.85 * (k == 3)); return tg.out(c, 0.2 * line + 0.1 * n, 0.12 + 0.16 * line, 0.0, 1.0)


def register(mf, G):
    """New ink on the base map's own surfaces. G: the namespace of build_spillway."""
    code = ck.source_hash(_scales, _waves, _ink); tg.GENERATORS.update(sw_scales=_scales, sw_waves=_waves, sw_ink=_ink)
    def swap(m, gen, **p):  # noqa: E306
        m.gen, m.params = gen, dict(rev=code, **p)
    swap(G["road_m"], "sw_scales", n=3); G["road_m"].tile = 14.0; swap(G["rock_m"], "sw_waves"); swap(G["tar_m"], "sw_ink"); G["tar_m"].tile = 34.0
    G["conc"].params.update(color="#e2d3b8", dark="#3d4694"); G["rim_m"].params.update(color="#d9783c", pale="#ffc487", tuft="#27349c"); G["mud_m"].params.update(color="#ffc890", dark="#8c3a26"); G["steel"].params.update(color="#f2eadc", chip="#7a3418"); G["scrap"].params.update(color="#efe6d6"); G["plaster"].params.update(color="#efe2ca", dirt="#5a5a96"); G["cloth"].params.update(color="#f6ecd8", stain="#b08a78"); G["spray"].params.update(code=str(G["spray"].params.get("code")) + "coat2")


if __name__ == "__main__":
    import sys
    from PIL import Image
    if sys.argv[1] == "sky":
        paint_sky(sys.argv[2])
    elif sys.argv[1] == "mur":
        A = np.concatenate([np.concatenate([p(f(1024, 512).array()) for f, p in CELLS[k:k + 2]], 1) for k in (0, 2, 4, 6)]); Image.fromarray((A * 255).astype(np.uint8)).save(sys.argv[2])
    else:
        T = [np.asarray(f(512)["albedo"]) for f in (_scales, _waves, _ink)]; Image.fromarray((np.concatenate([np.tile(t, (2, 2, 1))[:768, :768] for t in T], 1) * 255).astype(np.uint8)).save(sys.argv[2])
