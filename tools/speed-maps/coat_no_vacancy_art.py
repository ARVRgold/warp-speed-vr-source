"""coat_no_vacancy_art: the paintings of NO VACANCY's second coat. The hotel is fully booked by bugs: a six-legged rock band checked in and never
left. Printed like cheap wallpaper: flat loud ink (tomato, mustard, turquoise, pink) on cream paper, the color plate slipped beside the black
plate, shade in engraver's lines. Every painting is drawn in meters, as you stand in front of it (coat_ink)."""
import math

import numpy as np

from coat_ink import BLACK, BONE, Ink, jag, oval, smooth, tube  # noqa: F401

TOMATO, MUSTARD, TURQ, PINK, CREAM, NAVY = "#ff4b33", "#ffb81f", "#19b9b0", "#ff6fa8", "#fff0cf", "#22306e"
RUST, OCHRE, SEA, ROSE, LEAF, MOSS = "#a81f1a", "#c9780c", "#0a6f72", "#c22a68", "#8ccf3f", "#3f7d2a"
W1 = "#ffffff"
SHADE = "#93717f"                                                                    # what is printed behind people: the wall's own color, darker


def style(b, slip=0.05):
    b.lines, b.slip, b.paper = True, (slip, -0.8 * slip), CREAM; return b


# ================================================================================================= parts of a guest
def blob(b, pts, color, line=0.07, dark=None, ang=-70, much=0.55, step=0.075):
    q = smooth(pts); b.fill(q, color, line, shade=None if dark is None else (dark, ang, much, step)); return q


def feeler(b, pts, w=0.06, knob=0.09, color=BLACK):
    q = smooth(pts, 10, False); b.stroke(q, [w * 1.3, w], SHADE if color == SHADE else BLACK, 0.2)
    if knob:
        b.disc(q[-1][0], q[-1][1], knob, color, 0.04)


def shoe(b, x, y, d=1, k=0.34, color=TOMATO):
    """A worn canvas shoe. (x, y): the ankle, sole k * 0.9 below."""
    f = lambda q: [(x + d * a * k, y + c * k) for a, c in q]                                                                                          # noqa: E731
    b.fill(smooth(f([(-0.45, 0.1), (-0.5, -0.75), (0.4, -0.75), (1.25, -0.75), (1.3, -0.45), (0.85, -0.2), (0.35, 0.15)]), 6), color, k * 0.16); b.fill(f([(-0.6, -0.95), (1.42, -0.95), (1.42, -0.68), (-0.6, -0.68)]), CREAM, k * 0.14); b.stroke(f([(0.35, -0.05), (0.62, -0.3)]), k * 0.13, CREAM); b.stroke(f([(0.55, 0.05), (0.85, -0.22)]), k * 0.10, CREAM)


def leg(b, pts, w=0.10, color=BLACK, foot=None, k=0.34, d=1):
    if color == BLACK:
        b.stroke(pts, [w * 1.2, w, w * 0.8], BLACK, 0.15)
    else:
        b.limb(pts, [w * 1.3, w, w * 1.1], color, 0.05)
    if foot:
        shoe(b, pts[-1][0], pts[-1][1], d, k, foot)
    for q in pts[1:-1]:
        b.disc(q[0], q[1], w * 0.75, BLACK, 0)


def shades(b, x, y, k, turn=0.0, lens=BLACK):
    """Sunglasses, the only luggage that matters."""
    c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn)); T = lambda q: [(x + (a * c - e * s) * k, y + (a * s + e * c) * k) for a, e in q]        # noqa: E731
    b.stroke(T([(-1.35, 0.25), (1.35, 0.25)]), 0.16 * k)
    for e in (-1, 1):
        b.fill(smooth(T([(e * 0.18, 0.32), (e * 1.18, 0.36), (e * 1.1, -0.35), (e * 0.62, -0.52), (e * 0.22, -0.25)]), 6), lens, 0.12 * k); b.stroke(T([(e * 0.62 - 0.2, 0.14), (e * 0.62 + 0.05, -0.18)]), 0.10 * k, CREAM, 0.1)


def grin(b, x, y, w, h, n=6, color=BLACK, turn=0.0, tooth=CREAM):
    c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn)); T = lambda q: [(x + a * c - e * s, y + a * s + e * c) for a, e in q]                  # noqa: E731
    b.fill(smooth(T([(-w / 2, h * 0.15), (0, -h * 0.15), (w / 2, h * 0.15), (w * 0.3, -h * 0.6), (0, -h * 0.85), (-w * 0.3, -h * 0.6)]), 8), color, 0.04)
    for i in range(n):
        u = (i + 0.5) / n * 2 - 1; q = w / n * 0.42; a = u * w / 2 * 0.88; top = h * (0.15 * u * u - 0.12) - 0.01; b.fill(T([(a - q, top + 0.01), (a + q, top + 0.01), (a + q * 0.8, top - h * 0.26), (a - q * 0.8, top - h * 0.26)]), tooth, 0)


def note(b, x, y, k=0.3, color=BLACK):
    b.disc(x, y, k * 0.36, color, 0, ry=k * 0.26, turn=20); b.stroke([(x + k * 0.3, y), (x + k * 0.36, y + k * 1.25), (x + k * 0.85, y + k * 0.95)], k * 0.15, color, 0.1)


def star(b, x, y, r, color=MUSTARD, n=5, line=0.05, turn=0.0):
    a = np.radians(np.arange(2 * n) * 180.0 / n + 90 + turn); q = np.where(np.arange(2 * n) % 2 == 0, r, r * 0.45); b.fill(np.stack([x + q * np.cos(a), y + q * np.sin(a)], 1), color, line)


def ground(b, y=0.24, color=BLACK):
    """The black skirting of the room runs on under the picture."""
    x = np.linspace(-0.1, b.w + 0.1, max(6, int(b.w * 6))); g = np.random.default_rng(int(b.w * 100)); b.fill(np.concatenate([[(-0.1, -0.1)], np.stack([x, y + g.uniform(-0.02, 0.02, len(x))], 1), [(b.w + 0.1, -0.1)]]), color, 0)


def stripes(b, color, w=0.625, share=0.5):
    for i in range(int(b.w / w) + 1):
        b.fill([(i * w, -0.1), (i * w + w * share, -0.1), (i * w + w * share, b.h + 0.1), (i * w, b.h + 0.1)], color, 0)


def guitar(b, x, y, k, turn, color=TOMATO, flying=True):
    """(x, y): the bridge; the neck points along turn."""
    c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn)); T = lambda q: [(x + (a * c - e * s) * k, y + (a * s + e * c) * k) for a, e in q]        # noqa: E731
    b.fill(T([(0.5, -0.11), (2.75, -0.08), (2.75, 0.08), (0.5, 0.11)]), CREAM, 0.05)
    for i in range(6):
        b.stroke(T([(0.85 + i * 0.32, -0.1), (0.85 + i * 0.32, 0.1)]), 0.035)
    b.fill(T([(2.7, -0.1), (3.2, -0.3), (3.35, 0.05), (3.1, 0.3), (2.7, 0.12)]), color, 0.05)
    b.fill(T([(0.75, 0.0), (0.35, 0.35), (-0.95, 1.05), (-0.45, 0.0), (-0.95, -1.05), (0.35, -0.35)] if flying else smooth([(0.7, 0.1), (0.55, 0.55), (0.1, 0.4), (-0.5, 0.65), (-0.95, 0.0), (-0.5, -0.65), (0.1, -0.4), (0.55, -0.5)], 6)), color, 0.08, shade=(RUST, -80, 0.5, 0.07))
    b.fill(T([(-0.12, -0.2), (0.05, -0.2), (0.05, 0.2), (-0.12, 0.2)]), BLACK, 0)
    for e in (-0.05, 0.0, 0.05):
        b.stroke(T([(-0.1, e), (2.9, e)]), 0.014, BLACK, 0)


def roach(b, x, y, k, color=RUST, head=MUSTARD, turn=0.0, back=False):
    """A cockroach seen from above, k meters long, head along turn."""
    c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn)); T = lambda q: [(x + (a * c - e * s) * k, y + (a * s + e * c) * k) for a, e in q]        # noqa: E731
    for e in (-1, 1):
        for u, v, w in ((0.22, 0.42, 0.34), (0.02, 0.50, -0.06), (-0.16, 0.46, -0.46)):
            b.stroke(T([(u, e * 0.14), (u + 0.06, e * 0.33), (u + w * 0.4, e * v), (u + w * 0.8, e * (v + 0.04))]), 0.045 * k, BLACK, 0.1)
        b.stroke(smooth(T([(0.42, e * 0.05), (0.62, e * 0.22), (0.85, e * 0.18), (0.98, e * 0.36)]), 8, False), 0.022 * k, BLACK, 0.1)
    b.fill(smooth(T([(0.32, 0.0), (0.24, 0.20), (-0.1, 0.235), (-0.42, 0.13), (-0.5, 0.0), (-0.42, -0.13), (-0.1, -0.235), (0.24, -0.20)])), color, 0.035 * k, shade=(BLACK, -90, 0.4, 0.05 * k + 0.02))
    b.fill(smooth(T([(0.45, 0.0), (0.38, 0.18), (0.2, 0.2), (0.16, 0.0), (0.2, -0.2), (0.38, -0.18)])), head, 0.035 * k); b.stroke(T([(0.16, 0.0), (-0.48, 0.0)]), 0.025 * k)
    for e in (-1, 1):
        b.disc(*T([(0.33, e * 0.08)])[0], 0.035 * k, BLACK, 0); b.stroke(T([(0.1, e * 0.12), (-0.3, e * 0.10)]), 0.016 * k)


# ================================================================================================= the basement club
def band(b):
    """The whole band on one wall: singer, guitar, bass and a six-armed drummer."""
    style(b, 0.06); stripes(b, "#ff7a5c", 1.25); b.disc(4.9, 2.6, 2.35, MUSTARD, 0); b.rays(4.9, 2.6, 22, 2.45, 6.5, CREAM, 2, 0.32); ground(b, 0.42)
    # drummer: a fat flea behind the kit
    blob(b, [(4.0, 1.4), (3.75, 2.6), (4.2, 3.5), (5.0, 3.75), (5.8, 3.5), (6.2, 2.6), (6.0, 1.4)], PINK, 0.08, ROSE)
    for y in (1.9, 2.35):
        b.stroke(smooth([(3.95, y), (5.0, y - 0.2), (6.05, y)], 8, False), 0.05)
    for e in (-1, 1):
        for i, (p, q) in enumerate((((0.9, 2.7), (2.0, 3.2)), ((1.0, 2.3), (1.95, 2.4)), ((0.9, 3.0), (1.55, 4.0)))):
            leg(b, [(5 + e * 0.8, 2.5 + 0.12 * i), (5 + e * (p[0] + 0.55), p[1] - 0.25 + 0.2 * i), (5 + e * q[0], q[1])], 0.09); b.stroke([(5 + e * (q[0] - 0.15), q[1] - 0.12), (5 + e * (q[0] + 0.45), q[1] + 0.22)], 0.06, BLACK, 0)
        b.eye(5 + e * 0.38, 3.05, 0.30, TURQ, (e * 0.3, -0.2), 0.32, lidc=PINK); feeler(b, [(5 + e * 0.3, 3.6), (5 + e * 0.5, 4.05), (5 + e * 0.95, 4.3)], 0.05, 0.08, MUSTARD)
    grin(b, 5.0, 2.62, 0.75, 0.42, 5)
    b.disc(5.0, 1.12, 0.86, CREAM, 0.10); b.disc(5.0, 1.12, 0.66, TOMATO, 0.05); roach(b, 5.0, 1.12, 0.95, BLACK, CREAM, 90)
    for e in (-1, 1):
        b.fill([(5 + e * 1.15, 1.35), (5 + e * 2.0, 1.45), (5 + e * 1.95, 0.75), (5 + e * 1.2, 0.7)], TURQ, 0.07); b.stroke([(5 + e * 2.3, 0.3), (5 + e * 2.45, 2.45)], 0.045); b.disc(5 + e * 2.45, 2.5, 0.62, MUSTARD, 0.05, ry=0.13, turn=-e * 12)
    # left: the mantis with the flying guitar
    b.limb([(1.75, 1.5), (1.55, 2.3), (1.3, 3.05)], [0.62, 0.42, 0.24], LEAF, 0.07, shade=(MOSS, -30, 0.6, 0.06))
    for p, d in (([(1.7, 1.5), (0.8, 1.35), (0.65, 0.62)], -1), ([(1.8, 1.5), (2.35, 1.2), (2.25, 0.62)], 1)):
        leg(b, p, 0.13, LEAF, TOMATO, 0.32, d)
    b.fill([(0.55, 3.55), (1.95, 3.55), (1.25, 2.75)], LEAF, 0.07, shade=(MOSS, -90, 0.5, 0.06)); shades(b, 1.25, 3.38, 0.36); b.stroke([(1.1, 2.98), (1.4, 2.98)], 0.05)
    for e in (-1, 1):
        feeler(b, [(1.25 + e * 0.2, 3.55), (1.25 + e * 0.4, 4.1), (1.25 + e * 0.75, 4.35)], 0.05, 0)
    guitar(b, 1.55, 1.85, 0.62, 152, TOMATO); leg(b, [(1.6, 2.5), (2.35, 2.45), (1.75, 1.85)], 0.12, LEAF); leg(b, [(1.4, 2.6), (0.6, 2.9), (0.35, 2.45)], 0.12, LEAF)
    # right: the singer, a roach with a quiff
    blob(b, [(7.9, 1.2), (7.75, 2.2), (8.1, 2.9), (8.6, 2.9), (8.95, 2.2), (8.8, 1.2)], RUST, 0.08, BLACK); b.fill(smooth([(8.05, 1.25), (8.1, 2.5), (8.35, 2.7), (8.6, 2.5), (8.65, 1.25)], 6), OCHRE, 0.04)
    for y in (1.55, 1.9, 2.25):
        b.stroke([(8.08, y), (8.35, y - 0.06), (8.64, y)], 0.04)
    blob(b, [(7.85, 3.0), (7.9, 3.6), (8.35, 3.85), (8.85, 3.6), (8.85, 3.0), (8.35, 2.75)], OCHRE, 0.07); b.fill(smooth([(7.75, 3.45), (7.4, 3.95), (7.9, 4.25), (8.6, 4.3), (9.05, 3.85), (8.8, 3.5), (8.3, 3.72)], 6), BLACK, 0)
    shades(b, 8.25, 3.3, 0.30); b.disc(8.05, 2.98, 0.17, BLACK, 0.03, ry=0.13); b.disc(8.05, 2.93, 0.09, PINK, 0)
    for p, d in (([(8.1, 1.25), (7.85, 0.95), (7.9, 0.62)], -1), ([(8.6, 1.25), (8.95, 0.95), (8.85, 0.62)], 1)):
        leg(b, p, 0.13, BLACK, MUSTARD, 0.32, d)
    b.stroke([(7.3, 0.35), (7.62, 2.85)], 0.055); b.disc(7.66, 2.95, 0.13, BLACK, 0); leg(b, [(7.9, 2.4), (7.35, 2.2), (7.55, 2.55)], 0.08); leg(b, [(8.8, 2.4), (9.35, 2.8), (9.1, 3.75)], 0.08); leg(b, [(8.8, 1.9), (9.3, 1.7), (9.05, 1.3)], 0.08)
    for x, y in ((3.05, 3.85), (6.95, 4.0), (0.45, 1.2), (9.2, 4.2)):
        note(b, x, y, 0.32)


def mosquito(b):
    """At the bar: a long nose finds a long straw."""
    style(b); b.disc(2.1, 2.6, 1.75, TOMATO, 0); ground(b)
    for e, col in ((-1, CREAM), (1, W1)):
        b.fill(smooth([(1.35, 2.75), (0.9 + e * 0.35, 3.7), (1.0 + e * 0.6, 4.3), (1.6 + e * 0.35, 4.1), (1.6, 2.95)]), col, 0.06, shade=(TURQ, 90, 0.7, 0.07))
    b.limb([(1.5, 2.7), (1.0, 1.9), (0.75, 1.05)], [0.55, 0.62, 0.22], TURQ, 0.07, shade=(SEA, -140, 0.5, 0.07))
    for i, y in enumerate((1.45, 1.8, 2.15)):
        b.stroke([(0.62 + i * 0.13, y + 0.1), (1.2 + i * 0.16, y - 0.12)], 0.09)
    for p in ([(1.35, 2.35), (0.45, 2.9), (0.25, 1.3), (0.15, 0.3)], [(1.45, 2.3), (1.9, 1.7), (1.55, 1.0), (1.7, 0.3)], [(1.6, 2.5), (2.35, 2.05), (2.75, 1.65)], [(1.6, 2.7), (2.4, 2.45), (2.95, 1.95)]):
        b.stroke(p, [0.09, 0.07, 0.05], BLACK, 0.1)
    b.disc(1.95, 3.15, 0.46, TURQ, 0.07); b.eye(2.12, 3.28, 0.30, TOMATO, (0.4, -0.5), 0.35, lidc=TURQ); feeler(b, [(1.8, 3.55), (1.75, 3.95), (2.05, 4.2)], 0.05, 0.06)
    b.stroke([(2.3, 3.0), (3.05, 2.45), (3.15, 1.45)], [0.10, 0.07, 0.05], BLACK, 0.05)
    b.fill([(2.55, 2.0), (3.75, 2.0), (3.5, 0.6), (2.8, 0.6)], CREAM, 0.07); b.fill([(2.62, 1.6), (3.68, 1.6), (3.48, 0.7), (2.82, 0.7)], TOMATO, 0.04, shade=(RUST, -90, 0.6, 0.06)); b.disc(3.62, 2.08, 0.20, MUSTARD, 0.05); b.stroke([(3.62, 1.9), (3.62, 2.26)], 0.03); b.fill([(2.4, 0.6), (3.9, 0.6), (3.9, 0.48), (2.4, 0.48)], BLACK, 0)
    for x, y in ((3.55, 3.0), (3.8, 3.35), (3.5, 3.65)):
        b.disc(x, y, 0.10, CREAM, 0.04)


def fly(b):
    """The worst toilet: its king has read the same roll for a year."""
    style(b, 0.06); b.rays(2.6, 2.7, 18, 0.5, 5.5, "#d6f07a", 4, 0.5); ground(b)
    for e in (-1, 1):
        b.fill(smooth([(2.6 + e * 0.5, 2.5), (2.6 + e * 1.5, 3.4), (2.6 + e * 2.4, 3.2), (2.6 + e * 2.3, 2.3), (2.6 + e * 1.2, 1.7)]), CREAM, 0.06, shade=(LEAF, -90 + e * 40, 0.6, 0.08)); b.stroke(smooth([(2.6 + e * 0.6, 2.4), (2.6 + e * 1.4, 2.75), (2.6 + e * 2.1, 2.8)], 8, False), 0.04)
    blob(b, [(1.75, 1.0), (1.6, 1.9), (2.0, 2.6), (3.2, 2.6), (3.6, 1.9), (3.45, 1.0), (2.6, 0.65)], NAVY, 0.08, BLACK); b.fill(smooth([(1.5, 0.95), (3.7, 0.95), (3.5, 0.3), (1.7, 0.3)], 5), CREAM, 0.08, shade=(TURQ, -90, 0.5, 0.07)); b.disc(2.6, 0.97, 1.12, CREAM, 0.07, ry=0.17)
    for e in (-1, 1):
        b.disc(2.6 + e * 0.62, 3.1, 0.66, TOMATO, 0.09, ry=0.74, turn=e * -14)
        for i in range(-3, 4):
            for j in range(-3, 4):
                u, v = i * 0.19 + (j % 2) * 0.095, j * 0.18
                if (u / 0.56) ** 2 + (v / 0.63) ** 2 < 0.95:
                    b.disc(2.6 + e * 0.62 + u, 3.1 + v, 0.055, RUST, 0)
        b.disc(2.6 + e * 0.8, 3.4, 0.12, W1, 0); feeler(b, [(2.6 + e * 0.15, 3.6), (2.6 + e * 0.3, 4.0), (2.6 + e * 0.75, 4.15)], 0.05, 0.05)
        leg(b, [(2.6 + e * 0.9, 1.4), (2.6 + e * 1.5, 1.35), (2.6 + e * 1.55, 0.55)], 0.10, BLACK, MUSTARD, 0.28, e); leg(b, [(2.6 + e * 0.85, 2.2), (2.6 + e * 1.35, 1.75), (2.6 + e * 0.62, 1.55)], 0.09)
    b.stroke([(2.6, 2.65), (2.6, 2.4)], 0.2); b.disc(2.6, 2.36, 0.17, PINK, 0.04, ry=0.10); b.fill([(2.0, 1.95), (3.2, 1.95), (3.25, 1.25), (2.9, 1.05), (2.6, 1.2), (2.2, 1.0), (1.95, 1.2)], CREAM, 0.05)
    for y in (1.72, 1.55, 1.38):
        b.stroke([(2.15, y), (3.05, y + 0.02)], 0.035, TURQ)
    b.fill([(2.1, 3.85), (2.05, 4.3), (2.35, 4.08), (2.6, 4.42), (2.85, 4.08), (3.15, 4.3), (3.1, 3.85)], MUSTARD, 0.06)


def drummer(b):
    """The ceiling over the stage: the crowd sees him from below."""
    style(b, 0.07); b.disc(3.5, 3.5, 3.3, TOMATO, 0); b.rays(3.5, 3.5, 20, 0.6, 5.4, MUSTARD, 1, 0.5); b.disc(3.5, 3.5, 2.05, CREAM, 0.10)
    for i in range(6):
        a = math.radians(30 + 60 * i); u, v = math.cos(a), math.sin(a); p = math.radians(30 + 60 * i + 22); leg(b, [(3.5 + 1.0 * u, 3.5 + 1.0 * v), (3.5 + 2.0 * math.cos(p), 3.5 + 2.0 * math.sin(p)), (3.5 + 2.75 * u, 3.5 + 2.75 * v)], 0.16); b.stroke([(3.5 + 2.6 * math.cos(a - 0.10), 3.5 + 2.6 * math.sin(a - 0.10)), (3.5 + 3.35 * math.cos(a + 0.16), 3.5 + 3.35 * math.sin(a + 0.16))], [0.10, 0.12], BLACK, 0)
    blob(b, [(3.5, 5.0), (2.3, 4.5), (2.0, 3.3), (2.6, 2.2), (3.5, 1.95), (4.4, 2.2), (5.0, 3.3), (4.7, 4.5)], TURQ, 0.10, SEA)
    for e in (-1, 1):
        b.eye(3.5 + e * 0.62, 3.85, 0.50, MUSTARD, (0, -0.3), 0.25, lidc=TURQ); feeler(b, [(3.5 + e * 0.3, 4.75), (3.5 + e * 0.6, 5.3), (3.5 + e * 1.3, 5.35)], 0.07, 0.12, PINK)
    grin(b, 3.5, 2.95, 1.7, 0.85, 8)


def ladybug(b):
    """The cellar: she only came to check the pressure."""
    style(b, 0.06); b.disc(2.5, 2.3, 2.0, CREAM, 0); ground(b); b.fill(np.concatenate([oval(2.5, 1.55, 1.75, 2.1, 0, 30, 0, 180), [(0.75, 1.0), (4.25, 1.0)]]), TOMATO, 0.10, shade=(RUST, -120, 0.5, 0.08)); b.stroke([(2.5, 3.6), (2.5, 1.0)], 0.08)
    for x, y, r in ((1.6, 2.7, 0.30), (3.4, 2.75, 0.28), (1.25, 1.75, 0.24), (3.75, 1.7, 0.26), (2.05, 1.9, 0.2), (3.0, 2.0, 0.2)):
        b.disc(x, y, r, BLACK, 0)
    b.fill([(0.65, 1.0), (4.35, 1.0), (4.0, 0.7), (1.0, 0.7)], BLACK, 0)
    for x, d in ((1.2, -1), (2.0, -1), (3.0, 1), (3.8, 1)):
        leg(b, [(x, 0.8), (x + 0.12 * d, 0.62)], 0.1, BLACK, TURQ, 0.26, d)
    b.disc(2.5, 3.35, 0.95, BLACK, 0, ry=0.78)
    for e in (-1, 1):
        b.disc(2.5 + e * 0.55, 3.75, 0.2, CREAM, 0); b.eye(2.5 + e * 0.34, 3.4, 0.27, TURQ, (0, -0.2), 0.45, lidc=PINK, lash=3); feeler(b, [(2.5 + e * 0.3, 4.0), (2.5 + e * 0.55, 4.3), (2.5 + e * 1.0, 4.25)], 0.055, 0.09, TOMATO)
    b.fill(smooth([(1.75, 3.05), (2.1, 3.22), (2.5, 3.08), (2.9, 3.22), (3.25, 3.05), (3.05, 2.82), (2.5, 2.9), (1.95, 2.82)], 6), W1, 0.05); b.fill([(2.28, 2.3), (4.4 - 1.68, 2.3), (2.72, 2.85), (2.28, 2.85)], CREAM, 0) if False else None
    b.fill([(3.55, 2.35), (4.55, 2.35), (4.45, 1.35), (3.65, 1.35)], MUSTARD, 0.07); b.fill(smooth([(3.45, 2.35), (3.6, 2.7), (3.95, 2.62), (4.25, 2.78), (4.65, 2.5), (4.6, 2.3)], 6), W1, 0.06); b.stroke(smooth([(4.5, 2.15), (4.85, 2.05), (4.8, 1.6), (4.5, 1.6)], 6, False), 0.09); leg(b, [(3.6, 1.5), (3.3, 1.2), (3.65, 1.7)], 0.1)


def firefly(b):
    """Behind the boiler: wings, legs and feelers, so the boiler itself is the bug."""
    style(b, 0.07); b.rays(4.0, 1.7, 26, 1.0, 7.0, "#ffd23f", 3, 0.45); b.disc(4.0, 1.7, 1.95, MUSTARD, 0); ground(b)
    for e in (-1, 1):
        b.fill(smooth([(4 + e * 1.2, 2.3), (4 + e * 2.2, 3.9), (4 + e * 3.4, 4.2), (4 + e * 3.7, 3.2), (4 + e * 2.9, 2.0), (4 + e * 1.6, 1.6)]), TOMATO, 0.09, shade=(RUST, -90, 0.6, 0.09)); b.fill(smooth([(4 + e * 1.4, 1.7), (4 + e * 2.6, 1.9), (4 + e * 3.4, 1.4), (4 + e * 3.0, 0.7), (4 + e * 1.8, 0.8)]), PINK, 0.08, shade=(ROSE, -90, 0.6, 0.08))
        b.stroke(smooth([(4 + e * 1.5, 2.5), (4 + e * 2.6, 3.3), (4 + e * 3.3, 3.7)], 8, False), 0.05); leg(b, [(4 + e * 1.3, 1.0), (4 + e * 1.8, 0.85), (4 + e * 1.75, 0.5)], 0.14, BLACK, TURQ, 0.34, e)


def laundryfly(b):
    """Wash day: the wings hang on the line, the owner waits in his pants."""
    style(b); b.stroke(smooth([(-0.1, 4.0), (2.4, 3.7), (5.0, 4.05)], 12, False), 0.05)
    for x in (0.55, 1.6):
        b.fill(smooth([(x - 0.25, 3.8), (x - 0.42, 2.9), (x, 2.45), (x + 0.42, 2.9), (x + 0.25, 3.78)]), CREAM, 0.06, shade=(TURQ, -90, 0.6, 0.08)); b.stroke([(x, 3.6), (x, 2.75)], 0.035)
        for u in (-0.2, 0.2):
            b.fill([(x + u - 0.05, 3.68), (x + u + 0.05, 3.68), (x + u + 0.05, 3.98), (x + u - 0.05, 3.98)], MUSTARD, 0.03)
    for i, c in enumerate((TOMATO, MUSTARD, PINK)):
        x = 4.0 + i * 0.36; b.fill([(x - 0.12, 3.85), (x + 0.1, 3.88), (x + 0.1, 3.2), (x + 0.26, 3.05), (x + 0.12, 2.88), (x - 0.12, 3.05)], c, 0.045)
    ground(b); c = 2.95; blob(b, [(c - 0.75, 0.95), (c - 0.7, 1.9), (c - 0.35, 2.45), (c + 0.4, 2.45), (c + 0.75, 1.9), (c + 0.75, 0.95)], NAVY, 0.08, BLACK); b.fill([(c - 0.82, 1.3), (c + 0.82, 1.3), (c + 0.86, 0.72), (c + 0.18, 0.72), (c, 0.95), (c - 0.18, 0.72), (c - 0.86, 0.72)], W1, 0.07)
    for u, v in ((-0.5, 1.05), (0.5, 1.1), (-0.05, 1.14), (0.62, 0.85), (-0.62, 0.84)):
        b.disc(c + u, v, 0.07, TOMATO, 0)
    for e in (-1, 1):
        leg(b, [(c + e * 0.5, 0.75), (c + e * 0.55, 0.52)], 0.12, BLACK, PINK, 0.28, e); b.disc(c + e * 0.42, 2.95, 0.42, TOMATO, 0.07, ry=0.50, turn=-e * 12); b.disc(c + e * 0.42, 2.80, 0.42, NAVY, 0, ry=0.36) if False else None; b.disc(c + e * 0.52, 3.12, 0.09, W1, 0); feeler(b, [(c + e * 0.12, 3.3), (c + e * 0.2, 3.55), (c + e * 0.5, 3.6)], 0.045, 0.05)
    b.stroke([(c - 0.75, 3.42), (c - 0.2, 3.22)], 0.09); b.stroke([(c + 0.75, 3.42), (c + 0.2, 3.22)], 0.09); b.stroke(smooth([(c - 0.2, 2.42), (c, 2.52), (c + 0.2, 2.42)], 6, False), 0.05, CREAM)
    leg(b, [(c - 0.65, 2.1), (c - 1.25, 1.75), (c - 0.72, 1.45)], 0.1); leg(b, [(c + 0.65, 2.1), (c + 1.25, 1.75), (c + 0.72, 1.45)], 0.1); leg(b, [(c - 0.68, 1.85), (c - 1.05, 1.35), (c - 0.7, 1.15)], 0.08); leg(b, [(c + 0.68, 1.85), (c + 1.05, 1.35), (c + 0.7, 1.15)], 0.08)


def ants(b):
    """Stage door: the roadies carry forty times their own weight, and the amplifier too."""
    style(b); ground(b, 0.3); b.fill([(0.55, 2.0), (4.35, 2.15), (4.3, 4.15), (0.6, 4.0)], BLACK, 0.08); b.fill([(0.72, 2.15), (4.2, 2.28), (4.15, 3.4), (0.75, 3.3)], TURQ, 0.05, shade=(SEA, -90, 0.6, 0.07)); b.fill([(0.75, 3.45), (4.15, 3.55), (4.14, 4.0), (0.76, 3.9)], CREAM, 0.04)
    for i in range(6):
        b.disc(1.15 + i * 0.52, 3.72, 0.11, TOMATO, 0.04)
    for x in (1.6, 3.3):
        b.disc(x, 2.78, 0.46, BLACK, 0.05); b.disc(x, 2.78, 0.30, SEA, 0.03); b.disc(x, 2.78, 0.12, CREAM, 0)
    for x in (0.95, 2.45, 3.95):
        b.disc(x - 0.42, 0.95, 0.40, TOMATO, 0.06, ry=0.32, shade=(RUST, -90, 0.6, 0.06)); b.disc(x, 1.1, 0.20, TOMATO, 0.05); b.disc(x + 0.36, 1.3, 0.27, TOMATO, 0.06); b.eye(x + 0.42, 1.36, 0.13, MUSTARD, (0.3, 0.5)); b.stroke([(x + 0.4, 1.13), (x + 0.58, 1.16)], 0.045)
        for u, w in ((-0.12, -0.32), (0.02, 0.05), (0.14, 0.42)):
            b.stroke([(x + u, 0.98), (x + (u + w) * 0.75, 0.75), (x + w, 0.3)], 0.06, BLACK, 0.1)
        for u in (-0.06, 0.1):
            b.stroke([(x + u, 1.25), (x + u - 0.12, 1.7), (x + u, 2.06)], 0.07, BLACK, 0.1)
        feeler(b, [(x + 0.45, 1.52), (x + 0.62, 1.75), (x + 0.75, 1.68)], 0.04, 0.045)


def dancefloor(b):
    """The dance floor after four in the morning."""
    style(b, 0.07); c = 3.75; b.disc(c, c, 3.6, TOMATO, 0.09); b.rays(c, c, 24, 0.5, 3.5, MUSTARD, 5, 0.5); b.disc(c, c, 2.35, CREAM, 0.09); roach(b, c, c, 3.0, OCHRE, MUSTARD, 62); b.disc(c - 0.1, c - 0.3, 0.01, BLACK, 0)
    for i in range(10):
        a = i / 10 * 6.283; x, y = c + 2.95 * math.cos(a), c + 2.95 * math.sin(a); star(b, x, y, 0.33, TURQ if i % 2 else PINK, 5, 0.05, i * 20)


# ================================================================================================= the lobby floor
def stag(b):
    """Reception: a stag beetle in a red coat. You did not reserve."""
    style(b, 0.06); b.disc(2.45, 2.9, 1.85, CREAM, 0); b.rays(2.45, 2.9, 20, 1.95, 5.5, "#ffd98a", 6, 0.5); ground(b)
    for e in (-1, 1):                                                        # the antlers
        b.limb([(2.45 + e * 0.25, 3.25), (2.45 + e * 1.15, 3.55), (2.45 + e * 1.3, 4.15), (2.45 + e * 0.7, 4.42)], [0.36, 0.34, 0.26, 0.08], RUST, 0.07); b.fill([(2.45 + e * 1.05, 3.85), (2.45 + e * 0.62, 3.95), (2.45 + e * 1.12, 4.08)], RUST, 0.06)
        feeler(b, [(2.45 + e * 0.75, 3.0), (2.45 + e * 1.35, 2.95), (2.45 + e * 1.75, 3.25)], 0.06, 0.10, BLACK)
    blob(b, [(1.0, 0.3), (0.95, 1.5), (1.35, 2.3), (2.45, 2.55), (3.55, 2.3), (3.95, 1.5), (3.9, 0.3)], TOMATO, 0.09, RUST); b.fill([(2.15, 2.42), (2.75, 2.42), (2.62, 0.2), (2.28, 0.2)], CREAM, 0.05)
    for y in (2.0, 1.55, 1.1, 0.65):
        for e in (-1, 1):
            b.disc(2.45 + e * 0.55, y, 0.10, MUSTARD, 0.04)
    for e in (-1, 1):
        b.stroke([(2.45 + e * 0.2, y) for y in (2.38, 0.2)], 0.05)
        for i in range(4):
            b.stroke([(2.45 + e * (1.22 + 0.07 * i), 2.08 - 0.05 * i), (2.45 + e * (1.3 + 0.10 * i), 1.8 - 0.05 * i)], 0.05, MUSTARD)
    blob(b, [(1.55, 2.75), (1.7, 3.3), (2.45, 3.5), (3.2, 3.3), (3.35, 2.75), (2.45, 2.4)], RUST, 0.08, BLACK, -90, 0.4)
    for e in (-1, 1):
        b.eye(2.45 + e * 0.42, 3.05, 0.26, MUSTARD, (e * 0.1, -0.4), 0.5, lidc=OCHRE)
    b.fill(smooth([(2.45, 2.72), (2.1, 2.86), (1.6, 2.65), (1.4, 2.85), (1.72, 2.5), (2.2, 2.52), (2.45, 2.62), (2.7, 2.52), (3.18, 2.5), (3.5, 2.85), (3.3, 2.65), (2.8, 2.86)], 6), BLACK, 0)
    leg(b, [(3.7, 1.7), (4.35, 1.5), (4.3, 2.3)], 0.13); b.fill(np.concatenate([oval(4.3, 2.45, 0.38, 0.36, 0, 16, 0, 180), [(3.85, 2.4), (4.75, 2.4)]]), MUSTARD, 0.06); b.disc(4.3, 2.88, 0.07, BLACK, 0); leg(b, [(1.2, 1.7), (0.55, 1.5), (0.6, 2.2)], 0.13)
    b.disc(0.62, 2.5, 0.27, MUSTARD, 0.07); b.disc(0.62, 2.5, 0.10, CREAM, 0.03); b.fill([(0.55, 2.25), (0.69, 2.25), (0.69, 1.55), (0.95, 1.55), (0.95, 1.4), (0.55, 1.4)], MUSTARD, 0.05)


def suitcase(b):
    """Luggage: this one packed itself."""
    style(b, 0.06); stripes(b, "#ffcf6a", 0.8); ground(b)
    for i, (x, d) in enumerate(((0.95, -1), (1.8, -1), (3.0, 1), (3.85, 1))):
        leg(b, [(x, 1.15), (x + d * 0.25, 0.85), (x + d * 0.12, 0.55)], 0.14, BLACK, (TOMATO, MUSTARD)[i % 2], 0.32, d)
    b.fill([(0.5, 1.05), (4.3, 1.05), (4.4, 2.3), (0.4, 2.3)], TURQ, 0.09, shade=(SEA, -90, 0.5, 0.08)); b.fill([(0.45, 3.0), (4.1, 3.75), (3.85, 4.35), (0.55, 3.75)], TURQ, 0.09, shade=(SEA, 90, 0.4, 0.08)); b.fill([(0.45, 2.32), (4.38, 2.32), (4.1, 3.7), (0.5, 2.98)], BLACK, 0)
    b.teeth([(0.55, 2.3), (4.35, 2.3)], 9, 0.34, CREAM, 1, 0.03, True, 3); b.teeth([(4.1, 3.72), (0.52, 2.98)], 9, 0.30, CREAM, 1, 0.03, True, 4); b.fill(smooth([(1.6, 2.45), (2.6, 2.85), (3.7, 2.7), (3.9, 1.8), (3.6, 1.35), (3.25, 1.75), (3.1, 2.3), (2.4, 2.4)]), PINK, 0.06, shade=(ROSE, -90, 0.6, 0.07))
    for x, y in ((1.35, 4.05), (2.55, 4.3)):
        b.eye(x, y, 0.33, MUSTARD, (0.3, -0.4), 0.2, lidc=TURQ)
    for x, y, c in ((1.0, 1.6, TOMATO), (2.3, 1.45, MUSTARD), (1.7, 1.95, PINK)):
        b.fill([(x - 0.3, y - 0.18), (x + 0.28, y - 0.12), (x + 0.24, y + 0.2), (x - 0.32, y + 0.14)], c, 0.045)
    star(b, 2.3, 1.48, 0.13, CREAM, 5, 0); b.disc(1.0, 1.6, 0.11, CREAM, 0); b.fill([(0.75, 2.05), (1.15, 2.05), (1.15, 2.45), (0.75, 2.45)], MUSTARD, 0.05)


def hopper(b):
    """The phones: a grasshopper whose knees do not fit into the booth."""
    style(b, 0.06); b.disc(2.6, 2.6, 1.8, CREAM, 0); ground(b); b.limb([(1.2, 1.35), (2.2, 1.65), (3.2, 2.5)], [0.35, 0.75, 0.62], LEAF, 0.08, shade=(MOSS, -90, 0.6, 0.07))
    for i in range(4):
        b.stroke(smooth([(1.45 + i * 0.35, 1.2 + i * 0.17), (1.6 + i * 0.35, 1.55 + i * 0.2), (1.5 + i * 0.33, 1.85 + i * 0.2)], 6, False), 0.045)
    for d, c in ((0.0, LEAF), (0.5, LEAF)):
        b.limb([(2.3 + d, 1.8), (1.2 + d, 3.2), (0.7 + d, 4.25)], [0.30, 0.42, 0.20], c, 0.07, shade=(MOSS, 0, 0.5, 0.07)); b.limb([(0.7 + d, 4.25), (0.55 + d, 2.4), (0.5 + d, 0.62)], [0.20, 0.13, 0.13], c, 0.06); shoe(b, 0.5 + d, 0.6, -1 if d == 0 else 1, 0.32, TOMATO)
    blob(b, [(3.0, 2.6), (3.0, 3.4), (3.5, 3.75), (4.05, 3.5), (4.1, 2.8), (3.6, 2.3)], LEAF, 0.08, MOSS); b.eye(3.55, 3.25, 0.34, TOMATO, (0.3, 0.2), 0.42, lidc=LEAF); b.stroke(smooth([(3.55, 2.62), (3.85, 2.7), (4.05, 2.95)], 6, False), 0.06); feeler(b, [(3.6, 3.7), (3.9, 4.2), (4.6, 4.25)], 0.05, 0.06); feeler(b, [(3.4, 3.7), (3.35, 4.15), (2.8, 4.35)], 0.05, 0.06)
    b.limb([(4.45, 3.65), (4.75, 3.1), (4.35, 2.5)], [0.32, 0.18, 0.32], TOMATO, 0.07); q = np.linspace(0, 1, 90); b.stroke(np.stack([4.4 + 0.12 * np.sin(q * 75) - 0.4 * q, 2.35 - 1.85 * q], 1), 0.05); leg(b, [(3.35, 2.4), (4.2, 1.9), (4.55, 2.85)], 0.11); leg(b, [(3.1, 2.2), (3.6, 1.2), (4.0, 0.3)], 0.11)


def frozenfly(b):
    """The freezer: he only wanted one cold drink."""
    style(b, 0.06); ground(b); b.fill([(0.6, 0.35), (4.3, 0.3), (4.55, 3.75), (0.9, 4.1)], "#a8ecf2", 0.10, shade=(TURQ, -60, 0.5, 0.10)); b.stroke([(0.9, 4.1), (1.35, 3.6), (1.2, 0.75), (0.6, 0.35)], 0.05); b.stroke([(1.35, 3.6), (4.15, 3.3), (4.55, 3.75)], 0.05)
    c = 2.75; blob(b, [(c - 0.6, 1.0), (c - 0.65, 1.8), (c, 2.2), (c + 0.65, 1.8), (c + 0.6, 1.0), (c, 0.75)], NAVY, 0.07, BLACK)
    for e in (-1, 1):
        b.fill(smooth([(c + e * 0.3, 1.9), (c + e * 0.9, 2.55), (c + e * 1.3, 2.2), (c + e * 1.0, 1.5)]), W1, 0.05, shade=(TURQ, -90, 0.6, 0.07)); b.disc(c + e * 0.36, 2.5, 0.40, TOMATO, 0.07, ry=0.46); b.disc(c + e * 0.36, 2.5, 0.15, BLACK, 0); b.stroke([(c + e * 0.5, 1.2), (c + e * 1.0, 1.0), (c + e * 0.95, 0.6)], 0.09); b.stroke([(c + e * 0.55, 1.5), (c + e * 1.05, 1.45), (c + e * 1.2, 1.15)], 0.08); feeler(b, [(c + e * 0.1, 2.9), (c + e * 0.25, 3.15), (c + e * 0.55, 3.1)], 0.045, 0.04)
    b.fill(smooth([(c - 0.65, 2.02), (c, 1.88), (c + 0.65, 2.02), (c + 0.6, 2.24), (c, 2.1), (c - 0.6, 2.24)], 6), TOMATO, 0.05); b.fill([(c + 0.2, 1.98), (c + 0.5, 2.0), (c + 0.55, 1.2), (c + 0.25, 1.2)], TOMATO, 0.05); b.teeth([(c - 0.22, 2.15), (c + 0.22, 2.15)], 5, 0.12, CREAM, 1, 0.02, False)
    for x, y, r in ((0.45, 3.2, 0.2), (4.75, 2.6, 0.22), (0.35, 1.6, 0.16), (4.8, 1.0, 0.16)):
        for i in range(3):
            a = i * math.pi / 3; b.stroke([(x - r * math.cos(a), y - r * math.sin(a)), (x + r * math.cos(a), y + r * math.sin(a))], 0.05)


def cook(b):
    """The kitchen: today's soup had other plans."""
    style(b); ground(b); blob(b, [(1.0, 0.9), (0.85, 2.0), (1.3, 2.75), (1.95, 2.75), (2.35, 2.0), (2.2, 0.9)], OCHRE, 0.08, RUST); b.fill([(1.15, 2.2), (2.05, 2.2), (2.2, 0.85), (1.0, 0.85)], W1, 0.06); blob(b, [(1.0, 2.75), (1.05, 3.25), (1.6, 3.45), (2.15, 3.25), (2.2, 2.75), (1.6, 2.5)], OCHRE, 0.07)
    b.fill(smooth([(1.05, 3.25), (0.75, 3.9), (1.2, 4.3), (1.7, 4.2), (2.2, 4.35), (2.5, 3.9), (2.15, 3.25)], 6), W1, 0.07); b.fill([(1.05, 3.2), (2.15, 3.2), (2.15, 3.45), (1.05, 3.45)], TOMATO, 0.05)
    for e in (-1, 1):
        b.eye(1.6 + e * 0.27, 2.98, 0.19, TURQ, (0.5, -0.4)); leg(b, [(1.6 + e * 0.35, 0.9), (1.6 + e * 0.4, 0.58)], 0.12, BLACK, TOMATO, 0.28, e)
    b.fill(smooth([(1.25, 2.72), (1.6, 2.82), (1.95, 2.72), (2.1, 2.85), (1.6, 2.6), (1.1, 2.85)], 6), BLACK, 0); b.fill([(2.55, 1.55), (4.15, 1.55), (4.0, 0.45), (2.7, 0.45)], NAVY, 0.08); b.disc(3.35, 1.55, 0.80, TOMATO, 0.07, ry=0.17)
    b.fill(smooth([(3.05, 1.6), (3.0, 2.2), (3.25, 2.5), (3.75, 2.45), (3.8, 2.2), (3.4, 2.1), (3.4, 1.6)], 6), PINK, 0.06); b.stroke([(3.05, 2.05), (3.3, 2.0)], 0.04); leg(b, [(2.15, 2.1), (2.6, 2.6), (2.85, 2.2)], 0.09); b.stroke([(2.95, 2.75), (2.8, 1.5)], 0.08); leg(b, [(2.2, 1.7), (2.5, 1.8), (2.65, 1.35)], 0.08); leg(b, [(1.05, 2.0), (0.5, 1.6), (0.45, 2.3)], 0.09); b.fill([(0.3, 2.3), (0.62, 2.3), (0.72, 3.2), (0.25, 3.2)], CREAM, 0.05)
    for x in (2.9, 3.4, 3.85):
        b.stroke(smooth([(x, 2.75), (x + 0.12, 3.05), (x - 0.08, 3.35), (x + 0.08, 3.7)], 8, False), 0.07, W1)


def foodfight(b):
    """Breakfast: a dung beetle finds the meatball of his life."""
    style(b, 0.06); b.rays(5.6, 2.4, 22, 1.5, 9.0, "#ffd27a", 8, 0.5); ground(b, 0.3); b.disc(5.75, 2.35, 2.05, "#b5512a", 0.10, shade=(RUST, -120, 0.7, 0.11)); g = np.random.default_rng(4)
    for i in range(16):
        a, r = g.uniform(0, 6.28), g.uniform(0.3, 1.6); b.disc(5.75 + r * math.cos(a), 2.35 + r * math.sin(a), g.uniform(0.07, 0.17), (LEAF, MUSTARD, RUST)[i % 3], 0.03)
    for x, y, t in ((5.0, 3.6, 30), (6.8, 1.6, -50), (4.7, 1.5, 80)):
        c, s = math.cos(math.radians(t)), math.sin(math.radians(t)); b.stroke([(x - 0.4 * c, y - 0.4 * s), (x + 0.4 * c, y + 0.4 * s)], 0.07, CREAM); [b.stroke([(x + 0.4 * c, y + 0.4 * s), (x + 0.75 * c - q * s, y + 0.75 * s + q * c)], 0.05, CREAM) for q in (-0.12, 0, 0.12)]
    blob(b, [(1.1, 1.0), (0.85, 1.9), (1.5, 2.7), (2.5, 2.7), (3.1, 1.9), (2.8, 1.0)], NAVY, 0.09, BLACK); b.stroke(smooth([(1.2, 1.5), (2.0, 1.9), (2.6, 2.65)], 8, False), 0.06, TURQ); blob(b, [(2.55, 2.1), (2.65, 2.9), (3.2, 3.1), (3.7, 2.7), (3.55, 2.1), (3.0, 1.85)], NAVY, 0.08)
    b.fill([(3.35, 2.95), (4.0, 3.25), (3.75, 2.65)], NAVY, 0.06); b.eye(3.1, 2.62, 0.25, MUSTARD, (0.5, 0.2), 0.3, lidc=TURQ); grin(b, 3.3, 2.25, 0.5, 0.28, 4, turn=20); feeler(b, [(2.9, 3.05), (2.8, 3.5), (3.2, 3.75)], 0.05, 0.10, TOMATO)
    for p, d in (([(1.5, 1.1), (1.1, 0.8), (0.9, 0.62)], -1), ([(2.4, 1.1), (2.6, 0.85), (2.4, 0.62)], 1)):
        leg(b, p, 0.13, BLACK, PINK, 0.32, d)
    leg(b, [(2.9, 1.7), (3.4, 1.4), (3.95, 1.6)], 0.12); leg(b, [(3.0, 2.2), (3.45, 1.95), (3.85, 2.2)], 0.12); leg(b, [(1.6, 2.6), (1.4, 3.3), (2.0, 3.7)], 0.1); b.disc(2.15, 3.8, 0.42, W1, 0.06, ry=0.36); b.disc(2.2, 3.82, 0.17, MUSTARD, 0.03)
    for x, y, c in ((0.5, 3.9, TOMATO), (3.9, 4.1, LEAF), (0.35, 2.4, PINK), (7.7, 4.0, TOMATO), (7.75, 0.8, MUSTARD)):
        b.fill(jag(oval(x, y, 0.16), 0.13, 0.16, 3), c, 0.04)


def skater(b):
    """The aquarium bar's ceiling: you are the one under water."""
    style(b, 0.06); c = 3.0
    for r in (2.9, 2.2, 1.5):
        b.stroke(np.concatenate([oval(c, c, r, r * 0.93), oval(c, c, r, r * 0.93)[:1]]), 0.09, "#c8f5ea", 0.4)
    for i in range(6):
        a = math.radians((38, 90, 142, 218, 270, 322)[i]); u, v = math.cos(a), math.sin(a); R = 2.45; b.disc(c + R * u, c + R * v, 0.42, CREAM, 0.06, ry=0.30); b.stroke([(c + 0.3 * u, c + 0.3 * v), (c + 1.4 * math.cos(a + 0.14), c + 1.4 * math.sin(a + 0.14)), (c + R * u, c + R * v)], [0.15, 0.10, 0.08], BLACK, 0.1)
    b.fill(smooth([(c, c + 1.25), (c - 0.33, c + 0.6), (c - 0.36, c - 0.7), (c, c - 1.35), (c + 0.36, c - 0.7), (c + 0.33, c + 0.6)]), TOMATO, 0.08, shade=(RUST, 0, 0.6, 0.07))
    for y in (-0.8, -0.45, -0.1):
        b.stroke([(c - 0.33, c + y), (c + 0.33, c + y)], 0.06)
    for e in (-1, 1):
        b.eye(c + e * 0.27, c + 1.12, 0.24, MUSTARD, (0, 0.2)); feeler(b, [(c + e * 0.12, c + 1.35), (c + e * 0.35, c + 1.75), (c + e * 0.8, c + 1.7)], 0.05, 0.06)


# ================================================================================================= the second floor
def tubbug(b):
    """The tub came down through the ceiling. He was still in it."""
    style(b, 0.06); g = np.random.default_rng(8); ground(b)
    for i in range(16):
        b.disc(g.uniform(0.2, 4.8), g.uniform(2.6, 4.4), g.uniform(0.08, 0.24), CREAM, 0.04)
    blob(b, [(1.6, 1.8), (1.55, 2.9), (2.1, 3.45), (2.9, 3.45), (3.45, 2.9), (3.4, 1.8)], PINK, 0.08, ROSE); b.fill(smooth([(1.6, 3.2), (1.5, 3.8), (2.1, 4.2), (2.9, 4.2), (3.5, 3.8), (3.4, 3.2), (2.5, 3.35)], 6), MUSTARD, 0.07)
    for x, y in ((1.95, 3.75), (2.5, 3.95), (3.05, 3.75)):
        b.disc(x, y, 0.10, TOMATO, 0)
    for e in (-1, 1):
        b.eye(2.5 + e * 0.36, 2.95, 0.27, TURQ, (e * 0.2, 0.1), 0.25, lidc=PINK); b.stroke(smooth([(2.5 + e * 0.5, 4.1), (2.5 + e * 0.8, 4.4), (2.5 + e * 1.1, 4.25)], 6, False), 0.05)
        leg(b, [(2.5 + e * 0.8, 2.6), (2.5 + e * 1.6, 2.9), (2.5 + e * 1.35, 3.6)], 0.11); leg(b, [(2.5 + e * 0.8, 2.2), (2.5 + e * 1.8, 2.35), (2.5 + e * 2.1, 2.9)], 0.11)
    grin(b, 2.5, 2.55, 0.8, 0.4, 6); b.stroke([(1.0, 3.55), (1.35, 4.0)], 0.09, OCHRE); b.fill([(1.25, 3.95), (1.5, 3.8), (1.72, 4.2), (1.45, 4.35)], CREAM, 0.05)
    b.fill(smooth([(0.45, 2.05), (0.7, 0.95), (1.4, 0.62), (3.6, 0.62), (4.3, 0.95), (4.55, 2.05), (2.5, 1.95)], 8), W1, 0.10, shade=(TURQ, -90, 0.55, 0.09)); b.stroke(smooth([(0.3, 2.08), (2.5, 1.96), (4.7, 2.08)], 8, False), 0.20); b.stroke(smooth([(0.35, 2.09), (2.5, 1.97), (4.65, 2.09)], 8, False), 0.08, CREAM)
    for x, d in ((1.1, -1), (3.9, 1)):
        b.fill(smooth([(x - 0.25, 0.75), (x + d * 0.35, 0.55), (x + d * 0.4, 0.26), (x - d * 0.2, 0.26)], 5), MUSTARD, 0.06)
    for x, y, r in ((0.75, 2.25, 0.25), (1.15, 2.35, 0.2), (3.95, 2.35, 0.24), (4.35, 2.2, 0.2)):
        b.disc(x, y, r, W1, 0.05)


def cicada(b):
    """The shower: seventeen years under the ground, and then this voice."""
    style(b, 0.06); b.rays(2.5, 2.7, 24, 1.2, 5.5, "#bdf3e6", 9, 0.5); ground(b)
    for e in (-1, 1):
        b.fill(smooth([(2.5 + e * 0.5, 2.6), (2.5 + e * 1.4, 2.4), (2.5 + e * 2.0, 1.2), (2.5 + e * 1.5, 0.4), (2.5 + e * 0.7, 1.2)]), CREAM, 0.07, shade=(TURQ, -90, 0.6, 0.08)); [b.stroke(smooth([(2.5 + e * 0.6, 2.3 - q * 0.2), (2.5 + e * (1.3 - 0.1 * q), 1.8 - q * 0.3), (2.5 + e * (1.75 - 0.22 * q), 0.95 - 0.1 * q)], 6, False), 0.04) for q in range(3)]
    blob(b, [(1.85, 0.9), (1.75, 2.0), (2.1, 2.7), (2.9, 2.7), (3.25, 2.0), (3.15, 0.9), (2.5, 0.55)], MOSS, 0.08, BLACK)
    for y in (1.1, 1.45, 1.8):
        b.stroke(smooth([(1.85, y + 0.08), (2.5, y - 0.1), (3.15, y + 0.08)], 6, False), 0.07, LEAF)
    blob(b, [(1.6, 2.8), (1.7, 3.5), (2.5, 3.75), (3.3, 3.5), (3.4, 2.8), (2.5, 2.4)], LEAF, 0.09, MOSS)
    for e in (-1, 1):
        b.disc(2.5 + e * 0.92, 3.42, 0.30, TOMATO, 0.07); b.disc(2.5 + e * 0.98, 3.5, 0.10, W1, 0); b.stroke([(2.5 + e * 0.25, 3.55), (2.5 + e * 0.6, 3.68)], 0.08); feeler(b, [(2.5 + e * 0.4, 3.7), (2.5 + e * 0.6, 4.1), (2.5 + e * 0.95, 4.2)], 0.05, 0.05); leg(b, [(2.5 + e * 0.6, 0.9), (2.5 + e * 0.75, 0.55)], 0.11, BLACK, PINK, 0.28, e)
    b.disc(2.5, 2.95, 0.55, BLACK, 0.05, ry=0.42); b.disc(2.5, 2.75, 0.32, PINK, 0, ry=0.18); b.teeth(oval(2.5, 2.95, 0.5, 0.38, 0, 12, 20, 160)[::-1], 5, 0.14, CREAM, -1, 0.02, False)
    leg(b, [(1.85, 2.2), (1.2, 2.5), (1.65, 2.95)], 0.1); b.stroke([(1.45, 2.65), (1.95, 3.15)], 0.13); b.disc(2.0, 3.2, 0.16, CREAM, 0.05); leg(b, [(3.15, 2.2), (4.0, 2.5), (4.2, 3.4)], 0.1)
    for x, y in ((0.55, 3.8), (4.45, 4.0), (0.5, 2.0), (4.5, 1.9)):
        note(b, x, y, 0.36)
    for x in np.linspace(0.3, 4.8, 13):
        b.stroke([(x, 4.5), (x - 0.10, 4.2)], 0.045, TURQ)


def dark(b):
    """The black room: chalk, and something that waits."""
    b.line = 0.05; C = "#f4efe2"; g = np.random.default_rng(2)
    for x, y, r, look in ((3.3, 2.55, 0.95, 0.35), (6.2, 2.7, 1.1, -0.3)):
        for q in (1.0, 0.94):
            b.stroke(np.concatenate([oval(x, y, r * q), oval(x, y, r * q)[:1]]), 0.07, C, 0.7)
        b.disc(x + look * r, y - 0.15, r * 0.42, C, 0); b.disc(x + look * r, y - 0.15, r * 0.26, "#0a0a0c", 0); b.stroke(smooth([(x - r * 1.05, y + r * 0.45), (x, y + r * 0.78), (x + r * 1.05, y + r * 0.4)], 8, False), 0.12, C, 0.6)
    b.stroke(smooth([(3.6, 3.55), (3.2, 4.1), (2.0, 4.25), (1.0, 3.7)], 10, False), 0.07, C, 0.6); b.stroke(smooth([(5.9, 3.8), (6.4, 4.3), (7.8, 4.3), (8.8, 3.6)], 10, False), 0.07, C, 0.6); b.disc(1.0, 3.7, 0.13, C, 0); b.disc(8.8, 3.6, 0.13, C, 0)
    b.stroke(smooth([(2.6, 1.0), (3.8, 0.75), (5.0, 0.95), (6.2, 0.7), (7.2, 1.05)], 10, False), 0.08, C, 0.6); b.teeth([(2.8, 0.98), (3.8, 0.77), (5.0, 0.95), (6.2, 0.72), (7.0, 1.0)], 12, 0.36, C, 1, 0, True, 4); b.teeth([(7.0, 0.95), (6.2, 0.67), (5.0, 0.9), (3.8, 0.72), (2.8, 0.93)], 12, 0.26, C, 1, 0, True, 5)
    for x, s in ((0.7, 1), (9.3, -1)):
        for i in range(3):
            b.stroke(smooth([(x + s * 1.5, 1.6 + 0.35 * i), (x + s * 0.5, 2.2 + 0.4 * i), (x - s * 0.1, 0.9 + 0.35 * i), (x - s * 0.4, 0.4 + 0.3 * i)], 8, False), 0.06, C, 0.6)
    for _ in range(26):
        x, y = g.uniform(0.2, 9.8), g.uniform(0.3, 4.4); b.disc(x, y, g.uniform(0.015, 0.035), C, 0)


def hanger(b):
    """The upside-down room is not upside down for everybody."""
    style(b, 0.06); b.spin = True; b.disc(2.5, 2.2, 1.7, CREAM, 0); ground(b); blob(b, [(1.6, 0.9), (1.5, 1.8), (1.9, 2.5), (3.1, 2.5), (3.5, 1.8), (3.4, 0.9)], TURQ, 0.09, SEA); b.fill([(2.25, 2.4), (2.75, 2.4), (2.62, 1.2), (2.5, 1.02), (2.38, 1.2)], TOMATO, 0.06); blob(b, [(1.55, 2.6), (1.65, 3.4), (2.5, 3.75), (3.35, 3.4), (3.45, 2.6), (2.5, 2.25)], TURQ, 0.09)
    for e in (-1, 1):
        b.eye(2.5 + e * 0.42, 3.05, 0.33, MUSTARD, (e * -0.2, 0.1), 0.35, lidc=PINK); feeler(b, [(2.5 + e * 0.35, 3.65), (2.5 + e * 0.6, 4.05), (2.5 + e * 1.2, 4.15)], 0.06, 0.10, TOMATO); leg(b, [(2.5 + e * 0.6, 1.0), (2.5 + e * 0.8, 0.6)], 0.13, BLACK, TOMATO, 0.36, e); leg(b, [(2.5 + e * 0.9, 2.1), (2.5 + e * 1.7, 1.8), (2.5 + e * 1.75, 2.7)], 0.12); leg(b, [(2.5 + e * 0.95, 1.6), (2.5 + e * 1.6, 1.3), (2.5 + e * 1.95, 1.75)], 0.12)
    grin(b, 2.5, 2.6, 0.8, 0.36, 6); b.fill([(4.0, 2.75), (4.55, 2.75), (4.5, 3.3), (4.05, 3.3)], CREAM, 0.06); b.stroke(smooth([(4.52, 3.15), (4.8, 3.1), (4.75, 2.9), (4.52, 2.9)], 6, False), 0.06)


def bedbug(b):
    """The mattress fort: the only guests who pay for the beds."""
    style(b, 0.06); b.disc(3.2, 2.9, 1.5, CREAM, 0); g = np.random.default_rng(5); blob(b, [(2.0, 2.3), (1.95, 3.2), (2.5, 3.9), (3.6, 4.0), (4.35, 3.4), (4.4, 2.5), (3.6, 1.9), (2.6, 1.85)], RUST, 0.09, BLACK, -80, 0.4)
    for i in range(4):
        x = 2.35 + 0.48 * i; b.stroke(smooth([(x, 2.0 + 0.05 * i), (x + 0.18, 2.9), (x + 0.05, 3.75 + 0.06 * i)], 8, False), 0.13, CREAM)
    b.disc(4.4, 3.45, 0.52, RUST, 0.08); b.eye(4.5, 3.6, 0.23, MUSTARD, (0.2, 0.2)); b.eye(4.12, 3.72, 0.19, MUSTARD, (0.2, 0.2)); grin(b, 4.55, 3.25, 0.55, 0.32, 4, turn=12); b.fill([(4.0, 3.9), (4.75, 3.95), (5.35, 4.4), (4.35, 4.45)], TURQ, 0.06); b.disc(5.4, 4.32, 0.13, CREAM, 0.05)
    for p, d in (([(2.4, 2.1), (1.7, 1.7), (1.3, 2.0)], -1), ([(3.0, 1.9), (2.7, 1.3), (2.2, 1.35)], -1), ([(3.7, 1.95), (4.1, 1.45), (4.6, 1.6)], 1)):
        leg(b, p, 0.12, BLACK, PINK, 0.30, d)
    leg(b, [(4.3, 2.8), (5.1, 2.7), (5.3, 3.3)], 0.12); leg(b, [(2.2, 3.4), (1.5, 3.6), (1.2, 3.2)], 0.12); b.fill(smooth([(5.0, 3.2), (5.0, 3.75), (5.6, 3.85), (6.0, 3.65), (6.0, 3.2), (5.5, 3.1)], 5), W1, 0.06, shade=(PINK, -90, 0.5, 0.07))
    for _ in range(22):
        x, y = g.uniform(0.2, 6.2), g.uniform(1.2, 4.4)
        if not (1.8 < x < 5.0 and 1.7 < y < 4.1):
            a = g.uniform(0, 3.1); b.fill(smooth([(x - 0.16 * math.cos(a), y - 0.16 * math.sin(a)), (x + 0.05 * math.sin(a), y - 0.05 * math.cos(a)), (x + 0.16 * math.cos(a), y + 0.16 * math.sin(a)), (x - 0.05 * math.sin(a), y + 0.05 * math.cos(a))], 5), W1, 0.03)
    b.fill(smooth([(0.2, 0.2), (0.1, 0.95), (3.2, 0.72), (6.3, 0.95), (6.2, 0.2)], 6), PINK, 0.08, shade=(ROSE, -90, 0.6, 0.08)); [b.disc(x, 0.6, 0.06, BLACK, 0) for x in (1.0, 2.1, 3.2, 4.3, 5.4)]; ground(b, 0.16)


def campfire(b):
    """The campsite: the one about the slipper."""
    style(b, 0.05); b.dots(lambda x, y: 0.10 + 0.85 * np.clip(np.hypot(x - 3, y - 1.2) / 4.2 - 0.28, 0, 1), BLACK, 0.09); ground(b, 0.3)
    for x, y, r in ((0.7, 3.9, 0.14), (2.3, 4.15, 0.10), (3.9, 3.95, 0.13), (5.4, 4.1, 0.12), (4.7, 3.4, 0.08)):
        star(b, x, y, r, CREAM, 4, 0)
    for x, d, c in ((1.3, 1, TURQ), (4.75, -1, PINK)):
        b.disc(x - d * 0.35, 1.0, 0.72, MUSTARD, 0.08, ry=0.62); b.disc(x - d * 0.35, 1.0, 0.42, "#fff27a", 0, ry=0.36); blob(b, [(x - 0.5, 1.2), (x - 0.5, 2.2), (x, 2.6), (x + 0.5, 2.2), (x + 0.5, 1.2), (x, 0.9)], c, 0.08, SEA if c == TURQ else ROSE); b.disc(x + d * 0.08, 2.85, 0.52, c, 0.08)
        for e in (-0.22, 0.22):
            b.eye(x + d * 0.14 + e, 2.98, 0.20, MUSTARD, (d * 0.4, -0.3), 0.0)
        b.disc(x + d * 0.15, 2.6, 0.13, BLACK, 0); feeler(b, [(x - 0.1, 3.3), (x - 0.3, 3.65), (x - 0.7, 3.7)], 0.05, 0.07, MUSTARD); feeler(b, [(x + 0.15, 3.32), (x + 0.2, 3.75), (x + 0.55, 3.85)], 0.05, 0.07, MUSTARD); leg(b, [(x + d * 0.3, 1.1), (x + d * 0.8, 1.0), (x + d * 0.75, 0.58)], 0.11, BLACK, TOMATO, 0.28, d); leg(b, [(x + d * 0.4, 1.9), (x + d * 0.8, 1.55), (x + d * 1.1, 1.95)], 0.1)
    b.stroke([(2.35, 1.95), (3.0, 2.15)], 0.045); b.fill([(2.88, 2.05), (3.15, 2.1), (3.12, 2.32), (2.85, 2.28)], W1, 0.04)
    for k, c in ((1.0, TOMATO), (0.68, MUSTARD), (0.4, CREAM)):
        b.fill(smooth([(3 - 0.72 * k, 0.4), (3 - 0.6 * k, 0.4 + 0.75 * k), (3 - 0.22 * k, 0.4 + 0.55 * k), (3 - 0.05 * k, 0.4 + 1.6 * k), (3 + 0.3 * k, 0.4 + 0.7 * k), (3 + 0.62 * k, 0.4 + 1.0 * k), (3 + 0.7 * k, 0.4)], 7), c, 0.06 * k + 0.01)
    b.stroke([(2.2, 0.32), (3.8, 0.55)], 0.16); b.stroke([(2.2, 0.55), (3.8, 0.32)], 0.16)


def honeymoon(b):
    """The heart suite: the bride is a mantis. The groom was delicious."""
    style(b, 0.06); b.fill(smooth([(2.4, 0.7), (0.5, 2.4), (0.55, 3.8), (1.5, 4.25), (2.4, 3.5), (3.3, 4.25), (4.25, 3.8), (4.3, 2.4)], 10), TOMATO, 0.10, shade=(RUST, -90, 0.6, 0.10)); ground(b); b.limb([(1.7, 0.9), (1.55, 1.8), (1.75, 2.7)], [0.75, 0.42, 0.26], LEAF, 0.08, shade=(MOSS, -140, 0.5, 0.07)); b.fill([(0.75, 0.2), (2.5, 0.2), (2.0, 1.35), (1.3, 1.35)], W1, 0.07, shade=(PINK, -90, 0.6, 0.08))
    b.fill([(1.0, 3.55), (2.55, 3.45), (1.8, 2.5)], LEAF, 0.08); b.eye(1.2, 3.35, 0.27, PINK, (0.4, -0.3), 0.45, lidc=TURQ, lash=3); b.eye(2.25, 3.28, 0.27, PINK, (0.4, -0.3), 0.45, lidc=TURQ, lash=3); b.fill(smooth([(1.62, 2.82), (1.8, 2.9), (1.98, 2.82), (1.8, 2.7)], 5), TOMATO, 0.04)
    b.fill(smooth([(0.9, 3.55), (1.1, 4.1), (1.8, 4.3), (2.5, 4.05), (2.6, 3.5), (1.8, 3.72)], 6), W1, 0.06); b.fill(smooth([(0.95, 3.6), (0.45, 2.8), (0.5, 1.8), (0.9, 1.7), (0.85, 2.6), (1.15, 3.3)], 6), W1, 0.05); [star(b, x, y, 0.13, TOMATO, 5, 0.03) for x, y in ((1.25, 3.98), (1.8, 4.1), (2.35, 3.95))]
    leg(b, [(1.75, 2.2), (2.45, 1.95), (2.55, 2.6)], 0.14, LEAF); leg(b, [(1.6, 2.1), (2.2, 1.5), (2.75, 1.95)], 0.14, LEAF)
    b.fill([(2.85, 0.9), (3.85, 0.9), (3.95, 1.95), (3.55, 2.2), (3.15, 2.2), (2.75, 1.95)], BLACK, 0.06); b.fill([(3.2, 2.18), (3.5, 2.18), (3.35, 1.4)], W1, 0.04); b.fill([(3.05, 2.12), (3.05, 1.88), (3.35, 2.0), (3.65, 1.88), (3.65, 2.12), (3.35, 2.02)], PINK, 0.04); b.disc(3.35, 2.25, 0.20, LEAF, 0.05, ry=0.09)
    for x in (3.08, 3.62):
        leg(b, [(x, 0.95), (x, 0.55)], 0.12, BLACK, CREAM, 0.26, -1 if x < 3.3 else 1)
    for x, y in ((3.2, 2.62), (3.55, 2.85), (3.3, 3.1)):
        b.disc(x, y, 0.07, CREAM, 0.03)
    leg(b, [(3.9, 1.8), (4.35, 1.5), (4.3, 1.0)], 0.1)


def headbanger(b):
    """The amp room: forty years of the same riff, and all that hair."""
    style(b, 0.06); g = np.random.default_rng(7); b.rays(3.1, 2.2, 22, 0.8, 6.0, "#ff8066", 11, 0.5); ground(b)
    for i in range(24):
        a = math.radians(150 - 170 * i / 23); L = g.uniform(1.7, 2.35); q = [(2.7 + 0.4 * math.cos(a), 2.6 + 0.3 * math.sin(a)), (2.7 + L * 0.6 * math.cos(a) - 0.15, 2.7 + L * 0.65 * math.sin(a)), (2.7 + L * math.cos(a) - 0.4, 2.55 + L * 0.8 * math.sin(a) - 0.15)]; b.limb(q, [0.30, 0.20, 0.04], (MUSTARD, OCHRE)[i % 2], 0.045)
    blob(b, [(3.3, 0.8), (3.1, 1.7), (3.5, 2.5), (4.4, 2.6), (4.9, 1.9), (4.8, 0.9)], NAVY, 0.09, BLACK); blob(b, [(1.7, 1.7), (1.75, 2.5), (2.6, 2.95), (3.5, 2.7), (3.6, 1.9), (2.6, 1.35)], TURQ, 0.09, SEA)
    b.stroke([(2.0, 2.35), (2.35, 2.15)], 0.10); b.stroke([(2.05, 2.1), (2.3, 2.4)], 0.10); b.stroke([(2.75, 2.45), (3.15, 2.2)], 0.10); b.stroke([(2.8, 2.18), (3.1, 2.48)], 0.10); b.disc(2.45, 1.72, 0.42, BLACK, 0.05, ry=0.24); b.limb([(2.45, 1.7), (2.3, 1.35), (2.45, 0.95)], [0.28, 0.26, 0.2], PINK, 0.05)
    guitar(b, 4.1, 1.55, 0.75, 14, TOMATO); leg(b, [(4.6, 2.2), (5.5, 2.4), (5.35, 1.95)], 0.12); leg(b, [(3.6, 2.1), (3.35, 1.35), (4.0, 1.4)], 0.12)
    for x, d in ((3.7, -1), (4.5, 1)):
        leg(b, [(x, 0.9), (x + d * 0.15, 0.58)], 0.13, BLACK, MUSTARD, 0.32, d)
    for x, y in ((0.6, 3.9), (5.5, 3.7), (0.5, 1.4), (5.6, 0.95)):
        note(b, x, y, 0.36)


# ================================================================================================= the top floor
def silverfish(b):
    """The bath without a tub: ready since nine o'clock."""
    style(b, 0.06); ground(b); b.disc(2.4, 2.5, 1.65, CREAM, 0); b.limb([(3.3, 0.55), (2.5, 0.9), (2.2, 1.9), (2.45, 2.9)], [0.12, 0.7, 0.86, 0.8], "#b9c4e8", 0.09, shade=(NAVY, -20, 0.5, 0.08))
    for y, x in ((1.0, 2.45), (1.35, 2.3), (2.5, 2.35), (2.15, 2.25)):
        b.stroke(smooth([(x - 0.42, y + 0.05), (x, y - 0.08), (x + 0.42, y + 0.05)], 6, False), 0.045)
    b.fill([(1.72, 2.0), (2.75, 1.95), (2.9, 0.95), (1.75, 0.95)], TOMATO, 0.07); [b.stroke([(1.75, y), (2.86, y - 0.02)], 0.09, CREAM) for y in (1.2, 1.7)]
    b.disc(2.5, 3.1, 0.58, "#b9c4e8", 0.09)
    for e in (-1, 1):
        b.eye(2.5 + e * 0.25, 3.18, 0.22, TURQ, (0, -0.6), 0.1, lidc="#b9c4e8"); feeler(b, [(2.5 + e * 0.25, 3.6), (2.5 + e * 0.6, 4.15), (2.5 + e * 1.4, 4.2)], 0.05, 0); leg(b, [(2.3 + e * 0.35, 0.98), (2.3 + e * 0.4, 0.55)], 0.11, BLACK, PINK, 0.27, e)
    b.stroke(smooth([(2.32, 2.78), (2.5, 2.88), (2.68, 2.78)], 6, False), 0.05); b.fill(smooth([(1.95, 3.45), (2.1, 3.95), (2.9, 3.95), (3.05, 3.45), (2.5, 3.6)], 6), MUSTARD, 0.06); leg(b, [(1.85, 2.5), (1.1, 2.2), (0.95, 2.9)], 0.11); b.stroke([(0.95, 2.6), (0.9, 3.5)], 0.08, OCHRE); b.fill([(0.68, 3.4), (1.12, 3.4), (1.15, 3.75), (0.65, 3.75)], CREAM, 0.05)
    leg(b, [(2.75, 2.4), (3.4, 2.1), (3.75, 2.35)], 0.11); b.fill(smooth([(3.55, 2.4), (3.5, 2.75), (3.85, 2.8), (3.9, 3.1), (4.25, 3.1), (4.3, 2.8), (4.5, 2.72), (4.3, 2.4)], 6), MUSTARD, 0.06); b.disc(4.12, 2.93, 0.05, BLACK, 0); b.fill([(4.28, 2.95), (4.55, 2.88), (4.28, 2.8)], TOMATO, 0.03)


def stick(b):
    """Lost and found: one of these coat stands has been here longer than the others."""
    style(b, 0.05); ground(b); b.limb([(2.4, 0.95), (2.35, 2.2), (2.45, 3.6)], [0.20, 0.26, 0.22], OCHRE, 0.07)
    for p in ([(2.4, 1.0), (1.8, 0.7), (1.5, 0.24)], [(2.4, 1.0), (3.0, 0.7), (3.3, 0.24)], [(2.4, 1.0), (2.45, 0.6), (2.4, 0.24)]):
        b.limb(p, [0.13, 0.11, 0.11], OCHRE, 0.05)
    for p in ([(2.38, 2.5), (1.5, 2.35), (0.85, 3.15)], [(2.4, 2.6), (3.3, 2.4), (4.0, 3.1)], [(2.4, 3.1), (1.75, 3.35), (1.4, 4.1)], [(2.44, 3.1), (3.1, 3.4), (3.4, 4.05)]):
        b.limb(p, [0.14, 0.11, 0.09], OCHRE, 0.05)
    b.fill(smooth([(0.5, 3.2), (0.55, 3.6), (1.2, 3.65), (1.3, 3.2)], 5), TOMATO, 0.06); b.stroke([(0.25, 3.18), (1.55, 3.2)], 0.10); b.limb([(4.0, 3.15), (4.25, 2.7), (4.0, 1.9), (4.2, 1.1)], [0.22, 0.24, 0.26, 0.3], PINK, 0.06, shade=(ROSE, -90, 0.5, 0.06)); [b.stroke([(4.1 + 0.06 * i, 1.15), (4.08 + 0.09 * i, 0.9)], 0.04) for i in range(-1, 3)]
    b.stroke([(3.4, 4.0), (3.55, 4.15), (3.72, 4.0), (3.65, 2.5)], 0.08, TURQ); b.fill(smooth([(3.6, 3.6), (3.45, 2.6), (3.65, 2.2), (3.85, 2.6), (3.72, 3.6)], 6), TURQ, 0.05); b.disc(1.4, 3.85, 0.36, MUSTARD, 0.06, ry=0.15); b.fill(np.concatenate([oval(1.4, 3.9, 0.22, 0.32, 0, 12, 0, 180)]), MUSTARD, 0.05)
    b.fill(smooth([(2.05, 3.55), (2.1, 4.1), (2.5, 4.3), (2.9, 4.05), (2.85, 3.5), (2.45, 3.3)]), OCHRE, 0.07); b.eye(2.28, 3.88, 0.22, TURQ, (0.6, 0), 0.0); b.eye(2.7, 3.85, 0.22, TURQ, (0.6, 0), 0.0); b.stroke([(2.35, 3.52), (2.62, 3.52)], 0.05)


def flea(b):
    """The penthouse: he jumped here from the first floor."""
    style(b, 0.06); g = np.random.default_rng(3); b.disc(3.2, 2.5, 1.9, PINK, 0); b.rays(3.2, 2.5, 20, 2.0, 6.0, "#b98cff", 13, 0.5); ground(b)
    blob(b, [(1.9, 1.5), (1.8, 2.6), (2.5, 3.5), (3.6, 3.6), (4.2, 2.8), (3.9, 1.7), (2.9, 1.2)], TOMATO, 0.10, RUST)
    for i in range(4):
        b.stroke(smooth([(2.0 + 0.42 * i, 1.5 - 0.02 * i), (2.35 + 0.4 * i, 2.4), (2.25 + 0.42 * i, 3.3 + 0.08 * i)], 8, False), 0.05)
    blob(b, [(3.6, 2.6), (3.6, 3.4), (4.2, 3.7), (4.8, 3.3), (4.7, 2.7), (4.1, 2.4)], TOMATO, 0.09); b.eye(4.05, 3.15, 0.28, MUSTARD, (0.4, 0.3), 0.3, lidc=PINK); b.eye(4.55, 3.1, 0.22, MUSTARD, (0.4, 0.3), 0.3, lidc=PINK); b.fill([(3.7, 3.55), (4.6, 3.6), (4.0, 4.4)], TURQ, 0.07); b.disc(4.0, 4.4, 0.13, MUSTARD, 0.04); [b.stroke([(3.8 + 0.1 * i, 3.68 + 0.22 * i), (4.42 - 0.12 * i, 3.75 + 0.2 * i)], 0.05, CREAM) for i in range(3)]
    b.fill([(4.7, 2.72), (5.75, 3.05), (5.65, 2.45), (4.72, 2.58)], MUSTARD, 0.06); b.stroke([(5.75, 3.0), (5.65, 2.5)], 0.09)
    b.limb([(2.3, 1.6), (0.9, 2.5), (1.0, 1.2), (0.7, 0.62)], [0.5, 0.34, 0.2, 0.16], TOMATO, 0.08, shade=(RUST, -90, 0.5, 0.07)); shoe(b, 0.75, 0.6, -1, 0.34, TURQ); b.limb([(3.2, 1.4), (2.3, 1.7), (2.4, 0.9), (2.2, 0.62)], [0.4, 0.28, 0.18, 0.15], TOMATO, 0.08); shoe(b, 2.25, 0.6, -1, 0.34, TURQ)
    leg(b, [(3.9, 1.9), (4.6, 1.6), (4.95, 2.05)], 0.12); b.fill([(4.8, 2.1), (5.25, 2.1), (5.05, 1.7)], CREAM, 0.05); b.stroke([(5.03, 1.7), (5.03, 1.35)], 0.05); b.stroke([(4.85, 1.33), (5.22, 1.33)], 0.06)
    for i in range(34):
        x, y, a = g.uniform(0.1, 6.3), g.uniform(0.5, 4.4), g.uniform(0, 3.1); b.fill([(x - 0.09 * math.cos(a), y - 0.09 * math.sin(a)), (x + 0.04 * math.sin(a), y - 0.04 * math.cos(a)), (x + 0.09 * math.cos(a), y + 0.09 * math.sin(a)), (x - 0.04 * math.sin(a), y + 0.04 * math.cos(a))], (MUSTARD, TURQ, CREAM, TOMATO)[i % 4], 0.02)


def swimmer(b):
    """The water tank: somebody left the plug and took the bath."""
    style(b, 0.06); x = np.linspace(-0.2, 6, 40); b.fill(np.concatenate([[(-0.2, -0.2)], np.stack([x, 3.3 + 0.13 * np.sin(x * 4)], 1), [(6, -0.2)]]), TURQ, 0.08, shade=(SEA, -90, 0.8, 0.11)); ground(b, 0.16); b.limb([(0.8, 1.0), (1.5, 1.7), (2.6, 1.9), (3.6, 2.5)], [0.25, 0.55, 0.62, 0.7], MUSTARD, 0.09, shade=(OCHRE, -90, 0.6, 0.08))
    for i in range(5):
        u = 1.1 + 0.5 * i; y = 1.35 + 0.2 * i; b.stroke(smooth([(u + 0.1, y - 0.22), (u + 0.05, y + 0.05), (u - 0.08, y + 0.32)], 6, False), 0.055); b.stroke([(u, y - 0.25), (u - 0.2, y - 0.6)], 0.06)
    b.disc(3.95, 2.75, 0.75, MUSTARD, 0.09, shade=(OCHRE, -90, 0.5, 0.08)); b.stroke([(3.3, 3.1), (4.6, 2.75)], 0.18); b.disc(3.85, 2.98, 0.32, CREAM, 0.10); b.disc(4.42, 2.85, 0.27, CREAM, 0.10); b.disc(3.92, 2.96, 0.13, BLACK, 0); b.disc(4.47, 2.83, 0.11, BLACK, 0); grin(b, 4.15, 2.4, 0.7, 0.32, 5, turn=-12)
    b.stroke([(3.55, 3.4), (3.4, 3.95), (3.15, 4.2)], 0.12, TOMATO); leg(b, [(3.3, 2.2), (4.0, 1.6), (4.9, 1.75)], 0.12); leg(b, [(3.1, 2.6), (2.6, 3.3), (1.8, 3.4)], 0.12); b.fill(smooth([(4.8, 1.6), (4.8, 1.95), (5.4, 2.05), (5.45, 1.5)], 5), LEAF, 0.05); b.fill(smooth([(0.95, 1.1), (0.4, 1.35), (0.15, 0.95), (0.6, 0.6)], 5), LEAF, 0.05)
    for x, y, r in ((5.0, 3.0, 0.14), (5.2, 2.6, 0.09), (0.8, 2.5, 0.16), (1.1, 2.9, 0.09), (5.2, 1.0, 0.12)):
        b.disc(x, y, r, CREAM, 0.05)


def squashed(b):
    """Room 13: he checked out under a slipper and came back for his luggage."""
    style(b, 0.06); ground(b); b.fill(smooth([(1.1, 0.3), (0.9, 0.62), (1.5, 0.95), (2.8, 0.9), (4.1, 0.75), (4.4, 0.5), (4.2, 0.28)], 6), TOMATO, 0.09, shade=(RUST, -90, 0.6, 0.08)); b.disc(1.75, 0.72, 0.42, CREAM, 0.06, ry=0.17)
    b.fill(smooth([(2.2, 0.95), (1.9, 1.5), (2.3, 1.9), (1.7, 2.5), (1.75, 3.4), (2.5, 3.85), (3.25, 3.4), (3.3, 2.5), (2.9, 1.95), (2.6, 1.55)]), W1, 0.08, shade=("#9fb0e8", -90, 0.7, 0.09))
    for e in (-1, 1):
        b.fill(smooth([(2.5 + e * 0.6, 2.8), (2.5 + e * 1.4, 3.5), (2.5 + e * 2.0, 3.1), (2.5 + e * 1.7, 2.4)]), W1, 0.06, shade=("#9fb0e8", -90, 0.6, 0.08)); b.disc(2.5 + e * 0.36, 3.15, 0.25, BLACK, 0, ry=0.32); b.disc(2.5 + e * 0.42, 3.27, 0.07, W1, 0); feeler(b, [(2.5 + e * 0.25, 3.75), (2.5 + e * 0.4, 4.0), (2.5 + e * 0.75, 4.0)], 0.05, 0.05); b.stroke(smooth([(2.5 + e * 0.65, 2.5), (2.5 + e * 1.2, 2.2), (2.5 + e * 1.1, 1.85)], 6, False), 0.06)
    b.disc(2.5, 2.65, 0.16, BLACK, 0, ry=0.24); b.stroke(np.concatenate([oval(2.5, 4.2, 0.55, 0.14), oval(2.5, 4.2, 0.55, 0.14)[:1]]), 0.10, MUSTARD); b.fill([(3.35, 1.2), (4.1, 1.25), (4.05, 1.85), (3.35, 1.8)], TURQ, 0.06); b.stroke(smooth([(3.55, 1.82), (3.7, 2.02), (3.85, 1.84)], 6, False), 0.06)


def television(b):
    """The television room: four thousand eyes and nothing on."""
    style(b, 0.06); ground(b); blob(b, [(2.0, 0.3), (1.9, 1.2), (2.6, 1.75), (3.9, 1.75), (4.6, 1.2), (4.5, 0.3)], NAVY, 0.09, BLACK)
    for e in (-1, 1):
        x, y = 3.25 + e * 1.35, 2.85; b.disc(x, y, 1.32, "#b79bff", 0.11, ry=1.42, turn=-e * 10); s = 0.40
        for i in range(-4, 5):
            for j in range(-5, 6):
                u, v = (i + 0.5 * (j % 2)) * s, j * s * 0.87
                if (u / 1.16) ** 2 + (v / 1.26) ** 2 < 0.92:
                    c = (TURQ, PINK, MUSTARD, CREAM)[(i * 3 + j * 5) % 4]; b.fill(oval(x + u, y + v, s * 0.50, s * 0.50, 30, 6), c, 0.035); b.disc(x + u - 0.03 * e, y + v, 0.055, BLACK, 0)
        feeler(b, [(3.25 + e * 0.2, 3.7), (3.25 + e * 0.35, 4.15), (3.25 + e * 0.85, 4.32)], 0.06, 0.08, TOMATO); leg(b, [(3.25 + e * 1.2, 1.2), (3.25 + e * 2.2, 1.3), (3.25 + e * 2.1, 0.5)], 0.12)
    b.fill(smooth([(2.9, 2.6), (2.95, 1.9), (3.25, 1.7), (3.55, 1.9), (3.6, 2.6), (3.25, 2.9)], 6), NAVY, 0.07); b.disc(3.25, 2.1, 0.2, BLACK, 0, ry=0.13); b.limb([(3.25, 2.05), (3.35, 1.75), (3.25, 1.5)], [0.15, 0.15, 0.1], PINK, 0.04)
    b.fill([(4.6, 0.65), (5.2, 0.8), (5.1, 1.1), (4.5, 0.95)], CREAM, 0.05); [b.disc(4.72 + 0.13 * i, 0.85 + 0.03 * i, 0.04, TOMATO, 0) for i in range(3)]


def bigface(b):
    """The stair hall: the hole in the wall is its mouth. 12.5 x 4.5 m; the hole is 3.2 m wide, middle at 6.25, 1.65."""
    style(b, 0.08); stripes(b, "#ff9a5e", 1.25); b.fill(np.concatenate([[(1.6, -0.2), (1.35, 1.6)], smooth([(1.6, 2.7), (2.6, 3.9), (4.4, 4.4), (6.25, 4.35), (8.1, 4.4), (9.9, 3.9), (10.9, 2.7)], 8, False), [(11.15, 1.6), (10.9, -0.2)]]), TURQ, 0.14, shade=(SEA, -90, 0.6, 0.12))
    for e in (-1, 1):
        x = 6.25 + e * 3.1; b.disc(x, 2.5, 1.35, TOMATO, 0.14); b.disc(x, 2.5, 1.05, CREAM, 0.05); b.disc(x - e * 0.3, 2.35, 0.55, MUSTARD, 0.08); b.disc(x - e * 0.36, 2.3, 0.28, BLACK, 0); b.disc(x - e * 0.2, 2.58, 0.13, W1, 0); b.fill(smooth([(x - 1.5, 2.9), (x, 3.1), (x + 1.5, 2.9), (x + 1.3, 3.75), (x, 4.1), (x - 1.3, 3.75)], 8), SEA, 0.10)
        b.limb([(6.25 + e * 1.75, 0.35), (6.25 + e * 2.25, 1.25), (6.25 + e * 1.75, 2.15)], [0.35, 0.5, 0.12], MUSTARD, 0.10, shade=(OCHRE, -90, 0.5, 0.08)); b.limb([(6.25 + e * 4.9, 0.6), (6.25 + e * 5.9, 1.5), (6.25 + e * 5.7, 3.4)], [0.35, 0.3, 0.26], BLACK, 0)
    b.fill(jag(oval(6.25, 1.65, 1.95, 1.95), 0.22, 0.42, 5), BLACK, 0); [b.disc(6.25 + e * 0.6, 3.95, 0.16, BLACK, 0, ry=0.10) for e in (-1, 1)]


# ================================================================================================= shapes in one ink (white takes the color of the room behind)
def door_a(b):
    """Round a door of 2.1 x 2.8 m: a curtain rail of a frame with two eyes on stalks that watch who comes."""
    b.fill([(0.30, -0.1), (0.30, 2.80), (0.52, 3.05), (2.68, 3.05), (2.90, 2.80), (2.90, -0.1)], BLACK, 0)
    for y in np.arange(0.3, 2.7, 0.36):
        for x in (0.42, 2.78):
            b.disc(x, y, 0.085, W1, 0)
    for x in np.linspace(0.62, 2.58, 7):
        b.disc(x, 2.93, 0.085, W1, 0)
    for e in (-1, 1):
        b.stroke(smooth([(1.6 + e * 0.35, 3.0), (1.6 + e * 0.42, 3.25), (1.6 + e * 0.62, 3.38)], 6, False), 0.11); b.disc(1.6 + e * 0.70, 3.34, 0.155, BLACK, 0); b.disc(1.6 + e * 0.70, 3.35, 0.10, W1, 0); b.disc(1.6 + e * 0.67, 3.31, 0.05, BLACK, 0)


def arch_a(b):
    """Round an archway of 4.4 x 3.6 m: a caterpillar that never got through."""
    p = np.concatenate([[(0.42, -0.1), (0.42, 1.5)], oval(2.6, 1.5, 2.2, 2.14, 0, 26, 180, 0)[1:-1], [(4.78, 1.5), (4.78, -0.1)]]); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; at = lambda t: np.array([np.interp(t, s, p[:, 0]), np.interp(t, s, p[:, 1])])      # noqa: E731
    n = 17
    for i in range(n):
        x, y = at((i + 0.3) / (n - 0.4) * s[-1]); d = np.array([x - 2.6, max(y - 1.5, 0)]); d = d / max(np.linalg.norm(d), 1e-6); b.stroke([(x, y), (x + d[0] * 0.42, y + d[1] * 0.42)], 0.07); b.disc(x, y, 0.35, BLACK, 0); b.disc(x, y, 0.255, W1 if i % 2 else BLACK, 0)
    x, y = at(s[-1] * 0.5); b.disc(2.6, 3.72, 0.55, BLACK, 0); b.disc(2.6, 3.72, 0.46, W1, 0)
    for e in (-1, 1):
        b.disc(2.6 + e * 0.18, 3.80, 0.13, BLACK, 0); b.disc(2.6 + e * 0.20, 3.82, 0.05, W1, 0); b.stroke(smooth([(2.6 + e * 0.15, 4.12), (2.6 + e * 0.28, 4.28), (2.6 + e * 0.5, 4.26)], 6, False), 0.06)
    b.stroke(smooth([(2.42, 3.52), (2.6, 3.44), (2.78, 3.52)], 6, False), 0.06)


def lid(b):
    """Every lamp has its flies."""
    b.disc(0.8, 0.8, 0.74, BLACK, 0); b.disc(0.8, 0.8, 0.66, W1, 0); b.disc(0.8, 0.8, 0.24, BLACK, 0); b.disc(0.8, 0.8, 0.17, W1, 0)
    for i in range(7):
        a = i / 7 * 6.283; x, y = 0.8 + 0.46 * math.cos(a), 0.8 + 0.46 * math.sin(a); t = a + 1.4; c, s = math.cos(t), math.sin(t); b.disc(x, y, 0.085, BLACK, 0, ry=0.05, turn=math.degrees(t)); [b.disc(x - 0.03 * c - e * 0.07 * s, y - 0.03 * s + e * 0.07 * c, 0.07, BLACK, 0, ry=0.03, turn=math.degrees(t) + e * 50) for e in (-1, 1)]


LEAFY, STRAW = "#d9f2a0", "#ffd36b"
WALLS = {"band": (9.8, 4.5, band, TOMATO, 70), "mosquito": (4.2, 4.5, mosquito, MUSTARD), "fly": (5.2, 4.5, fly, LEAF), "drummer": (7.0, 7.0, drummer, NAVY, 60), "ladybug": (5.0, 4.5, ladybug, TURQ), "firefly": (8.0, 4.5, firefly, TOMATO, 60), "laundryfly": (5.0, 4.5, laundryfly, "#8fe3dc"), "ants": (5.0, 4.5, ants, MUSTARD), "dancefloor": (7.5, 7.5, dancefloor, NAVY, 60),
         "stag": (4.9, 4.5, stag, MUSTARD), "suitcase": (4.8, 4.5, suitcase, MUSTARD), "hopper": (5.2, 4.5, hopper, TURQ), "frozenfly": (5.0, 4.5, frozenfly, "#d8f6f4"), "cook": (4.4, 4.5, cook, TOMATO), "foodfight": (8.0, 4.5, foodfight, MUSTARD), "skater": (6.0, 6.0, skater, TURQ, 60),
         "tubbug": (5.0, 4.5, tubbug, TURQ), "cicada": (5.0, 4.5, cicada, "#86e0c8"), "dark": (10.0, 4.5, dark, "#0a0a0c", 60), "hanger": (5.0, 4.5, hanger, MUSTARD), "bedbug": (6.4, 4.5, bedbug, "#ffc0cf"), "campfire": (6.0, 4.5, campfire, "#2f7d3a"), "honeymoon": (4.8, 4.5, honeymoon, PINK), "headbanger": (6.0, 4.5, headbanger, TOMATO),
         "silverfish": (4.8, 4.5, silverfish, "#8fb4ff"), "stick": (4.8, 4.5, stick, "#7f9cff"), "flea": (6.4, 4.5, flea, "#9a6bff"), "swimmer": (5.6, 4.5, swimmer, CREAM), "squashed": (4.8, 4.5, squashed, MUSTARD), "television": (6.5, 4.5, television, "#5a4fd0"), "bigface": (12.5, 4.5, bigface, TOMATO, 60),
         "door_a": (3.2, 3.5, door_a, W1), "arch_a": (5.2, 4.4, arch_a, W1, 60), "lid": (1.6, 1.6, lid, W1, 84)}


# ================================================================================================= strips that repeat every 5 m (white takes the color of the room)
def _across(n, f, per=5.0):
    for i in range(-1, n + 1):
        f((i + 0.5) / n * per, i)


def _bar(b, y0, y1, color=BLACK):
    b.fill([(-0.1, y0), (5.1, y0), (5.1, y1), (-0.1, y1)], color, 0)


def _frame(b):
    """Black skirting below, a black rail with a light line above."""
    _bar(b, -0.1, 0.24); _bar(b, 1.10, 1.30); _bar(b, 1.155, 1.185, W1)


def panel(b):
    """Wood panels with a keyhole each. Some keyholes look back."""
    _across(8, lambda x, i: [b.fill([(x - 0.25, 0.36), (x + 0.25, 0.36), (x + 0.25, 0.98), (x - 0.25, 0.98)], "#d8d8d8", 0.05, wob=0.2), b.disc(x, 0.74, 0.085, BLACK, 0), b.fill([(x - 0.045, 0.72), (x + 0.045, 0.72), (x + 0.075, 0.50), (x - 0.075, 0.50)], BLACK, 0)] + ([b.disc(x, 0.74, 0.045, W1, 0), b.disc(x + 0.012, 0.735, 0.02, BLACK, 0)] if i % 3 == 0 else [])); _frame(b)


def zigzag(b):
    x = np.linspace(-0.3125, 5.3125, 19); z = np.where(np.arange(19) % 2 == 0, 0.0, 0.26)
    for y in (0.34, 0.60, 0.86):
        b.stroke(np.stack([x, y + z], 1), 0.115, BLACK, 0.0)
    _frame(b)


def crawl(b):
    """The staff runs along the skirting."""
    _across(5, lambda x, i: roach(b, x, 0.66, 0.78, BLACK, BLACK, 0)); _across(5, lambda x, i: [b.disc(x + 0.26, 0.66 + e * 0.06, 0.03, W1, 0) for e in (-1, 1)]); _frame(b)


def awning(b):
    """Broad stripes with a scalloped edge."""
    _across(8, lambda x, i: b.fill([(x - 0.156, 0.2), (x + 0.156, 0.2), (x + 0.156, 1.2), (x - 0.156, 1.2)], BLACK, 0) if i % 1 == 0 else None); _across(16, lambda x, i: b.disc(x, 0.28, 0.156, BLACK, 0)); _frame(b)


def paper(b):
    """The wallpaper of the hotel: stripes, and in every second stripe a beetle where the flower should be."""
    _across(4, lambda x, i: b.fill([(x - 0.3125, -0.1), (x + 0.3125, -0.1), (x + 0.3125, 3.4), (x - 0.3125, 3.4)], "#d2d2d2", 0)); _across(4, lambda x, i: [b.stroke([(x + s * 0.3125, -0.1), (x + s * 0.3125, 3.4)], 0.03, BLACK, 0) for s in (-1, 1)])

    def row(x, i):
        for q in range(3):
            y = 0.55 + q * 1.0 + (0.5 if i % 2 else 0.0)
            if y < 2.75:
                roach(b, x + 0.625, y, 0.62, BLACK, BLACK, 90)
    _across(4, row); _top(b)


def _top(b):
    """Under the ceiling: a black band with scallops."""
    _bar(b, 3.05, 3.4); _across(16, lambda x, i: b.disc(x, 3.05, 0.156, BLACK, 0)); _across(16, lambda x, i: b.disc(x, 3.05, 0.05, W1, 0))


def damask(b):
    """Big fat flowers with one eye."""
    def bloom(x, y, k, up=True):
        for j in range(8):
            a = j / 8 * 6.283 + 0.2; b.disc(x + 0.30 * k * math.cos(a), y + 0.30 * k * math.sin(a), 0.155 * k, BLACK, 0); b.disc(x + 0.30 * k * math.cos(a), y + 0.30 * k * math.sin(a), 0.10 * k, W1, 0)
        b.disc(x, y, 0.23 * k, BLACK, 0); b.disc(x, y, 0.15 * k, W1, 0); b.disc(x + 0.02, y - 0.02, 0.075 * k, BLACK, 0)

    def plant(x, i):
        o = 0.0 if i % 2 else 1.25; b.stroke(smooth([(x, -0.3 + o), (x + 0.10, 0.2 + o), (x, 0.62 + o)], 8, False), 0.06)
        for e in (-1, 1):
            b.fill(smooth([(x + 0.05, 0.1 + o), (x + e * 0.32, 0.32 + o), (x + e * 0.36, 0.12 + o), (x + e * 0.2, 0.0 + o)], 6), BLACK, 0)
        bloom(x, 0.95 + o, 1.05)
        if o == 0:
            bloom(x, 2.55, 0.62)
    _across(4, plant); _top(b)


def parade(b):
    """The corridors: porters with other people's luggage, all in a hurry to the stairs (to the right). Never in black: a player in front of them
    must be the darkest figure on the wall."""
    def porter(x, i):
        d = 0.05 * (i % 2); y = 0.12 + d; b.fill(smooth([(x - 0.24, y + 0.55), (x - 0.30, y + 1.15), (x - 0.02, y + 1.42), (x + 0.24, y + 1.15), (x + 0.20, y + 0.55)], 6), SHADE, 0); b.disc(x + 0.06, y + 1.62, 0.24, SHADE, 0); b.fill([(x - 0.12, y + 1.80), (x + 0.24, y + 1.82), (x + 0.22, y + 2.02), (x - 0.10, y + 2.0)], SHADE, 0); b.disc(x + 0.15, y + 1.66, 0.085, W1, 0); b.disc(x + 0.18, y + 1.66, 0.04, BLACK, 0)
        for q in range(4):
            b.disc(x + 0.02, y + 0.70 + q * 0.16, 0.028, W1, 0)
        for u, w in ((-0.12, -0.38 if i % 2 else -0.22), (0.10, 0.36 if i % 2 else 0.22)):
            b.stroke([(x + u, y + 0.58), (x + (u + w) / 2 + 0.08, y + 0.32), (x + w, 0.06)], 0.085, SHADE, 0); b.stroke([(x + w - 0.03, 0.05), (x + w + 0.15, 0.05)], 0.10, SHADE, 0)
        b.stroke([(x + 0.1, y + 1.1), (x + 0.38, y + 0.95), (x + 0.40, y + 0.72)], 0.07, SHADE, 0); b.fill([(x + 0.20, y + 0.72), (x + 0.62, y + 0.72), (x + 0.62, y + 0.36), (x + 0.20, y + 0.36)], SHADE, 0); b.fill([(x + 0.26, y + 0.66), (x + 0.56, y + 0.66), (x + 0.56, y + 0.42), (x + 0.26, y + 0.42)], W1, 0)
        b.stroke([(x - 0.1, y + 1.25), (x - 0.42, y + 1.5), (x - 0.30, y + 1.95)], 0.07, SHADE, 0); q = [(x - 0.62, y + 1.97), (x + 0.02, y + 2.05), (x - 0.02, y + 2.42), (x - 0.64, y + 2.34)]; b.fill(q, SHADE, 0); b.fill([(x - 0.56, y + 2.03), (x - 0.05, y + 2.10), (x - 0.07, y + 2.35), (x - 0.58, y + 2.29)], W1 if i % 2 else "#bdbdbd", 0); feeler(b, [(x + 0.14, y + 1.84), (x + 0.36, y + 2.12), (x + 0.52, y + 2.06)], 0.035, 0.05, SHADE)
    _across(4, porter); _bar(b, 0.0, 0.05); _top(b)


def tilewall(b):
    """Square tiles; some are missing, somebody lives there."""
    for i in range(17):
        b.stroke([(i * 0.3125, -0.1), (i * 0.3125, 3.1)], 0.028, BLACK, 0)
    for j in range(11):
        b.stroke([(-0.1, 0.02 + j * 0.3), (5.1, 0.02 + j * 0.3)], 0.028, BLACK, 0)
    for i, j in ((1, 5), (2, 5), (2, 4), (7, 2), (12, 7), (13, 7), (13, 6), (10, 1)):
        x, y = i * 0.3125, 0.02 + j * 0.3; b.fill([(x, y), (x + 0.3125, y), (x + 0.3125, y + 0.3), (x, y + 0.3)], BLACK, 0)
    for x, y in ((0.78, 1.36), (2.34, 0.76), (4.06, 2.26)):
        b.disc(x - 0.07, y, 0.055, W1, 0); b.disc(x + 0.07, y, 0.055, W1, 0); b.disc(x - 0.06, y, 0.024, BLACK, 0); b.disc(x + 0.08, y, 0.024, BLACK, 0)
    _bar(b, 2.42, 2.72); _across(16, lambda x, i: b.fill([(x - 0.12, 2.47), (x + 0.12, 2.47), (x, 2.67)], W1, 0)); _bar(b, 3.05, 3.4)


def chalk(b):
    """The black room: white lines on black."""
    _bar(b, -0.2, 3.5); g = np.random.default_rng(6)
    for x, y, r in ((0.7, 0.9, 0.34), (2.0, 2.1, 0.46), (3.3, 0.75, 0.30), (4.3, 1.9, 0.40)):
        b.stroke(np.concatenate([oval(x, y, r), oval(x, y, r)[:1]]), 0.035, W1, 0.8); b.disc(x + 0.05, y - 0.04, r * 0.3, W1, 0); b.disc(x + 0.05, y - 0.04, r * 0.16, BLACK, 0)
    for x, y in ((1.35, 1.55), (2.7, 1.35), (3.75, 2.75), (0.35, 2.4), (4.75, 0.7)):
        a = g.uniform(0, 3.1); [b.stroke([(x - 0.17 * math.cos(a + q), y - 0.17 * math.sin(a + q)), (x + 0.17 * math.cos(a + q), y + 0.17 * math.sin(a + q))], 0.03, W1, 0.6) for q in (0, 1.05, 2.1)]


def runner(b):
    """The corridor carpet: beetles, nose to tail, all toward the stairs (+x)."""
    _bar(b, -0.1, 2.6); _bar(b, 0.10, 0.16, W1); _bar(b, 2.24, 2.30, W1); _bar(b, 0.26, 2.14, W1); _bar(b, 0.34, 2.06)
    def bug(x, i):
        b.fill([(x - 0.62, 0.46), (x + 0.05, 1.2), (x - 0.62, 1.94), (x - 0.25, 1.94), (x + 0.42, 1.2), (x - 0.25, 0.46)], W1, 0)
    _across(4, bug); _across(4, lambda x, i: [b.disc(x + 0.50, 1.2, 0.17, W1, 0), b.disc(x + 0.56, 1.27, 0.035, BLACK, 0), b.disc(x + 0.56, 1.13, 0.035, BLACK, 0)])


STRIPS = {"panel": (1.25, 130, panel), "zigzag": (1.25, 130, zigzag), "crawl": (1.25, 175, crawl), "awning": (1.25, 110, awning), "paper": (3.25, 290, paper), "damask": (3.25, 295, damask), "parade": (3.25, 290, parade), "tilewall": (3.25, 194, tilewall), "chalk": (3.25, 180, chalk), "runner": (2.4, 190, runner)}


# ================================================================================================= patterns for floors and ceilings (one tile = 2.5 m, white takes the color)
def _tile(size, back=W1, per=2.5):
    return Ink(per, per, back, size=(size, size), ss=3)


def _wrap(b, f):
    """Draw it nine times so that it closes."""
    for dx in (-b.w, 0, b.w):
        for dy in (-b.h, 0, b.h):
            f(dx, dy)


def carpet(size):
    """Head to tail: the carpet of the hotel, if you look twice. In the carpet's own color, only darker: whoever walks on it stays the clearest thing in the room."""
    b = _tile(size, "#ffffff"); D, F = "#b7a4b6", "#d9ccd8"

    def beetle(x, y, d):
        for e in (-1, 1):
            for u, v in ((0.20, 0.34), (0.0, 0.40), (-0.20, 0.36)):
                b.stroke([(x + e * 0.12, y + d * u), (x + e * v * 0.8, y + d * (u + 0.05)), (x + e * v, y + d * (u - 0.10 if u < 0.1 else u + 0.16))], 0.05, D, 0.1)
            b.stroke(smooth([(x + e * 0.05, y + d * 0.42), (x + e * 0.13, y + d * 0.56), (x + e * 0.24, y + d * 0.58)], 6, False), 0.035, D, 0.1)
        b.disc(x, y - d * 0.04, 0.235, D, 0, ry=0.36); b.disc(x, y + d * 0.34, 0.15, D, 0, ry=0.13); b.stroke([(x, y + d * 0.26), (x, y - d * 0.38)], 0.035, "#ffffff", 0.1); b.stroke([(x - 0.17, y + d * 0.25), (x + 0.17, y + d * 0.25)], 0.03, "#ffffff", 0.1)
        for e in (-1, 1):
            b.disc(x + e * 0.115, y + d * 0.06, 0.045, F, 0); b.disc(x + e * 0.10, y - d * 0.16, 0.038, F, 0); b.disc(x + e * 0.055, y + d * 0.38, 0.026, "#ffffff", 0)
    _wrap(b, lambda dx, dy: [beetle(0.625 + dx + 1.25 * i, 0.625 + dy + 1.25 * j, 1 if (i + j) % 2 else -1) for i in range(2) for j in range(2)])
    _wrap(b, lambda dx, dy: [b.fill([(x + dx - 0.13, y + dy), (x + dx, y + dy - 0.13), (x + dx + 0.13, y + dy), (x + dx, y + dy + 0.13)], D, 0, wob=0) for x in (0.0, 1.25) for y in (0.0, 1.25)])
    return b.array(0.02, 1)


def harlequin(size):
    """Two flat colors in one hue and a small black stud where the corners meet."""
    b = _tile(size, "#ffffff"); _wrap(b, lambda dx, dy: [b.fill([(x + dx, y + dy - 0.625), (x + dx + 0.625, y + dy), (x + dx, y + dy + 0.625), (x + dx - 0.625, y + dy)], "#a793ad", 0.028, "#4a3a52", wob=0.15) for x, y in ((0.625, 0.625), (1.875, 0.625), (0.625, 1.875), (1.875, 1.875))])
    _wrap(b, lambda dx, dy: [b.disc(x + dx, y + dy, 0.075, "#2a1f30", 0) for x in (0.0, 1.25) for y in (0.625, 1.875)] + [b.disc(x + dx, y + dy, 0.075, "#2a1f30", 0) for x in (0.625, 1.875) for y in (0.0, 1.25)])
    return b.array(0.02, 2)


def bricks(size):
    """Cellar and street: fat bricks, one tile = 2.5 m both ways, so that they are as sharp up as along. In two of the holes somebody lives."""
    b = _tile(size, BLACK); n, m = 4, 6; w, h = 2.5 / n, 2.5 / m; g = np.random.default_rng(4)
    for j in range(m):
        for i in range(n):
            x, y = (i + 0.5 * (j % 2)) * w, j * h; e = g.uniform(-0.012, 0.012, 8); k = (i * 5 + j * 3) % 11; c = "#ffffff" if k not in (2, 7) else "#c3b4cc"; q = 0.030
            if (i, j) in ((1, 1), (3, 4)):                                    # a hole with a tenant
                _wrap(b, lambda dx, dy, x=x, y=y: [(b.disc(x + dx + w / 2 + s_ * 0.085, y + dy + h / 2, 0.075, "#ffffff", 0), b.disc(x + dx + w / 2 + s_ * 0.085 + 0.02, y + dy + h / 2 - 0.01, 0.034, BLACK, 0)) for s_ in (-1, 1)]); continue

            def one(dx, dy, x=x, y=y, e=e, c=c, k=k):
                x, y = x + dx, y + dy; b.fill([(x + q + e[0], y + q + e[1]), (x + w - q + e[2], y + q + e[3]), (x + w - q + e[4], y + h - q + e[5]), (x + q + e[6], y + h - q + e[7])], c, 0)
                b.stroke([(x + q + 0.05, y + h - q - 0.055), (x + q + 0.05 + 0.20, y + h - q - 0.055)], 0.030, "#ffffff" if c != "#ffffff" else "#e9e0ee", 0.2); b.fill([(x + q + 0.03, y + q + 0.02), (x + w - q - 0.03, y + q + 0.02), (x + w - q - 0.03, y + q + 0.075), (x + q + 0.03, y + q + 0.055)], "#c3b4cc" if c == "#ffffff" else "#9f8fac", 0)
                if k == 5:
                    b.stroke([(x + w * 0.62, y + h - q), (x + w * 0.55, y + h * 0.62), (x + w * 0.64, y + h * 0.45), (x + w * 0.58, y + h * 0.28)], [0.035, 0.012], BLACK, 0.3)
            _wrap(b, one)
    return b.array(0.02, 8)


def hexes(size):
    """Bathroom floor: six-sided tiles, black flowers."""
    b = _tile(size, BLACK); s = 2.5 / 10; h = 2.5 / 12; dark = {(0, 0), (1, 0), (9, 0), (0, 1), (9, 1), (0, 11), (9, 11), (5, 6), (4, 6), (6, 6), (5, 7), (4, 7), (5, 5), (4, 5)}
    for j in range(12):
        for i in range(10):
            _wrap(b, lambda dx, dy, i=i, j=j: b.fill(oval((i + 0.5 * (j % 2)) * s + dx, j * h + dy, s * 0.52, s * 0.52, 30, 6), "#4a4652" if (i, j) in dark else ("#ffffff" if (i * 7 + j * 3) % 11 else "#cccccc"), 0))
    return b.array(0.03, 3)


def tin(size):
    """Pressed ceilings: a sun in every square."""
    b = _tile(size, "#ffffff")
    for x in (0.625, 1.875):
        for y in (0.625, 1.875):
            b.fill([(x - 0.625, y - 0.625), (x + 0.625, y - 0.625), (x + 0.625, y + 0.625), (x - 0.625, y + 0.625)], "#ffffff", 0.045, wob=0); b.fill([(x - 0.52, y - 0.52), (x + 0.52, y - 0.52), (x + 0.52, y + 0.52), (x - 0.52, y + 0.52)], "#c4c4c4", 0.03, wob=0); b.rays(x, y, 12, 0.18, 0.48, BLACK, 1, 0.42); b.disc(x, y, 0.17, "#ffffff", 0.035)
    return b.array(0.03, 4)


def moths(size):
    """The ceiling is where they sleep."""
    b = _tile(size, "#8d7886")

    def moth(x, y, k, turn):
        c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn)); T = lambda q: [(x + (a * c - e * s) * k, y + (a * s + e * c) * k) for a, e in q]        # noqa: E731
        for e in (-1, 1):
            b.fill(smooth(T([(e * 0.05, 0.12), (e * 0.62, 0.55), (e * 0.98, 0.42), (e * 0.72, 0.0), (e * 0.1, -0.12)]), 8), "#ffffff", 0.05); b.fill(smooth(T([(e * 0.05, -0.05), (e * 0.55, -0.05), (e * 0.62, -0.5), (e * 0.3, -0.62), (e * 0.06, -0.3)]), 8), "#d2c4cc", 0.05)
            q = T([(e * 0.62, 0.30)])[0]; b.disc(q[0], q[1], 0.13 * k, BLACK, 0); b.disc(q[0], q[1], 0.055 * k, "#ffffff", 0); b.stroke(smooth(T([(e * 0.04, 0.3), (e * 0.16, 0.58), (e * 0.32, 0.68)]), 6, False), 0.035)
        b.fill(smooth(T([(0, 0.36), (0.10, 0.1), (0.05, -0.48), (-0.05, -0.48), (-0.10, 0.1)]), 8), BLACK, 0)
    _wrap(b, lambda dx, dy: [moth(0.70 + dx, 0.72 + dy, 0.74, 12), moth(1.95 + dx, 1.95 + dy, 0.74, -168), moth(1.95 + dx, 0.66 + dy, 0.42, 80), moth(0.66 + dx, 1.92 + dy, 0.42, -60)])
    return b.array(0.03, 5)


def tent(size):
    """The circus top over the club: broad stripes and a rope between them."""
    b = _tile(size, "#ffffff")
    for x in (0.0, 1.25, 2.5):
        b.fill([(x - 0.3125, -0.1), (x + 0.3125, -0.1), (x + 0.3125, 2.6), (x - 0.3125, 2.6)], "#8d7886", 0)
        for e in (-1, 1):
            b.stroke([(x + e * 0.3125, -0.1), (x + e * 0.3125, 2.6)], 0.05, BLACK, 0)
    _wrap(b, lambda dx, dy: [star(b, 0.625 + dx, 0.625 + dy, 0.19, BLACK, 5, 0), star(b, 1.875 + dx, 1.875 + dy, 0.19, BLACK, 5, 0)])
    return b.array(0.03, 6)


# ================================================================================================= the third coat's painting
def tongue(b):
    """Under every stair hangs a centipede on its way up, with a shoe on every foot (11 m long: the way up is to the right)."""
    b.fill([(-1, -1), (12, -1), (12, 4), (-1, 4)], NAVY, 0); b.dots(lambda x, y: np.clip(1.15 - np.abs(y - 1.1) / 1.1, 0, 1) * 0.55, "#4a4fb8", 0.16)
    for x0 in (0.0, 11.0):
        b.stroke([(-1, 0.05), (12, 0.05)], 0.12, MUSTARD, 0); b.stroke([(-1, 2.15), (12, 2.15)], 0.12, MUSTARD, 0)
    n = 13; X = np.linspace(0.75, 9.1, n); Y = 1.1 + 0.10 * np.sin(np.arange(n) * 1.1)
    for i in range(n):
        for e in (-1, 1):
            d = 0.20 if (i + (e > 0)) % 2 else -0.14; x, y = X[i], Y[i]; b.stroke([(x, y + e * 0.40), (x + d * 0.5, y + e * 0.62), (x + d, y + e * 0.74)], 0.10, BLACK, 0.1); b.fill(smooth([(x + d - 0.12, y + e * 0.70), (x + d - 0.12, y + e * 0.90), (x + d + 0.14, y + e * 0.93), (x + d + 0.26, y + e * 0.80), (x + d + 0.10, y + e * 0.70)], 5), (TOMATO, TURQ, CREAM)[(i + (e > 0)) % 3], 0.05)
    for i in range(n):
        b.disc(X[i], Y[i], 0.47, (MUSTARD, ORANGE_)[i % 2], 0.075); b.stroke(oval(X[i], Y[i], 0.30, 0.34, 0, 12, 120, 240), 0.05, CREAM, 0.1)
    x, y = 9.85, 1.10; b.disc(x, y, 0.66, TOMATO, 0.085); [b.stroke(smooth([(x + 0.35, y + e * 0.50), (x + 0.75, y + e * 0.80), (x + 1.0, y + e * 0.62)], 8, False), 0.09, BLACK, 0.1) for e in (-1, 1)]; [b.disc(x + 1.0, y + e * 0.62, 0.09, MUSTARD, 0.04) for e in (-1, 1)]
    for e in (-1, 1):
        b.disc(x + 0.22, y + e * 0.28, 0.235, CREAM, 0.06); b.disc(x + 0.30, y + e * 0.25, 0.10, BLACK, 0)
    b.stroke(smooth([(x - 0.18, y - 0.30), (x - 0.30, y), (x - 0.18, y + 0.30)], 8, False), 0.08, BLACK, 0.1)


def tattoo(b):
    """The boiler has been to sea: a heart with an arrow, a swallow of a moth, an anchor (the belly of the boiler, 1.73 m along and 3.06 m round)."""
    b.fill([(-1, -1), (3, -1), (3, 5), (-1, 5)], TOMATO, 0); x = 0.865
    for e in (-1, 1):
        b.fill(smooth([(x + e * 0.05, 2.56), (x + e * 0.38, 2.86), (x + e * 0.66, 2.74), (x + e * 0.52, 2.50), (x + e * 0.62, 2.28), (x + e * 0.34, 2.24), (x + e * 0.06, 2.40)], 8), VIOLET_, 0.055); b.disc(x + e * 0.38, 2.62, 0.095, MUSTARD, 0.04); b.disc(x + e * 0.38, 2.62, 0.035, BLACK, 0)
        b.stroke(smooth([(x + e * 0.03, 2.72), (x + e * 0.12, 2.90), (x + e * 0.24, 2.92)], 8, False), 0.045, BLACK, 0.1)
    b.fill(smooth([(x, 2.78), (x + 0.10, 2.60), (x + 0.05, 2.22), (x - 0.05, 2.22), (x - 0.10, 2.60)], 8), CREAM, 0.05); [b.stroke([(x - 0.07, y), (x + 0.07, y)], 0.03, BLACK, 0) for y in (2.34, 2.44, 2.54)]
    b.stroke([(0.10, 1.18), (1.62, 1.92)], 0.13, BLACK, 0.1); b.stroke([(0.12, 1.19), (1.60, 1.91)], 0.06, MUSTARD, 0.1)
    t = np.linspace(0, 6.283, 48, endpoint=False); q = 0.50; b.fill(np.stack([x + 1.05 * q * np.sin(t) ** 3, 1.52 + q * (0.86 * np.cos(t) - 0.34 * np.cos(2 * t) - 0.12 * np.cos(3 * t) - 0.04 * np.cos(4 * t))], 1), CREAM, 0.07)
    b.stroke([(1.16, 1.70), (1.62, 1.92)], 0.13, BLACK, 0.1); b.stroke([(1.17, 1.70), (1.60, 1.91)], 0.06, MUSTARD, 0.1); b.fill([(1.50, 1.98), (1.72, 1.96), (1.60, 1.78)], MUSTARD, 0.05)
    for e in (-1, 1):
        b.disc(x + e * 0.17, 1.62, 0.115, W1, 0.045); b.disc(x + e * 0.17 + 0.03, 1.60, 0.05, BLACK, 0)
    b.stroke(smooth([(x - 0.15, 1.40), (x, 1.32), (x + 0.15, 1.40)], 8, False), 0.05, BLACK, 0.1)
    for w, c in ((0.21, BLACK), (0.115, TURQ)):
        b.stroke([(x, 0.92), (x, 0.24)], w, c, 0); b.stroke([(x - 0.22, 0.78), (x + 0.22, 0.78)], w, c, 0); b.stroke(oval(x, 0.56, 0.42, 0.36, 0, 20, 195, 345), w, c, 0)
    [b.fill([(x + e * 0.52, 0.62), (x + e * 0.27, 0.46), (x + e * 0.54, 0.34)], TURQ, 0.05) for e in (-1, 1)]; b.disc(x, 0.98, 0.10, TOMATO, 0.055); [star(b, u, v, 0.085, CREAM, 5, 0.03) for u, v in ((0.22, 2.10), (1.50, 2.14), (0.20, 0.92), (1.52, 0.98))]


ORANGE_, VIOLET_ = "#ff8a2a", "#8a5cf0"
EXTRA = [("tattoo", (1.73, 3.06, tattoo, TOMATO), ("murals_low", 1668, 5, 280, 495)), ("tongue", (11.0, 2.2, tongue, NAVY), ("murals_low", 150, 331, 1500, 176))]
WRAPS = {"carpet": carpet, "harlequin": harlequin, "hexes": hexes, "tin": tin, "moths": moths, "tent": tent, "bricks": bricks}
