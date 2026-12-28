"""build_floor10_pics - the pictures of floor 10: posters, a drum's face, a clock, stickers, labels, chalk. All our own, no letters, no digits.
f(b, w, h[, q]): b a canvas of w x h cells, y up."""
import math

import numpy as np

from pitkit_paint import BLACK, R, frame, hand, heart, oval, pic, quad, smooth, sock

GRAB, WEAK, MINT, PINK, ORANGE, GOLD, VIOLET, SKYB, RED, NIGHT, PLUM, PAPER = "#ffd21e", "#ff3d94", "#7dffd0", "#ff5fae", "#ff9a3a", "#ffc23a", "#a070ff", "#5ac8ff", "#ff4a5a", "#15122c", "#3a1f56", "#fff4de"
FIVE = ("#ff5a4a", "#ffb42a", "#3ae08a", "#4aa8ff", "#c86aff")


def bg(b, w, h, c):
    b.fill(R(-1, -1, w + 1, h + 1), c, 0)


def bolt(b, x, y, s, c=GRAB, line=0.05, turn=0.0, flip=1):
    a = math.radians(turn); P = [(0.10, 1.0), (-0.42, -0.08), (-0.06, -0.02), (-0.22, -1.0), (0.44, 0.22), (0.06, 0.16), (0.36, 1.0)]; b.fill([(x + s * (flip * u * math.cos(a) - v * math.sin(a)), y + s * (flip * u * math.sin(a) + v * math.cos(a))) for u, v in P], c, line)


def star(b, x, y, r, c, line=0.04, n=5, k=0.45, turn=0.0):
    b.fill([(x + r * (1 if i % 2 == 0 else k) * math.sin(i * math.pi / n + turn), y + r * (1 if i % 2 == 0 else k) * math.cos(i * math.pi / n + turn)) for i in range(2 * n)], c, line)


def note(b, x, y, s, c=BLACK, line=0.0):
    b.stroke([(x + 0.16 * s, y), (x + 0.16 * s, y + s)], 0.09 * s, c, 0); b.fill(smooth([(x + 0.13 * s, y + s * 1.03), (x + 0.5 * s, y + 0.72 * s), (x + 0.42 * s, y + 0.40 * s), (x + 0.36 * s, y + 0.64 * s), (x + 0.16 * s, y + 0.72 * s)], 4), c, 0); b.disc(x, y, 0.20 * s, c, line, ry=0.15 * s, turn=20)


def worn(b, w, h, seed, c="#ffffff"):
    """Folds and a corner that was torn: it has been on the wall for years."""
    r = np.random.default_rng(seed); [b.dots(f, c, 0.022) for f in (lambda x, y: 0.5 * (np.abs(y - h / 2 - 0.01 * np.sin(9 * x)) < 0.012), lambda x, y: 0.5 * (np.abs(x - w / 2 - 0.01 * np.sin(7 * y)) < 0.012))]; [b.stroke([(x, y), (x + r.uniform(-0.1, 0.1), y + r.uniform(-0.1, 0.1))], 0.010, c, 0.4) for x, y in zip(r.uniform(0, w, 3), r.uniform(0, h, 3))]


# =============================================================================================== posters, 2 x 3
def _p_axe(b, w, h):
    """A guitar that is lightning."""
    bg(b, w, h, "#ff4a9a"); b.rays(1.0, 1.1, 18, 0.0, 9.0, "#ff7ab8", 3); b.dots(lambda x, y: np.clip(0.6 - y / 2.2, 0, 0.7), "#b01a6a", 0.075); bolt(b, 0.42, 2.25, 0.55, "#7de8ff", 0.05, 12); bolt(b, 1.62, 1.95, 0.50, "#7de8ff", 0.05, -14, -1)
    t = math.radians(68); d, n = np.array([math.cos(t), math.sin(t)]), np.array([-math.sin(t), math.cos(t)]); o = np.array([0.72, 0.62]); P = lambda u, v: o + d * u + n * v                                          # noqa: E731
    b.fill([P(0.4, 0.075), P(1.86, 0.06), P(1.86, -0.06), P(0.4, -0.075)], "#ffb45a", 0.045); [b.stroke([P(u, 0.07), P(u, -0.07)], 0.022, BLACK, 0) for u in np.arange(0.75, 1.85, 0.15)]; b.fill([P(1.82, 0.09), P(1.92, 0.20), P(2.24, 0.14), P(2.20, -0.10), P(1.84, -0.10)], PAPER, 0.045)
    b.fill(smooth([P(-0.42, 0), P(-0.38, 0.40), P(-0.02, 0.44), P(0.14, 0.30), P(0.40, 0.46), P(0.62, 0.34), P(0.46, 0.14), P(0.46, -0.12), P(0.66, -0.36), P(0.38, -0.40), P(0.14, -0.28), P(-0.04, -0.46), P(-0.40, -0.36)], 5), GRAB, 0.06, shade=("#ff8a1a", -90, 0.45, 0.06)); b.disc(*P(0.12, 0), 0.15, BLACK, 0); b.eye(*P(0.12, 0), 0.12, WEAK, (0.2, 0.3), line=0.02); b.fill([P(-0.26, 0.14), P(-0.20, 0.14), P(-0.20, -0.14), P(-0.26, -0.14)], PAPER, 0.03); [b.stroke([P(-0.22, v), P(1.86, v)], 0.010, PAPER, 0) for v in (-0.03, 0.0, 0.03)]


def _p_sun(b, w, h):
    """The sun on tour."""
    bg(b, w, h, "#ffb42a"); b.fill(R(-1, -1, w + 1, 0.95), "#ff6a5a", 0); b.rays(1.0, 1.72, 22, 0.8, 9.0, "#ffd86a", 5); b.disc(1.0, 1.72, 0.70, "#fff07a", 0.06, shade=("#ff9a2a", -80, 0.45, 0.07)); [b.fill(smooth([(1 + s * 0.06, 1.88), (1 + s * 0.52, 1.92), (1 + s * 0.50, 1.62), (1 + s * 0.26, 1.54), (1 + s * 0.10, 1.66)], 4), BLACK, 0) for s in (-1, 1)]; b.stroke([(0.90, 1.86), (1.10, 1.86)], 0.06, BLACK, 0); [b.stroke([(1 + s * 0.20, 1.84), (1 + s * 0.34, 1.68)], 0.035, "#8ad8ff", 0) for s in (-1, 1)]; b.fill(smooth([(0.66, 1.42), (1.0, 1.34), (1.34, 1.42), (1.0, 1.14)], 5), WEAK, 0.045)
    for i, c in enumerate(("#ff8a6a", "#e8467a", "#a83a8a")):
        y = 0.78 - 0.30 * i; b.fill(np.concatenate([[(x, y + 0.09 * math.sin(4.2 * x + 1.7 * i)) for x in np.linspace(-0.1, 2.1, 30)], [(2.2, -0.2), (-0.2, -0.2)]]), c, 0.04)
    b.stroke(smooth([(0.30, 0.10), (0.36, 0.7), (0.30, 1.2)], 5, False), [0.11, 0.06], "#5a2a4a", 0.1); [b.fill(smooth([(0.30, 1.2), (0.30 + 0.30 * math.cos(a), 1.2 + 0.34 * math.sin(a) + 0.08), (0.30 + 0.55 * math.cos(a), 1.2 + 0.40 * math.sin(a) - 0.10), (0.30 + 0.28 * math.cos(a), 1.2 + 0.22 * math.sin(a))], 4), "#1f9a78", 0.035) for a in (0.2, 0.9, 1.7, 2.5, 3.2)]


def _p_moon(b, w, h):
    """The moon tries a record."""
    bg(b, w, h, "#2a3aa8"); b.dots(lambda x, y: np.clip((y - 0.6) / 2.6, 0, 0.75), "#18206a", 0.08); r = np.random.default_rng(8); [star(b, x, y, q, "#fff6c8", 0, 4, 0.3) for x, y, q in zip(r.uniform(0, 2, 26), r.uniform(0.4, 3, 26), r.uniform(0.02, 0.075, 26))]
    b.fill(np.concatenate([oval(0.92, 1.72, 0.80, 0.80, 0, 40, 40, 320), oval(1.26, 1.72, 0.62, 0.60, 0, 30, 310, 50)[:]]), "#ffe9a0", 0.06, shade=("#ffb04a", 200, 0.4, 0.06)); b.disc(0.44, 1.98, 0.06, BLACK, 0); b.stroke(oval(0.44, 2.02, 0.13, 0.11, 0, 12, 40, 150), 0.035, BLACK, 0); b.stroke(oval(0.50, 1.44, 0.16, 0.12, 0, 12, 200, 320), 0.035, BLACK, 0); b.disc(0.34, 1.62, 0.07, "#ff9a7a", 0); b.disc(1.34, 1.60, 0.40, "#241a4a", 0.045); [b.stroke(oval(1.34, 1.60, q, q, 0, 40, 0, 360), 0.010, "#5a4a9a", 0) for q in (0.34, 0.28, 0.22)]; b.disc(1.34, 1.60, 0.14, WEAK, 0.025); b.disc(1.34, 1.60, 0.03, BLACK, 0)
    for i in range(9):
        x = -0.05 + 0.26 * i; t = r.uniform(0.22, 0.62); b.fill(R(x, -0.1, x + 0.24, t), "#141a4e", 0); [b.fill(R(x + 0.05 + 0.09 * j, q, x + 0.10 + 0.09 * j, q + 0.06), "#ffc45a", 0) for j in range(2) for q in np.arange(0.08, t - 0.08, 0.13) if r.random() < 0.6]


def _p_fish(b, w, h):
    """She sings where no light goes; she brought her own."""
    bg(b, w, h, "#0f8a8a"); b.dots(lambda x, y: np.clip(0.85 - y / 2.6, 0, 0.8), "#0a4a5e", 0.08); b.rays(1.42, 2.36, 16, 0.24, 9.0, "#18a89c", 4); b.stroke(smooth([(0.62, 1.86), (0.76, 2.46), (1.18, 2.66), (1.40, 2.42)], 6, False), 0.05, BLACK, 0); b.disc(1.42, 2.34, 0.15, "#fff6b0", 0.045)
    b.fill(smooth([(0.10, 1.28), (0.34, 1.82), (0.92, 1.96), (1.50, 1.66), (1.62, 1.18), (1.30, 0.72), (0.70, 0.60), (0.24, 0.84)], 6), "#ff7a4a", 0.06, shade=("#c83a5a", -90, 0.5, 0.06)); b.fill(smooth([(0.62, 1.12), (1.58, 1.30), (1.48, 0.90), (1.04, 0.72), (0.70, 0.86)], 5), "#3a0f3a", 0.05); [b.fill([(0.74 + 0.15 * i, 1.14 + 0.025 * i), (0.88 + 0.15 * i, 1.16 + 0.025 * i), (0.80 + 0.15 * i, 0.98 + 0.02 * i)], PAPER, 0.025) for i in range(5)]; [b.fill([(0.80 + 0.14 * i, 0.82 - 0.02 * abs(i - 1.5)), (0.93 + 0.14 * i, 0.82 - 0.02 * abs(i - 1.5)), (0.87 + 0.14 * i, 0.95)], PAPER, 0.025) for i in range(4)]
    b.eye(0.80, 1.56, 0.19, GRAB, (0.5, 0.2), 0.25, lidc="#c83a5a"); b.fill(smooth([(0.14, 1.3), (-0.2, 1.7), (-0.24, 0.9)], 4), "#ffb42a", 0.05); b.fill(smooth([(0.60, 0.98), (0.40, 0.56), (0.74, 0.62)], 4), "#ffb42a", 0.045); b.stroke([(1.80, -0.1), (1.72, 0.72)], 0.07, "#c8d8ff", 0); b.disc(1.70, 0.86, 0.15, "#c8d8ff", 0.045); [b.disc(x, y, q, "#7ae0d0", 0.02) for x, y, q in ((0.3, 2.3, 0.06), (0.2, 2.6, 0.09), (1.8, 1.9, 0.05))]


def _p_record(b, w, h):
    """A record that looks back."""
    bg(b, w, h, "#ff8a3a"); b.rays(1.0, 1.55, 24, 0.9, 9.0, "#ffab5a", 9); b.disc(1.0, 1.55, 0.86, "#2a1a4a", 0.05); [b.stroke(oval(1.0, 1.55, q, q, 0, 60, 0, 360), 0.014, "#6a4aa8", 0) for q in (0.78, 0.70, 0.62, 0.54, 0.46)]; [b.fill([(1 + 0.42 * math.cos(a), 1.55 + 0.42 * math.sin(a)), (1 + 0.80 * math.cos(a - 0.12), 1.55 + 0.80 * math.sin(a - 0.12)), (1 + 0.80 * math.cos(a + 0.12), 1.55 + 0.80 * math.sin(a + 0.12))], "#8a6ad8", 0) for a in (0.8, 3.94)]; b.disc(1.0, 1.55, 0.36, "#7dffd0", 0.045); b.eye(1.0, 1.55, 0.24, WEAK, (-0.3, 0.2), 0.12, lidc="#3ab898")
    hand(b, 0.42, 0.42, 0.34, -20, 1, cuff="#5a3ab8"); hand(b, 1.58, 0.42, 0.34, 20, -1, cuff="#5a3ab8"); [note(b, x, y, 0.30, BLACK) for x, y in ((0.20, 2.52), (1.60, 2.56))]


def _p_horns(b, w, h):
    """The hand one holds up."""
    bg(b, w, h, "#e83a4a"); b.rays(1.0, 1.2, 20, 0.0, 9.0, "#ff5f5a", 2); S = "#ffd8a8"; K = ("#e8925a", -30, 0.35, 0.06)
    b.fill(R(0.62, -0.2, 1.38, 0.62), "#2a2a6a", 0.06); [b.fill([(0.66 + 0.18 * i, 0.44), (0.75 + 0.18 * i, 0.58), (0.84 + 0.18 * i, 0.44)], GRAB, 0.02) for i in range(4)]; b.fill(smooth([(0.54, 0.62), (0.48, 1.2), (0.62, 1.62), (1.38, 1.62), (1.52, 1.2), (1.44, 0.62)], 5), S, 0.06, shade=K)
    for x, t, e in ((0.60, 2.58, -0.06), (1.40, 2.42, 0.10)):
        b.fill(smooth([(x - 0.13, 1.40), (x - 0.13 + e, t - 0.1), (x + e, t), (x + 0.13 + e, t - 0.1), (x + 0.13, 1.40)], 5), S, 0.06, shade=K)
    [b.fill(smooth([(x - 0.13, 1.22), (x - 0.13, 1.66), (x, 1.74), (x + 0.13, 1.66), (x + 0.13, 1.22), (x, 1.14)], 5), S, 0.055, shade=K) for x in (0.87, 1.14)]; b.fill(smooth([(0.46, 0.98), (0.62, 1.22), (1.14, 1.32), (1.24, 1.16), (1.10, 1.04), (0.74, 0.92)], 5), S, 0.055, shade=K); [b.disc(x, 1.42, 0.05, GOLD, 0.02) for x in (0.87, 1.14)]; star(b, 0.24, 2.60, 0.16, GRAB, 0.04); star(b, 1.76, 2.72, 0.12, GRAB, 0.035); star(b, 1.72, 0.9, 0.14, GRAB, 0.035); star(b, 0.22, 1.2, 0.11, GRAB, 0.03)


def _p_cat(b, w, h):
    """The neighbor's cat hits things."""
    bg(b, w, h, "#ffe2a0"); b.dots(lambda x, y: np.clip(0.7 - np.hypot(x - 1, y - 1.7) / 1.5, 0, 0.6), "#ffb86a", 0.09); C = "#3a2a6a"
    [b.stroke([(1 + s * 0.3, 1.1), (1 + s * 0.72, 1.75), (1 + s * 0.84, 2.5)], [0.17, 0.13, 0.10], C, 0) or b.stroke([(1 + s * 0.84, 2.42), (1 + s * 0.52, 2.86)], 0.05, "#c87a3a", 0) or b.disc(1 + s * 0.84, 2.46, 0.10, PAPER, 0.03) for s in (-1, 1)]
    b.fill(smooth([(0.42, 1.55), (0.36, 2.28), (0.60, 2.06), (1.0, 2.12), (1.40, 2.06), (1.64, 2.28), (1.58, 1.55), (1.0, 1.24)], 3), C, 0.05); [b.eye(1 + s * 0.27, 1.76, 0.155, "#7dffb0", (0, -0.3), 0.0, slit=True, line=0.025) for s in (-1, 1)]; b.fill([(0.94, 1.56), (1.06, 1.56), (1.0, 1.49)], WEAK, 0.015); b.stroke([(0.86, 1.42), (1.0, 1.47), (1.14, 1.42)], 0.03, WEAK, 0); [b.stroke([(1 + s * 0.14, 1.50 + q), (1 + s * 0.70, 1.52 + 2.2 * q)], 0.014, PAPER, 0) for s in (-1, 1) for q in (-0.03, 0.03)]
    b.disc(1.0, 0.58, 0.62, "#ff4a5a", 0.06); b.disc(1.0, 0.58, 0.52, PAPER, 0.04); [b.fill(oval(1 + x, 0.52 + y, q, q * 1.15), C, 0) for x, y, q in ((0, -0.06, 0.16), (-0.20, 0.16, 0.075), (-0.07, 0.25, 0.075), (0.07, 0.25, 0.075), (0.20, 0.16, 0.075))]; [b.stroke([(1 + 0.70 * math.cos(a), 0.58 + 0.66 * math.sin(a)), (1 + 0.86 * math.cos(a), 0.58 + 0.80 * math.sin(a))], 0.05, WEAK, 0) for a in (0.1, 0.45, 2.7, 3.05)]


def _p_box(b, w, h):
    """A radio goes for a walk."""
    bg(b, w, h, "#7a4ad8"); b.rays(1.0, 1.6, 18, 0.0, 9.0, "#8f62ea", 7); b.fill(R(-1, -1, w + 1, 0.5), "#4a2aa0", 0.05); [b.stroke(smooth(q, 5, False), 0.12, "#ffd21e", 0) for q in ([(0.66, 1.1), (0.52, 0.76), (0.62, 0.40)], [(1.30, 1.1), (1.62, 0.86), (1.50, 0.52)])]; [b.fill(smooth([(x - 0.10, y), (x - 0.08, y + 0.17), (x + 0.10, y + 0.16), (x + 0.32, y + 0.04), (x + 0.30, y - 0.04), (x - 0.10, y - 0.04)], 3), WEAK, 0.045) for x, y in ((0.60, 0.30), (1.46, 0.42))]
    b.stroke(smooth([(0.42, 1.9), (0.5, 2.3), (1.5, 2.3), (1.58, 1.9)], 4, False), 0.10, BLACK, 0); b.fill(quad(0.16, 1.02, 1.84, 1.96, b.R, 0.02), "#ff8a4a", 0.06, shade=("#d84a4a", -90, 0.4, 0.06)); [b.disc(1 + s * 0.50, 1.42, 0.29, "#2a1a4a", 0.045) or b.disc(1 + s * 0.50, 1.42, 0.19, "#5ac8ff", 0.03) or b.disc(1 + s * 0.50, 1.42, 0.07, "#2a1a4a", 0) for s in (-1, 1)]; b.fill(R(0.84, 1.24, 1.16, 1.46), PAPER, 0.03); [b.disc(1 + s * 0.08, 1.35, 0.035, BLACK, 0) for s in (-1, 1)]; [b.disc(0.40 + 0.17 * i, 1.83, 0.05, FIVE[i % 5], 0.02) for i in range(8)]; b.stroke([(1.5, 1.96), (1.74, 2.6)], 0.03, "#e8f0ff", 0); [note(b, x, y, 0.28, "#ffe14a") for x, y in ((0.16, 2.36), (0.46, 2.66))]


POST = (_p_axe, _p_sun, _p_moon, _p_fish, _p_record, _p_horns, _p_cat, _p_box)


@pic("post10")
def _post10(b, w, h, q):
    POST[q](b, w, h); worn(b, w, h, 40 + q); frame(b, w, h, 0.045, PAPER); [b.fill([(x - 0.17 * s, y - 0.05), (x - 0.13 * s, y + 0.07 * t), (x + 0.10 * s, y + 0.10), (x + 0.12 * s, y - 0.04 * t)], "#e8dca0", 0) for x, y, s, t in ((0.12, h - 0.10, 1, 1), (w - 0.12, h - 0.10, -1, 1))]


# =============================================================================================== faces of things
@pic("kick10")
def _kick10(b, w, h):
    """The front skin of the bass drum: the sign of the band, a heart with a bolt in it and five rays. 2 x 2, round."""
    bg(b, w, h, PAPER); b.disc(1, 1, 0.985, "#ffe6b8", 0.0); [b.fill([(1 + 0.42 * math.cos(a - 0.20), 1 + 0.42 * math.sin(a - 0.20)), (1 + 0.90 * math.cos(a - 0.13), 1 + 0.90 * math.sin(a - 0.13)), (1 + 0.90 * math.cos(a + 0.13), 1 + 0.90 * math.sin(a + 0.13)), (1 + 0.42 * math.cos(a + 0.20), 1 + 0.42 * math.sin(a + 0.20))], c, 0.03) for a, c in zip(np.arange(5) * 2 * math.pi / 5 + math.pi / 2, FIVE)]
    b.stroke(oval(1, 1, 0.95, 0.95, 0, 70, 0, 360), 0.035, BLACK, 0.1); heart(b, 1.0, 0.98, 0.52, WEAK, 0.05); bolt(b, 1.0, 0.98, 0.42, GRAB, 0.045, 8); b.stroke(oval(0.72, 1.20, 0.12, 0.10, 30, 10, 90, 180), 0.04, PAPER, 0); r = np.random.default_rng(4); [b.stroke([(x, y), (x + r.uniform(-0.1, 0.1), y + r.uniform(-0.1, 0.1))], 0.010, "#c8a080", 0.3) for x, y in r.uniform(0.3, 1.7, (14, 2))]


@pic("clock10")
def _clock10(b, w, h):
    """A kitchen clock at five to ten; the ten is red. 1 x 1."""
    bg(b, w, h, PAPER); b.disc(0.5, 0.5, 0.49, "#fff8e8", 0.02)
    for i in range(12):
        a = math.radians(90 - 30 * i); t = i == 10; b.stroke([(0.5 + 0.44 * math.cos(a), 0.5 + 0.44 * math.sin(a)), (0.5 + (0.30 if t else 0.36) * math.cos(a), 0.5 + (0.30 if t else 0.36) * math.sin(a))], 0.065 if t else 0.035, RED if t else BLACK, 0)
    for deg, L, q in ((90 + 30 * 1, 0.40, 0.035), (90 + 63, 0.27, 0.055)):
        a = math.radians(deg); b.stroke([(0.5, 0.5), (0.5 + L * math.cos(a), 0.5 + L * math.sin(a))], q, BLACK, 0)
    b.disc(0.5, 0.5, 0.05, WEAK, 0.02)


@pic("switch10")
def _switch10(b, w, h):
    """The little box on the wall: so friendly. 1 x 1."""
    bg(b, w, h, "#f4f0ff"); b.disc(0.5, 0.50, 0.37, "#d8d0f4", 0.03); b.disc(0.5, 0.50, 0.29, "#1a2a4a", 0.02); [b.stroke(oval(0.5 + s * 0.11, 0.53, 0.055, 0.05, 0, 10, 20, 160), 0.035, "#8affd0", 0) for s in (-1, 1)]; b.stroke(oval(0.5, 0.48, 0.12, 0.10, 0, 12, 210, 330), 0.03, "#8affd0", 0); b.fill(R(0.40, 0.045, 0.60, 0.10), "#8affa8", 0.012)


@pic("fish10")
def _fish10(b, w, h):
    """The tank through its glass, 3 x 2."""
    bg(b, w, h, "#28b8cc"); b.dots(lambda x, y: np.clip(1.05 - y / 1.7, 0, 0.85), "#0f6a94", 0.075); [b.fill([(x, 2.1), (x + 0.22, 2.1), (x + 0.75, -0.1), (x + 0.25, -0.1)], "#4ad0dc", 0) for x in (0.1, 1.2, 2.1)]
    b.fill(np.concatenate([[(x, 0.30 + 0.05 * math.sin(5 * x)) for x in np.linspace(-0.1, 3.1, 30)], [(3.2, -0.2), (-0.2, -0.2)]]), "#ff7ab8", 0.04); r = np.random.default_rng(3); [b.disc(x, y, 0.035, c, 0.012) for x, y, c in zip(r.uniform(0, 3, 40), r.uniform(0.02, 0.26, 40), [("#ffb0d8", "#ff5a9a", "#ffe0f0")[i % 3] for i in range(40)])]
    b.fill([(0.30, 0.26), (0.30, 0.95), (0.40, 0.95), (0.40, 0.86), (0.50, 0.86), (0.50, 0.95), (0.60, 0.95), (0.60, 0.70), (0.82, 0.70), (0.82, 1.14), (0.90, 1.14), (0.90, 1.05), (1.0, 1.05), (1.0, 1.14), (1.08, 1.14), (1.08, 0.26)], "#c890f0", 0.045, shade=("#7a4ab8", 0, 0.5, 0.05)); b.fill(smooth([(0.62, 0.24), (0.62, 0.46), (0.71, 0.56), (0.80, 0.46), (0.80, 0.24)], 3), "#3a1a5a", 0.03); [b.fill(R(x, y, x + 0.08, y + 0.12), "#ffe08a", 0.02) for x, y in ((0.41, 0.62), (0.91, 0.78))]
    for x, t, c in ((1.55, 1.35, "#2ad07a"), (1.75, 1.05, "#8ae04a"), (2.62, 1.50, "#2ad07a"), (2.82, 1.1, "#8ae04a"), (0.12, 1.2, "#2ad07a")):
        b.stroke(smooth([(x, 0.2), (x + 0.10, 0.2 + 0.33 * t), (x - 0.08, 0.2 + 0.66 * t), (x + 0.06, t)], 6, False), [0.10, 0.12, 0.09, 0.02], "#0f5a4a", 0.1); b.stroke(smooth([(x, 0.2), (x + 0.10, 0.2 + 0.33 * t), (x - 0.08, 0.2 + 0.66 * t), (x + 0.06, t)], 6, False), [0.06, 0.08, 0.05, 0.01], c, 0.1)
    for x, y, s, c, d in ((1.45, 1.50, 0.26, "#ff8a2a", 1), (2.20, 0.95, 0.20, "#ffe14a", -1), (0.55, 1.55, 0.15, "#ff5fae", 1), (2.45, 1.70, 0.13, "#ff5fae", 1)):
        b.fill([(x - d * 0.85 * s, y), (x - d * 1.6 * s, y + 0.6 * s), (x - d * 1.4 * s, y), (x - d * 1.6 * s, y - 0.6 * s)], c, 0.03); b.fill(smooth([(x + d * s, y), (x + d * 0.3 * s, y + 0.62 * s), (x - d * 0.95 * s, y + 0.1 * s), (x - d * 0.95 * s, y - 0.1 * s), (x + d * 0.3 * s, y - 0.62 * s)], 5), c, 0.035); b.disc(x + d * 0.5 * s, y + 0.14 * s, 0.17 * s, PAPER, 0.014); b.disc(x + d * 0.56 * s, y + 0.14 * s, 0.08 * s, BLACK, 0)
    [b.disc(x, y, q, "#c8fbff", 0.018) for x, y, q in ((1.28, 0.7, 0.04), (1.31, 0.92, 0.055), (1.26, 1.18, 0.045), (1.30, 1.72, 0.06), (2.05, 1.5, 0.04))]; b.fill(R(-1, 1.86, 4, 3), "#b8fbff", 0.03)


@pic("pizza10")
def _pizza10(b, w, h):
    """What is left: five of eight. 2 x 2."""
    bg(b, w, h, "#e8b070"); b.dots(lambda x, y: np.clip(0.62 - np.hypot(x - 1.0, y - 1.0) / 1.7, 0, 0.5), "#b8703a", 0.06); r = np.random.default_rng(6)
    for i in range(8):
        if i in (1, 2, 5):
            continue
        a0, a1 = math.radians(45 * i + 2), math.radians(45 * i + 43); o = np.array([1.0, 1.0]) + 0.03 * np.array([math.cos((a0 + a1) / 2), math.sin((a0 + a1) / 2)]); A = np.linspace(a0, a1, 9); b.fill(np.concatenate([[o], o + 0.90 * np.stack([np.cos(A), np.sin(A)], 1)]), "#d8803a", 0.04); b.fill(np.concatenate([[o], o + 0.78 * np.stack([np.cos(A), np.sin(A)], 1)]), "#ffd04a", 0.0)
        for q, v in ((0.62, 0.35), (0.60, 0.72), (0.36, 0.5)):
            t = a0 + (a1 - a0) * v; b.disc(*(o + q * np.array([math.cos(t), math.sin(t)])), 0.085, "#e8402e", 0.025)
        [b.fill(oval(*(o + q * np.array([math.cos(t), math.sin(t)])), 0.035, 0.018, r.uniform(0, 180)), "#2a9a4a", 0) for q, t in zip(r.uniform(0.3, 0.75, 4), r.uniform(a0 + 0.1, a1 - 0.1, 4))]
    [b.disc(x, y, q, "#c07a3a", 0) for x, y, q in zip(r.uniform(0.8, 1.2, 9), r.uniform(1.3, 1.8, 9), r.uniform(0.01, 0.03, 9))]


@pic("amp10")
def _amp10(b, w, h):
    """The cloth of the amplifier with the light behind it: two big eyes, a wide smile. 3 x 1."""
    bg(b, w, h, "#ffb43a"); b.dots(lambda x, y: np.clip(np.hypot((x - 1.5) / 1.7, (y - 0.5) / 0.75) - 0.35, 0, 0.85), "#d8602a", 0.045); [b.stroke([(x, -0.1), (x, 1.1)], 0.008, "#c8742a", 0) for x in np.arange(0.06, 3, 0.085)]; [b.stroke([(-0.1, y), (3.1, y)], 0.008, "#c8742a", 0) for y in np.arange(0.06, 1, 0.085)]
    for s in (-1, 1):
        x = 1.5 + s * 0.88; [b.disc(x, 0.5, q, c, 0.02) for q, c in ((0.40, "#8a3a4a"), (0.33, "#ffd88a"), (0.25, "#a84a4a"), (0.13, "#ffe8a8"))]
    b.stroke(smooth([(1.12, 0.46), (1.5, 0.30), (1.88, 0.46)], 8, False), 0.07, "#7a2a4a", 0); star(b, 1.5, 0.70, 0.15, "#fff4c8", 0.03); b.stroke([(0.0, 0.02), (3.0, 0.02)], 0.05, "#7a2a4a", 0); b.stroke([(0.0, 0.98), (3.0, 0.98)], 0.05, "#7a2a4a", 0)


@pic("keys10")
def _keys10(b, w, h):
    """6 x 1: white and black."""
    bg(b, w, h, "#fff8ec"); n = 28; q = w / n; [b.stroke([(i * q, -0.1), (i * q, 1.1)], 0.028, BLACK, 0) for i in range(n + 1)]; [b.fill(R((i + 0.70) * q, 0.40, (i + 1.30) * q, 1.1), "#2a1a3a", 0) for i in range(n - 1) if i % 7 not in (2, 6)]; b.stroke([(-0.1, 0.03), (w + 0.1, 0.03)], 0.07, "#d8c8e8", 0)


@pic("st10")
def _st10(b, w, h, q):
    """Stickers: a skull with headphones, a ghost with a trumpet, a comet with a road behind it, the pizza man."""
    if q == 0:
        b.disc(0.5, 0.5, 0.48, GRAB, 0.0); b.disc(0.5, 0.5, 0.44, "#5a2f9a", 0.02); b.fill(smooth([(0.26, 0.56), (0.32, 0.78), (0.5, 0.84), (0.68, 0.78), (0.74, 0.56), (0.62, 0.40), (0.60, 0.24), (0.40, 0.24), (0.38, 0.40)], 5), PAPER, 0.03); [b.disc(0.5 + s * 0.11, 0.55, 0.075, BLACK, 0) for s in (-1, 1)]; b.fill([(0.46, 0.42), (0.54, 0.42), (0.5, 0.48)], BLACK, 0); [b.stroke([(0.44 + 0.06 * i, 0.24), (0.44 + 0.06 * i, 0.34)], 0.018, BLACK, 0) for i in range(3)]; b.stroke(oval(0.5, 0.58, 0.29, 0.31, 0, 20, 0, 180), 0.05, WEAK, 0); [b.fill(quad(0.5 + s * 0.29 - 0.06, 0.44, 0.5 + s * 0.29 + 0.06, 0.66, b.R, 0.01), WEAK, 0.025) for s in (-1, 1)]
    elif q == 1:
        b.fill(quad(0.03, 0.03, 0.97, 0.97, b.R, 0.02), PAPER, 0); b.fill(quad(0.07, 0.07, 0.93, 0.93, b.R, 0.02), "#1f9a98", 0.02); b.fill(smooth([(0.22, 0.14), (0.24, 0.62), (0.42, 0.84), (0.60, 0.66), (0.62, 0.16), (0.52, 0.24), (0.42, 0.14), (0.32, 0.24)], 4), PAPER, 0.03); [b.disc(x, 0.62, 0.035, BLACK, 0) for x in (0.38, 0.50)]; b.stroke([(0.52, 0.50), (0.72, 0.52)], 0.05, GOLD, 0); b.fill([(0.70, 0.55), (0.88, 0.68), (0.88, 0.36), (0.70, 0.49)], GOLD, 0.025)
    elif q == 2:
        b.fill(quad(0.03, 0.05, 1.97, 0.95, b.R, 0.03), PAPER, 0); b.fill(quad(0.08, 0.10, 1.92, 0.90, b.R, 0.03), "#2a2f8a", 0.02); [b.fill([(0.10, 0.12 + 0.10 * i), (0.10, 0.22 + 0.10 * i), (1.30, 0.60 + 0.045 * i), (1.30, 0.555 + 0.045 * i)], FIVE[i], 0) for i in range(5)]; star(b, 1.42, 0.66, 0.24, GRAB, 0.03, turn=0.3); [star(b, x, y, 0.04, PAPER, 0) for x, y in ((0.3, 0.8), (0.7, 0.84), (1.8, 0.3), (1.2, 0.26))]
    else:
        bg(b, w, h, "#ffd8a0"); b.disc(1.0, 1.0, 0.82, RED, 0.04); b.disc(1.0, 1.0, 0.72, "#ffe8b8", 0.03); b.disc(1.0, 0.96, 0.40, "#ffcf9a", 0.04); b.fill(smooth([(0.62, 1.22), (0.50, 1.56), (0.80, 1.64), (1.0, 1.72), (1.24, 1.64), (1.50, 1.54), (1.38, 1.22)], 4), PAPER, 0.045); [b.disc(1 + s * 0.15, 1.06, 0.035, BLACK, 0) for s in (-1, 1)]; b.disc(1.0, 0.97, 0.075, "#ff8a7a", 0.03); [b.fill(smooth([(1.0, 0.88), (1 + s * 0.20, 0.92), (1 + s * 0.38, 0.84), (1 + s * 0.20, 0.78)], 4), "#3a2030", 0) for s in (-1, 1)]; b.stroke(oval(1.0, 0.84, 0.14, 0.12, 0, 10, 200, 340), 0.03, BLACK, 0); frame(b, w, h, 0.05, "#c87a3a")


@pic("photo10")
def _photo10(b, w, h, q):
    """Photos of the tour, 1 x 1 with a white rim: the van at night, five hands, the first crowd (three cats)."""
    bg(b, w, h, PAPER); K = b.mask(R(0.07, 0.16, 0.93, 0.93)); b.clip = K
    if q == 0:
        b.fill(R(0, 0, 1, 1), "#2a3a9a", 0); b.fill(R(0, 0, 1, 0.38), "#4a3a7a", 0); b.disc(0.78, 0.78, 0.08, "#fff0b0", 0); b.fill(smooth([(0.18, 0.30), (0.18, 0.62), (0.62, 0.64), (0.80, 0.46), (0.82, 0.30)], 3), ORANGE, 0.025); b.fill([(0.60, 0.48), (0.62, 0.60), (0.75, 0.47)], "#8ad8ff", 0.015); [b.fill(R(x, 0.48, x + 0.12, 0.58), "#8ad8ff", 0.015) for x in (0.24, 0.40)]; b.stroke([(0.18, 0.42), (0.80, 0.42)], 0.03, PAPER, 0); [b.disc(x, 0.30, 0.06, BLACK, 0) for x in (0.32, 0.68)]; b.fill([(0.82, 0.40), (1.1, 0.50), (1.1, 0.24)], "#ffe88a", 0)
    elif q == 1:
        b.fill(R(0, 0, 1, 1), WEAK, 0); b.rays(0.5, 0.55, 14, 0, 2, "#ff7ab8"); [hand(b, 0.5 + 0.22 * math.cos(a), 0.55 + 0.22 * math.sin(a), 0.13, math.degrees(a) + 90, 1, c=c, cuff=d, line=0.018) for a, c, d in zip(np.arange(5) * 1.2566 + 0.3, ("#f6b98a", "#8a5a3a", "#ffd8b0", "#c88a5a", "#e8a878"), FIVE)]
    else:
        b.fill(R(0, 0, 1, 1), "#1f8a8a", 0); [b.fill(smooth([(x - 0.13, 0.1), (x - 0.12, 0.52), (x - 0.10, 0.66), (x - 0.04, 0.58), (x + 0.04, 0.58), (x + 0.10, 0.66), (x + 0.12, 0.52), (x + 0.13, 0.1)], 2), c, 0.02) or [b.disc(x + s * 0.05, 0.47, 0.028, GRAB, 0.010) for s in (-1, 1)] for x, c in ((0.24, "#3a2a6a"), (0.52, "#ff9a4a"), (0.79, "#e8e0f0"))]
    b.clip = None


@pic("spines10")
def _spines10(b, w, h):
    """Records and books, their backs, 4 x 1."""
    bg(b, w, h, "#2a1a3a"); r = np.random.default_rng(12); x = 0.02
    while x < w - 0.05:
        t = r.uniform(0.07, 0.17); c = ("#ff5a6a", "#ffb42a", "#3ad0b0", "#5a8aff", "#c86aff", "#fff0dc", "#ff8ab8")[int(r.integers(0, 7))]; y = r.uniform(0.84, 0.98); b.fill(quad(x, -0.05, x + t, y, r, 0.006), c, 0.016); b.fill(R(x + 0.012, 0.16, x + t - 0.012, 0.22), "#2a1a3a", 0); k = int(r.integers(0, 3)); m = x + t / 2; (b.disc(m, 0.62, t * 0.26, "#2a1a3a", 0) if k == 0 else b.stroke([(m, 0.45), (m, 0.76)], t * 0.25, "#2a1a3a", 0) if k == 1 else star(b, m, 0.62, t * 0.32, "#2a1a3a", 0)); x += t + 0.006


@pic("dog10")
def _dog10(b, w, h):
    """A cat asleep, seen from the side of her face, 2 x 1: closed eyes, whiskers. (For the head of the big one.)"""
    [b.stroke(oval(1 + s * 0.45, 0.58, 0.20, 0.14, 0, 14, 200, 340), 0.055, BLACK, 0.1) for s in (-1, 1)]; b.fill([(0.90, 0.36), (1.10, 0.36), (1.0, 0.24)], WEAK, 0.03); b.stroke(smooth([(0.78, 0.18), (0.9, 0.10), (1.0, 0.22), (1.1, 0.10), (1.22, 0.18)], 5, False), 0.04, BLACK, 0.1)


@pic("rule10")
def _rule10(b, w, h):
    """The sign by the switch: at night (a moon) no note. No word needed."""
    b.fill(quad(0.03, 0.03, 0.97, 0.97, b.R, 0.015), PAPER, 0); b.fill(quad(0.07, 0.07, 0.93, 0.93, b.R, 0.015), "#2a3aa8", 0.02); b.fill(np.concatenate([oval(0.27, 0.70, 0.15, 0.15, 0, 24, 40, 320), oval(0.335, 0.70, 0.115, 0.115, 0, 18, 310, 50)]), "#ffe9a0", 0.02); [star(b, x, y, 0.035, PAPER, 0) for x, y in ((0.52, 0.82), (0.80, 0.80), (0.16, 0.46))]
    b.disc(0.60, 0.42, 0.27, PAPER, 0.02); note(b, 0.53, 0.32, 0.26); b.stroke(oval(0.60, 0.42, 0.25, 0.25, 0, 30, 0, 360), 0.055, RED, 0); b.stroke([(0.43, 0.25), (0.77, 0.59)], 0.055, RED, 0)


@pic("sun10")
def _sun10(b, w, h):
    """The street in the morning, 8 x 2: houses across the road, every window open, somebody already dances on a roof."""
    r = np.random.default_rng(31); x = -0.1; i = 0
    while x < w:
        t = r.uniform(0.85, 1.25); W = r.uniform(0.95, 1.35); c, d = (("#ff9a7a", "#c85a6a"), ("#ffd27a", "#d8904a"), ("#8ad8c8", "#3a9a9a"), ("#c8a0f0", "#7a5ab8"), ("#ff8ab0", "#b84a80"))[i % 5]; b.fill(R(x + 0.05, 0.12, x + W - 0.05, t), c, 0.03, shade=(d, 0, 0.35, 0.05)); b.fill([(x - 0.03, t), (x + W / 2, t + r.uniform(0.34, 0.5)), (x + W + 0.03, t)], d, 0.035); b.fill(R(x + W * 0.40, 0.12, x + W * 0.60, 0.50), "#6a3a5a", 0.02); [b.fill(R(x + W * a, y, x + W * (a + 0.17), y + 0.20), "#fff0a8", 0.022) for a in (0.15, 0.68) for y in (0.24, 0.62) if y + 0.24 < t]; b.fill(R(x + W * 0.70, t + 0.16, x + W * 0.79, t + 0.46), d, 0.025); x += W + r.uniform(0.05, 0.35); i += 1
    for x, s in ((1.55, 0.34), (3.4, 0.28), (5.2, 0.38), (7.1, 0.30)):
        b.stroke([(x, 0.1), (x, 0.4)], 0.07, "#6a3a4a", 0); b.fill(smooth([(x - s, 0.55), (x - 0.7 * s, 0.55 + s), (x, 0.60 + 1.35 * s), (x + 0.75 * s, 0.5 + s), (x + s, 0.5), (x, 0.36)], 5), "#3ab070", 0.035, shade=("#1f7a68", -60, 0.4, 0.05))
    b.fill(R(-1, -1, w + 1, 0.16), "#7ac86a", 0.03); [b.stroke([(q, 0.05), (q, 0.26)], 0.035, PAPER, 0) for q in np.arange(0.1, w, 0.16)]; b.stroke([(-0.1, 0.19), (w + 0.1, 0.19)], 0.03, PAPER, 0)


@pic("cloud10")
def _cloud10(b, w, h):
    """A morning cloud, 2 x 1."""
    [b.disc(x, y, q, "#fff0e0", 0) for x, y, q in ((0.34, 0.34, 0.20), (0.66, 0.50, 0.30), (1.08, 0.56, 0.36), (1.46, 0.42, 0.26), (1.72, 0.30, 0.14))]; b.fill(R(0.30, 0.14, 1.74, 0.36), "#fff0e0", 0); b.dots(lambda x, y: np.clip((0.52 - y) * 1.6, 0, 0.6) * (np.hypot(x - 1.0, (y - 0.3) * 2.2) < 0.78) * (y > 0.17), "#ffb0a8", 0.05)


# =============================================================================================== in the light of the room: chalk, signs, stains
@pic("ic10")
def _ic10(b, w, h, q):
    """The four pedals' signs, 2 x 2: teeth, a wave that opens, rings, slices."""
    if q == 0:
        P = [(0.12, 0.8), (0.40, 1.5), (0.52, 0.7), (0.80, 1.72), (0.98, 0.55), (1.22, 1.72), (1.42, 0.62), (1.62, 1.45), (1.88, 0.9)]; b.stroke(P, 0.30, BLACK, 0); b.stroke(P, 0.18, "#fff0dc", 0)
    elif q == 1:
        P = smooth([(0.14, 1.0), (0.38, 1.40), (0.70, 0.66), (1.04, 1.52), (1.40, 0.46), (1.68, 1.30)], 8, False); b.stroke(P, [0.18, 0.22, 0.27, 0.33, 0.38, 0.42], BLACK, 0); b.stroke(P, [0.08, 0.12, 0.16, 0.21, 0.26, 0.29], "#fff0dc", 0)
    elif q == 2:
        [b.stroke(oval(0.42, 1.0, r_, r_, 0, 40, -52, 52), t + 0.10, BLACK, 0) or b.stroke(oval(0.42, 1.0, r_, r_, 0, 40, -52, 52), t, "#fff0dc", 0) for r_, t in ((0.46, 0.17), (0.84, 0.14), (1.22, 0.10))]; b.disc(0.42, 1.0, 0.22, "#fff0dc", 0.055)
    else:
        [b.fill(R(0.14 + 0.36 * i, 1 - y, 0.36 + 0.36 * i, 1 + y), "#fff0dc", 0.055) for i, y in enumerate((0.35, 0.75, 0.90, 0.60, 0.30))]


@pic("chalk10")
def _chalk10(b, w, h, q):
    """What mice draw on a floor: an arrow, a star, a mouse, a cheese."""
    C = "#ffe89a"
    if q == 0:
        b.stroke(smooth([(0.3, 0.5), (0.8, 0.62), (1.4, 0.5)], 6, False), 0.10, C, 0.6); b.stroke([(1.15, 0.78), (1.62, 0.48), (1.10, 0.20)], 0.10, C, 0.6)
    elif q == 1:
        P = [(0.5 + 0.42 * math.sin(i * 4 * math.pi / 5), 0.5 + 0.42 * math.cos(i * 4 * math.pi / 5)) for i in range(6)]; b.stroke(P, 0.055, C, 0.6)
    elif q == 2:
        b.stroke(smooth([(0.2, 0.3), (0.3, 0.62), (0.62, 0.66), (0.84, 0.36), (0.5, 0.26)], 6), 0.045, C, 0.6); [b.stroke(oval(x, 0.70, 0.11, 0.11, 0, 16, 0, 360), 0.04, C, 0.5) for x in (0.30, 0.52)]; b.disc(0.70, 0.46, 0.03, C, 0); b.stroke(smooth([(0.2, 0.32), (0.08, 0.2), (0.16, 0.08), (0.36, 0.12)], 5, False), 0.035, C, 0.5)
    else:
        b.stroke([(0.14, 0.3), (0.86, 0.3), (0.86, 0.52), (0.14, 0.52), (0.14, 0.3)], 0.05, C, 0.5); b.stroke([(0.14, 0.52), (0.6, 0.82), (0.86, 0.52)], 0.05, C, 0.5); [b.stroke(oval(x, y, q_, q_, 0, 12, 0, 360), 0.03, C, 0.4) for x, y, q_ in ((0.34, 0.41, 0.05), (0.62, 0.40, 0.065), (0.6, 0.62, 0.05))]


@pic("stain10")
def _stain10(b, w, h, q):
    """The ring of a mug; a drop of paint; ink of a stamp that says heart."""
    if q == 0:
        b.stroke(oval(1, 1, 0.80, 0.78, 0, 60, 20, 350), [0.05, 0.12, 0.09, 0.13, 0.04], "#6a2a3a", 0.4); [b.disc(x, y, s, "#6a2a3a", 0) for x, y, s in ((1.86, 0.5, 0.05), (0.3, 0.2, 0.04))]
    elif q == 1:
        b.fill(smooth([(0.3, 0.8), (0.55, 1.3), (0.9, 1.35), (1.1, 1.8), (1.35, 1.25), (1.8, 1.1), (1.45, 0.75), (1.5, 0.3), (1.0, 0.5), (0.6, 0.2), (0.62, 0.6)], 5), "#ff5fae", 0); b.stroke([(0.8, 1.1), (1.05, 1.16)], 0.06, "#ffc0e0", 0)
    else:
        heart(b, 1.0, 1.0, 0.62, "#e8344a", 0.0); bolt(b, 1.0, 1.0, 0.5, "#fff0dc", 0.0, 8)


@pic("paw10")
def _paw10(b, w, h):
    [b.fill(oval(0.5 + x, 0.46 + y, r, r * 1.15), "#3a2a5a", 0) for x, y, r in ((0, -0.10, 0.19), (-0.26, 0.14, 0.09), (-0.09, 0.27, 0.09), (0.09, 0.27, 0.09), (0.26, 0.14, 0.09))]


@pic("sock10")
def _sock10(b, w, h, q):
    sock(b, 0.40, 0.5, 0.44, *((PINK, PAPER), ("#1fa79a", "#ffe08a"), ("#7a5bd0", "#ffb9d2"))[q % 3], 0, 0.045, True)


SCREEN = {**{"post10:%d" % i: ((i % 4) * 2, 3 * (i // 4), 2, 3) for i in range(8)}, "fish10": (0, 6, 3, 2), "kick10": (3, 6, 2, 2), "pizza10": (5, 6, 2, 2), "clock10": (7, 6, 1, 1), "switch10": (7, 7, 1, 1)}
CUT = {"amp10": (0, 0, 3, 1), "st10:0": (3, 0, 1, 1), "st10:1": (4, 0, 1, 1), "st10:2": (5, 0, 2, 1), "photo10:0": (7, 0, 1, 1), "keys10": (0, 1, 6, 1), "photo10:1": (6, 1, 1, 1), "photo10:2": (7, 1, 1, 1), "spines10": (0, 2, 4, 1), "dog10": (4, 2, 2, 1), "st10:3": (6, 2, 2, 2), "cloud10": (4, 3, 2, 1), "sock10:0": (0, 3, 1, 1), "sock10:1": (1, 3, 1, 1), "sock10:2": (2, 3, 1, 1), "sun10": (0, 4, 8, 2), "rule10": (3, 3, 1, 1), "rows": 6}
DECALS = {"ic10:0": (0, 0, 2, 2), "ic10:1": (2, 0, 2, 2), "ic10:2": (4, 0, 2, 2), "ic10:3": (6, 0, 2, 2), "chalk10:0": (0, 2, 2, 1), "chalk10:1": (2, 2, 1, 1), "chalk10:2": (3, 2, 1, 1), "chalk10:3": (4, 2, 1, 1), "paw10": (5, 2, 1, 1), "stain10:0": (0, 3, 2, 2), "stain10:1": (2, 3, 2, 2), "stain10:2": (4, 3, 2, 2), "rows": 5}
