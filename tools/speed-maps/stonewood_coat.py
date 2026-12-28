"""STONEWOOD's second coat: the night the axe fell.

A crimson linocut sky with a carved harvest moon, an axe with a guitar neck stuck in the great stump, the wood chips that never
came down, toadstools, jack-o'-lanterns, dead amps and painted stones. Only adds to the old map (build_stonewood.py calls it)."""
import math
import os

import numpy as np
from PIL import Image, ImageDraw

import coatkit_b as ck
import mapforge as mf
from mapforge import noise as nz

MOON_AZ, MOON_EL, MOON_R = 24.0, 20.0, 9.5
LIME, SAP, BONE, INK, BLOOD = "#c9f22c", "#ffb02e", "#f3e4bd", "#1b0915", "#a11f2e"
smooth = ck.smooth


# ================================================================================================= sky
def paint_sky(path):
    """A linocut in black ink on bone paper: flat steps around a pumpkin moon, halftone where one step meets the next, gouges that run away from the moon."""
    k = ck.Sky(); el = k.el; a = k.angle(MOON_AZ, MOON_EL)
    warp = k.fbm(11, 1.6, 1.6, 4); fine = k.fbm(12, 5.0, 2.0, 3)
    reds = ["#fff1cc", "#ffdf9e", "#ffb56a", "#e0708a", "#8f4fae", "#54359c", "#33247c", "#241a62", "#1a134c"]
    low = np.clip(1 - np.maximum(el, 0) / 16.0, 0, 1)
    f = 0.55 + a / 24.0 + np.maximum(el, 0) / 34.0 - 1.35 * low * (1 - 0.35 * smooth(60, 150, a)) + 0.34 * warp + 0.10 * fine
    f = np.clip(f, 0, len(reds) - 1.001); n = np.floor(f).astype(int); frac = f - n; pal = np.array([ck.rgb(c) for c in reds])
    k.c = pal[n]; dots = k.halftone(smooth(0.42, 1.0, frac) * 0.95, step=1.25); k.paint(pal[np.minimum(n + 1, len(reds) - 1)], dots)
    # gouges: tapered strokes in rays round the moon
    d0 = k.dir(MOON_AZ, MOON_EL); right = ck.unit(np.cross([0, 1.0, 0], d0)); up = np.cross(d0, right)
    th = np.arctan2(k.x * up[0] + k.y * up[1] + k.z * up[2], k.x * right[0] + k.y * right[1] + k.z * right[2])
    rng = np.random.default_rng(5); ink = np.zeros_like(a); cut = np.zeros_like(a)
    for ring, (r0, L, N) in enumerate([(13, 9, 44), (19, 12, 58), (28, 15, 74), (39, 18, 92), (53, 22, 112), (70, 26, 124), (90, 30, 124), (114, 34, 104)]):
        u = (th / (2 * np.pi) + 0.5) * N + 0.18 * np.sin(a / 7.0 + ring) + ring * 0.37; cell = np.floor(u).astype(int) % N; off = rng.uniform(-0.35, 0.35, N)[cell]; start = r0 + rng.uniform(-3, 3, N)[cell]; ln = L * rng.uniform(0.6, 1.35, N)[cell]
        t = (a - start) / ln; body = np.sin(np.pi * np.clip(t, 0, 1)) ** 0.7 * (t > 0) * (t < 1); w = rng.uniform(0.05, 0.17, N)[cell] * body; deg = np.sin(np.radians(np.clip(a, 1, 179))) * 360 / N
        m = np.clip((w * deg - np.abs(u - np.floor(u) - 0.5 - off * 0.6) * deg) / 0.12 + 0.5, 0, 1) * (w > 0); pick = rng.random(N)[cell]
        ink = np.maximum(ink, m * (pick < 0.62)); cut = np.maximum(cut, m * (pick > 0.80))
    k.paint("#130c30", ink * 0.88 * smooth(2, 9, el)); k.paint(pal[np.maximum(n - 2, 0)], cut * smooth(2, 9, el))
    # clouds: long carved bars, black with a lit belly
    for seed, e0, e1, thr in ((31, 5, 20, 0.16), (47, 15, 38, 0.30), (59, 34, 66, 0.44)):
        bar = k.fbm(seed, 1.5, 7.5, 5); gate = smooth(e0 - 4, e0 + 3, el) * smooth(e1 + 8, e1 - 4, el); v = bar * 1.15 - (1 - gate) * 1.2; near = smooth(14, 24, a)
        m = smooth(thr, thr + 0.035, v) * near; lit = smooth(thr - 0.13, thr - 0.10, v) * near; k.paint("#ff9a3c", lit * smooth(95, 40, a) * 0.95); k.paint("#d9c79c", lit * smooth(40, 95, a) * 0.8)
        k.paint("#150f38", m); k.paint("#5a45b0", m * k.halftone(smooth(thr + 0.05, thr + 0.75, v) * 0.7, step=1.05, tilt=0.33) * 0.9)
    # stars: hand-cut four-point nicks on the dark side
    r = np.random.default_rng(9)
    for _ in range(150):
        az, e = r.uniform(0, 360), math.degrees(math.asin(r.uniform(0.30, 0.99)))
        if math.degrees(math.acos(np.clip(k.dir(az, e) @ d0, -1, 1))) < 62:
            continue
        s = r.choice([0.35, 0.5, 0.8], p=[0.6, 0.3, 0.1]); dx = (k.az - az + 180) % 360 - 180; dx = dx * math.cos(math.radians(e)); dy = el - e; k.paint("#fff0cc", np.clip((s - (np.sqrt(np.abs(dx)) + np.sqrt(np.abs(dy))) ** 2) / 0.12, 0, 1))
    # the moon
    q1 = np.degrees(np.arcsin(np.clip(k.x * right[0] + k.y * right[1] + k.z * right[2], -1, 1))) / MOON_R; q2 = np.degrees(np.arcsin(np.clip(k.x * up[0] + k.y * up[1] + k.z * up[2], -1, 1))) / MOON_R; front = a < 40
    edge = lambda R, w=0.10: np.clip((R - a) / w + 0.5, 0, 1)  # noqa: E731
    k.paint("#fff6dc", edge(MOON_R + 2.6) * (1 - k.halftone(np.full_like(a, 0.35), 0.9)) * 0.75); k.paint(INK, edge(MOON_R + 0.55)); k.paint("#ff9d32", edge(MOON_R))
    sea = np.zeros_like(a)
    for cx, cy, rx, ry in ((-0.34, 0.38, 0.33, 0.24), (0.10, 0.52, 0.20, 0.15), (0.30, 0.20, 0.27, 0.22), (-0.52, -0.04, 0.20, 0.32), (0.52, -0.12, 0.16, 0.20), (-0.10, -0.56, 0.24, 0.10)):
        sea = np.maximum(sea, 1 - np.hypot((q1 - cx) / rx, (q2 - cy) / ry) + 0.22 * fine)
    k.paint("#ea741f", smooth(0.0, 0.05, sea) * edge(MOON_R - 0.25) * front); k.paint("#b9481a", k.halftone(smooth(0.1, 0.9, sea) * 0.55, 0.62) * edge(MOON_R - 0.25) * front * (sea > 0))
    k.paint("#d95f1c", k.halftone(smooth(0.35, 1.25, 0.75 * q1 - 0.75 * q2) * 0.75, 0.62) * edge(MOON_R - 0.2) * front)
    for cx, cy, cr in ((0.22, -0.42, 0.10), (-0.22, -0.18, 0.06), (0.62, 0.38, 0.05), (-0.66, 0.42, 0.05)):
        d = np.hypot(q1 - cx, q2 - cy); k.paint("#7a2a12", np.clip((cr * 0.24 - np.abs(d - cr)) / 0.012 + 0.5, 0, 1) * front)
    # below the horizon: a dark block, so that no gap in the hills ever shines
    k.paint("#12111c", smooth(-1.0, -4.0, el)); k.save(path)
    im = Image.open(path).convert("RGB"); d = ImageDraw.Draw(im); r = np.random.default_rng(23)
    for i in range(13):                                                                        # crows over the moon
        az, e, s = MOON_AZ + r.normal(6, 11), MOON_EL + r.normal(5, 6), r.uniform(0.5, 1.25); X, Y = (az % 360) / 360 * 2048, (90 - e) / 180 * 1024; s *= 5.69; flap = r.uniform(-0.25, 0.5); lean = r.uniform(-0.3, 0.3)
        pts = [(-2.0, -0.55 - flap), (-1.15, -0.62 - flap * 0.7), (-0.35, -0.12), (0, -0.34), (0.35, -0.12), (1.15, -0.62 - flap * 0.6), (2.0, -0.50 - flap), (1.2, -0.18 - 0.4 * flap), (0.42, 0.22), (0.12, 0.75), (-0.12, 0.75), (-0.42, 0.22), (-1.2, -0.2 - 0.4 * flap)]
        d.polygon([(X + s * (x * math.cos(lean) - y * math.sin(lean)), Y + s * (x * math.sin(lean) + y * math.cos(lean))) for x, y in pts], fill=(12, 9, 18))
    im.save(path, quality=93, subsampling=0)


# ================================================================================================= painted boards (y in widths, 0..0.5)
def q(pts):
    return [(x, y * 2) for x, y in pts]


def jag(b, x0, x1, y, h, n, color, seed=0, up=True):
    """A row of torn teeth."""
    r = np.random.default_rng(seed); X = np.linspace(x0, x1, n + 1) + np.r_[0, r.uniform(-0.25, 0.25, n - 1), 0] * (x1 - x0) / n
    for a, c in zip(X[:-1], X[1:]):
        t = h * r.uniform(0.65, 1.2); b.poly(q([(a, y), (c, y), ((a + c) / 2 + r.uniform(-0.2, 0.2) * (c - a), y - t if up else y + t)]), color)


def m_grin(w, h):
    b = ck.Brush(w, h, BLOOD); b.dots(lambda x, y: 0.85 * smooth(0.45, 0.0, y), "#e2463b", 0.016)
    lip = [(0.03, 0.17), (0.20, 0.09), (0.38, 0.125), (0.5, 0.105), (0.63, 0.13), (0.82, 0.075), (0.97, 0.16), (0.90, 0.34), (0.72, 0.43), (0.5, 0.45), (0.27, 0.43), (0.09, 0.33)]; b.poly(b.round(q(lip)), INK)
    r = np.random.default_rng(3)
    for up in (0, 1):
        x = 0.075
        while x < 0.92:
            wd = r.uniform(0.045, 0.075) * (1.35 if 0.35 < x < 0.62 else 1); m = x + wd / 2; arch = 0.055 * math.cos((m - 0.5) * 3.0); yt = (0.165 - 0.3 * arch * 0.4) if not up else (0.375 + arch * 0.6); L = r.uniform(0.075, 0.115)
            if r.random() > 0.09:
                y1 = yt + L if not up else yt - L; g = 0.004; b.poly(b.round(q([(x + g, yt), (x + wd - g, yt), (x + wd - 2.2 * g, (yt + y1) / 2), (x + wd * 0.62, y1), (x + wd * 0.36, y1), (x + 2.2 * g, (yt + y1) / 2)]), 6), BONE, INK, 0.004)
                b.line(q([(x + wd * 0.3, yt + (0.02 if not up else -0.02)), (x + wd * 0.36, (yt + y1) / 2)]), "#c79a63", 0.004)
            x += wd
    b.drips((0.12, 0.31, 0.47, 0.66, 0.80, 0.91), 0.86, INK, 4, 0.12, 0.014); return b


def m_hands(w, h):
    b = ck.Brush(w, h, "#123c3e"); b.dots(lambda x, y: smooth(0.25, 1.0, y) * 0.9, "#0a2226", 0.018); r = np.random.default_rng(8); b.disc(0.63, 0.44, 0.17, "#ffd58c"); b.dots(lambda x, y: 0.55 * (math.hypot(x - 0.63, (y - 0.44) / 2) < 0.165), "#f08a45", 0.014)
    for i, (x, top, s, c) in enumerate(((0.10, 0.18, 1.0, BONE), (0.30, 0.10, 1.15, LIME), (0.51, 0.21, 0.95, BONE), (0.73, 0.13, 1.1, BONE), (0.92, 0.20, 1.0, LIME))):
        f = 1 if i % 2 else -1
        for grow, col in ((0.010, INK), (0.0, c)):
            b.line(q([(x + 0.02 * f, 0.55), (x, top + 0.13 * s)]), col, 0.052 * s + 2 * grow); b.disc(x, 2 * (top + 0.125 * s), 0.041 * s + grow, col)
            for k, (dx, L) in enumerate(((-0.036, 0.085), (-0.012, 0.115), (0.013, 0.108), (0.036, 0.075))):
                b.line(q([(x + dx * s, top + 0.11 * s), (x + dx * 1.35 * s, top + (0.11 - L * 0.55) * s), (x + dx * (1.5 + 0.5 * math.sin(i + k)) * s, top + (0.11 - L) * s)]), col, 0.0185 * s + 2 * grow)
            b.line(q([(x + 0.03 * f * s, top + 0.14 * s), (x + 0.072 * f * s, top + 0.085 * s)]), col, 0.019 * s + 2 * grow)
    return b


def m_rings(w, h):
    b = ck.Brush(w, h, "#e7b877"); cx, cy = 0.44, 0.26; r = np.random.default_rng(12); ph = r.uniform(0, 6.28, 5)
    for k, R in enumerate(np.linspace(0.78, 0.022, 17)):
        t = np.linspace(0, 2 * math.pi, 72)[:-1]; R2 = R * (1 + 0.05 * np.sin(2 * t + ph[0]) + 0.035 * np.sin(3 * t + ph[1] + k * 0.12) + 0.018 * np.sin(7 * t + ph[2])); b.poly(q(np.stack([cx + R2 * np.cos(t), cy + 0.82 * R2 * np.sin(t)], 1)), (INK, "#e7b877", "#c5502f", "#f3d9a0")[k % 4])
    c = [(0.44, 0.26), (0.55, 0.20), (0.60, 0.235), (0.74, 0.11), (0.80, 0.14), (1.02, -0.03), (1.02, 0.05), (0.83, 0.205), (0.765, 0.18), (0.63, 0.31), (0.565, 0.28)]; b.poly(q(c), LIME, INK, 0.014); return b


def m_stitch(w, h):
    b = ck.Brush(w, h, "#b7dd2a"); b.dots(lambda x, y: 0.75 * abs(y - 0.5) ** 1.2 * 2, "#5d8a1c", 0.017); up = [(x, 0.25 + 0.055 * math.sin(7.5 * x + 0.6) - 0.052 * math.sin(math.pi * x)) for x in np.linspace(-0.02, 1.02, 40)]; lo = [(x, y + 0.115 * math.sin(math.pi * max(0, min(1, x))) + 0.012) for x, y in up]
    b.poly(q([(x, y - 0.018) for x, y in up] + [(x, y + 0.018) for x, y in lo[::-1]]), INK); b.poly(q(up + lo[::-1]), BLOOD); b.poly(q([(x, y + 0.03 * math.sin(math.pi * max(0, min(1, x)))) for x, y in up] + lo[::-1]), "#e2463b")
    for k, x in enumerate(np.linspace(0.07, 0.93, 11)):
        y0, y1 = np.interp(x, [p[0] for p in up], [p[1] for p in up]) - 0.05, np.interp(x, [p[0] for p in lo], [p[1] for p in lo]) + 0.05; d = 0.018 * (-1) ** k
        for col, wd in ((INK, 0.022), (BONE, 0.011)):
            b.line(q([(x - d, y0), (x + d, y1)]), col, wd)
        b.disc(x - d, 2 * y0, 0.010, INK); b.disc(x + d, 2 * y1, 0.010, INK)
    return b


def m_bolts(w, h):
    b = ck.Brush(w, h, INK); b.dots(lambda x, y: 0.55 * smooth(0.1, 0.9, x), "#4a1636", 0.02); jag(b, -0.02, 1.02, 0.5, 0.16, 15, BLOOD, 2)
    for i, (x, s, c) in enumerate(((0.13, 1.0, LIME), (0.36, 1.25, "#ff7a3c"), (0.60, 1.05, LIME), (0.83, 1.3, BONE))):
        p = np.array([(0.03, -0.20), (-0.065, 0.035), (-0.012, 0.03), (-0.045, 0.19), (0.07, -0.035), (0.018, -0.03), (0.085, -0.20)]) * s + [x, 0.24]; b.poly(q(p + [0.012, 0.014]), "#5d1531"); b.poly(q(p), c, INK, 0.005)
    return b


def m_crow(w, h):
    b = ck.Brush(w, h, "#f3e4bd"); b.dots(lambda x, y: 0.7 * smooth(0.3, 1.0, y), "#e98a4a", 0.018); b.disc(0.5, 0.5, 0.205, BLOOD)
    for f in (-1, 1):
        X = lambda pts: q([(0.5 + f * x, y) for x, y in pts])  # noqa: E731
        b.poly(X([(0.02, 0.20), (0.16, 0.07), (0.34, 0.03), (0.49, 0.10), (0.42, 0.13), (0.46, 0.19), (0.38, 0.19), (0.40, 0.26), (0.32, 0.245), (0.32, 0.32), (0.25, 0.29), (0.22, 0.36), (0.17, 0.31), (0.05, 0.33)]), INK)
        for k in range(5):
            b.line(X([(0.10 + 0.05 * k, 0.145 - 0.012 * k), (0.155 + 0.055 * k, 0.25 - 0.022 * k)]), "#7a2036", 0.006)
    b.poly(b.round(q([(0.45, 0.17), (0.5, 0.11), (0.55, 0.17), (0.555, 0.30), (0.5, 0.40), (0.445, 0.30)])), INK); b.poly(q([(0.455, 0.37), (0.5, 0.33), (0.545, 0.37), (0.53, 0.47), (0.5, 0.44), (0.47, 0.47)]), INK); b.poly(q([(0.525, 0.125), (0.60, 0.15), (0.53, 0.165)]), "#ffb02e", INK, 0.004); b.disc(0.512, 0.285, 0.010, LIME); return b


# the axe is painted flat on a square cell: u -22..12 m along the neck, v -26..16 m across it
AX_U, AX_V = (-22.0, 14.0), (-25.0, 15.0)
BODY = [(13.0, 3.5), (8.6, 4.2), (12.2, 12.2), (3.2, 7.0), (-4.0, 8.4), (-16.5, 14.4), (-13.2, 5.2), (-19.0, 0.6), (-15.0, -8.6), (-8.0, -9.0), (0.5, -8.6), (7.4, -8.0), (8.4, -4.2), (13.0, -3.5)]
EDGE_IN = [(-15.0, -8.6), (-8.0, -9.0), (0.5, -8.6), (7.4, -8.0)]
EDGE_OUT = [(-20.6, -20.4), (-15.5, -23.0), (-9.0, -24.4), (-2.0, -24.0), (5.0, -21.8), (11.4, -17.6)]


def ax_uv(u, v):
    return (np.asarray(u, float) - AX_U[0]) / (AX_U[1] - AX_U[0]), (np.asarray(v, float) - AX_V[0]) / (AX_V[1] - AX_V[0])


def m_axe(w, h):
    b = ck.Brush(w, h, "#0d0a12"); f = lambda pts: [(float(x), 1 - float(y)) for x, y in zip(*ax_uv([p[0] for p in pts], [p[1] for p in pts]))]  # noqa: E731
    big = [(u * 1.0, v * 1.0) for u, v in BODY]; b.poly(f(big), LIME); wd = 1.0
    b.dots(lambda x, y: 0.95 * smooth(0.44, 0.10, y) * smooth(0.0, 0.5, x), "#eaff7d", 0.013, (0, 0, 1, 0.62)); b.dots(lambda x, y: 0.95 * smooth(0.36, 0.60, y), "#7fae12", 0.013, (0, 0.2, 1, 0.60))
    for base, col, k, seed in ((0, INK, 1.0, 4), (0.7, "#c22a33", 0.62, 4)):                       # flames that lick up from the blade
        r = np.random.default_rng(seed); u = -21.0
        while u < 11:
            wf = r.uniform(3.0, 5.0); H = r.uniform(5.0, 12.5) * k * (1.0 if u < 2 else 0.55); lean = r.uniform(1.0, 3.6); y0 = -9.6; t = np.linspace(0, 1, 9)
            left = [(u + lean * s ** 1.6 + 0.9 * math.sin(3.0 * s) * (1 - s), y0 + H * s) for s in t]; right = [(u + wf * (1 - s) ** 0.8 + lean * s ** 1.6 + 1.3 * math.sin(2.6 * s) * (1 - s), y0 + H * s) for s in t[::-1]]; b.poly(f(left + right), col); u += wf * 0.72
    steel = EDGE_IN + EDGE_OUT[::-1]; b.poly(f([(-15.4, -8.2), (-8.0, -8.6), (0.5, -8.2), (7.8, -7.6)] + [(u * 1.03, v - 0.6) for u, v in EDGE_OUT[::-1]]), "#8fa9ac")
    mix = lambda t, shift=0.0: [(a[0] + (c[0] - a[0]) * t, a[1] + (c[1] - a[1]) * t + shift) for a, c in zip([np.interp(s, np.linspace(0, 1, 4), [p[0] for p in EDGE_IN]) for s in np.linspace(0, 1, 13)] and list(zip(np.interp(np.linspace(0, 1, 13), np.linspace(0, 1, 4), [p[0] for p in EDGE_IN]), np.interp(np.linspace(0, 1, 13), np.linspace(0, 1, 4), [p[1] for p in EDGE_IN]))), list(zip(np.interp(np.linspace(0, 1, 13), np.linspace(0, 1, 6), [p[0] for p in EDGE_OUT]), np.interp(np.linspace(0, 1, 13), np.linspace(0, 1, 6), [p[1] for p in EDGE_OUT]))))]  # noqa: E731
    b.poly(f(mix(0.0, 0.3) + mix(0.16)[::-1]), "#33434c"); b.poly(f(mix(0.60) + mix(1.06)[::-1]), "#eef6ea"); b.poly(f(mix(0.57) + mix(0.62)[::-1]), INK)
    b.dots(lambda x, y: 0.85 * smooth(0.62, 0.80, y), "#c9dcd8", 0.012, (0, 0.61, 1, 0.80)); r = np.random.default_rng(2)
    for _ in range(26):                                                                         # scratches and nicks
        s, t0 = r.uniform(0.04, 0.96), r.uniform(0.2, 0.9); i = int(s * 12); a, c = mix(t0)[i], mix(min(1.02, t0 + r.uniform(0.05, 0.3)))[i]; b.line(f([a, (c[0] + r.uniform(-1.5, 1.5), c[1])]), "#5f7a80" if t0 < 0.6 else "#9fb6b4", 0.0022)
    b.line(f(mix(0.0, 0.2)), INK, 0.010); b.line(f(BODY[8:] + BODY[:9]), INK, 0.016); b.line(f([(u * 0.955 - 0.1, v * 0.93 - 0.05) for u, v in (BODY[9:] + BODY[:9])][3:]), BONE, 0.0055)
    return b


BOARDS = [m_grin, m_hands, m_rings, m_stitch, m_bolts, m_crow]


def _atlas(size=0, seed=0, rev="", **_):
    """2048 x 2048: the axe in a 1024 x 1024 corner, six 1024 x 512 boards round it."""
    out = np.zeros((2048, 2048, 3)); out[:1024, :1024] = m_axe(1024, 1024).array()
    for k, fn in enumerate(BOARDS):
        a = ck.weather(fn(1024, 512).array(), 40 + k, "none", "#7d7480", 0.42); r, c = SLOT[k]; out[r * 512:(r + 1) * 512, c * 1024:(c + 1) * 1024] = a
    one = np.ones((2048, 2048)); return dict(albedo=np.clip(out, 0, 1), height=one * 0.5, rough=one * 0.85, metal=one * 0, ao=one, alpha=one)


SLOT = [(0, 1), (1, 1), (2, 0), (2, 1), (3, 0), (3, 1)]                                          # (row, column) of each board in 1024 x 512 cells
CELL = [r * 2 + c for r, c in SLOT]                                                             # the same as coatkit cell numbers (2 columns, 4 rows)


def materials():
    from mapforge import texgen as tg
    import hashlib
    tg.GENERATORS["stonewood_boards"] = _atlas; rev = hashlib.sha1(open(__file__).read().split("# ===")[2].encode()).hexdigest()[:10]
    lit = mf.Material("coat_mural_stone", gen="stonewood_boards", params=dict(rev=rev), tile=1.0, size=2048, roughness=1.0, metallic=0.0, normal=0.0)
    return lit, lit.variant("coat_axe_metal", unshaded=True)


# ================================================================================================= the axe
TILT, HEAD = 33.0, np.array([-16.5, 64.0, -4.0]); DIR = np.array([math.sin(math.radians(340)), 0, math.cos(math.radians(340))])
AU = DIR * math.cos(math.radians(TILT)) + np.array([0, math.sin(math.radians(TILT)), 0]); AV = np.array([0, math.cos(math.radians(TILT)), 0]) - DIR * math.sin(math.radians(TILT)); AN = np.cross(AU, AV); AN /= np.linalg.norm(AN)
HEADSTOCK = [(103.0, 3.4), (106.5, 5.0), (113.0, 5.4), (126.0, 11.5), (120.5, 2.6), (127.0, -3.4), (117.0, -6.4), (106.5, -5.0), (103.0, -3.4)]
NECK = (12.0, 104.0, 3.4, 1.25)                                                                  # from, to, half width, half thickness


def at(u, v, n=0.0):
    u, v, n = np.broadcast_arrays(np.asarray(u, float), np.asarray(v, float), np.asarray(n, float))
    return HEAD + u[..., None] * AU + v[..., None] * AV + n[..., None] * AN


def _face(poly_uv, tris, n, uv=True):
    """A flat piece of the axe on the side n."""
    u, v = np.array([p[0] for p in poly_uv], float), np.array([p[1] for p in poly_uv], float); P = at(u, v, n); I = np.array(tris)
    f = np.cross(P[I[:, 1]] - P[I[:, 0]], P[I[:, 2]] - P[I[:, 0]]) @ AN * np.sign(n if np.ndim(n) == 0 else 1); I[f < 0] = I[f < 0][:, ::-1]
    x, y = ax_uv(u, v); return mf.Mesh(P, I, np.tile(AN * np.sign(n), (len(P), 1)), np.stack([x * 0.5, 0.5 + y * 0.5], 1) if uv else np.stack([u, v], 1))


def _rim(poly_uv, half, closed=True):
    """The edge of a flat piece, half = thickness/2 (number or one per point)."""
    m = len(poly_uv); P, I = [], []; h = np.broadcast_to(half, (m,)); c = np.mean(poly_uv, 0)
    for i in range(m if closed else m - 1):
        a, b = poly_uv[i], poly_uv[(i + 1) % m]; k = len(P); P += [at(*a, -h[i]), at(*a, h[i]), at(*b, h[(i + 1) % m]), at(*b, -h[(i + 1) % m])]; I += [(k, k + 1, k + 2), (k, k + 2, k + 3)]
    P = np.array(P); I = np.array(I); area = sum(poly_uv[i][0] * poly_uv[(i + 1) % m][1] - poly_uv[(i + 1) % m][0] * poly_uv[i][1] for i in range(m)); f = np.cross(P[I[0, 1]] - P[I[0, 0]], P[I[0, 2]] - P[I[0, 0]]); d = np.subtract(poly_uv[1], poly_uv[0]); out = at(d[1], -d[0]) - HEAD
    if (f @ out > 0) != (area > 0):
        I = I[:, ::-1]
    return mf.Mesh(P, I, None, np.zeros((len(P), 2)))


def _tris(poly):
    from mapforge.prims import triangulate
    P, I = triangulate(poly); P = np.asarray(P, float); at_ = [int(np.argmin(np.hypot(*(np.asarray(poly, float) - p).T))) for p in P]
    return [tuple(at_[k] for k in t) for t in np.asarray(I).reshape(-1, 3)]


def axe(coat):

    T = 1.9; tri = _tris(BODY)
    for sg in (1, -1):
        coat.B("axe", _face(BODY, tri, sg * T), "#ffffff" if sg > 0 else "#e6dccb")
    coat.B("paint", _rim(BODY, T), "#3a2436"); solid = [_face(BODY, tri, T), _face(BODY, tri, -T), _rim(BODY, T)]
    # the blade thins out to the cutting edge
    S = np.linspace(0, 1, 13); a = np.stack([np.interp(S, np.linspace(0, 1, 4), [p[k] for p in EDGE_IN]) for k in (0, 1)], 1); c = np.stack([np.interp(S, np.linspace(0, 1, 6), [p[k] for p in EDGE_OUT]) for k in (0, 1)], 1); R = np.array([0, 0.58, 1.0]); H = np.array([1.55, 1.05, 0.06])
    G = a[None] + (c - a)[None] * R[:, None, None]; I = [t for i in range(2) for j in range(12) for b in [i * 13 + j] for t in ((b, b + 1, b + 14), (b, b + 14, b + 13))]
    for sg in (1, -1):
        P = at(G[..., 0], G[..., 1], sg * H[:, None]).reshape(-1, 3); x, y = ax_uv(G[..., 0].ravel(), G[..., 1].ravel()); J = np.array(I); f = np.cross(P[J[:, 1]] - P[J[:, 0]], P[J[:, 2]] - P[J[:, 0]]) @ AN * sg; J[f < 0] = J[f < 0][:, ::-1]
        m = mf.Mesh(P, J, np.tile(AN * sg, (len(P), 1)), np.stack([x * 0.5, 0.5 + y * 0.5], 1)); coat.B("axe", m, "#ffffff" if sg > 0 else "#dfe3da"); solid.append(m)
    for j, sg in ((0, 1), (12, -1)):
        e = [tuple(G[i, j]) for i in range(3)]; r = _rim(e, H, closed=False); r = r + r.copy().flip() if hasattr(r, "flip") else r; coat.B("paint", r, "#55707a"); solid.append(r)
    coat.s.add(mf.concat([m.copy() for m in solid]), coat.mat["paint"], collide="mesh", visible=False, two_sided=True, hung=True)
    # neck: ebony with bone binding, frets, lime inlays, six strings on both faces
    u0, u1, w, t = NECK; M = np.eye(4); L = u1 - u0; box = mf.box(2 * t, 2 * w, L).move(0, -w, 0); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = AN, AV, AU, at((u0 + u1) / 2, 0)
    if np.linalg.det(M[:3, :3]) < 0:
        M[:3, 0] *= -1
    coat.B("paint", box.transform(M), "#35202f"); coat.s._box_row(at((u0 + u1) / 2, 0), (2 * t, 2 * w, L), M[:3, :3], "world", "coat_axe_wood")
    strip = lambda ua, ub, va, vb, n, col: coat.glow(_face([(ua, va), (ub, va), (ub, vb), (ua, vb)], [(0, 1, 2), (0, 2, 3)], n, False), col)  # noqa: E731
    frets = [u1 - 1.5 - (L + 14) * (1 - 2 ** (-k / 12.0)) for k in range(0, 23)]; frets = [f for f in frets if f > u0 + 1]
    for sg in (1, -1):
        d = sg * (t + 0.05); k0 = 1.0 if sg > 0 else 0.82; bone = ck.rgb("#e8cf9f") * k0
        strip(u0 - 3.5, u1, w - 0.42, w, d, bone); strip(u0 - 3.5, u1, -w, -w + 0.42, d, bone); strip(u1 - 0.9, u1 + 0.6, -w, w, sg * (t + 0.12), "#fff3d6")
        for i, f in enumerate(frets[1:]):
            strip(f - 0.13, f + 0.13, -w + 0.42, w - 0.42, d, ck.rgb("#a88a76") * k0)
        for i in (3, 5, 7, 9, 12, 15, 17):
            if i < len(frets):
                mid, g = (frets[i] + frets[i - 1]) / 2, (frets[i - 1] - frets[i])
                for v in ((-1.5, 1.5) if i == 12 else (0,)):
                    coat.glow(_face([(mid - 0.3 * g, v), (mid, v - 1.05), (mid + 0.3 * g, v), (mid, v + 1.05)], [(0, 1, 2), (0, 2, 3)], sg * (t + 0.07), False), ck.rgb(LIME) * k0)
        for i, v in enumerate(np.linspace(-2.45, 2.45, 6)):
            if i == 5:                                                                          # this one snapped
                continue
            coat.rod(at(-12.5, v * 0.95, sg * (T + 0.75)), at(u1 - 0.3, v, sg * (t + 0.45)), 0.10 + 0.02 * (5 - i), "#fff0c0", 3, key="glow")
        for u, wd in ((-3.0, 1.7), (-8.0, 1.7)):
            P0 = at(u, 0, sg * (T + 0.25)); b = mf.box(1.0, 6.4, wd).move(0, -3.2, 0); Q = M.copy(); Q[:3, 3] = P0; coat.B("paint", b.transform(Q), "#241523")
            for v in np.linspace(-2.45, 2.45, 6):
                coat.bead(at(u, v, sg * (T + 0.78)), 0.24, "#ffe2a6")
        b = mf.box(1.5, 7.0, 1.1).move(0, -3.5, 0); Q = M.copy(); Q[:3, 3] = at(-12.8, 0, sg * (T + 0.4)); coat.B("paint", b.transform(Q), "#d8c08c")
        for u, v in ((3.6, 4.4), (0.2, 4.9)):                                                 # two knobs
            coat.B("paint", mf.cylinder(0.75, 0.9, 7).rotate(x=90 * sg).transform(np.vstack([np.c_[np.stack([AU, AV, AN], 1) * [1, 1, 1], at(u, v, sg * T)], [0, 0, 0, 1]])), "#241523")
    # headstock with six pegs; a string whips off the last one
    th = _tris(HEADSTOCK); m = [_face(HEADSTOCK, th, 1.1, False), _face(HEADSTOCK, th, -1.1, False), _rim(HEADSTOCK, 1.1)]
    coat.B("glow", m[0], LIME); coat.B("glow", m[1], ck.rgb(LIME) * 0.82); coat.B("paint", m[2], "#3a2436"); coat.s.add(mf.concat([x.copy() for x in m]), coat.mat["paint"], collide="mesh", visible=False, two_sided=True, hung=True)
    for sg in (1, -1):
        for i in range(len(HEADSTOCK) - 1):
            a, b = HEADSTOCK[i], HEADSTOCK[i + 1]; c0 = np.array([114.0, 0.3]); k = 0.90; strip4 = [a, b, tuple(c0 + (np.array(b) - c0) * k), tuple(c0 + (np.array(a) - c0) * k)]; coat.glow(_face(strip4, [(0, 1, 2), (0, 2, 3)], sg * 1.16, False), INK)
    for k in range(6):
        u, sd = 108.5 + 4.2 * (k // 2), 1 if k % 2 else -1; v = sd * (5.0 + 0.55 * (k // 2) * (1 if sd > 0 else 0.6)); coat.rod(at(u, v), at(u, v + sd * 2.0), 0.28, "#cdb98d", 4); b = mf.box(0.9, 1.7, 2.3).move(0, -0.85, 0); Q = M.copy(); Q[:3, 3] = at(u, v + sd * 2.7); coat.B("paint", b.transform(Q), "#efe0b8", "box")
        coat.bead(at(u, v * 0.42, 1.4), 0.5, "#ffe2a6"); coat.bead(at(u, v * 0.42, -1.4), 0.5, "#ffe2a6")


def sap(coat, shell, elder_R, ground):
    """Glowing sap along the cut and down the bark."""
    from mapforge.raycast import BVH
    P = shell.P[shell.I].astype(float); blade = np.array(BODY[:9] + EDGE_OUT + BODY[11:]); r = np.random.default_rng(6); ends = []
    for n in (1.15, -1.15):
        h = (P - HEAD) @ AN - n; A, B = [], []
        for t, d in zip(P, h):
            if (d > 0).all() or (d < 0).all():
                continue
            x = [t[i] + (t[(i + 1) % 3] - t[i]) * d[i] / (d[i] - d[(i + 1) % 3]) for i in range(3) if (d[i] > 0) != (d[(i + 1) % 3] > 0)]; u, v = (np.mean(x, 0) - HEAD) @ AU, (np.mean(x, 0) - HEAD) @ AV
            if v > -26 and _inside(blade, u, v):
                coat.rod(x[0] + AN * 0.35 * np.sign(n), x[1] + AN * 0.35 * np.sign(n), 0.42, SAP, 4, key="glow"); ends += x
    tree = BVH(shell.P[shell.I])
    for i, b in enumerate(np.r_[np.linspace(249, 308, 13) + r.uniform(-1.5, 1.5, 13), 72, 88, 201]):
        a = math.radians(b); d = np.array([math.sin(a), 0, math.cos(a)]); L = r.uniform(9, 36) * (1.15 if i % 3 == 0 else 0.7); y1 = 49 - r.uniform(0, 3); ys = np.arange(y1, max(y1 - L, ground + 2), -2.6); o = d * 40 + np.array([0, 1.0, 0]) * ys[:, None]
        t = tree.intersect(o, np.tile(-d, (len(ys), 1)), 30.0)[0]; ok = t >= 0; ys, t = ys[ok], t[ok]
        if len(ys) < 3:
            continue
        side = np.array([d[2], 0, -d[0]]); w = np.interp(np.linspace(0, 1, len(ys)), [0, 0.15, 0.8, 0.95, 1], np.array([1.0, 0.62, 0.34, 0.5, 0.1]) * r.uniform(0.7, 1.5)); c = d * (40 - t + 0.1)[:, None] + np.array([0, 1.0, 0]) * ys[:, None]
        V = np.concatenate([c - side * w[:, None] - d * 0.25, c + d * 0.32, c + side * w[:, None] - d * 0.25]); n = len(ys); I = np.array([q for k in range(2) for j in range(n - 1) for e in [k * n + j] for q in ((e, e + n, e + n + 1), (e, e + n + 1, e + 1))])
        coat.glow(mf.Mesh(V, I, None, np.zeros((len(V), 2))), SAP); coat.parts["glow"][-1].C[n:2 * n, :3] = np.float32(ck.rgb("#ffe27a"))
        coat.parts["glow"][-1].C[:n, :3] = coat.parts["glow"][-1].C[2 * n:, :3] = np.float32(ck.rgb("#f07a16"))


def _inside(poly, x, y):
    c = False
    for (x0, y0), (x1, y1) in zip(poly, np.roll(poly, -1, 0)):
        if (y0 > y) != (y1 > y) and x < (x1 - x0) * (y - y0) / (y1 - y0) + x0:
            c = not c
    return c


# ================================================================================================= chips that never came down
def chip(coat, c, L, W, t, yaw, pitch, roll, seed):
    """One split of wood: rings on the cut faces, bark round the edge. Flat enough to stand on."""
    r = np.random.default_rng(seed); n = 9; a = np.arange(n) / n * 2 * math.pi + r.uniform(-0.18, 0.18, n); R = np.stack([np.cos(a) * L / 2, np.sin(a) * W / 2], 1) * r.uniform(0.78, 1.12, n)[:, None]; R[0] *= 1.25; low = R * r.uniform(0.62, 0.9, n)[:, None] + [L * 0.05, 0]
    M = mf.rot_euler(pitch, yaw, roll); M = np.asarray(M, float)[:3, :3]; c = np.asarray(c, float)
    top = np.c_[R[:, 0], np.full(n, t / 2) + r.uniform(-0.18, 0.18, n) * t, R[:, 1]]; bot = np.c_[low[:, 0], np.full(n, -t / 2) + r.uniform(-0.2, 0.12, n) * t, low[:, 1]]; cu, cv = r.uniform(0.18, 0.30), r.uniform(0.35, 0.65); solid = []
    for ring, up in ((top, 1), (bot, -1)):
        V = np.concatenate([ring, [ring.mean(0)]]); I = np.array([(k, (k + 1) % n, n) for k in range(n)]); f = np.cross(V[I[:, 1]] - V[I[:, 0]], V[I[:, 2]] - V[I[:, 0]]); I = I[:, ::-1] if f[:, 1].sum() * up < 0 else I
        uv = coat.uv(CELL[2], np.clip(cu + V[:, 0] / L * 0.36, 0.01, 0.46), np.clip(cv + V[:, 2] / L * 0.72, 0.02, 0.98)); m = mf.Mesh(V @ M.T + c, I, np.tile(M @ [0, up, 0], (n + 1, 1)), uv); coat.B("mural", m, "#fff0d8" if up > 0 else "#e8b98c"); solid.append(m)
    V, I = [], []
    for k in range(n):
        j = (k + 1) % n; b = len(V); V += [top[k], top[j], bot[j], bot[k]]; I += [(b, b + 1, b + 2), (b, b + 2, b + 3)]
    V, I = np.array(V), np.array(I); f = np.cross(V[I[:, 1]] - V[I[:, 0]], V[I[:, 2]] - V[I[:, 0]]); I = I[:, ::-1] if (f * V[I].mean(1)).sum() < 0 else I
    m = mf.Mesh(V @ M.T + c, I, None, np.zeros((len(V), 2))); m.UV = np.stack([np.arange(len(V)) % 4 * 0.5, V[:, 1]], 1).astype(np.float32); coat.B("paint", m, "#5a3040"); solid.append(m)
    coat.s.add(mf.concat([x.copy() for x in solid]), coat.mat["paint"], collide="mesh", visible=False, hung=True)
    k = int(r.integers(n)); p = (bot[k] * 0.86) @ M.T + c                                      # a string of sap under each
    coat.rod(p + [0, 0.2, 0], p - [0, 1.4 + 0.12 * L, 0], 0.09, SAP, 3, key="glow"); coat.bead(p - [0, 1.8 + 0.12 * L, 0], 0.42, "#ffcf4a", 0.75)
    return R


# ================================================================================================= things that grow and rot
def toadstool(coat, x, y, z, H, R, tint="#d6262c", lean=(0.0, 0.0), seed=0, solid=True):
    r = np.random.default_rng(seed); n = 9 if R > 1.8 else 6 if R > 0.9 else 5; w = 0.13 * R + 0.06 * H; a = np.arange(n) / n * 2 * math.pi + r.uniform(0, 1); circ = np.c_[np.cos(a), np.sin(a)]
    off = lambda h: np.array([x + lean[0] * (h / H) ** 2, y + h, z + lean[1] * (h / H) ** 2])  # noqa: E731
    def rings(rows, tints, key, up=None):
        P = np.concatenate([np.c_[circ[:, 0] * q, np.zeros(n), circ[:, 1] * q] + off(h) for q, h in rows]); I = np.array([t for i in range(len(rows) - 1) for j in range(n) for A, B in [(i * n + j, i * n + (j + 1) % n)] for t in ((A, A + n, B + n), (A, B + n, B))]); c0 = off(H * 0.7)
        m = mf.Mesh(P, I, None, np.stack([np.tile(a * 1.5, len(rows)), P[:, 1]], 1)); f = np.cross(P[I[:, 1]] - P[I[:, 0]], P[I[:, 2]] - P[I[:, 0]]); d = P[I].mean(1) - (off(H * 0.5) if up is None else c0); 
        if ((f * d).sum(1).sum() < 0) if up is None else (f[:, 1].sum() * up < 0):
            m.I = m.I[:, ::-1].copy()
        m.recompute_normals(True); coat.B(key, m, np.repeat([ck.rgb(t) for t in tints], n, 0)); return m
    big = R > 0.9; s = rings([(w * 1.35, -0.4), (w, H * 0.35), (w * 0.8, H + 0.10 * R)] if big else [(w * 1.3, -0.3), (w * 0.8, H + 0.10 * R)], ["#a58c86", "#e6d2ae", "#f8e9c2"] if big else ["#a58c86", "#f8e9c2"], "paint")
    rim = r.uniform(0.9, 1.1); rows = [(R, H, 0.55), (R * 0.97, H + 0.16 * R, 1.0), (R * 0.74, H + 0.42 * R * rim, 1.08), (R * 0.36, H + 0.60 * R * rim, 1.15), (0.02, H + 0.66 * R * rim, 1.2)]; rows = rows if big else [rows[0], rows[2], rows[4]]; cap = rings([r_[:2] for r_ in rows], [ck.rgb(tint) * r_[2] for r_ in rows], "paint", 1)
    rings([(w * 0.8, H + 0.10 * R), (R * 0.55, H + 0.03 * R), (R, H)] if big else [(w * 0.8, H + 0.08 * R), (R, H)], ["#f4ffb0", LIME, "#5f8f14"] if big else ["#f4ffb0", "#a5cf24"], "glow", -1)
    for k in range(int(3 + 2.0 * min(R, 3)) if R > 0.6 else 0):                                                  # warts
        b, e = r.uniform(0, 6.28), r.uniform(0.25, 0.9); q0 = np.interp(e, [0, 0.36, 0.74, 0.97], [0, 0.36, 0.74, 0.97]) * R; hh = np.interp(e, [0, 0.36, 0.74, 0.97], [0.66, 0.60, 0.42, 0.16]) * R * rim * (1 if e < 0.9 else 1 / rim); c = off(H) + [q0 * math.cos(b), hh, q0 * math.sin(b)]; nn = ck.unit([math.cos(b) * (0.25 + e), 1.15 - 0.6 * e, math.sin(b) * (0.25 + e)])
        M = ck.frame(c + nn * 0.05 * R * 0.4, nn); s_ = r.uniform(0.09, 0.17) * R; t = np.arange(5) / 5 * 6.283; V = np.c_[np.cos(t) * s_, np.sin(t) * s_, 0 * t] @ M[:3, :3].T + M[:3, 3] + nn * 0.02 * R; I = np.array([(0, j, j + 1) for j in range(1, 4)]); I = I[:, ::-1] if np.cross(V[1] - V[0], V[2] - V[0]) @ nn < 0 else I; coat.B("paint", mf.Mesh(V, I, np.tile(nn, (5, 1)), np.zeros((5, 2))), "#fbe9c0")
    if solid:
        coat.s.add(mf.concat([s.copy(), cap.copy()]), coat.mat["paint"], collide="mesh", visible=False, two_sided=True, hung=True)
    return off(H + 0.62 * R)


def pumpkin(coat, x, y, z, R, yaw, seed=0, face=True, solid=None, tilt=0.0, tint=None):
    r = np.random.default_rng(seed); n = 10 if R > 0.95 else 8 if R > 0.5 else 6; el = np.radians([-80, -38, 4, 46, 78]) if R > 0.95 else np.radians([-62, -5, 50]) if R > 0.5 else np.radians([-50, 28]); a = np.arange(n) / n * 2 * math.pi; sq = r.uniform(0.74, 0.92); M = np.asarray(mf.rot_euler(tilt, yaw, r.uniform(-8, 8)), float)[:3, :3]; c = np.array([x, y + R * sq * 0.86, z])
    rad = lambda b, e: R * np.cos(e) ** 0.72 * (1 + 0.075 * np.cos(b * n / 2 * 2 / 2))  # noqa: E731
    P = np.concatenate([np.c_[np.sin(a) * rad(a, e), np.full(n, R * sq * math.sin(e) * (0.93 if e > 1 else 1)), np.cos(a) * rad(a, e)] for e in el]); m0 = len(el); P = np.concatenate([P, [[0, -R * sq, 0], [0, R * sq * 0.86, 0]]])
    I = [t for i in range(m0 - 1) for j in range(n) for A, B in [(i * n + j, i * n + (j + 1) % n)] for t in ((A, B, B + n), (A, B + n, A + n))] + [(j, m0 * n, (j + 1) % n) for j in range(n)] + [((m0 - 1) * n + j, (m0 - 1) * n + (j + 1) % n, m0 * n + 1) for j in range(n)]; I = np.array(I); f = np.cross(P[I[:, 1]] - P[I[:, 0]], P[I[:, 2]] - P[I[:, 0]]); bad = (f * P[I].mean(1)).sum(1) < 0; I[bad] = I[bad][:, ::-1]
    m = mf.Mesh(P @ M.T + c, I, None, np.zeros((len(P), 2))); m.recompute_normals(True); base = ck.rgb(tint or ["#e8641c", "#d9501a", "#f08a2a", "#c9421c"][seed % 4]); g = np.interp(P[:, 1] / (R * sq), [-1, 0, 0.9], [0.45, 0.95, 1.1]); rib = np.r_[np.tile(np.where(np.arange(n) % 2, 0.78, 1.08), m0), 0.4, 0.5]; coat.B("paint", m, base[None] * (g * rib)[:, None])
    coat.rod(np.array([0, R * sq * 0.80, 0]) @ M.T + c, np.array([0.16 * R, R * sq * 1.28, 0.06 * R]) @ M.T + c, 0.12 * R, "#4c5a2c", 4 if R > 0.95 else 3, r1=0.07 * R)
    if face:
        def cut(pts, col):
            q_ = [np.array([math.sin(u) * math.cos(v), math.sin(v) * sq, math.cos(u) * math.cos(v)]) * R * (1.075 if R > 0.5 else 1.09) for u, v in pts]; V = np.array(q_) @ M.T + c; J = [(0, i, i + 1) for i in range(1, len(V) - 1)]; J = np.array(J); f = np.cross(V[J[0, 1]] - V[J[0, 0]], V[J[0, 2]] - V[J[0, 0]]); J = J[:, ::-1] if f @ (V.mean(0) - c) < 0 else J; coat.glow(mf.Mesh(V, J, None, np.zeros((len(V), 2))), col)
        s_ = r.uniform(0.85, 1.15)
        for k in (-1, 1):
            cut([(k * 0.16, 0.20), (k * 0.58 * s_, 0.30), (k * 0.40, 0.56 * s_)], "#ffd24a")
        N = 6; U = np.linspace(-0.66, 0.66, N + 1)
        for j in range(N):                                                                     # torn mouth
            lo = lambda u: -0.50 + 0.42 * u * u; hi = lambda u: -0.14 + 0.40 * u * u; k = 0.5 * (U[j] + U[j + 1])  # noqa: E731,E702
            cut([(U[j], hi(U[j])), (U[j + 1], hi(U[j + 1])), (k, lo(k))] if j % 2 else [(U[j], lo(U[j])), (U[j + 1], lo(U[j + 1])), (k, hi(k) + 0.02)], "#ffab24")
    if solid or (solid is None and R > 0.6):
        coat.s.add(m.copy(), coat.mat["paint"], collide="mesh", visible=False, hung=True)
    return c


def amp(coat, x, y, z, yaw, seed=0, n=2):
    """A dead stack: cabinets, torn cones, one valve still warm."""
    r = np.random.default_rng(seed); a = math.radians(yaw); F, S = np.array([math.sin(a), 0, math.cos(a)]), np.array([math.cos(a), 0, -math.sin(a)]); at_ = y; skin = ["#2a1b2b", "#5d1531", "#173f42"][seed % 3]
    for k in range(n + 1):
        h, w, d = (1.9, 2.0, 1.1) if k < n else (0.8, 2.0, 0.95); dy = r.uniform(-9, 9) if k else 0; b = mf.box(w, h, d).rotate(y=yaw + dy); o = np.array([x, at_, z]) + S * r.uniform(-0.12, 0.12) * (k > 0); coat.B("paint", b.move(*o), skin, "box"); M = np.asarray(mf.rot_euler(0, yaw + dy, 0), float)[:3, :3]
        quad = lambda x0, x1, y0, y1, dz, col, key="paint": coat.B(key, _quad(o, M, x0, x1, y0, y1, d / 2 + dz), col)  # noqa: E731
        quad(-w / 2 + 0.12, w / 2 - 0.12, 0.12, h - 0.12, 0.02, "#8a7468" if k < n else "#d9c28e")
        if k < n:
            for cx, cy in ((-0.45, 0.52), (0.45, 0.52), (-0.45, 1.38), (0.45, 1.38)):
                for rad_, dz, col in ((0.37, 0.04, "#150b14"), (0.15, 0.06, BLOOD if r.random() < 0.75 else LIME)):
                    t = np.arange(7) / 7 * 6.283; V = np.c_[cx + rad_ * np.cos(t), cy + rad_ * np.sin(t), np.full(7, d / 2 + dz)] @ M.T + o; J = np.array([(0, i, i + 1) for i in range(1, 6)]); J = J[:, ::-1] if np.cross(V[1] - V[0], V[2] - V[0]) @ (M @ [0, 0, 1.0]) < 0 else J; coat.B("paint", mf.Mesh(V, J, np.tile(M @ [0, 0, 1.0], (7, 1)), np.zeros((7, 2))), col)
        else:
            for i in range(5):
                quad(-0.7 + 0.32 * i, -0.55 + 0.32 * i, 0.28, 0.43, 0.05, "#1a0e18")
            quad(-0.8, 0.8, 0.54, 0.62, 0.05, SAP, "glow")
        at_ += h
    return np.array([x, at_, z])


def _quad(o, M, x0, x1, y0, y1, z):
    V = np.array([[x0, y0, z], [x1, y0, z], [x1, y1, z], [x0, y1, z]]) @ M.T + o; nn = M @ [0, 0, 1.0]; I = np.array([(0, 1, 2), (0, 2, 3)]); I = I[:, ::-1] if np.cross(V[1] - V[0], V[2] - V[0]) @ nn < 0 else I
    return mf.Mesh(V, I, np.tile(nn, (4, 1)), np.array([[x0, y0], [x1, y0], [x1, y1], [x0, y1]]))


def scarecrow(coat, x, y, z, yaw, seed=0):
    a = math.radians(yaw); S = np.array([math.cos(a), 0, -math.sin(a)]); F = np.array([math.sin(a), 0, math.cos(a)]); o = np.array([x, y, z]); r = np.random.default_rng(seed); k = r.uniform(-0.25, 0.25)
    coat.rod(o - [0, 0.5, 0], o + [0, 3.5, 0], 0.09, "#4a2c30", 4, solid="box"); L, R = o + S * 1.5 + [0, 2.75 + k, 0], o - S * 1.5 + [0, 2.75 - k, 0]; coat.rod(L, R, 0.07, "#4a2c30", 4)
    c = ["#a11f2e", "#1d5a5c", "#c98d2c"][seed % 3]; coat.cloth(o + S * 1.35 + [0, 2.82 + k * 0.9, 0] + F * 0.1, o - S * 1.35 + [0, 2.82 - k * 0.9, 0] + F * 0.1, 1.7, c, 1.2, 0.16, seed, 6, 3, 0.45, rows=[c, INK, c]); pumpkin(coat, x + 0.02, y + 3.0, z, 0.44, yaw, seed + 7, solid=False)
    coat.rod(o + [0, 3.72, 0], o + [0.12, 4.5, 0.05], 0.30, "#1c0f1b", 6, r1=0.04); coat.rod(o + [0, 3.70, 0], o + [0, 3.76, 0], 0.62, "#1c0f1b", 7, r1=0.52)
    for e, s_ in ((L, S), (R, -S)):                                                           # straw hands
        for j in (-1, 0, 1):
            coat.rod(e, e + s_ * 0.42 + [0, -0.14 + 0.16 * j, 0] + F * 0.12 * j, 0.03, "#e7b65c", 3)


def snag(coat, x, y, z, H, seed=0, tint="#241320"):
    """A dead tree cut out of the sky."""
    r = np.random.default_rng(seed); p = np.array([x, y - 0.6, z]); d = np.array([r.uniform(-0.12, 0.12), 1.0, r.uniform(-0.12, 0.12)]); pts = [p]; tips = []
    for k in range(3):
        pts.append(pts[-1] + ck.unit(d) * (H + 0.6) / 3); d = d + [r.uniform(-0.28, 0.28), 0, r.uniform(-0.28, 0.28)]
    w = np.array([0.055, 0.040, 0.026, 0.008]) * H; c0 = ck.rgb(tint)
    for k in range(3):
        coat.rod(pts[k], pts[k + 1], w[k], c0 * (1 + 0.15 * k), 5 if k == 0 else 4, r1=w[k + 1])
    b = r.uniform(0, 6.28)
    for k in range(5):
        t = r.uniform(0.38, 0.93) * 3; i = min(int(t), 2); s0 = pts[i] + (pts[i + 1] - pts[i]) * (t - i); b += 2.4 + r.uniform(-0.4, 0.4); L = H * r.uniform(0.18, 0.40) * (1.25 - t / 4); e1 = s0 + np.array([math.cos(b) * 0.72, r.uniform(0.25, 0.7), math.sin(b) * 0.72]) * L * 0.6; e2 = e1 + np.array([math.cos(b + r.uniform(-0.8, 0.8)) * 0.6, r.uniform(0.2, 1.0), math.sin(b + r.uniform(-0.8, 0.8)) * 0.6]) * L * 0.6
        coat.rod(s0, e1, 0.014 * H, c0, 3, r1=0.009 * H); coat.rod(e1, e2, 0.009 * H, c0, 3, r1=0.002 * H); tips.append(e1)
    M = ck.frame(pts[0], pts[1] - pts[0]); coat.s._box_row((pts[0] + pts[1]) / 2, (w[0] * 1.5, w[0] * 1.5, float(np.linalg.norm(pts[1] - pts[0]))), M[:3, :3], "world", "coat_snag_wood"); return tips


# ================================================================================================= ground
def _cut_ground(size=1024, seed=0, rev="", **_):
    """One period of two height bands: a ragged ink line, flat color, halftone, and gouges under a pale lip. u runs along the slope."""
    n = 1024; y, x = np.mgrid[0:n, 0:n] / n; v = 1 - y; r = np.random.default_rng(12)
    wav = lambda k, s: sum(np.sin(2 * np.pi * (f * x + r.random())) / f ** 0.8 for f in range(k, k + s))  # noqa: E731
    out = np.zeros((n, n)); warm = np.zeros((n, n))
    for b, (base, dots) in enumerate(((0.80, 0.16), (0.60, 0.20))):
        w = (v - b * 0.5 + 0.004 * wav(3, 9)) % 1.0; w = w / 0.5; inside = (w >= 0) & (w < 1); a = np.full((n, n), base)
        s = 0.030; q0, q1 = (x * 0.866 + v * 0.5) / s, (-x * 0.5 + v * 0.866) / s; dd = np.hypot(q0 - np.round(q0), q1 - np.round(q1)); a = np.where(dd < 0.56 * np.sqrt(np.clip(smooth(0.62, 0.14, w), 0, 1)), base - dots, a)
        N = 46; c = x * N + 3.0 * w + 0.35 * np.sin(9 * w); cell = np.floor(c).astype(int) % N; ln = r.uniform(0.18, 0.46, N)[cell]; st = r.uniform(0, 0.08, N)[cell]; tt = np.clip((1 - st - w) / ln, 0, 1); wd = 0.40 * (1 - tt) ** 0.8 * (r.random(N)[cell] < 0.72); g = (np.abs(c - np.floor(c) - 0.5) < wd) & (w < 1 - st); a = np.where(g, base + 0.26, a); warm = np.where(inside & g, 1.0, warm)
        lip = w > 0.945 - 0.03 * wav(5, 4) / 2; a = np.where(lip, 1.12, a); warm = np.where(inside & lip, 1.0, warm); ink = w < 0.10 + 0.045 * wav(4, 7) / 2; a = np.where(ink, 0.24, a); warm = np.where(inside & ink, -0.6, warm); out = np.where(inside, a, out)
    out *= 1 + 0.05 * nz.fbm2(x * 60, v * 60, 3, seed=8); one = np.ones((n, n)); al = np.stack([out * (1 + 0.06 * warm), out, out * (1 - 0.12 * warm)], -1)
    return dict(albedo=np.clip(al, 0, 1), height=one * 0.5, rough=one * 0.9, metal=one * 0, ao=one, alpha=one)


def bands(X, Z, h):
    """Height in cut lines; a little noise keeps the lines coming on flat ground."""
    return h / 3.4 + 0.95 * nz.fbm2(X / 42, Z / 42, 3, seed=71) + 0.13 * nz.fbm2(X / 14, Z / 14, 2, seed=72)


PATH = "#ffa21c"                                                                                # marigold


def ground_paint(T, W, trees, path="#eabf94"):
    """Teal moss, dry bracken, rose rock, leaf drifts under the trees, bone paths. The cut lines are in the texture."""
    X, Z, h = T.X, T.Z, T.h; N = T.normals(); steep = np.degrees(np.arccos(np.clip(N[:, :, 1], 0, 1))); dr = W["dr"]
    c = np.broadcast_to(ck.rgb("#54a898"), X.shape + (3,)).copy(); m = smooth(-0.1, 0.5, nz.fbm2(X / 80 + 9, Z / 80, 3, seed=79))[..., None]; c = c * (1 - m) + ck.rgb("#6fb06c") * m
    m = smooth(0.20, 0.27, nz.fbm2(X / 60 + 5, Z / 60, 3, seed=73))[..., None]; c = c * (1 - m) + ck.rgb("#f0823a") * m
    k = smooth(25, 29, steep + 5 * nz.fbm2(X / 17, Z / 17, 2, seed=74))[..., None]; c = c * (1 - k) + ck.rgb("#b35e72") * k
    drift = np.zeros_like(X)
    for x, z, r in trees:
        d = np.hypot(X - x - 0.25 * r, Z - z + 0.2 * r); drift = np.maximum(drift, smooth(r * 1.15, r * 0.8, d + 2.2 * nz.fbm2(X / 9, Z / 9, 2, seed=75)))
    c = c * (1 - 0.9 * drift[..., None]) + ck.rgb("#f27a2c") * 0.9 * drift[..., None]
    for rd in W["ROADS"]:
        d = T._path_dist(rd)[0]; lane = (smooth(4.4, 2.2, d) * smooth(9, 14, dr) * 0.92)[..., None]; c = c * (1 - lane) + ck.rgb(path) * lane
    wash = smooth(13.5, 8.0, dr)[..., None]; c = c * (1 - wash) + ck.rgb("#c98a80") * wash
    return c * 1.16


def terrain(W, coat):
    """Swaps the visible terrain for a crack-free adaptive one in the new colors. The collision mesh stays."""
    from mapforge import texgen as tg
    import hashlib
    import inspect
    s, T = W["s"], W["T"]; trees = [(q_["pos"][0], q_["pos"][2], 9.0 * q_["scale"]) for q_ in W["aspen_spots"]] + [(0, 0, 34)]
    tg.GENERATORS["stonewood_cut"] = _cut_ground; mat = mf.Material("meadow_grass_cut", gen="stonewood_cut", params=dict(rev=hashlib.sha1(inspect.getsource(_cut_ground).encode()).hexdigest()[:10]), tile=1.0, size=1024, roughness=1.0, metallic=0.0, normal=0.0)
    T.paint[:] = ground_paint(T, W, trees); gold = ground_paint(T, W, trees, PATH); old = [i for i in s.items if i.visible and s.mats[i.mat].name == "meadow_grass" and i.mesh.nt > 9000]; assert len(old) == 1; s.items.remove(old[0]); shade = shade_map(s, T); on = np.abs(gold[..., 2] - T.paint[..., 2]); on = on / on.max(); lit = np.clip(np.asarray(T.normals()) @ np.asarray(s.env.sun_dir(), float), 0, 1) * (shade[..., 0] > 0.82); T.paint[:] *= shade
    gold = gold * shade * (1 + 1.25 * on * smooth(0.42, 0.12, lit))[..., None]                 # paths in the moon's shadow are painted brighter
    B = mf.Terrain(size=640.0, res=4.0, center=(20.0, 20.0)); n = T.h.shape[0]; assert abs(B.x[0] - T.x[0]) < 1e-6
    H = np.pad(np.asarray(T.h, float), ((0, B.h.shape[0] - n), (0, B.h.shape[1] - n)), mode="edge"); i = np.arange(H.shape[0]); over = np.maximum(np.maximum(i[:, None], i[None]) - (n - 1), 0); H -= 7.0 * (over > 0) + 1.0 * over
    for line in (0, n - 1):                                                                    # the outer landscape starts on a 12 m polyline
        for ax in (0, 1):
            v = H[line, :n] if ax == 0 else H[:n, line]; v[:] = np.interp(np.arange(n), np.arange(0, n, 3), v[::3])
    B.h[:] = H; C = np.pad(np.asarray(T.paint, float), ((0, H.shape[0] - n), (0, H.shape[1] - n), (0, 0)), mode="edge"); F = bands(B.X, B.Z, H)
    near = smooth(262, 232, np.maximum(np.abs(B.X), np.abs(B.Z))); tol = 1.6 * (0.30 / 1.6) ** near; J = ck.adaptive(H, 4.0, tol, np.dstack([C, F * (0.4 + 0.6 * near)]), 0.42)
    if os.environ.get("COAT_COUNT"):
        for q1, q2, q3 in ((.23, 9, 9), (.23, .42, 9), (.23, 9, .42), (.3, .6, .6), (.23, .6, .7), (.23, .8, .9), (.35, 9, 9)):
            print(q1, q2, q3, len(ck.adaptive(H, 4.0, 1.3 * (q1 / 1.3) ** near, np.dstack([C / q2, F * (0.4 + 0.6 * near) / q3]), 1.0)))
    idx = J[..., 0] * H.shape[1] + J[..., 1]; used, inv = np.unique(idx.reshape(-1), return_inverse=True); I = inv.reshape(-1, 3); P = np.stack([B.X, H, B.Z], -1).reshape(-1, 3)[used]; f = np.cross(P[I[:, 1]] - P[I[:, 0]], P[I[:, 2]] - P[I[:, 0]]); I[f[:, 1] < 0] = I[f[:, 1] < 0][:, ::-1]
    m = mf.Mesh(P, I, np.asarray(B.normals()).reshape(-1, 3)[used], np.stack([(B.X * 0.8 + B.Z * 0.6) / 13.0, F / 2], -1).reshape(-1, 2)[used]); C = np.pad(np.asarray(gold, float), ((0, H.shape[0] - n), (0, H.shape[1] - n), (0, 0)), mode="edge"); m.C[:, :3] = C.reshape(-1, 3)[used].astype(np.float32)   # the mesh is cut for the bone paths, then they are painted: bone goes gray in moonlight
    Q = m.P[m.I]; keep = ~((Q[:, :, 0] >= 299.9).all(1) | (Q[:, :, 2] >= 299.9).all(1) | (Q[:, :, 0].max(1) > 304) | (Q[:, :, 2].max(1) > 304)); m = m.select(keep)
    it = s.add(m, mat, collide=None, shadows=False); print("terrain: %d -> %d triangles" % (old[0].mesh.nt, m.nt)); return it


def shade_map(s, T):
    """Broad moon shadows, soft enough for a 4 m grid."""
    from mapforge.raycast import BVH
    tri = np.concatenate([i.mesh.P[i.mesh.I] for i in s.items if i.visible and i.shadows]); sun = np.asarray(s.env.sun_dir(), float); P = np.stack([T.X, T.h + 0.25, T.Z], -1).reshape(-1, 3); land = T.mesh(1, False); hit = np.zeros(len(P)); trees = [BVH(tri), BVH(land.P[land.I] - [0, 0.35, 0])]
    for t in trees:
        hit = np.maximum(hit, np.asarray(t.occluded(P + sun * 0.3, np.broadcast_to(sun, P.shape), 420.0), float))
    hit = hit.reshape(T.X.shape); k = np.array([1, 4, 6, 4, 1]) / 16.0
    for ax in (0, 1):
        hit = np.apply_along_axis(lambda a: np.convolve(np.pad(a, 2, mode="edge"), k, "valid"), ax, hit)
    return 1 - hit[..., None] * np.array([0.36, 0.27, 0.14])


# ================================================================================================= chalk giants
def giants():
    """Line drawings, about 10 units across, y up. Closed lines repeat their first point."""
    ring = lambda x, y, r, n=9, ry=None: [(x + r * math.cos(a), y + (ry or r) * math.sin(a)) for a in np.linspace(0, 2 * math.pi, n + 1)]  # noqa: E731
    mir = lambda q_: [(-x, y) for x, y in q_]  # noqa: E731
    hare = [[(4.6, 1.4), (5.2, 1.9), (4.9, 2.6), (4.1, 2.9), (3.2, 4.6), (1.6, 5.4), (1.9, 4.2), (2.9, 2.7), (1.6, 2.3), (-0.6, 2.7), (-2.8, 2.5), (-4.0, 1.4), (-4.8, 1.8), (-5.0, 1.1), (-4.3, 0.5), (-5.6, -0.9), (-7.2, -1.5), (-7.0, -2.0), (-5.0, -1.6), (-2.9, -0.4), (-0.6, 0.0), (1.4, -0.2), (3.2, -1.5), (5.2, -1.9), (5.4, -1.4), (3.7, -0.6), (3.3, 0.6), (4.6, 1.4)], ring(4.1, 2.2, 0.26, 6), [(-3.4, 1.6), (-2.6, 0.7), (-3.6, 0.1)], [(-1.6, 2.2), (-1.4, 0.5)], [(-0.6, 2.3), (-0.4, 0.6)], [(0.4, 2.1), (0.6, 0.6)], [(1.4, 1.9), (1.6, 0.7)]]
    wing = [(0.5, 2.0), (2.2, 3.9), (4.6, 4.8), (6.2, 4.2), (5.6, 2.4), (4.4, 1.2), (5.0, 0.0), (4.4, -1.8), (3.0, -2.6), (1.4, -1.6), (0.6, -0.2)]; eye = ring(3.7, 2.9, 0.95, 9); low = ring(3.1, -0.9, 0.55, 7)
    moth = [wing, mir(wing), eye, mir(eye), ring(3.7, 2.9, 0.35, 6), mir(ring(3.7, 2.9, 0.35, 6)), low, mir(low), ring(0, 2.5, 0.75, 8), [(0.5, 2.0), (0.7, 0.6), (0.45, -2.2), (0, -3.6), (-0.45, -2.2), (-0.7, 0.6), (-0.5, 2.0)], [(0.3, 3.2), (0.9, 4.8), (2.0, 5.6)], mir([(0.3, 3.2), (0.9, 4.8), (2.0, 5.6)]), [(-0.6, 0.6), (0.6, 0.6)], [(-0.55, -0.5), (0.55, -0.5)], [(-0.5, -1.6), (0.5, -1.6)]]
    cat = [[(-3.4, -3.4), (-3.0, -0.6), (-2.6, 1.8), (-0.8, 3.3), (1.2, 2.5), (2.2, 1.2), (3.0, 1.2), (3.0, 2.7), (3.8, 2.1), (4.7, 2.3), (5.4, 2.9), (5.4, 1.3), (5.2, 0.0), (4.3, -0.7), (3.2, -0.4), (2.8, -1.6), (3.0, -3.4), (2.2, -3.4), (1.7, -1.2), (0.4, 0.2), (-1.0, -0.2), (-1.9, -1.4), (-2.4, -3.4), (-3.4, -3.4)], [(-2.9, 0.6), (-4.4, 1.0), (-5.2, 2.6), (-4.6, 4.4), (-5.4, 5.6)], ring(3.7, 1.0, 0.28, 6), ring(4.7, 1.0, 0.28, 6), [(3.5, 0.0), (4.0, 0.25), (4.3, -0.1), (4.8, 0.25)], [(-1.9, 2.7), (-2.3, 3.8)], [(-0.9, 3.4), (-0.9, 4.6)], [(0.2, 3.2), (0.6, 4.4)]]
    fish = [[(5.8, 0.4), (4.6, 1.9), (2.8, 1.9), (2.3, 0.2), (2.9, -1.4), (4.6, -1.3), (5.8, 0.4)], ring(4.2, 0.6, 0.42, 7), [(5.4, -0.2), (4.5, -0.2), (4.0, -0.6)], [(2.3, 0.2), (0.2, 0.5), (-2.4, 0.2), (-4.4, 0.0)], [(-4.4, 0.0), (-6.4, 2.1), (-5.6, 0.0), (-6.4, -2.0), (-4.4, 0.0)]] + [[(1.7 - 1.25 * k, 1.9 - 0.28 * k), (1.2 - 1.25 * k, 0.35), (1.6 - 1.25 * k, -1.5 + 0.26 * k)] for k in range(5)]
    hand = [[(-1.8, -4.6), (-2.0, -2.0), (-3.4, -0.4), (-4.6, 1.6), (-3.9, 2.1), (-2.5, 0.8), (-2.3, 2.6), (-2.5, 5.0), (-1.6, 5.2), (-1.1, 2.7), (-0.6, 2.7), (-0.3, 5.9), (0.6, 5.9), (0.6, 2.7), (1.0, 2.6), (1.7, 5.0), (2.5, 4.7), (2.1, 2.2), (2.5, 2.0), (3.5, 3.4), (4.2, 2.9), (3.1, 0.6), (2.4, -1.8), (2.2, -4.6)], [(-1.7, -0.4), (0.1, 0.9), (1.9, -0.4), (0.1, -1.6), (-1.7, -0.4)], ring(0.1, -0.35, 0.5, 7), [(-1.2, -3.4), (1.7, -3.4)]]
    serp = [[(6.0, 3.1), (4.6, 3.8), (3.4, 3.0), (4.0, 1.6), (4.4, 0.0), (3.0, -1.6), (1.2, -0.8), (0.6, 1.0), (-1.0, 2.0), (-2.4, 0.6), (-3.2, -1.2), (-4.8, -1.2), (-6.0, 0.4), (-7.4, 0.2)], [(6.0, 3.1), (5.0, 2.6), (4.8, 1.6), (5.4, -0.2), (3.8, -2.6), (0.8, -2.2), (-0.4, 0.2), (-1.0, 0.8), (-1.6, -0.4), (-2.8, -2.4), (-5.2, -2.2), (-6.4, -0.6), (-7.4, 0.2)], ring(4.8, 3.1, 0.25, 6), [(6.0, 3.1), (7.0, 3.2), (7.6, 3.8)], [(7.0, 3.2), (7.8, 2.9)]]
    return [("hare", hare), ("moth", moth), ("cat", cat), ("fish", fish), ("hand", hand), ("serpent", serp)]


def chalk(W, coat, land, spawns, want=9):
    """Giants on the bare slopes that most starts can see, like the old chalk hills, but nobody admits to them."""
    from mapforge.raycast import BVH
    T, gy = W["T"], W["GROUND_Y"]; m = land.mesh; top = BVH(m.P[m.I]); solid = BVH(np.concatenate([i.mesh.P[i.mesh.I] for i in W["s"].items if i.visible])); eyes = np.array([[p[0], p[1] + 1.7, p[2]] for p, _ in spawns]); yaws = np.radians([y for _, y in spawns])
    cand = []; g = np.linspace(-1, 1, 7)
    for x in np.arange(-212, 213, 9.0):
        for z in np.arange(-212, 213, 9.0):
            if math.hypot(x, z) < 42 or W["river_dist"](x, z) < 20 or W["is_solid_near"](x, z, 6.0):
                continue
            U, V = np.meshgrid(g * 12, g * 12); y = np.asarray(W["surface_y"]((x + U).ravel(), (z + V).ravel())); A = np.c_[U.ravel(), V.ravel(), np.ones(U.size)]; co, res = np.linalg.lstsq(A, y, rcond=None)[:2]; sl = math.degrees(math.atan(math.hypot(co[0], co[1]))); rms = math.sqrt(float(res[0]) / len(y))
            if 13 < sl < 40 and rms < 1.6:
                cand.append((x, z, co[0], co[1], sl))
    see = []
    for x, z, a, b, sl in cand:
        n = ck.unit([-a, 1, -b]); c = np.array([x, gy(x, z), z]) + n * 1.2; d = c - eyes; L = np.linalg.norm(d, axis=1); face = np.clip(-(d / L[:, None]) @ n, 0, 1); ahead = np.cos(np.arctan2(d[:, 0], d[:, 2]) - yaws); clear = ~np.asarray(solid.occluded(eyes, d / L[:, None], L - 0.5), bool); see.append(np.where((L > 16) & (L < 150) & clear, face * np.clip(ahead + 0.35, 0, 1.2) / (0.4 + L / 60), 0))
    see = np.array(see); got = np.zeros(len(eyes)); picked = []; figs = giants()
    for k in range(want):
        gain = np.maximum(see - got, 0).sum(1)
        for x, z in picked:
            gain[np.hypot([c[0] - x for c in cand], [c[1] - z for c in cand]) < 48] = 0
        i = int(np.argmax(gain))
        if gain[i] < 0.05:
            break
        x, z, a, b, sl = cand[i]; picked.append((x, z)); got = np.maximum(got, see[i]); name, fig = figs[k % len(figs)]; up = -np.array([a, b]) * -1 / math.hypot(a, b); right = np.array([up[1], -up[0]]) * -1; size = 2.35
        ff = np.array([x, z]); sg = 1.0; wd = 0.62
        for line in fig:
            q_ = np.array(line, float) * size; p3 = ck.spline([(p[0], p[1], 0) for p in q_], 2.4)[:, :2] if len(q_) > 3 else np.concatenate([np.linspace(q_[j], q_[j + 1], max(2, int(np.linalg.norm(q_[j + 1] - q_[j]) / 2.4) + 1))[(j > 0):] for j in range(len(q_) - 1)])
            tg = np.gradient(p3, axis=0); tg /= np.maximum(np.linalg.norm(tg, axis=1, keepdims=True), 1e-9); nn = np.c_[-tg[:, 1], tg[:, 0]]; w = wd * (0.75 + 0.35 * np.sin(np.arange(len(p3)) * 1.7 + k)); E = np.stack([p3 + nn * w[:, None], p3 - nn * w[:, None]], 1).reshape(-1, 2)
            G = ff + E[:, :1] * right[None] * sg + E[:, 1:] * up[None] * math.cos(math.radians(sl)); o = np.c_[G[:, 0], np.full(len(G), 200.0), G[:, 1]]; h = 200.0 - np.asarray(top.intersect(o, np.tile([0, -1.0, 0], (len(o), 1)))[0], float); V = np.c_[G[:, 0], h + 0.10, G[:, 1]]
            I = np.array([t for j in range(len(p3) - 1) for t in ((2 * j, 2 * j + 1, 2 * j + 3), (2 * j, 2 * j + 3, 2 * j + 2))]); f = np.cross(V[I[:, 1]] - V[I[:, 0]], V[I[:, 2]] - V[I[:, 0]]); I[f[:, 1] < 0] = I[f[:, 1] < 0][:, ::-1]; mm = mf.Mesh(V, I, None, np.zeros((len(V), 2))); mm.recompute_normals(True); coat.B("chalk", mm, "#fff3d2")
        print("  chalk %s at %.0f, %.0f slope %.0f, seen by %d starts" % (name, x, z, sl, (see[i] > 0.05).sum()))
    print("chalk: %d of %d starts face one" % ((got > 0.05).sum(), len(eyes)))


def lanterns(W, coat, free, lamps):
    """Little heads on sticks along both sides of every path."""
    r = np.random.default_rng(88); n = 0
    for k, rd in enumerate(W["ROADS"]):
        p = ck.spline([(x, 0, z) for x, z in rd], 1.0); t = ck.tangents(p); side = 1
        for i in range(6, len(p) - 4, 9):
            side = -side; q_ = p[i] + np.array([t[i][2], 0, -t[i][0]]) * side * 3.6; x, z = float(q_[0]), float(q_[2])
            if math.hypot(x, z) < 30 or not free(x, z, 0.3, False):
                continue
            y = W["ground_min"](x, z, 0.2); H = r.uniform(1.0, 1.7); lean = r.uniform(-0.15, 0.15, 2); coat.rod([x, y - 0.2, z], [x + lean[0], y + H, z + lean[1]], 0.045, "#7a4a44", 3); yaw = math.degrees(math.atan2(-t[i][0] * 1.0, -t[i][2])) if n % 2 else math.degrees(math.atan2(t[i][0], t[i][2]))
            pumpkin(coat, x + lean[0], y + H - 0.05, z + lean[1], 0.27, yaw, 4000 + n, solid=False, tint="#ff9a2e"); n += 1
            if n % 2 == 0:
                lamps.append((np.array([x, y + H, z]), "#ff9a2e", 1.0, 6.5))
    print("lanterns %d" % n)


def cull_buried(W):
    """Render triangles that lie under the ground go; what a player can touch stays as it was."""
    s = W["s"]; items = [i for i in s.items if i.visible and s.mats[i.mat].name not in ("meadow_grass", "meadow_grass_cut", "distant_stone", "river_water", "coat_glow_light")]; Q = np.concatenate([i.mesh.P[i.mesh.I].astype(float) for i in items]); q_ = np.concatenate([Q, Q.mean(1, keepdims=True), (Q[:, [0, 1, 2]] + Q[:, [1, 2, 0]]) / 2], 1)
    g = np.asarray(W["surface_y"](q_[..., 0].ravel(), q_[..., 2].ravel())).reshape(q_.shape[:2]); inside = (np.abs(q_[..., [0, 2]]).max((1, 2)) < 224); hid = inside & (q_[..., 1] < g - 0.28).all(1); at_ = 0; n = 0
    for i in items:
        k = hid[at_:at_ + i.mesh.nt]; at_ += i.mesh.nt
        if k.any() and not k.all():
            if i.collide and i.collider is None:
                i.collider = i.mesh.copy()
            i.mesh = i.mesh.select(~k); n += int(k.sum())
    print("buried triangles dropped: %d" % n)


def plain_grass(W, coat):
    """What is left of the old grass (ferns, the skirt of the far hills) moves to the plain two-sided cloth: one material and one normal map fewer."""
    s = W["s"]
    for it in [i for i in s.items if i.visible and s.mats[i.mat].name in ("meadow_grass", "pine_needles")]:
        k = ck.rgb("#7f9480" if s.mats[it.mat].name == "meadow_grass" else "#22363a"); m = it.mesh.copy(); m.C[:, :3] *= k.astype(np.float32) * (1.25 if m.P[:, 1].min() > -20 else 0.8); s.items.remove(it); s.add(m, coat.mat["cloth"], collide=None, shadows=False, hung=True)


def warm_stone(W):
    """The pale blocks get a painted fade: plum feet, bone shoulders."""
    s = W["s"]; n = 0
    for it in s.items:
        if it.visible and s.mats[it.mat].name in ("limestone_monolith", "limestone_blocks", "greenstone"):
            P = it.mesh.P; hh = float(np.ptp(P[:, 1]))
            if hh > 1.4:
                k = np.clip((P[:, 1] - P[:, 1].min()) / min(hh, 7.0), 0, 1)[:, None] ** 0.8; it.mesh.C[:, :3] *= (np.array([0.62, 0.40, 0.56]) * (1 - k) + np.array([1.22, 1.02, 0.90]) * k).astype(np.float32); n += 1
    print("faded %d stones" % n)


# ================================================================================================= placement
def dress(W):
    """Everything new. Returns the coat and the lamps for the light bake."""
    s, T, gy = W["s"], W["T"], W["GROUND_Y"]; coat = ck.Coat(s, mural=W["PAGES"]["rings"], mural_cells=(2, 4)); coat.mat["axe"] = W["PAGES"]["rings"]; coat.mat["paint"] = mf.Material("coat_paint_metal", roughness=0.95, metallic=0.0); coat.soft = lambda *a, **k: None;   # third coat: same name (the boxes carry it), no picture
    lamps = []; rng = np.random.default_rng(2207)
    spawns = [(p["position"], p["yaw"]) for p in s.ffa] + [(s.warmup_pt["position"], s.warmup_pt["yaw"])]; team = [(p["position"], p["yaw"]) for v in s.teams.values() for p in v]; sxz = np.array([[p[0], p[2]] for p, _ in spawns + team]); loot = np.array([[p["position"][0], p["position"][2]] for p in s.caches]); spots = []
    pads = np.array([[p["position"][0], p["position"][2]] for p in s.pads]); stat = np.array([[p["position"][0], p["position"][2]] for p in s.stations]); roads = [mf.catmull_rom([(x, 0, z) for x, z in rd], 10)[:, [0, 2]] for rd in W["ROADS"]]; routes = [(np.array(r["start"])[[0, 2]], np.array(r["end"])[[0, 2]]) for r in s.check_routes]
    dist = lambda A, x, z: float(np.hypot(A[:, 0] - x, A[:, 1] - z).min())  # noqa: E731

    def free(x, z, r, solid=True, spawn=None):
        if max(abs(x), abs(z)) > 219 or W["river_dist"](x, z) < r + 8.6 or dist(sxz, x, z) < r + (6.3 if solid else 2.2) or dist(loot, x, z) < r + 2.6 or dist(pads, x, z) < r + 7 or dist(stat, x, z) < r + 3.2 or W["is_solid_near"](x, z, r + 0.2) or any(math.hypot(x - a, z - b) < r + c + 0.5 for a, b, c in spots):
            return False
        if solid and (min(dist(rd, x, z) for rd in roads) < r + 2.6 or any(np.linalg.norm(np.array([x, z]) - (a + (b - a) * np.clip(((np.array([x, z]) - a) @ (b - a)) / max((b - a) @ (b - a), 1e-6), 0, 1))) < r + 2.5 for a, b in routes)):
            return False
        return W["ground_max"](x, z, r) - W["ground_min"](x, z, r) < 0.9 + 1.0 * r

    def patch(x, z, n, spread, rmin, rmax, yaw, seed, face=0.7):
        """Jack-o'-lanterns lying about; the big ones look at the player."""
        r = np.random.default_rng(seed)
        for k in range(n):
            R = rmin + (rmax - rmin) * r.random() ** 2.2 if k else rmax; a, d = r.uniform(0, 6.28), spread * math.sqrt(r.random()) if k else 0; px, pz = x + d * math.cos(a), z + d * math.sin(a)
            if free(px, pz, R, R > 0.6):
                lit_ = r.random() < face or k == 0; c = pumpkin(coat, px, W["ground_min"](px, pz, R * 0.5) - 0.06 * R, pz, R, yaw + r.uniform(-28, 28), seed * 31 + k, lit_, tilt=r.uniform(-10, 6)); spots.append((px, pz, R))
                if lit_ and R > 0.65:
                    f = np.array([math.sin(math.radians(yaw)), 0, math.cos(math.radians(yaw))]); lamps.append((c + f * (R * 1.5) + [0, 0.3, 0], "#ff9a2e", 1.0 + 0.5 * R, 5.0 + 3.5 * R)); coat.soft(c + f * R * 1.12, R * 1.7, "#ff8a22", 0.20, normal=f)

    def grove(x, z, n, spread, H, seed):
        r = np.random.default_rng(seed); tops = []
        for k in range(n):
            a, d = r.uniform(0, 6.28), (0 if k == 0 else spread * r.uniform(0.55, 1.0)); px, pz = x + d * math.cos(a), z + d * math.sin(a); h = min(H * (1.0 if k == 0 else r.uniform(0.25, 0.75)), 0.36 * dist(sxz, px, pz)); R = h * r.uniform(0.40, 0.56) + 0.25; w = max(0.5, 0.2 * R)
            if free(px, pz, w, h > 1.3) and dist(sxz, px, pz) > R + 6.0 and dist(loot, px, pz) > R + 1.2:
                p = toadstool(coat, px, W["ground_min"](px, pz, w), pz, h, R, ["#d6262c", "#d6262c", "#e2701f", "#7a2a5e"][r.integers(4)], (r.uniform(-0.12, 0.12) * h, r.uniform(-0.12, 0.12) * h), seed * 17 + k, h > 1.3); spots.append((px, pz, max(w, R * 0.7))); tops.append(p)
                if h > 1.8:
                    g = np.array([px, gy(px, pz) + h * 0.8, pz]); lamps.append((g, LIME, 1.5, 4 + 2.0 * h)); R > 1.3 and coat.soft(g + [0, h * 0.12, 0], R * 1.5, LIME, 0.12)
        return tops

    axe(coat); sap(coat, W["eb"], None, 1.0); lamps.append((np.array([-27.0, 47.0, 2.0]), SAP, 3.4, 40)); lamps.append((np.array([-33.0, 24.0, -3.0]), SAP, 2.4, 36)); coat.lamp((-27, 34, 0), SAP, 60, 34); coat.lamp((-25.5, 10, -2), SAP, 24, 20)
    from mapforge.mapdata import MapData
    old = MapData(os.path.join(ck.LANE, "stonewood", "backup", "forge-stonewood.20261222_1945")).collision_bvh()
    # chips: thrown out both sides of the cut, slower the farther they got
    K = np.array([-18.0, 50.0, 0.0])
    for i, (az, d, y, L) in enumerate(((252, 26, 63, 13), (232, 44, 52, 15), (276, 47, 74, 12), (214, 68, 66, 16), (258, 74, 41, 14), (290, 82, 58, 17), (238, 104, 78, 13), (76, 46, 72, 12), (96, 66, 84, 15), (58, 78, 60, 16), (120, 88, 56, 14), (78, 104, 47, 18), (100, 132, 70, 16), (50, 126, 82, 14), (142, 112, 74, 15), (176, 92, 50, 16), (200, 118, 60, 14), (128, 150, 52, 17))):
        a = math.radians(az); cx, cz = K[0] + d * math.sin(a), K[2] + d * math.cos(a); y = ck.shy(cx, cz, y, L * 0.42, [team[:len(team) // 2], team[len(team) // 2:]], old, 24.0); chip(coat, [cx, y, cz], L, L * rng.uniform(0.48, 0.62), rng.uniform(1.6, 2.6), az + rng.uniform(-40, 40), rng.uniform(-13, 13), rng.uniform(-13, 13), 60 + i)
    # flight lines
    R_ = W["RIVER"]; keep = [i for i in range(len(R_)) if abs(R_[i][1]) < 206]; coat.line("THE RIVER RUN", [(R_[i][0], 6.6 + 2.0 * float(smooth(30, 48, math.hypot(*R_[i]))) + 11.0 * float(np.exp(-((abs(R_[i][1]) - 116) / 24.0) ** 2)), R_[i][1]) for i in keep[::5]], "#ffd98a", R=4.4, every=36, dart=9)
    t = np.linspace(0, 1, 26); ang = np.radians(334 + 610 * t); rad = 112 - 62 * t ** 0.8; hh = 128 - 104 * t ** 0.92; path = np.stack([rad * np.sin(ang) - 3, hh, rad * np.cos(ang)], 1); path = np.concatenate([[at(124.0, -3.0) + [0, -6, 0]], path[1:]]); p = coat.line("THE SNAPPED STRING", path, LIME, R=4.8, every=38, dart=10)
    up = p + np.array([0, 4.8, 0]); head = at(117.0, -9.0); wire = np.concatenate([[head], up[6::7]])
    for a, b in zip(wire[:-1], wire[1:]):
        coat.rod(a, b, 0.13, "#fff0c0", 3, key="glow")
    coat.line("UNDER THE AXE", [(-186, 40, -70), (-140, 50, -44), (-92, 58, -8), (-50, 64, 26), (-30, 66, 44), (0, 64, 56), (44, 58, 50), (96, 52, 60), (150, 46, 84), (188, 42, 76)], "#ff6a4a", R=4.8, every=36, dart=9)
    # what a player sees first: one large thing and one glowing thing near every start
    tops = []; lanterns(W, coat, free, lamps); warm_stone(W)
    for i, (p, yaw) in enumerate(spawns):
        done = 0
        for off, d in [(o * sg, d) for d in (10.5, 12.5, 15, 18, 22, 27) for o in (18, 26, 34, 45, 58, 70) for sg in ((1, -1) if i % 2 else (-1, 1))]:
            a = math.radians(yaw + off); x, z = p[0] + d * math.sin(a), p[2] + d * math.cos(a); back = yaw + off + 180; kind = (i + done) % 4
            if done == 0 and free(x, z, 2.6 if d < 20 else 2.0):
                if kind == 0:
                    tops += grove(x, z, 5, 4.2, 6.6, 300 + i)
                elif kind == 1:
                    y = W["ground_min"](x, z, 1.4) - 0.15; top = amp(coat, x, y, z, back, i, 2); spots.append((x, z, 2.0)); tops.append(top); b = math.radians(back + 75); ax_, az_ = x + 2.6 * math.sin(b), z + 2.6 * math.cos(b)
                    if free(ax_, az_, 1.0):
                        amp(coat, ax_, W["ground_min"](ax_, az_, 1.2) - 0.15, az_, back - 14, i + 1, 1); spots.append((ax_, az_, 1.6))
                    patch(x, z, 5, 5.0, 0.3, 0.75, back, 500 + i)
                elif kind == 2:
                    patch(x, z, 7, 5.5, 0.32, 1.7, back, 500 + i)
                else:
                    scarecrow(coat, x, W["ground_min"](x, z, 0.4), z, back, i); spots.append((x, z, 1.5)); patch(x, z, 6, 5.5, 0.3, 0.9, back, 500 + i)
                done = 1; first = off
            elif done == 1 and off * first < 0 and d < 23 and free(x, z, 1.0):
                (patch(x, z, 5, 3.4, 0.3, 1.05, back, 700 + i) if i % 2 else tops.extend(grove(x, z, 4, 2.6, 3.0, 700 + i))); done = 2; break
        if done < 2:                                                                            # small company, never solid
            r = np.random.default_rng(3100 + i); m = 0
            for d in (7.0, 8.5, 10.0, 12.0):
                for o in (16, -18, 28, -30, 42, -44):
                    a = math.radians(yaw + o + r.uniform(-4, 4)); x, z = p[0] + d * math.sin(a), p[2] + d * math.cos(a)
                    if m < 6 and free(x, z, 0.45, False):
                        y = W["ground_min"](x, z, 0.4); spots.append((x, z, 0.8)); m += 1
                        if m % 2:
                            h = r.uniform(0.8, 1.25); toadstool(coat, x, y, z, h, 0.55 + 0.2 * h, ["#d6262c", "#e2701f", "#7a2a5e"][m % 3], (0.1, -0.05), 3200 + i * 8 + m, False); toadstool(coat, x + 0.9, W["ground_min"](x + 0.9, z + 0.4, 0.3), z + 0.4, h * 0.55, 0.42, "#e2701f", (0, 0.05), 3300 + i * 8 + m, False); lamps.append((np.array([x, y + 0.7 * h, z]), LIME, 1.1, 5.5))
                        else:
                            pumpkin(coat, x, y - 0.04, z, 0.48, yaw + o + 180, 3400 + i * 8 + m, solid=False); lamps.append((np.array([x, y + 0.6, z]), "#ff9a2e", 1.0, 5.0))
            print("  start %d: %d pieces and %d small ones" % (i, done, m))
    r = np.random.default_rng(77); n1 = n2 = 0
    for x, z in mf.poisson_disk((-206, -206, 206, 206), 22.0, 900, seed=41):                    # the woods between the starts
        if math.hypot(x, z) < 38 or not free(x, z, 1.6):
            continue
        q_ = r.random()
        if q_ < 0.42 and n1 < 19:
            grove(x, z, int(r.integers(3, 6)), 4.0, r.uniform(3.0, 8.5), 900 + n1); n1 += 1
        elif q_ < 0.62 and n2 < 14:
            patch(x, z, int(r.integers(3, 6)), 4.5, 0.3, r.uniform(0.7, 1.5), math.degrees(math.atan2(-x, -z)), 1200 + n2); n2 += 1
    k = 0; ridge = sorted(mf.poisson_disk((-212, -212, 212, 212), 19.0, 1200, seed=43), key=lambda c: gy(*c) - 0.5 * (W["ground_min"](*c, 16)), reverse=True)
    for x, z in ridge:                                                                         # dead trees stand on the ridges, against the sky
        if k >= 29:
            break
        if math.hypot(x, z) > 44 and free(x, z, 0.9):
            H = r.uniform(7, 13); snag(coat, x, W["ground_min"](x, z, 0.5), z, H, 2000 + k); spots.append((x, z, 1.4)); tops.append(np.array([x, gy(x, z) + H * 0.62, z])); k += 1
    used = {}; tops = np.array(tops); n3 = 0                                                    # bulbs from top to top
    for i in np.argsort(np.min(np.hypot(tops[:, None, 0] - sxz[None, :, 0], tops[:, None, 2] - sxz[None, :, 1]), 1)):
        for j in np.argsort(np.linalg.norm(tops - tops[i], axis=1))[1:6]:
            L = np.linalg.norm(tops[i] - tops[j]); key = (min(i, j), max(i, j))
            if 7 < L < 32 and key not in used and used.get(i, 0) < 2 and used.get(j, 0) < 2 and n3 < 21:
                used[key] = 1; used[i] = used.get(i, 0) + 1; used[j] = used.get(j, 0) + 1; coat.bulbs(tops[i], tops[j], 0.09 * L, ["#ffe2a0", "#ff9a3a", "#ffe2a0", LIME], 3.5, 0.18); n3 += 1
    print("groves %d, patches %d, snags %d, strings %d" % (n1, n2, k, n3))
    return coat, lamps, spawns


def faces(W, coat, starts):
    """Somebody has been carving the giant trunks, and the sap still glows in the cuts. One face for every start that has a trunk nearby."""
    from mapforge.raycast import BVH
    s = W["s"]; bark = [i.mesh for i in s.items if i.visible and s.mats[i.mat].name == "petrified_stone_bark"]; tree = BVH(np.concatenate([m.P[m.I] for m in bark])); rest = BVH(np.concatenate([i.mesh.P[i.mesh.I] for i in s.items if i.visible and i.collide and s.mats[i.mat].name != "petrified_stone_bark"])); done = []
    eyes = {0: [(0.26, 0.60), (0.80, 0.78), (0.62, 0.46)], 1: [(0.24, 0.52), (0.34, 0.80), (0.60, 0.88), (0.78, 0.70), (0.62, 0.50)], 2: [(0.22, 0.56), (0.82, 0.56), (0.70, 0.72), (0.40, 0.74)]}
    for n, (p, yaw) in enumerate(starts):
        o = np.asarray(p, float) + [0, 5.0, 0]; az = np.radians(yaw + np.arange(-84, 85, 2.0)); D = np.stack([np.sin(az), 0 * az, np.cos(az)], 1); O = np.repeat(o[None], len(az), 0); far = lambda a: np.where(np.asarray(a, float) < 0, 1e6, a); d = far(tree.intersect(O, D, 62.0)[0]); ok = (d < 58) & (far(rest.intersect(O, D, 62.0)[0]) > d - 1.6)
        runs = []; k = 0
        while k < len(az):
            if ok[k]:
                e = k
                while e + 1 < len(az) and ok[e + 1] and abs(d[e + 1] - d[e]) < 3.5:
                    e += 1
                w = (e - k + 1) * math.radians(2.0) * d[k:e + 1].min()
                if w > 4.0:
                    m = (k + e) // 2; runs.append((min(w, 13.0) / (18 + d[m]) * math.cos(0.6 * (az[m] - math.radians(yaw))), m, w))
                k = e
            k += 1
        if os.environ.get("COAT_FACES"):
            print("  start", n, np.round(p, 1), "nearest bark %.0f" % d.min(), "clear", int(ok.sum()), "runs", [(round(float(d[m]), 1), round(float(w), 1)) for _, m, w in runs])
        for _, m, w in sorted(runs, reverse=True)[:2]:
            c = o + D[m] * d[m]
            if any(np.hypot(*(c - q)[[0, 2]]) < 9 for q in done):
                continue
            S = min(0.74 * w, 7.5); base = c[1] - 0.30 * S; right = np.array([-D[m][2], 0, D[m][0]]); r = np.random.default_rng(40 + n); start = c - D[m] * 9.0

            def lay(lo, hi, u0, u1, N, col, off, key):
                """A strip between two curves, pressed onto the bark."""
                U = np.linspace(u0, u1, N + 1); P = np.concatenate([[start + right * u * S / 2 + [0, base - start[1] + f(u) * S, 0] for u in U] for f in (lo, hi)]); q = np.asarray(tree.intersect(P, np.repeat(D[m][None], len(P), 0), 40.0)[0], float)
                if not (np.abs(q - 9.0) < 0.42 * S + 1.0).all():
                    return False
                V = P + D[m] * (q - off)[:, None]; I = np.array([x for i in range(N) for x in ((i, i + 1, N + 2 + i), (i, N + 2 + i, N + 1 + i))]); f_ = np.cross(V[I[:, 1]] - V[I[:, 0]], V[I[:, 2]] - V[I[:, 0]]) @ D[m] > 0; I[f_] = I[f_][:, ::-1]
                coat.B(key, mf.Mesh(V, I, None, np.zeros((len(V), 2))), col); return True
            kind = n % 3; grin = r.uniform(0.16, 0.30) * (1 if kind != 1 else -0.35); wide = r.uniform(0.80, 0.95); T_ = 8; teeth = r.uniform(0.03, 0.09, T_ + 1)
            mid = lambda u: 0.16 + grin * (u / wide) ** 2; gap = lambda u: 0.13 * (1 - (abs(u) / wide) ** 3)  # noqa: E731
            top = lambda u: mid(u) + gap(u) - (teeth[int(round((u / wide + 1) * T_ / 2))] if int(round((u / wide + 1) * T_)) % 2 else 0) * (abs(u) < 0.9 * wide); low = lambda u: mid(u) - gap(u) + (teeth[int(round((u / wide + 1) * T_ / 2))] if not int(round((u / wide + 1) * T_)) % 2 else 0) * (abs(u) < 0.9 * wide)  # noqa: E731
            if not lay(lambda u: mid(u) - gap(u) - 0.055, lambda u: mid(u) + gap(u) + 0.055, -wide - 0.05, wide + 0.05, 10, INK, 0.12, "paint"):
                continue
            lay(low, top, -wide, wide, 2 * T_, LIME, 0.18, "glow"); E = eyes[kind]; xs = [q_[0] for q_ in E]; x0, x1 = min(xs), max(xs)

            def edge(u, sgn, hi):
                ys = [a[1] + (b[1] - a[1]) * (u - a[0]) / (b[0] - a[0]) for a, b in zip(E, E[1:] + E[:1]) if a[0] != b[0] and min(a[0], b[0]) - 1e-9 <= u <= max(a[0], b[0]) + 1e-9]; return (max(ys) if hi else min(ys)) * 0.86
            for sg in (-1, 1):
                lay(lambda u: edge(min(max(abs(u), x0), x1), sg, False) - 0.05, lambda u: edge(min(max(abs(u), x0), x1), sg, True) + 0.05, *sorted((sg * (x0 - 0.05), sg * (x1 + 0.05))), 5, INK, 0.12, "paint"); lay(lambda u: edge(abs(u), sg, False), lambda u: edge(abs(u), sg, True), *sorted((sg * (x0 + 1e-6), sg * (x1 - 1e-6))), 6, "#f4ffb0" if sg > 0 else LIME, 0.18, "glow")
            coat.soft(c - D[m] * 0.9 + [0, 0.25 * S, 0], 0.95 * S, LIME, 0.16, normal=-D[m]); done.append(c); break
    print("carved %d trunks" % len(done)); return done


def boards(W, coat, sxz):
    """Paint on the pale stones: both long faces of a wall, nearest the starts first."""
    s = W["s"]; n = 0; names = ("limestone_monolith", "limestone_blocks", "greenstone"); r = np.random.default_rng(3)
    for it in list(s.items):
        if not it.visible or s.mats[it.mat].name not in names or not it.mesh.is_boxes or len(it.mesh.tags["obbs"]) != 1:
            continue
        c, R, h = it.mesh.tags["obbs"][0]; k = int(np.argmin(h)); L = 2 * max(h[(k + 1) % 3], h[(k + 2) % 3])
        up = int(np.argmax(np.abs(R[1]))); H = 2 * h[up]
        if k == up or L < 4.2 or H < 1.5 or L == H or h[k] > 1.2 or np.hypot(*(np.asarray(c)[[0, 2]])) < 30:
            continue
        near = float(np.hypot(sxz[:, 0] - c[0], sxz[:, 1] - c[2]).min())
        if near > 34 and r.random() < 0.45:
            continue
        f = np.asarray(R)[:, k]
        for sg in (1, -1):
            if coat.repaint(it, f * sg, CELL[(n * 5 + (sg < 0) * 2) % 6], flip=r.random() < 0.5, tint=1.12) is not None:
                n += 1
    print("painted %d stone faces" % n)


if __name__ == "__main__":
    import sys
    if sys.argv[1] == "boards":
        Image.fromarray((_atlas()["albedo"] * 255).astype(np.uint8)).save(sys.argv[2])
    else:
        paint_sky(sys.argv[1])
