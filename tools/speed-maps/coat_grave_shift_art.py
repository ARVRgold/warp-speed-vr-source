"""coat_grave_shift_art: the paintings of GRAVE SHIFT's second coat. The patient is the moon, and the night animals operate. Four loud inks
(violet, moon yellow, coral, teal), black and bone. Every painting is drawn in meters, as you stand in front of it (coat_ink)."""
import math

import numpy as np

from coat_ink import BLACK, BONE, Ink, jag, oval, smooth, tube  # noqa: F401
from coatkit_b import rgb

VIOLET, DUSK, YELLOW, CORAL, TEAL = "#6a45e0", "#2c1c78", "#ffcf2e", "#ff4f3f", "#1fc7a6"
PINK, MINT, LILAC, CREAM, PINE, RUST = "#ff9a94", "#8fe8cc", "#b9a5f5", "#ffe9a0", "#0d6b62", "#a8231f"
S = 0.085


def moon(b, x, y, r, color=YELLOW, line=0.08, mouth="sleep", holes=5, seed=1, face=True, shade="#e09a18"):
    b.disc(x, y, r, color, line, shade=(shade, -50, 0.55)); g = np.random.default_rng(seed)
    for _ in range(holes):
        a, q = g.uniform(0, 6.28), g.uniform(0.55, 0.82) * r; b.disc(x + q * math.cos(a), y + q * math.sin(a), r * g.uniform(0.06, 0.13), shade, line * 0.5)
    if face:
        for e in (-1, 1):
            b.stroke(oval(x + e * r * 0.32, y + r * 0.10, r * 0.17, r * 0.12, 0, 16, 180, 360), line * 1.1)
            for q in (-0.6, 0, 0.6):
                b.stroke([(x + e * r * 0.32 + q * r * 0.17, y + r * (0.0 + 0.03 * abs(q))), (x + e * r * 0.32 + q * r * 0.26, y - r * 0.10)], line * 0.6)
        if mouth == "sleep":
            b.disc(x + r * 0.03, y - r * 0.36, r * 0.13, BLACK, 0, ry=r * 0.10)
        else:
            b.stroke(oval(x, y - r * 0.25, r * 0.3, r * 0.18, 0, 16, 200, 340), line)


def star(b, x, y, r, color=YELLOW, n=5, line=0.04, turn=0.0):
    a = np.radians(np.arange(2 * n) * 180.0 / n + 90 + turn); q = np.where(np.arange(2 * n) % 2 == 0, r, r * 0.42); b.fill(np.stack([x + q * np.cos(a), y + q * np.sin(a)], 1), color, line)


def stars(b, n, seed, color=YELLOW, box=None, r=(0.05, 0.14)):
    g = np.random.default_rng(seed); x0, y0, x1, y1 = box or (0.2, 0.2, b.w - 0.2, b.h - 0.2)
    for _ in range(n):
        star(b, g.uniform(x0, x1), g.uniform(y0, y1), g.uniform(*r), color, int(g.integers(4, 6)), 0.025, g.uniform(0, 70))


def claw(b, x, y, k=0.2, ang=-90, n=3, color=BLACK, spread=26):
    for i in range(n):
        a = math.radians(ang + (i - (n - 1) / 2) * spread); b.stroke([(x, y), (x + k * math.cos(a), y + k * math.sin(a))], [k * 0.42, k * 0.10], color, 0.1)


# ================================================================================================= ground floor
def owl(b):
    """The surgeon: ten meters of owl over the operating table."""
    b.dots(lambda x, y: 0.10 + 0.55 * np.clip(1 - np.hypot(x - 5, (y - 3.8) * 1.1) / 5.4, 0, 1), VIOLET, 0.13); stars(b, 26, 3, YELLOW, (0.2, 3.6, 9.8, 6.4), (0.07, 0.2))
    for e in (-1, 1):                                                        # wings, feather over feather
        f = lambda q: [(5 + e * a, c) for a, c in q]                                                                                                  # noqa: E731
        b.fill(smooth(f([(0.8, 4.2), (2.4, 5.9), (3.9, 6.1), (4.75, 5.2), (4.7, 3.6), (4.0, 1.9), (2.6, 1.0), (1.0, 1.4)])), BLACK, 0.05)
        for row, (y0, n, col) in enumerate(((0.95, 7, TEAL), (1.9, 7, BONE), (2.9, 6, TEAL), (3.8, 5, BONE))):
            for i in range(n):
                u = (i + 0.5) / n; x = 1.0 + u * (3.45 - 0.1 * row); y = y0 + 1.75 * u * u * (1 - 0.12 * row) + 0.75; a = -90 + e * (18 + 26 * u); L = 1.15 - 0.08 * row; c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); X = 5 + e * x
                b.fill(smooth([(X - s * 0.27, y + c * 0.27), (X + c * L * 0.7 - s * 0.24, y + s * L * 0.7 + c * 0.24), (X + c * L, y + s * L), (X + c * L * 0.7 + s * 0.24, y + s * L * 0.7 - c * 0.24), (X + s * 0.27, y - c * 0.27), (X - c * 0.2, y - s * 0.2)]), col, 0.055, shade=(PINE if col == TEAL else "#b9a98c", 90, 0.5, 0.09))
    b.fill(jag(smooth([(5, 6.0), (3.7, 5.7), (3.35, 4.4), (3.4, 2.2), (4.0, 0.7), (5, 0.25), (6.0, 0.7), (6.6, 2.2), (6.65, 4.4), (6.3, 5.7)]), 0.13, 0.28, 4), BONE, 0.09, shade=("#b9a98c", -90, 0.55, 0.11))
    for j in range(5):                                                       # breast feathers
        for i in range(-3 + (j > 3), 4 - (j > 3)):
            X, y = 5 + (i + 0.5 * (j % 2) - 0.25) * 0.55, 2.9 - j * 0.5; b.stroke([(X - 0.17, y + 0.1), (X, y - 0.14), (X + 0.17, y + 0.1)], 0.07)
    for e in (-1, 1):
        b.fill([(5 + e * 0.75, 5.7), (5 + e * 1.75, 6.55), (5 + e * 1.62, 5.0)], BONE, 0.08)
        b.disc(5 + e * 0.74, 4.55, 0.86, BLACK, 0); b.disc(5 + e * 0.74, 4.55, 0.74, CORAL, 0.05, shade=(RUST, -90, 0.5, 0.09)); b.eye(5 + e * 0.70, 4.55, 0.56, YELLOW, (0, -0.35), 0.18, lidc=BONE)
    b.fill([(4.72, 4.15), (5.28, 4.15), (5.0, 3.3)], YELLOW, 0.07); b.cap(5, 5.62, 1.7)
    b.fill([(3.95, 3.45), (4.75, 3.72), (5.25, 3.72), (6.05, 3.45), (5.8, 2.85), (5.0, 2.62), (4.2, 2.85)], TEAL, 0.07, shade=(PINE, -90, 0.6, 0.09)); b.stroke([(4.1, 3.25), (3.5, 3.9)], 0.05); b.stroke([(5.9, 3.25), (6.5, 3.9)], 0.05)    # the mask
    for e in (-1, 1):                                                        # needle and scalpel
        claw(b, 5 + e * 0.95, 0.55, 0.42, -90, 3, YELLOW)
    b.fill([(1.2, 0.4), (2.7, 0.75), (2.75, 0.52), (1.3, 0.18)], BONE, 0.05); b.fill([(2.7, 0.82), (3.9, 0.95), (3.75, 0.6), (2.72, 0.48)], "#dfe8ee", 0.05)
    b.stroke([(6.1, 0.55), (8.6, 0.35)], [0.13, 0.05], BLACK); b.stroke([(6.1, 0.55), (8.6, 0.35)], [0.07, 0.02], BONE); b.stroke(smooth([(6.15, 0.6), (7.0, 1.3), (8.2, 0.9), (9.2, 1.4), (9.8, 0.8)], 10, False), 0.055, YELLOW)


def moonfloor(b):
    """The patient: a sewn-up moon on the floor of the theater."""
    b.dots(lambda x, y: 0.5 - 0.09 * np.hypot(x - 3.75, y - 3.75), VIOLET, 0.16); b.rays(3.75, 3.75, 18, 2.9, 3.72, YELLOW, 2, 0.45); b.disc(3.75, 3.75, 3.05, BLACK, 0); moon(b, 3.75, 3.75, 2.85, YELLOW, 0.13, "sleep", 9, 5)
    b.stroke(smooth([(2.2, 6.0), (3.1, 5.0), (2.7, 4.2), (3.4, 3.4), (4.9, 2.1), (5.3, 1.6)], 12, False), 0.10)
    p = smooth([(2.2, 6.0), (3.1, 5.0), (2.7, 4.2), (3.4, 3.4), (4.9, 2.1), (5.3, 1.6)], 12, False)
    for i in range(3, len(p) - 3, 5):
        d = p[i + 1] - p[i - 1]; d = d / np.linalg.norm(d); n = np.array([-d[1], d[0]]) * 0.24; b.stroke([p[i] - n, p[i] + n], 0.09)
    b.fill([(4.55, 5.0), (5.5, 5.55), (5.85, 4.95), (4.9, 4.4)], BONE, 0.07); b.fill([(4.9, 5.4), (5.5, 4.55), (5.2, 4.35), (4.6, 5.15)], BONE, 0.07); b.fill([(1.9, 2.3), (3.0, 1.75), (2.75, 1.3), (1.65, 1.85)], BONE, 0.07); b.dots(lambda x, y: 0 * x, BLACK)


def octopus(b):
    """Scrubs in: eight arms, all of them soapy."""
    b.rays(2.5, 2.7, 16, 0.2, 9, CREAM, 2, 0.42)
    arms = [[(1.9, 2.3), (0.9, 2.5), (0.35, 1.7), (0.7, 0.9), (1.2, 0.4)], [(2.1, 2.0), (1.4, 1.7), (1.5, 0.9), (1.0, 0.2)], [(2.3, 1.9), (2.2, 1.1), (1.9, 0.5), (2.3, 0.15)], [(2.7, 1.9), (2.8, 1.1), (3.1, 0.6), (2.8, 0.15)], [(2.9, 2.0), (3.6, 1.7), (3.5, 0.9), (3.9, 0.25)], [(3.1, 2.3), (4.1, 2.5), (4.65, 1.7), (4.3, 0.9), (3.9, 0.5)], [(1.9, 2.6), (0.9, 3.3), (0.5, 3.9), (0.95, 4.25), (1.25, 3.95)], [(3.1, 2.6), (4.1, 3.3), (4.55, 3.9), (4.05, 4.25), (3.8, 3.9)]]
    for q in arms:
        b.limb(q, [0.62, 0.5, 0.36, 0.24, 0.10], CORAL, 0.07, shade=(RUST, -90, 0.45)); c = smooth(q, 10, False)
        for i in range(6, len(c) - 3, 5):
            r = 0.11 * (1 - i / len(c)) + 0.03; b.disc(c[i][0], c[i][1] - r, r, PINK, 0.025)
    b.fill(smooth([(2.5, 4.05), (1.6, 3.8), (1.35, 3.0), (1.75, 2.3), (2.5, 1.85), (3.25, 2.3), (3.65, 3.0), (3.4, 3.8)]), CORAL, 0.09, shade=(RUST, -70, 0.5))
    for e in (-1, 1):
        b.eye(2.5 + e * 0.46, 2.85, 0.34, YELLOW, (e * -0.3, -0.5), 0.3, lidc=CORAL)
    b.stroke(oval(2.5, 2.3, 0.22, 0.12, 0, 14, 200, 340), 0.06); b.cap(2.5, 3.75, 1.35)
    g = np.random.default_rng(5)
    for x, y in ((0.9, 0.55), (1.2, 0.25), (3.8, 0.4), (4.15, 0.6), (1.1, 4.05), (3.9, 4.0), (2.4, 0.3)):
        for _ in range(5):
            q, w, r = x + g.uniform(-0.3, 0.3), y + g.uniform(-0.2, 0.28), g.uniform(0.07, 0.19); b.disc(q, w, r, "#ffffff", 0.03, shade=(MINT, -60, 0.5, 0.05)); b.disc(q + r * 0.3, w + r * 0.35, r * 0.18, TEAL, 0)


def birds(b):
    """Instruments come to work by themselves: birds with scissors for beaks."""
    b.stroke(smooth([(-0.2, 0.42), (2, 0.30), (4, 0.36), (6, 0.28), (7.7, 0.40)], 10, False), 0.055)
    for i, (x, c, e, k) in enumerate(((0.85, TEAL, 1, 1.0), (2.2, BONE, -1, 0.85), (3.6, YELLOW, 1, 1.1), (5.05, TEAL, 1, 0.9), (6.45, BONE, -1, 1.05))):
        y = 0.36; T = lambda q: [(x + e * k * a, y + k * h) for a, h in q]                                                                              # noqa: E731, B023
        b.fill(T([(-0.35, 0.35), (-0.95, 0.02), (-0.85, 0.25), (-1.0, 0.35), (-0.4, 0.7)]), c, 0.045); b.fill(smooth(T([(-0.42, 0.42), (-0.25, 0.12), (0.15, 0.10), (0.38, 0.45), (0.42, 0.95), (0.22, 1.28), (-0.10, 1.2), (-0.2, 0.85)])), c, 0.06, shade=("#6a5a40" if c == BONE else RUST if c == YELLOW else PINE, -80, 0.5, 0.07))
        b.fill(smooth(T([(-0.45, 0.62), (-0.2, 0.3), (0.12, 0.32), (0.05, 0.7)])), BLACK, 0); b.eye(x + e * k * 0.14, y + k * 1.02, 0.15 * k, CORAL, (e * 0.4, 0.1))
        for s, h in ((0.17, 0.0), (-0.13, -0.05)):                             # the beak: two blades, two rings
            b.fill(T([(0.36, 0.98 + h), (0.62, 1.0 + s * 0.4), (1.05, 0.95 + s * 1.7), (0.62, 0.92 + s * 0.4)]), "#e8eef2", 0.035)
        for q in (-0.05, 0.12):
            b.stroke(T([(q, 0.12), (q, -0.05)]), 0.05)
        b.cap(x + e * k * 0.12, y + k * 1.24, 0.42 * k, -8 * e)


def xraycat(b):
    """Behind the screen: a cat, and what it had for dinner."""
    b.dots(lambda x, y: 0.8 - 0.33 * np.hypot((x - 2.3) * 0.9, y - 2.2), TEAL, 0.10); b.fill(smooth([(1.0, 0.35), (0.55, 1.4), (0.95, 2.5), (1.25, 3.0), (1.1, 4.15), (1.7, 3.75), (2.3, 3.8), (2.75, 4.2), (2.85, 3.1), (3.3, 2.3), (3.65, 1.3), (3.35, 0.35), (2.2, 0.2)], 8), "#04302c", 0.10, ink=MINT)
    b.limb([(3.2, 0.5), (4.1, 0.55), (4.25, 1.5), (3.95, 2.2)], [0.34, 0.3, 0.24, 0.14], "#04302c", 0.07, ink=MINT); B = lambda q, w=0.07: b.stroke(q, w, BONE, 0.25)                 # noqa: E731
    for i in range(6):                                                       # tail bones, spine
        a = smooth([(3.2, 0.5), (4.1, 0.55), (4.25, 1.5), (3.95, 2.2)], 10, False)[int(4 + i * 4.4)]; b.disc(a[0], a[1], 0.075, BONE, 0)
    p = smooth([(2.0, 2.95), (2.3, 2.2), (2.75, 1.3), (3.0, 0.65)], 12, False)
    for i in range(0, len(p), 4):
        b.disc(p[i][0], p[i][1], 0.095, BONE, 0)
    for i in range(6):
        q = p[5 + i * 4]; w = 0.95 - 0.06 * abs(i - 2) * 1.5; B(smooth([q, q + [-w * 0.6, 0.05], q + [-w, -0.35], q + [-w * 0.75, -0.62]], 8, False), 0.06); B(smooth([q, q + [w * 0.35, 0.02], q + [w * 0.45, -0.3]], 8, False), 0.06)
    b.fill(smooth([(1.95, 3.75), (1.35, 3.6), (1.3, 3.15), (1.6, 2.85), (1.95, 2.72), (2.3, 2.85), (2.6, 3.15), (2.55, 3.6)]), BONE, 0)
    for e in (-1, 1):
        b.disc(1.95 + e * 0.30, 3.30, 0.19, "#04302c", 0); b.disc(1.95 + e * 0.30, 3.30, 0.07, YELLOW, 0)
    b.fill([(1.86, 3.08), (2.04, 3.08), (1.95, 2.95)], "#04302c", 0); b.teeth([(1.62, 2.82), (2.28, 2.82)], 6, 0.12, "#04302c", 1, 0)
    b.disc(1.95, 1.05, 0.62, "#0a6a5c", 0.05, ry=0.42, ink=MINT); b.fill(smooth([(1.6, 1.0), (1.72, 1.24), (2.0, 1.24), (2.15, 1.05), (1.9, 0.9)]), YELLOW, 0.0); b.disc(1.75, 1.27, 0.08, YELLOW, 0); b.disc(1.70, 1.10, 0.04, BLACK, 0); b.stroke(smooth([(2.12, 1.05), (2.35, 0.95), (2.4, 1.2)], 8, False), 0.04, YELLOW)
    B([(1.3, 1.4), (1.05, 0.95), (1.2, 0.45)], 0.09); B([(2.55, 0.9), (2.5, 0.45)], 0.09)


def bat(b):
    """Reads the prints in the dark, upside down."""
    b.stroke([(0, 3.18), (4.4, 3.14)], 0.08, CORAL); W = "#1a0c14"
    for e in (-1, 1):
        f = lambda q: [(2.2 + e * a, c) for a, c in q]                                                                                                # noqa: E731, B023
        b.fill(np.concatenate([smooth(f([(0.3, 2.6), (1.0, 2.9), (1.9, 2.5), (2.05, 1.5)]), 8, False), smooth(f([(2.05, 1.5), (1.65, 1.75), (1.45, 1.0), (1.05, 1.35), (0.8, 0.75), (0.4, 1.2)]), 6, False)]), W, 0.07, ink=CORAL)
        for q in ([(0.3, 2.4), (1.9, 2.45)], [(0.3, 2.3), (1.42, 1.1)], [(0.3, 2.2), (0.82, 0.9)]):
            b.stroke(f(q), [0.07, 0.03], CORAL)
        claw(b, 2.2 + e * 0.28, 3.12, 0.2, 90, 3, YELLOW); b.stroke([(2.2 + e * 0.28, 3.1), (2.2 + e * 0.25, 2.6)], 0.12, W)
    b.fill(jag(smooth([(2.2, 2.85), (1.7, 2.5), (1.65, 1.8), (1.85, 1.35), (2.2, 1.2), (2.55, 1.35), (2.75, 1.8), (2.7, 2.5)]), 0.08, 0.16, 3), CORAL, 0.06, shade=(RUST, 90, 0.6))
    b.fill(smooth([(2.2, 1.45), (1.65, 1.35), (1.45, 0.9), (1.75, 0.5), (2.2, 0.4), (2.65, 0.5), (2.95, 0.9), (2.75, 1.35)]), CORAL, 0.07, shade=(RUST, 90, 0.4))
    for e in (-1, 1):
        b.fill([(2.2 + e * 0.35, 0.55), (2.2 + e * 0.95, 0.02), (2.2 + e * 0.75, 0.85)], CORAL, 0.06); b.fill([(2.2 + e * 0.5, 0.5), (2.2 + e * 0.8, 0.2), (2.2 + e * 0.7, 0.65)], BLACK, 0); b.eye(2.2 + e * 0.30, 0.92, 0.22, YELLOW, (0, -0.3))
        b.fill([(2.2 + e * 0.05, 1.28), (2.2 + e * 0.19, 1.28), (2.2 + e * 0.13, 1.46)], BONE, 0.02)
    b.stroke(oval(2.2, 1.35, 0.32, 0.12, 0, 14, 180, 360), 0.05); b.stroke([(2.12, 1.12), (2.28, 1.12)], 0.06)


def croc(b):
    """The dentist's door: you walk out through the patient."""
    G, D = TEAL, PINE; b.dots(lambda x, y: 0.1 + 0.12 * y, "#ff7a78", 0.10)
    b.fill(smooth([(0.15, 0.0), (0.12, 1.6), (0.35, 2.9), (0.95, 3.75), (1.9, 4.05), (2.8, 3.92), (3.7, 4.05), (4.65, 3.75), (5.25, 2.9), (5.48, 1.6), (5.45, 0.0)], 8), G, 0.10, shade=(D, -90, 0.6))
    b.fill([(0.75, -0.1), (0.8, 1.7), (1.15, 2.85), (1.8, 3.3), (2.8, 3.38), (3.8, 3.3), (4.45, 2.85), (4.8, 1.7), (4.85, -0.1)], CORAL, 0.08, shade=(RUST, 90, 0.7))
    b.teeth([(0.80, 0.1), (0.85, 1.7), (1.2, 2.8), (1.85, 3.27), (2.8, 3.34), (3.75, 3.27), (4.4, 2.8), (4.75, 1.7), (4.8, 0.1)], 19, [0.5, 0.42, 0.5, 0.42, 0.5], BONE, -1, 0.05)
    for e in (-1, 1):
        b.disc(2.8 + e * 1.0, 3.95, 0.52, G, 0.09, shade=(D, -90, 0.4)); b.eye(2.8 + e * 1.0, 3.98, 0.38, YELLOW, (0, -0.4), 0.22, slit=True, lidc=G); b.disc(2.8 + e * 0.22, 3.72, 0.09, BLACK, 0, ry=0.05)
        for i, y in enumerate((0.5, 1.2, 1.9, 2.6)):
            b.fill([(2.8 + e * (2.62 - 0.05 * i), y - 0.22), (2.8 + e * (2.79 - 0.08 * i), y), (2.8 + e * (2.62 - 0.05 * i), y + 0.2), (2.8 + e * 2.38, y)], D, 0.04)


def raccoon(b):
    """Washes everything twice, stars too."""
    F, D = "#9a94a8", "#4e4860"; b.dots(lambda x, y: 0.55 - 0.11 * y, "#e0a010", 0.10); b.disc(3.0, 3.1, 1.25, CREAM, 0)
    p = smooth([(3.7, 0.9), (4.6, 1.2), (4.75, 2.4), (4.35, 3.4), (4.55, 4.1)], 10, False); w = np.interp(np.linspace(0, 1, 6), [0, 0.6, 1], [0.5, 0.75, 0.3]); b.fill(jag(tube([(3.7, 0.9), (4.6, 1.2), (4.75, 2.4), (4.35, 3.4), (4.55, 4.1)], w), 0.10, 0.2, 2), F, 0.07)
    for i in range(8, len(p) - 1, 8):                                         # rings
        d = p[i + 1] - p[i - 1]; d = d / np.linalg.norm(d); n = np.array([-d[1], d[0]]) * 0.27; b.stroke([p[i] - n, p[i] + n], 0.22, BLACK, 0.1)
    b.fill(jag(smooth([(2.4, 3.0), (1.55, 2.5), (1.25, 1.2), (1.6, 0.5), (3.4, 0.5), (3.8, 1.2), (3.4, 2.5)]), 0.10, 0.2, 5), F, 0.07, shade=(D, -90, 0.6))
    b.fill(jag(smooth([(2.45, 4.0), (1.5, 3.85), (0.95, 3.1), (1.6, 2.45), (2.45, 2.2), (3.3, 2.45), (3.95, 3.1), (3.4, 3.85)]), 0.09, 0.2, 6), F, 0.07, shade=(D, 90, 0.35))
    for e in (-1, 1):
        b.fill(smooth([(2.45 + e * 0.65, 3.75), (2.45 + e * 1.0, 4.35), (2.45 + e * 1.35, 3.6)]), D, 0.07); b.fill(smooth([(2.45 + e * 0.12, 3.05), (2.45 + e * 0.6, 3.5), (2.45 + e * 1.25, 3.0), (2.45 + e * 0.8, 2.62), (2.45 + e * 0.3, 2.65)]), BLACK, 0); b.eye(2.45 + e * 0.52, 3.05, 0.23, TEAL, (0, -0.7))
    b.fill(smooth([(2.45, 3.05), (2.1, 2.6), (2.45, 2.25), (2.8, 2.6)]), BONE, 0.05); b.disc(2.45, 2.72, 0.15, BLACK, 0, ry=0.10); b.cap(2.45, 3.88, 1.2)
    b.fill([(0.6, 1.15), (4.1, 1.15), (3.75, 0.05), (0.95, 0.05)], TEAL, 0.09, shade=(PINE, -90, 0.7)); b.fill([(0.5, 1.32), (4.2, 1.32), (4.2, 1.08), (0.5, 1.08)], MINT, 0.07)
    star(b, 2.35, 1.72, 0.52, YELLOW, 5, 0.07, 12); b.limb([(1.6, 2.2), (1.2, 1.75), (1.85, 1.6)], [0.42, 0.34, 0.26], D, 0.06); b.limb([(3.3, 2.2), (3.55, 1.75), (2.85, 1.55)], [0.42, 0.34, 0.26], D, 0.06); g = np.random.default_rng(3)
    for _ in range(22):
        b.disc(g.uniform(0.7, 4.0), g.uniform(1.22, 1.62), g.uniform(0.07, 0.2), "#ffffff", 0.03, shade=(MINT, -60, 0.5, 0.05))


def toad(b):
    """Tonight there is soup."""
    G, D = TEAL, PINE; b.rays(2.45, 1.6, 18, 0.5, 9, "#ffe27a", 4, 0.45)
    b.fill(smooth([(0.2, -0.1), (0.35, 1.3), (1.1, 2.0), (2.45, 2.15), (3.8, 2.0), (4.55, 1.3), (4.7, -0.1)]), G, 0.09, shade=(D, -90, 0.6)); b.fill([(1.35, -0.1), (1.5, 1.2), (3.4, 1.2), (3.55, -0.1)], BONE, 0.07, shade=("#c9bfa8", -90, 0.5))
    b.fill(smooth([(0.55, 1.75), (0.7, 2.5), (1.5, 2.85), (2.45, 2.8), (3.4, 2.85), (4.2, 2.5), (4.35, 1.75), (3.5, 1.25), (2.45, 1.1), (1.4, 1.25)]), G, 0.09, shade=(D, -90, 0.45))
    b.fill(np.concatenate([smooth([(0.75, 2.0), (1.6, 1.75), (2.45, 1.7), (3.3, 1.75), (4.15, 2.0)], 8, False), smooth([(4.0, 1.7), (3.3, 1.38), (2.45, 1.28), (1.6, 1.38), (0.9, 1.7)], 8, False)]), BLACK, 0.05); b.fill(smooth([(1.7, 1.5), (2.45, 1.58), (3.0, 1.52), (3.0, 0.95), (2.75, 0.62), (2.5, 0.95), (2.2, 1.32)]), CORAL, 0.05)
    for e in (-1, 1):
        b.disc(2.45 + e * 1.0, 2.8, 0.46, G, 0.08); b.eye(2.45 + e * 1.0, 2.82, 0.36, YELLOW, (-0.3, -0.3), 0.35, turn=e * -12, lidc=G)
    g = np.random.default_rng(8)
    for _ in range(16):
        x, y = g.uniform(0.6, 4.3), g.uniform(0.2, 2.5)
        if abs(x - 2.45) > 1.1 and not 1.2 < y < 2.1:
            b.disc(x, y, g.uniform(0.06, 0.13), CORAL, 0.03)
    b.fill(smooth([(1.75, 2.95), (1.35, 3.3), (1.55, 3.62), (2.05, 3.55), (2.45, 3.68), (2.9, 3.55), (3.35, 3.62), (3.55, 3.3), (3.15, 2.95)]), BONE, 0.08, shade=("#c9bfa8", -60, 0.5)); b.fill([(1.72, 2.75), (3.18, 2.75), (3.18, 3.02), (1.72, 3.02)], BONE, 0.07)
    b.stroke([(4.35, 0.4), (4.62, 3.3)], 0.17); b.stroke([(4.35, 0.4), (4.62, 3.3)], 0.08, YELLOW); b.fill(np.concatenate([oval(4.28, 3.35, 0.42, 0.42, 0, 20, 180, 360)]), YELLOW, 0.07); b.disc(4.28, 3.36, 0.40, CORAL, 0.05, ry=0.1); b.disc(4.35, 1.0, 0.26, G, 0.07); b.eye(4.2, 3.43, 0.12, TEAL, (0, 0.3))


def salamander(b):
    """Lives in the furnace and is proud of it."""
    f = smooth([(0.1, -0.2), (0.25, 1.3), (0.9, 2.6), (2.0, 3.0), (3.1, 2.6), (3.75, 1.3), (3.9, -0.2)]); b.fill(jag(f, 0.75, 0.5, 4, 0.7), CORAL, 0.08); b.fill(jag(f * [0.8, 0.75] + [0.4, 0], 0.5, 0.45, 7, 0.7), YELLOW, 0.05)
    P = [(0.6, 0.35), (1.6, 0.2), (3.0, 0.45), (3.2, 1.35), (2.0, 1.55), (1.0, 1.75), (1.1, 2.6), (1.9, 2.95)]; b.limb(P, [0.12, 0.35, 0.62, 0.78, 0.82, 0.76, 0.66, 0.6], BLACK, 0.06); c = smooth(P, 10, False)
    for i, r in ((9, 0.1), (14, 0.15), (19, 0.17), (24, 0.2), (30, 0.21), (36, 0.23), (42, 0.22), (48, 0.2), (55, 0.2)):
        b.fill(smooth(oval(c[i][0] + 0.05 * math.sin(i), c[i][1] + 0.08 * math.cos(i * 2.0), r, r * 0.75, i * 20, 7)), YELLOW, 0.02)
    for x, y, x2, y2, a in ((3.35, 1.0, 3.85, 0.65, -70), (2.3, 1.95, 2.75, 2.35, 60), (1.0, 2.1, 0.35, 2.3, 150), (1.3, 0.55, 0.9, 1.0, 110)):
        b.limb([(x, y), ((x + x2) / 2 + 0.1, (y + y2) / 2 - 0.05), (x2, y2)], [0.3, 0.24, 0.18], BLACK, 0.03); claw(b, x2, y2, 0.22, a, 4, YELLOW, 24)
    b.fill(smooth([(1.5, 3.1), (1.75, 3.65), (2.4, 3.95), (3.15, 3.75), (3.45, 3.25), (3.0, 2.8), (2.2, 2.6)]), BLACK, 0.06); b.fill(smooth([(1.8, 3.45), (2.1, 3.72), (2.35, 3.6), (2.1, 3.35)]), YELLOW, 0); b.eye(2.45, 3.5, 0.24, CORAL, (0.5, 0.1)); b.eye(3.0, 3.42, 0.2, CORAL, (0.5, 0.1)); b.stroke(smooth([(2.1, 3.0), (2.7, 2.95), (3.3, 3.15)], 8, False), 0.07, YELLOW)
    b.stroke(smooth([(3.2, 3.05), (3.55, 2.95), (3.7, 3.2)], 8, False), 0.06, CORAL); b.cap(2.35, 3.82, 0.8, 12)


def _seg(b, x, y, r, col, e=0):
    b.disc(x, y, r, col, 0.07, shade=(RUST if col == CORAL else "#c98a10", -80, 0.5)); b.stroke(oval(x, y, r * 0.62, r * 0.75, 0, 14, 110, 200), 0.045)


def _wave(x):
    return 1.95 - 1.15 * np.cos(np.asarray(x) / 3.6 * 2 * math.pi)


def centibody(b):
    """One night nurse for the whole ward. She wears slippers. (Repeats every 3.6 m: down under the windows, up between them.)"""
    b.dots(lambda x, y: 0.42 - 0.10 * y, "#8f78e8", 0.10); n = 8
    for i in range(-1, n + 1):
        x = (i + 0.5) / n * 3.6; y = float(_wave(x)); d = math.atan(1.15 * 2 * math.pi / 3.6 * math.sin(x / 3.6 * 2 * math.pi)); q = np.array([math.sin(d), -math.cos(d)]); p = np.array([x, y]); k = p + q * 0.86 + [0.08, 0]
        b.stroke([p + q * 0.4, p + q * 0.62 + [-0.05, 0], k], 0.10); b.fill(smooth([k + [-0.15, 0.09], k + [0.2, 0.05], k + [0.23, -0.09], k + [-0.15, -0.09]]), (TEAL, BONE)[i % 2], 0.04)
    for i in range(-1, n + 1):
        x = (i + 0.5) / n * 3.6; _seg(b, x, float(_wave(x)), 0.47, (CORAL, YELLOW)[i % 2])


def centihead(b):
    centibody(b); m = b.mask([(1.55, -1), (4, -1), (4, 6), (1.55, 6)]); b.lay(m, LILAC); keep = b.clip; b.clip = m; b.dots(lambda x, y: 0.42 - 0.10 * y, "#8f78e8", 0.10); b.clip = keep; _seg(b, 1.42, 2.7, 0.47, CORAL)
    for s, q in ((1, [(2.2, 3.4), (2.0, 4.1), (2.35, 4.35)]), (1, [(2.8, 3.4), (3.1, 4.1), (2.85, 4.4)])):
        b.stroke(smooth(q, 8, False), 0.06); b.disc(q[-1][0], q[-1][1], 0.09, YELLOW, 0.04)
    b.fill(smooth([(2.45, 3.6), (1.6, 3.3), (1.45, 2.5), (1.85, 1.8), (2.5, 1.6), (3.1, 1.85), (3.4, 2.5), (3.25, 3.3)]), YELLOW, 0.09, shade=("#c98a10", -80, 0.5))
    for e in (-1, 1):
        b.eye(2.45 + e * 0.42, 2.7, 0.34, CORAL, (0.2, -0.4), 0.42, lidc=YELLOW, turn=e * 8)
        b.disc(2.45 + e * 0.62, 2.15, 0.13, PINK, 0)
    b.stroke(oval(2.45, 2.15, 0.24, 0.16, 0, 14, 190, 350), 0.06); b.cap(2.45, 3.28, 1.35, 4)
    b.limb([(2.9, 1.75), (3.15, 1.35), (3.05, 0.95)], [0.13, 0.12, 0.1], YELLOW, 0.05); b.fill([(2.8, 0.45), (3.3, 0.45), (3.22, 0.95), (2.88, 0.95)], CREAM, 0.05); b.disc(3.05, 0.68, 0.12, CORAL, 0); b.stroke(oval(3.05, 0.98, 0.14, 0.12, 0, 12, 0, 180), 0.04)


def spider(b):
    """The station nurse hangs over her desk. (Ceiling.)"""
    c = (2.5, 2.5); r = np.random.default_rng(2)
    for i in range(12):
        a = i / 12 * 2 * math.pi + r.uniform(-0.08, 0.08); b.stroke([c, (c[0] + 4 * math.cos(a), c[1] + 4 * math.sin(a))], 0.035, YELLOW)
    for q in (0.75, 1.25, 1.75, 2.2, 2.6, 3.0, 3.4):
        for i in range(12):
            a, d = i / 12 * 2 * math.pi, 2 * math.pi / 12; b.stroke(smooth([(c[0] + q * math.cos(a), c[1] + q * math.sin(a)), (c[0] + q * 0.88 * math.cos(a + d / 2), c[1] + q * 0.88 * math.sin(a + d / 2)), (c[0] + q * math.cos(a + d), c[1] + q * math.sin(a + d))], 6, False), 0.03, YELLOW)
    for e in (-1, 1):
        for i, (a, h) in enumerate(((62, 1.0), (28, 0.6), (-12, 0.5), (-50, 0.8))):
            t = math.radians(a); k = (c[0] + e * 1.05 * math.cos(t), c[1] + 1.05 * math.sin(t) + 0.45); f = (c[0] + e * 2.15 * math.cos(t * 1.1), c[1] + 2.15 * math.sin(t * 1.1) - 0.1); b.limb([(c[0] + e * 0.3, c[1]), k, f], [0.24, 0.17, 0.07], CORAL, 0.05)
    b.fill(smooth(oval(2.5, 1.75, 0.95, 0.85, 0, 12)), CORAL, 0.08, shade=(RUST, -90, 0.5)); b.fill(smooth([(2.5, 2.1), (2.2, 1.75), (2.5, 1.4), (2.8, 1.75)], 6), YELLOW, 0.05); b.disc(2.5, 2.75, 0.62, CORAL, 0.07)
    for x, y, q in ((-0.27, 0.10, 0.2), (0.27, 0.10, 0.2), (-0.12, 0.40, 0.11), (0.12, 0.40, 0.11), (-0.44, 0.36, 0.08), (0.44, 0.36, 0.08)):
        b.eye(2.5 + x, 2.75 + y, q, YELLOW, (0, -0.4))
    b.teeth([(2.32, 2.48), (2.68, 2.48)], 2, 0.24, BONE, -1); b.cap(2.5, 3.28, 0.85)


def wolf(b):
    """Off duty: knits a blanket for the moon."""
    F, D = "#5b4a8c", DUSK; b.dots(lambda x, y: 0.12 + 0.1 * np.abs(x - 2.5), "#ffd0a0", 0.10); b.fill(smooth([(0.5, -0.1), (0.35, 2.0), (0.8, 3.6), (2.5, 4.1), (4.2, 3.6), (4.65, 2.0), (4.5, -0.1)]), YELLOW, 0.09, shade=("#d08a10", -90, 0.5))   # the chair
    b.fill(smooth([(0.95, -0.1), (0.9, 1.1), (1.5, 1.9), (3.5, 1.9), (4.1, 1.1), (4.05, -0.1)]), TEAL, 0.08, shade=(PINE, -90, 0.6)); b.stroke([(2.5, 1.7), (2.5, 0.0)], 0.05)
    for y in (1.3, 0.85, 0.4):
        b.disc(2.7, y, 0.08, YELLOW, 0.03)
    b.fill(jag(smooth([(2.5, 3.65), (1.75, 3.45), (1.35, 2.75), (1.7, 2.1), (2.5, 1.7), (3.3, 2.1), (3.65, 2.75), (3.25, 3.45)]), 0.12, 0.2, 9), F, 0.08, shade=(D, -90, 0.5))
    for e in (-1, 1):
        b.fill([(2.5 + e * 0.35, 3.45), (2.5 + e * 0.95, 4.3), (2.5 + e * 1.0, 3.1)], F, 0.08); b.fill([(2.5 + e * 0.52, 3.45), (2.5 + e * 0.86, 3.98), (2.5 + e * 0.88, 3.3)], PINK, 0); b.eye(2.5 + e * 0.42, 2.95, 0.23, YELLOW, (0, -0.6), 0.3, lidc=F); b.stroke(oval(2.5 + e * 0.42, 2.92, 0.36), 0.045, BONE); b.stroke([(2.5, 2.92), (2.5 + e * 0.1, 2.92)], 0.045, BONE)
    b.fill(smooth([(2.5, 2.85), (2.1, 2.4), (2.15, 1.95), (2.5, 1.8), (2.85, 1.95), (2.9, 2.4)]), BONE, 0.06); b.disc(2.5, 2.58, 0.19, BLACK, 0, ry=0.13); b.teeth([(2.2, 2.12), (2.8, 2.12)], 5, 0.16, "#ffffff", -1, 0.03); b.cap(2.5, 3.5, 0.9)
    b.fill(smooth([(1.2, 0.75), (3.8, 0.75), (4.3, -0.1), (0.7, -0.1)], 5), CORAL, 0.07)
    for i in range(8):
        b.stroke([(1.2 + i * 0.35, 0.62), (1.05 + i * 0.4, 0.05)], 0.05, YELLOW)
    for e in (-1, 1):
        b.limb([(2.5 + e * 1.45, 1.4), (2.5 + e * 1.5, 0.95), (2.5 + e * 0.75, 0.85)], [0.42, 0.4, 0.34], F, 0.06); claw(b, 2.5 + e * 0.62, 0.86, 0.17, 90 + e * 90, 3, BONE); b.stroke([(2.5 + e * 0.9, 0.72), (2.5 - e * 0.35, 1.45)], 0.11); b.stroke([(2.5 + e * 0.9, 0.72), (2.5 - e * 0.35, 1.45)], 0.05, BONE)
    b.disc(4.55, 0.42, 0.42, CORAL, 0.07); b.stroke(oval(4.55, 0.42, 0.26, 0.38, 30, 20, 0, 200), 0.04); b.stroke(oval(4.55, 0.42, 0.38, 0.2, 10, 20, 0, 200), 0.04)


# ================================================================================================= upper floor
def cat9(b):
    """Recovery: life number three."""
    b.dots(lambda x, y: 0.5 - 0.09 * y, "#38b898", 0.10)
    for i, (x, y, k) in enumerate(((0.75, 3.55, 0.8), (1.75, 4.0, 0.72), (2.85, 4.05, 0.68), (3.8, 3.75, 0.74), (4.4, 2.95, 0.82), (4.45, 1.95, 0.7))):       # the others wait
        b.fill(smooth([(x - 0.32 * k, y + 0.05), (x - 0.35 * k, y + 0.5 * k), (x - 0.12 * k, y + 0.32 * k), (x + 0.12 * k, y + 0.32 * k), (x + 0.35 * k, y + 0.5 * k), (x + 0.32 * k, y + 0.05), (x + 0.2 * k, y - 0.35 * k), (x + 0.35 * k, y - 0.6 * k), (x, y - 0.45 * k), (x - 0.3 * k, y - 0.65 * k), (x - 0.2 * k, y - 0.35 * k)], 6), BONE, 0.045)
        for e in (-1, 1):
            b.disc(x + e * 0.13 * k, y + 0.08 * k, 0.055 * k + 0.012, BLACK, 0)
    b.limb([(3.6, 0.6), (4.6, 0.55), (4.5, 1.3), (4.1, 1.35)], [0.34, 0.3, 0.26, 0.2], BLACK, 0.03, ink=BONE); b.fill(smooth([(0.35, 0.15), (0.4, 1.0), (1.0, 1.55), (2.4, 1.75), (3.6, 1.35), (3.95, 0.7), (3.7, 0.12), (2.0, 0.05)]), BLACK, 0.05, ink=BONE)
    b.fill(smooth([(0.45, 1.6), (0.35, 3.0), (0.95, 2.62), (1.55, 2.62), (2.15, 3.05), (2.1, 1.6), (1.7, 1.05), (0.85, 1.05)], 8), BLACK, 0.05, ink=BONE)
    b.eye(0.88, 1.95, 0.27, YELLOW, (0.3, -0.1), 0.45, slit=True, lidc=BLACK); b.stroke([(1.5, 1.8), (1.86, 2.12)], 0.08, CORAL); b.stroke([(1.5, 2.12), (1.86, 1.8)], 0.08, CORAL); b.fill([(1.2, 1.62), (1.4, 1.62), (1.3, 1.5)], PINK, 0); b.stroke(oval(1.3, 1.42, 0.17, 0.1, 0, 12, 180, 360), 0.04, BONE)
    for q in ([(2.1, 1.75), (2.35, 0.1)], [(2.45, 1.75), (2.1, 0.1)], [(2.8, 1.68), (2.95, 0.1)], [(0.45, 2.55), (2.05, 2.3)], [(3.95, 0.35), (4.6, 0.95)]):
        b.stroke(q, 0.30, BLACK, 0.05); b.stroke(q, 0.22, BONE, 0.15)
    for x in (0.7, 1.15, 1.6):
        b.limb([(x, 0.5), (x - 0.1, 0.18)], [0.26, 0.3], BLACK, 0.03, ink=BONE)


def puffer(b):
    """The bellows of ward three."""
    b.dots(lambda x, y: 0.4 - 0.07 * y, "#8f78e8", 0.10); b.fill(jag(oval(2.0, 2.35, 1.45, 1.4, 0, 60), 0.34, 0.34, 6, 0.5), YELLOW, 0.08); m = b.fill(oval(2.0, 2.35, 1.42, 1.38), YELLOW, 0.0, shade=("#d08a10", -90, 0.45)); del m
    b.fill(np.concatenate([oval(2.0, 2.35, 1.40, 1.36, 0, 30, 200, 340)]), BONE, 0.0); g = np.random.default_rng(3)
    for _ in range(14):
        a, q = g.uniform(0.2, 2.9), g.uniform(0.5, 1.25); b.disc(2 + q * math.cos(a), 2.35 + q * math.sin(a), g.uniform(0.05, 0.12), CORAL, 0.025)
    for e in (-1, 1):
        b.eye(2 + e * 0.72, 2.75, 0.36, TEAL, (e * -0.5, 0.0), 0.0); b.fill(smooth([(2 + e * 1.35, 2.5), (2 + e * 1.92, 2.95), (2 + e * 1.8, 2.3), (2 + e * 1.9, 1.85), (2 + e * 1.35, 2.1)], 6), CORAL, 0.06)
    b.disc(2.0, 2.15, 0.34, CORAL, 0.07, ry=0.27); b.disc(2.0, 2.15, 0.19, BLACK, 0, ry=0.14); b.cap(2.0, 3.6, 1.05); b.limb([(2.0, 2.05), (1.7, 1.2), (2.4, 0.8), (1.6, 0.2)], [0.13, 0.13, 0.13, 0.13], TEAL, 0.05)
    for x, y, r in ((3.35, 3.55, 0.16), (3.6, 3.9, 0.11), (3.4, 4.2, 0.08), (0.5, 3.75, 0.13), (0.3, 4.1, 0.09)):
        b.disc(x, y, r, MINT, 0.04)


def _hand(b, x, y, k, ang, col, dark):
    T = lambda q: [(x + k * (a * math.cos(math.radians(ang)) - c * math.sin(math.radians(ang))), y + k * (a * math.sin(math.radians(ang)) + c * math.cos(math.radians(ang)))) for a, c in q]      # noqa: E731, B023
    for a, L, w in ((62, 0.62, 0.17), (20, 0.92, 0.19), (3, 1.0, 0.2), (-14, 0.93, 0.19), (-32, 0.75, 0.17)):
        t = math.radians(90 + a); o = (0.30 * math.cos(t) * 1.1, 0.12 + 0.25 * math.sin(t)); b.limb(T([o, (o[0] + (L - 0.35) * 0.55 * math.cos(t), o[1] + (L - 0.35) * 0.55 * math.sin(t)), (o[0] + (L - 0.2) * math.cos(t), o[1] + (L - 0.2) * math.sin(t))]), [w * k, w * k * 0.95, w * k * 0.8], col, 0.045)
    b.fill(smooth(T([(-0.34, 0.3), (-0.30, -0.15), (0, -0.32), (0.30, -0.15), (0.34, 0.3), (0, 0.44)])), col, 0.05, shade=(dark, ang - 90, 0.5, 0.06)); b.eye(*T([(0, 0.06)])[0], 0.17 * k, TEAL, (0, 0.2), 0.12, lidc=col, turn=ang)


def hands(b):
    """The workshop's tree. It waves."""
    b.dots(lambda x, y: 0.45 - 0.08 * y, RUST, 0.10); W, D = YELLOW, "#c98a10"; br = [([(2.7, -0.1), (2.55, 1.0), (2.85, 1.9), (2.75, 2.8)], [0.75, 0.55, 0.46, 0.3], 0, 1.15), ([(2.65, 1.0), (1.7, 1.6), (1.1, 2.35)], [0.42, 0.34, 0.24], 32, 1.0), ([(2.75, 1.3), (3.8, 1.8), (4.4, 2.5)], [0.42, 0.34, 0.24], -30, 1.0), ([(2.8, 2.0), (2.0, 2.7), (1.75, 3.2)], [0.34, 0.26, 0.2], 14, 0.72), ([(2.8, 2.1), (3.5, 2.8), (3.75, 3.3)], [0.34, 0.26, 0.2], -14, 0.72), ([(2.6, 0.7), (1.4, 0.75), (0.75, 1.1)], [0.34, 0.26, 0.2], 58, 0.75), ([(2.7, 0.7), (4.1, 0.7), (4.75, 1.0)], [0.34, 0.26, 0.2], -58, 0.75)]
    for q, w, *_ in br:
        b.limb(q, w, W, 0.07, shade=(D, -60, 0.4))
    for q, w, a, k in br:
        _hand(b, q[-1][0], q[-1][1] + 0.15 * k, k, a, W, D)
    for x, y in ((0.5, 3.6), (4.95, 3.7), (0.4, 2.7), (5.1, 2.1)):
        star(b, x, y, 0.16, BONE, 4, 0.03, 45)


def worm(b):
    """Reads every file, from the inside."""
    g = np.random.default_rng(4); b.dots(lambda x, y: 0.35 - 0.07 * y, "#e0a010", 0.10)
    for x, h, w, c in ((0.15, 1.5, 0.5, TEAL), (0.7, 1.9, 0.42, CORAL), (1.15, 1.3, 0.6, BONE), (1.8, 2.05, 0.45, VIOLET), (2.3, 1.6, 0.55, TEAL), (2.9, 1.95, 0.4, BONE), (3.35, 1.45, 0.55, CORAL), (3.95, 2.0, 0.5, VIOLET), (4.5, 1.6, 0.42, BONE), (4.95, 1.85, 0.5, TEAL), (5.5, 1.4, 0.4, CORAL)):
        t = g.uniform(-0.05, 0.05); b.fill([(x, 0.05), (x + w, 0.05), (x + w + t, h), (x + t, h)], c, 0.06, shade=(BLACK, -30, 0.3, 0.07)); b.stroke([(x + 0.05, h * 0.75), (x + w - 0.05, h * 0.75)], 0.06); b.stroke([(x + 0.05, h * 0.2), (x + w - 0.05, h * 0.2)], 0.06)
    for q, w in (([(1.4, 0.9), (0.9, 2.6), (1.7, 3.5), (2.6, 2.9), (2.55, 1.0)], 0.62), ([(3.6, 1.1), (3.45, 2.6), (4.3, 3.1), (4.75, 3.25)], 0.7)):
        b.limb(q, [w, w, w, w], PINK, 0.08, shade=(CORAL, -90, 0.5)); c = smooth(q, 10, False)
        for i in range(3, len(c) - 1, 3):
            d = c[i + 1] - c[i - 1]; d = d / np.linalg.norm(d); n = np.array([-d[1], d[0]]) * w * 0.48; b.stroke([c[i] - n, c[i] + d * 0.05, c[i] + n], 0.045)
    b.disc(2.52, 1.35, 0.42, BLACK, 0, ry=0.3); b.disc(1.4, 1.0, 0.42, BLACK, 0, ry=0.3); b.disc(3.62, 1.2, 0.45, BLACK, 0, ry=0.3)
    b.fill(smooth([(4.4, 3.85), (4.15, 3.2), (4.5, 2.6), (5.3, 2.6), (5.75, 3.2), (5.4, 3.85), (4.9, 4.0)]), PINK, 0.08, shade=(CORAL, -90, 0.4))
    for x in (4.75, 5.3):
        b.eye(x, 3.3, 0.22, VIOLET, (-0.2, -0.6), 0.25, lidc=PINK); b.stroke(oval(x, 3.28, 0.32), 0.05)
    b.fill(np.concatenate([oval(5.0, 2.95, 0.42, 0.28, 0, 16, 180, 360)]), BLACK, 0.04); b.teeth([(4.62, 2.95), (5.38, 2.95)], 5, 0.13, "#ffffff", -1, 0.02); b.fill([(4.55, 2.62), (5.35, 2.5), (5.45, 2.95), (5.1, 2.8), (4.95, 2.92), (4.75, 2.78)], BONE, 0.045); b.cap(4.95, 3.85, 0.85, -4)


def bottles(b):
    """Poison, poison, soup, poison."""
    b.stroke([(0, 0.12), (5, 0.12)], 0.12); xs = [0.45, 1.25, 1.95, 2.75, 3.6, 4.45]
    for i, (x, h, w, c) in enumerate(zip(xs, (1.35, 1.0, 1.55, 1.15, 1.45, 1.1), (0.62, 0.6, 0.46, 0.78, 0.6, 0.7), (YELLOW, CORAL, TEAL, YELLOW, CORAL, LILAC))):
        b.fill(smooth([(x - w / 2, 0.18), (x - w / 2, h * 0.55), (x - w * 0.17, h * 0.78), (x - w * 0.17, h), (x + w * 0.17, h), (x + w * 0.17, h * 0.78), (x + w / 2, h * 0.55), (x + w / 2, 0.18)], 5), c, 0.06, shade=(BLACK, 0, 0.35, 0.07)); b.fill([(x - w * 0.2, h), (x + w * 0.2, h), (x + w * 0.16, h + 0.16), (x - w * 0.16, h + 0.16)], BONE, 0.045)
        y = 0.18 + h * 0.24
        for e in (-1, 1):
            b.disc(x + e * w * 0.2, y + 0.09, 0.085, BLACK, 0); b.disc(x + e * w * 0.2 + 0.02, y + 0.09, 0.03, BONE, 0)
        b.teeth([(x - w * 0.24, y - 0.05), (x + w * 0.24, y - 0.05)], 4, 0.09, BONE, -1, 0.02)


def sloth(b):
    """Night shift, hour eleven."""
    F, D = "#c98f4a", "#7a4a1c"; b.disc(3.6, 3.2, 1.0, YELLOW, 0.06, shade=("#e09a18", -40, 0.5)); stars(b, 9, 6, YELLOW, (0.2, 2.8, 2.6, 4.3)); b.stroke(smooth([(-0.1, 3.75), (1.5, 3.5), (3.5, 3.45), (5.1, 3.7)], 10, False), 0.17); b.stroke(smooth([(-0.1, 3.75), (1.5, 3.5), (3.5, 3.45), (5.1, 3.7)], 10, False), 0.09, BONE)
    for q in ([(1.4, 1.9), (0.95, 2.7), (1.1, 3.5)], [(3.4, 1.5), (4.1, 2.4), (3.95, 3.45)]):
        b.fill(jag(tube(q, [0.6, 0.46, 0.34]), 0.07, 0.15, 3), F, 0.06); claw(b, q[-1][0], q[-1][1] + 0.05, 0.3, 80, 3, BONE, 20)
    b.fill(jag(smooth([(1.1, 2.0), (1.5, 2.35), (2.6, 2.15), (3.7, 1.9), (4.0, 1.2), (3.4, 0.45), (2.2, 0.25), (1.2, 0.8)]), 0.10, 0.18, 5), F, 0.08, shade=(D, -90, 0.6))
    for q in ([(1.9, 2.0), (1.7, 2.8), (2.0, 3.45)], [(2.9, 1.9), (3.05, 2.7), (2.95, 3.4)]):
        b.fill(jag(tube(q, [0.6, 0.44, 0.34]), 0.07, 0.15, 4), F, 0.06); claw(b, q[-1][0], q[-1][1] + 0.05, 0.3, 90, 3, BONE, 20)
    b.fill(jag(smooth([(1.3, 2.15), (0.55, 1.9), (0.35, 1.2), (0.85, 0.65), (1.6, 0.7), (2.0, 1.3), (1.85, 1.95)]), 0.07, 0.16, 8), F, 0.08); b.fill(smooth([(1.2, 1.9), (0.7, 1.65), (0.65, 1.1), (1.15, 0.82), (1.65, 1.1), (1.68, 1.65)]), CREAM, 0.05)
    for e in (-1, 1):
        b.fill(smooth([(1.18 + e * 0.12, 1.55), (1.18 + e * 0.45, 1.55), (1.18 + e * 0.5, 1.2), (1.18 + e * 0.2, 1.3)]), D, 0); b.stroke(oval(1.18 + e * 0.29, 1.45, 0.11, 0.08, 0, 10, 180, 360), 0.045)
    b.disc(1.18, 1.22, 0.11, BLACK, 0, ry=0.08); b.stroke(oval(1.18, 1.12, 0.22, 0.1, 0, 12, 190, 350), 0.045); b.fill(smooth([(0.75, 1.9), (1.65, 2.0), (1.45, 2.5), (0.5, 2.75), (0.12, 2.35), (0.6, 2.3)]), CORAL, 0.06); b.disc(0.12, 2.3, 0.15, BONE, 0.05); b.stroke([(0.72, 1.88), (1.68, 1.98)], 0.17); b.stroke([(0.72, 1.88), (1.68, 1.98)], 0.10, BONE)
    for i, (x, y, k) in enumerate(((2.05, 0.95, 0.1), (2.35, 0.65, 0.14))):
        b.disc(x, y, k, MINT, 0.04)


def sheepmoon(b):
    """The children's wall: count the sheep. There is less of them every night."""
    b.dots(lambda x, y: 0.55 * np.clip(1 - np.hypot(x - 1.9, y - 2.7) / 3.6, 0, 1), VIOLET, 0.12); stars(b, 22, 9, YELLOW, (3.2, 2.6, 7.8, 4.3)); b.fill(smooth([(-0.3, -0.3), (-0.2, 0.7), (1.5, 0.95), (3.5, 0.6), (5.5, 0.85), (8.3, 0.55), (8.3, -0.3)]), TEAL, 0.08, shade=(PINE, -90, 0.7)); moon(b, 1.75, 2.6, 1.42, YELLOW, 0.09, "smile", 6, 4)
    b.fill(smooth([(0.9, 3.75), (2.6, 3.8), (3.3, 3.0), (3.15, 2.3), (2.9, 2.75), (2.35, 3.35), (1.2, 3.4)], 6), CORAL, 0.07); b.disc(3.12, 2.2, 0.2, BONE, 0.05)
    b.stroke([(4.55, 0.4), (4.55, 1.6)], 0.14, BONE); b.stroke([(5.35, 0.4), (5.35, 1.6)], 0.14, BONE); b.stroke([(4.4, 1.35), (5.5, 1.35)], 0.13, BONE); b.stroke([(4.4, 0.95), (5.5, 0.95)], 0.13, BONE)
    for i, (x, y, a, bones) in enumerate(((3.6, 1.55, 18, 0), (5.0, 2.55, 0, 1), (6.75, 1.5, -14, 2))):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); T = lambda q: [(x + u * c - v * s, y + u * s + v * c) for u, v in q]                                       # noqa: E731, B023
        for u in (-0.38, -0.2, 0.25, 0.42):
            b.stroke(T([(u, -0.25), (u + (0.1 if u > 0 else -0.1), -0.72)]), 0.08, BONE if bones == 2 else BLACK)
        if bones < 2:
            b.fill(smooth(T([(0.62 * math.cos(t) * (1 + 0.13 * (k % 2)), 0.42 * math.sin(t) * (1 + 0.2 * (k % 2))) for k, t in enumerate(np.linspace(0, 2 * math.pi, 18, endpoint=False))]), 5), BONE, 0.06, shade=("#b9a98c", -90, 0.5))
        if bones:
            b.stroke(T([(-0.55, 0.12), (0.55, 0.12)]), 0.08, BLACK if bones == 1 else BONE)
            for u in np.linspace(-0.4, 0.35, 5):
                b.stroke(smooth(T([(u, 0.12), (u + 0.1, -0.05), (u, -0.28)]), 6, False), 0.05, BLACK if bones == 1 else BONE)
        q = T([(0.78, 0.28)])[0]; b.fill(smooth(T([(0.6, 0.45), (0.98, 0.42), (1.12, 0.12), (0.92, 0.0), (0.62, 0.15)])), BONE if bones else BLACK, 0.05); b.disc(q[0] + 0.05, q[1], 0.065, YELLOW if not bones else BLACK, 0)


def shadow(b):
    """The quiet room. It sits very still."""
    b.fill(jag(smooth([(0.5, -0.1), (0.55, 1.4), (1.2, 2.7), (2.2, 3.35), (3.5, 3.55), (4.8, 3.35), (5.8, 2.7), (6.45, 1.4), (6.5, -0.1)]), 0.16, 0.22, 6), BLACK, 0.0)
    for e in (-1, 1):
        b.fill(jag(smooth([(3.5 + e * 0.5, 3.3), (3.5 + e * 0.75, 4.35), (3.5 + e * 1.15, 4.45), (3.5 + e * 1.45, 3.1)]), 0.06, 0.15, 3), BLACK, 0); b.disc(3.5 + e * 0.85, 2.55, 0.42, BONE, 0); b.disc(3.5 + e * 0.85, 2.42, 0.17, BLACK, 0)
        for i in range(3):
            b.stroke([(3.5 + e * (0.35 + 0.0 * i), 2.0 - 0.1 * i), (3.5 + e * 1.6, 2.15 - 0.22 * i)], [0.02, 0.05], BONE)
        b.stroke(oval(3.5 + e * 1.6, 0.5, 0.5, 0.42, 0, 18, 20, 160), 0.05, BONE)
        for i in range(3):
            b.stroke([(3.5 + e * (1.4 + 0.2 * i), 0.1), (3.5 + e * (1.4 + 0.2 * i), 0.3)], 0.05, BONE)
    b.fill([(3.35, 2.15), (3.65, 2.15), (3.5, 2.0)], CORAL, 0); b.stroke([(3.5, 2.0), (3.5, 1.85)], 0.04, BONE); b.fill([(3.36, 1.84), (3.64, 1.84), (3.62, 1.55), (3.38, 1.55)], BONE, 0); b.stroke([(3.5, 1.84), (3.5, 1.55)], 0.03); b.cap(3.5, 3.42, 0.9)


def hippo(b):
    """The tub has been occupied since spring."""
    F, D = LILAC, VIOLET; b.dots(lambda x, y: 0.12 + 0.09 * y, CORAL, 0.10); b.fill(smooth([(0.35, -0.1), (0.5, 1.4), (1.3, 2.1), (3.5, 2.1), (4.3, 1.4), (4.45, -0.1)]), F, 0.09, shade=(D, -90, 0.6))
    b.fill(smooth([(2.4, 3.75), (1.55, 3.5), (1.35, 2.8), (0.95, 2.2), (1.2, 1.55), (2.4, 1.3), (3.6, 1.55), (3.85, 2.2), (3.45, 2.8), (3.25, 3.5)]), F, 0.09, shade=(D, -90, 0.45))
    for e in (-1, 1):
        b.disc(2.4 + e * 0.95, 3.5, 0.24, F, 0.07); b.eye(2.4 + e * 0.48, 3.05, 0.25, YELLOW, (0, 0.0), 0.5, lidc=F); b.disc(2.4 + e * 0.5, 2.3, 0.14, BLACK, 0, ry=0.10); b.fill([(2.4 + e * 0.55, 1.78), (2.4 + e * 0.95, 1.86), (2.4 + e * 0.78, 1.38)], BONE, 0.05)
    b.stroke(smooth([(1.15, 1.95), (1.8, 1.72), (2.4, 1.85), (3.0, 1.72), (3.65, 1.95)], 8, False), 0.08); b.fill(smooth([(1.45, 3.3), (1.2, 3.8), (1.75, 4.3), (2.4, 4.4), (3.05, 4.3), (3.6, 3.8), (3.35, 3.3), (2.4, 3.55)]), TEAL, 0.08, shade=(PINE, -60, 0.5)); g = np.random.default_rng(12)
    for _ in range(9):
        a, q = g.uniform(0.3, 2.8), g.uniform(0.2, 0.75); b.disc(2.4 + q * math.cos(a) * 1.2, 3.62 + q * math.sin(a) * 0.8, 0.07, YELLOW, 0.02)
    for _ in range(34):
        x = g.uniform(0.1, 4.7); b.disc(x, g.uniform(0.0, 0.9), g.uniform(0.12, 0.34), "#ffffff", 0.045, shade=(PINK, -60, 0.5, 0.06))
    b.fill(smooth([(3.7, 1.0), (3.75, 1.45), (4.05, 1.6), (4.45, 1.45), (4.55, 1.05), (4.2, 0.9)], 6), YELLOW, 0.05); b.disc(4.45, 1.68, 0.2, YELLOW, 0.05); b.fill([(4.6, 1.72), (4.78, 1.66), (4.6, 1.6)], CORAL, 0.03); b.disc(4.48, 1.73, 0.04, BLACK, 0)


def giraffe(b):
    """Two floors tall, sore throat."""
    g = np.random.default_rng(5); b.dots(lambda x, y: 0.42 - 0.03 * y, "#0fa088", 0.14)
    for x, dx in ((1.0, -0.25), (1.65, 0.1), (2.55, -0.05), (3.1, 0.25)):
        b.limb([(x, 3.0), (x + dx * 0.5, 1.6), (x + dx, 0.2)], [0.5, 0.3, 0.26], YELLOW, 0.08); b.fill([(x + dx - 0.17, 0.02), (x + dx + 0.17, 0.02), (x + dx + 0.13, 0.36), (x + dx - 0.13, 0.36)], BLACK, 0.02)
    b.fill(smooth([(0.7, 3.4), (0.75, 2.6), (1.9, 2.35), (3.3, 2.6), (3.5, 3.5), (2.7, 4.2), (1.5, 4.1)]), YELLOW, 0.09); b.limb([(2.75, 3.5), (2.6, 5.4), (2.3, 7.4), (2.2, 8.2)], [1.05, 0.72, 0.58, 0.55], YELLOW, 0.09)
    for _ in range(60):
        y = g.uniform(2.6, 8.0); x = np.interp(y, [2.6, 3.8, 5.4, 7.4, 8.2], [g.uniform(0.9, 3.2), g.uniform(1.6, 3.1), 2.6 + g.uniform(-0.25, 0.25), 2.3 + g.uniform(-0.2, 0.2), 2.2]); r = g.uniform(0.12, 0.24) * (1.25 if y < 4 else 0.8); b.fill(oval(x, y, r, r * 0.85, g.uniform(0, 90), 6) + g.uniform(-0.03, 0.03, (6, 2)), CORAL, 0.03)
    for y in (4.75, 5.05, 5.35, 5.65, 5.95):
        x = np.interp(y, [3.5, 5.4, 7.4], [2.75, 2.6, 2.3]); b.stroke([(x - 0.46, y - 0.08), (x + 0.46, y + 0.1)], 0.36, BLACK, 0.05); b.stroke([(x - 0.44, y - 0.08), (x + 0.44, y + 0.1)], 0.27, BONE, 0.12)
    for e in (-1, 1):
        b.stroke([(2.15 + e * 0.2, 8.6), (2.15 + e * 0.32, 9.15)], 0.10); b.disc(2.15 + e * 0.33, 9.2, 0.11, CORAL, 0.04); b.fill(smooth([(2.15 + e * 0.4, 8.6), (2.15 + e * 1.05, 8.85), (2.15 + e * 0.95, 8.45)]), YELLOW, 0.06)
    b.fill(smooth([(2.15, 8.85), (1.7, 8.7), (1.6, 8.15), (1.72, 7.55), (2.15, 7.3), (2.58, 7.55), (2.7, 8.15), (2.6, 8.7)]), YELLOW, 0.08, shade=("#d08a10", -90, 0.5)); b.fill(smooth([(2.15, 7.9), (1.75, 7.75), (1.8, 7.42), (2.15, 7.28), (2.5, 7.42), (2.55, 7.75)]), BONE, 0.06)
    for e in (-1, 1):
        b.eye(2.15 + e * 0.27, 8.3, 0.17, TEAL, (0, -0.7), 0.4, lidc=YELLOW, lash=3); b.disc(2.15 + e * 0.14, 7.68, 0.05, BLACK, 0)
    b.stroke([(2.2, 7.48), (3.0, 7.62)], 0.08); b.stroke([(2.2, 7.48), (3.0, 7.62)], 0.045, BONE); b.disc(3.05, 7.63, 0.08, CORAL, 0.03)


def stork(b):
    """Delivers at all hours. Does not say what."""
    b.dots(lambda x, y: 0.42 - 0.03 * y, "#8f78e8", 0.14); moon(b, 3.0, 8.4, 0.75, YELLOW, 0.07, "sleep", 4, 2)
    b.limb([(1.75, 4.2), (1.6, 2.4), (1.85, 0.4)], [0.2, 0.15, 0.13], CORAL, 0.06); b.limb([(2.15, 4.2), (2.75, 2.9), (2.0, 2.2)], [0.2, 0.15, 0.13], CORAL, 0.06); claw(b, 1.85, 0.35, 0.42, -60, 3, CORAL, 34); claw(b, 2.0, 2.2, 0.34, -150, 3, CORAL, 30)
    b.fill(smooth([(0.8, 4.3), (1.3, 3.9), (2.4, 4.0), (3.1, 4.7), (3.2, 5.6), (2.6, 6.0), (1.7, 5.7), (1.0, 5.0)]), BONE, 0.09, shade=("#b9a98c", -90, 0.5))
    for i in range(5):
        b.fill(smooth([(2.5 - i * 0.12, 5.4 - i * 0.18), (1.6 - i * 0.1, 5.0 - i * 0.2), (0.35 + i * 0.04, 4.35 - i * 0.22), (1.5 - i * 0.05, 4.55 - i * 0.2)]), BLACK if i % 2 == 0 else DUSK, 0.05, ink=BONE if i % 2 else BLACK)
    b.limb([(2.75, 5.5), (3.1, 6.3), (2.5, 6.9), (2.2, 7.5)], [0.62, 0.45, 0.38, 0.42], BONE, 0.08); b.disc(2.15, 7.75, 0.42, BONE, 0.08); b.fill([(1.85, 7.95), (1.9, 7.5), (0.25, 6.35)], CORAL, 0.07, shade=(RUST, -90, 0.5)); b.stroke([(1.9, 7.7), (0.4, 6.45)], 0.05); b.eye(2.1, 7.85, 0.15, YELLOW, (-0.4, -0.4), 0.2, lidc=BONE); b.cap(2.3, 8.1, 0.62, -12)
    b.stroke([(0.62, 6.6), (0.75, 5.95)], 0.07); b.fill(smooth([(0.75, 6.1), (0.25, 5.6), (0.3, 5.0), (0.8, 4.75), (1.3, 5.05), (1.3, 5.6)]), YELLOW, 0.08, shade=("#d08a10", -90, 0.6)); b.eye(0.62, 5.35, 0.13, CORAL, (0, -0.3)); b.eye(0.98, 5.35, 0.13, CORAL, (0, -0.3)); b.teeth([(0.55, 5.1), (1.05, 5.1)], 4, 0.1, "#ffffff", -1, 0.02)


# ================================================================================================= the lower floor and the halls
def beetles(b):
    """Undertakers, on time as ever."""
    b.stroke([(0, 0.10), (5, 0.10)], 0.10); b.fill(smooth([(0.75, 1.02), (1.1, 1.52), (3.9, 1.52), (4.3, 1.02), (3.9, 0.9), (1.1, 0.9)], 5), YELLOW, 0.06, shade=("#d08a10", -90, 0.6)); b.stroke([(0.4, 0.94), (4.65, 0.94)], 0.13); moon(b, 3.72, 1.28, 0.30, CREAM, 0.045, "sleep", 2, 3)
    for i, (x, c) in enumerate(((0.75, CORAL), (1.75, VIOLET), (2.75, CORAL), (3.75, VIOLET), (4.5, CORAL))):
        for u in (-0.26, -0.02, 0.22):
            b.stroke([(x + u, 0.42), (x + u * 1.6 + 0.08 * (-1) ** i, 0.28), (x + u * 1.5, 0.12)], 0.05)
        b.fill(smooth([(x - 0.42, 0.45), (x - 0.25, 0.80), (x + 0.12, 0.84), (x + 0.3, 0.55), (x + 0.2, 0.33), (x - 0.25, 0.32)], 6), c, 0.05, shade=(BLACK, -90, 0.35, 0.06)); b.stroke([(x - 0.05, 0.84), (x - 0.1, 0.34)], 0.035); b.disc(x + 0.36, 0.52, 0.15, BLACK, 0.02); b.disc(x + 0.41, 0.56, 0.045, YELLOW, 0)
        b.stroke(smooth([(x + 0.42, 0.63), (x + 0.52, 0.8), (x + 0.44, 0.86)], 6, False), 0.03)


def flower(b):
    """Behind the wreath: the biggest one is not dead."""
    c = np.array([2.7, 2.05]); g = np.random.default_rng(3); b.dots(lambda x, y: 0.12 + 0.1 * y, "#ff8a7a", 0.10); b.limb([(2.7, 1.0), (2.5, 0.4), (2.8, -0.1)], [0.4, 0.36, 0.45], TEAL, 0.08)
    for r0, L, w, col, n, o in ((1.0, 1.55, 0.62, VIOLET, 14, 0.5), (0.9, 1.25, 0.62, YELLOW, 14, 0.0)):
        for i in range(n):
            a = (i + o) / n * 2 * math.pi; u, v = np.array([math.cos(a), math.sin(a)]), np.array([-math.sin(a), math.cos(a)]); q = L * g.uniform(0.9, 1.1); b.fill(smooth([c + u * r0 - v * w * 0.3, c + u * (r0 + q * 0.5) - v * w * 0.5, c + u * (r0 + q), c + u * (r0 + q * 0.5) + v * w * 0.5, c + u * r0 + v * w * 0.3], 6), col, 0.055, shade=(BLACK if col == VIOLET else CORAL, math.degrees(a) + 180, 0.4, 0.09))
    b.disc(c[0], c[1], 1.12, BLACK, 0); b.fill(np.concatenate([oval(c[0], c[1] - 0.08, 0.92, 0.72, 0, 24, 180, 360), smooth([(c[0] + 0.9, c[1] - 0.05), c + [0, 0.18], (c[0] - 0.9, c[1] - 0.05)], 8, False)]), CORAL, 0.05, shade=(RUST, 90, 0.7)); b.teeth(np.concatenate([oval(c[0], c[1] - 0.08, 0.92, 0.72, 0, 14, 180, 360)]), 9, 0.32, BONE, 1, 0.035); b.teeth([(c[0] + 0.88, c[1] - 0.05), c + [0, 0.17], (c[0] - 0.88, c[1] - 0.05)], 8, 0.30, BONE, 1, 0.035)
    for e in (-1, 1):
        b.eye(c[0] + e * 0.42, c[1] + 0.58, 0.27, YELLOW, (0, -0.4), 0.3, lidc=CORAL, turn=-e * 14)
    for s, y in ((-1, 0.75), (1, 0.55)):
        q = 2.7 + s * 0.1; b.fill(smooth([(q, y * 0.5), (q + s * 0.8, y + 0.35), (q + s * 1.9, y + 0.1), (q + s * 1.0, y - 0.35)]), TEAL, 0.07, shade=(PINE, -90, 0.5))


def mice(b):
    """Two porters and a very heavy cheese."""
    b.stroke([(0, 0.12), (5, 0.12)], 0.06)
    for x, e in ((0.95, 1), (4.15, 1)):
        b.stroke(smooth([(x - 0.3, 0.5), (x - 0.75, 0.35), (x - 0.7, 0.8), (x - 0.95, 0.95)], 8, False), 0.06); b.fill(smooth([(x - 0.35, 0.35), (x - 0.32, 0.9), (x, 1.12), (x + 0.3, 0.85), (x + 0.32, 0.35)]), CORAL if x < 2 else TEAL, 0.06, shade=(BLACK, -90, 0.35, 0.07))
        for u, d in ((-0.15, -0.12), (0.17, 0.14)):
            b.stroke([(x + u, 0.4), (x + u + d, 0.14)], 0.10); b.stroke([(x + u + d, 0.13), (x + u + d + 0.16, 0.13)], 0.09)
        for q in (-0.22, 0.22):
            b.disc(x + q + 0.02, 1.62, 0.22, "#9a94a8", 0.055); b.disc(x + q + 0.02, 1.62, 0.12, PINK, 0)
        b.fill(smooth([(x - 0.25, 1.1), (x - 0.26, 1.5), (x + 0.1, 1.62), (x + 0.36, 1.42), (x + 0.62, 1.2), (x + 0.2, 1.02)]), "#9a94a8", 0.055); b.disc(x + 0.62, 1.2, 0.07, BLACK, 0); b.eye(x + 0.17, 1.38, 0.12, YELLOW, (0.4, 0)); b.cap(x - 0.02, 1.56, 0.4, 6); b.stroke([(x + 0.05, 0.9), (x + (0.5 if x < 2 else -0.5), 0.78)], 0.11)
    b.stroke([(1.25, 0.76), (3.8, 0.76)], 0.09); b.fill([(1.65, 0.8), (3.45, 0.8), (3.45, 1.15), (1.65, 1.15)], BONE, 0.05); b.fill([(1.75, 1.15), (3.4, 1.15), (3.3, 1.75), (1.9, 1.35)], YELLOW, 0.06, shade=("#d08a10", -90, 0.5))
    for x, y, r in ((2.3, 1.3, 0.09), (2.9, 1.45, 0.11), (3.1, 1.25, 0.06), (2.6, 1.28, 0.05)):
        b.disc(x, y, r, "#d08a10", 0.03)


# ================================================================================================= shapes in one ink (white takes the color of the wall)
W1 = "#ffffff"


def door_a(b):
    """A mouth round a door: 2.1 x 2.8 m stays open in the middle (x 0.55 to 2.65 of 3.2)."""
    a, c, h = 0.52, 2.68, 2.84; b.fill([(0.12, -0.1), (0.10, 1.5), (0.16, 2.7), (0.42, 3.2), (1.0, 3.38), (2.2, 3.38), (2.78, 3.2), (3.04, 2.7), (3.10, 1.5), (3.08, -0.1)], BLACK, 0.0)
    for y in np.arange(0.35, 2.75, 0.48):
        for x, s in ((0.14, 1), (3.06, -1)):
            b.fill([(x, y - 0.2), (x, y + 0.2), (x + s * 0.30, y + 0.02)], W1, 0)
    for x in np.arange(0.62, 2.7, 0.40):
        b.fill([(x - 0.17, 3.30), (x + 0.17, 3.30), (x, 2.98)], W1, 0)
    del a, c, h


def door_b(b):
    """Two arms that hold the door."""
    for e in (-1, 1):
        f = lambda q: [(1.6 + e * a, c) for a, c in q]                                                                                                # noqa: E731, B023
        b.limb(f([(1.33, -0.1), (1.30, 1.4), (1.34, 2.5), (1.0, 3.05), (0.45, 3.12)]), [0.46, 0.36, 0.38, 0.32, 0.24], BLACK, 0)
        for i in range(4):
            b.limb(f([(0.55, 3.10), (0.30 - 0.02 * i, 3.30 - 0.12 * i), (0.10, 3.32 - 0.16 * i)]), [0.13, 0.12, 0.08], BLACK, 0)
        for y in (0.5, 1.0, 1.5, 2.0):
            b.stroke(f([(1.20, y), (1.33, y + 0.10), (1.46, y)]), 0.05, W1)


def arch_a(b):
    """A ribcage round an archway of 4.4 x 3.6 m."""
    p = np.concatenate([[(0.42, -0.1), (0.42, 1.5)], oval(2.6, 1.5, 2.2, 2.12, 0, 26, 180, 0)[1:-1], [(4.78, 1.5), (4.78, -0.1)]]); b.stroke(p, 0.52, BLACK, 0.1)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    for t in np.linspace(0.25, s[-1] - 0.25, 19):
        q = np.array([np.interp(t, s, p[:, 0]), np.interp(t, s, p[:, 1])]); d = np.array([np.interp(t + 0.05, s, p[:, 0]), np.interp(t + 0.05, s, p[:, 1])]) - q; d = d / max(np.linalg.norm(d), 1e-6); n = np.array([-d[1], d[0]]); b.fill([q - d * 0.15 + n * 0.12, q + d * 0.15 + n * 0.12, q + n * 0.60], BLACK, 0); b.disc(q[0] - n[0] * 0.03, q[1] - n[1] * 0.03, 0.07, W1, 0)


def lid(b):
    """Every lamp on the ceiling is an eye."""
    b.fill(np.concatenate([smooth([(0.1, 0.62), (0.55, 1.0), (1.1, 1.13), (1.65, 1.0), (2.1, 0.62)], 8, False), smooth([(2.1, 0.62), (1.65, 0.26), (1.1, 0.12), (0.55, 0.26), (0.1, 0.62)], 8, False)]), W1, 0.09); b.disc(1.1, 0.62, 0.44, BLACK, 0); b.disc(1.1, 0.62, 0.34, W1, 0)
    for i in range(5):
        a = math.radians(35 + 27.5 * i); b.stroke([(1.1 + 0.95 * math.cos(a), 0.62 + 0.5 * math.sin(a)), (1.1 + 1.15 * math.cos(a), 0.62 + 0.62 * math.sin(a))], [0.09, 0.03])


NIGHT = "#1b1150"
WALLS = {"owl": (10.0, 6.6, owl, NIGHT, 68), "moonfloor": (7.5, 7.5, moonfloor, NIGHT, 64), "octopus": (5.0, 4.5, octopus, YELLOW), "birds": (7.5, 2.1, birds, CORAL, 58), "xraycat": (4.6, 4.5, xraycat, "#063f3a"), "bat": (4.4, 3.3, bat, "#2a0a10"), "croc": (5.6, 4.5, croc, PINK), "raccoon": (5.0, 4.5, raccoon, YELLOW), "toad": (4.9, 3.7, toad, YELLOW),
         "salamander": (4.0, 4.5, salamander, "#3a0c10"), "centibody": (3.6, 4.5, centibody, LILAC), "centihead": (3.6, 4.5, centihead, LILAC), "spider": (5.0, 5.0, spider, "#0a2c2a", 75), "wolf": (5.0, 4.5, wolf, CORAL), "cat9": (5.0, 4.5, cat9, MINT), "puffer": (4.0, 4.5, puffer, LILAC), "hands": (5.5, 4.5, hands, CORAL), "worm": (6.0, 4.5, worm, YELLOW, 83),
         "bottles": (5.0, 1.9, bottles, "#0a2c2a", 64), "sloth": (5.0, 4.5, sloth, DUSK), "sheepmoon": (8.0, 4.5, sheepmoon, DUSK, 78), "shadow": (7.0, 4.5, shadow, "#f7efdc", 60), "hippo": (4.8, 4.5, hippo, PINK), "giraffe": (4.0, 9.5, giraffe, MINT, 60), "stork": (4.0, 9.5, stork, LILAC, 60), "beetles": (5.0, 1.7, beetles, MINT, 71), "flower": (5.4, 4.5, flower, CORAL), "mice": (5.0, 1.9, mice, CREAM, 64),
         "door_a": (3.2, 3.5, door_a, W1, 76), "door_b": (3.2, 3.5, door_b, W1, 76), "arch_a": (5.2, 4.4, arch_a, W1, 66), "lid": (2.2, 1.25, lid, W1, 84)}


# ================================================================================================= strips that repeat every 5 m (white takes the color of the room)
def _across(n, f, per=5.0):
    for i in range(-1, n + 1):
        f((i + 0.5) / n * per, i)


def _base(b, y=0.26):
    """The black skirting, torn along its top."""
    g = np.random.default_rng(3); x = np.linspace(0, 5, 41); h = y + g.uniform(-0.035, 0.05, 41); h[-1] = h[0]; b.fill(np.concatenate([[(0, -0.1)], np.stack([x, h], 1), [(5, -0.1)]]), BLACK, 0)


def _rail(b, y=1.17, w=0.15):
    b.fill([(-0.1, y - w / 2), (5.1, y - w / 2), (5.1, y + w / 2), (-0.1, y + w / 2)], BLACK, 0)


def feathers(b):
    b.dots(lambda x, y: 0.55 - 0.40 * y, BLACK, 5 / math.sqrt(2) / 48, 45)
    for j, y in enumerate((0.88, 0.56)):
        _across(8, lambda x, i, y=y, j=j: b.fill(np.concatenate([[(x - 0.3125 + 0.3125 * j, 1.2)], oval(x + 0.3125 * j, y, 0.3125, 0.30, 0, 16, 180, 360), [(x + 0.3125 + 0.3125 * j, 1.2)]]), W1, 0.055, wob=0.15) if j else None)
        _across(8, lambda x, i, y=y, j=j: b.stroke([(x + 0.3125 * j, y + 0.12), (x + 0.3125 * j, y - 0.17)], [0.06, 0.02], BLACK, 0.1) if j else None)
    _across(8, lambda x, i: b.fill(np.concatenate([[(x - 0.3125, 1.2)], oval(x, 0.92, 0.3125, 0.26, 0, 16, 180, 360), [(x + 0.3125, 1.2)]]), W1, 0.055, wob=0.15)); _across(8, lambda x, i: b.stroke([(x, 1.05), (x, 0.78)], [0.06, 0.02], BLACK, 0.1)); _base(b); _rail(b)


def bite(b):
    b.fill([(-0.1, 0), (5.1, 0), (5.1, 1.2), (-0.1, 1.2)], BLACK, 0); g = np.random.default_rng(5); up, dn = g.uniform(-0.05, 0.08, 9), g.uniform(-0.05, 0.08, 9)
    _across(9, lambda x, i: b.fill([(x - 0.24, 0.24), (x + 0.24, 0.24), (x + 0.03, 0.74 + up[i % 9])], W1, 0)); _across(9, lambda x, i: b.fill([(x + 0.04, 1.13), (x + 0.52, 1.13), (x + 0.28, 0.66 + dn[i % 9])], W1, 0)); b.fill([(-0.1, 0.19), (5.1, 0.19), (5.1, 0.25), (-0.1, 0.25)], W1, 0); _rail(b, 1.19, 0.12)


def fire(b):
    g = np.random.default_rng(9); H, s = g.uniform(0.62, 1.12, 10), g.uniform(-0.12, 0.12, 10); b.dots(lambda x, y: 0.75 - 0.62 * y, BLACK, 5 / math.sqrt(2) / 44, 45)
    _across(10, lambda x, i: b.fill(smooth([(x - 0.33, -0.1), (x - 0.27, 0.30), (x - 0.10 + s[i % 10] * 0.3, 0.55), (x + s[i % 10], H[i % 10]), (x + 0.12 + s[i % 10] * 0.2, 0.52), (x + 0.28, 0.32), (x + 0.33, -0.1)], 8), BLACK, 0)); _across(10, lambda x, i: b.fill(smooth([(x - 0.12, 0.16), (x - 0.06, 0.36), (x + s[i % 10] * 0.3, H[i % 10] * 0.62), (x + 0.10, 0.34), (x + 0.12, 0.16)], 8), W1, 0)); _base(b, 0.14)
    _rail(b, 1.21, 0.08)


def water(b):
    x = np.linspace(-0.2, 5.2, 109)
    for y, w, p in ((1.0, 0.09, 0.0), (0.74, 0.14, 0.6), (0.45, 0.22, 1.2)):
        q = np.abs(np.sin((x * 8 / 5 * math.pi) / 1.0 + p)); b.stroke(np.stack([x, y - 0.17 * q + 0.08], 1), w, BLACK, 0.0)
    _across(8, lambda x, i: b.disc(x + 0.1, 0.62, 0.05, BLACK, 0)); _base(b); _rail(b, 1.20, 0.09)


def _rib(b, x, lo):
    y = np.linspace(-0.3, 4.6, 40); c = np.stack([x + 0.95 * (np.clip(y, 0, 5) / 4.5) ** 1.7, y - lo], 1); w = np.interp(y, [0, 0.8, 4.5], [0.44, 0.34, 0.20]); b.fill(tube(c[::3], w[::3], 6), W1, 0.075, wob=0.1)


def ribs_low(b):
    b.dots(lambda x, y: 0.92 - 0.10 * y, BLACK, 5 / math.sqrt(2) / 40, 45); _across(4, lambda x, i: _rib(b, x, 0.0)); _base(b, 0.24)
    _across(4, lambda x, i: b.disc(x + 0.02, 0.62, 0.075, BLACK, 0))


def ribs_up(b):
    b.dots(lambda x, y: 0.80 - 0.42 * np.clip(y / 1.2, 0, 1) + 0.62 * np.clip((y - 1.6) / 1.6, 0, 1), BLACK, 5 / math.sqrt(2) / 40, 45); _across(4, lambda x, i: _rib(b, x, 1.25)); b.fill([(-0.1, 3.08), (5.1, 3.08), (5.1, 3.4), (-0.1, 3.4)], BLACK, 0)


def fade(b):
    b.dots(lambda x, y: 0.95 * np.clip((y - 1.45) / 1.8, 0, 1) ** 1.6, BLACK, 5 / math.sqrt(2) / 40, 45); g = np.random.default_rng(12); L = g.uniform(0.25, 1.25, 11) ** 1.2
    _across(11, lambda x, i: b.fill(smooth([(x - 0.24, 3.4), (x - 0.10, 3.02), (x - 0.055, 3.1 - L[i % 11]), (x, 3.0 - L[i % 11]), (x + 0.055, 3.1 - L[i % 11]), (x + 0.10, 3.02), (x + 0.24, 3.4)], 8), BLACK, 0)); b.fill([(-0.1, 3.02), (5.1, 3.02), (5.1, 3.4), (-0.1, 3.4)], BLACK, 0)
    b.stroke([(1.32, 3.1), (1.32, 1.30)], 0.026, BLACK, 0)                                             # third coat: on every long wall somebody hangs about
    for s in (-1, 1):
        for i, (a, c) in enumerate(((0.30, 0.34), (0.40, 0.14), (0.40, -0.10), (0.28, -0.32))):
            b.stroke(smooth([(1.32 + s * 0.10, 1.08 + 0.04 * (1.5 - i)), (1.32 + s * a * 0.75, 1.08 + c * 0.55 + 0.12), (1.32 + s * a, 1.08 + c - 0.06)], 8, False), [0.05, 0.03], BLACK, 0)
    b.disc(1.32, 1.08, 0.20, BLACK, 0, ry=0.24); [b.disc(1.32 + s * 0.075, 1.06, 0.066, W1, 0) for s in (-1, 1)]; [b.disc(1.32 + s * 0.065, 1.045, 0.030, BLACK, 0) for s in (-1, 1)]; b.stroke(oval(1.32, 0.97, 0.06, None, 0, 8, 200, 340), 0.022, W1, 0)
    x, y = 3.72, 0.98                                                                                   # and a moth that thinks the moon is a lamp
    for s in (-1, 1):
        b.fill(smooth([(x, y + 0.05), (x + s * 0.20, y + 0.36), (x + s * 0.52, y + 0.42), (x + s * 0.56, y + 0.16), (x + s * 0.34, y - 0.02), (x + s * 0.40, y - 0.26), (x + s * 0.16, y - 0.26)], 6), BLACK, 0); b.disc(x + s * 0.36, y + 0.24, 0.10, W1, 0); b.disc(x + s * 0.36, y + 0.24, 0.045, BLACK, 0); b.disc(x + s * 0.24, y - 0.13, 0.045, W1, 0); b.stroke(smooth([(x + s * 0.03, y + 0.24), (x + s * 0.10, y + 0.44), (x + s * 0.22, y + 0.50)], 6, False), 0.026, BLACK, 0)
    b.disc(x, y, 0.075, BLACK, 0, ry=0.30); [b.disc(x + s * 0.035, y + 0.17, 0.026, W1, 0) for s in (-1, 1)]


def pyjama(b):
    _across(4, lambda x, i: b.fill([(x - 0.31, -0.1), (x + 0.31, -0.1), (x + 0.31, 3.4), (x - 0.31, 3.4)], "#cfcfcf", 0)); _across(4, lambda x, i: [b.stroke([(x + s * 0.31, -0.1), (x + s * 0.31, 3.4)], 0.03, BLACK, 0.0) for s in (-1, 1)])

    def drop(x, i):
        for q in range(3):
            y = 0.42 + q * 0.95 + (0.0 if i % 2 else 0.45); u = x + 0.625
            if y < 2.75:
                b.disc(u, y, 0.155, BLACK, 0); b.disc(u + 0.075, y + 0.05, 0.135, W1, 0)
    _across(4, drop); g = np.random.default_rng(2); up = g.uniform(0.28, 0.5, 13); _across(13, lambda x, i: b.fill([(x - 0.2, 3.05), (x + 0.2, 3.05), (x, 3.05 - up[i % 13])], BLACK, 0)); b.fill([(-0.1, 3.0), (5.1, 3.0), (5.1, 3.4), (-0.1, 3.4)], BLACK, 0)


def dusk(b):
    b.dots(lambda x, y: 1.35 * np.clip((y - 0.35) / 1.5, 0, 1) ** 1.3, BLACK, 5 / math.sqrt(2) / 34, 45); b.fill([(-0.1, 1.72), (5.1, 1.72), (5.1, 3.4), (-0.1, 3.4)], BLACK, 0); g = np.random.default_rng(21)
    for x, y, r in ((0.5, 2.55, 0.15), (1.35, 2.95, 0.09), (1.75, 2.2, 0.11), (2.55, 2.75, 0.17), (3.35, 2.25, 0.10), (3.9, 2.95, 0.12), (4.6, 2.35, 0.13), (0.95, 2.05, 0.07), (3.0, 3.05, 0.06), (2.2, 2.0, 0.06)):
        star(b, x, y, r, W1, 5 if r > 0.1 else 4, 0, g.uniform(0, 60))
    for x, y, r in ((1.05, 2.62, 0.13), (3.15, 2.62, 0.12), (4.25, 2.68, 0.13)):                        # and some of the stars look back
        for s in (-1, 1):
            b.disc(x + s * r * 0.95, y, r * 0.8, W1, 0, ry=r * 0.55, turn=-s * 18); b.disc(x + s * r * 0.8, y - 0.01, r * 0.22, BLACK, 0, ry=r * 0.42)


def spine(b):
    """The runner in the corridors: a backbone, and every bone of it points to the chapel (u grows toward the hub)."""
    b.fill([(-0.1, -0.1), (5.1, -0.1), (5.1, 2.6), (-0.1, 2.6)], BLACK, 0)

    def bone(x, i):
        b.fill([(x - 0.42, 0.38), (x - 0.16, 0.34), (x + 0.42, 1.25), (x - 0.16, 2.16), (x - 0.42, 2.12), (x + 0.02, 1.25)], W1, 0)
        for s in (-1, 1):
            b.disc(x - 0.33, 1.25 + s * 0.92, 0.15, W1, 0)
        b.disc(x + 0.10, 1.25, 0.12, BLACK, 0)
    _across(4, bone)
    for y in (0.10, 2.40):
        _across(10, lambda x, i, y=y: b.stroke([(x - 0.16, y), (x + 0.16, y)], 0.07, W1, 0.0))


STRIPS = {"feathers": (1.25, 136, feathers), "bite": (1.25, 136, bite), "fire": (1.25, 136, fire), "water": (1.25, 136, water), "ribs_low": (1.25, 136, ribs_low), "fade": (3.25, 264, fade), "pyjama": (3.25, 264, pyjama), "dusk": (3.25, 264, dusk), "ribs_up": (3.25, 264, ribs_up), "spine": (2.5, 230, spine)}


# ================================================================================================= wraps (2.5 m)
def check(size):
    b = Ink(2.5, 2.5, W1, size=(size, size)); q = [(0.0, 0.0), (1.25, 1.25)]
    for x, y in q:
        b.fill([(x, y), (x + 1.25, y), (x + 1.25, y + 1.25), (x, y + 1.25)], "#5a5a5e", 0); b.fill([(x + 0.12, y + 0.12), (x + 1.13, y + 0.12), (x + 1.13, y + 1.13), (x + 0.12, y + 1.13)], "#4a4a50", 0)
    for t in (0, 1.25, 2.5):
        b.stroke([(t, -0.1), (t, 2.6)], 0.05, BLACK, 0); b.stroke([(-0.1, t), (2.6, t)], 0.05, BLACK, 0)
    for x in (0, 1.25, 2.5):
        for y in (0, 1.25, 2.5):
            b.fill([(x - 0.17, y), (x, y - 0.17), (x + 0.17, y), (x, y + 0.17)], BLACK, 0)
    return b.array(0.05, 3)


def scales(size):
    b = Ink(2.5, 2.5, "#d6d6d6", size=(size, size))
    for j in range(-2, 7):
        for i in range(-1, 5):
            x, y = (i + 0.5 * (j % 2)) * 0.625 + 0.3, j * 0.4167 + 0.2; b.fill(np.concatenate([oval(x, y, 0.3125, 0.40, 0, 16, 180, 360), [(x + 0.3125, y + 0.4), (x - 0.3125, y + 0.4)]]), ("#ffffff", "#c4c4c8", "#e4e4e4")[(i * 2 + j) % 3 if 0 <= i < 4 else (((i % 4) * 2 + j) % 3)], 0.045, wob=0.0)
    return b.array(0.05, 5)


def boards(size):
    b = Ink(2.5, 2.5, W1, size=(size, size)); g = np.random.default_rng(8)
    for i in range(8):
        y = i * 0.3125; o = (0.4, 1.5, 0.9, 2.1, 0.2, 1.7, 1.1, 2.3)[i]; b.fill([(0, y), (2.5, y), (2.5, y + 0.3125), (0, y + 0.3125)], ("#ffffff", "#cfcfd2", "#e6e6e6", "#b9b9be")[(i * 3) % 4], 0)
        for q in (0.08, 0.16, 0.24):
            b.stroke([(-0.1, y + q), (2.6, y + q)], 0.010, "#8a8a90", 0.0)
        b.stroke([(o, y), (o, y + 0.3125)], 0.04, BLACK, 0); k = g.uniform(0.5, 2.0); b.disc(k, y + 0.156, 0.085, BLACK, 0, ry=0.06); b.disc(k, y + 0.156, 0.035, W1, 0)
    for i in range(9):
        b.stroke([(-0.1, i * 0.3125), (2.6, i * 0.3125)], 0.035, BLACK, 0)
    return b.array(0.05, 9)


def web(size):
    b = Ink(2.5, 2.5, W1, size=(size, size)); c = 1.25; e = [(c + 1.25 * u, c + 1.25 * v) for u, v in ((1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1), (1, -1))]
    b.dots(lambda x, y: 0.50 * np.clip((np.maximum(np.abs(x - c), np.abs(y - c)) - 0.35) / 0.9, 0, 1), "#8c8c94", 2.5 / math.sqrt(2) / 18, 45)
    for p in e:
        b.stroke([(c, c), p], 0.028, BLACK, 0)
    for f in (0.25, 0.48, 0.72, 0.95):
        for p, q in zip(e, e[1:] + e[:1]):
            p, q = np.array(p), np.array(q); a, d = c + (p - c) * f, c + (q - c) * f; m = c + ((p + q) / 2 - c) * f * 0.84; b.stroke(smooth([a, m, d], 8, False), 0.022, BLACK, 0)
    return b.array(0.03, 2)


WRAPS = {"check": check, "scales": scales, "boards": boards, "web": web}


# ================================================================================================= third coat: paintings in the gaps of the sheet
def tongue(b):
    """The underside of a flight of stairs."""
    w, h = b.w, b.h; b.fill([(-1, -1), (w + 1, -1), (w + 1, h + 1), (-1, h + 1)], "#8a1238", 0); q = [(0.22, -0.5), (0.16, 2.0), (0.24, 4.6), (0.14, 6.6), (0.34, 7.9), (1.1, 8.42), (1.86, 7.9), (2.06, 6.6), (1.96, 4.6), (2.04, 2.0), (1.98, -0.5)]
    b.fill(smooth(q, 10), "#ff7f92", 0.11, shade=("#e0365e", 0, 0.5, 0.15)); b.stroke(smooth([(1.1, 0.0), (1.04, 2.6), (1.14, 5.2), (1.1, 7.2)], 10, False), [0.20, 0.14, 0.05], "#a81c48", 0.2); r = np.random.default_rng(3)
    for i in range(30):
        x, y = (0.42 + 0.26 * r.random() + (1.02 if i % 2 else 0.0)), 0.25 + 0.25 * i; b.disc(x, y, 0.075, "#ffc0c4", 0.035)
    b.teeth([(0.0, h), (w, h)][::-1], 6, 0.34, BONE, 1, 0.06)


def dachshund(b):
    """The longest patient of the house needs three beds. He walks the corridor instead."""
    b.dots(lambda x, y: 0.55 * np.clip(1.0 - y / 0.9, 0, 1), TEAL, 0.10); body = smooth([(0.62, 0.62), (0.70, 1.02), (1.2, 1.12), (2.6, 1.02), (3.7, 1.14), (4.15, 1.30), (4.42, 1.12), (4.30, 0.60), (3.8, 0.42), (2.4, 0.46), (1.0, 0.40)], 10)
    for x, c in ((0.98, "#7a2be0"), (1.34, VIOLET), (3.62, "#7a2be0"), (4.02, VIOLET)):
        b.limb([(x, 0.62), (x + 0.02, 0.30), (x + 0.12, 0.10)], [0.24, 0.17, 0.17], c, 0.05)
    b.limb([(0.70, 0.90), (0.34, 1.14), (0.24, 1.46)], [0.16, 0.11, 0.06], VIOLET, 0.05); b.fill(body, VIOLET, 0.065, shade=(DUSK, -90, 0.5, 0.075)); r = np.random.default_rng(1)
    for x in (1.75, 2.15, 2.55, 2.95):                                       # the bandage
        b.fill([(x - 0.15, 0.40), (x + 0.12, 0.38), (x + 0.20, 1.10), (x - 0.07, 1.14)], BONE, 0.045)
    b.fill([(1.86, 0.92), (2.05, 1.20), (2.18, 0.96)], BONE, 0.04); b.eye(2.36, 0.76, 0.0001, line=0.0001)
    b.fill(smooth([(4.12, 1.12), (4.16, 1.50), (4.44, 1.62), (4.70, 1.46), (5.18, 1.32), (5.24, 1.12), (4.80, 1.02), (4.42, 0.96)], 8), VIOLET, 0.06); b.disc(5.20, 1.25, 0.085, BLACK, 0); b.fill(smooth([(4.10, 1.46), (4.28, 1.56), (4.42, 1.30), (4.32, 0.86), (4.12, 0.84), (4.04, 1.12)], 8), "#4a2cb0", 0.055); b.eye(4.62, 1.36, 0.105, iris=YELLOW, look=(0.6, 0.3), line=0.03); b.stroke([(4.72, 1.10), (4.96, 1.10), (5.10, 1.16)], 0.035, BLACK, 0.1)
    b.stroke([(4.92, 1.08), (5.10, 0.84)], 0.085, BLACK, 0); b.stroke([(4.93, 1.06), (5.09, 0.86)], 0.045, WHITE_, 0); b.disc(5.11, 0.82, 0.055, CORAL, 0.025); b.cap(4.40, 1.50, 0.22, 8)


def moth(b):
    """Upstairs: whoever switches the lamp on gets a visitor."""
    c = 1.35; b.dots(lambda x, y: np.clip(1.15 - np.hypot(x - c, y - 3.6) / 2.2, 0, 1), YELLOW, 0.13); b.disc(c, 3.86, 0.42, YELLOW, 0.07); b.stroke([(c, 4.6), (c, 4.26)], 0.07, BLACK, 0); [b.stroke(oval(c + s * 0.15, 3.88, 0.09, None, 0, 10, 200, 340), 0.045, BLACK, 0) for s in (-1, 1)]; b.stroke(oval(c, 3.72, 0.09, None, 0, 10, 200, 340), 0.04, BLACK, 0)
    for s in (-1, 1):
        b.fill(smooth([(c, 1.9), (c + s * 0.44, 1.85), (c + s * 1.02, 1.30), (c + s * 0.86, 0.62), (c + s * 0.40, 0.72), (c, 1.3)], 8), TEAL, 0.075, shade=("#0b6a72", -70, 0.6, 0.09)); b.fill(smooth([(c, 2.1), (c + s * 0.50, 2.92), (c + s * 1.26, 3.12), (c + s * 1.24, 2.10), (c + s * 0.70, 1.62), (c, 1.8)], 8), CORAL, 0.08, shade=("#a01e4a", -60, 0.5, 0.09)); b.eye(c + s * 0.80, 2.46, 0.27, iris=YELLOW, look=(-s * 0.2, 0.5), line=0.05); b.disc(c + s * 0.62, 1.16, 0.15, YELLOW, 0.045); b.stroke(smooth([(c + s * 0.06, 2.58), (c + s * 0.22, 3.02), (c + s * 0.52, 3.22)], 8, False), [0.05, 0.08], BLACK, 0)
    b.fill(oval(c, 1.78, 0.21, 0.86), BONE, 0.07); [b.stroke([(c - 0.18, y), (c + 0.18, y)], 0.045, BLACK, 0.1) for y in (1.2, 1.42, 1.64, 1.86)]; [b.eye(c + s * 0.10, 2.30, 0.095, iris=CORAL, look=(0, 0.6), line=0.03) for s in (-1, 1)]; b.cap(c, 2.52, 0.34)


WHITE_ = "#ffffff"
EXTRA = [("dachshund", (5.4, 1.68, dachshund, MINT), ("murals_low", 1645, 384, 400, 124)), ("moth", (2.7, 4.5, moth, DUSK), ("murals", 1818, 1357, 226, 380)), ("tongue", (2.2, 8.5, tongue, "#8a1238"), ("murals", 1855, 582, 97, 374))]
