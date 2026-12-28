"""The picture sheets of THE GREEN ROOM: what the dressing rooms, the crew's rooms and the moon wear. Same brush as THE PIT (speed-pit/pitkit_paint.py),
all shapes our own; faces and teeth, no words, numbers or logos. A picture is f(b, w, h[, q]): a canvas of w x h cells, y up.
python3 green_room_paint.py <out.png>: both sheets for the eye."""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "speed-pit"))
import coat_sticker_art as pics  # noqa: E402
from coat_ink import BLACK, BONE, oval, smooth  # noqa: E402
from coat_sticker_art import R, frame, pic  # noqa: E402

GOLD, HOT, SEA, PLUM, NAVY, RUST, PAPER, LIME, SKY = "#ffd24a", "#ff3d94", "#1fa79a", "#5a2f86", "#1d1a3c", "#c8482a", "#fff6e2", "#a8e83a", "#6ab8ff"


def grin(b, x, y, w, h, n=8, line=0.05, lip=None, turn=0.0, gums="#c8285a"):
    """A mouth full of teeth: a bean that turns up at both ends, a row above and a row below."""
    u = np.linspace(-1, 1, 21); T = lambda a, c: (x + w * a * math.cos(turn) - h * c * math.sin(turn), y + w * a * math.sin(turn) + h * c * math.cos(turn))     # noqa: E731
    top = [T(a, 0.55 * a * a + 0.10) for a in u]; low = [T(a, 0.55 * a * a + 0.10 - 1.0 * (1 - a * a) ** 0.7) for a in u]; b.fill(top + low[::-1], BLACK, line * 1.4 if not lip else line, ink=BLACK if not lip else lip); keep = b.clip; b.clip = b.mask(top + low[::-1]); b.disc(*T(0, -0.72), w * 0.42, gums, 0, ry=h * 0.30)
    b.teeth([T(a, 0.55 * a * a + 0.12) for a in u[::-1]], n, h * 0.42, BONE, 1, line * 0.55, False); b.teeth([T(a, 0.55 * a * a + 0.08 - 1.0 * (1 - a * a) ** 0.7) for a in u], max(3, n - 1), h * 0.34, BONE, 1, line * 0.55, False); b.clip = keep; b.stroke(top + low[::-1] + top[:1], line * 1.3, BLACK, 0.2)


def ground(b, w, h, c, d, step=0.08, tilt=1.0):
    b.fill(R(-1, -1, w + 1, h + 1), c, 0); b.dots(lambda x, y: np.clip((tilt * x / w + 1 - y / h - 0.75) / 1.2, 0, 0.85), d, step)


def scratches(b, w, h, n, seed, c=BLACK, lo=0.1, hi=0.5):
    r = np.random.default_rng(seed)
    for _ in range(n):
        x, y, a, q = r.uniform(0, w), r.uniform(0, h), r.uniform(-0.5, 0.5), r.uniform(lo, hi); b.stroke([(x, y), (x + q * math.cos(a), y + q * math.sin(a))], [0.022, 0.006], c, 0.4)


@pic("gr_moon")
def _moon(b, w, h):
    """The moon's cheek, 4 x 2, seen by both halves of the house: everybody's favorite liar. The crescent is cut out of it by the mesh."""
    ground(b, w, h, "#ffcf4a", "#f08a2a", 0.085, 0.4); b.dots(lambda x, y: np.clip((y - 1.25) / 1.4, 0, 0.55), "#fff0a8", 0.07)
    for x, y, r in ((0.42, 1.10, 0.20), (0.80, 0.72, 0.11), (3.62, 1.20, 0.17), (3.22, 0.62, 0.13), (0.30, 1.62, 0.09), (3.76, 1.70, 0.10), (2.0, 0.10, 0.12)):
        b.disc(x, y, r, "#e8a034", 0.035); b.stroke(oval(x + r * 0.08, y - r * 0.08, r * 0.72, None, 0, 14, 200, 340), 0.02, "#fff0a8", 0.2)
    for s, lid in ((-1, 0.34), (1, 0.18)):
        x = 2 + s * 0.62; b.eye(x, 0.92, 0.235, iris=HOT, look=(0.35, -0.1), lid=lid, lidc="#e8842a", line=0.045, turn=-14 * s); b.stroke([(x - 0.30, 1.16 + 0.05 * s), (x + 0.02, 1.27), (x + 0.30, 1.17 - 0.05 * s)], [0.05, 0.10, 0.04], BLACK, 0.2)
    b.fill(smooth([(1.92, 0.86), (2.10, 0.86), (2.22, 0.66), (2.06, 0.60), (1.90, 0.66)], 6), "#ffae3a", 0.04); grin(b, 2.0, 0.40, 0.86, 0.36, 11, 0.045); b.disc(1.06, 0.60, 0.13, "#ff7a5a", 0); b.disc(2.94, 0.60, 0.13, "#ff7a5a", 0)
    for i in range(9):                                                       # nails of the plywood
        b.disc(0.24 + 0.44 * i, 1.90 - 0.02 * (i % 2), 0.022, BLACK, 0)
    scratches(b, w, h, 26, 3, "#a8501a")


@pic("gr_faces")
def _faces(b, w, h):
    """The wall of spare faces, 4 x 2: twelve on hooks, one hook empty."""
    ground(b, w, h, "#d8785a", "#8a3a4a"); r = np.random.default_rng(5)
    looks = [("#ffe08a", 0, 0.1), ("#8ad8b0", 1, 0.4), (BONE, 2, 0.0), ("#ff8ab0", 3, 0.2), ("#8ab4ff", 1, 0.0), None, ("#ffb24a", 2, 0.5), ("#c8a0ff", 0, 0.3), (BONE, 3, 0.45), ("#ff6a4a", 1, 0.15), ("#b8f04a", 0, 0.0), ("#ffd0b0", 2, 0.25)]
    for i, q in enumerate(looks):
        x, y = 0.36 + 0.655 * (i % 6), 1.45 - 0.98 * (i // 6); b.stroke([(x, y + 0.44), (x, y + 0.52)], 0.05, BLACK, 0.1); b.disc(x, y + 0.50, 0.04, GOLD, 0.02)
        if q is None:
            b.stroke([(x - 0.03, y + 0.42), (x + 0.03, y + 0.36), (x - 0.02, y + 0.30)], 0.03, BLACK, 0.2); b.stroke(oval(x, y, 0.24, 0.33, 0, 30), 0.022, "#8a3a4a", 0.6); continue
        c, kind, lid = q; o = smooth([(x - 0.24, y + 0.30), (x, y + 0.40), (x + 0.24, y + 0.30), (x + 0.27, y - 0.04), (x + 0.11, y - 0.38), (x - 0.11, y - 0.38), (x - 0.27, y - 0.04)], 6); b.fill(o, c, 0.042, shade=(BLACK, -50, 0.35, 0.05))
        for s in (-1, 1):
            if kind == 0:
                b.fill(smooth([(x + s * 0.05, y + 0.08), (x + s * 0.13, y + 0.15), (x + s * 0.21, y + 0.10), (x + s * 0.13, y + 0.04)], 5), BLACK, 0)
            elif kind == 3:
                b.stroke([(x + s * 0.06, y + 0.15), (x + s * 0.20, y + 0.03)], 0.045, BLACK, 0.1); b.stroke([(x + s * 0.20, y + 0.15), (x + s * 0.06, y + 0.03)], 0.045, BLACK, 0.1)
            else:
                b.eye(x + s * 0.12, y + 0.09, 0.085, iris=(HOT, SEA, GOLD)[i % 3], look=(r.uniform(-0.6, 0.6), 0), lid=lid, lidc=c, line=0.024)
        if kind in (0, 2):
            grin(b, x, y - 0.15, 0.17, 0.12, 5, 0.024)
        elif kind == 1:
            b.stroke(oval(x, y - 0.26, 0.12, None, 0, 14, 30, 150), 0.045, BLACK, 0.2)
        else:
            b.disc(x, y - 0.18, 0.07, BLACK, 0, ry=0.10)
        if i % 3 == 0:
            b.disc(x, y - 0.03, 0.05, "#ff3f3f", 0.022)
    frame(b, w, h, 0.05)


@pic("gr_backdrop")
def _backdrop(b, w, h):
    """Painted scenery, 4 x 2: a castle that is too tired, on a hill under two suns. The canvas is patched."""
    b.fill(R(-1, -1, w + 1, h + 1), "#3a2f8a", 0); b.dots(lambda x, y: np.clip(1.1 - y / 1.5, 0, 0.95), "#ff6a8a", 0.075); b.rays(3.05, 1.35, 18, 0.34, 0.62, GOLD, 4, 0.5); b.disc(3.05, 1.35, 0.32, GOLD, 0.045); [b.stroke(oval(3.05 + s * 0.12, 1.40, 0.07, None, 0, 10, 200, 340), 0.03, BLACK, 0.1) for s in (-1, 1)]; b.stroke(oval(3.05, 1.28, 0.12, None, 0, 14, 200, 340), 0.035, BLACK, 0.1)
    b.fill(smooth([(-0.4, -0.2), (0.2, 0.55), (1.2, 0.72), (2.2, 0.42), (3.2, 0.62), (4.4, 0.30), (4.4, -0.4)], 8), "#2a8a6a", 0.045, shade=("#14503f", -70, 0.6, 0.07))
    for x, y0, y1, r in ((0.72, 0.5, 1.30, 0.17), (1.22, 0.55, 1.62, 0.24), (1.74, 0.45, 1.15, 0.16)):
        b.fill([(x - r, y0), (x + r, y0), (x + r * 0.94, y1), (x - r * 0.94, y1)], "#e8b0c8", 0.04, shade=("#8a4a8a", -40, 0.6, 0.06)); b.fill([(x - r * 1.35, y1), (x + r * 1.35, y1), (x + r * 0.10 + 0.06, y1 + 1.6 * r)], "#ff7a3a", 0.04)
    b.eye(1.13, 1.32, 0.07, iris=BLACK, lid=0.45, lidc="#e8b0c8", line=0.022); b.eye(1.32, 1.32, 0.07, iris=BLACK, lid=0.55, lidc="#e8b0c8", line=0.022); b.fill(oval(1.22, 0.86, 0.12, 0.20), BLACK, 0.03); b.teeth([(1.32, 1.04), (1.12, 1.04)], 3, 0.08, BONE, 1, 0.014, False)
    for x, y, r in ((0.35, 1.70, 0.16), (2.28, 1.72, 0.20), (3.70, 1.02, 0.14)):
        b.fill(smooth([(x - 1.5 * r, y), (x - 0.8 * r, y + 0.75 * r), (x, y + 0.5 * r), (x + 0.8 * r, y + 0.9 * r), (x + 1.6 * r, y), (x, y - 0.35 * r)], 6), PAPER, 0.035)
    for x, y, t in ((2.62, 0.72, 8), (3.55, 1.62, -12)):                     # patches
        c, s = math.cos(math.radians(t)), math.sin(math.radians(t)); q = [(x + a * c - e * s, y + a * s + e * c) for a, e in ((-0.17, -0.13), (0.17, -0.13), (0.17, 0.13), (-0.17, 0.13))]; b.fill(q, "#d8a867", 0.03)
        [b.stroke([(q[i][0] * (1 - u) + q[(i + 1) % 4][0] * u - 0.03, q[i][1] * (1 - u) + q[(i + 1) % 4][1] * u - 0.03), (q[i][0] * (1 - u) + q[(i + 1) % 4][0] * u + 0.03, q[i][1] * (1 - u) + q[(i + 1) % 4][1] * u + 0.03)], 0.018, BLACK, 0.1) for i in range(4) for u in (0.2, 0.5, 0.8)]
    frame(b, w, h, 0.05, "#8a5a34"); frame(b, w, h, 0.018)


@pic("gr_letters")
def _letters(b, w, h):
    """Pigeonholes stuffed with fan mail, 2 x 2; something lives in one of them."""
    b.fill(R(-1, -1, w + 1, h + 1), "#b8703a", 0); r = np.random.default_rng(12)
    for i in range(5):
        for j in range(5):
            x, y = 0.05 + 0.38 * i, 0.05 + 0.38 * j; b.fill(R(x + 0.02, y + 0.02, x + 0.36, y + 0.36), "#3a1f3a", 0.022)
            if (i, j) == (3, 2):
                [b.eye(x + 0.12 + 0.13 * k, y + 0.20, 0.055, iris=LIME, line=0.016) for k in (0, 1)]; b.teeth([(x + 0.30, y + 0.12), (x + 0.07, y + 0.12)], 4, 0.05, BONE, 1, 0.008); continue
            for k in range(int(r.integers(1, 5))):
                a = r.uniform(-0.25, 0.25); c = (PAPER, "#ffb9d2", "#ffe08a", "#b8e0ff", PAPER)[int(r.integers(0, 5))]; y1 = y + 0.05 + 0.055 * k; b.fill([(x + 0.04, y1), (x + 0.33, y1 + a * 0.12), (x + 0.33, y1 + 0.05 + a * 0.12), (x + 0.04, y1 + 0.05)], c, 0.014)
            if r.random() < 0.35:
                b.fill([(x + 0.08, y + 0.06), (x + 0.30, y + 0.10), (x + 0.26, y + 0.30), (x + 0.05, y + 0.27)], PAPER, 0.02); b.stroke([(x + 0.05, y + 0.27), (x + 0.18, y + 0.16), (x + 0.26, y + 0.30)], 0.016, BLACK, 0.1); b.disc(x + 0.18, y + 0.17, 0.035, HOT, 0.012)
    frame(b, w, h, 0.05)


@pic("gr_mirror")
def _mirror(b, w, h):
    """A dressing mirror, 2 x 2: whoever looks in, this one looks out, half made up."""
    b.fill(R(-1, -1, w + 1, h + 1), "#8ab8e0", 0); b.dots(lambda x, y: np.clip((x + 2 - y - 1.2) / 1.8, 0, 0.8), "#3a5aa8", 0.075); b.fill(smooth([(0.30, -0.3), (0.42, 0.42), (1.0, 0.60), (1.58, 0.42), (1.70, -0.3)], 6), "#a83a78", 0.05)
    b.fill(smooth([(0.46, 1.10), (0.62, 1.62), (1.0, 1.78), (1.38, 1.62), (1.54, 1.10), (1.32, 0.60), (1.0, 0.44), (0.68, 0.60)], 8), "#7ac85a", 0.055); keep = b.clip; b.clip = b.mask(smooth([(0.46, 1.10), (0.62, 1.62), (1.0, 1.78), (1.38, 1.62), (1.54, 1.10), (1.32, 0.60), (1.0, 0.44), (0.68, 0.60)], 8)); b.fill([(1.02, 0.2), (0.96, 0.8), (1.04, 1.2), (0.98, 2.0), (2.0, 2.0), (2.0, 0.2)], "#ffd0c0", 0.03); b.clip = keep
    b.eye(0.78, 1.20, 0.17, iris=GOLD, slit=True, line=0.035); b.eye(1.24, 1.20, 0.15, iris=SKY, lid=0.25, lidc="#6a4ad8", lash=5, line=0.03); b.disc(1.36, 0.92, 0.10, "#ff7a9a", 0); b.teeth([(1.0, 0.86), (0.66, 0.94)], 4, 0.14, BONE, 1, 0.02); b.stroke([(0.62, 0.96), (0.80, 0.86), (1.02, 0.82)], 0.04, BLACK, 0.2); b.fill(smooth([(1.02, 0.84), (1.14, 0.90), (1.34, 0.84), (1.18, 0.72)], 5), "#e8203a", 0.028)
    [b.stroke([(0.52 + 0.16 * i, 1.58 + 0.06 * (i % 2)), (0.44 + 0.18 * i, 1.90)], [0.09, 0.03], BLACK, 0.2) for i in range(4)]; b.fill(smooth([(1.02, 1.74), (1.40, 1.86), (1.72, 1.40), (1.60, 0.80), (1.50, 1.30), (1.30, 1.60)], 7), GOLD, 0.04)
    b.stroke([(0.12, 1.50), (0.44, 1.86)], [0.10, 0.03], "#e8f4ff", 0.1); b.stroke([(0.14, 1.26), (0.34, 1.48)], [0.05, 0.02], "#e8f4ff", 0.1); frame(b, w, h, 0.07, "#ffb23a"); frame(b, w, h, 0.03)


@pic("gr_boiler")
def _boiler(b, w, h):
    """The boiler's front, 2 x 2: it sings bass."""
    ground(b, w, h, "#c8402a", "#6a1a2a"); b.disc(1, 1.02, 0.84, "#e8602a", 0.06); [b.disc(1 + 0.75 * math.cos(a), 1.02 + 0.75 * math.sin(a), 0.035, BONE, 0.018) for a in np.arange(12) * math.pi / 6]
    [b.disc(1 + s * 0.34, 1.36, 0.20, BONE, 0.045) for s in (-1, 1)]; b.stroke([(0.66, 1.36), (0.76, 1.28)], 0.04, BLACK, 0.1); b.stroke([(1.34, 1.36), (1.22, 1.28)], 0.04, BLACK, 0.1); [b.stroke([(1 + s * 0.52, 1.64), (1 + s * 0.20, 1.56)], [0.05, 0.09], BLACK, 0.1) for s in (-1, 1)]
    o = smooth([(0.42, 0.98), (1.0, 1.08), (1.58, 0.98), (1.44, 0.46), (1.0, 0.32), (0.56, 0.46)], 7); b.fill(o, BLACK, 0.05); keep = b.clip; b.clip = b.mask(o); b.fill([(0.4, 0.2), (0.5, 0.62), (0.68, 0.46), (0.82, 0.78), (1.0, 0.50), (1.18, 0.82), (1.30, 0.48), (1.50, 0.66), (1.6, 0.2)], "#ff9a1a", 0); b.fill([(0.5, 0.2), (0.66, 0.40), (0.84, 0.54), (1.0, 0.34), (1.16, 0.56), (1.36, 0.36), (1.5, 0.2)], "#fff07a", 0); b.teeth([(1.62, 1.0), (1.0, 1.10), (0.38, 1.0)], 7, 0.20, BONE, 1, 0.022, False); b.clip = keep; b.stroke(np.concatenate([o, o[:1]]), 0.06, BLACK, 0.2); scratches(b, w, h, 14, 8); frame(b, w, h, 0.05)


@pic("gr_ear")
def _ear(b, w, h):
    """What the prompter whispers into, 2 x 2."""
    ground(b, w, h, "#5a7a2a", "#2a4a2a"); o = smooth([(0.62, 0.30), (0.42, 0.90), (0.34, 1.40), (0.70, 1.82), (1.24, 1.80), (1.62, 1.40), (1.58, 0.98), (1.24, 0.66), (1.12, 0.26), (0.86, 0.12)], 8); b.fill(o, "#ffa88a", 0.07, shade=("#c8506a", -50, 0.6, 0.08))
    b.stroke(smooth([(0.62, 0.78), (0.58, 1.34), (0.88, 1.60), (1.24, 1.54), (1.38, 1.20), (1.14, 0.92), (1.02, 0.60)], 8, False), 0.09, "#a83a5a", 0.2); b.fill(smooth([(0.80, 0.92), (0.84, 1.24), (1.10, 1.26), (1.06, 0.96)], 6), "#4a1a3a", 0.05); [b.stroke([(0.90 + 0.06 * i, 1.10), (0.70 + 0.10 * i, 1.0 - 0.12 * (i % 2))], [0.03, 0.01], BLACK, 0.3) for i in range(5)]; b.disc(0.86, 0.26, 0.13, GOLD, 0.04); b.stroke(oval(0.86, 0.26, 0.06, None, 0, 12, 20, 160), 0.02, PAPER, 0.1); frame(b, w, h, 0.05)


@pic("gr_bill")
def _showbill(b, w, h, q):
    """Four nights at this house, 1 x 2: a dancer with six legs, a cactus that sings, a magician sawn in half, an octopus that conducts."""
    c, d = (("#ff5a8a", "#8a1f5a"), ("#2fb8a0", "#12605a"), ("#ffb83a", "#c8502a"), ("#6a5ae0", "#2f2a80"))[q % 4]; ground(b, w, h, c, d); b.rays(0.5, 1.1, 14, 0.1, 1.6, (PAPER, "#ffe08a", PAPER, "#ff8ac8")[q % 4], q, 0.35); b.fill(smooth([(-0.2, 0.42), (0.5, 0.30), (1.2, 0.42), (1.2, -0.3), (-0.2, -0.3)], 4), BLACK, 0)
    if q % 4 == 0:
        for i in range(6):
            a = math.radians(200 + 28 * i); x, y = 0.5 + 0.40 * math.cos(a), 0.92 + 0.46 * math.sin(a); b.limb([(0.5, 0.95), (0.5 + 0.24 * math.cos(a), 0.92 + 0.30 * math.sin(a)), (x, y)], [0.09, 0.07, 0.04], "#ffd0b0", 0.026); b.fill(smooth([(x - 0.05, y), (x + 0.05, y), (x + 0.03, y - 0.10), (x - 0.03, y - 0.10)], 4), HOT, 0.02)
        b.fill(smooth([(0.12, 1.02), (0.5, 1.16), (0.88, 1.02), (0.74, 0.88), (0.5, 0.95), (0.26, 0.88)], 6), PAPER, 0.032); b.disc(0.5, 1.42, 0.22, "#8a5ad8", 0.035); b.disc(0.5, 1.68, 0.09, BLACK, 0); [b.eye(0.5 + s * 0.09, 1.46, 0.065, iris=BLACK, lash=3, line=0.018) for s in (-1, 1)]; grin(b, 0.5, 1.32, 0.11, 0.08, 4, 0.018)
    elif q % 4 == 1:
        b.limb([(0.5, 0.30), (0.5, 0.9), (0.5, 1.45)], [0.26, 0.30, 0.24], "#5ab83a", 0.035); [b.limb([(0.5 + s * 0.14, 0.9), (0.5 + s * 0.34, 0.95), (0.5 + s * 0.36, 1.25 + 0.1 * s)], [0.11, 0.11, 0.09], "#5ab83a", 0.03) for s in (-1, 1)]; [b.eye(0.5 + s * 0.09, 1.38, 0.06, iris=BLACK, lid=0.5, lidc="#5ab83a", line=0.018) for s in (-1, 1)]; b.disc(0.5, 1.12, 0.10, BLACK, 0.02, ry=0.15); b.disc(0.5, 1.05, 0.06, HOT, 0)
        r = np.random.default_rng(3); [b.stroke([(x, y), (x + 0.03, y + 0.05)], 0.016, BLACK, 0.1) for x, y in zip(r.uniform(0.38, 0.62, 16), r.uniform(0.35, 0.95, 16))]; [b.disc(0.5 + 0.07 * k, 1.64 + 0.03 * (k % 2), 0.06, HOT, 0.018) for k in (-1, 0, 1)]
    elif q % 4 == 2:
        for x, s in ((0.27, -1), (0.76, 1)):
            b.fill(R(x - 0.18, 0.52, x + 0.18, 0.84), RUST, 0.032); b.disc(x, 0.68, 0.06, GOLD, 0.02)
        b.disc(0.27, 1.02, 0.15, "#ffd0b0", 0.032); [b.disc(0.27 + s * 0.06, 1.05, 0.022, BLACK, 0) for s in (-1, 1)]; b.disc(0.27, 0.95, 0.04, BLACK, 0); [b.limb([(0.86 + 0.0 * s, 0.68), (0.94, 0.72 + 0.10 * s)], [0.07, 0.05], NAVY, 0.02) for s in (-1, 1)]; b.fill([(0.46, 0.40), (0.56, 0.40), (0.58, 1.52), (0.44, 1.52)], "#c8d0e0", 0.028); b.teeth([(0.46, 0.44), (0.45, 1.50)], 12, 0.045, "#c8d0e0", 1, 0.014)
        b.fill(R(0.40, 1.52, 0.62, 1.66), "#8a5a34", 0.028); b.fill(R(0.16, 1.12, 0.38, 1.36), BLACK, 0.02); b.fill(R(0.10, 1.10, 0.44, 1.15), BLACK, 0.02)
    else:
        b.disc(0.5, 1.22, 0.28, "#ff7a3a", 0.036, ry=0.34); [b.eye(0.5 + s * 0.11, 1.20, 0.08, iris=BLACK, lid=0.3, lidc="#ff7a3a", line=0.02, turn=-16 * s) for s in (-1, 1)]; b.stroke(oval(0.5, 0.98, 0.07, None, 0, 10, 20, 160), 0.026, BLACK, 0.1)
        for i in range(6):
            s = -1 if i < 3 else 1; k = i % 3; x = 0.5 + s * (0.38 - 0.02 * k); y = 0.62 + 0.36 * k; b.limb([(0.5 + s * 0.12, 0.92), (0.5 + s * 0.30, 0.70 + 0.10 * k), (x, y)], [0.10, 0.08, 0.04], "#ff7a3a", 0.024); b.stroke([(x, y), (x + s * 0.06, y + 0.20)], 0.022, PAPER, 0.1)
        b.fill([(0.42, 0.78), (0.5, 0.86), (0.58, 0.78), (0.58, 0.92), (0.5, 0.86), (0.42, 0.92)], BLACK, 0.01)
    frame(b, w, h, 0.045)


@pic("gr_fridge")
def _fridge(b, w, h):
    """The green room's fridge, 1 x 2: do not reach in."""
    ground(b, w, h, "#d8f0e0", "#7ab8a8"); b.stroke([(0.04, 1.36), (0.96, 1.36)], 0.045, BLACK, 0.1); b.stroke([(0.84, 1.48), (0.84, 1.80)], 0.07, BLACK, 0.05); b.stroke([(0.84, 0.80), (0.84, 1.20)], 0.07, BLACK, 0.05); [b.eye(0.32 + 0.28 * i, 1.64, 0.10, iris=HOT, look=(0.4, -0.3), lid=0.3, lidc="#a8d8c8", line=0.025) for i in (0, 1)]
    b.teeth([(0.94, 1.36), (0.06, 1.36)], 8, 0.13, BONE, 1, 0.018); b.teeth([(0.06, 1.34), (0.94, 1.34)], 7, 0.10, BONE, 1, 0.016); b.fill(smooth([(0.30, 0.0), (0.24, 0.24), (0.36, 0.40), (0.42, 0.20), (0.52, 0.34), (0.62, 0.0)], 6), LIME, 0.03); b.fill([(0.16, 0.86), (0.50, 0.82), (0.53, 1.12), (0.19, 1.16)], PAPER, 0.022); b.stroke([(0.24, 0.96), (0.32, 1.06), (0.44, 0.92)], 0.022, HOT, 0.2); b.disc(0.34, 1.13, 0.03, RUST, 0.012); frame(b, w, h, 0.05)


@pic("gr_coats")
def _coats(b, w, h):
    """Costumes on a rail, 2 x 1; one of them is not empty."""
    b.fill(R(-1, -1, w + 1, h + 1), "#2a1838", 0); b.stroke([(-0.1, 0.93), (2.1, 0.93)], 0.05, "#c8d0e0", 0.05); cs = ["#ff3d6a", GOLD, "#3a8ad8", "#8ae05a", PAPER, "#a85ae0", "#ff8a2a", "#2fb8a0"]
    for i, c in enumerate(cs):
        x = 0.14 + 0.245 * i; b.stroke([(x, 0.93), (x, 0.87)], 0.02, BLACK, 0.1); b.fill([(x - 0.13, 0.74), (x - 0.03, 0.86), (x + 0.03, 0.86), (x + 0.13, 0.74), (x + 0.15, 0.05 + 0.05 * (i % 3)), (x - 0.15, 0.05 + 0.04 * (i % 2))], c, 0.03, shade=(BLACK, -30, 0.35, 0.05)); b.stroke([(x, 0.84), (x + 0.01, 0.12)], 0.016, BLACK, 0.3)
        if i % 3 == 1:
            [b.disc(x + 0.06 * s, 0.30 + 0.16 * k, 0.03, HOT, 0.01) for k in range(3) for s in (-1, 1)]
        elif i % 3 == 0:
            [b.stroke([(x - 0.13, 0.22 + 0.15 * k), (x + 0.13, 0.24 + 0.15 * k)], 0.03, PAPER, 0.2) for k in range(4)]
    [b.eye(1.36 + 0.09 * s, 0.62, 0.05, iris=LIME, line=0.014) for s in (0, 1)]


@pic("gr_shark")
def _shark(b, w, h):
    """The stage shark's flank, 2 x 1: patched, sold twice, still hungry."""
    ground(b, w, h, "#5a8ac8", "#2a4a88", 0.08, 0.0); b.fill(smooth([(-0.2, 0.34), (0.6, 0.30), (1.3, 0.36), (2.2, 0.26), (2.2, -0.2), (-0.2, -0.2)], 6), "#e8f0f0", 0.03); b.eye(1.56, 0.66, 0.11, iris=GOLD, slit=True, lid=0.2, lidc="#5a8ac8", line=0.028); [b.stroke([(1.08 + 0.09 * i, 0.44), (1.13 + 0.09 * i, 0.62), (1.10 + 0.09 * i, 0.78)], 0.03, BLACK, 0.2) for i in range(3)]
    b.fill([(1.40, 0.36), (2.1, 0.44), (2.1, 0.12), (1.52, 0.20)], BLACK, 0.03); b.teeth([(2.05, 0.43), (1.42, 0.35)], 7, 0.10, BONE, 1, 0.012); b.teeth([(1.54, 0.20), (2.05, 0.13)], 6, 0.08, BONE, 1, 0.012); b.fill([(0.30, 0.52), (0.62, 0.48), (0.66, 0.78), (0.34, 0.80)], RUST, 0.026); [b.stroke([(0.28 + 0.09 * i, 0.47), (0.32 + 0.09 * i, 0.55)], 0.016, BLACK, 0.1) for i in range(5)]; scratches(b, w, h, 10, 2)


@pic("gr_pigeon")
def _pigeon(b, w, h, q=0):
    """A pigeon in its box, 1 x 1; the second one runs the place."""
    b.fill(R(-1, -1, w + 1, h + 1), "#5a2f2a", 0); b.disc(0.5, 0.5, 0.42, "#1f1226", 0.04); c = ("#8a9ac8", "#e8e0d0")[q % 2]; b.fill(smooth([(0.22, 0.10), (0.20, 0.42), (0.36, 0.62), (0.64, 0.62), (0.80, 0.42), (0.78, 0.10)], 6), c, 0.035, shade=("#3a3a78", -50, 0.5, 0.06)); b.disc(0.5, 0.64, 0.19, ("#5ab89a", "#ffffff")[q % 2], 0.032); [b.eye(0.5 + s * 0.09, 0.68, 0.065, iris="#ff6a1a", lid=(0.0, 0.45)[q % 2], lidc="#c8b8a0", line=0.018) for s in (-1, 1)]; b.fill([(0.44, 0.60), (0.56, 0.60), (0.50, 0.46)], GOLD, 0.022)
    if q % 2:
        b.fill([(0.34, 0.80), (0.30, 0.98), (0.42, 0.90), (0.50, 1.0), (0.58, 0.90), (0.70, 0.98), (0.66, 0.80)], GOLD, 0.024); b.stroke([(0.62, 0.50), (0.84, 0.44)], 0.045, "#8a4a2a", 0.05); b.disc(0.85, 0.44, 0.022, "#ff5a2a", 0)
    else:
        b.stroke([(0.18, 0.14), (0.40, 0.10), (0.60, 0.16), (0.84, 0.10)], 0.035, GOLD, 0.4)
    frame(b, w, h, 0.045)


# ---- cutouts
@pic("gr_face")
def _face(b, w, h, q=0):
    """Eyes and a mouth for things, 2 x 1: hungry, asleep, angry, delighted."""
    if q == 0:
        [b.eye(1 + s * 0.38, 0.70, 0.22, iris=HOT, look=(0, -0.6), line=0.05) for s in (-1, 1)]; grin(b, 1.0, 0.24, 0.72, 0.30, 9, 0.045)
    elif q == 1:
        [b.stroke(oval(1 + s * 0.40, 0.70, 0.19, None, 0, 14, 200, 340), 0.07, BLACK, 0.1) for s in (-1, 1)]; b.disc(1.0, 0.30, 0.13, BLACK, 0, ry=0.17); b.fill(smooth([(1.08, 0.20), (1.20, 0.10), (1.14, 0.02), (1.05, 0.10)], 5), SKY, 0.03)
    elif q == 2:
        [b.eye(1 + s * 0.40, 0.64, 0.22, iris=GOLD, slit=True, lid=0.32, lidc=BLACK, turn=-22 * s, line=0.05) for s in (-1, 1)]; b.fill(smooth([(0.30, 0.10), (0.60, 0.30), (1.0, 0.36), (1.40, 0.30), (1.70, 0.10), (1.0, 0.16)], 6), BLACK, 0.03); b.teeth([(1.56, 0.26), (1.0, 0.36), (0.44, 0.26)], 8, 0.14, BONE, 1, 0.022)
    else:
        [b.eye(1 + s * 0.36, 0.72, 0.20, iris=SEA, look=(0.2 * s, 0.3), lash=4, line=0.045) for s in (-1, 1)]; b.fill(smooth([(0.46, 0.44), (1.0, 0.34), (1.54, 0.44), (1.36, 0.10), (1.0, 0.02), (0.64, 0.10)], 7), BLACK, 0.05); b.disc(1.0, 0.12, 0.24, HOT, 0, ry=0.10); b.teeth([(1.46, 0.43), (1.0, 0.36), (0.54, 0.43)], 6, 0.12, BONE, 1, 0.02, False)


@pic("gr_cloud")
def _cloud(b, w, h):
    """The cloud on a crank, 4 x 2: made to cry eight times a week."""
    o = smooth([(0.30, 0.62), (0.16, 1.02), (0.62, 1.22), (0.80, 1.70), (1.42, 1.62), (1.96, 1.92), (2.56, 1.62), (3.10, 1.70), (3.36, 1.22), (3.84, 1.04), (3.70, 0.60), (3.0, 0.42), (2.0, 0.50), (1.0, 0.40)], 8); b.fill(o, "#e8f0ff", 0.08, shade=("#6a8ad0", -60, 0.8, 0.10))
    [b.eye(2 + s * 0.52, 1.18, 0.23, iris=SKY, look=(0, -0.7), lid=0.42, lidc="#a8bce8", line=0.05, turn=18 * s) for s in (-1, 1)]; b.fill(smooth([(1.62, 0.66), (2.0, 0.84), (2.38, 0.66), (2.0, 0.72)], 6), BLACK, 0.04); [b.disc(2 + s * (0.60 + 0.1 * k), 0.78 - 0.24 * k, 0.07, SKY, 0.025, ry=0.11) for s in (-1, 1) for k in range(3)]


@pic("gr_kiss")
def _kiss(b, w, h):
    b.fill(smooth([(0.06, 0.52), (0.30, 0.76), (0.5, 0.68), (0.70, 0.78), (0.94, 0.54), (0.5, 0.50)], 6), "#e8204a", 0); b.fill(smooth([(0.08, 0.46), (0.5, 0.44), (0.92, 0.47), (0.70, 0.24), (0.5, 0.20), (0.28, 0.25)], 6), "#e8204a", 0); [b.stroke([(x, 0.30), (x + 0.02, 0.70)], 0.014, "#8a1030", 0.4) for x in (0.24, 0.38, 0.60, 0.76)]


@pic("gr_rose")
def _rose(b, w, h):
    b.stroke([(0.48, 0.55), (0.52, 0.02)], 0.055, "#2a7a3a", 0.3); b.fill(smooth([(0.50, 0.26), (0.72, 0.38), (0.84, 0.28), (0.66, 0.18)], 5), "#3aa84a", 0.025); b.disc(0.48, 0.70, 0.24, "#e8285a", 0.04); b.stroke(oval(0.48, 0.70, 0.13, None, 0, 16, 40, 330), 0.035, "#8a1030", 0.2); b.stroke(oval(0.50, 0.70, 0.05, None, 0, 12, 0, 280), 0.03, "#8a1030", 0.2)


@pic("gr_star")
def _star(b, w, h):
    a = np.radians(90 + 36 * np.arange(10)); r = np.where(np.arange(10) % 2, 0.21, 0.48); b.fill(np.stack([0.5 + r * np.cos(a), 0.47 + r * np.sin(a)], 1), GOLD, 0.045); [b.disc(0.5 + s * 0.08, 0.52, 0.03, BLACK, 0) for s in (-1, 1)]; b.stroke(oval(0.5, 0.45, 0.08, None, 0, 10, 200, 340), 0.028, BLACK, 0.1)


@pic("gr_letter")
def _letter(b, w, h):
    b.fill([(0.10, 0.20), (0.90, 0.24), (0.88, 0.80), (0.08, 0.76)], PAPER, 0.045); b.stroke([(0.08, 0.76), (0.50, 0.44), (0.88, 0.80)], 0.035, BLACK, 0.1); b.disc(0.49, 0.45, 0.09, HOT, 0.03)


@pic("gr_feather")
def _feather(b, w, h):
    b.fill(smooth([(0.16, 0.10), (0.30, 0.46), (0.60, 0.80), (0.90, 0.92), (0.80, 0.60), (0.48, 0.26)], 6), "#c8d4f0", 0.035); b.stroke([(0.10, 0.04), (0.40, 0.40), (0.84, 0.86)], [0.035, 0.015], BLACK, 0.2)


@pic("gr_icon")
def _icon(b, w, h, q=0):
    """What a floor is called for people who cannot read, 1 x 1: the pit's horn, the stage's curtain, the comb, the teacup of the third floor, the star."""
    b.disc(0.5, 0.5, 0.46, ("#ff5a3a", GOLD, "#ff6ab0", "#6aa0ff", "#8af04a")[q], 0.05)
    if q == 0:
        b.fill(smooth([(0.22, 0.44), (0.52, 0.48), (0.80, 0.74), (0.84, 0.26), (0.52, 0.40), (0.22, 0.38)], 5), BLACK, 0); b.stroke(oval(0.40, 0.38, 0.13, None, 0, 24), 0.05, BLACK, 0.1)
    elif q == 1:
        [b.fill([(0.5 + s * 0.02, 0.80), (0.5 + s * 0.34, 0.80), (0.5 + s * 0.32, 0.22), (0.5 + s * 0.20, 0.24), (0.5 + s * 0.20, 0.52)], BLACK, 0) for s in (-1, 1)]
    elif q == 2:
        b.fill(R(0.18, 0.56, 0.82, 0.70), BLACK, 0); [b.fill(R(0.18 + 0.113 * i, 0.28, 0.24 + 0.113 * i, 0.6), BLACK, 0) for i in range(6)]
    elif q == 3:
        b.fill(smooth([(0.22, 0.62), (0.70, 0.62), (0.62, 0.32), (0.46, 0.26), (0.30, 0.32)], 5), BLACK, 0); b.stroke(oval(0.72, 0.48, 0.10, None, 0, 14, -100, 110), 0.05, BLACK, 0.1); [b.stroke([(0.36 + 0.12 * i, 0.68), (0.40 + 0.12 * i, 0.76), (0.36 + 0.12 * i, 0.84)], 0.03, BLACK, 0.1) for i in range(3)]
    else:
        a = np.radians(90 + 36 * np.arange(10)); r = np.where(np.arange(10) % 2, 0.14, 0.34); b.fill(np.stack([0.5 + r * np.cos(a), 0.48 + r * np.sin(a)], 1), BLACK, 0)


PROPS = {"gr_moon": (0, 0, 4, 2), "gr_faces": (4, 0, 4, 2), "gr_backdrop": (0, 2, 4, 2), "gr_letters": (4, 2, 2, 2), "gr_mirror": (6, 2, 2, 2), "gr_boiler": (0, 4, 2, 2), "gr_ear": (2, 4, 2, 2), **{"gr_bill:%d" % i: (4 + i, 4, 1, 2) for i in range(4)},
         "gr_fridge": (0, 6, 1, 2), "gr_coats": (1, 6, 2, 1), "gr_shark": (1, 7, 2, 1), "shelfstuff:0": (3, 6, 2, 1), "tourcase:0": (3, 7, 2, 1), "box:0": (5, 6, 1, 1), "box:1": (6, 6, 1, 1), "suitcase:0": (5, 7, 1, 1), "grille": (6, 7, 1, 1), "gr_pigeon:0": (7, 6, 1, 1), "gr_pigeon:1": (7, 7, 1, 1)}
DECALS = {"g_mouth": (0, 0, 2, 2), "c_puddle": (2, 0, 2, 2), "gr_cloud": (4, 0, 4, 2), **{"gr_face:%d" % i: (2 * i, 2, 2, 1) for i in range(4)}, "g_eyes": (0, 3, 2, 1), "g_arrow": (2, 3, 2, 1), "gr_letter": (4, 3, 1, 1), "gr_kiss": (5, 3, 1, 1), "gr_rose": (6, 3, 1, 1), "gr_star": (7, 3, 1, 1),
          "c_eyes": (0, 4, 1, 1), "c_cobweb": (1, 4, 1, 1), "splat:0": (2, 4, 1, 1), "splat:3": (3, 4, 1, 1), "boots": (4, 4, 1, 1), "cards": (5, 4, 1, 1), "c_oil": (6, 4, 1, 1), "skull": (7, 4, 1, 1), "drips:0": (0, 5, 2, 2), "shards": (2, 5, 2, 2), "gr_feather": (4, 5, 1, 1), "g_note": (5, 5, 1, 1), "g_hand": (6, 5, 1, 1), "tag": (7, 5, 1, 1),
          **{"gr_icon:%d" % i: (i, 7, 1, 1) for i in range(5)}, "rows": 8}

if __name__ == "__main__":
    from PIL import Image
    import pitkit_paint  # noqa: F401  (registers the pictures this sheet borrows)
    a = np.asarray(pics.sheet(PROPS, 2048)[0]); c, m = pics.cutouts(DECALS, 1024); c = c * m[..., None] + np.array([0.55, 0.60, 0.62]) * (1 - m[..., None]); Image.fromarray(np.uint8(np.clip(a, 0, 1) * 255)).save(sys.argv[1]); Image.fromarray(np.uint8(np.clip(c, 0, 1) * 255)).save(sys.argv[1].replace(".png", "-cut.png"))
