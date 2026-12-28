"""coat_sticker_art: the small pictures of the third coat (doors of cabinets, posters, films on light boxes, cutouts), all drawn with coat_ink: two or three
flat colors, a thick black line, a joke. No letters, no digits, no real brands. A picture is f(b, w, h): b a canvas of w x h cells (y up); one cell is an
eighth of the sheet. Layout of a sheet: name -> [column, row, columns, rows] (row 0 on top) or another name (an alias); 'name:2' is variant 2 of 'name'."""
import math

import numpy as np

from coat_ink import BLACK, BONE, Ink, oval, smooth

VIOLET, DUSK, YELLOW, CORAL, TEAL, PINK, MINT, LILAC, CREAM, WHITE = "#6a45e0", "#2c1c78", "#ffcf2e", "#ff4f3f", "#1fc7a6", "#ff9a94", "#8fe8cc", "#b9a5f5", "#ffe9a0", "#fffaf0"
SKY, LIME, ORANGE, NIGHT, GRAY = "#5aa9ff", "#b9ee3e", "#ff8a2a", "#1c1440", "#8d86b8"
PIC, L = {}, 0.045


def pic(name):
    def f(fn):
        PIC[name] = fn; return fn
    return f


# ================================================================================================= sheets
def cells(lay, size, inset=0.9):
    e = inset / size; out = {}; lay = dict(lay); n = lay.pop("rows", 8); f = inset * 8 / (size * n)
    for k, v in lay.items():
        c, r, w, h = (lay[v] if isinstance(v, str) else v)[:4]; out[k] = (c / 8 + e, 1 - (r + h) / n + f, (c + w) / 8 - e, 1 - r / n - f)
    return out


WIDE = {"face", "moonlamp"}                                                  # goes round a ball: twice as wide as its cell


def _draw(key, w, h, px, back):
    n, _, q = key.partition(":"); W = w * (2 if n in WIDE else 1); b = Ink(W, h, back, size=(px * w, px * h), ss=4 if px < 100 else 3, seed=sum(map(ord, key))); b.line = L; f = PIC[n]; f(b, W, h, int(q)) if q else f(b, W, h, 0) if f.__code__.co_argcount > 3 else f(b, W, h); return b.array(0.0)


def sheet(lay, size):
    lay = dict(lay); px = size // 8; out = np.zeros((px * lay.pop("rows", 8), size, 3)) + 0.2
    for k, v in lay.items():
        if not isinstance(v, str):
            c, r, w, h = v[:4]; out[r * px:(r + h) * px, c * px:(c + w) * px] = _draw(v[4] if len(v) > 4 else k, w, h, px, WHITE)
    return (out,)


def cutouts(lay, size):
    lay = dict(lay); px = size // 8; H = px * lay.pop("rows", 8); out, al = np.zeros((H, size, 3)) + 0.1, np.zeros((H, size))
    for k, v in lay.items():
        if isinstance(v, str) or k == "none":
            continue
        c, r, w, h = v[:4]; a, z = _draw(k, w, h, px, "#000000"), _draw(k, w, h, px, "#ffffff"); m = np.clip(1 - (z - a).mean(2), 0, 1); m[:1] = m[-1:] = 0; m[:, :1] = m[:, -1:] = 0; col = a / np.maximum(m, 1e-3)[..., None]; have = m > 0.5
        for _ in range(10):                                                  # the color runs on under the cut, so that small sizes get no light rim
            g_ = np.zeros_like(col); n = np.zeros(have.shape)
            for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
                s = np.roll(have, (dy, dx), (0, 1)); g_ += np.roll(col, (dy, dx), (0, 1)) * s[..., None]; n += s
            new = ~have & (n > 0); col[new] = (g_[new] / n[new][:, None]); have |= new
        col[~have] = 0.05; out[r * px:(r + h) * px, c * px:(c + w) * px] = np.clip(col, 0, 1); al[r * px:(r + h) * px, c * px:(c + w) * px] = m
    return out, al


# ================================================================================================= helpers
def R(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def back(b, w, h, c, dots=None, edge=0.05):
    """A flat ground with a black frame; dots: a second color that comes up from the lower right."""
    b.fill(R(-1, -1, w + 1, h + 1), c, 0)
    if dots:
        b.dots(lambda x, y: np.clip((x / w + 1 - y / h - 0.95) / 1.1, 0, 1), dots, 0.07)
    b._edge = edge


def frame(b, w, h, e=0.05, c=BLACK):
    for q in (R(-1, -1, w + 1, e), R(-1, h - e, w + 1, h + 1), R(-1, -1, e, h + 1), R(w - e, -1, w + 1, h + 1)):
        b.fill(q, c, 0)


def smile(b, x, y, r, line=L, c=BLACK, a0=200, a1=340):
    b.stroke(oval(x, y, r, None, 0, 16, a0, a1), line, c, 0.2)


def moon(b, x, y, r, c=YELLOW, face=True, sleep=True, line=L):
    """A crescent with a nose, asleep."""
    t = np.radians(np.linspace(48, 312, 40)); out = np.stack([x + r * np.cos(t), y + r * np.sin(t)], 1); t = np.radians(np.linspace(-66, 66, 24)); inn = np.stack([x + 0.95 * r - 0.0 - 0.72 * r * np.cos(t) - 0.0, y + 0.745 * r / math.sin(math.radians(66)) * np.sin(t)], 1); nose = [(x + 0.23 * r, y - 0.25 * r), (x + 0.52 * r, y - 0.02 * r), (x + 0.20 * r, y + 0.16 * r)]; i = np.array([p for p in inn if p[1] < y - 0.25 * r] + nose + [p for p in inn if p[1] > y + 0.16 * r]); b.fill(np.concatenate([out, i]), c, line, shade=("#f08a2a", 200, 0.45, 0.06))
    if face:
        ex, ey = x - 0.10 * r, y + 0.26 * r
        if sleep:
            b.stroke(oval(ex, ey, 0.20 * r, None, 0, 12, 190, 350), line, BLACK, 0.1)
        else:
            b.eye(ex, ey, 0.20 * r, look=(0.4, 0), line=line * 0.8)
        b.stroke([(x + 0.10 * r, y - 0.45 * r), (x - 0.12 * r, y - 0.50 * r), (x - 0.24 * r, y - 0.40 * r)], line, BLACK, 0.1)


def bone(b, x0, y0, x1, y1, t, c=BONE, line=L):
    a, e = np.array([x0, y0], float), np.array([x1, y1], float); d = (e - a) / np.linalg.norm(e - a); n = np.array([-d[1], d[0]])
    for s in (1, -1):
        for p in (a, e):
            b.disc(*(p + n * s * t * 0.75), t * 0.85, c, line)
    b.fill([a + n * t / 2, e + n * t / 2, e - n * t / 2, a - n * t / 2], c, 0); [b.stroke([a + n * s * t / 2 + d * t * 0.6, e + n * s * t / 2 - d * t * 0.6], line, BLACK, 0.2) for s in (1, -1)]; [b.disc(*(p + n * s * t * 0.7), t * 0.60, c, 0) for s in (1, -1) for p in (a, e)]


def bottle(b, x, y, w, h, c, kind=0, stuff=None, line=L):
    """A bottle standing on y. kind: 0 round, 1 tall, 2 jar with a lid, 3 triangular flask."""
    if kind == 2:
        b.fill(smooth(R(x - w / 2, y, x + w / 2, y + h * 0.82), 5), c, line); b.fill(R(x - w * 0.46, y + h * 0.80, x + w * 0.46, y + h), YELLOW, line)
    elif kind == 3:
        b.fill([(x - w / 2, y), (x + w / 2, y), (x + w * 0.13, y + h * 0.66), (x + w * 0.13, y + h * 0.94), (x - w * 0.13, y + h * 0.94), (x - w * 0.13, y + h * 0.66)], c, line); b.fill(R(x - w * 0.19, y + h * 0.90, x + w * 0.19, y + h), CORAL, line)
    elif kind == 1:
        b.fill([(x - w / 2, y), (x + w / 2, y), (x + w / 2, y + h * 0.58), (x + w * 0.18, y + h * 0.74), (x + w * 0.18, y + h * 0.92), (x - w * 0.18, y + h * 0.92), (x - w * 0.18, y + h * 0.74), (x - w / 2, y + h * 0.58)], c, line); b.fill(R(x - w * 0.24, y + h * 0.88, x + w * 0.24, y + h), BONE, line)
    else:
        b.disc(x, y + h * 0.36, w / 2, c, line, ry=h * 0.36); b.fill(R(x - w * 0.14, y + h * 0.68, x + w * 0.14, y + h * 0.90), c, line); b.fill(R(x - w * 0.22, y + h * 0.86, x + w * 0.22, y + h), BONE, line)
    if stuff == "eye":
        b.eye(x, y + h * 0.36, min(w, h) * 0.30, iris=CORAL, line=line * 0.8)
    elif stuff == "heart":
        heart(b, x, y + h * 0.36, w * 0.28, CORAL, line * 0.8)
    elif stuff == "label":
        b.fill(R(x - w * 0.36, y + h * 0.14, x + w * 0.36, y + h * 0.44), BONE, line * 0.8); b.disc(x, y + h * 0.29, w * 0.12, BLACK, 0)
    elif stuff == "fish":
        fish(b, x, y + h * 0.36, w * 0.32, ORANGE, line * 0.8)
    b.stroke([(x - w * 0.30, y + h * 0.16), (x - w * 0.32, y + h * 0.42)], line * 0.7, WHITE, 0.1)


def heart(b, x, y, r, c=CORAL, line=L):
    t = np.linspace(0, 2 * math.pi, 40, endpoint=False); b.fill(np.stack([x + r * np.sin(t) ** 3, y + r * (0.86 * np.cos(t) - 0.34 * np.cos(2 * t) - 0.12 * np.cos(3 * t) - 0.04 * np.cos(4 * t))], 1), c, line)


def fish(b, x, y, r, c=ORANGE, line=L, s=1):
    b.fill([(x - s * r * 0.7, y), (x - s * r * 1.35, y + r * 0.55), (x - s * r * 1.2, y), (x - s * r * 1.35, y - r * 0.55)], c, line); b.disc(x, y, r, c, line, ry=r * 0.62); b.eye(x + s * r * 0.45, y + r * 0.10, r * 0.24, iris=BLACK, line=line * 0.7); b.stroke(oval(x + s * r * 0.05, y, r * 0.42, None, 0, 10, -60 if s < 0 else 120, 60 if s < 0 else 240), line * 0.7, BLACK, 0.1)


def fishbone(b, x0, x1, y, r, c=BONE, line=L):
    b.stroke([(x0, y), (x1, y)], r * 0.22 + line * 2, BLACK, 0.1); n = 5
    for i in range(n):
        x = x0 + (x1 - x0) * (0.10 + 0.62 * i / (n - 1)); q = r * (0.45 + 0.13 * i); b.stroke([(x - 0.25 * q, y + q), (x, y), (x - 0.25 * q, y - q)], r * 0.17 + line * 1.8, BLACK, 0.1)
    b.stroke([(x0, y), (x1, y)], r * 0.22, c, 0.1)
    for i in range(n):
        x = x0 + (x1 - x0) * (0.10 + 0.62 * i / (n - 1)); q = r * (0.45 + 0.13 * i); b.stroke([(x - 0.25 * q, y + q), (x, y), (x - 0.25 * q, y - q)], r * 0.17, c, 0.1)
    b.fill([(x0 + 0.05, y), (x0 - 0.55 * r, y + 0.6 * r), (x0 - 0.38 * r, y), (x0 - 0.55 * r, y - 0.6 * r)], c, line); b.fill([(x1 - 0.55 * r, y + 0.85 * r), (x1 + 0.75 * r, y + 0.05 * r), (x1 - 0.55 * r, y - 0.85 * r)], c, line); b.disc(x1 - 0.10 * r, y + 0.22 * r, r * 0.17, BLACK, 0)


def cat_(b, x, y, r, c=NIGHT, eye=YELLOW, line=L):
    b.fill([(x - r, y - 0.1 * r), (x - 0.98 * r, y + 1.25 * r), (x - 0.42 * r, y + 0.86 * r), (x + 0.42 * r, y + 0.86 * r), (x + 0.98 * r, y + 1.25 * r), (x + r, y - 0.1 * r), (x + 0.6 * r, y - 0.78 * r), (x - 0.6 * r, y - 0.78 * r)], c, line); [b.eye(x + s * 0.42 * r, y + 0.18 * r, 0.27 * r, iris=eye, slit=True, ball=eye, line=line * 0.8) for s in (-1, 1)]; b.fill([(x - 0.13 * r, y - 0.20 * r), (x + 0.13 * r, y - 0.20 * r), (x, y - 0.36 * r)], PINK, line * 0.5)
    for s in (-1, 1):
        b.stroke([(x, y - 0.36 * r), (x + s * 0.16 * r, y - 0.52 * r), (x + s * 0.34 * r, y - 0.42 * r)], line * 0.6, BONE, 0.1); [b.stroke([(x + s * 0.45 * r, y + (-0.24 - 0.16 * i) * r), (x + s * 1.25 * r, y + (-0.10 - 0.30 * i) * r)], [line * 0.7, line * 0.2], BONE, 0) for i in range(2)]


def paw(b, x, y, r, c=NIGHT, pad=PINK, line=L):
    b.disc(x, y, r, c, line); b.disc(x, y - 0.25 * r, 0.42 * r, pad, 0, ry=0.32 * r); [b.disc(x + r * 0.62 * math.cos(math.radians(a)), y + r * 0.62 * math.sin(math.radians(a)) - 0.05 * r, 0.19 * r, pad, 0) for a in (35, 72, 108, 145)]


def star(b, x, y, r, c=YELLOW, n=5, line=L, q=0.45, turn=90):
    b.fill([(x + r * (1 if i % 2 == 0 else q) * math.cos(math.radians(turn + 180 * i / n)), y + r * (1 if i % 2 == 0 else q) * math.sin(math.radians(turn + 180 * i / n))) for i in range(2 * n)], c, line)


# ================================================================================================= doors and fronts
@pic("drawer")
def _drawer(b, w, h, q):
    """The doors of the night drawers: somebody is in there and cannot sleep."""
    c = (TEAL, YELLOW, CORAL, LILAC, MINT, PINK)[q % 6]; back(b, w, h, BLACK); b.fill(smooth(R(0.07, 0.07, 0.93, 0.93), 5) * 0.2 + np.repeat(np.array(R(0.05, 0.05, 0.95, 0.95)), 5, 0) * 0.8, c, 0); b.clip = b.mask(R(0.05, 0.05, 0.95, 0.95)); b.dots(lambda x, y: np.clip((x + 1 - y - 1.0) / 0.9, 0, 1), {TEAL: "#0f7f86", YELLOW: ORANGE, CORAL: "#a01e4a", LILAC: VIOLET, MINT: TEAL, PINK: CORAL}[c], 0.075); b.stroke([(0.13, 0.88), (0.50, 0.88)], 0.035, WHITE, 0.2); b.clip = None; win = R(0.15, 0.36, 0.85, 0.82)
    b.fill(win, NIGHT, 0.05); b.clip = b.mask(win)
    if q == 0:
        [b.eye(x, 0.60, 0.15, iris=YELLOW, look=(0.5, -0.2), lid=0.28, lidc=CORAL, line=0.035) for x in (0.34, 0.66)]
    elif q == 1:
        moon(b, 0.47, 0.585, 0.19, WHITE, line=0.035); [star(b, x, y, 0.045, YELLOW, 4, 0) for x, y in ((0.25, 0.74), (0.77, 0.70), (0.72, 0.45))]
    elif q == 2:
        [paw(b, x, 0.50 + 0.10 * i, 0.15, MINT, NIGHT, 0.035) for i, x in enumerate((0.32, 0.68))]
    elif q == 3:
        b.fill(oval(0.5, 0.78, 0.30, 0.10), BLACK, 0.0); b.eye(0.5, 0.58, 0.19, iris=CORAL, slit=True, ball=YELLOW, look=(0, 0.1), line=0.04)
    elif q == 4:
        bone(b, 0.30, 0.47, 0.70, 0.71, 0.10, line=0.035)
    else:
        cat_(b, 0.5, 0.52, 0.21, VIOLET, YELLOW, 0.035)
    b.clip = None; b.stroke(np.array(win + win[:1]), 0.05, BLACK, 0.2)
    if q == 2:                                                               # a tongue instead of a handle
        b.limb([(0.5, 0.30), (0.52, 0.18), (0.48, 0.08)], [0.16, 0.18, 0.14], PINK, 0.035); b.stroke([(0.5, 0.29), (0.51, 0.14)], 0.02, "#c23a58", 0)
    b.fill(R(0.30, 0.215, 0.70, 0.285), WHITE, 0.035); frame(b, w, h, 0.045)


@pic("cabinet")
def _cabinet(b, w, h):
    back(b, w, h, YELLOW); b.fill(R(0.09, 0.10, w - 0.09, h - 0.09), "#17806f", 0.05); n = 4; r = np.random.default_rng(3); q = [("eye", MINT, 2), ("label", CORAL, 1), ("fish", SKY, 2), ("heart", PINK, 2), (None, VIOLET, 3), ("label", YELLOW, 1), (None, CORAL, 0), ("eye", LILAC, 0), (None, LIME, 3), ("label", LILAC, 2), (None, ORANGE, 1), ("fish", MINT, 0)]; H = (h - 0.24) / n
    for i in range(n):
        y = 0.13 + H * i
        for j, x in enumerate((0.23, 0.50, 0.77)):
            s, c, k = q[(i * 3 + j) % len(q)]; bottle(b, x, y + 0.03, 0.22, H * r.uniform(0.66, 0.86), c, k, s, 0.026)
        b.fill(R(0.09, y - 0.025, w - 0.09, y + 0.03), WHITE, 0.022)
    b.stroke([(0.5, 0.10), (0.5, h - 0.09)], 0.06, BLACK, 0.1); b.stroke([(0.5, 0.10), (0.5, h - 0.09)], 0.022, YELLOW, 0); [b.disc(0.5 + s * 0.055, 0.95, 0.035, WHITE, 0.022) for s in (-1, 1)]
    for x in (0.17, 0.60):                                                   # two slips of light on the glass
        b.stroke([(x, 1.55), (x + 0.12, 1.80)], 0.035, WHITE, 0.1); b.stroke([(x + 0.05, 1.52), (x + 0.15, 1.72)], 0.018, WHITE, 0.1)
    frame(b, w, h, 0.05)


@pic("folders")
def _folders(b, w, h):
    """Shelves of files; one of them looks back."""
    back(b, w, h, NIGHT); r = np.random.default_rng(8); n = 4; H = (h - 0.08) / n; cs = [CORAL, YELLOW, TEAL, BONE, LILAC, PINK]
    for i in range(n):
        y = 0.04 + H * i; x = 0.07; j = int(r.integers(6))
        while x < w - 0.10:
            q = r.uniform(0.09, 0.17); q = min(q, w - 0.05 - x); t = H * r.uniform(0.62, 0.84); lean = r.uniform(0.03, 0.10) if r.random() < 0.16 else 0.0; gap = r.random() < 0.10 and x < w - 0.55
            if gap:                                                          # somebody lives here
                [b.eye(x + 0.11 + 0.17 * e, y + H * 0.36, 0.075, iris=YELLOW, ball=YELLOW, slit=True, line=0.02) for e in (0, 1)]; x += 0.40; continue
            if q < 0.05:
                break
            c = cs[j % 6]; j += int(r.integers(1, 4)); b.fill([(x, y + 0.03), (x + q, y + 0.03), (x + q + lean, y + t), (x + lean, y + t)], c, 0.026); b.fill([(x + 0.25 * q + lean * 0.6, y + t * 0.62), (x + 0.75 * q + lean * 0.6, y + t * 0.62), (x + 0.75 * q + lean * 0.8, y + t * 0.80), (x + 0.25 * q + lean * 0.8, y + t * 0.80)], WHITE if c != BONE else CORAL, 0.014); x += q + lean + 0.004
        b.fill(R(0, y - 0.03, w, y + 0.035), YELLOW, 0.028)
    frame(b, w, h, 0.05)


@pic("linen")
def _linen(b, w, h, q):
    """Folded sheets, one on the other."""
    back(b, w, h, BLACK); r = np.random.default_rng(20 + q); n = 13; y = 0.0; cs = [(BONE, PINK, WHITE, MINT, BONE, YELLOW), (WHITE, LILAC, BONE, CORAL, WHITE, TEAL)][q]; H = h / n
    for i in range(n):
        c = cs[int(r.integers(6))]; a = r.uniform(0.0, 0.03); z = r.uniform(0.0, 0.03); b.fill(R(a, y + 0.012, w - z, y + H - 0.004), c, 0.022)
        if r.random() < 0.5:
            b.fill(R(a + 0.02, y + H * 0.40, w - z - 0.02, y + H * 0.62), CORAL if c in (BONE, WHITE, PINK) else WHITE, 0)
        b.stroke([(a + 0.05, y + H * 0.30), (w - z - r.uniform(0.1, 0.5), y + H * 0.26)], [0.014, 0.022], BLACK, 0.2); [b.stroke(oval(w - z - 0.05, y + H * 0.5, 0.03, H * 0.3, 0, 8, -90, 90), 0.014, BLACK, 0) for _ in (0,)]; y += H


@pic("steeldoor")
def _steeldoor(b, w, h):
    back(b, w, h, CORAL, "#c2284e"); b.fill(R(0.07, 0.07, w - 0.07, 0.42), YELLOW, 0.035)
    for i in range(6):
        b.fill([(0.07 + 0.16 * i, 0.09), (0.15 + 0.16 * i, 0.09), (0.23 + 0.16 * i, 0.40), (0.15 + 0.16 * i, 0.40)], BLACK, 0) if 0.23 + 0.16 * i < w - 0.05 else None
    b.disc(0.5, 1.42, 0.30, WHITE, 0.05); b.disc(0.5, 1.42, 0.22, NIGHT, 0.04); b.clip = b.mask(oval(0.5, 1.42, 0.21)); [b.eye(0.42 + 0.17 * i, 1.38, 0.085, iris=LIME, ball=LIME, slit=True, line=0.02) for i in (0, 1)]; b.clip = None; [b.disc(0.5 + 0.26 * math.cos(a), 1.42 + 0.26 * math.sin(a), 0.018, BLACK, 0) for a in np.linspace(0, 2 * math.pi, 9)[:-1]]
    b.fill(R(0.76, 0.72, 0.88, 1.06), WHITE, 0.035); b.stroke([(0.62, 0.92), (0.82, 0.92)], 0.075, BLACK, 0.1); b.stroke([(0.63, 0.92), (0.81, 0.92)], 0.035, YELLOW, 0); [b.disc(x, y, 0.022, BLACK, 0) for x in (0.12, 0.88) for y in (0.55, 1.88)]; b.stroke([(0.13, 1.92), (0.45, 1.92)], 0.03, WHITE, 0.1); frame(b, w, h, 0.05)


@pic("vend")
def _vend(b, w, h):
    back(b, w, h, CORAL, "#c2284e"); b.fill(R(0.09, 0.62, 0.70, h - 0.14), NIGHT, 0.045); H = 0.30
    for i in range(4):
        y = 0.68 + H * i
        for j, x in enumerate((0.20, 0.40, 0.60)):
            k = (i + j) % 4
            if k == 0:
                b.eye(x, y + 0.11, 0.080, iris=TEAL, line=0.02)
            elif k == 1:
                fish(b, x + 0.01, y + 0.10, 0.075, ORANGE, 0.018)
            elif k == 2:
                bottle(b, x, y + 0.02, 0.13, 0.21, LIME, 1, None, 0.018)
            else:
                star(b, x, y + 0.11, 0.09, YELLOW, 5, 0.02)
        b.fill(R(0.09, y - 0.03, 0.70, y + 0.015), LILAC, 0.018)
    b.fill(R(0.76, 1.30, 0.92, 1.80), YELLOW, 0.03); [b.disc(0.84, 1.40 + 0.10 * i, 0.028, (CORAL, TEAL, WHITE, VIOLET)[i], 0.016) for i in range(4)]; b.fill(R(0.80, 1.05, 0.88, 1.18), BLACK, 0); b.fill(R(0.14, 0.16, 0.86, 0.46), BLACK, 0.03); b.teeth([(0.85, 0.45), (0.15, 0.45)], 6, 0.13, BONE, 1, 0.02); b.teeth([(0.15, 0.17), (0.85, 0.17)], 6, 0.10, BONE, 1, 0.02); b.stroke([(0.17, 1.50), (0.33, 1.82)], 0.04, WHITE, 0.1); frame(b, w, h, 0.05)


@pic("toolboard")
def _toolboard(b, w, h):
    """Tools with faces; the empty outline is the one the surgeon has in hand."""
    back(b, w, h, "#17806f"); [b.disc(0.14 + 0.175 * i, 0.14 + 0.175 * j, 0.016, BLACK, 0) for i in range(11) for j in range(11)]
    b.limb([(0.40, 0.30), (0.40, 0.80)], [0.16, 0.13], CORAL, 0.04); b.fill([(0.30, 0.80), (0.55, 0.80), (0.60, 1.72), (0.30, 1.80)], WHITE, 0.045); b.teeth([(0.55, 0.84), (0.60, 1.70)], 9, 0.07, WHITE, -1, 0.02); b.eye(0.43, 1.52, 0.075, iris=CORAL, line=0.025)
    for s in (-1, 1):                                                        # scissors that are a bird
        b.fill(oval(1.08 + s * 0.13, 0.44, 0.13, 0.16), YELLOW, 0.04); b.fill(oval(1.08 + s * 0.13, 0.44, 0.065, 0.09), "#17806f", 0.03)
    b.fill([(1.00, 0.58), (1.14, 0.58), (1.30, 1.40), (1.05, 0.92)], WHITE, 0.04); b.fill([(1.16, 0.58), (1.02, 0.58), (0.86, 1.40), (1.11, 0.92)], WHITE, 0.04); b.eye(1.08, 0.78, 0.07, iris=BLACK, line=0.025)
    b.limb([(1.62, 0.28), (1.62, 1.15)], [0.09, 0.07], WHITE, 0.04); b.disc(1.62, 1.42, 0.17, WHITE, 0.045, ry=0.27); b.disc(1.62, 1.42, 0.10, LILAC, 0.0, ry=0.18); b.stroke(np.concatenate([oval(1.08, 1.62, 0.10, 0.16), oval(1.08, 1.62, 0.10, 0.16)[:1]]), 0.022, BONE, 0); frame(b, w, h, 0.06, YELLOW); frame(b, w, h, 0.028)


@pic("bottles")
def _bottles(b, w, h):
    back(b, w, h, DUSK); n = 8; r = np.random.default_rng(4); b.fill(R(0, 0, w, 0.09), YELLOW, 0.035)
    for i in range(n):
        bottle(b, (i + 0.5) * w / n, 0.10, 0.21, r.uniform(0.62, 0.82), (CORAL, MINT, YELLOW, LILAC, TEAL, PINK, LIME, ORANGE)[i], (1, 2, 3, 0, 1, 2, 0, 3)[i], (None, "eye", None, "heart", "label", "fish", "eye", None)[i], 0.032)
    frame(b, w, h, 0.045)


@pic("crumple")
def _crumple(b, w, h):
    """A bed sheet: broad stripes and a few folds."""
    back(b, w, h, "#fdf4e4")
    for i in range(4):
        x = w * (i + 0.5) / 4; b.fill([(x - 0.07, -1), (x + 0.07, -1), (x + 0.07, h + 1), (x - 0.07, h + 1)], LILAC, 0)
    r = np.random.default_rng(6)
    for i in range(9):
        x, y, a = r.uniform(0.2, w - 0.2), r.uniform(0.2, h - 0.2), r.uniform(-0.6, 0.6) + (1.4 if i % 2 else 0); l = r.uniform(0.18, 0.42); b.stroke(smooth([(x - l * math.cos(a), y - l * math.sin(a)), (x + 0.06, y + 0.05), (x + l * math.cos(a + 0.3), y + l * math.sin(a + 0.3))], 8, False), [0.012, 0.05, 0.01], BLACK, 0.3)
    frame(b, w, h, 0.05)


@pic("washer")
def _washer(b, w, h):
    back(b, w, h, WHITE); b.fill(R(0, 0.80, w, h), YELLOW, 0.035); [b.disc(x, 0.895, 0.04, c, 0.02) for x, c in ((0.16, CORAL), (0.28, TEAL))]; b.fill(R(0.55, 0.86, 0.86, 0.93), NIGHT, 0.022); b.disc(0.5, 0.42, 0.345, LILAC, 0.045); b.disc(0.5, 0.42, 0.255, SKY, 0.045); b.clip = b.mask(oval(0.5, 0.42, 0.24)); b.fill([(0.1, 0.1), (0.9, 0.1), (0.9, 0.36), (0.7, 0.42), (0.5, 0.35), (0.3, 0.42), (0.1, 0.35)], "#2f6ee0", 0.02); fish(b, 0.52, 0.47, 0.115, ORANGE, 0.025); [b.disc(x, y, r, WHITE, 0.014) for x, y, r in ((0.69, 0.54, 0.028), (0.66, 0.62, 0.018), (0.35, 0.30, 0.03))]; b.clip = None; b.stroke(oval(0.5, 0.42, 0.20, None, 0, 10, 110, 165), 0.03, WHITE, 0.1); frame(b, w, h, 0.045)


@pic("radiator")
def _radiator(b, w, h):
    back(b, w, h, BLACK)
    for i in range(6):
        x = 0.04 + 0.92 * i / 6; b.fill(smooth(R(x + 0.012, 0.09, x + 0.142, 0.93), 4) * 0.35 + np.repeat(np.array(R(x + 0.012, 0.09, x + 0.142, 0.93)), 4, 0) * 0.65, BONE, 0); b.fill(R(x + 0.095, 0.14, x + 0.135, 0.88), "#c9b48a", 0); b.stroke([(x + 0.045, 0.30), (x + 0.045, 0.84)], 0.022, WHITE, 0)
    b.fill(R(0.0, 0.74, 1.0, 0.80), CORAL, 0.02); b.fill(R(0.0, 0.18, 1.0, 0.24), CORAL, 0.02)


@pic("drawerwood")
def _drawerwood(b, w, h):
    back(b, w, h, ORANGE)
    for i in range(3):
        y = 0.05 + 0.31 * i; b.fill(R(0.07, y, 0.93, y + 0.28), YELLOW, 0.035); b.stroke([(0.30, y + 0.17), (0.38, y + 0.10), (0.62, y + 0.10), (0.70, y + 0.17)], 0.035, BLACK, 0.1); [b.disc(x, y + 0.18, 0.032, WHITE, 0.018) for x in (0.30, 0.70)]
    frame(b, w, h, 0.045)


@pic("stove")
def _stove(b, w, h):
    back(b, w, h, NIGHT)
    for x, y, c in ((0.28, 0.72, CORAL), (0.72, 0.72, YELLOW), (0.28, 0.28, YELLOW), (0.72, 0.28, CORAL)):
        [b.disc(x, y, 0.19 - 0.055 * i, c if i % 2 == 0 else BLACK, 0.02 if i == 0 else 0) for i in range(4)]
    frame(b, w, h, 0.05)


@pic("oven")
def _oven(b, w, h):
    """The oven is a mouth, the knobs are its eyes."""
    back(b, w, h, TEAL); [b.eye(x, 0.84, 0.085, iris=YELLOW, look=(0.3, -0.3), line=0.025) for x in (0.24, 0.76)]; [b.disc(x, 0.84, 0.045, CORAL, 0.02) for x in (0.42, 0.58)]; m = R(0.12, 0.12, 0.88, 0.64); b.fill(m, "#7a1230", 0.045); b.clip = b.mask(m); b.fill([(0.12, 0.05), (0.2, 0.34), (0.3, 0.2), (0.42, 0.46), (0.52, 0.24), (0.64, 0.48), (0.74, 0.22), (0.84, 0.32), (0.88, 0.05)], ORANGE, 0.02); b.teeth([(0.88, 0.63), (0.12, 0.63)], 6, 0.13, BONE, 1, 0.022); b.clip = None; b.stroke([(0.2, 0.71), (0.8, 0.71)], 0.045, BLACK, 0); b.stroke([(0.2, 0.71), (0.8, 0.71)], 0.02, WHITE, 0); frame(b, w, h, 0.045)


# ================================================================================================= posters and small things
@pic("eyechart")
def _eyechart(b, w, h):
    """An eye test for animals: rows of little beasts instead of letters, smaller and smaller."""
    back(b, w, h, WHITE); cat_(b, 0.5, 0.73, 0.15, NIGHT, YELLOW, 0.025); fish(b, 0.34, 0.45, 0.10, CORAL, 0.022); b.eye(0.68, 0.45, 0.075, iris=TEAL, line=0.02)
    for i, x in enumerate((0.24, 0.42, 0.60, 0.78)):
        (star(b, x, 0.27, 0.06, YELLOW, 5, 0.018) if i % 2 else b.disc(x, 0.27, 0.045, VIOLET, 0.018))
    [b.disc(0.24 + 0.09 * i, 0.13, 0.018, BLACK, 0) for i in range(7)]; frame(b, w, h, 0.05)


@pic("toothposter")
def _toothposter(b, w, h):
    back(b, w, h, TEAL, "#0f7f86"); t = smooth([(0.24, 0.72), (0.36, 0.84), (0.50, 0.77), (0.64, 0.84), (0.76, 0.72), (0.72, 0.44), (0.64, 0.16), (0.55, 0.34), (0.45, 0.34), (0.36, 0.16), (0.28, 0.44)], 8); b.fill(t, WHITE, 0.05, shade=(LILAC, -40, 0.4, 0.06)); [b.eye(x, 0.60, 0.065, iris=BLACK, line=0.022) for x in (0.40, 0.60)]; smile(b, 0.5, 0.53, 0.10, 0.03); star(b, 0.82, 0.84, 0.08, YELLOW, 4, 0.022); frame(b, w, h, 0.05)


@pic("poppyposter")
def _poppyposter(b, w, h):
    back(b, w, h, YELLOW, ORANGE); b.limb([(0.5, 0.05), (0.46, 0.25), (0.5, 0.45)], [0.05, 0.04], TEAL, 0.03); b.fill([(0.47, 0.22), (0.24, 0.36), (0.20, 0.20)], TEAL, 0.03); [b.disc(0.5 + 0.19 * math.cos(a), 0.62 + 0.17 * math.sin(a), 0.17, CORAL, 0.04) for a in (0.5, 2.6, 3.9, 5.5)]; b.eye(0.5, 0.62, 0.13, iris=VIOLET, lid=0.4, lidc=PINK, line=0.03); frame(b, w, h, 0.05)


@pic("moonposter")
def _moonposter(b, w, h):
    back(b, w, h, VIOLET, DUSK); moon(b, 0.46, 0.52, 0.30, YELLOW, line=0.045); [star(b, x, y, r, WHITE, 4, 0) for x, y, r in ((0.80, 0.80, 0.07), (0.16, 0.84, 0.05), (0.84, 0.24, 0.05), (0.70, 0.60, 0.035))]; frame(b, w, h, 0.05)


@pic("chart")
def _chart(b, w, h):
    back(b, w, h, YELLOW); b.fill(R(0.10, 0.06, 0.90, 0.84), WHITE, 0.03); b.fill(R(0.32, 0.80, 0.68, 0.94), LILAC, 0.03); b.stroke([(0.16, 0.30), (0.32, 0.55), (0.42, 0.28), (0.55, 0.66), (0.66, 0.40), (0.84, 0.70)], 0.05, CORAL, 0.1); [b.stroke([(0.18, y), (0.82, y)], 0.02, BLACK, 0) for y in (0.14, 0.20)]; frame(b, w, h, 0.045)


@pic("clock")
def _clock(b, w, h):
    """No digits: at the top the moon, all round only ticks."""
    back(b, w, h, BLACK); b.disc(0.5, 0.5, 0.455, YELLOW, 0); b.disc(0.5, 0.5, 0.375, WHITE, 0.03); [b.stroke([(0.5 + 0.29 * math.cos(a), 0.5 + 0.29 * math.sin(a)), (0.5 + 0.34 * math.cos(a), 0.5 + 0.34 * math.sin(a))], 0.032, BLACK, 0) for a in np.linspace(0, 2 * math.pi, 13)[:-1]]; [b.eye(x, 0.57, 0.075, iris=CORAL, look=(0.4, 0.4), line=0.022) for x in (0.40, 0.60)]; b.stroke([(0.5, 0.45), (0.33, 0.33)], [0.06, 0.03], BLACK, 0); b.stroke([(0.5, 0.45), (0.72, 0.30)], [0.05, 0.02], BLACK, 0); b.disc(0.5, 0.45, 0.04, CORAL, 0.02)


@pic("gauges")
def _gauges(b, w, h):
    back(b, w, h, VIOLET); b.disc(0.5, 0.5, 0.43, YELLOW, 0.045); b.disc(0.5, 0.5, 0.34, WHITE, 0.035); b.clip = b.mask(oval(0.5, 0.5, 0.32)); b.fill([(0.5, 0.42), (1.0, 0.45), (0.9, 0.85), (0.70, 0.80)], CORAL, 0); b.clip = None; [b.stroke([(0.5 + 0.23 * math.cos(a), 0.47 + 0.23 * math.sin(a)), (0.5 + 0.30 * math.cos(a), 0.47 + 0.30 * math.sin(a))], 0.03, BLACK, 0) for a in np.radians([0, 36, 72, 108, 144, 180])]; b.stroke([(0.46, 0.38), (0.63, 0.67)], [0.06, 0.02], BLACK, 0); b.disc(0.5, 0.44, 0.05, BLACK, 0); smile(b, 0.5, 0.36, 0.13, 0.025)


@pic("phone")
def _phone(b, w, h):
    back(b, w, h, YELLOW, ORANGE); b.fill(smooth([(0.20, 0.14), (0.80, 0.14), (0.68, 0.60), (0.32, 0.60)], 5) * 0.4 + np.repeat(np.array([(0.20, 0.14), (0.80, 0.14), (0.68, 0.60), (0.32, 0.60)]), 5, 0) * 0.6, CORAL, 0.045); b.disc(0.5, 0.37, 0.17, WHITE, 0.035); [b.disc(0.5 + 0.105 * math.cos(a), 0.37 + 0.105 * math.sin(a), 0.026, BLACK, 0) for a in np.linspace(0, 2 * math.pi, 9)[:-1]]; b.limb([(0.16, 0.66), (0.30, 0.80), (0.70, 0.80), (0.84, 0.66)], [0.20, 0.12, 0.12, 0.20], CORAL, 0.045); frame(b, w, h, 0.05)


@pic("chairprint")
def _chairprint(b, w, h, q):
    c, d = ((CORAL, YELLOW), (TEAL, WHITE), (VIOLET, PINK))[q % 3]; back(b, w, h, c)
    if q == 0:
        moon(b, 0.47, 0.5, 0.25, d, line=0.04)
    elif q == 1:
        paw(b, 0.5, 0.5, 0.27, d, CORAL, 0.045)
    else:
        b.eye(0.5, 0.5, 0.24, iris=YELLOW, lid=0.32, lidc=d, line=0.045)
    for i in range(8):                                                       # the seam
        for x0, y0, x1, y1 in ((0.11 + 0.1 * i, 0.11, 0.17 + 0.1 * i, 0.11), (0.11 + 0.1 * i, 0.89, 0.17 + 0.1 * i, 0.89), (0.11, 0.11 + 0.1 * i, 0.11, 0.17 + 0.1 * i), (0.89, 0.11 + 0.1 * i, 0.89, 0.17 + 0.1 * i)):
            b.stroke([(x0, y0), (x1, y1)], 0.02, BLACK, 0)
    frame(b, w, h, 0.05)


@pic("cat")
def _cat(b, w, h):
    back(b, w, h, CORAL, "#c2284e"); b.fill(smooth([(0.14, 0.0), (0.22, 0.36), (0.5, 0.46), (0.78, 0.36), (0.86, 0.0)], 6), NIGHT, 0.045); b.fill([(0.36, 0.30), (0.5, 0.24), (0.64, 0.30), (0.64, 0.14), (0.5, 0.20), (0.36, 0.14)], YELLOW, 0.03); cat_(b, 0.5, 0.56, 0.24, NIGHT, YELLOW, 0.04); frame(b, w, h, 0.05)


@pic("bones")
def _bones(b, w, h):
    back(b, w, h, TEAL, "#0f7f86"); bone(b, 0.22, 0.24, 0.78, 0.70, 0.13, WHITE, 0.04); bone(b, 0.22, 0.70, 0.78, 0.24, 0.13, WHITE, 0.04); heart(b, 0.5, 0.80, 0.10, CORAL, 0.03); frame(b, w, h, 0.05)


@pic("handposter")
def _handposter(b, w, h):
    back(b, w, h, LILAC, VIOLET); b.fill(R(0.38, -0.1, 0.64, 0.22), YELLOW, 0.04)
    for a, l, x in ((118, 0.30, 0.37), (98, 0.36, 0.46), (82, 0.36, 0.55), (64, 0.30, 0.64)):
        b.limb([(x, 0.42), (x + l * math.cos(math.radians(a)) * 0.6, 0.42 + l * 0.6), (x + l * math.cos(math.radians(a)), 0.42 + l * 1.05)], [0.10, 0.095, 0.08], PINK, 0.04)
    b.limb([(0.64, 0.28), (0.78, 0.36), (0.84, 0.48)], [0.13, 0.11, 0.09], PINK, 0.04); b.disc(0.51, 0.35, 0.19, PINK, 0.04, ry=0.18); b.fill(oval(0.505, 0.42, 0.13, 0.10), PINK, 0); b.eye(0.51, 0.36, 0.10, iris=TEAL, line=0.03); frame(b, w, h, 0.05)


@pic("sea")
def _sea(b, w, h):
    back(b, w, h, YELLOW, ORANGE); b.disc(0.70, 0.70, 0.13, CORAL, 0.035); b.fill([(0, 0), (1, 0), (1, 0.42), (0.86, 0.50), (0.70, 0.42), (0.54, 0.50), (0.36, 0.42), (0.18, 0.50), (0, 0.42)], TEAL, 0.04); b.fill(smooth([(0.10, 0.30), (0.22, 0.52), (0.44, 0.52), (0.60, 0.36), (0.72, 0.42), (0.80, 0.56), (0.70, 0.60), (0.88, 0.66), (0.92, 0.50), (0.82, 0.30), (0.60, 0.16), (0.28, 0.16)], 8), VIOLET, 0.045); b.eye(0.25, 0.38, 0.055, iris=YELLOW, line=0.02); b.stroke([(0.12, 0.28), (0.28, 0.24), (0.40, 0.28)], 0.025, BLACK, 0.1); [b.stroke(smooth([(0.32, 0.56), (0.32 + s * 0.02, 0.68), (0.32 + s * 0.10, 0.72), (0.32 + s * 0.13, 0.65)], 6, False), 0.03, WHITE, 0) for s in (-1, 1)]; frame(b, w, h, 0.05)


@pic("tv")
def _tv(b, w, h):
    back(b, w, h, ORANGE); b.fill(smooth(R(0.10, 0.20, 0.74, 0.88), 6) * 0.3 + np.repeat(np.array(R(0.10, 0.20, 0.74, 0.88)), 6, 0) * 0.7, NIGHT, 0.045); b.eye(0.42, 0.54, 0.17, iris=LIME, ball=LILAC, slit=True, line=0.035); b.stroke([(0.17, 0.66), (0.24, 0.80)], 0.03, WHITE, 0); [b.disc(0.86, y, 0.05, c, 0.022) for y, c in ((0.78, WHITE), (0.62, CORAL))]; [b.stroke([(0.80, y), (0.92, y)], 0.024, BLACK, 0) for y in (0.30, 0.37, 0.44)]; [b.fill(R(x, 0.04, x + 0.10, 0.12), BLACK, 0) for x in (0.18, 0.70)]; frame(b, w, h, 0.045)


@pic("paper")
def _paper(b, w, h):
    back(b, w, h, WHITE); b.fill(R(0.10, 0.52, 0.52, 0.90), PINK, 0.03); cat_(b, 0.31, 0.68, 0.11, NIGHT, YELLOW, 0.02); [b.stroke([(0.60, y), (0.90, y)], 0.03, BLACK, 0.1) for y in (0.86, 0.76, 0.66, 0.56)]; [b.stroke([(0.10, y), (0.90 - 0.2 * (i % 2), y)], 0.03, BLACK, 0.1) for i, y in enumerate((0.42, 0.32, 0.22, 0.12))]; frame(b, w, h, 0.04)


@pic("books")
def _books(b, w, h):
    back(b, w, h, NIGHT)
    for j, y in enumerate((0.06, 0.53)):
        x = 0.05
        for i, (q, t) in enumerate(((0.13, 0.38), (0.10, 0.32), (0.16, 0.40), (0.09, 0.35), (0.14, 0.30), (0.12, 0.39), (0.14, 0.34))):
            b.fill(R(x, y, x + q, y + t), (CORAL, YELLOW, TEAL, BONE, LILAC, ORANGE, PINK)[(i + 3 * j) % 7], 0.026); b.stroke([(x + 0.02, y + t * 0.75), (x + q - 0.02, y + t * 0.75)], 0.02, BLACK, 0); x += q
        b.fill(R(0, y - 0.05, 1, y), YELLOW, 0.022)
    frame(b, w, h, 0.045)


@pic("case")
def _case(b, w, h, q=0):
    c, d = ((TEAL, YELLOW), (NIGHT, CORAL), (CORAL, YELLOW))[q % 3]; back(b, w, h, c, {TEAL: "#0f7f86", NIGHT: BLACK, CORAL: "#c2284e"}[c]); b.stroke([(0.0, 0.60), (1.0, 0.60)], 0.05, BLACK, 0); [b.fill([(x0, y0), (x0 + sx * 0.20, y0), (x0, y0 + sy * 0.20)], d, 0.035) for x0, y0, sx, sy in ((0.03, 0.03, 1, 1), (0.97, 0.03, -1, 1), (0.03, 0.97, 1, -1), (0.97, 0.97, -1, -1))]; [b.fill(R(x - 0.06, 0.52, x + 0.06, 0.68), d, 0.03) for x in (0.28, 0.72)]
    if q == 0:
        b.eye(0.5, 0.33, 0.12, iris=CORAL, lid=0.35, lidc=PINK, line=0.035)
    elif q == 1:
        star(b, 0.5, 0.32, 0.13, YELLOW, 5, 0.03)
    else:
        heart(b, 0.5, 0.33, 0.13, WHITE, 0.03)
    frame(b, w, h, 0.05)


@pic("eyeposter")
def _eyeposter(b, w, h):
    back(b, w, h, YELLOW); b.rays(0.5, 0.5, 14, 0.0, 1.0, CORAL, 2, 0.5); b.fill(smooth([(0.08, 0.5), (0.30, 0.74), (0.5, 0.80), (0.70, 0.74), (0.92, 0.5), (0.70, 0.26), (0.5, 0.20), (0.30, 0.26)], 6), WHITE, 0.05); b.disc(0.5, 0.5, 0.20, TEAL, 0.04); b.disc(0.5, 0.5, 0.10, BLACK, 0); b.disc(0.57, 0.58, 0.045, WHITE, 0); frame(b, w, h, 0.05)


@pic("pianokeys")
def _pianokeys(b, w, h):
    back(b, w, h, WHITE); n = 15; [b.stroke([(w * i / n, 0), (w * i / n, h)], 0.028, BLACK, 0) for i in range(n + 1)]; [b.fill(R(w * i / n - 0.042, h * 0.38, w * i / n + 0.042, h), BLACK, 0) for i in range(1, n) if i % 7 not in (0, 3)]; b.fill(R(w * 6 / n + 0.02, 0.05, w * 7 / n - 0.02, 0.34), YELLOW, 0); frame(b, w, h, 0.05)


@pic("rug")
def _rug(b, w, h):
    """A round-eyed moon rug with a fringe of teeth."""
    back(b, w, h, CORAL); c, m = w / 2, h / 2; b.fill(R(0.14, 0.14, w - 0.14, h - 0.14), VIOLET, 0.05); b.teeth([(0.14, 0.14), (w - 0.14, 0.14)], 12, 0.15, YELLOW, 1, 0.025); b.teeth([(w - 0.14, h - 0.14), (0.14, h - 0.14)], 12, 0.15, YELLOW, 1, 0.025); b.rays(c, m, 16, 0.4, 0.80, PINK, 3, 0.5); b.disc(c, m, 0.50, BONE, 0.055); b.eye(c, m, 0.34, iris=YELLOW, lid=0.25, lidc=TEAL, line=0.05); [star(b, x, y, 0.11, WHITE, 4, 0.025) for x in (0.42, w - 0.42) for y in (0.46, h - 0.46)]; frame(b, w, h, 0.05)


@pic("face")
def _face(b, w, h):
    """Goes once round a balloon or a head: a face on both sides; white takes the color."""
    b.fill(R(-1, -1, w + 1, h + 1), "#ffffff", 0); b.dots(lambda x, y: np.clip(0.55 - y / h, 0, 1) * 1.6, "#9a93b8", 0.05)
    for c in (0.25 * w, 0.75 * w):
        [b.eye(c + s * 0.13, h * 0.58, 0.105, iris=BLACK, look=(0.2, -0.1), line=0.034) for s in (-1, 1)]; b.stroke(oval(c, h * 0.43, 0.15, 0.12, 0, 14, 200, 340), 0.042, BLACK, 0.1); b.disc(c - 0.22, h * 0.80, 0.05, "#ffffff", 0)
    b.fill(R(-1, -1, w + 1, h * 0.04), BLACK, 0)


# ================================================================================================= light boxes, windows, screens
def film(b, w, h, c=DUSK, d=VIOLET):
    back(b, w, h, c); b.dots(lambda x, y: np.clip(1.05 - np.hypot((x - w / 2) / w, (y - h / 2) / h) * 1.9, 0, 1) * 0.8, d, 0.10)


@pic("film")
def _film(b, w, h, q):
    """What the night shift found inside its patients."""
    c, d = ((DUSK, VIOLET), ("#0a4a56", "#14907f"), ("#5a1040", "#a8205a"), (DUSK, "#2f6ee0"))[q % 4]; film(b, w, h, c, d); X, Y = w / 2, h / 2; I = "#dffcff"
    if q == 0:                                                               # an owl's skull
        b.fill(smooth([(0.45, 1.55), (1.0, 1.72), (1.55, 1.55), (1.62, 1.05), (1.25, 0.62), (1.0, 0.24), (0.75, 0.62), (0.38, 1.05)], 8), I, 0.06); [b.disc(X + s * 0.31, 1.16, 0.23, BLACK, 0) for s in (-1, 1)]; [b.disc(X + s * 0.31, 1.16, 0.10, YELLOW, 0) for s in (-1, 1)]; b.fill([(0.86, 0.80), (1.14, 0.80), (1.0, 0.36)], YELLOW, 0.05)
    elif q == 1:                                                             # a fish that swallowed a key
        fishbone(b, 0.42, 1.36, 1.0, 0.42, I, 0.05); b.stroke(np.concatenate([oval(0.80, 0.42, 0.12), oval(0.80, 0.42, 0.12)[:1]]), 0.09, YELLOW, 0); b.stroke([(0.92, 0.42), (1.36, 0.42), (1.36, 0.30)], 0.09, YELLOW, 0); b.stroke([(1.22, 0.42), (1.22, 0.30)], 0.08, YELLOW, 0)
    elif q == 2:                                                             # a hand with a ring
        for a, l, x in ((112, 0.62, 0.72), (96, 0.74, 0.90), (82, 0.72, 1.10), (66, 0.58, 1.28)):
            ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a)); [bone(b, x + ca * l * t, 0.92 + sa * l * t, x + ca * l * (t + 0.38), 0.92 + sa * l * (t + 0.38), 0.085, I, 0.03) for t in (0.0, 0.52)]
        bone(b, 1.36, 0.70, 1.66, 0.94, 0.09, I, 0.03); [bone(b, 1.0 + s * 0.14, 0.12, 1.0 + s * 0.10, 0.52, 0.11, I, 0.03) for s in (-1, 1)]; [b.disc(x, y, 0.11, I, 0.035) for x, y in ((0.82, 0.70), (1.02, 0.66), (1.20, 0.72))]; b.stroke(oval(0.905, 1.17, 0.10, 0.05), 0.07, YELLOW, 0); star(b, 0.90, 1.27, 0.09, CORAL, 4, 0.02)
    elif q == 3:                                                             # a snake with a mouse inside
        t = np.linspace(0, 1, 60); p = np.stack([0.35 + 1.3 * t, 1.0 + 0.48 * np.sin(t * 5.6)], 1); b.stroke(p, [0.10, 0.22, 0.22, 0.18], BLACK, 0); b.stroke(p, [0.04, 0.13, 0.13, 0.10], I, 0); [b.stroke([p[i] + (-0.10, 0.16), p[i], p[i] + (0.10, -0.16)], 0.045, I, 0) for i in range(6, 54, 5)]; b.disc(p[-1][0] - 0.02, p[-1][1], 0.17, I, 0.05, ry=0.13); b.disc(p[-1][0] + 0.02, p[-1][1] + 0.03, 0.045, BLACK, 0); b.disc(0.92, 0.94, 0.19, YELLOW, 0.05, ry=0.13); [b.disc(x, 1.06, 0.075, YELLOW, 0.04) for x in (0.98, 1.10)]; b.stroke([(0.74, 0.92), (0.60, 0.84)], 0.035, YELLOW, 0)
    elif q == 4:                                                             # ribs with a clock for a heart
        b.stroke([(X, 0.18), (X, 1.82)], 0.17, BLACK, 0); b.stroke([(X, 0.2), (X, 1.8)], 0.10, I, 0)
        for i in range(5):
            y = 1.52 - 0.25 * i; r = 0.46 + 0.05 * i; [b.stroke(oval(X + s * 0.02, y - 0.05, r, 0.20, 0, 16, 10 if s > 0 else 170, 88 if s > 0 else 92), z, c2, 0) for z, c2 in ((0.15, BLACK), (0.085, I)) for s in (-1, 1)]
        heart(b, X + 0.16, 0.98, 0.21, CORAL, 0.05)
    elif q == 5:                                                             # a snail
        b.fill(smooth([(0.30, 0.42), (1.45, 0.42), (1.66, 0.80), (1.50, 0.96), (1.34, 0.66), (0.5, 0.60)], 8), I, 0.05); t = np.linspace(0, 4.4 * math.pi, 90); r = 0.52 * (1 - t / t[-1] * 0.92); p = np.stack([0.86 + r * np.cos(t), 0.98 + r * np.sin(t)], 1); b.disc(0.86, 0.98, 0.52, YELLOW, 0.055); b.stroke(p, [0.07, 0.04], BLACK, 0); [b.stroke([(1.56, 0.92), (1.52 + 0.17 * s, 1.24)], 0.05, I, 0) for s in (0, 1)]; [b.eye(1.52 + 0.17 * s, 1.30, 0.07, iris=CORAL, line=0.025) for s in (0, 1)]
    elif q == 6:                                                             # a frog with a crown
        b.disc(X, 0.82, 0.52, I, 0.055, ry=0.42); [b.eye(X + s * 0.32, 1.22, 0.17, iris=LIME, line=0.045) for s in (-1, 1)]; b.stroke(oval(X, 0.86, 0.34, 0.22, 0, 18, 195, 345), 0.055, BLACK, 0.1); b.fill([(0.72, 1.40), (0.66, 1.72), (0.86, 1.56), (1.0, 1.80), (1.14, 1.56), (1.34, 1.72), (1.28, 1.40)], YELLOW, 0.045)
    else:                                                                    # a bat, hanging
        b.fill([(X, 1.22), (0.52, 1.52), (0.24, 1.05), (0.44, 0.98), (0.56, 0.72), (0.76, 0.86), (X, 0.52), (1.24, 0.86), (1.44, 0.72), (1.56, 0.98), (1.76, 1.05), (1.48, 1.52)], I, 0.055); b.disc(X, 1.02, 0.23, I, 0.05, ry=0.28); [b.fill([(X + s * 0.05, 1.24), (X + s * 0.20, 1.50), (X + s * 0.22, 1.18)], I, 0.045) for s in (-1, 1)]; [b.disc(X + s * 0.09, 1.08, 0.05, CORAL, 0.02) for s in (-1, 1)]; b.teeth([(X + 0.08, 0.94), (X - 0.08, 0.94)], 2, 0.08, WHITE, 1, 0.018)
    b.stroke([(0.16, 1.78), (0.55, 1.78)], 0.04, WHITE, 0.1); frame(b, w, h, 0.06)


@pic("nightwin")
def _nightwin(b, w, h):
    """The window: a city of teeth under a moon that is awake."""
    back(b, w, h, VIOLET, DUSK); b.disc(1.47, 2.9, 0.36, YELLOW, 0.06); [b.eye(1.35 + 0.24 * i, 2.97, 0.095, iris=CORAL, look=(-0.4, -0.4), line=0.03) for i in (0, 1)]; smile(b, 1.47, 2.80, 0.14, 0.045); [star(b, x, y, 0.09, WHITE, 4, 0) for x, y in ((0.35, 3.5), (0.45, 2.5), (1.72, 3.65), (1.7, 2.1), (0.28, 1.9))]
    for i, (x, t) in enumerate(((0.0, 1.3), (0.38, 0.9), (0.8, 1.55), (1.2, 1.05), (1.6, 1.4))):
        b.fill([(x, -0.1), (x + 0.42, -0.1), (x + 0.42, t), (x + 0.21, t + 0.35), (x, t)], NIGHT, 0.05, BLACK); [b.fill(R(x + 0.12, y, x + 0.28, y + 0.16), YELLOW if (i + int(y * 5)) % 3 else CORAL, 0) for y in np.arange(0.25, t - 0.15, 0.36)]
    b.stroke([(w / 2, 0), (w / 2, h)], 0.16, BLACK, 0); b.stroke([(0, 1.95), (w, 1.95)], 0.16, BLACK, 0); b.stroke([(w / 2, 0), (w / 2, h)], 0.08, BONE, 0); b.stroke([(0, 1.95), (w, 1.95)], 0.08, BONE, 0); frame(b, w, h, 0.13); frame(b, w, h, 0.09, BONE); frame(b, w, h, 0.03)


@pic("calls")
def _calls(b, w, h):
    """The nurse's board: a lamp for every bed, each with a small patient."""
    back(b, w, h, NIGHT); r = np.random.default_rng(2)
    for i in range(6):
        for j in range(3):
            x, y = 0.40 + 0.64 * i, 0.36 + 0.63 * j; on = r.random() < 0.6; c = (YELLOW, CORAL, LIME, SKY)[int(r.integers(4))] if on else "#3a2f78"; b.fill(R(x - 0.27, y - 0.26, x + 0.27, y + 0.26), c, 0.045)
            if on:
                [b.disc(x + s * 0.10, y + 0.06, 0.045, BLACK, 0) for s in (-1, 1)]; (smile(b, x, y - 0.02, 0.11, 0.035) if r.random() < 0.5 else b.disc(x, y - 0.11, 0.055, BLACK, 0))
            else:
                [b.stroke([(x + s * 0.10 - 0.05, y + 0.03), (x + s * 0.10 + 0.05, y + 0.03)], 0.035, BLACK, 0) for s in (-1, 1)]
    frame(b, w, h, 0.07)


@pic("wave")
def _wave(b, w, h):
    back(b, w, h, "#0a4a3a"); [b.stroke([(x, 0), (x, h)], 0.02, "#17806f", 0) for x in np.arange(0.25, w, 0.25)]; [b.stroke([(0, y), (w, y)], 0.02, "#17806f", 0) for y in np.arange(0.25, h, 0.25)]; b.stroke([(0.1, 0.9), (0.6, 0.9), (0.72, 1.15), (0.86, 0.45), (1.0, 1.65), (1.16, 0.7), (1.26, 0.9), (1.9, 0.9)], 0.09, LIME, 0.1); frame(b, w, h, 0.09)


@pic("moonshow")
def _moonshow(b, w, h):
    back(b, w, h, VIOLET, DUSK); moon(b, 0.95, 1.0, 0.62, YELLOW, line=0.08); [star(b, x, y, 0.13, WHITE, 4, 0) for x, y in ((1.62, 1.6), (0.30, 1.72), (1.68, 0.42))]; frame(b, w, h, 0.09)


@pic("moonlamp")
def _moonlamp(b, w, h):
    """A round lamp is a sleeping moon (once round the globe: two faces)."""
    b.fill(R(-1, -1, w + 1, h + 1), "#fff0b8", 0); b.dots(lambda x, y: np.clip(0.62 - y / h, 0, 1) * 1.3, "#ffb84a", 0.11)
    for c in (0.25 * w, 0.75 * w):
        [b.stroke(oval(c + s * 0.32, h * 0.55, 0.19, None, 0, 12, 200, 340), 0.085, BLACK, 0.1) for s in (-1, 1)]; b.stroke(oval(c, h * 0.40, 0.20, 0.14, 0, 12, 200, 340), 0.08, BLACK, 0.1); [b.disc(c + s * 0.52, h * 0.42, 0.10, CORAL, 0) for s in (-1, 1)]


@pic("fire")
def _fire(b, w, h):
    back(b, w, h, "#7a1230"); b.fill([(0.1, 0), (0.2, 0.9), (0.45, 0.6), (0.7, 1.6), (1.0, 0.9), (1.3, 1.8), (1.5, 0.8), (1.8, 1.1), (1.9, 0)], CORAL, 0.06); b.fill([(0.35, 0), (0.45, 0.5), (0.7, 0.35), (0.9, 0.95), (1.1, 0.4), (1.35, 1.0), (1.5, 0.35), (1.65, 0)], YELLOW, 0.05); [b.disc(x, 0.32, 0.07, BLACK, 0) for x in (0.85, 1.2)]; frame(b, w, h, 0.08)


@pic("static")
def _static(b, w, h, q=0):
    back(b, w, h, NIGHT); r = np.random.default_rng(q)
    for i in range(9):
        y = 0.1 + 0.21 * i; x = np.linspace(0, w, 24); b.stroke(np.stack([x, y + r.uniform(-0.05, 0.05, 24)], 1), 0.09, (LILAC, WHITE, SKY)[i % 3], 0.4)
    [b.eye(x, 1.05, 0.26, iris=CORAL if q == 0 else LIME, look=(0.2, 0), line=0.06) for x in (0.66, 1.34)]; frame(b, w, h, 0.09)


# ================================================================================================= cutouts (alpha)
@pic("mesh")
def _mesh(b, w, h):
    n = 9
    for c, t in ((BLACK, 0.085), (YELLOW, 0.036)):
        for i in range(-n, n + 1):
            x = i * w / n; b.stroke([(x, 0), (x + w, h)], t, c, 0); b.stroke([(x, h), (x + w, 0)], t, c, 0)


@pic("papers")
def _papers(b, w, h):
    r = np.random.default_rng(5)
    for i in range(7):
        x, y = ((0.42, 0.40), (1.05, 0.36), (1.62, 0.50), (0.68, 1.02), (1.40, 1.08), (0.40, 1.60), (1.12, 1.62))[i]; a = r.uniform(0, math.pi); c, s = math.cos(a), math.sin(a); T = lambda q: [(x + u * c - v * s, y + u * s + v * c) for u, v in q]      # noqa: E731
        b.fill(T(R(-0.17, -0.23, 0.17, 0.23)), (WHITE, WHITE, YELLOW, PINK)[i % 4], 0.035); (b.disc(x, y, 0.07, (CORAL, TEAL, VIOLET)[i % 3], 0.02) if i % 3 == 0 else [b.stroke(T([(-0.11, v), (0.11, v)]), 0.025, BLACK, 0) for v in (-0.12, 0.0, 0.12)])


@pic("bouquet")
def _bouquet(b, w, h, q):
    """Flowers that watch who is visiting."""
    cs = ((CORAL, YELLOW), (PINK, VIOLET), (YELLOW, CORAL))[q % 3]; r = np.random.default_rng(30 + q); pts = [(0.42, 1.30), (1.0, 1.60), (1.56, 1.26), (0.72, 0.92), (1.30, 0.94)]
    for x, y in pts:
        b.stroke(smooth([(1.0, 0.05), ((x + 1) / 2 + 0.05, y * 0.5), (x, y)], 8, False), 0.11, BLACK, 0); b.stroke(smooth([(1.0, 0.05), ((x + 1) / 2 + 0.05, y * 0.5), (x, y)], 8, False), 0.05, TEAL, 0)
    for s in (-1, 1):
        b.fill(smooth([(1.0, 0.30), (1.0 + s * 0.35, 0.62), (1.0 + s * 0.80, 0.60), (1.0 + s * 0.50, 0.30)], 6), TEAL, 0.045)
    for i, (x, y) in enumerate(pts):
        R_ = r.uniform(0.25, 0.31); c = cs[i % 2]; n = 6; [b.disc(x + R_ * 0.62 * math.cos(6.283 * j / n + i), y + R_ * 0.62 * math.sin(6.283 * j / n + i), R_ * 0.46, c, 0.045) for j in range(n)]; b.eye(x, y, R_ * 0.46, iris=BLACK, look=(r.uniform(-0.5, 0.5), 0.1), line=0.035) if i % 2 == 0 else b.disc(x, y, R_ * 0.40, WHITE if c != WHITE else YELLOW, 0.035)


@pic("shadow")
def _shadow(b, w, h):
    """Somebody behind the curtain: only the outline of a very tall hare."""
    c = NIGHT; b.fill(smooth([(0.62, 0.0), (0.58, 0.7), (0.70, 1.02), (0.72, 1.32), (0.62, 1.90), (0.80, 1.88), (0.92, 1.46), (1.08, 1.46), (1.20, 1.88), (1.38, 1.90), (1.28, 1.32), (1.30, 1.02), (1.42, 0.7), (1.38, 0.0)], 8), c, 0); [b.disc(1.0 + s * 0.12, 1.22, 0.05, YELLOW, 0) for s in (-1, 1)]; [b.limb([(1.0 + s * 0.35, 0.80), (1.0 + s * 0.62, 0.66), (1.0 + s * 0.52, 0.98)], [0.16, 0.13, 0.13], c, 0) for s in (-1, 1)]


@pic("shards")
def _shards(b, w, h):
    r = np.random.default_rng(9)
    for i in range(16):
        x, y, s, a = 0.3 + 0.46 * (i % 4) + r.uniform(-0.1, 0.1), 0.3 + 0.46 * (i // 4) + r.uniform(-0.1, 0.1), r.uniform(0.10, 0.22), r.uniform(0, 6); b.fill([(x + s * math.cos(a), y + s * math.sin(a)), (x + 0.6 * s * math.cos(a + 2.0), y + 0.6 * s * math.sin(a + 2.0)), (x + 0.9 * s * math.cos(a + 3.9), y + 0.9 * s * math.sin(a + 3.9))], (WHITE, SKY, LILAC)[i % 3], 0.035)


@pic("foot")
def _foot(b, w, h):
    b.fill(smooth([(0.40, 0.14), (0.62, 0.16), (0.64, 0.42), (0.72, 0.66), (0.50, 0.76), (0.30, 0.68), (0.40, 0.42)], 8), CORAL, 0.04); [b.disc(0.30 + 0.105 * i, 0.83 + 0.03 * math.sin(i), 0.062 - 0.005 * i, CORAL, 0.03) for i in range(5)]


@pic("palmprint")
def _palmprint(b, w, h):
    paw(b, 0.5, 0.45, 0.34, CORAL, YELLOW, 0.04)


@pic("splat")
def _splat(b, w, h, q):
    r = np.random.default_rng(60 + q); c = (CORAL, VIOLET, TEAL, YELLOW, PINK)[q % 5]; n = 11; t = np.linspace(0, 2 * math.pi, n, endpoint=False); p = [(0.5 + (0.40 if i % 2 else 0.20) * r.uniform(0.8, 1.05) * math.cos(a), 0.5 + (0.40 if i % 2 else 0.20) * r.uniform(0.8, 1.05) * math.sin(a)) for i, a in enumerate(t)]; b.fill(smooth(p, 8), c, 0.04); [b.eye(0.5 + s * 0.085, 0.53, 0.06, iris=BLACK, line=0.02) for s in (-1, 1)]


@pic("eyemark")
def _eyemark(b, w, h):
    b.fill(smooth([(0.06, 0.5), (0.30, 0.74), (0.5, 0.79), (0.70, 0.74), (0.94, 0.5), (0.70, 0.26), (0.5, 0.21), (0.30, 0.26)], 6), WHITE, 0.055); b.disc(0.5, 0.5, 0.19, TEAL, 0.04); b.disc(0.5, 0.5, 0.09, BLACK, 0)


@pic("crown")
def _crown(b, w, h):
    b.fill([(0.14, 0.24), (0.08, 0.74), (0.32, 0.52), (0.5, 0.86), (0.68, 0.52), (0.92, 0.74), (0.86, 0.24)], YELLOW, 0.055); [b.disc(x, 0.36, 0.045, CORAL, 0.022) for x in (0.30, 0.5, 0.70)]


@pic("catmark")
def _catmark(b, w, h):
    cat_(b, 0.5, 0.46, 0.33, NIGHT, YELLOW, 0.045)


@pic("skull")
def _skull(b, w, h):
    b.fill(smooth([(0.20, 0.60), (0.30, 0.86), (0.5, 0.92), (0.70, 0.86), (0.80, 0.60), (0.68, 0.40), (0.66, 0.16), (0.34, 0.16), (0.32, 0.40)], 8), WHITE, 0.055); [b.disc(x, 0.60, 0.10, BLACK, 0) for x in (0.37, 0.63)]; b.fill([(0.46, 0.44), (0.54, 0.44), (0.5, 0.52)], BLACK, 0); [b.stroke([(x, 0.16), (x, 0.30)], 0.03, BLACK, 0) for x in (0.42, 0.5, 0.58)]


@pic("cards")
def _cards(b, w, h):
    for i, (x, y, a) in enumerate(((0.32, 0.40, 0.5), (0.62, 0.62, -0.35), (0.66, 0.28, 1.2))):
        x, y = x * w, y * w; c, s = math.cos(a), math.sin(a); b.fill([(x + (u * c - v * s) * w, y + (u * s + v * c) * w) for u, v in R(-0.13, -0.19, 0.13, 0.19)], WHITE, 0.035 * w); (heart(b, x, y, 0.08 * w, CORAL, 0.02 * w) if i % 2 == 0 else star(b, x, y, 0.09 * w, VIOLET, 4, 0.02 * w))


@pic("tapex")
def _tapex(b, w, h):
    [b.stroke([(0.14, 0.14 + 0.72 * i), (0.86, 0.86 - 0.72 * i)], t, c, 0) for i in (0, 1) for t, c in ((0.21, BLACK), (0.13, YELLOW))]


# ================================================================================================= the hotel of the bugs
def bug(b, x, y, r, c=CORAL, line=L, turn=0.0, eyes=True, dots=True):
    """A round beetle from above, head toward 'turn' degrees."""
    a = math.radians(turn); u, v = np.array([math.cos(a), math.sin(a)]), np.array([-math.sin(a), math.cos(a)]); o = np.array([x, y], float)
    for s in (-1, 1):
        for i, q in enumerate((0.55, 0.0, -0.55)):
            b.stroke([o + u * q * r, o + u * (q * 1.2 + 0.05) * r + v * s * 1.10 * r, o + u * (q * 1.5 - 0.10) * r + v * s * 1.42 * r], line * 1.1, BLACK, 0.2)
        b.stroke([o + u * 1.05 * r + v * s * 0.2 * r, o + u * 1.45 * r + v * s * 0.45 * r], line * 0.9, BLACK, 0.2); b.disc(*(o + u * 1.48 * r + v * s * 0.47 * r), line * 1.0, BLACK, 0)
    b.disc(*(o + u * 0.95 * r), 0.46 * r, BLACK, 0); b.disc(x, y, r, c, line); b.stroke([o + u * 0.75 * r, o - u * r], line * 0.8, BLACK, 0)
    if dots:
        [b.disc(*(o + u * q * r + v * s * t * r), 0.17 * r, BLACK, 0) for s in (-1, 1) for q, t in ((0.35, 0.50), (-0.35, 0.42))]
    if eyes:
        [b.disc(*(o + u * 1.12 * r + v * s * 0.24 * r), 0.16 * r, WHITE, 0) for s in (-1, 1)]; [b.disc(*(o + u * 1.17 * r + v * s * 0.24 * r), 0.075 * r, BLACK, 0) for s in (-1, 1)]


def flyface(b, x, y, r, c=TEAL, eye=CORAL, line=L, smile_=True):
    """A fly from the front: mostly eyes."""
    b.disc(x, y - 0.1 * r, 0.72 * r, c, line, ry=0.80 * r)
    for s in (-1, 1):
        b.stroke([(x + s * 0.18 * r, y + 0.55 * r), (x + s * 0.30 * r, y + 1.05 * r), (x + s * 0.55 * r, y + 1.18 * r)], line * 1.1, BLACK, 0.2); b.disc(x + s * 0.55 * r, y + 0.22 * r, 0.50 * r, eye, line, ry=0.58 * r); b.disc(x + s * 0.68 * r, y + 0.42 * r, 0.13 * r, WHITE, 0); b.disc(x + s * 0.42 * r, y + 0.10 * r, 0.15 * r, BLACK, 0)
    if smile_:
        smile(b, x, y - 0.38 * r, 0.30 * r, line)


@pic("amp4")
def _amp4(b, w, h):
    """Four loudspeakers: two are eyes, one hums, one shouts."""
    back(b, w, h, NIGHT); b.fill(R(0.10, 0.10, w - 0.10, h - 0.10), "#5a45b8", 0.05); b.clip = b.mask(R(0.10, 0.10, w - 0.10, h - 0.10)); b.dots(lambda x, y: np.clip((x + 2 - y - 1.2) / 2.4, 0, 1), DUSK, 0.09); b.clip = None
    for x in (0.55, 1.45):
        b.disc(x, 1.45, 0.38, BLACK, 0); b.eye(x, 1.45, 0.33, iris=YELLOW, look=(0.25 if x < 1 else -0.25, -0.3), lid=0.22, lidc=CORAL, line=0.05)
    for x, c in ((0.55, CORAL), (1.45, YELLOW)):
        b.disc(x, 0.55, 0.38, BLACK, 0); b.disc(x, 0.55, 0.32, c, 0.045); b.disc(x, 0.55, 0.20, BLACK, 0); b.disc(x, 0.55, 0.11, c, 0)
    [b.disc(x, y, 0.045, WHITE, 0.022) for x in (0.18, w - 0.18) for y in (0.18, h - 0.18)]; frame(b, w, h, 0.06)


@pic("amphead")
def _amphead(b, w, h):
    back(b, w, h, CORAL); b.fill(R(0.09, 0.40, w - 0.09, h - 0.10), NIGHT, 0.045); [b.eye(x, 0.66, 0.15, iris=LIME, look=(0.2, -0.3), line=0.035) for x in (0.62, 1.38)]; b.teeth([(1.20, 0.52), (0.80, 0.52)], 3, 0.09, WHITE, 1, 0.02)
    [b.disc(0.24 + 0.25 * i, 0.22, 0.075, (YELLOW, WHITE, TEAL)[i % 3], 0.03) for i in range(7)]; [b.stroke([(0.24 + 0.25 * i, 0.22), (0.24 + 0.25 * i + 0.05 * math.cos(i * 1.7), 0.22 + 0.055)], 0.024, BLACK, 0) for i in range(7)]; frame(b, w, h, 0.055)


@pic("kick")
def _kick(b, w, h):
    b.fill(R(-1, -1, 2, 2), WHITE, 0); b.disc(0.5, 0.5, 0.50, YELLOW, 0.05); b.disc(0.5, 0.5, 0.41, WHITE, 0.04); bug(b, 0.5, 0.46, 0.19, CORAL, 0.035, 90)


@pic("keys")
def _keys(b, w, h):
    """The porter's board: a pigeonhole for every room, in some of them lives the key."""
    back(b, w, h, "#b5622a"); n, m = 5, 4; r = np.random.default_rng(12); H, W = (h - 0.12) / m, (w - 0.12) / n
    for j in range(m):
        for i in range(n):
            x, y = 0.06 + W * i, 0.06 + H * j; k = int(r.integers(6)); b.fill(R(x + 0.03, y + 0.03, x + W - 0.03, y + H - 0.03), (NIGHT, "#3a1f6e")[(i + j) % 2], 0.03); cx, cy = x + W / 2, y + H / 2
            if k == 0:
                [b.eye(cx + s * 0.075, cy, 0.062, iris=YELLOW, ball=YELLOW, slit=True, line=0.018) for s in (-1, 1)]
            elif k == 1:
                [b.fill([(cx - 0.12 + 0.05 * q, y + 0.05), (cx + 0.06 + 0.05 * q, y + 0.05), (cx + 0.09 + 0.05 * q, y + 0.30), (cx - 0.09 + 0.05 * q, y + 0.30)], (PINK, WHITE)[q], 0.02) for q in (0, 1)]
            else:
                c = (YELLOW, CORAL, MINT, WHITE)[k - 2]; b.disc(cx, cy + 0.12, 0.028, WHITE, 0.012); b.stroke(np.concatenate([oval(cx, cy + 0.035, 0.062), oval(cx, cy + 0.035, 0.062)[:1]]), 0.066, BLACK, 0); b.stroke(np.concatenate([oval(cx, cy + 0.035, 0.062), oval(cx, cy + 0.035, 0.062)[:1]]), 0.034, c, 0); [b.stroke([(cx, cy - 0.02), (cx, cy - 0.17), (cx + 0.055, cy - 0.17)], t, cc, 0) for t, cc in ((0.064, BLACK), (0.032, c))]
    frame(b, w, h, 0.05)


def _panels(b, w, h, c, d, p, q):
    back(b, w, h, c); b.dots(lambda x, y: np.clip((x + 1 - y / 2 - 0.9) / 1.0, 0, 1), d, 0.075); n = lambda x0, y0, x1, y1: [(x0, y0), (x1, y0), (x1, y1 - 0.06), ((x0 + x1) / 2, y1), (x0, y1 - 0.06)]      # noqa: E731
    for y0, y1 in ((0.12, 0.78), (1.10, 1.86)):
        b.fill(n(0.14, y0, 0.86, y1), p, 0.045); b.fill(n(0.22, y0 + 0.08, 0.78, y1 - 0.09), q, 0.03)


@pic("door")
def _door(b, w, h):
    """A room door: the beetle knocker is awake, the lock is a small mouth."""
    _panels(b, w, h, CORAL, "#c2284e", YELLOW, ORANGE); bug(b, 0.5, 1.44, 0.155, TEAL, 0.032, 90); [b.stroke([(0.34, y), (0.66, y)], 0.03, BLACK, 0.1) for y in (0.32, 0.44, 0.56)]
    b.disc(0.82, 0.94, 0.075, WHITE, 0.032); b.disc(0.82, 0.94, 0.025, BLACK, 0); frame(b, w, h, 0.05)


@pic("door2")
def _door2(b, w, h):
    """The quiet floor: do not disturb, says the sleeping moth on the handle."""
    _panels(b, w, h, TEAL, "#0f7f86", MINT, "#4fd8b8"); moon(b, 0.47, 1.45, 0.20, YELLOW, line=0.032); [star(b, x, y, 0.04, WHITE, 4, 0) for x, y in ((0.70, 1.62), (0.72, 1.28))]; heart(b, 0.5, 0.44, 0.13, CORAL, 0.032)
    b.stroke([(0.82, 0.94), (0.78, 0.78), (0.86, 0.78), (0.82, 0.94)], 0.02, BLACK, 0); b.fill(R(0.73, 0.58, 0.91, 0.80), WHITE, 0.028); smile(b, 0.82, 0.70, 0.05, 0.02); b.disc(0.82, 0.94, 0.075, YELLOW, 0.032); frame(b, w, h, 0.05)


@pic("locker")
def _locker(b, w, h):
    """A steel locker whose slots are a grin; it kept somebody's sock."""
    back(b, w, h, VIOLET, DUSK); b.fill(R(0.10, 0.10, 0.90, 1.90), "#8f74f5", 0.04); [b.stroke([(0.24, y), (0.76, y)], 0.055, BLACK, 0.1) for y in (1.74, 1.62, 1.50)]; [b.eye(x, 1.22, 0.11, iris=YELLOW, look=(0.3, 0), lid=0.3, lidc=VIOLET, line=0.03) for x in (0.36, 0.64)]; b.fill(R(0.24, 0.72, 0.76, 0.98), BLACK, 0.02); b.teeth([(0.75, 0.97), (0.25, 0.97)], 5, 0.12, WHITE, 1, 0.02)
    b.limb([(0.62, 0.74), (0.64, 0.50), (0.52, 0.42)], [0.12, 0.12, 0.10], CORAL, 0.03); b.stroke([(0.57, 0.60), (0.69, 0.60)], 0.03, WHITE, 0); [b.stroke([(0.24, y), (0.44, y)], 0.045, BLACK, 0.1) for y in (0.32, 0.22)]; b.fill(R(0.80, 1.00, 0.86, 1.22), YELLOW, 0.025); frame(b, w, h, 0.05)


@pic("jukebox")
def _jukebox(b, w, h):
    back(b, w, h, NIGHT); f = np.concatenate([[(0.08, 0.06), (0.92, 0.06)], [(0.92, 1.45)], oval(0.5, 1.45, 0.42, 0.46, 0, 24, 0, 180)[1:-1], [(0.08, 1.45)]]); b.fill(f, CORAL, 0.05)
    g = lambda k: np.concatenate([[(0.5 - k, 0.95), (0.5 + k, 0.95)], [(0.5 + k, 1.45)], oval(0.5, 1.45, k, k * 1.08, 0, 20, 0, 180)[1:-1], [(0.5 - k, 1.45)]])      # noqa: E731
    b.fill(g(0.33), YELLOW, 0.035); b.fill(g(0.24), NIGHT, 0.035); b.disc(0.5, 1.28, 0.19, LILAC, 0.028); b.disc(0.5, 1.28, 0.08, CORAL, 0.022); b.disc(0.5, 1.28, 0.02, BLACK, 0); [star(b, x, y, 0.035, WHITE, 4, 0) for x, y in ((0.36, 1.56), (0.62, 1.60))]
    for i in range(6):
        b.fill(R(0.15 + 0.12 * i, 0.76, 0.24 + 0.12 * i, 0.88), (WHITE, TEAL)[i % 2], 0.022)
    b.fill(R(0.16, 0.16, 0.84, 0.66), ORANGE, 0.035); [b.eye(x, 0.46, 0.105, iris=TEAL, look=(-0.3, 0.2), line=0.026) for x in (0.36, 0.64)]; b.fill(R(0.28, 0.20, 0.72, 0.30), BLACK, 0.0); b.teeth([(0.71, 0.30), (0.29, 0.30)], 5, 0.07, WHITE, 1, 0.014)


@pic("suit")
def _suit(b, w, h, q=0):
    """Suitcases of guests with six legs: straps, a sticker of where they came from, somebody's sleeve in the lid."""
    c, d, e = ((ORANGE, "#d95a18", TEAL), (TEAL, "#0f7f86", YELLOW), (CORAL, "#c2284e", YELLOW), (VIOLET, DUSK, PINK), (YELLOW, ORANGE, CORAL))[q % 5]; back(b, w, h, c); b.dots(lambda x, y: np.clip((x + 1 - y - 0.9) / 1.1, 0, 1), d, 0.075); b.stroke([(0, 0.70), (1, 0.70)], 0.05, BLACK, 0)
    for x in (0.20, 0.80):
        b.fill(R(x - 0.065, -0.1, x + 0.065, 1.1), e, 0.035); b.fill(R(x - 0.09, 0.63, x + 0.09, 0.77), WHITE, 0.03)
    b.stroke(oval(0.5, 0.80, 0.13, 0.10, 0, 14, 0, 180), 0.075, BLACK, 0); b.stroke(oval(0.5, 0.80, 0.13, 0.10, 0, 14, 0, 180), 0.032, e, 0)
    if q == 0:
        bug(b, 0.5, 0.34, 0.12, CORAL, 0.026, 40)
    elif q == 1:
        star(b, 0.5, 0.35, 0.17, WHITE, 8, 0.03, 0.62); b.disc(0.5, 0.35, 0.05, CORAL, 0)
    elif q == 3:
        b.eye(0.5, 0.35, 0.15, iris=YELLOW, look=(0.2, 0.1), lid=0.3, lidc=PINK, line=0.035)
    else:
        b.fill([(0.33, 0.20), (0.67, 0.20), (0.67, 0.50), (0.33, 0.50)], WHITE, 0.03); moon(b, 0.49, 0.35, 0.10, VIOLET, False, line=0.02)
    if q in (0, 3):
        b.fill(smooth([(0.36, 0.69), (0.40, 0.56), (0.47, 0.60), (0.52, 0.52), (0.60, 0.58), (0.63, 0.69)], 5), PINK if q == 0 else MINT, 0.026)
    frame(b, w, h, 0.05)


@pic("harp")
def _harp(b, w, h):
    """The inside of the grand piano: a golden plate, strings, and a caterpillar asleep on them."""
    back(b, w, h, "#7a1230"); b.fill(R(0.0, 0.0, w, 0.34), YELLOW, 0.05); [b.disc(0.10 + 0.15 * i, 0.17, 0.035, BLACK, 0) for i in range(13)]
    for i, x in enumerate(np.linspace(0.12, 1.88, 5)):
        b.fill([(x - 0.075, 0.30), (x + 0.075, 0.30), (x * 0.82 + 0.10 + 0.06, h + 0.1), (x * 0.82 + 0.10 - 0.06, h + 0.1)], YELLOW, 0.045)
    [b.stroke([(x, 0.18), (x * 0.86 + 0.06, h)], 0.018, WHITE, 0) for x in np.linspace(0.08, 1.92, 21)]
    for i in range(6):
        b.disc(0.46 + 0.19 * i, 0.98 + 0.06 * (i % 2), 0.135, (LIME, "#7fc81f")[i % 2], 0.04)
    b.disc(1.60, 1.06, 0.18, LIME, 0.045); b.stroke(oval(1.55, 1.10, 0.06, None, 0, 8, 190, 350), 0.03, BLACK, 0); b.stroke(oval(1.68, 1.10, 0.05, None, 0, 8, 190, 350), 0.03, BLACK, 0); frame(b, w, h, 0.05)


@pic("liftdial")
def _liftdial(b, w, h):
    """The lift shows with a finger where it is: at the moon or at the worms."""
    back(b, w, h, TEAL, "#0f7f86"); b.fill(np.concatenate([oval(1.0, 0.12, 0.86, 0.76, 0, 30, 0, 180)]), YELLOW, 0.05); b.fill(oval(1.0, 0.12, 0.62, 0.54, 0, 30, 0, 180), WHITE, 0.04)
    for i, a in enumerate(np.radians([158, 114, 66, 22])):
        x, y = 1.0 + 0.74 * math.cos(a), 0.12 + 0.65 * math.sin(a); b.disc(x, y, 0.062, (NIGHT, CORAL, CORAL, VIOLET)[i], 0.022)
    b.stroke([(1.0, 0.14), (0.72, 0.62)], 0.10, BLACK, 0.1); b.stroke([(1.0, 0.14), (0.74, 0.585)], 0.045, CORAL, 0.1); b.eye(1.0, 0.18, 0.13, iris=TEAL, look=(-0.3, 0.4), line=0.035); frame(b, w, h, 0.055)


@pic("bolt")
def _bolt(b, w, h):
    """The poster of the band: a wasp of lightning."""
    back(b, w, h, VIOLET, DUSK); b.rays(0.5, 0.5, 10, 0.0, 1.0, "#8f74f5", 1, 0.5); b.fill([(0.60, 0.96), (0.22, 0.46), (0.45, 0.46), (0.34, 0.05), (0.80, 0.60), (0.55, 0.60), (0.76, 0.96)], YELLOW, 0.055); [b.eye(x, 0.70, 0.065, iris=BLACK, line=0.022) for x in (0.50, 0.65)]; frame(b, w, h, 0.05)


@pic("chalk")
def _chalk(b, w, h):
    """Soup of the day: with a fly, as every day."""
    back(b, w, h, "#24403a"); b.fill(oval(0.5, 0.50, 0.33, 0.30, 0, 24, 180, 360), YELLOW, 0.035); b.disc(0.5, 0.50, 0.33, CORAL, 0.035, ry=0.085); bug(b, 0.5, 0.52, 0.055, BLACK, 0.016, 20, False, False); [b.stroke(smooth([(x, 0.64), (x + 0.04, 0.70), (x - 0.03, 0.77), (x + 0.02, 0.85)], 6, False), 0.032, WHITE, 0.1) for x in (0.34, 0.5, 0.66)]; b.stroke([(0.22, 0.12), (0.78, 0.12)], 0.03, WHITE, 0.2); frame(b, w, h, 0.06, ORANGE); frame(b, w, h, 0.028)


@pic("record")
def _record(b, w, h):
    back(b, w, h, NIGHT); b.disc(0.5, 0.5, 0.48, BLACK, 0); [b.stroke(np.concatenate([oval(0.5, 0.5, r), oval(0.5, 0.5, r)[:1]]), 0.016, "#5a45b8", 0) for r in (0.43, 0.37, 0.31)]; [b.stroke(oval(0.5, 0.5, 0.37, None, 0, 10, a, a + 34), 0.09, LILAC, 0) for a in (28, 208)]; b.disc(0.5, 0.5, 0.215, CORAL, 0.03); [b.disc(x, 0.54, 0.035, WHITE, 0.014) for x in (0.42, 0.58)]; [b.disc(x, 0.54, 0.014, BLACK, 0) for x in (0.42, 0.58)]; smile(b, 0.5, 0.45, 0.06, 0.02); b.disc(0.5, 0.5, 0.02, BLACK, 0)


@pic("gold")
def _gold(b, w, h):
    back(b, w, h, "#7a1230", CORAL); b.disc(0.5, 0.50, 0.36, YELLOW, 0.045); [b.stroke(np.concatenate([oval(0.5, 0.5, r), oval(0.5, 0.5, r)[:1]]), 0.018, ORANGE, 0) for r in (0.30, 0.25)]; b.disc(0.5, 0.50, 0.15, WHITE, 0.03); bug(b, 0.5, 0.48, 0.062, CORAL, 0.016, 90, False, False); [b.disc(x, y, 0.03, YELLOW, 0.016) for x in (0.12, 0.88) for y in (0.12, 0.88)]; frame(b, w, h, 0.05)


@pic("pizza")
def _pizza(b, w, h):
    back(b, w, h, WHITE); b.disc(0.5, 0.5, 0.44, ORANGE, 0.04); b.disc(0.5, 0.5, 0.36, YELLOW, 0.028); [b.stroke([(0.5, 0.5), (0.5 + 0.40 * math.cos(a), 0.5 + 0.40 * math.sin(a))], 0.028, BLACK, 0) for a in np.arange(6) * math.pi / 3]; [b.disc(0.5 + 0.23 * math.cos(a), 0.5 + 0.23 * math.sin(a), 0.06, CORAL, 0.02) for a in np.arange(6) * math.pi / 3 + 0.5]; [b.disc(0.5 + 0.22 * math.cos(a) , 0.5 + 0.22 * math.sin(a), 0.045, BLACK, 0) for a in (0.5,)]; frame(b, w, h, 0.045)


@pic("dart")
def _dart(b, w, h):
    b.fill(R(-1, -1, 2, 2), BLACK, 0); [b.disc(0.5, 0.5, r, c, 0.022) for r, c in ((0.48, CORAL), (0.38, WHITE), (0.28, TEAL), (0.18, WHITE))]; b.disc(0.5, 0.5, 0.09, BLACK, 0); b.disc(0.54, 0.54, 0.025, WHITE, 0); b.stroke([(0.66, 0.30), (0.86, 0.14)], 0.06, BLACK, 0.1); b.stroke([(0.68, 0.285), (0.84, 0.155)], 0.025, YELLOW, 0)


@pic("mattress")
def _mattress(b, w, h):
    """A mattress in three flat colors: buttons, a seam, and the one who lives in it."""
    back(b, w, h, PINK); [b.fill([(x - 0.11, -0.1), (x + 0.11, -0.1), (x + 0.11, h + 0.1), (x - 0.11, h + 0.1)], WHITE, 0) for x in (0.28, 0.76, 1.24, 1.72)]
    for x, y in ((0.52, 0.30), (0.52, 0.70), (1.48, 0.30), (1.48, 0.70)):
        b.disc(x, y, 0.045, CORAL, 0.022); [b.stroke([(x + 0.065 * c, y + 0.065 * s), (x + 0.125 * c, y + 0.125 * s)], 0.02, BLACK, 0.2) for c, s in ((0.7, 0.7), (-0.7, 0.7), (0.7, -0.7), (-0.7, -0.7))]
    b.disc(1.0, 0.47, 0.15, BLACK, 0, ry=0.13); [b.eye(1.0 + s * 0.058, 0.49, 0.048, iris=BLACK, ball=YELLOW, line=0.012) for s in (-1, 1)]; frame(b, w, h, 0.085, CORAL); frame(b, w, h, 0.035)


@pic("rain")
def _rain(b, w, h, q):
    """The windows: rain, and who sits on the other side of the glass."""
    c, d = (("#2a3fb0", NIGHT), ("#3a2f9e", NIGHT), ("#205a9e", NIGHT))[q % 3]; back(b, w, h, c); b.dots(lambda x, y: np.clip(0.95 - y / h * 1.2, 0, 1), d, 0.14); r = np.random.default_rng(q + 3)
    for i, (x, t) in enumerate(((0.0, 1.1), (0.42, 0.7), (0.9, 1.4), (1.35, 0.9), (1.7, 1.2))):
        b.fill(R(x, -0.1, x + 0.40, t), NIGHT, 0.05, BLACK); [b.fill(R(x + 0.12, y, x + 0.27, y + 0.16), YELLOW if (i + int(y * 5) + q) % 3 else CORAL, 0) for y in np.arange(0.2, t - 0.15, 0.34)]
    if q == 0:
        flyface(b, 1.0, 2.75, 0.52, LIME, CORAL, 0.07)
    elif q == 1:
        b.disc(1.4, 3.2, 0.34, YELLOW, 0.06); b.fill([(1.0, 2.62), (0.40, 3.10), (0.26, 2.50), (0.56, 2.20), (1.0, 2.36), (1.44, 2.20), (1.74, 2.50), (1.60, 3.10)], LILAC, 0.06); [b.disc(1.0 + s * 0.42, 2.66, 0.13, CORAL, 0.04) for s in (-1, 1)]; b.limb([(1.0, 2.14), (1.0, 2.50), (1.0, 2.84)], [0.14, 0.20, 0.18], NIGHT, 0.05); [b.disc(1.0 + s * 0.06, 2.86, 0.045, WHITE, 0) for s in (-1, 1)]
    else:
        b.stroke([(1.05, h), (1.05, 2.9)], 0.05, WHITE, 0); [b.stroke([(1.05 + s * 0.2, 2.6 + 0.15 * i), (1.05 + s * 0.55, 2.85 + 0.12 * i), (1.05 + s * 0.68, 2.40 + 0.25 * i)], 0.07, BLACK, 0.2) for s in (-1, 1) for i in (-1, 0, 1)]; b.disc(1.05, 2.62, 0.33, CORAL, 0.06); [b.eye(1.05 + s * 0.13, 2.54, 0.11, iris=BLACK, line=0.035) for s in (-1, 1)]
    for i in range(16):
        x, y = r.uniform(0.1, 1.95), r.uniform(0.3, 3.8); b.stroke([(x, y), (x - 0.09, y - 0.30)], [0.02, 0.05], "#a8d4ff", 0)
    [b.stroke(p, 0.16, BLACK, 0) for p in ([(w / 2, 0), (w / 2, h)], [(0, 1.9), (w, 1.9)])]; [b.stroke(p, 0.08, ORANGE, 0) for p in ([(w / 2, 0), (w / 2, h)], [(0, 1.9), (w, 1.9)])]; frame(b, w, h, 0.13); frame(b, w, h, 0.09, ORANGE); frame(b, w, h, 0.03)


@pic("house")
def _house(b, w, h, q):
    """The house across the street: nobody sleeps there either."""
    back(b, w, h, ("#3a2f9e", "#4a2a8c")[q]); r = np.random.default_rng(q + 5); n = 4
    for i in range(n):
        for j in range(n):
            x, y = (i + 0.22) * w / n, (j + 0.20) * h / n; W, H = 0.56 * w / n, 0.64 * h / n; k = int(r.integers(5)); c = (YELLOW, ORANGE, NIGHT, NIGHT, CORAL)[k]; b.fill(R(x, y, x + W, y + H), c, 0.05)
            if k == 0 and r.random() < 0.7:
                b.disc(x + W / 2, y + H * 0.30, 0.085, BLACK, 0); b.disc(x + W / 2, y + H * 0.60, 0.05, BLACK, 0); [b.stroke([(x + W / 2, y + H * 0.62), (x + W / 2 + s_ * 0.08, y + H * 0.90)], 0.025, BLACK, 0) for s_ in (-1, 1)]
            elif k == 2:
                [b.disc(x + W / 2 + s_ * 0.06, y + H * 0.5, 0.038, WHITE, 0) for s_ in (-1, 1)]
    b.fill(R(-1, h - 0.10, w + 1, h + 1), BLACK, 0); b.fill(R(-1, h - 0.07, w + 1, h - 0.03), YELLOW, 0)


@pic("eyeshow")
def _eyeshow(b, w, h):
    back(b, w, h, CORAL); b.rays(1.0, 1.0, 14, 0.0, 1.6, YELLOW, 2, 0.5); b.eye(1.0, 1.0, 0.62, iris=TEAL, look=(0.2, 0.1), lid=0.2, lidc=PINK, line=0.10); frame(b, w, h, 0.09)


@pic("bars")
def _bars(b, w, h):
    """The test picture has fallen asleep."""
    [b.fill(R(w * i / 6, -0.1, w * (i + 1) / 6, h + 0.1), c, 0) for i, c in enumerate((WHITE, YELLOW, MINT, TEAL, PINK, CORAL))]; [b.stroke([(w * i / 6, 0), (w * i / 6, h)], 0.05, BLACK, 0) for i in range(1, 6)]; b.disc(1.0, 1.0, 0.55, WHITE, 0.09); [b.stroke(oval(1.0 + s * 0.22, 1.10, 0.13, None, 0, 10, 195, 345), 0.08, BLACK, 0.1) for s in (-1, 1)]; b.disc(1.0, 0.74, 0.09, BLACK, 0); frame(b, w, h, 0.09)


@pic("heartshow")
def _heartshow(b, w, h):
    back(b, w, h, VIOLET, DUSK); heart(b, 1.0, 1.02, 0.72, CORAL, 0.09); [b.eye(1.0 + s * 0.24, 1.18, 0.16, iris=BLACK, look=(s * -0.3, 0), line=0.05) for s in (-1, 1)]; smile(b, 1.0, 0.88, 0.17, 0.07); frame(b, w, h, 0.09)


@pic("cook")
def _cook(b, w, h):
    back(b, w, h, YELLOW, ORANGE); flyface(b, 1.0, 0.72, 0.50, TEAL, CORAL, 0.075); [b.disc(1.0 + x, 1.62 + y, 0.23, WHITE, 0.07) for x, y in ((-0.26, 0), (0.26, 0), (0, 0.10))]; b.fill(R(0.68, 1.22, 1.32, 1.52), WHITE, 0.07); frame(b, w, h, 0.09)


@pic("confetti")
def _confetti(b, w, h):
    r = np.random.default_rng(14)
    for i in range(34):
        x, y, a = 0.2 + 1.6 * r.random(), 0.2 + 1.6 * r.random(), r.uniform(0, 3.1); c = (CORAL, YELLOW, TEAL, PINK, VIOLET, WHITE)[i % 6]; u = 0.075; (b.disc(x, y, 0.055, c, 0.022) if i % 3 == 0 else b.stroke([(x - u * math.cos(a), y - u * math.sin(a)), (x + u * math.cos(a), y + u * math.sin(a))], 0.085, BLACK, 0.2)); b.stroke([(x - u * math.cos(a), y - u * math.sin(a)), (x + u * math.cos(a), y + u * math.sin(a))], 0.042, c, 0) if i % 3 else None


@pic("boots")
def _boots(b, w, h):
    """Six footprints: that was one guest."""
    for i in range(3):
        for s in (-1, 1):
            x, y = 0.5 + s * 0.20, 0.20 + 0.30 * i + (0.06 if s > 0 else 0); b.disc(x, y + 0.05, 0.075, NIGHT, 0, ry=0.10); b.disc(x, y - 0.075, 0.045, NIGHT, 0)


# ================================================================================================= the record factory
def rec(b, x, y, r, c=CORAL, d=YELLOW, face=True, line=L, half=False):
    """A record: black, two light grooves, a label that looks at you."""
    b.disc(x, y, r, BLACK, 0); [b.stroke(np.concatenate([oval(x, y, r * q), oval(x, y, r * q)[:1]]), r * 0.035, "#5a45b8", 0) for q in (0.86, 0.72, 0.58)]; [b.stroke(oval(x, y, r * 0.72, None, 0, 10, a, a + 36), r * 0.20, LILAC, 0) for a in (28, 208)]; b.disc(x, y, r * 0.44, c, line)
    if half:
        b.clip = b.mask(oval(x, y, r * 0.43)); b.fill(R(x - r, y - r, x + r, y), d, line); b.clip = None
    if face:
        [b.disc(x + s_ * r * 0.17, y + r * 0.10, r * 0.085, WHITE, line * 0.5) for s_ in (-1, 1)]; [b.disc(x + s_ * r * 0.17, y + r * 0.10, r * 0.035, BLACK, 0) for s_ in (-1, 1)]; smile(b, x, y - r * 0.08, r * 0.13, line * 0.7)
    b.disc(x, y, r * 0.035, BLACK, 0)


@pic("disc")
def _disc(b, w, h, q):
    b.fill(R(-1, -1, 2, 2), BLACK, 0); c, d = ((CORAL, WHITE), (YELLOW, ORANGE), (TEAL, WHITE), (LILAC, VIOLET))[q % 4]; rec(b, 0.5, 0.5, 0.49, c, d, q in (0, 1), 0.03, q in (2, 3))


@pic("labels")
def _labels(b, w, h):
    """Sheets of labels for the round middle of a record: moons, eyes, fish, mouths, no two alike."""
    back(b, w, h, WHITE); cs = (CORAL, YELLOW, TEAL, VIOLET, PINK, LIME, ORANGE, SKY)
    for i in range(4):
        for j in range(4):
            x, y = 0.25 + 0.5 * i, 0.25 + 0.5 * j; k = (i * 3 + j * 5) % 8; b.disc(x, y, 0.205, cs[k], 0.035)
            if k in (0, 4):
                b.eye(x, y, 0.10, iris=YELLOW, look=(0.2, 0.1), line=0.024)
            elif k in (1, 6):
                star(b, x, y, 0.12, WHITE, 5, 0.024)
            elif k == 2:
                fish(b, x + 0.02, y, 0.10, ORANGE, 0.022)
            elif k == 3:
                moon(b, x - 0.02, y, 0.12, YELLOW, False, line=0.022)
            elif k == 5:
                heart(b, x, y, 0.105, CORAL, 0.024)
            else:
                b.fill(oval(x, y - 0.01, 0.12, 0.085), BLACK, 0); b.teeth([(x + 0.09, y + 0.045), (x - 0.09, y + 0.045)], 4, 0.055, WHITE, 1, 0.01)
    frame(b, w, h, 0.04)


@pic("console")
def _console(b, w, h):
    """The mixing desk: faders with small heads, all of them off key."""
    back(b, w, h, "#17806f"); r = np.random.default_rng(3)
    for i in range(4):
        x = 0.24 + 0.34 * i; b.fill(R(x - 0.13, 0.66, x + 0.13, 0.90), YELLOW, 0.03); b.stroke([(x, 0.69), (x + 0.10 * math.sin(i * 1.9), 0.85)], 0.03, BLACK, 0); b.disc(x, 0.69, 0.025, CORAL, 0.012)
    [b.disc(1.55 + 0.13 * (i % 4), 0.84 - 0.13 * (i // 4), 0.045, (CORAL, LIME, YELLOW, PINK)[(i * 3) % 4], 0.02) for i in range(8)]
    for i in range(12):
        x = 0.14 + 0.156 * i; y = r.uniform(0.18, 0.46); b.stroke([(x, 0.10), (x, 0.55)], 0.045, BLACK, 0); b.fill(R(x - 0.05, y - 0.055, x + 0.05, y + 0.055), (WHITE, CORAL, WHITE, YELLOW)[i % 4], 0.022); b.stroke([(x - 0.03, y), (x + 0.03, y)], 0.016, BLACK, 0)
    frame(b, w, h, 0.045)


@pic("spines")
def _spines(b, w, h):
    """A shelf of records from the side; somebody holds two of them open and looks out."""
    back(b, w, h, NIGHT); r = np.random.default_rng(6); x = 0.05; cs = (CORAL, YELLOW, TEAL, WHITE, LILAC, PINK, ORANGE, SKY, LIME); i = 0
    while x < w - 0.08:
        if 0.98 < x < 1.06:
            [b.eye(x + 0.10 + 0.16 * e, 0.60, 0.07, iris=YELLOW, ball=YELLOW, slit=True, line=0.018) for e in (0, 1)]; x += 0.38; continue
        q = r.uniform(0.055, 0.095); t = r.uniform(0.80, 0.90); c = cs[i % 9]; i += int(r.integers(1, 5)); b.fill(R(x, 0.05, min(x + q, w - 0.04), t), c, 0.02); x += q
        if q > 0.075:
            b.fill(R(x - q * 0.72, t - 0.20, x - q * 0.28, t - 0.08), BLACK, 0)
    b.fill(R(-1, -1, w + 1, 0.06), YELLOW, 0.025); frame(b, w, h, 0.045)


@pic("breaker")
def _breaker(b, w, h):
    """Fuses that are on have their eyes open."""
    back(b, w, h, YELLOW); b.fill(R(0.10, 0.30, 0.90, 1.90), WHITE, 0.035)
    for j in range(5):
        for i in range(3):
            x, y = 0.26 + 0.24 * i, 1.72 - 0.30 * j; on = (i * 2 + j) % 3; b.fill(R(x - 0.085, y - 0.115, x + 0.085, y + 0.115), CORAL if on else TEAL, 0.024); (b.disc(x, y + 0.035, 0.042, WHITE, 0.014), b.disc(x, y + 0.035, 0.017, BLACK, 0)) if on else b.stroke(oval(x, y + 0.045, 0.04, None, 0, 8, 190, 350), 0.018, BLACK, 0)
    b.fill([(0.56, 0.27), (0.36, 0.15), (0.48, 0.15), (0.42, 0.04), (0.66, 0.18), (0.53, 0.18), (0.64, 0.27)], CORAL, 0.02); frame(b, w, h, 0.05)


@pic("waxdoor")
def _waxdoor(b, w, h):
    """An office door the wax has found."""
    back(b, w, h, VIOLET, DUSK); b.fill(R(0.14, 0.14, 0.86, 0.80), LILAC, 0.04); b.fill(R(0.14, 1.06, 0.86, 1.70), WHITE, 0.04); [b.eye(x, 1.34, 0.12, iris=TEAL, look=(0.3, -0.1), lid=0.25, lidc=CORAL, line=0.032) for x in (0.35, 0.65)]; smile(b, 0.5, 1.20, 0.10, 0.03)
    t = [(-0.1, 2.1), (-0.1, 1.74), (0.08, 1.62), (0.16, 1.48), (0.24, 1.74), (0.38, 1.80), (0.46, 1.62), (0.54, 1.80), (0.70, 1.78), (0.78, 1.36), (0.88, 1.72), (1.1, 1.78), (1.1, 2.1)]; b.fill(smooth(t, 6), CORAL, 0.045); b.stroke([(0.20, 1.92), (0.44, 1.92)], 0.035, WHITE, 0.1); b.disc(0.82, 0.93, 0.07, YELLOW, 0.03); star(b, 0.5, 0.47, 0.17, YELLOW, 5, 0.035); frame(b, w, h, 0.05)


@pic("jars")
def _jars(b, w, h):
    """Inks, and what fell into them."""
    back(b, w, h, NIGHT)
    for j, y in enumerate((0.05, 0.53)):
        for i in range(8):
            k = (i * 3 + j * 5) % 8; bottle(b, 0.14 + 0.246 * i, y + 0.02, 0.19, 0.28 + 0.06 * ((i + j) % 3), (LIME, VIOLET, CORAL, SKY, YELLOW, PINK, TEAL, ORANGE)[k], 2, ("eye", None, "fish", None, None, "heart", None, None)[(i + 2 * j) % 8], 0.022)
        b.fill(R(-1, y - 0.03, w + 1, y + 0.025), WHITE, 0.018)
    frame(b, w, h, 0.04)


@pic("hazard")
def _hazard(b, w, h):
    b.fill(R(-1, -1, w + 1, h + 1), YELLOW, 0)
    for i in range(-1, 5):
        x = 0.5 * i; b.fill([(x, -0.1), (x + 0.25, -0.1), (x + 0.55, h + 0.1), (x + 0.30, h + 0.1)], BLACK, 0)
    b.fill(R(-1, -1, w + 1, 0.05), BLACK, 0); b.fill(R(-1, h - 0.05, w + 1, h + 1), BLACK, 0)


@pic("timecards")
def _timecards(b, w, h):
    """Who is here (awake) and who only says so (asleep)."""
    back(b, w, h, ORANGE); r = np.random.default_rng(7)
    for i in range(4):
        for j in range(4):
            x, y = 0.07 + 0.22 * i, 0.07 + 0.22 * j; b.fill(R(x, y, x + 0.19, y + 0.185), NIGHT, 0.02); k = int(r.integers(4))
            if k:
                b.fill(R(x + 0.025, y + 0.02, x + 0.165, y + 0.15), (WHITE, PINK, YELLOW)[k - 1], 0.016); [(b.disc(x + 0.095 + s_ * 0.032, y + 0.10, 0.015, BLACK, 0) if k != 2 else b.stroke([(x + 0.075 + s_ * 0.032, y + 0.10), (x + 0.115 + s_ * 0.032, y + 0.10)], 0.012, BLACK, 0)) for s_ in (-1, 1)]; b.stroke([(x + 0.07, y + 0.055), (x + 0.12, y + 0.055)], 0.013, BLACK, 0)
    frame(b, w, h, 0.05)


@pic("cover")
def _cover(b, w, h, q):
    """Covers of records nobody ever pressed."""
    if q == 0:                                                               # a hand out of the sea
        back(b, w, h, CORAL, "#c2284e"); b.disc(0.5, 0.56, 0.36, YELLOW, 0.04); [b.limb([(0.5 + 0.055 * i, 0.44), (0.5 + 0.10 * i, 0.74 - 0.03 * abs(i))], [0.09, 0.07], NIGHT, 0) for i in (-1.6, -0.5, 0.6, 1.7)]; b.limb([(0.5, 0.0), (0.5, 0.42)], [0.17, 0.24], NIGHT, 0); b.eye(0.5, 0.44, 0.085, iris=TEAL, line=0.02); b.fill(smooth([(-0.1, 0.20), (0.15, 0.28), (0.35, 0.19), (0.6, 0.28), (0.85, 0.19), (1.1, 0.27), (1.1, -0.1), (-0.1, -0.1)], 6), TEAL, 0.04)
    elif q == 1:                                                             # the moon melts
        back(b, w, h, VIOLET, DUSK); moon(b, 0.50, 0.56, 0.30, YELLOW, line=0.04); [b.limb([(x, y), (x, y - l)], [0.07, 0.05], YELLOW, 0.03) for x, y, l in ((0.36, 0.34, 0.16), (0.52, 0.28, 0.18))]; [star(b, x, y, 0.05, WHITE, 4, 0) for x, y in ((0.82, 0.80), (0.16, 0.86), (0.84, 0.34))]
    elif q == 2:                                                             # a record with a bite
        back(b, w, h, WHITE, LILAC); rec(b, 0.48, 0.48, 0.38, CORAL, YELLOW, True, 0.03); [b.disc(0.80 + x, 0.78 + y, 0.10, WHITE, 0) for x, y in ((0, 0), (-0.13, 0.08), (0.06, -0.13))]
    elif q == 3:                                                             # tea in a storm
        back(b, w, h, TEAL, "#0f7f86"); b.fill([(0.22, 0.44), (0.74, 0.44), (0.66, 0.16), (0.30, 0.16)], WHITE, 0.045); b.stroke(oval(0.76, 0.32, 0.10, None, 0, 14, -90, 90), 0.075, BLACK, 0); b.stroke(oval(0.76, 0.32, 0.10, None, 0, 14, -90, 90), 0.032, WHITE, 0); b.disc(0.48, 0.44, 0.26, CORAL, 0.04, ry=0.06); b.fill([(0.62, 0.94), (0.38, 0.68), (0.50, 0.68), (0.42, 0.46), (0.68, 0.74), (0.56, 0.74), (0.72, 0.94)], YELLOW, 0.035)
    elif q == 4:                                                             # a cat in the dark
        back(b, w, h, "#ff4fa0", VIOLET); cat_(b, 0.5, 0.46, 0.33, NIGHT, YELLOW, 0.045)
    elif q == 5:                                                             # rings with a mouth
        back(b, w, h, YELLOW); [b.disc(0.5, 0.5, 0.44 - 0.075 * i, (BLACK, YELLOW)[i % 2], 0) for i in range(5)]; b.disc(0.5, 0.5, 0.16, CORAL, 0.03); b.teeth([(0.62, 0.54), (0.38, 0.54)], 5, 0.065, WHITE, 1, 0.014)
    elif q == 6:                                                             # a key and its teeth
        back(b, w, h, ORANGE, CORAL); b.stroke([(0.34, 0.62), (0.84, 0.62)], 0.14, BLACK, 0.1); b.stroke([(0.34, 0.62), (0.84, 0.62)], 0.065, WHITE, 0.1); [b.fill(R(x, 0.40, x + 0.08, 0.62), WHITE, 0.035) for x in (0.62, 0.76)]; b.disc(0.26, 0.62, 0.17, WHITE, 0.045); b.eye(0.26, 0.62, 0.10, iris=VIOLET, line=0.025); [b.stroke([(0.2 + 0.2 * i, 0.12), (0.2 + 0.2 * i, 0.24)], 0.06, BLACK, 0.1) for i in range(4)]
    else:                                                                    # a whale with a house
        back(b, w, h, SKY, "#2f6ee0"); b.fill(smooth([(0.10, 0.36), (0.26, 0.54), (0.56, 0.54), (0.74, 0.40), (0.92, 0.58), (0.90, 0.24), (0.72, 0.30), (0.50, 0.18), (0.22, 0.20)], 8), NIGHT, 0.045); b.eye(0.26, 0.40, 0.055, iris=YELLOW, line=0.018); b.fill(R(0.36, 0.53, 0.56, 0.74), CORAL, 0.035); b.fill([(0.32, 0.72), (0.60, 0.72), (0.46, 0.90)], YELLOW, 0.035); b.fill(R(0.42, 0.54, 0.50, 0.66), BLACK, 0)
    frame(b, w, h, 0.05)


@pic("cone")
def _cone(b, w, h):
    b.fill(R(-1, -1, 2, 2), NIGHT, 0); [b.disc(0.5, 0.5, r, c, 0.03) for r, c in ((0.47, YELLOW), (0.39, VIOLET), (0.29, DUSK))]; b.eye(0.5, 0.5, 0.185, iris=CORAL, look=(0.2, 0.2), line=0.035); [b.disc(0.5 + 0.43 * math.cos(a), 0.5 + 0.43 * math.sin(a), 0.022, BLACK, 0) for a in np.arange(8) * math.pi / 4]


@pic("reel")
def _reel(b, w, h):
    b.fill(R(-1, -1, 2, 2), NIGHT, 0); b.disc(0.5, 0.5, 0.48, ORANGE, 0.035); [b.disc(0.5 + 0.27 * math.cos(a), 0.5 + 0.27 * math.sin(a), 0.125, NIGHT, 0.03) for a in np.radians((90, 210, 330))]; b.disc(0.5, 0.5, 0.11, WHITE, 0.03); b.disc(0.5, 0.5, 0.04, BLACK, 0)


@pic("stamper")
def _stamper(b, w, h):
    """The metal mother of all records: it shines."""
    b.fill(R(-1, -1, 2, 2), NIGHT, 0); b.disc(0.5, 0.5, 0.48, "#cfe4ff", 0.03); b.clip = b.mask(oval(0.5, 0.5, 0.465)); [b.fill([(0.5, 0.5), (0.5 + 0.7 * math.cos(a), 0.5 + 0.7 * math.sin(a)), (0.5 + 0.7 * math.cos(a + 0.42), 0.5 + 0.7 * math.sin(a + 0.42))], WHITE, 0) for a in (0.5, 2.1, 3.64, 5.24)]; b.clip = None
    [b.stroke(np.concatenate([oval(0.5, 0.5, r), oval(0.5, 0.5, r)[:1]]), 0.014, "#7f9ad8", 0) for r in (0.40, 0.32, 0.24)]; b.disc(0.5, 0.5, 0.12, YELLOW, 0.03); b.disc(0.5, 0.5, 0.03, BLACK, 0)


@pic("carton")
def _carton(b, w, h):
    """A box with somebody in it."""
    back(b, w, h, "#e8a04a"); b.dots(lambda x, y: np.clip((x + 1 - y - 0.95) / 1.1, 0, 1), "#c97a2a", 0.075); b.fill(R(0.40, -1, 0.60, 2), YELLOW, 0.03); b.stroke([(0, 0.70), (1, 0.70)], 0.035, BLACK, 0); b.fill(R(0.14, 0.46, 0.36, 0.60), BLACK, 0); [b.disc(x, 0.53, 0.036, WHITE, 0) for x in (0.20, 0.30)]; [b.disc(x, 0.53, 0.016, BLACK, 0) for x in (0.205, 0.305)]; b.fill([(0.70, 0.12), (0.84, 0.12), (0.84, 0.28), (0.90, 0.28), (0.77, 0.42), (0.64, 0.28), (0.70, 0.28)], CORAL, 0.03); frame(b, w, h, 0.05)


@pic("sack")
def _sack(b, w, h):
    back(b, w, h, "#f6e2b8"); b.disc(0.5, 0.52, 0.24, TEAL, 0.045); b.disc(0.5, 0.52, 0.11, WHITE, 0.035); b.disc(0.5, 0.52, 0.05, BLACK, 0); [b.disc(0.5 + 0.35 * math.cos(a), 0.52 + 0.35 * math.sin(a), 0.04, CORAL, 0.022) for a in np.arange(8) * math.pi / 4]; [b.stroke([(0.10 + 0.1 * i, 0.10), (0.15 + 0.1 * i, 0.10)], 0.03, BLACK, 0) for i in range(8)]; frame(b, w, h, 0.05)


@pic("barrelmark")
def _barrelmark(b, w, h):
    """Do not drink (he did)."""
    back(b, w, h, YELLOW); b.fill(smooth([(0.18, 0.62), (0.30, 0.88), (0.5, 0.93), (0.70, 0.88), (0.82, 0.62), (0.68, 0.44), (0.66, 0.26), (0.34, 0.26), (0.32, 0.44)], 8), WHITE, 0.05); [b.disc(x, 0.64, 0.10, BLACK, 0) for x in (0.37, 0.63)]; b.disc(0.63, 0.64, 0.04, LIME, 0); b.stroke([(0.32, 0.70), (0.42, 0.58)], 0.03, WHITE, 0); b.fill([(0.46, 0.48), (0.54, 0.48), (0.5, 0.56)], BLACK, 0); [b.stroke([(x, 0.27), (x, 0.38)], 0.028, BLACK, 0) for x in (0.42, 0.5, 0.58)]; bone(b, 0.20, 0.10, 0.80, 0.20, 0.07, WHITE, 0.03); frame(b, w, h, 0.055)


@pic("turntable")
def _turntable(b, w, h):
    back(b, w, h, TEAL); rec(b, 0.43, 0.50, 0.35, CORAL, YELLOW, True, 0.025); b.stroke([(0.86, 0.84), (0.86, 0.46), (0.66, 0.32)], 0.08, BLACK, 0.1); b.stroke([(0.86, 0.84), (0.86, 0.46), (0.67, 0.33)], 0.035, WHITE, 0.1); b.disc(0.86, 0.84, 0.065, YELLOW, 0.028); [b.disc(0.86, y, 0.035, CORAL, 0.018) for y in (0.14, 0.25)]; frame(b, w, h, 0.05)


@pic("skylight")
def _skylight(b, w, h):
    """The sky over the sleeve store: the moon looks in and counts the boxes."""
    back(b, w, h, "#3a5cff", "#2a2fb0"); b.disc(2.45, 2.35, 0.78, YELLOW, 0.10); [b.eye(2.20 + 0.50 * i, 2.50, 0.20, iris=CORAL, look=(-0.3, -0.5), line=0.06) for i in (0, 1)]; smile(b, 2.45, 2.14, 0.30, 0.09); [star(b, x, y, 0.17, WHITE, 4, 0) for x, y in ((0.6, 3.4), (0.55, 1.4), (1.5, 0.55), (3.45, 0.6), (3.5, 3.55), (1.45, 3.1))]
    for i in range(1, 4):
        b.stroke([(i, 0), (i, 4)], 0.15, BLACK, 0); b.stroke([(0, i), (4, i)], 0.15, BLACK, 0)
    frame(b, w, h, 0.10)


@pic("bath")
def _bath(b, w, h):
    back(b, w, h, "#7fe01f"); b.dots(lambda x, y: 0.35 + 0 * x, "#4fb818", 0.16); [b.disc(x, y, r, "#dcff8a", 0.06) for x, y, r in ((0.45, 0.5, 0.24), (1.35, 0.35, 0.16), (1.55, 1.3, 0.28), (0.6, 1.45, 0.18), (1.0, 0.95, 0.13), (0.25, 1.05, 0.10), (1.72, 0.75, 0.10), (1.05, 1.72, 0.11))]; [b.disc(x + 0.35 * r, y + 0.35 * r, r * 0.22, WHITE, 0) for x, y, r in ((0.45, 0.5, 0.24), (1.55, 1.3, 0.28), (0.6, 1.45, 0.18))]


@pic("embers")
def _embers(b, w, h):
    back(b, w, h, "#a01e2a"); r = np.random.default_rng(4)
    for i in range(5):
        for j in range(5):
            x, y = 0.2 + 0.4 * i + r.uniform(-0.05, 0.05), 0.2 + 0.4 * j + r.uniform(-0.05, 0.05); k = int(r.integers(4)); b.fill(oval(x, y, 0.19, 0.17, r.uniform(0, 90), 6), (CORAL, ORANGE, YELLOW, BLACK)[k], 0.05)
            if k == 3:
                [b.disc(x + s_ * 0.06, y, 0.032, YELLOW, 0) for s_ in (-1, 1)]


@pic("scope")
def _scope(b, w, h):
    _wave(b, w, h)


@pic("vu")
def _vu(b, w, h, q):
    """Two needles that are eyebrows."""
    back(b, w, h, NIGHT)
    for i, x in enumerate((0.52, 1.48)):
        b.fill(R(x - 0.40, 0.12, x + 0.40, 0.88), YELLOW, 0.06); b.stroke(oval(x, 0.30, 0.30, 0.36, 0, 14, 30, 150), 0.05, BLACK, 0); b.stroke([(x, 0.24), (x + (0.20, -0.16, 0.05, 0.22)[2 * q + i], 0.66)], 0.07, CORAL, 0); b.disc(x, 0.24, 0.07, BLACK, 0)


@pic("lightbox")
def _lightbox(b, w, h):
    back(b, w, h, WHITE); [rec(b, x, y, 0.40, c, WHITE, True, 0.05) for x, y, c in ((0.52, 1.48, CORAL), (1.48, 1.48, YELLOW), (0.52, 0.52, TEAL))]; b.fill([(1.15, 0.62), (1.45, 0.90), (1.85, 0.72), (1.72, 0.25), (1.30, 0.18)], BLACK, 0); b.stroke([(1.35, 0.60), (1.62, 0.50)], 0.06, LILAC, 0); frame(b, w, h, 0.09)


@pic("nightdock")
def _nightdock(b, w, h):
    back(b, w, h, "#2a3fb0", NIGHT); b.disc(1.5, 1.52, 0.24, YELLOW, 0.06); [b.disc(1.44 + 0.13 * i, 1.55, 0.035, BLACK, 0) for i in (0, 1)]; [b.fill(R(x, -0.1, x + 0.34, t), NIGHT, 0.06, BLACK) for x, t in ((0.0, 0.9), (0.42, 0.6), (0.85, 1.05), (1.28, 0.7), (1.66, 0.95))]; [b.fill(R(x, y, x + 0.10, y + 0.13), c, 0) for x, y, c in ((0.12, 0.6, YELLOW), (0.12, 0.3, CORAL), (0.55, 0.3, YELLOW), (0.97, 0.75, YELLOW), (0.97, 0.4, CORAL), (1.40, 0.42, YELLOW), (1.78, 0.62, CORAL))]; frame(b, w, h, 0.08)


@pic("arrow")
def _arrow(b, w, h):
    b.fill([(0.5, 0.95), (0.92, 0.52), (0.66, 0.52), (0.66, 0.06), (0.34, 0.06), (0.34, 0.52), (0.08, 0.52)], WHITE, 0.055); [b.disc(0.5 + s_ * 0.10, 0.62, 0.05, BLACK, 0) for s_ in (-1, 1)]


@pic("vinylbits")
def _vinylbits(b, w, h, q):
    """Broken records: black shards with one light groove, now and then a label that is still surprised."""
    r = np.random.default_rng(20 + q)
    for i in range(15):
        x, y, s_, a = 0.30 + 0.47 * (i % 4) + r.uniform(-0.1, 0.1), 0.30 + 0.47 * (i // 4) + r.uniform(-0.1, 0.1), r.uniform(0.11, 0.22), r.uniform(0, 6); p = [(x + s_ * math.cos(a), y + s_ * math.sin(a)), (x + 0.75 * s_ * math.cos(a + 1.7), y + 0.75 * s_ * math.sin(a + 1.7)), (x + s_ * math.cos(a + 3.1), y + s_ * math.sin(a + 3.1)), (x + 0.6 * s_ * math.cos(a + 4.6), y + 0.6 * s_ * math.sin(a + 4.6))]
        c = (NIGHT, CORAL, NIGHT, YELLOW, NIGHT, TEAL)[i % 6]; b.fill(p, c, 0.035); b.stroke([(p[0][0] * 0.7 + p[1][0] * 0.3, p[0][1] * 0.7 + p[1][1] * 0.3), (p[2][0] * 0.4 + p[1][0] * 0.6, p[2][1] * 0.4 + p[1][1] * 0.6)], 0.025, LILAC if c == NIGHT else WHITE, 0.1)


@pic("drips")
def _drips(b, w, h, q=0):
    t = [(-0.2, 2.2), (-0.2, 1.75), (0.10, 1.66), (0.18, 0.75), (0.30, 1.55), (0.46, 1.62), (0.56, 1.10), (0.68, 1.60), (0.86, 1.55), (0.96, 0.30), (1.08, 1.50), (1.26, 1.62), (1.38, 0.95), (1.50, 1.60), (1.68, 1.55), (1.78, 1.05), (1.90, 1.66), (2.2, 1.75), (2.2, 2.2)]; b.fill(smooth(t, 6), WHITE, 0.055); [b.eye(0.96 + s_ * 0.0, 1.30, 0.075, iris=BLACK, line=0.02) for s_ in (0,)]


GS_PROPS = {"folders": (0, 0, 2, 2), "toolboard": (2, 0, 2, 2), "crumple": (4, 0, 2, 2), "rug": (6, 0, 2, 2),
            "linen:0": (0, 2, 1, 2), "linen:1": (1, 2, 1, 2), "cabinet": (2, 2, 1, 2), "steeldoor": (3, 2, 1, 2), "vend": (4, 2, 1, 2), "bottles": (5, 2, 2, 1), "washer": (7, 2, 1, 1), "pianokeys": (5, 3, 2, 1), "case": (7, 3, 1, 1),
            **{"drawer:%d" % i: (i, 4, 1, 1) for i in range(6)}, "radiator": (6, 4, 1, 1), "drawerwood": (7, 4, 1, 1),
            **{n: (i, 5, 1, 1) for i, n in enumerate(("eyechart", "toothposter", "poppyposter", "moonposter", "chart", "clock", "gauges", "phone"))}, **{n: (i, 6, 1, 1) for i, n in enumerate(("stove", "oven", "chairprint:0", "chairprint:1", "chairprint:2", "cat", "bones", "handposter"))},
            **{n: (i, 7, 1, 1) for i, n in enumerate(("sea", "tv", "paper", "books", "eyeposter", "face"))}, "balloon": "face", "amphead": "case", "kick": "clock", "chalk": "paper"}
GS_SCREEN = {**{"film:%d" % i: ((i % 4) * 2, (i // 4) * 2, 2, 2) for i in range(8)}, "nightwin": (0, 4, 2, 4), "calls": (2, 4, 4, 2), "wave": (2, 6, 2, 2), "moonshow": (4, 6, 2, 2), "moonlamp": (6, 4, 2, 2), "static:0": (6, 6, 2, 2), "fire": "static:0", "size": 512}
GS_DECAL = {"bouquet:0": (0, 0, 2, 2), "bouquet:1": (2, 0, 2, 2), "bouquet:2": (4, 0, 2, 2), "papers": (6, 0, 2, 2), "mesh": (0, 2, 2, 2), "shadow": (2, 2, 2, 2), "shards": (4, 2, 2, 2), "none": (6, 2, 2, 2),
            **{n: (i % 8, 4 + i // 8, 1, 1) for i, n in enumerate(("foot", "palmprint", "splat:0", "splat:1", "splat:2", "eyemark", "crown", "catmark", "skull", "cards", "tapex"))}, **{n: "none" for n in ("crack:0", "crack:1", "damp", "lath:0", "lath:1", "soot")}, "size": 512}

NV_PROPS = {"amp4": (0, 0, 2, 2), "amphead": (2, 0, 2, 1), "kick": (2, 1, 1, 1), "tv": (3, 1, 1, 1), "mattress": (4, 0, 2, 1), "washer": (4, 1, 1, 1), "face": (5, 1, 1, 1), "keys": (6, 0, 2, 2),
            "door": (0, 2, 1, 2), "door2": (1, 2, 1, 2), "steeldoor": (2, 2, 1, 2), "locker": (3, 2, 1, 2), "jukebox": (4, 2, 1, 2), "suit:0": (5, 2, 1, 1), "suit:3": (6, 2, 1, 1), "suit:1": (7, 2, 1, 1), "case": (5, 3, 1, 1), "case:2": (6, 3, 1, 1), "books": (7, 3, 1, 1),
            "rug": (0, 4, 2, 2), "harp": (2, 4, 2, 2), "bottles": (4, 4, 2, 1), "pianokeys": (6, 4, 2, 1), "liftdial": (4, 5, 2, 1), "bones": (6, 5, 1, 1), "cat": (7, 5, 1, 1),
            **{n: (i, 6, 1, 1) for i, n in enumerate(("sea", "bolt", "eyeposter", "handposter", "phone", "clock", "chalk", "gauges"))}, **{n: (i, 7, 1, 1) for i, n in enumerate(("stove", "oven", "record", "gold", "pizza", "paper", "dart", "suit:4"))}, "balloon": "face"}
NV_SCREEN = {"rain:0": (0, 0, 2, 4), "rain:1": (2, 0, 2, 4), "rain:2": (4, 0, 2, 4), "static:0": (6, 0, 2, 2), "eyeshow": (6, 2, 2, 2), "bars": (0, 4, 2, 2), "moonshow": (2, 4, 2, 2), "heartshow": (4, 4, 2, 2), "cook": (6, 4, 2, 2), "fire": (0, 6, 2, 2), "static:1": (2, 6, 2, 2), "house:0": (4, 6, 2, 2), "house:1": (6, 6, 2, 2), "size": 512}
NV_DECAL = {"shards": (0, 0, 2, 2), "confetti": (2, 0, 2, 2), "none": (4, 0, 2, 2), **{n: (i % 8, 2 + i // 8, 1, 1) for i, n in enumerate(("splat:0", "splat:1", "splat:2", "splat:3", "splat:4", "boots", "tapex", "cards", "skull", "crown", "eyemark", "catmark"))}, **{n: "none" for n in ("crack:0", "crack:1", "soot", "damp", "lath:0", "lath:1", "peel", "ringbolt")}, "size": 512, "rows": 4}

HW_PROPS = {"amp4": (0, 0, 2, 2), "labels": (2, 0, 2, 2), "rug": (4, 0, 2, 2), "console": (6, 0, 2, 1), "spines": (6, 1, 2, 1), "locker": (0, 2, 1, 2), "steeldoor": (1, 2, 1, 2), "breaker": (2, 2, 1, 2), "door": (3, 2, 1, 2, "waxdoor"), "jars": (4, 2, 2, 1), "bottles": (4, 3, 2, 1), "hazard": (6, 2, 2, 1), "books": (6, 3, 1, 1), "timecards": (7, 3, 1, 1),
            **{"cover%d" % i: (i, 4, 1, 1, "cover:%d" % i) for i in range(6)}, "cone": (6, 4, 1, 1), "reel": (7, 4, 1, 1), "disc2": (0, 5, 1, 1, "disc:2"), **{n: (i + 1, 5, 1, 1) for i, n in enumerate(("gold", "stamper", "clock", "gauges", "carton", "sack", "barrelmark"))},
            **{n: (i, 6, 1, 1) for i, n in enumerate(("eyeposter", "handposter", "bolt", "bones", "cat", "sea", "tv", "paper"))}, "disc0": (0, 7, 1, 1, "disc:0"), "disc1": (1, 7, 1, 1, "disc:1"), "turntable": (2, 7, 1, 1), "amphead": (3, 7, 2, 1), "disc3": (5, 7, 1, 1, "disc:3"), "cover6": (6, 7, 1, 1, "cover:6"), "cover7": (7, 7, 1, 1, "cover:7")}
HW_SCREEN = {"skylight": (0, 0, 4, 4), "bath": (4, 0, 2, 2), "fire": (6, 0, 2, 2), "static:0": (4, 2, 2, 2), "eyeshow": (6, 2, 2, 2), "scope": (0, 4, 2, 2), "vu:0": (2, 4, 2, 1), "vu:1": (2, 5, 2, 1), "lightbox": (4, 4, 2, 2), "nightdock": (6, 4, 2, 2), "embers": (0, 6, 2, 2), "moonshow": (2, 6, 2, 2), "heartshow": (4, 6, 2, 2), "bars": (6, 6, 2, 2), "size": 512}
HW_DECAL = {"shards": (0, 0, 2, 2), "confetti": (2, 0, 2, 2), "vinylbits:0": (4, 0, 2, 2), "vinylbits:1": "vinylbits:0", "cards": (6, 0, 2, 2), "drips:1": (0, 2, 2, 2), "none": (7, 3, 1, 1), **{n: (2 + i % 6, 2 + i // 6, 1, 1) for i, n in enumerate(("splat:0", "splat:1", "splat:2", "splat:3", "splat:4", "arrow", "boots", "tapex", "skull", "crown"))}, "eyemark": "none", "catmark": "none",
            **{n: "none" for n in ("crack:0", "crack:1", "soot", "damp", "lath:0", "lath:1", "peel", "ringbolt")}, "drips:0": "drips:1", "size": 512, "rows": 4}

if __name__ == "__main__":                                                   # python3 coat_sticker_art.py GS_PROPS 1024 out.png
    import sys

    from PIL import Image
    lay = dict(globals()[sys.argv[1]]); lay.pop("size", None); q = (cutouts if "DECAL" in sys.argv[1] else sheet)(lay, int(sys.argv[2])); a = q[0] if len(q) == 1 else q[0] * q[1][..., None] + 0.55 * (1 - q[1][..., None]); Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).save(sys.argv[3])
